import { expect, test } from 'vitest'
import { GAMES } from './games'

test('every game on the menu is a scene with a page of instructions', () => {
  const files = import.meta.glob<string>('./scenes/*.ts', { query: '?raw', import: 'default', eager: true })
  const scenes = Object.values(files).map((code) => /super\('(\w+)'\)/.exec(code)?.[1])
  expect(GAMES.map((g) => g.scene).sort()).toEqual(scenes.filter((s) => s !== 'menu' && s !== 'howto').sort())
  for (const g of GAMES) {
    expect(g.how.length).toBeGreaterThanOrEqual(3)
    expect(g.how.length).toBeLessThanOrEqual(4)
    expect(g.end).not.toBe('')
  }
})
