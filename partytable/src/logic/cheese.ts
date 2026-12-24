/** Cheese Cutter's rules. A cheese is its outline, in game units with y down, as seen from above. */
export type Pt = [number, number]

export const AREA = 196000, MAX_W = 660, MAX_H = 590
/** A drag shorter than this is a slip, and so is a cut that only shaves off a crumb. */
export const MIN_DRAG = 80, MIN_SHARE = 3
/** How near to 50 counts as perfect. */
export const PERFECT = 0.5
const N = 240, TAU = Math.PI * 2

export function area(p: Pt[]) {
  let a = 0
  for (let i = 0; i < p.length; i++) { const [x0, y0] = p[i], [x1, y1] = p[(i + 1) % p.length]; a += x0 * y1 - x1 * y0 }
  return Math.abs(a) / 2
}

export function centroid(p: Pt[]): Pt {
  let a = 0, x = 0, y = 0
  for (let i = 0; i < p.length; i++) {
    const [x0, y0] = p[i], [x1, y1] = p[(i + 1) % p.length], c = x0 * y1 - x1 * y0
    a += c; x += (x0 + x1) * c; y += (y0 + y1) * c
  }
  return a ? [x / (3 * a), y / (3 * a)] : p[0] ?? [0, 0]
}

/** Which side of the infinite line through a and b: the sign, and how far. */
export const side = (q: Pt, a: Pt, b: Pt) => ((b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0])) / Math.hypot(b[0] - a[0], b[1] - a[1])

/**
 * Everything of the shape on one side of the line. Where that is several separate bits they come out strung
 * together along the line, which adds no area, so the area is right for any shape.
 */
export function clip(p: Pt[], a: Pt, b: Pt, sign: 1 | -1): Pt[] {
  const out: Pt[] = []
  for (let i = 0; i < p.length; i++) {
    const q = p[i], r = p[(i + 1) % p.length], s = side(q, a, b) * sign, t = side(r, a, b) * sign
    if (s >= 0) out.push(q)
    if (s * t < 0) { const k = s / (s - t); out.push([q[0] + (r[0] - q[0]) * k, q[1] + (r[1] - q[1]) * k]) }
  }
  return out
}

export interface Cut { parts: [Pt[], Pt[]]; shares: [number, number] }

/** The cut made by a drag from a to b, or null if it does not count. The part further left comes first. */
export function cut(p: Pt[], a: Pt, b: Pt): Cut | null {
  if (Math.hypot(b[0] - a[0], b[1] - a[1]) < MIN_DRAG) return null
  let parts: [Pt[], Pt[]] = [clip(p, a, b, 1), clip(p, a, b, -1)]
  const one = area(parts[0]), two = area(parts[1]), first = (100 * one) / (one + two)
  if (!(Math.min(first, 100 - first) >= MIN_SHARE)) return null
  let shares: [number, number] = [first, 100 - first]
  const [ax, ay] = centroid(parts[0]), [bx, by] = centroid(parts[1])
  if (ax > bx + 1 || (Math.abs(ax - bx) <= 1 && ay > by)) { parts = [parts[1], parts[0]]; shares = [shares[1], shares[0]] }
  return { parts, shares }
}

/** The stretches of the line that are inside the shape: where the knife actually goes. */
export function chords(p: Pt[], a: Pt, b: Pt): [Pt, Pt][] {
  const hits: Pt[] = []
  for (let i = 0; i < p.length; i++) {
    const q = p[i], r = p[(i + 1) % p.length], s = side(q, a, b), t = side(r, a, b)
    if ((s >= 0) !== (t >= 0)) { const k = s / (s - t); hits.push([q[0] + (r[0] - q[0]) * k, q[1] + (r[1] - q[1]) * k]) }
  }
  const along = (q: Pt) => (q[0] - a[0]) * (b[0] - a[0]) + (q[1] - a[1]) * (b[1] - a[1])
  hits.sort((q, r) => along(q) - along(r))
  return Array.from({ length: hits.length >> 1 }, (_, i) => [hits[i * 2], hits[i * 2 + 1]])
}

const tenth = (n: number) => Math.round(n * 10) / 10
/** How far from half and half, to one decimal place, which is what is shown and what is compared. */
export const off = (shares: [number, number]) => tenth(Math.abs(tenth(shares[0]) - 50))
/** Everyone furthest from half. */
export const losers = (offs: number[]) => { const worst = Math.max(...offs); return offs.flatMap((o, i) => (o === worst ? [i] : [])) }

/** The order the results are told in: one at a time from best to worst, then whoever loses, all together. */
export function telling(offs: number[]) {
  const last = losers(offs)
  const rest = offs.map((_, i) => i).filter((i) => !last.includes(i)).sort((a, b) => offs[a] - offs[b] || a - b)
  return [...rest.map((i) => [i]), last]
}

/**
 * How nearly the outline, given as distances from its middle, matches a mirror image of itself or itself turned
 * half round: 0 is exactly. Half round matters most, as then any line through the middle is a perfect cut.
 */
export function symmetry(r: number[]) {
  const n = r.length, mean = r.reduce((s, v) => s + v, 0) / n
  const miss = (to: (i: number) => number) => Math.sqrt(r.reduce((s, v, i) => s + (v - r[to(i)]) ** 2, 0) / n) / mean
  let best = miss((i) => (i + n / 2) % n)
  for (let m = 0; m < n; m++) best = Math.min(best, miss((i) => (m - i + n) % n))
  return best
}

/** How far the ray at angle t from the middle goes before it leaves a convex polygon round the middle. */
function reach(p: Pt[], t: number) {
  const dx = Math.cos(t), dy = Math.sin(t)
  let best = Infinity
  for (let i = 0; i < p.length; i++) {
    const [x0, y0] = p[i], [x1, y1] = p[(i + 1) % p.length], ex = x1 - x0, ey = y1 - y0, den = dx * ey - dy * ex
    if (Math.abs(den) < 1e-9) continue
    const d = (x0 * ey - y0 * ex) / den, k = (x0 * dy - y0 * dx) / den
    if (d > 0 && k >= -1e-9 && k <= 1 + 1e-9) best = Math.min(best, d)
  }
  return best
}

export type Kind = 'blob' | 'wedge' | 'chunk'

/** Distances from the middle all the way round, for a cheese about 1 across: that keeps it all one piece. */
function radii(kind: Kind, rng: () => number): number[] {
  const between = (lo: number, hi: number) => lo + rng() * (hi - lo)
  const angle = (i: number) => (i / N) * TAU
  let r: number[]
  if (kind === 'blob') {
    const waves = [[2, 0.08, 0.17], [3, 0.07, 0.13], [4, 0.02, 0.06], [5, 0, 0.035]].map(([k, lo, hi]) => [k, between(lo, hi), between(0, TAU)])
    r = Array.from({ length: N }, (_, i) => waves.reduce((s, [k, a, ph]) => s + a * Math.cos(k * angle(i) + ph), 1))
  } else {
    let shape: Pt[]
    if (kind === 'wedge') {
      // A slice off a wheel: the point, one straight side, a round back, and the other side a bit shorter.
      const open = between(1.55, 1.95), short = between(0.74, 0.9)
      shape = [[0, 0], ...Array.from({ length: 13 }, (_, i): Pt => {
        const k = i / 12, t = open * (k - 0.5), far = 1.6 * (1 - (1 - short) * k)
        return [Math.cos(t) * far, Math.sin(t) * far]
      })]
    } else {
      const w = between(1.15, 1.35), h = between(0.75, 0.95), j = () => between(0.74, 1.12)
      shape = [[-w * j(), -h * j()], [w * j(), -h * j()], [w * j(), h * j()], [-w * j(), h * j()]]
    }
    const [cx, cy] = centroid(shape), spin = between(0, TAU)
    shape = shape.map(([x, y]) => [x - cx, y - cy])
    r = Array.from({ length: N }, (_, i) => reach(shape, angle(i) - spin))
    // Rounded off, like a toy.
    for (let pass = 0; pass < 12; pass++) r = r.map((v, i) => (r[(i + N - 1) % N] + 2 * v + r[(i + 1) % N]) / 4)
  }
  // Somebody has had a nibble: round bites centred just outside the edge.
  const bites = kind === 'blob' ? (rng() < 0.5 ? 1 : 0) : kind === 'wedge' ? 1 + (rng() < 0.5 ? 1 : 0) : 2
  let at = between(0, TAU)
  for (let n = 0; n < bites; n++, at += between(1.8, 2.8)) {
    const i = Math.round((at / TAU) * N) % N, size = between(0.25, 0.38), far = r[i] + size * 0.3
    const bx = Math.cos(angle(i)) * far, by = Math.sin(angle(i)) * far
    r = r.map((v, k) => {
      const along = Math.cos(angle(k)) * bx + Math.sin(angle(k)) * by, gap = along * along - far * far + size * size
      const hit = along - Math.sqrt(Math.max(0, gap))
      return gap > 0 && hit > 0 ? Math.min(v, hit) : v
    })
  }
  return r
}

/** Scaled to the same area as every other cheese, with the box round it centred on 0,0. */
function fit(r: number[]): Pt[] {
  const raw = r.map((v, i): Pt => [Math.cos((i / r.length) * TAU) * v, Math.sin((i / r.length) * TAU) * v])
  const k = Math.sqrt(AREA / area(raw)), xs = raw.map((q) => q[0]), ys = raw.map((q) => q[1])
  const mx = (Math.min(...xs) + Math.max(...xs)) / 2, my = (Math.min(...ys) + Math.max(...ys)) / 2
  return raw.map(([x, y]) => [(x - mx) * k, (y - my) * k])
}

export const size = (p: Pt[]) => {
  const xs = p.map((q) => q[0]), ys = p.map((q) => q[1])
  return { w: Math.max(...xs) - Math.min(...xs), h: Math.max(...ys) - Math.min(...ys) }
}

/** A fresh cheese: lopsided, fits the board, and no thinner anywhere than it can be cut. */
export function makeCheese(rng: () => number, kind?: Kind): Pt[] {
  for (let tries = 0; ; tries++) {
    const k = kind ?? (['blob', 'wedge', 'chunk'] as const)[Math.floor(rng() * 3)]
    const r = radii(k, rng), shape = fit(r), { w, h } = size(shape)
    const mean = r.reduce((s, v) => s + v, 0) / r.length
    if (tries > 200 || (w <= MAX_W && h <= MAX_H && Math.min(...r) > mean * 0.3 && symmetry(r) > 0.07)) return shape
  }
}
