import { buzz, sfx } from '../sound'
import { GAMES } from '../games'
import { Stage } from '../stage'
import { BOBA_ART } from './boba'
import { ROPE_ART } from './rope'
import { GOPHER_ART } from './gopher'
import { DOORS_ART } from './doors'
import { CHEESE_ART } from './cheese'
import { CROC_ART } from './croc'
import { PIRANHA_ART } from './piranha'
import { HEADCOUNT_ART } from './headcount'
import { MEMORY_ART } from './memory'
import { PHOTOBOMB_ART } from './photobomb'
import { PIZZA_ART } from './pizza'
import { POCKY_ART } from './pocky'
import { POUR_ART } from './pour'
import { PUPPY_ART } from './puppy'
import { SUSHI_ART } from './sushi'
import { TICTAC_ART } from './tictac'
import { WAFFLE_ART } from './waffle'
import { HIVE_ART } from './hive'
import { game } from '../lang'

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
      const name = this.text(0, 196, game(g.scene).name, 62).setStroke('#4a0f22', 12)
      if (name.width > 560) name.setScale(560 / name.width)
      const c = this.add.container(0, 0, [toy, name])
      c.setSize(440, 420).setInteractive({ useHandCursor: true })
      c.on('pointerdown', () => {
        buzz(10); sfx.tap()
        this.input.enabled = false
        // With nothing, or Phaser hands over what the game was last given, such as how many were playing.
        this.tweens.add({ targets: c, scale: c.scale * 0.93, duration: 80, yoyo: true, onComplete: () => this.scene.start(g.scene, {}) })
      })
      // A little life, each toy in its own time.
      this.tweens.add({ targets: toy, y: -9, duration: 1500 + i * 260, yoyo: true, repeat: -1, ease: 'Sine.inOut' })
      this.root.add(c)
      return c
    })
    this.relayout()
    // Fetched early so a game is ready by the time somebody taps it.
    for (const f of [...CROC_ART, ...SUSHI_ART, ...PIRANHA_ART, ...PIZZA_ART, ...POCKY_ART, ...MEMORY_ART, ...POUR_ART, ...CHEESE_ART, ...TICTAC_ART, ...PUPPY_ART, ...HEADCOUNT_ART, ...PHOTOBOMB_ART, ...BOBA_ART, ...ROPE_ART, ...GOPHER_ART, ...DOORS_ART, ...WAFFLE_ART, ...HIVE_ART]) void fetch(f).catch(() => {})
  }

  protected arrange() {
    const tall = this.halfH > this.halfW * 1.4
    // Three across on the tall outer screen, five across on the open one. The two-player games share a row of their own at the bottom.
    const cols = tall ? 3 : 5, dy = tall ? 285 : 188, duels = GAMES.filter((g) => g.duel).length, others = GAMES.length - duels
    this.games.forEach((g, i) => {
      const duel = i >= others, row = duel ? Math.ceil(others / cols) : Math.floor(i / cols)
      const across = duel ? duels : Math.min(cols, others - row * cols), k = duel ? i - others : i % cols
      const dx = tall ? (duel ? 244 : 325) : 194
      g.setPosition((k - (across - 1) / 2) * dx, (tall ? -625 : -252) + row * dy).setScale(tall ? (duel ? 0.5 : 0.56) : 0.34)
    })
    this.title.setY(tall ? -800 : -400).setScale(tall ? 0.94 : 0.7)
  }
}
