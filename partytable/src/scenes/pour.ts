import * as Phaser from 'phaser'
import { stats } from '../analytics'
import { paint } from '../art'
import { DEAD, foamRise, judge, liquid, losers, newTarget, risen, RISE_MS, words, type Score } from '../logic/pour'
import { buzz, sfx } from '../sound'
import { Stage } from '../stage'
import { PLAYERS, css, table } from '../table'
import { t } from '../lang'

/** The tap's handle and the swimming glass come in every player's colour. */
const IMAGES = ['pour-diner', 'pour-diner-far', 'pour-glass', 'pour-tap', ...PLAYERS.flatMap((_, i) => [`pour-handle-${i}`, `pour-bobber-${i}`])]
export const POUR_ART = IMAGES.map((k) => `art/${k}.webp`)

/** The inside of the glass, to fit its picture: floor, rim, and the spout above. */
const FLOOR = 208, RIM = -232, SPOUT = -276
const level = (v: number) => FLOOR - v * (FLOOR - RIM)
/** Half the inside's width at `v` up it: a fountain glass, flaring towards the top. Matches art3d/pour.py. */
const wide = (v: number) => 100 + 60 * Math.min(1, Math.max(0, v)) ** 1.5
const up = (y: number) => (FLOOR - y) / (FLOOR - RIM)
/** The canvas the soda is painted on, in game units, at SHARP pixels to the unit. */
const BOX = { x: -180, y: -290, w: 360, h: 510 }, SHARP = 1.6
/** How fast the stream falls, in units a millisecond. */
const FALL = 2.2

/**
 * A player's soda: their hue, fizzed up into a few shades, each a CSS colour at any opacity. art3d/pour.py derives the same.
 * Yellow is pushed to a white-headed lemon and shaded without going brown, so it can only be lemonade.
 */
const SODA = PLAYERS.map(({ hex }) => {
  const h = Math.round(Phaser.Display.Color.IntegerToColor(hex).h * 360), lemon = h > 35 && h < 70
  const l = lemon ? 0.55 : ({ 355: 0.58, 208: 0.58, 139: 0.48, 264: 0.64, 24: 0.57, 330: 0.72, 177: 0.44 }[h] ?? 0.58)
  const tone = (hue: number, light: number) => (a = 1) => `hsl(${hue} 100% ${Math.round(light * 100)}% / ${a})`
  const hue = lemon ? 53 : h
  return {
    light: tone(hue, l + (1 - l) * (lemon ? 0.45 : 0.34)), mid: tone(hue, l), dark: tone(lemon ? 49 : hue, l * (lemon ? 0.88 : 0.7)),
    deep: tone(lemon ? 46 : hue, lemon ? 0.45 : 0.2), glint: tone(hue, 0.88),
    foam: tone(hue, lemon ? 0.975 : 0.955), froth: tone(hue, lemon ? 0.9 : 0.89), low: tone(hue, lemon ? 0.8 : 0.8),
  }
})
type Soda = (typeof SODA)[number]

const rnd = (n: number) => { const x = Math.sin(n * 91.7 + 13.1) * 43758.5453; return x - Math.floor(x) }
const BUBBLES = Array.from({ length: 46 }, (_, i) => ({ x: rnd(i) * 2 - 1, at: rnd(i + 100) * 500, speed: 0.03 + rnd(i + 200) * 0.09, r: 2 + rnd(i + 300) ** 2 * 6 }))
const FOAM_EDGE = Array.from({ length: 15 }, (_, i) => ({ x: (i / 14) * 2 - 1, r: 15 + rnd(i + 400) * 11, lift: rnd(i + 500) * 7 }))
const FOAM_DOTS = Array.from({ length: 80 }, (_, i) => ({ x: rnd(i + 600) * 2 - 1, y: rnd(i + 700), r: 2 + rnd(i + 800) ** 3 * 8 }))

type State = 'ask' | 'ready' | 'pouring' | 'rising' | 'shown' | 'swapping' | 'end'
type Mood = 'idle' | 'look' | 'happy' | 'sad' | 'oops'

export class PerfectPour extends Stage {
  target = 0.7
  state: State = 'ask'
  players = 2
  turn = 0
  scores: Score[] = []
  private held = 0
  private since = 0
  private shownAt = 0
  private finger = -1
  private spilled = false
  private big = 1
  private cup!: Phaser.GameObjects.Container
  private fizz!: Phaser.Textures.CanvasTexture
  private face!: Phaser.GameObjects.Image
  private line!: Phaser.GameObjects.Graphics
  private lever!: Phaser.GameObjects.Image
  private title!: Phaser.GameObjects.Text
  private note!: Phaser.GameObjects.Text
  private chips: { box: Phaser.GameObjects.Container; plate: Phaser.GameObjects.Graphics; says: Phaser.GameObjects.Text }[] = []
  private spills: Phaser.GameObjects.GameObject[] = []
  private hiss: { gain: GainNode; band: BiquadFilterNode; src: AudioBufferSourceNode; ac: AudioContext } | null = null

  constructor() { super('pour') }

  preload() { for (const k of IMAGES) this.load.image(k, `art/${k}.webp`) }

  create(data: { players?: number }) {
    this.stage('pour-diner')
    this.paintBits()
    this.state = 'ask'
    this.turn = 0
    this.scores = []
    this.chips = []
    this.spills = []
    this.held = this.since = 0
    this.spilled = false
    this.target = newTarget()

    if (this.textures.exists('pour-fizz')) this.textures.remove('pour-fizz')
    this.fizz = this.textures.createCanvas('pour-fizz', BOX.w * SHARP, BOX.h * SHARP)!
    const soda = this.add.image(BOX.x, BOX.y, 'pour-fizz').setOrigin(0).setScale(1 / SHARP)
    this.face = this.img(0, 130, 'pour-face-idle')
    this.line = this.add.graphics()
    const front = this.add.image(0, 0, 'pour-glass').setScale(0.5)
    const shadow = this.add.ellipse(0, 242, 262, 30, 0x3a0818, 0.4)
    this.cup = this.add.container(0, 0, [shadow, soda, this.face, this.line, front])
    const tap = this.add.image(-130, -345, 'pour-tap').setScale(0.5)
    this.lever = this.add.image(0, -335, 'pour-handle-0').setOrigin(0.5, 0.955).setScale(0.52)
    this.title = this.text(0, -440, '', 62).setStroke('#1b1020', 14)
    this.note = this.text(0, 300, '', 70).setStroke('#1b1020', 14)
    this.root.add([this.cup, this.lever, tap, this.title, this.note])
    this.drawLine()
    this.draw(0, 0)
    this.relayout()

    this.input.on('pointerdown', (p: Phaser.Input.Pointer, over: unknown[]) => { if (!over.length) this.press(p.id) })
    const up = (p: Phaser.Input.Pointer) => { if (p.id === this.finger) this.release() }
    const away = () => this.release()
    this.input.on('pointerup', up)
    this.input.on('pointerupoutside', up)
    this.input.on('gameout', away)
    addEventListener('blur', away)
    document.addEventListener('visibilitychange', away)
    this.events.once('shutdown', () => {
      removeEventListener('blur', away)
      document.removeEventListener('visibilitychange', away)
      for (const e of ['pointerdown', 'pointerup', 'pointerupoutside', 'gameout']) this.input.off(e)
      this.quiet()
    })

    if (data.players) this.begin(data.players)
    else void this.askPlayers(0xffc93d).then((n) => this.begin(n))
  }

  private begin(n: number) {
    stats.played(n)
    this.players = n
    this.chips = Array.from({ length: n }, () => {
      const plate = this.add.graphics(), says = this.text(0, 0, '', 36, '#1b1020')
      const box = this.add.container(0, 0, [plate, says])
      this.root.add(box)
      return { box, plate, says }
    })
    this.state = 'ready'
    this.showTurn()
    this.relayout()
  }

  protected arrange() {
    const tall = this.halfH > this.halfW * 1.4
    // The tall outer screen is narrow, so everything drawn there is small: the words and results grow to make up for it.
    this.big = tall ? 1.3 : 1
    this.title.setY(-Math.min(this.halfH - 48, tall ? 570 : 450)).setScale(this.big)
    this.note.setScale(this.big)
    const y = Math.min(this.halfH - 108, tall ? 480 : 392)
    this.note.setY(y - (tall ? 125 : 90))
    // One row, which fits between the corner buttons.
    this.chips.forEach((c, i) => c.box.setPosition((i - (this.chips.length - 1) / 2) * 100 * (tall ? 1.18 : 1), y).setScale(tall ? 1.18 : 1))
  }

  private showTurn() {
    const p = PLAYERS[this.turn]
    this.title.setText(t('{name}\'s turn', { name: p.name })).setColor(css(p.hex))
    this.note.setText(t('Hold to pour')).setColor('#fff6e6').setFontSize(62).setScale(this.big)
    this.face.setTexture('pour-face-idle')
    this.lever.setTexture(`pour-handle-${this.turn}`)
    this.drawChips()
  }

  private drawChips() {
    this.chips.forEach((c, i) => {
      const s = this.scores[i], on = i === this.turn && this.state !== 'end', color = PLAYERS[i].hex
      c.plate.clear()
      if (on) c.plate.fillStyle(0xffffff).fillRoundedRect(-51, -46, 102, 92, 28)
      c.plate.fillStyle(0x000000, 0.4).fillRoundedRect(-45, -34, 90, 78, 22)
      c.plate.fillStyle(color).fillRoundedRect(-45, -40, 90, 78, 22)
      if (!s && !on) c.plate.fillStyle(0x1b1020, 0.45).fillRoundedRect(-45, -40, 90, 78, 22)
      c.plate.fillStyle(0xffffff, 0.3).fillRoundedRect(-32, -34, 64, 11, 5)
      c.says.setText(!s ? '' : s.spilt ? t('SPILT') : s.off === 0 ? '0%' : `${s.off > 0 ? '+' : '-'}${Math.abs(s.off)}%`).setFontSize(s?.spilt ? 28 : 36)
    })
  }

  private drawLine() {
    const y = level(this.target), half = wide(this.target) + 8, g = this.line.clear()
    const dashes = (color: number, thick: number, pad: number) => {
      g.lineStyle(thick, color)
      for (let x = -half; x < half - 4; x += 34) g.lineBetween(x - pad, y, Math.min(half, x + 22) + pad, y)
    }
    dashes(0xfff6e6, 13, 3)
    dashes(0x35206e, 7, 0)
    for (const side of [-1, 1]) {
      const x = side * (half + 12)
      g.fillStyle(0x35206e).lineStyle(5, 0xfff6e6)
      g.fillTriangle(x, y, x + side * 34, y - 22, x + side * 34, y + 22).strokeTriangle(x, y, x + side * 34, y - 22, x + side * 34, y + 22)
    }
  }

  protected wasAway(ms: number) {
    // held is when the pour began, and once it is over, how long it was.
    if (this.state === 'pouring') this.held += ms
    this.since += ms
    this.shownAt += ms
  }

  private press(id: number) {
    // A moment's grace, so the last pourer's finger coming back down does not clear their own glass.
    if (this.state === 'shown') { if (performance.now() - this.shownAt > 450) void this.next(); return }
    if (this.state !== 'ready') return
    this.state = 'pouring'
    this.finger = id
    this.held = performance.now()
    buzz(12)
    sfx.tap()
    this.tweens.add({ targets: this.lever, angle: -42, duration: 130, ease: 'Back.out' })
    this.note.setText('')
    this.face.setTexture('pour-face-look')
    this.listen()
  }

  private release() {
    if (this.state !== 'pouring') return
    const ms = performance.now() - this.held
    this.finger = -1
    this.tweens.add({ targets: this.lever, angle: 0, duration: 160, ease: 'Back.out' })
    if (ms < DEAD) {      // A stray tap: nothing came out, so it is still their turn.
      this.quiet()
      this.held = 0
      this.state = 'ready'
      this.showTurn()
      this.draw(0, 0)
      return
    }
    this.held = ms
    this.since = performance.now()
    this.state = 'rising'
    buzz(8)
  }

  update() {
    if (this.state === 'pouring') {
      const ms = performance.now() - this.held, top = liquid(ms)
      this.draw(top, this.head(ms), ms > DEAD ? { from: SPOUT, to: Math.min(level(top), SPOUT + (ms - DEAD) * FALL), width: Math.min(1, (ms - DEAD) / 250) } : undefined)
      this.hum(ms > DEAD ? 0.16 : 0, 500 + top * 1600)
      if (top >= 1) this.release()
    } else if (this.state === 'rising') {
      const since = performance.now() - this.since, rise = foamRise(this.held) * risen(since), top = liquid(this.held) + rise
      const from = SPOUT + since * FALL, to = level(top)
      this.draw(top, this.head(this.held) + rise, from < to ? { from, to, width: 1 } : undefined)
      this.hum(0.07 * Math.max(0, 1 - since / RISE_MS), 4200)
      if (top > 1 && !this.spilled) this.spill()
      if (since >= RISE_MS + 100) this.settle()
    } else if ((this.state === 'shown' || this.state === 'end') && this.held) {
      // The bubbles keep going up while everybody looks.
      this.draw(liquid(this.held) + foamRise(this.held), this.head(this.held) + foamRise(this.held))
    }
  }

  private head(ms: number) { return Math.min(liquid(ms), 0.035 + Math.max(0, ms - DEAD) * 0.000012) }

  /** Paints the soda: `top` is the top of the foam, `head` how much of that is foam. */
  private draw(top: number, head: number, stream?: { from: number; to: number; width: number }) {
    const c = this.fizz.getContext(), now = this.time.now
    c.setTransform(1, 0, 0, 1, 0, 0)
    c.clearRect(0, 0, this.fizz.width, this.fizz.height)
    c.setTransform(SHARP, 0, 0, SHARP, -BOX.x * SHARP, -BOX.y * SHARP)
    const oval = (x: number, y: number, r: number) => { c.beginPath(); c.arc(x, y, Math.max(0, r), 0, Math.PI * 2) }
    const soda = SODA[this.turn]
    // Everything stays inside the glass, though foam may stand proud of the rim.
    c.save()
    c.beginPath()
    c.moveTo(-wide(1) - 6, BOX.y)
    for (let k = 20; k >= 0; k--) c.lineTo(-wide(k / 20), level(k / 20))
    for (let k = 0; k <= 20; k++) c.lineTo(wide(k / 20), level(k / 20))
    c.lineTo(wide(1) + 6, BOX.y)
    c.closePath()
    c.clip()
    c.fillStyle = 'rgba(215,240,255,.09)'
    c.fillRect(BOX.x, RIM, BOX.w, FLOOR - RIM)

    if (stream) {
      const w = 12 * stream.width + 5, g = c.createLinearGradient(-w, 0, w, 0)
      g.addColorStop(0, soda.dark()); g.addColorStop(0.35, soda.light()); g.addColorStop(1, soda.mid())
      c.fillStyle = g
      c.beginPath()
      const wob = (y: number) => Math.sin(y * 0.07 - now * 0.025) * 2.2
      for (let y = stream.from; y < stream.to; y += 10) c.lineTo(-w / 2 + wob(y), y)
      for (let y = stream.to; y > stream.from; y -= 10) c.lineTo(w / 2 + wob(y + 30), y)
      c.fill()
      c.fillStyle = 'rgba(255,255,255,.55)'
      c.fillRect(-w / 6, stream.from, 3, Math.max(0, stream.to - stream.from))
    }

    if (top > 0.002) {
      // A spill only domes over the rim; the rest of it is down the sides.
      const yTop = level(Math.min(top, 1.04)), yPop = level(Math.max(0, Math.min(0.96, top - head)))
      const down = c.createLinearGradient(0, yPop, 0, FLOOR)
      down.addColorStop(0, soda.light()); down.addColorStop(0.45, soda.mid()); down.addColorStop(1, soda.dark())
      c.fillStyle = down
      c.fillRect(BOX.x, yPop, BOX.w, FLOOR - yPop)
      const across = c.createLinearGradient(-wide(1), 0, wide(1), 0)
      across.addColorStop(0, soda.deep(0.45)); across.addColorStop(0.2, soda.deep(0)); across.addColorStop(0.31, soda.glint(0.5))
      across.addColorStop(0.44, soda.glint(0)); across.addColorStop(0.76, soda.deep(0)); across.addColorStop(1, soda.deep(0.4))
      c.fillStyle = across
      c.fillRect(BOX.x, yPop, BOX.w, FLOOR - yPop)
      const deep = FLOOR - yPop
      if (deep > 10) for (const b of BUBBLES) {
        const y = FLOOR - ((now * b.speed + b.at) % deep), x = b.x * (wide(up(y)) - 14) + Math.sin(now * 0.004 + b.at) * 3
        oval(x, y, b.r)
        c.fillStyle = soda.glint(0.35); c.fill()
        c.lineWidth = 1.4; c.strokeStyle = soda.foam(0.85); c.stroke()
        oval(x - b.r * 0.3, y - b.r * 0.35, b.r * 0.28)
        c.fillStyle = '#fff'; c.fill()
      }

      // The head: a row of fat bubbles along the top and another dipping into the soda.
      const tall = yPop - yTop, small = Math.min(1, (tall + 6) / 34), half = wide(up(yTop))
      const cream = c.createLinearGradient(0, yTop, 0, yPop + 10)
      cream.addColorStop(0, soda.foam()); cream.addColorStop(0.6, soda.froth()); cream.addColorStop(1, soda.low())
      c.fillStyle = cream
      FOAM_EDGE.forEach((f, i) => { oval(f.x * wide(up(yPop)), yPop - 2 + Math.sin(now * 0.003 + i) * 1.5, f.r * 0.5 * small); c.fill() })
      c.fillRect(BOX.x, yTop + 8 * small, BOX.w, Math.max(0, yPop - yTop - 8 * small))
      FOAM_EDGE.forEach((f, i) => {
        const r = f.r * small, y = yTop + r - f.lift * small + Math.sin(now * 0.004 + i * 2) * 1.2
        oval(f.x * half, y, r); c.fillStyle = cream; c.fill()
        oval(f.x * half - r * 0.25, y - r * 0.35, r * 0.4); c.fillStyle = 'rgba(255,255,255,.8)'; c.fill()
      })
      c.lineWidth = 1.5
      if (tall >= 18) for (const d of FOAM_DOTS) {
        oval(d.x * half, yTop + 8 + d.y * (tall - 10), d.r * small)
        c.strokeStyle = soda.mid(0.4); c.stroke()
        c.fillStyle = 'rgba(255,255,255,.55)'; c.fill()
      }
    }

    if (stream && top > 0 && stream.to >= level(top) - 2) for (let i = 0; i < 9; i++) {
      const k = (now * 0.004 + i / 9) % 1, side = i % 2 ? 1 : -1
      oval(side * (8 + k * (20 + rnd(i) * 40)), stream.to + 6 - Math.sin(k * Math.PI) * 30 * rnd(i + 3), 8 * (1 - k) + 2)
      c.fillStyle = i % 3 ? soda.froth() : soda.light(); c.fill()
    }
    c.restore()
    this.fizz.refresh()
  }

  private paintBits() {
    SODA.forEach((soda, i) => paint(this, `pour-blob-${i}`, 80, 80, (c) => {
      const g = c.createRadialGradient(30, 26, 4, 40, 40, 38)
      g.addColorStop(0, soda.foam()); g.addColorStop(0.55, soda.froth()); g.addColorStop(1, soda.mid())
      c.fillStyle = g; c.beginPath(); c.arc(40, 40, 37, 0, Math.PI * 2); c.fill()
      c.fillStyle = 'rgba(255,255,255,.9)'; c.beginPath(); c.ellipse(28, 24, 9, 6, -0.6, 0, Math.PI * 2); c.fill()
    }))
    const face = (mood: Mood) => paint(this, `pour-face-${mood}`, 220, 100, (c) => {
      const oval = (x: number, y: number, rx: number, ry: number, fill: string) => { c.beginPath(); c.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2); c.fillStyle = fill; c.fill() }
      const stroke = (w: number, draw: () => void) => {
        c.lineCap = c.lineJoin = 'round'
        for (const [color, wide] of [['rgba(255,246,230,.85)', w + 6], ['#2a1420', w]] as const) { c.strokeStyle = color; c.lineWidth = wide; c.beginPath(); draw(); c.stroke() }
      }
      for (const s of [-1, 1]) {
        const x = 110 + s * 46
        oval(110 + s * 80, 62, 17, 10, 'rgba(255,90,120,.75)')
        if (mood === 'happy') stroke(8, () => c.arc(x, 45, 15, Math.PI * 1.08, Math.PI * 1.92))
        else if (mood === 'oops') { oval(x, 40, 23, 26, '#2a1420'); oval(x, 40, 20, 23, '#fff6e6'); oval(x - s * 3, 41, 8, 9, '#2a1420'); oval(x - s * 3 - 3, 37, 3, 3, '#ffffff'); stroke(6, () => c.arc(x, 30, 27, Math.PI * 1.3, Math.PI * 1.7)) }
        else {
          const up = mood === 'look' ? -5 : 0
          oval(x, 38, 20, 23, '#fff6e6'); oval(x, 38 + up * 0.5, 16, 19, '#2a1420')
          oval(x - 5, 30 + up, 6, 7, '#ffffff'); oval(x + 6, 45 + up, 3, 3, '#ffffff')
          if (mood === 'sad') stroke(6, () => { c.moveTo(x - s * 18, 14); c.lineTo(x + s * 16, 6) })
        }
      }
      if (mood === 'idle') stroke(7, () => c.arc(110, 56, 17, 0.2, Math.PI - 0.2))
      else if (mood === 'look') { oval(110, 72, 14, 16, '#fff6e6'); oval(110, 72, 11, 13, '#8a1830') }
      else if (mood === 'happy') { c.beginPath(); c.arc(110, 60, 24, 0, Math.PI); c.closePath(); c.fillStyle = '#8a1830'; c.fill(); c.lineWidth = 5; c.strokeStyle = '#2a1420'; c.stroke(); oval(110, 77, 13, 6, '#ff6f8b') }
      else if (mood === 'sad') stroke(7, () => c.arc(110, 82, 17, Math.PI + 0.3, Math.PI * 2 - 0.3))
      else { oval(110, 78, 17, 19, '#fff6e6'); oval(110, 78, 14, 16, '#8a1830'); oval(110, 87, 9, 6, '#ff6f8b') }
    })
    for (const m of ['idle', 'look', 'happy', 'sad', 'oops'] as const) face(m)
  }

  /** A tile of fizz in the losers' colours. Several are mixed bubble by bubble, since stirred together they would turn to mud. */
  private flood(out: number[]) {
    const key = `pour-flood-${out.join('')}`
    paint(this, key, 256, 256, (c) => {
      const mix = out.map((i) => SODA[i]), one: Soda | undefined = mix.length === 1 ? mix[0] : undefined
      c.fillStyle = one?.light() ?? '#fff6e6'; c.fillRect(0, 0, 256, 256)
      // Drawn four times over, a tile apart, so it repeats without a seam.
      for (let i = 0; i < 110; i++) {
        const r = 7 + rnd(i + 2000) ** 3 * 30, soda = mix[i % mix.length]
        for (const dx of [-256, 0, 256]) for (const dy of [-256, 0, 256]) {
          const x = rnd(i) * 256 + dx, y = rnd(i + 1000) * 256 + dy
          const g = c.createRadialGradient(x - r * 0.3, y - r * 0.35, 1, x, y, r)
          g.addColorStop(0, soda.foam()); g.addColorStop(0.6, one && i % 3 ? soda.froth() : soda.light()); g.addColorStop(1, soda.mid())
          c.fillStyle = g; c.beginPath(); c.arc(x, y, r, 0, Math.PI * 2); c.fill()
        }
      }
    })
    return key
  }

  /** The loser's glass, to swim in the flood. Several losers share one, layered in all their colours. */
  private swimmer(out: number[]) {
    if (out.length === 1) return `pour-bobber-${out[0]}`
    const key = `pour-bobber-${out.join('')}`
    if (this.textures.exists(key)) return key
    const src = out.map((i) => this.textures.get(`pour-bobber-${i}`).getSourceImage() as HTMLImageElement)
    const { width: w, height: h } = src[0], t = this.textures.createCanvas(key, w, h)!, c = t.getContext()
    // The soda lies between these heights of the picture; each layer is one band of it.
    const top = h * 0.36, deep = h * 0.5
    src.forEach((img, k) => {
      const y0 = k ? top + (deep * k) / src.length : 0, y1 = k < src.length - 1 ? top + (deep * (k + 1)) / src.length : h
      c.drawImage(img, 0, y0, w, y1 - y0, 0, y0, w, y1 - y0)
    })
    t.refresh()
    return key
  }

  /** Over the rim: foam runs down both sides and pools on the counter. */
  private spill() {
    this.spilled = true
    sfx.splash()
    buzz([50, 40, 120])
    this.face.setTexture('pour-face-oops')
    const blob = (x: number, y: number, size: number) => {
      const b = this.add.image(x, y, `pour-blob-${this.turn}`).setScale(0)
      this.cup.add(b)
      this.spills.push(b)
      return { b, k: size / 160 }
    }
    for (let i = 0; i < 34; i++) {
      const side = i % 2 ? 1 : -1, along = (i >> 1) / 17
      const { b, k } = blob(side * (60 + rnd(i) * 90), RIM, 26 + rnd(i + 7) ** 2 * 76 * (1 - along * 0.45))
      const x = side * (wide(1 - along) + 2 + rnd(i + 3) * 30)
      this.tweens.add({ targets: b, scale: k, duration: 160, delay: i * 18 })
      this.tweens.add({ targets: b, x, y: RIM + along * 440 * (0.5 + rnd(i + 5) * 0.5) + 8, duration: 500 + along * 500, delay: i * 18, ease: 'Quad.in' })
    }
    for (let i = 0; i < 16; i++) {
      const { b, k } = blob((i / 15 - 0.5) * 330 + (rnd(i + 2) - 0.5) * 40, 232 + rnd(i) * 22, 34 + rnd(i + 9) ** 2 * 90)
      this.tweens.add({ targets: b, scaleX: k * 1.3, scaleY: k * 0.55, duration: 300, delay: 450 + Math.abs(i - 7.5) * 45 })
    }
  }

  private settle() {
    const score = judge(liquid(this.held) + foamRise(this.held), this.target), p = PLAYERS[this.turn]
    const good = !score.spilt && score.off === 0, last = this.turn === this.players - 1
    this.quiet()
    this.scores[this.turn] = score
    this.state = last ? 'end' : 'shown'
    this.shownAt = performance.now()
    this.note.setText(words(score)).setColor(css(p.hex)).setFontSize(92).setScale(0.3)
    this.tweens.add({ targets: this.note, scale: this.big, duration: 300, ease: 'Back.out' })
    if (!score.spilt) this.face.setTexture(good ? 'pour-face-happy' : Math.abs(score.off) > 8 ? 'pour-face-sad' : 'pour-face-idle')
    if (good) { sfx.match(); buzz([30, 40, 30]); this.sparkle() } else if (!score.spilt) sfx.pop(2)
    this.drawChips()
    if (last) void this.end()
    else {
      const n = PLAYERS[this.turn + 1]
      this.title.setText(t('{name}, tap!', { name: n.name })).setColor(css(n.hex))
    }
  }

  private sparkle() {
    const p = this.add.particles(0, level(this.target), 'dot', { speed: { min: 120, max: 520 }, lifespan: 800, scale: { start: 0.7, end: 0 }, tint: [0xffd23f, 0xfff6c0, PLAYERS[this.turn].hex], emitting: false })
    this.root.add(p)
    p.explode(36)
    this.time.delayedCall(1000, () => p.destroy())
  }

  /** The used glass slides away down the counter and a clean one arrives. */
  private async next() {
    this.state = 'swapping'
    this.turn++
    this.note.setText('')
    this.title.setText('')
    this.drawChips()
    sfx.creak()
    await this.tween({ targets: this.cup, x: -this.halfW - 320, duration: 260, ease: 'Cubic.in' })
    this.spills.forEach((s) => s.destroy())
    this.spills = []
    this.spilled = false
    this.held = 0
    this.draw(0, 0)
    this.face.setTexture('pour-face-idle')
    this.cup.x = this.halfW + 260
    await this.tween({ targets: this.cup, x: 0, duration: 320, ease: 'Back.out', easeParams: [0.8] })
    sfx.deal()
    this.state = 'ready'
    this.showTurn()
  }

  private async end() {
    await this.wait(1700)
    const out = losers(this.scores), color = out.length === 1 ? PLAYERS[out[0]].hex : 0xffc93d
    this.lossBegins()
    this.title.setText('')
    this.note.setText('')
    this.chips.forEach((c, i) => { if (out.includes(i)) this.tweens.add({ targets: c.box, scale: '*=1.25', duration: 120, yoyo: true, repeat: 1 }) })
    sfx.dread()
    buzz([30, 50, 30, 50])
    await this.tween({ targets: this.cup, x: 14, duration: 45, yoyo: true, repeat: 4 })

    // Foam bursts out of the glass...
    sfx.splash()
    buzz(300)
    this.face.setTexture('pour-face-oops')
    // Everything from here on is in the losers' colours, taking turns.
    const blob = (i: number) => `pour-blob-${out[i % out.length]}`
    const bursts = out.map((i) => this.add.particles(0, level(Math.min(1, liquid(this.held) + foamRise(this.held))), `pour-blob-${i}`, {
      speedX: { min: -520, max: 520 }, speedY: { min: -1300, max: -350 }, gravityY: 1600, lifespan: 1100, frequency: 14 * out.length, quantity: 3, scale: { start: 0.3, end: 1.3 },
    }))
    this.root.add(bursts)
    this.cameras.main.shake(400, 0.008)
    await this.wait(350)

    // ...and floods the whole table.
    const w = this.halfW * 2 + 200, h = this.halfH * 2 + 300
    const body = this.add.tileSprite(0, 0, w, h, this.flood(out)).setOrigin(0.5, 0)
    const edge = Array.from({ length: Math.ceil(w / 70) + 1 }, (_, i) => this.add.image(-w / 2 + i * 70, rnd(i) * 30 - 10, blob(i)).setScale(0.7 + rnd(i + 30) * 0.7))
    const flood = this.add.container(0, this.halfH + 100, [...edge, body])
    this.root.add(flood)
    sfx.fire()
    await this.tween({ targets: flood, y: -this.halfH - 130, duration: 750, ease: 'Sine.in' })
    bursts.forEach((b) => b.destroy())

    // The glass bobs up, very surprised.
    const bob = this.add.image(0, this.halfH + 340, this.swimmer(out)).setScale(1.05)
    const foam = [-3, -2, -1, 0, 1, 2, 3].map((i) => this.add.image(i * 85, 250 + rnd(i + 9) * 40, blob(i + 3)).setScale(0))
    this.root.add([bob, ...foam])
    sfx.pop(0)
    this.tweens.add({ targets: foam, scale: 1.6, duration: 300, delay: 200 })
    await this.tween({ targets: bob, y: 20, duration: 420, ease: 'Back.out' })
    sfx.ghost()
    this.tweens.add({ targets: bob, y: 55, duration: 420, yoyo: true, repeat: -1, ease: 'Sine.inOut' })
    this.tweens.add({ targets: bob, angle: { from: -16, to: 16 }, duration: 520, yoyo: true, repeat: -1, ease: 'Sine.inOut' })
    await this.lossOver()

    this.tweens.add({ targets: [bob, ...foam], alpha: 0.25, duration: 300 })
    // The headline is written here, so each name can have its own colour.
    this.verdict({ angle: null, color, big: '', small: out.length === 1 ? words(this.scores[out[0]]) : '', shade: 0.55, again: () => this.scene.restart({ players: this.players }) })
    this.headline(out)
  }

  /** "Red loses!", "Red & Blue lose!", each name in its own colour, both ways up. */
  private headline(out: number[]) {
    const all = out.length === this.players && out.length > 3
    const parts: [string, number][] = all ? [[t('Everybody'), 0xffc93d], [t('loses!'), 0xfff6e6]] : [
      ...out.flatMap((i, k): [string, number][] => [
        [PLAYERS[i].name + (k < out.length - 2 ? t(', ').trimEnd() : ''), PLAYERS[i].hex],
        ...(k === out.length - 2 ? [[t(' & ').trim(), 0xfff6e6] as [string, number]] : []),
      ]),
      [out.length === 1 ? t('loses!') : t('lose!'), out.length === 1 ? PLAYERS[out[0]].hex : 0xfff6e6],
    ]
    const size = out.length === 1 || all ? 128 : out.length === 2 ? 100 : 74
    const half = () => {
      // Wrapped like a line of writing, then each line centred.
      const rows: Phaser.GameObjects.Text[][] = [[]]
      const long = (row: Phaser.GameObjects.Text[]) => row.reduce((sum, t) => sum + t.width + 10, -10)
      for (const [word, color] of parts) {
        const t = this.text(0, 0, word, size, css(color)).within(860).setStroke('#1b1020', 16)
        if (rows.at(-1)!.length && long([...rows.at(-1)!, t]) > 860) rows.push([])
        rows.at(-1)!.push(t)
      }
      return rows.flatMap((row, r) => {
        let x = -long(row) / 2
        for (const t of row) { t.setPosition(x + t.width / 2, 170 + (r - (rows.length - 1) / 2) * size * 0.9); x += t.width + 10 }
        return row
      })
    }
    const card = this.add.container(0, 0, [0, 180].map((a) => this.add.container(0, 0, half()).setAngle(a))).setScale(0.2)
    this.root.add(card)
    this.tweens.add({ targets: card, scale: 1, duration: 450, ease: 'Back.out' })
  }

  // The tap's own hiss, which climbs as the glass fills.
  private listen() {
    if (table.muted || this.hiss) return
    const ac = new AudioContext(), buf = ac.createBuffer(1, ac.sampleRate, ac.sampleRate), d = buf.getChannelData(0)
    for (let i = 0, v = 0; i < d.length; i++) { v = v * 0.6 + (Math.random() * 2 - 1) * 0.4; d[i] = v * (Math.random() < 0.002 ? 4 : 1) }
    const src = ac.createBufferSource(), band = ac.createBiquadFilter(), gain = ac.createGain()
    src.buffer = buf; src.loop = true
    band.type = 'bandpass'; band.Q.value = 1.4
    gain.gain.value = 0
    src.connect(band).connect(gain).connect(ac.destination)
    src.start()
    this.hiss = { gain, band, src, ac }
  }

  private hum(volume: number, pitch: number) {
    if (!this.hiss) return
    this.hiss.gain.gain.value = table.muted ? 0 : volume * 2.5
    this.hiss.band.frequency.value = pitch
  }

  private quiet() {
    if (!this.hiss) return
    this.hiss.src.stop()
    void this.hiss.ac.close()
    this.hiss = null
  }
}
