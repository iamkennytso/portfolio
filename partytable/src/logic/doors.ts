// Pick a Door. As many doors as players still in, one of them with the feast behind it. Open that one and you are safe.

export const DUDS = ['sock', 'raccoon', 'broccoli', 'dishes', 'toast', 'fishbone'] as const

export interface Game {
  players: number
  safe: boolean[]
  /** Whose go it is, as a seat. */
  turn: number
  /** This round's doors: true once opened. */
  opened: boolean[]
  /** Which of them has the feast. */
  prize: number
  loser: number | null
}
export type Opening = 'ignored' | 'wrong' | 'safe' | 'last'

export const stillIn = (g: Game) => g.safe.filter((s) => !s).length

/** The next seat round the table that is not already safe. */
export function after(g: Game, seat: number) {
  for (let k = 1; k <= g.players; k++) {
    const next = (seat + k) % g.players
    if (!g.safe[next]) return next
  }
  return seat
}

/** All closed again, one for everybody left, and a new secret. */
export function newRound(g: Game, rng: () => number = Math.random) {
  const n = stillIn(g)
  g.opened = Array<boolean>(n).fill(false)
  g.prize = Math.floor(rng() * n)
}

/** Starts with `starter`, who was next when the last game ended, or with anybody. */
export function newGame(players: number, rng: () => number = Math.random, starter = Math.floor(rng() * players)): Game {
  const g: Game = { players, safe: Array<boolean>(players).fill(false), turn: starter, opened: [], prize: 0, loser: null }
  newRound(g, rng)
  return g
}

/**
 * Whoever's go it is opens a door. 'wrong' passes the turn on. 'safe' takes them out and passes it on, ready for
 * newRound. 'last' is the same, but it leaves one player, who has lost.
 */
export function open(g: Game, door: number): Opening {
  // Once somebody is safe, the rest of that round's doors are dead until the next round.
  const over = g.loser !== null || g.opened.length !== stillIn(g)
  if (over || door < 0 || door >= g.opened.length || g.opened[door]) return 'ignored'
  g.opened[door] = true
  const by = g.turn
  if (door !== g.prize) {
    g.turn = after(g, by)
    return 'wrong'
  }
  g.safe[by] = true
  g.turn = after(g, by)
  if (stillIn(g) > 1) return 'safe'
  g.loser = g.turn
  return 'last'
}

/** How long a door keeps everybody waiting, by how many are still closed: the fewer, the longer. */
export const suspense = (closed: number) => Math.round(1600 - ((Math.min(8, Math.max(1, closed)) - 1) * 1000) / 7)

/** Fisher and Yates. */
export function shuffled<T>(list: readonly T[], rng: () => number = Math.random): T[] {
  const a = [...list]
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(rng() * (i + 1))
    ;[a[i], a[j]] = [a[j], a[i]]
  }
  return a
}
