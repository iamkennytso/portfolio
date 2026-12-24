import { stats } from '../analytics'
import { paint } from '../art'
import { newRound, pick, type Round } from '../logic/unlucky'
import { buzz, sfx } from '../sound'
import { Stage } from '../stage'
import spots from '../croc-teeth.json'
import { t } from '../lang'

/** The pictures are rendered in Blender by art3d/; see the README. */
const PLATE_W = 1350
const HI = 1 / 1.5
const BITE = 10
const IMAGES = ['croc', 'croc-far', ...Array.from({ length: BITE }, (_, i) => `bite${i}`), 'chew0', 'chew1', 'chew2', 'wink']
const ATLASES = ['croc-teeth', 'croc-eyes']
export const CROC_ART = [...IMAGES.map((k) => `art/${k}.webp`), ...ATLASES.flatMap((k) => [`art/${k}.webp`, `art/${k}.json`])]

type Mood = 'calm' | 'unsure' | 'scared'

/** How far a touch is from the visible part of a tooth: a line from its root to its tip. */
function reach(i: number, x: number, y: number) {
  const [[ax, ay], , [bx, by]] = spots[i]
  const t = Math.max(0, Math.min(1, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)))
  return Math.hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay))
}

export class Croc extends Stage {
  round!: Round
  private scenery!: Phaser.GameObjects.Container
  private eyes!: Phaser.GameObjects.Image
  private flies!: Phaser.GameObjects.Particles.ParticleEmitter
  private mood: Mood = 'calm'
  private side = 'c'
  private locked = false

  constructor() { super('croc') }

  preload() {
    for (const k of IMAGES) this.load.image(k, `art/${k}.webp`)
    for (const k of ATLASES) this.load.atlas(k, `art/${k}.webp`, `art/${k}.json`)
  }

  create() {
    this.stage('croc')
    stats.played()
    this.locked = false
    this.mood = 'calm'
    this.side = 'c'
    this.round = newRound(spots.length)
    this.eyes = this.piece('croc-eyes', 'calm-c')
    this.scenery = this.add.container(0, 0, [this.add.image(0, 0, 'croc').setScale(HI), this.eyes])
    this.flies = this.add.particles(0, 0, 'dot', {
      x: { min: -650, max: 650 }, y: { min: -1050, max: 1050 }, lifespan: { min: 3500, max: 6500 }, frequency: 170, speed: { min: 8, max: 34 }, advance: 4000,
      scale: { start: 0.7, end: 0.1 }, alpha: { values: [0, 0.95, 0.3, 0.9, 0] }, tint: [0xfff0a0, 0xffd0f0, 0xb8ffe4], blendMode: 'ADD',
    })
    this.root.addAt([this.scenery, this.flies] as never, 0)
    this.relayout()

    this.input.on('pointerdown', (p: Phaser.Input.Pointer, over: unknown[]) => {
      if (this.locked || over.length) return
      const x = (p.x - this.root.x) / this.root.scale, y = (p.y - this.root.y) / this.root.scale
      const near = spots.map((_, i) => ({ i, d: reach(i, x, y) })).sort((a, b) => a.d - b.d)[0]
      if (near.d < 62) void this.push(near.i)
    })
    this.time.addEvent({ delay: 2600, loop: true, callback: () => { if (!this.locked && Math.random() < 0.75) this.blink() } })
  }

  /** A cut-out from the scene, put back exactly where it was cut from. */
  private piece(atlas: string, frame: string) {
    const { at } = this.textures.get(atlas).get(frame).customData as { at?: number[] }
    return this.add.image(at![0], at![1], atlas, frame).setScale(HI)
  }

  private face() { this.eyes.setFrame(`${this.mood}-${this.side}`) }

  private blink() {
    this.eyes.setFrame('shut')
    this.time.delayedCall(110, () => { if (!this.round.over) this.face() })
  }

  private async push(i: number) {
    const result = pick(this.round, i)
    if (result === 'ignored') return
    this.locked = true
    sfx.tooth(this.round.picked.size)
    buzz(15)

    const show = ['t' + i]
    if (this.round.picked.has(i - 1)) show.push('p' + (i - 1))
    if (this.round.picked.has(i + 1)) show.push('p' + i)
    for (const f of show) {
      if (!this.textures.get('croc-teeth').has(f)) continue
      const t = this.piece('croc-teeth', f).setAlpha(0)
      this.scenery.add(t)
      this.tweens.add({ targets: t, alpha: 1, duration: 70 })
    }
    // Pairs go over single teeth, whichever was pressed first.
    this.scenery.list.filter((o) => (o as Phaser.GameObjects.Image).frame?.name.startsWith('p')).forEach((o) => this.scenery.bringToTop(o))

    const x = spots[i][2][0]
    this.side = x < -70 ? 'l' : x > 70 ? 'r' : 'c'
    if (result === 'bad') { await this.bite(); return }
    const left = 1 - this.round.picked.size / spots.length
    this.mood = left > 0.66 ? 'calm' : left > 0.36 ? 'unsure' : 'scared'
    this.face()
    if (this.mood === 'scared') { sfx.creak(); this.tweens.add({ targets: this.scenery, x: 3, duration: 40, yoyo: true, repeat: 5, onComplete: () => this.scenery.setX(0) }) }
    await this.wait(130)
    this.locked = false
  }

  private async bite() {
    this.lossBegins()
    paint(this, 'dusk', 500, 500, (c) => { const g = c.createRadialGradient(250, 250, 70, 250, 250, 330); g.addColorStop(0, 'rgba(2,4,16,0)'); g.addColorStop(0.6, 'rgba(2,4,16,.72)'); g.addColorStop(1, 'rgba(2,4,16,.96)'); c.fillStyle = g; c.fillRect(0, 0, 500, 500) })
    paint(this, 'ripple', 256, 128, (c) => { c.strokeStyle = '#fff'; for (const [w, a] of [[14, 0.12], [7, 0.3], [2.5, 0.9]]) { c.globalAlpha = a; c.lineWidth = w; c.beginPath(); c.ellipse(128, 64, 116, 54, 0, 0, Math.PI * 2); c.stroke() } })
    paint(this, 'glint', 80, 80, (c) => { c.fillStyle = '#fff'; c.beginPath(); for (let k = 0; k < 8; k++) { const r = k % 2 ? 6 : 39, a = (k * Math.PI) / 4; c.lineTo(40 + r * Math.cos(a), 40 + r * Math.sin(a)) } c.fill() })
    const wide = Math.max(this.halfW, this.halfH) * 2.1

    // A held breath: his eyes pop and quiver, the pond goes dark, and a heart thumps twice.
    this.eyes.setFrame('wide')
    sfx.dread()
    buzz([40, 340, 60])
    const dusk = this.add.image(0, 0, 'dusk').setDisplaySize(wide, wide).setAlpha(0)
    this.root.addAt(dusk, 1)
    this.tweens.add({ targets: dusk, alpha: 1, duration: 700 })
    this.tweens.add({ targets: this.eyes, x: this.eyes.x + 3, duration: 32, yoyo: true, repeat: -1 })
    for (const to of [1.05, 1.1]) {
      sfx.heart()
      await this.tween({ targets: this.scenery, scale: to + 0.035, duration: 110, ease: 'Quad.out' })
      await this.tween({ targets: this.scenery, scale: to, duration: 260, ease: 'Sine.inOut' })
    }

    // Everything he does from here is a run of pictures, in a box that can be squashed and stretched.
    const film = this.add.image(0, 0, 'bite0'), shot = this.add.container(0, 0, [film])
    this.root.addAt(shot, 1)
    const show = (k: string) => film.setTexture(k).setScale(PLATE_W / film.width)
    this.tweens.killTweensOf(this.eyes)
    this.scenery.setVisible(false)
    for (let k = 0; k < 4; k++) { show('bite' + k); await this.wait(k < 3 ? 45 : 40) }

    // CHOMP.
    show('bite4')
    this.tweens.killTweensOf(dusk)
    dusk.destroy()
    sfx.chomp()
    sfx.splash()
    buzz(350)
    this.cameras.main.shake(320, 0.018)
    this.cameras.main.flash(90, 235, 255, 225)
    this.splash()
    const word = this.text(0, -20, t('CHOMP!'), 230, '#fff27a').setStroke('#c2185b', 34).setAngle(-16).setScale(0.3)
    this.root.add(word)
    this.tweens.chain({ targets: word, tweens: [{ scale: 1.12, angle: -5, duration: 170, ease: 'Back.out' }, { scale: 1, angle: -8, duration: 110 }, { y: -330, scale: 0.8, alpha: 0, delay: 130, duration: 200, ease: 'Cubic.in' }] })
    await this.tween({ targets: shot, scaleX: 1.07, scaleY: 0.93, duration: 60, yoyo: true, ease: 'Quad.out' })

    // Chewing it over, one cheek then the other.
    for (const k of ['chew0', 'chew1', 'chew0']) {
      show(k)
      await this.tween({ targets: shot, scaleY: 1.018, duration: 80 })
      show('chew2')
      sfx.munch()
      buzz(15)
      await this.tween({ targets: shot, scaleY: 0.988, duration: 80 })
    }
    sfx.gulp()
    await this.tween({ targets: shot, scaleX: 0.975, scaleY: 1.045, duration: 110, ease: 'Sine.out' })
    this.tweens.add({ targets: shot, scaleX: 1, scaleY: 1, duration: 420, ease: 'Elastic.out' })
    await this.wait(110)

    // Very pleased with himself: a peek, a gleaming tooth, and a wink.
    show('bite8')
    await this.wait(70)
    show('bite9')
    await this.wait(130)
    const gleam = this.add.image(-158, 300, 'glint').setBlendMode('ADD').setScale(0)
    this.root.add(gleam)
    sfx.glint()
    this.tweens.add({ targets: gleam, scale: 1.5, angle: 90, duration: 190, yoyo: true, ease: 'Sine.out', onComplete: () => gleam.destroy() })
    await this.wait(190)
    show('wink')
    this.tweens.add({ targets: shot, scale: 1.02, duration: 90, yoyo: true })
    await this.wait(280)
    show('bite9')
    await this.lossOver()
    this.verdict({ angle: null, color: 0xff8fc0, big: t('YOU LOSE!'), small: t('He got you'), shade: 0.42, again: () => this.scene.restart() })
  }

  /** What the snap does to the pond: streaks, rings, flying water, and the fireflies bolt. */
  private splash() {
    const streaks = this.add.graphics()
    for (let i = 0; i < 30; i++) {
      const a = ((i + Math.random() * 0.7) / 30) * Math.PI * 2, from = 420 + Math.random() * 190, w = 0.012 + Math.random() * 0.016
      streaks.fillStyle(0xffffff, 0.8).fillTriangle(Math.cos(a) * from, Math.sin(a) * from, Math.cos(a - w) * 1700, Math.sin(a - w) * 1700, Math.cos(a + w) * 1700, Math.sin(a + w) * 1700)
    }
    this.root.add(streaks)
    this.tweens.add({ targets: streaks, alpha: 0, scale: 1.35, duration: 260, onComplete: () => streaks.destroy() })
    // Out on the open water, clear of him; a folded phone shows them, a square screen has no room.
    for (const [x, y, wait] of [[-230, 800, 0], [270, 900, 130], [-230, 800, 260], [120, -720, 60], [-330, -840, 200]]) {
      const ring = this.add.image(x, y, 'ripple').setTint(0x9fefff).setBlendMode('ADD').setAlpha(0).setScale(0.3)
      this.root.addAt(ring, 2)
      this.tweens.add({ targets: ring, scale: 2.6, alpha: { from: 0.75, to: 0 }, delay: wait, duration: 1000, ease: 'Quad.out', onComplete: () => ring.destroy() })
    }
    for (const side of [-1, 1]) {
      const drops = this.add.particles(side * 470, 260, 'dot', { angle: side < 0 ? { min: 205, max: 285 } : { min: 255, max: 335 }, speed: { min: 350, max: 1150 }, gravityY: 2300, lifespan: 900, scale: { min: 0.25, max: 0.95 }, alpha: { start: 1, end: 0.3 }, tint: [0xd8fbff, 0x8fe6ff, 0xffffff], emitting: false })
      this.root.add(drops)
      drops.explode(38)
    }
    this.flies.forEachAlive((p) => { const d = Math.hypot(p.x, p.y) || 1; p.velocityX += (p.x / d) * 900; p.velocityY += (p.y / d) * 900 }, this)
  }
}
