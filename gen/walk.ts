// The walkable grid of a generated town.
// walkGrid(T, props, meta) marks every 0.5 cell of the map open or blocked and gives its ground
// height, for a hero walking the town (the demo) or anything else that needs to move on foot.
//
// Blocked: houses (their exact `cells`, plus 0.3 for the plinth), other buildings (each `house@`
// group's footprint: the landmarks), the town wall and
// fences (line pieces, by their width and a depth), water without a raised `y` (rivers, streams),
// solid free-standing props (by footprint; trees by their trunk), the map's edge.
// Open again: gate passages (line_gate), bridges (ground_bridge) and fords (ground_crossing) over water, the market hall's floor.
// Height: the upper level of a two-level town is at its `y`; its stairs (levels[].holes, the flight
// descending toward +z) ramp down to 0. A step between cells of more than 0.5 is a drop: walkers
// should treat it as blocked (see canStep).
import type { Prop } from '../families/houses/scenes';
import type { Town } from './town';
import type { V2 } from './types';

export type WalkGrid = { x0: number; z0: number; cell: number; w: number; h: number; ok: Uint8Array; y: Float32Array };
const SMALL = /^(tuft_|flowers_|pigeons|geese|chickens|cat_|dog_|leaves|puddle|snow_|goods_spill|heap_stooks|stall_cloth|stall_goods|crate_shallow|basket|pot_small|sack_open|rope_coil|oars|net_heap|leaf|crop_|furrow)/;

export function walkGrid(t: Town, props: Prop[], meta: any, cell = 0.5): WalkGrid {
  const [W, H] = t.size, x0 = -W / 2, z0 = -H / 2, w = Math.ceil(W / cell), h = Math.ceil(H / cell);
  const ok = new Uint8Array(w * h).fill(1), y = new Float32Array(w * h);
  const at = (i: number, j: number): V2 => [x0 + (i + 0.5) * cell, z0 + (j + 0.5) * cell];
  const name = (p: Prop) => (p.m.startsWith('own:') ? p.m.slice(4).split('#')[0].split('@')[0] : '');
  // fill a rotated rect (centre c, half-lengths along the piece's local x and z, turn r degrees) with v
  const rect = (c: V2, hx: number, hz: number, r: number, v: 0 | 1) => {
    const a = (r * Math.PI) / 180, ca = Math.cos(a), sa = Math.sin(a), R = Math.hypot(hx, hz);
    const i0 = Math.max(0, Math.floor((c[0] - R - x0) / cell)), i1 = Math.min(w - 1, Math.floor((c[0] + R - x0) / cell));
    const j0 = Math.max(0, Math.floor((c[1] - R - z0) / cell)), j1 = Math.min(h - 1, Math.floor((c[1] + R - z0) / cell));
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
      const [px, pz] = at(i, j), dx = px - c[0], dz = pz - c[1];
      const lx = dx * ca - dz * sa, lz = dx * sa + dz * ca;              // into the piece's frame (inverse of placeProps' turn)
      if (Math.abs(lx) <= hx && Math.abs(lz) <= hz) ok[j * w + i] = v;
    }
  };
  const disc = (c: V2, r: number) => rect(c, r, r, 0, 0);

  // water (rivers and streams; raised basin water is part of its fountain or trough)
  const inPoly = (p: V2, poly: V2[]) => { let c = false; for (let a = 0, b = poly.length - 1; a < poly.length; b = a++) { const [xa, za] = poly[a], [xb, zb] = poly[b]; if ((za > p[1]) !== (zb > p[1]) && p[0] < ((xb - xa) * (p[1] - za)) / (zb - za) + xa) c = !c; } return c; };
  for (const wr of [...(t.water ?? []), ...(t.extraWater ?? [])] as any[]) {
    if (wr.y !== undefined) continue;
    const poly: V2[] | undefined = wr.poly ?? (wr.rect ? [[wr.rect[0], wr.rect[1]], [wr.rect[2], wr.rect[1]], [wr.rect[2], wr.rect[3]], [wr.rect[0], wr.rect[3]]] : undefined);
    if (!poly) continue;
    const xs = poly.map((p) => p[0]), zs = poly.map((p) => p[1]);
    for (let j = Math.max(0, Math.floor((Math.min(...zs) - z0) / cell)); j <= Math.min(h - 1, Math.floor((Math.max(...zs) - z0) / cell)); j++)
      for (let i = Math.max(0, Math.floor((Math.min(...xs) - x0) / cell)); i <= Math.min(w - 1, Math.floor((Math.max(...xs) - x0) / cell)); i++) if (inPoly(at(i, j), poly)) ok[j * w + i] = 0;
  }

  // houses: the exact grid cells each stands on (L wings and terrace units included; a pend's passage
  // is not one of its cells, so it stays open), widened 0.3 for the plinth
  const BAY = 2.5, houseCells = new Set(t.houses.flatMap((hh) => hh.cells));
  for (const c of houseCells) {
    const cx = t.X + ((c % t.W) + 0.5) * BAY, cz = t.Z + (Math.floor(c / t.W) + 0.5) * BAY;
    rect([cx, cz], BAY / 2 + 0.3, BAY / 2 + 0.3, 0, 0);
  }
  // other buildings (landmarks: church, inn, manor, barns, the windmill...): their group's footprint
  const groups = new Map<string, Prop[]>();
  for (const p of props) if (p.g && /^house@/.test(p.g) && (p.y ?? 0) < 5) groups.set(p.g, [...(groups.get(p.g) ?? []), p]);
  for (const ps of groups.values()) {
    const xs = ps.map((p) => p.p[0]), zs = ps.map((p) => p.p[1]);
    const bx0 = Math.min(...xs), bx1 = Math.max(...xs), bz0 = Math.min(...zs), bz1 = Math.max(...zs);
    if (bx1 - bx0 < 0.5 || bz1 - bz0 < 0.5) continue;
    const i = Math.floor(((bx0 + bx1) / 2 - t.X) / BAY), j = Math.floor(((bz0 + bz1) / 2 - t.Z) / BAY);
    if (i >= 0 && j >= 0 && i < t.W && j < t.H && houseCells.has(j * t.W + i)) continue;   // a town house: its cells did it
    rect([(bx0 + bx1) / 2, (bz0 + bz1) / 2], (bx1 - bx0) / 2 + 0.15, (bz1 - bz0) / 2 + 0.15, 0, 0);
  }

  // line pieces (the town wall, fences, hedges), then the openings in them
  const gates: Prop[] = [], bridges: Prop[] = [];
  for (const p of props) {
    const n = name(p), pc = meta.pieces[n]; if (!pc) continue;
    const slot: string = pc.slot ?? '';
    if (slot === 'line_gate') { gates.push(p); continue; }
    if (slot === 'ground_bridge' || slot === 'ground_crossing') { bridges.push(p); continue; }   // bridges and fords
    if (slot.startsWith('line_')) {
      const wide = (pc.size?.[0] ?? 2.5) / 2, deep = /townwall/.test(n) ? 1.1 : /tower/.test(slot) ? 1.9 : 0.2;
      rect(p.p, slot === 'line_post' || slot === 'line_end' || slot === 'line_corner' ? Math.max(0.25, deep) : wide, slot === 'line_tower' ? 1.95 : deep, p.r ?? 0, 0);
      continue;
    }
    if (p.g && /^(house@|hall@)/.test(p.g) && !/hall_post/.test(n)) continue;   // a building's parts are its footprint
    if (slot !== 'prop_ground' && slot !== 'landmark') continue;
    if (SMALL.test(n) || (p.y ?? 0) > 0.5 + (t.levels.length ? 1.2 : 0)) continue;
    if (/^tree_(?!planter)/.test(n)) { disc(p.p, 0.45 * (typeof p.s === 'number' ? p.s : 1)); continue; }
    const fp = pc.footprint ?? pc.size ?? [0.5, 0.5], s = typeof p.s === 'number' ? p.s : 1;
    if (Math.max(fp[0], fp[1]) * s < 0.3) continue;
    rect(p.p, (fp[0] * s) / 2, (fp[1] * s) / 2, p.r ?? 0, 0);
  }
  // gate passages and bridges open again (a gatehouse passage is 2.6 wide through the wall)
  for (const g of gates) rect(g.p, /townwall/.test(name(g)) ? 1.3 : 1.2, /townwall/.test(name(g)) ? 2.6 : 0.6, g.r ?? 0, 1);
  for (const b of bridges) { const sz = meta.pieces[name(b)]?.size ?? [5, 1]; rect(b.p, sz[0] / 2 + 0.3, /road_mid|ford/.test(name(b)) ? 1.3 : 0.9, b.r ?? 0, 1); }
  // the market hall's floor between its posts
  for (const p of props) if (/^own:hall_post/.test(p.m)) disc(p.p, 0.3);

  // heights: the upper level, its stairs ramping down to the street
  for (const L of t.levels) {
    const [lx0, lz0, lx1, lz1] = L.rect;
    for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
      const [px, pz] = at(i, j);
      if (px < lx0 || px > lx1 || pz < lz0 || pz > lz1) continue;
      const hole = (L.holes ?? []).find((poly) => inPoly([px, pz], poly as V2[]));
      if (hole) { const top = Math.min(...(hole as V2[]).map((q) => q[1])), bot = Math.max(...(hole as V2[]).map((q) => q[1])); y[j * w + i] = L.y * Math.max(0, Math.min(1, (bot - pz) / (bot - top))); }
      else y[j * w + i] = L.y;
    }
  }
  // the map's edge
  for (let i = 0; i < w; i++) { ok[i] = 0; ok[(h - 1) * w + i] = 0; }
  for (let j = 0; j < h; j++) { ok[j * w] = 0; ok[j * w + w - 1] = 0; }
  return { x0, z0, cell, w, h, ok, y };
}

/** The cell index at (x, z), or -1 off the grid. */
export const cellAt = (g: WalkGrid, x: number, z: number) => { const i = Math.floor((x - g.x0) / g.cell), j = Math.floor((z - g.z0) / g.cell); return i < 0 || j < 0 || i >= g.w || j >= g.h ? -1 : j * g.w + i; };
/** Can a walker at (x, z) step to (nx, nz)? Open, and no drop of more than 0.5. The walker is a disc
 *  of radius r, tested on its leading edge (ahead and 45 degrees either side), so it can always back
 *  away from, or slide along, something it is touching. */
export function canStep(g: WalkGrid, x: number, z: number, nx: number, nz: number, r = 0.25) {
  const here = cellAt(g, x, z), y0 = here >= 0 ? g.y[here] : 0;
  const mx = nx - x, mz = nz - z, m = Math.hypot(mx, mz);
  const probes: [number, number][] = [[0, 0]];
  if (m > 1e-6) {
    const ux = mx / m, uz = mz / m, d = Math.SQRT1_2;
    probes.push([ux * r, uz * r], [(ux * d - uz * d) * r, (uz * d + ux * d) * r], [(ux * d + uz * d) * r, (uz * d - ux * d) * r]);
  }
  for (const [ox, oz] of probes) {
    const c = cellAt(g, nx + ox, nz + oz);
    if (c < 0 || !g.ok[c] || Math.abs(g.y[c] - y0) > 0.5) return false;
  }
  return true;
}
/** Ground height at (x, z). */
export const groundY = (g: WalkGrid, x: number, z: number) => { const c = cellAt(g, x, z); return c >= 0 ? g.y[c] : 0; };
