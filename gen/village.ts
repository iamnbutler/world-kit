// Unwalled villages. composeVillage() returns the same Town shape as
// town.ts's composeTown(), so townScene() renders and dresses it with everyone's modules unchanged
// (decorate, furniture, greenery, folk, seasons, basin water, the walk grid).
//
// Three forms on the town's 2.5 grid:
//   green      a village green (a pond, a well, trees) ringed by a lane, houses facing it, lanes out
//   street     a street village: one earth street end to end, houses both sides
//   crossroads a hamlet where a street and a lane cross, houses in the four corners
// Each has a chapel (C's, from an `outside` slot dressTown places), a smithy and an inn (houses with
// those trades and themes), a farm among the houses (a farmhouse and C's stable), back gardens, and
// my outskirts all round with the village's own bounds in place of a wall, so the fields run up to
// the gardens.
import type { Prop } from '../families/houses/scenes';
import { BAY, rng, type V2 } from './types';
import { DISTRICTS, groundFor, houseColour, onPlot, type Town, type TownHouse } from './town';
import { house4, house2 } from '../families/houses/builders';
import { stable } from './landmarks';
import { lanePaving } from './paving';
import { wearPieces } from './wear';
import { outskirtsPieces } from './outskirts';
import { inland } from './water';

type Side = 'N' | 'E' | 'S' | 'W';
type Season = 'spring' | 'summer' | 'autumn' | 'winter';
export type VillageForm = 'green' | 'street' | 'crossroads';
const DIRS: Record<Side, V2> = { N: [0, -1], E: [1, 0], S: [0, 1], W: [-1, 0] };
const OPP: Record<Side, Side> = { N: 'S', S: 'N', E: 'W', W: 'E' };

export function composeVillage(seed: number, o: { form?: VillageForm; season?: Season } = {}): Town {
  const R = rng(seed * 31 + 7);
  const form: VillageForm = o.form ?? (['green', 'street', 'crossroads'] as const)[seed % 3];
  const W = 22, H = 18, X = -(W * BAY) / 2, Z = -(H * BAY) / 2;
  const kinds: string[] = new Array(W * H).fill('grass');
  const ix = (x: number, y: number) => (x < 0 || y < 0 || x >= W || y >= H ? -1 : y * W + x);
  const centre = (i: number): V2 => [X + ((i % W) + 0.5) * BAY, Z + (Math.floor(i / W) + 0.5) * BAY];
  const reserved = new Set<number>();          // the green, the chapel's ground: no plots
  const setK = (x: number, y: number, k: string) => { const i = ix(x, y); if (i >= 0) kinds[i] = k; };
  let HN = 0, HST = 0;
  const gates: { p: V2; out: V2 }[] = [];
  const water: Town['water'] = [];
  const props: Prop[] = [];
  const put = (m: string, p: V2, r = 0, g = 'village') => props.push({ m: `own:${m}`, p, r, g });
  let chapelAt: { rect: { x: number; y: number; w: number; h: number }; road: Side } | null = null;
  let green: { x: number; y: number; w: number; h: number } | null = null;

  // ---- the roads of each form
  if (form === 'street' || form === 'crossroads') {
    HN = form === 'street' ? 8 : 8; HST = 2;
    for (let x = 0; x < W; x++) for (let y = HN; y < HN + HST; y++) setK(x, y, 'path');
    gates.push({ p: [X, Z + (HN + 1) * BAY], out: [-1, 0] }, { p: [X + W * BAY, Z + (HN + 1) * BAY], out: [1, 0] });
    if (form === 'crossroads') {
      for (let y = 0; y < H; y++) setK(10, y, 'path');
      gates.push({ p: [X + 10.5 * BAY, Z], out: [0, -1] }, { p: [X + 10.5 * BAY, Z + H * BAY], out: [0, 1] });   // the cross lane runs on out of the village
    }
    chapelAt = { rect: { x: form === 'street' ? 8 : 2, y: 1, w: 6, h: 7 }, road: 'S' };
  } else {
    green = { x: 7, y: 6, w: 8, h: 5 };
    for (let x = green.x - 1; x <= green.x + green.w; x++) for (let y = green.y - 1; y <= green.y + green.h; y++) {
      const inside = x >= green.x && x < green.x + green.w && y >= green.y && y < green.y + green.h;
      if (inside) reserved.add(ix(x, y)); else setK(x, y, 'path');
    }
    for (let x = 0; x < green.x - 1; x++) setK(x, 8, 'path');
    for (let x = green.x + green.w + 1; x < W; x++) setK(x, 8, 'path');
    for (let y = 0; y < green.y - 1; y++) setK(13, y, 'path');
    HN = 8; HST = 1;   // C's furniture reads these as the main road's rows: the lane through the green's middle row
    gates.push({ p: [X, Z + 8.5 * BAY], out: [-1, 0] }, { p: [X + W * BAY, Z + 8.5 * BAY], out: [1, 0] });
    chapelAt = { rect: { x: 0, y: 0, w: 6, h: 7 }, road: 'S' };
  }
  if (chapelAt) for (let x = chapelAt.rect.x; x < chapelAt.rect.x + chapelAt.rect.w; x++) for (let y = chapelAt.rect.y; y < chapelAt.rect.y + chapelAt.rect.h; y++) reserved.add(ix(x, y));

  // ---- plots: along every lane, a plot 3 deep and 3 or 4 wide on each free side, facing the lane
  type Plot = { rect: { x: number; y: number; w: number; h: number }; road: Side; cells: number[]; role?: string };
  const plots: Plot[] = [];
  const taken = new Set<number>();
  const gapCells = new Set<number>();
  const freeCell = (x: number, y: number) => { const i = ix(x, y); return i >= 0 && kinds[i] === 'grass' && !reserved.has(i) && !taken.has(i) && !gapCells.has(i); };
  const tryPlot = (x0: number, y0: number, w: number, h: number, road: Side, role?: string) => {
    const cells: number[] = [];
    for (let x = x0; x < x0 + w; x++) for (let y = y0; y < y0 + h; y++) { if (!freeCell(x, y)) return false; cells.push(ix(x, y)); }
    cells.forEach((c) => taken.add(c)); plots.push({ rect: { x: x0, y: y0, w, h }, road, cells, role });
    // a garden gap round every plot (not across the road): houses stand apart, as in a village
    for (let x = x0 - 1; x <= x0 + w; x++) for (let y = y0 - 1; y <= y0 + h; y++) { const i = ix(x, y); if (i >= 0 && kinds[i] === 'grass' && !taken.has(i)) gapCells.add(i); }
    return true;
  };
  // a farm first (a big plot), then houses along the roads in a seeded order
  const roadCells = kinds.map((k, i) => (k === 'path' ? i : -1)).filter((i) => i >= 0);
  const order = roadCells.map((i) => ({ i, k: R() })).sort((a, b) => a.k - b.k).map((o2) => o2.i);
  let farmDone = false;
  for (const i of order) {
    if (plots.length >= 12) break;
    const x = i % W, y = Math.floor(i / W);
    for (const s of ['N', 'S', 'E', 'W'] as Side[]) {
      const [dx, dz] = DIRS[s];
      const wide = !farmDone ? 6 : R() < 0.5 ? 3 : 4, deep = !farmDone ? 4 : 3;
      // the plot's rect on side s of this road cell, its road side facing back at the cell
      const rect = dx === 0
        ? { x: x - Math.floor(wide / 2), y: dz < 0 ? y - deep : y + 1, w: wide, h: deep }
        : { x: dx < 0 ? x - deep : x + 1, y: y - Math.floor(wide / 2), w: deep, h: wide };
      if (tryPlot(rect.x, rect.y, rect.w, rect.h, OPP[s], !farmDone ? 'farm' : undefined)) { farmDone = true; break; }
    }
  }
  // roles: the smithy and the inn on the plots nearest the middle, the rest cottages
  const mid: V2 = [X + (W / 2) * BAY, Z + (H / 2) * BAY];
  const byMid = plots.filter((p) => !p.role).sort((a, b) => Math.hypot(...centre(a.cells[0]).map((v, k) => v - mid[k]) as [number, number]) - Math.hypot(...centre(b.cells[0]).map((v, k) => v - mid[k]) as [number, number]));
  if (byMid[0]) byMid[0].role = 'inn';
  if (byMid[1]) byMid[1].role = 'smithy';

  // ---- houses on the plots
  const houses: TownHouse[] = [];
  const styles = [...DISTRICTS.poor.styles, ...DISTRICTS.crafts.styles];
  for (const [n, pl] of plots.entries()) {
    const style = styles[Math.floor(R() * styles.length)];
    const { suffix, colour } = houseColour(style, R, 'poor');
    const along = pl.road === 'N' || pl.road === 'S' ? pl.rect.w : pl.rect.h;   // the plot's frontage in cells
    let local: Prop[];
    if (pl.role === 'inn') local = house2(0, 0, { front: ['window', 'dl', 'dr', 'window'], right: ['window', 'solid'], back: ['solid', 'window', 'solid'], left: ['solid', 'window'] },
      { front: ['window', 'window', 'window'], right: ['window', 'solid'], back: ['solid', 'window', 'solid'], left: ['window', 'solid'] }, 1.25, { vary: n % 3, style, lit: true });
    else if (pl.role === 'farm' || along >= 4) local = house4(0, 0, { front: ['window', 'dl', 'dr', 'window'], right: ['window'], back: ['solid', 'window', 'solid'], left: ['solid'] }, true, { vary: n % 3, chimney: 2.5, style, lit: true });
    else local = house4(0, 0, { front: ['window', 'dl', 'dr'], right: ['window'], back: ['solid', 'solid'], left: ['solid'] }, true, { vary: n % 3, chimney: 1.25, style, lit: true });
    local = local.map((p) => (p.m.startsWith('own:') ? { ...p, m: p.m.split('#')[0] + suffix } : p));
    // a farm's house sits at one end of its plot; the stable goes at the other
    // the house stands at the plot's road side, on exactly its own depth in cells (2, or 3 for the
    // inn), so its cells match its walls and the rest of the plot is back garden
    const depth = pl.role === 'inn' ? 3 : 2;
    let hRect = pl.role === 'farm' ? (pl.road === 'N' || pl.road === 'S' ? { ...pl.rect, w: 3 } : { ...pl.rect, h: 3 }) : { ...pl.rect };
    if (pl.road === 'N') hRect = { ...hRect, h: depth };
    else if (pl.road === 'S') hRect = { ...hRect, y: hRect.y + hRect.h - depth, h: depth };
    else if (pl.road === 'W') hRect = { ...hRect, w: depth };
    else hRect = { ...hRect, x: hRect.x + hRect.w - depth, w: depth };
    const placed = onPlot(local, hRect, pl.road, { X, Z });
    const g = `vhouse${n}`;
    const doorSlices = placed.props.filter((p) => /own:door_slice_[lr]/.test(p.m) && (p.y ?? 0) < 0.5);
    const door: V2 = doorSlices.length ? [doorSlices.reduce((a, p) => a + p.p[0], 0) / doorSlices.length, doorSlices.reduce((a, p) => a + p.p[1], 0) / doorSlices.length] : placed.centre;
    props.push(...placed.props.map((p) => ({ ...p, g: p.g ?? g })));   // the house itself (dressing reads h.props too)
    // the house's own cells are its footprint (the bounds of its wall pieces); the rest of the plot is yard
    const inFoot = (i: number) => { const x = i % W, y = Math.floor(i / W); return x >= hRect.x && x < hRect.x + hRect.w && y >= hRect.y && y < hRect.y + hRect.h; };
    const hCells = pl.cells.filter(inFoot), yCells = pl.cells.filter((i) => !inFoot(i));
    houses.push({ g, style, district: 'poor', colour, trade: pl.role === 'smithy' ? 'smith' : pl.role === 'farm' ? 'farm' : undefined, clutter: 0.7, storeys: pl.role === 'inn' ? 2 : 1, gable: false,
      road: pl.road, setback: false, theme: pl.role === 'inn' ? 'tavern' : pl.role === 'smithy' ? 'smithy' : pl.role === 'farm' ? 'farm' : 'yard', props: placed.props.map((p) => ({ ...p, g: p.g ?? g })), ext: [], door, cells: hCells.length ? hCells : pl.cells, yard: yCells } as TownHouse);
    if (pl.role === 'farm') {
      const sRect = pl.road === 'N' || pl.road === 'S' ? { ...pl.rect, x: pl.rect.x + 3, w: 3 } : { ...pl.rect, y: pl.rect.y + 3, h: 3 };
      const sc: V2 = [X + (sRect.x + sRect.w / 2) * BAY, Z + (sRect.y + sRect.h / 2) * BAY];
      props.push(...stable(sc, placed.turn, R).map((p) => ({ ...p, g: p.g ?? `${g}-stable` })));
    }
    // back garden: a bed or two in the plot's back cells (away from the road)
    const [rdx, rdz] = DIRS[pl.road];
    const back: V2 = [placed.centre[0] - rdx * (pl.rect.h * BAY / 2 - 1.2) * (rdz !== 0 ? 1 : 0) - rdx * (pl.rect.w * BAY / 2 - 1.2) * (rdx !== 0 ? 1 : 0), placed.centre[1] - rdz * (pl.rect.h * BAY / 2 - 0.9)];
    if (pl.role !== 'farm' && pl.role !== 'inn' && R() < 0.75) put(`field_bed_${'abc'[Math.floor(R() * 3)]}`, back, placed.turn, g);
  }

  // ---- the green: a pond, a well, the rest left for the greenery
  if (green) {
    const px = green.x + 2, py = green.y + 1, x0 = X + px * BAY, z0 = Z + py * BAY, x1 = x0 + 2 * BAY, z1 = z0 + 2 * BAY;
    water.push(inland({ rect: [x0, z0, x1, z1] }, 0.7));
    for (const x of [x0 + 1.25, x0 + 3.75]) { put('edge_bank_b', [x, z0], 0); put('edge_bank_a', [x, z1], 180); }
    for (const z of [z0 + 1.25, z0 + 3.75]) { put('edge_bank_a', [x0, z], 90); put('edge_bank_c', [x1, z], -90); }
    put('edge_bank_corner_out_a', [x0, z0], 90); put('edge_bank_corner_out_a', [x1, z0], 0); put('edge_bank_corner_out_a', [x1, z1], -90); put('edge_bank_corner_out_a', [x0, z1], 180);
    for (const m of ['well_base_a', 'well_frame_a', 'well_bucket_a']) put(m, [X + (green.x + 4.5) * BAY, Z + (green.y + 1.5) * BAY], 0, 'well');   // C's well set, one origin
    // the green stays open lawn: one big oak on it, a few trees along its edges, flowers in the grass
    put('tree_oak_b', [X + (green.x + 6.2) * BAY, Z + (green.y + 3.4) * BAY], R() * 360);
    for (const [ex, ez] of [[0.4, 0.4], [green.w - 0.4, 0.5], [0.5, green.h - 0.4], [green.w - 0.5, green.h - 0.5]]) if (R() < 0.75) put(R() < 0.5 ? 'tree_birch_a' : 'tree_oak_a', [X + (green.x + ex) * BAY, Z + (green.y + ez) * BAY], R() * 360);
    for (let k = 0; k < 10; k++) put(R() < 0.5 ? 'tuft_flowers_a' : 'tuft_grass_a', [X + (green.x + 0.5 + R() * (green.w - 1)) * BAY, Z + (green.y + 0.5 + R() * (green.h - 1)) * BAY], R() * 360);
  }
  if (form === 'crossroads') put('marketcross_a', [X + 12.5 * BAY, Z + (HN - 0.5) * BAY], 0);

  // ---- ground: aprons, earth lanes by the village's district, wear
  const aprons: V2[] = [], doors: { p: V2; r: number }[] = [];
  for (const h of houses) for (const p of h.props) {
    const m = /own:door_slice_([lmr])/.exec(p.m);
    if (!m || (p.y ?? 0) > 0.5) continue;
    props.push({ m: `own:apron_path_${m[1]}`, p: p.p, r: p.r });
    aprons.push(p.p); doors.push({ p: p.p, r: p.r ?? 0 });
  }
  const houseCells = new Set(plots.flatMap((p) => p.cells));
  const gr = groundFor({ W, H, X, Z, kinds, seed, houseCells, aprons });
  props.push(...gr.props);
  const district = kinds.map((k) => (k === 'path' ? (form === 'street' ? 'crafts' : 'poor') : null));
  props.push(...lanePaving({ W, H, X, Z, kinds, seed, district }, R));
  props.push(...wearPieces({ W, H, X, Z, kinds, seed, houseCells, doors }, R));

  // ---- the chapel (dressTown places C's chapel from this slot), the country round the village
  const outside: Town['outside'] = [];
  if (chapelAt) { const r = chapelAt.rect; outside.push({ kind: 'chapel', p: [X + (r.x + r.w / 2) * BAY, Z + (r.y + r.h / 2) * BAY], r: chapelAt.road === 'S' ? 0 : 180, size: [14, 16] }); }
  if (R() < 0.6) outside.push({ kind: 'windmill', p: [X + W * BAY * (R() < 0.5 ? 0.15 : 0.85), Z - 9], r: 0, size: [11, 11] });
  // the village's bounds: every cell in use, a cell round it
  const used = kinds.map((k, i) => (k !== 'grass' || taken.has(i) || reserved.has(i) ? i : -1)).filter((i) => i >= 0);
  const xs = used.map((i) => i % W), ys = used.map((i) => Math.floor(i / W));
  const bx0 = X + Math.min(...xs) * BAY, bx1 = X + (Math.max(...xs) + 1) * BAY, bz0 = Z + Math.min(...ys) * BAY, bz1 = Z + (Math.max(...ys) + 1) * BAY;
  const size: V2 = [W * BAY + 110, H * BAY + 90];
  const osk = outskirtsPieces({ X, Z, W, H, seed, season: o.season ?? 'summer', ground: [-size[0] / 2, -size[1] / 2, size[0] / 2, size[1] / 2], wall: [bx0, bz0, bx1, bz1],
    gates, landmarks: outside, river: null }, R);
  props.push(...osk.props);

  // open cells for the greenery: never the green, and only about half the cells beside plots (yards and
  // garden gaps); the rest of the village's grass stays lawn, so trees don't swallow the houses
  const nearPlot = (i: number) => { const x = i % W, y = Math.floor(i / W); return [[-1, 0], [1, 0], [0, -1], [0, 1]].some(([dx, dz]) => taken.has(ix(x + dx, y + dz))); };
  const open = kinds.map((k, i) => (k === 'grass' && !taken.has(i) && !reserved.has(i) && nearPlot(i) && R() < 0.5 ? i : -1)).filter((i) => i >= 0);
  const trodden: Town['trodden'] = { rects: [], circles: [] };
  for (const a of doors) trodden.circles.push([a.p[0], a.p[1], 1.6]);
  kinds.forEach((k, i) => { if (k === 'path') { const c = centre(i); trodden.circles.push([c[0], c[1], 1.0]); } });
  if (green) trodden.circles.push([X + (green.x + green.w / 2) * BAY, Z + (green.y + green.h / 2) * BAY, 3.0]);
  return {
    seed, W, H, X, Z, kinds: kinds as Town['kinds'], houses, props, fields: [], regions: [], roadCells: gr.roadCells, open, gaps: new Map(), focus: mid,
    districts: ['poor'], room: 0, levels: [], HN, HST, aprons, water: [...water, ...osk.water], season: o.season ?? 'summer', trodden, size, outside, extraWater: [],
    church: null, inn: null, manor: null, square: null, river: null,
    // C's greenery keeps `quiet` cells open (tufts, rarely a tree): the green's inside
    quiet: green ? [...reserved].filter((i) => { const x = i % W, y = Math.floor(i / W); return x >= green!.x && x < green!.x + green!.w && y >= green!.y && y < green!.y + green!.h; }) : [],
  } as Town;
}
