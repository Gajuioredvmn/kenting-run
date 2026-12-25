// ===================== the others on the road: rival cars that race you from stage to stage =====================
// Three set off with you.  They brake for the same bends, dodge the same traffic, and take the fork they like; whoever goes
// the other way is out of your race, and somebody new is waiting past the next checkpoint.
const RIVAL_SAY = { rosso: ['阿凱', '跟得上就跟！'], vespa: ['杰森', '聽到引擎聲了沒？'], argento: ['王伯伯', '少年仔，慢慢來比較快。'], ballena: ['大熊', '大台的要過，讓一下！'], bamboo: ['小安', '過彎見真章。'], blanco: ['浪仔', '輸的請吃烤魷魚！'], adler: ['林警官', '放心，今天我休假。'], raiden: ['Z-93', '計算完畢：你會輸。'], arancia: ['Sofia', '豆豆說你太慢了。'], oro: ['新郎', '吉時快到了，借過！'] };
const RIVALS = { on: false, list: [], met: new Set(), want: 3,
  reset() {
    RIVALS.list.length = 0; RIVALS.met.clear(); RIVALS.on = G.mode === 'play' && !ROGUE.on && !NET.on && SET.rivals !== false; if (!RIVALS.on) return;
    const pool = CARS.map((c, i) => i).filter((i) => i !== RACE.carIdx && ATLAS.cars[CARS[i].id]); for (let k = 0; k < RIVALS.want && pool.length; k++) RIVALS.add(pool.splice(Math.floor(Math.random() * pool.length), 1)[0], PC.piece, PC.s + 9 + k * 7, k);
  },
  add(i, p, s, k, v) { const c = CARS[i], hw = p.hw(s), n = Math.max(1, Math.round(2 * hw / LANE)), x = -hw + LANE * ((k % n) + 0.5); carArt(c.id); RIVALS.list.push({ i, id: c.id, spec: c, name: RIVAL_SAY[c.id][0], p, s, x, xT: x, v: v || 0, yaw: 0, skill: 0.775 + 0.035 * k + 0.008 * (RACE.stageNo || 1), ahead: true, brake: 0, bump: 0, think: 0 }); },
  gap(r) { const me = PC.piece; if (r.p === me) return r.s - PC.s; if (me.children.includes(r.p) || me.next === r.p) return me.L - PC.s + r.s; if (r.p.children.includes(me) || r.p.next === me) return -(PC.s + r.p.L - r.s); return null; },
  rank() { let a = 0, n = 1; for (const r of RIVALS.list) { const g = RIVALS.gap(r); if (g == null) continue; n++; if (g > 0) a++; } return n > 1 ? [a + 1, n] : null; },
  update(dt) {
    if (!RIVALS.on || !RIVALS.list.length) return; const run = RACE.state === 'run' || RACE.state === 'goal' || RACE.state === 'timeup';
    for (let q = RIVALS.list.length - 1; q >= 0; q--) {
      const r = RIVALS.list[q]; if (!run) continue; const g = RIVALS.gap(r); if (g == null || g < -420) { RIVALS.list.splice(q, 1); if (g == null) hudMsg(r.name, '走另一條路去了', '#8ad0ff', 1.6, false); continue; }
      // a leash, not a rope: far ahead they ease off a little, far behind they find a little more
      const rub = g > 220 ? 0.50 : g > 120 ? 0.64 : g > 50 ? 0.80 : g > 15 ? 0.92 : g < -260 ? 1.05 : 1, p = r.p, sp = r.spec; let vT = sp.top / 3.6 * r.skill * rub, kMax = 0;
      for (let d = 0; d < 30 + r.v * 1.9; d += 12) { const s = r.s + d; if (s > p.L) break; const k = Math.abs(p.curv(s)), vh = holdSpeed(sp, k) * (0.90 + 0.10 * r.skill), a = d / (WORLD_K * 1.0); kMax = Math.max(kMax, k); vT = Math.min(vT, Math.sqrt(vh * vh + 2 * 15 * a)); }
      // pick a way through
      r.think -= dt; const hw = p.hw(r.s), n = Math.max(1, Math.round(2 * hw / LANE)); if (r.think <= 0) { r.think = 0.25 + Math.random() * 0.2; let best = r.xT, bs = -1e9; for (let k = 0; k < n; k++) { const x = -hw + LANE * (k + 0.5); let room = 130; for (const o of TRAFFIC.list) if (o.p === p && !o.train && o.s > r.s - 4 && Math.abs(o.x - x) < (o.wid + 1.9) / 2 + 0.25) room = Math.min(room, o.s - o.len / 2 - r.s - (o.v - 0) * 0.4); for (const h of HAZ.list) if (h.p === p && h.s > r.s && Math.abs(h.x - x) < 2) room = Math.min(room, h.s - r.s - 4); if (PC.piece === p && PC.s > r.s - 5 && Math.abs(PC.x - x) < 2.3) room = Math.min(room, Math.max(8, PC.s - r.s) + 24); for (const o of RIVALS.list) if (o !== r && o.p === p && o.s > r.s - 5 && Math.abs(o.x - x) < 2.1) room = Math.min(room, Math.max(6, o.s - r.s) + 16); const sc = room - Math.abs(x - r.x) * 5; if (sc > bs) { bs = sc; best = x; } } r.xT = best; r.room = bs; }
      if (r.room < 24) vT = Math.min(vT, 24);
      const ac = (5.5 + 5 * sp.acc) * (1 - (r.v / (sp.top / 3.6)) ** 2 * 0.8); const v0 = r.v; r.v = r.v < vT ? Math.min(vT, r.v + ac * dt) : Math.max(vT, r.v - 24 * dt); r.brake = lerp(r.brake, r.v < v0 - 0.05 ? 1 : 0, clamp(dt * 8, 0, 1));
      const dx = clamp(r.xT - r.x, -1, 1) * Math.min(6.5, 1 + r.v * 0.16), vx = r.bump ? r.bump : dx; r.bump *= Math.max(0, 1 - dt * 5); if (Math.abs(r.bump) < 0.3) r.bump = 0; r.x = clamp(r.x + vx * dt, -hw + 0.95, hw + Math.max(0, p.shoulder(r.s) - 0.9)); r.yaw = lerp(r.yaw, vx * 1.6 + clamp(p.curv(r.s) * r.v * r.v * 0.42, -16, 16), clamp(dt * 5, 0, 1)); r.s += r.v * dt * WORLD_K;
      while (r.s > r.p.L) { const P = r.p; let c = P.next; if (P.children.length) { c = PC.piece !== P && P.children.includes(PC.piece) ? PC.piece : P.children[NAV.turn(P) === 'R' ? (Math.random() < 0.78 ? 1 : 0) : NAV.turn(P) === 'L' ? (Math.random() < 0.78 ? 0 : 1) : Math.random() < 0.5 ? 0 : 1]; const off = P.forkOff[P.children.indexOf(c)]; r.x = clamp(r.x - off, -c.hw(0) + 1, c.hw(0) - 1); r.xT = r.x; } if (!c) { r.s = P.L; r.v = 0; break; } r.s -= P.L; r.p = c; }
      // meeting the player
      const d = RIVALS.gap(r); if (d == null) continue;
      if (r.p === PC.piece && !PC.crash && Math.abs(r.s - PC.s) < 4.3 && Math.abs(r.x - PC.x) < 1.85) { const sd = Math.sign(r.x - PC.x || 1), ds = r.s - PC.s; if (Math.abs(r.x - PC.x) > 1.0) { r.bump = sd * 5; PC.vx = -sd * 3.6; PC.v *= 0.985; if (!r.hitT) { sfxScrape(); shake(0.16); fxScrape(sd); } } else if (ds > 0) { PC.v = Math.min(PC.v, r.v) - 1.5; r.v += 3; if (!r.hitT) { sfxClang(0.6); shake(0.35); fxHit(0, 0.5); } } else { r.v = Math.min(r.v, PC.v) - 2; PC.v += 1.5; if (!r.hitT) { sfxClang(0.5); shake(0.3); } } r.hitT = 0.5; } if (r.hitT) r.hitT = Math.max(0, r.hitT - dt);
      const ah = d > 0; if (ah !== r.ahead && Math.abs(d) < 60 && RACE.elapsed > 2.5) { if (!ah) { purse(200, '超過對手'); hudPop('超過 ' + r.name + ' +200', '#8affb0'); sfxPass(1, clamp((r.x - PC.x) / 4, -1, 1)); } else { hudPop('被 ' + r.name + ' 超過', '#ff9aa8'); sfxPass(0.8, clamp((r.x - PC.x) / 4, -1, 1)); } } r.ahead = ah;
      if (ah && d < 55 && RACE.elapsed > 6 && !RIVALS.met.has(r.id) && !HUD.msgs.length && !HUD.fork) { RIVALS.met.add(r.id); hudMsg(r.name + '　' + r.spec.name, '「' + RIVAL_SAY[r.id][1] + '」', '#7ae0ff', 2.6, false); }
    }
  },
  // past a checkpoint: somebody new joins if the road has emptied
  refill() { if (!RIVALS.on) return; const near = RIVALS.list.filter((r) => { const g = RIVALS.gap(r); return g != null && g > -160; }).length, used = new Set(RIVALS.list.map((r) => r.i)); if (near >= 2) return; const pool = CARS.map((c, i) => i).filter((i) => i !== RACE.carIdx && !used.has(i) && (CARART[CARS[i].id] && CARART[CARS[i].id].race || CARART_N() < 6)); if (pool.length) RIVALS.add(pool[Math.floor(Math.random() * pool.length)], PC.piece, PC.s + 55, Math.floor(Math.random() * 3), PC.v * 0.86); },
};
const CARART_N = () => Object.values(CARART).filter((a) => a.race).length;
function drawRacer(r) { const v = drawOther(r.id, null, r.p, r.s, r.x, { yaw: r.yaw, brake: r.brake, pose: r.ahead ? 'idle' : 'wave', ph: Math.floor(G.t * 8 + r.i) % 3, hop: r.v > 4 ? Math.sin(G.t * 30 + r.i) * 0.5 : 0, spin: r.v }); r.tag = v ? { x: v.x, y: v.y - 1.62 * v.k, k: v.k } : null; }
function drawRivalTags() { for (const r of RIVALS.list) { const t = r.tag; r.tag = null; if (!t || t.k < 6 || G.mode !== 'play') continue; const c = pxText(r.name, 1, '#ffffff', '#1a3a8a'); blit(c, t.x, t.y - 20, 'c', clamp((t.k - 6) / 6, 0, 1)); vctx.fillStyle = '#ffd23a'; for (let i = 0; i < 4; i++) vctx.fillRect(Math.round(t.x) - 3 + i, Math.round(t.y) - 3 + i, 7 - i * 2, 1); } }
