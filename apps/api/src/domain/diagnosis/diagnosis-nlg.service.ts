import { Injectable, Logger } from '@nestjs/common';
import type { StudentMentalModelReportDto } from '@sbc/types';

/**
 * Опціональний NLG-сервіс для збагачення `rootCauseSummary` («діагноз за 15 секунд», `CONCEPT-04` / `CONCEPT-05`).
 * Якщо `GEMINI_API_KEY` відсутній або мережевий виклик не вдався — прозоро повертає детермінований шаблонний висновок.
 */
@Injectable()
export class DiagnosisNlgService {
  private readonly logger = new Logger(DiagnosisNlgService.name);

  async enhanceSummary(
    report: StudentMentalModelReportDto,
    viewRole: 'STUDENT' | 'TEACHER' = 'TEACHER',
  ): Promise<string> {
    if (report.thinkingProfile.confidence === 'INSUFFICIENT_DATA') {
      return report.rootCauseSummary;
    }

    const apiKey = process.env.GEMINI_API_KEY;
    if (!apiKey || apiKey.trim().length <= 10) {
      return report.rootCauseSummary;
    }

    try {
      const prompt = this.buildPrompt(report, viewRole);
      const endpoint = `https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key=${encodeURIComponent(apiKey.trim())}`;

      const controller = new AbortController();
      const timeout = setTimeout(() => controller.abort(), 3500);

      const response = await fetch(endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        signal: controller.signal,
        body: JSON.stringify({
          contents: [{ role: 'user', parts: [{ text: prompt }] }],
          generationConfig: {
            temperature: 0.3,
            maxOutputTokens: 220,
          },
        }),
      });
      clearTimeout(timeout);

      if (!response.ok) {
        return report.rootCauseSummary;
      }

      const json: any = await response.json();
      const text =
        json?.candidates?.[0]?.content?.parts?.[0]?.text?.trim() ?? '';
      if (text.length >= 20) {
        return text;
      }
      return report.rootCauseSummary;
    } catch (err) {
      this.logger.debug(
        `Diagnosis NLG fallback triggered: ${(err as Error).message}`,
      );
      return report.rootCauseSummary;
    }
  }

  private buildPrompt(
    report: StudentMentalModelReportDto,
    viewRole: 'STUDENT' | 'TEACHER',
  ): string {
    const p = report.thinkingProfile;
    const weakNodes = report.mentalModelNodes
      .filter((n) => n.state === 'DISTORTED' || n.state === 'FRAGILE')
      .map(
        (n) =>
          `${n.label} (${n.state}, P(L)=${Math.round(n.masteryProbability * 100)}%, теги: ${n.misconceptionClusters.map((m) => m.tag).join(', ') || 'немає'})`,
      )
      .slice(0, 4);

    const roleHint =
      viewRole === 'STUDENT'
        ? 'Напиши доброзичливе, конструктивне 2-3 речення звернення до учня українською мовою без стигматизуючих слів.'
        : 'Сформулюй стислий педагогічний висновок для викладача українською мовою (2-3 речення, конкретні першопричини та крок ремедіації).';

    return `${roleHint}
Дані діагностики (${report.scope}):
- Вибірка: ${p.sampleSize} спроб (${p.confidence})
- Теорія P_decl: ${p.declarativeMastery ?? 'н/д'}, Практика P_proc: ${p.proceduralMastery ?? 'н/д'}
- Ритм сесії: ${p.sessionDynamic}, Стратегія: ${p.errorRecoveryStrategy}
- Проблемні вузли: ${weakNodes.join('; ') || 'не виявлено'}
- Базове резюме: ${report.rootCauseSummary}`;
  }
}
