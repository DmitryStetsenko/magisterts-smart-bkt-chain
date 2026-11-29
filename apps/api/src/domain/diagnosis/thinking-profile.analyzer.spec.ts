import { ThinkingProfileAnalyzer } from './thinking-profile.analyzer';
import type { DiagnosisAttemptInput } from './diagnosis.inputs';

function makeAttempt(
  overrides: Partial<DiagnosisAttemptInput> & { index?: number } = {},
): DiagnosisAttemptInput {
  const idx = overrides.index ?? 0;
  return {
    id: `att-${idx}`,
    taskId: overrides.taskId ?? `task-${idx}`,
    skillId: overrides.skillId ?? 'skill-1',
    moduleId: 'mod-1',
    taskType: overrides.taskType ?? 'SINGLE_CHOICE',
    difficulty: overrides.difficulty ?? 'MEDIUM',
    isCorrect: overrides.isCorrect ?? true,
    pMasteryBefore: 0.4,
    pMasteryAfter: 0.65,
    integrityMode: overrides.integrityMode ?? 'TRAINING',
    createdAt: overrides.createdAt ?? new Date(1_700_000_000_000 + idx * 30_000),
    ...overrides,
  };
}

describe('ThinkingProfileAnalyzer', () => {
  it('enforces INSUFFICIENT_DATA guard when sample size < 5 and filters ANNULLED records', () => {
    const attempts = [
      makeAttempt({ index: 0, isCorrect: true }),
      makeAttempt({ index: 1, isCorrect: false }),
      makeAttempt({ index: 2, isCorrect: true }),
      makeAttempt({ index: 3, isCorrect: true, teacherReviewStatus: 'ANNULLED' }),
    ];

    const res = ThinkingProfileAnalyzer.analyze(attempts);
    expect(res.sampleSize).toBe(3);
    expect(res.confidence).toBe('INSUFFICIENT_DATA');
    expect(res.sessionDynamic).toBe('INSUFFICIENT_DATA');
  });

  it('works cleanly on CHOICE-only quizzes without essays or code', () => {
    const attempts = Array.from({ length: 6 }, (_, i) =>
      makeAttempt({ index: i, taskType: 'SINGLE_CHOICE', isCorrect: i < 5 }),
    );
    const res = ThinkingProfileAnalyzer.analyze(attempts);
    expect(res.confidence).toBe('PRELIMINARY_SIGNAL');
    expect(res.coverage.supportsKnowingVsDoing).toBe(false);
    expect(res.declarativeMastery).toBeCloseTo(5 / 6, 3);
    expect(res.proceduralMastery).toBeNull();
  });

  it('computes Knowing vs Doing, CONFIDENT_PROFILE, K_cons inversion, and TRAINING vs GRADED delta', () => {
    const attempts: DiagnosisAttemptInput[] = [
      // 5 declarative (all pass -> 1.0), including 1 EASY fail for inversion later? Let's keep 4 pass + 1 easy fail
      makeAttempt({ index: 0, taskType: 'SINGLE_CHOICE', difficulty: 'EASY', isCorrect: false }),
      makeAttempt({ index: 1, taskType: 'SINGLE_CHOICE', difficulty: 'MEDIUM', isCorrect: true }),
      makeAttempt({ index: 2, taskType: 'SINGLE_CHOICE', difficulty: 'MEDIUM', isCorrect: true }),
      makeAttempt({ index: 3, taskType: 'TEXT_ESSAY', difficulty: 'MEDIUM', isCorrect: true }),
      makeAttempt({ index: 4, taskType: 'SINGLE_CHOICE', difficulty: 'HARD', isCorrect: true }),
      // 5 CODE attempts in GRADED (1 pass -> 0.2) -> big gap + big TRAINING vs GRADED delta
      makeAttempt({ index: 5, taskType: 'CODE', difficulty: 'MEDIUM', isCorrect: false, integrityMode: 'GRADED' }),
      makeAttempt({ index: 6, taskType: 'CODE', difficulty: 'MEDIUM', isCorrect: false, integrityMode: 'GRADED' }),
      makeAttempt({ index: 7, taskType: 'CODE', difficulty: 'MEDIUM', isCorrect: false, integrityMode: 'GRADED' }),
      makeAttempt({ index: 8, taskType: 'CODE', difficulty: 'MEDIUM', isCorrect: false, integrityMode: 'GRADED' }),
      makeAttempt({ index: 9, taskType: 'CODE', difficulty: 'HARD', isCorrect: true, integrityMode: 'GRADED' }),
    ];

    const res = ThinkingProfileAnalyzer.analyze(attempts);
    expect(res.confidence).toBe('CONFIDENT_PROFILE');
    expect(res.coverage.supportsKnowingVsDoing).toBe(true);
    expect(res.coverage.supports360Triangulation).toBe(true);
    expect(res.declarativeMastery).toBe(0.8);
    expect(res.proceduralMastery).toBe(0.2);
    expect(res.consistencyIndex).toBe(0); // 1 skill, EASY failed + HARD passed -> 1 inversion
    expect(res.trainingVsGradedDelta).toBeCloseTo(0.6, 3);
  });

  it('detects FATIGUE_DROP and WARM_UP_LAG session dynamics accurately', () => {
    const fatigueAttempts = Array.from({ length: 10 }, (_, i) =>
      makeAttempt({
        index: i,
        taskType: i % 2 === 0 ? 'SINGLE_CHOICE' : 'CODE',
        isCorrect: i < 7, // Start & middle pass, last 3 fail
      }),
    );
    expect(ThinkingProfileAnalyzer.analyze(fatigueAttempts).sessionDynamic).toBe('FATIGUE_DROP');

    const warmUpAttempts = Array.from({ length: 10 }, (_, i) =>
      makeAttempt({
        index: i,
        taskType: i % 2 === 0 ? 'SINGLE_CHOICE' : 'CODE',
        isCorrect: i >= 3, // First 3 fail, middle & finish pass
      }),
    );
    expect(ThinkingProfileAnalyzer.analyze(warmUpAttempts).sessionDynamic).toBe('WARM_UP_LAG');
  });

  it('distinguishes ITERATIVE_REFINEMENT via RUN_CODE progress from TRIAL_AND_ERROR', () => {
    const iterativeAttempts = [
      makeAttempt({ index: 0, taskId: 'code-1', taskType: 'CODE', isCorrect: false }),
      makeAttempt({ index: 1, taskId: 'code-1', taskType: 'CODE', isCorrect: true }),
    ];
    const runs = [
      { taskId: 'code-1', runIndex: 1, passedTests: 1, totalTests: 5, createdAt: new Date(1000) },
      { taskId: 'code-1', runIndex: 2, passedTests: 5, totalTests: 5, createdAt: new Date(25000) },
    ];
    expect(ThinkingProfileAnalyzer.analyze(iterativeAttempts, runs).errorRecoveryStrategy).toBe(
      'ITERATIVE_REFINEMENT',
    );

    const rapidTrial = [
      makeAttempt({
        index: 0,
        taskId: 'q-1',
        isCorrect: false,
        pGuessUsed: 0.85,
        createdAt: new Date(1000),
      }),
      makeAttempt({
        index: 1,
        taskId: 'q-1',
        isCorrect: false,
        pGuessUsed: 0.85,
        createdAt: new Date(3000),
      }),
      makeAttempt({
        index: 2,
        taskId: 'q-1',
        isCorrect: true,
        pGuessUsed: 0.85,
        createdAt: new Date(5000),
      }),
    ];
    expect(ThinkingProfileAnalyzer.analyze(rapidTrial).errorRecoveryStrategy).toBe(
      'TRIAL_AND_ERROR',
    );
  });
});
