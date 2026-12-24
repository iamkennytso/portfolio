// Honey Squeeze: hexagons laid in turn on a honeycomb. Whoever leaves the other side a piece with no room round it wins.
import type { Who } from './memory'

export type { Who }
/** How many cells along each edge of the comb. */
export const SIDE = 4

/** A cell: across, and down the slant. */
export interface Cell { q: number; r: number }
export interface HiveGame { side: number; cells: Cell[]; owner: (Who | null)[]; near: number[][]; turn: Who; over: boolean }
export type Lay =
  | { kind: 'ignored' }
  | { kind: 'taken' }
  | { kind: 'laid'; by: Who; caught: number[] | null; loser: Who | null }

const AROUND = [[1, 0], [0, 1], [-1, 1], [-1, 0], [0, -1], [1, -1]]

export function newHive(starter: Who, side = SIDE): HiveGame {
  const n = side - 1, cells: Cell[] = []
  for (let r = -n; r <= n; r++) for (let q = Math.max(-n, -n - r); q <= Math.min(n, n - r); q++) cells.push({ q, r })
  const at = (q: number, r: number) => cells.findIndex((c) => c.q === q && c.r === r)
  const near = cells.map((c) => AROUND.map(([q, r]) => at(c.q + q, c.r + r)).filter((i) => i >= 0))
  return { side, cells, owner: cells.map(() => null), near, turn: starter, over: false }
}

/** Everything of one colour that touches, starting from this cell, and the empty cells round it. */
export function patch(g: HiveGame, start: number): { cells: number[]; room: number[] } {
  const who = g.owner[start], cells = [start], room = new Set<number>()
  for (let k = 0; k < cells.length; k++) {
    for (const i of g.near[cells[k]]) {
      if (g.owner[i] === null) room.add(i)
      else if (g.owner[i] === who && !cells.includes(i)) cells.push(i)
    }
  }
  return { cells, room: [...room] }
}

/** The other side's are looked at first, so filling the last gap round them wins even from a tight spot. Shutting yourself in loses. */
export function lay(g: HiveGame, cell: number): Lay {
  if (g.over || !Number.isInteger(cell) || cell < 0 || cell >= g.cells.length) return { kind: 'ignored' }
  if (g.owner[cell] !== null) return { kind: 'taken' }
  const by = g.turn, other = (1 - by) as Who
  g.owner[cell] = by
  for (const i of g.near[cell]) {
    if (g.owner[i] !== other) continue
    const p = patch(g, i)
    if (!p.room.length) { g.over = true; return { kind: 'laid', by, caught: p.cells, loser: other } }
  }
  const mine = patch(g, cell)
  if (!mine.room.length) { g.over = true; return { kind: 'laid', by, caught: mine.cells, loser: by } }
  g.turn = other
  return { kind: 'laid', by, caught: null, loser: null }
}
