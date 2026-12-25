// ===================== controls: tilt steering, touch pedals, drawing the H-gate, keyboard =====================
// Landscape layout: right thumb on the pedals (brake, gas); left thumb draws gear changes on the H-gate.
// Steering is by tilting the phone like a wheel; where the sensor is blocked, a left-thumb slider steers.
const IS_TOUCH = ('ontouchstart' in window) || (navigator.maxTouchPoints || 0) > 0;
const CTL = {
  steer: 0, gas: 0, brake: 0, tilt: { ok: false, asked: false, theta: 0, zero: 0, last: 0, raw: 0 }, mode: 'touch', sens: 18,
  keys: {}, touches: new Map(), pads: {}, shift: null, knob: { x: -1, y: -1, active: false, t: 0 }, lastGestureT: -9, guide: true,
  steerTouch: null, autoGas: false, want: 'btn', seqFlash: { up: 0, dn: 0 },
};
const SHIFT_UNIT = 46;   // css px from neutral to the end of a slot
// gate slots: column -1, 0, 1 at the top (odd gears) and bottom (even gears)
function gateSlot(g) { if (g <= 0) return { x: 0, y: 0 }; const c = Math.min(2, Math.floor((g - 1) / 2)) - 1; return { x: c, y: g % 2 ? -1 : 1 }; }
function slotGear(cx, sy, gears) { const g = (cx + 1) * 2 + (sy < 0 ? 1 : 2); return g <= gears ? g : 0; }

// ---------- tilt: the phone held in landscape and turned like a steering wheel ----------
function tiltAngle(ax, ay) {
  const ang = (screen.orientation && typeof screen.orientation.angle === 'number') ? screen.orientation.angle : (window.orientation || 0);
  let r, u; // the "up" vector in screen coordinates
  if (ang === 90) { r = -ay; u = ax; } else if (ang === 270 || ang === -90) { r = ay; u = -ax; } else { r = ax; u = ay; }
  return Math.atan2(r, u) / D2R;
}
function onMotion(e) {
  const a = e.accelerationIncludingGravity; if (!a || a.x == null) return;
  const th = tiltAngle(a.x, a.y);
  CTL.tilt.raw = th; CTL.tilt.theta = lerp(CTL.tilt.theta, th, 0.35); CTL.tilt.last = performance.now();
  if (!CTL.tilt.ok) { CTL.tilt.ok = true; CTL.tilt.zero = th; if (CTL.want === 'tilt') { CTL.mode = 'tilt'; layoutPads(); } }
}
async function askTilt() {
  if (CTL.tilt.asked) return; CTL.tilt.asked = true;
  try { if (typeof DeviceMotionEvent !== 'undefined' && typeof DeviceMotionEvent.requestPermission === 'function') { const r = await DeviceMotionEvent.requestPermission(); if (r !== 'granted') return; } } catch (e) { return; }
  addEventListener('devicemotion', onMotion);
}
function tiltRecenter() { CTL.tilt.zero = CTL.tilt.raw; }

// ---------- touch layout (css px) ----------
// the car stands in the middle third of the screen and the numbers along the top: every pad keeps to the lower corners
function layoutPads() {
  const W = innerWidth, H = innerHeight, sl = HUD.sl, sr = HUD.sr, sb = 12, P = (CTL.pads = {}); const R = Math.min(H * 0.34, W * 0.15, 150);
  P.pause = { x: W - sr - 38 * H / RH, y: 5 * H / RH, w: 36 * H / RH, h: 34 * H / RH }; P.item = { x: W - sr - 104 * H / RH, y: 74 * H / RH, w: 102 * H / RH, h: 34 * H / RH };
  if (!IS_TOUCH) { P.box = { x: W - 230, y: H - 200, w: 210, h: 180 }; return; }
  // right thumb: gas under it, brake just inside; with the gas looked after, one big brake
  if (CTL.autoGas) P.brake = { x: W - R * 1.12 - sr, y: H - R * 1.12 - sb, w: R * 1.12, h: R * 1.12 };
  else { P.gas = { x: W - R - sr, y: H - R * 1.25 - sb, w: R, h: R }; P.brake = { x: W - R * 1.94 - sr - 8, y: H - R * 0.94 - sb, w: R * 0.94, h: R * 0.94 }; }
  const manual = !PC.auto, m = CTL.mode, sm = R * 0.98, y0 = H - sm - sb;
  if (m === 'btn') { P.left = { x: sl, y: y0, w: sm, h: sm }; P.right = { x: sl + sm + 10, y: y0, w: sm, h: sm }; }
  else if (m !== 'tilt') P.steer = { x: 0, y: H * 0.56, w: W * 0.36, h: H * 0.44 };
  // the gears: paddles or the gate, above the steering, or in its place when the phone is the wheel
  if (manual) { const top = 84 * H / RH, bot = m === 'tilt' ? H - sb : (m === 'btn' ? y0 : H * 0.58) - 8; if (PC.seq) { const w = Math.min(130, W * 0.13), h = Math.min(74, (bot - top - 8) / 2); P.up = { x: sl, y: bot - h * 2 - 8, w, h }; P.dn = { x: sl, y: bot - h, w, h }; if (m !== 'tilt') { P.dn.x = sl + w + 8; P.dn.y = P.up.y = bot - h; } } else P.gate = { x: 0, y: top, w: W * 0.34, h: Math.max(90, bot - top) }; }
}
function seqShift(dir) {
  if (PC.auto || !PC.seq || G.state !== 'race') return;
  const g = clamp((PC.neutral ? 0 : PC.gear) + dir, 1, PC.gears);
  if (g !== PC.gear || PC.neutral) { pcShift(g); PC.neutral = false; }
  const s = gateSlot(g); CTL.knob.x = s.x; CTL.knob.y = s.y; CTL.lastGestureT = G.t;
  CTL.seqFlash[dir > 0 ? 'up' : 'dn'] = 0.18;
}
const inR = (r, x, y) => r && x >= r.x && x <= r.x + r.w && y >= r.y && y <= r.y + r.h;
function touchDown(id, x, y) {
  if (G.mode !== 'play' || G.paused) return;
  const P = CTL.pads;
  if (inR(P.pause, x, y)) { CTL.touches.set(id, { kind: 'pause' }); onPausePressed(); return; }
  if (RACE.state === 'ignition') { igniteSkip(); if (!padAt(x, y)) return; }
  if (ROGUE.item && inR(P.item, x, y)) { CTL.touches.set(id, { kind: 'item' }); rogueUseItem(); return; }
  // the pads answer a little outside their edges, and a thumb may slide from one to the other
  const pd = padAt(x, y); if (pd) { CTL.touches.set(id, { kind: pd, pad: true }); return; }
  if (!PC.auto && PC.seq) {
    if (inR(P.up, x, y)) { CTL.touches.set(id, { kind: 'up' }); seqShift(1); return; }
    if (inR(P.dn, x, y)) { CTL.touches.set(id, { kind: 'dn' }); seqShift(-1); return; }
  } else if (!PC.auto && inR(P.gate, x, y)) {
    const s0 = gateSlot(PC.neutral ? 0 : PC.gear);
    CTL.touches.set(id, { kind: 'gate', ox: x, oy: y, kx: s0.x, ky: s0.y, path: [] });
    CTL.knob.active = true; CTL.knob.x = s0.x; CTL.knob.y = s0.y; CTL.lastGestureT = G.t; return;
  }
  if (P.steer && inR(P.steer, x, y)) { CTL.touches.set(id, { kind: 'steer', ox: x, oy: y, x }); CTL.steerTouch = id; return; }
  if (CTL.mode === 'tilt' && PC.auto) { CTL.touches.set(id, { kind: 'none' }); return; }
  CTL.touches.set(id, { kind: 'none' });
}
function padAt(x, y) { const P = CTL.pads; let best = null, bd = 1e9; for (const k of ['gas', 'brake', 'left', 'right']) { const r = P[k]; if (!r) continue; const dx = x - r.x - r.w / 2, dy = y - r.y - r.h / 2, d = Math.hypot(dx, dy) / (r.w / 2); if (d < 1.3 && d < bd) { bd = d; best = k; } } return best; }
function touchMove(id, x, y) {
  const t = CTL.touches.get(id); if (!t) return;
  if (t.pad) { const k = padAt(x, y), side = (q) => q === 'gas' || q === 'brake'; if (k && side(k) === side(t.kind)) t.kind = k; return; }
  if (t.kind === 'steer') t.x = x;
  else if (t.kind === 'gate') { gateFollow(t, (x - t.ox) / SHIFT_UNIT + t.kx, (y - t.oy) / SHIFT_UNIT + t.ky); t.path.push([x, y]); if (t.path.length > 40) t.path.shift(); }
}
function touchUp(id) {
  const t = CTL.touches.get(id); if (!t) return;
  if (t.kind === 'gate') gateRelease(t);
  if (t.kind === 'steer') CTL.steerTouch = null;
  CTL.touches.delete(id);
}
// the knob follows the finger but only along the gate: across the neutral row, up and down the three channels
function gateFollow(t, tx, ty) {
  const K = CTL.knob, gears = PC.gears;
  tx = clamp(tx, -1, 1); ty = clamp(ty, -1, 1);
  const want = Math.round(tx);
  if (Math.abs(K.y) > 0.12) {
    // in a channel the lever only moves up and down; to change column it must come back to neutral first
    const col = Math.round(K.x); K.x = col;
    if (want !== col) K.y = (Math.abs(ty) < 0.12 || Math.sign(ty) !== Math.sign(K.y)) ? 0 : (K.y > 0 ? Math.min(K.y, ty) : Math.max(K.y, ty));
    else { K.y = ty; if (Math.abs(K.y) > 0.12 && !slotGear(col, K.y, gears)) K.y = 0; }
  }
  if (Math.abs(K.y) <= 0.12) {
    // on the neutral row: slide across, drop into a channel once lined up with it
    K.y = 0; K.x = tx;
    const col = Math.round(tx);
    if (Math.abs(tx - col) < 0.25 && Math.abs(ty) > 0.15 && slotGear(col, ty, gears)) { K.x = col; K.y = ty; }
  }
  if (Math.abs(K.y) >= 0.82) {
    const col = Math.round(K.x), g = slotGear(col, K.y, gears);
    if (g && (g !== PC.gear || PC.neutral)) { pcShift(g); PC.neutral = false; CTL.lastGestureT = G.t; }
    K.y = Math.sign(K.y);
  } else if (Math.abs(K.y) < 0.12 && !PC.neutral && G.state === 'race') PC.neutral = true;
}
function gateRelease(t) {
  const K = CTL.knob;
  if (Math.abs(K.y) >= 0.45) { const col = Math.round(K.x), g = slotGear(col, K.y, PC.gears); if (g) { K.x = col; K.y = Math.sign(K.y); if (g !== PC.gear || PC.neutral) pcShift(g); PC.neutral = false; } }
  else { K.y = 0; }
  K.active = false; CTL.lastGestureT = G.t;
}
// keyboard: arrows / A D steer, Z or up = gas, X or down = brake, Q / E or 1-6 to shift, Space = drift tap
addEventListener('keydown', (e) => {
  CTL.keys[e.code] = true;
  if (G.state === 'race' && !PC.auto) {
    const m = /^Digit([1-6])$/.exec(e.code);
    if (m) { const g = +m[1]; if (g <= PC.gears) { const s = gateSlot(g); CTL.knob.x = s.x; CTL.knob.y = s.y; pcShift(g); PC.neutral = false; CTL.lastGestureT = G.t; } }
    if (e.code === 'KeyE' || e.code === 'ShiftLeft') { const g = Math.min(PC.gears, PC.gear + 1); const s = gateSlot(g); CTL.knob.x = s.x; CTL.knob.y = s.y; pcShift(g); PC.neutral = false; CTL.lastGestureT = G.t; }
    if (e.code === 'KeyQ' || e.code === 'ControlLeft') { const g = Math.max(1, PC.gear - 1); const s = gateSlot(g); CTL.knob.x = s.x; CTL.knob.y = s.y; pcShift(g); PC.neutral = false; CTL.lastGestureT = G.t; }
  }
  if (e.code === 'Escape' || e.code === 'KeyP') onPausePressed();
  if (e.code === 'KeyN' && ROGUE.item) rogueUseItem();
  if (RACE.state === 'ignition' && G.mode === 'play' && !G.paused && (e.code === 'Enter' || e.code === 'Space')) igniteSkip();
  if (['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'Space'].includes(e.code)) e.preventDefault();
});
addEventListener('keyup', (e) => { CTL.keys[e.code] = false; });
glCanvas.addEventListener('pointerdown', (e) => { if (e.pointerType === 'mouse' && e.button !== 0) return; glCanvas.setPointerCapture && glCanvas.setPointerCapture(e.pointerId); touchDown(e.pointerId, e.clientX, e.clientY); });
glCanvas.addEventListener('pointermove', (e) => touchMove(e.pointerId, e.clientX, e.clientY));
glCanvas.addEventListener('pointerup', (e) => touchUp(e.pointerId));
glCanvas.addEventListener('pointercancel', (e) => touchUp(e.pointerId));
addEventListener('resize', layoutPads);

// read everything into the car's inputs, once per frame
function readControls(dt) {
  const K = CTL.keys;
  let gas = K.ArrowUp || K.KeyZ || K.KeyW ? 1 : 0, brake = K.ArrowDown || K.KeyX || K.KeyS || K.Space ? 1 : 0;
  let steer = (K.ArrowRight || K.KeyD ? 1 : 0) - (K.ArrowLeft || K.KeyA ? 1 : 0);
  let touchSteer = null;
  for (const [, t] of CTL.touches) {
    if (t.kind === 'gas') gas = 1; if (t.kind === 'left') steer = -1; if (t.kind === 'right') steer = 1;
    if (t.kind === 'brake') brake = 1;
    if (t.kind === 'steer') touchSteer = clamp((t.x - t.ox) / Math.max(40, innerWidth * 0.062), -1, 1);
  }
  if (CTL.autoGas && !brake && IS_TOUCH) gas = 1;
  if (touchSteer != null) steer = Math.abs(touchSteer) < 0.06 ? 0 : touchSteer;
  else if (CTL.mode === 'tilt' && CTL.tilt.ok && performance.now() - CTL.tilt.last < 600) {
    const d = -(CTL.tilt.theta - CTL.tilt.zero);
    steer = Math.abs(d) < 1.2 ? 0 : clamp((d - Math.sign(d) * 1.2) / CTL.sens, -1, 1);
  }
  // keyboard steering eases in; analog sources apply directly
  if (touchSteer == null && !(CTL.mode === 'tilt' && CTL.tilt.ok)) { const k = steer === 0 ? 14 : Math.sign(steer) !== Math.sign(CTL.steer) && CTL.steer ? 18 : 7.5; CTL.steer += clamp(steer - CTL.steer, -k * dt, k * dt); } else CTL.steer = steer;
  CTL.gas = gas; CTL.brake = brake; CTL.digital = touchSteer == null && !(CTL.mode === 'tilt' && CTL.tilt.ok);   // a button is always at full lock: a slide then takes a longer hold, or a dab of the brake
  if (BOT.on) botDrive(dt);
  PC.throttle = CTL.gas; PC.brake = CTL.brake; PC.steerIn = CTL.steer;
}
