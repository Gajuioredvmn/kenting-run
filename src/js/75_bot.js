// ===================== a driving robot for tests: keeps a lane, brakes for bends, overtakes, picks forks =====================
const BOT = { on: false, skill: 1, forks: [], forkI: 0, lane: 0, laneT: 0, err: 0, note: [] };
function botDrive(dt) {
  const p = PC.piece, s = PC.s, v = PC.v, sp = PC.spec;
  // the speed a bend allows: steering authority against the centrifugal push
  const auth = (6.6 + 4.2 * sp.steer), cc = 0.34 - 0.12 * sp.grip;
  let vSafe = 999;
  const look = 40 + v * 2.2;
  for (let d = 0; d < look; d += 8) {
    const k = Math.abs(p.curv(Math.min(p.L, s + d)));
    if (k > 1e-5) { const vm = holdSpeed(sp, k, false) * (0.86 + 0.1 * BOT.skill); const brakeDist = Math.max(0, d - 10); vSafe = Math.min(vSafe, Math.sqrt(vm * vm + 2 * 18 * brakeDist)); }
  }
  // choose a lane: the one with the longest clear run ahead; move only when it is clearly better, and not twice in a second
  const hw = p.hw(s), lanes = Math.max(1, Math.round((2 * hw) / LANE));
  if (BOT.lane >= lanes) BOT.lane = lanes - 1;
  const laneX = (l) => -hw + LANE * (l + 0.5), horizon = 40 + v * 1.6;
  const clearAhead = (lx) => { let d = horizon; for (const o of TRAFFIC.list) if (o.p === p && o.s > s - 4 && o.s - s < horizon && (Math.abs(o.x - lx) < 2.3 || (o.lc && Math.abs(o.lc.x - lx) < 2.3))) d = Math.min(d, o.s - s); for (const o of RIVALS.list) if (o.p === p && o.s > s - 4 && o.s - s < horizon && Math.abs(o.x - lx) < 2.4) d = Math.min(d, o.s - s); for (const o of HAZ.list) if (o.parade && !o.smoke && o.p === p && o.s > s - 4 && o.s - s < horizon && Math.abs(o.x - lx) < 2.6) d = Math.min(d, o.s - s); return d; };
  // a train coming down my track: off it, now
  for (const o of TRAFFIC.list) if (o.train && o.p === p && o.s > s && o.s - s < 420 && Math.abs(o.x - laneX(BOT.lane)) < 2.3 && lanes > 1) { BOT.lane = BOT.lane === 0 ? 1 : 0; BOT.laneT = G.t + 1.5; break; }
  const cur = clearAhead(laneX(BOT.lane));
  if (cur < horizon && G.t > BOT.laneT) {
    let best = BOT.lane, bd = cur + 14;
    for (let l = 0; l < lanes; l++) { if (l === BOT.lane) continue; const d = clearAhead(laneX(l)); if (d > bd && !TRAFFIC.list.some((o) => o.p === p && Math.abs(o.s - s) < 9 && Math.abs(o.x - laneX(l)) < 2.3)) { best = l; bd = d; } }
    if (best !== BOT.lane) { BOT.lane = best; BOT.laneT = G.t + 0.9; }
  }
  let xt = laneX(BOT.lane);
  // follow the leader in this lane: never closer than a car length and a bit
  const lead = clearAhead(xt);
  if (lead < horizon) { let lv = 0; for (const o of RIVALS.list) if (o.p === p && Math.abs(o.s - s - lead) < 0.5 && Math.abs(o.x - xt) < 2.4) lv = o.v; for (const o of TRAFFIC.list) if (o.p === p && Math.abs(o.s - s - lead) < 0.5 && Math.abs(o.x - xt) < 2.3) lv = o.v; for (const o of HAZ.list) if (o.parade && o.p === p && Math.abs(o.s - s - lead) < 0.5 && Math.abs(o.x - xt) < 2.6) lv = o.v; const gap = lead - 7; vSafe = Math.min(vSafe, gap < 4 ? Math.max(0, lv - 2) : Math.sqrt(Math.max(0, lv * lv + 2 * 12 * gap))); }
  // a tram across the road ahead: stop short of it while it is crossing, like anyone would
  for (const xg of HAZ.xings) if (xg.p === p && xg.on && xg.s > s - 3 && xg.s - s < 140) { const gap = Math.max(0, xg.s - s - 12); vSafe = Math.min(vSafe, Math.sqrt(2 * 14 * gap)); }
  // forks: drift toward the side we want over the last stretch
  if (p.children.length && p.L - s < 380) {
    const want = BOT.forks[BOT.forkI] || (Math.random() < 0.5 ? 'L' : 'R');
    BOT.forks[BOT.forkI] = want;
    xt = (p.forkDiv || 0) + (want === 'L' ? -LANE * 1.2 : LANE * 1.2);
  }
  if (PC.piece.side && s < 50 && BOT._lastPiece !== PC.piece) { BOT._lastPiece = PC.piece; BOT.forkI++; }
  // steering: cancel the bend's push, then close the gap to the target line
  const k = p.curv(s);
  const ff = (k * v * v * cc) / Math.max(1, auth * clamp(v / 20, 0.18, 1));
  let st = ff + (xt - PC.x) * 0.28 - PC.vx * 0.12;
  if (BOT.skill < 1) st += Math.sin(G.t * 0.7) * (1 - BOT.skill) * 0.25;
  CTL.steer = clamp(st, -1, 1);
  const over = v - vSafe;
  CTL.gas = over > 1 ? 0 : 1;
  CTL.brake = over > 4 ? 1 : 0;
}
