// Scenes for the attachments family.
// - attachments: every piece on a short wall (four bays, outer face toward the camera) at its point.
// - attachments_house: two houses from ../houses, dressed by decorate() from their decoration points,
//   with a laundry line and bunting across the lane between them.
import type { Prop, SceneDesc } from '../houses/scenes';
import type { Layer } from '../../rig/src/scene';
import { DAY, DUSK, ground, onWall } from '../../rig/src/kitscene';
import { house2, house4, ROOF, STOREY } from '../houses/builders';

const bay = (x: number, window: boolean): Prop[] => [
  ground('plinth_rubble_a', x, 0, 180), ground('wall_frame_post_a', x, 0, 180),
  ...(window ? [ground('infill_rubble_plaster__hole_window', x, 0, 180), ground('hole_window', x, 0, 180), ground('window_grid_a', x, 0, 180, 1.5)]
             : [ground('infill_rubble_plaster__solid', x, 0, 180)]),
];

// ---------------------------------------------------------------- decorate
// The decoration points of the house pieces, in each piece's exported frame (copied from
// export/kit.json; a game generator reads them from there). [name, at, facing]
type V2 = [number, number];
type Pt = [string, [number, number, number], [number, number, number]];
const DECOR: Record<string, Pt[]> = {
  plinth_rubble_a: [['wall_base', [0, 0.48, -0.26], [0, 0, -1]]],
  hole_window: [['under_window', [0, 1.5, 0], [0, 0, -1]]],
  hole_window_u: [['under_window', [0, 1.0, 0], [0, 0, -1]]],
  dormer_gable_a: [['under_window', [0, 1.65, 1.0], [0, 0, -1]]],   // kit 1.0: the dormer front moved 0.2 nearer the wall line
  door_slice_l: [['beside_door', [0.4, 0, -0.26], [0, 0, -1]], ['over_door_lamp', [0.4, 2.6, -0.14], [0, 0, -1]]],
  door_slice_r: [['beside_door', [-0.4, 0, -0.26], [0, 0, -1]], ['over_door_lamp', [-0.4, 2.6, -0.14], [0, 0, -1]]],
  wall_corner_out_a: [['corner_base', [0.3, 0, -0.3], [0.707, 0, -0.707]]],
  wall_corner_out_stone_a: [['corner_base', [0.3, 0, -0.3], [0.707, 0, -0.707]]],
  shopfront_bay_a: [['over_shop', [0, 2.75, -0.2], [0, 0, -1]], ['beside_door', [-1.45, 0, -0.26], [0, 0, -1]]],
};
// Lantern light points, glTF frame (export/attachments/kit.json "lights").
const LAMP: Record<string, [number, number, number]> = { wall_lantern_a: [0, -0.24, -0.38], lantern_wall_b: [0, 0.1, -0.3], lantern_wall_c: [0, 0, -0.24] };

// Roof strips carry under_eave (front and back; the eave-less strip only at the back), ridge and
// roof_edge (on the finished surface since kit 0.7: tile +0.05 / ridge cap +0.116 over the slope
// line, thatch +0.34 / +0.54); gable ends carry gable_apex. Numbers follow export/kit.json.
// kit 1.0: derived from the houses exports (40° roofs) instead of 45° numbers; same points as kit.json's.
const TANP = Math.tan((ROOF.pitch * Math.PI) / 180), TSL = 0.16 / Math.cos((ROOF.pitch * Math.PI) / 180);   // slope, tile slab measured vertically
const SPAN: Record<string, number> = { '50': 2.5, '75': 3.75, '84': 4.2 };   // half span
function roofDecor(n: string): Pt[] | undefined {
  const m = /^roof_(gable|thatch)40_s(50|75|84)_(strip|end)(_noeave)?/.exec(n); if (!m) return;
  const h = SPAN[m[2]], th = m[1] === 'thatch', ez = h + 0.45;
  const apex = Math.round((ROOF.lift + h * TANP) * 0.48 * 100) / 100 + 0.55;          // on the gable face above the collar
  if (m[3] === 'end') return [['gable_apex', [0.14, apex, 0], [1, 0, 0]]];
  const ridge: Pt = ['ridge', [0, ROOF.lift + h * TANP + TSL + (th ? 0.54 : 0.116), 0], [0, 1, 0]];
  const edge = (s: 1 | -1): Pt => ['roof_edge', [0, ROOF.lift - 0.45 * TANP + TSL + (th ? 0.34 : 0.05), s * ez], [0, 0, s]];
  const eave = (s: 1 | -1): Pt => ['under_eave', [0, -0.45, s * h], [0, 0, s]];
  return m[4] ? [eave(-1), ridge] : [eave(1), eave(-1), ridge, edge(1), edge(-1)];
}

const rad = (d: number) => (d * Math.PI) / 180;
/** A piece-frame point (glTF) to world, for a prop at p, y, turned r degrees about Y. */
function world(pr: Prop, at: [number, number, number]): [number, number, number] {
  const t = rad(pr.r ?? 0), [lx, ly, lz] = at;
  return [pr.p[0] + lx * Math.cos(t) + lz * Math.sin(t), (pr.y ?? 0) + ly, pr.p[1] - lx * Math.sin(t) + lz * Math.cos(t)];
}
/** The turn that points an attachment's outward face (-Z) along a piece-frame facing. */
function turn(pr: Prop, f: [number, number, number]): number {
  const t = rad(pr.r ?? 0), wx = f[0] * Math.cos(t) + f[2] * Math.sin(t), wz = -f[0] * Math.sin(t) + f[2] * Math.cos(t);
  return (Math.atan2(-wx, -wz) * 180) / Math.PI;
}
// kit.json `layer` of an attachment mounted at a decoration point (kitlib POINT_LAYER): roof points are `roof`, an
// upper window's box `upper` and a dormer's `roof`. decorate() writes it on the props it places there; at the
// ground storey's points it writes none, so the piece's own layer holds (a downpipe stays `whole`).
const ROOF_POINTS = new Set(['under_eave', 'ridge', 'roof_edge', 'gable_apex', 'smoke']);
const pointLayer = (pt: string, on: string): Layer | undefined =>
  ROOF_POINTS.has(pt) ? 'roof' : pt === 'under_window' ? (on === 'hole_window_u' ? 'upper' : on.startsWith('dormer_') ? 'roof' : undefined) : undefined;
const pick = <T,>(xs: T[], k: number) => xs[((k % xs.length) + xs.length) % xs.length];
const hash = (x: number, z: number, s = 0) => Math.abs(Math.round(x * 7.3 + z * 13.1 + s * 5.7));

/** Dress a house: place attachments at the decoration points of its wall pieces. Variety comes
 *  from a hash of each point's position, so the same house always dresses the same way.
 *  o.seed shifts every choice; o.shop picks the shop's awning or board. */
// Trade signs: the icon for a house's trade, or for its yard theme when it has none.
const TRADE_SIGN: Record<string, string[]> = {
  smith: ['anvil'], carpenter: ['saw'], wheelwright: ['wheel'], cooper: ['barrel'], baker: ['pretzel'], cobbler: ['boot'], tavern: ['tankard'],
  market: ['pretzel', 'fish', 'cloth', 'boot', 'key'], cellar: ['tankard', 'barrel'],
};
// hanging and trade signs: the bracket root 0.4 under the ground storey's top plate (2.9 since kit 1.0)
const SIGN_Y = STOREY.ground - 0.4;
// a mended patch of clay tiles only on a clay-tile roof (its style's roof ramp `<x>:tiles`), not slate or shingle
const tiled = (pr: Prop) => { const r = /[~,]r=([a-z]+):([a-z_]+)/.exec(pr.m); return r ? r[2].startsWith('tiles') : /redtile|brick|oak/.test(pr.m); };
export function decorate(house: Prop[], o: { seed?: number; trade?: string; theme?: string; season?: string } = {}): Prop[] {
  const s = o.seed ?? 0, out: Prop[] = [];
  const name = (pr: Prop) => pr.m.replace(/^own:/, '').split('#')[0].split('@')[0];
  const jetty = house.some((pr) => name(pr) === 'wall_corner_out_u_j45');
  const windowsAt = new Set(house.filter((pr) => /^hole_window$/.test(name(pr))).map((pr) => `${pr.p[0].toFixed(2)},${pr.p[1].toFixed(2)}`));
  let corners = 0, doors = 0, gables = 0, ridges = 0;
  // Roof clutter budget (CRITIQUE.md 1.7): a patch or moss at most once per roof face and once per four strips, and none on a roof
  // shorter than 5 along its ridge. A roof is the strips on one ridge line (same axis, ridge position and
  // height) that touch along it; a face is one side of it.
  const strips = house.filter((pr) => /^roof_(gable|thatch)40_s\d+_strip/.test(name(pr))).map((pr) => {
    const a = rad(pr.r ?? 0), n: V2 = [Math.sin(a), Math.cos(a)];
    return { pr, ax: Math.round((((pr.r ?? 0) % 180) + 180) % 180), y: pr.y ?? 0, perp: Math.abs(pr.p[0] * n[0] + pr.p[1] * n[1]), along: Math.abs(pr.p[0] * n[1] - pr.p[1] * n[0]), roof: -1 };
  }).sort((a, b) => a.along - b.along);
  const roofLen: number[] = [];
  for (const st of strips) {
    const mate = strips.find((q) => q.roof >= 0 && q.ax === st.ax && Math.abs(q.perp - st.perp) < 0.05 && Math.abs(q.y - st.y) < 0.05 && Math.abs(q.along - st.along) < 2.6);
    st.roof = mate ? mate.roof : roofLen.length; if (!mate) roofLen.push(0); roofLen[st.roof] += 2.5;
  }
  const faceUsed = new Set<string>();
  // and at most one per four strips of the house, counting every 2.5 piece of ridge (strips, ends, hips; kit 1.3,
  // visibility.md rule 6: quiet roofs)
  let clutterLeft = Math.floor(house.filter((pr) => /^roof_(gable|thatch)40_s\d+_(strip|end|hip)/.test(name(pr))).length / 4);
  /** May this strip's face toward local +Z (side 1) or -Z (side -1) take a patch or moss? Claims it if so. */
  // The roof budget is per house: a terrace's continuous roof is decorated house by house, so two neighbours can each
  // put a patch on what reads as one face. Patches and moss: at most one per four ridge pieces (strips, ends and hips:
  // most ridges are ends and hips). Don't orient anything by turn(pr, [0, 1, 0]) at a ridge point: it's atan2 of zeros.
  const claimFace = (pr: Prop, side: number) => {
    const st = strips.find((q) => q.pr === pr); if (!st || roofLen[st.roof] < 5 || clutterLeft <= 0) return false;
    // the side in world terms, so both strips of a roof agree whichever way each is turned
    const a = rad(pr.r ?? 0), key = `${st.roof}:${Math.sign(Math.round((Math.sin(a) * side) * 1e3) || Math.round(Math.cos(a) * side * 1e3))}`;
    if (faceUsed.has(key)) return false; faceUsed.add(key); clutterLeft--; return true;
  };
  const signs = TRADE_SIGN[o.trade ?? ''] ?? TRADE_SIGN[o.theme ?? ''] ?? [];
  for (const pr of house) {
    const n = name(pr), pts = DECOR[n] ?? roofDecor(n); if (!pts) continue;
    for (const [pt, at, f] of pts) {
      const [x, y, z] = world(pr, at), r = turn(pr, f), h = hash(x, z, s), layer = pointLayer(pt, n);
      const put = (m: string, yy = y, light = false, rr = r) => {
        const p: Prop = { m: `own:${m}`, p: [x, z], y: yy, r: rr, ...(layer ? { layer } : {}) };
        if (light && LAMP[m]) p.pl = world(p, LAMP[m]);
        out.push(p);
      };
      if (pt === 'under_window') {   // window boxes sit at the point (the sill line)
        if (h % 3 === 2) continue;
        put(o.season === 'winter' ? 'window_box_herbs_a' : pick(['window_box_flowers_a', 'window_box_flowers_b', 'window_box_herbs_a'], h));   // winter: evergreen herbs
      } else if (pt === 'under_eave') {   // a bird box under one eave point in four
        if (h % 4 === 1) put(pick(['birdbox_a', 'birdbox_b'], h));
      } else if (pt === 'ridge') {   // per ridge strip: a weathervane on one house in three, birds, or a patch of tiles
        const k = ridges++;
        if (k === 0) put(s % 2 === 0 ? 'weathervane_a' : pick(['bird_ridge_a', 'bird_ridge_b'], h));
        else if (k === 1 && !/thatch/.test(n) && tiled(pr)) {
          // the patch hangs down its local -Z from the ridge: turn it with the strip (the ridge point's own turn is
          // undefined, as its facing is straight up), onto the -Z face or, flipped, the +Z face
          const flip = (h + s) % 2;
          if (claimFace(pr, flip ? 1 : -1)) put(pick(['roof_patch_a', 'roof_patch_b'], h + s), y, false, ((pr.r ?? 0) + flip * 180) % 360);
        }
        else if (k === 2 && h % 2 === 0) put(pick(['bird_ridge_a', 'bird_ridge_b'], h + 1));
      } else if (pt === 'roof_edge') {   // moss on one eave in six
        if (h % 6 === 3 && claimFace(pr, Math.sign(f[2]))) put(pick(['roof_moss_a', 'roof_moss_b'], h));
      } else if (pt === 'gable_apex') {   // one dovecote per house, on the gable the seed picks
        if (gables++ === s % 2) put(pick(['dovecote_a', 'dovecote_b'], h));
      } else if (pt === 'over_door_lamp') {
        if (n === 'door_slice_l') {
          put(pick(['wall_lantern_a', 'lantern_wall_b', 'wall_lantern_a', 'lantern_wall_c'], h + doors), y - 0.1, true);
          // a climber framing the door on one door in three: it stands at the door's centre (0.625 from the left slice toward the join)
          if ((h + s) % 3 === 0 && o.season !== 'winter') { const [cx, , cz] = world(pr, [-0.625, 0, 0]); out.push({ m: `own:${pick(['climber_rose_a', 'climber_wisteria_a'], h)}`, p: [cx, cz], y: pr.y ?? 0, r: pr.r }); }
        }
        else if (signs.length) put(`sign_trade_${pick(signs, h)}_a`, (pr.y ?? 0) + SIGN_Y);   // a trade house always shows its trade
        else if (h % 2 === 0) put(pick(['sign_hanging_a', 'sign_hanging_b', 'sign_hanging_c'], h), (pr.y ?? 0) + SIGN_Y);
        else if (h % 3 === 1 && o.season !== 'winter') put('basket_hanging_a', y - 0.1);
        doors++;
      } else if (pt === 'over_shop') {
        put(pick(['awning_cloth_b', 'awning_cloth_a', 'awning_cloth_b'], h));
        put('sign_board_a', y + 0.55);
      } else if (pt === 'corner_base') {
        if (corners++ % 2 === 1) continue;                       // two diagonal corners of four
        put(jetty ? 'downpipe_jetty_a' : pick(['downpipe_a', 'downpipe_barrel_a'], h));
      } else if (pt === 'wall_base') {
        const win = windowsAt.has(`${pr.p[0].toFixed(2)},${pr.p[1].toFixed(2)}`);
        const choices = win ? ['bench_a', 'ivy_c', '', 'ivy_a', 'bench_b', ''] : ['firewood_a', 'ivy_b', '', 'firewood_b', 'ivy_b', 'ladder_a', '', 'ladder_hung_a'];
        const m = pick(choices, h); if (m) put(m);
      } else if (pt === 'beside_door') {
        // a doorstep cluster on about half the doors (2-4 pieces over the door's two sides), else a prop now and then
        const t_ = rad(r), along: V2 = [Math.cos(t_), -Math.sin(t_)], out_ = n === 'door_slice_r' ? -1 : 1;   // along the wall, away from the door
        if (n.startsWith('door_slice') && (Math.floor(pr.p[0] * 3 + pr.p[1] * 7) + s) % 2 === 0) {
          const set = pick([['pot_plant_b', 'pot_plant_a'], ['planter_barrel_a'], ['pot_plant_c', 'pot_plant_a'], ['doorstep_cluster_a'], ['pot_plant_a', 'pot_plant_b']], h);
          set.forEach((m, k) => out.push({ m: `own:${m}`, p: [x + along[0] * out_ * 0.45 * k, z + along[1] * out_ * 0.45 * k], y: pr.y ?? 0, r: r + (m === 'doorstep_cluster_a' ? 0 : 23 * k) }));
        } else {
          const m = pick(['barrel_a', '', 'pot_a', 'crate_a', '', 'barrel_small_a'], h);
          if (m) out.push({ m: `own:${m}`, p: [x, z], y: 0, r: r + 8 });   // square to the wall within 10 degrees (CRITIQUE §7.2)
        }
        // animals at the door: a dog at a tavern (or cellar) door, a cat on one doorstep in six
        if (n === 'door_slice_l') {
          const fwd: V2 = [-Math.sin(t_), -Math.cos(t_)];   // out of the wall
          if (o.trade === 'tavern' || o.theme === 'cellar') out.push({ m: 'own:dog_lying_a', p: [x + fwd[0] * 0.7 + along[0] * 0.3, z + fwd[1] * 0.7 + along[1] * 0.3], y: pr.y ?? 0, r: r + 90 + (h % 40) });
          else if (h % 6 === 2) out.push({ m: `own:${pick(['cat_sitting_a', 'cat_lying_a'], h)}`, p: [x + fwd[0] * 0.35, z + fwd[1] * 0.35], y: pr.y ?? 0, r: r + 60 + (h % 90) });
        }
      }
    }
  }
  return [...house, ...out];
}

const TWO = house2(-5.5, 0, { front: ['shop', 'dl', 'dr', 'window'], right: ['window', 'solid'], back: ['solid', 'window', 'solid'], left: ['solid', 'window'] },
  { front: ['window+open', 'window', 'window+open'], right: ['window', 'solid'], back: ['window', 'solid', 'window'], left: ['solid', 'window+open'] },
  -2.5, { vary: 1, lit: true, style: 'oak_limewash' });
const ONE = house4(7.0, 0, { front: ['window+open', 'dl', 'dr', 'window'], right: ['window', 'solid'], back: ['solid', 'window', 'solid'], left: ['solid', 'window+closed'] },
  true, { vary: 3, chimney: 2.5, lit: true, style: 'boarded_shingle' });

const TRADES = ['boot', 'pretzel', 'anvil', 'tankard', 'key', 'fish', 'cloth', 'barrel', 'saw', 'wheel'];
const tradeWall: SceneDesc = {
  name: 'trade_signs', size: [40, 20], base: 'grass', focus: [0, 1], time: 'day', times: { day: DAY, dusk: DUSK }, regions: [],
  props: [...[-6.25, -3.75, -1.25, 1.25, 3.75, 6.25].flatMap((x) => bay(x, false)), ground('wall_end_l', -7.5, 0, 180), ground('wall_end_r', 7.5, 0, 180),
    ...TRADES.map((k, i) => onWall(`sign_trade_${k}_a`, -6.75 + i * 1.5, 0, 3.0, 1))],
  lights: [], actors: [{ id: 'hero', model: 'own:figure_vanguard_medium', at: [0.2, 2.2], face: 15, do: { type: 'idle' as const } }],
};

export const scenes: Record<string, SceneDesc> = {
  trade_signs: tradeWall,
  attachments: {
    name: 'attachments', size: [40, 24], base: 'grass', focus: [1.5, 1], time: 'day', times: { day: DAY, dusk: DUSK }, regions: [],
    props: [
      ...[-8.75, -6.25, -3.75, -1.25, 1.25, 3.75, 6.25, 8.75, 11.25, 13.75].flatMap((x, i) => bay(x, i % 2 === 1)),
      ground('wall_end_l', -10, 0, 180), ground('wall_end_r', 15, 0, 180),
      onWall('dovecote_a', 13.3, 0, 3.0, 1), onWall('birdbox_a', 14.55, 0, 3.55, 1), onWall('birdbox_b', 12.0, 0, 3.55, 1), onWall('dovecote_b', 8.75, 0, 3.35, 1),
      // lanterns and signs on the solid bays, over the window bays: boxes, the rest at the plinth
      onWall('wall_lantern_a', -9.35, 0, 2.5, 1, [0.38, -0.24]), onWall('lantern_wall_b', -8.75, 0, 2.5, 1, [0.30, 0.10]), onWall('lantern_wall_c', -8.15, 0, 2.2, 1, [0.24, 0.0]),
      onWall('window_box_flowers_a', -6.25, 0, 1.5, 1), onWall('sign_hanging_a', -4.6, 0, 3.0, 1), onWall('sign_hanging_b', -3.7, 0, 3.0, 1), onWall('sign_hanging_c', -2.8, 0, 3.0, 1),
      onWall('window_box_flowers_b', -1.25, 0, 1.5, 1), onWall('sign_board_a', 1.25, 0, 3.05, 1), onWall('awning_cloth_b', 1.25, 0, 2.75, 1),
      onWall('window_box_herbs_a', 3.75, 0, 1.5, 1), onWall('awning_cloth_c', 3.75, 0, 3.15, 1), onWall('awning_plank_a', 6.25, 0, 2.8, 1),
      onWall('awning_cloth_a', 8.75, 0, 2.75, 1),
      // wall_base pieces at the plinth cap's front edge (0.48 up, 0.26 out)
      ...[['firewood_a', -8.75], ['bench_a', -6.25], ['firewood_b', -3.75], ['ivy_a', -1.85], ['ivy_c', 1.25], ['bench_b', 3.75], ['ivy_a', 8.15], ['ivy_b', 11.25]]
        .map(([m, x]) => onWall(m as string, x as number, 0.26, 0.48, 1)),
      // downpipes at the wall ends' feet (normally the corner_base of an outside corner)
      ground('downpipe_a', -10.5, 0.3, 180), ground('downpipe_barrel_a', 15.6, 0.3, 180), ground('downpipe_jetty_a', 17.1, 0.3, 180),
    ],
    lights: [], actors: [{ id: 'hero', model: 'own:figure_vanguard_medium', at: [-0.2, 2.2], face: 15, do: { type: 'idle' as const } }],
  },
  attachments_house: {
    name: 'attachments_house', size: [44, 32], base: 'grass', focus: [0.5, 0], time: 'day', times: { day: DAY, dusk: DUSK },
    regions: [{ mat: 'cobble', rect: [-16, 5.2, 16, 9], jitter: 0.25 }],
    props: [...decorate(TWO, { seed: 0 }), ...decorate(ONE, { seed: 2 }),
      // across the lane between the houses: ONE's left wall (x 2.0) to TWO's right wall (x -0.5)
      { m: 'own:laundry_line_a', p: [2.0, -1.4], y: 3.2, r: 90 }, { m: 'own:bunting_a', p: [2.0, 1.6], y: 3.4, r: 90 }],
    lights: [], actors: [{ id: 'hero', model: 'own:figure_vanguard_medium', at: [1.0, 6.2], face: 15, do: { type: 'idle' as const } }],
  },
};
