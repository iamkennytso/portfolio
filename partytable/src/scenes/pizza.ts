import * as Phaser from 'phaser'
import { stats } from '../analytics'
import { paint } from '../art'
import { crawl } from '../logic/pizza'
import { newRound, pick, type Round } from '../logic/unlucky'
import spots from '../pizza-spots.json'
import { buzz, sfx } from '../sound'
import { Stage } from '../stage'
import { food, t } from '../lang'
import { type Food } from '../lang/food'

const SLICES = Object.entries(spots.slices).map(([key, s]) => ({ key: `pizza-${key}`, ...s }))
const EXTRAS = ['pizza-table', 'pizza-table-far', 'sardine-smug', 'sardine-puff', 'sardine-blow']
export const PIZZA_ART = [...SLICES.map((s) => s.key), ...EXTRAS].map((k) => `art/${k}.webp`)

/** How big the sardine is, and where the cheese it comes up through sits. */
const FISH = 650, HOLE = 130, LIP = HOLE + 20

interface Slice { img: Phaser.GameObjects.Image; key: string; x: number; y: number; heart: number[]; angle: number }

export class PizzaRoulette extends Stage {
  round!: Round
  slices: Slice[] = []
  private locked = false

  constructor() { super('pizza') }

  preload() { for (const k of [...SLICES.map((s) => s.key), ...EXTRAS]) this.load.image(k, `art/${k}.webp`) }

  create() {
    this.stage('pizza-table')
    stats.played()
    this.locked = false
    this.round = newRound(SLICES.length)
    this.slices = SLICES.map(({ key, at: [x, y], heart }) => {
      const angle = Math.atan2(heart[1], heart[0])
      const img = this.add.image(x, y, key).setScale(spots.scale)
      this.root.add(img)
      return { img, key, x, y, heart, angle }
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

  /** A sardine was hiding under the cheese. It pops its head up through it and stinks out the whole table. */
  private async lose(s: Slice) {
    this.lossBegins()
    this.paintStink()
    const dark = this.add.rectangle(0, 0, 4000, 4000, 0x0b1808, 0.66).setAlpha(0)
    this.root.add(dark)
    this.root.bringToTop(s.img)
    this.tweens.add({ targets: dark, alpha: 1, duration: 300 })
    // Slid so that the meat of the slice is where the fish will come up.
    const big = 1.7, x = (s.x - s.heart[0]) * big, y = HOLE + (s.y - s.heart[1]) * big
    await this.tween({ targets: s.img, x, y, scale: spots.scale * big, duration: 360, ease: 'Cubic.inOut' })

    // It starts to sweat, and the cheese bulges.
    const sweat = this.add.particles(0, HOLE - 70, 'sardine-sweat', { x: { min: -200, max: 200 }, y: { min: -80, max: 60 }, speedX: { min: -140, max: 140 }, speedY: { min: -260, max: -90 }, gravityY: 900, lifespan: 520, frequency: 45, scale: { start: 1, end: 0.6 } })
    const dome = this.add.image(0, HOLE + 40, 'sardine-dome').setOrigin(0.5, 0.85).setScale(0.1)
    this.root.add([dome, sweat])
    sfx.dread()
    buzz([30, 60, 30, 60, 30, 60, 30])
    this.tweens.add({ targets: s.img, x: x + 11, duration: 40, yoyo: true, repeat: 5 })
    await this.tween({ targets: dome, scale: 0.55, duration: 190, ease: 'Back.out' })
    await this.tween({ targets: dome, scaleX: 1.05, scaleY: 0.9, duration: 170, ease: 'Back.out' })
    await this.tween({ targets: dome, scaleX: 1.05, scaleY: 1.18, duration: 140, ease: 'Cubic.in' })
    sweat.stop()
    dome.destroy()

    // Up it pops.
    const hole = this.add.image(0, HOLE, 'sardine-hole'), lip = this.add.image(0, HOLE, 'sardine-lip')
    const fish = this.add.image(0, LIP + FISH / 2, 'sardine-smug')
    const size = (px: number) => px / fish.width
    fish.setScale(size(FISH))
    // Whatever is still below the cheese is not seen.
    const trim = () => fish.setCrop(0, 0, fish.width, fish.height * Phaser.Math.Clamp((LIP - fish.y) / fish.displayHeight + 0.5, 0, 1))
    trim()
    this.root.add([hole, fish, lip])
    const bits = this.add.particles(0, HOLE, 'dot', { speed: { min: 250, max: 750 }, angle: { min: 200, max: 340 }, gravityY: 1500, lifespan: 600, scale: { start: 1.1, end: 0.4 }, tint: [0xffd45a, 0xffe9a0, 0xd9402c], emitting: false })
    this.root.add(bits)
    bits.explode(26)
    sfx.splat()
    buzz(120)
    this.cameras.main.shake(180, 0.01)
    await this.tween({ targets: fish, y: LIP - FISH * 0.24, duration: 300, ease: 'Back.out', onUpdate: trim })
    const home = fish.y
    sfx.sting()
    const words = [0, 180].map((a) => this.text(0, a ? -400 : 400, t('SARDINE!'), 150, '#dff6ff').setStroke('#17486b', 30).setAngle(a).setScale(0.2))
    this.root.add(words)
    this.tweens.add({ targets: words, scale: 1, duration: 200, ease: 'Back.out' })
    const sway = this.tweens.add({ targets: fish, angle: { from: -6, to: 6 }, duration: 160, yoyo: true, repeat: -1, ease: 'Sine.inOut' })
    await this.wait(330)

    // A deep breath in...
    sway.remove()
    fish.setTexture('sardine-puff').setAngle(0)
    trim()
    sfx.inhale()
    await this.tween({ targets: fish, scaleX: size(FISH * 1.14), scaleY: size(FISH * 1.04), duration: 260, ease: 'Cubic.out', onUpdate: trim })

    // ...and out it all comes.
    fish.setTexture('sardine-blow').setScale(size(FISH * 1.1))
    trim()
    const mouth = home + FISH * 0.09
    sfx.fire()
    sfx.miss()
    buzz(450)
    this.cameras.main.shake(500, 0.012)
    const gas = this.add.particles(0, mouth, 'sardine-stink', { speed: { min: 300, max: 1500 }, lifespan: { min: 350, max: 650 }, frequency: 14, quantity: 3, scale: { start: 0.3, end: 3.6 }, alpha: { start: 0.95, end: 0 }, tint: [0xb4e83e, 0x80c022, 0x5a9416] })
    const murk = this.add.rectangle(0, 0, 4000, 4000, 0x3f7010, 0.3).setAlpha(0)
    // Fat clouds rolling out to every corner, where they stay.
    const clouds = Array.from({ length: 34 }, (_, i) => {
      const a = i * 2.4, r = Math.sqrt((i + 1) / 34)
      const c = this.add.image(0, mouth, 'sardine-stink').setScale(0.4).setAlpha(0).setTint([0x78b81c, 0x5f9a14, 0x93cc2a][i % 3])
      const tx = Math.cos(a) * r * (this.halfW + 40), ty = Math.sin(a) * r * (this.halfH + 40)
      this.tweens.add({ targets: c, x: tx, y: ty, scale: 2.4 + (i % 4) * 0.45, alpha: 0.5, duration: 420 + r * 260, delay: i * 4, ease: 'Cubic.out' })
      this.tweens.add({ targets: c, angle: i % 2 ? 40 : -40, x: tx * 1.1, duration: 2200, delay: 700 + i * 8, yoyo: true, repeat: -1, ease: 'Sine.inOut' })
      return c
    })
    this.root.add([murk, ...clouds, gas])
    this.tweens.add({ targets: murk, alpha: 0.8, duration: 400 })
    // The rest of the pizza cannot take it.
    const others = this.slices.filter((q) => q !== s)
    others.forEach((q, i) => {
      this.tweens.killTweensOf(q.img)
      this.root.moveAbove<Phaser.GameObjects.GameObject>(q.img, murk)      // Seen under the clouds rather than lost in the dark.
      this.tweens.add({ targets: q.img, angle: i % 2 ? 17 : -17, scaleX: spots.scale * 0.92, scaleY: spots.scale * 0.76, x: q.x * 1.08, y: q.y * 1.08 + 26, duration: 520, delay: 100 + i * 35, ease: 'Back.out' })
    })
    this.tweens.addCounter({ from: 0, to: 1, duration: 500, delay: 100, onUpdate: (t) => { const v = t.getValue() ?? 0; for (const q of others) q.img.setTint(Phaser.Display.Color.GetColor(255 - 130 * v, 255 - 20 * v, 255 - 200 * v)) } })
    await this.wait(480)

    // Pleased with itself, while the flies arrive.
    gas.stop()
    words.forEach((t) => t.destroy())
    // The worst of it clears enough to see what it did to everyone else.
    this.tweens.add({ targets: clouds, alpha: 0.07, duration: 350 })
    for (const q of others) this.root.bringToTop(q.img)
    for (const o of [s.img, hole, fish, lip]) this.root.bringToTop(o)
    fish.setTexture('sardine-smug').setScale(size(FISH))
    trim()
    this.tweens.add({ targets: fish, y: home - 16, angle: { from: -5, to: 5 }, duration: 600, yoyo: true, repeat: -1, ease: 'Sine.inOut', onUpdate: trim })
    const whiffs = this.add.particles(0, 0, 'sardine-whiff', { x: { min: -450, max: 450 }, y: { min: -250, max: 450 }, speedY: { min: -130, max: -70 }, lifespan: 1400, frequency: 90, scale: { min: 0.6, max: 1.1 }, alpha: { start: 0.9, end: 0 } })
    this.root.add(whiffs)
    for (let i = 0; i < 11; i++) {
      const fly = this.add.image(0, 0, 'sardine-fly').setScale(0.55 + (i % 3) * 0.1)
      this.root.add(fly)
      const rx = 250 + (i % 4) * 62, ry = 210 + (i % 3) * 90, turn = (i % 2 ? 1 : -1) * (1.1 + (i % 5) * 0.2)
      this.tweens.addCounter({
        from: 0, to: Math.PI * 2, duration: 2000 / Math.abs(turn), repeat: -1,
        onUpdate: (t) => {
          const a = (t.getValue() ?? 0) * Math.sign(turn) + i * 1.9
          fly.setPosition(Math.cos(a) * rx + Math.sin(a * 5) * 30, Math.sin(a) * ry + Math.cos(a * 4) * 34).setFlipX(Math.sin(a) * turn > 0)
          fly.scaleY = Math.abs(fly.scaleX) * (1 + 0.16 * Math.sin(a * 23))
        },
      })
    }
    await this.lossOver()
    this.verdict({ angle: null, color: 0xb6ea3a, big: t('YOU LOSE!'), small: food(s.key as Food), shade: 0.62, again: () => this.scene.restart() })
  }

  /** The things in the sardine's cutscene that move or squash, so are painted rather than rendered. */
  private paintStink() {
    const oval = (c: CanvasRenderingContext2D, x: number, y: number, rx: number, ry: number, fill: string | CanvasGradient, from = 0, to = Math.PI * 2) => { c.beginPath(); c.ellipse(x, y, rx, ry, 0, from, to); c.fillStyle = fill; c.fill() }
    const shade = (c: CanvasRenderingContext2D, y0: number, y1: number) => { const g = c.createLinearGradient(0, y0, 0, y1); g.addColorStop(0, '#fff0a8'); g.addColorStop(0.55, '#ffcf4a'); g.addColorStop(1, '#e08a1e'); return g }
    paint(this, 'sardine-stink', 128, 128, (c) => {
      // A lumpy puff, soft at the edges.
      for (const [x, y, r] of [[64, 64, 46], [36, 58, 30], [90, 52, 32], [80, 88, 30], [46, 88, 28], [62, 36, 30]]) {
        const g = c.createRadialGradient(x, y, 0, x, y, r)
        g.addColorStop(0, 'rgba(255,255,255,.9)'); g.addColorStop(0.65, 'rgba(255,255,255,.55)'); g.addColorStop(1, 'rgba(255,255,255,0)')
        oval(c, x, y, r, r, g)
      }
    })
    paint(this, 'sardine-sweat', 30, 42, (c) => {
      c.beginPath(); c.moveTo(15, 2); c.bezierCurveTo(21, 14, 28, 20, 28, 28); c.arc(15, 28, 13, 0, Math.PI); c.bezierCurveTo(2, 20, 9, 14, 15, 2)
      c.fillStyle = '#8fdcff'; c.fill(); oval(c, 10, 27, 4, 7, '#ffffff')
    })
    // An edge that runs unevenly round an oval, so the cheese looks torn and gooey rather than cut out.
    const lumpy = (c: CanvasRenderingContext2D, x: number, y: number, rx: number, ry: number, from: number, to: number, move = true) => {
      for (let i = 0; i <= 60; i++) {
        const a = from + ((to - from) * i) / 60, k = 1 + 0.07 * Math.sin(a * 7 + 1) + 0.04 * Math.sin(a * 13)
        const px = x + Math.cos(a) * rx * k, py = y + Math.sin(a) * ry * k
        if (i || !move) c.lineTo(px, py)
        else c.moveTo(px, py)
      }
    }
    const goo = (c: CanvasRenderingContext2D, fill: string | CanvasGradient) => { c.closePath(); c.lineWidth = 7; c.lineJoin = 'round'; c.strokeStyle = '#c9741a'; c.stroke(); c.fillStyle = fill; c.fill() }
    const drip = (c: CanvasRenderingContext2D, x: number, y: number, r: number, long: number) => {
      c.beginPath(); c.roundRect(x - r, y - 8, r * 2, long + 8, r); c.fillStyle = '#eda128'; c.fill()
      oval(c, x - r * 0.35, y + long - r, r * 0.25, r * 0.5, '#fff0a8')
    }
    paint(this, 'sardine-dome', 340, 220, (c) => {
      c.beginPath(); lumpy(c, 170, 180, 150, 24, 0, Math.PI); lumpy(c, 170, 180, 128, 150, Math.PI, Math.PI * 2, false)
      goo(c, shade(c, 40, 200))
      for (const [x, y, rx, ry] of [[205, 80, 24, 17], [108, 140, 27, 19], [232, 150, 22, 16]]) { oval(c, x, y, rx, ry, '#a8240f'); oval(c, x, y - 2, rx - 5, ry - 5, '#cf3a22') }
      for (const [x, y, r] of [[150, 165, 10], [190, 130, 7], [130, 82, 6]]) oval(c, x, y, r, r * 0.7, 'rgba(176,92,16,.55)')
      oval(c, 120, 78, 30, 15, 'rgba(255,255,255,.7)')
      drip(c, 66, 186, 11, 20); drip(c, 252, 190, 13, 14)
    })
    paint(this, 'sardine-hole', 460, 220, (c) => {
      c.beginPath(); lumpy(c, 230, 90, 170, 62, 0, Math.PI * 2)
      goo(c, shade(c, 30, 160))
      oval(c, 230, 90, 138, 42, '#8f2414')
      oval(c, 230, 97, 122, 31, '#4a0d08')
    })
    paint(this, 'sardine-lip', 460, 220, (c) => {
      // Only the near half of the rim, which hides where the fish is cut off.
      drip(c, 120, 128, 13, 34); drip(c, 196, 146, 11, 26); drip(c, 312, 142, 15, 38)
      c.beginPath()
      lumpy(c, 230, 90, 170, 62, 0, Math.PI)
      c.ellipse(230, 90, 136, 15, 0, Math.PI, 0, true)
      goo(c, shade(c, 90, 158))
      for (const [x, y] of [[150, 124], [270, 136], [340, 116]]) oval(c, x, y, 9, 5, 'rgba(176,92,16,.5)')
      oval(c, 180, 128, 36, 7, 'rgba(255,255,255,.55)')
    })
    paint(this, 'sardine-fly', 90, 80, (c) => {
      for (const k of [-1, 1]) { c.save(); c.translate(45 + k * 20, 24); c.rotate(k * 0.7); oval(c, 0, 0, 13, 23, 'rgba(225,245,255,.85)'); c.strokeStyle = '#5a7a90'; c.lineWidth = 2; c.stroke(); c.restore() }
      oval(c, 45, 48, 23, 22, '#2a2233'); oval(c, 37, 38, 9, 5, 'rgba(255,255,255,.3)')
      for (const k of [-1, 1]) { oval(c, 45 + k * 10, 45, 10, 11, '#ffffff'); oval(c, 45 + k * 8, 47, 4.5, 5.5, '#1a0b1c'); oval(c, 45 + k * 6.5, 44.5, 1.6, 1.8, '#ffffff') }
      c.strokeStyle = '#ffffff'; c.lineWidth = 2.5; c.lineCap = 'round'; c.beginPath(); c.arc(45, 59, 6, 0.3, Math.PI - 0.3); c.stroke()
    })
    paint(this, 'sardine-whiff', 40, 110, (c) => {
      c.lineCap = 'round'
      for (const [colour, w] of [['#3f6b10', 14], ['#c6f04a', 8]] as const) {
        c.strokeStyle = colour; c.lineWidth = w; c.beginPath(); c.moveTo(20, 102)
        c.bezierCurveTo(-2, 82, 42, 64, 20, 46); c.bezierCurveTo(2, 30, 36, 24, 22, 8); c.stroke()
      }
    })
  }
}
