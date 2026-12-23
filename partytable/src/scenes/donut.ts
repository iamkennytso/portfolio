import { facing, shuffled, spin } from '../logic/unlucky'
import { buzz, sfx } from '../sound'
import { Stage } from '../stage'

const FLAVOURS = [
  { key: 'strawberry', name: 'Strawberry', color: 0xff9ac0 }, { key: 'mint', name: 'Mint', color: 0x8ff0d0 }, { key: 'blueberry', name: 'Blueberry', color: 0x9db4ff },
  { key: 'lemon', name: 'Lemon', color: 0xffe066 }, { key: 'grape', name: 'Grape', color: 0xcaa4ff }, { key: 'orange', name: 'Orange', color: 0xffb36b },
  { key: 'choc', name: 'Chocolate', color: 0xd9a07a }, { key: 'vanilla', name: 'Vanilla', color: 0xfff3df }, { key: 'cherry', name: 'Cherry', color: 0xff7083 }, { key: 'sky', name: 'Blue raspberry', color: 0x8adcf8 },
]
const IMAGES = ['cloth', 'cloth-far', ...FLAVOURS.flatMap((f) => [0, 2, 5].map((b) => `donut-${f.key}-${b}`))]
export const DONUT_ART = IMAGES.map((k) => `art/${k}.webp`)
const SIZE = 310, HOLD = 1700

interface Donut { finger: number; box: Phaser.GameObjects.Container; img: Phaser.GameObjects.Image; glow: Phaser.GameObjects.Image; flavour: (typeof FLAVOURS)[number] }

export class DonutRoulette extends Stage {
  donuts: Donut[] = []
  private free: (typeof FLAVOURS)[number][] = []
  private state: 'waiting' | 'spinning' | 'done' = 'waiting'
  private hint!: Phaser.GameObjects.Container
  private lines: Phaser.GameObjects.Text[] = []
  private timer: Phaser.Time.TimerEvent | null = null

  constructor() { super('donut') }

  preload() { for (const k of IMAGES) this.load.image(k, `art/${k}.webp`) }

  create() {
    this.stage('cloth')
    this.donuts = []
    this.free = shuffled(FLAVOURS)
    this.state = 'waiting'
    this.timer = null
    this.lines = [0, 180].map((a) => this.text(0, a ? -125 : 125, '', 66, '#ffffff').setStroke('#d6437c', 16).setAngle(a))
    this.hint = this.add.container(0, 0, this.lines)
    this.root.add(this.hint)
    this.tweens.add({ targets: this.hint, scale: 1.04, duration: 700, yoyo: true, repeat: -1, ease: 'Sine.inOut' })
    this.relayout()
    this.say()

    this.input.on('pointerdown', (p: Phaser.Input.Pointer, over: unknown[]) => { if (!over.length) this.land(p.id, p.x, p.y) })
    this.input.on('pointermove', (p: Phaser.Input.Pointer) => {
      const d = this.state === 'waiting' && this.donuts.find((q) => q.finger === p.id)
      if (d) d.box.setPosition(...this.local(p.x, p.y))
    })
    for (const e of ['pointerup', 'pointerupoutside']) this.input.on(e, (p: Phaser.Input.Pointer) => this.lift(p.id))
  }

  private local(x: number, y: number): [number, number] { return [(x - this.root.x) / this.root.scale, (y - this.root.y) / this.root.scale] }

  private say() {
    const n = this.donuts.length
    this.lines.forEach((l) => l.setText(n === 0 ? 'Everyone, put\na finger down' : n === 1 ? 'Who else?' : 'Hold still...'))
  }

  private land(finger: number, px: number, py: number) {
    if (this.state !== 'waiting' || !this.free.length || this.donuts.some((d) => d.finger === finger)) return
    const flavour = this.free.pop()!, [x, y] = this.local(px, py)
    const img = this.add.image(0, 0, `donut-${flavour.key}-0`).setAngle(Math.random() * 40 - 20)
    img.setScale(SIZE / img.width)
    const glow = this.add.image(0, 0, 'dot').setScale(0).setTint(0xffe23d).setAlpha(0)
    const box = this.add.container(x, y, [glow, img]).setScale(0.2)
    this.root.add(box)
    this.donuts.push({ finger, box, img, glow, flavour })
    this.tweens.add({ targets: box, scale: 1, duration: 340, ease: 'Back.out' })
    sfx.pop(this.donuts.length)
    buzz(15)
    this.recount()
  }

  private lift(finger: number) {
    if (this.state !== 'waiting') return
    const d = this.donuts.find((q) => q.finger === finger)
    if (!d) return
    this.donuts = this.donuts.filter((q) => q !== d)
    this.free.unshift(d.flavour)
    this.tweens.killTweensOf(d.box)
    this.tweens.add({ targets: d.box, scale: 0, duration: 150, onComplete: () => d.box.destroy() })
    this.recount()
  }

  /** Starts once at least two fingers have been down for a moment with nobody joining or leaving. */
  private recount() {
    this.say()
    this.timer?.remove()
    this.timer = this.donuts.length >= 2 ? this.time.delayedCall(HOLD, () => void this.play()) : null
  }

  private async play() {
    this.state = 'spinning'
    this.tweens.add({ targets: this.lines, alpha: 0, duration: 200 })
    // Round the table in order, so the light travels instead of jumping about.
    const ring = [...this.donuts].sort((a, b) => Math.atan2(a.box.y, a.box.x) - Math.atan2(b.box.y, b.box.x))
    ring.forEach((d) => { this.tweens.killTweensOf(d.box); d.box.setScale(1) })
    const loser = Math.floor(Math.random() * ring.length)
    for (const { at, ms } of spin(ring.length, loser)) {
      const d = ring[at]
      this.root.bringToTop(d.box)
      sfx.tick(ms)
      buzz(ms > 200 ? 25 : 8)
      d.glow.setScale((SIZE / 64) * 1.75).setAlpha(1)
      this.tweens.add({ targets: d.glow, alpha: 0, duration: Math.max(140, ms * 1.1) })
      this.tweens.add({ targets: d.box, scale: { from: 1.16, to: 1 }, duration: Math.max(130, ms) })
      await this.wait(ms)
    }
    this.state = 'done'
    const lost = ring[loser]
    lost.glow.setAlpha(1)
    this.lossBegins()
    await this.wait(300)

    // The safe ones get eaten, one after another, however many there are.
    const safe = ring.filter((d) => d !== lost)
    await Promise.all([this.wait(710), ...safe.map((d, k) => this.munch(d, (k * 200) / Math.max(1, safe.length - 1)))])
    await this.wait(150)
    this.root.bringToTop(lost.box)
    sfx.dread()
    this.tweens.add({ targets: lost.img, angle: lost.img.angle + 1080, duration: 1100, ease: 'Cubic.in' })
    const side = facing(lost.box.x, lost.box.y, this.halfW, this.halfH)
    await this.tween({ targets: lost.box, x: 0, y: 0, scale: 2.3, duration: 1100, ease: 'Cubic.in' })
    sfx.boom()
    buzz(350)
    this.cameras.main.shake(260, 0.014)
    this.cameras.main.flash(140, 255, 240, 250)
    const p = this.add.particles(0, 0, 'sprinkle', { speed: { min: 300, max: 1300 }, lifespan: 1700, gravityY: 500, rotate: { start: 0, end: 900 }, scale: { min: 0.5, max: 1.2 }, tint: [0xff5c8a, 0xffe14d, 0x5cd6ff, 0xffffff, 0x8be36b, 0xb98aff], emitting: false })
    this.root.add(p)
    p.explode(130)
    await this.lossOver()
    this.verdict({ angle: side, color: lost.flavour.color, big: 'DRINK!', small: `${lost.flavour.name} got picked`, shade: 0.55, again: () => this.scene.restart() })
  }

  private async munch(d: Donut, delay: number) {
    await this.wait(delay)
    for (const b of [2, 5, 0]) {
      sfx.munch()
      if (b) { d.img.setTexture(`donut-${d.flavour.key}-${b}`); this.tweens.add({ targets: d.box, scale: { from: 1.1, to: 1 }, duration: 110 }) } else this.tweens.add({ targets: d.box, scale: 0, duration: 130 })
      await this.wait(170)
    }
  }
}
