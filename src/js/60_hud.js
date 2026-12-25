// ===================== what the driver reads: street furniture, in pixels =====================
// The time is a pedestrian signal (its little green man runs faster as the seconds go), messages come up on the motorway's
// amber LED boards, the start is a three-lens traffic light, the pads are road signs.  All of it on the game's own pixels.
const hudCanvas = $('hud'), hud = hudCanvas.getContext('2d');   // the sharp layer over the pixels: only the drivers' photos
let HDPR = 1;
const HUD = { msgs: [], show: false, fork: null, carVisible: true, pops: [], stamp: null, sl: 0, sr: 0, money: 0, moneyShown: 0 };
function hudResize() {
  HDPR = Math.min(window.devicePixelRatio || 1, 2); hudCanvas.width = Math.round(innerWidth * HDPR); hudCanvas.height = Math.round(innerHeight * HDPR);
  const cs = getComputedStyle(document.documentElement), px = (n) => parseFloat(cs.getPropertyValue(n)) || 0; HUD.sl = Math.max(8, px('--isl')); HUD.sr = Math.max(8, px('--isr'));
  layoutPads();
}
addEventListener('resize', hudResize);
function hudMsg(text, sub, col, dur, big) { HUD.msgs = HUD.msgs.filter((m) => m.text !== text); HUD.msgs.push({ text, sub, col: col || '#ffd23a', t: 0, dur: dur || 2.2, big: big !== false }); if (HUD.msgs.length > 2) HUD.msgs.shift(); }
// a word floating up from the car
function hudPop(text, col, x, y) { const lp = HUD.pops[HUD.pops.length - 1], up = lp && lp.t < 0.45 ? (lp.up || 0) + 17 : 0; HUD.pops.push({ text, col: col || '#ffe060', t: 0, x: x == null ? (PC.scrX || X0) : x, y: (y == null ? (PC.scrY || 260) - 96 : y) - up, up }); if (HUD.pops.length > 5) HUD.pops.shift(); }
// ---------- pixel text ----------
const PXF = '"KR Pixel","Noto Sans TC","PingFang TC",sans-serif', PXC = new Map();
function pxCanvas(key, make) { let c = PXC.get(key); if (c) return c; c = make(); if (PXC.size > 500) PXC.clear(); PXC.set(key, c); return c; }
const _mt = canvas(8, 8).getContext('2d');
// text in the 12-row pixel face at a whole multiple k, hard-edged, with an outline
function pxText(str, k, fill, out, o) {
  o = o || {}; return pxCanvas('t|' + str + '|' + k + '|' + fill + '|' + out + '|' + (o.lean || 0), () => {
    _mt.font = '12px ' + PXF; const w = Math.max(1, Math.ceil(_mt.measureText(str).width)), a = canvas(w + 2, 16), g = a.getContext('2d', { willReadFrequently: true }); g.font = '12px ' + PXF; g.textBaseline = 'alphabetic'; g.fillStyle = '#fff'; g.fillText(str, 1, 12);
    const d = g.getImageData(0, 0, w + 2, 16).data, p = out ? k : 0, lean = o.lean || 0, c = canvas((w + 2) * k + p * 2 + 16 * lean, 16 * k + p * 2), q = c.getContext('2d'), on = (x, y) => x >= 0 && y >= 0 && x < w + 2 && y < 16 && d[(y * (w + 2) + x) * 4 + 3] > 110;
    const put = (col, ox, oy) => { q.fillStyle = col; for (let y = 0; y < 16; y++) for (let x = 0; x < w + 2; x++) if (on(x, y)) q.fillRect(p + x * k + ox + Math.round((15 - y) * lean), p + y * k + oy, k, k); };
    if (out) for (const [ox, oy] of [[-1, 0], [1, 0], [0, -1], [0, 1], [-1, -1], [1, -1], [-1, 1], [1, 1], [1, 2], [0, 2]]) put(out, ox * Math.max(1, k * 0.75 | 0), oy * Math.max(1, k * 0.75 | 0)); put(fill, 0, 0); return c; });
}
function blit(c, x, y, al, a) { if (a != null) vctx.globalAlpha = a; vctx.drawImage(c, Math.round(al === 'c' ? x - c.width / 2 : al === 'r' ? x - c.width : x), Math.round(y)); if (a != null) vctx.globalAlpha = 1; }
// the 5 x 7 figures of signals and scoreboards
const FIG = { 1: '00100011000010000100001000010001110', 2: '01110100010000100010001000100011111', 3: '11110000010000101110000010000111110', 4: '00010001100101010010111110001000010', 5: '11111100001111000001000011000101110', 6: '00110010001000011110100011000101110', 7: '11111000010001000100010000100001000', 8: '01110100011000101110100011000101110', 9: '01110100011000101111000010001001100', N: '10001110011010110011100011000110001', '/': '00001000100001000100010000100010000', '-': '00000000000000011111000000000000000', R: '11110100011000111110101001001010001' };
FIG[0] = '01110100011000110001100011000101110';
function figs(str, s, on, off, gap, round) {
  return pxCanvas('f|' + str + '|' + s + '|' + on + '|' + off + '|' + gap, () => { const ch = [...String(str)], cw = 5 * s + (gap == null ? s : gap), c = canvas(ch.length * cw, 7 * s), g = c.getContext('2d'), e = s > 2 && round ? 1 : 0; ch.forEach((q, i) => { const f = FIG[q] || FIG['-']; for (let r = 0; r < 7; r++) for (let k = 0; k < 5; k++) { const l = f[r * 5 + k] === '1'; if (!l && !off) continue; g.fillStyle = l ? on : off; g.fillRect(i * cw + k * s, r * s, s - e, s - e); } }); return c; });
}
// big slanted figures with a dark rim, for the speed
function speedFigs(str, s, a, b) {
  return pxCanvas('s|' + str + '|' + s + '|' + a + b, () => { const ch = [...String(str)], cw = 6 * s, c = canvas(ch.length * cw + 7 * s, 7 * s + 6), g = c.getContext('2d'); for (const pass of [0, 1]) ch.forEach((q, i) => { const f = FIG[q] || FIG['-']; for (let r = 0; r < 7; r++) for (let k = 0; k < 5; k++) if (f[r * 5 + k] === '1') { const x = 3 + i * cw + k * s + Math.round((6 - r) * s * 0.34), y = 2 + r * s; if (!pass) { g.fillStyle = '#0a0c1c'; g.fillRect(x - 2, y - 2, s + 4, s + 5); } else { g.fillStyle = r < 3 ? a : b; g.fillRect(x, y, s, s); } } }); return c; });
}
// ---------- the little green man: a walk of eight strides on a 13 x 17 board of lamps ----------
function greenMan(ph, run, col) {
  const f = Math.floor(ph) & 7; return pxCanvas('m|' + f + run + col, () => { const c = canvas(26, 34), g = c.getContext('2d'), G = Array.from({ length: 17 }, () => new Uint8Array(13)), ln = (x0, y0, x1, y1, w) => { const n = 12; for (let i = 0; i <= n; i++) { const x = x0 + (x1 - x0) * i / n, y = y0 + (y1 - y0) * i / n; for (let a = 0; a < (w || 1); a++) { const X = Math.round(x + a), Y = Math.round(y); if (G[Y] && X >= 0 && X < 13) G[Y][X] = 1; } } };
    const a = f / 8 * TAU, lean = run ? 1.4 : 0.4, hx = 5.5, hy = 9.4, sx = hx + lean, sy = 5, k = run ? 1 : 0.62; ln(sx - 0.4 + lean * 0.5, 1, sx + 1.6 + lean * 0.5, 1); ln(sx - 0.4 + lean * 0.5, 2, sx + 1.6 + lean * 0.5, 2); ln(sx, 3, sx + 1 + lean * 0.4, 3); ln(sx, sy, hx, hy, 2);
    for (const s of [0, Math.PI]) { const u = Math.sin(a + s) * k, kx = hx + u * 3.4, ky = 12.4 - Math.max(0, Math.cos(a + s)) * k * 1.4, fx = kx + (Math.cos(a + s) > 0 ? -2.8 * k - 0.4 : u * 1.4 - 0.3), fy = Math.cos(a + s) > 0 ? 14.6 - k : 16; ln(hx, hy, kx, ky, 2); ln(kx, ky, fx, fy, 1); const v = -Math.sin(a + s) * k; ln(sx, sy + 0.6, sx + v * 2.8, 8); ln(sx + v * 2.8, 8, sx + v * 2.8 + 1.7, 7.6 - Math.abs(v)); }
    for (let y = 0; y < 17; y++) for (let x = 0; x < 13; x++) { g.fillStyle = G[y][x] ? col : 'rgba(255,255,255,.05)'; g.fillRect(x * 2, y * 2, G[y][x] ? 2 : 1, G[y][x] ? 2 : 1); } return c; });
}
function standMan(col) { return pxCanvas('stand' + col, () => { const c = canvas(26, 34), g = c.getContext('2d'); g.fillStyle = col; g.fillRect(10, 2, 6, 6); g.fillRect(8, 9, 10, 12); g.fillRect(5, 9, 2, 12); g.fillRect(19, 9, 2, 12); g.fillRect(8, 21, 4, 12); g.fillRect(14, 21, 4, 12); return c; }); }
// a box with cut corners
function cutBox(g, x, y, w, h, c, r) { r = r == null ? 2 : r; g.fillStyle = c; g.fillRect(x + r, y, w - 2 * r, h); g.fillRect(x, y + r, w, h - 2 * r); if (r > 1) g.fillRect(x + 1, y + 1, w - 2, h - 2); }
// ---------- the motorway's amber board: any words as lamps ----------
function ledBoard(text, sub, col) {
  return pxCanvas('led|' + text + '|' + sub + '|' + col, () => {
    const row = (str) => { _mt.font = '12px ' + PXF; const w = Math.ceil(_mt.measureText(str).width) + 2, a = canvas(w, 15), g = a.getContext('2d', { willReadFrequently: true }); g.font = '12px ' + PXF; g.textBaseline = 'alphabetic'; g.fillStyle = '#fff'; g.fillText(str, 1, 12); return { w, d: g.getImageData(0, 0, w, 15).data }; };
    const A = row(text), B = sub ? row(sub) : null, k = 2, W = Math.max(A.w * k, B ? B.w : 0) + 22, H = 15 * k + (B ? 17 : 0) + 9, c = canvas(W, H), g = c.getContext('2d'); cutBox(g, 0, 0, W, H, '#2c3036', 3); cutBox(g, 1, 1, W - 2, H - 2, '#4a5058', 2); cutBox(g, 3, 3, W - 6, H - 6, '#0b0a0c', 1);
    g.fillStyle = 'rgba(255,170,40,.07)'; for (let y = 5; y < H - 5; y += 2) for (let x = 6; x < W - 6; x += 2) g.fillRect(x, y, 1, 1);
    const x0 = (W - A.w * k) >> 1; for (let y = 0; y < 15; y++) for (let x = 0; x < A.w; x++) if (A.d[(y * A.w + x) * 4 + 3] > 110) { g.globalAlpha = 0.28; g.fillStyle = col; g.fillRect(x0 + x * k - 1, 4 + y * k - 1, k + 2, k + 2); }
    g.globalAlpha = 1; g.fillStyle = col; for (let y = 0; y < 15; y++) for (let x = 0; x < A.w; x++) if (A.d[(y * A.w + x) * 4 + 3] > 110) g.fillRect(x0 + x * k, 4 + y * k, k, k);
    if (B) { const x1 = (W - B.w) >> 1; g.fillStyle = '#ffb63c'; for (let y = 0; y < 15; y++) for (let x = 0; x < B.w; x++) if (B.d[(y * B.w + x) * 4 + 3] > 110) g.fillRect(x1 + x, 15 * k + 3 + y, 1, 1); }
    return c; });
}
// ---------- the pads, drawn as road signs ----------
function signPad(kind, w, h, on) {
  return pxCanvas('pad|' + kind + w + 'x' + h + on, () => {
    const c = canvas(w, h), g = c.getContext('2d'), r = Math.min(w, h) / 2, cx = w / 2, cy = h / 2, al = on ? 0.95 : 0.60; g.globalAlpha = al; const poly = (n, R, a0, col) => { g.fillStyle = col; g.beginPath(); for (let i = 0; i < n; i++) { const a = a0 + i * TAU / n; g.lineTo(cx + Math.cos(a) * R, cy + Math.sin(a) * R); } g.fill(); };
    if (kind === 'brake') { poly(8, r * 1.05, Math.PI / 8, '#f6f3ea'); poly(8, r * 0.95, Math.PI / 8, on ? '#ff4a3a' : '#d2242a'); g.globalAlpha = 1; const T = pxText('停', Math.max(2, Math.floor(r / 13)), '#ffffff', null); g.drawImage(T, Math.round(cx - T.width / 2), Math.round(cy - T.height / 2)); }
    else if (kind === 'gas') { poly(36, r, 0, '#f6f3ea'); poly(36, r * 0.90, 0, on ? '#2ed060' : '#128a48'); g.globalAlpha = 1; g.fillStyle = '#fff'; g.beginPath(); g.moveTo(cx, cy - r * 0.62); g.lineTo(cx + r * 0.42, cy - r * 0.08); g.lineTo(cx + r * 0.17, cy - r * 0.08); g.lineTo(cx + r * 0.17, cy + r * 0.12); g.lineTo(cx - r * 0.17, cy + r * 0.12); g.lineTo(cx - r * 0.17, cy - r * 0.08); g.lineTo(cx - r * 0.42, cy - r * 0.08); g.fill(); const T = pxText('油門', 1, '#ffffff', null); g.drawImage(T, Math.round(cx - T.width / 2), Math.round(cy + r * 0.24)); }
    else if (kind === 'left' || kind === 'right') { const s = kind === 'left' ? -1 : 1; poly(36, r, 0, '#f6f3ea'); poly(36, r * 0.92, 0, on ? '#3a8cff' : '#1a50b4'); g.globalAlpha = 1; g.fillStyle = '#fff'; g.beginPath(); g.moveTo(cx + s * r * 0.62, cy); g.lineTo(cx + s * r * 0.02, cy - r * 0.46); g.lineTo(cx + s * r * 0.02, cy - r * 0.18); g.lineTo(cx - s * r * 0.55, cy - r * 0.18); g.lineTo(cx - s * r * 0.55, cy + r * 0.18); g.lineTo(cx + s * r * 0.02, cy + r * 0.18); g.lineTo(cx + s * r * 0.02, cy + r * 0.46); g.fill(); }
    else if (kind === 'pause') { cutBox(g, 0, 0, w, h, '#f6f3ea', 3); cutBox(g, 2, 2, w - 4, h - 4, on ? '#3a8cff' : '#1a50b4', 2); g.globalAlpha = 1; g.fillStyle = '#fff'; g.fillRect(cx - 6, cy - 7, 4, 14); g.fillRect(cx + 2, cy - 7, 4, 14); }
    else if (kind === 'up' || kind === 'dn') { cutBox(g, 0, 0, w, h, '#17171b', 4); cutBox(g, 2, 2, w - 4, h - 4, on ? '#ffe060' : '#f4b81a', 3); g.globalAlpha = 1; g.fillStyle = '#17171b'; const s = kind === 'up' ? -1 : 1; g.beginPath(); g.moveTo(cx, cy + s * h * 0.26); g.lineTo(cx + h * 0.26, cy - s * h * 0.06); g.lineTo(cx - h * 0.26, cy - s * h * 0.06); g.fill(); const T = pxText(kind === 'up' ? '升檔' : '降檔', 1, '#17171b', null); g.drawImage(T, Math.round(cx - T.width / 2), Math.round(kind === 'up' ? cy + h * 0.10 : cy - h * 0.38)); }
    else if (kind === 'item') { cutBox(g, 0, 0, w, h, '#fff1c8', 4); cutBox(g, 2, 2, w - 4, h - 4, on ? '#ff6a3a' : '#c8301e', 3); }
    return c; });
}
const PK = () => RH / Math.max(1, innerHeight);
function drawPads(dt) {
  const P = CTL.pads, k = PK(), at = (kind, r, on) => { const w = Math.round(r.w * k), h = Math.round(r.h * k), s = kind === 'gas' || kind === 'brake' || kind === 'left' || kind === 'right' ? Math.min(w, h) : 0; blit(signPad(kind, s || w, s || h, !!on), Math.round((r.x + r.w / 2) * k), Math.round(r.y * k + (h - (s || h)) / 2), 'c'); };
  if (P.pause) at('pause', P.pause, false); if (!IS_TOUCH || BOT.on) { if (!PC.auto && !BOT.on) drawGate(dt); return; }
  let gas = CTL.gas > 0, brk = CTL.brake > 0; if (P.gas && !CTL.autoGas) at('gas', P.gas, gas); if (P.brake) at('brake', P.brake, brk);
  if (P.left) { at('left', P.left, CTL.steer < -0.15); at('right', P.right, CTL.steer > 0.15); }
  if (P.steer) drawSlider(P.steer, k);
  if (!PC.auto && PC.seq) { for (const q of ['up', 'dn']) CTL.seqFlash[q] = Math.max(0, CTL.seqFlash[q] - dt); if (P.up) { at('up', P.up, CTL.seqFlash.up > 0); at('dn', P.dn, CTL.seqFlash.dn > 0); } } else if (!PC.auto) drawGate(dt);
  if (ROGUE.item && P.item) { const b = P.item, it = ROGUE.item, on = it.n > 0 && !(ROGUE.itemCD > 0); at('item', b, on); blit(pxText({ nitro: 'NOS', cracker: '鞭炮', rewind: '倒帶', horn: '喇叭' }[it.id] + (it.n < 90 ? ' ×' + it.n : ''), 1, on ? '#ffffff' : '#e8b0a0', '#4a0c08'), (b.x + b.w / 2) * k, (b.y + b.h / 2) * k - 9, 'c'); }
}
// the slider: a strip of road marking with a knob that follows the thumb
function drawSlider(r, k) {
  const g = vctx, w = r.w * k * 0.78, x = (r.x + r.w * 0.5) * k, y = (r.y + r.h * 0.62) * k, h = 34; let ox = x; for (const [, t] of CTL.touches) if (t.kind === 'steer') ox = clamp(t.ox * k, w * 0.5 + 6, r.w * k); g.globalAlpha = 0.5; cutBox(g, Math.round(ox - w / 2), Math.round(y - h / 2), Math.round(w), h, '#f6f3ea', 6); cutBox(g, Math.round(ox - w / 2) + 2, Math.round(y - h / 2) + 2, Math.round(w) - 4, h - 4, '#1a50b4', 5); g.globalAlpha = 0.9; g.fillStyle = '#f6f3ea'; for (const s of [-1, 1]) for (let q = 1; q < 4; q++) { const a = ox + s * q * w * 0.125; for (let i = 0; i < 7; i++) g.fillRect(Math.round(a + s * (3 - Math.abs(i - 3))), Math.round(y - 7 + i * 2), 3, 2); }
  g.globalAlpha = 1; const kx = Math.round(ox + CTL.steer * w * 0.42); cutBox(g, kx - 15, Math.round(y) - 22, 30, 44, '#17171b', 5); cutBox(g, kx - 13, Math.round(y) - 20, 26, 40, '#f6f3ea', 4); cutBox(g, kx - 11, Math.round(y) - 18, 22, 36, CTL.steer ? '#3a8cff' : '#2a68c8', 3); g.fillStyle = '#f6f3ea'; for (const q of [-5, 0, 5]) g.fillRect(kx + q - 1, Math.round(y) - 8, 2, 16);
  if (RACE.elapsed < 9 && RACE.state !== 'goal') blit(pxText('按住左右拖', 1, '#ffffff', '#0a0c1c'), ox, y - 44, 'c');
}
// the H-gate: the plate, the numbers, the lever where it is
function drawGate(dt) {
  const P = CTL.pads, g = vctx, k = PK(), b = P.gate || P.box; if (!b) return; const cx = Math.round((b.x + b.w * 0.5) * k), cy = Math.round((b.y + b.h * 0.5) * k), u = Math.round(SHIFT_UNIT * k * (P.gate ? 1 : 0.62)), v = u;
  g.globalAlpha = CTL.knob.active ? 0.92 : 0.55; cutBox(g, cx - u - 22, cy - v - 22, u * 2 + 44, v * 2 + 44, '#8a929c', 7); cutBox(g, cx - u - 20, cy - v - 20, u * 2 + 40, v * 2 + 40, '#d6dbe0', 6); cutBox(g, cx - u - 17, cy - v - 17, u * 2 + 34, v * 2 + 34, '#b4bac2', 5);
  g.fillStyle = '#1c1e24'; g.fillRect(cx - u - 4, cy - 4, u * 2 + 8, 8); for (let c = -1; c <= 1; c++) { const dn = slotGear(c, 1, PC.gears); g.fillRect(cx + c * u - 4, cy - v - 4, 8, v + 8 + (dn ? v : 0)); }
  g.globalAlpha = 1; for (let q = 1; q <= PC.gears; q++) { const s = gateSlot(q), cur = !PC.neutral && PC.gear === q; blit(figs(q, 2, cur ? '#e8301e' : '#1c1e24', null, 0), cx + s.x * u + 12, cy + s.y * (v - 4) - 7, 'c'); }
  const K = CTL.knob, kx = cx + Math.round(clamp(K.x, -1, 1) * u), ky = cy + Math.round(K.y * v); g.fillStyle = '#4a4e56'; g.fillRect(kx - 3, ky, 6, 12); g.beginPath(); g.arc(kx, ky, 12, 0, TAU); g.fillStyle = '#0c0d10'; g.fill(); g.beginPath(); g.arc(kx, ky, 10, 0, TAU); g.fillStyle = '#2c2f36'; g.fill(); g.fillStyle = '#8a92a0'; g.fillRect(kx - 5, ky - 7, 4, 3);
}
// ---------- the whole of it, every frame ----------
function drawPixHud() {
  const g = vctx, R = RACE; if (!HUD.show) return; const L = Math.round(HUD.sl * PK()), Q = Math.round(RW - HUD.sr * PK());
  if (R.state !== 'countdown') drawRivalTags();
  // the words floating up from the car
  for (const p of HUD.pops) { const u = p.t / 1.1; blit(pxText(p.text, p.k || 1, p.col, '#14101c'), clamp(p.x, 60, RW - 60), p.y - 26 * sstep(Math.min(1, u * 1.4)), 'c', u > 0.7 ? Math.max(0, (1 - u) / 0.3) : 1); }
  // ---- top left: revs round the gear, the speed beside it ----
  { const cx = L + 38, cy = 42, r = clamp(PC.rpm / PC.redline, 0, 1.03), n = 26; cutBox(g, L, 4, 206, 72, 'rgba(10,12,28,.62)', 8); for (let i = 0; i < n; i++) { const f = i / (n - 1), a = (0.75 + f * 1.5) * Math.PI, on = f <= r, hot = f > 0.84, c = Math.cos(a), s = Math.sin(a), ln = hot ? 9 : 7; g.fillStyle = on ? (hot ? '#ff4030' : f > 0.62 ? '#ffd23a' : '#58e08a') : hot ? '#5a2024' : '#2c3350'; for (let j = 0; j < ln; j += 2) g.fillRect(Math.round(cx + c * (31 - j)) - 1, Math.round(cy + s * (31 - j)) - 1, 2, 2); }
    blit(figs(PC.neutral ? 'N' : PC.gear, 4, PC.neutral ? '#ff5a4a' : '#fff6dc', null, 0), cx, cy - 15, 'c'); blit(pxText(PC.auto ? 'AT' : PC.seq ? 'MT±' : 'MT', 1, PC.auto ? '#8ab8ff' : '#ffd23a', null), cx, cy + 15, 'c');
    if (r > 0.94 && !PC.auto && (Math.floor(G.t * 12) & 1)) { g.fillStyle = '#ff3020'; g.fillRect(cx - 14, cy - 24, 28, 4); }
    const sp = speedFigs(Math.round(kmh(PC.v)), 5, '#ffffff', PC.nitroT > 0 ? '#7af0ff' : '#ffd88a'); blit(sp, L + 202, 13, 'r'); blit(pxText('km/h', 1, '#c8d0e4', null), L + 196, 54, 'r');
    if (PC.limitK > 0.86 && PC.v > 20 && !PC.crash) blit(pxText(PC.limitK > 1 ? '打滑！' : '抓地極限', 1, PC.limitK > 1 ? '#ff6a4a' : '#ffd23a', null), L + 78, 54); }
  // ---- top middle: the signal with the seconds and the little man ----
  { const tl = R.state === 'ignition' || R.time > 900 ? null : Math.max(0, R.time), low = tl != null && tl < 10 && R.state === 'run', n = tl == null ? '--' : String(Math.ceil(tl)), w = Math.max(2, n.length) * 24 + 50, x = Math.round(X0 - w / 2), blink = low && (Math.floor(G.t * 5) & 1); g.fillStyle = '#15171c'; g.fillRect(X0 - 3, 0, 6, 6); cutBox(g, x - 2, 3, w + 4, 46, '#0b0c10', 5); cutBox(g, x, 5, w, 42, '#262a31', 4); cutBox(g, x + 3, 8, w - 6, 36, '#08090b', 2);
    blit(figs(n, 4, low ? (blink ? '#ffffff' : '#ff3424') : '#ffb52a', 'rgba(255,255,255,.045)', 4, true), x + 8 + (n.length < 2 ? 24 : 0), 12); const run = R.state === 'timeup' || tl === 0; blit(run ? standMan('#ff3424') : greenMan(G.t * (low ? 17 : tl != null && tl < 25 ? 12 : 7.5), !!(tl != null && tl < 25), '#3cf08a'), x + w - 34, 9); }
  // ---- top right: the road so far, the purse, the running order ----
  { const p = PC.piece, C = courseLayout(), nr = C.rows.length, row = C.nodes[p.id] ? C.nodes[p.id].row : 0, f = clamp(PC.s / p.L, 0, 1), x1 = Q - 44, x0 = x1 - 150, y = 15; cutBox(g, x0 - 10, 4, 164, 40, 'rgba(10,12,28,.62)', 6); g.fillStyle = '#5a6078'; g.fillRect(x0, y, x1 - x0, 4); g.fillStyle = '#ffd23a'; const px = x0 + (x1 - x0) * clamp((row + f) / nr, 0, 1); g.fillRect(x0, y, px - x0, 4); for (let i = 0; i <= nr; i++) { const X = Math.round(x0 + (x1 - x0) * i / nr), d = i <= row; cutBox(g, X - 4, y - 2, 8, 8, '#0a0c1c', 2); cutBox(g, X - 3, y - 1, 6, 6, i === nr ? '#ff5a3a' : d ? '#ffd23a' : '#a8b0c4', 1); } const cX = Math.round(px); cutBox(g, cX - 6, y - 5, 12, 8, '#0a0c1c', 2); cutBox(g, cX - 5, y - 4, 10, 6, '#ff4a4a', 1); g.fillStyle = '#dff4ff'; g.fillRect(cX - 2, y - 4, 4, 2);
    blit(pxText(p.def.name, 1, '#ffffff', null), x0 - 4, 26); blit(pxText(fmtTime(R.elapsed), 1, '#c8d0e4', null), x1 + 2, 26, 'r');
    HUD.moneyShown = lerp(HUD.moneyShown, HUD.money, 0.18); if (Math.abs(HUD.money - HUD.moneyShown) < 1) HUD.moneyShown = HUD.money; if (G.mode === 'play') blit(pxText('NT$ ' + Math.round(HUD.moneyShown).toLocaleString('en-US'), 1, '#ffe48a', '#14101c'), x1 + 2, 47, 'r');
    const rk = (NET.on && netRank()) || (RIVALS.on && RIVALS.rank()); if (rk) { cutBox(g, x0 - 10, 47, 66, 28, 'rgba(10,12,28,.62)', 5); blit(figs(rk[0], 3, rk[0] === 1 ? '#ffd23a' : '#ffffff', null, 0), x0 + 4, 51); blit(pxText('／' + rk[1] + ' 名', 1, '#c8d0e4', null), x0 + 18, 56); } }
  // the cards of a run, small, under the speed
  if (ROGUE.on && ROGUE.picks.length) blit(pxText(ROGUE.picks.slice(-4).map((q) => q.name).join('・') + (PC.shield > 0 ? '　盾×' + PC.shield : ''), 1, '#8affb0', '#14101c'), L + 2, 78);
  // ---- the way ahead: the two roads on their signs, the way to go lit ----
  if (HUD.fork && R.state === 'run') { const f = HUD.fork, a = clamp(f.k, 0, 1), y = 58 - (1 - a) * 30, S = (t, sub, want, side) => pxCanvas('fk|' + t + sub + want + side, () => { const T = pxText(t, 1, '#ffffff', null), U = sub ? pxText(sub, 1, '#ffe89a', null) : null, w = Math.max(104, T.width + 38, U ? U.width + 38 : 0), h = U ? 38 : 26, c = canvas(w, h), q = c.getContext('2d'); cutBox(q, 0, 0, w, h, '#0a2a1c', 4); cutBox(q, 1, 1, w - 2, h - 2, want ? '#ffe060' : '#f4f3ea', 3); cutBox(q, 3, 3, w - 6, h - 6, '#0c7446', 2); const ax = side < 0 ? 15 : w - 15, cy = h / 2; q.fillStyle = want ? '#ffe060' : '#ffffff'; for (let i = 0; i < 8; i++) q.fillRect(ax + side * (6 - i) - 1, cy - i - 1, 2, i * 2 + 2); q.fillRect(side < 0 ? ax + 2 : ax - 8, cy - 2, 7, 4); const tx = side < 0 ? 27 : 8; q.drawImage(T, tx, U ? 3 : 6); if (U) q.drawImage(U, tx, 18); return c; });
    const nv = f.nav; blit(S(f.L, f.Ls, nv === 'L', -1), X0 - 5, y, 'r', a); blit(S(f.R, f.Rs, nv === 'R', 1), X0 + 5, y, 'l', a); }
  // ---- the board of lamps ----
  { let y = HUD.fork ? 100 : 54; for (const m of HUD.msgs.slice(0, 1)) {   // one board at a time, clear of the road ahead
 const c = ledBoard(m.text, m.sub, m.col), u = m.t < 0.18 ? m.t / 0.18 : m.t > m.dur - 0.22 ? Math.max(0, (m.dur - m.t) / 0.22) : 1, h = Math.max(1, Math.round(c.height * sstep(u))); g.drawImage(c, 0, (c.height - h) >> 1, c.width, h, Math.round(X0 - c.width / 2), Math.round(y + (c.height - h) / 2), c.width, h); y += c.height + 4; } }
  if (R.state === 'countdown') drawStartLight();
  if (HUD.stamp) drawStampPop();
  drawPads(1 / 60);
}
// the start: a signal hung over the road, red, amber, green
function drawStartLight() {
  const n = Math.ceil(RACE.countdown), g = vctx, w = 132, h = 50, x = X0 - w / 2, y = 62, lit = n >= 3 ? 0 : n === 2 ? 0 : n === 1 ? 1 : 2; cutBox(g, x, y, w, h, '#0c0d10', 8); cutBox(g, x + 2, y + 2, w - 4, h - 4, '#2a2e35', 7); const col = ['#ff3626', '#ffb52a', '#3cf08a'], dim = ['#3a1614', '#3a2c12', '#123a24'];
  for (let i = 0; i < 3; i++) { const cx = x + 26 + i * 40, on = i === lit && RACE.countdown < 3.2; for (const [r, c] of [[17, '#101216'], [15, on ? col[i] : dim[i]]]) { g.fillStyle = c; g.beginPath(); g.arc(cx, y + 25, r, 0, TAU); g.fill(); } if (on) { g.globalAlpha = 0.25; g.fillStyle = col[i]; g.beginPath(); g.arc(cx, y + 25, 22, 0, TAU); g.fill(); g.globalAlpha = 1; } g.fillStyle = 'rgba(255,255,255,.18)'; for (let a = -10; a < 12; a += 4) for (let b = -10; b < 12; b += 4) if (a * a + b * b < 150) g.fillRect(cx + a, y + 25 + b, 1, 1); g.fillStyle = '#17191e'; g.fillRect(cx - 17, y + 6, 34, 3); }
  if (n > 0 && n <= 3) blit(pxText(String(n), 4, '#fff6dc', '#14101c'), X0, y + h - 2, 'c');
}
// a stamp just collected: the inked mark lands on a slip of paper at the side
function drawStampPop() {
  const q = HUD.stamp, u = q.t, inn = sstep(clamp(u / 0.25, 0, 1)), out = sstep(clamp((u - 2.5) / 0.3, 0, 1)), rt = !!CTL.pads.gate, x = Math.round(rt ? RW - HUD.sr * PK() - 176 + 190 * (1 - inn + out) : HUD.sl * PK() - 190 * (1 - inn + out)), y = rt ? 114 : 100, g = vctx; cutBox(g, x + 2, y + 2, 176, 60, 'rgba(0,0,0,.35)', 3); cutBox(g, x, y, 176, 60, '#f3e6c4', 3); g.strokeStyle = '#c8b48a'; g.setLineDash([3, 3]); g.strokeRect(x + 58.5, y + 4.5, 0, 51); g.setLineDash([]);
  const land = clamp((u - 0.25) / 0.12, 0, 1); if (land > 0 && q.img) { const s = 1 + (1 - land) * 0.9; g.save(); g.globalAlpha = land; g.translate(x + 30, y + 30); g.rotate(-0.10); g.scale(s, s); g.drawImage(q.img, -26, -26, 52, 52); g.restore(); }
  blit(pxText('集到紀念章', 1, '#a8402a', null), x + 64, y + 5); const nm = pxText(q.name, 1, '#2a1c14', null); g.drawImage(nm, 0, 0, Math.min(nm.width, 108), nm.height, x + 64, y + 21, Math.min(nm.width, 108), nm.height); blit(pxText(q.n + '／' + q.of + '　+' + q.pay, 1, '#7a5a34', null), x + 64, y + 38);
}
// ---------- the sharp layer: the photos over the others' cars; the clocks of everything short-lived ----------
function drawHud(dt) {
  const W = innerWidth, H = innerHeight; if (HUD.dirty !== false) { hud.setTransform(HDPR, 0, 0, HDPR, 0, 0); hud.clearRect(0, 0, W, H); HUD.dirty = false; }
  if (typeof BADGE_Q !== 'undefined' && BADGE_Q.length) { hud.setTransform(HDPR, 0, 0, HDPR, 0, 0); drawBadgePhotos(); HUD.dirty = true; }
  if (HUD.msgs[0]) HUD.msgs[0].t += dt * (HUD.msgs.length > 1 ? 1.7 : 1); HUD.msgs = HUD.msgs.filter((m) => m.t < m.dur); for (const p of HUD.pops) p.t += dt; HUD.pops = HUD.pops.filter((p) => p.t < 1.1); if (HUD.stamp) { HUD.stamp.t += dt; if (HUD.stamp.t > 2.9) HUD.stamp = null; }
}
