'use client';

import React, { useState } from 'react';
import {
  AlertCircle,
  BookOpen,
  CheckCircle2,
  CircleDashed,
  HelpCircle,
  Layers,
} from 'lucide-react';
import type {
  DominantErrorLayer,
  MentalModelNodeDto,
  MentalModelNodeState,
} from '@sbc/types';

export interface MentalModelDagMapProps {
  nodes: MentalModelNodeDto[];
  variant?: 'teacher' | 'student';
  onOpenStudyLink?: (url: string) => void;
  className?: string;
}

const STATE_CONFIG: Record<
  MentalModelNodeState,
  {
    label: string;
    studentLabel: string;
    dotClass: string;
    pillClass: string;
    Icon: React.ComponentType<{ className?: string }>;
  }
> = {
  CONSOLIDATED: {
    label: 'CONSOLIDATED',
    studentLabel: 'Стійке володіння',
    dotClass: 'bg-emerald-500',
    pillClass: 'text-emerald-300 bg-emerald-950/40 border border-emerald-500/30',
    Icon: CheckCircle2,
  },
  FRAGILE: {
    label: 'FRAGILE',
    studentLabel: 'Варто закріпити',
    dotClass: 'bg-amber-500',
    pillClass: 'text-amber-300 bg-amber-950/40 border border-amber-500/30',
    Icon: HelpCircle,
  },
  DISTORTED: {
    label: 'DISTORTED',
    studentLabel: 'Типова неточність',
    dotClass: 'bg-rose-500',
    pillClass: 'text-rose-300 bg-rose-950/40 border border-rose-500/30',
    Icon: AlertCircle,
  },
  UNFORMED: {
    label: 'UNFORMED',
    studentLabel: 'Ще формується',
    dotClass: 'bg-zinc-400',
    pillClass:
      'text-[var(--sbc-text-muted,#909090)] bg-[var(--sbc-bg-subtle,#262626)] border border-[var(--sbc-border-subtle,#2b2b2b)]',
    Icon: CircleDashed,
  },
};

const ERROR_LAYER_LABEL: Record<DominantErrorLayer, string> = {
  SYNTAX: 'Синтаксис',
  EDGE_CASE: 'Крайові умови',
  CONCEPTUAL: 'Концепція',
  NONE: 'Без збоїв',
};

export const MentalModelDagMap: React.FC<MentalModelDagMapProps> = ({
  nodes,
  variant = 'teacher',
  onOpenStudyLink,
  className = '',
}) => {
  const [selectedKey, setSelectedKey] = useState<string | null>(null);

  if (nodes.length === 0) {
    return null;
  }

  const selectedNode = nodes.find((n) => n.conceptKey === selectedKey) || null;

  return (
    <section
      className={`space-y-3 ${className}`}
      data-testid="mental-model-dag-map"
    >
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <Layers className="w-4 h-4 text-emerald-500 shrink-0" />
          <h4 className="text-xs font-bold uppercase tracking-wider text-[var(--sbc-text-primary,#cccccc)]">
            Карта ментальної моделі
          </h4>
          <span className="text-[11px] font-mono text-[var(--sbc-text-tertiary,#6e6e6e)]">
            ({nodes.length})
          </span>
        </div>

        {/* Легенда */}
        <div className="flex flex-wrap items-center gap-3 text-[11px] text-[var(--sbc-text-muted,#909090)]">
          {(['CONSOLIDATED', 'FRAGILE', 'DISTORTED', 'UNFORMED'] as const).map(
            (st) => (
              <span key={st} className="inline-flex items-center gap-1">
                <span
                  className={`w-2 h-2 rounded-full ${STATE_CONFIG[st].dotClass}`}
                />
                {variant === 'teacher' ? st : STATE_CONFIG[st].studentLabel}
              </span>
            ),
          )}
        </div>
      </div>

      {/* Сітка вузлів без вкладених рамок */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2">
        {nodes.map((node) => {
          const cfg = STATE_CONFIG[node.state];
          const Icon = cfg.Icon;
          const isSelected = selectedKey === node.conceptKey;
          const masteryPct = Math.round(node.masteryProbability * 100);

          return (
            <button
              key={node.conceptKey}
              type="button"
              onClick={() =>
                setSelectedKey(isSelected ? null : node.conceptKey)
              }
              className={`text-left px-3 py-2.5 rounded-lg border transition-colors cursor-pointer ${
                isSelected
                  ? 'bg-[var(--sbc-bg-surface,#1f1f1f)] border-indigo-500/60 ring-1 ring-indigo-500/40'
                  : 'bg-[var(--sbc-bg-surface,#1f1f1f)] border-[var(--sbc-border-subtle,#2b2b2b)] hover:border-[var(--sbc-border-strong,#333333)]'
              }`}
            >
              <div className="flex items-start justify-between gap-2">
                <span className="text-xs font-medium text-[var(--sbc-text-primary,#cccccc)] line-clamp-1">
                  {node.label}
                </span>
                <span className="text-[11px] font-mono font-semibold text-[var(--sbc-text-muted,#909090)] shrink-0">
                  {masteryPct}%
                </span>
              </div>

              <div className="mt-1.5 flex items-center justify-between gap-2">
                <span
                  className={`inline-flex items-center gap-1 px-1.5 py-0.5 rounded text-[10px] font-semibold ${cfg.pillClass}`}
                >
                  <Icon className="w-3 h-3" />
                  {variant === 'teacher' ? cfg.label : cfg.studentLabel}
                </span>

                {node.dominantErrorLayer !== 'NONE' && (
                  <span className="text-[10px] text-[var(--sbc-text-tertiary,#6e6e6e)]">
                    {ERROR_LAYER_LABEL[node.dominantErrorLayer]}
                  </span>
                )}
              </div>
            </button>
          );
        })}
      </div>

      {/* Деталізація кластерів дистракторів/оман обраного вузла */}
      {selectedNode && (
        <div className="px-3 py-2.5 rounded-lg bg-[var(--sbc-bg-surface,#1f1f1f)] border border-[var(--sbc-border-subtle,#2b2b2b)] space-y-2 text-xs">
          <div className="flex items-center justify-between">
            <span className="font-semibold text-[var(--sbc-text-primary,#cccccc)]">
              {selectedNode.label}
            </span>
            <span className="text-[11px] font-mono text-[var(--sbc-text-muted,#909090)]">
              P(L)={Math.round(selectedNode.masteryProbability * 100)}% · Помилки:{' '}
              {ERROR_LAYER_LABEL[selectedNode.dominantErrorLayer]}
            </span>
          </div>

          {selectedNode.misconceptionClusters.length > 0 ? (
            <div className="space-y-1.5">
              <div className="text-[11px] text-[var(--sbc-text-muted,#909090)]">
                Виявлені кластери оман:
              </div>
              <div className="flex flex-wrap gap-2">
                {selectedNode.misconceptionClusters.map((c) => (
                  <div
                    key={c.tag}
                    className="inline-flex items-center gap-2 px-2 py-1 rounded bg-rose-950/35 border border-rose-500/25 text-rose-300 text-[11px]"
                  >
                    <span className="font-mono font-semibold">{c.tag}</span>
                    <span>×{c.occurrences}</span>
                    {c.recommendedStudyUrl && (
                      <a
                        href={c.recommendedStudyUrl}
                        onClick={(e) => {
                          if (onOpenStudyLink) {
                            e.preventDefault();
                            onOpenStudyLink(c.recommendedStudyUrl!);
                          }
                        }}
                        className="inline-flex items-center gap-1 underline hover:opacity-80"
                      >
                        <BookOpen className="w-3 h-3" /> До теорії
                      </a>
                    )}
                  </div>
                ))}
              </div>
            </div>
          ) : (
            <p className="text-[11px] text-[var(--sbc-text-muted,#909090)]">
              Повторюваних дистракторних оман для цього вузла не зафіксовано.
            </p>
          )}
        </div>
      )}
    </section>
  );
};
