// Fields for the town generator. town.ts calls fieldPieces()
// once with the solved layout; everything placed on or round `field` cells is decided here.
//
// Now: furrow tiles turned along each field's long side, one crop per field with its stage by season, turf
// margins on every edge onto anything else, field_edge_corner_a at outer and inner turns, a rail
// fence with a gate round rectangular fields.
import type { Prop } from '../families/houses/scenes';
import { lineRun } from '../families/lines/scenes';
import { BAY, type V2 } from './types';

/** What town.ts hands over: the cell grid (2.5 cells, row-major from the north-west corner at X, Z). */
export type Layout = { W: number; H: number; X: number; Z: number; kinds: string[]; seed: number; season?: 'spring' | 'summer' | 'autumn' | 'winter'; boundary?: 'fence_rail' | 'hedge' | 'none' };
type Rand = (() => number);

const DIRS: V2[] = [[0, -1], [1, 0], [0, 1], [-1, 0]];
const deg = (r: number) => (r * 180) / Math.PI;
const OUT: Record<string, number> = { '-1,1': 0, '1,1': 90, '1,-1': 180, '-1,-1': -90 };   // field quadrant -> turn
const IN: Record<string, number> = { '1,-1': 0, '-1,-1': 90, '-1,1': 180, '1,1': -90 };    // lawn quadrant -> turn

// heap_stooks_a (vegetation): without it, autumn wheat stands ripe
const HAVE_STOOKS = true;

export function fieldPieces(L: Layout, R: Rand): Prop[] {
  const { W, H, X, Z, kinds, seed } = L, out: Prop[] = [];
  const ix = (x: number, y: number) => (x < 0 || y < 0 || x >= W || y >= H ? -1 : y * W + x);
  const centre = (i: number): V2 => [X + ((i % W) + 0.5) * BAY, Z + (Math.floor(i / W) + 0.5) * BAY];
  const put = (m: string, p: V2, r = 0) => out.push({ m: `own:${m}`, p, r });
  const seen = new Set<number>();
  let fno = 0;
  kinds.forEach((k, f) => {
    if (k !== 'field' || seen.has(f)) return;
    const comp: number[] = [], q = [f]; seen.add(f);
    while (q.length) { const i = q.pop()!; comp.push(i); const x = i % W, y = Math.floor(i / W); for (const [dx, dz] of DIRS) { const j = ix(x + dx, y + dz); if (j >= 0 && kinds[j] === 'field' && !seen.has(j)) { seen.add(j); q.push(j); } } }
    const xs = comp.map((i) => i % W), ys = comp.map((i) => Math.floor(i / W));
    const bx0 = Math.min(...xs), bx1 = Math.max(...xs) + 1, by0 = Math.min(...ys), by1 = Math.max(...ys) + 1;
    const turn = bx1 - bx0 >= by1 - by0 ? 0 : 90;
    const crop = comp.length < 2 ? null : (['wheat', 'cabbage', 'vine', 'wheat', null] as const)[Math.floor(R() * 5)];
    // by season: young crops in spring; growing or ripe in summer; at harvest in autumn (wheat cut to
    // bare stubble with stooks, if the vegetation family has them, cabbages and vines ripe); bare
    // furrows in winter (the renderer's winter snow lies on them)
    const season = L.season ?? 'summer';
    const stage = season === 'spring' ? 1 : season === 'summer' ? 2 + Math.floor(R() * 2) : 3;
    const stooks = HAVE_STOOKS && season === 'autumn' && crop === 'wheat';
    const cropNow = season === 'winter' ? null : stooks ? null : crop;
    const inF = new Set(comp);
    for (const i of comp) {
      const c = centre(i), x = i % W, y = Math.floor(i / W);
      put(`field_furrow_${R() < 0.25 ? 'b' : 'a'}`, c, turn);
      if (cropNow) put(`crop_${cropNow}_${stage}`, c, turn);
      if (stooks) {   // a row of stooks on every other ridge pair, along the rows
        const ax: V2 = turn === 0 ? [1, 0] : [0, 1], off: V2 = turn === 0 ? [0, 1] : [1, 0];
        for (const [t, o] of [[-0.8, -0.5], [0.4, 0.5]] as V2[]) put('heap_stooks_a', [c[0] + ax[0] * t + off[0] * o, c[1] + ax[1] * t + off[1] * o], R() * 360);
      }
      DIRS.forEach(([dx, dz], s) => {
        if (inF.has(ix(x + dx, y + dz))) return;
        put(`field_edge_${(i + s) % 3 === 2 ? 'b' : 'a'}`, [c[0] + dx * 1.25, c[1] + dz * 1.25], deg(Math.atan2(-dx, -dz)));
      });
    }
    // margin corners: one field cell of four round a grid point is an outer turn, three an inner one
    for (let py = by0; py <= by1; py++) for (let px = bx0; px <= bx1; px++) {
      const qq = [[-1, -1], [0, -1], [-1, 0], [0, 0]].map(([ox, oy]) => ({ i: ix(px + ox, py + oy), ox, oy }));
      const inq = qq.filter((c) => inF.has(c.i)), outq = qq.filter((c) => !inF.has(c.i));
      const quad = (c: { ox: number; oy: number }) => `${c.ox === 0 ? 1 : -1},${c.oy === 0 ? 1 : -1}`;
      if (inq.length === 1) put('field_edge_corner_a', [X + px * BAY, Z + py * BAY], OUT[quad(inq[0])]);
      if (inq.length === 3) put('field_edge_corner_a', [X + px * BAY, Z + py * BAY], IN[quad(outq[0])]);
    }
    if (L.boundary === 'none' || comp.length < 2 || (bx1 - bx0) * (by1 - by0) !== comp.length) return;   // 'none': the caller hedges
    const fx0 = X + bx0 * BAY, fx1 = X + bx1 * BAY, fz0 = Z + by0 * BAY, fz1 = Z + by1 * BAY;
    // clockwise from above (outside on the left of travel)
    // (lineRun puts the outside on the left of travel: up the west side, along the north, down the east)
    const loop: V2[] = [[fx0, fz1], [fx0, fz0], [fx1, fz0], [fx1, fz1]];
    out.push(...lineRun(L.boundary ?? 'fence_rail', loop, { closed: true, seed: seed + fno, g: `field${fno}`, gates: { 0: 'gate_fence_rail_a' }, posts: L.boundary === 'hedge' ? [] : [3, 7] }));   // hedgerows outside the town
    // the gateway: the gate is the loop's first slot (west side, southmost cell); worn earth outside
    // it, and a puddle in about half of them
    const gp: V2 = [fx0 - 1.0, fz1 - 1.25];
    put(R() < 0.5 ? 'ground_wear_dirt_a' : 'ground_wear_dirt_b', gp, 90 + (R() - 0.5) * 40);
    if (R() < 0.5) put(`path_puddle_${'abc'[Math.floor(R() * 3)]}`, [gp[0] - 0.4, gp[1] + (R() - 0.5) * 0.8], R() * 360);
    fno++;
  });
  return out;
}
