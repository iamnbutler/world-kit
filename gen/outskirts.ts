// The country outside the town wall. town.ts calls
// outskirtsPieces() once, after the town wall and the landmark slots and before the dressing.
// Return road tiles and edges, hedged fields, rises, outcrops, a stream, and the water regions of
// anything wet you add (the river's region is already yours, from water.ts); town.ts appends them
// to the scene's water.
//
// L.ground: the ground plane's extent [x0, z0, x1, z1] (keep inside it). L.wall: the town wall's
// outer-face rectangle. L.gates: where roads leave the town, with outward directions. L.landmarks:
// the slots outside the wall (chapel, barn, stable, windmill, watermill) with their centres, turns
// and rough sizes; keep them clear and route roads to them.
//
// Everything sits on the town's own 2.5 grid (cell i, j has its centre at X + (i + .5) * 2.5,
// Z + (j + .5) * 2.5; i and j go negative outside the town), so it meets the town's pieces.
// Order: block the town (with a margin), the landmarks and the river; lay the stream; the main
// roads out of each gate (two cells wide, with a jog), lanes branching to each landmark; then
// fields with hedgerows, pastures, rises and outcrops in what's left.
import type { Prop } from '../families/houses/scenes';
import { inland, type WaterRegion } from './water';
import type { V2 } from './types';
import { edgeFor } from './edges';
import { fieldPieces } from './fields';
import { house4 } from '../families/houses/builders';
import { stable } from './landmarks';

export type OutskirtsLayout = {
  X: number; Z: number; W: number; H: number; seed: number; season: string;
  ground: [number, number, number, number]; wall: [number, number, number, number];
  gates: { p: V2; out: V2 }[];
  landmarks: { kind: string; p: V2; r: number; size: [number, number] }[];
  river?: { x: number } | null;
  moat?: boolean;   // ?moat=1: a moat round the wall (B's moat edges and water; town.ts adds drawbridges at the gates)
};
const B = 2.5;
const md = (a: number, n: number) => ((a % n) + n) % n;   // cells go negative outside the town
const deg = (dx: number, dz: number) => (Math.atan2(-dx, -dz) * 180) / Math.PI;
const OUT: Record<string, number> = { '-1,1': 0, '1,1': 90, '1,-1': 180, '-1,-1': -90 };   // inside quadrant -> turn
const IN: Record<string, number> = { '1,-1': 0, '-1,-1': 90, '-1,1': 180, '1,1': -90 };    // outside quadrant -> turn

export function outskirtsPieces(L: OutskirtsLayout, R: () => number): { props: Prop[]; water: WaterRegion[] } {
  const props: Prop[] = [], water: WaterRegion[] = [];
  const put = (m: string, p: V2, r = 0, g = 'outskirts') => props.push({ m: `own:${m}`, p, r, g });
  // the grid, inside the ground with a cell to spare
  const i0 = Math.ceil((L.ground[0] - L.X) / B) + 1, i1 = Math.floor((L.ground[2] - L.X) / B) - 2;
  const j0 = Math.ceil((L.ground[1] - L.Z) / B) + 1, j1 = Math.floor((L.ground[3] - L.Z) / B) - 2;
  const key = (i: number, j: number) => `${i},${j}`;
  const cx = (i: number) => L.X + (i + 0.5) * B, cz = (j: number) => L.Z + (j + 0.5) * B;
  const cellOf = (p: V2): [number, number] => [Math.floor((p[0] - L.X) / B), Math.floor((p[1] - L.Z) / B)];
  const inGrid = (i: number, j: number) => i >= i0 && i <= i1 && j >= j0 && j <= j1;
  const kind = new Map<string, string>();     // blocked | road | stream | ford | field | pasture | rise | rock
  const free = (i: number, j: number) => inGrid(i, j) && !kind.has(key(i, j));
  const block = (x0: number, z0: number, x1: number, z1: number, k = 'blocked') => {
    const [a, b] = cellOf([x0, z0]), [c, d] = cellOf([x1 - 0.01, z1 - 0.01]);
    for (let i = a; i <= c; i++) for (let j = b; j <= d; j++) if (!kind.has(key(i, j))) kind.set(key(i, j), k);
  };
  // the town and a cell round it, the landmarks and a cell round each
  block(L.wall[0] - B, L.wall[1] - B, L.wall[2] + B, L.wall[3] + B);
  // landmarks: their footprint is hard; a cell round it is 'near' (roads may pass, fields may not)
  for (const lm of L.landmarks) { const [w, d] = lm.size, m = Math.max(w, d) / 2; block(lm.p[0] - m, lm.p[1] - m, lm.p[0] + m, lm.p[1] + m); }
  for (const lm of L.landmarks) { const [w, d] = lm.size, m = Math.max(w, d) / 2 + B; block(lm.p[0] - m, lm.p[1] - m, lm.p[0] + m, lm.p[1] + m, 'near'); }

  // ---- water: the river carried out to the ground's edges, or a stream down one side
  const wet = new Set<number>();               // stream / river columns
  let streamCol: number | null = null;
  if (L.river) {
    const c0 = Math.round((L.river.x - L.X) / B) - 1, zt0 = L.Z - 7.5, zt1 = L.Z + L.H * B + 7.5;   // water.ts covers the town's grid and 7.5 beyond
    const x0 = L.X + c0 * B, x1 = x0 + 2 * B;
    const gz0 = L.Z + j0 * B, gz1 = L.Z + (j1 + 1) * B;
    if (gz0 < zt0 - 0.5) water.push(inland({ rect: [x0, gz0, x1, zt0] }, 0.7, [0, 0.3]));
    if (gz1 > zt1 + 0.5) water.push(inland({ rect: [x0, zt1, x1, gz1] }, 0.7, [0, 0.3]));
    for (let j = j0; j <= j1; j++) {
      const z = cz(j);
      if (z > zt0 && z < zt1) continue;
      // no banks where the moat opens into the river (its stone stubs close the cell)
      if (!(L.moat && z > L.wall[1] - 6.26 && z < L.wall[1] - 1.24)) { put('edge_bank_' + 'aabcb'[md(j, 5)], [x0, z], 90); put('edge_bank_' + 'abacb'[md(j, 5)], [x1, z], -90); }
      kind.set(key(c0, j), 'stream'); kind.set(key(c0 + 1, j), 'stream');
    }
    wet.add(c0); wet.add(c0 + 1);
  } else {
    // a stream down a free column beyond the landmarks, east or west by seed
    const tryCols: number[] = [];
    const [wa] = cellOf([L.wall[0], 0]), [wb] = cellOf([L.wall[2] - 0.01, 0]);
    const east = R() < 0.5;
    for (let k = 3; k < 14; k++) tryCols.push(east ? wb + k : wa - k);
    for (const c of tryCols) {
      if (c < i0 + 1 || c > i1 - 1) continue;
      let ok = true;
      for (let j = j0; j <= j1; j++) if (kind.has(key(c, j))) { ok = false; break; }
      if (ok) { streamCol = c; break; }
    }
    if (streamCol !== null) {
      const x0 = L.X + streamCol * B;
      water.push(inland({ rect: [x0, L.Z + j0 * B, x0 + B, L.Z + (j1 + 1) * B] }, 0.4, [0, 0.4]));
      for (let j = j0; j <= j1; j++) kind.set(key(streamCol, j), 'stream');
      wet.add(streamCol);
    }
  }

  // ---- the moat (?moat=1): 5.0 wide, from 1.25 to 6.25 out from the wall's outer face, along the
  // north side and down both legs to the wall's south end; split round the river so two waters never
  // overlap; stone revetments both sides (scarp and counterscarp), corners, closed ends. Its cells
  // take no fields and no road tiles: roads cross on town.ts's drawbridges.
  if (L.moat) {
    const [wx0, wz0, wx1, wz1] = L.wall, A = 1.25, Bm = 6.25, gx = L.river ? [L.river.x - 2.5, L.river.x + 2.5] : null;
    const rects: [number, number, number, number][] = [];
    const north: [number, number, number, number] = [wx0 - Bm, wz0 - Bm, wx1 + Bm, wz0 - A];
    if (gx) rects.push([north[0], north[1], gx[0], north[3]], [gx[1], north[1], north[2], north[3]]); else rects.push(north);
    rects.push([wx0 - Bm, wz0 - A, wx0 - A, wz1], [wx1 + A, wz0 - A, wx1 + Bm, wz1]);
    // the water as one U-shaped outline (or two L's either side of the river), not touching rects:
    // the lawn's holes must not share edges
    if (gx) {
      water.push(inland({ poly: [[wx0 - Bm, wz1], [wx0 - Bm, wz0 - Bm], [gx[0], wz0 - Bm], [gx[0], wz0 - A], [wx0 - A, wz0 - A], [wx0 - A, wz1]] }));
      water.push(inland({ poly: [[gx[1], wz0 - Bm], [wx1 + Bm, wz0 - Bm], [wx1 + Bm, wz1], [wx1 + A, wz1], [wx1 + A, wz0 - A], [gx[1], wz0 - A]] }));
    } else water.push(inland({ poly: [[wx0 - Bm, wz1], [wx0 - Bm, wz0 - Bm], [wx1 + Bm, wz0 - Bm], [wx1 + Bm, wz1], [wx1 + A, wz1], [wx1 + A, wz0 - A], [wx0 - A, wz0 - A], [wx0 - A, wz1]] }));
    for (const [x0, z0, x1, z1] of rects) for (let i = Math.floor((x0 - L.X) / B); i * B + L.X < x1; i++) for (let j = Math.floor((z0 - L.Z) / B); j * B + L.Z < z1; j++) {
      const c = [cx(i), cz(j)];
      if (c[0] >= x0 - 0.01 && c[0] <= x1 + 0.01 && c[1] >= z0 - 0.01 && c[1] <= z1 + 0.01 && inGrid(i, j)) kind.set(key(i, j), 'moat');
    }
    const atGate = (p: V2) => L.gates.some((g) => Math.abs(g.p[1] - p[1]) < 2.4 && Math.abs(g.p[0] - p[0]) < 8);
    const inRiver = (x: number) => !!gx && x > gx[0] - 0.01 && x < gx[1] + 0.01;
    // a run of revetment from a to b along x (or z), 2.5 pieces and a 1.25 short to finish
    const run = (a: number, b: number, at: number, alongX: boolean, r: number) => {
      for (let u = a; u < b - 0.6; ) {
        const L2 = b - u >= 2.5 - 0.01 ? 2.5 : 1.25, c = u + L2 / 2, p: V2 = alongX ? [c, at] : [at, c];
        if (!atGate(p) && !(alongX && inRiver(c))) put(L2 === 2.5 ? 'townwall_moat_edge_a' : 'townwall_moat_edge_short_a', p, r, 'moat');
        u += L2;
      }
    };
    run(wx0 - A, wx1 + A, wz0 - A, true, 180);        // north scarp (the wall side), water to the north
    run(wx0 - Bm, wx1 + Bm, wz0 - Bm, true, 0);       // north counterscarp, water to the south
    run(wz0 - A, wz1, wx0 - A, false, -90);           // west scarp
    run(wz0 - Bm, wz1, wx0 - Bm, false, 90);          // west counterscarp
    run(wz0 - A, wz1, wx1 + A, false, 90);            // east scarp
    run(wz0 - Bm, wz1, wx1 + Bm, false, -90);         // east counterscarp
    run(wx0 - Bm, wx0 - A, wz1, true, 180);           // the legs' closed south ends, water to the north
    run(wx1 + A, wx1 + Bm, wz1, true, 180);
    // corners: outer (OUT table, by the water's quadrant) at the counterscarp's and the ends' corners,
    // inner (IN table, by the land's quadrant) where the scarps meet north of the wall
    const corners: [V2, number][] = [[[wx0 - Bm, wz0 - Bm], 90], [[wx1 + Bm, wz0 - Bm], 0], [[wx0 - A, wz0 - A], -90], [[wx1 + A, wz0 - A], 180],
      [[wx0 - Bm, wz1], 180], [[wx0 - A, wz1], -90], [[wx1 + A, wz1], 180], [[wx1 + Bm, wz1], -90]];
    // where the moat meets the river, the counterscarp turns up the river's banks: a short stone stub
    // each side (the earth banks stop a cell short) and an inner corner
    if (gx) {
      put('townwall_moat_edge_short_a', [gx[0], wz0 - Bm - 0.625], 90, 'moat'); put('townwall_moat_edge_short_a', [gx[1], wz0 - Bm - 0.625], -90, 'moat');
      corners.push([[gx[0], wz0 - Bm], 90], [[gx[1], wz0 - Bm], 0]);
    }
    for (const [p, r] of corners) put('townwall_moat_edge_corner_a', p, r, 'moat');
  }

  // ---- roads: two cells wide out of each gate, a jog part way, on to the ground's edge
  const road = new Map<string, 'ew' | 'ns' | 'x'>();
  const mark = (i: number, j: number, dir: 'ew' | 'ns') => {
    if (!inGrid(i, j)) return false;
    const k = kind.get(key(i, j));
    if (k === 'stream') { kind.set(key(i, j), 'ford'); return true; }
    if (k === 'moat') return true;              // over the moat on the gate's drawbridge: no tile
    if (k && k !== 'road' && k !== 'near') return false;
    kind.set(key(i, j), 'road');
    road.set(key(i, j), road.has(key(i, j)) && road.get(key(i, j)) !== dir ? 'x' : dir);
    return true;
  };
  const branches: [number, number][] = [];
  for (const g of L.gates) {
    if (g.out[0] === 0) {
      // a lane north or south (a village's cross lane): one cell wide, straight out, stepping round
      // anything blocked
      const sz = Math.sign(g.out[1]);
      let [i, j] = cellOf([g.p[0], g.p[1] + sz * 0.1]);
      while (inGrid(i, j) && kind.get(key(i, j)) === 'blocked' && Math.abs(cz(j) - g.p[1]) < 3 * B) { kind.delete(key(i, j)); mark(i, j, 'ns'); j += sz; }
      const okc = (a: number, b: number) => { const k = kind.get(key(a, b)); return inGrid(a, b) && (!k || k === 'road' || k === 'near' || k === 'stream'); };
      while (inGrid(i, j)) {
        if (!okc(i, j)) {
          const d = [1, -1, 2, -2].find((dd) => okc(i + dd, j) && [...Array(Math.abs(dd))].every((_, k2) => okc(i + Math.sign(dd) * (k2 + 1), j - sz)));
          if (d === undefined) break;
          for (let k2 = 1; k2 <= Math.abs(d); k2++) mark(i + Math.sign(d) * k2, j - sz, 'ew');
          i += d;
        }
        if (!mark(i, j, 'ns')) break;
        j += sz;
      }
      continue;
    }
    const sx = Math.sign(g.out[0]) || 1;
    const [gi, gj] = cellOf([g.p[0] + sx * 0.1, g.p[1] - 0.1]);   // the upper of the two gate rows
    let i = gi, j = gj;
    // the town's margin cells are blocked: drive through them first
    while (inGrid(i, j) && kind.get(key(i, j)) === 'blocked' && Math.abs(cx(i) - g.p[0]) < 3 * B) { kind.delete(key(i, j)); kind.delete(key(i, j + 1)); mark(i, j, 'ew'); mark(i, j + 1, 'ew'); i += sx; }
    const jogAt = 3 + Math.floor(R() * 4), jog = R() < 0.5 ? -1 : 1, jogLen = 1 + Math.floor(R() * 2);
    let steps = 0;
    while (inGrid(i, j) && inGrid(i, j + 1)) {
      if (steps === jogAt) {   // a jog: the road steps sideways one or two cells
        for (let k = 0; k < jogLen; k++) { const nj = j + jog; if (!mark(i, jog < 0 ? nj : nj + 1, 'ns')) break; mark(i, jog < 0 ? j : j + 1, 'ns'); j = nj; }
      }
      const ok = (a: number, b: number) => { const k = kind.get(key(a, b)); return inGrid(a, b) && (!k || k === 'road' || k === 'near' || k === 'stream' || k === 'moat'); };
      if (!ok(i, j) || !ok(i, j + 1)) {   // blocked ahead: step aside up to three rows, either way, then carry on
        const d = [1, -1, 2, -2, 3, -3].find((dd) => ok(i, j + dd) && ok(i, j + dd + 1) && [...Array(Math.abs(dd))].every((_, k2) => ok(i - sx, j + Math.sign(dd) * (k2 + 1) + (dd > 0 ? 1 : 0))));
        if (d === undefined) break;
        for (let k2 = 1; k2 <= Math.abs(d); k2++) { const nj = j + Math.sign(d) * k2; mark(i - sx, d > 0 ? nj + 1 : nj, 'ns'); }
        j += d;
      }
      if (!mark(i, j, 'ew') || !mark(i, j + 1, 'ew')) break;
      if (steps === 2) branches.push([i, j]);
      i += sx; steps++;
    }
  }
  // lanes (one cell) from the nearest main-road cell to each landmark, L-shaped, stopping beside it
  const roadCells = () => [...road.keys()].map((k) => k.split(',').map(Number) as [number, number]);
  let crossroads: [number, number] | null = null;
  for (const lm of L.landmarks) {
    const [ti, tj] = cellOf(lm.p);
    const rs = roadCells(); if (!rs.length) break;
    const [si, sj] = rs.reduce((b, c) => (Math.abs(c[0] - ti) + Math.abs(c[1] - tj) < Math.abs(b[0] - ti) + Math.abs(b[1] - tj) ? c : b));
    let i = si, j = sj;
    const dj = Math.sign(tj - j), di = Math.sign(ti - i);
    // first along Z to the landmark's row, then along X to it; stop at its blocked margin
    let n = 0;
    while (j !== tj && n++ < 60) { const nj = j + dj; if (kind.get(key(i, nj)) === 'blocked') break; if (!mark(i, nj, 'ns')) break; j = nj; }
    while (i !== ti && n++ < 120) { const ni = i + di; if (kind.get(key(ni, j)) === 'blocked') break; if (!mark(ni, j, 'ew')) break; i = ni; }
    if (!crossroads && Math.abs(si - L.gates[0]?.p[0]) >= 0) crossroads = [si, sj];
  }

  // ---- road pieces: ruts along straight runs, plain earth at turns, a ford through the stream,
  // grass edges on every road side that meets open ground
  const isRoad = (i: number, j: number) => { const k = kind.get(key(i, j)); return k === 'road' || k === 'ford'; };
  for (const [k, v] of road) {
    const [i, j] = k.split(',').map(Number), p: V2 = [cx(i), cz(j)];
    if (kind.get(k) === 'ford') continue;
    if (wet.has(i - 1) && isRoad(i - 1, j) || wet.has(i + 1) && isRoad(i + 1, j)) continue;   // the ford's ramps lie here
    const ew = isRoad(i - 1, j) && isRoad(i + 1, j), ns = isRoad(i, j - 1) && isRoad(i, j + 1);
    if (ew && !ns) put(`path_track_${md(i + j, 2) ? 'a' : 'b'}`, p, 0);
    else if (ns && !ew) put(`path_track_${md(i + j, 2) ? 'b' : 'a'}`, p, 90);
    else put(`path_tile_${'abc'[md(i * 3 + j, 3)]}`, p, 0);
    void v;
    for (const [dx, dz] of [[0, -1], [1, 0], [0, 1], [-1, 0]]) {
      const ni = i + dx, nj = j + dz;
      if (isRoad(ni, nj) || kind.get(key(ni, nj)) === 'stream' || kind.get(key(ni, nj)) === 'blocked' || !inGrid(ni, nj)) continue;
      R();   // the draw the old a/b pick made, kept so the country after it is unchanged
      const pe: V2 = [p[0] + dx * 1.25, p[1] + dz * 1.25], e = edgeFor('path', pe, deg(dx, dz));
      props.push({ m: `own:${e.m}`, p: pe, r: deg(dx, dz), g: 'outskirts', ...(e.s ? { s: e.s } : {}) });
    }
  }
  for (const [k] of [...kind].filter(([, v]) => v === 'ford')) {
    const [i, j] = k.split(',').map(Number);
    put('path_ford_a', [cx(i), cz(j)], 0);
  }
  // the stream's banks, except at fords
  if (streamCol !== null) for (let j = j0; j <= j1; j++) {
    if (kind.get(key(streamCol, j)) === 'ford') continue;
    const x0 = L.X + streamCol * B;
    put(`edge_bank_${'aabcb'[md(j, 5)]}`, [x0, cz(j)], 90); put(`edge_bank_${'abacb'[md(j, 5)]}`, [x0 + B, cz(j)], -90);
  }
  // the crossroads: a signpost and a waystone at the corner of the first branch
  if (crossroads) {
    const [i, j] = crossroads, p: V2 = [cx(i), cz(j)];
    put('signpost_a', [p[0] + 1.6, p[1] - 1.6], 45); put('ground_waystone_a', [p[0] - 1.7, p[1] + 1.7], R() * 360);
  }
  void branches;

  // ---- the patchwork: tile every free cell with parcels of varied size, each one a field, a
  // pasture, an orchard, a wood, a pond or (now and then) a farmstead; hedges on every boundary
  // between parcels and along roads (one hedge per edge, never doubled), corners and junction
  // pillars where they meet, a gate in each parcel's hedge (toward a road where it can).
  const parcel = new Map<string, number>();
  type Parcel = { i: number; j: number; w: number; h: number; kind: string };
  const parcels: Parcel[] = [];
  let farms = 0, ponds = 0, orchards = 0, woods = 0;
  for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
    if (!free(i, j) || parcel.has(key(i, j))) continue;
    const tw = 5 + Math.floor(R() * 7), th = 3 + Math.floor(R() * 5);   // big parcels: fewer hedges, a calmer patchwork
    let w = 0; while (w < tw && free(i + w, j) && !parcel.has(key(i + w, j))) w++;
    let h = 1;
    while (h < th && [...Array(w).keys()].every((k) => free(i + k, j + h) && !parcel.has(key(i + k, j + h)))) h++;
    const r = R();
    let kindP = w * h < 4 ? 'rough' : w >= 6 && h >= 4 && farms < 2 && r < 0.35 ? 'farm' : w >= 3 && h >= 3 && r < 0.10 && ponds < 2 ? 'pond' : r < 0.50 ? 'field' : r < 0.78 ? 'pasture' : r < 0.88 ? 'orchard' : 'wood';
    if (kindP === 'orchard' && orchards >= 3) kindP = 'pasture';
    if (kindP === 'wood' && woods >= 3) kindP = 'pasture';
    if (kindP === 'farm') farms++; if (kindP === 'pond') ponds++; if (kindP === 'orchard') orchards++; if (kindP === 'wood') woods++;
    const id = parcels.length; parcels.push({ i, j, w, h, kind: kindP });
    for (let a = i; a < i + w; a++) for (let b = j; b < j + h; b++) { parcel.set(key(a, b), id); kind.set(key(a, b), kindP); }
  }
  // hedges: on each cell edge between two parcels, or between a parcel and a road or open margin
  const hedgeEdge = new Map<string, { p: V2; r: number; a: number; b: number }>();   // key: edge id
  const hedged = (id: number | undefined) => id !== undefined && parcels[id].kind !== 'wood' && parcels[id].kind !== 'rough';
  for (const [k, id] of parcel) {
    const [i, j] = k.split(',').map(Number);
    for (const [dx, dz] of [[1, 0], [0, 1], [-1, 0], [0, -1]]) {
      const nb = parcel.get(key(i + dx, j + dz));
      if (nb === id) continue;
      if (!hedged(id) && !hedged(nb)) continue;
      const nk = kind.get(key(i + dx, j + dz));
      if (nk === 'stream' || nk === 'ford') continue;
      const ek = dx !== 0 ? `v${Math.max(i, i + dx)},${j}` : `h${i},${Math.max(j, j + dz)}`;
      if (hedgeEdge.has(ek)) continue;
      const p: V2 = dx !== 0 ? [L.X + Math.max(i, i + dx) * B, cz(j)] : [cx(i), L.Z + Math.max(j, j + dz) * B];
      hedgeEdge.set(ek, { p, r: dx !== 0 ? 90 : 0, a: id, b: nb ?? -1 });
    }
  }
  // open country, so the patchwork doesn't read as a grid of boxes: most edges between two fields
  // are left open (open-field strips, only the fields' own balks), neighbouring pastures often
  // run together as a common, and a pasture runs into rough ground. Decided per pair of parcels,
  // so a whole boundary goes, never a span out of the middle.
  const openPair = new Map<string, boolean>();
  const isOpen = (a: number, b: number) => {
    if (b < 0) return false;
    const pk = `${Math.min(a, b)},${Math.max(a, b)}`;
    if (!openPair.has(pk)) {
      const ka = parcels[a].kind, kb = parcels[b].kind, both = (k: string) => ka === k && kb === k, one = (k: string) => ka === k || kb === k;
      const soft = (k: string) => k === 'field' || k === 'pasture' || k === 'rough';
      openPair.set(pk, both('field') ? R() < 0.8 : both('pasture') ? R() < 0.75 : one('rough') && soft(ka) && soft(kb) ? true : soft(ka) && soft(kb) ? R() < 0.4 : false);
    }
    return openPair.get(pk)!;
  };
  for (const [ek, e] of [...hedgeEdge]) if (isOpen(e.a, e.b)) hedgeEdge.delete(ek);
  // a gate per hedged parcel: its hedge edge facing a road if there is one, else its first
  const gateFor = new Map<number, string>();
  for (const [ek, e] of hedgeEdge) {
    for (const id of [e.a, e.b]) {
      if (id < 0 || !hedged(id) || parcels[id].kind === 'pond') continue;
      const other = id === e.a ? e.b : e.a;
      const towardRoad = other < 0;
      if (!gateFor.has(id) || (towardRoad && !gateFor.get(id)!.startsWith('r'))) gateFor.set(id, (towardRoad ? 'r' : 'p') + ek);
    }
  }
  const gates = new Set([...gateFor.values()].map((v) => v.slice(1)));
  // boundaries vary by parcel, so the hedges don't read as one green wall: a tall hedge, a low
  // trimmed one, a gappy overgrown one with trees in it, a rail fence, a dry-stone wall. An edge
  // takes the style of the lower-numbered parcel it bounds.
  type Style = 'hedge' | 'low' | 'gappy' | 'rail' | 'stone';
  const styleOf = new Map<number, Style>();
  for (const [id] of parcels.entries()) { const r = R(); styleOf.set(id, r < 0.38 ? 'hedge' : r < 0.58 ? 'low' : r < 0.72 ? 'gappy' : r < 0.88 ? 'rail' : 'stone'); }
  const edgeStyle = (e: { a: number; b: number }): Style => styleOf.get(e.b >= 0 ? Math.min(e.a, e.b) : e.a) ?? 'hedge';
  let hk = 0;
  const pts = new Map<string, { n: number; h: boolean; v: boolean; st: Style[] }>();
  const bump = (x: number, z: number, horiz: boolean, st: Style) => { const k = `${x},${z}`; const o = pts.get(k) ?? { n: 0, h: false, v: false, st: [] }; o.n++; o.st.push(st); if (horiz) o.h = true; else o.v = true; pts.set(k, o); };
  for (const [ek, e] of hedgeEdge) {
    const st = edgeStyle(e), v = 'abcab'[hk++ % 5];
    if (gates.has(ek)) put(st === 'stone' ? 'gate_lowwall_a' : 'gate_fence_rail_a', e.p, e.r, 'hedgerows');
    else if (st === 'rail') put(`fence_rail_span_${'aab'[hk % 3]}`, e.p, e.r, 'hedgerows');
    else if (st === 'stone') put(`lowwall_span_${'abc'[hk % 3]}`, e.p, e.r, 'hedgerows');
    else if (st === 'low') props.push({ m: `own:hedge_span_${v}`, p: e.p, r: e.r, s: [1, 0.62, 0.85], g: 'hedgerows' });
    else if (st === 'gappy') {
      if (R() < 0.3) { put('bush_round_a', e.p, R() * 360, 'hedgerows'); put('tuft_grass_a', [e.p[0] + 0.5, e.p[1] + 0.3], 0, 'hedgerows'); }   // a gap, scrub in it
      else props.push({ m: `own:hedge_span_${v}`, p: e.p, r: e.r, s: [1, 1.15, 1.12], g: 'hedgerows' });            // overgrown
      if (R() < 0.3) put(R() < 0.7 ? 'tree_oak_a' : 'tree_oak_b', e.p, R() * 360, 'hedgerow-trees');
    } else {
      put(`hedge_span_${v}`, e.p, e.r, 'hedgerows');
      if (R() < 0.08) put('tree_oak_a', e.p, R() * 360, 'hedgerow-trees');
    }
    if (ek[0] === 'h') { bump(e.p[0] - 1.25, e.p[1], true, st); bump(e.p[0] + 1.25, e.p[1], true, st); }
    else { bump(e.p[0], e.p[1] - 1.25, false, st); bump(e.p[0], e.p[1] + 1.25, false, st); }
  }
  // joints at grid points, in the style most of the meeting boundaries have: a corner where two
  // turn, an end where one stops, a post or pillar where three or four meet; none along a straight
  for (const [k, o] of pts) {
    const [x, z] = k.split(',').map(Number);
    if (o.n === 2 && !(o.h && o.v)) continue;
    const cnt = (t: Style) => o.st.filter((q) => q === t).length;
    const st = (['hedge', 'low', 'gappy', 'rail', 'stone'] as Style[]).reduce((a, b2) => (cnt(b2) > cnt(a) ? b2 : a));
    const line = st === 'rail' ? 'fence_rail' : st === 'stone' ? 'lowwall' : 'hedge';
    const m = o.n >= 3 ? `${line}_post_a` : o.n === 2 ? `${line}_corner_a` : `${line}_end_a`;
    props.push({ m: `own:${m}`, p: [x, z], r: o.n >= 3 ? 0 : 90, g: 'hedgerows', ...(line === 'hedge' && st === 'low' ? { s: [0.85, 0.62, 0.85] } : {}) });
  }
  // what's inside each parcel
  const TREES = ['tree_oak_a', 'tree_oak_b', 'tree_birch_a', 'tree_pine_a', 'tree_oak_a', 'tree_pine_b'];
  const CROP_BUDGET = 160; let cropCells = 0; const fieldsCropped = new Set<number>();
  // nearest parcels first, so the crops stand by the town and the far fields lie ploughed
  const order = [...parcels.entries()].sort((a, b) => Math.hypot(cx(a[1].i) - (L.wall[0] + L.wall[2]) / 2, cz(a[1].j) - (L.wall[1] + L.wall[3]) / 2) - Math.hypot(cx(b[1].i) - (L.wall[0] + L.wall[2]) / 2, cz(b[1].j) - (L.wall[1] + L.wall[3]) / 2));
  for (const [id, pc] of order) {
    const x0 = L.X + pc.i * B, z0 = L.Z + pc.j * B, x1 = x0 + pc.w * B, z1 = z0 + pc.h * B, g = `parcel${id}`;
    const rnd = (a: number, b: number) => a + (b - a) * R();
    if (pc.kind === 'field') {
      // crops are heavy (dozens of plants a cell): a budget of cropped cells per town; fields past it
      // lie ploughed (bare furrows) or grazed, which reads as the same patchwork at a fraction of the weight
      const cropped = cropCells + pc.w * pc.h <= CROP_BUDGET;
      if (cropped) { cropCells += pc.w * pc.h; fieldsCropped.add(id); }
      if (!cropped && R() < 0.55) { pc.kind = 'pasture'; }   // past the budget, many fields are grazed instead
    }
    if (pc.kind === 'field') {
      const kinds = new Array(pc.w * pc.h).fill('field');
      const cropped = fieldsCropped.has(id);
      props.push(...fieldPieces({ W: pc.w, H: pc.h, X: x0, Z: z0, kinds, seed: L.seed + id * 7, season: (cropped ? L.season : 'winter') as 'summer', boundary: 'none' }, R).map((p) => ({ ...p, g })));
    } else if (pc.kind === 'pasture') {
      for (let k = 0; k < pc.w * pc.h / 2; k++) put(R() < 0.7 ? 'tuft_grass_a' : 'tuft_flowers_a', [rnd(x0 + 0.6, x1 - 0.6), rnd(z0 + 0.6, z1 - 0.6)], R() * 360, g);
      if (R() < 0.6) put(R() < 0.5 ? 'horse_a' : 'geese_a', [rnd(x0 + 1.5, x1 - 1.5), rnd(z0 + 1.5, z1 - 1.5)], R() * 360, g);
      if (R() < 0.4) put(`ground_outcrop_${'abc'[Math.floor(R() * 3)]}`, [rnd(x0 + 1.5, x1 - 1.5), rnd(z0 + 1.5, z1 - 1.5)], R() * 360, g);
    } else if (pc.kind === 'orchard') {
      for (let a = 0; a < pc.w; a++) for (let b = 0; b < pc.h; b++) put('tree_apple_a', [x0 + (a + 0.5) * B + rnd(-0.3, 0.3), z0 + (b + 0.5) * B + rnd(-0.3, 0.3)], R() * 360, g);
    } else if (pc.kind === 'wood') {
      for (let a = 0; a < pc.w; a++) for (let b = 0; b < pc.h; b++) {
        put(TREES[Math.floor(R() * TREES.length)], [x0 + (a + 0.5) * B + rnd(-0.8, 0.8), z0 + (b + 0.5) * B + rnd(-0.8, 0.8)], R() * 360, g);
        if (R() < 0.5) put('bush_round_a', [x0 + (a + 0.5) * B + rnd(-1, 1), z0 + (b + 0.5) * B + rnd(-1, 1)], R() * 360, g);
      }
    } else if (pc.kind === 'pond') {
      // the parcel's inner cells are the pond: water, earth banks round it, reeds
      const pi0 = pc.i + 1, pi1 = pc.i + pc.w - 2, pj0 = pc.j + 1, pj1 = pc.j + pc.h - 2;
      const px0 = L.X + pi0 * B, px1 = L.X + (pi1 + 1) * B, pz0 = L.Z + pj0 * B, pz1 = L.Z + (pj1 + 1) * B;
      water.push(inland({ rect: [px0, pz0, px1, pz1] }, 0.7));
      for (let a = pi0; a <= pi1; a++) { put('edge_bank_b', [cx(a), pz0], 0, g); put('edge_bank_a', [cx(a), pz1], 180, g); }
      for (let b = pj0; b <= pj1; b++) { put('edge_bank_a', [px0, cz(b)], 90, g); put('edge_bank_c', [px1, cz(b)], -90, g); }
      put('edge_bank_corner_out_a', [px0, pz0], 90, g); put('edge_bank_corner_out_a', [px1, pz0], 0, g); put('edge_bank_corner_out_a', [px1, pz1], -90, g); put('edge_bank_corner_out_a', [px0, pz1], 180, g);
      if (R() < 0.5) put('tree_birch_a', [x0 + 1.0, z0 + 1.0], R() * 360, g);
    } else if (pc.kind === 'farm') {
      // a farmhouse facing south in the parcel's north-west corner, a stable beside it, a yard
      const hx = x0 + 3.75, hz = z0 + 2.5;
      props.push(...house4(hx, hz, { front: ['window', 'dl', 'dr'], right: ['window'], back: ['solid', 'solid'], left: ['window'] }, true, { vary: id % 3, chimney: 1.25, style: R() < 0.5 ? 'thatch_pink' : 'boarded_shingle' }).map((p) => ({ ...p, g: p.g ?? g })));
      props.push(...stable([x0 + 11.25, z0 + 2.5], 180, R).map((p) => ({ ...p, g: p.g ?? `${g}-stable` })));
      put('apron_path_l', [hx + 0.625 - 1.25, hz + 2.5], 180, g); put('apron_path_r', [hx + 0.625, hz + 2.5], 180, g);
      for (const [m, dx, dz] of [['heap_hay_a', 7.5, 6.5], ['chickens_a', 4.5, 7.0], ['pig_pen_a', 10.5, 7.5], ['heap_logs_a', 1.0, 6.5]] as [string, number, number][])
        if (x0 + dx < x1 - 0.5 && z0 + dz < z1 - 0.5) put(m, [x0 + dx, z0 + dz], R() * 360, g);
    } else {   // rough ground: a bush, a stone, tufts
      put(R() < 0.5 ? 'bush_round_a' : 'rock_a', [rnd(x0 + 0.6, x1 - 0.6), rnd(z0 + 0.6, z1 - 0.6)], R() * 360, g);
      put('tuft_grass_a', [rnd(x0 + 0.6, x1 - 0.6), rnd(z0 + 0.6, z1 - 0.6)], R() * 360, g);
    }
  }
  void TREES; void IN; void OUT;
  return { props, water };
}
