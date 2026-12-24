import { stats } from '../analytics'
import { paint } from '../art'
import { newRound, pace, pick, shuffled, type Round } from '../logic/unlucky'
import { buzz, sfx } from '../sound'
import { Stage } from '../stage'
import spots from '../sushi-spots.json'
import { food, t } from '../lang'
import { type Food } from '../lang/food'

const KINDS = spots.kinds
const IMAGES = ['sushi', 'sushi-far', 'goo', 'cat-happy', 'cat-peek', 'cat-shock', ...KINDS.flatMap((k) => ['sleep', 'yum', 'evil'].map((m) => `bit-${k}-${m}`))]
export const SUSHI_ART = IMAGES.map((k) => `art/${k}.webp`)

interface Bit { img: Phaser.GameObjects.Image; kind: string; x: number; y: number }

export class Sushi extends Stage {
  round!: Round
  bits: Bit[] = []
  private cat!: Phaser.GameObjects.Image
  private locked = false

  constructor() { super('sushi') }

  preload() { for (const k of IMAGES) this.load.image(k, `art/${k}.webp`) }

  create() {
    this.stage('sushi')
    stats.played()
    this.locked = false
    this.round = newRound(spots.at.length)
    this.cat = this.add.image(spots.cat[0], spots.cat[1], 'cat-happy').setScale(1 / 1.5)
    this.root.add(this.cat)

    const kinds = shuffled(KINDS)
    this.bits = spots.at.map(([x, y], i) => ({ img: this.add.image(x, y, `bit-${kinds[i]}-sleep`), kind: kinds[i], x, y }))
    // Nearest the front goes on top.
    for (const b of [...this.bits].sort((p, q) => p.y - q.y)) {
      this.fit(b)
      this.root.add(b.img)
      const s = b.img.scale
      this.tweens.add({ targets: b.img, scaleY: s * 1.03, scaleX: s * 0.985, duration: 1100 + Math.random() * 500, delay: Math.random() * 900, yoyo: true, repeat: -1, ease: 'Sine.inOut' })
    }

    paint(this, 'petal', 30, 20, (c) => { c.beginPath(); c.moveTo(2, 10); c.quadraticCurveTo(10, -4, 27, 6); c.lineTo(23, 10); c.lineTo(27, 14); c.quadraticCurveTo(10, 24, 2, 10); c.fillStyle = '#ffc9dc'; c.fill() })
    this.root.add(this.add.particles(0, 0, 'petal', {
      x: { min: -900, max: 600 }, y: -1150, lifespan: 13000, frequency: 520, speedY: { min: 120, max: 210 }, speedX: { min: 15, max: 70 }, advance: 13000,
      rotate: { start: 0, end: 540 }, scaleX: { min: 0.35, max: 0.75 }, scaleY: { min: 0.35, max: 0.75 }, alpha: 0.95,
    }))
    this.relayout()

    this.input.on('pointerdown', (p: Phaser.Input.Pointer, over: unknown[]) => {
      if (this.locked || over.length) return
      const x = (p.x - this.root.x) / this.root.scale, y = (p.y - this.root.y) / this.root.scale
      const near = this.bits.map((b, i) => ({ i, d: Math.hypot(b.x - x, b.y - y) })).filter((n) => !this.round.picked.has(n.i)).sort((a, b) => a.d - b.d)[0]
      if (near && near.d < 92) void this.eat(near.i)
    })
  }

  private fit(b: Bit) { b.img.setScale(spots.size / b.img.width) }
  private wear(b: Bit, mood: string) { const w = b.img.displayWidth; b.img.setTexture(`bit-${b.kind}-${mood}`); b.img.setScale(w / b.img.width) }

  private async eat(i: number) {
    const result = pick(this.round, i), b = this.bits[i]
    if (result === 'ignored') return
    this.locked = true
    this.tweens.killTweensOf(b.img)
    this.fit(b)
    this.root.bringToTop(b.img)
    this.cat.setTexture('cat-peek')
    sfx.tap()
    buzz(15)
    if (result === 'bad') { await this.wasabi(b); return }

    const slow = pace(this.round)
    this.wear(b, 'yum')
    await this.tween({ targets: b.img, y: b.y - 46, scale: b.img.scale * 1.32, duration: 190 * slow, ease: 'Back.out' })
    await this.wait(260 * slow)
    // Three bites and gone.
    const s = b.img.scale
    for (const k of [0.8, 0.52, 0]) {
      sfx.munch()
      buzz(12)
      this.crumbs(b.x, b.y - 46)
      await this.tween({ targets: b.img, scale: s * k, angle: k ? (k > 0.6 ? -9 : 9) : 0, duration: 95 * slow })
    }
    b.img.setVisible(false)
    this.cat.setTexture('cat-happy')
    this.locked = false
  }

  private crumbs(x: number, y: number) {
    const p = this.add.particles(x, y, 'dot', { speed: { min: 60, max: 240 }, gravityY: 500, lifespan: 480, scale: { start: 0.34, end: 0.1 }, tint: [0xfff6e0, 0xff9a62, 0xffffff], emitting: false })
    this.root.add(p)
    p.explode(9)
    this.time.delayedCall(600, () => p.destroy())
  }

  private async wasabi(b: Bit) {
    this.lossBegins()
    const dark = this.add.rectangle(0, 0, 4000, 4000, 0x1a0612, 0.66).setAlpha(0)
    this.root.add(dark)
    this.root.bringToTop(b.img)
    this.tweens.add({ targets: dark, alpha: 1, duration: 450 })
    // It looks like any other at first.
    await this.tween({ targets: b.img, x: 0, y: 0, displayWidth: 640, displayHeight: 640, duration: 450, ease: 'Cubic.inOut' })
    await this.wait(200)
    this.wear(b, 'yum')
    sfx.flip()
    await this.wait(270)
    sfx.dread()
    buzz([30, 70, 30, 70, 30, 70, 30])
    b.img.setTint(0xdfffb0)
    await this.tween({ targets: b.img, x: 12, duration: 38, yoyo: true, repeat: 4 })
    b.img.clearTint()
    this.wear(b, 'evil')
    b.img.setScale(b.img.scale * 1.12)
    this.cat.setTexture('cat-shock')
    sfx.sting()
    buzz(120)
    this.cameras.main.flash(160, 170, 255, 60)
    const word = this.text(0, 330, t('WASABI!'), 190, '#d8ff6a').setStroke('#1f5a1a', 30).setAngle(-5).setScale(0.2)
    this.root.add(word)
    this.tweens.add({ targets: word, scale: 1, duration: 260, ease: 'Back.out' })
    this.tweens.add({ targets: b.img, angle: { from: -4, to: 4 }, duration: 70, yoyo: true, repeat: 7 })
    await this.wait(780)
    const goo = this.add.image(0, 0, 'goo').setScale(0.1).setAngle(-30)
    this.root.add(goo)
    sfx.splat()
    buzz(350)
    this.cameras.main.shake(320, 0.016)
    await this.tween({ targets: goo, scale: 2.05, angle: 0, duration: 210, ease: 'Quad.out' })
    word.destroy()
    this.tweens.add({ targets: goo, scale: 2.15, y: 24, duration: 1600, ease: 'Sine.out' })
    await this.lossOver()
    this.verdict({ angle: null, color: 0xd8ff6a, big: t('YOU LOSE!'), small: food(`sushi-${b.kind}` as Food), shade: 0.4, again: () => this.scene.restart() })
  }
}
