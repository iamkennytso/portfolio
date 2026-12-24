import { describe, expect, it } from 'vitest'
import { after, newGame, newRound, open, shuffled, stillIn, suspense, type Game } from './doors'

const seeded = (seed: number) => () => {
  seed = (seed + 0x6d2b79f5) | 0
  let t = Math.imul(seed ^ (seed >>> 15), 1 | seed)
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296
}

/** A whole game, opening closed doors at random and checking the rules as it goes. */
function play(players: number, rng: () => number) {
  const g = newGame(players, rng)
  const rounds: number[] = []
  while (g.loser === null) {
    expect(g.opened.length).toBe(stillIn(g))
    expect(g.opened.every((o) => !o)).toBe(true)
    expect(g.prize).toBeGreaterThanOrEqual(0)
    expect(g.prize).toBeLessThan(g.opened.length)
    rounds.push(g.opened.length)
    let prizes = 0
    for (;;) {
      expect(g.safe[g.turn]).toBe(false)
      const closed = g.opened.flatMap((o, i) => (o ? [] : [i]))
      const door = closed[Math.floor(rng() * closed.length)], by = g.turn, want = after(g, by)
      const r = open(g, door)
      if (r === 'wrong') {
        expect(g.turn).toBe(want)
        expect(open(g, door)).toBe('ignored')
        expect(g.turn).toBe(want)
        continue
      }
      prizes++
      expect(g.safe[by]).toBe(true)
      expect(g.turn).not.toBe(by)
      // Nothing else in this round can be opened.
      for (let i = 0; i < g.opened.length; i++) expect(open(g, i)).toBe('ignored')
      if (r === 'safe') newRound(g, rng)
      break
    }
    expect(prizes).toBe(1)
  }
  return { g, rounds }
}

describe('pick a door', () => {
  it('ends with one loser and everybody else safe, a door fewer each round', () => {
    const rng = seeded(1)
    for (let n = 2; n <= 8; n++) {
      for (let k = 0; k < 100; k++) {
        const { g, rounds } = play(n, rng)
        expect(g.safe.filter((s) => !s).length).toBe(1)
        expect(g.safe[g.loser!]).toBe(false)
        expect(rounds).toEqual(Array.from({ length: n - 1 }, (_, i) => n - i))
      }
    }
  })

  it('ignores doors that are not there', () => {
    const g = newGame(4, seeded(2))
    expect(open(g, -1)).toBe('ignored')
    expect(open(g, 4)).toBe('ignored')
    expect(g.opened.some(Boolean)).toBe(false)
  })

  it('skips the safe when passing the turn', () => {
    const g: Game = { players: 5, safe: [false, true, true, false, true], turn: 0, opened: [false, false], prize: 0, loser: null }
    expect(after(g, 0)).toBe(3)
    expect(after(g, 3)).toBe(0)
  })

  it('lets anybody start', () => {
    const rng = seeded(3), seen = new Set<number>()
    for (let k = 0; k < 200; k++) seen.add(newGame(8, rng).turn)
    expect(seen.size).toBe(8)
  })

  it('starts with whoever is next, when told', () => {
    for (let seat = 0; seat < 5; seat++) expect(newGame(5, seeded(6), seat).turn).toBe(seat)
  })

  it('loses each seat about equally often', () => {
    const rng = seeded(4), games = 8000
    for (const n of [2, 3, 5, 8]) {
      const lost = Array<number>(n).fill(0)
      for (let k = 0; k < games; k++) {
        const g = newGame(n, rng)
        while (g.loser === null) {
          // Always the first closed door: where people tap must not matter.
          if (open(g, g.opened.indexOf(false)) === 'safe') newRound(g, rng)
        }
        lost[g.loser]++
      }
      for (const l of lost) expect(Math.abs(l / games - 1 / n)).toBeLessThan(0.02)
    }
  })

  it('waits longer the fewer doors are closed', () => {
    expect(suspense(8)).toBe(600)
    expect(suspense(1)).toBe(1600)
    for (let c = 2; c <= 8; c++) expect(suspense(c)).toBeLessThan(suspense(c - 1))
  })

  it('shuffles without losing anything', () => {
    expect(shuffled([1, 2, 3, 4, 5], seeded(5)).sort()).toEqual([1, 2, 3, 4, 5])
  })
})
