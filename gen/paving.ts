// Square paving for the town generator. town.ts calls
// squarePaving() once when the town has a square (the market district's 10 x 10 slot), and lays
// no tiles of its own on those cells; the street, lanes and other squares keep town.ts's tiles.
// C's squareRecipe() furnishes the square afterwards, on B's centre pieces.
//
// A centre piece in the middle of the square: ground_square_centre_large_a (10 x 10, a flagged disc
// of radius 3.0) when the square is at least 4 x 4 cells, else ground_square_centre_a (5 x 5, disc
// 2.0) when it's at least 2 x 2. Its `square_centre` decoration point is where C's recipe puts the
// fountain or well. The other cells get banded setts, turned so the bands run parallel to the
// nearest side of the square; one in six has a drain grate. A border band of flagstones runs round
// the inside of the square's edge, with corner blocks.
import type { Prop } from '../families/houses/scenes';
import { BAY, type V2 } from './types';

/** sq: centre c, size w x h (world units), its cells (row-major indices into a grid W wide from X, Z). */
export type SquareSlot = { c: V2; w: number; h: number; cells: number[] };
export function squarePaving(sq: SquareSlot, L: { W: number; X: number; Z: number; seed: number }, R: () => number): Prop[] {
  const out: Prop[] = [];
  const cx = (i: number) => i % L.W, cy = (i: number) => Math.floor(i / L.W);
  const xs = sq.cells.map(cx), ys = sq.cells.map(cy);
  const x0 = Math.min(...xs), x1 = Math.max(...xs) + 1, y0 = Math.min(...ys), y1 = Math.max(...ys) + 1;
  const w = x1 - x0, h = y1 - y0;
  const n = w >= 4 && h >= 4 ? 4 : w >= 2 && h >= 2 ? 2 : 0;          // centre block, in cells
  const bx0 = x0 + Math.floor((w - n) / 2), by0 = y0 + Math.floor((h - n) / 2);
  const inCentre = (x: number, y: number) => n > 0 && x >= bx0 && x < bx0 + n && y >= by0 && y < by0 + n;
  if (n) out.push({ m: `own:${n === 4 ? 'ground_square_centre_large_a' : 'ground_square_centre_a'}`, p: [L.X + (bx0 + n / 2) * BAY, L.Z + (by0 + n / 2) * BAY] as V2, r: 0 });
  for (const i of sq.cells) {
    const x = cx(i), y = cy(i);
    if (inCentre(x, y)) continue;
    const dNS = Math.min(y - y0, y1 - 1 - y), dEW = Math.min(x - x0, x1 - 1 - x);
    const r = dEW < dNS ? 90 : 0;                                       // bands parallel to the nearest side
    out.push({ m: `own:ground_square_setts_${R() < 1 / 6 ? 'b' : 'a'}`, p: [L.X + (x + 0.5) * BAY, L.Z + (y + 0.5) * BAY] as V2, r });
  }
  // a border band of flagstones round the whole square, inside its edge, with corner blocks
  const inSq = new Set(sq.cells);
  const at = (x: number, y: number) => (x < 0 || y < 0 ? -1 : y * L.W + x);
  for (const i of sq.cells) {
    const x = cx(i), y = cy(i), c: V2 = [L.X + (x + 0.5) * BAY, L.Z + (y + 0.5) * BAY];
    for (const [dx, dz] of [[0, -1], [1, 0], [0, 1], [-1, 0]]) {
      if (inSq.has(at(x + dx, y + dz))) continue;
      out.push({ m: 'own:ground_square_border_a', p: [c[0] + dx * 1.25, c[1] + dz * 1.25], r: (Math.atan2(-dx, -dz) * 180) / Math.PI });
    }
  }
  const OUT: Record<string, number> = { '-1,1': 0, '1,1': 90, '1,-1': 180, '-1,-1': -90 };   // square quadrant -> turn
  for (let py = y0; py <= y1; py++) for (let px = x0; px <= x1; px++) {
    const q = [[-1, -1], [0, -1], [-1, 0], [0, 0]].map(([ox, oy]) => ({ in: inSq.has(at(px + ox, py + oy)), key: `${ox === 0 ? 1 : -1},${oy === 0 ? 1 : -1}` }));
    const ins = q.filter((c) => c.in);
    if (ins.length === 1) out.push({ m: 'own:ground_square_border_corner_a', p: [L.X + px * BAY, L.Z + py * BAY], r: OUT[ins[0].key] });
  }
  return out;
}

// Lane paving (district surfaces). town.ts lays no tiles on
// 'path' cells and calls lanePaving() once, after the square paving. district: per cell, the
// DISTRICTS key of a 'path' cell (else null). noTile: cells that must stay bare (a stair is cut
// into them from the level below). The street, the square and the grass edges stay town.ts's.
/** Lanes ('path' cells) by district: straight cells get a lane tile turned along the lane, ends and
 *  junctions a plain tile of the same surface.
 *   poor: earth with cart ruts (path_track_a/b), plain earth at junctions
 *   market, crafts: earth with a run of setts and a drain (path_lane_setts_a/b), setts at junctions
 *   rich: flags with dressed edges (path_lane_flags_a), flags at junctions
 *   anything else: plain earth as before. */
export type LaneLayout = { W: number; H: number; X: number; Z: number; kinds: string[]; seed: number; district: (string | null)[]; noTile?: number[] };
export function lanePaving(L: LaneLayout, R: () => number): Prop[] {
  const out: Prop[] = [], skip = new Set(L.noTile ?? []);
  const road = (x: number, y: number) => { if (x < 0 || y < 0 || x >= L.W || y >= L.H) return false; const k = L.kinds[y * L.W + x]; return k === 'path' || k === 'street' || k === 'square' || k === 'trans' || k === 'quay'; };
  L.kinds.forEach((k, i) => {
    if (k !== 'path' || skip.has(i)) return;
    const x = i % L.W, y = Math.floor(i / L.W), p: V2 = [L.X + (x + 0.5) * BAY, L.Z + (y + 0.5) * BAY];
    const n = road(x, y - 1), e = road(x + 1, y), so = road(x, y + 1), w = road(x - 1, y);
    const ew = e && w && !n && !so, ns = n && so && !e && !w;
    const straight = ew || ns, r = ns ? 90 : 0;
    const d = L.district[i];
    const v = (opts: string) => opts[Math.floor(R() * opts.length)];
    let m: string;
    if (d === 'poor') m = straight ? `path_track_${v('ab')}` : `path_tile_${v('abc')}`;
    else if (d === 'market' || d === 'crafts') m = straight ? (R() < 0.2 ? 'path_lane_setts_b' : 'path_lane_setts_a') : `cobble_tile_${v('aab')}`;
    else if (d === 'rich') m = straight ? 'path_lane_flags_a' : 'ground_flag_tile_a';
    else m = `path_tile_${v('abacab')}`;
    out.push({ m: `own:${m}`, p, r: straight ? r : 0 });
  });
  return out;
}
