import { shuffled, type Rng } from './unlucky'

export const KINDS = ['dumpling', 'bun', 'riceball', 'siumai', 'mochi'] as const
export type Kind = (typeof KINDS)[number]

/** How long it takes to walk in or out, and how long everybody has stopped coming and going before the lid drops. */
export const WALK = 900
export const CALM = 700
/** Ten at most, because that is how many fingers there are. */
export const MIN = 2
export const MAX = 10

/**
 * The one difficulty, hard, with a little luck of the draw between games. look: how long the lid is up (ms). total: how many are in
 * the steamer when it shuts, so a low answer hides in as big a crowd as a high one. speed: units a second. moves: how many walk in or out.
 */
export const LOOK = [4300, 4800] as const
export const TOTAL = [24, 28] as const
export const SPEED = [145, 170] as const
export const MOVES = [6, 8] as const

/** When somebody walks in or out, both in ms from the lid lifting. null: there from the start, or staying. */
export interface Walker { kind: Kind; enter: number | null; leave: number | null }
export interface Crowd { target: Kind; look: number; speed: number; walkers: Walker[] }
export type Where = 'on' | 'off' | 'crossing'

const between = ([lo, hi]: readonly [number, number], rng: Rng) => lo + Math.floor(rng() * (hi - lo + 1))

export function where(w: Walker, t: number): Where {
  if (w.enter !== null) {
    if (t < w.enter) return 'off'
    if (t < w.enter + WALK) return 'crossing'
  }
  if (w.leave !== null) {
    if (t >= w.leave + WALK) return 'off'
    if (t >= w.leave) return 'crossing'
  }
  return 'on'
}

/** The answer: how many of the one to count are there when the lid drops. */
export const countAt = (c: Crowd, t: number = c.look) => c.walkers.filter((w) => w.kind === c.target && where(w, t) === 'on').length

/** before: what was counted last game, so that Again asks for something else. */
export function newCrowd(before?: Kind, rng: Rng = Math.random): Crowd {
  const target = shuffled(KINDS.filter((k) => k !== before), rng)[0]
  const look = between(LOOK, rng), total = between(TOTAL, rng), speed = between(SPEED, rng), moves = between(MOVES, rng)
  const answer = between([MIN, MAX], rng)
  const alike = shuffled(KINDS.filter((k) => k !== target), rng)
  const who = (kind: Kind): Walker => ({ kind, enter: null, leave: null })
  const ones = Array.from({ length: answer }, () => who(target))
  const others = Array.from({ length: total - answer }, (_, i) => who(alike[i % alike.length]))
  const when = () => between([500, look - CALM - WALK], rng)

  // Some of the ones to count are always on the move, both ways.
  const leaving = Math.floor(moves / 2), arriving = moves - leaving
  const onesIn = between([1, Math.min(answer, Math.ceil(arriving / 2))], rng)
  for (const w of [...ones.slice(0, onesIn), ...shuffled(others, rng).slice(0, arriving - onesIn)]) w.enter = when()
  const onesOut = between([1, Math.ceil(leaving / 2)], rng)
  const goers = Array.from({ length: leaving }, (_, i) => {
    const w = who(i < onesOut ? target : alike[between([0, alike.length - 1], rng)])
    w.leave = when()
    return w
  })

  return { target, look, speed, walkers: shuffled([...ones, ...others, ...goers], rng) }
}

/** Pushes apart any closer than gap, inside a circle of the given radius, so that nobody ends up hidden. */
export function spread(all: { x: number; y: number }[], gap: number, room: number, passes: number, strength = 1) {
  for (let pass = 0; pass < passes; pass++) {
    let moved = false
    for (let i = 0; i < all.length; i++) {
      const a = all[i]
      for (let j = i + 1; j < all.length; j++) {
        const b = all[j]
        let dx = b.x - a.x, dy = b.y - a.y
        const d = Math.hypot(dx, dy)
        if (d >= gap) continue
        if (d < 0.01) { dx = 1; dy = 0 }
        const push = ((gap - d) / 2) * strength, n = Math.max(d, 1)
        a.x -= (dx / n) * push; a.y -= (dy / n) * push
        b.x += (dx / n) * push; b.y += (dy / n) * push
        moved = true
      }
    }
    for (const a of all) {
      const r = Math.hypot(a.x, a.y)
      if (r > room) { a.x *= room / r; a.y *= room / r }
    }
    if (!moved) return
  }
}
