import { test, expect } from '@playwright/test';

const API_BASE = 'http://localhost:3000/api/v1';
const COURSE_SLUG = 'web-algorithms-school';
const STUDENT_ID = 'demo-student';

/**
 * E2E-перевірка ієрархічної пост-обробки (`CONCEPT-05`, `[BACKLOG-13]`):
 * 1. Очищення прогресу (`?mode=hard`) -> перевірка `INSUFFICIENT_DATA` (`N = 0`).
 * 2. Проходження змішаної серії (CHOICE + CODE) через API (`evaluate`) -> автоматичний запис `BktHistory` + `TaskExecutionSnapshot`.
 * 3. Візуалізація 4-блокової карти студента в `apps/student` (3002) та `apps/teacher` (3003).
 * 4. Перевірка політики скидання прогресу (Rule 6: `?mode=hard` очищує снепшоти діагностики).
 */
test.describe('CONCEPT-05: Student Thinking Profile & Mental Model Visualization', () => {
  test('computes post-processing report from mixed submissions and visualizes it in Student & Teacher portals', async ({
    context,
  }) => {
    const studentPage = await context.newPage();
    const teacherPage = await context.newPage();

    // 0. Повне стерильне скидання для ізольованого прогону (?mode=hard)
    const resetInit = await studentPage.request.post(
      `${API_BASE}/bkt/reset/${STUDENT_ID}?courseSlug=${COURSE_SLUG}&mode=hard`,
    );
    expect(resetInit.ok()).toBe(true);

    const emptyRes = await studentPage.request.get(
      `${API_BASE}/diagnosis/students/${STUDENT_ID}/courses/${COURSE_SLUG}/mental-model?refresh=true`,
    );
    expect(emptyRes.ok()).toBe(true);
    const emptyReport = await emptyRes.json();
    expect(emptyReport.thinkingProfile.sampleSize).toBe(0);
    expect(emptyReport.thinkingProfile.confidence).toBe('INSUFFICIENT_DATA');

    // 1. Завантажуємо реальні завдання курсу та формуємо змішану сесію (>= 5 спроб: тести + код)
    const tasksRes = await studentPage.request.get(
      `${API_BASE}/tasks?courseSlug=${COURSE_SLUG}`,
    );
    expect(tasksRes.ok()).toBe(true);
    const tasksData = await tasksRes.json();
    const allTasks: any[] = Array.isArray(tasksData)
      ? tasksData
      : tasksData.tasks || [];
    expect(allTasks.length).toBeGreaterThan(0);

    const choiceTasks = allTasks.filter(
      (t) => t.taskType === 'SINGLE_CHOICE' || t.taskType === 'MULTIPLE_CHOICE',
    );
    const codeTasks = allTasks.filter((t) => t.taskType === 'CODE');
    const selectedBatch = [
      ...choiceTasks.slice(0, 3),
      ...codeTasks.slice(0, 3),
    ];
    // Якщо в курсі менше 5 комбінованих задач, доповнюємо доступними
    while (selectedBatch.length < 5) {
      selectedBatch.push(allTasks[selectedBatch.length % allTasks.length]);
    }

    for (let i = 0; i < selectedBatch.length; i++) {
      const t = selectedBatch[i];
      const payload: Record<string, any> = {
        userId: STUDENT_ID,
        taskId: t.id,
        reactionLatencyMs: 6500,
        pasteEvents: 0,
        typingWpm: 35,
      };

      if (t.taskType === 'SINGLE_CHOICE' && Array.isArray(t.options) && t.options.length > 0) {
        const correctOpt = t.options.find((o: any) => o.isCorrect);
        const wrongOpt = t.options.find((o: any) => !o.isCorrect);
        payload.selectedOptionId =
          i === 0 && wrongOpt ? wrongOpt.id : (correctOpt || t.options[0]).id;
      } else if (t.taskType === 'MULTIPLE_CHOICE' && Array.isArray(t.options)) {
        payload.selectedOptionIds = t.options
          .filter((o: any) => o.isCorrect)
          .map((o: any) => o.id);
      } else if (t.taskType === 'CODE') {
        payload.code = i % 2 === 0 ? 'invalid syntax ;; (' : (t.starterCode || 'return 0;');
      } else {
        payload.essayAnswer =
          'Пояснення базового алгоритму та області видимості змінних у модулі курсу.';
      }

      const evalRes = await studentPage.request.post(`${API_BASE}/bkt/evaluate`, {
        data: payload,
      });
      expect(evalRes.ok()).toBe(true);
    }

    // 2. Перевіряємо API звіту (TEACHER vs STUDENT проєкції)
    const teacherApiRes = await teacherPage.request.get(
      `${API_BASE}/diagnosis/students/${STUDENT_ID}/courses/${COURSE_SLUG}/mental-model?scope=COURSE&refresh=true`,
    );
    expect(teacherApiRes.ok()).toBe(true);
    const teacherReport = await teacherApiRes.json();
    expect(teacherReport.thinkingProfile.sampleSize).toBeGreaterThanOrEqual(5);
    expect(teacherReport.mentalModelNodes.length).toBeGreaterThan(0);

    const studentApiRes = await studentPage.request.get(
      `${API_BASE}/diagnosis/students/me/courses/${COURSE_SLUG}/mental-model?scope=COURSE&userId=${STUDENT_ID}`,
    );
    expect(studentApiRes.ok()).toBe(true);
    const studentReport = await studentApiRes.json();
    expect(studentReport.thinkingProfile.trainingVsGradedDelta).toBeNull();

    // 3. Візуалізація в Student Portal (localhost:3002)
    await studentPage.goto(`http://localhost:3002/practice/${COURSE_SLUG}`, {
      waitUntil: 'networkidle',
    });
    await expect(studentPage.getByTestId('mode-btn-training')).toBeVisible({
      timeout: 25000,
    });
    const studentMentalTabBtn = studentPage.locator(
      'button[title*="Моя карта розуміння курсу"]',
    );
    await expect(studentMentalTabBtn).toBeVisible({ timeout: 25000 });
    await studentMentalTabBtn.click();

    const studentPanel = studentPage.getByTestId('student-mental-model-panel');
    await expect(studentPanel).toBeVisible({ timeout: 15000 });
    await expect(studentPage.getByTestId('thinking-profile-matrix')).toBeVisible({
      timeout: 15000,
    });
    await expect(studentPage.getByTestId('mental-model-dag-map')).toBeVisible({
      timeout: 15000,
    });
    await expect(studentPanel).not.toContainText('Δ TRAINING / GRADED');

    // 4. Візуалізація в Teacher Portal (localhost:3003)
    await teacherPage.goto('http://localhost:3003', {
      waitUntil: 'networkidle',
    });
    const teacherMentalTabBtn = teacherPage.getByTestId('teacher-tab-mental-model');
    await expect(teacherMentalTabBtn).toBeVisible({ timeout: 25000 });
    await teacherMentalTabBtn.click();

    const teacherPanel = teacherPage.getByTestId('student-mental-model-panel');
    await expect(teacherPanel).toBeVisible({ timeout: 15000 });
    await expect(teacherPage.getByTestId('thinking-profile-matrix')).toBeVisible({
      timeout: 15000,
    });
    await expect(teacherPanel).toContainText('Δ TRAINING / GRADED');
    await expect(teacherPage.getByTestId('mental-model-dag-map')).toBeVisible({
      timeout: 15000,
    });

    // 5. Rule 6 Check: жорстке скидання (?mode=hard) очищує снепшот до N=0
    const resetCleanup = await studentPage.request.post(
      `${API_BASE}/bkt/reset/${STUDENT_ID}?courseSlug=${COURSE_SLUG}&mode=hard`,
    );
    expect(resetCleanup.ok()).toBe(true);

    const postResetRes = await studentPage.request.get(
      `${API_BASE}/diagnosis/students/${STUDENT_ID}/courses/${COURSE_SLUG}/mental-model`,
    );
    expect(postResetRes.ok()).toBe(true);
    const postResetReport = await postResetRes.json();
    expect(postResetReport.thinkingProfile.sampleSize).toBe(0);
    expect(postResetReport.thinkingProfile.confidence).toBe('INSUFFICIENT_DATA');

    await studentPage.close();
    await teacherPage.close();
  });
});
