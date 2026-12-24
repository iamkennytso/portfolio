/** Noodle Jump: a noodle sweeps round the middle like a clock hand, and every cat has to be in the air as it goes by. Angles in degrees, clockwise on screen. */

export const START = 65, TOP = 285        // Degrees a second: a lap in 5.5 s at first, 1.26 s at the end.
export const RAMP = 1.5                   // Seconds to get going from standing still, so whoever is first in line has time.
export const CLIMB = 55                   // Seconds from START to TOP.
export const JUMP = 0.5, REST = 0.22
export const TIE = 0.1                    // Trips this close together lose together.
export const COUNT = 3.45                 // The countdown is time before 0.
const ACCEL = (TOP - START) / CLIMB

export interface Cat { angle: number; jumpedAt: number; readyAt: number; trippedAt: number | null }
export interface Rope { t: number; from: number; cats: Cat[]; downAt: number | null; safeUntil: number; over: boolean }

export function speed(t: number) {
  if (t <= 0) return 0
  return t < RAMP ? (START * t) / RAMP : Math.min(TOP, START + ACCEL * (t - RAMP))
}

/** How far the noodle has swung by time t. */
export function travel(t: number) {
  if (t <= 0) return 0
  if (t < RAMP) return (START * t * t) / (2 * RAMP)
  const u = t - RAMP, a = Math.min(u, CLIMB)
  return (START * RAMP) / 2 + START * a + (ACCEL * a * a) / 2 + TOP * (u - a)
}

const turn = (a: number) => ((a % 360) + 360) % 360

/** The middle of the widest empty stretch, so the noodle starts well away from everybody. */
export function startAngle(angles: number[]) {
  const a = angles.map(turn).sort((p, q) => p - q)
  let best = 0, gap = -1
  a.forEach((from, i) => {
    const g = i === a.length - 1 ? a[0] + 360 - from : a[i + 1] - from
    if (g > gap) { gap = g; best = from + g / 2 }
  })
  return turn(best)
}

export const newRope = (angles: number[]): Rope => ({
  t: -COUNT, from: startAngle(angles), downAt: null, safeUntil: 0, over: false,
  cats: angles.map((angle) => ({ angle, jumpedAt: -99, readyAt: -99, trippedAt: null })),
})

export const noodle = (r: Rope) => turn(r.from + travel(Math.min(r.t, r.downAt ?? r.t)))
export const airborne = (c: Cat, t: number) => t >= c.jumpedAt && t < c.jumpedAt + JUMP
/** How high the cat is, 0 to 1. */
export function height(c: Cat, t: number) {
  if (!airborne(c, t)) return 0
  const p = (t - c.jumpedAt) / JUMP
  return 4 * p * (1 - p)
}

/** A tap. One that comes while the cat is still getting its breath starts the rest again, so drumming on it gets nowhere. */
export function jump(r: Rope, i: number) {
  const c = r.cats[i]
  if (!c || r.over || c.trippedAt !== null || airborne(c, r.t)) return false
  if (r.t < c.readyAt) { c.readyAt = r.t + REST; return false }
  c.jumpedAt = r.t
  c.readyAt = r.t + JUMP + REST
  return true
}

/** Moves time on. Gives back who the noodle went by, and whether it caught them. */
export function step(r: Rope, dt: number) {
  const passed: { i: number; tripped: boolean }[] = []
  if (r.over) return passed
  const t0 = r.t, t1 = t0 + dt
  const hits = r.cats.flatMap((c, i) => {
    if (c.trippedAt !== null) return []
    const rel = turn(c.angle - r.from), lap = (t: number) => Math.floor((travel(t) - rel) / 360)
    if (t1 <= 0 || lap(t1) <= lap(t0) || lap(t1) < 0) return []
    const at = rel + 360 * lap(t1)
    let lo = Math.max(0, t0), hi = t1
    for (let k = 0; k < 24; k++) { const mid = (lo + hi) / 2; if (travel(mid) < at) lo = mid; else hi = mid }
    return [{ i, c, when: hi }]
  }).sort((a, b) => a.when - b.when)
  for (const { i, c, when } of hits) {
    if (r.downAt !== null && when > r.downAt + TIE) continue
    const tripped = when >= r.safeUntil && !airborne(c, when)
    if (tripped) { c.trippedAt = when; r.downAt ??= when }
    passed.push({ i, tripped })
  }
  r.t = t1
  r.over = r.downAt !== null && t1 >= r.downAt + TIE
  return passed
}

export const tripped = (r: Rope) => r.cats.flatMap((c, i) => (c.trippedAt === null ? [] : [i]))
