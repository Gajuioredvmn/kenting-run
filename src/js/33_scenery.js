// ===================== scenery records on a piece: pictures, faces, wires, colliders =====================
// A sprite is a picture stood up beside the road, square to the driver; a face is a picture laid on a plane given by
// its corners in road space (along, aside, up): house fronts, rails, walls, ships' sides, tunnel linings.
const BUCKET = 8;
const RAIL_TEX = {     // repeat length (m), height (m), solid: a wall to the car
  guard: { t: 'r_guard', L: 4, solid: true }, concrete: { t: 'r_concrete', L: 4, solid: true, back: 1 }, parapet: { t: 'r_parapet', L: 4, solid: true, back: 1 }, railing: { t: 'r_railing', L: 2.4, solid: true },
  fence: { t: 'r_fence', L: 3 }, hedge: { t: 'r_hedge', L: 2.4 }, kerb: { t: 'r_kerb', L: 2 }, kerbg: { t: 'r_kerbg', L: 2 }, stonewall: { t: 'r_stonewall', L: 3, solid: true }, balustrade: { t: 'r_balustrade', L: 2.4, solid: true },
  cutwall: { t: 'r_cutwall', L: 4, solid: true }, tunnelwall: { t: 'r_tunnelwall', L: 4, solid: true }, marble: { t: 'r_marble', L: 8, solid: true }, seawall: { t: 'r_seawall', L: 4, solid: true },
};
// what may be mirrored for variety: growing things, stones and people — never anything with writing on it
const FLIP_OK = /^(bamboo|banana|banyan|betel|bougain|bush|camphor|cane|casuarina|coral|cypress|dune|flame|flowers|hemlock|hibiscus|hill|knoll|mango|mangrove|palm|pandanus|reeds|rock|royal|sakura|searock|shade|terminalia|tuft|tung|planter|walkers|ped|umbrella|pole|crop|tea|rice)(#|$)/;
const WATER_OK = /^(sight_\w+|curve|chev|lamp1|lamp2|lampC|lampK|pole|dppylon|nuke|station|grandstand|dune|pier2|searock|sailboat|fishboat|lakeboat|ferry|oysters|aerator|mangrove|reeds|coral|tetra|boardwalk|jetski|yehliurocks|flyrock|sailrock|frogrock|catrock|queenhead|jialeshui|windmill|rock|egrets|kingboat|harborbridge|loversbridge|sanxiantai|crystalchurch|t_ship|mingrass|mast|shuishe|dam|kite|balloon|gondola|buddha|pagodas|lighthouse|cijinlight|fuguijiao)(#|$)/;
const inWater = (p, s, x) => waterAt(p, s, x) > 0.12;
class Deco {
  constructor(p) { this.p = p; this.rnd = mulberry(p.seed ^ 0x9e3779b9); if (!p.land) shapeLand(p); p.faces = []; }
  // lateral x of a point `off` metres beyond the paved edge on side sg (+1 right, -1 left)
  lat(s, sg, off) { const f = clamp(s, 0, this.p.L) / DS, i = Math.min(this.p.N - 2, Math.floor(f)), t = f - i; return sg > 0 ? lerp(this.p.outerR(i), this.p.outerR(i + 1), t) + off : lerp(this.p.outerL(i), this.p.outerL(i + 1), t) - off; }
  spr(name, s, x, o) {
    o = o || {};
    if (s < 0 || s > this.p.L) return null;
    const nm = SPR[name] ? name : pickVar(name, this.rnd);
    if (!nm) { (Deco.missing = Deco.missing || {})[name] = 1; return null; }
    const S = SPR[nm], sc = o.scale || 1;
    if (this.p.gaps && !o.landmark) for (const g of this.p.gaps) if (s >= g[0] && s <= g[1] && (g[2] < 0 ? x < 0 : x > 0)) return null;
    if (this.p.innerFree) {
      const i = Math.round(clamp(s, 0, this.p.L) / DS), sg = x < 0 ? -1 : 1;
      if (sg === -this.p.side) { const edge = sg < 0 ? this.p.outerL(i) : this.p.outerR(i), d = sg < 0 ? edge - x : x - edge; if (d + (S.ww * sc * (o.sx || 1)) / 2 > this.p.innerFree[i]) return null; }
    }
    // nor does anything stand beyond this road's own share of the land
    if (!o.landmark && !o.onroad && this.p.land) { const i = Math.round(clamp(s, 0, this.p.L) / DS), q = x > 0 ? 1 : 0, d = q ? x - this.p.outerR(i) : this.p.outerL(i) - x; if (d > 14 && d > this.p.land.clampD[q][i] - 4) return null; }
    // nothing big hangs over the paving: it is set back until it clears the edge
    if (!o.onroad && S.ww * sc > 5 && !S.sway && (o.y || 0) < 3) { const w = S.ww * sc * (o.sx || 1), i = Math.round(s / DS), L = this.p.outerL(i), R = this.p.outerR(i), ax = o.flip ? 1 - S.ax : S.ax; if (x > 0) x = Math.max(x, R + 0.4 + ax * w); else x = Math.min(x, L - 0.4 - (1 - ax) * w); }
    // and only what belongs in water stands in it
    if (!o.onroad && !o.abs && (o.y || 0) < 1 && this.p.land && !WATER_OK.test(S.name) && inWater(this.p, s, x)) { if (Deco.wet) Deco.wet[S.name.split('#')[0]] = (Deco.wet[S.name.split('#')[0]] || 0) + 1; return null; }
    const g = o.onroad || o.abs ? 0 : landAt(this.p, s, x);
    this.p.sprites.push({ s, x, id: S.id, sc, flip: o.flip != null ? !!o.flip : FLIP_OK.test(S.name) && this.rnd() < 0.5, y: (o.y || 0) + g, sway: o.sway != null ? o.sway : S.sway, ph: this.rnd(), sx: o.sx || 1, lm: o.landmark ? 1 : 0, sh: o.shadow === false || (o.y || 0) > 0.5 ? 0 : 1, lit: o.lit == null ? 1 : o.lit });
    if (S.collide > 0 && o.collide !== false) this.collide(s, x + (0.5 - S.ax) * S.ww * sc, Math.min(1.6, (S.ww * sc * (o.sx || 1) * S.collide) / 2) + 0.15, 0.6, o.kind || 'solid');
    return S;
  }
  // level the land for something to stand on: within `half` metres along, from d0 to d1 out
  terrace(s, sg, half, d0, d1, h) {
    const p = this.p, H = p.land.h[sg > 0 ? 1 : 0], W = p.land.wl[sg > 0 ? 1 : 0], i0 = Math.round(s / DS), c0 = LD.findIndex((d) => d >= d0), base = h != null ? h : clamp(landAt(p, s, this.lat(s, sg, d0 + 2), true), -0.35, 2.5);
    for (let i = Math.max(0, i0 - Math.ceil((half + 14) / DS)); i <= Math.min(p.N - 1, i0 + Math.ceil((half + 14) / DS)); i++) { const e = Math.abs(i - i0) * DS - half, k = e <= 0 ? 1 : sstep(clamp(1 - e / 14, 0, 1)); for (let c = Math.max(1, c0); c < LK; c++) { if (LD[c] > d1 + 14) break; const kd = LD[c] <= d1 ? 1 : sstep(clamp(1 - (LD[c] - d1) / 14, 0, 1)); H[i * LK + c] = lerp(H[i * LK + c], base, k * kd); } }
  }
  // a face from four corners [s, x, y], named by the picture's own corners: top-left, top-right, bottom-right, bottom-left
  face(name, tl, tr, br, bl, o) {
    o = o || {}; const S = SPR[name] || SPR[pickVar(name, this.rnd)]; if (!S) { (Deco.missing = Deco.missing || {})[name] = 1; return; }
    if (this.p.gaps && !o.landmark) for (const g of this.p.gaps) if (tl[0] >= g[0] && tl[0] <= g[1] && (g[2] < 0 ? tl[1] < 0 : tl[1] > 0)) return;
    this.p.faces.push({ S, v: [tl, tr, br, bl], u0: o.u0 || 0, u1: o.u1 == null ? 1 : o.u1, v0: o.v0 || 0, v1: o.v1 == null ? 1 : o.v1, lit: o.lit == null ? 1 : o.lit, glow: o.glow || 0, s: Math.min(tl[0], tr[0], br[0]) });
  }
  // a picture run along the road from s0 to s1, cut into short lengths so it follows the bends; off may be a number or f(s)
  along(name, s0, s1, sg, off, y0, y1, o) {
    o = o || {}; s0 = Math.max(0, s0); s1 = Math.min(this.p.L, s1); if (s1 - s0 < 0.2) return;
    const F = typeof off === 'function' ? off : () => off, n = Math.max(1, Math.ceil((s1 - s0) / (o.cut || 4))), u0 = o.u0 || 0, u1 = o.u1 == null ? 1 : o.u1, G = o.ground;
    for (let k = 0; k < n; k++) {
      const a = lerp(s0, s1, k / n), b = lerp(s0, s1, (k + 1) / n), ua = lerp(u0, u1, k / n), ub = lerp(u0, u1, (k + 1) / n), xa = this.lat(a, sg, F(a)), xb = this.lat(b, sg, F(b)), ga = G ? landAt(this.p, a, xa) : 0, gb = G ? landAt(this.p, b, xb) : 0;
      // on the left the near end is the picture's left, on the right it is its right
      if (sg < 0) this.face(name, [a, xa, y1 + ga], [b, xb, y1 + gb], [b, xb, y0 + gb], [a, xa, y0 + ga], Object.assign({}, o, { u0: ua, u1: ub }));
      else this.face(name, [b, xb, y1 + gb], [a, xa, y1 + ga], [a, xa, y0 + ga], [b, xb, y0 + gb], Object.assign({}, o, { u0: 1 - ub, u1: 1 - ua }));
    }
  }
  // the end of a building, square to the road, from off0 to off1 beyond the edge
  across(name, s, sg, off0, off1, y0, y1, o) { const a = this.lat(s, sg, off0), b = this.lat(s, sg, off1), l = Math.min(a, b), r = Math.max(a, b); this.face(name, [s, l, y1], [s, r, y1], [s, r, y0], [s, l, y0], o); }
  // a long block laid along the road: a ship, containers, a tower
  wall(s0, s1, sg, off, depth, h, tex, o) {
    o = o || {};
    if (s1 <= 0 || s0 >= this.p.L) return;
    const y = o.y || 0;
    this.along(tex, s0, s1, sg, off, y, y + h, { cut: off > 60 ? 16 : 5, lit: o.lit == null ? (sg < 0 ? 0.62 : 1.02) : o.lit, u0: o.u0, u1: o.u1, glow: o.glow });
    if (depth > 0 && o.side !== false) this.across(o.side || tex, Math.max(0, s0), sg, off, off + depth, y, y + h, { lit: 0.92, u1: o.side ? 1 : Math.min(1, depth / Math.max(1, s1 - s0)), glow: o.glow });
    if (h > 3 && off < 26) (this.p.shade = this.p.shade || []).push([s0, s1, sg, off, h]);
    if (off < 40 && o.collide !== false) for (let s = s0; s < s1; s += 6) this.collide(Math.min(s + 3, s1), this.lat(s + 3, sg, off + depth / 2), depth / 2 + 0.2, 3.2, 'wall');
  }
  // a picture laid flat on the ground beside the road, repeated every 4 m: tracks, a kerbside strip
  strip(name, s0, s1, sg, o0, o1, y) { if (!SPR[name]) return; for (let s = Math.max(0, s0); s < Math.min(this.p.L, s1) - 0.1; s += 4) { const e = Math.min(s1, s + 4, this.p.L), a = this.lat(s, sg, o0), b = this.lat(s, sg, o1), a2 = this.lat(e, sg, o0), b2 = this.lat(e, sg, o1), h = (q, x) => landAt(this.p, q, x) + 0.05, l = Math.min(a, b), r = Math.max(a, b), l2 = Math.min(a2, b2), r2 = Math.max(a2, b2), m = this.lat((s + e) / 2, sg, (o0 + o1) / 2), g = h(s, m), g2 = h(e, m); this.face(name, [e, l2, g2], [e, r2, g2], [s, r, g], [s, l, g], { landmark: true }); } }
  // a barrier along the road, one picture per repeat
  rail(s0, s1, sg, off, kind, o) {
    const T = RAIL_TEX[kind]; if (!T) return; const S = SPR[T.t] || SPR[pickVar(T.t, this.rnd)]; if (!S) return;
    s0 = Math.max(0, s0); s1 = Math.min(this.p.L, s1); const n = Math.max(1, Math.round((s1 - s0) / T.L)), L = (s1 - s0) / n, h = S.up;
    for (let k = 0; k < n; k++) this.along(SPR[T.t] ? T.t : pickVar(T.t, this.rnd), s0 + k * L, s0 + (k + 1) * L, sg, off, 0, h, { cut: 9, ground: off > 0.5, lit: sg < 0 ? 0.72 : 1.05 });
    if (T.solid && !(o && o.collide === false)) for (let s = s0; s < s1; s += 4) this.collide(Math.min(s + 2, s1), this.lat(s + 2, sg, off), 0.3, 2.2, 'wall');
    if (T.solid) (this.p.railed = this.p.railed || []).push([s0, s1, sg, off]);
  }
  wire(pts) { for (let i = 0; i + 1 < pts.length; i++) this.p.wires.push({ s: pts[i].s, x0: pts[i].x, y0: pts[i].y, s1: pts[i + 1].s, x1: pts[i + 1].x, y1: pts[i + 1].y }); }
  // clear one side of the road from s0 to s1 for a landmark
  gap(s0, s1, sg) {
    const p = this.p; (p.gaps = p.gaps || []).push([s0, s1, sg]);
    const side = (x) => (sg < 0 ? x < 0 : x > 0);
    p.sprites = p.sprites.filter((q) => q.lm || !(q.s >= s0 && q.s <= s1 && side(q.x)));
    p.faces = p.faces.filter((q) => q.keep || !(q.s >= s0 && q.s <= s1 && side(q.v[0][1])) || q.S.name.startsWith('r_'));
    if (p.shade) p.shade = p.shade.filter((q) => !(q[1] > s0 && q[0] < s1 && q[2] === sg));
    p.colliders = p.colliders.filter((c) => c.kind === 'wall' && c.x1 - c.x0 < 0.8 || !(c.s1 > s0 && c.s0 < s1 && side((c.x0 + c.x1) / 2)));
  }
  collide(s, x, hx, hs, kind) { this.p.colliders.push({ s0: s - hs, s1: s + hs, x0: x - hx, x1: x + hx, kind: kind || 'solid' }); }
  // where the land falls away and nothing stops a car yet, a guard rail
  guardDrops() {
    const p = this.p, R = p.railed || [];
    for (const sg of [-1, 1]) { const q = sg > 0 ? 1 : 0; let a = -1; const need = (s) => { const i = Math.round(s / DS); if (p.innerFree && sg === -p.side && p.innerFree[i] < 12) return false; const H = p.land.h[q]; let low = 0; for (let c = 3; c < 9; c++) low = Math.min(low, H[i * LK + c]); return low < -1.3 && !R.some((r) => r[2] === sg && s > r[0] - 6 && s < r[1] + 6); }; for (let s = 0; s <= p.L; s += 8) { const n = s < p.L - 4 && need(s); if (n && a < 0) a = s; else if (!n && a >= 0) { if (s - a > 16) this.rail(a, s, sg, 0.45, 'guard'); a = -1; } } }
  }
  finish() {
    const p = this.p; this.guardDrops(); p.sprites.sort((a, b) => b.s - a.s); p.faces.sort((a, b) => b.s - a.s); p.wires.sort((a, b) => b.s - a.s); p.colliders.sort((a, b) => a.s0 - b.s0);
    // how far the shade of the buildings on the left reaches over the paving (the sun stands over the left shoulder)
    const sh = (p.shadeL = new Float32Array(p.N)); if (p.shade) for (const [a, b, sg, off, h] of p.shade) { if (sg > 0) continue; const r = h * 0.62 - off; if (r <= 0) continue; for (let i = Math.max(0, Math.round((a + h * 0.34) / DS)); i <= Math.min(p.N - 1, Math.round((b + h * 0.34) / DS)); i++) sh[i] = Math.max(sh[i], r); }
    // how far off the paving a car can go on each side before the ground drops away or climbs
    p.verge = [new Float32Array(p.N), new Float32Array(p.N)]; for (let q = 0; q < 2; q++) for (let i = 0; i < p.N; i++) { let d = 32; for (let c = 1; c < LK; c++) { const h = p.land.h[q][i * LK + c]; if (h < -0.75 || h > 1.5 || h < p.land.wl[q][i] - 0.12) { d = Math.max(0.6, LD[c - 1]); break; } if (LD[c] > 32) break; } p.verge[q][i] = d; }
    p.decorated = true;
  }
}
// ---------- town houses: an arcade with shops behind the pillars, painted fronts above, boards and signs ----------
function townHouse(D, s, w, sg, off, o) {
  o = o || {}; const r = D.rnd, f = pickVar('t_fac', r), F = SPR[f], H = Math.min(F.up, o.max || 99), dp = 3.0, lit = sg < 0 ? 0.62 : 1.04, y0 = 3.3, s1 = s + w;
  const shop = pickVar('t_shop', r), tex = o.kind ? pickVar(o.kind, r) : null;
  if (tex) { const T = SPR[tex]; D.along(tex, s, s1, sg, off, 0.14, 0.14 + T.up, { cut: 4, lit, glow: 0.4 }); if (o.end) D.across(pickVar('t_side', r), s, sg, off, off + 9, 0, T.up, { lit: 0.9, v0: 1 - T.up / 17 }); return T.up; }
  D.along(f, s, s1, sg, off, y0 + 0.14, y0 + 0.14 + H, { cut: 3, lit });
  D.along(shop, s, s1, sg, off + dp, 0.14, y0 + 0.14, { cut: 3, lit: lit * 0.72, glow: 1.2 });
  // the arcade's ceiling, dark
  { const a = D.lat(s, sg, off), b = D.lat(s, sg, off + dp), a1 = D.lat(s1, sg, off), b1 = D.lat(s1, sg, off + dp); D.face('t_side', [s, a, y0 + 0.14], [s, b, y0 + 0.14], [s1, b1, y0 + 0.14], [s1, a1, y0 + 0.14], { lit: 0.36, v0: 0.6, v1: 0.8 }); }
  const pr = pickVar('t_pier', r); D.along(pr, s - 0.31, s + 0.31, sg, off - 0.02, 0.14, y0 + 0.16, { lit: lit * 1.02 }); D.across(pr, s - 0.31, sg, off - 0.02, off + 0.5, 0.14, y0 + 0.16, { lit: 0.95 });
  D.along(pickVar('t_hsign', r), s + 0.2, s1 - 0.2, sg, off - 0.22, y0 + 0.02, y0 + 1.17, { cut: 3, lit: lit * 1.1, glow: 0.7 });
  if (r() < 0.4) { const aw = pickVar('t_awning', r), a = D.lat(s + 0.3, sg, off - 0.1), b = D.lat(s1 - 0.3, sg, off - 0.1), a2 = D.lat(s + 0.3, sg, off - 1.35), b2 = D.lat(s1 - 0.3, sg, off - 1.35); if (sg < 0) D.face(aw, [s + 0.3, a, 3.2], [s1 - 0.3, b, 3.2], [s1 - 0.3, b2, 2.55], [s + 0.3, a2, 2.55], { lit: 1.05 }); else D.face(aw, [s1 - 0.3, b, 3.2], [s + 0.3, a, 3.2], [s + 0.3, a2, 2.55], [s1 - 0.3, b2, 2.55], { lit: 1.05 }); }
  if (o.end || H > (o.prevH || 0) + 0.5) { const T = y0 + H; D.across(pickVar('t_side', r), s + 0.02, sg, off, off + 9, o.end ? 0 : Math.max(0, y0 + (o.prevH || 0) - 0.6), T, { lit: 0.9, v0: 1 - T / 17 < 0 ? 0 : 1 - T / 17, v1: o.end ? 1 : 1 - (y0 + (o.prevH || 0) - 0.6) / 17 }); }
  if (r() < (o.vs == null ? 0.75 : o.vs)) D.spr('vsign', s + r.range(0.5, w - 0.6), D.lat(s, sg, off - 0.62), { y: y0 + 1.25 + r.range(0, 0.6), flip: false, collide: false, shadow: false });
  if (r() < 0.10) D.spr('neon', s + w * 0.5, D.lat(s, sg, off - 0.7), { y: y0 + 1.6, flip: false, collide: false, shadow: false });
  (D.p.shade = D.p.shade || []).push([s, s1, sg, off, y0 + H]);
  return H;
}
