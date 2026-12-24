import { t } from '../lang'

/** How far the whole run is, in licks. */
export const LICKS = 40
/** This near or nearer is SO CLOSE. */
export const CLOSE = 3

export type Kind = 'build' | 'sniff' | 'burst'
/** A stretch of the run: it starts at time t and place p going v, and speeds up or slows down evenly. */
interface Leg { t: number; p: number; v: number; a: number; dur: number }
export interface Run { kind: Kind; legs: Leg[]; total: number }
/** Licks still to go when the dome came down; null is an eaten snack. */
export type Score = number | null

/** A run from 0 (the start) to 1 (the snack), times in seconds. The last stretch is always slow enough to judge. */
export function newRun(rng: () => number = Math.random, kind?: Kind): Run {
  const between = (a: number, b: number) => a + rng() * (b - a)
  kind ??= (['build', 'sniff', 'burst'] as const)[Math.min(2, Math.floor(rng() * 3))]
  // [how far, speed at the start, speed at the end], or [how long it stands still].
  let plan: ([number, number, number] | [number])[], pace: number
  if (kind === 'build') {
    plan = [[0.35, 0.18, 0.55], [0.35, 0.55, 0.75], [0.3, 0.75, 0.66]]
    pace = between(0.88, 1.12)
  } else if (kind === 'sniff') {
    const s = between(0.3, 0.5)
    plan = [[s, 0.2, 0.6], [0.08, 0.6, 0], [between(0.4, 0.8)], [0.07, 0, 0.45], [0.85 - s, 0.45, 0.7]]
    pace = between(0.93, 1.1)
  } else {
    const s = between(0.18, 0.3)
    plan = [[s, 0.2, 0.5], [0.1, 0.5, 1.1], [0.15, 1.1, 1.1], [0.1, 1.1, 0.5], [0.65 - s, 0.5, 0.66]]
    pace = between(0.9, 1.12)
  }
  const legs: Leg[] = []
  let t = 0, p = 0
  for (const step of plan) {
    if (step.length === 1) { legs.push({ t, p, v: 0, a: 0, dur: step[0] }); t += step[0]; continue }
    const [d, v0, v1] = [step[0], step[1] * pace, step[2] * pace], dur = (2 * d) / (v0 + v1)
    legs.push({ t, p, v: v0, a: (v1 - v0) / dur, dur })
    t += dur
    p += d
  }
  return { kind, legs, total: t }
}

export function at(run: Run, t: number) {
  if (t >= run.total) return 1
  let leg = run.legs[0]
  for (const l of run.legs) if (l.t <= t) leg = l
  const s = Math.max(0, t - leg.t)
  return Math.min(1, leg.p + leg.v * s + (leg.a * s * s) / 2)
}

/** Is it standing still to sniff? */
export const sniffing = (run: Run, t: number) => run.legs.some((l) => l.v === 0 && l.a === 0 && t >= l.t && t < l.t + l.dur)

/** The dome comes down t seconds into the run. */
export function scoreAt(run: Run, t: number): Score {
  if (t >= run.total) return null
  return Math.max(1, Math.min(LICKS, Math.ceil((1 - at(run, t)) * LICKS - 1e-6)))
}

/** Who loses: everybody whose snack was eaten; if nobody's was, everybody who stopped it furthest away. */
export function losers(scores: Score[]): number[] {
  const worst = scores.includes(null) ? null : Math.max(...(scores as number[]))
  return scores.flatMap((s, i) => (s === worst ? [i] : []))
}

export const say = (s: Score) => (s === null ? t('EATEN!') : s <= CLOSE ? t('SO CLOSE!') : licks(s))
export const licks = (n: number) => t(n === 1 ? '{n} lick away' : '{n} licks away', { n })
