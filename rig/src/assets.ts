import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import * as SkeletonUtils from 'three/examples/jsm/utils/SkeletonUtils.js';
import { nearestAlbedo, exactEntry, entry, GLOW, rampId, GLOW_ID, RAMP_NAMES, type Entry } from './palette';
import { litMaterial, glowMaterial, shingleMaterial } from './materials';

export type Manifest = {
  models: Record<string, { url: string; pack?: string; kind: string; scale: number; size: number[]; anchor: number[]; height?: number; footprint: number[] }>;
  clips: Record<string, { lib: string; duration: number; role?: string; loop?: boolean; timeScale?: number }>;
};
export let manifest: Manifest;
export async function loadManifest() {
  manifest = await (await fetch('/manifest.json')).json();
  return manifest;
}

const loader = new GLTFLoader();
const cache = new Map<string, Promise<any>>();
function load(url: string) {
  if (!cache.has(url)) cache.set(url, loader.loadAsync(url));
  return cache.get(url)!;
}

// Pixel reader for kit atlases, so colours can be sampled per vertex.
const atlasCache = new WeakMap<object, ImageData>();
function atlasPixels(tex: THREE.Texture): ImageData | null {
  const img = tex.image as CanvasImageSource & { width: number; height: number };
  if (!img) return null;
  let d = atlasCache.get(img);
  if (!d) {
    const c = document.createElement('canvas');
    c.width = img.width; c.height = img.height;
    const g = c.getContext('2d', { willReadFrequently: true })!;
    g.drawImage(img, 0, 0);
    d = g.getImageData(0, 0, c.width, c.height);
    atlasCache.set(img, d);
  }
  return d;
}

export type Remap = { ramps?: Record<string, string>; only?: string[]; pattern?: 'shingle' };
export const remapLog: Record<string, Record<string, number>> = {};

// Bake each mesh's albedo (atlas texel under each vertex) into a palette vertex colour,
// then swap the material for the shared banded one. Geometry is cloned per remap key.
const geoCache = new Map<string, THREE.BufferGeometry>();
// Textured kits (Quaternius): the image texture is kept and drawn per pixel; the material is
// assigned the palette ramp nearest the texture's average colour, so the pixel pass quantises
// the texture's detail onto that ramp's steps. Normal and roughness maps are dropped.
const texMats = new Map<string, THREE.Material>();
const texRamp = new Map<string, string>();
function isPhotoTexture(t: THREE.Texture | null | undefined) {
  const img = t?.image as { width: number } | undefined;
  return !!img && img.width >= 128;
}
function averageRamp(tex: THREE.Texture, remap: Remap, tint: THREE.Color): string {
  const k = tex.uuid + JSON.stringify(remap.only ?? []);
  if (!texRamp.has(k)) {
    const pix = atlasPixels(tex);
    let r = 0, g = 0, b = 0, n = 0;
    if (pix) for (let i = 0; i < pix.data.length; i += 64) { if (pix.data[i + 3] < 128) continue; r += pix.data[i]; g += pix.data[i + 1]; b += pix.data[i + 2]; n++; }
    const t = tint.clone().convertLinearToSRGB();
    const rgb: [number, number, number] = n ? [(r / n / 255) * t.r, (g / n / 255) * t.g, (b / n / 255) * t.b] : [0.5, 0.5, 0.5];
    texRamp.set(k, nearestAlbedo(rgb, remap.only).ramp);
  }
  return texRamp.get(k)!;
}
function remapTextured(mesh: THREE.Mesh, src: THREE.MeshStandardMaterial, remap: Remap) {
  let ramp = averageRamp(src.map!, remap, src.color ?? new THREE.Color(1, 1, 1));
  ramp = remap.ramps?.[ramp] ?? ramp;
  const mk = `${src.map!.uuid}|${ramp}|${src.alphaTest > 0 || src.transparent ? 'cut' : ''}`;
  let m = texMats.get(mk);
  if (!m) {
    const lm = litMaterial.clone() as THREE.MeshLambertMaterial;
    lm.onBeforeCompile = litMaterial.onBeforeCompile;
    lm.customProgramCacheKey = litMaterial.customProgramCacheKey;
    lm.map = src.map; lm.color.copy(src.color ?? new THREE.Color(1, 1, 1));
    // Sample a blurrier mip: photo-texture detail finer than an art pixel aliases into streaks.
    const base = lm.onBeforeCompile;
    lm.onBeforeCompile = (sh, r) => { base(sh, r); sh.fragmentShader = sh.fragmentShader.replace('#include <map_fragment>', '#ifdef USE_MAP\n diffuseColor *= texture2D( map, vMapUv, 1.25 );\n#endif'); };
    lm.customProgramCacheKey = () => 'banded-lambert-tex';
    if (src.alphaTest > 0 || src.transparent) { lm.alphaTest = Math.max(0.5, src.alphaTest); lm.side = THREE.DoubleSide; }
    m = lm; texMats.set(mk, m);
  }
  const geo = mesh.geometry.clone();
  const n = geo.getAttribute('position').count;
  geo.setAttribute('color', new THREE.BufferAttribute(new Float32Array(n * 3).fill(1), 3));
  geo.setAttribute('aRamp', new THREE.BufferAttribute(new Float32Array(n).fill(rampId(ramp)), 1));
  mesh.geometry = geo;
  mesh.material = m;
  mesh.castShadow = true; mesh.receiveShadow = true;
  // cut-out leaves: the id/normal pass has no alpha test, so it would outline whole cards
  if (src.alphaTest > 0 || src.transparent) mesh.userData.skipNormalPass = true;
  (remapLog['textured'] ??= {})[ramp] = ((remapLog['textured'] ??= {})[ramp] ?? 0) + 1;
}
function remapMesh(mesh: THREE.Mesh, key: string, remap: Remap, textured = false) {
  const src = mesh.material as THREE.MeshStandardMaterial;
  if (textured && isPhotoTexture(src.map)) return remapTextured(mesh, src, remap);
  const isGlow = /glow|flame|fire|light/i.test(src.name) || (src.emissive && src.emissive.getHex() > 0 && (src.emissiveIntensity ?? 1) > 0);
  const gk = `${mesh.geometry.uuid}|${key}`;
  let geo = geoCache.get(gk);
  if (!geo) {
    geo = mesh.geometry.clone();
    const uv = geo.getAttribute('uv') as THREE.BufferAttribute | undefined;
    const pos = geo.getAttribute('position');
    const pix = src.map ? atlasPixels(src.map) : null;
    const colors = new Float32Array(pos.count * 3);
    const ramps = new Float32Array(pos.count);
    const base = src.color ?? new THREE.Color(1, 1, 1);
    const tally = (remapLog[key] ??= {});
    const c = new THREE.Color();
    for (let i = 0; i < pos.count; i++) {
      let rgb: [number, number, number];
      if (pix && uv) {
        const u = uv.getX(i) - Math.floor(uv.getX(i)), v = uv.getY(i) - Math.floor(uv.getY(i));
        const x = Math.min(pix.width - 1, Math.floor(u * pix.width)), y = Math.min(pix.height - 1, Math.floor(v * pix.height));
        const o = (y * pix.width + x) * 4;
        rgb = [pix.data[o] / 255, pix.data[o + 1] / 255, pix.data[o + 2] / 255];
        // base colour factor is linear; apply in sRGB approximately
        const b = base.clone().convertLinearToSRGB();
        rgb = [rgb[0] * b.r, rgb[1] * b.g, rgb[2] * b.b];
      } else {
        const b = base.clone().convertLinearToSRGB();
        rgb = [b.r, b.g, b.b];
      }
      let e: Entry;
      if (isGlow) {
        const hex = GLOW[0];
        c.setStyle(hex);
        colors.set([c.r, c.g, c.b], i * 3);
        ramps[i] = GLOW_ID;
        continue;
      }
      const authored = /^ramp_([a-z]+)_(\d)$/.exec(src.name ?? '');
      // the figures' atlas (`palette`) holds exact palette colours, class ramps included
      e = authored ? entry(authored[1], +authored[2]) : (src.name === 'palette' && exactEntry(rgb)) || nearestAlbedo(rgb, remap.only);
      const to = remap.ramps?.[e.ramp];
      if (to) e = entry(to, e.step);
      tally[e.ramp] = (tally[e.ramp] ?? 0) + 1;
      c.setStyle(e.hex); // sRGB hex → linear working colour
      colors.set([c.r, c.g, c.b], i * 3);
      ramps[i] = rampId(e.ramp);
    }
    geo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
    geo.setAttribute('aRamp', new THREE.BufferAttribute(ramps, 1));
    geoCache.set(gk, geo);
  }
  mesh.geometry = geo;
  mesh.material = isGlow ? glowMaterial : remap.pattern === 'shingle' ? shingleMaterial : litMaterial;
  mesh.userData.glow = isGlow;
  mesh.castShadow = !isGlow;
  mesh.receiveShadow = true;
}

// World kit: glTFs from the repo's export/ (served at /own/), authored at world scale with the origin
// where it belongs. A material named exactly after a palette ramp keeps its drawn texture,
// sampled nearest with no mips (one texel should land on about one art pixel), on that ramp.
// every palette ramp (the terrain ramps of kit 1.7 included: a ground drawing on `sand` is a material named `sand.2xx`)
const RAMP_NAME = new RegExp(`^(${RAMP_NAMES.join('|')})(?:\\.\\d+)?$`);
// Styles (export/kit.json): a style maps each material role to [ramp, drawing]; the drawing is
// textures/d32/style/<drawing>@<ramp>.png. Key: own:<piece>#<style>.
let kitMeta: Promise<any> | null = null;
const kit = () => (kitMeta ??= fetch(`/own/export/kit.json?v=${Date.now() >> 12}`).then((r) => r.json()));
/** The kit index (export/kit.json): every piece's metadata, for scenes that dress themselves. */
export const kitIndex = kit;
const styleTex = new Map<string, Promise<THREE.Texture>>();
function textureStyle(drawing: string, ramp: string) {
  const k = drawing + '@' + ramp;
  if (!styleTex.has(k)) styleTex.set(k, texLoader.loadAsync(`/own/textures/d32/style/${k}.png`).then((t) => {
    t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
  }));
  return styleTex.get(k)!;
}
// Key: own:<piece>[@<texture set>]. Sets: d32 (as exported), d16, ... from textures/<set>/,
// or 'flat' (no texture: one mid value per material, so detail comes from geometry alone).
const texLoader = new THREE.TextureLoader();
const setTex = new Map<string, Promise<THREE.Texture>>();
function textureFromSet(set: string, name: string) {
  const k = set + '/' + name;
  if (!setTex.has(k)) setTex.set(k, texLoader.loadAsync(`/own/textures/${set}/${name}.png`).then((t) => {
    t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
  }));
  return setTex.get(k)!;
}
// Colourways (kit.json `colourways` on a piece; CONVENTIONS.md "Colourways"): a named remap of the piece's
// materials onto other ramps, applied here at load. A key is a material name (`wood.001`, that material only)
// or a bare ramp (`wood`, every material on that ramp); the exact name wins. A drawing is in its ramp's five
// colours, so it is re-inked step for step onto the new ramp (step 0 → step 0 ... step 4 → step 4): the drawing
// keeps its values and the GLB and PNGs are unchanged.
export type Colourway = { name: string; ramps: Record<string, string>; note?: string };
/** The colourway a key asks for: `!<name>` (one of the piece's own) or `!<mat>=<ramp>,...` (ad hoc). */
async function colourwayOf(name: string, cw: string): Promise<Record<string, string>> {
  if (cw.includes('=')) return Object.fromEntries(cw.split(',').filter(Boolean).map((kv) => kv.split('=') as [string, string]));
  const list: Colourway[] = (await kit()).pieces?.[name]?.colourways ?? [];
  const c = list.find((x) => x.name === cw);
  if (!c) { console.warn(`own:${name}: no colourway "${cw}" (has ${list.map((x) => x.name).join(', ') || 'none'})`); return {}; }
  return c.ramps;
}
const rampOfMat = (ramps: Record<string, string>, mat: string, ramp: string) => ramps[mat] ?? ramps[ramp];
const reinked = new Map<string, THREE.Texture>();
/** The drawing `tex` (drawn on ramp `from`) redrawn on ramp `to`, each texel at the same step. */
export function reink(tex: THREE.Texture, from: string, to: string): THREE.Texture {
  const k = `${tex.uuid}|${from}>${to}`;
  let t = reinked.get(k);
  if (t) return t;
  const pix = atlasPixels(tex);
  if (!pix) return tex;
  const src = [0, 1, 2, 3, 4].map((s) => entry(from, s).rgb.map((c) => c * 255));
  const dst = [0, 1, 2, 3, 4].map((s) => entry(to, s).rgb.map((c) => Math.round(c * 255)));
  const out = new ImageData(new Uint8ClampedArray(pix.data), pix.width, pix.height);
  const d = out.data, memo = new Map<number, number>();
  for (let i = 0; i < d.length; i += 4) {
    const key = (d[i] << 16) | (d[i + 1] << 8) | d[i + 2];
    let s = memo.get(key);
    if (s === undefined) {   // the nearest of the source ramp's steps (texels off the ramp still land on one)
      let bd = Infinity; s = 0;
      for (let j = 0; j < 5; j++) { const e = src[j], dd = (d[i] - e[0]) ** 2 + (d[i + 1] - e[1]) ** 2 + (d[i + 2] - e[2]) ** 2; if (dd < bd) { bd = dd; s = j; } }
      memo.set(key, s);
    }
    d[i] = dst[s][0]; d[i + 1] = dst[s][1]; d[i + 2] = dst[s][2];
  }
  const c = document.createElement('canvas');
  c.width = pix.width; c.height = pix.height;
  c.getContext('2d')!.putImageData(out, 0, 0);
  t = tex.clone(); t.source = new THREE.TextureSource(c); t.name = `${tex.name}@${to}`; t.needsUpdate = true;
  reinked.set(k, t);
  return t;
}

const missing = new Set<string>();
export async function ownInstance(key: string): Promise<THREE.Object3D> {
  // key: own:<piece>[@set][#style[~p=<ramp>,s=<ramp>,d=<ramp>,r=<ramp>:<drawing>]][!<colourway>] -- a colour swatch over
  // the style; a colourway (kit.json) or an ad-hoc `!<material or ramp>=<ramp>,...` last of all
  const bang = key.indexOf('!');
  const cwName = bang >= 0 ? key.slice(bang + 1) : '';
  if (bang >= 0) key = key.slice(0, bang);
  const [base, styleFull] = key.slice(4).split('#');
  const [styleName, swatchStr] = (styleFull ?? '').split('~');
  const sw = Object.fromEntries((swatchStr ?? '').split(',').filter(Boolean).map((kv) => kv.split('=')));
  const [name, set = 'd32'] = base.split('@');
  const idx = await kit();
  if (idx.pieces && !idx.pieces[name]) {
    // a piece the kit doesn't have (yet): an empty slot, so a scene or a town still draws without it
    if (!missing.has(name)) { missing.add(name); console.warn(`own:${name}: not in the kit, left out`); }
    return new THREE.Group();
  }
  const rel = idx.pieces?.[name]?.path ?? `${name}.glb`;   // export/<family>/<name>.glb, from the index
  const gltf = await load(`/own/export/${rel}?v=${Date.now() >> 12}`);
  const cw = cwName ? await colourwayOf(name, cwName) : {};
  // style: material name -> [ramp, texture]
  const styled = new Map<string, [string, THREE.Texture]>();
  const hideMats = new Set<string>();
  if (styleName) {
    const meta = await kit(); const st = meta.styles?.[styleName];
    if (!st) throw new Error('unknown style ' + styleName);
    const upper = /_u(_|$)|roof_|gable/.test(name);
    const names = new Set<string>(); gltf.scene.traverse((o: any) => { if (o.isMesh) names.add(o.material.name); });
    await Promise.all([...names].map(async (mn) => {
      if (mn === 'bone.003') {   // plaster stains (CRITIQUE §5.3): the wall's own plaster, a step darker; none on brick, boards or rubble
        let pk: [string, string] = st.plaster[upper || /_u_/.test(name) ? 'upper' : 'ground'];
        if (sw.p && /^plaster/.test(pk[1])) { const [pr, pd] = sw.p.split(':'); pk = [pr, pd ?? pk[1]]; }
        const step = /^plaster([23])$/.exec(pk[1]);
        if (!step) { hideMats.add(mn); return; }
        styled.set(mn, [pk[0], await textureStyle(`plaster${Number(step[1]) - 1}`, pk[0])]); return;
      }
      const role = meta.roles[mn]; if (!role || !st[role]) return;
      let pick: [string, string] = role === 'plaster' ? st.plaster[upper ? 'upper' : 'ground'] : st[role];
      if (role === 'plaster' && sw.p && /^plaster/.test(pick[1])) { const [pr, pd] = sw.p.split(':'); pick = [pr, pd ?? pick[1]]; }   // p=<ramp>[:<drawing>]
      if (/^shutter/.test(role) && sw.s) pick = [sw.s, pick[1]];
      if (role === 'roof' && sw.r && !/thatch/.test(pick[1])) { const [rr, rd] = sw.r.split(':'); pick = [rr, rd ?? pick[1]]; }   // r=<ramp>[:<drawing>]
      if (role === 'door' && sw.d && /^door_(plank|upper)/.test(name)) pick = [sw.d, pick[1]];   // only door leaves: lean-to boards and porch floors share the planks material
      styled.set(mn, [pick[0], await textureStyle(pick[1], pick[0])]);
    }));
  }
  const swaps = new Map<string, THREE.Texture>();
  if (set !== 'd32' && set !== 'flat') {
    const names = new Set<string>();
    gltf.scene.traverse((o: any) => { if (o.isMesh && o.material.map?.name) names.add(o.material.map.name); });
    await Promise.all([...names].map(async (n) => swaps.set(n, await textureFromSet(set, n))));
  }
  const meta = idx.pieces?.[name] ?? {};
  // a figure (families/figures) is skinned: clone its skeleton with it
  const obj = (gltf.parser?.json?.skins?.length ? SkeletonUtils.clone(gltf.scene) : gltf.scene.clone(true)) as THREE.Object3D;
  obj.traverse((o: any) => {
    if (!o.isMesh) return;
    const src = o.material as THREE.MeshStandardMaterial;
    const r = RAMP_NAME.exec(src.name ?? '');
    if (!r) { remapMesh(o, key, {}, false); return; }
    let ramp = r[1];
    let map: THREE.Texture | null = src.map ?? null;
    if (set === 'flat') map = null; else if (map && swaps.has(map.name)) map = swaps.get(map.name)!;
    if (hideMats.has(src.name)) { o.visible = false; return; }
    const sty = styled.get(src.name); if (sty) { ramp = sty[0]; map = sty[1]; }
    const to = rampOfMat(cw, src.name, r[1]);
    if (to && to !== ramp && RAMP_NAME.test(to) && to !== 'glow') { if (map) map = reink(map, ramp, to); ramp = to; }
    const mk = `own|${set}|${map?.uuid ?? 'flat'}|${ramp}`;
    let mat = texMats.get(mk);
    if (!mat) {
      const lm = litMaterial.clone() as THREE.MeshLambertMaterial;
      lm.onBeforeCompile = litMaterial.onBeforeCompile;
      lm.customProgramCacheKey = () => 'banded-lambert-own' + (src.map ? 't' : '');
      if (map) {
        const t = map; t.magFilter = THREE.NearestFilter; t.minFilter = THREE.NearestFilter; t.generateMipmaps = false; t.anisotropy = 1; t.needsUpdate = true;
        lm.map = t; lm.color.set(1, 1, 1);
      } else lm.color.setStyle(entry(ramp, set === 'flat' ? 3 : 2).hex);
      mat = lm; texMats.set(mk, mat);
    }
    const geo = o.geometry.clone();
    const n = geo.getAttribute('position').count;
    geo.setAttribute('color', new THREE.BufferAttribute(new Float32Array(n * 3).fill(1), 3));
    geo.setAttribute('aRamp', new THREE.BufferAttribute(new Float32Array(n).fill(rampId(ramp)), 1));
    o.geometry = geo; o.material = mat; o.castShadow = true; o.receiveShadow = true;
    if (src.name === 'roof') o.userData.roofTex = true;   // main.ts lays roof drawings along the ridge in world space
    ((remapLog['own'] ??= {})[ramp] = (remapLog['own'][ramp] ?? 0) + 1);
  });
  const wrap = new THREE.Group(); wrap.add(obj); wrap.userData.key = cwName ? `${key}!${cwName}` : key; wrap.userData.kind = 'own';
  if (meta.slot === 'figure') await dressFigure(obj, meta);
  return wrap;
}

export async function instance(key: string, remap: Remap = {}): Promise<THREE.Object3D> {
  if (key.startsWith('own:')) return ownInstance(key);
  const m = manifest.models[key];
  if (!m) throw new Error('unknown model ' + key);
  const gltf = await load(m.url);
  const obj = SkeletonUtils.clone(gltf.scene) as THREE.Object3D;
  const rk = key + JSON.stringify(remap);
  obj.traverse((o: any) => {
    if (o.isMesh) remapMesh(o, rk, remap, /^q/.test((m as any).pack ?? ''));
  });
  // Normalise: pack scale, and move the anchor (footprint centre, min Y) to the origin.
  const wrap = new THREE.Group();
  obj.scale.setScalar(m.scale);
  obj.position.set(-m.anchor[0], -m.anchor[1], -m.anchor[2]);
  if (m.kind === 'character') obj.position.set(0, 0, 0); // rigs are authored at the feet
  wrap.add(obj);
  wrap.userData.key = key;
  wrap.userData.kind = m.kind;
  return wrap;
}

// Figures (families/figures, docs/figures.md): a skinned body with its items hung on the socket bones, standing in its
// look's idle until an Actor plays something else. meta: the figure's kit.json entry (`clips`: its libraries, the
// look's last; `items`: the pieces it holds).
export async function dressFigure(obj: THREE.Object3D, meta: any) {
  const bones: Record<string, THREE.Object3D> = {};
  obj.traverse((o: any) => { if (o.isBone) bones[o.name] = o; });
  const idx = await kit();
  for (const it of meta.items ?? []) {
<<<<<<< HEAD
    const im = idx.pieces?.[it]; const socket = im?.socket; if (!socket || !bones[socket]) continue;
    const w = await ownInstance('own:' + it);
    if (!im.skinned) { bones[socket].add(w); continue; }
    // a skinned item (the bow, its string on socket_nock): bind its mesh to this figure's own bones, by name
    const meshes: THREE.SkinnedMesh[] = []; w.traverse((o: any) => { if (o.isSkinnedMesh) meshes.push(o); });
    for (const m of meshes) {
      const sk = new THREE.Skeleton(m.skeleton.bones.map((b) => bones[b.name] as THREE.Bone), m.skeleton.boneInverses);
      m.removeFromParent(); obj.add(m); m.bind(sk, m.bindMatrix);
    }
=======
    const socket = idx.pieces?.[it]?.socket; if (!socket || !bones[socket]) continue;
    const w = await ownInstance('own:' + it); w.userData.figureItem = it; bones[socket].add(w);
>>>>>>> origin/main
  }
  const libs: string[] = meta.clips ?? [];
  const c = await ownClip(libs, 'idle');
  if (c) { const mx = new THREE.AnimationMixer(obj); mx.clipAction(c).play(); mx.update(0); }
}
/** A figure clip by name from the first of its libraries (look first) that has it. */
export async function ownClip(libs: string[], name: string): Promise<THREE.AnimationClip | null> {
  const idx = await kit();
  for (const lib of [...libs].reverse()) {
    // a library may live in any family (the creatures' undead_anims): find it as any piece is found, by the index
    const g = await load(`/own/export/${idx.pieces?.[lib]?.path ?? `figures/${lib}.glb`}?v=${Date.now() >> 12}`);
    const a = (g.animations as THREE.AnimationClip[]).find((x) => x.name === name);
    if (a) return a;
  }
  return null;
}

// Clip library: one AnimationClip per name, bound by bone name onto any medium-rig body.
const clipCache = new Map<string, THREE.AnimationClip>();
export async function clip(name: string): Promise<{ clip: THREE.AnimationClip; timeScale: number; loop: boolean }> {
  const c = manifest.clips[name];
  if (!c) throw new Error('unknown clip ' + name);
  let ac = clipCache.get(name);
  if (!ac) {
    const g = await load(c.lib);
    for (const a of g.animations as THREE.AnimationClip[]) clipCache.set(a.name, a);
    ac = clipCache.get(name)!;
  }
  return { clip: ac, timeScale: c.timeScale ?? 1, loop: c.loop ?? true };
}
