import { GAMES } from '../games'
import { SLICES_AND_SUSHI, type Food } from './food'
import type { Word } from './words'
import es from './es'
import id from './id'
import ja from './ja'
import th from './th'
import vi from './vi'
import zh from './zh'

/** One language: all of WORDS, what the foods are called, and each game's name and instructions, keyed by its scene. */
export interface Tongue {
  words: Record<Word, string>
  food: Record<Food, string>
  games: Record<string, { name: string; how: string[]; end: string }>
}
const TONGUES: Record<Exclude<Lang, 'en'>, Tongue> = { es, zh, th, vi, id, ja }

export type Lang = 'en' | 'es' | 'zh' | 'th' | 'vi' | 'id' | 'ja'
/** In the order they are offered, each called what its own speakers call it. */
export const LANGS: { key: Lang; name: string }[] = [
  { key: 'en', name: 'English' }, { key: 'es', name: 'Español' }, { key: 'zh', name: '简体中文' }, { key: 'th', name: 'ไทย' },
  { key: 'vi', name: 'Tiếng Việt' }, { key: 'id', name: 'Indonesia' }, { key: 'ja', name: '日本語' },
]
/** What stands in for the house lettering where it has no such letters. Vietnamese puts marks on so many that it has its own throughout. */
export const FONTS: Record<Lang, string> = {
  en: '"Lilita One"', es: '"Lilita One"', id: '"Lilita One"', vi: '"Party vi", "Lilita One"',
  th: '"Lilita One", "Party th"', zh: '"Lilita One", "Party zh"', ja: '"Lilita One", "Party ja"',
}
/** The tallest letters in each, so that nothing is cut off. */
export const TALL: Record<Lang, string> = { en: '|MÉqgy', es: '|MÉqgy', id: '|MÉqgy', vi: '|MỂỗqgỵ', th: '|MÉqgyปี้ที่ฎุญู', zh: '|MÉqgy国', ja: '|MÉqgy国' }

const KEY = 'party-table-lang'
let now: Lang = 'en'
try { now = LANGS.find((l) => l.key === localStorage.getItem(KEY))?.key ?? 'en' } catch { /* private mode, or a test: English */ }
export const lang = () => now
const html = () => { if (typeof document !== 'undefined') document.documentElement.lang = now === 'zh' ? 'zh-Hans' : now }
html()

type Vars = Record<string, string | number>
/** Where each line on the screen came from, so that it can be said again in another language, or measured against the English. */
let said = new Map<string, { word: Word; vars?: Vars }>()
let before = said

const fill = (line: string, vars?: Vars) => (vars ? line.replace(/\{(\w+)\}/g, (_, k: string) => String(vars[k])) : line)

/** A line in the language being played in. */
export function t(word: Word, vars?: Vars): string {
  const line = fill(now === 'en' ? word : TONGUES[now].words[word], vars)
  said.set(line, { word, vars })
  return line
}
/** The English for something t() said, or null if it never did. */
export function english(line: string): string | null {
  const from = said.get(line)
  if (!from) return null
  const vars = from.vars && Object.fromEntries(Object.entries(from.vars).map(([k, v]) => [k, typeof v === 'string' ? (english(v) ?? v) : v]))
  return fill(from.word, vars)
}
/** Changes the language. Words already on the screen are changed by passing them to again(). */
export function speak(to: Lang) {
  if (to === now) return
  now = to
  // Added to, because the language may change several times before the game behind is told.
  before = new Map([...before, ...said])
  said = new Map()
  try { localStorage.setItem(KEY, to) } catch { /* nothing to keep it in */ }
  html()
}
/** Something said in an earlier language, in this one. Anything else, such as a number, comes back as it is. */
export function again(line: string): string {
  const from = before.get(line)
  if (!from) return line
  return t(from.word, from.vars && Object.fromEntries(Object.entries(from.vars).map(([k, v]) => [k, typeof v === 'string' ? again(v) : v])))
}

export const food = (f: Food) => (now === 'en' ? SLICES_AND_SUSHI[f] : TONGUES[now].food[f])

export function game(scene: string) {
  return now === 'en' ? GAMES.find((g) => g.scene === scene)! : TONGUES[now].games[scene]
}

/** "Red", "Red & Blue", "Red, Blue & Green" */
export const list = (names: string[]) => (names.length === 1 ? names[0] : names.slice(0, -1).join(t(', ')) + t(' & ') + names[names.length - 1])
export const lost = (names: string[]) => (names.length === 1 ? t('{name} loses!', { name: names[0] }) : t('{names} lose!', { names: list(names) }))

/** Breaks a line to fit, between words even where the language writes none. `wide` measures a piece of it. */
export function wrap(line: string, max: number, wide: (s: string) => number): string {
  if (now !== 'th' && now !== 'zh' && now !== 'ja') {
    const rows = ['']
    for (const w of line.split(' ')) {
      const longer = rows.at(-1) ? `${rows.at(-1)} ${w}` : w
      if (rows.at(-1) && wide(longer) > max) rows.push(w)
      else rows[rows.length - 1] = longer
    }
    return rows.join('\n')
  }
  const bits: string[] = []
  // A line may not begin with a stop or a small kana, nor end with an opening bracket.
  for (const { segment: s } of new Intl.Segmenter(now, { granularity: 'word' }).segment(line)) {
    const last = bits.at(-1)
    if (last !== undefined && (/^[\s、。，．！？：；」』）》”’…!?,.:;)ーっゃゅょッャュョฯๆ]/.test(s) || /[「『（《“‘(]$/.test(last)
      // In Japanese the endings, all in hiragana, belong to the word before.
      || (now === 'ja' && /^[ぁ-ゖ]+$/.test(s) && !/[、。！？」：]$/.test(last)))) bits[bits.length - 1] += s
    else bits.push(s)
  }
  const rows = ['']
  for (const b of bits) {
    if (rows.at(-1) && wide((rows.at(-1) + b).trimEnd()) > max) rows.push(b.trimStart())
    else rows[rows.length - 1] += b
  }
  return rows.map((r) => r.trimEnd()).join('\n')
}
