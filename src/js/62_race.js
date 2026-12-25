// ===================== the race: countdown, time limit, checkpoints, forks, goal; the chase camera =====================
const RACE = { state: 'idle', time: 0, elapsed: 0, score: 0, countdown: 0, route: [], stageNo: 1, splits: [], checked: new Set(), goal: null, crashes: 0, lastBeep: 4, carIdx: 0, overT: 0, goalT: 0 };
function raceStart(carIdx, auto, seq) {
  RACE.carIdx = carIdx;
  const spec = GARAGE.spec(carIdx);
  Object.assign(PC, { brakeK: GARAGE.brakeK(carIdx), slipK: 0, driftLossK: 1, shield: 0, crashK: 1, softTyre: 0, statK: null, flames: 0, nitroT: 0, wind: 0 });
  carArt(spec.id);
  pcSetup(spec, auto, seq);
  const p = ROUTE.root; PC.piece = p; PC.s = p.startS || 90; PC.x = LANE * 0.5; PC.dist = 0;
  if (NET.on && NET.phase === 'race') { const k = netSlot(), lanes = Math.max(1, Math.round((2 * p.hw(PC.s)) / LANE)); PC.x = -p.hw(PC.s) + LANE * ((k % lanes) + 0.5); PC.s -= Math.floor(k / lanes) * 9; }
  Object.assign(RACE, { state: 'countdown', time: STAGES.s1.time, elapsed: 0, score: 0, countdown: 4.2, route: ['s1'], stageNo: 1, splits: [], checked: new Set(), goal: null, crashes: 0, lastBeep: 5, overT: 0, goalT: 0 });
  CAM.init = false;
  HUD.show = true; HUD.msgs.length = 0;
  layoutPads();
  engineStart(spec.engine);
  trafficReset(); fxReset(); hazardsReset(); for (const q of ROUTE.pieces) if (q.sights) for (const z of q.sights) z.done = false;
  if (ROGUE.on) rogueStart(); else { TRAFFIC.density = 1; ROGUE.itemCD = 0; const n = G.mode === 'play' && !NET.on ? GARAGE.lv(spec.id, 'nos') : 0; ROGUE.item = n ? { id: 'nitro', n, t: 0 } : null; }
  RIVALS.reset(); weatherReset(); carArtDrop(new Set([spec.id + ':race', ...RIVALS.list.map((r) => r.id + ':race')]));
  GHOST.rec = []; GHOST.recT = 0; if (G.mode === 'play' && !ROGUE.on) GHOST.load(); else GHOST.on = false;
  // from the driver's seat first: the key, the starter, the catch — not online, where everyone starts together
  if (G.mode === 'play' && !(NET.on && NET.phase === 'race') && !G.noIgnite) { RACE.state = 'ignition'; igniteStart(); }
}
function onCrash() { RACE.crashes++; shake(0.6); PURSE.chain = 0; PURSE.driftT = 0; }
// a summer shower: once in a run, some runs, over a few kilometres of road; the roads shine, the grip goes a little
const WX = { a: 0, b: 0, k: 0 };
function weatherReset() { WX.k = 0; WX.a = WX.b = 0; RACE.rained = false; if (G.mode !== 'play' || ROGUE.on || NET.on || SET.rain === false) return; if (Math.random() < 0.42) { WX.a = 5200 + Math.random() * 9000; WX.b = WX.a + 2600 + Math.random() * 2600; } }
function weatherUpdate(dt) { const on = PC.dist > WX.a && PC.dist < WX.b && WX.b > 0; if (on && !WX.on && G.mode === 'play') { hudMsg('西北雨', '路面濕滑，提早煞車', '#8ad0ff', 2.6); RACE.rained = true; sfxThunder(); } WX.on = on; WX.k = clamp(WX.k + (on ? dt / 5 : -dt / 7), 0, 1); PC.wetK = 1 - 0.10 * WX.k; if (WX.k > 0.7 && Math.random() < dt * 0.09) { RV.flash = 0.7; RV.flashC = [0.85, 0.9, 1]; sfxThunder(); } }
function raceUpdate(dt) {
  if (RACE.state === 'ignition') { igniteUpdate(dt); return; }
  if (RACE.state === 'countdown') {
    RACE.countdown -= dt;
    const n = Math.ceil(RACE.countdown);
    if (n < RACE.lastBeep && n >= 0) { RACE.lastBeep = n; if (n <= 3 && n >= 1) sfxBeep(false); if (n === 0) { sfxBeep(true); hudMsg('衝啊！', null, '#7cf26a', 1.0); } }
    // revving on the line is allowed; the clutch holds the car until the lights go green
    PC.rpm = lerp(PC.rpm, 900 + PC.throttle * PC.redline * 0.7, dt * 5);
    if (RACE.countdown <= 0) RACE.state = 'run';
    return;
  }
  if (RACE.state === 'run') {
    if (ROGUE.on) rogueUpdate(dt);
    if (NET.on && NET.phase === 'race' && PC.piece.children.length && NET.forks[PC.piece.id] && PC.piece.L - PC.s < 560 && RACE._forkMsg !== PC.piece) { RACE._forkMsg = PC.piece; const c = STAGES[NET.forks[PC.piece.id]]; hudMsg('跟著走 ' + (c ? c.name : ''), '前面的車已經選了路線', '#ffd23a', 2.6, false); }
    RACE.time -= dt; RACE.elapsed += dt;
    if (RACE.time <= 0) { RACE.time = 0; RACE.state = 'timeup'; RACE.overT = 0; hudMsg('時間到', '滑到路邊停下來吧', '#ff4f6d', 4); }
  }
  if (RACE.state === 'timeup' || RACE.state === 'goal') { PC.throttle = 0; PC.brake = RACE.state === 'goal' ? 0.3 : 0.15; PC.steerIn = 0; }
  pcStep(dt); weatherUpdate(dt); if (!ROGUE.on) { if (ROGUE.itemCD > 0) ROGUE.itemCD -= dt; if (PC.nitroT > 0) PC.nitroT -= dt; }
  purseUpdate(dt); stampUpdate();
  // ---- crossing into the next stage piece, or choosing a branch at a fork ----
  while (PC.s > PC.piece.L) {
    const p = PC.piece;
    if (p.children.length) {
      let left = PC.x < (p.forkDiv || 0);
      if (NET.on && NET.phase === 'race' && NET.forks[p.id]) left = NET.forks[p.id] === p.children[0].id;   // the room's road, decided by whoever got here first
      const c = p.children[left ? 0 : 1], off = p.forkOff[left ? 0 : 1];
      PC.x -= off; CAM.lat -= off; PC.s -= p.L; PC.piece = c;
      if (NET.on && NET.phase === 'race') { const hw = c.hw(Math.max(0, PC.s)); PC.x = clamp(PC.x, -hw + 1, hw - 1); }   // steered onto the room's road     // the camera's lateral is in road coordinates too: carry it across, or it lurches
      RACE.route.push(c.id); if (ROGUE.on) rogueEnterPiece(c); if (NET.on && NET.phase === 'race') netFork(p.id, c.id);
    } else if (p.next) { PC.s -= p.L; PC.piece = p.next; RACE.route.push(p.next.id); if (ROGUE.on) rogueEnterPiece(p.next); }
    else { PC.s = p.L; PC.v = 0; break; }
  }
  if (!PC.piece.decorated) decoratePiece(PC.piece);
  const p = PC.piece;
  // ---- checkpoints add time ----
  if (p.checkS && !RACE.checked.has(p) && PC.s >= p.checkS && RACE.state === 'run') {
    RACE.checked.add(p); RACE.stageNo++;
    const bonus = ROGUE.on ? rogueCheckBonus(p) : p.def.time; RACE.time += bonus;
    RACE.splits.push({ id: p.id, t: RACE.elapsed });
    hudMsg('時間延長 +' + bonus, p.def.name, '#ffd23a', 2.6);
    sfxChime(); RACE.score += 10000;
    if (ROGUE.on) rogueCheckpoint(); else { purse(500, '檢查點'); RIVALS.refill(); }
  }
  // ---- the goal ----
  if (p.goalS && PC.s >= p.goalS && RACE.state === 'run') {
    RACE.state = 'goal'; RACE.goal = p.id; RACE.goalT = 0;
    RACE.splits.push({ id: p.id, t: RACE.elapsed, goal: true });
    RACE.score += Math.round(RACE.time * 1000);
    hudMsg('抵達終點', p.def.goal + '　' + fmtTime(RACE.elapsed), '#ffd23a', 5);
    sfxChime();
  }
  if (RACE.state === 'goal') RACE.goalT += dt;
  if (RACE.state === 'timeup') RACE.overT += dt;
  // ---- score: distance at speed ----
  if (RACE.state === 'run') RACE.score += PC.v * dt * (PC.v > 50 ? 2 : 1);
  // ---- fork hint ----
  HUD.fork = null;
  if (p.children.length && p.L - PC.s < 700 && RACE.state === 'run') { const sg = p.def.sign, rg = ROGUE.on; HUD.fork = { L: sg.L[0], R: sg.R[0], Ls: rg ? rogueCondName(p.children[0]) : sg.L[2] || sg.L[1], Rs: rg ? rogueCondName(p.children[1]) : sg.R[2] || sg.R[1], nav: NAV.turn(p), k: clamp((700 - (p.L - PC.s)) / 150, 0, 1) * clamp((p.L - PC.s) / 60, 0, 1) }; }
}
// ---------- the chase camera: low behind the car, following its line with a little lag ----------
const CAM = { init: false, lat: 0, shake: 0, yaw: 0, slope: 0, cfg: { back: 6.0, height: 1.9 } };
function shake(k) { CAM.shake = Math.max(CAM.shake, k); if (k > 0.2 && IS_TOUCH && G.mode === 'play' && !BOT.on && navigator.vibrate) try { navigator.vibrate(Math.round(18 + k * 70)); } catch (e) { /* not allowed */ } }
function updateCamera(dt) {
  const C = CAM.cfg;
  if (!CAM.init) { CAM.lat = PC.x; CAM.yaw = 0; CAM.init = true; CAM.init2 = false; }
  CAM.lat = lerp(CAM.lat, PC.x, clamp(dt * 11, 0, 1));
  let hgt = C.height, lat = CAM.lat;
  if (CAM.shake > 0) { CAM.shake = Math.max(0, CAM.shake - dt * 1.6); lat += (Math.random() - 0.5) * CAM.shake * 0.4; hgt += (Math.random() - 0.5) * CAM.shake * 0.25; }
  if (PC.offroad && PC.v > 5) hgt += Math.sin(G.t * 40) * 0.03 * clamp(PC.v / 30, 0, 1);
  CAM.yaw = lerp(CAM.yaw, (PC.yaw || 0) * 0.12, clamp(dt * 4, 0, 1));
  setView(PC.piece, PC.s - C.back, lat, hgt, CAM.yaw);
  // tilt with the grade between the camera and the car, so the car stays on the road over crests and dips
  const want = clamp((PC.piece.yAt(clamp(PC.s, 0, PC.piece.L)) - CV.roadY) / C.back, -0.14, 0.14);
  CAM.slope = CAM.init2 ? lerp(CAM.slope, want, clamp(dt * 9, 0, 1)) : want; CAM.init2 = true;
  CV.slope = CAM.slope;
}
