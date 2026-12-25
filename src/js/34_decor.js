// ===================== decorating a piece: roadside life per side type, then what each tag asks for =====================
// Arcade rhythm: a feature right at the road edge every so often (a palm, a tree group, a hedge of bougainvillea),
// undergrowth in between, clusters set back, a tree line further out, big trees on the far hills.
// near: [every m, kinds, offset range]; under: [chance per 2 m, kinds, offset]; mid: [every m, kinds, offsets, count]; far / hill: [every m, kinds, offsets]
const LIFE = {
  grass: { near: [8, ['palm', 'palm', 'banyan', 'mango', 'betel', 'bougain'], [1.0, 3.5]], fringe: ['grassl', 'grassl', 'wild', 'wild', 'fern'], under: [0.62, ['bush', 'taro', 'wild', 'mingrass', 'hibiscus', 'bougain', 'grassl'], [1.2, 9]], mid: [20, ['banyan', 'mango', 'casuarina', 'betel', 'palm'], [7, 24], [3, 6]], far: [9, ['banyan', 'casuarina', 'mango', 'betel'], [30, 120]], hill: [12, ['banyan', 'casuarina'], [120, 380]] },
  farm: { near: [9, ['betel', 'betel', 'banana', 'mango'], [1.0, 3]], fringe: ['grassl', 'grassl', 'wild', 'wild', 'sunflower'], under: [0.40, ['wild', 'taro', 'grassl', 'sunflower', 'mingrass'], [1, 5]], mid: [34, ['farmhouse', 'tinhouse', 'banana', 'betel'], [12, 44], [1, 3]], far: [11, ['betel', 'banyan', 'casuarina'], [40, 140]], hill: [16, ['banyan', 'casuarina', 'betel'], [140, 420]] },
  orchard: { near: [9, ['mango', 'mango', 'banana', 'betel'], [1.2, 3.5]], fringe: ['grassl', 'grassl', 'wild'], under: [0.46, ['taro', 'bush', 'wild', 'fern'], [1, 6]], mid: [9, ['mango', 'mango', 'netrow'], [7, 40], [2, 4]], far: [10, ['mango', 'banyan', 'betel'], [44, 140]], hill: [14, ['banyan', 'mango'], [140, 400]] },
  hills: { near: [9, ['banyan', 'mango', 'palm', 'casuarina', 'bougain'], [1.0, 3.5]], fringe: ['grassl', 'fern', 'wild', 'grassl', 'taro'], under: [0.65, ['bush', 'taro', 'taro', 'fern', 'rock', 'mingrass', 'wild'], [1, 8]], mid: [18, ['banyan', 'mango', 'casuarina', 'betel'], [6, 30], [4, 8]], far: [5, ['banyan', 'casuarina', 'mango'], [26, 110]], hill: [6, ['banyan', 'casuarina'], [110, 360]] },
  // the high country: cypress, hemlock, camphor — nothing that grows on the plain
  mountain: { near: [9, ['hemlock', 'casuarina', 'bush', 'rock'], [1.0, 3.2]], fringe: ['fern', 'grassl', 'fern', 'lily'], under: [0.62, ['bush', 'fern', 'rock', 'mingrass', 'lily'], [1, 7]], mid: [15, ['camphor', 'hemlock', 'casuarina', 'cypress'], [12, 30], [4, 7]], far: [4, ['cypress', 'casuarina'], [20, 100]], hill: [5, ['cypress', 'hemlock'], [100, 380]] },
  city: { near: [0], under: [0.06, ['walkers'], [1, 4]] },
  slope: { near: [0] }, shore: { near: [0] }, bay: { near: [0] },
  town: { near: [0], under: [0.07, ['walkers', 'scooters'], [0.6, 3]] },
  industrial: { near: [14, ['casuarina', 'bush', 'casuarina', 'planter'], [1.0, 4]], fringe: ['grassl', 'grassl', 'wild'], fk: 0.6, under: [0.40, ['mingrass', 'grassl', 'bush', 'wild'], [1, 7]], mid: [30, ['tinhouse', 'tank', 'stack', 'casuarina', 'boxes'], [26, 44], [1, 2]], far: [22, ['casuarina', 'banyan'], [60, 160]] },
  harbor: { near: [11, ['planter', 'bougain', 'palm', 'planter'], [1.3, 2.8]], under: [0.09, ['walkers', 'planter', 'wild'], [1.3, 7]], mid: [30, ['boxes', 'mast', 'tank'], [26, 40], [1, 1]] },
  beach: { near: [9, ['palm', 'palm', 'pandanus', 'casuarina'], [0.8, 3.5]], fringe: ['grassl', 'wild'], fk: 0.45, under: [0.24, ['tuft', 'rock', 'pandanus', 'wild'], [0.8, 5]], mid: [30, ['umbrella', 'walkers'], [10, 20], [1, 3]] },
  cliff: { near: [12, ['palm', 'bush'], [0.5, 2]], fringe: ['grassl', 'wild', 'lily'], fk: 0.7, under: [0.44, ['tuft', 'bush', 'rock', 'mingrass'], [0.6, 3]], mid: [18, ['rock', 'rock'], [5, 17], [2, 4]] },
  water: { far: [12, ['mangrove', 'reeds'], [240, 300]], hill: [20, ['banyan', 'casuarina'], [290, 460]] },
  riverbed: { under: [0.1, ['reeds', 'rock'], [10, 360]] },
  fishpond: { near: [9, ['betel', 'betel', 'palm'], [1.0, 3]], fringe: ['grassl', 'wild', 'grassl'], fk: 0.8, under: [0.42, ['reeds', 'reeds', 'mingrass', 'wild'], [0.8, 4]], far: [14, ['betel', 'banyan'], [80, 170]] },
  plaza: { near: [9, ['shade', 'flame', 'planter', 'shade', 'bougain'], [1.4, 3.2]], under: [0.24, ['walkers', 'planter', 'crowd', 'wild', 'umbrella', 'walkers'], [2, 24]], mid: [15, ['shade', 'planter', 'umbrella', 'stall', 'flame', 'banyan'], [6, 30], [2, 4]], far: [12, ['shade', 'banyan', 'flame'], [34, 95]] },
};
const NO_COLLIDE = new Set(['grassl', 'wild', 'mingrass', 'taro', 'fern', 'lily', 'sunflower', 'reeds', 'walkers', 'scooters', 'umbrella', 'tuft', 'flowers', 'bush', 'hedge']);
function plant(D, kind, s, x, scale, opts) { return D.spr(kind, s, x, Object.assign({ scale: NO_COLLIDE.has(kind) ? Math.min(scale, 1.1) : scale }, opts)); }
// a group of trees of mixed sizes with shrubs at their feet
function grove(D, kinds, s, sg, off0, off1, n, r) {
  const c = r.range(off0, off1);
  for (let i = 0; i < n; i++) {
    const ss = s + r.range(-7, 7), off = Math.max(off0 * 0.8, c + r.range(-5, 5));
    plant(D, r.pick(kinds), ss, D.lat(ss, sg, off), r.range(0.8, 1.25), { collide: off < 6 });
    if (r() < 0.6) plant(D, r() < 0.7 ? 'bush' : 'tuft', ss + r.range(-2, 2), D.lat(ss, sg, off + r.range(-1.5, 1.5)), r.range(0.8, 1.3), { collide: false });
  }
}
// The dressing of a road is done in small bites while the car is still on the one before, so nothing ever stutters;
// whoever needs it at once (a race starting, a fork reached early) finishes it in one go.
function decoratePiece(p) { const g = p.dec || decorSteps(p); while (!g.next().done); p.dec = null; }
function decorAhead(ms) {
  const c = PC.piece; if (!c) return; const L = c.children.length ? c.children : c.next ? [c.next] : [], p = L.find((q) => !q.decorated); if (!p) return;
  if (!p.dec) p.dec = decorSteps(p); const t = performance.now(); while (performance.now() - t < ms) if (p.dec.next().done) { p.dec = null; break; }
}
function* decorSteps(p) {
  if (!p.land) yield* shapeSteps(p); yield; const D = new Deco(p), r = D.rnd;
  const next = { '-1': {}, '0': {}, '1': {} };
  const due = (sg, key, s, every) => { const n = next[sg]; if (n[key] == null) n[key] = s + r() * every; if (s >= n[key]) { n[key] = s + every * r.range(0.7, 1.3); return true; } return false; };
  for (let s = 6; s < p.L - 6; s += 2) {
    const sec = p.sec(s), i = Math.round(s / DS); if (i % 40 === 0) yield;
    for (const sg of [-1, 1]) {
      if (p.innerFree && sg === -p.side && p.innerFree[i] < 4) continue;
      const type = sg > 0 ? sec.R : sec.L, L = LIFE[type]; if (!L) continue;
      const room = p.innerFree && sg === -p.side ? p.innerFree[i] : Infinity;
      // the growth right along the edge of the paving, thick and thin
      if (L.fringe && r() < 0.86 * (L.fk || 1) * (0.55 + 0.75 * vnoise1(s * 0.031 + sg * 7 + p.seed % 97))) plant(D, r.pick(L.fringe), s + r.range(-0.8, 0.8), D.lat(s, sg, r.range(0.75, 1.35)), r.range(0.75, 1.15), { collide: false });
      // now and then a big limb reaches out over the road from a tree standing by it
      if (L.bough !== 0 && /^(grass|hills|orchard|mountain)$/.test(type) && !sec.bridge && !sec.fork && s > 40 && s < p.L - 60 && room > 30 && due(sg, 'bough', s, 96)) { const x = D.lat(s, sg, 2.2), k = r.range(0.95, 1.15), j = type === 'mountain' ? r.int(0, 1) : r.int(0, 2); if (plant(D, ['banyan', 'shade', 'flame'][j], s + 0.5, x, 1.18)) D.spr('bough#' + j, s, x, { y: 3.3, scale: k, flip: sg > 0, onroad: true, collide: false, sh: false }); }
      if (L.near && L.near[0] && due(sg, 'near', s, L.near[0])) { const k = r.pick(L.near[1]), off = r.range(L.near[2][0], L.near[2][1]); if (off < room) { plant(D, k, s, D.lat(s, sg, off), r.range(0.9, 1.15)); if (r() < 0.5) plant(D, 'bush', s + r.range(-2, 2), D.lat(s, sg, off + r.range(-0.8, 1.2)), r.range(0.8, 1.2), { collide: false }); } }
      if (L.under && r() < L.under[0]) { const off = r.range(L.under[2][0], L.under[2][1]); if (off < room) plant(D, r.pick(L.under[1]), s, D.lat(s, sg, off), r.range(0.75, 1.3), { collide: false }); }
      if (L.mid && due(sg, 'mid', s, L.mid[0])) { const n = r.int(L.mid[3][0], L.mid[3][1]); if (L.mid[2][1] < room) grove(D, L.mid[1], s, sg, L.mid[2][0], L.mid[2][1], n, r); }
      if (L.far && due(sg, 'far', s, L.far[0])) { const off = r.range(L.far[2][0], L.far[2][1]); if (off < room) plant(D, r.pick(L.far[1]), s, D.lat(s, sg, off), r.range(1.0, 1.4), { collide: false }); }
      if (L.hill && due(sg, 'hill', s, L.hill[0])) { const off = r.range(L.hill[2][0], L.hill[2][1]); if (off < room) plant(D, r.pick(L.hill[1]), s, D.lat(s, sg, off), r.range(1.2, 1.7), { collide: false }); }
    }
  }
  yield; poleLine(D); yield;
  postLine(D);
  curveSigns(D); yield;
  // ---- what each section's tags ask for ----
  for (let j = 0; j < p.secs.length; j++) {
    const sec = p.secs[j], s0 = p.secStartS[j], s1 = j + 1 < p.secs.length ? p.secStartS[j + 1] : p.L;
    if (sec.bridge) TAGS._bridge(D, s0, s1, sec);
    for (const sg of [-1, 1]) { const t = sg > 0 ? sec.R : sec.L; if (t === 'city' || t === 'town' || t === 'plaza' || t === 'harbor') D.rail(s0, s1, sg, 0, 'kerb'); if (SIDE_DRESS[t]) SIDE_DRESS[t](D, s0, s1, sg); }
    // strings of lanterns and bunting across the streets, from pole to pole
    if (!sec.bridge && !sec.fork && !sec.diverge && !sec.track && !(sec.tags || []).some((t) => /tunnel|underpass|deck|overpass/.test(t)) && [sec.L, sec.R].some((t) => t === 'city' || t === 'town') && !(p.innerFree && p.innerFree[Math.round(s0 / DS)] < 60)) for (let s = s0 + 70 + r() * 40; s < s1 - 50; s += 105 + r() * 45) { const i = Math.round(s / DS), a = p.outerL(i) - 1.1, b = p.outerR(i) + 1.1, k = (b - a) / 20.3, rich = (sec.tags || []).some((t) => /nightmarket|temple|lukang|qilou|parade|neon/.test(t)); D.spr(rich || r() < 0.45 ? 'xlantern' : 'xflags', s, (a + b) / 2, { scale: Math.min(1.35, k), sx: Math.max(1, k / 1.35), onroad: true, collide: false, flip: false, sh: false }); }
    yield; D.sec = sec;
    const f0 = p.faces.length;
    for (const t of sec.tags || []) if (TAGS[t]) { TAGS[t](D, s0, s1, sec); yield; }
    if (!sec.bridge && !sec.fork) { parkStrip(D, s0, s1, sec, f0); yield; }
  }
  D.sec = null; yield;
  D.finish();
}
// ---------- a paved side with no houses on it is a park: trees in rows, beds of flowers, people about ----------
function parkStrip(D, s0, s1, sec, f0) {
  const p = D.p, r = D.rnd, W = 24, n = Math.ceil((s1 - s0) / W); if ((sec.tags || []).some((t) => /tunnel|underpass|deck/.test(t))) return; const over = (sec.tags || []).includes('overpass');
  for (const sg of [-1, 1]) {
    const type = sg > 0 ? sec.R : sec.L; if (type !== 'city' && type !== 'town') continue; const built = new Uint8Array(n + 1);
    for (let i = f0; i < p.faces.length; i++) { const f = p.faces[i]; if (!/^t_/.test(f.S.name)) continue; for (const q of f.v) if (Math.sign(q[1]) === sg && Math.abs(q[1]) < 34) { const k = Math.floor((q[0] - s0) / W); if (k >= 0 && k <= n) built[k] = 1; } }
    for (let k = 0; k < n; k++) { if (built[k] || (k && built[k - 1] && built[k + 1])) continue; const a = s0 + k * W, at = (kind, ds, off, sc, o) => { if (a + ds < s1 - 2) plant(D, kind, a + ds, D.lat(a + ds, sg, off), sc || 1, o); };
      if (!over) { at(r.pick(['shade', 'flame', 'shade', 'palm']), 3 + r() * 3, 2.2 + r(), 0.95 + r() * 0.2); at(r.pick(['planter', 'bougain']), 11, 1.9, 1, { collide: false }); at(r.pick(['shade', 'flame', 'banyan']), 15 + r() * 4, 2.6 + r() * 1.5, 1); if (r() < 0.6) at('walkers', r() * 22, 4 + r() * 3); if (r() < 0.3) at('crowd', r() * 22, 6 + r() * 5); }
      for (let j = 0; j < 4; j++) at(r.pick(['shade', 'banyan', 'planter', 'umbrella', 'bush', 'stall', 'flame']), r() * 23, 8 + r() * 22, 0.9 + r() * 0.35, { collide: false }); for (let j = 0; j < 2; j++) at(r.pick(['banyan', 'shade', 'casuarina']), r() * 23, 32 + r() * 60, 1.1 + r() * 0.4, { collide: false }); }
  }
}
// ---------- the dressing that comes with a side type, before the section's own tags ----------
const SIDE_DRESS = {
  // 枋山 hillside: a stone retaining wall with bougainvillea along its top, palms and trees against the green face of the hill
  slope(D, s0, s1, sg) {
    const r = D.rnd;
    D.rail(s0, s1, sg, 0.9, 'stonewall');
    every(s0, s1, 3.5, 1, r, (s) => D.spr(r() < 0.7 ? 'bougain' : 'bush', s, D.lat(s, sg, 1.3), { scale: r.range(0.9, 1.2), collide: false, flip: r() < 0.5 }));
    every(s0, s1, 9, 2.5, r, (s) => D.spr(r() < 0.6 ? 'palm' : 'terminalia', s, D.lat(s, sg, r.range(2.2, 3.6)), { scale: r.range(0.9, 1.1), collide: false }));
    every(s0, s1, 7, 2, r, (s) => D.spr(r.pick(['mango', 'banyan', 'mango']), s, D.lat(s, sg, r.range(4, 7)), { scale: r.range(1.0, 1.3), collide: false }));
    // the hill itself is land; trees climb it, thick near the road and thinner up the face
    every(s0, s1, 3.2, 1, r, (s) => D.spr(r.pick(['mango', 'banyan', 'shade', 'betel', 'mango', 'banana']), s, D.lat(s, sg, 6 + 30 * r() * r()), { scale: r.range(0.9, 1.3), collide: false }));
    every(s0, s1, 7, 2, r, (s) => D.spr(r.pick(['banyan', 'shade', 'camphor']), s, D.lat(s, sg, r.range(34, 110)), { scale: r.range(1.1, 1.7), collide: false }));
  },
  // 枋山 seaward: the white balustrade, coast scrub outside it, the rocks and the surf
  shore(D, s0, s1, sg) {
    const r = D.rnd;
    D.rail(s0, s1, sg, 1.1, 'balustrade');
    every(s0, s1, 3, 0.8, r, (s) => D.spr(r.pick(['pandanus', 'bush', 'bougain', 'bush']), s, D.lat(s, sg, r.range(2, 4.2)), { scale: r.range(0.8, 1.15), collide: false, flip: r() < 0.5 }));
    every(s0, s1, 3.5, 1, r, (s) => D.spr('searock', s, D.lat(s, sg, r.range(8.5, 12.5)), { scale: r.range(0.8, 1.6), collide: false, flip: r() < 0.5 }));
    every(s0, s1, 13, 3, r, (s) => D.spr('palm', s, D.lat(s, sg, r.range(2.4, 3.4)), { scale: r.range(0.85, 1.05), collide: false }));
  },
  // 南灣: a low wall, then the beach crowded with people under umbrellas, boats out on the bay
  bay(D, s0, s1, sg) {
    const r = D.rnd;
    D.rail(s0, s1, sg, 1.3, 'balustrade');
    every(s0, s1, 4, 1.2, r, (s) => D.spr(r() < 0.5 ? 'bougain' : 'bush', s, D.lat(s, sg, r.range(1.8, 2.6)), { scale: r.range(0.8, 1.1), collide: false, flip: r() < 0.5 }));
    every(s0, s1, 3.5, 1, r, (s) => D.spr('umbrella', s, D.lat(s, sg, r.range(5, 20)), { collide: false, flip: r() < 0.5 }));
    every(s0, s1, 3.5, 1, r, (s) => D.spr(r() < 0.75 ? 'walkers' : 'crowd', s, D.lat(s, sg, r.range(4, 23)), { collide: false, flip: r() < 0.5 }));
    every(s0, s1, 12, 3, r, (s) => D.spr('palm', s, D.lat(s, sg, r.range(2.2, 3.2)), { scale: r.range(0.85, 1.05), collide: false }));
    every(s0, s1, 36, 10, r, (s) => D.spr('sailboat', s, D.lat(s, sg, r.range(45, 140)), { collide: false, scale: r.range(0.8, 1.2) }));
  },
};
// ---------- utility poles every ~42 m on the right verge, strung together with sagging wires ----------
const POLE_TYPES = new Set(['grass', 'farm', 'orchard', 'hills', 'mountain', 'town', 'fishpond', 'industrial', 'beach', 'cliff']);
function poleLine(D) {
  const p = D.p, r = D.rnd;
  let s = 15 + r() * 25, prev = null;
  while (s < p.L - 10) {
    const sec = p.sec(s);
    if (POLE_TYPES.has(sec.R) && !sec.bridge && !(p.innerFree && p.side === -1 && p.innerFree[Math.round(s / DS)] < 3)) {
      const x = D.lat(s, 1, 0.9);
      D.spr('pole', s, x, { flip: false, sway: 0 });
      if (prev) for (const o of [-0.95, -0.32, 0.32, 0.95]) {
        const pts = [];
        for (let k = 0; k <= 4; k++) { const t = k / 4; pts.push({ s: lerp(prev.s, s, t), x: lerp(prev.x, x, t) + o, y: 10.2 - Math.sin(Math.PI * t) * 0.9 }); }
        D.wire(pts);
      }
      prev = { s, x };
    } else prev = null;
    s += 40 + r() * 6;
  }
}
// ---------- the little white delineator posts with red reflectors, every 8 m along the open road ----------
const POST_TYPES = new Set(['grass', 'farm', 'orchard', 'hills', 'mountain', 'fishpond', 'industrial', 'beach', 'cliff', 'riverbed']);
function postLine(D) {
  const p = D.p;
  for (let s = 4; s < p.L - 4; s += 6) {
    const sec = p.sec(s); if (sec.bridge || sec.fork) continue;
    for (const sg of [-1, 1]) { const t = sg > 0 ? sec.R : sec.L; if (POST_TYPES.has(t)) D.spr('post', s, D.lat(s, sg, 0.35), { flip: sg > 0, sway: 0, collide: false }); }
  }
}
// ---------- the yellow chevron boards on the outside of every sharp bend, and a warning sign before it ----------
function curveSigns(D) {
  const p = D.p;
  p.secs.forEach((sec, j) => {
    const k = sec.k || 0; if (Math.abs(k) < 0.0019 || sec.fork || sec.diverge) return;
    const s0 = p.secStartS[j], s1 = j + 1 < p.secs.length ? p.secStartS[j + 1] : p.L, out = k > 0 ? -1 : 1;
    const type = out > 0 ? sec.R : sec.L, walled = /^(slope|cut|tunnel|gorge)$/.test(type); if (type === 'city' || type === 'town' || type === 'harbor') return;
    D.spr(k > 0 ? 'curve#1' : 'curve#0', s0 - 60, D.lat(s0 - 60, 1, 0.8), { flip: false }); if (s0 > 90) D.word('慢', s0 - 78);
    for (let s = s0 + (s1 - s0) * 0.22; s < s0 + (s1 - s0) * 0.8; s += 26) D.spr(k > 0 ? 'chev#1' : 'chev#0', s, D.lat(s, out, walled ? 0.36 : 0.5), walled ? { flip: false, collide: true, scale: 0.72, abs: true, y: 0 } : { flip: false, collide: true });
  });
}
