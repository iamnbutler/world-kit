import * as THREE from 'three';
import { levelRects, topLevel, LEVEL_STEP } from './terrain';
import { makeFaces } from './levels';
import { loadManifest, instance, remapLog } from './assets';
import { band, glowMaterial, occl, split, litMaterial, snow, MRT } from './materials';
import { decorPoints } from './dress';
import { PixelPipeline, params, setPaletteVariant, smooth } from './pixel';
import { Rig } from './camera';
import { makeGround, type Region } from './ground';
import { attachMotion, tickMotion, resetMotion } from './anim';   // C's ambient motion (sway, animal loops)
import { Actor, actorParams } from './actors';
import { loadScene, sceneNames, type SceneDesc } from './scene';
import { STOREY } from '../../families/houses/builders';
import { kitIndex } from './assets';
import { mergeStatic } from './merge';
import { makeWater, waterHoles, waterTime, waterView, pieceWater, floatOn, pieceLawnCuts, lawnHoles } from './water';
type SceneName = string;
import { GLOW, GLOW_ID, rampId, entry } from './palette';

/** Regions moved by (dx, dz): a raised lawn paints the scene's regions in its own frame. */
const shiftRegions = (rs: Region[], dx: number, dz: number): Region[] => rs.map((r) => 'rect' in r ? { ...r, rect: [r.rect[0] + dx, r.rect[1] + dz, r.rect[2] + dx, r.rect[3] + dz] as [number, number, number, number] }
  : 'circle' in r ? { ...r, circle: [r.circle[0] + dx, r.circle[1] + dz, r.circle[2]] as [number, number, number] } : { ...r, line: r.line.map(([x, z]) => [x + dx, z + dz] as [number, number]) });
let haze = { on: 0, top: 0 };

const qs = new URLSearchParams(location.search);
const canvas = document.getElementById('view') as HTMLCanvasElement;
const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(1);
renderer.info.autoReset = false;
renderer.shadowMap.enabled = true;
// shadows are redrawn on demand (CRITIQUE §9): when a scene is built, the time changes or the cutaway changes a
// roof, and otherwise 8 times a second of sim time (C's sway steps at 8 Hz), not every frame
renderer.shadowMap.autoUpdate = false;
let shadowClock = 0;
const shadowsNow = () => { renderer.shadowMap.needsUpdate = true; shadowClock = 0; };
renderer.shadowMap.type = THREE.PCFShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
const pipe = new PixelPipeline(renderer);
// ?style=<name>: an exploration post stack in place of the pixel pass (rig/styles/); off unless asked for
const styler = qs.get('style') ? (await import('../styles/styles')).makeStyle(qs.get('style')!, renderer, qs) : null;
const rig = new Rig();
(window as any).__rig = rig;   // the demo reads its yaw and sets its focus

const state = {
  scene: (qs.get('scene') as SceneName) ?? 'town',
  time: ((qs.get('time') as 'day' | 'dusk') ?? '') as 'day' | 'dusk',
  lights: true,
  paused: false,
};
const fixedArt = qs.get('art')?.split('x').map(Number) as [number, number] | undefined;
// ?nochars (or chars=0): no party and no townsfolk; every actor is a person, and animals are props, so they
// stay. Captures use it by default (CRITIQUE.md: judge the world without characters).
if (qs.get('mrt') === '0') MRT.on = false;   // the old separate normal/id pass, for comparison
// Characters also stay out when there are none to load (no KAYKIT_DIR: the manifest is empty).
let NOCHARS = qs.has('nochars') || qs.get('chars') === '0';
let NOKAYKIT = false;

let world: {
  desc: SceneDesc; scene: THREE.Scene; actors: Map<string, Actor>;
  sun: THREE.DirectionalLight; hemi: THREE.HemisphereLight; points: { l: THREE.PointLight; base: number; flicker: number }[];
  flames: THREE.Object3D[];
} | null = null;
let oid = 1;

async function makeObject(m: string, remap?: any): Promise<THREE.Object3D> {
  if (m.startsWith('core:')) {
    // dark interior volume behind doors and windows of hollow modular houses
    const [w, h, d] = m.slice(5).split('x').map(Number);
    const geo = new THREE.BoxGeometry(Math.max(0.1, w), h, Math.max(0.1, d)); geo.translate(0, h / 2, 0);
    const c = new THREE.Color().setStyle('#1e1828'), n = geo.attributes.position.count;
    geo.setAttribute('color', new THREE.BufferAttribute(new Float32Array(n * 3).map((_, k) => [c.r, c.g, c.b][k % 3]), 3));
    geo.setAttribute('aRamp', new THREE.BufferAttribute(new Float32Array(n).fill(rampId('ink')), 1));
    const g = new THREE.Group(); g.add(new THREE.Mesh(geo, litMaterial)); g.userData.key = m; return g;
  }
  return instance(m, remap);
}

async function build(name: SceneName) {
  const desc = await loadScene(name);
  const scene = new THREE.Scene();
  // Procedural ground: off for scenes built on kit ground tiles (noGround), or dropped below
  // their y = 0 top faces (groundY) so the two never z-fight.
  // dressing first: it may add water (fountain and trough basins) that the ground and water below need
  const props = desc.dress ? [...desc.props, ...desc.dress(await kitIndex())] : desc.props;
  // grass marks (CRITIQUE §4.2): shade under trees and bushes and along hedges, wear at gates
  const marks = { shade: [] as [number, number, number][], wear: [] as [number, number, number][] };
  for (const p of props) {
    const m = String(p.m);
    if (/^own:tree_(?!planter)/.test(m)) marks.shade.push([p.p[0], p.p[1], 3.0]);
    else if (/^own:bush_hedge|^own:hedge_/.test(m)) marks.shade.push([p.p[0], p.p[1], 1.8]);
    else if (/^own:bush_/.test(m)) marks.shade.push([p.p[0], p.p[1], 1.4]);
    if (/^own:[a-z_]*gate[a-z_]*/.test(m) && !/townwall_(water|drawbridge)/.test(m)) marks.wear.push([p.p[0], p.p[1], 1.6]);
  }
  // the scene's own water, and each placed piece's (kit.json `water`: streams, rivers, ponds, falls)
  const water = [...(desc.water ?? []), ...pieceWater(props as any, await kitIndex())];
  const cuts = pieceLawnCuts(props as any, await kitIndex());   // cliff and hill pieces' own turf replaces the lawn there
  if (!desc.noGround) { const gm = makeGround(desc.size, desc.base, desc.regions, [...waterHoles(water), ...lawnHoles(cuts)], marks); gm.position.y = desc.groundY ?? 0; scene.add(gm); }
  if (water.length) scene.add(makeWater(water));
  // raised lawn for each upper level: its own ground plane at the level's height (the kit's
  // retaining walls hide its edges)
  // A terrain grid lays one lawn per run of cells on a level, with the scene's regions painted on it (a street on a
  // terrace), and the rig's masonry on its open drops (levels.ts). Level rects (older scenes) get a bare lawn.
  const T = desc.terrain;
  const lawns = [...(desc.levels ?? []).map((l) => ({ ...l, regions: [] as Region[] })), ...(T ? levelRects(T).map((l) => ({ ...l, holes: [] as [number, number][][], regions: desc.regions })) : [])];
  if (T) { const f = makeFaces(T, desc.groundY ?? 0); if (f) scene.add(f); }
  for (const L of lawns) {
    const [x0, z0, x1, z1] = L.rect;
    const cx = (x0 + x1) / 2, cz = (z0 + z1) / 2;
    const holes = [...(L.holes ?? []), ...waterHoles(water, L.y), ...lawnHoles(cuts, L.y)];   // a stream or a river on the level cuts its lawn
    const gm = makeGround([x1 - x0, z1 - z0], desc.base, shiftRegions(L.regions, -cx, -cz), holes.map((h) => h.map(([x, z]) => [x - cx, z - cz] as [number, number])), undefined, [cx, cz]);
    gm.position.set(cx, L.y + (desc.groundY ?? 0), cz); scene.add(gm);
  }
  haze = { on: T?.haze ?? 0, top: (T ? topLevel(T) * LEVEL_STEP : 0) + (desc.groundY ?? 0) };
  oid = 1;
  const rotors: { pivot: THREE.Group; axis: THREE.Vector3; rpm: number }[] = [];
  resetMotion();
  let aid = 200;
  // Pieces of one building share an outline id, so the pass outlines the building, not every
  // join between its pieces (at an angle, a join between coplanar pieces has a depth step).
  const groupIds = new Map<string, number>();
  const tag = (o: THREE.Object3D, actor = false, group?: string) => {
    let id: number;
    if (actor) id = aid++;
    else if (group) { if (!groupIds.has(group)) groupIds.set(group, oid++); id = groupIds.get(group)!; }
    else id = oid++;
    o.traverse((c) => (c.userData.oid = id));
  };
  // Roof drawings along the ridge in world space: a roof is built from 2.5 strips and two gable ends, each with its
// own baked window of the 8-unit drawing, so on any roof longer than 7.5 some window repeats and a cluster shows
// up twice. Here every strip and end reads the drawing at its world position along the ridge instead (the piece
// clones its geometry per instance, so the UVs are its own): one continuous drawing per roof, no repeats within 8.
const ROOF_U_OFF: Record<string, number> = { _b: 2.5, _c: 5.0 };
function ridgeUV(o: THREE.Object3D, p: { m: string; p: [number, number]; r?: number }) {
  const name = p.m.slice(4).split('#')[0];
  const off = /_end$/.test(name) ? 7.5 : ROOF_U_OFF[name.match(/_[bc]$/)?.[0] ?? ''] ?? 0;   // the offset baked into the piece (kit END_U = 7.5)
  const r = THREE.MathUtils.degToRad(p.r ?? 0), dx = Math.cos(r), dz = -Math.sin(r);   // the piece's local +X (the ridge) in world
  const alongX = Math.abs(dx) >= Math.abs(dz), sgn = Math.sign(alongX ? dx : dz) || 1, s0 = alongX ? p.p[0] : p.p[1];
  o.traverse((m: any) => {
    if (!m.isMesh || !m.userData.roofTex) return;
    const uv = m.geometry.getAttribute('uv'); if (!uv) return;
    for (let i = 0; i < uv.count; i++) uv.setX(i, (sgn * (uv.getX(i) * 8 - off) + s0) / 8);
    uv.needsUpdate = true;
  });
}
// Scenes may dress themselves from the kit metadata (decoration points, prop clusters).
  await Promise.all(props.map(async (p) => {
    const o = await makeObject(p.c && p.m.startsWith('own:') ? `${p.m}!${p.c}` : p.m, p.remap);   // c: the piece's colourway
    const pcOwn = p.m.startsWith('own:') ? (await kitIndex()).pieces[p.m.slice(4).split('#')[0].split('@')[0].split('!')[0]] : undefined;
    o.position.set(p.p[0], floatOn(p as any, pcOwn, water) ?? p.y ?? 0, p.p[1]);   // floating pieces ride up to inland water
    o.rotation.y = THREE.MathUtils.degToRad(p.r ?? 0);
    if (p.s !== undefined) Array.isArray(p.s) ? o.scale.set(...p.s) : o.scale.setScalar(p.s);
    o.userData.desc = p;
    if (/^own:roof_[a-z]+\d+_s\d+_(strip|end)/.test(p.m)) ridgeUV(o, p);
    // rotors (kit.json `rotor: {axis, centre, rpm}`, glTF frame): sails and wheels turn on the sim clock
    const rot = p.m.startsWith('own:') ? (await kitIndex()).pieces[p.m.slice(4).split('#')[0].split('@')[0]]?.rotor : undefined;
    if (rot) {
      const pivot = new THREE.Group(); pivot.position.set(rot.centre[0], rot.centre[1], rot.centre[2]);
      for (const ch of [...o.children]) { ch.position.sub(pivot.position); pivot.add(ch); }
      o.add(pivot); rotors.push({ pivot, axis: new THREE.Vector3(...rot.axis).normalize(), rpm: rot.rpm ?? 6 });
    }
    if (p.m.startsWith('own:')) attachMotion(o, (await kitIndex()).pieces[p.m.slice(4).split('#')[0].split('@')[0]], p);   // C: kit `sway` / `loop`
    { // for the static merge: a rotor or a flock or unboxed motion moves the whole prop; box-split sway moves only its parts
      const pc = p.m.startsWith('own:') ? (await kitIndex()).pieces[p.m.slice(4).split('#')[0].split('@')[0]] : undefined;
      const specs: any[] = [pc?.sway ?? [], pc?.loop ?? []].flat();
      if (pc?.rotor || specs.some((s) => !s.box || s.kind === 'flock')) o.userData.moving = 'all'; else if (specs.length) o.userData.moving = 'parts'; }
    // ground-hugging kit pieces share the procedural ground's outline id (0), so the pass draws no
    // line where they dip under it (a verge's turf, a path edge's tufts); raised ground keeps its own
    if (/^own:(cobble_tile|path_tile|ground_|edge_(cobble|path|verge)_|apron_|field_)/.test(p.m)) o.traverse((c) => (c.userData.oid = 0));
    else tag(o, false, p.g);
    scene.add(o);
  }));
  const actors = new Map<string, Actor>();
  await Promise.all((NOCHARS ? [] : desc.actors.filter((d) => !NOKAYKIT || d.model.startsWith('own:'))).map(async (d) => { const a = await new Actor(d).init(); tag(a.body, true); actors.set(d.id, a); scene.add(a.root); }));

  const sun = new THREE.DirectionalLight();
  sun.castShadow = true;
  // Shadow map fitted to the scene: small proud details (timber 0.14 off a wall) only cast a
  // readable shadow with ~100+ shadow texels per unit; the old fixed 60-unit box gave ~34.
  const half = Math.max(desc.size[0], desc.size[1]) * 0.6;
  sun.shadow.mapSize.set(4096, 4096);
  const sc = sun.shadow.camera as THREE.OrthographicCamera;
  Object.assign(sc, { left: -half, right: half, top: half, bottom: -half, near: 1, far: 140 });
  sun.shadow.bias = -0.0004;
  sun.shadow.normalBias = 0.012;
  scene.add(sun, sun.target);
  const hemi = new THREE.HemisphereLight();
  scene.add(hemi);
  const points = desc.lights.map((L) => {
    const l = new THREE.PointLight(L.color, L.intensity, L.distance, 1.6);
    l.position.set(...L.p);
    if (L.shadow) { l.castShadow = true; l.shadow.mapSize.set(512, 512); l.shadow.bias = -0.004; l.shadow.camera.near = 0.3; }
    scene.add(l);
    return { l, base: L.intensity, flicker: L.flicker ?? 0 };
  });
  const flames: THREE.Object3D[] = [];
  if (desc.extras?.includes('campfire')) {
    // NOT a kit model: the kit has no campfire flame. Three emissive cones in palette glow colours.
    const g = new THREE.Group();
    // a few tongues of flame, re-posed on an 8 Hz step (drawn-animation cadence)
    const cols = [GLOW[3], GLOW[1], GLOW[1], GLOW[0], GLOW[0], GLOW[2]];
    const tongues: [number, number, number, number][] = [[0, 0, 0.42, 1.05], [0.2, 0.1, 0.26, 0.75], [-0.2, 0.08, 0.26, 0.7], [0.08, -0.15, 0.22, 0.6], [-0.1, -0.1, 0.2, 0.55], [0, 0.02, 0.16, 0.5]];
    tongues.forEach(([x, z, r, h], i) => {
      const geo = new THREE.ConeGeometry(r, h, 4);
      geo.translate(0, h / 2, 0);
      const c = new THREE.Color().setStyle(cols[i]);
      geo.setAttribute('color', new THREE.BufferAttribute(new Float32Array(geo.attributes.position.count * 3).map((_, k) => [c.r, c.g, c.b][k % 3]), 3));
      geo.setAttribute('aRamp', new THREE.BufferAttribute(new Float32Array(geo.attributes.position.count).fill(GLOW_ID), 1));
      const m = new THREE.Mesh(geo, glowMaterial);
      m.position.set(x, 0.25, z);
      m.userData.base = [x, z, h];
      g.add(m);
    });
    tag(g);
    scene.add(g);
    flames.push(g);
  }
  // lights named by kit pieces (lit windows, lanterns): one warm point light each
  // A prop's own `pl` wins (older scenes); otherwise every world-kit piece with `lights` in kit.json
  // gets them, moved by the prop's position and turn (glTF frame, like decoration points).
  const meta = await kitIndex();
  for (const p of props) {
    if (p.pl) {
      const l = new THREE.PointLight('#ffb468', 7, 4.5, 1.6);
      l.position.set(...p.pl); scene.add(l); points.push({ l, base: 7, flicker: 0, noHalo: true } as any);
      continue;
    }
    if (!p.m.startsWith('own:') || p.when === 'day') continue;
    const lights = meta.pieces[p.m.slice(4).split('#')[0].split('@')[0]]?.lights as { at: number[]; color: string; intensity: number; distance: number }[] | undefined;
    if (!lights) continue;
    const t = THREE.MathUtils.degToRad(p.r ?? 0), c = Math.cos(t), s = Math.sin(t);
    for (const L of lights) {
      const l = new THREE.PointLight(L.color, L.intensity, L.distance, 1.6);
      l.position.set(p.p[0] + L.at[0] * c + L.at[2] * s, (p.y ?? 0) + L.at[1], p.p[1] - L.at[0] * s + L.at[2] * c);
      scene.add(l); points.push({ l, base: L.intensity, flicker: 0, noHalo: true } as any);
    }
  }
  // winter snow (materials.ts) and chimney smoke: a column of puffs at every `smoke` decoration point
  snow.amount.value = desc.season === 'winter' ? 1 : 0;
  // the trodden mask: where feet and wheels have worn the snow away, soft at the edges (4 px per unit)
  snow.hasMask.value = 0;
  if (desc.trodden && desc.season === 'winter') {
    const res = 4, [SW, SD] = desc.size, w = Math.ceil(SW * res), h = Math.ceil(SD * res), data = new Uint8Array(w * h * 4);
    const put = (px: number, pz: number, v: number) => { const i = (pz * w + px) * 4; if (v * 255 > data[i]) data[i] = v * 255; };
    const toPx = (x: number) => Math.floor((x + SW / 2) * res), toPz = (z: number) => Math.floor((z + SD / 2) * res);
    const soft = 0.6;
    for (const [x0, z0, x1, z1] of desc.trodden.rects) for (let pz = Math.max(0, toPz(z0 - soft)); pz < Math.min(h, toPz(z1 + soft)); pz++) for (let px = Math.max(0, toPx(x0 - soft)); px < Math.min(w, toPx(x1 + soft)); px++) {
      const x = px / res - SW / 2, z = pz / res - SD / 2, d = Math.max(x0 - x, x - x1, z0 - z, z - z1);
      put(px, pz, d <= 0 ? 1 : Math.max(0, 1 - d / soft));
    }
    for (const [cx, cz, r] of desc.trodden.circles) for (let pz = Math.max(0, toPz(cz - r - soft)); pz < Math.min(h, toPz(cz + r + soft)); pz++) for (let px = Math.max(0, toPx(cx - r - soft)); px < Math.min(w, toPx(cx + r + soft)); px++) {
      const d = Math.hypot(px / res - SW / 2 - cx, pz / res - SD / 2 - cz) - r;
      put(px, pz, d <= 0 ? 1 : Math.max(0, 1 - d / soft));
    }
    const tex = new THREE.DataTexture(data, w, h); tex.magFilter = THREE.LinearFilter; tex.needsUpdate = true;
    snow.mask.value = tex; snow.maskRect.value.set(-SW / 2, -SD / 2, SW, SD); snow.hasMask.value = 1;
  }
  smoke.length = 0;
  for (const d of decorPoints(props, await kitIndex())) if (d.name === 'smoke') {
    // CRITIQUE §7.3: small, light and few. Each puff is at most ~4 px across at the game camera (0.11 units at 34 px
    // per unit), bone step 3, three to a stack (it was 0.34 x up to 1.6, step 2, five to a stack: they read as debris)
    for (let k = 0; k < 3; k++) {
      const geo = new THREE.BoxGeometry(0.11, 0.11, 0.11), n = geo.getAttribute('position').count;
      const c = new THREE.Color().setStyle(entry('bone', 3).hex);
      geo.setAttribute('color', new THREE.BufferAttribute(new Float32Array(n * 3).map((_, i) => [c.r, c.g, c.b][i % 3]), 3));
      geo.setAttribute('aRamp', new THREE.BufferAttribute(new Float32Array(n).fill(rampId('bone')), 1));
      const m = new THREE.Mesh(geo, litMaterial); m.userData.oid = 0; m.userData.smoke = true;
      scene.add(m); smoke.push({ m, base: new THREE.Vector3(d.x, d.y, d.z), phase: k / 3 + (Math.abs(d.x * 3.1 + d.z * 1.7) % 1) * 0.2 });
    }
  }
  // roof cutaway: every building group's upper parts (roof, upper storey, chimneys, dormers, and loose
  // roof clutter over its footprint), and a box round the whole group for the occlusion test. Which parts
  // come away is the kit's `layer` (CONVENTIONS, Metadata): a placed prop's own `layer` (an upper storey's
  // window, an attachment at a roof point), else its piece's in kit.json. `upper`, `roof` and `crown` are cut;
  // `ground` and `whole` stay. Pieces from outside the kit (core: interiors) still go by height.
  cut.groups = [];
  {
    const kitPieces = (await kitIndex()).pieces ?? {};
    const layerOf = (d: any): string | undefined => { const m = String(d?.m ?? '');
      return d?.layer ?? (m.startsWith('own:') ? kitPieces[m.slice(4).split(/[#@~]/)[0]]?.layer : undefined); };
    const CUT = new Set(['upper', 'roof', 'crown']);
    const byG = new Map<string, THREE.Object3D[]>();
    for (const o of scene.children) { const g = o.userData.desc?.g as string | undefined; if (g && !/^(town-wall|terrace|field|lanes)/.test(g)) (byG.get(g) ?? byG.set(g, []).get(g)!).push(o); }
    for (const [, objs] of byG) {
      const box = new THREE.Box3(); for (const o of objs) box.expandByObject(o);
      if (box.max.y < 3.0) continue;                         // low things (fences, yards) never hide the party
      const upper = objs.filter((o) => { const d = o.userData.desc, L = layerOf(d); return L ? CUT.has(L) : (d?.y ?? 0) >= STOREY.ground - 0.1; });
      const cores = objs.filter((o) => (o.userData.desc?.m ?? '').startsWith('core:') && (o.userData.desc?.y ?? 0) < 1);
      cut.groups.push({ box, upper, cores, on: false, since: 0 });
    }
    // tall pieces with no building group (a church tower, a tree) are their own groups, cut whole
    for (const o of scene.children) { const d = o.userData.desc; if (!d || d.g || !String(d.m).startsWith('own:')) continue;
      const box = new THREE.Box3().setFromObject(o); if (box.max.y - box.min.y > 4.5) cut.groups.push({ box, upper: [o], cores: [], on: false, since: 0 }); }
    // loose pieces over a group's footprint go with its roof by their layer: decorate() tags each attachment
    // from its decoration point (moss, patches, ridge birds, weathervanes, dovecotes, bird boxes under the eave:
    // roof; window boxes upstairs: upper). Untagged loose pieces go by height above the group's floor.
    for (const o of scene.children) { const d = o.userData.desc; if (!d || d.g) continue;
      const c = cut.groups.find((G) => d.p[0] > G.box.min.x && d.p[0] < G.box.max.x && d.p[1] > G.box.min.z && d.p[1] < G.box.max.z);
      if (!c) continue;
      // a placement's own layer is final; a piece's kit layer is only its default, so a loose `ground` piece set
      // high (a window box upstairs from a hand-written scene) still goes by height
      const L = layerOf(d);
      if (d.layer ? CUT.has(d.layer) : (L && CUT.has(L)) || (d.y ?? 0) - c.box.min.y >= STOREY.ground + 0.3) c.upper.push(o); }
  }
  // CRITIQUE §9: merge the static props (?merge=0 turns it off, for comparison)
  if (qs.get('merge') !== '0') (window as any).__merge = mergeStatic(scene, cut.groups, (o) => o.userData.moving ?? false);
  // the colour pass writes each object's outline id (MRT): unmerged meshes set it just before they draw
  // (a per-object uniform doesn't work: three only re-uploads a non-ShaderMaterial's uniforms when the material
  // changes, so consecutive objects sharing one kept a stale id). Every unmerged mesh gets its own aOid attribute
  // instead, its geometry cloned first if other meshes share it (characters).
  { const seen = new Set<THREE.BufferGeometry>();
    scene.traverse((m: any) => {
      if (!m.isMesh || m.userData.merged || m.isInstancedMesh || m.geometry.getAttribute('aOid')) return;
      if (seen.has(m.geometry)) m.geometry = m.geometry.clone();
      seen.add(m.geometry);
      m.geometry.setAttribute('aOid', new THREE.BufferAttribute(new Float32Array(m.geometry.getAttribute('position').count).fill(m.userData.oid ?? 0), 1));
    }); }
  world = { desc, scene, actors, sun, hemi, points, flames }; shadowsNow();
  worldRotors = rotors;
  rig.focus.set(desc.focus[0], 0, desc.focus[1]);
  if (desc.camera) { rig.setYaw(THREE.MathUtils.degToRad(desc.camera.yaw)); rig.elevation = THREE.MathUtils.degToRad(desc.camera.elevation); rig.ppu = desc.camera.ppu; rig.setArt(layout.artW, layout.artH); }
  else { rig.elevation = THREE.MathUtils.degToRad(32); rig.ppu = 34; rig.setArt(layout.artW, layout.artH); }
  if (!state.time) state.time = desc.time;
  applyTime();
  (window as any).__remapLog = remapLog;
  (window as any).__world = () => world;
  (window as any).__cut = () => cut;   // the roof cutaway's groups (captures and checks: which parts each building cuts)
}

function applyTime() {
  shadowsNow();
  if (!world) return;
  for (const a of world.actors.values()) a.root.visible = !a.d.when || a.d.when.includes(state.time);   // C's townsfolk show by time of day
  const t = (world.desc.times as any)[state.time] ?? world.desc.times.day;
  const f = new THREE.Vector3(world.desc.focus[0], 0, world.desc.focus[1]);
  world.sun.color.setStyle(t.sun.color);
  world.sun.intensity = t.sun.intensity;
  world.sun.position.copy(f).addScaledVector(new THREE.Vector3(...t.sun.dir).normalize(), 60);
  world.sun.target.position.copy(f);
  world.hemi.color.setStyle(t.sky);
  world.hemi.groundColor.setStyle(t.ground);
  world.hemi.intensity = t.hemi;
  world.scene.background = new THREE.Color().setStyle(t.bg);
  // Time of day is a smooth tint over one palette (the dusk palette swap is kept as an option).
  setPaletteVariant(params.duskPalette && state.time === 'dusk' ? 'dusk' : 'day');
  const tint = (t as any).tint ?? (state.time === 'dusk' ? [0.74, 0.62, 0.86] : [1, 1, 1]);
  smooth.uTint.value.set(...(tint as [number, number, number]));
  const on = state.lights && (t.lights || world.desc.extras?.includes('campfire'));
  // weather: rain streaks and wet surfaces; mist (distance fog) at dawn and in rain
  snow.wet.value = state.time === 'rain' ? 1 : 0;
  rain.visible = state.time === 'rain';
  if (rain.parent !== world.scene) world.scene.add(rain);
  const camD = rig.cam.position.distanceTo(rig.focus);
  world.scene.fog = null;   // three.js fog fights the palette pass (speckle on the setts): mist is a post pass (pixel.ts)
  const mist = state.time === 'dawn' ? { a: 0.45, c: '#d8c8cc' } : state.time === 'rain' ? { a: 0.4, c: '#9aa2b4' } : null;
  smooth.uMist.value = mist ? mist.a : 0;
  // the scene's height haze (terrain.ts): cool by day, violet at dusk, so lower levels sit back in both
  smooth.uHaze.value = haze.on; smooth.uHazeTop.value = haze.top;
  { const c = new THREE.Color(state.time === 'dusk' ? '#2a2846' : '#a8b4c8'); smooth.uHazeCol.value.set(c.r, c.g, c.b); }
  if (mist) { const c = new THREE.Color(mist.c); smooth.uMistCol.value.set(c.r, c.g, c.b); smooth.uMistNear.value = camD - 6; smooth.uMistFar.value = camD + 40; }
  for (const p of world.points) { p.l.visible = !!on; if (!p.flicker) p.l.intensity = p.base * (state.time === 'night' ? 1.9 : 1); }   // pools of light do the work at night
  for (const f of world.flames) f.visible = !!on;
  // kit pieces with a day or dusk state (window_grid_a / window_grid_lit_a) follow the lights
  for (const o of world.scene.children) { const w = o.userData.desc?.when; if (w) o.visible = w === 'dusk' ? !!on : !on; }
  styler?.applyTime(world, state.time);
}

// ---------- layout ----------
const layout = { x: 0, y: 0, w: 0, h: 0, artW: 0, artH: 0, scale: 1 };
let forcedScale = 0;
function resize() {
  const W = innerWidth, H = innerHeight;
  canvas.width = W; canvas.height = H;
  // a forced scale under 1 (the gallery viewer zoomed out on a whole recipe) draws on device pixels, so an art pixel
  // is still at least one real pixel: 0.5 on a 2x screen. Layout stays in CSS pixels; three scales the viewport.
  renderer.setPixelRatio(forcedScale && forcedScale < 1 ? devicePixelRatio : 1);
  renderer.setSize(W, H, false);
  let s: number, aw: number, ah: number;
  if (forcedScale) { s = forcedScale; aw = Math.floor(W / s); ah = Math.floor(H / s); }   // __api.set({ scale }): the gallery viewer's zoom
  else if (fixedArt) { [aw, ah] = fixedArt; s = Math.max(1, Math.floor(Math.min(W / aw, H / ah))); }
  else { s = Math.max(1, Math.round(H / 480)); aw = Math.floor(W / s); ah = Math.floor(H / s); }
  Object.assign(layout, { scale: s, artW: aw, artH: ah, w: aw * s, h: ah * s, x: Math.floor((W - aw * s) / 2), y: Math.floor((H - ah * s) / 2) });
  pipe.resize(aw, ah);
  rig.setArt(aw, ah);
}
addEventListener('resize', resize);

// ---------- frame ----------
let simTime = 0;
const frameMs: number[] = [], rafMs: number[] = [];
let lastRaf = performance.now();
let worldRotors: { pivot: THREE.Group; axis: THREE.Vector3; rpm: number }[] = [];
const smoke: { m: THREE.Mesh; base: THREE.Vector3; phase: number }[] = [];
// roof cutaway state: per building group, its box, its upper parts, whether it is cut and since when
const cut = { on: true, groups: [] as { box: THREE.Box3; upper: THREE.Object3D[]; cores: THREE.Object3D[]; on: boolean; since: number }[], next: 0 };
const cutRay = new THREE.Ray();
function updateCutaway() {
  if (!world) return;
  const fwd = new THREE.Vector3(); rig.cam.getWorldDirection(fwd);
  const hit = new Set<number>();
  // the party only (townsfolk, desc.folk, never cut roofs), and only a member the camera is looking at: the game
  // view follows the party, so its focus is on them; an overview or a free-camera capture looks elsewhere and
  // cuts nothing
  const watched = (a: Actor) => Math.hypot(a.root.position.x - rig.focus.x, a.root.position.z - rig.focus.z) < 8;
  if (cut.on) for (const a of world.actors.values()) if (!a.d.folk && a.root.visible && watched(a)) for (const hy of [0.4, 1.4, 2.2]) {
    const p = a.root.position.clone(); p.y += hy;
    cutRay.set(p, fwd.clone().negate());                     // from the party member toward the camera
    cut.groups.forEach((G, i) => { if (!G.box.containsPoint(p) && cutRay.intersectsBox(G.box)) hit.add(i); });
  }
  cut.groups.forEach((G, i) => {
    const want = hit.has(i);
    if (want && !G.on) { G.on = true; G.since = simTime; shadowsNow(); }
    else if (!want && G.on && simTime - G.since > 0.6) { G.on = false; shadowsNow(); }     // a short hold: no flicker at edges
    else if (want) G.since = simTime;
    const t = (world!.desc.times as any)[state.time] ?? world!.desc.times.day, lightsOn = !!(state.lights && (t.lights || world!.desc.extras?.includes('campfire')));
    for (const o of G.upper) { const w = o.userData.desc?.when; o.visible = !G.on && (w ? (w === 'dusk' ? lightsOn : !lightsOn) : true); }
    for (const c of G.cores) {   // the dark interior becomes a floor, darker still, so the room reads as open and in shadow
      c.scale.y = G.on ? 0.03 : 1;
      c.traverse((m: any) => { if (!m.isMesh) return; const col = m.geometry.getAttribute('color'); if (!col) return;
        m.userData.baseCol ??= Float32Array.from(col.array);
        if (G.on) (col.array as Float32Array).fill(0.012); else (col.array as Float32Array).set(m.userData.baseCol);
        col.needsUpdate = true; });
    }
  });
}
// rain: 900 thin streaks in a 44 x 44 box round the focus, falling 16 units a second
const RAIN_N = 900;
const rain = (() => {
  const geo = new THREE.BoxGeometry(0.035, 0.7, 0.035), n = geo.getAttribute('position').count, c = new THREE.Color('#b8c4dc');
  geo.setAttribute('color', new THREE.BufferAttribute(new Float32Array(n * 3).map((_, i) => [c.r, c.g, c.b][i % 3]), 3));
  geo.setAttribute('aRamp', new THREE.BufferAttribute(new Float32Array(n).fill(rampId('blue')), 1));
  const m = new THREE.InstancedMesh(geo, litMaterial, RAIN_N); m.userData.oid = 0; m.frustumCulled = false; m.visible = false;
  const seeds = Array.from({ length: RAIN_N }, (_, i) => [(Math.sin(i * 12.99) * 43758.5) % 1, (Math.sin(i * 78.23) * 12345.6) % 1, (Math.sin(i * 4.17) * 9876.5) % 1].map((v) => Math.abs(v)));
  m.userData.seeds = seeds;
  return m;
})();
const rainM = new THREE.Matrix4(), rainQ = new THREE.Quaternion().setFromEuler(new THREE.Euler(0, 0, 0.12));
function tick(dt: number) {
  if ((shadowClock += dt) >= 0.125) shadowsNow();
  if (!world) return;
  simTime += dt;
  waterTime.value = simTime;   // ripples (water.ts) on the sim clock
  waterView.value.set(Math.sin(rig.yaw), Math.cos(rig.yaw));   // toward the camera: which bank of inland water is the far one
  for (const r of worldRotors) r.pivot.quaternion.setFromAxisAngle(r.axis, (simTime * r.rpm / 60) * Math.PI * 2);
  tickMotion(simTime, state.time, rig);
  if (rain.visible) {
    const sd = rain.userData.seeds as number[][], f = rig.focus;
    for (let i = 0; i < RAIN_N; i++) {
      const [a, b, c] = sd[i], y = 14 - ((simTime * 16 + c * 14) % 14);
      rainM.compose(new THREE.Vector3(f.x - 22 + a * 44 + (14 - y) * 0.12, y, f.z - 22 + b * 44), rainQ, new THREE.Vector3(1, 1, 1));
      rain.setMatrixAt(i, rainM);
    }
    rain.instanceMatrix.needsUpdate = true;
  }
  if (simTime >= cut.next) { updateCutaway(); cut.next = simTime + 0.15; }
  for (const p of smoke) {   // puffs rise 2.4 over 4 s, drift with a light wind, swell then shrink away
    const f = (simTime / 4 + p.phase) % 1;
    p.m.position.set(p.base.x + f * 0.8 + Math.sin((simTime + p.phase * 9) * 1.3) * 0.08, p.base.y + f * 2.4, p.base.z - f * 0.3);
    const sc = Math.max(0.01, Math.sin(Math.PI * Math.min(1, f * 1.3)) * (0.75 + f * 0.25)); p.m.scale.setScalar(sc);   // peaks at 1.0: ~4 px
  }
  const pan: Set<string> = (window as any).__walk ? new Set() : keys;   // walk mode (the demo): the keys move the hero, not the camera
  const sp = 8 * dt;
  const v = new THREE.Vector3();
  if (pan.has('w') || pan.has('arrowup')) v.z -= sp;
  if (pan.has('s') || pan.has('arrowdown')) v.z += sp;
  if (pan.has('a') || pan.has('arrowleft')) v.x -= sp;
  if (pan.has('d') || pan.has('arrowright')) v.x += sp;
  v.applyAxisAngle(new THREE.Vector3(0, 1, 0), rig.yaw);
  rig.focus.add(v);
  if (rig.mode === 'free') {
    if (pan.has('q')) rig.yaw -= 1.6 * dt;
    if (pan.has('e')) rig.yaw += 1.6 * dt;
    rig.yawTarget = rig.yaw;
  }
  scripted?.(dt);
  rig.update(dt);
  (window as any).__onTick?.(dt);   // the demo's hook: walks the hero, follows it with the camera
  if (!state.paused) for (const a of world.actors.values()) if (a.root.visible) a.update(dt, world.actors);   // hidden townsfolk cost nothing
  const snap = (p: THREE.Vector3) => (params.pixel && rig.snap ? rig.snapPoint(p) : p);
  for (const a of world.actors.values()) a.present(rig.yaw, snap);
  // occlusion cut-out targets: each actor's chest, in art pixels (gl_FragCoord: origin bottom-left)
  let k = 0;
  const v4 = occl.pos.value;
  rig.cam.updateMatrixWorld();
  for (const a of world.actors.values()) {
    if (k >= 8) break;
    if (a.d.folk || !a.root.visible) continue;   // the party only: townsfolk get no see-through hole
    const p = a.root.position.clone().add(a.body.position).add(new THREE.Vector3(0, 1.1, 0));
    const vz = -p.clone().applyMatrix4(rig.cam.matrixWorldInverse).z;
    const s = p.project(rig.cam);
    v4[k++].set(Math.round((s.x + 1) / 2 * layout.artW), Math.round((s.y + 1) / 2 * layout.artH), vz, 46);
  }
  for (; k < 8; k++) v4[k].set(-1e4, -1e4, 0, 0);
  // halos around visible point lights (art-pixel coords, origin bottom-left like vUv)
  let h = 0;
  for (const p of world.points) {
    if (h >= 8) break;
    if (!p.l.visible || (p as any).noHalo) continue;   // window lights glow through their glass, not a halo
    const s = p.l.position.clone().project(rig.cam);
    const big = p.base > 30;
    smooth.uHalo.value[h].set((s.x + 1) / 2 * layout.artW, (s.y + 1) / 2 * layout.artH, big ? 34 : 12, (big ? 0.22 : 0.3) * (p.l.intensity / p.base));
    smooth.uHaloCol.value[h++].copy(new THREE.Vector3(p.l.color.r, p.l.color.g, p.l.color.b));
  }
  for (; h < 8; h++) smooth.uHalo.value[h].set(0, 0, 0, 0);
  // flicker on a stepped 8 Hz clock so lit bands do not crawl every frame
  const fstep = Math.floor(simTime * 8);
  for (const p of world.points) if (p.flicker) { const n = Math.sin(fstep * 12.9898) * 43758.5453; p.l.intensity = p.base * (1 - p.flicker + p.flicker * 2 * (n - Math.floor(n))); }
  const rnd = (k: number) => { const n = Math.sin(k * 78.233 + fstep * 12.9898) * 43758.5453; return n - Math.floor(n); };
  for (const f of world.flames) f.children.forEach((t, i) => {
    const [x, z] = t.userData.base;
    t.scale.set(0.8 + 0.4 * rnd(i), 0.6 + 0.8 * rnd(i + 10), 0.8 + 0.4 * rnd(i + 20));
    t.rotation.set((rnd(i + 30) - 0.5) * 0.5, rnd(i + 40) * 3, (rnd(i + 50) - 0.5) * 0.5);
    t.position.set(x + (rnd(i + 60) - 0.5) * 0.12, 0.25, z + (rnd(i + 70) - 0.5) * 0.12);
  });
}
function draw() {
  if (!world) return;
  const t0 = performance.now();
  renderer.info.reset();
  if (styler) {
    band.enabled.value = styler.band ? 1 : 0;
    split.value = 0;
    styler.render(world.scene, rig.cam, layout);
  } else if (params.pixel) {
    band.enabled.value = params.band ? 1 : 0;
    split.value = 1;
    pipe.render(world.scene, rig.cam, layout);
  } else {
    band.enabled.value = 0;
    split.value = 0;
    // raw 3D: same camera, full canvas resolution, no banding, no post
    renderer.setRenderTarget(null);
    renderer.setClearColor(0x0d0b12, 1);
    renderer.clear();
    renderer.setViewport(layout.x, layout.y, layout.w, layout.h);
    renderer.render(world.scene, rig.cam);
    renderer.setViewport(0, 0, canvas.width, canvas.height);
  }
  frameMs.push(performance.now() - t0);
  if (frameMs.length > 120) frameMs.shift();
}
let manual = qs.has('manual');
let scripted: ((dt: number) => void) | null = null;
function loop(now: number) {
  const dt = Math.min(0.05, (now - lastRaf) / 1000);
  rafMs.push(now - lastRaf);
  if (rafMs.length > 120) rafMs.shift();
  lastRaf = now;
  if (!manual) { tick(dt); draw(); }
  if (Math.floor(now / 250) !== Math.floor((now - dt * 1000) / 250)) updateStats();
  requestAnimationFrame(loop);
}

// ---------- input ----------
const keys = new Set<string>();
addEventListener('keydown', (e) => {
  const k = e.key.toLowerCase();
  keys.add(k);
  if (rig.mode === 'step' && (k === 'q' || k === 'e') && !e.repeat) rig.rotate(k === 'q' ? -1 : 1);
  if (k === 'p') toggle('pixel');
  if (k === 'h') ui.classList.toggle('hidden');
});
addEventListener('keyup', (e) => keys.delete(e.key.toLowerCase()));
let drag: number | null = null;
canvas.addEventListener('pointerdown', (e) => {
  drag = e.clientX;
});
addEventListener('pointerup', () => (drag = null));

addEventListener('pointermove', (e) => {
  if (drag === null) return;
  const dx = e.clientX - drag;
  if (rig.mode === 'free') { rig.yaw += dx * 0.006; rig.yawTarget = rig.yaw; drag = e.clientX; }
  else if (Math.abs(dx) > 60) { rig.rotate(dx > 0 ? 1 : -1); drag = e.clientX; }
});

// ---------- UI ----------
const ui = document.getElementById('ui')!;
if (qs.has('noui')) ui.classList.add('hidden');
type Toggle = { label: string; get: () => boolean | string; set: () => void | Promise<void> };
const toggles: Record<string, Toggle> = {
  scene: { label: 'scene', get: () => state.scene, set: async () => { { const ks = await sceneNames(); state.scene = ks[(ks.indexOf(state.scene) + 1) % ks.length]; } (state as any).time = ''; await build(state.scene); } },
  time: { label: 'time', get: () => state.time, set: () => { const ks = Object.keys(world?.desc.times ?? { day: 1, dusk: 1 }) as any[]; state.time = ks[(ks.indexOf(state.time) + 1) % ks.length]; applyTime(); } },
  lights: { label: 'lamps/fire', get: () => state.lights, set: () => { state.lights = !state.lights; applyTime(); } },
  pixel: { label: 'pixel pass (P)', get: () => params.pixel, set: () => { params.pixel = !params.pixel; } },
  rot: { label: 'rotation', get: () => rig.mode, set: () => { rig.mode = rig.mode === 'step' ? 'free' : 'step'; if (rig.mode === 'step') rig.setYaw(Math.round(rig.yaw / rig.step) * rig.step); } },
  outline: { label: 'outlines', get: () => params.outline, set: () => { params.outline = !params.outline; } },
  inner: { label: 'inner lines', get: () => params.inner, set: () => { params.inner = !params.inner; } },
  quant: { label: 'palette', get: () => params.quantize, set: () => { params.quantize = !params.quantize; } },
  occl: { label: 'see-through', get: () => !!occl.on.value, set: () => { occl.on.value = occl.on.value ? 0 : 1; } },
  snap: { label: 'pixel snap', get: () => rig.snap, set: () => { rig.snap = !rig.snap; } },
  facing: { label: 'facing', get: () => (actorParams.facingSteps ? actorParams.facingSteps + '-dir' : 'free'), set: () => { actorParams.facingSteps = actorParams.facingSteps ? 0 : 8; } },
  anim: { label: 'anim', get: () => (actorParams.animFps ? actorParams.animFps + 'fps' : 'smooth'), set: () => { actorParams.animFps = actorParams.animFps ? 0 : 12; } },
  paused: { label: 'actors paused', get: () => state.paused, set: () => { state.paused = !state.paused; } },
};
function toggle(k: string) { Promise.resolve(toggles[k].set()).then(renderUI); }
function renderUI() {
  ui.innerHTML = `<div class="row"><b>world-kit rig</b> · Q/E rotate · WASD pan · drag · H hide</div>` +
    Object.entries(toggles).map(([k, t]) => { const v = t.get(); return `<button data-k="${k}" class="${v === true ? 'on' : ''}">${t.label}${typeof v === 'string' ? ': ' + v : ''}</button>`; }).join('') +
    `<div id="stats"></div>`;
  ui.querySelectorAll('button').forEach((b) => b.addEventListener('click', () => toggle((b as HTMLElement).dataset.k!)));
}
function updateStats() {
  const el = document.getElementById('stats');
  if (!el) return;
  const avg = (a: number[]) => a.reduce((s, x) => s + x, 0) / Math.max(1, a.length);
  el.textContent = `art ${layout.artW}×${layout.artH} ×${layout.scale}  ppu ${rig.ppu}\ncpu ${avg(frameMs).toFixed(2)} ms  frame ${avg(rafMs).toFixed(1)} ms  calls ${renderer.info.render.calls}\nyaw ${THREE.MathUtils.radToDeg(rig.yaw).toFixed(0)}°`;
}

// ---------- test hooks (capture + critique) ----------
const api = {
  ready: false,
  layout,
  async set(s: Record<string, any>) {
    if (s.scene && s.scene !== state.scene) { state.scene = s.scene; state.time = s.time ?? ''; await build(state.scene); }
    if (s.time) { state.time = s.time; applyTime(); }
    if (s.hemiScale !== undefined && world) { const k = state.time as 'day' | 'dusk'; world.desc.times[k] = { ...world.desc.times[k], hemi: world.desc.times[k].hemi * s.hemiScale, sun: { ...world.desc.times[k].sun, intensity: world.desc.times[k].sun.intensity * (s.sunScale ?? 1) } }; applyTime(); }
    if (s.sunDir && world) { world.desc.times[state.time as 'day' | 'dusk'] = { ...world.desc.times[state.time as 'day' | 'dusk'], sun: { ...world.desc.times[state.time as 'day' | 'dusk'].sun, dir: s.sunDir } }; applyTime(); }
    if (s.lights !== undefined) { state.lights = s.lights; applyTime(); }
    for (const k of ['band', 'pixel', 'outline', 'inner', 'quantize', 'cleanup', 'depthThresh', 'normalThresh', 'outlineInk', 'innerInk'] as const) if (s[k] !== undefined) (params as any)[k] = s[k];
    if (s.mode) rig.mode = s.mode;
    if (s.yaw !== undefined) rig.setYaw(THREE.MathUtils.degToRad(s.yaw));
    if (s.elevation !== undefined) rig.elevation = THREE.MathUtils.degToRad(s.elevation);
    if (s.scale !== undefined) { forcedScale = s.scale; resize(); }
    if (s.ppu !== undefined) { rig.ppu = s.ppu; rig.setArt(layout.artW, layout.artH); }
    if (s.focus) rig.focus.set(s.focus[0], s.focusY ?? 0, s.focus[1]);
    if (s.snap !== undefined) rig.snap = s.snap;
    if (s.facingSteps !== undefined) actorParams.facingSteps = s.facingSteps;
    if (s.animFps !== undefined) actorParams.animFps = s.animFps;
    if (s.paused !== undefined) state.paused = s.paused;
    if (s.bands) band.levels.value = s.bands;
    if (s.floor !== undefined) band.floor.value = s.floor;
    if (s.manual !== undefined) manual = s.manual;
    if (s.isolate !== undefined) isolate(s.isolate);
    if (s.shadows !== undefined && world) world.sun.castShadow = !!s.shadows;
    if (s.hideGround !== undefined) world?.scene.traverse((o) => { if (o.userData.ground) o.visible = !s.hideGround; });
    if (s.occlusion !== undefined) occl.on.value = s.occlusion ? 1 : 0;
    if (s.cutaway !== undefined) { cut.on = !!s.cutaway; if (!cut.on) for (const G of cut.groups) { G.on = false; for (const o of G.upper) o.visible = true; for (const c of G.cores) c.scale.y = 1; } }
    if (s.party && world) { let i = 0; for (const a of world.actors.values()) { a.root.position.set(s.party[0] + i * 0.8, 0, s.party[1] + (i % 2) * 0.4); i++; } }
    renderUI();
  },
  rotate(dir: number) { rig.rotate(dir); },
  project(x: number, y: number, z: number) { const p = new THREE.Vector3(x, y, z).project(rig.cam); return { x: (p.x + 1) / 2 * layout.artW, y: (1 - p.y) / 2 * layout.artH }; },
  get focus() { return [rig.focus.x, rig.focus.z]; },
  get yawDeg() { return THREE.MathUtils.radToDeg(rig.yaw); },
  /** Frame time: n full frames (sim + render + post), each forced to finish on the GPU. */
  /** Per-pass timing of n frames (each pass finished on the GPU): median ms at each mark, and the tick (sim) before it. */
  profile(n = 60) {
    const marks: Record<string, number[]> = {}; const ticks: number[] = [];
    for (let i = 0; i < n; i++) {
      const t0 = performance.now(); tick(1 / 60); ticks.push(performance.now() - t0);
      pipe.prof = []; draw(); for (const [k, v] of pipe.prof) (marks[k] ??= []).push(v); pipe.prof = null;
    }
    const med = (a: number[]) => a.slice().sort((x, y) => x - y)[a.length >> 1];
    return { tick: med(ticks), marks: Object.fromEntries(Object.entries(marks).map(([k, v]) => [k, +med(v).toFixed(2)])), shadowAuto: renderer.shadowMap.autoUpdate };
  },
  bench(n = 120) {
    const gl = renderer.getContext(); const px = new Uint8Array(4); const out: number[] = [];
    // count a whole frame (colour, normal/id and post passes), not just the last render call
    renderer.info.autoReset = false; let calls = 0, tris = 0;
    for (let i = 0; i < n; i++) { renderer.info.reset(); const t0 = performance.now(); tick(1 / 60); draw(); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); out.push(performance.now() - t0); calls = renderer.info.render.calls; tris = renderer.info.render.triangles; }
    renderer.info.autoReset = true;
    out.sort((a, b) => a - b);
    let objects = 0; world?.scene.traverse((o: any) => { if (o.isMesh) objects++; });
    return { median: out[n >> 1], p95: out[Math.floor(n * 0.95)], calls, tris, meshes: objects };
  },
  script(fn: string | null) { scripted = fn ? new Function('dt', 'rig', 'THREE', fn).bind(null) as any : null; if (fn) { const f = scripted!; scripted = (dt) => (f as any)(dt, rig, THREE); } },
  advance(dt: number, n = 1) { for (let i = 0; i < n; i++) { tick(dt); } draw(); },
  grab(): string { // art-res RGBA, base64
    const buf = styler ? styler.read() : pipe.read();
    let s = '';
    for (let i = 0; i < buf.length; i += 0x8000) s += String.fromCharCode(...buf.subarray(i, i + 0x8000));
    return btoa(s);
  },
  info() {
    return { layout, yaw: THREE.MathUtils.radToDeg(rig.yaw), calls: renderer.info.render.calls, tris: renderer.info.render.triangles, frameMs: frameMs.slice(), rafMs: rafMs.slice(), actors: world ? [...world.actors.values()].map((a) => ({ id: a.d.id, bones: (a.body.userData.bones as string[]).filter((b) => /hand|slot/.test(b)) })) : [] };
  },
  async pose(id: string, clip: string, frac: number) { const a = world?.actors.get(id); if (!a) return; await a.pose(clip === 'attack' ? a.attackClip() : clip, frac); },
  unfreeze() { world?.actors.forEach((a) => (a.frozen = false)); },
  debugActor(id: string) { const a = world?.actors.get(id); const out: any[] = []; a?.body.traverse((o: any) => { if (o.isMesh) out.push({ name: o.name, type: o.material.type, side: o.material.side, transparent: o.material.transparent, opacity: o.material.opacity, glow: o.userData.glow, visible: o.visible, skinned: !!o.isSkinnedMesh, tris: (o.geometry.index ? o.geometry.index.count : o.geometry.attributes.position.count) / 3 }); }); return out; },
  actorWorld(id: string) { const a = world?.actors.get(id); return a ? { x: a.root.position.x, z: a.root.position.z } : null; },
  actorScreen(id: string) {
    const a = world?.actors.get(id); if (!a) return null;
    const p = a.root.position.clone().project(rig.cam);
    const top = a.root.position.clone().add(new THREE.Vector3(0, 2.5, 0)).project(rig.cam);
    return { x: (p.x + 1) / 2 * layout.artW, y: (1 - p.y) / 2 * layout.artH, topY: (1 - top.y) / 2 * layout.artH };
  },
};
// Show only one object (by actor id or prop model key) on an empty ground — for asset critique.
function isolate(key: string | null) {
  if (!world) return;
  world.scene.traverse((o) => {
    if (o === world!.scene || !o.parent || o.parent !== world!.scene) return;
    if ((o as any).isLight || o.userData.ground) return;
    if (key === null) { o.visible = true; return; }
    const isActor = [...world!.actors.entries()].find(([, a]) => a.root === o);
    o.visible = isActor ? isActor[0] === key : o.userData.key === key;
  });
}
(window as any).__api = api;

(async () => {
  if (!Object.keys((await loadManifest()).models ?? {}).length) NOKAYKIT = true;   // world-kit's own figures still load
  resize();
  await build(state.scene);
  renderUI();
  // warm: compile shaders
  tick(0.016); draw();
  api.ready = true;
  requestAnimationFrame(loop);
})();
