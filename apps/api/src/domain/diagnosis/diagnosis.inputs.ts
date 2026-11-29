import type {
  ArchiveBeforeResetDto,
  PracticeIntegrityMode,
  TaskDifficulty,
  TaskType,
} from '@sbc/types';

/**
 * Внутрішній чистий вхідний запис спроби для пост-обробки (`CONCEPT-05`).
 * Без залежностей від Prisma або NestJS.
 */
export interface DiagnosisAttemptInput {
  id: string;
  taskId: string;
  skillId: string;
  skillSlug?: string;
  skillTitle?: string;
  moduleId?: string | null;
  moduleTitle?: string | null;
  taskType: TaskType | string;
  difficulty: TaskDifficulty | string;
  isCorrect: boolean;
  pMasteryBefore: number;
  pMasteryAfter: number;
  pSlipUsed?: number | null;
  pGuessUsed?: number | null;
  adjustReasons?: string[];
  integrityMode?: PracticeIntegrityMode | string;
  selectedOptionId?: string | null;
  detectedMisconceptionTags?: string[];
  teacherReviewStatus?: string;
  studyUnitUrl?: string | null;
  topic?: string | null;
  subConcept?: string | null;
  createdAt: Date;
}

/**
 * Проміжний запуск коду (`RUN_CODE`) з Monaco
 */
export interface DiagnosisExecutionRunInput {
  taskId: string;
  runIndex: number;
  passedTests: number;
  totalTests: number;
  errorType?: string | null;
  diffChars?: number;
  createdAt: Date;
}

/**
 * Метадані вузла знань (SkillNode)
 */
export interface DiagnosisSkillNodeInput {
  id: string;
  slug: string;
  title: string;
  moduleId?: string | null;
  pMastery: number;
  studyUnitUrl?: string | null;
}

/**
 * Метадані модуля курсу
 */
export interface DiagnosisModuleInput {
  id: string;
  slug: string;
  title: string;
  orderIndex: number;
  theoryUrl?: string | null;
}

/**
 * Орієнтоване ребро залежності передумов (`prerequisiteId -> dependentSkillId`)
 */
export interface DiagnosisEdgeInput {
  prerequisiteId: string;
  dependentSkillId: string;
}

/**
 * Архівний запис ремедіації зі StudentActivityLog.payload.archiveBeforeReset
 */
export interface DiagnosisArchiveRoundInput {
  skillId?: string | null;
  eventType: string;
  createdAt: Date;
  archive?: ArchiveBeforeResetDto | null;
}
