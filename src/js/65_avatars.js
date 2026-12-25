// ===================== avatars: a photo over an opponent's car, and a name =====================
// The photo is cut square and kept at 1080 pixels, so the face is the face (and the gasp is readable);
// it is drawn on the HUD layer, smooth, clipped round — a sticker above the pixel car.
// The player's own is kept in the settings; a ghost or an online opponent carries theirs along with their name.
const AV_N = 1080;
const AVATAR = { me: null, name: '' };
function avatarPhoto(img, n) {
  n = Math.min(n || AV_N, Math.max(64, Math.min(img.width, img.height)));
  const s = Math.min(img.width, img.height), sx = (img.width - s) / 2, sy = (img.height - s) / 2;
  // step down in halves for a clean filter, then the final size
  let cur = img, cw = s, ch = s, ox = sx, oy = sy;
  while (cw / 2 > n) { const m = canvas(Math.round(cw / 2), Math.round(ch / 2)), g = m.getContext('2d'); g.imageSmoothingEnabled = true; g.imageSmoothingQuality = 'high'; g.drawImage(cur, ox, oy, cw, ch, 0, 0, m.width, m.height); cur = m; cw = m.width; ch = m.height; ox = oy = 0; }
  const c = canvas(n, n), g = c.getContext('2d'); g.imageSmoothingEnabled = true; g.imageSmoothingQuality = 'high'; g.drawImage(cur, ox, oy, cw, ch, 0, 0, n, n);
  return c;
}
// decode a stored data URL into a canvas (async; cb gets the canvas or null)
function avatarDecode(url, cb) {
  if (!url) { cb(null); return; }
  const im = new Image(); im.onload = () => { const c = canvas(im.width, im.height); c.getContext('2d').drawImage(im, 0, 0); cb(c); }; im.onerror = () => cb(null); im.src = url;
}
function avatarInit() {
  AVATAR.name = SET.name || '';
  avatarDecode(SET.avatar, (c) => { AVATAR.me = c; if (typeof avatarPreview === 'function') avatarPreview(); });
}
// a picked or taken photo: pixelate, keep, show
function avatarSet(file, cb) {
  if (!file) return;
  const url = URL.createObjectURL(file), im = new Image();
  im.onload = () => {
    URL.revokeObjectURL(url);
    const c = avatarPhoto(im); AVATAR.me = c; SET.avatar = c.toDataURL('image/jpeg', 0.85); SAVE.save('settings', SET);
    if (cb) cb(c);
  };
  im.onerror = () => { URL.revokeObjectURL(url); if (cb) cb(null); };
  im.src = url;
}
function avatarClear() { AVATAR.me = null; delete SET.avatar; SAVE.save('settings', SET); }
// the badge over a car on the race screen: a thin pole up from the roof, the ringed portrait on top, the name above
// x: the car's centre on screen, yTop: the top of the car's picture, k: the projection scale at the car
// fx: { t, kind } a surprise in progress — a face gasps (stretched tall, eyebrows up, a "!!"), a thing just pops
// The pole, ring, name and "!!" are pixels in the picture; the photo and the gasp over it are queued for the HUD layer.
const BADGE_Q = [];
function drawBadge(x, yTop, k, name, img, fx) {
  if (k < 2.2) return;
  const d0 = Math.round(clamp(k * 0.6, 12, 40)), pole = Math.round(clamp(k * 0.9, 12, 44));
  let sx = 1, sy = 1, lift = 0, bang = 0;
  if (fx && fx.t < fx.dur) {
    const u = fx.t / fx.dur, pop = Math.sin(Math.min(1, u * 1.6) * Math.PI);   // up fast, back down
    if (fx.kind === 'face') { sx = 1 + pop * 0.15; sy = 1 + pop * 0.45; lift = pop * 6; bang = 1 - u; }
    else if (fx.kind === 'grin') { sx = 1 + pop * 0.3; sy = 1 + pop * 0.2; lift = pop * 4; bang = -(1 - u); }
    else { sx = sy = 1 + pop * 0.5; }
  }
  const cx = Math.round(x), top = Math.round(yTop - pole), cy = Math.round(top - d0 / 2 - 2 - lift);
  if (cy + d0 < -8) return;
  const prev = vctx.imageSmoothingEnabled; vctx.imageSmoothingEnabled = false;
  // the pole, dark with a light core
  vctx.fillStyle = '#140a1a'; vctx.fillRect(cx - 1, top, 3, pole + 2);
  vctx.fillStyle = '#fff6e0'; vctx.fillRect(cx, top + 1, 1, pole);
  // the ring, scaled by the surprise; the picture goes on later, over everything
  const w = Math.round(d0 * sx), h = Math.round(d0 * sy), rx = w / 2, ry = h / 2;
  vctx.fillStyle = '#140a1a'; vctx.beginPath(); vctx.ellipse(cx, cy, rx + 3, ry + 3, 0, 0, TAU); vctx.fill();
  vctx.fillStyle = '#fff6e0'; vctx.beginPath(); vctx.ellipse(cx, cy, rx + 1.5, ry + 1.5, 0, 0, TAU); vctx.fill();
  if (img) BADGE_Q.push({ cx, cy, rx, ry, img, bang: bang > 0 && d0 >= 12 ? bang : 0, grin: bang < 0 && d0 >= 12 ? -bang : 0 });
  else { vctx.fillStyle = '#5a6a9a'; vctx.beginPath(); vctx.ellipse(cx, cy, rx, ry, 0, 0, TAU); vctx.fill(); vctx.fillStyle = '#fff6e0'; vctx.beginPath(); vctx.arc(cx, cy - ry * 0.2, rx * 0.36, 0, TAU); vctx.fill(); vctx.fillRect(cx - rx * 0.55, cy + ry * 0.25, rx * 1.1, ry * 0.6); }
  if (bang > 0 && d0 >= 12) { blit(pxText('!!', d0 >= 20 ? 2 : 1, '#ffe060', '#140a1a'), cx + rx + 3, cy - ry - 2, 'l', bang); }
  if (bang < 0 && d0 >= 12) { blit(pxText('HA!', d0 >= 20 ? 2 : 1, '#7cf26a', '#140a1a'), cx + rx + 3, cy - ry - 2, 'l', -bang); }
  if (name && d0 >= 14) { const L = pxText(name, 1, '#fff6e0', '#140a1a'); blit(L, cx, cy - ry - L.height - 2, 'c'); }
  vctx.imageSmoothingEnabled = prev;
}
// the HUD layer, in screen pixels: the photos, round, smooth; on a gasp the brows go up and the mouth drops open
function viewRect() { return { k: innerHeight / RH, ox: 0, oy: 0 }; }
function drawBadgePhotos() {
  if (!BADGE_Q.length) return;
  const V = viewRect(), kx = V.k, ky = V.k;
  hud.save(); hud.imageSmoothingEnabled = true; hud.imageSmoothingQuality = 'high';
  for (const b of BADGE_Q) {
    const cx = V.ox + b.cx * kx, cy = V.oy + b.cy * ky, rx = b.rx * kx, ry = b.ry * ky;
    hud.save(); hud.beginPath(); hud.ellipse(cx, cy, rx, ry, 0, 0, TAU); hud.clip();
    hud.drawImage(b.img, cx - rx, cy - ry, rx * 2, ry * 2);
    if (b.bang > 0) {
      hud.strokeStyle = '#140a1a'; hud.lineWidth = Math.max(1.5, rx / 7); hud.lineCap = 'round'; hud.beginPath();
      hud.arc(cx - rx * 0.38, cy - ry * 0.3, rx * 0.24, Math.PI * 1.15, Math.PI * 1.85); hud.stroke(); hud.beginPath();
      hud.arc(cx + rx * 0.38, cy - ry * 0.3, rx * 0.24, Math.PI * 1.15, Math.PI * 1.85); hud.stroke();
      hud.fillStyle = '#140a1a'; hud.beginPath(); hud.ellipse(cx, cy + ry * 0.48, rx * 0.17, ry * 0.22, 0, 0, TAU); hud.fill();
      hud.fillStyle = '#ff6a7a'; hud.beginPath(); hud.ellipse(cx, cy + ry * 0.55, rx * 0.09, ry * 0.09, 0, 0, TAU); hud.fill();
    }
    if (b.grin > 0) {
      // a wide grin and squeezed happy eyes: it just got past us
      hud.strokeStyle = '#140a1a'; hud.lineWidth = Math.max(1.5, rx / 7); hud.lineCap = 'round'; hud.beginPath();
      hud.arc(cx - rx * 0.38, cy - ry * 0.22, rx * 0.2, Math.PI * 1.1, Math.PI * 1.9); hud.stroke(); hud.beginPath();
      hud.arc(cx + rx * 0.38, cy - ry * 0.22, rx * 0.2, Math.PI * 1.1, Math.PI * 1.9); hud.stroke();
      hud.fillStyle = '#140a1a'; hud.beginPath(); hud.arc(cx, cy + ry * 0.32, rx * 0.42, 0, Math.PI); hud.closePath(); hud.fill();
      hud.fillStyle = '#ffffff'; hud.fillRect(cx - rx * 0.36, cy + ry * 0.33, rx * 0.72, Math.max(1, ry * 0.12));
    }
    hud.restore();
  }
  hud.restore();
  BADGE_Q.length = 0;
}
// a surprise for someone's badge: faces gasp (passed) or grin (passing), things just pop
function badgeSurprise(who, how) { who.fx = { t: 0, dur: who.avatarKind === 'thing' ? 0.6 : 1.1, kind: who.avatarKind === 'thing' ? 'thing' : how === 'grin' ? 'grin' : 'face' }; }
