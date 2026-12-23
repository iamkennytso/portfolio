import * as Phaser from 'phaser'
import { PX, paintCommon } from './art'
import { buzz, sfx } from './sound'
import { css, save, table } from './table'

/** How long losing takes in every game, from the moment it is settled to the end card. */
export const LOSS = 2800

export const DISPLAY = '"Lilita One"'

/**
 * Every screen draws in a 1000 by 1000 space centred on 0,0, scaled to fit the shorter side, so folding or
 * unfolding the phone only moves things. halfW and halfH are the edges of the real screen in that space.
 */
export abstract class Stage extends Phaser.Scene {
  root!: Phaser.GameObjects.Container
  halfW = 500
  halfH = 500
  private lostAt = 0
  private backdrop!: Phaser.GameObjects.Image
  private plate: Phaser.GameObjects.Image | null = null
  private corners: Phaser.GameObjects.Image[] = []

  protected stage(background: string, home = true) {
    paintCommon(this)
    // A rendered scene comes with a blurred copy of itself, for windows wider than the picture.
    const rendered = this.textures.exists(background + '-far')
    this.backdrop = this.add.image(0, 0, rendered ? background + '-far' : background)
    this.root = this.add.container(0, 0)
    this.plate = rendered && background !== 'croc' ? this.add.image(0, 0, background) : null
    if (this.plate) this.root.add(this.plate.setScale(1350 / this.plate.width))
    const sound = this.button(table.muted ? 'soundOff' : 'soundOn', () => {
      table.muted = !table.muted
      save()
      sound.setTexture(table.muted ? 'soundOff' : 'soundOn')
    })
    this.corners = [sound]
    if (home) this.corners.push(this.button('home', () => this.scene.start('menu')))
    this.scale.on('resize', this.relayout, this)
    this.events.once('shutdown', () => this.scale.off('resize', this.relayout, this))
    this.cameras.main.fadeIn(250, 0, 0, 0)
  }

  /** Called by each screen once it has made its things, and again on every fold or turn. */
  protected relayout() {
    const { width: w, height: h } = this.scale
    const unit = Math.min(w, h) / 1000
    this.halfW = w / 2 / unit
    this.halfH = h / 2 / unit
    this.root.setPosition(w / 2, h / 2).setScale(unit)
    this.backdrop.setPosition(w / 2, h / 2).setDisplaySize(Math.max(w, h), Math.max(w, h))
    this.corners[0].setPosition(this.halfW - 52, this.halfH - 50)
    this.corners[1]?.setPosition(-this.halfW + 52, this.halfH - 50)
    this.arrange()
  }
  protected arrange() {}

  img(x: number, y: number, key: string) { return this.add.image(x, y, key).setScale(PX) }

  text(x: number, y: number, words: string, size: number, color = '#fff6e6', font = DISPLAY) {
    return this.add.text(x, y, words, { fontFamily: font, fontSize: size, color, align: 'center', resolution: 2, padding: { x: 6, y: 6 } }).setOrigin(0.5)
  }

  button(key: string, go: () => void) {
    const b = this.img(0, 0, key).setInteractive({ useHandCursor: true })
    b.on('pointerdown', () => { buzz(10); sfx.tap(); go() })
    this.root.add(b)
    return b
  }

  pillButton(x: number, y: number, words: string, color: number, go: () => void) {
    const g = this.add.graphics()
    g.fillStyle(0x000000, 0.35).fillRoundedRect(-115, -33, 230, 74, 36)
    g.fillStyle(color).fillRoundedRect(-115, -38, 230, 72, 36)
    g.fillStyle(0xffffff, 0.25).fillRoundedRect(-95, -32, 190, 16, 8)
    const c = this.add.container(x, y, [g, this.text(0, -2, words, 36, '#1b1020')])
    c.setSize(230, 80).setInteractive({ useHandCursor: true })
    c.on('pointerdown', () => { buzz(10); sfx.tap(); go() })
    return c
  }

  wait(ms: number) { return new Promise<void>((done) => this.time.delayedCall(ms, () => done())) }
  tween(cfg: Phaser.Types.Tweens.TweenBuilderConfig) {
    return new Promise<void>((done) => this.tweens.add({ ...cfg, onComplete: () => done() }))
  }

  /** Starts the clock on a losing cutscene. The scene plays its part, then lossOver waits out the rest, so every game takes the same time. */
  lossBegins() { this.lostAt = this.time.now }
  lossOver() { return this.wait(Math.max(0, this.lostAt + LOSS - this.time.now)) }

  /** The end card. Turned to face the loser when the game knows who that is, otherwise written both ways up. */
  verdict(o: { angle: number | null; color: number; big: string; small: string; shade?: number; again: () => void }) {
    const shade = this.add.rectangle(0, 0, 4000, 4000, 0x05030a, o.shade ?? 0.72).setInteractive()
    const rays = this.add.graphics()
    for (let i = 0; i < 14; i++) {
      const a = (i / 14) * Math.PI * 2
      rays.fillStyle(o.color, 0.16).fillTriangle(0, 0, Math.cos(a) * 1700, Math.sin(a) * 1700, Math.cos(a + 0.22) * 1700, Math.sin(a + 0.22) * 1700)
    }
    this.tweens.add({ targets: rays, angle: 360, duration: 40000, repeat: -1 })
    const words = (y: number) => {
      const big = this.text(0, y, o.big, 170, css(o.color)).setStroke('#1b1020', 18)
      if (big.width > 860) big.setFontSize((170 * 860) / big.width)
      return [big, this.text(0, y + 130, o.small, 44)]
    }
    const both = o.angle === null, y = both ? 0 : 160
    const card = this.add.container(0, 0, [
      this.pillButton(-135, y, 'Again', o.color, o.again),
      this.pillButton(135, y, 'Back', 0xfff0d0, () => this.scene.start('menu')),
      ...(both ? [0, 180].map((a) => this.add.container(0, 0, words(175)).setAngle(a)) : words(-110)),
    ]).setAngle(o.angle ?? 0).setScale(0.2)
    this.root.add([shade, rays, card])
    shade.setAlpha(0)
    this.tweens.add({ targets: shade, alpha: 1, duration: 200 })
    this.tweens.add({ targets: card, scale: 1, duration: 450, ease: 'Back.out' })
    sfx.drink()
    buzz([60, 60, 60, 60, 200])
  }
}
