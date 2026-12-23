import { table } from './table'

// Every sound is made here, so there are no audio files to load or license.
let ac: AudioContext | null = null
const ctx = () => {
  ac ??= new AudioContext()
  if (ac.state === 'suspended') void ac.resume()
  return ac
}

function tone(freq: number, dur: number, o: { type?: OscillatorType; to?: number; vol?: number; at?: number } = {}) {
  if (table.muted) return
  const a = ctx(), t = a.currentTime + (o.at ?? 0)
  const osc = a.createOscillator(), g = a.createGain()
  osc.type = o.type ?? 'sine'
  osc.frequency.setValueAtTime(freq, t)
  if (o.to) osc.frequency.exponentialRampToValueAtTime(o.to, t + dur)
  g.gain.setValueAtTime(o.vol ?? 0.2, t)
  g.gain.exponentialRampToValueAtTime(0.001, t + dur)
  osc.connect(g).connect(a.destination)
  osc.start(t)
  osc.stop(t + dur)
}

function noise(dur: number, cutoff: number, vol = 0.3, at = 0) {
  if (table.muted) return
  const a = ctx(), t = a.currentTime + at
  const buf = a.createBuffer(1, Math.ceil(a.sampleRate * dur), a.sampleRate)
  const d = buf.getChannelData(0)
  for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / d.length) ** 2
  const src = a.createBufferSource(), f = a.createBiquadFilter(), g = a.createGain()
  src.buffer = buf
  f.type = 'lowpass'
  f.frequency.value = cutoff
  g.gain.value = vol
  src.connect(f).connect(g).connect(a.destination)
  src.start(t)
}

export const buzz = (p: number | number[]) => { navigator.vibrate?.(p) }

export const sfx = {
  tap: () => tone(520, 0.08, { to: 760, vol: 0.12 }),
  tooth: (n: number) => { noise(0.05, 2500, 0.4); tone(180 + n * 14, 0.12, { type: 'triangle', to: 90, vol: 0.3 }) },
  dread: () => { tone(70, 0.6, { type: 'sawtooth', to: 40, vol: 0.18 }); tone(74, 0.6, { type: 'sawtooth', to: 39, vol: 0.18 }) },
  chomp: () => { noise(0.35, 1200, 0.9); tone(130, 0.4, { to: 30, vol: 0.7 }); noise(0.05, 7000, 0.5) },
  heart: () => { tone(62, 0.16, { to: 40, vol: 0.7 }); tone(56, 0.16, { to: 36, vol: 0.45, at: 0.15 }) },
  splash: () => { noise(0.7, 2600, 0.4, 0.05); noise(0.5, 700, 0.5, 0.03) },
  gulp: () => { tone(210, 0.12, { to: 90, vol: 0.4 }); tone(120, 0.14, { to: 260, vol: 0.3, at: 0.11 }) },
  glint: () => [1568, 2093, 2637].forEach((f, i) => tone(f, 0.35, { vol: 0.07, at: i * 0.05 })),
  creak: () => tone(90, 0.5, { type: 'sawtooth', to: 220, vol: 0.05 }),
  flip: () => noise(0.07, 3800, 0.3),
  deal: () => noise(0.06, 1800, 0.35),
  match: () => [523, 659, 784].forEach((f, i) => tone(f, 0.3, { type: 'triangle', vol: 0.16, at: i * 0.07 })),
  miss: () => tone(240, 0.22, { type: 'triangle', to: 170, vol: 0.12 }),
  steal: () => [440, 554, 466, 370].forEach((f, i) => tone(f, 0.16, { type: 'square', vol: 0.06, at: i * 0.09 })),
  munch: () => { noise(0.07, 1500, 0.5); noise(0.06, 2600, 0.35, 0.05); tone(150, 0.07, { to: 95, vol: 0.2 }) },
  sting: () => [220, 233, 311].forEach((f) => tone(f * 2, 0.5, { type: 'sawtooth', to: f * 1.9, vol: 0.09 })),
  splat: () => { noise(0.3, 900, 1); noise(0.12, 3200, 0.5, 0.04); tone(210, 0.3, { to: 45, vol: 0.5 }) },
  pop: (n: number) => tone(300 + n * 55, 0.12, { to: 620 + n * 90, vol: 0.2 }),
  tick: (ms: number) => tone(ms > 200 ? 760 : 940, 0.05, { type: 'triangle', vol: 0.2 }),
  boom: () => { noise(0.4, 2200, 0.7); tone(160, 0.45, { to: 40, vol: 0.5 }); [784, 988, 1175].forEach((f, i) => tone(f, 0.35, { type: 'triangle', vol: 0.12, at: 0.05 + i * 0.06 })) },
  ghost: () => { tone(330, 0.3, { to: 720, vol: 0.16 }); tone(720, 0.4, { to: 300, vol: 0.14, at: 0.25 }); tone(336, 0.3, { type: 'triangle', to: 730, vol: 0.06 }) },
  inhale: () => { tone(140, 0.3, { type: 'triangle', to: 620, vol: 0.14 }); noise(0.28, 900, 0.15) },
  fire: () => { noise(1.1, 1100, 1); noise(0.8, 3600, 0.35, 0.05); tone(95, 0.8, { type: 'sawtooth', to: 38, vol: 0.2 }) },
  drink: () => [392, 330, 262, 196].forEach((f, i) => tone(f, 0.3, { type: 'triangle', vol: 0.2, at: i * 0.13 })),
}
