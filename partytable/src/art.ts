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
  button('info', (c) => { c.beginPath(); c.arc(42, 26, 5, 0, Math.PI * 2); c.fill(); c.beginPath(); c.roundRect(37.5, 34, 9, 21, 4); c.fill() })
  button('soundOn', (c) => { speaker(c); for (const r of [9, 17]) { c.beginPath(); c.arc(43, 38.5, r, -0.8, 0.8); c.stroke() } })
  button('soundOff', (c) => { speaker(c); c.beginPath(); c.moveTo(48, 32); c.lineTo(60, 45); c.moveTo(60, 32); c.lineTo(48, 45); c.stroke() })
  const flag = (key: string, draw: (c: Ctx) => void) => paint(s, `flag-${key}`, 120, 84, (c) => {
    box(c, 0, 4, 120, 80, 16, 'rgba(0,0,0,.35)')
    box(c, 0, 0, 120, 80, 16, '#fff')
    c.save(); c.beginPath(); c.roundRect(5, 5, 110, 70, 12); c.clip()
    draw(c)
    c.restore()
    c.beginPath(); c.roundRect(5, 5, 110, 70, 12); c.strokeStyle = 'rgba(0,0,0,.18)'; c.lineWidth = 2; c.stroke()
  })
  /** Stripes from the top, each as deep as its share. */
  const stripes = (c: Ctx, ...bands: [string, number][]) => {
    const all = bands.reduce((sum, [, n]) => sum + n, 0)
    let y = 5
    for (const [color, n] of bands) { c.fillStyle = color; c.fillRect(5, y, 110, (70 * n) / all + 0.5); y += (70 * n) / all }
  }
  const star = (c: Ctx, x: number, y: number, r: number, color: string, turn = 0) => {
    c.beginPath()
    for (let i = 0; i < 10; i++) { const a = turn - Math.PI / 2 + (i * Math.PI) / 5, d = i % 2 ? r * 0.382 : r; c.lineTo(x + Math.cos(a) * d, y + Math.sin(a) * d) }
    c.closePath(); c.fillStyle = color; c.fill()
  }
  flag('en', (c) => {
    stripes(c, ...Array.from({ length: 13 }, (_, i): [string, number] => [i % 2 ? '#fff' : '#c8283c', 1]))
    c.fillStyle = '#34406f'; c.fillRect(5, 5, 48, 38)
    for (let j = 0; j < 4; j++) for (let i = 0; i < 4 - (j % 2); i++) star(c, 12 + i * 11.5 + (j % 2) * 5.7, 10.5 + j * 9, 3.6, '#fff')
  })
  flag('es', (c) => stripes(c, ['#c60b1e', 1], ['#ffc400', 2], ['#c60b1e', 1]))
  flag('zh', (c) => {
    stripes(c, ['#de2910', 1])
    star(c, 25, 24, 12, '#ffde00')
    for (const [x, y] of [[44, 12], [51, 20], [51, 31], [44, 39]]) star(c, x, y, 4, '#ffde00', Math.atan2(24 - y, 25 - x) + Math.PI / 2)
  })
  flag('th', (c) => stripes(c, ['#d32a3f', 1], ['#fff', 1], ['#2d2a4a', 2], ['#fff', 1], ['#d32a3f', 1]))
  flag('vi', (c) => { stripes(c, ['#da251d', 1]); star(c, 60, 41, 22, '#ffde00') })
  flag('id', (c) => stripes(c, ['#e01e2f', 1], ['#fff', 1]))
  flag('ja', (c) => { stripes(c, ['#fff', 1]); oval(c, 60, 40, 21, 21, '#bc002d') })
  button('plus', (c) => { c.fillRect(27, 34, 30, 8); c.fillRect(38, 23, 8, 30) })
  button('minus', (c) => c.fillRect(27, 34, 30, 8))
}
