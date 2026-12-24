import * as Phaser from 'phaser'
import { stats } from '../analytics'
import { paint } from '../art'
import { PERFECT, chords, cut, losers, makeCheese, off, side, size, telling, type Cut, type Pt } from '../logic/cheese'
import { buzz, sfx } from '../sound'
import { Stage } from '../stage'
import { PLAYERS, css, table } from '../table'
import { t } from '../lang'

const IMAGES = ['cheese-bg', 'cheese-bg-far', 'cheese-board', 'cheese-knife', 'cheese-mouse-mad', 'cheese-mouse-chomp', 'cheese-mouse-burp']
export const CHEESE_ART = IMAGES.map((k) => `art/${k}.webp`)

/** Pixels per game unit in a cheese's texture, the room round it, and how tall its side is. */
const S = 1.3, PAD = 26, DEPTH = 34, RIND = 30
/** In the grand reveal: how far each half is moved from the cut, and pixels per unit of those pictures. */
const GAP = 30, C = 0.8
/** A tile of the reveal: a name, a cheese and its two shares. */
const TILE_W = 300, TILE_H = 390

interface Hole { x: number; y: number; r: number }
/** A shape as pixels, worked out once: how much of each is cheese and how far it is in from the edge. */
interface Cheese { poly: Pt[]; holes: Hole[]; x0: number; y0: number; w: number; h: number; cover: Float32Array; dist: Float32Array }
interface Line { a: Pt; b: Pt; sign: 1 | -1 }
interface Baked { key: string; x0: number; y0: number; spot: { x: number; y: number; r: number } }
interface Turn { cheese: Cheese; a: Pt; b: Pt; cut: Cut }
interface Piece { box: Phaser.GameObjects.Container; face: Phaser.GameObjects.Image; w: number; h: number; sign: 1 | -1 }
interface Tile { box: Phaser.GameObjects.Container; inner: Phaser.GameObjects.Container; shares: Phaser.GameObjects.Text }

/** Squared distance to the nearest zero, along one line of the grid (Felzenszwalb and Huttenlocher). */
function sweep(f: Float32Array, d: Float32Array, v: Int32Array, z: Float32Array, n: number) {
  let k = 0
  v[0] = 0; z[0] = -Infinity; z[1] = Infinity
  for (let q = 1; q < n; q++) {
    let s = (f[q] + q * q - f[v[k]] - v[k] * v[k]) / (2 * q - 2 * v[k])
    while (s <= z[k]) { k--; s = (f[q] + q * q - f[v[k]] - v[k] * v[k]) / (2 * q - 2 * v[k]) }
    v[++k] = q; z[k] = s; z[k + 1] = Infinity
  }
  k = 0
  for (let q = 0; q < n; q++) {
    while (z[k + 1] < q) k++
    d[q] = (q - v[k]) ** 2 + f[v[k]]
  }
}

const canvas = (w: number, h: number) => Object.assign(document.createElement('canvas'), { width: w, height: h })

function measure(poly: Pt[]): Cheese {
  const xs = poly.map((p) => p[0]), ys = poly.map((p) => p[1])
  const x0 = Math.min(...xs) - PAD, y0 = Math.min(...ys) - PAD
  const w = Math.ceil((size(poly).w + PAD * 2) * S), h = Math.ceil((size(poly).h + PAD * 2 + DEPTH) * S)
  const c = canvas(w, h).getContext('2d', { willReadFrequently: true })!
  c.beginPath()
  poly.forEach(([x, y]) => c.lineTo((x - x0) * S, (y - y0) * S))
  c.fill()
  const px = c.getImageData(0, 0, w, h).data
  const cover = new Float32Array(w * h), dist = new Float32Array(w * h)
  for (let i = 0; i < w * h; i++) { cover[i] = px[i * 4 + 3] / 255; dist[i] = cover[i] > 0.5 ? 1e9 : 0 }
  const n = Math.max(w, h), f = new Float32Array(n), d = new Float32Array(n), v = new Int32Array(n), z = new Float32Array(n + 1)
  for (let x = 0; x < w; x++) {
    for (let y = 0; y < h; y++) f[y] = dist[y * w + x]
    sweep(f, d, v, z, h)
    for (let y = 0; y < h; y++) dist[y * w + x] = d[y]
  }
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) f[x] = dist[y * w + x]
    sweep(f, d, v, z, w)
    for (let x = 0; x < w; x++) dist[y * w + x] = Math.sqrt(d[x]) / S
  }
  return { poly, holes: [], x0, y0, w, h, cover, dist }
}

/** Shallow dimples, for looks only: well inside the rind, clear of each other and of the face. */
function dimples(c: Cheese, rng: () => number) {
  const face = deepest(c)
  for (let i = 0; i < 400 && c.holes.length < 6; i++) {
    const px = Math.floor(rng() * c.w), py = Math.floor(rng() * c.h), r = 17 + rng() ** 2 * 24
    const x = c.x0 + px / S, y = c.y0 + py / S
    if (c.dist[py * c.w + px] < r + RIND + 8 || Math.hypot(x - face.x, y - face.y) < r + 85) continue
    if (c.holes.every((o) => Math.hypot(x - o.x, y - o.y) > r + o.r + 22)) c.holes.push({ x, y, r })
  }
}

/** The point furthest from every edge: where a face has most room. */
function deepest(c: Cheese, cutAt?: Line) {
  let best = { x: 0, y: 0, r: -1 }
  for (let py = 0; py < c.h; py += 4) for (let px = 0; px < c.w; px += 4) {
    const x = c.x0 + px / S, y = c.y0 + py / S
    const r = cutAt ? Math.min(c.dist[py * c.w + px], side([x, y], cutAt.a, cutAt.b) * cutAt.sign) : c.dist[py * c.w + px]
    if (r > best.r) best = { x, y, r }
  }
  return best
}

const clamp = (v: number) => (v < 0 ? 0 : v > 1 ? 1 : v)
/** A rounded edge: from nothing at the edge to `r` high, `r` in. */
const round = (d: number, r: number) => (d >= r ? r : Math.sqrt(Math.max(0, d * (2 * r - d))))

/** Lights the cheese pixel by pixel, as though it were a soft solid. With `cutAt`, only what is on that side of the knife. */
function shade(c: Cheese, cutAt?: Line): HTMLCanvasElement {
  const { w, h, x0, y0, cover, dist } = c, n = w * h
  const alpha = new Float32Array(n), height = new Float32Array(n), cutDist = new Float32Array(n).fill(1e4), hole = new Float32Array(n)
  if (cutAt) {
    const { a, b, sign } = cutAt, len = Math.hypot(b[0] - a[0], b[1] - a[1])
    const gx = (-(b[1] - a[1]) / len) * sign, gy = ((b[0] - a[0]) / len) * sign
    for (let py = 0, i = 0; py < h; py++) for (let px = 0; px < w; px++, i++) cutDist[i] = (x0 + px / S - a[0]) * gx + (y0 + py / S - a[1]) * gy
  }
  for (let i = 0; i < n; i++) {
    const al = cover[i] * clamp(cutDist[i] * S + 0.5)
    alpha[i] = al
    if (al <= 0) continue
    const d = dist[i], dl = Math.max(0, cutDist[i])
    const rind = round(d + 2, 42) * 0.8 + Math.min(d, 190) * 0.07 - 3.5 * Math.exp(-(((d - RIND - 2) / 4) ** 2))
    height[i] = Math.min(rind, 22 + round(dl + 1, 13))
  }
  for (const o of c.holes) {
    const cx = (o.x - x0) * S, cy = (o.y - y0) * S, r = o.r * S
    for (let py = Math.max(0, Math.floor(cy - r)); py <= Math.min(h - 1, cy + r); py++) for (let px = Math.max(0, Math.floor(cx - r)); px <= Math.min(w - 1, cx + r); px++) {
      const q = ((px - cx) ** 2 + (py - cy) ** 2) / (r * r), i = py * w + px
      if (q >= 1) continue
      height[i] -= o.r * 0.42 * (1 - q)
      hole[i] = Math.min(1, (1 - q) * 4)
    }
  }
  const out = canvas(w, h), ctx = out.getContext('2d')!, image = ctx.createImageData(w, h), px = image.data
  const lx = -0.5, ly = -0.62, lz = 0.6, hl = Math.hypot(lx, ly, lz + 1), hx = lx / hl, hy = ly / hl, hz = (lz + 1) / hl
  const deep = Math.round(DEPTH * S), last = new Int32Array(w).fill(-1e6)
  for (let y = 0, i = 0; y < h; y++) for (let x = 0; x < w; x++, i++) {
    const al = alpha[i]
    let r = 0, g = 0, b = 0, sa = 0
    if (al > 0.5) last[x] = y
    // The side, showing below the top face: orange rind outside, pale paste where the knife has been.
    if (al < 1 && y - last[x] <= deep) {
      const j = last[x] * w + x, k = (y - last[x]) / deep, lit = 1.12 - 0.55 * k + 0.28 * Math.exp(-(((k - 0.2) / 0.09) ** 2))
      const cutFace = cutDist[j] < dist[j]
      r = (cutFace ? 244 : 212) * lit; g = (cutFace ? 182 : 92) * lit; b = (cutFace ? 40 : 10) * lit
      sa = 1
    }
    if (al > 0) {
      const gx = ((height[x < w - 1 ? i + 1 : i] - height[x > 0 ? i - 1 : i]) * S) / 2
      const gy = ((height[y < h - 1 ? i + w : i] - height[y > 0 ? i - w : i]) * S) / 2
      const len = Math.hypot(gx, gy, 1), nx = -gx / len, ny = -gy / len, nz = 1 / len
      const d = dist[i], paste = clamp((d - RIND) / 1.6), middle = clamp(d / 170)
      // The paste, a pale line under the rind, and the rind.
      const line = clamp((RIND + 8 - d) / 3) * paste
      const mottle = 1 + 0.035 * Math.sin(x * 0.043 + Math.sin(y * 0.031) * 2) * Math.sin(y * 0.052 + Math.sin(x * 0.024) * 3)
      let cr = 255, cg = 196 + 24 * middle, cb = 36 + 46 * middle
      cg += (240 - cg) * line; cb += (160 - cb) * line
      cr = 242 + (cr - 242) * paste; cg = 122 + (cg - 122) * paste; cb = 20 + (cb - 20) * paste
      const fresh = cutAt ? clamp((11 - cutDist[i]) / 4) : 0
      cr += (255 - cr) * fresh; cg += (236 - cg) * fresh; cb += (140 - cb) * fresh
      const q = hole[i] * 0.55
      cr += (240 - cr) * q; cg += (158 - cg) * q; cb += (14 - cb) * q
      const diff = nx * lx + ny * ly + nz * lz, lum = (0.6 + 0.66 * Math.max(0, diff / 1.0)) * mottle
      const half = Math.max(0, nx * hx + ny * hy + nz * hz), shine = half ** 48 * 190 + half ** 9 * 22
      const bounce = Math.max(0, nx * 0.7 + ny * 0.7) * 70
      const tr = cr * lum + shine + bounce, tg = cg * lum + shine + bounce * 0.45, tb = cb * lum + shine * 0.85
      const under = sa * (1 - al), total = al + under
      r = (tr * al + r * under) / total; g = (tg * al + g * under) / total; b = (tb * al + b * under) / total
      sa = total
    }
    const o = i * 4
    px[o] = r; px[o + 1] = g; px[o + 2] = b; px[o + 3] = sa * 255
  }
  ctx.putImageData(image, 0, 0)
  const framed = canvas(w, h), f = framed.getContext('2d')!
  f.shadowColor = 'rgba(40,14,4,.55)'; f.shadowBlur = 20 * S; f.shadowOffsetY = 12 * S; f.shadowOffsetX = 6 * S
  f.drawImage(out, 0, 0)
  return framed
}

/** A plump dome with a sleepy face and a knob, seen from above: what hides a cut from the next player. */
function cloche(c: CanvasRenderingContext2D, hex: number) {
  const tint = (k: number) => {
    const to = k < 0 ? 0 : 255, t = Math.abs(k)
    return `rgb(${[16, 8, 0].map((s) => Math.round((hex >> s & 255) * (1 - t) + to * t)).join()})`
  }
  const disc = (x: number, y: number, r: number, fill: string | CanvasGradient) => { c.beginPath(); c.arc(x, y, r, 0, Math.PI * 2); c.fillStyle = fill; c.fill() }
  const ball = (x: number, y: number, r: number) => {
    const g = c.createRadialGradient(x - r * 0.35, y - r * 0.4, r * 0.05, x, y, r)
    g.addColorStop(0, tint(0.55)); g.addColorStop(0.45, tint(0)); g.addColorStop(1, tint(-0.42))
    return g
  }
  c.shadowColor = 'rgba(40,14,4,.5)'; c.shadowBlur = 24; c.shadowOffsetY = 16
  disc(256, 250, 236, tint(-0.3))
  c.shadowColor = 'transparent'
  disc(256, 246, 230, tint(0.35))
  disc(256, 246, 212, ball(256, 246, 212))
  c.lineCap = 'round'
  c.strokeStyle = 'rgba(255,255,255,.55)'; c.lineWidth = 22
  c.beginPath(); c.arc(256, 246, 178, Math.PI * 1.08, Math.PI * 1.38); c.stroke()
  disc(122, 298, 11, 'rgba(255,255,255,.45)')
  c.shadowColor = 'rgba(40,14,4,.4)'; c.shadowBlur = 14; c.shadowOffsetY = 12
  disc(256, 216, 50, ball(256, 216, 50))
  c.shadowColor = 'transparent'
  disc(240, 199, 11, 'rgba(255,255,255,.85)')
  const ink = '#2a0f14'
  c.strokeStyle = ink; c.lineWidth = 11
  for (const x of [184, 328]) { c.beginPath(); c.arc(x, 300, 24, 0.3, Math.PI - 0.3); c.stroke() }
  c.beginPath(); c.arc(256, 328, 30, 0.2, Math.PI - 0.2); c.stroke()
  for (const x of [142, 370]) { c.beginPath(); c.ellipse(x, 340, 24, 14, 0, 0, Math.PI * 2); c.fillStyle = 'rgba(255,70,100,.45)'; c.fill() }
}

let audio: AudioContext | null = null
/** A long, low, rude one: a buzzing tone with a wobble in it. */
function burp() {
  if (table.muted) return
  audio ??= new AudioContext()
  if (audio.state === 'suspended') void audio.resume()
  const t = audio.currentTime, osc = audio.createOscillator(), wob = audio.createOscillator(), depth = audio.createGain(), f = audio.createBiquadFilter(), g = audio.createGain()
  osc.type = 'sawtooth'; osc.frequency.setValueAtTime(130, t); osc.frequency.linearRampToValueAtTime(75, t + 0.6)
  wob.type = 'square'; wob.frequency.value = 27; depth.gain.value = 28; wob.connect(depth).connect(osc.frequency)
  f.type = 'lowpass'; f.frequency.setValueAtTime(900, t); f.frequency.linearRampToValueAtTime(350, t + 0.6)
  g.gain.setValueAtTime(0.01, t); g.gain.exponentialRampToValueAtTime(0.4, t + 0.05); g.gain.exponentialRampToValueAtTime(0.001, t + 0.65)
  osc.connect(f).connect(g).connect(audio.destination)
  osc.start(t); wob.start(t); osc.stop(t + 0.65); wob.stop(t + 0.65)
}

export class CheeseCutter extends Stage {
  players = 0
  turns: Turn[] = []
  cheese: Cheese | null = null
  state: 'wait' | 'aim' | 'busy' | 'shown' | 'over' = 'wait'
  private drag: { id: number; a: Pt; b: Pt } | null = null
  private board!: Phaser.GameObjects.Image
  private whole: Phaser.GameObjects.Container | null = null
  private guide!: Phaser.GameObjects.Graphics
  private knife!: Phaser.GameObjects.Image
  private titles: Phaser.GameObjects.Text[] = []
  private row!: Phaser.GameObjects.Container
  private next: Phaser.GameObjects.Container | null = null
  /** This game's one cheese, as everybody gets it. */
  private fresh!: Baked
  /** What is left of the last cut, until the cloche has taken it away. */
  private leftovers: Phaser.GameObjects.GameObject[] = []
  private tiles: Tile[] = []
  private heading: Phaser.GameObjects.Text | null = null
  private baked = 0

  constructor() { super('cheese') }

  preload() { for (const k of IMAGES) this.load.image(k, `art/${k}.webp`) }

  create(data: { players?: number }) {
    this.stage('cheese-bg')
    this.faces()
    this.turns = []
    this.players = 0
    this.state = 'wait'
    this.cheese = this.drag = this.whole = this.next = this.heading = null
    this.leftovers = []
    this.tiles = []
    this.board = this.add.image(0, 0, 'cheese-board').setDisplaySize(830, 830)
    this.guide = this.add.graphics()
    this.knife = this.add.image(0, 0, 'cheese-knife').setDisplaySize(330, 330).setOrigin(0.19, 0.5).setVisible(false)
    this.titles = [180, 0].map((a) => this.text(0, 0, '', 58).setStroke('#1b1020', 14).setAngle(a))
    this.row = this.add.container(0, 0)
    this.root.add([this.board, this.guide, this.knife, ...this.titles, this.row])
    this.relayout()

    this.input.on('pointerdown', (p: Phaser.Input.Pointer, over: unknown[]) => {
      if (this.state !== 'aim' || this.drag || over.length) return
      const at = this.at(p)
      this.drag = { id: p.id, a: at, b: at }
    })
    this.input.on('pointermove', (p: Phaser.Input.Pointer) => {
      if (!this.drag || p.id !== this.drag.id) return
      this.drag.b = this.at(p)
      this.aim()
    })
    const release = (p: Phaser.Input.Pointer) => {
      if (!this.drag || p.id !== this.drag.id) return
      const { a } = this.drag, b = this.at(p)
      this.drag = null
      void this.release(a, b)
    }
    this.input.on('pointerup', release)
    this.input.on('pointerupoutside', release)

    if (data.players) this.start(data.players)
    else void this.askPlayers(0xffc93d).then((n) => this.start(n))
  }

  private at(p: Phaser.Input.Pointer): Pt { return [(p.x - this.root.x) / this.root.scale, (p.y - this.root.y) / this.root.scale] }

  private start(players: number) {
    stats.played(players)
    this.players = players
    // One cheese a game, so that everybody has exactly the same job.
    this.cheese = measure(makeCheese(Math.random))
    dimples(this.cheese, Math.random)
    this.fresh = this.bake(this.cheese, undefined, 'cheese-whole')
    PLAYERS.slice(0, players).forEach((p, i) => paint(this, `cheese-cloche-${i}`, 512, 512, (c) => cloche(c, p.hex)))
    void this.serve()
  }

  /** Room above and below the square, on a tall screen. */
  private get spare() { return Math.max(0, this.halfH - 500) }

  protected arrange() {
    // A fold or turn mid-drag moves everything under the finger, so that drag is off.
    if (this.drag) { this.drag = null; this.put() }
    const [top, bottom] = this.titles
    top.setPosition(0, -428 - this.spare * 0.3)
    bottom.setPosition(0, 398 + this.spare * 0.3)
    this.row.setPosition(0, 460 + this.spare * 0.5).setScale(this.spare > 100 ? 1.2 : 1)
    this.next?.setPosition(0, this.halfH - 62)
    this.heading?.setPosition(0, -this.halfH + 52)
    this.grid()
  }

  private faces() {
    const eye = (c: CanvasRenderingContext2D, x: number, y: number, rx: number, ry: number, fill: string) => { c.beginPath(); c.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2); c.fillStyle = fill; c.fill() }
    const cheeks = (c: CanvasRenderingContext2D) => { for (const x of [28, 192]) eye(c, x, 88, 20, 12, 'rgba(255,90,90,.55)') }
    const ink = '#3a1608'
    paint(this, 'cheese-sleep', 220, 140, (c) => {
      cheeks(c)
      c.strokeStyle = ink; c.lineWidth = 9; c.lineCap = 'round'
      for (const x of [62, 158]) { c.beginPath(); c.arc(x, 52, 24, 0.25, Math.PI - 0.25); c.stroke() }
      eye(c, 110, 96, 11, 9, ink); eye(c, 110, 100, 6, 4, '#ff7a86')
    })
    paint(this, 'cheese-shock', 220, 140, (c) => {
      cheeks(c)
      for (const x of [62, 158]) { eye(c, x, 50, 30, 34, ink); eye(c, x, 50, 25, 29, '#fff'); eye(c, x, 54, 12, 14, ink); eye(c, x - 5, 48, 5, 6, '#fff') }
      eye(c, 110, 108, 20, 26, ink); eye(c, 110, 121, 12, 10, '#ff5a6e')
    })
  }

  private bake(c: Cheese, cutAt?: Line, key = `cheese-cut-${this.baked++ % 4}`): Baked {
    if (this.textures.exists(key)) this.textures.remove(key)
    this.textures.addCanvas(key, shade(c, cutAt))
    return { key, x0: c.x0, y0: c.y0, spot: deepest(c, cutAt) }
  }

  /** A baked cheese as a thing on the counter, turning and scaling about `cx, cy` of its own shape. */
  private piece(baked: Baked, face: string, cx: number, cy: number) {
    const image = this.add.image(baked.x0 - cx, baked.y0 - cy, baked.key).setOrigin(0).setScale(1 / S)
    const look = this.add.image(baked.spot.x - cx, baked.spot.y - cy, face).setScale(Phaser.Math.Clamp(baked.spot.r / 125, 0.3, 0.95) / 2)
    const box = this.add.container(cx, cy, [image, look])
    this.root.add(box)
    return { box, face: look }
  }

  private say(words: string, color: number) {
    for (const t of this.titles) {
      this.tweens.killTweensOf(t)
      t.setText(words).setColor(css(color)).setVisible(!!words).setScale(0.5)
      this.tweens.add({ targets: t, scale: 1, duration: 260, ease: 'Back.out' })
    }
  }

  /** Whose go it is and who has been. No numbers: those are for the end. */
  private turnRow() {
    this.row.removeAll(true)
    for (let i = 0; i < this.players; i++) {
      const x = (i - (this.players - 1) / 2) * 96, done = i < this.turns.length, now = i === this.turns.length
      const g = this.add.graphics()
      g.fillStyle(0x000000, 0.35).fillRoundedRect(x - 44, -28, 88, 64, 22)
      g.fillStyle(now ? 0xffffff : 0x2b1408).fillRoundedRect(x - 44, -33, 88, 64, 22)
      g.fillStyle(PLAYERS[i].hex, done || now ? 1 : 0.5).fillRoundedRect(x - 39, -28, 78, 54, 18)
      g.fillStyle(0xffffff, 0.25).fillRoundedRect(x - 28, -25, 56, 9, 4)
      this.row.add(g)
      if (done) this.row.add(this.add.image(x, -1, `cheese-cloche-${i}`).setDisplaySize(58, 58))
    }
  }

  private async serve() {
    this.state = 'busy'
    this.clear()
    const i = this.turns.length
    this.board.setVisible(true)
    this.whole = this.piece(this.fresh, 'cheese-sleep', 0, 0).box
    this.root.bringToTop(this.guide)
    this.root.bringToTop(this.knife)
    this.say(t('{name}, halve it!', { name: PLAYERS[i].name }), PLAYERS[i].hex)
    this.turnRow()
    this.whole.setScale(1.18).setAlpha(0).setY(-90)
    sfx.deal()
    await this.tween({ targets: this.whole, scale: 1, y: 0, alpha: 1, duration: 330, ease: 'Back.out' })
    this.state = 'aim'
  }

  private clear() {
    this.whole?.destroy()
    this.whole = null
    for (const o of this.leftovers) { this.tweens.killTweensOf(o); o.destroy() }
    this.leftovers = []
    this.put()
  }

  /** Takes the knife and the line off the table. */
  private put() {
    this.guide.clear()
    this.knife.setVisible(false)
  }

  /** The line as it stands, carried right across the cheese, with the knife lying along it in the finger. */
  private aim() {
    const { a, b } = this.drag!, len = Math.hypot(b[0] - a[0], b[1] - a[1])
    this.put()
    if (len < 20) return
    const ux = (b[0] - a[0]) / len, uy = (b[1] - a[1]) / len
    const along = chords(this.cheese!.poly, a, b).flat().map(([x, y]) => (x - a[0]) * ux + (y - a[1]) * uy)
    const from = Math.min(0, ...along.map((t) => t - 55)), to = Math.max(len, ...along.map((t) => t + 55))
    const dashes = (width: number, color: number, alpha: number) => {
      this.guide.lineStyle(width, color, alpha)
      for (let t = from; t < to; t += 34) {
        const end = Math.min(to, t + 22)
        this.guide.lineBetween(a[0] + ux * t, a[1] + uy * t, a[0] + ux * end, a[1] + uy * end)
      }
    }
    dashes(14, 0x3a1608, 0.75)
    dashes(7, 0xffffff, 1)
    // The handle is under the finger and the blade trails back the way it came.
    this.knife.setVisible(true).setPosition(b[0], b[1]).setRotation(Math.atan2(-uy, -ux)).setAlpha(0.95)
  }

  private async release(a: Pt, b: Pt) {
    const cheese = this.cheese!, made = cut(cheese.poly, a, b)
    if (!made) {
      this.put()
      if (Math.hypot(b[0] - a[0], b[1] - a[1]) < 8) return
      this.state = 'busy'
      sfx.miss()
      buzz(30)
      await this.tween({ targets: this.whole!, x: 16, duration: 45, yoyo: true, repeat: 3 })
      this.whole!.setX(0)
      this.state = 'aim'
      return
    }
    this.state = 'busy'
    this.say('', 0xffffff)
    const turn = { cheese, a, b, cut: made }
    this.turns.push(turn)
    const halves = this.halves(turn)

    // Down comes the knife, along the whole line.
    const inside = chords(cheese.poly, a, b).flat(), len = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / len, uy = (b[1] - a[1]) / len
    const along = inside.map(([x, y]) => (x - a[0]) * ux + (y - a[1]) * uy), lo = Math.min(...along), hi = Math.max(...along)
    this.guide.clear()
    this.knife.setVisible(true).setRotation(Math.atan2(-uy, -ux)).setPosition(a[0] + ux * lo, a[1] + uy * lo)
    ;(this.whole!.list[1] as Phaser.GameObjects.Image).setTexture('cheese-shock')
    sfx.flip()
    await this.tween({ targets: this.knife, x: a[0] + ux * (hi + 90), y: a[1] + uy * (hi + 90), duration: 340, ease: 'Sine.inOut' })
    sfx.tooth(2)
    buzz(40)
    this.cameras.main.shake(100, 0.006)
    this.knife.setVisible(false)
    this.whole!.destroy()
    this.whole = null

    // The two parts come apart, the same way however good the cut was.
    this.leftovers = halves.map((h) => h.box)
    this.tiles.push(this.tile(this.turns.length - 1, turn, halves))
    await Promise.all(halves.map((h) => this.tween({ targets: h.box, x: h.box.x - uy * h.sign * 34, y: h.box.y + ux * h.sign * 34, duration: 260, ease: 'Back.out' })))
    await this.wait(250)
    await this.coverUp(halves)
    if (this.turns.length < this.players) void this.serve()
    else void this.reveal()
  }

  /** The two parts of a cut as pieces, lying where they were cut: the left one first. */
  private halves(t: Turn): Piece[] {
    return t.cut.parts.map((part) => {
      const mid = part.reduce<Pt>((s, p) => [s[0] + p[0] / part.length, s[1] + p[1] / part.length], [0, 0])
      // Cutting a shape that is not convex can leave its corners all on the line, so ask the area which side it is.
      const line: Line = { a: t.a, b: t.b, sign: side(mid, t.a, t.b) >= 0 ? 1 : -1 }
      const xs = part.map((p) => p[0]), ys = part.map((p) => p[1])
      const cx = (Math.min(...xs) + Math.max(...xs)) / 2, cy = (Math.min(...ys) + Math.max(...ys)) / 2
      return { ...this.piece(this.bake(t.cheese, line), 'cheese-shock', cx, cy), ...size(part), sign: line.sign }
    })
  }

  /** A cloche in the player's colour drops over the pieces and carries them off the side. */
  private async coverUp(halves: Piece[]) {
    const i = this.turns.length - 1, poly = this.turns[i].cheese.poly
    // Wide enough for the furthest corner of either half, and its side.
    const r = Math.max(...poly.map(([x, y]) => Math.hypot(x, y + DEPTH))) + 62
    const lid = this.add.image(0, 0, `cheese-cloche-${i}`).setDisplaySize(r * 2.17, r * 2.17)
    const scale = lid.scale
    this.root.add(lid)
    this.leftovers.push(lid)
    lid.setScale(scale * 1.25).setAlpha(0).setY(-260)
    sfx.flip()
    await this.tween({ targets: lid, y: 0, scale, alpha: 1, duration: 260, ease: 'Quad.in' })
    sfx.tooth(0)
    buzz(20)
    halves.forEach((h) => h.box.setVisible(false))
    await this.tween({ targets: lid, scaleX: scale * 1.04, scaleY: scale * 0.95, duration: 80, yoyo: true })
    await this.wait(150)
    await this.tween({ targets: lid, x: (i % 2 ? -1 : 1) * (this.halfW + r * 1.3), angle: (i % 2 ? -1 : 1) * 25, duration: 380, ease: 'Back.in' })
    this.clear()
  }

  /** One player's cheese for the end, with its cut: put together now, while its two halves are to hand. */
  private tile(i: number, t: Turn, halves: Piece[]): Tile {
    const c = t.cheese, key = `cheese-tile-${i}`
    // The room a cheese takes whichever way it is cut, so every tile shows it the same size.
    const ox = c.x0 - GAP, oy = c.y0 - GAP
    const out = canvas(Math.ceil((c.w / S + GAP * 2) * C), Math.ceil((c.h / S + GAP * 2) * C)), ctx = out.getContext('2d')!
    const len = Math.hypot(t.b[0] - t.a[0], t.b[1] - t.a[1]), nx = -(t.b[1] - t.a[1]) / len, ny = (t.b[0] - t.a[0]) / len
    for (const h of halves) {
      const [image, look] = h.box.list as Phaser.GameObjects.Image[]
      const dx = nx * h.sign * GAP, dy = ny * h.sign * GAP
      ctx.drawImage(image.texture.getSourceImage() as HTMLCanvasElement, (c.x0 + dx - ox) * C, (c.y0 + dy - oy) * C, (c.w / S) * C, (c.h / S) * C)
      const w = look.displayWidth * C, hh = look.displayHeight * C
      ctx.drawImage(look.texture.getSourceImage() as HTMLCanvasElement, (h.box.x + look.x + dx - ox) * C - w / 2, (h.box.y + look.y + dy - oy) * C - hh / 2, w, hh)
    }
    if (this.textures.exists(key)) this.textures.remove(key)
    this.textures.addCanvas(key, out)

    const color = PLAYERS[i].hex, g = this.add.graphics()
    g.fillStyle(0x000000, 0.4).fillRoundedRect(-TILE_W / 2, -TILE_H / 2 + 8, TILE_W, TILE_H, 40)
    g.fillStyle(color).fillRoundedRect(-TILE_W / 2, -TILE_H / 2, TILE_W, TILE_H, 40)
    g.fillStyle(0xfff0d0).fillRoundedRect(-TILE_W / 2 + 12, -TILE_H / 2 + 62, TILE_W - 24, 244, 24)
    const picture = this.add.image(0, -11, key)
    picture.setScale(Math.min((TILE_W - 34) / out.width, 232 / out.height))
    const name = this.text(0, -TILE_H / 2 + 31, PLAYERS[i].name, 46, '#1b1020').within(TILE_W - 30)
    const shares = this.text(0, TILE_H / 2 - 44, '?', 58).setStroke('#1b1020', 11)
    const inner = this.add.container(0, 0, [g, picture, name, shares])
    const box = this.add.container(0, 0, [inner]).setVisible(false)
    this.root.add(box)
    return { box, inner, shares }
  }

  /** The tiles in a tidy grid, as big as the screen allows. */
  private grid() {
    const n = this.tiles.length
    if (!n) return
    const top = -this.halfH + 100, bottom = this.halfH - 112, w = this.halfW * 2 - 24, h = bottom - top, pad = 16
    let cols = 1, k = 0
    for (let c = 1; c <= n; c++) {
      const fit = Math.min(w / c / (TILE_W + pad), h / Math.ceil(n / c) / (TILE_H + pad))
      if (fit > k) { k = fit; cols = c }
    }
    k = Math.min(k, 1.8)
    const rows = Math.ceil(n / cols), dx = (TILE_W + pad) * k, dy = (TILE_H + pad) * k
    this.tiles.forEach((t, i) => {
      const row = Math.floor(i / cols), inRow = Math.min(cols, n - row * cols)
      t.box.setPosition(((i % cols) - (inRow - 1) / 2) * dx, (top + bottom) / 2 + (row - (rows - 1) / 2) * dy).setScale(k)
    })
  }

  private label(t: Turn, part: number) { return t.cut.shares.map((v) => (v * part).toFixed(1)).join(' / ') }

  /** Every cheese comes back at once, then the numbers run up, best first and the loser last. */
  private async reveal() {
    this.state = 'busy'
    this.clear()
    this.board.setVisible(false)
    this.row.setVisible(false)
    this.say('', 0xffffff)
    const dark = this.add.rectangle(0, 0, 4000, 4000, 0x1a0c10, 0.55)
    this.root.add(dark)
    this.leftovers.push(dark)
    this.tiles.forEach((t) => { this.root.bringToTop(t.box); t.box.setVisible(true); t.inner.setScale(0) })
    const heading = this.heading = this.text(0, 0, t('Who is closest?'), 72).setStroke('#1b1020', 14)
    this.root.add(heading)
    this.leftovers.push(heading)
    this.relayout()
    sfx.glint()
    await Promise.all(this.tiles.map((t, i) => this.tween({ targets: t.inner, scale: 1, delay: i * 45, duration: 280, ease: 'Back.out' })))
    await this.wait(300)

    const offs = this.turns.map((t) => off(t.cut.shares)), order = telling(offs)
    // However many are playing, the telling takes about as long.
    const step = Math.min(520, 2600 / order.length)
    for (const [n, group] of order.entries()) {
      const last = n === order.length - 1
      if (last) {
        heading.setText(t('And...'))
        sfx.dread()
        for (const i of group) this.tweens.add({ targets: this.tiles[i].inner, angle: { from: -3, to: 3 }, duration: 60, yoyo: true, repeat: 3 })
        await this.wait(550)
      }
      await Promise.all(group.map(async (i) => {
        const tile = this.tiles[i], turn = this.turns[i], count = { part: 0 }
        tile.inner.setAngle(0)
        await this.tween({ targets: count, part: 1, duration: step * 0.75, ease: 'Quad.out', onUpdate: () => { tile.shares.setText(this.label(turn, count.part)) } })
        tile.shares.setText(this.label(turn, 1))
      }))
      if (last) break
      const tile = this.tiles[group[0]]
      this.tweens.add({ targets: tile.inner, scale: 1.08, duration: 90, yoyo: true })
      if (offs[group[0]] <= PERFECT) this.stamp(tile, true, '#ffe14a')
      else sfx.pop(n)
      await this.wait(step * 0.25)
    }
    const worst = order[order.length - 1]
    heading.setText(worst.length === this.players ? t('All tied!') : t('Furthest off!'))
    for (const i of worst) {
      this.stamp(this.tiles[i], offs[i] <= PERFECT, '#ff5a4a')
      this.tweens.add({ targets: this.tiles[i].inner, scale: 1.07, duration: 160, yoyo: true, repeat: 1 })
    }
    sfx.sting()
    buzz([40, 40, 80])
    await this.wait(700)
    this.next = this.button_(t('Mouse time!'), 0xfff0d0, () => {
      if (this.state !== 'shown') return
      void this.lose()
    })
    this.relayout()
    this.state = 'shown'
  }

  private stamp(tile: Tile, perfect: boolean, color: string) {
    const s = this.text(0, 62, perfect ? t('PERFECT!') : t('OH NO!'), 64, color).setStroke('#4a1204', 14).setAngle(-9).setScale(0.2)
    tile.inner.add(s)
    this.tweens.add({ targets: s, scale: 1, duration: 260, ease: 'Back.out' })
    if (perfect) { sfx.boom(); buzz([30, 40, 80]) }
  }

  /** A wider, louder pill than the end card's. */
  private button_(words: string, color: number, go: () => void) {
    const g = this.add.graphics()
    g.fillStyle(0x000000, 0.35).fillRoundedRect(-200, -40, 400, 92, 46)
    g.fillStyle(0xfff6e6).fillRoundedRect(-200, -48, 400, 92, 46)
    g.fillStyle(color).fillRoundedRect(-193, -41, 386, 78, 39)
    g.fillStyle(0xffffff, 0.3).fillRoundedRect(-160, -35, 320, 17, 8)
    const c = this.add.container(0, 0, [g, this.text(0, -3, words, 52, '#1b1020').within(350)]).setSize(400, 96).setInteractive({ useHandCursor: true })
    c.once('pointerdown', () => { buzz(10); sfx.tap(); go() })
    this.root.add(c)
    return c
  }

  /** One scale for both pieces, so that they can be compared by eye. */
  private fits(halves: Piece[]) { return Math.min(0.66, ...halves.map((p) => Math.min(360 / p.w, 260 / p.h))) }

  /** The worst cut's two halves are laid out, and a mouse who cannot bear it eats them and burps. */
  private async lose() {
    this.state = 'over'
    const worst = losers(this.turns.map((t) => off(t.cut.shares))), loser = PLAYERS[worst[0]]
    const names = worst.map((i) => PLAYERS[i])
    this.clear()
    this.next?.destroy()
    this.next = this.heading = null
    this.tiles.forEach((t) => t.box.destroy())
    this.tiles = []
    const dark = this.add.rectangle(0, 0, 4000, 4000, 0x1a0c10, 0.5)
    this.root.add(dark)
    const halves = this.halves(this.turns[worst[0]]), k = this.fits(halves)
    halves.forEach((h, i) => h.box.setPosition((i ? 1 : -1) * 230, -170).setScale(k))
    this.lossBegins()
    sfx.sting()

    const big = 730
    const mouse = this.add.image(0, this.halfH + big / 2, 'cheese-mouse-mad').setDisplaySize(big, big)
    const scale = mouse.scale
    this.root.add(mouse)
    halves.forEach((h) => this.root.bringToTop(h.box))
    await this.tween({ targets: mouse, y: 220, duration: 320, ease: 'Back.out' })
    sfx.dread()
    buzz([60, 40, 60])
    this.cameras.main.shake(250, 0.01)
    await this.tween({ targets: mouse, angle: { from: -6, to: 6 }, duration: 55, yoyo: true, repeat: 1 })
    mouse.setAngle(0)

    for (const [i, h] of halves.entries()) {
      mouse.setTexture('cheese-mouse-chomp')
      await this.tween({ targets: mouse, x: (i ? 1 : -1) * 130, y: 165, angle: (i ? 1 : -1) * 12, duration: 150, ease: 'Quad.out' })
      await this.tween({ targets: h.box, x: mouse.x, y: mouse.y + big * 0.065, scale: 0.08, angle: (i ? -1 : 1) * 80, duration: 170, ease: 'Quad.in' })
      h.box.setVisible(false)
      sfx.chomp()
      buzz(60)
      this.crumbs(mouse.x, mouse.y + big * 0.05)
      await this.tween({ targets: mouse, scaleY: scale * 0.86, scaleX: scale * 1.1, duration: 80, yoyo: true })
    }
    mouse.setTexture('cheese-mouse-mad')
    await this.tween({ targets: mouse, x: 0, y: 190, angle: 0, scaleX: scale * 1.15, scaleY: scale * 1.15, duration: 260, ease: 'Sine.inOut' })
    sfx.gulp()

    mouse.setTexture('cheese-mouse-burp')
    burp()
    buzz(350)
    this.cameras.main.shake(450, 0.012)
    const gas = this.add.particles(0, 190 + big * 0.07, 'dot', { speed: { min: 120, max: 620 }, angle: { min: -170, max: -10 }, lifespan: 850, frequency: 14, quantity: 3, scale: { start: 1.2, end: 6 }, alpha: { start: 0.55, end: 0 }, tint: [0xb6e84a, 0x7ec832, 0xd8f27a] })
    this.root.add(gas)
    this.time.delayedCall(450, () => gas.stop())
    const words = [0, 180].map((a) => {
      const w = this.text(0, a ? -395 : -250, t('BURP!'), 140, css(loser.hex)).setStroke('#1b1020', 24).setAngle(a ? 180 : -6).setScale(0.2)
      this.root.add(w)
      this.tweens.add({ targets: w, scale: 1, duration: 260, ease: 'Back.out' })
      return w
    })
    this.tweens.add({ targets: mouse, scaleX: scale, scaleY: scale * 1.06, duration: 250, yoyo: true, repeat: 1 })
    await this.lossOver()
    words.forEach((t) => t.destroy())

    const one = worst.length === 1, before = this.root.length
    this.verdict({
      angle: null, shade: 0.6, color: loser.hex, big: one ? t('{name} loses!', { name: loser.name }) : '',
      small: one ? this.turns[worst[0]].cut.shares.map((v) => v.toFixed(1)).join(' / ') : '',
      again: () => this.scene.restart({ players: this.players }),
    })
    // The end card is the one container that verdict() has just added.
    const card = this.root.list.slice(before).find((o) => o instanceof Phaser.GameObjects.Container)
    if (!one && card) this.nameAll(card as Phaser.GameObjects.Container, names)
  }

  /** Several losers: each name in its own colour, both ways up like the rest of the end card. */
  private nameAll(card: Phaser.GameObjects.Container, names: typeof PLAYERS) {
    const size = names.length > 2 ? 72 : 104
    const words = names.flatMap((p, i) => [{ words: p.name, color: css(p.hex) }, { words: i < names.length - 2 ? t(', ') : i === names.length - 2 ? t(' & ') : t(' lose!'), color: '#fff6e6' }])
    for (const a of [0, 180]) {
      const side = this.add.container(0, 0).setAngle(a)
      // Three names to a line, each followed by whatever joins it to the next.
      for (let row = 0; row * 6 < words.length; row++) {
        const line = words.slice(row * 6, row * 6 + 6).map((w) => this.text(0, 0, w.words.replace(/^ | $/g, '\u00a0'), size, w.color).within(860).setStroke('#1b1020', 14).setPadding(0, 6).setOrigin(0, 0.5))
        const wide = line.reduce((sum, t) => sum + t.width, 0), k = Math.min(1, 880 / wide)
        let x = (-wide * k) / 2
        for (const t of line) { side.add(t.setPosition(x, 165 + row * size * 1.05).setScale(k)); x += (t.width - 12) * k }
      }
      card.add(side)
    }
  }

  private crumbs(x: number, y: number) {
    const p = this.add.particles(x, y, 'dot', { speed: { min: 120, max: 420 }, lifespan: 500, scale: { start: 0.55, end: 0.1 }, tint: [0xffd23f, 0xffe58a, 0xf28a18], emitting: false })
    this.root.add(p)
    p.explode(18)
    this.time.delayedCall(600, () => p.destroy())
  }
}
