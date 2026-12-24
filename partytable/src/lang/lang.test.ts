import { afterEach, describe, expect, it } from 'vitest'
import { GAMES } from '../games'
import letters from '../fonts/letters.json'
import { FOODS, SLICES_AND_SUSHI } from './food'
import { LANGS, again, english, food, game, list, lost, speak, t, wrap } from './index'
import { WORDS, type Word } from './words'

const slots = (s: string) => (s.match(/\{\w+\}/g) ?? []).sort()
const others = LANGS.filter((l) => l.key !== 'en')
afterEach(() => speak('en'))

describe.each(others)('$name', ({ key }) => {
  const words = Object.keys(WORDS) as Word[]
  /** Everything it says, as it is written on the screen. */
  const all = () => [...words.map((w) => t(w)), ...FOODS.map(food), ...GAMES.flatMap((g) => { const x = game(g.scene); return [x.name, ...x.how, x.end] })]

  it('says everything, with the same blanks to fill', () => {
    speak(key)
    for (const w of words) { expect(t(w), w).not.toBe(''); expect(slots(t(w)), w).toEqual(slots(w)) }
    for (const f of FOODS) expect(food(f), f).toBeTruthy()
    for (const g of GAMES) { expect(game(g.scene).name).toBeTruthy(); expect(game(g.scene).how.length, g.scene).toBe(g.how.length); expect(game(g.scene).end).toBeTruthy() }
  })
  // If this fails, run art3d/fonts.py again.
  it('has lettering for all of it', () => {
    speak(key)
    const has = new Set((letters as Record<string, string>)[key] ?? '')
    const latin = key === 'vi' ? (c: string) => c <= ' ' : (c: string) => c <= 'ÿ' || '’“”…'.includes(c)
    expect([...new Set(all().join(''))].filter((c) => !latin(c) && !has.has(c))).toEqual([])
  })
})

it('changes what is already on the screen', () => {
  const turn = t('{name}\'s turn', { name: t('Red') })
  speak('es')
  expect(again(turn)).toBe('Le toca a Rojo')
  expect(again('12')).toBe('12')
  expect(english('Le toca a Rojo')).toBe('Red\'s turn')
  speak('th')
  speak('id')
  expect(again('Le toca a Rojo')).toBe('Giliran Merah')
  expect(again(turn)).toBe('Giliran Merah')
})
it('lists the losers', () => {
  expect(lost([t('Red')])).toBe('Red loses!')
  expect(list(['Red', 'Blue', 'Green'])).toBe('Red, Blue & Green')
  speak('ja')
  expect(lost([t('Red'), t('Blue')])).toBe('赤と青のまけ！')
})
it('knows every food', () => { for (const f of FOODS) expect(SLICES_AND_SUSHI[f], f).toBeTruthy(); expect(Object.keys(SLICES_AND_SUSHI).length).toBe(FOODS.length) })
it('breaks lines between words, even with no spaces, and never before a stop', () => {
  const wide = (s: string) => s.length
  expect(wrap('Take turns. Tap a slice', 12, wide)).toBe('Take turns.\nTap a slice')
  for (const k of ['ja', 'zh', 'th'] as const) {
    speak(k)
    for (const g of GAMES) for (const step of game(g.scene).how) {
      const rows = wrap(step, 14, wide).split('\n')
      expect(rows.join('').replace(/ /g, '')).toBe(step.replace(/ /g, ''))
      for (const r of rows) expect(r).not.toMatch(/^[、。，！？：ー」”ๆ]/)
    }
  }
})
