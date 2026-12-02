// The houses family's scenes: single houses, streets, styles, the kit sheet, roofs and holes. The town is
// in gen/scenes.ts; the other families' scenes are in their own folders.
import { DAY, DUSK, ground, onWall } from '../../rig/src/kitscene';
import { wallRun, house4, house2, houseL, placeProps, styled, STYLE_GEOM, wallTop, STOREY } from './builders';
import { dressStreet, placeSet } from '../../rig/src/dress';
import { decorate } from '../attachments/scenes';
import type { SceneDesc, Prop } from '../../rig/src/scene';
export type { Prop, LightDesc, TimeDesc, SceneDesc } from '../../rig/src/scene';   // older imports read the types from here
export { wallRun, house4, house2, placeProps, styled, STYLE_GEOM } from './builders';

export const HOUSE2: SceneDesc = {
  name: 'house2', size: [40, 40], base: 'grass', focus: [0, 0], time: 'day', times: { day: DAY, dusk: DUSK },
  regions: [{ mat: 'dirt', rect: [-14, 4.6, 14, 7.4], jitter: 0.3 }, { mat: 'dirt', rect: [-1, 3.6, 1, 4.8], jitter: 0.2 }],
  props: house2(0, 0, {
    front: ['window+open', 'dl', 'dr', 'window+open'], right: ['window', 'solid'],
    back: ['window', 'dl', 'dm', 'dm', 'dr'], left: ['solid', 'window+closed'],
  }, {
    front: ['window+closed', 'window+open', 'window'], right: ['solid', 'window+open'],
    back: ['window', 'solid', 'window'], left: ['window+open', 'solid'],
  }),
  lights: [],
  actors: [{ id: 'hero', model: 'own:figure_vanguard_medium', at: [-2.0, 5.6], face: 15, do: { type: 'idle' as const } }],
};
// A prop on a wall face: wall plane z = wz facing +Z (r 180) or -Z (r 0); at x, height y.

// The street test: three houses around a cobbled road, at the game camera. North side: a
// one-storey house with a turned front (A) and a jettied two-storey house (B), fronts to the
// road; south side: a small house turned gable-end to the road (C).
const A = house4(-8, -7.75, { front: ['window+open', 'dl', 'dr', 'window+open'], right: ['window', 'solid'], back: ['solid', 'window', 'solid'], left: ['solid', 'window+closed'] },
  true, { vary: 0, cross: -1.25, chimney: 2.5, lit: true });
const B = house2(5, -7.75, { front: ['window+open', 'dl', 'dr', 'window+open'], right: ['window', 'solid'], back: ['window', 'dl', 'dm', 'dm', 'dr'], left: ['solid', 'window+closed'] },
  { front: ['window+closed', 'window+open', 'window'], right: ['solid', 'window+open'], back: ['window', 'solid', 'window'], left: ['window+open', 'solid'] }, -2.5, { vary: 1, lit: true });
const Cc = placeProps(house4(0, 0, { front: ['dl', 'dr', 'window+open'], right: ['window', 'window+open'], back: ['window', 'solid'], left: ['solid', 'window'] },
  true, { vary: 2, chimney: -1.25, lit: true }), -1.5, 7.75, 90);
export const STREET: SceneDesc = {
  name: 'street', size: [44, 40], base: 'grass', focus: [-1.5, 0], time: 'day', times: { day: DAY, dusk: DUSK },
  regions: [{ mat: 'cobble', rect: [-20, -3.2, 20, 3.2], jitter: 0.25 }, { mat: 'dirt', rect: [-11, -4.1, -7, -3.1], jitter: 0.2 }, { mat: 'dirt', rect: [3.2, -4.1, 6.8, -3.1], jitter: 0.2 }],
  props: [
    ...A, ...B, ...Cc,
    // A: lantern beside the door, flower boxes under both front windows, a barrel and a crate
    onWall('wall_lantern_a', -10.45, -4, 3.1, 1, [0.38, -0.24]),
    onWall('window_box_flowers_a', -11.5, -4, 1.5, 1), onWall('window_box_flowers_a', -6.5, -4, 1.5, 1),
    ground('barrel_a', -10.95, -3.45), ground('crate_a', -12.4, -3.5, 12),
    // B: an inn: hanging sign beside the door, lantern, barrels stacked by the wall
    onWall('sign_hanging_a', 3.55, -4, 3.0, 1), onWall('wall_lantern_a', 6.45, -4, 3.1, 1, [0.38, -0.24]),
    onWall('window_box_flowers_a', 2.5, -4, 1.5, 1),
    ground('barrel_a', 1.0, -3.45), ground('barrel_a', 1.75, -3.35, 20), ground('crate_a', 8.9, -3.5, -8),
    // C: by its street-facing gable
    ground('barrel_a', -4.6, 3.6), ground('crate_a', 1.6, 3.65, 25),
  ],
  lights: [],
  actors: [
    { id: 'hero', model: 'own:figure_vanguard_medium', at: [-1.0, 0.6], face: 15, do: { type: 'idle' as const } },
    { id: 'ranger', model: 'own:figure_warden_medium', at: [-6.0, -1.2], face: 200, do: { type: 'idle' as const } },
  ],
};
// ---------- styles ----------
const ONE = { front: ['window+open', 'dl', 'dr', 'window+open'], right: ['window', 'solid'], back: ['solid', 'window', 'solid'], left: ['solid', 'window+closed'] };
const STYLE_NAMES = Object.keys(STYLE_GEOM);
// One house per style, same footprint, in a 3 x 2 grid.
export const STYLES: SceneDesc = {
  name: 'styles', size: [52, 44], base: 'grass', focus: [0, 0], time: 'day', times: { day: DAY, dusk: DUSK },
  regions: [],
  props: STYLE_NAMES.flatMap((st, i) => house4(((i % 3) - 1) * 15, Math.floor(i / 3) * 15 - 7.5, ONE, true, { vary: i, chimney: 2.5, lit: true, style: st })),
  lights: [], actors: [],
};
// Plaster colours (request plaster_colours_a, kit 1.4): a row of oak_limewash houses on a street, each in one of the
// plaster drawings' new ramps (gold, blue, pine, red, cloth) and bone for reference, via the swatch's p=<ramp>:plaster3.
const PLASTER_ROW = ['bone', 'gold', 'blue', 'pine', 'red', 'cloth'];
const PLASTER_ROW_QUIET = ['bone', 'ochre', 'woad', 'sage', 'rose', 'dirt'];   // the quiet plaster ramps (kit 1.4), a second row to the east (x + 70)
export const PLASTER_COLOURS: SceneDesc = {
  name: 'plaster-colours', size: [220, 30], base: 'grass', focus: [0, 0], time: 'day', times: { day: DAY, dusk: DUSK },
  regions: [{ mat: 'cobble', rect: [-36, 4.2, 106, 9], jitter: 0.2 }],
  props: PLASTER_ROW.flatMap((c, i) => house2((i - 2.5) * 11, 0, { front: ['window+open', 'dl', 'dr', 'window+open'], right: ['window', 'solid'], back: ['solid', 'window', 'solid'], left: ['solid', 'window+closed'] },
    { front: ['window+closed', 'window+open', 'window'], right: ['solid', 'window+open'], back: ['window', 'solid', 'window'], left: ['window+open', 'solid'] }, 2.5, { vary: i, lit: true, style: 'oak_limewash' })
    .map((p) => (p.m.includes('#oak_limewash') ? { ...p, m: p.m.replace('#oak_limewash', `#oak_limewash~p=${c}:${i % 2 ? 'plaster2' : 'plaster3'}`) } : p)))
    .concat(PLASTER_ROW_QUIET.flatMap((c, i) => house2((i - 2.5) * 11 + 70, 0, { front: ['window+open', 'dl', 'dr', 'window+open'], right: ['window', 'solid'], back: ['solid', 'window', 'solid'], left: ['solid', 'window+closed'] },
      { front: ['window+closed', 'window+open', 'window'], right: ['solid', 'window+open'], back: ['window', 'solid', 'window'], left: ['window+open', 'solid'] }, 2.5, { vary: i + 3, lit: true, style: 'oak_limewash' })
      .map((p) => (p.m.includes('#oak_limewash') ? { ...p, m: p.m.replace('#oak_limewash', `#oak_limewash~p=${c}:${i % 2 ? 'plaster2' : 'plaster3'}`) } : p)))),
  lights: [], actors: [],
};
// Street v2: a 10-wide road; far side two-storey (one with a shop front), near side low and
// set back behind yards (one turned gable-end to the road).
const N1 = house2(-13, -9.75, { front: ['window+open', 'dl', 'dr', 'window+open'], right: ['window', 'solid'], back: ['window', 'solid', 'window'], left: ['solid', 'window+closed'] },
  { front: ['window+closed', 'window+open', 'window'], right: ['solid', 'window+open'], back: ['window', 'solid', 'window'], left: ['window+open', 'solid'] }, 2.5, { vary: 0, lit: true, style: 'oak_limewash' });
const N2 = house2(0, -9.75, { front: ['shop', 'dl', 'dr', 'window'], right: ['window', 'solid'], back: ['solid', 'window', 'solid'], left: ['solid', 'window'] },
  { front: ['window+open', 'window', 'window+open'], right: ['window', 'solid'], back: ['window', 'solid', 'window'], left: ['solid', 'window+open'] }, -2.5, { vary: 1, lit: true, style: 'brick_tar' });
const N3 = house2(13, -9.75, { front: ['window+closed', 'dl', 'dr', 'window'], right: ['solid', 'window'], back: ['window', 'solid', 'window'], left: ['window', 'solid'] },
  { front: ['window', 'window+closed', 'window+open'], right: ['window+open', 'solid'], back: ['solid', 'window', 'solid'], left: ['solid', 'window'] }, 2.5, { vary: 2, lit: true, style: 'boarded_shingle' });
const S1 = placeProps(house4(0, 0, ONE, true, { vary: 3, chimney: -2.5, lit: true, style: 'thatch_pink' }), -8, 12.75, 180);
const S2 = placeProps(house4(0, 0, { front: ['dl', 'dr', 'window+open'], right: ['window', 'window+open'], back: ['window', 'solid'], left: ['solid', 'window'] }, true,
  { vary: 4, chimney: -1.25, lit: true, style: 'stone_slate' }), 8, 13.0, 90);
// Ground for the street from the ground family (families/ground/README.md): a 10-wide road of
// cobble tiles (never rotated; variants mixed, _a most common), cobble-to-grass edges along both
// road edges (surface on +Z), a doorstep apron at every door slice (same origin and turn as the
// slice), and a path up the thatched cottage's yard. The procedural ground drops to -0.08.
function streetGround(houses: Prop[][]): Prop[] {
  const out: Prop[] = [], VAR = ['a', 'a', 'b', 'a', 'c', 'a', 'b', 'a', 'a', 'c'];
  let k = 0;
  for (let z = -3.75; z <= 3.75; z += 2.5) for (let x = -28.75; x <= 28.75; x += 2.5) out.push(ground(`cobble_tile_${VAR[k++ % VAR.length]}`, x, z, 0));
  const doors: [number, number][] = [];
  houses.forEach((h, hi) => {
    for (const p of h) {
      const m = /own:door_slice_([lmr])/.exec(p.m);
      if (!m || (p.y ?? 0) > 0.5) continue;
      const kind = hi === 3 ? 'path' : 'flag';   // the thatched cottage gets a worn earth apron
      out.push({ m: `own:apron_${kind}_${m[1]}`, p: p.p, r: p.r });
      doors.push(p.p);
    }
  });
  // road edges, except where an apron already runs over them
  const free = (x: number, z: number) => !doors.some(([dx, dz]) => Math.abs(dx - x) < 2.0 && Math.abs(dz - z) < 2.5);
  k = 0;
  for (let x = -28.75; x <= 28.75; x += 2.5) {
    if (free(x, -5)) out.push(ground(`edge_cobble_grass_${k % 3 === 2 ? 'b' : 'a'}`, x, -5, 0));     // road on +Z
    if (free(x, 5)) out.push(ground(`edge_cobble_grass_${k % 3 === 1 ? 'b' : 'a'}`, x, 5, 180));     // road on -Z
    k++;
  }
  // the cottage's yard: cobble-to-path transition at the road, then path to the door
  for (const x of [-8.75, -6.25]) out.push(ground('ground_cobble_path_a', x, 6.25, 0), ground(x < -7 ? 'path_tile_b' : 'path_tile_a', x, 8.75, 0));
  return out;
}

export const STREET2: SceneDesc = {
  name: 'street2', size: [64, 52], base: 'grass', focus: [0, 0], time: 'day', times: { day: DAY, dusk: DUSK },
  groundY: -0.08,   // kit ground tiles cover the road and yards; the procedural ground shows as lawn only
  regions: [{ mat: 'dirt', rect: [-13, 5, -3, 9], jitter: 0.4 }, { mat: 'dirt', rect: [3.5, 5, 12.5, 8], jitter: 0.4 }],
  props: [
    ...N1, ...N2, ...N3, ...S1, ...S2, ...streetGround([N1, N2, N3, S1, S2]),
  ],
  // Dressed from the kit metadata: wall-base clusters (cellar at the inn, market at the shop,
  // yard elsewhere), props beside doors, lanterns over doors; plus a stall, a well and a cart as sets.
  dress: (meta) => {
    // attachments (window boxes, lanterns, signs, awnings, downpipes, ivy, benches, firewood) by
    // the attachments family's decorate(); then ground clusters on the plinths it left free
    const att = [N1, N2, N3, S1, S2].flatMap((h, i) => decorate(h, { seed: i }));
    return [...att, ...dressStreet([...N1, ...N2, ...N3, ...S1, ...S2], meta, { seed: 11, lanterns: false, besideDoor: 0, occupied: att,
      themes: { 'house@-13,': 'cellar', 'house@0,-9.75': 'market', 'house@13,': 'yard' } }),
    ...placeSet(meta, ['stall_frame_a', 'stall_cloth_red_a', 'stall_goods_produce_a'], 1.8, 0.4, 180),   // in the road, clear of the shop's own awning
    ...placeSet(meta, ['well_base_a', 'well_frame_a', 'well_bucket_a'], 6.5, 1.8, 30),
    ...placeSet(meta, ['cart_a', 'cart_load_hay_a'], 11.6, -3.4, 200),
    ground('basket_apples_a', 0.0, 0.9, 20), ground('crate_shallow_cabbages_a', 3.7, 0.7, -10), ground('sack_open_a', 3.9, 1.6, 40),
    ground('bucket_water_a', 7.6, 1.2, 0), ground('pot_a', -0.2, 1.8, 10),
  ]; },
  lights: [],
  actors: [
    { id: 'hero', model: 'own:figure_vanguard_medium', at: [-3.0, 1.2], face: 15, do: { type: 'idle' as const } },
    { id: 'ranger', model: 'own:figure_warden_medium', at: [-7.0, 2.4], face: 200, do: { type: 'idle' as const } },
  ],
};
// Street v3: street v2's houses, each broken out of its box by an extension.
const sty = (p: Prop, style: string): Prop => ({ ...p, m: `${p.m}#${style}` });
const N1x = house2(-13, -9.75, { front: ['window+open', 'dl', 'dr', 'window+open'], right: ['window', 'solid'], back: ['window', 'solid', 'window'], left: ['solid', 'window+closed'] },
  { front: ['window+closed', 'window+open', 'window'], right: ['window+open', 'udoor'], back: ['window', 'solid', 'window'], left: ['window+open', 'solid'] }, 2.5, { vary: 0, lit: true, style: 'oak_limewash' });
export const STREET3: SceneDesc = {
  ...STREET2, name: 'street3',
  props: [
    ...N1x, ...N2, ...N3, ...S1, ...S2,
    // N1, oak inn: external stair up its right side to an upper door, a chimney on its left gable
    sty(ground('stair_ext_wood_a', -7.55, -11.0, -90), 'oak_limewash'), sty(ground('chimney_gable_s84_a', -18, -9.75, 90), 'oak_limewash'),
    // N2, brick shop: a gable-end chimney on its right end
    sty(ground('chimney_gable_s84_a', 5, -9.75, -90), 'brick_tar'),
    // N3, boarded house: two dormers on the front slope, a lean-to along its right side
    sty(ground('dormer_gable_a', 11.75, -5.55, 180, wallTop(2)), 'boarded_shingle'), sty(ground('dormer_gable_a', 14.25, -5.55, 180, wallTop(2)), 'boarded_shingle'),
    sty(ground('leanto_bay_a', 18, -8.5, -90), 'boarded_shingle'), sty(ground('leanto_bay_a', 18, -11.0, -90), 'boarded_shingle'),
    sty(ground('leanto_end_a', 18, -7.25, -90), 'boarded_shingle'), sty(ground('leanto_end_a', 18, -12.25, -90), 'boarded_shingle'),
    // S1, thatched cottage: a gabled porch over its door
    sty(ground('porch_gable_a', -8, 9.0, 0), 'thatch_pink'),
    ...STREET2.props.slice(N1.length + N2.length + N3.length + S1.length + S2.length),
  ].map((p) => (p.g === undefined && /#(oak_limewash|brick_tar|boarded_shingle|thatch_pink)/.test(p.m) ? p : p)),
};
export const HOUSE3: SceneDesc = {
  name: 'house3', size: [36, 36], base: 'grass', focus: [0, 0], time: 'day', times: { day: DAY, dusk: DUSK },
  regions: [{ mat: 'dirt', rect: [-12, 4.4, 12, 7.2], jitter: 0.3 }, { mat: 'dirt', rect: [-1, 3.6, 1, 4.6], jitter: 0.2 }],
  props: house4(0, 0, {
    front: ['window+open', 'dl', 'dr', 'window+open'], right: ['window', 'solid'],
    back: ['solid', 'window', 'solid'], left: ['solid', 'window+closed'],
  }, true, { vary: 0, cross: -1.25, chimney: 2.5, lit: true }),
  lights: [],
  actors: [{ id: 'hero', model: 'own:figure_vanguard_medium', at: [-2.0, 5.4], face: 15, do: { type: 'idle' as const } }],
};
export const HOUSE: SceneDesc = {
  name: 'house', size: [36, 36], base: 'grass', focus: [0, 0], time: 'day', times: { day: DAY, dusk: DUSK },
  regions: [{ mat: 'dirt', rect: [-12, 4.4, 12, 7.2], jitter: 0.3 }, { mat: 'dirt', rect: [-1, 3.6, 1, 4.6], jitter: 0.2 }],
  props: house4(0, 0, {
    front: ['window+open', 'dl', 'dr', 'window+open'],
    right: ['window', 'window+closed'],
    back: ['window', 'dl', 'dm', 'dm', 'dr'],
    left: ['solid', 'window+open'],
  }),
  lights: [],
  actors: [{ id: 'hero', model: 'own:figure_vanguard_medium', at: [-2.0, 5.4], face: 15, do: { type: 'idle' as const } }],
};
const RUNS: [number, string[]][] = [
  [6, ['solid', 'window+open', 'solid']],
  [-3, ['window', 'dl', 'dr', 'window+closed']],
  [-12, ['solid', 'dl', 'dm', 'dm', 'dr', 'window+open']],
];
export const KIT: SceneDesc = {
  name: 'kit', size: [44, 48], base: 'grass', focus: [0, -3], time: 'day', times: { day: DAY, dusk: DUSK },
  regions: RUNS.map(([z]) => ({ mat: 'dirt' as const, rect: [-11, z + 0.6, 11, z + 3.0] as [number, number, number, number], jitter: 0.3 })),
  props: RUNS.flatMap(([z, segs]) => { const w = segs.reduce((a, s) => a + (s[0] === 'd' && s.length === 2 ? 1.25 : 2.5), 0); return wallRun(-w / 2, z, segs); }),
  lights: [],
  actors: RUNS.map(([z], i) => ({ id: 'hero' + i, model: 'own:figure_vanguard_medium', at: [-4.2, z + 1.6] as [number, number], face: 15, do: { type: 'idle' as const } })),
};
// Roof shapes: hipped ends (one, both), a hipped two-storey, a pyramid, an L house with a
// valley and a hipped outer corner, a 10-wide barn span.
const RW = (n: number, win = 'window') => Array.from({ length: n }, (_, i) => (i % 2 ? 'solid' : win));
export const ROOFS: SceneDesc = {
  name: 'roofs', size: [70, 56], base: 'grass', focus: [0, 0], time: 'day', times: { day: DAY, dusk: DUSK }, regions: [], lights: [],
  props: [
    ...house4(-17, -10, { front: ['window+open', 'dl', 'dr', 'window+open'], right: RW(2), back: RW(3), left: RW(2) }, true, { vary: 0, chimney: 0, lit: true, style: 'oak_limewash', hip: 'both' }),
    ...house4(-3.75, -10, { front: ['window', 'dl', 'dr'], right: RW(2), back: RW(2), left: RW(2) }, true, { vary: 1, chimney: 0, lit: true, style: 'stone_slate', hip: 'right' }),
    ...house4(8.75, -10, { front: ['dl', 'dr', 'window+open'], right: RW(2), back: RW(2), left: RW(2) }, true, { vary: 2, lit: true, style: 'thatch_pink', hip: 'both' }),
    ...house4(20, -11.25, { front: ['window', 'dl', 'dr'], right: RW(1), back: RW(2), left: RW(1) }, true, { vary: 0, lit: true, style: 'redtile_ochre', hip: 'both' }),
    ...house2(-15, 6, { front: ['window+open', 'dl', 'dr', 'window+open'], right: RW(2), back: RW(3), left: RW(2) },
      { front: ['window', 'window+open', 'window'], right: RW(2, 'window+open'), back: RW(3), left: RW(2) }, 0, { vary: 1, lit: true, style: 'brick_tar', hip: 'both' }),
    ...houseL(1.25, 3.75, { back: RW(4), left: RW(2), front: ['dl', 'dr'], wingLeft: RW(1), wingFront: ['window+open', 'solid'], right: RW(4) }, { vary: 2, chimney: -3.75, lit: true, style: 'boarded_shingle' }),
    ...house4(18.75, 5, { front: ['window', 'dl', 'dm', 'dm', 'dr', 'window'], right: RW(3), back: RW(4), left: RW(3) }, true, { vary: 0, lit: true, style: 'boarded_shingle' }),
  ],
  actors: [{ id: 'hero', model: 'own:figure_vanguard_medium', at: [-6, 0], face: 15, do: { type: 'idle' as const } }],
};
// Holes for the landmarks family: an arched door and lancets in a stone wall, a barn doorway in a
// boarded wall, a lean-to with a stable door.
const HB = (m: string, x: number, style: string, y = 0, extra: Partial<Prop> = {}): Prop => ({ m: `own:${m}#${style}`, p: [x, 0], y, r: 180, g: 'holes-' + style, ...extra });
export const HOLES: SceneDesc = {
  name: 'holes', size: [44, 36], base: 'grass', focus: [0, 0], time: 'day', times: { day: DAY, dusk: DUSK }, regions: [], lights: [],
  props: [
    HB('wall_end_l', -12.5, 'stone_slate'), HB('wall_lancet_a', -11.25, 'stone_slate'), HB('window_lancet_a', -11.25, 'stone_slate', 1.5), HB('wall_door_arched_a', -8.75, 'stone_slate'),
    HB('wall_lancet_a', -6.25, 'stone_slate'), HB('window_lancet_a', -6.25, 'stone_slate', 1.5), HB('wall_end_r', -5, 'stone_slate'),
    { m: `core:7.20x${(STOREY.ground - 0.1).toFixed(2)}x4.00`, p: [-8.75, -2.2], g: 'holes-stone_slate' },
    HB('wall_end_l', 0, 'boarded_shingle'), HB('wall_barn_doorway_a', 2.5, 'boarded_shingle'), HB('wall_end_r', 5, 'boarded_shingle'),
    { m: `core:4.70x${(STOREY.ground - 0.1).toFixed(2)}x4.00`, p: [2.5, -2.2], g: 'holes-boarded_shingle' },
    HB('plinth_rubble_a', 10, 'oak_limewash'), HB('wall_frame_post_a', 10, 'oak_limewash'), HB('infill_rubble_plaster__solid', 10, 'oak_limewash'), HB('wall_end_l', 8.75, 'oak_limewash'), HB('wall_end_r', 11.25, 'oak_limewash'),
    HB('leanto_bay_door_a', 10, 'oak_limewash'), { m: `core:2.20x${(STOREY.ground - 0.1).toFixed(2)}x3.00`, p: [10, -1.8], g: 'holes-oak_limewash' },
  ],
  actors: [{ id: 'hero', model: 'own:figure_vanguard_medium', at: [-8.75, 2.4], face: 15, do: { type: 'idle' as const } }],
};

// The 32° roof test (visibility.md rule 8, request roof_gable32_s100_strip): a two-storey hall 10 deep between two
// 7.5-deep 40° neighbours on a cobbled street, the hall's roof at 40° (roof32-40) or swapped to the 32° set (roof32-32).
// Shot at the kit camera in four views with rig/scripts/quietshots.ts.
function roof32Test(low: boolean): SceneDesc {
  const st = { lit: false, style: 'oak_limewash', storeys: 2 } as const;
  const hall = house4(0, -1.25, { front: ['window', 'window', 'dl', 'dr', 'window'], right: ['window', 'solid', 'window'], back: ['window', 'solid', 'solid', 'window'], left: ['window', 'solid', 'window'] }, true, { ...st, vary: 1 })
    .map((p) => (low ? { ...p, m: p.m.replace('roof_gable40_s100_', 'roof_gable32_s100_') } : p));
  const nb = (cx: number, v: number, hip?: 'left' | 'right') => house4(cx, 0, { front: ['window', 'dl', 'dr'], right: ['window', 'solid'], back: ['solid', 'window'], left: ['solid', 'window'] }, true, { ...st, vary: v, hip });
  return {
    name: low ? 'roof32-32' : 'roof32-40', size: [44, 40], base: 'grass', focus: [0, 1], time: 'day', times: { day: DAY, dusk: DUSK },
    regions: [{ mat: 'cobble', rect: [-22, 4.2, 22, 9.5], jitter: 0.2 }, { mat: 'cobble', rect: [-22, -11.5, 22, -6.2], jitter: 0.2 }],
    props: [...nb(-10, 0), ...hall, ...nb(10, 2)], lights: [], actors: [],
  };
}
const ROOF32_40 = roof32Test(false), ROOF32_32 = roof32Test(true);

export const scenes = { 'roof32-40': ROOF32_40, 'roof32-32': ROOF32_32, holes: HOLES, roofs: ROOFS, street3: STREET3, street2: STREET2, styles: STYLES, 'plaster-colours': PLASTER_COLOURS, street: STREET, house3: HOUSE3, house2: HOUSE2, house: HOUSE, kit: KIT };
