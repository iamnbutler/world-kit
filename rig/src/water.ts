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
import * as THREE from 'three';
import type { WaterRegion } from '../../gen/water';
import { RAMPS, rampId } from './palette';
import { writeRamp, SPLIT_FRAG, SPLIT_END, band, NI_VERT, NI_FRAG } from './materials';

export const WATER_Y = -0.30;
export const waterTime = { value: 0 };

type P2 = [number, number];
const outlineOf = (r: WaterRegion): P2[] => ('rect' in r ? ((([x0, z0, x1, z1]) => [[x0, z0], [x1, z0], [x1, z1], [x0, z1]] as P2[])(r.rect)) : (r.poly as P2[]));
/** The outlines to cut out of the ground: ground water only (no y, or y below the lawn). Raised
 *  surfaces (basins, troughs) sit in their props and cut nothing. */
export function waterHoles(regions: WaterRegion[]): P2[][] {
  return regions.filter((r) => (r.y ?? WATER_Y) < -0.08).map(outlineOf);
}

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
  const blue = RAMPS.blue.map(lin), steel = RAMPS.steel.map(lin);
  mat.onBeforeCompile = (s) => {
    s.uniforms.uBlue = { value: blue }; s.uniforms.uSteel = { value: steel };
    s.uniforms.uTime = waterTime;
    s.uniforms.uLevels = band.levels; s.uniforms.uBand = band.enabled; s.uniforms.uFloor = band.floor;
    s.vertexShader = s.vertexShader
      .replace('void main() {', 'varying vec3 vW;\nvoid main() {')
      .replace('#include <project_vertex>', '#include <project_vertex>\n vW = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    s.fragmentShader = s.fragmentShader
      .replace('void main() {', `varying vec3 vW;
uniform vec3 uBlue[5]; uniform vec3 uSteel[5]; uniform float uTime;
float wRamp;
uniform float uLevels[5]; uniform float uBand; uniform float uFloor;
float h21(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vnoise(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f);
  return mix(mix(h21(i), h21(i+vec2(1,0)), f.x), mix(h21(i+vec2(0,1)), h21(i+vec2(1,1)), f.x), f.y); }
float bandLevel(float l){ float o = uLevels[0]; for (int i = 1; i < 5; i++) { if (l > 0.5 * (uLevels[i-1] + uLevels[i])) o = uLevels[i]; } return o; }
// Calm water: mid blue, broad slow patches a step darker, and ripples as short horizontal light
// dashes (2 texels tall reads through the camera squash) that drift and blink in rows.
// The body sits on the steel ramp (a grey-blue that belongs with our muted ramps; the blue ramp's
// body read as saturated royal blue), with only the ripples and glints on blue.
vec3 waterAlbedo(vec2 xz){
  float t = uTime;
  float patchy = vnoise(xz / 3.1 + vec2(t * 0.05, 0.0)) * 0.7 + vnoise(xz / 1.3 - vec2(0.0, t * 0.04)) * 0.3;
  vec3 c = uSteel[1]; wRamp = ${rampId('steel')}.0;
  if (patchy > 0.62) { c = uBlue[1]; wRamp = ${rampId('blue')}.0; }   // slow drifts of deeper blue
  vec2 cell = floor(vec2((xz.x + t * 0.12) / 0.38, xz.y / 0.125));
  float r = h21(cell);
  float blink = step(0.5, fract(r * 7.0 + t * 0.35));
  if (r > 0.965 && blink > 0.5) { c = uBlue[3]; wRamp = ${rampId('blue')}.0; }   // quiet audit (kit 1.4): half the ripples (was r > 0.93)
  if (r > 0.995) { c = uBlue[4]; wRamp = ${rampId('blue')}.0; }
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
  const g = new THREE.Group();
  g.userData.oid = 0;
  for (const r of regions) {
    const mesh = new THREE.Mesh(flatShape(outlineOf(r), r.y ?? WATER_Y), waterMaterial());
    mesh.receiveShadow = true;
    mesh.userData.oid = 0;
    mesh.userData.water = true;
    g.add(mesh);
  }
  return g;
}
