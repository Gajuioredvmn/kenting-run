// ===================== WebGL2: programs, textures, the picture atlas =====================
let gl = null;
const GLX = { ok: false, aniso: null, prog: {}, tex: {}, fbo: {}, RW: 0, lost: false };
function glInit() {
  gl = view.getContext('webgl2', { alpha: false, antialias: false, depth: false, stencil: false, powerPreference: 'high-performance', preserveDrawingBuffer: !!window.__keepFrame });
  if (!gl) return false;
  GLX.aniso = gl.getExtension('EXT_texture_filter_anisotropic');
  view.addEventListener('webglcontextlost', (e) => { e.preventDefault(); GLX.lost = true; });
  view.addEventListener('webglcontextrestored', () => location.reload());
  GLX.quad = gl.createVertexArray();
  GLX.ok = true;
  return true;
}
function glProgram(name, vs, fs, tf) {
  const mk = (type, src) => { const sh = gl.createShader(type); gl.shaderSource(sh, '#version 300 es\nprecision highp float;\nprecision highp int;\nprecision highp sampler2DArray;\n' + src); gl.compileShader(sh); if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS) && !gl.isContextLost()) { const log = gl.getShaderInfoLog(sh); console.error(name, log); throw new Error('shader ' + name + ': ' + log); } return sh; };
  const p = gl.createProgram(); gl.attachShader(p, mk(gl.VERTEX_SHADER, vs)); gl.attachShader(p, mk(gl.FRAGMENT_SHADER, fs)); gl.linkProgram(p);
  if (!gl.getProgramParameter(p, gl.LINK_STATUS) && !gl.isContextLost()) throw new Error('link ' + name + ': ' + gl.getProgramInfoLog(p));
  const u = {}, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS);
  for (let i = 0; i < n; i++) { const a = gl.getActiveUniform(p, i), nm = a.name.replace('[0]', ''); u[nm] = gl.getUniformLocation(p, a.name); }
  return (GLX.prog[name] = { p, u, name });
}
// uniforms by name, skipping those a program does not use
const U1 = (P, n, v) => { const l = P.u[n]; if (l) gl.uniform1f(l, v); }, U1i = (P, n, v) => { const l = P.u[n]; if (l) gl.uniform1i(l, v); };
const U2 = (P, n, a, b) => { const l = P.u[n]; if (l) gl.uniform2f(l, a, b); }, U3 = (P, n, v) => { const l = P.u[n]; if (l) gl.uniform3f(l, v[0], v[1], v[2]); }, U4 = (P, n, a, b, c, d) => { const l = P.u[n]; if (l) gl.uniform4f(l, a, b, c, d); };
const hex3 = (h) => [((h >> 16) & 255) / 255, ((h >> 8) & 255) / 255, (h & 255) / 255];
function texParam(t, min, mag, wrapS, wrapT) { gl.texParameteri(t, gl.TEXTURE_MIN_FILTER, min); gl.texParameteri(t, gl.TEXTURE_MAG_FILTER, mag); gl.texParameteri(t, gl.TEXTURE_WRAP_S, wrapS); gl.texParameteri(t, gl.TEXTURE_WRAP_T, wrapT == null ? wrapS : wrapT); }
function floatTex(w, h, data) { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA32F, w, h, 0, gl.RGBA, gl.FLOAT, data); texParam(gl.TEXTURE_2D, gl.NEAREST, gl.NEAREST, gl.CLAMP_TO_EDGE); return t; }
function picTex(img, o) {
  o = o || {}; const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, o.premul !== false);
  if (o.half) { const c = canvas(img.width / 2, img.height / 2), g = c.getContext('2d'); g.imageSmoothingEnabled = !o.near; g.imageSmoothingQuality = 'high'; g.drawImage(img, 0, 0, c.width, c.height); img = c; } gl.texImage2D(gl.TEXTURE_2D, 0, o.near ? gl.RGBA4 : gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, img); if (o.mip) { gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAX_LEVEL, 4); }
  texParam(gl.TEXTURE_2D, o.mip ? gl.LINEAR_MIPMAP_LINEAR : o.near ? gl.NEAREST : gl.LINEAR, o.near ? gl.NEAREST : gl.LINEAR, o.wrap || gl.CLAMP_TO_EDGE, o.wrapT || gl.CLAMP_TO_EDGE); return t;
}
function bindTex(unit, tex, arr) { gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(arr ? gl.TEXTURE_2D_ARRAY : gl.TEXTURE_2D, tex); }
// ---------- pictures from the assets folder ----------
const ASSET = { base: window.__assets || 'assets/', done: 0, total: 0, onprog: null, v: '' };
function loadImg(f) {
  ASSET.total++;
  return new Promise((res, rej) => { let tries = 0; const go = () => { const im = new Image(); im.onload = () => { (im.decode ? im.decode().catch(() => {}) : Promise.resolve()).then(() => { ASSET.done++; if (ASSET.onprog) ASSET.onprog(ASSET.done / Math.max(1, ASSET.total)); res(im); }); }; im.onerror = () => { if (++tries < 4) setTimeout(go, 500 * tries); else rej(new Error('image ' + f)); }; im.src = ASSET.base + f + ASSET.v; }; go(); });
}
// pictures of one size stacked into an array texture
function arrayTex(imgs, w, h, o) {
  o = o || {}; const t = gl.createTexture(), T = gl.TEXTURE_2D_ARRAY; gl.bindTexture(T, t); const lv = o.levels || 5; gl.texStorage3D(T, lv, gl.RGBA8, w, h, imgs.length); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, o.premul !== false);
  imgs.forEach((im, i) => gl.texSubImage3D(T, 0, 0, 0, i, w, h, 1, gl.RGBA, gl.UNSIGNED_BYTE, im)); gl.generateMipmap(T); texParam(T, gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR, o.wrap || gl.CLAMP_TO_EDGE); return t;
}
// the big pages: fetched three at a time, handed to the card and let go at once; a phone that is short of memory gets them a little smaller
const IS_IOS = /iP(hone|ad|od)/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1), PAGE_K = window.__PAGEK || (IS_IOS || (navigator.deviceMemory && navigator.deviceMemory <= 4) ? 0.75 : 1);
async function pagesTex(n, name, size, o) {
  o = o || {}; const T = gl.TEXTURE_2D_ARRAY, t = gl.createTexture(), w = Math.round(size * PAGE_K); while (gl.getError() !== gl.NO_ERROR); gl.bindTexture(T, t); gl.texStorage3D(T, 5, o.red ? gl.R8 : gl.RGBA8, w, w, n); let k = 0;
  const work = async () => { while (k < n) { const i = k++; let im = await loadImg(name(i)); if (im.width !== w) { const c = canvas(w, w), g = c.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(im, 0, 0, w, w); im = c; } gl.bindTexture(T, t); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, !o.red); gl.texSubImage3D(T, 0, 0, 0, i, w, w, 1, o.red ? gl.RED : gl.RGBA, gl.UNSIGNED_BYTE, im);
    // a browser that will not take one channel from a picture is given the numbers instead
    if (o.red && gl.getError() !== gl.NO_ERROR) { const c = canvas(w, w), g = c.getContext('2d'); g.drawImage(im, 0, 0, w, w); const d = g.getImageData(0, 0, w, w).data, r = new Uint8Array(w * w); for (let j = 0; j < r.length; j++) r[j] = d[j * 4]; gl.texSubImage3D(T, 0, 0, 0, i, w, w, 1, gl.RED, gl.UNSIGNED_BYTE, r); }
    gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); } };
  await Promise.all([work(), work(), work()]); gl.bindTexture(T, t); gl.generateMipmap(T); texParam(T, gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR, gl.CLAMP_TO_EDGE); return t;
}
let ATLAS = null;            // assets/atlas.json
const SPR = {}, SPRL = [], VARS = {};
function registerSprites() {
  const J = ATLAS.scenery.spr;
  for (const name in J) {
    const a = J[name], o = a[8] || {}, ppm = a[5];
    const S = { id: SPRL.length, name, pg: a[0], x: a[1], y: a[2], w: a[3], h: a[4], ppm, ax: a[6] / a[3], base: a[7] / a[4], ww: a[3] / ppm, wh: a[4] / ppm, sway: o.sway || 0, collide: o.collide == null ? 0.5 : o.collide, flat: !!o.flat };
    if (o.anchor != null) S.ax = o.anchor;
    S.up = a[7] / ppm;           // from the ground line to the top of the picture
    SPR[name] = S; SPRL.push(S);
    const b = name.split('#')[0]; (VARS[b] = VARS[b] || []).push(name);
  }
}
function aliasSpr(to, from) { if (VARS[from]) { VARS[to] = VARS[from]; if (SPR[from]) SPR[to] = SPR[from]; } else if (SPR[from]) SPR[to] = SPR[from]; }
const pickVar = (name, rnd) => { const v = VARS[name]; return v ? v[Math.floor(rnd() * v.length)] : SPR[name] ? name : null; };
