import * as Phaser from 'phaser'
import { stats } from '../analytics'
import { paint } from '../art'
import { CAP, SPREAD, newCup, press, release, step, type Cup } from '../logic/boba'
import { buzz, sfx } from '../sound'
import { Stage } from '../stage'
import { table } from '../table'
import { t } from '../lang'

const MOODS = ['happy', 'worried', 'scared', 'bye'] as const
const FACED = ['joy', 'wink', 'wow'] as const
const IMAGES = ['boba-table', 'boba-table-far', 'boba-bowl', 'boba-cup', 'boba-jug', 'boba-pearl-plain', ...MOODS.map((m) => `boba-face-${m}`), ...FACED.map((m) => `boba-pearl-${m}`)]
export const BOBA_ART = IMAGES.map((k) => `art/${k}.webp`)

// The cup's shape, as art3d/boba.py makes it: how tall, its radius at the foot and the lip, and how far up it is seen from.
const H = 230, R0 = 95, R1 = 150, SIN = Math.sin((46 * Math.PI) / 180), COS = Math.cos((46 * Math.PI) / 180)
const wall = (z: number) => R0 + (R1 - R0) * Math.sin((Math.PI / 2) * Phaser.Math.Clamp(z / H, 0, 1))
const inside = (z: number) => wall(z) - 12
/** The middle of the bowl's tea, and of the ring where the cup sits in it. K is how much bigger than its picture the cup is: it is what everyone reads. */
const TEA = 20, WATER = 82, K = 1.35
/** The canvas the cup is put together on: its size, where the middle of the waterline is in it, and pixels per unit. */
const CW = 520, CH = 520, CX = 260, OY = 290, S = 1.5
/** Where the jug waits, and where it pours from: its spout, and how far it is tipped. */
const REST = { x: 190, y: -322, a: 0 }, TIPPED = { x: 72, y: -305, a: -38 }

/** How full it looks. Goes by what has been poured and never by the secret limit, so looking cannot give that away. */
const full = (level: number) => level / (CAP * (1 + SPREAD))

interface Bit { img: Phaser.GameObjects.Image; vx: number; vy: number; spin: number; r: number; floor: number }
interface Drop { img: Phaser.GameObjects.Image; t: number; off: number }

export class SinkingBoba extends Stage {
  cup!: Cup
  state: 'ready' | 'pouring' | 'settling' | 'sinking' = 'ready'
  private finger = -1
  /** The level as drawn, how far under the cutscene has dragged it, and how much it is rocking. */
  private shown = 0
  private under = 0
  private gone = 0
  private rock = 0
  private tilt = 0
  private mood = 'happy'
  private gulping = false
  private tex!: Phaser.Textures.CanvasTexture
  private cupImg!: Phaser.GameObjects.Image
  private jug!: Phaser.GameObjects.Image
  private pour = 0
  private rings!: Phaser.GameObjects.Graphics
  private stream!: Phaser.GameObjects.Graphics
  private drops: Drop[] = []
  private bits: Bit[] = []
  private words: Phaser.GameObjects.Text[] = []
  private clock = 0
  private next = { drop: 0, ripple: 0, bubble: 0, sweat: 0, beat: 0, glug: 0 }
  private ripples: number[] = []
  private whirl = 0
  private noise: { ctx: AudioContext; gain: GainNode; band: BiquadFilterNode } | null = null

  constructor() { super('boba') }

  preload() { for (const k of IMAGES) this.load.image(k, `art/${k}.webp`) }

  create() {
    this.stage('boba-table')
    stats.played()
    this.paintBits()
    this.cup = newCup()
    this.state = 'ready'
    this.finger = -1
    this.shown = this.under = this.gone = this.rock = this.tilt = this.pour = this.clock = this.whirl = 0
    this.mood = 'happy'
    this.gulping = false
    this.drops = []
    this.bits = []
    this.ripples = []
    this.next = { drop: 0, ripple: 0, bubble: 0, sweat: 0, beat: 0, glug: 0 }

    const bowl = this.add.image(0, TEA, 'boba-bowl').setScale(1 / 1.2)
    this.rings = this.add.graphics()
    if (this.textures.exists('boba-made')) this.textures.remove('boba-made')
    this.tex = this.textures.createCanvas('boba-made', CW * S, CH * S)!
    this.cupImg = this.add.image(0, WATER, 'boba-made').setOrigin(CX / CW, OY / CH).setScale(K / S)
    this.stream = this.add.graphics()
    this.jug = this.add.image(REST.x, REST.y, 'boba-jug').setOrigin(48 / 420, 97 / 320).setScale(0.85 / 1.4)
    this.root.add([bowl, this.rings, this.cupImg, this.stream, this.jug])
    this.words = [0, 180].map((a) => this.text(0, 0, t('Hold to pour'), 82).setStroke('#1b1020', 18).setAngle(a))
    this.root.add(this.words)
    this.relayout()
    this.draw()

    this.input.on('pointerdown', (p: Phaser.Input.Pointer, over: unknown[]) => {
      if (over.length || this.state !== 'ready' || !press(this.cup)) return
      this.finger = p.id
      this.state = 'pouring'
      this.say('')
      buzz(15)
      this.startNoise()
    })
    const up = (p: Phaser.Input.Pointer) => { if (p.id === this.finger) this.letGo() }
    this.input.on('pointerup', up)
    this.input.on('pointerupoutside', up)
    const blur = () => this.letGo()
    this.game.events.on('blur', blur)
    this.events.once('shutdown', () => {
      this.game.events.off('blur', blur)
      void this.noise?.ctx.close()
      this.noise = null
    })
  }

  protected arrange() {
    const y = Math.min(this.halfH - 58, 600)
    this.words.forEach((t, i) => t.setPosition(0, i ? -y : y))
  }

  private letGo() {
    this.finger = -1
    release(this.cup)
  }

  private say(words: string, color = '#fff6e6') {
    for (const t of this.words) {
      t.setText(words).setColor(color).setScale(0.6)
      this.tweens.add({ targets: t, scale: 1, duration: 260, ease: 'Back.out' })
    }
  }

  update(_: number, delta: number) {
    const ms = Math.min(delta, 100), dt = ms / 1000
    this.clock += ms
    if (this.state === 'pouring') {
      const r = step(this.cup, ms)
      if (r === 'sank') void this.sink()
      else if (r === 'done') void this.settle()
    }
    if (this.state !== 'sinking') {
      this.shown = this.cup.level
      const fill = full(this.shown)
      // It rocks most just after a pour, and trembles when there is not much left.
      this.rock *= Math.exp(-dt * 2.2)
      const tremble = fill > 0.72 ? Math.sin(this.clock / 23) * (fill - 0.72) * 4 : 0
      this.tilt = Math.sin(this.clock / 130) * this.rock + Math.sin(this.clock / 620) * (0.6 + fill * 1.4) + tremble
      this.mood = fill > 0.69 ? 'scared' : fill > 0.4 ? 'worried' : 'happy'
      this.pouringSigns(fill)
    }
    this.draw()
    this.drawJug(dt)
    this.drawRings(dt)
    this.drawStream(dt)
    this.bounce(dt)
  }

  /** The heart, the bubbles and the sweat: what the cup has to say for itself. */
  private pouringSigns(fill: number) {
    const t = this.clock, pouring = this.state === 'pouring'
    if (pouring && t > this.next.ripple) { this.next.ripple = t + 300; this.ripples.push(0) }
    if (pouring && t > this.next.glug) { this.next.glug = t + 200 + Math.random() * 120; sfx.pop(Math.round(fill * 9)); buzz(8) }
    if (fill > 0.69 && t > this.next.beat) { this.next.beat = t + 1150 - fill * 500; sfx.heart() }
    const { eyes, front } = this.face()
    // Its mouth is under.
    if (eyes + 32 > front && t > this.next.bubble) {
      this.next.bubble = t + 150
      const b = this.add.image((Math.random() - 0.5) * 80, WATER + front * K + 8, 'boba-bubble').setScale(0.2)
      this.root.add(b)
      this.root.moveBelow<Phaser.GameObjects.GameObject>(b, this.stream)
      this.tweens.add({ targets: b, scale: 0.4 + Math.random() * 0.5, y: b.y + 16, alpha: 0, duration: 600, onComplete: () => b.destroy() })
    }
    if (fill > 0.55 && t > this.next.sweat) {
      this.next.sweat = t + 900 - fill * 600
      const side = Math.random() < 0.5 ? -1 : 1, y = WATER + eyes * K
      const d = this.add.image(side * 135, y - 40, 'boba-sweat').setAngle(side * -40).setScale(0.3)
      this.root.add(d)
      this.tweens.add({ targets: d, x: side * (230 + Math.random() * 40), y: y - 80, scale: 0.9, alpha: { from: 1, to: 0 }, duration: 620, ease: 'Quad.out', onComplete: () => d.destroy() })
    }
  }

  /** How far the cup's foot is under the tea. */
  private z() { return H * (0.12 + 0.75 * full(this.shown)) + this.under }

  /** Where the eyes and the waterline at the front are, down from the middle of the waterline. The face scrambles up as the cup goes under. */
  private face() {
    const z = this.z(), front = wall(z) * SIN - z * COS
    const room = 46 - 24 * Phaser.Math.Clamp((full(this.shown) - 0.55) / 0.3, 0, 1)
    return { front: front + z * COS, eyes: Math.min(11, front - room) + z * COS }
  }

  /** The cup, the tea in it and its face, then everything under the waterline rubbed out. */
  private draw() {
    const c = this.tex.getContext(), fill = full(this.shown), z = this.z(), t = this.clock / 1000
    const image = (key: string) => this.textures.get(key).getSourceImage() as HTMLImageElement
    c.setTransform(S, 0, 0, S, 0, 0)
    c.clearRect(0, 0, CW, CH)
    c.save()
    // It rocks about the middle of the waterline.
    c.translate(CX, OY)
    c.rotate((this.tilt * Math.PI) / 180)
    c.translate(0, z * COS)                 // From here 0,0 is the middle of the foot.

    const lip = -H * COS, mouth = inside(H)
    const oval = (x: number, y: number, rx: number, ry: number) => { c.beginPath(); c.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2) }
    c.save()
    oval(0, lip, mouth + 2, mouth * SIN + 2)
    c.clip()
    const china = c.createLinearGradient(0, lip - mouth * SIN, 0, lip + mouth * SIN)
    china.addColorStop(0, '#fff6e2'); china.addColorStop(1, '#d9ad84')
    c.fillStyle = china
    c.fillRect(-mouth - 4, lip - mouth, mouth * 2 + 8, mouth * 2)
    // The tea inside, coming up to meet the lip.
    const h = this.teaHeight(), r = inside(h) - 1, y = -h * COS
    const tea = c.createRadialGradient(-30, y - 20, 10, 0, y, r)
    tea.addColorStop(0, '#dcb38a'); tea.addColorStop(0.7, '#b98660'); tea.addColorStop(1, '#94633f')
    c.fillStyle = tea
    oval(0, y, r, r * SIN)
    c.fill()
    // Froth round the edge, lapping harder the fuller it is.
    c.strokeStyle = 'rgba(255,236,205,.85)'
    c.lineWidth = 5
    c.beginPath()
    const lap = 0.6 + fill * fill * 4 + this.rock * 0.5
    for (let i = 0; i <= 48; i++) {
      const a = (i / 48) * Math.PI * 2, k = r - 3 + Math.sin(a * 7 + t * 5) * lap
      c.lineTo(Math.cos(a) * k, y + Math.sin(a) * k * SIN)
    }
    c.stroke()
    // More pearls land as more goes in.
    const pearl = image('boba-pearl-plain')
    // Spread like seeds in a sunflower, taken out of order so the first few are not all in the middle.
    const spots = Array.from({ length: Math.floor(this.shown / 5) }, (_, i) => {
      const k = (i * 9) % 23, a = k * 2.4, q = Math.sqrt((k + 0.5) / 23) * (r - 20)
      return [Math.cos(a) * q, y + Math.sin(a) * q * SIN + Math.sin(t * 2 + i) * 1.5]
    }).sort((a, b) => a[1] - b[1])
    for (const [px, py] of spots) c.drawImage(pearl, px - 16, py - 15, 32, 32)
    c.restore()

    c.drawImage(image('boba-cup'), -250, -280, 500, 360)
    // Close to the top it slops over the front.
    if (fill > 0.74) {
      c.lineCap = 'round'
      const drips = [[2.45, 40], [0.7, 30], [2.8, 24]]
      drips.slice(0, 1 + Math.floor((fill - 0.74) * 14)).forEach(([a, long]) => {
        const x = Math.cos(a) * (R1 - 3), top = lip + Math.sin(a) * (R1 - 3) * SIN
        const down = long * Math.min(1, (fill - 0.74) * 5)
        for (const [color, w] of [['#8a5a36', 13], ['#c99a70', 9]] as const) {
          c.strokeStyle = color; c.lineWidth = w
          c.beginPath(); c.moveTo(x, top); c.lineTo(x * 0.96, top + down); c.stroke()
        }
      })
    }
    const eyes = this.face().eyes - z * COS
    c.drawImage(image(`boba-face-${this.gulping ? 'bye' : this.mood}`), -100, eyes - 65, 200, 140)
    c.restore()

    // Below the waterline is under the tea.
    const w = wall(z)
    c.globalCompositeOperation = 'destination-out'
    c.fillStyle = '#000'
    c.beginPath()
    c.moveTo(0, OY)
    c.lineTo(CX - w, OY)
    c.ellipse(CX, OY, w, w * SIN, 0, Math.PI, 0, true)
    c.lineTo(CW, OY); c.lineTo(CW, CH); c.lineTo(0, CH)
    c.fill()
    c.globalCompositeOperation = 'source-over'
    // The tea climbing the sides, only while there is a cup to climb.
    if (this.under < H * 0.1) {
      for (const [color, width, off] of [['rgba(108,66,36,.55)', 10, 4], ['rgba(255,226,188,.95)', 6, 0]] as const) {
        c.strokeStyle = color; c.lineWidth = width; c.lineCap = 'round'
        c.beginPath(); c.ellipse(CX, OY + off, w, w * SIN, 0, 0.02, Math.PI - 0.02); c.stroke()
      }
    }
    this.tex.refresh()
    // Once its lip is under, it is sucked round and down the hole.
    this.cupImg.setScale((K / S) * (1 - this.gone * 0.85)).setAlpha(1 - this.gone ** 3).setAngle(this.gone * 220)
  }

  private teaHeight() { return Math.min(H - 6, H * (0.1 + 0.84 * full(this.shown))) }

  private drawRings(dt: number) {
    const g = this.rings.clear(), w = wall(this.z()) * K
    const ring = (r: number, alpha: number, width: number) => { g.lineStyle(width, 0xffe2bc, alpha).strokeEllipse(0, WATER, r * 2, r * 2 * SIN, 64) }
    if (this.under < H * 0.1) {
      g.fillStyle(0x4a2610, 0.22).fillEllipse(0, WATER + 14, w * 2.2, w * 2.2 * SIN, 48)
      ring(w + 22 + Math.sin(this.clock / 300) * 6, 0.22, 4)
    }
    this.ripples = this.ripples.map((r) => r + dt).filter((r) => r < 1.1)
    for (const r of this.ripples) if (r > 0) ring(w + 10 + r * 190, 0.55 * (1 - r / 1.1), 7 - r * 4)
    // The whirlpool that takes it down.
    if (this.whirl > 0) {
      g.fillStyle(0x6b3d20, this.whirl * 0.8).fillEllipse(0, WATER, 380 * this.whirl, 380 * this.whirl * SIN, 48)
      for (let arm = 0; arm < 4; arm++) {
        for (const [color, width] of [[0x7a4a2a, 18], [0xffe6c4, 7]] as const) {
          g.lineStyle(width, color, this.whirl * 0.85).beginPath()
          for (let i = 0; i <= 24; i++) {
            const k = i / 24, a = arm * (Math.PI / 2) + k * 4.2 + this.clock / 110, r = 30 + k * 300
            g[i ? 'lineTo' : 'moveTo'](Math.cos(a) * r, WATER + Math.sin(a) * r * SIN)
          }
          g.strokePath()
        }
      }
    }
  }

  private drawJug(dt: number) {
    this.pour += ((this.state === 'pouring' ? 1 : 0) - this.pour) * Math.min(1, dt * 14)
    const k = this.pour, bob = Math.sin(this.clock / 500) * 5 * (1 - k), mix = Phaser.Math.Linear
    this.jug.setPosition(mix(REST.x, TIPPED.x, k), mix(REST.y, TIPPED.y, k) + bob).setAngle(mix(REST.a, TIPPED.a, k) + Math.sin(this.clock / 90) * k)
  }

  private drawStream(dt: number) {
    const g = this.stream.clear(), on = this.state === 'pouring' && this.pour > 0.55
    if (this.noise) {
      const now = this.noise.ctx.currentTime
      this.noise.gain.gain.setTargetAtTime(on && !table.muted ? 0.16 : 0, now, 0.05)
      // Rising as it fills, the way a filling cup sounds: another thing to listen out for.
      this.noise.band.frequency.setTargetAtTime(500 + full(this.shown) * 1300, now, 0.1)
    }
    const ax = this.jug.x, ay = this.jug.y + 4, bx = 4, by = WATER + (this.z() - this.teaHeight()) * COS * K
    const at = (t: number) => [
      (1 - t) ** 2 * ax + 2 * (1 - t) * t * (bx + 2) + t * t * bx,
      (1 - t) ** 2 * ay + 2 * (1 - t) * t * (ay - 16) + t * t * by,
    ]
    if (on) {
      for (const [color, width, shift] of [[0x8a5a36, 26, 0], [0xc99a70, 18, 0], [0xf2d5ae, 5, -4]] as const) {
        g.lineStyle(width, color, 1).beginPath()
        for (let i = 0; i <= 20; i++) {
          const [x, y] = at(i / 20)
          g[i ? 'lineTo' : 'moveTo'](x + shift + Math.sin(i * 0.9 - this.clock / 45) * 2 * (i / 20), y)
        }
        g.strokePath()
      }
      g.fillStyle(0xf2d5ae, 0.9)
      for (let i = 0; i < 5; i++) {
        const a = this.clock / 70 + i * 1.3, r = 16 + ((this.clock / 3 + i * 37) % 30)
        g.fillCircle(bx + Math.cos(a * 2 + i) * r, by + Math.sin(a) * r * 0.4, 5)
      }
      if (this.clock > this.next.drop) {
        this.next.drop = this.clock + 130
        const img = this.add.image(ax, ay, 'boba-pearl-plain').setScale(36 / 100 / 1.6)
        this.root.add(img)
        this.root.moveBelow<Phaser.GameObjects.GameObject>(img, this.jug)
        this.drops.push({ img, t: 0, off: (Math.random() - 0.5) * 12 })
      }
    }
    this.drops = this.drops.filter((d) => {
      d.t += dt * 2.4
      if (d.t >= 1) { d.img.destroy(); return false }
      const [x, y] = at(d.t)
      d.img.setPosition(x + d.off, y)
      return true
    })
  }

  private startNoise() {
    if (this.noise) { void this.noise.ctx.resume(); return }
    if (table.muted) return
    const ctx = new AudioContext(), buf = ctx.createBuffer(1, ctx.sampleRate, ctx.sampleRate), d = buf.getChannelData(0)
    // Uneven, so it gurgles rather than hisses.
    for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * (0.55 + 0.45 * Math.sin((i / d.length) * Math.PI * 2 * 17) * Math.sin((i / d.length) * Math.PI * 2 * 5))
    const src = ctx.createBufferSource(), band = ctx.createBiquadFilter(), gain = ctx.createGain()
    src.buffer = buf
    src.loop = true
    band.type = 'bandpass'
    band.Q.value = 3
    gain.gain.value = 0
    src.connect(band).connect(gain).connect(ctx.destination)
    src.start()
    this.noise = { ctx, gain, band }
  }

  private async settle() {
    this.state = 'settling'
    this.finger = -1
    const fill = full(this.cup.level)
    this.rock = 2.5 + fill * 6
    this.ripples.push(0, -0.25, -0.5)
    sfx.gulp()
    await this.wait(800 + fill * 700)
    this.state = 'ready'
    this.say(t('Next!'), '#ffe06a')
    sfx.glint()
  }

  /** The rim dips, it gulps, goes round and down with a last salute, and then it all comes back up. */
  private async sink() {
    this.lossBegins()
    this.state = 'sinking'
    this.finger = -1
    this.say('')
    this.mood = 'scared'
    this.ripples.push(0, -0.2)
    sfx.gulp()
    buzz(80)
    const from = this.z()
    await this.tween({ targets: this, tilt: -15, under: H * 0.96 - from, duration: 330, ease: 'Back.in' })

    this.gulping = true
    const y = Math.min(this.halfH - 90, 560)
    const shout = [0, 180].map((a) => this.text(0, a ? -y : y, t('GLUG!'), 150, '#ffe06a').setStroke('#1b1020', 26).setAngle(a).setScale(0.2))
    this.root.add(shout)
    this.tweens.add({ targets: shout, scale: 1, duration: 260, ease: 'Back.out' })
    sfx.gulp()
    sfx.dread()
    this.tweens.add({ targets: this, whirl: 1, duration: 300 })
    this.tweens.add({ targets: this, tilt: 17, duration: 190, yoyo: true, repeat: 2, ease: 'Sine.inOut' })
    // A little mitt comes up out of the cup to say goodbye.
    const mitt = this.add.image(120, WATER + 120, 'boba-mitt').setOrigin(0.7, 1).setAngle(30).setScale(0.65)
    this.root.add(mitt)
    this.tweens.add({ targets: mitt, y: WATER + 40, duration: 260, ease: 'Back.out' })
    this.tweens.add({ targets: mitt, angle: -6, duration: 220, delay: 260, ease: 'Back.out' })
    // Under, but slowly enough to be seen going.
    this.tweens.add({ targets: this, under: H * 1.06 - from, duration: 420, ease: 'Sine.in' })
    await this.tween({ targets: this, gone: 1, duration: 450, delay: 300, ease: 'Sine.in' })
    sfx.gulp()
    await this.tween({ targets: mitt, x: 0, y: WATER + 110, scaleY: 0.3, alpha: 0, duration: 250, ease: 'Cubic.in' })
    mitt.destroy()
    await this.wait(120)

    // And up it all comes.
    shout.forEach((s) => s.destroy())
    this.tweens.add({ targets: this, whirl: 0, duration: 250 })
    this.geyser()
    await this.lossOver()
    this.verdict({ angle: null, color: 0xffb454, big: t('YOU LOSE!'), small: t('The little cup went down!'), shade: 0.55, again: () => this.scene.restart() })
  }

  private geyser() {
    sfx.boom()
    sfx.splash()
    buzz(350)
    this.cameras.main.shake(350, 0.014)
    this.ripples.push(0, -0.15, -0.3, -0.45)
    const jet = this.add.particles(0, WATER, 'boba-drop', { x: { min: -45, max: 45 }, speedX: { min: -90, max: 90 }, speedY: { min: -1500, max: -750 }, gravityY: 2300, lifespan: { min: 500, max: 900 }, frequency: 10, quantity: 6, scale: { start: 1.3, end: 0.5 } })
    const spray = this.add.particles(0, WATER, 'boba-drop', { speedX: { min: -600, max: 600 }, speedY: { min: -900, max: -250 }, gravityY: 1900, lifespan: { min: 500, max: 900 }, frequency: 16, quantity: 3, scale: { start: 0.8, end: 0.3 } })
    this.root.add([jet, spray])
    this.time.delayedCall(550, () => { jet.stop(); spray.stop() })
    for (let i = 0; i < 46; i++) {
      const faced = i % 2 === 0
      const size = faced ? 90 + Math.random() * 50 : 30 + Math.random() * 30
      const img = this.add.image((Math.random() - 0.5) * 90, WATER - Math.random() * 80, faced ? `boba-pearl-${FACED[(i / 2) % 3]}` : 'boba-pearl-plain').setScale(size / 100 / 1.6)
      this.root.add(img)
      const a = -Math.PI / 2 + (Math.random() - 0.5) * 2.2, v = 700 + Math.random() * 900
      this.bits.push({ img, vx: Math.cos(a) * v, vy: Math.sin(a) * v, spin: (Math.random() - 0.5) * 300, r: size / 2, floor: Math.random() })
    }
  }

  /** The pearls that got out, bouncing about the whole screen. Each has its own floor, so they end up all over it. */
  private bounce(dt: number) {
    for (const b of this.bits) {
      b.vy += 1900 * dt
      let x = b.img.x + b.vx * dt, y = b.img.y + b.vy * dt
      const wide = this.halfW - b.r, floor = -this.halfH * 0.3 + b.floor * (this.halfH * 1.3 - b.r)
      if (Math.abs(x) > wide) { x = Math.sign(x) * wide; b.vx *= -0.85 }
      if (y > floor && b.vy > 0) {
        y = floor
        // They never quite stop hopping.
        b.vy = -Math.max(b.vy * 0.78, 420 + b.floor * 320)
        b.vx *= 0.92
      }
      if (y < -this.halfH + b.r && b.vy < 0) b.vy *= -0.5
      b.img.setPosition(x, y).setAngle(Math.sin(this.clock / 260 + b.floor * 9) * b.spin * 0.08)
    }
  }

  /** The small things that move or stretch, so are painted rather than rendered. */
  private paintBits() {
    const oval = (c: CanvasRenderingContext2D, x: number, y: number, rx: number, ry: number, fill: string) => { c.beginPath(); c.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2); c.fillStyle = fill; c.fill() }
    paint(this, 'boba-bubble', 60, 60, (c) => {
      oval(c, 30, 30, 26, 26, 'rgba(240,214,180,.75)')
      c.strokeStyle = '#fff2da'; c.lineWidth = 4; c.stroke()
      oval(c, 21, 21, 7, 6, '#ffffff')
    })
    paint(this, 'boba-sweat', 34, 46, (c) => {
      c.beginPath(); c.moveTo(17, 3); c.bezierCurveTo(23, 16, 30, 22, 30, 30); c.arc(17, 30, 13, 0, Math.PI); c.bezierCurveTo(4, 22, 11, 16, 17, 3)
      c.fillStyle = '#8fdcff'; c.fill(); c.strokeStyle = '#2f7fb0'; c.lineWidth = 3; c.stroke(); oval(c, 12, 29, 4, 7, '#ffffff')
    })
    paint(this, 'boba-mitt', 220, 250, (c) => {
      // Elbow out, hand flat to the brow: a proper salute. Each part is outlined, then filled.
      c.lineCap = c.lineJoin = 'round'
      const limb = (color: string, width: number) => { c.strokeStyle = color; c.lineWidth = width; c.beginPath(); c.moveTo(130, 232); c.lineTo(188, 140); c.lineTo(140, 76); c.stroke() }
      limb('#8f1d3c', 42); limb('#ff5d7e', 32)
      const part = (x: number, y: number, rx: number, ry: number, turn: number, grow: number, fill: string) => { c.beginPath(); c.ellipse(x, y, rx + grow, ry + grow, turn, 0, Math.PI * 2); c.fillStyle = fill; c.fill() }
      const hand = (grow: number, fill: string) => {
        for (let i = 0; i < 4; i++) part(62 + i * 4, 34 + i * 15, 52 - i * 4, 9, 0.22, grow, fill)
        part(112, 66, 38, 34, 0.2, grow, fill)
        part(90, 100, 30, 12, 0.7, grow, fill)
      }
      hand(5, '#8a5a36'); hand(0, '#fff3da')
      c.strokeStyle = '#d9b98f'; c.lineWidth = 3
      for (let i = 0; i < 3; i++) { c.beginPath(); c.moveTo(26 + i * 7, 33 + i * 15); c.lineTo(94 + i * 4, 49 + i * 15); c.stroke() }
      part(146, 82, 24, 13, -0.65, 4, '#8a5a36'); part(146, 82, 24, 13, -0.65, 0, '#ffd23f')
    })
    paint(this, 'boba-drop', 48, 48, (c) => {
      // Wet and round: a light from the upper left, darker to the edge.
      const g = c.createRadialGradient(17, 15, 2, 24, 24, 23)
      g.addColorStop(0, '#fff1da'); g.addColorStop(0.35, '#e0b488'); g.addColorStop(0.85, '#b47d52'); g.addColorStop(1, '#8a5a36')
      c.beginPath(); c.arc(24, 24, 23, 0, Math.PI * 2); c.fillStyle = g; c.fill()
      oval(c, 16, 14, 6, 5, '#ffffff')
    })
  }
}
