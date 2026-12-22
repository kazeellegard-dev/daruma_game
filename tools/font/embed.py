#!/usr/bin/env python3
"""index.html で使っている文字だけの書体を作り、index.html に埋めこむ。

  pip install fonttools brotli
  python3 tools/font/embed.py            # 文言を変えて、新しい漢字を使ったら実行する

書体: Mochiy Pop One (SIL Open Font License 1.1、同じフォルダの OFL.txt)
"""
import base64, io, os, re, sys, tempfile, urllib.request
from fontTools import subset
from fontTools.ttLib import TTFont

SRC = 'https://raw.githubusercontent.com/google/fonts/main/ofl/mochiypopone/MochiyPopOne-Regular.ttf'
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
HTML = os.path.join(ROOT, 'index.html')
BLOCK = re.compile(r'/\*FONT\*/.*?/\*FONT-END\*/', re.S)

ttf = sys.argv[1] if len(sys.argv) > 1 else os.path.join(tempfile.gettempdir(), 'MochiyPopOne-Regular.ttf')
if not os.path.exists(ttf):
    urllib.request.urlretrieve(SRC, ttf)

html = open(HTML, encoding='utf-8').read()
assert BLOCK.search(html), 'index.html に /*FONT*/ ... /*FONT-END*/ がありません'
chars = set(BLOCK.sub('', html)) | {chr(c) for c in range(0x20, 0x7f)} | {chr(c) for c in range(0x3041, 0x30ff)} | set('、。・ー「」！？（）％＋×〜')
font = TTFont(ttf)
missing = sorted(c for c in chars if ord(c) > 0x2fff and ord(c) not in font.getBestCmap())
opt = subset.Options(flavor='woff2', layout_features=['kern', 'palt'], hinting=False, desubroutinize=True)
s = subset.Subsetter(opt)
s.populate(unicodes=[ord(c) for c in chars])
s.subset(font)
buf = io.BytesIO()
font.flavor = 'woff2'
font.save(buf)
b64 = base64.b64encode(buf.getvalue()).decode()
css = ('/*FONT*/\n  /* Mochiy Pop One: Copyright 2020 The Mochiypop Project Authors (https://github.com/fontdasu/Mochiypop). SIL Open Font License 1.1 (https://openfontlicense.org)。作り直し方は tools/font/embed.py */\n'
       '  @font-face { font-family: "Mochi"; font-display: block; src: url(data:font/woff2;base64,' + b64 + ') format("woff2"); }\n  /*FONT-END*/')
open(HTML, 'w', encoding='utf-8').write(BLOCK.sub(lambda m: css, html, count=1))
print(f'{len(chars)} 文字 / {len(buf.getvalue()) / 1024:.0f} KB', 'この書体にない文字: ' + ''.join(missing) if missing else '')
