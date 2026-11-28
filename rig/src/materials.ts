import * as THREE from 'three';
import { GLOW_ID, rampId } from './palette';

// One lit material for every kit mesh: Lambert with vertex colours (palette albedo),
// and the *total* irradiance (sun + sky + lamps + fire, after shadows) banded into
// a few steps before it multiplies the albedo. Banding the sum rather than each
// light keeps a lamp's falloff in the same steps as the sun's terminator.
export const band = {
  levels: { value: [0.34, 0.56, 0.78, 1.0, 1.2] },
  enabled: { value: 1 },
  floor: { value: 0.34 },
};

// Every material writes its palette ramp id into alpha ((id+1)/64) so the pixel pass can
// keep each material on its own ramp. Background clears to alpha 0.
export const RAMP_VERT = (s: { vertexShader: string }) => {
  s.vertexShader = s.vertexShader
    .replace('void main() {', 'attribute float aRamp; flat varying float vRamp;\nvoid main() {\n vRamp = aRamp;');
};
export const writeRamp = (expr: string) => `#include <opaque_fragment>\n gl_FragColor.a = (${expr} + 1.0) / 64.0;`;

// Occlusion cut-out: scenery fragments nearer the camera than a character, inside an
// ellipse around that character on screen, are discarded on a 4×4 Bayer pattern so the
// character shows through. Characters themselves use a material without it.
export const occl = { pos: { value: Array.from({ length: 8 }, () => new THREE.Vector4(-1e4, -1e4, 0, 0)) }, on: { value: 1 } };
export const OCCL_VERT = (s: { vertexShader: string }) => {
  s.vertexShader = s.vertexShader.replace('void main() {', 'varying float vViewDist;\nvoid main() {').replace('#include <project_vertex>', '#include <project_vertex>\n vViewDist = -mvPosition.z;');
};
export const OCCL_FRAG = (s: { fragmentShader: string; uniforms: any }) => {
  s.uniforms.uOccl = occl.pos; s.uniforms.uOcclOn = occl.on;
  s.fragmentShader = s.fragmentShader.replace('void main() {', `varying float vViewDist; uniform vec4 uOccl[8]; uniform float uOcclOn;
float bayer4(vec2 p){ int x = int(mod(p.x,4.0)), y = int(mod(p.y,4.0)); int i = x + y*4;
  int b[16] = int[16](0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5); return (float(b[i]) + 0.5) / 16.0; }
void main() {
  if (uOcclOn > 0.5) for (int i = 0; i < 8; i++) {
    vec4 o = uOccl[i]; // xy = art-pixel centre, z = view distance, w = radius px
    if (o.w <= 0.0) continue;
    vec2 d = (gl_FragCoord.xy - o.xy) / vec2(o.w * 0.7, o.w);
    float r = dot(d, d);
    if (r < 1.0 && vViewDist < o.z - 1.2 && bayer4(gl_FragCoord.xy - o.xy) < 0.8 * smoothstep(1.0, 0.6, r)) discard;
  }`);
};

// Smooth light layer: point lights (lamps, fire) are accumulated separately and written
// to a second render target, unbanded; the pixel pass adds them after quantisation.
// With split off (raw 3D), they are added back into the normal lighting.
export const split = { value: 1 };
const LFB = THREE.ShaderChunk.lights_fragment_begin;
const ps = LFB.indexOf('#if ( NUM_POINT_LIGHTS > 0 ) && defined( RE_Direct )');
const pe = LFB.indexOf('#pragma unroll_loop_end', ps);
const LIGHTS_SPLIT = 'ReflectedLight pointRL = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );\n' +
  LFB.slice(0, ps) + LFB.slice(ps, pe).replace(/material, reflectedLight \);/g, 'material, pointRL );') + LFB.slice(pe);
export const SPLIT_FRAG = (s: { fragmentShader: string; uniforms: any }) => {
  s.uniforms.uSplit = split;
  s.fragmentShader = 'layout(location = 1) out highp vec4 gLight;\nuniform float uSplit;\n' + s.fragmentShader.replace('#include <lights_fragment_begin>', LIGHTS_SPLIT);
};
// One geometry pass (CRITIQUE §9): every colour-pass material also writes the id pass's output, location 2 =
// view-space normal (rgb) and outline id (a), quantised as the old 8-bit id target held them. The id is the
// per-vertex aOid on merged meshes (merge.ts) or the per-object uOid main.ts sets before each draw (a mesh with
// no aOid reads the attribute default, 0).
export const oidU = { value: 0 };
export const MRT = { on: true };
export const NI_VERT = (s: { vertexShader: string }, viaVarying = false) => {
  s.vertexShader = s.vertexShader.replace('void main() {', 'attribute float aOid; varying float vOidNI;' + (viaVarying ? ' varying vec3 vNI;' : '') + '\nvoid main() {\n vOidNI = aOid;' + (viaVarying ? ' vNI = normalMatrix * normal;' : ''));
};
export const NI_FRAG = (s: { fragmentShader: string; uniforms: any }, n = 'normal', viaVarying = false) => {
  s.uniforms.uOid = oidU;
  s.fragmentShader = 'layout(location = 2) out highp vec4 gNI;\nuniform float uOid; varying float vOidNI;' + (viaVarying ? ' varying vec3 vNI;' : '') + '\n' + s.fragmentShader;
  s.fragmentShader = s.fragmentShader.replace(/}\s*$/, `  gNI = vec4(floor((normalize(${viaVarying ? 'vNI' : n}) * 0.5 + 0.5) * 255.0 + 0.5) / 255.0, min(floor(max(vOidNI, uOid) + 0.5), 255.0) / 255.0);\n}`);
};
export const SPLIT_END = `gLight = vec4(pointRL.directDiffuse * uSplit, 1.0);\noutgoingLight += pointRL.directDiffuse * (1.0 - uSplit);`;

// Winter: every face pointing up blends to snow (the bone ramp's top step) by its slope; flat
// ground-ramp surfaces (streets, lanes, yards) only in a patchy dither, so they read as trodden.
export const snow = { amount: { value: 0 }, col: { value: new THREE.Color('#f2ecdc').convertSRGBToLinear() }, wet: { value: 0 }, mask: { value: null as THREE.Texture | null }, maskRect: { value: new THREE.Vector4(0, 0, 1, 1) }, hasMask: { value: 0 } };
const SNOW_RAMPS = { bone: rampId('bone'), stone: rampId('stone'), dirt: rampId('dirt') };
function patch(m: THREE.Material, key: string, occlude = true, snowy = true) {
  m.onBeforeCompile = (s) => {
    RAMP_VERT(s); NI_VERT(s);
    if (occlude) { OCCL_VERT(s); OCCL_FRAG(s); }
    SPLIT_FRAG(s);
    s.uniforms.uSnow = snowy ? snow.amount : { value: 0 }; s.uniforms.uSnowCol = snow.col; s.uniforms.uWet = snowy ? snow.wet : { value: 0 }; s.uniforms.uSnowMask = snow.mask; s.uniforms.uMaskRect = snow.maskRect; s.uniforms.uHasMask = snow.hasMask;
    s.vertexShader = s.vertexShader.replace('void main() {', 'varying float vUpW; varying vec2 vWxz; varying float vWy;\nvoid main() {')
      .replace('#include <defaultnormal_vertex>', '#include <defaultnormal_vertex>\n vUpW = normalize(mat3(modelMatrix) * objectNormal).y; vWxz = (modelMatrix * vec4(position, 1.0)).xz; vWy = (modelMatrix * vec4(position, 1.0)).y;');
    s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', writeRamp(`(sn > 0.5 ? ${SNOW_RAMPS.bone}.0 : vRamp)`))
      .replace('#include <color_fragment>', `#include <color_fragment>
 if (uWet > 0.0 && vUpW > 0.6) diffuseColor.rgb *= 1.0 - 0.22 * uWet;   // rain: wet surfaces a step darker
 // puddles (B's flat steel water a few mm over the ground) catch the pale sky in rain
 if (uWet > 0.0 && vUpW > 0.97 && vWy < 0.05 && abs(vRamp - ${rampId('steel')}.0) < 0.5) diffuseColor.rgb = mix(diffuseColor.rgb, uSnowCol, 0.55 * uWet);
 if (uSnow > 0.0) {
   float up = smoothstep(0.30, 0.55, vUpW);            // full snow on anything up to about 55 degrees
   bool groundy = vUpW > 0.97 && vWy < 1.5;            // the ground's own surface (tiles, decals)
   // worn by use: the generator's trodden mask (wheel tracks, footpaths, doors), dithered at 8 per unit
   float worn = 0.0;
   if (uHasMask > 0.5) worn = texture2D(uSnowMask, (vWxz - uMaskRect.xy) / uMaskRect.zw).r;
   vec2 cell = floor(vWxz * 8.0);
   float h = fract(sin(dot(cell, vec2(12.9898, 78.233))) * 43758.5453);
   sn = uSnow * up * (groundy ? step(worn, h * 0.9 + 0.05) : 1.0);
   diffuseColor.rgb = mix(diffuseColor.rgb, uSnowCol, sn);
 }`)
      .replace('void main() {', 'flat varying float vRamp; varying float vUpW; varying vec2 vWxz; varying float vWy; uniform float uSnow; uniform float uWet; uniform vec3 uSnowCol; uniform sampler2D uSnowMask; uniform vec4 uMaskRect; uniform float uHasMask;\nvoid main() {\n float sn = 0.0;');
    s.uniforms.uLevels = band.levels;
    s.uniforms.uBand = band.enabled;
    s.uniforms.uFloor = band.floor;
    s.fragmentShader = s.fragmentShader
      .replace('void main() {', `uniform float uLevels[5]; uniform float uBand; uniform float uFloor;
float bandLevel(float l){
  float o = uLevels[0];
  for (int i = 1; i < 5; i++) { if (l > 0.5 * (uLevels[i-1] + uLevels[i])) o = uLevels[i]; }
  return o;
}
void main() {`)
      .replace(
        'vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + totalEmissiveRadiance;',
        `vec3 lit = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse;
vec3 alb = max(diffuseColor.rgb, vec3(0.03));
vec3 irr = lit / alb;                      // light reaching the surface, per channel
float l = max(dot(irr, vec3(0.2126, 0.7152, 0.0722)), 1e-4);
float lb = max(bandLevel(l), uFloor);
vec3 tint = irr / l;                       // keep the light's hue, band its strength
tint = mix(vec3(1.0), tint, 0.85);
vec3 banded = alb * tint * lb;
vec3 outgoingLight = mix(lit, banded, uBand) + totalEmissiveRadiance;
${SPLIT_END}`,
      );
    NI_FRAG(s);
  };
  m.customProgramCacheKey = () => key;
}

export const litMaterial = new THREE.MeshLambertMaterial({ vertexColors: true });
patch(litMaterial, 'banded-lambert');
export const actorMaterial = new THREE.MeshLambertMaterial({ vertexColors: true });
patch(actorMaterial, 'banded-lambert-actor', false, false);

// Large flat kit faces (roof wedges) read as empty planes at pixel scale. This variant
// draws world-anchored shingle courses so the roof has the texture a pixel artist would give it.
export const shingleMaterial = new THREE.MeshLambertMaterial({ vertexColors: true });
patch(shingleMaterial, 'shingle');
const base = shingleMaterial.onBeforeCompile;
shingleMaterial.onBeforeCompile = (s, r) => {
  base(s, r);
  s.vertexShader = s.vertexShader.replace('void main() {', 'varying vec3 vW;\nvoid main() {').replace('#include <project_vertex>', '#include <project_vertex>\n vW = (modelMatrix * vec4(transformed, 1.0)).xyz;');
  s.fragmentShader = s.fragmentShader.replace('void main() {', 'varying vec3 vW;\nvoid main() {').replace('#include <color_fragment>', `#include <color_fragment>
  if (abs(vRamp - ${rampId('roof')}.0) < 0.5 || abs(vRamp - ${rampId('clay')}.0) < 0.5 || abs(vRamp - ${rampId('terra')}.0) < 0.5 || abs(vRamp - ${rampId('autumn')}.0) < 0.5 || abs(vRamp - ${rampId('stone')}.0) < 0.5 || abs(vRamp - ${rampId('wood')}.0) < 0.5) { float row = vW.y / 0.34; float fr = fract(row);
    vec3 fn = normalize(cross(dFdx(vW), dFdy(vW))); vec2 tg = normalize(vec2(-fn.z, fn.x) + 1e-5);
    float col = fract(dot(vW.xz, tg) / 0.42 + floor(row) * 0.5 + 0.17 * sin(floor(row) * 3.1));
    if (fr < 0.2) diffuseColor.rgb *= 0.62;            // course shadow line
    else if (col < 0.09 && fr < 0.6) diffuseColor.rgb *= 0.78; // tile joints, broken up
    else if (fr > 0.78) diffuseColor.rgb *= 1.14; }`);
};
shingleMaterial.customProgramCacheKey = () => 'shingle';
export const glowMaterial = new THREE.MeshBasicMaterial({ vertexColors: true, toneMapped: false });
glowMaterial.onBeforeCompile = (s) => {
  s.fragmentShader = 'layout(location = 1) out highp vec4 gLight;\n' + s.fragmentShader.replace('#include <opaque_fragment>', writeRamp(`${GLOW_ID}.0`) + '\n gLight = vec4(0.0, 0.0, 0.0, 1.0);');
  NI_VERT(s, true); NI_FRAG(s, 'vNI', true);
};
glowMaterial.customProgramCacheKey = () => 'glow-ramp';

// Normal + id pass: view-space normal in rgb, object id in alpha (0 = ground: no outline).
const normalMats = new Map<number, THREE.MeshNormalMaterial>();
/** The id pass for merged meshes (rig/src/merge.ts): the outline id comes from each vertex (aOid), as normalMaterial's uniform
 *  would have given that prop; the see-through hole applies throughout, as it does in the colour pass. */
let mergedNormal: THREE.MeshNormalMaterial | null = null;
export function normalMaterialMerged(): THREE.MeshNormalMaterial {
  if (mergedNormal) return mergedNormal;
  const m = new THREE.MeshNormalMaterial();
  m.onBeforeCompile = (s) => {
    s.vertexShader = s.vertexShader.replace('void main() {', 'attribute float aOid;\nvarying float vOid;\nvoid main() {\n vOid = aOid;');
    OCCL_VERT(s); OCCL_FRAG(s);
    s.fragmentShader = s.fragmentShader
      .replace('void main() {', 'varying float vOid;\nvoid main() {')
      .replace('#include <opaque_fragment>', '').replace(/#ifdef OPAQUE\s*gl_FragColor\.a = 1\.0;\s*#endif/, '')
      .replace(/}\s*$/, '  gl_FragColor.a = vOid / 255.0;\n}');
  };
  m.customProgramCacheKey = () => 'normal-id-merged';
  return (mergedNormal = m);
}
export function normalMaterial(id: number, flat = false): THREE.MeshNormalMaterial {
  const k = id * 2 + (flat ? 1 : 0);
  let m = normalMats.get(k);
  if (!m) {
    m = new THREE.MeshNormalMaterial({ flatShading: flat });
    const uid = { value: id / 255 };
    m.onBeforeCompile = (s) => {
      s.uniforms.uId = uid;
      if (id > 0 && id < 200) { OCCL_VERT(s); OCCL_FRAG(s); }
      s.fragmentShader = s.fragmentShader
        .replace('void main() {', 'uniform float uId;\nvoid main() {')
        .replace('#include <opaque_fragment>', '').replace(/#ifdef OPAQUE\s*gl_FragColor\.a = 1\.0;\s*#endif/, '')
        .replace(/}\s*$/, '  gl_FragColor.a = uId;\n}');
    };
    m.customProgramCacheKey = () => 'normal-id' + (flat ? 'f' : '') + (id > 0 && id < 200 ? 'o' : '');
    normalMats.set(k, m);
  }
  return m;
}
