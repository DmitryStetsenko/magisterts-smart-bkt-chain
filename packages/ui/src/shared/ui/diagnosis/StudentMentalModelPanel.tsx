'use client';

import React from 'react';
import { BookOpen, RefreshCw, Sparkles } from 'lucide-react';
import type { DiagnosisScope, StudentMentalModelReportDto } from '@sbc/types';
import { ThinkingProfileMatrix } from './ThinkingProfileMatrix';
import { MentalModelDagMap } from './MentalModelDagMap';
import { DominoChainAlert } from './DominoChainAlert';
import { ModuleEvolutionChart } from './ModuleEvolutionChart';
import { CrossCoursePortfolioSection } from './CrossCoursePortfolioPanel';

export interface StudentMentalModelPanelProps {
  report: StudentMentalModelReportDto | null;
  variant?: 'teacher' | 'student';
  scope?: DiagnosisScope;
  onScopeChange?: (scope: DiagnosisScope) => void;
  onRefresh?: () => void;
  onOpenStudyLink?: (url: string) => void;
  isLoading?: boolean;
  className?: string;
}

const SCOPE_OPTIONS: Array<{ value: DiagnosisScope; label: string }> = [
  { value: 'COURSE', label: 'Весь курс' },
  { value: 'SESSION', label: 'Остання сесія' },
  { value: 'CROSS_COURSE', label: 'Міжкурсовий портрет' },
];

/**
 * Єдиний безрамковий композитний віджет 4-блокової карти студента (`CONCEPT-05`)
 * для порталів `apps/teacher` та `apps/student` за стандартом M-FSD.
 */
export const StudentMentalModelPanel: React.FC<StudentMentalModelPanelProps> = ({
  report,
  variant = 'teacher',
  scope = 'COURSE',
  onScopeChange,
  onRefresh,
  onOpenStudyLink,
  isLoading = false,
  className = '',
}) => {
  return (
    <div
      className={`space-y-5 ${className}`}
      data-testid="student-mental-model-panel"
    >
      {/* Шапка перемикача масштабу і примусового перерахунку */}
      <div className="flex flex-wrap items-center justify-between gap-2 pb-3 border-b border-[var(--sbc-border-subtle,#2b2b2b)]">
        <div className="flex items-center gap-2">
          <Sparkles className="w-4 h-4 text-indigo-500 shrink-0" />
          <h3 className="text-sm font-semibold text-[var(--sbc-text-primary,#cccccc)]">
            {variant === 'teacher'
              ? 'Профіль мислення та ментальна модель студента'
              : 'Моя карта розуміння курсу'}
          </h3>
        </div>

        <div className="flex items-center gap-2">
          {onScopeChange && (
            <div className="inline-flex rounded-lg p-0.5 bg-[var(--sbc-bg-subtle,#262626)]">
              {SCOPE_OPTIONS.map((opt) => (
                <button
                  key={opt.value}
                  type="button"
                  onClick={() => onScopeChange(opt.value)}
                  className={`px-2.5 py-1 rounded-md text-[11px] font-medium transition-colors cursor-pointer ${
                    scope === opt.value
                      ? 'bg-[var(--sbc-bg-surface,#1f1f1f)] text-[var(--sbc-text-primary,#cccccc)]'
                      : 'text-[var(--sbc-text-muted,#909090)] hover:text-[var(--sbc-text-primary,#cccccc)]'
                  }`}
                >
                  {opt.label}
                </button>
              ))}
            </div>
          )}

          {onRefresh && (
            <button
              type="button"
              onClick={onRefresh}
              disabled={isLoading}
              className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg text-[11px] font-medium bg-[var(--sbc-bg-subtle,#262626)] text-[var(--sbc-text-primary,#cccccc)] hover:opacity-85 disabled:opacity-50 cursor-pointer"
              title="Оновити пост-обробку"
            >
              <RefreshCw
                className={`w-3 h-3 ${isLoading ? 'animate-spin' : ''}`}
              />
              Оновити
            </button>
          )}
        </div>
      </div>

      {isLoading && !report && (
        <div className="py-8 text-center text-xs text-[var(--sbc-text-muted,#909090)]">
          Аналізуємо траєкторію відповідей та будуємо карту розуміння...
        </div>
      )}

      {report && (
        <div className="divide-y divide-[var(--sbc-border-subtle,#2b2b2b)] [&>*:not(:first-child)]:pt-5 space-y-5">
          {/* Стислий діагноз + рекомендовані розділи підручника */}
          <div className="space-y-2.5">
            <p className="text-xs leading-relaxed text-[var(--sbc-text-primary,#cccccc)]">
              {report.rootCauseSummary}
            </p>

            {report.nextStudyLinks.length > 0 && (
              <div className="flex flex-wrap items-center gap-2">
                <span className="text-[11px] text-[var(--sbc-text-muted,#909090)]">
                  Рекомендовано повторити:
                </span>
                {report.nextStudyLinks.map((link) => (
                  <a
                    key={link.url}
                    href={link.url}
                    onClick={(e) => {
                      if (onOpenStudyLink) {
                        e.preventDefault();
                        onOpenStudyLink(link.url);
                      }
                    }}
                    className="inline-flex items-center gap-1 px-2 py-0.5 rounded bg-indigo-950/30 border border-indigo-500/25 text-indigo-300 text-[11px] font-medium hover:underline"
                  >
                    <BookOpen className="w-3 h-3" />
                    {link.title}
                  </a>
                ))}
              </div>
            )}
          </div>

          <ThinkingProfileMatrix
            profile={report.thinkingProfile}
            variant={variant}
          />

          {report.crossCourseSignature && (
            <CrossCoursePortfolioSection
              signature={report.crossCourseSignature}
            />
          )}

          <MentalModelDagMap
            nodes={report.mentalModelNodes}
            variant={variant}
            onOpenStudyLink={onOpenStudyLink}
          />

          {report.dominoChains && report.dominoChains.length > 0 && (
            <DominoChainAlert
              chains={report.dominoChains}
              onOpenStudyLink={onOpenStudyLink}
            />
          )}

          {report.evolutionTrajectory &&
            report.evolutionTrajectory.modulesTimeline.length > 0 && (
              <ModuleEvolutionChart trajectory={report.evolutionTrajectory} />
            )}
        </div>
      )}
    </div>
  );
};
