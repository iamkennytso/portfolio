/** Every game, in the order of the menu, two-player games last, with its one page of instructions: a few short steps, then how it ends. */
export interface Game { scene: string; art: string; name: string; size: number; how: string[]; end: string; duel?: true }

export const GAMES: Game[] = [
  // Luck: nobody can see it coming.
  {
    scene: 'pizza', art: 'menu-pizza', name: 'Pizza Roulette', size: 0.48,
    how: ['Take turns. Tap a slice to eat it.', 'One slice is hiding a smelly sardine. Nobody knows which.', 'Safe? Pass it on.'],
    end: 'Whoever finds the sardine loses.',
  },
  {
    scene: 'croc', art: 'menu-croc', name: 'Croc Dentist', size: 0.62,
    how: ['Take turns. Tap a tooth to push it down.', 'One tooth is sore. Nobody knows which.', 'Safe? Pass it on.'],
    end: 'Whoever makes him bite loses.',
  },
  {
    scene: 'sushi', art: 'menu-sushi', name: 'Last Sushi', size: 0.52,
    how: ['Take turns. Tap a piece of sushi to eat it.', 'One piece is packed with wasabi. Nobody knows which.', 'Safe? Pass it on.'],
    end: 'Whoever gets the wasabi loses.',
  },
  {
    scene: 'piranha', art: 'menu-piranha', name: 'Piranha Roulette', size: 0.55,
    how: ['Everyone puts one finger down and keeps it there. 2 to 10 can play.', 'Hold still, and the piranha comes out.', 'It swims from duck to duck, slower and slower.'],
    end: 'Whoever’s duck gets eaten loses.',
  },
  {
    scene: 'pocky', art: 'menu-pocky', name: 'Pocky Roulette', size: 0.55,
    how: ['Take turns. Tap a stick to eat it.', 'One of the 28 hides a ghost pepper. Nobody knows which.', 'Safe? Pass it on.'],
    end: 'Whoever gets the pepper loses.',
  },
  {
    scene: 'boba', art: 'menu-boba', name: 'Sinking Boba', size: 0.55,
    how: ['Take turns. Hold to pour tea into the little cup. Let go to stop.', 'Even a quick tap pours a little.', 'The cup sinks lower with every pour. When it goes under is a secret.'],
    end: 'Whoever sinks the cup loses.',
  },
  {
    scene: 'doors', art: 'menu-doors', name: 'Pick a Door', size: 0.62,
    how: ['Take turns to open a door. One hides a feast.', 'Find the feast and you are safe.', 'Everyone else goes again, with one door fewer.'],
    end: 'The last one left loses.',
  },
  // Skill, for the whole table.
  {
    scene: 'pour', art: 'menu-pour', name: 'Perfect Pour', size: 0.55,
    how: ['Take turns. You get one pour each.', 'Hold to pour. Let go to stop.', 'The foam keeps rising after you let go, so stop early.', 'Get the top as near to the line as you can.'],
    end: 'Furthest from the line loses. A spill is the worst of all.',
  },
  {
    scene: 'cheese', art: 'menu-cheese', name: 'Cheese Cutter', size: 0.55,
    how: ['Take turns. Everyone gets the same cheese.', 'Drag a line right across it to cut it in two.', 'Try to make both pieces the same size.', 'Nobody sees the results until everyone has cut.'],
    end: 'Furthest from half and half loses.',
  },
  {
    scene: 'puppy', art: 'menu-puppy', name: 'Hungry Puppy', size: 0.55,
    how: ['Take turns. Tap to let the puppy go.', 'It charges at your snack. Tap again to cover it.', 'Wait as long as you dare. It may stop for a sniff, or sprint.'],
    end: 'An eaten snack loses. If none are eaten, whoever stopped it furthest away loses.',
  },
  {
    scene: 'headcount', art: 'menu-headcount', name: 'Headcount', size: 0.55,
    how: ['Everyone plays at once. See what to count, then tap Ready.', 'Count them in your head. Some sneak in and out.', 'When the lid shuts, hold up your fingers before 3, 2, 1 runs out.', 'The lid lifts and they are counted. Never more than 10.'],
    end: 'Furthest off loses.',
  },
  {
    scene: 'photobomb', art: 'menu-photobomb', name: 'Photobomb', size: 0.55,
    how: ['Everyone taps the table to put down a camera, then tap Start.', 'The cat walks through the picnic by itself.', 'Tap your camera when it is in the very middle of the frame.', 'You only get one shot.'],
    end: 'Furthest from the middle loses.',
  },
  {
    scene: 'rope', art: 'menu-rope', name: 'Noodle Jump', size: 0.55,
    how: ['Everyone taps the floor to add a cat, then tap Start.', 'A long noodle swings round the room.', 'Tap your cat to jump just before the noodle reaches it.', 'It gets faster and faster.'],
    end: 'The first cat to trip loses.',
  },
  {
    scene: 'gopher', art: 'menu-gopher', name: 'Gopher Garden', size: 0.55,
    how: ['Everyone taps the grass to add a barrel, then tap Start.', 'Hold your barrel to hide. Let go to stand up.', 'Standing up in the dark fills your ring.', 'If the light catches you standing, you are back to zero.'],
    end: 'First to stand for 15 seconds wins. Everybody else loses.',
  },
  // One against one.
  {
    scene: 'memory', art: 'menu-cards', name: 'Memory Match', size: 0.58, duel: true,
    how: ['Two players, Red and Blue. Turn over two cards.', 'A pair is yours to keep, and you go again.', 'No pair? They turn back, and it is the other side’s turn.', 'Match the thief cats to steal the other side’s newest pair.'],
    end: 'Whoever has fewer pairs loses.',
  },
  {
    scene: 'tictac', art: 'menu-tictac', name: 'Candy Tac Toe', size: 0.45, duel: true,
    how: ['Two players, Red and Blue. Take turns to place a candy.', 'You only ever have three. Place a fourth, and your oldest one vanishes.', 'The faded candy is the next to go.'],
    end: 'Get three in a row and the other side loses.',
  },
  {
    scene: 'waffle', art: 'menu-waffle', name: 'Waffle Four', size: 0.5, duel: true,
    how: ['Two players, Red and Blue. Take turns.', 'Tap a column. Your berry rolls down to the lowest free pocket.', 'Line up four: across, up and down, or slanting.', 'Block the other side when they have three.'],
    end: 'Get four in a row and the other side loses.',
  },
  {
    scene: 'hive', art: 'menu-hive', name: 'Honey Squeeze', size: 0.5, duel: true,
    how: ['Two players, Red and Blue. Take turns to place a jelly.', 'Touching jellies of one color are a team. They need an empty space beside them.', 'The edge is a wall. A team that shakes has one space left.', 'Do not fill your own last space.'],
    end: 'A team with no space left gets eaten, and that side loses.',
  },
]
