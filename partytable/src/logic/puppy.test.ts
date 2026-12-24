import { describe, expect, it } from 'vitest'
import { at, LICKS, licks, losers, newRun, say, scoreAt, sniffing, type Kind } from './puppy'

function seeded(n: number) {
  let s = n >>> 0
  return () => ((s = (Math.imul(s, 1664525) + 1013904223) >>> 0) / 2 ** 32)
}
const KINDS: Kind[] = ['build', 'sniff', 'burst']
// Every kind with the least, the most and many middling rolls.
const runs = KINDS.flatMap((k) => [() => 0, () => 0.999999, ...Array.from({ length: 300 }, (_, i) => seeded(i * 7919 + 1))].map((r) => newRun(r, k)))

describe('a run', () => {
  it('takes between 1.5 and 3.5 seconds', () => {
    for (const r of runs) {
      expect(r.total).toBeGreaterThanOrEqual(1.5)
      expect(r.total).toBeLessThanOrEqual(3.5)
    }
  })
  it('starts at the start, never goes backwards and always reaches the snack', () => {
    for (const r of runs) {
      expect(at(r, 0)).toBe(0)
      let last = 0
      for (let t = 0; t <= r.total + 0.05; t += 0.01) {
        const p = at(r, t)
        expect(p).toBeGreaterThanOrEqual(last - 1e-9)
        expect(p).toBeLessThanOrEqual(1)
        last = p
      }
      expect(last).toBe(1)
      expect(at(r, r.total - 1e-6)).toBeCloseTo(1, 4)
    }
  })
  it('has no jumps, and a last stretch slow enough to judge', () => {
    for (const r of runs) for (let t = 0; t < r.total; t += 0.01) {
      const step = at(r, t + 0.01) - at(r, t)
      expect(step).toBeLessThan(0.0127)
      if (at(r, t) > 0.7) expect(step).toBeLessThan(0.0085)
    }
  })
  it('only stands still for a sniff', () => {
    for (const r of runs) expect(r.legs.some((l) => sniffing(r, l.t + l.dur / 2))).toBe(r.kind === 'sniff')
  })
  it('picks every kind', () => {
    expect([0, 0.5, 0.999999].map((n) => newRun(() => n).kind)).toEqual(KINDS)
  })
})

describe('the dome', () => {
  const r = newRun(seeded(3), 'build')
  it('scores what was left, and nothing once eaten', () => {
    expect(scoreAt(r, 0)).toBe(LICKS)
    expect(scoreAt(r, r.total - 0.001)).toBe(1)
    expect(scoreAt(r, r.total)).toBeNull()
    expect(scoreAt(r, r.total + 1)).toBeNull()
  })
  it('scores better the later it is', () => {
    expect(scoreAt(r, r.total * 0.9)!).toBeLessThan(scoreAt(r, r.total * 0.5)!)
  })
  it('says how it went', () => {
    expect([say(12), say(3), say(null), licks(1)]).toEqual(['12 licks away', 'SO CLOSE!', 'EATEN!', '1 lick away'])
  })
})

describe('the losers', () => {
  it('is the furthest away', () => expect(losers([5, 12, 2])).toEqual([1]))
  it('takes every tie for worst', () => expect(losers([12, 3, 12, 4])).toEqual([0, 2]))
  it('is everybody when all tie', () => expect(losers([7, 7, 7])).toEqual([0, 1, 2]))
  it('counts an eaten snack worse than any stop', () => expect(losers([LICKS, null, 1])).toEqual([1]))
  it('takes every eaten snack', () => expect(losers([null, 30, null])).toEqual([0, 2]))
})
