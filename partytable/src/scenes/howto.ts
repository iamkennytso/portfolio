import * as Phaser from 'phaser'
import { FONTS, LANGS, TALL, game, lang, speak, t, wrap, type Lang } from '../lang'
import { letters } from '../lettering'
import { buzz, sfx } from '../sound'
import { Stage } from '../stage'
import { GAMES } from '../games'
import { save, table } from '../table'

const W = 900, INK = '#4a0f22'
type Part = Phaser.GameObjects.Text | Phaser.GameObjects.Image | Phaser.GameObjects.Graphics | Phaser.GameObjects.Container

/** One page of instructions over whichever game asked for it, which stands still until this is closed. The languages are here too. */
export class HowTo extends Stage {
  private high = 0
  private from = ''
  private page: Phaser.GameObjects.Container | null = null
  private closing = false

  constructor() { super('howto') }

  create({ from }: { from: string }) {
    this.from = from
    this.page = null
    this.closing = false
    this.root = this.add.container(0, 0)
    const shade = this.add.rectangle(0, 0, 4000, 4000, 0x05030a, 0.7).setInteractive()
    shade.on('pointerdown', () => { sfx.tap(); this.close() })
    this.root.add(shade)
    this.scale.on('resize', this.relayout, this)
    this.events.once('shutdown', () => this.scale.off('resize', this.relayout, this))
    this.instructions()
  }

  private close() {
    if (this.closing) return
    this.closing = true
    // A moment later, so that the game does not take this same tap for one of its own.
    this.time.delayedCall(80, () => { this.scene.resume(this.from); this.scene.stop() })
  }

  private instructions() {
    const { name: called, how, end: ends } = game(this.from), art = GAMES.find((g) => g.scene === this.from)!.art
    // Laid out from the top down, then centred, so a page is only as tall as its words.
    const parts: Part[] = []
    let y = 22
    const picture = this.add.image(-W / 2 + 135, y + 85, art)
    picture.setScale(Math.min(200 / picture.width, 170 / picture.height) * 1.15)
    const name = this.text(-W / 2 + 250, y + 85, called, 78, '#ffd9a0').setOrigin(0, 0.5)
    if (name.width > W - 290) name.setScale((W - 290) / name.width)
    parts.push(picture, name)
    y += 220
    how.forEach((step, i) => {
      const words = this.lines(-W / 2 + 130, y, step, W - 180, INK).setOrigin(0, 0).setAlign('left')
      const mid = y + words.height / 2
      const dot = this.add.graphics().fillStyle(0xffc93d).fillCircle(-W / 2 + 75, mid, 32)
      parts.push(dot, this.text(-W / 2 + 75, mid - 1, String(i + 1), 42, INK), words)
      y += words.height + 16
    })
    y += 6
    const end = this.lines(0, y + 18, ends, W - 130).setOrigin(0.5, 0)
    parts.push(this.add.graphics().fillStyle(0xe23a52).fillRoundedRect(-W / 2 + 36, y, W - 72, end.height + 36, 30), end)
    y += end.height + 36 + 66

    const key = () => (table.muted ? 'soundOff' : 'soundOn')
    const sound = this.img(-W / 2 + 84, y, key()).setInteractive({ useHandCursor: true })
    sound.on('pointerdown', () => { table.muted = !table.muted; save(); sound.setTexture(key()); buzz(10); sfx.tap() })
    const flag = this.img(W / 2 - 100, y, `flag-${lang()}`).setInteractive({ useHandCursor: true })
    flag.on('pointerdown', () => {
      buzz(10); sfx.tap()
      flag.disableInteractive()
      // Every name is written in its own letters.
      void Promise.all(LANGS.map((l) => letters(l.key))).then(() => { if (this.page && !this.closing) this.languages() })
    })
    parts.push(sound, this.pillButton(0, y, t('Got it!'), 0xffc93d, () => this.close()).setScale(1.25), flag)
    this.show(parts, y + 72, 212)
  }

  private languages() {
    const parts: Part[] = [this.text(0, 72, t('Language'), 70, '#ffd9a0')]
    LANGS.forEach((l, i) => {
      const mine = l.key === lang(), g = this.add.graphics()
      if (mine) g.fillStyle(0xe23a52).fillRoundedRect(-208, -61, 416, 122, 38)
      g.fillStyle(0x000000, 0.18).fillRoundedRect(-200, -47, 400, 106, 32)
      g.fillStyle(mine ? 0xffc93d : 0xffe3ae).fillRoundedRect(-200, -53, 400, 106, 32)
      const name = this.text(-52, 0, l.name, 46, INK).setOrigin(0, 0.5).setFontFamily(FONTS[l.key])
      name.style.setTestString(TALL[l.key])
      if (name.width > 240) name.setScale(240 / name.width)
      const last = i === LANGS.length - 1 && i % 2 === 0
      const row = this.add.container(last ? 0 : i % 2 ? 214 : -214, 222 + Math.floor(i / 2) * 134, [g, this.img(-124, 0, `flag-${l.key}`), name])
      row.setSize(400, 110).setInteractive({ useHandCursor: true })
      row.on('pointerdown', () => { buzz(10); sfx.tap(); this.pick(l.key) })
      parts.push(row)
    })
    this.show(parts, 222 + Math.ceil(LANGS.length / 2) * 134 - 40, 144)
  }

  private pick(to: Lang) {
    speak(to)
    this.instructions()
  }

  /** Words over as many lines as they need. */
  private lines(x: number, y: number, words: string, max: number, color?: string) {
    const line = this.text(x, y, '', 42, color), c = line.context
    line.style.syncFont(line.canvas, c)
    return line.setText(wrap(words, max - 12, (s) => c.measureText(s).width))
  }

  /** Puts these on a fresh page, in place of the last one. */
  private show(parts: Part[], high: number, head: number) {
    this.page?.destroy()
    this.high = high
    const back = this.add.graphics()
    back.fillStyle(0x000000, 0.35).fillRoundedRect(-W / 2, 12, W, high, 54)
    back.fillStyle(0xfff3dc).fillRoundedRect(-W / 2, 0, W, high, 54)
    // Wood, like the menu's table, because the pictures carry a shadow that would show on the page.
    back.fillStyle(0x4a2411).fillRoundedRect(-W / 2, 0, W, head, { tl: 54, tr: 54, bl: 0, br: 0 })
    back.lineStyle(10, 0xe23a52).strokeRoundedRect(-W / 2, 0, W, high, 54)
    // Stops taps on the page getting through to the shade behind it, which closes it.
    const catcher = this.add.zone(0, high / 2, W, high).setInteractive()
    const page = this.page = this.add.container(0, 0, [back, catcher, ...parts])
    this.root.add(page)
    page.iterate((o: Phaser.GameObjects.Container) => { o.y -= high / 2 })
    page.setScale(0.85).setAlpha(0)
    this.tweens.add({ targets: page, scale: 1, alpha: 1, duration: 220, ease: 'Back.out' })
    this.relayout()
  }

  protected relayout() {
    const { width: w, height: h } = this.scale
    this.root.setPosition(w / 2, h / 2).setScale(Math.min(w / (W + 60), h / (this.high + 40), (Math.min(w, h) / 1000) * 1.06))
  }
}
