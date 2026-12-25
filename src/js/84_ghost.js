// ===================== the ghost: your best run on a route, replayed as a see-through car =====================
const GHOST = {
  rec: [], recT: 0, play: null, car: null, spr: null, p: null, s: 0, x: 0, on: false, name: '', avatar: null, avatarKind: 'face', fx: null, wasAhead: false,
  // a sample every 0.1 s: which piece, how far along it, where across it
  record(dt) {
    if (G.mode !== 'play' || RACE.state !== 'run') return;
    GHOST.recT += dt; if (GHOST.recT < 0.1) return; GHOST.recT -= 0.1;
    GHOST.rec.push([ROUTE.pieces.indexOf(PC.piece), Math.round(PC.s * 10) / 10, Math.round(PC.x * 100) / 100]);
  },
  save(key) { SAVE.save('ghost:' + key, { car: CARS[RACE.carIdx].id, d: GHOST.rec, name: SET.name || '', avatar: SET.avatar || '', avatarKind: SET.avatarKind || 'face' }); SAVE.save('ghost:last', key); },
  // the fastest finished run we have, to race against from the start
  load() {
    const rec = SAVE.load('records', { routes: {} }); let best = null, bk = null;
    for (const k in rec.routes) if (!best || rec.routes[k].t < best.t) { best = rec.routes[k]; bk = k; }
    const g = bk && SAVE.load('ghost:' + bk, null);
    GHOST.play = g && g.d && g.d.length > 10 ? g : null; GHOST.on = !!GHOST.play;
    if (GHOST.on) { const c = CARS.find((q) => q.id === g.car) || CARS[0]; GHOST.car = c; carArt(c.id); GHOST.name = g.name || SET.name || ''; GHOST.avatarKind = g.avatarKind || SET.avatarKind || 'face'; GHOST.avatar = null; GHOST.fx = null; GHOST.wasAhead = false; avatarDecode(g.avatar || SET.avatar, (im) => { GHOST.avatar = im; }); }
  },
  // where the ghost is RACE.elapsed seconds in; it drops out when its route parts from ours
  update() {
    if (!GHOST.on || G.mode !== 'play') { GHOST.p = null; return; }
    const d = GHOST.play.d, f = RACE.elapsed * 10, i = Math.floor(f);
    if (i >= d.length - 1) { GHOST.p = null; return; }
    const a = d[i], b = d[i + 1], t = f - i, p = ROUTE.pieces[a[0]];
    if (!p) { GHOST.p = null; return; }
    if (a[0] === b[0]) { GHOST.p = p; GHOST.s = lerp(a[1], b[1], t); GHOST.x = lerp(a[2], b[2], t); } else { GHOST.p = p; GHOST.s = a[1]; GHOST.x = a[2]; }
    // the moment we go past it, its portrait gasps (while it is still beside us, in the picture); when it goes past us it grins
    const ahead = GHOST.p === PC.piece ? GHOST.s > PC.s + 10 : (GHOST.p === PC.piece.next || PC.piece.children.includes(GHOST.p));
    if (!ahead && GHOST.wasAhead && RACE.elapsed > 2 && GHOST.p === PC.piece) { badgeSurprise(GHOST, 'gasp'); sfxPass(clamp((PC.v - 20) / 25, 0.5, 1), clamp((GHOST.x - PC.x) / 4, -1, 1)); }
    if (ahead && !GHOST.wasAhead && RACE.elapsed > 2 && GHOST.p === PC.piece) { badgeSurprise(GHOST, 'gasp'); sfxPass(0.7, clamp((GHOST.x - PC.x) / 4, -1, 1)); }
    GHOST.wasAhead = ahead;
    if (GHOST.fx) { GHOST.fx.t += 1 / 60; if (GHOST.fx.t > GHOST.fx.dur) GHOST.fx = null; }
    // only while it is on a piece we can see from here
    if (GHOST.p !== PC.piece && GHOST.p !== PC.piece.next && !PC.piece.children.includes(GHOST.p) && GHOST.p !== PC.piece.parent) GHOST.p = null;
  },
};
// your best run, see-through, with its portrait over the roof
function drawGhost() { if (!GHOST.car) return; const v = drawOther(GHOST.car.id, null, GHOST.p, GHOST.s, GHOST.x, { ghost: true, ph: Math.floor(G.t * 8) % 3 }); if (v) drawBadge(v.x, v.y - 1.5 * v.k, v.k, GHOST.name || 'GHOST', GHOST.avatar || AVATAR.me, GHOST.fx); }
