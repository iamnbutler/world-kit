// Lay a run of slices (kit 1.5, CONVENTIONS "Spanning pieces: slices").
// A spanning piece is built as <set>_l + n × <set>_mid_* + <set>_r on its module; sliceRun() picks the slices of
// a set from the kit index for a given width and places them along the run, so any width the town needs is one
// call, and the slices can mix (a worn mid, pier ends on one side, a keystone mid at the centre).
import type { Prop } from '../families/houses/scenes';

export type SliceSet = { name: string; module: number; l: string[]; r: string[]; lr: string[]; mid: string[]; key: string[]; capL: string[]; capR: string[]; axis: number[] };

/** The slices of one set in a kit index (export/kit.json or a pinned release). */
export function sliceSet(meta: any, name: string): SliceSet | null {
  const s: SliceSet = { name, module: 0, l: [], r: [], lr: [], mid: [], key: [], capL: [], capR: [], axis: [1, 0, 0] };
  for (const [n, p] of Object.entries(meta.pieces as Record<string, any>)) {
    if (p.slice_set !== name || !p.slice) continue;
    s.module = p.module; if (p.axis) s.axis = p.axis;
    ({ l: s.l, r: s.r, lr: s.lr, mid: s.mid, key: s.key, cap_l: s.capL, cap_r: s.capR } as Record<string, string[]>)[p.slice]?.push(n);
  }
  // the plain piece first: the shortest name (gate_arch_lane_l before gate_arch_lane_piers_l)
  for (const k of ['l', 'r', 'lr', 'mid', 'key', 'capL', 'capR'] as const) s[k].sort((a, b) => a.length - b.length || a.localeCompare(b));
  return s.mid.length ? s : null;
}

export type RunOpts = {
  at: [number, number];          // the run's centre, world x/z
  r?: number;                    // the run's yaw, degrees (as Prop.r: the slices' outer face turns with it)
  y?: number;                    // height (a strung line's anchor height)
  l?: string; rEnd?: string;     // the end pieces (default <set>_l / <set>_r, or the lr turned)
  mids?: (i: number, n: number) => string;   // a mid per position (default: <set>_mid_a, a key at the centre of an odd count)
  g?: string;                    // outline group: one per structure, so seams aren't outlined
};

/** Props laying `set` across `width` (a whole number of modules plus the ends' runs). Null if it doesn't fit. */
export function sliceRun(meta: any, set: SliceSet, width: number, o: RunOpts): Prop[] | null {
  const P = meta.pieces;
  const l = o.l ?? set.l[0] ?? set.lr[0], r = o.rEnd ?? set.r[0] ?? set.lr[0];
  const turnR = !o.rEnd && !set.r.length && set.lr.length ? 180 : 0;
  const ends = (l ? P[l].run : 0) + (r ? P[r].run : 0);
  const n = Math.round((width - ends) / set.module);
  if (n < 0 || Math.abs(ends + n * set.module - width) > 1e-3) return null;
  const mid0 = set.mid.find((m) => m.endsWith('_mid_a')) ?? set.mid[0];
  const pick = o.mids ?? ((i: number, k: number) => (k % 2 === 1 && i === (k - 1) / 2 && set.key.length ? set.key[0] : mid0));
  const items: { m: string; run: number; turn: number }[] = [];
  if (l) items.push({ m: l, run: P[l].run, turn: 0 });
  for (let i = 0; i < n; i++) items.push({ m: pick(i, n), run: set.module, turn: 0 });
  if (r) items.push({ m: r, run: P[r].run, turn: turnR });
  // caps stand outside the run's ends (run 0), on the end lines
  if (set.capL.length) items.unshift({ m: set.capL[0], run: 0, turn: 0 });
  if (set.capR.length) items.push({ m: set.capR[0], run: 0, turn: 0 });
  // along the run in the pieces' own frame, then into the world by the run's yaw (three.js: x' = x c + z s, z' = -x s + z c)
  const t = ((o.r ?? 0) * Math.PI) / 180, c = Math.cos(t), s = Math.sin(t);
  const [ax, , az] = set.axis;
  let u = -width / 2;
  return items.map((it) => {
    const a = u + it.run / 2; u += it.run;
    const lx = a * ax, lz = a * az;
    return { m: `own:${it.m}`, p: [o.at[0] + lx * c + lz * s, o.at[1] - lx * s + lz * c] as [number, number], r: (o.r ?? 0) + it.turn, ...(o.y ? { y: o.y } : {}), ...(o.g ? { g: o.g } : {}) };
  });
}

/** The widths a set can span between minW and maxW: ends + n × module. */
export function sliceWidths(meta: any, set: SliceSet, maxW = 30): number[] {
  const P = meta.pieces, l = set.l[0] ?? set.lr[0], r = set.r[0] ?? set.lr[0];
  const ends = (l ? P[l].run : 0) + (r ? P[r].run : 0), out: number[] = [];
  for (let w = ends; w <= maxW + 1e-6; w += set.module) out.push(Math.round(w * 1000) / 1000);
  return out;
}
