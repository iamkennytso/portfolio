import { describe, expect, it } from 'vitest'
import { DEAD, foamRise, holdFor, judge, liquid, losers, newTarget, risen, RISE_MS, settled, words } from './pour'

describe('pouring', () => {
  it('pours nothing for a stray tap', () => {
    expect(settled(0)).toBe(0)
    expect(settled(DEAD)).toBe(0)
  })
  it('speeds up the longer it is held', () => {
    const first = liquid(1150) - liquid(150), third = liquid(3150) - liquid(2150)
    expect(third).toBeGreaterThan(first)
  })
  it('foams more after a longer pour, the same every time', () => {
    expect(foamRise(3000)).toBeGreaterThan(foamRise(2000))
    expect(foamRise(3000)).toBe(foamRise(3000))
    expect(settled(3000)).toBeCloseTo(liquid(3000) + foamRise(3000))
  })
  it('rises for about a second and then stops', () => {
    expect(risen(0)).toBe(0)
    expect(risen(RISE_MS / 2)).toBeGreaterThan(0.5)
    expect(risen(RISE_MS)).toBe(1)
    expect(risen(5000)).toBe(1)
  })
  it('can be aimed', () => {
    for (const t of [0.55, 0.7, 0.85, 1]) expect(settled(holdFor(t))).toBeCloseTo(t)
  })
  it('puts the line between 55 and 85 percent', () => {
    expect(newTarget(() => 0)).toBeCloseTo(0.55)
    expect(newTarget(() => 0.999999)).toBeCloseTo(0.85)
  })
})

describe('scoring', () => {
  it('says how far off in percent', () => {
    expect(words(judge(0.74, 0.7))).toBe('4% over')
    expect(words(judge(0.68, 0.7))).toBe('2% under')
    expect(words(judge(0.709, 0.7))).toBe('PERFECT!')
    expect(words(judge(0.691, 0.7))).toBe('PERFECT!')
    expect(words(judge(1.02, 0.7))).toBe('SPILT IT!')
    expect(judge(1, 0.7).spilt).toBe(false)
  })
  it('makes the furthest off lose', () => {
    expect(losers([judge(0.72, 0.7), judge(0.6, 0.7), judge(0.75, 0.7)])).toEqual([1])
  })
  it('makes everyone tied for worst lose, over or under', () => {
    expect(losers([judge(0.75, 0.7), judge(0.71, 0.7), judge(0.65, 0.7)])).toEqual([0, 2])
    expect(losers([judge(0.7, 0.7), judge(0.709, 0.7)])).toEqual([0, 1])
  })
  it('counts a spill as the worst, and every spill the same', () => {
    expect(losers([judge(0.1, 0.8), judge(1.01, 0.8), judge(0.8, 0.8), judge(1.4, 0.8)])).toEqual([1, 3])
  })
})
