// Sinking Boba: everyone pours into the one floating cup, and whoever sinks it loses.

/** Tea is counted so that about 100 sinks the cup. Where exactly is secret, and within SPREAD of that. */
export const CAP = 100, SPREAD = 0.08
/** Every turn pours at least MIN, however short the touch. RATE is tea per second. */
export const MIN = 5.5, RATE = 9

export interface Cup {
  level: number
  limit: number
  /** Poured this turn. */
  turn: number
  pouring: boolean
  held: boolean
  sunk: boolean
}

export const newCup = (rng = Math.random): Cup =>
  ({ level: 0, limit: CAP * (1 + (rng() * 2 - 1) * SPREAD), turn: 0, pouring: false, held: false, sunk: false })

/** A finger goes down. False if the cup is busy or gone. */
export function press(c: Cup) {
  if (c.sunk || c.pouring) return false
  c.turn = 0
  c.pouring = c.held = true
  return true
}

/** The finger lifts. The pour may carry on until the minimum is in. */
export function release(c: Cup) { c.held = false }

/** Lets ms of pouring go by. 'done' is the end of a turn, 'sank' the end of the game. */
export function step(c: Cup, ms: number): 'idle' | 'pouring' | 'done' | 'sank' {
  if (!c.pouring) return 'idle'
  let add = (RATE * ms) / 1000
  if (!c.held) add = Math.min(add, Math.max(0, MIN - c.turn))
  c.turn += add
  c.level += add
  if (c.level >= c.limit) {
    c.sunk = true
    c.pouring = c.held = false
    return 'sank'
  }
  if (!c.held && c.turn >= MIN - 1e-9) {
    c.pouring = false
    return 'done'
  }
  return 'pouring'
}
