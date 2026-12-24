import type { Who } from './memory'

export type { Who }
export const LINES = [[0, 1, 2], [3, 4, 5], [6, 7, 8], [0, 3, 6], [1, 4, 7], [2, 5, 8], [0, 4, 8], [2, 4, 6]]
/** A side never has more than this many pieces down. */
export const HELD = 3
/** After this many pieces with no line, it is a draw. */
export const LIMIT = 40

export interface TacGame {
  /** The squares each side holds, oldest first. */
  pieces: [number[], number[]]
  turn: Who
  placed: number
  over: boolean
}

export type PlaceResult =
  | { kind: 'ignored' }
  | { kind: 'taken' }
  | { kind: 'placed'; by: Who; erased: number | null; line: number[] | null; over: boolean }

export const newTac = (starter: Who): TacGame => ({ pieces: [[], []], turn: starter, placed: 0, over: false })

/** The piece that goes when the side to move next places one. */
export const doomed = (g: TacGame): number | null => (!g.over && g.pieces[g.turn].length === HELD ? g.pieces[g.turn][0] : null)

/** The oldest piece is still on its square while choosing, then it goes, the new one lands, and only then is a line looked for. */
export function place(g: TacGame, cell: number): PlaceResult {
  if (g.over || !Number.isInteger(cell) || cell < 0 || cell > 8) return { kind: 'ignored' }
  if (g.pieces.some((p) => p.includes(cell))) return { kind: 'taken' }
  const by = g.turn
  const mine = g.pieces[by]
  const erased = mine.length === HELD ? mine.shift()! : null
  mine.push(cell)
  g.placed++
  const line = LINES.find((l) => l.every((c) => mine.includes(c))) ?? null
  g.over = line !== null || g.placed >= LIMIT
  if (!g.over) g.turn = (1 - by) as Who
  return { kind: 'placed', by, erased, line, over: g.over }
}
