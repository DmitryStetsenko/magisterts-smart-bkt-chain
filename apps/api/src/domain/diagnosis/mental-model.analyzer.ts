import type {
  DominantErrorLayer,
  MentalModelNodeDto,
  MentalModelNodeState,
  MisconceptionClusterDto,
} from '@sbc/types';
import type {
  DiagnosisAttemptInput,
  DiagnosisExecutionRunInput,
  DiagnosisSkillNodeInput,
} from './diagnosis.inputs';

const CHOICE_TYPES = new Set(['SINGLE_CHOICE', 'MULTIPLE_CHOICE']);
const ESSAY_TYPES = new Set(['TEXT_ESSAY', 'OPEN_TEXT']);

function round4(n: number): number {
  return Number(n.toFixed(4));
}

/**
 * Чистий аналізатор «Ментальної моделі учня» (`CONCEPT-05`).
 * Кластеризує дистрактори та типові омани, класифікує природу помилок
 * (`SYNTAX` / `EDGE_CASE` / `CONCEPTUAL`) і визначає стан кожного вузла знань
 * (`CONSOLIDATED` / `FRAGILE` / `DISTORTED` / `UNFORMED`).
 */
export class MentalModelAnalyzer {
  static analyzeNodes(
    rawAttempts: DiagnosisAttemptInput[],
    skills: DiagnosisSkillNodeInput[],
    executionRuns: DiagnosisExecutionRunInput[] = [],
  ): MentalModelNodeDto[] {
    const attempts = rawAttempts.filter((a) => a.teacherReviewStatus !== 'ANNULLED');
    const skillMap = new Map<string, DiagnosisSkillNodeInput>();
    for (const s of skills) {
      skillMap.set(s.id, s);
    }

    const runsByTask = new Map<string, DiagnosisExecutionRunInput[]>();
    for (const r of executionRuns) {
      const list = runsByTask.get(r.taskId) ?? [];
      list.push(r);
      runsByTask.set(r.taskId, list);
    }

    const attemptsBySkill = new Map<string, DiagnosisAttemptInput[]>();
    for (const a of attempts) {
      const list = attemptsBySkill.get(a.skillId) ?? [];
      list.push(a);
      attemptsBySkill.set(a.skillId, list);
    }

    const allSkillIds = new Set<string>([
      ...skills.map((s) => s.id),
      ...attemptsBySkill.keys(),
    ]);

    const nodes: MentalModelNodeDto[] = [];

    for (const skillId of allSkillIds) {
      const meta = skillMap.get(skillId);
      const skillAttempts = attemptsBySkill.get(skillId) ?? [];
      const fallbackStudyUrl =
        meta?.studyUnitUrl ||
        skillAttempts.find((a) => Boolean(a.studyUnitUrl))?.studyUnitUrl ||
        undefined;

      const misconceptionClusters = this.clusterMisconceptions(
        skillAttempts,
        fallbackStudyUrl,
      );
      const dominantErrorLayer = this.resolveDominantErrorLayer(
        skillAttempts,
        runsByTask,
      );
      const masteryProbability = round4(
        meta?.pMastery ??
          (skillAttempts.length > 0
            ? skillAttempts[skillAttempts.length - 1].pMasteryAfter
            : 0.1),
      );

      const state = this.resolveNodeState(
        skillAttempts,
        masteryProbability,
        misconceptionClusters,
      );

      nodes.push({
        conceptKey: meta?.slug || skillAttempts[0]?.skillSlug || skillId,
        label: meta?.title || skillAttempts[0]?.skillTitle || skillId,
        moduleId: meta?.moduleId || skillAttempts[0]?.moduleId || undefined,
        state,
        masteryProbability,
        misconceptionClusters,
        dominantErrorLayer,
      });
    }

    return nodes;
  }

  private static clusterMisconceptions(
    skillAttempts: DiagnosisAttemptInput[],
    fallbackStudyUrl?: string,
  ): MisconceptionClusterDto[] {
    const counts = new Map<string, { occurrences: number; studyUrl?: string }>();

    for (const a of skillAttempts) {
      if (a.isCorrect) continue;
      const tags = a.detectedMisconceptionTags ?? [];
      for (const rawTag of tags) {
        const tag = rawTag.trim();
        if (!tag) continue;
        const current = counts.get(tag) ?? {
          occurrences: 0,
          studyUrl: a.studyUnitUrl || fallbackStudyUrl,
        };
        current.occurrences += 1;
        if (!current.studyUrl && a.studyUnitUrl) {
          current.studyUrl = a.studyUnitUrl;
        }
        counts.set(tag, current);
      }
    }

    return [...counts.entries()]
      .sort((a, b) => b[1].occurrences - a[1].occurrences)
      .map(([tag, info]) => ({
        tag,
        occurrences: info.occurrences,
        recommendedStudyUrl: info.studyUrl,
      }));
  }

  private static resolveDominantErrorLayer(
    skillAttempts: DiagnosisAttemptInput[],
    runsByTask: Map<string, DiagnosisExecutionRunInput[]>,
  ): DominantErrorLayer {
    const failed = skillAttempts.filter((a) => !a.isCorrect);
    if (failed.length === 0) return 'NONE';

    let syntaxCount = 0;
    let edgeCaseCount = 0;
    let conceptualCount = 0;

    for (const a of failed) {
      if ((a.detectedMisconceptionTags?.length ?? 0) > 0) {
        conceptualCount += 1;
        continue;
      }

      const reasonsText = (a.adjustReasons ?? []).join(' ').toLowerCase();
      if (reasonsText.includes('edge_case') || reasonsText.includes('неповн')) {
        edgeCaseCount += 1;
        continue;
      }

      const runs = runsByTask.get(a.taskId) ?? [];
      const latestRun = runs.length > 0 ? runs[runs.length - 1] : null;
      if (latestRun?.errorType?.toLowerCase().includes('syntax')) {
        syntaxCount += 1;
      } else if (
        latestRun &&
        latestRun.totalTests > 0 &&
        latestRun.passedTests > 0 &&
        latestRun.passedTests < latestRun.totalTests
      ) {
        edgeCaseCount += 1;
      } else {
        conceptualCount += 1;
      }
    }

    if (syntaxCount >= edgeCaseCount && syntaxCount >= conceptualCount && syntaxCount > 0) {
      return 'SYNTAX';
    }
    if (edgeCaseCount >= conceptualCount && edgeCaseCount > 0) {
      return 'EDGE_CASE';
    }
    return 'CONCEPTUAL';
  }

  /**
   * Визначення стану вузла з урахуванням:
   * - системних оман (>= 2 однакових тегів => DISTORTED),
   * - розбіжності модальностей / 360° тріангуляції або інверсії складності => FRAGILE,
   * - стійкого опанування (>= 0.85) => CONSOLIDATED.
   */
  private static resolveNodeState(
    attempts: DiagnosisAttemptInput[],
    pMastery: number,
    clusters: MisconceptionClusterDto[],
  ): MentalModelNodeState {
    if (attempts.length === 0) {
      return pMastery >= 0.85 ? 'CONSOLIDATED' : 'UNFORMED';
    }

    const hasSystemicDistortion = clusters.some((c) => c.occurrences >= 2);
    if (hasSystemicDistortion) {
      return 'DISTORTED';
    }

    const choice = attempts.filter((a) => CHOICE_TYPES.has(String(a.taskType)));
    const code = attempts.filter((a) => String(a.taskType) === 'CODE');
    const essay = attempts.filter((a) => ESSAY_TYPES.has(String(a.taskType)));

    const accChoice =
      choice.length > 0 ? choice.filter((a) => a.isCorrect).length / choice.length : null;
    const accCode =
      code.length > 0 ? code.filter((a) => a.isCorrect).length / code.length : null;
    const accEssay =
      essay.length > 0 ? essay.filter((a) => a.isCorrect).length / essay.length : null;

    // 360° / Крос-модальна перевірка крихкості («ілюзія компетентності»)
    const modalityValues = [accChoice, accCode, accEssay].filter(
      (v): v is number => v !== null,
    );
    const hasModalitySplit =
      modalityValues.length >= 2 &&
      Math.max(...modalityValues) - Math.min(...modalityValues) >= 0.35;

    const easyFail = attempts.some(
      (a) => String(a.difficulty).toUpperCase() === 'EASY' && !a.isCorrect,
    );
    const hardPass = attempts.some(
      (a) => String(a.difficulty).toUpperCase() === 'HARD' && a.isCorrect,
    );
    const hasInversion = easyFail && hardPass;

    if (pMastery >= 0.85 && !hasModalitySplit && !hasInversion) {
      return 'CONSOLIDATED';
    }

    if (pMastery >= 0.45 || hasModalitySplit || hasInversion) {
      return 'FRAGILE';
    }

    return 'UNFORMED';
  }
}
