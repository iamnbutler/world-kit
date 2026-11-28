// Yard greenery for the town generator. town.ts's dressing calls
// yardGreenery() once, after the street furniture, for the open (unbuilt, non-road) cells.
//
// - the tree palette: oak (a and b), birch, lime, hawthorn, pine, by setting; saplings in house yards;
// - an orchard: 2-4 apple trees, one to a cell, on back cells by the fields (or the town's back edge);
// - by the town wall (the outermost rows): a stump or the dead tree now and then;
// - squares: one tree in a raised planter on a square cell with room (tree_planter_a);
// - bushes, rocks, heaps and tufts as before, with the full palette.
// Trees keep off cells next to a road, so lanes stay visible from the camera. Cells in `t.quiet`
// (a village green) stay open: tufts, and only now and then a tree or a bush.
import type { Prop } from '../families/houses/scenes';
import type { Town } from './town';
import { BAY, type V2 } from './types';
import { seasonal } from './furniture';

type Rand = (() => number) & { pick: <T>(xs: T[]) => T };

export function yardGreenery(t: Town, meta: any, R: Rand, free: (p: V2, r: number) => boolean, used: V2[]): Prop[] {
  const out: Prop[] = [];
  const has = (n: string) => !!meta.pieces[n];
  const season = (t as any).season ?? 'summer';
  const put = (m: string, p: V2) => {
    if (season === 'winter' && m === 'tuft_flowers_a') m = 'tuft_grass_a';
    const n = seasonal(meta, m, season);
    if (has(n)) out.push({ m: `own:${n}`, p, r: R() * 360 });
  };
  const centre = (i: number): V2 => [t.X + ((i % t.W) + 0.5) * BAY, t.Z + (Math.floor(i / t.W) + 0.5) * BAY];
  const kindAt = (x: number, y: number) => (x < 0 || y < 0 || x >= t.W || y >= t.H ? null : t.kinds[y * t.W + x]);
  const isRoad = (k: string | null) => k === 'path' || k === 'square' || k === 'trans' || k === 'street';
  const D4: V2[] = [[0, -1], [1, 0], [0, 1], [-1, 0]];
  const byRoad = (i: number) => D4.some(([dx, dz]) => isRoad(kindAt((i % t.W) + dx, Math.floor(i / t.W) + dz)));
  const byField = (i: number) => D4.some(([dx, dz]) => kindAt((i % t.W) + dx, Math.floor(i / t.W) + dz) === 'field');
  const edgeRow = (i: number) => { const y = Math.floor(i / t.W), x = i % t.W; return y === 0 || y === t.H - 1 || x === 0 || x === t.W - 1; };
  const yards = new Set(t.houses.flatMap((h) => h.yard));
  const quiet = new Set<number>((t as any).quiet ?? []);   // cells to keep open (a village green): see gen/village.ts
  const done = new Set<number>();
  let fallen = 0;   // stumps and dead trees: two at most

  // an orchard on one back cell: by the fields if possible, else on the town's edge, not by a road
  const orchardCell = [...t.open.filter((i) => byField(i) && !byRoad(i)), ...t.open.filter((i) => edgeRow(i) && !byRoad(i))][0];
  if (orchardCell !== undefined && has('tree_apple_a')) {
    // one tree to a cell (2.5 apart, a little under full size, so the crowns touch but stay apart):
    // the orchard cell and up to three open back cells round it
    const ox = orchardCell % t.W, oy = Math.floor(orchardCell / t.W);
    const ring = ([[1, 0], [0, 1], [-1, 0], [0, -1], [1, 1], [-1, 1], [1, -1], [-1, -1]] as V2[]).map(([dx, dz]) => (oy + dz) * t.W + ox + dx)
      .filter((i, k, a) => i >= 0 && i < t.W * t.H && Math.abs((i % t.W) - ox) <= 1 && t.open.includes(i) && !byRoad(i) && a.indexOf(i) === k);
    const cells = [orchardCell, ...ring].slice(0, 2 + Math.floor(R() * 3));
    const placed: V2[] = [];
    for (const i of cells) {
      const c = centre(i), p: V2 = [c[0] + (R() - 0.5) * 0.4, c[1] + (R() - 0.5) * 0.4];
      if (!free(p, 0.6)) continue;
      const n = seasonal(meta, 'tree_apple_a', season);
      out.push({ m: `own:${n}`, p, r: R() * 360, s: 0.78 + R() * 0.14 }); placed.push(p); done.add(i);
      for (let k = 0; k < 2; k++) put('tuft_grass_a', [c[0] + (R() - 0.5) * 2.2, c[1] + (R() - 0.5) * 2.2]);
    }
    used.push(...placed);
  }

  // every farm house gets an animal in its yard: hens, geese or a pig in its pen
  for (const h of t.houses) {
    if (h.trade !== 'farm') continue;
    // its yard cells first, then the open cells nearest the house
    const hc = centre(h.cells[0]);
    const near = [...h.yard.filter((i) => !isRoad(t.kinds[i])), ...t.open.filter((i) => !h.yard.includes(i)).sort((a, b) => Math.hypot(centre(a)[0] - hc[0], centre(a)[1] - hc[1]) - Math.hypot(centre(b)[0] - hc[0], centre(b)[1] - hc[1])).slice(0, 4)];
    let placed = false;
    for (const i of near) {
      for (const m of [R.pick(['pig_pen_a', 'geese_a', 'chickens_a']), 'chickens_a']) {
        const c = centre(i), p: V2 = [c[0] + (R() - 0.5) * 0.6, c[1] + (R() - 0.5) * 0.6];
        if (!free(p, m === 'pig_pen_a' ? 0.9 : 0.2)) continue;
        put(m, p); used.push(p); done.add(i); placed = true; break;
      }
      if (placed) break;
    }
  }

  // one tree in a planter on a square cell with room; a carved square (t.square) is furnished by its recipe instead
  const sq = t.square ? [] : t.kinds.map((k, i) => (k === 'square' ? i : -1)).filter((i) => i >= 0);
  for (const i of sq) {
    const c = centre(i), p: V2 = [c[0] + (R() - 0.5) * 0.4, c[1] + (R() - 0.5) * 0.4];
    if (!has('tree_planter_a') || !free(p, 1.4)) continue;
    put('tree_planter_a', p); used.push(p); break;
  }

  // the open cells
  const broad = ['tree_oak_a', 'tree_oak_b', 'tree_birch_a', 'tree_oak_a', 'tree_lime_a', 'tree_hawthorn_a'];
  for (const i of t.open) {
    if (done.has(i)) continue;
    const c = centre(i);
    const p: V2 = [c[0] + (R() - 0.5) * 1.2, c[1] + (R() - 0.5) * 1.2];
    if (!free(p, 0.8)) continue;
    const roll = R(), road = byRoad(i), wall = edgeRow(i), yard = yards.has(i);
    if (quiet.has(i)) {   // a village green: open lawn, a rare tree or bush, tufts
      if (!road && roll < 0.08) { put(R.pick(broad), p); used.push(p); } else if (roll < 0.16) put('bush_round_a', p);
      for (let k = 0; k < 2; k++) if (R() < 0.5) put(R() < 0.5 ? 'tuft_grass_a' : 'tuft_flowers_a', [c[0] + (R() - 0.5) * 2.2, c[1] + (R() - 0.5) * 2.2]);
      continue;
    }
    if (wall && roll < 0.12 && fallen < 2) { put(fallen++ ? 'tree_dead_a' : 'tree_stump_a', p); used.push(p); }
    else if (!road && roll < 0.34) {
      // the palette: birch and oak in yards, pines on the town's edge, a sapling in a house's yard
      const m = yard && R() < 0.35 ? R.pick(['tree_sapling_oak_a', 'tree_sapling_pine_a']) : wall && R() < 0.5 ? R.pick(['tree_pine_a', 'tree_pine_b', 'tree_pine_c']) : R.pick(broad);
      put(m, p); used.push(p);
    }
    else if (roll < 0.55) put(R() < 0.6 ? 'bush_round_a' : 'bush_hedge_a', p);
    else if (roll < 0.62) put('rock_a', p);
    else if (roll < 0.70) put(R.pick(['heap_logs_a', 'heap_hay_a', 'heap_sacks_a']), p);
    // tufts scattered at the cell's edges
    for (let k = 0; k < 2; k++) if (R() < 0.6) put(R() < 0.6 ? 'tuft_grass_a' : 'tuft_flowers_a', [c[0] + (R() - 0.5) * 2.2, c[1] + (R() - 0.5) * 2.2]);
  }
  return out;
}
