// Water surfaces.
// makeWater() turns a scene's `water` regions into meshes: surface at y -0.30, the body on the `steel`
// ramp with ripples on `blue`,
// ripples in the shader, no outline id (oid 0: the banks draw the shoreline). The water is opaque,
// so the bed (-0.60) never shows and needs no mesh.
//
// The procedural ground covers everything at groundY (-0.08), above the water, so main.ts cuts
// the water outlines out of the ground plane (waterHoles() -> makeGround's holes): a real hole in
// the geometry, so the normal/id pass sees it too, not only the colour pass.
// Ripples move with waterTime, which main.ts advances with its sim clock (captures stay repeatable).
//
// Flowing water (a region's `flow`, [x, z] in units a second): the ripples stretch into streaks along
// the current and drift with it. Still water (no flow) keeps the slow +X drift.
// Pieces carry their own water (kit.json `water`, regions in the piece's glTF frame): pieceWater() places
// them with the prop, so a stream or a river laid from pieces needs no hand-drawn outline. The ground is cut by
// a polygon difference (cutGround), since pieces' regions meet edge to edge and earcut fails on holes that touch.
import * as THREE from 'three';
import polygonClipping from 'polygon-clipping';
import type { WaterRegion } from '../../gen/water';
import { RAMPS, rampId } from './palette';
import { writeRamp, SPLIT_FRAG, SPLIT_END, band, NI_VERT, NI_FRAG } from './materials';

export const WATER_Y = -0.30;
export const waterTime = { value: 0 };
/** The horizontal direction from the scene toward the camera (main.ts sets it from the rig's yaw each frame), so
 *  inland water knows which of its banks is the far one, the bank that reflects. */
export const waterView = { value: new THREE.Vector2(0, 1) };

// Inland water's distance to its shore (CONVENTIONS "Flowing water"; the layers of a pixel-art water surface:
// depth stepped by distance from the shore, the far bank's reflection, a light rim at the waterline). One field
// over the union of every inland region in the scene, so the bands run on across the joins between pieces.
const SDF_RES = 16;                      // texels a unit: half an art pixel at the game camera
type Field = { tex: THREE.DataTexture; min: THREE.Vector2; size: THREE.Vector2 };
const DEPTH = 0.6;   // a region's default look of depth
function edt1d(f: Float64Array, n: number, d: Float64Array, v: Int32Array, z: Float64Array) {
  // Felzenszwalb and Huttenlocher's squared distance transform along one row
  let k = 0; v[0] = 0; z[0] = -1e30; z[1] = 1e30;
  for (let q = 1; q < n; q++) {
    let s = ((f[q] + q * q) - (f[v[k]] + v[k] * v[k])) / (2 * q - 2 * v[k]);
    while (s <= z[k]) { k--; s = ((f[q] + q * q) - (f[v[k]] + v[k] * v[k])) / (2 * q - 2 * v[k]); }
    k++; v[k] = q; z[k] = s; z[k + 1] = 1e30;
  }
  k = 0;
  for (let q = 0; q < n; q++) { while (z[k + 1] < q) k++; d[q] = (q - v[k]) * (q - v[k]) + f[v[k]]; }
}
function shoreField(regions: WaterRegion[]): Field | null {
  const inl = regions.filter((r) => r.inland), outs = inl.map(outlineOf);
  if (!outs.length) return null;
  let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
  for (const o of outs) for (const [x, z] of o) { x0 = Math.min(x0, x); z0 = Math.min(z0, z); x1 = Math.max(x1, x); z1 = Math.max(z1, z); }
  x0 -= 1; z0 -= 1; x1 += 1; z1 += 1;
  const W = Math.ceil((x1 - x0) * SDF_RES), D = Math.ceil((z1 - z0) * SDF_RES), INF = 1e12;
  const f = new Float64Array(W * D).fill(0), dep = new Float32Array(W * D);
  for (const [oi, o] of outs.entries()) {                   // scanline fill: each outline even-odd, OR'd together, with its depth
    const dv = Math.max(0, Math.min(1, inl[oi].depth ?? DEPTH));
    for (let j = 0; j < D; j++) {
      const z = z0 + (j + 0.5) / SDF_RES, xs: number[] = [];
      for (let i = 0; i < o.length; i++) {
        const [ax, az] = o[i], [bx, bz] = o[(i + 1) % o.length];
        if ((az <= z) !== (bz <= z)) xs.push(ax + (z - az) / (bz - az) * (bx - ax));
      }
      xs.sort((a, b) => a - b);
      for (let k = 0; k + 1 < xs.length; k += 2) {
        const a = Math.max(0, Math.ceil((xs[k] - x0) * SDF_RES - 0.5)), b = Math.min(W - 1, Math.floor((xs[k + 1] - x0) * SDF_RES - 0.5));
        for (let i = a; i <= b; i++) { f[j * W + i] = INF; dep[j * W + i] = Math.max(dep[j * W + i], dv); }
      }
    }
  }
  const n = Math.max(W, D), line = new Float64Array(n), out = new Float64Array(n), v = new Int32Array(n), zz = new Float64Array(n + 1);
  for (let i = 0; i < W; i++) {                             // columns, then rows
    for (let j = 0; j < D; j++) line[j] = f[j * W + i];
    edt1d(line, D, out, v, zz);
    for (let j = 0; j < D; j++) f[j * W + i] = out[j];
  }
  // depth, spread over about a unit so it fades across the join between a shallow piece and a deep one: a box blur
  // run twice each way, renormalised over the water only (land doesn't pull the edge of a pool shallow)
  const wet = new Float32Array(W * D); for (let k = 0; k < W * D; k++) wet[k] = f[k] > 0 ? 1 : 0;
  const blur = (a: Float32Array, R: number) => {
    const t = new Float32Array(W * D);
    for (let j = 0; j < D; j++) { let acc = 0; for (let i = -R; i < W + R; i++) { if (i + R < W) acc += a[j * W + i + R]; if (i - R - 1 >= 0) acc -= a[j * W + i - R - 1]; if (i >= 0 && i < W) t[j * W + i] = acc; } }
    for (let i = 0; i < W; i++) { let acc = 0; for (let j = -R; j < D + R; j++) { if (j + R < D) acc += t[(j + R) * W + i]; if (j - R - 1 >= 0) acc -= t[(j - R - 1) * W + i]; if (j >= 0 && j < D) a[j * W + i] = acc; } }
  };
  const dw = dep.map((d, k) => d * wet[k]), ww = wet.slice();
  for (let p = 0; p < 2; p++) { blur(dw, SDF_RES / 2); blur(ww, SDF_RES / 2); }
  const data = new Float32Array(W * D * 2);
  for (let j = 0; j < D; j++) {
    for (let i = 0; i < W; i++) line[i] = f[j * W + i];
    edt1d(line, W, out, v, zz);
    for (let i = 0; i < W; i++) { const k = j * W + i; data[k * 2] = Math.sqrt(out[i]) / SDF_RES; data[k * 2 + 1] = ww[k] > 1e-6 ? dw[k] / ww[k] : DEPTH; }
  }
  const tex = new THREE.DataTexture(data, W, D, THREE.RGFormat, THREE.FloatType);
  tex.magFilter = tex.minFilter = THREE.LinearFilter; tex.needsUpdate = true;
  return { tex, min: new THREE.Vector2(x0, z0), size: new THREE.Vector2(x1 - x0, z1 - z0) };
}
const field = { tex: { value: new THREE.DataTexture(new Float32Array([9, 0.6]), 1, 1, THREE.RGFormat, THREE.FloatType) }, min: { value: new THREE.Vector2() }, size: { value: new THREE.Vector2(1, 1) } };

type P2 = [number, number];
const outlineOf = (r: WaterRegion): P2[] => ('rect' in r ? ((([x0, z0, x1, z1]) => [[x0, z0], [x1, z0], [x1, z1], [x0, z1]] as P2[])(r.rect)) : (r.poly as P2[]));
/** The outlines to cut out of a lawn at height `top` (0, or a raised level's y): water whose surface lies below
 *  that lawn (top - 0.08) and not far below it, so a stream on a rise cuts the rise's lawn and not the one under
 *  it. Raised surfaces (basins, troughs) sit in their props and cut nothing. */
export function waterHoles(regions: WaterRegion[], top = 0): P2[][] {
  return regions.filter((r) => { const y = r.y ?? WATER_Y; return y < top - 0.08 && y > top - 1.0; }).map(outlineOf);
}

/** A flat lawn: the rectangle outline less the holes, at height y. The holes may touch each other, cross the
 *  outline or enclose an island; the polygon difference sorts that out before triangulating. */
export function cutGround(outline: P2[], holes: P2[][], y: number): THREE.BufferGeometry {
  const ring = (o: P2[]) => o.map(([x, z]) => [x, z] as [number, number]);
  const left = polygonClipping.difference([ring(outline)], ...holes.map((h) => [ring(h)]));
  const shapes = left.map((poly) => {
    const sh = new THREE.Shape(poly[0].slice(0, -1).map(([x, z]) => new THREE.Vector2(x, -z)));
    for (const h of poly.slice(1)) sh.holes.push(new THREE.Path(h.slice(0, -1).map(([x, z]) => new THREE.Vector2(x, -z))));
    return sh;
  });
  const geo = new THREE.ShapeGeometry(shapes);
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, y, 0);
  return geo;
}

type Placed = { m: string; p: [number, number]; r?: number; y?: number; s?: number | number[] };
const inPoly = (pt: P2, poly: P2[]) => {
  let inside = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const [xi, zi] = poly[i], [xj, zj] = poly[j];
    if ((zi > pt[1]) !== (zj > pt[1]) && pt[0] < ((xj - xi) * (pt[1] - zi)) / (zj - zi) + xi) inside = !inside;
  }
  return inside;
};
/** A floating piece (kit.json `in_water`, or `attach: ['water']`: lily pads, water reeds, boats) is built to sit on
 *  water at -0.30. Placed at height 0 in water whose surface is elsewhere (inland water at -0.16), it rides up to
 *  that surface: the height to place it at, or undefined to leave it. */
export function floatOn(p: Placed, pc: any, regions: WaterRegion[]): number | undefined {
  if (!pc || (p.y ?? 0) !== 0) return undefined;
  if (!(pc.in_water ?? [pc.attach ?? []].flat().includes('water'))) return undefined;
  let y: number | undefined;
  for (const r of regions) { const ry = r.y ?? WATER_Y; if (ry > -0.6 && ry < -0.08 && inPoly(p.p, outlineOf(r)) && (y === undefined || ry > y)) y = ry; }
  return y === undefined || Math.abs(y - WATER_Y) < 1e-3 ? undefined : y - WATER_Y;
}
/** Each placed kit piece's own water (kit.json `water`: regions in its glTF frame, y relative to its
 *  origin), moved into the world with the prop: turned by r about Y, scaled by s, raised by its y. */
export function pieceWater(props: Placed[], kit: { pieces: Record<string, any> }): WaterRegion[] {
  const out: WaterRegion[] = [];
  for (const p of props) {
    if (!p.m.startsWith('own:')) continue;
    const pc = kit.pieces[p.m.slice(4).split('#')[0].split('@')[0].split('!')[0]];
    if (!pc?.water) continue;
    const a = THREE.MathUtils.degToRad(p.r ?? 0), c = Math.cos(a), s = Math.sin(a);
    const sc = Array.isArray(p.s) ? p.s : [p.s ?? 1, p.s ?? 1, p.s ?? 1];
    // three's rotation.y: (x, z) -> (x cos + z sin, -x sin + z cos)
    const turn = ([x, z]: P2): P2 => [x * c + z * s, -x * s + z * c];
    const at = ([x, z]: P2): P2 => { const [u, v] = turn([x * sc[0], z * sc[2]]); return [p.p[0] + u, p.p[1] + v]; };
    for (const r of pc.water as WaterRegion[]) {
      const poly = outlineOf(r).map(at);
      const y = (r.y ?? WATER_Y) * sc[1] + (p.y ?? 0);
      out.push({ poly, y, ...(r.flow ? { flow: turn([r.flow[0] * Math.sign(sc[0]), r.flow[1] * Math.sign(sc[2])]) } : {}), ...(r.inland ? { inland: true } : {}), ...(r.depth !== undefined ? { depth: r.depth } : {}) });
    }
  }
  return out;
}

/** Each placed kit piece's `lawn_cut` (kit.json: regions `{poly, y}` in its glTF frame, y over its origin), moved
 *  into the world with the prop like its water: the lawn a cliff or hill piece replaces with its own turf, cut out
 *  of whichever lawn (the ground's, or a raised level's) lies at that height. */
export function pieceLawnCuts(props: Placed[], kit: { pieces: Record<string, any> }): { poly: P2[]; y: number }[] {
  const out: { poly: P2[]; y: number }[] = [];
  for (const p of props) {
    if (!p.m.startsWith('own:')) continue;
    const pc = kit.pieces[p.m.slice(4).split('#')[0].split('@')[0].split('!')[0]];
    if (!pc?.lawn_cut) continue;
    const a = THREE.MathUtils.degToRad(p.r ?? 0), c = Math.cos(a), s = Math.sin(a);
    const sc = Array.isArray(p.s) ? p.s : [p.s ?? 1, p.s ?? 1, p.s ?? 1];
    const at = ([x, z]: P2): P2 => { const u = x * sc[0], v = z * sc[2]; return [p.p[0] + u * c + v * s, p.p[1] - u * s + v * c]; };
    for (const r of pc.lawn_cut as { poly: P2[]; y: number }[]) out.push({ poly: r.poly.map(at), y: r.y * sc[1] + (p.y ?? 0) });
  }
  return out;
}
/** The cuts that fall on a lawn at height `top`. */
export const lawnHoles = (cuts: { poly: P2[]; y: number }[], top = 0): P2[][] => cuts.filter((c) => Math.abs(c.y - top) < 0.3).map((c) => c.poly);

/** A flat mesh at height y from outlines in (x, z). Shape works in (x, y), so z goes in as -y and
 *  rotateX(-90°) brings it back to +z. */
export function flatShape(outline: P2[], y: number, holes: P2[][] = []): THREE.BufferGeometry {
  const sh = new THREE.Shape(outline.map(([x, z]) => new THREE.Vector2(x, -z)));
  for (const h of holes) sh.holes.push(new THREE.Path(h.map(([x, z]) => new THREE.Vector2(x, -z))));
  const geo = new THREE.ShapeGeometry(sh);
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, y, 0);
  return geo;
}

const lin = (hex: string) => new THREE.Color().setStyle(hex);
let shared: THREE.MeshLambertMaterial | null = null;
function waterMaterial() {
  if (shared) return shared;
  const mat = new THREE.MeshLambertMaterial({ color: 0xffffff });
  const blue = RAMPS.blue.map(lin), steel = RAMPS.steel.map(lin), shal = RAMPS.shallows.map(lin);
  mat.onBeforeCompile = (s) => {
    s.uniforms.uBlue = { value: blue }; s.uniforms.uSteel = { value: steel }; s.uniforms.uShal = { value: shal };
    s.uniforms.uSdf = field.tex; s.uniforms.uSdfMin = field.min; s.uniforms.uSdfSize = field.size; s.uniforms.uToCam = waterView;
    s.uniforms.uTime = waterTime;
    s.uniforms.uLevels = band.levels; s.uniforms.uBand = band.enabled; s.uniforms.uFloor = band.floor;
    s.vertexShader = s.vertexShader
      .replace('void main() {', 'attribute vec2 aFlow;\nattribute float aInland;\nvarying vec3 vW;\nvarying vec2 vFlow;\nvarying float vInland;\nvoid main() {')
      .replace('#include <project_vertex>', '#include <project_vertex>\n vW = (modelMatrix * vec4(transformed, 1.0)).xyz;\n vFlow = aFlow;\n vInland = aInland;');
    s.fragmentShader = s.fragmentShader
      .replace('void main() {', `varying vec3 vW; varying vec2 vFlow; varying float vInland;
uniform vec3 uBlue[5]; uniform vec3 uSteel[5]; uniform vec3 uShal[5]; uniform float uTime;
uniform sampler2D uSdf; uniform vec2 uSdfMin; uniform vec2 uSdfSize; uniform vec2 uToCam;
float wRamp;
uniform float uLevels[5]; uniform float uBand; uniform float uFloor;
float h21(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vnoise(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f);
  return mix(mix(h21(i), h21(i+vec2(1,0)), f.x), mix(h21(i+vec2(0,1)), h21(i+vec2(1,1)), f.x), f.y); }
float sdf(vec2 p){ return texture2D(uSdf, (p - uSdfMin) / uSdfSize).r; }
float bandLevel(float l){ float o = uLevels[0]; for (int i = 1; i < 5; i++) { if (l > 0.5 * (uLevels[i-1] + uLevels[i])) o = uLevels[i]; } return o; }
// Calm water: mid blue, broad slow patches a step darker, and ripples as short horizontal light
// dashes (2 texels tall reads through the camera squash) that drift and blink in rows.
// The body sits on the steel ramp (a grey-blue that belongs with our muted ramps; the blue ramp's
// body read as saturated royal blue), with only the ripples and glints on blue.
// Flowing water (vFlow, units a second): the same marks in the current's frame (u along it, v across),
// the dashes drawn out into streaks that run downstream, a few more of them, and the deep patches
// carried along too. Still water (no flow) is exactly the calm water above.
vec3 waterAlbedo(vec2 xz){
  float t = uTime;
  float sp = length(vFlow);
  bool flows = sp > 1e-3;
  vec2 dir = flows ? vFlow / sp : vec2(1.0, 0.0);
  vec2 uv = vec2(dot(xz, dir), dot(xz, vec2(-dir.y, dir.x)));
  float patchy = flows
    ? vnoise(vec2(uv.x - t * sp * 0.6, uv.y * 1.6) / 3.1) * 0.7 + vnoise(vec2(uv.x - t * sp, uv.y * 1.6) / 1.3) * 0.3
    : vnoise(xz / 3.1 + vec2(t * 0.05, 0.0)) * 0.7 + vnoise(xz / 1.3 - vec2(0.0, t * 0.04)) * 0.3;
  vec3 c = uSteel[1]; wRamp = ${rampId('steel')}.0;
  if (patchy > 0.62) { c = uBlue[1]; wRamp = ${rampId('blue')}.0; }   // slow drifts of deeper blue
  if (vInland > 0.5) {
    // Inland water, in layers by distance to the shore (d, units; g points from the nearest shore into the water):
    // depth in hard ragged steps, light where it's shallow at the edge and darker out in the middle; the near side
    // a step lighter with the sky; under the far bank (its shore away from the camera) a dark band, the bank's
    // reflection; a thin light rim just inside the waterline, but not where the far bank's reflection meets it.
    float d = sdf(xz), dep = texture2D(uSdf, (xz - uSdfMin) / uSdfSize).g;
    float e = 0.09;
    vec2 g = vec2(sdf(xz + vec2(e, 0.0)) - sdf(xz - vec2(e, 0.0)), sdf(xz + vec2(0.0, e)) - sdf(xz - vec2(0.0, e)));
    g = length(g) > 1e-4 ? normalize(g) : vec2(0.0);
    float far = dot(g, uToCam);
    float rag = (vnoise(xz * 2.3) - 0.5) * 0.16 + (vnoise(xz * 6.7) - 0.5) * 0.07;
    float dd = d + rag;
    wRamp = ${rampId('shallows')}.0;
    // deeper water darkens sooner from the shore and gets a darkest core; shallow water stays in the light steps
    float t1 = mix(0.42, 0.20, dep), t2 = mix(2.4, 0.70, dep), t3 = mix(7.0, 1.60, dep);
    c = dd < t1 ? uShal[3] : dd < t2 ? uShal[2] : dd < t3 ? uShal[1] : uShal[0];
    if (far < -0.35 && dd > t1 && dd < t2 + 0.25 * vnoise(xz * 1.3)) c = uShal[3];     // the sky on the near side
    float refl = 0.26 + 0.12 * vnoise(vec2(xz.x * 1.7, xz.y * 1.7) + 7.0);
    if (far > 0.35 && dd < refl) c = dd < refl * 0.35 ? uShal[0] : uShal[1];
    else if (d < 0.05) c = uShal[4];
    // lapping: short light dashes near the near shore, drifting along it
    vec2 lc = floor(vec2((dot(xz, vec2(-g.y, g.x)) + t * 0.15) / 0.30, d / 0.10));
    if (far < 0.0 && d > 0.10 && d < 0.30 && h21(lc) > 0.86 && step(0.5, fract(h21(lc) * 5.0 + t * 0.4)) > 0.5) c = uShal[4];
  }
  vec2 cell = flows ? floor(vec2((uv.x - t * sp) / 0.75, uv.y / 0.125)) : floor(vec2((xz.x + t * 0.12) / 0.38, xz.y / 0.125));
  float r = h21(cell);
  float blink = step(0.5, fract(r * 7.0 + t * 0.35));
  float few = flows ? 0.94 : 0.965;
  if (r > few && blink > 0.5) { c = vInland > 0.5 ? uShal[3] : uBlue[3]; wRamp = vInland > 0.5 ? ${rampId('shallows')}.0 : ${rampId('blue')}.0; }   // quiet audit (kit 1.4): half the ripples (was r > 0.93)
  if (r > 0.995) { c = vInland > 0.5 ? uShal[4] : uBlue[4]; wRamp = vInland > 0.5 ? ${rampId('shallows')}.0 : ${rampId('blue')}.0; }
  return c;
}
void main() {`)
      .replace('#include <color_fragment>', `#include <color_fragment>\n diffuseColor.rgb = waterAlbedo(vW.xz);`)
      .replace('#include <opaque_fragment>', writeRamp('wRamp'))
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
    SPLIT_FRAG(s); NI_VERT(s); NI_FRAG(s);
  };
  mat.customProgramCacheKey = () => 'water';
  shared = mat;
  return mat;
}

export function makeWater(regions: WaterRegion[]): THREE.Object3D {
  const sf = shoreField(regions);
  if (sf) { field.tex.value = sf.tex; field.min.value.copy(sf.min); field.size.value.copy(sf.size); }
  const g = new THREE.Group();
  g.userData.oid = 0;
  for (const r of regions) {
    const geo = flatShape(outlineOf(r), r.y ?? WATER_Y);
    const f = r.flow ?? [0, 0];
    const n = geo.getAttribute('position').count;
    geo.setAttribute('aFlow', new THREE.BufferAttribute(new Float32Array(n * 2).map((_, k) => f[k % 2]), 2));
    geo.setAttribute('aInland', new THREE.BufferAttribute(new Float32Array(n).fill(r.inland ? 1 : 0), 1));
    const mesh = new THREE.Mesh(geo, waterMaterial());
    mesh.receiveShadow = true;
    mesh.userData.oid = 0;
    mesh.userData.water = true;
    g.add(mesh);
  }
  return g;
}
