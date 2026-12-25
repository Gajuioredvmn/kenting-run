"""Has the page draw its signs four times over, then goes over them with pen and brush -> art/ink/hand/.  python3 signs.py (needs a build whose signPages() still draws)"""
import sys, json, base64, os, re; sys.path.insert(0, '/home/claude/kr/tools'); from shot import *
D = '/home/claude/kr/art/ink/signs_raw'; os.makedirs(D, exist_ok=True); serve(); src = open(ROOT+'/tools/art/signs_src.js', encoding='utf-8').read(); route = open(ROOT+'/src/js/15_route.js', encoding='utf-8').read(); core = open(ROOT+'/src/js/00_core.js', encoding='utf-8').read()
html = '''<!doctype html><meta charset=utf8><style>@font-face{font-family:"KR Sign";src:url(/art/fonts/tc_black.ttf)}</style><body><script>
const TAU=Math.PI*2;%s
function canvas(w,h){const c=document.createElement('canvas');c.width=w;c.height=h;return c}
const STAGES=%s;%s
</script>'''
mul = re.search(r'function mulberry\(seed\) \{.*?\n\}', core, re.S).group(0)+'\n'+re.search(r'function strSeed\(s\) \{.*?\}\n', core, re.S).group(0)
with sync_playwright() as p:
    b, pg, errs = launch(p, 844, 390, 1, True); AS = '/assets2/'
    s = open(ROOT+'/index.html', encoding='utf-8').read().replace('assets/', AS).replace('<script>', f"<script>window.__assets='{AS}';window.__SS=1;</script><script>", 1); open(ROOT+'/test/d.html', 'w', encoding='utf-8').write(s); boot(pg, 'http://127.0.0.1:8123/test/d.html'); st = pg.evaluate("__kr.exec('JSON.stringify(Object.fromEntries(Object.entries(STAGES).map(([k,v])=>[k,{sign:v.sign}])))')")
    open(ROOT+'/test/signs.html', 'w', encoding='utf-8').write(html % (mul, st, src)); pg.goto('http://127.0.0.1:8123/test/signs.html'); pg.evaluate("document.fonts.load('900 20px \"KR Sign\"','高雄')"); pg.wait_for_timeout(1500); R = pg.evaluate("signOut(4)"); print(len(R), errs[:3])
    for q in R:
        f = q['name'].replace('#', '~'); open(f'{D}/{f}.png', 'wb').write(base64.b64decode(q.pop('png').split(',')[1])); json.dump(q, open(f'{D}/{f}.json', 'w'), ensure_ascii=False)
    b.close()
