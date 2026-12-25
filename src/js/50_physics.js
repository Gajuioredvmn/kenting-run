// ===================== the player's car: engine, gearbox, grip, drifting, crashes =====================
const REDLINE = { v12: 8200, v8: 6600, i6: 7200, i4: 7600, flat6: 7800, turbo: 8600 };
const WORLD_K = 1.5;    // the world passes faster than the speedo says, the arcade way: the sense of speed is the game
const PC = {
  spec: null, car: null, piece: null, s: 0, x: 0, v: 0, vx: 0, rpm: 900, gear: 1, gears: 6, auto: true,
  throttle: 0, brake: 0, steer: 0, steerIn: 0, shiftT: 0, shiftTo: 0, neutral: false, seq: false,
  drift: 0, driftDir: 0, slip: 0, offroad: 0, surface: 'road', wall: 0, crash: null, yaw: 0, roll: 0, pitch: 0, bump: 0,
  vtop: 80, vmax: [], redline: 7600, dist: 0, wind: 0, windT: 0, lastHit: 0, scrape: 0, airY: 0,
};
function pcSetup(spec, auto, seq) {
  PC.spec = spec; PC.gears = spec.gears; PC.auto = auto !== false; PC.seq = !!seq; PC.redline = REDLINE[spec.engine] || 7500;
  PC.vtop = spec.top / 3.6;
  PC.vmax = [0]; for (let g = 1; g <= spec.gears; g++) PC.vmax.push(PC.vtop * Math.pow(g / spec.gears, 0.74));
  // engine pull, then aerodynamic drag chosen so the top gear tops out right at the redline
  PC.A0 = 8.6 + 6.6 * spec.acc;
  const fTop = torqueCurve(1.0) * gearPull(spec.gears);
  PC.kd = (PC.A0 * fTop - 0.35) / (PC.vtop * PC.vtop);
  PC.gear = 1; PC.rpm = 900; PC.v = 0; PC.vx = 0; PC.drift = 0; PC.crash = null; PC.shiftT = 0; PC.neutral = false;
}
function torqueCurve(r) { r = clamp(r, 0, 1.05); return clamp(0.5 + 1.25 * r - 0.95 * r * r, 0.35, 1.0); }
// lower gears pull harder: torque multiplied through the gear ratio
function gearPull(g) { return Math.pow(PC.vmax[1] / PC.vmax[g], 0.82); }
function rpmFor(v, g) { return g > 0 ? (v / PC.vmax[g]) * PC.redline : 0; }

function pcShift(to) {
  to = clamp(to | 0, 0, PC.gears);
  if (to === PC.gear && !PC.neutral) return false;
  PC.shiftTo = to; PC.shiftT = to === 0 ? 0 : 0.18; PC.neutral = to === 0;
  if (to !== 0) PC.gear = to;
  sfxShift(to);
  return true;
}
// one physics step; inputs already set on PC (throttle, brake, steerIn)
function pcStep(dt, track) {
  const p = PC.piece, sp = PC.spec;
  // ---- crash: the car tumbles, lands, and is set back on the road ----
  if (PC.crash) {
    const c = PC.crash; c.t += dt;
    PC.v = Math.max(0, PC.v - 22 * dt); PC.s += PC.v * dt * WORLD_K;
    PC.airY = Math.max(0, c.vy * c.t - 9 * c.t * c.t);
    PC.yaw += c.spin * dt; PC.roll = Math.sin(Math.min(1, c.t / 1.1) * Math.PI) * c.rollK;
    if (c.t > c.dur) {
      // back on the road, rolling slowly, in the gear you were in before it all went wrong
      PC.crash = null; PC.airY = 0; PC.yaw = 0; PC.roll = 0; PC.v = Math.min(c.v0 * 0.42, 24); PC.vx = 0; PC.drift = 0;
      PC.x = clamp(PC.x, -p.hw(PC.s) + 1.6, p.hw(PC.s) - 1.6);
      PC.gear = c.gear; PC.neutral = false; PC.rpm = 1200;
    }
    PC.rpm = lerp(PC.rpm, 1200, dt * 3);
    return;
  }
  // ---- gearbox ----
  if (PC.shiftT > 0) PC.shiftT -= dt;
  const r0 = rpmFor(PC.v, PC.gear) / PC.redline;
  if (PC.auto && PC.shiftT <= 0 && !PC.neutral) {
    if (r0 > 0.94 && PC.gear < PC.gears && PC.throttle > 0.2) pcShift(PC.gear + 1);
    else if (PC.gear > 1 && (r0 < 0.42 || (PC.brake > 0.3 && r0 < 0.62))) pcShift(PC.gear - 1);
  }
  // ---- engine and longitudinal forces ----
  const g = PC.gear, idle = 900;
  let rpm = rpmFor(PC.v, g);
  const launch = g === 1 && PC.v < PC.vmax[1] * 0.45;
  if (PC.neutral || PC.shiftT > 0) rpm = lerp(PC.rpm, idle + PC.throttle * PC.redline * 0.85, dt * 6);
  else if (launch) rpm = Math.max(rpm, idle + PC.throttle * (0.62 * PC.redline - idle) * (1 - PC.v / (PC.vmax[1] * 0.45)) + rpm * 0.4);
  rpm = Math.max(rpm, idle * (PC.neutral ? 1 : 0.6));
  const r = rpm / PC.redline;
  let a = 0;
  const driving = !PC.neutral && PC.shiftT <= 0;
  if (driving) {
    let pull = PC.A0 * torqueCurve(r) * gearPull(g) * PC.throttle;
    if (r >= 1) { pull = 0; rpm = PC.redline * (1 + Math.sin(performance.now() * 0.06) * 0.015); } // rev limiter
    if (!launch && rpmFor(PC.v, g) < idle * 0.9 && g > 1) pull *= 0.35;                        // lugging in too high a gear
    a += pull;
    // engine braking, harder at high revs and after a careless downshift
    if (PC.throttle < 0.1) a -= 0.9 + 1.6 * clamp(r, 0, 1.2);
    if (r > 1.04) a -= 5 * (r - 1);
  }
  a -= PC.kd * PC.v * PC.v * (PC.nitroT > 0 ? 0.6 : 1) + (PC.v > 0.5 ? 0.35 : 0);
  // the hill: gravity along the slope, so a climb bleeds speed and a descent gives it back; a sharp crest at speed lifts the car
  { const p = PC.piece, gr = (p.at(p.Y, Math.min(p.L, PC.s + 3)) - p.at(p.Y, Math.max(0, PC.s - 3))) / 6; a -= 9.8 * gr * 0.9;
    if (PC.lastGr > 0.035 && gr < 0.005 && PC.v > 38 && typeof FX !== 'undefined') { FX.hopV = Math.min(FX.hopV, -(30 + (PC.v - 38) * 1.4)); } PC.lastGr = gr; }
  if (PC.nitroT > 0 && !PC.crash) a += 16;   // NOS: a shove well past the engine's pull
  a -= PC.brake * 26 * (PC.brakeK || 1);
  // drifting costs a little speed every second, much less than braking would
  if (PC.drift > 0) a -= 2.2 * (PC.driftLossK == null ? 1 : PC.driftLossK);
  // the slipstream card: tucked in behind a car in this lane, the air pulls you along
  if (PC.slipK && PC.throttle > 0.5) for (const o of TRAFFIC.list) { const d = o.s - PC.s; if (o.p === PC.piece && !o.train && d > 4 && d < 25 && Math.abs(o.x - PC.x) < 1.8 && o.v > 5) { a += 9 * PC.slipK; PC.slipOn = 2; break; } }
  if (PC.slipOn) { if (PC.slipOn === 2 && !PC.slipWas) { hudMsg('吸尾流', null, '#7ec8ff', 0.8, false); } PC.slipWas = PC.slipOn === 2; PC.slipOn = 0; } else PC.slipWas = false;
  // off the asphalt: grass, sand and gravel drag you down to a crawl
  if (PC.offroad > 0) { const lim = 24; if (PC.v > lim) a -= 9 + (PC.v - lim) * 0.25; else a -= 1.5; }
  PC.v = Math.max(0, PC.v + a * dt);
  PC.rpm = lerp(PC.rpm, rpm, clamp(dt * 14, 0, 1));
  // ---- steering, the bend's push, the tyres' limit, drift ----
  // The road pushes the car outward by k·v² (scaled into lateral metres per second); the tyres can hold only so much
  // of it. Under the limit the car follows the bend and the wheel moves it across the lanes; over it the car is
  // carried wide no matter how the wheel is turned — only the brakes, or lifting off, bring the speed back under.
  const k = p.curv(PC.s), v = PC.v, c = 0.34 - 0.12 * sp.grip;
  const auth = (6.6 + 4.2 * sp.steer) * 1.05 * clamp(v / 20, 0, 1) * (PC.drift > 0 ? 1.1 : 1);   // quick: the whole road in about a second; a standing car does not move sideways
  const cent = k * v * v * c;
  const latMax = tyreLimit(sp, PC.drift > 0, PC.offroad > 0) * c;
  const overG = Math.max(0, Math.abs(cent) - latMax);
  PC.limitK = latMax > 0 ? clamp(Math.abs(cent) / latMax, 0, 2) : 0;    // 1 = right at the limit (the HUD and the tyres use it)
  // start a drift: a brake tap while steering hard at speed, or the wheel held hard over at speed — on a big bend
  // the tail steps out almost at once, on a straight only after the lock has been held a moment
  const dv0 = (sp.pose && sp.pose.driftV) || 26, lock = Math.abs(PC.steerIn) > 0.86, bend = Math.abs(cent) > 2.2 && Math.sign(PC.steerIn) === Math.sign(k);
  PC.lockT = lock ? (PC.lockT || 0) + dt : 0;
  if (!PC.drift && v > dv0 * 0.8 && !PC.offroad) {
    if (PC.brake > 0.25 && Math.abs(PC.steerIn) > 0.55 && v > dv0) { PC.drift = 1; PC.driftDir = Math.sign(PC.steerIn); sfxSkid(true); }
    else if (lock && PC.lockT > (CTL.digital ? (bend ? 0.42 : 1.4) : bend ? 0.1 : 0.45)) { PC.drift = 1; PC.driftDir = Math.sign(PC.steerIn); sfxSkid(true); }
  }
  if (PC.drift) { if (Math.abs(PC.steerIn) < 0.3 || v < 17 || Math.sign(PC.steerIn) !== PC.driftDir) { PC.drift = 0; sfxSkid(false); } }
  const st = PC.steerIn * auth, inSign = Math.sign(cent);
  let inPart = cent !== 0 && st * inSign > 0 ? st : 0, outPart = st - inPart;
  // turning in gets lazier as the tyres near their limit
  inPart *= 0.35 + 0.65 * Math.sqrt(clamp(1 - PC.limitK, 0, 1));
  let target;
  if (overG > 0) target = outPart - inSign * (1.2 + overG * 5) + PC.wind;                                   // thrown wide
  else target = inPart + outPart - cent + PC.wind - (PC.drift ? PC.driftDir * 0.9 : 0);
  // grip: past the limit the tyres squeal and the car slides
  PC.slip = lerp(PC.slip, overG > 0 || PC.drift ? 1 : PC.limitK > 0.85 ? 0.5 : 0, dt * 4);
  if (v < 0.4) target = 0;
  PC.vx = lerp(PC.vx, target, clamp(dt * (PC.drift ? 7 : 15), 0, 1));
  PC.x += PC.vx * dt;
  // ---- edges: off the paving on either side the ground slows you down; a long way out you are turned back ----
  const le = p.leftEdge(PC.s), re = p.rightEdge(PC.s);
  PC.offroad = PC.x > re + 0.4 || PC.x < le - 0.4 ? 1 : 0;
  PC.surface = PC.offroad ? ((PC.x < 0 ? p.sec(PC.s).L : p.sec(PC.s).R) || 'grass') : 'road';
  { const i = clamp(Math.round(PC.s / DS), 0, p.N - 1), vr = p.verge ? p.verge[1][i] : 32, vl = p.verge ? p.verge[0][i] : 32; if (PC.x > re + vr) { PC.x = Math.max(re + vr, PC.x - 14 * dt); PC.vx = Math.min(PC.vx, 0); } if (PC.x < le - vl) { PC.x = Math.min(le - vl, PC.x + 14 * dt); PC.vx = Math.max(PC.vx, 0); } }
  // a bridge, or the sea right up against the paving: there is no shoulder to run onto, the edge itself is a wall
  // (a car already on the shoulder when the bridge begins is set back inside the parapet, never out on the water)
  if (PC.offroad) {
    const sec = p.sec(PC.s), sideKind = PC.x < 0 ? sec.L : sec.R;
    if (sec.bridge || sideKind === 'water') {
      const inward = PC.x < 0 ? 1 : -1;
      PC.x = (PC.x < 0 ? le : re) + inward * 0.95; PC.offroad = 0; PC.surface = 'road';
      if (inward > 0) PC.vx = Math.max(PC.vx, 1.5); else PC.vx = Math.min(PC.vx, -1.5);
      if (performance.now() - PC.lastHit > 300 && v > 6) { PC.lastHit = performance.now(); PC.v *= 0.9; PC.scrape = 0.25; sfxScrape(); shake(0.12); if (typeof fxScrape === 'function') fxScrape(-inward); }
      else if (v > 6) PC.v *= 1 - 0.25 * dt;
    }
  }
  // ---- walls: rails, parapets, shop fronts — you grind along them, you never get through them ----
  const wall = findCollider(p, PC.s, PC.x, 2.1, 0.92, 'wall');
  if (wall) {
    const mid = (wall.x0 + wall.x1) / 2, inward = mid > 0 ? -1 : 1;
    PC.x = mid > 0 ? wall.x0 - 0.95 : wall.x1 + 0.95;
    if (inward > 0) PC.vx = Math.max(PC.vx, 1.5); else PC.vx = Math.min(PC.vx, -1.5);
    if (performance.now() - PC.lastHit > 300 && v > 6) { PC.lastHit = performance.now(); PC.v *= 0.9; PC.scrape = 0.25; sfxScrape(); shake(0.12); if (typeof fxScrape === 'function') fxScrape(-inward); }
    else if (v > 6) PC.v *= 1 - 0.25 * dt;     // and it keeps scrubbing speed while you lean on it
  }
  // ---- static obstacles: trees, poles, gates ----
  if (performance.now() - PC.lastHit > 400) {
    const hit = findCollider(p, PC.s, PC.x, 2.1, 0.92, 'solid');
    if (hit) {
      PC.lastHit = performance.now();
      const mid = (hit.x0 + hit.x1) / 2, side = PC.x > mid ? 1 : -1, glancing = PC.x < hit.x0 - 0.2 || PC.x > hit.x1 + 0.2;
      if (glancing || v < 12) {
        // clipped it with a corner: shoved aside, speed scrubbed, keep going
        PC.x += side * 0.6; PC.vx = side * 5; PC.v *= glancing ? 0.82 : 0.3; sfxThud(0.5); shake(0.25);
        if (typeof fxScrape === 'function') fxScrape(-side);
      } else if (v > 22) pcCrash(clamp((v - 22) / 35, 0.3, 1));
      else { PC.v = 0; PC.vx = 0; PC.x += side * 0.5; sfxThud(0.4); }
    }
  }
  PC.s += PC.v * dt * WORLD_K; PC.dist += PC.v * dt * WORLD_K;
  // ---- body language: yaw into the slide, roll, pitch under braking ----
  const yawT = Math.atan2(PC.vx, Math.max(6, v)) * 0.9 + PC.drift * PC.driftDir * 0.42;
  PC.yaw = lerp(PC.yaw, yawT, clamp(dt * 6, 0, 1));
  PC.roll = lerp(PC.roll, -clamp((PC.vx - PC.steerIn * 0) * 0.012 + cent * 0.006, -0.06, 0.06), dt * 5);
  PC.pitch = lerp(PC.pitch, clamp(-a * 0.004, -0.04, 0.04), dt * 5);
  PC.bump = PC.offroad && v > 4 ? Math.sin(performance.now() * 0.05) * 0.03 * clamp(v / 30, 0, 1) : 0;
}
// the most lateral push the tyres can hold, in m/s²: the arcade's generous grip, a touch more sideways, far less on dirt
function tyreLimit(sp, drift, offroad) { return (PC.wetK || 1) * (11 + 5 * sp.grip) * (drift ? 1.04 : 1) * (offroad ? 0.4 : 1); }
// the fastest a bend of curvature k can be taken without sliding wide
function holdSpeed(sp, k, drift) { return k > 1e-6 ? Math.sqrt(tyreLimit(sp, drift, false) / Math.abs(k)) : 999; }
function pcCrash(k) {
  if (PC.crash) return;
  if (typeof rogueOnCrash === 'function' && rogueOnCrash()) return;
  const v = PC.v;
  const hard = k > 0.75;
  PC.crash = { t: 0, dur: (hard ? 2.3 : 1.6) * (PC.crashK || 1), gear: PC.neutral ? 1 : PC.gear, v0: v, vy: hard ? 4 + v * 0.07 : 1.5, spin: (Math.random() < 0.5 ? -1 : 1) * (hard ? 6 + v * 0.06 : 4 + v * 0.03), rollK: (Math.random() < 0.5 ? -1 : 1) * (hard ? 1.2 + v * 0.02 : 0.25) };
  PC.drift = 0; sfxSkid(false); sfxCrash(clamp(v / 60, 0.3, 1));
  onCrash();
}
// colliders are sorted by s0; scan the few near s
function findCollider(p, s, x, hl, hw, kind) {
  const C = p.colliders;
  let lo = 0, hi = C.length;
  while (lo < hi) { const m = (lo + hi) >> 1; if (C[m].s0 < s - 40) lo = m + 1; else hi = m; }
  for (let i = lo; i < C.length && C[i].s0 < s + hl; i++) {
    const c = C[i]; if (c.kind === 'none' || c.s1 < s - hl || (kind && c.kind !== kind)) continue;
    if (x + hw > c.x0 && x - hw < c.x1) return c;
  }
  return null;
}
