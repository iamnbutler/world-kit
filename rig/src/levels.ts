// The rig's drawing of a terrain grid (terrain.ts): the masonry of every drop whose high cell says 'w', with a
// dressed coping on its crest, and the plain earth section where the grid meets the plot's edge. Plain retaining
// runs, the walls of pits and stair notches, foundations under buildings on a brink: the corners and stacks that
// would otherwise take a kit piece each. Rock, earth, quays, stairs and ramps stay kit pieces; they have a
// silhouette, or people walk on them.
import * as THREE from 'three';
import { RAMPS, rampId } from './palette';
import { band, writeRamp, SPLIT_FRAG, SPLIT_END, NI_VERT, NI_FRAG } from './materials';
import { CELL, LEVEL_STEP, type Terrain } from './terrain';

const WALL = 0, SECTION = 1, COPING = 2;
/** The coping's width on the crest and how far it stands proud of the face (edge_retain_h12's are 0.32 and 0.04). */
const COPE_W = 0.32, COPE_OUT = 0.04, COPE_H = 0.05;

export function makeFaces(t: Terrain, groundY = 0): THREE.Mesh | null {
  const pos: number[] = [], nrm: number[] = [], uvs: number[] = [], sty: number[] = [];
  const H = t.rows.length, W = t.rows[0]?.length ?? 0;
  const bare = (i: number, j: number) => t.faces?.[j]?.[i] === 'x';
  const raw = (i: number, j: number) => { const c = t.rows[j]?.[i]; return c !== undefined && c >= '0' && c <= '9' ? c.charCodeAt(0) - 48 : null; };
  // a stair cell's neighbours drop to the level below it: the flight fills the cell from its foot
  const lv = (i: number, j: number) => { const v = raw(i, j); return v !== null && bare(i, j) ? Math.max(0, v - 1) : v; };
  // a vertical quad on the line a-b, from y0 to y1, facing n; u runs along the edge in world units
  const quad = (ax: number, az: number, bx: number, bz: number, y0: number, y1: number, n: [number, number], s: number) => {
    const u = (x: number, z: number) => (n[0] !== 0 ? z : x);
    const v = [[ax, y0, az], [bx, y0, bz], [bx, y1, bz], [ax, y1, az]];
    const cross = (bx - ax) * n[1] - (bz - az) * n[0];
    for (const k of cross < 0 ? [0, 1, 2, 0, 2, 3] : [0, 2, 1, 0, 3, 2]) { pos.push(...v[k]); nrm.push(n[0], 0, n[1]); uvs.push(u(v[k][0], v[k][2]), v[k][1]); sty.push(s); }
  };
  // the coping's top: a strip from the edge line, COPE_OUT proud, COPE_W back onto the high cell
  const cope = (ax: number, az: number, bx: number, bz: number, n: [number, number], top: number) => {
    const o = [n[0] * COPE_OUT, n[1] * COPE_OUT], b = [-n[0] * COPE_W, -n[1] * COPE_W], y = top + COPE_H;
    const v = [[ax + o[0], az + o[1]], [bx + o[0], bz + o[1]], [bx + b[0], bz + b[1]], [ax + b[0], az + b[1]]];
    const cr = (v[1][0] - v[0][0]) * (v[3][1] - v[0][1]) - (v[1][1] - v[0][1]) * (v[3][0] - v[0][0]);
    for (const k of cr > 0 ? [0, 1, 2, 0, 2, 3] : [0, 2, 1, 0, 3, 2]) { pos.push(v[k][0], y, v[k][1]); nrm.push(0, 1, 0); uvs.push(n[0] !== 0 ? v[k][1] : v[k][0], y); sty.push(COPING); }
    quad(ax + o[0], az + o[1], bx + o[0], bz + o[1], top - 0.1, y, n, COPING);
  };
  for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) {
    if (bare(i, j)) continue;
    const a = lv(i, j); if (a === null || a === 0) continue;
    const x0 = t.at[0] + i * CELL, z0 = t.at[1] + j * CELL, x1 = x0 + CELL, z1 = z0 + CELL, top = a * LEVEL_STEP + groundY;
    const sides: [number, number, number, number, number, number, [number, number]][] = [
      [i - 1, j, x0, z0, x0, z1, [-1, 0]], [i + 1, j, x1, z0, x1, z1, [1, 0]], [i, j - 1, x0, z0, x1, z0, [0, -1]], [i, j + 1, x0, z1, x1, z1, [0, 1]],
    ];
    for (const [ni, nj, ax, az, bx, bz, n] of sides) {
      if (ni < 0 || nj < 0 || ni >= W || nj >= H) {
        if (t.rim) quad(ax, az, bx, bz, groundY - 0.6, top, n, t.rim === 'w' ? WALL : SECTION);
        continue;
      }
      const b = lv(ni, nj);
      if (b === null || b >= a || (t.faces?.[j]?.[i] ?? '-') !== 'w') continue;
      quad(ax, az, bx, bz, b * LEVEL_STEP + groundY - 0.02, top, n, WALL);
      cope(ax, az, bx, bz, n, top);
    }
  }
  if (!pos.length) return null;
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('normal', new THREE.Float32BufferAttribute(nrm, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2));
  geo.setAttribute('aStyle', new THREE.Float32BufferAttribute(sty, 1));
  const mesh = new THREE.Mesh(geo, faceMaterial(groundY));
  mesh.receiveShadow = true; mesh.castShadow = true;
  mesh.userData.oid = 0;
  mesh.userData.ground = true;
  return mesh;
}

const ramp = (name: string) => RAMPS[name].map((hex) => new THREE.Color().setStyle(hex));

function faceMaterial(groundY: number) {
  const mat = new THREE.MeshLambertMaterial({ color: 0xffffff, side: THREE.DoubleSide });
  const L = LEVEL_STEP.toFixed(2);
  mat.onBeforeCompile = (s) => {
    s.uniforms.uStone = { value: ramp('stone') }; s.uniforms.uDirt = { value: ramp('dirt') };
    s.uniforms.uLevels = band.levels; s.uniforms.uBand = band.enabled; s.uniforms.uFloor = band.floor;
    s.uniforms.uG = { value: groundY };
    s.vertexShader = s.vertexShader
      .replace('void main() {', 'attribute float aStyle; flat varying float vStyle; varying vec3 vW; varying vec2 vFaceUV;\nvoid main() {\n vStyle = aStyle; vFaceUV = uv;')
      .replace('#include <project_vertex>', '#include <project_vertex>\n vW = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    s.fragmentShader = s.fragmentShader
      .replace('void main() {', `flat varying float vStyle; varying vec3 vW; varying vec2 vFaceUV;
uniform vec3 uStone[5]; uniform vec3 uDirt[5]; uniform float uG;
uniform float uLevels[5]; uniform float uBand; uniform float uFloor;
float h21(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float bandLevel(float l){ float o = uLevels[0]; for (int i = 1; i < 5; i++) { if (l > 0.5 * (uLevels[i-1] + uLevels[i])) o = uLevels[i]; } return o; }
// a face texel's albedo and ramp: u along the edge, y the world height. Courses of rubble 0.27 tall in blocks about
// 0.6 long (edge_retain_h12's scale), a dressed course under every level line, so a drop shows how many levels it is
vec3 faceAlbedo(float u, float y, out float rmp){
  float ly = y - uG, inLv = mod(ly + 0.001, ${L});
  rmp = ${rampId('stone')}.0;
  if (vStyle > 1.5) return fract(u / 0.6) < 0.06 ? uStone[2] : uStone[3];
  if (vStyle > 0.5) { rmp = ${rampId('dirt')}.0; return mod(floor(ly / 0.6), 2.0) < 0.5 ? uDirt[0] : uDirt[1]; }
  if (inLv > ${(LEVEL_STEP - 0.1).toFixed(2)}) return uStone[3];
  if (inLv > ${(LEVEL_STEP - 0.13).toFixed(2)}) return uStone[1];
  float c = floor(inLv / 0.27), row = inLv - c * 0.27, band = floor(ly / ${L});
  float bu = u / 0.62 + h21(vec2(c, band)) * 3.0, bi = floor(bu);
  if (row < 0.045 || fract(bu) < 0.07) return uStone[1];
  float t = h21(vec2(bi, c + band * 7.0));
  return t < 0.55 ? uStone[2] : t < 0.85 ? mix(uStone[2], uStone[3], 0.5) : uStone[1];
}
void main() {`)
      .replace('#include <color_fragment>', '#include <color_fragment>\n float fRamp; diffuseColor.rgb = faceAlbedo(vFaceUV.x, vW.y, fRamp);')
      .replace('#include <opaque_fragment>', writeRamp('fRamp'))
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
  mat.customProgramCacheKey = () => 'levelfaces';
  return mat;
}
