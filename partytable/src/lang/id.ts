import type { Tongue } from './index'

const id: Tongue = {
  words: {
    // Players
    'Red': 'Merah', 'Blue': 'Biru', 'Yellow': 'Kuning', 'Green': 'Hijau',
    'Purple': 'Ungu', 'Orange': 'Oranye', 'Pink': 'Pink', 'Teal': 'Toska',
    ', ': ', ', ' & ': ' & ',
    // Everywhere
    'Got it!': 'Oke!', 'Language': 'Bahasa',
    'How many players?': 'Berapa pemain?', 'Again': 'Lagi', 'Back': 'Kembali',
    'START': 'MULAI', 'Everyone,\ntap to join': 'Semuanya,\nketuk buat ikut', 'Who else?': 'Siapa lagi?',
    'YOU LOSE!': 'KAMU KALAH!', '{name} loses!': '{name} kalah!', '{names} lose!': '{names} kalah!',
    ' lose!': ' kalah!', 'loses!': 'kalah!', 'lose!': 'kalah!', 'Everybody': 'Semua',
    'Everyone loses!': 'Semua kalah!', '{n} players lose!': '{n} pemain kalah!',
    'DRAW!': 'SERI!', '{name}\'s turn': 'Giliran {name}', '{name} is safe!': '{name} selamat!',
    'PERFECT!': 'PAS!', 'BURP!': 'EUGH!',
    // Pizza Roulette
    'SARDINE!': 'SARDEN!',
    // Croc Dentist
    'CHOMP!': 'KRAUK!', 'He got you': 'Kamu digigit',
    // Last Sushi
    'WASABI!': 'WASABI!',
    // Piranha Roulette
    'Everyone, put\na finger down': 'Semua, taruh\nsatu jari', 'Hold still...': 'Jangan gerak...',
    '*burp!*': '*eugh!*',
    'The yellow duck got eaten': 'Bebek kuning dimakan', 'The pink duck got eaten': 'Bebek pink dimakan', 'The mint duck got eaten': 'Bebek mint dimakan', 'The blue duck got eaten': 'Bebek biru dimakan',
    'The purple duck got eaten': 'Bebek ungu dimakan', 'The orange duck got eaten': 'Bebek oranye dimakan', 'The stripy duck got eaten': 'Bebek belang dimakan', 'The spotty duck got eaten': 'Bebek totol dimakan',
    'The lime duck got eaten': 'Bebek hijau muda dimakan', 'The ninja duck got eaten': 'Bebek ninja dimakan',
    // Pocky Roulette
    'GHOST PEPPER!': 'CABAI SETAN!',
    // Memory Match
    'PAIR STOLEN!': 'DICOLONG!', 'NOTHING TO STEAL': 'GAK ADA YANG DICOLONG',
    'A dead heat': 'Seri banget', 'By {n} pair': 'Beda {n} pasang', 'By {n} pairs': 'Beda {n} pasang',
    // Perfect Pour
    'Hold to pour': 'Tahan buat tuang', '{name}, tap!': '{name}, ketuk!', 'SPILT': 'LUBER',
    'SPILT IT!': 'TUMPAH!', '{n}% over': 'Lebih {n}%', '{n}% under': 'Kurang {n}%',
    // Cheese Cutter
    '{name}, halve it!': '{name}, belah dua!', 'Who is closest?': 'Siapa paling pas?', 'And...': 'Dan...',
    'All tied!': 'Seri semua!', 'Furthest off!': 'Paling meleset!', 'OH NO!': 'YAAH!', 'Mouse time!': 'Giliran tikus!',
    // Candy Tac Toe
    '{name} got three in a row': '{name} dapat tiga sebaris', 'Forty pieces. Sweet and even': '40 permen. Sama manisnya',
    // Hungry Puppy
    '{name} got four in a row': '{name} dapat empat sebaris!', 'Not a pocket left': 'Semua lubang penuh',
    'No way out of the honey': 'Terjebak di sarang madu', 'Shut themselves in': 'Mengurung diri sendiri',
    'sniff... sniff...': 'endus... endus...', 'TAP TO COVER!': 'KETUK, TUTUPI!', 'Ready...': 'Siap-siap...',
    '{name}: PRESS TO LET GO': '{name}: TEKAN BUAT LEPAS', 'ATE': 'LUDES',
    'EATEN!': 'DILAHAP!', 'SO CLOSE!': 'NYARIS!',
    '{n} lick away': 'Sisa {n} jilatan', '{n} licks away': 'Sisa {n} jilatan', 'The puppy ate your snack': 'Camilanmu dimakan anjing',
    // Headcount
    'Count the dumplings!': 'Hitung pangsitnya!', 'Count the buns!': 'Hitung bakpaonya!', 'Count the rice balls!': 'Hitung onigirinya!', 'Count the siu mai!': 'Hitung siomaynya!', 'Count the mochi!': 'Hitung mochinya!',
    '{n} dumplings!': '{n} pangsit!', '{n} buns!': '{n} bakpao!', '{n} rice balls!': '{n} onigiri!', '{n} siu mai!': '{n} siomay!', '{n} mochi!': '{n} mochi!',
    'How many when the lid shuts?': 'Ada berapa pas ditutup?', 'Ready!': 'Siap!', 'Fingers up!': 'Angkat jari!', 'Furthest off loses!': 'Paling meleset kalah!',
    // Photobomb
    'One shot each!\nSnap the cat\nin the middle': 'Satu jepretan!\nFoto kucing\ndi tengah', 'PURRFECT!': 'MEOWNTAP!',
    'MISSED!': 'LUPUT!', '{n}% off': 'Meleset {n}%', 'A purrfect tie': 'Seri yang meowntap',
    'No cat in the photo': 'Kucingnya gak kefoto', 'Furthest out: {result}': 'Terjauh: {result}', 'RUINED!': 'BUYAR!',
    // Sinking Boba
    'Next!': 'Lanjut!', 'GLUG!': 'BLUP!', 'The little cup went down!': 'Gelas kecilnya tenggelam!',
    // Noodle Jump
    'Tap your cat\nto jump!': 'Ketuk kucingmu\nbuat lompat!', 'GO!': 'GAS!', 'Oof!': 'Aduh!', 'ha ha!': 'wkwk!', 'Tripped on the noodle': 'Kesandung mi',
    // Gopher Garden
    'Everyone\nhold!': 'Semua\ntahan!', 'Let go to munch': 'Lepas buat ngemil', 'CAUGHT!': 'KETAHUAN!',
    'TWEEEET!': 'PRIIIT!', '{name} wins!': '{name} menang!', 'Everybody else loses!': 'Yang lain kalah!',
    // Pick a Door
    '{name} starts!': '{name} duluan!', 'Hugged by the leftovers': 'Dipeluk monster sisa makanan',
    'Pee-yew!': 'Iih, bau!', 'Five more minutes...': 'Lima menit lagi...', 'Only me. Sorry!': 'Cuma aku. Maaf ya!',
    'Your turn to wash!': 'Giliranmu cuci piring!', 'Toast is toast.': 'Roti gosong, tamat deh.', 'Too late, all gone!': 'Telat, udah habis!',
  },
  food: {
    'pizza-margherita': 'Margherita',
    'pizza-buffalo': 'Ayam Buffalo',
    'pizza-nduja': 'Nduja',
    'pizza-veggie': 'Sayuran',
    'pizza-pepperoni': 'Pepperoni',
    'pizza-prosciutto': 'Prosciutto',
    'pizza-rosa': 'Marinara Pesto Rosa',
    'pizza-meat': 'Super Daging',
    'sushi-akami': 'Akami (Tuna Merah)',
    'sushi-chutoro': 'Chutoro (Tuna Agak Berlemak)',
    'sushi-otoro': 'Otoro (Tuna Berlemak)',
    'sushi-salmon': 'Shake (Salmon)',
    'sushi-katsuo': 'Katsuo (Cakalang)',
    'sushi-hamachi': 'Hamachi (Ikan Ekor Kuning)',
    'sushi-tai': 'Tai (Kakap Laut)',
    'sushi-kinmedai': 'Kinmedai (Kakap Mata Emas)',
    'sushi-aji': 'Aji (Ikan Selar)',
    'sushi-kohada': 'Kohada (Ikan Selanget)',
    'sushi-hotate': 'Hotate (Skalop)',
    'sushi-tako': 'Tako (Gurita)',
    'sushi-ebi': 'Ebi (Udang)',
    'sushi-crab': 'Zuwaigani (Kepiting Salju)',
    'sushi-unagi': 'Unagi (Belut)',
    'sushi-tamago': 'Tamago (Telur)',
    'sushi-uni': 'Uni (Bulu Babi)',
    'sushi-ikura': 'Ikura (Telur Salmon)',
    'sushi-ika': 'Ika (Cumi)',
    'sushi-hokkigai': 'Hokkigai (Kerang)',
    'pocky-darkchoc': 'Cokelat Hitam', 'pocky-matcha': 'Matcha', 'pocky-banana': 'Pisang', 'pocky-mango': 'Mangga',
    'pocky-milkchoc': 'Cokelat Susu', 'pocky-mint': 'Mint Cokelat Chip', 'pocky-caramel': 'Karamel Asin', 'pocky-orange': 'Jeruk',
    'pocky-grape': 'Anggur', 'pocky-lemon': 'Lemon', 'pocky-berry': 'Aneka Beri', 'pocky-birthday': 'Kue Ulang Tahun',
    'pocky-almond': 'Almond Renyah', 'pocky-dragonfruit': 'Buah Naga', 'pocky-strawberry': 'Stroberi', 'pocky-cookies': 'Cookies & Cream',
    'pocky-blueberry': 'Bluberi', 'pocky-taro': 'Talas', 'pocky-coconut': 'Kelapa', 'pocky-peach': 'Persik',
    'pocky-sakura': 'Sakura', 'pocky-sesame': 'Wijen Hitam', 'pocky-pistachio': 'Pistachio', 'pocky-coffee': 'Kopi',
    'pocky-melon': 'Melon', 'pocky-raspberry': 'Rasberi', 'pocky-cheesecake': 'Kue Keju', 'pocky-cinnamon': 'Kayu Manis',
  },
  games: {
    pizza: {
      name: 'Pizza Jebakan',
      how: ['Gantian. Ketuk satu potong buat dimakan.', 'Satu potong isi sarden bau. Gak ada yang tahu yang mana.', 'Aman? Oper ke sebelah.'],
      end: 'Yang dapat sarden kalah.',
    },
    croc: {
      name: 'Gigi Buaya',
      how: ['Gantian. Ketuk satu gigi buat ditekan.', 'Satu gigi lagi sakit. Gak ada yang tahu yang mana.', 'Aman? Oper ke sebelah.'],
      end: 'Yang bikin dia menggigit kalah.',
    },
    sushi: {
      name: 'Sushi Terakhir',
      how: ['Gantian. Ketuk satu sushi buat dimakan.', 'Satu sushi penuh wasabi. Gak ada yang tahu yang mana.', 'Aman? Oper ke sebelah.'],
      end: 'Yang dapat wasabi kalah.',
    },
    piranha: {
      name: 'Awas Piranha',
      how: ['Semua taruh satu jari, jangan diangkat. Bisa 2 sampai 10 orang.', 'Diam, nanti piranhanya keluar.', 'Dia berenang dari bebek ke bebek, makin lama makin pelan.'],
      end: 'Yang bebeknya dimakan kalah.',
    },
    pocky: {
      name: 'Pocky Pedas',
      how: ['Gantian. Ketuk satu stik buat dimakan.', 'Satu dari 28 stik isi cabai setan. Gak ada yang tahu yang mana.', 'Aman? Oper ke sebelah.'],
      end: 'Yang dapat cabainya kalah.',
    },
    memory: {
      name: 'Cocok Kartu',
      how: ['Dua pemain, Merah dan Biru. Buka dua kartu.', 'Kalau sepasang, jadi punyamu dan kamu main lagi.', 'Gak cocok? Ditutup lagi, giliran lawan.', 'Cocokkan kucing maling buat curi pasangan terbaru lawan.'],
      end: 'Yang pasangannya lebih sedikit kalah.',
    },
    pour: {
      name: 'Tuang Pas',
      how: ['Gantian. Tiap orang tuang sekali.', 'Tahan buat tuang. Lepas buat stop.', 'Busanya masih naik setelah dilepas, jadi stop lebih awal.', 'Bikin puncaknya sedekat mungkin ke garis.'],
      end: 'Paling jauh dari garis kalah. Tumpah paling parah.',
    },
    cheese: {
      name: 'Potong Keju',
      how: ['Gantian. Semua dapat keju yang sama.', 'Geser garis melintasi keju buat belah dua.', 'Usahakan dua bagiannya sama besar.', 'Hasilnya rahasia sampai semua sudah motong.'],
      end: 'Paling jauh dari sama rata kalah.',
    },
    tictac: {
      name: 'Tiga Permen',
      how: ['Dua pemain, Merah dan Biru. Gantian taruh permen.', 'Maksimal tiga permen. Taruh yang keempat, yang paling lama hilang.', 'Permen yang pudar bakal hilang duluan.'],
      end: 'Bikin tiga sebaris, lawanmu kalah.',
    },
    puppy: {
      name: 'Anjing Lapar',
      how: ['Gantian. Ketuk buat lepas si anjing.', 'Dia ngejar camilanmu. Ketuk lagi buat tutupi.', 'Tunggu seberani kamu. Dia bisa berhenti mengendus, atau ngebut.'],
      end: 'Camilan dimakan, kalah. Kalau semua aman, yang stop paling jauh kalah.',
    },
    headcount: {
      name: 'Ada Berapa?',
      how: ['Semua main bareng. Lihat apa yang dihitung, lalu ketuk Siap.', 'Hitung dalam hati. Ada yang diam-diam masuk dan keluar.', 'Pas tutupnya nutup, angkat jarimu sebelum 3, 2, 1 habis.', 'Tutup dibuka, lalu dihitung. Paling banyak 10.'],
      end: 'Yang paling meleset kalah.',
    },
    photobomb: {
      name: 'Foto Kucing',
      how: ['Semua ketuk meja buat taruh kamera, lalu ketuk Mulai.', 'Si kucing lewat sendiri di tempat piknik.', 'Ketuk kameramu pas dia tepat di tengah bingkai.', 'Cuma bisa jepret sekali.'],
      end: 'Paling jauh dari tengah kalah.',
    },
    boba: {
      name: 'Boba Tenggelam',
      how: ['Gantian. Tahan buat tuang teh ke gelas kecil. Lepas buat stop.', 'Ketuk sebentar pun tetap tertuang.', 'Tiap dituang, gelasnya makin turun. Kapan tenggelamnya, rahasia.'],
      end: 'Yang bikin gelasnya tenggelam kalah.',
    },
    rope: {
      name: 'Lompat Mi',
      how: ['Semua ketuk lantai buat tambah kucing, lalu ketuk Mulai.', 'Mi panjang berputar keliling ruangan.', 'Ketuk kucingmu buat lompat sebelum kena mi.', 'Makin lama makin cepat.'],
      end: 'Kucing yang pertama kesandung kalah.',
    },
    gopher: {
      name: 'Kebun Tikus',
      how: ['Semua ketuk rumput buat tambah tong, lalu ketuk Mulai.', 'Tahan tongmu buat ngumpet. Lepas buat berdiri.', 'Berdiri pas gelap mengisi lingkaranmu.', 'Kalau kena lampu pas berdiri, balik ke nol.'],
      end: 'Yang pertama berdiri 15 detik menang. Yang lain kalah.',
    },
    doors: {
      name: 'Pilih Pintu',
      how: ['Gantian buka pintu. Satu pintu isinya pesta makanan.', 'Temukan pestanya, kamu selamat.', 'Yang lain main lagi, pintunya berkurang satu.'],
      end: 'Yang tersisa terakhir kalah.',
    },
    waffle: {
      name: 'Wafel Empat',
      how: ['Dua pemain, Merah dan Biru. Main bergiliran.', 'Ketuk satu kolom. Berimu menggelinding ke lubang kosong terbawah.', 'Susun empat: mendatar, tegak, atau miring.', 'Lawan sudah punya tiga? Halangi.'],
      end: 'Dapat empat sebaris, lawan kalah.',
    },
    hive: {
      name: 'Kepung Madu',
      how: ['Dua pemain, Merah dan Biru. Bergiliran menaruh jeli.', 'Jeli sewarna yang bersentuhan jadi satu tim. Tim butuh ruang kosong di sebelahnya.', 'Tepi itu dinding. Tim yang gemetar tinggal punya satu ruang.', 'Jangan isi ruang terakhirmu sendiri.'],
      end: 'Tim tanpa ruang kosong dimakan, dan pihak itu kalah.',
    },
  },
}

export default id
