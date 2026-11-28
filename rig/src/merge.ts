// Static merge (CRITIQUE §9): a town is ~12k small meshes, one draw call each per pass. After a scene is built,
// every static mesh of a prop is baked into world space and merged with the others that share its material,
// its cutaway group and part (a building's upper storey and roof go as a unit; its walls stay), its day/dusk
// state (`when`), its attribute layout, and its ground chunk (CHUNK units square, so frustum culling still
// works). Each vertex keeps its prop's outline id (aOid), which the id pass reads per vertex.
// Left alone: actors, cores (the cutaway darkens them), rotors and pieces that move whole (C's flocks and
// unboxed sway), the moving parts of box-split sway pieces (their trunks merge), skinned or morphing meshes,
// and anything without a desc.
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';

const CHUNK = 40;
type CutGroup = { upper: THREE.Object3D[] };
export type MergeStats = { before: number; after: number; kept: number; buckets: number };
/** moving(o): 'all' if the whole prop moves (rotor, flock, unboxed sway), 'parts' if only its motion parts do, else false. */
export function mergeStatic(scene: THREE.Scene, groups: CutGroup[], moving: (o: THREE.Object3D) => 'all' | 'parts' | false): MergeStats {
  const partOf = new Map<THREE.Object3D, string>();
  groups.forEach((G, i) => G.upper.forEach((o) => partOf.set(o, `u${i}`)));
  const buckets = new Map<string, { mat: THREE.Material; geos: THREE.BufferGeometry[]; part: string; when?: string; shadow: [boolean, boolean] }>();
  const removeWhole: THREE.Object3D[] = [], removeMesh: THREE.Mesh[] = [];
  let before = 0, kept = 0;
  const box = new THREE.Box3(), c = new THREE.Vector3();
  scene.updateMatrixWorld(true);
  for (const o of scene.children) {
    const d = o.userData.desc, mv = d ? moving(o) : 'all';
    const meshes: THREE.Mesh[] = []; o.traverse((m: any) => { if (m.isMesh) meshes.push(m); });
    before += meshes.length;
    if (!d || mv === 'all' || String(d.m).startsWith('core:')) { kept += meshes.length; continue; }
    const take = meshes.filter((m: any) => m.visible && !m.userData.motionPart && !m.isSkinnedMesh && !m.morphTargetInfluences && !Array.isArray(m.material));
    kept += meshes.length - take.length;
    if (!take.length) continue;
    const part = (partOf.get(o) ?? 's') + (d.when ? `|${d.when}` : '');
    for (const m of take) {
      const g = m.geometry.index ? m.geometry.clone() : m.geometry.clone().setIndex([...Array(m.geometry.getAttribute('position').count).keys()]);
      g.applyMatrix4(m.matrixWorld);
      if (m.matrixWorld.determinant() < 0) {   // a mirrored piece (scale x -1, e.g. B's edges): baking the matrix reverses its triangles, so turn them back
        const ix = g.index!; for (let t = 0; t < ix.count; t += 3) { const a = ix.getX(t + 1); ix.setX(t + 1, ix.getX(t + 2)); ix.setX(t + 2, a); }
      }
      const n = g.getAttribute('position').count;
      if (!g.getAttribute('uv')) g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(n * 2), 2));
      g.setAttribute('aOid', new THREE.BufferAttribute(new Float32Array(n).fill(m.userData.oid ?? 0), 1));
      for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'uv', 'color', 'aRamp', 'aOid'].includes(k)) g.deleteAttribute(k);
      box.setFromBufferAttribute(g.getAttribute('position') as THREE.BufferAttribute).getCenter(c);
      const chunk = part.startsWith('u') ? '' : `${Math.floor(c.x / CHUNK)},${Math.floor(c.z / CHUNK)}`;   // a building's upper part stays one unit for the cutaway
      const sig = Object.keys(g.attributes).sort().join(',');
      const key = `${(m.material as THREE.Material).uuid}|${part}|${chunk}|${sig}|${m.castShadow ? 1 : 0}${m.receiveShadow ? 1 : 0}`;
      let b = buckets.get(key);
      if (!b) buckets.set(key, (b = { mat: m.material as THREE.Material, geos: [], part, when: d.when, shadow: [m.castShadow, m.receiveShadow] }));
      b.geos.push(g);
    }
    if (take.length === meshes.length) removeWhole.push(o); else removeMesh.push(...take);
  }
  for (const o of removeWhole) scene.remove(o);
  for (const m of removeMesh) m.parent?.remove(m);
  const byPart = new Map<string, THREE.Mesh[]>();
  for (const b of buckets.values()) {
    const geo = mergeGeometries(b.geos, false); if (!geo) continue;
    geo.computeBoundingSphere();
    const mesh = new THREE.Mesh(geo, b.mat);
    mesh.castShadow = b.shadow[0]; mesh.receiveShadow = b.shadow[1];
    mesh.userData.merged = true; mesh.matrixAutoUpdate = false;
    if (b.when) mesh.userData.desc = { when: b.when };      // the time-of-day switch shows day or dusk windows
    scene.add(mesh);
    const gk = b.part.split('|')[0];
    (byPart.get(gk) ?? byPart.set(gk, []).get(gk)!).push(mesh);
  }
  // the cutaway now hides the merged upper parts of each group, plus any of its props that stayed whole
  const gone = new Set(removeWhole);
  groups.forEach((G, i) => { G.upper = [...G.upper.filter((o) => !gone.has(o)), ...(byPart.get(`u${i}`) ?? [])]; });
  return { before, after: kept + buckets.size, kept, buckets: buckets.size };
}
