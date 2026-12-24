/**
 * Every line the games write, except the names and instructions in games.ts. The English is the key, and beside it is a
 * note for whoever translates it. Anything in {braces} is filled in by the game. `\n` is a new line.
 */
export const WORDS = {
  // Players. Each is called after a colour, as a name.
  'Red': 'a player', 'Blue': 'a player', 'Yellow': 'a player', 'Green': 'a player',
  'Purple': 'a player', 'Orange': 'a player: the colour, not the fruit', 'Pink': 'a player', 'Teal': 'a player',
  ', ': 'between names in a list, with its space if the language has one', ' & ': 'before the last name in a list',
  // Everywhere
  'Got it!': 'button that closes the instructions', 'Language': 'heading over the list of languages',
  'How many players?': 'asked before a game', 'Again': 'button: play again. Very short', 'Back': 'button: back to the menu. Very short',
  'START': 'button. Very short', 'Everyone,\ntap to join': 'each person taps the table where they sit', 'Who else?': 'one has joined, waiting for more',
  'YOU LOSE!': 'the end of a game, very big', '{name} loses!': 'one player lost, very big', '{names} lose!': 'two or three players lost',
  ' lose!': 'comes straight after a list of coloured names, so it must work after them', 'loses!': 'the same after one name. No space first',
  'lose!': 'the same after several names. No space first', 'Everybody': 'comes just before "loses!", on its own line or beside it',
  'Everyone loses!': 'the end card', '{n} players lose!': 'n is 4 or more',
  'DRAW!': 'nobody lost, very big', '{name}\'s turn': 'whose go it is', '{name} is safe!': 'found the good door and is out of danger',
  'PERFECT!': 'an exact result', 'BURP!': 'a monster or mouse burps, very big: a sound word',
  // Pizza Roulette
  'SARDINE!': 'the bad slice, very big',
  // Croc Dentist
  'CHOMP!': 'the crocodile bites: a sound word, very big', 'He got you': 'the crocodile bit you',
  // Last Sushi
  'WASABI!': 'the bad piece, very big',
  // Piranha Roulette
  'Everyone, put\na finger down': 'on the screen, and keep it there', 'Hold still...': 'the piranha is about to come',
  '*burp!*': 'the piranha burps: a small sound word between stars',
  'The yellow duck got eaten': 'a toy duck float', 'The pink duck got eaten': '', 'The mint duck got eaten': 'mint green', 'The blue duck got eaten': '',
  'The purple duck got eaten': '', 'The orange duck got eaten': '', 'The stripy duck got eaten': 'it has stripes', 'The spotty duck got eaten': 'it has spots',
  'The lime duck got eaten': 'lime green', 'The ninja duck got eaten': 'dressed as a ninja',
  // Pocky Roulette
  'GHOST PEPPER!': 'the very hot chilli hidden in one stick, very big',
  'Chocolate': 'a flavour', 'Strawberry': 'a flavour', 'Matcha': 'a flavour', 'Cookies & Cream': 'a flavour', 'Banana': 'a flavour', 'Almond': 'a flavour',
  // Memory Match
  'PAIR STOLEN!': 'thief cats took a pair of cards', 'NOTHING TO STEAL': 'the thief cats found no pair to take',
  'A dead heat': 'the scores are level', 'By {n} pair': 'lost by one pair', 'By {n} pairs': 'lost by several pairs',
  // Perfect Pour
  'Hold to pour': 'press and keep pressing', '{name}, tap!': 'the next player should tap to begin', 'SPILT': 'in a tiny box, as short as can be',
  'SPILT IT!': 'the drink overflowed', '{n}% over': 'above the line', '{n}% under': 'below the line',
  // Cheese Cutter
  '{name}, halve it!': 'cut the cheese into two equal halves', 'Who is closest?': 'to half and half', 'And...': 'suspense before the last result',
  'All tied!': 'everybody did equally well', 'Furthest off!': 'marks the worst cut', 'OH NO!': 'stamped on the worst cut. Short', 'Mouse time!': 'button: the mouse now eats the worst cheese',
  // Candy Tac Toe
  '{name} got three in a row': 'the winner', 'Forty pieces. Sweet and even': 'nobody won after forty candies',
  // Waffle Four
  '{name} got four in a row': 'the winner', 'Not a pocket left': 'nobody won and every pocket of the waffle is full',
  // Honey Squeeze
  'No way out of the honey': 'why you lost: your jellies were surrounded', 'Shut themselves in': 'why they lost: they filled their own last space',
  // Hungry Puppy
  'sniff... sniff...': 'the puppy stops and sniffs: a sound word', 'TAP TO COVER!': 'tap now to cover the snack', 'Ready...': 'the puppy is about to run',
  '{name}: PRESS TO LET GO': 'press the screen to let the puppy run', 'ATE': 'the snack got eaten, in a tiny box, as short as can be',
  'EATEN!': 'the puppy ate the snack, very big', 'SO CLOSE!': 'stopped the puppy just in time, very big',
  '{n} lick away': 'a joke measure of distance: one lick from the snack', '{n} licks away': 'the same, several licks', 'The puppy ate your snack': 'why you lost',
  // Headcount
  'Count the dumplings!': '', 'Count the buns!': 'round steamed buns', 'Count the rice balls!': 'onigiri', 'Count the siu mai!': 'the dim sum', 'Count the mochi!': '',
  '{n} dumplings!': 'the answer, very big. n is 2 to 10', '{n} buns!': '', '{n} rice balls!': '', '{n} siu mai!': '', '{n} mochi!': '',
  'How many when the lid shuts?': 'the lid of a steamer', 'Ready!': 'button: we are ready', 'Fingers up!': 'everyone shows their answer with their fingers', 'Furthest off loses!': 'the worst guess loses',
  // Photobomb
  'One shot each!\nSnap the cat\nin the middle': 'take one photo when the cat is in the middle', 'PURRFECT!': 'perfect, with a cat pun if there is a good one',
  'MISSED!': 'the cat was not in the photo', '{n}% off': 'that far from the middle. NOT a discount', 'A purrfect tie': 'all equal, with a cat pun if there is a good one',
  'No cat in the photo': 'why you lost', 'Furthest out: {result}': 'result is like "35% off" above', 'RUINED!': 'the cat has ruined the family photo, very big',
  // Sinking Boba
  'Next!': 'the next player\'s go', 'GLUG!': 'the cup sinks: a sound word, very big', 'The little cup went down!': 'it sank',
  // Noodle Jump
  'Tap your cat\nto jump!': 'over a noodle, like a skipping rope', 'GO!': 'after 3, 2, 1. Very short', 'Oof!': 'a cat trips: a sound word', 'ha ha!': 'the other cats laugh', 'Tripped on the noodle': 'why you lost',
  // Gopher Garden
  'Everyone\nhold!': 'everyone press and hold their own barrel', 'Let go to munch': 'let go of the barrel to stand up and eat', 'CAUGHT!': 'the light found you',
  'TWEEEET!': 'the gopher\'s whistle: a sound word', '{name} wins!': 'very big', 'Everybody else loses!': '',
  // Pick a Door
  '{name} starts!': 'has the first go', 'Hugged by the leftovers': 'a monster made of old leftover food hugged you',
  'Pee-yew!': 'a smelly sock is behind the door', 'Five more minutes...': 'said by a sleepy raccoon', 'Only me. Sorry!': 'said by a piece of broccoli',
  'Your turn to wash!': 'a pile of dirty dishes', 'Toast is toast.': 'a pun: a burnt piece of toast is done for', 'Too late, all gone!': 'only a fish bone is left',
} as const
export type Word = keyof typeof WORDS
