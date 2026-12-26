// ===================== tyre effects: wheelspin smoke off the line, smoke in a slide, dust off the road, skid marks =====================
// Puffs are pixel sprites thrown out from the rear tyres on screen; skid marks are laid on the road itself,
// in road coordinates, and painted into the road raster so they stay put as the car drives away from them.
const FX = { puffs: [], marks: [], cur: null, img: {}, spawnAcc: 0, spin: 0, lastGear: 1, burst: 0, hx: 0, hy: 0, hvx: 0, hvy: 0, lastV: 0, driftK: 0, roll: 0, rollV: 0, pivot: 1, hopY: 0, hopV: 0, wasDrift: 0, swing: 0, swingV: 0, shimmyX: 0, cheer: null, cheerCD: 0, passN: 0 };
// ---- the crew celebrating a pass: a fist pumped, a wave, a thumbs-up from the driver, both arms up for a close one ----
// Only when it is sensible: on a straight, no slide, nobody about to be hit; the driver keeps one hand on the wheel.
function fxPassed(v, close) {
  purseMiss(close && PC.v - v.v > 4); PURSE.passed++;
  if (FX.cheerCD > 0 || FX.cheer || PC.crash || PC.drift || PC.offroad || Math.abs(PC.steerIn) > 0.35 || PC.v < 14) return;
  FX.passN++;
  const crew = (PC.spec && CREW[PC.spec.id]) || [], dog = crew[1] && crew[1].dog;
  let kind, who = 1;
  if (close || (v.type === 'bus' && Math.random() < 0.6)) kind = dog ? 'bark' : 'vee';
  else if (Math.random() < 0.28 && PC.v > 20) { kind = 'thumb'; who = 0; }
  else kind = dog ? 'bark' : Math.random() < 0.6 ? 'fist' : 'wave';
  FX.cheer = { kind, who, t: 0, dur: kind === 'vee' ? 1.2 : kind === 'thumb' ? 0.7 : 0.95 };
  FX.cheerCD = 2.2 + Math.random() * 1.5;
}
function fxCheerUpdate(dt) {
  if (FX.cheerCD > 0) FX.cheerCD -= dt;
  const c = FX.cheer;
  if (c) {
    c.t += dt;
    // cut short the moment it stops being sensible
    if (c.t > c.dur || PC.crash || (PC.drift && c.kind !== 'goal') || (c.who === 0 && Math.abs(PC.steerIn) > 0.5)) FX.cheer = null;
  } else if (RACE.state === 'goal' && RACE.goalT > 0.3 && !PC.crash) FX.cheer = { kind: 'goal', who: 2, t: 0, dur: 9 };
}
function fxInit() {}
// a hit on another car: sparks and bits of glass and plastic burst from where they met, and the car jolts
// side: -1/1 for the side it happened on, 0 for the nose; k: how hard
function fxHit(side, k) {
  if (PC.scrX == null) return;
  const bw = PC.scrBW || 120, bx = PC.scrX + side * bw * 0.45, by = PC.scrY - (side ? 10 : bw * 0.48);   // a nose hit bursts over the roof, where the nose is
  const n = Math.round(10 + 18 * k);
  for (let i = 0; i < n; i++) puff(bx + (Math.random() - 0.5) * (side ? 6 : bw * 0.5), by - Math.random() * 12, (side || (Math.random() - 0.5) * 2) * (60 + Math.random() * 160), -20 - Math.random() * 160, 2, 3, 0.2 + Math.random() * 0.3, 'sparks', 1);
  for (let i = 0; i < Math.round(4 + 8 * k); i++) puff(bx + (Math.random() - 0.5) * 20, by - Math.random() * 10, (Math.random() - 0.5) * 140, -40 - Math.random() * 120, 2, 2, 0.4 + Math.random() * 0.3, 'glass', 1);
  for (let i = 0; i < 3; i++) puff(bx + (Math.random() - 0.5) * 16, by, (Math.random() - 0.5) * 30, -10 - Math.random() * 20, 6, 16, 0.5 + Math.random() * 0.3, 'smoke', 0.5);
  FX.hopV = Math.min(FX.hopV, -40 - 60 * k); FX.jolt = Math.max(FX.jolt || 0, 0.25 + 0.35 * k); FX.joltDir = side || (Math.random() < 0.5 ? -1 : 1);
}
// sparks thrown from the side of the car in a scrape, on the side it touched
function fxScrape(side) {
  if (PC.scrX == null) return;
  const bx = PC.scrX + side * (PC.scrBW || 120) * 0.5, by = PC.scrY - 10;
  for (let k = 0; k < 10; k++) puff(bx + Math.random() * 4, by - Math.random() * 14, side * (40 + Math.random() * 120), 40 + Math.random() * 120, 2, 3, 0.15 + Math.random() * 0.2, 'sparks', 1);
}
function fxReset() { FX.puffs.length = 0; FX.marks.length = 0; FX.cur = null; FX.cheer = null; FX.cheerCD = 1; FX.passN = 0; }
// one puff: screen position, velocity (px/s), size (px), life (s), kind
function puff(x, y, vx, vy, s0, s1, life, kind, a) { FX.puffs.push({ x, y, vx, vy, s0, s1, t: 0, life, kind, a: a == null ? 0.85 : a, bk: FX.bk }); if (FX.puffs.length > 200) FX.puffs.shift(); }
function fxUpdate(dt) {
  if (G.state !== 'race' || !PC.piece || PC.scrX == null) { return; }
  fxCheerUpdate(dt);
  const v = PC.v, th = PC.throttle, pose = (PC.spec && PC.spec.pose) || POSE_DEFAULT;
  // ---- the passengers: thrown outward in a bend, back under power, forward under braking; a damped spring ----
  const dv = dt > 0 ? (v - FX.lastV) / dt : 0; FX.lastV = v;
  const tx = clamp(-(PC.steerIn * 3 + PC.vx * 0.35 + (PC.drift ? PC.driftDir * 4 : 0)) * clamp(v / 25, 0, 1) * pose.leanK, -10, 10);
  const ty = clamp(-dv * 0.22 + (PC.crash ? -3 : 0), -3, 2.5);
  FX.hvx += ((tx - FX.hx) * 90 - FX.hvx * 9) * dt; FX.hx += FX.hvx * dt;
  FX.hvy += ((ty - FX.hy) * 90 - FX.hvy * 9) * dt; FX.hy += FX.hvy * dt;
  // ---- what the tyres are doing ----
  const launch = PC.gear === 1 && !PC.neutral && v < 16 && th > 0.6 && RACE.state === 'run' && !PC.crash;
  // a power shift: the tyres chirp and throw a burst of smoke as the next gear bites
  if (PC.gear !== FX.lastGear) { if (PC.gear > FX.lastGear && !PC.neutral && th > 0.5 && v > 3 && !PC.crash) { FX.burst = 0.45; sfxChirp(); } FX.lastGear = PC.gear; }
  if (FX.burst > 0) FX.burst -= dt;
  const burst = FX.burst > 0;
  FX.spin = lerp(FX.spin, launch ? 1 : 0, clamp(dt * 8, 0, 1));
  const slide = Math.max(PC.slip, PC.drift ? 1 : 0), scrub = v > 28 && Math.abs(PC.steerIn) > 0.75 ? 0.35 : 0;
  // ---- the drift pose: the car rears up onto its outside wheels with a pop, bounces on them, settles back ----
  const dTarget = PC.crash ? 0 : PC.drift ? 1 : slide > 0.55 ? 0.6 : 0;
  FX.driftK = lerp(FX.driftK, dTarget, clamp(dt * (dTarget > FX.driftK ? 14 : 4), 0, 1));
  const dir = PC.drift ? PC.driftDir : (slide > 0.55 ? Math.sign(PC.steerIn || 1) : 0);
  if (dir) FX.pivot = -dir;                                                   // the outside wheels stay down
  // the lean is a lean, not a tumble: the body rolls outward onto the outside springs, a dozen degrees at the most,
  // and only once the tail has actually come round (it follows the swing, so it builds with it)
  const rollT = (-dir * (0.12 + 0.09 * clamp(v / 60, 0, 1)) * pose.rollK * clamp(Math.abs(FX.swing), 0, 1) + Math.sin(G.t * 75) * pose.wobble * 0.5) * FX.driftK;
  FX.rollV += ((rollT - FX.roll) * pose.springK - FX.rollV * pose.springC) * dt; FX.roll = clamp(FX.roll + FX.rollV * dt, -0.3, 0.3);   // underdamped: it pops past and swings back, never past the point of tipping
  // the nose swings out on its own spring; a pendulum car first hangs back the other way
  const swT = dir * FX.driftK;
  if (PC.drift && !FX.wasDrift) { FX.hopV = -95 * pose.hop; FX.swingV -= dir * pose.lag * 9; sfxChirp(); }   // the body lurches up as the tyres let go
  if (!PC.drift && FX.wasDrift) { FX.hopV = -60 * pose.hop; }                                                 // and again as they bite
  FX.swingV += ((swT - FX.swing) * pose.swingK - FX.swingV * pose.swingC) * dt; FX.swing += FX.swingV * dt;
  FX.wasDrift = PC.drift ? 1 : 0;
  FX.hopV += 520 * dt; FX.hopY += FX.hopV * dt;
  if (FX.hopY > 0) { FX.hopY = 0; FX.hopV = FX.driftK > 0.3 && v > 10 ? (-Math.abs(FX.hopV) * 0.35 - 6 * FX.driftK) * pose.chatter : 0; }
  FX.shimmyX = Math.sin(G.t * 80) * pose.shimmy * FX.driftK;
  if (FX.jolt > 0) FX.jolt = Math.max(0, FX.jolt - dt * 1.4);
  // weight transfer: squat under power, the tail lifts under braking
  FX.pitch = lerp(FX.pitch || 0, clamp(-dv * 0.004, -0.05, 0.04), clamp(dt * 8, 0, 1));
  const braking = PC.brake > 0.8 && v > 18 && !PC.offroad ? 1 : 0;
  const off = PC.offroad && v > 3;
  const kind = off ? (PC.surface === 'beach' || PC.surface === 'bay' || PC.surface === 'shore' ? 'sand' : PC.surface === 'riverbed' || PC.surface === 'cliff' ? 'gravel' : PC.surface === 'farm' || PC.surface === 'orchard' ? 'dirt' : 'grass') : pose.smokeKind;
  // ---- puffs ----
  const bx = PC.scrX, by = PC.scrY, hw = (PC.scrBW || 120) * 0.4;
  // the turbo's flames and the NOS's long tongues of fire, from the pipes
  if ((PC.flames && th > 0.85 && PC.rpm > PC.redline * 0.6 || PC.nitroT > 0) && !PC.crash) { const n = PC.nitroT > 0 ? 6 : 2; for (let k = 0; k < n; k++) { const side = Math.random() < 0.5 ? -1 : 1; const pp = PC.pipes && PC.pipes.length ? PC.pipes[Math.floor(Math.random() * PC.pipes.length)] : [bx + side * hw * 0.55, by - 10]; puff(pp[0] + (Math.random() - 0.5) * 4, pp[1] + Math.random() * 3, side * 10 * Math.random(), 120 + Math.random() * 200, 3, PC.nitroT > 0 ? 8 : 5, 0.12 + Math.random() * 0.1, 'fire', 1); } }
  let rate = 0;
  if (launch) rate = 90; else if (burst) rate = 110; else if (slide > 0.3) rate = 105 * slide; else if (braking) rate = 36; else if (scrub) rate = 16; else if (off) rate = 30 + Math.min(40, v * 0.6);
  if (!off) rate *= pose.smokeK * 0.6;
  FX.spawnAcc += rate * dt;
  const outer = PC.drift ? -PC.driftDir : -Math.sign(PC.steerIn || 1);   // the tyre on the outside of the bend works hardest
  while (FX.spawnAcc >= 1) {
    FX.spawnAcc -= 1;
    // both rear tyres smoke; in a slide the outer one more; each tyre throws smoke out to its side and some in under the car
    let tyre = Math.random() < 0.5 ? -1 : 1;
    if (slide > 0.3 && !launch && !burst && (pose.outerOnly || Math.random() < 0.3)) tyre = outer;
    FX.bk = Math.abs(PC.showYaw || 0) > 18 && Math.sign(PC.showYaw) !== tyre;   // the far tyre's smoke rises behind the car, never through it
    const inward = Math.random() < 0.3, dir = inward ? -tyre : tyre;
    const wh = PC.whl && PC.whl[tyre < 0 ? 0 : 1], tx = (wh ? wh[0] : bx + tyre * hw) + (Math.random() - 0.5) * 10, ty = (wh ? wh[1] : by) - 5 + Math.random() * 6, R = Math.random;
    if (kind === 'sparks' && !off) { for (let k = 0; k < 2; k++) puff(tx, ty + 2, dir * (40 + R() * 120), 60 + v * 1.2 + R() * 120, 2, 3, 0.18 + R() * 0.2, 'sparks', 1); continue; }
    if (launch) puff(tx, ty, dir * (26 + R() * 50) * (inward ? 0.4 : 1), 4 + R() * 22, 16, 40 + R() * 22, 0.9 + R() * 0.5, kind === 'dirt' ? 'dirt' : 'smoke', 1);
    else if (burst) puff(tx, ty, dir * (22 + R() * 44) * (inward ? 0.4 : 1), 16 + v * 0.4 + R() * 30, 14, 36 + R() * 18, 0.7 + R() * 0.4, 'smoke', 1);
    else if (off) puff(tx, ty + 1, dir * (12 + R() * 30), 40 + v * 1.1 + R() * 50, 12, 30 + R() * 20, 0.5 + R() * 0.4, kind, 1);
    else if (slide > 0.3) puff(tx, ty, dir * (18 + R() * 46) * (inward ? 0.4 : 1), 6 + v * 0.45 + R() * 34, 14, 42 + R() * 26, 0.7 + R() * 0.5, kind, 1);   // a slide stands in a wall of it
    else puff(tx, ty, dir * (14 + R() * 36) * (inward ? 0.4 : 1), 14 + v * 0.6 + R() * 36, 12, 32 + R() * 20, 0.6 + R() * 0.45, kind, 0.8);
  }
  FX.bk = false;
  for (let i = FX.puffs.length - 1; i >= 0; i--) {
    const q = FX.puffs[i]; q.t += dt;
    if (q.t >= q.life) { FX.puffs.splice(i, 1); continue; }
    q.x += q.vx * dt; q.y += q.vy * dt; q.vx *= 1 - dt * 1.6; q.vy = q.vy * (1 - dt * 0.8) - 10 * dt;
  }
  // ---- skid marks: laid on the road under the rear tyres while the tyres are spinning, sliding or locked ----
  const marking = (launch && v > 0.5) || burst || slide > 0.45 || braking;
  if (marking && !PC.crash) {
    const p = PC.piece, s = PC.s - CAR_REAR, x = PC.x, m = FX.cur;
    if (m && m.p === p && s - m.s1 < 3 && Math.abs(x - m.x1) < 0.6 && m.s1 - m.s0 < 14) { m.s1 = s; m.x1 = x; }
    else { FX.cur = { p, s0: s, s1: s + 0.2, x0: x, x1: x }; FX.marks.push(FX.cur); if (FX.marks.length > 90) FX.marks.shift(); }
  } else FX.cur = null;
  if (PC.drift || slide > 0.5 || launch || burst) { if (!FX._sk) { FX._sk = true; sfxSkid(true); } } else if (FX._sk) { FX._sk = false; if (!PC.drift) sfxSkid(false); }
}
