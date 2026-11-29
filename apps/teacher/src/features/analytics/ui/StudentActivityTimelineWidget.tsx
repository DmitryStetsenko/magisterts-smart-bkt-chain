'use client';

import React, { useState, useEffect, useMemo } from 'react';
import {
  Clock,
  HelpCircle,
  BookOpen,
  CheckCircle,
  XCircle,
  AlertTriangle,
  RotateCcw,
  Download,
  Filter,
  RefreshCw,
  Code2,
} from 'lucide-react';
import { StudentActivityLogDto } from '@sbc/types';

interface StudentActivityTimelineWidgetProps {
  studentId: string;
  studentName: string;
  apiUrl?: string;
  incomingLogs?: StudentActivityLogDto[];
}

type LogFilterKey =
  | 'ALL'
  | 'HINTS'
  | 'THEORY'
  | 'SUBMISSIONS'
  | 'ANNULMENTS'
  | 'RESETS';

function shortenId(id?: string | null): string {
  if (!id) return '';
  return id.length > 10 ? id.slice(0, 8) : id;
}

export const StudentActivityTimelineWidget: React.FC<
  StudentActivityTimelineWidgetProps
> = ({
  studentId,
  studentName,
  apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:3000',
  incomingLogs = [],
}) => {
  const [logs, setLogs] = useState<StudentActivityLogDto[]>([]);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [activeFilter, setActiveFilter] = useState<LogFilterKey>('ALL');

  const fetchLogs = async () => {
    setIsLoading(true);
    try {
      const cleanBase = apiUrl.replace(/\/+$/, '');
      const basePrefix = cleanBase.endsWith('/api/v1')
        ? cleanBase
        : `${cleanBase}/api/v1`;
      const res = await fetch(
        `${basePrefix}/bkt/activity-logs/student/${studentId}?limit=150`,
      );
      if (res.ok) {
        const data = await res.json();
        setLogs(data);
      }
    } catch (e) {
      console.error('Failed to fetch activity logs for student:', e);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchLogs();
  }, [studentId]);

  // Об'єднання нових live-подій по студенту без дублікатів
  useEffect(() => {
    if (incomingLogs.length > 0) {
      setLogs((prev) => {
        const existingIds = new Set(prev.map((l) => l.id));
        const newItems = incomingLogs.filter(
          (l) => l.userId === studentId && !existingIds.has(l.id),
        );
        if (newItems.length === 0) return prev;
        return [...newItems, ...prev];
      });
    }
  }, [incomingLogs, studentId]);

  const filteredLogs = useMemo(() => {
    return logs.filter((log) => {
      if (activeFilter === 'ALL') return true;
      if (activeFilter === 'HINTS') return log.eventType.includes('HINT');
      if (activeFilter === 'THEORY') return log.eventType.includes('THEORY');
      if (activeFilter === 'SUBMISSIONS')
        return (
          log.eventType.includes('SUBMIT') || log.eventType.includes('EVALUAT')
        );
      if (activeFilter === 'ANNULMENTS') return log.eventType.includes('ANNUL');
      if (activeFilter === 'RESETS')
        return (
          log.eventType.includes('RESET') ||
          log.eventType.includes('ABANDON') ||
          log.eventType.includes('REVOKE')
        );
      return true;
    });
  }, [logs, activeFilter]);

  const getEventMeta = (eventType: string) => {
    if (eventType.includes('ANNUL')) {
      return {
        label: 'Анульовано',
        accent: 'text-rose-400',
        icon: AlertTriangle,
      };
    }
    if (eventType.includes('HINT')) {
      return {
        label: 'Підказка',
        accent: 'text-amber-400',
        icon: HelpCircle,
      };
    }
    if (eventType === 'THEORY_DRAWER_OPENED') {
      return {
        label: 'Відкриття теорії',
        accent: 'text-blue-400',
        icon: BookOpen,
      };
    }
    if (eventType === 'THEORY_DRAWER_CLOSED') {
      return {
        label: 'Вивчення теорії',
        accent: 'text-sky-400',
        icon: BookOpen,
      };
    }
    if (
      eventType.includes('RESET') ||
      eventType.includes('REVOKE') ||
      eventType.includes('ABANDON')
    ) {
      return {
        label: 'Скидання',
        accent: 'text-purple-400',
        icon: RotateCcw,
      };
    }
    if (eventType.includes('SUBMIT') || eventType.includes('EVALUAT')) {
      return {
        label: 'Спроба',
        accent: 'text-emerald-400',
        icon: Code2,
      };
    }
    return {
      label: eventType,
      accent: 'text-[var(--sbc-text-muted,#909090)]',
      icon: Clock,
    };
  };

  const formatTimestamp = (dateStr: string) => {
    try {
      const d = new Date(dateStr);
      return (
        d.toLocaleTimeString([], {
          hour: '2-digit',
          minute: '2-digit',
          second: '2-digit',
        }) +
        ' ' +
        d.toLocaleDateString([], { day: '2-digit', month: '2-digit' })
      );
    } catch {
      return dateStr;
    }
  };

  return (
    <div className="flex flex-col gap-3" data-testid="student-activity-timeline">
      {/* Компактний безрамковий хедер */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-2 pb-2.5 border-b border-[var(--sbc-border-subtle,#2b2b2b)]">
        <div className="flex items-center gap-2 text-xs">
          <Clock className="w-4 h-4 text-purple-400 shrink-0" />
          <span className="font-semibold text-[var(--sbc-text-primary,#cccccc)]">
            Хроніка дій студента
          </span>
          <span className="text-[var(--sbc-text-tertiary,#6e6e6e)]">·</span>
          <span className="text-[var(--sbc-text-muted,#909090)] truncate">
            {studentName}
          </span>
        </div>

        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={fetchLogs}
            disabled={isLoading}
            className="px-2.5 py-1 rounded-md bg-[var(--sbc-bg-subtle,#262626)] hover:opacity-85 text-[var(--sbc-text-primary,#cccccc)] text-[11px] font-medium inline-flex items-center gap-1.5 transition-opacity cursor-pointer"
            title="Оновити журнал дій"
          >
            <RefreshCw
              className={`w-3 h-3 ${isLoading ? 'animate-spin' : ''}`}
            />
            <span>Оновити</span>
          </button>

          <a
            href={`${apiUrl.replace(/\/+$/, '')}/api/v1/bkt/activity-logs/export?userId=${studentId}&format=jsonl`}
            target="_blank"
            rel="noopener noreferrer"
            className="px-2.5 py-1 rounded-md bg-purple-950/30 text-purple-300 text-[11px] font-medium inline-flex items-center gap-1.5 hover:opacity-85 transition-opacity cursor-pointer"
            title="Завантажити датасет у форматі JSONL"
          >
            <Download className="w-3 h-3" />
            <span>JSONL</span>
          </a>
        </div>
      </div>

      {/* Безрамковий рядок фільтрів */}
      <div className="flex items-center gap-1 overflow-x-auto pb-1 text-[11px] select-none">
        <span className="text-[10px] font-semibold text-[var(--sbc-text-tertiary,#6e6e6e)] uppercase tracking-wider inline-flex items-center gap-1 mr-1 shrink-0">
          <Filter className="w-3 h-3" />
        </span>
        {(
          [
            { key: 'ALL', label: 'Всі' },
            { key: 'SUBMISSIONS', label: 'Спроби' },
            { key: 'HINTS', label: 'Підказки' },
            { key: 'THEORY', label: 'Теорія' },
            { key: 'ANNULMENTS', label: 'Анулювання' },
            { key: 'RESETS', label: 'Скидання' },
          ] as const
        ).map((tab) => (
          <button
            key={tab.key}
            type="button"
            onClick={() => setActiveFilter(tab.key)}
            className={`px-2 py-0.5 rounded font-medium transition-colors cursor-pointer shrink-0 ${
              activeFilter === tab.key
                ? 'bg-purple-600 text-white'
                : 'text-[var(--sbc-text-muted,#909090)] hover:bg-[var(--sbc-bg-subtle,#262626)] hover:text-[var(--sbc-text-primary,#cccccc)]'
            }`}
          >
            {tab.label}
          </button>
        ))}
        <span className="ml-auto text-[11px] font-mono text-[var(--sbc-text-tertiary,#6e6e6e)] shrink-0 pl-2">
          ({filteredLogs.length})
        </span>
      </div>

      {/* Компактний безрамковий потік рядків (divide-y без рамок-карток) */}
      {isLoading && logs.length === 0 ? (
        <div className="py-6 text-center text-[var(--sbc-text-muted,#909090)] text-xs flex items-center justify-center gap-2">
          <RefreshCw className="w-3.5 h-3.5 animate-spin text-purple-400" />
          <span>Завантаження хроніки...</span>
        </div>
      ) : filteredLogs.length === 0 ? (
        <div className="py-6 text-center text-[var(--sbc-text-muted,#909090)] text-xs">
          Подій за обраним фільтром не знайдено.
        </div>
      ) : (
        <div className="divide-y divide-[var(--sbc-border-subtle,#2b2b2b)] max-h-[580px] overflow-y-auto pr-1 custom-scrollbar">
          {filteredLogs.map((log) => {
            const meta = getEventMeta(log.eventType);
            const IconComponent = meta.icon;
            const payload = log.payload || {};
            const masteryDelta = payload.pMasteryChange ?? payload.deltaL;
            const misconceptionTitle = payload.detectedMisconception
              ? typeof payload.detectedMisconception === 'string'
                ? payload.detectedMisconception
                : payload.detectedMisconception.title ||
                  payload.detectedMisconception.key
              : null;

            return (
              <div
                key={log.id}
                className="py-1.5 px-1.5 hover:bg-[var(--sbc-bg-subtle,#262626)]/45 transition-colors flex flex-col gap-0.5 text-xs"
              >
                {/* Основний однорядковий вміст події */}
                <div className="flex items-center justify-between gap-3">
                  <div className="flex items-center gap-2 min-w-0 flex-wrap">
                    <span
                      className={`inline-flex items-center gap-1 text-[11px] font-semibold shrink-0 ${meta.accent}`}
                    >
                      <IconComponent className="w-3 h-3" />
                      <span>{meta.label}</span>
                    </span>

                    {log.actorRole && log.actorRole !== 'STUDENT' && (
                      <span className="text-[10px] font-mono font-bold text-amber-400 shrink-0">
                        [{log.actorRole}]
                      </span>
                    )}

                    {/* Деталі залежно від типу події */}
                    {(log.eventType === 'TASK_SUBMITTED' ||
                      log.eventType === 'STUDENT_SUBMISSION') && (
                      <>
                        <span className="text-[var(--sbc-text-primary,#cccccc)] truncate max-w-[260px]">
                          {payload.taskTitle || shortenId(log.taskId) || 'Завдання'}
                        </span>
                        {payload.isPassed !== undefined && (
                          <span
                            className={`inline-flex items-center gap-0.5 text-[11px] font-medium shrink-0 ${
                              payload.isPassed ? 'text-emerald-400' : 'text-rose-400'
                            }`}
                          >
                            {payload.isPassed ? (
                              <CheckCircle className="w-3 h-3" />
                            ) : (
                              <XCircle className="w-3 h-3" />
                            )}
                            <span>
                              {payload.isPassed ? 'Зараховано' : 'Не зараховано'}
                            </span>
                          </span>
                        )}
                        {masteryDelta !== undefined && (
                          <span
                            className={`font-mono text-[11px] shrink-0 ${
                              masteryDelta >= 0 ? 'text-emerald-400' : 'text-rose-400'
                            }`}
                          >
                            {masteryDelta >= 0
                              ? `+${(masteryDelta * 100).toFixed(1)}%`
                              : `${(masteryDelta * 100).toFixed(1)}%`}
                          </span>
                        )}
                      </>
                    )}

                    {log.eventType === 'HINT_REQUESTED' && (
                      <span className="text-[11px] text-[var(--sbc-text-muted,#909090)]">
                        рівень{' '}
                        <strong className="font-mono text-amber-400">
                          {payload.level ?? 1}
                        </strong>
                        {payload.penaltyPct ? (
                          <span className="font-mono text-amber-400 ml-1">
                            (-{payload.penaltyPct}%)
                          </span>
                        ) : null}
                      </span>
                    )}

                    {log.eventType === 'THEORY_DRAWER_CLOSED' && (
                      <span className="text-[11px] text-[var(--sbc-text-muted,#909090)]">
                        тривалість:{' '}
                        <strong className="font-mono text-sky-400">
                          {payload.dwellTimeSeconds !== undefined
                            ? `${payload.dwellTimeSeconds} с`
                            : 'кілька сек'}
                        </strong>
                      </span>
                    )}

                    {log.eventType === 'THEORY_DRAWER_OPENED' && (
                      <span className="text-[11px] font-mono text-[var(--sbc-text-muted,#909090)]">
                        ({payload.trigger || 'manual'})
                      </span>
                    )}

                    {log.eventType === 'TEACHER_SUBMISSION_ANNULLED' && (
                      <span className="text-[11px] text-rose-400 truncate">
                        {payload.reason || 'Анульовано'}
                        {payload.pMasteryAfter !== undefined
                          ? ` · P(L)=${(payload.pMasteryAfter * 100).toFixed(1)}%`
                          : ''}
                        {payload.comment ? ` · «${payload.comment}»` : ''}
                      </span>
                    )}

                    {(log.eventType === 'TASK_ABANDON_PROMPTED' ||
                      log.eventType === 'STUDENT_SKILL_RESET' ||
                      log.eventType === 'TEACHER_MODULE_REVOKED') && (
                      <span className="text-[11px] text-[var(--sbc-text-muted,#909090)] truncate">
                        {log.eventType === 'STUDENT_SKILL_RESET'
                          ? 'Повернення до теорії'
                          : log.eventType === 'TEACHER_MODULE_REVOKED'
                            ? `Скидання (${payload.scope || 'курс'})`
                            : 'Відмова від завдання'}
                        {payload.archiveBeforeReset?.pMastery !== undefined && (
                          <span className="font-mono text-purple-400 ml-1.5">
                            [було P(L)={Math.round(payload.archiveBeforeReset.pMastery * 100)}%]
                          </span>
                        )}
                      </span>
                    )}
                  </div>

                  {/* Правий компактний блок: скорочений skillId та час */}
                  <div className="flex items-center gap-2 shrink-0 text-[10px] font-mono text-[var(--sbc-text-tertiary,#6e6e6e)]">
                    {log.skillId && (
                      <span title={log.skillId}>#{shortenId(log.skillId)}</span>
                    )}
                    <span>{formatTimestamp(log.createdAt)}</span>
                  </div>
                </div>

                {/* Додатковий компактний рядок лише за наявності омани */}
                {misconceptionTitle && (
                  <div className="pl-4 flex items-center gap-1 text-[11px] text-amber-400">
                    <AlertTriangle className="w-3 h-3 shrink-0" />
                    <span className="truncate">
                      Омана: <strong>{misconceptionTitle}</strong>
                    </span>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};
