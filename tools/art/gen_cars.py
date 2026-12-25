"""Every frame of every convertible.  python gen_cars.py [ids...] [--what=race,turn,crew]
race: the game's own camera, the car empty, round all the way; turn: the garage's camera with the two aboard; crew: the two alone."""
from cars import *
from crew import *
import json, crew
YAWS = [0, 8, 16, 27, 38, 50, 68, 90, 112, 135, 158, 180, -158, -135, -112, -90, -68, -50, -38, -27, -16, -8]
CREWY = {0: 1, 8: 1, 16: 1, -8: 1, -16: 1}
POSES = [('idle', 0), ('idle', 1), ('idle', 2), ('fist', 0), ('fist', 1), ('wave', 0), ('wave', 2), ('thumb', 0), ('vee', 1), ('vee', 2), ('goal', 1), ('goal', 2), ('scared', 0)]
RW, RH_, RX, RY = 440, 212, 220, 150      # the race frame: the car's middle on the ground at (RX, RY)
TW, TH_, TX, TY, TF, TD, TZ = 480, 200, 240, 176, 560., 7.5, 1.35
def points(P, yaw, foc, d, z, x0, y0):
    a = yaw*D2R; out = []
    for x, y, h in P:
        X = x*math.cos(a)-y*math.sin(a); Y = x*math.sin(a)+y*math.cos(a); k = foc/(Y+d); out.append([round(x0+X*k, 1), round(y0-z*foc/d+(z-h)*k, 1)])
    return out
def camset(kind):
    if kind == 'race': return cam_persp((0, -6.0, 1.9), RW, RH_, FOC, RX, RY-1.9*FOC/6.0)
    return cam_persp((0, -TD, TZ), TW, TH_, TF, TX, TY-TZ*TF/TD)
def run(id, what):
    d = f'{OUT}/cars/{id}'; os.makedirs(d, exist_ok=True); t0 = time.time(); meta = json.load(open(d+'/meta.json')) if os.path.exists(d+'/meta.json') else {}
    if 'race' in what:
        reset(samples=8); daylight(); S, M = CARS[id](); rec = dict(REC); seat_at = SEAT[id] = LASTSEAT[0]; root = bake(); camset('race'); meta['seat'] = seat_at; meta['race'] = []
        for i, y in enumerate(YAWS):
            root.rotation_euler = (0, 0, y*D2R); bpy.context.view_layer.update(); render(f'{d}/race_{i}.png', RW, RH_, ss=3)
            sx, sy, sz = seat_at; fr = 6.0+(sy*math.cos(y*D2R))-.12     # whatever is nearer than the backs of their heads is in front of them
            render_id(f'{d}/raceid_{i}.png', RW, RH_, front=fr)
            pl = rec['plate']; q = []
            if pl: x, py, pz, w, h = pl; q = points([(x-w/2, py, pz+h/2), (x+w/2, py, pz+h/2), (x+w/2, py, pz-h/2), (x-w/2, py, pz-h/2)], y, FOC, 6.0, 1.9, RX, RY)
            wh = points([(sg*S['tr'], S['yr'], 0) for sg in (-1, 1)]+[(sg*S['tf'], S['yf'], 0) for sg in (-1, 1)], y, FOC, 6.0, 1.9, RX, RY)
            meta['race'].append(dict(yaw=y, pipes=points(rec['pipes'], y, FOC, 6.0, 1.9, RX, RY), plate=q, wheels=wh))
        json.dump(meta, open(d+'/meta.json', 'w'))
    if 'crew' in what:
        sx, sy, sz = meta['seat']; meta['crew'] = []
        reset(samples=10); clear_objs(); daylight(); camset('race')
        jobs = [(y, p, ph) for y in YAWS for (p, ph) in (POSES if y in CREWY else POSES[:3] if abs(y) <= 50 else POSES[:1])]
        lights = {o.name for o in bpy.data.objects}; last = None
        for i, (y, p, ph) in enumerate(jobs):
            if (p, ph) != last or True:
                clear_objs(keep=lights); seated(id, (sx, sy, sz), p, ph); root = bake(); last = (p, ph)
            root.rotation_euler = (0, 0, y*D2R); render(f'{d}/crew_{i}.png', RW, RH_, ss=3); meta['crew'].append([y, p, ph])
        json.dump(meta, open(d+'/meta.json', 'w'))
    if 'turn' in what:
        reset(samples=8); daylight(az=-30, el=48); S, M = CARS[id](); seated(id, meta['seat'], 'idle', 0, wind=.0); root = bake(); camset('turn'); meta['turn'] = []
        for i in range(24):
            y = i*15; root.rotation_euler = (0, 0, y*D2R); render(f'{d}/turn_{i}.png', TW, TH_, ss=3); render_id(f'{d}/turnid_{i}.png', TW, TH_)
            pl = REC['plate']; q = []
            if pl: x, py, pz, w, h = pl; q = points([(x-w/2, py, pz+h/2), (x+w/2, py, pz+h/2), (x+w/2, py, pz-h/2), (x-w/2, py, pz-h/2)], y, TF, TD, TZ, TX, TY)
            meta['turn'].append(dict(yaw=y, plate=q))
        json.dump(meta, open(d+'/meta.json', 'w'))
    print('DONE', id, round(time.time()-t0), flush=True)
if __name__ == '__main__':
    ids = [a for a in sys.argv[1:] if not a.startswith('--')] or list(CARS); what = next((a[7:].split(',') for a in sys.argv if a.startswith('--what=')), ['race', 'crew', 'turn'])
    for id in ids: run(id, what)
