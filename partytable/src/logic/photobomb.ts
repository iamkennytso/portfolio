import { t } from '../lang'

// Photobomb: the cat strolls through the picture by itself, and everybody gets one press of the shutter to catch it dead
// in the middle. Distances are game units from the middle of the frame, times are seconds.

/** The viewfinder, and half the cat from nose to tail: further apart than both halves and it is not in the picture. */
export const FRAME_W = 340, FRAME_H = 330, CAT_HALF = 115
export const OUT = FRAME_W / 2 + CAT_HALF
/** This close to the middle counts as dead on. */
export const PERFECT = 12
/** How long a walk may take, end to end. */
export const SHORTEST = 4.4, LONGEST = 9

export type Pose = 'walk' | 'stand' | 'lick'
/** A stretch of the walk at steady acceleration. `u` is how far along, in the direction it first walks; `d` how far it had gone by then. */
interface Leg { t: number; long: number; u: number; v: number; end: number; d: number; pose: Pose; face: number; then: number }
export interface Walk { dir: 1 | -1; legs: Leg[]; long: number; edge: number; plot: string }
export interface Cat { x: number; face: number; pose: Pose; gone: number; done: boolean }

export type Rng = () => number

/** A new walk from `edge` units out on one side to `edge` out on the other (or back again), with whatever it gets up to. */
export function newWalk(edge: number, rng: Rng = Math.random): Walk {
  const between = (a: number, b: number) => a + rng() * (b - a)
  const dir = rng() < 0.5 ? 1 : -1
  const legs: Leg[] = [], plot: string[] = []
  let t = 0, u = -edge, v = 420, d = 0, face = 1
  const add = (long: number, to: number, end: number, pose: Pose) => {
    const step = to - u
    if (step) face = Math.sign(step)
    legs.push({ t, long, u, v, end, d, pose, face, then: face })
    t += long; d += Math.abs(step); u = to; v = end
  }
  /** On to `to`, arriving at speed `end` (negative going back). Standing to standing goes by way of a trot. */
  const go = (to: number, end: number) => {
    if (!v && !end) go((u + to) / 2, 180 * Math.sign(to - u))
    add((2 * Math.abs(to - u)) / Math.abs(v + end), to, end, 'walk')
  }
  const hold = (long: number, pose: Pose = 'stand') => add(long, u, 0, pose)

  // A brisk trot in from wherever the edge is, which a wide screen puts further out.
  go(-360, 300)
  const main = rng(), first = rng()
  // Before the middle: perhaps thinks better of it, or stops for a wash. Not when it is coming back again anyway.
  if (main < 0.8 && first < 0.3) {
    plot.push('fake')
    go(-between(210, 250), 0); hold(between(0.2, 0.35))
    go(-between(320, 345), 0); hold(between(0.1, 0.2))
  } else if (main < 0.8 && first < 0.65) {
    plot.push('lick')
    go(-between(150, 250), 0); hold(between(0.6, 0.9), 'lick')
  }
  // The middle itself, which it never stands in.
  if (main < 0.3) {
    plot.push('cruise')
    go(-between(0, 60), between(170, 260)); go(between(170, 250), between(150, 300))
  } else if (main < 0.55) {
    plot.push('creep')
    const slow = between(120, 140)
    go(-150, slow); go(150, slow)
  } else if (main < 0.8) {
    plot.push('dash')
    go(-between(190, 220), 0); hold(between(0.3, 0.6))
    go(-20, between(290, 330)); go(between(220, 260), 200)
  } else {
    plot.push('back')
  }
  if (main < 0.8) { go(360, 320); go(edge, 420) }
  else {
    // Thinks of something on the other side, and goes back the way it came.
    go(0, between(200, 250)); go(between(160, 200), 0); hold(between(0.35, 0.55))
    go(0, -between(190, 250)); go(-360, -320); go(-edge, -420)
  }

  // Stopped to turn round, it looks where it is going next half way through.
  legs.forEach((l, i) => { if (l.pose !== 'walk') l.then = legs[i + 1].face })
  // Brisker or lazier all through, so that a pass always takes about as long as it should.
  const k = Math.min(LONGEST, Math.max(SHORTEST, t)) / t
  for (const l of legs) { l.t *= k; l.long *= k; l.v /= k; l.end /= k }
  return { dir, legs, long: t * k, edge, plot: plot.join(' ') }
}

/** The cat `t` seconds into its walk: the same answer whatever the frame rate, so a touch can be judged when it was made. */
export function catAt(w: Walk, t: number): Cat {
  const now = Math.min(w.long, Math.max(0, t))
  const l = w.legs.find((q) => now < q.t + q.long) ?? w.legs[w.legs.length - 1]
  const s = Math.min(l.long, now - l.t), a = l.long ? (l.end - l.v) / l.long : 0
  const gone = l.v * s + (a * s * s) / 2
  const face = l.pose !== 'walk' && s > l.long / 2 ? l.then : l.face
  return { x: w.dir * (l.u + gone), face: w.dir * face, pose: l.pose, gone: l.d + Math.abs(gone), done: t >= w.long }
}

/** `off` is how far the cat was from the middle, to the right if positive. `pct` 0 is dead on, 100 is not in it at all. */
export interface Shot { off: number; pct: number }
export function judge(off: number): Shot {
  const far = Math.abs(off)
  return { off, pct: far <= PERFECT ? 0 : far >= OUT ? 100 : Math.min(99, Math.max(1, Math.round((far / OUT) * 100))) }
}
/** Nobody pressed in time. */
export const NEVER: Shot = { off: Infinity, pct: 100 }
export const missed = (s: Shot) => s.pct === 100
export const words = (s: Shot) => (s.pct === 0 ? t('PURRFECT!') : missed(s) ? t('MISSED!') : t('{n}% off', { n: s.pct }))

/** Whoever was furthest out, by the number everyone was shown. All misses are equally bad, and ties all lose. */
export function losers(shots: Shot[]): number[] {
  const worst = Math.max(...shots.map((s) => s.pct))
  return shots.flatMap((s, i) => (s.pct === worst ? [i] : []))
}

// ---------- where things go

export interface At { x: number; y: number }
/** The picture and the cat's lane, at size 1: the frame's box, and the band the cat walks in, right across the table. */
export const FRAME = { top: -200, bottom: 130, half: FRAME_W / 2 }, LANE = { top: -75, bottom: 110 }
/** Half a camera, with a little air, and how near two may come. */
export const CAM = 72, APART = 150

/**
 * Where each camera goes so that none hides the lane or the frame (both `k` times bigger on a tall screen), sits on
 * another, or on the buttons in the bottom corners. Cameras with nothing to hide do not move.
 */
export function clear(spots: At[], halfW: number, halfH: number, k: number): At[] {
  const p = spots.map((s) => ({ ...s }))
  const keepIn = (c: At) => {
    c.x = Math.min(halfW - CAM, Math.max(-halfW + CAM, c.x))
    c.y = Math.min(halfH - CAM, Math.max(-halfH + CAM, c.y))
    // Out of the frame and the lane, up or down, whichever side of the cat's path it is already on.
    const band = Math.abs(c.x) < FRAME.half * k + CAM ? FRAME : LANE
    const top = band.top * k - CAM, bottom = band.bottom * k + CAM
    if (c.y > top && c.y < bottom) c.y = c.y < ((LANE.top + LANE.bottom) / 2) * k ? top : bottom
    for (const side of [-1, 1]) {
      const bx = side * (halfW - 52), by = halfH - 50, gap = 45 + CAM
      if (Math.hypot(c.x - bx, c.y - by) < gap) c.x = bx - side * gap
    }
  }
  p.forEach(keepIn)
  for (let n = 0; n < 60; n++) {
    let moved = false
    for (let i = 0; i < p.length; i++) for (let j = i + 1; j < p.length; j++) {
      const a = p[i], b = p[j], dx = b.x - a.x, dy = b.y - a.y
      if (Math.hypot(dx, dy) >= APART) continue
      // Sideways, since up and down is where the lane is.
      const push = (Math.sqrt(APART * APART - dy * dy) - Math.abs(dx)) / 2 + 1, way = dx > 0 || (dx === 0 && a.x < 0) ? 1 : -1
      a.x -= way * push; b.x += way * push
      moved = true
    }
    if (!moved) break
    p.forEach(keepIn)
  }
  return p
}

/**
 * Where the photos come to rest: a tidy grid over the whole screen, so none covers another whichever way it is turned,
 * with each as near its own camera as that allows. `size` is a photo's longer side; `scale` is how big they can be.
 */
export function lay(cameras: At[], halfW: number, halfH: number, size: number, most = 1.6): { scale: number; at: At[] } {
  const n = cameras.length, wide = 2 * halfW - 16
  const far = (c: At, s: At) => (c.x - s.x) ** 2 + (c.y - s.y) ** 2
  /** One grid between the top and `floor`, with everybody seated in it. */
  const grid = (floor: number, cols: number) => {
    const rows = Math.ceil(n / cols), high = floor + halfH - 8, mid = (floor - halfH + 8) / 2
    const scale = Math.min(most, (Math.min(wide / cols, high / rows) - 10) / size)
    // Spread out, but never far further apart than they need to be.
    const dx = Math.min(wide / cols, size * scale * 1.3), dy = Math.min(high / rows, size * scale * 1.3)
    const slots = Array.from({ length: cols * rows }, (_, i) => ({ x: ((i % cols) - (cols - 1) / 2) * dx, y: mid + (Math.floor(i / cols) - (rows - 1) / 2) * dy }))
    // Everybody takes a slot, and then any two swap (or one moves to an empty one) while that brings them nearer.
    const seat = slots.map((_, i) => i)
    const cost = (who: number, slot: number) => (who < n ? far(cameras[who], slots[slot]) : 0)
    for (let better = true; better;) {
      better = false
      for (let i = 0; i < n; i++) for (let j = 0; j < seat.length; j++) {
        if (cost(i, seat[j]) + cost(j, seat[i]) < cost(i, seat[i]) + cost(j, seat[j]) - 1) { ;[seat[i], seat[j]] = [seat[j], seat[i]]; better = true }
      }
    }
    const at = cameras.map((_, i) => ({ ...slots[seat[i]] }))
    return { scale, at, slots, total: at.reduce((sum, a, i) => sum + far(cameras[i], a), 0) }
  }
  /** The biggest photos first, and of those the arrangement that puts them nearest their owners. */
  const best = (floor: number) => Array.from({ length: n }, (_, i) => grid(floor, i + 1))
    .reduce((a, b) => (b.scale > a.scale + 0.01 || (b.scale > a.scale - 0.01 && b.total < a.total) ? b : a))
  let found = best(halfH - 8)
  // If that would put a photo under one of the corner buttons, stay above them.
  const half = (size * found.scale) / 2
  if (found.slots.some((s) => Math.abs(s.x) + half > halfW - 100 && s.y + half > halfH - 96)) found = best(halfH - 96)
  return { scale: found.scale, at: found.at }
}
