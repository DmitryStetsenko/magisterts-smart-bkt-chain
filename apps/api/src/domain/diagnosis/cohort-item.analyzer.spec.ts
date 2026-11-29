import { CohortItemAnalyzer } from './cohort-item.analyzer';
import type {
  CohortAttemptRecordInput,
  CohortSkillMetaInput,
  CohortTaskMetaInput,
} from './diagnosis.inputs';

describe('CohortItemAnalyzer', () => {
  it('detects LOW_CLARITY_PARAGRAPH and computes positive/inverted discrimination index D', () => {
    const skills: CohortSkillMetaInput[] = [
      {
        id: 'sk1',
        slug: 'loops',
        title: 'Цикли',
        moduleId: 'm1',
        moduleTitle: 'Модуль 1',
        studyUnitUrl: '/courses/js/m1',
        bktMasteries: [0.35, 0.4, 0.45, 0.3],
      },
    ];

    const tasks: CohortTaskMetaInput[] = [
      {
        id: 't-good',
        title: 'Цикл for з умовою',
        taskType: 'CODE',
        difficulty: 'MEDIUM',
        skillId: 'sk1',
        skillSlug: 'loops',
      },
      {
        id: 't-inverted',
        title: 'Плутане питання',
        taskType: 'SINGLE_CHOICE',
        difficulty: 'EASY',
        skillId: 'sk1',
        skillSlug: 'loops',
      },
    ];

    const attempts: CohortAttemptRecordInput[] = [
      // Top students u1 (3/4=0.75) & u2 (2/3=0.67) pass t-good, while Bottom u3 (1/3=0.33) & u4 (1/4=0.25) fail t-good
      { userId: 'u1', taskId: 't-good', skillId: 'sk1', isCorrect: true, createdAt: new Date() },
      { userId: 'u1', taskId: 't-good', skillId: 'sk1', isCorrect: true, createdAt: new Date() },
      { userId: 'u1', taskId: 't-good', skillId: 'sk1', isCorrect: true, createdAt: new Date() },
      { userId: 'u2', taskId: 't-good', skillId: 'sk1', isCorrect: true, createdAt: new Date() },
      { userId: 'u2', taskId: 't-good', skillId: 'sk1', isCorrect: true, createdAt: new Date() },
      { userId: 'u3', taskId: 't-good', skillId: 'sk1', isCorrect: true, createdAt: new Date() },
      { userId: 'u3', taskId: 't-good', skillId: 'sk1', isCorrect: false, detectedMisconceptionTags: ['off-by-one'], createdAt: new Date() },
      { userId: 'u4', taskId: 't-good', skillId: 'sk1', isCorrect: false, detectedMisconceptionTags: ['off-by-one'], createdAt: new Date() },
      { userId: 'u4', taskId: 't-good', skillId: 'sk1', isCorrect: false, detectedMisconceptionTags: ['off-by-one'], createdAt: new Date() },
      { userId: 'u4', taskId: 't-good', skillId: 'sk1', isCorrect: false, detectedMisconceptionTags: ['off-by-one'], createdAt: new Date() },
      // On t-inverted, strongest student u1 fails (0.0) while weakest student u4 passes (1.0) -> D = -1 < 0
      { userId: 'u1', taskId: 't-inverted', skillId: 'sk1', isCorrect: false, detectedMisconceptionTags: ['off-by-one'], createdAt: new Date() },
      { userId: 'u2', taskId: 't-inverted', skillId: 'sk1', isCorrect: false, detectedMisconceptionTags: ['off-by-one'], createdAt: new Date() },
      { userId: 'u3', taskId: 't-inverted', skillId: 'sk1', isCorrect: false, createdAt: new Date() },
      { userId: 'u4', taskId: 't-inverted', skillId: 'sk1', isCorrect: true, createdAt: new Date() },
    ];

    const audit = CohortItemAnalyzer.analyzeCourse({
      courseId: 'c1',
      courseSlug: 'js',
      courseTitle: 'JavaScript',
      skills,
      tasks,
      attempts,
    });

    expect(audit.studentsAnalyzed).toBe(4);
    expect(audit.skillAudits[0].studyUnitAlert).toBe('LOW_CLARITY_PARAGRAPH');
    expect(audit.skillAudits[0].dominantMisconceptions[0].tag).toBe('off-by-one');

    const goodTask = audit.taskAudits.find((t) => t.taskId === 't-good')!;
    const badTask = audit.taskAudits.find((t) => t.taskId === 't-inverted')!;

    expect(goodTask.discriminationIndexD).toBeGreaterThan(0.5);
    expect(goodTask.qualityFlag).toBe('VALID');

    expect(badTask.discriminationIndexD).toBeLessThan(0);
    expect(badTask.qualityFlag).toBe('INVERTED_DISCRIMINATION');
    expect(audit.summaryHealthScore).toBeLessThan(100);
    expect(audit.topAlerts.length).toBeGreaterThan(0);
  });
});
