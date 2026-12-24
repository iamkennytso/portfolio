# Toast Party

Party games for one unfolded phone in the middle of the table. Phaser, TypeScript, Vite; installs as a PWA.

    npm run dev      play on this computer, or on a phone on the same wifi at the Network address it prints
    npm test         the rules of each game
    npm run build    the site, in ../public/toastparty
    npm run deploy   its own site, https://toastparty-a2640.web.app, built in dist/

It lives at /toastparty on the portfolio, whose own build runs this one first. It used to be at /partytable, which sends
people on; `public/partytable/sw.js` does the same for phones that saved the game there. To see it there locally, run
`npm run build -w partytable` from the top folder before `npm run dev`.

It is also at https://toastparty-a2640.web.app, its own site on Firebase Hosting, which `.github/workflows/toastparty.yml`
deploys whenever something here is merged to main. That needs the repository secret `FIREBASE_SERVICE_ACCOUNT_TOASTPARTY_A2640`,
which `firebase init hosting:github` makes. `npm run deploy` does the same by hand.

## Design rules

- No setup beyond who is playing. A game either does not care (whoever sets it off loses), assumes two, asks how many
  with `askPlayers` when it goes round the table comparing everybody, or has everybody tap their own place on an empty
  screen with `gather` (`src/gather.ts`) when they all play at once.
- Gentle taps only. No mashing, slapping or fast swiping: it is a folding screen.
- For all ages: no alcohol, in words or pictures.
- Players are always the colours in `PLAYERS`, in that order.
- The (i) in the corner of every game shows one page on how to play, from `src/games.ts`, with the sound switch on it. The
  game stands still meanwhile; one that keeps time with `performance.now()` has to say so in `wasAway`.
- Everything is seen from above, and text faces the person it is for, or is written both ways up.
- Each game has its own look, and losing always gets a cutscene. They all take the same time, `LOSS` in `src/stage.ts`.
- Screens draw in a 1000 by 1000 space (`src/stage.ts`), so folding mid-game keeps the game going.
- Rules live in `src/logic`, with no Phaser in them, and are tested there.

## Languages

English, Spanish, Simplified Chinese, Thai, Vietnamese, Indonesian and Japanese, picked by flag from the (i) page and
remembered on the device. Every line goes through `t('The English')`. The English is the key: list it in
`src/lang/words.ts` with a note for the translator, and each file in `src/lang` has to answer it, which the tests check.
Names and instructions are in `src/games.ts` and under `games` in each language. Four languages have their own lettering,
cut down to the letters in use, so after changing any words run `art3d/fonts.py` (it says what it needs at the top).

## Analytics

Firebase Analytics, in the built game only, wherever it is served, this computer included. The web app's config is in
`src/analytics.ts`. `npm run dev` sends nothing, and prints the events in the console instead, at the verbose level.
`src/stats.ts` decides what to send, and every game calls `stats.played(howMany)` when it begins.

- `game_start`: `game`, `round` (1, then 2 and up for each Again), `players` where the game knows.
- `game_end`: the same, and `seconds` it took.
- `game_replay`: sent beside `game_start` from round 2, with `seconds_between` the end and Again.
- `game_quit`: `stage` is `setup` (never got going) or `playing`, `seconds` in, and `how`: `home`, or `closed` when the app
  was shut mid-game, which is only known, and sent, the next time it opens. Starts with neither an end nor a quit never came back.
- Session length is measured by Analytics itself.

Croc Dentist, Last Sushi, Pizza Roulette, Pocky Roulette, Sinking Boba and Headcount never learn how many are playing.
To see the details in reports, register `game`, `stage` and `how` as custom dimensions, and `players`, `round`, `seconds` and
`seconds_between` as custom metrics, in Analytics under Admin, Custom definitions. Plays while offline are not counted.

## Pictures

The croc and the menu are 3D models rendered by `art3d/`, which needs Blender's Python package (`pip install bpy
scikit-image pillow`, Python 3.11). `shapes.py` sculpts, `scene.py` lights and poses, `make.py`, `menu.py` and `sushi.py`
render, and `pack.py` writes `public/art`. The memory cats and their blanket are `cats.py`, put on cards by
`memcards.py`, which goes before `menu.py cards`. The pizza is cut out of a picture, `art3d/pizza.webp`, by `pizza.py`;
its table is `table.py` and its sardine `sardine.py`. Pocky Roulette's ghost pepper is `ghost.py`, packed by `pizza.py`.
The name on the menu and the app's icon are `toast.py`.
Every other game has one script with its own name, which renders and packs everything it needs, its menu picture too.

## Games

- Any number, whoever sets it off loses: Croc Dentist, Last Sushi, Piranha Roulette (a finger each), Pizza Roulette,
  Pocky Roulette, Sinking Boba.
- Two players, all on `Duel` (`src/duel.ts`) but Memory Match: Memory Match, Candy Tac Toe (three pieces each: the next to
  vanish is faded), Waffle Four (four in a row), Honey Squeeze (surround a group to win; the edge is a wall, and a group
  with one space left trembles).
- Round the table, furthest off loses: Perfect Pour, Cheese Cutter, Hungry Puppy. Last one in loses: Pick a Door.
- All at once, a place each: Noodle Jump, Gopher Garden, Photobomb.
- All at once, on your fingers: Headcount. It cannot see them, so it shows the answer and names nobody.

Next: Barrel Ghost, Cut the Wire, Dragon's Hoard, Cursed Tarot, Liar's Lantern, Steady Hands (two). Dropped: Tug of War, Hot Potato, Quick Draw.

Memory Match: a match keeps your turn. Each cat is on its card both ways up, like a king or queen, so nothing has to turn. The two players sit side by side: both scores are along the near edge and all words read one way up. The thief cats steal the other side's
newest pair, and whoever has fewer pairs loses.
