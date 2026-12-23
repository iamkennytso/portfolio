/** The two sides in a two-player game: the one on the left, then the one on the right. */
export const SIDES = [{ name: 'Red', hex: 0xff4d5e }, { name: 'Blue', hex: 0x3fa7ff }]
export const css = (hex: number) => '#' + hex.toString(16).padStart(6, '0')

const KEY = 'party-table-muted'
export const table = { muted: false }
try { table.muted = localStorage.getItem(KEY) === '1' } catch { /* private mode: start with sound on */ }
export function save() {
  try { localStorage.setItem(KEY, table.muted ? '1' : '0') } catch { /* nothing to keep it in */ }
}
