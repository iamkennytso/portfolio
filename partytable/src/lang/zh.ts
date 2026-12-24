import type { Tongue } from './index'

const zh: Tongue = {
  words: {
    // Players
    'Red': '小红', 'Blue': '小蓝', 'Yellow': '小黄', 'Green': '小绿',
    'Purple': '小紫', 'Orange': '小橙', 'Pink': '小粉', 'Teal': '小青',
    ', ': '、', ' & ': '和',
    // Everywhere
    'Got it!': '懂了！', 'Language': '语言',
    'How many players?': '几个人玩？', 'Again': '再来', 'Back': '返回',
    'START': '开始', 'Everyone,\ntap to join': '大家点一下\n加入游戏', 'Who else?': '还有谁？',
    'YOU LOSE!': '你输了！', '{name} loses!': '{name}输了！', '{names} lose!': '{names}输了！',
    ' lose!': '输了！', 'loses!': '输了！', 'lose!': '输了！', 'Everybody': '大家',
    'Everyone loses!': '全军覆没！', '{n} players lose!': '{n}个人输了！',
    'DRAW!': '平手！', '{name}\'s turn': '轮到{name}', '{name} is safe!': '{name}安全！',
    'PERFECT!': '完美！', 'BURP!': '嗝！',
    // Pizza Roulette
    'SARDINE!': '沙丁鱼！',
    // Croc Dentist
    'CHOMP!': '啊呜！', 'He got you': '被鳄鱼咬啦',
    // Last Sushi
    'WASABI!': '芥末！',
    // Piranha Roulette
    'Everyone, put\na finger down': '每人按住\n一根手指', 'Hold still...': '别动……',
    '*burp!*': '*嗝！*',
    'The yellow duck got eaten': '小黄鸭被吃掉了', 'The pink duck got eaten': '粉色鸭被吃掉了', 'The mint duck got eaten': '薄荷鸭被吃掉了', 'The blue duck got eaten': '蓝色鸭被吃掉了',
    'The purple duck got eaten': '紫色鸭被吃掉了', 'The orange duck got eaten': '橙色鸭被吃掉了', 'The stripy duck got eaten': '条纹鸭被吃掉了', 'The spotty duck got eaten': '波点鸭被吃掉了',
    'The lime duck got eaten': '青柠鸭被吃掉了', 'The ninja duck got eaten': '忍者鸭被吃掉了',
    // Pocky Roulette
    'GHOST PEPPER!': '魔鬼椒！',
    // Memory Match
    'PAIR STOLEN!': '被偷走啦！', 'NOTHING TO STEAL': '没东西可偷',
    'A dead heat': '不分胜负', 'By {n} pair': '差{n}对', 'By {n} pairs': '差{n}对',
    // Perfect Pour
    'Hold to pour': '按住开倒', '{name}, tap!': '{name}，点一下！', 'SPILT': '洒了',
    'SPILT IT!': '洒出来啦！', '{n}% over': '高了{n}%', '{n}% under': '低了{n}%',
    // Cheese Cutter
    '{name}, halve it!': '{name}，对半切！', 'Who is closest?': '谁切得最匀？', 'And...': '还有……',
    'All tied!': '全都打平！', 'Furthest off!': '切得最歪！', 'OH NO!': '糟啦！', 'Mouse time!': '老鼠开饭！',
    // Candy Tac Toe
    '{name} got three in a row': '{name}连成三个啦', 'Forty pieces. Sweet and even': '四十颗糖，甜甜打平',
    // Waffle Four
    '{name} got four in a row': '{name}四连成线！', 'Not a pocket left': '格子全满了',
    // Honey Squeeze
    'No way out of the honey': '被蜂蜜困住了', 'Shut themselves in': '把自己堵死了',
    // Hungry Puppy
    'sniff... sniff...': '嗅嗅……嗅嗅……', 'TAP TO COVER!': '快点盖住！', 'Ready...': '预备……',
    '{name}: PRESS TO LET GO': '{name}：按下放狗', 'ATE': '没了',
    'EATEN!': '吃掉啦！', 'SO CLOSE!': '好险！',
    '{n} lick away': '差{n}舔', '{n} licks away': '差{n}舔', 'The puppy ate your snack': '小狗吃了你的零食',
    // Headcount
    'Count the dumplings!': '数饺子！', 'Count the buns!': '数包子！', 'Count the rice balls!': '数饭团！', 'Count the siu mai!': '数烧卖！', 'Count the mochi!': '数麻薯！',
    '{n} dumplings!': '{n}个饺子！', '{n} buns!': '{n}个包子！', '{n} rice balls!': '{n}个饭团！', '{n} siu mai!': '{n}个烧卖！', '{n} mochi!': '{n}个麻薯！',
    'How many when the lid shuts?': '盖上盖时有几个？', 'Ready!': '好了！', 'Fingers up!': '伸手指！', 'Furthest off loses!': '差最多的输！',
    // Photobomb
    'One shot each!\nSnap the cat\nin the middle': '每人拍一张！\n猫咪走到正中\n就按快门', 'PURRFECT!': '喵极了！',
    'MISSED!': '没拍到！', '{n}% off': '偏了{n}%', 'A purrfect tie': '喵喵平手',
    'No cat in the photo': '照片里没有猫', 'Furthest out: {result}': '最歪：{result}', 'RUINED!': '全毁啦！',
    // Sinking Boba
    'Next!': '下一个！', 'GLUG!': '咕咚！', 'The little cup went down!': '小杯子沉啦！',
    // Noodle Jump
    'Tap your cat\nto jump!': '点你的猫\n跳起来！', 'GO!': '跳！', 'Oof!': '哎哟！', 'ha ha!': '哈哈！', 'Tripped on the noodle': '被面条绊倒了',
    // Gopher Garden
    'Everyone\nhold!': '大家\n按住！', 'Let go to munch': '松手开吃', 'CAUGHT!': '抓到啦！',
    'TWEEEET!': '哔——！', '{name} wins!': '{name}赢了！', 'Everybody else loses!': '其他人都输了！',
    // Pick a Door
    '{name} starts!': '{name}先来！', 'Hugged by the leftovers': '被剩菜怪抱住啦',
    'Pee-yew!': '臭死啦！', 'Five more minutes...': '再睡五分钟……', 'Only me. Sorry!': '是我啦，抱歉！',
    'Your turn to wash!': '轮到你洗碗！', 'Toast is toast.': '吐司糊了，没救了。', 'Too late, all gone!': '来晚啦，吃光了！',
  },
  food: {
    'pizza-margherita': '玛格丽特', 'pizza-buffalo': '水牛城鸡肉', 'pizza-nduja': '辣肉肠酱', 'pizza-veggie': '田园时蔬',
    'pizza-pepperoni': '意式辣香肠', 'pizza-prosciutto': '帕尔马火腿', 'pizza-rosa': '玫瑰青酱番茄', 'pizza-meat': '肉食狂欢',
    'sushi-akami': '金枪鱼赤身', 'sushi-chutoro': '金枪鱼中腹', 'sushi-otoro': '金枪鱼大腹', 'sushi-salmon': '三文鱼',
    'sushi-katsuo': '鲣鱼', 'sushi-hamachi': '黄尾鱼', 'sushi-tai': '鲷鱼', 'sushi-kinmedai': '金目鲷', 'sushi-aji': '竹荚鱼', 'sushi-kohada': '小肌鱼',
    'sushi-hotate': '扇贝', 'sushi-tako': '章鱼', 'sushi-ebi': '鲜虾', 'sushi-crab': '松叶蟹', 'sushi-unagi': '鳗鱼', 'sushi-tamago': '玉子烧',
    'sushi-uni': '海胆', 'sushi-ikura': '三文鱼籽', 'sushi-ika': '鱿鱼', 'sushi-hokkigai': '北极贝',
    'pocky-darkchoc': '黑巧克力', 'pocky-matcha': '抹茶', 'pocky-banana': '香蕉', 'pocky-mango': '芒果',
    'pocky-milkchoc': '牛奶巧克力', 'pocky-mint': '薄荷巧克力', 'pocky-caramel': '海盐焦糖', 'pocky-orange': '香橙',
    'pocky-grape': '葡萄', 'pocky-lemon': '柠檬', 'pocky-berry': '混合莓果', 'pocky-birthday': '生日蛋糕',
    'pocky-almond': '脆杏仁', 'pocky-dragonfruit': '火龙果', 'pocky-strawberry': '草莓', 'pocky-cookies': '曲奇奶油',
    'pocky-blueberry': '蓝莓', 'pocky-taro': '香芋', 'pocky-coconut': '椰子', 'pocky-peach': '蜜桃',
    'pocky-sakura': '樱花', 'pocky-sesame': '黑芝麻', 'pocky-pistachio': '开心果', 'pocky-coffee': '咖啡',
    'pocky-melon': '蜜瓜', 'pocky-raspberry': '覆盆子', 'pocky-cheesecake': '芝士蛋糕', 'pocky-cinnamon': '肉桂',
  },
  games: {
    pizza: {
      name: '披萨大冒险',
      how: ['轮流来。点一块披萨吃掉它。', '有一块藏着臭臭的沙丁鱼，没人知道是哪块。', '没事？传给下一个。'],
      end: '吃到沙丁鱼的人输。',
    },
    croc: {
      name: '鳄鱼牙医',
      how: ['轮流来。点一颗牙把它按下去。', '有一颗牙在疼，没人知道是哪颗。', '没事？传给下一个。'],
      end: '惹得鳄鱼咬人的输。',
    },
    sushi: {
      name: '芥末寿司',
      how: ['轮流来。点一个寿司吃掉它。', '有一个塞满了芥末，没人知道是哪个。', '没事？传给下一个。'],
      end: '吃到芥末的人输。',
    },
    piranha: {
      name: '食人鱼来啦',
      how: ['每人按住一根手指，别松开。可以2到10人玩。', '别乱动，食人鱼就会出来。', '它从一只鸭子游向另一只，越游越慢。'],
      end: '谁的鸭子被吃，谁就输。',
    },
    pocky: {
      name: '爆辣百奇',
      how: ['轮流来。点一根百奇吃掉它。', '28根里有一根藏着魔鬼椒，没人知道是哪根。', '没事？传给下一个。'],
      end: '吃到魔鬼椒的人输。',
    },
    memory: {
      name: '翻牌配对',
      how: ['两人对战：小红和小蓝。每次翻两张牌。', '配成对就归你，还能再翻一次。', '没配上？牌翻回去，轮到对方。', '配到小偷猫，就能偷走对方最新的一对。'],
      end: '对子少的人输。',
    },
    pour: {
      name: '倒到刚刚好',
      how: ['轮流来。每人只能倒一次。', '按住开倒，松手就停。', '松手后泡沫还会往上涨，要早点停。', '让顶端尽量贴近那条线。'],
      end: '离线最远的输。倒洒了最惨。',
    },
    cheese: {
      name: '奶酪对半切',
      how: ['轮流来。每人切一样的奶酪。', '划一条线穿过奶酪，把它切成两块。', '尽量让两块一样大。', '所有人切完才公布结果。'],
      end: '切得最不平均的输。',
    },
    tictac: {
      name: '糖果井字棋',
      how: ['两人对战：小红和小蓝。轮流放糖果。', '每人最多三颗。放第四颗时，最早那颗会消失。', '变淡的糖果下一个消失。'],
      end: '先连成三个就赢，对方输。',
    },
    puppy: {
      name: '馋嘴小狗',
      how: ['轮流来。点一下放出小狗。', '它会冲向你的零食。再点一下盖住零食。', '敢等多久就等多久。它可能停下闻闻，也可能猛冲。'],
      end: '零食被吃的输。都没被吃，就是拦得最远的输。',
    },
    headcount: {
      name: '点心数数',
      how: ['大家一起玩。看清要数什么，再点“好了”。', '在心里默数。有些会偷偷溜进溜出。', '盖子盖上后，在3、2、1数完前伸出手指。', '掀开盖子一起数。最多10个。'],
      end: '差得最多的输。',
    },
    photobomb: {
      name: '猫咪抢镜',
      how: ['每人点一下桌面放一台相机，然后点“开始”。', '猫咪会自己穿过野餐垫。', '等猫咪走到画面正中间，就点你的相机。', '只能拍一次。'],
      end: '离正中间最远的输。',
    },
    boba: {
      name: '沉沉小茶杯',
      how: ['轮流来。按住往小杯里倒茶，松手就停。', '轻轻一点也会倒出一点。', '每倒一次杯子就沉一些。什么时候沉下去是个秘密。'],
      end: '把杯子弄沉的人输。',
    },
    rope: {
      name: '面条跳绳',
      how: ['每人点一下地板放一只猫，然后点“开始”。', '一根长长的面条绕着屋子甩。', '面条快到时，点你的猫跳起来。', '面条会越甩越快。'],
      end: '第一只绊倒的猫输。',
    },
    gopher: {
      name: '地鼠菜园',
      how: ['每人点一下草地放一个木桶，然后点“开始”。', '按住木桶躲起来，松手就站起来。', '趁天黑站着，你的圆圈会慢慢填满。', '站着被灯照到，就从零开始。'],
      end: '先站满15秒的赢，其他人都输。',
    },
    doors: {
      name: '开门大吉',
      how: ['轮流开门。有一扇门后是大餐。', '找到大餐就安全了。', '剩下的人再来一轮，门少一扇。'],
      end: '留到最后的人输。',
    },
    waffle: {
      name: '华夫四连',
      how: ['两人对战：小红和小蓝，轮流来。', '点一列，你的莓果会滚到最低的空格。', '横、竖、斜，连成四个。', '对方连了三个？快堵住！'],
      end: '连成四个，对方就输。',
    },
    hive: {
      name: '蜂巢围围乐',
      how: ['两人对战：小红和小蓝，轮流放一颗软糖。', '相连的同色软糖是一队，旁边必须有空格。', '边缘算墙。发抖的队伍只剩一个空格。', '别填掉自己最后的空格。'],
      end: '没有空格的队伍会被吃掉，那一方就输。',
    },
  },
}
export default zh
