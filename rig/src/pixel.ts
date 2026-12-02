import * as THREE from 'three';
import { LEVEL_STEP } from './terrain';
import { RAMP_NAMES, rampTable, warmTable } from './palette';
import { normalMaterial, normalMaterialMerged, MRT } from './materials';

// The pixel-art pass. Renders the scene at art resolution into a colour target (with a
// depth texture) and a normal+id target, then one full-screen pass does: outlines from
// depth/id edges, inner lines from normal creases, palette quantisation, and a cheap
// orphan-pixel cleanup. The result lives in `out` (art resolution, sRGB bytes) and is
// blitted to the canvas at an integer scale.

export const params = {
  pixel: true,       // false = raw 3D at full canvas resolution
  outline: true,
  inner: true,
  quantize: true,
  cleanup: true,
  band: true,
  duskPalette: false, // true = dusk as a palette swap (the first version); false = smooth tint
  depthThresh: 0.35, // world units
  normalThresh: 0.72, // cos of crease angle
  outlineInk: 0.42,  // silhouette = own colour × this, then quantised (selective outline)
  innerInk: 0.68,
  // characters keep a solid ink outline up close; below this many px per unit (the game zoomed out) a figure is only
  // 5-7 px wide and an ink line on each side would be most of it, so its outline is its own colour darkened, as scenery's
  charInkPpu: 14,
};

const T0 = rampTable('day');
const N = T0.rgb.length;          // 22 ramps × 5 + 5 glow
const W0 = warmTable();
const v3 = (a: number[][]) => a.map((c) => new THREE.Vector3(c[0], c[1], c[2]));
const rampNames = RAMP_NAMES;

const post = new THREE.ShaderMaterial({
  uniforms: {
    tColor: { value: null }, tDepth: { value: null }, tNormal: { value: null }, tLight: { value: null },
    uTint: { value: new THREE.Vector3(1, 1, 1) }, uLightGain: { value: 1 },
    uHalo: { value: Array.from({ length: 8 }, () => new THREE.Vector4(0, 0, 0, 0)) }, uHaloCol: { value: Array.from({ length: 8 }, () => new THREE.Vector3()) },
    uTexel: { value: new THREE.Vector2() }, uRange: { value: 100 },
    uHaze: { value: 0 }, uHazeTop: { value: 0 }, uHazeCol: { value: new THREE.Vector3(0.6, 0.66, 0.78) }, uCamM: { value: new THREE.Matrix4() }, uOrtho: { value: new THREE.Vector4(-1, 1, -1, 1) },
    uMist: { value: 0 }, uMistCol: { value: new THREE.Vector3(0.8, 0.75, 0.78) }, uMistNear: { value: 0 }, uMistFar: { value: 1 }, uNear: { value: 0.1 },
    uPalRGB: { value: v3(T0.rgb) }, uPalLab: { value: v3(T0.lab) },
    uWarmRGB: { value: v3(W0.rgb) }, uWarmLab: { value: v3(W0.lab) }, uWarmPen: { value: 0.004 },
    uOutline: { value: 1 }, uCharShade: { value: 0 }, uInner: { value: 1 }, uQuant: { value: 1 }, uClean: { value: 1 },
    uDepthT: { value: 0.35 }, uNormT: { value: 0.72 }, uOutInk: { value: 0.42 }, uInInk: { value: 0.68 },
    uBg: { value: new THREE.Vector3(0.05, 0.045, 0.07) },
    uInk: { value: (() => { const c = new THREE.Color().setStyle('#2e1c22'); return new THREE.Vector3(c.r, c.g, c.b); })() }, // deep brown, not black
  },
  vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }`,
  fragmentShader: `
precision highp float;
varying vec2 vUv;
uniform sampler2D tColor, tDepth, tNormal, tLight;
uniform vec3 uTint; uniform float uLightGain; uniform vec4 uHalo[8]; uniform vec3 uHaloCol[8];
vec3 toLin(vec3 c){ return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(0.04045, c)); }
uniform float uHaze, uHazeTop; uniform vec3 uHazeCol; uniform mat4 uCamM; uniform vec4 uOrtho;
uniform vec2 uTexel; uniform float uRange; uniform float uMist, uMistNear, uMistFar, uNear; uniform vec3 uMistCol;
uniform vec3 uPalRGB[${N}]; uniform vec3 uPalLab[${N}];
uniform vec3 uWarmRGB[3]; uniform vec3 uWarmLab[3]; uniform float uWarmPen;
uniform float uCharShade;
uniform float uOutline, uInner, uQuant, uClean, uDepthT, uNormT, uOutInk, uInInk;
uniform vec3 uBg; uniform vec3 uInk;

vec3 toSRGB(vec3 c){ c = max(c, vec3(0.0)); return mix(c * 12.92, 1.055 * pow(c, vec3(1.0/2.4)) - 0.055, step(0.0031308, c)); }
vec3 lab(vec3 c){ // c: linear rgb
  float l = 0.4122214708*c.r + 0.5363325363*c.g + 0.0514459929*c.b;
  float m = 0.2119034982*c.r + 0.6806995451*c.g + 0.1073969566*c.b;
  float s = 0.0883024619*c.r + 0.2817188376*c.g + 0.6299787005*c.b;
  l = pow(max(l,0.0), 1.0/3.0); m = pow(max(m,0.0), 1.0/3.0); s = pow(max(s,0.0), 1.0/3.0);
  return vec3(0.2104542553*l + 0.7936177850*m - 0.0040720468*s,
              1.9779984951*l - 2.4285922050*m + 0.4505937099*s,
              0.0259040371*l + 0.7827717662*m - 0.8086757660*s);
}
// Ramp-constrained quantisation: a pixel may only take a step of its own material's
// ramp (lightness decides the step), or — when light makes it strongly warm and bright —
// one of a few warm highlight colours. Background (ramp < 0) searches the whole palette.
vec3 quant(vec3 lin, int r){
  vec3 L = lab(lin);
  float bd = 1e9; vec3 best = vec3(0.0);
  if (r < 0 || r > ${N / 5 - 1}) {
    for (int i = 0; i < ${N}; i++) { vec3 d = L - uPalLab[i]; float dd = dot(d, d); if (dd < bd) { bd = dd; best = uPalRGB[i]; } }
    return best;
  }
  for (int k = 0; k < 5; k++) {
    int i = r * 5 + k;
    vec3 d = L - uPalLab[i];
    float dd = d.x*d.x*4.0 + 0.5*(d.y*d.y + d.z*d.z);
    if (dd < bd) { bd = dd; best = uPalRGB[i]; }
  }
  if (r != ${N / 5 - 1}) for (int k = 0; k < 3; k++) {
    vec3 d = L - uWarmLab[k];
    float dd = d.x*d.x*4.0 + 0.5*(d.y*d.y + d.z*d.z) + uWarmPen;
    if (dd < bd) { bd = dd; best = uWarmRGB[k]; }
  }
  return best;
}
float dep(vec2 uv){ return texture2D(tDepth, uv).r * uRange; }
vec4 nrm(vec2 uv){ return texture2D(tNormal, uv); }
int idOf(vec4 n){ return int(n.a * 255.0 + 0.5); }
int rampOf(vec2 uv){ return int(texture2D(tColor, uv).a * 64.0 + 0.5) - 1; }

vec3 shade(vec2 uv, out float kind, out int ramp){
  vec4 c4 = texture2D(tColor, uv);
  vec3 c = c4.rgb;
  ramp = int(c4.a * 64.0 + 0.5) - 1;
  float d = dep(uv);
  vec4 n = nrm(uv);
  int id = idOf(n);
  kind = 0.0;
  if (ramp < 0) return c; // background
  if (uOutline > 0.5 && id != 0) {
    vec2 o[4]; o[0] = vec2(uTexel.x,0.0); o[1] = vec2(-uTexel.x,0.0); o[2] = vec2(0.0,uTexel.y); o[3] = vec2(0.0,-uTexel.y);
    for (int k = 0; k < 4; k++) {
      vec2 q = uv + o[k];
      float dq = dep(q);
      int iq = idOf(nrm(q));
      // the nearer surface owns the edge pixel: farther neighbour, by depth or by object
      if (dq - d > uDepthT || (iq != id && dq > d + 0.02)) { kind = id >= 200 ? 3.0 : 2.0; }
    }
  }
  if (kind < 1.0 && uInner > 0.5 && id != 0 && id < 200) { // characters: outer silhouette only
    // crease: compare with left and up neighbours only, so each crease is one pixel wide
    vec2 o2[2]; o2[0] = vec2(-uTexel.x,0.0); o2[1] = vec2(0.0,uTexel.y);
    vec3 nn = n.xyz * 2.0 - 1.0;
    for (int k = 0; k < 2; k++) {
      vec2 q = uv + o2[k];
      vec4 m = nrm(q);
      if (idOf(m) == id && abs(dep(q) - d) < uDepthT && dot(nn, m.xyz * 2.0 - 1.0) < uNormT) kind = 1.0;
    }
  }
  if (kind > 1.5) c *= uOutInk; else if (kind > 0.5) c *= uInInk;
  return c;
}
vec3 finalColor(vec2 uv, out float kind){
  int r;
  vec3 lin = shade(uv, kind, r);
  if (kind > 2.5 && uCharShade < 0.5) return uInk;   // characters: ink outline (zoomed out: their own colour darkened)
  if (r < 0) return uBg;
  return uQuant > 0.5 ? quant(lin, r) : toSRGB(lin);
}

void main(){
  float kind;
  vec3 col = finalColor(vUv, kind);
  if (uClean > 0.5 && uQuant > 0.5 && kind < 0.5) {
    // orphan cleanup: a lone pixel whose 4 neighbours all agree on another colour takes it
    float k2;
    vec3 a = finalColor(vUv + vec2(uTexel.x,0.0), k2);
    vec3 b = finalColor(vUv - vec2(uTexel.x,0.0), k2);
    vec3 c = finalColor(vUv + vec2(0.0,uTexel.y), k2);
    vec3 d = finalColor(vUv - vec2(0.0,uTexel.y), k2);
    if (a == b && b == c && c == d && a != col) col = a;
  }
  // Smooth layers over the pixel art (not quantised): time-of-day tint, lamp/fire pools,
  // and soft halos around light sources.
  vec3 lin = toLin(col) * uTint + texture2D(tLight, vUv).rgb * uLightGain;
  vec2 fc = vUv / uTexel;
  for (int i = 0; i < 8; i++) {
    vec4 h = uHalo[i]; if (h.w <= 0.0) continue;
    float d = length(fc - h.xy) / h.z;
    lin += uHaloCol[i] * h.w * exp(-d * d * 3.0);
  }
  // mist: after quantising, so it never splits a colour between ramp steps (three.js fog did). Its
  // strength steps in six dithered bands by view depth past the focus, so it reads as layers of haze.
  // height haze (terrain.ts haze, CONVENTIONS "Levels"): each pixel's world height from the ortho camera and the
  // depth; every half level below the top a dithered step further toward the haze colour, dithered on the pixel grid like
  // the mist. After quantising, so it never splits a colour between ramp steps (a tint before quantising speckles setts)
  if (uHaze > 0.0 && texture2D(tColor, vUv).a > 0.0) {
    float zv = uNear + texture2D(tDepth, vUv).r * uRange;
    vec4 wp = uCamM * vec4(mix(uOrtho.x, uOrtho.y, vUv.x), mix(uOrtho.z, uOrtho.w, vUv.y), -zv, 1.0);
    float below = max(0.0, (uHazeTop - wp.y) / ${LEVEL_STEP.toFixed(2)});
    vec2 q4 = mod(floor(vUv / uTexel), 4.0);
    float bz = mod(q4.x * 8.0 + q4.y * 4.0 + mod(q4.x + q4.y, 2.0) * 2.0 + floor(q4.y / 2.0), 16.0) / 16.0;
    lin = mix(lin, uHazeCol, clamp(floor(below * 2.0 + bz) / 2.0 * uHaze, 0.0, 0.22));
  }
  if (uMist > 0.0) {
    float zw = uNear + texture2D(tDepth, vUv).r * uRange;
    float m = clamp((zw - uMistNear) / (uMistFar - uMistNear), 0.0, 1.0);
    // six steps, with a 4x4 ordered dither between them: soft in motion, still on the pixel grid
    vec2 q = mod(floor(vUv / uTexel), 4.0);
    float bay = mod(q.x * 8.0 + q.y * 4.0 + mod(q.x + q.y, 2.0) * 2.0 + floor(q.y / 2.0) * 1.0, 16.0) / 16.0;
    m = floor(m * 6.0 + bay) / 6.0;
    lin = mix(lin, uMistCol, m * uMist);
  }
  col = toSRGB(lin);
  gl_FragColor = vec4(col, kind > 1.5 ? 0.8 : kind > 0.5 ? 0.9 : 1.0);
}`,
  depthTest: false, depthWrite: false,
});

const blit = new THREE.ShaderMaterial({
  uniforms: { tSrc: { value: null } },
  vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }`,
  fragmentShader: `uniform sampler2D tSrc; varying vec2 vUv; void main(){ gl_FragColor = vec4(texture2D(tSrc, vUv).rgb, 1.0); }`,
  depthTest: false, depthWrite: false,
});

const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2));
const quadScene = new THREE.Scene();
quadScene.add(quad);
const quadCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);

export class PixelPipeline {
  color!: THREE.WebGLRenderTarget;
  normal!: THREE.WebGLRenderTarget;
  out!: THREE.WebGLRenderTarget;
  w = 0; h = 0; scale = 1;
  constructor(public renderer: THREE.WebGLRenderer) {}

  resize(artW: number, artH: number) {
    if (artW === this.w && artH === this.h) return;
    this.w = artW; this.h = artH;
    this.color?.dispose(); this.normal?.dispose(); this.out?.dispose();
    const opt = { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, generateMipmaps: false };
    this.color = new THREE.WebGLRenderTarget(artW, artH, { ...opt, type: THREE.HalfFloatType, count: MRT.on ? 3 : 2, depthTexture: new THREE.DepthTexture(artW, artH, THREE.FloatType) });
    if (MRT.on) this.color.textures[2].type = THREE.UnsignedByteType;   // normal + id: 8-bit, exactly as the old id target held them
    this.normal = new THREE.WebGLRenderTarget(artW, artH, { ...opt, type: THREE.UnsignedByteType });
    this.out = new THREE.WebGLRenderTarget(artW, artH, { ...opt, type: THREE.UnsignedByteType });
  }

  /** Profiling (bench): when set, each pass ends with a GPU finish and pushes [label, ms since the frame began]. */
  prof: [string, number][] | null = null;
  private mark(label: string, t0: number) {
    if (!this.prof) return;
    const gl = this.renderer.getContext(); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, this.px);
    this.prof.push([label, performance.now() - t0]);
  }
  private px = new Uint8Array(4);
  render(scene: THREE.Scene, cam: THREE.OrthographicCamera, viewport: { x: number; y: number; w: number; h: number }) {
    const r = this.renderer, t0 = performance.now();
    const bg0 = scene.background as THREE.Color | null;
    if (bg0) { const c = bg0; post.uniforms.uBg.value.set(...[c.r, c.g, c.b].map((x) => (x <= 0.0031308 ? 12.92 * x : 1.055 * x ** (1 / 2.4) - 0.055)) as [number, number, number]); }
    scene.background = null;
    r.setRenderTarget(this.color);
    r.setClearColor(0x000000, 0);
    r.clear();
    r.render(scene, cam);
    this.mark('colour (+shadows)', t0);
    scene.background = bg0;
    // normal + id: written by the colour pass into its third target (MRT.on, CRITIQUE §9); else its own pass
    if (!MRT.on) {
    const swapped: [THREE.Mesh, THREE.Material | THREE.Material[]][] = [];
    const sm = r.shadowMap.autoUpdate;   // (this restored .enabled into .autoUpdate before kit 1.2, so shadows redrew every frame)
    r.shadowMap.autoUpdate = false;
    const hidden: THREE.Object3D[] = [];
    scene.traverseVisible((o: any) => { if (o.userData.skipNormalPass) hidden.push(o); });
    hidden.forEach((o) => (o.visible = false));
    scene.traverseVisible((o: any) => {
      if (o.isMesh) {
        swapped.push([o, o.material]);
        o.material = o.userData.merged ? normalMaterialMerged() : normalMaterial(o.userData.oid ?? 0, false);
      }
    });
    this.mark('id pass: traverse + swap (cpu)', t0);
    const bg = scene.background;
    scene.background = null;
    r.setRenderTarget(this.normal);
    r.setClearColor(0x000000, 0);
    r.clear();
    r.render(scene, cam);
    this.mark('id pass render', t0);
    scene.background = bg;
    for (const [o, m] of swapped) o.material = m;
    hidden.forEach((o) => (o.visible = true));
    r.shadowMap.autoUpdate = sm;
    }

    const u = post.uniforms;
    u.tColor.value = this.color.textures[0];
    u.tLight.value = this.color.textures[1];
    u.tDepth.value = this.color.depthTexture;
    u.tNormal.value = MRT.on ? this.color.textures[2] : this.normal.texture;
    u.uTexel.value.set(1 / this.w, 1 / this.h);
    u.uRange.value = cam.far - cam.near; u.uNear.value = cam.near;
    if ((cam as THREE.OrthographicCamera).isOrthographicCamera) { const oc = cam as THREE.OrthographicCamera; u.uCamM.value.copy(oc.matrixWorld); u.uOrtho.value.set(oc.left / oc.zoom, oc.right / oc.zoom, oc.bottom / oc.zoom, oc.top / oc.zoom); }
    { const oc = cam as THREE.OrthographicCamera; const ppu = oc.isOrthographicCamera ? this.h / ((oc.top - oc.bottom) / oc.zoom) : 99; u.uCharShade.value = +(ppu < params.charInkPpu); }
    u.uOutline.value = +params.outline; u.uInner.value = +params.inner; u.uQuant.value = +params.quantize; u.uClean.value = +params.cleanup;
    u.uDepthT.value = params.depthThresh; u.uNormT.value = params.normalThresh; u.uOutInk.value = params.outlineInk; u.uInInk.value = params.innerInk;
    quad.material = post;
    r.setRenderTarget(this.out);
    r.render(quadScene, quadCam);
    this.mark('post', t0);

    quad.material = blit;
    blit.uniforms.tSrc.value = this.out.texture;
    r.setRenderTarget(null);
    r.setClearColor(0x0d0b12, 1);
    r.clear();
    r.setViewport(viewport.x, viewport.y, viewport.w, viewport.h);
    r.render(quadScene, quadCam);
    r.setViewport(0, 0, r.domElement.width / r.getPixelRatio(), r.domElement.height / r.getPixelRatio());   // CSS pixels, as setViewport takes them
    this.mark('blit', t0);
  }

  /** Art-resolution RGBA of the last frame (top row first). Alpha marks outline (204) / inner (230). */
  read(): Uint8Array {
    const buf = new Uint8Array(this.w * this.h * 4);
    this.renderer.readRenderTargetPixels(this.out, 0, 0, this.w, this.h, buf);
    // flip to top-first
    const row = this.w * 4, f = new Uint8Array(buf.length);
    for (let y = 0; y < this.h; y++) f.set(buf.subarray((this.h - 1 - y) * row, (this.h - y) * row), y * row);
    return f;
  }
}
export { rampNames };
export const smooth = post.uniforms;
export function setPaletteVariant(v: 'day' | 'dusk') {
  const t = rampTable(v);
  post.uniforms.uPalRGB.value = v3(t.rgb);
  post.uniforms.uPalLab.value = v3(t.lab);
}
