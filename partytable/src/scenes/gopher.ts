import * as Phaser from 'phaser'
import { stats } from '../analytics'
import { gather } from '../gather'
import { GOAL, HALF, covers, newCat, newGopher, stand, turn, winner, wrap, type Cat, type Gopher } from '../logic/gopher'
import { facing } from '../logic/unlucky'
import { buzz, sfx } from '../sound'
import { Stage } from '../stage'
import { PLAYERS, table } from '../table'
import { t } from '../lang'

const LOOKS = ['shut', 'a', 'b', 'caught', 'roll']
const IMAGES = [
  'gopher-bg', 'gopher-bg-far', 'gopher-mound', 'gopher-heap', ...['body', 'calm', 'left', 'right', 'whistle'].map((p) => `gopher-g-${p}`),
  ...PLAYERS.flatMap((_, i) => LOOKS.map((l) => `gopher-${l}-${i}`)),
]
export const GOPHER_ART = IMAGES.map((k) => `art/${k}.webp`)

// BARREL and HEAD are the widths of a barrel's and the gopher's pictures, RING the radius of the clock round a barrel.
const BARREL = 280, HEAD = 330, RING = 116, APART = 250, MIDDLE = 265, EDGE = 126
const DARK = 0x0b0a2c

interface Player {
  who: number
  /** Where they are, as a share of the way to the edges, so a fold keeps everyone in their place. */
  fx: number
  fy: number
  box: Phaser.GameObjects.Container
  img: Phaser.GameObjects.Image
  ring: Phaser.GameObjects.Graphics
  cat: Cat
  finger: number | null
  /** When they last made a munching noise. */
  chewed: number
}
interface Kept { who: number; fx: number; fy: number }

let ac: AudioContext | null = null
/** A tone of this game's own: sound.ts has no whistle and no yelp. */
function note(at: number, dur: number, freqs: number[], type: OscillatorType, vol: number, warble = 0) {
  if (table.muted) return
  ac ??= new AudioContext()
  if (ac.state === 'suspended') void ac.resume()
  const t = ac.currentTime + at, osc = ac.createOscillator(), g = ac.createGain()
  osc.type = type
  osc.frequency.setValueAtTime(freqs[0], t)
  freqs.slice(1).forEach((f, i) => osc.frequency.exponentialRampToValueAtTime(f, t + (dur * (i + 1)) / (freqs.length - 1)))
  if (warble) {
    const lfo = ac.createOscillator(), depth = ac.createGain()
    lfo.frequency.value = warble
    depth.gain.value = 160
    lfo.connect(depth).connect(osc.frequency)
    lfo.start(t)
    lfo.stop(t + dur)
  }
  g.gain.setValueAtTime(0.001, t)
  g.gain.exponentialRampToValueAtTime(vol, t + 0.02)
  g.gain.setValueAtTime(vol, t + dur * 0.8)
  g.gain.exponentialRampToValueAtTime(0.001, t + dur)
  osc.connect(g).connect(ac.destination)
  osc.start(t)
  osc.stop(t + dur)
}
const whistle = () => { note(0, 0.18, [2300, 2350], 'square', 0.06, 34); note(0.24, 0.55, [2350, 2250], 'square', 0.07, 34) }
const yelp = () => note(0, 0.28, [620, 1350, 520], 'triangle', 0.3)

export class GopherGarden extends Stage {
  players: Player[] = []
  gopher!: Gopher
  state: 'gather' | 'hold' | 'count' | 'play' | 'done' = 'gather'
  /** Who is playing again, so they are not asked. */
  private next: Kept[] | null = null
  private night!: Phaser.GameObjects.Graphics
  private glow!: Phaser.GameObjects.Graphics
  private rings!: Phaser.GameObjects.Container
  private guard: Phaser.GameObjects.Container | null = null
  private head!: Phaser.GameObjects.Image
  private words: Phaser.GameObjects.GameObject[] = []
  private count: Phaser.Time.TimerEvent | null = null
  private torch = false
  private munched = 0

  constructor() { super('gopher') }

  preload() { for (const k of IMAGES) this.load.image(k, `art/${k}.webp`) }

  create() {
    this.stage('gopher-bg')
    this.players = []
    this.words = []
    this.guard = null
    this.count = null
    this.torch = false
    this.munched = 0
    this.state = 'gather'
    this.night = this.add.graphics().setAlpha(0)
    this.glow = this.add.graphics().setBlendMode(Phaser.BlendModes.ADD)
    this.rings = this.add.container(0, 0)
    this.root.add([this.night, this.glow, this.rings])
    this.relayout()

    const kept = this.next
    this.next = null
    if (kept) {
      for (const k of kept) this.join(k.who, k.fx * (this.halfW - EDGE), k.fy * (this.halfH - EDGE))
      this.arrange()
      this.ready()
    } else {
      void gather(this, {
        color: 0xffa648, apart: APART,
        add: (at) => {
          const p = this.join(at.who, at.x, at.y)
          // Gather only keeps them on the screen: this keeps the whole ring there, and off the corner buttons.
          at.x = p.box.x
          at.y = p.box.y
          return p.box
        },
        remove: (box) => {
          const p = this.players.find((q) => q.box === box)!
          this.players = this.players.filter((q) => q !== p)
          p.ring.destroy()
          this.tweens.add({ targets: box, scale: 0, duration: 180, onComplete: () => box.destroy() })
        },
      }).then(() => this.ready())
    }

    this.input.on('pointerdown', (p: Phaser.Input.Pointer, over: unknown[]) => { if (!over.length) this.press(p) })
    for (const e of ['pointerup', 'pointerupoutside']) this.input.on(e, (p: Phaser.Input.Pointer) => this.lift(p.id))
  }

  private join(who: number, x: number, y: number) {
    const img = this.add.image(0, 0, `gopher-a-${who}`).setOrigin(0.5, 0.54)
    img.setScale(BARREL / img.width)
    const box = this.add.container(x, y, [img]), ring = this.add.graphics()
    this.root.add(box)
    this.root.moveBelow<Phaser.GameObjects.GameObject>(box, this.night)
    this.rings.add(ring)
    const p: Player = { who, fx: 0, fy: 0, box, img, ring, cat: newCat(), finger: null, chewed: 0 }
    this.players.push(p)
    this.settle([p])
    p.fx = box.x / (this.halfW - EDGE)
    p.fy = box.y / (this.halfH - EDGE)
    this.turnToFace(p)
    box.setScale(0.2)
    this.tweens.add({ targets: box, scale: 1, duration: 320, ease: 'Back.out' })
    return p
  }

  /** Pushes these players clear of the edges, the corner buttons, the middle and each other. */
  private settle(who: Player[]) {
    const W = this.halfW - EDGE, H = this.halfH - EDGE
    const push = (b: Phaser.GameObjects.Container, x: number, y: number, gap: number, share = 1) => {
      const dx = b.x - x, dy = b.y - y, d = Math.hypot(dx, dy)
      if (d >= gap) return
      const k = ((gap - d) * share) / (d || 1)
      b.x += (d ? dx : 1) * k
      b.y += dy * k
    }
    for (let n = 0; n < 40; n++) {
      for (const p of who) {
        // A newcomer moves round the others, and after a fold everybody gives a little.
        for (const q of this.players) if (q !== p) push(p.box, q.box.x, q.box.y, APART, who.length > 1 ? 0.5 : 1)
        push(p.box, 0, 0, MIDDLE)
        for (const side of [-1, 1]) push(p.box, side * (this.halfW - 52), this.halfH - 50, 165)
        p.box.setPosition(Phaser.Math.Clamp(p.box.x, -W, W), Phaser.Math.Clamp(p.box.y, -H, H))
      }
    }
  }

  private side(p: Player) { return facing(p.box.x, p.box.y, this.halfW, this.halfH) }
  private turnToFace(p: Player) { p.box.setAngle(this.side(p)) }

  protected arrange() {
    if (!this.players?.length || this.state === 'done') return
    for (const p of this.players) p.box.setPosition(p.fx * (this.halfW - EDGE), p.fy * (this.halfH - EDGE))
    this.settle(this.players)
    for (const p of this.players) this.turnToFace(p)
  }

  private look(p: Player, look: string) {
    const key = `gopher-${look}-${p.who}`
    if (p.img.texture.key !== key) p.img.setTexture(key)
  }

  private squash(p: Player) {
    this.tweens.killTweensOf(p.img)
    const s = BARREL / p.img.width
    p.img.setScale(s).setPosition(0, 0)
    this.tweens.add({ targets: p.img, scaleX: s * 1.12, scaleY: s * 0.86, duration: 80, yoyo: true })
  }

  private press(pointer: Phaser.Input.Pointer) {
    if (this.state === 'gather' || this.state === 'done') return
    const x = (pointer.x - this.root.x) / this.root.scale, y = (pointer.y - this.root.y) / this.root.scale
    const near = this.players
      .filter((p) => p.finger === null)
      .map((p) => ({ p, d: Math.hypot(p.box.x - x, p.box.y - y) }))
      .sort((a, b) => a.d - b.d)[0]
    if (!near || near.d > RING + 40) return
    const p = near.p
    p.finger = pointer.id
    this.look(p, 'shut')
    this.squash(p)
    sfx.deal()
    buzz(12)
    if (this.state !== 'play') this.check()
  }

  private lift(finger: number) {
    const p = this.players.find((q) => q.finger === finger)
    if (!p || this.state === 'done') return
    p.finger = null
    this.look(p, 'a')
    this.squash(p)
    sfx.pop(2)
    if (this.state !== 'play') this.check()
  }

  private say(big: string, small = '') {
    this.words.forEach((w) => w.destroy())
    this.words = !big ? [] : [0, 180].map((a) => {
      const c = this.add.container(0, 0, [this.text(0, 90, big, 70).setStroke('#1b1020', 16), this.text(0, 196, small, 34).setStroke('#1b1020', 10)]).setAngle(a)
      this.root.add(c)
      return c
    })
  }

  /** Everybody gets a finger on their barrel before anything starts. */
  private ready() {
    stats.played(this.players.length)
    this.state = 'hold'
    this.check()
  }

  private check() {
    const all = this.players.every((p) => p.finger !== null)
    if (all && this.state === 'hold') {
      this.state = 'count'
      this.words.forEach((w) => w.destroy())
      let n = 3
      const num = this.text(0, 0, '3', 260, '#ffe23d').setStroke('#1b1020', 28)
      this.words = [num]
      this.root.add(num)
      const show = () => {
        num.setText(String(n)).setScale(1.3)
        this.tweens.add({ targets: num, scale: 1, duration: 250, ease: 'Back.out' })
        sfx.tick(400 - n * 100)
        buzz(20)
      }
      show()
      this.count = this.time.addEvent({ delay: 650, repeat: 2, callback: () => { if (--n) show(); else this.begin() } })
    } else if (!all && (this.state === 'count' || !this.words.length)) {
      this.count?.remove()
      this.state = 'hold'
      this.say(t('Everyone\nhold!'), t('Let go to munch'))
    }
  }

  /** Where he first points: the widest gap between barrels. */
  private gap() {
    const at = this.players.map((p) => Math.atan2(p.box.y, p.box.x)).sort((a, b) => a - b)
    let best = 0, mid = 0
    at.forEach((a, i) => {
      const size = (i + 1 < at.length ? at[i + 1] : at[0] + Math.PI * 2) - a
      if (size > best) { best = size; mid = a + size / 2 }
    })
    return wrap(mid)
  }

  /** It goes dark and up he pops. His torch comes on a moment later, and only then does anything count. */
  private begin() {
    this.state = 'play'
    this.say('')
    this.gopher = newGopher(this.gap(), Math.random)
    this.tweens.add({ targets: this.night, alpha: 1, duration: 500 })
    sfx.dread()

    const mound = this.img(0, 0, 'gopher-mound')
    mound.setScale((HEAD * 0.98) / mound.width)
    const body = this.add.image(0, 0, 'gopher-g-body')
    body.setScale(HEAD / body.width)
    this.head = this.add.image(0, 0, 'gopher-g-calm')
    this.head.setScale(HEAD / this.head.width)
    const gopher = this.add.container(0, 0, [body, this.head]).setRotation(this.gopher.angle - Math.PI / 2).setScale(0)
    this.guard = this.add.container(0, 0, [mound.setAlpha(0), gopher])
    this.root.add(this.guard)
    this.drawNight()
    this.tweens.add({ targets: mound, alpha: 1, duration: 200 })
    this.tweens.add({ targets: gopher, scale: 1, delay: 250, duration: 420, ease: 'Back.out', onStart: () => sfx.pop(4) })
    this.time.delayedCall(900, () => {
      this.torch = true
      sfx.glint()
      buzz(40)
    })
  }

  /** The dark, with the beam cut out of it, drawn again every frame. */
  private drawNight() {
    const a = this.gopher.angle, far = 3200
    this.night.clear()
    // A few layers, each cut a little wider, make a soft edge. Where the light catches is in the middle of it.
    for (let i = 0; i < 4; i++) {
      const half = this.torch ? HALF - 0.033 + i * 0.022 : 0
      this.night.fillStyle(DARK, 0.21).slice(0, 0, far, a + half, a - half + Math.PI * 2).fillPath()
    }
    this.glow.clear()
    if (!this.torch) return
    this.glow.fillStyle(0xffe9a0, 0.13).slice(0, 0, far, a - HALF, a + HALF).fillPath()
    this.glow.fillStyle(0xffe9a0, 0.07).slice(0, 0, far, a - HALF * 0.55, a + HALF * 0.55).fillPath()
    for (const side of [-1, 1]) this.glow.lineStyle(7, 0xffe27a, 0.55).lineBetween(0, 0, Math.cos(a + side * HALF) * far, Math.sin(a + side * HALF) * far)
  }

  private drawRing(p: Player) {
    const g = p.ring.clear().setPosition(p.box.x, p.box.y)
    if (this.state === 'gather') return
    const color = PLAYERS[p.who].hex, share = p.cat.time / GOAL
    if (this.state !== 'play') {
      // Who still has to put a finger down.
      const held = p.finger !== null
      g.lineStyle(held ? 18 : 10, held ? color : 0xffffff, held ? 1 : 0.4 + 0.3 * Math.sin(this.time.now / 130)).strokeCircle(0, 0, RING)
      return
    }
    g.lineStyle(28, 0x0b0716, 0.85).strokeCircle(0, 0, RING)
    g.lineStyle(14, p.cat.caught ? 0xff2a3d : 0xffffff, p.cat.caught ? 0.55 + 0.4 * Math.sin(this.time.now / 90) : 0.2).strokeCircle(0, 0, RING)
    if (share <= 0) return
    // It fills from the top, as they see it, and throbs when they are nearly there.
    const top = Phaser.Math.DegToRad(this.side(p)) - Math.PI / 2, end = top + Math.PI * 2 * Math.min(1, share)
    const wide = share > 0.8 ? 22 + 5 * Math.sin(this.time.now / 80) : 20
    g.lineStyle(wide, color, 1).beginPath().arc(0, 0, RING, top, end).strokePath()
    g.lineStyle(5, 0xffffff, 0.7).beginPath().arc(0, 0, RING + 5, top, end).strokePath()
    g.fillStyle(0xffffff).fillCircle(Math.cos(end) * RING, Math.sin(end) * RING, wide * 0.6)
  }

  update(_time: number, delta: number) {
    if (this.state === 'play') this.step(Math.min(delta, 100) / 1000)
    if (this.state !== 'done') for (const p of this.players) this.drawRing(p)
  }

  private step(dt: number) {
    // A finger that went without saying so is a finger lifted.
    for (const p of this.players) {
      if (p.finger !== null && !this.input.manager.pointers[p.finger]?.isDown) this.lift(p.finger)
    }
    const g = this.gopher
    for (let left = dt; this.torch && left > 1e-9; left -= 1 / 60) {
      const d = Math.min(left, 1 / 60)
      turn(g, d)
      for (const p of this.players) {
        if (stand(p.cat, p.finger !== null, covers(g.angle, Math.atan2(p.box.y, p.box.x)), d) === 'caught') this.caught(p)
      }
      const first = winner(this.players.map((p) => p.cat))
      if (first >= 0) return void this.win(this.players[first])
    }
    this.drawNight()
    this.munch()
    const gopher = this.guard!.list[1] as Phaser.GameObjects.Container
    gopher.setRotation(g.angle - Math.PI / 2)
    // Before he turns back, his head and eyes go first.
    const hint = g.phase === 'tell' || g.phase === 'brake' ? -g.way : g.phase === 'stop' ? g.way : 0
    const key = hint > 0 ? 'gopher-g-left' : hint < 0 ? 'gopher-g-right' : 'gopher-g-calm'
    if (this.head.texture.key !== key) {
      this.head.setTexture(key)
      if (g.phase === 'tell') sfx.creak()
    }
    this.head.rotation += (hint * 0.6 - this.head.rotation) * Math.min(1, dt * 12)
  }

  /** Those who are out chew their carrots. */
  private munch() {
    const now = this.time.now
    for (const p of this.players) {
      if (p.finger !== null || p.cat.caught) continue
      this.look(p, Math.floor(now / 240 + p.who) % 2 ? 'b' : 'a')
      if (now - p.chewed < 520 || now - this.munched < 170) continue
      p.chewed = this.munched = now
      sfx.munch()
      const [ux, uy] = this.up(p)
      const crumbs = this.add.particles(p.box.x - ux * 10, p.box.y - uy * 10, 'dot', { speed: { min: 60, max: 220 }, lifespan: 450, scale: { start: 0.55, end: 0.1 }, tint: [0xff8a1f, 0xffb04a], gravityX: -ux * 500, gravityY: -uy * 500, emitting: false })
      this.root.add(crumbs)
      this.root.moveBelow<Phaser.GameObjects.GameObject>(crumbs, this.night)
      crumbs.explode(6)
      this.time.delayedCall(500, () => crumbs.destroy())
    }
  }

  /** Which way is up for them. */
  private up(p: Player): [number, number] {
    const a = Phaser.Math.DegToRad(this.side(p))
    return [Math.sin(a), -Math.cos(a)]
  }

  private caught(p: Player) {
    this.look(p, 'caught')
    this.squash(p)
    yelp()
    buzz([60, 40, 60])
    const [ux, uy] = this.up(p)
    const shout = this.text(p.box.x + ux * 95, p.box.y + uy * 95, t('CAUGHT!'), 62, '#ff4d5e').setStroke('#ffffff', 12).setAngle(this.side(p)).setScale(0.3)
    shout.x = Phaser.Math.Clamp(shout.x, -this.halfW + 135, this.halfW - 135)
    shout.y = Phaser.Math.Clamp(shout.y, -this.halfH + 135, this.halfH - 135)
    this.root.add(shout)
    this.tweens.add({ targets: shout, scale: 1, duration: 200, ease: 'Back.out' })
    this.tweens.add({ targets: shout, alpha: 0, delay: 800, duration: 250, onComplete: () => shout.destroy() })
  }

  /** Whistle, floodlights, and everybody else is bowled out of the garden. */
  private async win(champ: Player) {
    this.state = 'done'
    this.lossBegins()
    const losers = this.players.filter((p) => p !== champ)
    this.drawRing(champ)
    for (const p of this.players) {
      p.finger = null
      this.tweens.add({ targets: p.ring, alpha: 0, delay: 250, duration: 200 })
    }
    this.look(champ, 'a')
    const gopher = this.guard!.list[1] as Phaser.GameObjects.Container
    this.head.setTexture('gopher-g-whistle').setRotation(0)
    whistle()
    buzz([80, 40, 200])
    this.tweens.add({ targets: this.head, scale: this.head.scale * 1.16, duration: 130, yoyo: true, repeat: 2 })
    const tweet = this.text(0, -215, t('TWEEEET!'), 96, '#ffffff').setStroke('#1b1020', 18).setScale(0.2)
    this.root.add(tweet)
    this.tweens.add({ targets: tweet, scale: 1, duration: 220, ease: 'Back.out' })
    this.tweens.add({ targets: tweet, alpha: 0, delay: 750, duration: 200 })
    await this.wait(350)

    // Floodlights from all four corners.
    this.night.clear()
    this.glow.clear()
    sfx.boom()
    this.cameras.main.flash(160, 255, 250, 215)
    for (const [sx, sy] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) {
      const lamp = this.add.image(sx * this.halfW, sy * this.halfH, 'dot').setScale(15).setTint(0xfff2b0).setAlpha(0.55).setBlendMode(Phaser.BlendModes.ADD)
      this.root.add(lamp)
      this.tweens.add({ targets: lamp, alpha: 0.3, duration: 180, yoyo: true, repeat: -1 })
    }
    for (const p of losers) { this.look(p, 'caught'); this.squash(p) }
    this.tweens.add({ targets: gopher, rotation: gopher.rotation + Phaser.Math.Angle.Wrap(Math.atan2(champ.box.y, champ.box.x) - Math.PI / 2 - gopher.rotation), duration: 300 })

    // The winner, on top of the whole harvest.
    const [ux, uy] = this.up(champ)
    const keep = (x: number, y: number, edge: number) => ({ x: Phaser.Math.Clamp(x, -this.halfW + edge, this.halfW - edge), y: Phaser.Math.Clamp(y, -this.halfH + edge, this.halfH - edge) })
    const low = keep(champ.box.x - ux * 25, champ.box.y - uy * 25, 175), top = keep(low.x + ux * 70, low.y + uy * 70, 110)
    const heap = this.add.image(low.x, low.y, 'gopher-heap').setAngle(this.side(champ))
    const size = 390 / heap.width
    heap.setScale(0)
    this.root.add(heap)
    this.root.bringToTop(champ.box)
    this.tweens.add({ targets: heap, scale: size, duration: 420, ease: 'Back.out' })
    this.tweens.killTweensOf(champ.box)
    champ.box.setScale(1)
    this.tweens.add({ targets: champ.box, ...top, duration: 420, ease: 'Back.out', onComplete: () => this.tweens.add({ targets: champ.box, x: top.x + ux * 22, y: top.y + uy * 22, duration: 190, yoyo: true, repeat: -1, ease: 'Quad.out' }) })
    const confetti = this.add.particles(top.x, top.y, 'sprinkle', { speed: { min: 200, max: 700 }, lifespan: 1400, rotate: { start: 0, end: 500 }, scale: { min: 0.5, max: 1 }, tint: [PLAYERS[champ.who].hex, 0xffffff, 0xffc93d, 0xff8a1f], emitting: false })
    this.root.add(confetti)
    confetti.explode(60)
    sfx.match()

    await this.wait(400)
    losers.forEach((p, i) => void this.roll(p, i))
    await this.lossOver()

    const kept = this.players.map(({ who, fx, fy }) => ({ who, fx, fy }))
    this.verdict({
      angle: null, color: PLAYERS[champ.who].hex, big: t('{name} wins!', { name: PLAYERS[champ.who].name }), small: t('Everybody else loses!'), shade: 0.55,
      again: () => { this.next = kept; this.scene.restart() },
    })
  }

  /** Tips over, cat and all, and rolls off the screen, away from the middle. */
  private async roll(p: Player, i: number) {
    await this.wait(i * 70)
    const away = Math.atan2(p.box.y, p.box.x), spin = Math.cos(away) < 0 ? -1 : 1
    await this.tween({ targets: p.box, angle: p.box.angle + spin * 55, duration: 190, ease: 'Quad.in' })
    this.look(p, 'roll')
    p.box.angle -= spin * 55
    sfx.tooth(i)
    buzz(30)
    const far = Math.hypot(this.halfW, this.halfH) + 250
    this.tweens.add({ targets: p.img, y: -55, duration: 150, yoyo: true, repeat: 4, ease: 'Quad.out' })
    this.tweens.add({ targets: p.box, x: Math.cos(away) * far, y: Math.sin(away) * far, angle: p.box.angle + spin * 900, duration: 1500, ease: 'Sine.in' })
  }
}
