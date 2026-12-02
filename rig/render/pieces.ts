// The render page's scenes: one per kit piece, `piece:<name>`, the piece alone at the origin with its outer face
// toward the default camera, no procedural ground and no characters; and `run:` scenes for slices laid in a row.
// render.ts, look.ts, sheet.ts and slices.ts open the page headless and grab views through the rig's own pixel
// pass. It also adds two helpers: __pieceBox(), the world bounds of what's in the scene, and __showWater().
// main.ts boots the rig with these; another app (a live viewer) can import this file and boot the rig itself.
import * as THREE from 'three';
import { registerScenes, type SceneDesc } from '../src/scene';
import { DAY, DUSK } from '../src/kitscene';
import { WATER_Y } from '../src/water';

const BG = '#1a1622';
const kit = await fetch('/own/export/kit.json').then((r) => r.json());
(window as any).__kit = kit;
// A piece that stands in the sea or a pond (CONVENTIONS "Pieces in water": `in_water`, else `attach: ['water']`) is staged
// in the rig's own water, a wide sheet at -0.30 in its frame (the harbour frame), so what's under the surface is hidden
// as in the game: a reef reads as rocks out of the sea, not stone mushrooms.
const inWater = (pc: any) => !!pc && (pc.in_water ?? [pc.attach ?? []].flat().includes('water'));
(window as any).__inWater = (n: string) => inWater(kit.pieces[n]);
const SEA = 60;
const sea = (n: string) => inWater(kit.pieces[n]) ? { water: [{ rect: [-SEA, -SEA, SEA, SEA] as [number, number, number, number] }] } : {};
// `piece:<name>!<colourway>`: the piece in one of its colourways (kit.json `colourways`)
const one = (name: string, cw = '') => (): SceneDesc => ({
  name: `piece:${name}${cw ? '!' + cw : ''}`, size: [24, 24], base: 'grass', noGround: true, focus: [0, 0], time: 'day',
  times: { day: { ...DAY, bg: BG }, dusk: { ...DUSK, bg: BG } },
  regions: [], lights: [], actors: [],
  // figures (and creatures) face +Z already, toward the default camera; the kit's other pieces face -Z
  props: [{ m: `own:${name}`, p: [0, 0], r: /^figure/.test(kit.pieces[name]?.slot ?? '') || kit.pieces[name]?.facing ? 0 : 180, y: 0, ...(cw ? { c: cw } : {}) }], ...sea(name),
});
registerScenes(Object.fromEntries(Object.entries(kit.pieces as Record<string, any>).flatMap(([n, pc]) => [
  [`piece:${n}`, one(n)],
  ...((pc.colourways ?? []) as { name: string }[]).slice(1).map((c) => [`piece:${n}!${c.name}`, one(n, c.name)]),
])));
// and any ad-hoc remap, `piece:<name>!<material or ramp>=<ramp>,...`, for trying a colourway before declaring it
const adhoc = (k: string | symbol) => typeof k === 'string' ? /^piece:([a-z0-9_]+)!(.*=.*)$/.exec(k) : null;
registerScenes(new Proxy({}, { has: (_, k) => !!adhoc(k), get: (_, k) => { const m = adhoc(k); return m ? one(m[1], m[2]) : undefined; } }));

// `run:<piece>@<x>[@<turn>],…`: several pieces laid along one run, one outline group, so slices (kit 1.5,
// CONVENTIONS "Spanning pieces: slices") can be seen assembled. x is along the run in the pieces' own frame,
// which the scene turns 180° like piece:<name>; a strung run (axis [0, 0, -1]) is laid along z instead.
const runOf = (k: string | symbol) => typeof k === 'string' && k.startsWith('run:') ? k.slice(4).split(',').map((s) => s.split('@')) : null;
registerScenes(new Proxy({}, { has: (_, k) => !!runOf(k), get: (_, k) => {
  const parts = runOf(k); if (!parts) return undefined;
  return (): SceneDesc => ({
    name: String(k), size: [60, 60], base: 'grass', noGround: true, focus: [0, 0], time: 'day',
    times: { day: { ...DAY, bg: BG }, dusk: { ...DUSK, bg: BG } }, regions: [], lights: [], actors: [], ...sea(parts[0]?.[0] ?? ''),
    props: parts.map(([n, x, t]) => {
      const ax = kit.pieces[n]?.axis as number[] | undefined, along = Number(x || 0);
      const p: [number, number] = ax && ax[2] ? [0, along * ax[2] * -1] : [-along, 0];
      return { m: `own:${n}`, p, r: 180 + Number(t || 0), y: 0, g: 'run' };
    }),
  });
} }));

const isWater = (o: THREE.Object3D) => !!o.userData.water || o.children.some((c) => c.userData.water);
/** The world bounds of what the piece put in the scene. In water, only what shows: the box stops at the surface
 *  (unless the piece is wholly under it). `whole` gives the full box, under the water too; `noSmoke` leaves out
 *  chimney smoke, which rises well over a house (the gallery fits a recipe without it). */
(window as any).__pieceBox = (whole = false, noSmoke = false) => {
  const w = (window as any).__world?.(); if (!w) return null;
  const box = new THREE.Box3();
  // everything the piece put in the scene: its own object, plus parts the rig moves out of it (a rotor's turning
  // sails or wheel hang off their own pivot). Not the lights, the water, nor hidden helpers (rain).
  let wet = false;
  for (const o of w.scene.children) {
    if (isWater(o)) { wet = o.visible; continue; }
    if (o.visible && !(o as any).isLight && !o.userData.ground && !(noSmoke && o.userData.smoke)) box.expandByObject(o, true);
  }
  if (box.isEmpty()) return null;
  if (wet && !whole && box.max.y > WATER_Y) box.min.y = Math.max(box.min.y, WATER_Y);
  return { min: box.min.toArray(), max: box.max.toArray() };
};
/** Show or hide the scene's water (render.ts crops a piece in water from a frame without it). */
(window as any).__showWater = (on: boolean) => {
  for (const o of (window as any).__world?.()?.scene.children ?? []) if (isWater(o)) o.visible = on;
};
