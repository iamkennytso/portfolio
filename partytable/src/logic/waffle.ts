// Waffle Four: berries dropped down the columns of a waffle, and four in a row wins.
import type { Who } from './memory'

export type { Who }
export const COLS = 7
export const ROWS = 6
export const FOUR = 4

export interface WaffleGame {
  /** Each column's berries, from the bottom up. */
  columns: Who[][]
  turn: Who
  over: boolean
}
/** row 0 is the bottom one. */
export interface Pocket { col: number; row: number }

export type Drop =
  | { kind: 'ignored' }
  | { kind: 'full' }
  | { kind: 'dropped'; by: Who; at: Pocket; line: Pocket[] | null; over: boolean }

export const newWaffle = (starter: Who): WaffleGame => ({ columns: Array.from({ length: COLS }, () => []), turn: starter, over: false })

/** Every berry in a row of four or more that runs through this one, from one end to the other, or null. */
function through(g: WaffleGame, { col, row }: Pocket): Pocket[] | null {
  const who = g.columns[col][row]
  const all: Pocket[] = []
  for (const [dc, dr] of [[1, 0], [0, 1], [1, 1], [1, -1]]) {
    const line: Pocket[] = []
    let c = col, r = row
    while (g.columns[c - dc]?.[r - dr] === who) { c -= dc; r -= dr }
    for (; g.columns[c]?.[r] === who; c += dc, r += dr) line.push({ col: c, row: r })
    if (line.length >= FOUR) all.push(...line.filter((p) => !all.some((q) => q.col === p.col && q.row === p.row)))
  }
  return all.length ? all : null
}

export function drop(g: WaffleGame, col: number): Drop {
  if (g.over || !Number.isInteger(col) || col < 0 || col >= COLS) return { kind: 'ignored' }
  if (g.columns[col].length >= ROWS) return { kind: 'full' }
  const by = g.turn, at = { col, row: g.columns[col].length }
  g.columns[col].push(by)
  const line = through(g, at)
  g.over = line !== null || g.columns.every((c) => c.length === ROWS)
  if (!g.over) g.turn = (1 - by) as Who
  return { kind: 'dropped', by, at, line, over: g.over }
}
