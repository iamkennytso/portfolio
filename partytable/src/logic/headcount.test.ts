import { describe, expect, it } from 'vitest'
import { CALM, countAt, KINDS, LOOK, MAX, MIN, MOVES, newCrowd, SPEED, spread, TOTAL, where } from './headcount'

const seeded = (seed: number) => () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646
const every = (go: (seed: number) => void) => { for (let seed = 1; seed <= 3000; seed++) go(seed) }
const crowd = (seed: number) => newCrowd('bun', seeded(seed * 7919))
const within = (n: number, [lo, hi]: readonly [number, number]) => { expect(n).toBeGreaterThanOrEqual(lo); expect(n).toBeLessThanOrEqual(hi) }

describe('headcount', () => {
  it('has 2 to 10 to count in a big crowd when the lid drops', () => every((seed) => {
    const c = crowd(seed)
    const on = c.walkers.filter((w) => where(w, c.look) === 'on')
    within(countAt(c), [MIN, MAX])
    // The number is what a head by head look at the crowd gives.
    expect(on.filter((w) => w.kind === c.target).length).toBe(countAt(c))
    within(on.length, TOTAL)
    within(c.look, LOOK)
    within(c.speed, SPEED)
  }))

  it('gives every answer about as often', () => {
    const seen = Array<number>(MAX + 1).fill(0), rng = seeded(5)
    for (let i = 0; i < 9000; i++) seen[countAt(newCrowd(undefined, rng))]++
    expect(seen.slice(0, MIN)).toEqual([0, 0])
    for (let n = MIN; n <= MAX; n++) within(seen[n], [850, 1150])
  })

  it('has some of the ones to count come and go, and nobody half on or half off near the drop', () => every((seed) => {
    const c = crowd(seed)
    for (const w of c.walkers) {
      for (const t of [c.look - CALM, c.look, c.look + 9000]) expect(where(w, t)).not.toBe('crossing')
      expect(w.enter === null || w.leave === null).toBe(true)
    }
    within(c.walkers.filter((w) => w.enter !== null || w.leave !== null).length, MOVES)
    expect(c.walkers.some((w) => w.kind === c.target && w.enter !== null)).toBe(true)
    expect(c.walkers.some((w) => w.kind === c.target && w.leave !== null)).toBe(true)
  }))

  it('never asks for the same one twice running', () => {
    for (let seed = 1; seed < 300; seed++) for (const k of KINDS) expect(newCrowd(k, seeded(seed)).target).not.toBe(k)
  })

  it('spreads even the biggest crowd so that nobody is far behind another', () => {
    for (let seed = 1; seed <= 100; seed++) {
      const rng = seeded(seed * 31)
      // All in a heap, the worst it could be.
      const all = Array.from({ length: TOTAL[1] }, () => ({ x: rng() * 100, y: rng() * 100 }))
      spread(all, 89, 355, 200)
      all.forEach((a, i) => {
        expect(Math.hypot(a.x, a.y)).toBeLessThanOrEqual(356)
        for (const b of all.slice(i + 1)) expect(Math.hypot(a.x - b.x, a.y - b.y)).toBeGreaterThan(80)
      })
    }
  })
})
