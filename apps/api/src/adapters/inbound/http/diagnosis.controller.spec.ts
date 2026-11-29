import { DiagnosisController } from './diagnosis.controller';
import { DiagnosisService } from '../../../domain/diagnosis/diagnosis.service';

describe('DiagnosisController', () => {
  const mockReport: any = {
    studentId: 'u1',
    courseId: 'c1',
    scope: 'COURSE',
    generatedAt: '2026-11-29T17:00:00.000Z',
    thinkingProfile: {
      confidence: 'CONFIDENT_PROFILE',
      sampleSize: 10,
      coverage: {
        choiceCount: 5,
        codeCount: 5,
        essayCount: 0,
        supportsKnowingVsDoing: true,
        supports360Triangulation: false,
      },
      declarativeMastery: 0.8,
      proceduralMastery: 0.6,
      consistencyIndex: 1,
      sessionDynamic: 'STABLE_FOCUS',
      errorRecoveryStrategy: 'ITERATIVE_REFINEMENT',
      trainingVsGradedDelta: null,
      adaptiveStyleHint: 'BALANCED',
    },
    mentalModelNodes: [],
    rootCauseSummary: 'OK',
    nextStudyLinks: [],
  };

  const mockDiagnosisService = {
    getMentalModelReport: jest.fn().mockResolvedValue(mockReport),
    recordExecutionSnapshot: jest.fn().mockResolvedValue({ id: 'snap-1', runIndex: 1 }),
    getCrossCoursePortfolioReport: jest.fn().mockResolvedValue({ ...mockReport, scope: 'CROSS_COURSE' }),
    getCohortCourseAudit: jest.fn().mockResolvedValue({ courseId: 'c1', summaryHealthScore: 90 }),
  };

  let controller: DiagnosisController;

  beforeEach(() => {
    jest.clearAllMocks();
    controller = new DiagnosisController(mockDiagnosisService as unknown as DiagnosisService);
  });

  it('requests STUDENT projection on getMyCourseMentalModel', async () => {
    const res = await controller.getMyCourseMentalModel('js-dev', 'COURSE', undefined, 'u1', 'true');
    expect(mockDiagnosisService.getMentalModelReport).toHaveBeenCalledWith({
      studentId: 'u1',
      courseIdOrSlug: 'js-dev',
      scope: 'COURSE',
      scopeTargetId: undefined,
      refresh: true,
      viewRole: 'STUDENT',
    });
    expect(res.courseId).toBe('c1');
  });

  it('requests TEACHER projection on getStudentCourseMentalModel', async () => {
    await controller.getStudentCourseMentalModel('u1', 'c1', 'MODULE', 'm1', 'false');
    expect(mockDiagnosisService.getMentalModelReport).toHaveBeenCalledWith({
      studentId: 'u1',
      courseIdOrSlug: 'c1',
      scope: 'MODULE',
      scopeTargetId: 'm1',
      refresh: false,
      viewRole: 'TEACHER',
    });
  });

  it('forwards RUN_CODE snapshot to DiagnosisService', async () => {
    const res = await controller.recordExecutionSnapshot({
      userId: 'u1',
      taskId: 't1',
      passedTests: 3,
      totalTests: 5,
    });
    expect(mockDiagnosisService.recordExecutionSnapshot).toHaveBeenCalledWith(
      expect.objectContaining({ taskId: 't1', passedTests: 3, totalTests: 5 }),
    );
    expect(res).toEqual({ id: 'snap-1', runIndex: 1 });
  });

  it('requests STUDENT projection on getMyCrossCoursePortfolio', async () => {
    const res = await controller.getMyCrossCoursePortfolio('u1', 'true');
    expect(mockDiagnosisService.getCrossCoursePortfolioReport).toHaveBeenCalledWith({
      studentId: 'u1',
      refresh: true,
      viewRole: 'STUDENT',
    });
    expect(res.scope).toBe('CROSS_COURSE');
  });

  it('requests TEACHER projection on getStudentCrossCoursePortfolio and cohort audit', async () => {
    await controller.getStudentCrossCoursePortfolio('u1', 'false');
    expect(mockDiagnosisService.getCrossCoursePortfolioReport).toHaveBeenCalledWith({
      studentId: 'u1',
      refresh: false,
      viewRole: 'TEACHER',
    });

    const audit = await controller.getCourseCohortAudit('js-dev');
    expect(mockDiagnosisService.getCohortCourseAudit).toHaveBeenCalledWith('js-dev');
    expect(audit.summaryHealthScore).toBe(90);
  });
});
