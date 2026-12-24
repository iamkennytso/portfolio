import type * as Phaser from 'phaser'
import { buzz, sfx } from './sound'
import type { Stage } from './stage'
import { PLAYERS } from './table'
import { t } from './lang'

/** Somebody who has joined: where they are, in game units, and which of PLAYERS they are. */
export interface Spot { x: number; y: number; who: number }

/**
 * The start of the games where everybody has a place on the screen. It begins empty: each tap on an empty place adds a
 * player there, a tap on a player takes them away again, and with two or more a start button appears in the middle.
 * `add` draws a new player and gives back its picture, which the game keeps using. Resolves once start is tapped.
 */
export function gather<T extends Phaser.GameObjects.Container>(s: Stage, o: { color: number; apart: number; add: (at: Spot) => T; remove: (t: T) => void }) {
  return new Promise<{ spot: Spot; body: T }[]>((done) => {
    let all: { spot: Spot; body: T }[] = []
    const lines = [0, 180].map((a) => s.text(0, a ? -150 : 150, t('Everyone,\ntap to join'), 66).setStroke('#1b1020', 16).setAngle(a))
    const start = s.pillButton(0, 0, t('START'), o.color, () => {
      s.input.off('pointerdown', tap)
      start.destroy()
      lines.forEach((l) => l.destroy())
      done(all)
    }).setScale(1.5).setVisible(false)
    s.root.add([...lines, start])
    const tap = (p: Phaser.Input.Pointer, over: unknown[]) => {
      if (over.length) return
      const x = (p.x - s.root.x) / s.root.scale, y = (p.y - s.root.y) / s.root.scale
      const near = all.find((q) => Math.hypot(q.spot.x - x, q.spot.y - y) < o.apart / 2)
      if (near) {
        all = all.filter((q) => q !== near)
        o.remove(near.body)
        sfx.miss()
      } else {
        const who = PLAYERS.findIndex((_, i) => !all.some((q) => q.spot.who === i))
        // Kept on the screen, and out of the middle.
        const at = { x: Math.max(-s.halfW + 110, Math.min(s.halfW - 110, x)), y: Math.max(-s.halfH + 110, Math.min(s.halfH - 110, y)), who }
        const tooNear = (q: { x: number; y: number }, gap: number) => Math.hypot(q.x - at.x, q.y - at.y) < gap
        if (who < 0 || tooNear({ x: 0, y: 0 }, 260) || all.some((q) => tooNear(q.spot, o.apart))) return
        all.push({ spot: at, body: o.add(at) })
        sfx.pop(all.length)
      }
      buzz(15)
      lines.forEach((l) => l.setText(all.length === 0 ? t('Everyone,\ntap to join') : all.length === 1 ? t('Who else?') : ''))
      start.setVisible(all.length >= 2)
      s.root.bringToTop(start)
    }
    s.input.on('pointerdown', tap)
  })
}
