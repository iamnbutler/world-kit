// House builders: wall runs, one- and two-storey houses, styles, and placing a set of props.
// Family scene files may import from here (it imports only types from
// scenes), e.g. to show their pieces on a real house.
import type { Prop } from './scenes';

// Storey heights and the roof pitch (kit 1.0; the same numbers are in kit.json 'storeys' and 'roof',
// and in shared/kitlib.py). Never write 3.3 or 40 by hand: read these.
export const STOREY = { ground: 3.3, upper: 2.8, jettyRise: 0.2 } as const;
export const ROOF = { pitch: 40, lift: 0.24 } as const;
const TANP = Math.tan((ROOF.pitch * Math.PI) / 180), COSP = Math.cos((ROOF.pitch * Math.PI) / 180);
/** Height of the wall-top plane (top of the top plate; where roof pieces go) of a house with n storeys. One jetty
 *  (over the ground storey); upper storeys above the first stack flush, so 3.3 / 6.3 / 9.1. */
export const wallTop = (storeys = 1): number => (storeys <= 1 ? STOREY.ground : STOREY.ground + STOREY.jettyRise + (storeys - 1) * STOREY.upper);
/** The same with no jetty: upper storeys flush on the ground storey (terrace rows): 3.3 / 6.1 / 8.9. */
export const wallTopFlush = (storeys = 1): number => STOREY.ground + (storeys - 1) * STOREY.upper;
/** Top of a roof's slab at the ridge, above the wall-top plane (where a ridge chimney's origin goes). */
export const roofApex = (span: number, finish: 'tile' | 'thatch' = 'tile'): number => ROOF.lift + (span / 2) * TANP + (finish === 'thatch' ? 0.4 : 0.16) / COSP;

// Stitched examples: a wall run, left to right as seen from outside. Segments:
// 'solid' | 'window' | 'window+open' | 'window+closed' (2.5 wide), 'dl' | 'dm' | 'dr' door
// slices (1.25 wide, with their plank leaves). Corner posts close both ends.
export function wallRun(x0: number, z: number, segs: string[], o: { dir?: [number, number]; r?: number; ends?: boolean; g?: string; h?: number; upper?: boolean; vary?: number; lit?: boolean; frame?: 'post' | 'plates'; braces?: boolean } = {}): Prop[] {
  const W: Record<string, number> = { dl: 1.25, dm: 1.25, dr: 1.25, pend: 5 };
  const [dx, dz] = o.dir ?? [1, 0], r = o.r ?? 180;
  // x here is distance along the run from its start (x0, z)
  const g = o.g ?? `run@${x0},${z}`;
  const H0 = o.h ?? 0, U = !!o.upper;
  // by day one window in three shows a curtain or a closed inner shutter behind the glass (CRITIQUE §5), seeded by position
  const dayWin = (d: number) => { const v = Math.abs(Math.round((x0 + dx * (d - x0)) * 3.7 + (z + dz * (d - x0)) * 1.9 + H0 * 5.3)) % 6; return v === 0 ? 'window_grid_curtain_a' : v === 1 ? 'window_grid_shutter_in_a' : 'window_grid_a'; };
  // an upper storey's props are all `upper` (kit.json layer), its window inserts and shutters included (they're
  // the ground storey's pieces, `ground` in kit.json)
  const own = (n: string, d: number, y = 0): Prop => ({ m: `own:${n}`, p: [x0 + dx * (d - x0), z + dz * (d - x0)], y: y + H0, r, g, ...(U ? { layer: 'upper' as const } : {}) });
  const out: Prop[] = o.ends === false ? [] : [own('wall_end_l', x0)];
  let x = x0;
  let si = 0, wi = 0;
  for (const sgm of segs) {
    const w = W[sgm] ?? 2.5, c = x + w / 2;
    // deterministic variant per segment: frames a/b/c, braces offset so they don't pair up
    const fv = o.vary === undefined ? 'a' : 'abc'[(si * 2 + o.vary) % 3], bv = o.vary === undefined ? 'a' : 'abc'[(si + o.vary + 1) % 3];
    si++;
    if (sgm.startsWith('d')) out.push(own('door_slice_' + sgm[1], c), own('door_plank_' + sgm[1], c));
    else {
      const sill = U ? 1.0 : 1.5;
      if (sgm === 'pend') { out.push(own('wall_passage_a', c)); x += w; continue; }   // a passage through the ground floor (two bays)
      if (sgm === 'shop') { out.push(own('shopfront_bay_a', c), own('awning_cloth_a', c, 2.75)); x += w; continue; }
      if (sgm === 'udoor') { out.push(own('wall_frame_post_u', c), own('infill_plaster_u__solid', c), own('door_upper_a', c)); x += w; continue; }
      if (U) out.push(own('wall_frame_post_u', c)); else out.push(own('plinth_rubble_a', c), own(o.frame === 'plates' ? 'wall_frame_plates_a' : 'wall_frame_post_' + fv, c));
      if (sgm === 'solid') { out.push(own(U ? 'infill_plaster_u__solid' : 'infill_rubble_plaster__solid', c)); if (o.braces !== false && o.frame !== 'plates') out.push(own(U ? 'wall_frame_brace_u' : 'wall_frame_brace_' + bv, c)); }
      else {
        out.push(own(U ? 'infill_plaster_u__hole_window' : 'infill_rubble_plaster__hole_window', c), own(U ? 'hole_window_u' : 'hole_window', c));
        // lit windows: two of every three unshuttered windows glow at dusk, with a warm light
        const lit = o.lit && !sgm.endsWith('closed') && (wi++ + (o.vary ?? 0)) % 3 !== 2;
        if (lit) {
          const th = (r * Math.PI) / 180, ox = -Math.sin(th), oz = -Math.cos(th);   // outward
          const wp = own(dayWin(c), c, sill);
          out.push({ ...wp, when: 'day' }, { ...own('window_grid_lit_a', c, sill), when: 'dusk', pl: [wp.p[0] + ox * 0.5, (wp.y ?? 0) + 0.6, wp.p[1] + oz * 0.5] });
        } else out.push(own(dayWin(c), c, sill));
        // open shutters: about 2 in 5 close when the lights come on (dusk, night), seeded by position
        if (sgm.endsWith('open')) {
          const sh = own('shutters_open_plank_a', c, sill);
          if (Math.abs(Math.round(sh.p[0] * 7.3 + sh.p[1] * 3.1)) % 5 < 2) out.push({ ...sh, when: 'day' }, { ...own('shutters_closed_plank_b', c, sill), when: 'dusk' });
          else out.push(sh);
        }
        if (sgm.endsWith('closed')) out.push(own('shutters_closed_plank_b', c, sill));
      }
      // plaster weathering (CRITIQUE §5.3): a foot band and drips under the top plate on every plaster bay,
      // a streak under each upper sill; the variant by position so neighbouring bays differ (the viewer
      // hides these on brick, boards and rubble)
      if (o.frame !== 'plates' || U) {
        const [wx, wz] = own('', c).p, hsh = (k: number) => Math.abs(Math.round(wx * 5.3 + wz * 3.7 + H0 * 2.9 + k * 7.1)) % 3;
        const V = 'abc';
        out.push(own(`stain_foot${U ? '_u' : ''}_${V[hsh(1)]}`, c), own(`stain_eave${U ? '_u' : ''}_${V[hsh(2)]}`, c));
        if (U && sgm !== 'solid') out.push(own(`stain_sill_u_${V[hsh(3)]}`, c));
      }
    }
    x += w;
  }
  if (o.ends !== false) out.push(own('wall_end_r', x));
  return out;
}
// A house of four walls on a footprint w x d (multiples of 2.5), centred at (cx, cz), front
// facing +Z. Each wall lists its segments left to right as seen from outside.
const segW = (sg: string[]) => sg.reduce((a, s) => a + (s.length === 2 && s[0] === 'd' ? 1.25 : s === 'pend' ? 5 : 2.5), 0);
// Geometry choices of each style (frame, braces, roof finish) and its colour swatch, mirroring export/kit.json.
type Swatch = { plaster: string[]; paint: string[]; door: string[] };
export const STYLE_GEOM: Record<string, { frame: 'post' | 'plates'; braces: boolean; finish: 'tile' | 'thatch'; swatch: Swatch }> = {
  oak_limewash: { frame: 'post', braces: true, finish: 'tile', swatch: { plaster: ['bone', 'skin:plaster2', 'dirt'], paint: ['cloth', 'red', 'blue', 'pine'], door: ['wood', 'pine', 'red'] } },
  stone_slate: { frame: 'plates', braces: false, finish: 'tile', swatch: { plaster: ['bone', 'steel:plaster2', 'skin:plaster2'], paint: ['blue', 'steel', 'pine', 'red'], door: ['wood', 'blue'] } },
  brick_tar: { frame: 'post', braces: true, finish: 'tile', swatch: { plaster: ['dirt', 'bone', 'skin:plaster2'], paint: ['pine', 'red', 'cloth'], door: ['pine', 'wood', 'red'] } },
  thatch_pink: { frame: 'post', braces: false, finish: 'thatch', swatch: { plaster: ['skin:plaster2', 'bone', 'steel:plaster2'], paint: ['blue', 'cloth', 'purple'], door: ['wood', 'blue'] } },
  boarded_shingle: { frame: 'post', braces: true, finish: 'tile', swatch: { plaster: ['dirt', 'bone', 'steel:plaster2'], paint: ['gold', 'red', 'pine'], door: ['wood', 'red'] } },
  redtile_ochre: { frame: 'post', braces: true, finish: 'tile', swatch: { plaster: ['dirt', 'skin:plaster2', 'bone'], paint: ['red', 'blue', 'pine'], door: ['red', 'wood', 'blue'] } },
};
// Apply a style to a house's pieces: every world-kit piece gets #style, and the roof family follows the finish.
export function styled(props: Prop[], style?: string): Prop[] {
  if (!style) return props;
  const th = STYLE_GEOM[style]?.finish === 'thatch';
  return props.map((p) => p.m.startsWith('own:') ? { ...p, m: (th ? p.m.replace('roof_gable40_', 'roof_thatch40_') : p.m) + '#' + style } : p);
}
/** A ground wall's segments as an upper storey's: door slices become window bays (dl+dr = one bay;
 *  a run of slices must be a whole number of bays), a shop front a window; null if it can't (a pend). */
export function upperSegs(ss: string[]): string[] | null {
  const out: string[] = []; let run = 0;
  for (const x of [...ss, '']) {
    if (/^d[lmr]$/.test(x)) { run++; continue; }
    if (run) { if (run % 2) return null; for (let i = 0; i < run / 2; i++) out.push('window'); run = 0; }
    if (x === '') break;
    if (x === 'pend') return null;
    out.push(x === 'shop' ? 'window' : x);
  }
  return out;
}
/** A corner house's side wall as a second front (request house_corner_twofront_a, visibility.md rule 5): the door in
 *  the bay nearest the front corner, a shopfront beside it if shop, every other bay a window. side: which end wall
 *  ('right' runs front to back, 'left' back to front, as house4 lists them). */
export function cornerFront(segs: string[], side: 'left' | 'right', shop = false): string[] {
  const bays = segs.reduce<string[][]>((a, x) => { if (x === 'dr' || x === 'dm') a[a.length - 1].push(x); else a.push([x]); return a; }, []);
  const n = bays.length; if (!n) return segs;
  const jd = side === 'right' ? 0 : n - 1, js = side === 'right' ? 1 : n - 2;
  return bays.flatMap((b, j) => (j === jd ? ['dl', 'dr'] : shop && j === js ? ['shop'] : b[0] === 'solid' || b[0].startsWith('d') ? ['window'] : b));
}
// Roof pitch: on 10-deep (s100) houses, and jettied three-storey s84 ones, a 32° roof (roof_gable32_*) between
// 40° neighbours of s75 or less lines its ridge up with theirs (rise 3.12 against 3.15; at 40° it stands 1.07 proud;
// docs/design/camera-and-visibility.md). Keep 40° for s75 and below, for thatch (there is no 32° thatch) and for L
// houses unless the whole L is s100. The builders name roof_gable40_ pieces: add a pitch option, don't string-replace.
export function house4(cx: number, cz: number, walls: { front: string[]; right: string[]; back: string[]; left: string[] }, roof = true, opt: { vary?: number; cross?: number; chimney?: number; lit?: boolean; style?: string; hip?: 'left' | 'right' | 'both'; storeys?: number; corner?: 'left' | 'right'; cornerShop?: boolean } = {}): Prop[] {
  // a corner house (opt.corner): that end wall becomes a second front, and on a 7.5 span its roof half-hips to the
  // side street, so neither street sees a plain gable end
  if (opt.corner) {
    walls = { ...walls, [opt.corner]: cornerFront(walls[opt.corner], opt.corner, opt.cornerShop) };
    if (opt.hip === undefined && segW(walls.right) + 2.5 === 7.5) opt = { ...opt, hip: opt.corner };
  }
  const SG = opt.style ? STYLE_GEOM[opt.style] : undefined, fr = SG?.frame, br = SG?.braces;
  // Each corner is its own L segment with 1.25 arms, so a wall's segments start 1.25 in from
  // the footprint corner: footprint = segments + 2.5 on every side (still on the 2.5 grid).
  const C = 1.25;
  const w = segW(walls.front) + 2 * C, d = segW(walls.right) + 2 * C;
  if (segW(walls.back) + 2 * C !== w || segW(walls.left) + 2 * C !== d) throw new Error('house4: opposite walls differ in length');
  const g = `house@${cx},${cz}`;
  const out: Prop[] = [
    ...wallRun(cx - w / 2 + C, cz + d / 2, walls.front, { dir: [1, 0], r: 180, ends: false, g, vary: opt.vary, lit: opt.lit, frame: fr, braces: br }),
    ...wallRun(cx + w / 2, cz + d / 2 - C, walls.right, { dir: [0, -1], r: -90, ends: false, g, vary: opt.vary === undefined ? undefined : opt.vary + 1, lit: opt.lit, frame: fr, braces: br }),
    ...wallRun(cx + w / 2 - C, cz - d / 2, walls.back, { dir: [-1, 0], r: 0, ends: false, g, vary: opt.vary === undefined ? undefined : opt.vary + 2, lit: opt.lit, frame: fr, braces: br }),
    ...wallRun(cx - w / 2, cz - d / 2 + C, walls.left, { dir: [0, 1], r: 90, ends: false, g, vary: opt.vary, lit: opt.lit, frame: fr, braces: br }),
    // corners: the piece's outward faces are +X and -Z; rotate to each corner
    ...([[1, 1, -90], [-1, 1, 180], [-1, -1, 90], [1, -1, 0]] as const).map(([sx, sz, r]): Prop =>
      ({ m: fr === 'plates' ? 'own:wall_corner_out_stone_a' : 'own:wall_corner_out_a', p: [cx + sx * w / 2, cz + sz * d / 2], r, g })),
    // a dark block fills the inside (seen through windows; the roof hides its top)
    { m: `core:${(w - 0.6).toFixed(2)}x${(STOREY.ground - 0.1).toFixed(2)}x${(d - 0.6).toFixed(2)}`, p: [cx, cz], g },
  ];
  // storeys > 1: upper storeys flush on the ground storey (no jetty; the roof keeps its span), walls from
  // upperSegs(), wall_corner_out_u_a at the corners (the town's tall houses on 5.0- and 7.5-deep plots)
  const NS = opt.storeys ?? 1, RT = wallTopFlush(NS);
  for (let s = 1; s < NS; s++) {
    const h = wallTopFlush(s), ou = { ends: false, g, lit: opt.lit, braces: br, h, upper: true };
    const U = (ss: string[]) => { const u = upperSegs(ss); if (!u) throw new Error('house4: no upper storey over a pend'); return u; };
    out.push(
      ...wallRun(cx - w / 2 + C, cz + d / 2, U(walls.front), { ...ou, dir: [1, 0], r: 180, vary: (opt.vary ?? 0) + s }),
      ...wallRun(cx + w / 2, cz + d / 2 - C, U(walls.right), { ...ou, dir: [0, -1], r: -90, vary: (opt.vary ?? 0) + s + 1 }),
      ...wallRun(cx + w / 2 - C, cz - d / 2, U(walls.back), { ...ou, dir: [-1, 0], r: 0, vary: (opt.vary ?? 0) + s + 2 }),
      ...wallRun(cx - w / 2, cz - d / 2 + C, U(walls.left), { ...ou, dir: [0, 1], r: 90, vary: (opt.vary ?? 0) + s }),
      ...([[1, 1, -90], [-1, 1, 180], [-1, -1, 90], [1, -1, 0]] as const).map(([sx, sz, r]): Prop => ({ m: 'own:wall_corner_out_u_a', p: [cx + sx * w / 2, cz + sz * d / 2], y: h, r, g })),
      { m: `core:${(w - 0.6).toFixed(2)}x${(STOREY.upper - 0.1).toFixed(2)}x${(d - 0.6).toFixed(2)}`, p: [cx, cz], y: h, g });
  }
  if (roof && (d === 7.5 || d === 5 || d === 10 || d === 2.5)) {
    const S = d === 2.5 ? 's25' : d === 5 ? 's50' : d === 10 ? 's100' : 's75';   // s25: a 2.5-deep range, its end walls two corners and no bay
    const VAR = ['', '_b', '_c'];   // every span has three offset strips (s50 and s100 since kit 1.2)
    // ends: a gable end covers 1.25 inward (+ verge); a hipped end covers half the span, so the
    // ridge stops there. Strips (2.5) fill between. With hips, (w - both ends' cover) must be a
    // multiple of 2.5: s75 takes one hip or two, s50 and s100 two.
    const hipL = opt.hip === 'both' || opt.hip === 'left', hipR = opt.hip === 'both' || opt.hip === 'right';
    const inL = hipL ? d / 2 : 1.25, inR = hipR ? d / 2 : 1.25;
    // cross gable (turned front): a 5.0-span gable centred at x = opt.cross on the front wall;
    // the two main strips under it lose their front eave
    const xc = d === 7.5 ? opt.cross : undefined;
    let k = 0;
    for (let x = cx - w / 2 + inL + 1.25; x < cx + w / 2 - inR; x += 2.5, k++) {
      const under = xc !== undefined && Math.abs(x - (cx + xc)) < 1.3;
      out.push({ m: under ? 'own:roof_gable40_s75_strip_noeave' : `own:roof_gable40_${S}_strip` + VAR[(k + (opt.vary ?? 0)) % VAR.length], p: [x, cz], y: RT, r: 180, g });
    }
    if (xc !== undefined) {
      out.push({ m: 'own:roof_gable40_s50_end', p: [cx + xc, cz + d / 2], y: RT, r: -90, g });
      out.push({ m: 'own:roof_gable40_s50_strip', p: [cx + xc, cz + d / 2 - 2.5], y: RT, r: -90, g });
    }
    if (opt.chimney !== undefined) out.push({ m: 'own:chimney_stone_ridge_a', p: [cx + opt.chimney, cz], y: RT + roofApex(d, SG?.finish === 'thatch' ? 'thatch' : 'tile'), r: 0, g });
    out.push({ m: `own:roof_gable40_${S}_${hipR ? 'hip' : 'end'}`, p: [cx + w / 2, cz], y: RT, r: 0, g });
    out.push({ m: `own:roof_gable40_${S}_${hipL ? 'hip' : 'end'}`, p: [cx - w / 2, cz], y: RT, r: 180, g });
  }
  return styled(out, opt.style);
}
// A terrace: one-storey houses in a row along X sharing party walls, front +Z. Each unit has
// its own front and back segments (as a standalone house of that width), its own key suffix
// (`#style~swatch`, applied to every world-kit piece of the unit) and its own outline group, so the
// row reads as several houses. At each joint a solid bay closes the wall front and back, a strip
// covers the roof and a firewall stands on the party wall (with, now and then, a stack on it).
// Only the end units have side walls. All units share the span d (5.0 or 7.5).
export function houseRow(cx: number, cz: number, units: { front: string[]; back: string[]; suf: string; g: string; vary?: number; gable?: boolean }[], ends: { left: string[]; right: string[] }, opt: { lit?: boolean; stacks?: number[]; chimneys?: number[]; storeys?: number } = {}): Prop[][] {
  const C = 1.25, d = segW(ends.left) + 2 * C;
  if (segW(ends.right) + 2 * C !== d) throw new Error('houseRow: end walls differ');
  const ws = units.map((u) => segW(u.front) + 2 * C);
  units.forEach((u, i) => { if (segW(u.back) + 2 * C !== ws[i]) throw new Error('houseRow: unit ' + i + ' back differs from front'); });
  const w = ws.reduce((a, b) => a + b, 0), x0 = cx - w / 2;
  const S = d === 2.5 ? 's25' : d === 5 ? 's50' : d === 10 ? 's100' : 's75';   // s25: a 2.5-deep range (ends: [] gives two corners and no bay)
  const VAR = ['', '_b', '_c'];   // every span has three offset strips (s50 and s100 since kit 1.2)
  const geo = (u: (typeof units)[number]) => STYLE_GEOM[u.suf.slice(1).split('~')[0]];
  // storeys: upper storeys stand flush on the ground storey (no jetty), so the roofs keep their spans;
  // their walls are the ground walls with each door made a window, and wall_corner_out_u_a at the ends
  const NS = opt.storeys ?? 1, RT = wallTopFlush(NS);
  const up = (ss: string[]) => { const u = upperSegs(ss); if (!u) throw new Error('houseRow: no upper storey over a pend'); return u; };
  const out: Prop[][] = units.map(() => []);
  let a = x0;
  const bounds = ws.map((wi) => { const r: [number, number] = [a, a + wi]; a += wi; return r; });
  units.forEach((u, i) => {
    const [ua, ub] = bounds[i], G = geo(u), o = { ends: false, g: u.g, lit: opt.lit, frame: G?.frame, braces: G?.braces, vary: u.vary };
    out[i].push(...wallRun(ua + C, cz + d / 2, u.front, { ...o, dir: [1, 0], r: 180 }), ...wallRun(ub - C, cz - d / 2, u.back, { ...o, dir: [-1, 0], r: 0 }));
    if (i < units.length - 1) out[i].push(...wallRun(ub - C, cz + d / 2, ['solid'], { ...o, dir: [1, 0], r: 180 }), ...wallRun(ub + C, cz - d / 2, ['solid'], { ...o, dir: [-1, 0], r: 0 }),
      { m: `own:roof_gable40_${S}_firewall`, p: [ub, cz], y: RT, r: 180, g: u.g });
    if (i === 0) out[i].push(...wallRun(x0, cz - d / 2 + C, ends.left, { ...o, dir: [0, 1], r: 90 }),
      { m: G?.frame === 'plates' ? 'own:wall_corner_out_stone_a' : 'own:wall_corner_out_a', p: [x0, cz + d / 2], r: 180, g: u.g }, { m: G?.frame === 'plates' ? 'own:wall_corner_out_stone_a' : 'own:wall_corner_out_a', p: [x0, cz - d / 2], r: 90, g: u.g },
      { m: `own:roof_gable40_${S}_end`, p: [x0, cz], y: RT, r: 180, g: u.g });
    if (i === units.length - 1) out[i].push(...wallRun(x0 + w, cz + d / 2 - C, ends.right, { ...o, dir: [0, -1], r: -90 }),
      { m: G?.frame === 'plates' ? 'own:wall_corner_out_stone_a' : 'own:wall_corner_out_a', p: [x0 + w, cz + d / 2], r: -90, g: u.g }, { m: G?.frame === 'plates' ? 'own:wall_corner_out_stone_a' : 'own:wall_corner_out_a', p: [x0 + w, cz - d / 2], r: 0, g: u.g },
      { m: `own:roof_gable40_${S}_end`, p: [x0 + w, cz], y: RT, r: 0, g: u.g });
    out[i].push({ m: `core:${(ub - ua - 0.3).toFixed(2)}x${(STOREY.ground - 0.1).toFixed(2)}x${(d - 0.6).toFixed(2)}`, p: [(ua + ub) / 2, cz], g: u.g });
    for (let s = 1; s < NS; s++) {
      const h = wallTopFlush(s), ou = { ends: false, g: u.g, lit: opt.lit, braces: G?.braces, vary: (u.vary ?? 0) + s, h, upper: true };
      out[i].push(...wallRun(ua + C, cz + d / 2, up(u.front), { ...ou, dir: [1, 0], r: 180 }), ...wallRun(ub - C, cz - d / 2, up(u.back), { ...ou, dir: [-1, 0], r: 0 }));
      if (i < units.length - 1) out[i].push(...wallRun(ub - C, cz + d / 2, ['solid'], { ...ou, dir: [1, 0], r: 180 }), ...wallRun(ub + C, cz - d / 2, ['solid'], { ...ou, dir: [-1, 0], r: 0 }));
      if (i === 0) out[i].push(...wallRun(x0, cz - d / 2 + C, up(ends.left), { ...ou, dir: [0, 1], r: 90 }),
        { m: 'own:wall_corner_out_u_a', p: [x0, cz + d / 2], y: h, r: 180, g: u.g }, { m: 'own:wall_corner_out_u_a', p: [x0, cz - d / 2], y: h, r: 90, g: u.g });
      if (i === units.length - 1) out[i].push(...wallRun(x0 + w, cz + d / 2 - C, up(ends.right), { ...ou, dir: [0, -1], r: -90 }),
        { m: 'own:wall_corner_out_u_a', p: [x0 + w, cz + d / 2], y: h, r: -90, g: u.g }, { m: 'own:wall_corner_out_u_a', p: [x0 + w, cz - d / 2], y: h, r: 0, g: u.g });
      out[i].push({ m: `core:${(ub - ua - 0.3).toFixed(2)}x${(STOREY.upper - 0.1).toFixed(2)}x${(d - 0.6).toFixed(2)}`, p: [(ua + ub) / 2, cz], y: h, g: u.g });
    }
  });
  // strips: centred every 2.5 between the end gables; a strip centred on a joint is the left unit's
  let k = 0;
  // a unit can turn a gable to the street (a cross gable over its front, 7.5-wide units on the 7.5
  // span only): the main strips under it lose their front eave
  const crossX = units.map((u, i) => (u.gable && S === 's75' && Math.abs(ws[i] - 7.5) < 0.01 ? (bounds[i][0] + bounds[i][1]) / 2 : null));
  for (let x = x0 + 2.5; x < x0 + w - 1.25; x += 2.5, k++) {
    const i = bounds.findIndex(([ua, ub]) => x > ua + 0.01 && x <= ub + 0.01);
    const under = crossX.some((xc) => xc !== null && Math.abs(x - xc) < 1.3);
    out[i].push({ m: under ? 'own:roof_gable40_s75_strip_noeave' : `own:roof_gable40_${S}_strip${VAR[(k + (units[i].vary ?? 0)) % VAR.length]}`, p: [x, cz], y: RT, r: 180, g: units[i].g });
  }
  crossX.forEach((xc, i) => { if (xc === null) return;
    out[i].push({ m: 'own:roof_gable40_s50_end', p: [xc, cz + d / 2], y: RT, r: -90, g: units[i].g }, { m: 'own:roof_gable40_s50_strip', p: [xc, cz + d / 2 - 2.5], y: RT, r: -90, g: units[i].g }); });
  // stacks on the party walls (a firewall carries them), and ridge chimneys within units
  const ridge = RT + roofApex(d);
  for (const j of opt.stacks ?? []) if (j < units.length - 1) out[j].push({ m: 'own:chimney_stone_ridge_a', p: [bounds[j][1], cz], y: ridge + 0.3, r: 0, g: units[j].g });
  return out.map((ps, i) => ps.map((p) => (p.m.startsWith('own:') ? { ...p, m: p.m.split('#')[0] + units[i].suf } : p))
    .map((p) => (/#thatch/.test(p.m) ? { ...p, m: p.m.replace('roof_gable40_', 'roof_thatch40_') } : p)));
}
// An L house, one storey: a main range w x d (ridge along X) and a wing of the same span d
// leaving its front at the right-hand end, lw further toward the viewer. Six walls, each listed
// left to right as seen from outside: back, left, front (the main range's front, left of the
// wing), wingLeft (the wing's inner side), wingFront, right (main and wing in one run). Five
// outside corners, one inside corner; the roof is strips, a gable or hip at the main range's
// left end, an L corner piece where the ranges cross, and a gable at the wing's front.
export function houseL(cx: number, cz: number, walls: { back: string[]; left: string[]; front: string[]; wingLeft: string[]; wingFront: string[]; right: string[] }, opt: { vary?: number; chimney?: number; lit?: boolean; style?: string; hipLeft?: boolean } = {}): Prop[] {
  const SG = opt.style ? STYLE_GEOM[opt.style] : undefined, fr = SG?.frame, br = SG?.braces;
  const C = 1.25, w = segW(walls.back) + 2 * C, d = segW(walls.left) + 2 * C, lw = segW(walls.wingLeft) + 2 * C;
  if (segW(walls.front) + 2 * C !== w - d || segW(walls.wingFront) + 2 * C !== d || segW(walls.right) + 2 * C !== d + lw) throw new Error('houseL: wall lengths do not close');
  const g = `house@${cx},${cz}`, o = { ends: false, g, lit: opt.lit, frame: fr, braces: br };
  const v = (k: number) => (opt.vary === undefined ? undefined : opt.vary + k);
  const xi = cx + w / 2 - d;   // the wing's inner wall line
  const out: Prop[] = [
    ...wallRun(cx + w / 2 - C, cz - d / 2, walls.back, { ...o, dir: [-1, 0], r: 0, vary: v(2) }),
    ...wallRun(cx - w / 2, cz - d / 2 + C, walls.left, { ...o, dir: [0, 1], r: 90, vary: v(0) }),
    ...wallRun(cx - w / 2 + C, cz + d / 2, walls.front, { ...o, dir: [1, 0], r: 180, vary: v(0) }),
    ...wallRun(xi, cz + d / 2 + C, walls.wingLeft, { ...o, dir: [0, 1], r: 90, vary: v(1) }),
    ...wallRun(xi + C, cz + d / 2 + lw, walls.wingFront, { ...o, dir: [1, 0], r: 180, vary: v(2) }),
    ...wallRun(cx + w / 2, cz + d / 2 + lw - C, walls.right, { ...o, dir: [0, -1], r: -90, vary: v(1) }),
    ...([[cx - w / 2, cz - d / 2, 90], [cx - w / 2, cz + d / 2, 180], [xi, cz + d / 2 + lw, 180], [cx + w / 2, cz + d / 2 + lw, -90], [cx + w / 2, cz - d / 2, 0]] as const)
      .map(([x, z, r]): Prop => ({ m: fr === 'plates' ? 'own:wall_corner_out_stone_a' : 'own:wall_corner_out_a', p: [x, z], r, g })),
    { m: 'own:wall_corner_in_a', p: [xi, cz + d / 2], r: 180, g },
    { m: `core:${(w - 0.6).toFixed(2)}x${(STOREY.ground - 0.1).toFixed(2)}x${(d - 0.6).toFixed(2)}`, p: [cx, cz], g },
    { m: `core:${(d - 0.6).toFixed(2)}x${(STOREY.ground - 0.1).toFixed(2)}x${lw.toFixed(2)}`, p: [cx + w / 2 - d / 2, cz + d / 2 + lw / 2 - 0.3], g },
  ];
  const S = d === 5 ? 's50' : d === 10 ? 's100' : 's75';
  const VAR = ['', '_b', '_c'];   // every span has three offset strips (s50 and s100 since kit 1.2)
  const xw = cx + w / 2 - d / 2;   // the wing's ridge
  let k = 0;
  const inL = opt.hipLeft ? d / 2 : 1.25;
  for (let x = cx - w / 2 + inL + 1.25; x < xw - d / 2 - 1.25; x += 2.5, k++) out.push({ m: `own:roof_gable40_${S}_strip${VAR[(k + (opt.vary ?? 0)) % VAR.length]}`, p: [x, cz], y: STOREY.ground, r: 180, g });
  for (let z = cz + d / 2 + 2.5; z < cz + d / 2 + lw - 1.25; z += 2.5, k++) out.push({ m: `own:roof_gable40_${S}_strip${VAR[(k + (opt.vary ?? 0)) % VAR.length]}`, p: [xw, z], y: STOREY.ground, r: -90, g });
  out.push({ m: `own:roof_gable40_${S}_corner_r`, p: [xw, cz], y: STOREY.ground, r: 180, g });
  out.push({ m: `own:roof_gable40_${S}_${opt.hipLeft ? 'hip' : 'end'}`, p: [cx - w / 2, cz], y: STOREY.ground, r: 180, g });
  out.push({ m: `own:roof_gable40_${S}_end`, p: [xw, cz + d / 2 + lw], y: STOREY.ground, r: -90, g });
  if (opt.chimney !== undefined) out.push({ m: 'own:chimney_stone_ridge_a', p: [cx + opt.chimney, cz], y: wallTop(1) + roofApex(d, SG?.finish === 'thatch' ? 'thatch' : 'tile'), r: 0, g });
  return styled(out, opt.style);
}
// The mirror of houseL: the wing leaves the main range's front at the LEFT-hand end. Walls, each left
// to right as seen from outside: back, right (the main range's right end), front (right of the wing),
// wingRight (the wing's inner side), wingFront, left (wing and main range in one run). The L corner
// roof is the other hand (corner_l), turned 180.
export function houseLMirror(cx: number, cz: number, walls: { back: string[]; right: string[]; front: string[]; wingRight: string[]; wingFront: string[]; left: string[] }, opt: { vary?: number; chimney?: number; lit?: boolean; style?: string; hipRight?: boolean } = {}): Prop[] {
  const SG = opt.style ? STYLE_GEOM[opt.style] : undefined, fr = SG?.frame, br = SG?.braces;
  const C = 1.25, w = segW(walls.back) + 2 * C, d = segW(walls.right) + 2 * C, lw = segW(walls.wingRight) + 2 * C;
  if (segW(walls.front) + 2 * C !== w - d || segW(walls.wingFront) + 2 * C !== d || segW(walls.left) + 2 * C !== d + lw) throw new Error('houseLMirror: wall lengths do not close');
  const g = `house@${cx},${cz}`, o = { ends: false, g, lit: opt.lit, frame: fr, braces: br };
  const v = (k: number) => (opt.vary === undefined ? undefined : opt.vary + k);
  const xi = cx - w / 2 + d;   // the wing's inner wall line
  const out: Prop[] = [
    ...wallRun(cx + w / 2 - C, cz - d / 2, walls.back, { ...o, dir: [-1, 0], r: 0, vary: v(2) }),
    ...wallRun(cx + w / 2, cz + d / 2 - C, walls.right, { ...o, dir: [0, -1], r: -90, vary: v(1) }),
    ...wallRun(xi + C, cz + d / 2, walls.front, { ...o, dir: [1, 0], r: 180, vary: v(0) }),
    ...wallRun(xi, cz + d / 2 + lw - C, walls.wingRight, { ...o, dir: [0, -1], r: -90, vary: v(1) }),
    ...wallRun(cx - w / 2 + C, cz + d / 2 + lw, walls.wingFront, { ...o, dir: [1, 0], r: 180, vary: v(2) }),
    ...wallRun(cx - w / 2, cz - d / 2 + C, walls.left, { ...o, dir: [0, 1], r: 90, vary: v(0) }),
    ...([[cx - w / 2, cz - d / 2, 90], [cx + w / 2, cz - d / 2, 0], [cx + w / 2, cz + d / 2, -90], [cx - w / 2, cz + d / 2 + lw, 180], [xi, cz + d / 2 + lw, -90]] as const)
      .map(([x, z, r]): Prop => ({ m: fr === 'plates' ? 'own:wall_corner_out_stone_a' : 'own:wall_corner_out_a', p: [x, z], r, g })),
    { m: 'own:wall_corner_in_a', p: [xi, cz + d / 2], r: -90, g },
    { m: `core:${(w - 0.6).toFixed(2)}x${(STOREY.ground - 0.1).toFixed(2)}x${(d - 0.6).toFixed(2)}`, p: [cx, cz], g },
    { m: `core:${(d - 0.6).toFixed(2)}x${(STOREY.ground - 0.1).toFixed(2)}x${lw.toFixed(2)}`, p: [cx - w / 2 + d / 2, cz + d / 2 + lw / 2 - 0.3], g },
  ];
  const S = d === 5 ? 's50' : d === 10 ? 's100' : 's75';
  const VAR = ['', '_b', '_c'];   // every span has three offset strips (s50 and s100 since kit 1.2)
  const xw = cx - w / 2 + d / 2;   // the wing's ridge
  let k = 0;
  const inR = opt.hipRight ? d / 2 : 1.25;
  for (let x = xw + d / 2 + 1.25 + 1.25; x < cx + w / 2 - inR; x += 2.5, k++) out.push({ m: `own:roof_gable40_${S}_strip${VAR[(k + (opt.vary ?? 0)) % VAR.length]}`, p: [x, cz], y: STOREY.ground, r: 180, g });
  for (let z = cz + d / 2 + 2.5; z < cz + d / 2 + lw - 1.25; z += 2.5, k++) out.push({ m: `own:roof_gable40_${S}_strip${VAR[(k + (opt.vary ?? 0)) % VAR.length]}`, p: [xw, z], y: STOREY.ground, r: -90, g });
  out.push({ m: `own:roof_gable40_${S}_corner_l`, p: [xw, cz], y: STOREY.ground, r: 180, g });
  out.push({ m: `own:roof_gable40_${S}_${opt.hipRight ? 'hip' : 'end'}`, p: [cx + w / 2, cz], y: STOREY.ground, r: 0, g });
  out.push({ m: `own:roof_gable40_${S}_end`, p: [xw, cz + d / 2 + lw], y: STOREY.ground, r: -90, g });
  if (opt.chimney !== undefined) out.push({ m: 'own:chimney_stone_ridge_a', p: [cx + opt.chimney, cz], y: wallTop(1) + roofApex(d, SG?.finish === 'thatch' ? 'thatch' : 'tile'), r: 0, g });
  return styled(out, opt.style);
}
// Two storeys, upper jettied 0.45 on all four sides, gable roof (span 8.4) and a ridge chimney. With
// storeys: 3, a second upper storey stands flush on the first (one jetty, so the roof stays s84);
// upper2 gives its walls (default: the upper walls with any upper door made a window).
// Upper walls list the same total length as the walls below (bays stay on one 2.5 grid).
export function house2(cx: number, cz: number, lower: Parameters<typeof house4>[2], upper: Parameters<typeof house4>[2], chimneyX = 2.5, opt: { vary?: number; lit?: boolean; style?: string; hip?: 'left' | 'right' | 'both'; storeys?: 2 | 3; upper2?: Parameters<typeof house4>[2] } = {}): Prop[] {
  const SG = opt.style ? STYLE_GEOM[opt.style] : undefined;
  const J = 0.45, HL = STOREY.ground, HU = STOREY.upper, C = 1.25, CU = C + J;
  const out = house4(cx, cz, lower, false, { vary: opt.vary, lit: opt.lit, style: opt.style }).map((p) => ({ ...p, m: p.m.split('#')[0] }));
  const g = `house@${cx},${cz}`;
  const w = segW(lower.front) + 2 * C, d = segW(lower.right) + 2 * C, wu = w + 2 * J, du = d + 2 * J;
  // jetty joists along each lower wall, one per 2.5, and at each corner
  const sides: [number, number, [number, number], number, number][] = [
    [cx - w / 2 + C, cz + d / 2, [1, 0], 180, w - 2 * C], [cx + w / 2, cz + d / 2 - C, [0, -1], -90, d - 2 * C],
    [cx + w / 2 - C, cz - d / 2, [-1, 0], 0, w - 2 * C], [cx - w / 2, cz - d / 2 + C, [0, 1], 90, d - 2 * C]];
  for (const [x0, z0, [dx, dz], r, len] of sides)
    for (let t = 1.25; t < len; t += 2.5) out.push({ m: 'own:jetty_joists_a', p: [x0 + dx * t, z0 + dz * t], y: HL, r, g });
  const cr: [number, number, number][] = [[1, 1, -90], [-1, 1, 180], [-1, -1, 90], [1, -1, 0]];
  for (const [sx, sz, r] of cr) out.push({ m: 'own:jetty_corner_a', p: [cx + sx * w / 2, cz + sz * d / 2], y: HL, r, g });
  // upper walls, corners, core
  const y1 = HL + STOREY.jettyRise;
  out.push(
    ...wallRun(cx - wu / 2 + CU, cz + du / 2, upper.front, { dir: [1, 0], r: 180, ends: false, g, h: y1, upper: true, lit: opt.lit, vary: opt.vary, braces: SG?.braces }),
    ...wallRun(cx + wu / 2, cz + du / 2 - CU, upper.right, { dir: [0, -1], r: -90, ends: false, g, h: y1, upper: true, lit: opt.lit, vary: opt.vary, braces: SG?.braces }),
    ...wallRun(cx + wu / 2 - CU, cz - du / 2, upper.back, { dir: [-1, 0], r: 0, ends: false, g, h: y1, upper: true, lit: opt.lit, vary: opt.vary, braces: SG?.braces }),
    ...wallRun(cx - wu / 2, cz - du / 2 + CU, upper.left, { dir: [0, 1], r: 90, ends: false, g, h: y1, upper: true, lit: opt.lit, vary: opt.vary, braces: SG?.braces }));
  for (const [sx, sz, r] of cr) out.push({ m: 'own:wall_corner_out_u_j45', p: [cx + sx * wu / 2, cz + sz * du / 2], y: y1, r, g });
  out.push({ m: `core:${(wu - 0.6).toFixed(2)}x${(HU - 0.1).toFixed(2)}x${(du - 0.6).toFixed(2)}`, p: [cx, cz], y: y1, g });
  if (opt.storeys === 3) {
    // the second upper storey: same footprint, its sole plate on the first's top plate
    const y2 = y1 + HU, nd = (ss: string[]) => ss.map((s) => (s === 'udoor' ? 'window' : s));
    const u2 = opt.upper2 ?? { front: nd(upper.front), right: nd(upper.right), back: nd(upper.back), left: nd(upper.left) };
    out.push(
      ...wallRun(cx - wu / 2 + CU, cz + du / 2, u2.front, { dir: [1, 0], r: 180, ends: false, g, h: y2, upper: true, lit: opt.lit, vary: (opt.vary ?? 0) + 1, braces: SG?.braces }),
      ...wallRun(cx + wu / 2, cz + du / 2 - CU, u2.right, { dir: [0, -1], r: -90, ends: false, g, h: y2, upper: true, lit: opt.lit, vary: (opt.vary ?? 0) + 1, braces: SG?.braces }),
      ...wallRun(cx + wu / 2 - CU, cz - du / 2, u2.back, { dir: [-1, 0], r: 0, ends: false, g, h: y2, upper: true, lit: opt.lit, vary: (opt.vary ?? 0) + 1, braces: SG?.braces }),
      ...wallRun(cx - wu / 2, cz - du / 2 + CU, u2.left, { dir: [0, 1], r: 90, ends: false, g, h: y2, upper: true, lit: opt.lit, vary: (opt.vary ?? 0) + 1, braces: SG?.braces }));
    for (const [sx, sz, r] of cr) out.push({ m: 'own:wall_corner_out_u_j45', p: [cx + sx * wu / 2, cz + sz * du / 2], y: y2, r, g });
    out.push({ m: `core:${(wu - 0.6).toFixed(2)}x${(HU - 0.1).toFixed(2)}x${(du - 0.6).toFixed(2)}`, p: [cx, cz], y: y2, g });
  }
  // roof (span 8.4) and chimney on the ridge
  const top = wallTop(opt.storeys ?? 2);
  let k = 0;
  const hipL = opt.hip === 'both' || opt.hip === 'left', hipR = opt.hip === 'both' || opt.hip === 'right';
  const inL = hipL ? du / 2 : CU, inR = hipR ? du / 2 : CU;
  for (let x = cx - wu / 2 + inL + 1.25; x < cx + wu / 2 - inR; x += 2.5, k++) out.push({ m: 'own:roof_gable40_s84_strip' + ['', '_b', '_c'][k % 3], p: [x, cz], y: top, r: 180, g });
  out.push({ m: `own:roof_gable40_s84_${hipR ? 'hip' : 'end'}`, p: [cx + wu / 2, cz], y: top, r: 0, g }, { m: `own:roof_gable40_s84_${hipL ? 'hip' : 'end'}`, p: [cx - wu / 2, cz], y: top, r: 180, g });
  const ridge = top + roofApex(du, SG?.finish === 'thatch' ? 'thatch' : 'tile');
  out.push({ m: 'own:chimney_stone_ridge_a', p: [cx + chimneyX, cz], y: ridge, r: 0, g });
  return styled(out, opt.style);
}
// Rotate a set of props (built around the origin) by deg about Y, then move it to (x, z).
export function placeProps(props: Prop[], x: number, z: number, deg: number): Prop[] {
  const t = (deg * Math.PI) / 180, c = Math.cos(t), s = Math.sin(t);
  const rot = (px: number, pz: number): [number, number] => [px * c + pz * s + x, -px * s + pz * c + z];
  return props.map((p) => ({ ...p, p: rot(p.p[0], p.p[1]), r: (p.r ?? 0) + deg, g: p.g ? `${p.g}@${x},${z}` : p.g,
    pl: p.pl ? (([a, b]) => [a, p.pl![1], b])(rot(p.pl[0], p.pl[2])) as [number, number, number] : undefined }));
}
