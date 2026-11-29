// Landmark recipes for the town generator. Each returns the
// props of one landmark, composed from the landmarks family's own pieces and (for buildings on the
// bay grid) the houses family's walls and roofs, plus a little dressing.
//
// - windmill(c, r, R): a stone tower mill with cap, sails (they turn: rotor metadata) and an
//   optional reefing stage, with sacks at the door, a cart and a worn patch. Needs a clear 8 x 8
//   (the sails sweep 5.3 from the centre), best on open ground by the fields.
import type { Prop } from '../families/houses/scenes';
import type { V2 } from './types';
import { house2, house4, placeProps, wallTop, roofApex, STOREY } from '../families/houses/builders';

type Rand = (() => number) & { pick: <T>(xs: T[]) => T };
const rad = (d: number) => (d * Math.PI) / 180;
/** A point given in the landmark's own frame (x right, z toward its front = -Z in glTF... here +front) to world. */
const at = (c: V2, r: number, x: number, z: number): V2 => { const t = rad(r); return [c[0] + x * Math.cos(t) + z * Math.sin(t), c[1] - x * Math.sin(t) + z * Math.cos(t)]; };

export function windmill(c: V2, r: number, R: Rand): Prop[] {
  const out: Prop[] = [];
  const put = (m: string, p: V2, rr = r, y = 0) => out.push({ m: `own:${m}`, p, r: rr, y });
  for (const m of ['windmill_tower_a', 'windmill_cap_a', 'windmill_sails_a']) put(m, c);
  if (R() < 0.5) put('windmill_gallery_a', c);
  // at the door (the front is local -Z): sacks, a cart, a barrel
  put('heap_sacks_a', at(c, r, 1.6, -3.6), r + 10);
  put('sack_open_a', at(c, r, -1.0, -3.4), r + (R() - 0.5) * 20);   // square to the mill within 10 degrees (§7.2)
  put('cart_a', at(c, r, -3.2, -4.4), r + 90); put('cart_load_sacks_a', at(c, r, -3.2, -4.4), r + 90);
  put('barrel_a', at(c, r, 2.6, -2.4), r + (R() - 0.5) * 20);
  return out;
}

// - watermill(c, r, R): the ground family's edge_millrace_a (its own water), the undershot waterwheel_a at the
//   race's water_edge point, a two-storey stone mill house on the race's beside_race bank (its front
//   wall to the race, the wheel's axle into it), a millstone, sacks and a cart at the side door.
//   c is the race's origin; r turns the whole mill (r = 0: the race runs along X, the house on its -Z
//   bank). Returns the props and the race's water polygon (add it to the scene's water).
export function watermill(c: V2, r: number, R: Rand): { props: Prop[]; water: { poly: V2[] }[] } {
  const local: Prop[] = [
    { m: 'own:edge_millrace_a', p: [0, 0], r: 0 },
    { m: 'own:waterwheel_a', p: [0.8, 0], y: -0.16, r: 0 },
    // the mill: front wall (+Z) facing the race, 1.3 back from it; its plinth stops clear of the bank point
    ...house2(0.3, -1.3 - 3.75, { front: ['solid', 'window'], right: ['dl', 'dr', 'solid'], back: ['window', 'solid'], left: ['solid', 'window'] },
      { front: ['window', 'window'], right: ['window', 'solid'], back: ['solid', 'window'], left: ['window', 'solid'] }, -1.25, { vary: Math.floor(R() * 3), style: 'stone_slate' }),
    { m: 'own:millstone_a', p: [4.6, -3.0], r: 70 },
    { m: 'own:heap_sacks_a', p: [4.7, -5.6], r: 90 },
    { m: 'own:sack_open_a', p: [4.4, -6.8], r: 90 + (R() - 0.5) * 20 },   // along the sack heap (§7.2)
    { m: 'own:cart_a', p: [6.6, -4.6], r: 90 }, { m: 'own:cart_load_sacks_a', p: [6.6, -4.6], r: 90 },
  ];
  const props = placeProps(local, c[0], c[1], r);
  const t = (r * Math.PI) / 180, w = (x: number, z: number): V2 => [c[0] + x * Math.cos(t) + z * Math.sin(t), c[1] - x * Math.sin(t) + z * Math.cos(t)];
  void w;   // the race carries its own water now (kit.json `water` on edge_millrace_a)
  return { props, water: [] as { poly: V2[] }[] };
}

// ---------------------------------------------------------------- buildings from house pieces
// swapBay: take out a wall bay's pieces (plinth, frame, infill, hole, window, shutters, brace) at a
// bay centre and put others in their place, in the house's style.
const BAY_PIECE = /^own:(plinth_|wall_frame_|infill_|hole_|window_grid|shutters_)/;
function swapBay(props: Prop[], at: V2, put: { m: string; y?: number; dx?: number }[], r: number, style?: string): Prop[] {
  const keep = props.filter((p) => !(BAY_PIECE.test(p.m) && Math.hypot(p.p[0] - at[0], p.p[1] - at[1]) < 0.05));
  const g = props.find((p) => p.g)?.g;
  return [...keep, ...put.map((q) => ({ m: `own:${q.m}${style && !q.m.startsWith('chapel_') && !q.m.startsWith('barn_') && !q.m.startsWith('stable_') ? '#' + style : ''}`, p: at, r, y: q.y ?? 0, g }))];
}
const S75_RIDGE = wallTop(1) + roofApex(7.5) + 0.116;   // the top of a 7.5-span ridge cap above the ground (kit 1.0: from the houses exports)
// The hall's roof sits on hall_post_a's top plates, built to the ground storey's wall top (families/landmarks/build.py)
const HALL_TOP = wallTop(1);

// - chapel(c, r, R): a stone nave 10 x 7.5 (stone_slate) with an arched door at the front's middle bay,
//   lancets in every other bay, a bell-cote on the west gable and a cross on the east, a churchyard
//   in front (lych-gate on the path, headstones, a yew), facing +Z. About 14 x 16 with the yard.
export function chapel(c: V2, r: number, R: Rand): Prop[] {
  const style = 'stone_slate';
  let p = house4(0, 0, { front: ['solid', 'solid', 'solid'], right: ['solid', 'solid'], back: ['solid', 'solid', 'solid'], left: ['solid', 'solid'] }, true, { style, vary: Math.floor(R() * 3) });
  const lancet = [{ m: 'wall_lancet_a' }, { m: 'window_lancet_a', y: 1.3 }];
  p = swapBay(p, [0, 3.75], [{ m: 'wall_door_arched_a' }, { m: 'chapel_door_a', y: 0.15 }], 180, style);
  for (const x of [-2.5, 2.5]) p = swapBay(p, [x, 3.75], lancet, 180, style);
  for (const x of [-2.5, 0, 2.5]) p = swapBay(p, [x, -3.75], lancet, 0, style);
  for (const z of [1.25, -1.25]) { p = swapBay(p, [5, z], lancet, -90, style); p = swapBay(p, [-5, z], lancet, 90, style); }
  const yard: Prop[] = [
    { m: 'own:bellcote_a', p: [-4.75, 0], y: S75_RIDGE, r: 90 }, { m: 'own:cross_ridge_a', p: [4.8, 0], y: S75_RIDGE, r: 90 },
    { m: 'own:lychgate_a', p: [0, 8.2], r: 0 }, { m: 'own:tree_pine_b', p: [-5.6, 6.6], r: R() * 360 }, { m: 'own:lamppost_b', p: [1.6, 8.4], r: 180 },
  ];
  const stones = ['headstone_a', 'headstone_b', 'headstone_a', 'headstone_c'];
  for (let i = 0; i < 6; i++) yard.push({ m: `own:${stones[(i + Math.floor(R() * 4)) % 4]}`, p: [-4.2 + (i % 3) * 1.1 + (R() - 0.5) * 0.2, 5.0 + Math.floor(i / 3) * 1.4], r: 180 + (R() - 0.5) * 12 });
  for (let i = 0; i < 3; i++) yard.push({ m: `own:${stones[i % 4]}`, p: [2.8 + i * 1.1, 5.2 + (i % 2) * 0.3], r: 180 + (R() - 0.5) * 12 });
  return placeProps([...p, ...yard], c[0], c[1], r);
}

// - barn(c, r, R): a boarded barn 12.5 x 10 under a 10.0-span roof, the barn doorway in the front's
//   middle two bays (doors open or shut), hay and a cart at the door, facing +Z.
export function barn(c: V2, r: number, R: Rand): Prop[] {
  const style = 'boarded_shingle';
  let p = house4(0, 0, { front: ['solid', 'solid', 'solid', 'solid'], right: ['solid', 'solid', 'solid'], back: ['solid', 'solid', 'solid', 'solid'], left: ['solid', 'solid', 'solid'] }, true, { style, vary: Math.floor(R() * 3) });
  p = p.filter((q) => !(BAY_PIECE.test(q.m) && Math.abs(q.p[1] - 5) < 0.05 && Math.abs(Math.abs(q.p[0]) - 1.25) < 0.05));
  p = swapBay(p, [0, 5], [{ m: 'wall_barn_doorway_a' }, { m: R() < 0.7 ? 'barn_doors_open_a' : 'barn_doors_a' }], 180, style);
  const yard: Prop[] = [
    { m: 'own:heap_hay_a', p: [-4.6, 6.4], r: R() * 360 }, { m: 'own:haystack_a', p: [8.6, 3.0], r: R() * 360 },
    { m: 'own:cart_a', p: [3.4, 7.6], r: 200 }, { m: 'own:cart_load_hay_a', p: [3.4, 7.6], r: 200 }, { m: 'own:chickens_a', p: [-2.0, 7.0], r: R() * 360 },
  ];
  return placeProps([...p, ...yard], c[0], c[1], r);
}

// - stable(c, r, R): a boarded range 7.5 x 5 with a lean-to of stalls along its front: three bays,
//   each a stable door, closed with lean-to ends; a horse, hay rack and trough outside.
export function stable(c: V2, r: number, R: Rand): Prop[] {
  const style = 'boarded_shingle';
  const p = house4(0, 0, { front: ['solid', 'solid'], right: ['solid'], back: ['solid', 'solid'], left: ['solid'] }, true, { style, vary: Math.floor(R() * 3) });
  const lean: Prop[] = [];
  for (const x of [-1.25, 1.25]) {
    lean.push({ m: `own:leanto_bay_door_a#${style}`, p: [x, 2.5], r: 180 }, { m: 'own:stable_door_a', p: [x, 2.5 + 2.40], r: 180 });
  }
  for (const x of [-2.5, 2.5]) lean.push({ m: `own:leanto_end_a#${style}`, p: [x, 2.5], r: 180 });
  const yard: Prop[] = [
    { m: 'own:horse_a', p: [3.6, 6.2], r: 90 }, { m: 'own:trough_a', p: [-1.6, 6.0], r: 0 }, { m: 'own:heap_hay_a', p: [4.6, 3.6], r: R() * 360 },
    { m: 'own:hitching_rail_a', p: [3.6, 5.2], r: 180 },
  ];
  return placeProps([...p, ...lean, ...yard], c[0], c[1], r);
}

// - marketHall(c, r, R, bays): an open hall on posts, bays x 2.5 long by 10 deep, under the 10.0-span
//   roof (gable ends), stone-flagged, with trestle stalls and goods inside. Long axis X.
export function marketHall(c: V2, r: number, R: Rand, bays = 4, doors: V2[] = []): Prop[] {
  const w = bays * 2.5, out: Prop[] = [];
  // doors of the houses at the hall's open ends (optional): no trestle or goods within 1.6 of one
  const t = (r * Math.PI) / 180, atDoor = (x: number, z: number) => doors.some((d) => Math.hypot(c[0] + x * Math.cos(t) + z * Math.sin(t) - d[0], c[1] - x * Math.sin(t) + z * Math.cos(t) - d[1]) < 1.6);
  const g = `hall@${c[0]},${c[1]}`;
  for (let k = 0; k <= bays; k++) {
    const x = -w / 2 + k * 2.5;
    for (const z of [-5, 5]) out.push({ m: 'own:hall_post_a', p: [x, z], r: 0, g });
    out.push({ m: 'own:hall_tie_a', p: [x, 0], r: 0, g });
  }
  for (let k = 0; k < bays; k++) for (const z of [-5, 5]) out.push({ m: 'own:hall_bay_a', p: [-w / 2 + 1.25 + k * 2.5, z], r: 0, g });
  // the roof, as house4 lays it: strips from 2.5 in, gable ends at both ends (ridge along X)
  for (let x = -w / 2 + 2.5, k = 0; x < w / 2 - 1.25; x += 2.5, k++) out.push({ m: `own:roof_gable40_s100_strip${k % 2 ? '_b' : ''}`, p: [x, 0], y: HALL_TOP, r: 180, g });
  out.push({ m: 'own:roof_gable40_s100_end', p: [w / 2, 0], y: HALL_TOP, r: 0, g }, { m: 'own:roof_gable40_s100_end', p: [-w / 2, 0], y: HALL_TOP, r: 180, g });
  // the floor and the market under it
  for (let x = -w / 2 + 1.25; x < w / 2; x += 2.5) for (const z of [-3.75, -1.25, 1.25, 3.75]) out.push({ m: `own:ground_square_setts_${(Math.round(x + z) & 1) ? 'b' : 'a'}`, p: [x, z], r: 0 });
  for (let k = 0; k < bays; k++) {
    const x = -w / 2 + 1.25 + k * 2.5;
    const g1 = R.pick(['crate_shallow_apples_a', 'crate_shallow_cabbages_a', 'basket_apples_a', 'pot_small_a']), g2 = R.pick(['crate_shallow_apples_a', 'basket_apples_a', 'crate_shallow_cabbages_a']), r1 = R() * 30, r2 = R() * 30;
    if (!atDoor(x, -2.6)) out.push({ m: `own:stall_trestle_${k % 2 ? 'b' : 'a'}`, p: [x, -2.6], r: 180 }, { m: `own:${g1}`, p: [x - 0.4, -2.6], y: 0.815, r: r1 });   // the goods ride their trestle
    if (!atDoor(x, 2.6)) out.push({ m: `own:stall_trestle_${k % 2 ? 'a' : 'b'}`, p: [x, 2.6], r: 0 }, { m: `own:${g2}`, p: [x + 0.4, 2.6], y: 0.815, r: r2 });
  }
  const s1 = R() * 360, s2 = R() * 360;
  if (!atDoor(-w / 2 + 0.9, 0)) out.push({ m: 'own:goods_spill_a', p: [-w / 2 + 0.9, 0], r: s1 });
  if (!atDoor(w / 2 - 0.9, 0.4)) out.push({ m: 'own:goods_spill_b', p: [w / 2 - 0.9, 0.4], r: s2 });
  return placeProps(out, c[0], c[1], r);
}

// ---------------------------------------------------------------- the skyline: church, coaching inn, manor
// - church(c, r, R, cap): a stone nave 15 x 7.5 (stone_slate) with lancets in every bay and an arched
//   south door, the tower (tower_church_a, 12.85 to its merlons) against the west gable with a spire
//   (to 20.3) or a pyramid cap, and a churchyard in front: lych-gate, headstones, a yew, varied by seed. Facing +Z.
export function church(c: V2, r: number, R: Rand, cap?: 'spire' | 'pyramid'): Prop[] {
  const style = 'stone_slate';
  let p = house4(0, 0, { front: ['solid', 'solid', 'solid', 'solid'], right: ['solid', 'solid'], back: ['solid', 'solid', 'solid', 'solid'], left: ['solid', 'solid'] }, true, { style, vary: Math.floor(R() * 3) });
  const lancet = [{ m: 'wall_lancet_a' }, { m: 'window_lancet_a', y: 1.3 }];
  for (const x of [-3.75, -1.25, 1.25, 3.75]) {
    p = swapBay(p, [x, 3.75], x === 1.25 ? [{ m: 'wall_door_arched_a' }, { m: 'chapel_door_a', y: 0.15 }] : lancet, 180, style);
    p = swapBay(p, [x, -3.75], lancet, 0, style);
  }
  for (const z of [1.25, -1.25]) p = swapBay(p, [6.25, z], lancet, -90, style);
  // the tower against the west gable (its door to the west would face the yard; it faces +Z here)
  const tx = -6.25 - 2.1 - 0.02, top = cap ?? (R() < 0.7 ? 'spire' : 'pyramid');
  const yard: Prop[] = [
    { m: 'own:tower_church_a', p: [tx, 0], r: 180 }, { m: `own:${top === 'spire' ? 'spire_a' : 'tower_cap_a'}`, p: [tx, 0], r: 180 },
    { m: 'own:cross_ridge_a', p: [6.0, 0], y: S75_RIDGE, r: 90 },
    { m: 'own:lychgate_a', p: [1.25, 9.0], r: 0 }, { m: 'own:lamppost_b', p: [3.0, 9.2], r: 180 },
  ];
  // the churchyard varies by seed: which trees stand where, how full each plot of graves is, a bench
  // by the path now and then (the path runs from the lych-gate, x 1.25, to the door)
  const jit = (v: number) => v + (R() - 0.5) * 0.8;
  const west = R.pick(['tree_pine_c', 'tree_pine_c', 'tree_pine_b', 'tree_oak_a', '']), east = R.pick(['tree_oak_b', 'tree_lime_a', 'tree_birch_a', 'tree_apple_a', 'tree_pine_c', '']);
  if (west) yard.push({ m: `own:${west}`, p: [jit(-7.4), jit(6.4)], r: R() * 360 });
  if (east) yard.push({ m: `own:${east}`, p: [jit(8.6), jit(6.8)], r: R() * 360 });
  const stones = ['headstone_a', 'headstone_b', 'headstone_a', 'headstone_c'], st = () => `own:${R.pick(stones)}`;
  const rowsW = 1 + Math.floor(R() * 3), rowsE = 1 + Math.floor(R() * 2), full = 0.6 + R() * 0.35;
  for (let j = 0; j < rowsW; j++) for (let i = 0; i < 4; i++) if (R() < full) yard.push({ m: st(), p: [-5.0 + i * 1.15 + (R() - 0.5) * 0.25, 5.2 + j * 1.4 + (R() - 0.5) * 0.2], r: 180 + (R() - 0.5) * 16 });
  for (let j = 0; j < rowsE; j++) for (let i = 0; i < 2; i++) if (R() < full) yard.push({ m: st(), p: [3.6 + i * 1.2 + (R() - 0.5) * 0.25, 5.4 + j * 1.5 + (R() - 0.5) * 0.2], r: 180 + (R() - 0.5) * 16 });
  if (R() < 0.5) yard.push({ m: 'own:bench_a', p: [-0.3, 6.6 + R() * 1.2], y: 0.48, r: 90 });   // its origin is a wall_base point, 0.48 up
  for (let k = 0; k < 4; k++) yard.push({ m: `own:${R() < 0.5 ? 'tuft_grass_a' : 'tuft_flowers_a'}`, p: [-6 + R() * 12, 4.8 + R() * 3.6], r: R() * 360 });
  return placeProps([...p, ...yard], c[0], c[1], r);
}

// - coachingInn(c, r, R): a two-storey jettied inn 15 x 7.5 (oak_limewash) with a carriage arch
//   through its ground storey (the barn doorway piece, front and back), its door and inn sign on the
//   street, tables outside; behind, a yard with a first-floor gallery along the back wall, a stable, a
//   well and a coach (a cart). Facing +Z. About 15 x 22.
export function coachingInn(c: V2, r: number, R: Rand): Prop[] {
  const style = R.pick(['oak_limewash', 'redtile_ochre', 'brick_tar']);
  let p = house2(0, 0,
    { front: ['window', 'window', 'solid', 'solid', 'dl', 'dr'], right: ['window', 'solid'], back: ['window', 'solid', 'solid', 'window', 'window'], left: ['solid', 'window'] },
    { front: ['window+open', 'window', 'window', 'window', 'window+closed'], right: ['window', 'solid'], back: ['window', 'window', 'solid', 'window', 'window'], left: ['window', 'solid'] },
    -3.75, { vary: Math.floor(R() * 3), style, lit: true });
  // the carriage arch: two bays front and back become the doorway piece, centred on their join (x 1.25)
  const strip = (q: Prop[], z: number) => q.filter((x) => !(BAY_PIECE.test(x.m) && Math.abs(x.p[1] - z) < 0.05 && (Math.abs(x.p[0] - 0) < 0.05 || Math.abs(x.p[0] - 2.5) < 0.05)));
  p = strip(strip(p, 3.75), -3.75);
  p = swapBay(p, [1.25, 3.75], [{ m: 'wall_passage_a' }], 180, style);
  p = swapBay(p, [1.25, -3.75], [{ m: 'wall_passage_a' }], 0, style);
  // the dark core of the ground storey splits round the passage (x -0.25 .. 2.75)
  p = p.filter((x) => !(x.m.startsWith('core:') && (x.y ?? 0) < 1));
  p.push({ m: `core:6.70x${(STOREY.ground - 0.1).toFixed(2)}x6.90`, p: [-3.85, 0], g: p[0].g }, { m: `core:4.15x${(STOREY.ground - 0.1).toFixed(2)}x6.90`, p: [5.08, 0], g: p[0].g });
  const yard: Prop[] = [
    { m: 'own:sign_trade_tankard_a', p: [5.0, 3.75 + 0.14], y: STOREY.ground - 0.4, r: 180 }, { m: 'own:sign_board_a', p: [-3.75, 3.75 + 0.14], y: STOREY.ground - 0.35, r: 180 },   // under the 3.10 plate
    { m: 'own:tavern_table_a', p: [-3.8, 5.6], r: 0 }, { m: 'own:tavern_table_b', p: [-6.4, 5.4], r: (R() - 0.5) * 20 }, { m: 'own:dog_lying_a', p: [4.2, 4.6], r: 200 },
    { m: 'own:hitching_rail_a', p: [7.0, 4.35], r: 180 }, { m: 'own:horse_a', p: [7.3, 5.1], r: 0 },   // rail against the front, the horse alongside it (CRITIQUE §7.1)
  ];
  for (const x of [-5, -2.5, 3.75, 6.25]) yard.push({ m: 'own:inn_gallery_a', p: [x, -3.75 - 0.45], r: 0 });   // the back wall's upper face is 0.45 out (the jetty)
  yard.push(...placeProps(stable([0, 0], 0, R), -1.5, -14.5, 0), { m: 'own:well_base_a', p: [5.5, -9.5], r: 0 }, { m: 'own:well_canopy_a', p: [5.5, -9.5], r: 0 },
    { m: 'own:cart_a', p: [1.25, -8.6], r: 90 }, { m: 'own:cart_load_sacks_a', p: [1.25, -8.6], r: 90 }, { m: 'own:barrel_a', p: [-5.6, -6.0], r: 0 }, { m: 'own:barrel_a', p: [-6.2, -6.4], r: 30 });
  return placeProps([...p, ...yard], c[0], c[1], r);
}

// - manor(c, r, R): a two-storey stone manor 15 x 7.5 (stone_slate), hipped both ends, door at the
//   middle, behind a walled forecourt (the lines family's low wall, gate piers with ball finials), urns and
//   clipped trees along the path, a statue, hedges. Facing +Z. About 18 x 17.
export function manor(c: V2, r: number, R: Rand): Prop[] {
  const style = 'stone_slate';
  const p = house2(0, 0,
    { front: ['window', 'window', 'dl', 'dr', 'window', 'window'], right: ['window', 'window'], back: ['window', 'solid', 'window', 'solid', 'window'], left: ['window', 'window'] },
    { front: ['window', 'window', 'window', 'window', 'window'], right: ['window', 'solid'], back: ['window', 'window', 'solid', 'window', 'window'], left: ['solid', 'window'] },
    -5.0, { vary: Math.floor(R() * 3), style, hip: 'both', lit: true });
  const yard: Prop[] = [];
  const zf = 3.75 + 8.0, xw = 8.75;   // the forecourt: front wall at zf, side walls at +-xw back to the house
  for (let x = -xw + 1.25; x <= xw - 1.25; x += 2.5) {
    if (Math.abs(x) < 1.3) { yard.push({ m: 'own:gate_lowwall_a', p: [0, zf], r: 0 }); continue; }
    yard.push({ m: `own:lowwall_span_${R.pick(['a', 'a', 'c'])}`, p: [x, zf], r: 0 });
  }
  for (const sx of [-1, 1]) {
    for (let z = 4.2 + 1.25; z <= zf - 1.25; z += 2.5) yard.push({ m: `own:lowwall_span_${R.pick(['a', 'b'])}`, p: [sx * xw, z], r: 90 });
    yard.push({ m: 'own:lowwall_corner_a', p: [sx * xw, zf], r: sx > 0 ? 0 : 90 }, { m: 'own:lowwall_end_a', p: [sx * xw, 4.2], r: 90 });
  }
  for (const z of [6.0, 8.6]) for (const sx of [-1, 1]) yard.push({ m: 'own:pot_plant_c', p: [sx * 1.4, z], r: R() * 360 });
  yard.push({ m: 'own:statue_b', p: [-4.8, 7.6], r: 180 }, { m: 'own:tree_planter_a', p: [4.8, 7.4], r: R() * 360 });
  for (const sx of [-1, 1]) for (const x of [3.0, 5.6]) yard.push({ m: 'own:bush_hedge_a', p: [sx * x, 5.0], r: 0 });
  // the gate's lamps on the kerb line, 0.2 into the street (CRITIQUE §6)
  yard.push({ m: 'own:lamppost_a', p: [-1.9, zf + 0.45], r: 0 }, { m: 'own:lamppost_a', p: [1.9, zf + 0.45], r: 0 });
  return placeProps([...p, ...yard], c[0], c[1], r);
}
