// Street furniture for the town generator. town.ts's dressing
// calls streetFurniture() once, after the sets (stall, well, cart) are placed.
//
// - lamp posts: lamppost_a along both street edges by its `street` rule, lamppost_b down the lanes
//   (arm over the lane), lamppost_c at the corners of squares;
// - signposts where lanes meet the street or each other (turned so their `arms` point down the roads);
// - the biggest square: a centrepiece (fountain, market cross or pump), a notice board on its edge
//   and bunting between two poles across it;
// - hitching rails in front of a couple of street houses.
// Turns: a piece's local -Z (its front) points along world (-sin r, -cos r); local +X along (cos r, -sin r).
import type { Prop } from '../families/houses/scenes';
import type { Town } from './town';
import { BAY, rng, type V2 } from './types';

type Rand = (() => number) & { pick: <T>(xs: T[]) => T };
export type Season = 'spring' | 'summer' | 'autumn' | 'winter';

/** The season's variant of a piece, if the kit has one (`<name>_<season>`, kit.json `season` and
 *  `variant_of`); summer, or no variant, is the piece itself. */
export function seasonal(meta: any, name: string, season?: string): string {
  if (!season || season === 'summer') return name;
  const v = `${name}_${season}`;
  return meta?.pieces?.[v] ? v : name;
}
/** The same, by the known variants only, for recipes that are not handed the kit index. */
const VARIANTS: Record<string, Season[]> = {
  tree_oak_a: ['autumn', 'winter', 'spring'], tree_oak_b: ['autumn', 'winter', 'spring'], tree_birch_a: ['autumn', 'winter', 'spring'], tree_apple_a: ['autumn', 'winter', 'spring'],
  tree_sapling_oak_a: ['autumn', 'winter', 'spring'], tree_planter_a: ['autumn', 'winter', 'spring'], bush_round_a: ['autumn', 'winter', 'spring'],
  tree_lime_a: ['autumn', 'winter', 'spring'], tree_hawthorn_a: ['autumn', 'winter', 'spring'], tree_willow_a: ['autumn', 'winter', 'spring'],
  bush_hedge_a: ['autumn', 'winter'], tuft_grass_a: ['autumn', 'winter'],
};
export const inSeason = (name: string, season?: string) => (season && VARIANTS[name]?.includes(season as Season) ? `${name}_${season}` : name);

/** The area a square recipe furnishes. A two-level town's square has no depth (h 0: the terrace
 *  takes its cells), so its recipe runs on a 5-deep band of the street in front of the retaining
 *  wall, 1.5 clear of the wall so the stair feet stay open. */
export function squareArea(c: V2, w: number, h: number): { c: V2; w: number; h: number; band: boolean } {
  return h < 2.5 ? { c: [c[0], c[1] + 1.5 + 2.5], w, h: 5, band: true } : { c, w, h, band: false };
}

/** clear(p, r): p is at least r from doors and aprons and clear of what's placed. used: placed
 *  spots (push yours so later dressing keeps clear of them). */
/** CRITIQUE §6: no lamp posts in the poor district, from any source (street, lanes, squares, a church's
 *  lychgate): its doors keep their wall lanterns. A pass over finished props; districts by thirds of the
 *  town's width, as composeTown assigns them. */
export function dropPoorPosts<P extends { m: string; p: V2 }>(props: P[], t: { X: number; W: number; districts?: string[] }): P[] {
  if (!t.districts) return props;
  const poor = (x: number) => t.districts![Math.min(2, Math.max(0, Math.floor(((x - t.X) / (t.W * BAY)) * 3)))] === 'poor';
  return props.filter((p) => !(/^own:lamppost_/.test(p.m) && poor(p.p[0])));
}
export function streetFurniture(t: Town, meta: any, R: Rand, clear0: (p: V2, r: number) => boolean, used: V2[]): Prop[] {
  const out: Prop[] = [];
  // the town square is furnished by its recipe (or covered by the market hall): keep out of it
  const SQ = t.square ? squareArea(t.square.c, t.square.w, t.square.h) : null;
  const inSQ = (p: V2, m: number) => !!SQ && Math.abs(p[0] - SQ.c[0]) < SQ.w / 2 + m && Math.abs(p[1] - SQ.c[1]) < SQ.h / 2 + m;
  const clear = (p: V2, r: number) => clear0(p, r) && !inSQ(p, 0.8);
  const townSq = new Set(t.square?.cells ?? []);
  const centre = (i: number): V2 => [t.X + ((i % t.W) + 0.5) * BAY, t.Z + (Math.floor(i / t.W) + 0.5) * BAY];
  const isRd = (x: number, y: number) => { if (y >= t.HN && y < t.HN + t.HST) return true; if (x < 0 || y < 0 || x >= t.W || y >= t.H) return false; const k = t.kinds[y * t.W + x]; return k === 'path' || k === 'square' || k === 'trans' || k === 'street'; };
  // lamp posts along both street edges (CRITIQUE §6): no regular rhythm. Posts go first where a street
  // wants light (a lane mouth, the square's corners on the street, the bridge ends, beside inn and shop
  // doors), then one in every gap over GAP along a side. The base stands on the kerb line, at most 0.2
  // into the street (KERB). No posts in the poor district: its doors keep their wall lanterns.
  const zN = t.Z + t.HN * BAY, zS = t.Z + (t.HN + t.HST) * BAY;
  const districtOf = (x: number) => t.districts?.[Math.min(2, Math.max(0, Math.floor(((x - t.X) / (t.W * BAY)) * 3)))];
  const poor = (x: number) => districtOf(x) === 'poor';
  {
    // the old even rhythm, run only for its random draws (one per post it would have placed) and then
    // undone, so everything dressed after the lamps draws exactly as it did before §6
    const rule = meta.pieces.lamppost_a?.street ?? { spacing: 10, stagger: 5, setback: 0.9, kerb_inset: 0.4, clear_of: { door: 1.0 } };
    const houseCell = new Set(t.houses.flatMap((h) => h.cells)), mark = used.length;
    for (const [edge, inward, rowOut, off] of [[zN, 1, t.HN - 1, rule.stagger], [zS, -1, t.HN + t.HST, 0]] as [number, number, number, number][]) {
      for (let x = t.X + 1.5 + off; x < t.X + t.W * BAY - 1; x += rule.spacing) {
        for (const nudge of [0, 1.25, -1.25, 2.5, -2.5, 3.75, -3.75]) {
          const xx = x + nudge, byHouse = houseCell.has(rowOut * t.W + Math.floor((xx - t.X) / BAY));
          const p: V2 = [xx, edge + inward * (byHouse ? rule.setback : rule.kerb_inset)];
          if (!clear(p, Math.max(1.2, (rule.clear_of?.door ?? 1) + 0.2))) continue;
          R(); used.push(p); break;
        }
      }
    }
    used.length = mark;
  }
  const KERB = 0.2, GAP = 20, x0 = t.X + 1.0, x1 = t.X + t.W * BAY - 1.0;
  const LR = rng(t.seed * 31 + 7);   // the posts' own draws
  for (const [edge, inward, rowOut] of [[zN, 1, t.HN - 1], [zS, -1, t.HN + t.HST]] as [number, number, number][]) {
    const at = (x: number): V2 => [x, edge + inward * KERB];
    const xs: number[] = [], blocked: number[] = [];
    const tryPost = (x: number, nudges = [0, 0.6, -0.6, 1.2, -1.2]) => {
      if (poor(x) || x < x0 || x > x1) return false;
      for (const n of nudges) {
        const p = at(x + n);
        // spacing from placed props at the post's own size (it stands against the wall dressing now), and
        // doors on this frontage kept clear 1.3 either side, so a post never stands in front of one
        const offDoors = t.houses.every((h) => Math.abs(h.door[1] - edge) > 2.0 || Math.abs(h.door[0] - p[0]) > 1.3);
        if (!offDoors || !clear(p, 0.5) || xs.some((q) => Math.abs(q - p[0]) < 4)) continue;
        out.push({ m: 'own:lamppost_a', p, r: LR() * 360 }); used.push(p); xs.push(p[0]); return true;
      }
      return false;
    };
    const anchors: number[] = [];
    // lane mouths on this side: the post at the mouth's west corner (its signpost takes the east)
    t.kinds.forEach((k, i) => { if (k === 'trans' && Math.floor(i / t.W) === rowOut) anchors.push(centre(i)[0] - BAY / 2 - 0.4); });
    // the square's two corners on the street, just outside it
    if (t.square && (t.square.c[1] < zN) === (inward > 0)) anchors.push(t.square.c[0] - t.square.w / 2 - 0.9, t.square.c[0] + t.square.w / 2 + 0.9);
    // the bridge ends: the west end on the north side, the east end on the south
    if (t.river) { const half = (t.river.cols.length * BAY) / 2 + 0.6; anchors.push(inward > 0 ? t.river.x - half : t.river.x + half); }
    // beside the inn's and the shops' doors on this side
    if (t.inn && (t.inn.c[1] < zN) === (inward > 0)) anchors.push(t.inn.c[0] - 3.2);
    for (const h of t.houses) {
      if (!h.cells.some((ci) => Math.floor(ci / t.W) === rowOut) || !h.props.some((pr) => /shopfront/.test(pr.m))) continue;
      anchors.push(h.door[0] + (h.door[0] > t.X + t.W * BAY / 2 ? -1.9 : 1.9));
    }
    for (const x of anchors.sort((a, b) => a - b)) tryPost(x);
    // then the gaps: one post at the middle of any stretch over GAP without one (ends count as edges)
    for (let guard = 0; guard < 12; guard++) {
      // the square's frontage is lit by its own recipe's lamps: its two ends count as stops
      const sqEnds = t.square && (t.square.c[1] < zN) === (inward > 0) ? [t.square.c[0] - t.square.w / 2, t.square.c[0] + t.square.w / 2] : [];
      // the poor district's edges are stops too: it has no posts, so a stretch ends where it begins
      const third = (t.W * BAY) / 3, poorEdges = [1, 2].map((k) => t.X + k * third).filter((x) => poor(x - 0.1) !== poor(x + 0.1));
      const stops = [x0, ...xs, ...blocked, ...sqEnds, ...poorEdges, x1].sort((a, b) => a - b);
      let best = -1, len = GAP;
      for (let k = 0; k + 1 < stops.length; k++) if (stops[k + 1] - stops[k] > len && !(sqEnds.length && stops[k] >= sqEnds[0] - 1e-6 && stops[k + 1] <= sqEnds[1] + 1e-6)) { len = stops[k + 1] - stops[k]; best = k; }
      if (best < 0) break;
      const mid = (stops[best] + stops[best + 1]) / 2;
      if (!tryPost(mid, Array.from({ length: 25 }, (_, k) => (k % 2 ? 1 : -1) * Math.ceil(k / 2) * 0.5))) {   // 0, ±0.5 ... ±6
        blocked.push(mid);   // nowhere to stand here (doors, the poor district): don't try this stretch again
      }
    }
  }
  // signposts where a lane meets the street or another lane: turn the post so its arms point down roads
  const ARMS: Record<string, V2[]> = { signpost_a: [[1, 0], [0, 1]], signpost_b: [[1, 0], [-1, 0], [0, -1]], signpost_c: [[1, 0], [0, -1], [-1, 0], [0, 1]] };
  const turnFor = (name: string, dirs: V2[]) => [0, 90, 180, -90].find((d) => { const a = (d * Math.PI) / 180, c = Math.cos(a), sn = Math.sin(a); return ARMS[name].every(([ax, az]) => dirs.some(([dx, dz]) => Math.abs(ax * c + az * sn - dx) < 0.01 && Math.abs(-ax * sn + az * c - dz) < 0.01)); });
  let signs = 0;
  t.kinds.forEach((k, i) => {
    if (signs >= 3 || (k !== 'trans' && k !== 'path')) return;
    const x = i % t.W, y = Math.floor(i / t.W);
    const dirs = ([[0, -1], [1, 0], [0, 1], [-1, 0]] as V2[]).filter(([dx, dz]) => isRd(x + dx, y + dz));
    let at: V2, roads: V2[];
    if (k === 'trans') {
      // the lane's mouth on the street: roads run both ways along the street and up the lane
      const toSt = dirs.find(([dx, dz]) => { const yy = y + dz; return yy >= t.HN && yy < t.HN + t.HST && dx === 0; });
      if (!toSt) return;
      roads = [[1, 0], [-1, 0], [-toSt[0], -toSt[1]] as V2];
      const c = centre(i); at = [c[0] + 1.85, c[1] + toSt[1] * 1.85];
    } else {
      if (dirs.length < 3) return;
      roads = dirs; const c = centre(i);
      // a lawn corner of the junction cell
      const corner = ([[1, 1], [-1, 1], [1, -1], [-1, -1]] as V2[]).find(([cx, cz]) => !isRd(x + cx, y) || !isRd(x, y + cz)) ?? [1, 1];
      at = [c[0] + corner[0] * 1.0, c[1] + corner[1] * 1.0];
    }
    const name = roads.length >= 4 ? 'signpost_c' : 'signpost_b';
    let r = turnFor(name, roads);
    let nm = name;
    if (r === undefined) { nm = 'signpost_a'; r = turnFor(nm, roads); }
    if (r === undefined || !clear(at, 1.2)) return;
    out.push({ m: `own:${nm}`, p: at, r }); used.push(at); signs++;
  });
  // the centre of the biggest square (3+ cobbled neighbours): a fountain, market cross or pump
  const sqC = t.kinds.map((k, i) => i).filter((i) => t.kinds[i] === 'square' && !townSq.has(i) && [[0, -1], [1, 0], [0, 1], [-1, 0]].filter(([dx, dz]) => { const xx = (i % t.W) + dx, yy = Math.floor(i / t.W) + dz; return xx >= 0 && yy >= 0 && xx < t.W && yy < t.H && t.kinds[yy * t.W + xx] === 'square'; }).length >= 2);
  const piece = R.pick(['fountain_a', 'marketcross_a', 'fountain_b', 'pump_b']);
  const sc = sqC.map(centre).find((p) => clear(p, 2.2));
  if (sc) { out.push({ m: `own:${piece}`, p: sc, r: Math.floor(R() * 4) * 90 }); used.push(sc); }

  const turnFront = (d: V2) => (Math.atan2(-d[0], -d[1]) * 180) / Math.PI;   // front (-Z) toward d
  const turnArm = (d: V2) => (Math.atan2(d[1], -d[0]) * 180) / Math.PI;      // arm (+X) toward d
  const kAt = (x: number, y: number) => (x < 0 || y < 0 || x >= t.W || y >= t.H ? null : t.kinds[y * t.W + x]);
  const D4: V2[] = [[0, -1], [1, 0], [0, 1], [-1, 0]];

  // lamppost_b down the lanes: every third lane cell, on its edge, the arm over the lane
  const ruleB = meta.pieces.lamppost_b?.street ?? { setback: 0.7 };
  let lane = 0;
  t.kinds.forEach((k, i) => {
    if (k !== 'path') return;
    if (lane++ % 3 !== 1) return;
    const x = i % t.W, y = Math.floor(i / t.W);
    const along = D4.filter(([dx, dz]) => { const kk = kAt(x + dx, y + dz); return kk === 'path' || kk === 'trans'; });
    if (along.length !== 2 || along[0][0] + along[1][0] !== 0) return;        // straight lane cells only
    const perp: V2 = along[0][0] === 0 ? [1, 0] : [0, 1];
    const c = centre(i);
    for (const s of R() < 0.5 ? [1, -1] : [-1, 1]) {
      const p: V2 = [c[0] + perp[0] * s * (BAY / 2 - ruleB.setback * 0.5), c[1] + perp[1] * s * (BAY / 2 - ruleB.setback * 0.5)];
      if (!clear(p, 1.0) || poor(p[0])) continue;   // the poor district: wall lanterns only
      out.push({ m: 'own:lamppost_b', p, r: turnArm([-perp[0] * s, -perp[1] * s]) }); used.push(p); break;
    }
  });

  // the squares: lamppost_c at outer corners (two square neighbours, at right angles)
  const isSq = (x: number, y: number) => kAt(x, y) === 'square' && !townSq.has(y * t.W + x);
  let corners = 0;
  t.kinds.forEach((k, i) => {
    if (k !== 'square' || townSq.has(i) || corners >= 4) return;
    const x = i % t.W, y = Math.floor(i / t.W);
    const sx = isSq(x + 1, y) && !isSq(x - 1, y) ? 1 : isSq(x - 1, y) && !isSq(x + 1, y) ? -1 : 0;
    const sz = isSq(x, y + 1) && !isSq(x, y - 1) ? 1 : isSq(x, y - 1) && !isSq(x, y + 1) ? -1 : 0;
    if (!sx || !sz) return;
    const c = centre(i), p: V2 = [c[0] - sx * 0.6, c[1] - sz * 0.6];        // toward the square's outer corner
    if (!clear(p, 1.2)) return;
    out.push({ m: 'own:lamppost_c', p, r: 45 }); used.push(p); corners++;
  });

  // the biggest square's edge: a notice board facing in
  const edgeSq = sqC.length ? t.kinds.map((_, i) => i).filter((i) => t.kinds[i] === 'square' && !townSq.has(i) && D4.some(([dx, dz]) => { const kk = kAt(i % t.W + dx, Math.floor(i / t.W) + dz); return kk !== 'square' && kk !== null; })) : [];
  for (const i of edgeSq) {
    const x = i % t.W, y = Math.floor(i / t.W);
    const out_ = D4.find(([dx, dz]) => { const kk = kAt(x + dx, y + dz); return kk !== 'square' && kk !== null && kk !== 'street' && kk !== 'trans'; });
    if (!out_) continue;
    const c = centre(i), p: V2 = [c[0] + out_[0] * 0.8, c[1] + out_[1] * 0.8];
    if (!clear(p, 1.3)) continue;
    out.push({ m: `own:${R.pick(['noticeboard_a', 'noticeboard_b'])}`, p, r: turnFront([-out_[0], -out_[1]]) }); used.push(p); break;
  }

  // bunting across the biggest square: two poles 5.18 apart along X, hooks facing, bunting_c (span 5.0) between
  if (sc) {
    for (const dz of [2.0, -2.0, 3.0, -3.0]) {
      const z = sc[1] + dz, a: V2 = [sc[0] - 2.59, z], b: V2 = [sc[0] + 2.59, z];
      if (!isSq(Math.floor((a[0] - t.X) / BAY), Math.floor((z - t.Z) / BAY)) || !isSq(Math.floor((b[0] - t.X) / BAY), Math.floor((z - t.Z) / BAY))) continue;
      if (!clear(a, 0.8) || !clear(b, 0.8)) continue;
      const pole = R.pick(['pole_a', 'pole_b']);
      out.push({ m: `own:${pole}`, p: a, r: -90 }, { m: 'own:pole_a', p: b, r: 90 }, { m: 'own:bunting_c', p: [a[0] + 0.09, z], y: 3.21, r: -90 });
      used.push(a, b); break;
    }
  }

  // street life along the main street: small vignettes at both kerbs (a barrow with a sack, a trough
  // with a bucket, a stool and table, a lying barrel and a crate, water and a basket), one every 7-10
  // along each side where it is clear of doors, aprons, lamps and the square; a parked handcart or two
  // in the street; the stocks once, near the square. Kept off the middle two rows: the street's lanes.
  const VIGNETTES: [string, number, number, number][][] = [   // [piece, along, out from the kerb, turn]
    [['cart_barrow_a', 0, 0, 0], ['sack_slumped_a', 0.9, 0.15, 30]],
    [['trough_a', 0, 0, 0], ['bucket_water_a', 0.95, 0.1, 0]],
    [['table_a', 0, 0, 0], ['stool_a', -0.5, 0.65, 0], ['stool_a', 0.55, 0.62, 15]],
    [['barrel_lying_a', 0, 0, 90], ['crate_a', 0.85, -0.05, 10]],
    [['bucket_water_a', 0, 0, 0], ['basket_tall_a', 0.5, 0.1, 0], ['sack_a', -0.5, 0.05, 20]],
    [['crate_long_a', 0, 0, 0], ['crate_small_a', 0.0, 0.0, 12, 0.445 as any]],
  ];
  const has = (n: string) => !!meta.pieces[n];
  // a house front (or a retaining wall on a two-level town) behind x on this street edge: loose things stand against it (CRITIQUE §7.2)
  const fronts = new Set(t.houses.flatMap((h) => h.cells));
  const frontAt = (x: number, edge: number) => { const row = edge === zN ? t.HN - 1 : t.HN + t.HST; return [-1.0, 0, 1.0].every((dx) => { const cx = Math.floor((x + dx - t.X) / BAY); return fronts.has(row * t.W + cx) || (edge === zN && t.levels.length > 0 && t.kinds[(t.HN) * t.W + cx] === 'street'); }); };
  const wide = t.HST >= 4;   // a town's main street; a village lane (1-2 rows) gets none of this
  {
    // The pre-§7 vignettes, handcarts, stocks and rails, run only for their random draws and then undone,
    // so everything dressed after them (the church, the inn, yards) draws exactly as it did; the placements
    // below draw from their own generator (LV).
    const ghost: Prop[] = [], mark = used.length;
    if (wide) for (const [edge, inward, off] of [[zN, 1, 2.0], [zS, -1, 6.5]] as [number, number, number][]) {
      let k = Math.floor(R() * VIGNETTES.length);
      for (let x = t.X + 2.5 + off * R(); x < t.X + t.W * BAY - 2.5; x += 7 + R() * 3) {
        if (R() < 0.3) continue;
        const v = VIGNETTES[k++ % VIGNETTES.length], kerb = edge + inward * 1.7;
        const at: V2 = [x, kerb];
        if (!v.every(([m]) => has(m)) || !clear(at, 1.5) || used.some((u) => Math.hypot(u[0] - x, u[1] - kerb) < 2.0)) continue;
        // every piece, not just the anchor, keeps a door's clearance: a bucket 0.95 along stood 0.74 from a door
        const pieces = (v as any[]).map(([m, a, o, rr, y]) => ({ m, p: [x + a, kerb + inward * o] as V2, rr, y }));
        if (!pieces.every((q) => clear(q.p, 1.0))) continue;
        const r = inward > 0 ? 0 : 180;
        for (const { m, p, rr, y } of pieces) ghost.push({ m: `own:${m}`, p, r: r + rr + (R() - 0.5) * 10, ...(y ? { y } : {}) });
        used.push(at);
      }
    }
    // a parked handcart or two out in the street (not in its middle rows)
    if (wide) for (let n = 0, tries = 0; n < 2 && tries < 12; tries++) {
      const x = t.X + (2 + R() * (t.W - 4)) * BAY, z = R() < 0.5 ? zN + 2.6 : zS - 2.6;
      if (!clear([x, z], 2.0) || used.some((u) => Math.hypot(u[0] - x, u[1] - z) < 3.0)) continue;
      ghost.push({ m: 'own:cart_barrow_a', p: [x, z], r: R() * 360 }); if (R() < 0.6 && clear([x + 0.9, z + 0.3], 1.0)) ghost.push({ m: 'own:sack_slumped_a', p: [x + 0.9, z + 0.3], r: R() * 360 });
      used.push([x, z]); n++;
    }
    // the stocks, once, at the square's edge on the street
    if (wide && SQ && has('stocks_a')) {
      const p: V2 = [SQ.c[0] - SQ.w / 2 - 1.6, zN + 1.4];
      if (clear(p, 1.6)) { ghost.push({ m: 'own:stocks_a', p, r: 0 }); used.push(p); }
    }

    // hitching rails in front of two street houses, between the lamp posts, facing the street
    let rails = 0;
    for (const h of t.houses) {
      if (rails >= 2 || h.road !== 'S' && h.road !== 'N') continue;
      const rowN = h.cells.some((ci) => Math.floor(ci / t.W) === t.HN - 1), rowS = h.cells.some((ci) => Math.floor(ci / t.W) === t.HN + t.HST);
      if (!rowN && !rowS) continue;
      const z = rowN ? zN + 1.1 : zS - 1.1, d: V2 = rowN ? [0, 1] : [0, -1];
      const xs = h.cells.map((ci) => centre(ci)[0]);
      const p: V2 = [Math.min(...xs) + (Math.max(...xs) - Math.min(...xs)) / 2 + 2.0, z];
      if (!clear(p, 1.6)) continue;
      ghost.push({ m: `own:${R.pick(['hitching_rail_a', 'hitching_rail_b', 'hitching_post_a'])}`, p, r: turnFront(d) }); used.push(p); rails++;
      // a horse at the rail, standing out in the street with its head to the rail (horse_a faces local +X)
      if (R() < 0.8) for (const [k, sx] of [[1.3, 0.3], [1.3, -0.5], [1.6, 0.6], [1.6, -0.8]] as V2[]) {
        const hp: V2 = [p[0] + d[0] * k + sx, p[1] + d[1] * k];
        if (!clear(hp, 0.9)) continue;
        ghost.push({ m: 'own:horse_a', p: hp, r: (Math.atan2(d[1], -d[0]) * 180) / Math.PI + (R() - 0.5) * 20 }); used.push(hp); break;
      }
    }
    used.length = mark; void ghost;
  }
  const LV = rng(t.seed * 53 + 11);   // vignettes, handcarts and rails
  if (wide) for (const [edge, inward, off] of [[zN, 1, 2.0], [zS, -1, 6.5]] as [number, number, number][]) {
    let k = Math.floor(LV() * VIGNETTES.length);
    for (let x = t.X + 2.5 + off * LV(); x < t.X + t.W * BAY - 2.5; x += 7 + LV() * 3) {
      if (LV() < 0.3) continue;
      // against the house fronts (CRITIQUE §7.1-7.2): 0.6 out from the wall face, inside the edge fifth of the street
      const v = VIGNETTES[k++ % VIGNETTES.length], kerb = edge + inward * 0.6;
      const at: V2 = [x, kerb];
      if (!v.every(([m]) => has(m)) || !clear(at, 1.5) || !frontAt(x, edge) || used.some((u) => Math.hypot(u[0] - x, u[1] - kerb) < 2.0)) continue;
      // every piece, not just the anchor, keeps a door's clearance: a bucket 0.95 along stood 0.74 from a door
      // turns stay square to the wall, within 10 degrees (a lying barrel along it is square too)
      const sq10 = (rr: number) => { const q = Math.round(rr / 90) * 90; return q + Math.max(-10, Math.min(10, rr - q)); };
      const pieces = (v as any[]).map(([m, a, o, rr, y]) => ({ m, p: [x + a, kerb + inward * o] as V2, rr: sq10(rr), y }));
      if (!pieces.every((q) => clear(q.p, 1.0))) continue;
      const r = inward > 0 ? 0 : 180;
      for (const { m, p, rr, y } of pieces) out.push({ m: `own:${m}`, p, r: r + sq10(rr + (LV() - 0.5) * 10), ...(y ? { y } : {}) });   // jitter inside the 10 degrees
      used.push(at);
    }
  }
  // a parked handcart or two, against a house front along the wall (CRITIQUE §7.1-7.2); the draws are the old ones
  if (wide) for (let n = 0, tries = 0; n < 2 && tries < 12; tries++) {
    const x = t.X + (2 + LV() * (t.W - 4)) * BAY, z = LV() < 0.5 ? zN + 0.6 : zS - 0.6;
    if (!clear([x, z], 2.0) || !frontAt(x, z < (zN + zS) / 2 ? zN : zS) || used.some((u) => Math.hypot(u[0] - x, u[1] - z) < 3.0)) continue;
    const along = (u: number) => (u < 0.5 ? 0 : 180) + ((u * 2) % 1 - 0.5) * 20;   // one draw: which way along the wall, and up to 10 degrees off it
    out.push({ m: 'own:cart_barrow_a', p: [x, z], r: along(LV()) }); if (LV() < 0.6 && clear([x + 1.05, z], 1.0)) out.push({ m: 'own:sack_slumped_a', p: [x + 1.05, z], r: along(LV()) });
    used.push([x, z]); n++;
  }
  // the stocks, once, at the square's edge on the street
  if (wide && SQ && has('stocks_a')) {
    const p: V2 = [SQ.c[0] - SQ.w / 2 - 1.6, zN + 1.4];
    if (clear(p, 1.6)) { out.push({ m: 'own:stocks_a', p, r: 0 }); used.push(p); }
  }

  // hitching rails in front of two street houses, between the lamp posts, facing the street
  let rails = 0;
  for (const h of t.houses) {
    if (rails >= 2 || h.road !== 'S' && h.road !== 'N') continue;
    const rowN = h.cells.some((ci) => Math.floor(ci / t.W) === t.HN - 1), rowS = h.cells.some((ci) => Math.floor(ci / t.W) === t.HN + t.HST);
    if (!rowN && !rowS) continue;
    const z = rowN ? zN + 0.6 : zS - 0.6, d: V2 = rowN ? [0, 1] : [0, -1];   // the rail against the front (CRITIQUE §7.1)
    const xs = h.cells.map((ci) => centre(ci)[0]);
    const p: V2 = [Math.min(...xs) + (Math.max(...xs) - Math.min(...xs)) / 2 + 2.0, z];
    if (!clear(p, 1.6)) continue;
    out.push({ m: `own:${LV.pick(['hitching_rail_a', 'hitching_rail_b', 'hitching_post_a'])}`, p, r: turnFront(d) }); used.push(p); rails++;
    // a horse at the rail, standing alongside it (horse_a is 1.9 long on local +X), so it stays out of the middle
    if (LV() < 0.8) for (const [k, sx] of [[0.75, 0.3], [0.75, -0.3], [0.8, 0.6], [0.8, -0.6]] as V2[]) {
      const hp: V2 = [p[0] + d[0] * k + sx, p[1] + d[1] * k];
      if (!clear(hp, 0.9)) continue;
      out.push({ m: 'own:horse_a', p: hp, r: (sx > 0 ? 0 : 180) + (LV() - 0.5) * 20 }); used.push(hp); break;
    }
  }
  return out;
}

// ---------------------------------------------------------------- square recipes
// squareRecipe(kind, c, w, h, R, season?, doors?): furniture for a square of w x h (world units, along X and Z)
// centred at c, in one of three settings. It assumes the paving is already there (the
// ground_square_* pieces: a flagged centre disc of radius 2.0 on a 5 x 5 square, 3.0 on 7.5 x 7.5).
// - market: a well under a canopy (or a market cross) at the centre, a row of stalls on the north
//   side and of trestle stalls on the south, goods spilled at their ends, double lamp posts at the
//   corners, a notice board and a flag;
// - fountain: the tiered fountain (or fountain_a on a small square), stone benches facing it,
//   flowers round it, lamp posts on the diagonals, a horse trough and flags;
// - close: a statue in a ring of flowers, trees in the corners, a hedge along the back, banners
//   flanking the statue, lane lamps.
export type SquareKind = 'market' | 'fountain' | 'close';
export function squareRecipe(kind: SquareKind, c0: V2, w: number, h0: number, R: Rand, season: Season = 'summer', doors: V2[] = []): Prop[] {
  const out: Prop[] = [];
  const { c, h, band } = squareArea(c0, w, h0);
  // doors onto the square (optional): a stall (2.4 wide) keeps 1.9 along and 1.5 out from one; a hedge
  // (2.46 long, against the back wall) keeps its half-length plus the doorstep clusters' 1.5 either side of a
  // door clear, 2.8 along; anything else 1.0
  const atDoor = (m: string, p: V2) => doors.some((d) => m.startsWith('stall_') ? Math.abs(d[0] - p[0]) < 1.9 && Math.abs(d[1] - p[1]) < 1.5
    : m.startsWith('bush_hedge') ? Math.abs(d[0] - p[0]) < 2.8 && Math.abs(d[1] - p[1]) < 2.0
    : Math.hypot(d[0] - p[0], d[1] - p[1]) < 1.0);
  const put = (m: string, x: number, z: number, r = 0, y = 0) => {
    if (season === 'winter' && m === 'tuft_flowers_a') return;                     // no flowers in winter
    if (atDoor(m, [c[0] + x, c[1] + z])) return;
    out.push({ m: `own:${inSeason(m, season)}`, p: [c[0] + x, c[1] + z], r, y });
  };
  const front = (dx: number, dz: number) => (Math.atan2(-dx, -dz) * 180) / Math.PI;   // a piece's front (-Z) toward (dx, dz)
  const hw = w / 2, hh = h / 2;
  const corners: V2[] = [[-1, -1], [1, -1], [1, 1], [-1, 1]];
  if (kind === 'market') {
    // a market in rows: full stalls along the north edge facing south, a back-to-back double row of
    // trestle stalls through the middle, aisles about 2 wide between them with goods spilled, stacked
    // and set down, the south side left open to the camera, a well or market cross at the east end
    const themes = {   // the goods follow the season
      spring: ['stall_goods_flowers_a', 'stall_goods_produce_a', 'stall_goods_flowers_a', 'stall_goods_bread_a', 'stall_goods_pots_a'],
      summer: ['stall_goods_produce_a', 'stall_goods_fish_a', 'stall_goods_bread_a', 'stall_goods_cloth_a', 'stall_goods_pots_a'],
      autumn: ['stall_goods_harvest_a', 'stall_goods_produce_a', 'stall_goods_harvest_a', 'stall_goods_bread_a', 'stall_goods_fish_a'],
      winter: ['stall_goods_cloth_a', 'stall_goods_pots_a', 'stall_goods_bread_a', 'stall_goods_fish_a', 'stall_goods_cloth_a'],
    }[season];
    const goods = ['crate_a', 'barrel_a', 'sack_a', 'basket_apples_a', 'heap_sacks_a', 'barrel_small_a', 'pot_a', 'sack_open_a'];   // small goods for the aisles: a spill (1.6-2.0 across) fills one, so spills only go in the trestle row's gap
    if (band) {
      // a street market on the 5-deep band: stalls along the back facing the street, a row of trestles
      // along the front facing them across a 1.6 aisle, the well or cross at the east end
      const n = Math.max(1, Math.floor((w - 3.4) / 2.9)), xs0 = -hw + 1.4;
      for (let i = 0; i < n; i++) {
        const x = xs0 + i * 2.9, r = front(0, 1);
        put('stall_frame_a', x, -hh + 0.75, r); put(i % 2 ? 'stall_cloth_blue_a' : 'stall_cloth_red_a', x, -hh + 0.75, r); put(themes[(i + Math.floor(R() * 5)) % 5], x, -hh + 0.75, r);
      }
      const m = Math.max(1, Math.floor((w - 3.4) / 2.6));
      for (let i = 0; i < m; i++) {
        const x = -hw + 1.3 + i * 2.6, r = front(0, -1);
        if (atDoor('stall_trestle_a', [c[0] + x, c[1] + hh - 0.9])) continue;      // goods ride the trestle: skip them together
        put(i % 2 ? 'stall_trestle_b' : 'stall_trestle_a', x, hh - 0.9, r);
        put(R.pick(season === 'winter' ? ['crate_shallow_a', 'pot_small_a', 'basket_a'] : ['crate_shallow_apples_a', 'crate_shallow_cabbages_a', 'basket_apples_a']), x - 0.45, hh - 0.9, r + 180 + (R() - 0.5) * 20, 0.815);
        put(R.pick(['crate_shallow_apples_a', 'pot_small_a', 'basket_apples_a']), x + 0.45, hh - 0.9, r + 180 + (R() - 0.5) * 20, 0.815);
      }
      if (R() < 0.5) { put('well_base_a', hw - 1.4, 0.2); put('well_canopy_a', hw - 1.4, 0.2); } else put('marketcross_a', hw - 1.4, 0.2, 22.5);
      put('pigeons_a', hw - 1.4, hh - 0.6, R() * 360);
      // goods set down against the stalls' fronts, square to them (CRITIQUE §7.2: nothing loose mid-aisle at a random angle)
      for (let i = 0; i < 3; i++) put(R.pick(goods), -hw + 1.6 + i * (w - 5) / 2 + (R() - 0.5) * 0.4, -hh + 1.75 + (R() - 0.5) * 0.1, front(0, 1) + (R() - 0.5) * 20);
      if (!band) { put('cart_a', hw + 1.2, 1.0, 0); put('cart_load_sacks_a', hw + 1.2, 1.0, 0); }   // beside the square, never out in the street it sits in (CRITIQUE §7.1)
    } else {
      const n = Math.max(1, Math.floor((w - 0.6) / 2.9)), x0 = -((n - 1) * 2.9) / 2;
      for (let i = 0; i < n; i++) {
        const x = x0 + i * 2.9, z = -hh + 0.75, r = front(0, 1);
        put('stall_frame_a', x, z, r); put(i % 2 ? 'stall_cloth_blue_a' : 'stall_cloth_red_a', x, z, r); put(themes[(i + Math.floor(R() * 5)) % 5], x, z, r);
      }
      const trestle = (x: number, z: number, r: number, k: number) => {
        const t = (r * Math.PI) / 180, ax = Math.cos(t), az = -Math.sin(t);
        if (atDoor('stall_trestle_a', [c[0] + x, c[1] + z])) return;
        put(k % 2 ? 'stall_trestle_b' : 'stall_trestle_a', x, z, r);
        put(R.pick(season === 'winter' ? ['crate_shallow_a', 'pot_small_a', 'basket_a'] : ['crate_shallow_apples_a', 'crate_shallow_cabbages_a', 'basket_apples_a']), x - 0.45 * ax, z - 0.45 * az, r + 180 + (R() - 0.5) * 20, 0.815);
        put(R.pick(['crate_shallow_apples_a', 'pot_small_a', 'basket_apples_a', 'crate_shallow_cabbages_a']), x + 0.45 * ax, z + 0.45 * az, r + 180 + (R() - 0.5) * 20, 0.815);
      };
      const span = w - 4.2, m = Math.max(1, Math.floor(span / 2.6) + 1), x1 = -hw + 1.3;   // the middle rows stop short of the east end
      const gap = m > 2 ? 1 + Math.floor(R() * (m - 2)) : -1;                                  // one gap in the row, filled with spilled goods
      for (let i = 0; i < m; i++) {
        const x = x1 + i * 2.6;
        if (i === gap) { put(R.pick(['goods_spill_a', 'goods_spill_b']), x, 0.4, front(0, 1) + (R() - 0.5) * 20); continue; }   // along the row (§7.2)
        trestle(x, -0.15, front(0, -1), i); trestle(x, 0.95, front(0, 1), i + 1);
      }
      // the east end: a well under its canopy, or a market cross
      if (R() < 0.5) { put('well_base_a', hw - 1.6, 0.4); put('well_canopy_a', hw - 1.6, 0.4); } else put('marketcross_a', hw - 1.6, 0.4, 22.5);
      put('pigeons_a', hw - 1.6, 2.4, R() * 360);
      // the aisles (CRITIQUE §7.2): goods set down against the middle trestle rows, square to them, the aisles' middles clear
      for (let i = 0; i < 5; i++) put(R.pick(goods), -hw + 1.0 + i * (w - 3.4) / 4 + (R() - 0.5) * 0.6, -1.35 + (R() - 0.5) * 0.1, front(0, -1) + (R() - 0.5) * 20);
      for (let i = 0; i < 6; i++) put(R.pick(goods), -hw + 1.0 + i * (w - 3.0) / 5 + (R() - 0.5) * 0.6, 2.1 + (R() - 0.5) * 0.1, front(0, 1) + (R() - 0.5) * 20);
      for (let i = 0; i < 3; i++) put(R.pick(['basket_apples_a', 'crate_shallow_cabbages_a', 'sack_open_a']), -hw + 1.8 + i * 2.4, -hh + 1.9, front(0, 1) + (R() - 0.5) * 20);   // set down in front of the stalls
      put('crate_a', -hw + 0.5, -hh + 2.1, 10); put('crate_small_a', -hw + 0.5, -hh + 2.1, 10, 0.595);
      if (!band) { put('cart_a', hw + 1.2, -2.4, 0); put('cart_load_sacks_a', hw + 1.2, -2.4, 0); }   // beside the square, never out in the street it sits in (CRITIQUE §7.1)
    }
    if (band) { put('lamppost_c', -hw - 0.3, -0.6, 45); put('lamppost_c', hw + 0.3, -1.6, 45); }   // at the ends: the corners are taken by stalls
    else corners.forEach(([sx, sz]) => put('lamppost_c', sx * (hw - 0.4), sz * (hh - 0.4), 45));
  } else if (kind === 'fountain') {
    const big = Math.min(w, h) >= 10;
    put(big ? 'fountain_c' : 'fountain_a', 0, 0, 22.5);
    const rb = big ? 3.4 : 2.3;   // benches on the flagged ring, facing the fountain (their origin is a wall_base point, 0.48 up)
    for (const [dx, dz] of (band ? [[1, 0], [-1, 0]] : [[0, -1], [1, 0], [0, 1], [-1, 0]]) as V2[]) put('bench_b', dx * (rb + 0.6), dz * (rb + 0.6), front(-dx, -dz), 0.48);
    for (let i = 0; i < 8; i++) { const a = (i + 0.5) * Math.PI / 4; put(i % 2 ? 'tuft_flowers_a' : 'tuft_grass_a', Math.cos(a) * (rb - 0.3), Math.sin(a) * (rb - 0.3), R() * 360); }
    const planters = Math.min(w, h) >= 10;   // planters in two corners; the lamps take the other two
    corners.forEach(([sx, sz]) => { if (!(planters && sx === -sz)) put('lamppost_a', sx * (hw - 1.0), sz * (hh - 1.0), R() * 360); });
    put('pigeons_a', (big ? 3.0 : 2.0), 0.6, R() * 360);
    put('trough_horse_a', band ? -2.4 : 0, hh - 0.6, 0); put('flagpole_a', -2.6, -hh + 0.6, 0); put('flagpole_a', 2.6, -hh + 0.6, 0);   // on a band the trough stands beside the fountain: the corners are the lamps'
    if (planters) { put('tree_planter_a', -(hw - 1.4), hh - 1.6, R() * 360); put('tree_planter_a', hw - 1.4, -(hh - 1.6), R() * 360); }   // planters break up the paving
  } else {
    put('statue_a', 0, 0, 180); put('pigeons_a', 0.9, 1.5, R() * 360);
    for (let i = 0; i < 6; i++) { const a = (i / 6) * Math.PI * 2; put('tuft_flowers_a', Math.cos(a) * 1.3, Math.sin(a) * 1.3, R() * 360); }
    put('flagpole_b', -1.6, 0.4, 0); put('flagpole_b', 1.6, 0.4, 0);
    // big trees at the back corners, saplings at the front, so the close stays open to the camera
    put(R.pick(['tree_lime_a', 'tree_lime_a', 'tree_oak_b', 'tree_birch_a']), -(hw - 1.6), -(hh - 1.6), R() * 360); put(R.pick(['tree_lime_a', 'tree_birch_a', 'tree_apple_a']), hw - 1.6, -(hh - 1.6), R() * 360);   // limes are the square's tree
    put('tree_sapling_oak_a', -(hw - 1.0), hh - 1.0, R() * 360); put('tree_sapling_oak_a', hw - 1.0, hh - 1.0, R() * 360);
    for (let x = -hw + 3.4; x <= hw - 3.4; x += 2.6) put('bush_hedge_a', x, -hh + 0.6, R() < 0.5 ? 0 : 180);
    put('lamppost_b', -hw + 0.6, hh - 2.6, 0); put('lamppost_b', hw - 0.6, hh - 2.6, 180);
    put('bush_round_a', -2.6, 1.8, R() * 360); put('bush_round_a', 2.6, 1.8, R() * 360);
  }
  return out;
}

// ---------------------------------------------------------------- water in basins (raised water regions)
// basinWater(props): for every fountain, trough, wash basin and well among props, its water surfaces
// as water regions at their own height (about 1 cm under each rim), so they draw in the water shader.
// Add the result to a scene's (or the town's) `water`. Polygons are in world (x, z).
type Basin = { y: number; r: number; n: number; rot: number } | { y: number; rect: [number, number, number, number] };
const BASINS: Record<string, Basin[]> = {
  fountain_c: [{ y: 0.54, r: 2.08, n: 8, rot: 22.5 }, { y: 1.50, r: 1.00, n: 12, rot: 15 }, { y: 2.36, r: 0.53, n: 10, rot: 18 }],
  fountain_a: [{ y: 0.58, r: 1.08, n: 8, rot: 22.5 }, { y: 1.38, r: 0.50, n: 10, rot: 18 }],
  fountain_b: [{ y: 0.52, r: 0.64, n: 12, rot: 15 }],
  wash_basin_a: [{ y: 0.58, r: 0.56, n: 12, rot: 15 }],
  well_base_a: [{ y: 0.42, r: 0.60, n: 12, rot: 15 }],
  trough_horse_a: [{ y: 0.60, rect: [-0.80, -0.24, 0.80, 0.24] }],
};
export function basinWater(props: Prop[]): { poly: V2[]; y: number }[] {
  const out: { poly: V2[]; y: number }[] = [];
  for (const p of props) {
    const name = p.m.replace(/^own:/, '').split('#')[0].split('@')[0], bs = BASINS[name];
    if (!bs) continue;
    const t = ((p.r ?? 0) * Math.PI) / 180, c = Math.cos(t), s = Math.sin(t);
    const w = (x: number, z: number): V2 => [p.p[0] + x * c + z * s, p.p[1] - x * s + z * c];
    for (const b of bs) {
      if ('rect' in b) { const [x0, z0, x1, z1] = b.rect; out.push({ y: (p.y ?? 0) + b.y, poly: [w(x0, z0), w(x1, z0), w(x1, z1), w(x0, z1)] }); continue; }
      const poly: V2[] = [];
      for (let k = 0; k < b.n; k++) { const a = ((b.rot + (360 * k) / b.n) * Math.PI) / 180; poly.push(w(b.r * Math.cos(a), -b.r * Math.sin(a))); }
      out.push({ y: (p.y ?? 0) + b.y, poly });
    }
  }
  return out;
}

/** The whole-town pass over every prop (town, landmarks, recipes, outskirts): swap each world-kit prop that
 *  has a variant for the season (trees, bushes, hedges, tufts; flower tufts go in winter), and give every
 *  free-standing tree its own size and proportions, stable per position (0.86-1.10 overall, height and
 *  width apart by up to 8%), so rows of the same converted oak stop reading as copies. Trees that already
 *  carry a scale (orchards) keep it; planters and stumps are left alone. */
export function seasonalize(props: Prop[], meta: any, season?: string): Prop[] {
  const vary = (p: Prop): Prop => {
    if (p.s !== undefined || !/^own:tree_(?!planter|stump)/.test(p.m)) return p;
    const h = (k: number) => { const x = Math.sin(p.p[0] * 12.9898 + p.p[1] * 78.233 + k * 37.719) * 43758.5453; return x - Math.floor(x); };
    const base = 0.86 + h(1) * 0.24, tall = 1 + (h(2) - 0.5) * 0.16, wide = 1 + (h(3) - 0.5) * 0.12;
    return { ...p, s: [base * wide, base * tall, base * (1 + (h(4) - 0.5) * 0.12)] as [number, number, number] };
  };
  return props.flatMap((p) => {
    if (!p.m.startsWith('own:')) return [p];
    if (!season || season === 'summer') return [vary(p)];
    const [base, ...rest] = p.m.slice(4).split('#');
    if (season === 'winter' && base === 'tuft_flowers_a') return [];
    const v = seasonal(meta, base, season);
    return [vary(v === base ? p : { ...p, m: `own:${[v, ...rest].join('#')}` })];
  });
}
