// ===================== 三寶: the ones who cross the road without looking =====================
// A pedestrian with a phone, an auntie with shopping, a scooter cutting straight across. They step off the kerb
// ahead of you in towns and cities and amble to the other side. Hit one and the car spins a full turn and loses
// its speed; the one you hit is knocked flying (and lands on the far pavement, cross, but fine — it is a cartoon).
const HAZ = { list: [], nextS: 0, spinT: 0, spinDur: 0, spinDir: 1, xings: [] };
function hazardsReset() { HAZ.list.length = 0; HAZ.nextS = PC.s + 260; HAZ.spinT = 0; for (const x of HAZ.xings) { x.t = -1; x.hitT = 0; x.on = false; x.warnOn = false; x.x = -999; } }
// a tram crossing: registered by the lightrail tag; the tram comes across every so often, bells and lights first
// the tram crosses once, timed to you: the bells start when you are as far away as the whole crossing takes at your speed,
// so if you hold your speed it has cleared the road just as you get there — only speeding up into it gets you hit
function tramCrossing(p, s) { HAZ.xings.push({ p, s, t: -1, period: 1e9, warn: 2.6, speed: 12, len: 22, x: 0, on: false, hitT: 0, done: false }); }
function tramXUpdate(dt) {
  for (const x of HAZ.xings) {
    const run = (p => (p.outerR(Math.round(x.s / DS)) - p.outerL(Math.round(x.s / DS))) + x.len + 16)(x.p), dur = run / x.speed;
    if (x.t < 0) {
      if (x.p === PC.piece && PC.s < x.s && x.s - PC.s < (x.warn + dur + 1.0) * clamp(PC.v * 1.25, 45, 85)) x.t = 0;
      else { x.warnOn = false; x.on = false; x.x = -999; continue; }
    }
    x.t += dt; const u = x.t;
    // the tram's nose enters from the left 'warn' seconds after the bells start, and takes the width of the road plus its length
    x.warnOn = u < x.warn + dur; x.on = u > x.warn && u < x.warn + dur;
    x.x = x.on ? x.p.outerL(Math.round(x.s / DS)) - 8 - x.len + (u - x.warn) * x.speed : -999;   // the nose's leading edge... the tram spans x.x .. x.x + len
    if (x.on && !PC.crash && x.p === PC.piece && Math.abs(PC.s - x.s) < 2.4 && PC.x > x.x - 1 && PC.x < x.x + x.len + 1) { pcCrash(0.8); sfxHorn(); }
    if (x.warnOn && x.p === PC.piece && PC.s < x.s && x.s - PC.s < 320 && !x.bellT) { x.bellT = 0.01; }
    if (x.bellT) { x.bellT += dt; if (x.bellT > 0.55) { x.bellT = 0; if (x.warnOn && x.p === PC.piece && Math.abs(x.s - PC.s) < 320) sfxBell(); } }
  }
}
const HAZ_SIDES = { city: 1, town: 1, harbor: 1, plaza: 1, beach: 0.5, bay: 0.6 };
function hazardsUpdate(dt) {
  const p = PC.piece; if (!p || RACE.state !== 'run') return;
  tramXUpdate(dt); paradeUpdate(dt);
  // spawn: in built-up stretches, one every 200-400 m, stepping off one kerb and heading for the other
  if (PC.s > HAZ.nextS) {
    const s = PC.s + 150 + Math.random() * 120, sec = p.sec(Math.min(p.L - 1, s)), w = Math.max(HAZ_SIDES[sec.L] || 0, HAZ_SIDES[sec.R] || 0);
    HAZ.nextS = PC.s + 200 + Math.random() * 220;
    if (s < p.L - 30 && Math.random() < w * 0.5) {
      // a rider along the edge of the road, in the rightmost lane, drifting out into it now and then
      const i = Math.round(s / DS), kind = Math.floor(Math.random() * 3), hw = p.hw(s);
      HAZ.list.push({ p, s, x: hw - 0.9 - Math.random() * 0.6, to: 0, dir: 0, v: kind === 0 ? 6 + Math.random() * 3 : kind === 1 ? 4 + Math.random() * 2 : 8 + Math.random() * 3, scoot: false, rider: true, kind, t: Math.random() * 10, hit: 0, vy: 0, y: 0, vx: 0, wob: 0, var: Math.random() < 0.5 ? 0 : 1 });
    } else if (s < p.L - 30 && Math.random() < w) {
      const sg = Math.random() < 0.5 ? -1 : 1, scoot = Math.random() < 0.35, i = Math.round(s / DS);
      const from = sg < 0 ? p.outerL(i) - 0.8 : p.outerR(i) + 0.8, to = -from;
      const kind = Math.floor(Math.random() * 3);
      HAZ.list.push({ p, s, x: from, to, dir: -sg, v: scoot ? 7 + Math.random() * 3 : (kind === 2 ? 2.6 : 1.1 + Math.random() * 0.5), scoot, kind, t: Math.random() * 10, hit: 0, vy: 0, y: 0, vx: 0 });
    }
  }
  for (let i = HAZ.list.length - 1; i >= 0; i--) {
    const h = HAZ.list[i];
    h.t += dt;
    if (h.hit) { h.hit += dt; h.x += h.vx * dt; h.vy -= 22 * dt; h.y = Math.max(0, h.y + h.vy * dt); if (h.hit > 1.6) HAZ.list.splice(i, 1); continue; }
    if (h.parade) { if (!paradeStep(h, dt)) { HAZ.list.splice(i, 1); continue; } }
    else if (h.rider) {
      // along the road with the traffic, a wobble into the lane every so often
      h.s += h.v * dt; h.wob -= dt;
      if (h.wob < 0) { h.wob = 3 + Math.random() * 5; h.wx = Math.random() < 0.4 ? -1.6 - Math.random() * 1.4 : 0; }
      const hw = h.p.hw(h.s); h.x = lerp(h.x, hw - 0.9 + (h.wx || 0), clamp(dt * 1.2, 0, 1));
      if (h.p !== p || h.s < PC.s - 30 || h.s > h.p.L - 10) { HAZ.list.splice(i, 1); continue; }
    } else {
      h.x += h.dir * h.v * dt;
      if (h.p !== p || (h.dir > 0 ? h.x > h.to : h.x < h.to) || h.s < PC.s - 30) { HAZ.list.splice(i, 1); continue; }
    }
    // the last-second dodge: a quick one hops back if the car is nearly on it and it is still near its own kerb
    const ds = h.s - PC.s, dx = h.x - PC.x;
    if (h.smoke) continue;
    if (!PC.crash && !HAZ.spinT && ds > 0 && ds < 2.2 + PC.v * 0.05 + (h.parade ? h.len * 0.5 : 0) && Math.abs(dx) < (h.scoot ? 1.9 : h.parade ? h.wid * 0.5 + 0.8 : 1.5)) {
      // hit: the car spins once and loses its speed; the one hit is tossed toward the far kerb
      h.hit = 0.001; h.vx = h.dir * 6 + Math.sign(dx || 1) * 3; h.vy = 7 + PC.v * 0.05; h.y = 0.01;
      HAZ.spinT = 0.001; HAZ.spinDur = 0.9; HAZ.spinDir = dx > 0 ? -1 : 1;
      PC.v *= 0.45; PC.drift = 0; sfxThud(0.8); sfxHorn(); shake(0.45); RACE.score = Math.max(0, RACE.score - 500);
      hudMsg(h.parade ? '撞到陣頭！' : h.scoot || h.rider ? '三寶！' : '哎呀！', h.parade ? '廟會遶境，繞過去啊' : h.scoot ? '機車突然衝出來' : h.rider ? ['腳踏車晃出來', '直排輪滑出來', '電動滑板衝出來'][h.kind] : '有人闖馬路', '#ff4f6d', 1.6, false);
    }
  }
  if (HAZ.spinT) { HAZ.spinT += dt; PC.steerIn *= 0.2; if (HAZ.spinT > HAZ.spinDur) HAZ.spinT = 0; }
}
