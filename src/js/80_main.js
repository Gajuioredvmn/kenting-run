// ===================== main: boot, loop, render =====================
const G = { state: 'boot', mode: 'attract', paused: false, t: 0, speed: 1 };
let VW = 1, VH = 1;
// how finely the sheet is drawn: as the player asks, and a step coarser each time the phone cannot keep up
const FINE = { cap: 2.5, slow: 0, n: 0 }, sheetFine = () => (window.__SS || (G.quality === 'low' ? 1.25 : G.quality === 'max' ? 3 : FINE.cap));
function fineWatch(ms) { if (G.halt || document.hidden || (G.quality || 'high') !== 'high') return; FINE.slow = lerp(FINE.slow, ms > 23 ? 1 : 0, 0.02); if (++FINE.n > 150 && FINE.slow > 0.45 && FINE.cap > 1.34) { FINE.cap = Math.max(1.34, FINE.cap - 0.4); FINE.n = 0; FINE.slow = 0; resize(); } }
function resize() {
  VW = Math.max(1, innerWidth); VH = Math.max(1, innerHeight);
  RW = clamp(Math.round((RH * VW) / VH), 300, 860); RW += RW & 1; X0 = RW / 2;
  const dpr = Math.min(3, window.devicePixelRatio || 1); view.width = Math.round(VW * dpr); view.height = Math.round(VH * dpr);
  SS = clamp(view.height / RH, 1, sheetFine()); hudView.width = Math.round(RW * HS); hudView.height = RH * HS; vctx.imageSmoothingEnabled = true;
  renderResize(); hudResize();
}
addEventListener('resize', resize);
function buildWorld() {
  buildRoute(); decoratePiece(ROUTE.root);
}
const _todA = {};
function stageTod(p, s) { const d = p.def, t = clamp(s / p.L, 0, 1); return todMix(TOD[d.tod[0]], TOD[d.tod[1]], t, _todA); }
// the backdrop of the stage we are in, cross-fading into the next one over the last stretch
function backdropFor(p) { return buildBackdrop(p.def.pano); }
function updateBackdrop() {
  const p = CV.p || PC.piece; if (!p) return;
  if (p.side && p.parent && CV.s < 700) { BG.set = backdropFor(p.parent); BG.next = backdropFor(p); BG.fade = sstep(clamp(CV.s / 700, 0, 1)); }
  else { BG.set = backdropFor(p); const left = p.L - CV.s; if (p.next && left < 600) { BG.next = backdropFor(p.next); BG.fade = sstep(clamp((600 - left) / 600, 0, 1)); } else { BG.next = null; BG.fade = 0; } }
  for (const c of p.children) backdropFor(c);
  if (BG.next && (!BG.next.tex || BG.next === BG.set)) { BG.next = null; BG.fade = 0; }
}
function render() {
  vctx.setTransform(HS, 0, 0, HS, 0, 0); vctx.clearRect(0, 0, RW, RH);
  if (!CV.p || GLX.lost) return;
  const T = todFor(CV.p, CV.s);
  renderFrame(T); drawMovers(); airDraw(); fxDraw();
  const sp = reduceMotion || G.fx === false ? 0 : clamp((PC.v - 24) / 55, 0, 1) * (RACE.state === 'run' ? 1 : 0.5) + (PC.nitroT > 0 ? 0.5 : 0);
  lookPass({ speed: sp }); RV.flash = Math.max(0, RV.flash - 0.04);
  if (RACE.state === 'ignition') drawIgnition(); else drawPixHud();
}
// an hour of the day laid over another in place
function todInto(T, b, t) { if (t <= 0) return T; T.sunAz = lerp(T.sunAz, b.sun[0], t); T.sunEl = lerp(T.sunEl, b.sun[1], t); for (const k of TODK) T[k] = mixHex(T[k], b[k], t); for (const k of TODN) T[k] = lerp(T[k] || 0, b[k] || 0, t); return T; }
const RAIN_NIGHT = Object.assign({}, TOD.night, { wet: 1, fogN: 80, fogF: 1000, fogMax: 0.86, top: 0x0c1226, hor: 0x232c48, haze: 0x1c2440 });
function todFor(p, s) {
  let T = stageTod(p, s); if (ROGUE.on) return rogueTod(T); const w = G.mode === 'play' ? UI.when : UI.night ? 'night' : 'day';
  if (w === 'night') todInto(T, TOD.night, 1); else if (w === 'dusk') { const C = courseLayout(), n = C.nodes[p.id], f = ((n ? n.row : 0) + clamp(s / p.L, 0, 1)) / C.rows.length; if (f < 0.5) { todInto(T, TOD.golden, 1); todInto(T, TOD.sunset, f * 2); } else { todInto(T, TOD.sunset, 1); todInto(T, TOD.dusk, Math.min(1, (f - 0.5) * 2.4)); } }
  if (WX.k > 0 && G.mode === 'play') todInto(T, w === 'night' ? RAIN_NIGHT : TOD.rain, sstep(WX.k) * (w === 'dusk' ? 0.8 : 1)); return T;
}
let last = performance.now();
function frame(now) {
  requestAnimationFrame(frame);
  if (G.halt) return;   // tests stop the loop and drive frames by hand
  let dt = Math.min(0.05, (now - last) / 1000); fineWatch(now - last); last = now;
  dt *= G.speed;
  if (GLX.lost) return;
  if (G.mode === 'ending') { drawEnding(dt); drawHud(dt); return; }
  if (UI.scr === 'garage') { drawGarage(dt); drawHud(dt); return; }
  if (UI.scr === 'map') return;   // the paper covers the whole of it
  // fixed sub-steps keep the physics steady when tests run the clock fast
  if (!G.paused) { const steps = Math.max(1, Math.ceil(dt / 0.02)), h = dt / steps; for (let i = 0; i < steps; i++) tick(h); }
  if (G.state === 'race') {
    updateCamera(G.paused ? 0 : dt);
    updateBackdrop();
    engineUpdate(PC.rpm, PC.redline, RACE.state === 'run' || RACE.state === 'countdown' ? PC.throttle : 0, PC.v, PC.slip, PC.offroad, G.mode !== 'play' || (RACE.state === 'ignition' && !IGN.caught), PC.drift > 0 && !PC.crash);
    uiFrame(); ambUpdate();
  }
  render();
  drawHud(G.paused ? 0 : dt);
}
function tick(dt) {
  G.t += dt;
  if (G.state === 'race') {
    readControls(dt);
    hazardsUpdate(dt);
    raceUpdate(dt);
    trafficUpdate(dt); RIVALS.update(dt);
    GHOST.record(dt); GHOST.update();
    netUpdate(dt);
    fxUpdate(dt); airUpdate(dt);
  }
}
async function loadFonts() {
  if (!document.fonts || !document.fonts.load) return;
  const want = ['16px "KR Marker"', '16px "KR Hand"'];
  try { await Promise.race([Promise.all(want.map((f) => document.fonts.load(f, '高雄墾丁0123'))), new Promise((r) => setTimeout(r, 6000))]); } catch (e) { /* fonts are optional */ }
}
async function boot() {
  bootBar(0.02);
  if (!glInit()) { bootFail('這台裝置的瀏覽器沒有 WebGL2，請更新瀏覽器再試一次。'); return; }
  resize();
  try {
    ASSET.onprog = (k) => bootBar(0.05 + k * 0.8); const t0 = performance.now();
    ATLAS = await (await fetch(ASSET.base + 'atlas.json' + ASSET.v)).json(); registerSprites();
    const N = ATLAS.scenery.n, TN = ATLAS.traffic ? ATLAS.traffic.n : 0, seq = (n, f) => Promise.all(Array.from({ length: n }, (_, i) => loadImg(f(i))));
    const [pg, li, tr, tm, gr] = await Promise.all([pagesTex(N, (i) => 'p' + i + '.webp', 2048), pagesTex(N, (i) => 'l' + i + '.webp', 1024, { red: true }), seq(TN, (i) => 't' + i + '.webp'), seq(TN, (i) => 'tm' + i + '.webp'), loadImg('ground.webp'), loadFonts(), loadClouds(), loadImg('brush.webp').then((im) => { GLX.tex.brush = picTex(im, { mip: true, premul: false, wrap: gl.REPEAT, wrapT: gl.REPEAT }); })]);
    aliasSpr('taipei101', 'taipei'); aliasSpr('jijitrain', 'alitrain'); aliasSpr('boxes', 't_boxes'); GLX.tex.page = pg; GLX.tex.light = li; GLX.img = {}; GLX.trafSz = tr.map((im) => [im.width, im.height]);
    GLX.tex.trafT = tr.map((im) => picTex(im, { mip: true })); GLX.tex.trafM = tm.map((im) => picTex(im, { near: true, premul: false }));
    const N1 = gr.width, tiles = ATLAS.ground.map((_, i) => { const q = canvas(N1, N1); q.getContext('2d').drawImage(gr, 0, -N1 * i); return q; }); GLX.tex.ground = arrayTex(tiles, N1, N1, { wrap: gl.REPEAT, levels: Math.log2(N1) + 1, premul: false }); if (GLX.aniso) gl.texParameterf(gl.TEXTURE_2D_ARRAY, GLX.aniso.TEXTURE_MAX_ANISOTROPY_EXT, 6);
    { const [da, ga] = await Promise.all([loadImg('dash.webp'), loadImg('garage.webp')]); GLX.img.dash = da; GLX.tex.garage = picTex(ga, {}); }
    bootBar(0.88); sceneInit(); renderResize(); await new Promise((r) => setTimeout(r)); bootBar(0.93); buildWorld(); buildBackdrop('kaohsiung');
    fxInit(); uiInit(); avatarInit(); await carArt(CARS[RACE.carIdx || 0].id).load; bootBar(1); G.bootMs = Math.round(performance.now() - t0);
  } catch (e) { console.error(e); bootFail('資料沒有載入完成，請檢查網路後重新整理。'); return; }
  startAttract(); bootDone();
  requestAnimationFrame(frame);
}
function bootBar(k) { const b = $('bootbar'); if (b) b.style.width = Math.round(k * 100) + '%'; }
function bootFail(t) { const b = $('boot'); if (b) { b.classList.add('fail'); $('bootmsg').textContent = t; } }
function bootDone() { const b = $('boot'); if (b) { b.classList.add('done'); setTimeout(() => b.remove(), 700); } }
// ---------- debug hooks for automated tests ----------
window.__missing = () => Deco.missing;
window.__kr = {
  G, ROUTE, SPR, SPRL, PC, RACE, BOT, TRAFFIC, CTL, RV, CV, FX, CARS, BG, STAGES, TOD, DYN, GLX, SIDES, CAM, projS, landAt, drawCarAt, carLook, carArt, spawnVehicle, get ATLAS() { return ATLAS; }, get HAZ() { return HAZ; }, get GHOST() { return GHOST; }, get NET() { return NET; }, get UI() { return UI; }, get SET() { return SET; }, get ROGUE() { return ROGUE; }, get HUD() { return HUD; },
  race(i, auto) { G.state = 'race'; raceStart(i || 0, auto !== false); },
  bot(on, forks, skill) { BOT.on = on !== false; BOT.forks = forks || []; BOT.forkI = 0; BOT.skill = skill || 1; },
  speed(k) { G.speed = k; }, halt(on) { G.halt = !!on; },
  sim(sec, h) { h = h || 1 / 60; const n = Math.round(sec / h); for (let i = 0; i < n; i++) { tick(h); if (RACE.state === 'goal' && RACE.goalT > 1 || RACE.state === 'timeup' && RACE.overT > 1) break; } return this.state(); },
  // a place by stage id (or path like s1>s2s>s3se), metres along, metres aside
  goto(id, s, x) { let p = ROUTE.root; const path = String(id).split('>'); if (path.length === 1 && path[0] !== 's1') p = ROUTE.pieces.find((q) => q.id === path[0]); else for (const k of path.slice(1)) p = p.children.find((c) => c.id === k) || p.next; PC.piece = p; PC.s = s; if (x != null) PC.x = x; else PC.x = p.hw(s) - LANE * 1.5; PC.v = 40; PC.vx = 0; CAM.init = false; if (!p.decorated) decoratePiece(p); updateCamera(0.01); updateBackdrop(); return p.id; },
  snap(dt) { if (dt) { const n = Math.max(1, Math.ceil(dt / 0.02)); for (let i = 0; i < n; i++) tick(dt / n); updateCamera(dt); } updateBackdrop(); render(); drawHud(dt || 0); const c = canvas(RW, RH), g = c.getContext('2d'); g.drawImage(view, 0, 0, view.width, view.height, 0, 0, RW, RH); return view.toDataURL('image/png'); },
  run() { RACE.state = 'run'; RACE.countdown = 0; }, cam(o) { Object.assign(CAM.cfg, o); CAM.init = false; return CAM.cfg; },
  state() { return { st: RACE.state, piece: PC.piece.id, s: Math.round(PC.s), x: +PC.x.toFixed(2), v: Math.round(kmh(PC.v)), gear: PC.gear, time: +RACE.time.toFixed(1), el: +RACE.elapsed.toFixed(1), route: RACE.route.join('>'), crashes: RACE.crashes, splits: RACE.splits.map((q) => q.id + ':' + q.t.toFixed(1)), traffic: TRAFFIC.list.length }; },
  spawn(type, ds, x, v) { const p = PC.piece, veh = spawnVehicle(p, PC.s + ds) || spawnVehicle(p, PC.s + ds + 30); if (!veh) return null; veh.s = PC.s + ds; veh.type = type; const T = VTYPES[type]; if (T) { veh.len = T.len; veh.wid = T.wid; } dressVehicle(veh); if (x != null) veh.x = veh.lane = x; if (v != null) veh.v = veh.v0 = v; TRAFFIC.list.push(veh); return veh.art; },
  exec(code) { return eval(code); },
};
boot();
