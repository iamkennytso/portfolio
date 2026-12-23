import { describe, expect, it } from 'vitest'
import { facing, newRound, pace, pick, spin } from './unlucky'
import { SUSHI_NAMES } from '../sushi-names'
import spots from '../sushi-spots.json'
import { flip, newMemory, outcome, SYMBOLS, type SymbolName } from './memory'

describe('one bad pick', () => {
  it('goes off on the bad one only, and each counts once', () => {
    const r = newRound(16, () => 0.5)
    expect(r.bad).toBe(8)
    expect(pick(r, 0)).toBe('safe')
    expect(pick(r, 0)).toBe('ignored')
    expect(pick(r, 8)).toBe('bad')
    expect(pick(r, 1)).toBe('ignored')
  })
  it('makes every one equally likely, the first pick included', () => {
    const hits = Array(12).fill(0)
    for (let i = 0; i < 12000; i++) hits[newRound(12, () => i / 12000).bad]++
    expect(hits).toEqual(Array(12).fill(1000))
  })
  it('goes quickly at first, and slows by more with every pick until the last', () => {
    const r = newRound(20, () => 0.99), at: number[] = []
    for (let i = 0; i < 19; i++) { pick(r, i); at.push(pace(r)) }
    expect(at[0]).toBeCloseTo(0.33)
    expect(at[9]).toBeLessThan(0.6)
    expect(at[18]).toBeCloseTo(2)
    for (let i = 2; i < at.length; i++) expect(at[i] - at[i - 1]).toBeGreaterThan(at[i - 1] - at[i - 2])
  })
})

describe('sushi names', () => {
  it('has one for every piece, Japanese then English', () => {
    expect(Object.keys(SUSHI_NAMES).sort()).toEqual([...spots.kinds].sort())
    for (const n of Object.values(SUSHI_NAMES)) expect(n).toMatch(/^[A-Z][a-z]+ \([A-Z][A-Za-z ]+\)$/)
  })
})

describe('roulette', () => {
  it('always ends on the loser, slowing down', () => {
    for (let n = 2; n <= 10; n++) for (let loser = 0; loser < n; loser++) for (const from of [0, 0.5, 0.99]) {
      const s = spin(n, loser, () => from)
      expect(s.at(-1)!.at).toBe(loser)
      expect(s.length).toBeGreaterThan(20)
      expect(s.at(-1)!.ms).toBeGreaterThan(s[0].ms)
    }
  })
  it('turns the words to the nearest edge', () => {
    expect([[0, 400], [0, -400], [-400, 0], [400, 0]].map(([x, y]) => facing(x, y, 500, 500))).toEqual([0, 180, 90, -90])
  })
})

describe('memory', () => {
  const pair = (g: ReturnType<typeof newMemory>, s: SymbolName) => g.cards.flatMap((c, i) => (c === s ? [i] : []))
  it('deals two of each', () => {
    const g = newMemory(0)
    for (const s of SYMBOLS) expect(pair(g, s)).toHaveLength(2)
  })
  it('keeps the turn on a match and passes it on a miss', () => {
    const g = newMemory(0)
    const [a, b] = pair(g, 'ginger')
    flip(g, a)
    expect(flip(g, a).kind).toBe('ignored')
    expect(flip(g, b).kind).toBe('match')
    expect(g.turn).toBe(0)
    expect(flip(g, a).kind).toBe('ignored')
    flip(g, pair(g, 'void')[0])
    expect(flip(g, pair(g, 'rag')[0]).kind).toBe('miss')
    expect(g.turn).toBe(1)
  })
  it('lets a thief pair steal, and scores the difference', () => {
    const g = newMemory(0)
    pair(g, 'ginger').forEach((i) => flip(g, i))
    g.turn = 1
    let last: ReturnType<typeof flip> | undefined
    pair(g, 'thief').forEach((i) => (last = flip(g, i)))
    expect(last).toMatchObject({ kind: 'match', stolen: 'ginger', over: false })
    expect(g.piles).toEqual([[], ['ginger', 'thief']])
    expect(outcome(g)).toEqual({ loser: 0, sips: 2 })
  })
  it('ends when every pair is taken; a tie is one sip each', () => {
    const g = newMemory(0)
    let over = false
    SYMBOLS.forEach((s, n) => {
      g.turn = n < 6 ? 0 : 1
      pair(g, s).forEach((i) => {
        const r = flip(g, i)
        if (r.kind === 'match') over = r.over
      })
    })
    expect(over).toBe(true)
    expect(g.piles[0].length + g.piles[1].length).toBe(12)
    g.piles = [g.cards.slice(0, 6), g.cards.slice(6, 12)]
    expect(outcome(g)).toEqual({ loser: null, sips: 1 })
  })
})
