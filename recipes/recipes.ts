// Recipes: common compositions of kit pieces, each a small plot that shows how the pieces are meant to go
// together (which slots, holes and decoration points a composition uses), built with the same builders a
// generator or a level editor would use. Every recipe is a rig scene, `recipe:<name>` (recipes/scenes.ts), so
// `make preview SCENE=recipe:<name>` opens it, `make look PIECES=recipe:<name>` reviews it, and CI renders a
// thumbnail of each for the piece gallery (rig/render/render.ts --recipes).
//
// A recipe's build() is pure: it gets the kit index (export/kit.json) and returns placed pieces, so the same
// code runs in the browser and in Bun (recipes/check.ts, render.ts), and its scene can be sent as data.
import type { Prop, SceneDesc } from '../rig/src/scene';
import type { Region } from '../rig/src/ground';
import type { WaterRegion } from '../gen/water';
import { DAY, DUSK, ground } from '../rig/src/kitscene';
import { decorPoints, type DecorPoint } from '../rig/src/dress';
import { house2, house4, houseRow, placeProps, wallTop, roofApex } from '../families/houses/builders';
import { lineRun } from '../families/lines/scenes';
import { chapel, windmill } from '../gen/landmarks';
import { rng } from '../gen/types';

type Kit = { pieces: Record<string, any> };
type V2 = [number, number];
export type Built = { props: Prop[]; regions?: Region[]; water?: WaterRegion[] };
export type Recipe = {
  name: string;
  title: string;
  /** One line for a grid tile. */
  blurb: string;
  /** How and why the pieces go together: the slots, holes and decoration points it uses. */
  about: string;
  /** The plot, [width, depth], centred on the origin. Keep it tight: it is drawn at the game's 34 px per unit. */
  size: V2;
  build: (kit: Kit) => Built;
};

/** The stage behind a recipe, the same as a piece's render (rig/render/pieces.ts). */
const BG = '#1a1622';

// ---------------------------------------------------------------------------------------------- helpers
const own = (m: string, x: number, z: number, r = 0, y = 0): Prop => ({ m: `own:${m}`, p: [x, z], r, y });
const pieceOf = (m: string) => m.slice(4).split('#')[0].split('@')[0].split('!')[0];
/** The turn that makes an attachment (origin on the wall face, facing −Z like a wall) face out along f. */
const faceTurn = (fx: number, fz: number) => Math.round((Math.atan2(-fx, -fz) * 180) / Math.PI);
/** The decoration points called `name` on the placed pieces, in world space (from kit.json `decor`). */
const points = (props: Prop[], kit: Kit, name: string, where: (d: DecorPoint) => boolean = () => true) =>
  decorPoints(props, kit).filter((d) => d.name === name && where(d));
/** An attachment at a decoration point: its origin on the point, facing where the point faces. */
const at = (m: string, d: DecorPoint, dy = 0): Prop => ({ m: `own:${m}`, p: [d.x, d.z], y: d.y + dy, r: faceTurn(d.fx, d.fz) });
/** A ground prop a little out from a point (beside a door, at a wall's foot), turned square to the wall. */
const outFrom = (m: string, d: DecorPoint, out: number, along = 0, turn = 0): Prop => {
  const ax = -d.fz, az = d.fx;   // along the wall
  return { m: `own:${m}`, p: [d.x + d.fx * out + ax * along, d.z + d.fz * out + az * along], y: 0, r: faceTurn(d.fx, d.fz) + turn };
};
/** Every door apron under a house's door slices: the same origin and turn as the slice (ground README). */
const aprons = (house: Prop[], kind: 'flag' | 'path'): Prop[] => house
  .filter((p) => /^own:door_slice_[lmr]/.test(p.m) && (p.y ?? 0) < 0.5)
  .map((p) => ({ m: `own:apron_${kind}_${pieceOf(p.m).slice(-1)}`, p: p.p, r: p.r, y: 0 }));
const sortX = (a: DecorPoint, b: DecorPoint) => a.x - b.x || a.z - b.z;
/** Move a set of placed pieces (built round the origin) by (dx, dz). */
const shift = (ps: Prop[], dx: number, dz: number) => placeProps(ps, dx, dz, 0);
/** Centres of 2.5 cells from a to b inclusive. */
const cells = (a: number, b: number) => Array.from({ length: Math.round((b - a) / 2.5) + 1 }, (_, i) => a + i * 2.5);
/** Ground tiles on a grid of cell centres; pick names the tile for each cell (variants mixed, _a most common). */
const tiles = (xs: number[], zs: number[], pick: (i: number, j: number) => string | null, r = 0): Prop[] =>
  xs.flatMap((x, i) => zs.map((z, j) => { const m = pick(i, j); return m ? own(m, x, z, r) : null; })).filter((p): p is Prop => !!p);
const mix = (base: string, vs: string, i: number, j: number) => `${base}_${vs[(i * 3 + j * 5) % vs.length]}`;
/** Height of a hanging sign's bracket on a ground storey (the attachments family's rule). */
const SIGN_Y = 3.3 - 0.4;

// ---------------------------------------------------------------------------------------------- recipes
export const RECIPES: Recipe[] = [
  {
    name: 'timber-house',
    title: 'A half-timbered house',
    blurb: 'Two jettied storeys of oak frame and limewash, dressed from its decoration points.',
    about: 'The house is wall bays on the 2.5 grid: each ground bay is a plinth, a post frame and an infill that either ' +
      'stays solid (with a brace) or has a window hole, and the hole takes a window insert at its sill and shutters at the ' +
      'same origin. Two door slices (left and right) make one door hole with their plank leaves. Corner pieces close the ' +
      'footprint, jetty joists carry the upper storey 0.45 out, and roof strips run between two gable ends on the wall-top ' +
      'plane, with the chimney on the ridge. Everything after that hangs off decoration points the pieces carry in kit.json: ' +
      'window boxes at under_window, a lantern at over_door_lamp, a barrel and a pot at the beside_door points, a bench and ' +
      'firewood at wall_base, a jetty downpipe at a corner_base. Path aprons take the door slices\' own origins, so the path ' +
      'meets the step. Built with house2() in families/houses/builders.ts.',
    size: [17, 15],
    build: (kit) => {
      const house = house2(0, -1, {
        front: ['window+open', 'dl', 'dr', 'window+open'], right: ['window', 'solid'],
        back: ['window', 'solid', 'window'], left: ['solid', 'window+closed'],
      }, {
        front: ['window+closed', 'window+open', 'window'], right: ['solid', 'window+open'],
        back: ['window', 'solid', 'window'], left: ['window+open', 'solid'],
      }, 2.5, { vary: 1, style: 'oak_limewash' });
      const front = (d: DecorPoint) => d.z > 2 && d.y < 2;
      const win = points(house, kit, 'under_window', front).sort(sortX);
      const lamp = points(house, kit, 'over_door_lamp', (d) => d.piece === 'door_slice_l');
      const door = points(house, kit, 'beside_door', front).sort(sortX);
      const base = points(house, kit, 'wall_base', front).sort(sortX);
      const corner = points(house, kit, 'corner_base', (d) => d.z > 2 && d.x > 0);
      return {
        props: [
          ...house, ...aprons(house, 'path'),
          ...win.map((d, i) => at(i ? 'window_box_herbs_a' : 'window_box_flowers_a', d)),
          at('wall_lantern_a', lamp[0], -0.1),
          { ...at('barrel_a', door[0]), y: 0 }, { ...at('pot_plant_b', door[1]), y: 0 },
          at('bench_a', base[base.length - 1]), at('firewood_a', base[0]),
          ...corner.map((d) => at('downpipe_jetty_a', d)),
          own('crate_a', -4.6, 4.6, 14), own('bush_round_a', 6.2, 5.0), own('tuft_grass_a', -6.6, 5.6), own('tuft_grass_a', 3.2, 6.2, 40),
        ],
        regions: [{ mat: 'path', rect: [-1.3, 3.2, 1.3, 7.5], jitter: 0.3 }],
      };
    },
  },
  {
    name: 'shop-front',
    title: 'A shop front on a cobbled street',
    blurb: 'A brick-and-tar house with a shop bay, its awning, sign board and goods out on the street.',
    about: 'A shop is a house whose ground-storey bay is a shopfront_bay_a instead of a plinth, frame and infill: the bay ' +
      'is one 2.5 slot of the wall run (a "shop" segment in wallRun), with its counter opening at 1.0. Its over_shop point ' +
      'takes the awning and, 0.55 above, the sign board; the door beside it takes a lantern at one over_door_lamp and a ' +
      'hanging sign at the other. Goods stand at the beside_door points and on a trestle out front. The street is cobble ' +
      'tiles (never turned, variants mixed), finished against the grass by an edge piece with the cobble on its +Z side, ' +
      'and flag aprons under the door slices. The scene drops its procedural ground 0.08 so kit tiles never z-fight it.',
    size: [20, 15],
    build: (kit) => {
      const house = house2(0, -2.5, {
        front: ['shop', 'dl', 'dr', 'window'], right: ['window', 'solid'], back: ['solid', 'window', 'solid'], left: ['solid', 'window'],
      }, {
        front: ['window+open', 'window', 'window+open'], right: ['window', 'solid'], back: ['window', 'solid', 'window'], left: ['solid', 'window+open'],
      }, -2.5, { vary: 2, style: 'brick_tar' });
      const shop = points(house, kit, 'over_shop')[0];
      const lamps = points(house, kit, 'over_door_lamp', (d) => d.y < 3).sort(sortX);
      const door = points(house, kit, 'beside_door').sort(sortX);
      const win = points(house, kit, 'under_window', (d) => d.z > 0).sort(sortX);
      const street = tiles(cells(-8.75, 8.75), cells(2.5, 5), (i, j) => mix('cobble_tile', 'aabacaab', i, j));
      const edge = cells(-8.75, 8.75).map((x, i) => own(i % 3 === 2 ? 'edge_cobble_grass_b' : 'edge_cobble_grass_a', x, 6.25, 180));
      return {
        props: [
          ...house, ...aprons(house, 'flag'), ...street, ...edge,
          at('sign_board_a', shop, 0.55),
          { ...at('wall_lantern_a', lamps[0], -0.1) }, { ...at('sign_hanging_b', lamps[1]), y: SIGN_Y },
          ...win.map((d) => at('window_box_flowers_b', d)),
          { ...at('sack_open_a', door[0]), y: 0 }, { ...at('basket_apples_a', door[1]), y: 0 }, { ...at('barrel_apples_a', door[2]), y: 0 },
          own('stall_trestle_a', -3.8, 3.6, 180), own('crate_shallow_cabbages_a', -4.3, 3.6, 175, 0.815), own('crate_shallow_apples_a', -3.3, 3.6, 185, 0.815),
          own('crate_a', -6.4, 2.6, 10), own('crate_small_a', -6.4, 2.6, 30, 0.595), own('cart_barrow_a', 5.6, 4.2, 200),
          own('lamppost_a', 7.6, 2.4), own('bush_round_b', -8.4, -5.0), own('tuft_grass_a', 8.6, -4.6),
        ],
      };
    },
  },
  {
    name: 'terrace-row',
    title: 'A row of terraced houses',
    blurb: 'Three two-storey houses sharing party walls, one frame in three plaster colours, the middle one gabled.',
    about: 'houseRow() lays houses side by side along one front: each unit lists its own front and back segments and ' +
      'carries its own style suffix (#style~swatch on every piece): here one frame with its own plaster and shutter ' +
      'colours each (p= and s= in the swatch), so the row reads as three houses of one street. The middle one turns a ' +
      'gable to the street (a cross gable over a 7.5 unit on the 7.5 span). At each joint a ' +
      'solid bay closes the fronts, a firewall piece stands on the party wall over the roof, and a ridge stack can sit on ' +
      'it; only the end units get side walls and gable ends. Upper storeys stand flush on the ground storey, their walls ' +
      'the ground walls with each door turned to a window, under one s75 roof (the depth cap for two storeys is 7.5). The ' +
      'pavement is a strip of flag aprons at the doors over cobble tiles, with lanterns and window boxes from each ' +
      'house\'s decoration points.',
    size: [25, 15],
    build: (kit) => {
      const units = [
        { front: ['window+open', 'dl', 'dr'], back: ['window', 'window'], suf: '#oak_limewash~p=ochre:plaster2,s=pine', g: 'row-a', vary: 0 },
        { front: ['window', 'dl', 'dr'], back: ['solid', 'window'], suf: '#oak_limewash~p=bone,s=red', g: 'row-b', vary: 1, gable: true },
        { front: ['window+closed', 'dl', 'dr'], back: ['window', 'solid'], suf: '#oak_limewash~p=skin:plaster2,s=blue', g: 'row-c', vary: 2 },
      ];
      const row = houseRow(0, -2.5, units, { left: ['window', 'solid'], right: ['solid', 'window'] }, { storeys: 2, stacks: [0, 1] }).flat();
      const lamps = points(row, kit, 'over_door_lamp', (d) => d.piece === 'door_slice_l');
      const win = points(row, kit, 'under_window', (d) => d.z > 0 && d.y < 2).sort(sortX);
      const door = points(row, kit, 'beside_door').sort(sortX);
      const street = tiles(cells(-11.25, 11.25), cells(2.5, 5), (i, j) => mix('cobble_tile', 'aabacaab', i, j));
      const edge = cells(-11.25, 11.25).map((x, i) => own(i % 4 === 1 ? 'edge_cobble_grass_c' : 'edge_cobble_grass_a', x, 6.25, 180));
      return {
        props: [
          ...row, ...aprons(row, 'flag'), ...street, ...edge,
          ...lamps.map((d) => at('wall_lantern_a', d, -0.1)),
          ...win.filter((_, i) => i !== 1).map((d, i) => at(i % 2 ? 'window_box_herbs_a' : 'window_box_flowers_a', d)),
          { ...at('pot_plant_a', door[1]), y: 0 }, { ...at('barrel_small_a', door[2]), y: 0 }, { ...at('planter_barrel_a', door[5]), y: 0 },
          own('cat_sitting_a', -3.6, 2.2, 150), own('crate_a', 9.8, 2.5, -8), own('lamppost_b', -10.6, 4.8),
        ],
      };
    },
  },
  {
    name: 'market-corner',
    title: 'A market stall corner',
    blurb: 'A stall row built from slices, single stalls with cloths and goods, a trestle and a cart on banded setts.',
    about: 'Market stalls compose two ways. The stall row is a spanning piece built as slices: a left end, any number of ' +
      'middles (each exactly one 2.5 module, variants mixed) and a right end, each at the centre of its own bay along the ' +
      'run, so any length is l + n × mid + r. A single stall is a set at one origin and turn: stall_frame_a, a cloth that ' +
      'fits it (red or blue) and a goods piece for its trade on the counter. A trestle takes shallow crates and baskets on ' +
      'its table top (0.815), and a free-standing pole awning shades it; a cart takes its load piece at its own origin. The square is banded setts tiles, turned ' +
      'so the bands run along the nearest side.',
    size: [15, 12.5],
    build: () => ({
      props: [
        ...tiles(cells(-6.25, 6.25), cells(-5, 5), (i, j) => (i === 2 && j === 3 ? 'ground_square_setts_b' : 'ground_square_setts_a')),
        own('stall_run_l', -3.75, -2.4), own('stall_run_mid_a', -1.25, -2.4), own('stall_run_mid_b', 1.25, -2.4), own('stall_run_r', 3.75, -2.4),
        ...['stall_frame_a', 'stall_cloth_red_a', 'stall_goods_produce_a'].map((m) => own(m, -3.6, 2.6, 180)),
        ...['stall_frame_a', 'stall_cloth_blue_a', 'stall_goods_pots_a'].map((m) => own(m, -0.4, 2.6, 180)),
        own('awning_pole_b', 3.4, 2.8, 170), own('stall_trestle_b', 3.4, 2.8, 170), own('crate_shallow_apples_a', 2.95, 2.75, 172, 0.815), own('basket_apples_a', 3.9, 2.85, 20, 0.815),
        own('cart_a', 6.0, -0.2, 95), own('cart_load_sacks_a', 6.0, -0.2, 95),
        own('crate_a', -5.6, 1.4, 8), own('crate_a', -5.6, 1.4, 20, 0.595), own('sack_a', -5.4, 3.9, 30), own('basket_tall_a', 1.4, 3.8),
        own('barrel_a', -5.9, -4.7), own('crate_long_a', 2.0, -5.0, 90), own('sack_slumped_a', 5.0, 3.9, 60),
        own('crate_shallow_cabbages_a', -2.4, -0.5, 4), own('basket_apples_a', 0.2, -0.6, 30), own('crate_apples_a', 2.6, -0.5, -6),
        own('parasol_table_a', -5.3, 5.0), own('chickens_a', 4.2, 5.4, 40),
        own('lamppost_a', -6.4, -0.2), own('noticeboard_a', 4.6, -5.4, 0),
      ],
    }),
  },
  {
    name: 'farmyard',
    title: 'A fenced yard with a cottage',
    blurb: 'A boarded cottage with a picket-fenced front yard: a gate, a coop and hens, a woodshed and a pig pen.',
    about: 'Fences, low walls and hedges are lines: lineRun() walks a path in 2.5 slots, a span centred in each (a short ' +
      'span for a 1.25 remainder), a corner piece at every turn, an end piece at each open end, and a gate in place of ' +
      'one span. Outside is on the left of travel, so the run goes clockwise seen from above to face its good side out. ' +
      'This one leaves the cottage\'s front corners and comes back to them, closing the yard against the house wall. Yard ' +
      'props stand loose inside it, each square to the fence or the wall within a few degrees: the woodshed\'s back can ' +
      'stand against a house wall, the coop\'s door faces out, hens scatter near it.',
    size: [17, 16],
    build: (kit) => {
      const house = house4(0, -3.75, {
        front: ['window+open', 'dl', 'dr', 'window'], right: ['window', 'solid'], back: ['solid', 'window', 'solid'], left: ['solid', 'window+closed'],
      }, true, { vary: 1, chimney: 2.5, style: 'boarded_shingle' });
      const fence = lineRun('fence', [[5, 0], [5, 6.25], [-5, 6.25], [-5, 0]], { gates: { 4: 'gate_fence_a' }, posts: [6] });
      const win = points(house, kit, 'under_window', (d) => d.z > -1).sort(sortX);
      const lamp = points(house, kit, 'over_door_lamp', (d) => d.piece === 'door_slice_l');
      return {
        props: [
          ...house, ...fence, ...aprons(house, 'path'),
          at('window_box_flowers_a', win[0]), at('lantern_wall_b', lamp[0], -0.1),
          own('coop_a', -3.3, 4.2, 160), own('chickens_a', -1.8, 3.2, 30), own('chickens_a', -3.6, 2.0, 200),
          own('woodshed_a', -6.0, -2.5, 90), own('chopping_block_a', -6.5, 0.6, 20), own('heap_logs_a', -7.2, 3.0, 90),
          own('pig_pen_a', 3.2, 3.9, 180), own('trough_a', 3.3, 1.3, 180), own('cart_barrow_a', 1.8, 0.9, 150),
          own('haystack_a', 6.9, -5.4), own('bush_round_c', 7.0, 4.5), own('tuft_grass_a', -6.8, 6.6), own('tuft_grass_a', 6.4, 7.3, 80),
        ],
        regions: [{ mat: 'path', line: [[0, 0.3], [1.25, 6.25], [1.0, 8]], width: 1.2, jitter: 0.3 }, { mat: 'dirt', rect: [-4.4, 0.6, 4.4, 5.6], jitter: 0.5 }],
      };
    },
  },
  {
    name: 'well-square',
    title: 'A well in a small square',
    blurb: 'An open well on a flagged centre piece, ringed by setts, a dressed border, benches and lamps.',
    about: 'A well is a set at one origin and turn: well_base_a, then either well_frame_a with well_bucket_a (open) or ' +
      'well_cover_a (closed). The square is ground tiles on the 2.5 grid: a 5.0 centre piece (a flagged disc in a dressed ' +
      'ring, made to hold a fountain or a well) on a grid point, banded setts round it, turned so the bands run with the ' +
      'nearest side, and a border edge piece along each side (its band 0.6 inside the edge line) with a border corner at ' +
      'each turn. Benches face the well; a trough and a bucket stand beside it, and paired tub trees mark the corners.',
    size: [15, 15],
    build: () => {
      const xs = cells(-6.25, 6.25);
      const setts = tiles(xs, xs, (i, j) => (i >= 2 && i <= 3 && j >= 2 && j <= 3 ? null : 'ground_square_setts_a'), 0)
        .map((t) => (Math.abs(t.p[0]) > Math.abs(t.p[1]) ? { ...t, r: 90 } : t));
      const border = xs.flatMap((v) => [own('ground_square_border_a', v, -7.5, 180), own('ground_square_border_a', v, 7.5, 0), own('ground_square_border_a', -7.5, v, -90), own('ground_square_border_a', 7.5, v, 90)]);
      const corners = ([[7.5, 7.5, 0], [-7.5, 7.5, -90], [-7.5, -7.5, 180], [7.5, -7.5, 90]] as const).map(([x, z, r]) => own('ground_square_border_corner_a', x, z, r));
      return {
        props: [
          own('ground_square_centre_a', 0, 0), ...setts, ...border, ...corners,
          ...['well_base_a', 'well_frame_a', 'well_bucket_a'].map((m) => own(m, 0, 0, 20)),
          own('trough_a', 1.9, 1.1, 20), own('bucket_water_a', -1.4, 1.3), own('bucket_a', -1.1, 1.75, 40),
          own('bench_free_a', 0, 4.6, 180), own('bench_free_a', 0, -4.6, 0), own('bench_free_a', -4.6, 0, -90),
          own('lamppost_c', 5.2, -5.2, 45), own('lamppost_c', -5.2, 5.2, 225),
          own('tree_tub_clipped_a', 6.0, 6.0), own('tree_tub_clipped_b', -6.0, -6.0), own('urn_planted_a', 5.6, 3.6), own('urn_planted_b', -5.6, -3.6),
        ],
      };
    },
  },
  {
    name: 'chapel',
    title: 'A small chapel and its yard',
    blurb: 'A stone chapel with lancet windows, a bellcote and a cross, a walled churchyard and a lychgate.',
    about: 'Landmark buildings are house pieces with some bays swapped: chapel() builds a stone_slate house (plate frames, ' +
      'no braces) and replaces a front bay with the arched door wall and its door insert, and other bays with lancet walls ' +
      'and their windows. The bellcote and the ridge cross stand on the ridge, at the roof\'s apex height over the wall-top ' +
      'plane. The churchyard wall is a low-wall line run (clockwise, good face out) with one slot skipped, where the ' +
      'lychgate stands with its path running through it; headstones face the path.',
    size: [16, 17],
    build: () => {
      const ch = chapel([0, -3], 0, rng(5)).filter((p) => !/^own:(tree_|lychgate|lamppost)/.test(p.m));
      const wall = lineRun('lowwall', [[6.25, -6.25], [6.25, 6.25], [-6.25, 6.25], [-6.25, -6.25]], { skip: [7], posts: [2, 10] });
      return {
        props: [
          ...ch, ...wall, own('lychgate_a', 0, 6.25, 180), own('lamppost_b', 1.9, 7.6, 180),
          own('bush_round_a', -5.2, 4.6), own('urn_planted_c', 4.9, 4.9), own('tuft_grass_a', 7.2, -2.0), own('tuft_grass_a', -7.2, 1.0, 90),
        ],
        regions: [{ mat: 'path', rect: [-0.7, 0.6, 0.7, 8.5], jitter: 0.25 }],
      };
    },
  },
  {
    name: 'stream-bridge',
    title: 'A bridge over a stream',
    blurb: 'A stone footbridge on a path across a stream between earth banks, with reeds, lilies and rocks.',
    about: 'Water is a region of the scene (its surface at -0.30), and its edges are ground_edge pieces: each bank piece ' +
      'sits on the middle of a 2.5 tile edge with the water on its +Z, so the left bank turns 90 and the right -90. ' +
      'Variants of the bank mix along the run. The bridge crosses along its own X a channel 2.5 wide, so it stands at ' +
      'the channel\'s centre with its ramps landing on the path either side. Things in the water (reeds, lily pads, ' +
      'a mossy rock) stand on the bed or float, away from the bridge, never more than a few to a bank.',
    size: [16, 15],
    build: () => {
      const banks = cells(-6.25, 6.25).flatMap((z, k) => [own(`edge_bank_${'abcab'[k % 5]}`, -1.25, z, 90), own(`edge_bank_${'cabba'[k % 5]}`, 1.25, z, -90)]);
      return {
        props: [
          ...banks, own('bridge_stone_a', 0, 0),
          own('reeds_water_a', -0.7, -4.6), own('reeds_water_b', 0.75, 4.1), own('reeds_water_a', 0.7, 6.6, 60),
          own('lily_pad_a', 0.1, -6.3), own('lily_pad_c', -0.3, 2.9), own('rock_water_a', 0.2, -2.6, 30),
          own('signpost_a', -3.4, -1.2, 0), own('bench_free_a', 4.2, -1.6, 0), own('bush_round_b', -5.2, 3.6), own('bush_round_a', 5.6, 4.6),
          own('rock_b', -4.4, -5.2), own('fern_a', 3.4, -5.4), own('tuft_grass_a', -2.6, 5.6), own('heather_a', 6.2, -5.0),
        ],
        regions: [{ mat: 'path', line: [[-8, 0.3], [-2.5, 0], [2.5, 0], [8, -0.4]], width: 1.3, jitter: 0.3 }],
        water: [{ rect: [-1.25, -7.5, 1.25, 7.5] }],
      };
    },
  },
  {
    name: 'town-gate',
    title: 'A gate in the town wall',
    blurb: 'The gatehouse in a town wall run between two towers, its doors open on a cobbled road.',
    about: 'The town wall is a line like a fence, at a bigger scale: spans in 2.5 slots, end pieces on open ends, and ' +
      'outside on the left of travel (here the far side). The gatehouse is a gate that takes two slots (5.0) instead of one, ' +
      'and its doors are inserts at the gate\'s own origin and turn (open, closed, or a drawbridge over a moat). Towers ' +
      'stand on the run line centred on a span joint, covering 1.95 each way. The spans carry line_base points on both ' +
      'faces: a weapon rack and a barrel stand at two on the town side. Inside the gate a brazier and a lamp; outside, a ' +
      'cart waits on the road.',
    size: [21, 14],
    build: (kit) => {
      // ten slots from -10 to 10: the gatehouse takes slots 3 and 4, centred on x = 0; towers on the joints at ±5
      const wall = lineRun('townwall', [[-10, -1.25], [10, -1.25]], { gates: { 3: 'gate_townwall_a' } });
      const towers = [own('townwall_tower_a', -5, -1.25, 0), own('townwall_tower_a', 5, -1.25, 0)];
      // the wall's line_base points on its town side (+Z here) are where things stand against it
      const inside = points(wall, kit, 'line_base', (d) => d.z > -1).sort(sortX);
      return {
        props: [
          ...wall, ...towers, own('gate_townwall_doors_open_a', 0, -1.25, 0),
          { ...at('weapon_rack_a', inside[0]), y: 0 }, { ...at('barrel_a', inside[inside.length - 1]), y: 0 }, own('crate_a', 9.0, 1.3, 6),
          own('brazier_a', 2.9, 1.8), own('lamppost_a', -2.9, 2.6), own('hitching_post_a', 3.2, 4.4), own('barrel_small_a', -7.6, 1.9),
          own('cart_a', 1.4, -5.6, 80), own('cart_load_hay_a', 1.4, -5.6, 80), own('signpost_old_a', -2.8, -4.4, 0),
          own('bush_round_c', -8.4, -5.0), own('tuft_grass_a', 7.6, -4.4), own('tuft_grass_a', -8.8, 4.8, 30), own('bush_round_a', 8.6, 4.6),
        ],
        regions: [{ mat: 'cobble', rect: [-2.0, -2.5, 2.0, 7], jitter: 0.25 }, { mat: 'path', rect: [-1.6, -7, 1.6, -2.5], jitter: 0.35 }],
      };
    },
  },
  {
    name: 'smithy',
    title: 'A smithy',
    blurb: 'A small boarded workshop with its forge, anvil and quench tub in the yard, a horse at the rail.',
    about: 'A trade is a house plus a yard set. The workshop is a one-storey house4() with a ridge chimney; its door\'s ' +
      'over_door_lamp points take a lantern and the trade sign (an anvil cut-out, hung edge-on so it reads along the ' +
      'street). The forge stands with its own back wall to the yard edge, the anvil and quench tub in front of it, the ' +
      'grindstone and a spare wheel to one side; the horse stands alongside the hitching rail, head toward the rail\'s end.',
    size: [16, 14],
    build: (kit) => {
      const house = house4(-3.75, -2.5, {
        front: ['window', 'dl', 'dr'], right: ['window', 'solid'], back: ['solid', 'window'], left: ['solid', 'window'],
      }, true, { vary: 2, chimney: -1.25, style: 'boarded_shingle' });
      const lamps = points(house, kit, 'over_door_lamp').sort(sortX);
      const base = points(house, kit, 'wall_base', (d) => d.z > 0).sort(sortX);
      return {
        props: [
          ...house, ...aprons(house, 'path'),
          at('wall_lantern_a', lamps[0], -0.1), { ...at('sign_trade_anvil_a', lamps[1]), y: SIGN_Y }, at('firewood_b', base[0]),
          own('forge_a', 4.2, -2.6, 180), own('anvil_a', 4.0, -0.2, 170), own('quench_tub_a', 5.6, -0.6), own('tool_rack_a', 6.6, -3.0, 180),
          own('grindstone_a', 2.2, 1.6, 30), own('wheel_spare_a', 1.6, -2.9, 180), own('crate_a', 6.8, 1.2, 12),
          own('hitching_rail_a', 3.4, 4.6, 180), own('horse_a', 3.4, 5.3, 180), own('trough_a', 6.4, 4.5, 180),
          own('bush_round_b', -7.2, 4.8), own('tuft_grass_a', -2.4, 5.8), own('barrel_a', -0.2, 1.1),
        ],
        regions: [{ mat: 'dirt', rect: [1.0, -4.0, 8.0, 3.0], jitter: 0.5 }, { mat: 'path', line: [[-3.75, 1.2], [-2.5, 4], [0, 7]], width: 1.2, jitter: 0.3 }],
      };
    },
  },
  {
    name: 'harbour-quay',
    title: 'A quay with a jetty',
    blurb: 'A dressed quay edge with a timber jetty out over the water, a fishing boat moored alongside.',
    about: 'A quay is a water edge like a bank, its pieces on the tile edges with the water on their +Z. A jetty runs ' +
      'out from the edge line: dock spans along their own +X, the first starting on the bank line (an end piece can ' +
      'close the last span). A boat floats at its origin (its keel under the -0.30 surface) and is moored with its side ' +
      'about 0.2 off the dock or quay. The quay crane stands at the edge with its jib out over the water; bollards, ' +
      'creels, nets and crates stand on the flags behind the edge.',
    size: [17.5, 12.5],
    build: () => {
      const edge = cells(-7.5, 7.5).map((x, i) => own(i % 3 === 1 ? 'edge_quay_b' : 'edge_quay_a', x, -1.25, 180));
      const flags = tiles(cells(-7.5, 7.5), cells(0, 5), () => 'ground_flag_tile_a');
      return {
        props: [
          ...edge, ...flags,
          own('dock_span_a', 1.25, -2.5, 90), own('dock_span_b', 1.25, -5.0, 90),
          own('boat_fishing_a', -3.4, -3.45, 180), own('dock_punt_a', 2.85, -3.8, 92), own('dock_post_a', 6.2, -2.0),
          own('crane_quay_a', -5.0, -0.6, 0), own('bollard_a', 4.6, -0.6, 0), own('bollard_b', -2.4, -0.6, 0),
          own('creels_a', -3.4, 1.2, 10), own('net_heap_a', 3.0, 1.0), own('net_rack_a', 5.6, 3.6, 180), own('crate_a', -6.6, 2.0, 4),
          own('crate_a', -6.6, 2.0, 18, 0.595), own('barrel_a', -5.6, 2.6), own('rope_coil_a', 1.8, 0.6), own('oars_a', 0.0, 2.4, 80),
          own('boat_upturned_a', -2.0, 4.2, 10),
        ],
        water: [{ rect: [-8.75, -6.25, 8.75, -1.25] }],
      };
    },
  },
  {
    name: 'field-plot',
    title: 'A field with a scarecrow',
    blurb: 'Furrow tiles with crops on them, a turf margin, a rail fence with a field gate, and the harvest at the edge.',
    about: 'A field is field_tile pieces on the 2.5 grid, rows running along their X and continuing tile to tile; each ' +
      'crop piece stands on a tile at the same origin and turn, its stage (1 to 3) picked per row so the field ripens ' +
      'unevenly. A field edge piece runs along each side of the tiled area (the field on its +Z), with a corner piece at ' +
      'each turn, and a fence stands on the same edge line, outer face out. A field gate replaces one span.',
    size: [16, 14],
    build: () => {
      const xs = cells(-3.75, 3.75), zs = cells(-3.75, 1.25);
      const field = tiles(xs, zs, (i, j) => (i + j) % 3 === 1 ? 'field_furrow_b' : 'field_furrow_a');
      const crops = tiles(xs, zs, (i, j) => (j < 2 ? `crop_wheat_${i % 4 === 3 ? 2 : 3}` : `crop_cabbage_${(i + j) % 2 ? 3 : 2}`));
      const edges = [
        ...xs.map((x) => own('field_edge_a', x, -5, 0)), ...xs.map((x) => own('field_edge_b', x, 2.5, 180)),
        ...zs.map((z) => own('field_edge_a', -5, z, -90)), ...zs.map((z) => own('field_edge_b', 5, z, 90)),
        ...([[-5, -5], [5, -5], [5, 2.5], [-5, 2.5]] as const).map(([x, z]) => own('field_edge_corner_a', x, z)),
      ];
      const fence = lineRun('fence_rail', [[-5, -5], [5, -5], [5, 2.5], [-5, 2.5]], { closed: true, gates: { 9: 'gate_fence_rail_a' }, posts: [2] });
      return {
        props: [
          ...field, ...crops, ...edges, ...fence,
          own('scarecrow_a', 1.2, -1.3, 160), own('haystack_a', -6.7, -2.2), own('cart_a', 2.6, 4.6, 190), own('cart_load_hay_a', 2.6, 4.6, 190),
          own('heap_stooks_a', -6.6, 2.4, 20), own('sack_a', 4.6, 3.6), own('basket_a', 0.6, 3.6),
          own('bush_hedge_a', 7.2, -4.4, 90), own('tuft_grass_a', -6.6, 5.4), own('tuft_grass_a', 6.8, 4.8, 50),
        ],
        regions: [{ mat: 'path', rect: [-2.2, 2.7, -0.3, 7], jitter: 0.35 }],
      };
    },
  },
  {
    name: 'campsite',
    title: 'A camp in a clearing',
    blurb: 'Tents round a cooking fire, the officers\' tent at the head, kit laid out, under tall pines.',
    about: 'A camp is a set laid round its hearth: camp_hearth_a at the centre with about 1.5 clear round it, the ' +
      'officers\' wall tent at the head with its door toward the fire, ridge tents round it, and the camp kit pieces ' +
      '(bedrolls, bags, shields on a log, a spear tripod, an armour stand, the cook\'s table, a water butt, the standard) ' +
      'between them, the bread oven beside the big tent with its mouth to the camp. Tall pines and rocks close the clearing.',
    size: [16, 15],
    build: () => ({
      props: [
        own('camp_hearth_a', 0, 0.4), own('tent_large_a', 0, -4.0, 180), own('tent_a', -4.4, 0.6, 105), own('tent_b', 4.4, 1.0, -100),
        own('camp_kit_a', -2.0, 3.0, 165), own('camp_kit_b', 2.6, -1.8, 200), own('camp_kit_c', 1.6, 3.4, 190), own('camp_kit_d', -2.6, -2.2),
        own('camp_kit_e', 3.2, -4.2, 160), own('camp_kit_f', -3.4, -4.6, 175), own('camp_kit_g', -4.6, -3.0, 120), own('camp_kit_h', 2.2, 0.0, 0),
        own('camp_oven_a', -5.6, -5.2, 150),
        own('tree_pine_scots_tall_a', -5.0, 4.4), own('tree_pine_scots_tall_c', 5.2, -4.8), own('log_fallen_a', 4.6, 5.0, 20),
        own('rock_c', -6.6, 1.8), own('fern_b', 6.6, 2.6), own('fern_a', -1.6, 6.2), own('tuft_grass_a', 0.8, 6.6), own('mushrooms_a', 5.6, 3.8),
      ],
      regions: [{ mat: 'dirt', circle: [0, 0.4, 3.2], jitter: 0.6 }, { mat: 'path', line: [[0, 2.4], [0.6, 7.5]], width: 1.0, jitter: 0.3 }],
    }),
  },
  {
    name: 'windmill',
    title: 'A windmill on its rise',
    blurb: 'A stone tower mill with cap, sails and reefing stage, sacks and a cart at its door.',
    about: 'A windmill is a set of landmark pieces that all share one origin, the bottom centre of the tower: the tower, ' +
      'the cap, the sails (they turn about the windshaft, from their rotor metadata) and an optional reefing stage. ' +
      'windmill() in gen/landmarks.ts adds what stands at the door (the tower\'s front is its −Z): a heap of sacks, an ' +
      'open sack, a cart with a sack load. Keep about 8 × 8 clear round it; the sails sweep 5.3 from the centre.',
    size: [15, 15],
    build: () => ({
      props: [
        ...windmill([0, -1], 180, rng(3)).filter((p) => !/^own:(tree_)/.test(p.m)),
        own('windmill_gallery_a', 0, -1, 180), own('heap_stooks_a', -5.6, 4.6, 30), own('bush_round_c', 5.8, -5.6), own('tuft_grass_a', -6.2, -4.4),
      ],
      regions: [{ mat: 'dirt', circle: [0, -1, 3.4], jitter: 0.6 }, { mat: 'path', line: [[0, 2], [0.6, 4.5], [-0.6, 7.5]], width: 1.4, jitter: 0.3 }],
    }),
  },
];

/** A recipe as a rig scene: its plot of grass and what build() placed, at the game camera by day. Pieces the
 *  kit doesn't have are left out (as the rig would); recipes/check.ts fails on any. */
export function recipeScene(r: Recipe, kit: Kit): SceneDesc {
  const b = r.build(kit);
  // on kit ground tiles, drop the procedural ground just below their y = 0 tops so the two never z-fight
  const onTiles = b.props.some((p) => /^(ground_tile|field_tile)$/.test(kit.pieces[pieceOf(p.m)]?.slot ?? ''));
  return {
    ...(onTiles ? { groundY: -0.08 } : {}),
    name: `recipe:${r.name}`, size: r.size, base: 'grass', regions: b.regions ?? [], water: b.water,
    props: b.props.filter((p) => !p.m.startsWith('own:') || kit.pieces[pieceOf(p.m)]),
    lights: [], actors: [], focus: [0, 0], time: 'day',
    times: { day: { ...DAY, bg: BG }, dusk: { ...DUSK, bg: BG } },
  };
}

/** The kit pieces a recipe uses, with how many of each, most used first. */
export function recipePieces(r: Recipe, kit: Kit): { piece: string; n: number }[] {
  const n = new Map<string, number>();
  for (const p of r.build(kit).props) if (p.m.startsWith('own:')) n.set(pieceOf(p.m), (n.get(pieceOf(p.m)) ?? 0) + 1);
  return [...n].map(([piece, k]) => ({ piece, n: k })).sort((a, b) => b.n - a.n || a.piece.localeCompare(b.piece));
}
