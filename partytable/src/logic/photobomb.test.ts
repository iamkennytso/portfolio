import { describe, expect, it } from 'vitest'
import { CAM, CAT_HALF, FRAME, FRAME_W, LANE, LONGEST, NEVER, OUT, PERFECT, SHORTEST, catAt, clear, judge, lay, losers, missed, newWalk, words, type At } from './photobomb'

const seeded = (n: number) => () => ((n = (n * 16807) % 2147483647) - 1) / 2147483646
/** The narrowest, the square and the widest screens. */
const EDGES = [515, 630, 880]
const walks = EDGES.flatMap((edge) => Array.from({ length: 400 }, (_, i) => newWalk(edge, seeded(i * 977 + 31))))
const times = (long: number) => Array.from({ length: Math.ceil(long * 240) + 1 }, (_, i) => Math.min(long, i / 240))

describe('the walk', () => {
  it('comes from either side and leaves again, in a few seconds', () => {
    for (const w of walks) {
      expect(w.long).toBeGreaterThanOrEqual(SHORTEST - 1e-9)
      expect(w.long).toBeLessThanOrEqual(LONGEST + 1e-9)
      expect(catAt(w, 0).x).toBeCloseTo(-w.dir * w.edge)
      // Straight on across, unless it has turned back.
      expect(catAt(w, w.long).x).toBeCloseTo((w.plot.includes('back') ? -1 : 1) * w.dir * w.edge)
      expect(catAt(w, w.long).done).toBe(true)
    }
    expect(new Set(walks.map((w) => w.dir)).size).toBe(2)
  })
  it('has all its tricks', () => {
    for (const trick of ['fake', 'lick', 'cruise', 'creep', 'dash', 'back']) expect(walks.some((w) => w.plot.includes(trick))).toBe(true)
  })
  it('never jumps, never tears along, and faces the way it goes', () => {
    let fastest = 0, wrong = 0, undone = 0
    for (const w of walks) {
      let last = catAt(w, 0)
      for (const t of times(w.long)) {
        const cat = catAt(w, t), step = cat.x - last.x
        fastest = Math.max(fastest, Math.abs(step) * 240)
        if (Math.abs(step) > 0.2 && Math.sign(step) !== cat.face) wrong++
        if (cat.gone < last.gone - 1e-6) undone++
        last = cat
      }
    }
    expect(fastest).toBeLessThan(600)
    // A frame or two either side of a change of direction.
    expect(wrong).toBeLessThan(5)
    expect(undone).toBe(0)
  })
  it('passes the dead middle on the move, so being perfect takes timing', () => {
    for (const w of walks) {
      let passes = 0, last = catAt(w, 0).x, still = 0, near = 0
      for (const t of times(w.long)) {
        const cat = catAt(w, t)
        if (last < 0 !== cat.x < 0) passes++
        if (Math.abs(cat.x) < 100 && cat.pose !== 'walk') still++
        if (Math.abs(cat.x) <= PERFECT) near++
        last = cat.x
      }
      expect(passes).toBeGreaterThanOrEqual(1)
      expect(still).toBe(0)
      // Each pass is inside the perfect window for under three tenths of a second, but long enough to be hit.
      expect(near / 240 / passes).toBeLessThan(0.3)
      expect(near / 240 / passes).toBeGreaterThan(0.05)
    }
  })
})

describe('the shots', () => {
  it('scores by how much of the way out the cat was', () => {
    expect(judge(PERFECT).pct).toBe(0)
    expect(judge(-PERFECT - 1).pct).toBeGreaterThan(0)
    expect(judge(OUT / 2).pct).toBe(50)
    expect(judge(-OUT / 2).pct).toBe(50)
    expect(judge(OUT - 0.1).pct).toBe(99)
    expect(missed(judge(FRAME_W / 2 + CAT_HALF))).toBe(true)
    expect(missed(NEVER)).toBe(true)
    expect([words(judge(0)), words(judge(100)), words(NEVER)]).toEqual(['PURRFECT!', '35% off', 'MISSED!'])
  })
  it('a miss is the worst, and ties for worst all lose', () => {
    const at = (...x: number[]) => x.map(judge)
    expect(losers(at(0, 280, -400))).toEqual([2])
    expect(losers([...at(500, 20), NEVER])).toEqual([0, 2])
    expect(losers(at(-62, 10, 62))).toEqual([0, 2])
    expect(losers(at(0, 5))).toEqual([0, 1])
  })
})

/** Places as gather() would hand them out: on the screen, out of the middle, not on each other. */
function crowd(n: number, halfW: number, halfH: number, rng: () => number): At[] {
  const out: At[] = []
  for (let tries = 0; out.length < n && tries < 4000; tries++) {
    const at = { x: (rng() * 2 - 1) * (halfW - 110), y: (rng() * 2 - 1) * (halfH - 110) }
    if (Math.hypot(at.x, at.y) >= 260 && out.every((q) => Math.hypot(q.x - at.x, q.y - at.y) >= 190)) out.push(at)
  }
  return out
}
/** Square, tall phone and wide: half width, half height, and how big the middle is. */
const SCREENS = [[500, 500, 1], [500, 1119, 1.3], [750, 500, 1]] as const

describe('where things go', () => {
  it('keeps every camera off the lane, the frame, the buttons and the others', () => {
    for (const [hw, hh, k] of SCREENS) for (let i = 0; i < 400; i++) {
      const cams = clear(crowd(2 + (i % 7), hw, hh, seeded(i * 131 + 7)), hw, hh, k)
      cams.forEach((c, j) => {
        expect(Math.abs(c.x)).toBeLessThanOrEqual(hw - CAM)
        expect(Math.abs(c.y)).toBeLessThanOrEqual(hh - CAM)
        const band = Math.abs(c.x) < FRAME.half * k + CAM - 1 ? FRAME : LANE
        expect(c.y <= band.top * k - CAM + 1 || c.y >= band.bottom * k + CAM - 1).toBe(true)
        for (const side of [-1, 1]) expect(Math.hypot(c.x - side * (hw - 52), c.y - (hh - 50))).toBeGreaterThan(100)
        for (const q of cams.slice(j + 1)) expect(Math.hypot(c.x - q.x, c.y - q.y)).toBeGreaterThan(130)
      })
    }
  })
  it('leaves alone a camera that is not in the way', () => {
    const spots = [{ x: -200, y: -380 }, { x: 200, y: 380 }]
    expect(clear(spots, 500, 500, 1)).toEqual(spots)
  })
  it('lays the photos out big, without any covering another', () => {
    for (const [hw, hh, k] of SCREENS) for (let i = 0; i < 200; i++) {
      const n = 2 + (i % 7)
      const cams = clear(crowd(n, hw, hh, seeded(i * 53 + 3)), hw, hh, k)
      const { scale, at } = lay(cams, hw, hh, 290)
      expect(at.length).toBe(cams.length)
      // Big enough to read, even with a full table.
      expect(scale).toBeGreaterThan(0.95)
      const half = (290 * scale) / 2
      at.forEach((a, j) => {
        expect(Math.abs(a.x) + half).toBeLessThanOrEqual(hw)
        expect(Math.abs(a.y) + half).toBeLessThanOrEqual(hh)
        // Clear of the corner buttons.
        expect(Math.abs(a.x) + half > hw - 100 && a.y + half > hh - 96).toBe(false)
        for (const q of at.slice(j + 1)) expect(Math.max(Math.abs(a.x - q.x), Math.abs(a.y - q.y))).toBeGreaterThanOrEqual(2 * half)
      })
    }
  })
  it('puts each photo on its own side of the table', () => {
    const { at } = lay([{ x: 0, y: -400 }, { x: 0, y: 400 }], 500, 500, 290)
    expect(at[0].y).toBeLessThan(at[1].y)
  })
})
