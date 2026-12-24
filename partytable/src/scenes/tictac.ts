import * as Phaser from 'phaser'
import { stats } from '../analytics'
import { paint } from '../art'
import { doomed, newTac, place, type TacGame, type Who } from '../logic/tictac'
import { buzz, sfx } from '../sound'
import { Duel } from '../duel'
import { SIDES } from '../table'
import { t } from '../lang'

/** Red plays the crossed cherry sticks, blue the ring sweets. */
const KIND = ['x', 'o']
const IMAGES = ['tictac-table', 'tictac-table-far', 'tictac-board', 'tictac-shake', ...KIND.flatMap((k) => [`tictac-${k}`, `tictac-${k}-scared`, `tictac-${k}-happy`])]
export const TICTAC_ART = IMAGES.map((k) => `art/${k}.webp`)

const CELL = 230
/** Pictures are bigger than the design size: the napkin by 1.25, the pieces and the glass by 1.5. */
const BOARD_PIC = 0.8, PIECE = 0.62, GLASS = 0.82
const spot = (cell: number) => ({ x: ((cell % 3) - 1) * CELL, y: (Math.floor(cell / 3) - 1) * CELL })

interface Piece { by: Who; cell: number; box: Phaser.GameObjects.Container; pic: Phaser.GameObjects.Image }

export class CandyTacToe extends Duel {
  game_!: TacGame
  private pieces: Piece[] = []
  private locked = false

  constructor() { super('tictac') }

  preload() { for (const k of IMAGES) this.load.image(k, `art/${k}.webp`) }

  create(data: { starter?: Who }) {
    this.stage('tictac-table')
    stats.played(2)
    paint(this, 'tictac-bubble', 40, 40, (c) => {
      c.beginPath(); c.arc(20, 20, 17, 0, Math.PI * 2); c.fillStyle = 'rgba(255,255,255,.3)'; c.fill(); c.lineWidth = 4; c.strokeStyle = '#fff'; c.stroke()
      c.beginPath(); c.arc(13, 13, 4, 0, Math.PI * 2); c.fillStyle = '#fff'; c.fill()
    })
    this.game_ = newTac(data.starter ?? (Math.random() < 0.5 ? 0 : 1))
    this.pieces = []
    this.locked = false
    this.board = this.add.container(0, 0, [this.add.image(0, 0, 'tictac-board').setScale(BOARD_PIC)])
    for (let cell = 0; cell < 9; cell++) {
      const zone = this.add.zone(spot(cell).x, spot(cell).y, CELL, CELL).setInteractive({ useHandCursor: true })
      zone.on('pointerdown', () => void this.tap(cell))
      this.board.add(zone)
    }
    this.root.add(this.board)
    this.layPlates(KIND.map((k) => 'tictac-' + k), 0.3, this.game_.turn)
    this.relayout()
  }

  protected arrange() { this.fit(790, 790) }

  private addPiece(by: Who, cell: number) {
    const pic = this.add.image(0, 0, 'tictac-' + KIND[by]).setScale(PIECE)
    const box = this.add.container(spot(cell).x, spot(cell).y, [pic])
    this.board.add(box)
    const piece = { by, cell, box, pic }
    this.pieces.push(piece)
    return piece
  }

  private mood(p: Piece, face: '' | '-scared' | '-happy') { p.pic.setTexture('tictac-' + KIND[p.by] + face) }

  private calm(p: Piece) {
    this.tweens.killTweensOf(p.pic)
    p.pic.setPosition(0, 0).setAngle(0).setAlpha(1).setScale(PIECE)
    this.mood(p, '')
  }

  /** The piece that goes next is a ghost of itself, frightened and trembling, but still plainly what it is. */
  private markDoomed() {
    const cell = doomed(this.game_)
    for (const p of this.pieces) {
      this.calm(p)
      if (p.cell !== cell) continue
      this.mood(p, '-scared')
      p.pic.setAlpha(0.35).setScale(PIECE * 0.92).setPosition(-5, 0).setAngle(-6)
      this.tweens.add({ targets: p.pic, x: 5, duration: 55, yoyo: true, repeat: -1 })
      this.tweens.add({ targets: p.pic, angle: 6, duration: 90, yoyo: true, repeat: -1 })
    }
  }

  private shake(p: Piece) {
    if (this.tweens.getTweensOf(p.box).length) return
    sfx.miss()
    buzz(20)
    void this.tween({ targets: p.box, x: p.box.x + 13, duration: 45, yoyo: true, repeat: 2 }).then(() => p.box.setPosition(spot(p.cell).x, spot(p.cell).y))
  }

  private async tap(cell: number) {
    if (this.locked) return
    const r = place(this.game_, cell)
    if (r.kind === 'ignored') return
    if (r.kind === 'taken') {
      const p = this.pieces.find((x) => x.cell === cell)
      if (p) this.shake(p)
      return
    }
    this.locked = true
    buzz(14)
    this.pieces.forEach((p) => { if (p.cell !== r.erased) this.calm(p) })
    const old = this.pieces.find((p) => p.cell === r.erased)
    if (old) {
      this.pieces.splice(this.pieces.indexOf(old), 1)
      void this.fizz(old)
      await this.wait(150)
    }
    await this.drop(this.addPiece(r.by, cell))
    if (r.line) return this.lose(r.line, r.by)
    if (r.over) return this.draw()
    this.showTurn(this.game_.turn)
    this.markDoomed()
    this.locked = false
  }

  private async drop(p: Piece) {
    p.box.setScale(1.7).setAlpha(0)
    await this.tween({ targets: p.box, scale: 1, alpha: 1, duration: 150, ease: 'Quad.in' })
    sfx.pop(p.by * 2)
    await this.tween({ targets: p.pic, scaleX: PIECE * 1.16, scaleY: PIECE * 0.84, duration: 60, yoyo: true })
  }

  private bubbles(x: number, y: number, tint: number, n: number) {
    const e = this.add.particles(x, y, 'tictac-bubble', { speed: { min: 60, max: 290 }, lifespan: { min: 300, max: 650 }, scale: { start: 1, end: 0.15 }, alpha: { start: 1, end: 0 }, gravityY: -260, tint: [tint, 0xffffff], emitting: false })
    this.board.add(e)
    e.explode(n)
    this.time.delayedCall(800, () => e.destroy())
  }

  /** The oldest one fizzes away like sherbet. */
  private async fizz(p: Piece) {
    this.calm(p)
    this.mood(p, '-scared')
    this.bubbles(p.box.x, p.box.y, SIDES[p.by].hex, 30)
    sfx.pop(0)
    sfx.flip()
    await this.tween({ targets: p.box, scale: 1.2, duration: 70 })
    await this.tween({ targets: p.box, scale: 0, angle: p.by ? 140 : -140, alpha: 0.4, duration: 180, ease: 'Quad.in' })
    p.box.destroy()
  }

  private async hop(p: Piece, x: number, y: number, height: number, duration: number) {
    const x0 = p.box.x, y0 = p.box.y, at = { t: 0 }
    await this.tween({
      targets: at, t: 1, duration,
      onUpdate: () => {
        const up = Math.sin(at.t * Math.PI)
        p.box.setPosition(x0 + (x - x0) * at.t, y0 + (y - y0) * at.t - height * up).setScale(1 + up * 0.35)
      },
    })
    p.box.setPosition(x, y).setScale(1)
  }

  /** A milkshake glass rolls in at the top of the napkin and pours it full of one flavour, under whoever is left standing. */
  private async flood(color: number, over: Piece[]) {
    const pool = this.add.graphics()
    const glass = this.add.image(0, -200, 'tictac-shake').setScale(0).setAngle(180)
    this.board.add(pool)
    over.forEach((p) => this.board.bringToTop(p.box))
    // Held over everybody to pour, then whisked off so the winners can be seen.
    this.board.add(glass)
    sfx.creak()
    await this.tween({ targets: glass, scale: GLASS * 1.25, duration: 160, ease: 'Back.out' })
    await this.tween({ targets: glass, angle: 24, x: 90, y: -250, duration: 260, ease: 'Back.out' })
    sfx.splash()
    buzz(120)
    this.tweens.add({ targets: glass, y: -900, angle: 50, alpha: 0, delay: 250, duration: 320, ease: 'Back.in' })
    const at = { t: 0 }
    await this.tween({
      targets: at, t: 1, duration: 620, ease: 'Sine.out',
      onUpdate: () => {
        pool.clear()
        const blob = (grow: number, fill: number, alpha: number) => {
          const cx = 60 * (1 - at.t), cy = -150 + 160 * at.t, size = at.t * 520 * grow
          const points = Array.from({ length: 48 }, (_, i) => {
            const a = (i / 48) * Math.PI * 2, wob = 1 + 0.09 * Math.sin(a * 5 + 1) + 0.06 * Math.sin(a * 9 + at.t * 7)
            return new Phaser.Math.Vector2(cx + Math.cos(a) * size * wob, cy + Math.sin(a) * size * wob)
          })
          pool.fillStyle(fill, alpha).fillPoints(points, true)
        }
        blob(1.05, 0xffffff, 0.5)
        blob(1, color, 0.86)
        blob(0.62, 0xffffff, 0.1)
      },
    })
    this.bubbles(0, 0, color, 26)
    const sprinkles = this.add.particles(0, 0, 'sprinkle', { speed: { min: 120, max: 420 }, lifespan: 900, rotate: { min: 0, max: 360 }, scale: 0.55, tint: [0xffffff, 0xffd15a, 0x7be0d0, 0xb07cff], emitting: false })
    this.board.add(sprinkles)
    over.forEach((p) => this.board.bringToTop(p.box))
    sprinkles.explode(34)
  }

  private async lose(line: number[], winner: Who) {
    this.lossBegins()
    const loser = (1 - winner) as Who
    const win = line.map((c) => this.pieces.find((p) => p.cell === c)!)
    const lost = this.pieces.filter((p) => p.by === loser)
    this.showTurn(null)
    win.forEach((p) => { this.mood(p, '-happy'); this.board.bringToTop(p.box) })
    lost.forEach((p) => this.mood(p, '-scared'))
    sfx.match()
    buzz([30, 40, 30])
    const a = spot(line[0]), b = spot(line[2])
    const stroke = this.add.graphics().lineStyle(104, 0xffffff, 0.95).lineBetween(a.x, a.y, b.x, b.y).lineStyle(74, SIDES[winner].hex, 1).lineBetween(a.x, a.y, b.x, b.y)
    // Under every piece, over the napkin.
    this.board.addAt(stroke, Math.min(...this.pieces.map((p) => this.board.getIndex(p.box))))
    // A wave along the line.
    await Promise.all(win.map(async (p, k) => { await this.wait(k * 90); await this.hop(p, p.box.x, p.box.y, 70, 260) }))
    await this.wait(80)
    this.tweens.add({ targets: stroke, alpha: 0, duration: 200 })
    // Each winner bounces onto one of theirs and sends it off the table.
    await Promise.all(win.map(async (p, k) => {
      await this.wait(k * 190)
      const t = lost[k]
      if (!t) return this.hop(p, p.box.x, p.box.y, 110, 330)
      const x = t.box.x, y = t.box.y
      this.board.bringToTop(p.box)
      await this.hop(p, x, y, 150, 330)
      sfx.splat()
      buzz(60)
      this.cameras.main.shake(90, 0.008)
      this.bubbles(x, y, SIDES[loser].hex, 12)
      const dir = x === 0 ? (k % 2 ? 1 : -1) : Math.sign(x)
      this.tweens.add({ targets: t.box, x: dir * 1500, y: y + (Math.sign(y) || 0.4) * 800, angle: dir * 720, scale: 1.8, duration: 620, ease: 'Sine.in' })
    }))
    await this.flood(SIDES[winner].hex, win)
    win.forEach((p, k) => this.tweens.add({ targets: p.box, y: p.box.y - 16, angle: k % 2 ? 9 : -9, duration: 240, yoyo: true, repeat: -1, ease: 'Sine.inOut' }))
    await this.lossOver()
    this.verdict({
      angle: 0,
      color: SIDES[loser].hex,
      big: t('{name} loses!', { name: SIDES[loser].name }),
      small: t('{name} got three in a row', { name: SIDES[winner].name }),
      shade: 0.6,
      again: () => this.scene.restart({ starter: loser }),
    })
  }

  /** Forty pieces and nobody did it: everything goes under strawberry milkshake. */
  private async draw() {
    this.lossBegins()
    this.showTurn(null)
    this.pieces.forEach((p) => { this.calm(p); this.mood(p, '-scared') })
    sfx.sting()
    await this.wait(500)
    await this.flood(0xff8fc8, this.pieces)
    this.pieces.forEach((p, k) => this.tweens.add({ targets: p.box, angle: k % 2 ? 14 : -14, y: p.box.y - 12, duration: 280, yoyo: true, repeat: -1 }))
    await this.lossOver()
    this.verdict({ angle: 0, color: 0xffd15a, big: t('DRAW!'), small: t('Forty pieces. Sweet and even'), shade: 0.6, again: () => this.scene.restart({}) })
  }
}
