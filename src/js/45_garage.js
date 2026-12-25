// ===================== the workshop's books: money, parts, paint, plates; the stamp book =====================
const PARTS = [
  { id: 'eng', name: '引擎', what: '加速、極速', cost: [4000, 9000, 18000], lv: ['原廠', '鍛造凸輪', '擴缸', '街道傳說'] },
  { id: 'tyre', name: '輪胎', what: '抓地力', cost: [3500, 8000, 16000], lv: ['原廠', '熱熔胎', '半熱熔', '全熱熔'] },
  { id: 'susp', name: '避震', what: '轉向反應', cost: [3000, 7000, 14000], lv: ['原廠', '短彈簧', '高低軟硬', '賽道阻尼'] },
  { id: 'brk', name: '煞車', what: '煞車力', cost: [2500, 6000, 12000], lv: ['原廠', '競技來令', '四活塞', '六活塞碟盤'] },
  { id: 'nos', name: '氮氣', what: '每場可用次數', cost: [5000, 10000, 20000], lv: ['沒裝', '1 瓶', '2 瓶', '3 瓶'] },
];
const PAINTS = [0xd8141c, 0xf2701a, 0xf2c21a, 0x8ac83a, 0x1e7a4a, 0x18a0a8, 0x2a78d8, 0x1a46b0, 0x4a2ab0, 0xc83ab0, 0xf28ab0, 0xf2f2ee, 0xc8ccd2, 0x6a7078, 0x18181c, 0xd8b874, 0x7a4a2a, 0x7a1424];
const PAINT_COST = 600, NEONS = [0, 0xff3aa8, 0x3af0ff, 0x7aff5a, 0xffc83a, 0x8a5aff], NEON_COST = 3000;
const PLATE0 = { rosso: 'KT-0520', vespa: 'BEE-88', argento: 'AG-1962', ballena: 'WHALE-1', bamboo: 'ZU-3388', blanco: 'WAVE-07', adler: 'PO-0110', raiden: 'Z-93', arancia: 'DOU-168', oro: '囍-999' };
const GARAGE = {
  d: null,
  load() { const d = SAVE.load('garage', null) || {}; GARAGE.d = Object.assign({ money: 3000, total: 0, cars: {}, paints: [], neons: [0], runs: 0 }, d); return GARAGE.d; },
  save() { SAVE.save('garage', GARAGE.d); },
  car(id) { const c = GARAGE.d.cars; return c[id] || (c[id] = { p: {} }); },
  look(id) { if (!GARAGE.d) GARAGE.load(); const g = GARAGE.car(id), c = carById(id); return { c1: g.c1 == null ? c.color : g.c1, c2: g.c2 == null ? c.color2 : g.c2, plate: g.plate || PLATE0[id] || '', neon: g.neon || 0 }; },
  lv(id, part) { return GARAGE.car(id).p[part] || 0; },
  earn(n) { n = Math.round(n); GARAGE.d.money += n; GARAGE.d.total += n; },
  pay(n) { if (GARAGE.d.money < n) return false; GARAGE.d.money -= n; return true; },
  // the car as it stands: its own numbers with the parts bolted on (online everyone drives stock)
  spec(i) {
    const b = CARS[i], stock = NET.on && NET.phase === 'race'; if (stock || G.mode !== 'play') return b; const L = (p) => GARAGE.lv(b.id, p);
    return Object.assign({}, b, { top: b.top * (1 + 0.028 * L('eng')), acc: Math.min(1.25, b.acc + 0.075 * L('eng')), grip: Math.min(1.25, b.grip + 0.075 * L('tyre')), steer: Math.min(1.25, b.steer + 0.07 * L('susp')) });
  },
  brakeK(i) { return NET.on && NET.phase === 'race' || G.mode !== 'play' ? 1 : 1 + 0.22 * GARAGE.lv(CARS[i].id, 'brk'); },
};
// ---------- the purse of one run ----------
const PURSE = { n: 0, why: {}, chain: 0, chainT: 0, miss: 0, best: 0, passed: 0, stamps: 0, driftT: 0, driftBest: 0, top: 0 };
function purseReset() { Object.assign(PURSE, { n: 0, why: {}, chain: 0, chainT: 0, miss: 0, best: 0, passed: 0, stamps: 0, driftT: 0, driftBest: 0, top: 0 }); HUD.money = GARAGE.d ? GARAGE.d.money : 0; HUD.moneyShown = HUD.money; }
function purse(n, why) { if (G.mode !== 'play') return; PURSE.n += n; PURSE.why[why] = (PURSE.why[why] || 0) + n; HUD.money += n; }
function purseUpdate(dt) {
  if (G.mode !== 'play' || RACE.state !== 'run') return; PURSE.top = Math.max(PURSE.top, kmh(PC.v)); if (PURSE.chainT > 0) { PURSE.chainT -= dt; if (PURSE.chainT <= 0) PURSE.chain = 0; }
  if (PC.drift && PC.v > 18 && !PC.crash) PURSE.driftT += dt; else { if (PURSE.driftT > 1.1) { const n = Math.round(PURSE.driftT * 12) * 10; purse(n, '甩尾'); hudPop('甩尾 ' + PURSE.driftT.toFixed(1) + ' 秒 +' + n, '#8ae8ff'); PURSE.driftBest = Math.max(PURSE.driftBest, PURSE.driftT); if (PURSE.driftBest > 5) stampSpecial('drift'); } PURSE.driftT = 0; }
  if (kmh(PC.v) > 300) stampSpecial('v300');
}
// a car passed closely: the closer and the more in a row, the more it pays
function purseMiss(close) { if (!close) return; PURSE.chain++; PURSE.chainT = 3.2; PURSE.miss++; PURSE.best = Math.max(PURSE.best, PURSE.chain); const n = 30 * Math.min(8, PURSE.chain); purse(n, '貼身超車'); hudPop((PURSE.chain > 1 ? '連續 ' + PURSE.chain + ' 台 +' : '貼身超車 +') + n, PURSE.chain > 3 ? '#ff9a5a' : '#ffe060'); if (PURSE.chain >= 8) stampSpecial('chain'); }
// ---------- the stamp book: every sight on the island has its rubber stamp, taken by driving past ----------
const STAMP_SKIP = new Set(['underpass', 'tunnel', 'ontracks', 'lrtxing', 'dongyuan', 'anping', 'dulan', 'chenggong']);
const STAMP_ART = { shouka: 'stonehouse', guandu: 'harborbridge', lrt: 't_tram', tower85: 'sky85', cijin: 'ferry', cijinlight: 'cijinlight', rainbow: 'rainbowchurch', windmills: 'windmill', okgoat: 'farmhouse', tomato: 'netrow', pineapples: 'farmhouse', chikan: 'chikan', xigang: 'palanquin', budai: 'fishboat', lukang: 'lukangtemple', chickenrice: 'stall', xingang: 'palanquin', teafarm: 'stonehouse', alitrain: 'alitrain', donggang: 'kingboat', linbian: 'waxstall', hakka: 'hakkahouse', gaomei: 'boardwalk', dajia: 'palanquin', tung: 'tung', jiji: 'jijistation', greentunnel: 'camphor', plum: 'mango', checheng: 'tinhouse', jinlun: 'totem', daylilies: 'flowers', sugarapple: 'mangostall', tiehua: 'tiehua', balloons: 'balloon', brownave: 'brownavetree', chishang: 'egrets', mudan: 'dam', shimen: 'obelisk', xuhai: 'dune', gangzai: 'dune', manzhou: 'totem', haikou: 'dune', hengchunstreet: 'oldgate', longluan: 'egrets', danshui: 'ferry', fortsandomingo: 'fort', taipeimrt: 't_tower', ximending: 'neon', taipei101: 'taipei', kites: 'kite', jinshan: 'hill', yehliu: 'yehliurocks', ropeway: 'gondola', itashao: 'lakeboat', xiangshan: 'pavilion', shuishe: 'shuishe', cabbages: 'farmhouse', cingjing: 'chalet', sheep: 'sheep', hehuan: 'hemlock', dulan: 'totem', amis: 'totem', jinzun: 'surfboards', chenggong: 'fishboat', xiaoyeliu: 'yehliurocks', qixingtan: 'searock', qingshui: 'searock', truku: 'totem', swallowgrotto: 'searock', nanfangao: 'fishboat', coldspring: 'fountain', scallions: 'farmhouse', jiaoxi: 'fountain', turtleisland: 'searock', fengchuisha: 'dune', grassland: 'sheep', sheding: 'monkeys', wanlitong: 'coral', hongchaikeng: 'coral', nanwan: 'umbrella', xiaowan: 'umbrella', bananabay: 'banana', liuqiu: 'coral', mango: 'mangostall', kenting: 'kentingarch', kentingpark: 'kentingarch', hengchun: 'oldgate', eluanbi: 'lighthouse', aquarium: 'aquarium', houbihu: 'fishboat', maobitou: 'catrock', donglong: 'templegate', sandimen: 'tribalgate', fangliao: 'station', dawu: 'betel', guanshan: 'pavilion', baisha: 'umbrella', longpan: 'dune', gaoping: 'pylon', wanluan: 'stall', fuan: 'bigtemple', sichongxi: 'fountain', chuhuo: 'shrine', dapeng: 'dppylon', wangye: 'bigtemple' };
const SPECIAL = [['goal', '第一次完走'], ['clean', '一次都沒撞'], ['chain', '連續貼身超八台'], ['drift', '一口氣甩五秒'], ['v300', '時速破三百'], ['kt', '開到墾丁'], ['night', '夜衝完走'], ['rain', '冒雨完走'], ['first', '贏過所有對手'], ['mt', '手排完走'], ['rogue', '環島挑戰完走'], ['all10', '十個終點全到'], ['tuned', '一台車改到滿'], ['rich', '賺滿十萬']];
const STAMPS = { list: null, got: null,
  init() { if (STAMPS.list) return; const seen = new Set(); STAMPS.list = SIGHTS.filter(([id]) => !STAMP_SKIP.has(id) && !seen.has(id) && seen.add(id)).map(([id, zh, en]) => ({ id, zh, en })); STAMPS.got = SAVE.load('stamps', {}); },
  count() { STAMPS.init(); return STAMPS.list.filter((q) => STAMPS.got[q.id]).length; },
};
const STAMPC = {};
// the mark itself: the sight in one ink, a double ring, its name round the foot
function stampImg(id, ink, big) {
  const k = id + ink + (big ? 'b' : ''); if (STAMPC[k]) return STAMPC[k]; const N = big ? 104 : 52, c = canvas(N, N), g = c.getContext('2d'), col = ink || '#b8301e', sp = SPECIAL.find((q) => 'x_' + q[0] === id); g.imageSmoothingEnabled = true;
  g.strokeStyle = col; g.lineWidth = N * 0.045; g.beginPath(); g.arc(N / 2, N / 2, N * 0.46, 0, TAU); g.stroke(); g.lineWidth = N * 0.018; g.beginPath(); g.arc(N / 2, N / 2, N * 0.405, 0, TAU); g.stroke();
  if (sp) { g.fillStyle = col; g.font = '900 ' + Math.round(N * 0.24) + 'px ' + SIGN_FONT; g.textAlign = 'center'; g.textBaseline = 'middle'; const t = sp[1].slice(0, 6), a = t.slice(0, Math.ceil(t.length / 2)), b = t.slice(Math.ceil(t.length / 2)); g.fillText(a, N / 2, N * 0.38, N * 0.72); g.fillText(b, N / 2, N * 0.63, N * 0.72); }
  else {
    const nm = STAMP_ART[id] || id, S = SPR[nm] || SPR[(VARS[nm] || [])[0]], Z = STAMPS.list && STAMPS.list.find((q) => q.id === id);
    if (S && GLX.img && GLX.img.page[S.pg]) { const t = canvas(N, N), q = t.getContext('2d', { willReadFrequently: true }), m = Math.min(N * 0.64 / S.w, N * 0.44 / S.h), w = S.w * m, h = S.h * m; q.imageSmoothingEnabled = true; q.imageSmoothingQuality = 'high'; q.drawImage(GLX.img.page[S.pg], S.x, S.y, S.w, S.h, (N - w) / 2, N * 0.60 - h, w, h); const D = q.getImageData(0, 0, N, N), d = D.data, R = parseInt(col.slice(1), 16), B = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5]; for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const i = (y * N + x) * 4, a = d[i + 3], l = (d[i] * 0.3 + d[i + 1] * 0.59 + d[i + 2] * 0.11) / 255, on = a > 90 && l < 0.34 + (B[(y & 3) * 4 + (x & 3)] / 16) * 0.42; d[i] = R >> 16; d[i + 1] = (R >> 8) & 255; d[i + 2] = R & 255; d[i + 3] = on ? 235 : a > 90 ? 26 : 0; } q.putImageData(D, 0, 0); g.drawImage(t, 0, 0); }
    if (Z) { g.fillStyle = col; const s = Z.zh.split('・')[0]; g.font = '900 ' + Math.round(N * 0.135) + 'px ' + SIGN_FONT; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(s, N / 2, N * 0.72, N * 0.66); }
  }
  // the ink never takes evenly
  g.globalCompositeOperation = 'destination-out'; const r = mulberry(strSeed(id)); for (let i = 0; i < N * N / 26; i++) { g.globalAlpha = 0.2 + r() * 0.6; g.fillRect(r() * N, r() * N, 1 + r() * (big ? 2 : 1), 1); } g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
  return (STAMPC[k] = c);
}
function stampUpdate() {
  if (G.mode !== 'play' || RACE.state !== 'run') return; const L = PC.piece.sights; if (!L) return;
  for (const q of L) if (!q.done && PC.s > q.s && PC.s < q.s + 60) { q.done = true; STAMPS.init(); const Z = STAMPS.list.find((z) => z.id === q.id); if (!Z || STAMPS.got[q.id]) continue; STAMPS.got[q.id] = 1; SAVE.save('stamps', STAMPS.got); PURSE.stamps++; purse(150, '紀念章'); HUD.stamp = { t: 0, img: stampImg(q.id), name: Z.zh, n: STAMPS.count(), of: STAMPS.list.length, pay: 150 }; sfxStamp(); }
}
function stampSpecial(id) { STAMPS.init(); if (NET.on && id !== 'v300') return; const k = 'x_' + id; if (STAMPS.got[k]) return; STAMPS.got[k] = 1; SAVE.save('stamps', STAMPS.got); const q = SPECIAL.find((z) => z[0] === id); purse(500, '特別章'); HUD.stamp = { t: 0, img: stampImg(k, '#1a4a9a'), name: q[1], n: SPECIAL.filter((z) => STAMPS.got['x_' + z[0]]).length, of: SPECIAL.length, pay: 500 }; sfxStamp(); }
// ---------- where to: the navigator ----------
const NAV = { goal: 's5j',
  reaches(id, goal) { return id === goal || (STAGES[id].children || []).some((c) => NAV.reaches(c, goal)) || !!(STAGES[id].next && NAV.reaches(STAGES[id].next, goal)); },
  turn(p) { if (!NAV.goal || !p.children.length || ROGUE.on || NET.on) return null; const l = NAV.reaches(p.children[0].id, NAV.goal), r = NAV.reaches(p.children[1].id, NAV.goal); return l && !r ? 'L' : r && !l ? 'R' : l && r ? (NAV.pref && NAV.pref.includes(p.children[1].id) ? 'R' : 'L') : null; },
};
