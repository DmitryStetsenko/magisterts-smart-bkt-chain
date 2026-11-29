/**
 * Рівень деталізації (масштаб) ієрархічної пост-обробки (`CONCEPT-05`)
 */
export type DiagnosisScope = 'SESSION' | 'MODULE' | 'COURSE' | 'CROSS_COURSE';

/**
 * Когнітивний стан вузла в ментальній моделі учня
 */
export type MentalModelNodeState =
  | 'CONSOLIDATED'
  | 'FRAGILE'
  | 'DISTORTED'
  | 'UNFORMED';

/**
 * Динаміка концентрації та працездатності в межах сесії / тесту
 */
export type SessionDynamicPattern =
  | 'STABLE_FOCUS'
  | 'FATIGUE_DROP'
  | 'WARM_UP_LAG'
  | 'INSUFFICIENT_DATA';

/**
 * Шкала статистичної достатності вибірки (`Sample Size Confidence Guard`)
 */
export type ProfileConfidenceLevel =
  | 'INSUFFICIENT_DATA'
  | 'PRELIMINARY_SIGNAL'
  | 'CONFIDENT_PROFILE';

/**
 * Домінуючий шар помилок у практичних і текстових відповідях
 */
export type DominantErrorLayer =
  | 'SYNTAX'
  | 'EDGE_CASE'
  | 'CONCEPTUAL'
  | 'NONE';

/**
 * Покриття модальностей завдань у досліджуваній вибірці
 */
export interface ModalityCoverageDto {
  choiceCount: number;
  codeCount: number;
  essayCount: number;
  supportsKnowingVsDoing: boolean;
  supports360Triangulation: boolean;
}

/**
 * Розклад успішності за когнітивними рівнями таксономії Блума (`CONCEPT-04`)
 */
export interface BloomDepthVectorDto {
  rememberUnderstand: number | null; // EASY
  apply: number | null;              // MEDIUM
  analyzeEvaluate: number | null;    // HARD
}

/**
 * Профіль мислення учня (6 вимірних осей пост-обробки)
 */
export interface StudentThinkingProfileDto {
  confidence: ProfileConfidenceLevel;
  sampleSize: number;
  coverage: ModalityCoverageDto;
  declarativeMastery: number | null; // P_decl [0..1]
  proceduralMastery: number | null;  // P_proc [0..1]
  bloomDepth?: BloomDepthVectorDto;
  consistencyIndex: number;          // K_cons [0..1]
  sessionDynamic: SessionDynamicPattern;
  errorRecoveryStrategy: 'ITERATIVE_REFINEMENT' | 'TRIAL_AND_ERROR' | 'MIXED' | 'UNKNOWN';
  trainingVsGradedDelta: number | null;
  adaptiveStyleHint: 'SYSTEMIC_READER' | 'PRACTICAL_EXPERIMENTER' | 'FAST_PACED' | 'BALANCED';
}

/**
 * Кластер повторюваної омани за тегом дистрактора або помилки
 */
export interface MisconceptionClusterDto {
  tag: string;
  occurrences: number;
  recommendedStudyUrl?: string;
}

/**
 * Стан окремого концепту / навички в ментальній моделі учня
 */
export interface MentalModelNodeDto {
  conceptKey: string;
  label: string;
  moduleId?: string;
  state: MentalModelNodeState;
  masteryProbability: number;
  misconceptionClusters: MisconceptionClusterDto[];
  dominantErrorLayer: DominantErrorLayer;
}

/**
 * Виявлений крос-модульний ланцюг першопричини («Ефект доміно» за Skill DAG)
 */
export interface PrerequisiteDominoChainDto {
  originConceptKey: string;
  originModuleId: string;
  affectedDownstreamConcepts: string[];
  recommendedStudyUrl: string;
  explanation: string;
}

/**
 * Траєкторія еволюції учня від модуля до модуля в межах курсу
 */
export interface CourseEvolutionTrajectoryDto {
  modulesTimeline: Array<{
    moduleId: string;
    moduleTitle: string;
    declarativeMastery: number | null;
    proceduralMastery: number | null;
    autonomyDelta: number | null;
    syntaxErrorShare: number;
  }>;
  knowingDoingGapTrend: 'CONVERGING' | 'STABLE' | 'DIVERGING' | 'INSUFFICIENT_DATA';
  syntaxAutomationTrend: 'IMPROVING' | 'STABLE' | 'INSUFFICIENT_DATA';
}

/**
 * Надпредметний міжкурсовий портрет студента (`CROSS_COURSE` з Time Decay)
 */
export interface CrossCourseCognitiveSignatureDto {
  coursesAnalyzed: Array<{
    courseId: string;
    courseTitle: string;
    lastActivityAt: string;
    timeDecayWeight: number;
    knowingDoingBias: 'THEORY' | 'PRACTICE' | 'BALANCED' | 'UNKNOWN';
    dominantDynamic: SessionDynamicPattern;
  }>;
  persistentSessionPattern: SessionDynamicPattern;
  metaLearningTransfer: 'POSITIVE_GROWTH' | 'STABLE' | 'INSUFFICIENT_DATA';
  dominantModalityAffinity: 'ALGORITHMIC_PRACTICAL' | 'CONCEPTUAL_ANALYTICAL' | 'VERBAL_REASONING' | 'BALANCED';
}

/**
 * Легковагий архів стану перед скиданням для таймлайну ремедіації (`StudentActivityLog.payload`)
 */
export interface ArchiveBeforeResetDto {
  pMastery: number;
  attemptsCount: number;
  dominantMisconceptions: string[];
  knowingVsDoingGap?: string;
  archivedAt: string;
}

/**
 * Уніфікований звіт пост-обробки (`SESSION | MODULE | COURSE | CROSS_COURSE`)
 */
export interface StudentMentalModelReportDto {
  studentId: string;
  courseId?: string;
  scope: DiagnosisScope;
  scopeTargetId?: string;
  generatedAt: string;
  thinkingProfile: StudentThinkingProfileDto;
  mentalModelNodes: MentalModelNodeDto[];
  dominoChains?: PrerequisiteDominoChainDto[];
  evolutionTrajectory?: CourseEvolutionTrajectoryDto;
  crossCourseSignature?: CrossCourseCognitiveSignatureDto;
  rootCauseSummary: string;
  nextStudyLinks: Array<{ title: string; url: string }>;
}

/**
 * Результат когортного аудиту окремої компетенції та параграфа підручника (`CohortItemAnalyzer`)
 */
export interface CohortSkillAuditDto {
  skillId: string;
  skillSlug: string;
  skillTitle: string;
  moduleId?: string;
  moduleTitle?: string;
  studyUnitUrl?: string;
  totalStudents: number;
  totalAttempts: number;
  passRate: number;
  avgPMastery: number;
  dominantMisconceptions: Array<{ tag: string; count: number; share: number }>;
  studyUnitAlert: 'EFFECTIVE' | 'LOW_CLARITY_PARAGRAPH' | 'INSUFFICIENT_DATA';
}

/**
 * Психометричний аудит окремого завдання (індекс дискримінації D та калібрування складності)
 */
export interface CohortTaskDiscriminationDto {
  taskId: string;
  title: string;
  taskType: string;
  difficulty: string;
  skillSlug: string;
  attemptsCount: number;
  passRate: number;
  discriminationIndexD: number | null;
  qualityFlag:
    | 'VALID'
    | 'TOO_EASY'
    | 'TOO_HARD'
    | 'POOR_DISCRIMINATION'
    | 'INVERTED_DISCRIMINATION'
    | 'INSUFFICIENT_DATA';
  recommendation: string;
}

/**
 * Повний звіт когортного аудиту контенту курсу (`CONCEPT-04` / `BACKLOG-13` Етап 2)
 */
export interface CohortCourseAuditReportDto {
  courseId: string;
  courseSlug: string;
  courseTitle: string;
  generatedAt: string;
  studentsAnalyzed: number;
  totalAttemptsAnalyzed: number;
  summaryHealthScore: number;
  skillAudits: CohortSkillAuditDto[];
  taskAudits: CohortTaskDiscriminationDto[];
  topAlerts: string[];
}
