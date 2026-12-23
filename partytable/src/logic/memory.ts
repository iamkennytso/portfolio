import { shuffled, type Rng } from './unlucky'

export const SYMBOLS = ['ginger', 'void', 'rag', 'calico', 'tuxedo', 'blue', 'sphynx', 'persian', 'bengal', 'fold', 'martini', 'thief'] as const
export type SymbolName = (typeof SYMBOLS)[number]
export type Who = 0 | 1

export interface MemoryGame {
  cards: SymbolName[]
  up: number[]
  piles: [SymbolName[], SymbolName[]]
  turn: Who
}

export type FlipResult =
  | { kind: 'ignored' }
  | { kind: 'first' }
  | { kind: 'miss'; cards: [number, number] }
  | { kind: 'match'; cards: [number, number]; symbol: SymbolName; by: Who; stolen: SymbolName | null; over: boolean }

export function newMemory(starter: Who, rng: Rng = Math.random): MemoryGame {
  return { cards: shuffled([...SYMBOLS, ...SYMBOLS], rng), up: [], piles: [[], []], turn: starter }
}

const taken = (g: MemoryGame, i: number) => g.piles.some((p) => p.includes(g.cards[i]))

/** A match keeps the turn. A thief pair also takes the other side's newest pair. */
export function flip(g: MemoryGame, i: number): FlipResult {
  if (i < 0 || i >= g.cards.length || g.up.includes(i) || taken(g, i)) return { kind: 'ignored' }
  if (g.up.length === 0) {
    g.up = [i]
    return { kind: 'first' }
  }
  const cards: [number, number] = [g.up[0], i]
  g.up = []
  const symbol = g.cards[i]
  const by = g.turn
  if (g.cards[cards[0]] !== symbol) {
    g.turn = (1 - by) as Who
    return { kind: 'miss', cards }
  }
  const stolen = symbol === 'thief' ? (g.piles[1 - by].pop() ?? null) : null
  if (stolen) g.piles[by].push(stolen)
  g.piles[by].push(symbol)
  return { kind: 'match', cards, symbol, by, stolen, over: g.piles[0].length + g.piles[1].length === SYMBOLS.length }
}

/** Who drinks and how much. A tie is one sip each. */
export function outcome(g: MemoryGame): { loser: Who | null; sips: number } {
  const d = g.piles[0].length - g.piles[1].length
  return d === 0 ? { loser: null, sips: 1 } : { loser: d > 0 ? 1 : 0, sips: Math.abs(d) }
}
