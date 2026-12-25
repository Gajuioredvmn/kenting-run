// ===================== tags: the set pieces along the route =====================
// Every handler gets the decorator D and the section's s range, and places sprites, building fronts, rails and wires.
function every(s0, s1, step, jitter, r, fn) { for (let s = s0 + step * 0.5; s < s1; s += step) fn(s + (jitter ? r.range(-jitter, jitter) : 0)); }
// a continuous row of townhouses (透天厝), each one a card standing square to the road the way arcade scenery does
// (a perspective-mapped facade shears its signboards into parallelograms; a card keeps them upright), with alleys,
// pavement scooters and the odd convenience store; the row is solid to the car, like a wall
function houseRow(D, s0, s1, sg, off, opts) {
  const r = D.rnd, o = opts || {}; let s = s0 + r.range(0, 3), prevH = 0, fresh = true; const facs = VARS.t_fac;
  while (s < s1 - 4) {
    if (r() < 0.055) { s += r.range(2.5, 5); fresh = true; prevH = 0; continue; }       // an alley
    if (!o.kind && !o.noStore && r() < 0.05 && s < s1 - 11) { const T = SPR.t_store; if (T) { D.along('t_store', s, s + 10, sg, off + 0.6, 0.14, 0.14 + T.up, { cut: 3.4, lit: sg < 0 ? 0.66 : 1.05, glow: 0.8 }); D.across(pickVar('t_side', r), s, sg, off + 0.6, off + 9, 0, T.up, { lit: 0.9, v0: 1 - T.up / 17 }); (D.p.shade = D.p.shade || []).push([s, s + 10, sg, off, T.up]); D.collide(s + 5, D.lat(s + 5, sg, off + 4), 3.6, 5.2, 'wall'); D.spr('scooters', s + 4, D.lat(s + 4, sg, off - 0.9), { collide: false }); s += 10; prevH = T.up - 3.3; fresh = false; continue; } }
    const w = o.kind ? 6 : r.pick([4.8, 5.0, 5.2, 5.4]);
    prevH = townHouse(D, s, w, sg, off, { end: fresh, prevH, kind: o.kind, vs: o.vsigns ? 0.9 : 0.5 }); fresh = false;
    D.collide(s + w / 2, D.lat(s + w / 2, sg, off + 4), 4, w / 2 + 0.3, 'wall');
    if (r() < 0.4) D.spr('scooters', s + w / 2, D.lat(s + w / 2, sg, off - 0.9), { collide: false });
    if (r() < 0.5) D.spr('walkers', s + r.range(0, w), D.lat(s, sg, off - r.range(0.6, 1.6)), { collide: false });
    s += w;
  }
}
// tall buildings set back behind the street front
function towerRow(D, s0, s1, sg, off0, off1, n) {
  const r = D.rnd;
  for (let i = 0; i < n; i++) { const s = r.range(s0, s1 - 30), off = r.range(off0, off1), w = r.range(18, 26), h = r.range(34, 78); D.wall(s, s + w, sg, off, r.range(16, 22), h, pickVar('t_tower', r), { collide: false, glow: 0.3 }); }
}
function lampRow(D, s0, s1, sg, off, step, kind) {
  every(s0, s1, step || 36, 0, D.rnd, (s) => D.spr(kind || 'lamp1', s, D.lat(s, sg, off == null ? 0.7 : off), { flip: sg > 0, sway: 0 }));
}
// a brown sight sign naming what is coming, on the side it stands; once per piece
function sightSign(D, s, sg, id) {
  const nm = 'sight_' + id; if (!SPR[nm] || (D.sec && D.sec.diverge)) return;
  D.p._signs = D.p._signs || new Set(); if (D.p._signs.has(id)) return; D.p._signs.add(id);
  if (s < 10 || s > D.p.L - 10) return;
  (D.p.sights = D.p.sights || []).push({ id, s, done: false });
  D.spr(nm, s, D.lat(s, sg, 1.0 + SPR[nm].ww / 2), { flip: false, collide: false, landmark: true });
}
// a wide picture hung over the road, centred on it (a deck, a tunnel ring)
function overRoad(D, name, s, y, o) { const S = SPR[name] || SPR[pickVar(name, D.rnd)]; if (!S) { (Deco.missing = Deco.missing || {})[name] = 1; return; } const i = Math.round(s / DS), p = D.p, cx = (p.outerL(i) + p.outerR(i)) / 2; D.spr(S.name, s, cx, Object.assign({ y: y || 0, flip: false, collide: false, onroad: true, shadow: false, landmark: true }, o || {})); }
// a picture stretched across the road from edge to edge, standing square to it
function across(D, name, s, pad, y0, y1, o) { const l = D.lat(s, -1, pad), r = D.lat(s, 1, pad); D.face(name, [s, l, y1], [s, r, y1], [s, r, y0], [s, l, y0], Object.assign({ landmark: true }, o || {})); }
// paint on the road: a picture from the signs page laid flat, w wide and l long, x metres from the middle
Deco.prototype.flat = function (name, s, x, w, l, o) { if (!SPR[name] || s < 2 || s + l > this.p.L - 2) return; this.face(name, [s + l, x - w / 2, 0.012], [s + l, x + w / 2, 0.012], [s, x + w / 2, 0.012], [s, x - w / 2, 0.012], Object.assign({ landmark: true, lit: 1 }, o || {})); };
// a word painted in every lane, read from the bottom up as you come to it
Deco.prototype.word = function (word, s, only) { const p = this.p, i = clamp(Math.round(s / DS), 0, p.N - 1), sec = p.secs[p.SEC[i]]; if (sec.track || sec.fork || s < 10) return; const n = Math.max(1, Math.round(2 * p.W[i] / LANE)); for (let k = 0; k < n; k++) { if (only != null && k !== only) continue; const x = -p.W[i] + LANE * (k + 0.5); [...word].forEach((ch, j) => this.flat('w_' + ch, s + j * 6.4, x, 2.0, 5.2)); } };
// an arch over the road for the start, checkpoints and the goal: two pillars and a banner across
function gateArch(D, s, k) {
  const p = D.p, i = Math.round(s / DS), xl = p.outerL(i) - 1.4, xr = p.outerR(i) + 1.4;
  D.spr('pillar#' + k, s, xl, { flip: false, collide: true, onroad: true, landmark: true }); D.spr('pillar#' + k, s, xr, { flip: true, collide: true, onroad: true, landmark: true });
  across(D, 'banner#' + k, s, 1.0, 7.1, 9.2, { glow: 0.5 });
  { const n = Math.max(2, Math.round((p.outerR(i) - p.outerL(i)) / 4)), w = (p.outerR(i) - p.outerL(i)) / n; for (let q = 0; q < n; q++) D.flat('w_check', s - 1, p.outerL(i) + w * (q + 0.5), w, 2.4); }
  for (const sg of [-1, 1]) {
    for (let q = 0; q < 5; q++) D.spr('flag', s - 8 - q * 8, D.lat(s, sg, 1.1), { collide: true, flip: false });
    for (let q = 0; q < 5; q++) D.spr('crowd', s - 3 - q * 7, D.lat(s, sg, 2.6 + D.rnd.range(0, 1.2)), { collide: false });
  }
}
// where on piece p a world point lies: the s of the nearest centreline sample and the signed lateral offset
function worldToRoad(p, wx, wz) {
  let best = 1e18, bi = 0;
  for (let i = 0; i < p.N; i += 2) { const dx = wx - p.X[i], dz = wz - p.Z[i], d = dx * dx + dz * dz; if (d < best) { best = d; bi = i; } }
  const h = p.H[bi], dx = wx - p.X[bi], dz = wz - p.Z[bi];
  return { s: bi * DS, x: dx * Math.cos(h) + dz * Math.sin(h) };
}
const TAGS = {
  // ---------------- 高雄港 ----------------
  start(D, s0) {
    const s = s0 + 70;
    gateArch(D, s, 0);
    D.p.startS = s + 12; // the cars line up just past the arch
    for (const sg of [-1, 1]) for (let k = 0; k < 8; k++) D.spr('crowd', s + 6 + k * 10, D.lat(s, sg, 2.6), { collide: false });
  },
  qilou(D, s0, s1) { TAGS.boulevard(D, s0, s1); },
  kerbtrees(D, s0, s1) { every(s0, s1, 13, 2, D.rnd, (s) => D.spr('palm', s + 8, D.lat(s + 8, -1, 1.5), { scale: 0.85 })); },
  palmgroup(D, s0, s1, sec) {
    // palms in twos and threes right by the road, where the side allows
    every(s0, s1, 16, 4, D.rnd, (s) => { const sg = D.rnd() < 0.5 ? -1 : 1, t = sg > 0 ? sec.R : sec.L; if (t === 'water' || t === 'harbor' || t === 'city' || t === 'slope' || t === 'shore' || t === 'bay') return; const n = D.rnd.int(2, 3); for (let k = 0; k < n; k++) D.spr('palm', s + k * 4 + D.rnd.range(-1, 1), D.lat(s, sg, 1.8 + k * 1.4 + D.rnd.range(0, 1)), { scale: D.rnd.range(0.85, 1.1) }); });
  },
  mangogroup(D, s0, s1, sec) { every(s0, s1, 40, 10, D.rnd, (s) => { const sg = D.rnd() < 0.5 ? -1 : 1, t = sg > 0 ? sec.R : sec.L; if (t === 'slope' || t === 'shore' || t === 'bay' || t === 'water') return; const n = D.rnd.int(3, 5); for (let k = 0; k < n; k++) D.spr('mango', s + D.rnd.range(-8, 8), D.lat(s, sg, D.rnd.range(4, 14)), { scale: D.rnd.range(0.9, 1.2), collide: false }); }); },
  coastplants(D, s0, s1, sec) { every(s0, s1, 9, 3, D.rnd, (s) => { if (sec.R !== 'cliff') return; D.spr(D.rnd() < 0.6 ? 'pandanus' : 'bush', s, D.lat(s, 1, D.rnd.range(1.2, 3)), { scale: D.rnd.range(0.8, 1.2), collide: false }); }); },
  bathers() { },
  boulevard(D, s0, s1) {
    // the shops right behind a wide pavement: palms by the kerb, planters of bougainvillea, people, signs hung out over the walk
    houseRow(D, s0, s1, -1, 3.8, { vsigns: true });
    every(s0, s1, 5, 1, D.rnd, (s) => { if (D.rnd() < 0.8) D.spr('planter', s + 2.5, D.lat(s, -1, 2.6), { flip: D.rnd() < 0.5 }); });
    every(s0, s1, 6, 2, D.rnd, (s) => D.spr(D.rnd() < 0.8 ? 'walkers' : 'crowd', s, D.lat(s, -1, D.rnd.range(2.2, 4.2)), { collide: false, flip: D.rnd() < 0.5 }));
    every(s0, s1, 26, 8, D.rnd, (s) => D.spr('umbrella', s, D.lat(s, -1, 3.6), { collide: false }));
    every(s0, s1, 40, 10, D.rnd, (s) => D.spr('scooters', s, D.lat(s, -1, 2.4), { collide: false }));
  },
  promenade(D, s0, s1) {
    // the harbour walk: tall lamps leaning over the road, a railing along the water, people strolling
    every(s0, s1, 32, 0, D.rnd, (s) => D.spr('lampC', s, D.lat(s, 1, 0.9), { flip: false, sway: 0 }));
    D.rail(s0, s1, 1, 9.2, 'balustrade');
    every(s0, s1, 12, 4, D.rnd, (s) => D.spr(D.rnd() < 0.7 ? 'walkers' : 'planter', s, D.lat(s, 1, D.rnd.range(3, 6.5)), { collide: false, flip: D.rnd() < 0.5 }));
    every(s0, s1, 9, 2, D.rnd, (s) => D.spr(D.rnd() < 0.5 ? 'bougain' : 'planter', s, D.lat(s, 1, 2.2), { collide: false, flip: D.rnd() < 0.5 }));
    every(s0, s1, 14, 3, D.rnd, (s) => D.spr('palm', s, D.lat(s, 1, 6.6), { scale: 0.9, collide: false }));
  },
  royalpalm(D, s0, s1) { every(s0, s1, 16, 0, D.rnd, (s) => { D.spr('royal', s, D.lat(s, -1, 2.2), { collide: true }); D.spr('royal', s + 8, D.lat(s + 8, 1, 1.4)); }); },
  citytower(D, s0, s1, sec) {
    const rail = (sec && sec.tags || D.p.sec(s0 + 2).tags).includes('lightrail');
    towerRow(D, s0, s1, -1, rail ? 40 : 30, 120, Math.round((s1 - s0) / 45));
    houseRow(D, s0, s1, -1, rail ? 17 : 7.5, { vsigns: true });
  },
  townhouse(D, s0, s1, sec) { for (const sg of [-1, 1]) { const t = sg > 0 ? sec.R : sec.L; if (t === 'city' || t === 'town') houseRow(D, s0, s1, sg, t === 'city' ? 7.5 : 4.8); } },
  scooterstore(D, s0, s1) { every(s0, s1, 25, 4, D.rnd, (s) => D.spr('scooters', s, D.lat(s, -1, 1.8), { collide: false })); },
  lamps(D, s0, s1, sec) { lampRow(D, s0, s1, 1, 0.7, 34, 'lamp1'); lampRow(D, s0 + 17, s1, -1, 0.7, 34, 'lamp1'); },
  lightrail(D, s0, s1) {
    // Kaohsiung's light rail: two tracks on a strip of lawn between the pavement and the buildings, no overhead wires
    D.strip('w_lawntrack', s0, s1, -1, 7.5, 15.5);
    D.p.anim.push({ kind: 'tram', s0, s1, sg: -1, off: 11.9 });
    // a level crossing in the middle: the tracks turn across the road, lights and bells, the tram comes through
    const xs = Math.round((s0 + s1) / 2 / DS) * DS;
    for (const sg of [-1, 1]) { D.spr('xinglight', xs - 9, D.lat(xs - 9, sg, 0.6), { flip: sg > 0, collide: false, sway: 0 }); }
    sightSign(D, xs - 150, 1, 'lrtxing');
    tramCrossing(D.p, xs); (D.p.xings = D.p.xings || []).push(xs);
  },
  tower85(D) {
    // the 85 Sky Tower stands ahead and to the left as you leave the start
    const q = worldToRoad(D.p, -150, -1020);
    D.spr('sky85', q.s, q.x, { flip: false, collide: false });
  },
  cranes(D, s0, s1) {
    // ship-to-shore gantry cranes on the container quay across the water, booms raised; a railing along our side of the water
    every(s0, s1, 54, 10, D.rnd, (s) => D.spr('crane', s, D.lat(s, 1, D.rnd.range(146, 152)), { flip: false, collide: false }));
  },
  ships(D, s0, s1) {
    // container ships moored along the far quay, and the odd one out in the channel
    every(s0, s1, 220, 30, D.rnd, (s) => { const L = D.rnd.range(110, 160); D.wall(s, s + L, 1, 112, 0, 34, pickVar('t_ship', D.rnd), { y: -1.7, collide: false }); });
  },
  containers(D, s0, s1) {
    const r = D.rnd, harbor = D.p.sec(s0).R === 'harbor';
    let s = s0 + r.range(0, 20);
    while (s < s1 - 12) { const L = r.pick([12.35, 18.5, 24.7]); D.wall(s, s + L, 1, harbor ? r.range(158, 170) : r.range(12, 40), 12, 10.4, pickVar('t_boxes', r), { collide: !harbor, y: harbor ? 0.9 : 0, u1: Math.min(1, L / 24.7) }); s += L + r.range(4, 14); }
  },
  overpass(D, s0, s1) { D.rail(s0, s1, -1, 0.2, 'concrete'); D.rail(s0, s1, 1, 0.2, 'concrete'); },
  airport(D, s0, s1) {
    D.rail(s0, s1, 1, 12, 'fence');
    every(s0, s1, 40, 0, D.rnd, (s) => D.spr('applight', s, D.lat(s, 1, 60), { flip: false, collide: false }));
  },
  plane(D, s0, s1) { D.p.anim.push({ kind: 'plane', s: (s0 + s1) / 2 }); },
  refinery(D, s0, s1) {
    const r = D.rnd;
    every(s0, s1, 40, 10, r, (s) => { const sg = r() < 0.5 ? -1 : 1, off = r.range(25, 110); D.spr(r() < 0.6 ? 'tank' : 'stack', s, D.lat(s, sg, off), { collide: off < 30, flip: r() < 0.5 }); });
  },
  chimney(D, s0, s1) { every(s0, s1, 200, 40, D.rnd, (s) => D.spr('chimney', s, D.lat(s, D.rnd() < 0.5 ? -1 : 1, D.rnd.range(80, 160)), { collide: false, flip: false })); },
  betelstand(D, s0, s1) { every(s0, s1, 260, 60, D.rnd, (s) => D.spr('betelstand', s, D.lat(s, 1, D.rnd.range(2, 4)), { flip: false })); },
  palm(D, s0, s1, sec) { every(s0, s1, 30, 10, D.rnd, (s) => { const sg = D.rnd() < 0.5 ? -1 : 1, t = sg > 0 ? sec.R : sec.L; if (t !== 'water' && t !== 'harbor' && t !== 'city') D.spr('palm', s, D.lat(s, sg, D.rnd.range(2, 9))); }); },
  forksign(D) {
    // the overhead gantry announcing the split, then the split itself
    const p = D.p, d = p.def;
    if (!d.children) return;
    const sG = p.L - FORK_LEN + 60, i = Math.round(sG / DS), xl = p.outerL(i) - 1, xr = p.outerR(i) + 1;
    D.spr('gantryleg', sG, xl, { flip: false, collide: true, onroad: true }); D.spr('gantryleg', sG, xr, { flip: true, collide: true, onroad: true });
    across(D, 'gantrybeam', sG, 1, 7.7, 9.5, {});
    const div = p.forkDiv || 0, l = p.outerL(i), r = p.outerR(i), put = (n, a, b) => { const c = (a + b) / 2, w = Math.min(5.9, b - a - 0.6), h = w * 0.56; D.face(n, [sG - 0.4, c - w / 2, 5.6 + h], [sG - 0.4, c + w / 2, 5.6 + h], [sG - 0.4, c + w / 2, 5.6], [sG - 0.4, c - w / 2, 5.6], { landmark: true, glow: 0.4 }); };
    put('fork_' + d.id + '_L', l, div); put('fork_' + d.id + '_R', div, r);
    // the board in the gore, the choice repeated beside the road, arrows on the lanes
    D.spr('gore', p.L - 4, div, { flip: false, collide: false, onroad: true });
    D.spr('fork_' + d.id + '_L', p.L - 520, D.lat(p.L - 520, -1, 4.2), { y: 1.2, flip: false }); D.spr('fork_' + d.id + '_R', p.L - 520, D.lat(p.L - 520, 1, 4.2), { y: 1.2, flip: false });
    for (const s of [p.L - 230, p.L - 160, p.L - 90]) { const j = Math.round(s / DS), n = Math.max(1, Math.round(2 * p.W[j] / LANE)); for (let k = 0; k < n; k++) { const x = -p.W[j] + LANE * (k + 0.5); D.flat(x < div ? 'w_left' : 'w_right', s, x, 1.7, 5); } }
  },
  forktrees(D, s0, s1) { every(s0, s1, 9, 3, D.rnd, (s) => { const i = Math.round(s / DS), M = D.p.M[i]; if (M > 8) D.spr(D.rnd() < 0.5 ? 'banyan' : 'palm', s, -D.p.W[i] - M / 2 + D.rnd.range(-M / 4, M / 4), { collide: false }); }); },
  checkpoint(D, s0) { gateArch(D, s0 + 120, 1); D.p.checkS = s0 + 120; },
  goal(D, s0) { gateArch(D, s0 + 40, 2); D.p.goalS = s0 + 40; },
  // ---------------- 海線 ----------------
  betel(D, s0, s1, sec) { every(s0, s1, 20, 8, D.rnd, (s) => { const sg = D.rnd() < 0.5 ? -1 : 1, t = sg > 0 ? sec.R : sec.L; if (t !== 'water' && t !== 'harbor' && t !== 'beach' && t !== 'riverbed') D.spr('betel', s, D.lat(s, sg, D.rnd.range(3, 26))); }); },
  betelgrove(D, s0, s1) {
    // plantation grids: rows of thin palms marching away from the road
    for (const sg of [-1, 1]) { const off0 = D.rnd.range(5, 12); for (let s = s0 + 8; s < s1 - 8; s += 9) for (let k = 0; k < 4; k++) if (D.rnd() < 0.8) D.spr('betel', s + D.rnd.range(-1, 1), D.lat(s, sg, off0 + k * 9 + D.rnd.range(-1, 1)), { collide: k === 0 }); }
  },
  banana(D, s0, s1) { every(s0, s1, 16, 5, D.rnd, (s) => { const sg = D.rnd() < 0.5 ? -1 : 1; for (let k = 0; k < 3; k++) D.spr('banana', s + D.rnd.range(-3, 3), D.lat(s, sg, D.rnd.range(5, 40))); }); },
  farmhouse(D, s0, s1) { every(s0, s1, 140, 40, D.rnd, (s) => D.spr(D.rnd() < 0.5 ? 'farmhouse' : 'tinhouse', s, D.lat(s, D.rnd() < 0.5 ? -1 : 1, D.rnd.range(12, 40)))); },
  bridgelamps(D, s0, s1) { lampRow(D, s0, s1, 1, 0.3, 40, 'lamp1'); },
  sandbars(D, s0, s1) { every(s0, s1, 50, 20, D.rnd, (s) => D.spr('reeds', s, D.lat(s, D.rnd() < 0.5 ? -1 : 1, D.rnd.range(30, 200)), { scale: 1.6, collide: false })); },
  templegate(D, s0, s1) { if (D.p.id === 's3se') sightSign(D, s0 + (s1 - s0) * 0.45 - 150, -1, 'donglong'); const s = s0 + (s1 - s0) * 0.45; D.spr('templegate', s, D.lat(s, -1, 9), { flip: false }); for (let k = 0; k < 4; k++) D.spr('lamp2', s - 30 + k * 20, D.lat(s, -1, 1), { flip: false }); },
  fishboats(D, s0, s1) { every(s0, s1, 20, 6, D.rnd, (s) => D.spr('fishboat', s, D.lat(s, 1, D.rnd.range(32, 70)), { collide: false })); },
  seafood(D, s0, s1) { houseRow(D, s0, s1, -1, 4.8, { kind: 't_seafood', noStore: true }); },
  mangrove(D, s0, s1) { every(s0, s1, 12, 5, D.rnd, (s) => D.spr('mangrove', s, D.lat(s, -1, D.rnd.range(6, 60)), { scale: D.rnd.range(1, 1.6), collide: false })); },
  sailboat(D, s0, s1) { every(s0, s1, 80, 30, D.rnd, (s) => D.spr('sailboat', s, D.lat(s, D.rnd() < 0.6 ? -1 : 1, D.rnd.range(50, 180)), { collide: false })); },
  circuit(D, s0, s1) { const s = (s0 + s1) / 2; D.spr('grandstand', s, D.lat(s, -1, 120), { flip: false, collide: false }); },
  ponds(D, s0, s1) { every(s0, s1, 22, 6, D.rnd, (s) => D.spr('aerator', s, D.lat(s, D.rnd() < 0.5 ? -1 : 1, D.rnd.range(8, 60)), { collide: false })); },
  waxapple(D, s0, s1) { every(s0, s1, 11, 2, D.rnd, (s) => { const sg = D.rnd() < 0.5 ? -1 : 1; D.spr('netrow', s, D.lat(s, sg, D.rnd.range(6, 30))); }); },
  oysters(D, s0, s1) { every(s0, s1, 16, 4, D.rnd, (s) => D.spr('oysters', s, D.lat(s, 1, D.rnd.range(50, 110)), { collide: false })); },
  tetrapods(D, s0, s1, sec) {
    // the concrete wave-breakers that line so much of the coast, piled along the waterline
    const edge = sec.R === 'cliff' ? 18 : sec.R === 'shore' ? 11 : 29;
    every(s0, s1, 7, 2, D.rnd, (s) => D.spr('tetra', s, D.lat(s, 1, edge + D.rnd.range(-1, 3)), { collide: false, scale: D.rnd.range(0.9, 1.2) }));
  },
  liuqiu(D, s0, s1) { sightSign(D, s0 + 60, 1, 'liuqiu'); },
  // ---------------- 山線 ----------------
  temple(D, s0, s1) { const s = (s0 + s1) / 2; D.spr('shrine', s, D.lat(s, D.rnd() < 0.5 ? -1 : 1, D.rnd.range(4, 9)), { flip: false }); },
  tribalgate(D, s0, s1) { if (D.p.id === 's3sm') sightSign(D, s0 + (s1 - s0) * 0.4 - 140, 1, 'sandimen'); const s = s0 + (s1 - s0) * 0.4; D.spr('tribalgate', s, D.lat(s, 1, 6), { flip: false }); D.spr('totem', s - 20, D.lat(s, 1, 2)); D.spr('totem', s + 20, D.lat(s, 1, 2)); },
  totem(D, s0, s1) { every(s0, s1, 70, 20, D.rnd, (s) => D.spr('totem', s, D.lat(s, D.rnd() < 0.5 ? -1 : 1, D.rnd.range(1.5, 4)))); },
  stonehouse(D, s0, s1) { every(s0, s1, 90, 30, D.rnd, (s) => D.spr('stonehouse', s, D.lat(s, D.rnd() < 0.5 ? -1 : 1, D.rnd.range(8, 24)))); },
  coffee(D, s0, s1) { const s = (s0 + s1) / 2; D.spr('coffee', s, D.lat(s, 1, 2), { flip: false }); D.spr('stonehouse', s + 12, D.lat(s, 1, 9)); },
  mango(D, s0, s1) { every(s0, s1, 11, 3, D.rnd, (s) => { const sg = D.rnd() < 0.5 ? -1 : 1; D.spr('mango', s, D.lat(s, sg, D.rnd.range(5, 50))); }); },
  // ---------------- 枋山海岸 ----------------
  station(D, s0) { sightSign(D, s0 + 40, -1, 'fangliao'); const s = s0 + 160; { const x = D.lat(s, -1, 6 + SPR.station.ww / 2); D.spr('station', s, x, { flip: false, collide: false }); D.collide(s, x, SPR.station.ww / 2, 4, 'wall'); } D.spr('lamp2', s - 22, D.lat(s, -1, 1)); D.spr('lamp2', s + 22, D.lat(s, -1, 1)); },
  railway(D, s0, s1) {
    // 南迴線 runs along the foot of the hills on the left: ballast, two rails and catenary masts
    for (let s = s0 + 20; s < s1; s += 40) D.terrace(s, -1, 26, 10, 18, 1.6); D.strip('w_track', s0, s1, -1, 12, 16);
    every(s0, s1, 50, 0, D.rnd, (s) => D.spr('mast', s, D.lat(s, -1, 16.5), { flip: false, collide: false }));
    D.p.anim.push({ kind: 'train', s0, s1, sg: -1, off: 14, y: 1.6 });
  },
  mangostall(D, s0, s1) { sightSign(D, s0 + 30, -1, 'mango'); every(s0, s1, 140, 30, D.rnd, (s) => { D.spr(D.rnd() < 0.75 ? 'mangostall' : 'waxstall', s, D.lat(s, -1, 2.6), { flip: false }); D.spr('umbrella', s - 5, D.lat(s, -1, 2.2), { collide: false }); D.spr('walkers', s + 5, D.lat(s, -1, 2.4), { collide: false }); }); },
  junction(D, s0, s1) { const s = (s0 + s1) / 2; D.spr('sign_fenggang', s - 80, D.lat(s, 1, 1.5), { flip: false }); },
  onion(D, s0, s1) { every(s0, s1, 30, 8, D.rnd, (s) => D.spr('onionbags', s, D.lat(s, -1, D.rnd.range(3, 20)))); },
  bigtemple(D, s0, s1) { const s = (s0 + s1) / 2; D.spr('bigtemple', s, D.lat(s, -1, 22), { flip: false }); for (let k = 0; k < 6; k++) D.spr('flag', s - 30 + k * 12, D.lat(s, -1, 4), { flip: false }); },
  guardR(D, s0, s1) { D.rail(s0, s1, 1, 0.5, 'guard'); },
  // ---------------- 墾丁 ----------------
  oldgate(D, s0, s1) { sightSign(D, s1 - 230, -1, 'hengchun'); const s = s1 - 80; D.spr('oldgate', s, D.lat(s, -1, 18), { flip: false }); D.spr('shrine', s + 30, D.lat(s, -1, 6), { flip: false }); },
  beachshops(D, s0, s1) {
    if (D.p.id === 's5j') sightSign(D, s0 + 30, 1, 'nanwan');
    // the strip of shops facing the beach: ice, swimwear, surf, rooms to let; bougainvillea between them
    houseRow(D, s0, s1, -1, 4.6, { kind: 't_beach', noStore: true });
    every(s0, s1, 14, 4, D.rnd, (s) => D.spr(D.rnd() < 0.6 ? 'bougain' : 'hibiscus', s, D.lat(s, -1, 3.2), { collide: false, scale: 1.2 }));
  },
  surf(D, s0, s1) { every(s0, s1, 12, 4, D.rnd, (s) => { D.spr('umbrella', s, D.lat(s, 1, D.rnd.range(8, 24)), { collide: false }); if (D.rnd() < 0.8) D.spr('walkers', s + 4, D.lat(s, 1, D.rnd.range(8, 26)), { collide: false }); }); },
  nightmarket(D, s0, s1) {
    sightSign(D, s0 + 30, -1, 'kenting');
    houseRow(D, s0, s1, -1, 6.5, { noStore: false }); houseRow(D, s0, s1, 1, 6.5);
    every(s0, s1, 13, 2, D.rnd, (s) => { const sg = D.rnd() < 0.5 ? -1 : 1; D.spr('stall', s, D.lat(s, sg, 1.6), { flip: false }); if (D.rnd() < 0.7) D.spr('walkers', s + 4, D.lat(s, sg, 3.4), { collide: false }); });
  },
  neon(D, s0, s1) { every(s0, s1, 9, 2, D.rnd, (s) => D.spr('neon', s, D.lat(s, D.rnd() < 0.5 ? -1 : 1, 5.2), { y: 3.5, collide: false, flip: false })); },
  sailrock(D, s0, s1) { sightSign(D, (s0 + s1) / 2 - 160, 1, 'sailrock'); const s = (s0 + s1) / 2; D.spr('sailrock', s, D.lat(s, 1, 70), { flip: false, collide: false }); },
  lighthouseview() { },
  lighthouse(D, s0) { sightSign(D, s0 + 20, 1, 'eluanbi'); const s = s0 + 160; D.spr('lighthouse', s, D.lat(s, 1, 30), { flip: false }); D.p.lighthouse = { s }; },
  // ---------------- 貓鼻頭 ----------------
  aquarium(D, s0, s1) { sightSign(D, (s0 + s1) / 2 - 200, -1, 'aquarium'); const s = (s0 + s1) / 2; D.spr('aquarium', s, D.lat(s, -1, 60), { flip: false, collide: false }); D.spr('sign_aquarium', s - 120, D.lat(s, -1, 1.5), { flip: false }); },
  fishvillage(D, s0, s1) { if (D.p.id === 's5i') sightSign(D, s0 + 40, -1, 'houbihu'); every(s0, s1, 40, 10, D.rnd, (s) => D.spr(D.rnd() < 0.5 ? 'tinhouse' : 'farmhouse', s, D.lat(s, -1, D.rnd.range(6, 18)))); every(s0, s1, 60, 20, D.rnd, (s) => D.spr('fishboat', s, D.lat(s, 1, D.rnd.range(42, 70)), { collide: false })); },
  coral(D, s0, s1) { every(s0, s1, 9, 3, D.rnd, (s) => D.spr('coral', s, D.lat(s, 1, D.rnd.range(26, 44)), { scale: D.rnd.range(1, 2.2), collide: false })); },
  catrock(D, s0) { sightSign(D, s0 + 60, 1, 'maobitou'); const s = s0 + 260; D.spr('catrock', s, D.lat(s, 1, 60), { flip: false, collide: false }); },
  pavilion(D, s0) { const s = s0 + 200; D.spr('pavilion', s, D.lat(s, 1, 6), { flip: false }); },
  // ---------------- the sights of Kaohsiung ----------------
  tower85sign(D, s0) { sightSign(D, s0 + 150, -1, 'tower85'); },
  kpmc(D, s0, s1) { sightSign(D, s0 + 30, 1, 'kpmc'); const s = s0 + 330; D.spr('kpmc', s, D.lat(s, 1, 9), { flip: false, collide: false }); },
  harborbridge(D, s0, s1) { sightSign(D, s0 + 180, 1, 'harborbridge'); const s = s0 + 150; D.spr('harborbridge', s, D.lat(s, 1, 24), { flip: false, collide: false }); },
  pier2(D, s0, s1) {
    // the warehouses in a row along the quay, murals on their fronts, the big figures between them, people about
    sightSign(D, s0 + 60, 1, 'pier2');
    for (let s = s0 + 40; s < s1 - 40; s += 40) { if (s > s0 + 240 && s < s0 + 420) continue; const nm = pickVar('pier2', D.rnd), x = D.lat(s + 10, 1, 3.6 + SPR[nm].ww / 2); D.spr(nm, s + 10, x, { flip: false, collide: false }); D.collide(s + 10, x, SPR[nm].ww / 2, 10, 'wall'); if (D.rnd() < 0.8) D.spr(pickVar('pier2giant', D.rnd), s + 30, D.lat(s + 30, 1, 2.2), { flip: D.rnd() < 0.5 }); }
    every(s0, s1, 16, 5, D.rnd, (s) => D.spr(D.rnd() < 0.6 ? 'walkers' : 'planter', s, D.lat(s, 1, D.rnd.range(1.2, 2.6)), { collide: false, flip: D.rnd() < 0.5 }));
  },
  dome(D, s0, s1) { sightSign(D, s0 + 40, -1, 'dome'); const s = s0 + 240; D.spr('dome', s, D.lat(s, -1, 3.2), { flip: false }); every(s - 40, s + 40, 12, 3, D.rnd, (q) => D.spr('walkers', q, D.lat(q, -1, D.rnd.range(2, 5)), { collide: false })); },
  lrtstop(D, s0, s1) { sightSign(D, s0 + 20, -1, 'lrt'); for (let s = s0 + 130; s < s1 - 60; s += 260) D.spr(pickVar('lrtstop', D.rnd), s, D.lat(s, -1, 12.4), { flip: false, collide: false }); },
  pagodas(D, s0, s1) { sightSign(D, s0 + 30, -1, 'pagodas'); const s = s0 + 230; D.spr('pagodas', s, D.lat(s, -1, 14), { flip: false, collide: false }); },
  underpasssign(D, s0) { sightSign(D, s0 - 120, 1, 'underpass'); },
  underpass(D, s0, s1) { D.rail(s0, s1, -1, 0.5, 'cutwall'); D.rail(s0, s1, 1, 0.5, 'cutwall'); every(s0, s1, 24, 0, D.rnd, (s) => D.spr('lamp1', s, D.lat(s, 1, 0.3), { flip: true, sway: 0, collide: false })); },
  deck(D, s0, s1) { const s = (s0 + s1) / 2; for (const q of [s, s + 9]) across(D, 'r_deck', q, 7, 4.9, 7.5, { lit: q > s ? 0.5 : 0.95 }); { const l = D.lat(s, -1, 7), r = D.lat(s, 1, 7); D.face('r_tunnelroof', [s + 9, l, 4.95], [s + 9, r, 4.95], [s, r, 4.95], [s, l, 4.95], { landmark: true, lit: 0.45 }); } },
  // ---------------- the Cijin shore ----------------
  tunnelsign(D, s0, s1) { sightSign(D, s1 - 150, 1, 'tunnel'); sightSign(D, s1 - 260, 1, 'cijin'); },
  portal(D, s0) { const s = s0 + 4, i = Math.round(s / DS), l = D.p.outerL(i), r = D.p.outerR(i), k = (r - l + 1.4) / 17.4, c = (l + r) / 2; D.face('t_portal', [s, c - 15 * k, 10.4], [s, c + 15 * k, 10.4], [s, c + 15 * k, 0], [s, c - 15 * k, 0], { landmark: true, glow: 0.5 }); for (const sg of [-1, 1]) D.along('r_cutwall', Math.max(0, s0 - 26), s, sg, (q) => 0.7 + (s - q) * 0.16, 0, 4.2, { cut: 4 }); },
  tunnel(D, s0, s1) { for (const sg of [-1, 1]) D.rail(s0, s1, sg, 0.45, 'tunnelwall'); for (let s = s0; s < s1 - 1; s += 6) { const e = Math.min(s1, s + 6), a = D.lat(s, -1, 0.5), b = D.lat(s, 1, 0.5), a2 = D.lat(e, -1, 0.5), b2 = D.lat(e, 1, 0.5); D.face('r_tunnelroof', [e, a2, 5.6], [e, b2, 5.6], [s, b, 5.6], [s, a, 5.6], { landmark: true, lit: 0.6, glow: 0.8 }); } (D.p.tunnels = D.p.tunnels || []).push([s0, s1]); },
  cijin(D, s0, s1) {
    sightSign(D, s0 + 40, -1, 'cijinlight');
    const s = s0 + 150; D.spr('cijinlight', s, D.lat(s, -1, 12), { flip: false, collide: false });
    D.spr('fortgate', s0 + 290, D.lat(s0 + 290, -1, 7), { flip: false });
    every(s0, s1, 90, 20, D.rnd, (q) => D.spr('ferry', q, D.lat(q, 1, D.rnd.range(70, 110)), { flip: D.rnd() < 0.5, collide: false }));
  },
  rainbowchurch(D, s0) { sightSign(D, s0 + 30, 1, 'rainbow'); const s = s0 + 200; D.spr('rainbowchurch', s, D.lat(s, 1, 6), { flip: false }); every(s - 30, s + 30, 10, 3, D.rnd, (q) => D.spr('walkers', q, D.lat(q, 1, D.rnd.range(4, 9)), { collide: false })); },
  windmills(D, s0, s1) { sightSign(D, s0 + 260, 1, 'windmills'); for (let s = s0 + 330; s < s1 + 60; s += 70) D.spr(pickVar('windmill', D.rnd), s, D.lat(s, 1, D.rnd.range(13, 22)), { flip: false, collide: false }); },
  ferry(D, s0, s1) { sightSign(D, s0 + 90, -1, 'ferry'); every(s0 + 120, s1, 160, 30, D.rnd, (s) => D.spr('ferry', s, D.lat(s, -1, D.rnd.range(50, 90)), { flip: D.rnd() < 0.5, collide: false })); },
  // ---------------- Pingtung ----------------
  tuna(D, s0, s1) { const s = s0 + (s1 - s0) * 0.7; sightSign(D, s - 150, 1, 'tuna'); D.spr('tuna', s, D.lat(s, 1, 4), { flip: false }); },
  dapeng() {},
  glassbridge(D, s0, s1) { sightSign(D, s0 + 40, 1, 'glassbridge'); const s = s0 + (s1 - s0) * 0.55; D.spr('glassbridge', s, D.lat(s, 1, 22), { flip: false, collide: false }); },
  dawu(D, s0) { sightSign(D, s0 + 80, -1, 'dawu'); },
  guanshan(D, s0, s1) { sightSign(D, s0 + 60, 1, 'guanshan'); const s = s0 + 240; D.spr('pavilion', s, D.lat(s, 1, 8), { flip: false }); every(s - 30, s + 30, 12, 3, D.rnd, (q) => D.spr('walkers', q, D.lat(q, 1, D.rnd.range(3, 6)), { collide: false })); },
  baisha(D, s0) { sightSign(D, s0 + 60, 1, 'baisha'); },
  longpan(D, s0) { sightSign(D, s0 + 60, 1, 'longpan'); },
  weiwuying(D, s0, s1) { sightSign(D, s0 + 20, -1, 'weiwuying'); const s = s0 + 130; D.spr('weiwuying', s, D.lat(s, -1, 10), { flip: false, collide: false }); },
  buddha(D, s0, s1) { sightSign(D, s0 + 60, -1, 'buddha'); const s = s0 + 300; D.spr('buddha', s, D.lat(s, -1, 16), { flip: false, collide: false }); },
  ferris(D, s0, s1) { sightSign(D, s0 + 340, 1, 'ferris'); const s = s0 + 520; D.spr('ferris', s, D.lat(s, 1, 12), { flip: false, collide: false }); },
  gaoping(D, s0) { sightSign(D, s0 + 40, -1, 'gaoping'); },
  wanluan(D, s0) { sightSign(D, s0 + 80, 1, 'wanluan'); },
  fuan(D, s0) { sightSign(D, s0 + 60, -1, 'fuan'); },
  sichongxi(D, s0) { sightSign(D, s0 + 160, -1, 'sichongxi'); },
  chuhuo(D, s0) { sightSign(D, s0 + 200, 1, 'chuhuo'); },
  nuke(D, s0, s1) { sightSign(D, s0 + 400, 1, 'nuke'); const s = s0 + 600; D.spr('nuke', s, D.lat(s, 1, 30), { flip: false, collide: false }); },
  kentingarch(D, s0) { sightSign(D, s0 + 120, 1, 'kentingpark'); overRoad(D, 'kentingarch', s0 + 300, 0, { sx: (D.p.outerR(Math.round((s0 + 300) / DS)) - D.p.outerL(Math.round((s0 + 300) / DS)) + 8) / SPR.kentingarch.ww }); },
  southpoint(D, s0, s1) { sightSign(D, s0 + 20, 1, 'southpoint'); const s = s0 + 110; D.spr('southpoint', s, D.lat(s, 1, 6), { flip: false }); },
  // ---------------- bridges: parapets both sides; a cable-stayed pylon with its stays, or the towers of an opening span ----------------
  _bridge(D, s0, s1, sec) {
    if (sec.tags && sec.tags.includes('dapeng')) sightSign(D, s0 - 160, 1, 'dapeng');
    D.rail(s0, s1, -1, 0.1, 'parapet'); D.rail(s0, s1, 1, 0.1, 'parapet');
    const p = D.p;
    if (sec.bridge === 'cable') {
      const sm = (s0 + s1) / 2, i = Math.round(sm / DS), mx = p.outerL(i) - 0.6, H = 68;
      D.spr('pylon', sm, mx, { flip: false, collide: false }); D.collide(sm, mx - 4, 4, 3, 'wall');
      for (let k = 1; k <= 9; k++) for (const dir of [-1, 1]) {
        const sa = sm + dir * k * 24;
        if (sa < 0 || sa > p.L) continue;
        const ia = Math.round(sa / DS);
        for (const xx of [p.outerR(ia) - 0.4, p.outerL(ia) + 0.4]) D.wire([{ s: sm, x: mx - 7, y: H - 4 - k * 2.2 }, { s: sa, x: xx, y: 1.1 }]);
      }
    }
    if (sec.bridge === 'bascule') {
      // 鵬灣跨海大橋: one tall mast on the left at the start of the lifting span, its stays fanning forward over the deck
      const sm = (s0 + s1) / 2 - 40, i = Math.round(sm / DS), mx = p.outerL(i) - 0.8, H = 44;
      D.spr('dppylon', sm, mx, { flip: false, collide: false }); D.collide(sm, mx - 4, 4, 3, 'wall');
      for (let k = 1; k <= 7; k++) { const sa = sm + k * 16; if (sa > p.L) break; const ia = Math.round(sa / DS); D.wire([{ s: sm, x: mx - 6, y: H - 3 - k * 1.6 }, { s: sa, x: p.outerL(ia) + 0.6, y: 1.2 }]); D.wire([{ s: sm, x: mx - 6, y: H - 3 - k * 1.6 }, { s: sa, x: p.outerR(ia) - 0.6, y: 1.2 }]); }
      for (let k = 1; k <= 2; k++) { const sa = sm - 24 * k; if (sa < 0) break; const ia = Math.round(sa / DS); D.wire([{ s: sm, x: mx - 6, y: H - 2 - k }, { s: sa, x: p.outerL(ia) - 1, y: 1.2 }]); }
    }
  },
};
