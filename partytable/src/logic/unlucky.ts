export type Rng = () => number

/** A round where one thing out of `count` is the bad one, and nobody knows which. Any pick can be the one. */
export interface Round { count: number; bad: number; picked: Set<number>; over: boolean }

export const newRound = (count: number, rng: Rng = Math.random): Round => ({ count, bad: Math.floor(rng() * count), picked: new Set(), over: false })

export function pick(r: Round, i: number): 'ignored' | 'safe' | 'bad' {
  if (r.over || r.picked.has(i) || i < 0 || i >= r.count) return 'ignored'
  r.picked.add(i)
  r.over = i === r.bad
  return r.over ? 'bad' : 'safe'
}

/** How drawn out a safe pick is: a third of the plain 0.74 seconds at a full table, growing exponentially to twice it, 1.5 seconds, for the last one. */
export function pace(r: Round): number {
  const steep = 4, along = Math.min(1, Math.max(0, (r.picked.size - 1) / (r.count - 2)))      // Counting the one just picked.
  return 0.33 + (1.67 * Math.expm1(steep * along)) / Math.expm1(steep)
}

export function shuffled<T>(list: readonly T[], rng: Rng = Math.random): T[] {
  const a = [...list]
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(rng() * (i + 1))
    ;[a[i], a[j]] = [a[j], a[i]]
  }
  return a
}

/** How long the light rests on each stop of a roulette: quick at first, then slower, ending on `loser`. */
export function spin(count: number, loser: number, rng: Rng = Math.random): { at: number; ms: number }[] {
  const from = Math.floor(rng() * count)
  const steps = Math.max(22, count * 3) + ((((loser - from - Math.max(22, count * 3)) % count) + count) % count)
  return Array.from({ length: steps + 1 }, (_, k) => ({ at: (from + k) % count, ms: 60 + 330 * (k / steps) ** 4 }))
}

/** Which way to turn words so somebody whose finger is at x, y (from the middle) reads them upright. */
export function facing(x: number, y: number, halfW: number, halfH: number): number {
  const dx = x / halfW, dy = y / halfH
  if (Math.abs(dy) >= Math.abs(dx)) return dy >= 0 ? 0 : 180
  return dx < 0 ? 90 : -90
}
