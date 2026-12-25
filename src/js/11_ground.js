// ===================== the land beside the road: its shape and what covers it, per side type =====================
// Every side type has a profile (metres out from the paving -> height over the road), a water level, and bands of
// ground pictures. The land is a mesh of cross-sections 2 m apart; between two types it is blended smoothly.
const LD = [0, 0.04, 0.5, 1, 1.6, 2.4, 3.4, 4.6, 6, 8, 9.5, 10.2, 13.5, 17, 22, 28, 36, 48, 64, 90, 138, 144, 200, 320, 520, 900];
const LK = LD.length, LC = LK * 2 + 3;       // columns: left far..near, three on the road, right near..far
const FLAT = [[0, 0], [900, 0]];
const DITCH = [[0, 0], [1.6, -0.08], [2.4, -0.5], [3.4, -0.55], [4.6, -0.2], [6, -0.1], [200, 0.2], [900, 4]];
// na: near roughness (m), nb: far roughness (m); wl: water level (m under the road); sea: 0 none 1 sea 2 bay 3 harbour 4 pond 5 river 6 lake 7 salt; foam: surf strength
const SIDES = {
  cut: { p: [[0, 0], [0.5, 0], [1, 4.2], [900, 4.2]], b: [[0.5, 'concrete', 4], [1e9, 'concrete', 6]] },
  tunnel: { p: [[0, 0], [0.5, 0], [1, 6.5], [900, 30]], b: [[1e9, 'concrete', 4]] },
  grass: { p: [[0, 0], [1.6, -0.05], [3.4, -0.3], [6, -0.1], [28, 0.4], [138, 2], [320, 8], [900, 26]], na: 0.35, nb: 10, b: [[0.7, 'verge', 6], [1.9, 'grassdirt', 7], [1e9, 'grass', 8]] },
  farm: { p: DITCH, na: 0.1, nb: 4, b: [[0.8, 'verge', 6], [3.8, 'grass', 7], [36, 'crop', 9], [40, 'grass', 8], [90, 'ripe', 9], [96, 'dirt', 8], [200, 'crop', 9], [1e9, 'grass', 9]] },
  orchard: { p: [[0, 0], [1.6, -0.05], [3.4, -0.25], [6, 0.1], [36, 1.4], [138, 7], [320, 22], [900, 60]], na: 0.3, nb: 14, b: [[0.8, 'verge', 6], [2, 'grassdirt', 7], [1e9, 'grass', 8]] },
  hills: { p: [[0, 0], [1.6, 0], [3.4, 0.35], [6, 1.1], [13.5, 3.4], [28, 8], [48, 15], [90, 29], [138, 42], [200, 54], [320, 70], [520, 88], [900, 110]], na: 1.2, nb: 26, b: [[0.8, 'verge', 6], [2, 'grassdirt', 7], [9, 'grass', 8], [1e9, 'scrub', 9]] },
  mountain: { p: [[0, 0], [1.6, 0], [2.4, 0.5], [4.6, 2.2], [10.2, 7], [22, 17], [48, 37], [90, 66], [138, 92], [200, 120], [320, 160], [520, 200], [900, 250]], na: 2, nb: 46, b: [[0.8, 'verge', 6], [1.6, 'grassdirt', 7], [5, 'grass', 8], [1e9, 'scrub', 9]] },
  slope: { p: [[0, 0], [0.5, 0], [1, 1.35], [2.4, 1.7], [4.6, 3.4], [10.2, 8.4], [22, 19], [48, 40], [90, 64], [200, 98], [320, 116], [900, 150]], na: 1.4, nb: 34, b: [[1, 'verge', 6], [3, 'grassdirt', 7], [1e9, 'scrub', 9]] },
  city: { p: [[0, 0], [0.04, 0.16], [900, 0.16]], b: [[0.36, 'slab', 7], [4.4, 'paving', 7], [1e9, 'concrete', 9]] },
  town: { p: [[0, 0], [0.04, 0.14], [900, 0.14]], b: [[0.36, 'slab', 7], [5, 'redpave', 8], [1e9, 'concrete', 9]] },
  plaza: { p: [[0, 0], [0.04, 0.16], [36, 0.16], [90, 0.3], [900, 14]], nb: 5, b: [[0.36, 'slab', 7], [30, 'slab', 9], [34, 'redpave', 8], [1e9, 'grass', 8]] },
  industrial: { p: [[0, 0], [1.6, 0], [900, 1]], na: 0.05, b: [[0.8, 'verge', 6], [3, 'grassdirt', 8], [14, 'gravel', 8], [1e9, 'concrete', 10]] },
  harbor: { p: [[0, 0], [0.04, 0.16], [9.5, 0.16], [10.2, -6], [138, -6], [144, 0.9], [900, 0.9]], wl: -1.7, sea: 3, foam: 0.12, b: [[0.36, 'slab', 7], [6, 'paving', 7], [9.9, 'slab', 8], [140, 'mud', 8], [1e9, 'concrete', 10]] },
  beach: { p: [[0, 0], [2.4, -0.12], [6, -0.5], [22, -1.45], [28, -1.75], [48, -3], [90, -6], [200, -10], [900, -16]], na: 0.14, wl: -1.7, sea: 1, foam: 1, b: [[1, 'verge', 6], [2.6, 'grassdirt', 7], [1e9, 'sand', 8]] },
  bay: { p: [[0, 0], [2.4, -0.15], [6, -0.7], [22, -1.7], [28, -2.1], [48, -3], [90, -5], [200, -9], [900, -16]], na: 0.12, wl: -1.95, sea: 2, foam: 0.9, b: [[1.4, 'grass', 7], [2.6, 'slab', 7], [1e9, 'sand', 8]] },
  shore: { p: [[0, 0], [1.6, 0], [2.4, -0.3], [4.6, -1.5], [8, -3.3], [13.5, -4.9], [22, -6.5], [64, -12], [900, -24]], na: 0.7, wl: -4.4, sea: 1, foam: 1, b: [[1.8, 'grass', 7], [4, 'scrub', 7], [5.4, 'sand', 8], [1e9, 'rockshelf', 9]] },
  cliff: { p: [[0, 0], [2.4, 0], [3.4, -0.9], [6, -4.6], [10.2, -8.2], [17, -10.8], [28, -14], [90, -24], [900, -40]], na: 1.2, wl: -9.2, sea: 1, foam: 1, b: [[1, 'verge', 6], [3, 'grass', 7], [5.4, 'scrub', 7], [1e9, 'rockshelf', 10]] },
  water: { p: [[0, 0], [1, -0.05], [1.6, -0.3], [2.4, -1.4], [3.4, -2.2], [200, -4], [320, 1.2], [900, 12]], wl: -0.95, sea: 6, foam: 0.1, b: [[1.4, 'grass', 7], [3, 'pebble', 7], [240, 'mud', 8], [1e9, 'grass', 9]] },
  waterB: { p: [[0, 0], [0.04, -1.4], [0.5, -14], [200, -14], [320, -5], [900, 6]], wl: -8, sea: 1, foam: 0.15, b: [[0.5, 'concrete', 6], [240, 'mud', 8], [1e9, 'grass', 9]] },
  riverbed: { p: [[0, 0], [0.04, -1.4], [0.5, -9], [320, -9], [520, 0], [900, 10]], na: 1.6, wl: -9.2, sea: 5, foam: 0.1, b: [[0.5, 'concrete', 6], [340, 'gravel', 9], [1e9, 'grass', 9]] },
  fishpond: { p: [[0, 0], [1.6, 0], [3.4, 0], [4.6, -0.3], [6, -1.8], [28, -1.8], [36, 0.05], [48, -1.8], [64, -1.8], [90, 0.1], [900, 3]], wl: -0.75, sea: 4, foam: 0, b: [[0.8, 'verge', 6], [3, 'grass', 7], [28, 'dirt', 7], [42, 'grassdirt', 7], [64, 'dirt', 7], [1e9, 'grass', 8]] },
  milkfish: { p: [[0, 0], [1.6, 0], [2.4, -0.1], [3.4, -1.7], [36, -1.8], [48, -1.7], [64, 0.05], [90, -1.7], [200, -1.7], [320, 0.3], [900, 3]], wl: -0.7, sea: 4, foam: 0, b: [[0.8, 'verge', 6], [2.8, 'grassdirt', 7], [48, 'dirt', 7], [72, 'grassdirt', 7], [1e9, 'dirt', 8]] },
  paddy: { p: [[0, 0], [1.6, -0.08], [2.4, -0.5], [3.4, -0.55], [4.6, -0.35], [320, -0.35], [900, 6]], nb: 4, b: [[0.8, 'verge', 6], [3.8, 'grass', 7], [46, 'paddy', 10], [48, 'grass', 8], [120, 'ripe', 9], [124, 'grass', 8], [1e9, 'paddy', 11]] },
  salt: { p: [[0, 0], [1.6, -0.05], [2.4, -0.3], [900, -0.3]], b: [[0.8, 'verge', 6], [2, 'grassdirt', 7], [3, 'mud', 7], [1e9, 'salt', 14]] },
  tea: { p: [[0, 0], [1.6, 0], [3.4, 0.7], [10.2, 2.8], [28, 8], [64, 18], [138, 34], [320, 62], [900, 120]], na: 0.5, nb: 24, b: [[0.8, 'verge', 6], [2.6, 'grass', 7], [120, 'tea', 8], [1e9, 'scrub', 9]] },
  daylily: { p: [[0, 0], [1.6, 0], [3.4, 0.5], [10.2, 2], [28, 6], [64, 15], [138, 32], [320, 66], [900, 130]], na: 0.5, nb: 26, b: [[0.8, 'verge', 6], [2, 'grass', 7], [150, 'daylily', 8], [1e9, 'scrub', 9]] },
  cabbage: { p: [[0, 0], [1.6, 0], [3.4, 0.6], [10.2, 2.4], [28, 7], [64, 16], [138, 32], [320, 66], [900, 140]], na: 0.4, nb: 28, b: [[0.8, 'verge', 6], [2.2, 'grassdirt', 7], [130, 'cabbage', 8], [1e9, 'scrub', 9]] },
  pineapple: { p: DITCH, na: 0.15, nb: 8, b: [[0.8, 'verge', 6], [3.8, 'grass', 7], [150, 'pineapple', 8], [1e9, 'grass', 9]] },
  cane: { p: DITCH, na: 0.1, nb: 4, b: [[0.8, 'verge', 6], [3.8, 'grassdirt', 7], [160, 'cane', 9], [1e9, 'grass', 9]] },
  highland: { p: [[0, 0], [1, 0], [3.4, -0.2], [10.2, 0.8], [28, 3.4], [64, 10], [138, 24], [320, 60], [900, 130]], na: 0.7, nb: 30, b: [[1, 'gravel', 6], [2.2, 'grassdirt', 7], [1e9, 'meadow', 9]] },
  gorge: { p: [[0, 0], [1, 0], [1.6, 13], [6, 22], [17, 44], [48, 88], [90, 118], [900, 190]], na: 2, nb: 30, b: [[1.3, 'marblescree', 6], [14, 'marblescree', 12], [1e9, 'scrub', 10]] },
  gorgeD: { p: [[0, 0], [1.6, 0], [2.4, -1.4], [4.6, -9], [9.5, -21], [17, -25.5], [28, -26.5], [36, -24], [48, -8], [64, 26], [90, 74], [200, 130], [900, 190]], na: 1.6, nb: 26, wl: -24.8, sea: 5, foam: 0.25, b: [[1.6, 'marblescree', 6], [56, 'marblescree', 12], [1e9, 'scrub', 10]] },
  lake: { p: [[0, 0], [1.6, 0], [3.4, -0.7], [6, -1.7], [13.5, -3], [90, -12], [320, -12], [520, 24], [900, 130]], na: 0.2, nb: 26, wl: -1.5, sea: 6, foam: 0.12, b: [[0.8, 'verge', 6], [2.6, 'grass', 7], [320, 'pebble', 7], [1e9, 'scrub', 10]] },
  river: { p: [[0, 0], [1.6, -0.1], [3.4, -1], [6, -2.6], [10.2, -3.6], [28, -4.8], [64, -5], [90, -3.4], [138, -1], [200, 4], [320, 18], [900, 70]], na: 0.6, nb: 18, wl: -3.5, sea: 5, foam: 0.12, b: [[0.8, 'verge', 6], [3.4, 'grass', 7], [110, 'gravel', 8], [1e9, 'scrub', 9]] },
  pebble: { p: [[0, 0], [1.6, 0], [4.6, -0.9], [10.2, -2], [17, -3.4], [22, -4.6], [48, -9], [900, -26]], na: 0.3, wl: -3.3, sea: 1, foam: 1, b: [[1.6, 'grass', 7], [1e9, 'pebble', 8]] },
  mudflat: { p: [[0, 0], [1.6, 0], [3.4, -0.6], [10.2, -1.1], [48, -1.35], [90, -1.7], [200, -3], [900, -9]], na: 0.32, wl: -1.32, sea: 1, foam: 0.12, b: [[2, 'grass', 7], [3, 'grassdirt', 7], [1e9, 'mud', 9]] },
};
const SIDE_IDS = Object.keys(SIDES), SIDE_N = SIDE_IDS.length;
SIDE_IDS.forEach((k, i) => { SIDES[k].id = i; });
const profH = (P, d) => { for (let i = 1; i < P.length; i++) if (d <= P[i][0]) { const a = P[i - 1], b = P[i]; return a[1] + (b[1] - a[1]) * (d - a[0]) / (b[0] - a[0]); } return P[P.length - 1][1]; };
// which land a section has on a side: a bridge over water is higher over it than a road beside a lagoon
function landOf(sec, sg) {
  let t = sg > 0 ? sec.R : sec.L;
  if (t === 'water' && sec.bridge) t = 'waterB';
  if (t === 'cut' && sec.tags && sec.tags.includes('tunnel')) t = 'tunnel';
  if (t === 'gorge' && sg > 0) t = 'gorgeD';
  return SIDES[t] ? t : 'grass';
}
for (const k in SIDES) { const S = SIDES[k]; S.H = LD.map((d) => profH(S.p, d)); S.wlv = S.wl == null ? -60 : S.wl; }
// ---------- the shape of one piece: heights by (row, column), water levels, everything the ground shader reads ----------
function shapeLand(p) { const g = shapeSteps(p); while (!g.next().done); }
function* shapeSteps(p) {
  const N = p.N, G = (p.land = { h: [new Float32Array(N * LK), new Float32Array(N * LK)], wl: [new Float32Array(N), new Float32Array(N)], type: [new Uint8Array(N), new Uint8Array(N)], clampD: [new Float32Array(N), new Float32Array(N)] });
  const psum = new Float64Array(N + 1), tmp = new Float32Array(N);
  const blur = (src, get, put, rad) => { for (let pass = 0; pass < 2; pass++) { psum[0] = 0; for (let i = 0; i < N; i++) psum[i + 1] = psum[i] + (pass ? tmp[i] : get(i)); for (let i = 0; i < N; i++) { const r = Math.min(rad, i, N - 1 - i), a = i - r, b = i + r + 1; tmp[i] = (psum[b] - psum[a]) / (b - a); } } for (let i = 0; i < N; i++) put(i, tmp[i]); };
  for (let q = 0; q < 2; q++) {
    const sg = q ? 1 : -1, H = G.h[q], T = new Array(p.secs.length);
    for (let j = 0; j < p.secs.length; j++) T[j] = SIDES[landOf(p.secs[j], sg)];
    // the stage before this one: its last land carries over the seam
    const PT = p.parent ? SIDES[landOf(p.parent.secs[p.parent.secs.length - 1], sg)] : T[0];
    for (let i = 0; i < N; i++) { const t = T[p.SEC[i]]; G.type[q][i] = t.id; G.wl[q][i] = t.wlv; G.clampD[q][i] = p.innerFree && sg === -p.side ? Math.max(0.02, p.innerFree[i]) : 900; }
    // water: a neighbour with no water of its own takes the level of the next one, so a shore ends in the land and not in the air
    { const W = G.wl[q]; let lastW = null; for (let i = 0; i < N; i++) { if (W[i] > -50) lastW = W[i]; else if (lastW != null && i > 0) W[i] = NaN, tmp[i] = lastW; else W[i] = NaN, tmp[i] = NaN; } let nextW = null, dn = 1e9, dp = 1e9; const nx = new Float32Array(N), ndx = new Float32Array(N); for (let i = N - 1; i >= 0; i--) { if (!Number.isNaN(W[i])) { nextW = W[i]; dn = 0; } else dn++; nx[i] = nextW == null ? NaN : nextW; ndx[i] = dn; } for (let i = 0; i < N; i++) { if (!Number.isNaN(W[i])) { dp = 0; continue; } dp++; const a = tmp[i], b = nx[i]; let v = Number.isNaN(a) ? b : Number.isNaN(b) ? a : dp < ndx[i] ? a : b; if (Number.isNaN(v)) v = -60; W[i] = v - Math.max(0, Math.min(dp, ndx[i]) - 60) * 0.05; } }
    blur(null, (i) => G.wl[q][i], (i, v) => { G.wl[q][i] = v; }, 8);
    for (let c = 0; c < LK; c++) {
      yield; const d = LD[c], rad = d < 0.03 ? 0 : Math.round(clamp(7 + d * 0.16, 7, 60));
      const raw = (i) => T[p.SEC[i]].H[c];
      if (rad) blur(null, raw, (i, v) => { H[i * LK + c] = v; }, rad); else for (let i = 0; i < N; i++) H[i * LK + c] = 0;
      if (d > 1.7) { // roughness, blended the same way
        const kn = sstep(clamp((d - 1.7) / 10, 0, 1)), kf = sstep(clamp((d - 40) / 260, 0, 1));
        const na = new Float32Array(N), nb = new Float32Array(N);
        blur(null, (i) => T[p.SEC[i]].na || 0, (i, v) => { na[i] = v; }, rad); blur(null, (i) => T[p.SEC[i]].nb || 0, (i, v) => { nb[i] = v; }, rad);
        for (let i = 0; i < N; i++) { const s = p.gS + i * DS, sd = sg * (d + 30); let v = 0; if (na[i] > 0.01) v += (vnoise2(s / 13 + 91, sd / 7) * 0.6 + vnoise2(s / 37 + 7, sd / 19) * 0.9 - 0.72) * na[i] * kn * (1 + d * 0.02); if (nb[i] > 0.01 && kf > 0) v += (vnoise2(s / 210 + 3, sd / 170) * 0.7 + vnoise2(s / 80 + 41, sd / 90) * 0.35 - 0.5) * nb[i] * kf * 2; H[i * LK + c] += v; }
      }
    }
    // the inside of a bend is laid back, so the road can be read a good way ahead: nothing stands in the line of sight
    { yield; const M = new Float32Array(N), R = Math.round(56 / DS), K = new Float32Array(N); for (let i = 0; i < N; i++) { const k = p.curv(i * DS) * sg; K[i] = k > 0 ? k : 0; } for (let i = 0; i < N; i++) { let m = 0; for (let j = Math.max(0, i - R); j <= Math.min(N - 1, i + R); j += 4) m = Math.max(m, K[j]); M[i] = m * 4100; } blur(null, (i) => M[i], (i, v) => { M[i] = v; }, 14);
      for (let i = 0; i < N; i++) { const m = M[i]; if (m < 1.5) continue; const t = T[p.SEC[i]]; if (t === SIDES.cut || t === SIDES.tunnel) continue; for (let c = 1; c < LK; c++) { const d = LD[c], cap = (t === SIDES.slope ? 1.7 : 0.55) + Math.max(0, d - m) * 0.75, j = i * LK + c; if (H[j] > cap) H[j] = cap; } } yield; }
    // the back of every range comes down to the plain again: seen from round a bend it is a mountain, not a slab in the air
    for (let i = 0; i < N; i++) { const j = i * LK + LK - 1; H[j] = Math.min(H[j], -16); }
    // the first stretch carries on from the parent's land
    if (PT !== T[0]) for (let i = 0; i < Math.min(N, 60); i++) { const t = sstep(i / 60); for (let c = 1; c < LK; c++) H[i * LK + c] = lerp(c === LK - 1 ? -16 : PT.H[c], H[i * LK + c], t); }
    // between two roads that have only just parted the ground is level
    if (p.innerFree && sg === -p.side) for (let i = 0; i < N; i++) { const f = p.innerFree[i], k = sstep(clamp((f - 12) / 60, 0, 1)); if (k < 1) { for (let c = 1; c < LK; c++) H[i * LK + c] *= k; G.wl[q][i] = lerp(-30, G.wl[q][i], k); } }
    yield; yield* shareLand(p, q, sg, G, H, blur);
  }
}
// Where the road comes back near itself (or near the road it parted from) the country between is shared out: each stretch
// owns the ground nearer to it than to any other, and the two halves meet at one height in the middle.
function* shareLand(p, q, sg, G, H, blur) {
  const N = p.N, C = [], put = (f, s0, a, b) => { for (let j = Math.max(0, a / DS | 0); j < Math.min(f.N, b / DS); j += 8) C.push(f.X[j], f.Z[j], f.Y[j], s0 + j * DS, 0); };
  put(p, 0, 0, p.L); if (p.parent) put(p.parent, -p.parent.L, p.parent.L - 2500, p.parent.L); for (const c of p.children.length ? p.children : p.next ? [p.next] : []) put(c, p.L, 0, 2500);
  if (p.parent && p.side) for (const c of p.parent.children) if (c !== p) { const n = C.length; put(c, 0, 0, 1900); for (let k = n + 4; k < C.length; k += 5) C[k] = 1; }
  const M = new Float32Array(N).fill(5000), T = new Float32Array(N), n4 = Math.ceil(N / 4), m4 = new Float32Array(n4), t4 = new Float32Array(n4);
  for (let a = 0; a < n4; a++) {
    if (a % 60 === 0) yield; const i = Math.min(N - 1, a * 4), h = p.H[i], rx = Math.cos(h) * sg, rz = Math.sin(h) * sg, x = p.X[i], z = p.Z[i], s = i * DS; let m = 5000, t = 0;
    for (let k = 0; k < C.length; k += 5) { const ds = C[k + 4] ? C[k + 3] + s : Math.abs(C[k + 3] - s); if (ds < 300 || ds > 2500 && !C[k + 4] || C[k + 4] && s > 1900) continue; const dx = C[k] - x, dz = C[k + 1] - z, r = dx * rx + dz * rz; if (r <= 1) continue; const d = (dx * dx + dz * dz) / (2 * r); if (d < m) { m = d; t = (C[k + 2] - p.Y[i]) / 2; } }
    m4[a] = m; t4[a] = t;
  }
  for (let i = 0; i < N; i++) { const a = i >> 2; let m = 5000; for (let b = Math.max(0, a - 5); b <= Math.min(n4 - 1, a + 5); b++) m = Math.min(m, m4[b]); M[i] = Math.max(14, m); T[i] = t4[a]; }
  blur(null, (i) => M[i], (i, v) => { M[i] = v; }, 10); blur(null, (i) => T[i], (i, v) => { T[i] = v; }, 24); yield;
  for (let i = 0; i < N; i++) {
    const m = Math.min(M[i], G.clampD[q][i]); if (m > 1400) continue; const w = G.wl[q][i]; let t = clamp(T[i], -m * 0.3, m * 0.3); if (w > -50) t = m > 350 ? Math.min(t, w - 2) : Math.max(t, w + 0.6);
    for (let c = 1; c < LK; c++) { const j = i * LK + c, e = LD[c] / m; if (e > 0.35) H[j] = lerp(H[j], t, sstep(clamp((e - 0.35) / 0.6, 0, 1))); }
    H[i * LK + LK - 1] = m < 900 ? t - 45 : Math.min(H[i * LK + LK - 1], -16); G.clampD[q][i] = Math.min(G.clampD[q][i], m);
  }
}
// the height of the ground (or the water over it) at s, x metres from the middle of the road
function landAt(p, s, x, bare) {
  const G = p.land; if (!G) return 0;
  const i = clamp(Math.round(s / DS), 0, p.N - 1), oL = p.outerL(i), oR = p.outerR(i); if (x >= oL && x <= oR) return 0;
  const q = x > oR ? 1 : 0; let d = q ? x - oR : oL - x; d = Math.min(d, G.clampD[q][i]);
  let c = 0; while (c < LK - 2 && LD[c + 1] < d) c++;
  const t = clamp((d - LD[c]) / (LD[c + 1] - LD[c]), 0, 1), h = lerp(G.h[q][i * LK + c], G.h[q][i * LK + c + 1], t);
  return bare ? h : Math.max(h, G.wl[q][i]);
}
const waterAt = (p, s, x) => { const G = p.land, i = clamp(Math.round(s / DS), 0, p.N - 1), q = x > 0 ? 1 : 0; return G.wl[q][i] - landAt(p, s, x, true); };
