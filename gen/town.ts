// The town generator on world-kit.
//
// A seed in, a scene out, with no hand placement:
// 1. Layout: the WFC block (wfc.ts) lays out lanes, a square, plots and fields on 2.5 cells.
// 2. Houses: rectangles over the grass cells, each facing a road, 1 cell clear of the next house.
//    Each gets a style, a storey count, eaves-on or gable-end to the road, sometimes a setback
//    behind a front yard, and extensions by rule: porch, lean-to, gable or ridge chimney,
//    dormers, an external stair.
// 3. Ground: kit tiles on every road cell (cobble square, path lanes, the transition between),
//    grass edges where a road meets lawn, doorstep aprons, a path through each front yard.
// 4. Lines: the town wall with its gate on the entry lane, a rail fence round each field,
//    a low wall or hedge along front yards.
// 5. Dressing (needs the kit index, so it runs in the scene's dress hook): the attachments
//    family's decorate() on every house, prop clusters by the house's theme, sets (stall, well,
//    cart) in open cells, and trees, bushes and rocks in yards.
// gaps() lists the places the generator wanted a piece the kit doesn't have.
import type { Prop } from '../families/houses/scenes';
import { house4, house2, houseL, houseLMirror, houseRow, placeProps, STYLE_GEOM, wallTop, STOREY, upperSegs, cornerFront } from '../families/houses/builders';
import { dressStreet, placeSet } from '../rig/src/dress';
import { decorate } from '../families/attachments/scenes';
import { lineRun } from '../families/lines/scenes';
import { genWall } from './lines';
import { solveBlock } from './wfc';
import { fieldPieces } from './fields';
import { streetFurniture, squareRecipe, squareArea, dropPoorPosts } from './furniture';
import { yardGreenery } from './greenery';
import { windmill, chapel, barn, stable, marketHall, church, coachingInn, manor, watermill } from './landmarks';
import { waterPieces, type WaterRegion } from './water';
import { squarePaving, lanePaving } from './paving';
import { wearPieces } from './wear';
import { edgeFor } from './edges';
import { outskirtsPieces } from './outskirts';
import { clearStreetFront } from './streetfront';
import { streetRib } from './streetrib';
import { rng, BAY, type V2 } from './types';

export type Side = 'N' | 'E' | 'S' | 'W';
const DIRS: Record<Side, [number, number]> = { N: [0, -1], E: [1, 0], S: [0, 1], W: [-1, 0] };
type Kind = 'path' | 'square' | 'trans' | 'field' | 'grass' | 'street' | 'river' | 'quay' | 'landmark';
export type TownHouse = {
  g: string; style: string; district: string; colour: { p: string; s: string; d: string; r?: string }; trade?: string; clutter: number; storeys: number; gable: boolean; road: Side; setback: boolean;
  cells: number[]; yard: number[]; theme: string; props: Prop[]; ext: string[]; door: V2;
};
export type Town = {
  seed: number; W: number; H: number; X: number; Z: number; kinds: Kind[];
  houses: TownHouse[]; props: Prop[]; fields: number[]; regions: { mat: 'dirt'; rect: [number, number, number, number]; jitter: number }[];
  roadCells: V2[]; open: number[]; gaps: Map<string, number>; focus: V2; districts: string[]; room: number; levels: { rect: [number, number, number, number]; y: number; holes?: V2[][] }[]; HN: number; HST: number; aprons: V2[]; water: WaterRegion[];
  season: Season; trodden: { rects: [number, number, number, number][]; circles: [number, number, number][] }; size: V2; outside: { kind: string; p: V2; r: number; size: [number, number] }[]; extraWater: { poly: V2[] }[]; church: { c: V2 } | null; inn: { c: V2 } | null; manor: { c: V2 } | null; square: { c: V2; w: number; h: number; cells: number[]; hall?: boolean } | null; river: { cols: number[]; x: number; quay?: 'west' | 'east' } | null;
};

const STYLES = Object.keys(STYLE_GEOM);
// Districts along the street: each shifts the style pool, how
// many houses get a second storey, shop fronts, the yard theme and trade, clutter, lean-tos and hips.
type District = { say: string; roofs: string[]; styles: string[]; two: number; shop: number; themes: string[]; trades?: string[]; clutter: number; lean: number; hip: number };
export const DISTRICTS: Record<string, District> = {
  market: { roofs: ['clay:tiles', 'terra:tiles', 'clay:tiles_dark'], say: 'Two-storey brick and oak fronts with shops, stalls and cellar barrels round a square: the busy middle.', styles: ['brick_tar', 'oak_limewash', 'redtile_ochre'], two: 0.85, shop: 0.95, themes: ['market', 'market', 'cellar'], clutter: 1.0, lean: 0.25, hip: 0.5 },
  crafts: { roofs: ['wood:shingle', 'stone:shingle', 'clay:tiles'], say: 'Boarded and timber workshops with lean-tos, yards full of a trade (smith, carpenter, wheelwright).', styles: ['boarded_shingle', 'oak_limewash', 'redtile_ochre', 'brick_tar'], two: 0.4, shop: 0.4, themes: ['yard'], trades: ['smith', 'carpenter', 'wheelwright'], clutter: 1.0, lean: 0.7, hip: 0.6 },
  rich: { roofs: ['steel:slate', 'stone:slate', 'clay:tiles_dark'], say: 'Stone and slate or fine oak, tall and hipped, tidy plinths with little clutter.', styles: ['stone_slate', 'stone_slate', 'oak_limewash', 'brick_tar'], two: 0.9, shop: 0.3, themes: ['cellar', 'yard'], clutter: 0.35, lean: 0.1, hip: 1.6 },
  poor: { roofs: ['wood:shingle', 'clay:tiles'], say: 'Thatched and boarded cottages, one storey, lean-tos and farm clutter piled by the walls.', styles: ['thatch_pink', 'thatch_pink', 'boarded_shingle', 'thatch_pink', 'redtile_ochre'], two: 0.1, shop: 0.2, themes: ['yard'], trades: ['farm'], clutter: 1.3, lean: 0.75, hip: 0.4 },
};
const deg = (r: number) => (r * 180) / Math.PI;

/** o.w: cells along the street (default 14); o.room: lawn cells between the blocks and the town wall (default 1). */
export type Season = 'spring' | 'summer' | 'autumn' | 'winter';
export function composeTown(seed: number, o: { w?: number; room?: number; river?: boolean; districts?: string[]; levels?: boolean; season?: Season; moat?: boolean; density?: number; layout?: boolean; street?: number; square?: [number, number] } = {}): Town {
  // two WFC blocks either side of a cobbled main street, running east-west. The street is a room (visibility.md
  // rule 3): 7 cells (17.5) wide, so a two-storey near row (it hides about 12 behind it under the 32° camera)
  // still leaves 5-6 of street in view from either side. ?street=4 is the old 10-wide street.
  const dens0 = Math.max(0, Math.min(1, o.density ?? 1));   // ?density= (default 1: dense, 0: the loose towns before kit 1.2)
  const HST = Math.max(2, Math.round(o.street ?? 7));
  const W = o.w ?? Math.round(18 + 4 * dens0) + (HST >= 6 ? 2 : 0), M = o.room ?? 1, HN = o.river ? 8 : 7, HS = o.river ? 6 : 5, H = HN + HST + HS;   // a river runs longer inside the walls
  const X = -(W * BAY) / 2, Z = -(HN + HST / 2) * BAY;
  const R = rng(seed);
  const gaps = new Map<string, number>();
  const gap = (k: string) => gaps.set(k, (gaps.get(k) ?? 0) + 1);
  // density (?density=, 0 = the old loose town, 1 = dense): graded like the heights. The core takes
  // continuous rows with no front yards, the middle a mix, the edges and the poor and farm districts
  // keep detached houses with yards. Up to 9 + 9 * density dwellings. At density 0 every draw below
  // is the old one.
  const dens = dens0;
  const WEIGHTS = { path_straight: 2.4, path_corner: 0.5, path_end: 0.12, path_tee: 0.35, path_cross: 0.1, plot: 14, field: 1.2, field_edge: 0.25, square: 1.2, square_edge: 0.12, path_to_square: 0.5 };
  const DW = dens ? { ...WEIGHTS, field: WEIGHTS.field * (1 - 0.6 * dens), path_end: WEIGHTS.path_end * (1 - 0.7 * dens), plot: WEIGHTS.plot * (1 + 0.4 * dens) } : WEIGHTS, MR = 0.34 - 0.06 * dens;
  const north = solveBlock({ x: X, z: Z, w: W, h: HN, seed, entry: { side: 'S', at: 2 + Math.floor(R() * (W - 4)) }, maxRoad: MR, weights: DW });
  const south = solveBlock({ x: X, z: Z + (HN + HST) * BAY, w: W, h: HS, seed: seed + 1000, entry: { side: 'N', at: 2 + Math.floor(R() * (W - 4)) }, maxRoad: MR, weights: { ...DW, field: (dens ? DW.field : WEIGHTS.field) * (2.0 / 1.2) } });
  const kindOf = (n: string | undefined): Kind => n === undefined ? 'grass' : n === 'path_to_square' ? 'trans' : n.startsWith('path') ? 'path' : n.startsWith('square') ? 'square' : n.startsWith('field') ? 'field' : 'grass';
  const kinds: Kind[] = [];
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++)
    kinds.push(y < HN ? kindOf(north.cells[y * W + x]?.tile.name) : y < HN + HST ? 'street' : kindOf(south.cells[(y - HN - HST) * W + x]?.tile.name));
  // a lane cell that opens onto the street or a square becomes the cobble-to-path transition
  const ix0 = (x: number, y: number) => (x < 0 || y < 0 || x >= W || y >= H ? -1 : y * W + x);
  // districts: the street split into three runs west to east, from a seeded order
  const dOrder = o.districts?.length === 3 ? o.districts : [['poor', 'market', 'rich'], ['crafts', 'market', 'rich'], ['poor', 'crafts', 'market'], ['rich', 'market', 'crafts'], ['market', 'crafts', 'poor']][Math.floor(R() * 5)];
  const districtAt = (x: number) => dOrder[Math.min(2, Math.max(0, Math.floor(((x - X) / (W * BAY)) * 3)))];
  // slots for other modules' features:
  // - a square on the street in the market district's run, north side: 10 x 5 cells (25 x 12.5), so with the
  //   street in front it's a room 25 x 30 (visibility.md rule 3: at least 1.6 x the near ridge + 12 a side);
  //   ?street=4 keeps the old 4 x 4. C's squareRecipe() furnishes it (dressing)
  // - with o.river, a band 2 cells wide crossing the whole town (and the street) at a district
  //   boundary, kept clear of houses for B's gen/water.ts: the river and its bridge
  // two levels: the back half of the north block (rows 0..U-1, and the lawn strip up to the wall)
  // stands 1.20 up on B's retaining walls. Its front row is a walk along the edge; stairs go down
  // wherever a lane or the square meets it from below.
  const LV = 1.2, U = !o.river && (o.levels ?? (seed * 7) % 2 === 1) ? HN : 0;   // half the towns, by seed; not with a river (its banks would cut the terrace)
  const lvl = (y: number) => (y >= 0 && y < U ? 1 : 0);
  if (U) for (let x = 0; x < W; x++) kinds[(U - 1) * W + x] = 'path';
  let square: { c: V2; w: number; h: number; cells: number[]; hall?: boolean } | null = null;
  const mi = dOrder.indexOf('market');
  if (mi >= 0 && HN >= 4) {
    const [SQW, SQD] = o.square ?? (HST >= 6 ? [10, 5] : [4, 4]);
    const x0 = Math.max(0, Math.min(W - SQW, Math.round(((mi + 0.5) / 3) * W - SQW / 2 + (R() - 0.5) * 2)));
    const cells: number[] = [];
    const sh = U ? Math.min(SQD, HN - U) : SQD;
    for (let y = HN - sh; y < HN; y++) for (let x = x0; x < x0 + SQW; x++) { kinds[y * W + x] = 'square'; cells.push(y * W + x); }
    square = { c: [X + (x0 + SQW / 2) * BAY, Z + HN * BAY - (sh / 2) * BAY], w: SQW * BAY, h: sh * BAY, cells, hall: sh >= 4 && R() < 0.35 };   // a covered market hall on it, now and then
  }
  // layout experiment (?layout=1, CRITIQUE §8.2): the street one cell wider opposite the square, for the square's
  // width and a cell beyond it each side (the south frontage row there becomes street)
  if (o.layout && square) {
    const cols = [...new Set(square.cells.map((i) => i % W))], c0 = Math.min(...cols) - 1, c1 = Math.max(...cols) + 1;
    for (let x = Math.max(0, c0); x <= Math.min(W - 1, c1); x++) { const i = (HN + HST) * W + x; if (kinds[i] === 'grass' || kinds[i] === 'path' || kinds[i] === 'field') kinds[i] = 'street'; }
  }
  // the core: the square's middle column, else the market run's, else the town's middle
  const coreX = square ? (square.c[0] - X) / BAY : mi >= 0 ? ((mi + 0.5) / 3) * W : W / 2;
  const coreness = (c: { x: number; y: number; w: number; h: number }) => {
    const fx = Math.min(1, Math.abs(c.x + c.w / 2 - coreX) / (W * 0.45));          // along the street
    // back from the street, toward the wall, on either side (the south block isn't kept low: at yaw 180 it's the far row)
    const fy = c.y < HN ? Math.min(1, Math.max(0, HN - (c.y + c.h)) / Math.max(1, HN - 2)) : Math.min(1, Math.max(0, c.y - (HN + HST)) / Math.max(1, HS - 2));
    return Math.max(0, 1 - Math.max(fx, 0.85 * fy) - 0.25 * Math.min(fx, fy));
  };
  const coreBand = (q: number) => (q > 0.5 ? 'core' : q > 0.25 ? 'middle' : 'edge');
  if (dens) {
    // the core and middle are built up: no fields there, and lane stubs that lead nowhere become
    // building land (repeatedly, so a dead-end spur shrinks back to its junction). Lanes that join
    // two roads stay; the poor district keeps its fields and lanes.
    const inner = (x: number, y: number) => districtAt(X + (x + 0.5) * BAY) !== 'poor' && coreness({ x, y, w: 1, h: 1 }) > 0.25 + 0.25 * (1 - dens);
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (kinds[y * W + x] === 'field' && inner(x, y)) kinds[y * W + x] = 'grass';
    const road = (k: Kind | undefined) => k === 'path' || k === 'trans' || k === 'street' || k === 'square';
    // the two rows either side of the street are the frontage: in the core and middle they're cleared of
    // lanes (a lane there leaves land too shallow for a house), except a lane that runs straight from the
    // street into the block, which stays as an alley; lanes cut off from every road by this go too
    const lanek = (x: number, y: number) => { const j = ix0(x, y); return j >= 0 && (kinds[j] === 'path' || kinds[j] === 'trans'); };
    const front = [[HN - 1, HN - 2, HN - 3], [HN + HST, HN + HST + 1, HN + HST + 2]];
    for (const [r0, r1, r2] of front) for (let x = 0; x < W; x++) {
      if (!inner(x, r1) || (U && (r1 === U - 1 || r0 === U - 1))) continue;
      const alley = lanek(x, r0) && lanek(x, r1) && lanek(x, r2);
      if (!alley) for (const y of [r0, r1]) if (y >= 0 && y < H && kinds[y * W + x] === 'path') kinds[y * W + x] = 'grass';
    }
    // a rear service lane behind the frontage (core and middle columns): back rows face it, and the front
    // houses keep tight back yards. North: behind a 2- or 3-deep frontage; south: behind a 2-deep one.
    // Laid only where it meets an alley or another road, so it never dead-ends in the open.
    for (const yl of [U ? HN - 5 : HN - 4, HN + HST + 2]) {
      if (yl < 1 || yl >= H - 1) continue;
      let x = 0;
      while (x < W) {
        if (!(kinds[yl * W + x] === 'grass' || kinds[yl * W + x] === 'field') || !inner(x, yl)) { x++; continue; }
        let x1 = x; while (x1 < W && (kinds[yl * W + x1] === 'grass' || kinds[yl * W + x1] === 'field' || kinds[yl * W + x1] === 'path') && inner(x1, yl)) x1++;
        const touches = [...Array(x1 - x).keys()].some((k) => [[0, -1], [0, 1]].some(([dx, dy]) => road(kinds[ix0(x + k + dx, yl + dy)])) ) || road(kinds[ix0(x - 1, yl)]) || road(kinds[ix0(x1, yl)]);
        if (x1 - x >= 4 && touches) for (let k = x; k < x1; k++) kinds[yl * W + k] = 'path';
        x = x1 + 1;
      }
    }
    { // lanes no longer joined to the street, square or another road: built over
      const seen = new Set<number>(), q: number[] = [];
      for (let i = 0; i < kinds.length; i++) if (kinds[i] === 'street' || kinds[i] === 'square') { seen.add(i); q.push(i); }
      while (q.length) { const i = q.pop()!, x = i % W, y = Math.floor(i / W);
        for (const [dx, dy] of [[0, -1], [1, 0], [0, 1], [-1, 0]]) { const j = ix0(x + dx, y + dy); if (j >= 0 && !seen.has(j) && road(kinds[j])) { seen.add(j); q.push(j); } } }
      for (let i = 0; i < kinds.length; i++) if ((kinds[i] === 'path' || kinds[i] === 'trans') && !seen.has(i) && !(U && Math.floor(i / W) === U - 1)) kinds[i] = 'grass';
    }
    for (let pass = 0, changed = true; changed && pass < 12; pass++) {
      changed = false;
      for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
        const i = y * W + x; if (kinds[i] !== 'path' || !inner(x, y) || (U && y === U - 1)) continue;
        const nb = [[0, -1], [1, 0], [0, 1], [-1, 0]].filter(([dx, dy]) => { const j = ix0(x + dx, y + dy); return j >= 0 && road(kinds[j]); }).length;
        if (nb <= 1) { kinds[i] = 'grass'; changed = true; }
      }
    }
  }
  let river: { cols: number[]; x: number; quay?: 'west' | 'east' } | null = null;
  if (o.river) {
    const bx = Math.round(W / 3) + (R() < 0.5 ? 0 : Math.round(W / 3)) - 1;
    const cols = [bx, bx + 1].filter((x) => !square || !square.cells.some((i) => i % W === x));
    if (cols.length === 2) {
      for (let y = 0; y < H; y++) for (const x of cols) if (kinds[y * W + x] !== 'street') kinds[y * W + x] = 'river';
      river = { cols, x: X + (bx + 1) * BAY };
      // a quay street: one column beside the band, on a seeded side, kept for B to pave; houses front onto it
      const side = R() < 0.5 ? 'west' : 'east', qx = side === 'west' ? bx - 1 : bx + 2;
      if (qx >= 0 && qx < W && !(square && square.cells.some((i) => i % W === qx))) {
        for (let y = 0; y < H; y++) if (kinds[y * W + qx] !== 'street') kinds[y * W + qx] = 'quay';
        river.quay = side;
      }
    }
  }
  // C's church (gen/landmarks.ts) beside the square in the north block, its churchyard to the street,
  // so the tower stands over the roofs: 8 x 6 cells kept clear (kind 'landmark')
  let church: { c: V2 } | null = null;
  // the church: in under half the towns, and at the end of the street away from the camera's focus
  const wantChurch = ((seed * 2654435761) >>> 0) % 100 < 45;
  const farFromFocus = (a: number) => Math.abs(X + (a + 4) * BAY);
  if (wantChurch && square && HN >= 6) {
    const sx0 = Math.round((square.c[0] - X) / BAY - 2);
    const riverCol = (x: number) => kinds.some((k, i) => (k === 'river' || k === 'quay') && i % W === x);
    const clearRun = (a: number) => a >= 0 && a + 8 <= W && ![...Array(8).keys()].some((k) => riverCol(a + k));
    const sides = [sx0 + 4, sx0 - 8].filter(clearRun).sort((a, b) => farFromFocus(b) - farFromFocus(a));
    const cx0 = sides.length ? sides[0] : -1;
    if (cx0 >= 0) {
      for (let y = 0; y < HN; y++) for (let x = cx0; x < cx0 + 8; x++) kinds[y * W + x] = 'landmark';
      church = { c: [X + cx0 * BAY + 11, Z + HN * BAY - 10] };
    }
  }
  // C's coaching inn (front on the street, its yard and stable reaching back to the wall lawn) in the
  // market or crafts run, and the manor (set back behind a walled forecourt on the street) in the rich
  // run; both on the north side, never on a raised block (their fronts would stand on the drop)
  const used = new Set<number>(); for (let i = 0; i < kinds.length; i++) if (kinds[i] === 'square' || kinds[i] === 'landmark' || kinds[i] === 'river' || kinds[i] === 'quay') used.add(i % W);
  const runIn = (n: number, ds: string[]) => { for (let x0 = 0; x0 + n <= W; x0++) { let ok = true; for (let x = x0; x < x0 + n && ok; x++) if (used.has(x) || !ds.includes(districtAt(X + (x + 0.5) * BAY))) ok = false; if (ok) return x0; } return -1; };
  const claim = (x0: number, n: number) => { for (let y = 0; y < HN; y++) for (let x = x0; x < x0 + n; x++) kinds[y * W + x] = 'landmark'; for (let x = x0; x < x0 + n; x++) used.add(x); };
  let inn: { c: V2 } | null = null, manor: { c: V2 } | null = null;
  // no church beside the square: any 8-column run in the market or rich district
  const runFar = (n: number, ds: string[]) => { const ok: number[] = []; for (let x0 = 0; x0 + n <= W; x0++) { let g = true; for (let x = x0; x < x0 + n && g; x++) if (used.has(x) || !ds.includes(districtAt(X + (x + 0.5) * BAY))) g = false; if (g) ok.push(x0); } return ok.sort((a, b) => farFromFocus(b) - farFromFocus(a))[0] ?? -1; };
  if (!church && wantChurch) { const x0 = runFar(8, ['market', 'rich', 'crafts']); if (x0 >= 0) { claim(x0, 8); church = { c: [X + x0 * BAY + 11, Z + HN * BAY - 10] }; } }
  if (!U && !o.river) { const x0 = runIn(6, ['market', 'crafts']); if (x0 >= 0) { claim(x0, 6); inn = { c: [X + (x0 + 3) * BAY, Z + HN * BAY - 3.75] }; } }
  if (!U && !o.river) { const x0 = runIn(7, ['rich', 'market']); if (x0 >= 0) { claim(x0, 7); manor = { c: [X + (x0 + 3.5) * BAY, Z + HN * BAY - 12] }; } }
  // lanes running along the street's edge widen the street instead (an uneven street edge)
  for (const y of [HN - 1, HN + HST]) for (let x = 0; x < W; x++) if (kinds[y * W + x] === 'path' || kinds[y * W + x] === 'trans') kinds[y * W + x] = 'street';
  kinds.forEach((k, i) => {
    if (k !== 'path') return;
    const x = i % W, y = Math.floor(i / W);
    const nb = [[0, -1], [1, 0], [0, 1], [-1, 0]].filter(([dx, dz]) => { const j = ix0(x + dx, y + dz); return j >= 0 && (kinds[j] === 'street' || kinds[j] === 'square'); });
    if (nb.length === 1) kinds[i] = 'trans';
  });
  const ix = (x: number, y: number) => (x < 0 || y < 0 || x >= W || y >= H ? -1 : y * W + x);
  const kindAt = (x: number, y: number): Kind | null => { const i = ix(x, y); return i < 0 ? null : kinds[i]; };
  const isRoad = (k: Kind | null) => k === 'path' || k === 'square' || k === 'trans' || k === 'street' || k === 'quay';
  const cobble = (k: Kind | null) => k === 'square' || k === 'street';
  const centre = (i: number): V2 => [X + ((i % W) + 0.5) * BAY, Z + (Math.floor(i / W) + 0.5) * BAY];
  const cellOf = (p: V2) => ix(Math.floor((p[0] - X) / BAY), Math.floor((p[1] - Z) / BAY));
  const props: Prop[] = [];
  const wide = HST >= 6;   // the street as a room (visibility.md rule 3); a 4-wide street keeps the old one-view rules
  // up to 9 + 9 * density dwellings; a wide street's town is longer (W + 2) and both its fronts are built up
  const maxHouses = 9 + Math.round(9 * dens) + (wide ? Math.round(5 * dens) : 0);
  /** Does a plot face the main street or the square (its road side)? Those fronts are near rows in some view. */
  const frontsRoom = (c: { x: number; y: number; w: number; h: number; road: Side }) => {
    for (let k = 0; k < (c.road === 'N' || c.road === 'S' ? c.w : c.h); k++) {
      const [cx, cy] = c.road === 'N' ? [c.x + k, c.y - 1] : c.road === 'S' ? [c.x + k, c.y + c.h] : c.road === 'W' ? [c.x - 1, c.y + k] : [c.x + c.w, c.y + k];
      const kk = kindAt(cx, cy); if (kk === 'street' || kk === 'square') return true;
    }
    return false;
  };

  // ---------- houses ----------
  const taken = new Set<number>();      // house cells
  const blocked = new Set<number>();    // no other house here (house cells + a 1-cell ring)
  const yardOf = new Set<number>();     // front yards, kept clear
  const houses: TownHouse[] = [];
  const pick0 = <T,>(xs: T[]) => xs[Math.floor(R() * xs.length)];
  // a pend: a jettied house built across a lane's mouth on the street, the lane running through a
  // passage in its ground floor (the barn doorway bay, front and back), the upper storey over it
  if (!U && !o.river) {
    const lane = (y: number, x: number) => kinds[y * W + x] === 'path' || kinds[y * W + x] === 'trans';
    const cand = [...Array(W).keys()].filter((x) => x >= 1 && x <= W - 2 && kinds[(HN - 1) * W + x] === 'street' && lane(HN - 2, x) && lane(HN - 3, x) && lane(HN - 4, x)
      && [-1, 1].every((dx) => [HN - 4, HN - 3, HN - 2].every((y) => kinds[y * W + x + dx] === 'grass')));
    // dense towns: up to three, at least 4 columns apart, over the alleys the frontage rows leave
    const xs: number[] = [];
    if (cand.length) xs.push(cand[Math.floor(R() * cand.length)]);
    for (const x2 of [...cand].sort((a, b) => ((a * 7919 + seed) % 13) - ((b * 7919 + seed) % 13))) if (xs.length < 1 + Math.round(2 * dens) && xs.every((x1) => Math.abs(x1 - x2) >= 4)) xs.push(x2);
    for (const x of xs) {
      const cx = X + (x + 0.5) * BAY, cz = Z + (HN - 2.5) * BAY;
      const style = pick0(['oak_limewash', 'brick_tar', 'redtile_ochre']), SW = STYLE_GEOM[style].swatch;
      const colour = { p: plasterPick(SW, R, houses.filter((h) => Math.abs(Number(h.g.split('@').pop()!.split(',')[0]) - cx) < 14).map((h) => h.colour.p)), s: pick0(SW.paint), d: pick0(SW.door) };
      const suf = `#${style}~p=${colour.p},s=${colour.s},d=${colour.d}`;
      const local = house2(0, 0, { front: ['pend'], right: ['solid', 'window'], back: ['pend'], left: ['window', 'solid'] },
        { front: ['window+open', 'window'], right: ['window', 'solid'], back: ['window', 'window+closed'], left: ['solid', 'window'] }, 999, { vary: 1, lit: true })
        .filter((p) => !(p.m.startsWith('core:') && (p.y ?? 0) < 1) && !p.m.startsWith('own:chimney_stone_ridge_a'))
        .concat([{ m: `core:1.70x${(STOREY.ground - 0.1).toFixed(2)}x6.90`, p: [-2.55, 0], g: 'house@0,0' }, { m: `core:1.70x${(STOREY.ground - 0.1).toFixed(2)}x6.90`, p: [2.55, 0], g: 'house@0,0' }])   // the interior either side of the passage
        .map((p) => (p.m.startsWith('own:') ? { ...p, m: p.m.split('#')[0] + suf } : p));
      const placed = placeProps(local, cx, cz, 0);
      const cells: number[] = []; for (const y of [HN - 4, HN - 3, HN - 2]) for (const dx of [-1, 1]) cells.push(y * W + x + dx);
      for (const c of cells) taken.add(c);
      for (let yy = HN - 5; yy <= HN - 1; yy++) for (let xx = x - 2; xx <= x + 2; xx++) if (ix(xx, yy) >= 0) blocked.add(ix(xx, yy));
      houses.push({ g: `house@0,0@${cx},${cz}`, style, district: districtAt(cx), colour, trade: undefined, clutter: 0.6, storeys: 2, gable: false, road: 'S', setback: false, theme: 'yard', props: placed, ext: ['pend'], door: [cx + 1.5, cz + 3.75 + 1.3], cells, yard: [], wing: undefined });
      props.push(...placed);
    }
  }
  type Cand = { x: number; y: number; w: number; h: number; road: Side; L: number; D: number; setback: boolean; score: number };
  const cands: Cand[] = [];
  for (const road of ['N', 'E', 'S', 'W'] as Side[]) for (const L of [4, 3, 2]) for (const D of [3, 2]) for (const sb of [false, true]) {
    const along = road === 'N' || road === 'S';
    const w = along ? L : D + (sb ? 1 : 0), h = along ? D + (sb ? 1 : 0) : L;
    for (let y = 0; y + h <= H; y++) for (let x = 0; x + w <= W; x++) {
      let ok = true;
      for (let yy = y; yy < y + h && ok; yy++) for (let xx = x; xx < x + w && ok; xx++) if (kindAt(xx, yy) !== 'grass' || lvl(yy) !== lvl(y)) ok = false;
      if (!ok) continue;
      // road cells along the road side (on the house's own level)
      let n = 0, st = 0;
      for (let k = 0; k < L; k++) {
        const [cx, cy] = road === 'N' ? [x + k, y - 1] : road === 'S' ? [x + k, y + h] : road === 'W' ? [x - 1, y + k] : [x + w, y + k];
        if (isRoad(kindAt(cx, cy)) && lvl(cy) === lvl(y)) n++;
        if (kindAt(cx, cy) === 'street') st++;
      }
      if (n < Math.max(2, L - 1)) continue;
      const qc = dens ? coreness({ x, y, w, h }) : 0, poorish = dens && /poor/.test(districtAt(X + (x + w / 2) * BAY));
      cands.push({ x, y, w, h, road, L, D, setback: sb, score: L * D + n * 0.5 + st * 1.5 + R() * 2.5 + (sb && D === 3 && L >= 4 ? 2.5 : 0) + (y >= HN ? (sb ? 1.5 : -1) - (D === 3 ? 2 : 0) : (sb ? -1.5 : 0))
        + (dens && !poorish ? dens * (sb ? -4 * qc : 3 * qc) : 0) });   // dense: the core loses its front yards and fills first
    }
  }
  cands.sort((a, b) => b.score - a.score);
  // dense core frontage (density > 0): before the general placement, walk the street front on both sides
  // through the core (and, half the time, middle) columns, find runs of free land 2 or 3 cells deep and
  // cut each run into a row of 2- and 3-cell units, so the core street reads as continuous rows; a lane
  // into the block breaks a run and stays an alley
  if (dens) {
    const RF = rng(seed * 149 + 11);
    const nTop = U ? HN - 2 : HN - 1;   // a raised north block's front row is the walk along its edge
    for (const [road, rowsOf] of [['S', (D: number) => [...Array(D).keys()].map((k) => nTop - k)], ['N', (D: number) => [...Array(D).keys()].map((k) => HN + HST + k)]] as [Side, (D: number) => number[]][]) {
      const free = (x: number, D: number) => rowsOf(D).every((y) => { const i = ix(x, y); return i >= 0 && kinds[i] === 'grass' && !blocked.has(i) && !yardOf.has(i) && !taken.has(i) && lvl(y) === lvl(rowsOf(1)[0]); });
      const bandOf = (x: number) => { const y = rowsOf(1)[0]; return districtAt(X + (x + 0.5) * BAY) === 'poor' ? 'edge' : coreBand(coreness({ x, y, w: 1, h: 1 })); };
      let x = 0;
      while (x < W) {
        if (!free(x, 2) || bandOf(x) === 'edge') { x++; continue; }
        const dname = districtAt(X + (x + 0.5) * BAY);
        let x1 = x; while (x1 < W && free(x1, 2) && bandOf(x1) !== 'edge' && districtAt(X + (x1 + 0.5) * BAY) === dname) x1++;
        const n = x1 - x, middle = [...Array(n).keys()].every((k) => bandOf(x + k) === 'middle');
        if (n >= 4 && (!middle || RF() < 0.75 * dens + 0.25) && houses.length < maxHouses) {
          let D = [...Array(n).keys()].every((k) => free(x + k, 3)) && RF() < 0.6 ? 3 : 2;
          // a two-storey shop range only 2.5 deep (roof_gable40_s25), a yard behind it: on the wide street's market and
          // crafts fronts, about one run in three (its own stream). Its roof is a quarter of its screen height.
          if (wide && (dname === 'market' || dname === 'crafts') && rng(seed * 409 + x * 13 + rowsOf(1)[0])() < 0.35) D = 1;
          const lens: number[] = []; let left = n;
          while (left > 0) { const L = left === 4 ? 2 : left <= 3 ? left : RF() < 0.5 ? 2 : 3; lens.push(L); left -= L; }
          if (lens[lens.length - 1] === 1) { lens.pop(); lens[lens.length - 1] += 1; }
          let xx = x; const units: Cand[] = lens.map((L) => { const ys = rowsOf(D), u: Cand = { x: xx, y: Math.min(...ys), w: L, h: D, road, L, D, setback: false, score: 0 }; xx += L; return u; });
          buildRow(road === 'N' ? units.reverse() : units, dname, houses.length);   // houseRow runs along the house's local +x
        }
        x = x1 + 1;
      }
    }
  }
  let lastStyle = '';
  for (const c of cands) {
    if (houses.length >= maxHouses) break;
    let free = true;
    for (let yy = c.y; yy < c.y + c.h && free; yy++) for (let xx = c.x; xx < c.x + c.w && free; xx++) if (blocked.has(ix(xx, yy)) || yardOf.has(ix(xx, yy))) free = false;
    if (!free) continue;
    // house cells (behind the setback strip) and the strip
    const [dx, dz] = DIRS[c.road];
    const cells: number[] = [], strip: number[] = [];
    for (let yy = c.y; yy < c.y + c.h; yy++) for (let xx = c.x; xx < c.x + c.w; xx++) {
      const onStrip = c.setback && ((c.road === 'N' && yy === c.y) || (c.road === 'S' && yy === c.y + c.h - 1) || (c.road === 'W' && xx === c.x) || (c.road === 'E' && xx === c.x + c.w - 1));
      (onStrip ? strip : cells).push(ix(xx, yy));
    }
    const k = houses.length;
    const big = c.D === 3 && c.L >= 3;
    const dname = districtAt(X + (c.x + c.w / 2) * BAY), D = DISTRICTS[dname];
    // height gradient: tall toward the core (the square, else the market run, either side of the
    // street), low toward the walls and the ends of the town. q is 1 at the core, 0 at the edges; two storeys
    // get likelier with q. Every row is the near row in some view (visibility.md rule 3), so the street and the
    // square keep at most two storeys on their fronts (a 17.5 street keeps 5-6 in view past them); near the
    // core a market or rich house off the street can take a third.
    const q = coreness(c);
    const storeys0 = R() < (wide || c.y < HN ? Math.min(0.95, D.two * Math.max(0, (big ? 0.25 : -0.15) + (big ? 0.9 : 1.3) * q)) : big ? D.two * 0.2 : 0) ? 2 : 1;
    const R3 = rng(seed * 131 + c.x * 17 + c.y * 31 + 5);   // its own stream: the draws above don't shift
    const fronts = frontsRoom(c);
    const storeys = storeys0 === 2 && (wide ? !fronts : c.y < HN) && (dname === 'market' || dname === 'rich') && q > 0.55 && R3() < Math.min(0.8, (q - 0.55) * 2.4) ? 3 : storeys0;
    // gable-end to the road: small one-storey houses, now and then (their along-road length is the roof span)
    const gable = storeys === 1 && (c.L === 2 || c.L === 3) && R() < (c.y >= HN ? 0.6 : 0.35);
    let style = D.styles[Math.floor(R() * D.styles.length)];
    for (let t = 0; t < 8 && (style === lastStyle || (storeys >= 2 && STYLE_GEOM[style].finish === 'thatch')); t++) style = (t < 5 ? D.styles : STYLES)[Math.floor(R() * (t < 5 ? D.styles : STYLES).length)];
    lastStyle = style;
    // an L house: a deep set-back plot whose wing reaches forward over the yard strip to the road
    // a terrace: grow a row of one-storey houses along the road, sharing party walls
    const onStreet = (() => { const [ddx, ddy] = DIRS[c.road]; const xx = c.road === 'E' ? c.x + c.w : c.road === 'W' ? c.x - 1 : c.x, yy = c.road === 'S' ? c.y + c.h : c.road === 'N' ? c.y - 1 : c.y; void ddx; void ddy; return kindAt(xx, yy) === 'street'; })();
    const band = dens && dname !== 'poor' ? coreBand(q) : 'edge';
    const rowHere = band === 'core' ? !c.setback && !gable : band === 'middle' ? !c.setback && R() < 0.65 + 0.3 * (onStreet ? 1 : 0)
      : !c.setback && (onStreet ? (storeys === 1 || q < 0.5) && R() < 0.85 : storeys === 1 && !gable && R() < 0.5);   // tall houses near the core stay houses (the old rule)
    // depth cap (CONVENTIONS Sizes, visibility.md rule 2): a building's longer side is at most 7.5 for one
    // or two storeys, 10 only where the roof is broken (an L house's cross gable) or on three storeys
    const long = c.L * BAY > 7.5;
    if (rowHere && !long) {
      const row = growRow(c, band === 'core' ? 6 : 4, band !== 'edge');
      if (row.length >= 2) { buildRow(row, dname, k); continue; }
    }
    const lshape = c.setback && c.D === 3 && c.L >= 4 && storeys === 1 && !gable && STYLE_GEOM[style].finish !== 'thatch' && R() < 0.8;
    if (long && storeys < 3 && !lshape) continue;
    const house = buildHouse(c, k, style, storeys, gable, dname, lshape);
    if (!house) continue;
    const wing = new Set(house.wing ?? []);
    for (const i of cells) taken.add(i);
    for (const i of wing) taken.add(i);
    for (const i of strip) if (!wing.has(i)) yardOf.add(i);
    for (let yy = c.y - 1; yy <= c.y + c.h; yy++) for (let xx = c.x - 1; xx <= c.x + c.w; xx++) if (ix(xx, yy) >= 0) blocked.add(ix(xx, yy));
    houses.push({ ...house, cells: [...cells, ...wing], yard: strip.filter((i) => !wing.has(i)) });
    props.push(...house.props);
    void dx; void dz;
  }

  /** One house on candidate c: local house built at the origin (front +Z), then turned onto the plot. */
  /** Rects beside c along the road (in its local +x, the viewer's right as seen from the road),
   *  same depth band, each 2 or 3 cells, all free grass with road along them; up to 4 units. */
  function growRow(c: Cand, max = 4, both = false): Cand[] {
    const [nx, nz] = DIRS[c.road];
    const along = nx === 0, ux = along ? (nz > 0 ? 1 : -1) : 0, uy = along ? 0 : (nx > 0 ? -1 : 1);   // local +x in cells
    const row: Cand[] = [c];
    const used = new Set<number>(); for (let yy = c.y; yy < c.y + c.h; yy++) for (let xx = c.x; xx < c.x + c.w; xx++) used.add(ix(xx, yy));
    // dir +1 grows toward local +x (appended), -1 toward local -x (prepended; dense cores only), so
    // the row stays ordered left to right as houseRow wants it
    for (const dir of both ? [1, -1] : [1]) {
      let cur = dir > 0 ? row[row.length - 1] : row[0];
      while (row.length < max) {
        let next: Cand | null = null;
        for (const L2 of R() < 0.5 ? [3, 2] : [2, 3]) {
          const w2 = along ? L2 : cur.w, h2 = along ? cur.h : L2;
          const sx = ux * dir, sy = uy * dir;
          const x2 = along ? (sx > 0 ? cur.x + cur.w : cur.x - L2) : cur.x, y2 = along ? cur.y : (sy > 0 ? cur.y + cur.h : cur.y - L2);
          let ok = x2 >= 0 && y2 >= 0 && x2 + w2 <= W && y2 + h2 <= H, n = 0;
          for (let yy = y2; yy < y2 + h2 && ok; yy++) for (let xx = x2; xx < x2 + w2 && ok; xx++) { const i = ix(xx, yy); if (kinds[i] !== 'grass' || blocked.has(i) || yardOf.has(i) || used.has(i)) ok = false; }
          if (!ok) continue;
          for (let t = 0; t < L2; t++) { const [cx, cy] = c.road === 'N' ? [x2 + t, y2 - 1] : c.road === 'S' ? [x2 + t, y2 + h2] : c.road === 'W' ? [x2 - 1, y2 + t] : [x2 + w2, y2 + t]; if (isRoad(kindAt(cx, cy)) && lvl(cy) === lvl(y2)) n++; }
          if (n < L2 - 1) continue;
          next = { x: x2, y: y2, w: w2, h: h2, road: c.road, L: L2, D: c.D, setback: false, score: 0 }; break;
        }
        if (!next) break;
        if (dir > 0) row.push(next); else row.unshift(next);
        for (let yy = next.y; yy < next.y + next.h; yy++) for (let xx = next.x; xx < next.x + next.w; xx++) used.add(ix(xx, yy));
        cur = next;
      }
    }
    return row;
  }
  /** Build a terrace row (houseRow) over the rects, one TownHouse per unit. */
  function buildRow(row: Cand[], dname: string, k0: number) {
    const D = DISTRICTS[dname], c0 = row[0], [nx, nz] = DIRS[c0.road];
    const R2 = rng(seed * 131 + k0 * 11 + 5);
    const pick = <T,>(xs: T[]) => xs[Math.floor(R2() * xs.length)];
    const d = c0.D * BAY;
    // height gradient: a row in the north block near the core stands two or three storeys (flush upper
    // storeys, so the 5.0 and 7.5 roofs still fit); toward the walls and the town's ends it stays low
    const rx0 = Math.min(...row.map((r) => r.x)), rx1 = Math.max(...row.map((r) => r.x + r.w)), ry0 = Math.min(...row.map((r) => r.y)), ry1 = Math.max(...row.map((r) => r.y + r.h));
    const qr = coreness({ x: rx0, y: ry0, w: rx1 - rx0, h: ry1 - ry0 }), RS = rng(seed * 137 + k0 * 13 + 9);
    let NS = c0.D === 1 ? 2 : 1;   // a 2.5-deep range is always two storeys (one would be a booth)
    if (c0.D > 1 && (wide || ry1 <= HN) && RS() < D.two * Math.max(0, 1.25 * qr - 0.15)) NS = (dname === 'market' || dname === 'rich') && qr > 0.6 && RS() < Math.min(0.75, (qr - 0.6) * 2.2) && !(wide && frontsRoom(c0)) ? 3 : 2;
    const xs = row.flatMap((r) => [X + r.x * BAY, X + (r.x + r.w) * BAY]), zs = row.flatMap((r) => [Z + r.y * BAY, Z + (r.y + r.h) * BAY]);
    const cx = (Math.min(...xs) + Math.max(...xs)) / 2, cz = (Math.min(...zs) + Math.max(...zs)) / 2;
    const dg = deg(Math.atan2(nx, nz)), t = (dg * Math.PI) / 180, co = Math.cos(t), si = Math.sin(t);
    const toWorld = (px: number, pz: number): V2 => [px * co + pz * si + cx, -px * si + pz * co + cz];
    const win = () => pick(['window', 'window+open', 'window', 'window+closed']);
    let last = '', prevP = '';
    const units = row.map((r, i) => {
      const ok = (st: string) => STYLE_GEOM[st].frame === 'post' && (NS === 1 || STYLE_GEOM[st].finish !== 'thatch') && (c0.D > 1 || STYLE_GEOM[st].finish !== 'thatch');   // no thatch over two storeys, nor on s25 (no thatch s25)
      const pool = D.styles.filter(ok).length ? D.styles.filter(ok) : STYLES.filter(ok);
      let style = pick(pool);
      for (let tt = 0; tt < 6 && style === last; tt++) style = pick(pool);
      last = style;
      const SW = STYLE_GEOM[style].swatch;
      const nearRow = houses.filter((h) => { const [hx, hz] = h.g.split('@').pop()!.split(',').map(Number); return Math.hypot(hx - cx, hz - cz) < 16; }).map((h) => h.colour.p);
      const colour = { p: plasterPick(SW, R2, [...nearRow, ...(prevP ? [prevP] : [])]), s: pick(SW.paint), d: pick(SW.door), r: STYLE_GEOM[style].finish === 'thatch' || R2() < 0.4 ? '' : pick(D.roofs) };
      prevP = colour.p;
      const nb = r.L - 1, door = Math.floor((nb - 1) / 2 + (nb % 2 === 0 && R2() < 0.5 ? 1 : 0));
      const front = [...Array(nb).keys()].flatMap((j) => (j === door ? ['dl', 'dr'] : [win()]));
      const back = [...Array(nb).keys()].map(() => (R2() < (wide ? 0.33 : 0.5) ? 'solid' : win()));
      return { r, style, colour, door, front, back, gable: r.L === 3 && i % 2 === 1 && R2() < 0.7, suf: `#${style}~p=${colour.p},s=${colour.s},d=${colour.d}${colour.r ? ',r=' + colour.r : ''}`, g: `row${k0}u${i}`, vary: (k0 + i) % 3 };
    });
    const ends = { left: [...Array(c0.D - 1).keys()].map(() => (R2() < (wide ? 0.33 : 0.5) ? 'solid' : win())), right: [...Array(c0.D - 1).keys()].map(() => (R2() < (wide ? 0.33 : 0.5) ? 'solid' : win())) };
    // what each back bay and end looks onto: another house (blank allowed), open ground, or a road (a corner)
    const wTot = units.reduce((a, u) => a + u.r.L * BAY, 0), nEnd = c0.D - 1;
    const probe = (px: number, pz: number) => { const i = cellOf(toWorld(px, pz)); return i < 0 ? 'wall' : taken.has(i) ? 'house' : isRoad(kinds[i]) ? 'road' : 'open'; };
    const endLook = (side: 'left' | 'right') => [...Array(nEnd).keys()].map((j) => side === 'left' ? probe(-wTot / 2 - 1.6, -d / 2 + 2.5 + j * BAY) : probe(wTot / 2 + 1.6, d / 2 - 2.5 - j * BAY));
    const corner: Record<string, boolean> = {};
    if (wide) {
      for (const side of ['left', 'right'] as const) {
        const look = endLook(side);
        ends[side] = openSide(ends[side], look.every((l) => l === 'house' || l === 'wall'));
        // a corner unit (its end on a road) shows a second front: windows, and a door on the side street
        if (look.some((l) => l === 'road') && nEnd >= 1) { corner[side] = true; ends[side] = cornerFront(ends[side], side, D.shop > 0.5 && nEnd >= 2); }
      }
      let ub = -wTot / 2;
      for (const u of units) { ub += u.r.L * BAY; u.back = openSide(u.back, u.back.every((_, j) => ['house', 'wall'].includes(probe(ub - 2.5 - j * BAY, -d / 2 - 1.6)))); }
    }
    const stacks = [...Array(units.length - 1).keys()].filter(() => R2() < 0.6);
    let built = houseRow(0, 0, units, ends, { lit: true, stacks, storeys: NS });
    // brick units in a rich two-storey row on the street go stone (ashlar), about half, and a 7.5 row's end gable steps
    if (wide && dname === 'rich' && NS >= 2 && frontsRoom(c0)) built = built.map((ps, i) => (units[i].style === 'brick_tar' && rng(seed * 67 + k0 * 3 + i)() < 0.6 ? ashlarHouse(ps, d === 7.5) : ps));
    let ua = -units.reduce((a, u) => a + u.r.L * BAY, 0) / 2;
    built.forEach((ps, i) => {
      const u = units[i], placed = placeProps(ps, cx, cz, dg);
      const doorX = ua + BAY + u.door * BAY + BAY / 2 + BAY / 2;   // the door's two slices meet at this x
      const doorP = toWorld(doorX, d / 2 + 1.3);
      ua += u.r.L * BAY;
      const cells: number[] = []; for (let yy = u.r.y; yy < u.r.y + u.r.h; yy++) for (let xx = u.r.x; xx < u.r.x + u.r.w; xx++) cells.push(ix(xx, yy));
      for (const ci of cells) taken.add(ci);
      const shop = !!kinds.some((kk, ii) => (kk === 'square') && cells.some((ci) => Math.abs((ci % W) - (ii % W)) + Math.abs(Math.floor(ci / W) - Math.floor(ii / W)) === 1)) && R2() < D.shop * 0.5;
      houses.push({ g: placed.find((p) => p.g)?.g ?? `${u.g}@${cx},${cz}`, style: u.style, district: dname, colour: u.colour, trade: D.trades && R2() < 0.5 ? pick(D.trades) : undefined,
        clutter: D.clutter, storeys: NS, gable: false, road: c0.road, setback: false, theme: shop ? 'market' : pick(D.themes), props: placed, ext: [`terrace ${i + 1}/${units.length}`, ...(NS > 1 ? [`${NS} storeys`] : []), ...((i === 0 && corner.left) || (i === units.length - 1 && corner.right) ? ['corner'] : [])], door: doorP, cells, yard: [], wing: undefined });
      props.push(...placed);
    });
    for (const r of row) for (let yy = r.y - 1; yy <= r.y + r.h; yy++) for (let xx = r.x - 1; xx <= r.x + r.w; xx++) if (ix(xx, yy) >= 0) blocked.add(ix(xx, yy));
  }
  function buildHouse(c: Cand, k: number, style: string, storeys: number, gable: boolean, dname: string, lshape = false) {
    const D = DISTRICTS[dname];
    const R2 = rng(seed * 101 + k * 7 + 3);
    const pick = <T,>(xs: T[]) => xs[Math.floor(R2() * xs.length)];
    const [nx, nz] = DIRS[c.road];
    // local size: w along the ridge, d the span
    const w = (gable ? c.D : c.L) * BAY, d = (gable ? c.L : c.D) * BAY;
    if (d !== 5 && d !== 7.5) { gap(`roof span ${d} (only 5.0, 7.5 and 8.4 exist)`); return null; }
    // three storeys on a 7.5 span: jettied (house2, the s84 roof); two storeys stand flush (house4, the s75 or
    // s50 roof): the s84 and s100 roofs are for three storeys, halls and landmarks (CONVENTIONS Sizes)
    const jettied = storeys >= 3 && d === 7.5;
    // world centre of the house cells (the setback strip sits on the road side)
    const x0 = X + c.x * BAY, z0 = Z + c.y * BAY, x1 = x0 + c.w * BAY, z1 = z0 + c.h * BAY;
    const sb = c.setback ? BAY : 0;
    const cx = (x0 + x1) / 2 - nx * sb / 2, cz = (z0 + z1) / 2 - nz * sb / 2;
    const dg = gable ? deg(Math.atan2(-nz, nx)) : deg(Math.atan2(nx, nz));
    const t = (dg * Math.PI) / 180, co = Math.cos(t), si = Math.sin(t);
    const toWorld = (px: number, pz: number): V2 => [px * co + pz * si + cx, -px * si + pz * co + cz];
    if (lshape) {
      // main range w x 7.5 behind the strip, a wing 7.5 wide reaching 2.5 forward over the strip
      // at the right-hand end (as seen from the road), its gable and door facing the road
      const SW = STYLE_GEOM[style].swatch;
      const win = () => pick(['window', 'window+open', 'window+closed', 'window']);
      const run = (n: number, solid = 0.35) => Array.from({ length: n }, () => (R2() < solid ? 'solid' : win()));
      const nb2 = Math.round(w / BAY) - 1;
      const mirror = R2() < 0.5;   // the wing at the left-hand end half the time
      const wingFront = R2() < 0.5 ? ['dl', 'dr', win()] : [win(), 'dl', 'dr'];
      const dAt = wingFront[0] === 'dl' ? 0 : 1;
      const SW2 = SW;
      const colour = { p: pick(SW2.plaster), s: pick(SW2.paint), d: pick(SW2.door), r: R2() < 0.4 ? '' : pick(D.roofs) };
      const suf = `#${style}~p=${colour.p},s=${colour.s},d=${colour.d}${colour.r ? ',r=' + colour.r : ''}`;
      const hipEnd = R2() < 0.4 * D.hip;
      let raw: Prop[], wingX0: number;   // wingX0: the wing's left wall line, local
      if (!mirror) {
        raw = houseL(0, 0, { back: run(nb2, 0.5), left: run(2, 0.4), front: run(nb2 - 3, 0.2), wingLeft: [], wingFront, right: run(3, 0.4) }, { vary: k % 3, chimney: nb2 - 3 >= 1 ? -w / 2 + 2.5 : undefined, lit: true, hipLeft: hipEnd });
        wingX0 = w / 2 - d;
      } else {
        raw = houseLMirror(0, 0, { back: run(nb2, 0.5), right: run(2, 0.4), front: run(nb2 - 3, 0.2), wingRight: [], wingFront, left: run(3, 0.4) }, { vary: k % 3, chimney: nb2 - 3 >= 1 ? w / 2 - 2.5 : undefined, lit: true, hipRight: hipEnd });
        wingX0 = -w / 2;
      }
      const local = raw
        .map((p) => (p.m.startsWith('own:') ? { ...p, m: p.m.split('#')[0] + suf } : p))
        .map((p) => (STYLE_GEOM[style].finish === 'thatch' ? { ...p, m: p.m.replace('roof_gable40_', 'roof_thatch40_') } : p));
      const placed = placeProps(local, cx, cz, dg);
      const door = toWorld(wingX0 + 1.25 + dAt * 2.5 + 1.25, d / 2 + BAY + 1.3);
      const wingCells = [0, 1, 2].map((j) => cellOf(toWorld(wingX0 + 1.25 + j * BAY, d / 2 + 1.25))).filter((i) => i >= 0);
      const theme = pick(D.themes), trade = D.trades && R2() < 0.6 ? pick(D.trades) : undefined;
      return { g: `house@0,0@${cx},${cz}`, style, district: dname, colour, trade, clutter: D.clutter, storeys, gable, road: c.road, setback: c.setback, theme, props: placed, ext: [mirror ? 'L wing (left)' : 'L wing'], door, wing: wingCells };
    }
    // which local walls face a road, a yard or another plot: probe 1.6 out from each wall's bay centres
    const roadAt = (p: V2) => { const i = cellOf(p); return i >= 0 && (isRoad(kinds[i]) || yardOf.has(i) || (c.setback && strip(i))); };
    const strip = (i: number) => { const xx = i % W, yy = Math.floor(i / W); return xx >= c.x && xx < c.x + c.w && yy >= c.y && yy < c.y + c.h; };
    const openAt = (p: V2) => { const i = cellOf(p); return i >= 0 && kinds[i] === 'grass' && !taken.has(i) && !strip(i); };
    // bay centres along each local wall (outside view, left to right) and the outward normal
    const nb = (len: number) => Math.round((len - BAY) / BAY);
    const walls = {
      front: { n: nb(w), at: (j: number): V2 => [-w / 2 + BAY + j * BAY, d / 2], out: [0, 1] as V2 },
      right: { n: nb(d), at: (j: number): V2 => [w / 2, d / 2 - BAY - j * BAY], out: [1, 0] as V2 },
      back: { n: nb(w), at: (j: number): V2 => [w / 2 - BAY - j * BAY, -d / 2], out: [0, -1] as V2 },
      left: { n: nb(d), at: (j: number): V2 => [-w / 2, -d / 2 + BAY + j * BAY], out: [-1, 0] as V2 },
    };
    const doorWall = gable ? 'right' : 'front';
    const DW = walls[doorWall];
    // door bay: on the road (setback houses: the strip counts), nearest the middle
    const mid = (DW.n - 1) / 2;
    const bays = [...Array(DW.n).keys()].sort((a, b) => Math.abs(a - mid) - Math.abs(b - mid) + (R2() - 0.5) * 0.6);
    const doorBay = bays.find((j) => { const [px, pz] = DW.at(j); return roadAt(toWorld(px + DW.out[0] * 1.6, pz + DW.out[1] * 1.6)); });
    if (doorBay === undefined) return null;
    const facesSquare = (() => { const [px, pz] = DW.at(doorBay); const i = cellOf(toWorld(px + DW.out[0] * 1.6, pz + DW.out[1] * 1.6)); return i >= 0 && (kinds[i] === 'square' || kinds[i] === 'street'); })();
    const shop = facesSquare && !gable && DW.n >= 3 && R2() < D.shop;
    const win = () => pick(['window', 'window+open', 'window', 'window+closed', 'window+open']);
    const segsFor = (name: keyof typeof walls, upper: boolean): string[] => {
      const wl = walls[name];
      const onRoad = name === doorWall;
      return [...Array(wl.n).keys()].flatMap((j) => {
        if (!upper && name === doorWall && j === doorBay) return ['dl', 'dr'];
        if (!upper && shop && name === doorWall && j !== doorBay && Math.abs(j - doorBay) === 1 && !shop_done.v) { shop_done.v = true; return ['shop']; }
        if (onRoad || upper) return [R2() < (upper ? 0.85 : 0.9) ? win() : 'solid'];
        return [R2() < (wide ? 0.67 : 0.55) ? win() : 'solid'];
      });
    };
    // what each bay of a wall looks onto, 1.6 out: another house or the town wall (blank allowed), a road, open ground
    const look = (name: keyof typeof walls) => { const wl = walls[name]; return [...Array(wl.n).keys()].map((j) => { const [px, pz] = wl.at(j); const i = cellOf(toWorld(px + wl.out[0] * 1.6, pz + wl.out[1] * 1.6)); return i < 0 ? 'wall' : taken.has(i) ? 'house' : isRoad(kinds[i]) || yardOf.has(i) ? 'road' : 'open'; }); };
    const shop_done = { v: false };
    const ext: string[] = [];
    // free gable sides (for lean-tos, stairs, gable chimneys): the side's probe lands on open grass
    const sideFree = (name: 'left' | 'right') => { const wl = walls[name]; return [...Array(wl.n).keys()].every((j) => { const [px, pz] = wl.at(j); return openAt(toWorld(px + wl.out[0] * 1.6, pz + wl.out[1] * 1.6)); }); };
    const gableSides = gable ? [] : (['left', 'right'] as const).filter(sideFree);
    let local: Prop[];
    const extras: Prop[] = [];
    const vary = k % 3;
    const lower = { front: segsFor('front', false), right: segsFor('right', false), back: segsFor('back', false), left: segsFor('left', false) };
    // four-view facades (visibility.md rule 5), on the wide-street towns: no blank side facing a road or yard;
    // a corner house shows a second front (a door on the side street, nearest the front); a back door where the
    // back looks onto open ground, about two houses in three
    let cornerSide: 'left' | 'right' | null = null;
    if (wide) {
      for (const name of Object.keys(walls) as (keyof typeof walls)[]) if (name !== doorWall) lower[name] = openSide(lower[name], look(name).every((l) => l === 'house' || l === 'wall'));
      if (!gable) for (const side of ['right', 'left'] as const) {
        if (cornerSide || !look(side).some((l) => l === 'road') || !walls[side].n) continue;
        cornerSide = side;
        if (jettied) lower[side] = cornerFront(lower[side], side, shop);   // house4 does it itself (opt.corner)
        ext.push('corner');
      }
      const bl = look('back');
      if (!gable && walls.back.n && bl.every((l) => l === 'open') && (k + seed) % 3 !== 0) { const jb = Math.floor(walls.back.n / 2); lower.back = lower.back.flatMap((x, j) => (j === jb ? ['dl', 'dr'] : [x])); ext.push('back door'); }
    }
    if (jettied) {
      const upper = { front: segsFor('front', true), right: segsFor('right', true), back: segsFor('back', true), left: segsFor('left', true) };
      // external stair up a free gable side to an upper door (2nd bay), the flight running toward the front
      const stairSide = gableSides.length && R2() < 0.5 ? gableSides[Math.floor(R2() * gableSides.length)] : null;
      if (stairSide) {
        upper[stairSide][1] = 'udoor';
        lower[stairSide] = lower[stairSide].map(() => 'solid');
        extras.push(stairSide === 'right' ? { m: 'own:stair_ext_wood_a', p: [w / 2 + 0.45, -1.25], r: -90 } : { m: 'own:stair_ext_wood_a', p: [-w / 2 - 0.45, 1.25], r: 90 });
        ext.push('stair');
      }
      const chimX = [...Array(walls.front.n).keys()].map((j) => walls.front.at(j)[0]);
      const other = gableSides.filter((s) => s !== stairSide);
      const S3 = storeys === 3 ? { storeys: 3 as const } : {};
      if (other.length && R2() < 0.6 && storeys === 2) {
        const s = other[0];
        extras.push({ m: 'own:chimney_gable_s84_a', p: [s === 'right' ? w / 2 : -w / 2, 0], r: s === 'right' ? -90 : 90 });
        ext.push('gable chimney');
        local = house2(0, 0, lower, upper, 999, { vary, lit: true });
        local = local.filter((p) => !p.m.startsWith('own:chimney_stone_ridge_a'));
      } else if (R2() < 0.35 * D.hip) {
        // hipped both ends: the ridge runs only between the hips (w - 7.5 long), so the stack
        // stands at its middle when there is one
        local = house2(0, 0, lower, upper, w >= 10 ? 0 : 999, { vary, lit: true, hip: 'both', ...S3 });
        if (w < 10) local = local.filter((p) => !p.m.startsWith('own:chimney_stone_ridge_a'));
        ext.push('hipped');
      } else local = house2(0, 0, lower, upper, pick(chimX.slice(0, -1).length ? chimX.slice(0, -1) : chimX) + (chimX.length > 1 ? 1.25 : 0), { vary, lit: true, ...S3 });
      if (storeys === 3) ext.push('three storeys');
      // dormers on the front slope, over one or two inner bays (not under hips)
      if (walls.front.n >= 3 && R2() < 0.55 && !ext.includes('hipped')) {
        const js = walls.front.n >= 4 && R2() < 0.5 ? [1, walls.front.n - 2] : [Math.floor(walls.front.n / 2)];
        for (const j of js) extras.push({ m: 'own:dormer_gable_a', p: [walls.front.at(j)[0], 4.2], y: wallTop(storeys), r: 180 });
        ext.push(`${js.length} dormer`);
      }
    } else {
      // lean-to along a free gable side; porch over a front door now and then
      const lean = gableSides.length && R2() < D.lean ? gableSides[Math.floor(R2() * gableSides.length)] : null;
      if (lean) {
        lower[lean] = lower[lean].map(() => 'solid');
        const wl = walls[lean], r = lean === 'right' ? -90 : 90, xw = lean === 'right' ? w / 2 : -w / 2;
        for (let j = 0; j < wl.n; j++) extras.push({ m: 'own:leanto_bay_a', p: [xw, wl.at(j)[1]], r });
        for (const zz of [d / 2 - 1.25, -d / 2 + 1.25]) extras.push({ m: 'own:leanto_end_a', p: [xw, zz], r });
        ext.push('lean-to');
      }
      const gch = !lean && d === 7.5 && !gable && storeys === 1 && R2() < 0.35 ? (R2() < 0.5 ? 'left' : 'right') : null;   // the s75 stack is cut for one storey
      if (gch && sideFree(gch)) {
        extras.push({ m: 'own:chimney_gable_s75_a', p: [gch === 'right' ? w / 2 : -w / 2, 0], r: gch === 'right' ? -90 : 90 });
        ext.push('gable chimney');
      }
      // hipped ends, by rule: only on ends with nothing against them (no lean-to, no gable stack);
      // s75 takes one hip or two (two need w >= 7.5), s50 takes two
      const freeEnds = (['left', 'right'] as const).filter((e) => e !== lean && e !== gch);
      let hip: 'left' | 'right' | 'both' | undefined;
      if (d === 5 && freeEnds.length === 2 && R2() < 0.35 * D.hip) hip = 'both';
      else if (d === 7.5 && freeEnds.length === 2 && w >= 7.5 && R2() < 0.3 * D.hip) hip = 'both';
      else if (d === 7.5 && freeEnds.length && R2() < 0.25 * D.hip) hip = freeEnds[Math.floor(R2() * freeEnds.length)];
      if (!hip && cornerSide && d === 7.5 && freeEnds.includes(cornerSide)) hip = cornerSide;   // the corner end turns its roof to the side street
      if (hip) ext.push(hip === 'both' ? 'hipped' : 'half-hipped');
      // the ridge stack must stand on the ridge, which hips shorten
      const rx0 = -w / 2 + (hip === 'both' || hip === 'left' ? d / 2 : 1.25), rx1 = w / 2 - (hip === 'both' || hip === 'right' ? d / 2 : 1.25);
      const chimX = [...Array(walls.front.n).keys()].map((j) => walls.front.at(j)[0]).flatMap((x) => [x - 1.25, x + 1.25]).filter((x) => x > rx0 + 0.5 && x < rx1 - 0.5);
      const st = storeys > 1 && Object.values(lower).every((ss) => upperSegs(ss)) ? storeys : 1;   // a 3-slice door can't carry whole window bays
      local = house4(0, 0, lower, true, { vary, lit: true, hip, chimney: gch || !chimX.length ? undefined : pick(chimX), storeys: st, ...(cornerSide ? { corner: cornerSide, cornerShop: shop || (D.shop >= 0.9 && (k + seed) % 2 === 0) } : {}) });
      if (st > 1) ext.push(`${st} storeys`);
      // a stone house: rich-district stone or brick, two storeys or more, on the street or the square; a 7.5 span's
      // free gable ends go crow-stepped (its own stream, so the draws after it keep)
      if (wide && dname === 'rich' && /stone_slate|brick_tar/.test(style) && st > 1 && frontsRoom(c) && rng(seed * 61 + k * 5)() < 0.6) {
        local = ashlarHouse(local, d === 7.5 && hip !== 'both');
        ext.push(d === 7.5 && hip !== 'both' ? 'ashlar, stepped gable' : 'ashlar');
      }
      if (R2() < 0.4 && STYLE_GEOM[style].finish !== 'thatch' || (STYLE_GEOM[style].finish === 'thatch' && R2() < 0.6)) {
        const [px, pz] = DW.at(doorBay);
        extras.push({ m: 'own:porch_gable_a', p: [px, pz], r: doorWall === 'front' ? 180 : -90 });
        ext.push('porch');
      }
    }
    const g = 'house@0,0';
    // colour blocking: plaster, paint and door from the style's swatch; houses within 16 never
    // share both plaster and paint
    const SW = STYLE_GEOM[style].swatch;
    const near = houses.filter((h) => { const [hx, hz] = h.g.split('@').pop()!.split(',').map(Number); return Math.hypot(hx - cx, hz - cz) < 16; });
    const roofOf = () => (STYLE_GEOM[style].finish === 'thatch' || R2() < 0.4 ? '' : pick(D.roofs));
    let colour = { p: plasterPick(SW, R2, near.map((h) => h.colour.p)), s: pick(SW.paint), d: pick(SW.door), r: roofOf() };
    for (let t = 0; t < 12 && near.some((h) => h.colour.p === colour.p && h.colour.s === colour.s); t++) colour = { p: (void pick(SW.plaster), colour.p), s: pick(SW.paint), d: pick(SW.door), r: colour.r };
    const suf = `#${style}~p=${colour.p},s=${colour.s},d=${colour.d}${colour.r ? ',r=' + colour.r : ''}`;
    const all = [...local, ...extras.map((p) => ({ ...p, g }))].map((p) => (p.m.startsWith('own:') && !p.m.includes('#') ? { ...p, m: `${p.m}${suf}` } : p))
      .map((p) => (STYLE_GEOM[style].finish === 'thatch' ? { ...p, m: p.m.replace('roof_gable40_', 'roof_thatch40_') } : p));
    const placed = placeProps(all, cx, cz, dg);
    const [dxl, dzl] = DW.at(doorBay);
    const door = toWorld(dxl + DW.out[0] * 1.3, dzl + DW.out[1] * 1.3);
    const theme = shop ? 'market' : pick(D.themes);
    const trade = !shop && D.trades && R2() < 0.6 ? pick(D.trades) : undefined;
    return { wing: undefined as number[] | undefined, g: `${g}@${cx},${cz}`, style, district: dname, colour, trade, clutter: D.clutter, storeys, gable, road: c.road, setback: c.setback, theme, props: placed, ext, door };
  }

  // the stairs down from the upper level (two-level towns): chosen now, so lane paving leaves their cells bare
  const stairX = new Set<number>();
  if (U) {
    const road2 = (k: string) => k === 'path' || k === 'square' || k === 'trans';
    const sqMid = square ? Math.round((square.c[0] - X) / BAY - 0.5) : -9;
    const want = (x: number) => road2(kinds[(U - 1) * W + x]) && (road2(kinds[(U - 2) * W + x] ?? '') || x === sqMid);
    let last = -99;
    for (let x = 0; x < W; x++) if ((want(x) && x - last >= 3) || x - last >= 7) { stairX.add(x); last = x; }
  }
  // ---------- ground ----------
  const roadCells: V2[] = [];
  const VAR = ['a', 'a', 'b', 'a', 'c', 'a', 'b', 'a', 'a', 'c'];
  const groundP = (m: string, p: V2, r = 0): Prop => ({ m: `own:${m}`, p, r });
  const aprons: V2[] = [], apronTurns: { p: V2; r: number }[] = [];
  for (const h of houses) for (const p of h.props) {
    const m = /own:door_slice_([lmr])/.exec(p.m);
    if (!m || (p.y ?? 0) > 0.5) continue;
    const kind = /thatch|boarded/.test(h.style) || h.setback ? 'path' : 'flag';
    props.push({ m: `own:apron_${kind}_${m[1]}`, p: p.p, r: p.r });
    aprons.push(p.p); apronTurns.push({ p: p.p, r: p.r ?? 0 });
  }
  {
    const gr = groundFor({ W, H, X, Z, kinds, seed, houseCells: taken, aprons, squareCells: square?.cells, riverCols: river?.cols, streetRows: [HN, HST], gap });
    // a wide street's section (town-reference.md G10): a flagged footway one cell wide along each front, a kerb
    // to the cobbled carriageway; it breaks at the square (the square opens onto the street) and the bridge
    const foot = new Set<number>();
    if (wide) {
      const sqC = new Set((square?.cells ?? []).map((i) => i % W)), rivC = new Set(river?.cols ?? []);
      for (const [y, r, dz] of [[HN, 0, 1], [HN + HST - 1, 180, 0]] as const) for (let x = 0; x < W; x++) {
        if (sqC.has(x) || rivC.has(x)) continue;
        foot.add(y * W + x);
        props.push({ m: `own:kerb_${(x * 7 + seed + y) % 5 === 2 ? 'b' : 'a'}`, p: [X + (x + 0.5) * BAY, Z + (y + dz) * BAY], r });
      }
      // the kerb turns into the square at its corners and stops at the bridge
      for (const y of [HN, HN + HST - 1]) for (let x = 0; x < W; x++) {
        const i = y * W + x; if (!foot.has(i)) continue;
        for (const dx of [-1, 1]) { const j = y * W + x + dx; if (x + dx >= 0 && x + dx < W && !foot.has(j)) props.push({ m: 'own:kerb_a', p: [X + (x + (dx > 0 ? 1 : 0)) * BAY, Z + (y + 0.5) * BAY], r: dx > 0 ? 90 : -90 }); }
      }
    }
    props.push(...gr.props.filter((p) => !(foot.size && /^own:cobble_tile_/.test(p.m) && foot.has(cellOf(p.p)))));
    for (const i of foot) props.push(groundP('ground_flag_tile_a', centre(i), (i % 2) * 90));
    roadCells.push(...gr.roadCells);
  }
  // front yards: a path from the road to the door, a low wall or hedge along the road with the gap at the path
  for (const h of houses) {
    if (!h.setback) continue;
    const doorCell = cellOf(h.door);
    for (const i of h.yard) if (i === doorCell) props.push(groundP(`path_tile_${'abc'[i % 3]}`, centre(i)));
    // the yard strip's road edge, as a run with the door cell left open
    const [nx, nz] = DIRS[h.road];
    const cs = h.yard.map(centre).sort((a, b) => (nx === 0 ? a[0] - b[0] : a[1] - b[1]));
    const edge = (p: V2): V2 => [p[0] + nx * 1.25, p[1] + nz * 1.25];
    const a0 = edge(cs[0]), a1 = edge(cs[cs.length - 1]);
    const along: V2 = nx === 0 ? [1, 0] : [0, 1];
    const p0: V2 = [a0[0] - along[0] * 1.25, a0[1] - along[1] * 1.25], p1: V2 = [a1[0] + along[0] * 1.25, a1[1] + along[1] * 1.25];
    // outside (the road) on the left of travel: left of (ux,uz) is (uz,-ux)
    const fwd = (p1[0] - p0[0]) * nz - (p1[1] - p0[1]) * nx < 0;
    const path: V2[] = fwd ? [p0, p1] : [p1, p0];
    const order = cs.map((c) => cellOf(c));
    const skipSlot = fwd ? order.indexOf(doorCell) : order.length - 1 - order.indexOf(doorCell);
    const kind = /stone|brick/.test(h.style) ? 'lowwall' : 'hedge';
    props.push(...lineRun(kind, path, { skip: [skipSlot], seed: seed + houses.indexOf(h), g: `${kind}-${h.g}` }));
  }
  // fields (gen/fields.ts)
  const fields = kinds.map((k, i) => (k === 'field' ? i : -1)).filter((i) => i >= 0);
  const regions: Town['regions'] = [];
  props.push(...fieldPieces({ W, H, X, Z, kinds, seed, season: o.season ?? 'summer' }, R));
  // the square's paving (gen/paving.ts)
  if (square && !square.hall) props.push(...squarePaving(square, { W, X, Z, seed }, R));   // the hall lays its own floor
  // lanes (gen/paving.ts): surfaces by district; stair cells stay bare
  props.push(...lanePaving({ W, H, X, Z, kinds, seed, district: kinds.map((k, i) => (k === 'path' ? districtAt(X + ((i % W) + 0.5) * BAY) : null)), noTile: [...stairX].map((x) => (U - 1) * W + x) }, R));
  // ground wear (gen/wear.ts): decals at doors, down lanes, by the wall
  {
    const wz0 = Z - (1 + M) * BAY, wx0_ = X - (1 + M) * BAY, wx1_ = X + (W + 1 + M) * BAY, zEnd_ = wz0 + (HN + HST + 2 + M) * BAY;
    props.push(...wearPieces({ W, H, X, Z, kinds, seed, houseCells: taken, doors: apronTurns, wallLine: [[[wx0_, zEnd_], [wx0_, wz0], [wx1_, wz0], [wx1_, zEnd_]]] }, R));
  }
  // water (gen/water.ts)
  const wat = waterPieces({ W, H, X, Z, kinds, seed, houseCells: taken, river }, R);
  props.push(...wat.props);
  // town wall: along the north edge, down both sides past the street, a gatehouse where the street meets each side
  const wz = Z - (1 + M) * BAY, wx0 = X - (1 + M) * BAY, wx1 = X + (W + 1 + M) * BAY, zEnd = wz + (HN + HST + 2 + M) * BAY, zc = Z + (HN + HST / 2) * BAY;
  const wallPath: V2[] = [[wx0, zEnd], [wx0, wz], [wx1, wz], [wx1, zEnd]];
  const leg = zEnd - wz, top = wx1 - wx0;
  // travel runs along the reversed path: up the east leg, west along the top, down the west leg
  const wall = genWall([...wallPath].reverse(), seed + 9, [zEnd - zc + 0.1, leg + top + (zc - wz) + 0.1], 'town-wall');
  // where the river crosses the north wall, B's water gate replaces the three spans over the band
  let wallPieces = wall.pieces;
  if (river) {
    const onNorth = (q: { p: number[] }) => Math.abs(q.p[2] - wz) < 0.01 && Math.abs(q.p[0] - river!.x) < 3.76;
    const span = wallPieces.find((q) => onNorth(q) && /townwall_span/.test(q.m));
    if (span) {
      wallPieces = wallPieces.filter((q) => !(onNorth(q) && /townwall_(span|post)/.test(q.m)));
      props.push({ m: 'own:gate_townwall_water_a', p: [river.x, wz], r: deg(span.r ?? 0), g: 'town-wall' });
      // the band's centre is a span joint, so the four spans over ±5 go and short spans close the ±1.25 left
      for (const sx of [-4.375, 4.375]) props.push({ m: 'own:townwall_span_short_a', p: [river.x + sx, wz], r: deg(span.r ?? 0), g: 'town-wall' });
    }
  }
  for (const p of wallPieces) {
    props.push({ m: p.m, p: [p.p[0], p.p[2]], y: p.p[1], r: deg(p.r ?? 0), g: 'town-wall' });
    if (p.m === 'own:gate_townwall_a') {
      props.push(groundP('ground_passage_cobble_a', [p.p[0], p.p[2]], deg(p.r ?? 0)));   // the floor through it
      if (o.moat) props.push({ m: 'own:gate_townwall_drawbridge_a', p: [p.p[0], p.p[2]], y: p.p[1], r: deg(p.r ?? 0), g: 'town-wall' });   // over B's moat
    }
  }
  // the street runs on through both gatehouses as cobbles, then as a narrower road outside
  const ends = [...Array(M + 1).keys()].flatMap((k) => [-1 - k, W + k]);
  for (let y = HN; y < HN + HST; y++) for (const x of ends) props.push(groundP(`cobble_tile_${VAR[(y + x * 3 + seed) % VAR.length]}`, [X + (x + 0.5) * BAY, Z + (y + 0.5) * BAY]));
  // the street's edges across the lawn between the blocks and the wall (not under the wall)
  for (const x of ends) if (x !== -1 - M && x !== W + M) {
    for (const [z, r] of [[Z + HN * BAY, 0], [Z + (HN + HST) * BAY, 180]] as const) {
      const pe: V2 = [X + (x + 0.5) * BAY, z], e = edgeFor('cobble', pe, r, seed);
      props.push({ ...groundP(e.m, pe, r), ...(e.s ? { s: e.s } : {}) });
    }
  }
  // the landmark slots outside the wall (the landmark recipes are placed in the dressing) and the country
  // round the town (gen/outskirts.ts): roads out of the gates, fields, a stream
  const zc0 = Z + (HN + HST / 2) * BAY, wxa = X - (1 + M) * BAY, wxb = X + (W + 1 + M) * BAY, wza = Z - (1 + M) * BAY;
  const outside: Town['outside'] = [
    { kind: 'chapel', p: [wxa - (o.moat ? 13 : 10), zc0 + 12.5], r: 180, size: [20, 18] },   // with a moat (5.0 wide, 1.25-6.25 out), clear of the west leg's end
    { kind: 'barn', p: [wxb + 11, zc0 + 11.5], r: 180, size: [15, 15] },
    { kind: 'stable', p: [wxb + 23.5, zc0 + 9.5], r: 180, size: [10, 12] },
  ];
  if (R() < 0.75) outside.push({ kind: 'windmill', p: [X + W * BAY * (R() < 0.5 ? 0.22 : 0.78), wza - (o.moat ? 12.5 : 6.0)], r: 0, size: [11, 11] });
  // a ruin (the wall_stone_ruin pieces): a roofless stone house in the fields north of the wall, across from the
  // windmill, in about half the towns (its own stream)
  { const RR = rng(seed * 313 + 17), mill = outside.find((q) => q.kind === 'windmill');
    if (RR() < 0.5) outside.push({ kind: 'ruin', p: [X + W * BAY * (mill ? (mill.p[0] < X + W * BAY / 2 ? 0.7 : 0.3) : 0.3), wza - (o.moat ? 14 : 9.5)], r: RR() < 0.5 ? 0 : 180, size: [13, 11] }); }
  if (river) outside.push({ kind: 'watermill', p: [river.x + 8.5, Z + H * BAY + 7], r: 0, size: [14, 12] });
  const size: V2 = [W * BAY + 110, H * BAY + 90];   // deep enough for B's country north and south
  const osk = outskirtsPieces({ X, Z, W, H, seed, season: o.season ?? 'summer', ground: [-size[0] / 2, -size[1] / 2, size[0] / 2, size[1] / 2], wall: [wxa, wza, wxb, wza + (HN + HST + 2 + M) * BAY],
    gates: [{ p: [wxa, zc0], out: [-1, 0] }, { p: [wxb, zc0], out: [1, 0] }], landmarks: outside, river: river ? { x: river.x } : null, moat: !!o.moat }, R);
  props.push(...osk.props);
  // open cells: grass, not a house, not a yard strip, not beside a door
  const open = kinds.map((k, i) => (k === 'grass' && !taken.has(i) && !yardOf.has(i) ? i : -1)).filter((i) => i >= 0);
  const mid: V2 = [0, zc - 2.0];   // the far half of the street: the near houses can hide the near half
  // ---- lift the upper level and build its edge ----
  let levels: Town['levels'] = [];
  let finalProps = props;
  if (U) {
    const ux0 = X, ux1 = X + W * BAY, uz0 = Z - M * BAY, uz1 = Z + U * BAY;
    levels = [{ rect: [ux0, uz0, ux1, uz1], y: LV }];
    finalProps = liftUpper(props, levels[0]);
    // retaining edges on every side of the upper level that drops, stairs where something below
    // meets the walk, corners at the four outer corners
    const edge = (m: string, p: V2, dx: number, dz: number) => finalProps.push({ m: `own:${m}`, p, r: deg(Math.atan2(-dx, -dz)), g: 'terrace' });
    const lowCell = (x: number) => ix(x, U);
    let stairs = 0;
    for (let x = 0; x < W; x++) {
      const p: V2 = [X + (x + 0.5) * BAY, uz1];
      if (taken.has(lowCell(x))) continue;                      // a lower house's back wall does the retaining
      if (stairX.has(x)) { edge('step_flight8_in_a', p, 0, 1); stairs++; continue; }
      const v = 'abcab'[(x * 3 + seed) % 5];
      edge(`edge_retain_h12_${v}`, p, 0, 1);
      if ((x + seed) % 4 === 1) finalProps.push({ m: `own:${(x + seed) % 8 === 1 ? 'edge_retain_planter_a' : 'edge_retain_parapet_a'}`, p, r: deg(Math.atan2(0, -1)), g: 'terrace' });
    }
    for (let z = uz0 + 1.25; z < uz1; z += 2.5) { edge(`edge_retain_h12_${'abc'[Math.round(z) % 3 < 0 ? 0 : Math.round(z) % 3]}`, [ux0, z], -1, 0); edge(`edge_retain_h12_${'bca'[Math.abs(Math.round(z)) % 3]}`, [ux1, z], 1, 0); }
    for (let x = ux0 + 1.25; x < ux1; x += 2.5) edge(`edge_retain_h12_${'cab'[Math.abs(Math.round(x)) % 3]}`, [x, uz0], 0, -1);
    const OUTC: [V2, number][] = [[[ux0, uz0], -90], [[ux1, uz0], 180], [[ux1, uz1], 90], [[ux0, uz1], 0]];
    for (const [p, r] of OUTC) finalProps.push({ m: 'own:edge_retain_h12_corner_out_a', p, r, g: 'terrace' });
    if (!stairs) gap('no stair down from the upper level');
    // a stair is cut into the walk cell above it: that cell has no tile
    const cut = finalProps.filter((p) => p.m === 'own:step_flight8_in_a').map((p) => [p.p[0], p.p[1] - 1.25] as V2);
    levels[0].holes = cut.map(([cx, cz]) => [[cx - 1.25, cz - 1.25], [cx + 1.25, cz - 1.25], [cx + 1.25, cz + 1.25], [cx - 1.25, cz + 1.25]] as V2[]);   // the raised lawn opens over each stair
    finalProps = finalProps.filter((p) => !(/^own:(path_tile|cobble_tile|ground_cobble_path)/.test(p.m) && cut.some((c) => Math.abs(c[0] - p.p[0]) < 0.01 && Math.abs(c[1] - p.p[1]) < 0.01)));
  }
  // where feet and wheels clear snow (winter): two wheel tracks down the street, footpaths along
  // both house fronts, a patch at every door, the middle of every lane and the square
  const trodden: Town['trodden'] = { rects: [], circles: [] };
  {
    const zN = Z + HN * BAY, zS = Z + (HN + HST) * BAY, zc = (zN + zS) / 2, xa = X - (1 + M) * BAY - 8, xb = X + (W + 1 + M) * BAY + 8;
    trodden.rects.push([xa, zc - 1.6, xb, zc - 0.9], [xa, zc + 0.9, xb, zc + 1.6], [xa, zN + 0.2, xb, zN + 1.3], [xa, zS - 1.3, xb, zS - 0.2]);
    for (const a of apronTurns) trodden.circles.push([a.p[0], a.p[1], 1.6]);
    kinds.forEach((k, i) => { if (k === 'path' || k === 'trans' || k === 'quay') { const c = centre(i); trodden.circles.push([c[0], c[1], 1.0]); } });
    if (square) trodden.circles.push([square.c[0], square.c[1], 3.5]);
  }
  // the camera's side of the street: no trees, nothing growing over 1.2 (CRITIQUE §4.3)
  finalProps = dropPoorPosts(clearStreetFront(finalProps, { Z, HN, HST }), { X, W, districts: dOrder });   // CRITIQUE §4.3, §6
  return { trodden, seed, W, H, X, Z, kinds, houses, props: finalProps, fields, regions, roadCells, open, gaps, focus: mid, districts: dOrder, room: M, HN, HST, aprons, water: [...wat.regions, ...osk.water], square, church, inn, manor, river, levels, season: o.season ?? 'summer', size, outside, extraWater: [] };

}


/** A stone house (the wall_ashlar pieces, kit 1.3+): swap a house4's timber bays for dressed-stone ones, bay for bay,
 *  ground and flush upper storeys, keeping the window inserts, shutters, lights and door leaves; corners get quoins.
 *  stepped: its 7.5-span gable ends become crow-stepped masonry gables (gable_stepped_s75_a). Local props in,
 *  local props out (before the style suffix). */
export function ashlarHouse(ps: Prop[], stepped = false): Prop[] {
  const nm = (p: Prop) => p.m.startsWith('own:') ? p.m.slice(4).split('#')[0] : '';
  const sf = (p: Prop) => (p.m.includes('#') ? '#' + p.m.split('#').slice(1).join('#') : '');   // a row unit's style suffix rides along
  const key = (p: Prop) => `${p.p[0].toFixed(2)},${p.p[1].toFixed(2)},${(p.y ?? 0).toFixed(1)}`;
  const bays = new Map<string, Prop[]>();
  for (const p of ps) if (/^(wall_frame_(post|plates)|plinth_rubble|infill_|hole_window|stain_|wall_frame_brace)/.test(nm(p))) bays.set(key(p), [...(bays.get(key(p)) ?? []), p]);
  const drop = new Set<Prop>(), add: Prop[] = [];
  for (const group of bays.values()) {
    const fr = group.find((p) => /^wall_frame_(post|plates)/.test(nm(p))); if (!fr) continue;
    const up = /_u$|_u_/.test(nm(fr)) || fr.layer === 'upper', win = group.some((p) => /^hole_window/.test(nm(p)));
    for (const p of group) drop.add(p);
    add.push({ ...fr, m: `own:wall_ashlar${up ? '_u' : ''}${win ? '_window' : ''}_a${sf(fr)}` });
  }
  return ps.filter((p) => !drop.has(p)).concat(add).map((p) => {
    const n = nm(p);
    if (/^door_slice_[lmr]$/.test(n)) return { ...p, m: `own:wall_ashlar_door_${n.slice(-1)}${sf(p)}` };
    if (n === 'wall_corner_out_a' || n === 'wall_corner_out_stone_a') return { ...p, m: `own:wall_corner_out_ashlar_a${sf(p)}` };
    if (n === 'wall_corner_out_u_a') return { ...p, m: `own:wall_corner_out_ashlar_u_a${sf(p)}` };
    if (stepped && n === 'roof_gable40_s75_end') return { ...p, m: `own:gable_stepped_s75_a${sf(p)}` };
    return p;
  });
}
/** Four-view facades (visibility.md rule 5): a back or end wall facing a road, court or yard has at least one
 *  opening per two bays and never two blank bays side by side; blank sides only against a neighbour (within
 *  2.5) or the town wall. Takes the drawn segments and fixes them up without drawing again, so seeds keep
 *  their other draws. */
export function openSide(segs: string[], against: boolean): string[] {
  if (against || !segs.length) return segs;
  const out = segs.map((x, j) => (x === 'solid' && j > 0 && segs[j - 1] === 'solid' ? 'window' : x));
  for (let j = 1; j < out.length; j++) if (out[j] === 'solid' && out[j - 1] === 'solid') out[j] = 'window';
  if (out.every((x) => x === 'solid')) out[Math.floor(out.length / 2)] = 'window';
  return out;
}
/** The plaster tint (CRITIQUE.md section 2): bone on about 60% of houses; otherwise one of the style's other
 *  swatch tints (skin and steel on the calmer plaster2 drawing) that no neighbour already wears (near: the
 *  tints of the houses round it). Exported for B's villages. */
export function plasterPick(SW: { plaster: string[] }, R: () => number, near: string[] = []): string {
  // exactly one draw from the caller's stream, as the old pick(SW.plaster) took, so nothing after it shifts;
  // the choice itself runs on a private stream seeded from that draw
  const RP = rng(Math.floor(R() * 2147483647) ^ 0x5bd1e995);
  if (RP() < 0.6) return 'bone';
  const opts = SW.plaster.filter((p) => p !== 'bone' && !near.includes(p));
  return opts.length ? opts[Math.floor(RP() * opts.length)] : 'bone';
}
/** A house's colours (exported for B's villages): plaster, paint and door from its style's swatch,
 *  a roof material from the district's pool part of the time, and the key suffix that applies them
 *  (append to every world-kit piece of the house). */
export function houseColour(style: string, R: () => number, district?: string, near: string[] = []): { suffix: string; colour: { p: string; s: string; d: string; r?: string } } {
  const SW = STYLE_GEOM[style].swatch, D = district ? DISTRICTS[district] : undefined;
  const pick = <T,>(xs: T[]) => xs[Math.floor(R() * xs.length)];
  const colour = { p: plasterPick(SW, R, near), s: pick(SW.paint), d: pick(SW.door), r: !D || STYLE_GEOM[style].finish === 'thatch' || R() < 0.4 ? '' : pick(D.roofs) };
  return { colour, suffix: `#${style}~p=${colour.p},s=${colour.s},d=${colour.d}${colour.r ? ',r=' + colour.r : ''}` };
}
/** Put a house built at the origin (front +Z, ridge along X, as house4/house2/houseL build it) on a
 *  plot of grid cells (exported for B's villages). rect: cells x, y, w, h on a grid with its north-west
 *  corner at (X, Z); road: the plot side the front faces; gable: the house's right end (+X) faces the
 *  road instead, as town.ts turns gable-fronted houses. Returns the placed props and the turn (deg). */
export function onPlot(local: Prop[], rect: { x: number; y: number; w: number; h: number }, road: Side, grid: { X: number; Z: number }, gable = false): { props: Prop[]; turn: number; centre: V2 } {
  const [nx, nz] = DIRS[road];
  const cx = grid.X + (rect.x + rect.w / 2) * BAY, cz = grid.Z + (rect.y + rect.h / 2) * BAY;
  const turn = gable ? deg(Math.atan2(-nz, nx)) : deg(Math.atan2(nx, nz));
  return { props: placeProps(local, cx, cz, turn), turn, centre: [cx, cz] };
}
/** Ground for a settlement's cell grid (exported for B's villages): cobble tiles on 'street' and
 *  'square' cells (except a square paved by paving.ts), the cobble-to-path tile on 'trans' cells,
 *  grass edges wherever a road cell meets lawn (not a house, not under an apron), seams where a lane
 *  meets cobbles side-on, and edge corners at grid points. 'path' and 'quay' cells get no tiles here
 *  (lanePaving and water.ts pave them). streetRows: [first row, count] of a main street that runs
 *  out through the grid's east and west ends (no edges there). */
export function groundFor(L: { W: number; H: number; X: number; Z: number; kinds: string[]; seed: number; houseCells: Set<number>; aprons: V2[]; squareCells?: number[]; riverCols?: number[]; streetRows?: [number, number]; gap?: (k: string) => void }): { props: Prop[]; roadCells: V2[] } {
  const { W, H, X, Z, kinds, seed, aprons } = L, taken = L.houseCells, props: Prop[] = [], roadCells: V2[] = [];
  const [HN, HST] = L.streetRows ?? [-99, 0];
  const square = L.squareCells ? { cells: L.squareCells } : null, river = L.riverCols ? { cols: L.riverCols } : null;
  const ix = (x: number, y: number) => (x < 0 || y < 0 || x >= W || y >= H ? -1 : y * W + x);
  const kindAt = (x: number, y: number) => { const i = ix(x, y); return i < 0 ? null : kinds[i]; };
  const isRoad = (k: string | null) => k === 'path' || k === 'square' || k === 'trans' || k === 'street' || k === 'quay';
  const cobble = (k: string | null) => k === 'square' || k === 'street';
  const centre = (i: number): V2 => [X + ((i % W) + 0.5) * BAY, Z + (Math.floor(i / W) + 0.5) * BAY];
  const VAR = ['a', 'a', 'b', 'a', 'c', 'a', 'b', 'a', 'a', 'c'];
  const groundP = (m: string, p: V2, r = 0): Prop => ({ m: `own:${m}`, p, r });
  void L.gap;
  kinds.forEach((k, i) => {
    const c = centre(i), x = i % W, y = Math.floor(i / W);
    const onBridge = k === 'street' && !!river && river.cols.includes(i % W);   // B's bridge is the deck there
    if (onBridge) { roadCells.push(c); return; }
    if (cobble(k) && !square?.cells.includes(i)) props.push(groundP(`cobble_tile_${VAR[(i * 7 + seed) % VAR.length]}`, c));
    else if (k === 'path') { /* lanes: B's lanePaving() */ }
    if (k === 'quay') { roadCells.push(c); return; }   // B's quay street
    else if (k === 'trans') {
      // cobble half toward the square
      const toSq = (Object.keys(DIRS) as Side[]).find((s) => { const [dx, dz] = DIRS[s]; return cobble(kindAt(x + dx, y + dz)); }) ?? 'N';
      const [dx, dz] = DIRS[toSq];
      props.push(groundP('ground_cobble_path_a', c, deg(Math.atan2(-dx, -dz))));
    }
    if (!isRoad(k)) return;
    roadCells.push(c);
    // edges: wherever this road cell meets lawn (not a house wall, not under an apron)
    for (const s of Object.keys(DIRS) as Side[]) {
      const [dx, dz] = DIRS[s], nk = kindAt(x + dx, y + dz), ni = ix(x + dx, y + dz);
      if (isRoad(nk)) {
        // a lane meeting cobbles side-on (not through a transition tile): the seam piece, cobbles on its -Z
        if (k === 'path' && cobble(nk)) props.push(groundP(`edge_cobble_path_${(i + s.charCodeAt(0)) % 2 ? 'b' : 'a'}`, [c[0] + dx * 1.25, c[1] + dz * 1.25], deg(Math.atan2(-dx, -dz))));
        continue;
      }
      if (ni >= 0 && (taken.has(ni) || kinds[ni] === 'river')) continue;   // houses and B's banks close those edges
      const e: V2 = [c[0] + dx * 1.25, c[1] + dz * 1.25];
      if (aprons.some((a) => Math.hypot(a[0] - e[0], a[1] - e[1]) < 1.6)) continue;
      if (k === 'street' && ni < 0 && (s === 'E' || s === 'W')) continue;   // the street runs on through the gates
      const surf = cobble(k) ? 'cobble' : 'path';
      const ge = edgeFor(surf, e, deg(Math.atan2(-dx, -dz)), L.seed);   // gen/edges.ts: wandering edges, neighbours differ
      props.push({ ...groundP(ge.m, e, deg(Math.atan2(-dx, -dz))), ...(ge.s ? { s: ge.s } : {}) });
    }
  });
  // corners of the grass edges, at every grid point (families/ground/README.md): one road cell of four
  // is an outer corner, one lawn cell of four an inner one (a lane junction). Points touching a house,
  // an apron or the street's open ends are left alone.
  const OUT: Record<string, number> = { '-1,1': 0, '1,1': 90, '1,-1': 180, '-1,-1': -90 };
  const IN: Record<string, number> = { '1,-1': 0, '-1,-1': 90, '-1,1': 180, '1,1': -90 };
  const roadish = (x: number, y: number) => isRoad(kindAt(x, y)) || (kindAt(x, y) === null && y >= HN && y < HN + HST);
  for (let py = 0; py <= H; py++) for (let px = 0; px <= W; px++) {
    const q = [[-1, -1], [0, -1], [-1, 0], [0, 0]].map(([ox, oy]) => ({ x: px + ox, y: py + oy, ox, oy }));
    if (q.some((c) => kindAt(c.x, c.y) === 'quay' || kindAt(c.x, c.y) === 'river')) continue;
    if (q.some((c) => taken.has(ix(c.x, c.y)) || kindAt(c.x, c.y) === 'field')) continue;
    const pt: V2 = [X + px * BAY, Z + py * BAY];
    if (aprons.some((a) => Math.hypot(a[0] - pt[0], a[1] - pt[1]) < 1.9)) continue;
    const roads = q.filter((c) => roadish(c.x, c.y)), lawns = q.filter((c) => !roadish(c.x, c.y));
    const quad = (c: { ox: number; oy: number }) => `${c.ox === 0 ? 1 : -1},${c.oy === 0 ? 1 : -1}`;
    const surf = (cs: typeof q) => (cs.every((c) => cobble(kindAt(c.x, c.y)) || kindAt(c.x, c.y) === null) ? 'cobble' : 'path');
    if (roads.length === 1) props.push(groundP(`edge_${surf(roads)}_grass_corner_out_a`, pt, OUT[quad(roads[0])]));
    else if (lawns.length === 1 && roads.length === 3) props.push(groundP(`edge_${surf(roads)}_grass_corner_in_a`, pt, IN[quad(lawns[0])]));
  }
  return { props, roadCells };
}
/** Raise everything standing inside a level's rect by its height (props, lights). Ground edge pieces
 *  lying on the rect's border are dropped: the retaining walls replace them. */
export function liftUpper(ps: Prop[], L: { rect: [number, number, number, number]; y: number }): Prop[] {
  const [x0, z0, x1, z1] = L.rect, e = 0.01;
  const inside = (x: number, z: number) => x > x0 - e && x < x1 + e && z > z0 - e && z < z1 - e;
  const onBorder = (x: number, z: number) => (Math.abs(x - x0) < e || Math.abs(x - x1) < e || Math.abs(z - z0) < e || Math.abs(z - z1) < e);
  return ps.flatMap((p) => {
    if (/^own:(edge_(cobble|path|verge|field)|kerb)/.test(p.m) && inside(p.p[0], p.p[1] + 0.02) && onBorder(p.p[0], p.p[1])) return [];
    if (!inside(p.p[0], p.p[1]) || p.g === 'town-wall') return [p];
    return [{ ...p, y: (p.y ?? 0) + L.y, pl: p.pl ? [p.pl[0], p.pl[1] + L.y, p.pl[2]] as [number, number, number] : undefined }];
  });
}
/** Dressing from the kit index: attachments, prop clusters, sets, vegetation. */
export function dressTown(t: Town, meta: any): Prop[] {
  const R = rng(t.seed * 17 + 5);
  const out: Prop[] = [];
  const has = (n: string) => !!meta.pieces[n];
  const att = t.houses.flatMap((h, i) => decorate(h.props, { seed: t.seed + i, trade: h.trade, theme: h.theme, season: t.season } as any).slice(h.props.length));
  out.push(...att);
  // guild banners (town-reference.md G4: flags at right angles to the fronts, so the views where a street's fronts
  // are edge-on still carry colour): on about one two-storey house in three facing the main street or the square, at
  // an upper bay away from the door, 1.0 above the upper sill. A trade house flies its trade's sign.
  if (t.HST >= 6 && has('guild_banner_a')) {
    const SIGN: Record<string, string> = { smith: 'anvil', carpenter: 'quill', wheelwright: 'star', farm: 'scales', market: 'scales', cellar: 'flask' };
    t.houses.forEach((h, i) => {
      if (h.storeys < 2 || rng(t.seed * 977 + i * 31)() >= 0.45) return;
      const [dx, dz] = DIRS[h.road], fx = h.door[0] + dx * 2, fz = h.door[1] + dz * 2;
      const k = t.kinds[Math.floor((fz - t.Z) / BAY) * t.W + Math.floor((fx - t.X) / BAY)];
      if (k !== 'street' && k !== 'square') return;
      const ups = h.props.filter((p) => /^own:wall_(frame_post_u|ashlar_u)/.test(p.m) && (p.y ?? 0) < 4 && (() => { const th = ((p.r ?? 0) * Math.PI) / 180; return Math.abs(-Math.sin(th) - dx) < 0.1 && Math.abs(-Math.cos(th) - dz) < 0.1; })());
      const far = ups.sort((a, b) => Math.hypot(b.p[0] - h.door[0], b.p[1] - h.door[1]) - Math.hypot(a.p[0] - h.door[0], a.p[1] - h.door[1]))[0];
      if (!far || Math.hypot(far.p[0] - h.door[0], far.p[1] - h.door[1]) < 2.4) return;
      const sign = SIGN[h.trade ?? h.theme] ?? ['', 'swords', 'shears', 'hide'][(t.seed + i) % 4];
      out.push({ m: `own:guild_banner_${sign ? sign + '_' : ''}a`, p: far.p, y: (far.y ?? 0) + 2.7, r: far.r, g: h.g, layer: 'upper' } as Prop);
    });
  }
  const themes: Record<string, string> = {};
  for (const h of t.houses) themes[h.g] = h.theme;
  const density: Record<string, number> = {}, trades: Record<string, string> = {};
  const roads: Record<string, [number, number]> = { };
  for (const h of t.houses) { density[h.g] = h.clutter; if (h.trade) trades[h.g] = h.trade; roads[h.g] = DIRS[h.road]; }
  const roadAt = (x: number, z: number) => { const cx = Math.floor((x - t.X) / BAY), cy = Math.floor((z - t.Z) / BAY); if (cx < 0 || cy < 0 || cx >= t.W || cy >= t.H) return false; const k = t.kinds[cy * t.W + cx]; return k === 'path' || k === 'square' || k === 'trans' || k === 'street' || k === 'quay'; };
  out.push(...dressStreet(t.houses.flatMap((h) => h.props), meta, { seed: t.seed + 11, lanterns: false, besideDoor: 0, occupied: att, themes, density, trades, roads, doors: t.houses.map((h) => h.door), roadAt }));
  const doors = t.houses.map((h) => h.door);
  const clearOfDoors = (p: V2, r: number) => doors.every((d) => Math.hypot(d[0] - p[0], d[1] - p[1]) > r);
  const centre = (i: number): V2 => [t.X + ((i % t.W) + 0.5) * BAY, t.Z + (Math.floor(i / t.W) + 0.5) * BAY];
  const used: V2[] = [];
  // everything already standing on the ground (dressStreet's clusters, decorate's woodsheds and
  // benches, the sets, landmark yards), with a radius from its footprint, so later placements see it
  const radOf = (m: string) => { const pc = meta.pieces[m.slice(4).split('#')[0].split('@')[0]]; const f = pc?.footprint ?? (pc?.size ? [pc.size[0], pc.size[0]] : null); return f ? Math.max(f[0], f[1]) / 2 : 0.35; };
  const occupied = (p: V2, r: number) => out.every((q) => !q.m.startsWith('own:') || (q.y ?? 0) > 0.8 || Math.hypot(q.p[0] - p[0], q.p[1] - p[1]) > r * 0.6 + radOf(q.m));
  const gatesAt: V2[] = [];   // the church's gate (filled once it's placed): no lamp or tree in its opening
  const free = (p: V2, r: number) => gatesAt.every((g) => Math.hypot(g[0] - p[0], g[1] - p[1]) > r + 2.0) && clearOfDoors(p, r + 1.2) && used.every((u) => Math.hypot(u[0] - p[0], u[1] - p[1]) > r + 1.5) && occupied(p, r);
  // square: a stall and a well; with no square, the well goes in an open cell by a lane
  // squares first, then the street's middle rows (a market in the road, as in street2)
  const sq = [...t.kinds.map((k, i) => (k === 'square' && !t.square?.cells.includes(i) ? i : -1)).filter((i) => i >= 0).sort(() => R() - 0.5),
    ...t.kinds.map((k, i) => (k === 'street' && t.kinds[i - t.W] === 'street' && t.kinds[i + t.W] === 'street' ? i : -1)).filter((i) => i >= 0).sort(() => R() - 0.5)];
  const sets: [string[], number][] = [[['stall_frame_a', R() < 0.5 ? 'stall_cloth_red_a' : 'stall_cloth_blue_a', R() < 0.5 ? 'stall_goods_produce_a' : 'stall_goods_pots_a'], 1.6], [['well_base_a', 'well_frame_a', 'well_bucket_a'], 1.3]];
  // the square's own area (a band in the street on two-level towns) is the square recipe's: keep the sets off it
  const SA = t.square ? squareArea(t.square.c, t.square.w, t.square.h) : null;
  const inSquare = (p: V2, r: number) => !!SA && Math.abs(p[0] - SA.c[0]) < SA.w / 2 + r && Math.abs(p[1] - SA.c[1]) < SA.h / 2 + r;
  // CRITIQUE §7.1: the sets go on squares only, never the street's middle. The old placement runs first for its
  // random draws and is undone (its spot and pieces kept for the goods' draws below), so everything dressed
  // after it draws as it did; the new placement draws from its own generator (LS).
  const setTurn: number[] = [], ghostSet: Prop[] = [], newSet: Prop[] = [];
  let oldSpot: V2 | null = null, stallAt: { p: V2; turn: number } | null = null;
  {
    const um = used.length, om = out.length;
    for (const [parts, r] of sets) {
      const spot = sq.map(centre).find((p) => free(p, r) && !inSquare(p, r));
      if (spot) { const ps = placeSet(meta, parts, spot[0], spot[1], Math.floor(R() * 4) * 90 + (R() - 0.5) * 20); out.push(...ps); ghostSet.push(...ps); used.push(spot); oldSpot ??= spot; }
    }
    out.length = om; used.length = um;
  }
  const LS = rng(t.seed * 67 + 13);
  for (const [parts, r] of sets) {
    const spot = sq.filter((i) => t.kinds[i] === 'square').map(centre).find((p) => free(p, r) && !inSquare(p, r));
    if (spot) { const turn = Math.floor(LS() * 4) * 90 + (LS() - 0.5) * 20, ps = placeSet(meta, parts, spot[0], spot[1], turn); out.push(...ps); newSet.push(...ps); used.push(spot); setTurn.push(turn); if (parts[0] === 'stall_frame_a') stallAt = { p: spot, turn }; }
  }
  const newSpots = setTurn.length;
  // the wide street's middle (gen/streetrib.ts): stalls, an avenue, carts, by district; later dressing keeps clear
  for (const p of streetRib(t, meta)) { out.push(p); if (/stall_double|tree_planter|cart_a|trough_horse/.test(p.m)) used.push(p.p); }

  // a cart at a lane's dead end, or beside a lane in an open cell
  const ends = t.kinds.map((k, i) => i).filter((i) => t.kinds[i] === 'path' && [[0, -1], [1, 0], [0, 1], [-1, 0]].filter(([dx, dz]) => { const x = (i % t.W) + dx, y = Math.floor(i / t.W) + dz; const k = x >= 0 && y >= 0 && x < t.W && y < t.H ? t.kinds[y * t.W + x] : null; return k === 'path' || k === 'square' || k === 'trans' || k === 'street'; }).length === 1);
  const cartAt = ends.map(centre).find((p) => free(p, 1.5)) ?? t.open.map(centre).find((p) => free(p, 1.5));
  if (cartAt) { out.push(...placeSet(meta, ['cart_a', R() < 0.5 ? 'cart_load_hay_a' : 'cart_load_sacks_a'], cartAt[0], cartAt[1], Math.floor(R() * 4) * 90)); used.push(cartAt); }   // square to the lane (§7.2)
  // the square's furnishing (C's squareRecipe), from its district
  // C's landmark recipes in the slots composeTown chose outside the wall
  for (const L of t.outside) {
    if (L.kind === 'chapel') out.push(...chapel(L.p, L.r, R));
    else if (L.kind === 'barn') out.push(...barn(L.p, L.r, R));
    else if (L.kind === 'stable') out.push(...stable(L.p, L.r, R));
    else if (L.kind === 'windmill') out.push(...windmill(L.p, L.r, R));
    else if (L.kind === 'ruin') out.push(...ruin(L.p, L.r, rng(t.seed * 331 + 3)));
    else if (L.kind === 'watermill') { const wm = watermill(L.p, L.r, R); out.push(...wm.props); t.extraWater = wm.water; }
  }
  if (t.church) { const ch = church(t.church.c, 0, R, R() < 0.5 ? 'spire' : 'pyramid'); out.push(...ch); used.push(t.church.c); for (const p of ch) if (/lychgate/.test(p.m)) { used.push(p.p); gatesAt.push(p.p); } }   // the gate's spot stays clear of later trees and posts
  if (t.inn) { out.push(...coachingInn(t.inn.c, 0, R)); used.push(t.inn.c); }
  if (t.manor) { out.push(...manor(t.manor.c, 0, R)); used.push(t.manor.c); }
  if (t.square?.hall) { out.push(...marketHall(t.square.c, 0, R, 4, t.houses.map((h) => h.door))); used.push(t.square.c); }
  else if (t.square) {
    const kind = (['market', 'market', 'fountain', 'close'] as const)[Math.floor(R() * 4)];
    const rec: Prop[] = (squareRecipe as any)(kind, t.square.c, t.square.w, t.square.h, R, t.season, t.houses.map((h) => h.door));
    if (t.HST >= 6) {
      // the wide town's square is the recipe's: wall clusters inside its area go; the recipe keeps out of houses and
      // off the church's gate (its corner lamps and the cart beside it were laid out for a 10 x 10 square)
      const houseCell = new Set(t.houses.flatMap((h) => h.cells)), gates = out.filter((p) => /lychgate/.test(p.m)).map((p) => p.p);
      const inSq = (p: V2) => !!SA && Math.abs(p[0] - SA.c[0]) < SA.w / 2 + 0.3 && Math.abs(p[1] - SA.c[1]) < SA.h / 2 + 0.6;   // to the walls round it
      for (let i = out.length - 1; i >= 0; i--) if (!out[i].g && (out[i].y ?? 0) < 0.5 && inSq(out[i].p) && /^own:(crate|barrel|sack|basket|bench|planter|pot_|log|woodpile|cart|goods|bucket|jar)/.test(out[i].m)) out.splice(i, 1);
      const cellAt = (p: V2) => Math.floor((p[1] - t.Z) / BAY) * t.W + Math.floor((p[0] - t.X) / BAY);
      out.push(...rec.filter((p) => !houseCell.has(cellAt(p.p)) && t.kinds[cellAt(p.p)] !== 'landmark' && gates.every((g) => Math.hypot(g[0] - p.p[0], g[1] - p.p[1]) > 2.4)));
    } else out.push(...rec);
    used.push(t.square.c);
  }
  // the old goods ring round the first used spot, replayed for its draws only (CRITIQUE §7.2 placement below)
  {
    const old0 = oldSpot ?? used[newSpots];
    const occOld = (p: V2, r: number) => [...out.filter((q) => !newSet.includes(q)), ...ghostSet].every((q) => !q.m.startsWith('own:') || (q.y ?? 0) > 0.8 || Math.hypot(q.p[0] - p[0], q.p[1] - p[1]) > r * 0.6 + radOf(q.m));
    if (old0) for (const n of ['basket_apples_a', 'crate_shallow_cabbages_a', 'sack_open_a']) {
      const a = R() * 6.28, p: V2 = [old0[0] + Math.cos(a) * 2.3, old0[1] + Math.sin(a) * 2.3];
      const ci = Math.floor((p[1] - t.Z) / BAY) * t.W + Math.floor((p[0] - t.X) / BAY);
      if (has(n) && clearOfDoors(p, 1.2) && occOld(p, 1.0) && !inSquare(p, 0.5) && !t.houses.some((h) => h.cells.includes(ci))) R();
    }
  }
  // market goods set down in a row in front of the stall, square to it (CRITIQUE §7.2)
  if (stallAt) for (const [k, n] of ['basket_apples_a', 'crate_shallow_cabbages_a', 'sack_open_a'].entries()) {
    const tr = (stallAt.turn * Math.PI) / 180, fx = -Math.sin(tr), fz = -Math.cos(tr), ax = Math.cos(tr), az = -Math.sin(tr);   // its front (-Z) and along (+X)
    const a = (k - 1) * 0.75 + (LS() - 0.5) * 0.1, p: V2 = [stallAt.p[0] + fx * 1.25 + ax * a, stallAt.p[1] + fz * 1.25 + az * a];
    const ci = Math.floor((p[1] - t.Z) / BAY) * t.W + Math.floor((p[0] - t.X) / BAY);
    if (has(n) && clearOfDoors(p, 1.2) && occupied(p, 1.0) && !inSquare(p, 0.5) && !t.houses.some((h) => h.cells.includes(ci))) out.push({ m: `own:${n}`, p, r: stallAt.turn + (LS() - 0.5) * 20 });
  }

  // street furniture (gen/furniture.ts)
  const clear = (p: V2, r: number) => gatesAt.every((g) => Math.hypot(g[0] - p[0], g[1] - p[1]) > r + 2.0) && clearOfDoors(p, r) && t.aprons.every((a) => Math.hypot(a[0] - p[0], a[1] - p[1]) > r) && used.every((u) => Math.hypot(u[0] - p[0], u[1] - p[1]) > 1.6) && occupied(p, r);
  out.push(...streetFurniture(t, meta, R, clear, used));
  // yards (gen/greenery.ts): trees, bushes, rocks, heaps, tufts in open cells
  out.push(...yardGreenery(t, meta, R, free, used));
  const lifted = dropPoorPosts(clearStreetFront(t.levels.reduce((ps, L) => liftUpper(ps, L), out), t, meta), t);   // CRITIQUE §4.3, §6
  return lifted.filter((p) => !p.m.startsWith('own:') || has(p.m.slice(4).split('#')[0].split('@')[0]));
}

/** A ruin: a roofless stone house 10 x 7.5, its bays broken (wall_stone_ruin_a/b/c), corners knocked down, a doorway
 *  gap with fallen blocks, rubble heaps inside and out, a sapling growing in it. */
function ruin(c: V2, r: number, R: () => number): Prop[] {
  const w = 10, d = 7.5, g = `ruin@${c[0]},${c[1]}`, out: Prop[] = [];
  const bay = () => `own:wall_stone_ruin_${'abcbc'[Math.floor(R() * 5)]}`;
  const gap = Math.floor(R() * 3);
  for (let j = 0; j < 3; j++) {
    if (j === gap) { out.push({ m: 'own:rubble_block_a', p: [-w / 2 + 2.5 + j * 2.5 + (R() - 0.5), d / 2 + 0.6], r: R() * 360 }); continue; }   // the doorway, open
    out.push({ m: bay(), p: [-w / 2 + 2.5 + j * 2.5, d / 2], r: 180, g });
  }
  for (let j = 0; j < 3; j++) out.push({ m: bay(), p: [w / 2 - 2.5 - j * 2.5, -d / 2], r: 0, g });
  for (let j = 0; j < 2; j++) out.push({ m: bay(), p: [w / 2, d / 2 - 2.5 - j * 2.5], r: -90, g }, { m: bay(), p: [-w / 2, -d / 2 + 2.5 + j * 2.5], r: 90, g });
  for (const [sx, sz, rr] of [[1, 1, -90], [-1, 1, 180], [-1, -1, 90], [1, -1, 0]] as const) out.push({ m: 'own:wall_corner_out_stone_ruin_a', p: [sx * w / 2, sz * d / 2], r: rr, g });
  out.push({ m: `own:rubble_heap_${'abc'[Math.floor(R() * 3)]}`, p: [-1.8 + R(), -1.2 + R() * 0.6], r: R() * 360 },
    { m: `own:rubble_heap_${'abc'[Math.floor(R() * 3)]}`, p: [w / 2 + 1.5, -d / 2 + 1 + R() * 2], r: R() * 360 },
    { m: 'own:rubble_block_b', p: [-w / 2 - 0.9, 1 + R()], r: R() * 360 },
    { m: 'own:tree_sapling_oak_a', p: [2.2, 0.8], r: R() * 360 });
  return placeProps(out, c[0], c[1], r);
}
/** The generator's kit gaps for this town, as lines. */
export function gapList(t: Town): string[] {
  return [...t.gaps.entries()].sort((a, b) => b[1] - a[1]).map(([k, n]) => `${k} (${n}×)`);
}

/** Colourways for a whole town's props (kit.json `colourways`, CONVENTIONS.md "Colourways"), so the same carts,
 *  stalls, awnings, fences and animals don't repeat one look. Stable per position and seed. Run it after
 *  seasonalize (a seasonal tree has no colourways, so autumn and winter keep their own colours).
 *  - About 40% of most pieces stay as built; cloths, flags, bunting and laundry pick freely.
 *  - A line (fences, hedges and their gates) takes one colourway per run: its group, else a 10-unit patch.
 *  - Leaves: summer only, and only 'dark' (a quarter): 'turning' and 'yellowing' read too loud among green
 *    (seed 7, the oak by the church), so they're for scenes that ask for them.
 *  - Pieces in a house style (`#style`) keep the style's colours; a prop that already has `c` keeps it. */
export function colourize(props: Prop[], meta: any, seed: number, season?: string): Prop[] {
  const hash = (x: number, z: number, k: number) => { const v = Math.sin(x * 12.9898 + z * 78.233 + (seed * 0.731 + k) * 37.719) * 43758.5453; return v - Math.floor(v); };
  const FREE = /^(stall_cloth|stall_trestle|awning_cloth|flagpole|bunting|laundry_line|scarecrow|tuft_flowers|window_box_flowers|pot_plant|climber)/;
  const runs = new Map<string, string>();
  return props.map((p) => {
    if (p.c || !p.m.startsWith('own:') || p.m.includes('#') || p.m.includes('!')) return p;
    const name = p.m.slice(4).split('@')[0], pc = meta.pieces?.[name];
    const cws: { name: string }[] | undefined = pc?.colourways;
    if (!cws?.length) return p;
    const names = cws.map((c) => c.name);
    let pick: string;
    if (pc.family === 'lines') {
      const kind = /hedge/.test(name) ? 'hedge' : 'fence';
      const k = `${kind}|${p.g ?? `${Math.floor(p.p[0] / 10)},${Math.floor(p.p[1] / 10)}`}`;
      if (!runs.has(k)) { const r = hash(p.p[0], p.p[1], 3); runs.set(k, r < 0.4 ? names[0] : names[1 + Math.floor(hash(p.p[0], p.p[1], 4) * (names.length - 1))]); }
      pick = runs.get(k)!;
    } else if (pc.family === 'vegetation' && /^(tree_|bush_)/.test(name)) {
      if (season && season !== 'summer') return p;
      const r = hash(p.p[0], p.p[1], 5);
      pick = r < 0.25 ? 'dark' : names[0];
    } else if (FREE.test(name)) pick = names[Math.floor(hash(p.p[0], p.p[1], 6) * names.length)];
    else pick = hash(p.p[0], p.p[1], 7) < 0.4 ? names[0] : names[1 + Math.floor(hash(p.p[0], p.p[1], 8) * (names.length - 1))];
    return pick === names[0] || !names.includes(pick) ? p : { ...p, c: pick };
  });
}
