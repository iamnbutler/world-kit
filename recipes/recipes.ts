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
import { inland, type WaterRegion } from '../gen/water';
import { DAY, DUSK, ground } from '../rig/src/kitscene';
import { decorPoints, type DecorPoint } from '../rig/src/dress';
import { house2, house4, houseRow, placeProps, wallTop, roofApex, STOREY } from '../families/houses/builders';
import { lineRun } from '../families/lines/scenes';
import { onGround, groundOf, backToWall, splitLevel, type Level } from '../families/houses/slopes';
import { wallHouse, wallHouseGable, leanTo } from '../families/houses/walls';
import { chapel, windmill } from '../gen/landmarks';
import { cottage, longhouse, range } from '../families/houses/cottages';
import { rng } from '../gen/types';
import { LEVEL_STEP, gridOf, type Terrain } from '../rig/src/terrain';

type Kit = { pieces: Record<string, any> };
type V2 = [number, number];
export type Built = { props: Prop[]; regions?: Region[]; water?: WaterRegion[]; levels?: SceneDesc['levels']; terrain?: Terrain; groundY?: number };
export type Recipe = {
  name: string;
  title: string;
  /** One line for a grid tile. */
  blurb: string;
  /** What it is, in a sentence or two. */
  about: string;
  /** How the pieces go together, a few short points: the builder, the slots, holes and decoration points it uses. */
  notes: string[];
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
/** The pieces of a house's wall bay (plinth, frame, infill, hole, window, shutters, brace, stains). */
const BAY_PIECE = /^own:(plinth_|wall_frame_|infill_|hole_|window_grid|shutters_|stain_)/;
/** Take out the wall bay centred at (x, z) and put other pieces at its origin and turn (gen/landmarks.ts does the same). */
const swapBay = (ps: Prop[], x: number, z: number, r: number, put: { m: string; y?: number }[]): Prop[] => {
  const g = ps.find((p) => p.g)?.g;
  return [...ps.filter((p) => !(BAY_PIECE.test(p.m) && Math.hypot(p.p[0] - x, p.p[1] - z) < 0.05)), ...put.map((q) => ({ m: `own:${q.m}`, p: [x, z] as V2, r, y: q.y ?? 0, g }))];
};


/** Slices laid along a straight run from a to b, each 2.5, outside on the left of travel (lines README): a curtain,
 *  a hoarding over it. `null` leaves a slot empty (a gatehouse or a tower takes it). */
function sliceRun(a: V2, b: V2, slices: (string | null)[], y = 0): Prop[] {
  const L = Math.hypot(b[0] - a[0], b[1] - a[1]), u: V2 = [(b[0] - a[0]) / L, (b[1] - a[1]) / L];
  const r = Math.round((Math.atan2(-u[1], u[0]) * 180) / Math.PI);
  return slices.flatMap((m, k) => (m ? [{ m: `own:${m}`, p: [a[0] + u[0] * (k * 2.5 + 1.25), a[1] + u[1] * (k * 2.5 + 1.25)] as V2, r, y, g: 'curtain' }] : []));
}

/** A two-storey market hall of `bays` 2.5 bays along X, 7.5 deep, centred on the origin: the landmarks family's arcade
 *  slices (hall_market_* or hall_market_stone_*) for the open ground storey, and house2's jettied upper storey, s84
 *  roof and jetty joists for the room above (its ground walls and chimney left out), with hall_turret_a on the ridge.
 *  mids: the mid variants left to right (n - 2 of them). */
function hallMarket(bays: number, o: { stone?: boolean; mids: string[]; style?: string; vary?: number; upper: { front: string[]; right: string[]; back: string[]; left: string[] }; turret?: number }): Prop[] {
  const set = o.stone ? 'hall_market_stone' : 'hall_market', w = bays * 2.5, g = 'hall';
  const solid = (n: number) => Array.from({ length: n }, () => 'solid');
  // timber: the room jettied out over the posts (house2: jetty joists, upper walls 8.4 deep, s84 roof); stone: the room
  // stands flush on the masonry band (house4's upper storey at 3.30, s75 roof), so the stone runs up to the timber
  const upper = (o.stone
    ? house4(0, 0, o.upper, true, { vary: o.vary, style: o.style, storeys: 2 })
    : house2(0, 0, { front: solid(bays - 1), right: solid(2), back: solid(bays - 1), left: solid(2) }, o.upper, 0, { vary: o.vary, style: o.style }))
    .filter((p) => (p.y ?? 0) > 3 && !/chimney_/.test(p.m)).map((p) => ({ ...p, g }));
  const names = [`${set}_l`, ...o.mids.map((v) => `${set}_mid_${v}`), `${set}_r`];
  const arcade = names.map((m, k): Prop => ({ m: `own:${m}`, p: [-w / 2 + 1.25 + k * 2.5, 0], r: 0, y: 0, g }));
  const ridge = o.stone ? wallTop(1) + 2.8 + roofApex(7.5) + 0.116 : wallTop(2) + roofApex(8.4) + 0.116;
  return [...arcade, ...upper, { m: 'own:hall_turret_a', p: [o.turret ?? 0, 0], r: 0, y: ridge, g }];
}

// ---------------------------------------------------------------------------------------------- recipes
/** A plot (built round the origin, front +Z) turned deg about Y and moved to (x, z): its props and its ground. A rect
 *  region turns into a wide line along its longer side, since a turned rect is no longer a rect. edge: keep the plot's
 *  own bushes, tufts and rocks at its edges (a recipe that places several plots dresses the ground between them itself). */
function placePlot(b: Built, x: number, z: number, deg: number, edge = false): Built {
  const t = (deg * Math.PI) / 180, c = Math.cos(t), sn = Math.sin(t);
  const rot = ([px, pz]: V2): V2 => [px * c + pz * sn + x, -px * sn + pz * c + z];
  const regions = (b.regions ?? []).map((r): Region => {
    if ('rect' in r) {
      const [x0, z0, x1, z1] = r.rect, wide = x1 - x0 >= z1 - z0;
      const line: V2[] = wide ? [[x0, (z0 + z1) / 2], [x1, (z0 + z1) / 2]] : [[(x0 + x1) / 2, z0], [(x0 + x1) / 2, z1]];
      return { mat: r.mat, line: line.map(rot), width: wide ? z1 - z0 : x1 - x0, jitter: r.jitter };
    }
    if ('line' in r) return { ...r, line: r.line.map(rot) };
    return { ...r, circle: [...rot([r.circle[0], r.circle[1]]), r.circle[2]] as [number, number, number] };
  });
  const props = b.props.filter((p) => edge || !/^own:(bush_|tuft_|rock_)/.test(p.m));
  return { props: placeProps(props, x, z, deg), regions };
}

// ---------------------------------------------------------------------------------------------- cottage plots
// Each village cottage is a plot of its own, built round the origin with its front to +Z: the cottage recipes show
// one each, and the hamlet and the green place the same plots, so a household is composed once.

/** The dairywoman's cottage: whitewashed cob under an old thatch, 10 x 5, its front wall at z = 1, and a low dairy
 *  wing off the back (an L), inset 1.25 from the left gable, its door on the yard. */
function cobCottagePlot(kit: Kit): Built {
  const CZ = -1.5, FZ = 1.0, BZ = -4.0, ST = 'thatch_pink~p=bone:plaster3';
  const house = cottage(0, CZ, { front: ['window_b', 'dl', 'dr', 'window'], right: ['blocked'], back: ['window', 'solid', 'solid'], left: ['solid'] },
    { set: 'cob', stack: 'left', oven: 'left', sag: 1, dormers: [-2.5], porch: true, style: ST, vary: 0, lit: true });
  // the dairy: a low range 5 out from the back wall (turned 90, so its left end meets the house), x -3.75 to 1.25
  const dairy = range({ at: [-1.25, BZ - 2.5], turn: 90, len: 5, span: 5, low: true, front: ['half', 'window'], back: ['door', 'half'], right: ['solid'],
    ends: { left: 'into:1.25' }, style: ST, vary: 1, lit: true, g: house[0].g });
  const fence = lineRun('fence', [[3.75, FZ], [3.75, FZ + 3.75], [-3.75, FZ + 3.75], [-3.75, FZ]], { gates: { 3: 'gate_fence_a' } });
  const win = points(house, kit, 'under_window', (d) => d.z > FZ - 0.1 && d.x > 1);
  const end = points(dairy, kit, 'wall_base', (d) => d.z < BZ - 4.9);
  const corner = points(house, kit, 'corner_base', (d) => d.x > 0 && d.z < CZ);
  return {
    props: [
      ...house, ...dairy, ...fence, ...aprons(dairy, 'path'),
      // the front garden: flower beds either side of the path, short beds along the fence
      own('field_bed_flowers_a', -2.05, FZ + 2.65), own('field_bed_flowers_a', 2.05, FZ + 2.65),
      own('field_bed_flowers_short_a', -3.15, FZ + 1.0, 90), own('field_bed_flowers_short_a', 3.15, FZ + 1.0, 90),
      at('window_box_flowers_a', win[0]), own('cat_sitting_a', 0.55, FZ + 2.15, 200), own('bucket_a', -0.95, FZ + 2.05, 10),
      // the yard behind: firewood against the dairy's end, the rain barrel, washing out on the line, hives under the apple tree
      at('firewood_a', end[0]), at('downpipe_barrel_a', corner[0]),
      own('laundry_poles_l', 3.75, -7.4), own('laundry_poles_r', 6.25, -7.4), own('basket_a', 5.2, -6.2, 30),
      own('tree_apple_a', -7.2, -6.4), own('beehive_b', -7.2, -3.6, 90), own('chickens_a', 3.4, -5.4, 120),
      own('bush_round_a', 7.4, 2.6), own('tuft_grass_a', -6.2, 4.4), own('tuft_grass_a', 6.6, 5.6, 70),
    ],
    regions: [{ mat: 'path', line: [[0, FZ + 1.85], [0, FZ + 3.75], [0.3, 8.5]], width: 1.1, jitter: 0.25 },
      { mat: 'dirt', rect: [1.4, -8.6, 7.4, BZ - 0.2], jitter: 0.5 }, { mat: 'path', line: [[-4.0, -6.5], [-5.0, -8.0], [-5.6, -9.6]], width: 0.9, jitter: 0.25 }],
  };
}

/** The shepherd's cottage: rubble under stone slates, 7.5 x 5, its front wall at z = 1.5, a timber lean-to on its right gable. */
function rubbleCottagePlot(kit: Kit): Built {
  const CZ = -1.0, FZ = 1.5, EX = 3.75, ST = 'stone_slate~r=stone:slate';
  const house = cottage(0, CZ, { front: ['window', 'dl', 'dr'], right: ['solid'], back: ['window', 'solid'], left: ['solid'] },
    { set: 'rubble', finish: 'tile', stack: 'left', style: ST, vary: 1, lit: true });
  // the lean-to on the right gable (r -90: its outer face +X), two bays, a run end at each end
  const lean = [own(`leanto_bay_door_a#${ST}`, EX, CZ + 1.25, -90), own(`leanto_bay_a#${ST}`, EX, CZ - 1.25, -90),
    own(`leanto_end_a#${ST}`, EX, CZ + 2.5, -90), own(`leanto_end_a#${ST}`, EX, CZ - 2.5, -90)].map((p) => ({ ...p, g: house[0].g }));
  // the rubble set's wall_base point is on its footing (0.30 up, 0.05 out): stand wall_base attachments where they expect it
  const lift = (p: Prop): Prop => { const t = ((p.r ?? 0) * Math.PI) / 180; return { ...p, y: 0.48, p: [p.p[0] - Math.sin(t) * 0.21, p.p[1] - Math.cos(t) * 0.21] }; };
  const front = points(house, kit, 'wall_base', (d) => d.z > FZ - 0.1).sort(sortX);
  const back = points(house, kit, 'wall_base', (d) => d.z < CZ - 2.4).sort(sortX);
  const door = points(house, kit, 'beside_door', (d) => d.z > FZ - 0.1).sort(sortX);
  const lamp = points(house, kit, 'over_door_lamp', (d) => d.z > FZ - 0.1).sort(sortX);
  // the pen: hurdles from x -10.5 to -5.5, clear of the stack (to x -4.6), its gate on the side toward the house
  const pen = lineRun('hurdle' as any, [[-5.5, 2.5], [-10.5, 2.5], [-10.5, -2.5], [-5.5, -2.5]], { closed: true, gates: { 7: 'hurdle_gate_a' } });
  return {
    props: [
      ...house, ...lean, ...aprons(house, 'path'), ...pen,
      lift(at('bench_b', front[0])), at('lantern_wall_b', lamp[1], -0.1), { ...outFrom('dog_lying_a', door[0], 0.9, -0.3, 20), y: 0 },
      lift(at('firewood_b', back[0])), own('crate_a', EX + 1.7, CZ + 2.9, 8), own('sack_a', EX + 2.3, CZ + 3.0, -20),
      own('sheep_flock_a', -8.0, 0.2, 30), own('trough_a', -8.3, -1.6, 90), own('haystack_a', -9.0, -5.2),
      own('bush_round_b', 8.6, -4.0), own('tuft_grass_a', 6.5, 4.6), own('tuft_grass_a', -3.0, 5.2, 50), own('rock_a', 8.2, 3.6, 30),
    ],
    regions: [{ mat: 'path', line: [[1.25, FZ + 0.5], [1.6, 4.0], [2.6, 7.0]], width: 1.0, jitter: 0.3 }, { mat: 'dirt', rect: [-10.3, -2.3, -5.7, 2.3], jitter: 0.6 }],
  };
}

/** The carter's cottage: ochre cob under thatch with a catslide over a back outshot, 10 x 5 + 2.5, its front wall at z = 3. */
function catslideCottagePlot(kit: Kit): Built {
  const CZ = 0.5, FZ = 3.0, OZ = -4.5, EX = 5.0;   // centre, front wall, the outshot's back wall, end walls at +-EX
  const house = cottage(0, CZ, { front: ['window_b', 'dl', 'dr', 'blocked'], right: ['solid'], back: ['solid', 'solid', 'solid'], left: ['window_b'] },
    { set: 'cob', stack: 'right', catslide: { back: ['lowwin', 'lowdoor', 'low'] }, style: 'thatch_pink~p=ochre:plaster2', vary: 2, lit: true });
  const door = points(house, kit, 'beside_door', (d) => d.z > FZ - 0.1).sort(sortX);
  const corner = points(house, kit, 'corner_base', (d) => d.x > 0 && d.z < OZ + 0.1);
  return {
    props: [
      ...house, ...aprons(house, 'path'),
      own('climber_rose_a', 0, FZ, 180), ...door.map((d, i) => ({ ...at(i ? 'pot_plant_b' : 'pot_plant_a', d), y: 0 })),
      // the left gable: the hay cart drawn up beside it, a spare wheel against the wall
      own('cart_a', -6.6, 1.2, 90), own('cart_load_hay_a', -6.6, 1.2, 90), own('wheel_spare_a', -5.35, -1.2, 90),
      // the right gable: logs stacked behind the stack
      own('heap_logs_a', 5.75, -1.5, -90),
      // the yard: the privy down the end of it facing the back door, the sty, hens, the rain barrel off the outshot
      own('privy_a', -3.2, -8.0, 180), own('pig_pen_a', 3.4, -7.6, 0), own('chickens_a', 0.9, -6.4, 70), own('bucket_a', 1.9, -5.3, 30),
      at('downpipe_barrel_a', corner[0]),
      own('bush_round_b', -8.0, -6.0), own('tuft_grass_a', 7.4, 5.0), own('tuft_grass_a', -7.6, 6.2, 40), own('bush_round_a', 8.0, 1.0),
    ],
    regions: [
      { mat: 'path', line: [[0, FZ + 0.3], [-0.4, 5.5], [-1.2, 8.5]], width: 1.1, jitter: 0.3 },
      { mat: 'dirt', rect: [-4.6, -9.2, 4.6, OZ - 0.2], jitter: 0.6 },
      { mat: 'path', line: [[0, OZ - 0.2], [-1.6, -6.4], [-3.2, -7.0]], width: 0.9, jitter: 0.25 },
    ],
  };
}

/** The longhouse: a cob dwelling and byre, 10 x 5 in all (x -5 to 5), its front wall at z = 1. */
function longhousePlot(kit: Kit): Built {
  const CZ = -1.5, FZ = 1.0, BZ = -4.0;
  const house = longhouse(0, CZ, { style: 'thatch_pink~p=dirt:plaster2', vary: 1, lit: true });
  const byreDoor = points(house, kit, 'beside_door', (d) => d.z > FZ - 0.1).sort(sortX);
  const back = points(house, kit, 'wall_base', (d) => d.z < BZ + 0.1 && d.x > 0).sort(sortX);
  return {
    props: [
      ...house, ...aprons(house, 'path'),
      // the byre end: the cow out on the grass, its hay, a trough and a barrow by the cattle door
      own('cow_a', 8.2, 1.2, 250), own('haystack_a', 8.6, -4.6), own('trough_a', 6.4, -1.6, 90), own('cart_barrow_a', 6.6, 2.4, 160),
      { ...outFrom('bucket_a', byreDoor[1], 0.5), y: 0 },
      // the dwelling: a bench at the back door, a woodpile, a churn and kale beds at the front
      at('firewood_b', back[0]), own('field_bed_a', -3.75, 3.2), own('field_bed_b', -1.25, 3.2),
      own('bush_round_a', -7.6, 3.4), own('tuft_grass_a', 3.2, 4.8), own('tuft_grass_a', -6.4, -5.6, 60), own('tree_apple_a', -7.6, -4.4),
    ],
    regions: [{ mat: 'path', line: [[1.25, FZ + 0.4], [1.6, 4.0], [2.6, 7.4]], width: 1.0, jitter: 0.3 }, { mat: 'dirt', rect: [4.4, -6.6, 8.8, 3.6], jitter: 0.6 },
      { mat: 'path', line: [[-2.5, BZ - 0.4], [-2.2, -6.0], [-1.0, -7.4]], width: 0.9, jitter: 0.25 }],
  };
}

/** The beekeeper's cottage: an L of a rubble range (x -6.25 to 0) and a cob cross wing (x 0 to 5, z -3.75 to 5),
 *  the wing's gable and door to the lane (+Z). */
function crossWingPlot(kit: Kit): Built {
  const ST = 'thatch_pink~p=rose:plaster2', g = 'crosswing';
  const old = range({ at: [-3.125, 0], len: 6.25, span: 5, set: 'rubble', front: ['window_b', 'window'], back: ['solid', 'window'], left: ['solid'],
    ends: { right: 'into:2.5' }, stack: 'left', style: ST, vary: 2, lit: true, g });
  const wing = range({ at: [2.5, 0.625], turn: -90, len: 8.75, span: 5, front: ['gap:5', 'half'], back: ['window', 'half', 'solid'], left: ['window'], right: ['door'],
    ends: { left: 'hip' }, dormers: [], style: ST, vary: 0, lit: true, g });
  const house = [...old, ...wing];
  const garden = lineRun('lowwall', [[0, 5], [-6.25, 5], [-6.25, 2.5]], { gates: { 1: 'gate_lowwall_a' } });
  const win = points(wing, kit, 'under_window', (d) => d.x > 4.9);
  const back = points(old, kit, 'wall_base', (d) => d.z < -2.4).sort(sortX);
  const corner = points(wing, kit, 'corner_base', (d) => d.z > 4.9 && d.x > 4);
  return {
    props: [
      ...house, ...garden, ...aprons(house, 'path'), own(`porch_bench_a#${ST}`, 2.5, 5, 180),
      // the walled garden in the angle: skeps along the wall, herbs drying
      own('beehive_a', -1.2, 4.1, 10), own('beehive_a', -2.4, 4.2, -15), own('beehive_a', -5.2, 4.0, 5), own('herb_rack_a', -3.8, 3.3, 0),
      at('window_box_herbs_a', win[0]), at('downpipe_barrel_a', corner[0]),
      // behind: firewood on the old range, the privy down the yard, the hives' spare stools
      at('firewood_a', back[0]), own('privy_b', 4.8, -7.0, 180), own('beehive_b', -4.8, -5.6, 0), own('cart_barrow_a', 0.8, -5.4, 30),
      own('tree_apple_a', -8.4, -5.6), own('bush_round_b', 7.6, 2.2), own('tuft_grass_a', -8.2, 6.6), own('tuft_grass_a', 7.0, -3.0, 60),
    ],
    regions: [{ mat: 'path', line: [[2.5, 7.0], [2.6, 8.0], [3.0, 9.0]], width: 1.1, jitter: 0.25 }, { mat: 'path', line: [[-2.5, 5.6], [-2.8, 9.0]], width: 0.9, jitter: 0.25 },
      { mat: 'path', line: [[2.5, -3.9], [3.6, -5.4], [4.8, -6.1]], width: 0.9, jitter: 0.25 }],
  };
}

/** The wheelwright's cottage: tarred weatherboard under red tiles, a T (main range 7.5 x 5, its front at z = 1, a
 *  kitchen wing 5 x 6.25 behind), a lean-to workshop on the left gable. */
function boardCottagePlot(kit: Kit): Built {
  const CZ = -1.5, FZ = 1.0, BZ = -4.0, ST = 'redtile_ochre', g = 'wheelwright';
  const main = range({ at: [0, CZ], len: 7.5, span: 5, set: 'board', finish: 'tile', front: ['window', 'door'], back: ['gap:5'], left: ['solid'], right: ['window'],
    chimney: 1.25, style: ST, paint: 'tarred', vary: 0, lit: true, g });
  const wing = range({ at: [0, BZ - 3.125], turn: 90, len: 6.25, span: 5, set: 'board', finish: 'tile', front: ['window', 'solid'], back: ['door', 'solid'], right: ['window'],
    ends: { left: 'into:2.5' }, style: ST, paint: 'tarred', vary: 1, lit: true, g });
  const lean = [own(`leanto_bay_a#${ST}`, -3.75, CZ + 1.25, 90), own(`leanto_bay_a#${ST}`, -3.75, CZ - 1.25, 90),
    own(`leanto_end_a#${ST}`, -3.75, CZ + 2.5, 90), own(`leanto_end_a#${ST}`, -3.75, CZ - 2.5, 90)].map((p) => ({ ...p, g }));
  const house = [...main, ...wing];
  const base = points(main, kit, 'wall_base', (d) => d.z > FZ - 0.1);
  const lamp = points(main, kit, 'over_door_lamp', (d) => d.z > FZ - 0.1).sort(sortX);
  const corner = points(house, kit, 'corner_base', (d) => d.x > 2 && d.z < -9);
  return {
    props: [
      ...house, ...lean, ...aprons(house, 'flag'),
      at('bench_a', base[0]), at('lantern_wall_b', lamp[1], -0.1), at('downpipe_barrel_a', corner[0]),
      // the workshop: wheels against the lean-to, a cart waiting for one, timber and the sawhorse in the yard
      own('wheel_spare_a', -6.75, CZ + 2.2, 90), own('wheel_spare_b', -6.75, CZ + 1.3, 95), own('cart_a', -8.0, 3.4, 30), own('sawhorse_a', -6.8, -5.4, 80),
      own('plank_stack_a', -5.0, -7.6, 90), own('grindstone_a', -7.6, -3.6, 20), own('log_deck_a', -6.4, -9.0, 0),
      own('chickens_a', 4.6, -6.8, 200), own('bush_round_b', 7.6, 0.8), own('tuft_grass_a', 6.8, 5.8), own('tree_apple_a', 6.6, -8.4),
    ],
    regions: [{ mat: 'dirt', rect: [-9.4, -9.8, -4.0, 4.4], jitter: 0.6 }, { mat: 'path', line: [[1.25, FZ + 0.4], [1.6, 4.4], [2.2, 9.8]], width: 1.1, jitter: 0.3 }],
  };
}

export const RECIPES: Recipe[] = [
  {
    name: 'timber-house',
    title: 'A half-timbered house',
    blurb: 'Two jettied storeys of oak frame and limewash, dressed from its decoration points.',
    about: 'A two-storey house from wall bays, dressed entirely from the decoration points its pieces carry.',
    notes: [
      'house2() lays the walls: per 2.5 bay a plinth, a post frame and an infill, solid or with a window hole',
      'Holes take inserts at their own origin: windows at the sill, shutters, two door slices with their leaves',
      'Jetty joists carry the upper storey 0.45 out; roof strips run between gable ends on the wall-top plane',
      'Decoration points: window boxes at under_window, a lantern at over_door_lamp, a bench at wall_base, a downpipe at corner_base',
    ],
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
    about: 'A house whose ground bay is a shop front, with its street.',
    notes: [
      'A "shop" segment in the wall run puts shopfront_bay_a in place of plinth, frame and infill',
      'Its over_shop point takes the awning, and the sign board 0.55 above it',
      'Cobble tiles, never turned; an edge piece against the grass; flag aprons at the door slices\' origins',
    ],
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
    about: 'Three houses in a row sharing party walls, one frame in three plaster colours.',
    notes: [
      'houseRow(): each unit has its own front, back and style suffix (#oak_limewash~p=…,s=…)',
      'At each joint: a solid bay, a firewall over the roof, a ridge stack on it',
      'Only the end units get side walls and gables; the middle unit turns a cross gable to the street',
    ],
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
    about: 'Market stalls two ways: a row built from slices, and single stalls as sets.',
    notes: [
      'The row is l + mid + mid + r, each slice centred on its own 2.5 bay',
      'A single stall is a set at one origin: frame, a cloth that fits it, goods for its trade',
      'Goods sit on a trestle\'s top (0.815); a cart takes its load at its own origin',
    ],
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
    about: 'A cottage with a picket-fenced front yard, closed against the house wall.',
    notes: [
      'lineRun() walks the fence in 2.5 slots: spans, a corner at each turn, end pieces, a gate in place of one span',
      'Clockwise seen from above, so the fence\'s good side faces out',
      'Yard props stand square to the fence or wall: woodshed, coop and hens, pig pen, trough',
    ],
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
    name: 'grand-square',
    title: 'A grand square with a fountain',
    blurb: 'A basketweave square ringed by a banded border, a tiered fountain in its middle, a dais with a statue, flag aprons before a row of two-storey fronts.',
    about: 'A town\'s main square: patterned brick paving, a tiered fountain on a 3 x 3 basin, a raised dais with steps, flag aprons before the houses.',
    notes: [
      'Body tiles are ground_square_basket_*, the worn ones where feet go (before doors, round the fountain); ground_square_band_* runs inside the open edges, a band corner at each turn',
      'The fountain is two pieces at one origin: fountain_basin_octagon_a (its water is a kit.json region) and fountain_centre_tiered_a standing on its floor',
      'The dais is tiles at 0.45 edged with edge_dais_* (a parapet on top) and step_dais_* runs, step_dais_corner_a at a corner where steps meet, step_dais_cheek_* where steps stop beside a plain face',
      'apron_square_l / mid / r take each bay\'s origin on the front, like the door aprons',
    ],
    size: [27.5, 25],
    build: () => {
      const RY = 0.45;
      const units = [
        { front: ['window', 'dl', 'dr', 'window'], back: ['window', 'solid', 'window'], suf: '#oak_limewash~p=ochre:plaster2,s=pine', g: 'gs-a', vary: 0 },
        { front: ['solid', 'solid', 'window'], back: ['window', 'window', 'solid'], suf: '#stone_slate', g: 'gs-b', vary: 1, gable: true },
        { front: ['window', 'dl', 'dr', 'window'], back: ['solid', 'window', 'window'], suf: '#oak_limewash~p=bone,s=red', g: 'gs-c', vary: 2 },
      ];
      const row = houseRow(0, -10, units, { left: ['window', 'solid'], right: ['solid', 'window'] }, { storeys: 2, stacks: [0, 1] }).flat();
      const doors = row.filter((p) => /^own:door_slice_l/.test(p.m));
      const FZ = Math.max(...doors.map((p) => p.p[1]));             // the fronts' wall line
      const RF = doors[0].r ?? 0;                                     // the turn of a front piece
      const xs = cells(-12.5 + 1.25, 12.5 - 1.25), zs = cells(FZ + 1.25, FZ + 13.75);
      const onDais = (x: number, z: number) => x > 5 && x < 10 && z > FZ + 5 && z < FZ + 10;
      const worn = (x: number, z: number) => (z === FZ + 1.25 && doors.some((d) => Math.abs(d.p[0] + 0.6 - x) < 1.3)) || (Math.hypot(x, z - FZ - 7.5) < 4.6 && z > FZ + 9);
      const body = xs.flatMap((x) => zs.map((z) => (onDais(x, z) ? null : own(worn(x, z) ? 'ground_square_basket_worn_a' : 'ground_square_basket_a', x, z)))).filter((p): p is Prop => !!p);
      const dais = [6.25, 8.75].flatMap((x) => [FZ + 6.25, FZ + 8.75].map((z) => own('ground_square_paving_a', x, z, 0, RY)));
      const band = [
        ...xs.map((x, i) => own(i % 3 === 1 ? 'ground_square_band_b' : 'ground_square_band_a', x, FZ + 15, 180)),
        ...zs.map((z, i) => own(i % 4 === 2 ? 'ground_square_band_b' : 'ground_square_band_a', -12.5, z, -90)),
        ...zs.map((z) => own('ground_square_band_a', 12.5, z, 90)),
        own('ground_square_band_corner_a', 12.5, FZ + 15, -90), own('ground_square_band_corner_a', -12.5, FZ + 15, 180),
      ];
      const steps = [
        own('step_dais_a', 5, FZ + 6.25, 90), own('step_dais_b', 5, FZ + 8.75, 90),
        own('step_dais_b', 6.25, FZ + 10, 180), own('step_dais_a', 8.75, FZ + 10, 180),
        own('step_dais_corner_a', 5, FZ + 10, 180), own('step_dais_cheek_r', 5, FZ + 5, 90), own('step_dais_cheek_l', 10, FZ + 10, 180),
        own('edge_dais_a', 6.25, FZ + 5, 0), own('edge_dais_b', 8.75, FZ + 5, 0), own('edge_dais_a', 10, FZ + 6.25, -90), own('edge_dais_a', 10, FZ + 8.75, -90),
        own('edge_dais_parapet_a', 6.25, FZ + 5, 0), own('edge_dais_parapet_a', 8.75, FZ + 5, 0), own('edge_dais_parapet_a', 10, FZ + 6.25, -90), own('edge_dais_parapet_a', 10, FZ + 8.75, -90),
        own('edge_dais_corner_a', 5, FZ + 5, 0), own('edge_dais_corner_a', 10, FZ + 5, -90), own('edge_dais_corner_a', 10, FZ + 10, 180),
      ];
      const aprons_ = [own('apron_square_l', -10, FZ, RF), own('apron_square_mid_b', -7.5, FZ, RF), own('apron_square_r', -5, FZ, RF)];
      const drain = [own('ground_square_drain_l', -8.75, FZ + 13.75), own('ground_square_drain_mid_a', -6.25, FZ + 13.75), own('ground_square_drain_mid_b', -3.75, FZ + 13.75), own('ground_square_drain_r', -1.25, FZ + 13.75)];
      return {
        props: [
          ...row, ...aprons(row, 'flag').filter((a) => a.p[0] > 0), ...aprons_, ...body, ...dais, ...band, ...steps, ...drain,
          own('fountain_basin_octagon_a', 0, FZ + 7.5), own('fountain_centre_tiered_a', 0, FZ + 7.5),
          own('fountain_wall_b', -1.25, FZ, RF),
          own('statue_a', 7.5, FZ + 7.5, 180, RY),
          own('ground_square_moss_corner_a', 12.5 - 0.8, FZ + 15 - 0.8, 0), own('ground_square_moss_a', 11.25, FZ + 0.1, 0),
          own('lamppost_c', -11.2, FZ + 13.6, 45), own('lamppost_c', 11.2, FZ + 2.2, 225), own('bench_free_a', -6.2, FZ + 7.5, -90), own('bench_free_a', 3.8, FZ + 12.2, 0),
          own('pigeons_a', -2.6, FZ + 12.2, 30), own('barrel_a', -5.6, FZ + 0.7), own('cart_a', -9.5, FZ + 10.5, 70),
          ...[2.5, 5, 7.5].map((x, i) => own(i === 1 ? 'bollard_square_b' : 'bollard_square_a', x, FZ + 14.1)),
          own('bollard_square_chain_a', 3.75, FZ + 14.1), own('bollard_square_chain_a', 6.25, FZ + 14.1),
        ],
      };
    },
  },
  {
    name: 'terraced-square',
    title: 'A square on two levels',
    blurb: 'Houses on a terrace 1.20 up, a broad flight down into the square, a sunken court with steps and bollards in its middle, a horse trough fountain by the side.',
    about: 'Level changes in a square: a terrace along the houses with a broad flight down, and a sunken court in the middle.',
    notes: [
      'The terrace is a scene level at 1.20 with tiles on it, edged with edge_retain_h12_* and a parapet; the houses stand on it, 1.20 up',
      'step_terrace_h12_l + mid + r replace edge spans; turned 180 so the level is behind them, the l slice lands at +X',
      'ground_square_sunk_a is one piece on a cell centre over 3 x 3 cells with no tiles under it; it cuts the lawn over its pit',
      'fountain_trough_a sits on a grid line between two cells, its troughs along X',
    ],
    size: [27.5, 30],
    build: () => {
      const T = 1.2;
      const units = [
        { front: ['window', 'dl', 'dr', 'window'], back: ['window', 'solid', 'window'], suf: '#stone_slate', g: 'ts-a', vary: 1 },
        { front: ['window', 'dl', 'dr'], back: ['solid', 'window'], suf: '#oak_limewash~p=ochre:plaster2,s=blue', g: 'ts-b', vary: 0, gable: true },
        { front: ['window', 'window', 'dl', 'dr'], back: ['window', 'solid', 'window'], suf: '#oak_limewash~p=bone,s=pine', g: 'ts-c', vary: 2 },
      ];
      const row0 = houseRow(0, -13.75, units, { left: ['window', 'solid'], right: ['solid', 'window'] }, { storeys: 2, stacks: [0, 1] }).flat();
      const doors = row0.filter((p) => /^own:door_slice_l/.test(p.m));
      const FZ = Math.max(...doors.map((p) => p.p[1]));
      const row = row0.map((p) => ({ ...p, y: (p.y ?? 0) + T }));
      const E = FZ + 5;                                                       // the terrace's edge line
      const xs = cells(-11.25, 11.25);
      const upper = xs.flatMap((x) => [FZ + 1.25, FZ + 3.75].map((z) => own('ground_square_paving_b', x, z, 0, T)));
      const inSunk = (x: number, z: number) => Math.abs(x - 1.25) < 3.8 && Math.abs(z - (E + 8.75)) < 3.8;
      const lower = xs.flatMap((x) => cells(E + 1.25, E + 13.75).map((z) => (inSunk(x, z) ? null : own(Math.abs(x - 1.25) < 4 && z < E + 4 ? 'ground_square_basket_worn_a' : 'ground_square_basket_a', x, z)))).filter((p): p is Prop => !!p);
      const flight = new Set([-1.25, 1.25, 3.75]);
      const edge = xs.filter((x) => !flight.has(x)).flatMap((x, i) => [own(i % 3 === 2 ? 'edge_retain_h12_c' : 'edge_retain_h12_a', x, E, 180), own('edge_retain_parapet_a', x, E, 180)]);
      const band = [...xs.map((x, i) => own(i % 4 === 1 ? 'ground_square_band_b' : 'ground_square_band_a', x, E + 15, 180)),
        ...cells(E + 1.25, E + 13.75).flatMap((z) => [own('ground_square_band_a', -12.5, z, -90), own('ground_square_band_a', 12.5, z, 90)]),
        own('ground_square_band_corner_a', 12.5, E + 15, -90), own('ground_square_band_corner_a', -12.5, E + 15, 180)];
      return {
        props: [
          ...row, ...aprons(row0, 'flag').map((p) => ({ ...p, y: T })), ...upper, ...lower, ...edge, ...band,
          ...[FZ + 1.25, FZ + 3.75].flatMap((z) => [own('edge_retain_h12_a', -12.5, z, 90), own('edge_retain_h12_b', 12.5, z, -90)]),
          own('edge_retain_h12_corner_out_a', 12.5, E, -90), own('edge_retain_h12_corner_out_a', -12.5, E, 180),
          own('step_terrace_h12_l', 3.75, E, 180), own('step_terrace_h12_mid_a', 1.25, E, 180), own('step_terrace_h12_r', -1.25, E, 180),
          own('ground_square_sunk_a', 1.25, E + 8.75),
          own('fountain_trough_a', -7.5, E + 11.25), own('bollard_square_c', -10.2, E + 12.6), own('bollard_square_c', -4.8, E + 12.6),
          own('bench_free_a', -8.75, FZ + 3.4, 0, T), own('bench_free_a', 8.75, FZ + 3.4, 0, T), own('lamppost_c', 6.4, FZ + 4.2, 0, T), own('urn_planted_a', -4.2, FZ + 4.3, 0, T),
          own('ground_square_moss_corner_a', 12.5 - 0.8, E + 15 - 0.8, -90), own('lamppost_a', 9.6, E + 6.6), own('pigeons_a', 7.2, E + 10.4, 20), own('cart_a', 8.8, E + 12.4, 80),
          own('ground_square_drain_l', 6.25, E + 13.75), own('ground_square_drain_mid_b', 8.75, E + 13.75), own('ground_square_drain_r', 11.25, E + 13.75, 0),
        ],
        terrain: { at: [-12.5, FZ], rows: gridOf(10, 2, 1, []) },   // the terrace, level 1 (1.20), edged with kit pieces
      };
    },
  },
  {
    name: 'fountain-court',
    title: 'A small square with a wall fountain',
    blurb: 'A corner of two houses round a little square of fan setts, a lion-mask fountain on a blank bay, benches, a chained entry and moss in the angle.',
    about: 'A small square in the angle of two houses: fan setts in a banded border, a wall fountain on a blank bay, a chained entry.',
    notes: [
      'fountain_wall_a stands on a blank bay of a front at the bay\'s origin and turn, like a wall piece; its water is a kit.json region',
      'Body tiles are ground_square_fan_*, the worn ones before the fountain and the doors; ground_square_band_* runs along the open sides',
      'bollard_square_* stand 2.5 apart and bollard_square_chain_a hangs between them at the midpoint, turned with the line',
      'ground_square_moss_corner_a goes in the angle where nobody walks',
    ],
    size: [22.5, 20],
    build: () => {
      const back = houseRow(0, -10, [
        { front: ['window', 'dl', 'dr', 'window'], back: ['window', 'solid', 'window'], suf: '#oak_limewash~p=sage:plaster2,s=red', g: 'fc-a', vary: 0 },
        { front: ['window', 'solid', 'window'], back: ['solid', 'window', 'window'], suf: '#stone_slate', g: 'fc-b', vary: 2, gable: true },
      ], { left: ['window', 'solid'], right: ['solid', 'window'] }, { storeys: 2, stacks: [0] }).flat();
      const bd = back.filter((p) => /^own:door_slice_l/.test(p.m));
      const FZ = Math.max(...bd.map((p) => p.p[1])), RF = bd[0].r ?? 0;
      const side = placeProps(house4(0, 0, { front: ['window', 'dl', 'dr', 'window'], right: ['window', 'solid'], back: ['solid', 'window', 'window'], left: ['window', 'solid'] },
        true, { storeys: 2, chimney: -2.5, style: 'oak_limewash~p=rose:plaster2,s=blue', vary: 1 }), -10, FZ + 5, 90).map((p) => ({ ...p, g: 'fc-c' }));
      const xs = cells(-6.25, 6.25), zs = cells(FZ + 1.25, FZ + 8.75);
      const worn = (x: number, z: number) => (Math.abs(x - 3.75) < 1.3 && z < FZ + 4) || (x === -6.25 && Math.abs(z - FZ - 5) < 1.3) || (z === FZ + 1.25 && x === -3.75);
      const body = xs.flatMap((x) => zs.map((z) => own(worn(x, z) ? 'ground_square_fan_worn_a' : 'ground_square_fan_a', x, z)));
      const band = [...xs.map((x, i) => own(i === 2 ? 'ground_square_band_b' : 'ground_square_band_a', x, FZ + 10, 180)), ...zs.map((z) => own('ground_square_band_a', 7.5, z, 90)),
        own('ground_square_band_corner_a', 7.5, FZ + 10, -90)];
      const posts = [[6.9, FZ + 3.75, 'bollard_square_a'], [6.9, FZ + 6.25, 'bollard_square_b'], [6.9, FZ + 8.75, 'bollard_square_a']] as const;
      return {
        props: [
          ...back, ...side, ...aprons(back, 'flag'), ...aprons(side, 'flag'), ...body, ...band,
          own('fountain_wall_a', 3.75, FZ, RF),
          ...posts.map(([x, z, m]) => own(m, x, z, 90)), own('bollard_square_chain_a', 6.9, FZ + 5, 90), own('bollard_square_chain_a', 6.9, FZ + 7.5, 90),
          own('ground_square_moss_corner_a', -7.5, FZ, 90), own('ground_square_moss_a', -6.0, FZ + 0.05, 0),
          own('bench_free_a', 3.75, FZ + 5.2, 180), own('bench_free_a', 0.2, FZ + 4.2, 150), own('tree_tub_clipped_a', -1.2, FZ + 1.0), own('urn_planted_a', 6.4, FZ + 0.8),
          own('bucket_water_a', 2.7, FZ + 1.7), own('pigeons_a', 1.6, FZ + 7.4, 60), own('lamppost_a', 6.8, FZ + 1.6), own('cat_sitting_a', -5.6, FZ + 8.2, 120),
        ],
      };
    },
  },
  {
    name: 'well-square',
    title: 'A well in a small square',
    blurb: 'An open well on a flagged centre piece, ringed by setts, a dressed border, benches and lamps.',
    about: 'A well on a flagged centre piece, in a small square of setts.',
    notes: [
      'The well is a set at one origin: base, then frame and bucket (or a cover)',
      'The 5.0 centre piece sits on a grid point; setts round it, bands along the nearest side',
      'Border edges on every side, a border corner at each turn',
    ],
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
    about: 'A stone chapel in its walled churchyard.',
    notes: [
      'chapel(): a stone_slate house with bays swapped for the arched door and lancet walls',
      'Bellcote and cross stand on the ridge at the roof\'s apex height',
      'The churchyard wall is a low-wall run with one slot skipped for the lychgate',
    ],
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
    about: 'A footbridge on a path across a stream.',
    notes: [
      'Water is a scene region (surface -0.30); banks are edge pieces with the water on their +Z',
      'The bridge crosses a 2.5 channel along its own X, centred on it',
      'Reeds, lilies and a rock in the water, away from the bridge',
    ],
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
        water: [inland({ rect: [-1.25, -7.5, 1.25, 7.5] }, 0.35, [0, 0.4])],
      };
    },
  },
  {
    name: 'town-gate',
    title: 'A gate in the town wall',
    blurb: 'The gatehouse in a town wall run between two towers, its doors open on a cobbled road.',
    about: 'A gatehouse in a town wall run, between two towers.',
    notes: [
      'The wall is a line: 2.5 spans, end pieces, outside on the left of travel',
      'The gatehouse takes two slots (5.0); its doors are inserts at its origin',
      'Towers sit on span joints; things stand at the spans\' line_base points on the town side',
    ],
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
    blurb: 'A smith\'s house with its forge built on: a big stone hearth glowing under a pent hood, the anvil, quench trough and a horse in the shoeing frame.',
    about: 'A smith\'s house with an open forge against its gable: the hearth faces the yard where the work is done.',
    notes: [
      'house4() lays the house; forge_hood_a stands on its gable wall at the wall\'s outer face, turned like the wall (-90 for the right gable), in the house\'s style so its roof matches',
      'forge_b stands under the hood 0.3 off the gable, so its stack clears the verge and rises over the ridge',
      'The anvil 1.2 in front of the fire, the quench trough beside it; horse_a stands in shoeing_frame_a at the frame\'s origin and turn',
      'The anvil sign and a lantern at the door\'s over_door_lamp points; goods at wall_base and beside_door',
    ],
    size: [17, 14],
    build: (kit) => {
      const house = house4(-3.75, -1.25, {
        front: ['window+open', 'dl', 'dr'], right: ['solid'], back: ['window', 'solid'], left: ['window'],
      }, true, { vary: 1, chimney: -1.25, style: 'oak_limewash', lit: true });
      const lamps = points(house, kit, 'over_door_lamp').sort(sortX);
      const base = points(house, kit, 'wall_base', (d) => d.z > 0).sort(sortX);
      const door = points(house, kit, 'beside_door').sort(sortX);
      const win = points(house, kit, 'under_window', (d) => d.z > 0);
      // the right gable's outer face is x = 0; the forge yard is out from it, toward +X
      const GX = 0;
      return {
        props: [
          ...house, ...aprons(house, 'path'),
          at('wall_lantern_a', lamps[0], -0.1), { ...at('sign_trade_anvil_a', lamps[1]), y: SIGN_Y }, at('window_box_flowers_a', win[0]),
          { ...at('weapon_rack_a', base[0]), y: 0 }, { ...at('barrel_a', door[1]), y: 0 },
          own('forge_hood_a#oak_limewash', GX, -1.25, -90), own('forge_b', GX + 0.32 + 0.65, -1.45, -90),
          own('anvil_a', GX + 2.3, -1.2, 80), own('trough_quench_a', GX + 2.1, -3.05, 90), own('tool_rack_a', GX + 0.35, 1.0, -90),
          own('coal_heap_a', GX + 1.4, -4.5, 4), own('bucket_a', GX + 3.0, -2.6, 20), own('wheel_spare_a', -3.4, -4.45, 0),
          own('shoeing_frame_a', 5.6, 2.9, 90), own('horse_a', 5.6, 2.9, 90), own('cart_barrow_a', 3.4, 3.4, 200),
          own('grindstone_a', 1.2, 3.3, 30), own('barrel_small_a', 3.3, 0.9), own('crate_a', -0.7, 2.1, 12),
          own('bush_round_b', -7.4, 4.6), own('tuft_grass_a', -2.0, 5.8), own('tuft_grass_a', 7.4, -4.6, 60), own('bush_round_a', 7.2, -3.2),
        ],
        regions: [{ mat: 'dirt', rect: [0.2, -5.2, 7.2, 5.2], jitter: 0.5 }, { mat: 'path', line: [[-1.25, 1.6], [-0.8, 4.2], [0.6, 7]], width: 1.2, jitter: 0.3 }],
      };
    },
  },
  {
    name: 'lumbermill',
    title: 'A lumbermill',
    blurb: 'A sawyer\'s stone house with an open drying shed built on, the saw pit in the yard between the log deck and the stacked boards.',
    about: 'A sawyer\'s house and its yard: logs come in on the deck, go through the saw pit and dry as boards in the shed.',
    notes: [
      'house4() lays the house; two shed_open_end_a (the -X one turned 180) make a two-bay open shed off its gable, in the house\'s style',
      'Plank stacks under the shed, long axis along it; saw_pit_a out in the yard where the camera sees into it',
      'log_deck_a beside the pit\'s end, its logs the way they go through the pit',
      'The saw sign and a lantern at the door\'s over_door_lamp points; firewood at wall_base',
    ],
    size: [19, 15],
    build: (kit) => {
      const style = 'stone_slate';
      const house = house4(-4.25, -1.25, {
        front: ['window', 'dl', 'dr'], right: ['solid'], back: ['window', 'solid'], left: ['window+open'],
      }, true, { vary: 2, chimney: -1.25, style, lit: true });
      const lamps = points(house, kit, 'over_door_lamp').sort(sortX);
      const base = points(house, kit, 'wall_base', (d) => d.z > 0).sort(sortX);
      const door = points(house, kit, 'beside_door').sort(sortX);
      return {
        props: [
          ...house, ...aprons(house, 'path'),
          at('lantern_wall_b', lamps[0], -0.1), { ...at('sign_trade_saw_a', lamps[1]), y: SIGN_Y }, at('firewood_a', base[0]), { ...at('barrel_small_a', door[1]), y: 0 },
          own(`shed_open_end_a#${style}`, 0.85, -1.25, 180), own(`shed_open_end_a#${style}`, 3.35, -1.25, 0),
          own('plank_stack_a', 2.1, -1.65, 1), own('plank_stack_b', 2.0, -0.35, 179),
          own('saw_pit_a', 2.6, 3.0, 0), own('log_deck_a', 7.3, 0.6, 92), own('cart_a', 7.2, 4.9, 175),
          own('plank_stack_b', 2.4, -5.2, 3), own('sawhorse_b', -1.0, 3.6, 20), own('chopping_block_a', -7.6, 3.0, 30), own('woodshed_b', -8.5, -1.25, -90),
          own('tree_stump_cut_a', 8.4, -4.6), own('bush_round_c', -7.8, -5.4), own('tuft_grass_a', 6.6, -5.6, 30), own('tuft_grass_a', -3.0, 5.8),
        ],
        regions: [{ mat: 'dirt', rect: [-0.4, -6.2, 9.0, 6.2], jitter: 0.6 }, { mat: 'path', line: [[-3.0, 1.6], [-2.4, 4.2], [-1.2, 7.5]], width: 1.2, jitter: 0.3 }],
      };
    },
  },
  {
    name: 'mine',
    title: 'A mine entrance',
    blurb: 'A timbered adit in a rock face, its track running out past a winch to the spoil heaps, carts on the rails and the miners\' hut beside it.',
    about: 'A mine\'s mouth and its yard: the adit in its bank, the track out of it, and where the spoil goes.',
    notes: [
      'mine_adit_a faces the yard; its `track` point is where mine_track_r\'s +X end goes into the mouth',
      'The track is slices along X: mine_track_r at the mouth, mids, mine_track_l (the buffer stop) at the far end, each centred on its own 2.5',
      'Carts take a track slice\'s origin and turn; the winch faces the track, spoil heaps are tipped beside it',
      'The hut is house4(); a lantern at its door\'s over_door_lamp point',
    ],
    size: [17, 17],
    build: (kit) => {
      const adit = own('mine_adit_a', 0.5, -3.8, 180);
      const mouth = points([adit], kit, 'track')[0];
      // the track runs out of the mouth toward +Z; slices are laid with +X pointing into the mouth (turn 90)
      const z0 = mouth.z, x = mouth.x;
      const track = ['mine_track_r', 'mine_track_mid_a', 'mine_track_mid_b', 'mine_track_l'].map((m, i) => own(m, x, z0 + 1.25 + 2.5 * i, 90));
      const hut = house4(-5.75, 3.0, { front: ['dl', 'dr'], right: ['window'], back: ['solid'], left: ['window'] }, true, { vary: 1, chimney: 0, style: 'boarded_shingle', lit: true });
      const lamp = points(hut, kit, 'over_door_lamp', (d) => d.piece === 'door_slice_l');
      return {
        props: [
          adit, ...track, ...hut, ...aprons(hut, 'path'), at('lantern_wall_b', lamp[0], -0.1),
          own('mine_cart_a', x, z0 + 3.75, 90), own('mine_cart_b', x, z0 + 7.1, 90),
          own('mine_winch_a', x - 1.9, z0 + 1.6, -90), own('spoil_heap_a', x + 3.2, z0 + 5.4, 0), own('spoil_heap_b', x + 4.6, z0 + 1.6, 30),
          own('crate_a', x + 1.4, z0 + 0.7, 12), own('barrel_a', x - 1.5, z0 + 3.6), own('tool_rack_a', -3.4, 0.1, 180), own('sack_slumped_a', x + 1.3, z0 + 3.0, 50),
          own('rock_b', -5.6, -3.4, 20), own('tree_pine_scots_tall_b', 6.4, -6.2), own('bush_round_c', 7.4, 6.4), own('tuft_grass_a', -7.0, 6.6), own('fern_a', -6.6, -4.0),
        ],
        regions: [{ mat: 'dirt', rect: [x - 2.8, z0 - 0.2, x + 6.6, z0 + 10.4], jitter: 0.6 }, { mat: 'path', line: [[-5.75, 5.6], [-4.4, 7.0], [-3.6, 8.5]], width: 1.1, jitter: 0.3 }],
      };
    },
  },
  {
    name: 'tavern',
    title: 'A tavern and its beer garden',
    blurb: 'A two-storey inn with a gallery along its garden side, casks stacked under it and by the door, tables under a vine pergola in a fenced garden.',
    about: 'An inn\'s front and garden: the gallery looks over the tables, the casks wait by the door.',
    notes: [
      'house2() lays the inn; inn_gallery_a bays stand on the side wall\'s upper face (0.45 out, the jetty), turned like the wall',
      'The pergola is slices along its run: pergola_l + pergola_mid_a + pergola_r, tables set under it at the slices\' origins',
      'Cask stacks stand with their backs to the wall at wall_base; the tankard sign and a lantern at the door\'s over_door_lamp points',
      'lineRun() fences the garden against the inn, a gate in its front run',
    ],
    size: [21, 15],
    build: (kit) => {
      const style = 'oak_limewash';
      const inn = house2(-1.5, -2.5,
        { front: ['window+open', 'dl', 'dr'], right: ['window'], back: ['window', 'solid'], left: ['window'] },
        { front: ['window+open', 'window+closed'], right: ['udoor'], back: ['window', 'window'], left: ['window+open'] },
        -2.5, { vary: 1, style: `${style}~p=ochre:plaster2,s=red`, lit: true });
      const lamps = points(inn, kit, 'over_door_lamp', (d) => d.y < 3).sort(sortX);
      const base = points(inn, kit, 'wall_base', (d) => d.z > -0.5).sort(sortX);
      const win = points(inn, kit, 'under_window', (d) => d.z > -0.5 && d.y < 2);
      // the inn's right wall is x = 2.25, its upper face 0.45 out; the garden runs from there to x = 9.75
      const RX = 2.25;
      const pergola = ['pergola_l', 'pergola_mid_a', 'pergola_r'].map((m, i) => own(m, 6.8, 1.25 - 2.5 * i, 90));
      const fence = lineRun('fence', [[RX + 0.25, -5], [9.75, -5], [9.75, 2.5], [RX + 0.25, 2.5]], { gates: { 6: 'gate_fence_a' } });
      return {
        props: [
          ...inn, ...aprons(inn, 'flag'), ...fence, ...pergola,
          own(`inn_gallery_a#${style}`, RX + 0.45, -1.25, -90), own(`inn_gallery_a#${style}`, RX + 0.45, -3.75, -90),
          at('wall_lantern_a', lamps[0], -0.1), { ...at('sign_trade_tankard_a', lamps[1]), y: SIGN_Y }, at('window_box_flowers_a', win[0]),
          { ...at('cask_stack_b', base[0]), y: 0 }, own('cask_stack_a', RX + 0.45, -3.2, -90), own('barrel_a', RX + 0.5, -0.3), own('barrel_small_a', RX + 0.9, 0.1),
          own('tavern_table_a', 6.8, 0.9, 90), own('tavern_table_a', 6.9, -1.6, 94), own('tavern_table_b', 6.6, -3.9, 20), own('tavern_table_b', 8.8, 1.4, -30),
          own('parasol_table_a', 4.2, 1.2), own('dog_lying_a', 0.2, 2.2, 200), own('bush_round_a', 9.0, -4.0), own('urn_planted_a', 3.0, 1.6),
          own('lamppost_b', -5.6, 2.6, 90), own('noticeboard_a', -7.2, 0.6, 180), own('bush_round_b', -7.4, -4.6), own('tuft_grass_a', 10.4, 4.6), own('cart_barrow_a', -5.0, -5.6, 30),
        ],
        regions: [{ mat: 'path', rect: [RX + 0.3, -5.0, 9.7, 2.5], jitter: 0.4 }, { mat: 'cobble', rect: [-9.5, 2.4, 10.5, 6.5], jitter: 0.2 }],
      };
    },
  },
  {
    name: 'tithe-barn',
    title: 'A tithe barn',
    blurb: 'A long stone barn under one roof, its wagon doors open under a cross gable, slit vents, buttresses along both sides and the harvest coming in.',
    about: 'A great stone barn where a parish\'s tithe of grain was stored: wagons go in through the tall doors under the porch gable.',
    notes: [
      'house4() lays a 12.5 x 7.5 stone house; the front\'s middle two bays become wall_barn_doorway_a (5.0) with its doors, the back\'s the same, closed',
      'house4\'s cross option puts a 5.0 gable over the doorway; other bays are wall_lancet_a left open as slit vents',
      'barn_buttress_a stands on the wall\'s outer face at bay joints, turned like the wall, in the barn\'s style',
      'A loaded wagon at the doors, stooks and a rick in the yard',
    ],
    size: [20, 17],
    build: () => {
      const style = 'stone_slate';
      const cz = -1.25, F = cz + 3.75, B = cz - 3.75;
      let barn = house4(0, cz, { front: ['solid', 'solid', 'solid', 'solid'], right: ['solid', 'solid'], back: ['solid', 'solid', 'solid', 'solid'], left: ['solid', 'solid'] },
        true, { vary: 1, style, cross: 0 });
      // the doorways take two bays each, centred on x = 0 (the bays at x +-1.25 go)
      barn = barn.filter((p) => !(BAY_PIECE.test(p.m) && (Math.abs(p.p[1] - F) < 0.05 || Math.abs(p.p[1] - B) < 0.05) && Math.abs(Math.abs(p.p[0]) - 1.25) < 0.05));
      barn = swapBay(barn, 0, F, 180, [{ m: `wall_barn_doorway_a#${style}` }, { m: 'barn_doors_open_a' }]);
      barn = swapBay(barn, 0, B, 0, [{ m: `wall_barn_doorway_a#${style}` }, { m: 'barn_doors_a' }]);
      for (const x of [-3.75, 3.75]) { barn = swapBay(barn, x, F, 180, [{ m: `wall_lancet_a#${style}` }]); barn = swapBay(barn, x, B, 0, [{ m: `wall_lancet_a#${style}` }]); }
      barn = swapBay(barn, 6.25, cz + 1.25, -90, [{ m: `wall_lancet_a#${style}` }]);
      barn = swapBay(barn, -6.25, cz - 1.25, 90, [{ m: `wall_lancet_a#${style}` }]);
      const buttresses = [
        ...[-5, 5].map((x) => own(`barn_buttress_a#${style}`, x, F, 180)),
        ...[-5, -2.5, 2.5, 5].map((x) => own(`barn_buttress_a#${style}`, x, B, 0)),
      ];
      return {
        props: [
          ...barn, ...buttresses,
          own('wagon_four_b', 0.4, F + 3.2, 85), own('ox_yoke_pair_a', 0.6, F + 6.6, -5),
          own('heap_stooks_a', -5.6, F + 2.4, 20), own('heap_stooks_a', -7.6, F + 3.6, 70), own('haystack_a', 7.6, F + 2.8), own('sack_a', -2.6, F + 1.0), own('sack_slumped_a', -2.1, F + 1.3, 40),
          own('chickens_a', 3.6, F + 1.6, 30), own('cart_a', 8.0, cz - 3.0, 60), own('cart_load_hay_a', 8.0, cz - 3.0, 60),
          own('bush_round_a', -8.6, cz - 4.6), own('tuft_grass_a', 8.8, F + 5.6), own('tuft_grass_a', -8.4, F + 6.0, 40),
        ],
        regions: [{ mat: 'dirt', rect: [-3.4, F + 0.2, 3.4, F + 7.5], jitter: 0.5 }, { mat: 'dirt', rect: [-2.8, B - 3.0, 2.8, B - 0.2], jitter: 0.5 }],
      };
    },
  },
  {
    name: 'granary',
    title: 'A granary on staddle stones',
    blurb: 'A small boarded granary lifted on nine staddle stones out of the reach of rats, its steps standing free of the door.',
    about: 'A farm\'s granary, raised on staddle stones so damp and rats stay out.',
    notes: [
      'granary_staddles_a carries the floor at 1.00; the granary is a 5.0 x 5.0 house4() lifted 1.00 onto it, its plinths left out',
      'granary_steps_a stands 0.35 out from the door\'s wall face, turned like the wall',
      'Sacks and a barrow at the steps; the nearest field\'s stooks beside it',
    ],
    size: [13, 12],
    build: () => {
      const style = 'boarded_shingle', Y = 1.0;
      const body = house4(0, 0, { front: ['dl', 'dr'], right: ['window+closed'], back: ['solid'], left: ['solid'] }, true, { vary: 2, style })
        .filter((p) => !/^own:plinth_/.test(p.m)).map((p) => ({ ...p, y: (p.y ?? 0) + Y }));
      return {
        props: [
          own('granary_staddles_a', 0, 0), ...body, own('granary_steps_a', -0.625, 2.5 + 0.35, 180),
          own('sack_a', 1.2, 3.4, 20), own('sack_lying_a', 1.9, 3.0, 80), own('sack_slumped_a', 1.5, 3.9, -30), own('cart_barrow_a', -2.6, 4.2, 150),
          own('heap_stooks_a', 4.6, 2.6, 15), own('chickens_a', -3.6, 2.2, 200), own('bush_round_b', -4.8, -3.4), own('tuft_grass_a', 4.4, -3.6),
        ],
        regions: [{ mat: 'dirt', rect: [-3.6, 2.6, 3.6, 5.6], jitter: 0.5 }],
      };
    },
  },
  {
    name: 'harbour-quay',
    title: 'A quay with a jetty',
    blurb: 'A dressed quay edge with a timber jetty out over the water, a fishing boat moored alongside.',
    about: 'A quay edge with a timber jetty and boats.',
    notes: [
      'Quay edges sit on tile edges with the water on their +Z, like banks',
      'Dock spans run out along their +X, the first starting on the edge line',
      'Boats float at their origin, moored 0.2 off the dock; the crane\'s jib goes over the water',
    ],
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
    name: 'boatyard',
    title: 'A boatyard under the quay',
    blurb: 'Three slips at the foot of a tall quay, a boat cradle on the ways, a capstan on the quay and a ropewalk behind it.',
    about: 'A boatyard on the harbour mud: a slipway run laid along the foot of the tall granite quay, a cradle on one slip, the capstan that hauls it up and a covered ropewalk along the quay top.',
    notes: [
      'The quay (edge_quay_h18_mid_*) stands on its edge line with its paving on a 1.50 level behind it',
      'The slipway shares the quay\'s origin line: slipway_l + mids + slipway_r laid along it, each slip running out 7.5 over the mud',
      'Each slip\'s centre line is a seam; slipway_cradle_a goes on one at the same origin line, and the capstan stands on the quay above it',
      'The ropewalk is one bay per slice, ropewalk_l + mids + ropewalk_r, on the quay top',
    ],
    size: [17.5, 17.5],
    build: () => {
      const Q = 1.5;
      const quay = cells(-7.5, 7.5).map((x, i) => own(i % 3 === 2 ? 'edge_quay_h18_mid_b' : 'edge_quay_h18_mid_a', x, 0, 0));
      const paving = tiles(cells(-7.5, 7.5), cells(-6.25, -1.25), () => 'ground_flag_tile_a').map((p) => ({ ...p, y: Q }));
      const slip = [own('slipway_l', -3.125, 0), own('slipway_mid_a', -1.25, 0), own('slipway_mid_b', 1.25, 0), own('slipway_r', 3.125, 0)];
      const walk = [own('ropewalk_l', -5.0, -5.0, 0, Q), own('ropewalk_mid_a', -2.5, -5.0, 0, Q), own('ropewalk_mid_b', 0, -5.0, 0, Q),
                    own('ropewalk_mid_a', 2.5, -5.0, 0, Q), own('ropewalk_r', 5.0, -5.0, 0, Q)];
      return {
        props: [
          ...quay, ...paving, ...slip, ...walk,
          own('slipway_cradle_a', 0, 0), own('capstan_a', 0.4, -2.0, 0, Q), own('bollard_a', -5.6, -0.6, 0, Q),
          own('plank_stack_a', 6.4, 3.2, 80), own('sawhorse_b', 5.8, 5.4, 20), own('barrel_a', -5.4, 1.6), own('rope_coil_a', -6.4, 2.6),
        ],
        levels: [{ rect: [-8.75, -8.75, 8.75, 0], y: Q }],
        regions: [{ mat: 'dirt', rect: [-8.75, 0, 8.75, 8.75], jitter: 0.3 }],
      };
    },
  },
  {
    name: 'field-plot',
    title: 'A field with a scarecrow',
    blurb: 'Furrow tiles with crops on them, a turf margin, a rail fence with a field gate, and the harvest at the edge.',
    about: 'A field of furrow tiles with crops, fenced, with its harvest at the gate.',
    notes: [
      'Field tiles on the 2.5 grid; each crop stands on a tile at the same origin and turn',
      'Field edges along the sides, corners at the turns',
      'The fence stands on the same edge line; a field gate replaces one span',
    ],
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
    name: 'crop-sampler',
    title: 'Crops in their three stages',
    blurb: 'Barley, turnips, pumpkins, hops and flax on furrow tiles: young, growing and ripe, side by side.',
    about: 'Every newer crop at each of its three stages, one row of tiles per crop.',
    notes: [
      'Each crop piece takes its furrow tile\'s origin and turn: crop_<crop>_<stage> on field_furrow_a or _b',
      'Rows run along the tile\'s local X and continue tile to tile; hop poles stand 1.25 apart so their rows carry on too',
      'Use one stage per field or per row of cells; barley\'s ripe stage is the crop cut and set up in stooks',
    ],
    size: [10, 15],
    build: () => {
      const crops = ['barley', 'turnip', 'pumpkin', 'hops', 'flax'];
      const xs = cells(-2.5, 2.5), zs = cells(-5, 5);
      return {
        props: [
          ...tiles(xs, zs, (i, j) => ((i + j) % 3 === 1 ? 'field_furrow_b' : 'field_furrow_a')),
          ...tiles(xs, zs, (i, j) => `crop_${crops[j]}_${i + 1}`),
        ],
      };
    },
  },
  {
    name: 'smallholding',
    title: 'A smallholding',
    blurb: 'A thatched cottage with a hurdle-fenced vegetable garden, barley in stooks, hops and flax behind, and a threshing floor where the sheaves are beaten.',
    about: 'A cottager\'s holding: a kitchen garden at the door, a strip of field crops behind, and the threshing floor between.',
    notes: [
      'lineRun(\'hurdle\') fences the garden clockwise; gate_hurdle_wicket_a takes a short (1.25) slot, so each side is whole spans and one short',
      'Beds (field_bed_*) and crop tiles inside the garden; crops take their furrow tile\'s origin and turn',
      'The field is furrow tiles with field edges round it; one crop per row of cells, at one stage',
      'ground_threshing_floor_a sits on a grid point (it covers 2 x 2 cells); flail_a and the stooks at its edge',
    ],
    size: [22, 16],
    build: () => {
      const cot = house4(-5.0, -4.5, { front: ['window+open', 'dl', 'dr'], right: ['window'], back: ['window', 'solid'], left: ['window'] }, true, { vary: 2, chimney: -1.25, style: 'thatch_pink', lit: true });
      const garden = lineRun('hurdle' as any, [[-2.5, 0], [-2.5, 5], [-8.75, 5], [-8.75, 0]], { closed: true, gates: { 4: 'gate_hurdle_wicket_a', 9: 'gate_hurdle_wicket_a' }, posts: [1, 3, 6, 8] });
      // the field behind: barley (cut, in stooks) in two columns, hops, then flax in flower
      const fx = cells(1.25, 8.75), fz = cells(-5, -2.5);
      const crop = (i: number) => (i < 2 ? 'crop_barley_3' : i === 2 ? 'crop_hops_3' : 'crop_flax_2');
      const field = tiles(fx, fz, (i, j) => ((i + j) % 3 === 1 ? 'field_furrow_b' : 'field_furrow_a'));
      const crops = tiles(fx, fz, (i) => crop(i));
      const edges = [
        ...fx.map((x) => own('field_edge_a', x, -6.25, 0)), ...fx.map((x, i) => own(i % 2 ? 'field_edge_b' : 'field_edge_a', x, -1.25, 180)),
        ...fz.map((z) => own('field_edge_b', 0, z, -90)), ...fz.map((z) => own('field_edge_a', 10, z, 90)),
        ...([[0, -6.25], [10, -6.25], [10, -1.25], [0, -1.25]] as const).map(([x, z]) => own('field_edge_corner_a', x, z)),
      ];
      return {
        props: [
          ...cot, ...aprons(cot, 'path'), ...garden, ...field, ...crops, ...edges,
          own('field_bed_a', -7.3, 0.95), own('field_bed_b', -7.3, 2.35), own('field_bed_c', -7.3, 3.75),
          own('field_furrow_a', -4.0, 1.3), own('crop_turnip_3', -4.0, 1.3), own('field_furrow_b', -4.0, 3.7), own('crop_pumpkin_3', -4.0, 3.7),
          own('ground_threshing_floor_a', 3.0, 2.6), own('flail_a', 5.9, 1.4, 70), own('heap_stooks_a', 6.2, 3.8, 15), own('heap_stooks_a', 0.4, 4.6, 70),
          own('cart_a', 8.6, 2.0, 95), own('cart_load_hay_a', 8.6, 2.0, 95), own('beehive_b', -9.6, -6.0, 90), own('cart_barrow_a', -1.6, 0.8, 200),
          own('chickens_a', -0.8, -1.0, 30), own('tree_apple_a', -9.4, 6.2), own('tuft_grass_a', 9.8, 5.6), own('bush_round_a', 10.2, -0.2),
        ],
        regions: [{ mat: 'path', line: [[-3.75, -1.6], [-3.1, 0], [-1.6, 1.4], [0.6, 2.4]], width: 1.0, jitter: 0.3 }, { mat: 'path', line: [[-8.1, 5.2], [-8.0, 7.5]], width: 0.9, jitter: 0.3 }],
      };
    },
  },
  {
    name: 'campsite',
    title: 'A camp in a clearing',
    blurb: 'Tents round a cooking fire, the officers\' tent at the head, kit laid out, under tall pines.',
    about: 'Tents round a cooking fire in a clearing.',
    notes: [
      'camp_hearth_a at the centre with about 1.5 clear round it',
      'The officers\' tent at the head, its door to the fire; ridge tents round it',
      'Camp kit between them; the bread oven beside the big tent',
    ],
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
    about: 'A tower mill and what stands at its door.',
    notes: [
      'Tower, cap, sails and reefing stage all share one origin, the tower\'s bottom centre',
      'The sails turn from their rotor metadata; keep about 8 × 8 clear',
      'windmill() adds sacks and a cart at the door',
    ],
    size: [15, 15],
    build: () => ({
      props: [
        ...windmill([0, -1], 180, rng(3)).filter((p) => !/^own:(tree_)/.test(p.m)),
        own('windmill_gallery_a', 0, -1, 180), own('heap_stooks_a', -5.6, 4.6, 30), own('bush_round_c', 5.8, -5.6), own('tuft_grass_a', -6.2, -4.4),
      ],
      regions: [{ mat: 'dirt', circle: [0, -1, 3.4], jitter: 0.6 }, { mat: 'path', line: [[0, 2], [0.6, 4.5], [-0.6, 7.5]], width: 1.4, jitter: 0.3 }],
    }),
  },
  {
    name: 'hill-brook',
    title: 'A brook in the hills',
    blurb: 'A spring among tors on a rise, the brook tumbling off it into a rock pool, over stepping stones past a ruined croft, forking into bog.',
    about: 'A brook from its spring to where it leaves the map, laid from shaped water pieces that carry their own water, dressed with the outskirts.',
    notes: [
      'Each water piece is a block of whole cells carrying its water (kit.json `water`) and its mouths (`ends`); a stream mouth is 1.25 wide on a cell edge',
      'Lay the next piece so its mouth meets the last one\'s: turn it (or mirror it) until the `ends` line up',
      'On the rise (a raised level at 0.60) the brook sits at the level\'s height; stream_fall_a takes one ground_slope_a span',
      'stream_reach_c has a shallow ford in its middle cell: path_stepstones_a stands on it, turned across the flow',
    ],
    size: [25, 25],
    build: () => {
      const w = (m: string, x: number, z: number, r = 0, y = 0, s?: [number, number, number]): Prop => ({ m: `own:${m}`, p: [x, z], r, y, g: 'brook', ...(s ? { s } : {}) });
      const RISE = 0.6, up = (m: string, x: number, z: number, r = 0) => own(m, x, z, r, RISE);
      const rise = [
        w('ground_slope_a', -11.25, -5, 180), w('ground_slope_b', -8.75, -5, 180), w('ground_slope_a', -3.75, -5, 180),
        w('ground_slope_a', -2.5, -11.25, -90), w('ground_slope_b', -2.5, -8.75, -90), w('ground_slope_corner_out_a', -2.5, -5),
      ];
      const brook = [
        w('stream_source_a', -5, -10, -90, RISE), w('stream_fall_a', -6.25, -5, 180), w('stream_bend_a', -5, 2.5, -90),
        w('stream_reach_c', 1.25, 3.75), w('path_stepstones_a', 1.25, 3.75, 90), w('stream_fork_a', 8.75, 3.75), w('stream_end_a', 7.5, -2.5, 90),
        w('pond_shape_a', -8.75, 8.75), own('lily_pad_a', -9.4, 9.4, 0, 0.14), own('lily_pad_c', -7.4, 8.2, 40, 0.14), own('lily_pad_b', -10.6, 8.0, 0, 0.14),
      ];
      const wall = [own('drystone_wall_end_a', 2.5, 9.0, 0), own('drystone_wall_span_a', 3.75, 9.0), own('drystone_wall_span_b', 6.25, 9.0), own('drystone_wall_collapsed_a', 8.75, 9.0), own('drystone_wall_span_c', 11.25, 9.0)];
      return {
        props: [
          ...rise, ...brook, ...wall,
          up('rock_tor_a', -10.6, -11.2, 20), up('rock_tor_b', -9.4, -7.8, -30), up('tree_pine_scots_tall_a', -11.6, -6.2), up('tree_pine_scots_tall_b', -7.6, -12.0),
          up('tree_pine_scots_tall_c', -3.6, -11.8), up('gorse_drift_a', -8.6, -6.0), up('heather_drift_a', -12.0, -9.0), up('bracken_coastal_a', -3.4, -7.2), up('heather_b', -6.8, -7.4),
          own('cottage_ruin_a', 6.0, -9.2, 0), own('bramble_a', 1.6, -6.0), own('grass_tall_a', 10.8, -5.2), own('mushrooms_a', -1.8, -1.4),
          own('log_fallen_a', -4.2, -1.8, 20), own('rock_halfburied_a', -1.0, 1.2), own('signpost_old_a', 2.6, -1.2, 0), own('fern_a', -3.6, 0.4), own('fern_b', 0.2, 6.6),
          own('fern_c', 4.4, 1.2), own('bush_round_a', -11.2, 4.4), own('bush_round_b', -3.6, 8.4), own('bush_round_c', 11.6, -1.6), own('bush_round_a', 11.0, 11.0),
          own('tree_pine_scots_tall_b', -3.0, 11.6), own('tree_pine_scots_tall_a', 11.4, -11.6), own('tree_pine_scots_tall_c', -0.6, -8.0), own('bramble_b', -11.8, 1.6),
          own('larkspur_a', -1.4, 9.8), own('larkspur_b', -2.4, 10.6), own('haystack_a', 6.6, 11.2), own('cart_barrow_a', 4.0, 10.8, 30), own('heather_drift_b', 11.6, -4.0),
          own('grass_tall_a', 5.8, 7.4), own('tuft_grass_a', 3.4, -3.2), own('tuft_grass_a', -6.8, 5.6), own('rock_b', 3.8, -4.6, 40), own('gorse_a', -12.0, 0.0),
        ],
        regions: [{ mat: 'path', line: [[0.8, -12.5], [1.0, -6.0], [1.25, 1.6], [1.25, 6.0], [0.6, 8.0], [-0.6, 12.5]], width: 1.2, jitter: 0.3 }],
        levels: [{ rect: [-12.5, -12.5, -2.5, -5], y: RISE }],
        groundY: -0.08,
      };
    },
  },
  {
    name: 'river-gorge',
    title: 'A river over a waterfall',
    blurb: 'A river falls between boulder banks into its plunge pool, runs under an arch bridge past a mill wheel and bends away round a backwater.',
    about: 'A river laid from shaped reaches, falling over a rock edge, bridged, with a mill on its bank.',
    notes: [
      'River pieces meet at mouths 5.0 wide on a grid line; each carries its water, flow and depth',
      'The fall replaces the edge\'s spans across the river: waterfall_lip_* on the top at the upper reach\'s mouth, waterfall_sheet_* (one per 1.20 of drop), waterfall_pool_* at the foot; edge_rock_h12_* runs on either side',
      'A fall as wide as the river is l + mid + r',
      'bridge_arch_span_a crosses the 5.0 river with bridge_arch_end_a at each end, 3.75 out',
    ],
    size: [35, 32.5],
    build: () => {
      const D = 1.25;   // laid out on a grid from z -17.5, shifted to centre the plot
      const w = (m: string, x: number, z: number, r = 0, y = 0, s?: [number, number, number]): Prop => ({ m: `own:${m}`, p: [x, z + D], r, y, g: 'river', ...(s ? { s } : {}) });
      const o = (m: string, x: number, z: number, r = 0, y = 0) => own(m, x, z + D, r, y);
      const TOP = 1.2, EDGE = -7.5;
      const edge = [-16.25, -13.75, -11.25, -8.75, -6.25, -3.75, 3.75, 6.25, 8.75, 11.25, 13.75, 16.25].map((x, i) => w(`edge_rock_h12_${'abcab'[i % 5]}`, x, EDGE, 180));
      const fall = [
        w('waterfall_lip_l', 1.875, EDGE, 180, TOP), w('waterfall_lip_mid_b', 0, EDGE, 180, TOP), w('waterfall_lip_r', -1.875, EDGE, 180, TOP),
        w('waterfall_sheet_l', 1.875, EDGE, 180), w('waterfall_sheet_mid_a', 0, EDGE, 180), w('waterfall_sheet_r', -1.875, EDGE, 180),
        w('waterfall_pool_l', 1.875, EDGE, 180), w('waterfall_pool_mid_a', 0, EDGE, 180), w('waterfall_pool_r', -1.875, EDGE, 180),
      ];
      const river = [w('river_reach_b', 0, -12.5, -90, TOP), w('river_reach_a', 0, -2.5, -90), w('river_bend_a', 1.25, 8.75, -90), w('river_reach_b', 12.5, 10)];
      const bridge = [w('bridge_arch_end_a', -3.75, -0.6, 0), w('bridge_arch_span_a', 0, -0.6, 0), w('bridge_arch_end_a', 3.75, -0.6, 180)];
      const mill = [o('waterwheel_a', 3.0, -4.4, -90, 0.14), o('shed_open_bay_a', 5.4, -4.4, 90), o('millstone_a', 5.6, -2.0, 20), o('heap_sacks_a', 6.8, -5.6), o('cart_a', 7.6, -2.4, 70)];
      return {
        props: [
          ...edge, ...fall, ...river, ...bridge, ...mill,
          o('rock_outcrop_mass_b', -9.4, -12.6, 0, TOP), o('rock_tor_a', 8.6, -13.4, 30, TOP), o('tree_pine_scots_tall_a', -5.6, -10.4, 0, TOP), o('tree_pine_scots_tall_c', 5.4, -9.6, 0, TOP),
          o('tree_pine_scots_tall_b', 12.8, -10.8, 0, TOP), o('tree_pine_scots_tall_a', -14.2, -9.2, 0, TOP), o('bracken_coastal_a', -4.4, -8.6, 0, TOP), o('gorse_drift_a', 4.6, -14.0, 0, TOP),
          o('heather_drift_a', -12.6, -15.4, 0, TOP), o('bracken_coastal_b', 14.6, -14.4, 0, TOP),
          o('rock_outcrop_ledge_a', -10.6, -5.4, 10), o('fern_a', -4.4, -6.0), o('fern_b', 4.6, -6.6), o('bush_round_b', -8.6, -1.4), o('tree_pine_scots_tall_b', -13.4, 1.8),
          o('log_fallen_a', -6.6, 3.2, -30), o('mushrooms_b', -5.8, 4.2), o('bramble_a', -10.6, 6.4), o('tree_pine_scots_tall_c', -9.2, 11.6), o('bush_round_a', -2.6, 13.6),
          o('boat_landing_a', -1.6, 8.8, 120, 0.14), o('lily_pad_a', -2.4, 6.0, 0, 0.14), o('lily_pad_c', -3.4, 5.2, 50, 0.14), o('reeds_water_a', -4.0, 6.6, 0, 0.14),
          o('grass_tall_a', 9.8, 4.8), o('bush_round_c', 12.6, 3.6), o('tree_pine_scots_tall_a', 15.4, 2.6), o('heather_drift_b', 8.6, 12.4), o('tuft_grass_a', 6.6, 5.2),
          o('rock_halfburied_b', 3.6, 3.0), o('larkspur_c', 14.2, 6.2), o('fern_c', -12.4, -3.0),
        ],
        regions: [{ mat: 'path', line: [[-17.5, -0.4], [-6.0, -0.6], [-3.75, -0.6]], width: 1.6, jitter: 0.3 }, { mat: 'path', line: [[3.75, -0.6], [8.0, -0.8], [17.5, -1.6]], width: 1.6, jitter: 0.3 }],
        levels: [{ rect: [-17.5, -17.5 + D, 17.5, EDGE + D], y: TOP }],
        groundY: -0.08,
      };
    },
  },
  {
    name: 'valley-falls',
    title: 'A valley under a waterfall',
    blurb: 'A brook drops off a two-level crag into a rock pool and wanders down a valley of hills, past a cave and a cart ramp up the cliff.',
    about: 'Inland cliffs, hills and a scree fan laid with the stream pieces: the high ground a raised level, its edge shaped cliff pieces whose crests swing in and out across the edge line.',
    notes: [
      'The high ground is a raised level at 2.40; cliff pieces stand on its edge line at the lower ground, turned so their face looks out (r 180 for an edge on the level\'s south side)',
      'Cliff pieces join only at their ends, where the crest runs straight on the line: reaches are 3 cells, cave 2, ramp 4, spans 1; their `lawn_cut` cuts the level\'s lawn where a crest swings back behind the line',
      'The fall takes one cell of the edge: waterfall_lip_* on the level, two waterfall_sheet_* (one per 1.20 of drop) and waterfall_pool_* at the foot, on the mouths of the stream above and below',
      'Hills stand on any lawn or level and take its height: their foot dips under the lawn, so the lawn draws their outline',
    ],
    size: [30, 22.5],
    build: () => {
      const T = 2.4, E = -3.75, X = -1.25;   // the level's height, its edge line, the brook's line
      const w = (m: string, x: number, z: number, r = 0, y = 0): Prop => ({ m: `own:${m}`, p: [x, z], r, y, g: 'valley' });
      const edge = [
        w('cliff_rock_h24_reach_a', -11.25, E, 180), w('cliff_rock_h24_cave_a', -5.0, E, 180), w('cliff_rock_h24_ivy_a', 1.25, E, 180),
        w('cliff_rock_h24_ramp_a', 7.5, E, 180), w('cliff_rock_h24_a', 13.75, E, 180),
      ];
      const fall = [
        w('waterfall_lip_l', X + 0.625, E, 180, T), w('waterfall_lip_r', X - 0.625, E, 180, T),
        w('waterfall_sheet_l', X + 0.625, E, 180), w('waterfall_sheet_r', X - 0.625, E, 180),
        w('waterfall_sheet_l', X + 0.625, E, 180, 1.2), w('waterfall_sheet_r', X - 0.625, E, 180, 1.2),
        w('waterfall_pool_l', X + 0.625, E, 180), w('waterfall_pool_r', X - 0.625, E, 180),
      ];
      const brook = [w('stream_reach_b', X, -7.5, 90, T), w('stream_reach_a', X, 0, 90), w('stream_reach_c', X, 7.5, 90), w('path_stepstones_a', X, 7.5, 180)];
      return {
        props: [
          ...edge, ...fall, ...brook,
          w('scree_fan_b', -13.2, E, 180), w('hill_round_a', 9.0, 5.0, 20), w('hill_knoll_a', -10.5, 6.0, 0),
          own('tree_pine_scots_tall_a', -12.6, -8.0, 0, T), own('tree_pine_scots_tall_b', -8.4, -9.6, 0, T), own('tree_pine_scots_tall_c', 4.4, -9.8, 0, T),
          own('tree_birch_a', -5.6, -6.6, 0, T), own('rock_tor_b', 11.6, -8.6, 30, T), own('gorse_drift_a', 2.6, -6.2, 0, T), own('heather_drift_a', -10.6, -5.8, 0, T),
          own('tree_oak_a', -13.0, 1.2), own('tree_birch_a', 3.2, -1.2), own('tree_birch_a', 4.4, 9.8), own('tree_oak_a', -6.0, 9.6), own('tree_willow_a', 1.8, 4.4),
          own('fern_a', -3.4, -2.0), own('fern_b', 0.8, -2.2), own('bush_round_a', -8.2, 2.6), own('bramble_a', 13.2, -1.4), own('rock_halfburied_a', -6.6, -1.4),
          own('tree_oak_a', 9.6, 5.6, 0, 1.1), own('heather_drift_b', -10.0, 5.8, 0, 0.6), own('tuft_grass_a', 6.4, 0.6), own('grass_tall_a', -3.2, 4.4),
        ],
        regions: [{ mat: 'path', line: [[13.2, -1.6], [8.0, 0.4], [3.0, 5.2], [X + 1.4, 7.5]], width: 1.1, jitter: 0.3 }, { mat: 'path', line: [[X - 1.4, 7.5], [-6.0, 9.0], [-15, 10.4]], width: 1.1, jitter: 0.3 }],
        terrain: { at: [-15, -11.25], rows: gridOf(12, 3, 2, []) },   // the crag, level 2 (2.40); its edge is cliff pieces
        groundY: -0.08,
      };
    },
  },
  {
    name: 'wall-houses',
    title: 'Houses in the town wall',
    blurb: 'Houses built into the town wall, one along it and one end-on with its gable over the face, a tower built over as a dwelling, and half-gable lean-tos against a taller wall.',
    about: 'Houses that are part of the town wall: where a house stands in the wall\'s line the wall is its ground storey; a tower carries a timber room; against a wall taller than a house, lean-tos.',
    notes: [
      'wallHouse(): townwall_house_base_* take the wall\'s slots under the house; its upper storeys stand on them jettied 0.45 out over the face on struts; townwall_span_house_end_l / _r either side stop the walk short of the jetty',
      'wallHouseGable(): the same house turned, its ridge running into the town and its gable jettied out over the wall',
      'townwall_tower_room_a sits on townwall_tower_a\'s origin: a half-timbered room on its battlements under a hipped slate roof',
      'leanTo(): against townwall_tall_*, the house\'s back line just inside the masonry and one roof_pent40_* slope rising to the wall, its ends half gables',
    ],
    size: [40, 22],
    build: () => {
      const WZ = -7.5, X0 = -20;
      const T = 'townwall_span_';
      // the town wall, slots from x -20: a house along the wall (slots 2-4), a tower, a house end-on (slots 8-10), then the tall wall
      const wall = [
        ...sliceRun([X0, WZ], [10, WZ], [T + 'a', T + 'house_end_r', null, null, null, T + 'house_end_l', T + 'b', T + 'house_end_r', null, null, null, T + 'house_end_l']),
        ...sliceRun([10, WZ], [20, WZ], ['a', 'b', 'c', 'a'].map((v) => `townwall_tall_span_${v}`)),
        own('townwall_end_a', X0 - 0.45, WZ, 0), own('townwall_tall_end_a', 20.45, WZ, 0),
        own('townwall_tower_a', -5, WZ, 0), own('townwall_tower_room_a', -5, WZ, 0),
      ];
      const W1 = wallHouse([-11.25, WZ], 0, { front: ['window', 'dl', 'dr'], right: ['window', 'solid'], left: ['solid', 'window'] },
        { front: ['window+open', 'window+closed'], right: ['window', 'solid'], back: ['window', 'window+open'], left: ['solid', 'window'] },
        { base: ['b', 'door_a', 'c'], vary: 1, style: 'oak_limewash', chimney: 2.5, storeys: 3 });
      const W2 = wallHouseGable([3.75, WZ], 0, { front: ['window', 'dl', 'dr'], right: ['window', 'window'], back: ['window', 'solid'] },
        { front: ['window+open', 'window'], right: ['window', 'window+open'], back: ['window', 'solid'], left: ['window+closed', 'window'] },
        { base: ['c', 'a', 'b'], vary: 2, style: 'redtile_ochre', chimney: -1.25 });
      const L1 = leanTo([12.5, WZ + 3.0], 0, { front: ['dl', 'dr'], right: ['window'], back: ['solid'], left: ['window'] }, { vary: 0, style: 'redtile_ochre' });
      const L2 = leanTo([17.5, WZ + 3.0], 0, { front: ['dl', 'dr'], right: [], back: ['solid'], left: [] }, { vary: 2, storeys: 2, style: 'oak_limewash' });
      return {
        props: [...wall, ...W1, ...W2, ...L1, ...L2, own('barrel_a', -7.0, 1.6), own('crate_a', 14.6, 0.8, 20), own('cart_barrow_a', -16.4, 3.2, 30), own('bush_round_a', -14.0, -10.0),
          own('tuft_grass_a', 6.0, -9.6), own('lamppost_a', -3.2, 2.6), own('bush_round_b', 9.6, -10.4)],
        regions: [{ mat: 'cobble', rect: [-20, 2.5, 20, 6.5], jitter: 0.2 }, { mat: 'path', rect: [-20, -11.0, 20, -9.4], jitter: 0.35 }],
      };
    },
  },
  {
    name: 'wall-lane',
    title: 'A lane climbing under the town wall',
    blurb: 'A town on a terrace behind its wall: houses built into the wall hang out over the drop, a lane climbs a level past a pend that steps down to the street below.',
    about: 'The wall stands on its footings down a terrace edge, and two houses are built into its line, their timber storeys jettied out over the drop. Behind them a lane climbs a level, lined by houses on undercrofts over a lower street.',
    notes: [
      'The wall stands on townwall_footing_* at the lower ground; townwall_span_step_up_a climbs it a level where the lane does',
      'wallHouse(): townwall_house_base_* take the wall\'s slots under each house, at the terrace\'s level; townwall_span_house_end_* either side stop the walk short of the jetty',
      'onGround() stands the terrace-edge houses on plinth_found_* down to the lower street: undercrofts with a window or an open arch, half bays where an edge crosses a bay',
      'The pend house\'s passage holds two step_flight8_in_tall_a down to the street; its side wall is the terrace\'s edge. The house on the lower street is reached upstairs by stair_bridge_stone_a',
    ],
    size: [30, 25],
    build: () => {
      const LO = 2.4, HI = 3.6, WZ = -8.75, EDGE = 6.25, XS = 2.5;   // XS: where the lane climbs a level
      const cell = (x: number, z: number): [number, number][] => [[x - 1.25, z - 1.25], [x + 1.25, z - 1.25], [x + 1.25, z + 1.25], [x - 1.25, z + 1.25]];
      const levels: Level[] = [
        // the pend's flights cut into the west terrace, the lane's flight into the east one
        { rect: [-15, WZ, XS, EDGE], y: LO, holes: [[[-3.75, 1.25], [1.25, 1.25], [1.25, 6.25], [-3.75, 6.25]]] },
        { rect: [XS, WZ, 15, EDGE], y: HI, holes: [cell(XS + 1.25, 0)] },
      ];
      const lv = groundOf(levels), ground = (x: number, z: number) => lv(Math.min(14.9, Math.max(-14.9, x)), z);   // the terrace runs on past the plot
      // the wall: twelve slots from x -15, on footings down the terrace; it climbs a level in the slot west of XS. Two
      // houses stand in its line, the wall their ground storey, their timber storeys jettied out over the drop
      const T = 'townwall_span_';
      const west = [T + 'b', T + 'house_end_r', null, null, null, T + 'house_end_l', T + 'step_up_a'];
      const east = [T + 'c', T + 'house_end_r', null, null, null];
      const wall = [
        ...sliceRun([-15, WZ], [XS, WZ], west, LO), ...sliceRun([XS, WZ], [15, WZ], east, HI),
        ...sliceRun([-15, WZ], [XS, WZ], 'acabcab'.split('').map((v) => `townwall_footing_h24_${v}`)),
        ...sliceRun([XS, WZ], [15, WZ], 'abaca'.split('').map((v) => `townwall_footing_h36_${v}`)),
      ];
      const W1 = wallHouse([-6.25, WZ], 0, { front: ['window+open', 'dl', 'dr'], right: ['window', 'solid'], left: ['solid', 'window'] },
        { front: ['window+open', 'window+closed'], right: ['window', 'solid'], back: ['window', 'window+open'], left: ['solid', 'window'] },
        { base: ['b', 'a', 'c'], vary: 1, style: 'oak_limewash', chimney: 2.5, storeys: 3, y: LO });
      const W2 = wallHouse([11.25, WZ], 0, { front: ['dl', 'dr', 'window'], right: ['solid', 'window'], left: ['window', 'solid'] },
        { front: ['window', 'window+open'], right: ['solid', 'window'], back: ['window+closed', 'window'], left: ['window', 'solid'] },
        { base: ['c', 'a', 'b'], vary: 2, style: 'redtile_ochre', chimney: -2.5, y: HI });
      // on the terrace edge, fronts to the lane: undercrofts onto the lower street
      const under = (seq: string[]) => ({ pick: ({ rise, i }: { rise: string; i: number }) => (rise === 'h12' ? 'a' : seq[i % seq.length]) });
      const C = onGround(placeProps(house4(0, 0, { front: ['window', 'dl', 'dr'], right: ['window'], back: ['window', 'solid'], left: ['window'] }, true, { vary: 0, chimney: -1.25, lit: true }), -8.75, EDGE, 180), LO, ground, under(['window_a', 'a']));
      const D = onGround(placeProps(house4(0, 0, { front: ['window'], right: ['solid'], back: ['window'], left: ['window'] }, true, { vary: 2, storeys: 2, style: 'stone_slate' }), 6.25, EDGE, 180), HI, ground, { ...under(['arch_a']), style: 'stone_slate' });
      // a pend house over the way down: its passage runs from the lane through to the lower street, two flights
      // inside it taking the two levels; its back half stands on the lower street
      const P0 = house2(0, 0, { front: ['pend'], right: ['solid', 'window'], back: ['pend'], left: ['window', 'solid'] },
        { front: ['window+open', 'window'], right: ['window', 'solid'], back: ['window', 'window+closed'], left: ['solid', 'window'] }, 999, { vary: 1, lit: true, style: 'redtile_ochre' })
        .filter((p) => !(p.m.startsWith('core:') && (p.y ?? 0) < 1) && !p.m.startsWith('own:chimney_stone_ridge_a'))
        .concat([{ m: `core:1.70x${(STOREY.ground - 0.1).toFixed(2)}x6.90`, p: [-2.55, 0], g: 'house@0,0' }, { m: `core:1.70x${(STOREY.ground - 0.1).toFixed(2)}x6.90`, p: [2.55, 0], g: 'house@0,0' }]);
      const P = onGround(placeProps(P0, -1.25, EDGE, 180), LO, ground, { style: 'redtile_ochre' });
      const flights = [own('step_flight8_in_tall_a', -2.5, EDGE, 180), own('step_flight8_in_tall_a', 0, EDGE, 180)];
      // on the lower street, its back in the terrace's area: a door upstairs, reached by a bridge from the lane
      const E0 = house4(0, 0, { front: ['window', 'dl', 'dr'], right: ['window'], back: ['window', 'window'], left: ['solid'] }, true, { vary: 1, storeys: 2, style: 'brick_tar', chimney: 1.25, lit: true });
      const E = shift(E0.filter((p) => !(Math.abs(p.p[0] - 1.25) < 0.05 && Math.abs(p.p[1] + 2.5) < 0.05 && (p.y ?? 0) > 3 && /^own:(wall_frame|infill|hole_window|window_grid|shutters|stain_sill)/.test(p.m)))
        .concat(['wall_frame_post_u', 'infill_plaster_u__solid', 'door_upper_a', 'stair_bridge_stone_a'].map((m) => ({ m: `own:${m}#brick_tar`, p: [1.25, -2.5] as V2, r: 0, y: 3.3, g: 'house@0,0' }))), 11.25, 10);
      // the terrace's edges: south (to the lower street) and the step at XS, with the lane's flight up it
      const edge = [
        ...[0, 1.2].map((y) => own('edge_retain_h12_a', -13.75, EDGE, 180, y)),
        ...[['short', 3.125], ['b', 10], ['c', 12.5], ['short', 14.375]].flatMap(([v, x]) => [0, 1.2, 2.4].map((y) => own(`edge_retain_h12_${v}${v === 'short' ? '_a' : ''}`, x as number, EDGE, 180, y))),
        // the step at XS: the lane's flight, then the pend house's side wall is the terrace's edge (a house wall as a retaining wall)
        own('step_flight8_in_a', XS, 0, 90, LO), own('edge_retain_h12_short_a', XS, 1.875, 90, LO),
      ];
      const lane = tiles(cells(-13.75, 13.75), [0, 2.5], (i, j) => {
        const x = -13.75 + 2.5 * i;
        if (j === 0 && x === XS + 1.25) return null;                    // the flight climbs into it
        if (j === 1 && x > -4 && x < 1.5) return null;                  // the pend's flights
        return mix('cobble_tile', 'aabc', i, j);
      }).map((p) => ({ ...p, y: p.p[0] < XS ? LO : HI }));
      return {
        props: [
          ...wall, ...W1, ...W2, ...C, ...D, ...P, ...flights, ...E, ...edge, ...lane,
          own('barrel_a', -4.4, -0.6, 0, LO), own('crate_a', 6.6, -0.6, 15, HI), own('cart_barrow_a', 9.0, 2.6, 40, HI), own('lamppost_a', -5.0, 2.8, 0, LO),
          own('barrel_small_a', -5.4, 10.6), own('sack_a', 3.0, 7.6), own('crate_a', 7.2, 12.0, 30), own('bush_round_a', -13.6, -10.6), own('tuft_grass_a', 4.0, -10.2),
          own('bush_round_b', 10.4, -11.4), own('signpost_old_a', -6.0, -10.8, 0),
        ],
        regions: [{ mat: 'cobble', rect: [-15, 6.25, 15, 12.5], jitter: 0.2 }, { mat: 'path', rect: [-15, -11.4, 15, -9.6], jitter: 0.35 }],
        levels,
      };
    },
  },
  {
    name: 'hillside-terrace',
    title: 'A terrace stepping down to a stream',
    blurb: 'A row of houses stepping down a hillside a level at a time, its lane climbing beside them in flights, gardens falling to a brook.',
    about: 'A terrace on a hillside: each house a level (1.20) below the last, standing on foundations where the ground falls away, down to a stream.',
    notes: [
      'The hillside is raised levels in bands, each 1.20 above the next; their edges are edge_retain_h12_* runs, and step_flight8_in_a takes the lane up each one',
      'Each house is house4() lifted onto its band with onGround(): the downhill side wall and corners stand on plinth_found_h12_* down to the next band',
      'Neighbours touch at the band edge, each with its own corners, so the row reads as houses of different heights; the lower roof\'s gable dies into the higher house\'s wall',
      'splitLevel() makes one house of two blocks a level apart: the same joint, one building, its ridge stepping',
    ],
    size: [30, 25],
    build: () => {
      const levels: Level[] = [{ rect: [-15, -12.5, 2.5, 12.5], y: 1.2 }, { rect: [-15, -12.5, -2.5, 12.5], y: 2.4 }, { rect: [-15, -12.5, -7.5, 12.5], y: 3.6 }];
      const lv = groundOf(levels), ground = (x: number, z: number) => lv(Math.max(x, -14.9), z);   // the hill carries on past the plot's west edge
      const ZC = -2.5;   // the row's ridge line; fronts face +Z onto the lane at z 0
      const unit = (x: number, y: number, walls: Parameters<typeof house4>[2], o: Parameters<typeof house4>[4] & { style?: string } = {}) =>
        onGround(shift(house4(0, 0, walls, true, { lit: true, ...o }), x, ZC), y, ground, { style: o.style });
      const row = [
        ...unit(-11.25, 3.6, { front: ['window+open', 'dl', 'dr'], right: ['solid'], back: ['window', 'solid'], left: ['window'] }, { vary: 0, chimney: -1.25 }),
        // a split-level house across the next edge: its high block on the 2.40 band, its low one a level down
        ...splitLevel([-2.5, ZC], 0, 2.4, ground,
          { walls: { front: ['dl', 'dr'], right: ['solid'], back: ['window'], left: ['solid'] }, opt: { vary: 1, storeys: 2, style: 'redtile_ochre' } },
          { walls: { front: ['window+open'], right: ['solid'], back: ['window'], left: ['solid'] }, opt: { vary: 2, chimney: 0, style: 'redtile_ochre' } }, -1.2),
        ...unit(5, 0, { front: ['dl', 'dr'], right: ['window'], back: ['window'], left: ['solid'] }, { vary: 0, storeys: 2, style: 'boarded_shingle' }),
      ];
      // the band edges: a retaining run along each, a flight where the lane crosses, facing downhill (+X)
      const edges = [-7.5, -2.5, 2.5].flatMap((x, k) => {
        const y = 2.4 - 1.2 * k;
        return [1.25, 3.75, 6.25, 8.75, 11.25, -6.25, -8.75, -11.25].map((z) => (z === 1.25 ? own('step_flight8_in_a', x, z, -90, y) : own(`edge_retain_h12_${'abc'[(((k + Math.round(z)) % 3) + 3) % 3]}`, x, z, -90, y)));
      });
      // the lane's setts on each band; the cell above each flight takes none (the flight climbs into it)
      const lane = [-13.75, -11.25, -6.25, -1.25].map((x, i) => own(`cobble_tile_${'abac'[i]}`, x, 1.25, 0, ground(x, 1.25)));
      const brook = [own('stream_reach_b', 11.25, -8.75, 90), own('stream_reach_c', 11.25, -1.25, 90), own('path_stepstones_a', 11.25, -1.25, 0), own('stream_reach_a', 11.25, 6.25, 90)];
      const lvl = (x: number, z: number) => ground(x, z);
      const on = (m: string, x: number, z: number, r = 0) => own(m, x, z, r, lvl(x, z));
      return {
        props: [
          ...row, ...edges, ...lane, ...brook,
          on('fence_span_a', -13.75, 5.0), on('fence_span_b', -11.25, 5.0), on('fence_span_a', -8.75, 5.0), on('fence_span_c', -6.25, 5.0), on('fence_span_a', -3.75, 5.0), on('fence_span_b', -1.25, 5.0),
          on('bush_round_a', -12.6, 8.4), on('tree_oak_a', -9.6, 9.6), on('heap_logs_a', -5.6, 7.6), on('bush_round_b', -0.6, 9.8), on('barrel_a', -9.4, 1.0),
          on('crate_a', -4.2, 1.2, 20), on('cart_barrow_a', 4.4, 2.2, 30), on('tree_willow_a', 8.6, 9.2), on('grass_tall_a', 9.4, 3.6), on('tree_birch_a', 7.6, -10.4),
          on('bush_round_c', -13.4, -9.4), on('tree_oak_a', -3.4, -9.8), on('tuft_grass_a', 2.2, -7.6), on('heap_hay_a', 4.6, -7.2),
        ],
        regions: [{ mat: 'cobble', rect: [2.5, 0.0, 15, 2.5], jitter: 0.2 }],
        levels,
        groundY: -0.08,
      };
    },
  },
  {
    name: 'stepped-lane',
    title: 'A stepped lane down a steep slope',
    blurb: 'A lane of steps down a steep hillside, houses stepping down on either side with their roofs overlapping, an arch over the stair, and houses hanging out over the drop on long struts.',
    about: 'A steep street of steps: every band of houses a level below the last, the roofs along the lane stepping down one over the next, the outer row hanging over the hillside on timber struts.',
    notes: [
      'Five bands a level (1.20) apart; step_flight8_in_a takes the lane down each edge, the lawn cut where a flight climbs into its cell (a level\'s holes)',
      'onGround() stands each house on its band, the downhill side on plinth_found_h12_*; splitLevel() makes one house of two blocks a band apart',
      'The east row hangs 1.25 past its terrace\'s edge: onGround(..., { overhang: [1, 0] }) puts those walls on plinth_overhang_* (joists, planks and long struts down to the retaining wall)',
      'gate_arch_lane_a spans the stair between the house walls',
    ],
    size: [25, 25],
    build: () => {
      const Y = [4.8, 3.6, 2.4, 1.2, 0];          // the bands, north to south, each 5.0 deep from z -12.5
      const band = (z: number) => Math.min(4, Math.max(0, Math.floor((z + 12.5) / 5)));
      const EDGE = 6.25;                            // the east terrace's edge; the hillside below it lies at 0
      const holes: [number, number][][] = [-8.75, -3.75, 1.25, 6.25].map((z) => [[-2.5, z - 1.25], [2.5, z - 1.25], [2.5, z + 1.25], [-2.5, z + 1.25]]);
      const levels: Level[] = Y.slice(0, 4).map((y, i) => ({ rect: [-12.5, -12.5, EDGE, -12.5 + 5 * (i + 1)] as [number, number, number, number], y, holes: holes.filter((h) => band(h[0][1] + 1.25) <= i) }));
      const ground = (x: number, z: number) => (x > EDGE + 1e-6 ? 0 : Y[band(Math.min(12.49, Math.max(-12.49, z)))]);
      const west = (zc: number, walls: Parameters<typeof house4>[2], o: Parameters<typeof house4>[4]) => onGround(placeProps(house4(0, 0, walls, true, { lit: true, ...o }), -5, zc, 90), Y[band(zc)], ground, { style: o?.style });
      const east = (zc: number, walls: Parameters<typeof house4>[2], o: Parameters<typeof house4>[4], hang = true) =>
        onGround(placeProps(house4(0, 0, walls, true, { lit: true, ...o }), 5, zc, -90), Y[band(zc)], ground, { style: o?.style, ...(hang ? { overhang: [1, 0] as V2 } : {}) });
      const one = { front: ['dl', 'dr'], right: ['window'], back: ['window'], left: ['window'] };
      const houses = [
        ...west(-10, { ...one, left: ['solid'] }, { vary: 0, storeys: 2, style: 'oak_limewash' }),
        ...splitLevel([-5, -2.5], 90, Y[2], ground,
          { walls: { front: ['window+open'], right: ['solid'], back: ['window'], left: ['window'] }, opt: { vary: 1, style: 'redtile_ochre', chimney: 0 } },
          { walls: { front: ['dl', 'dr'], right: ['window'], back: ['solid'], left: ['solid'] }, opt: { vary: 2, storeys: 2, style: 'redtile_ochre' } }),
        ...west(5, one, { vary: 2, style: 'thatch_pink', chimney: 1.25 }),
        ...west(10, { ...one, right: ['solid'] }, { vary: 1, storeys: 2, style: 'brick_tar' }),
        ...east(-10, one, { vary: 1, storeys: 2, style: 'boarded_shingle' }),
        ...east(-5, { ...one, front: ['window+closed'] }, { vary: 0, chimney: -1.25, style: 'oak_limewash' }),
        ...east(0, one, { vary: 2, storeys: 2, style: 'stone_slate' }),
        ...east(5, { ...one, right: ['solid'] }, { vary: 1, style: 'redtile_ochre', chimney: 1.25 }, false),
        ...east(10, one, { vary: 0, storeys: 2, style: 'oak_limewash' }, false),
      ];
      const flights = [-7.5, -2.5, 2.5, 7.5].flatMap((z) => [-1.25, 1.25].map((x) => own('step_flight8_in_a', x, z, 180, Y[band(z + 0.1)])));
      const lane = [-11.25, -6.25, -1.25, 3.75, 8.75, 11.25].flatMap((z, i) => [-1.25, 1.25].map((x, j) => own(`cobble_tile_${'abca'[(i + j) % 4]}`, x, z, 0, Y[band(z)])));
      // the east terrace's edge, its height the band's; the west yards' edges between the bands
      const retain = [-11.25, -8.75, -6.25, -3.75, -1.25, 1.25].flatMap((z, k) => Array.from({ length: Math.round(Y[band(z)] / 1.2) }, (_, j) => own(`edge_retain_h12_${'abc'[(k + j) % 3]}`, EDGE, z, -90, j * 1.2)));
      const yards = [-7.5, -2.5, 2.5, 7.5].flatMap((z, k) => [-11.25, -8.75].map((x, j) => own(`edge_retain_h12_${'cab'[(k + j) % 3]}`, x, z, 180, Y[band(z + 0.1)])));
      const on = (m: string, x: number, z: number, r = 0) => own(m, x, z, r, ground(x, z));
      return {
        props: [
          ...houses, ...flights, ...lane, ...retain, ...yards,
          own('gate_arch_lane_a', 0, -5.0, 0, Y[1]), own('lamppost_a', -2.0, 4.6, 0, Y[3]), own('barrel_a', 2.0, -0.6, 0, Y[2]), own('cart_barrow_a', -1.6, 9.6, 200, Y[4]),
          on('tree_oak_a', 10.4, -8.6), on('bush_round_a', 9.4, -3.0), on('tree_birch_a', 11.2, 1.4), on('heap_logs_a', 9.6, 6.4), on('bush_round_c', 11.4, 10.4),
          on('bush_round_b', -10.8, -10.4), on('barrel_a', -9.8, -4.8), on('fence_span_a', -10.0, 6.2, 90), on('tree_apple_a', -10.2, 9.4), on('crate_a', 0.6, 9.8, 20),
        ],
        regions: [{ mat: 'path', line: [[8.0, -12.5], [9.0, -4.0], [8.6, 4.0], [9.6, 12.5]], width: 1.0, jitter: 0.3 }],
        levels,
      };
    },
  },
  {
    name: 'hillside-street',
    title: 'A hillside street on four levels',
    blurb: 'A lower street, a terrace of houses under a 2.40 wall, a cart ramp up a cliff, an upper street and a top level, on a level grid.',
    about: 'A hillside town on four levels of the cell grid: the ground is a terrain grid, the rig draws its plain masonry drops and foundations, and kit pieces make the stairs, the ramp and the earth bank.',
    notes: [
      'The ground is a terrain grid (rig/src/terrain.ts): one character per 2.5 cell, level n at n x 1.20; the rig lays a lawn per run of cells on a level and paints the scene\'s regions on it',
      'faces says what each drop is: w the rig\'s masonry with a coping (the 2.40 wall, the stair\'s cheeks, the foundation under the brink house), - a kit piece on that edge (the terrace stair, the ramp, the earth slope), x a stair cell with no lawn',
      'Multi-cell edge pieces sit on the grid: the 4-cell ramp\'s origin is on a cell line, the 3-cell slopes\' on a cell centre; step_flight8_in_a claims the cell it climbs into (x)',
      'Every brink over 1.20 that people walk beside has a parapet (edge_retain_parapet_a at the foot of its top level); haze sets the lower levels back',
    ],
    size: [30, 30],
    build: () => {
      const L = (n: number) => n * LEVEL_STEP;
      const E1 = -7.5, E2 = 0, E3 = 7.5;   // edge lines: 0 -> 1.20, 1.20 -> 3.60, 3.60 -> 4.80
      const terrain: Terrain = {
        at: [-15, -15],
        rows: gridOf(12, 12, 0, [{ cells: [0, 3, 12, 6], level: 1 }, { cells: [0, 6, 12, 9], level: 3 }, { cells: [0, 9, 12, 12], level: 4 }]),
        faces: [
          '............',
          '............',
          '............',
          'wwwww---wwww', // the 1.20 wall; the broad stair at x -2.5..5; the brink house x 5..12.5 stands on it
          'wwwwwwwwwwww',
          'wwwwwwwwwwww',
          'www----wwwww', // the 2.40 wall; the cart ramp x -7.5..2.5
          'wwwwwwwwwwww',
          'wwwwwwwwwwww',
          '------wwxwww', // the earth slope x -15..0; a wall, and the stair cell at x 5..7.5
          'wwwwwwwwwwww',
          'wwwwwwwwwwww',
        ],
        rim: 's', haze: 0.025,
      };
      const xs = cells(-13.75, 13.75);
      const edge: Prop[] = [
        own('step_terrace_h12_l', -1.25, E1), own('step_terrace_h12_mid_a', 1.25, E1), own('step_terrace_h12_r', 3.75, E1),
        own('cliff_rock_h24_ramp_a', -2.5, E2, 0, L(1)),
        own('hill_slope_h12_reach_a', -11.25, E3, 0, L(3)), own('hill_slope_h12_reach_b', -3.75, E3, 0, L(3)),
        own('step_flight8_in_a', 6.25, E3, 0, L(3)),
        // parapets on the 2.40 brink, where the upper street runs along it
        ...xs.filter((x) => x < -7.5 || x > 2.5).map((x) => own('edge_retain_parapet_a', x, E2, 0, L(2))),
      ];
      const down = (x: number, z: number, y: number, walls: Parameters<typeof house4>[2], o: Parameters<typeof house4>[4], g: string): Prop[] =>
        placeProps(house4(0, 0, walls, true, { lit: true, ...o }), x, z, 180).map((p) => ({ ...p, y: (p.y ?? 0) + y, g }));
      const houses = [
        // under the 2.40 wall, its back to it; on the brink of the 1.20 wall, standing on it (its foundation is the wall)
        ...down(-11.25, -2.5, L(1), { front: ['window', 'dl', 'dr'], right: ['window'], back: ['solid', 'solid'], left: ['solid'] }, { vary: 0, chimney: -1.25, style: 'stone_slate' }, 'hs-a'),
        ...down(8.75, -5, L(1), { front: ['dl', 'dr', 'window'], right: ['window'], back: ['solid', 'window'], left: ['window'] }, { vary: 1, storeys: 2, style: 'oak_limewash' }, 'hs-b'),
        ...down(10, 5, L(3), { front: ['window', 'dl', 'dr'], right: ['window'], back: ['window', 'solid'], left: ['solid'] }, { vary: 2, chimney: 1.25, style: 'redtile_ochre' }, 'hs-c'),
        ...down(-10, 11.25, L(4), { front: ['window', 'dl', 'dr'], right: ['window'], back: ['window', 'solid'], left: ['window'] }, { vary: 1, storeys: 2, style: 'stone_slate' }, 'hs-d'),
      ];
      const life = [
        own('cart_a', 9.0, -12.0, 80), own('barrel_a', -6.0, -8.6), own('crate_a', -5.2, -8.9, 20), own('well_base_a', -9.5, -12.0), own('well_frame_a', -9.5, -12.0),
        own('lamppost_a', 6.2, -12.6), own('bench_free_a', -11.0, -6.6, 0, L(1)), own('barrel_a', 4.6, -5.6, 0, L(1)),
        own('tree_oak_a', 4.0, 12.0, 0, L(4)), own('tree_birch_a', 12.4, 12.6, 0, L(4)), own('bush_round_a', -2.6, 10.0, 0, L(4)),
        own('bush_round_b', -6.0, 3.6, 0, L(3)), own('crate_a', 4.4, 1.6, 30, L(3)), own('pot_plant_b', 3.4, 1.2, 0, L(3)), own('lamppost_a', -9.0, 1.0, 0, L(3)),
        own('tree_birch_a', -13.6, -13.4), own('tuft_grass_a', 0.4, 9.0, 0, L(4)),
      ];
      return {
        props: [...edge, ...houses, ...life],
        regions: [
          { mat: 'cobble', rect: [-15, -12.5, 15, -7.8], jitter: 0.2 },
          { mat: 'path', rect: [-15, -7.2, 5, -5.2], jitter: 0.3 },
          { mat: 'cobble', rect: [-15, 0.3, 15, 2.8], jitter: 0.2 },
          { mat: 'path', line: [[6.25, 10.2], [5.6, 12], [3, 14.5]], width: 1.2, jitter: 0.3 },
        ],
        terrain,
      };
    },
  },
  {
    name: 'level-edges',
    title: 'Where level edges meet',
    blurb: 'A slope that turns to rock, a cliff that stops against a wall, a cart ramp along the wall, and a flight climbing two levels on plinths.',
    about: 'The joints a level grid needs: a cliff giving way to a slope, a cliff stopping against masonry, a ramp along a wall, and a flight along a 2.40 wall on plinths and landings.',
    notes: [
      'cliff_*_h12_slope_end_a joins a cliff at its -X end and hill_slope_h12_* at its +X end; mirrored (s x -1) here, for the slope on its -X side',
      'cliff_*_wall_end_a is a cliff\'s last cell: its pier at the +X end, flush with the edge line, and the masonry runs on from it (here the rig\'s drawn wall, faces w)',
      'path_ramp_along_h12_l stands a full cell out in front of the wall on three cells, its origin on the middle cell\'s centre; it climbs toward +X (_r toward -X)',
      'Flights along a wall climb more than a level on step_flight8_along_plinth_a: flight, landing, plinth + flight, two landings',
    ],
    size: [30, 20],
    build: () => {
      const L = (n: number) => n * LEVEL_STEP;
      const E1 = -5, E2 = 2.5;
      const terrain: Terrain = {
        at: [-15, -10],
        rows: gridOf(12, 8, 0, [{ cells: [0, 2, 12, 5], level: 1 }, { cells: [0, 5, 12, 8], level: 3 }]),
        faces: ['............', '............', '------wwwwww', '............', '............', '----wwwwwwww', 'wwwwwwwwwwww', 'wwwwwwwwwwww'],
        rim: 's', haze: 0.025,
      };
      const mirror = (p: Prop): Prop => ({ ...p, s: [-1, 1, 1] });
      const props: Prop[] = [
        // 0 -> 1.20: slope, the slope turning to rock, rock, the rock stopping at a pier; then the rig's wall and a ramp along it
        own('hill_slope_h12_reach_a', -11.25, E1), mirror(own('cliff_rock_h12_slope_end_a', -6.25, E1)), own('cliff_rock_h12_a', -3.75, E1), own('cliff_rock_h12_wall_end_a', -1.25, E1),
        own('path_ramp_along_h12_l', 6.25, E1),
        // 1.20 -> 3.60: a rock cliff stopping at a pier; the rig's wall, and a flight along it up two levels
        own('cliff_rock_h24_reach_a', -11.25, E2, 0, L(1)), own('cliff_rock_h24_wall_end_a', -6.25, E2, 0, L(1)),
        own('step_flight8_along_l', -3.75, E2, 0, L(1)), own('step_landing_a', -1.25, E2 - 1.25, 0, L(1)),
        own('step_flight8_along_plinth_a', 1.25, E2, 0, L(1)), own('step_flight8_along_l', 1.25, E2, 0, L(2)),
        own('step_landing_a', 3.75, E2 - 1.25, 0, L(1)), own('step_landing_a', 3.75, E2 - 1.25, 0, L(2)),
        ...cells(6.25, 13.75).map((x) => own('edge_retain_parapet_a', x, E2, 0, L(2))),
        // life
        own('cart_barrow_a', 1.2, E1 - 2.0, 60), own('barrel_a', 9.8, -3.6, 0, L(1)), own('lamppost_a', 4.8, 0.2, 0, L(1)),
        own('tree_oak_a', -11.0, 6.6, 0, L(3)), own('bush_round_a', -2.0, 5.0, 0, L(3)), own('tree_birch_a', 11.4, 7.2, 0, L(3)),
        own('crate_a', 8.0, 4.4, 20, L(3)), own('tuft_grass_a', -13.6, -7.6), own('bush_round_b', -12.0, -1.6, 0, L(1)),
      ];
      return {
        props,
        regions: [
          { mat: 'path', rect: [-15, -9.0, 15, -7.6], jitter: 0.3 },
          { mat: 'path', line: [[-6.5, -2.6], [2.0, -1.8], [11.0, -1.6], [15, -1.6]], width: 1.4, jitter: 0.3 },
          { mat: 'cobble', rect: [-5, 3.2, 15, 5.4], jitter: 0.2 },
        ],
        terrain,
      };
    },
  },
  {
    name: 'castle',
    title: 'A castle yard',
    blurb: 'A walled castle yard: curtain and drum towers, hoardings, a barbican at the gate, barracks, stables and siege engines.',
    about: 'A curtain wall with drum towers, a gatehouse and barbican, and the yard buildings and engines of a garrison.',
    notes: [
      'The curtain is townwall_curtain_* slices on the town wall\'s section, so gate_townwall_a, the towers and the corners fit it; hoardings are slices laid on the same origins',
      'The portcullis is an insert at the gate\'s origin; the barbican stands on the same origin, out in front',
      'Barracks and stable are house4() in stone with slate, dressed with shields, a hoist and stable doors at their decoration points; torches at the gates and doors',
    ],
    size: [36, 36],
    build: (kit) => {
      const C = 'townwall_curtain_';
      const X = 15, Z = 12.5;
      // the curtain, clockwise from above so its outside faces out; slots under the gatehouse and towers left empty
      const wall = [
        ...sliceRun([-X, -Z], [X, -Z], [C + 'l', C + 'mid_slit', C + 'key_a', C + 'mid_b', C + 'r', null, null, C + 'l', C + 'mid_a', C + 'mid_slit', C + 'mid_a', C + 'r']),
        ...sliceRun([X, -Z], [X, Z], [C + 'l', C + 'mid_a', C + 'r', null, null, C + 'l', C + 'mid_b', C + 'mid_slit', C + 'mid_a', C + 'r']),
        ...sliceRun([X, Z], [-X, Z], [C + 'l', C + 'mid_a', C + 'mid_slit', C + 'mid_b', C + 'mid_a', C + 'mid_slit', C + 'mid_a', C + 'mid_b', C + 'mid_a', C + 'mid_slit', C + 'mid_a', C + 'r']),
        ...sliceRun([-X, Z], [-X, -Z], [C + 'l', C + 'mid_slit', C + 'mid_a', C + 'mid_b', C + 'r', null, null, C + 'l', C + 'mid_a', C + 'r']),
      ];
      const H = 'townwall_hoarding_';
      const hoard = [
        ...sliceRun([-X, -Z], [X, -Z], [null, null, null, null, null, null, null, H + 'l', H + 'mid_a', H + 'mid_b', H + 'r', null]),
        ...sliceRun([-X, Z], [-X, -Z], [null, H + 'l', H + 'mid_b', H + 'r', null, null, null, null, null, null]),
      ];
      const towers = [
        own('townwall_tower_corner_round_a', X, -Z, 0), own('townwall_tower_corner_round_cone_a', X, -Z, 0),
        own('townwall_tower_corner_round_a', X, Z, -90), own('townwall_tower_corner_round_cone_a', X, Z, -90),
        own('townwall_tower_corner_round_a', -X, Z, 180), own('townwall_tower_corner_round_cone_a', -X, Z, 180),
        own('townwall_tower_corner_round_a', -X, -Z, 90), own('townwall_tower_corner_round_cone_a', -X, -Z, 90),
        own('townwall_tower_round_a', X, -2.5, -90), own('ballista_a', X - 0.4, -2.5, -90, 7.6),
        own('townwall_tower_a', -X, -2.5, 90), own('townwall_tower_spike_a', -X, -2.5, 90),
      ];
      const gate = [own('gate_townwall_a', 0, -Z, 0), own('gate_townwall_portcullis_up_a', 0, -Z, 0), own('gate_townwall_doors_open_a', 0, -Z, 0), own('gate_barbican_a', 0, -Z, 0)];
      // the barracks: a stone range along the west wall, its front to the yard (+X)
      const barracks = placeProps(house4(0, 0, { front: ['window', 'dl', 'dr'], right: ['window'], back: ['solid', 'window'], left: ['window'] }, true, { style: 'stone_slate', vary: 1, chimney: -1.25 }), -10.7, 5.25, 90);
      const bFront = (d: DecorPoint) => d.fx > 0.5;
      const bLamp = points(barracks, kit, 'over_door_lamp', bFront);
      const bEave = points(barracks, kit, 'under_eave', bFront);
      // the stable: a stone range along the south wall with a lean-to of stalls on its front
      const stable0 = house4(0, 0, { front: ['solid', 'solid'], right: ['solid'], back: ['window', 'solid'], left: ['window'] }, true, { style: 'stone_slate', vary: 2 });
      const stalls: Prop[] = [];
      for (const x of [-1.25, 1.25]) stalls.push({ m: 'own:leanto_bay_door_a#stone_slate', p: [x, 2.5], r: 180 }, { m: 'own:stable_door_a', p: [x, 2.5 + 2.40], r: 180 });
      for (const x of [-2.5, 2.5]) stalls.push({ m: 'own:leanto_end_a#stone_slate', p: [x, 2.5], r: 180 });
      const stable = placeProps([...stable0, ...stalls], 8.0, -8.1, 0);
      const apex = points(stable, kit, 'gable_apex').sort((p, q) => q.x - p.x);
      const lamp = (x: number, z: number, y: number, r: number, k = 'a'): Prop => ({ m: `own:torch_sconce_${k}`, p: [x, z], y, r });
      return {
        // the castle spans z -21 (the barbican's mouth) to 13 (the back wall): moved 4 toward +Z to centre it on the plot
        props: shift([
          ...wall, ...hoard, ...towers, ...gate, ...barracks, ...stable,
          ...bEave.slice(0, 1).map((d) => at('shields_wall_a', d, -0.55)), ...bLamp.map((d) => at('torch_sconce_a', d, -0.1)),
          ...apex.slice(0, 1).map((d) => at('hoist_hayloft_a', d, -1.3)),
          // torches either side of the gate passage on the town side and at the barbican's mouth
          lamp(-1.9, -Z + 2.12, 2.4, 180), lamp(1.9, -Z + 2.12, 2.4, 180), lamp(-1.75, -Z - 7.71, 2.3, 0, 'b'), lamp(1.75, -Z - 7.71, 2.3, 0, 'b'),
          own('guardbox_a', -3.4, -Z + 3.0, 0), own('guardbox_b', 3.9, -Z - 9.6, 0), own('guardbox_b', -3.9, -Z - 9.6, 0),
          own('statue_knight_a', 0.0, 2.0, 0), own('trebuchet_a', -7.0, -4.2, 20), own('shot_stack_a', -3.6, -6.6, 20),
          own('pike_rack_a', -7.6, 3.6, 90), own('weapon_rack_a', -7.7, 7.6, 90), own('armour_stand_a', -7.4, 0.9, 90), own('training_dummy_a', -4.6, 9.8, 200),
          own('horse_a', 6.6, -1.8, 0), own('trough_horse_a', 10.6, -2.4, 0), own('heap_hay_a', 12.0, -4.0, 30), own('cart_a', 10.0, 1.6, 120),
          own('barrel_a', 6.3, 9.6), own('crate_a', 7.2, 10.2, 12), own('well_base_a', 8.6, 5.4), own('well_frame_a', 8.6, 5.4),
          own('brazier_a', 2.6, -8.6), own('flagpole_a', -12.0, -8.0),
        ], 0, 4),
        regions: [
          { mat: 'dirt', rect: [-13.2, -6.8, 13.2, 14.8], jitter: 0.5 },
          { mat: 'cobble', rect: [-1.6, -17, 1.6, 3.4], jitter: 0.2 },
        ],
      };
    },
  },
  {
    name: 'crossroads',
    title: 'A crossroads outside a village',
    blurb: 'Two country roads meet past the last cottage: a cross and a signpost at the corners, a toll bar on the east road, a gibbet off the east road, animals on the verges and ducks on the pond.',
    about: 'Where two roads cross just outside a village, with the road furniture and the beasts that collect there.',
    notes: [
      'Road furniture faces the road it serves: milestone_*, cross_roadside_* and tollgate_booth_a have a front (-Z in glTF), set 0.6 off the road edge',
      'tollgate_bar_*: the pivot post 0.2 off one road edge, the bar turned across the road to its rest post; the booth beside the pivot post, its hatch to the road',
      'horse_cart_* and donkey_a stand on a road, heading along it; the cart\'s origin is the middle of horse and cart',
      'ducks_a floats: place it on the pond at height 0.14 (built for water at -0.30; inland water is at -0.16). ducks_b stands on the bank',
      'The gibbet stands well off the road on open ground, its arm turned over the grass, not the road',
    ],
    size: [26, 24],
    build: () => {
      const cot = house4(-7.0, -6.25, { front: ['window', 'dl', 'dr'], right: ['window'], back: ['window', 'solid'], left: ['window'] }, true, { vary: 3, chimney: 1.25, style: 'thatch_pink' });
      return {
        props: [
          ...cot, ...aprons(cot, 'path'), own('dog_sitting_a', -5.6, -3.0, 110), own('barrel_a', -10.0, -3.3), own('bush_round_a', -11.6, -5.0),
          // the corners of the crossing
          own('cross_roadside_a', 2.9, -2.9, 225), own('signpost_a', -2.1, 2.3, 45), own('milestone_a', -9.6, 2.2, 0), own('milestone_b', 2.0, 8.6, 90),
          // the toll on the east road
          own('tollgate_bar_a', 7.6, -2.7, -90), own('tollgate_booth_a', 9.3, -3.5, 180), own('torch_standing_b', 6.7, -3.4), own('brazier_a', 10.9, -2.4),
          own('horse_cart_a', 2.8, -0.4, 0), own('donkey_a', -0.5, 6.0, 90), own('dog_lying_a', 11.0, 1.8, 200),
          // the gibbet up the north road's verge, its arm over the grass; goats on the verge below it
          own('gibbet_a', 8.8, -8.0, 160), own('rock_b', 11.0, -9.6), own('tuft_grass_a', 7.4, -9.8), own('goats_a', 4.6, -6.2, 30),
          // the pond and its verge
          own('pond_shape_a', 8.0, 7.2), own('ducks_a', 6.8, 6.6, 20, 0.14), own('ducks_b', 4.9, 4.4, 10), own('donkey_b', 11.4, 3.4, 200),
          // the wood's edge, the travellers' fire
          own('tree_oak_a', -11.8, 10.6), own('tree_birch_a', -12.4, 6.4), own('tree_pine_scots_tall_b', -8.6, 11.6), own('tree_birch_a', -5.0, 11.8),
          own('bush_round_b', -12.2, 3.4), own('fern_a', -10.4, 8.6), own('fern_c', -7.0, 10.4), own('tree_stump_cut_a', -8.0, 6.2),
          own('deer_a', -8.4, 8.4, 30), own('deer_b', -10.6, 5.6, 150),
          own('campfire_spit_b', -4.4, 5.2, 10), own('torch_standing_a', -3.0, 4.2), own('torch_standing_c', -5.8, 4.0),
          own('cross_roadside_b', -12.0, -1.6, 90), own('tuft_grass_a', 3.4, 10.4, 60), own('tuft_grass_a', -2.6, -10.6), own('rock_b', 12.2, 10.6),
        ],
        regions: [
          // the roads wander and change width: wider where carts pass and turn, narrower between, worn wide at the crossing
          { mat: 'path', line: [[-13, 0.9], [-8, 0.5], [-4, 0.0], [0, 0], [4, -0.6], [8, -0.5], [13, 0.1]], width: 1.9, jitter: 0.5 },
          { mat: 'path', line: [[-10.5, 0.6], [-6, 0.3]], width: 2.7, jitter: 0.6 },
          { mat: 'path', line: [[3, -0.5], [7.5, -0.6]], width: 2.5, jitter: 0.6 },
          { mat: 'path', line: [[0.6, -12], [0.9, -7], [0.2, -3], [0, 0], [-0.7, 4], [-0.5, 7.5], [0.4, 12]], width: 1.6, jitter: 0.5 },
          { mat: 'path', line: [[0.5, -6], [0.1, -2]], width: 2.2, jitter: 0.5 },
          { mat: 'path', circle: [0.2, -0.2, 2.4], jitter: 0.8 },
          { mat: 'path', line: [[-5.6, -3.6], [-4.8, -1.6], [-3.6, 0]], width: 1.0, jitter: 0.3 },
          { mat: 'dirt', circle: [9.0, -2.2, 1.3], jitter: 0.6 }, { mat: 'dirt', circle: [-4.4, 5.2, 1.6], jitter: 0.6 },
          { mat: 'dirt', circle: [-1.6, 1.8, 1.0], jitter: 0.6 },
        ],
      };
    },
  },
  {
    name: 'market-hall',
    title: 'A market hall on a square',
    blurb: 'A stone-arcaded market hall with its room above, a weighhouse at the corner and stalls of every trade round the square.',
    about: 'A two-storey market hall built from slices, standing in the middle of a paved square with stalls round it and the weighhouse at one corner.',
    notes: [
      'The ground storey is hall_market_stone_l + mids + hall_market_stone_r, each slice centred on its own 2.5 bay',
      'The room above is house4\'s upper storey standing flush on the arcade\'s masonry band at 3.30, under an s75 roof (its ground walls left out); hall_turret_a sits on the ridge cap',
      'Stalls face the hall across a walk of 2.5 on ground_square_pitch_a, the drain to the customers; the weighhouse takes the house style of the hall\'s room (#style) so its stone and roof match',
      'The hall stands on ground_square_floor_hall_a/b; ground_square_band_a runs round the square\'s edge',
    ],
    size: [30, 22.5],
    build: () => {
      const hall = hallMarket(4, { stone: true, mids: ['c', 'b'], style: 'oak_limewash', vary: 2, turret: -1.25, upper: {
        front: ['window+open', 'window', 'window+closed'], right: ['window', 'solid'],
        back: ['window', 'solid', 'window+open'], left: ['window', 'window'] } });
      // the square's paving (ground_square_*): flags under the hall, a drained pitch under each row of stalls (its channel
      // on the customers' side, so the north row's is turned), setts worn smooth where feet go, a band round the edge
      const paving = [
        ...tiles(cells(-13.75, 13.75), cells(-10, 10), (i, j) => {
          const x = -13.75 + i * 2.5, z = -10 + j * 2.5;
          if (Math.abs(x) < 5 && Math.abs(z) < 3.8) return mix('ground_square_floor_hall', 'ab', i, j);
          if (z === -7.5 && x > -12 && x < 4) return null;
          if (z === 7.5 && x > -12 && x < 5) return 'ground_square_pitch_a';
          return (i * 7 + j * 3) % 5 === 0 && Math.abs(z) < 7 ? 'ground_square_setts_worn_a' : mix('ground_square_setts', 'aab', i, j);
        }),
        ...tiles(cells(-11.25, 3.75), [-7.5], () => 'ground_square_pitch_a', 180),
        ...cells(-13.75, 13.75).flatMap((x) => [own('ground_square_band_a', x, -11.25, 0), own('ground_square_band_a', x, 11.25, 180)]),
        ...cells(-8.75, 8.75).flatMap((z) => [own('ground_square_band_a', -15, z, 90), own('ground_square_band_a', 15, z, -90)]),
        ...[[-15, -11.25, 90], [15, -11.25, 0], [15, 11.25, -90], [-15, 11.25, 180]].map(([x, z, r]) => own('ground_square_band_corner_a', x, z, r)),
      ];
      return {
        props: [
          ...paving, ...hall,
          // under the hall: trestles along both arcades and baskets set down between them
          own('stall_trestle_a', -3.75, -2.3, 0), own('crate_shallow_apples_a', -4.2, -2.3, 6, 0.815), own('basket_apples_a', -3.3, -2.25, 20, 0.815),
          own('stall_trestle_b', 3.75, 2.3, 180), own('crate_shallow_cabbages_a', 3.4, 2.3, 172, 0.815), own('sacks_spilled_a', 0.4, 1.0, 200),
          // north side, facing the hall
          own('stall_bolts_a', -9.0, -7.9, 180), own('stall_potter_a', -4.0, -8.0, 176), own('stall_spice_a', 1.4, -7.9, 183),
          own('crate_stack_a', -11.9, -9.6, 4), own('crate_stack_b', 4.4, -9.6, -3), own('handcart_b', -1.5, -10.3, 8),
          // south side
          own('stall_slab_a', -8.6, 7.6, 0), own('stall_spice_b', -3.2, 7.7, 4), own('stall_potter_b', 2.4, 7.7, -2),
          own('scale_balance_a', 7.2, 8.4, -4), own('table_fish_a', -12.4, 7.2, 90),
          own('barrow_baker_a', 6.6, 4.6, 200), own('basket_pole_a', -12.4, 1.2, 90), own('basket_pole_b', -9.4, 3.6, 25),
          // the weighhouse in the north-east corner, its arch to the square
          own('weighhouse_a#stone_slate', 11.0, -6.6, 90), own('crate_stack_c', 8.2, -9.6, 0), own('sacks_spilled_b', 7.9, -4.0, 80), own('handcart_a', 9.6, -2.4, 120),
          own('lamppost_c', -12.6, -9.4), own('lamppost_c', 12.6, 9.4), own('lamppost_a', 6.3, -1.0),
        ],
      };
    },
  },
  {
    name: 'market-street',
    title: 'A market street',
    blurb: 'A main street of shops on both sides: shutters let down into counters, a pentice, stalls against the fronts and a shambles down the middle.',
    about: 'A 17.5-wide market street with shops on both sides and the butchers\' shambles down its middle.',
    notes: [
      'shopfront_shutter_* take a wall bay\'s place (plinth, frame, infill, window) like shopfront_bay_a; the closed one replaces the open one at dusk',
      'A pentice is awning_pentice_l + mids + r, a slice at each 2.5 of the front it covers, on the wall face; keep it off a bay whose shutter hood props up',
      'stall_lean_* stand on a window bay\'s origin; the shambles is stall_shambles_l + mids + r down the street\'s middle',
    ],
    size: [22.5, 34],
    build: () => {
      const st = (m: string, style: string) => `${m}#${style}`;
      const solid2 = { right: ['window', 'solid'], left: ['solid', 'window'] };
      // one side of the street, its fronts on z = -8.75 facing +Z; the other side is the same turned 180 about the centre
      // Each side: a run of houses sharing party walls (houseRow), then a lane, then a house standing on its own. Jettied
      // or eaved houses never stand hard against each other: their jetties and verges would cut into the neighbour.
      const north = (): Prop[] => {
        let row = houseRow(-3.75, -12.5, [
          { front: ['window', 'dl', 'dr'], back: ['solid', 'window'], suf: '#oak_limewash', g: 'n-a', vary: 1 },
          { front: ['shop'], back: ['window'], suf: '#brick_tar', g: 'n-b', vary: 2 },
        ], { left: ['window', 'solid'], right: ['solid', 'window'] }, { storeys: 2, stacks: [0] }).flat().filter((p) => !/awning_cloth/.test(p.m));
        // the ground bay only: in a flush terrace the upper bay stands at the same spot
        row = [...row.filter((p) => !(BAY_PIECE.test(p.m) && (p.y ?? 0) < 1 && Math.hypot(p.p[0] + 7.5, p.p[1] + 8.75) < 0.05)), own(st('shopfront_shutter_a', 'oak_limewash'), -7.5, -8.75, 180)];
        const c = house4(7.5, -12.5, { front: ['window'], right: ['window', 'solid'], back: ['solid'], left: ['solid', 'window'] }, true, { vary: 0, style: 'redtile_ochre', chimney: 1.25 });
        return [...row, ...c,
          own('awning_pentice_l#brick_tar', -1.25, -8.75, 180), own('awning_pentice_r#brick_tar', 1.25, -8.75, 180),
          own('stall_lean_a', 7.5, -8.75, 180), own('crate_stack_c', 4.0, -10.6, 4), own('sacks_spilled_b', 3.4, -7.6, 160)];
      };
      const south = (): Prop[] => {
        let d = house2(-6.25, -12.5, { front: ['dl', 'dr', 'window'], back: ['window', 'solid'], ...solid2 },
          { front: ['window+open', 'window'], back: ['solid', 'window'], right: ['window', 'solid'], left: ['solid', 'window'] }, -2.5, { vary: 2, style: 'stone_slate' });
        d = swapBay(d, -5.0, -8.75, 180, []);
        d.push({ ...own(st('shopfront_shutter_b', 'stone_slate'), -5.0, -8.75, 180), when: 'day' }, { ...own(st('shopfront_shutter_closed_a', 'stone_slate'), -5.0, -8.75, 180), when: 'dusk' });
        const row = houseRow(5, -12.5, [
          { front: ['shop'], back: ['solid'], suf: '#oak_limewash', g: 's-e', vary: 1 },
          { front: ['window'], back: ['window'], suf: '#boarded_shingle', g: 's-f', vary: 0 },
        ], { left: ['window', 'solid'], right: ['solid', 'window'] }, { storeys: 1 }).flat().filter((p) => !/awning_cloth/.test(p.m));
        return [...d, ...row,
          own('awning_pentice_l#oak_limewash', 1.25, -8.75, 180), own('awning_pentice_r#oak_limewash', 3.75, -8.75, 180),
          own('stall_lean_b', 7.5, -8.75, 180), own('barrow_baker_b', -7.6, -6.6, 175), own('crate_stack_a', -1.2, -10.4, -6)];
      };
      const street = tiles(cells(-10, 10), cells(-7.5, 7.5), (i, j) => mix('cobble_tile', 'aabacaab', i, j));
      return {
        props: [
          ...street, ...north(), ...placeProps(south(), 0, 0, 180),
          // the shambles down the middle, its benches to the north side; stalls on the south side of it
          own('stall_shambles_l', -5, -1.4, 0), own('stall_shambles_mid_a', -2.5, -1.4, 0), own('stall_shambles_mid_b', 0, -1.4, 0), own('stall_shambles_mid_c', 2.5, -1.4, 0), own('stall_shambles_r', 5, -1.4, 0),
          own('stall_slab_b', -7.2, 3.2, 180), own('stall_bolts_b', 6.6, 3.3, 178), own('basket_pole_b', 0.6, 2.6, 8), own('handcart_a', -1.8, 4.8, 190),
          own('crate_stack_b', 9.6, 0.4, 10), own('sacks_spilled_a', -9.6, -0.6, 40),
          own('rack_meat_a', 8.4, -3.2, 0), own('table_fish_a', -7.0, 5.2, 180),
          own('lamppost_a', -9.8, -6.4), own('lamppost_a', 9.8, 6.4),
        ],
      };
    },
  },
  {
    name: 'cob-cottage',
    title: 'A cob cottage',
    blurb: 'A whitewashed cob cottage under an old sagging thatch, a low dairy wing off the back, a loft window in an eyebrow, a bake oven by the stack, a bench porch and a fenced flower garden.',
    about: 'A cottage a family has lived in for a hundred years: the thatch has sagged, a window at the back was blocked up, the garden is full.',
    notes: [
      'cottage() lays the cob wall set (wall_cob_*) on the bay grid; window_b sits off the bay centre so the windows don\'t line up',
      'The dairy is a low range() turned 90° off the back wall: its walls are wall_low_cob_*, its roof 1.1 under the house\'s, running 1.25 into it (ends.left \'into:1.25\')',
      'The ridge sags over two strips (roof_thatch40_s50_strip_sag_l, _r); the eyebrow dormer sits on a straight strip',
      'chimney_gable_s50_a and oven_bread_a stand on the gable wall\'s outer face, the oven toward the front beside the stack',
      'The porch is centred on the door; lineRun() closes the garden fence against the front wall, its gate in the slot in front of the porch',
    ],
    size: [19, 21],
    build: (kit) => cobCottagePlot(kit),
  },
  {
    name: 'rubble-cottage',
    title: 'A shepherd\'s rubble cottage',
    blurb: 'A fieldstone cottage under stone slates, a timber lean-to added on one gable, a gable stack on the other, sheep in a hurdle pen and the dog at the door.',
    about: 'A shepherd\'s cottage: stone from footing to gable, a boarded lean-to built on later for the lambing gear, the flock penned beside it.',
    notes: [
      'cottage() with the rubble set (wall_rubble_*) and a tile finish; the style\'s swatch r=stone:slate gives stone slates, the gables are gable_rubble_s50_a',
      'leanto_bay_door_a and leanto_bay_a stand on the right gable\'s outer face, a bay each, closed by leanto_end_a at both run ends',
      'The rubble set\'s wall_base points sit on its footing: the bench is lifted to the 0.48 its attachments expect',
      'lineRun(\'hurdle\') pens the sheep clockwise, a hurdle gate toward the house',
    ],
    size: [21, 14],
    build: (kit) => rubbleCottagePlot(kit),
  },
  {
    name: 'catslide-cottage',
    title: 'A catslide cottage',
    blurb: 'An ochre-washed cob cottage whose thatch sweeps down at the back over a lean outshot, roses round the door, a hay cart by the gable and a privy, pigsty and hens in the yard.',
    about: 'A carter\'s cottage: the back kitchen is an outshot under the main roof carried on low, its own low door opening on the yard.',
    notes: [
      'cottage() with catslide: the end walls run on past the back wall, full height to its line then low (wall_low_cob_*), the outshot\'s back wall low between low corners',
      'The roof is roof_thatch40_s50_catslide_strip between catslide_end_l (left, turned 180) and _end_r (right), each with a plaster cheek over the low end wall',
      'climber_rose_a frames the door from the door\'s centre on the wall face; pots stand at the beside_door points',
      'The privy stands well back down the yard, its door turned to the outshot\'s low door',
    ],
    size: [19, 19],
    build: (kit) => catslideCottagePlot(kit),
  },
  {
    name: 'longhouse',
    title: 'A cruck longhouse',
    blurb: 'An old cob longhouse: the family at one end under a cruck frame, the cow at the other in a lower byre, one long line of thatch stepping down between them.',
    about: 'The oldest house in the village: people and beasts under one roof, the cruck blades of its first frame still showing on its end.',
    notes: [
      'longhouse() lays a 5 x 5 cob dwelling with cottage() and a byre of low walls (wall_low_cob_*, 2.20) on its right; the byre\'s roof stands on the low wall-top, 1.1 under the dwelling\'s',
      'gable_cruck_s50_a stands on the dwelling\'s left end wall\'s outer face, under its plain gable (gable_cob_s50_a)',
      'The cross passage is the byre\'s low front door beside the dwelling; the dwelling\'s own door is at the back',
      'A ridge stack over the hearth; the cow, its trough and the hay are by the byre end',
    ],
    size: [18, 15],
    build: (kit) => longhousePlot(kit),
  },
  {
    name: 'crosswing-cottage',
    title: 'A beekeeper\'s cross-wing cottage',
    blurb: 'An L of two builds: an old rubble range under thatch and a taller cob cross wing turned gable-on to the lane, its door under a bench porch, skeps along a walled garden.',
    about: 'A cottage rebuilt by halves: the stone range is the old house, the cob wing was raised later, gable to the lane, the front door moved into it.',
    notes: [
      'Two range()s: the rubble range\'s right end runs into the wing (ends.right \'into:2.5\'), its strips meeting the wing\'s ridge so the slopes make their own valleys',
      'The wing is turned -90° (its ridge along the lane\'s normal); its side toward the range is \'gap:5\' where the range meets it, a half bay past it',
      'The wing\'s back is a hip, its front a plain cob gable with the door, porch_bench_a over it',
      'lineRun(\'lowwall\') walls the garden in the angle of the L, a gate toward the lane',
    ],
    size: [19, 18],
    build: (kit) => crossWingPlot(kit),
  },
  {
    name: 'board-cottage',
    title: 'A wheelwright\'s weatherboarded cottage',
    blurb: 'A tarred weatherboard cottage under red tiles, a T of two ranges with the kitchen wing behind, a lean-to workshop on its gable, wheels and timber in the yard.',
    about: 'The wheelwright\'s house and shop: boards tarred black against the weather, the workshop a lean-to on the gable where the wheels stand waiting.',
    notes: [
      'range() with the weatherboard set (wall_board_*, gable_board_s50_a); paint: \'tarred\' is the boards\' colourway, kept apart from the style\'s timber and roof',
      'The kitchen wing is a range() turned 90° off the back wall, its roof running to the main ridge (\'into:2.5\'); the main back wall is \'gap:5\' where the wing opens into it',
      'leanto_bay_a stands on the gable wall\'s outer face, a bay each, leanto_end_a at both ends',
      'A ridge stack; the yard keeps its wheels, sawhorse and planks by the workshop',
    ],
    size: [20, 20],
    build: (kit) => boardCottagePlot(kit),
  },
  {
    name: 'hamlet',
    title: 'A hamlet on a lane',
    blurb: 'Five households along a bending lane: an L-shaped dairy cottage, an old longhouse, a carter\'s catslide cottage, a shepherd\'s stone cottage and a beekeeper\'s cross-wing.',
    about: 'A hamlet grown one house at a time: no two cottages alike in plan, height or material, each set to the lane at its own angle.',
    notes: [
      'Each household is its own plot (the cottage recipes), placed with placePlot(): turned a few degrees and set back by different amounts, so the row never lines up',
      'Plans differ: an L (a low wing off the back), a stepped longhouse, a catslide over an outshot, a lean-to on a gable, a cross wing turned gable-on',
      'The far side\'s plots are turned 180° to face the lane; their paths run out to it',
      'The lane is a wide path line bending between them; verges, a stile and a few trees fill the gaps',
    ],
    size: [54, 46],
    build: (kit) => {
      const plots = [
        placePlot(cobCottagePlot(kit), -17.0, -13.0, 4),          // north side, fronts to the lane (+Z)
        placePlot(longhousePlot(kit), 1.0, -11.0, -3),
        placePlot(crossWingPlot(kit), 19.5, -13.0, 5),
        placePlot(catslideCottagePlot(kit), -11.0, 13.0, 177),    // south side, turned to face it
        placePlot(rubbleCottagePlot(kit), 11.0, 12.0, 184),
      ];
      return {
        props: [
          ...plots.flatMap((b) => b.props),
          own('tree_oak_a', -25.0, 1.5), own('tree_apple_a', -1.5, 9.0), own('tree_birch_a', 25.0, 3.8),
          own('bush_round_a', -6.6, -2.8), own('bush_round_b', 10.6, -3.4), own('bush_round_c', 22.6, 5.4), own('bush_round_a', -23.6, 6.2),
          own('tuft_grass_a', -19.0, 3.0), own('tuft_grass_a', 0.4, 3.4, 60), own('tuft_grass_a', 14.8, -2.6, 20), own('tuft_grass_a', -3.0, -3.4, 80),
          own('signpost_a', 24.0, -1.8, 200), own('cart_barrow_a', -4.2, 2.6, 160),
        ],
        regions: [
          { mat: 'path', line: [[-26, -0.6], [-16, 0.4], [-6, -0.4], [4, 0.8], [14, -0.2], [26, 1.2]], width: 3.4, jitter: 0.5 },
          ...plots.flatMap((b) => b.regions ?? []),
        ],
      };
    },
  },
  {
    name: 'village-green',
    title: 'Cottages round a village green',
    blurb: 'Four households facing a green from all four sides: a pond with its geese, the well, an old oak with a bench round it, the stocks and the notice board.',
    about: 'The middle of a village: the green is common ground, and every cottage round it turns its front to it.',
    notes: [
      'Each household is its own plot (the cottage recipes), placed with placePlot() and turned to face the green: 0°, 90°, -90° and 180°',
      'A plot\'s front path runs out to the track round the green, so every door is reached from it',
      'The pond is pond_shape_a, which carries its own water; set it on whole cells (its centre on the 2.5 grid, offset 1.25 along its odd side)',
      'The green keeps what the village shares: the well (well_base_a, well_frame_a, well_bucket_a at one origin), the oak with bench_tree_ring_a round it, the stocks',
    ],
    size: [58, 56],
    build: (kit) => {
      const plots = [
        placePlot(boardCottagePlot(kit), 0.5, -18.0, 2),         // north, facing the green (+Z)
        placePlot(cobCottagePlot(kit), -18.0, 0.5, 92),          // west, turned to face +X
        placePlot(crossWingPlot(kit), 18.5, -0.5, -88),          // east, turned to face -X
        placePlot(longhousePlot(kit), -1.0, 18.5, 181),          // south, turned to face -Z
      ];
      const well = ['well_base_a', 'well_frame_a', 'well_bucket_a'].map((m) => own(m, -5.0, -4.0, 15));
      return {
        props: [
          ...plots.flatMap((b) => b.props), ...well,
          own('pond_shape_a', 3.75, 2.5), own('geese_a', 0.6, 5.6, 40), own('geese_a', 7.6, -0.4, 200),
          own('tree_oak_a', -4.6, 4.2), own('bench_tree_ring_a', -4.6, 4.2), own('stocks_a', 7.4, -5.4, -10), own('noticeboard_a', -1.2, -7.2, 180),
          own('tuft_grass_a', 2.0, -4.0), own('tuft_grass_a', -8.4, -1.2, 70), own('tuft_grass_a', 10.0, 4.6, 20), own('bush_round_a', -10.4, -9.6), own('bush_round_b', 10.6, 9.8),
          own('tree_birch_a', -11.0, 10.6), own('tree_willow_a', 11.6, 6.6),
        ],
        regions: [
          // the track round the green
          { mat: 'path', line: [[-9.5, -8.0], [0, -8.6], [9.5, -8.0], [10.0, 0], [9.4, 8.4], [0, 9.0], [-9.6, 8.2], [-10.2, 0], [-9.5, -8.0]], width: 2.4, jitter: 0.45 },
          ...plots.flatMap((b) => b.regions ?? []),
        ],
      };
    },
  },
];

/** A recipe as a rig scene: its plot of grass and what build() placed, at the game camera by day. Pieces the
 *  kit doesn't have are left out (as the rig would); recipes/check.ts fails on any. */
export function recipeScene(r: Recipe, kit: Kit): SceneDesc {
  const b = r.build(kit);
  // on kit ground tiles, drop the procedural ground just below their y = 0 tops so the two never z-fight
  const onTiles = b.props.some((p) => /^(ground_tile|field_tile)$/.test(kit.pieces[pieceOf(p.m)]?.slot ?? ''));
  return {
    ...(onTiles ? { groundY: -0.08 } : {}), ...(b.groundY !== undefined ? { groundY: b.groundY } : {}),
    name: `recipe:${r.name}`, size: r.size, base: 'grass', regions: b.regions ?? [], water: b.water, levels: b.levels, terrain: b.terrain,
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
