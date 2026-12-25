// ===================== traffic: Taiwanese road life — scooters, little blue trucks, tour buses, gravel trucks =====================
// Everything on the road runs our way, slower than us. The one rule of the arcade: however thick the traffic,
// there is always a gap wide enough for a car, so a run is never blocked — only made harder.
const TRAFFIC = { list: [], oncoming: [], spawnS: 0, density: 1, passCD: 0, lastPass: 0 };
const VTYPES = {
  sedan: { len: 4.5, wid: 1.8 }, taxi: { len: 4.6, wid: 1.8 }, pickup: { len: 5.0, wid: 1.9 }, bluetruck: { len: 4.8, wid: 1.7 },
  bus: { len: 11.5, wid: 2.5 }, gravel: { len: 8.0, wid: 2.5 }, scooter: { len: 1.9, wid: 0.8 },
  suv: { len: 4.8, wid: 1.9 }, wagon: { len: 4.7, wid: 1.8 }, rebar: { len: 17, wid: 2.5 }, logs: { len: 16, wid: 2.5 },
};
// manners by stage: how often a vehicle changes lanes, how long it signals first, how close ahead of you it dares to,
// and how likely it is to weave straight back. Stage 1 is polite; by stage 4 it is Taiwan at rush hour.
function manners() {
  const n = clamp((RACE.stageNo || 1) - 1, 0, 3);
  return { every: 14 - n * 3, signal: 1.4 - n * 0.35, ahead: 70 - n * 15, weave: 0.1 + n * 0.25, cut: n * 0.2 };
}
const GAP_CAR = 2.4;        // the gap a car needs between the clearances (the player's car is 1.85 m wide)
const GAP_CLEAR = 0.5;      // the clearance kept beside every vehicle when checking for a gap
function trafficReset() {
  TRAFFIC.list.length = 0; TRAFFIC.oncoming.length = 0; TRAFFIC.spawnS = PC.s + 120;
}
function pickType(mix) { let tot = 0; for (const k in mix) tot += mix[k]; let r = Math.random() * tot; for (const k in mix) { r -= mix[k]; if (r <= 0) return k; } return 'sedan'; }
const rnd = (a, b) => a + Math.random() * (b - a);
// the lateral intervals every vehicle near s occupies (besides `skip`); a candidate at (s, len) counts as near
// when the two would be side by side with less than `gap` metres of road between their ends
const _iv = [];
function nearIntervals(p, s, len, skip, gap) {
  _iv.length = 0;
  for (const o of TRAFFIC.list) {
    if (o === skip || o.p !== p) continue;
    if (Math.abs(o.s - s) >= (o.len + len) / 2 + gap) continue;
    _iv.push([o.x - o.wid / 2 - GAP_CLEAR, o.x + o.wid / 2 + GAP_CLEAR]);
  }
  return _iv;
}
// is there still a car-wide gap across the paving at s, with the intervals `iv` plus one more vehicle at x?
function gapLeft(p, s, iv, x, wid) {
  const lo = -p.hw(s), hi = p.hw(s) + Math.max(0, p.shoulder(s) - 0.3);
  const all = iv.slice(); if (x != null) all.push([x - wid / 2 - GAP_CLEAR, x + wid / 2 + GAP_CLEAR]);
  all.sort((a, b) => a[0] - b[0]);
  let cur = lo;
  for (const [a, b] of all) { if (a - cur >= GAP_CAR) return true; cur = Math.max(cur, b); }
  return hi - cur >= GAP_CAR;
}
function spawnVehicle(p, s) {
  const mix = (typeof rogueMix === 'function' && rogueMix()) || (p.def.traffic ? p.def.traffic.mix : { sedan: 1 });
  const type = pickType(mix);
  const T = VTYPES[type] || VTYPES.sedan;
  const hw = p.hw(s), lanes = Math.max(1, Math.round((2 * hw) / LANE));
  // a lane (scooters ride the shoulder when there is one); never one that would close the last gap
  const iv = nearIntervals(p, s, T.len, null, 14), picks = [];
  if (type === 'scooter' && p.shoulder(s) > 1.5) picks.push(hw + p.shoulder(s) * 0.5 + (Math.random() - 0.5) * 0.6);
  for (let k = 0; k < lanes; k++) picks.push(-hw + LANE * (k + 0.5) + (Math.random() - 0.5) * 0.5);
  for (let i = picks.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); const t = picks[i]; picks[i] = picks[j]; picks[j] = t; }
  let x = null;
  for (const c of picks) if (gapLeft(p, s, iv, c, T.wid)) { x = c; break; }
  if (x == null) return null;
  let v;
  if (type === 'scooter') v = rnd(10, 15); else if (type === 'bus' || type === 'gravel' || type === 'rebar' || type === 'logs') v = rnd(14, 19); else if (type === 'suv') v = rnd(18, 26); else v = rnd(16, 25);
  const M = manners();
  const veh = { type, p, s, x, v, v0: v, vPrev: v, brake: 0, len: T.len, wid: T.wid, lane: x, oncoming: false, passed: false, hitT: 0, push: 0, lc: null, lcT: rnd(2, M.every), sig: 0, sigT: 0, manners: M };
  dressVehicle(veh); const V = ATLAS.traffic && ATLAS.traffic.v[veh.art]; if (V) { veh.len = V.len; veh.wid = Math.min(2.5, V.wid); }
  return veh;
}
function trafficUpdate(dt) {
  const p = PC.piece, pd = p.def.traffic || { per100: 1 };
  const lanes = Math.max(1, Math.round((2 * p.hw(PC.s)) / LANE));
  const ahead = 760, want = Math.round((ahead / 100) * pd.per100 * TRAFFIC.density * (0.7 + lanes * 0.1));
  // keep the road populated: new vehicles appear far ahead, never on top of the player, never closing the road
  const mine = TRAFFIC.list.filter((v) => v.p === p);
  if (mine.length < want && RACE.state !== 'countdown') {
    const s = PC.s + rnd(420, ahead);
    if (s < p.L - 20 && !p.sec(s).track && !TRAFFIC.list.some((v) => v.p === p && Math.abs(v.s - s) < 12)) { const veh = spawnVehicle(p, s); if (veh) TRAFFIC.list.push(veh); }
  }
  trainsUpdate(dt);
  if (RACE.state === 'countdown' && TRAFFIC.list.length < 3) { const veh = spawnVehicle(p, PC.s + 90 + TRAFFIC.list.length * 70); if (veh) TRAFFIC.list.push(veh); }
  // move, follow, avoid
  for (let i = TRAFFIC.list.length - 1; i >= 0; i--) {
    const v = TRAFFIC.list[i];
    if (v.p !== p && v.p !== PC.piece.parent) { TRAFFIC.list.splice(i, 1); continue; }
    // where the road turns into the railway the cars turn off: nothing but trains runs on the tracks
    if (!v.train && v.s < v.p.L - 1 && v.p.sec(v.s).track) { TRAFFIC.list.splice(i, 1); continue; }
    if (v.train) {
      // a train: straight down its track at its speed, the horn when it is close enough to see; a head-on meeting is a crash
      v.s += v.v * dt;
      if (!v.horned && v.s - PC.s < 260) { v.horned = true; sfxTrainHorn(); hudMsg('火車！', '換到另一條軌道', '#ff4f6d', 1.6, false); }
      if (v.s < PC.s - 60) { TRAFFIC.list.splice(i, 1); continue; }
      if (!PC.crash && v.p === PC.piece && Math.abs(v.s - PC.s) < (v.len + 4.4) / 2 && Math.abs(v.x - PC.x) < (v.wid + 1.85) / 2) { pcCrash(1); fxHit(0, 1); sfxClang(1); }
      continue;
    }
    if (v.scare > 0) { v.scare -= dt; const hw = v.p.hw(v.s), side = v.x < 0 ? -1 : 1; v.x = lerp(v.x, side * (hw - 1.1), clamp(dt * 3, 0, 1)); v.lane = v.x; v.lc = null; v.brake = 1; v.v = Math.max(v.v - 9 * dt, v.v0 * 0.4); v.wob = Math.max(v.wob || 0, 0.3); }
    let lead = Infinity;
    for (const o of TRAFFIC.list) if (o !== v && o.p === v.p && o.s > v.s && Math.abs(o.x - v.x) < 1.6) lead = Math.min(lead, o.s - v.s);
    let target = lead < 22 ? Math.min(v.v0, lead < 10 ? 0 : v.v0 * (lead - 10) / 12) : v.v0;
    // a procession ahead in this lane: ease up and crawl behind it, the way a street fills up behind one
    for (const o of HAZ.list) if (o.parade && !o.smoke && o.p === v.p && Math.abs(o.x - v.x) < (o.wid + v.wid) / 2 && o.s > v.s) { const d = o.s - v.s; if (d < 26) target = Math.min(target, d < 8 ? Math.max(0, o.v - 0.2) : v.v0 * (d - 8) / 18 + o.v); }
    // pulling alongside would close the road: whoever is not in front hangs back a touch behind the leader of the group
    if (v.v > 4) {
      const sN = v.s + v.v * dt, iv = nearIntervals(v.p, sN, v.len, v, 8);
      if (iv.length && !gapLeft(v.p, sN, iv, v.x, v.wid)) {
        let front = null;
        for (const o of TRAFFIC.list) if (o !== v && o.p === v.p && Math.abs(o.s - sN) < (o.len + v.len) / 2 + 8 && o.s > v.s + 0.5 && (!front || o.s > front.s)) front = o;
        if (front) target = Math.min(target, Math.max(0, front.v - 1.5));
        else if (!TRAFFIC.list.some((o) => o !== v && o.p === v.p && Math.abs(o.s - sN) < (o.len + v.len) / 2 + 8 && o.v0 < v.v0)) target = Math.min(target, Math.max(0, v.v0 - 3));   // dead level: the quicker one eases off
      }
    }
    v.vPrev = v.v; v.v = lerp(v.v, target, clamp(dt * (target < v.v ? 3 : 1.5), 0, 1)); v.brake = lerp(v.brake, v.v < v.vPrev - 0.02 || target < 1 ? 1 : 0, clamp(dt * 8, 0, 1));
    v.s += v.v * dt;
    laneChange(v, dt);
    if (v.hitT > 0) { v.hitT -= dt; v.x += v.push * dt; v.push *= 0.9; }
    if (v.wob > 0) v.wob -= dt;
    const hw = v.p.hw(v.s);
    v.x = clamp(v.x, -hw + v.wid / 2, hw + Math.max(0, v.p.shoulder(v.s) - 0.3) - v.wid / 2);
    if (v.s < PC.s - 90 || v.s > v.p.L - 4) { TRAFFIC.list.splice(i, 1); continue; }
    // the player meets them
    if (!PC.crash && v.p === PC.piece) {
      const ds = v.s - PC.s, dx = v.x - PC.x;
      if (Math.abs(ds) < (v.len + 4.4) / 2 && Math.abs(dx) < (v.wid + 1.85) / 2) {
        const closing = PC.v - v.v, full = (v.wid + 1.85) / 2, overlap = full - Math.abs(dx), frontal = ds > 0 && overlap > full * 0.55;
        if (frontal && closing > 30 && !v.hitT) { pcCrash(clamp((closing - 30) / 30, 0.3, 1)); v.v = Math.max(v.v, PC.v * 0.5); v.push = Math.sign(dx || 1) * 3; v.hitT = 0.6; v.wob = 0.8; fxHit(0, 1); }
        else if (frontal) {
          // into the back of it: a bang of metal, the car jolts and sheds speed, the other one lurches forward and leans on the horn
          const k = clamp(closing / 24, 0.25, 1);
          PC.v = Math.max(0, Math.min(PC.v, v.v) - 2); PC.vx = -Math.sign(dx || 1) * 3.5; v.v += 1.5 + 3 * k; v.push = Math.sign(dx || 1) * 1.5; v.hitT = 0.4; v.wob = 0.6; v.brake = 1;
          sfxClang(k); shake(0.3 + 0.3 * k); sfxHorn(); fxHit(0, k);
        }
        else {
          // a scrape along the side: shoved apart, a little speed scrubbed off, sparks and a grinding squeal
          PC.vx = -Math.sign(dx || 1) * 4; PC.v *= 0.96; v.push = Math.sign(dx || 1) * 2; v.hitT = 0.3; v.wob = Math.max(v.wob || 0, 0.3); sfxScrape(); shake(0.18);
          if (typeof fxScrape === 'function') fxScrape(-Math.sign(dx || 1));
        }
      }
      if (!v.passed && ds < -2 && Math.abs(dx) < 4.5) {
        v.passed = true; const close = Math.abs(dx) < 2.6;
        sfxPass(clamp((PC.v - v.v) / 16, 0.35, 1), clamp(dx / 4, -1, 1), v.type); RACE.score += close ? 300 : 100;
        if (ROGUE.on && ROGUE.vamp) { RACE.time += 1; hudMsg('+1 秒', null, '#7cf26a', 0.6, false); }
        if (typeof fxPassed === 'function') fxPassed(v, close);
      }
    }
  }
}
// a lane change: wait, signal, move across; the manners of the stage decide how much warning you get
function laneChange(v, dt) {
  if (v.type === 'scooter' || v.oncoming) return;
  const M = v.manners, p = v.p, hw = p.hw(v.s), lanes = Math.max(1, Math.round((2 * hw) / LANE));
  if (v.lc) {
    // signalling first, then sliding over; the indicator stays on until the car is in its new lane
    v.sigT += dt;
    if (v.sigT > v.lc.wait) { v.x = lerp(v.x, v.lc.x, clamp(dt * 2.2, 0, 1)); if (Math.abs(v.x - v.lc.x) < 0.1) { v.x = v.lc.x; v.lane = v.x; v.sig = 0; const weave = Math.random() < M.weave; v.lc = null; v.lcT = weave ? rnd(0.3, 1.2) : rnd(M.every * 0.6, M.every * 1.6); } }
    return;
  }
  v.lcT -= dt; if (v.lcT > 0 || lanes < 2) return;
  v.lcT = rnd(M.every * 0.6, M.every * 1.6);
  const cur = clamp(Math.round((v.x + hw) / LANE - 0.5), 0, lanes - 1), dir = cur === 0 ? 1 : cur === lanes - 1 ? -1 : (Math.random() < 0.5 ? -1 : 1), nx = -hw + LANE * (cur + dir + 0.5);
  // not into someone beside, never closing the road, and not right in front of the player unless the manners allow it
  for (const o of TRAFFIC.list) if (o !== v && o.p === p && Math.abs(o.s - v.s) < (o.len + v.len) / 2 + 6 && Math.abs(o.x - nx) < 2.4) return;
  const iv = nearIntervals(p, v.s, v.len, v, 8); if (iv.length && !gapLeft(p, v.s, iv, nx, v.wid)) return;
  if (p === PC.piece) { const ds = v.s - PC.s, closing = Math.max(0, PC.v - v.v), need = closing * (M.signal + 1.5) + 8; if (ds > 0 && ds < Math.max(need, M.ahead * 0.5) && Math.abs(nx - PC.x) < 2.4 && Math.random() > M.cut) return; }
  v.lc = { x: nx, wait: M.signal * rnd(0.7, 1.3) }; v.sig = dir; v.sigT = 0;
}
