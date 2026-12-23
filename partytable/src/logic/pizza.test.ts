import { describe, expect, it } from 'vitest'
import pizza from '../pizza-spots.json'
import { crawl } from './pizza'
import { newRound, pick } from './unlucky'

describe('pizza', () => {
  it('slows down by more with every slice', () => {
    const r = newRound(8, () => 0.99), at: number[] = []
    for (let i = 0; i < 7; i++) { pick(r, i); at.push(crawl(r)) }
    expect(at[0]).toBeCloseTo(0.3)
    expect(at[6]).toBeCloseTo(1)
    const steps = at.slice(1).map((v, i) => v - at[i])
    for (let i = 1; i < steps.length; i++) expect(steps[i]).toBeGreaterThan(steps[i - 1])
  })
  it('has eight named slices, clockwise from the top', () => {
    const slices = Object.values(pizza.slices), turn = slices.map(({ heart: [x, y] }) => (Math.atan2(x, -y) * 180) / Math.PI)
    expect(new Set(slices.map((s) => s.name)).size).toBe(8)
    turn.forEach((t, i) => expect(Math.abs(((t - i * 45 + 540) % 360) - 180)).toBeLessThan(15))
  })
})
