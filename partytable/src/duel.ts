import * as Phaser from 'phaser'
import { t } from './lang'
import type { Who } from './logic/memory'
import { Stage } from './stage'
import { SIDES } from './table'

/** The two players sit side by side, so both plates are along the near edge. */
const PLATE_X = [-200, 200]
interface Plate { box: Phaser.GameObjects.Container; back: Phaser.GameObjects.Graphics; name: Phaser.GameObjects.Text; icon: Phaser.GameObjects.Image }

/** A game for Red against Blue on one shared board, with a name plate each that says whose turn it is. */
export abstract class Duel extends Stage {
  protected board!: Phaser.GameObjects.Container
  private plates: Plate[] = []

  /** Puts the plates down, each with this picture of what they play. */
  protected layPlates(icons: string[], size: number, turn: Who) {
    this.plates = icons.map((key) => {
      const back = this.add.graphics()
      const icon = this.add.image(-132, -2, key).setScale(size)
      const name = this.text(30, 0, '', 46).within(250)
      const box = this.add.container(0, 0, [back, icon, name])
      this.root.add(box)
      return { box, back, name, icon }
    })
    this.showTurn(turn)
  }

  /** The board takes all the room above the plates, and no more than the width. */
  protected fit(wide: number, high: number, most = 1.24) {
    const size = Math.min(most, (this.halfW * 2 - 16) / wide, (this.halfH * 2 - 135) / high)
    this.board.setScale(size).setPosition(0, this.halfH > this.halfW * 1.4 ? -50 : -60)
    this.plates.forEach((plate, p) => plate.box.setPosition(PLATE_X[p], this.halfH - 58))
  }

  protected showTurn(turn: Who | null) {
    this.plates.forEach((plate, p) => {
      const on = p === turn, color = SIDES[p].hex
      plate.back.clear()
      if (on) plate.back.fillStyle(0xffe08a, 0.65).fillRoundedRect(-200, -58, 400, 116, 38)
      plate.back.fillStyle(0x000000, 0.35).fillRoundedRect(-192, -42, 384, 96, 30)
      plate.back.fillStyle(on ? 0xfff8ea : 0xb9ab98).fillRoundedRect(-192, -48, 384, 96, 30)
      plate.back.fillStyle(color).fillRoundedRect(-183, -39, 366, 78, 22)
      plate.back.fillStyle(0x2b0f2a, on ? 0.08 : 0.62).fillRoundedRect(-183, -39, 366, 78, 22)
      // The piece sits on its own light disc, or it would vanish into its own colour.
      plate.back.fillStyle(0xfff4dc, on ? 1 : 0.45).fillCircle(-132, 0, 36)
      plate.name.setText(on ? t('{name}\'s turn', { name: SIDES[p].name }) : SIDES[p].name).setFontSize(on ? 46 : 38).setStroke('#2b0f2a', 9).setAlpha(on || turn === null ? 1 : 0.6)
      plate.icon.setAlpha(on || turn === null ? 1 : 0.6)
    })
  }
}
