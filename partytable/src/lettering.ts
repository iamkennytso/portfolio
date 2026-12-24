import * as Phaser from 'phaser'
import './fonts/fonts.css'
import { FONTS, LANGS, TALL, again, english, lang, type Lang } from './lang'

/** Fetches the letters of a language. Lettering is drawn once, so they have to be here first. */
export async function letters(key: Lang) {
  const name = LANGS.find((l) => l.key === key)!.name
  await Promise.all([`40px "Lilita One"`, `40px ${FONTS[key]}`].map((f) => document.fonts.load(f, name))).catch(() => {})
}

/**
 * A line of lettering that knows which language it is in. One that came from t() takes no more room than the English would,
 * near enough, by getting smaller, so a game laid out in English holds in all of them.
 */
export class Lettering extends Phaser.GameObjects.Text {
  private want = 0
  private busy = false
  private room = 0

  constructor(scene: Phaser.Scene, x: number, y: number, words: string, size: number, color: string) {
    super(scene, x, y, words, { fontFamily: FONTS[lang()], fontSize: size, color, align: 'center', resolution: 2, padding: { x: 6, y: 6 }, testString: TALL[lang()] })
    this.want = size
    this.fit()
  }

  // Phaser calls both of these while it is still making the thing, before there is a size to keep to.
  setText(words: string | string[]) {
    if (!this.want) return super.setText(words)
    if (words === this.text) return this
    super.setText(words)
    return this.fit()
  }
  setFontSize(size: string | number) {
    if (!this.want || typeof size !== 'number') return super.setFontSize(size)
    if (size === this.want) return this
    this.want = size
    return this.fit()
  }

  /** For lettering on something of a known width: that much, whatever the English takes. */
  within(room: number) {
    this.room = room
    return this.fit()
  }

  private fit() {
    if (this.busy) return this
    this.busy = true
    super.setFontSize(this.want)
    const line = this.text, short = lang() === 'en' || !line ? null : english(line)
    if (short !== null) {
      const wide = this.width
      super.setText(short)
      const most = this.room || Math.max(this.width * 1.15, this.want * 2.4)
      super.setText(line)
      if (wide > most) super.setFontSize(Math.floor((this.want * most) / wide))
    }
    this.busy = false
    return this
  }

  /** The same words again, now that the language has changed. */
  retell() {
    const words = again(this.text)
    this.style.setTestString(TALL[lang()])
    this.setFontFamily(FONTS[lang()])
    super.setText(words)
    return this.fit()
  }
}
