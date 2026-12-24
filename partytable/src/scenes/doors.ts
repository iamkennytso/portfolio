import * as Phaser from 'phaser'
import { stats } from '../analytics'
import { paint } from '../art'
import { DUDS, newGame, newRound, open, shuffled, suspense, type Game } from '../logic/doors'
import { buzz, sfx } from '../sound'
import { Stage } from '../stage'
import { PLAYERS, css, table } from '../table'
import { t } from '../lang'
import { type Word } from '../lang/words'

type Dud = (typeof DUDS)[number]
const STYLES = 8
const IMAGES = ['bg', 'bg-far', 'nook', ...Array.from({ length: STYLES }, (_, i) => String(i)), ...DUDS, 'feast', 'monster', 'monster-hug', 'monster-hands'].map((k) => `doors-${k}`)
export const DOORS_ART = IMAGES.map((k) => `art/${k}.webp`)

const JOKES: Record<Dud, Word> = {
  sock: 'Pee-yew!', raccoon: 'Five more minutes...', broccoli: 'Only me. Sorry!', dishes: 'Your turn to wash!', toast: 'Toast is toast.', fishbone: 'Too late, all gone!',
}
/** The room a doorway takes with a little air round it, and how far the hinge is across the door's picture. */
const CELL_W = 376, CELL_H = 478, HINGE = 14 / 320, SHUT_X = -146
type Mood = 'wait' | 'happy' | 'scared'
/** The size of the monster's picture. */
const W = 740, H = 634

interface Door { box: Phaser.GameObjects.Container; body: Phaser.GameObjects.Container; inside: Phaser.GameObjects.Container; door: Phaser.GameObjects.Image; light: Phaser.GameObjects.Graphics; dud: Dud }

export class PickADoor extends Stage {
  players = 0
  game_!: Game
  doors: Door[] = []
  state: 'ask' | 'busy' | 'wait' | 'over' = 'ask'
  private banners: Phaser.GameObjects.Text[] = []
  private row!: Phaser.GameObjects.Container
  private chips: { box: Phaser.GameObjects.Container; face: Phaser.GameObjects.Image; tick: Phaser.GameObjects.Graphics }[] = []
  private bubble: Phaser.GameObjects.Container | null = null
  /** The monster's corner of the world, kept over the door it came out of. */
  private beast: { box: Phaser.GameObjects.Container; door: Door } | null = null

  constructor() { super('doors') }

  preload() { for (const k of IMAGES) this.load.image(k, `art/${k}.webp`) }

  create(data: { players?: number; starter?: number }) {
    this.stage('doors-bg')
    this.faces()
    this.doors = []
    this.chips = []
    this.players = 0
    this.state = 'ask'
    this.bubble = this.beast = null
    this.banners = [180, 0].map((a) => this.text(0, 0, '', 76).setStroke('#1b1020', 18).setAngle(a))
    this.row = this.add.container(0, 0)
    this.root.add([...this.banners, this.row])
    this.relayout()
    if (data.players) this.start(data.players, data.starter)
    else void this.askPlayers(0xffc93d).then((n) => this.start(n))
  }

  private start(players: number, starter?: number) {
    stats.played(players)
    this.players = players
    this.game_ = newGame(players, Math.random, starter)
    this.chips = Array.from({ length: players }, (_, i) => {
      const face = this.add.image(0, 0, `doors-chip-${i}-wait`).setDisplaySize(96, 96)
      const tick = this.add.graphics().setVisible(false)
      tick.fillStyle(0xfff6e6).fillCircle(26, -26, 21).fillStyle(0x2fae4e).fillCircle(26, -26, 17)
      tick.lineStyle(7, 0xffffff).beginPath().moveTo(17, -26).lineTo(23, -19).lineTo(35, -33).strokePath()
      const box = this.add.container(0, 0, [face, tick])
      this.row.add(box)
      return { box, face, tick }
    })
    this.relayout()
    void this.deal(true)
  }

  protected arrange() {
    const w = Math.min(1400, this.halfW * 2 - 16), top = -this.halfH, bottom = this.halfH
    const tall = this.halfH > this.halfW * 1.4
    this.banners[0].setY(top + (tall ? 150 : 58))
    this.banners[1].setY(bottom - (tall ? 250 : 144))
    const n = this.players
    const gap = Math.min(106, (this.halfW * 2 - 214) / Math.max(1, n))
    this.row.setPosition(0, bottom - (tall ? 120 : 52))
    this.chips.forEach((c, i) => c.box.setX((i - (n - 1) / 2) * gap))

    const from = top + (tall ? 250 : 116), to = bottom - (tall ? 340 : 200)
    const count = this.doors.length
    let best = { cols: 1, k: 0, score: 0 }
    for (let cols = 1; cols <= count; cols++) {
      const k = Math.min(1.1, w / (cols * CELL_W), (to - from) / (Math.ceil(count / cols) * CELL_H))
      // A full last row is worth a little size.
      const score = k * (count % cols ? 0.95 : 1)
      if (score > best.score + 0.001) best = { cols, k, score }
    }
    const { cols, k } = best, rows = Math.ceil(count / cols)
    this.doors.forEach((d, i) => {
      const row = Math.floor(i / cols), inRow = row === rows - 1 ? count - row * cols : cols
      d.box.setPosition(((i % cols) - (inRow - 1) / 2) * CELL_W * k, (from + to) / 2 + (row - (rows - 1) / 2) * CELL_H * k).setScale(k)
    })
    if (this.beast) this.beast.box.setPosition(...this.spot(this.beast.door))
    this.bubble?.destroy()
    this.bubble = null
  }

  private faces() {
    PLAYERS.forEach((p, i) => (['wait', 'happy', 'scared'] as Mood[]).forEach((mood) => paint(this, `doors-chip-${i}-${mood}`, 220, 220, (c) => {
      const oval = (x: number, y: number, rx: number, ry: number, fill: string | CanvasGradient) => { c.beginPath(); c.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2); c.fillStyle = fill; c.fill() }
      const ink = '#2a1420'
      oval(110, 118, 92, 90, 'rgba(0,0,0,.35)')
      oval(110, 108, 94, 92, '#fff6e6')
      const g = c.createRadialGradient(84, 66, 8, 110, 108, 100)
      g.addColorStop(0, '#ffffff'); g.addColorStop(0.3, css(p.hex)); g.addColorStop(1, css(p.hex))
      oval(110, 108, 84, 82, g)
      for (const x of [56, 164]) oval(x, 128, 16, 10, 'rgba(255,80,110,.6)')
      c.strokeStyle = ink; c.lineWidth = 9; c.lineCap = 'round'
      for (const x of [78, 142]) {
        if (mood === 'happy') { c.beginPath(); c.arc(x, 108, 17, Math.PI * 1.15, Math.PI * 1.85); c.stroke() }
        else if (mood === 'scared') { oval(x, 100, 23, 26, '#fff'); oval(x, 103, 10, 12, ink); oval(x - 4, 98, 4, 4, '#fff') }
        else { oval(x, 102, 13, 17, ink); oval(x - 4, 95, 5, 6, '#fff') }
      }
      if (mood === 'happy') { c.beginPath(); c.arc(110, 130, 26, 0, Math.PI); c.closePath(); c.fillStyle = ink; c.fill(); oval(110, 148, 14, 7, '#ff6f8b') }
      else if (mood === 'scared') oval(110, 150, 17, 21, ink)
      else { c.beginPath(); c.arc(110, 128, 18, 0.25, Math.PI - 0.25); c.stroke() }
    })))
  }

  private say(words: string, color: number) {
    for (const t of this.banners) {
      t.setText(words).setColor(css(color)).setScale(0.5)
      this.tweens.killTweensOf(t)
      this.tweens.add({ targets: t, scale: 1, duration: 260, ease: 'Back.out' })
    }
  }

  /** Marks the safe and makes whoever's go it is stand out. */
  private marks(turn: number | null) {
    this.chips.forEach((c, i) => {
      const safe = this.game_.safe[i], now = i === turn
      this.tweens.killTweensOf(c.box)
      c.box.setY(0).setScale(now ? 1.22 : safe ? 0.82 : 0.9).setAlpha(now || safe ? 1 : 0.85)
      c.face.setTexture(`doors-chip-${i}-${safe ? 'happy' : 'wait'}`)
      c.tick.setVisible(safe)
      if (now) {
        this.row.bringToTop(c.box)
        this.tweens.add({ targets: c.box, y: -16, duration: 380, yoyo: true, repeat: -1, ease: 'Sine.inOut' })
      }
    })
  }

  private turnTo(first = false) {
    const p = PLAYERS[this.game_.turn]
    this.say(first ? t('{name} starts!', { name: p.name }) : t('{name}\'s turn', { name: p.name }), p.hex)
    this.marks(this.game_.turn)
    this.state = 'wait'
  }

  private async deal(first: boolean) {
    this.state = 'busy'
    for (const d of this.doors) d.box.destroy()
    const styles = shuffled(Array.from({ length: STYLES }, (_, i) => i)), duds = shuffled(DUDS)
    this.doors = this.game_.opened.map((_, i) => this.doorway(i, styles[i], duds[i % duds.length]))
    this.row.setVisible(true)
    this.root.bringToTop(this.row)
    this.relayout()
    this.doors.forEach((d, i) => {
      d.body.setScale(0)
      this.tweens.add({ targets: d.body, scale: 1, delay: i * 70, duration: 280, ease: 'Back.out', onStart: () => sfx.deal() })
    })
    this.turnTo(first)
    this.state = 'busy'
    await this.wait(this.doors.length * 70 + 250)
    this.state = 'wait'
  }

  private doorway(i: number, style: number, dud: Dud): Door {
    const nook = this.add.image(0, 0, 'doors-nook').setDisplaySize(400, 490)
    const inside = this.add.container(0, 0)
    const door = this.add.image(SHUT_X, 0, `doors-${style}`).setDisplaySize(320, 420).setOrigin(HINGE, 0.5)
    const light = this.add.graphics()
    const body = this.add.container(0, 0, [nook, inside, door, light])
    const box = this.add.container(0, 0, [body]).setSize(366, 464).setInteractive({ useHandCursor: true })
    box.on('pointerdown', () => void this.pick(i))
    this.root.add(box)
    return { box, body, inside, door, light, dud }
  }

  /** The handle rattles and light creeps round the edge. The same whatever is behind. */
  private async rattle(d: Door, ms: number) {
    const glow = { k: 0 }
    const beam = this.tweens.add({
      targets: glow, k: 1, duration: ms, ease: 'Quad.in',
      onUpdate: () => {
        d.light.clear()
        for (const [wide, color, a] of [[46, 0xffb52e, 0.22], [24, 0xffe27a, 0.45], [9, 0xffffff, 0.95]]) {
          const w = wide * (0.25 + glow.k * 0.75)
          d.light.fillStyle(color, a * Math.min(1, glow.k * 1.8)).fillRoundedRect(147 - w / 2, -192, w, 384, w / 2)
        }
      },
    })
    let t = 0, step = 210, n = 0
    while (t < ms) {
      const k = t / ms, span = Math.min(step, ms - t)
      sfx.tooth(n % 4)
      if (n % 3 === 2) sfx.heart()
      buzz(8)
      this.tweens.add({ targets: d.door, angle: (n % 2 ? -1 : 1) * (0.8 + k * 2.2), x: SHUT_X + (n % 2 ? -1 : 1) * (3 + k * 7), duration: span / 4, yoyo: true, repeat: 1 })
      await this.wait(span)
      t += span; n++; step = Math.max(110, step * 0.86)
    }
    beam.stop()
    d.door.setAngle(0).setX(SHUT_X)
  }

  /** Swings the door out on its hinge, leaving it standing edge on. */
  private swing(d: Door, ms = 260) {
    d.light.clear()
    sfx.creak()
    const wide = 320 / d.door.width, tall = 420 / d.door.height
    d.door.setTint(0xb8a8b8)
    return this.tween({ targets: d.door, scaleX: wide * 0.13, scaleY: tall * 1.05, duration: ms, ease: 'Back.out' })
  }
  private slam(d: Door, ms = 120) {
    d.door.clearTint()
    return this.tween({ targets: d.door, scaleX: 320 / d.door.width, scaleY: 420 / d.door.height, duration: ms, ease: 'Quad.in' })
  }

  private async pick(i: number) {
    const g = this.game_, d = this.doors[i]
    if (this.state !== 'wait' || !d || g.opened[i]) return
    this.state = 'busy'
    this.bubble?.destroy()
    this.bubble = null
    buzz(10); sfx.tap()
    const by = g.turn, closed = g.opened.filter((o) => !o).length
    const result = open(g, i)
    const img = result === 'wrong' ? this.add.image(0, 18, `doors-${d.dud}`).setDisplaySize(276, 331) : this.add.image(0, 30, 'doors-feast').setDisplaySize(292, 240)
    d.inside.add(img)
    await this.rattle(d, suspense(closed))
    if (result === 'last') this.lossBegins()
    void this.swing(d)
    if (result === 'wrong') await this.dud(d, img)
    else if (result === 'safe') await this.saved(d, by)
    else await this.lose(d, by)
  }

  private async dud(d: Door, img: Phaser.GameObjects.Image) {
    if (d.dud === 'dishes' || d.dud === 'sock') sfx.splat()
    else sfx.miss()
    const s = img.scale
    img.setScale(s * 0.6)
    this.tweens.add({ targets: img, scale: s, duration: 320, ease: 'Back.out' })
    this.tweens.add({ targets: img, angle: { from: -4, to: 4 }, duration: 700, delay: 320, yoyo: true, repeat: -1, ease: 'Sine.inOut' })
    if (d.dud === 'sock') this.stink(d)
    if (d.dud === 'raccoon') this.snore(d)
    this.joke(d, t(JOKES[d.dud]))
    await this.wait(700)
    this.turnTo()
  }

  /** Wavy green lines off the sock. */
  private stink(d: Door) {
    for (const x of [-95, 40, 100]) {
      const g = this.add.graphics().lineStyle(9, 0xb6e84a, 0.9)
      const pts = Array.from({ length: 12 }, (_, i) => new Phaser.Math.Vector2(x + Math.sin(i * 1.2) * 13, -40 - i * 9))
      g.strokePoints(pts)
      d.inside.add(g)
      this.tweens.add({ targets: g, y: -40, alpha: 0, duration: 1100, delay: (x + 95) * 2, repeat: -1 })
    }
  }
  private snore(d: Door) {
    for (let i = 0; i < 3; i++) {
      const z = this.text(50, -90, 'z', 50 + i * 12, '#cfe6ff').setStroke('#1b1020', 8).setAlpha(0)
      d.inside.add(z)
      this.tweens.add({ targets: z, x: 120, y: -190, alpha: { from: 1, to: 0 }, duration: 1500, delay: i * 500, repeat: -1 })
    }
  }

  private joke(d: Door, words: string) {
    const t = this.text(0, 0, words, 52, '#1b1020'), w = t.width + 36
    const g = this.add.graphics()
    g.fillStyle(0x000000, 0.35).fillRoundedRect(-w / 2, -34, w, 80, 38)
    g.fillStyle(0xfff6e6).fillRoundedRect(-w / 2, -42, w, 80, 38)
    const x = Phaser.Math.Clamp(d.box.x, -this.halfW + w / 2 + 8, this.halfW - w / 2 - 8)
    const bubble = this.add.container(x, d.box.y - 200 * d.box.scale, [g, t]).setScale(0.3)
    this.root.add(bubble)
    this.bubble = bubble
    this.tweens.add({ targets: bubble, scale: 1, duration: 260, ease: 'Back.out' })
    this.tweens.add({ targets: bubble, alpha: 0, delay: 1700, duration: 250, onComplete: () => { bubble.destroy(); if (this.bubble === bubble) this.bubble = null } })
  }

  private confetti(x: number, y: number, n: number) {
    const p = this.add.particles(x, y, 'sprinkle', {
      speed: { min: 250, max: 850 }, angle: { min: 0, max: 360 }, gravityY: 700, lifespan: 1400, rotate: { min: -360, max: 360 },
      scale: { start: 0.8, end: 0.5 }, tint: [0xff5a86, 0xffc93d, 0x4cc6ff, 0x7be06a, 0xb07cff], emitting: false,
    })
    this.root.add(p)
    p.explode(n)
    this.time.delayedCall(1500, () => p.destroy())
  }

  private rays(x: number, y: number) {
    const g = this.add.graphics()
    for (let i = 0; i < 12; i++) {
      const a = (i / 12) * Math.PI * 2
      g.fillStyle(0xffe27a, 0.3).fillTriangle(0, 0, Math.cos(a) * 620, Math.sin(a) * 620, Math.cos(a + 0.24) * 620, Math.sin(a + 0.24) * 620)
    }
    g.fillStyle(0xfff6c0, 0.35).fillCircle(0, 0, 190)
    g.setPosition(x, y).setScale(0.1).setBlendMode(Phaser.BlendModes.ADD)
    this.root.add(g)
    this.tweens.add({ targets: g, scale: 1, duration: 300, ease: 'Back.out' })
    this.tweens.add({ targets: g, angle: 120, duration: 4000 })
    return g
  }

  private async saved(d: Door, by: number) {
    const p = PLAYERS[by]
    await this.wait(150)
    sfx.boom()
    buzz([30, 40, 30, 40, 60])
    const dark = this.add.rectangle(0, 0, 4000, 4000, 0x12060e, 0.55).setAlpha(0)
    this.root.add(dark)
    this.tweens.add({ targets: dark, alpha: 1, duration: 200 })
    const rays = this.rays(d.box.x, d.box.y)
    // Out of the cupboard it bursts, into the middle of the table.
    const feast = this.add.image(d.box.x, d.box.y, 'doors-feast').setDisplaySize(292 * d.box.scale, 240 * d.box.scale)
    this.root.add(feast)
    d.inside.removeAll(true)
    this.tweens.add({ targets: [feast, rays], x: 0, y: 0, duration: 380, ease: 'Cubic.out' })
    this.tweens.add({ targets: feast, displayWidth: 680, displayHeight: 560, duration: 450, ease: 'Back.out' })
    this.confetti(d.box.x, d.box.y, 60)
    const words = [180, 0].map((a) => this.text(0, a ? -365 : 345, t('{name} is safe!', { name: p.name }), 108, css(p.hex)).setStroke('#1b1020', 22).setAngle(a))
    this.root.add(words)
    for (const t of words) { t.setScale(0.2); this.tweens.add({ targets: t, scale: 1, duration: 300, ease: 'Back.out' }) }
    for (const t of this.banners) t.setText('')
    this.marks(null)
    const chip = this.chips[by]
    chip.face.setTexture(`doors-chip-${by}-happy`)
    this.row.bringToTop(chip.box)
    this.root.bringToTop(this.row)
    this.tweens.add({ targets: chip.box, scale: 1.4, y: -20, duration: 260, yoyo: true, repeat: 1 })
    sfx.match()
    await this.wait(700)
    this.confetti(0, -60, 40)
    await this.wait(900)
    await this.tween({ targets: [feast, rays, dark, ...words], alpha: 0, duration: 250 })
    for (const o of [feast, rays, dark, ...words]) o.destroy()
    newRound(this.game_)
    void this.deal(false)
  }

  /** Where the monster stands: over its door, but all of it on the screen. */
  private spot(d: Door): [number, number] {
    return [Phaser.Math.Clamp(d.box.x, -this.halfW + 360, this.halfW - 360), Phaser.Math.Clamp(d.box.y, -this.halfH + 330, this.halfH - 360)]
  }

  /** The feast was the other one's. The last door gives up its leftovers, who only wanted a hug. */
  private async lose(found: Door, by: number) {
    this.state = 'over'
    const g = this.game_, who = g.loser!, p = PLAYERS[who]
    // The door nobody has touched, or else the one the loser tried.
    const spare = g.opened.indexOf(false), d = spare >= 0 ? this.doors[spare] : this.doors.find((q) => q !== found)!
    sfx.boom()
    this.rays(found.box.x, found.box.y).setScale(0.1)
    this.confetti(found.box.x, found.box.y, 40)
    this.marks(null)
    const chip = this.chips[who]
    chip.face.setTexture(`doors-chip-${who}-scared`)
    this.row.bringToTop(chip.box)
    this.say(t('{name} is safe!', { name: PLAYERS[by].name }), PLAYERS[by].hex)
    await this.wait(220)

    if (spare < 0) await this.slam(d, 90)
    sfx.dread()
    this.cameras.main.shake(260, 0.008)
    await this.tween({ targets: d.door, x: SHUT_X + 12, angle: 3, duration: 35, yoyo: true, repeat: 2 })
    d.inside.removeAll(true)
    for (const t of this.banners) t.setText('')
    void this.swing(d, 160)
    sfx.sting()
    buzz([60, 40, 60])

    const dark = this.add.rectangle(0, 0, 4000, 4000, 0x12060e, 0.6).setAlpha(0)
    this.root.add(dark)
    this.tweens.add({ targets: dark, alpha: 1, duration: 250 })
    this.root.bringToTop(d.box)
    const [sx, sy] = this.spot(d)
    const box = this.add.container(sx, sy)
    this.root.add(box)
    this.beast = { box, door: d }
    const monster = this.add.image(d.box.x - sx, d.box.y - sy, 'doors-monster').setDisplaySize(W, H)
    const full = monster.scale
    monster.setScale(full * 0.25)
    box.add(monster)
    await this.tween({ targets: monster, x: 0, y: 0, scale: full, duration: 330, ease: 'Back.out' })

    // Down it reaches, and up you come.
    chip.box.setVisible(false)
    const me = this.add.image(chip.box.x - sx, this.row.y - sy, `doors-chip-${who}-scared`).setDisplaySize(120, 120)
    box.add(me)
    await this.tween({ targets: monster, x: me.x * 0.3, y: 60, angle: Phaser.Math.Clamp(me.x / 30, -10, 10), duration: 170, ease: 'Quad.out' })
    sfx.pop(4)
    this.tweens.add({ targets: monster, x: 0, y: 0, angle: 0, duration: 220, ease: 'Sine.inOut' })
    await this.tween({ targets: me, x: 0, y: 80, displayWidth: 215, displayHeight: 215, angle: 360, duration: 220, ease: 'Sine.inOut' })

    monster.setTexture('doors-monster-hug')
    // Its hands go on again in front of you.
    const arms = this.add.image(0, 0, 'doors-monster-hands').setDisplaySize(W, H)
    box.add(arms)
    me.setPosition(0, 80)
    sfx.gulp()
    const hearts = this.add.particles(0, -40, 'dot', { speed: { min: 150, max: 420 }, angle: { min: 200, max: 340 }, lifespan: 600, scale: { start: 1.3, end: 0 }, tint: [0xff5a86, 0xff9ac0], emitting: false })
    box.add(hearts)
    hearts.explode(24)
    await this.tween({ targets: [monster, arms], scaleX: full * 1.08, scaleY: full * 0.93, duration: 100, yoyo: true, repeat: 1 })

    hearts.destroy()
    const tx = d.box.x - box.x, ty = d.box.y - box.y
    this.tweens.add({ targets: me, x: tx, y: ty, displayWidth: 30, displayHeight: 30, duration: 270, ease: 'Back.in' })
    await this.tween({ targets: [monster, arms], x: tx, y: ty, scale: full * 0.2, duration: 270, ease: 'Back.in' })
    box.destroy()
    this.beast = null
    await this.slam(d)
    sfx.chomp()
    buzz(120)
    this.cameras.main.shake(180, 0.02)

    await this.wait(130)
    burp()
    buzz(300)
    this.cameras.main.shake(420, 0.014)
    this.tweens.add({ targets: d.box, scale: d.box.scale * 1.12, duration: 90, yoyo: true, repeat: 1 })
    const gas = this.add.particles(d.box.x, d.box.y, 'dot', { speed: { min: 120, max: 560 }, lifespan: 700, frequency: 16, quantity: 3, scale: { start: 1.2, end: 6 }, alpha: { start: 0.55, end: 0 }, tint: [0xb6e84a, 0x7ec832, 0xd8f27a] })
    this.root.add(gas)
    this.time.delayedCall(300, () => gas.stop())
    const words = [180, 0].map((a) => this.text(0, a ? -250 : 250, t('BURP!'), 170, '#d8f27a').setStroke('#1b1020', 26).setAngle(a ? 180 : -6).setScale(0.2))
    this.root.add(words)
    for (const t of words) this.tweens.add({ targets: t, scale: 1, duration: 260, ease: 'Back.out' })
    await this.lossOver()
    words.forEach((t) => t.destroy())
    gas.destroy()
    this.verdict({ angle: null, shade: 0.6, color: p.hex, big: t('{name} loses!', { name: p.name }), small: t('Hugged by the leftovers'), again: () => this.scene.restart({ players: this.players, starter: this.game_.turn }) })
  }
}

/** A long, round, rude one. */
function burp() {
  if (table.muted) return
  const a = new AudioContext(), t = a.currentTime
  const osc = a.createOscillator(), wob = a.createOscillator(), depth = a.createGain(), low = a.createBiquadFilter(), g = a.createGain()
  osc.type = 'sawtooth'
  osc.frequency.setValueAtTime(130, t)
  osc.frequency.linearRampToValueAtTime(70, t + 0.6)
  wob.frequency.value = 27
  depth.gain.value = 34
  wob.connect(depth).connect(osc.frequency)
  low.type = 'lowpass'
  low.frequency.setValueAtTime(380, t)
  low.frequency.linearRampToValueAtTime(950, t + 0.2)
  low.frequency.linearRampToValueAtTime(260, t + 0.6)
  g.gain.setValueAtTime(0.001, t)
  g.gain.exponentialRampToValueAtTime(0.5, t + 0.06)
  g.gain.exponentialRampToValueAtTime(0.001, t + 0.65)
  osc.connect(low).connect(g).connect(a.destination)
  for (const o of [osc, wob]) { o.start(t); o.stop(t + 0.66) }
  osc.onended = () => void a.close()
}
