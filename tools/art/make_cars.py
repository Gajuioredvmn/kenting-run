"""make_cars.py ids... [--what=race,crew,turn] [--force] : models, pages, paint -> art/v3/<id>/*.npz (picture, mask, where it goes) and meta.json
The race pictures are taken from lower down and farther off than the game's own eye, as the arcade's artists did: more tail, more tyre, less roof."""
import os, sys, json, time; import numpy as np, cv2
import fleet, crew2, artlib, carpages, paintcar; from artlib import *
OUT3 = '/home/claude/kr/art/v3'
YAWS = [0, 8, 16, 27, 38, 50, 68, 90, 112, 135, 158, 180, -158, -135, -112, -90, -68, -50, -38, -27, -16, -8]
NEAR = (0, 8, 16, 27, -8, -16, -27)
POSES = [('idle', 0), ('idle', 1), ('idle', 2), ('fist', 0), ('fist', 1), ('wave', 0), ('wave', 2), ('thumb', 0), ('vee', 1), ('vee', 2), ('goal', 1), ('goal', 2), ('scared', 0)]
CD, CZ, CF = 8.0, 1.62, 560.0; RW, RH_, RX, RY = 500, 250, 250, 160          # race: the car's middle stands at (RX, RY)
TW, TH_, TX, TY, TF, TD, TZ = 500, 220, 250, 186, 560., 7.5, 1.35            # the garage's turntable
def cam(kind): cam_persp((0, -CD, CZ), RW, RH_, CF, RX, RY-CZ*CF/CD) if kind == 'race' else cam_persp((0, -TD, TZ), TW, TH_, TF, TX, TY-TZ*TF/TD); return (CF, RX, RY-CZ*CF/CD) if kind == 'race' else (TF, TX, TY-TZ*TF/TD)
def at(P, yaw, kind='race'):
    f, d, z, x0, y0 = (CF, CD, CZ, RX, RY) if kind == 'race' else (TF, TD, TZ, TX, TY); a = yaw*D2R; out = []
    for x, y, h in P: X = x*math.cos(a)-y*math.sin(a); Y = x*math.sin(a)+y*math.cos(a); k = f/(Y+d); out.append([round(x0+X*k, 1), round(y0-z*f/d+(z-h)*k, 1)])
    return out
def box_of(root, yaw, kind):
    W, H = (RW, RH_) if kind == 'race' else (TW, TH_); n = len(root.data.vertices); v = np.empty(n*3, np.float32); root.data.vertices.foreach_get('co', v); v = v.reshape(n, 3); f, d, z, x0, y0 = (CF, CD, CZ, RX, RY) if kind == 'race' else (TF, TD, TZ, TX, TY); a = yaw*D2R
    X = v[:, 0]*math.cos(a)-v[:, 1]*math.sin(a); Y = v[:, 0]*math.sin(a)+v[:, 1]*math.cos(a); k = f/(Y+d); u = x0+X*k; w = y0-z*f/d+(z-v[:, 2])*k; m = 2; return max(0, (u.min()-m)/W), min(1, (u.max()+m)/W), max(0, 1-(w.max()+m)/H), min(1, 1-(w.min()-m)/H)
def take(root, yaw, kind, out, seed):
    carpages.SS = int(out*2); root.rotation_euler = (0, 0, yaw*D2R); c = cam(kind); bpy.context.view_layer.update(); W, H = (RW, RH_) if kind == 'race' else (TW, TH_)
    P = carpages.pages(artlib.sc, W, H, box_of(root, yaw, kind), 6); r = paintcar.paint(P, c, seed=seed, out=out)
    for o in list(bpy.data.objects):
        if o.type == 'CAMERA': bpy.data.objects.remove(o, do_unlink=True)
    return r
def save(f, o, ms, org, out): np.savez_compressed(f, im=(np.clip(o, 0, 1)*255+.5).astype(np.uint8), ms=(ms*255+.5).astype(np.uint8), org=np.array(org), out=out)
def run(id, what, force):
    d = f'{OUT3}/{id}'; os.makedirs(d, exist_ok=True); t0 = time.time(); mf = f'{d}/meta.json'; meta = json.load(open(mf)) if os.path.exists(mf) else {}; need = lambda f: force or not os.path.exists(f); seed = 11+sum(map(ord, id)) % 50
    zc = {}
    if 'crew' in what or 'race' in what:
        reset(samples=6); daylight(); S, M = fleet.FLEET[id](); rec = dict(fleet.REC); seat = fleet.LASTSEAT[0]; car = bake(); car.name = 'car'; car.hide_render = True; rig = S.get('rec', 12)
        jobs = [(y, p, ph) for y in YAWS for (p, ph) in (POSES if y in NEAR else POSES[:3] if abs(y) <= 50 else POSES[:1]+POSES[-1:])]; meta['crew'] = [list(j) for j in jobs]; order = {}
        for i, (y, p, ph) in enumerate(jobs): order.setdefault((p, ph), []).append((i, y))
        for (p, ph), L in order.items():
            if not any(need(f'{d}/crew_{i}.npz') for i, y in L) and not ((p, ph) == ('idle', 0) and any(need(f'{d}/race_{YAWS.index(y)}.npz') for i, y in L)): continue
            keepn = {'car'} | {o.name for o in bpy.data.objects if o.type == 'LIGHT'}; clear_objs(keep=keepn); crew2.seated(id, seat, p, ph)
            root = bake_crew(keepn)
            for i, y in L:
                out = 3 if abs(y) <= 50 else 2; o, ms, zs, org = take(root, y, 'race', out, seed+5)
                if (p, ph) == ('idle', 0): zc[y] = (zs, org, out)
                save(f'{d}/crew_{i}.npz', o, ms, org, out)
            bpy.data.objects.remove(root, do_unlink=True)
    if 'race' in what:
        car = bpy.data.objects['car']; car.hide_render = False; meta['race'] = []
        for i, y in enumerate(YAWS):
            f = f'{d}/race_{i}.npz'; out = 3 if abs(y) <= 50 else 2
            if need(f):
                o, ms, zs, org = take(car, y, 'race', out, seed); h, w = zs.shape
                if y in zc:      # what stands nearer than the two of them is drawn again over them
                    zk, ok, _ = zc[y]; Z = np.full((h, w), 99, np.float32); y0, x0 = ok[1]-org[1], ok[0]-org[0]; hh, ww = zk.shape; ys0, xs0 = max(0, y0), max(0, x0); ys1, xs1 = min(h, y0+hh), min(w, x0+ww)
                    if ys1 > ys0 and xs1 > xs0: Z[ys0:ys1, xs0:xs1] = zk[ys0-y0:ys1-y0, xs0-x0:xs1-x0]
                    has = Z < 90; _, lb = cv2.distanceTransformWithLabels((~has).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); lz = np.zeros(lb.max()+1, np.float32); lz[lb[has]] = Z[has]; zz = lz[lb]; fr = (zs < zz-.02) & (zs < 90); fr = cv2.medianBlur(fr.astype(np.uint8), 5) > 0; ms = ms.copy(); ms[..., 1] = np.where(fr, ms[..., 1]+.5, ms[..., 1])
                save(f, o, ms, org, out)
            pl = rec['plate']; q = []
            if pl: x, py, pz, w, h = pl; q = at([(x-w/2, py, pz+h/2), (x+w/2, py, pz+h/2), (x+w/2, py, pz-h/2), (x-w/2, py, pz-h/2)], y)
            meta['race'].append(dict(yaw=y, pipes=at(rec['pipes'], y), plate=q, wheels=at([(sg*S['tr'], S['yr'], 0) for sg in (-1, 1)]+[(sg*S['tf'], S['yf'], 0) for sg in (-1, 1)], y)))
        meta['ax'], meta['ay'] = RX, RY; json.dump(meta, open(mf, 'w'))
    if 'turn' in what:
        reset(samples=6); daylight(); S, M = fleet.FLEET[id](); rec = dict(fleet.REC); crew2.seated(id, fleet.LASTSEAT[0], 'idle', 0, 1.0); root = bake(); meta['turn'] = []
        for i in range(24):
            y = i*15; f = f'{d}/turn_{i}.npz'
            if need(f): o, ms, zs, org = take(root, y, 'turn', 2.5, seed); save(f, o, ms, org, 2.5)
            pl = rec['plate']; q = []
            if pl: x, py, pz, w, h = pl; q = at([(x-w/2, py, pz+h/2), (x+w/2, py, pz+h/2), (x+w/2, py, pz-h/2), (x-w/2, py, pz-h/2)], y, 'turn')
            meta['turn'].append(dict(yaw=y, plate=q))
        meta['tx'], meta['ty'], meta['tw'], meta['th'] = TX, TY, TW, TH_; json.dump(meta, open(mf, 'w'))
    print('DONE', id, round(time.time()-t0), flush=True)
def bake_crew(keepn):
    """join only what is not the car or a light"""
    car = bpy.data.objects['car']; me = car.data; me.use_fake_user = True; bpy.data.objects.remove(car, do_unlink=True); root = bake(); root.name = 'crew'; car = link(bpy.data.objects.new('car', me)); car.hide_render = True; return root
if __name__ == '__main__':
    ids = [a for a in sys.argv[1:] if not a.startswith('--')] or list(fleet.FLEET); what = next((a[7:].split(',') for a in sys.argv if a.startswith('--what=')), ['race', 'crew', 'turn'])
    for id in ids: run(id, what, '--force' in sys.argv)
