# Party Table

Drinking games for one unfolded phone in the middle of the table. Phaser, TypeScript, Vite; installs as a PWA.

    npm run dev      play on this computer, or on a phone on the same wifi at the Network address it prints
    npm test         the rules of each game
    npm run build    the site, in ../public/partytable

It lives at /partytable on the portfolio, whose own build runs this one first. To see it there locally, run
`npm run build -w partytable` from the top folder before `npm run dev`.

## Design rules

- No setup. Tap a game and it starts: never ask how many are playing or who they are. A game either does not care
  (whoever sets it off drinks) or assumes two.
- Gentle taps only. No mashing, slapping, racing to tap or fast swiping: it is a folding screen.
- Everything is seen from above, and text faces the person it is for, or is written both ways up.
- Each game has its own look, and losing always gets a cutscene. They all take the same time, `LOSS` in `src/stage.ts`.
- Screens draw in a 1000 by 1000 space (`src/stage.ts`), so folding mid-game keeps the game going.
- Rules live in `src/logic`, with no Phaser in them, and are tested there.

## Pictures

The croc and the menu are 3D models rendered by `art3d/`, which needs Blender's Python package (`pip install bpy
scikit-image pillow`, Python 3.11). `shapes.py` sculpts, `scene.py` lights and poses, `make.py`, `menu.py`, `sushi.py` and `donut.py` render,
`pack.py` writes `public/art`. The memory cats and their blanket are `cats.py`, put on
cards by `memcards.py`, which goes before `menu.py cards`. The pizza is cut out of a
picture, `art3d/pizza.webp`, by `pizza.py`, and its
ghost pepper is rendered by `ghost.py` and its table by `table.py`.

## Games

Built: Croc Dentist, Last Sushi, Donut Roulette, Pizza Roulette (any number), Memory Match (two).

Next: Barrel Ghost, Cut the Wire, Dragon's Hoard, Cursed Tarot, Liar's Lantern, Steady Hands (two). Dropped: Tug of War, Hot Potato, Quick Draw.

Memory Match: a match keeps your turn. Each cat is on its card both ways up, like a king or queen, so nothing has to turn. The two players sit side by side: both scores are along the near edge and all words read one way up. The martini cats make both sip, the thief cats steal the other side's
newest pair, and the loser drinks the difference.
