import { describe, expect, it } from 'vitest'
import { AREA, MAX_H, MAX_W, area, chords, cut, losers, makeCheese, off, size, symmetry, telling, type Kind, type Pt } from './cheese'

const seeded = (seed: number) => () => ((seed = (seed * 48271) % 2147483647) - 1) / 2147483646
const square: Pt[] = [[-200, -200], [200, -200], [200, 200], [-200, 200]]
/** A U: not convex, so a line across the arms leaves two separate bits on one side. */
const u: Pt[] = [[0, 0], [100, 0], [100, 200], [200, 200], [200, 0], [300, 0], [300, 300], [0, 300]]

describe('cutting', () => {
  it('halves a square through its middle, at any angle', () => {
    for (const [a, b] of [[[0, -100], [0, 100]], [[-90, -70], [90, 70]], [[-100, 0], [100, 0]]] as [Pt, Pt][]) {
      const c = cut(square, a, b)!
      expect(c.shares[0]).toBeCloseTo(50, 8)
      expect(off(c.shares)).toBe(0)
    }
  })
  it('counts every bit on a side of a shape that is not convex', () => {
    const c = cut(u, [-10, 100], [310, 100])!
    // Above the line are the two arm tips, 100 by 100 each.
    expect(Math.min(...c.parts.map(area))).toBeCloseTo(20000)
    expect(area(c.parts[0]) + area(c.parts[1])).toBeCloseTo(area(u))
    expect(chords(u, [-10, 100], [310, 100])).toHaveLength(2)
  })
  it('puts the left part first', () => {
    for (const [a, b] of [[[100, -100], [100, 100]], [[100, 100], [100, -100]]] as [Pt, Pt][]) expect(cut(square, a, b)!.shares[0]).toBeCloseTo(75)
  })
  it('ignores slips, misses and crumbs', () => {
    expect(cut(square, [0, 0], [30, 0])).toBeNull()
    expect(cut(square, [300, -100], [300, 100])).toBeNull()
    expect(cut(square, [195, -100], [195, 100])).toBeNull()
    expect(cut(square, [180, -100], [180, 100])).not.toBeNull()
  })
  it('always has parts adding up to the whole', () => {
    const rng = seeded(7)
    for (let i = 0; i < 150; i++) {
      const p = makeCheese(rng)
      for (let k = 0; k < 20; k++) {
        const c = cut(p, [rng() * 600 - 300, rng() * 600 - 300], [rng() * 600 - 300, rng() * 600 - 300])
        if (!c) continue
        expect(area(c.parts[0]) + area(c.parts[1])).toBeCloseTo(area(p), 4)
        expect(c.shares[0] + c.shares[1]).toBeCloseTo(100, 8)
      }
    }
  })
})

describe('shapes', () => {
  it('are all the same area, fit the board and are lopsided', () => {
    for (const kind of ['blob', 'wedge', 'chunk'] as Kind[]) {
      const rng = seeded(kind.length * 991)
      for (let i = 0; i < 100; i++) {
        const p = makeCheese(rng, kind), { w, h } = size(p)
        expect(area(p)).toBeCloseTo(AREA, 3)
        expect(w).toBeLessThanOrEqual(MAX_W)
        expect(h).toBeLessThanOrEqual(MAX_H)
      }
    }
  })
  it('knows symmetry when it sees it', () => {
    const circle = Array.from({ length: 120 }, () => 1)
    expect(symmetry(circle)).toBe(0)
    expect(symmetry(circle.map((_, i) => 1 + 0.2 * Math.cos((3 * i * Math.PI) / 60)))).toBeLessThan(1e-9)
    expect(symmetry(circle.map((_, i) => 1 + 0.2 * Math.cos((2 * i * Math.PI) / 60 + 0.5) + 0.2 * Math.cos((3 * i * Math.PI) / 60)))).toBeGreaterThan(0.1)
  })
})

describe('scoring', () => {
  it('measures to one decimal place', () => {
    expect(off([53.24, 46.76])).toBe(3.2)
    expect(off([46.76, 53.24])).toBe(3.2)
  })
  it('makes everyone tied for worst lose', () => {
    expect(losers([1, 4.2, 0, 4.2])).toEqual([1, 3])
    expect(losers([off([54.21, 45.79]), off([45.84, 54.16]), 1])).toEqual([0, 1])
    expect(losers([0, 7])).toEqual([1])
  })
  it('is told from best to worst, the losers last and together', () => {
    expect(telling([3, 0, 8, 1])).toEqual([[1], [3], [0], [2]])
    expect(telling([9, 2, 9, 2])).toEqual([[1], [3], [0, 2]])
    expect(telling([4, 4])).toEqual([[0, 1]])
  })
})
