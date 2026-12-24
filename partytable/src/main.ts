import '@fontsource/lilita-one'
import * as Phaser from 'phaser'
import { lang } from './lang'
import { letters } from './lettering'
import { registerSW } from 'virtual:pwa-register'
import { SinkingBoba } from './scenes/boba'
import { NoodleRope } from './scenes/rope'
import { GopherGarden } from './scenes/gopher'
import { PickADoor } from './scenes/doors'
import { CheeseCutter } from './scenes/cheese'
import { Croc } from './scenes/croc'
import { Photobomb } from './scenes/photobomb'
import { PiranhaRoulette } from './scenes/piranha'
import { HowTo } from './scenes/howto'
import { Headcount } from './scenes/headcount'
import { Memory } from './scenes/memory'
import { Menu } from './scenes/menu'
import { PizzaRoulette } from './scenes/pizza'
import { HungryPuppy } from './scenes/puppy'
import { PockyRoulette } from './scenes/pocky'
import { PerfectPour } from './scenes/pour'
import { Sushi } from './scenes/sushi'
import { CandyTacToe } from './scenes/tictac'
import { WaffleFour } from './scenes/waffle'
import { HoneySqueeze } from './scenes/hive'

registerSW({ immediate: true })

const dpr = () => Math.min(window.devicePixelRatio || 1, 3)
const size = () => ({ width: Math.round(innerWidth * dpr()), height: Math.round(innerHeight * dpr()) })

async function start() {
  // Phaser draws text once, so the lettering has to be here first.
  await letters(lang())
  const game = new Phaser.Game({
    type: Phaser.AUTO,
    backgroundColor: '#1c0f0a',
    scale: { mode: Phaser.Scale.NONE, ...size(), zoom: 1 / dpr() },
    input: { activePointers: 10 },
    disableContextMenu: true,
    scene: [Menu, Croc, Memory, Sushi, PiranhaRoulette, PizzaRoulette, PockyRoulette, PerfectPour, CheeseCutter, CandyTacToe, HungryPuppy, Headcount, Photobomb, SinkingBoba, NoodleRope, GopherGarden, PickADoor, WaffleFour, HoneySqueeze, HowTo],
  })
  addEventListener('resize', () => {
    const s = size()
    game.scale.setZoom(1 / dpr())
    game.scale.resize(s.width, s.height)
    // Phaser leaves the old css size behind when the pixel ratio is 1, which stretches the picture.
    game.canvas.style.width = innerWidth + 'px'
    game.canvas.style.height = innerHeight + 'px'
    game.scale.refresh()
  })
  if (import.meta.env.DEV) Object.assign(window, { game })
}

// Keep the screen on while it is out on the table. Only works over https.
let lock: WakeLockSentinel | null = null
async function stayAwake() {
  if (document.visibilityState !== 'visible' || (lock && !lock.released)) return
  try { lock = (await navigator.wakeLock?.request('screen')) ?? null } catch { /* low battery, or not allowed */ }
}
addEventListener('pointerdown', () => void stayAwake())
document.addEventListener('visibilitychange', () => void stayAwake())

void start()
