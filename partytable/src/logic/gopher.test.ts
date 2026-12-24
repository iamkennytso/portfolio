import { describe, expect, it } from 'vitest'
import { BRAKE, FAST, GOAL, GRACE, HALF, LATE, POP, covers, newCat, newGopher, stand, turn, winner, wrap } from './gopher'

const seeded = (n: number) => () => {
  n = (n + 0x6d2b79f5) | 0
  let t = Math.imul(n ^ (n >>> 15), 1 | n)
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296
}
const DT = 0.016, PLACES = 90

/** Sixty rounds of two minutes each, watched every 16 ms. */
function watch() {
  const got = { jump: 0, dark: 0, hover: 0, flips: 0, hurried: 0, fastest: 0, rounds: 60 }
  for (let seed = 1; seed <= got.rounds; seed++) {
    const rng = seeded(seed), g = newGopher(rng() * 6, rng)
    const seen = Array(PLACES).fill(0), since = Array<number | null>(PLACES).fill(null)
    let last = 0, dir = 0, stopped = false
    for (let t = DT; t < 120; t += DT) {
      turn(g, DT, rng)
      got.jump = Math.max(got.jump, Math.abs(g.speed - last))
      got.fastest = Math.max(got.fastest, Math.abs(g.speed))
      if (Math.abs(g.speed) < 0.05) stopped = true
      else {
        const d = Math.sign(g.speed)
        if (dir && d !== dir) {
          got.flips++
          if (!stopped) got.hurried++
        }
        dir = d
        stopped = false
      }
      last = g.speed
      for (let i = 0; i < PLACES; i++) {
        if (covers(g.angle, (i / PLACES) * Math.PI * 2)) {
          since[i] ??= t
          seen[i] = t
          got.hover = Math.max(got.hover, t - since[i]!)
        } else {
          since[i] = null
          got.dark = Math.max(got.dark, t - seen[i])
        }
      }
    }
  }
  return got
}

describe('the gopher', () => {
  const got = watch()
  it('never changes speed suddenly', () => expect(got.jump).toBeLessThan(BRAKE * DT * 1.05))
  it('only turns round by way of a stop', () => {
    expect(got.flips / got.rounds).toBeGreaterThan(8)      // and he does it: at least four times a minute
    expect(got.hurried).toBe(0)
  })
  it('leaves nowhere in the dark for more than 8 seconds', () => expect(got.dark).toBeLessThan(8))
  it('is on no one place for much more than 2 seconds', () => expect(got.hover).toBeLessThan(2.4))
  it('keeps to his speeds', () => expect(got.fastest).toBeLessThanOrEqual(FAST * LATE))
})

describe('the beam', () => {
  it('covers what is within half its width, all the way round', () => {
    expect(covers(0, HALF - 0.01)).toBe(true)
    expect(covers(0, HALF + 0.01)).toBe(false)
    expect(covers(Math.PI - 0.1, -Math.PI + 0.1)).toBe(true)
    expect(wrap(7)).toBeCloseTo(7 - Math.PI * 2)
  })
})

describe('standing', () => {
  const run = (c = newCat(), held: boolean, lit: boolean, s: number) => {
    let caught = false
    for (let t = 0; t < s - 1e-9; t += 0.01) caught = stand(c, held, lit, 0.01) === 'caught' || caught
    return { c, caught }
  }
  it('adds up in pieces', () => {
    const { c } = run(undefined, false, false, POP + 4)
    run(c, true, false, 10)
    run(c, false, false, POP + 3)
    expect(c.time).toBeCloseTo(7)
  })
  it('is never caught hiding', () => {
    const c = newCat()
    run(c, false, false, POP + 5)
    expect(run(c, true, true, 60).caught).toBe(false)
    expect(c.time).toBeCloseTo(5)
  })
  it('forgives a press just in time', () => {
    const c = run(undefined, false, false, POP + 5).c
    expect(run(c, false, true, GRACE - 0.02).caught).toBe(false)
    run(c, true, true, 1)
    expect(c.time).toBeCloseTo(5)
  })
  it('does not count the climb out, but can be seen during it', () => {
    expect(run(undefined, false, false, POP - 0.05).c.time).toBe(0)
    expect(run(undefined, false, true, GRACE + 0.05).caught).toBe(true)
  })
  it('goes back to nothing when caught, and waits for them to hide', () => {
    const c = run(undefined, false, false, 5).c
    expect(run(c, false, true, GRACE + 0.05).caught).toBe(true)
    expect(c.time).toBe(0)
    expect(run(c, false, false, 5).c.time).toBe(0)
    run(c, true, false, 0.1)
    expect(run(c, false, false, POP + 1).c.time).toBeCloseTo(1)
  })
  it('is won by the first to the full time', () => {
    const cats = [newCat(), newCat()]
    run(cats[0], false, false, POP + GOAL - 1)
    run(cats[1], false, false, POP + GOAL - 0.5)
    expect(winner(cats)).toBe(-1)
    run(cats[0], false, false, 0.6)
    run(cats[1], false, false, 0.6)
    expect(winner(cats)).toBe(1)
  })
})
