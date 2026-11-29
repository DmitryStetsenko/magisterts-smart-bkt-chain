import type { StudentMentalModelReportDto } from '@sbc/types';
import { DiagnosisNlgService } from './diagnosis-nlg.service';

describe('DiagnosisNlgService', () => {
  const service = new DiagnosisNlgService();
  const baseReport: StudentMentalModelReportDto = {
    studentId: 'u1',
    courseId: 'c1',
    scope: 'COURSE',
    generatedAt: new Date().toISOString(),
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
      declarativeMastery: 0.8,
      proceduralMastery: 0.5,
      consistencyIndex: 0.85,
      sessionDynamic: 'STABLE_FOCUS',
      errorRecoveryStrategy: 'ITERATIVE_REFINEMENT',
      trainingVsGradedDelta: 0.05,
      adaptiveStyleHint: 'SYSTEMIC_READER',
    },
    mentalModelNodes: [],
    rootCauseSummary: 'Детермінований шаблонний висновок.',
    nextStudyLinks: [],
  };

  it('returns deterministic fallback summary when GEMINI_API_KEY is absent', async () => {
    const prevKey = process.env.GEMINI_API_KEY;
    delete process.env.GEMINI_API_KEY;

    const result = await service.enhanceSummary(baseReport, 'TEACHER');
    expect(result).toBe('Детермінований шаблонний висновок.');

    if (prevKey !== undefined) {
      process.env.GEMINI_API_KEY = prevKey;
    }
  });
});
