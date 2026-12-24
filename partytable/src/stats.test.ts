import { beforeEach, expect, test } from 'vitest'
import { Stats } from './stats'

let sent: [string, Record<string, unknown>][], now: number, kept: Map<string, string>
const make = () => new Stats((e, a) => sent.push([e, a]), () => now, {
  getItem: (k) => kept.get(k) ?? null, setItem: (k, v) => void kept.set(k, v), removeItem: (k) => void kept.delete(k),
})
beforeEach(() => { sent = []; now = 0; kept = new Map() })

test('a game played to the end, then again', () => {
  const s = make()
  s.opened('pour'); now += 4000
  s.played(3); now += 30_000
  s.over(); s.over(); now += 5000
  s.opened('pour'); s.played(3); now += 10_000
  s.over(); s.left()
  expect(sent).toEqual([
    ['game_start', { game: 'pour', round: 1, players: 3 }],
    ['game_end', { game: 'pour', round: 1, players: 3, seconds: 30 }],
    ['game_start', { game: 'pour', round: 2, players: 3 }],
    ['game_replay', { game: 'pour', round: 2, players: 3, seconds_between: 5 }],
    ['game_end', { game: 'pour', round: 2, players: 3, seconds: 10 }],
  ])
})

test('going home early is a quit, before or after it starts, and coming back is not a replay', () => {
  const s = make()
  s.opened('doors'); now += 2000; s.left(); s.left()
  s.opened('croc'); s.played(); now += 7000; s.left()
  s.opened('croc'); s.played()
  expect(sent).toEqual([
    ['game_quit', { game: 'doors', round: 0, stage: 'setup', seconds: 2, how: 'home' }],
    ['game_start', { game: 'croc', round: 1 }],
    ['game_quit', { game: 'croc', round: 1, stage: 'playing', seconds: 7, how: 'home' }],
    ['game_start', { game: 'croc', round: 1 }],
  ])
})

test('time out of sight does not count, and coming back is no quit', () => {
  const s = make()
  s.opened('hive'); s.played(2); now += 5000
  s.hidden(); now += 600_000; s.visible(); now += 5000
  s.over()
  expect(sent.at(-1)).toEqual(['game_end', { game: 'hive', round: 1, players: 2, seconds: 10 }])
  expect(kept.size).toBe(0)
})

test('closing the app mid-game is reported the next time it opens, once', () => {
  const s = make()
  s.opened('hive'); s.played(2); now += 5000; s.hidden()
  sent = []
  make(); make()
  expect(sent).toEqual([['game_quit', { game: 'hive', round: 1, players: 2, stage: 'playing', seconds: 5, how: 'closed' }]])
})

test('every game says when it starts and when it is over', () => {
  const files = import.meta.glob<string>('./scenes/*.ts', { query: '?raw', import: 'default', eager: true })
  for (const [name, code] of Object.entries(files)) {
    if (/\/(menu|howto)\.ts$/.test(name)) continue
    expect(code, name).toMatch(/stats\.played\(/)
    expect(code, name).toMatch(/this\.verdict\(|stats\.over\(/)
  }
})
