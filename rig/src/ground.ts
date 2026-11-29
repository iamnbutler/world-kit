import * as THREE from 'three';
import { RAMPS, rampId } from './palette';
import { writeRamp, SPLIT_FRAG, SPLIT_END, NI_VERT, NI_FRAG } from './materials';
import { band, snow } from './materials';
import { cutGround } from './water';

// Ground: one mesh with a painted material map instead of repeating tiles. The scene
// paints regions (cobble, grass, dirt, path) into a small map; the shader draws a
// world-anchored pattern per region using palette ramp steps, then the shared banded
// lighting applies.
export type Region =
  | { mat: Mat; rect: [number, number, number, number]; jitter?: number } // x0,z0,x1,z1
  | { mat: Mat; circle: [number, number, number]; jitter?: number }
  | { mat: Mat; line: [number, number][]; width: number; jitter?: number };
export type Mat = 'grass' | 'cobble' | 'dirt' | 'path' | 'darkgrass';
const MAT_ID: Record<Mat, number> = { grass: 0, cobble: 1, dirt: 2, path: 3, darkgrass: 4 };

const lin = (hex: string) => new THREE.Color().setStyle(hex);
const ramp = (name: string) => RAMPS[name].map(lin);

/** marks (CRITIQUE §4.2): shade under trees and along hedges, wear at gates; soft circles [x, z, radius] in world units. */
export type GroundMarks = { shade: [number, number, number][]; wear: [number, number, number][] };
export function makeGround(size: [number, number], base: Mat, regions: Region[], holes: [number, number][][] = [], marks: GroundMarks = { shade: [], wear: [] }, at: [number, number] = [0, 0]) {
  const [W, D] = size;
  const res = 8; // map texels per world unit
  const cw = W * res, ch = D * res;
  const cv = document.createElement('canvas');
  cv.width = cw; cv.height = ch;
  const g = cv.getContext('2d', { willReadFrequently: true })!;
  // Each region is drawn as a white mask and thresholded, so anti-aliased edges never
  // produce in-between material ids (they showed up as a dashed ring of cobble/dirt).
  const ids = new Uint8Array(cw * ch).fill(MAT_ID[base] * 40);
  const col = (_m: Mat) => '#fff';
  // world (x,z) → map px; map spans x∈[-W/2,W/2], z∈[-D/2,D/2]
  const px = (x: number) => (x + W / 2) * res, pz = (z: number) => (z + D / 2) * res;
  let seed = 7;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  for (const r of regions) {
    g.clearRect(0, 0, cw, ch);
    g.fillStyle = col(r.mat);
    g.strokeStyle = col(r.mat);
    const j = (r.jitter ?? 0.35) * res;
    if ('rect' in r) {
      const [x0, z0, x1, z1] = r.rect;
      // ragged edge: walk the perimeter with jitter
      g.beginPath();
      const pts: [number, number][] = [];
      const n = 24;
      for (let i = 0; i < n; i++) pts.push([x0 + ((x1 - x0) * i) / n, z0]);
      for (let i = 0; i < n; i++) pts.push([x1, z0 + ((z1 - z0) * i) / n]);
      for (let i = 0; i < n; i++) pts.push([x1 - ((x1 - x0) * i) / n, z1]);
      for (let i = 0; i < n; i++) pts.push([x0, z1 - ((z1 - z0) * i) / n]);
      pts.forEach(([x, z], i) => { const a = px(x) + (rnd() - 0.5) * j, b = pz(z) + (rnd() - 0.5) * j; i ? g.lineTo(a, b) : g.moveTo(a, b); });
      g.closePath(); g.fill();
    } else if ('circle' in r) {
      const [x, z, rad] = r.circle;
      g.beginPath();
      for (let i = 0; i <= 40; i++) {
        const a = (i / 40) * Math.PI * 2, rr = rad * res + (rnd() - 0.5) * j * 2;
        const X = px(x) + Math.cos(a) * rr, Z = pz(z) + Math.sin(a) * rr;
        i ? g.lineTo(X, Z) : g.moveTo(X, Z);
      }
      g.fill();
    } else {
      g.lineWidth = r.width * res; g.lineCap = 'round'; g.lineJoin = 'round';
      g.beginPath();
      r.line.forEach(([x, z], i) => (i ? g.lineTo(px(x), pz(z)) : g.moveTo(px(x), pz(z))));
      g.stroke();
    }
    const d = g.getImageData(0, 0, cw, ch).data;
    for (let i = 0; i < ids.length; i++) if (d[i * 4 + 3] >= 128) ids[i] = MAT_ID[r.mat] * 40;
  }
  // shade (G) and wear (B): soft radial falloff, the strongest mark wins; the shader dithers them
  const soft = (list: [number, number, number][]) => {
    const out = new Uint8Array(cw * ch);
    for (const [x, z, r] of list) {
      const cx = px(x - at[0]), cz = pz(z - at[1]), rr = r * res;
      for (let y = Math.max(0, Math.floor(cz - rr)); y < Math.min(ch, Math.ceil(cz + rr)); y++)
        for (let xx = Math.max(0, Math.floor(cx - rr)); xx < Math.min(cw, Math.ceil(cx + rr)); xx++) {
          const d = Math.hypot(xx + 0.5 - cx, y + 0.5 - cz) / rr; if (d >= 1) continue;
          const v = Math.round(255 * Math.min(1, (1 - d) * 1.6)), i = y * cw + xx; if (v > out[i]) out[i] = v;
        }
    }
    return out;
  };
  const shade = soft(marks.shade), wear = soft(marks.wear);
  const img = g.createImageData(cw, ch);
  for (let i = 0; i < ids.length; i++) { img.data[i * 4] = ids[i]; img.data[i * 4 + 1] = shade[i]; img.data[i * 4 + 2] = wear[i]; img.data[i * 4 + 3] = 255; }
  g.putImageData(img, 0, 0);
  const tex = new THREE.CanvasTexture(cv);
  tex.magFilter = tex.minFilter = THREE.NearestFilter;
  tex.generateMipmaps = false;
  tex.flipY = false;
  tex.colorSpace = THREE.NoColorSpace;

  const mat = new THREE.MeshLambertMaterial({ color: 0xffffff });
  const R = { grass: ramp('grass'), stone: ramp('stone'), dirt: ramp('dirt'), pine: ramp('pine') };
  mat.onBeforeCompile = (s) => {
    s.uniforms.uMap = { value: tex };
    s.uniforms.uSize = { value: new THREE.Vector2(W, D) };
    s.uniforms.uAt = { value: new THREE.Vector2(at[0], at[1]) };
    s.uniforms.uGrass = { value: R.grass };
    s.uniforms.uStone = { value: R.stone };
    s.uniforms.uDirt = { value: R.dirt };
    s.uniforms.uPine = { value: R.pine };
    s.uniforms.uLevels = band.levels; s.uniforms.uBand = band.enabled; s.uniforms.uFloor = band.floor;
    s.uniforms.uSnow = snow.amount; s.uniforms.uSnowCol = snow.col;
    s.vertexShader = s.vertexShader
      .replace('void main() {', 'varying vec3 vW;\nvoid main() {')
      .replace('#include <project_vertex>', '#include <project_vertex>\n vW = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    s.fragmentShader = s.fragmentShader
      .replace('void main() {', `varying vec3 vW;
uniform sampler2D uMap; uniform vec2 uSize; uniform float uSnow; uniform vec3 uSnowCol;
uniform vec3 uGrass[5]; uniform vec3 uStone[5]; uniform vec3 uDirt[5]; uniform vec3 uPine[5];
uniform float uLevels[5]; uniform float uBand; uniform float uFloor;
float h21(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vnoise(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f);
  return mix(mix(h21(i), h21(i+vec2(1,0)), f.x), mix(h21(i+vec2(0,1)), h21(i+vec2(1,1)), f.x), f.y); }
vec2 h22(vec2 p){ float a = h21(p); return vec2(a, h21(p + a + 3.1)); }
float bandLevel(float l){ float o = uLevels[0]; for (int i = 1; i < 5; i++) { if (l > 0.5 * (uLevels[i-1] + uLevels[i])) o = uLevels[i]; } return o; }
uniform vec2 uAt;   // the plane's centre: a raised level's lawn is not at the origin
int matAt(vec2 xz){ vec2 uv = (xz - uAt + 0.5 * uSize) / uSize; return int(texture2D(uMap, uv).r * 255.0 / 40.0 + 0.5); }
vec3 groundAlbedo(vec2 xz){
  int m = matAt(xz);
  if (m == 1) { // cobble: jittered cells ~0.55u, dark mortar, two stone tones
    vec2 q = xz / 0.55; vec2 i = floor(q); float d1 = 9.0, d2 = 9.0; vec2 id = vec2(0.0);
    for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
      vec2 c = i + vec2(float(x), float(y)); vec2 p = c + 0.15 + 0.7 * h22(c);
      float d = length(q - p);
      if (d < d1) { d2 = d1; d1 = d; id = c; } else if (d < d2) d2 = d;
    }
    // quiet walkable ground: mid-value stones, mortar only one step darker, no highlights. Quiet audit (kit 1.4): mortar
    // 0.07 wide (was 0.1: a heavy dark net over a whole square or quay), stones on the darker tone with one in eight on the
    // lighter (was 7 in 10 lighter, so most stones stood a step and a half off their joints)
    if (d2 - d1 < 0.07) return mix(uStone[1], uStone[2], 0.6);
    float t = h21(id);
    return t < 0.88 ? uStone[2] : mix(uStone[2], uStone[3], 0.45);
  }
  if (m == 2 || m == 3) { // dirt / path: pebbles
    vec2 c = floor(xz / 0.14); float t = h21(c);
    if (t > 0.985) return uDirt[1];
    return m == 3 ? uDirt[3] : uDirt[2];
  }
  // grass (CRITIQUE §4.2): two values in broad soft areas 10-20 units across (one noise at ~14 units, its edge
  // dithered), darker under trees and along hedges and worn to earth at gates (the map's G and B channels,
  // dithered on an 8-per-unit grid), and half the light tufts of before
  vec4 mk = texture2D(uMap, (xz - uAt + 0.5 * uSize) / uSize);
  vec2 cell = floor(xz * 8.0);
  float bay = h21(cell * 0.37 + 0.11);
  float tb = vnoise(xz / 14.0) * 0.8 + vnoise(xz / 5.0 + 7.0) * 0.2;
  bool light = tb > 0.56 + 0.06 * (bay - 0.5);
  vec3 g = (m == 4) ? (light ? uPine[3] : uPine[2]) : (light ? mix(uGrass[2], uGrass[3], 0.5) : uGrass[2]);
  if (mk.g > 0.05 && mk.g * 1.15 > bay) g = (m == 4) ? uPine[1] : mix(uGrass[1], uGrass[2], 0.35);   // shade
  if (mk.b > 0.05 && mk.b * 1.1 > bay) return mk.b > 0.6 ? uDirt[2] : mix(uDirt[2], uGrass[1], 0.5);      // worn earth
  vec2 c = floor(xz / vec2(0.24, 0.16)); float t = h21(c);
  if (t > 0.9875 && light && mk.g < 0.05) g = (m == 4) ? uPine[3] : uGrass[4];
  // edge of grass next to cobble/dirt: darker fringe
  int e1 = matAt(xz + vec2(0.2, 0.0)), e2 = matAt(xz - vec2(0.2, 0.0)), e3 = matAt(xz + vec2(0.0, 0.2)), e4 = matAt(xz - vec2(0.0, 0.2));
  bool soft = (e1 == 0 || e1 == 4) && (e2 == 0 || e2 == 4) && (e3 == 0 || e3 == 4) && (e4 == 0 || e4 == 4);
  if (!soft) g = (m == 4) ? uPine[1] : uGrass[1];
  return g;
}
void main() {`)
      .replace('#include <color_fragment>', `#include <color_fragment>\n diffuseColor.rgb = groundAlbedo(vW.xz);\n int gm = matAt(vW.xz);\n float gRamp = gm == 1 ? ${rampId('stone')}.0 : (gm == 2 || gm == 3) ? ${rampId('dirt')}.0 : gm == 4 ? ${rampId('pine')}.0 : ${rampId('grass')}.0;\n if (uSnow > 0.0 && (gm == 0 || gm == 4)) { diffuseColor.rgb = mix(diffuseColor.rgb, uSnowCol, uSnow); gRamp = ${rampId('bone')}.0; }`)
      .replace('#include <opaque_fragment>', writeRamp('gRamp'))
      .replace(
        'vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + totalEmissiveRadiance;',
        `vec3 lit = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse;
vec3 alb = max(diffuseColor.rgb, vec3(0.03));
vec3 irr = lit / alb;
float l = max(dot(irr, vec3(0.2126, 0.7152, 0.0722)), 1e-4);
float lb = max(bandLevel(l), uFloor);
vec3 tint = mix(vec3(1.0), irr / l, 0.85);
vec3 outgoingLight = mix(lit, alb * tint * lb, uBand);
${SPLIT_END}`,
      );
  };
  const base0 = mat.onBeforeCompile;
  mat.onBeforeCompile = (s, r) => { base0(s, r); SPLIT_FRAG(s); NI_VERT(s); NI_FRAG(s); };
  mat.customProgramCacheKey = () => 'ground';
  // holes: water outlines (water.ts), cut out of the plane so water below shows in
  // both the colour and the normal/id pass
  const geo = holes.length ? cutGround([[-W / 2, -D / 2], [W / 2, -D / 2], [W / 2, D / 2], [-W / 2, D / 2]], holes, 0) : new THREE.PlaneGeometry(W, D, 1, 1);
  if (!holes.length) geo.rotateX(-Math.PI / 2);
  const mesh = new THREE.Mesh(geo, mat);
  mesh.receiveShadow = true;
  mesh.userData.oid = 0;
  mesh.userData.ground = true;
  return mesh;
}
