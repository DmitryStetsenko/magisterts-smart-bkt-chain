'use client';

import React from 'react';
import {
  Clock,
  Compass,
  Layers,
  Sparkles,
  TrendingUp,
} from 'lucide-react';
import type {
  CrossCourseCognitiveSignatureDto,
  SessionDynamicPattern,
} from '@sbc/types';

export interface CrossCoursePortfolioSectionProps {
  signature?: CrossCourseCognitiveSignatureDto;
  className?: string;
}

const BIAS_LABELS: Record<
  CrossCourseCognitiveSignatureDto['coursesAnalyzed'][number]['knowingDoingBias'],
  string
> = {
  THEORY: 'Сильніша теорія',
  PRACTICE: 'Сильніша практика',
  BALANCED: 'Збалансовано',
  UNKNOWN: '1 модальність',
};

const TRANSFER_LABELS: Record<
  CrossCourseCognitiveSignatureDto['metaLearningTransfer'],
  { label: string; cls: string }
> = {
  POSITIVE_GROWTH: {
    label: 'Позитивне перенесення навичок (+)',
    cls: 'text-emerald-300 bg-emerald-950/30',
  },
  STABLE: {
    label: 'Стабільна стратегія навчання',
    cls: 'text-blue-300 bg-blue-950/30',
  },
  INSUFFICIENT_DATA: {
    label: 'Потрібно ≥ 2 курсів для тренду',
    cls: 'text-[var(--sbc-text-muted,#909090)] bg-[var(--sbc-bg-subtle,#262626)]',
  },
};

const AFFINITY_LABELS: Record<
  CrossCourseCognitiveSignatureDto['dominantModalityAffinity'],
  string
> = {
  ALGORITHMIC_PRACTICAL: 'Алгоритмічне конструювання (код)',
  CONCEPTUAL_ANALYTICAL: 'Логіко-концептуальний аналіз',
  VERBAL_REASONING: 'Вербально-змістовна аргументація',
  BALANCED: 'Універсальний збалансований профіль',
};

const DYNAMIC_LABELS: Record<SessionDynamicPattern, string> = {
  STABLE_FOCUS: 'Стійка концентрація',
  FATIGUE_DROP: 'Втома наприкінці сесії',
  WARM_UP_LAG: 'Плавне входження в роботу',
  INSUFFICIENT_DATA: 'Мало даних',
};

/**
 * Візуалізація міжкурсового когнітивного почерку (`CROSS_COURSE` з Time Decay, Етап 2 `CONCEPT-05`).
 * Безрамкова верстка на CSS-токенах `--sbc-*` для світлої та темної тем.
 */
export const CrossCoursePortfolioSection: React.FC<
  CrossCoursePortfolioSectionProps
> = ({ signature, className = '' }) => {
  if (!signature) return null;

  const transfer = TRANSFER_LABELS[signature.metaLearningTransfer];

  return (
    <section
      className={`space-y-3 ${className}`}
      data-testid="cross-course-portfolio-section"
    >
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <Compass className="w-4 h-4 text-indigo-400 shrink-0" />
          <h4 className="text-xs font-bold uppercase tracking-wider text-[var(--sbc-text-primary,#cccccc)]">
            Надпредметний портрет (Time Decay)
          </h4>
        </div>

        <span
          className={`px-2 py-0.5 rounded text-[11px] font-medium ${transfer.cls}`}
        >
          {transfer.label}
        </span>
      </div>

      {/* Зведені надпредметні індикатори */}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
        <div className="px-3 py-2 rounded-lg bg-[var(--sbc-bg-subtle,#262626)] space-y-1">
          <div className="flex items-center gap-1.5 text-[11px] text-[var(--sbc-text-muted,#909090)]">
            <Clock className="w-3.5 h-3.5 text-amber-400" />
            <span>Стійкий ритм сесій</span>
          </div>
          <div className="font-medium text-[var(--sbc-text-primary,#cccccc)]">
            {DYNAMIC_LABELS[signature.persistentSessionPattern]}
          </div>
        </div>

        <div className="px-3 py-2 rounded-lg bg-[var(--sbc-bg-subtle,#262626)] space-y-1">
          <div className="flex items-center gap-1.5 text-[11px] text-[var(--sbc-text-muted,#909090)]">
            <Sparkles className="w-3.5 h-3.5 text-purple-400" />
            <span>Провідна когнітивна схильність</span>
          </div>
          <div className="font-medium text-[var(--sbc-text-primary,#cccccc)]">
            {AFFINITY_LABELS[signature.dominantModalityAffinity]}
          </div>
        </div>
      </div>

      {/* Розбивка курсів з експоненційною вагою свіжості w_c */}
      {signature.coursesAnalyzed.length > 0 && (
        <div className="divide-y divide-[var(--sbc-border-subtle,#2b2b2b)]">
          {signature.coursesAnalyzed.map((c) => {
            const weightPct = Math.round(c.timeDecayWeight * 100);
            return (
              <div
                key={c.courseId}
                className="py-2 flex flex-wrap items-center justify-between gap-2 text-xs"
              >
                <div className="flex items-center gap-2 min-w-0">
                  <Layers className="w-3.5 h-3.5 text-indigo-400 shrink-0" />
                  <span className="font-medium text-[var(--sbc-text-primary,#cccccc)] truncate">
                    {c.courseTitle}
                  </span>
                </div>

                <div className="flex flex-wrap items-center gap-3 text-[11px]">
                  <span className="text-[var(--sbc-text-muted,#909090)]">
                    {BIAS_LABELS[c.knowingDoingBias]}
                  </span>
                  <span className="text-[var(--sbc-text-muted,#909090)]">
                    {DYNAMIC_LABELS[c.dominantDynamic]}
                  </span>
                  <span
                    className="inline-flex items-center gap-1 font-mono text-indigo-300"
                    title="Вага свіжості даних Time Decay (exp(-λ·Δt))"
                  >
                    <TrendingUp className="w-3 h-3" />
                    вага {weightPct}%
                  </span>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </section>
  );
};
