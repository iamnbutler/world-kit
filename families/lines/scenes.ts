// Scenes for the lines family. Add scenes here; they appear in the viewer's
// scene list (?scene=<name>). Helpers: ../kitscene (ground, onWall, sheet, DAY, DUSK).
//
// lineRun() fills a path the way a generator should (see families/lines/README.md): spans
// centred in each 2.5 slot, the corner piece on every turn, an end piece on each open end,
// posts at chosen joints, a gate in place of a chosen span. Outside is on the LEFT of travel
// (x right, z toward the camera): walk a closed loop clockwise as seen from above to put the
// outside outward.
import type { Prop, SceneDesc } from '../houses/scenes';
import { DAY, DUSK, ground, sheet } from '../../rig/src/kitscene';
import { inland } from '../../gen/water';

type V2 = [number, number];
const deg = (rad: number) => (rad * 180) / Math.PI;
const yawOf = (dx: number, dz: number) => Math.atan2(-dz, dx);                 // rotation.y turning local +x onto (dx, dz)
const rot = (th: number, [x, z]: V2): V2 => [x * Math.cos(th) + z * Math.sin(th), -x * Math.sin(th) + z * Math.cos(th)];
const near = (a: V2, b: V2) => Math.abs(a[0] - b[0]) < 1e-3 && Math.abs(a[1] - b[1]) < 1e-3;

type Kind = 'fence' | 'fence_rail' | 'lowwall' | 'hedge' | 'townwall';
type RunOpts = { closed?: boolean; posts?: number[]; gates?: Record<number, string>; skip?: number[]; seed?: number; g?: string };
/** Pieces along a path of axis-aligned or diagonal segments whose lengths are multiples of 1.25. */
export function lineRun(kind: Kind, path: V2[], o: RunOpts = {}): Prop[] {
  const out: Prop[] = [], g = o.g ?? `${kind}-${path[0].join(',')}`;
  const pts = o.closed ? [...path, path[0]] : path;
  const VAR = ['a', 'b', 'a', 'c', 'a', 'a', 'b', 'c'];
  let slot = 0;
  const put = (m: string, p: V2, r: number) => out.push({ ...ground(m, p[0], p[1], deg(r)), g });
  for (let i = 0; i < pts.length - 1; i++) {
    const [a, b] = [pts[i], pts[i + 1]], L = Math.hypot(b[0] - a[0], b[1] - a[1]);
    const u: V2 = [(b[0] - a[0]) / L, (b[1] - a[1]) / L], th = yawOf(u[0], u[1]);
    let t = 0;
    while (t < L - 0.01) {
      const w = L - t >= 2.5 - 0.01 ? 2.5 : 1.25;
      const c: V2 = [a[0] + u[0] * (t + w / 2), a[1] + u[1] * (t + w / 2)];
      const gate = o.gates?.[slot];
      if (o.skip?.includes(slot)) {
        // an opening with no gate: close the run on both sides of it with end pieces (piers for a
        // low wall, clipped ends for a hedge), unless a corner, the run's own end or another
        // opening is already there
        const skipped = (k: number) => o.skip!.includes(k);
        if (t > 0.01 && !skipped(slot - 1)) put(`${kind}_end_a`, [a[0] + u[0] * t, a[1] + u[1] * t], th);
        if (t + w < L - 0.01 && !skipped(slot + 1)) put(`${kind}_end_a`, [a[0] + u[0] * (t + w), a[1] + u[1] * (t + w)], th);
      }
      else if (gate) {   // a gate wider than its slot (the town gatehouse, 5.0) takes the next slot too
        const wide = gate === 'gate_townwall_a';
        put(gate, wide ? [c[0] + u[0] * 1.25, c[1] + u[1] * 1.25] : c, th);
        if (wide) { t += w; slot++; }
      }
      else put(w === 2.5 ? `${kind}_span_${VAR[(slot + (o.seed ?? 0)) % VAR.length]}` : `${kind}_span_short_a`, c, th);
      t += w; slot++;
      const j: V2 = [a[0] + u[0] * t, a[1] + u[1] * t];
      if (o.posts?.includes(slot) && t < L - 0.01) put(`${kind}_post_a`, j, th);
    }
  }
  // corners: each corner piece can sit two ways; use the piece and turn that map its legs onto the runs
  const n = pts.length, verts = o.closed ? [...Array(n - 1).keys()] : [...Array(n - 2).keys()].map((k) => k + 1);
  const unit = (from: V2, to: V2): V2 => { const l = Math.hypot(to[0] - from[0], to[1] - from[1]); return [(to[0] - from[0]) / l, (to[1] - from[1]) / l]; };
  for (const i of verts) {
    const v = pts[i], back = unit(v, pts[i === 0 ? n - 2 : i - 1]), fwd = unit(v, pts[i + 1]);
    // each leg is [direction away from the corner, its outer-face normal], in the piece's frame
    const outN = (travel: V2) => rot(yawOf(travel[0], travel[1]), [0, -1]);
    const legs: [V2, V2][] = [[back, outN([-back[0], -back[1]])], [fwd, outN(fwd)]];
    const fits: [string, [V2, V2], [V2, V2]][] = [['corner_out', [[-1, 0], [0, -1]], [[0, 1], [1, 0]]], ['corner_in', [[1, 0], [0, -1]], [[0, -1], [1, 0]]]];
    const hit = fits.flatMap(([m, la, lb]) => [[legs[0], legs[1]], [legs[1], legs[0]]].map(([A, B]) => {
      const th = yawOf(la[0][0] * A[0][0], la[0][0] * A[0][1]);   // the turn that sends leg la (along ±x) onto A
      const ok = near(rot(th, la[1]), A[1]) && near(rot(th, lb[0]), B[0]) && near(rot(th, lb[1]), B[1]);
      return ok ? { m, th } : null;
    })).find(Boolean);
    // only the town wall has distinct inside and outside corners; the others use one piece for both
    if (hit) put(kind === 'townwall' ? `${kind}_${hit.m}_a` : `${kind}_corner_a`, v, hit.th);
  }
  if (!o.closed) {   // the run's own ends (none where the end slot is an opening: nothing to close there)
    const last = slot - 1;
    if (!o.skip?.includes(0)) put(`${kind}_end_a`, pts[0], yawOf(pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]));
    if (!o.skip?.includes(last)) put(`${kind}_end_a`, pts[n - 1], yawOf(pts[n - 2][0] - pts[n - 1][0], pts[n - 2][1] - pts[n - 1][1]));
  }
  return out;
}

const all = (k: string, extra: string[] = []) => [`${k}_span_a`, `${k}_span_b`, `${k}_span_c`, `${k}_span_short_a`, `${k}_post_a`, `${k}_end_a`, ...(k === 'townwall' ? [`${k}_corner_out_a`, `${k}_corner_in_a`] : [`${k}_corner_a`]), ...extra];
const scene = (name: string, props: Prop[], size: V2 = [44, 40], focus: V2 = [0, 0]): SceneDesc => ({
  name, size, base: 'grass', focus, time: 'day', times: { day: DAY, dusk: DUSK }, regions: [], props, lights: [],
  actors: [{ id: 'hero', model: 'own:figure_vanguard_medium', at: [focus[0] - 2, focus[1] + 3], face: 15, do: { type: 'idle' as const } }],
});

// Water gate, moat and drawbridge: a wall along X (outside to the north) crossing a
// river (x cx +-2.5) on its water gate, a moat outside it, the gatehouse with its drawbridge down.
function waterGate(cx: number, z0: number): { props: Prop[]; water: { rect: [number, number, number, number] }[] } {
  const g = 'water-gate', P: Prop[] = [];
  const put = (m: string, x: number, z: number, r: number) => P.push({ ...ground(m, x, z, r), g });
  put('gate_townwall_water_a', cx, z0, 0);
  put('townwall_span_a', cx - 5, z0, 0); put('townwall_span_b', cx + 5, z0, 0); put('townwall_span_c', cx + 12.5, z0, 0);
  put('gate_townwall_a', cx + 8.75, z0, 0); put('gate_townwall_doors_a', cx + 8.75, z0, 0); put('gate_townwall_drawbridge_a', cx + 8.75, z0, 0);
  // the moat: its scarp along the wall side, its counterscarp beyond, the river's banks south of the wall
  for (const x of [cx - 5, cx + 3.75, cx + 6.25, cx + 11.25, cx + 13.75 - 1.25]) put(x === cx + 3.75 || x === cx + 12.5 ? 'townwall_moat_edge_short_a' : 'townwall_moat_edge_a', x, z0 - 1.25, 180);
  for (const x of [cx - 5, cx + 5, cx + 12.5]) put('townwall_moat_edge_a', x, z0 - 6.25, 0);
  put('townwall_moat_edge_a', cx + 8.75, z0 - 6.25, 0);
  for (let z = z0 + 1.25; z < z0 + 12; z += 2.5) { put('edge_bank_a', cx - 2.5, z, 90); put('edge_bank_b', cx + 2.5, z, -90); }
  return { props: P, water: [inland({ rect: [cx - 2.5, z0 - 16, cx + 2.5, z0 + 12] }, 0.7, [0, 0.3]), inland({ rect: [cx - 6.25, z0 - 6.25, cx - 2.5, z0 - 1.25] }), inland({ rect: [cx + 2.5, z0 - 6.25, cx + 13.75, z0 - 1.25] })] };
}
const WG = [waterGate(-6, 0)];
export const scenes: Record<string, SceneDesc> = {
  'water-gate': {
    name: 'water-gate', size: [48, 48], base: 'grass', focus: [0, 0], time: 'day', times: { day: DAY, dusk: DUSK }, regions: [], lights: [], groundY: -0.08,
    props: WG.flatMap((w) => w.props), water: WG.flatMap((w) => w.water),
    actors: [{ id: 'hero', model: 'own:figure_vanguard_medium', at: [-2, 4], face: 160, do: { type: 'idle' as const } }],
  },
  // every piece on its own, outer faces toward the default camera
  lines: sheet('lines', [all('fence', ['gate_fence_a', 'gate_fence_wicket_a']), all('fence_rail', ['gate_fence_rail_a']), all('lowwall', ['gate_lowwall_a']), all('hedge', ['gate_hedge_a'])], { dx: 3, dz: 4 }),
  townwall: sheet('townwall', [
    ['townwall_span_a', 'townwall_span_b', 'townwall_span_c', ['townwall_span_short_a', 3], 'townwall_post_a', 'townwall_end_a'],
    [['townwall_corner_out_a', 5], ['townwall_corner_in_a', 5], ['townwall_tower_a', 6], 'gate_townwall_a'],
    [['townwall_stair_l', 9], 'townwall_stair_r'],
  ], { dx: 4, dz: 9 }),
  // assembled runs: a fenced yard with an inside corner and a gate, a walled garden, a hedge
  // lane with posts and an arch, all seen together
  'lines-runs': scene('lines-runs', [
    ...lineRun('fence', [[-14, -10], [-4, -10], [-4, -5], [-9, -5], [-9, 0], [-14, 0]], { closed: true, gates: { 6: 'gate_fence_a' }, posts: [2] }),
    ...lineRun('lowwall', [[1, -10], [11, -10], [11, 0], [1, 0]], { closed: true, gates: { 6: 'gate_lowwall_a' }, posts: [2, 10] }),
    ...lineRun('hedge', [[-14, 4], [-1.5, 4], [-1.5, 9]], { gates: { 2: 'gate_hedge_a' }, posts: [1, 4] }),
    ...lineRun('fence', [[2, 6], [9.5, 6]], { seed: 3 }),
    ...lineRun('fence_rail', [[11, -12], [18.5, -12], [18.5, -4.5], [11, -4.5]], { closed: true, gates: { 7: 'gate_fence_rail_a' }, posts: [2, 5] }),
    ...lineRun('lowwall', [[2, 9], [7, 9], [7, 12.75]], { seed: 2 }),
  ], [44, 40], [-1.5, -1]),
  // the town wall: an L with an outside and an inside turn, a tower over a joint, the gatehouse
  'townwall-run': scene('townwall-run', [
    ...lineRun('townwall', [[-15, 5], [-15, -10], [0, -10], [0, -5], [12.5, -5]], { gates: { 15: 'gate_townwall_a' }, posts: [8, 10] }),
    { ...ground('townwall_tower_a', -15, -2.5, deg(yawOf(0, -1))), g: 'tw-tower' },
    { ...ground('gate_townwall_doors_open_a', 5, -5, 0), g: 'tw-doors' },
    { ...ground('townwall_stair_l', -6.25, -10, 0), g: 'tw-stair' },
  ], [52, 44], [-2, -2]),
};
