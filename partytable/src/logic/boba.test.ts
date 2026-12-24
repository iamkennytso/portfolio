import { describe, expect, it } from 'vitest'
import { CAP, MIN, RATE, SPREAD, newCup, press, release, step, type Cup } from './boba'

/** One turn: held for ms, then let go, at 60 frames a second. */
function turn(c: Cup, ms: number) {
  expect(press(c)).toBe(true)
  let r = step(c, 0)
  for (let t = 0; t < ms && r === 'pouring'; t += 16) r = step(c, 16)
  release(c)
  while (r === 'pouring') r = step(c, 16)
  return r
}

describe('sinking boba', () => {
  it('always pours at least the minimum', () => {
    const c = newCup(() => 0.5)
    expect(turn(c, 0)).toBe('done')
    expect(c.level).toBeCloseTo(MIN)
  })

  it('pours for as long as it is held, past the minimum', () => {
    const c = newCup(() => 0.5)
    turn(c, 2000)
    expect(c.level).toBeCloseTo(RATE * 2, 0)
  })

  it('keeps its limit within the spread', () => {
    expect(newCup(() => 0).limit).toBeCloseTo(CAP * (1 - SPREAD))
    expect(newCup(() => 1).limit).toBeCloseTo(CAP * (1 + SPREAD))
  })

  it('always sinks in the end, on minimum pours alone', () => {
    const c = newCup(() => 1)
    let pours = 1
    while (turn(c, 0) === 'done') pours++
    expect(c.sunk).toBe(true)
    expect(pours).toBeLessThanOrEqual(20)
  })

  it('never sinks before the lowest limit', () => {
    const c = newCup(() => 0)
    while (c.level + MIN < CAP * (1 - SPREAD)) expect(turn(c, 0)).toBe('done')
    expect(c.sunk).toBe(false)
  })

  it('sinks part way through a pour, at once, and takes nothing after', () => {
    const c = newCup(() => 0.5)
    expect(press(c)).toBe(true)
    let r = step(c, 100)
    while (r === 'pouring') r = step(c, 100)
    expect(r).toBe('sank')
    const level = c.level
    expect(level).toBeLessThan(CAP + RATE / 10)
    expect(press(c)).toBe(false)
    expect(step(c, 1000)).toBe('idle')
    expect(c.level).toBe(level)
  })

  it('ignores a second press while pouring', () => {
    const c = newCup(() => 0.5)
    press(c)
    step(c, 100)
    expect(press(c)).toBe(false)
  })
})
