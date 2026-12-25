// ===================== the renderer =====================
// Everything stands in road space (metres along, aside, up) and is projected the classic way: each cross-section of
// the road is a row of the screen, however the road bends, and pictures are scaled by their row's distance.
const RV = { far: 2300, haze: 0xc8e0f0, t: 0, speed: 0, T: null, wet: 0, night: 0, flash: 0, flashC: [1, 1, 1], list: [], stats: { land: 0, cards: 0, faces: 0 } };
const CV = { p: null, s: 0, lat: 0, x: 0, y: 0, z: 0, h: 0, sh: 0, ch: 1, hgt: 2.0, slope: 0, roadY: 0 };
const horizonY = () => Y0 + CV.slope * FOC;
const FACE_MAX = 26000;
// ---------- programs and shared buffers ----------
function sceneInit() {
  const L = ATLAS.ground, T = (n) => Math.max(0, L.indexOf(n)).toFixed(1), fix = (s) => s.replace(/TILE_ASPHALT_OLD/g, T('asphalt_old')).replace(/TILE_ASPHALT/g, T('asphalt')).replace(/TILE_BALLAST/g, T('ballast')).replace(/TILE_CONCRETE/g, T('concrete')).replace(/TILE_ROCK/g, T('rockshelf')).replace(/TILE_SCRUB/g, T('scrub')).replace(/\bgl_\b/g, 'glt');
  glProgram('land', VS_LAND, fix(FS_LAND)); glProgram('ink', VS_FULL, FS_INK); glProgram('card', VS_CARD, FS_CARD); glProgram('shadow', VS_SHADOW, FS_SHADOW); glProgram('face', VS_FACE, FS_FACE); glProgram('flat', VS_FLAT, FS_FLAT);
  glProgram('car', VS_DYN, FS_CAR); glProgram('pic', VS_DYN, FS_PIC); glProgram('blob', VS_DYN, FS_BLOB); glProgram('sky', VS_FULL, FS_SKY.replace(/\bgl_\b/g, 'glt')); glProgram('bright', VS_FULL, FS_BRIGHT); glProgram('blur', VS_FULL, FS_BLUR); glProgram('look', VS_FULL, FS_LOOK); glProgram('out', VS_FULL, FS_OUT);
  // the land's strips: 128 rows of quads
  const R = 128, ix = new Uint16Array(R * (LC - 1) * 6); let n = 0;
  // nearest rows first, and within a row from the road outward, so hidden land costs little
  for (let r = 0; r < R; r++) for (let c = 0; c < LC - 1; c++) { const a = r * LC + c, b = a + 1, d = a + LC, e = d + 1; ix[n++] = a; ix[n++] = b; ix[n++] = d; ix[n++] = b; ix[n++] = e; ix[n++] = d; }
  RV.landIx = gl.createBuffer(); gl.bindVertexArray(null); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, RV.landIx); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, ix, gl.STATIC_DRAW); RV.rowIx = (LC - 1) * 6;
  const qi = new Uint32Array(FACE_MAX * 6); for (let i = 0; i < FACE_MAX; i++) { const a = i * 4, k = i * 6; qi[k] = a; qi[k + 1] = a + 1; qi[k + 2] = a + 2; qi[k + 3] = a; qi[k + 4] = a + 2; qi[k + 5] = a + 3; }
  RV.quadIx = gl.createBuffer(); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, RV.quadIx); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, qi, gl.STATIC_DRAW);
  // the bands of every land: header (water kind, surf) then up to 8 bands (outer edge, picture, metres a picture covers, 1 = keep in rows)
  const bw = 10, B = new Float32Array(bw * SIDE_N * 4), rows = new Set(['crop', 'tea', 'pineapple', 'cabbage', 'daylily', 'cane', 'paddy', 'ripe', 'slab', 'paving', 'redpave', 'concrete', 'salt']);
  SIDE_IDS.forEach((k, j) => { const S = SIDES[k]; B.set([S.sea || 0, S.foam || 0, ['gorge', 'gorgeD', 'highland', 'tea', 'daylily', 'cabbage', 'cut', 'tunnel'].includes(k) ? 1 : 0, 0], j * bw * 4); for (let i = 0; i < 9; i++) { const b = S.b[Math.min(i, S.b.length - 1)]; B.set([b[0], Math.max(0, L.indexOf(b[1])), b[2] || 8, rows.has(b[1]) ? 1 : 0], (j * bw + 1 + i) * 4); } });
  RV.bandTex = floatTex(bw, SIDE_N, B);
  // four independent smooth noises that repeat
  const M = 256, px = new Uint8Array(M * M * 4), vn = (c, seed) => { const r = mulberry(seed), g = new Float32Array(c * c); for (let i = 0; i < g.length; i++) g[i] = r(); return (x, y) => { x = x * c / M; y = y * c / M; const xi = Math.floor(x), yi = Math.floor(y), u = sstep(x - xi), v = sstep(y - yi), a = (i, j) => g[(j % c) * c + (i % c)]; return lerp(lerp(a(xi, yi), a(xi + 1, yi), u), lerp(a(xi, yi + 1), a(xi + 1, yi + 1), u), v); }; };
  for (let q = 0; q < 4; q++) { const f = [8, 16, 32, 64, 128].map((c, i) => vn(c, 100 + q * 31 + i)); let lo = 1, hi = 0; const a = new Float32Array(M * M); for (let y = 0; y < M; y++) for (let x = 0; x < M; x++) { const v = f[0](x, y) * 0.42 + f[1](x, y) * 0.26 + f[2](x, y) * 0.16 + f[3](x, y) * 0.10 + f[4](x, y) * 0.06; a[y * M + x] = v; lo = Math.min(lo, v); hi = Math.max(hi, v); } for (let i = 0; i < a.length; i++) px[i * 4 + q] = 255 * (a[i] - lo) / (hi - lo); }
  const t = (RV.noiseTex = gl.createTexture()); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, M, M, 0, gl.RGBA, gl.UNSIGNED_BYTE, px); gl.generateMipmap(gl.TEXTURE_2D); texParam(gl.TEXTURE_2D, gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR, gl.REPEAT);
  RV.dynBuf = gl.createBuffer(); RV.dyn = new Float32Array(17 * 4 * 3000); RV.flatBuf = gl.createBuffer(); RV.flat = new Float32Array(8 * 9000);
}
function fboMake(w, h, kind) {
  const f = { w, h, fb: gl.createFramebuffer(), tex: [] }; gl.bindFramebuffer(gl.FRAMEBUFFER, f.fb);
  const mk = (i) => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null); texParam(gl.TEXTURE_2D, gl.LINEAR, gl.LINEAR, gl.CLAMP_TO_EDGE); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0 + i, gl.TEXTURE_2D, t, 0); f.tex[i] = t; };
  mk(0); if (kind === 'scene') {
    mk(1); gl.drawBuffers([gl.COLOR_ATTACHMENT0, gl.COLOR_ATTACHMENT1]); const d = (f.depth = gl.createTexture()); gl.bindTexture(gl.TEXTURE_2D, d); gl.texImage2D(gl.TEXTURE_2D, 0, gl.DEPTH24_STENCIL8, w, h, 0, gl.DEPTH_STENCIL, gl.UNSIGNED_INT_24_8, null); texParam(gl.TEXTURE_2D, gl.NEAREST, gl.NEAREST, gl.CLAMP_TO_EDGE); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_STENCIL_ATTACHMENT, gl.TEXTURE_2D, d, 0);
    f.ink = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f.ink); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, f.tex[0], 0);
  }
  return f;
}
function renderResize() {
  if (!GLX.ok) return; const F = GLX.fbo; for (const k in F) { F[k].tex.forEach((t) => gl.deleteTexture(t)); if (F[k].depth) { gl.deleteTexture(F[k].depth); gl.deleteFramebuffer(F[k].ink); } gl.deleteFramebuffer(F[k].fb); }
  const w = (RV.pw = Math.round(RW * SS)), h = (RV.ph = Math.round(RH * SS)); F.scene = fboMake(w, h, 'scene'); F.b1 = fboMake(RW >> 2, RH >> 2); F.b2 = fboMake(RW >> 2, RH >> 2); F.look = fboMake(w, h);
}
// ---------- a piece's own buffers, made when it comes near and dropped when it is behind ----------
function pieceUpload(p) {
  if (p.gpu) return p.gpu; if (!p.decorated) decoratePiece(p);
  const N = p.N, g = (p.gpu = {}), ox = p.X[0], oy = p.Y[0], oz = p.Z[0], R = new Float32Array(N * 6 * 4), G = p.land;
  for (let i = 0; i < N; i++) {
    const sec = p.secs[p.SEC[i]], tl = G.type[0][i], tr = G.type[1][i], ur = (k) => (k === SIDES.city.id || k === SIDES.town.id || k === SIDES.plaza.id || k === SIDES.harbor.id || k === SIDES.cut.id || k === SIDES.tunnel.id || k === SIDES.waterB.id || k === SIDES.riverbed.id ? 1 : 0);
    const inL = p.innerFree && p.side === 1 && p.innerFree[i] < 5, inR = p.innerFree && p.side === -1 && p.innerFree[i] < 5;
    R.set([p.X[i] - ox, p.Y[i] - oy, p.Z[i] - oz, p.H[i]], i * 4);
    R.set([p.outerL(i), p.outerR(i), p.W[i], p.F[i]], (N + i) * 4);
    R.set([G.wl[0][i], G.wl[1][i], G.clampD[0][i], G.clampD[1][i]], (2 * N + i) * 4);
    R.set([inL ? 1 : ur(tl), inR ? 1 : ur(tr), p.shadeL ? p.shadeL[i] || -1 : -1, 0], (3 * N + i) * 4);
    R.set([p.F[i], sec.track ? 1 : sec.bridge ? 2 : 0, 0, p.forkDiv || 0], (4 * N + i) * 4);
    let wk = [0, 0]; R.set([inL ? SIDES.grass.id : tl, inR ? SIDES.grass.id : tr, 1, 1], (5 * N + i) * 4);
  }
  // the kind of the nearest water, for land that dips under a neighbour's level
  for (let q = 0; q < 2; q++) { let last = 0; const near = new Uint8Array(N); for (let i = 0; i < N; i++) { const k = SIDES[SIDE_IDS[G.type[q][i]]].sea || 0; if (k) last = k; near[i] = last; } last = 0; for (let i = N - 1; i >= 0; i--) { const k = SIDES[SIDE_IDS[G.type[q][i]]].sea || 0; if (k) last = k; if (!near[i]) near[i] = last; } for (let i = 0; i < N; i++) R[(5 * N + i) * 4 + 2 + q] = near[i] || 1; }
  g.row = floatTex(N, 6, R);
  const H = new Float32Array(N * LK * 2); for (let i = 0; i < N; i++) { H.set(G.h[0].subarray(i * LK, i * LK + LK), i * LK * 2); H.set(G.h[1].subarray(i * LK, i * LK + LK), i * LK * 2 + LK); }
  g.hgt = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, g.hgt); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.texImage2D(gl.TEXTURE_2D, 0, gl.R32F, LK * 2, N, 0, gl.RED, gl.FLOAT, H); texParam(gl.TEXTURE_2D, gl.NEAREST, gl.NEAREST, gl.CLAMP_TO_EDGE);
  const C = (s, out, k) => { const f = clamp(s / DS, 0, N - 1.0001), i = f | 0, t = f - i; out[k] = lerp(p.X[i], p.X[i + 1], t) - ox; out[k + 1] = lerp(p.Y[i], p.Y[i + 1], t) - oy; out[k + 2] = lerp(p.Z[i], p.Z[i + 1], t) - oz; out[k + 3] = lerp(p.H[i], p.H[i + 1], t); };
  // cards, far to near
  const cn = p.sprites.length, A = new Float32Array(cn * 16); g.cs = new Float32Array(cn);
  p.sprites.forEach((o, j) => { const S = SPRL[o.id], k = j * 16, w = S.ww * o.sc * o.sx, h = S.wh * o.sc, u = 1 / 2048; C(o.s, A, k); g.cs[j] = o.s; const sw = Math.min(9, Math.round((o.sway || 0) * 10)); A[k + 4] = o.x; A[k + 5] = o.y - (1 - S.base) * h; A[k + 6] = o.flip ? -w : w; A[k + 7] = h; A[k + 8] = S.x * u; A[k + 9] = S.y * u; A[k + 10] = (S.x + S.w) * u; A[k + 11] = (S.y + S.h) * u; A[k + 12] = S.pg; A[k + 13] = S.ax; A[k + 14] = sw + Math.min(0.999, o.ph); A[k + 15] = Math.min(1, o.lit) * 0.999 + (0); if (!o.sh || S.flat) A[k + 15] = -1; });
  // the shade slot doubles as "casts no shadow" when its eighths land high; keep it simple: shaded sprites are marked in g.sh
  for (let j = 0; j < cn; j++) { const k = j * 16 + 15, o = p.sprites[j]; A[k] = Math.floor(clamp(o.lit, 0, 1) * 7.99) / 8 + (!o.sh || SPRL[o.id].flat ? 0.09 : 0.02); }
  g.cn = cn; g.cards = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, g.cards); gl.bufferData(gl.ARRAY_BUFFER, A, gl.STATIC_DRAW);
  // faces
  const fn = Math.min(FACE_MAX, p.faces.length), V = new Float32Array(fn * 4 * 11); g.fs = new Float32Array(fn);
  for (let j = 0; j < fn; j++) { const q = p.faces[j], S = q.S, u = 1 / 2048, us = [q.u0, q.u1, q.u1, q.u0], vs = [q.v0, q.v0, q.v1, q.v1]; g.fs[j] = q.s; for (let c = 0; c < 4; c++) { const k = (j * 4 + c) * 11; C(q.v[c][0], V, k); V[k + 4] = q.v[c][1]; V[k + 5] = q.v[c][2]; V[k + 6] = (S.x + S.w * us[c]) * u; V[k + 7] = (S.y + S.h * vs[c]) * u; V[k + 8] = S.pg; V[k + 9] = q.lit; V[k + 10] = q.glow; } }
  g.fn = fn; g.faces = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, g.faces); gl.bufferData(gl.ARRAY_BUFFER, V, gl.STATIC_DRAW); p.faces.length = 0;
  // wires, as lines
  const wn = p.wires.length, WV = new Float32Array(wn * 2 * 8); g.ws = new Float32Array(wn); p.wires.forEach((w, j) => { const k = j * 16; g.ws[j] = w.s; C(w.s, WV, k); WV[k + 4] = w.x0; WV[k + 5] = w.y0; WV[k + 6] = 0x2a2c30; WV[k + 7] = w.a || 0.75; C(w.s1, WV, k + 8); WV[k + 12] = w.x1; WV[k + 13] = w.y1; WV[k + 14] = 0x2a2c30; WV[k + 15] = w.a || 0.75; });
  g.wn = wn; g.wires = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, g.wires); gl.bufferData(gl.ARRAY_BUFFER, WV, gl.STATIC_DRAW);
  RV.live = RV.live || new Set(); RV.live.add(p);
  return g;
}
function pieceDrop(p) { const g = p.gpu; if (!g) return; gl.deleteTexture(g.row); gl.deleteTexture(g.hgt); gl.deleteBuffer(g.cards); gl.deleteBuffer(g.faces); gl.deleteBuffer(g.wires); p.gpu = null; RV.live.delete(p); p.decorated = false; p.land = null; p.faces = []; p.sprites = []; p.colliders = []; p.rails = []; p.wires = []; p.anim = []; p.gaps = null; p.shade = null; p.grounds = null; p.parades = null; p.xings = null; p.railed = null; for (const k of ['_signs', '_teasign', '_alisign', '_sakurasign', '_cypsign', '_tungsign', '_cabsign', '_chaletsign', '_sheepsign', '_hehsign']) p[k] = null; }
// ---------- the camera ----------
const _cp = { x: 0, y: 0, z: 0 };
function setView(p, s, lat, hgt, yaw) {
  while (s < 0 && p.parent) { if (p.side) lat += p.parent.forkOff[p.side < 0 ? 0 : 1]; s += p.parent.L; p = p.parent; }
  CV.p = p; CV.s = s; CV.lat = lat; CV.hgt = hgt; p.pos(s, lat, _cp);
  CV.x = _cp.x; CV.y = _cp.y + hgt; CV.z = _cp.z; CV.roadY = _cp.y; CV.h = p.heading(s) + (yaw || 0); CV.sh = Math.sin(CV.h); CV.ch = Math.cos(CV.h);
}
// a point of road space on the screen: returns false behind the camera
function projS(p, s, x, y, out) {
  let e = 0, S = s; if (s > p.L) { if (p.next) return projS(p.next, s - p.L, x, y, out); e = s - p.L; S = p.L; } else if (s < 0) { e = s; S = 0; }
  const f = clamp(S / DS, 0, p.N - 1.0001), i = f | 0, t = f - i, h = lerp(p.H[i], p.H[i + 1], t); let X = lerp(p.X[i], p.X[i + 1], t), Y = lerp(p.Y[i], p.Y[i + 1], t), Z = lerp(p.Z[i], p.Z[i + 1], t); if (e) { X += Math.sin(h) * e; Z -= Math.cos(h) * e; }
  const dx = X - CV.x, dz = Z - CV.z, cz = dx * CV.sh - dz * CV.ch; if (cz < 0.5) return false; const rx = Math.cos(h - CV.h), k = FOC / cz;
  out.cz = cz; out.k = k; out.x = X0 + (dx * CV.ch + dz * CV.sh + rx * x) * k; out.y = Y0 - (Y + y - CV.y - CV.slope * cz) * k; out.hd = h - CV.h; return true;
}
// ---------- which pieces are in sight, nearest first ----------
function inSight() {
  const L = RV.list; L.length = 0; const add = (p, d, back) => { if (d > RV.far || L.some((q) => q.p === p)) return; L.push({ p, d }); const e = d + p.L; if (e < RV.far) { if (p.children.length === 2) { const fid = NET.on && NET.phase === 'race' && NET.forks[p.id]; for (const c of p.children) if (!fid || c.id === fid) add(c, e); } else if (p.next) add(p.next, e); } };
  const p = CV.p; add(p, -CV.s);
  if (p.side && p.parent && CV.s < 1100 && !(NET.on && NET.phase === 'race' && NET.forks[p.parent.id])) { const sib = p.parent.children[p.side < 0 ? 1 : 0]; if (!L.some((q) => q.p === sib)) L.push({ p: sib, d: -CV.s, sib: true }); }
  if (PC.piece && PC.piece !== p && !L.some((q) => q.p === PC.piece)) add(PC.piece, p.L - CV.s);
  // make what is needed, one new piece a frame ahead of time; drop what is far behind
  let made = 0; for (const q of L) if (!q.p.gpu) { if (q.d < 1500 || !made) { pieceUpload(q.p); made++; } }
  if (!made) decorAhead(2.5);
  if (!made && (G.tickN = (G.tickN || 0) + 1) % 30 === 0) { for (const c of p.children.concat(p.next ? [p.next] : [])) if (!c.gpu && c.decorated) { pieceUpload(c); break; } if (RV.live.size > 6) for (const q of RV.live) if (!L.some((z) => z.p === q) && !p.children.includes(q) && q !== p.next && q !== p.parent && q !== PC.piece) { pieceDrop(q); break; } }
  return L;
}
// first index of a far-to-near list whose s is at or below v
function firstBelow(a, v) { let lo = 0, hi = a.length; while (lo < hi) { const m = (lo + hi) >> 1; if (a[m] > v) lo = m + 1; else hi = m; } return lo; }
function setCommon(P, p) {
  U3(P, 'uCam', [CV.x - p.X[0], CV.y - p.Y[0], CV.z - p.Z[0]]); 
}
function setLight(P) { const E = RV.env; U4(P, 'uView', CV.sh, CV.ch, CV.slope, CV.h); U4(P, 'uScr', FOC, X0, Y0, RH); U4(P, 'uFog', E.fogN, E.fogF, E.fogMax, 0); U3(P, 'uHaze', E.haze); U3(P, 'uLit', E.lit); U3(P, 'uShd', E.shd); U1(P, 'uT', RV.t); U1(P, 'uEmis', E.emis); U1(P, 'uHead', E.head); U2(P, 'uCar', PC.x || 0, 0); U1(P, 'uFar', RV.far); if (P.u.uBrush) { bindTex(7, GLX.tex.brush); U1i(P, 'uBrush', 7); } }
// how the hour of the day lights things: day pictures multiplied by sun and shade colours
function envFor(T) {
  const el = clamp(T.sunEl / 40, -0.2, 1), day = sstep(clamp((T.sunEl - 1) / 30, 0, 1)), low = 1 - day, nt = clamp(T.night || 0, 0, 1), wet = T.wet || 0;
  const mix3 = (a, b, t) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
  let lit = mix3([1.05, 1.03, 0.99], [1.10, 0.80, 0.58], low), shd = mix3([0.55, 0.60, 0.80], [0.46, 0.42, 0.62], low);
  if (wet) { lit = mix3(lit, [0.74, 0.79, 0.86], wet); shd = mix3(shd, [0.56, 0.61, 0.70], wet); }
  if (nt) { lit = mix3(lit, [0.27, 0.32, 0.56], nt); shd = mix3(shd, [0.19, 0.22, 0.42], nt); }
  return { lit, shd, haze: hex3(T.haze), fogN: T.fogN, fogF: T.fogF, fogMax: T.fogMax, emis: lerp(0.05, 0.20, low) + nt * 0.46 + wet * 0.08, head: nt * 0.95 + wet * 0.12 + low * 0.10, low, day, night: nt, wet, sat: 1.17 + low * 0.03, glit: (1 - wet) * (1 + low * 1.6) * (1 - nt * 0.6) };
}
function attr(loc, n, stride, off, div) { gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, n, gl.FLOAT, false, stride, off); gl.vertexAttribDivisor(loc, div || 0); }
function attrsOff(n) { for (let i = 0; i < n; i++) { gl.disableVertexAttribArray(i); gl.vertexAttribDivisor(i, 0); } }
// ---------- one frame of the world ----------
function renderFrame(T) {
  RV.t = G.t; RV.T = T; const E = (RV.env = envFor(T)), S = RV.stats; S.land = S.cards = S.faces = 0;
  const L = inSight(); const F = GLX.fbo.scene; gl.bindFramebuffer(gl.FRAMEBUFFER, F.fb); gl.viewport(0, 0, RV.pw, RV.ph);
  gl.disable(gl.BLEND); gl.enable(gl.DEPTH_TEST); gl.depthMask(true); gl.depthFunc(gl.LEQUAL); gl.stencilMask(255); gl.disable(gl.STENCIL_TEST); gl.clearColor(0, 0, 0, 1); gl.clearDepth(1); gl.clearStencil(0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT | gl.STENCIL_BUFFER_BIT);
  attrsOff(5);
  // the land
  let P = GLX.prog.land; gl.useProgram(P.p); setLight(P); bindTex(0, RV.noiseTex); bindTex(1, RV.bandTex); bindTex(2, GLX.tex.ground, true); U1i(P, 'uNoise', 0); U1i(P, 'uBand', 1); U1i(P, 'uGround', 2); U1i(P, 'uRow', 3); U1i(P, 'uHgt', 4); gl.uniform1fv(P.u.uLD, LD); U1(P, 'uWet', E.wet); U1(P, 'uGlit', E.glit); U3(P, 'uHor', hex3(T.hor)); U3(P, 'uSky', hex3(mixHex(T.top, T.hor, 0.35)));
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, RV.landIx);
  for (const q of L) {
    const p = q.p, g = p.gpu; if (!g) continue; setCommon(P, p); bindTex(3, g.row); bindTex(4, g.hgt); U1i(P, 'uN', p.N); U1(P, 'uGS', p.gS % 20000);
    for (let k = 0; k < 4; k++) { const x = p.xings && p.xings[k]; if (P.u.uXing) { RV.xing = RV.xing || new Float32Array(16); RV.xing.set([x || 0, 0, 0, x ? 1 : 0], k * 4); } } if (P.u.uXing) gl.uniform4fv(P.u.uXing, RV.xing);
    // finer near, coarser far, always on the same rows
    const cam = Math.max(0, -q.d) / DS, base = Math.max(0, Math.floor(cam / 16) * 16 - 16), rel = (q.d > 0 ? q.d : 0) / DS; const seg = [[1, 160], [2, 640], [8, 1200]]; let r = base, tail = p.children.length || p.next ? 0 : 900;
    for (const [st, lim0] of seg) { const lim = q.sib ? Math.min(lim0, 900 - base) : lim0; if (lim <= 0) break; const end = Math.min(base + lim - Math.round(rel), p.N - 1 + tail); while (r < end) { const n = Math.min(128, Math.ceil((end - r) / st)); if (n <= 0) break; U1i(P, 'uBase', r); U1i(P, 'uStep', st); gl.drawElements(gl.TRIANGLES, n * RV.rowIx, gl.UNSIGNED_SHORT, 0); S.land += n; r += n * st; if (r >= p.N - 1 && !tail) break; } }
  }
  // the sky behind it all
  gl.depthMask(false); P = GLX.prog.sky; gl.useProgram(P.p); U2(P, 'uSize', RW, RH); bindTex(7, GLX.tex.brush); U1i(P, 'uBrush', 7); U1(P, 'uHy', horizonY()); U1(P, 'uAz', CV.h); U1(P, 'uT', RV.t); for (const [n, k] of [['uTop', 'top'], ['uHor', 'hor'], ['uLow', 'low'], ['uGlow', 'glow'], ['uCl', 'cl'], ['uCs', 'cs'], ['uHaze', 'haze']]) U3(P, n, hex3(T[k])); U3(P, 'uLit', E.lit); U1(P, 'uNight', E.night);
  { const sx = angWrap(T.sunAz * D2R - CV.h) * FOC, sy = T.sunEl * D2R * FOC * 0.62; U4(P, 'uSun', sx, sy, E.wet > 0.5 || E.night > 0.5 ? 0 : 0.35 + 0.65 * E.low, 26 + 90 * E.low); } U4(P, 'uBk', BG.fade || 0, 0.36 + 0.24 * E.low + E.wet * 0.3, 0, 0);
  bindTex(0, BG.cloudTex || RV.blank()); bindTex(1, (BG.set && BG.set.tex) || RV.blank()); bindTex(2, (BG.next && BG.next.tex) || (BG.set && BG.set.tex) || RV.blank()); U1i(P, 'uCloud', 0); U1i(P, 'uBackA', 1); U1i(P, 'uBackB', 2); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.depthMask(true);
  gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
  // the pen goes round the land, reading its depth; then back to the sheet for everything that stands on it
  P = GLX.prog.ink; gl.bindFramebuffer(gl.FRAMEBUFFER, F.ink); gl.disable(gl.DEPTH_TEST); gl.useProgram(P.p); setLight(P); bindTex(6, RV.noiseTex); U1i(P, 'uNoise', 6); bindTex(0, F.depth); U1i(P, 'uDepth', 0); U2(P, 'uPx', 1 / RW, 1 / RH); gl.drawArrays(gl.TRIANGLES, 0, 3); bindTex(0, null); gl.bindFramebuffer(gl.FRAMEBUFFER, F.fb); gl.enable(gl.DEPTH_TEST);
  bindTex(0, GLX.tex.page, true); bindTex(1, GLX.tex.light, true);
  dynGround();
  // the shadows of everything standing near the road, each spot darkened once
  P = GLX.prog.shadow; gl.useProgram(P.p); setLight(P); U1i(P, 'uPage', 0); const sf = 150; U1(P, 'uFar', sf); U2(P, 'uSun', 0.80 + 0.5 * E.low, 0.30); U4(P, 'uInk', 0.05, 0.06, 0.17, (0.40 - 0.12 * E.low) * (1 - E.wet * 0.75) * (1 - E.night * 0.8));
  gl.enable(gl.STENCIL_TEST); gl.stencilFunc(gl.EQUAL, 0, 255); gl.stencilOp(gl.KEEP, gl.KEEP, gl.INCR); gl.depthMask(false);
  const cards = (P, far, lo) => { for (let z = L.length - 1; z >= 0; z--) { const q = L[z], g = q.p.gpu; if (!g || !g.cn) continue; const cs = Math.max(0, -q.d), a = firstBelow(g.cs, cs + far - Math.max(0, q.d)), b = firstBelow(g.cs, cs + (lo || 0)); if (b <= a) continue; setCommon(P, q.p); gl.bindBuffer(gl.ARRAY_BUFFER, g.cards); for (let i = 0; i < 4; i++) attr(i, 4, 64, a * 64 + i * 16, 1); gl.drawArraysInstanced(gl.TRIANGLES, 0, 6, b - a); S.cards += b - a; } };
  if (E.night < 0.95) cards(P, sf, 0); dynShadows(); gl.disable(gl.STENCIL_TEST); gl.depthMask(true); attrsOff(5);
  // faces, then pictures, far to near
  P = GLX.prog.face; gl.useProgram(P.p); setLight(P); U1i(P, 'uPage', 0); U1i(P, 'uLight', 1);
  for (let z = L.length - 1; z >= 0; z--) { const q = L[z], g = q.p.gpu; if (!g || !g.fn) continue; const cs = Math.max(0, -q.d), a = firstBelow(g.fs, cs + 1500 - Math.max(0, q.d)), b = firstBelow(g.fs, cs - 12); if (b <= a) continue; setCommon(P, q.p); gl.bindBuffer(gl.ARRAY_BUFFER, g.faces); attr(0, 4, 44, 0); attr(1, 4, 44, 16); attr(2, 3, 44, 32); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, RV.quadIx); gl.drawElements(gl.TRIANGLES, (b - a) * 6, gl.UNSIGNED_INT, a * 24); S.faces += b - a; }
  dynFaces(); attrsOff(5);
  P = GLX.prog.card; gl.useProgram(P.p); setLight(P); U1i(P, 'uPage', 0); U1i(P, 'uLight', 1); cards(P, RV.far, -1); attrsOff(5);
  // overhead wires
  P = GLX.prog.flat; gl.useProgram(P.p); setLight(P); U1(P, 'uBias', 0); gl.lineWidth(1); gl.depthMask(false);
  for (const q of L) { const g = q.p.gpu; if (!g || !g.wn) continue; const cs = Math.max(0, -q.d), a = firstBelow(g.ws, cs + 260 - Math.max(0, q.d)), b = firstBelow(g.ws, cs); if (b <= a) continue; setCommon(P, q.p); gl.bindBuffer(gl.ARRAY_BUFFER, g.wires); attr(0, 4, 32, 0); attr(1, 4, 32, 16); gl.drawArrays(gl.LINES, a * 2, (b - a) * 2); }
  gl.depthMask(true); attrsOff(5);
}
RV.blank = () => RV._blank || (RV._blank = (() => { const c = canvas(4, 4); return picTex(c, { wrap: gl.REPEAT }); })());
// ---------- pictures the CPU places, in screen pixels at a depth ----------
// verts: x, y, z, u, v, M4, N4, O4 = 17 floats
const DYN = { n: 0 };
function dynQuad(x0, y0, x1, y1, z, u0, v0, u1, v1, M, N, O) {
  const a = RV.dyn, V = [[x0, y0, u0, v0], [x1, y0, u1, v0], [x1, y1, u1, v1], [x0, y1, u0, v1]]; let k = DYN.n * 68; if (k + 68 > a.length) return;
  for (let c = 0; c < 4; c++, k += 17) { const q = V[c]; a[k] = q[0]; a[k + 1] = q[1]; a[k + 2] = z; a[k + 3] = q[2]; a[k + 4] = q[3]; a[k + 5] = M[0]; a[k + 6] = M[1]; a[k + 7] = M[2]; a[k + 8] = M[3]; a[k + 9] = N[0]; a[k + 10] = N[1]; a[k + 11] = N[2]; a[k + 12] = N[3]; a[k + 13] = O[0]; a[k + 14] = O[1]; a[k + 15] = O[2]; a[k + 16] = O[3]; }
  DYN.n++;
}
// four free corners [x, y, z], for things lying on the road or tumbling
function dynPoly(q, uv, M, N, O) { const a = RV.dyn; let k = DYN.n * 68; if (k + 68 > a.length) return; for (let c = 0; c < 4; c++, k += 17) { a[k] = q[c][0]; a[k + 1] = q[c][1]; a[k + 2] = q[c][2]; a[k + 3] = uv[c][0]; a[k + 4] = uv[c][1]; a.set(M, k + 5); a.set(N, k + 9); a.set(O, k + 13); } DYN.n++; }
function dynFlush(prog, setup) {
  if (!DYN.n) return; const P = GLX.prog[prog]; gl.useProgram(P.p); setLight(P); U2(P, 'uSize', RW, RH); if (setup) setup(P);
  gl.bindBuffer(gl.ARRAY_BUFFER, RV.dynBuf); gl.bufferData(gl.ARRAY_BUFFER, RV.dyn.subarray(0, DYN.n * 68), gl.STREAM_DRAW); attr(0, 3, 68, 0); attr(1, 2, 68, 12); attr(2, 4, 68, 20); attr(3, 4, 68, 36); attr(4, 4, 68, 52);
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, RV.quadIx); gl.drawElements(gl.TRIANGLES, DYN.n * 6, gl.UNSIGNED_INT, 0); attrsOff(5); DYN.n = 0;
}
const NO4 = [0, 0, 1, 1];
// an atlas picture standing at a screen point: its ground line on y, k px a metre
function picAt(name, x, y, z, k, o) {
  const S = SPR[name] || SPR[pickVar(name, Math.random)]; if (!S) return; o = o || {}; const sc = (o.scale || 1) * k / S.ppm, w = S.w * sc * (o.sx || 1), h = S.h * sc, ax = o.flip ? 1 - S.ax : S.ax, x0 = x - ax * w, y1 = y + (1 - S.base) * h;
  const u0 = o.flip ? S.x + S.w : S.x, u1 = o.flip ? S.x : S.x + S.w; dynQuad(x0, y1 - h, x0 + w, y1, z, u0, S.y, u1, S.y + S.h, [S.pg, o.lit == null ? 1 : o.lit, o.glow || 0, o.a == null ? 1 : o.a], o.tint ? [o.tint[0], o.tint[1], o.tint[2], 1] : [1, 1, 1, 1], NO4);
}
const picFlush = () => dynFlush('pic', (P) => { U1i(P, 'uPage', 0); U1i(P, 'uLight', 1); bindTex(0, GLX.tex.page, true); bindTex(1, GLX.tex.light, true); });
// a dark soft shape on the road under something len x wid metres at (s, x)
function blobAt(p, s, x, len, wid, a, y) {
  const A = {}, dx = 0.22 + 0.25 * RV.env.low, q = []; for (const [ds, dw] of [[len * 0.52, -0.5], [len * 0.52, 0.52], [-len * 0.47, 0.52], [-len * 0.47, -0.5]]) { if (!projS(p, s + ds, x + dw * wid + dx * (0.5 + dw), (y || 0) + 0.02, A)) return; q.push([A.x, A.y, A.cz * 0.985 - 0.05]); }
  dynPoly(q, [[-1, -1], [1, -1], [1, 1], [-1, 1]], [0.05, 0.05, 0.13, a], NO4, NO4);
}
// ---------- the final look and out to the glass ----------
function lookPass(o) {
  const F = GLX.fbo; gl.disable(gl.DEPTH_TEST); gl.disable(gl.BLEND); gl.disable(gl.STENCIL_TEST); attrsOff(5);
  const full = (P, f, w, h) => { gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.viewport(0, 0, w, h); gl.useProgram(P.p); };
  let P = GLX.prog.bright; full(P, F.b1.fb, F.b1.w, F.b1.h); bindTex(0, F.scene.tex[0]); bindTex(1, F.scene.tex[1]); U1i(P, 'uA', 0); U1i(P, 'uB', 1); gl.drawArrays(gl.TRIANGLES, 0, 3);
  P = GLX.prog.blur; for (let i = 0; i < 2; i++) { const k = 1 + i * 1.6; full(P, F.b2.fb, F.b2.w, F.b2.h); bindTex(0, F.b1.tex[0]); U1i(P, 'uA', 0); U2(P, 'uD', k / F.b1.w, 0); gl.drawArrays(gl.TRIANGLES, 0, 3); full(P, F.b1.fb, F.b1.w, F.b1.h); bindTex(0, F.b2.tex[0]); U2(P, 'uD', 0, k / F.b1.h); gl.drawArrays(gl.TRIANGLES, 0, 3); }
  P = GLX.prog.look; full(P, F.look.fb, F.look.w, F.look.h); bindTex(7, GLX.tex.brush); U1i(P, 'uBrush', 7); bindTex(6, RV.noiseTex); U1i(P, 'uNoise', 6); U1(P, 'uBoil', reduceMotion || G.fx === false ? 0 : 1.9); U1(P, 'uPaper', 0.17); bindTex(0, F.scene.tex[0]); bindTex(1, F.b1.tex[0]); U1i(P, 'uA', 0); U1i(P, 'uB', 1); U2(P, 'uSize', RW, RH); U2(P, 'uCtr', 0.5, 1 - (horizonY() + 26) / RH); U1(P, 'uSpeed', o.speed || 0); const E = RV.env || { sat: 1, low: 0, night: 0, wet: 0 }; U1(P, 'uBloom', 0.75 + 0.35 * E.night); U1(P, 'uSat', E.sat - E.wet * 0.18); U1(P, 'uVig', 0.20 + 0.10 * E.night); U1(P, 'uFlash', RV.flash); U3(P, 'uFlashC', RV.flashC); U1(P, 'uT', RV.t); U1(P, 'uRain', E.wet); U3(P, 'uGain', o.gain || [1.075, 1.06, 1.03]); U3(P, 'uLift', o.lift || [0.012, 0.008, 0.022]); gl.drawArrays(gl.TRIANGLES, 0, 3);
  outPass(F.look.tex[0]);
}
function outPass(tex) { const P = GLX.prog.out; gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, view.width, view.height); gl.useProgram(P.p); bindTex(0, tex); U1i(P, 'uA', 0); U2(P, 'uSize', RV.pw, RV.ph); U2(P, 'uOut', view.width, view.height); gl.drawArrays(gl.TRIANGLES, 0, 3); }
