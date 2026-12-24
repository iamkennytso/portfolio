import type { Tongue } from './index'

const es: Tongue = {
  words: {
    // Players
    'Red': 'Rojo', 'Blue': 'Azul', 'Yellow': 'Amarillo', 'Green': 'Verde',
    'Purple': 'Morado', 'Orange': 'Naranja', 'Pink': 'Rosa', 'Teal': 'Turquesa',
    ', ': ', ', ' & ': ' y ',
    // Everywhere
    'Got it!': '¡Claro!', 'Language': 'Idioma',
    'How many players?': '¿Cuántos juegan?', 'Again': 'Otra vez', 'Back': 'Atrás',
    'START': 'JUGAR', 'Everyone,\ntap to join': 'Toca para\nentrar', 'Who else?': '¿Quién más?',
    'YOU LOSE!': '¡PIERDES!', '{name} loses!': '¡{name} pierde!', '{names} lose!': '¡{names} pierden!',
    ' lose!': ' pierden', 'loses!': 'pierde', 'lose!': 'pierden', 'Everybody': 'Todo el mundo',
    'Everyone loses!': '¡Todos pierden!', '{n} players lose!': '¡Pierden {n}!',
    'DRAW!': '¡EMPATE!', '{name}\'s turn': 'Le toca a {name}', '{name} is safe!': '¡{name} se salva!',
    'PERFECT!': '¡PERFECTO!', 'BURP!': '¡BUUURP!',
    // Pizza Roulette
    'SARDINE!': '¡SARDINA!',
    // Croc Dentist
    'CHOMP!': '¡ÑACA!', 'He got you': 'Te atrapó',
    // Last Sushi
    'WASABI!': '¡WASABI!',
    // Piranha Roulette
    'Everyone, put\na finger down': '¡Todos,\nun dedo!', 'Hold still...': 'Sin moverse...',
    '*burp!*': '*¡burp!*',
    'The yellow duck got eaten': 'Se comió al pato amarillo', 'The pink duck got eaten': 'Se comió al pato rosa', 'The mint duck got eaten': 'Se comió al pato menta', 'The blue duck got eaten': 'Se comió al pato azul',
    'The purple duck got eaten': 'Se comió al pato morado', 'The orange duck got eaten': 'Se comió al pato naranja', 'The stripy duck got eaten': 'Se comió al pato de rayas', 'The spotty duck got eaten': 'Se comió al pato de lunares',
    'The lime duck got eaten': 'Se comió al pato lima', 'The ninja duck got eaten': 'Se comió al pato ninja',
    // Pocky Roulette
    'GHOST PEPPER!': '¡CHILE FANTASMA!',
    // Memory Match
    'PAIR STOLEN!': '¡PAREJA ROBADA!', 'NOTHING TO STEAL': 'NADA QUE ROBAR',
    'A dead heat': 'Empate justo', 'By {n} pair': 'Por {n} pareja', 'By {n} pairs': 'Por {n} parejas',
    // Perfect Pour
    'Hold to pour': 'Mantén y sirve', '{name}, tap!': '¡{name}, toca!', 'SPILT': '¡UY!',
    'SPILT IT!': '¡SE DERRAMÓ!', '{n}% over': '{n}% de más', '{n}% under': '{n}% de menos',
    // Cheese Cutter
    '{name}, halve it!': '¡{name}, a la mitad!', 'Who is closest?': '¿Quién atinó?', 'And...': 'Y...',
    'All tied!': '¡Empate total!', 'Furthest off!': '¡El peor corte!', 'OH NO!': '¡AY, NO!', 'Mouse time!': '¡Al ratón!',
    // Candy Tac Toe
    '{name} got three in a row': '¡Tres en raya de {name}!', 'Forty pieces. Sweet and even': '40 dulces. Dulce empate',
    // Waffle Four
    '{name} got four in a row': '¡Cuatro en raya de {name}!', 'Not a pocket left': 'No queda ni un hueco',
    // Honey Squeeze
    'No way out of the honey': 'Sin salida de la miel', 'Shut themselves in': 'Se encerró solito',
    // Hungry Puppy
    'sniff... sniff...': 'snif... snif...', 'TAP TO COVER!': '¡TOCA Y TAPA!', 'Ready...': 'Atención...',
    '{name}: PRESS TO LET GO': '{name}: TOCA Y SUÉLTALO', 'ATE': 'ÑAM',
    'EATEN!': '¡ZAMPADO!', 'SO CLOSE!': '¡POR UN PELO!',
    '{n} lick away': 'A {n} lengüetazo', '{n} licks away': 'A {n} lengüetazos', 'The puppy ate your snack': 'El perrito se comió tu snack',
    // Headcount
    'Count the dumplings!': '¡Cuenta los dumplings!', 'Count the buns!': '¡Cuenta los bollitos!', 'Count the rice balls!': '¡Cuenta los onigiris!', 'Count the siu mai!': '¡Cuenta los siu mai!', 'Count the mochi!': '¡Cuenta los mochis!',
    '{n} dumplings!': '¡{n} dumplings!', '{n} buns!': '¡{n} bollitos!', '{n} rice balls!': '¡{n} onigiris!', '{n} siu mai!': '¡{n} siu mai!', '{n} mochi!': '¡{n} mochis!',
    'How many when the lid shuts?': '¿Cuántos hay al taparse?', 'Ready!': '¡Ya!', 'Fingers up!': '¡Dedos arriba!', 'Furthest off loses!': '¡Pierde quien más falle!',
    // Photobomb
    'One shot each!\nSnap the cat\nin the middle': '¡Una foto y ya!\nCaza al gato\nen el centro', 'PURRFECT!': '¡MIAUGNÍFICO!',
    'MISSED!': '¡SIN GATO!', '{n}% off': 'a {n}%', 'A purrfect tie': 'Empate miaugnífico',
    'No cat in the photo': 'No hay gato en la foto', 'Furthest out: {result}': 'Peor foto: {result}', 'RUINED!': '¡ARRUINADA!',
    // Sinking Boba
    'Next!': '¡Otro turno!', 'GLUG!': '¡GLUGLÚ!', 'The little cup went down!': '¡Se hundió la tacita!',
    // Noodle Jump
    'Tap your cat\nto jump!': '¡Toca tu gato\ny que salte!', 'GO!': '¡YA!', 'Oof!': '¡Uf!', 'ha ha!': '¡ja, ja!', 'Tripped on the noodle': 'Tropezó con el fideo',
    // Gopher Garden
    'Everyone\nhold!': '¡Dedo en\ntu barril!', 'Let go to munch': 'Suelta para comer', 'CAUGHT!': '¡TE VI!',
    'TWEEEET!': '¡PIIIIII!', '{name} wins!': '¡{name} gana!', 'Everybody else loses!': '¡Los demás pierden!',
    // Pick a Door
    '{name} starts!': '¡Empieza {name}!', 'Hugged by the leftovers': 'Te abrazaron las sobras',
    'Pee-yew!': '¡Puaj!', 'Five more minutes...': 'Cinco minutitos más...', 'Only me. Sorry!': 'Solo soy yo. ¡Perdón!',
    'Your turn to wash!': '¡Te toca lavar!', 'Toast is toast.': 'La tostada está frita.', 'Too late, all gone!': '¡Tarde, no queda nada!',
  },
  food: {
    'pizza-margherita': 'Margarita', 'pizza-buffalo': 'Pollo búfalo', 'pizza-nduja': 'Nduja', 'pizza-veggie': 'Vegetal',
    'pizza-pepperoni': 'Pepperoni', 'pizza-prosciutto': 'Prosciutto', 'pizza-rosa': 'Rosa pesto marinara', 'pizza-meat': 'Carnívora',
    'sushi-akami': 'Akami (atún magro)', 'sushi-chutoro': 'Chutoro (atún semigraso)', 'sushi-otoro': 'Otoro (atún graso)', 'sushi-salmon': 'Shake (salmón)',
    'sushi-katsuo': 'Katsuo (bonito)', 'sushi-hamachi': 'Hamachi (pez limón)', 'sushi-tai': 'Tai (besugo)', 'sushi-kinmedai': 'Kinmedai (alfonsino)',
    'sushi-aji': 'Aji (jurel)', 'sushi-kohada': 'Kohada (sábalo)', 'sushi-hotate': 'Hotate (vieira)', 'sushi-tako': 'Tako (pulpo)',
    'sushi-ebi': 'Ebi (langostino)', 'sushi-crab': 'Zuwaigani (cangrejo de nieve)', 'sushi-unagi': 'Unagi (anguila)', 'sushi-tamago': 'Tamago (huevo)',
    'sushi-uni': 'Uni (erizo de mar)', 'sushi-ikura': 'Ikura (huevas de salmón)', 'sushi-ika': 'Ika (calamar)', 'sushi-hokkigai': 'Hokkigai (almeja)',
    'pocky-darkchoc': 'Chocolate negro', 'pocky-matcha': 'Matcha', 'pocky-banana': 'Plátano', 'pocky-mango': 'Mango',
    'pocky-milkchoc': 'Chocolate con leche', 'pocky-mint': 'Menta con chocolate', 'pocky-caramel': 'Caramelo salado', 'pocky-orange': 'Naranja',
    'pocky-grape': 'Uva', 'pocky-lemon': 'Limón', 'pocky-berry': 'Frutos rojos', 'pocky-birthday': 'Tarta de cumpleaños',
    'pocky-almond': 'Almendra crujiente', 'pocky-dragonfruit': 'Pitahaya', 'pocky-strawberry': 'Fresa', 'pocky-cookies': 'Galletas y crema',
    'pocky-blueberry': 'Arándano', 'pocky-taro': 'Taro', 'pocky-coconut': 'Coco', 'pocky-peach': 'Melocotón',
    'pocky-sakura': 'Sakura', 'pocky-sesame': 'Sésamo negro', 'pocky-pistachio': 'Pistacho', 'pocky-coffee': 'Café',
    'pocky-melon': 'Melón', 'pocky-raspberry': 'Frambuesa', 'pocky-cheesecake': 'Tarta de queso', 'pocky-cinnamon': 'Canela',
  },
  games: {
    pizza: {
      name: 'Ruleta pizza',
      how: ['Por turnos, toca un trozo para comerlo.', 'Un trozo esconde una sardina apestosa. Nadie sabe cuál.', '¿A salvo? Pásalo.'],
      end: 'Pierde quien encuentre la sardina.',
    },
    croc: {
      name: 'Coco dentista',
      how: ['Por turnos, toca un diente para hundirlo.', 'Un diente le duele. Nadie sabe cuál.', '¿A salvo? Pásalo.'],
      end: 'Pierde quien lo haga morder.',
    },
    sushi: {
      name: 'El último sushi',
      how: ['Por turnos, toca un sushi para comerlo.', 'Uno está cargado de wasabi. Nadie sabe cuál.', '¿A salvo? Pásalo.'],
      end: 'Pierde quien se coma el wasabi.',
    },
    piranha: {
      name: 'Ruleta piraña',
      how: ['Todos ponen un dedo y lo dejan ahí. De 2 a 10 jugadores.', 'Sin moverse, y saldrá la piraña.', 'Nada de pato en pato, cada vez más lento.'],
      end: 'Pierde quien se quede sin pato.',
    },
    pocky: {
      name: 'Ruleta Pocky',
      how: ['Por turnos, toca un palito para comerlo.', 'Uno de los 28 esconde chile fantasma. Nadie sabe cuál.', '¿A salvo? Pásalo.'],
      end: 'Pierde quien se coma el chile.',
    },
    memory: {
      name: 'Parejas gatunas',
      how: ['Dos jugadores: Rojo y Azul. Voltea dos cartas.', 'Si hay pareja, te la quedas y repites.', '¿No? Se tapan y le toca al rival.', 'Junta los gatos ladrones y roba la última pareja rival.'],
      end: 'Pierde quien tenga menos parejas.',
    },
    pour: {
      name: 'Sirve justo',
      how: ['Por turnos. Solo sirves una vez.', 'Mantén presionado para servir. Suelta para parar.', 'La espuma sigue subiendo: suelta antes.', 'Déjalo lo más cerca posible de la línea.'],
      end: 'Pierde quien quede más lejos. Derramar es lo peor.',
    },
    cheese: {
      name: 'Queso a medias',
      how: ['Por turnos. Todos reciben el mismo queso.', 'Traza una línea de lado a lado para partirlo.', 'Intenta que los dos trozos sean iguales.', 'Nada se revela hasta que todos corten.'],
      end: 'Pierde el corte más desigual.',
    },
    tictac: {
      name: 'Tres en dulce',
      how: ['Dos jugadores: Rojo y Azul. Pon un dulce en tu turno.', 'Solo puedes tener tres. Si pones otro, el más viejo desaparece.', 'El dulce pálido es el próximo en irse.'],
      end: 'Haz tres en raya y el rival pierde.',
    },
    puppy: {
      name: 'Perrito glotón',
      how: ['Por turnos. Toca para soltar al perrito.', 'Corre hacia tu snack. Toca otra vez para taparlo.', 'Aguanta todo lo que puedas. Puede pararse a olfatear o acelerar.'],
      end: 'Si se come tu snack, pierdes. Si no come ninguno, pierde quien lo paró más lejos.',
    },
    headcount: {
      name: '¿Cuántos hay?',
      how: ['Juegan todos a la vez. Mira qué contar y toca ¡Ya!', 'Cuenta en tu cabeza. Algunos entran y salen.', 'Al cerrarse la tapa, muestra tus dedos antes del 3, 2, 1.', 'La tapa se abre y se cuentan. Nunca hay más de 10.'],
      end: 'Pierde quien más falle.',
    },
    photobomb: {
      name: 'Gato colado',
      how: ['Cada uno toca la mesa para poner una cámara. Luego, JUGAR.', 'El gato cruza el pícnic solito.', 'Toca tu cámara cuando esté justo en el centro.', 'Solo tienes un intento.'],
      end: 'Pierde quien quede más lejos del centro.',
    },
    boba: {
      name: 'Boba a pique',
      how: ['Por turnos. Mantén presionado para echar té en la tacita. Suelta para parar.', 'Hasta un toquecito echa un poco.', 'La taza baja con cada chorrito. Cuándo se hunde es un secreto.'],
      end: 'Pierde quien hunda la taza.',
    },
    rope: {
      name: 'Salta el fideo',
      how: ['Cada uno toca el suelo para poner un gato. Luego, JUGAR.', 'Un fideo larguísimo gira por la sala.', 'Toca tu gato para que salte justo antes de que llegue.', 'Va cada vez más rápido.'],
      end: 'Pierde el primer gato que tropiece.',
    },
    gopher: {
      name: 'Huerto del topo',
      how: ['Cada uno toca el césped para poner un barril. Luego, JUGAR.', 'Mantén tu barril para esconderte. Suelta para salir.', 'Estar fuera a oscuras llena tu aro.', 'Si la luz te ve fuera, vuelves a cero.'],
      end: 'Gana quien aguante fuera 15 segundos. Los demás pierden.',
    },
    doors: {
      name: 'Elige puerta',
      how: ['Por turnos, abre una puerta. Una esconde un festín.', 'Si encuentras el festín, te salvas.', 'Los demás repiten, con una puerta menos.'],
      end: 'Pierde quien quede al final.',
    },
    waffle: {
      name: 'Cuatro en gofre',
      how: ['Dos jugadores: Rojo y Azul. Por turnos.', 'Toca una columna. Tu baya rueda hasta el hueco libre más bajo.', 'Alinea cuatro: en horizontal, vertical o diagonal.', 'Si el rival ya tiene tres, bloquéalo.'],
      end: 'Haz cuatro en raya y el rival pierde.',
    },
    hive: {
      name: 'Panal sin salida',
      how: ['Dos jugadores: Rojo y Azul. Pon una gomita en tu turno.', 'Las gomitas del mismo color que se tocan son un equipo. Necesitan un hueco libre al lado.', 'El borde es una pared. Si un equipo tiembla, le queda un solo hueco.', 'No llenes tu propio último hueco.'],
      end: 'El equipo sin huecos acaba devorado, y ese lado pierde.',
    },
  },
}
export default es
