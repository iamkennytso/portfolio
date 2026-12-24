import * as Phaser from 'phaser'
import { stats } from '../analytics'
import { flip, newMemory, outcome, SYMBOLS, type MemoryGame, type Who } from '../logic/memory'
import { buzz, sfx } from '../sound'
import { Stage } from '../stage'
import { SIDES, css } from '../table'
import { t } from '../lang'

const IMAGES = ['knit', 'knit-far', 'card-back', ...SYMBOLS.map((s) => `card-${s}`)]
export const MEMORY_ART = IMAGES.map((k) => `art/${k}.webp`)
const CARD_W = 138, CARD_H = 172
/** The two players sit side by side, so both scores are along the near edge. */
const TRAY_X = [-200, 200]
/** The pictures are three times the design size. */
const PIC = 1 / 3

interface Card { box: Phaser.GameObjects.Container; pic: Phaser.GameObjects.Image; i: number; busy: boolean }
interface Tray { box: Phaser.GameObjects.Container; plate: Phaser.GameObjects.Graphics; name: Phaser.GameObjects.Text; score: Phaser.GameObjects.Text }

export class Memory extends Stage {
  game_!: MemoryGame
  private cards: Card[] = []
  private trays: Tray[] = []
  private locked = false
  private finale = false

  constructor() { super('memory') }

  preload() { for (const k of IMAGES) this.load.image(k, `art/${k}.webp`) }

  create(data: { starter?: Who }) {
    this.stage('knit')
    stats.played(2)
    this.game_ = newMemory(data.starter ?? (Math.random() < 0.5 ? 0 : 1))
    this.finale = false
    this.locked = true
    this.trays = [0, 1].map((p) => {
      const plate = this.add.graphics()
      const name = this.text(-139, 0, SIDES[p].name, 38)
      const score = this.text(-71, 0, '0', 52, '#ffe08a')
      const box = this.add.container(0, 0, [plate, name, score])
      this.root.add(box)
      return { box, plate, name, score }
    })
    this.cards = this.game_.cards.map((_, i) => {
      const pic = this.add.image(0, 0, 'card-back').setScale(PIC)
      const box = this.add.container(0, 0, [pic]).setSize(CARD_W, CARD_H).setInteractive({ useHandCursor: true })
      this.root.add(box)
      const card = { box, pic, i, busy: false }
      box.on('pointerdown', () => void this.tap(card))
      return card
    })
    this.relayout()
    void this.deal()
  }

  /** Six across on the open screen, four across on the tall outer one. */
  private gridSpot(i: number) {
    const tall = this.halfH > this.halfW * 1.4
    const cols = tall ? 4 : 6, rows = 24 / cols
    const size = Math.min((this.halfW * 2 - 50) / (cols * 148), (this.halfH * 2 - 140) / (rows * 182))
    return { x: ((i % cols) - (cols - 1) / 2) * 148 * size, y: (Math.floor(i / cols) - (rows - 1) / 2) * 182 * size - 50, scale: size, angle: 0 }
  }

  private spot(c: Card) {
    const symbol = this.game_.cards[c.i]
    const p = this.game_.piles.findIndex((pile) => pile.includes(symbol))
    if (p < 0) return this.gridSpot(c.i)
    const pile = this.game_.piles[p], second = this.game_.cards.indexOf(symbol) !== c.i ? 5 : 0
    const gap = Math.min(41, 140 / Math.max(1, pile.length - 1))
    return { x: TRAY_X[p] + 4 + pile.indexOf(symbol) * gap + second, y: this.halfH - 58 + second, scale: 0.46, angle: 0 }
  }

  protected arrange() {
    this.trays.forEach((t, p) => t.box.setPosition(TRAY_X[p], this.halfH - 58))
    if (this.finale) return
    for (const c of this.cards) {
      const s = this.spot(c)
      if (!c.busy) c.box.setPosition(s.x, s.y).setScale(s.scale).setAngle(s.angle)
    }
  }

  private async deal() {
    this.showTurn(null)
    const jobs = this.cards.map((c, k) => {
      const s = this.spot(c)
      c.busy = true
      c.box.setPosition(0, 0).setScale(s.scale).setAngle(Phaser.Math.Between(-20, 20))
      if (k % 2 === 0) this.time.delayedCall(k * 35, () => sfx.deal())
      return this.tween({ targets: c.box, x: s.x, y: s.y, angle: 0, delay: k * 35, duration: 260, ease: 'Cubic.out' }).then(() => { c.busy = false })
    })
    await Promise.all(jobs)
    this.arrange()
    this.showTurn(this.game_.turn)
    this.locked = false
  }

  private showTurn(turn: Who | null) {
    this.trays.forEach((t, p) => {
      const on = p === turn, color = SIDES[p].hex
      t.plate.clear()
      if (on) t.plate.fillStyle(0xffe08a, 0.55).fillRoundedRect(-200, -58, 400, 116, 38)
      t.plate.fillStyle(0x14302f, 0.35).fillRoundedRect(-192, -42, 384, 96, 30)
      t.plate.fillStyle(on ? 0xfff8ea : 0xd9cdb8).fillRoundedRect(-192, -48, 384, 96, 30)
      t.plate.fillStyle(color).fillRoundedRect(-183, -39, 366, 78, 22)
      t.plate.fillStyle(0x2b0f2a, on ? 0.12 : 0.5).fillRoundedRect(-183, -39, 366, 78, 22)
      t.name.setColor('#fff6e6').setStroke('#4a0f22', 8).setAlpha(on || turn === null ? 1 : 0.7)
      t.score.setStroke('#4a0f22', 8)
      t.score.setText(String(this.game_.piles[p].length))
    })
  }

  private async turnCard(c: Card, up: boolean) {
    c.busy = true
    sfx.flip()
    await this.tween({ targets: c.pic, scaleX: 0, duration: 90, ease: 'Sine.in' })
    c.pic.setTexture(up ? 'card-' + this.game_.cards[c.i] : 'card-back')
    await this.tween({ targets: c.pic, scaleX: PIC, duration: 120, ease: 'Sine.out' })
    c.busy = false
  }

  private async tap(c: Card) {
    if (this.locked) return
    const r = flip(this.game_, c.i)
    if (r.kind === 'ignored') return
    buzz(12)
    this.locked = true
    await this.turnCard(c, true)
    if (r.kind === 'first') { this.locked = false; return }
    const pair = r.cards.map((i) => this.cards[i])
    if (r.kind === 'miss') {
      sfx.miss()
      await this.wait(900)
      await Promise.all(pair.map((x) => this.turnCard(x, false)))
      this.showTurn(this.game_.turn)
      this.locked = false
      return
    }
    sfx.match()
    buzz([20, 40, 20])
    for (const x of pair) this.sparkle(x.box.x, x.box.y, SIDES[r.by].hex)
    await this.tween({ targets: pair.map((x) => x.box), scale: '*=1.12', duration: 130, yoyo: true })
    if (r.symbol === 'thief') { sfx.steal(); await this.announce(r.stolen ? t('PAIR STOLEN!') : t('NOTHING TO STEAL'), 0xffd15a) }
    await this.collect()
    this.showTurn(this.game_.turn)
    if (r.over) await this.end()
    else this.locked = false
  }

  /** Slides every card that has changed hands to where it now belongs. */
  private async collect() {
    const jobs: Promise<void>[] = []
    for (const symbol of this.game_.piles.flat()) for (const c of this.cards.filter((x) => this.game_.cards[x.i] === symbol)) {
      const s = this.spot(c)
      if (Math.abs(c.box.x - s.x) + Math.abs(c.box.y - s.y) < 1) { this.root.bringToTop(c.box); continue }
      c.box.disableInteractive()
      c.busy = true
      this.root.bringToTop(c.box)
      jobs.push(this.tween({ targets: c.box, ...s, duration: 420, ease: 'Cubic.inOut' }).then(() => { c.busy = false }))
    }
    await Promise.all(jobs)
    this.arrange()
  }

  private sparkle(x: number, y: number, tint: number) {
    const p = this.add.particles(x, y, 'dot', { speed: { min: 80, max: 320 }, lifespan: 600, scale: { start: 0.5, end: 0 }, tint: [tint, 0xffe9a8], blendMode: 'ADD', emitting: false })
    this.root.add(p)
    p.explode(22)
    this.time.delayedCall(800, () => p.destroy())
  }

  private async announce(words: string, color: number) {
    const band = this.add.rectangle(0, 0, this.halfW * 2 + 100, 200, 0x2b0f2a, 0.9).setScale(1, 0)
    const line = this.text(0, 0, words, 110, css(color)).setStroke('#4a0f22', 16).setAlpha(0)
    this.root.add([band, line])
    await this.tween({ targets: band, scaleY: 1, duration: 160 })
    this.tweens.add({ targets: line, alpha: 1, duration: 120 })
    await this.wait(1200)
    await this.tween({ targets: [band, line], alpha: 0, duration: 180 })
    band.destroy()
    line.destroy()
  }

  private async end() {
    this.finale = true
    const { loser, by } = outcome(this.game_)
    await this.wait(500)
    const dark = this.add.rectangle(0, 0, 4000, 4000, 0x1a0818, 0.8).setAlpha(0)
    this.root.add(dark)
    this.cards.forEach((c) => { this.root.bringToTop(c.box); this.tweens.killTweensOf(c.box) })
    this.tweens.add({ targets: dark, alpha: 1, duration: 400 })

    // The whole deck whirls up off the table and into one stack.
    const whirl = { t: 0 }
    const from = this.cards.map((c) => ({ x: c.box.x, y: c.box.y }))
    sfx.creak()
    await this.tween({
      targets: whirl, t: 1, duration: 1500, ease: 'Sine.inOut',
      onUpdate: () => this.cards.forEach((c, k) => {
        const a = (k / 24) * Math.PI * 2 + whirl.t * 9, r = 330 * Math.sin(Math.min(1, whirl.t * 1.6) * Math.PI * 0.5) * (1 - whirl.t ** 4), m = Math.min(1, whirl.t * 3)
        c.box.setPosition(from[k].x * (1 - m) + Math.cos(a) * r * m, from[k].y * (1 - m) + Math.sin(a) * r * m)
        c.box.setAngle(c.box.angle + 9).setScale(0.46 + 0.4 * m)
      }),
    })
    // Then one card for each pair it was lost by slaps down, or two for a draw.
    const n = loser === null ? 2 : by
    for (let k = 0; k < n; k++) {
      const c = this.cards[k], off = k - (n - 1) / 2, gap = Math.min(110, 800 / n)
      this.root.bringToTop(c.box)
      void this.tween({ targets: c.box, x: off * gap, y: 330 + Math.abs(off) * 4, angle: off * 5, scale: 1.05, duration: 190, ease: 'Quad.in' }).then(() => { sfx.deal(); buzz(25); this.cameras.main.shake(70, 0.004) })
      await this.wait(Math.max(90, 240 - n * 10))
    }
    await this.wait(700)
    this.verdict({
      angle: 0,
      color: loser === null ? 0xffd15a : SIDES[loser].hex,
      big: loser === null ? t('DRAW!') : t('{name} loses!', { name: SIDES[loser].name }),
      small: loser === null ? t('A dead heat') : t(by === 1 ? 'By {n} pair' : 'By {n} pairs', { n: by }),
      again: () => this.scene.restart({ starter: loser ?? undefined }),
    })
  }
}
