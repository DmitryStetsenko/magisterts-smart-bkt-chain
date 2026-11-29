import { DiagnosisReportBuilder } from './diagnosis-report.builder';
import type {
  DiagnosisAttemptInput,
  DiagnosisModuleInput,
  DiagnosisSkillNodeInput,
} from './diagnosis.inputs';

describe('DiagnosisReportBuilder', () => {
  const skills: DiagnosisSkillNodeInput[] = [
    { id: 's1', slug: 'basics', title: 'Основи', moduleId: 'm1', pMastery: 0.9, studyUnitUrl: '/courses/js/m1/basics' },
  ];
  const modules: DiagnosisModuleInput[] = [
    { id: 'm1', slug: 'm1', title: 'Модуль 1', orderIndex: 0 },
  ];

  it('produces honest sample-size notice when attempts < 5 and projects safely for students', () => {
    const attempts: DiagnosisAttemptInput[] = [
      {
        id: 'a1', taskId: 't1', skillId: 's1', moduleId: 'm1', taskType: 'SINGLE_CHOICE', difficulty: 'EASY',
        isCorrect: true, pMasteryBefore: 0.2, pMasteryAfter: 0.5, integrityMode: 'TRAINING', createdAt: new Date(1000),
      },
      {
        id: 'a2', taskId: 't2', skillId: 's1', moduleId: 'm1', taskType: 'CODE', difficulty: 'EASY',
        isCorrect: true, pMasteryBefore: 0.5, pMasteryAfter: 0.7, integrityMode: 'GRADED', createdAt: new Date(2000),
      },
    ];

    const report = DiagnosisReportBuilder.buildReport({
      studentId: 'u1',
      courseId: 'c1',
      scope: 'COURSE',
      attempts,
      skills,
      modules,
      edges: [],
    });

    expect(report.thinkingProfile.confidence).toBe('INSUFFICIENT_DATA');
    expect(report.rootCauseSummary).toContain('щонайменше 5');

    const studentProjection = DiagnosisReportBuilder.projectForStudent({
      ...report,
      thinkingProfile: { ...report.thinkingProfile, trainingVsGradedDelta: 0.35 },
    });
    expect(studentProjection.thinkingProfile.trainingVsGradedDelta).toBeNull();
  });
});
