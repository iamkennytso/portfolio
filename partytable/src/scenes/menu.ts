import { buzz, sfx } from '../sound'
import { Stage } from '../stage'
import { CROC_ART } from './croc'
import { DONUT_ART } from './donut'
import { MEMORY_ART } from './memory'
import { PIZZA_ART } from './pizza'
import { SUSHI_ART } from './sushi'

const GAMES = [
  { scene: 'pizza', art: 'menu-pizza', name: 'Pizza Roulette', size: 0.48 },
  { scene: 'croc', art: 'menu-croc', name: 'Croc Dentist', size: 0.62 },
  { scene: 'sushi', art: 'menu-sushi', name: 'Last Sushi', size: 0.52 },
  { scene: 'donut', art: 'menu-donut', name: 'Donut Roulette', size: 0.5 },
  { scene: 'memory', art: 'menu-cards', name: 'Memory Match', size: 0.58 },
]

/** Where each game sits on the tall outer screen: two, one, two. */
const TALL: [number, number][] = [[-190, -450], [190, -450], [0, 30], [-190, 510], [190, 510]]

export class Menu extends Stage {
  private games: Phaser.GameObjects.Container[] = []
  private title!: Phaser.GameObjects.Image

  constructor() { super('menu') }

  preload() {
    for (const k of ['menu-wood', 'menu-wood-far', 'menu-title', ...GAMES.map((g) => g.art)]) this.load.image(k, `art/${k}.webp`)
  }

  create() {
    this.stage('menu-wood', false)
    this.title = this.add.image(0, 0, 'menu-title').setScale(0.94)
    this.root.add(this.title)
    this.games = GAMES.map((g, i) => {
      const toy = this.add.image(0, 0, g.art).setScale(g.size)
      const c = this.add.container(0, 0, [toy, this.text(0, 196, g.name, 46).setStroke('#4a0f22', 12)])
      c.setSize(440, 420).setInteractive({ useHandCursor: true })
      c.on('pointerdown', () => {
        buzz(10); sfx.tap()
        this.input.enabled = false
        this.tweens.add({ targets: c, scale: c.scale * 0.93, duration: 80, yoyo: true, onComplete: () => this.scene.start(g.scene) })
      })
      // A little life, each toy in its own time.
      this.tweens.add({ targets: toy, y: -9, duration: 1500 + i * 260, yoyo: true, repeat: -1, ease: 'Sine.inOut' })
      this.root.add(c)
      return c
    })
    this.relayout()
    // Fetched early so a game is ready by the time somebody taps it.
    for (const f of [...CROC_ART, ...SUSHI_ART, ...DONUT_ART, ...PIZZA_ART, ...MEMORY_ART]) void fetch(f).catch(() => {})
  }

  protected arrange() {
    const tall = this.halfH > this.halfW * 1.4
    this.games.forEach((g, i) => (tall ? g.setPosition(...TALL[i]) : i < 3 ? g.setPosition(i * 325 - 325, -120) : g.setPosition(i * 360 - 1260, 270)).setScale(tall ? 1 : 0.69))
    this.title.setY(tall ? -800 : -400).setScale(tall ? 0.94 : 0.7)
  }
}
