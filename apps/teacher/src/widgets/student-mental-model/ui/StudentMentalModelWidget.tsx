'use client';

import React, { useCallback, useEffect, useState } from 'react';
import { StudentMentalModelPanel } from '@sbc/ui';
import { resolveStudyUrl } from '@sbc/routes';
import type { DiagnosisScope, StudentMentalModelReportDto } from '@sbc/types';

export interface StudentMentalModelWidgetProps {
  studentId: string;
  courseId: string;
  apiUrl: string;
}

/**
 * Контейнер-віджет `apps/teacher` для завантаження та візуалізації
 * 4-блокової карти Профілю мислення й Ментальної моделі обраного студента (`CONCEPT-05`).
 */
export const StudentMentalModelWidget: React.FC<StudentMentalModelWidgetProps> = ({
  studentId,
  courseId,
  apiUrl,
}) => {
  const [scope, setScope] = useState<DiagnosisScope>('COURSE');
  const [report, setReport] = useState<StudentMentalModelReportDto | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchReport = useCallback(
    async (targetScope: DiagnosisScope, refresh = false) => {
      if (!studentId || !courseId) return;
      setIsLoading(true);
      setError(null);
      try {
        const cleanBase = apiUrl.replace(/\/+$/, '');
        const basePrefix = cleanBase.endsWith('/api/v1') ? cleanBase : `${cleanBase}/api/v1`;
        const url =
          targetScope === 'CROSS_COURSE'
            ? `${basePrefix}/diagnosis/students/${encodeURIComponent(studentId)}/portfolio${refresh ? '?refresh=true' : ''}`
            : `${basePrefix}/diagnosis/students/${encodeURIComponent(studentId)}/courses/${encodeURIComponent(courseId)}/mental-model?scope=${targetScope}${refresh ? '&refresh=true' : ''}`;
        const res = await fetch(url);
        if (!res.ok) {
          throw new Error(`Помилка завантаження (${res.status})`);
        }
        const data: StudentMentalModelReportDto = await res.json();
        setReport(data);
      } catch (err) {
        setError((err as Error).message || 'Не вдалося завантажити звіт');
      } finally {
        setIsLoading(false);
      }
    },
    [apiUrl, courseId, studentId],
  );

  useEffect(() => {
    void fetchReport(scope, false);
  }, [fetchReport, scope]);

  return (
    <div className="space-y-3">
      {error && (
        <div className="px-3 py-2 rounded-lg bg-rose-500/10 text-xs text-rose-400">
          {error}
        </div>
      )}
      <StudentMentalModelPanel
        report={report}
        variant="teacher"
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
  );
};
