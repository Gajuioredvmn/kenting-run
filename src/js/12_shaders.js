// ===================== the shaders =====================
// The projection every program shares: a point is (road centre at s, metres to the side, metres up).  See 70_render.
const GLSL_PROJ = `
uniform vec3 uCam;            // the camera, relative to the piece's origin
uniform vec4 uView;           // sin h, cos h, slope, heading
uniform vec4 uScr;            // focal length, X0, Y0, RH
vec4 clipOf(vec4 c, float lat, float up, out float cz){
  vec3 d = c.xyz - uCam; cz = d.x*uView.x - d.z*uView.y; float cx = d.x*uView.y + d.z*uView.x, rx = cos(c.w - uView.w), cy = d.y + up - uView.z*cz;
  return vec4((cx + rx*lat)*uScr.x/uScr.y, (1. - 2.*uScr.z/uScr.w)*cz + 2.*uScr.x/uScr.w*cy, cz - .8, cz);
}
`;
const GLSL_FOG = `
uniform vec4 uFog;            // near, far, most, haze above water
uniform vec3 uHaze, uLit, uShd;
float fogAt(float z){ float t = clamp((z - uFog.x)/(uFog.y - uFog.x), 0., 1.); return t*t*(3. - 2.*t)*uFog.z; }
`;
// hard texels that stay even while they move: a texel is flat, its edge one screen pixel soft
const GLSL_SHARP = `
vec2 sharp(vec2 t, vec2 w){ vec2 f = fract(t) - .5; return floor(t) + .5 + clamp(f/max(w, vec2(1e-4)), -.5, .5)*step(w, vec2(1.)) + f*(1. - step(w, vec2(1.))); }
`;
const VS_LAND = GLSL_PROJ + `
uniform sampler2D uRow; uniform highp sampler2D uHgt; uniform int uBase, uStep, uN; uniform float uLD[${LK}];
out vec4 vP;                  // to the side, along, land height, water level
out vec4 vE;                  // left edge, right edge, half width, fork
out vec3 vN; out float vZ;
float hAt(int k, int r){ return texelFetch(uHgt, ivec2(k, r), 0).r; }
void main(){
  int r = gl_VertexID/${LC}, c = gl_VertexID%${LC}; int i = uBase + r*uStep, e = 0; if(i > uN - 1){ e = i - uN + 1; i = uN - 1; }
  vec4 C = texelFetch(uRow, ivec2(i, 0), 0), E = texelFetch(uRow, ivec2(i, 1), 0), S = texelFetch(uRow, ivec2(i, 2), 0);
  C.x += sin(C.w)*float(e)*2.; C.z -= cos(C.w)*float(e)*2.;
  float lat, h = 0., wl = -60.; vec3 n = vec3(0., 1., 0.);
  if(c >= ${LK} && c < ${LK} + 3){ lat = float(c - ${LK} - 1)*E.z; wl = -60.; }
  else {
    bool R = c > ${LK}; int k = R ? c - ${LK} - 3 : ${LK} - 1 - c, o = R ? ${LK} : 0; float d = min(uLD[k], R ? S.w : S.z);
    lat = R ? E.y + d : E.x - d; h = hAt(k + o, i); wl = R ? S.y : S.x;
    int k0 = max(k - 1, 0), k1 = min(k + 1, ${LK} - 1), i0 = max(i - uStep, 0), i1 = min(i + uStep, uN - 1);
    float dd = (hAt(k1 + o, i) - hAt(k0 + o, i))/max(.3, uLD[k1] - uLD[k0]), ds = (hAt(k + o, i1) - hAt(k + o, i0))/max(2., float(i1 - i0)*2.);
    n = normalize(vec3(R ? -dd : dd, 1., -ds));
    if(k == 0) n = vec3(0., 1., 0.);
  }
  vP = vec4(lat, float(i + e)*2., h, wl); vE = vec4(E.xyz, E.w); vN = n;
  gl_Position = clipOf(C, lat, max(h, wl), vZ);
}`;
const FS_LAND = `
in vec4 vP; in vec4 vE; in vec3 vN; in float vZ;
layout(location=0) out vec4 o0; layout(location=1) out vec4 o1;
uniform sampler2D uRow, uBand, uNoise; uniform sampler2DArray uGround; uniform int uN; uniform float uGS, uT, uWet, uHead, uGlit, uPixS; uniform vec2 uCar; uniform vec3 uHor, uSky;
uniform vec4 uXing[4];
` + GLSL_FOG + GLSL_SHARP + `
vec2 gx, gy;
vec4 nz(vec2 p){ return texture(uNoise, p); }
float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7)))*43758.5453); }
vec3 tile(float L, vec2 uv, float sc){ vec2 g0 = gx/sc, g1 = gy/sc; vec2 t = uv/sc*256.; vec2 w = (abs(g0) + abs(g1))*256.; return textureGrad(uGround, vec3(sharp(t, w)/256., L), g0, g1).rgb; }
float band1(float x, float hw, float px){ return clamp((hw - abs(x))/px + .5, 0., 1.)*min(1., hw*2.2/px + .15); }
vec3 water(vec2 P, float dep, float kind, float foam, float z, out float gl_){
  // colours by kind: sea, bay, harbour, pond, river, lake
  vec3 sh = vec3(.36,.88,.84), md = vec3(.10,.66,.80), dp = vec3(.07,.42,.70);
  if(kind > 1.5 && kind < 2.5){ sh = vec3(.52,.96,.90); md = vec3(.16,.78,.84); dp = vec3(.06,.52,.76); }
  else if(kind > 2.5 && kind < 3.5){ sh = vec3(.20,.62,.68); md = vec3(.12,.50,.62); dp = vec3(.10,.42,.58); }
  else if(kind > 3.5 && kind < 4.5){ sh = vec3(.42,.60,.48); md = vec3(.32,.55,.48); dp = vec3(.26,.48,.46); }
  else if(kind > 4.5 && kind < 5.5){ sh = vec3(.36,.70,.68); md = vec3(.20,.56,.62); dp = vec3(.14,.44,.54); }
  else if(kind > 5.5){ sh = vec3(.24,.64,.64); md = vec3(.12,.50,.58); dp = vec3(.07,.36,.48); }
  float far = clamp(z/420., 0., 1.);
  vec2 q = P + vec2(uT*.35, uT*.55);
  float n1 = nz(q*vec2(.017, .013)).r, n2 = nz(q.yx*vec2(.041, .05) + uT*.004).g, n3 = nz(vec2(P.x*.030, P.y*.13 - uT*.05)).b;
  float dd = dep + (n1 - .5)*1.6 + (n2 - .5)*.7;
  vec3 c = mix(sh, md, smoothstep(.15, 2.2, dd)); c = mix(c, dp, smoothstep(2., 9., dd));
  // ripples: light and dark dashes lying across the view
  float r = n3*.6 + n2*.4; float k = 1. - far*.7;
  c *= 1. + .16*k*(step(.60, r) - step(r, .40)*.8);
  // the sky in it, more the flatter you look
  c = mix(c, mix(uSky, uHor, .55 + .4*far), .16 + .42*smoothstep(20., 700., z));
  // swell lines running to the shore
  if(kind < 2.5){ float sw = sin(dep*1.7 + uT*.9 + n1*7.); c = mix(c, c*1.18 + .05, smoothstep(.80, .96, sw)*k*smoothstep(12., 1.5, dep)); }
  // surf
  float w = .5 + .5*sin(uT*.75 + nz(vec2(P.y*.006, .3)).r*18.);
  float e1 = foam*(.10 + .55*w) , fn = nz(P*vec2(.09, .06) + vec2(0., uT*.02)).g;
  float f = step(dep + (fn - .5)*.8*foam, e1) ; float e2 = foam*(1.25 + .8*(1. - w)); f = max(f, foam*step(abs(dep - e2 + (n2 - .5)*1.1), .16 + .22*fn)*step(.38, fn));
  if(kind < 1.5) f = max(f, step(.80, fn*.55 + n1*.52)*step(1.2, dep)*step(.55, n3)*.75);
  c = mix(c, vec3(.96,.99,1.), clamp(f, 0., 1.)*.92);
  // glitter
  float s = hash(floor(P*vec2(2.2, 1.2)) + floor(uT*5. + hash(floor(P*2.))*9.)); gl_ = step(.985 - .012*uGlit, s)*k*uGlit*step(.45, n1); c = mix(c, vec3(1.), gl_*.85);
  return c;
}
vec3 railway(vec2 P, float W, vec2 fw, float s){
  vec3 c = mix(tile(TILE_BALLAST, P, 5.), vec3(.47,.43,.39), .52); float sl = fract(P.y/.62); float n = max(1., floor(2.*W/3.5 + .5)); float x = (P.x + W)/3.5; float lx = (fract(x) - .5)*3.5;
  float in_ = step(0., x)*step(x, n); float a = in_*band1(sl - .5, .21, max(fw.y/.62, .001))*band1(lx, 1.25, fw.x); vec3 wd = vec3(.62,.60,.56)*(.86 + .28*hash(vec2(floor(P.y/.62), floor(x)))); c = mix(c, wd, a*step(fw.y, .7) + a*.35*step(.7, fw.y));
  float rl = in_*max(band1(lx - .72, .055, fw.x), band1(lx + .72, .055, fw.x)); c = mix(c, vec3(.42,.36,.32), in_*max(band1(lx - .72, .11, fw.x), band1(lx + .72, .11, fw.x))); return mix(c, vec3(.86,.89,.92), rl);
}
vec3 road(vec2 P, vec2 fw, vec4 F, int i, out float gloss){
  float W = vE.z, lanes = max(1., floor(2.*W/3.5 + .5)), lx = (P.x + W)/3.5, li = floor(lx), f = fract(lx), s = P.y;
  bool lane = P.x > -W && P.x < W;
  vec4 big = nz(P*vec2(.021, .0045) + .37), fine = nz(P*vec2(.13, .05));
  vec3 a = tile(TILE_ASPHALT, P, 8.), b = tile(TILE_ASPHALT_OLD, P, 8.);
  float old = smoothstep(.50, .56, big.r*.62 + nz(vec2(li*.21 + .1, s/420.)).g*.42);
  if(!lane) old = 1.;
  vec3 c = mix(a*1.26, b*1.06, old);
  if(F.y > 1.5) c = mix(c, tile(TILE_CONCRETE, P, 8.)*.82, .55);
  c *= .90 + .20*big.g;
  if(lane){
    float tr = max(exp(-pow((f - .26)/.085, 2.)), exp(-pow((f - .74)/.085, 2.))); c *= 1. - tr*(.13 + .10*fine.r); c *= 1. - .09*exp(-pow((f - .5)/.05, 2.))*step(.4, fine.g);
    // a patch of newer tar here and there, sealed round its edge, and iron covers
    vec2 cell = vec2(li, floor(s/43.)); float h = hash(cell + floor(uGS/43.)); if(h > .80){ float L = 3. + h*9., y = fract(s/43.)*43. - 6. - h*14., x = (f - .5)*3.5; float ex = 1.15 - abs(x), ey = min(y, L - y); if(ex > 0. && ey > 0.){ c = a*1.02; if(min(ex, ey) < .07) c *= .78; } }
    else if(h < .20){ vec2 m = vec2((f - .5)*3.5 - .3, fract(s/43.)*43. - 20.); float r = length(m); float q = clamp((.40 - r)/fw.x + .5, 0., 1.); vec3 ir = vec3(.36,.35,.35)*(.8 + .4*step(.5, fract((m.x + m.y)*7.))*step(fw.y, .12)); if(r > .33) ir *= .6; c = mix(c, ir, q*step(fw.y, .5)); }
  }
  // paint, worn by the tyres
  float wear = .70 + .30*smoothstep(.30, .55, fine.g*.7 + big.b*.3); vec3 wh = vec3(.95,.94,.90), yl = vec3(.98,.74,.16);
  float dash = clamp((2. - abs(mod(s, 10.) - 2.))/max(fw.y, .001) + .5, 0., 1.); if(fw.y > 5.) dash = .4;
  float gore = F.x;                                             // widening before a split
  if(lx > .5 && lx < lanes - .5){ float k = floor(lx + .5); float o = (lx - k)*3.5; float isDiv = step(abs(k*3.5 - W - F.w), .5)*step(.05, gore); c = mix(c, wh, band1(o, .08, fw.x)*dash*wear*(1. - isDiv)); }
  c = mix(c, wh, max(band1(P.x - W + .10, .085, fw.x), band1(P.x + W - .10, .085, fw.x))*wear);
  if(vE.x < -W - .3) c = mix(c, yl, band1(P.x - vE.x - .14, .07, fw.x)*wear);
  if(gore > .02){ c = mix(c, wh, band1(P.x - F.w, .12, fw.x)*wear); float hw = (gore - .45)*1.8; if(hw > 0. && abs(P.x - F.w) < hw){ float z2 = fract((s + abs(P.x - F.w)*1.4)/3.); c = mix(c, wh, clamp((.24 - abs(z2 - .5))/(fw.y/3. + .001) + .5, 0., 1.)*wear); } }
  if(F.y > 1.5){ float j = band1(mod(s, 24.) - 12., .16, fw.y); c = mix(c, vec3(.20,.21,.23), j); }
  gloss = .35 + .5*old;
  return c;
}
void main(){
  vec2 P = vP.xy; P.y += uGS; float s = vP.y; gx = dFdx(P); gy = dFdy(P); vec2 fw = max(abs(gx) + abs(gy), vec2(1e-4)); fw = vec2(length(vec2(gx.x, gy.x)), length(vec2(gx.y, gy.y)));
  int i = clamp(int(s*.5 + .5), 0, uN - 1); vec4 S3 = texelFetch(uRow, ivec2(i, 3), 0), F = texelFetch(uRow, ivec2(i, 4), 0);
  bool R = vP.x > 0.; float d = R ? vP.x - vE.y : vE.x - vP.x; vec3 c; float glow = 0., gloss = 0.; float dep = vP.w - vP.z; float shw = 0.;
  vec4 n0 = nz(P*vec2(.055, .047)), n1 = nz(P*.0041 + .13);
  bool urban = (R ? S3.y : S3.x) > .5;
  if(d < 0. && d > -.30 && !urban && F.y < .5){ if(n0.r + n0.g*.4 > 1.02 + d*1.6) d = .02; }
  if(d < 0.){
    if(F.y > .5 && F.y < 1.5) c = railway(P, vE.z, fw, s); else c = road(P, fw, F, i, gloss);
    // building shadows reaching over the paving
    float a = vP.x - vE.x, b2 = vE.y - vP.x; shw = step(a, S3.z + (n0.r - .5)*.1);
    for(int k = 0; k < 4; k++) if(uXing[k].w > .5){ float q = s - uXing[k].x; if(abs(q) < 2.7 ){ c = tile(TILE_CONCRETE, P, 6.)*.80; c = mix(c, vec3(.30), band1(abs(q) - 2.5, .1, fw.y)); float g = max(band1(abs(q - .0) - .72, .10, fw.y), 0.); c = mix(c, vec3(.84,.87,.9), g); } }
  } else {
    // which land: the kind changes over a ragged line
    float jt = (n0.g - .5)*(5. + min(d, 60.)*.7); int j = clamp(int((s + jt)*.5 + .5), 0, uN - 1); vec4 T = texelFetch(uRow, ivec2(j, 5), 0); int set = int(R ? T.y : T.x);
    vec4 hd = texelFetch(uBand, ivec2(0, set), 0);
    if(dep > .0 && vP.w > -50.){ vec4 hn = hd; if(hd.x < .5) hn = vec4(R ? T.w : T.z, .5, 0., 0.); float g2; c = water(vec2(vP.x, P.y), dep, hn.x, hn.y, vZ, g2); glow = g2*.8; }
    else {
      float dn = d + (n0.r - .5)*min(3., .25 + d*.10)*step(.5, d)*(urban ? 0. : 1.); int k = 0; vec4 B = vec4(0.); for(int q = 0; q < 8; q++){ B = texelFetch(uBand, ivec2(1 + q, set), 0); if(dn < B.x) break; }
      float up = hd.z > .5 ? 0. : smoothstep(2.2, 5., vP.z + (n0.g - .5)*3.)*step(9., d); if(up > .5 && B.w < 2.) { bool bare = B.x > 1e8; if(d > 9.){ B.y = TILE_SCRUB; B.z = 9.; B.w = 0.; urban = false; } }
      float a = abs(vP.z); vec2 uv = vec2(vP.x + (R ? 1. : -1.)*a*step(.55, 1. - vN.y)*0. + (R ? a : -a)*.8*smoothstep(.2, .7, 1. - vN.y), P.y); c = tile(B.y, uv, B.z);
      // the same picture again, larger and turned, breaks up the repeat; broad patches of tone over that
      if(!urban){ vec3 c2 = tile(B.y, uv.yx*.37 + 3.7, B.z); if(B.w < .5) c = mix(c, c2, smoothstep(.42, .62, n0.b)*.55); }
      c *= .86 + .28*n1.r + (urban ? .0 : .10*(n0.b - .5) + .17*smoothstep(14., 60., d));
      if(B.w < .5 && !urban) c = mix(c, c*vec3(1.16, 1.05, .74), smoothstep(.55, .8, n1.g)*.55);
      // steep ground turns to earth and rock
      if(!urban){ float st = smoothstep(.36, .60, 1. - vN.y); if(st > 0.) c = mix(c, tile(TILE_ROCK, vec2(P.y, vP.z*1.4), 9.)*1.15, st*.8*step(.3, n0.a + st*.5)); }
      if(urban){ float st = smoothstep(.10, .26, 1. - vN.y); if(st > 0.) c = mix(c, tile(TILE_CONCRETE, vec2(P.y, vP.z), 6.)*.96, st); }
      if(vP.w > -50.){ float wt = smoothstep(.55, .0, -dep); c *= 1. - wt*.26; gloss = wt; }
      if(d < 40. && !R) shw = step(vP.x - vE.x, S3.z)*step(0., S3.z)*step(d, 3.6);
    }
  }
  // sun over the left shoulder; clouds drifting over the land
  float lam = dot(vN, normalize(vec3(-.50, .78, -.38)))/.76; float cl = smoothstep(.54, .66, nz(vec2(vP.x + uT*2.2, P.y)*.00135).r); float lit = clamp(lam, .0, 1.18)*(1. - shw*.92)*(1. - .30*cl*step(d, 1e8));
  vec3 L = mix(uShd, uLit, min(lit, 1.)) + uLit*max(0., lit - 1.)*.5;
  if(uHead > 0.){ float z = vZ, x = (vP.x - uCar.x); float zz = max(z - 7.4, 0.); float cone = smoothstep(50., 8., z)*smoothstep(1.2 + zz*.30, .5 + zz*.10, abs(x))*smoothstep(7.4, 10.5, z); L += uHead*vec3(1.0,.90,.66)*cone; }
  c *= L;
  if(uWet > 0.){ float rf = uWet*gloss*smoothstep(4., 60., vZ)*.75; vec3 rc = mix(uSky, uHor, .5); float pud = smoothstep(.55, .62, n0.r*.5 + n1.b*.5); c = mix(c*(1. - .28*uWet), rc, clamp(rf*.55 + pud*uWet*.35*step(d, 0.), 0., .7)); }
  float f = fogAt(vZ); c = mix(c, uHaze, f); o0 = vec4(c, 1.); o1 = vec4(vec3(glow)*(1. - f), 1.);
}`;
const VS_CARD = GLSL_PROJ + `
layout(location=0) in vec4 aC; layout(location=1) in vec4 aP; layout(location=2) in vec4 aUV; layout(location=3) in vec4 aQ;
uniform float uT, uFar; out vec3 vUV; out float vZ; out vec2 vS; out float vK;
void main(){
  int v = gl_VertexID; vec2 q = vec2(v == 1 || v == 2 || v == 4 ? 1. : 0., v == 2 || v == 4 || v == 5 ? 1. : 0.);
  // aP: side, up, width (negative = mirrored), height.  aQ: page, anchor, sway phase (+100 = no fade by size), shade
  float w = abs(aP.z), ax = aQ.y; float cz; vec4 c = clipOf(aC, aP.x, aP.y, cz); float k = uScr.x/max(cz, .01), hp = aP.w*k; float ph = fract(aQ.z)*6.283, sw = floor(aQ.z)*.1;
  vUV = vec3(mix(aUV.xy, aUV.zw, vec2(aP.z < 0. ? 1. - q.x : q.x, 1. - q.y)), aQ.x); vZ = cz; vS = vec2(aQ.w, q.y); vK = 1.;
  if(cz < .7 || cz > uFar || hp < 1.3 || (hp < 5. && fract(aQ.z*7.31) > hp*.2 + .1 && aP.w < 9.)){ gl_Position = vec4(2., 2., 2., 1.); return; }
  float dx = (q.x - (aP.z < 0. ? 1. - ax : ax))*w; if(sw > 0. && hp > 20.) dx += q.y*q.y*aP.w*.022*sw*(sin(uT*1.5 + ph) + .4*sin(uT*3.1 + ph*2.));
  float dz = .06 + cz*.004; c.x += dx*uScr.x/uScr.y; c.y += 2.*uScr.x/uScr.w*q.y*aP.w; c.z -= dz; gl_Position = c;
}`;
const FS_CARD = `
in vec3 vUV; in float vZ; in vec2 vS; in float vK; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1;
uniform sampler2DArray uPage, uLight; uniform float uEmis, uHead; uniform vec2 uCar;
` + GLSL_FOG + GLSL_SHARP + `
void main(){
  vec2 t = vUV.xy*2048., w = fwidth(t); vec4 p = texture(uPage, vec3(sharp(t, w)/2048., vUV.z)); float a = smoothstep(.30, .62, p.a); if(a < .08) discard;
  vec3 c = p.rgb/max(p.a, .01); float e = texture(uLight, vUV).r; vec3 L = mix(uShd, uLit, vS.x); if(uHead > 0.) L += uHead*.55*smoothstep(50., 8., vZ);
  c = c*L; vec3 g = p.rgb/max(p.a, .01)*e*uEmis; c += g*1.1; float f = fogAt(vZ); c = mix(c, uHaze, f); o0 = vec4(c, 1.)*a; o1 = vec4(g*(1. - f), 1.)*a;
}`;
// the same pictures lying on the ground as shadows, thrown away from the sun over the left shoulder
const VS_SHADOW = GLSL_PROJ + `
layout(location=0) in vec4 aC; layout(location=1) in vec4 aP; layout(location=2) in vec4 aUV; layout(location=3) in vec4 aQ;
uniform vec2 uSun; uniform float uFar; out vec3 vUV; out float vZ;
void main(){
  int v = gl_VertexID; vec2 q = vec2(v == 1 || v == 2 || v == 4 ? 1. : 0., v == 2 || v == 4 || v == 5 ? 1. : 0.); float w = abs(aP.z), ax = aP.z < 0. ? 1. - aQ.y : aQ.y; float h = min(aP.w, 14.);
  vec4 C = aC; float ds = q.y*h*uSun.y; C.x += sin(C.w)*ds; C.z -= cos(C.w)*ds; float cz; vec4 c = clipOf(C, aP.x + (q.x - ax)*w + q.y*h*uSun.x, aP.y + .02, cz);
  vUV = vec3(mix(aUV.xy, aUV.zw, vec2(aP.z < 0. ? 1. - q.x : q.x, 1. - q.y)), aQ.x); vZ = cz;
  if(cz > uFar || aP.w*uScr.x/max(cz, .1) < 9. || fract(aQ.w*8.) > .5) { gl_Position = vec4(2., 2., 2., 1.); return; }
  c.z -= .10 + cz*.012; gl_Position = c;
}`;
const FS_SHADOW = `
in vec3 vUV; in float vZ; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; uniform sampler2DArray uPage; uniform vec4 uInk; uniform float uFar;
void main(){ float a = texture(uPage, vUV).a; if(a < .45) discard; float k = uInk.a*smoothstep(uFar, uFar*.55, vZ); o0 = vec4(uInk.rgb*k, k); o1 = vec4(0.); }`;
// faces laid along or across the road: house fronts, rails, walls, tunnel, ships
const VS_FACE = GLSL_PROJ + `
layout(location=0) in vec4 aC; layout(location=1) in vec4 aP; layout(location=2) in vec4 aQ; out vec3 vUV; out float vZ; out vec2 vL; uniform float uFar;
void main(){ float cz; vec4 c = clipOf(aC, aP.x, aP.y, cz); c.z -= .03 + cz*.002; vUV = vec3(aP.zw, aQ.x); vL = aQ.yz; vZ = cz; gl_Position = c; }`;
const FS_FACE = `
in vec3 vUV; in float vZ; in vec2 vL; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; uniform sampler2DArray uPage, uLight; uniform float uEmis, uHead;
` + GLSL_FOG + GLSL_SHARP + `
void main(){
  vec2 t = vUV.xy*2048., w = fwidth(t); vec4 p = texture(uPage, vec3(sharp(t, w)/2048., vUV.z)); float a = smoothstep(.30, .62, p.a); if(a < .08) discard; vec3 b = p.rgb/max(p.a, .01);
  float e = texture(uLight, vUV).r*(1. + vL.y); vec3 L = mix(uShd, uLit, clamp(vL.x, 0., 1.)) + uLit*max(0., vL.x - 1.); if(uHead > 0.) L += uHead*.5*smoothstep(50., 6., vZ);
  vec3 c = b*L, g = b*e*uEmis; c += g*1.1; float f = fogAt(vZ); c = mix(c, uHaze, f); o0 = vec4(c, 1.)*a; o1 = vec4(g*(1. - f), 1.)*a;
}`;
// plain coloured triangles in the same space (wires, ribbons on the road)
const VS_FLAT = GLSL_PROJ + `
layout(location=0) in vec4 aC; layout(location=1) in vec4 aP; out vec4 vC; out float vZ; uniform float uBias;
void main(){ float cz; vec4 c = clipOf(aC, aP.x, aP.y, cz); c.z -= uBias*(.05 + cz*.004); vC = vec4(fract(floor(aP.z)/256.), fract(floor(aP.z/256.)/256.), floor(aP.z/65536.)/256., aP.w); vZ = cz; gl_Position = c; }`;
const FS_FLAT = `in vec4 vC; in float vZ; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; ` + GLSL_FOG + `
void main(){ vec3 c = mix(vC.rgb*uLit, uHaze, fogAt(vZ)); o0 = vec4(c, 1.)*vC.a; o1 = vec4(0.); }`;
// pictures placed by the CPU, in screen pixels at a depth: traffic, the player, smoke, sparks
const VS_DYN = `
layout(location=0) in vec3 aX; layout(location=1) in vec2 aT; layout(location=2) in vec4 aM; layout(location=3) in vec4 aN; layout(location=4) in vec4 aO;
uniform vec2 uSize; out vec2 vUV; out float vZ; flat out vec4 vM; flat out vec4 vN; flat out vec4 vO;
void main(){ vUV = aT; vM = aM; vN = aN; vO = aO; vZ = aX.z; gl_Position = vec4((aX.x/uSize.x*2. - 1.)*aX.z, (1. - aX.y/uSize.y*2.)*aX.z, aX.z - .8 - (.06 + aX.z*.004), aX.z); }`;
// a car: colour picture + mask (R paint, G crew/tyre, B lamps).  aM: paint rgb, shade; aN: second colour rgb, lamps; aO: layer mode, tread, fog k, alpha
const FS_CAR = `
in vec2 vUV; in float vZ; flat in vec4 vM; flat in vec4 vN; flat in vec4 vO; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1;
uniform sampler2D uCarT, uCarM; uniform vec2 uTex; uniform float uEmis, uHead, uT;
` + GLSL_FOG + GLSL_SHARP + `
vec3 ramp(float L, vec3 c){
  vec3 k0 = c*.10 + vec3(.02,.01,.05), k1 = c*.30 + vec3(.03,.01,.07), k2 = c*.62 + vec3(.02,0.,.04), k3 = c*.96, k4 = c*.92 + .13, k5 = c*.45 + vec3(.50,.52,.56);
  if(L < .22) return mix(k0, k1, L/.22); if(L < .42) return mix(k1, k2, (L - .22)/.20); if(L < .60) return mix(k2, k3, (L - .42)/.18); if(L < .76) return mix(k3, k4, (L - .60)/.16); if(L < .90) return mix(k4, k5, (L - .76)/.14); return mix(k5, vec3(1.), clamp((L - .90)/.10, 0., 1.));
}
void main(){
  vec2 w = fwidth(vUV); vec2 t = sharp(vUV, w)/uTex; vec4 p = texture(uCarT, t); float a = smoothstep(.30, .60, p.a); if(a < .08) discard; vec3 b = p.rgb/max(p.a, .01); vec4 m = texelFetch(uCarM, ivec2(vUV), 0);
  if(vO.x > .5 && m.g < .55) discard;                      // the front half only, over the crew
  if(m.r > .30){ float L = dot(b, vec3(.30,.59,.11)); L = floor(L*13. + .5)/13.; b = ramp(L, m.r > .75 ? vM.rgb : vN.rgb); }
  float tyre = step(.12, m.g)*step(fract(m.g*2.), .72)*step(.2, fract(m.g*2.)); if(tyre > 0. && vO.y > 0.) b *= .82 + .36*step(.5, fract(vUV.y*.25 + uT*vO.y));
  float br = 0.; float B = m.b; if(B > .85) br = vN.a; else if(B > .62) br = vN.a*.8; else if(B > .37) br = .25 + uHead; else if(B > .12) br = .0;
  if(B > .12 && B <= .37) br = max(0., vO.w - 1.);         // indicators
  vec3 lampC = B > .62 ? vec3(1., .16, .10) : B > .37 ? vec3(1., .95, .80) : vec3(1., .62, .10);
  vec3 L = mix(uShd, uLit, vM.a); if(uHead > 0. && vO.x < .5) L += uHead*.35*smoothstep(50., 6., vZ); vec3 c = b*L, g = lampC*br; c = mix(c, mix(b, lampC, .75) + .15, clamp(br, 0., 1.)); float f = fogAt(vZ)*vO.z; c = mix(c, uHaze, f); float al = a*min(1., vO.w > 1. ? 1. : vO.w); o0 = vec4(c, 1.)*al; o1 = vec4(g*(1. - f), 1.)*al;
}`;
// an atlas picture or a soft round thing. aM: page (-1 = round puff, -2 = plain), lit, glow, alpha; aN: tint rgb, fog
const FS_PIC = `
in vec2 vUV; in float vZ; flat in vec4 vM; flat in vec4 vN; flat in vec4 vO; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; uniform sampler2DArray uPage, uLight; uniform float uEmis, uHead;
` + GLSL_FOG + GLSL_SHARP + `
void main(){
  vec3 c; float a, e = 0.;
  if(vM.x < -2.5){
    // smoke and dust: a handful of round billows, lit from the upper left in three flat tones, breaking up as they thin
    vec2 q = vUV*2. - 1.; float d = -1.; vec2 n = vec2(0.); for(int i = 0; i < 6; i++){ float fi = float(i), an = vO.x*6.28 + fi*1.21, h = fract(vO.x*13.7 + fi*.381); vec2 ce = i == 5 ? vec2(0.) : vec2(cos(an), sin(an)*.8)*(.40 + .16*h); float rr = i == 5 ? .52 : .30 + .15*fract(h*7.3), k = rr - length(q - ce); if(k > d){ d = k; n = (q - ce)/rr; } }
    if(d < 0.) discard; vec2 cl = floor(gl_FragCoord.xy); float th = fract(sin(dot(floor(cl/3.), vec2(12.99, 78.23)))*43758.5); if(vO.y > .5 && th < (vO.y - .5)*2.2 && d < .34) discard;
    float l = dot(n, vec2(-.45, -.85)); c = vN.rgb*(l > .30 ? 1.03 : l > -.30 ? .93 : .78); a = 1.;
  }
  else if(vM.x < -.5){ c = vN.rgb; if(vM.x > -1.5){ vec2 q = vUV*2. - 1.; float r = length(q); a = r < .72 ? 1. : r < 1. ? .5 : 0.; if(a <= 0.) discard; c *= 1. - .22*step(.1, q.y + q.x*.5); } else a = 1.; e = vM.z; }
  else { vec2 w = fwidth(vUV); vec4 p = texture(uPage, vec3(sharp(vUV, w)/2048., vM.x)); a = smoothstep(.30, .62, p.a); if(a < .08) discard; c = p.rgb/max(p.a, .01)*vN.rgb; e = texture(uLight, vec3(vUV/2048., vM.x)).r*uEmis + vM.z; }
  vec3 L = mix(uShd, uLit, vM.y); if(uHead > 0.) L += uHead*.5*smoothstep(50., 6., vZ); vec3 g = c*e; c = vM.y > 1.5 ? c : c*L; c += g; float f = fogAt(vZ)*vN.a; c = mix(c, uHaze, f); a *= vM.w; o0 = vec4(c, 1.)*a; o1 = vec4(g*(1. - f), 1.)*a;
}`;
// a soft-edged dark shape on the ground under a vehicle; vUV -1..1
const FS_BLOB = `
in vec2 vUV; in float vZ; flat in vec4 vM; flat in vec4 vN; flat in vec4 vO; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1;
void main(){ vec2 q = abs(vUV); vec2 r = max(q - vec2(.72, .78), 0.)/vec2(.28, .22); float d = length(r); if(d > 1.) discard; float k = vM.a; o0 = vec4(vM.rgb*k, k); o1 = vec4(0.); }`;
const VS_FULL = `out vec2 vUV; void main(){ vec2 q = vec2(gl_VertexID == 1 ? 3. : -1., gl_VertexID == 2 ? 3. : -1.); vUV = q*.5 + .5; gl_Position = vec4(q, 1., 1.); }`;
const FS_SKY = `
in vec2 vUV; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1;
uniform vec2 uSize; uniform float uHy, uAz, uT, uBay, uNight; uniform vec3 uTop, uHor, uLow, uGlow, uCl, uCs, uHaze, uLit; uniform vec4 uSun, uBk; uniform sampler2D uCloud, uBackA, uBackB, uNoise;
const float PW = ${PANO_W}.;
float bayer(vec2 p){ ivec2 q = ivec2(p)&3; int m[16] = int[16](0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5); return (float(m[q.y*4 + q.x]) + .5)/16.; }
void main(){
  vec2 px = vec2(vUV.x*uSize.x, (1. - vUV.y)*uSize.y); float e = uHy - px.y, th = bayer(px); float x = px.x - uSize.x*.5; float az = uAz + x/${FOC}; 
  float t = clamp(e/300., 0., 1.); t = 1. - pow(1. - t, 1.7); t = floor(t*26. + th)/26.; vec3 c = mix(uHor, uTop, t);
  if(e < 0.) c = mix(uHor, uLow, clamp(-e/60., 0., 1.));
  // the sun and its glow
  vec2 sd = vec2(x - uSun.x, e - uSun.y); float r = length(sd); float g = exp(-r/ (uSun.w*1.0)); g = floor(g*14. + th)/14.; c = mix(c, uGlow, clamp(g*uSun.z, 0., .9)); float disc = step(r, 15.)*step(.01, uSun.z)*step(0., e); 
  if(uNight > 0. && e > 12.){ vec2 cell = floor(vec2(az*${FOC}, e)/3.); float h = fract(sin(dot(cell, vec2(12.9898, 78.233)))*43758.5453); c += step(.992, h)*uNight*(.5 + .5*sin(uT*2. + h*900.))*smoothstep(10., 90., e); }
  // clouds, two speeds
  float cu = az/6.2831853 + uT*.00018; if(e > -8. && e < 300.){ vec4 k = texture(uCloud, vec2(cu, 1. - (e + 8.)/308.)); float a = step(.5, k.a); vec3 cc = mix(uCs, uCl, clamp(k.r + (th - .5)*.05, 0., 1.)); cc = mix(cc, uHor, .55*smoothstep(110., 0., e)); disc *= 1. - a; c = mix(c, cc, a); }
  c = mix(c, uGlow*1.15, disc); float gl_ = disc*.9;
  // the land and the towns on the horizon
  float bu = az/6.2831853 + .5; if(e > -4. && e < 188.){ vec2 q = vec2(bu, 1. - (e + 4.)/192.); vec4 A = texture(uBackA, q), B = uBk.x > 0. ? texture(uBackB, q) : vec4(0.); float pick = step(th, uBk.x); vec4 K = mix(A, B, pick); if(K.a > .5){ vec3 b = K.rgb/K.a*uLit; b = mix(b, uHaze, uBk.y*(.55 + .45*smoothstep(60., 0., e))); c = b; gl_ = 0.; } }
  o0 = vec4(c, 1.); o1 = vec4(uGlow*gl_, 1.);
}`;
const FS_BRIGHT = `in vec2 vUV; out vec4 o; uniform sampler2D uA, uB; void main(){ vec3 c = texture(uA, vUV).rgb, g = texture(uB, vUV).rgb; float l = max(c.r, max(c.g, c.b)); o = vec4(g*1.0 + c*smoothstep(.90, 1.05, l)*.10, 1.); }`;
const FS_BLUR = `in vec2 vUV; out vec4 o; uniform sampler2D uA; uniform vec2 uD; void main(){ vec3 c = texture(uA, vUV).rgb*.28; c += (texture(uA, vUV + uD*1.4).rgb + texture(uA, vUV - uD*1.4).rgb)*.22; c += (texture(uA, vUV + uD*3.3).rgb + texture(uA, vUV - uD*3.3).rgb)*.11; c += (texture(uA, vUV + uD*5.4).rgb + texture(uA, vUV - uD*5.4).rgb)*.035; o = vec4(c, 1.); }`;
// the look: speed smear at the edges, bloom, grade, vignette, rain on the lens
const FS_LOOK = `
in vec2 vUV; out vec4 o; uniform sampler2D uA, uB; uniform vec2 uSize, uCtr; uniform float uSpeed, uBloom, uSat, uVig, uFlash, uT, uRain; uniform vec3 uGain, uLift, uFlashC;
float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7)))*43758.5453); }
void main(){
  vec2 q = vUV - uCtr; float r = length(q*vec2(1.25, 1.)); vec3 c = texture(uA, vUV).rgb;
  if(uSpeed > .01){ float k = uSpeed*smoothstep(.34, .85, r); if(k > .01){ vec3 s = c; for(int i = 1; i < 6; i++) s += texture(uA, uCtr + q*(1. - k*.013*float(i))).rgb; c = mix(c, s/6., .85); } }
  c += texture(uB, vUV).rgb*uBloom;
  if(uRain > 0.){ vec2 p = vUV*uSize; for(int i = 0; i < 3; i++){ float f = float(i); vec2 g = vec2(p.x + p.y*(.10 + .03*f) + q.x*uSpeed*40., p.y); vec2 cl = floor(vec2(g.x/(5. + f*3.), g.y/(46. + f*22.) + uT*(5. - f) + hash(vec2(floor(g.x/(5. + f*3.)), f))*9.)); float h = hash(cl + f*17.); vec2 fr = fract(vec2(g.x/(5. + f*3.), g.y/(46. + f*22.) + uT*(5. - f) + hash(vec2(floor(g.x/(5. + f*3.)), f))*9.)); if(h > 1. - uRain*.34 && fr.x < .22 && fr.y > .3 && fr.y < .75) c = mix(c, vec3(.80,.88,.98), .30 - f*.06); } }
  float l = dot(c, vec3(.30,.59,.11)); c = mix(vec3(l), c, uSat); c = c*uGain + uLift*(1. - l); c = mix(c, uFlashC, uFlash);
  c *= 1. - uVig*smoothstep(.42, .98, r); o = vec4(c, 1.);
}`;
const FS_OUT = `in vec2 vUV; out vec4 o; uniform sampler2D uA; uniform vec2 uSize, uOut; void main(){ vec2 t = vUV*uSize, w = uSize/uOut; vec2 f = fract(t) - .5; vec2 p = floor(t) + .5 + clamp(f/w*1., -.5, .5)*1.; vec2 s = floor(t - .5) + .5; vec2 k = clamp((t - s - .5)/w + .5, 0., 1.); o = texture(uA, (s + k)/uSize); }`;
