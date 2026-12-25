// ===================== 環島挑戰: the run mode — cards at the checkpoints, a condition on every road, mileage that stays =====================
// The arcade game is untouched. In a run: every road out of a fork carries a condition the sign tells you about before
// you choose (fog, a truck convoy, extra time...); every checkpoint deals three cards and you keep one for the rest of
// the run — how the car drives, what risk you take, what the next road is like. Time up or the ending, the distance
// goes into the mileage that stays between runs and unlocks cars and cards. Nothing is a bigger number; every card
// changes how you drive.
const ROGUE = { on: false, seed: 0, rnd: null, picks: [], hand: null, conds: new Map(), applied: null, msgDone: new Set(), kmK: 1, pending: false, runKm: 0, bot: false, lastPick: null };
const ROGUE_CARS_FREE = 4;                 // the first cars are open; the rest come with mileage
const ROGUE_CAR_KM = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0];   // every car is open; the mileage opens cards
function rogueSave() { return SAVE.load('rogue', { km: 0, runs: 0, bestKm: 0, endings: [] }); }
// ---------- the cards ----------
// kind: drive (how the car goes) | risk (a gamble) | road (what the next road is like). km: mileage to unlock.
const ROGUE_CARDS = [
  // ---- 開法: how the car goes; the numbers grow with the tier (checkpoint 1 → 4) ----
  { id: 'brakes', kind: 'drive', name: '競技煞車', t: (k) => `煞車力 +${Math.round(60 + 30 * k)}%，進彎可以晚很多再踩。`, km: 0, apply(k) { PC.brakeK = (PC.brakeK || 1) * (1.6 + 0.3 * k); } },
  { id: 'turbo', kind: 'drive', name: '渦輪', t: (k) => `極速 +${Math.round(14 + 6 * k)}%、加速 +${Math.round(20 + 10 * k)}%，排氣管噴火；煞車弱 20%。`, km: 0, apply(k) { rogueStat({ top: 1.14 + 0.06 * k, acc: 1.2 + 0.1 * k }); PC.brakeK = (PC.brakeK || 1) * 0.8; PC.flames = 1; } },
  { id: 'slip', kind: 'drive', name: '吸尾流', t: () => '貼在前車後面 5～25 公尺會被猛拉加速，超過去就彈射出去。', km: 0, apply() { PC.slipK = 1; } },
  { id: 'drift', kind: 'drive', name: '甩尾不掉速', t: () => '甩尾過彎不損失速度，甩尾時還會加速。', km: 0, apply() { PC.driftLossK = -1.5; } },
  { id: 'steer', kind: 'drive', name: '快轉向', t: (k) => `轉向反應 +${Math.round(40 + 20 * k)}%，一下就換好道，也更容易過頭。`, km: 0, apply(k) { rogueStat({ steer: 1.4 + 0.2 * k }); } },
  { id: 'soft', kind: 'drive', name: '軟胎', t: (k) => `抓地 +${Math.round(35 + 15 * k)}%，彎道幾乎不用煞；撞一次就磨壞。`, km: 20, apply(k) { rogueStat({ grip: 1.35 + 0.15 * k }); PC.softTyre = 1.35 + 0.15 * k; } },
  // ---- 道具: a button on the screen, so many uses ----
  { id: 'nitro', kind: 'item', name: '氮氣 NOS', t: (k) => `按鈕 ×${2 + k}：猛推 2.5 秒，火焰拖尾、畫面拉長。`, km: 0, apply(k) { rogueItem('nitro', 2 + k); } },
  { id: 'cracker', kind: 'item', name: '鞭炮', t: (k) => `按鈕 ×${2 + k}：前方 150 公尺的車全嚇到靠邊讓路。`, km: 0, apply(k) { rogueItem('cracker', 2 + k); } },
  { id: 'rewind', kind: 'item', name: '倒帶', t: (k) => `按鈕 ×${1 + (k >> 1)}：撞車後 3 秒內按下，當作沒撞。`, km: 30, apply(k) { rogueItem('rewind', 1 + (k >> 1)); } },
  { id: 'horn', kind: 'item', name: '喇叭王', t: () => '按鈕，無限：按住喇叭，前車會往旁邊閃。', km: 60, apply() { rogueItem('horn', 99); } },
  // ---- 賭注 ----
  { id: 'shield', kind: 'risk', name: '護盾', t: (k) => `接下來 ${2 + k} 次撞車不算，車身發藍光。`, km: 0, apply(k) { PC.shield = (PC.shield || 0) + 2 + k; } },
  { id: 'time8', kind: 'risk', name: '時間', t: (k) => `現在馬上 +${12 + 4 * k} 秒。`, km: 0, apply(k) { RACE.time += 12 + 4 * k; } },
  { id: 'gamble', kind: 'risk', name: '時間賭注', t: (k) => `之後每個檢查點多 ${10 + 3 * k} 秒，但車流 +60%。`, km: 0, apply(k) { ROGUE.cpBonus = (ROGUE.cpBonus || 0) + 10 + 3 * k; ROGUE.densK = (ROGUE.densK || 1) * 1.6; rogueTraffic(); } },
  { id: 'glass', kind: 'risk', name: '玻璃車', t: (k) => `極速 +${20 + 6 * k}%，但撞車躺的時間加倍。`, km: 60, apply(k) { rogueStat({ top: 1.2 + 0.06 * k }); PC.crashK = (PC.crashK || 1) * 2; } },
  { id: 'vampire', kind: 'risk', name: '超車吸血', t: () => '每超一台車 +1 秒，但每撞一次 −6 秒。', km: 40, apply() { ROGUE.vamp = true; } },
  // ---- 路況 ----
  { id: 'quiet', kind: 'road', name: '清場', t: () => '接下來的車流只剩三分之一。', km: 0, apply() { ROGUE.densK = (ROGUE.densK || 1) * 0.35; rogueTraffic(); } },
  { id: 'scooters', kind: 'road', name: '機車潮', t: () => '接下來的車流都是機車：小、慢、難預測，但好超。', km: 30, apply() { ROGUE.mix = { scooter: 8, sedan: 1 }; } },
  { id: 'noon', kind: 'road', name: '大晴天', t: () => '濃霧和暮色的路段都變回白天。', km: 0, apply() { ROGUE.clearSky = true; } },
  { id: 'calm', kind: 'road', name: '風平浪靜', t: () => '側風路段不再有風。', km: 40, apply() { ROGUE.noWind = true; } },
];
// the item in hand: one at a time, the newest replaces it; a button on the screen fires it
function rogueItem(id, n) { ROGUE.item = { id, n, t: 0 }; }
function rogueUseItem() {
  const it = ROGUE.item; if (!it || it.n <= 0 || RACE.state !== 'run' || ROGUE.itemCD > 0) return;
  if (it.id === 'nitro') { if (PC.crash) return; PC.nitroT = 2.5; sfxStarter(0.3); hudMsg('NOS!', null, '#7af6ff', 0.8, false); }
  else if (it.id === 'cracker') { let n = 0; for (const o of TRAFFIC.list) { const d = o.s - PC.s; if (o.p === PC.piece && !o.train && d > 2 && d < 150) { o.scare = 1.2; n++; } } sfxDrums(); hudMsg('鞭炮！', n ? n + ' 台車嚇到讓路' : '前面沒車', '#ffd23a', 1.2, false); }
  else if (it.id === 'rewind') { if (!PC.crash || PC.crash.t > 3) { hudMsg('倒帶', '撞車後 3 秒內才能用', '#ff8aa0', 1, false); return; } const v0 = PC.crash.v0; PC.crash = null; PC.v = v0; PC.vx = 0; RACE.crashes = Math.max(0, RACE.crashes - 1); hudMsg('倒帶！', '當作沒撞', '#7af6ff', 1.2, false); sfxChime(); }
  else if (it.id === 'horn') { sfxHorn(); for (const o of TRAFFIC.list) { const d = o.s - PC.s; if (o.p === PC.piece && !o.train && d > 2 && d < 70 && Math.abs(o.x - PC.x) < 2.6) o.scare = 0.8; } ROGUE.itemCD = 0.6; return; }
  it.n--; ROGUE.itemCD = 0.5;
}
// ---------- the conditions on the roads ----------
const ROGUE_CONDS = [
  { id: 'fog', name: '濃霧', desc: '看不遠', w: 3 },
  { id: 'trucks', name: '砂石車隊', desc: '車流全是大車', w: 3 },
  { id: 'heavy', name: '車流密', desc: '車多 40%', w: 3 },
  { id: 'light', name: '車流稀', desc: '車少一半', w: 2 },
  { id: 'time10', name: '時間 +10', desc: '檢查點多 10 秒', w: 2 },
  { id: 'time-8', name: '時間 −8', desc: '檢查點少 8 秒', w: 2 },
  { id: 'wind', name: '側風', desc: '車會被吹偏', w: 2 },
  { id: 'dusk', name: '暮色', desc: '天快黑了，看不清', w: 2 },
  { id: 'none', name: '一般', desc: '', w: 3 },
];
// ---------- a run ----------
function rogueStart() {
  const sv = rogueSave();
  ROGUE.seed = (Date.now() ^ (Math.random() * 1e9)) >>> 0; ROGUE.rnd = mulberry(ROGUE.seed);
  ROGUE.picks = []; ROGUE.hand = null; ROGUE.conds = new Map(); ROGUE.applied = null; ROGUE.msgDone = new Set(); ROGUE.kmK = 1; ROGUE.pending = false; ROGUE.runKm = 0;
  ROGUE.cpBonus = 0; ROGUE.densK = 1; ROGUE.mix = null; ROGUE.clearSky = false; ROGUE.noWind = false; ROGUE.lastPick = null;
  PC.brakeK = GARAGE.brakeK(RACE.carIdx); PC.slipK = 0; PC.driftLossK = 1; PC.shield = 0; PC.crashK = 1; PC.softTyre = 0; PC.statK = null; PC.flames = 0; PC.nitroT = 0; { const n = GARAGE.lv(CARS[RACE.carIdx].id, 'nos'); ROGUE.item = n ? { id: 'nitro', n, t: 0 } : null; } ROGUE.itemCD = 0; ROGUE.vamp = false; ROGUE.tier = 0;
  // a condition on every road but the first, drawn by weight; a plain road is as likely as fog
  const tot = ROGUE_CONDS.reduce((a, c) => a + c.w, 0);
  for (const p of ROUTE.pieces) {
    if (p === ROUTE.root) continue;
    let r = ROGUE.rnd() * tot, pick = ROGUE_CONDS[ROGUE_CONDS.length - 1];
    for (const c of ROGUE_CONDS) { r -= c.w; if (r <= 0) { pick = c; break; } }
    ROGUE.conds.set(p, pick);
  }
  sv.runs++; SAVE.save('rogue', sv);
  rogueTraffic();
}
// the car's numbers, bent by the cards: the physics is set up again with a copy of the spec, the speed kept
function rogueStat(k) {
  const st = PC.statK || (PC.statK = { top: 1, acc: 1, grip: 1, steer: 1 });
  for (const key in k) st[key] *= k[key];
  const base = GARAGE.spec(RACE.carIdx), spec = Object.assign({}, base, { top: base.top * st.top, acc: Math.min(1.35, base.acc * st.acc), grip: Math.min(1.35, base.grip * st.grip), steer: Math.min(1.35, base.steer * st.steer) });
  const keep = { v: PC.v, gear: PC.gear, rpm: PC.rpm, vx: PC.vx, drift: PC.drift, crash: PC.crash, neutral: PC.neutral, shiftT: PC.shiftT };
  pcSetup(spec, PC.auto, PC.seq);
  Object.assign(PC, keep);
}
function rogueTraffic() {
  const c = ROGUE.applied;
  let k = ROGUE.densK || 1;
  if (c && c.id === 'heavy') k *= 1.4; if (c && c.id === 'light') k *= 0.5;
  TRAFFIC.density = k;
}
// the traffic mix on this road, if a card or the road's condition changes it
function rogueMix() {
  if (!ROGUE.on) return null;
  if (ROGUE.applied && ROGUE.applied.id === 'trucks') return { gravel: 4, bluetruck: 3, logs: 2, rebar: 1 };
  return ROGUE.mix;
}
// entering a road: its condition takes effect; the sign before a fork names what each way holds
function rogueEnterPiece(p) {
  ROGUE.applied = ROGUE.conds.get(p) || null;
  rogueTraffic();
  if (ROGUE.applied && ROGUE.applied.id !== 'none') hudMsg(ROGUE.applied.name, ROGUE.applied.desc, '#7ec8ff', 2.4, false);
}
function rogueCondName(p) { const c = ROGUE.conds.get(p); return c && c.id !== 'none' ? c.name : '一般'; }
function rogueUpdate(dt) {
  if (!ROGUE.on || RACE.state !== 'run') return;
  if (ROGUE.itemCD > 0) ROGUE.itemCD -= dt;
  if (PC.nitroT > 0) PC.nitroT -= dt;
  if (ROGUE.pending) { ROGUE.handT -= dt; const bar = document.getElementById('hand-t'); if (bar) bar.style.width = Math.max(0, ROGUE.handT / 9 * 100) + '%'; if (ROGUE.handT <= 0) roguePick(0); }
  const p = PC.piece;
  if (p.children.length === 2 && p.L - PC.s < 720 && !ROGUE.msgDone.has(p)) {
    ROGUE.msgDone.add(p);
    hudMsg('◀ ' + rogueCondName(p.children[0]) + '　　' + rogueCondName(p.children[1]) + ' ▶', '前方路口：兩邊的路況', '#ffd23a', 3.2, false);
  }
  // the crosswind: it leans on the car, swinging, unless a card calmed it
  const c = ROGUE.applied;
  PC.wind = c && c.id === 'wind' && !ROGUE.noWind ? Math.sin(G.t * 0.9) * 1.6 + Math.sin(G.t * 2.3) * 0.5 : 0;
}
// the time-of-day as the road's condition has it: fog closes in, or night falls
function rogueTod(T) {
  const c = ROGUE.applied; if (!c || ROGUE.clearSky) return T;
  if (c.id === 'fog') { T.fogN = 25; T.fogF = 250; T.fogMax = 1.8; T.haze = 0xd8dde2; T.top = 0xb4bcc6; T.hor = 0xd8dde2; T.low = 0xcdd3d8; T.cl = 0xe4e8ec; T.cs = 0xc0c6cc; }
  else if (c.id === 'dusk') todMix(TOD.dusk, TOD.dusk, 0, T);
  return T;
}
// the checkpoint: its time, bent by the road and the cards, then the cards to choose from
function rogueCheckBonus(p) {
  const c = ROGUE.conds.get(p); let b = p.def.time + (ROGUE.cpBonus || 0);
  if (c && c.id === 'time10') b += 10; if (c && c.id === 'time-8') b -= 8;
  return b;
}
function rogueDeal() {
  const sv = rogueSave(), taken = new Set(ROGUE.picks.map((c) => c.id));
  const pool = ROGUE_CARDS.filter((c) => sv.km >= c.km && !taken.has(c.id) && !(c.kind === 'item' && ROGUE.item && ROGUE.item.id === c.id));
  const hand = [], kinds = ['drive', 'item', ROGUE.rnd() < 0.5 ? 'risk' : 'road'];
  for (const kind of kinds) { const of = pool.filter((c) => c.kind === kind && !hand.includes(c)); if (of.length) hand.push(of[Math.floor(ROGUE.rnd() * of.length)]); }
  while (hand.length < 3 && pool.length > hand.length) { const c = pool[Math.floor(ROGUE.rnd() * pool.length)]; if (!hand.includes(c)) hand.push(c); }
  return hand;
}
function rogueCheckpoint() {
  if (!ROGUE.on) return;
  ROGUE.tier = Math.min(3, (ROGUE.tier || 0) + 1); ROGUE.hand = rogueDeal(); if (!ROGUE.hand.length) return;
  if (BOT.on || ROGUE.bot) { roguePick(0); return; }
  // the cards hang at the top of the screen while you keep driving: tap one, or the first is yours when the time is up
  ROGUE.pending = true; ROGUE.handT = 9;
  rogueShowCards();
}
function roguePick(i) {
  const c = ROGUE.hand && ROGUE.hand[i]; if (!c) return;
  ROGUE.picks.push(c); c.apply(ROGUE.tier); ROGUE.lastPick = c; ROGUE.hand = null;
  hudMsg(c.name, null, '#7cf26a', 1.6, false); sfxChime();
  if (ROGUE.pending) { ROGUE.pending = false; show(null); }
}
// a crash with a card that cares: the shield takes it, the glass car pays double, the soft tyres wear
function rogueOnCrash() {
  if (!ROGUE.on) return false;
  if (PC.shield > 0) { PC.shield--; hudMsg('護盾', '這一撞不算', '#7ec8ff', 1.6, false); shake(0.3); return true; }
  if (ROGUE.vamp) { RACE.time = Math.max(0, RACE.time - 6); hudMsg('−6 秒', '吸血的代價', '#ff8aa0', 1.2, false); }
  if (PC.softTyre) { const g = PC.softTyre; PC.softTyre = 0; rogueStat({ grip: 0.85 / g }); hudMsg('軟胎磨壞了', '抓地變差', '#ff8aa0', 2, false); }
  return false;
}
// the run is over: the distance goes into the mileage; what it unlocked
function rogueFinish(goal) {
  if (!ROGUE.on) return null;
  const sv = rogueSave(), km = (PC.dist / 1000) * ROGUE.kmK, before = sv.km;
  ROGUE.runKm = km; sv.km += km; sv.bestKm = Math.max(sv.bestKm || 0, PC.dist / 1000);
  if (goal && RACE.goal && !sv.endings.includes(RACE.goal)) sv.endings.push(RACE.goal);
  SAVE.save('rogue', sv);
  const unl = [];
  CARS.forEach((c, i) => { if (ROGUE_CAR_KM[i] > before && ROGUE_CAR_KM[i] <= sv.km) unl.push(c.name); });
  for (const c of ROGUE_CARDS) if (c.km > before && c.km <= sv.km) unl.push('卡：' + c.name);
  return { km, total: sv.km, unlocked: unl };
}
function rogueCarOpen(i) { return (ROGUE_CAR_KM[i] || 0) <= rogueSave().km; }
