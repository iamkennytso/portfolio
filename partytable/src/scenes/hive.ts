import * as Phaser from 'phaser'
import { stats } from '../analytics'
import { Duel } from '../duel'
import { t } from '../lang'
import { lay, newHive, patch, type HiveGame, type Who } from '../logic/hive'
import { buzz, sfx } from '../sound'
import { SIDES } from '../table'

/** Red and blue jellies on a honeycomb, and the bear who comes for whoever is shut in. */
const KIND = ['r', 'b']
const IMAGES = ['hive-table', 'hive-table-far', 'hive-board', 'hive-bear-shut', 'hive-bear-wide', 'hive-bear-full', ...KIND.flatMap((k) => [`hive-${k}`, `hive-${k}-scared`, `hive-${k}-happy`])]
export const HIVE_ART = IMAGES.map((k) => `art/${k}.webp`)

/** From the middle of a cell to its corner, as in the picture. */
const R = 69, WIDE = R * Math.sqrt(3), DEEP = R * 1.5
/** Pictures are bigger than the design size: the comb and the bear by 1.25, the jellies by 1.2. */
const BOARD_PIC = 0.8, JELLY = 0.84, BEAR = 0.8

interface Jelly { by: Who; cell: number; box: Phaser.GameObjects.Container; pic: Phaser.GameObjects.Image; face: string }

export class HoneySqueeze extends Duel {
  game_!: HiveGame
  private jellies: Jelly[] = []
  private locked = false

  constructor() { super('hive') }

  preload() { for (const k of IMAGES) this.load.image(k, `art/${k}.webp`) }

  create(data: { starter?: Who }) {
    this.stage('hive-table')
    stats.played(2)
    this.game_ = newHive(data.starter ?? (Math.random() < 0.5 ? 0 : 1))
    this.jellies = []
    this.locked = false
    this.board = this.add.container(0, 0, [this.add.image(0, 0, 'hive-board').setScale(BOARD_PIC)])
    this.game_.cells.forEach((_, cell) => {
      const { x, y } = this.spot(cell)
      // Round, so that where two meet the finger always gets the nearer one.
      const zone = this.add.zone(x, y, WIDE, WIDE).setInteractive({ hitArea: new Phaser.Geom.Circle(WIDE / 2, WIDE / 2, WIDE / 2), hitAreaCallback: Phaser.Geom.Circle.Contains, useHandCursor: true })
      zone.on('pointerdown', () => void this.tap(cell))
      this.board.add(zone)
    })
    this.root.add(this.board)
    this.layPlates(KIND.map((k) => 'hive-' + k), 0.5, this.game_.turn)
    this.relayout()
  }

  protected arrange() { this.fit(880, 830) }

  private spot(cell: number) { const { q, r } = this.game_.cells[cell]; return { x: (q + r / 2) * WIDE, y: r * DEEP } }

  private mood(j: Jelly, face: '' | '-scared' | '-happy') { j.face = face; j.pic.setTexture('hive-' + KIND[j.by] + face) }

  /** Any with only one way out are frightened and trembling, so nobody is caught without warning. */
  private worry() {
    for (const j of this.jellies) {
      const face = patch(this.game_, j.cell).room.length === 1 ? '-scared' : ''
      if (face === j.face) continue
      this.mood(j, face)
      this.tweens.killTweensOf(j.pic)
      j.pic.setPosition(0, 0).setScale(JELLY)
      if (face) { j.pic.setX(-3); this.tweens.add({ targets: j.pic, x: 3, duration: 60, yoyo: true, repeat: -1 }) }
    }
  }

  private async tap(cell: number) {
    if (this.locked) return
    const r = lay(this.game_, cell)
    if (r.kind === 'ignored') return
    if (r.kind === 'taken') {
      const j = this.jellies.find((o) => o.cell === cell)
      if (!j || this.tweens.getTweensOf(j.box).length) return
      sfx.miss()
      buzz(20)
      void this.tween({ targets: j.box, x: j.box.x + 9, duration: 45, yoyo: true, repeat: 2 }).then(() => j.box.setPosition(this.spot(cell).x, this.spot(cell).y))
      return
    }
    this.locked = true
    buzz(14)
    const { x, y } = this.spot(cell)
    const pic = this.add.image(0, 0, 'hive-' + KIND[r.by]).setScale(JELLY)
    const box = this.add.container(x, y, [pic]).setScale(1.7).setAlpha(0)
    this.board.add(box)
    this.jellies.push({ by: r.by, cell, box, pic, face: '' })
    await this.tween({ targets: box, scale: 1, alpha: 1, duration: 150, ease: 'Quad.in' })
    sfx.pop(r.by * 2)
    await this.tween({ targets: pic, scaleX: JELLY * 1.14, scaleY: JELLY * 0.86, duration: 60, yoyo: true })
    if (r.caught && r.loser !== null) return this.lose(r.caught, r.loser, r.by)
    this.worry()
    this.showTurn(this.game_.turn)
    this.locked = false
  }

  /** The bear leans in over the far edge, opens wide, and has everything that was shut in. */
  private async lose(caught: number[], loser: Who, by: Who) {
    this.lossBegins()
    this.showTurn(null)
    const eaten = this.jellies.filter((j) => caught.includes(j.cell))
    for (const j of this.jellies) {
      this.tweens.killTweensOf(j.pic)
      j.pic.setPosition(0, 0).setScale(JELLY)
      this.mood(j, eaten.includes(j) ? '-scared' : j.by === loser ? '' : '-happy')
    }
    eaten.forEach((j) => this.tweens.add({ targets: j.pic, x: { from: -5, to: 5 }, duration: 50, yoyo: true, repeat: -1 }))
    // A bright ring of honey round what was caught.
    const ring = this.add.graphics()
    const hexagon = (cell: number, r: number) => { const { x, y } = this.spot(cell); return Array.from({ length: 6 }, (_, k) => new Phaser.Math.Vector2(x + r * Math.sin(k * Math.PI / 3), y + r * Math.cos(k * Math.PI / 3))) }
    ring.fillStyle(0xfff3b0)
    caught.forEach((c) => ring.fillPoints(hexagon(c, R + 14), true))
    this.board.add(ring)
    eaten.forEach((j) => this.board.bringToTop(j.box))
    this.tweens.add({ targets: ring, alpha: 0.4, duration: 230, yoyo: true, repeat: -1 })
    sfx.sting()
    buzz([40, 40, 80])
    await this.wait(900)

    const mid = { x: 0, y: 0 }
    eaten.forEach((j) => { mid.x += j.box.x / eaten.length; mid.y += j.box.y / eaten.length })
    // His mouth is below the middle of his picture, so he stops short of them.
    const stop = Phaser.Math.Clamp(mid.y - 250, -420, 60)
    const bear = this.add.image(mid.x * 0.7, -1300, 'hive-bear-shut').setScale(BEAR * 1.05)
    this.board.add(bear)
    sfx.creak()
    await this.tween({ targets: bear, y: stop - 60, duration: 520, ease: 'Back.out' })
    await this.wait(260)
    bear.setTexture('hive-bear-wide')
    await this.tween({ targets: bear, y: stop, scale: BEAR * 1.2, duration: 160, ease: 'Back.out' })
    this.tweens.killTweensOf(ring)
    this.tweens.add({ targets: ring, alpha: 0, duration: 250 })
    const gap = Math.min(170, 900 / eaten.length)
    await Promise.all(eaten.map(async (j, k) => {
      await this.wait(k * gap)
      this.board.bringToTop(j.box)
      sfx.flip()
      await this.tween({ targets: j.box, x: bear.x, y: bear.y + 150, scale: 0.25, angle: k % 2 ? 200 : -200, duration: 260, ease: 'Quad.in' })
      j.box.setVisible(false)
      sfx.pop(k % 5)
      buzz(40)
    }))
    bear.setTexture('hive-bear-full')
    sfx.splat()
    this.cameras.main.shake(140, 0.01)
    await this.tween({ targets: bear, scaleX: BEAR * 1.35, scaleY: BEAR * 1.05, duration: 110, yoyo: true })
    this.tweens.add({ targets: bear, scaleX: BEAR * 1.27, duration: 150, yoyo: true, repeat: -1, ease: 'Sine.inOut' })
    await this.lossOver()
    this.verdict({
      angle: 0,
      color: SIDES[loser].hex,
      big: t('{name} loses!', { name: SIDES[loser].name }),
      small: by === loser ? t('Shut themselves in') : t('No way out of the honey'),
      shade: 0.6,
      again: () => this.scene.restart({ starter: loser }),
    })
  }
}
