import spots from '../pizza-spots.json'
import { POCKY_NAMES } from '../pocky-names'
import { SUSHI_NAMES } from '../sushi-names'

/** What the pizza slices, the sushi and the pocky are called, by what the end card is given: pizza-margherita, sushi-akami, pocky-mint. */
export const FOODS = [
  'pizza-margherita', 'pizza-buffalo', 'pizza-nduja', 'pizza-veggie', 'pizza-pepperoni', 'pizza-prosciutto', 'pizza-rosa', 'pizza-meat',
  'sushi-akami', 'sushi-chutoro', 'sushi-otoro', 'sushi-salmon', 'sushi-katsuo', 'sushi-hamachi', 'sushi-tai', 'sushi-kinmedai', 'sushi-aji', 'sushi-kohada',
  'sushi-hotate', 'sushi-tako', 'sushi-ebi', 'sushi-crab', 'sushi-unagi', 'sushi-tamago', 'sushi-uni', 'sushi-ikura', 'sushi-ika', 'sushi-hokkigai',
  'pocky-darkchoc', 'pocky-matcha', 'pocky-banana', 'pocky-mango', 'pocky-milkchoc', 'pocky-mint', 'pocky-caramel',
  'pocky-orange', 'pocky-grape', 'pocky-lemon', 'pocky-berry', 'pocky-birthday', 'pocky-almond', 'pocky-dragonfruit',
  'pocky-strawberry', 'pocky-cookies', 'pocky-blueberry', 'pocky-taro', 'pocky-coconut', 'pocky-peach', 'pocky-sakura',
  'pocky-sesame', 'pocky-pistachio', 'pocky-coffee', 'pocky-melon', 'pocky-raspberry', 'pocky-cheesecake', 'pocky-cinnamon',
] as const
export type Food = (typeof FOODS)[number]
export const FOOD_NAMES = Object.fromEntries([
  ...Object.entries(spots.slices).map(([k, s]) => [`pizza-${k}`, s.name]), ...Object.entries(SUSHI_NAMES).map(([k, n]) => [`sushi-${k}`, n]),
  ...Object.entries(POCKY_NAMES).map(([k, n]) => [`pocky-${k}`, n]),
]) as Record<Food, string>
