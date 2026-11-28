// Ground wear for the town generator. town.ts calls wearPieces()
// once, after ground, door aprons and fields and before water and the dressing, so props sit on top.
// Decals only (a few mm proud of the tiles), in big soft masses with most cells left plain:
// - worn earth beyond every door's apron (one patch per door, however many slices it has);
// - setts worn smooth only as tracks (ground_wear_smooth_a, one 2.5 length each): two wheel ruts
//   along each straight street run, in tracks of 4 to 9 lengths with gaps between, and a worn path
//   from a few street doors out to the nearer rut. Never a single worn length on its own;
// - puddles on about one path cell in six;
// - grass in the joints where paving meets a house wall with no door near, and along the foot of
//   the town wall on its town side where there's paving;
// - straw now and then on the square;
// No gutter: a centre-line gutter read as a road marking head-on (CRITIQUE.md section 3).
import type { Prop } from '../families/houses/scenes';
import { BAY, rng, type V2 } from './types';

/** doors: each door's apron position (the door slice origin) and turn (degrees, as the slice).
 *  wallLine: the town wall's run as polylines (outer face line). */
export type WearLayout = { W: number; H: number; X: number; Z: number; kinds: string[]; seed: number; houseCells: Set<number>; doors: { p: V2; r: number }[]; wallLine?: V2[][] };

const PAVED = new Set(['street', 'path', 'square', 'trans']);
const DIRS: V2[] = [[0, -1], [1, 0], [0, 1], [-1, 0]];

// Keep every R() draw this function has always made (ruts draw from their own stream, T): later passes share R,
// so dropping a draw here reshuffles every tree and prop placed after wear and spoils before/after comparisons.
export function wearPieces(L: WearLayout, R: () => number): Prop[] {
  const { W, H, X, Z, kinds, houseCells } = L, out: Prop[] = [];
  const put = (m: string, p: V2, r = 0) => out.push({ m: `own:${m}`, p, r, g: 'wear' });
  const ix = (x: number, y: number) => (x < 0 || y < 0 || x >= W || y >= H ? -1 : y * W + x);
  const kindAt = (x: number, y: number) => { const i = ix(x, y); return i < 0 ? null : kinds[i]; };
  const cellAt = (p: V2): [number, number] => [Math.floor((p[0] - X) / BAY), Math.floor((p[1] - Z) / BAY)];
  const centre = (x: number, y: number): V2 => [X + (x + 0.5) * BAY, Z + (y + 0.5) * BAY];

  // doors: group slices of one door (within 1.6 of each other), one worn patch per door, centred
  // 1.9 out from the wall (just past the apron's 1.3)
  const doors: { p: V2; r: number }[] = [];
  for (const d of L.doors) {
    const g = doors.find((e) => Math.hypot(e.p[0] - d.p[0], e.p[1] - d.p[1]) < 1.6 && e.r === d.r);
    if (g) g.p = [(g.p[0] + d.p[0]) / 2, (g.p[1] + d.p[1]) / 2]; else doors.push({ p: [...d.p] as V2, r: d.r });
  }
  for (const d of doors) {
    const th = (d.r * Math.PI) / 180, out_: V2 = [-Math.sin(th), -Math.cos(th)];   // a slice's outward (its local -Z)
    put(R() < 0.5 ? 'ground_wear_dirt_a' : 'ground_wear_dirt_b', [d.p[0] + out_[0] * 1.9, d.p[1] + out_[1] * 1.9], d.r + (R() - 0.5) * 30);
  }
  const nearDoor = (p: V2, r = 2.6) => L.doors.some((d) => Math.hypot(d.p[0] - p[0], d.p[1] - p[1]) < r);

  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const k = kindAt(x, y);
    if (!k || !PAVED.has(k)) continue;
    const c = centre(x, y);
    // the draws the old per-cell smooth wear made, kept so everything generated after wear.ts is
    // unchanged (ruts and door paths below use their own stream, T)
    if (k === 'street') {
      const ew = kindAt(x - 1, y) === 'street' && kindAt(x + 1, y) === 'street', ns = kindAt(x, y - 1) === 'street' && kindAt(x, y + 1) === 'street';
      if ((ew !== ns) && R() < 0.33) { R(); R(); }
    }
    if (k === 'path' && R() < 1 / 6) put(`path_puddle_${'abc'[Math.floor(R() * 3)]}`, [c[0] + (R() - 0.5) * 1.0, c[1] + (R() - 0.5) * 1.0], R() * 360);
    if (k === 'square' && R() < 0.08) put('ground_straw_a', [c[0] + (R() - 0.5), c[1] + (R() - 0.5)], R() * 360);
    // joint grass along a house wall: the paved cell's side that meets a house, with no door near
    DIRS.forEach(([dx, dz]) => {
      const j = ix(x + dx, y + dz);
      if (j < 0 || !houseCells.has(j)) return;
      const e: V2 = [c[0] + dx * 1.15, c[1] + dz * 1.15];
      if (nearDoor(e) || R() < 0.4) return;
      put(R() < 0.5 ? 'ground_joint_grass_a' : 'ground_joint_grass_b', e, dx === 0 ? 0 : 90);
    });
  }
  const T = rng(L.seed * 7919 + 101);   // the tracks' own stream
  // wheel ruts: a street band is a run of 2-6 street cells across it, the same span for 4+ cells
  // along it. The ruts follow the two cells either side of the band's middle (2.5 apart), as tracks
  // of 4-9 lengths with gaps of 2-4; never over the bridge (a column or row that has river cells).
  const hasRiverCol = (x: number) => [...Array(H).keys()].some((y) => kindAt(x, y) === 'river');
  const hasRiverRow = (y: number) => [...Array(W).keys()].some((x) => kindAt(x, y) === 'river');
  const rutCells = new Set<number>();
  const span = (x: number, y: number, ew: boolean): [number, number] | null => {   // the band across (x, y): first cell, width
    if (kindAt(x, y) !== 'street') return null;
    let a = ew ? y : x; while ((ew ? kindAt(x, a - 1) : kindAt(a - 1, y)) === 'street') a--;
    let n = 0; while ((ew ? kindAt(x, a + n) : kindAt(a + n, y)) === 'street') n++;
    return n >= 2 && n <= 8 ? [a, n] : null;
  };
  for (const ew of [true, false]) {
    const len = ew ? W : H, wid = ew ? H : W, seen = new Set<string>();
    for (let u0 = 0; u0 < wid; u0++) for (let t0 = 0; t0 < len; t0++) {
      const s0 = ew ? span(t0, u0, true) : span(u0, t0, false);
      if (!s0 || seen.has(`${t0},${s0}`)) continue;
      // the run along the band with the same span, off the bridge
      let t1 = t0;
      while (t1 < len) {
        const s1 = ew ? span(t1, u0, true) : span(u0, t1, false);
        if (!s1 || s1[0] !== s0[0] || s1[1] !== s0[1] || (ew ? hasRiverCol(t1) : hasRiverRow(t1))) break;
        seen.add(`${t1},${s0}`); t1++;
      }
      if (t1 - t0 < 4 || t1 - t0 <= s0[1]) { seen.add(`${t0},${s0}`); continue; }
      // a main street 7+ wide has a dressed middle row (gen/streetrib.ts): the ruts run either side of it
      const lanes = s0[1] >= 7 ? [s0[0] + Math.floor(s0[1] / 2) - 2, s0[0] + Math.floor(s0[1] / 2) + 2] : [s0[0] + Math.floor((s0[1] - 1) / 2), s0[0] + Math.floor((s0[1] - 1) / 2) + 1];
      for (const ln of lanes) {
        let t = t0 + Math.floor(T() * 2);
        while (t1 - t >= 4) {
          const run = Math.min(t1 - t, 4 + Math.floor(T() * 6));
          const end = t1 - t - run < 4 ? t1 : t + run;
          for (let k = t; k < end; k++) {
            const [cx, cy] = ew ? [k, ln] : [ln, k];
            put('ground_wear_smooth_a', centre(cx, cy), ew ? 0 : 90); rutCells.add(cy * W + cx);
          }
          t = end + 2 + Math.floor(T() * 3);
        }
      }
    }
  }
  // door paths: from a street door's apron (1.3 out) straight to the nearer rut, about one street
  // door in three and no two within 7.5, only where the rut runs past; worn earth is skipped there
  const pathDoors: V2[] = [];
  for (const d of doors) {
    const th = (d.r * Math.PI) / 180, o: V2 = [-Math.sin(th), -Math.cos(th)];
    if (Math.abs(o[0]) > 0.1 && Math.abs(o[1]) > 0.1) continue;     // square to the grid only
    const a: V2 = [d.p[0] + o[0] * 1.3, d.p[1] + o[1] * 1.3];
    const [ax, ay] = cellAt([a[0] + o[0] * 0.1, a[1] + o[1] * 0.1]);
    if (kindAt(ax, ay) !== 'street' || T() > 0.4 || pathDoors.some((q) => Math.hypot(q[0] - a[0], q[1] - a[1]) < 7.5)) continue;
    // walk out cell by cell, over street only, to the first rut cell
    let hit: [number, number] | null = null;
    for (let s = 0; s < 4 && !hit; s++) {
      const cx = ax + Math.round(o[0]) * s, cy = ay + Math.round(o[1]) * s;
      if (kindAt(cx, cy) !== 'street') break;
      if (rutCells.has(cy * W + cx)) hit = [cx, cy];
    }
    if (!hit) continue;
    const rc = centre(hit[0], hit[1]), along = Math.abs(o[0]) > 0.5 ? 0 : 1;
    const len = Math.abs(rc[along] - a[along]) + 0.25;                     // to just past the rut's near edge
    if (len < 1.0) continue;
    const mid: V2 = along === 0 ? [a[0] + o[0] * len / 2, d.p[1]] : [d.p[0], a[1] + o[1] * len / 2];
    out.push({ m: 'own:ground_wear_smooth_a', p: mid, r: along === 0 ? 0 : 90, s: [len / 2.5, 1, 1], g: 'wear' });
    pathDoors.push(a);
  }
  // joint grass at the town wall's inner foot (the plinth reaches 1.72 inside the outer face line;
  // the town side is right of travel), where that ground is paved
  for (const line of L.wallLine ?? []) {
    for (let i = 0; i + 1 < line.length; i++) {
      const [a, b] = [line[i], line[i + 1]], len = Math.hypot(b[0] - a[0], b[1] - a[1]);
      if (len < 0.1) continue;
      const u: V2 = [(b[0] - a[0]) / len, (b[1] - a[1]) / len], inw: V2 = [-u[1], u[0]];
      for (let t = 1.25; t < len; t += BAY) {
        const p: V2 = [a[0] + u[0] * t + inw[0] * 1.85, a[1] + u[1] * t + inw[1] * 1.85];
        const [cx, cy] = cellAt(p), k = kindAt(cx, cy);
        if (!k || !PAVED.has(k) || R() < 0.3) continue;
        put(R() < 0.5 ? 'ground_joint_grass_a' : 'ground_joint_grass_b', p, (Math.atan2(-u[1], u[0]) * 180) / Math.PI);
      }
    }
  }
  // no worn earth on a door that has a worn cobble path
  return out.filter((p) => !(/ground_wear_dirt/.test(p.m) && pathDoors.some((q) => Math.hypot(q[0] - p.p[0], q[1] - p.p[1]) < 1.0)));
}
