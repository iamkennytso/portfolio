/** Gopher Garden's rules. Times are in seconds, angles in radians clockwise from the right, as on the screen. */

const TAU = Math.PI * 2

/** Half the width of the torch beam. */
export const HALF = (30 * Math.PI) / 180
/** How long, all added up, somebody has to stand to win. */
export const GOAL = 15
/** How long the light may be on somebody standing before it counts, so a press just in time is in time. */
export const GRACE = 0.12
/** Climbing out and getting hold of a carrot takes this long, before the time counts. */
export const POP = 0.7

/** He cruises somewhere between these, and everything gets up to LATE times quicker by RAMP seconds. */
export const SLOW = 1.35, FAST = 2.7, LATE = 1.25, RAMP = 80
/** How hard he changes speed: gently when only speeding up or slowing, harder to turn round, so he is not on one spot for long. */
export const EASE = 1.4, BRAKE = 2.6
/** He only turns round at a good speed, having looked the new way first, and stands still a moment in between. */
export const TURN_FROM = 1.55, TELL = 0.55, STOP = 0.22
/** No place is left in the dark longer than this. Choices that could break it are not made. */
const UNLIT = 7.7
const SAMPLES = 72, STEP = 1 / 120

export interface Gopher {
  angle: number
  /** Radians a second: positive is clockwise. */
  speed: number
  /** The speed he is heading for. */
  goal: number
  t: number
  /** cruise: going round. tell: looking the other way, still going. brake: slowing to a stop. stop: still. away: picking up the other way. */
  phase: 'cruise' | 'tell' | 'brake' | 'stop' | 'away'
  timer: number
  /** Which way he is going, or is about to go: 1 or -1. Changes as he stops. */
  way: number
  /** When each place round the circle last had the light on it. */
  seen: number[]
}

export const wrap = (a: number) => a - TAU * Math.floor((a + Math.PI) / TAU)
export const covers = (beam: number, at: number) => Math.abs(wrap(at - beam)) <= HALF
export const quickness = (t: number) => 1 + (LATE - 1) * Math.min(1, t / RAMP)

export function newGopher(angle: number, rng: () => number): Gopher {
  const way = rng() < 0.5 ? -1 : 1
  return { angle, speed: 0, goal: way * 1.5, t: 0, phase: 'cruise', timer: 2 + rng(), way, seen: Array(SAMPLES).fill(0) }
}

/** Would every place still be lit in time if he set off `way` at `v`, after `delay` seconds of turning about? */
function inTime(g: Gopher, way: number, v: number, delay: number) {
  return g.seen.every((seen, i) => {
    const at = (i / SAMPLES) * TAU
    if (covers(g.angle, at)) return true
    const ahead = ((((at - g.angle) * way) % TAU) + TAU) % TAU
    return g.t - seen + delay + (ahead - HALF) / v <= UNLIT
  })
}

/** What he does next, once he has cruised a while. */
function choose(g: Gopher, rng: () => number) {
  const q = quickness(g.t), v = Math.abs(g.speed)
  if (rng() < 0.55 && v >= TURN_FROM) {
    const next = (TURN_FROM + rng() * (FAST - TURN_FROM)) * q
    // Looking the other way first, then down to nothing and up again, plus what is lost on the way.
    const delay = TELL + STOP + v / BRAKE + next / BRAKE
    if (inTime(g, -g.way, next, delay)) {
      g.phase = 'tell'
      g.timer = TELL
      g.goal = -g.way * next
      return
    }
  }
  const next = (SLOW + rng() * (FAST - SLOW)) * q
  // Slowing down is what takes him longer to get round, so the slower of the two speeds is the one to check.
  if (inTime(g, g.way, Math.min(next, v), 0)) g.goal = g.way * next
  g.timer = 0.9 + rng() * 1.8
}

const toward = (v: number, goal: number, by: number) => (v < goal ? Math.min(goal, v + by) : Math.max(goal, v - by))

function tick(g: Gopher, dt: number, rng: () => number) {
  g.t += dt
  g.timer -= dt
  if (g.phase === 'cruise') {
    g.speed = toward(g.speed, g.goal, (Math.abs(g.speed) < SLOW ? BRAKE : EASE) * dt)
    if (g.timer <= 0) choose(g, rng)
  } else if (g.phase === 'tell') {
    if (g.timer <= 0) g.phase = 'brake'
  } else if (g.phase === 'brake') {
    g.speed = toward(g.speed, 0, BRAKE * dt)
    if (g.speed === 0) {
      g.phase = 'stop'
      g.timer = STOP
      g.way = -g.way
    }
  } else if (g.phase === 'stop') {
    if (g.timer <= 0) g.phase = 'away'
  } else {
    g.speed = toward(g.speed, g.goal, BRAKE * dt)
    if (g.speed === g.goal) {
      g.phase = 'cruise'
      g.timer = 1.2 + rng() * 1.6
    }
  }
  g.angle = wrap(g.angle + g.speed * dt)
  for (let i = 0; i < SAMPLES; i++) if (covers(g.angle, (i / SAMPLES) * TAU)) g.seen[i] = g.t
}

export function turn(g: Gopher, dt: number, rng: () => number = Math.random) {
  for (let left = dt; left > 1e-9; left -= STEP) tick(g, Math.min(STEP, left), rng)
}

export interface Cat {
  time: number
  /** Seen standing: the time is gone, and nothing counts until they have hidden. */
  caught: boolean
  /** How long the light has been on them this time. */
  exposed: number
  /** How long they have been out of the barrel this time. */
  up: number
}

export const newCat = (): Cat => ({ time: 0, caught: false, exposed: 0, up: 0 })

/** One moment for one player. `held` is their finger on their barrel. Returns 'caught' the moment they are. */
export function stand(c: Cat, held: boolean, lit: boolean, dt: number): 'caught' | null {
  if (held) {
    c.caught = false
    c.exposed = 0
    c.up = 0
  } else if (!c.caught) {
    c.up += dt
    if (lit) {
      c.exposed += dt
      if (c.exposed > GRACE) {
        c.caught = true
        c.time = 0
        c.exposed = 0
        return 'caught'
      }
    } else {
      c.exposed = 0
      if (c.up > POP) c.time = Math.min(GOAL, c.time + Math.min(dt, c.up - POP))
    }
  }
  return null
}

/** Who has stood long enough, or -1. */
export const winner = (cats: Cat[]) => cats.findIndex((c) => !c.caught && c.time >= GOAL - 1e-9)
