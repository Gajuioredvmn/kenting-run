// ===================== road: stage pieces, centreline, forks =====================
// A stage is a list of sections (length, peak curvature, rise, cross-section, what lies on each side).
// A Piece is one stage laid into the world from a start point; forks hang two child pieces off the end.
//
// Cross-section, left to right (x is metres from the centre of the road, + to the right):
//   ground | [left shoulder M][the lanes -W..W, all running our way][scooter lane / shoulder SH] | ground
// The whole road runs one way, the arcade way: every vehicle on it is going where we are going, only slower.
// (M keeps its old name from the days of a median; it is the left shoulder now. O, the oncoming road, is always 0.)
const DS = 2;            // centreline sample spacing (m)
const LANE = 3.5;        // lane width (m)
const FORK_LEN = 300;    // the widened stretch before a split
const DIVERGE_LEN = 460; // the first stretch of each child, bending away from its sibling
const SEC_DEFAULT = { lanes: 3, sh: 2.4, shl: 1.6 };

function curveProfile(t) { return sstep(clamp(t / 0.3, 0, 1)) * sstep(clamp((1 - t) / 0.3, 0, 1)); }

class Piece {
  constructor(stageId, start, opts) {
    const def = STAGES[stageId];
    this.id = stageId; this.def = def; this.opts = opts || {};
    this.side = this.opts.side || 0;           // -1 left child, +1 right child of a fork, 0 plain
    this.parent = this.opts.parent || null;
    this.children = []; this.next = null;      // filled by the route builder
    this.gS = this.opts.gS || 0;               // distance along the route where this piece starts
    this.seed = strSeed(stageId);
    // ---- fill every section's cross-section from the one before it ----
    const stageSecs = [];
    let prev = SEC_DEFAULT;
    for (const s0 of def.sections) {
      const s = Object.assign({}, s0);
      for (const k of ['lanes', 'sh', 'shl']) if (s[k] == null) s[k] = prev[k];
      stageSecs.push(s); prev = s;
    }
    const first = stageSecs[0], last = stageSecs[stageSecs.length - 1];
    // ---- the sections actually laid: a divergence bend for fork children, the stage, a widened fork stretch ----
    const secs = [];
    // a fork child's checkpoint arch stands just past the split, in its divergence bend, not 460 m further on
    if (this.side) secs.push(Object.assign({}, first, { len: DIVERGE_LEN, k: this.side * 0.0016, dy: 0, tags: (first.tags || []).filter((t) => t !== 'start'), diverge: true }));
    for (const s of stageSecs) secs.push(this.side && s === first ? Object.assign({}, s, { tags: (s.tags || []).filter((t) => t !== 'checkpoint') }) : s);
    if (def.children && def.children.length === 2) {
      const cl = STAGES[def.children[0]].sections[0].lanes || 2, cr = STAGES[def.children[1]].sections[0].lanes || 2;
      this.forkLanes = [cl, cr];
      this.forkOff = [-(cr * LANE) / 2, (cl * LANE) / 2];         // child centres relative to ours at the split
      this.forkDiv = ((cl - cr) * LANE) / 2;                       // the line between the two carriageways
      secs.push(Object.assign({}, last, { len: FORK_LEN, k: 0, dy: 0, lanes: cl + cr, tags: ['forksign'], fork: true }));
    }
    this.secs = secs;
    // ---- integrate the centreline ----
    let n = 0; for (const s of secs) n += Math.round(s.len / DS);
    this.N = n + 1; this.L = n * DS;
    const N = this.N;
    this.X = new Float32Array(N); this.Y = new Float32Array(N); this.Z = new Float32Array(N);
    this.H = new Float32Array(N); this.K = new Float32Array(N);
    this.W = new Float32Array(N); this.SH = new Float32Array(N); this.M = new Float32Array(N); this.O = new Float32Array(N);
    this.SEC = new Uint16Array(N); this.F = new Float32Array(N);
    let x = start.x, y = start.y, z = start.z, h = start.h;
    // cross-section state, eased from section to section
    const cs = this.opts.startCS ? Object.assign({}, this.opts.startCS) : { W: (first.lanes * LANE) / 2, SH: first.sh, M: first.shl, O: 0 };
    if (this.side === 1) cs.M = 0;                   // no shoulder on the inner side of a right branch at first
    if (this.side === -1) cs.SH = 0;                 // nor beside the inner edge of a left branch
    this.X[0] = x; this.Y[0] = y; this.Z[0] = z; this.H[0] = h;
    this.W[0] = cs.W; this.SH[0] = cs.SH; this.M[0] = cs.M; this.O[0] = cs.O;
    let idx = 0;
    this.secStartS = [];
    for (let j = 0; j < secs.length; j++) {
      const s = secs[j], m = Math.round(s.len / DS), y0 = y;
      const from = Object.assign({}, cs);
      const to = { W: (s.lanes * LANE) / 2, SH: s.sh, M: s.shl, O: 0 };
      if (s.diverge && this.side === 1) to.M = 0;
      if (s.diverge && this.side === -1) to.SH = 0;
      this.secStartS.push(idx * DS);
      for (let i = 0; i < m; i++) {
        const t = (i + 0.5) / m, kk = (s.k || 0) * curveProfile(t);
        h += kk * DS;
        x += Math.sin(h) * DS; z -= Math.cos(h) * DS;
        y = y0 + (s.dy || 0) * sstep((i + 1) / m) + (s.roll ? s.roll[0] * Math.sin(TAU * s.roll[1] * ((i + 1) / m)) : 0);   // roll: [amp, n] n whole waves inside the section
        const into = (i + 1) * DS;
        const e = s.fork ? sstep(clamp(into / (s.len * 0.55), 0, 1)) : s.diverge ? sstep(clamp(into / (s.len * 0.9), 0, 1)) : sstep(clamp(into / 120, 0, 1));
        cs.W = lerp(from.W, to.W, s.fork ? sstep(clamp(into / (s.len * 0.45), 0, 1)) : e);
        cs.SH = lerp(from.SH, to.SH, e);
        cs.M = lerp(from.M, to.M, e); cs.O = 0;
        if (this.side === -1 && s.diverge) cs.SH = to.SH = lerp(0, first.sh, sstep(clamp((into - 120) / 300, 0, 1)));
        idx++;
        this.X[idx] = x; this.Y[idx] = y; this.Z[idx] = z; this.H[idx] = h; this.K[idx] = kk;
        this.W[idx] = cs.W; this.SH[idx] = cs.SH; this.M[idx] = cs.M; this.O[idx] = cs.O; this.SEC[idx] = j;
        this.F[idx] = s.fork ? sstep(clamp(into / (s.len * 0.5), 0, 1)) : 0;
      }
      if (s.diverge && this.side === -1) cs.SH = first.sh;
    }
    this.K[0] = this.K[1] || 0;
    this.end = { x, y, z, h, cs: Object.assign({}, cs) };
    // scenery, filled by the decorator
    this.colliders = []; this.sprites = []; this.walls = []; this.rails = []; this.wires = []; this.anim = [];
    this.innerFree = null; // for fork children: how far the inner ground may reach before the sibling's
  }
  fi(s) { const f = clamp(s / DS, 0, this.N - 1.0001); const i = Math.floor(f); return [i, f - i]; }
  sec(s) { const [i] = this.fi(s); return this.secs[this.SEC[i]]; }
  at(arr, s) { const [i, t] = this.fi(s); return lerp(arr[i], arr[i + 1], t); }
  heading(s) { if (s < 0 || s > this.L) return s < 0 ? this.H[0] : this.H[this.N - 1]; return this.at(this.H, s); }
  curv(s) { return this.at(this.K, s); }
  hw(s) { return this.at(this.W, s); }
  shoulder(s) { return this.at(this.SH, s); }
  fork(s) { return this.at(this.F, s); }
  // the edges of the paving: beyond either one the ground begins
  leftEdge(s) { return -this.at(this.W, s) - this.at(this.M, s); }
  rightEdge(s) { return this.at(this.W, s) + this.at(this.SH, s); }
  // world point at distance s and lateral offset x (right is +x); straight extrapolation off either end
  pos(s, x, out) {
    out = out || { x: 0, y: 0, z: 0 };
    let px, py, pz, h;
    if (s < 0) { h = this.H[0]; px = this.X[0] + Math.sin(h) * s; py = this.Y[0]; pz = this.Z[0] - Math.cos(h) * s; }
    else if (s > this.L) {
      if (this.next) return this.next.pos(s - this.L, x, out);
      const e = this.N - 1, d = s - this.L; h = this.H[e]; px = this.X[e] + Math.sin(h) * d; py = this.Y[e]; pz = this.Z[e] - Math.cos(h) * d;
    } else {
      const [i, t] = this.fi(s);
      px = lerp(this.X[i], this.X[i + 1], t); py = lerp(this.Y[i], this.Y[i + 1], t); pz = lerp(this.Z[i], this.Z[i + 1], t); h = lerp(this.H[i], this.H[i + 1], t);
    }
    out.x = px + Math.cos(h) * x; out.y = py; out.z = pz + Math.sin(h) * x;
    return out;
  }
  slope(s) { const a = clamp(s - 3, 0, this.L), b = clamp(s + 3, 0, this.L); return b > a ? (this.yAt(b) - this.yAt(a)) / (b - a) : 0; }
  yAt(s) { return this.at(this.Y, s); }
  // outer edges of the paved road on each side (where the ground begins)
  outerL(i) { return -(this.W[i] + this.M[i]); }
  outerR(i) { return this.W[i] + this.SH[i]; }
}
