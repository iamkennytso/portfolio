import type { Round } from './unlucky'

/** How long a slice takes, as a share of the full time (about 1.3 seconds): barely slower at first, and slowing most between the last picks that are still a gamble. */
export function crawl(r: Round, fast = 0.3, slow = 1, bend = 3): number {
  const t = Math.min(1, (r.picked.size - 1) / (r.count - 2))
  return fast + ((slow - fast) * Math.expm1(bend * t)) / Math.expm1(bend)
}
