// Dressing a scene from the kit metadata.
//
// decorPoints() finds every decoration point on a scene's placed pieces, in world space.
// dressStreet() fills those points with props chosen by their metadata: `attach` (where a
// prop may go), `cluster` (cellar / market / yard / well: the house's theme picks one),
// `footprint` (spacing) and `top` + `stack.on` (a small crate on a crate). A seeded random
// turn and jitter keep rows from looking placed on a grid, as the props notes recommend.
import type { Prop } from '../../families/houses/scenes';

type Meta = { pieces: Record<string, any> };
export type DecorPoint = { name: string; piece: string; group?: string; x: number; y: number; z: number; fx: number; fz: number; r: number };

/** Every decoration point of every placed world-kit piece, rotated into the world. */
export function decorPoints(props: Prop[], meta: Meta): DecorPoint[] {
  const out: DecorPoint[] = [];
  for (const p of props) {
    if (!p.m.startsWith('own:')) continue;
    const name = p.m.slice(4).split('#')[0].split('@')[0];
    const decor = meta.pieces[name]?.decor as { name: string; at: number[]; facing: number[] }[] | undefined;
    if (!decor) continue;
    const t = ((p.r ?? 0) * Math.PI) / 180, c = Math.cos(t), s = Math.sin(t);
    const rot = (x: number, z: number): [number, number] => [x * c + z * s, -x * s + z * c];
    for (const d of decor) {
      const [ax, az] = rot(d.at[0], d.at[2]), [fx, fz] = rot(d.facing[0], d.facing[2]);
      out.push({ name: d.name, piece: name, group: p.g, x: p.p[0] + ax, y: (p.y ?? 0) + d.at[1], z: p.p[1] + az, fx, fz, r: p.r ?? 0 });
    }
  }
  return out;
}

/** A small seeded random generator (mulberry32), so a dressed scene is the same every build. */
export function rng(seed: number) {
  let a = seed >>> 0;
  return () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

/** Props of the props family that may go at `attach` and belong to `cluster`, standing only
 *  (not set parts, not broken ones unless the cluster is a yard). */
function candidates(meta: Meta, attach: string, cluster: string) {
  return Object.entries(meta.pieces).filter(([, m]) => m.family === 'props' && m.attach?.includes(attach) && m.cluster?.includes(cluster) && !m.fits && !m.set);
}

/**
 * Fill a street's decoration points with props.
 * themes: house group prefix (the `g` of its pieces, e.g. 'house@0,-9.75') -> cluster name.
 * Ground-floor points only (y < 1): wall_base clusters against plinths, beside_door props,
 * and a lantern at every over_door_lamp (with its light point from the lantern's metadata).
 */
export function dressStreet(props: Prop[], meta: Meta, o: { seed?: number; themes?: Record<string, string>; wallBase?: number; besideDoor?: number; lanterns?: boolean; occupied?: Prop[]; density?: Record<string, number>; trades?: Record<string, string>; roads?: Record<string, [number, number]>; doors?: [number, number][]; roadAt?: (x: number, z: number) => boolean } = {}): Prop[] {
  const R = rng(o.seed ?? 7), out: Prop[] = [];
  const theme = (g?: string) => (g && Object.entries(o.themes ?? {}).find(([k]) => g.startsWith(k))?.[1]) ?? 'yard';
  const pick = <T,>(xs: T[]) => xs[Math.floor(R() * xs.length)];
  const place = (name: string, x: number, z: number, r: number, y = 0): Prop => ({ m: `own:${name}`, p: [x, z], y, r });
  const lamp = meta.pieces['wall_lantern_a']?.lights?.[0]?.at as number[] | undefined;
  // points already dressed by someone else (e.g. the attachments family's decorate()) are skipped
  const taken = (x: number, z: number) => (o.occupied ?? []).some((q) => Math.hypot(q.p[0] - x, q.p[1] - z) < 0.9);
  // footprints of everything standing so far (ours and the occupied list), to keep clusters apart
  const radOf = (n: string) => { const pc = meta.pieces[n.replace(/^own:/, '').split('#')[0].split('@')[0]]; const f = pc?.footprint ?? (pc?.size ? [pc.size[0], pc.size[0]] : [0.6, 0.6]); return Math.max(f[0], f[1]) / 2; };
  const standing = () => [...(o.occupied ?? []), ...out].filter((q) => (q.y ?? 0) < 0.8);
  const fits = (n: string, x: number, z: number) => standing().every((q) => Math.hypot(q.p[0] - x, q.p[1] - z) >= radOf(n) + radOf(q.m) - 0.05);
  for (const d of decorPoints(props, meta)) {
    if (taken(d.x, d.z)) continue;
    const dens = (d.group && Object.entries(o.density ?? {}).find(([k]) => d.group!.startsWith(k))?.[1]) ?? 1;
    const trade = d.group && Object.entries(o.trades ?? {}).find(([k]) => d.group!.startsWith(k))?.[1];
    if (d.name === 'wall_base' && d.y < 1 && R() < (o.wallBase ?? 0.75) * dens) {
      // a cluster of 1-3 props against the plinth: the first stands at the point, the rest beside it
      // a trade's yard (props `trade`): its pieces most of the time, the theme's otherwise
      // ... but only at the back and sides: a trade yard (hay, coops, an anvil) never fronts the street
      const roadN = d.group && Object.entries(o.roads ?? {}).find(([k]) => d.group!.startsWith(k))?.[1];
      const streetSide = (!!roadN && d.fx * roadN[0] + d.fz * roadN[1] > 0.5) || !!o.roadAt?.(d.x + d.fx * 1.6, d.z + d.fz * 1.6);   // any wall facing a road or lane
      const tradeC = trade && !streetSide ? Object.entries(meta.pieces).filter(([, m]) => m.family === 'props' && m.trade === trade && !m.set) : [];
      const cands = tradeC.length && R() < 0.65 ? tradeC : candidates(meta, 'wall_base', theme(d.group));
      if (!cands.length) continue;
      const n = 1 + Math.floor(R() * Math.min(4, 3 * dens)), along: [number, number] = [-d.fz, d.fx];   // along the wall
      let off = (R() - 0.5) * 0.8;
      for (let i = 0; i < n; i++) {
        const [nm, m] = pick(cands);
        const [w, dep] = m.footprint ?? [0.6, 0.6];
        const out0 = 0.30 + dep / 2 + R() * 0.08;                 // clear of the plinth (it projects 0.26)
        const x = d.x + d.fx * out0 + along[0] * off, z = d.z + d.fz * out0 + along[1] * off;
        // never at a doorway, never out on a road cell
        if ((o.doors ?? []).some((dp) => Math.hypot(dp[0] - x, dp[1] - z) < 1.6) || o.roadAt?.(x, z) || !fits(nm, x, z)) { off += (i % 2 ? -1 : 1) * (w / 2 + 0.35) * (i + 1); continue; }
        // square to what it stands against (CRITIQUE §7.2): one of the four turns of the wall's angle, within 10°.
        // One draw, as R() * 360 took, so the stream after it doesn't shift
        const u = R();
        out.push(place(nm, x, z, d.r + Math.floor(u * 4) * 90 + ((u * 4) % 1 - 0.5) * 20));
        // stack: a smaller prop on top if one lists this one in stack.on
        if (m.top && R() < 0.5) {
          const tops = Object.entries(meta.pieces).filter(([, t]) => t.family === 'props' && t.stack?.on?.includes(nm));
          if (tops.length) { const tp = pick(tops)[0], tx = x + (R() - 0.5) * 0.1, tz = z + (R() - 0.5) * 0.1, u2 = R(); out.push(place(tp, tx, tz, d.r + Math.floor(u2 * 4) * 90 + ((u2 * 4) % 1 - 0.5) * 20, m.top)); }
        }
        off += (i % 2 ? -1 : 1) * (w / 2 + 0.35) * (i + 1);   // alternate sides, moving outward: never back onto the last one
      }
    } else if (d.name === 'beside_door' && d.y < 1 && R() < (o.besideDoor ?? 0.6)) {
      const cands = candidates(meta, 'beside_door', theme(d.group));
      if (!cands.length) continue;
      const [nm, m] = pick(cands);
      const out0 = 0.20 + (m.footprint?.[1] ?? 0.5) / 2;
      if (fits(nm, d.x + d.fx * out0, d.z + d.fz * out0)) out.push(place(nm, d.x + d.fx * out0, d.z + d.fz * out0, R() * 360));
    } else if (d.name === 'over_door_lamp' && d.piece === 'door_slice_l' && d.y < 4 && o.lanterns !== false) {   // one lantern per door
      // lantern on the wall face at the point; its light from the lantern's own metadata
      const p = place('wall_lantern_a', d.x, d.z, d.r, d.y + 0.5);
      if (lamp) p.pl = [d.x + d.fx * -lamp[2], d.y + 0.5 + lamp[1], d.z + d.fz * -lamp[2]];
      out.push(p);
    }
  }
  return out;
}

/** A whole set (stall, well, cart) at one origin and turn: the parts from the base piece's `set`. */
export function placeSet(meta: Meta, parts: string[], x: number, z: number, r: number): Prop[] {
  return parts.filter((n) => meta.pieces[n]).map((n) => ({ m: `own:${n}`, p: [x, z] as [number, number], r }));
}
