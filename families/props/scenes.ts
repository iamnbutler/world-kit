// Scenes for the props family. Add scenes here; they appear in the viewer's
// scene list (?scene=<name>). Helpers: ../kitscene (ground, onWall, sheet, DAY, DUSK).
import type { SceneDesc } from '../houses/scenes';
import { sheet, ground, DAY, DUSK } from '../../rig/src/kitscene';
import { squareRecipe, basinWater } from '../../gen/furniture';
import { rng } from '../../gen/types';

// Every loose prop, one row per prop, states left to right.
const loose = sheet('props', [
  ['barrel_a', 'barrel_open_a', 'barrel_apples_a', 'barrel_small_a', 'barrel_lying_a', 'barrel_broken_a'],
  ['crate_a', 'crate_small_a', 'crate_long_a', 'crate_open_a', 'crate_apples_a', 'crate_shallow_a', 'crate_shallow_apples_a', 'crate_shallow_cabbages_a'],
  ['sack_a', 'sack_slumped_a', 'sack_open_a', 'sack_lying_a', 'basket_a', 'basket_apples_a', 'basket_tall_a'],
  ['pot_a', 'pot_small_a', 'pot_broken_a', 'bucket_a', 'bucket_water_a', 'stool_a', 'stool_square_a'],
  [['trough_a', 1.8], ['trough_hay_a', 1.6], 'chest_a', 'chest_open_a', ['table_a', 1.8]],
], { dx: 1.35, dz: 2.0 });
loose.actors = [{ id: 'hero', model: 'own:figure_vanguard_medium', at: [-6.9, -2.0], face: 15, do: { type: 'idle' as const } }];

// Multi-piece props, each set at one origin: carts with their loads, stalls with a top and goods,
// the open and the covered well. Plus stacks, to check the stack heights.
const S = (pieces: string[], x: number, z: number, r = 180) => pieces.map((m) => ground(m, x, z, r));
const sets: SceneDesc = {
  ...sheet('props_sets', [[]], {}),
  props: [
    ...S(['cart_a'], -6, -3.2), ...S(['cart_a', 'cart_load_sacks_a'], -3, -3.2), ...S(['cart_a', 'cart_load_hay_a'], 0, -3.2), ...S(['cart_barrow_a'], 2.8, -3.2),
    ...S(['well_base_a', 'well_frame_a', 'well_bucket_a'], 5.4, -3.2), ...S(['well_base_a', 'well_cover_a'], 8.0, -3.2),
    ...S(['stall_frame_a'], -6, 1.2), ...S(['stall_frame_a', 'stall_cloth_red_a', 'stall_goods_produce_a'], -3, 1.2),
    ...S(['stall_frame_a', 'stall_cloth_blue_a', 'stall_goods_pots_a'], 0, 1.2),
    ground('crate_a', 3.0, 1.2), ground('crate_a', 3.0, 1.2, 190, 0.595), ground('crate_small_a', 3.0, 1.2, 160, 1.19),
    ground('crate_long_a', 4.4, 1.2), ground('crate_a', 4.4, 1.2, 175, 0.445), ground('basket_apples_a', 4.4, 1.2, 0, 1.04),
    ground('barrel_a', 5.8, 1.2), ground('crate_shallow_apples_a', 5.8, 1.2, 200, 0.80),
    ground('sack_lying_a', 7.0, 1.2), ground('sack_lying_a', 7.05, 1.25, 170, 0.24),
  ],
};
sets.actors = [{ id: 'hero', model: 'own:figure_vanguard_medium', at: [9.6, -1.0], face: 15, do: { type: 'idle' as const } }];

// Street furniture: every piece on a sheet, and a small market square that uses them together.
const furniture = sheet('street_furniture', [
  ['lamppost_a', 'lamppost_b', 'lamppost_c', ['signpost_a', 1.8], 'signpost_b', 'signpost_c', 'pole_a', 'pole_b'],
  [['noticeboard_a', 2.4], 'noticeboard_b', 'pump_a', 'pump_b', ['hitching_post_a', 1.4], ['hitching_rail_a', 2.8], ['hitching_rail_b', 3.0]],
  [['fountain_a', 4.0], ['fountain_b', 3.0], 'marketcross_a'],
], { dx: 2.2, dz: 4.2 });
const square: SceneDesc = {
  ...sheet('square', [[]], {}), size: [36, 30], focus: [0, 0],
  regions: [{ mat: 'cobble', rect: [-9, -8, 9, 8], jitter: 0.25 }],
  props: [
    ground('fountain_a', 0, 0), ground('lamppost_c', -6.5, -5.5, 45), ground('lamppost_a', 6.5, 5.5), ground('lamppost_a', 6.5, -5.5), ground('lamppost_b', -8.2, 1.0, 0),
    ground('signpost_c', -7.8, 6.8, 20), ground('pump_b', 7.4, 0.5, 90), ground('noticeboard_a', -3.0, -7.0, 0), ground('hitching_rail_b', 3.6, 7.2, 180),
    // bunting_c (attachments, span 5.0) between the hooks of two poles 5.18 apart, hooks facing each other
    ground('pole_b', -6.5, 6.6, -90), ground('pole_a', -1.32, 6.6, 90), { m: 'own:bunting_c', p: [-6.41, 6.6], y: 3.21, r: -90 },
    ground('stall_frame_a', -3.2, 4.4, 180), ground('stall_cloth_red_a', -3.2, 4.4, 180), ground('stall_goods_produce_a', -3.2, 4.4, 180),
    ground('stall_frame_a', 3.0, -4.6, 0), ground('stall_cloth_blue_a', 3.0, -4.6, 0), ground('stall_goods_pots_a', 3.0, -4.6, 0),
    ground('crate_a', -5.0, 5.4, 12), ground('barrel_a', -1.2, 5.6), ground('basket_apples_a', 4.9, -3.6, 30), ground('tuft_flowers_a', 1.6, 1.8),
  ],
};
square.actors = [{ id: 'hero', model: 'own:figure_vanguard_medium', at: [1.6, 2.6], face: 15, do: { type: 'idle' as const } }];

// Farmyard, smithy, workshop and the stall themes.
const trades = sheet('trades', [
  [['scarecrow_a', 1.8], ['scarecrow_b', 2.2], ['beehive_a', 1.6], ['beehive_b', 2.6], ['coop_a', 2.8], ['coop_b', 3.0], ['chickens_a', 2.0]],
  [['haystack_a', 3.0], ['haystack_b', 4.2], ['woodshed_a', 3.8], ['woodshed_b', 3.6], ['wheel_spare_a', 2.0], ['wheel_spare_b', 2.0]],
  [['forge_a', 2.6], ['anvil_a', 1.6], ['quench_tub_a', 1.4], ['tool_rack_a', 2.0], ['grindstone_a', 1.6], ['sawhorse_a', 2.2], ['sawhorse_b', 2.4]],
], { dx: 2.2, dz: 4.6 });
const STALLS = ['stall_goods_produce_a', 'stall_goods_pots_a', 'stall_goods_fish_a', 'stall_goods_cloth_a', 'stall_goods_bread_a'];
const stalls: SceneDesc = { ...sheet('stall_themes', [[]], {}), props: STALLS.flatMap((m, i) => [
  ground('stall_frame_a', (i - 2) * 3.0, 0, 180), ground(i % 2 ? 'stall_cloth_blue_a' : 'stall_cloth_red_a', (i - 2) * 3.0, 0, 180), ground(m, (i - 2) * 3.0, 0, 180)]) };
stalls.actors = [{ id: 'hero', model: 'own:figure_vanguard_medium', at: [8.4, 1.0], face: 15, do: { type: 'idle' as const } }];

// Square assets: market, civic and tavern pieces, the large fountain and the water pieces.
const squareAssets = sheet('square_assets', [
  [['stall_trestle_a', 2.8], ['stall_trestle_b', 2.8], ['goods_spill_a', 2.6], ['goods_spill_b', 2.8], ['tavern_table_a', 2.6], ['tavern_table_b', 2.4]],
  [['stocks_a', 2.2], ['pillory_a', 2.6], ['flagpole_a', 2.4], ['flagpole_b', 2.0], ['statue_a', 2.2], ['statue_b', 2.0], ['trough_horse_a', 3.0], ['wash_basin_a', 3.0]],
  [['fountain_c', 6.0], ['fountain_a', 4.0]],
], { dx: 2.4, dz: 5.0 });
squareAssets.props.push({ m: 'own:well_base_a', p: [7.5, 5.0], r: 180 }, { m: 'own:well_canopy_a', p: [7.5, 5.0], r: 180 });

// The three square recipes from gen/furniture.ts side by side (paving: a cobble region until the
// ground_square_* pieces land): market 15 x 10, fountain 12.5 x 12.5, chapel close 12.5 x 10.
const recipes: SceneDesc = {
  ...sheet('square_recipes', [[]], {}), size: [70, 34], focus: [0, 0],
  regions: [{ mat: 'cobble', rect: [-24, -5, -9, 5], jitter: 0.2 }, { mat: 'cobble', rect: [-6.25, -6.25, 6.25, 6.25], jitter: 0.2 }, { mat: 'cobble', rect: [9.5, -5, 22, 5], jitter: 0.2 }],
  props: [...squareRecipe('market', [-16.5, 0], 15, 10, rng(3)), ...squareRecipe('fountain', [0, 0], 12.5, 12.5, rng(4)), ...squareRecipe('close', [15.75, 0], 12.5, 10, rng(5))],
};
recipes.actors = [{ id: 'hero', model: 'own:figure_vanguard_medium', at: [0.5, 5.2], face: 15, do: { type: 'idle' as const } }];

const animals = sheet('animals', [[['cat_sitting_a', 1.2], ['cat_lying_a', 1.2], ['dog_lying_a', 1.6], ['pigeons_a', 1.6], ['chickens_a', 1.4], ['geese_a', 1.8], ['pig_pen_a', 3.0], ['horse_a', 2.6], ['hitching_rail_a', 2.6]]], { dx: 1.5 });
animals.props.push({ m: 'own:horse_a', p: [6.3, 0.9], r: 90 });

// water in every basin, in the water shader
for (const sc of [recipes, squareAssets, square, furniture, sets]) sc.water = [...(sc.water ?? []), ...basinWater(sc.props)];

const quay = sheet('quay', [[['net_rack_a', 2.8], ['net_heap_a', 1.8], ['crane_quay_a', 2.4], ['rope_coil_a', 1.4], ['creels_a', 2.0], ['oars_a', 1.4]]], { dx: 1.6 });

// Motion: the flyoff and bob kinds (rig/src/anim.ts). Gulls on the shore, pigeons on the cobbles, boats and lily pads
// on the water (z > 0).
const motion: SceneDesc = {
  name: 'motion', size: [30, 24], base: 'grass', focus: [0, 1], time: 'day', times: { day: DAY, dusk: DUSK }, lights: [], actors: [],
  regions: [{ mat: 'cobble', rect: [-13, -9, -6, -3], jitter: 0.2 }],
  water: [{ rect: [-15, 1.0, 15, 12] }],
  props: [
    ground('gulls_a', -2.0, -5.0, 180), ground('gulls_a', 2.6, -4.2, 30), ground('pigeons_a', -10.5, -6.6, 0), ground('pigeons_a', -8.0, -4.6, 120),
    ground('boat_fishing_a', -7.5, 4.6, 4), ground('boat_landing_a', -1.5, 4.0, -8), ground('boat_canopy_a', 4.6, 4.4, 0), ground('boat_canopy_cloth_a', 4.6, 4.4, 0),
    ground('dock_boat_row_a', -6.0, 7.8, 92), ground('dock_punt_a', -2.0, 7.6, 86),
    ground('lily_pad_a', 3.2, 8.0, 0), ground('lily_pad_b', 5.4, 8.8, 120), ground('lily_pad_c', 7.6, 7.6, 40), ground('lily_pad_a', 9.4, 9.0, 200),
  ],
};

export const scenes: Record<string, SceneDesc> = { motion, quay, animals, square_recipes: recipes, square_assets: squareAssets, trades, stall_themes: stalls, props: loose, props_sets: sets, street_furniture: furniture, square };
