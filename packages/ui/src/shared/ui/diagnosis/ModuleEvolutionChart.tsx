'use client';

import React from 'react';
import { TrendingUp } from 'lucide-react';
import type { CourseEvolutionTrajectoryDto } from '@sbc/types';

export interface ModuleEvolutionChartProps {
  trajectory?: CourseEvolutionTrajectoryDto;
  className?: string;
}

const GAP_TREND_LABEL: Record<
  CourseEvolutionTrajectoryDto['knowingDoingGapTrend'],
  string
> = {
  CONVERGING: 'Розрив теорії та коду зменшується',
  STABLE: 'Стабільний баланс між модулями',
  DIVERGING: 'Зростає розрив між теорією та кодом',
  INSUFFICIENT_DATA: 'Потрібно >= 2 модулі з обома модальностями',
};

const SYNTAX_TREND_LABEL: Record<
  CourseEvolutionTrajectoryDto['syntaxAutomationTrend'],
  string
> = {
  IMPROVING: 'Менше синтаксичних описок',
  STABLE: 'Рівний рівень синтаксису',
  INSUFFICIENT_DATA: 'Мало модулів для динаміки',
};

export const ModuleEvolutionChart: React.FC<ModuleEvolutionChartProps> = ({
  trajectory,
  className = '',
}) => {
  if (!trajectory || trajectory.modulesTimeline.length === 0) {
    return null;
  }

  return (
    <section
      className={`space-y-3 ${className}`}
      data-testid="module-evolution-chart"
    >
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <TrendingUp className="w-4 h-4 text-sky-500 shrink-0" />
          <h4 className="text-xs font-bold uppercase tracking-wider text-[var(--sbc-text-primary,#cccccc)]">
            Еволюція по модулях курсу
          </h4>
        </div>
        <div className="flex flex-wrap gap-2 text-[11px] text-[var(--sbc-text-muted,#909090)]">
          <span>{GAP_TREND_LABEL[trajectory.knowingDoingGapTrend]}</span>
          <span>·</span>
          <span>{SYNTAX_TREND_LABEL[trajectory.syntaxAutomationTrend]}</span>
        </div>
      </div>

      <div className="space-y-2">
        {trajectory.modulesTimeline.map((m) => {
          const declPct =
            m.declarativeMastery === null ? null : Math.round(m.declarativeMastery * 100);
          const procPct =
            m.proceduralMastery === null ? null : Math.round(m.proceduralMastery * 100);

          return (
            <div
              key={m.moduleId}
              className="px-3 py-2 rounded-lg bg-[var(--sbc-bg-surface,#1f1f1f)] border border-[var(--sbc-border-subtle,#2b2b2b)] space-y-1.5"
            >
              <div className="flex items-center justify-between text-xs">
                <span className="font-medium text-[var(--sbc-text-primary,#cccccc)]">
                  {m.moduleTitle}
                </span>
                <span className="text-[11px] font-mono text-[var(--sbc-text-muted,#909090)]">
                  Теорія: {declPct === null ? 'N/A' : `${declPct}%`} · Код:{' '}
                  {procPct === null ? 'N/A' : `${procPct}%`}
                  {m.syntaxErrorShare > 0
                    ? ` · Syntax err: ${Math.round(m.syntaxErrorShare * 100)}%`
                    : ''}
                </span>
              </div>

              <div className="grid grid-cols-2 gap-2">
                <div className="h-1.5 rounded-full bg-[var(--sbc-bg-subtle,#262626)] overflow-hidden">
                  <div
                    className="h-full bg-sky-500 rounded-full"
                    style={{ width: `${declPct ?? 0}%` }}
                  />
                </div>
                <div className="h-1.5 rounded-full bg-[var(--sbc-bg-subtle,#262626)] overflow-hidden">
                  <div
                    className="h-full bg-emerald-500 rounded-full"
                    style={{ width: `${procPct ?? 0}%` }}
                  />
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </section>
  );
};
