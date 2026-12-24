import { t } from './lang'
import type { Word } from './lang/words'

/** A colour, which is also what its player is called, in whichever language is being played. */
const player = (word: Word, hex: number) => ({ get name() { return t(word) }, hex })
/** The two sides in a two-player game: the one on the left, then the one on the right. */
export const SIDES = [player('Red', 0xff4d5e), player('Blue', 0x3fa7ff)]
/** Everyone round the table, in the games that go round it. The first two are the two sides. */
export const PLAYERS = [
  ...SIDES, player('Yellow', 0xffc93d), player('Green', 0x4ecb71),
  player('Purple', 0xb07cff), player('Orange', 0xff8c3a), player('Pink', 0xff8fc8), player('Teal', 0x2fc9c0),
]
export const css = (hex: number) => '#' + hex.toString(16).padStart(6, '0')

const KEY = 'party-table-muted'
export const table = { muted: false }
try { table.muted = localStorage.getItem(KEY) === '1' } catch { /* private mode: start with sound on */ }
export function save() {
  try { localStorage.setItem(KEY, table.muted ? '1' : '0') } catch { /* nothing to keep it in */ }
}
