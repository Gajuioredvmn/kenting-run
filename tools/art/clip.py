"""do hands or arms run through heads, hats, screens?  tests every limb of the two against everything of the other and against their own head"""
import crew2, fleet, artlib, sys; from artlib import *; from mathutils.bvhtree import BVHTree
def tree(o, dg):
    e = o.evaluated_get(dg); me = e.to_mesh(); t = BVHTree.FromPolygons([o.matrix_world @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons]); e.to_mesh_clear(); return t
for id in (sys.argv[1].split(',') if len(sys.argv) > 1 else fleet.FLEET):
    reset(4); S, M = fleet.FLEET[id](); seat = fleet.LASTSEAT[0]; car = set(o.name for o in bpy.data.objects); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    solid = {o.name: tree(o, dg) for o in bpy.data.objects if o.type in ('MESH', 'CURVE') and not o.hide_render and o.name.split('.')[0] in ('pillar', 'header', 'hoop', 'shell', 'hr', 'fair', 'cool', 'cooll', 'c1', 'c2', 'hamp', 'lid', 'roll', 'board', 'whale', 'xb', 'pb', 'ph', 'swr', 'wing', 'prism', 'par', 'rvm', 'dash', 'back', 'defl', 'soft')}; bad = {}
    for pose, ph in (('idle', 0), ('idle', 1), ('idle', 2), ('fist', 0), ('fist', 1), ('wave', 0), ('wave', 2), ('thumb', 0), ('vee', 1), ('vee', 2), ('goal', 1), ('goal', 2), ('scared', 0)):
        for i in (0, 1):
            for o in list(bpy.data.objects):
                if o.name not in car: bpy.data.objects.remove(o, do_unlink=True)
        P = []
        for i in (0, 1):
            b4 = set(o.name for o in bpy.data.objects); crew2.seated(id, seat, pose, ph, who=(i,)); P.append([o for o in bpy.data.objects if o.name not in b4 and o.type in ('MESH', 'CURVE')])
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); T = [{o.name: tree(o, dg) for o in q} for q in P]; b = lambda n: n.split('.')[0]; HAND = ('limb', 'hd', 'kn', 'el'); HEAD = ('skull', 'jaw', 'hs', 'lock', 'sun', 'hm', 'pc', 'ph', 'pt', 'flat', 'curl', 'bun', 'eye')
        for i in (0, 1):
            for n, t in T[i].items():
                if b(n) in HAND:
                    for m, u in T[i].items():
                        if b(m) in HEAD and t.overlap(u): bad.setdefault((pose, ph, i, 'own '+b(m)), set()).add(b(n))
                for m, u in T[1-i].items():
                    if (b(n) in HAND or b(n) in HEAD) and t.overlap(u): bad.setdefault((pose, ph, i, 'other '+b(m)), set()).add(b(n))
                for m, u in solid.items():
                    if b(n) not in ('torso', 'limb', 'hd') and b(m) in ('hr', 'pillar', 'header', 'hoop', 'rvm', 'cool', 'cooll', 'c1', 'c2', 'hamp', 'lid', 'roll', 'board', 'wing', 'fair', 'par', 'pb', 'ph') and t.overlap(u): bad.setdefault((pose, ph, i, 'car '+b(m)), set()).add(b(n))
    print(id, 'OK' if not bad else '', flush=True); [print('   ', k, sorted(v)) for k, v in bad.items()]
