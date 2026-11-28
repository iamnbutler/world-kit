// Scenes for the vegetation family. The pieces that won the test (FINDINGS.md)
// around a dressed house; the side-by-side test scene is on branch vegetation-test.
// Helpers: ../kitscene and ../houses (never ../scenes).
import type { SceneDesc } from '../houses/scenes';
import { DAY, DUSK, ground, sheet } from '../../rig/src/kitscene';
import { house4 } from '../houses/builders';
import { decorate } from '../attachments/scenes';

const house = decorate(house4(0, 0, { front: ['window+open', 'dl', 'dr', 'window'], right: ['window', 'solid'], back: ['solid', 'window', 'solid'], left: ['solid', 'window+closed'] },
  true, { vary: 2, chimney: 2.5, lit: true, style: 'oak_limewash' }), { seed: 1 });
// Every tree in a row, broadleaf first, for scale against the hero.
const TREES: [string, number][] = [['tree_oak_a', 4.2], ['tree_oak_b', 4.4], ['tree_birch_a', 3.8], ['tree_apple_a', 4.0], ['tree_dead_a', 3.6],
  ['tree_pine_a', 3.4], ['tree_pine_b', 3.0], ['tree_pine_c', 3.2], ['tree_sapling_oak_a', 1.6], ['tree_sapling_pine_a', 1.6], ['tree_stump_a', 2.0], ['tree_planter_a', 2.8]];
let tx = -TREES.reduce((a, [, w]) => a + w, 0) / 2;
const treeRow = TREES.map(([m, w], i) => { const p = ground(m, tx + w / 2, 0, 180 + i * 37); tx += w; return p; });

// Every seasonal variant: a row per season (spring, summer, autumn, winter), the same pieces in each.
const SEASONAL = ['tree_oak_a', 'tree_oak_b', 'tree_birch_a', 'tree_apple_a', 'tree_sapling_oak_a', 'tree_planter_a', 'bush_round_a', 'bush_hedge_a', 'tuft_grass_a'];
const seasonsSheet = sheet('seasons', ['spring', 'summer', 'autumn', 'winter'].map((s) => SEASONAL.map((n): [string, number] => {
  const v = s === 'summer' ? n : `${n}_${s}`;
  const has = !(s === 'spring' && (n === 'bush_hedge_a' || n === 'tuft_grass_a'));
  return [has ? v : n, n.startsWith('tree_') ? 4.4 : 2.4];
})), { dx: 3, dz: 7.5 });
seasonsSheet.props.push({ m: 'own:heap_stooks_a', p: [17, 4], r: 20 }, { m: 'own:heap_stooks_a', p: [18.5, 4.6], r: 70 });

// The species added for kit 1.0 (lime, hawthorn, willow) beside the oak, in all four seasons
const SPECIES = ['tree_oak_a', 'tree_lime_a', 'tree_hawthorn_a', 'tree_willow_a'];
const speciesSheet = sheet('species', ['spring', 'summer', 'autumn', 'winter'].map((s) => SPECIES.map((n): [string, number] => [s === 'summer' ? n : `${n}_${s}`, 5.0])), { dx: 3, dz: 7.5 });

// The coastal set: the coastal pieces together, on a green running down to the sea (surface -0.30, a
// water region cut from the ground south of z 2.5): wind-bent pines, gorse and heather on the green, shore rocks in the sea.
const SEA_Z = 2.5;
const zone1Props = [
  ...[-12.5, -10, -7.5, -5, -2.5, 0, 2.5, 5, 7.5, 10, 12.5].map((x) => ground('edge_shore_a', x, SEA_Z, 0)),
  ground('tree_pine_windbent_a', -9.5, -6.0, 0), ground('tree_pine_windbent_b', -6.0, -8.0, 0), ground('tree_pine_windbent_a', -2.5, -9.5, 0),
  ground('gorse_a', -4.0, -3.5, 30), ground('gorse_b', -2.2, -2.6, 100), ground('gorse_a', 3.5, -6.0, 200), ground('gorse_b', 6.0, -4.5, 60),
  ground('heather_a', 0.5, -3.5, 0), ground('heather_b', 2.5, -1.8, 90), ground('heather_a', 8.0, -7.0, 40), ground('heather_b', -7.0, -2.0, 140),
  ground('tuft_grass_a', -1.0, -1.0), ground('tuft_grass_a', 4.6, -2.8, 60), ground('rock_a', 9.5, -2.5, 30),
  ground('rock_shore_a', -6.5, 4.2, 0), ground('rock_shore_b', -1.0, 3.6, 40), ground('rock_shore_c', 4.5, 4.6, 15), ground('rock_shore_a', 10.0, 5.5, 160),
  ground('rock_shore_b', 1.5, 7.0, 200),
  // the forest and ruins-road pieces from the same round: tall grass at a wall foot's stand-in (a rock), the new rocks
  ground('grass_tall_a', 8.6, -2.0, 20), ground('grass_tall_a', 10.3, -1.6, 140), ground('rock_d', 13.0, -4.5, 20), ground('rock_c', -12.0, -3.0, 70), ground('rock_b', -12.5, -0.5, 10),
  // a pond on the green (water region below): lilies in the middle, reeds off its banks
  ground('lily_pad_a', 11.0, -8.0, 0), ground('lily_pad_b', 13.2, -9.2, 120), ground('lily_pad_c', 9.6, -9.6, 40),
  ground('rock_water_a', 12.2, -10.6, 30), ground('rock_water_b', 9.2, -7.6, 0), ground('rock_water_c', 14.4, -8.6, 100),
  ground('reeds_water_a', 8.6, -7.0, 0), ground('reeds_water_b', 14.6, -7.2, 80), ground('reeds_water_a_winter', 15.0, -10.5, 30),
];

// The wild wood and heath pieces from the forest / zone 1 round together: a clearing under the old oak with fallen
// timber, ferns, brambles and shrubs, a heath edge of larkspur, bracken and sea pinks, and a pair of tubbed trees.
const wildwoodProps = [
  ground('tree_oak_old_a', 0, -4.5, 20), ground('tree_oak_a', -8.5, -6.5, 70), ground('tree_lime_a', 8.0, -7.0, 10),
  ground('log_fallen_a', -3.2, 0.2, 15), ground('log_fallen_b', 4.0, -1.2, 120), ground('mushrooms_b', -5.9, -0.3, 0), ground('mushrooms_a', 1.4, -1.6, 40),
  ground('fern_a', -1.6, -2.0, 0), ground('fern_b', 1.0, -2.6, 70), ground('fern_c', -6.5, -3.2, 30), ground('fern_d', 3.0, -3.0, 150), ground('fern_a', 5.8, -3.6, 200),
  ground('bramble_a', -8.2, -2.0, 30), ground('bramble_b', 7.4, -2.6, 110), ground('bush_round_b', -10.5, -3.5, 20), ground('bush_round_c', 10.0, -4.0, 80),
  ground('rock_d', 9.5, 0.8, 30), ground('rock_c', -10.2, 1.0, 60), ground('rock_b', 6.8, 1.6, 0),
  ground('bracken_coastal_a', -6.0, 4.2, 0), ground('bracken_coastal_b', -2.6, 5.0, 60), ground('larkspur_a', 0.4, 4.0, 0), ground('larkspur_b', 1.6, 4.8, 90),
  ground('larkspur_c', -0.8, 5.4, 30), ground('thrift_a', 3.4, 4.2, 0), ground('thrift_b', 4.8, 5.2, 40), ground('heather_a', 7.6, 4.6, 0), ground('gorse_a', 10.0, 4.0, 20),
  ground('tree_tub_clipped_a', -12.0, 6.0, 0), ground('tree_tub_clipped_b', -10.6, 6.0, 0),
];

export const scenes: Record<string, SceneDesc> = {
  wildwood: {
    name: 'wildwood', size: [32, 24], base: 'grass', focus: [0, 0], time: 'day', times: { day: DAY, dusk: DUSK }, regions: [], lights: [], props: wildwoodProps,
    actors: [{ id: 'hero', model: 'Adventurers:Knight', at: [-1.0, 2.2], face: 160, do: { type: 'idle' as const } }],
  },
  seasons: seasonsSheet,
  zone1: {
    name: 'zone1', size: [36, 30], base: 'grass', focus: [0, -1], time: 'day', times: { day: DAY, dusk: DUSK }, regions: [], lights: [], props: zone1Props,
    water: [{ rect: [-18, SEA_Z, 18, 15] }, { rect: [8, -11.5, 15.5, -6.5] }],
    actors: [{ id: 'hero', model: 'Adventurers:Knight', at: [-0.5, -5.5], face: 160, do: { type: 'idle' as const } }],
  },
  species: speciesSheet,
  trees: {
    name: 'trees', size: [56, 24], base: 'grass', focus: [0, 0], time: 'day', times: { day: DAY, dusk: DUSK }, regions: [], props: treeRow, lights: [],
    actors: [{ id: 'hero', model: 'Adventurers:Knight', at: [7.4, 2.0], face: 15, do: { type: 'idle' as const } }],
  },
  vegetation: {
    name: 'vegetation', size: [40, 36], base: 'grass', focus: [0, 1], time: 'day', times: { day: DAY, dusk: DUSK }, regions: [],
    props: [...house,
      ground('tree_oak_a', -9.5, -2.5, 20), ground('tree_pine_a', 9.5, -3.5), ground('tree_pine_a', 11.5, 0.5, 70),
      ground('bush_hedge_a', -6.6, 4.6, 180), ground('bush_round_a', -8.6, 3.2, 40), ground('bush_round_a', 7.2, 4.3, 110),
      ground('rock_a', 9.0, 6.0, 150), ground('heap_logs_a', 7.6, -0.5, 90), ground('heap_hay_a', -9.5, 6.5, 200), ground('heap_sacks_a', 4.4, 5.4, 170),
      ground('tuft_grass_a', -3.2, 5.6), ground('tuft_grass_a', 2.6, 6.2, 60), ground('tuft_flowers_a', -4.4, 5.2, 20), ground('tuft_flowers_a', 3.5, 5.0, 140),
      ground('tuft_grass_a', 6.0, 7.0, 200), ground('tuft_flowers_a', -7.8, 7.2)],
    lights: [], actors: [{ id: 'hero', model: 'Adventurers:Knight', at: [1.2, 6.2], face: 15, do: { type: 'idle' as const } }],
  },
};
