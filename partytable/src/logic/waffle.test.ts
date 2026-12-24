import { describe, expect, it } from 'vitest'
import { COLS, ROWS, drop, newWaffle, type Who } from './waffle'

/** Plays these columns in turn and gives back the last drop. */
function play(columns: number[], starter: Who = 0) {
  const g = newWaffle(starter)
  return { g, last: columns.map((c) => drop(g, c)).at(-1)! }
}
const cells = (d: ReturnType<typeof drop>) => (d.kind === 'dropped' && d.line ? d.line.map((p) => `${p.col},${p.row}`).sort() : null)

describe('waffle four', () => {
  it('drops to the lowest free pocket and passes the turn', () => {
    const g = newWaffle(1)
    expect(drop(g, 3)).toEqual({ kind: 'dropped', by: 1, at: { col: 3, row: 0 }, line: null, over: false })
    expect(drop(g, 3)).toEqual({ kind: 'dropped', by: 0, at: { col: 3, row: 1 }, line: null, over: false })
    expect(g.turn).toBe(1)
  })
  it('wins across, up and both ways slanting', () => {
    expect(cells(play([0, 0, 1, 1, 2, 2, 3]).last)).toEqual(['0,0', '1,0', '2,0', '3,0'])
    expect(cells(play([5, 6, 5, 6, 5, 6, 5]).last)).toEqual(['5,0', '5,1', '5,2', '5,3'])
    expect(cells(play([0, 1, 1, 2, 2, 3, 2, 3, 3, 6, 3]).last)).toEqual(['0,0', '1,1', '2,2', '3,3'])
    expect(cells(play([6, 5, 5, 4, 4, 3, 4, 3, 3, 0, 3]).last)).toEqual(['3,3', '4,2', '5,1', '6,0'])
  })
  it('counts one dropped into the middle, and a longer row', () => {
    expect(cells(play([0, 0, 1, 1, 2, 2, 4, 4, 5, 5, 3]).last)).toEqual(['0,0', '1,0', '2,0', '3,0', '4,0', '5,0'])
  })
  it('does not run round the edge, or win with three', () => {
    expect(cells(play([4, 4, 5, 5, 6, 6, 0]).last)).toBeNull()
    expect(cells(play([0, 0, 1, 1, 2]).last)).toBeNull()
  })
  it('refuses a full column without losing the turn, and columns that are not there', () => {
    const { g, last } = play([2, 2, 2, 2, 2, 2, 2])
    expect(last.kind).toBe('full')
    expect(g.turn).toBe(0)
    for (const c of [-1, COLS, 1.5]) expect(drop(g, c).kind).toBe('ignored')
  })
  it('always ends, with a winner or a full waffle, and then takes nothing more', () => {
    let draws = 0, wins = [0, 0]
    for (let n = 0; n < 3000; n++) {
      const g = newWaffle((n % 2) as Who)
      let d = drop(g, Math.floor(Math.random() * COLS)), count = 1
      while (!g.over) { d = drop(g, Math.floor(Math.random() * COLS)); if (d.kind === 'dropped') count++ }
      if (d.kind === 'dropped' && d.line) { expect(d.line.length).toBeGreaterThanOrEqual(4); wins[d.by]++ } else { expect(count).toBe(COLS * ROWS); draws++ }
      expect(drop(g, 0).kind).toBe('ignored')
    }
    expect(wins[0]).toBeGreaterThan(1000); expect(wins[1]).toBeGreaterThan(1000); expect(draws).toBeLessThan(100)
  })
})
