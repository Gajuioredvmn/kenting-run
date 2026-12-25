"""python ink_traffic.py ids... : the pages of the other vehicles -> art/ink/traffic/"""
import sys, os; os.environ['INK'] = '1'
import traffic, inkpass, artlib
def render(path, W, H, ss=3, samples=None): inkpass.passes(artlib.sc, path[:-4], W, H)
traffic.render = render; traffic.render_id = lambda path, W, H, front=None, ss=1: artlib.render_id(path, W, H, front, 2)
d = '/home/claude/kr/art/ink/traffic'; os.makedirs(d, exist_ok=True); part, parts = map(int, sys.argv[1].split('/'))
for i, id in enumerate(sorted(traffic.V)):
    if i % parts == part and not os.path.exists(f'{d}/{id}.json'): traffic.render_vehicle(id, d)
print('ALLDONE')
