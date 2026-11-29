import type {
  CourseEvolutionTrajectoryDto,
  MentalModelNodeDto,
  PrerequisiteDominoChainDto,
} from '@sbc/types';
import type {
  DiagnosisArchiveRoundInput,
  DiagnosisAttemptInput,
  DiagnosisEdgeInput,
  DiagnosisExecutionRunInput,
  DiagnosisModuleInput,
  DiagnosisSkillNodeInput,
} from './diagnosis.inputs';

const CHOICE_TYPES = new Set(['SINGLE_CHOICE', 'MULTIPLE_CHOICE']);
const ESSAY_TYPES = new Set(['TEXT_ESSAY', 'OPEN_TEXT']);
const WEAK_STATES = new Set(['FRAGILE', 'DISTORTED', 'UNFORMED']);

function round4(n: number): number {
  return Number(n.toFixed(4));
}

function meanAcc(attempts: DiagnosisAttemptInput[]): number | null {
  if (attempts.length === 0) return null;
  return round4(attempts.filter((a) => a.isCorrect).length / attempts.length);
}

/**
 * Макро-аналізатор рівня курсу (`COURSE` у `CONCEPT-05`):
 * - Крос-модульний «Ефект доміно» (`Origin Gap` уздовж `SkillDependency` DAG);
 * - Траєкторія еволюції учня по модулях (зближення теорії й практики, автономність, синтаксис).
 */
export class CourseMacroAnalyzer {
  static detectDominoChains(
    nodes: MentalModelNodeDto[],
    skills: DiagnosisSkillNodeInput[],
    edges: DiagnosisEdgeInput[],
  ): PrerequisiteDominoChainDto[] {
    if (nodes.length === 0 || edges.length === 0) {
      return [];
    }

    const skillById = new Map<string, DiagnosisSkillNodeInput>();
    const nodeBySkillId = new Map<string, MentalModelNodeDto>();
    const nodeByKey = new Map<string, MentalModelNodeDto>();

    for (const n of nodes) {
      nodeByKey.set(n.conceptKey, n);
    }
    for (const s of skills) {
      skillById.set(s.id, s);
      const matched = nodeByKey.get(s.slug) || nodeByKey.get(s.id);
      if (matched) {
        nodeBySkillId.set(s.id, matched);
      }
    }

    const dependentsByPrereq = new Map<string, string[]>();
    for (const e of edges) {
      const list = dependentsByPrereq.get(e.prerequisiteId) ?? [];
      list.push(e.dependentSkillId);
      dependentsByPrereq.set(e.prerequisiteId, list);
    }

    const chains: PrerequisiteDominoChainDto[] = [];

    for (const [prereqId, directDeps] of dependentsByPrereq.entries()) {
      const originNode = nodeBySkillId.get(prereqId);
      const originSkill = skillById.get(prereqId);
      if (!originNode || !originSkill) continue;
      if (!WEAK_STATES.has(originNode.state)) continue;

      // BFS по досяжних залежних навичках, що також мають слабкий або викривлений стан
      const visited = new Set<string>();
      const queue = [...directDeps];
      const affectedKeys: string[] = [];

      while (queue.length > 0) {
        const depId = queue.shift()!;
        if (visited.has(depId)) continue;
        visited.add(depId);

        const depNode = nodeBySkillId.get(depId);
        if (depNode && WEAK_STATES.has(depNode.state)) {
          affectedKeys.push(depNode.conceptKey);
          const nextDeps = dependentsByPrereq.get(depId) ?? [];
          queue.push(...nextDeps);
        }
      }

      if (affectedKeys.length === 0) continue;

      const studyUrl =
        originSkill.studyUnitUrl ||
        originNode.misconceptionClusters[0]?.recommendedStudyUrl ||
        '';

      chains.push({
        originConceptKey: originNode.conceptKey,
        originModuleId: originNode.moduleId || '',
        affectedDownstreamConcepts: affectedKeys,
        recommendedStudyUrl: studyUrl,
        explanation: `Нестійке опанування базової теми «${originNode.label}» (${originNode.state}) впливає на наступні вузли курсу (${affectedKeys.length}). Повернення до базового матеріалу усуне першопричину.`,
      });
    }

    return chains.sort(
      (a, b) => b.affectedDownstreamConcepts.length - a.affectedDownstreamConcepts.length,
    );
  }

  static buildEvolutionTrajectory(
    rawAttempts: DiagnosisAttemptInput[],
    modules: DiagnosisModuleInput[],
    executionRuns: DiagnosisExecutionRunInput[] = [],
    _archiveRounds: DiagnosisArchiveRoundInput[] = [],
  ): CourseEvolutionTrajectoryDto {
    const attempts = rawAttempts.filter((a) => a.teacherReviewStatus !== 'ANNULLED');
    const orderedModules = [...modules].sort((a, b) => a.orderIndex - b.orderIndex);

    const runsByTask = new Map<string, DiagnosisExecutionRunInput[]>();
    for (const r of executionRuns) {
      const list = runsByTask.get(r.taskId) ?? [];
      list.push(r);
      runsByTask.set(r.taskId, list);
    }

    const timeline: CourseEvolutionTrajectoryDto['modulesTimeline'] = [];

    for (const mod of orderedModules) {
      const modAttempts = attempts.filter((a) => a.moduleId === mod.id);
      if (modAttempts.length === 0) continue;

      const decl = modAttempts.filter(
        (a) => CHOICE_TYPES.has(String(a.taskType)) || ESSAY_TYPES.has(String(a.taskType)),
      );
      const proc = modAttempts.filter((a) => String(a.taskType) === 'CODE');
      const train = modAttempts.filter(
        (a) => (a.integrityMode ?? 'TRAINING') === 'TRAINING',
      );
      const graded = modAttempts.filter((a) => a.integrityMode === 'GRADED');

      const declAcc = meanAcc(decl);
      const procAcc = meanAcc(proc);
      const autonomyDelta =
        train.length >= 1 && graded.length >= 1
          ? round4((meanAcc(train) ?? 0) - (meanAcc(graded) ?? 0))
          : null;

      const failedCode = proc.filter((a) => !a.isCorrect);
      let syntaxFails = 0;
      for (const f of failedCode) {
        const runs = runsByTask.get(f.taskId) ?? [];
        const latest = runs.length > 0 ? runs[runs.length - 1] : null;
        if (latest?.errorType?.toLowerCase().includes('syntax')) {
          syntaxFails += 1;
        }
      }
      const syntaxErrorShare =
        proc.length > 0 ? round4(syntaxFails / proc.length) : 0;

      timeline.push({
        moduleId: mod.id,
        moduleTitle: mod.title,
        declarativeMastery: declAcc,
        proceduralMastery: procAcc,
        autonomyDelta,
        syntaxErrorShare,
      });
    }

    const knowingDoingGapTrend = this.computeGapTrend(timeline);
    const syntaxAutomationTrend = this.computeSyntaxTrend(timeline);

    return {
      modulesTimeline: timeline,
      knowingDoingGapTrend,
      syntaxAutomationTrend,
    };
  }

  private static computeGapTrend(
    timeline: CourseEvolutionTrajectoryDto['modulesTimeline'],
  ): CourseEvolutionTrajectoryDto['knowingDoingGapTrend'] {
    const withBoth = timeline.filter(
      (m) => m.declarativeMastery !== null && m.proceduralMastery !== null,
    );
    if (withBoth.length < 2) return 'INSUFFICIENT_DATA';

    const firstGap = Math.abs(
      (withBoth[0].declarativeMastery ?? 0) - (withBoth[0].proceduralMastery ?? 0),
    );
    const lastGap = Math.abs(
      (withBoth[withBoth.length - 1].declarativeMastery ?? 0) -
        (withBoth[withBoth.length - 1].proceduralMastery ?? 0),
    );

    if (firstGap - lastGap >= 0.08) return 'CONVERGING';
    if (lastGap - firstGap >= 0.08) return 'DIVERGING';
    return 'STABLE';
  }

  private static computeSyntaxTrend(
    timeline: CourseEvolutionTrajectoryDto['modulesTimeline'],
  ): CourseEvolutionTrajectoryDto['syntaxAutomationTrend'] {
    if (timeline.length < 2) return 'INSUFFICIENT_DATA';
    const first = timeline[0].syntaxErrorShare;
    const last = timeline[timeline.length - 1].syntaxErrorShare;
    if (first - last >= 0.08) return 'IMPROVING';
    return 'STABLE';
  }
}
