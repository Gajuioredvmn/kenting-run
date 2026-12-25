"""Cuts the open fonts down to the characters the game uses.  python fonts.py"""
import re, glob, subprocess, os, sys
R = '/home/claude/kr'; txt = ''.join(open(f, encoding='utf-8').read() for f in glob.glob(R+'/src/js/*.js')+glob.glob(R+'/src/*.html')); ch = sorted(set(c for c in txt if ord(c) > 0x2000)|set(chr(i) for i in range(32, 127))|set('，。！？：；「」『』、・…—～％＋－×÷→←↑↓↖↗★☆●○◎△▽◆◇■□')); open('/tmp/chars.txt', 'w', encoding='utf-8').write(''.join(ch)); os.makedirs(R+'/assets', exist_ok=True)
for src, out in (('tc_black.ttf', 'sign'), ('Cubic_11.ttf', 'pixel'), ('jf-openhuninn-2.1.ttf', 'round')):
    subprocess.run([sys.executable, '-m', 'fontTools.subset', f'{R}/art/fonts/{src}', '--text-file=/tmp/chars.txt', f'--output-file={R}/assets/{out}.woff2', '--flavor=woff2', '--layout-features=*', '--no-hinting'], check=True); print(out, os.path.getsize(f'{R}/assets/{out}.woff2')//1024, 'KB')
