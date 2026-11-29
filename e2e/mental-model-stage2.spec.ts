import { test, expect } from '@playwright/test';

const API_BASE = 'http://localhost:3000/api/v1';
const COURSE_A = 'web-algorithms-school';
const COURSE_B = 'js-dev';
const STUDENT_ID = 'demo-student';

/**
 * E2E-перевірка Етапу 2 Ментальної моделі (`CONCEPT-05` / `BACKLOG-13`):
 * 1. Очищення стану по двох курсах -> формування серій спроб у `web-algorithms-school` та `js-dev`.
 * 2. Перевірка міжкурсового портрета `CROSS_COURSE` (`Time Decay`, `Meta-Learning Transfer`) через API + рольова проєкція.
 * 3. Візуалізація вкладки «Міжкурсовий портрет» у `apps/student` (3002) та `apps/teacher` (3003).
 * 4. Перевірка когортного аудиту контенту (`CohortItemAnalyzer`, D-індекс) через API та в `apps/admin` Course Studio (3004).
 */
test.describe('CONCEPT-05 Stage 2: Cross-Course Portfolio & Cohort Content Audit', () => {
  test('verifies Cross-Course Portfolio across 2 courses and Cohort Course Audit across Student, Teacher, and Admin', async ({
    context,
  }) => {
    const studentPage = await context.newPage();
    const teacherPage = await context.newPage();
    const adminPage = await context.newPage();

    // 0. Стерильне скидання обох курсів для ізольованого прогону
    for (const slug of [COURSE_A, COURSE_B]) {
      const resetRes = await studentPage.request.post(
        `${API_BASE}/bkt/reset/${STUDENT_ID}?courseSlug=${slug}&mode=hard`,
      );
      expect(resetRes.ok()).toBe(true);
    }

    // 1. Генеруємо спроби у 2 різних курсах, щоб сформувався CROSS_COURSE портрет
    for (const slug of [COURSE_A, COURSE_B]) {
      const tasksRes = await studentPage.request.get(`${API_BASE}/tasks?courseSlug=${slug}`);
      expect(tasksRes.ok()).toBe(true);
      const tasksRaw = await tasksRes.json();
      const tasks: any[] = Array.isArray(tasksRaw) ? tasksRaw : tasksRaw.tasks || [];
      expect(tasks.length).toBeGreaterThan(0);

      for (let i = 0; i < Math.min(4, tasks.length); i++) {
        const t = tasks[i];
        const payload: Record<string, any> = {
          userId: STUDENT_ID,
          taskId: t.id,
          reactionLatencyMs: 5200,
          pasteEvents: 0,
          typingWpm: 38,
        };
        if (t.taskType === 'SINGLE_CHOICE' && Array.isArray(t.options) && t.options.length > 0) {
          const correctOpt = t.options.find((o: any) => o.isCorrect);
          payload.selectedOptionId = (correctOpt || t.options[0]).id;
        } else if (t.taskType === 'MULTIPLE_CHOICE' && Array.isArray(t.options)) {
          payload.selectedOptionIds = t.options.filter((o: any) => o.isCorrect).map((o: any) => o.id);
        } else if (t.taskType === 'CODE') {
          payload.code = i % 2 === 0 ? 'invalid syntax ;; (' : (t.starterCode || 'return 0;');
        } else {
          payload.essayAnswer = 'Пояснення концепції модуля та логіки алгоритму.';
        }

        const evalRes = await studentPage.request.post(`${API_BASE}/bkt/evaluate`, { data: payload });
        expect(evalRes.ok()).toBe(true);
      }
    }

    // 2. Перевірка API CROSS_COURSE та Cohort Audit
    const portfolioTeacherRes = await teacherPage.request.get(
      `${API_BASE}/diagnosis/students/${STUDENT_ID}/portfolio?refresh=true`,
    );
    expect(portfolioTeacherRes.ok()).toBe(true);
    const portfolioTeacher = await portfolioTeacherRes.json();
    expect(portfolioTeacher.scope).toBe('CROSS_COURSE');
    expect(portfolioTeacher.crossCourseSignature).toBeTruthy();
    expect(portfolioTeacher.crossCourseSignature.coursesAnalyzed.length).toBeGreaterThanOrEqual(2);
    expect(portfolioTeacher.crossCourseSignature.coursesAnalyzed[0].timeDecayWeight).toBeGreaterThan(0);

    const portfolioStudentRes = await studentPage.request.get(
      `${API_BASE}/diagnosis/students/me/portfolio?userId=${STUDENT_ID}`,
    );
    expect(portfolioStudentRes.ok()).toBe(true);
    const portfolioStudent = await portfolioStudentRes.json();
    expect(portfolioStudent.thinkingProfile.trainingVsGradedDelta).toBeNull();

    const cohortAuditRes = await adminPage.request.get(
      `${API_BASE}/diagnosis/courses/${COURSE_A}/cohort-audit`,
    );
    expect(cohortAuditRes.ok()).toBe(true);
    const cohortAudit = await cohortAuditRes.json();
    expect(cohortAudit.courseSlug).toBe(COURSE_A);
    expect(cohortAudit.skillAudits.length).toBeGreaterThan(0);
    expect(cohortAudit.summaryHealthScore).toBeGreaterThanOrEqual(0);

    // 3. UI перевірка у Student Portal (localhost:3002)
    await studentPage.goto(`http://localhost:3002/practice/${COURSE_A}`, {
      waitUntil: 'networkidle',
    });
    const studentMentalTabBtn = studentPage.locator('button[title*="Моя карта розуміння курсу"]');
    await expect(studentMentalTabBtn).toBeVisible({ timeout: 25000 });
    await studentMentalTabBtn.click();

    await expect(studentPage.getByTestId('student-mental-model-panel')).toBeVisible({ timeout: 20000 });
    await studentPage.getByRole('button', { name: 'Міжкурсовий портрет' }).click();
    await expect(studentPage.getByTestId('cross-course-portfolio-section')).toBeVisible({
      timeout: 20000,
    });

    // 4. UI перевірка у Teacher Portal (localhost:3003)
    await teacherPage.goto('http://localhost:3003', { waitUntil: 'networkidle' });
    const mentalModelTab = teacherPage.getByTestId('teacher-tab-mental-model');
    await expect(mentalModelTab).toBeVisible({ timeout: 25000 });
    await mentalModelTab.click();

    await expect(teacherPage.getByTestId('student-mental-model-panel')).toBeVisible({ timeout: 20000 });
    await teacherPage.getByRole('button', { name: 'Міжкурсовий портрет' }).click();
    await expect(teacherPage.getByTestId('cross-course-portfolio-section')).toBeVisible({
      timeout: 20000,
    });

    // 5. UI перевірка Когортного аудиту контенту у Admin Portal Course Studio (localhost:3004)
    await adminPage.goto(`http://localhost:3004/?tab=courses&mode=studio&course=${COURSE_A}`, {
      waitUntil: 'networkidle',
    });
    const cohortAuditTabBtn = adminPage.getByTestId('admin-tab-cohort-audit');
    await expect(cohortAuditTabBtn).toBeVisible({ timeout: 25000 });
    await cohortAuditTabBtn.click();
    await expect(adminPage.getByTestId('cohort-course-audit-panel')).toBeVisible({
      timeout: 20000,
    });

    // 6. Чистий відкат тестового стану
    for (const slug of [COURSE_A, COURSE_B]) {
      const cleanupRes = await studentPage.request.post(
        `${API_BASE}/bkt/reset/${STUDENT_ID}?courseSlug=${slug}&mode=hard`,
      );
      expect(cleanupRes.ok()).toBe(true);
    }
  });
});
