'use client';

import React, { useCallback, useEffect, useState } from 'react';
import { StudentMentalModelPanel } from '@sbc/ui';
import { resolveStudyUrl } from '@sbc/routes';
import type { DiagnosisScope, StudentMentalModelReportDto } from '@sbc/types';

export interface StudentMentalModelTabContentProps {
  studentId?: string | null;
  courseSlug: string;
  apiUrl: string;
}

/**
 * Конструктивна карта розуміння курсу для учня (`apps/student`, `CONCEPT-05`).
 */
export const StudentMentalModelTabContent: React.FC<
  StudentMentalModelTabContentProps
> = ({ studentId, courseSlug, apiUrl }) => {
  const [scope, setScope] = useState<DiagnosisScope>('COURSE');
  const [report, setReport] = useState<StudentMentalModelReportDto | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchReport = useCallback(
    async (targetScope: DiagnosisScope, refresh = false) => {
      if (!courseSlug) return;
      setIsLoading(true);
      setError(null);
      try {
        const params = new URLSearchParams();
        if (targetScope !== 'CROSS_COURSE') params.set('scope', targetScope);
        if (studentId) params.set('userId', studentId);
        if (refresh) params.set('refresh', 'true');
        const qs = params.toString() ? `?${params.toString()}` : '';

        const cleanBase = apiUrl.replace(/\/+$/, '');
        const basePrefix = cleanBase.endsWith('/api/v1') ? cleanBase : `${cleanBase}/api/v1`;
        const url =
          targetScope === 'CROSS_COURSE'
            ? `${basePrefix}/diagnosis/students/me/portfolio${qs}`
            : `${basePrefix}/diagnosis/students/me/courses/${encodeURIComponent(courseSlug)}/mental-model${qs}`;
        const res = await fetch(url);
        if (!res.ok) {
          throw new Error(`Помилка завантаження (${res.status})`);
        }
        const data: StudentMentalModelReportDto = await res.json();
        setReport(data);
      } catch (err) {
        setError((err as Error).message || 'Не вдалося завантажити карту');
      } finally {
        setIsLoading(false);
      }
    },
    [apiUrl, courseSlug, studentId],
  );

  useEffect(() => {
    void fetchReport(scope, false);
  }, [fetchReport, scope]);

  return (
    <div className="flex-1 overflow-y-auto px-6 py-5">
      <div className="max-w-5xl mx-auto space-y-4">
        {error && (
          <div className="px-3 py-2 rounded-lg bg-rose-500/10 text-xs text-rose-400">
            {error}
          </div>
        )}
        <StudentMentalModelPanel
          report={report}
          variant="student"
          scope={scope}
          onScopeChange={(nextScope) => setScope(nextScope)}
          onRefresh={() => void fetchReport(scope, true)}
          onOpenStudyLink={(url) => {
            const resolved = resolveStudyUrl(url);
            window.open(resolved, '_blank', 'noopener,noreferrer');
          }}
          isLoading={isLoading}
        />
      </div>
    </div>
  );
};
