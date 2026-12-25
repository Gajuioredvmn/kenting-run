"""衝向寶島 FORMOSA RUN — joins src/ into one page.
python3 build.py  ->  index.html (the site) and test/index.html (the same page with the test hooks on)"""
import pathlib, hashlib
root = pathlib.Path(__file__).resolve().parent
head = (root / 'src/head.html').read_text(encoding='utf-8')
body = (root / 'src/body.html').read_text(encoding='utf-8')
js = '\n'.join(p.read_text(encoding='utf-8') for p in sorted((root / 'src/js').glob('*.js')))
# the pictures and the page change together: the pages' addresses carry a mark of what is in the folder
mark = hashlib.md5(b''.join(p.name.encode() + p.read_bytes() for p in sorted((root / 'assets').glob('*')))).hexdigest()[:8]
js = js.replace("onprog: null, v: ''", "onprog: null, v: '?v=" + mark + "'")
head = head.replace('.woff2)', '.woff2?v=' + mark + ')').replace('streak.webp)', 'streak.webp?v=' + mark + ')')
script = "\n(function(){'use strict';\n" + js + "\n})();\n"
meta = '<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
page = '<!doctype html><html lang="zh-Hant"><head>' + meta + head + '</head><body>' + body + '<script>' + script + '</script></body></html>\n'
(root / 'index.html').write_text(page, encoding='utf-8')
print('built', len(page), 'chars')
