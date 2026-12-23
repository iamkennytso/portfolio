import '@fontsource/lilita-one'
import * as Phaser from 'phaser'
import { registerSW } from 'virtual:pwa-register'
import { Croc } from './scenes/croc'
import { DonutRoulette } from './scenes/donut'
import { Memory } from './scenes/memory'
import { Menu } from './scenes/menu'
import { PizzaRoulette } from './scenes/pizza'
import { Sushi } from './scenes/sushi'

registerSW({ immediate: true })

const dpr = () => Math.min(window.devicePixelRatio || 1, 3)
const size = () => ({ width: Math.round(innerWidth * dpr()), height: Math.round(innerHeight * dpr()) })

async function start() {
  // Phaser draws text once, so the lettering has to be here first.
  await document.fonts.load('40px "Lilita One"').catch(() => {})
  const game = new Phaser.Game({
    type: Phaser.AUTO,
    backgroundColor: '#1c0f0a',
    scale: { mode: Phaser.Scale.NONE, ...size(), zoom: 1 / dpr() },
    input: { activePointers: 10 },
    disableContextMenu: true,
    scene: [Menu, Croc, Memory, Sushi, DonutRoulette, PizzaRoulette],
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
