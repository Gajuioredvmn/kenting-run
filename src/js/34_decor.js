// ===================== decorating a piece: roadside life per side type, then what each tag asks for =====================
// Arcade rhythm: a feature right at the road edge every so often (a palm, a tree group, a hedge of bougainvillea),
// undergrowth in between, clusters set back, a tree line further out, big trees on the far hills.
// near: [every m, kinds, offset range]; under: [chance per 2 m, kinds, offset]; mid: [every m, kinds, offsets, count]; far / hill: [every m, kinds, offsets]
const LIFE = {
  grass: { near: [8, ['palm', 'palm', 'banyan', 'mango', 'betel', 'bougain'], [1.0, 3.5]], under: [0.45, ['bush', 'tuft', 'tuft', 'flowers', 'hibiscus'], [0.3, 7]], mid: [24, ['banyan', 'mango', 'casuarina', 'betel', 'palm'], [7, 24], [3, 6]], far: [9, ['banyan', 'casuarina', 'mango', 'betel'], [30, 120]], hill: [12, ['banyan', 'casuarina'], [120, 380]] },
  farm: { near: [9, ['betel', 'betel', 'banana', 'mango'], [1.0, 3]], under: [0.32, ['tuft', 'tuft', 'flowers'], [0.3, 4]], mid: [34, ['farmhouse', 'tinhouse', 'banana', 'betel'], [12, 44], [1, 3]], far: [11, ['betel', 'banyan', 'casuarina'], [40, 140]], hill: [16, ['banyan', 'casuarina', 'betel'], [140, 420]] },
  orchard: { near: [9, ['mango', 'mango', 'banana', 'betel'], [1.2, 3.5]], under: [0.38, ['tuft', 'bush', 'flowers'], [0.3, 4]], mid: [9, ['mango', 'mango', 'netrow'], [7, 40], [2, 4]], far: [10, ['mango', 'banyan', 'betel'], [44, 140]], hill: [14, ['banyan', 'mango'], [140, 400]] },
  hills: { near: [9, ['banyan', 'mango', 'palm', 'casuarina', 'bougain'], [1.0, 3.5]], under: [0.5, ['bush', 'tuft', 'tuft', 'rock', 'flowers'], [0.3, 6]], mid: [20, ['banyan', 'mango', 'casuarina', 'betel'], [6, 30], [4, 8]], far: [5, ['banyan', 'casuarina', 'mango'], [26, 110]], hill: [6, ['banyan', 'casuarina'], [110, 360]] },
  // the high country: cypress, hemlock, camphor — nothing that grows on the plain
  mountain: { near: [9, ['hemlock', 'casuarina', 'bush', 'rock'], [1.0, 3.2]], under: [0.55, ['bush', 'tuft', 'rock', 'tuft'], [0.3, 5]], mid: [16, ['camphor', 'hemlock', 'casuarina', 'cypress'], [12, 30], [4, 7]], far: [4, ['cypress', 'casuarina'], [20, 100]], hill: [5, ['cypress', 'hemlock'], [100, 380]] },
  city: { near: [0], under: [0.06, ['walkers'], [1, 4]] },
  slope: { near: [0] }, shore: { near: [0] }, bay: { near: [0] },
  town: { near: [0], under: [0.07, ['walkers', 'scooters'], [0.6, 3]] },
  industrial: { near: [14, ['casuarina', 'bush', 'casuarina', 'planter'], [1.0, 4]], under: [0.3, ['tuft', 'tuft', 'bush'], [0.3, 6]], mid: [30, ['tinhouse', 'tank', 'stack', 'casuarina', 'boxes'], [26, 44], [1, 2]], far: [22, ['casuarina', 'banyan'], [60, 160]] },
  harbor: { near: [0], mid: [34, ['boxes', 'mast', 'tank'], [26, 40], [1, 1]] },
  beach: { near: [9, ['palm', 'palm', 'pandanus', 'casuarina'], [0.8, 3.5]], under: [0.16, ['tuft', 'rock'], [0.3, 4]], mid: [60, ['umbrella', 'walkers'], [10, 20], [1, 3]] },
  cliff: { near: [12, ['palm', 'bush'], [0.5, 2]], under: [0.34, ['tuft', 'bush', 'rock'], [0.2, 2.5]], mid: [18, ['rock', 'rock'], [5, 17], [2, 4]] },
  water: { far: [12, ['mangrove', 'reeds'], [240, 300]], hill: [20, ['banyan', 'casuarina'], [290, 460]] },
  riverbed: { under: [0.1, ['reeds', 'rock'], [10, 360]] },
  fishpond: { near: [9, ['betel', 'betel', 'palm'], [1.0, 3]], under: [0.3, ['tuft', 'reeds'], [0.3, 4]], far: [14, ['betel', 'banyan'], [80, 170]] },
  plaza: { near: [0], under: [0.12, ['walkers', 'planter', 'crowd'], [2, 20]], mid: [30, ['planter', 'umbrella', 'stall'], [4, 18], [1, 2]] },
};
const NO_COLLIDE = new Set(['walkers', 'scooters', 'umbrella', 'tuft', 'flowers', 'bush', 'hedge']);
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
    yield; D.sec = sec;
    for (const t of sec.tags || []) if (TAGS[t]) { TAGS[t](D, s0, s1, sec); yield; }
  }
  D.sec = null; yield;
  D.finish();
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
