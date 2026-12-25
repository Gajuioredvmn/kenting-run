// ===================== 廟會: a procession walking the road — the palanquin, the troupes, the banners, the drums =====================
// Registered on a piece by its stage's tag; when the player comes within reach it walks out onto the road, two lanes wide at
// the most, always leaving a lane free. It moves at walking pace in the direction of travel. Hitting any of it is like hitting
// a 三寶: one spin, the speed gone. Traffic queues up behind it like anyone would.
const PARADE = { v: 1.3 };
function paradeUpdate(dt) {
  const p = PC.piece; if (!p || !p.parades) return;
  for (const q of p.parades) {
    if (q.done || q.s - PC.s > 420 || q.s < PC.s - 40) continue;
    q.done = true;
    const i = Math.round(q.s / DS), hw = p.hw(q.s), lanes = Math.max(1, Math.round((2 * hw) / LANE));
    // the lanes it takes: the two on the left when there are three or more, one when there are two
    const take = lanes >= 3 ? 2 : 1, xc = -hw + (LANE * take) / 2, spread = (LANE * take) / 2 - 0.9;
    const col = q.kind === 'wangye'
      ? [['marchers', -0.6, 0], ['marchers', 0.6, 4], ['drumcart', 0, 9], ['marchers', -0.5, 14], ['kingboat', 0, 22], ['marchers', 0.6, 30], ['marchers', -0.6, 34], ['crackersmoke', 0.3, 36], ['marchers', 0, 40]]
      : [['marchers', -0.6, 0], ['marchers', 0.6, 3], ['crackersmoke', -0.3, 5], ['drumcart', 0, 9], ['marchers', -0.5, 14], ['marchers', 0.5, 17], ['palanquin', 0, 24], ['marchers', -0.6, 30], ['marchers', 0.6, 33], ['crackersmoke', 0.2, 36], ['marchers', 0, 40]];
    for (const [name, lx, ds] of col) HAZ.list.push({ p, s: q.s + ds, x: xc + lx * spread, to: 0, dir: 0, v: PARADE.v, parade: true, spr: name, smoke: name === 'crackersmoke', kind: 0, t: Math.random() * 10, hit: 0, vy: 0, y: 0, vx: 0, len: name === 'kingboat' ? 8 : name === 'palanquin' ? 3 : 2.5, wid: name === 'kingboat' ? 3 : 2.2 });
    hudMsg('廟會', q.kind === 'wangye' ? '東港迎王・王船遶境' : '媽祖遶境', '#ffd23a', 2.2, false);
    sfxDrums();
  }
}
// one of the column, stepping forward; smoke drifts up and fades, replaced by a fresh puff
function paradeStep(h, dt) {
  h.s += h.v * dt;
  if (h.smoke) { h.y = (h.t % 2.5) * 1.2; }
  return h.p === PC.piece && h.s > PC.s - 40 && h.s < h.p.L - 10;
}
// the drums and gongs heard as it comes into view
function sfxDrums() { if (!AU.ctx) return; const t = AU.ctx.currentTime; for (let k = 0; k < 8; k++) { noiseHit(t + k * 0.22, 'lowpass', 260, 1, 0.3, 0.12); if (k % 2) tone(t + k * 0.22, 'triangle', 1400, 1100, 0.05, 0.2); } for (let k = 0; k < 20; k++) noiseHit(t + 1.8 + k * 0.045 + Math.random() * 0.02, 'bandpass', 3000 + Math.random() * 2000, 2, 0.12, 0.03); }
