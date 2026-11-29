import { test, expect } from '@playwright/test';

const API_BASE = 'http://localhost:3000/api/v1';
const COURSE_SLUG = 'web-algorithms-school';
const STUDENT_ID = 'demo-student';

/**
 * E2E-тест повідомлення про опанування модуля та розблокування наступного рівня
 * у Student Portal (`ModuleUnlockModal` + `skill-mastered-pill`).
 */
test.describe('Module Mastery & Next-Module Unlock Notification', () => {
  test('shows celebratory modal and mastered pill when student crosses P(L) >= 0.85 on a skill/module', async ({
    page,
  }) => {
    // 1. Чистий старт для demo-student
    await page.request.post(
      `${API_BASE}/bkt/reset/${STUDENT_ID}?courseSlug=${COURSE_SLUG}&mode=hard`,
    );

    let masteredSkillId: string | null = null;

    await page.route('**/api/v1/bkt/evaluate', async (route) => {
      const response = await route.fetch();
      const json = await response.json();
      masteredSkillId = json?.bktUpdate?.skillId || null;
      if (json.bktUpdate) {
        json.isPassed = true;
        json.bktUpdate.pMasteryBefore = 0.72;
        json.bktUpdate.pMasteryAfter = 0.93;
        json.bktUpdate.isMastered = true;
      }
      await route.fulfill({ response, json });
    });

    await page.route(`**/api/v1/bkt/state/${STUDENT_ID}`, async (route) => {
      const response = await route.fetch();
      const states = await response.json();
      if (!masteredSkillId || !Array.isArray(states)) {
        await route.fulfill({ response, json: states });
        return;
      }
      const exists = states.some((s: any) => s.skillId === masteredSkillId);
      const patched = exists
        ? states.map((s: any) =>
            s.skillId === masteredSkillId
              ? { ...s, pMastery: 0.93, isMastered: true }
              : s,
          )
        : [
            ...states,
            { skillId: masteredSkillId, pMastery: 0.93, isMastered: true },
          ];
      await route.fulfill({ response, json: patched });
    });

    // 2. Відкриваємо тренажер із активним курсом
    await page.goto(`http://localhost:3002/practice/${COURSE_SLUG}`, {
      waitUntil: 'networkidle',
    });

    // Обираємо перший варіант у квізі (div з cursor-pointer всередині main)
    const quizOption = page.locator('main div.cursor-pointer').first();
    await expect(quizOption).toBeVisible({ timeout: 15000 });
    await quizOption.click();

    const submitBtn = page.getByRole('button', { name: /Відправити відповідь/i });
    await expect(submitBtn).toBeEnabled({ timeout: 10000 });
    await submitBtn.click();

    // 3. Перевіряємо появу святкової модалки та інлайн-бейджів
    const unlockModal = page.getByTestId('module-unlock-modal');
    await expect(unlockModal).toBeVisible({ timeout: 15000 });
    await expect(unlockModal).toContainText('Опановані теми / модулі');
    await expect(page.getByTestId('skill-mastered-pill')).toBeVisible({
      timeout: 10000,
    });

    // Закриваємо модалку кнопкою переходу до наступного завдання/модуля
    await page.getByTestId('module-unlock-continue-btn').click();
    await expect(unlockModal).toBeHidden({ timeout: 10000 });

    // 4. Чистимо стан після тесту
    await page.request.post(
      `${API_BASE}/bkt/reset/${STUDENT_ID}?courseSlug=${COURSE_SLUG}&mode=hard`,
    );
  });
});
