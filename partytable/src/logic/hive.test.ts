import { describe, expect, it } from 'vitest'
import { SIDE, lay, newHive, patch, type HiveGame, type Who } from './hive'

const at = (g: HiveGame, q: number, r: number) => g.cells.findIndex((c) => c.q === q && c.r === r)
/** Lays these without passing the turn along, then says whose go it is. */
function set(g: HiveGame, who: Who, spots: number[][]) { for (const [q, r] of spots) g.owner[at(g, q, r)] = who }

describe('honey squeeze', () => {
  it('has the right number of cells, with neighbours that agree', () => {
    const g = newHive(0)
    expect(g.cells.length).toBe(3 * SIDE * (SIDE - 1) + 1)
    expect(g.near[at(g, 0, 0)].length).toBe(6)
    expect(g.near[at(g, SIDE - 1, 0)].length).toBe(3)
    g.near.forEach((list, i) => list.forEach((j) => expect(g.near[j]).toContain(i)))
  })
  it('passes the turn, and refuses a cell that is taken without losing it', () => {
    const g = newHive(1)
    expect(lay(g, 5)).toEqual({ kind: 'laid', by: 1, caught: null, loser: null })
    expect(g.turn).toBe(0)
    expect(lay(g, 5).kind).toBe('taken')
    expect(g.turn).toBe(0)
    for (const c of [-1, g.cells.length, 0.5]) expect(lay(g, c).kind).toBe('ignored')
  })
  it('wins by filling the last gap round one in the middle', () => {
    const g = newHive(0)
    set(g, 1, [[0, 0]]); set(g, 0, [[1, 0], [0, 1], [-1, 1], [-1, 0], [0, -1]])
    expect(lay(g, at(g, 1, -1))).toEqual({ kind: 'laid', by: 0, caught: [at(g, 0, 0)], loser: 1 })
    expect(g.over).toBe(true)
    expect(lay(g, at(g, 3, 0)).kind).toBe('ignored')
  })
  it('counts the edge as a wall', () => {
    const g = newHive(0), corner = at(g, 3, 0)
    g.owner[corner] = 1
    g.near[corner].slice(1).forEach((i) => { g.owner[i] = 0 })
    expect(lay(g, g.near[corner][0])).toMatchObject({ caught: [corner], loser: 1 })
  })
  it('takes a whole group together, and a friend with room keeps it safe', () => {
    const g = newHive(0)
    set(g, 1, [[0, 0], [1, 0]]); set(g, 0, [[0, 1], [-1, 1], [-1, 0], [0, -1], [1, -1]])
    expect(patch(g, at(g, 0, 0)).room.length).toBe(3)
    set(g, 0, [[1, 1], [2, 0]])
    const r = lay(g, at(g, 2, -1))
    expect(r).toMatchObject({ loser: 1 })
    expect(r.kind === 'laid' && r.caught?.length).toBe(2)
  })
  it('loses for shutting yourself in, but not when that catches the other side', () => {
    const g = newHive(0)
    set(g, 1, [[1, 0], [0, 1], [-1, 1], [-1, 0], [0, -1], [1, -1]])
    expect(lay(g, at(g, 0, 0))).toMatchObject({ caught: [at(g, 0, 0)], loser: 0 })
    const h = newHive(0), corner = at(h, 3, 0), gap = h.near[corner][0]
    h.owner[corner] = 1
    h.near[corner].slice(1).forEach((i) => { h.owner[i] = 0 })
    h.near[gap].forEach((i) => { if (h.owner[i] === null) h.owner[i] = 1 })
    expect(lay(h, gap)).toMatchObject({ loser: 1 })
  })
  it('always ends with a loser, never a draw', () => {
    for (let n = 0; n < 1500; n++) {
      const g = newHive((n % 2) as Who)
      let r = lay(g, 0), count = 0
      while (!g.over && count++ < 500) {
        const free = g.owner.flatMap((o, i) => (o === null ? [i] : []))
        r = lay(g, free[Math.floor(Math.random() * free.length)])
      }
      expect(r.kind === 'laid' && r.loser !== null && r.caught!.length > 0).toBe(true)
    }
  })
})
