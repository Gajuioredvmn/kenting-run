// ===================== what moves in the air: birds over the road, butterflies on the verge, petals and leaves on the wind =====================
const AIR = { flocks: [], bits: [], flies: [], t: 0, next: 3 };
const AIRBIRD = { coast: 'gull', town: 'swallow', field: 'egretfly' };
function airKind(p, s) { const q = p.sec(clamp(s, 0, p.L - 1)), a = q.L + ' ' + q.R; return /shore|bay|beach|harbor|cliff|water/.test(a) ? 'coast' : /city|town|plaza|industrial/.test(a) ? 'town' : 'field'; }
// what is on the wind here: petals under the cherry and tung trees, leaves in the hills
function airBits(p, s) { const q = p.sec(clamp(s, 0, p.L - 1)), t = (q.tags || []).join(' '); if (/sakura/.test(t)) return ['petal#0', 'petal#1']; if (/tung/.test(t)) return ['petal#5']; if (/mountain|hills|orchard|grass/.test(q.L + q.R)) return ['petal#2', 'petal#3', 'petal#4']; return null; }
function airReset() { AIR.flocks.length = AIR.bits.length = AIR.flies.length = 0; AIR.next = 1.5; }
function airUpdate(dt) {
  const p = CV.p; if (!p || G.state !== 'race' || !SPR['gull#0']) return; AIR.t += dt; const v = PC.v;
  if ((AIR.next -= dt) < 0 && !(p.sec(clamp(CV.s, 0, p.L - 1)).tags || []).some((q) => /tunnel|underpass/.test(q))) {
    AIR.next = 2.6 + Math.random() * 4; const k = AIRBIRD[airKind(p, CV.s + 100)], dir = Math.random() < 0.5 ? -1 : 1, n = 3 + (Math.random() * 6 | 0), y = 9 + Math.random() * 9;
    if (AIR.flocks.length < 4) AIR.flocks.push({ k, p, s: CV.s + 90 + Math.random() * 90, x: -dir * (24 + Math.random() * 26), y, vx: dir * (5 + Math.random() * 5), vs: 6 + v * 0.35, m: Array.from({ length: n }, (_, i) => [(i % 2 ? 1 : -1) * Math.ceil(i / 2) * 2.2 + (Math.random() - 0.5), Math.ceil(i / 2) * 1.6 + Math.random(), Math.random() * 4, (Math.random() - 0.5) * 1.6]), t: 0 });
  }
  for (let i = AIR.flocks.length - 1; i >= 0; i--) { const f = AIR.flocks[i]; f.t += dt; f.x += f.vx * dt; f.s += f.vs * dt; f.y += Math.sin(f.t * 0.8) * 0.4 * dt; if (Math.abs(f.x) > 90 || f.t > 16 || f.s > f.p.L - 4 || (f.p === CV.p && f.s < CV.s - 5)) AIR.flocks.splice(i, 1); }
  // butterflies keep to the flowers at the edge of the road
  if (AIR.flies.length < 7 && Math.random() < dt * 3) { const s = CV.s + 25 + Math.random() * 60, sg = Math.random() < 0.5 ? -1 : 1, q = p.sec(clamp(s, 0, p.L - 1)), t = sg > 0 ? q.R : q.L; if (s < p.L - 4 && /grass|farm|orchard|hills|beach|slope|fishpond/.test(t)) AIR.flies.push({ p, s, sg, d: 0.6 + Math.random() * 3, y: 0.7 + Math.random(), c: Math.random() * 3 | 0, ph: Math.random() * 9, t: 0 }); }
  for (let i = AIR.flies.length - 1; i >= 0; i--) { const f = AIR.flies[i]; f.t += dt; if (f.p !== CV.p || f.s < CV.s) AIR.flies.splice(i, 1); }
  // petals and leaves, blown back past the car
  const L = airBits(p, CV.s + 20), want = L && !reduceMotion ? (L.length === 3 ? 7 : 26) : 0;
  if (AIR.bits.length < want && Math.random() < dt * want * 1.6) AIR.bits.push({ k: L[Math.random() * L.length | 0], p, s: CV.s + 8 + Math.random() * 46, x: CV.lat + (Math.random() - 0.5) * 26, y: 2.5 + Math.random() * 5, vx: (Math.random() - 0.5) * 3 + 1.2, vy: -0.7 - Math.random() * 0.8, ph: Math.random() * 6, t: 0 });
  for (let i = AIR.bits.length - 1; i >= 0; i--) { const b = AIR.bits[i]; b.t += dt; b.x += (b.vx + Math.sin(b.t * 2.6 + b.ph) * 1.6) * dt; b.y += b.vy * dt; if (b.y < 0.05 || b.p !== CV.p || b.s < CV.s + 1 || b.t > 9) AIR.bits.splice(i, 1); }
}
const _ap = {};
function airDraw() {
  if (!SPR['gull#0'] || !RV.env) return; const night = RV.env.night > 0.6;
  for (const f of AIR.flocks) { if (night && f.k !== 'egretfly') continue; if (!RV.list.some((q) => q.p === f.p)) continue; for (const [dx, ds, ph, dy] of f.m) if (projS(f.p, f.s - ds, f.x + dx, f.y + dy, _ap) && _ap.cz > 6) picAt(f.k + '#' + (Math.floor(f.t * (f.k === 'swallow' ? 11 : 6) + ph) & 3), _ap.x, _ap.y, _ap.cz, _ap.k, { scale: 1.5, flip: f.vx < 0 }); }
  if (!night) for (const f of AIR.flies) { const i = clamp(Math.round(f.s / DS), 0, f.p.N - 1), e = f.sg > 0 ? f.p.outerR(i) : f.p.outerL(i), x = e + f.sg * (f.d + Math.sin(f.t * 1.7 + f.ph) * 0.6); if (projS(f.p, f.s, x, f.y + Math.sin(f.t * 5 + f.ph) * 0.22, _ap) && _ap.cz > 4) picAt('butterfly#' + (f.c * 2 + (Math.floor(f.t * 12) & 1)), _ap.x, _ap.y, _ap.cz, _ap.k, { scale: 1.3 }); }
  for (const b of AIR.bits) if (projS(b.p, b.s, b.x, b.y, _ap) && _ap.cz > 2.5) picAt(b.k, _ap.x, _ap.y, _ap.cz, _ap.k, { scale: 1.1, flip: Math.sin(b.t * 5 + b.ph) < 0, sx: 0.35 + 0.65 * Math.abs(Math.sin(b.t * 5 + b.ph)) });
  picFlush();
}
