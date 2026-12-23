import * as Phaser from 'phaser'

/** Textures are painted at twice the design size, so an image is shown at PX to be its design size. */
const R = 2
export const PX = 1 / R
type Ctx = CanvasRenderingContext2D

export function paint(s: Phaser.Scene, key: string, w: number, h: number, draw: (c: Ctx) => void) {
  if (s.textures.exists(key)) return
  const t = s.textures.createCanvas(key, w * R, h * R)!
  const c = t.getContext()
  c.scale(R, R)
  draw(c)
  t.refresh()
}

const radial = (c: Ctx, x: number, y: number, r: number, ...stops: string[]) => {
  const g = c.createRadialGradient(x, y, 0, x, y, r)
  stops.forEach((k, i) => g.addColorStop(i / (stops.length - 1), k))
  return g
}
const linear = (c: Ctx, y0: number, y1: number, ...stops: string[]) => {
  const g = c.createLinearGradient(0, y0, 0, y1)
  stops.forEach((k, i) => g.addColorStop(i / (stops.length - 1), k))
  return g
}
const oval = (c: Ctx, x: number, y: number, rx: number, ry: number, fill: string | CanvasGradient) => {
  c.beginPath(); c.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2); c.fillStyle = fill; c.fill()
}
const box = (c: Ctx, x: number, y: number, w: number, h: number, r: number, fill: string | CanvasGradient) => {
  c.beginPath(); c.roundRect(x, y, w, h, r); c.fillStyle = fill; c.fill()
}
export function paintCommon(s: Phaser.Scene) {
  paint(s, 'dot', 32, 32, (c) => oval(c, 16, 16, 16, 16, radial(c, 16, 16, 16, '#fff', '#ffffff88', '#ffffff00')))
  paint(s, 'sprinkle', 34, 12, (c) => box(c, 0, 0, 34, 12, 6, '#fff'))
  const button = (key: string, icon: (c: Ctx) => void) => paint(s, key, 84, 84, (c) => {
    c.shadowColor = 'rgba(0,0,0,.5)'; c.shadowBlur = 8; c.shadowOffsetY = 6
    oval(c, 42, 40, 34, 34, '#8f1d28')
    c.shadowColor = 'transparent'
    oval(c, 42, 38, 31, 31, linear(c, 8, 70, '#ff7a72', '#d92f3d'))
    oval(c, 36, 22, 15, 6, 'rgba(255,255,255,.35)')
    c.fillStyle = c.strokeStyle = '#fff6e6'; c.lineWidth = 4; c.lineCap = c.lineJoin = 'round'
    icon(c)
  })
  button('home', (c) => { c.beginPath(); c.moveTo(24, 39); c.lineTo(42, 23); c.lineTo(60, 39); c.lineTo(54, 39); c.lineTo(54, 54); c.lineTo(30, 54); c.lineTo(30, 39); c.closePath(); c.fill(); c.fillStyle = '#d92f3d'; c.fillRect(38, 43, 8, 11) })
  const speaker = (c: Ctx) => { c.beginPath(); c.moveTo(23, 33); c.lineTo(31, 33); c.lineTo(41, 24); c.lineTo(41, 53); c.lineTo(31, 44); c.lineTo(23, 44); c.closePath(); c.fill() }
  button('soundOn', (c) => { speaker(c); for (const r of [9, 17]) { c.beginPath(); c.arc(43, 38.5, r, -0.8, 0.8); c.stroke() } })
  button('soundOff', (c) => { speaker(c); c.beginPath(); c.moveTo(48, 32); c.lineTo(60, 45); c.moveTo(60, 32); c.lineTo(48, 45); c.stroke() })
  button('plus', (c) => { c.fillRect(27, 34, 30, 8); c.fillRect(38, 23, 8, 30) })
  button('minus', (c) => c.fillRect(27, 34, 30, 8))
}
