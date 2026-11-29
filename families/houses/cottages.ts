// Cottage builders: one-storey village homes of cob or rubble, with no timber frame showing. They keep the kit's
// storey (3.30), its 40° roofs and its bay grid, so every roof, dormer, chimney and attachment fits; the walls come
// from a wall set (wall_cob_*, wall_rubble_*) instead of frame + infill + plinth.
import type { Prop } from './scenes';
import { STOREY, roofApex, wallTop } from './builders';

export type CottageSet = 'cob' | 'rubble' | 'board';
/** Wall segments, left to right as seen from outside: 'solid' | 'window' | 'window_b' (off-centre, lower) | 'blocked'
 *  (a window filled in) | 'half' (1.25 solid) | 'dl' 'dm' 'dr' (door slices, 1.25 each, with their plank leaves). */
export type CottageWalls = { front: string[]; right: string[]; back: string[]; left: string[] };
export type CottageOpt = {
  set?: CottageSet;
  /** 'thatch' or 'tile' (a style's tile drawing: slate, stone slate via the swatch's r=). */
  finish?: 'thatch' | 'tile';
  hip?: 'left' | 'right' | 'both';
  /** an outside chimney stack on an end wall */
  stack?: 'left' | 'right';
  /** a ridge chimney at this x from the centre */
  chimney?: number;
  /** a sagging ridge: the strip index (from the left) where a sag_l, sag_r pair starts (thatch s50 only) */
  sag?: number;
  /** a catslide: the back slope carried on over an outshot 2.5 deep of low walls (cob only); back lists the outshot's
   *  back wall between its corners, in low segments ('low' | 'lowwin' | 'lowdoor' | 'lowhalf'); walls.back is unused */
  catslide?: { back: string[] };
  /** eyebrow dormers (dormer_eyebrow_s50_a) on the front slope, at these x from the centre: a storey and a half (thatch, span 5.0) */
  dormers?: number[];
  /** a porch with benches (porch_bench_a) over the front door */
  porch?: boolean;
  /** a bread oven (oven_bread_a) on an end wall, toward the front beside the stack */
  oven?: 'left' | 'right';
  /** a style and swatch, as a key suffix: 'thatch_pink~p=bone:plaster3' */
  style?: string;
  vary?: number;
  lit?: boolean;
  g?: string;
};

const W: Record<string, number> = { dl: 1.25, dm: 1.25, dr: 1.25, half: 1.25, lowhalf: 1.25 };
const LOW_PIECE: Record<string, string> = { low: 'wall_low_cob_a', lowwin: 'wall_low_cob_window_a', lowdoor: 'wall_low_cob_door_a', lowhalf: 'wall_low_cob_half_a' };
const segW = (ss: string[]) => ss.reduce((a, s) => a + (W[s] ?? 2.5), 0);

const PIECES: Record<CottageSet, { solid: string[]; window: string; window_b: string; blocked: string; half: string; door: string; corner: string }> = {
  cob: { solid: ['wall_cob_a', 'wall_cob_b'], window: 'wall_cob_window_a', window_b: 'wall_cob_window_b', blocked: 'wall_cob_blocked_a', half: 'wall_cob_half_a', door: 'wall_cob_door_', corner: 'wall_corner_out_cob_a' },
  board: { solid: ['wall_board_a'], window: 'wall_board_window_a', window_b: 'wall_board_window_a', blocked: 'wall_board_a', half: 'wall_board_half_a', door: 'wall_board_door_', corner: 'wall_corner_out_board_a' },
  rubble: { solid: ['wall_rubble_a', 'wall_rubble_b'], window: 'wall_rubble_window_a', window_b: 'wall_rubble_window_a', blocked: 'wall_rubble_blocked_a', half: 'wall_rubble_half_a', door: 'wall_rubble_door_', corner: 'wall_corner_out_rubble_a' },
};

/** A straight run of a wall set from (x0, z) along dir, turned r (as builders.wallRun). */
export function setRun(set: CottageSet, x0: number, z: number, segs: string[], o: { dir: [number, number]; r: number; g: string; vary?: number; h?: number; lit?: boolean }): Prop[] {
  const P = PIECES[set], [dx, dz] = o.dir, out: Prop[] = [];
  const at = (m: string, d: number, y = 0): Prop => ({ m: `own:${m}`, p: [x0 + dx * d, z + dz * d], y: (o.h ?? 0) + y, r: o.r, g: o.g });
  // lit windows: two of every three glow at dusk (the built-in glazing takes a lit pane at the hole's bottom centre)
  const th = (o.r * Math.PI) / 180, ox = -Math.sin(th), oz = -Math.cos(th);
  let wi = o.vary ?? 0;
  const lit = (pane: string, d: number, sill: number) => {
    if (!o.lit || wi++ % 3 === 2) return;
    const q = at(pane, d, sill);
    out.push({ ...q, when: 'dusk', pl: [q.p[0] + ox * 0.5, (q.y ?? 0) + 0.5, q.p[1] + oz * 0.5] });
  };
  let d = 0, k = o.vary ?? 0;
  for (const s of segs) {
    const w = W[s] ?? 2.5, c = d + w / 2;
    if (LOW_PIECE[s]) { if (set !== 'cob') throw new Error('setRun: low walls are cob only'); out.push(at(LOW_PIECE[s], c)); if (s === 'lowwin') lit('window_low_lit_a', c, 1.10); }
    else if (/^d[lmr]$/.test(s)) out.push(at(P.door + s[1], c), at('door_plank_' + s[1], c));
    else if (s === 'half') out.push(at(P.half, c));
    else if (s === 'window' || s === 'window_b' || s === 'blocked') {
      out.push(at(P[s], c));
      // wall_cob_window_b's hole is 0.35 right of the bay centre seen from outside (along the run) and 0.15 lower
      if (s === 'window') lit('window_small_lit_a', c, 1.5);
      if (s === 'window_b') set === 'cob' ? lit('window_small_lit_a', c + 0.35, 1.35) : lit('window_small_lit_a', c, 1.5);
    }
    else out.push(at(P.solid[k++ % P.solid.length], c));
    d += w;
  }
  return out;
}

/** A one-storey cottage on a footprint of its walls plus 1.25 at each corner, centred at (cx, cz), front +Z. */
export function cottage(cx: number, cz: number, walls: CottageWalls, opt: CottageOpt = {}): Prop[] {
  const set = opt.set ?? 'cob', P = PIECES[set], C = 1.25;
  const w = segW(walls.front) + 2 * C, d = segW(walls.right) + 2 * C;
  if (segW(walls.back) + 2 * C !== w || segW(walls.left) + 2 * C !== d) throw new Error('cottage: opposite walls differ in length');
  const g = opt.g ?? `cottage@${cx},${cz}`, v = opt.vary ?? 0;
  const cs = opt.catslide, R = 2.5;   // R: the outshot's reach behind the back wall
  if (cs && (set !== 'cob' || d !== 5 || opt.hip)) throw new Error('cottage: a catslide is for a cob cottage of span 5.0 with gable ends');
  if (cs && segW(cs.back) + 2 * C !== w) throw new Error('cottage: the outshot\'s back wall does not fit');
  const zb = cz - d / 2 - (cs ? R : 0);   // the back of the footprint
  const out: Prop[] = [
    ...setRun(set, cx - w / 2 + C, cz + d / 2, walls.front, { dir: [1, 0], r: 180, g, vary: v, lit: opt.lit }),
    ...setRun(set, cx + w / 2, cz + d / 2 - C, cs ? [...walls.right, 'half', 'lowhalf'] : walls.right, { dir: [0, -1], r: -90, g, vary: v + 1, lit: opt.lit }),
    ...setRun(set, cx + w / 2 - C, zb, cs ? cs.back : walls.back, { dir: [-1, 0], r: 0, g, vary: v + 2, lit: opt.lit }),
    ...setRun(set, cx - w / 2, zb + C, cs ? ['lowhalf', 'half', ...walls.left] : walls.left, { dir: [0, 1], r: 90, g, vary: v + 3, lit: opt.lit }),
    ...([[1, 1, -90], [-1, 1, 180]] as const).map(([sx, sz, r]): Prop => ({ m: `own:${P.corner}`, p: [cx + sx * w / 2, cz + sz * d / 2], r, g })),
    ...([[-1, 90], [1, 0]] as const).map(([sx, r]): Prop => ({ m: `own:${cs ? 'wall_corner_out_low_cob_a' : P.corner}`, p: [cx + sx * w / 2, zb], r, g })),
    { m: `core:${(w - 0.6).toFixed(2)}x${(STOREY.ground - 0.1).toFixed(2)}x${(d - 0.6).toFixed(2)}`, p: [cx, cz], g },
    // the outshot's dark core, inside its low walls (their inner face 0.3 in from the back) and into the main core
    ...(cs ? [{ m: `core:${(w - 0.6).toFixed(2)}x2.10x${R.toFixed(2)}`, p: [cx, zb + 0.3 + R / 2] as [number, number], g }] : []),
  ];
  const finish = opt.finish ?? 'thatch', fam = finish === 'thatch' ? 'roof_thatch40' : 'roof_gable40';
  const S = d === 5 ? 's50' : d === 7.5 ? 's75' : null;
  if (!S) throw new Error('cottage: span must be 5.0 or 7.5');
  const RT = wallTop(1);
  const hipL = opt.hip === 'both' || opt.hip === 'left', hipR = opt.hip === 'both' || opt.hip === 'right';
  const inL = hipL ? d / 2 : C, inR = hipR ? d / 2 : C;
  const VAR = ['', '_b', '_c'];
  if ((w - inL - inR) % 2.5 !== 0) throw new Error('cottage: with these hips the strips do not fill the roof (a 5.0 span hips both ends or neither)');
  const xs: number[] = [];
  for (let x = cx - w / 2 + inL + 1.25; x < cx + w / 2 - inR; x += 2.5) xs.push(x);
  if (opt.sag !== undefined && opt.sag + 1 >= xs.length) throw new Error('cottage: a sag needs two strips from opt.sag');
  xs.forEach((x, k) => {
    let m = cs ? `${fam}_s50_catslide_strip` : `${fam}_${S}_strip${VAR[(k + v) % 3]}`;
    if (opt.sag !== undefined && !cs && finish === 'thatch' && S === 's50' && (k === opt.sag || k === opt.sag + 1)) m = `${fam}_${S}_strip_sag_${k === opt.sag ? 'l' : 'r'}`;
    out.push({ m: `own:${m}`, p: [x, cz], y: RT, r: 180, g });
  });
  // a cob cottage's gable is plain plaster (gable_cob_*), a rubble one rubble (gable_rubble_*)
  const end = set === 'cob' ? (finish === 'thatch' ? `gable_cob_${S}_a` : `${fam}_${S}_end`)
    : set === 'board' ? (S === 's50' ? (finish === 'thatch' ? 'gable_board_thatch_s50_a' : 'gable_board_s50_a') : `${fam}_${S}_end`)
    : S === 's50' ? (finish === 'thatch' ? 'gable_rubble_thatch_s50_a' : 'gable_rubble_s50_a') : finish === 'tile' ? 'gable_rubble_s75_a' : `${fam}_${S}_end`;
  out.push({ m: `own:${cs ? `${fam}_s50_catslide_end_r` : hipR ? `${fam}_${S}_hip` : end}`, p: [cx + w / 2, cz], y: RT, r: 0, g });
  out.push({ m: `own:${cs ? `${fam}_s50_catslide_end_l` : hipL ? `${fam}_${S}_hip` : end}`, p: [cx - w / 2, cz], y: RT, r: 180, g });
  if (opt.stack) {
    const sx = opt.stack === 'right' ? 1 : -1;
    out.push({ m: 'own:chimney_gable_s50_a', p: [cx + sx * w / 2, cz], r: sx > 0 ? -90 : 90, g });
  }
  for (const x of opt.dormers ?? []) {
    if (finish !== 'thatch' || S !== 's50') throw new Error('cottage: eyebrow dormers are for a 5.0 thatch roof');
    out.push({ m: 'own:dormer_eyebrow_s50_a', p: [cx + x, cz + d / 2], y: RT, r: 180, g });
  }
  if (opt.porch) {
    let x = cx - w / 2 + C, door: number | null = null;
    for (const sg of walls.front) { if (sg === 'dl') door = x; x += W[sg] ?? 2.5; if (sg === 'dr' && door !== null) { door = (door + x) / 2; break; } }
    if (door === null) throw new Error('cottage: a porch needs a front door');
    out.push({ m: 'own:porch_bench_a', p: [door, cz + d / 2], r: 180, g });
  }
  if (opt.oven) {
    const sx = opt.oven === 'right' ? 1 : -1;
    out.push({ m: 'own:oven_bread_a', p: [cx + sx * w / 2, cz + d / 2 - 0.82], r: sx > 0 ? -90 : 90, g });
  }
  if (opt.chimney !== undefined) out.push({ m: 'own:chimney_stone_ridge_a', p: [cx + opt.chimney, cz], y: RT + roofApex(d, finish), r: 0, g });
  return opt.style ? out.map((p) => (p.m.startsWith('own:') ? { ...p, m: `${p.m}#${opt.style}` } : p)) : out;
}

/** A longhouse: a 5 x 5 cob dwelling and a byre of low walls (2.20) on its right under a lower thatch, the step in
 *  height breaking the 10-long range (camera-and-visibility rule 2). A cruck frame shows on the dwelling's old end
 *  (gable_cruck_s50_a), the hearth smokes through a ridge stack, the cross passage is the byre's front door by the
 *  dwelling. The dwelling's right end wall is the byre's inner end. Front +Z, centred at (cx, cz). */
export function longhouse(cx: number, cz: number, opt: { style?: string; vary?: number; lit?: boolean; g?: string; dwelling?: CottageWalls } = {}): Prop[] {
  const g = opt.g ?? `longhouse@${cx},${cz}`, LOW = 2.2;
  const walls = opt.dwelling ?? { front: ['window_b'], right: ['solid'], back: ['dl', 'dr'], left: ['solid'] };
  const house = cottage(cx - 2.5, cz, walls, { set: 'cob', chimney: 0.6, vary: opt.vary, lit: opt.lit, g });
  const x0 = cx, x1 = cx + 5, zf = cz + 2.5, zb = cz - 2.5;
  const byre: Prop[] = [
    ...setRun('cob', x0, zf, ['lowdoor', 'lowhalf'], { dir: [1, 0], r: 180, g, lit: opt.lit }),
    ...setRun('cob', x1, zf - 1.25, ['lowdoor'], { dir: [0, -1], r: -90, g, lit: opt.lit }),
    ...setRun('cob', x1 - 1.25, zb, ['lowwin', 'lowhalf'], { dir: [-1, 0], r: 0, g, lit: opt.lit }),
    { m: 'own:wall_corner_out_low_cob_a', p: [x1, zf], r: -90, g }, { m: 'own:wall_corner_out_low_cob_a', p: [x1, zb], r: 0, g },
    { m: 'core:4.40x2.10x4.40', p: [x0 + 2.35, cz], g },
    // its roof on the low wall-top: a strip half inside the dwelling (under the dwelling's roof, which stands 1.1 higher
    // all along), a strip, and the far gable
    { m: 'own:roof_thatch40_s50_strip_b', p: [x0, cz], y: LOW, r: 180, g }, { m: 'own:roof_thatch40_s50_strip_c', p: [x0 + 2.5, cz], y: LOW, r: 180, g },
    { m: 'own:gable_cob_s50_a', p: [x1, cz], y: LOW, r: 0, g },
    { m: 'own:gable_cruck_s50_a', p: [cx - 5, cz], r: 90, g },
  ];
  const all = [...house.map((p) => ({ ...p, g })), ...byre];
  return opt.style ? all.map((p) => (p.m.startsWith('own:') && !p.m.includes('#') ? { ...p, m: `${p.m}#${opt.style}` } : p)) : all;
}

// ---------------------------------------------------------------------------------------------- ranges
// A cottage grows: a wing at the back, a cross wing turned to the lane, a lower dairy or byre off one end. range() is
// one rectangular block of a wall set; compose several and a footprint becomes an L, a T or a stepped line.
// - It is built in its own frame (ridge along X, front +Z) and turned and moved into place (at, turn).
// - Height: 'full' (3.30, the kit's storey) or 'low' (2.20). A low range's roof stands 1.1 under a full one's all
//   along, so where it runs into a full range it is simply hidden under it. A full range running into another full
//   range of the same span meets it ridge to ridge, and the slopes make their own valleys (as house4's cross gable).
// - A side is a list of segments, as cottage(); 'gap:<len>' leaves a stretch with no wall (where it meets another
//   range). A corner piece stands where two walled sides meet; an end that is 'into' has no wall and no corner.
// - Ends: 'gable' (the set's gable), 'hip', or 'into:<len>', the strips running on <len> past the end (1.25 into a
//   full range from a low one; span/2 to a same-span ridge).
export type RangeEnd = 'gable' | 'hip' | `into:${number}`;
export type RangeOpt = {
  at: [number, number]; turn?: number; len: number; span: 5 | 7.5; low?: boolean; set?: CottageSet; finish?: 'thatch' | 'tile';
  front: string[]; back: string[]; left?: string[]; right?: string[]; ends?: { left?: RangeEnd; right?: RangeEnd };
  stack?: 'left' | 'right'; chimney?: number; sag?: number; dormers?: number[]; style?: string; vary?: number; lit?: boolean; g?: string;
  /** the weatherboards' colourway (kit.json colourways of wall_board_*): 'tarred', 'white', 'weathered' */
  paint?: string;
};
const LOWMAP: Record<string, string> = { solid: 'low', window: 'lowwin', window_b: 'lowwin', door: 'lowdoor', half: 'lowhalf' };
const segLen = (s: string) => (s.startsWith('gap:') ? Number(s.slice(4)) : W[s] ?? 2.5);
export function range(o: RangeOpt): Prop[] {
  const set = o.set ?? 'cob', P = PIECES[set], C = 1.25, L = o.len, d = o.span, g = o.g ?? `range@${o.at[0]},${o.at[1]}`, v = o.vary ?? 0;
  const eL = o.ends?.left ?? 'gable', eR = o.ends?.right ?? 'gable';
  const intoL = eL.startsWith('into'), intoR = eR.startsWith('into');
  if (o.low && set !== 'cob') throw new Error('range: low walls are cob only');
  const H = o.low ? 2.2 : STOREY.ground;
  const map = (ss: string[]) => (o.low ? ss.map((s) => LOWMAP[s] ?? s) : ss.map((s) => (s === 'door' ? 'dl,dr' : s)).flatMap((s) => s.split(',')));
  const corner = o.low ? 'wall_corner_out_low_cob_a' : P.corner;
  const out: Prop[] = [];
  // a run with gaps: each walled stretch is a setRun from where it starts
  const run = (x0: number, z0: number, segs: string[], dir: [number, number], r: number, k: number) => {
    let t = 0;
    for (const s of map(segs)) {
      if (s.startsWith('gap:')) { t += segLen(s); continue; }
      out.push(...setRun(set, x0 + dir[0] * t, z0 + dir[1] * t, [s], { dir, r, g, vary: v + k + Math.round(t / 2.5), lit: o.lit }));
      t += segLen(s);
    }
    return t;
  };
  const sideLen = L - (intoL ? 0 : C) - (intoR ? 0 : C);
  const chk = (n: string, ss: string[] | undefined, want: number) => { if (ss && Math.abs(ss.reduce((a, s) => a + segLen(s), 0) - want) > 0.01) throw new Error(`range: ${n} wall is ${ss.reduce((a, s) => a + segLen(s), 0)}, wants ${want}`); };
  chk('front', o.front, sideLen); chk('back', o.back, sideLen); chk('left', o.left, d - 2 * C); chk('right', o.right, d - 2 * C);
  const xl = -L / 2 + (intoL ? 0 : C), xr = L / 2 - (intoR ? 0 : C);
  run(xl, d / 2, o.front, [1, 0], 180, 0);
  run(xr, -d / 2, o.back, [-1, 0], 0, 2);
  if (!intoR && o.right) run(L / 2, d / 2 - C, o.right, [0, -1], -90, 1);
  if (!intoL && o.left) run(-L / 2, -d / 2 + C, o.left, [0, 1], 90, 3);
  if (!intoR) out.push({ m: `own:${corner}`, p: [L / 2, d / 2], r: -90, g }, { m: `own:${corner}`, p: [L / 2, -d / 2], r: 0, g });
  if (!intoL) out.push({ m: `own:${corner}`, p: [-L / 2, d / 2], r: 180, g }, { m: `own:${corner}`, p: [-L / 2, -d / 2], r: 90, g });
  out.push({ m: `core:${(L - 0.6).toFixed(2)}x${(H - 0.1).toFixed(2)}x${(d - 0.6).toFixed(2)}`, p: [0, 0], g });
  // the roof on the wall-top plane
  const finish = o.finish ?? 'thatch', fam = finish === 'thatch' ? 'roof_thatch40' : 'roof_gable40', S = d === 5 ? 's50' : 's75';
  const cover = (e: RangeEnd) => (e === 'gable' ? C : e === 'hip' ? d / 2 : -Number(e.slice(5)));
  const xa = -L / 2 + cover(eL), xb = L / 2 - cover(eR);
  if (Math.abs(((xb - xa) / 2.5) - Math.round((xb - xa) / 2.5)) > 0.01) throw new Error(`range: the strips don't fill ${xb - xa}`);
  const n = Math.round((xb - xa) / 2.5), VAR = ['', '_b', '_c'];
  for (let k = 0; k < n; k++) {
    let m = `${fam}_${S}_strip${VAR[(k + v) % 3]}`;
    if (o.sag !== undefined && finish === 'thatch' && S === 's50' && (k === o.sag || k === o.sag + 1)) m = `${fam}_${S}_strip_sag_${k === o.sag ? 'l' : 'r'}`;
    out.push({ m: `own:${m}`, p: [xa + 1.25 + 2.5 * k, 0], y: H, r: 180, g });
  }
  const gableOf = set === 'cob' ? (finish === 'thatch' ? `gable_cob_${S}_a` : `${fam}_${S}_end`)
    : set === 'board' ? (S === 's50' ? (finish === 'thatch' ? 'gable_board_thatch_s50_a' : 'gable_board_s50_a') : `${fam}_${S}_end`)
    : S === 's50' ? (finish === 'thatch' ? 'gable_rubble_thatch_s50_a' : 'gable_rubble_s50_a') : finish === 'tile' ? 'gable_rubble_s75_a' : `${fam}_${S}_end`;
  const endPiece = (e: RangeEnd) => (e === 'hip' ? `${fam}_${S}_hip` : gableOf);
  if (!intoR) out.push({ m: `own:${endPiece(eR)}`, p: [L / 2, 0], y: H, r: 0, g });
  if (!intoL) out.push({ m: `own:${endPiece(eL)}`, p: [-L / 2, 0], y: H, r: 180, g });
  if (o.stack) { const sx = o.stack === 'right' ? 1 : -1; out.push({ m: 'own:chimney_gable_s50_a', p: [sx * L / 2, 0], r: sx > 0 ? -90 : 90, g }); }
  if (o.chimney !== undefined) out.push({ m: 'own:chimney_stone_ridge_a', p: [o.chimney, 0], y: H + roofApex(d, finish), r: 0, g });
  for (const x of o.dormers ?? []) out.push({ m: 'own:dormer_eyebrow_s50_a', p: [x, d / 2], y: H, r: 180, g });
  const placed = placeAt(out, o.at[0], o.at[1], o.turn ?? 0);
  const boards = /^own:(wall_board_|wall_corner_out_board_|gable_board_)/;
  return placed.map((p) => (!p.m.startsWith('own:') ? p : { ...p, m: p.m + (o.style ? `#${o.style}` : '') + (o.paint && boards.test(p.m) ? `!${o.paint}` : '') }));
}
/** Turn a set of props (built round the origin) by deg about Y and move them to (x, z), keeping their group. */
export function placeAt(props: Prop[], x: number, z: number, deg: number): Prop[] {
  const t = (deg * Math.PI) / 180, c = Math.cos(t), s = Math.sin(t);
  const rot = (px: number, pz: number): [number, number] => [px * c + pz * s + x, -px * s + pz * c + z];
  return props.map((p) => ({ ...p, p: rot(p.p[0], p.p[1]), r: (p.r ?? 0) + deg,
    pl: p.pl ? (([a, b]) => [a, p.pl![1], b])(rot(p.pl[0], p.pl[2])) as [number, number, number] : undefined }));
}
