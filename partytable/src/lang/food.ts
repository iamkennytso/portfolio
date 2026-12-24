import spots from '../pizza-spots.json'
import { SUSHI_NAMES } from '../sushi-names'

/** What the pizza slices and the sushi are called, by what the end card is given: pizza-margherita, sushi-akami. */
export const FOODS = [
  'pizza-margherita', 'pizza-buffalo', 'pizza-nduja', 'pizza-veggie', 'pizza-pepperoni', 'pizza-prosciutto', 'pizza-rosa', 'pizza-meat',
  'sushi-akami', 'sushi-chutoro', 'sushi-otoro', 'sushi-salmon', 'sushi-katsuo', 'sushi-hamachi', 'sushi-tai', 'sushi-kinmedai', 'sushi-aji', 'sushi-kohada',
  'sushi-hotate', 'sushi-tako', 'sushi-ebi', 'sushi-crab', 'sushi-unagi', 'sushi-tamago', 'sushi-uni', 'sushi-ikura', 'sushi-ika', 'sushi-hokkigai',
] as const
export type Food = (typeof FOODS)[number]
export const SLICES_AND_SUSHI = Object.fromEntries([
  ...Object.entries(spots.slices).map(([k, s]) => [`pizza-${k}`, s.name]), ...Object.entries(SUSHI_NAMES).map(([k, n]) => [`sushi-${k}`, n]),
]) as Record<Food, string>
