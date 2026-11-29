import type {
  DiagnosisScope,
  MentalModelNodeDto,
  PrerequisiteDominoChainDto,
  StudentMentalModelReportDto,
  StudentThinkingProfileDto,
} from '@sbc/types';
import { CourseMacroAnalyzer } from './course-macro.analyzer';
import type {
  DiagnosisArchiveRoundInput,
  DiagnosisAttemptInput,
  DiagnosisEdgeInput,
  DiagnosisExecutionRunInput,
  DiagnosisModuleInput,
  DiagnosisSkillNodeInput,
} from './diagnosis.inputs';
import { MentalModelAnalyzer } from './mental-model.analyzer';
import { ThinkingProfileAnalyzer } from './thinking-profile.analyzer';

export interface BuildCourseReportInput {
  studentId: string;
  courseId: string;
  scope: DiagnosisScope;
  scopeTargetId?: string;
  attempts: DiagnosisAttemptInput[];
  skills: DiagnosisSkillNodeInput[];
  modules: DiagnosisModuleInput[];
  edges: DiagnosisEdgeInput[];
  executionRuns?: DiagnosisExecutionRunInput[];
  archiveRounds?: DiagnosisArchiveRoundInput[];
}

/**
 * Будівельник комплексного звіту пост-обробки (`CONCEPT-05`).
 * Синтезує Профіль мислення, Ментальну модель, ланцюги доміно та криву еволюції,
 * а також формує безпечні рольові проєкції (`TEACHER` vs `STUDENT`).
 */
export class DiagnosisReportBuilder {
  static buildReport(input: BuildCourseReportInput): StudentMentalModelReportDto {
    const executionRuns = input.executionRuns ?? [];
    const archiveRounds = input.archiveRounds ?? [];

    const scopedAttempts =
      input.scope === 'MODULE' && input.scopeTargetId
        ? input.attempts.filter((a) => a.moduleId === input.scopeTargetId)
        : input.attempts;

    const scopedSkills =
      input.scope === 'MODULE' && input.scopeTargetId
        ? input.skills.filter((s) => s.moduleId === input.scopeTargetId)
        : input.skills;

    const thinkingProfile = ThinkingProfileAnalyzer.analyze(
      scopedAttempts,
      executionRuns,
    );
    const mentalModelNodes = MentalModelAnalyzer.analyzeNodes(
      scopedAttempts,
      scopedSkills,
      executionRuns,
    );

    const dominoChains =
      input.scope === 'COURSE'
        ? CourseMacroAnalyzer.detectDominoChains(
            mentalModelNodes,
            input.skills,
            input.edges,
          )
        : undefined;

    const evolutionTrajectory =
      input.scope === 'COURSE'
        ? CourseMacroAnalyzer.buildEvolutionTrajectory(
            input.attempts,
            input.modules,
            executionRuns,
            archiveRounds,
          )
        : undefined;

    const nextStudyLinks = this.collectStudyLinks(
      mentalModelNodes,
      input.skills,
      dominoChains,
    );

    const rootCauseSummary = this.buildDeterministicSummary(
      thinkingProfile,
      mentalModelNodes,
      dominoChains,
      archiveRounds,
    );

    return {
      studentId: input.studentId,
      courseId: input.courseId,
      scope: input.scope,
      scopeTargetId: input.scopeTargetId,
      generatedAt: new Date().toISOString(),
      thinkingProfile,
      mentalModelNodes,
      dominoChains,
      evolutionTrajectory,
      rootCauseSummary,
      nextStudyLinks,
    };
  }

  /**
   * Конструктивна проєкція звіту для учня (`apps/student`):
   * приховує чутливі оцінні/прокторингові сигнали (`trainingVsGradedDelta`, різкі маркери).
   */
  static projectForStudent(
    report: StudentMentalModelReportDto,
  ): StudentMentalModelReportDto {
    return {
      ...report,
      thinkingProfile: {
        ...report.thinkingProfile,
        trainingVsGradedDelta: null,
      },
    };
  }

  private static collectStudyLinks(
    nodes: MentalModelNodeDto[],
    skills: DiagnosisSkillNodeInput[],
    dominoChains?: PrerequisiteDominoChainDto[],
  ): Array<{ title: string; url: string }> {
    const seen = new Set<string>();
    const links: Array<{ title: string; url: string }> = [];

    if (dominoChains) {
      for (const chain of dominoChains) {
        if (chain.recommendedStudyUrl && !seen.has(chain.recommendedStudyUrl)) {
          seen.add(chain.recommendedStudyUrl);
          links.push({
            title: `Базова тема: ${chain.originConceptKey}`,
            url: chain.recommendedStudyUrl,
          });
        }
      }
    }

    const weakNodes = nodes.filter(
      (n) => n.state === 'DISTORTED' || n.state === 'FRAGILE' || n.state === 'UNFORMED',
    );
    const skillByKey = new Map<string, DiagnosisSkillNodeInput>();
    for (const s of skills) {
      skillByKey.set(s.slug, s);
      skillByKey.set(s.id, s);
    }

    for (const n of weakNodes) {
      const candidateUrl =
        n.misconceptionClusters[0]?.recommendedStudyUrl ||
        skillByKey.get(n.conceptKey)?.studyUnitUrl;
      if (candidateUrl && !seen.has(candidateUrl)) {
        seen.add(candidateUrl);
        links.push({ title: n.label, url: candidateUrl });
      }
      if (links.length >= 3) break;
    }

    return links;
  }

  private static buildDeterministicSummary(
    profile: StudentThinkingProfileDto,
    nodes: MentalModelNodeDto[],
    dominoChains?: PrerequisiteDominoChainDto[],
    archiveRounds: DiagnosisArchiveRoundInput[] = [],
  ): string {
    if (profile.confidence === 'INSUFFICIENT_DATA') {
      return `Наразі зафіксовано ${profile.sampleSize} спроб(и). Після накопичення щонайменше 5 завершених відповідей система сформує детальний профіль мислення та карту розуміння.`;
    }

    const parts: string[] = [];

    const consolidatedCount = nodes.filter((n) => n.state === 'CONSOLIDATED').length;
    const distortedNodes = nodes.filter((n) => n.state === 'DISTORTED');

    parts.push(
      `Стійко сформовано ${consolidatedCount} з ${nodes.length} вузлів курсу (індекс узгодженості знань ${Math.round(profile.consistencyIndex * 100)}%).`,
    );

    if (
      profile.declarativeMastery !== null &&
      profile.proceduralMastery !== null
    ) {
      const diff = profile.declarativeMastery - profile.proceduralMastery;
      if (diff >= 0.2) {
        parts.push(
          'Спостерігається сильніше розуміння теоретичних правил порівняно з перенесенням у практичний код.',
        );
      } else if (diff <= -0.2) {
        parts.push(
          'Практичні задачі виконуються впевнено, водночас варто закріпити понятійну базу.',
        );
      }
    }

    if (dominoChains && dominoChains.length > 0) {
      parts.push(dominoChains[0].explanation);
    } else if (distortedNodes.length > 0) {
      const firstDistorted = distortedNodes[0];
      const topTag = firstDistorted.misconceptionClusters[0]?.tag;
      parts.push(
        topTag
          ? `У вузлі «${firstDistorted.label}» виявлено повторювану оману (${topTag}).`
          : `У вузлі «${firstDistorted.label}» зафіксовано системне відхилення, що потребує повторення теорії.`,
      );
    }

    if (profile.sessionDynamic === 'FATIGUE_DROP') {
      parts.push(
        'Точність відповідей знижується наприкінці довгих сесій — рекомендується робити короткі перерви.',
      );
    } else if (profile.sessionDynamic === 'WARM_UP_LAG') {
      parts.push(
        'Найвищі результати досягаються після короткого розігріву на перших завданнях сесії.',
      );
    }

    if (archiveRounds.length > 0 && consolidatedCount > 0) {
      parts.push(
        `Зафіксовано ${archiveRounds.length} попередній цикл(и) ремедіації з позитивним переходом до поточного прогресу.`,
      );
    }

    return parts.join(' ');
  }
}
