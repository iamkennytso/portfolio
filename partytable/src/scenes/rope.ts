import * as Phaser from 'phaser'
import { stats } from '../analytics'
import { paint } from '../art'
import { gather, type Spot } from '../gather'
import { type Rope, height, jump, newRope, noodle, step, tripped } from '../logic/rope'
import { facing } from '../logic/unlucky'
import { buzz, sfx } from '../sound'
import { Stage } from '../stage'
import { PLAYERS } from '../table'
import { lost, t } from '../lang'

const POSES = ['calm', 'happy', 'shock', 'head'] as const
const IMAGES = ['rope-room', 'rope-room-far', 'rope-chef', 'rope-bowl', 'rope-wrap', 'rope-moustache',
  ...PLAYERS.flatMap((_, i) => POSES.map((p) => `rope-cat${i}-${p}`))]
export const ROPE_ART = IMAGES.map((k) => `art/${k}.webp`)
// Widths on screen. The wrap is rendered to lie over a cat, and the moustache over a head, so each pair shares a scale.
const CAT = 250, CHEF = 250, BOWL = 500, HEAD = 250 * (232 / 300)      // A head's picture is a smaller piece of the same view
const APART = 190, REACH = 230, SEG = 14, BEAT = 0.75

interface Cat { spot: Spot; home: { x: number; y: number }; box: Phaser.GameObjects.Container; shadow: Phaser.GameObjects.Image; body: Phaser.GameObjects.Container; img: Phaser.GameObjects.Image; up: boolean }

export class NoodleRope extends Stage {
  cats: Cat[] = []
  rope: Rope | null = null
  state: 'join' | 'play' | 'out' = 'join'
  private kept: Spot[] | null = null
  private floor!: Phaser.GameObjects.Container
  private shade!: Phaser.GameObjects.Graphics
  private strand!: Phaser.GameObjects.Container
  private segs: Phaser.GameObjects.Image[] = []
  private tip!: Phaser.GameObjects.Image
  private crowd!: Phaser.GameObjects.Container
  private chef: Phaser.GameObjects.Image | null = null
  private count: Phaser.GameObjects.Container | null = null
  private arrow: Phaser.GameObjects.Graphics | null = null
  private shown = ''
  /** How much of the noodle has unrolled, 0 to 1. */
  private reel = { out: 0 }

  constructor() { super('rope') }

  init(data: { spots?: Spot[] }) { this.kept = data.spots ?? null }

  preload() { for (const k of IMAGES) this.load.image(k, `art/${k}.webp`) }

  create() {
    this.stage('rope-room')
    // A short length of glossy noodle: many of them in a row make the whole one.
    paint(this, 'rope-seg', 20, 46, (c) => {
      const g = c.createLinearGradient(0, 0, 0, 46)
      for (const [at, color] of [[0, '#8a4a0c'], [0.1, '#e79a26'], [0.3, '#fff0b0'], [0.52, '#ffd45c'], [0.85, '#f0a830'], [1, '#8a4a0c']] as const) g.addColorStop(at, color)
      c.fillStyle = g; c.fillRect(0, 0, 20, 46)
    })
    paint(this, 'rope-end', 46, 46, (c) => {
      const g = c.createRadialGradient(20, 15, 2, 23, 23, 23)
      g.addColorStop(0, '#fff0b0'); g.addColorStop(0.45, '#ffd45c'); g.addColorStop(0.85, '#e79a26'); g.addColorStop(1, '#8a4a0c')
      c.fillStyle = g; c.beginPath(); c.arc(23, 23, 23, 0, Math.PI * 2); c.fill()
    })
    this.cats = []
    this.rope = null
    this.state = 'join'
    this.chef = this.count = this.arrow = null
    this.segs = []
    this.shown = ''
    this.reel = { out: 0 }
    this.floor = this.add.container(0, 0)
    this.shade = this.add.graphics()
    this.strand = this.add.container(0, 0)
    this.tip = this.add.image(0, 0, 'rope-end').setScale(0.5).setVisible(false)
    this.crowd = this.add.container(0, 0)
    this.root.add([this.floor, this.shade, this.strand, this.tip, this.crowd])
    this.relayout()

    this.input.on('pointerdown', (p: Phaser.Input.Pointer, over: unknown[]) => { if (!over.length) this.tap(p.x, p.y) })

    if (this.kept) {
      this.kept.forEach((s) => this.join(s))
      this.begin()
    } else {
      void gather(this, { color: 0xffc93d, apart: APART, add: (at) => this.join(at), remove: (box) => this.leave(box) }).then(() => this.begin())
    }
  }

  private wide(key: string, px: number) { return px / this.textures.get(key).getSourceImage().width }

  private join(spot: Spot) {
    const shadow = this.add.image(0, 0, 'dot').setTint(0x000000).setAlpha(0.45).setDisplaySize(230, 250)
    const key = `rope-cat${spot.who}-calm`
    const img = this.add.image(0, 0, key).setScale(this.wide(key, CAT))
    const body = this.add.container(0, 0, [img])
    const box = this.add.container(spot.x, spot.y, [body])
    this.floor.add(shadow)
    this.crowd.add(box)
    const cat: Cat = { spot, home: { x: spot.x, y: spot.y }, box, shadow, body, img, up: false }
    this.cats.push(cat)
    this.place(cat)
    box.setScale(0.2)
    this.tweens.add({ targets: box, scale: 1, duration: 340, ease: 'Back.out' })
    return box
  }

  private leave(box: Phaser.GameObjects.Container) {
    const cat = this.cats.find((c) => c.box === box)
    if (!cat) return
    this.cats = this.cats.filter((c) => c !== cat)
    cat.shadow.destroy()
    this.tweens.add({ targets: box, scale: 0, duration: 150, onComplete: () => box.destroy() })
  }

  /** Where a cat sits on this screen: where it was put, kept inside the edges and clear of the buttons and the chef. */
  private place(c: Cat) {
    const x = Phaser.Math.Clamp(c.home.x, -this.halfW + 105, this.halfW - 105)
    let y = Phaser.Math.Clamp(c.home.y, -this.halfH + 115, this.halfH - 115)
    if (Math.abs(x) > this.halfW - 190 && y > this.halfH - 200) y = this.halfH - 200
    c.spot.x = x; c.spot.y = y
    c.box.setPosition(x, y).setAngle(facing(x, y, this.halfW, this.halfH))
    this.cast(c, 0)
  }

  /** A fold moves the cats, so the noodle goes by them at new angles: nobody trips over that for a moment. */
  protected arrange() {
    for (const c of this.cats) this.place(c)
    const r = this.rope
    if (!r) return
    this.cats.forEach((c, i) => (r.cats[i].angle = Phaser.Math.RadToDeg(Math.atan2(c.spot.y, c.spot.x))))
    r.safeUntil = Math.max(0, r.t) + 0.8
  }

  /** A jump seen from above: the cat grows and drifts towards its own "up", and its shadow slips away the other way. */
  private cast(c: Cat, h: number) {
    const a = c.box.rotation, ux = Math.sin(a), uy = -Math.cos(a)
    c.body.setScale(1 + 0.38 * h).setPosition(0, -46 * h)
    c.shadow.setPosition(c.spot.x + 10 + 80 * h - ux * 12, c.spot.y + 16 + 104 * h - uy * 12)
    c.shadow.setDisplaySize(240 - 50 * h, 250 - 50 * h).setAlpha(0.5 - 0.1 * h).setAngle(c.box.angle)
  }

  private tap(px: number, py: number) {
    const r = this.rope
    if (!r || this.state !== 'play') return
    const x = (px - this.root.x) / this.root.scale, y = (py - this.root.y) / this.root.scale
    // Only ever the nearest cat, so a tap can never set off somebody else's.
    let best = -1, far = REACH
    this.cats.forEach((c, i) => {
      const d = Math.hypot(c.spot.x - x, c.spot.y - y)
      if (d < far) { far = d; best = i }
    })
    if (best < 0 || !jump(r, best)) return
    this.cats[best].up = true
    sfx.pop(this.cats[best].spot.who)
    buzz(10)
  }

  private begin() {
    stats.played(this.cats.length)
    this.state = 'play'
    this.rope = newRope(this.cats.map((c) => Phaser.Math.RadToDeg(Math.atan2(c.spot.y, c.spot.x))))
    this.chef = this.add.image(0, 0, 'rope-chef')
    const size = this.wide('rope-chef', CHEF)
    this.chef.setScale(0)
    this.root.add(this.chef)
    this.tweens.add({ targets: this.chef, scale: size, duration: 400, ease: 'Back.out' })
    this.tweens.add({ targets: this.reel, out: 1, duration: 600, delay: 150, ease: 'Cubic.out' })

    // Which way it is going to swing.
    const g = (this.arrow = this.add.graphics()), from = Phaser.Math.DegToRad(this.rope.from)
    for (const [width, color] of [[30, 0x1b1020], [16, 0xfff6e6]]) {
      g.lineStyle(width, color).beginPath().arc(0, 0, 175, from + 0.25, from + 1.05).strokePath()
      const a = from + 1.05, tip = (r: number, da: number) => [Math.cos(a + da) * r, Math.sin(a + da) * r] as const
      g.beginPath().moveTo(...tip(140, -0.02)).lineTo(...tip(175, 0.22)).lineTo(...tip(210, -0.02)).strokePath()
    }
    this.root.add(g)
    g.setAlpha(0)
    this.tweens.add({ targets: g, alpha: 1, duration: 300, delay: 500 })

    this.count = this.add.container(0, 0, [0, 180].map((a) => this.add.container(0, 0, [
      this.text(0, 192, '', 140, '#ffe23d').setStroke('#1b1020', 20),
    ]).setAngle(a)))
    this.root.add(this.count)
  }

  private say(words: string, size = 140) {
    if (words === this.shown || !this.count) return
    this.shown = words
    for (const half of this.count.list as Phaser.GameObjects.Container[]) {
      const big = half.list[0] as Phaser.GameObjects.Text
      big.setFontSize(size).setText(words).setScale(1.5)
      this.tweens.add({ targets: big, scale: 1, duration: 220, ease: 'Back.out' })
    }
    if (/^\d$/.test(words)) sfx.tick(300)
    else if (size === 140) sfx.glint()
  }

  update(time: number, delta: number) {
    const r = this.rope
    if (!r) return
    if (this.state === 'play') {
      for (const p of step(r, Math.min(delta, 50) / 1000)) if (!p.tripped) sfx.flip()
      // What to do first, then three, two, one.
      if (r.t < -BEAT * 3) this.say(t('Tap your cat\nto jump!'), 54)
      else if (r.t < 0) this.say(String(Math.ceil(-r.t / BEAT)))
      else if (this.count) {
        this.say(t('GO!'))
        const done = this.count, arrow = this.arrow!
        if (r.t > 0.7) {
          this.count = this.arrow = null
          this.tweens.add({ targets: [done, arrow], alpha: 0, duration: 200, onComplete: () => { done.destroy(); arrow.destroy() } })
        }
      }
      this.cats.forEach((c, i) => {
        const h = height(r.cats[i], r.t)
        this.cast(c, h)
        // Whoever is in the air goes over everybody else.
        if (h > 0 && c.up) { c.up = false; this.crowd.bringToTop(c.box) }
        if (r.cats[i].trippedAt !== null) this.face(c, 'shock')
      })
      this.draw(time, noodle(r))
      if (r.over) void this.lose()
    } else {
      this.draw(time, noodle(r))
    }
  }

  private face(c: Cat, pose: 'calm' | 'happy' | 'shock') {
    const key = `rope-cat${c.spot.who}-${pose}`
    if (c.img.texture.key !== key) c.img.setTexture(key)
  }

  /** The noodle from the middle out past the furthest corner, rippling as it goes round. */
  private draw(time: number, deg: number) {
    const a = Phaser.Math.DegToRad(deg), cos = Math.cos(a), sin = Math.sin(a)
    const length = (Math.hypot(this.halfW, this.halfH) + 40) * this.reel.out
    const at = (far: number) => {
      const w = Math.sin(far / 55 - time / 95) * 11 * Phaser.Math.Clamp((far - 90) / 160, 0, 1)
      return { x: cos * far - sin * w, y: sin * far + cos * w }
    }
    const n = Math.ceil(length / SEG)
    while (this.segs.length < n) {
      const s = this.add.image(0, 0, 'rope-seg').setScale(0.5)
      this.segs.push(s)
      this.strand.add(s)
    }
    this.shade.clear()
    this.segs.forEach((s) => s.setVisible(false))
    this.tip.setVisible(n > 2)
    if (n <= 2) return
    const pts = Array.from({ length: n + 1 }, (_, i) => at((i / n) * length))
    for (let i = 0; i < n; i++) {
      const p = pts[i], q = pts[i + 1]
      this.segs[i].setVisible(true).setPosition((p.x + q.x) / 2, (p.y + q.y) / 2).setRotation(Math.atan2(q.y - p.y, q.x - p.x))
    }
    this.shade.lineStyle(38, 0x000000, 0.28).beginPath().moveTo(pts[0].x + 12, pts[0].y + 18)
    for (const p of pts) this.shade.lineTo(p.x + 12, p.y + 18)
    this.shade.strokePath()
    this.tip.setPosition(pts[n].x, pts[n].y)
    this.chef?.setRotation(a - Math.PI / 2)
  }

  private burst(x: number, y: number, tint: number[], n: number, key = 'dot', size = 1.3) {
    const p = this.add.particles(x, y, key, { speed: { min: 180, max: 700 }, lifespan: { min: 350, max: 750 }, scale: { start: size, end: 0.1 }, tint, rotate: { min: 0, max: 360 }, emitting: false })
    this.root.add(p)
    p.explode(n)
    this.time.delayedCall(900, () => p.destroy())
  }

  private word(x: number, y: number, words: string, size: number, angle: number) {
    const t = this.text(x, y, words, size, '#ffffff').setStroke('#1b1020', size / 5).setAngle(angle).setScale(0.2)
    this.root.add(t)
    this.tweens.add({ targets: t, scale: 1, duration: 200, ease: 'Back.out' })
    return t
  }

  private async lose() {
    const r = this.rope!
    this.state = 'out'
    this.lossBegins()
    const down = tripped(r).map((i) => this.cats[i]), others = this.cats.filter((c) => !down.includes(c))
    const sides = down.map((c) => facing(c.spot.x, c.spot.y, this.halfW, this.halfH))
    const side = sides.every((s) => s === sides[0]) ? sides[0] : null, turn = side ?? sides[0]
    this.count?.destroy(); this.arrow?.destroy()
    this.count = this.arrow = null

    // Caught! Everybody lands where they were.
    this.cats.forEach((c) => this.cast(c, 0))
    sfx.splat()
    buzz(200)
    this.cameras.main.shake(220, 0.012)
    const oofs = down.map((c) => {
      this.face(c, 'shock')
      this.crowd.bringToTop(c.box)
      this.burst(c.spot.x, c.spot.y, [0xfff0b0, 0xffd45c, 0xffffff], 18, 'sprinkle', 0.8)
      const a = c.box.rotation
      return this.word(c.spot.x + Math.sin(a) * 140, c.spot.y - Math.cos(a) * 140, t('Oof!'), 84, c.box.angle)
    })
    others.forEach((c) => this.face(c, 'calm'))
    await this.wait(250)

    // The noodle reels in and round them like a burrito, and they spin with it.
    this.tweens.add({ targets: this.reel, out: 0, duration: 300, ease: 'Cubic.in' })
    const wraps = down.map((c) => {
      const w = this.add.image(0, 0, 'rope-wrap').setScale(this.wide('rope-wrap', CAT) * 1.8).setAlpha(0)
      c.body.add(w)
      this.tweens.add({ targets: w, scale: this.wide('rope-wrap', CAT), alpha: 1, duration: 280, ease: 'Back.out' })
      c.shadow.setVisible(false)
      return w
    })
    sfx.creak()
    for (const c of down) this.tweens.add({ targets: c.body, angle: 720, duration: 600, ease: 'Sine.inOut' })
    await this.wait(400)
    oofs.forEach((o) => o.destroy())

    // A great big bowl comes up where the chef was.
    this.tweens.add({ targets: this.chef, scale: 0, duration: 180, ease: 'Back.in' })
    const bowlKey = 'rope-bowl', pot = this.add.image(0, 0, bowlKey).setScale(this.wide(bowlKey, BOWL))
    const bowl = this.add.container(0, 0, [pot]).setAngle(turn).setScale(0)
    this.root.add(bowl)
    this.tweens.add({ targets: bowl, scale: 1, duration: 300, ease: 'Back.out' })
    await this.wait(200)
    sfx.inhale()
    down.forEach((c) => {
      this.root.add(c.box)      // Out of the crowd, so it flies over the bowl.
      this.tweens.add({ targets: c.box, x: 0, y: 0, angle: turn, duration: 420, ease: 'Sine.inOut' })
      this.tweens.add({ targets: c.box, scale: 1.45, duration: 210, yoyo: true, ease: 'Sine.out' })
    })
    await this.wait(430)

    // Plop.
    down.forEach((c) => c.box.setVisible(false))
    wraps.forEach((w) => w.destroy())
    sfx.splash()
    buzz(250)
    this.cameras.main.shake(180, 0.01)
    this.burst(0, -20, [0xffc253, 0xffd98a, 0xffffff], 40, 'dot', 2)
    await this.tween({ targets: bowl, scaleX: 1.12, scaleY: 0.9, duration: 90, yoyo: true })
    await this.wait(150)

    // Up they pop, moustached.
    const many = down.length, each = many === 1 ? 1.85 : many === 2 ? 1.35 : 0.9
    const heads = down.map((c, i) => {
      const x = many === 1 ? 0 : (i - (many - 1) / 2) * (260 / (many - 1 || 1)) * (many === 2 ? 0.75 : 1)
      const part = (k: string, y = 0) => this.add.image(0, y, k).setOrigin(0.5, 0.62).setScale(this.wide(k, HEAD * each))
      // A dark copy just under the moustache, or a yellow cat would swallow it.
      const parts = [part(`rope-cat${c.spot.who}-head`), part('rope-moustache', 5 * each).setTint(0x5a2400).setAlpha(0.6), part('rope-moustache')]
      const head = this.add.container(x, 70, parts).setScale(0)
      bowl.add(head)
      this.tweens.add({ targets: head, y: -5, scale: 1, duration: 320, ease: 'Back.out' })
      this.tweens.add({ targets: head, angle: { from: -7, to: 7 }, duration: 330, delay: 320, yoyo: true, repeat: -1, ease: 'Sine.inOut' })
      return head
    })
    sfx.gulp()
    this.burst(0, 0, [0xffd98a, 0xffffff], 14, 'dot', 1.2)

    // Everybody else thinks it is the funniest thing they have seen.
    const laughs = others.map((c, i) => {
      this.face(c, 'happy')
      this.tweens.add({ targets: c.body, y: -26, duration: 130, delay: i * 40, yoyo: true, repeat: -1, ease: 'Sine.out' })
      const a = c.box.rotation
      return this.word(c.spot.x + Math.sin(a) * 135, c.spot.y - Math.cos(a) * 135, t('ha ha!'), 58, c.box.angle)
    })
    for (let i = 0; i < 4; i++) this.time.delayedCall(150 + i * 130, () => sfx.pop(i % 2 ? 7 : 5))
    await this.lossOver()

    const spots = this.cats.map((c) => ({ ...c.spot, x: c.home.x, y: c.home.y }))
    this.verdict({
      angle: side, color: PLAYERS[down[0].spot.who].hex, big: lost(down.map((c) => PLAYERS[c.spot.who].name)), small: t('Tripped on the noodle'), shade: 0.55,
      again: () => this.scene.restart({ spots }),
    })
    laughs.forEach((l) => l.destroy())
    heads.forEach((h) => h.setAngle(0))
    // The bowl stays in sight above the words, when they all face one way.
    if (side !== null) {
      this.root.bringToTop(bowl)
      const a = Phaser.Math.DegToRad(side)
      this.tweens.add({ targets: bowl, x: Math.sin(a) * 345, y: -Math.cos(a) * 345, scale: 0.62, duration: 350, ease: 'Cubic.out' })
    }
  }
}
