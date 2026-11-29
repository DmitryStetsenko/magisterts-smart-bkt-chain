import type { SkillGraphNode } from '@sbc/ui';

export type MilestoneSkillNode = SkillGraphNode & {
  moduleId?: string | null;
  moduleTitle?: string | null;
  moduleOrder?: number;
  moduleSlug?: string | null;
};

export interface ModuleMilestoneData {
  masteredNodes: MilestoneSkillNode[];
  unlockedNodes: MilestoneSkillNode[];
  isCourseCompleted: boolean;
}

/**
 * Визначає факт переходу принаймні одного модуля/навички у стан опанування (P(L) >= 0.85)
 * або розблокування наступних залежних модулів після успішної здачі завдання.
 */
export function detectModuleMilestone(
  prevNodes: MilestoneSkillNode[],
  nextNodes: MilestoneSkillNode[],
  evaluatedSkillId?: string,
  bktIsMastered?: boolean,
): ModuleMilestoneData | null {
  if (prevNodes.length === 0 || nextNodes.length === 0) {
    return null;
  }

  const prevById = new Map(prevNodes.map((n) => [n.id, n]));

  const masteredNodes = nextNodes.filter((next) => {
    const prev = prevById.get(next.id);
    if (!prev) return false;
    const prevMastered = prev.pMastery >= 0.85 || prev.status === 'MASTERED';
    const nowMastered =
      next.pMastery >= 0.85 ||
      next.status === 'MASTERED' ||
      (evaluatedSkillId === next.id && Boolean(bktIsMastered));
    return !prevMastered && nowMastered;
  });

  const unlockedNodes = nextNodes.filter((next) => {
    const prev = prevById.get(next.id);
    return Boolean(prev && prev.status === 'LOCKED' && next.status !== 'LOCKED');
  });

  if (masteredNodes.length === 0 && unlockedNodes.length === 0) {
    return null;
  }

  const isCourseCompleted =
    nextNodes.length > 0 &&
    nextNodes.every((n) => n.pMastery >= 0.85 || n.status === 'MASTERED');

  return {
    masteredNodes,
    unlockedNodes,
    isCourseCompleted,
  };
}
