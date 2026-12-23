import * as Phaser from 'phaser'
import { paint } from '../art'
import { crawl } from '../logic/pizza'
import { newRound, pick, type Round } from '../logic/unlucky'
import spots from '../pizza-spots.json'
import { buzz, sfx } from '../sound'
import { Stage } from '../stage'

const SLICES = Object.entries(spots.slices).map(([key, s]) => ({ key: `pizza-${key}`, ...s }))
const EXTRAS = ['pizza-table', 'pizza-table-far', 'ghost-sly', 'ghost-puff', 'ghost-roar']
export const PIZZA_ART = [...SLICES.map((s) => s.key), ...EXTRAS].map((k) => `art/${k}.webp`)

interface Slice { img: Phaser.GameObjects.Image; name: string; key: string; x: number; y: number; heart: number[]; angle: number }

export class PizzaRoulette extends Stage {
  round!: Round
  slices: Slice[] = []
  private locked = false

  constructor() { super('pizza') }

  preload() { for (const k of [...SLICES.map((s) => s.key), ...EXTRAS]) this.load.image(k, `art/${k}.webp`) }

  create() {
    this.stage('pizza-table')
    this.locked = false
    this.round = newRound(SLICES.length)
    this.slices = SLICES.map(({ key, name, at: [x, y], heart }) => {
      const angle = Math.atan2(heart[1], heart[0])
      const img = this.add.image(x, y, key).setScale(spots.scale)
      this.root.add(img)
      return { img, name, key, x, y, heart, angle }
    })
    this.slices.forEach((s, i) => this.tweens.add({ targets: s.img, x: s.x + Math.cos(s.angle) * 7, y: s.y + Math.sin(s.angle) * 7, duration: 1100, delay: i * 140, yoyo: true, repeat: -1, ease: 'Sine.inOut' }))
    this.relayout()

    this.input.on('pointerdown', (p: Phaser.Input.Pointer, over: unknown[]) => {
      if (this.locked || over.length) return
      const x = (p.x - this.root.x) / this.root.scale, y = (p.y - this.root.y) / this.root.scale, r = Math.hypot(x, y)
      if (r < 35 || r > 490) return
      const off = (s: Slice) => Math.abs(Phaser.Math.Angle.Wrap(s.angle - Math.atan2(y, x)))
      void this.take(this.slices.reduce((best, s, i) => (off(s) < off(this.slices[best]) ? i : best), 0))
    })
  }

  private async take(i: number) {
    const result = pick(this.round, i), s = this.slices[i]
    if (result === 'ignored') return
    this.locked = true
    this.tweens.killTweensOf(s.img)
    this.root.bringToTop(s.img)
    sfx.tap()
    buzz(15)
    if (result === 'bad') { await this.lose(s); return }

    const slow = crawl(this.round)
    await this.tween({ targets: s.img, x: s.x + Math.cos(s.angle) * 32, y: s.y + Math.sin(s.angle) * 32, scale: spots.scale * 1.14, duration: 240 * slow, ease: 'Back.out' })
    await this.wait(300 * slow)

    // Eaten from the tip, leaving the crust for last.
    for (const to of [0.3, 0.55, 0.78]) {
      this.bite(s, to)
      sfx.munch()
      buzz(12)
      this.crumbs(s)
      await this.tween({ targets: s.img, scale: { from: spots.scale * 1.2, to: spots.scale * 1.14 }, duration: 190 * slow })
    }
    sfx.munch()
    await this.tween({ targets: s.img, scale: 0, duration: 160 * slow, ease: 'Back.in' })
    s.img.setVisible(false)
    this.locked = false
  }

  /** Redraws the slice with everything nearer the tip than `to` (0 the tip, 1 the crust's edge) gone. */
  private bite(s: Slice, to: number) {
    const key = s.key + '-bitten', src = this.textures.get(s.key).getSourceImage() as HTMLImageElement
    const t = this.textures.exists(key) ? (this.textures.get(key) as Phaser.Textures.CanvasTexture) : this.textures.createCanvas(key, src.width, src.height)!
    const c = t.getContext(), k = 1 / spots.scale, far = 40 + to * 380, cos = Math.cos(s.angle), sin = Math.sin(s.angle)
    c.globalCompositeOperation = 'source-over'
    c.clearRect(0, 0, src.width, src.height)
    c.drawImage(src, 0, 0)
    c.save()
    c.translate(src.width / 2 - s.x * k, src.height / 2 - s.y * k)      // The middle of the pizza.
    c.scale(k, k)
    c.globalCompositeOperation = 'destination-out'
    c.beginPath()
    c.arc(0, 0, far - 26, 0, Math.PI * 2)
    c.fill()
    // Tooth marks along the edge.
    for (let j = -4; j <= 4; j++) {
      const across = j * 44, x = cos * (far - 38) - sin * across, y = sin * (far - 38) + cos * across
      c.beginPath(); c.arc(x, y, 34, 0, Math.PI * 2); c.fill()
    }
    c.restore()
    t.refresh()
    s.img.setTexture(key)
  }

  private crumbs(s: Slice) {
    const p = this.add.particles(s.img.x, s.img.y, 'dot', { speed: { min: 80, max: 300 }, lifespan: 480, scale: { start: 0.36, end: 0.1 }, tint: [0xffe3a0, 0xd9402c, 0xe8a552], emitting: false })
    this.root.add(p)
    p.explode(10)
    this.time.delayedCall(600, () => p.destroy())
  }

  /** A ghost pepper was hiding in it. It heats the slice up, floats out, and breathes fire over the whole table. */
  private async lose(s: Slice) {
    this.lossBegins()
    paint(this, 'flame', 64, 64, (c) => { const g = c.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, '#fff'); g.addColorStop(0.72, 'rgba(255,255,255,.95)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(0, 0, 64, 64) })
    paint(this, 'soot', 500, 500, (c) => { const g = c.createRadialGradient(250, 250, 60, 250, 250, 340); g.addColorStop(0, 'rgba(12,4,2,.35)'); g.addColorStop(0.55, 'rgba(12,4,2,.75)'); g.addColorStop(1, 'rgba(6,2,1,.98)'); c.fillStyle = g; c.fillRect(0, 0, 500, 500) })
    const dark = this.add.rectangle(0, 0, 4000, 4000, 0x1a0508, 0.66).setAlpha(0)
    this.root.add(dark)
    this.root.bringToTop(s.img)
    this.tweens.add({ targets: dark, alpha: 1, duration: 300 })
    await this.tween({ targets: s.img, x: 0, y: 0, scale: spots.scale * 1.7, duration: 380, ease: 'Cubic.inOut' })

    // It starts to glow and steam.
    const steam = this.add.particles(0, 0, 'flame', { x: { min: -150, max: 150 }, y: { min: -90, max: 110 }, speedY: { min: -330, max: -170 }, speedX: { min: -40, max: 40 }, lifespan: 700, frequency: 25, scale: { start: 0.35, end: 1.7 }, alpha: { start: 0.38, end: 0 }, tint: 0xfff1e6 })
    this.root.add(steam)
    sfx.dread()
    buzz([30, 60, 30, 60, 30, 60, 30])
    this.tweens.addCounter({ from: 0, to: 1, duration: 280, onUpdate: (t) => { const v = t.getValue() ?? 0; s.img.setTint(Phaser.Display.Color.GetColor(255, 255 - 150 * v, 255 - 190 * v)) } })
    await this.tween({ targets: s.img, x: 13, duration: 36, yoyo: true, repeat: 3 })
    steam.stop()

    // Out it floats.
    const ghost = this.add.image(0, 40, 'ghost-sly').setAlpha(0)
    const size = (px: number) => px / ghost.width
    ghost.setScale(size(120))
    this.root.add(ghost)
    sfx.ghost()
    buzz(60)
    this.tweens.add({ targets: s.img, scale: spots.scale * 1.25, duration: 400, ease: 'Sine.inOut' })
    this.tweens.add({ targets: ghost, alpha: 1, duration: 150 })
    this.tweens.add({ targets: ghost, angle: { from: -14, to: 10 }, duration: 200, yoyo: true, ease: 'Sine.inOut' })
    await this.tween({ targets: ghost, y: -20, scale: size(680), duration: 360, ease: 'Back.out' })
    sfx.sting()
    const words = [0, 180].map((a) => this.text(0, a ? -400 : 400, 'GHOST PEPPER!', 116, '#ffd23f').setStroke('#7a0d12', 26).setAngle(a).setScale(0.2))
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
    for (const q of this.slices) { this.tweens.killTweensOf(q.img); q.img.setTint(0x3a2218) }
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
    this.verdict({ angle: null, color: 0xff9a2e, big: 'DRINK!', small: s.name, shade: 0.4, again: () => this.scene.restart() })
  }
}
