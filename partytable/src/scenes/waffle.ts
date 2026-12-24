import * as Phaser from 'phaser'
import { stats } from '../analytics'
import { Duel } from '../duel'
import { t } from '../lang'
import { COLS, ROWS, drop, newWaffle, type Pocket, type WaffleGame, type Who } from '../logic/waffle'
import { buzz, sfx } from '../sound'
import { SIDES } from '../table'

/** Red plays the strawberries, blue the blueberries. */
const KIND = ['r', 'b']
const IMAGES = ['waffle-table', 'waffle-table-far', 'waffle-board', 'waffle-cream', ...KIND.flatMap((k) => [`waffle-${k}`, `waffle-${k}-scared`, `waffle-${k}-happy`])]
export const WAFFLE_ART = IMAGES.map((k) => `art/${k}.webp`)

const CELL = 120
/** The waffle's and the cream's pictures are bigger than the design size, by 1.25. */
const BOARD_PIC = 0.8, BERRY = 0.68, CREAM = 0.4
/** Row 0 is the one nearest the players. */
const spot = ({ col, row }: Pocket) => ({ x: (col - (COLS - 1) / 2) * CELL, y: ((ROWS - 1) / 2 - row) * CELL })

interface Berry { by: Who; at: Pocket; box: Phaser.GameObjects.Container; pic: Phaser.GameObjects.Image }

export class WaffleFour extends Duel {
  game_!: WaffleGame
  private berries: Berry[] = []
  private locked = false

  constructor() { super('waffle') }

  preload() { for (const k of IMAGES) this.load.image(k, `art/${k}.webp`) }

  create(data: { starter?: Who }) {
    this.stage('waffle-table')
    stats.played(2)
    this.game_ = newWaffle(data.starter ?? (Math.random() < 0.5 ? 0 : 1))
    this.berries = []
    this.locked = false
    this.board = this.add.container(0, 0, [this.add.image(0, 0, 'waffle-board').setScale(BOARD_PIC)])
    for (let col = 0; col < COLS; col++) {
      // Anywhere up or down the column will do, and a little past the crust.
      const zone = this.add.zone(spot({ col, row: 0 }).x, 0, CELL, ROWS * CELL + 160).setInteractive({ useHandCursor: true })
      zone.on('pointerdown', () => void this.tap(col))
      this.board.add(zone)
    }
    this.root.add(this.board)
    this.layPlates(KIND.map((k) => 'waffle-' + k), 0.42, this.game_.turn)
    this.relayout()
  }

  protected arrange() { this.fit(915, 800) }

  private mood(b: Berry, face: '' | '-scared' | '-happy') { b.pic.setTexture('waffle-' + KIND[b.by] + face) }

  private async tap(col: number) {
    if (this.locked) return
    const r = drop(this.game_, col)
    if (r.kind === 'ignored') return
    if (r.kind === 'full') {
      const top = this.berries.find((b) => b.at.col === col && b.at.row === ROWS - 1)
      if (!top || this.tweens.getTweensOf(top.box).length) return
      sfx.miss()
      buzz(20)
      void this.tween({ targets: top.box, x: top.box.x + 10, duration: 45, yoyo: true, repeat: 2 }).then(() => top.box.setPosition(spot(top.at).x, spot(top.at).y))
      return
    }
    this.locked = true
    buzz(14)
    await this.roll(r.by, r.at)
    if (r.line) return this.lose(r.line, r.by)
    if (r.over) return this.draw()
    this.showTurn(this.game_.turn)
    this.locked = false
  }

  /** In over the far crust and down the column, quicker and quicker, with a bump at the bottom. */
  private async roll(by: Who, at: Pocket) {
    const pic = this.add.image(0, 0, 'waffle-' + KIND[by]).setScale(BERRY)
    const { x, y } = spot(at), top = spot({ col: at.col, row: ROWS }).y
    const box = this.add.container(x, top, [pic]).setScale(1.25).setAlpha(0)
    this.board.add(box)
    this.berries.push({ by, at, box, pic })
    sfx.tap()
    await this.tween({ targets: box, alpha: 1, duration: 70 })
    const time = 95 * Math.sqrt(ROWS - at.row) + 60
    await this.tween({ targets: box, y, duration: time, ease: 'Quad.in' })
    sfx.pop(at.row)
    buzz(20)
    void this.tween({ targets: box, scale: 1, duration: 110, ease: 'Quad.in' })
    await this.tween({ targets: pic, scaleX: BERRY * 1.16, scaleY: BERRY * 0.82, duration: 60, yoyo: true })
  }

  private async hop(b: Berry, height: number, duration: number) {
    const y = spot(b.at).y, at = { t: 0 }
    await this.tween({ targets: at, t: 1, duration, onUpdate: () => { const up = Math.sin(at.t * Math.PI); b.box.setY(y - height * up).setScale(1 + up * 0.3) } })
    b.box.setY(y).setScale(1)
  }

  /** A blob of whipped cream lands on each of these, one after another, faster and faster. */
  private async cream(on: Berry[], over: Berry[]) {
    const all = Math.min(1500, on.length * 130)
    await Promise.all(on.map(async (b, k) => {
      await this.wait(all * Math.sqrt(k / on.length))
      const { x, y } = spot(b.at)
      const blob = this.add.image(x, y - 260, 'waffle-cream').setScale(CREAM * 1.9).setAngle(Math.random() * 360).setAlpha(0)
      this.board.add(blob)
      over.forEach((o) => this.board.bringToTop(o.box))
      this.tweens.add({ targets: blob, alpha: 1, duration: 60 })
      await this.tween({ targets: blob, y, scale: CREAM, duration: 210, ease: 'Quad.in' })
      sfx.pop(k % 5)
      buzz(18)
      this.cameras.main.shake(60, 0.004)
      await this.tween({ targets: blob, scaleX: CREAM * 1.3, scaleY: CREAM * 0.85, duration: 70, yoyo: true })
    }))
  }

  private async lose(line: Pocket[], winner: Who) {
    this.lossBegins()
    const loser = (1 - winner) as Who
    const win = line.map((p) => this.berries.find((b) => b.at.col === p.col && b.at.row === p.row)!)
    const lost = this.berries.filter((b) => b.by === loser)
    this.showTurn(null)
    win.forEach((b) => { this.mood(b, '-happy'); this.board.bringToTop(b.box) })
    lost.forEach((b) => this.mood(b, '-scared'))
    sfx.match()
    buzz([30, 40, 30])
    // A warm glow in every pocket of the winning row, under all the berries.
    const glow = this.add.graphics()
    line.forEach((p) => { const { x, y } = spot(p); glow.fillStyle(0xfff3b0, 0.95).fillRoundedRect(x - 58, y - 58, 116, 116, 24) })
    this.board.addAt(glow, Math.min(...this.berries.map((b) => this.board.getIndex(b.box))))
    this.tweens.add({ targets: glow, alpha: 0.45, duration: 260, yoyo: true, repeat: -1 })
    await Promise.all(win.map(async (b, k) => { await this.wait(k * 110); sfx.pop(k * 2); await this.hop(b, 60, 280) }))
    await this.wait(250)
    await this.cream([...lost].sort(() => Math.random() - 0.5), win)
    sfx.splat()
    win.forEach((b, k) => this.tweens.add({ targets: b.box, y: b.box.y - 14, angle: k % 2 ? 9 : -9, duration: 240, yoyo: true, repeat: -1, ease: 'Sine.inOut' }))
    await this.lossOver()
    this.verdict({
      angle: 0,
      color: SIDES[loser].hex,
      big: t('{name} loses!', { name: SIDES[loser].name }),
      small: t('{name} got four in a row', { name: SIDES[winner].name }),
      shade: 0.6,
      again: () => this.scene.restart({ starter: loser }),
    })
  }

  /** Not a pocket left and nobody did it: cream for everyone. */
  private async draw() {
    this.lossBegins()
    this.showTurn(null)
    this.berries.forEach((b) => this.mood(b, '-scared'))
    sfx.sting()
    await this.wait(500)
    await this.cream([...this.berries].sort(() => Math.random() - 0.5), [])
    await this.lossOver()
    this.verdict({ angle: 0, color: 0xffd15a, big: t('DRAW!'), small: t('Not a pocket left'), shade: 0.6, again: () => this.scene.restart({}) })
  }
}
