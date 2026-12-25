// ===================== drawing what moves: the player's car and crew, traffic, people on the road, smoke =====================
// ---------- the car pictures: a page of driving frames for a car on the road, a page of turntable frames for the garage ----------
const CARART = {};
function carArt(id, kind) {
  const A = CARART[id] || (CARART[id] = {}), k = kind || 'race', mine = id === CARS[RACE.carIdx || 0].id || (CARS[UI.sel] && id === CARS[UI.sel].id), half = k === 'race' && !mine && !window.__fullcars; if (A[k] && !(A[k].half && !half && A[k].ready)) return A[k]; const M = ATLAS.cars[id]; if (!M) return null; if (A[k]) { A[k].tex.concat(A[k].mask).forEach((t) => gl.deleteTexture(t)); }   /* the others' cars are never seen as near: half the size does for them */
  const R = (A[k] = { ready: false, half, tex: [], mask: [], sz: [], meta: M }), n = M[k + 'N'];
  R.load = Promise.all(Array.from({ length: n }, (_, i) => Promise.all([loadImg('car_' + id + '_' + k + i + '.webp'), loadImg('car_' + id + '_' + k + i + 'm.webp')]))).then((L) => { L.forEach(([a, b], i) => { R.sz[i] = [a.width, a.height]; R.tex[i] = picTex(a, { mip: k === 'race', half }); R.mask[i] = picTex(b, { near: true, premul: false, half }); }); R.ready = true; return R; });
  return R;
}
function carArtDrop(keep) { for (const id in CARART) for (const k of ['race', 'turn']) { const R = CARART[id][k]; if (R && R.ready && !keep.has(id + ':' + k)) { R.tex.forEach((t) => gl.deleteTexture(t)); R.mask.forEach((t) => gl.deleteTexture(t)); CARART[id][k] = null; } } }
const yawDiff = (a, b) => { let d = Math.abs(a - b) % 360; return d > 180 ? 360 - d : d; };
function nearFrame(list, yaw, get) { let b = 0, bd = 1e9; for (let i = 0; i < list.length; i++) { const d = yawDiff(get(list[i]), yaw); if (d < bd) { bd = d; b = i; } } return b; }
// how a car is dressed: colours, plate, what hangs on it; the garage writes this
function carLook(id) { const L = (typeof GARAGE !== 'undefined' && GARAGE.look(id)) || null, c = carById(id); return L || { c1: c.color, c2: c.color2, plate: '', neon: 0 }; }
const NOUV = [[0, 0], [1, 0], [1, 1], [0, 1]];
const sRGBf = (h) => hex3(h);
// one car (and its two) at a screen point: x, y = the middle of its shadow on the road; k = 1 at six metres
// o: { yaw, roll, z, k, pose, ph, lean, bob, brake, lit, look, crew, ghost, sig }
function drawCarAt(id, x, y, o) {
  const R = carArt(id, 'race'); if (!R || !R.ready) return null; const M = R.meta, k = o.k, z = o.z, i = nearFrame(M.race, -o.yaw, (f) => f.yaw)   /* + is the nose to the right; the pictures were turned the other way */, f = M.race[i], look = o.look || carLook(id), P = M.raceP['r' + i], yaw = f.yaw;
  const c = Math.cos(o.roll || 0), s = Math.sin(o.roll || 0), px = o.pivot || 0, zd = Math.max(1, z - 2.5);   // it stands on its near wheels
  // window coordinates (220,150 on the ground) to the screen, rolled a little about the outside wheels
  const at = (u, v, zz) => { const dx = (u - 220) * k, dy = (v - 150) * k + (o.hop || 0) * k, rx = px * 66 * k; return [x + rx + (dx - rx) * c - dy * s, y + (dx - rx) * s + dy * c, zz]; };
  const quad = (P, zz, M4, N4, O4, ox, oy) => { const [pi, tx, ty, w, h, x0, y0] = P, W = w / ART, H = h / ART, a = x0 / ART + (ox || 0), b = y0 / ART + (oy || 0); dynPoly([at(a, b, zz), at(a + W, b, zz), at(a + W, b + H, zz), at(a, b + H, zz)], [[tx, ty], [tx + w, ty], [tx + w, ty + h], [tx, ty + h]], M4, N4, O4); };
  const c1 = sRGBf(look.c1), c2 = sRGBf(look.c2), lit = o.lit == null ? 1 : o.lit, alpha = o.ghost ? 0.45 : 1, tread = o.spin || 0;
  const flush = (pg, mode) => dynFlush('car', (U) => { bindTex(0, R.tex[pg]); bindTex(1, R.mask[pg]); U1i(U, 'uCarT', 0); U1i(U, 'uCarM', 1); U2(U, 'uTex', R.sz[pg][0], R.sz[pg][1]); });
  const body = (mode) => { const zz = zd; quad(P, zz, [c1[0], c1[1], c1[2], lit], [c2[0], c2[1], c2[2], o.brake || 0], [mode, tread, o.fog || 0, o.sig ? 2 : alpha]); flush(P[0]); };
  gl.depthFunc(gl.LEQUAL);
  // the back tyres, a hand lower than the camera would really see them: the car stands on the road, not over it
  if (!o.ghost && Math.abs(yaw) <= 27 && f.wheels) {
    const ext = 27 * (1 - Math.abs(yaw) / 32), bx = (x0, y0, x1, y1, q, a) => dynPoly([at(x0, y0, zd + 0.05), at(x1, y0, zd + 0.05), at(x1, y1, zd + 0.05), at(x0, y1, zd + 0.05)], NOUV, [-2, lit, 0, alpha], [q, q, q * 1.08, 0], NO4), w = 30 * Math.cos(yaw * D2R), out = 9 * Math.max(0, 1 - Math.abs(yaw) / 16);
    for (let j = 0; j < 2; j++) { const wy = f.wheels[j][1], wx = f.ext ? (j ? Math.min(f.wheels[j][0] + out, f.ext[1] - w / 2 + 2) : Math.max(f.wheels[j][0] - out, f.ext[0] + w / 2 - 2)) : f.wheels[j][0], x0 = wx - w / 2, x1 = wx + w / 2, y1 = Math.min(wy + ext, f.bot ? Math.max(wy + 6, Math.min(f.bot[0], f.bot[1]) + 17 * (1 - Math.abs(yaw) / 40)) : 999); bx(x0, wy - 16, x1, y1 - 3, 0.155); bx(x0 + 2, y1 - 3, x1 - 2, y1, 0.10); for (let i = 0; i < 7; i++) { const ty = wy - 14 + ((i * 6 + tread * 2.2) % 42); if (ty < y1 - 5) { bx(x0 + 4, ty, wx - 2, ty + 2, 0.27); bx(wx + 2, ty + 1, x1 - 4, ty + 3, 0.27); } } bx(x0, wy - 16, x0 + 2, y1 - 3, 0.05); bx(x1 - 2, wy - 16, x1, y1 - 3, 0.05); }
    picFlush();
  }
  body(0);
  if (o.crew !== false && M.crew && M.crew.length) {
    // the crew's frame for this heading: the pose asked for, or sitting back
    let want = o.pose || 'idle', best = -1, bd = 1e9; const ph = o.ph || 0; for (let pass = 0; pass < 2 && best < 0; pass++, want = 'idle') M.crew.forEach((q, j) => { if (q[1] !== want) return; const d = yawDiff(q[0], yaw) * 10 + (q[2] === ph ? 0 : 1); if (yawDiff(q[0], yaw) < 9 && d < bd) { bd = d; best = j; } });
    if (best >= 0) { const Q = M.raceP['c' + best]; if (Q) { quad(Q, zd, [0, 0, 0, lit], [1, 1, 1, 0], [0, 0, o.fog || 0, alpha], (o.lean || 0), (o.bob || 0) - 8); flush(Q[0]); body(1);   } }   // they sit up: heads and shoulders clear of the headrests
  }
  // the plate's letters
  if (f.plate && f.plate.length && Math.abs(yaw) < 80 && f.plate[1][0] - f.plate[0][0] > 2 && look.plate && !o.ghost && k > 0.35) { const T = plateTex(look.plate), q = f.plate; dynPoly(q.map((p) => at(p[0], p[1], zd)), PLATE_UV, [0, 0, 0, lit], [1, 1, 1, 0], [0, 0, 0, 1]); dynFlush('car', (U) => { bindTex(0, T.t); bindTex(1, RV.blank()); U1i(U, 'uCarT', 0); U1i(U, 'uCarM', 1); U2(U, 'uTex', 72, 32); }); }
  return { at, frame: f, idx: i };
}
const PLATES = {}, PLATE_UV = [[0, 0], [72, 0], [72, 32], [0, 32]];
function plateTex(t) {
  if (PLATES[t]) return PLATES[t]; const c = canvas(72, 32), g = c.getContext('2d'); g.fillStyle = '#f4f4ee'; g.fillRect(0, 0, 72, 32); g.strokeStyle = '#1c2a3a'; g.lineWidth = 2; g.strokeRect(1, 1, 70, 30); g.fillStyle = '#14202c'; g.textAlign = 'center'; g.textBaseline = 'middle'; let s = 22; g.font = '900 ' + s + 'px ' + SIGN_FONT; while (g.measureText(t).width > 62 && s > 8) g.font = '900 ' + (--s) + 'px ' + SIGN_FONT; g.fillText(t, 36, 17);
  return (PLATES[t] = { t: picTex(c, {}) });
}
// ---------- the player ----------
const CAR_REAR = 1.3;       // from the middle of the car back to its rear tyres (m)
const _pp = {};
function drawPlayerCar() {
  if (!PC.piece || !projS(PC.piece, PC.s, PC.x, landAt(PC.piece, PC.s, PC.x), _pp)) return; const spec = PC.spec, look = carLook(spec.id), v = PC.v;
  const spin = HAZ.spinT ? (HAZ.spinT / HAZ.spinDur) * 360 * HAZ.spinDir : 0;
  let yaw = (PC.crash ? PC.yaw / D2R : clamp(PC.yaw / D2R * 0.62 + PC.steerIn * 5 + FX.swing * 30 * spec.pose.yawK, -62, 62)) + spin + (_pp.hd / D2R) * 0.8; yaw = ((yaw + 180) % 360 + 360) % 360 - 180;
  PC.showYaw = yaw;
  const joltX = FX.jolt > 0 ? Math.sin(G.t * 60) * 5 * FX.jolt : 0, x = _pp.x + FX.shimmyX + joltX, bump = PC.offroad && v > 4 ? Math.sin(G.t * 44) * 1.6 * clamp(v / 30, 0, 1) : v > 1 ? Math.sin(G.t * 31) * 0.35 : Math.sin(G.t * 40) * 0.25 * (PC.rpm > 0 ? 1 : 0), y = _pp.y - (PC.airY || 0) * _pp.k;
  const k = _pp.k * 6 / FOC, hop = clamp(FX.hopY, -14, 0) * 0.8 + bump, ch = FX.cheer; let pose = 'idle', ph = Math.floor(G.t * (4 + v * 0.12)) % 3;
  if (PC.crash) pose = 'scared', ph = 0; else if (ch) { const f = Math.floor(ch.t * 7) & 1; pose = ch.kind === 'bark' ? 'idle' : ch.kind; ph = ch.kind === 'fist' ? f : ch.kind === 'wave' ? f * 2 : ch.kind === 'vee' || ch.kind === 'goal' ? 1 + f : 0; }
  let roll = clamp(FX.roll * 0.9 + PC.roll * 0.4, -0.27, 0.27); if (PC.crash) roll = PC.roll * 0.35;
  const lit = shadeAt(PC.piece, PC.s, PC.x), br = clamp(Math.max(PC.brake, RV.env.head > 0.3 ? 0.35 : 0), 0, 1);
  PC.scrX = x; PC.scrY = y; PC.scrBW = 134 * k; PC.scrZ = _pp.cz;
  const r = drawCarAt(spec.id, Math.round(x), Math.round(y), { yaw, roll, pivot: FX.pivot, hop, z: _pp.cz, k: Math.abs(k - 1) < 0.02 ? 1 : k, pose, ph, lean: clamp(FX.hx, -7, 7) * 0.55, bob: clamp(-FX.hy * 0.5, -2, 2), brake: br, lit, look, spin: v * 0.8 });
  if (r) { PC.pipes = r.frame.pipes.map((p) => r.at(p[0], p[1], _pp.cz)); PC.whl = [0, 1].map((j) => r.at(r.frame.wheels[j][0], r.frame.wheels[j][1], 0)); }
}
// is a spot on the road in the shade of the buildings
function shadeAt(p, s, x) { if (!p.shadeL) return 1; const i = clamp(Math.round(s / DS), 0, p.N - 1); return x - p.outerL(i) < p.shadeL[i] ? 0.12 : 1; }
// ---------- traffic ----------
const VKIND = { sedan: ['sedan', 'sedan', 'hatch'], taxi: ['taxi'], suv: ['suv'], wagon: ['wagon', 'hatch'], pickup: ['pickup'], bluetruck: ['blue_cabbage', 'blue_melon', 'blue_gas', 'blue_pine', 'blue_tarp', 'blue_bikes'], bus: ['citybus', 'coach', 'coach'], gravel: ['gravel', 'garbage', 'container'], logs: ['logs'], rebar: ['rebar'], scooter: ['sc_man', 'sc_pair', 'sc_mum', 'sc_gas', 'sc_rain', 'sc_uncle', 'sc_food'], police: ['police'] };
const VPAINT = { sedan: [0xf2f2ee, 0x9aa2aa, 0x2a2e36, 0xc8242a, 0x2a58a8, 0x5a6a74, 0xd8c8a8], hatch: [0xf2c21a, 0xe85a3a, 0x3ab0c8, 0xf2f2ee, 0x5aa04a], suv: [0x2a2e36, 0xf2f2ee, 0x6a7a5a, 0x8a2a2a, 0x3a5a8a], wagon: [0xb8bec4, 0x3a5a4a, 0xf2f2ee, 0x7a5a3a], scooter: [0xd8242a, 0xf2f2ee, 0x2a68c8, 0xf2c21a, 0x2a2a30, 0x3ab08a, 0xf27aa8], citybus: [0x2a9a5a, 0xe8542a, 0x2a78c8], coach: [0xf2f2ee, 0xe85a9a, 0x3a8ad0, 0xf2a82a], pickup: [0xd8d8d2, 0x3a4a5a, 0xb8382a], gravel: [0xe8b02a, 0xd8542a, 0x3a8a5a], container: [0xc8382a, 0x2a62b0, 0xe8782a, 0x2a8a5a] };
function dressVehicle(v) { const T = ATLAS.traffic && ATLAS.traffic.v; if (!T) return; const L = (VKIND[v.type] || ['sedan']).filter((n) => T[n]); v.art = L.length ? L[Math.floor(Math.random() * L.length)] : Object.keys(T)[0]; const pal = VPAINT[v.art] || VPAINT[v.type] || [0xf2f2ee]; v.c1 = hex3(pal[Math.floor(Math.random() * pal.length)]); v.c2 = hex3(pal[Math.floor(Math.random() * pal.length)]); }
const _vp = {};
function drawVehicle(v) {
  const T = ATLAS.traffic; if (!T) return; if (v.train) return drawTrain(v); if (!v.art) dressVehicle(v); const V = T.v[v.art]; if (!V) return; if (!projS(v.p, v.s - v.len / 2, v.x, 0, _vp) || _vp.cz > 1100 || _vp.cz < 1) return;
  // which side it shows: the road's heading there less the bearing it is seen at
  const br = Math.atan2(_vp.x - X0, FOC), turn = v.lc && v.sigT > v.lc.wait ? Math.sign(v.lc.x - v.x) * 5 : 0; const yaw = (_vp.hd - br) / D2R + turn + (v.wob > 0 ? Math.sin(G.t * 26) * 9 * v.wob : 0), i = nearFrame(V.fr, -yaw, (f) => f[0]), F = V.fr[i], k = _vp.k / V.ppm;
  const al = clamp((_vp.cz - 1.9) / 0.9, 0, 1); if (al < 0.04) return; const [, pi, tx, ty, w, h, ax, ay] = F; let x = _vp.x - ax * k; const y = _vp.y - ay * k; 
  // a neighbour drawn level with us keeps to its own lane: its near end is really farther out than the picture, taken from behind, can show
  if (_vp.cz < 7.5 && v.p === PC.piece && PC.scrX != null && HUD.carVisible !== false) { const d = v.x - PC.x, u = clamp((7.5 - _vp.cz) / 1.6, 0, 1), hw = (PC.scrBW || 134) * 0.56 + 5; if (d < -1.7) x = lerp(x, Math.min(x, PC.scrX - hw - w * k), u); else if (d > 1.7) x = lerp(x, Math.max(x, PC.scrX + hw), u); }
  if (x > RW || x + w * k < 0 || h * k < 1.5) return; const lit = shadeAt(v.p, v.s, v.x), wb = v.wob > 0 ? Math.sin(G.t * 38) * 2 * v.wob * k * 4 : 0;
  dynQuad(x + wb, y, x + w * k + wb, y + h * k, _vp.cz, tx, ty, tx + w, ty + h, [v.c1[0], v.c1[1], v.c1[2], lit], [v.c2[0], v.c2[1], v.c2[2], Math.max(v.brake || 0, RV.env.head > 0.3 ? 0.4 : 0)], [0, 0, 1, al]); DYN.pg = pi; trafficFlush(pi);   // it thins out as it slides past the lens
  if (v.sig && (Math.floor(G.t * 3) & 1)) { const r = Math.max(1.5, 0.12 * _vp.k); dynQuad(_vp.x + v.sig * v.wid * 0.42 * _vp.k - r, _vp.y - 0.8 * _vp.k - r, _vp.x + v.sig * v.wid * 0.42 * _vp.k + r, _vp.y - 0.8 * _vp.k + r, _vp.cz - 0.1, 0, 0, 1, 1, [-1, 2, 1.6, 1], [1, 0.65, 0.1, 0.3], NO4); picFlush(); }
}
function trafficFlush(pi) { dynFlush('car', (U) => { bindTex(0, GLX.tex.trafT[pi]); bindTex(1, GLX.tex.trafM[pi]); U1i(U, 'uCarT', 0); U1i(U, 'uCarM', 1); U2(U, 'uTex', GLX.trafSz[pi][0], GLX.trafSz[pi][1]); }); }
function drawTrain(v) { if (v.horned !== false && v.coach) return; if (!projS(v.p, v.s - v.len / 2, v.x, 0, _vp) || _vp.cz > 900) return; picAt('trainfront#' + (v.kindI || 0), _vp.x, _vp.y, _vp.cz, _vp.k, { lit: 1 }); picFlush(); }
// ---------- people and processions on the road ----------
const _hp = {};
function drawHazard(h) {
  if (!projS(h.p, h.s, h.x, 0, _hp) || _hp.cz > 500) return; const y = _hp.y - h.y * _hp.k, k = _hp.k, z = _hp.cz; const lit = shadeAt(h.p, h.s, h.x);
  if (h.smoke) { const u = (h.t % 2.5) / 2.5; picAt('puffer#' + (h.len > 2 ? 0 : 1), _hp.x, y, z, k, { scale: 1 + u * 1.4, a: 0.62 * (1 - u), lit: 1 }); picFlush(); return; }
  let name, flip = false, bob = 0; const step = Math.floor(h.t * 6) & 1;
  if (h.parade) { name = SPR[h.spr] ? h.spr : h.spr + '#' + (h.vi == null ? (h.vi = Math.floor(Math.random() * (VARS[h.spr] || [1]).length)) : h.vi); bob = h.spr === 'marchers' ? Math.abs(Math.sin(h.t * 6)) * 0.05 : h.spr === 'palanquin' ? Math.abs(Math.sin(h.t * 5)) * 0.10 : 0; flip = false; }
  else if (h.rider) { if (h.kind === 0) { drawBikeAt(h, y, lit); return; } name = 'skater#' + (h.kind - 1); bob = 0.02 * Math.sin(h.t * 5); flip = step && h.kind === 1; }
  else if (h.scoot) { h.wid = 0.8; h.len2 = 1.9; name = 'scootside#0'; flip = h.dir < 0; }
  else { name = 'ped#' + (h.kind * 2 + step); flip = h.dir < 0; }
  if (h.hit && h.hit < 1.1) { const S = SPR[name] || SPR[pickVar(name, Math.random)]; if (S) { const a = Math.min(1, h.hit / 0.9) * TAU, c = Math.cos(a), s = Math.sin(a), w = S.ww * k, hh = S.wh * k, cx = _hp.x, cy = y - hh / 2, P = (dx, dy) => [cx + dx * c - dy * s, cy + dx * s + dy * c, z]; dynPoly([P(-w / 2, -hh / 2), P(w / 2, -hh / 2), P(w / 2, hh / 2), P(-w / 2, hh / 2)], [[S.x, S.y], [S.x + S.w, S.y], [S.x + S.w, S.y + S.h], [S.x, S.y + S.h]], [S.pg, lit, 0, 1], [1, 1, 1, 1], NO4); } }
  else picAt(name, _hp.x, y - bob * k, z, k, { flip, lit });
  picFlush();
}
function drawBikeAt(h, y, lit) { const V = ATLAS.traffic && ATLAS.traffic.v.bike; if (!V) return; const br = Math.atan2(_hp.x - X0, FOC), i = nearFrame(V.fr, (_hp.hd - br) / D2R, (f) => f[0]), [, pi, tx, ty, w, hh, ax, ay] = V.fr[i], k = _hp.k / V.ppm; dynQuad(_hp.x - ax * k, y - ay * k, _hp.x + (w - ax) * k, y + (hh - ay) * k, _hp.cz, tx, ty, tx + w, ty + hh, [0.85, 0.2, 0.2, lit], [1, 1, 1, 0], [0, 0, 1, 1]); trafficFlush(pi); }
// ---------- ghosts and the others in the room ----------
function drawOther(id, look, p, s, x, o) { if (!projS(p, s, x, 0, _vp) || _vp.cz > 600 || _vp.cz < 1.5) return false; const br = Math.atan2(_vp.x - X0, FOC); drawCarAt(id, _vp.x, _vp.y, Object.assign({}, o, { yaw: (_vp.hd - br) / D2R + (o.yaw || 0), z: _vp.cz, k: _vp.k * 6 / FOC, look, lit: shadeAt(p, s, x), fog: 1 })); return _vp; }
// ---------- everything that moves, far to near; then what lies under it ----------
function movers() {
  const L = []; const seen = (p) => RV.list.some((q) => q.p === p); const cz = (p, s) => { const q = RV.list.find((z) => z.p === p); return q ? s + q.d : 1e9; };
  for (const v of TRAFFIC.list) if (seen(v.p)) L.push([cz(v.p, v.s), 0, v]); for (const h of HAZ.list) if (seen(h.p)) L.push([cz(h.p, h.s), 1, h]);
  if (GHOST.on && GHOST.p && seen(GHOST.p)) L.push([cz(GHOST.p, GHOST.s), 2, GHOST]); if (NET.on) for (const P of NET.peers.values()) if (P.vis && P.dp && seen(P.dp)) L.push([cz(P.dp, P.ds), 3, P]);
  if (typeof RIVALS !== 'undefined') for (const r of RIVALS.list) if (r.p && seen(r.p)) L.push([cz(r.p, r.s), 4, r]);
  return L.sort((a, b) => b[0] - a[0]);
}
function drawMovers() {
  const me = 6; let done = HUD.carVisible === false || (RACE.state === 'ignition' && IGN.on && IGN.drop < 0.3); for (const [d, k, o] of movers()) { if (d < 0.8) continue; if (!done && d < me - 0.4) { drawPlayerCar(); done = true; } if (k === 0) drawVehicle(o); else if (k === 1) drawHazard(o); else if (k === 2) drawGhost(); else if (k === 3) drawRival(o); else if (k === 4) drawRacer(o); } if (!done) drawPlayerCar();
}
function dynShadows() {
  const add = (p, s, x, len, wid, a, y) => blobAt(p, s, x, len, wid, a, y); const E = RV.env, a = (0.46 - 0.1 * E.low) * (1 - E.wet * 0.5) * (1 - E.night * 0.4);
  if (HUD.carVisible !== false && PC.piece) add(PC.piece, PC.s + 0.05, PC.x, 4.3, 2.0, a * 1.1, landAt(PC.piece, PC.s, PC.x));
  for (const v of TRAFFIC.list) if (RV.list.some((q) => q.p === v.p) && Math.abs(v.s - PC.s) < 260) add(v.p, v.s, v.x, v.len, v.wid, a);
  for (const h of HAZ.list) if (!h.smoke && !h.hit && h.s - PC.s < 160) add(h.p, h.s, h.x, h.parade ? h.len : 0.7, h.parade ? h.wid : 0.8, a);
  if (NET.on) for (const P of NET.peers.values()) if (P.vis && P.dp) add(P.dp, P.ds, P.dx, 4.5, 2, a); if (typeof RIVALS !== 'undefined') for (const r of RIVALS.list) if (r.p) add(r.p, r.s + 0.1, r.x, 4.2, 2, a);
  dynFlush('blob');
}
// tyre marks: ribbons of rubber left on the road
function dynGround() {
  const a = RV.flat; let n = 0; const V = (p, s, x, al) => { const C = RV._c || (RV._c = [0, 0, 0, 0]), f = clamp(s / DS, 0, p.N - 1.0001), i = f | 0, t = f - i, k = n * 8; a[k] = lerp(p.X[i], p.X[i + 1], t) - CV.x; a[k + 1] = lerp(p.Y[i], p.Y[i + 1], t) - CV.y; a[k + 2] = lerp(p.Z[i], p.Z[i + 1], t) - CV.z; a[k + 3] = lerp(p.H[i], p.H[i + 1], t); a[k + 4] = x; a[k + 5] = 0.015; a[k + 6] = 0x17171c; a[k + 7] = al; n++; };
  for (const m of FX.marks) { if (n > 8400 || !RV.list.some((q) => q.p === m.p)) continue; const N = Math.max(1, Math.ceil((m.s1 - m.s0) / 4)); for (const w of [-0.76, 0.76]) for (let j = 0; j < N; j++) { const s0 = lerp(m.s0, m.s1, j / N), s1 = lerp(m.s0, m.s1, (j + 1) / N), x0 = lerp(m.x0, m.x1, j / N) + w, x1 = lerp(m.x0, m.x1, (j + 1) / N) + w, h = 0.13, al = 0.55 * (m.a == null ? 1 : m.a); V(m.p, s0, x0 - h, al); V(m.p, s0, x0 + h, al); V(m.p, s1, x1 + h, al); V(m.p, s0, x0 - h, al); V(m.p, s1, x1 + h, al); V(m.p, s1, x1 - h, al); } }
  if (!n) return; const P = GLX.prog.flat; gl.useProgram(P.p); setLight(P); U3(P, 'uCam', [0, 0, 0]); U1(P, 'uBias', 1); gl.depthMask(false); gl.bindBuffer(gl.ARRAY_BUFFER, RV.flatBuf); gl.bufferData(gl.ARRAY_BUFFER, a.subarray(0, n * 8), gl.STREAM_DRAW); attr(0, 4, 32, 0); attr(1, 4, 32, 16); gl.drawArrays(gl.TRIANGLES, 0, n); gl.depthMask(true); attrsOff(5);
}
// trams and trains running beside the road, laid as faces each frame
function dynFaces() {
  const V = RV.anim || (RV.anim = new Float32Array(44 * 400)); let n = 0; const u = 1 / 2048;
  const put = (p, s, x, y, S, uu, vv, lit, glow) => { const k = n * 11, f = clamp(s / DS, 0, p.N - 1.0001), i = f | 0, t = f - i; V[k] = lerp(p.X[i], p.X[i + 1], t) - CV.x; V[k + 1] = lerp(p.Y[i], p.Y[i + 1], t) - CV.y; V[k + 2] = lerp(p.Z[i], p.Z[i + 1], t) - CV.z; V[k + 3] = lerp(p.H[i], p.H[i + 1], t); V[k + 4] = x; V[k + 5] = y; V[k + 6] = (S.x + S.w * uu) * u; V[k + 7] = (S.y + S.h * vv) * u; V[k + 8] = S.pg; V[k + 9] = lit; V[k + 10] = glow; n++; };
  for (const { p } of RV.list) for (const an of p.anim) if (an.kind === 'tram' || an.kind === 'train') {
    const T = SPR[an.kind === 'tram' ? 't_tram' : 't_train']; if (!T) continue; const L = T.ww, sp = an.kind === 'tram' ? 9 : 24, run = an.s1 - an.s0 + L, pos = an.s0 - L + ((RV.t * sp + (an.kind === 'tram' ? 0 : 400)) % run), N = Math.ceil(L / 6), sg = an.sg, off = an.off - 1.3;
    for (let j = 0; j < N && n < 1500; j++) { const a = pos + L * j / N, b = pos + L * (j + 1) / N; if (b < Math.max(0, an.s0) || a > Math.min(p.L, an.s1)) continue; const xa = (sg > 0 ? p.outerR(Math.round(clamp(a, 0, p.L - 2) / DS)) : p.outerL(Math.round(clamp(a, 0, p.L - 2) / DS))) + sg * off, xb = (sg > 0 ? p.outerR(Math.round(clamp(b, 0, p.L - 2) / DS)) : p.outerL(Math.round(clamp(b, 0, p.L - 2) / DS))) + sg * off, y = (an.y != null ? an.y : landAt(p, a, xa)) + 0.05, ua = sg < 0 ? j / N : 1 - j / N, ub = sg < 0 ? (j + 1) / N : 1 - (j + 1) / N, l = sg < 0 ? 0.7 : 1; put(p, a, xa, y + T.up, T, ua, 0, l, 0.4); put(p, b, xb, y + T.up, T, ub, 0, l, 0.4); put(p, b, xb, y, T, ub, 1, l, 0.4); put(p, a, xa, y, T, ua, 1, l, 0.4); }
  }
  // the tram crossing the road
  for (const xg of HAZ.xings) if (xg.on && RV.list.some((q) => q.p === xg.p) && SPR.t_tram) { const T = SPR.t_tram, x0 = xg.x, L = xg.len, w = 34 * L / 22; put(xg.p, xg.s, x0 + L - w, T.up, T, 0, 0, 1, 0.4); put(xg.p, xg.s, x0 + L, T.up, T, 1, 0, 1, 0.4); put(xg.p, xg.s, x0 + L, 0.05, T, 1, 1, 1, 0.4); put(xg.p, xg.s, x0 + L - w, 0.05, T, 0, 1, 1, 0.4); }
  if (!n) return; const P = GLX.prog.face; U3(P, 'uCam', [0, 0, 0]); gl.bindBuffer(gl.ARRAY_BUFFER, RV.dynBuf); gl.bufferData(gl.ARRAY_BUFFER, V.subarray(0, n * 11), gl.STREAM_DRAW); attr(0, 4, 44, 0); attr(1, 4, 44, 16); attr(2, 3, 44, 32); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, RV.quadIx); gl.drawElements(gl.TRIANGLES, n / 4 * 6, gl.UNSIGNED_INT, 0);
}
// ---------- puffs, sparks and flames ----------
const PUFF_COLS = { smoke: [0.93, 0.94, 0.97], sand: [0.96, 0.87, 0.66], grass: [0.72, 0.68, 0.46], gravel: [0.76, 0.74, 0.70], dirt: [0.74, 0.60, 0.42], water: [0.88, 0.96, 1.0] };
function fxDraw() {
  const zc = PC.scrZ || 6; for (const q of FX.puffs) { const z = Math.max(1, zc - (q.bk ? 2.2 : 2.9));
    const u = q.t / q.life; let s, c, M;
    if (q.kind === 'sparks' || q.kind === 'fire' || q.kind === 'glass') { s = q.kind === 'fire' ? lerp(q.s0, q.s1, u) * 1.3 : u < 0.5 ? 3 : 2; c = q.kind === 'glass' ? (Math.floor(q.t * 30) & 1 ? [1, 1, 1] : [1, 0.42, 0.3]) : u < 0.25 ? [1, 1, 1] : u < 0.5 ? (q.kind === 'fire' ? [0.55, 0.9, 1] : [1, 0.9, 0.5]) : u < 0.75 ? [1, 0.78, 0.2] : [1, 0.4, 0.12]; M = [-2, 2, q.kind === 'glass' ? 0 : 1.2, 1]; { const v = Math.hypot(q.vx, q.vy) || 1, ux = q.vx / v, uy = q.vy / v, L = q.kind === 'glass' ? s * 0.9 : s * (0.9 + v * 0.012), W = q.kind === 'fire' ? s * 0.42 : 0.85; for (const [e, cc, dz] of [[0.7, [0.16, 0.10, 0.18], 0.02], [0, c, 0]]) dynPoly([[q.x - ux * (L + e), q.y - uy * (L + e), z + dz], [q.x - uy * (W + e), q.y + ux * (W + e), z + dz], [q.x + ux * (L * 0.6 + e), q.y + uy * (L * 0.6 + e), z + dz], [q.x + uy * (W + e), q.y - ux * (W + e), z + dz]], NOUV, e ? [-2, 2, 0, 0.8] : M, [cc[0], cc[1], cc[2], 0], NO4); } continue; }
    s = lerp(q.s0, q.s1, Math.sqrt(u)) * 1.25; c = PUFF_COLS[q.kind] || PUFF_COLS.smoke; const a = q.a * (u < 0.5 ? 0.82 : 0.82 * (1 - ((u - 0.5) / 0.5) ** 1.5));
    if (q.sd == null) q.sd = Math.random(); s *= 0.52; dynQuad(q.x - s, q.y - s, q.x + s, q.y + s, z, 0, 0, 1, 1, [-3, 1, 0, a], [c[0], c[1], c[2], 0], [q.sd, u, 0, 0]);
  }
  gl.depthMask(false); dynFlush('pic', (P) => { U1i(P, 'uPage', 0); U1i(P, 'uLight', 1); bindTex(0, GLX.tex.page, true); bindTex(1, GLX.tex.light, true); }); gl.depthMask(true);
}
