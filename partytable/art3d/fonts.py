"""Cuts the lettering for each language down to the letters the games use, into src/fonts. Run it again after changing any
words in src/lang: the tests say so when a letter is missing.

  npm i --prefix <folder> @fontsource/mochiy-pop-one @fontsource/zcool-kuaile @fontsource/mitr @fontsource/paytone-one
  uv run --no-project --python 3.11 --with fonttools --with brotli python fonts.py <folder>

All four are under the SIL Open Font License, which goes with them.
"""
import json, re, shutil, sys, unicodedata
from pathlib import Path
from fontTools import subset
from fontTools.merge import Merger
from fontTools.ttLib import TTFont

SRC = Path(__file__).parent.parent / 'src'
OUT = SRC / 'fonts'
FILES = {
    'th': ('mitr', ['mitr-thai-700-normal']),
    'zh': ('zcool-kuaile', ['zcool-kuaile-chinese-simplified-400-normal']),
    'ja': ('mochiy-pop-one', ['mochiy-pop-one-japanese-400-normal']),
    'vi': ('paytone-one', ['paytone-one-latin-400-normal', 'paytone-one-vietnamese-400-normal', 'paytone-one-latin-ext-400-normal']),
}

def main(folder):
    OUT.mkdir(exist_ok=True)
    index = (SRC / 'lang/index.ts').read_text(encoding='utf8')
    names = dict(re.findall(r"key: '(\w+)', name: '([^']+)'", index))
    has = {}
    for lang, (family, files) in FILES.items():
        letters = {c for c in (SRC / f'lang/{lang}.ts').read_text(encoding='utf8') + names[lang] if c > ' '} | {' ', '\u00a0'}
        # Some letters are drawn as two, such as the Thai am.
        letters |= {c for whole in letters for c in unicodedata.normalize('NFKD', whole) if c > ' '} if lang == 'th' else set()
        if lang != 'vi':
            letters = {c for c in letters if ord(c) > 0x2ff}        # The rest is in the house lettering.
        at = Path(folder) / 'node_modules/@fontsource' / family
        parts = []
        for f in files:
            font = TTFont(at / 'files' / f'{f}.woff2')
            font.flavor = None
            cut = subset.Subsetter(subset.Options(layout_features=['*'], notdef_outline=True))
            cut.populate(unicodes=[ord(c) for c in letters])
            cut.subset(font)
            if len(font.getBestCmap()):
                part = Path(folder) / f'{f}.ttf'
                font.save(part)
                parts.append(str(part))
        font = Merger().merge(parts) if len(parts) > 1 else TTFont(parts[0])
        font.flavor = 'woff2'
        font.save(OUT / f'{lang}.woff2')
        has[lang] = ''.join(sorted(map(chr, font.getBestCmap())))
        shutil.copy(at / 'LICENSE', OUT / f'{lang}-LICENSE.txt')
        print(lang, (OUT / f'{lang}.woff2').stat().st_size // 1024, 'KB', 'missing:', ''.join(sorted(letters - set(has[lang]))))
    (OUT / 'letters.json').write_text(json.dumps(has, ensure_ascii=False, indent=1) + '\n', encoding='utf8')

main(sys.argv[1])
