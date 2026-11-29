import { DiagnosisService } from './diagnosis.service';
import { PrismaService } from '../../adapters/outbound/persistence/prisma.service';

describe('DiagnosisService (Phase 1.3)', () => {
  const mockPrisma: any = {
    user: {
      findFirst: jest.fn(),
    },
    course: {
      findFirst: jest.fn(),
      findUnique: jest.fn(),
    },
    studentDiagnosisSnapshot: {
      findUnique: jest.fn(),
      upsert: jest.fn(),
      deleteMany: jest.fn(),
    },
    bktHistory: {
      findMany: jest.fn(),
    },
    taskExecutionSnapshot: {
      count: jest.fn(),
      create: jest.fn(),
      findMany: jest.fn(),
    },
    studentActivityLog: {
      findMany: jest.fn(),
      deleteMany: jest.fn(),
    },
    skillNode: {
      findUnique: jest.fn(),
    },
  };

  const mockQueue: any = {
    add: jest.fn(),
  };

  let service: DiagnosisService;

  beforeEach(() => {
    jest.clearAllMocks();
    service = new DiagnosisService(mockPrisma as PrismaService, mockQueue);
  });

  it('enqueues debounced BullMQ job with unique jobId per user and course', async () => {
    await service.enqueuePostProcess('u1', 'course-1');
    expect(mockQueue.add).toHaveBeenCalledWith(
      'recompute-course-diagnosis',
      { studentId: 'u1', courseId: 'course-1' },
      expect.objectContaining({
        jobId: 'diagnosis-u1-course-1',
        delay: 5000,
      }),
    );
  });

  it('falls back to computing report synchronously when snapshot cache is missing and projects cleanly for STUDENT', async () => {
    mockPrisma.user.findFirst.mockResolvedValue({ id: 'u1', role: 'STUDENT' });
    mockPrisma.course.findFirst.mockResolvedValue({ id: 'c1', slug: 'js-dev' });
    mockPrisma.studentDiagnosisSnapshot.findUnique.mockResolvedValue(null);
    mockPrisma.course.findUnique.mockResolvedValue({
      id: 'c1',
      slug: 'js-dev',
      modules: [{ id: 'm1', slug: 'm1', title: 'Mod 1', orderIndex: 0, theoryUrl: '/courses/js-dev/m1/intro' }],
      skills: [
        {
          id: 's1',
          slug: 'vars',
          title: 'Variables',
          moduleId: 'm1',
          bktStates: [{ pMastery: 0.72 }],
          parentDependencies: [],
        },
      ],
    });
    mockPrisma.bktHistory.findMany.mockResolvedValue([
      {
        id: 'h1', userId: 'u1', skillId: 's1', taskId: 't1', pMasteryBefore: 0.2, pMasteryAfter: 0.5,
        isCorrect: true, pSlipUsed: 0.1, pGuessUsed: 0.2, adjustReasons: [], integrityMode: 'TRAINING',
        detectedMisconceptionTags: [], teacherReviewStatus: 'NONE', createdAt: new Date(1000),
        task: { id: 't1', taskType: 'SINGLE_CHOICE', difficulty: 'EASY', studyUnitUrl: '/courses/js-dev/m1/intro', topic: 'vars', subConcept: 'let' },
      },
      {
        id: 'h2', userId: 'u1', skillId: 's1', taskId: 't2', pMasteryBefore: 0.5, pMasteryAfter: 0.72,
        isCorrect: false, pSlipUsed: 0.1, pGuessUsed: 0.2, adjustReasons: [], integrityMode: 'GRADED',
        detectedMisconceptionTags: ['tdz'], teacherReviewStatus: 'NONE', createdAt: new Date(2000),
        task: { id: 't2', taskType: 'CODE', difficulty: 'MEDIUM', studyUnitUrl: '/courses/js-dev/m1/intro', topic: 'vars', subConcept: 'let' },
      },
    ]);
    mockPrisma.taskExecutionSnapshot.findMany.mockResolvedValue([]);
    mockPrisma.studentActivityLog.findMany.mockResolvedValue([]);
    mockPrisma.studentDiagnosisSnapshot.upsert.mockResolvedValue({});

    const report = await service.getMentalModelReport({
      studentId: 'u1',
      courseIdOrSlug: 'js-dev',
      scope: 'COURSE',
      viewRole: 'STUDENT',
    });

    expect(report.courseId).toBe('c1');
    expect(report.thinkingProfile.sampleSize).toBe(2);
    expect(report.thinkingProfile.trainingVsGradedDelta).toBeNull();
    expect(mockPrisma.studentDiagnosisSnapshot.upsert).toHaveBeenCalledTimes(1);
  });

  it('invalidates snapshots and wipes reset archive logs when mode is hard', async () => {
    mockPrisma.course.findFirst.mockResolvedValue({ id: 'c1', slug: 'js-dev' });
    await service.handleProgressReset({
      studentId: 'u1',
      courseSlug: 'js-dev',
      mode: 'hard',
    });

    expect(mockPrisma.studentDiagnosisSnapshot.deleteMany).toHaveBeenCalledWith({
      where: { userId: 'u1', courseId: 'c1' },
    });
    expect(mockPrisma.studentActivityLog.deleteMany).toHaveBeenCalledTimes(1);
  });
});
