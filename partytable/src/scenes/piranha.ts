import * as Phaser from 'phaser'
import { stats } from '../analytics'
import { paint } from '../art'
import { facing, shuffled, spin } from '../logic/unlucky'
import { buzz, sfx } from '../sound'
import { Stage } from '../stage'
import { t } from '../lang'

const DUCKS = [
  { key: 'yellow', color: 0xffe04a }, { key: 'pink', color: 0xff8fc4 }, { key: 'mint', color: 0x8ff5cf }, { key: 'blue', color: 0x8ab4ff },
  { key: 'purple', color: 0xc9a0ff }, { key: 'orange', color: 0xffa648 }, { key: 'stripy', color: 0xff7a86 }, { key: 'spotty', color: 0xfff6ea },
  { key: 'lime', color: 0xb8f04a }, { key: 'ninja', color: 0xb9a8ff },
] as const
const IMAGES = ['piranha-pool', 'piranha-pool-far', ...['swim0', 'swim1', 'sweet', 'chomp', 'full'].map((p) => `piranha-${p}`), ...DUCKS.flatMap((d) => [`piranha-duck-${d.key}-happy`, `piranha-duck-${d.key}-scared`])]
export const PIRANHA_ART = IMAGES.map((k) => `art/${k}.webp`)
// SIZE and FISH are the widths of a float's and the swimming fish's pictures.
const SIZE = 300, FISH = 360, BESIDE = 185, HOLD = 1700

interface Float { finger: number; box: Phaser.GameObjects.Container; img: Phaser.GameObjects.Image; duck: (typeof DUCKS)[number] }

export class PiranhaRoulette extends Stage {
  floats: Float[] = []
  private free: (typeof DUCKS)[number][] = []
  private state: 'waiting' | 'spinning' | 'done' = 'waiting'
  private hint!: Phaser.GameObjects.Container
  private lines: Phaser.GameObjects.Text[] = []
  private timer: Phaser.Time.TimerEvent | null = null
  private fish: Phaser.GameObjects.Image | null = null
  private heading = 0
  private visiting: Float | null = null
  private swimming = false

  constructor() { super('piranha') }

  preload() { for (const k of IMAGES) this.load.image(k, `art/${k}.webp`) }

  create() {
    this.stage('piranha-pool')
    paint(this, 'ripple', 200, 200, (c) => { c.strokeStyle = '#fff'; c.lineWidth = 7; c.beginPath(); c.arc(100, 100, 94, 0, Math.PI * 2); c.stroke(); c.globalAlpha = 0.45; c.lineWidth = 4; c.beginPath(); c.arc(100, 100, 80, 0, Math.PI * 2); c.stroke() })
    // A curved plume, pointed at the tip, notched down both sides, with a quill.
    paint(this, 'feather', 64, 32, (c) => {
      c.fillStyle = '#fff'; c.beginPath(); c.moveTo(12, 20)
      for (const [x, y] of [[20, 9], [30, 7], [27, 12], [40, 4], [50, 6], [46, 9], [62, 9], [52, 19], [40, 24], [42, 19], [30, 27], [18, 25]]) c.lineTo(x, y)
      c.closePath(); c.fill()
      c.lineCap = 'round'; c.beginPath(); c.moveTo(2, 26); c.quadraticCurveTo(24, 13, 58, 10); c.strokeStyle = '#fff'; c.lineWidth = 3; c.stroke(); c.strokeStyle = 'rgba(0,0,0,.35)'; c.lineWidth = 1.5; c.stroke()
    })
    this.floats = []
    this.free = shuffled(DUCKS)
    this.state = 'waiting'
    this.timer = null
    this.fish = null
    this.swimming = false
    // Little glints so the water is never quite still.
    this.root.add(this.add.particles(0, 0, 'ripple', { x: { min: -700, max: 700 }, y: { min: -1100, max: 1100 }, lifespan: 2600, frequency: 210, scale: { start: 0.02, end: 0.45 }, alpha: { start: 0.5, end: 0 } }))
    this.lines = [0, 180].map((a) => this.text(0, a ? -125 : 125, '', 66, '#ffffff').setStroke('#0a5c86', 16).setAngle(a))
    this.hint = this.add.container(0, 0, this.lines)
    this.root.add(this.hint)
    this.tweens.add({ targets: this.hint, scale: 1.04, duration: 700, yoyo: true, repeat: -1, ease: 'Sine.inOut' })
    this.relayout()
    this.say()

    this.input.on('pointerdown', (p: Phaser.Input.Pointer, over: unknown[]) => { if (!over.length) this.land(p.id, p.x, p.y) })
    this.input.on('pointermove', (p: Phaser.Input.Pointer) => {
      const d = this.state === 'waiting' && this.floats.find((q) => q.finger === p.id)
      if (d) { d.box.setPosition(...this.local(p.x, p.y)); this.turn(d) }
    })
    for (const e of ['pointerup', 'pointerupoutside']) this.input.on(e, (p: Phaser.Input.Pointer) => this.lift(p.id))
  }

  /** A fold or a turn must not leave anybody's duck off the screen. */
  protected arrange() {
    for (const d of this.floats) {
      d.box.setPosition(Phaser.Math.Clamp(d.box.x, -this.halfW + 110, this.halfW - 110), Phaser.Math.Clamp(d.box.y, -this.halfH + 110, this.halfH - 110))
      this.turn(d)
    }
  }

  private local(x: number, y: number): [number, number] { return [(x - this.root.x) / this.root.scale, (y - this.root.y) / this.root.scale] }

  /** The duck sits on the far side of its ring, looking back at whoever holds it, so the hand never hides the face. */
  private turn(d: Float) { d.img.setRotation(Math.atan2(-d.box.x, d.box.y)) }

  private say() {
    const n = this.floats.length
    this.lines.forEach((l) => l.setText(n === 0 ? t('Everyone, put\na finger down') : n === 1 ? t('Who else?') : t('Hold still...')))
  }

  private land(finger: number, px: number, py: number) {
    if (this.state !== 'waiting' || !this.free.length || this.floats.some((d) => d.finger === finger)) return
    const duck = this.free.pop()!, [x, y] = this.local(px, py)
    const img = this.add.image(0, 0, `piranha-duck-${duck.key}-happy`)
    img.setScale(SIZE / img.width)
    const box = this.add.container(x, y, [img]).setScale(0.2)
    this.root.add(box)
    const d = { finger, box, img, duck }
    this.floats.push(d)
    this.turn(d)
    this.tweens.add({ targets: box, scale: 1, duration: 340, ease: 'Back.out' })
    this.ripple(x, y, 440)
    sfx.pop(this.floats.length)
    buzz(15)
    this.recount()
  }

  private lift(finger: number) {
    if (this.state !== 'waiting') return
    const d = this.floats.find((q) => q.finger === finger)
    if (!d) return
    this.floats = this.floats.filter((q) => q !== d)
    this.free.unshift(d.duck)
    this.tweens.killTweensOf(d.box)
    this.tweens.add({ targets: d.box, scale: 0, duration: 150, onComplete: () => d.box.destroy() })
    this.recount()
  }

  /** Starts once at least two fingers have been down for a moment with nobody joining or leaving. */
  private recount() {
    this.say()
    this.timer?.remove()
    this.timer = this.floats.length >= 2 ? this.time.delayedCall(HOLD, () => void this.play()) : null
  }

  /** A ring spreading on the water, under all the floats. */
  private ripple(x: number, y: number, size: number, ms = 450) {
    const r = this.add.image(x, y, 'ripple').setScale(size / 800)
    this.root.add(r)
    if (this.floats.length) this.root.moveBelow<Phaser.GameObjects.GameObject>(r, this.floats[0].box)
    this.tweens.add({ targets: r, scale: size / 400, alpha: 0, duration: ms, ease: 'Cubic.out', onComplete: () => r.destroy() })
  }

  private face(d: Float, mood: 'happy' | 'scared') {
    const key = `piranha-duck-${d.duck.key}-${mood}`
    if (d.img.texture.key !== key) d.img.setTexture(key)
  }

  /** Where the fish waits to sniff a float: beside it, towards the open water, a little to one side so the duck's face still shows. */
  private beside(d: Float): [number, number] {
    const a = (Math.hypot(d.box.x, d.box.y) < 60 ? Math.PI / 2 : Math.atan2(-d.box.y, -d.box.x)) + 0.8
    const x = d.box.x + Math.cos(a) * BESIDE, y = d.box.y + Math.sin(a) * BESIDE
    return [Phaser.Math.Clamp(x, -this.halfW + 110, this.halfW - 110), Phaser.Math.Clamp(y, -this.halfH + 110, this.halfH - 110)]
  }

  update(time: number, delta: number) {
    // Floats bob while they wait, out of step with one another.
    if (this.state !== 'done') this.floats.forEach((d, i) => (d.img.y = Math.sin(time / 420 + i * 1.9) * 5))
    const f = this.fish
    if (!f || !this.swimming) return
    // Turn smoothly towards where it is headed, and beat the tail.
    f.rotation += Phaser.Math.Angle.Wrap(this.heading - f.rotation) * Math.min(1, delta / 45)
    f.setTexture(`piranha-swim${Math.floor(time / 110) % 2}`)
    // Only the one it is visiting worries, or in a crowd nobody could tell which that is.
    for (const d of this.floats) this.face(d, d === this.visiting ? 'scared' : 'happy')
  }

  /** Swims from where it is to x, y in `ms`, nose first. The bend keeps it on a curve rather than a straight line. */
  private swim(x: number, y: number, ms: number, bend: number) {
    const f = this.fish!, x0 = f.x, y0 = f.y, dx = x - x0, dy = y - y0
    const cx = (x0 + x) / 2 + dy * bend, cy = (y0 + y) / 2 - dx * bend
    return new Promise<void>((done) => this.tweens.addCounter({
      from: 0, to: 1, duration: ms, ease: ms > 180 ? 'Sine.inOut' : 'Linear',
      onUpdate: (tw) => {
        const t = tw.getValue() ?? 0, u = 1 - t
        const nx = u * u * x0 + 2 * u * t * cx + t * t * x, ny = u * u * y0 + 2 * u * t * cy + t * t * y
        if (Math.hypot(nx - f.x, ny - f.y) > 1) this.heading = Math.atan2(ny - f.y, nx - f.x) + Math.PI / 2
        f.setPosition(nx, ny)
      },
      onComplete: () => done(),
    }))
  }

  private async play() {
    stats.played(this.floats.length)
    this.state = 'spinning'
    this.tweens.add({ targets: this.lines, alpha: 0, duration: 200 })
    // Round the table in order, so the fish swims a lap instead of darting about.
    const ring = [...this.floats].sort((a, b) => Math.atan2(a.box.y, a.box.x) - Math.atan2(b.box.y, b.box.x))
    ring.forEach((d) => { this.tweens.killTweensOf(d.box); d.box.setScale(1) })
    const loser = Math.floor(Math.random() * ring.length)
    const steps = spin(ring.length, loser)
    // A golden ring under whichever float it is at.
    const mark = this.add.image(0, 0, 'ripple').setScale(0.95).setTint(0xffe23d).setVisible(false)
    this.root.add(mark)

    // Up from the deep, in the middle.
    const fish = (this.fish = this.add.image(0, 0, 'piranha-swim0'))
    const full = FISH / fish.width
    fish.setScale(0).setAlpha(0.3)
    this.root.add(fish)
    this.ripple(0, 0, 600, 600)
    sfx.splash()
    this.visiting = null
    this.swimming = true
    this.heading = 0
    this.tweens.add({ targets: fish, scale: full, alpha: 1, duration: 320, ease: 'Back.out' })
    await this.swim(...this.beside(ring[steps[0].at]), 420, 0.15)

    for (const [i, { at, ms }] of steps.entries()) {
      const d = ring[at]
      this.visiting = d
      // The one it is visiting is on top of the other floats, and the fish on top of them all.
      this.root.bringToTop(mark.setPosition(d.box.x, d.box.y).setVisible(true))
      this.root.bringToTop(d.box)
      this.root.bringToTop(fish)
      sfx.tick(ms)
      buzz(ms > 200 ? 25 : 8)
      this.ripple(d.box.x, d.box.y, 560, Math.max(220, ms))
      this.tweens.add({ targets: d.box, scale: { from: 1.2, to: 1 }, duration: Math.max(130, ms) })
      const next = steps[i + 1]
      if (!next) break
      // Quick steps are all swimming. Slow ones leave time for a sniff first: a nudge with the nose.
      const sniff = ms > 160 ? ms * 0.35 : 0
      if (sniff) {
        this.heading = Math.atan2(d.box.y - fish.y, d.box.x - fish.x) + Math.PI / 2
        const k = 34 / Math.max(1, Math.hypot(d.box.x - fish.x, d.box.y - fish.y))
        await this.tween({ targets: fish, x: fish.x + (d.box.x - fish.x) * k, y: fish.y + (d.box.y - fish.y) * k, duration: sniff / 2, yoyo: true, ease: 'Sine.inOut' })
      }
      // With two it goes there and back. With more it bows outwards a little, round the ring.
      await this.swim(...this.beside(ring[next.at]), ms - sniff, ring.length > 2 ? 0.18 : 0)
    }
    await this.lose(ring, ring[loser], mark)
  }

  private async lose(ring: Float[], lost: Float, mark: Phaser.GameObjects.Image) {
    this.state = 'done'
    this.lossBegins()
    this.swimming = false
    const fish = this.fish!, side = facing(lost.box.x, lost.box.y, this.halfW, this.halfH), turn = Phaser.Math.DegToRad(side)
    const wide = (key: string, px: number) => px / this.textures.get(key).getSourceImage().width
    // The pool darkens round the chosen one, so there is no doubt who it is looking at.
    const dark = this.add.rectangle(0, 0, 4000, 4000, 0x03233a, 0.45).setAlpha(0)
    this.root.add(dark)
    this.root.bringToTop(mark)
    this.root.bringToTop(lost.box)
    this.face(lost, 'scared')
    this.tweens.add({ targets: dark, alpha: 1, duration: 300 })

    // It comes up on the far side and looks at the player, sweet as anything.
    const ux = Math.sin(turn), uy = -Math.cos(turn)      // "Up" for whoever is losing.
    const at = (far: number): [number, number] => [lost.box.x + ux * far, lost.box.y + uy * far]
    await this.tween({ targets: fish, scale: fish.scale * 0.6, alpha: 0.4, duration: 130 })
    this.root.bringToTop(fish)
    const [sx, sy] = at(230)
    fish.setTexture('piranha-sweet').setPosition(sx, sy).setRotation(turn).setAlpha(1).setScale(wide('piranha-sweet', 150))
    this.ripple(sx, sy, 600, 600)
    await this.tween({ targets: fish, scale: wide('piranha-sweet', 390), duration: 280, ease: 'Back.out' })
    // False calm: maybe it only wanted to say hello.
    await this.wait(250)
    this.face(lost, 'happy')
    sfx.glint()
    this.tweens.add({ targets: fish, angle: side + 7, duration: 190, yoyo: true, ease: 'Sine.inOut' })
    await this.wait(450)

    // ...no.
    this.face(lost, 'scared')
    fish.setTexture('piranha-chomp').setScale(wide('piranha-chomp', 430))
    sfx.dread()
    buzz([30, 50, 30])
    const [bx, by] = at(330)
    await this.tween({ targets: fish, x: bx, y: by, scale: wide('piranha-chomp', 640), duration: 240, ease: 'Cubic.out' })
    await this.tween({ targets: fish, x: lost.box.x, y: lost.box.y, scale: wide('piranha-chomp', 600), duration: 130, ease: 'Cubic.in' })

    sfx.chomp()
    sfx.splash()
    buzz(350)
    this.cameras.main.shake(260, 0.016)
    this.cameras.main.flash(130, 220, 250, 255)
    lost.box.setVisible(false)
    mark.destroy()
    dark.destroy()
    this.splash(lost)
    // Everyone else bobs away, very relieved.
    for (const d of ring) {
      if (d === lost) continue
      this.face(d, 'happy')
      const a = Math.atan2(d.box.y - lost.box.y, d.box.x - lost.box.x)
      this.tweens.add({ targets: d.box, x: Phaser.Math.Clamp(d.box.x + Math.cos(a) * 90, -this.halfW + 110, this.halfW - 110), y: Phaser.Math.Clamp(d.box.y + Math.sin(a) * 90, -this.halfH + 110, this.halfH - 110), duration: 700, ease: 'Cubic.out' })
      this.tweens.add({ targets: d.box, angle: { from: -12, to: 12 }, duration: 260, yoyo: true, repeat: 3, ease: 'Sine.inOut' })
    }
    await this.tween({ targets: fish, scale: wide('piranha-chomp', 300), duration: 260, ease: 'Sine.in' })

    // Up it pops in the middle, with its mouth full.
    fish.setTexture('piranha-full').setRotation(turn).setScale(wide('piranha-full', 300))
    sfx.gulp()
    await this.tween({ targets: fish, x: 0, y: 0, scale: wide('piranha-full', 820), duration: 300, ease: 'Back.out' })
    await this.tween({ targets: fish, scaleY: fish.scaleY * 0.9, duration: 100, yoyo: true })
    sfx.gulp()
    buzz(90)
    const burp = this.text(ux * -250, uy * -250, t('*burp!*'), 92, '#ffffff').setStroke('#0a5c86', 18).setRotation(turn).setScale(0.2)
    this.root.add(burp)
    this.tweens.add({ targets: burp, scale: 1, duration: 220, ease: 'Back.out' })
    this.tweens.add({ targets: fish, scaleX: fish.scaleX * 1.08, duration: 140, yoyo: true })
    this.bubbles(ux * -190, uy * -190, 9)
    await this.lossOver()

    this.verdict({ angle: side, color: lost.duck.color, big: t('YOU LOSE!'), small: t(`The ${lost.duck.key} duck got eaten`), shade: 0.5, again: () => this.scene.restart() })
    // It stays to watch, peeking over the words.
    burp.destroy()
    this.root.bringToTop(fish)
    this.tweens.killTweensOf(fish)
    this.tweens.add({ targets: fish, x: ux * 340, y: uy * 340, scale: wide('piranha-full', 390), duration: 300, ease: 'Cubic.out' })
  }

  private splash(lost: Float) {
    const { x, y } = lost.box, fish = this.fish!
    for (const [size, ms] of [[760, 500], [1100, 750], [1500, 1000]]) this.ripple(x, y, size, ms)
    const water = this.add.particles(x, y, 'dot', { speed: { min: 250, max: 1100 }, lifespan: { min: 400, max: 800 }, scale: { start: 1.7, end: 0.2 }, tint: [0xffffff, 0xbff4ff, 0x6fe0f5], emitting: false })
    this.root.add(water)
    this.root.moveBelow<Phaser.GameObjects.GameObject>(water, fish)
    water.explode(70)
    const feathers = this.add.particles(x, y, 'feather', { speed: { min: 180, max: 720 }, lifespan: 2200, rotate: { start: 0, end: 540 }, scale: { min: 0.55, max: 1 }, alpha: { start: 1, end: 0.3 }, tint: [lost.duck.color, lost.duck.color, 0xffffff], emitting: false })
    this.root.add(feathers)
    feathers.explode(26)
    this.bubbles(x, y, 12)
  }

  private bubbles(x: number, y: number, n = 22) {
    const p = this.add.particles(x, y, 'ripple', { speed: { min: 60, max: 330 }, lifespan: { min: 600, max: 1300 }, scale: { min: 0.08, max: 0.22 }, alpha: { start: 1, end: 0 }, emitting: false })
    this.root.add(p)
    p.explode(n)
  }
}
