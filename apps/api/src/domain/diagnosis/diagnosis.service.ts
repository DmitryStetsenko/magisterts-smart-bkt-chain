import { Injectable, Logger, NotFoundException, Optional } from '@nestjs/common';
import { InjectQueue } from '@nestjs/bullmq';
import { Queue } from 'bullmq';
import type {
  ArchiveBeforeResetDto,
  DiagnosisScope,
  StudentMentalModelReportDto,
} from '@sbc/types';
import { PrismaService } from '../../adapters/outbound/persistence/prisma.service';
import { DIAGNOSIS_QUEUE_NAME } from '../../adapters/outbound/queue/evaluation-queue.module';
import { DiagnosisReportBuilder } from './diagnosis-report.builder';
import type {
  DiagnosisArchiveRoundInput,
  DiagnosisAttemptInput,
  DiagnosisEdgeInput,
  DiagnosisExecutionRunInput,
  DiagnosisModuleInput,
  DiagnosisSkillNodeInput,
} from './diagnosis.inputs';

export interface GetMentalModelParams {
  studentId?: string;
  courseIdOrSlug: string;
  scope?: DiagnosisScope;
  scopeTargetId?: string;
  refresh?: boolean;
  viewRole?: 'STUDENT' | 'TEACHER';
}

export interface RecordExecutionSnapshotParams {
  userId?: string;
  taskId: string;
  passedTests: number;
  totalTests: number;
  errorType?: string;
  codeLength?: number;
  diffChars?: number;
}

@Injectable()
export class DiagnosisService {
  private readonly logger = new Logger(DiagnosisService.name);

  constructor(
    private readonly prisma: PrismaService,
    @Optional()
    @InjectQueue(DIAGNOSIS_QUEUE_NAME)
    private readonly diagnosisQueue?: Queue,
  ) {}

  /**
   * Постановка фонової задачі пост-обробки в BullMQ з дедуплікацією та затримкою (debounce 5 с),
   * щоб серія швидких спроб не спричиняла шторм перерахунків.
   */
  async enqueuePostProcess(studentId: string, courseId?: string | null): Promise<void> {
    if (!courseId || !this.diagnosisQueue) {
      return;
    }

    const sanitizedCourseId = courseId.replace(/[:\s]/g, '_');
    const jobId = `diagnosis-${studentId}-${sanitizedCourseId}`;

    try {
      await this.diagnosisQueue.add(
        'recompute-course-diagnosis',
        { studentId, courseId },
        {
          jobId,
          delay: 5000,
          removeOnComplete: true,
          removeOnFail: true,
        },
      );
    } catch (err) {
      this.logger.warn(
        `Unable to enqueue diagnosis job (${jobId}); synchronous GET fallback stays active: ${(err as Error).message}`,
      );
    }
  }

  /**
   * Запис проміжного прогону коду (`RUN_CODE`) у Monaco для аналізу стратегії корекції
   * та еволюції налагодження (`CONCEPT-04` / `CONCEPT-05`).
   */
  async recordExecutionSnapshot(params: RecordExecutionSnapshotParams) {
    const user = await this.resolveStudent(params.userId);
    const prevCount = await this.prisma.taskExecutionSnapshot.count({
      where: { userId: user.id, taskId: params.taskId },
    });

    return this.prisma.taskExecutionSnapshot.create({
      data: {
        userId: user.id,
        taskId: params.taskId,
        runIndex: prevCount + 1,
        passedTests: params.passedTests,
        totalTests: params.totalTests,
        errorType: params.errorType ?? null,
        codeLength: params.codeLength ?? 0,
        diffChars: params.diffChars ?? 0,
      },
    });
  }

  /**
   * Отримання звіту Профілю мислення та Ментальної моделі (кеш + синхронний fallback).
   */
  async getMentalModelReport(
    params: GetMentalModelParams,
  ): Promise<StudentMentalModelReportDto> {
    const user = await this.resolveStudent(params.studentId);
    const course = await this.resolveCourse(params.courseIdOrSlug);
    const scope: DiagnosisScope = params.scope || 'COURSE';
    const scopeTargetId = this.resolveTargetId(scope, course.id, params.scopeTargetId);

    if (!params.refresh) {
      const cached = await this.prisma.studentDiagnosisSnapshot.findUnique({
        where: {
          userId_scope_scopeTargetId: {
            userId: user.id,
            scope: scope as any,
            scopeTargetId,
          },
        },
      });

      if (cached?.payloadJson) {
        const report = cached.payloadJson as unknown as StudentMentalModelReportDto;
        return params.viewRole === 'STUDENT'
          ? DiagnosisReportBuilder.projectForStudent(report)
          : report;
      }
    }

    const report = await this.recomputeAndPersistReport({
      studentId: user.id,
      courseId: course.id,
      scope,
      scopeTargetId,
    });

    return params.viewRole === 'STUDENT'
      ? DiagnosisReportBuilder.projectForStudent(report)
      : report;
  }

  /**
   * Детермінований перерахунок та збереження `StudentDiagnosisSnapshot` у PostgreSQL.
   */
  async recomputeAndPersistReport(params: {
    studentId: string;
    courseId: string;
    scope?: DiagnosisScope;
    scopeTargetId?: string;
  }): Promise<StudentMentalModelReportDto> {
    const scope: DiagnosisScope = params.scope || 'COURSE';
    const scopeTargetId = this.resolveTargetId(
      scope,
      params.courseId,
      params.scopeTargetId,
    );

    const courseWithGraph = await this.prisma.course.findUnique({
      where: { id: params.courseId },
      include: {
        modules: {
          orderBy: { orderIndex: 'asc' },
        },
        skills: {
          include: {
            bktStates: {
              where: { userId: params.studentId },
            },
            parentDependencies: true,
          },
        },
      },
    });

    if (!courseWithGraph) {
      throw new NotFoundException(`Course ${params.courseId} not found`);
    }

    const skillIds = courseWithGraph.skills.map((s) => s.id);

    const [histories, executionSnapshots, resetLogs] = await Promise.all([
      this.prisma.bktHistory.findMany({
        where: {
          userId: params.studentId,
          skillId: { in: skillIds },
        },
        include: {
          task: {
            select: {
              id: true,
              taskType: true,
              difficulty: true,
              studyUnitUrl: true,
              topic: true,
              subConcept: true,
            },
          },
        },
        orderBy: { createdAt: 'asc' },
      }),
      this.prisma.taskExecutionSnapshot.findMany({
        where: {
          userId: params.studentId,
          task: { skillId: { in: skillIds } },
        },
        orderBy: { createdAt: 'asc' },
      }),
      this.prisma.studentActivityLog.findMany({
        where: {
          userId: params.studentId,
          eventType: { in: ['STUDENT_SKILL_RESET', 'TEACHER_MODULE_REVOKED'] },
        },
        orderBy: { createdAt: 'asc' },
      }),
    ]);

    const moduleById = new Map(courseWithGraph.modules.map((m) => [m.id, m]));
    const skillById = new Map(courseWithGraph.skills.map((s) => [s.id, s]));

    const attempts: DiagnosisAttemptInput[] = histories
      .filter((h) => Boolean(h.taskId && h.task))
      .map((h) => {
        const skill = skillById.get(h.skillId);
        const mod = skill?.moduleId ? moduleById.get(skill.moduleId) : undefined;
        return {
          id: h.id,
          taskId: h.taskId!,
          skillId: h.skillId,
          skillSlug: skill?.slug,
          skillTitle: skill?.title,
          moduleId: skill?.moduleId ?? null,
          moduleTitle: mod?.title ?? null,
          taskType: h.task!.taskType,
          difficulty: h.task!.difficulty,
          isCorrect: h.isCorrect,
          pMasteryBefore: h.pMasteryBefore,
          pMasteryAfter: h.pMasteryAfter,
          pSlipUsed: h.pSlipUsed,
          pGuessUsed: h.pGuessUsed,
          adjustReasons: h.adjustReasons,
          integrityMode: (h as any).integrityMode || 'TRAINING',
          selectedOptionId: (h as any).selectedOptionId ?? null,
          detectedMisconceptionTags: (h as any).detectedMisconceptionTags ?? [],
          teacherReviewStatus: h.teacherReviewStatus,
          studyUnitUrl: h.task!.studyUnitUrl,
          topic: h.task!.topic,
          subConcept: h.task!.subConcept,
          createdAt: h.createdAt,
        };
      });

    const skills: DiagnosisSkillNodeInput[] = courseWithGraph.skills.map((s) => ({
      id: s.id,
      slug: s.slug,
      title: s.title,
      moduleId: s.moduleId,
      pMastery: s.bktStates[0]?.pMastery ?? 0.1,
      studyUnitUrl: s.moduleId ? (moduleById.get(s.moduleId)?.theoryUrl ?? null) : null,
    }));

    const modules: DiagnosisModuleInput[] = courseWithGraph.modules.map((m) => ({
      id: m.id,
      slug: m.slug,
      title: m.title,
      orderIndex: m.orderIndex,
      theoryUrl: m.theoryUrl,
    }));

    const edges: DiagnosisEdgeInput[] = courseWithGraph.skills.flatMap((s) =>
      s.parentDependencies.map((dep) => ({
        prerequisiteId: dep.parentSkillId,
        dependentSkillId: dep.childSkillId,
      })),
    );

    // При scope === 'SESSION' виділяємо останню активну сесію навчання (розрив <= 45 хв між спробами)
    let effectiveAttempts = attempts;
    if (scope === 'SESSION' && attempts.length > 0) {
      const SESSION_GAP_MS = 45 * 60 * 1000;
      const latestSession: DiagnosisAttemptInput[] = [attempts[attempts.length - 1]];
      for (let i = attempts.length - 2; i >= 0; i--) {
        const diff = latestSession[0].createdAt.getTime() - attempts[i].createdAt.getTime();
        if (diff <= SESSION_GAP_MS) {
          latestSession.unshift(attempts[i]);
        } else {
          break;
        }
      }
      effectiveAttempts = latestSession;
    }

    const executionRuns: DiagnosisExecutionRunInput[] = executionSnapshots.map((r) => ({
      taskId: r.taskId,
      runIndex: r.runIndex,
      passedTests: r.passedTests,
      totalTests: r.totalTests,
      errorType: r.errorType,
      diffChars: r.diffChars,
      createdAt: r.createdAt,
    }));

    const archiveRounds: DiagnosisArchiveRoundInput[] = resetLogs
      .filter((log) => {
        if (log.skillId && skillIds.includes(log.skillId)) return true;
        return log.courseId === courseWithGraph.id || log.courseId === courseWithGraph.slug;
      })
      .map((log) => ({
        skillId: log.skillId,
        eventType: log.eventType,
        createdAt: log.createdAt,
        archive: ((log.payload as any)?.archiveBeforeReset ?? null) as ArchiveBeforeResetDto | null,
      }))
      .filter((r) => Boolean(r.archive));

    const report = DiagnosisReportBuilder.buildReport({
      studentId: params.studentId,
      courseId: params.courseId,
      scope,
      scopeTargetId,
      attempts: effectiveAttempts,
      skills,
      modules,
      edges,
      executionRuns,
      archiveRounds,
    });

    await this.prisma.studentDiagnosisSnapshot.upsert({
      where: {
        userId_scope_scopeTargetId: {
          userId: params.studentId,
          scope: scope as any,
          scopeTargetId,
        },
      },
      update: {
        courseId: params.courseId,
        confidenceLevel: report.thinkingProfile.confidence as any,
        sampleSize: report.thinkingProfile.sampleSize,
        payloadJson: report as any,
        generatedAt: new Date(report.generatedAt),
      },
      create: {
        userId: params.studentId,
        courseId: params.courseId,
        scope: scope as any,
        scopeTargetId,
        confidenceLevel: report.thinkingProfile.confidence as any,
        sampleSize: report.thinkingProfile.sampleSize,
        payloadJson: report as any,
        generatedAt: new Date(report.generatedAt),
      },
    });

    return report;
  }

  /**
   * Побудова компактного архівного знімка перед фізичним `deleteMany` (`Rule 6`),
   * а також синхронна інвалідація `StudentDiagnosisSnapshot`.
   */
  async buildArchiveBeforeReset(
    studentId: string,
    skillId?: string,
    courseSlug?: string,
  ): Promise<ArchiveBeforeResetDto | null> {
    if (skillId) {
      const [bktState, histories] = await Promise.all([
        this.prisma.bktState.findUnique({
          where: { userId_skillId: { userId: studentId, skillId } },
        }),
        this.prisma.bktHistory.findMany({
          where: { userId: studentId, skillId },
          orderBy: { createdAt: 'asc' },
        }),
      ]);

      if (!bktState && histories.length === 0) return null;

      const tags = new Set<string>();
      for (const h of histories) {
        for (const t of ((h as any).detectedMisconceptionTags ?? []) as string[]) {
          if (t) tags.add(t);
        }
      }

      return {
        pMastery: bktState?.pMastery ?? 0.1,
        attemptsCount: bktState?.attemptsCount ?? histories.length,
        dominantMisconceptions: [...tags].slice(0, 5),
        archivedAt: new Date().toISOString(),
      };
    }

    if (courseSlug) {
      const course = await this.resolveCourse(courseSlug).catch(() => null);
      if (!course) return null;
      const states = await this.prisma.bktState.findMany({
        where: { userId: studentId, skill: { courseId: course.id } },
      });
      if (states.length === 0) return null;
      const avgMastery =
        states.reduce((acc, s) => acc + s.pMastery, 0) / states.length;
      const totalAttempts = states.reduce((acc, s) => acc + s.attemptsCount, 0);
      return {
        pMastery: Number(avgMastery.toFixed(4)),
        attemptsCount: totalAttempts,
        dominantMisconceptions: [],
        archivedAt: new Date().toISOString(),
      };
    }

    return null;
  }

  async handleProgressReset(params: {
    studentId: string;
    courseSlug?: string;
    skillId?: string;
    mode?: 'remediation' | 'hard';
  }): Promise<void> {
    let targetCourseId: string | undefined;

    if (params.courseSlug) {
      const course = await this.resolveCourse(params.courseSlug).catch(() => null);
      targetCourseId = course?.id;
    } else if (params.skillId) {
      const skill = await this.prisma.skillNode.findUnique({
        where: { id: params.skillId },
        select: { courseId: true, moduleId: true },
      });
      targetCourseId = skill?.courseId ?? undefined;
    }

    if (targetCourseId) {
      await this.prisma.studentDiagnosisSnapshot.deleteMany({
        where: {
          userId: params.studentId,
          courseId: targetCourseId,
        },
      });
    } else {
      await this.prisma.studentDiagnosisSnapshot.deleteMany({
        where: { userId: params.studentId },
      });
    }

    // При жорсткому скиданні (?mode=hard) очищуємо ще й архівні події скидання для стерильного E2E/Demo
    if (params.mode === 'hard') {
      await this.prisma.studentActivityLog.deleteMany({
        where: {
          userId: params.studentId,
          eventType: { in: ['STUDENT_SKILL_RESET', 'TEACHER_MODULE_REVOKED'] },
          ...(params.skillId ? { skillId: params.skillId } : {}),
          ...(params.courseSlug
            ? {
                OR: [
                  { courseId: params.courseSlug },
                  ...(targetCourseId ? [{ courseId: targetCourseId }] : []),
                ],
              }
            : {}),
        },
      });
    }
  }

  private async resolveStudent(studentIdOrEmail?: string) {
    let user = studentIdOrEmail
      ? await this.prisma.user.findFirst({
          where: {
            OR: [{ id: studentIdOrEmail }, { email: studentIdOrEmail }],
          },
        })
      : null;

    if (!user) {
      user = await this.prisma.user.findFirst({ where: { role: 'STUDENT' } });
    }
    if (!user) {
      throw new NotFoundException('Student user not found');
    }
    return user;
  }

  private async resolveCourse(courseIdOrSlug: string) {
    const course = await this.prisma.course.findFirst({
      where: {
        OR: [{ id: courseIdOrSlug }, { slug: courseIdOrSlug }],
      },
    });
    if (!course) {
      throw new NotFoundException(`Course ${courseIdOrSlug} not found`);
    }
    return course;
  }

  private resolveTargetId(
    scope: DiagnosisScope,
    courseId: string,
    explicitTargetId?: string,
  ): string {
    if (explicitTargetId && explicitTargetId.trim().length > 0) {
      return explicitTargetId.trim();
    }
    if (scope === 'CROSS_COURSE') return 'PORTFOLIO';
    return courseId;
  }
}
