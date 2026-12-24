import * as Phaser from 'phaser'
import { stats } from '../analytics'
import { paint } from '../art'
import { at, CLOSE, licks, losers, newRun, say, scoreAt, sniffing, type Run, type Score } from '../logic/puppy'
import { buzz, sfx } from '../sound'
import { Stage } from '../stage'
import { PLAYERS, css } from '../table'
import { lost, t } from '../lang'

const FRAMES = ['wait', 'wiggle0', 'wiggle1', 'run0', 'run1', 'skid', 'eat', 'lick', 'sleep']
const SNACKS = ['burger', 'pancakes', 'cupcake', 'drumstick']
const IMAGES = ['table', 'table-far', 'plate', 'dome', 'tongue', ...FRAMES, ...SNACKS].map((k) => `puppy-${k}`)
export const PUPPY_ART = IMAGES.map((k) => `art/${k}.webp`)
/** Design sizes of the pictures, across. */
const DOG = 455, SNACK = 232, PLATE = 280, DOME = 292
const INK = '#1b1020'

type State = 'ask' | 'ready' | 'wiggle' | 'run' | 'shown' | 'over'

export class HungryPuppy extends Stage {
  state: State = 'ask'
  run!: Run
  clock = 0
  scores: Score[] = []
  turn = 0
  private players = 0
  /** How far down the run the puppy is drawn (0 to 1), and how far it has pounced from there onto the snack. */
  private pos = { at: 0, hop: 0 }
  private snackAt = 0
  private stride = 0
  private dog!: Phaser.GameObjects.Image
  private shadow!: Phaser.GameObjects.Ellipse
  private dish!: Phaser.GameObjects.Image
  private snack!: Phaser.GameObjects.Image
  private dome!: Phaser.GameObjects.Image
  private domeIn = { size: 1 }
  private snackIn = { size: 1 }
  private banner!: Phaser.GameObjects.Text
  private result: Phaser.GameObjects.Container | null = null
  private measure!: Phaser.GameObjects.Graphics
  private ghost!: Phaser.GameObjects.Image
  private tappedAt = 0
  private chips: { box: Phaser.GameObjects.Container; g: Phaser.GameObjects.Graphics; words: Phaser.GameObjects.Text }[] = []
  private dust!: Phaser.GameObjects.Particles.ParticleEmitter

  constructor() { super('puppy') }

  preload() { for (const k of IMAGES) this.load.image(k, `art/${k}.webp`) }

  create(data: { players?: number }) {
    this.stage('puppy-table')
    this.state = 'ask'
    this.scores = []
    this.chips = []
    this.turn = 0
    this.result = null
    this.pos = { at: 0, hop: 0 }
    this.domeIn = { size: 1 }
    this.snackIn = { size: 1 }
    this.snackAt = Math.floor(Math.random() * SNACKS.length)

    this.measure = this.add.graphics()
    this.shadow = this.add.ellipse(0, 0, 250, 140, 0x123a30, 0.22)
    this.dish = this.add.image(0, 0, 'puppy-plate')
    this.snack = this.add.image(0, 0, 'puppy-' + SNACKS[this.snackAt])
    this.ghost = this.add.image(0, 0, 'puppy-wait').setVisible(false).setAlpha(0.38)
    this.dust = this.add.particles(0, 0, 'dot', { speed: { min: 30, max: 130 }, lifespan: 420, scale: { start: 0.9, end: 0.2 }, alpha: { start: 0.7, end: 0 }, tint: 0xfff4dc, emitting: false })
    this.dog = this.add.image(0, 0, 'puppy-wait')
    this.dome = this.add.image(0, 0, 'puppy-dome').setVisible(false)
    this.banner = this.text(0, 0, '', 58).setStroke(INK, 14)
    this.root.add([this.measure, this.shadow, this.dish, this.snack, this.ghost, this.dust, this.dog, this.dome, this.banner])
    this.relayout()

    this.input.on('pointerdown', (_p: Phaser.Input.Pointer, over: unknown[]) => {
      if (over.length) return
      if (this.state === 'ready') this.letGo()
      else if (this.state === 'run') void this.slam()
    })

    void (async () => {
      this.players = data.players ?? await this.askPlayers(0xffc93d)
      stats.played(this.players)
      this.chips = Array.from({ length: this.players }, () => {
        const g = this.add.graphics(), words = this.text(0, 0, '', 46, INK)
        const box = this.add.container(0, 0, [g, words])
        this.root.add(box)
        return { box, g, words }
      })
      this.ready()
      this.arrange()
    })()
  }

  /** Where things go on this shape of screen: size, the puppy's start and stop, and the plate. */
  private spots() {
    const s = Phaser.Math.Clamp(this.halfH / 620, 0.8, 1)
    const startY = Math.max(-this.halfH + 215 * s, -560), snackY = Math.min(this.halfH - 80 - 130 * s, 520)
    return { s, startY, snackY, endY: snackY - 218 * s }
  }

  protected arrange() {
    this.chips.forEach((c, i) => c.box.setPosition((i - (this.players - 1) / 2) * 108, -this.halfH + 54))
    this.drawChips()
    this.fitBanner()
    this.place()
    this.drawMeasure()
  }

  private place() {
    const { s, startY, endY, snackY } = this.spots()
    const y = Phaser.Math.Linear(Phaser.Math.Linear(startY, endY, this.pos.at), snackY - 70 * s, this.pos.hop)
    this.dish.setPosition(0, snackY + 8).setScale((PLATE * s) / this.dish.width)
    this.snack.setPosition(0, snackY - 12 * s).setScale((SNACK * s * this.snackIn.size) / this.snack.width)
    this.dome.setPosition(0, snackY - 10 * s).setScale((DOME * s * this.domeIn.size) / this.dome.width)
    if (this.state === 'over') return
    const k = (DOG * s) / this.dog.width
    this.dog.setPosition(0, y).setScale(k)
    this.shadow.setPosition(0, y + 40 * s).setScale(s)
    this.ghost.setPosition(0, Phaser.Math.Linear(startY, endY, this.tappedAt)).setScale((DOG * s) / this.ghost.width)
  }

  update(time: number, delta: number) {
    if (!this.dog) return
    if (this.state === 'wiggle') {
      this.dog.setTexture(`puppy-wiggle${Math.floor(time / 130) % 2}`)
    } else if (this.state === 'run') {
      this.clock += Math.min(delta, 50) / 1000
      const before = this.pos.at
      this.pos.at = at(this.run, this.clock)
      const { s, startY, endY } = this.spots()
      if (sniffing(this.run, this.clock)) {
        this.dog.setTexture('puppy-wait').setAngle(Math.sin(time / 70) * 4)
        this.banner.setText(t('sniff... sniff...'))
      } else {
        this.stride += (this.pos.at - before) * (endY - startY)
        const step = Math.floor(this.stride / (48 * s))
        const frame = `puppy-run${step % 2}`
        if (this.dog.texture.key !== frame) {
          this.dog.setTexture(frame)
          sfx.deal()
          this.dust.emitParticleAt(Phaser.Math.Between(-60, 60) * s, this.dog.y - 60 * s, 2)
        }
        this.dog.setAngle(Math.sin(this.stride / 30) * 3)
        this.banner.setText(t('TAP TO COVER!'))
      }
      this.fitBanner()
      if (this.clock >= this.run.total) void this.eaten()
    } else if (this.state === 'ready') {
      this.dog.setAngle(Math.sin(time / 420) * 3)
    }
    this.place()
  }

  private fitBanner() {
    const max = this.halfW * 2 - 230
    this.banner.setPosition(0, this.halfH - 54).setScale(Math.min(1, max / this.banner.width))
  }

  private drawChips() {
    this.chips.forEach((c, i) => {
      const now = i === this.turn && this.state !== 'over', done = i < this.scores.length, s = this.scores[i]
      c.g.clear()
      c.g.fillStyle(0x000000, 0.3).fillRoundedRect(-48, -36, 96, 82, 28)
      if (now) c.g.fillStyle(0xffffff).fillRoundedRect(-54, -48, 108, 94, 34)
      c.g.fillStyle(PLAYERS[i].hex).fillRoundedRect(-48, -42, 96, 82, 28)
      c.g.fillStyle(0xffffff, 0.3).fillRoundedRect(-32, -36, 64, 13, 6)
      c.words.setText(!done ? (now ? '?' : '') : s === null ? t('ATE') : String(s)).setFontSize(done && s === null ? 34 : 48).setY(2)
      c.box.setScale(now ? 1.06 : 0.94)
    })
  }

  private ready() {
    this.state = 'ready'
    this.pos = { at: 0, hop: 0 }
    this.stride = 0
    this.dog.setTexture('puppy-wait').setAngle(0)
    this.banner.setColor(css(PLAYERS[this.turn].hex)).setText(t('{name}: PRESS TO LET GO', { name: PLAYERS[this.turn].name }))
    this.drawChips()
    this.fitBanner()
  }

  private letGo() {
    this.state = 'wiggle'
    this.run = newRun()
    this.clock = 0
    this.banner.setText(t('Ready...'))
    this.fitBanner()
    this.dog.setAngle(0)
    sfx.pop(3)
    buzz(15)
    this.time.delayedCall(Phaser.Math.Between(700, 2000), () => {
      this.state = 'run'
      sfx.pop(8)
    })
  }

  private async slam() {
    const score = scoreAt(this.run, this.clock)
    if (score === null) return
    this.state = 'shown'
    this.tappedAt = this.pos.at
    this.scores.push(score)
    const { s } = this.spots()
    this.ghost.setTexture(this.dog.texture.key).setVisible(true)
    this.domeIn.size = 1.7
    this.dome.setVisible(true).setAlpha(0.4)
    this.banner.setText('')
    this.tweens.add({ targets: this.dome, alpha: 1, duration: 80 })
    await this.tween({ targets: this.domeIn, size: 1, duration: 90, ease: 'Quad.in' })
    sfx.tooth(10)
    sfx.glint()
    buzz(50)
    this.cameras.main.shake(120, 0.008)
    this.snack.setVisible(false)

    // On it skids, and bonks its nose on the dome.
    this.dog.setTexture('puppy-skid').setAngle(0)
    sfx.creak()
    const trail = this.time.addEvent({ delay: 40, repeat: -1, callback: () => this.dust.emitParticleAt(Phaser.Math.Between(-90, 90) * s, this.dog.y + 40 * s, 2) })
    await this.tween({ targets: this.pos, at: 1, duration: 180 + 320 * (1 - this.tappedAt), ease: 'Cubic.out' })
    trail.remove()
    sfx.miss()
    await this.tween({ targets: this.dome, angle: { from: -6, to: 0 }, duration: 220, ease: 'Elastic.out' })
    this.dog.setTexture('puppy-wait')
    if (score <= CLOSE) { sfx.match(); this.sparkle() }
    this.showResult(score)
    this.drawChips()
    this.drawMeasure()
    await this.wait(1900)
    await this.next()
  }

  private async eaten() {
    this.state = 'shown'
    this.scores.push(null)
    this.banner.setText('')
    this.dog.setTexture('puppy-run0').setAngle(0)
    await this.tween({ targets: this.pos, hop: 1, duration: 170, ease: 'Quad.out' })
    this.dog.setTexture('puppy-eat')
    const { s, snackY } = this.spots()
    const crumbs = this.add.particles(0, snackY - 10, 'dot', { speed: { min: 120, max: 420 }, lifespan: 520, scale: { start: 0.55, end: 0.1 }, tint: [0xffd27a, 0xe8943a, 0x8edb45, 0xff8cc0], emitting: false })
    this.root.add(crumbs)
    for (let i = 0; i < 3; i++) {
      sfx.munch()
      buzz(30)
      crumbs.explode(14)
      this.tweens.add({ targets: this.snackIn, size: 0.7 - i * 0.28, duration: 100 })
      await this.tween({ targets: this.dog, angle: { from: i % 2 ? 9 : -9, to: 0 }, duration: 220 })
    }
    this.snack.setVisible(false)
    this.time.delayedCall(700, () => crumbs.destroy())
    sfx.gulp()
    this.dog.y -= 8 * s
    this.showResult(null)
    this.drawChips()
    await this.wait(1700)
    await this.next()
  }

  private showResult(score: Score) {
    const { s, startY, endY } = this.spots()
    const words = score === null ? [this.text(0, 0, say(score), 160, '#ff5a5f')]
      : score <= CLOSE ? [this.text(0, -30, say(score), 138, '#ffe45c'), this.text(0, 75, licks(score), 60)]
        : [this.text(0, 0, say(score), 112)]
    words.forEach((w) => w.setStroke(INK, 20))
    this.result = this.add.container(0, (startY + endY) / 2 - 45 * s, words).setScale(0.2)
    this.root.add(this.result)
    this.tweens.add({ targets: this.result, scale: 1, duration: 260, ease: 'Back.out' })
  }

  /** A tape measure from where its paws were when the dome came down to the dome. */
  private drawMeasure() {
    this.measure.clear()
    if (!this.ghost.visible || !this.result) return
    const { s, startY, endY } = this.spots(), x = -195 * s
    const a = Phaser.Math.Linear(startY, endY, this.tappedAt) + 118 * s, b = endY + 118 * s
    for (const [w, c] of [[20, 0x1b1020], [8, 0xffe45c]]) {
      this.measure.lineStyle(w, c)
      this.measure.lineBetween(x - 24, a, x + 24, a).lineBetween(x - 24, b, x + 24, b)
      for (let y = a; y < b - 4; y += 34) this.measure.lineBetween(x, y, x, Math.min(b, y + 20))
    }
  }

  private sparkle() {
    const p = this.add.particles(0, this.dome.y - 60, 'dot', { speed: { min: 150, max: 520 }, lifespan: 700, scale: { start: 0.7, end: 0 }, tint: [0xffe45c, 0xffffff], blendMode: 'ADD', emitting: false })
    this.root.add(p)
    p.explode(40)
    this.time.delayedCall(900, () => p.destroy())
  }

  private async next() {
    this.result?.destroy()
    this.result = null
    this.ghost.setVisible(false)
    this.measure.clear()
    if (this.scores.length >= this.players) { await this.lose(); return }
    this.turn++
    this.drawChips()
    // The dome comes away, the puppy scampers back, and out comes another snack.
    this.tweens.add({ targets: this.dome, alpha: 0, duration: 260 })
    this.tweens.add({ targets: this.domeIn, size: 1.4, duration: 260 })
    this.snackIn.size = 0
    this.snackAt = (this.snackAt + 1 + Math.floor(Math.random() * (SNACKS.length - 1))) % SNACKS.length
    this.snack.setTexture('puppy-' + SNACKS[this.snackAt]).setVisible(true)
    this.tweens.add({ targets: this.snackIn, size: 1, delay: 220, duration: 260, ease: 'Back.out' })
    const trot = this.time.addEvent({ delay: 100, repeat: -1, callback: () => this.dog.setTexture(this.dog.texture.key === 'puppy-run0' ? 'puppy-run1' : 'puppy-run0') })
    await this.tween({ targets: this.pos, at: 0, hop: 0, duration: 600, ease: 'Sine.inOut' })
    trot.remove()
    this.dome.setVisible(false)
    this.ready()
  }

  /** A spit-shine for the glass: a wavy wet stripe with bubbles and drips. */
  private paintSlobber() {
    paint(this, 'slobber', 420, 1000, (c) => {
      const blob = (x: number, y: number, rx: number, ry: number, fill: string) => { c.beginPath(); c.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2); c.fillStyle = fill; c.fill() }
      c.lineCap = 'round'
      for (const [w, style] of [[300, 'rgba(190,232,255,.34)'], [210, 'rgba(215,242,255,.3)'], [90, 'rgba(255,255,255,.2)']] as const) {
        c.beginPath(); c.moveTo(200, 850); c.bezierCurveTo(90, 620, 330, 420, 220, 170); c.lineWidth = w; c.strokeStyle = style; c.stroke()
      }
      for (let i = 0; i < 9; i++) {   // Drips.
        const x = 90 + ((i * 97) % 250), y = 280 + ((i * 211) % 520), len = 60 + ((i * 53) % 120)
        c.beginPath(); c.moveTo(x, y); c.lineTo(x, y + len); c.lineWidth = 12 + (i % 3) * 5; c.strokeStyle = 'rgba(225,246,255,.55)'; c.stroke()
        blob(x, y + len, 13 + (i % 3) * 4, 17 + (i % 3) * 4, 'rgba(225,246,255,.65)')
        blob(x - 4, y + len - 6, 4, 6, '#fff')
      }
      for (let i = 0; i < 26; i++) {   // Bubbles.
        const x = 80 + ((i * 131) % 270), y = 150 + ((i * 89) % 700), r = 7 + ((i * 17) % 22)
        blob(x, y, r, r, 'rgba(255,255,255,.22)')
        c.beginPath(); c.arc(x, y, r, 0, Math.PI * 2); c.lineWidth = 3; c.strokeStyle = 'rgba(255,255,255,.7)'; c.stroke()
        blob(x - r * 0.35, y - r * 0.35, r * 0.22, r * 0.22, '#fff')
      }
    })
  }

  private async lose() {
    this.state = 'over'
    this.lossBegins()
    this.drawChips()
    this.banner.setText('')
    this.paintSlobber()
    const out = losers(this.scores)

    // Up it bounds, bigger every hop.
    this.root.bringToTop(this.dog)
    this.shadow.setVisible(false)
    this.dog.setTexture('puppy-run0').setAngle(0)
    const big = 1500 / this.dog.width
    sfx.pop(8)
    await this.tween({ targets: this.dog, y: -120, scale: this.dog.scale * 1.8, angle: -10, duration: 250, ease: 'Sine.inOut' })
    this.dog.setTexture('puppy-run1')
    sfx.boom()
    buzz(60)
    await this.tween({ targets: this.dog, y: -60, scale: big, angle: 0, duration: 330, ease: 'Back.out' })
    this.dog.setTexture('puppy-lick')
    this.cameras.main.shake(150, 0.01)

    // Three great licks, straight up the screen.
    const wide = Math.max(1, this.halfW / 500), tall = Math.max(this.halfH, 500)
    const smears: Phaser.GameObjects.Image[] = []
    for (const [i, x] of [-300, 310, 0].entries()) {
      const smear = this.add.image(x * wide, 0, 'slobber').setAlpha(0.72).setDisplaySize(580 * wide, tall * 2.3).setFlipX(i === 1).setAngle((i - 1) * -7)
      const full = smear.scaleY
      const tongue = this.add.image(x * wide, tall + 300, 'puppy-tongue')
      tongue.setScale((520 * wide) / tongue.width).setAngle((i - 1) * -8)
      // The wet stripe grows up behind the tongue.
      smear.setOrigin(0.5, 1).setY(tall * 1.15).setScale(smear.scaleX, 0)
      this.root.add([smear, tongue])
      smears.push(smear)
      sfx.splash()
      buzz(40)
      this.tweens.add({ targets: smear, scaleY: full, duration: 300, ease: 'Sine.out' })
      this.tweens.add({ targets: this.dog, y: -130, duration: 140, yoyo: true })
      await this.tween({ targets: tongue, y: -tall - 320, duration: 300, ease: 'Sine.inOut' })
      tongue.destroy()
    }
    this.tweens.add({ targets: smears, y: '+=40', duration: 1400, ease: 'Sine.out' })

    // Full up, it flops on its back and snores.
    sfx.gulp()
    await this.tween({ targets: this.dog, scale: 0.01, duration: 160, ease: 'Back.in' })
    this.dog.setTexture('puppy-sleep').setPosition(0, 0)
    this.root.bringToTop(this.dog)     // Asleep on top of his own handiwork.
    for (const o of [this.dome, this.snack, this.dish]) o.setVisible(false)
    const size = 720 / this.dog.width
    await this.tween({ targets: this.dog, scale: size, duration: 260, ease: 'Back.out' })
    this.tweens.add({ targets: this.dog, scaleX: size * 1.04, scaleY: size * 1.06, duration: 420, yoyo: true, repeat: -1, ease: 'Sine.inOut' })
    sfx.creak()
    for (let i = 0; i < 3; i++) {
      const z = this.text(150 + i * 70, -130 - i * 85, 'Z', 80 + i * 26, '#ffffff').setStroke('#2b4a8f', 14).setAlpha(0)
      this.root.add(z)
      this.tweens.add({ targets: z, alpha: 1, y: z.y - 40, delay: i * 180, duration: 320 })
    }
    await this.lossOver()
    this.declare(out)
  }

  private declare(out: number[]) {
    const names = out.map((i) => PLAYERS[i].name)
    const one = out.length === 1, s = this.scores[out[0]]
    const who = !one && out.length === this.players && out.length > 2 ? t('Everyone loses!') : out.length > 3 ? t('{n} players lose!', { n: out.length }) : lost(names)
    this.verdict({
      angle: null, color: PLAYERS[out[0]].hex, big: who, shade: 0.5,
      small: !one ? '' : s === null ? t('The puppy ate your snack') : licks(s as number),
      again: () => this.scene.restart({ players: this.players }),
    })
    if (one) return
    // Each loser's name in their own colour, both ways up like the rest of the card.
    const card = this.root.list[this.root.list.length - 1] as Phaser.GameObjects.Container
    for (const angle of [0, 180]) {
      const words = out.map((i) => this.text(0, 0, PLAYERS[i].name, 54, css(PLAYERS[i].hex)).setStroke(INK, 12))
      const total = words.reduce((w, t) => w + t.width + 14, -14)
      let x = -total / 2
      for (const t of words) { t.setPosition(x + t.width / 2, 305); x += t.width + 14 }
      card.add(this.add.container(0, 0, words).setAngle(angle).setScale(Math.min(1, 900 / total)))
    }
  }
}
