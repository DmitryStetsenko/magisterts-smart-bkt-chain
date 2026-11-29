import type { StudentMentalModelReportDto } from '@sbc/types';
import { CrossCourseSignatureAnalyzer } from './cross-course-signature.analyzer';
import type { CrossCourseInputItem } from './diagnosis.inputs';

function makeCourseReport(
  overrides: Partial<StudentMentalModelReportDto['thinkingProfile']>,
  courseId = 'c1',
): StudentMentalModelReportDto {
  return {
    studentId: 'u1',
    courseId,
    scope: 'COURSE',
    generatedAt: '2026-11-29T10:00:00.000Z',
    thinkingProfile: {
      confidence: 'CONFIDENT_PROFILE',
      sampleSize: 12,
      coverage: {
        choiceCount: 6,
        codeCount: 6,
        essayCount: 0,
        supportsKnowingVsDoing: true,
        supports360Triangulation: false,
      },
      declarativeMastery: 0.75,
      proceduralMastery: 0.7,
      consistencyIndex: 0.8,
      sessionDynamic: 'STABLE_FOCUS',
      errorRecoveryStrategy: 'MIXED',
      trainingVsGradedDelta: 0.05,
      adaptiveStyleHint: 'BALANCED',
      ...overrides,
    },
    mentalModelNodes: [
      {
        conceptKey: `${courseId}-skill-1`,
        label: 'Base Skill',
        state: 'CONSOLIDATED',
        masteryProbability: 0.88,
        misconceptionClusters: [],
        dominantErrorLayer: 'NONE',
      },
    ],
    rootCauseSummary: 'Summary',
    nextStudyLinks: [{ title: 'Theory', url: `/courses/${courseId}/m1` }],
  };
}

describe('CrossCourseSignatureAnalyzer', () => {
  it('applies Time Decay weights, detects Meta-Learning Transfer & persistent dynamic across 2+ courses', () => {
    const now = new Date('2026-11-29T12:00:00.000Z');
    const oldDate = new Date('2026-07-01T12:00:00.000Z'); // ~151 days ago
    const recentDate = new Date('2026-11-28T12:00:00.000Z'); // 1 day ago

    const courses: CrossCourseInputItem[] = [
      {
        courseId: 'c-old',
        courseSlug: 'js-base',
        courseTitle: 'JS Base',
        firstActivityAt: oldDate,
        lastActivityAt: oldDate,
        report: makeCourseReport(
          {
            declarativeMastery: 0.45,
            proceduralMastery: 0.4,
            consistencyIndex: 0.65,
            sessionDynamic: 'FATIGUE_DROP',
            errorRecoveryStrategy: 'TRIAL_AND_ERROR',
          },
          'c-old',
        ),
      },
      {
        courseId: 'c-new',
        courseSlug: 'ts-algo',
        courseTitle: 'TS Algorithms',
        firstActivityAt: new Date('2026-11-15T12:00:00.000Z'),
        lastActivityAt: recentDate,
        report: makeCourseReport(
          {
            declarativeMastery: 0.9,
            proceduralMastery: 0.92,
            consistencyIndex: 0.95,
            sessionDynamic: 'STABLE_FOCUS',
            errorRecoveryStrategy: 'ITERATIVE_REFINEMENT',
          },
          'c-new',
        ),
      },
    ];

    const portfolio = CrossCourseSignatureAnalyzer.buildPortfolioReport({
      studentId: 'u1',
      courses,
      now,
    });

    expect(portfolio.scope).toBe('CROSS_COURSE');
    expect(portfolio.scopeTargetId).toBe('PORTFOLIO');
    expect(portfolio.crossCourseSignature?.coursesAnalyzed).toHaveLength(2);
    const [oldSummary, newSummary] =
      portfolio.crossCourseSignature!.coursesAnalyzed;
    expect(oldSummary.timeDecayWeight).toBeLessThan(0.25);
    expect(newSummary.timeDecayWeight).toBeGreaterThan(0.95);
    expect(portfolio.crossCourseSignature?.metaLearningTransfer).toBe(
      'POSITIVE_GROWTH',
    );
    expect(portfolio.crossCourseSignature?.persistentSessionPattern).toBe(
      'STABLE_FOCUS',
    );
    // Due to Time Decay weighting, weighted accuracy reflects recent strong mastery (> 0.75)
    expect(portfolio.thinkingProfile.proceduralMastery!).toBeGreaterThan(0.75);
  });

  it('gracefully handles fewer than 2 courses with INSUFFICIENT_DATA transfer status', () => {
    const courses: CrossCourseInputItem[] = [
      {
        courseId: 'c1',
        courseSlug: 'js',
        courseTitle: 'JavaScript',
        firstActivityAt: new Date('2026-11-28T10:00:00.000Z'),
        lastActivityAt: new Date('2026-11-29T10:00:00.000Z'),
        report: makeCourseReport({}, 'c1'),
      },
    ];

    const portfolio = CrossCourseSignatureAnalyzer.buildPortfolioReport({
      studentId: 'u1',
      courses,
      now: new Date('2026-11-29T12:00:00.000Z'),
    });

    expect(portfolio.crossCourseSignature?.metaLearningTransfer).toBe(
      'INSUFFICIENT_DATA',
    );
    expect(portfolio.rootCauseSummary).toContain('щонайменше з 2 курсів');
  });
});
