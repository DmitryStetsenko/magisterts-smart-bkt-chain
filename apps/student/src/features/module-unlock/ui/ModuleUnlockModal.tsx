'use client';

import React from 'react';
import {
  ArrowRight,
  Award,
  BookOpen,
  Brain,
  CheckCircle2,
  Unlock,
} from 'lucide-react';
import { Button, Modal } from '@sbc/ui';
import { resolveStudyUrl } from '@sbc/routes';
import type { ModuleMilestoneData } from '../model/detectMilestone';

export interface ModuleUnlockModalProps {
  milestone: ModuleMilestoneData | null;
  courseSlug: string;
  onClose: () => void;
  onContinueNext: () => void;
  onOpenMentalModel: () => void;
}

/**
 * Святкове повідомлення про успішне опанування модуля/навички та розблокування
 * наступних розділів графа знань (`apps/student`).
 */
export const ModuleUnlockModal: React.FC<ModuleUnlockModalProps> = ({
  milestone,
  courseSlug,
  onClose,
  onContinueNext,
  onOpenMentalModel,
}) => {
  if (!milestone) return null;

  const hasUnlocked = milestone.unlockedNodes.length > 0;
  const firstUnlocked = milestone.unlockedNodes[0];
  const studyHref = firstUnlocked?.moduleSlug
    ? resolveStudyUrl(`/courses/${courseSlug}/${firstUnlocked.moduleSlug}`)
    : resolveStudyUrl(`/courses/${courseSlug}`);

  const modalTitle = milestone.isCourseCompleted
    ? 'Курс повністю опановано!'
    : hasUnlocked
      ? 'Модуль пройдено — відкрито новий рівень!'
      : 'Модуль успішно опановано!';

  return (
    <Modal
      isOpen={Boolean(milestone)}
      onClose={onClose}
      size="lg"
      dialogTestId="module-unlock-modal"
      closeTestId="close-module-unlock-modal"
      icon={<Award className="w-5 h-5 text-emerald-400" />}
      title={modalTitle}
      subtitle="Баєсівська модель BKT зафіксувала досягнення порогової майстерності (P(L) ≥ 85%)."
      footer={
        <div className="flex flex-wrap items-center justify-between gap-2 w-full">
          <div className="flex flex-wrap items-center gap-2">
            <Button
              variant="secondary"
              size="sm"
              onClick={() => {
                onClose();
                onOpenMentalModel();
              }}
              leftIcon={<Brain className="w-3.5 h-3.5" />}
            >
              Карта розуміння
            </Button>
            <a
              href={studyHref}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium bg-[var(--sbc-bg-subtle,#262626)] text-[var(--sbc-text-primary,#cccccc)] hover:opacity-85"
            >
              <BookOpen className="w-3.5 h-3.5 text-sky-400" />
              Теорія в Підручнику
            </a>
          </div>

          <Button
            variant="primary"
            size="sm"
            onClick={() => {
              onClose();
              onContinueNext();
            }}
            rightIcon={<ArrowRight className="w-3.5 h-3.5" />}
            data-testid="module-unlock-continue-btn"
          >
            {hasUnlocked
              ? 'Перейти до наступного модуля'
              : 'Продовжити навчання'}
          </Button>
        </div>
      }
    >
      <div className="space-y-4">
        {milestone.masteredNodes.length > 0 && (
          <div className="space-y-2">
            <div className="text-[11px] font-bold uppercase tracking-wider text-[var(--sbc-text-muted,#909090)] flex items-center gap-1.5">
              <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
              Опановані теми / модулі
            </div>
            <div className="space-y-1.5">
              {milestone.masteredNodes.map((node) => (
                <div
                  key={node.id}
                  className="flex items-center justify-between gap-3 px-3 py-2 rounded-lg bg-emerald-950/35 border border-emerald-500/30 text-xs"
                >
                  <div className="flex items-center gap-2 min-w-0">
                    <span className="font-mono text-[10px] uppercase text-emerald-300 shrink-0">
                      Модуль {node.moduleOrder ?? 1}
                    </span>
                    <span className="font-semibold text-[var(--sbc-text-primary,#cccccc)] truncate">
                      {node.title}
                    </span>
                  </div>
                  <span className="font-mono font-bold text-emerald-300 shrink-0">
                    {(node.pMastery * 100).toFixed(1)}%
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}

        {hasUnlocked && (
          <div className="space-y-2">
            <div className="text-[11px] font-bold uppercase tracking-wider text-[var(--sbc-text-muted,#909090)] flex items-center gap-1.5">
              <Unlock className="w-3.5 h-3.5 text-indigo-400" />
              Щойно розблоковано
            </div>
            <div className="space-y-1.5">
              {milestone.unlockedNodes.map((node) => (
                <div
                  key={node.id}
                  className="flex items-center justify-between gap-3 px-3 py-2 rounded-lg bg-indigo-950/35 border border-indigo-500/30 text-xs"
                >
                  <div className="flex items-center gap-2 min-w-0">
                    <span className="font-mono text-[10px] uppercase text-indigo-300 shrink-0">
                      Модуль {node.moduleOrder ?? '•'}
                    </span>
                    <span className="font-medium text-[var(--sbc-text-primary,#cccccc)] truncate">
                      {node.title}
                    </span>
                  </div>
                  <span className="text-[11px] font-semibold text-indigo-300 shrink-0">
                    Доступно
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}

        {milestone.isCourseCompleted && (
          <div className="px-3 py-2.5 rounded-lg bg-amber-950/30 border border-amber-500/30 text-xs text-amber-300">
            Вітаємо! Усі доступні модулі курсу опановано. Ви можете переглянути підсумковий Профіль мислення та Ментальну модель.
          </div>
        )}
      </div>
    </Modal>
  );
};
