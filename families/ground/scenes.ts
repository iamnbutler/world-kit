// Scenes for the ground family. Add scenes here; they appear in the viewer's
// scene list (?scene=<name>). Helpers: ../kitscene (ground, onWall, sheet, DAY, DUSK).
// Kit ground tiles have their top at y = 0, so these scenes drop the procedural ground to
// groundY -0.08: it shows only as the lawn round the tiles.
import type { Prop, SceneDesc } from '../houses/scenes';
import { DAY, DUSK, ground, sheet } from '../../rig/src/kitscene';
import { house4 } from '../houses/builders';
import { lineRun } from '../lines/scenes';
import { squarePaving, lanePaving } from '../../gen/paving';
import { edgeFor } from '../../gen/edges';
import { townScene } from '../../gen/townscene';
import { composeVillage, type VillageForm } from '../../gen/village';
import { inland } from '../../gen/water';
const VQ = typeof location !== 'undefined' ? new URLSearchParams(location.search) : null;

const GY = -0.08;
const at = (m: string, x: number, z: number, r = 0, y = 0, g = 'ground'): Prop => ({ ...ground(m, x, z, r, y), g });
const VAR = (k: number) => 'aabacaba'[k % 8];

// a cobbled street along X (x0..x1, z -5..5), a side street north at x 5..10, a lane south to a
// terrace with a flight of steps, two houses with doorstep aprons
function street(): Prop[] {
  const P: Prop[] = [];
  const x0 = -12.5, x1 = 22.5;
  for (let x = x0 + 1.25, i = 0; x < x1; x += 2.5, i++) {
    for (const [j, z] of [-3.75, -1.25, 1.25, 3.75].entries()) {
      if (z === 3.75 && x === 6.25) P.push(at('ground_cobble_path_a', x, z, 0));   // the lane leaves here
      else P.push(at(`cobble_tile_${VAR(i * 3 + j * 5)}`, x, z));
    }
    // north kerb (road on its +Z side), except where the side street opens
    if (x < 5 || x > 10) P.push(at(i % 3 === 1 ? 'kerb_b' : 'kerb_a', x, -5, 0));
    // south: kerbs on the left, a ragged edge onto the grass on the right
    if (x < 5) P.push(at(i % 4 === 2 ? 'kerb_b' : 'kerb_a', x, 5, 180));
    else if (x === 8.75) P.push(at('edge_cobble_grass_a', x, 5, 180));
    else if (x !== 6.25) P.push(at(`edge_verge_${'abcab'[i % 5]}`, x, 5, 180));   // turf over the paving edge, into the lawn
  }
  // side street north, kerbs both sides, turning the corners into the main kerb
  for (const [k, z] of [-6.25, -8.75, -11.25, -13.75].entries()) {
    P.push(at(`cobble_tile_${VAR(k + 2)}`, 6.25, z), at(`cobble_tile_${VAR(k + 5)}`, 8.75, z));
    P.push(at(k === 1 ? 'kerb_b' : 'kerb_a', 5, z, 90), at('kerb_a', 10, z, -90));
  }
  P.push(at('kerb_corner_a', 5, -5, 90), at('kerb_corner_a', 10, -5, 0));
  // the lane south: path tiles with grassy edges, up a flight of steps onto a flagged terrace
  P.push(at('path_tile_a', 6.25, 6.25), at('path_tile_c', 6.25, 8.75));
  for (const [k, z] of [6.25, 8.75].entries()) P.push(at(k ? 'edge_path_grass_b' : 'edge_path_grass_a', 5, z, 90), at(k ? 'edge_path_grass_a' : 'edge_path_grass_b', 7.5, z, -90));
  for (const x of [3.75, 6.25, 8.75]) for (const z of [11.25, 13.75]) P.push(at('ground_flag_tile_a', x, z, 0, 0.45));
  P.push(at('edge_retain_a', 3.75, 10, 0), at('step_flight3_a', 6.25, 10, 0), at('edge_retain_a', 8.75, 10, 0));
  for (const z of [11.25, 13.75]) P.push(at('edge_retain_a', 2.5, z, 90), at('edge_retain_a', 10, z, -90));
  for (const x of [3.75, 6.25, 8.75]) P.push(at('edge_retain_a', x, 15, 180));
  P.push(at('edge_retain_corner_a', 2.5, 10, 90), at('edge_retain_corner_a', 10, 10, 0), at('edge_retain_corner_a', 10, 15, -90), at('edge_retain_corner_a', 2.5, 15, 180));
  // houses north of the road, fronts on z = -7.5; aprons take their door slices' places
  P.push(...house4(-5, -11.25, { front: ['window', 'dl', 'dr', 'window'], right: ['solid', 'window'], back: ['solid', 'solid', 'solid'], left: ['window', 'solid'] }, true, { vary: 1, chimney: 2.5 }));
  P.push(at('apron_flag_l', -5.625, -7.5, 180), at('apron_flag_r', -4.375, -7.5, 180));
  P.push(...house4(17.5, -11.25, { front: ['window', 'dl', 'dm', 'dm', 'dr'], right: ['window', 'solid'], back: ['solid', 'solid', 'solid'], left: ['solid', 'window'] }, true, { vary: 2 }));
  // wear: earth past the aprons, setts worn smooth down the road, grass in the kerb joints, mud,
  // straw and puddles; big soft masses with most of the street left plain
  P.push(at('ground_wear_dirt_a', -5.0, -5.9, 10), at('ground_wear_smooth_a', -2.0, 0.4, 0), at('ground_wear_smooth_a', 9.5, -0.5, 180),
    at('ground_joint_grass_a', -8.75, -4.75, 0), at('ground_joint_grass_b', 1.25, -4.75, 0), at('ground_joint_grass_a', 13.75, -4.75, 0),
    at('ground_mud_a', 6.25, 7.6, 30), at('path_puddle_b', 6.6, 6.0, 0), at('ground_straw_a', 15.5, -2.6, 40), at('ground_wear_dirt_b', 18.1, -5.6, 0));
  P.push(at('apron_path_l', 16.875, -7.5, 180), at('apron_path_m', 18.125, -7.5, 180), at('apron_path_m', 19.375, -7.5, 180), at('apron_path_r', 20.625, -7.5, 180));
  return P;
}

const sh = sheet('ground', [
  ['cobble_tile_a', 'cobble_tile_b', 'cobble_tile_c', 'path_tile_a', 'path_tile_b', 'path_tile_c', 'ground_flag_tile_a', 'ground_cobble_path_a', 'ground_cobble_path_b'],
  ['kerb_a', 'kerb_b', ['kerb_short_a', 2], ['kerb_corner_a', 2], 'edge_cobble_grass_a', 'edge_cobble_grass_b', 'edge_path_grass_a', 'edge_path_grass_b', 'edge_verge_a', 'edge_verge_b', 'edge_verge_c', ['edge_verge_short_a', 2], 'edge_verge_corner_a'],
  ['edge_retain_a', ['edge_retain_short_a', 2], ['edge_retain_corner_a', 2], 'step_stone_a', 'step_stone_b', 'step_flight3_a',
   ['apron_flag_l', 1.25], ['apron_flag_m', 1.25], ['apron_flag_r', 2.5], ['apron_path_l', 1.25], ['apron_path_m', 1.25], 'apron_path_r'],
], { dx: 3, dz: 4 });

// A plot of field cells x0..x1, z0..z1 (multiples of 2.5): furrow tiles, a crop per cell, the
// turf margin round the edge with corners. stage(i, j) picks the crop stage per cell.
function plot(x0: number, z0: number, x1: number, z1: number, crop: string | null, stage: (i: number, j: number) => number, g: string): Prop[] {
  const P: Prop[] = [];
  for (let x = x0 + 1.25, i = 0; x < x1; x += 2.5, i++) for (let z = z0 + 1.25, j = 0; z < z1; z += 2.5, j++) {
    P.push(at((i * 3 + j) % 4 === 2 ? 'field_furrow_b' : 'field_furrow_a', x, z, 0, 0, g));
    if (crop) P.push(at(`crop_${crop}_${stage(i, j)}`, x, z, 0, 0, g));
  }
  const E = (k: number) => (k % 3 === 1 ? 'field_edge_b' : 'field_edge_a');
  let k = 0;
  for (let x = x0 + 1.25; x < x1; x += 2.5) P.push(at(E(k++), x, z0, 0, 0, g), at(E(k++), x, z1, 180, 0, g));
  for (let z = z0 + 1.25; z < z1; z += 2.5) P.push(at(E(k++), x0, z, 90, 0, g), at(E(k++), x1, z, -90, 0, g));
  P.push(at('field_edge_corner_a', x0, z0, 90, 0, g), at('field_edge_corner_a', x1, z0, 0, 0, g), at('field_edge_corner_a', x1, z1, -90, 0, g), at('field_edge_corner_a', x0, z1, 180, 0, g));
  return P;
}
// A field from a cell map (F field, . lawn), any shape: furrows and a crop per cell, a margin on
// every field side that meets lawn, field_edge_corner_a on every point where the field turns,
// outer (one field cell of the four) or inner (one lawn cell of the four).
function fieldMap(map: string[], x0: number, z0: number, crop: string, stage: number, g: string): Prop[] {
  const P: Prop[] = [];
  const F = (cx: number, cz: number) => cz >= 0 && cz < map.length && cx >= 0 && cx < map[0].length && map[cz][cx] === 'F';
  map.forEach((row, cz) => [...row].forEach((k, cx) => {
    if (k !== 'F') return;
    const x = x0 + cx * 2.5 + 1.25, z = z0 + cz * 2.5 + 1.25;
    P.push(at('field_furrow_a', x, z, 0, 0, g), at(`crop_${crop}_${stage}`, x, z, 0, 0, g));
    for (const [dx, dz] of [[0, -1], [1, 0], [0, 1], [-1, 0]]) if (!F(cx + dx, cz + dz)) P.push(at((cx + cz + dz) % 3 ? 'field_edge_a' : 'field_edge_b', x + dx * 1.25, z + dz * 1.25, (Math.atan2(-dx, -dz) * 180) / Math.PI, 0, g));
  }));
  const OUT: Record<string, number> = { '-1,1': 0, '1,1': 90, '1,-1': 180, '-1,-1': -90 };   // field quadrant -> turn
  const IN: Record<string, number> = { '1,-1': 0, '-1,-1': 90, '-1,1': 180, '1,1': -90 };    // lawn quadrant -> turn
  for (let pz = 0; pz <= map.length; pz++) for (let px = 0; px <= map[0].length; px++) {
    const q = [[-1, -1], [0, -1], [-1, 0], [0, 0]].map(([ox, oz]) => ({ f: F(px + ox, pz + oz), key: `${ox === 0 ? 1 : -1},${oz === 0 ? 1 : -1}` }));
    const fs = q.filter((c) => c.f), ls = q.filter((c) => !c.f), x = x0 + px * 2.5, z = z0 + pz * 2.5;
    if (fs.length === 1) P.push(at('field_edge_corner_a', x, z, OUT[fs[0].key], 0, g));
    if (ls.length === 1) P.push(at('field_edge_corner_a', x, z, IN[ls[0].key], 0, g));
  }
  return P;
}
function farm(): Prop[] {
  return [
    // wheat, ripe, in a rail-fenced field with a gate on the lane side
    ...plot(-12.5, -7.5, -2.5, 0, 'wheat', () => 3, 'wheat'),
    ...lineRun('fence_rail', [[-12.5, -7.5], [-2.5, -7.5], [-2.5, 0], [-12.5, 0]], { closed: true, gates: { 8: 'gate_fence_rail_a' }, g: 'wheat-fence' }),
    // cabbages behind a low wall
    ...plot(0, -7.5, 7.5, -2.5, 'cabbage', (i, j) => (j === 0 ? 3 : i === 1 ? 1 : 2), 'cabbage'),
    ...lineRun('lowwall', [[0, -7.5], [7.5, -7.5], [7.5, -2.5], [0, -2.5]], { closed: true, gates: { 7: 'gate_lowwall_a' }, g: 'cabbage-wall' }),
    // an open vineyard: margins straight onto the lawn
    ...plot(10, -7.5, 15, 0, 'vine', (i, j) => (j === 2 ? 2 : 3), 'vines'),
    // a farm track past the wheat field's gate, a puddle in the gateway
    at('path_track_a', -11.25, 1.25, 0, 0, 'track'), at('path_track_b', -8.75, 1.25, 0, 0, 'track'), at('path_track_a', -6.25, 1.25, 0, 0, 'track'),
    at('path_track_b', -3.75, 1.25, 0, 0, 'track'), at('path_puddle_a', -7.6, 0.9, 20, 0, 'track'),
    // cottage beds
    at('field_bed_a', -8, 4.5, 0, 0, 'beds'), at('field_bed_b', -5, 4.5, 0, 0, 'beds'), at('field_bed_c', -2, 4.5, 0, 0, 'beds'),
    // an L-shaped field (not a rectangle): its inner corner takes the same corner piece
    ...fieldMap(['FFF', 'F..', 'F..'], 0, 2.5, 'cabbage', 2, 'lfield'),
  ];
}

// Lanes from a cell map, laid the way a generator should: tiles, a grass edge on every road side
// that meets lawn, a seam where a lane meets the square side-on, an outer corner where only one of
// the four cells round a point is road, an inner corner where only one is lawn.
//   P path, C cobble square, . lawn. Row 0 is north (z0); cells are 2.5.
function lanes(map: string[], x0: number, z0: number, district: string | null = null): Prop[] {
  const P: Prop[] = [], g = 'lanes';
  const at2 = (m: string, x: number, z: number, r: number) => at(m, x, z, r, 0, g);
  const kind = (cx: number, cz: number) => (cz < 0 || cz >= map.length || cx < 0 || cx >= map[0].length ? '.' : map[cz][cx]);
  const road = (k: string) => k === 'P' || k === 'C';
  const deg2 = (dx: number, dz: number) => (Math.atan2(-dx, -dz) * 180) / Math.PI;
  map.forEach((row, cz) => [...row].forEach((k, cx) => {
    if (!road(k)) return;
    const x = x0 + cx * 2.5 + 1.25, z = z0 + cz * 2.5 + 1.25;
    if (k === 'C') P.push(at2(`cobble_tile_${'aabac'[(cx * 3 + cz) % 5]}`, x, z, 0));
    for (const [dx, dz] of [[0, -1], [1, 0], [0, 1], [-1, 0]]) {
      const nk = kind(cx + dx, cz + dz), e: [number, number] = [x + dx * 1.25, z + dz * 1.25];
      if (!road(nk)) { const ge = edgeFor(k === 'C' ? 'cobble' : 'path', e, deg2(dx, dz)); P.push({ ...at2(ge.m, e[0], e[1], deg2(dx, dz)), ...(ge.s ? { s: ge.s } : {}) }); }
      else if (k === 'P' && nk === 'C') P.push(at2((cx + cz) % 2 ? 'edge_cobble_path_b' : 'edge_cobble_path_a', e[0], e[1], deg2(dx, dz)));
    }
  }));
  // lane surfaces through the generator's own hook (paving.ts), by district
  const W = map[0].length, Hh = map.length, kinds = map.join('').split('').map((c) => (c === 'P' ? 'path' : c === 'C' ? 'square' : 'grass'));
  let sd = 3; const R = () => ((sd = (sd * 16807) % 2147483647) / 2147483647);
  P.push(...lanePaving({ W, H: Hh, X: x0, Z: z0, kinds, seed: 1, district: kinds.map(() => district) }, R).map((p) => ({ ...p, g })));
  // corners at every grid point
  const OUT: Record<string, number> = { '-1,1': 0, '1,1': 90, '1,-1': 180, '-1,-1': -90 };   // road quadrant -> turn
  const IN: Record<string, number> = { '1,-1': 0, '-1,-1': 90, '-1,1': 180, '1,1': -90 };    // lawn quadrant -> turn
  for (let pz = 0; pz <= map.length; pz++) for (let px = 0; px <= map[0].length; px++) {
    const q = [[-1, -1], [0, -1], [-1, 0], [0, 0]].map(([ox, oz]) => ({ k: kind(px + ox, pz + oz), ox, oz }));
    const quad = (ox: number, oz: number) => `${ox === 0 ? 1 : -1},${oz === 0 ? 1 : -1}`;
    const roads = q.filter((c) => road(c.k)), lawns = q.filter((c) => !road(c.k));
    const x = x0 + px * 2.5, z = z0 + pz * 2.5;
    if (roads.length === 1) { const c = roads[0]; P.push(at2(`edge_${c.k === 'C' ? 'cobble' : 'path'}_grass_corner_out_a`, x, z, OUT[quad(c.ox, c.oz)])); }
    if (lawns.length === 1) { const c = lawns[0]; const sq = roads.every((r) => r.k === 'C'); P.push(at2(`edge_${sq ? 'cobble' : 'path'}_grass_corner_in_a`, x, z, IN[quad(c.ox, c.oz)])); }
  }
  return P;
}
const LANES = ['..P.....', '..P.....', 'PPPPPCC.', '..P..CC.', '..PP....', '...P....'];

// Water: a stream along Z (x -1.25..1.25) with both bridges and stepping stones, and a pond with a
// dock, on the renderer's water regions (surface -0.30).
function waterScene(): Prop[] {
  const P: Prop[] = [], g = 'water';
  const w = (m: string, x: number, z: number, r: number) => at(m, x, z, r, 0, g);
  const B = (k: number) => `edge_bank_${'abacb'[k % 5]}`;
  for (let z = -11.25, k = 0; z < 12.5; z += 2.5, k++) {
    P.push(w(B(k), -1.25, z, 90));
    P.push(w(z < -7.5 ? 'edge_bank_stone_a' : B(k + 2), 1.25, z, -90));
  }
  P.push(w('bridge_timber_a', 0, -3.75, 0), w('bridge_stone_a', 0, 3.75, 0), w('path_stepstones_a', 0, 8.75, 0), w('path_stepstones_b', 0, -8.75, 0));
  // the pond, x 5..12.5, z -7.5..0
  for (let x = 6.25, k = 0; x < 12.5; x += 2.5, k++) P.push(w(B(k), x, -7.5, 0), w(B(k + 1), x, 0, 180));
  for (let z = -6.25, k = 0; z < 0; z += 2.5, k++) P.push(w(B(k + 3), 5, z, 90), w(B(k + 4), 12.5, z, -90));
  P.push(w('edge_bank_corner_out_a', 5, -7.5, 90), w('edge_bank_corner_out_a', 12.5, -7.5, 0), w('edge_bank_corner_out_a', 12.5, 0, -90), w('edge_bank_corner_out_a', 5, 0, 180));
  // the dock from the south bank, out (north) over the pond
  // a river two cells wide (x 15..20) with the road bridge across a street four modules wide
  for (let z = -18.75, k = 0; z < 20; z += 2.5, k++) {
    if (z > -3 && z < 8) continue;
    P.push(w(B(k), 15, z, 90));
    if (z > 9) P.push(w(z > 13 && z < 15 ? 'step_quay_a' : k % 2 ? 'edge_quay_b' : 'edge_quay_a', 20, z, -90));   // a town quay on the east bank
    else P.push(w(B(k + 2), 20, z, -90));
  }
  P.push(w('edge_weir_a', 17.5, 10.0, 0), w('bridge_covered_a', 17.5, -13.75, 0));
  P.push(w('edge_millrace_a', -6.5, 13.0, 0));
  P.push(w('bridge_road_side_a', 17.5, -1.25, 0), w('bridge_road_mid_a', 17.5, 1.25, 0), w('bridge_road_mid_a', 17.5, 3.75, 0), w('bridge_road_side_a', 17.5, 6.25, 180));
  P.push(w('dock_span_a', 10, -1.25, 90), w('dock_span_b', 10, -3.75, 90), w('dock_end_a', 10, -5.625, 90), w('dock_post_a', 11.6, -4.5, 0));
  return P;
}

// A two-level block from a cell map (U upper level at 1.20, . lower), the way a generator should:
// flag tiles on U cells, a retaining edge on every U side that drops, corners by the one-in-four
// rule (one U cell: outer; one lower cell: inner); a stair cut in, a cart ramp, a stair along the
// face, a planter and a parapet on the coping.
function terrace(map: string[], x0: number, z0: number): Prop[] {
  const P: Prop[] = [], g = 'terrace', LV = 1.2;
  const U = (cx: number, cz: number) => cz >= 0 && cz < map.length && cx >= 0 && cx < map[0].length && map[cz][cx] !== '.';
  const deg2 = (dx: number, dz: number) => (Math.atan2(-dx, -dz) * 180) / Math.PI;
  const special: Record<string, string> = { '1,2,S': 'step_flight8_in_a', '4,2,S': 'path_ramp_cobble_a' };
  const noTile = new Set(['1,2', '4,0', '4,1', '4,2']);
  map.forEach((row, cz) => [...row].forEach((k, cx) => {
    if (k === '.') return;
    const x = x0 + cx * 2.5 + 1.25, z = z0 + cz * 2.5 + 1.25;
    if (!noTile.has(`${cx},${cz}`)) P.push(at('ground_flag_tile_a', x, z, 0, LV, g));
    for (const [dx, dz, sd] of [[0, -1, 'N'], [1, 0, 'E'], [0, 1, 'S'], [-1, 0, 'W']] as [number, number, string][]) {
      if (U(cx + dx, cz + dz)) continue;
      if (cx === 4 && sd !== 'S') continue;   // the ramp's own cheeks retain its sides
      const e: [number, number] = [x + dx * 1.25, z + dz * 1.25], r = deg2(dx, dz);
      P.push(at(special[`${cx},${cz},${sd}`] ?? `edge_retain_h12_${'abcab'[(((cx * 3 + cz + dx) % 5) + 5) % 5]}`, e[0], e[1], r, 0, g));
      if (cx === 3 && sd === 'S') P.push(at('edge_retain_planter_a', e[0], e[1], r, 0, g));
      if (cx === 6 && sd === 'S') P.push(at('edge_retain_parapet_a', e[0], e[1], r, 0, g));
      if (cx === 0 && cz === 1 && sd === 'W') P.push(at('step_flight8_along_l', e[0], e[1], r, 0, g));
    }
  }));
  const OUT: Record<string, number> = { '-1,1': 0, '1,1': 90, '1,-1': 180, '-1,-1': -90 };
  const IN: Record<string, number> = { '1,-1': 0, '-1,-1': 90, '-1,1': 180, '1,1': -90 };
  for (let pz = 0; pz <= map.length; pz++) for (let px = 0; px <= map[0].length; px++) {
    const q = [[-1, -1], [0, -1], [-1, 0], [0, 0]].map(([ox, oz]) => ({ u: U(px + ox, pz + oz), key: `${ox === 0 ? 1 : -1},${oz === 0 ? 1 : -1}` }));
    const us = q.filter((c) => c.u), ls = q.filter((c) => !c.u), x = x0 + px * 2.5, z = z0 + pz * 2.5;
    if (us.length === 1) P.push(at('edge_retain_h12_corner_out_a', x, z, OUT[us[0].key], 0, g));
    if (ls.length === 1) P.push(at('edge_retain_h12_corner_in_a', x, z, IN[ls[0].key], 0, g));
  }
  return P;
}

// Squares through the generator's own paving hook: a 4 x 4 square (the town's market square) and a
// 6 x 6 one (a ring of banded setts round the large centre), on a 12-cell-wide grid from (-17.5, -7.5).
function squaresScene(): Prop[] {
  const W = 14, X = -17.5, Z = -7.5, R = (() => { let a = 7; return () => ((a = (a * 16807) % 2147483647) / 2147483647); })();
  const cells = (x0: number, y0: number, n: number) => [...Array(n * n).keys()].map((k) => (y0 + Math.floor(k / n)) * W + x0 + (k % n));
  const sq = (x0: number, y0: number, n: number) => ({ c: [X + (x0 + n / 2) * 2.5, Z + (y0 + n / 2) * 2.5] as [number, number], w: n * 2.5, h: n * 2.5, cells: cells(x0, y0, n) });
  return [...squarePaving(sq(0, 0, 4), { W, X, Z, seed: 1 }, R), ...squarePaving(sq(6, 0, 6), { W, X, Z, seed: 2 }, R)].map((p) => ({ ...p, g: 'squares' }));
}

// A raised block from a cell map (U up, . lawn): grass rises (slopes) or low cliffs, by the same
// edge-and-corner rules as everything else.
function rise(map: string[], x0: number, z0: number, kind: 'slope' | 'cliff', g: string): Prop[] {
  const P: Prop[] = [], top = kind === 'slope' ? 'ground_rise_top_a' : 'ground_rise_top_h12_a';
  const U = (cx: number, cz: number) => cz >= 0 && cz < map.length && cx >= 0 && cx < map[0].length && map[cz][cx] === 'U';
  const edge = (k: number) => (kind === 'slope' ? (k % 3 === 1 ? 'ground_slope_b' : 'ground_slope_a') : k % 2 ? 'edge_cliff_b' : 'edge_cliff_a');
  let k = 0;
  map.forEach((row, cz) => [...row].forEach((c, cx) => {
    if (c !== 'U') return;
    const x = x0 + cx * 2.5 + 1.25, z = z0 + cz * 2.5 + 1.25;
    P.push(at(top, x, z, 0, 0, g));
    for (const [dx, dz] of [[0, -1], [1, 0], [0, 1], [-1, 0]]) if (!U(cx + dx, cz + dz)) P.push(at(edge(k++), x + dx * 1.25, z + dz * 1.25, (Math.atan2(-dx, -dz) * 180) / Math.PI, 0, g));
  }));
  const OUT: Record<string, number> = { '-1,1': 0, '1,1': 90, '1,-1': 180, '-1,-1': -90 }, IN: Record<string, number> = { '1,-1': 0, '-1,-1': 90, '-1,1': 180, '1,1': -90 };
  for (let pz = 0; pz <= map.length; pz++) for (let px = 0; px <= map[0].length; px++) {
    const q = [[-1, -1], [0, -1], [-1, 0], [0, 0]].map(([ox, oz]) => ({ u: U(px + ox, pz + oz), key: `${ox === 0 ? 1 : -1},${oz === 0 ? 1 : -1}` }));
    const us = q.filter((c) => c.u), ls = q.filter((c) => !c.u), x = x0 + px * 2.5, z = z0 + pz * 2.5;
    if (us.length === 1) P.push(at(`${kind === 'slope' ? 'ground_slope' : 'edge_cliff'}_corner_out_a`, x, z, OUT[us[0].key], 0, g));
    if (ls.length === 1) P.push(at(`${kind === 'slope' ? 'ground_slope' : 'edge_cliff'}_corner_in_a`, x, z, IN[ls[0].key], 0, g));
  }
  return P;
}
function terrainScene(): Prop[] {
  const P: Prop[] = [];
  P.push(...rise(['UUU', 'UU.'], -17.5, -10, 'slope', 'rise'));
  P.push(...rise(['UU', 'UU'], -5, -10, 'cliff', 'cliff'));
  P.push(at('ground_outcrop_a', 6, -8, 20), at('ground_outcrop_b', 9, -5.5, 120), at('ground_outcrop_c', 4.5, -4.5, 300));
  for (const [k, x] of [-13.75, -11.25, -8.75, -6.25].entries()) P.push(at(k % 2 ? 'path_holloway_b' : 'path_holloway_a', x, 3.75, 0, 0, 'holloway'));
  // a stream along Z at x 5..7.5 with the ford on the road (z 1.25..3.75 row)
  for (const z of [-1.25, 6.25, 8.75]) P.push(at('edge_bank_a', 5, z, 90, 0, 'stream'), at('edge_bank_b', 7.5, z, -90, 0, 'stream'));
  P.push(at('path_ford_a', 6.25, 2.5, 0, 0, 'stream'));
  for (const x of [-3.75, -1.25, 1.25, 11.25, 13.75]) P.push(at('path_track_a', x, 2.5, 0, 0, 'road'));
  return P;
}

// Shore: a beach on the sea (surface -0.30), sea toward +Z. A straight run, a spit out into the
// sea (corner_in at its tips) and the bays where it leaves the run (corner_out).
function shoreScene(): Prop[] {
  const P: Prop[] = [], w = (m: string, x: number, z: number, r: number) => at(m, x, z, r, 0, 'shore');
  for (const x of [-8.75, -6.25, -3.75, -1.25, 1.25, 8.75, 11.25]) P.push(w('edge_shore_a', x, 0, 0));
  for (const x of [3.75, 6.25]) P.push(w('edge_shore_a', x, 2.5, 0));
  P.push(w('edge_shore_a', 2.5, 1.25, -90), w('edge_shore_a', 7.5, 1.25, 90));
  P.push(w('edge_shore_corner_in_a', 2.5, 2.5, 0), w('edge_shore_corner_in_a', 7.5, 2.5, 90));
  P.push(w('edge_shore_corner_out_a', 2.5, 0, 0), w('edge_shore_corner_out_a', 7.5, 0, 90));
  // sand tiles behind the west run and on the spit (a wide beach); lawn straight behind the east run
  for (const x of [-8.75, -6.25, -3.75, -1.25, 1.25]) for (const z of [-1.25, -3.75]) P.push(w('ground_sand_tile_a', x, z, 0));
  for (const x of [3.75, 6.25]) P.push(w('ground_sand_tile_a', x, 1.25, 0), w('ground_sand_tile_a', x, -1.25, 0));
  return P;
}

export const scenes: Record<string, SceneDesc> = {
  // an unwalled village (gen/village.ts): ?scene=village&seed=N&form=green|street|crossroads&season=...
  get village() { return townScene(composeVillage(Number(VQ?.get('seed') ?? 1), { form: (VQ?.get('form') ?? undefined) as VillageForm | undefined, season: (VQ?.get('season') ?? undefined) as any }), 'village'); },
  terrain: {
    name: 'terrain', size: [48, 40], base: 'grass', focus: [-2, -2], time: 'day', times: { day: DAY, dusk: DUSK }, regions: [], lights: [], groundY: GY, props: terrainScene(),
    water: [inland({ rect: [5, -2.5, 7.5, 10] }, 0.3, [0, 0.4])],
    actors: [{ id: 'hero', model: 'own:figure_vanguard_medium', at: [0, 2.5], face: 160, do: { type: 'idle' as const } }],
  },
  squares: {
    name: 'squares', size: [52, 40], base: 'grass', focus: [0, 0], time: 'day', times: { day: DAY, dusk: DUSK }, regions: [], lights: [], groundY: GY, props: squaresScene(),
    actors: [{ id: 'hero', model: 'own:figure_vanguard_medium', at: [-12.5, -2.5], face: 160, do: { type: 'idle' as const } }],
  },
  terrace: {
    name: 'terrace', size: [48, 40], base: 'grass', focus: [2, -5], time: 'day', times: { day: DAY, dusk: DUSK }, regions: [], lights: [], groundY: GY,
    props: [...terrace(['UUUUUUUU', 'UUUUUUUU', 'UUUUUUU.'], -7.5, -10),
      ...[-6.25, -3.75, -1.25, 1.25, 3.75, 6.25, 8.75, 11.25].map((x, i) => at(`cobble_tile_${'aabac'[i % 5]}`, x, -1.25))],
    actors: [{ id: 'hero', model: 'own:figure_vanguard_medium', at: [-3.75, -1.0], face: 180, do: { type: 'idle' as const } }],
  },
  shore: {
    name: 'shore', size: [40, 32], base: 'grass', focus: [1.5, 1], time: 'day', times: { day: DAY, dusk: DUSK }, regions: [], lights: [], groundY: GY, props: shoreScene(),
    water: [{ rect: [-12.5, 0, 2.5, 15] }, { rect: [2.5, 2.5, 7.5, 15] }, { rect: [7.5, 0, 15, 15] }],
    actors: [{ id: 'hero', model: 'own:figure_vanguard_medium', at: [-3.75, -1.5], face: 160, do: { type: 'idle' as const } }],
  },
  water: {
    name: 'water', size: [48, 40], base: 'grass', focus: [4, -2], time: 'day', times: { day: DAY, dusk: DUSK }, regions: [], lights: [], groundY: GY, props: waterScene(),
    water: [inland({ rect: [-1.25, -12.5, 1.25, 12.5] }, 0.35, [0, 0.4]), inland({ rect: [5, -7.5, 12.5, 0] }, 0.7), inland({ rect: [15, -20, 20, 20] }, 0.7, [0, 0.3])],   // the mill race carries its own
    actors: [{ id: 'hero', model: 'own:figure_vanguard_medium', at: [-3, -3.75], face: 90, do: { type: 'idle' as const } }],
  },
  'lane-districts': {
    name: 'lane-districts', size: [80, 36], base: 'grass', focus: [0, 0], time: 'day', times: { day: DAY, dusk: DUSK }, regions: [], lights: [], groundY: GY,
    props: [...lanes(LANES, -34, -7.5, 'poor'), ...lanes(LANES, -10, -7.5, 'market'), ...lanes(LANES, 14, -7.5, 'rich')],
    actors: [{ id: 'hero', model: 'own:figure_vanguard_medium', at: [-3.5, -3], face: 160, do: { type: 'idle' as const } }],
  },
  lanes: {
    name: 'lanes', size: [44, 40], base: 'grass', focus: [0, 0], time: 'day', times: { day: DAY, dusk: DUSK }, regions: [], lights: [], groundY: GY,
    props: [
      ...lanes(LANES, -10, -8.75),
      // front yards: a low wall and a hedge along the lane, each with an opening (no gate)
      ...lineRun('lowwall', [[-7.5, 6.25], [5, 6.25]], { skip: [2], g: 'yard-wall' }),
      ...lineRun('hedge', [[-17.5, 6.25], [-10, 6.25]], { skip: [1], g: 'yard-hedge' }),
      // the lane north through the town-wall gatehouse, on its passage floor
      ...lineRun('townwall', [[-11.25, -11.25], [8.75, -11.25]], { gates: { 2: 'gate_townwall_a' } }),
      at('ground_passage_path_a', -3.75, -11.25, 0),
    ],
    actors: [{ id: 'hero', model: 'own:figure_vanguard_medium', at: [-3.5, -2.5], face: 160, do: { type: 'idle' as const } }],
  },
  farm: {
    name: 'farm', size: [52, 40], base: 'grass', focus: [0, -2], time: 'day', times: { day: DAY, dusk: DUSK }, regions: [], props: farm(), lights: [], groundY: GY,
    actors: [{ id: 'hero', model: 'own:figure_vanguard_medium', at: [-1, 1.5], face: 160, do: { type: 'idle' as const } }],
  },
  'water-sheet': { ...sheet('water-sheet', [
    ['edge_bank_a', 'edge_bank_b', 'edge_bank_c', ['edge_bank_short_a', 2], ['edge_bank_corner_out_a', 1.5], ['edge_bank_corner_in_a', 1.5], 'edge_bank_stone_a', ['edge_bank_stone_short_a', 2], 'edge_bank_stone_corner_a'],
    ['path_stepstones_a', 'path_stepstones_b', ['bridge_timber_a', 6], ['bridge_stone_a', 6], 'dock_span_a', 'dock_span_b', ['dock_end_a', 2], 'dock_post_a'],
  ], { dx: 3, dz: 5 }), noGround: true },
  'farm-sheet': { ...sheet('farm-sheet', [
    ['field_furrow_a', 'field_furrow_b', 'crop_cabbage_1', 'crop_cabbage_2', 'crop_cabbage_3'],
    ['crop_wheat_1', 'crop_wheat_2', 'crop_wheat_3', 'crop_vine_1', 'crop_vine_2', 'crop_vine_3'],
    ['field_edge_a', 'field_edge_b', ['field_edge_short_a', 2], ['field_edge_corner_a', 2], 'field_bed_a', 'field_bed_b', 'field_bed_c'],
  ], { dx: 3, dz: 4 }), groundY: GY },
  ground: { ...sh, groundY: GY },
  'ground-street': {
    name: 'ground-street', size: [64, 52], base: 'grass', focus: [4, 0], time: 'day', times: { day: DAY, dusk: DUSK }, regions: [], props: street(), lights: [], groundY: GY,
    actors: [{ id: 'hero', model: 'own:figure_vanguard_medium', at: [6.2, 7.5], face: 160, do: { type: 'idle' as const } },
             { id: 'ranger', model: 'own:figure_warden_medium', at: [-9, -4], face: 10, do: { type: 'idle' as const } }],
  },
};
