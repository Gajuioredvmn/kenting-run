// ===================== the ignition: from the driver's seat, the key goes in and turns, the dash lights, the starter =====================
// cranks and the engine catches — then the dash drops out of the picture onto the start line, and the lights count down.
// Drawn in the race view's own pixels over the rendered scene, so the windscreen shows the real start line.
const IGN = { on: false, t: 0, dur: 3.3, acc: false, crank: false, caught: false, hand: 0, keyA: 0, lamps: 0, drop: 0 };
const IGN_T = { reach: 0.55, slot: 0.8, acc: 1.0, crank: 1.3, catch: 2.2, release: 2.5, drop: 2.8, end: 3.3 };
function igniteStart() { Object.assign(IGN, { on: true, t: 0, wait: 0, acc: false, crank: false, caught: false, hand: 0, keyA: 0, lamps: 0, drop: 0 }); PC.rpm = 0; }
// a tap or a key: straight to the catch, or, once caught, straight to the drop
function igniteSkip() { if (!IGN.on) return; if (!IGN.caught) IGN.t = Math.max(IGN.t, IGN_T.catch - 0.001); else if (IGN.t < IGN_T.drop) IGN.t = IGN_T.drop; }
function igniteUpdate(dt) {
  if (!IGN.on) return;
  const T = IGN_T, t0 = IGN.t; IGN.t += dt;
  // the car's pictures may still be on their way: the engine idles behind the dash until there is a car to drop to (a room's race waits for no one)
  { const R = PC.spec && carArt(PC.spec.id); IGN.wait = (IGN.wait || 0) + dt; if (IGN.t > T.drop - 0.02 && R && !R.ready && !NET.on && IGN.wait < 40) IGN.t = T.drop - 0.02; }
  const t = IGN.t;
  // the hand's reach, the key's angle: 0 off, 1 accessory, 2 start, back to 1.6 (on) once it runs
  IGN.hand = t < T.reach ? ease(t / T.reach) : t < T.release ? 1 : Math.max(0, 1 - (t - T.release) / 0.3);
  const target = t < T.acc ? 0 : t < T.crank ? 1 : t < T.catch ? 2 : 1.6;
  IGN.keyA = lerp(IGN.keyA, target, 1 - Math.exp(-dt * 18));
  if (t0 < T.slot && t >= T.slot) sfxKey();
  if (t0 < T.acc && t >= T.acc) { IGN.acc = true; IGN.lamps = 1; sfxDing(); }
  if (t0 < T.crank && t >= T.crank) { IGN.crank = true; sfxStarter(T.catch - T.crank); }
  if (t0 < T.catch && t >= T.catch) { IGN.caught = true; IGN.crank = false; sfxCatch(); PC.rpm = 2600; }
  // the needle: dead, then flicking with the starter, then the blip down to idle
  if (IGN.crank) PC.rpm = 180 + Math.random() * 260;
  else if (IGN.caught) PC.rpm = lerp(PC.rpm, 900 + PC.throttle * PC.redline * 0.7, dt * 4);
  else PC.rpm = 0;
  if (IGN.acc) IGN.lamps = IGN.caught ? Math.max(0, IGN.lamps - dt * 3) : IGN.crank ? 0.55 : 1;
  IGN.drop = t < T.drop ? 0 : ease(clamp((t - T.drop) / (T.end - T.drop), 0, 1));
  if (t >= T.end) { IGN.on = false; RACE.state = 'countdown'; }
}
function ease(u) { return u < 0.5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2; }
// ---- the picture: the dash over the start line, its needles, lamps and the key drawn on ----
const DASH = { spd: [379.9, 299.3, 39.2], rpm: [480.1, 299.3, 39.2], key: [546.2, 325.5], lamps: [[419.5, 272.7], [430, 272.7], [440.5, 272.7]] };
function drawIgnition() {
  const im = GLX.img && GLX.img.dash; if (!im || !IGN.on) return; const g = vctx, d = sstep(clamp(IGN.drop, 0, 1)), sh = IGN.crank ? (Math.random() - 0.5) * 2.4 : IGN.caught ? Math.sin(G.t * 70) * 0.5 : 0, ox = Math.round(X0 - 430 + sh * 0.6), oy = Math.round(d * 210 + sh);
  // the windscreen frame lifts away as the dash drops
  g.save(); if (RW > 850) { g.fillStyle = '#141318'; g.fillRect(0, 204 + oy, RW, RH); } const q = im.width / 860; g.drawImage(im, 0, 0, 860 * q, 200 * q, ox, Math.round(-d * 230), 860, 200); g.drawImage(im, 0, 200 * q, 860 * q, 160 * q, ox, 200 + oy, 860, 160);
  const dial = (q, v, col) => { const a = (225 - 270 * clamp(v, 0, 1)) * D2R, c = Math.cos(a), s = -Math.sin(a), x = q[0] + ox, y = q[1] + oy; g.fillStyle = col; for (let r = -6; r < q[2] - 6; r++) g.fillRect(Math.round(x + c * r) - (r < 14 ? 1 : 0), Math.round(y + s * r) - (r < 14 ? 1 : 0), r < 14 ? 3 : 2, r < 14 ? 3 : 2); g.fillStyle = '#26262c'; g.fillRect(Math.round(x) - 4, Math.round(y) - 4, 8, 8); };
  // the station on the radio
  { const y = 240 + oy; g.fillStyle = IGN.acc ? '#ffc24a' : '#6a4a24'; wobPoly(g, [[621 + ox, y - 8], [690 + ox, y - 8.5], [690 + ox, y + 8], [621 + ox, y + 8]], 3, 1); g.fill(); const T = letter((SONGS[UI.song] || SONGS[0]).name, 11, IGN.acc ? '#4a2410' : '#2a1a10', null, { j: 0.4 }); g.drawImage(T, 655 + ox - Math.min(LW(T), 64) / 2, y - LH(T) / 2, Math.min(LW(T), 64), LH(T)); }
  // the light behind the dials comes up with the key
  if (IGN.acc) { g.globalAlpha = 0.16; g.fillStyle = '#ffb45a'; for (const q of [DASH.spd, DASH.rpm]) { g.beginPath(); g.arc(q[0] + ox, q[1] + oy, q[2] - 1, 0, TAU); g.fill(); } g.globalAlpha = 1; }
  const sweep = IGN.acc && !IGN.caught ? Math.max(0, Math.sin(clamp((IGN.t - IGN_T.acc) / 0.55, 0, 1) * Math.PI)) : 0; dial(DASH.spd, sweep, '#ff5a2a'); dial(DASH.rpm, IGN.caught ? clamp(PC.rpm / 9000, 0, 1) : IGN.crank ? 0.05 + Math.random() * 0.05 : sweep, '#ff5a2a');
  if (IGN.acc) DASH.lamps.forEach((q, i) => { if (IGN.caught && IGN.t > IGN_T.catch + 0.15 + i * 0.12) return; g.fillStyle = ['#ff3a24', '#ffb82a', '#3af080'][i]; g.fillRect(Math.round(q[0] + ox) - 3, Math.round(q[1] + oy) - 3, 6, 6); g.globalAlpha = 0.3; g.fillRect(Math.round(q[0] + ox) - 5, Math.round(q[1] + oy) - 5, 10, 10); g.globalAlpha = 1; });
  // the key: slides in, turns to the first stop, to the starter, springs back
  { const u = clamp((IGN.t - IGN_T.reach) / Math.max(0.01, IGN_T.slot - IGN_T.reach), 0, 1), x = DASH.key[0] + ox, y = DASH.key[1] + oy, a = IGN.crank ? 1.5 : IGN.acc ? 0.85 : 0, out = (1 - sstep(u)) * 26; if (IGN.t > IGN_T.reach - 0.25) { g.save(); g.translate(Math.round(x + out * 0.7), Math.round(y + out)); g.rotate(a); g.fillStyle = '#d8dce2'; g.fillRect(-2, -4, 4, 8); g.fillStyle = '#17171b'; g.fillRect(-8, 3, 16, 15); g.fillStyle = '#d8242a'; g.fillRect(-6, 5, 12, 11); g.fillStyle = '#fff'; g.fillRect(-3, 9, 6, 3); g.restore(); const sw = Math.sin(G.t * 9) * (IGN.crank ? 4 : 1.5); g.fillStyle = '#c8ccd2'; g.fillRect(Math.round(x + out * 0.7 - 1), Math.round(y + out + 18), 2, 7); g.fillStyle = '#2a9a5a'; g.fillRect(Math.round(x + out * 0.7 - 5 + sw), Math.round(y + out + 25), 10, 12); g.fillStyle = '#ffe48a'; g.fillRect(Math.round(x + out * 0.7 - 3 + sw), Math.round(y + out + 28), 6, 2); } }
  if (IGN.t > 0.3 && IGN.t < 2.0 && !IGN.caught) blit(pxText('點一下跳過', 1, '#ffffff', '#14101c'), RW - 90, 176);
  g.restore();
}
