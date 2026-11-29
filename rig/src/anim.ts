// Ambient motion: wind sway and small animal loops.
// main.ts calls attachMotion() for every placed prop (after its rotor) and tickMotion() every frame.
//
// A piece moves if its kit.json entry has `sway` and/or `loop`, each one spec or a list of specs:
//   { pivot: [x, y, z], axis: [x, y, z] | 'wind', amp: degrees, freq: Hz, box?: [x0, y0, z0, x1, y1, z1], kind? }
// in the piece's glTF frame. With a `box`, only the triangles whose centre lies in it move (a flag on
// its pole, a sign under its bracket, a hen among three); without one, the whole piece does (a tree
// about its foot, a washing line about its chord). The moving part hangs under a pivot Group that
// stays a child of the prop, so the roof cutaway still hides it with its prop. Split geometry is
// cached per source geometry, so every instance shares it.
//
// kinds (default 'sway'): lean (wind: the part slides sideways on screen by whole art pixels, up to
// `amp` of them, without turning, so its texture moves rigidly and its lighting stays put: tree crowns),
// sway (wind), flutter (wind, quicker), flick (a tail: still, then a quick
// flick now and then), peck (a bird's head down and up now and then), shift (a horse's slow nod),
// hop (a pigeon hops and turns), vane (a weathervane swings to a new heading now and then),
// flock (the whole piece flies up and away, stays gone a while, and comes back), flyoff (one bird, in its
// `box`: now and then it crouches, flies off along its heading `dir` [x, z] (glTF; default +X) with its wings
// beating as a rock of `amp` degrees, stays away `away` seconds (default 6) and flies back in from behind to
// land where it stood; `freq` is how often it may go, `chance` the share of those times it does, default 0.6),
// bob (a floating thing rises up to `amp` whole art pixels, default 1, and settles back, slowly, never below
// where it rests, so a pad on the surface stays out of the water; with a `box` only that part bobs),
// pour (falling water: the part in `box` slides along `dir`, glTF, default straight down, at `speed` units a
// second by whole art pixels, and jumps back every `period` units; its marks repeat every `period` along dir,
// so the jump never shows. Every instance runs in step, so stacked sheets line up: the marks one sheet slides
// out of its foot are the ones the sheet below has slid away from its head).
//
// Pixel safety: every angle is stepped (sway to quarters of its amplitude) and only changes on an
// 8 Hz clock, so the pixel filter shows deliberate one- or two-pixel moves, never sub-pixel shimmer.
// Pieces without `sway`/`loop` return at once and cost nothing.
import * as THREE from 'three';

type Spec = { pivot?: number[]; axis?: number[] | 'wind'; amp?: number; freq?: number; box?: number[]; kind?: string; dir?: number[]; away?: number; chance?: number; speed?: number; period?: number };
type Mover = { pivot: THREE.Group; axis: THREE.Vector3; spec: Spec; kind: string; phase: number; root: THREE.Object3D; base?: THREE.Vector3; scale?: THREE.Vector3 };
const movers: Mover[] = [];
const split = new Map<string, { inside: THREE.BufferGeometry; outside: THREE.BufferGeometry } | null>();

// wind by the scene's time preset; a slow gust on top
const WIND: Record<string, number> = { day: 0.55, dusk: 0.45, night: 0.35, dawn: 0.25, rain: 1.0 };
const WIND_DIR = new THREE.Vector3(1, 0, 0.35).normalize();          // blowing toward +X, a little south
const WIND_AXIS = new THREE.Vector3(0, 1, 0).cross(WIND_DIR).normalize();   // tops lean downwind about this

/** Clear the registry (a new scene is about to load). */
export function resetMotion() { movers.length = 0; }
export const motionCount = () => movers.length;

const OFF = typeof location !== 'undefined' && new URLSearchParams(location.search).has('nomotion');   // ?nomotion: everything still
export function attachMotion(o: THREE.Object3D, piece: any, p: { p: [number, number] }) {
  if (OFF || !piece || (!piece.sway && !piece.loop)) return;
  const specs: Spec[] = [piece.sway ?? [], piece.loop ?? []].flat();
  const seed = Math.abs(Math.sin(p.p[0] * 12.9898 + p.p[1] * 78.233) * 43758.5453) % 1;
  specs.forEach((s, i) => {
    const kind = s.kind ?? 'sway';
    const pivot = new THREE.Group(); pivot.position.fromArray(s.pivot ?? [0, 0, 0]);
    if (kind === 'flock') { movers.push({ pivot, axis: new THREE.Vector3(0, 1, 0), spec: s, kind, phase: (seed + i * 0.37) % 1, root: o, base: o.position.clone(), scale: o.scale.clone() }); return; }
    if (s.box) {
      const b = new THREE.Box3(new THREE.Vector3(s.box[0], s.box[1], s.box[2]), new THREE.Vector3(s.box[3], s.box[4], s.box[5]));
      const meshes: THREE.Mesh[] = []; o.traverse((c) => { if ((c as THREE.Mesh).isMesh && !c.userData.motionPart) meshes.push(c as THREE.Mesh); });
      for (const m of meshes) {
        const key = `${m.geometry.uuid}|${s.box.join(',')}`;
        if (!split.has(key)) split.set(key, splitByBox(m.geometry, b, m.matrix));
        const sp = split.get(key); if (!sp) continue;
        m.geometry = sp.outside;
        const part = new THREE.Mesh(sp.inside, m.material); part.matrix.copy(m.matrix); part.matrix.decompose(part.position, part.quaternion, part.scale);
        part.position.sub(pivot.position); part.userData = { ...m.userData, motionPart: true }; part.castShadow = m.castShadow; part.receiveShadow = m.receiveShadow;
        pivot.add(part);
      }
      if (!pivot.children.length) return;
    } else {
      for (const ch of [...o.children]) { ch.position.sub(pivot.position); pivot.add(ch); }
    }
    o.add(pivot);
    // a 'wind' axis is the world's, turned into the piece's frame
    const axis = s.axis === 'wind' || !s.axis ? WIND_AXIS.clone().applyAxisAngle(new THREE.Vector3(0, 1, 0), -o.rotation.y) : new THREE.Vector3().fromArray(s.axis).normalize();
    movers.push({ pivot, axis, spec: s, kind, phase: (seed + i * 0.37) % 1, root: o, base: pivot.position.clone() });
  });
}

/** The triangles of geo whose centres lie in box (in the mesh's parent frame), and the rest.
 *  NB: `matrix` is the mesh's own local matrix, so this assumes every node between the prop root and
 *  the mesh is an identity transform (true for kit glTFs today: wrap > scene clone > mesh). A piece
 *  whose glTF carries node transforms would need the matrix relative to the prop root instead. */
function splitByBox(geo: THREE.BufferGeometry, box: THREE.Box3, matrix: THREE.Matrix4) {
  const g = geo.index ? geo.toNonIndexed() : geo, pos = g.getAttribute('position'), n = pos.count / 3;
  const inside: number[] = [], outside: number[] = [], v = new THREE.Vector3(), c = new THREE.Vector3();
  for (let t = 0; t < n; t++) {
    c.set(0, 0, 0); for (let k = 0; k < 3; k++) c.add(v.fromBufferAttribute(pos, t * 3 + k));
    c.multiplyScalar(1 / 3).applyMatrix4(matrix);
    (box.containsPoint(c) ? inside : outside).push(t);
  }
  if (!inside.length) return null;
  const pick = (tris: number[]) => {
    const out = new THREE.BufferGeometry();
    for (const [name, a] of Object.entries(g.attributes)) {
      const src = a as THREE.BufferAttribute, w = src.itemSize, arr = new (src.array.constructor as any)(tris.length * 3 * w);
      tris.forEach((t, i) => { for (let k = 0; k < 3 * w; k++) arr[i * 3 * w + k] = src.array[t * 3 * w + k]; });
      out.setAttribute(name, new THREE.BufferAttribute(arr, w, src.normalized));
    }
    out.computeBoundingSphere(); out.computeBoundingBox();
    return out;
  };
  return { inside: pick(inside), outside: pick(outside) };
}

const H = (x: number) => { const s = Math.sin(x * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };   // a hash in [0, 1)
const q = new THREE.Quaternion();

const inv = new THREE.Quaternion(), off = new THREE.Vector3();
/** rig: the camera rig (its `right` and `ppu`), so a lean moves by whole art pixels on screen. */
const UP = new THREE.Vector3(0, 1, 0), fly = new THREE.Vector3();
export function tickMotion(t: number, time = 'day', rig?: { right: THREE.Vector3; ppu: number; elevation?: number }) {
  if (!movers.length) return;
  const T = Math.floor(t * 8) / 8;                                    // the 8 Hz motion clock
  const w = (WIND[time] ?? 0.5) * (0.8 + 0.2 * Math.sin(T * 0.13));
  for (const m of movers) {
    const s = m.spec, amp = THREE.MathUtils.degToRad(s.amp ?? 4), f = s.freq ?? 0.4, ph = m.phase * 6.283;
    let a = 0;
    switch (m.kind) {
      case 'lean': {
        // a crown leans downwind and comes back: 0, half or the whole of amp (about one and two pixels)
        const raw = 0.5 + 0.35 * Math.sin(T * f * 6.283 + ph) + 0.15 * Math.sin(T * f * 2.3 * 6.283 + ph * 3);
        const px = Math.round(raw * w * 1.6 * (s.amp ?? 1));                 // whole pixels, mostly 0..amp
        m.pivot.position.copy(m.base!);
        if (px && rig) {                                                       // the camera's right, in the piece's frame
          off.copy(rig.right).multiplyScalar(px / rig.ppu).applyQuaternion(inv.copy(m.root.quaternion).invert()).divide(m.root.scale);
          m.pivot.position.add(off);
        }
        continue;
      }
      case 'bob': {
        // slow, in whole pixels: a world rise that shows as 0..amp art pixels at the camera's elevation
        const raw = 0.5 + 0.5 * (0.75 * Math.sin(T * f * 6.283 + ph) + 0.25 * Math.sin(T * f * 2.7 * 6.283 + ph * 2));
        const px = Math.round(raw * (s.amp ?? 1));
        m.pivot.position.copy(m.base!);
        if (px && rig) m.pivot.position.add(off.copy(UP).multiplyScalar(px / (rig.ppu * Math.cos(rig.elevation ?? 0.5585)))
          .applyQuaternion(inv.copy(m.root.quaternion).invert()).divide(m.root.scale));
        continue;
      }
      case 'pour': {
        const per = s.period ?? 0.3, d = s.dir ?? [0, -1, 0];
        let dist = (T * (s.speed ?? 1.2)) % per;
        if (rig) { const k = rig.ppu * Math.cos(rig.elevation ?? 0.5585); dist = Math.floor(dist * k) / k; }   // whole pixels on screen
        m.pivot.position.copy(m.base!).add(off.set(d[0], d[1], d[2]).normalize().multiplyScalar(dist));
        continue;
      }
      case 'flyoff': {
        // per slot: maybe crouch 0.25 s, fly out 1.5 s, away, fly in from behind 1.5 s, then sit out the slot
        const period = 1 / (s.freq ?? 0.07), away = s.away ?? 6, slot = Math.floor(T / period + m.phase), into = T - (slot - m.phase) * period;
        const goes = H(slot * 7.7 + m.phase * 13) < (s.chance ?? 0.6), d = s.dir ?? [1, 0];
        const dir = fly.set(d[0], 0, d[1]).normalize(), D = 7, Y = 3.5;
        let gone = false, u = -1, back = false;
        if (goes) {
          if (into < 0.25) u = 0;
          else if (into < 1.75) u = (into - 0.25) / 1.5;
          else if (into < 1.75 + away) gone = true;
          else if (into < 3.25 + away) { u = 1 - (into - 1.75 - away) / 1.5; back = true; }
        }
        m.pivot.position.copy(m.base!);
        m.pivot.scale.setScalar(gone ? 1e-4 : 1);                      // gone: shrunk, not `visible`, which the roof cutaway owns
        a = 0;
        if (u === 0) m.pivot.position.y += 0.04;                        // the crouch-and-spring before it goes
        else if (u > 0) {                                               // out: up first, then away; back: in from behind, down last
          m.pivot.position.addScaledVector(dir, (back ? -1 : 1) * D * u * u).addScaledVector(UP, Y * Math.sqrt(u));
          a = (Math.floor(T * 8) % 2 ? 1 : -1) * amp;                   // a wingbeat every tick of the clock
        }
        m.pivot.quaternion.copy(q.setFromAxisAngle(dir, a));
        continue;
      }
      case 'sway': case 'flutter': {
        const k = m.kind === 'flutter' ? 1.9 : 1.0;
        const raw = 0.7 * Math.sin(T * f * k * 6.283 + ph) + 0.3 * Math.sin(T * f * k * 1.7 * 6.283 + ph * 2);
        a = Math.round(raw * w * 4) / 4 * amp;                         // quarters of the amplitude
        break;
      }
      case 'flick': case 'peck': case 'shift': {
        // still most of the time; every period seconds (varied per piece) a short pattern on the 8 Hz clock
        const period = 1 / f, slot = Math.floor(T / period + m.phase), into = T - (slot - m.phase) * period;
        const pat = m.kind === 'flick' ? [1, -0.6, 0.8, 0] : m.kind === 'peck' ? [1, 1, 0, 1, 0] : [0.5, 1, 1, 1, 1, 1, 0.5, 0];
        const k = Math.floor(into * 8);
        a = H(slot + m.phase * 99) < 0.75 && k < pat.length ? pat[k] * amp : 0;
        break;
      }
      case 'vane': {
        // a new heading every few seconds, swung to in two steps
        const period = 1 / f, slot = Math.floor(T / period + m.phase);
        a = (H(slot) - 0.5) * 2 * amp;
        break;
      }
      case 'hop': {
        const period = 1 / f, slot = Math.floor(T / period + m.phase), into = T - (slot - m.phase) * period;
        const hop = H(slot * 3.1 + m.phase * 17) < 0.6;
        m.pivot.position.y = (s.pivot?.[1] ?? 0) + (hop && into < 0.125 ? 0.05 : 0);
        a = Math.floor(H(slot * 1.7 + m.phase * 5) * 4) * amp;       // each hop may land facing another way
        break;
      }
      case 'flock': {
        // gone for a while every few periods: up and away over 1.5 s, back the same way
        const period = 1 / f, slot = Math.floor(T / period + m.phase), into = T - (slot - m.phase) * period;
        const flies = H(slot * 5.3 + m.phase) < 0.5, dir = new THREE.Vector3(Math.cos(slot * 2.4), 0, Math.sin(slot * 2.4));
        const out = !flies ? 0 : into < 1.5 ? into / 1.5 : into < period - 1.5 ? 1 : (period - into) / 1.5;
        m.root.scale.copy(m.scale!).multiplyScalar(out < 1 ? 1 : 1e-4);   // gone: shrunk, not `visible`, which the roof cutaway owns
        m.root.position.copy(m.base!).addScaledVector(dir, out * 6).add(new THREE.Vector3(0, out * out * 6, 0));
        continue;
      }
    }
    m.pivot.quaternion.copy(q.setFromAxisAngle(m.axis, a));
  }
}
