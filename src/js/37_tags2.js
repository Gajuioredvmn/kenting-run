// ===================== tags for the rest of the island: what each new stage stands along its road =====================
// Every handler: (D, s0, s1, sec). Big landmarks sit well back on one side with their sign a little before them.
// a landmark close by the road clears a forecourt before it, so the houses of the street do not stand in front of it
const landmark = (D, s, sg, name, dist, signId, signAt, o) => {
  if (D.sec && D.sec.diverge) return; // the first section is laid twice on a fork child; the landmark stands once
  o = o || {}; const nm = SPR[name] ? name : pickVar(name, D.rnd), S = SPR[nm]; if (!S) { (Deco.missing = Deco.missing || {})[name] = 1; return; }
  if (dist < 8 || o.gap) D.gap(s - (o.gap || clamp(S.ww * 2.5, 56, 80)), s + Math.max(8, S.ww * 0.3), sg);
  if (signId) sightSign(D, s - (signAt || 160), sg, signId);
  if (!o.water && o.y == null) D.terrace(s, sg, S.ww * 0.4 + 5, Math.max(1, dist - 2), dist + S.ww + 4);
  D.spr(nm, s, D.lat(s, sg, dist), { flip: false, collide: false, landmark: true, y: o.y || 0, abs: o.y != null });
  if (dist < 6) D.collide(s, D.lat(s, sg, dist + S.ww / 2), S.ww / 2, 2, 'wall');
};
const rowOf = (D, s0, s1, step, jitter, sg, name, d0, d1, o) => every(s0, s1, step, jitter, D.rnd, (s) => D.spr(name, s, D.lat(s, sg, D.rnd.range(d0, d1)), o));
// a procession, registered here, walked out onto the road by the hazards once the player is near
const parade = (D, s, kind) => { if (D.sec && D.sec.diverge) return; (D.p.parades = D.p.parades || []).push({ s, kind, done: false }); };
Object.assign(TAGS, {
  // ---------------- 台南 ----------------
  okgoat(D, s0) { sightSign(D, s0 + 60, 1, 'okgoat'); },
  sugarfactory(D, s0, s1) { landmark(D, s0 + 260, -1, 'sugarfactory', 9, 'sugarfactory'); },
  sugartrain(D, s0, s1) { for (let s = s0 + 120; s < s1 - 40; s += 180) D.spr('sugartrain', s, D.lat(s, 1, 5.5), { flip: false, collide: false }); D.rail(s0, s1, 1, 4.4, 'kerb'); },
  tomato(D, s0) { sightSign(D, s0 + 80, -1, 'tomato'); },
  pineapples(D, s0, s1) { sightSign(D, s0 + 40, 1, 'pineapples'); rowOf(D, s0, s1, 70, 20, -1, 'farmhouse', 20, 40); },
  paddies(D, s0, s1) { rowOf(D, s0, s1, 120, 30, D.rnd() < 0.5 ? -1 : 1, 'farmhouse', 24, 50); rowOf(D, s0, s1, 90, 20, 1, 'egrets', 6, 30, { collide: false }); },
  chikan(D, s0, s1) { landmark(D, s0 + 300, -1, 'chikan', 3.2, 'chikan'); },
  confucius(D, s0) { landmark(D, s0 + 200, -1, 'confucius', 3.2, 'confucius'); },
  parade_xigang(D, s0, s1) { sightSign(D, s0 + 20, 1, 'xigang'); parade(D, s0 + 200, 'mazu'); },
  // ---------------- 北門 · 布袋 · 鹿港 ----------------
  saltmountain(D, s0, s1) { landmark(D, s0 + 300, 1, 'saltmountain', 12, 'saltmountain'); },
  saltworks(D, s0, s1) { rowOf(D, s0, s1, 60, 15, -1, 'farmhouse', 30, 60); },
  crystalchurch(D, s0, s1) { landmark(D, s0 + 240, -1, 'crystalchurch', 10, 'crystalchurch'); },
  beehive(D, s0, s1) { sightSign(D, s0 + 40, -1, 'beehive'); for (let s = s0 + 160; s < s1 - 60; s += 120) D.spr('beehive', s, D.lat(s, D.rnd() < 0.5 ? -1 : 1, 2.5), { flip: false }); },
  wangye(D, s0, s1) { const s = s0 + (s1 - s0) * 0.6; D.spr('bigtemple', s, D.lat(s, 1, 10), { flip: false, collide: false }); },
  budai(D, s0) { sightSign(D, s0 + 60, 1, 'budai'); },
  lukang(D, s0, s1) { landmark(D, s0 + 300, -1, 'lukangtemple', 3.2, 'lukang', 200); for (const sg of [-1, 1]) houseRow(D, s0, s1, sg, 4.8, { vsigns: true }); },
  // ---------------- 嘉義 · 阿里山 ----------------
  fountain(D, s0) { landmark(D, s0 + 200, 1, 'fountain', 3, 'fountain', 140); },
  chickenrice(D, s0) { sightSign(D, s0 + 90, -1, 'chickenrice'); },
  parade_xingang(D, s0, s1) { sightSign(D, s0 + 20, 1, 'xingang'); parade(D, s0 + 220, 'mazu'); },
  teafarm(D, s0, s1) { if (!D.p._teasign) { D.p._teasign = 1; sightSign(D, s0 + 50, 1, 'teafarm'); } rowOf(D, s0, s1, 80, 20, D.rnd() < 0.5 ? -1 : 1, 'walkers', 8, 24, { collide: false }); },
  alitrain(D, s0, s1) { if (!D.p._alisign) { D.p._alisign = 1; sightSign(D, s0 + 40, -1, 'alitrain'); } for (let s = s0 + 100; s < s1 - 40; s += 220) D.spr('alitrain', s, D.lat(s, -1, 6), { flip: false, collide: false }); D.rail(s0, s1, -1, 5, 'kerb'); },
  fenqihu(D, s0, s1) { landmark(D, s0 + 180, -1, 'fenqihu', 3.2, 'fenqihu'); houseRow(D, s0 + 220, s1, -1, 4.8, { vsigns: true }); },
  sakura(D, s0, s1) { if (!D.p._sakurasign) { D.p._sakurasign = 1; sightSign(D, s0 + 30, 1, 'sakura'); } rowOf(D, s0, s1, 14, 4, D.rnd() < 0.5 ? -1 : 1, 'sakura', 2.5, 12); },
  cypress(D, s0, s1) { if (!D.p._cypsign) { D.p._cypsign = 1; sightSign(D, s0 + 30, -1, 'cypress'); } rowOf(D, s0, s1, 60, 20, D.rnd() < 0.5 ? -1 : 1, 'cypress', 6, 22); },
  // ---------------- 東港 · 佳冬 ----------------
  parade_donggang(D, s0, s1) { sightSign(D, s0 + 20, -1, 'donggang'); parade(D, s0 + 200, 'wangye'); },
  linbian(D, s0) { sightSign(D, s0 + 40, -1, 'linbian'); },
  hakka(D, s0, s1) { landmark(D, s0 + 240, -1, 'hakkahouse', 3.4, 'hakka'); },
  // ---------------- 台中 · 大甲 · 三義 ----------------
  // the great Buddha sits on his hill above 彰化: the hill first, the statue on its crown, the fields before it left open
  bagua(D, s0, s1) { landmark(D, s0 + 240, -1, 'bagua', 22, 'bagua', 180, { gap: 130 }); },
  gaomei(D, s0, s1) { sightSign(D, s0 + 40, 1, 'gaomei'); },
  boardwalk(D, s0, s1) { for (let s = s0 + 120; s < s1 - 60; s += 140) D.spr('boardwalk', s, D.lat(s, 1, 16), { flip: false, collide: false }); },
  zhenlan(D, s0, s1) { landmark(D, s0 + 260, -1, 'zhenlan', 3.2, 'zhenlan'); },
  parade_dajia(D, s0, s1) { sightSign(D, s0 + 20, 1, 'dajia'); parade(D, s0 + 300, 'mazu'); },
  sanyi(D, s0, s1) { landmark(D, s0 + 200, -1, 'sanyi', 3, 'sanyi'); rowOf(D, s0 + 240, s1, 90, 20, -1, 'sanyi', 3, 5, { flip: false }); },
  tung(D, s0, s1) { if (!D.p._tungsign) { D.p._tungsign = 1; sightSign(D, s0 + 30, 1, 'tung'); } rowOf(D, s0, s1, 16, 5, D.rnd() < 0.5 ? -1 : 1, 'tung', 3, 14); },
  hakkavillage(D, s0, s1) { rowOf(D, s0, s1, 110, 30, D.rnd() < 0.5 ? -1 : 1, 'hakkahouse', 8, 20, { flip: false }); },
  // ---------------- 南投 · 集集 ----------------
  jiji(D, s0, s1) { landmark(D, s0 + 220, -1, 'jijistation', 3.2, 'jiji'); D.spr('lamp2', s0 + 196, D.lat(s0 + 196, -1, 1)); D.spr('lamp2', s0 + 244, D.lat(s0 + 244, -1, 1)); },
  ontracks(D, s0, s1) { sightSign(D, s0 - 160, 1, 'ontracks'); D.spr('xinglight', s0 - 40, D.lat(s0 - 40, 1, 1), { flip: false }); D.spr('xinglight', s0 - 40, D.lat(s0 - 40, -1, 1), { flip: true }); D.spr('xinglight', s1 + 20, D.lat(s1 + 20, 1, 1), { flip: false }); },
  jijitrain(D, s0, s1) { for (let s = s0 + 140; s < s1 - 40; s += 240) D.spr('jijitrain', s, D.lat(s, -1, 5.5), { flip: false, collide: false }); D.rail(s0, s1, -1, 4.4, 'kerb'); },
  greentunnel(D, s0, s1) { sightSign(D, s0 + 30, 1, 'greentunnel'); every(s0 + 60, s1, 22, 4, D.rnd, (s) => { for (const sg of [-1, 1]) D.spr('camphor', s + (sg > 0 ? 11 : 0), D.lat(s, sg, 2.2), { collide: false }); }); },
  plum(D, s0) { sightSign(D, s0 + 60, 1, 'plum'); },
  snakekiln(D, s0, s1) { landmark(D, s0 + 220, 1, 'snakekiln', 6, 'snakekiln'); },
  checheng(D, s0, s1) { sightSign(D, s1 - 160, -1, 'checheng'); rowOf(D, s0 + 200, s1, 50, 12, -1, 'tinhouse', 6, 16); },
  lakeboats(D, s0, s1) { rowOf(D, s0, s1, 70, 20, 1, 'lakeboat', 20, 60, { collide: false }); },
  // ---------------- 台東 · 花東縱谷 ----------------
  duoliang(D, s0, s1) { landmark(D, s0 + 240, 1, 'duoliang', 14, 'duoliang'); },
  jinlun(D, s0, s1) { sightSign(D, s0 + 40, -1, 'jinlun'); },
  daylilies(D, s0, s1) { sightSign(D, s0 + 40, 1, 'daylilies'); rowOf(D, s0, s1, 90, 20, D.rnd() < 0.5 ? -1 : 1, 'walkers', 8, 24, { collide: false }); },
  sugarapple(D, s0) { sightSign(D, s0 + 60, -1, 'sugarapple'); },
  tiehua(D, s0, s1) { sightSign(D, s0 + 40, -1, 'tiehua'); for (let s = s0 + 120; s < s1 - 40; s += 40) D.spr('tiehua', s, D.lat(s, -1, 3), { y: 4.2, flip: false, collide: false }); },
  balloons(D, s0, s1) { sightSign(D, s0 + 40, 1, 'balloons'); every(s0, s1, 90, 30, D.rnd, (s) => D.spr('balloon', s, D.lat(s, D.rnd() < 0.5 ? -1 : 1, D.rnd.range(20, 80)), { y: D.rnd.range(14, 40), collide: false })); },
  brownave(D, s0, s1) { landmark(D, s0 + 300, -1, 'brownavetree', 10, 'brownave'); },
  chishang(D, s0) { sightSign(D, s0 + 400, 1, 'chishang'); },
  // ---------------- 恆春半島 ----------------
  mudan(D, s0, s1) { landmark(D, s0 + 320, -1, 'dam', 30, 'mudan', 200, { gap: 180 }); },
  shimen(D, s0, s1) { landmark(D, s0 + 200, 1, 'obelisk', 4, 'shimen', 120); },
  xuhai(D, s0, s1) { sightSign(D, s0 + 40, -1, 'xuhai'); rowOf(D, s0, s1, 110, 30, -1, 'walkers', 10, 40, { collide: false }); },
  gangzai(D, s0, s1) { sightSign(D, s0 + 40, 1, 'gangzai'); rowOf(D, s0, s1, 40, 10, 1, 'dune', 14, 40, { collide: false }); },
  manzhou(D, s0) { sightSign(D, s0 + 60, -1, 'manzhou'); },
  haikou(D, s0, s1) { sightSign(D, s0 + 40, 1, 'haikou'); rowOf(D, s0, s1, 40, 10, 1, 'dune', 14, 40, { collide: false }); },
  hengchunstreet(D, s0) { sightSign(D, s0 + 60, 1, 'hengchunstreet'); },
  longluan(D, s0) { sightSign(D, s0 + 60, 1, 'longluan'); },
  egrets(D, s0, s1) { rowOf(D, s0, s1, 50, 12, 1, 'egrets', 6, 40, { collide: false }); },
  // ---------------- 淡水 · 台北 ----------------
  danshui(D, s0, s1) { sightSign(D, s0 + 40, -1, 'danshui'); },
  fortsandomingo(D, s0, s1) { landmark(D, s0 + 220, -1, 'fort', 3.2, 'fortsandomingo'); },
  loversbridge(D, s0, s1) { landmark(D, s0 + 240, 1, 'loversbridge', 20, 'loversbridge'); },
  guandu(D, s0) { sightSign(D, s0 - 150, 1, 'guandu'); },
  shouka(D, s0, s1) { sightSign(D, s0 + 70, -1, 'shouka'); rowOf(D, s0 + 210, s0 + 260, 24, 4, -1, 'stonehouse', 3, 5, { flip: false }); },
  taipeimrt(D, s0) { sightSign(D, s0 + 80, -1, 'taipeimrt'); },
  ximending(D, s0) { sightSign(D, s0 + 80, 1, 'ximending'); },
  taipei101(D, s0, s1) { sightSign(D, s0 + 20, 1, 'taipei101'); D.spr('taipei', s0 + 200, D.lat(s0 + 200, 1, 34), { flip: false, collide: false, landmark: true }); },
  // ---------------- 北海岸 ----------------
  kites(D, s0, s1) { sightSign(D, s0 + 40, 1, 'kites'); every(s0, s1, 60, 20, D.rnd, (s) => D.spr('kite', s, D.lat(s, 1, D.rnd.range(6, 30)), { y: D.rnd.range(6, 16), collide: false })); },
  fuguijiao(D, s0, s1) { landmark(D, s0 + 240, 1, 'fuguijiao', 18, 'fuguijiao'); },
  jinshan(D, s0) { sightSign(D, s0 + 60, -1, 'jinshan'); },
  yehliurocks(D, s0, s1) { sightSign(D, s0 + 40, 1, 'yehliu'); rowOf(D, s0, s1, 50, 12, 1, 'yehliurocks', 10, 30, { collide: false }); },
  queenhead(D, s0) { const s = s0 + 230; sightSign(D, s0 + 50, 1, 'queenhead'); D.gap(s - 60, s + 6, 1); D.spr('queenhead', s, D.lat(s, 1, 7), { flip: false, collide: false, landmark: true, scale: 1.7 }); rowOf(D, s0, s0 + 200, 40, 10, 1, 'yehliurocks', 10, 24, { collide: false }); },
  // ---------------- 日月潭 ----------------
  ropeway(D, s0, s1) { sightSign(D, s0 + 40, -1, 'ropeway'); for (let s = s0 + 100; s < s1 - 40; s += 50) D.spr('gondola', s, D.lat(s, -1, D.rnd.range(2, 20)), { y: 12 + D.rnd.range(0, 6), collide: false }); },
  wenwu(D, s0, s1) { landmark(D, s0 + 240, -1, 'wenwu', 6, 'wenwu'); },
  itashao(D, s0) { sightSign(D, s0 + 60, -1, 'itashao'); },
  xiangshan(D, s0) { sightSign(D, s0 + 60, -1, 'xiangshan'); },
  shuishe(D, s0) { const s = s0 + 220; sightSign(D, s0 + 30, 1, 'shuishe'); D.spr('shuishe', s, D.lat(s, 1, 6), { flip: false, collide: false }); },
  // ---------------- 清境 · 合歡山 ----------------
  cabbages(D, s0, s1) { if (!D.p._cabsign && !(D.sec && D.sec.diverge)) { D.p._cabsign = 1; sightSign(D, s0 + 40, -1, 'cabbages'); } rowOf(D, s0, s1, 100, 30, -1, 'farmhouse', 14, 30); },
  chalet(D, s0, s1) { if (!D.p._chaletsign) { D.p._chaletsign = 1; sightSign(D, s0 + 40, -1, 'cingjing'); } rowOf(D, s0, s1, 70, 20, -1, 'chalet', 4, 16, { flip: false }); },
  sheep(D, s0, s1) { if (!D.p._sheepsign) { D.p._sheepsign = 1; sightSign(D, s0 + 40, 1, 'sheep'); } rowOf(D, s0, s1, 24, 6, D.rnd() < 0.5 ? -1 : 1, 'sheep', 4, 30, { collide: false }); },
  hemlock(D, s0, s1) { if (!D.p._hehsign) { D.p._hehsign = 1; sightSign(D, s0 + 40, -1, 'hehuan'); } rowOf(D, s0, s1, 18, 5, D.rnd() < 0.5 ? -1 : 1, 'hemlock', 3, 16); },
  wuling(D, s0) { const s = s0 + 220; sightSign(D, s0 + 50, 1, 'wuling'); D.spr('wuling', s, D.lat(s, 1, 4), { flip: false }); rowOf(D, s - 40, s + 40, 10, 3, 1, 'walkers', 7, 12, { collide: false }); },
  // ---------------- 東海岸 ----------------
  taitunglandmark(D, s0, s1) { landmark(D, s0 + 200, 1, 'taitunglandmark', 10, 'taitunglandmark', 140); },
  xiaoyeliu(D, s0, s1) { sightSign(D, s0 + 40, 1, 'xiaoyeliu'); rowOf(D, s0, s1, 40, 10, 1, 'yehliurocks', 10, 26, { collide: false }); },
  dulan(D, s0) { sightSign(D, s0 + 60, -1, 'dulan'); },
  amis(D, s0, s1) { sightSign(D, s0 + 240, -1, 'amis'); rowOf(D, s0 + 260, s1, 60, 15, -1, 'totem', 2, 5); },
  jinzun(D, s0) { sightSign(D, s0 + 60, 1, 'jinzun'); D.spr('surfboards', s0 + 110, D.lat(s0 + 110, 1, 1.6), { flip: false, collide: false }); },
  chenggong(D, s0) { sightSign(D, s0 + 60, 1, 'chenggong'); },
  sanxiantai(D, s0) { const s = s0 + 300; sightSign(D, s0 + 190, 1, 'sanxiantai'); D.spr('sanxiantai', s, D.lat(s, 1, 16), { flip: false, collide: false }); },
  // ---------------- 花蓮 · 太魯閣 ----------------
  qixingtan(D, s0) { sightSign(D, s0 + 60, 1, 'qixingtan'); },
  qingshui(D, s0) { sightSign(D, s0 + 60, 1, 'qingshui'); },
  tarokogate(D, s0, s1) { sightSign(D, s0 + 30, -1, 'tarokogate'); overRoad(D, 'tarokogate', s0 + 200, 0); },
  truku(D, s0) { sightSign(D, s0 + 300, -1, 'truku'); },
  marble(D, s0, s1, sec) { if (sec.L === 'gorge') D.rail(s0, s1, -1, 1.2, 'marble'); if (sec.R === 'gorge') D.rail(s0, s1, 1, 0.8, 'guard'); },
  swallowgrotto(D, s0) { sightSign(D, s0 + 60, 1, 'swallowgrotto'); },
  // the shrine stands across the river on the far cliff, seen the whole way up to the finish
  changchun(D, s0) { sightSign(D, s0 + 50, -1, 'changchun'); landmark(D, s0 + 230, 1, 'changchun', 30, null, 0, { gap: 200, y: -9 }); },
  // ---------------- 蘇花 · 宜蘭 ----------------
  nanfangao(D, s0) { sightSign(D, s0 + 60, 1, 'nanfangao'); },
  coldspring(D, s0) { sightSign(D, s0 + 60, -1, 'coldspring'); },
  scallions(D, s0) { sightSign(D, s0 + 60, 1, 'scallions'); },
  jiaoxi(D, s0) { sightSign(D, s0 + 60, -1, 'jiaoxi'); },
  turtleisland(D, s0) { sightSign(D, s0 + 300, 1, 'turtleisland'); },
  lanyang(D, s0) { landmark(D, s0 + 220, 1, 'lanyang', 10, 'lanyang', 190, { gap: 200 }); },
  // ---------------- 恆春半島南端 ----------------
  ropebridge(D, s0, s1) { landmark(D, s0 + 150, 1, 'ropebridge', 14, 'ropebridge', 120); },
  jialeshui(D, s0, s1) { landmark(D, s0 + 260, 1, 'jialeshui', 12, 'jialeshui'); },
  fengchuisha(D, s0, s1) { sightSign(D, s0 + 40, 1, 'fengchuisha'); rowOf(D, s0, s1, 40, 10, 1, 'dune', 8, 30, { collide: false }); },
  hawks(D, s0, s1) { every(s0, s1, 70, 20, D.rnd, (s) => D.spr('hawk', s, D.lat(s, 1, D.rnd.range(4, 30)), { y: D.rnd.range(8, 20), collide: false })); },
  grassland(D, s0) { sightSign(D, s0 + 60, 1, 'grassland'); },
  sheding(D, s0) { sightSign(D, s0 + 40, -1, 'sheding'); },
  monkeys(D, s0, s1) { rowOf(D, s0, s1, 60, 15, D.rnd() < 0.5 ? -1 : 1, 'monkeys', 1.5, 4, { collide: false }); },
  shadao(D, s0, s1) { landmark(D, s0 + 200, 1, 'shadao', 6, 'shadao', 140); },
  wanlitong(D, s0) { sightSign(D, s0 + 60, -1, 'wanlitong'); },
  hongchaikeng(D, s0) { sightSign(D, s0 + 60, 1, 'hongchaikeng'); },
  flyrock(D, s0) { const s = s0 + 250; D.spr('flyrock', s, D.lat(s, 1, 14), { flip: false, collide: false }); },
  nanwan(D, s0) { sightSign(D, s0 + 60, 1, 'nanwan'); },
  xiaowan(D, s0) { sightSign(D, s0 + 60, 1, 'xiaowan'); },
  bananabay(D, s0) { sightSign(D, s0 + 60, 1, 'bananabay'); },
  jetski(D, s0, s1) { rowOf(D, s0, s1, 60, 15, 1, 'jetski', 30, 70, { collide: false }); },
  frogrock(D, s0, s1) { const s = s0 + (s1 - s0) * 0.5; D.spr('frogrock', s, D.lat(s, 1, 14), { flip: false, collide: false }); },
});
// 關渡大橋: the red steel arch over the river; added to the bridge handler
{
  const base = TAGS._bridge;
  TAGS._bridge = function (D, s0, s1, sec) {
    base(D, s0, s1, sec);
    if (sec.bridge === 'arch') {
      const p = D.p, sm = (s0 + s1) / 2, H = 26;
      for (let k = 0; k <= 12; k++) { const t = k / 12, sa = s0 + (s1 - s0) * t, ia = Math.round(sa / DS); const y = 1.1 + Math.sin(t * Math.PI) * H; for (const xx of [p.outerR(ia) + 0.5, p.outerL(ia) - 0.5]) { if (k < 12) { const sb = s0 + (s1 - s0) * (k + 1) / 12, yb = 1.1 + Math.sin(((k + 1) / 12) * Math.PI) * H; for (const h of [0, 1]) D.face('r_girder', [sa, xx, y + 0.8], [sb, xx, yb + 0.8], [sb, xx, yb - 0.8], [sa, xx, y - 0.8], { landmark: true, lit: xx < 0 ? 0.7 : 1 }); } if (k % 2 === 0 && k > 0 && k < 12) D.wire([{ s: sa, x: xx, y }, { s: sa, x: xx, y: 1.1 }]); } }
    }
  };
}
