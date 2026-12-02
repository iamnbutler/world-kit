// Render-style explorations: the kit's scenes drawn without the pixel pass, through one of a few post stacks.
// Opt-in only (?style=<name> on the rig); the rig's own pixel pass is untouched and stays the default.
//
// Every style starts from the same G-buffer: the rig's own materials (Lambert on palette vertex colours and drawn
// textures, the ground and water shaders) rendered at the output size × SS, with the colour in target 0, the
// view-space normal and outline id in target 2 (materials.ts writes both on every draw) and a float depth texture.
// The passes after it are full-screen quads at the output size:
//   resolve  box-filters the supersampled colour (and, for toon, finds ink edges at the supersampled size, so the
//            lines come out antialiased)
//   ao       ambient occlusion from depth + normals (orthographic, so view positions are exact), then a depth-aware blur
//   comp     AO, exposure, tone map, grade, background, ink: display-referred colour from here on
//   extra    tilt-shift: depth of field; painterly: Kuwahara, pigment edges, paper
import * as THREE from 'three';
import { band } from '../src/materials';

type Layout = { x: number; y: number; w: number; h: number; artW: number; artH: number; scale: number };
type World = { scene: THREE.Scene; sun: THREE.DirectionalLight; hemi: THREE.HemisphereLight; points: { l: THREE.PointLight; base: number }[]; desc: any };

type Cfg = {
  ss: number;
  band: boolean;
  bands?: number[]; bandFloor?: number;
  filter: 'nearest' | 'linear';
  shadowRadius: number;
  // light, relative to the scene's own time of day
  sunScale: number; hemiScale: number; sunColor?: string; sky?: string; ground?: string; sunDir?: [number, number, number];
  ao: number; aoRadius: number;
  exposure: number; tonemap: 'aces' | 'agx' | 'none';
  sat: number; contrast: number; warm: number; lift: number;
  bgTop: string; bgBottom: string;
  ink?: { width: number; color: string; depth: number; crease: number; inner: number };
  vignette: number;
  dof?: { near: number; far: number; max: number };
  paint?: { radius: number; edges: number; paper: number };
  bloom?: number;
  smoothGround: boolean;
};

const BASE: Cfg = {
  ss: 2, band: false, filter: 'nearest', shadowRadius: 3,
  sunScale: 1, hemiScale: 1, ao: 0, aoRadius: 0.6,
  exposure: 1, tonemap: 'aces', sat: 1, contrast: 1, warm: 0, lift: 0,
  bgTop: '#d9dccf', bgBottom: '#b7bca8', vignette: 0, smoothGround: true,
};

export const STYLES: Record<string, Partial<Cfg>> = {
  // smooth low-poly diorama: soft sun, sky bounce, AO in the creases, a filmic tone map
  diorama: {
    ss: 2, filter: 'linear', shadowRadius: 4, sunScale: 1.0, hemiScale: 1.0, sunColor: '#fff1dc', sky: '#cfdcf0', ground: '#8a7f62',
    ao: 0.85, aoRadius: 0.75, exposure: 1.05, tonemap: 'agx', sat: 1.12, contrast: 1.06, warm: 0.02, lift: 0.0,
    bgTop: '#e6e3d6', bgBottom: '#c9c6b4', vignette: 0.12,
  },
  // tilt-shift miniature: low warm sun, saturated, a narrow band of focus
  tiltshift: {
    ss: 2, filter: 'linear', shadowRadius: 3, sunScale: 1.15, hemiScale: 0.8, sunColor: '#ffe6c2', sky: '#b4cbee', ground: '#7d6a4c', sunDir: [-0.55, 0.62, 0.55],
    ao: 0.8, aoRadius: 0.6, exposure: 1.12, tonemap: 'agx', sat: 1.4, contrast: 1.1, warm: 0.012, lift: 0.0,
    bgTop: '#e8e2d0', bgBottom: '#cfc6ae', vignette: 0.3,
    dof: { near: 3.5, far: 12, max: 9 }, bloom: 0.15,
  },
  // toon: three flat light bands, cool coloured shade, ink lines
  toon: {
    ss: 2, band: true, bands: [0.62, 0.62, 1.0, 1.0, 1.0], bandFloor: 0.62, filter: 'nearest', shadowRadius: 1,
    sunScale: 1.1, hemiScale: 1.0, sunColor: '#fff6e6', sky: '#b4b2e2', ground: '#8a78a0',
    ao: 0, exposure: 1.6, tonemap: 'aces', sat: 1.2, contrast: 1.0, warm: 0, lift: 0,
    bgTop: '#f1ead6', bgBottom: '#f1ead6', vignette: 0,
    ink: { width: 1.8, color: '#2b1d24', depth: 0.35, crease: 0.5, inner: 0.45 },
  },
  // toon, darker and moodier: the same machinery (two light bands, coloured shade, ink) with the light and grade pulled
  // down in different directions
  'toon-calm': {   // the first toon, toned down: less exposure, deeper shade, quieter colour
    ss: 2, band: true, bands: [0.5, 0.5, 0.92, 0.92, 0.92], bandFloor: 0.5, filter: 'nearest', shadowRadius: 1,
    sunScale: 1.05, hemiScale: 0.95, sunColor: '#fff1dc', sky: '#9a9cc8', ground: '#7a6c80',
    ao: 0, exposure: 1.18, tonemap: 'aces', sat: 1.02, contrast: 1.04, warm: 0.005, lift: 0,
    bgTop: '#d9d3c2', bgBottom: '#cfc8b4', vignette: 0.12,
    ink: { width: 1.8, color: '#271a20', depth: 0.35, crease: 0.5, inner: 0.45 },
  },
  'toon-overcast': {   // a grey day: weak cool sun, strong sky, muted and a little faded
    ss: 2, band: true, bands: [0.56, 0.56, 0.8, 0.8, 0.8], bandFloor: 0.56, filter: 'nearest', shadowRadius: 2,
    sunScale: 0.55, hemiScale: 1.25, sunColor: '#e6ebf0', sky: '#aab3c2', ground: '#77786e',
    ao: 0, exposure: 1.22, tonemap: 'aces', sat: 0.78, contrast: 0.97, warm: -0.012, lift: 0.025,
    bgTop: '#c3c7c8', bgBottom: '#b3b8b8', vignette: 0.15,
    ink: { width: 1.7, color: '#262a30', depth: 0.35, crease: 0.5, inner: 0.4 },
  },
  'toon-golden': {   // late afternoon: a low amber key from the front left, long shadows in deep violet
    ss: 2, band: true, bands: [0.42, 0.42, 0.95, 0.95, 0.95], bandFloor: 0.42, filter: 'nearest', shadowRadius: 1,
    sunScale: 1.15, hemiScale: 0.8, sunColor: '#ffc68c', sky: '#7d78a8', ground: '#6a5a58', sunDir: [-0.75, 0.6, 0.42],
    ao: 0, exposure: 1.2, tonemap: 'aces', sat: 1.08, contrast: 1.06, warm: 0.012, lift: 0,
    bgTop: '#c9a98a', bgBottom: '#a88a74', vignette: 0.28,
    ink: { width: 1.8, color: '#24142a', depth: 0.35, crease: 0.5, inner: 0.45 },
  },
  'toon-dusk': {   // blue hour: the sun just a rim of rose, a deep blue sky doing most of the light, lamps glowing
    ss: 2, band: true, bands: [0.45, 0.45, 0.85, 0.85, 0.85], bandFloor: 0.45, filter: 'nearest', shadowRadius: 1,
    sunScale: 0.55, hemiScale: 1.15, sunColor: '#ffa890', sky: '#5866a0', ground: '#3a3850', sunDir: [-0.6, 0.62, -0.35],
    ao: 0, exposure: 1.1, tonemap: 'aces', sat: 0.95, contrast: 1.05, warm: -0.01, lift: 0.01,
    bgTop: '#3e4466', bgBottom: '#2c3050', vignette: 0.35,
    ink: { width: 1.8, color: '#14121f', depth: 0.35, crease: 0.5, inner: 0.45 },
  },
  'toon-grim': {   // a darker world: earthy and desaturated, a hard pale sun, heavy ink, a closing vignette
    ss: 2, band: true, bands: [0.45, 0.45, 0.9, 0.9, 0.9], bandFloor: 0.45, filter: 'nearest', shadowRadius: 1,
    sunScale: 1.0, hemiScale: 0.85, sunColor: '#ece6d2', sky: '#707a84', ground: '#4e4a40',
    ao: 0, exposure: 1.32, tonemap: 'aces', sat: 0.62, contrast: 1.14, warm: 0.004, lift: 0,
    bgTop: '#5a5a54', bgBottom: '#44443f', vignette: 0.4,
    ink: { width: 2.3, color: '#151315', depth: 0.3, crease: 0.55, inner: 0.55 },
  },
  // painterly: the diorama's light, then a Kuwahara filter, pigment pooling at the edges and paper grain
  painterly: {
    ss: 1, filter: 'linear', shadowRadius: 6, sunScale: 1.0, hemiScale: 1.05, sunColor: '#fff0d6', sky: '#c8d8ee', ground: '#8f8466',
    ao: 0.7, aoRadius: 0.9, exposure: 1.08, tonemap: 'agx', sat: 1.08, contrast: 1.0, warm: 0.03, lift: 0.03,
    bgTop: '#efe8d8', bgBottom: '#e4dcc8', vignette: 0,
    paint: { radius: 10, edges: 1.0, paper: 0.8 },
  },
};

const hex = (h: string) => { const c = new THREE.Color(h); return new THREE.Vector3(c.r, c.g, c.b); };   // linear

const HEAD = /* glsl */ `
precision highp float;
varying vec2 vUv;
uniform sampler2D tColor, tNormal, tDepth, tPrev, tAux;
uniform vec2 uTexel, uSSTexel; uniform float uSS;
uniform vec4 uOrtho; uniform float uNear, uFar;
float depthAt(vec2 uv){ return texture2D(tDepth, uv).r; }
float viewZ(vec2 uv){ return uNear + depthAt(uv) * (uFar - uNear); }      // orthographic: depth is linear
vec3 viewPos(vec2 uv){ return vec3(mix(uOrtho.x, uOrtho.y, uv.x), mix(uOrtho.z, uOrtho.w, uv.y), -viewZ(uv)); }
vec3 normalAt(vec2 uv){ return normalize(texture2D(tNormal, uv).rgb * 2.0 - 1.0); }
float oidAt(vec2 uv){ return floor(texture2D(tNormal, uv).a * 255.0 + 0.5); }
bool isBg(vec2 uv){ return depthAt(uv) > 0.99999; }
float luma(vec3 c){ return dot(c, vec3(0.2126, 0.7152, 0.0722)); }
float h21(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vnoise(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f);
  return mix(mix(h21(i), h21(i+vec2(1,0)), f.x), mix(h21(i+vec2(0,1)), h21(i+vec2(1,1)), f.x), f.y); }
float fbm(vec2 p){ float s = 0.0, a = 0.5; for (int i = 0; i < 5; i++) { s += a * vnoise(p); p *= 2.03; a *= 0.5; } return s; }
`;
const VERT = `varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }`;

// box resolve of the supersampled colour; ink coverage (toon) from depth, id and crease edges per subsample
const RESOLVE = (ink: boolean) => HEAD + /* glsl */ `
uniform float uInkW, uInkDepth, uInkCrease, uInkInner;
float edgeAt(vec2 uv){
  if (isBg(uv)) {
    // the background side of a silhouette still draws the line, so it is centred on the edge
    float e = 0.0;
    for (int i = 0; i < 4; i++) { vec2 o = vec2(i == 0 ? 1.0 : i == 1 ? -1.0 : 0.0, i == 2 ? 1.0 : i == 3 ? -1.0 : 0.0) * uSSTexel * uInkW;
      if (!isBg(uv + o)) e = 1.0; }
    return e;
  }
  float z = viewZ(uv); vec3 n = normalAt(uv); float id = oidAt(uv);
  float e = 0.0;
  for (int i = 0; i < 8; i++) {
    float a = float(i) * 0.785398;
    vec2 o = vec2(cos(a), sin(a)) * uSSTexel * uInkW;
    vec2 q = uv + o;
    if (isBg(q)) { e = 1.0; continue; }
    float zq = viewZ(q);
    if (zq - z > uInkDepth) e = max(e, abs(oidAt(q) - id) > 0.5 || zq - z > 2.0 ? 1.0 : uInkInner + 0.2);   // only the nearer side draws a depth line: one line, not two
    else if (abs(oidAt(q) - id) > 0.5 && zq > z - 0.02) e = max(e, uInkInner + 0.25);
    else if (dot(normalAt(q), n) < uInkCrease) e = max(e, uInkInner);
  }
  return e;
}
void main(){
  vec3 c = vec3(0.0); float ink = 0.0;
  float n = uSS;
  for (float y = 0.0; y < 4.0; y++) for (float x = 0.0; x < 4.0; x++) {
    if (x >= n || y >= n) continue;
    vec2 uv = vUv + (vec2(x, y) + 0.5 - 0.5 * n) * uSSTexel;
    c += texture2D(tColor, uv).rgb;
    ${ink ? 'ink += edgeAt(uv);' : ''}
  }
  gl_FragColor = vec4(c / (n * n), ink / (n * n));
}`;

// orthographic SSAO: hemisphere samples around the view position, projected straight back to uv
const AO = HEAD + /* glsl */ `
uniform float uRadius;
void main(){
  if (isBg(vUv)) { gl_FragColor = vec4(1.0); return; }
  vec3 P = viewPos(vUv), N = normalAt(vUv);
  float ang = 6.2831853 * fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))));
  vec3 t = normalize(abs(N.z) < 0.9 ? cross(N, vec3(0,0,1)) : cross(N, vec3(1,0,0))); vec3 b = cross(N, t);
  float occ = 0.0, tot = 0.0;
  for (int i = 0; i < 24; i++) {
    float fi = float(i) + 0.5;
    float r = sqrt(fi / 24.0), th = fi * 2.39996 + ang;
    float h = sqrt(max(0.0, 1.0 - r * r));
    float s = mix(0.15, 1.0, fract(fi * 0.618 + ang)) * uRadius;
    vec3 d = (t * cos(th) * r + b * sin(th) * r + N * h) * s;
    vec3 S = P + d;
    vec2 q = vec2((S.x - uOrtho.x) / (uOrtho.y - uOrtho.x), (S.y - uOrtho.z) / (uOrtho.w - uOrtho.z));
    if (q.x < 0.0 || q.y < 0.0 || q.x > 1.0 || q.y > 1.0) continue;
    float sz = -viewZ(q);
    float dz = sz - S.z;                                       // > 0: the surface there is nearer the camera than the sample
    occ += step(0.02, dz) * smoothstep(0.0, 1.0, uRadius * 1.5 / max(abs(sz - P.z), 1e-3));
    tot += 1.0;
  }
  float ao = 1.0 - occ / max(tot, 1.0);
  gl_FragColor = vec4(vec3(ao), 1.0);
}`;
const AO_BLUR = HEAD + /* glsl */ `
void main(){
  float z = viewZ(vUv), s = 0.0, w = 0.0;
  for (int y = -3; y <= 3; y++) for (int x = -3; x <= 3; x++) {
    vec2 q = vUv + vec2(float(x), float(y)) * uTexel;
    float k = exp(-float(x*x + y*y) / 8.0) * exp(-abs(viewZ(q) - z) * 6.0);
    s += texture2D(tPrev, q).r * k; w += k;
  }
  gl_FragColor = vec4(vec3(s / w), 1.0);
}`;

// exposure, AO, tone map, grade, background, ink, vignette: display-referred out
const COMP = HEAD + /* glsl */ `
uniform float uAO, uExposure, uTone, uSat, uContrast, uWarm, uLift, uVignette, uHasAO;
uniform vec3 uBgTop, uBgBot, uInk;
vec3 aces(vec3 x){ return clamp((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14), 0.0, 1.0); }
// AgX (Troy Sobotka), the punchy-free base look: kinder to saturated palette colours than ACES
vec3 agx(vec3 c){
  const mat3 m = mat3(0.842479062253094, 0.0423282422610123, 0.0423756549057051, 0.0784335999999992, 0.878468636469772, 0.0784336,
                      0.0792237451477643, 0.0791661274605434, 0.879142973793104);
  c = m * c;
  c = clamp(log2(max(c, 1e-10)), -12.47393, 4.026069);
  c = (c + 12.47393) / 16.5;
  vec3 x2 = c * c, x4 = x2 * x2;
  c = 15.5 * x4 * x2 - 40.14 * x4 * c + 31.96 * x4 - 6.868 * x2 * c + 0.4298 * x2 + 0.1191 * c - 0.00232;
  const mat3 mi = mat3(1.19687900512017, -0.0528968517574562, -0.0529716355144438, -0.0980208811401368, 1.15190312990417, -0.0980434501171241,
                       -0.0990297440797205, -0.0989611768448433, 1.15107367264116);
  c = mi * c;
  return pow(max(c, 0.0), vec3(2.2));   // back to linear
}
vec3 toSRGB(vec3 c){ c = max(c, vec3(0.0)); return mix(c * 12.92, 1.055 * pow(c, vec3(1.0/2.4)) - 0.055, step(0.0031308, c)); }
void main(){
  vec4 r = texture2D(tPrev, vUv);
  vec3 c = r.rgb;
  bool bg = isBg(vUv);
  if (uHasAO > 0.5 && !bg) { float ao = texture2D(tAux, vUv).r; c *= mix(1.0, ao, uAO); }
  c *= uExposure;
  if (uTone > 1.5) c = agx(c); else if (uTone > 0.5) c = aces(c);
  vec3 d = toSRGB(c);
  if (bg) d = toSRGB(mix(uBgBot, uBgTop, smoothstep(0.0, 1.0, vUv.y)));
  // grade in display space
  float l = luma(d);
  d = mix(vec3(l), d, uSat);
  d = (d - 0.5) * uContrast + 0.5;
  d += vec3(uWarm, uWarm * 0.35, -uWarm);
  d = uLift + d * (1.0 - uLift);
  d = mix(d, toSRGB(uInk), clamp(r.a, 0.0, 1.0));
  vec2 v = vUv - 0.5; d *= 1.0 - uVignette * smoothstep(0.25, 0.85, length(v * vec2(1.0, 1.25)));
  gl_FragColor = vec4(clamp(d, 0.0, 1.0), 1.0);
}`;

// tilt-shift: circle of confusion from the distance to the focus plane, a golden-angle gather that takes a tap only
// if that tap is itself at least as blurred as the distance to it (so sharp foreground does not smear onto the blur)
const DOF = HEAD + /* glsl */ `
uniform float uFocusZ, uNearF, uFarF, uMax, uBloom; uniform vec3 uFocusV, uFwdV;
// a tilt-shift lens tilts its plane of focus onto the ground: blur grows with distance along the ground from the focus
// line (camera-forward, measured horizontally), and so a tree standing on that line stays sharp from root to crown
float coc(vec2 uv){
  if (isBg(uv)) return uMax;
  vec3 P = viewPos(uv) - uFocusV;
  return uMax * smoothstep(uNearF, uFarF, abs(dot(P, uFwdV)));
}
void main(){
  float c0 = coc(vUv);
  vec3 acc = texture2D(tPrev, vUv).rgb; float w = 1.0;
  vec3 glow = vec3(0.0);
  for (int i = 1; i < 96; i++) {
    float fi = float(i);
    float r = sqrt(fi / 96.0) * uMax;
    if (r > max(c0, 0.5)) continue;
    float th = fi * 2.39996;
    vec2 q = vUv + vec2(cos(th), sin(th)) * r * uTexel;
    float cq = coc(q);
    float k = smoothstep(r - 1.0, r + 0.5, cq);
    vec3 s = texture2D(tPrev, q).rgb;
    acc += s * k; w += k;
  }
  vec3 c = acc / w;
  // a soft bloom off the brightest parts
  for (int i = 0; i < 16; i++) { float th = float(i) * 2.39996; float r = (2.0 + float(i) * 1.6);
    vec3 s = texture2D(tPrev, vUv + vec2(cos(th), sin(th)) * r * uTexel).rgb; glow += max(s - 0.72, 0.0); }
  c += glow / 16.0 * uBloom * 3.0;
  gl_FragColor = vec4(c, 1.0);
}`;

// generalised Kuwahara (Kyprianidis et al., polynomial sector weights): 8 sectors over a disc, each sector's mean
// weighted by how flat it is, so colour fills shapes like a loaded brush and edges stay
const KUWA = HEAD + /* glsl */ `
uniform float uRadius;
void main(){
  vec3 m[8]; vec3 s[8]; float w[8];
  for (int k = 0; k < 8; k++) { m[k] = vec3(0.0); s[k] = vec3(0.0); w[k] = 0.0; }
  float R = uRadius;
  float zeta = 2.0 / R, eta = 0.84;   // polynomial weights' overlap
  vec3 c0 = texture2D(tPrev, vUv).rgb;
  for (int k = 0; k < 8; k++) { m[k] += c0; s[k] += c0 * c0; w[k] += 1.0; }
  for (int j = -12; j <= 12; j++) for (int i = -12; i <= 12; i++) {
    vec2 v = vec2(float(i), float(j)) / R;
    if (dot(v, v) > 1.0 || (i == 0 && j == 0)) continue;
    if (abs(float(i)) > R || abs(float(j)) > R) continue;
    vec3 c = texture2D(tPrev, vUv + vec2(float(i), float(j)) * uTexel).rgb;
    vec3 cc = c * c;
    float sum = 0.0; float wx[8];
    float vxx = zeta - eta * v.x * v.x, vyy = zeta - eta * v.y * v.y;
    float z;
    z = max(0.0, v.y + vxx); wx[0] = z * z; sum += wx[0];
    z = max(0.0, -v.x + vyy); wx[2] = z * z; sum += wx[2];
    z = max(0.0, -v.y + vxx); wx[4] = z * z; sum += wx[4];
    z = max(0.0, v.x + vyy); wx[6] = z * z; sum += wx[6];
    vec2 u = 0.70710678 * vec2(v.x - v.y, v.x + v.y);
    vxx = zeta - eta * u.x * u.x; vyy = zeta - eta * u.y * u.y;
    z = max(0.0, u.y + vxx); wx[1] = z * z; sum += wx[1];
    z = max(0.0, -u.x + vyy); wx[3] = z * z; sum += wx[3];
    z = max(0.0, -u.y + vxx); wx[5] = z * z; sum += wx[5];
    z = max(0.0, u.x + vyy); wx[7] = z * z; sum += wx[7];
    float g = exp(-3.125 * dot(v, v)) / max(sum, 1e-5);
    for (int k = 0; k < 8; k++) { float wk = wx[k] * g; m[k] += c * wk; s[k] += cc * wk; w[k] += wk; }
  }
  vec3 o = vec3(0.0); float ow = 0.0;
  for (int k = 0; k < 8; k++) {
    vec3 mk = m[k] / w[k]; vec3 sk = abs(s[k] / w[k] - mk * mk);
    float sig = sk.r + sk.g + sk.b;
    float a = 1.0 / (1.0 + pow(255.0 * sig, 4.0));
    o += mk * a; ow += a;
  }
  gl_FragColor = vec4(o / ow, 1.0);
}`;
// watercolour/gouache finish: pigment darkening at colour edges, granulation in the paper's tooth, paper grain
const PAPER = HEAD + /* glsl */ `
uniform float uEdges, uPaper; uniform vec2 uRes;
void main(){
  vec2 px = vUv * uRes;
  // a slight wobble, as a brush never follows the edge exactly
  vec2 wob = (vec2(vnoise(px / 18.0), vnoise(px / 18.0 + 7.3)) - 0.5) * 2.2 * uTexel;
  vec3 c = texture2D(tPrev, vUv + wob).rgb;
  float gx = 0.0, gy = 0.0;
  for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) {
    float l = luma(texture2D(tPrev, vUv + wob + vec2(float(i), float(j)) * uTexel * 1.5).rgb);
    gx += l * float(i) * (j == 0 ? 2.0 : 1.0); gy += l * float(j) * (i == 0 ? 2.0 : 1.0);
  }
  float e = smoothstep(0.03, 0.25, length(vec2(gx, gy)));
  c *= 1.0 - 0.28 * uEdges * e;                                   // pigment pools where a wash meets another
  float paper = fbm(px / 3.0) * 0.6 + fbm(px / 40.0) * 0.4;
  float fibre = vnoise(vec2(px.x / 2.0, px.y / 26.0));
  float tooth = paper * 0.8 + fibre * 0.2;
  c *= mix(1.0, 0.86 + 0.24 * tooth, uPaper);                     // grain everywhere
  c = mix(c, c * c * 1.15, uPaper * 0.25 * smoothstep(0.55, 0.3, tooth) * (1.0 - luma(c)));   // granulation in the hollows
  vec3 paperCol = vec3(0.965, 0.945, 0.9);
  c = mix(c, paperCol, 0.05 * uPaper);
  gl_FragColor = vec4(clamp(c, 0.0, 1.0), 1.0);
}`;
// The rig's ground is drawn for the pixel pass: its material map is 8 texels a unit, read nearest (stair-stepped edges
// at full resolution), its marks are dithered on an 8-per-unit grid and it has single-texel tufts. For the smooth
// styles: the material at a point is the one with the most bilinear weight among the four texels around it (a smooth
// contour), with a slight wobble; the dither is fine enough to read as a gradient, and the tufts go.
const GROUND_MATAT = 'int matAt(vec2 xz){ vec2 uv = (xz - uAt + 0.5 * uSize) / uSize; return int(texture2D(uMap, uv).r * 255.0 / 40.0 + 0.5); }';
const GROUND_SMOOTH = /* glsl */ `int matId(vec2 uv){ return int(texture2D(uMap, uv).r * 255.0 / 40.0 + 0.5); }
int matAt(vec2 xz){
  xz += (vec2(vnoise(xz * 1.3), vnoise(xz * 1.3 + 5.2)) - 0.5) * 0.3;
  vec2 tp = (xz - uAt + 0.5 * uSize) * 8.0 - 0.5, i = floor(tp), f = fract(tp), ts = 1.0 / (uSize * 8.0);
  int a = matId((i + vec2(0.5, 0.5)) * ts), b = matId((i + vec2(1.5, 0.5)) * ts), c = matId((i + vec2(0.5, 1.5)) * ts), d = matId((i + vec2(1.5, 1.5)) * ts);
  float wa = (1.0 - f.x) * (1.0 - f.y), wb = f.x * (1.0 - f.y), wc = (1.0 - f.x) * f.y, wd = f.x * f.y;
  float sa = wa + (b == a ? wb : 0.0) + (c == a ? wc : 0.0) + (d == a ? wd : 0.0);
  float sb = wb + (a == b ? wa : 0.0) + (c == b ? wc : 0.0) + (d == b ? wd : 0.0);
  float sc = wc + (a == c ? wa : 0.0) + (b == c ? wb : 0.0) + (d == c ? wd : 0.0);
  float sd = wd + (a == d ? wa : 0.0) + (b == d ? wb : 0.0) + (c == d ? wc : 0.0);
  int m = a; float s = sa;
  if (sb > s) { m = b; s = sb; } if (sc > s) { m = c; s = sc; } if (sd > s) { m = d; s = sd; }
  return m;
}`;
export function smoothGround(frag: string) {
  return frag.replace(GROUND_MATAT, GROUND_SMOOTH)
    .replace('vec2 cell = floor(xz * 8.0);', 'vec2 cell = floor(xz * 96.0);')
    .replace('if (t > 0.9875 && light', 'if (t > 2.0 && light')
    .replace(/vec2\(0\.2, 0\.0\)/g, 'vec2(0.09, 0.0)').replace(/vec2\(0\.0, 0\.2\)/g, 'vec2(0.0, 0.09)')
    .replace('if (t > 0.985) return uDirt[1];', 'if (t > 0.97 && length(fract(xz / 0.14) - 0.5) < 0.32) return mix(uDirt[1], uDirt[2], 0.5);');
}

const BLIT = `precision highp float; varying vec2 vUv; uniform sampler2D tPrev; void main(){ gl_FragColor = vec4(texture2D(tPrev, vUv).rgb, 1.0); }`;

export function makeStyle(name: string, renderer: THREE.WebGLRenderer, qs: URLSearchParams) {
  const over = STYLES[name];
  if (!over) throw new Error(`unknown style ${name}: ${Object.keys(STYLES).join(', ')}`);
  const cfg: Cfg = { ...BASE, ...over };
  if (qs.get('ss')) cfg.ss = Number(qs.get('ss'));
  renderer.shadowMap.type = THREE.PCFShadowMap;
  if (cfg.bands) band.levels.value = cfg.bands;
  if (cfg.bandFloor !== undefined) band.floor.value = cfg.bandFloor;

  const quadCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2));
  const quadScene = new THREE.Scene(); quadScene.add(quad);
  const U = {
    tColor: { value: null as any }, tNormal: { value: null as any }, tDepth: { value: null as any }, tPrev: { value: null as any }, tAux: { value: null as any },
    uTexel: { value: new THREE.Vector2() }, uSSTexel: { value: new THREE.Vector2() }, uSS: { value: cfg.ss }, uRes: { value: new THREE.Vector2() },
    uOrtho: { value: new THREE.Vector4() }, uNear: { value: 1 }, uFar: { value: 160 },
    uInkW: { value: (cfg.ink?.width ?? 1) * cfg.ss }, uInkDepth: { value: cfg.ink?.depth ?? 0.3 }, uInkCrease: { value: cfg.ink?.crease ?? 0.6 }, uInkInner: { value: cfg.ink?.inner ?? 0.5 },
    uRadius: { value: cfg.aoRadius },
    uAO: { value: cfg.ao }, uHasAO: { value: cfg.ao > 0 ? 1 : 0 }, uExposure: { value: cfg.exposure }, uTone: { value: cfg.tonemap === 'agx' ? 2 : cfg.tonemap === 'aces' ? 1 : 0 },
    uSat: { value: cfg.sat }, uContrast: { value: cfg.contrast }, uWarm: { value: cfg.warm }, uLift: { value: cfg.lift }, uVignette: { value: cfg.vignette },
    uBgTop: { value: hex(cfg.bgTop) }, uBgBot: { value: hex(cfg.bgBottom) }, uInk: { value: hex(cfg.ink?.color ?? '#000000') },
    uFocusZ: { value: 70 }, uFocusV: { value: new THREE.Vector3() }, uFwdV: { value: new THREE.Vector3() }, uNearF: { value: cfg.dof?.near ?? 1 }, uFarF: { value: cfg.dof?.far ?? 10 }, uMax: { value: cfg.dof?.max ?? 0 }, uBloom: { value: cfg.bloom ?? 0 },
    uEdges: { value: cfg.paint?.edges ?? 0 }, uPaper: { value: cfg.paint?.paper ?? 0 },
  };
  const mat = (frag: string, extra: Record<string, any> = {}) => new THREE.ShaderMaterial({ uniforms: { ...U, ...extra }, vertexShader: VERT, fragmentShader: frag, depthTest: false, depthWrite: false });
  const M = {
    resolve: mat(RESOLVE(!!cfg.ink)), ao: mat(AO), aoBlur: mat(AO_BLUR), comp: mat(COMP), dof: mat(DOF),
    kuwa: mat(KUWA, { uRadius: { value: cfg.paint?.radius ?? 6 } }), paper: mat(PAPER), blit: mat(BLIT),
  };

  let g: THREE.WebGLRenderTarget | null = null;
  const T: Record<string, THREE.WebGLRenderTarget> = {};
  let W = 0, H = 0;
  const size = (w: number, h: number) => {
    if (w === W && h === H) return;
    W = w; H = h;
    g?.dispose(); Object.values(T).forEach((t) => t.dispose());
    const near = { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, generateMipmaps: false };
    g = new THREE.WebGLRenderTarget(w * cfg.ss, h * cfg.ss, { ...near, type: THREE.HalfFloatType, count: 3, depthTexture: new THREE.DepthTexture(w * cfg.ss, h * cfg.ss, THREE.FloatType) });
    g.textures[2].type = THREE.UnsignedByteType;
    for (const k of ['a', 'b', 'ao', 'ao2']) T[k] = new THREE.WebGLRenderTarget(w, h, { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false, type: THREE.HalfFloatType });
    T.out = new THREE.WebGLRenderTarget(w, h, { ...near, type: THREE.UnsignedByteType });
    U.uTexel.value.set(1 / w, 1 / h); U.uSSTexel.value.set(1 / (w * cfg.ss), 1 / (h * cfg.ss)); U.uRes.value.set(w, h);
  };
  const pass = (m: THREE.ShaderMaterial, to: THREE.WebGLRenderTarget | null, prev?: THREE.Texture, aux?: THREE.Texture) => {
    U.tPrev.value = prev ?? null; U.tAux.value = aux ?? null;
    quad.material = m; renderer.setRenderTarget(to); renderer.render(quadScene, quadCam);
  };
  let prepared: THREE.Scene | null = null;
  // a style with its own sun direction keeps it relative to the camera (a key light from the front left, as a model is
  // photographed), so every yaw is lit the same way
  let sunOf: THREE.DirectionalLight | null = null, sunYaw = NaN;
  const prepare = (scene: THREE.Scene) => {
    if (prepared === scene) return; prepared = scene;
    const seen = new Set<THREE.Texture>();
    scene.traverse((o: any) => {
      if (!o.isMesh) return;
      if (o.userData.ground && cfg.smoothGround && !o.material.userData.smooth) {
        const m = o.material, b0 = m.onBeforeCompile;
        m.onBeforeCompile = (sh: any, r: any) => { b0(sh, r); sh.fragmentShader = smoothGround(sh.fragmentShader); };
        m.customProgramCacheKey = () => 'ground-smooth'; m.userData.smooth = true; m.needsUpdate = true;
      }
      for (const m of [o.material].flat()) {
        const t: THREE.Texture | undefined = m?.map;
        if (!t || seen.has(t) || !t.image) continue; seen.add(t);
        if (cfg.filter === 'linear') { t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8; }
        else { t.magFilter = THREE.NearestFilter; t.minFilter = THREE.NearestMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8; }
        t.needsUpdate = true;
      }
    });
  };

  (window as any).__exportForCycles = () => exportForCycles(renderer);
  return {
    band: cfg.band,
    cfg,
    applyTime(world: World, time: string) {
      const t = world.desc.times[time] ?? world.desc.times.day;
      world.sun.intensity = t.sun.intensity * cfg.sunScale;
      world.hemi.intensity = t.hemi * cfg.hemiScale;
      const day = time === 'day' || !time;
      if (day && cfg.sunColor) world.sun.color.setStyle(cfg.sunColor);
      if (day && cfg.sky) world.hemi.color.setStyle(cfg.sky);
      if (day && cfg.ground) world.hemi.groundColor.setStyle(cfg.ground);
      sunOf = day && cfg.sunDir ? world.sun : null; sunYaw = NaN;
      world.sun.shadow.radius = cfg.shadowRadius;
      world.sun.shadow.blurSamples = 16;
      renderer.shadowMap.needsUpdate = true;
    },
    render(scene: THREE.Scene, cam: THREE.OrthographicCamera, layout: Layout) {
      prepare(scene);
      const yaw = (window as any).__rig.yaw;
      if (sunOf && yaw !== sunYaw) {
        sunYaw = yaw;
        const d = new THREE.Vector3(...cfg.sunDir!).normalize().applyAxisAngle(new THREE.Vector3(0, 1, 0), yaw);
        sunOf.position.copy(sunOf.target.position).addScaledVector(d, 60); sunOf.updateMatrixWorld(); renderer.shadowMap.needsUpdate = true;
      }
      size(layout.artW, layout.artH);
      U.uOrtho.value.set(cam.left / cam.zoom, cam.right / cam.zoom, cam.bottom / cam.zoom, cam.top / cam.zoom);
      U.uNear.value = cam.near; U.uFar.value = cam.far;
      U.tColor.value = g!.textures[0]; U.tNormal.value = g!.textures[2]; U.tDepth.value = g!.depthTexture;
      const bg = scene.background; scene.background = null;
      renderer.setRenderTarget(g); renderer.setClearColor(0x000000, 0); renderer.clear(); renderer.render(scene, cam);
      scene.background = bg;
      // the focus plane: the camera's distance to the rig's focus point (the view's centre)
      U.uFocusZ.value = (cam as any).position.distanceTo((window as any).__rig.focus);
      { const rig = (window as any).__rig; const vm = cam.matrixWorldInverse;
        U.uFocusV.value.copy(rig.focus).applyMatrix4(vm);
        const f = new THREE.Vector3(rig.fwd.x, 0, rig.fwd.z).normalize().transformDirection(vm); U.uFwdV.value.copy(f); }
      pass(M.resolve, T.a, undefined);
      let aoTex: THREE.Texture | undefined;
      if (cfg.ao > 0) { pass(M.ao, T.ao); pass(M.aoBlur, T.ao2, T.ao.texture); aoTex = T.ao2.texture; }
      pass(M.comp, T.b, T.a.texture, aoTex);
      let cur = T.b, spare = T.a;
      const step = (m: THREE.ShaderMaterial) => { pass(m, spare, cur.texture); [cur, spare] = [spare, cur]; };
      if (cfg.dof) step(M.dof);
      if (cfg.paint) { step(M.kuwa); step(M.paper); }
      pass(M.blit, T.out, cur.texture);
      renderer.setRenderTarget(null);
      renderer.setClearColor(0x0d0b12, 1); renderer.clear();
      renderer.setViewport(layout.x, layout.y, layout.w, layout.h);
      pass(M.blit, null, cur.texture);
      renderer.setViewport(0, 0, renderer.domElement.width / renderer.getPixelRatio(), renderer.domElement.height / renderer.getPixelRatio());
    },
    read(): Uint8Array {
      const buf = new Uint8Array(W * H * 4);
      renderer.readRenderTargetPixels(T.out, 0, 0, W, H, buf);
      const row = W * 4, f = new Uint8Array(buf.length);
      for (let y = 0; y < H; y++) f.set(buf.subarray((H - 1 - y) * row, (H - y) * row), y * row);
      return f;
    },
  };
}

// For rig/styles/cycles.py: the scene as a GLB (kit pieces with their vertex colours and drawings; the ground and water
// meshes named __ground / __water), the ground and water baked top-down to an albedo image (their colour is drawn in
// the shader, which a GLB can't carry), and the scene's light.
async function exportForCycles(renderer: THREE.WebGLRenderer) {
  const { GLTFExporter } = await import('three/examples/jsm/exporters/GLTFExporter.js');
  const world = (window as any).__world();
  const scene: THREE.Scene = world.scene;
  const [W, D] = world.desc.size as [number, number];
  // the bake: everything but the ground and water hidden, lit only by an ambient light that returns the albedo
  const ppu = Math.min(32, Math.floor(4096 / Math.max(W, D)));
  const bw = Math.round(W * ppu), bh = Math.round(D * ppu);
  const hidden: THREE.Object3D[] = [];
  scene.traverse((o: any) => { if ((o.isMesh || o.isLight || o.isPoints || o.isLine) && o.visible && !o.userData.ground && !o.userData.water) { o.visible = false; hidden.push(o); } });
  const amb = new THREE.AmbientLight(0xffffff, Math.PI); scene.add(amb);
  const bandWas = band.enabled.value; band.enabled.value = 0;
  const cam = new THREE.OrthographicCamera(-W / 2, W / 2, D / 2, -D / 2, 0.1, 300);
  cam.position.set(0, 100, 0); cam.up.set(0, 0, -1); cam.lookAt(0, 0, 0); cam.updateMatrixWorld();
  const rt = new THREE.WebGLRenderTarget(bw, bh, { type: THREE.UnsignedByteType });
  rt.texture.colorSpace = THREE.SRGBColorSpace;
  const bg = scene.background; scene.background = null;
  renderer.setRenderTarget(rt); renderer.setClearColor(0x000000, 0); renderer.clear(); renderer.render(scene, cam);
  const px = new Uint8Array(bw * bh * 4); renderer.readRenderTargetPixels(rt, 0, 0, bw, bh, px);
  renderer.setRenderTarget(null); rt.dispose();
  scene.background = bg; scene.remove(amb); band.enabled.value = bandWas;
  hidden.forEach((o) => (o.visible = true));
  // the GLB: everything visible but the lights
  const names: [THREE.Object3D, string][] = [];
  scene.traverse((o: any) => { if (o.userData.ground || o.userData.water) { names.push([o, o.name]); o.name = o.userData.water ? '__water' : '__ground'; } });
  const roots = scene.children.filter((o: any) => o.visible && !o.isLight && !(o.type === 'Object3D' && o.children.length === 0));
  const glb = await new GLTFExporter().parseAsync(roots, { binary: true, onlyVisible: true });
  names.forEach(([o, n]) => (o.name = n));
  const b64 = (u8: Uint8Array) => { let s = ''; for (let i = 0; i < u8.length; i += 0x8000) s += String.fromCharCode(...u8.subarray(i, i + 0x8000)); return btoa(s); };
  const t = world.desc.times.day;
  return {
    glb: b64(new Uint8Array(glb as ArrayBuffer)),
    bake: { w: bw, h: bh, rgba: b64(px) },
    meta: { size: [W, D], sun: t.sun, sky: t.sky, ground: t.ground, hemi: t.hemi, bg: t.bg },
  };
}
