// ===================== the backdrop: hours of the day, and the pictures along the horizon =====================
// World directions: the route starts heading south (-Z). Azimuth 0 is south, + toward the west (the sea side).
// sun: [azimuth deg from south toward west, elevation deg]
const TOD = {
  // the bright south Taiwan day every stage is run in: a deep blue sky, light haze, strong colour
  day: { sun: [28, 58], top: 0x2470e0, hor: 0xb8e0f8, low: 0x98c8e0, haze: 0xc8e2f4, glow: 0xfff4d0, tint: 0xffffff, tintA: 0, cl: 0xffffff, cs: 0xa8bcdc, fogN: 340, fogF: 2400, fogMax: 0.5 },
  morning: { sun: [-60, 30], top: 0x2f7fe0, hor: 0xbfe2f6, low: 0x9cc8de, haze: 0xc8e0f0, glow: 0xfff0c8, tint: 0xffffff, tintA: 0, cl: 0xffffff, cs: 0xa8bcdc, fogN: 260, fogF: 2200, fogMax: 0.62 },
  noon: { sun: [10, 66], top: 0x2470dc, hor: 0xb8def6, low: 0x96c4dc, haze: 0xc4e0f2, glow: 0xfff6dc, tint: 0xffffff, tintA: 0, cl: 0xffffff, cs: 0xaabedc, fogN: 280, fogF: 2300, fogMax: 0.6 },
  afternoon: { sun: [62, 34], top: 0x3378d0, hor: 0xd4e4ec, low: 0xa6c0cc, haze: 0xd4e2ea, glow: 0xffdca0, tint: 0xfff0d8, tintA: 0.06, cl: 0xfffaf0, cs: 0xb4b8cc, fogN: 240, fogF: 2100, fogMax: 0.62 },
  golden: { sun: [80, 10], top: 0x3c64b0, hor: 0xf6c08c, low: 0xb08a80, haze: 0xf0c49c, glow: 0xffa860, tint: 0xffb070, tintA: 0.16, cl: 0xffd8b0, cs: 0xb08aa8, fogN: 200, fogF: 1900, fogMax: 0.66 },
  sunset: { sun: [88, 2], top: 0x2c3c7c, hor: 0xf4905e, low: 0x8a5a6a, haze: 0xd8826e, glow: 0xff7a40, tint: 0xff8a50, tintA: 0.24, cl: 0xffa070, cs: 0x7a5a88, fogN: 170, fogF: 1700, fogMax: 0.7 },
  night: { sun: [100, -14], top: 0x0a1034, hor: 0x2c3a70, low: 0x141a38, haze: 0x243058, glow: 0x8aa0e0, tint: 0x4a3a7a, tintA: 0.42, cl: 0x4a5688, cs: 0x1c2450, fogN: 160, fogF: 1500, fogMax: 0.72, night: 1 },
  rain: { sun: [40, 40], top: 0x6a7c92, hor: 0xb4c0ca, low: 0x8a98a4, haze: 0xa8b6c2, glow: 0xd0d8e0, tint: 0xffffff, tintA: 0, cl: 0x98a6b6, cs: 0x66758a, fogN: 90, fogF: 1100, fogMax: 0.82, wet: 1 },
  dusk: { sun: [92, -6], top: 0x141c44, hor: 0x8a5a7a, low: 0x3a2c44, haze: 0x5a4a6c, glow: 0xc06070, tint: 0x4a3a7a, tintA: 0.42, cl: 0x9a6a8a, cs: 0x3a3060, fogN: 140, fogF: 1400, fogMax: 0.74 },
};
const TODK = ['top', 'hor', 'low', 'haze', 'glow', 'tint', 'cl', 'cs'], TODN = ['tintA', 'fogN', 'fogF', 'fogMax', 'night', 'wet'];
function todMix(a, b, t, out) {
  out.sunAz = lerp(a.sun[0], b.sun[0], t); out.sunEl = lerp(a.sun[1], b.sun[1], t);
  for (const k of TODK) out[k] = mixHex(a[k], b[k], t);
  for (const k of TODN) out[k] = lerp(a[k] || 0, b[k] || 0, t);
  return out;
}
const BG = { set: null, next: null, fade: 0, cache: {}, cloudTex: null, T: todMix(TOD.day, TOD.day, 0, {}) };
// one turn of the horizon as a picture; asked for ahead of time, drawn when it has arrived
function buildBackdrop(key) {
  const c = BG.cache[key] || (BG.cache[key] = { key, tex: null });
  if (!c.busy && !c.tex) { c.busy = true; loadImg('bg_' + key + '.webp').then((im) => { c.tex = picTex(im, { near: true, wrap: gl.REPEAT }); }).catch(() => { c.busy = false; }); }
  return c;
}
function loadClouds() { return loadImg('clouds.webp').then((im) => { BG.cloudTex = picTex(im, { near: true, premul: false, wrap: gl.REPEAT }); }).catch(() => {}); }
