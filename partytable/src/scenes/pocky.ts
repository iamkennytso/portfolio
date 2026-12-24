import * as Phaser from 'phaser'
import { stats } from '../analytics'
import { PX, paint } from '../art'
import { newRound, pace, pick, shuffled, type Round } from '../logic/unlucky'
import { buzz, sfx } from '../sound'
import { Stage } from '../stage'
import { t } from '../lang'

const FLAVOURS = { choc: 'Chocolate', straw: 'Strawberry', matcha: 'Matcha', cream: 'Cookies & Cream', banana: 'Banana', almond: 'Almond' } as const
type Flavour = keyof typeof FLAVOURS
const KINDS = Object.keys(FLAVOURS) as Flavour[]
const IMAGES = ['pocky-table', 'pocky-table-far', 'pocky-box', 'pocky-box-long', 'pocky-sticker', 'ghost-sly', 'ghost-puff', 'ghost-roar', ...KINDS.map((k) => `pocky-${k}`)]
export const POCKY_ART = IMAGES.map((k) => `art/${k}.webp`)

const COUNT = 28, ROW = COUNT / 2
/** A stick's picture is 384 units tall, the stick running from 2 below its top to 2 above its bottom. */
const LONG = 380

interface Stick { box: Phaser.GameObjects.Container; img: Phaser.GameObjects.Image; shadow: Phaser.GameObjects.Image; flavour: Flavour; busy: boolean }

export class PockyRoulette extends Stage {
  round!: Round
  sticks: Stick[] = []
  private sleeve!: Phaser.GameObjects.Image
  private sticker!: Phaser.GameObjects.Image
  /** How far apart the sticks lie, which is also how fat a finger's target is. */
  private gap = 66
  private locked = false

  constructor() { super('pocky') }

  preload() { for (const k of IMAGES) this.load.image(k, `art/${k}.webp`) }

  create() {
    this.stage('pocky-table')
    stats.played()
    this.locked = false
    this.round = newRound(COUNT)
    // An even mix, so no flavour says anything about which one is bad.
    const mix = shuffled(Array.from({ length: COUNT }, (_, i) => KINDS[i % KINDS.length]))
    this.sticks = mix.map((flavour, i) => {
      const shadow = this.img(0, 0, `pocky-${flavour}`).setTint(0x0a2a3a).setTintMode(Phaser.TintModes.FILL).setAlpha(0.22)
      const img = this.img(0, 0, `pocky-${flavour}`)
      const box = this.add.container(0, 0, [shadow, img])
      this.root.add(box)
      this.tweens.add({ targets: img, y: -5, duration: 900, delay: (i % ROW) * 130, yoyo: true, repeat: -1, ease: 'Sine.inOut' })
      return { box, img, shadow, flavour, busy: false }
    })
    this.sleeve = this.img(0, 0, 'pocky-box')
    this.sticker = this.img(0, 0, 'pocky-sticker')
    this.root.add([this.sleeve, this.sticker])
    this.relayout()

    this.input.on('pointerdown', (p: Phaser.Input.Pointer, over: unknown[]) => {
      if (this.locked || over.length) return
      const i = this.under((p.x - this.root.x) / this.root.scale, (p.y - this.root.y) / this.root.scale)
      if (i >= 0) void this.take(i)
    })
  }

  /** Two rows either side of the box, or on a tall screen two columns. Each points its coated end away from the box. */
  protected arrange() {
    const tall = this.halfH > this.halfW * 1.4
    this.gap = tall ? Math.min(112, (this.halfH * 2 - 500) / ROW) : Math.min(96, (this.halfW * 2 - 70) / ROW)
    const scale = tall ? 1.12 : 1, out = tall ? 250 : 225, mid = tall ? 0 : -20
    this.sticks.forEach((s, i) => {
      if (s.busy) return
      const side = i < ROW ? -1 : 1, along = (i % ROW - (ROW - 1) / 2) * this.gap
      s.box.setScale(scale).setAngle(tall ? side * 90 : side < 0 ? 0 : 180)
      s.box.setPosition(tall ? side * out : along, tall ? along : mid + side * out)
      // The light does not turn with the stick.
      const a = -s.box.rotation
      s.shadow.setPosition(9 * Math.cos(a) - 11 * Math.sin(a), 9 * Math.sin(a) + 11 * Math.cos(a))
    })
    const span = this.gap * (ROW - 1) + 80
    const long = tall || span > 990
    this.sleeve.setTexture(long ? 'pocky-box-long' : 'pocky-box').setPosition(0, mid).setAngle(tall ? 90 : 0)
    this.sleeve.setScale(long ? PX * Math.min(1.05, span / 1700) : PX, PX * scale)
    this.sticker.setPosition(0, mid)
  }

  /** The stick whose lane x, y is in, or -1. Lanes are as wide as the gap, so no two overlap. */
  private under(x: number, y: number) {
    return this.sticks.findIndex((s, i) => {
      if (this.round.picked.has(i)) return false
      const dx = x - s.box.x, dy = y - s.box.y, c = Math.cos(s.box.rotation), n = Math.sin(s.box.rotation)
      const across = dx * c + dy * n, down = (dy * c - dx * n) / s.box.scale
      return Math.abs(across) <= this.gap / 2 && down > -LONG / 2 - 25 && down < LONG / 2
    })
  }

  private async take(i: number) {
    const result = pick(this.round, i), s = this.sticks[i]
    if (result === 'ignored') return
    this.locked = true
    s.busy = true
    this.tweens.killTweensOf(s.img)
    s.img.setY(0)
    for (const o of [s.box, this.sleeve, this.sticker]) this.root.bringToTop(o)
    sfx.tap()
    buzz(15)
    if (result === 'bad') { await this.lose(s); return }

    const slow = pace(this.round), size = s.box.scale
    const a = s.box.rotation, x = s.box.x + Math.sin(a) * 48, y = s.box.y - Math.cos(a) * 48
    sfx.creak()
    await this.tween({ targets: s.box, x, y, scale: size * 1.2, duration: 200 * slow, ease: 'Back.out' })
    this.root.bringToTop(s.box)
    await this.wait(230 * slow)
    // Nibbled away from the coated end.
    for (const to of [0.24, 0.48, 0.72, 1]) {
      this.bite(s, to)
      sfx.munch()
      buzz(12)
      const down = (to - 0.5) * LONG * size * 1.2
      this.crumbs(x - Math.sin(a) * down, y + Math.cos(a) * down)
      await this.tween({ targets: s.box, scale: { from: size * 1.27, to: size * 1.2 }, duration: 100 * slow })
    }
    s.box.setVisible(false)
    this.locked = false
  }

  /** Redraws the stick with everything nearer the coated end than `to` (0 the end, 1 the whole stick) gone. */
  private bite(s: Stick, to: number) {
    const src = this.textures.get(`pocky-${s.flavour}`).getSourceImage() as HTMLImageElement, key = 'pocky-bitten'
    const t = this.textures.exists(key) ? (this.textures.get(key) as Phaser.Textures.CanvasTexture) : this.textures.createCanvas(key, src.width, src.height)!
    const c = t.getContext(), w = src.width, cut = to < 1 ? 4 + to * (src.height - 8) : src.height + w
    c.globalCompositeOperation = 'source-over'
    c.clearRect(0, 0, w, src.height)
    c.drawImage(src, 0, 0)
    c.globalCompositeOperation = 'destination-out'
    c.fillRect(0, 0, w, cut - w * 0.14)
    // Tooth marks.
    for (let j = 0; j < 4; j++) { c.beginPath(); c.arc(w * (0.1 + j * 0.27), cut - w * 0.14, w * 0.17, 0, Math.PI * 2); c.fill() }
    t.refresh()
    s.img.setTexture(key)
    s.shadow.setTexture(key)
  }

  private crumbs(x: number, y: number) {
    const p = this.add.particles(x, y, 'dot', { speed: { min: 70, max: 270 }, gravityY: 500, lifespan: 500, scale: { start: 0.36, end: 0.1 }, tint: [0xffd083, 0xf0ad52, 0xfff6e0, 0x7a3a18], emitting: false })
    this.root.add(p)
    p.explode(11)
    this.time.delayedCall(650, () => p.destroy())
  }

  /** It was filled with ghost pepper. It heats the stick up, floats out, and breathes fire over the whole table. */
  private async lose(s: Stick) {
    this.lossBegins()
    paint(this, 'flame', 64, 64, (c) => { const g = c.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, '#fff'); g.addColorStop(0.72, 'rgba(255,255,255,.95)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(0, 0, 64, 64) })
    paint(this, 'soot', 500, 500, (c) => { const g = c.createRadialGradient(250, 250, 60, 250, 250, 340); g.addColorStop(0, 'rgba(12,4,2,.35)'); g.addColorStop(0.55, 'rgba(12,4,2,.75)'); g.addColorStop(1, 'rgba(6,2,1,.98)'); c.fillStyle = g; c.fillRect(0, 0, 500, 500) })
    const dark = this.add.rectangle(0, 0, 4000, 4000, 0x1a0508, 0.66).setAlpha(0)
    this.root.add(dark)
    this.root.bringToTop(s.box)
    s.shadow.setVisible(false)
    this.tweens.add({ targets: dark, alpha: 1, duration: 300 })
    await this.tween({ targets: s.box, x: 0, y: 0, angle: 180, scale: 2.2, duration: 380, ease: 'Cubic.inOut' })

    // It starts to glow and steam.
    const steam = this.add.particles(0, 0, 'flame', { x: { min: -70, max: 70 }, y: { min: -330, max: 250 }, speedY: { min: -330, max: -170 }, speedX: { min: -40, max: 40 }, lifespan: 700, frequency: 25, scale: { start: 0.35, end: 1.7 }, alpha: { start: 0.38, end: 0 }, tint: 0xfff1e6 })
    this.root.add(steam)
    sfx.dread()
    buzz([30, 60, 30, 60, 30, 60, 30])
    this.tweens.addCounter({ from: 0, to: 1, duration: 280, onUpdate: (t) => { const v = t.getValue() ?? 0; s.img.setTint(Phaser.Display.Color.GetColor(255, 255 - 150 * v, 255 - 190 * v)) } })
    await this.tween({ targets: s.box, x: 13, duration: 36, yoyo: true, repeat: 3 })
    steam.stop()

    // Out it floats.
    const ghost = this.add.image(0, 40, 'ghost-sly').setAlpha(0)
    const size = (px: number) => px / ghost.width
    ghost.setScale(size(120))
    this.root.add(ghost)
    sfx.ghost()
    buzz(60)
    this.tweens.add({ targets: s.box, scale: 1.7, duration: 400, ease: 'Sine.inOut' })
    this.tweens.add({ targets: ghost, alpha: 1, duration: 150 })
    this.tweens.add({ targets: ghost, angle: { from: -14, to: 10 }, duration: 200, yoyo: true, ease: 'Sine.inOut' })
    await this.tween({ targets: ghost, y: -20, scale: size(680), duration: 360, ease: 'Back.out' })
    sfx.sting()
    const words = [0, 180].map((a) => this.text(0, a ? -400 : 400, t('GHOST PEPPER!'), 116, '#ffd23f').setStroke('#7a0d12', 26).setAngle(a).setScale(0.2))
    this.root.add(words)
    this.tweens.add({ targets: words, scale: 1, duration: 200, ease: 'Back.out' })
    const bob = this.tweens.add({ targets: ghost, y: -42, angle: { from: -5, to: 5 }, duration: 260, yoyo: true, repeat: -1, ease: 'Sine.inOut' })
    await this.wait(350)

    // A deep breath in...
    bob.remove()
    ghost.setTexture('ghost-puff').setAngle(0)
    sfx.inhale()
    await this.tween({ targets: ghost, y: -20, scaleX: size(780), scaleY: size(720), duration: 270, ease: 'Cubic.out' })

    // ...and out.
    ghost.setTexture('ghost-roar').setScale(size(860))
    const fire = this.add.particles(0, 35, 'flame', { speed: { min: 450, max: 2300 }, lifespan: { min: 320, max: 520 }, frequency: 12, quantity: 7, scale: { start: 0.5, end: 6.5 }, alpha: { start: 1, end: 0.85 }, color: [0xfffbd0, 0xffe03a, 0xff9a1a, 0xf4420f, 0x9c1408] })
    this.root.add(fire)
    sfx.fire()
    buzz(450)
    this.cameras.main.shake(550, 0.014)
    await this.wait(460)
    words.forEach((t) => t.destroy())
    // Everything left behind the flames is burnt.
    for (const q of this.sticks) { this.tweens.killTweensOf(q.img); q.img.setTint(0x3a2218) }
    this.sleeve.setTint(0x3a2218)
    this.sticker.setTint(0x3a2218)
    dark.setAlpha(0)
    const soot = this.add.image(0, 0, 'soot').setDisplaySize(Math.max(this.halfW, this.halfH) * 2.1, Math.max(this.halfW, this.halfH) * 2.1)
    this.root.add(soot)
    this.root.bringToTop(ghost)
    ghost.setTexture('ghost-sly').setScale(size(560))
    this.root.bringToTop(fire)
    fire.stop()
    const embers = this.add.particles(0, 0, 'dot', { x: { min: -600, max: 600 }, y: { min: -200, max: 700 }, speedY: { min: -260, max: -90 }, speedX: { min: -50, max: 50 }, lifespan: 1900, frequency: 45, scale: { start: 0.42, end: 0 }, tint: [0xffd23f, 0xff8a1f, 0xff4a1a] })
    this.root.add(embers)
    this.tweens.add({ targets: ghost, y: -45, angle: { from: -4, to: 4 }, duration: 700, yoyo: true, repeat: -1, ease: 'Sine.inOut' })
    await this.lossOver()
    this.verdict({ angle: null, color: 0xff9a2e, big: t('YOU LOSE!'), small: t(FLAVOURS[s.flavour]), shade: 0.4, again: () => this.scene.restart() })
  }
}
