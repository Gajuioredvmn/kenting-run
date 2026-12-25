// ===================== one drawing on its own, taken back out of the pages (stamps, the map) =====================
const PICC = {};
// the picture `name` fitted into W x H dots, its foot on the lower edge
function sprCanvas(name, W, H, tint) {
  const k = name + '|' + W + '|' + H; if (PICC[k]) return PICC[k]; const S = SPR[name] || SPR[(VARS[name] || [])[0]]; if (!S || GLX.lost) return null; W = Math.min(1024, W); H = Math.min(512, H);
  const m = Math.min(W / S.w, H / S.h), w = Math.max(1, Math.round(S.w * m)), h = Math.max(1, Math.round(S.h * m)), F = GLX.tmp || (GLX.tmp = fboMake(1024, 512)); gl.bindFramebuffer(gl.FRAMEBUFFER, F.fb); gl.viewport(0, 0, 1024, 512); gl.disable(gl.DEPTH_TEST); gl.disable(gl.STENCIL_TEST); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
  const keep = RV.env, env = keep || envFor(todMix(TOD.day, TOD.day, 0, {})); RV.env = Object.assign({}, env, { lit: [1, 1, 1], shd: [0.6, 0.6, 0.7], head: 0, emis: 0, fogMax: 0 });
  dynQuad(0, 0, w, h, 1, S.x, S.y, S.x + S.w, S.y + S.h, [S.pg, 1, 0, 1], [1, 1, 1, 0], NO4); dynFlush('pic', (P) => { U2(P, 'uSize', 1024, 512); U1i(P, 'uPage', 0); U1i(P, 'uLight', 1); bindTex(0, GLX.tex.page, true); bindTex(1, GLX.tex.light, true); }); RV.env = keep;
  const px = new Uint8Array(w * h * 4); gl.readPixels(0, 512 - h, w, h, gl.RGBA, gl.UNSIGNED_BYTE, px); const c = canvas(w, h), g = c.getContext('2d'), D = g.createImageData(w, h), d = D.data; for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const s = ((h - 1 - y) * w + x) * 4, t = (y * w + x) * 4, a = px[s + 3]; if (a) { d[t] = Math.min(255, px[s] * 255 / a); d[t + 1] = Math.min(255, px[s + 1] * 255 / a); d[t + 2] = Math.min(255, px[s + 2] * 255 / a); d[t + 3] = a; } } g.putImageData(D, 0, 0); return (PICC[k] = c);
}
