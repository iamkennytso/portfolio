import * as Phaser from 'phaser'
import { stats } from '../analytics'
import { paint } from '../art'
import { gather, type Spot } from '../gather'
import { CAT_HALF, FRAME, FRAME_H, FRAME_W, NEVER, catAt, clear, judge, lay, losers, missed, newWalk, words, type Cat, type Shot, type Walk } from '../logic/photobomb'
import { facing } from '../logic/unlucky'
import { buzz, sfx } from '../sound'
import { Stage } from '../stage'
import { PLAYERS, css } from '../table'
import { lost, t } from '../lang'

/** The family, left to right: where each stands and how wide it is. */
const FAMILY = [
  { key: 'taco', x: -128, y: -28, w: 150 }, { key: 'pancakes', x: 8, y: -58, w: 138 },
  { key: 'cupcake', x: 130, y: -36, w: 110 }, { key: 'berry', x: 238, y: -10, w: 82 },
]
const IMAGES = ['table', 'table-far', 'cat-a', 'cat-b', 'cat-lick', 'cat-smug', 'cat-scared',
  ...PLAYERS.map((_, i) => `camera${i}`), ...FAMILY.flatMap((f) => [`${f.key}-happy`, `${f.key}-mad`])].map((k) => `photobomb-${k}`)
export const PHOTOBOMB_ART = IMAGES.map((k) => `art/${k}.webp`)

/** Where the cat's feet go, and how wide its picture is, nose to tail, as the rules have it. */
const CAT_Y = 100, CAT_W = CAT_HALF * 2
/** The frame's middle height, and half its width and height. */
const FY = (FRAME.top + FRAME.bottom) / 2, FW = FRAME_W / 2
/** A camera's width, how close together players can sit, and how far from a camera a tap still counts as its own. */
const CAMERA = 132, APART = 190, REACH = 210
/** A photo's size before it is scaled to fit. */
const CARD_W = 260, CARD_H = 290

type State = 'gather' | 'count' | 'walk' | 'reveal' | 'end'
interface Food { box: Phaser.GameObjects.Container; pic: Phaser.GameObjects.Image; key: string; x: number; y: number }
interface Snapper {
  spot: Spot
  /** Where they tapped, as a part of the way to the edges, so that it survives a fold. */
  home: { x: number; y: number }
  box: Phaser.GameObjects.Container
  body: Phaser.GameObjects.Container
  pic: Phaser.GameObjects.Image
  /** The one press of the shutter: what the cat was doing then, and what that is worth. */
  got: { cat: Cat | null; shot: Shot } | null
  card: Phaser.GameObjects.Container | null
}

export class Photobomb extends Stage {
  state: State = 'gather'
  walk: Walk | null = null
  /** When the cat set off, on the same clock as the touches. */
  began = 0
  crew: Snapper[] = []
  private last = 0
  private step = 0
  private world!: Phaser.GameObjects.Container
  private mid!: Phaser.GameObjects.Container
  private back!: Phaser.GameObjects.Graphics
  private marks!: Phaser.GameObjects.Container
  private cameras_!: Phaser.GameObjects.Container
  private food: Food[] = []
  private puss!: Phaser.GameObjects.Container
  private pussPic!: Phaser.GameObjects.Image
  private words: Phaser.GameObjects.Container | null = null
  private dim!: Phaser.GameObjects.Rectangle

  constructor() { super('photobomb') }

  preload() { for (const k of IMAGES) this.load.image(k, `art/${k}.webp`) }

  create() {
    this.stage('photobomb-table')
    this.paintBits()
    this.state = 'gather'
    this.walk = null
    this.words = null
    this.crew = []
    PLAYERS.forEach((_, i) => { if (this.textures.exists(`photobomb-shot${i}`)) this.textures.remove(`photobomb-shot${i}`) })

    this.makeMiddle()
    this.cameras_ = this.add.container(0, 0)
    // Puts the table in the shade while the photos are up.
    this.dim = this.add.rectangle(0, 0, 4000, 4000, 0x12061a).setAlpha(0)
    this.world = this.add.container(0, 0, [this.mid, this.cameras_, this.dim])
    // Under the corner buttons, so that nothing ever hides them.
    this.root.addAt(this.world, 1)
    this.relayout()

    this.input.on('pointerdown', (p: Phaser.Input.Pointer, over: unknown[]) => { if (!over.length) this.press(p) })
    void gather(this, { color: 0xffc93d, apart: APART, add: (at) => this.join(at), remove: (box) => this.leave(box) }).then(() => this.begin())
  }

  private get k() { return this.halfH > this.halfW * 1.4 ? 1.3 : 1 }

  protected arrange() {
    this.mid.setScale(this.k)
    this.words?.setY(FY * this.k).setScale(this.k)
    this.place(false)
    if (this.state === 'reveal') this.layCards(false)
  }

  // ---------- who is playing

  private join(spot: Spot) {
    // Clear of the corner buttons, which gather() does not know about.
    if (Math.abs(spot.x) > this.halfW - 190 && spot.y > this.halfH - 190) spot.x = Math.sign(spot.x) * (this.halfW - 190)
    const color = PLAYERS[spot.who].hex
    const glow = this.add.image(0, 8, 'dot').setTint(color).setAlpha(0.8).setDisplaySize(230, 190)
    const shade = this.add.ellipse(0, 46, 118, 30, 0x1a0500, 0.3)
    const pic = this.add.image(0, 0, `photobomb-camera${spot.who}`)
    pic.setScale(CAMERA / pic.width)
    const body = this.add.container(0, 0, [pic])
    const box = this.add.container(spot.x, spot.y, [glow, shade, body]).setAngle(facing(spot.x, spot.y, this.halfW, this.halfH))
    this.cameras_.add(box)
    this.crew.push({ spot, home: { x: spot.x / this.halfW, y: spot.y / this.halfH }, box, body, pic, got: null, card: null })
    box.setScale(0.2)
    this.tweens.add({ targets: box, scale: 1, duration: 340, ease: 'Back.out' })
    return box
  }

  private leave(box: Phaser.GameObjects.Container) {
    this.crew = this.crew.filter((c) => c.box !== box)
    this.tweens.add({ targets: box, scale: 0, duration: 150, onComplete: () => box.destroy() })
  }

  /** Puts every camera by its player, and once the game is on, out of the way of the picture. */
  private place(gently: boolean) {
    const at = this.crew.map((c) => ({
      x: Phaser.Math.Clamp(c.home.x * this.halfW, -this.halfW + 90, this.halfW - 90),
      y: Phaser.Math.Clamp(c.home.y * this.halfH, -this.halfH + 90, this.halfH - 90),
    }))
    const to = this.state === 'gather' ? at : clear(at, this.halfW, this.halfH, this.k)
    this.crew.forEach((c, i) => {
      // gather() looks at this to know whose camera a tap is on.
      c.spot.x = to[i].x; c.spot.y = to[i].y
      c.box.setAngle(facing(at[i].x, at[i].y, this.halfW, this.halfH))
      // A tall phone is narrow, so everything on it is a size up.
      c.pic.setScale((CAMERA * (this.k > 1 ? 1.2 : 1)) / c.pic.width)
      this.tweens.killTweensOf(c.box)
      c.box.setScale(1)
      if (gently) this.tweens.add({ targets: c.box, x: to[i].x, y: to[i].y, duration: 600, ease: 'Sine.inOut' })
      else c.box.setPosition(to[i].x, to[i].y)
    })
  }

  // ---------- the picture

  private makeMiddle() {
    this.back = this.add.graphics()
    this.back.fillStyle(0xffffff, 0.2).fillRect(-FW, FRAME.top, FRAME_W, FRAME_H)
    this.back.lineStyle(5, 0xffffff, 0.8)
    for (let y = FRAME.top + 20; y < FRAME.bottom - 30; y += 34) this.back.lineBetween(0, y, 0, y + 18)

    this.food = [...FAMILY].sort((a, b) => a.y - b.y).map((f) => {
      const pic = this.add.image(0, 8, `photobomb-${f.key}-happy`).setOrigin(0.5, 1)
      pic.setScale(f.w / pic.width)
      const box = this.add.container(f.x, f.y, [this.add.ellipse(0, -2, f.w * 0.86, 24, 0x1a0500, 0.25), pic])
      return { key: f.key, x: f.x, y: f.y, box, pic }
    })
    this.pussPic = this.add.image(0, 10, 'photobomb-cat-a').setOrigin(0.5, 1)
    this.pussPic.setScale(CAT_W / this.pussPic.width)
    this.puss = this.add.container(0, CAT_Y, [this.add.ellipse(-4, -2, 180, 30, 0x1a0500, 0.27), this.pussPic]).setVisible(false)

    const g = this.add.graphics()
    for (const [color, wide] of [[0x1b1020, 20], [0xffffff, 11]]) {
      g.lineStyle(wide, color)
      for (const [x, sx] of [[-FW, 1], [FW, -1]]) for (const [y, sy] of [[FRAME.top, 1], [FRAME.bottom, -1]]) {
        g.beginPath(); g.moveTo(x + sx * 62, y); g.lineTo(x, y); g.lineTo(x, y + sy * 62); g.strokePath()
      }
    }
    // The middle, which is what the cat is after: an arrow from above and one from below.
    for (const [y, s] of [[FRAME.top, 1], [FRAME.bottom, -1]]) {
      g.fillStyle(0xffe45e).lineStyle(6, 0x1b1020)
      g.strokeTriangle(-24, y - s * 6, 24, y - s * 6, 0, y + s * 30).fillTriangle(-24, y - s * 6, 24, y - s * 6, 0, y + s * 30)
    }
    const dot = this.add.circle(-FW + 30, FRAME.top + 30, 11, 0xff3348).setStrokeStyle(3, 0xffffff)
    this.tweens.add({ targets: dot, alpha: 0.2, duration: 500, yoyo: true, repeat: -1 })
    this.marks = this.add.container(0, 0, [g, dot])
    this.mid = this.add.container(0, 0, [this.back, ...this.food.map((f) => f.box), this.puss, this.marks])
    // Nothing on the table until everybody has sat down.
    for (const o of [this.back, this.marks, ...this.food.map((f) => f.box)]) o.setVisible(false)
  }

  private async begin() {
    stats.played(this.crew.length)
    this.state = 'count'
    this.place(true)
    for (const o of [this.back, this.marks]) { o.setVisible(true).setAlpha(0); this.tweens.add({ targets: o, alpha: 1, duration: 400 }) }
    this.food.forEach((f, i) => {
      f.box.setVisible(true).setScale(0)
      this.tweens.add({ targets: f.box, scale: 1, duration: 350, delay: 100 + i * 90, ease: 'Back.out' })
      this.tweens.add({ targets: f.pic, scaleY: f.pic.scaleY * 1.035, duration: 900 + Math.random() * 400, delay: Math.random() * 600, yoyo: true, repeat: -1, ease: 'Sine.inOut' })
    })
    const big = this.text(0, 0, '', 180, '#ffe45e').setStroke('#1b1020', 24)
    const how = t('One shot each!\nSnap the cat\nin the middle')
    this.words = this.add.container(0, FY * this.k, [big,
      this.text(0, 165, how, 46).setStroke('#1b1020', 12),
      this.text(0, -165, how, 46).setStroke('#1b1020', 12).setAngle(180),
    ]).setScale(this.k)
    this.world.add(this.words)
    for (const n of ['3', '2', '1']) {
      sfx.tick(300)
      buzz(20)
      big.setText(n).setScale(1.5)
      this.tweens.add({ targets: big, scale: 1, duration: 220, ease: 'Back.out' })
      await this.wait(800)
    }
    this.words.destroy()
    this.words = null
    sfx.glint()
    this.walk = newWalk(this.halfW / this.k + CAT_HALF + 15)
    this.began = this.last = performance.now()
    this.step = 0
    this.puss.setVisible(true)
    this.state = 'walk'
    this.waddle(catAt(this.walk, 0))
  }

  // ---------- the walk

  protected wasAway(ms: number) { this.began += ms; this.last += ms }

  update() {
    if (this.state !== 'walk' && this.state !== 'reveal') return
    const now = performance.now()
    // A screen that was put away holds the cat where it was.
    if (now - this.last > 500) this.began += now - this.last - 16
    this.last = now
    const cat = catAt(this.walk!, (now - this.began) / 1000)
    this.waddle(cat)
    if (cat.done && this.state === 'walk') void this.reveal()
  }

  private waddle(cat: Cat) {
    const step = Math.floor(cat.gone / 34), walking = cat.pose === 'walk'
    this.puss.x = cat.x
    this.pussPic.setTexture(this.poseOf(cat)).setFlipX(cat.face < 0)
    this.pussPic.y = 10 - (walking ? Math.abs(Math.sin((cat.gone / 34) * Math.PI)) * 7 : cat.pose === 'lick' ? Math.abs(Math.sin(performance.now() / 110)) * 3 : 0)
    this.pussPic.setAngle(walking ? Math.sin((cat.gone / 34) * Math.PI) * 3 : 0)
    if (step !== this.step) {
      this.step = step
      if (step % 2 === 0 && this.state === 'walk' && Math.abs(cat.x) < this.halfW) sfx.deal()
    }
  }

  private poseOf(cat: Cat) {
    return cat.pose === 'lick' ? 'photobomb-cat-lick' : cat.pose === 'walk' && Math.floor(cat.gone / 34) % 2 ? 'photobomb-cat-b' : 'photobomb-cat-a'
  }

  private press(p: Phaser.Input.Pointer) {
    if (this.state !== 'walk') return
    const x = (p.x - this.root.x) / this.root.scale, y = (p.y - this.root.y) / this.root.scale
    // Only ever the nearest camera, so a second tap can never take somebody else's picture.
    let mine: Snapper | null = null, far = REACH
    for (const c of this.crew) {
      const d = Math.hypot(c.box.x - x, c.box.y - y)
      if (d < far) { far = d; mine = c }
    }
    if (!mine || mine.got) return
    // Where the cat was when the finger landed, not when the game got round to hearing of it.
    const cat = catAt(this.walk!, (Math.min(p.downTime, performance.now()) - this.began) / 1000)
    mine.got = { cat, shot: judge(cat.x) }
    this.click(mine)
    if (this.crew.every((c) => c.got)) this.time.delayedCall(500, () => { if (this.state === 'walk') void this.reveal() })
  }

  /** All anyone learns for now: that this camera has been used. */
  private click(c: Snapper) {
    sfx.flip()
    sfx.tick(100)
    buzz(30)
    const spark = this.add.image(36, -26, 'dot').setDisplaySize(30, 30)
    c.body.add(spark)
    this.tweens.add({ targets: spark, scale: 6, alpha: 0, duration: 260, ease: 'Quad.out', onComplete: () => spark.destroy() })
    this.tweens.add({ targets: c.body, scale: { from: 0.8, to: 1 }, duration: 220, ease: 'Back.out' })
    c.pic.setTint(0x8c8494)
  }

  // ---------- the photos

  private async reveal() {
    this.state = 'reveal'
    for (const c of this.crew) if (!c.got) { c.got = { cat: null, shot: NEVER }; c.pic.setTint(0x8c8494) }
    await this.wait(350)
    this.tweens.add({ targets: this.dim, alpha: 0.55, duration: 250 })
    const all = this.crew.map((c) => {
      this.takePhoto(c)
      const p = PLAYERS[c.spot.who], shot = c.got!.shot, g = this.add.graphics()
      g.fillStyle(0x000000, 0.4).fillRoundedRect(-CARD_W / 2 + 6, -CARD_H / 2 + 10, CARD_W, CARD_H, 14)
      g.fillStyle(0xfff8ea).fillRoundedRect(-CARD_W / 2, -CARD_H / 2, CARD_W, CARD_H, 14)
      g.lineStyle(10, p.hex).strokeRoundedRect(-CARD_W / 2, -CARD_H / 2, CARD_W, CARD_H, 14)
      const pic = this.add.image(0, -24, `photobomb-shot${c.spot.who}`).setDisplaySize(232, 225)
      const says = this.text(0, 116, words(shot), 50, css(p.hex)).setStroke('#1b1020', 11).setScale(0)
      c.card = this.add.container(c.box.x, c.box.y, [g, pic, says]).setAngle(c.box.angle).setScale(0.1)
      this.world.add(c.card)
      return { says, shot }
    })
    sfx.creak()
    sfx.flip()
    await this.layCards(true)
    all.forEach(({ says }) => this.tweens.add({ targets: says, scale: 1, duration: 260, delay: 150, ease: 'Back.out' }))
    await this.wait(400)
    if (all.some((a) => a.shot.pct === 0)) {
      sfx.match()
      buzz([30, 40, 30])
      this.crew.forEach((c) => {
        if (c.got!.shot.pct !== 0) return
        const hearts = this.add.particles(c.card!.x, c.card!.y, 'photobomb-heart', { speed: { min: 150, max: 450 }, lifespan: 800, scale: { start: 1, end: 0.2 }, rotate: { min: -30, max: 30 }, gravityY: 300, emitting: false })
        this.world.add(hearts)
        hearts.explode(20)
        // Bursting out from behind, so that the word can still be read.
        this.world.bringToTop(c.card!)
        this.time.delayedCall(1000, () => hearts.destroy())
      })
    } else sfx.pop(2)
    // Long enough for everybody to find theirs and look at the others.
    await this.wait(2600)
    await this.end()
  }

  private async layCards(slide: boolean) {
    const out = this.crew.filter((c) => c.card)
    if (!out.length) return
    const { scale, at } = lay(out.map((c) => c.box), this.halfW, this.halfH, Math.max(CARD_W, CARD_H))
    await Promise.all(out.map((c, i) => {
      // The short way round to square on to its player, with a touch of tilt.
      const to = { x: at[i].x, y: at[i].y, scale, angle: c.box.angle + (i % 2 ? 2 : -2) }
      if (slide) return this.tween({ targets: c.card, ...to, duration: 480, ease: 'Back.out', easeParams: [0.9] })
      this.tweens.killTweensOf(c.card!)
      c.card!.setPosition(to.x, to.y).setScale(scale).setAngle(to.angle)
    }))
  }

  /** Paints exactly what was in the frame: the table, the family, and as much of the cat as was there. */
  private takePhoto(who: Snapper) {
    const key = `photobomb-shot${who.spot.who}`, { cat, shot } = who.got!
    const t = this.textures.createCanvas(key, FRAME_W, FRAME_H)!, c = t.getContext()
    c.translate(FW, -FRAME.top)
    const source = (k: string) => this.textures.get(k).getSourceImage() as HTMLImageElement
    const table = source('photobomb-table'), per = table.width / 1350
    c.drawImage(table, (675 - FW) * per, (1150 + FRAME.top) * per, FRAME_W * per, FRAME_H * per, -FW, FRAME.top, FRAME_W, FRAME_H)
    const stand = (k: string, x: number, foot: number, w: number, shade: number, flip = false) => {
      const img = source(k), h = (w * img.height) / img.width
      c.save()
      c.translate(x, 0)
      c.fillStyle = 'rgba(30,8,0,.25)'
      c.beginPath(); c.ellipse(0, foot - 2, shade, 14, 0, 0, Math.PI * 2); c.fill()
      if (flip) c.scale(-1, 1)
      c.drawImage(img, -w / 2, foot + 8 - h, w, h)
      c.restore()
    }
    for (const f of FAMILY) {
      // Whoever the cat is crowding is not pleased about it.
      const cross = cat && !missed(shot) && Math.abs(f.x - cat.x) < 150
      stand(`photobomb-${f.key}-${cross ? 'mad' : 'happy'}`, f.x, f.y, f.w, f.w * 0.43)
    }
    // Where the middle was, to see how far off.
    c.strokeStyle = 'rgba(255,255,255,.9)'; c.lineWidth = 6; c.setLineDash([18, 14])
    c.beginPath(); c.moveTo(0, FRAME.top); c.lineTo(0, FRAME.bottom); c.stroke()
    if (cat) stand(shot.pct === 0 ? 'photobomb-cat-smug' : this.poseOf(cat), cat.x, CAT_Y + 2, CAT_W, 90, cat.face < 0)
    c.fillStyle = '#ffe45e'; c.strokeStyle = '#1b1020'; c.lineWidth = 6; c.setLineDash([])
    for (const [y, s] of [[FRAME.top, 1], [FRAME.bottom, -1]]) { c.beginPath(); c.moveTo(-22, y); c.lineTo(22, y); c.lineTo(0, y + s * 30); c.closePath(); c.stroke(); c.fill() }
    const v = c.createRadialGradient(0, FY, 150, 0, FY, 260)
    v.addColorStop(0, 'rgba(255,200,120,0)'); v.addColorStop(1, 'rgba(70,20,40,.4)')
    c.fillStyle = v
    c.fillRect(-FW, FRAME.top, FRAME_W, FRAME_H)
    t.refresh()
  }

  // ---------- the end

  private async end() {
    const out = losers(this.crew.map((c) => c.got!.shot))
    // First the worst of them are picked out.
    sfx.miss()
    this.crew.forEach((c, i) => {
      if (out.includes(i)) {
        this.world.bringToTop(c.card!)
        this.tweens.add({ targets: c.card, scale: c.card!.scale * 1.14, duration: 180, yoyo: true, repeat: 1 })
      } else this.tweens.add({ targets: c.card, alpha: 0.4, duration: 200 })
    })
    await this.wait(900)
    this.state = 'end'
    this.lossBegins()
    this.tweens.add({ targets: this.dim, alpha: 0, duration: 250 })
    await Promise.all(this.crew.map((c) => this.tween({ targets: c.card, x: c.box.x, y: c.box.y, scale: 0, duration: 260, ease: 'Cubic.in' })))
    for (const c of this.crew) { c.card!.destroy(); c.card = null }
    await this.chase()
    await this.lossOver()
    const names = out.map((i) => PLAYERS[this.crew[i].spot.who].name)
    const big = out.length === this.crew.length && out.length > 2 ? t('Everyone loses!')
      : out.length > 3 ? t('{n} players lose!', { n: out.length }) : lost(names)
    const first = this.crew[out[0]], worst = first.got!.shot
    this.verdict({
      angle: out.length === 1 ? facing(first.box.x, first.box.y, this.halfW, this.halfH) : null,
      color: out.length === 1 ? PLAYERS[first.spot.who].hex : 0xffc93d, big, shade: 0.5,
      small: worst.pct === 0 ? t('A purrfect tie') : missed(worst) ? t('No cat in the photo') : t('Furthest out: {result}', { result: words(worst) }),
      again: () => this.scene.restart(),
    })
  }

  /** The family has had enough: round the table after the cat, and then the food flies. */
  private async chase() {
    this.tweens.add({ targets: [this.back, this.marks], alpha: 0, duration: 200 })
    sfx.sting()
    buzz([40, 40, 120])
    // Out of the picture and loose on the table.
    const k = this.k, runners = [this.puss, ...this.food.map((f) => f.box)]
    for (const r of runners) { this.tweens.killTweensOf(r); this.world.add(r.setPosition(r.x * k, r.y * k).setScale(k)) }
    this.puss.setVisible(true).setX(Phaser.Math.Clamp(this.puss.x, -this.halfW + 130, this.halfW - 130))
    const shouts = [0, 180].map((a) => this.text(0, a ? -400 : 400, t('RUINED!'), 130, '#ffe45e').setStroke('#7a0d12', 24).setAngle(a).setScale(0.2))
    this.world.add(shouts)
    this.tweens.add({ targets: shouts, scale: 1, duration: 250, ease: 'Back.out' })
    for (const f of this.food) {
      this.tweens.killTweensOf(f.pic)
      f.pic.setTexture(`photobomb-${f.key}-mad`)
    }
    this.pussPic.setTexture('photobomb-cat-scared').setAngle(0).setY(10)
    await this.tween({ targets: this.puss, y: this.puss.y - 70, duration: 140, yoyo: true })

    const from = runners.map((r) => ({ x: r.x, y: r.y }))
    const lap = { t: 0 }
    let hops = 0
    await this.tween({
      targets: lap, t: 1, duration: 1100,
      onUpdate: () => {
        runners.forEach((r, i) => {
          // Each a little behind the one in front.
          const a = Math.PI * 0.6 + lap.t * Math.PI * 2.8 - (i ? 0.55 + i * 0.5 : 0), join = Math.min(1, lap.t * 3.5)
          const x = Math.cos(a) * 340, y = Math.sin(a) * 220 * k
          const hop = Math.abs(Math.sin(lap.t * 22 + i)) * 34
          r.setPosition(from[i].x + (x - from[i].x) * join, from[i].y + (y - from[i].y) * join - hop)
          r.setAngle(Math.sin(lap.t * 26 + i) * 9)
          if (i === 0) this.pussPic.setFlipX(Math.sin(a) > 0)
        })
        for (const r of [...runners].sort((p, q) => p.y - q.y)) this.world.bringToTop(r)
        for (const s of shouts) this.world.bringToTop(s)
        const h = Math.floor(lap.t * 8)
        if (h !== hops) { hops = h; sfx.pop(h % 4) }
      },
    })

    // Splat, splat, all over the lens.
    const mess = [
      [-170, -90, 620, 0xff6fb0], [210, 110, 560, 0xe0362a], [150, -250, 470, 0xf0931a], [-230, 250, 500, 0x6ccf45],
      [30, 40, 760, 0xff6fb0], [-300, -330, 430, 0xffd23f], [320, 330, 480, 0x8a4fd0],
    ]
    const tx = Math.max(1, this.halfW / 500), ty = Math.max(1, this.halfH / 500)
    for (const [i, [x, y, size, tint]] of mess.entries()) {
      const at = { x: x * tx, y: y * ty }, f = this.food[i]
      const land = () => {
        f?.box.setVisible(false)
        this.splat(at.x, at.y, size, tint, i * 67)
        if (i % 2 === 0) { sfx.splat(); buzz(50) }
        this.cameras.main.shake(90, 0.008)
      }
      // The first few are the family themselves, throwing themselves at the lens.
      if (!f) land()
      else {
        this.world.bringToTop(f.box)
        this.tweens.add({ targets: f.box, ...at, scale: 2.8, angle: i % 2 ? 40 : -40, duration: 150, ease: 'Quad.in', onComplete: land })
      }
      await this.wait(75)
    }
    await this.wait(150)
    for (const s of shouts) this.world.bringToTop(s)
    this.tweens.add({ targets: shouts, alpha: 0, scale: 1.3, duration: 150 })
  }

  private splat(x: number, y: number, size: number, tint: number, angle: number) {
    const goo = this.add.image(x, y, 'photobomb-splat').setTint(tint).setAngle(angle)
    goo.setDisplaySize(size, size)
    const shine = this.add.image(x, y, 'photobomb-shine').setDisplaySize(size, size)
    const full = goo.scale
    goo.setScale(full * 0.1)
    shine.setScale(full * 0.1)
    this.world.add([goo, shine])
    this.tweens.add({ targets: [goo, shine], scale: full, duration: 130, ease: 'Back.out' })
    this.tweens.add({ targets: [goo, shine], y: y + 40, duration: 1400, delay: 130, ease: 'Sine.out' })
    const bits = this.add.particles(x, y, 'sprinkle', { speed: { min: 150, max: 650 }, lifespan: 600, rotate: { min: 0, max: 360 }, scale: { start: 0.9, end: 0.5 }, gravityY: 500, tint: [0xffe04a, 0x7fe0ff, 0xffffff, 0x9be66a, 0xff5d86], emitting: false })
    this.world.add(bits)
    bits.explode(14)
    this.time.delayedCall(800, () => bits.destroy())
  }

  private paintBits() {
    const blob = (c: CanvasRenderingContext2D, x: number, y: number, rx: number, ry = rx, turn = 0) => { c.beginPath(); c.ellipse(x, y, rx, ry, turn, 0, Math.PI * 2); c.fill() }
    paint(this, 'photobomb-splat', 300, 300, (c) => {
      // White through grey, so that each one can be tinted and still look wet.
      const g = c.createRadialGradient(130, 120, 10, 150, 150, 150)
      g.addColorStop(0, '#ffffff'); g.addColorStop(0.55, '#ececec'); g.addColorStop(1, '#c4c4c4')
      c.fillStyle = c.strokeStyle = g
      c.lineCap = 'round'
      blob(c, 150, 150, 80)
      for (let i = 0; i < 13; i++) {
        const a = (i / 13) * Math.PI * 2 + ((i * 7) % 5) * 0.04, far = 82 + ((i * 37) % 31), r = 11 + ((i * 53) % 17)
        const x = 150 + Math.cos(a) * far, y = 150 + Math.sin(a) * far
        c.lineWidth = r * 1.1
        c.beginPath(); c.moveTo(150, 150); c.lineTo(x, y); c.stroke()
        blob(c, x, y, r)
        if (i % 3 === 0) blob(c, 150 + Math.cos(a + 0.22) * 138, 150 + Math.sin(a + 0.22) * 138, 8)
      }
      c.strokeStyle = 'rgba(0,0,0,.1)'; c.lineWidth = 14
      c.beginPath(); c.arc(150, 150, 66, 0, Math.PI * 0.75); c.stroke()
    })
    paint(this, 'photobomb-shine', 300, 300, (c) => {
      c.strokeStyle = c.fillStyle = 'rgba(255,255,255,.75)'
      c.lineCap = 'round'; c.lineWidth = 13
      c.beginPath(); c.arc(150, 150, 58, Math.PI * 1.08, Math.PI * 1.38); c.stroke()
      blob(c, 101, 160, 7)
      blob(c, 196, 104, 15, 9, 0.7)
      c.fillStyle = 'rgba(255,255,255,.45)'
      for (const [x, y, r] of [[178, 176, 6], [130, 205, 9], [214, 148, 4], [160, 112, 4]]) blob(c, x, y, r)
    })
    paint(this, 'photobomb-heart', 44, 40, (c) => {
      c.beginPath(); c.moveTo(22, 37)
      c.bezierCurveTo(-8, 18, 6, -6, 22, 10)
      c.bezierCurveTo(38, -6, 52, 18, 22, 37)
      c.fillStyle = '#ff5d86'; c.fill(); c.lineWidth = 3; c.strokeStyle = '#fff6e6'; c.stroke()
    })
  }
}
