import { describe, expect, it } from 'vitest'
import { LIMIT, LINES, doomed, newTac, place, type TacGame, type Who } from './tictac'

const run = (g: TacGame, ...cells: number[]) => cells.map((c) => place(g, c))

describe('Candy Tac Toe', () => {
  it('takes turns from whoever starts', () => {
    const g = newTac(1)
    expect(place(g, 4)).toMatchObject({ by: 1, erased: null })
    expect(place(g, 0)).toMatchObject({ by: 0, erased: null })
    expect(g.turn).toBe(1)
  })

  it('erases the oldest piece exactly when a fourth goes down', () => {
    const g = newTac(0)
    const first = run(g, 0, 1, 2, 4, 5, 3)
    expect(first.every((r) => r.kind === 'placed' && r.erased === null)).toBe(true)
    expect(g.pieces).toEqual([[0, 2, 5], [1, 4, 3]])
    expect(doomed(g)).toBe(0)
    expect(place(g, 7)).toMatchObject({ by: 0, erased: 0 })
    expect(g.pieces[0]).toEqual([2, 5, 7])
    expect(doomed(g)).toBe(1)
    expect(place(g, 0)).toMatchObject({ by: 1, erased: 1 })
    expect(g.pieces[1]).toEqual([4, 3, 0])
  })

  it('has nothing doomed with fewer than three down', () => {
    const g = newTac(0)
    run(g, 0, 1, 2, 4)
    expect(doomed(g)).toBeNull()
  })

  it('refuses the square the oldest piece is still on', () => {
    const g = newTac(0)
    run(g, 0, 1, 2, 4, 5, 3)
    expect(place(g, 0)).toEqual({ kind: 'taken' })
    expect(g.pieces[0]).toEqual([0, 2, 5])
    expect(g.turn).toBe(0)
    expect(g.placed).toBe(6)
  })

  it('does not count the erased piece towards a line', () => {
    const g = newTac(0)
    run(g, 0, 3, 1, 4, 8, 6)
    // 0, 1, 2 would be a line, but 0 goes as 2 lands.
    expect(place(g, 2)).toMatchObject({ erased: 0, line: null, over: false })
  })

  it.each(LINES)('wins on the line %i %i %i, for either side', (a, b, c) => {
    for (const by of [0, 1] as Who[]) {
      const g = newTac(by)
      const spare = [0, 1, 2, 3, 4, 5, 6, 7, 8].filter((x) => x !== a && x !== b && x !== c)
      // The other side holds only two, so it cannot win first.
      run(g, a, spare[0], b, spare[1])
      expect(place(g, c)).toMatchObject({ by, line: [a, b, c], over: true })
      expect(g.turn).toBe(by)
    }
  })

  it('can win with a line made after erasing', () => {
    const g = newTac(0)
    run(g, 8, 0, 1, 3, 4, 5)
    expect(place(g, 2)).toMatchObject({ erased: 8, line: null })
    run(g, 7)
    // 1 goes, leaving 4 and 2; 6 finishes the diagonal.
    expect(place(g, 6)).toMatchObject({ erased: 1, line: [2, 4, 6], over: true })
  })

  it('accepts nothing after the end', () => {
    const g = newTac(0)
    run(g, 0, 3, 1, 4, 2)
    expect(place(g, 8)).toEqual({ kind: 'ignored' })
    expect(place(g, 0)).toEqual({ kind: 'ignored' })
    expect(doomed(g)).toBeNull()
    expect(g.placed).toBe(5)
  })

  it('ignores squares off the board', () => {
    const g = newTac(0)
    for (const c of [-1, 9, 1.5]) expect(place(g, c)).toEqual({ kind: 'ignored' })
  })

  it(`ends at ${LIMIT} pieces with no winner`, () => {
    const g = newTac(0)
    // Always takes the first square that neither wins nor is taken.
    let last = place(g, 0)
    while (!g.over) {
      const free = [0, 1, 2, 3, 4, 5, 6, 7, 8].filter((c) => {
        const trial = structuredClone(g)
        const r = place(trial, c)
        return r.kind === 'placed' && !r.line
      })
      last = place(g, free[0])
    }
    expect(g.placed).toBe(LIMIT)
    expect(last).toMatchObject({ line: null, over: true })
    expect(place(g, 0)).toEqual({ kind: 'ignored' })
  })
})
