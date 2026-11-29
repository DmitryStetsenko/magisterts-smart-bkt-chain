import type {
  CrossCourseCognitiveSignatureDto,
  DominantErrorLayer,
  MentalModelNodeDto,
  MentalModelNodeState,
  ModalityCoverageDto,
  ProfileConfidenceLevel,
  SessionDynamicPattern,
  StudentMentalModelReportDto,
  StudentThinkingProfileDto,
} from '@sbc/types';
import type { CrossCourseInputItem } from './diagnosis.inputs';

const DECAY_HALF_LIFE_DAYS = 60;
const DECAY_LAMBDA = Math.LN2 / DECAY_HALF_LIFE_DAYS;

function round4(n: number): number {
  return Number(n.toFixed(4));
}

/**
 * Чистий міжкурсовий агрегатор (`CONCEPT-05` Рівень 4 — Етап 2).
 * Об'єднує збережені векторні карти курсів із застосуванням експоненційного старіння даних (`Time Decay`),
 * відокремлює особливості предмета від стійкого когнітивного стилю студента
 * та фіксує перенесення мета-навичок (`Meta-Learning Transfer`).
 */
export class CrossCourseSignatureAnalyzer {
  static buildPortfolioReport(params: {
    studentId: string;
    courses: CrossCourseInputItem[];
    now?: Date;
  }): StudentMentalModelReportDto {
    const now = params.now ?? new Date();
    const chronological = [...params.courses].sort(
      (a, b) => a.firstActivityAt.getTime() - b.firstActivityAt.getTime(),
    );

    const weightedItems = chronological.map((item) => {
      const elapsedDays = Math.max(
        0,
        (now.getTime() - item.lastActivityAt.getTime()) / (1000 * 60 * 60 * 24),
      );
      const rawWeight = Math.exp(-DECAY_LAMBDA * elapsedDays);
      const timeDecayWeight = round4(Math.max(0.1, Math.min(1, rawWeight)));
      const p = item.report.thinkingProfile;
      const knowingDoingBias = this.resolveKnowingDoingBias(
        p.declarativeMastery,
        p.proceduralMastery,
      );
      return {
        item,
        timeDecayWeight,
        knowingDoingBias,
      };
    });

    const coverage: ModalityCoverageDto = {
      choiceCount: weightedItems.reduce(
        (acc, w) => acc + w.item.report.thinkingProfile.coverage.choiceCount,
        0,
      ),
      codeCount: weightedItems.reduce(
        (acc, w) => acc + w.item.report.thinkingProfile.coverage.codeCount,
        0,
      ),
      essayCount: weightedItems.reduce(
        (acc, w) => acc + w.item.report.thinkingProfile.coverage.essayCount,
        0,
      ),
      supportsKnowingVsDoing: false,
      supports360Triangulation: false,
    };
    coverage.supportsKnowingVsDoing =
      coverage.choiceCount + coverage.essayCount > 0 && coverage.codeCount > 0;
    coverage.supports360Triangulation =
      coverage.choiceCount > 0 && coverage.codeCount > 0 && coverage.essayCount > 0;

    const totalSampleSize = weightedItems.reduce(
      (acc, w) => acc + w.item.report.thinkingProfile.sampleSize,
      0,
    );

    const declarativeMastery = this.weightedMean(
      weightedItems.map((w) => ({
        value: w.item.report.thinkingProfile.declarativeMastery,
        weight: w.timeDecayWeight * Math.max(1, w.item.report.thinkingProfile.sampleSize),
      })),
    );
    const proceduralMastery = this.weightedMean(
      weightedItems.map((w) => ({
        value: w.item.report.thinkingProfile.proceduralMastery,
        weight: w.timeDecayWeight * Math.max(1, w.item.report.thinkingProfile.sampleSize),
      })),
    );
    const consistencyIndex =
      this.weightedMean(
        weightedItems.map((w) => ({
          value: w.item.report.thinkingProfile.consistencyIndex,
          weight: w.timeDecayWeight,
        })),
      ) ?? 1;
    const trainingVsGradedDelta = this.weightedMean(
      weightedItems.map((w) => ({
        value: w.item.report.thinkingProfile.trainingVsGradedDelta,
        weight: w.timeDecayWeight,
      })),
    );

    const persistentSessionPattern = this.resolvePersistentDynamic(weightedItems);
    const errorRecoveryStrategy = this.resolveDominantRecovery(weightedItems);
    const confidence = this.resolvePortfolioConfidence(
      totalSampleSize,
      weightedItems.length,
      coverage,
    );
    const metaLearningTransfer = this.detectMetaLearningTransfer(weightedItems);
    const dominantModalityAffinity = this.resolveModalityAffinity(
      coverage,
      declarativeMastery,
      proceduralMastery,
      weightedItems,
    );

    const adaptiveStyleHint = this.resolvePortfolioStyle(
      confidence,
      declarativeMastery,
      proceduralMastery,
      errorRecoveryStrategy,
    );

    const thinkingProfile: StudentThinkingProfileDto = {
      confidence,
      sampleSize: totalSampleSize,
      coverage,
      declarativeMastery,
      proceduralMastery,
      consistencyIndex,
      sessionDynamic: persistentSessionPattern,
      errorRecoveryStrategy,
      trainingVsGradedDelta,
      adaptiveStyleHint,
    };

    const crossCourseSignature: CrossCourseCognitiveSignatureDto = {
      coursesAnalyzed: weightedItems.map((w) => ({
        courseId: w.item.courseId,
        courseTitle: w.item.courseTitle,
        lastActivityAt: w.item.lastActivityAt.toISOString(),
        timeDecayWeight: w.timeDecayWeight,
        knowingDoingBias: w.knowingDoingBias,
        dominantDynamic: w.item.report.thinkingProfile.sessionDynamic,
      })),
      persistentSessionPattern,
      metaLearningTransfer,
      dominantModalityAffinity,
    };

    const mentalModelNodes = this.buildCourseSummaryNodes(weightedItems);
    const nextStudyLinks = this.collectCrossCourseLinks(weightedItems);
    const rootCauseSummary = this.buildSummary(
      crossCourseSignature,
      thinkingProfile,
      weightedItems.length,
    );

    return {
      studentId: params.studentId,
      scope: 'CROSS_COURSE',
      scopeTargetId: 'PORTFOLIO',
      generatedAt: now.toISOString(),
      thinkingProfile,
      mentalModelNodes,
      crossCourseSignature,
      rootCauseSummary,
      nextStudyLinks,
    };
  }

  private static resolveKnowingDoingBias(
    decl: number | null,
    proc: number | null,
  ): 'THEORY' | 'PRACTICE' | 'BALANCED' | 'UNKNOWN' {
    if (decl === null || proc === null) return 'UNKNOWN';
    const diff = decl - proc;
    if (diff >= 0.15) return 'THEORY';
    if (diff <= -0.15) return 'PRACTICE';
    return 'BALANCED';
  }

  private static weightedMean(
    entries: Array<{ value: number | null | undefined; weight: number }>,
  ): number | null {
    let sum = 0;
    let totalWeight = 0;
    for (const e of entries) {
      if (typeof e.value !== 'number' || Number.isNaN(e.value)) continue;
      sum += e.value * e.weight;
      totalWeight += e.weight;
    }
    if (totalWeight <= 0) return null;
    return round4(sum / totalWeight);
  }

  private static resolvePortfolioConfidence(
    totalSamples: number,
    coursesCount: number,
    coverage: ModalityCoverageDto,
  ): ProfileConfidenceLevel {
    if (totalSamples < 5 || coursesCount === 0) return 'INSUFFICIENT_DATA';
    const modalities =
      Number(coverage.choiceCount > 0) +
      Number(coverage.codeCount > 0) +
      Number(coverage.essayCount > 0);
    if (totalSamples >= 10 && coursesCount >= 2 && modalities >= 2) {
      return 'CONFIDENT_PROFILE';
    }
    return 'PRELIMINARY_SIGNAL';
  }

  private static resolvePersistentDynamic(
    items: Array<{ item: CrossCourseInputItem; timeDecayWeight: number }>,
  ): SessionDynamicPattern {
    const scores = new Map<SessionDynamicPattern, number>();
    for (const w of items) {
      const dyn = w.item.report.thinkingProfile.sessionDynamic;
      if (dyn === 'INSUFFICIENT_DATA') continue;
      scores.set(dyn, (scores.get(dyn) ?? 0) + w.timeDecayWeight);
    }
    if (scores.size === 0) return 'INSUFFICIENT_DATA';
    let best: SessionDynamicPattern = 'STABLE_FOCUS';
    let bestScore = -1;
    for (const [dyn, score] of scores.entries()) {
      if (score > bestScore) {
        best = dyn;
        bestScore = score;
      }
    }
    return best;
  }

  private static resolveDominantRecovery(
    items: Array<{ item: CrossCourseInputItem; timeDecayWeight: number }>,
  ): StudentThinkingProfileDto['errorRecoveryStrategy'] {
    const scores = new Map<StudentThinkingProfileDto['errorRecoveryStrategy'], number>();
    for (const w of items) {
      const strat = w.item.report.thinkingProfile.errorRecoveryStrategy;
      if (strat === 'UNKNOWN') continue;
      scores.set(strat, (scores.get(strat) ?? 0) + w.timeDecayWeight);
    }
    if (scores.size === 0) return 'UNKNOWN';
    let best: StudentThinkingProfileDto['errorRecoveryStrategy'] = 'MIXED';
    let maxScore = -1;
    for (const [strat, score] of scores.entries()) {
      if (score > maxScore) {
        best = strat;
        maxScore = score;
      }
    }
    return best;
  }

  private static detectMetaLearningTransfer(
    items: Array<{ item: CrossCourseInputItem; timeDecayWeight: number }>,
  ): CrossCourseCognitiveSignatureDto['metaLearningTransfer'] {
    const meaningful = items.filter(
      (w) => w.item.report.thinkingProfile.sampleSize >= 3,
    );
    if (meaningful.length < 2) return 'INSUFFICIENT_DATA';

    const first = meaningful[0].item.report.thinkingProfile;
    const latest = meaningful[meaningful.length - 1].item.report.thinkingProfile;

    const strategyScore = (s: StudentThinkingProfileDto['errorRecoveryStrategy']) =>
      s === 'ITERATIVE_REFINEMENT' ? 2 : s === 'MIXED' ? 1 : 0;

    const consistencyGain = latest.consistencyIndex - first.consistencyIndex;
    const strategyImproved =
      strategyScore(latest.errorRecoveryStrategy) >
      strategyScore(first.errorRecoveryStrategy);

    const avgAcc = (p: StudentThinkingProfileDto) => {
      const vals = [p.declarativeMastery, p.proceduralMastery].filter(
        (v): v is number => v !== null,
      );
      if (vals.length === 0) return null;
      return vals.reduce((a, b) => a + b, 0) / vals.length;
    };

    const firstAcc = avgAcc(first);
    const latestAcc = avgAcc(latest);
    const accGain =
      firstAcc !== null && latestAcc !== null ? latestAcc - firstAcc : 0;

    if (strategyImproved || consistencyGain >= 0.1 || accGain >= 0.1) {
      return 'POSITIVE_GROWTH';
    }
    return 'STABLE';
  }

  private static resolveModalityAffinity(
    coverage: ModalityCoverageDto,
    decl: number | null,
    proc: number | null,
    items: Array<{ item: CrossCourseInputItem }>,
  ): CrossCourseCognitiveSignatureDto['dominantModalityAffinity'] {
    if (proc !== null && (decl === null || proc - decl >= 0.12)) {
      return 'ALGORITHMIC_PRACTICAL';
    }
    const totalEss = coverage.essayCount;
    const totalChoice = coverage.choiceCount;
    if (totalEss > 0 && decl !== null && decl >= 0.7 && totalEss >= totalChoice) {
      return 'VERBAL_REASONING';
    }
    if (decl !== null && (proc === null || decl - proc >= 0.12)) {
      return 'CONCEPTUAL_ANALYTICAL';
    }
    if (items.length === 0) return 'BALANCED';
    return 'BALANCED';
  }

  private static resolvePortfolioStyle(
    confidence: ProfileConfidenceLevel,
    decl: number | null,
    proc: number | null,
    recovery: StudentThinkingProfileDto['errorRecoveryStrategy'],
  ): StudentThinkingProfileDto['adaptiveStyleHint'] {
    if (confidence === 'INSUFFICIENT_DATA') return 'BALANCED';
    if (proc !== null && (decl === null || proc - decl >= 0.15)) {
      return 'PRACTICAL_EXPERIMENTER';
    }
    if (decl !== null && (proc === null || decl - proc >= 0.15)) {
      return 'SYSTEMIC_READER';
    }
    if (recovery === 'TRIAL_AND_ERROR') return 'FAST_PACED';
    return 'BALANCED';
  }

  private static buildCourseSummaryNodes(
    items: Array<{ item: CrossCourseInputItem; timeDecayWeight: number }>,
  ): MentalModelNodeDto[] {
    return items.map(({ item }) => {
      const nodes = item.report.mentalModelNodes;
      const avgMastery =
        nodes.length > 0
          ? round4(nodes.reduce((a, n) => a + n.masteryProbability, 0) / nodes.length)
          : 0.1;

      const distortedCount = nodes.filter((n) => n.state === 'DISTORTED').length;
      const consolidatedCount = nodes.filter((n) => n.state === 'CONSOLIDATED').length;
      const state: MentalModelNodeState =
        distortedCount > 0
          ? 'DISTORTED'
          : consolidatedCount === nodes.length && nodes.length > 0
            ? 'CONSOLIDATED'
            : avgMastery >= 0.55
              ? 'FRAGILE'
              : 'UNFORMED';

      const allClusters = nodes.flatMap((n) => n.misconceptionClusters);
      const dominantErrorLayer: DominantErrorLayer =
        nodes.find((n) => n.dominantErrorLayer !== 'NONE')?.dominantErrorLayer ??
        'NONE';

      return {
        conceptKey: item.courseSlug,
        label: item.courseTitle,
        state,
        masteryProbability: avgMastery,
        misconceptionClusters: allClusters.slice(0, 3),
        dominantErrorLayer,
      };
    });
  }

  private static collectCrossCourseLinks(
    items: Array<{ item: CrossCourseInputItem }>,
  ): Array<{ title: string; url: string }> {
    const seen = new Set<string>();
    const links: Array<{ title: string; url: string }> = [];
    for (const w of items) {
      for (const link of w.item.report.nextStudyLinks) {
        if (!seen.has(link.url)) {
          seen.add(link.url);
          links.push(link);
        }
        if (links.length >= 4) return links;
      }
    }
    return links;
  }

  private static buildSummary(
    sig: CrossCourseCognitiveSignatureDto,
    profile: StudentThinkingProfileDto,
    courseCount: number,
  ): string {
    if (courseCount < 2) {
      return 'Для побудови повноцінного міжкурсового портрета потрібні дані щонайменше з 2 курсів. Наразі проаналізовано 1 курс; портрет доповнюватиметься автоматично після початку занять в інших курсах.';
    }

    const parts: string[] = [
      `Міжкурсовий портрет сформовано по ${courseCount} курсах із урахуванням актуальності даних (Time Decay).`,
    ];

    if (sig.persistentSessionPattern === 'FATIGUE_DROP') {
      parts.push(
        'Помічено повторюваний ритм падіння концентрації наприкінці тривалих сесій у кількох курсах — варто робити короткі перерви кожні 15–20 хвилин.',
      );
    } else if (sig.persistentSessionPattern === 'STABLE_FOCUS') {
      parts.push('Учень демонструє стабільний фокус концентрації незалежно від предмета.');
    }

    if (sig.metaLearningTransfer === 'POSITIVE_GROWTH') {
      parts.push(
        'Зафіксовано позитивне перенесення мета-навичок: стратегія та узгодженість відповідей зростають від попереднього курсу до новішого.',
      );
    }

    if (profile.declarativeMastery !== null && profile.proceduralMastery !== null) {
      parts.push(
        `Середньозважений баланс «Знаю vs Вмію»: ${Math.round(profile.declarativeMastery * 100)}% теорія / ${Math.round(profile.proceduralMastery * 100)}% практика.`,
      );
    }

    return parts.join(' ');
  }
}
