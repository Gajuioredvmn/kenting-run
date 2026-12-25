// ===================== the crazy branch: the road runs onto the railway, and the trains come the other way =====================
// A section with track: true is laid as two tracks (two lanes). While the player is on one, a train comes down one of the
// tracks toward them every so often, horn going: move to the other track or meet it head on. Trains are traffic vehicles
// running the wrong way, painted head-on and turned a little each way, so one passing alongside shows its flank.
const TRAINS = { nextT: 0, kinds: { ali: 0, jiji: 1 } };
// called from the traffic update: on a track section, send a train down one of the tracks now and then
function trainsUpdate(dt) {
  const p = PC.piece, sec = p.sec(Math.min(p.L - 1, PC.s));
  if (!sec.track) { TRAINS.nextT = G.t + 1.5; return; }
  if (G.t < TRAINS.nextT || RACE.state !== 'run') return;
  TRAINS.nextT = G.t + 7 + Math.random() * 4;
  // where the tracks end: no train starts beyond that
  let j = p.secs.indexOf(sec); while (j + 1 < p.secs.length && p.secs[j + 1].track) j++;
  const endS = j + 1 < p.secs.length ? p.secStartS[j + 1] : p.L;
  const i0 = Math.round(PC.s / DS), hw = p.hw(PC.s), tracks = Math.max(1, Math.round((2 * hw) / LANE));
  const track = Math.floor(Math.random() * tracks), x = -hw + LANE * (track + 0.5);
  const kindI = TRAINS.kinds[sec.train || 'ali'] || 0;
  // the loco, then its coaches behind it (further up the line, since it is coming toward us)
  const s0 = Math.min(endS - 40, PC.s + 420 + Math.random() * 120), n = 3;
  if (s0 < PC.s + 160) return;
  for (let k = 0; k < n; k++) {
    const s = s0 + k * 12.5;
    if (s > endS - 2) break;
    TRAFFIC.list.push({ kindI, coach: k > 0, type: 'train', p, s, x, v: -16, v0: -16, vPrev: -16, brake: 0, len: 12, wid: 2.8, lane: x, oncoming: true, passed: true, hitT: 0, push: 0, lc: null, lcT: 1e9, sig: 0, sigT: 0, manners: manners(), train: true, horned: k > 0 });
  }
}
// the horn, two tones, long
function sfxTrainHorn() { if (!AU.ctx) return; const t = AU.ctx.currentTime; tone(t, 'sawtooth', 311, 300, 0.12, 1.2); tone(t, 'sawtooth', 370, 360, 0.1, 1.2); tone(t + 0.02, 'square', 155, 150, 0.06, 1.1); }
