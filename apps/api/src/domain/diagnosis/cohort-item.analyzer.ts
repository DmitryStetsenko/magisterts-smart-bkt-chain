import type {
  CohortCourseAuditReportDto,
  CohortSkillAuditDto,
  CohortTaskDiscriminationDto,
} from '@sbc/types';
import type {
  CohortAttemptRecordInput,
  CohortSkillMetaInput,
  CohortTaskMetaInput,
} from './diagnosis.inputs';

function round4(n: number): number {
  return Number(n.toFixed(4));
}

/**
 * Чистий когортний психометричний аудитор контенту (`CohortItemAnalyzer`, `CONCEPT-04` / `BACKLOG-13` Етап 2).
 * 1) Детектор параграфів підручника: локалізує теми, де когорта стабільно провалюється або повторює одну оману.
 * 2) Індекс дискримінації D = P_top27 - P_bottom27 (CTT психометрика) для виявлення надто легких,
 *    занадто складних або дефектних/інвертованих завдань.
 */
export class CohortItemAnalyzer {
  static analyzeCourse(params: {
    courseId: string;
    courseSlug: string;
    courseTitle: string;
    skills: CohortSkillMetaInput[];
    tasks: CohortTaskMetaInput[];
    attempts: CohortAttemptRecordInput[];
    now?: Date;
  }): CohortCourseAuditReportDto {
    const now = params.now ?? new Date();
    const validAttempts = params.attempts.filter(
      (a) => a.teacherReviewStatus !== 'ANNULLED',
    );

    const uniqueStudents = new Set(validAttempts.map((a) => a.userId));

    // Загальний когортний рейтинг студентів по курсу (для розподілу на Top-27% та Bottom-27%)
    const studentPerf = new Map<string, { passed: number; total: number }>();
    for (const a of validAttempts) {
      const cur = studentPerf.get(a.userId) ?? { passed: 0, total: 0 };
      cur.total += 1;
      if (a.isCorrect) cur.passed += 1;
      studentPerf.set(a.userId, cur);
    }

    const studentScore = new Map<string, number>();
    for (const [uid, stat] of studentPerf.entries()) {
      studentScore.set(uid, stat.total > 0 ? stat.passed / stat.total : 0);
    }

    // 1. Аудит навичок та теоретичних параграфів («Детектор параграфів підручника»)
    const skillAudits: CohortSkillAuditDto[] = params.skills.map((skill) => {
      const skillAttempts = validAttempts.filter((a) => a.skillId === skill.id);
      const students = new Set(skillAttempts.map((a) => a.userId));
      const passedCount = skillAttempts.filter((a) => a.isCorrect).length;
      const passRate =
        skillAttempts.length > 0 ? round4(passedCount / skillAttempts.length) : 0;

      const avgPMastery =
        skill.bktMasteries.length > 0
          ? round4(
              skill.bktMasteries.reduce((a, b) => a + b, 0) /
                skill.bktMasteries.length,
            )
          : 0.1;

      const tagCounts = new Map<string, number>();
      let failedCount = 0;
      for (const a of skillAttempts) {
        if (!a.isCorrect) failedCount += 1;
        for (const tag of a.detectedMisconceptionTags ?? []) {
          if (tag) tagCounts.set(tag, (tagCounts.get(tag) ?? 0) + 1);
        }
      }

      const denom = Math.max(1, failedCount, skillAttempts.length);
      const dominantMisconceptions = [...tagCounts.entries()]
        .map(([tag, count]) => ({
          tag,
          count,
          share: round4(count / denom),
        }))
        .sort((a, b) => b.count - a.count)
        .slice(0, 3);

      const topShare = dominantMisconceptions[0]?.share ?? 0;
      const studyUnitAlert: CohortSkillAuditDto['studyUnitAlert'] =
        skillAttempts.length < 5
          ? 'INSUFFICIENT_DATA'
          : passRate < 0.5 || topShare >= 0.35
            ? 'LOW_CLARITY_PARAGRAPH'
            : 'EFFECTIVE';

      return {
        skillId: skill.id,
        skillSlug: skill.slug,
        skillTitle: skill.title,
        moduleId: skill.moduleId ?? undefined,
        moduleTitle: skill.moduleTitle ?? undefined,
        studyUnitUrl: skill.studyUnitUrl ?? undefined,
        totalStudents: students.size,
        totalAttempts: skillAttempts.length,
        passRate,
        avgPMastery,
        dominantMisconceptions,
        studyUnitAlert,
      };
    });

    // 2. Психометричний аудит окремих завдань (Індекс дискримінації D)
    const taskAudits: CohortTaskDiscriminationDto[] = params.tasks.map((task) => {
      const taskAttempts = validAttempts.filter((a) => a.taskId === task.id);
      const passedCount = taskAttempts.filter((a) => a.isCorrect).length;
      const passRate =
        taskAttempts.length > 0 ? round4(passedCount / taskAttempts.length) : 0;

      // Групуємо результат кожного студента за його першою/середньою успішністю на цьому завданні
      const perStudentTask = new Map<string, { passed: number; total: number }>();
      for (const a of taskAttempts) {
        const cur = perStudentTask.get(a.userId) ?? { passed: 0, total: 0 };
        cur.total += 1;
        if (a.isCorrect) cur.passed += 1;
        perStudentTask.set(a.userId, cur);
      }

      let discriminationIndexD: number | null = null;
      if (taskAttempts.length >= 4 && perStudentTask.size >= 3) {
        const rankedStudents = [...perStudentTask.keys()].sort(
          (u1, u2) => (studentScore.get(u2) ?? 0) - (studentScore.get(u1) ?? 0),
        );
        const groupSize = Math.max(1, Math.round(rankedStudents.length * 0.27));
        const topGroup = rankedStudents.slice(0, groupSize);
        const bottomGroup = rankedStudents.slice(-groupSize);

        const groupPassRate = (group: string[]) => {
          const vals = group.map((uid) => {
            const st = perStudentTask.get(uid)!;
            return st.passed / st.total;
          });
          return vals.reduce((a, b) => a + b, 0) / vals.length;
        };

        discriminationIndexD = round4(
          groupPassRate(topGroup) - groupPassRate(bottomGroup),
        );
      }

      const { qualityFlag, recommendation } = this.classifyTaskQuality(
        taskAttempts.length,
        passRate,
        discriminationIndexD,
      );

      return {
        taskId: task.id,
        title: task.title,
        taskType: task.taskType,
        difficulty: task.difficulty,
        skillSlug: task.skillSlug,
        attemptsCount: taskAttempts.length,
        passRate,
        discriminationIndexD,
        qualityFlag,
        recommendation,
      };
    });

    const topAlerts: string[] = [];
    const problemSkills = skillAudits.filter(
      (s) => s.studyUnitAlert === 'LOW_CLARITY_PARAGRAPH',
    );
    for (const ps of problemSkills.slice(0, 3)) {
      topAlerts.push(
        `Параграф/тема «${ps.skillTitle}» має низьку прохідність (${Math.round(ps.passRate * 100)}%) або домінуючу оману — варто уточнити пояснення у підручнику.`,
      );
    }

    const problemTasks = taskAudits.filter(
      (t) =>
        t.qualityFlag === 'INVERTED_DISCRIMINATION' ||
        t.qualityFlag === 'POOR_DISCRIMINATION' ||
        t.qualityFlag === 'TOO_HARD',
    );
    for (const pt of problemTasks.slice(0, 3)) {
      topAlerts.push(
        `Завдання «${pt.title}» (${pt.qualityFlag}, D=${pt.discriminationIndexD ?? '—'}): ${pt.recommendation}`,
      );
    }

    const summaryHealthScore = this.computeHealthScore(skillAudits, taskAudits);

    return {
      courseId: params.courseId,
      courseSlug: params.courseSlug,
      courseTitle: params.courseTitle,
      generatedAt: now.toISOString(),
      studentsAnalyzed: uniqueStudents.size,
      totalAttemptsAnalyzed: validAttempts.length,
      summaryHealthScore,
      skillAudits,
      taskAudits,
      topAlerts,
    };
  }

  private static classifyTaskQuality(
    attemptsCount: number,
    passRate: number,
    discriminationD: number | null,
  ): {
    qualityFlag: CohortTaskDiscriminationDto['qualityFlag'];
    recommendation: string;
  } {
    if (attemptsCount < 4) {
      return {
        qualityFlag: 'INSUFFICIENT_DATA',
        recommendation: 'Недостатньо спроб когорти (потрібно ≥ 4) для психометричної оцінки.',
      };
    }
    if (discriminationD !== null && discriminationD < 0) {
      return {
        qualityFlag: 'INVERTED_DISCRIMINATION',
        recommendation:
          'Сильні учні справляються гірше за слабких (D < 0) — перевірте формулювання умови та ключ правильної відповіді.',
      };
    }
    if (passRate >= 0.92) {
      return {
        qualityFlag: 'TOO_EASY',
        recommendation:
          'Надто висока прохідність (≥ 92%) — завдання майже не розрізняє рівень підготовки.',
      };
    }
    if (passRate <= 0.15) {
      return {
        qualityFlag: 'TOO_HARD',
        recommendation:
          'Критично низька прохідність (≤ 15%) — додайте проміжні підказки або уточніть приклади в умові.',
      };
    }
    if (discriminationD !== null && discriminationD < 0.15) {
      return {
        qualityFlag: 'POOR_DISCRIMINATION',
        recommendation:
          'Низький індекс дискримінації (D < 0.15) — дистрактори або тести слабо розділяють студентів.',
      };
    }
    return {
      qualityFlag: 'VALID',
      recommendation: 'Якість завдання відповідає цільовій дискримінації та складності.',
    };
  }

  private static computeHealthScore(
    skills: CohortSkillAuditDto[],
    tasks: CohortTaskDiscriminationDto[],
  ): number {
    const evaluatedSkills = skills.filter(
      (s) => s.studyUnitAlert !== 'INSUFFICIENT_DATA',
    );
    const evaluatedTasks = tasks.filter(
      (t) => t.qualityFlag !== 'INSUFFICIENT_DATA',
    );

    if (evaluatedSkills.length === 0 && evaluatedTasks.length === 0) {
      return 100;
    }

    let score = 100;
    for (const s of evaluatedSkills) {
      if (s.studyUnitAlert === 'LOW_CLARITY_PARAGRAPH') score -= 10;
    }
    for (const t of evaluatedTasks) {
      if (t.qualityFlag === 'INVERTED_DISCRIMINATION') score -= 12;
      else if (t.qualityFlag === 'POOR_DISCRIMINATION') score -= 6;
      else if (t.qualityFlag === 'TOO_HARD' || t.qualityFlag === 'TOO_EASY') score -= 4;
    }

    return Math.max(0, Math.min(100, Math.round(score)));
  }
}
