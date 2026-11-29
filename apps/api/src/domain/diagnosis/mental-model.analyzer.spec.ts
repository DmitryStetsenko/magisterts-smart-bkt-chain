import { MentalModelAnalyzer } from './mental-model.analyzer';
import type { DiagnosisAttemptInput, DiagnosisSkillNodeInput } from './diagnosis.inputs';

describe('MentalModelAnalyzer', () => {
  const skills: DiagnosisSkillNodeInput[] = [
    { id: 's-1', slug: 'vars', title: 'Variables & Scope', moduleId: 'm-1', pMastery: 0.91 },
    { id: 's-2', slug: 'loops', title: 'Loops & Indexing', moduleId: 'm-1', pMastery: 0.62, studyUnitUrl: '/courses/js/mod-1/loops' },
    { id: 's-3', slug: 'arrays', title: 'Array Methods', moduleId: 'm-2', pMastery: 0.88 },
  ];

  it('classifies CONSOLIDATED, DISTORTED (>=2 matching misconceptionTags), and FRAGILE (modality split)', () => {
    const attempts: DiagnosisAttemptInput[] = [
      // s-1: consolidated (passes both CHOICE and CODE, pMastery 0.91)
      {
        id: '1', taskId: 't1', skillId: 's-1', taskType: 'SINGLE_CHOICE', difficulty: 'EASY',
        isCorrect: true, pMasteryBefore: 0.5, pMasteryAfter: 0.8, createdAt: new Date(1000),
      },
      {
        id: '2', taskId: 't2', skillId: 's-1', taskType: 'CODE', difficulty: 'MEDIUM',
        isCorrect: true, pMasteryBefore: 0.8, pMasteryAfter: 0.91, createdAt: new Date(2000),
      },
      // s-2: 2 repeated off-by-one tags => DISTORTED + cluster count 2
      {
        id: '3', taskId: 't3', skillId: 's-2', taskType: 'SINGLE_CHOICE', difficulty: 'EASY',
        isCorrect: false, pMasteryBefore: 0.6, pMasteryAfter: 0.5,
        detectedMisconceptionTags: ['off-by-one'], createdAt: new Date(3000),
      },
      {
        id: '4', taskId: 't4', skillId: 's-2', taskType: 'CODE', difficulty: 'MEDIUM',
        isCorrect: false, pMasteryBefore: 0.5, pMasteryAfter: 0.4,
        detectedMisconceptionTags: ['off-by-one'], createdAt: new Date(4000),
      },
      // s-3: high choice accuracy (1.0) vs failing CODE (0.0) despite pMastery 0.88 => FRAGILE
      {
        id: '5', taskId: 't5', skillId: 's-3', taskType: 'SINGLE_CHOICE', difficulty: 'MEDIUM',
        isCorrect: true, pMasteryBefore: 0.7, pMasteryAfter: 0.9, createdAt: new Date(5000),
      },
      {
        id: '6', taskId: 't6', skillId: 's-3', taskType: 'CODE', difficulty: 'MEDIUM',
        isCorrect: false, pMasteryBefore: 0.9, pMasteryAfter: 0.88, createdAt: new Date(6000),
      },
    ];

    const nodes = MentalModelAnalyzer.analyzeNodes(attempts, skills);
    const byKey = new Map(nodes.map((n) => [n.conceptKey, n]));

    expect(byKey.get('vars')?.state).toBe('CONSOLIDATED');
    expect(byKey.get('vars')?.dominantErrorLayer).toBe('NONE');

    expect(byKey.get('loops')?.state).toBe('DISTORTED');
    expect(byKey.get('loops')?.misconceptionClusters[0]).toEqual({
      tag: 'off-by-one',
      occurrences: 2,
      recommendedStudyUrl: '/courses/js/mod-1/loops',
    });

    expect(byKey.get('arrays')?.state).toBe('FRAGILE');
  });

  it('detects SYNTAX vs EDGE_CASE dominant error layers from execution snapshots', () => {
    const attempts: DiagnosisAttemptInput[] = [
      {
        id: '10', taskId: 't-syn', skillId: 's-1', taskType: 'CODE', difficulty: 'EASY',
        isCorrect: false, pMasteryBefore: 0.4, pMasteryAfter: 0.3, createdAt: new Date(1000),
      },
      {
        id: '11', taskId: 't-edge', skillId: 's-3', taskType: 'CODE', difficulty: 'MEDIUM',
        isCorrect: false, pMasteryBefore: 0.7, pMasteryAfter: 0.6, createdAt: new Date(2000),
      },
    ];
    const runs = [
      { taskId: 't-syn', runIndex: 1, passedTests: 0, totalTests: 5, errorType: 'SyntaxError', createdAt: new Date(1000) },
      { taskId: 't-edge', runIndex: 1, passedTests: 4, totalTests: 5, errorType: 'AssertionError', createdAt: new Date(2000) },
    ];

    const nodes = MentalModelAnalyzer.analyzeNodes(attempts, skills, runs);
    const byKey = new Map(nodes.map((n) => [n.conceptKey, n]));
    expect(byKey.get('vars')?.dominantErrorLayer).toBe('SYNTAX');
    expect(byKey.get('arrays')?.dominantErrorLayer).toBe('EDGE_CASE');
  });
});
