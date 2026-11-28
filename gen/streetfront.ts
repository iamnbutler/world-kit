// The camera's side of the main street (CRITIQUE §4.3). At the game camera (yaw 0, looking
// toward -Z) the band just south of the street is nearest the lens, and anything tall there hides the
// street: so no tree stands within BAND of the street's south edge, and hedges, posts and bushes there
// are kept under LOW tall (scaled down in height, never removed: front gardens and hedgerows keep
// their line). A pass over finished props, so it draws no random numbers and every other placement
// stays as it was. Applies to the town's own props (gardens, outskirts) and to its dressing (yards).
import type { Prop } from '../rig/src/scene';
import { BAY } from './types';

export const BAND = 4, LOW = 1.2;
const TREE = /^own:tree_(?!stump)/;
const GROWTH = /^own:(bush_|hedge_)/;
// Heights of the growth pieces (kit.json size[1], kit 1.1.0), for callers without the kit index
// (composeTown); the index wins when it is passed. Seasonal variants share their base's height.
const HEIGHT: Record<string, number> = { hedge_span_a: 1.37, hedge_span_b: 1.37, hedge_span_c: 1.37, hedge_span_short_a: 1.37, hedge_end_a: 1.3, hedge_corner_a: 1.3, hedge_post_a: 2.06, bush_hedge_a: 1.18, bush_round_a: 1.13 };
const heightOf = (meta: any, m: string) => {
  const n = m.slice(4).split('#')[0].split('@')[0].split('~')[0];
  return meta?.pieces?.[n]?.size?.[1] ?? HEIGHT[n.replace(/_(spring|summer|autumn|winter)$/, '')] ?? 0;
};

/** The street's south edge in world z, from a town's layout. */
export const streetSouth = (t: { Z: number; HN: number; HST: number }) => t.Z + (t.HN + t.HST) * BAY;

export function clearStreetFront(props: Prop[], t: { Z: number; HN: number; HST: number }, meta?: any): Prop[] {
  const z0 = streetSouth(t), near = (p: Prop) => p.p[1] >= z0 && p.p[1] < z0 + BAND;
  const out: Prop[] = [];
  for (const p of props) {
    if (!near(p)) { out.push(p); continue; }
    if (TREE.test(p.m)) continue;
    if (GROWTH.test(p.m)) {
      const s: [number, number, number] = Array.isArray(p.s) ? [...p.s] : [p.s ?? 1, p.s ?? 1, p.s ?? 1];
      const h = heightOf(meta, p.m) * s[1];
      if (h >= LOW) { s[1] *= (LOW - 0.1) / h; out.push({ ...p, s }); continue; }   // 1.1 tall
    }
    out.push(p);
  }
  return out;
}
