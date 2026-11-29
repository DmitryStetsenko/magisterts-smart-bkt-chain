'use client';

import React from 'react';
import {
  AlertTriangle,
  BarChart2,
  BookOpen,
  CheckCircle2,
  RefreshCw,
  ShieldAlert,
} from 'lucide-react';
import type {
  CohortCourseAuditReportDto,
  CohortTaskDiscriminationDto,
} from '@sbc/types';

export interface CohortCourseAuditPanelProps {
  report: CohortCourseAuditReportDto | null;
  isLoading?: boolean;
  onRefresh?: () => void;
  onOpenStudyLink?: (url: string) => void;
  className?: string;
}

const QUALITY_FLAG_STYLE: Record<
  CohortTaskDiscriminationDto['qualityFlag'],
  { label: string; cls: string }
> = {
  VALID: { label: 'Валідне', cls: 'text-emerald-300 bg-emerald-950/30' },
  TOO_EASY: { label: 'Занадто легке', cls: 'text-blue-300 bg-blue-950/30' },
  TOO_HARD: { label: 'Занадто складне', cls: 'text-amber-300 bg-amber-950/30' },
  POOR_DISCRIMINATION: {
    label: 'Низька дискрим. D',
    cls: 'text-amber-300 bg-amber-950/30',
  },
  INVERTED_DISCRIMINATION: {
    label: 'Інверсія (D < 0)',
    cls: 'text-rose-300 bg-rose-950/30',
  },
  INSUFFICIENT_DATA: {
    label: 'Мало даних (< 4)',
    cls: 'text-[var(--sbc-text-muted,#909090)] bg-[var(--sbc-bg-subtle,#262626)]',
  },
};

/**
 * Панель когортного аудиту контенту (`CohortItemAnalyzer`, Етап 2 `BACKLOG-13`):
 * «Детектор параграфів підручника» + Індекс дискримінації завдань D.
 */
export const CohortCourseAuditPanel: React.FC<CohortCourseAuditPanelProps> = ({
  report,
  isLoading = false,
  onRefresh,
  onOpenStudyLink,
  className = '',
}) => {
  return (
    <div
      className={`space-y-5 ${className}`}
      data-testid="cohort-course-audit-panel"
    >
      {/* Шапка звіту аудиту */}
      <div className="flex flex-wrap items-center justify-between gap-2 pb-3 border-b border-[var(--sbc-border-subtle,#2b2b2b)]">
        <div className="flex items-center gap-2">
          <BarChart2 className="w-4 h-4 text-emerald-400 shrink-0" />
          <div>
            <h3 className="text-sm font-semibold text-[var(--sbc-text-primary,#cccccc)]">
              Когортний аудит контенту та дискримінації завдань
            </h3>
            {report && (
              <p className="text-[11px] text-[var(--sbc-text-muted,#909090)]">
                Курс: {report.courseTitle} • Оцінено студентів:{' '}
                <span className="font-mono">{report.studentsAnalyzed}</span> •
                Спроб:{' '}
                <span className="font-mono">{report.totalAttemptsAnalyzed}</span>
              </p>
            )}
          </div>
        </div>

        <div className="flex items-center gap-2">
          {report && (
            <span
              className={`px-2.5 py-1 rounded-md text-xs font-mono font-semibold ${
                report.summaryHealthScore >= 80
                  ? 'bg-emerald-950/30 text-emerald-300'
                  : report.summaryHealthScore >= 55
                    ? 'bg-amber-950/30 text-amber-300'
                    : 'bg-rose-950/30 text-rose-300'
              }`}
            >
              Health: {report.summaryHealthScore}/100
            </span>
          )}
          {onRefresh && (
            <button
              type="button"
              onClick={onRefresh}
              disabled={isLoading}
              className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg text-[11px] font-medium bg-[var(--sbc-bg-subtle,#262626)] text-[var(--sbc-text-primary,#cccccc)] hover:opacity-85 disabled:opacity-50 cursor-pointer"
            >
              <RefreshCw
                className={`w-3 h-3 ${isLoading ? 'animate-spin' : ''}`}
              />
              Перерахувати
            </button>
          )}
        </div>
      </div>

      {isLoading && !report && (
        <div className="py-8 text-center text-xs text-[var(--sbc-text-muted,#909090)]">
          Обчислюємо когортні метрики та індекс дискримінації завдань...
        </div>
      )}

      {report && (
        <div className="divide-y divide-[var(--sbc-border-subtle,#2b2b2b)] [&>*:not(:first-child)]:pt-5 space-y-5">
          {/* Пріоритетні попередження */}
          {report.topAlerts.length > 0 && (
            <section className="space-y-2">
              <div className="flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-amber-300">
                <ShieldAlert className="w-3.5 h-3.5" />
                <span>Пріоритетні зауваження когортного аналізу</span>
              </div>
              <ul className="space-y-1.5 text-xs text-[var(--sbc-text-primary,#cccccc)]">
                {report.topAlerts.map((alert, idx) => (
                  <li
                    key={idx}
                    className="px-3 py-2 rounded-lg bg-amber-950/30 border border-amber-500/20"
                  >
                    {alert}
                  </li>
                ))}
              </ul>
            </section>
          )}

          {/* Детектор параграфів підручника (по темах/навичках) */}
          <section className="space-y-2.5">
            <div className="flex items-center justify-between gap-2">
              <h4 className="text-xs font-bold uppercase tracking-wider text-[var(--sbc-text-primary,#cccccc)]">
                Детектор параграфів підручника та навичок ({report.skillAudits.length})
              </h4>
            </div>

            <div className="divide-y divide-[var(--sbc-border-subtle,#2b2b2b)]">
              {report.skillAudits.map((sk) => {
                const isLowClarity = sk.studyUnitAlert === 'LOW_CLARITY_PARAGRAPH';
                return (
                  <div
                    key={sk.skillId}
                    className="py-2 flex flex-wrap items-center justify-between gap-2 text-xs"
                  >
                    <div className="space-y-0.5 min-w-0">
                      <div className="flex items-center gap-2">
                        {isLowClarity ? (
                          <AlertTriangle className="w-3.5 h-3.5 text-amber-400 shrink-0" />
                        ) : (
                          <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400 shrink-0" />
                        )}
                        <span className="font-medium text-[var(--sbc-text-primary,#cccccc)]">
                          {sk.skillTitle}
                        </span>
                        {sk.moduleTitle && (
                          <span className="text-[11px] text-[var(--sbc-text-muted,#909090)]">
                            • {sk.moduleTitle}
                          </span>
                        )}
                      </div>
                      {sk.dominantMisconceptions.length > 0 && (
                        <div className="flex flex-wrap gap-1.5 pl-5 text-[10px]">
                          {sk.dominantMisconceptions.map((m) => (
                            <span
                              key={m.tag}
                              className="px-1.5 py-0.5 rounded bg-rose-950/30 text-rose-300 font-mono"
                            >
                              {m.tag} ({Math.round(m.share * 100)}%)
                            </span>
                          ))}
                        </div>
                      )}
                    </div>

                    <div className="flex items-center gap-3 text-[11px]">
                      <span className="font-mono text-[var(--sbc-text-muted,#909090)]">
                        спроб: {sk.totalAttempts}
                      </span>
                      <span className="font-mono text-[var(--sbc-text-primary,#cccccc)]">
                        pass: {Math.round(sk.passRate * 100)}%
                      </span>
                      <span
                        className={`px-2 py-0.5 rounded font-medium ${
                          isLowClarity
                            ? 'bg-amber-950/30 text-amber-300'
                            : sk.studyUnitAlert === 'EFFECTIVE'
                              ? 'bg-emerald-950/30 text-emerald-300'
                              : 'bg-[var(--sbc-bg-subtle,#262626)] text-[var(--sbc-text-muted,#909090)]'
                        }`}
                      >
                        {isLowClarity
                          ? 'Потрібне уточнення теорії'
                          : sk.studyUnitAlert === 'EFFECTIVE'
                            ? 'Зрозумілий матеріал'
                            : 'Мало спроб'}
                      </span>
                      {sk.studyUnitUrl && onOpenStudyLink && (
                        <button
                          type="button"
                          onClick={() => onOpenStudyLink(sk.studyUnitUrl!)}
                          className="inline-flex items-center gap-1 text-indigo-300 hover:underline cursor-pointer"
                        >
                          <BookOpen className="w-3 h-3" /> Теорія
                        </button>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          </section>

          {/* Індекс дискримінації завдань D */}
          <section className="space-y-2.5">
            <h4 className="text-xs font-bold uppercase tracking-wider text-[var(--sbc-text-primary,#cccccc)]">
              Психометричний аудит завдань — Індекс дискримінації D ({report.taskAudits.length})
            </h4>

            <div className="divide-y divide-[var(--sbc-border-subtle,#2b2b2b)]">
              {report.taskAudits.map((t) => {
                const badge = QUALITY_FLAG_STYLE[t.qualityFlag];
                return (
                  <div
                    key={t.taskId}
                    className="py-2 flex flex-wrap items-center justify-between gap-2 text-xs"
                  >
                    <div className="min-w-0 space-y-0.5">
                      <div className="flex items-center gap-2">
                        <span className="font-medium text-[var(--sbc-text-primary,#cccccc)]">
                          {t.title}
                        </span>
                        <span className="text-[10px] font-mono text-[var(--sbc-text-muted,#909090)]">
                          {t.taskType} • {t.difficulty}
                        </span>
                      </div>
                      <p className="text-[11px] text-[var(--sbc-text-muted,#909090)]">
                        {t.recommendation}
                      </p>
                    </div>

                    <div className="flex items-center gap-3 text-[11px] shrink-0">
                      <span className="font-mono text-[var(--sbc-text-muted,#909090)]">
                        n={t.attemptsCount}
                      </span>
                      <span className="font-mono text-[var(--sbc-text-primary,#cccccc)]">
                        pass {Math.round(t.passRate * 100)}%
                      </span>
                      <span className="font-mono text-indigo-300">
                        D={t.discriminationIndexD !== null ? t.discriminationIndexD.toFixed(2) : '—'}
                      </span>
                      <span className={`px-2 py-0.5 rounded font-medium ${badge.cls}`}>
                        {badge.label}
                      </span>
                    </div>
                  </div>
                );
              })}
            </div>
          </section>
        </div>
      )}
    </div>
  );
};
