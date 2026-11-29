import type {
  BloomDepthVectorDto,
  ModalityCoverageDto,
  ProfileConfidenceLevel,
  SessionDynamicPattern,
  StudentThinkingProfileDto,
} from '@sbc/types';
import type {
  DiagnosisAttemptInput,
  DiagnosisExecutionRunInput,
} from './diagnosis.inputs';

const CHOICE_TYPES = new Set(['SINGLE_CHOICE', 'MULTIPLE_CHOICE']);
const ESSAY_TYPES = new Set(['TEXT_ESSAY', 'OPEN_TEXT']);

function round4(n: number): number {
  return Number(n.toFixed(4));
}

function meanAccuracy(attempts: DiagnosisAttemptInput[]): number | null {
  if (attempts.length === 0) return null;
  const passed = attempts.filter((a) => a.isCorrect).length;
  return round4(passed / attempts.length);
}

/**
 * Чистий аналізатор 6 осей «Профілю мислення учня» (`CONCEPT-05`).
 * Враховує `Sample Size Confidence Guard`, гнучку незалежність від модальностей
 * та фільтрацію анульованих спроб (`ANNULLED`).
 */
export class ThinkingProfileAnalyzer {
  static analyze(
    rawAttempts: DiagnosisAttemptInput[],
    executionRuns: DiagnosisExecutionRunInput[] = [],
  ): StudentThinkingProfileDto {
    // Zero-Regression Guardrail #2: ігноруємо анульовані викладачем спроби
    const attempts = [...rawAttempts]
      .filter((a) => a.teacherReviewStatus !== 'ANNULLED')
      .sort((a, b) => a.createdAt.getTime() - b.createdAt.getTime());

    const choiceAttempts = attempts.filter((a) => CHOICE_TYPES.has(String(a.taskType)));
    const essayAttempts = attempts.filter((a) => ESSAY_TYPES.has(String(a.taskType)));
    const codeAttempts = attempts.filter((a) => String(a.taskType) === 'CODE');

    const coverage: ModalityCoverageDto = {
      choiceCount: choiceAttempts.length,
      codeCount: codeAttempts.length,
      essayCount: essayAttempts.length,
      supportsKnowingVsDoing:
        choiceAttempts.length + essayAttempts.length > 0 && codeAttempts.length > 0,
      supports360Triangulation:
        choiceAttempts.length > 0 && codeAttempts.length > 0 && essayAttempts.length > 0,
    };

    const declarativeAttempts = [...choiceAttempts, ...essayAttempts];
    const declarativeMastery = meanAccuracy(declarativeAttempts);
    const proceduralMastery = meanAccuracy(codeAttempts);

    const bloomDepth = this.computeBloomDepth(attempts);
    const consistencyIndex = this.computeConsistencyIndex(attempts);
    const confidence = this.resolveConfidence(attempts.length, coverage);
    const sessionDynamic =
      confidence === 'INSUFFICIENT_DATA'
        ? 'INSUFFICIENT_DATA'
        : this.computeSessionDynamic(attempts);

    const errorRecoveryStrategy = this.computeErrorRecovery(attempts, executionRuns);
    const trainingVsGradedDelta = this.computeTrainingVsGradedDelta(attempts);
    const adaptiveStyleHint = this.resolveAdaptiveStyle(
      confidence,
      attempts,
      declarativeMastery,
      proceduralMastery,
      errorRecoveryStrategy,
      executionRuns,
    );

    return {
      confidence,
      sampleSize: attempts.length,
      coverage,
      declarativeMastery,
      proceduralMastery,
      bloomDepth,
      consistencyIndex,
      sessionDynamic,
      errorRecoveryStrategy,
      trainingVsGradedDelta,
      adaptiveStyleHint,
    };
  }

  private static resolveConfidence(
    sampleSize: number,
    coverage: ModalityCoverageDto,
  ): ProfileConfidenceLevel {
    if (sampleSize < 5) {
      return 'INSUFFICIENT_DATA';
    }
    const activeModalities =
      Number(coverage.choiceCount > 0) +
      Number(coverage.codeCount > 0) +
      Number(coverage.essayCount > 0);
    if (sampleSize >= 10 && activeModalities >= 2) {
      return 'CONFIDENT_PROFILE';
    }
    return 'PRELIMINARY_SIGNAL';
  }

  private static computeBloomDepth(attempts: DiagnosisAttemptInput[]): BloomDepthVectorDto {
    const easy = attempts.filter((a) => String(a.difficulty).toUpperCase() === 'EASY');
    const medium = attempts.filter((a) => String(a.difficulty).toUpperCase() === 'MEDIUM');
    const hard = attempts.filter((a) => String(a.difficulty).toUpperCase() === 'HARD');

    return {
      rememberUnderstand: meanAccuracy(easy),
      apply: meanAccuracy(medium),
      analyzeEvaluate: meanAccuracy(hard),
    };
  }

  /**
   * Індекс узгодженості та крихкості знань K_cons:
   * фіксує інверсії складності (Pass_Hard && Fail_Easy у межах тієї самої навички).
   */
  private static computeConsistencyIndex(attempts: DiagnosisAttemptInput[]): number {
    const bySkill = new Map<string, DiagnosisAttemptInput[]>();
    for (const a of attempts) {
      const list = bySkill.get(a.skillId) ?? [];
      list.push(a);
      bySkill.set(a.skillId, list);
    }

    let pairsCompared = 0;
    let inversions = 0;

    for (const list of bySkill.values()) {
      const easy = list.filter((a) => String(a.difficulty).toUpperCase() === 'EASY');
      const hard = list.filter((a) => String(a.difficulty).toUpperCase() === 'HARD');
      if (easy.length === 0 || hard.length === 0) continue;

      const hasEasyFail = easy.some((a) => !a.isCorrect);
      const hasHardPass = hard.some((a) => a.isCorrect);
      pairsCompared += 1;
      if (hasHardPass && hasEasyFail) {
        inversions += 1;
      }
    }

    if (pairsCompared === 0) return 1;
    return round4(1 - inversions / pairsCompared);
  }

  /**
   * Хронологічна крива концентрації в межах сесії:
   * Старт (~30%) / Середина (~40%) / Фініш (~30%).
   */
  private static computeSessionDynamic(
    attempts: DiagnosisAttemptInput[],
  ): SessionDynamicPattern {
    if (attempts.length < 5) {
      return 'INSUFFICIENT_DATA';
    }

    const n = attempts.length;
    const startEnd = Math.max(1, Math.round(n * 0.3));
    const finishStart = Math.min(n - 1, Math.max(startEnd + 1, Math.round(n * 0.7)));

    const startSlice = attempts.slice(0, startEnd);
    const middleSlice = attempts.slice(startEnd, finishStart);
    const finishSlice = attempts.slice(finishStart);

    const accStart = meanAccuracy(startSlice) ?? 0;
    const accMiddle = meanAccuracy(middleSlice) ?? accStart;
    const accFinish = meanAccuracy(finishSlice) ?? accMiddle;

    const baselineTop = Math.max(accStart, accMiddle);
    // Втома: на старті/середині >= 0.75, а на фініші падіння > 0.25
    if (baselineTop >= 0.75 && baselineTop - accFinish >= 0.25) {
      return 'FATIGUE_DROP';
    }

    // Розкачка: старт просів (<= 0.60), а середина і фініш стабільні (>= 0.75)
    if (accStart <= 0.6 && accMiddle >= 0.75 && accFinish >= 0.75) {
      return 'WARM_UP_LAG';
    }

    return 'STABLE_FOCUS';
  }

  /**
   * Стратегія подолання перешкод після першої помилки
   * (з урахуванням проміжних прогонів RUN_CODE у Monaco).
   */
  private static computeErrorRecovery(
    attempts: DiagnosisAttemptInput[],
    executionRuns: DiagnosisExecutionRunInput[],
  ): StudentThinkingProfileDto['errorRecoveryStrategy'] {
    const byTask = new Map<string, DiagnosisAttemptInput[]>();
    for (const a of attempts) {
      const list = byTask.get(a.taskId) ?? [];
      list.push(a);
      byTask.set(a.taskId, list);
    }

    let iterativeSignals = 0;
    let trialSignals = 0;

    // 1. Аналіз прогресії прогонів коду (`RUN_CODE`)
    const runsByTask = new Map<string, DiagnosisExecutionRunInput[]>();
    for (const r of executionRuns) {
      const list = runsByTask.get(r.taskId) ?? [];
      list.push(r);
      runsByTask.set(r.taskId, list);
    }

    for (const runs of runsByTask.values()) {
      const sorted = [...runs].sort((a, b) => a.runIndex - b.runIndex);
      if (sorted.length < 2) continue;
      const first = sorted[0];
      const last = sorted[sorted.length - 1];
      if (last.passedTests > first.passedTests) {
        iterativeSignals += 1;
      } else if (sorted.length >= 4 && last.passedTests === first.passedTests) {
        trialSignals += 1;
      }
    }

    // 2. Аналіз повторних сабмітів на ту саму задачу
    for (const taskAttempts of byTask.values()) {
      if (taskAttempts.length < 2) continue;
      const hadFailFirst = !taskAttempts[0].isCorrect;
      if (!hadFailFirst) continue;

      const avgDeltaMs =
        (taskAttempts[taskAttempts.length - 1].createdAt.getTime() -
          taskAttempts[0].createdAt.getTime()) /
        (taskAttempts.length - 1);

      const eventuallyPassed = taskAttempts.some((a) => a.isCorrect);
      const hasRapidGuess = taskAttempts.some((a) => (a.pGuessUsed ?? 0) >= 0.75);

      if (eventuallyPassed && avgDeltaMs >= 10000 && !hasRapidGuess) {
        iterativeSignals += 1;
      } else if (avgDeltaMs < 8000 || (hasRapidGuess && taskAttempts.length >= 3)) {
        trialSignals += 1;
      }
    }

    if (iterativeSignals === 0 && trialSignals === 0) return 'UNKNOWN';
    if (iterativeSignals > 0 && trialSignals > 0) return 'MIXED';
    return iterativeSignals > trialSignals ? 'ITERATIVE_REFINEMENT' : 'TRIAL_AND_ERROR';
  }

  /**
   * Дельта автономності між режимом TRAINING (із підручником) та GRADED (Study Lock).
   * Повертає TRAINING_accuracy - GRADED_accuracy (позитивне значення = просідання без підказок).
   */
  private static computeTrainingVsGradedDelta(
    attempts: DiagnosisAttemptInput[],
  ): number | null {
    const training = attempts.filter((a) => (a.integrityMode ?? 'TRAINING') === 'TRAINING');
    const graded = attempts.filter((a) => a.integrityMode === 'GRADED');
    if (training.length < 2 || graded.length < 2) {
      return null;
    }
    const trainAcc = meanAccuracy(training) ?? 0;
    const gradedAcc = meanAccuracy(graded) ?? 0;
    return round4(trainAcc - gradedAcc);
  }

  private static resolveAdaptiveStyle(
    confidence: ProfileConfidenceLevel,
    attempts: DiagnosisAttemptInput[],
    declarative: number | null,
    procedural: number | null,
    recovery: StudentThinkingProfileDto['errorRecoveryStrategy'],
    executionRuns: DiagnosisExecutionRunInput[],
  ): StudentThinkingProfileDto['adaptiveStyleHint'] {
    if (confidence === 'INSUFFICIENT_DATA') {
      return 'BALANCED';
    }

    const highSlipOrGuess = attempts.filter(
      (a) => (a.pGuessUsed ?? 0) >= 0.75 || (a.pSlipUsed ?? 0) >= 0.25,
    ).length;

    if (highSlipOrGuess / attempts.length >= 0.3) {
      return 'FAST_PACED';
    }

    if (
      recovery === 'ITERATIVE_REFINEMENT' ||
      executionRuns.length >= 4 ||
      (procedural !== null && declarative !== null && procedural - declarative >= 0.2)
    ) {
      return 'PRACTICAL_EXPERIMENTER';
    }

    if (declarative !== null && procedural !== null && declarative - procedural >= 0.2) {
      return 'SYSTEMIC_READER';
    }

    return 'BALANCED';
  }
}
