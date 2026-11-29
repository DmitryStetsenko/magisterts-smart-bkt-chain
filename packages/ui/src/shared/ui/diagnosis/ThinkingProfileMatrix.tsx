'use client';

import React from 'react';
import {
  Activity,
  Brain,
  Code2,
  BookOpen,
  Compass,
  ShieldCheck,
  Sparkles,
  TrendingDown,
  Zap,
} from 'lucide-react';
import type {
  ProfileConfidenceLevel,
  SessionDynamicPattern,
  StudentThinkingProfileDto,
} from '@sbc/types';

export interface ThinkingProfileMatrixProps {
  profile: StudentThinkingProfileDto;
  variant?: 'teacher' | 'student';
  className?: string;
}

const CONFIDENCE_META: Record<
  ProfileConfidenceLevel,
  { label: string; toneClass: string }
> = {
  INSUFFICIENT_DATA: {
    label: 'Мало даних (N < 5)',
    toneClass:
      'text-[var(--sbc-text-muted,#909090)] bg-[var(--sbc-bg-subtle,#262626)] border border-[var(--sbc-border-subtle,#2b2b2b)]',
  },
  PRELIMINARY_SIGNAL: {
    label: 'Попередній сигнал',
    toneClass: 'text-amber-300 bg-amber-950/40 border border-amber-500/30',
  },
  CONFIDENT_PROFILE: {
    label: 'Надійний профіль',
    toneClass: 'text-emerald-300 bg-emerald-950/40 border border-emerald-500/30',
  },
};

const SESSION_DYNAMIC_LABEL: Record<
  SessionDynamicPattern,
  { title: string; bars: [number, number, number]; hint: string }
> = {
  STABLE_FOCUS: {
    title: 'Стабільний фокус',
    bars: [85, 88, 84],
    hint: 'Точність рівна протягом усієї сесії',
  },
  FATIGUE_DROP: {
    title: 'Втома на фініші',
    bars: [88, 84, 48],
    hint: 'Корисно робити паузи кожні 15–20 хв',
  },
  WARM_UP_LAG: {
    title: 'Ефект розкачки',
    bars: [52, 86, 90],
    hint: 'Найкраща точність після перших 2–3 вправ',
  },
  INSUFFICIENT_DATA: {
    title: 'Недостатньо кроків',
    bars: [40, 40, 40],
    hint: 'Потрібно >= 5 відповідей для кривої',
  },
};

const RECOVERY_LABELS: Record<
  StudentThinkingProfileDto['errorRecoveryStrategy'],
  string
> = {
  ITERATIVE_REFINEMENT: 'Осмислене налагодження',
  TRIAL_AND_ERROR: 'Швидкий перебір',
  MIXED: 'Змішана стратегія',
  UNKNOWN: 'Недостатньо спроб корекції',
};

const STYLE_LABELS: Record<
  StudentThinkingProfileDto['adaptiveStyleHint'],
  string
> = {
  SYSTEMIC_READER: 'Системний дослідник',
  PRACTICAL_EXPERIMENTER: 'Практик-експериментатор',
  FAST_PACED: 'Швидкий темп',
  BALANCED: 'Збалансований стиль',
};

function toPct(v: number | null | undefined): string {
  if (v === null || v === undefined) return 'N/A';
  return `${Math.round(v * 100)}%`;
}

function getBalanceLabel(decl: number | null, proc: number | null): string {
  if (decl === null || proc === null) return 'Одна модальність';
  const diff = decl - proc;
  if (diff >= 0.2) return 'Теоретичний акцент (розрив переносу в код)';
  if (diff <= -0.2) return 'Практично-інтуїтивний профіль';
  return 'Збалансована компетентність';
}

export const ThinkingProfileMatrix: React.FC<ThinkingProfileMatrixProps> = ({
  profile,
  variant = 'teacher',
  className = '',
}) => {
  const confMeta = CONFIDENCE_META[profile.confidence];
  const dynamicMeta = SESSION_DYNAMIC_LABEL[profile.sessionDynamic];

  return (
    <section
      className={`space-y-4 ${className}`}
      data-testid="thinking-profile-matrix"
    >
      {/* Заголовок секції + бейдж довіри вибірки */}
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <Brain className="w-4 h-4 text-indigo-500 shrink-0" />
          <h4 className="text-xs font-bold uppercase tracking-wider text-[var(--sbc-text-primary,#cccccc)]">
            Профіль мислення
          </h4>
          <span className="text-[11px] font-mono text-[var(--sbc-text-tertiary,#6e6e6e)]">
            (N={profile.sampleSize})
          </span>
        </div>

        <div className="flex items-center gap-2">
          <span
            className={`px-2 py-0.5 rounded text-[11px] font-semibold ${confMeta.toneClass}`}
          >
            {confMeta.label}
          </span>
          {variant === 'teacher' && (
            <span className="text-[11px] font-mono text-[var(--sbc-text-muted,#909090)]">
              T:{profile.coverage.choiceCount} · C:{profile.coverage.codeCount} · E:{profile.coverage.essayCount}
            </span>
          )}
        </div>
      </div>

      {/* Попередження при N < 5 */}
      {profile.confidence === 'INSUFFICIENT_DATA' && (
        <div className="py-2 px-3 rounded-lg bg-[var(--sbc-bg-subtle,#262626)] text-xs text-[var(--sbc-text-muted,#909090)]">
          Зібрано {profile.sampleSize} спроб(и). Наразі відображаються лише попередні спостереження — для надійного профілю потрібно щонайменше 5 завершених відповідей.
        </div>
      )}

      {/* Основна сітка без ефекту матрьошки */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-5 pt-1">
        {/* Блок 1А: Матриця Знаю vs Вмію */}
        <div className="space-y-3">
          <div className="flex items-center justify-between text-xs">
            <span className="font-semibold text-[var(--sbc-text-primary,#cccccc)] flex items-center gap-1.5">
              <Compass className="w-3.5 h-3.5 text-sky-500" />
              Знаю vs Вмію
            </span>
            <span className="text-[11px] text-[var(--sbc-text-muted,#909090)]">
              {getBalanceLabel(profile.declarativeMastery, profile.proceduralMastery)}
            </span>
          </div>

          <div className="space-y-2.5">
            <div>
              <div className="flex justify-between text-[11px] mb-1">
                <span className="flex items-center gap-1 text-[var(--sbc-text-muted,#909090)]">
                  <BookOpen className="w-3 h-3" /> Декларативне (Тести / Есе)
                </span>
                <span className="font-mono font-semibold text-[var(--sbc-text-primary,#cccccc)]">
                  {toPct(profile.declarativeMastery)}
                </span>
              </div>
              <div className="h-2 rounded-full bg-[var(--sbc-bg-subtle,#262626)] overflow-hidden">
                <div
                  className="h-full rounded-full bg-sky-500 transition-all"
                  style={{
                    width: `${Math.round((profile.declarativeMastery ?? 0) * 100)}%`,
                  }}
                />
              </div>
            </div>

            <div>
              <div className="flex justify-between text-[11px] mb-1">
                <span className="flex items-center gap-1 text-[var(--sbc-text-muted,#909090)]">
                  <Code2 className="w-3 h-3" /> Процедурне (Код у VM)
                </span>
                <span className="font-mono font-semibold text-[var(--sbc-text-primary,#cccccc)]">
                  {toPct(profile.proceduralMastery)}
                </span>
              </div>
              <div className="h-2 rounded-full bg-[var(--sbc-bg-subtle,#262626)] overflow-hidden">
                <div
                  className="h-full rounded-full bg-emerald-500 transition-all"
                  style={{
                    width: `${Math.round((profile.proceduralMastery ?? 0) * 100)}%`,
                  }}
                />
              </div>
            </div>
          </div>

          {/* Глибина за Блумом */}
          {profile.bloomDepth && (
            <div className="pt-1 grid grid-cols-3 gap-2 text-[11px]">
              <div className="py-1.5 px-2 rounded bg-[var(--sbc-bg-surface,#1f1f1f)] border border-[var(--sbc-border-subtle,#2b2b2b)]">
                <div className="text-[var(--sbc-text-tertiary,#6e6e6e)]">Easy</div>
                <div className="font-mono font-semibold text-[var(--sbc-text-primary,#cccccc)]">
                  {toPct(profile.bloomDepth.rememberUnderstand)}
                </div>
              </div>
              <div className="py-1.5 px-2 rounded bg-[var(--sbc-bg-surface,#1f1f1f)] border border-[var(--sbc-border-subtle,#2b2b2b)]">
                <div className="text-[var(--sbc-text-tertiary,#6e6e6e)]">Medium</div>
                <div className="font-mono font-semibold text-[var(--sbc-text-primary,#cccccc)]">
                  {toPct(profile.bloomDepth.apply)}
                </div>
              </div>
              <div className="py-1.5 px-2 rounded bg-[var(--sbc-bg-surface,#1f1f1f)] border border-[var(--sbc-border-subtle,#2b2b2b)]">
                <div className="text-[var(--sbc-text-tertiary,#6e6e6e)]">Hard</div>
                <div className="font-mono font-semibold text-[var(--sbc-text-primary,#cccccc)]">
                  {toPct(profile.bloomDepth.analyzeEvaluate)}
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Блок 1Б: Динаміка сесії (Старт / Середина / Фініш) + Мікро-метрики */}
        <div className="space-y-3">
          <div className="flex items-center justify-between text-xs">
            <span className="font-semibold text-[var(--sbc-text-primary,#cccccc)] flex items-center gap-1.5">
              <Activity className="w-3.5 h-3.5 text-amber-500" />
              Динаміка концентрації
            </span>
            <span className="text-[11px] font-medium text-[var(--sbc-text-muted,#909090)]">
              {dynamicMeta.title}
            </span>
          </div>

          {/* 3-стовпчикова міні-гістограма */}
          <div className="flex items-end gap-3 h-14 px-3 py-2 rounded-lg bg-[var(--sbc-bg-surface,#1f1f1f)] border border-[var(--sbc-border-subtle,#2b2b2b)]">
            {(['Старт', 'Середина', 'Фініш'] as const).map((label, idx) => (
              <div key={label} className="flex-1 flex flex-col items-center gap-1 h-full justify-end">
                <div className="w-full max-w-[36px] flex-1 flex items-end">
                  <div
                    className={`w-full rounded-t transition-all ${
                      profile.sessionDynamic === 'FATIGUE_DROP' && idx === 2
                        ? 'bg-rose-500/80'
                        : profile.sessionDynamic === 'WARM_UP_LAG' && idx === 0
                          ? 'bg-amber-500/80'
                          : 'bg-indigo-500/80'
                    }`}
                    style={{ height: `${dynamicMeta.bars[idx]}%` }}
                  />
                </div>
                <span className="text-[10px] text-[var(--sbc-text-tertiary,#6e6e6e)] leading-none">
                  {label}
                </span>
              </div>
            ))}
          </div>
          <p className="text-[11px] text-[var(--sbc-text-muted,#909090)]">
            {dynamicMeta.hint}
          </p>

          {/* Ключові індикатори процесу */}
          <div className="grid grid-cols-2 gap-2 text-[11px]">
            <div className="py-1.5 px-2.5 rounded bg-[var(--sbc-bg-surface,#1f1f1f)] border border-[var(--sbc-border-subtle,#2b2b2b)]">
              <div className="text-[var(--sbc-text-tertiary,#6e6e6e)] flex items-center gap-1">
                <ShieldCheck className="w-3 h-3" /> Узгодженість K
              </div>
              <div className="font-mono font-semibold text-[var(--sbc-text-primary,#cccccc)]">
                {Math.round(profile.consistencyIndex * 100)}%
              </div>
            </div>

            <div className="py-1.5 px-2.5 rounded bg-[var(--sbc-bg-surface,#1f1f1f)] border border-[var(--sbc-border-subtle,#2b2b2b)]">
              <div className="text-[var(--sbc-text-tertiary,#6e6e6e)] flex items-center gap-1">
                <Zap className="w-3 h-3" /> Робота над помилками
              </div>
              <div className="font-medium text-[var(--sbc-text-primary,#cccccc)] truncate">
                {RECOVERY_LABELS[profile.errorRecoveryStrategy]}
              </div>
            </div>

            <div className="py-1.5 px-2.5 rounded bg-[var(--sbc-bg-surface,#1f1f1f)] border border-[var(--sbc-border-subtle,#2b2b2b)]">
              <div className="text-[var(--sbc-text-tertiary,#6e6e6e)] flex items-center gap-1">
                <Sparkles className="w-3 h-3" /> Темп взаємодії
              </div>
              <div className="font-medium text-[var(--sbc-text-primary,#cccccc)] truncate">
                {STYLE_LABELS[profile.adaptiveStyleHint]}
              </div>
            </div>

            {variant === 'teacher' && (
              <div className="py-1.5 px-2.5 rounded bg-[var(--sbc-bg-surface,#1f1f1f)] border border-[var(--sbc-border-subtle,#2b2b2b)]">
                <div className="text-[var(--sbc-text-tertiary,#6e6e6e)] flex items-center gap-1">
                  <TrendingDown className="w-3 h-3" /> Δ TRAINING / GRADED
                </div>
                <div className="font-mono font-semibold text-[var(--sbc-text-primary,#cccccc)]">
                  {profile.trainingVsGradedDelta === null
                    ? 'N/A'
                    : `${profile.trainingVsGradedDelta > 0 ? '-' : '+'}${Math.round(Math.abs(profile.trainingVsGradedDelta) * 100)}% у GRADED`}
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </section>
  );
};
