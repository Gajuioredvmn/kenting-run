"""The two hand-lettered faces (LXGW Marker Gothic, Iansui; both OFL), cut to the characters in use.  python3 fonts2.py"""
import re, glob, subprocess, os, sys
from fontTools.ttLib import TTFont
from fontTools import subset, merge
R = '/home/claude/kr'; AS = os.environ.get('KR_AS', R+'/assets2'); txt = ''.join(open(f, encoding='utf-8').read() for f in glob.glob(R+'/src/js/*.js')+glob.glob(R+'/src/*.html')); ch = set(c for c in txt if ord(c) > 0x2000) | set(chr(i) for i in range(32, 127)) | set('，。！？：；「」『』、・…—～％＋－×÷→←↑↓↖↗★☆●○◎△▽◆◇■□')
open('/tmp/chars.txt', 'w', encoding='utf-8').write(''.join(sorted(ch)))
def cut(pk, out):
    need = set(map(ord, ch)); parts = []; have = set(); os.makedirs('/tmp/fnt/cut', exist_ok=True)
    for f in sorted(glob.glob(f'/tmp/fnt/x_fontsource-{pk}-*/package/files/*-400-normal.woff2')):
        t = TTFont(f); cm = set(t.getBestCmap()) & need - have
        if not cm: continue
        o = subset.Options(); o.layout_features = []; o.hinting = False; o.drop_tables += ['GSUB', 'GPOS', 'GDEF', 'vhea', 'vmtx', 'VORG', 'BASE', 'DSIG']; s = subset.Subsetter(o); s.populate(unicodes=cm); s.subset(t); t.flavor = None; p = f'/tmp/fnt/cut/{out}_{len(parts)}.ttf'; t.save(p); parts.append(p); have |= cm
    m = merge.Merger().merge(parts); m.flavor = 'woff2'; m.save(f'{AS}/{out}.woff2'); print(out, len(have), 'of', len(need), os.path.getsize(f'{AS}/{out}.woff2')//1024, 'KB', 'missing:', ''.join(chr(c) for c in sorted(need-have))[:200])
cut('lxgw-marker-gothic', 'marker'); cut('iansui', 'hand')
