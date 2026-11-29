import type { MentalModelNodeDto } from '@sbc/types';
import { CourseMacroAnalyzer } from './course-macro.analyzer';
import type {
  DiagnosisAttemptInput,
  DiagnosisEdgeInput,
  DiagnosisModuleInput,
  DiagnosisSkillNodeInput,
} from './diagnosis.inputs';

describe('CourseMacroAnalyzer', () => {
  it('detects Prerequisite Domino Chain (Origin Gap -> downstream affected skills)', () => {
    const skills: DiagnosisSkillNodeInput[] = [
      { id: 's1', slug: 'scope', title: 'Scope', moduleId: 'm1', pMastery: 0.4, studyUnitUrl: '/courses/js/m1/scope' },
      { id: 's2', slug: 'closures', title: 'Closures', moduleId: 'm2', pMastery: 0.5 },
      { id: 's3', slug: 'async', title: 'Async', moduleId: 'm3', pMastery: 0.45 },
    ];
    const nodes: MentalModelNodeDto[] = [
      { conceptKey: 'scope', label: 'Scope', moduleId: 'm1', state: 'DISTORTED', masteryProbability: 0.4, misconceptionClusters: [], dominantErrorLayer: 'CONCEPTUAL' },
      { conceptKey: 'closures', label: 'Closures', moduleId: 'm2', state: 'FRAGILE', masteryProbability: 0.5, misconceptionClusters: [], dominantErrorLayer: 'CONCEPTUAL' },
      { conceptKey: 'async', label: 'Async', moduleId: 'm3', state: 'UNFORMED', masteryProbability: 0.45, misconceptionClusters: [], dominantErrorLayer: 'CONCEPTUAL' },
    ];
    const edges: DiagnosisEdgeInput[] = [
      { prerequisiteId: 's1', dependentSkillId: 's2' },
      { prerequisiteId: 's2', dependentSkillId: 's3' },
    ];

    const chains = CourseMacroAnalyzer.detectDominoChains(nodes, skills, edges);
    expect(chains.length).toBeGreaterThanOrEqual(1);
    expect(chains[0].originConceptKey).toBe('scope');
    expect(chains[0].affectedDownstreamConcepts).toEqual(['closures', 'async']);
    expect(chains[0].recommendedStudyUrl).toBe('/courses/js/m1/scope');
  });

  it('builds module timeline showing CONVERGING Knowing/Doing gap & IMPROVING syntax automation', () => {
    const modules: DiagnosisModuleInput[] = [
      { id: 'm1', slug: 'm1', title: 'Модуль 1', orderIndex: 0 },
      { id: 'm2', slug: 'm2', title: 'Модуль 2', orderIndex: 1 },
    ];
    const attempts: DiagnosisAttemptInput[] = [
      // M1: Choice pass (1.0), Code fail with syntax error (0.0) -> gap = 1.0, syntaxErrorShare = 1.0
      {
        id: '1', taskId: 'tm1-c', skillId: 's1', moduleId: 'm1', taskType: 'SINGLE_CHOICE', difficulty: 'EASY',
        isCorrect: true, pMasteryBefore: 0.3, pMasteryAfter: 0.6, createdAt: new Date(1000),
      },
      {
        id: '2', taskId: 'tm1-code', skillId: 's1', moduleId: 'm1', taskType: 'CODE', difficulty: 'EASY',
        isCorrect: false, pMasteryBefore: 0.6, pMasteryAfter: 0.4, createdAt: new Date(2000),
      },
      // M2: Choice pass (1.0), Code pass (1.0) -> gap = 0.0, syntaxErrorShare = 0.0
      {
        id: '3', taskId: 'tm2-c', skillId: 's2', moduleId: 'm2', taskType: 'SINGLE_CHOICE', difficulty: 'MEDIUM',
        isCorrect: true, pMasteryBefore: 0.4, pMasteryAfter: 0.75, createdAt: new Date(3000),
      },
      {
        id: '4', taskId: 'tm2-code', skillId: 's2', moduleId: 'm2', taskType: 'CODE', difficulty: 'MEDIUM',
        isCorrect: true, pMasteryBefore: 0.75, pMasteryAfter: 0.9, createdAt: new Date(4000),
      },
    ];
    const runs = [
      { taskId: 'tm1-code', runIndex: 1, passedTests: 0, totalTests: 3, errorType: 'SyntaxError', createdAt: new Date(2000) },
    ];

    const traj = CourseMacroAnalyzer.buildEvolutionTrajectory(attempts, modules, runs);
    expect(traj.modulesTimeline).toHaveLength(2);
    expect(traj.knowingDoingGapTrend).toBe('CONVERGING');
    expect(traj.syntaxAutomationTrend).toBe('IMPROVING');
  });
});
