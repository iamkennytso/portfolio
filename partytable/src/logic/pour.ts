import { t } from '../lang'

// Perfect Pour. Levels are fractions of the glass's inside: 0 the floor, 1 the rim.

/** A touch shorter than this never pours, so a stray tap costs nobody their turn. */
export const DEAD = 150
/** How long the foam goes on rising once the tap is shut. */
export const RISE_MS = 1100
/** The flow starts at START of a glass a second and gains GAIN every second; the foam rises FOAM of a glass for every second poured. */
const START = 0.11, GAIN = 0.035, FOAM = 0.04

const secs = (ms: number) => Math.max(0, ms - DEAD) / 1000

/** Where the top is while the tap is still running. */
export function liquid(ms: number) { const t = secs(ms); return START * t + (GAIN / 2) * t * t }
/** How much higher it will climb after letting go. No luck in it: the longer the pour, the more. */
export function foamRise(ms: number) { return FOAM * secs(ms) }
/** Where it settles. */
export function settled(ms: number) { return liquid(ms) + foamRise(ms) }
/** How much of the rise has happened `since` ms after letting go: quick, then creeping. */
export function risen(since: number) { const k = Math.min(1, Math.max(0, since / RISE_MS)); return 1 - (1 - k) ** 2 }

/** The hold that settles exactly on `level`. */
export function holdFor(level: number) {
  const b = START + FOAM, a = GAIN / 2
  return DEAD + (1000 * (Math.sqrt(b * b + 4 * a * level) - b)) / (2 * a)
}

export const newTarget = (rng: () => number = Math.random) => 0.55 + rng() * 0.3

/** `off` is in whole percent of the glass, over the line if positive. A spill has no number. */
export interface Score { off: number; spilt: boolean }

export function judge(level: number, target: number): Score {
  if (level > 1) return { off: 0, spilt: true }
  const off = Math.round((level - target) * 100)
  return { off: Math.abs(off) <= 1 ? 0 : off, spilt: false }
}

export function words(s: Score) { return s.spilt ? t('SPILT IT!') : s.off === 0 ? t('PERFECT!') : t(s.off > 0 ? '{n}% over' : '{n}% under', { n: Math.abs(s.off) }) }

/** A spill is as bad as it gets. */
const badness = (s: Score) => (s.spilt ? Infinity : Math.abs(s.off))

/** Who loses: whoever is furthest off, all of them if they tie. */
export function losers(scores: Score[]) {
  const worst = Math.max(...scores.map(badness))
  return scores.flatMap((s, i) => (badness(s) === worst ? [i] : []))
}
