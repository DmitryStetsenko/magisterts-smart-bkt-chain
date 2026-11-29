'use client';

import React from 'react';
import { ArrowRight, BookOpen, GitBranch } from 'lucide-react';
import type { PrerequisiteDominoChainDto } from '@sbc/types';

export interface DominoChainAlertProps {
  chains?: PrerequisiteDominoChainDto[];
  onOpenStudyLink?: (url: string) => void;
  className?: string;
}

export const DominoChainAlert: React.FC<DominoChainAlertProps> = ({
  chains = [],
  onOpenStudyLink,
  className = '',
}) => {
  if (chains.length === 0) {
    return null;
  }

  return (
    <section
      className={`space-y-2.5 ${className}`}
      data-testid="domino-chain-alert"
    >
      <div className="flex items-center gap-2">
        <GitBranch className="w-4 h-4 text-amber-500 shrink-0" />
        <h4 className="text-xs font-bold uppercase tracking-wider text-[var(--sbc-text-primary,#cccccc)]">
          Ланцюг передумов («Ефект доміно»)
        </h4>
      </div>

      <div className="space-y-2">
        {chains.slice(0, 2).map((chain) => (
          <div
            key={chain.originConceptKey}
            className="px-3 py-2.5 rounded-lg bg-amber-500/10 space-y-1.5"
          >
            <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
              <div className="flex flex-wrap items-center gap-1.5 font-medium text-[var(--sbc-text-primary,#cccccc)]">
                <span className="font-mono font-semibold text-amber-700 dark:text-amber-300">
                  {chain.originConceptKey}
                </span>
                <ArrowRight className="w-3.5 h-3.5 text-amber-500 shrink-0" />
                <span className="text-[11px] font-mono text-[var(--sbc-text-muted,#909090)]">
                  {chain.affectedDownstreamConcepts.join(', ')}
                </span>
              </div>

              {chain.recommendedStudyUrl && (
                <a
                  href={chain.recommendedStudyUrl}
                  onClick={(e) => {
                    if (onOpenStudyLink) {
                      e.preventDefault();
                      onOpenStudyLink(chain.recommendedStudyUrl);
                    }
                  }}
                  className="inline-flex items-center gap-1 text-[11px] font-semibold text-amber-700 dark:text-amber-300 hover:underline"
                >
                  <BookOpen className="w-3 h-3" /> Повторити базу
                </a>
              )}
            </div>

            <p className="text-[11px] text-[var(--sbc-text-muted,#909090)] leading-relaxed">
              {chain.explanation}
            </p>
          </div>
        ))}
      </div>
    </section>
  );
};
