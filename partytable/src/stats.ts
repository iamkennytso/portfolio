/** Sends one event off, with what is known about it. */
export type Send = (event: string, about: Record<string, string | number>) => void
interface Play { game: string; stage: 'setup' | 'playing' | 'over'; players?: number; round: number; since: number }

const KEY = 'toast-party-unfinished'

/**
 * Follows what is being played and reports it: game_start, game_end, game_replay and game_quit. Nothing here knows
 * about Phaser or Firebase. Time with the app out of sight does not count.
 */
export class Stats {
  private play: Play | null = null
  private hiddenAt: number | null = null
  private send: Send
  private now: () => number
  private store: Pick<Storage, 'getItem' | 'setItem' | 'removeItem'> | null

  constructor(send: Send, now: () => number, store: Stats['store']) {
    this.send = send
    this.now = now
    this.store = store
    // The app was closed in the middle of a game last time, and never came back to say so.
    try {
      const left = store?.getItem(KEY)
      store?.removeItem(KEY)
      if (left) send('game_quit', { ...JSON.parse(left), how: 'closed' })
    } catch { /* nothing readable was kept */ }
  }

  /** A game is on the screen, perhaps still asking who is playing. Opening the one that just ended is another round of it. */
  opened(game: string) {
    const p = this.play
    if (p?.game === game && p.stage === 'over') return
    this.play = { game, stage: 'setup', round: 0, since: this.now() }
  }

  /** The game is on. Some games never know how many are playing, and leave that out. */
  played(players?: number) {
    const p = this.play
    if (!p || p.stage === 'playing') return
    const rest = this.seconds(p), again = p.stage === 'over'
    this.play = { ...p, stage: 'playing', players, round: p.round + 1, since: this.now() }
    const about = this.about(this.play)
    this.send('game_start', about)
    if (again) this.send('game_replay', { ...about, seconds_between: rest })
  }

  /** It is settled. Safe to call again, for the games that say so twice. */
  over() {
    const p = this.play
    if (p?.stage !== 'playing') return
    this.send('game_end', { ...this.about(p), seconds: this.seconds(p) })
    this.play = { ...p, stage: 'over', since: this.now() }
  }

  /** Back at the menu. Before the end, that is a quit. */
  left() {
    const p = this.play
    this.play = null
    if (p && p.stage !== 'over') this.send('game_quit', { ...this.unfinished(p), how: 'home' })
  }

  /** The app went out of sight. It may never be back, so an unfinished game is written down for next time. */
  hidden() {
    if (this.hiddenAt !== null) return
    this.hiddenAt = this.now()
    const p = this.play
    if (p && p.stage !== 'over') try { this.store?.setItem(KEY, JSON.stringify(this.unfinished(p))) } catch { /* nowhere to keep it */ }
  }
  visible() {
    if (this.hiddenAt === null) return
    if (this.play) this.play.since += this.now() - this.hiddenAt
    this.hiddenAt = null
    try { this.store?.removeItem(KEY) } catch { /* nothing was kept */ }
  }

  private seconds(p: Play) { return Math.round((this.now() - p.since) / 1000) }
  private about(p: Play) { return { game: p.game, round: p.round, ...(p.players ? { players: p.players } : {}) } }
  private unfinished(p: Play) { return { ...this.about(p), stage: p.stage, seconds: this.seconds(p) } }
}
