import * as Phaser from 'phaser'
import { stats } from '../analytics'
import { CALM, countAt, KINDS, newCrowd, spread, WALK, where, type Crowd, type Kind, type Walker } from '../logic/headcount'
import { buzz, sfx } from '../sound'
import { Stage } from '../stage'
import { PLAYERS, css } from '../table'
import { t } from '../lang'
import { type Word } from '../lang/words'

const IMAGES = ['headcount-table', 'headcount-table-far', 'headcount-lid', ...KINDS.flatMap((k) => [`headcount-${k}-calm`, `headcount-${k}-happy`])]
export const HEADCOUNT_ART = IMAGES.map((k) => `art/${k}.webp`)

const ASK: Record<Kind, Word> = { dumpling: 'Count the dumplings!', bun: 'Count the buns!', riceball: 'Count the rice balls!', siumai: 'Count the siu mai!', mochi: 'Count the mochi!' }
const TELL: Record<Kind, Word> = { dumpling: '{n} dumplings!', bun: '{n} buns!', riceball: '{n} rice balls!', siumai: '{n} siu mai!', mochi: '{n} mochi!' }
/** How far from the middle they mill about, and where they are out of the steamer altogether. */
const ROOM = 355, OUT = 560
/** Width of the lid's picture on the table. The character pictures have a margin, so they are drawn a little over size. */
const LID = 960, MARGIN = 1.22
/** How big they are in the steamer, and how close two may stand: near enough to brush, never to hide. */
const SIZE = 106, GAP = SIZE * 0.84
const INK = '#3a1508'

interface Toy { w: Walker; img: Phaser.GameObjects.Image; x: number; y: number; gx: number; gy: number; inX: number; inY: number; fromX: number; fromY: number; going: boolean; phase: number }

export class Headcount extends Stage {
  crowd!: Crowd
  toys: Toy[] = []
  /** Time since the lid lifted, while they are on the move. */
  private clock = 0
  private moving: (() => void) | null = null
  private floor!: Phaser.GameObjects.Container
  private lid!: Phaser.GameObjects.Image
  private panel: Phaser.GameObjects.Container | null = null
  /** What stands at the top, and again the other way up at the bottom for those sitting across. */
  private signs: Phaser.GameObjects.Container[] = []

  constructor() { super('headcount') }

  preload() { for (const k of IMAGES) this.load.image(k, `art/${k}.webp`) }

  create(data: { before?: Kind }) {
    this.stage('headcount-table')
    this.toys = []
    this.signs = []
    this.moving = this.panel = null
    this.crowd = newCrowd(data.before)
    this.floor = this.add.container(0, 0)
    this.lid = this.add.image(0, 0, 'headcount-lid').setDisplaySize(LID, LID)
    this.root.add([this.floor, this.lid])
    this.relayout()
    this.ready()
  }

  protected arrange() {
    // A tall phone is narrow, so the signs get bigger and use the room above and below.
    const big = this.halfH > 700 ? 1.3 : 1, y = Math.min(this.halfH - 56, 610)
    this.signs.forEach((c, i) => c.setY(i ? y : -y).setScale(big))
  }

  private face(x: number, y: number, kind: Kind, size: number, mood = 'calm') {
    return this.add.image(x, y, `headcount-${kind}-${mood}`).setDisplaySize(size, size)
  }

  private board(w: number, y0: number, y1: number, color: number) {
    const g = this.add.graphics()
    g.fillStyle(0x000000, 0.35).fillRoundedRect(-w / 2, y0 + 14, w, y1 - y0, 60)
    g.fillStyle(color).fillRoundedRect(-w / 2, y0, w, y1 - y0, 60)
    g.fillStyle(0x2a0f06, 0.84).fillRoundedRect(-w / 2 + 12, y0 + 12, w - 24, y1 - y0 - 24, 50)
    return g
  }

  private words(y: number, words: string, size: number, color = '#fff6e6') {
    const t = this.text(0, y, words, size, color).setStroke(INK, size * 0.16)
    if (t.width > 850) t.setScale(850 / t.width)
    return t
  }

  /** The same words for both sides of the table: upright below the middle, upside down above it. */
  private bothWays(y: number, words: string, size: number, color?: string) {
    return [this.words(y, words, size, color), this.words(-y, words, size, color).setAngle(180)]
  }

  private show(things: Phaser.GameObjects.GameObject[]) {
    this.panel = this.add.container(0, 0, things).setScale(0.6)
    this.root.add(this.panel)
    this.tweens.add({ targets: this.panel, scale: 1, duration: 260, ease: 'Back.out' })
  }

  private hide() {
    this.panel?.destroy()
    this.panel = null
  }

  /** A banner at the top and its twin at the bottom. */
  private sign(words: string, picture: boolean) {
    this.signs.forEach((c) => c.destroy())
    this.signs = [0, 180].map((angle) => {
      const word = this.text(picture ? 44 : 0, 0, words, 52).setStroke(INK, 10)
      const wide = Math.max(220, word.width + (picture ? 150 : 90))
      const back = this.add.graphics()
      back.fillStyle(0x000000, 0.35).fillRoundedRect(-wide / 2, -34, wide, 80, 40)
      back.fillStyle(0xf0487a).fillRoundedRect(-wide / 2, -40, wide, 80, 40)
      const parts: Phaser.GameObjects.GameObject[] = [back, word]
      if (picture) parts.push(this.face(-wide / 2 + 52, 0, this.crowd.target, 90))
      const c = this.add.container(0, 0, parts).setAngle(angle)
      this.root.add(c)
      return c
    })
    this.arrange()
  }

  private unsign() {
    this.signs.forEach((c) => c.destroy())
    this.signs = []
  }

  /** What to count. Nothing moves until somebody presses. */
  private ready() {
    const go = this.pillButton(0, 112, t('Ready!'), 0xffc93d, () => { go.disableInteractive(); void this.watch() }).setScale(1.4)
    const pic = this.face(0, -68, this.crowd.target, 250)
    this.tweens.add({ targets: pic, angle: { from: -7, to: 7 }, duration: 700, yoyo: true, repeat: -1, ease: 'Sine.inOut' })
    this.show([this.board(900, -420, 420, 0xf0487a), pic, go, ...this.bothWays(330, t(ASK[this.crowd.target]), 82),
      ...this.bothWays(230, t('How many when the lid shuts?'), 46, '#ffe08a')])
  }

  /** Somewhere in the steamer with as much room round it as can be found. */
  private spot(taken: { x: number; y: number }[], size: number) {
    let best = { x: 0, y: 0 }, room = -1
    for (let k = 0; k < 40; k++) {
      const a = Math.random() * Math.PI * 2, r = Math.sqrt(Math.random()) * ROOM, p = { x: Math.cos(a) * r, y: Math.sin(a) * r }
      const near = Math.min(...taken.map((q) => Math.hypot(p.x - q.x, p.y - q.y)), size)
      if (near > room) { best = p; room = near }
      if (near >= size) break
    }
    return best
  }

  private async watch() {
    stats.played()
    this.hide()
    const taken: { x: number; y: number }[] = []
    this.crowd.walkers.forEach(() => taken.push(this.spot(taken, SIZE)))
    spread(taken, GAP, ROOM, 60)
    this.toys = this.crowd.walkers.map((w, i) => {
      const p = taken[i], goal = this.spot([], SIZE)
      const img = this.face(p.x, p.y, w.kind, SIZE * MARGIN).setVisible(false)
      this.floor.add(img)
      return { w, img, x: p.x, y: p.y, gx: goal.x, gy: goal.y, inX: p.x, inY: p.y, fromX: p.x, fromY: p.y, going: false, phase: Math.random() * 7 }
    })
    this.sign(t(ASK[this.crowd.target]), true)

    this.clock = 0
    this.step(0)
    sfx.creak()
    void this.lift()
    await new Promise<void>((done) => { this.moving = done })
    await this.drop()
    await this.countdown()
    await this.reveal()
  }

  private async lift() {
    await this.tween({ targets: this.lid, scale: this.lid.scale * 1.45, y: -260, alpha: 0, duration: 420, ease: 'Cubic.in' })
    this.lid.setVisible(false)
  }

  private async drop() {
    const k = LID / this.lid.width
    this.lid.setVisible(true).setScale(k * 1.6).setAlpha(0).setY(-90)
    await this.tween({ targets: this.lid, scale: k, alpha: 1, y: 0, duration: 230, ease: 'Quad.in' })
    sfx.tooth(0)
    sfx.deal()
    buzz(60)
    this.cameras.main.shake(140, 0.008)
  }

  update(_: number, delta: number) {
    if (!this.moving) return
    const dt = Math.min(delta, 50)
    this.clock = Math.min(this.crowd.look, this.clock + dt)
    this.step(dt)
    if (this.clock >= this.crowd.look) { const done = this.moving; this.moving = null; done() }
  }

  /** Moves the crowd on: milling about, keeping themselves to themselves, walking in and out when their time comes. */
  private step(dt: number) {
    const { speed, look } = this.crowd, t = this.clock
    const about: Toy[] = []
    for (const q of this.toys) {
      const at = where(q.w, t)
      q.img.setVisible(at !== 'off')
      if (at === 'off') continue
      let fade = 1, hurry = 1
      if (at === 'crossing') {
        const arriving = q.w.enter !== null && t < q.w.enter + WALK
        const k = (t - (arriving ? q.w.enter! : q.w.leave!)) / WALK
        if (!arriving && !q.going) { q.going = true; q.fromX = q.x; q.fromY = q.y }
        const x = arriving ? q.inX : q.fromX, y = arriving ? q.inY : q.fromY
        const a = Math.atan2(y, x), ox = Math.cos(a) * OUT, oy = Math.sin(a) * OUT
        const e = arriving ? 1 - k : k
        q.x = x + (ox - x) * e
        q.y = y + (oy - y) * e
        fade = Math.min(1, (1 - e) * 3)
        hurry = 2
      } else {
        const d = Math.hypot(q.gx - q.x, q.gy - q.y)
        if (d < 12) { const g = this.spot([], SIZE); q.gx = g.x; q.gy = g.y }
        else {
          const s = (speed * dt) / 1000
          q.x += ((q.gx - q.x) / d) * s
          q.y += ((q.gy - q.y) / d) * s
        }
        about.push(q)
      }
      const beat = t * 0.012 * (0.6 + speed / 140) * hurry + q.phase
      const k = (SIZE * MARGIN) / q.img.width, bob = Math.sin(beat * 2) * 0.035
      q.img.setAlpha(fade).setAngle(Math.sin(beat) * 11).setScale(k * (1 + bob), k * (1 - bob))
    }
    // A little overlap is fine; hiding behind one another is not. Just before the lid they make more room, and get it in full as it drops.
    const last = t >= look, settling = t > look - CALM
    spread(about, GAP, ROOM, last ? 80 : settling ? 4 : 2, last ? 1 : 0.5)
    for (const q of this.toys) q.img.setPosition(q.x, q.y)
    this.floor.sort('y')
  }

  /** Fingers up: three seconds, one beep each, with the lid shut. */
  private async countdown() {
    this.unsign()
    const shade = this.add.rectangle(0, 0, 4000, 4000, 0x1c0803, 0.5)
    const discs = this.add.graphics()
    for (const y of [-165, 165]) discs.fillStyle(0xf0487a).fillCircle(0, y, 150).fillStyle(0x2a0f06, 0.9).fillCircle(0, y, 136)
    const digits = [this.words(165, '3', 220, '#ffe45c'), this.words(-165, '3', 220, '#ffe45c').setAngle(180)]
    this.panel = this.add.container(0, 0, [shade, discs, ...digits, ...this.bothWays(385, t('Fingers up!'), 92)])
    this.root.add(this.panel)
    const beat = (n: number) => {
      for (const d of digits) { d.setText(String(n)).setScale(1.35); this.tweens.add({ targets: d, scale: 1, duration: 250, ease: 'Back.out' }) }
      sfx.tick(300)
      buzz(40)
    }
    beat(3)
    // All timed from the same moment, so that each lasts a second.
    this.time.delayedCall(1000, () => beat(2))
    this.time.delayedCall(2000, () => beat(1))
    await this.wait(3000)
    this.hide()
  }

  private async reveal() {
    stats.over()
    const c = this.crowd, truth = countAt(c)
    await this.lift()
    // Counted in reading order, row by row.
    const right = this.toys.filter((q) => q.w.kind === c.target && where(q.w, c.look) === 'on')
      .sort((a, b) => Math.round(a.y / 130) - Math.round(b.y / 130) || a.x - b.x)
    for (const q of this.toys) if (!right.includes(q)) this.tweens.add({ targets: q.img, alpha: 0.28, duration: 250 })
    for (const q of right) { this.floor.bringToTop(q.img); q.img.setAngle(0).setDisplaySize(SIZE * MARGIN, SIZE * MARGIN) }
    await this.wait(350)
    for (let i = 0; i < right.length; i++) {
      const q = right[i]
      q.img.setTexture(`headcount-${c.target}-happy`)
      this.tweens.add({ targets: q.img, y: q.y - 48, duration: 150, yoyo: true, ease: 'Quad.out' })
      const n = this.text(q.x, q.y - SIZE * 0.34, String(i + 1), 80, '#ffe45c').setStroke(INK, 16).setScale(0.2)
      this.root.add(n)
      this.tweens.add({ targets: n, scale: 1, duration: 180, ease: 'Back.out' })
      // The running count, for whoever sees the little numbers upside down.
      this.sign(String(i + 1), false)
      sfx.pop(i)
      buzz(15)
      await this.wait(420)
    }
    await this.wait(1100)
    this.unsign()
    this.total(truth)
  }

  /** The end card. The game cannot know who held up what, so it names nobody, and has no sound of losing. */
  private total(truth: number) {
    const shade = this.add.rectangle(0, 0, 4000, 4000, 0x05030a, 0.7).setInteractive()
    const rays = this.add.graphics()
    for (let i = 0; i < 14; i++) {
      const a = (i / 14) * Math.PI * 2
      rays.fillStyle(0xffc93d, 0.16).fillTriangle(0, 0, Math.cos(a) * 1700, Math.sin(a) * 1700, Math.cos(a + 0.22) * 1700, Math.sin(a + 0.22) * 1700)
    }
    this.tweens.add({ targets: rays, angle: 360, duration: 40000, repeat: -1 })
    const card = this.add.container(0, 0, [
      this.pillButton(-135, 0, t('Again'), 0xffc93d, () => this.scene.restart({ before: this.crowd.target })),
      this.pillButton(135, 0, t('Back'), 0xfff0d0, () => this.scene.start('menu')),
      ...this.bothWays(190, t(TELL[this.crowd.target], { n: truth }), 150, css(0xffc93d)),
      ...this.bothWays(315, t('Furthest off loses!'), 52),
    ]).setScale(0.2)
    this.root.add([shade, rays, card])
    shade.setAlpha(0)
    this.tweens.add({ targets: shade, alpha: 1, duration: 200 })
    this.tweens.add({ targets: card, scale: 1, duration: 450, ease: 'Back.out' })
    this.confetti()
    sfx.match()
    buzz([60, 60, 200])
  }

  private confetti() {
    const p = this.add.particles(0, 0, 'sprinkle', { speed: { min: 200, max: 750 }, gravityY: 600, lifespan: 1100, rotate: { min: 0, max: 360 }, tint: PLAYERS.map((x) => x.hex), emitting: false })
    this.root.add(p)
    p.explode(60)
    this.time.delayedCall(1300, () => p.destroy())
  }
}
