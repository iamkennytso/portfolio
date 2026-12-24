import { describe, expect, it } from 'vitest'
import { COUNT, JUMP, REST, START, TIE, TOP, type Rope, jump, newRope, noodle, speed, startAngle, step, travel, tripped } from './rope'
import { lost } from '../lang'

const FRAME = 1 / 60
/** Runs a game, with `play` tapping whenever it likes, until somebody trips or time runs out. */
function run(r: Rope, seconds: number, play?: (r: Rope) => void) {
  const passes: number[] = []
  while (!r.over && r.t < seconds) {
    play?.(r)
    for (const p of step(r, FRAME)) if (!p.tripped) passes.push(p.i)
  }
  return passes
}
/** Jumps when the noodle is a quarter of a second off. */
const perfect = (r: Rope) => r.cats.forEach((c, i) => {
  const rel = (((c.angle - r.from) % 360) + 360) % 360
  if (Math.floor((travel(r.t + JUMP / 2) - rel) / 360) > Math.floor((travel(r.t) - rel) / 360) && r.t + JUMP / 2 > 0) jump(r, i)
})

describe('noodle jump', () => {
  it('only ever gets faster, up to the top speed', () => {
    for (let t = 0; t < 120; t += 0.1) expect(speed(t + 0.1)).toBeGreaterThanOrEqual(speed(t))
    expect(speed(200)).toBe(TOP)
    expect(speed(1.5)).toBeCloseTo(START)
  })
  it('never jerks or goes backwards', () => {
    for (let t = 0; t < 90; t += 0.05) expect(travel(t + 0.05) - travel(t)).toBeCloseTo(((speed(t) + speed(t + 0.05)) / 2) * 0.05, 1)
  })
  it('starts in the widest gap', () => {
    expect([0, 180]).toContain(startAngle([90, 270]))
    expect(startAngle([0, 20, 40])).toBe(200)
  })
  it('stands still during the countdown', () => {
    const r = newRope([90, 270])
    const at = noodle(r)
    run(r, -0.1)
    expect(noodle(r)).toBeCloseTo(at)
    expect(r.t).toBeGreaterThan(-COUNT)
  })
  it('gives the first cat in line at least a second, even at a crowded table', () => {
    const r = newRope([0, 45, 90, 135, 180, 225, 270, 315])
    run(r, 30)
    expect(r.downAt).toBeGreaterThan(1)
  })
  it('trips somebody who never jumps on the first pass', () => {
    const r = newRope([90, 270])
    expect(run(r, 30)).toEqual([])
    expect(tripped(r)).toHaveLength(1)
    expect(travel(r.downAt!)).toBeLessThan(180)
  })
  it('lets perfect jumpers live long past the top speed', () => {
    const r = newRope([0, 40, 110, 200, 290])
    const passes = run(r, 180, perfect)
    expect(tripped(r)).toEqual([])
    expect(passes.length).toBeGreaterThan(400)
  })
  it('does not let drumming on a cat keep it alive', () => {
    for (const every of [0.08, 0.12, 0.16, 0.2]) for (const angle of [30, 130, 250]) {
      let next = -COUNT
      const r = newRope([angle, angle + 180])
      run(r, 60, (r) => {
        if (r.t >= next) { jump(r, 0); jump(r, 1); next += every }
      })
      expect(r.downAt).toBeLessThan(8)
    }
  })
  it('catches careless tapping before long too', () => {
    let lived = 0, seed = 1
    const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647
    for (let game = 0; game < 100; game++) {
      let next = -rnd()
      const r = newRope([rnd() * 360])
      run(r, 30, (r) => {
        if (r.t >= next) { jump(r, 0); next += 0.25 + rnd() * 0.25 }
      })
      if (r.downAt === null) lived++
    }
    expect(lived).toBeLessThan(3)
  })
  it('will not jump again in the air or before resting', () => {
    const r = newRope([90, 270])
    r.t = 0
    expect(jump(r, 0)).toBe(true)
    r.t = JUMP - 0.01
    expect(jump(r, 0)).toBe(false)
    r.t = JUMP + REST + 0.01
    expect(jump(r, 0)).toBe(true)
  })
  it('loses both when two trip in the same tenth of a second, and only the first otherwise', () => {
    const close = newRope([100, 101])
    run(close, 30)
    expect(tripped(close)).toEqual([0, 1])
    expect(close.t).toBeGreaterThanOrEqual(close.downAt! + TIE)
    const apart = newRope([100, 130])
    run(apart, 30)
    expect(tripped(apart)).toHaveLength(1)
  })
  it('forgives a pass just after the screen is folded', () => {
    const r = newRope([90, 270])
    r.safeUntil = 4
    run(r, 3.9)
    expect(tripped(r)).toEqual([])
  })
  it('names the losers', () => {
    expect(lost(['Red'])).toBe('Red loses!')
    expect(lost(['Red', 'Blue'])).toBe('Red & Blue lose!')
    expect(lost(['Red', 'Blue', 'Green'])).toBe('Red, Blue & Green lose!')
  })
})
