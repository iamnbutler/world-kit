// The main street's middle. A 17.5-wide street (visibility.md rule 3) is a room, and an
// empty one reads as a car park: the reference board's market streets carry a line of things down the middle
// (town-reference.md G4) while the edges keep the house clusters and lamps. By district, along the street's
// middle row:
// - market: back-to-back double stalls (stall_double_a/_b, goods at both counters) in runs of 2-3, gaps of 2;
// - rich: trees in stone planters every 3 cells (an avenue), a horse trough now and then;
// - crafts: parked carts with a load, troughs, a barrow, every 3-5 cells;
// - poor: little: a barrow or a trough every 5-7.
// It keeps clear of the square's room (with a cell's margin), the bridge, the two cells inside each gate and
// the lane mouths' line across. Its own random stream, so nothing dressed after it shifts.
import type { Prop } from '../families/houses/scenes';
import { rng, BAY, type V2 } from './types';

export function streetRib(t: { seed: number; W: number; X: number; Z: number; HN: number; HST: number; kinds: string[]; districts: string[]; square: { cells: number[] } | null; river: { cols: number[] } | null; season?: string }, meta: any): Prop[] {
  if (t.HST < 6) return [];
  const R = rng(t.seed * 211 + 7), out: Prop[] = [];
  const has = (n: string) => !!meta.pieces[n];
  const y = t.HN + Math.floor(t.HST / 2), z = t.Z + (y + 0.5) * BAY;
  const sqCols = new Set((t.square?.cells ?? []).map((i) => i % t.W));
  const district = (x: number) => t.districts[Math.min(2, Math.max(0, Math.floor((x / t.W) * 3)))];
  const lane = (x: number) => ['path', 'trans'].includes(t.kinds[(t.HN - 1) * t.W + x]) || ['path', 'trans'].includes(t.kinds[(t.HN + t.HST) * t.W + x]);
  const free = (x: number) => x >= 2 && x < t.W - 2 && ![-1, 0, 1].some((d) => sqCols.has(x + d) || (t.river?.cols ?? []).includes(x + d)) && t.kinds[y * t.W + x] === 'street';
  const cx = (x: number) => t.X + (x + 0.5) * BAY;
  const pick = <T,>(xs: T[]) => xs[Math.floor(R() * xs.length)];
  const GOODS = { spring: ['flowers', 'produce', 'bread', 'pots'], summer: ['produce', 'fish', 'bread', 'cloth', 'pots'], autumn: ['harvest', 'produce', 'bread', 'fish'], winter: ['cloth', 'pots', 'bread', 'fish'] }[(t.season ?? 'summer') as 'summer'] ?? ['produce'];
  let x = 2;
  while (x < t.W - 2) {
    if (!free(x)) { x++; continue; }
    const d = district(x);
    if (d === 'market') {
      // a run of 2-3 stalls, one per cell, then a gap
      const n = 2 + Math.floor(R() * 2);
      let k = 0;
      for (; k < n && free(x + k) && district(x + k) === 'market'; k++) {
        const p: V2 = [cx(x + k), z], s = R() < 0.5 ? 'stall_double_a' : 'stall_double_b';
        if (!has(s)) break;
        out.push({ m: `own:${s}`, p, r: 0 });
        for (const [dz, r] of [[-0.775, 0], [0.775, 180]] as const) { const gname = `stall_goods_${pick(GOODS)}_a`; if (has(gname) && R() < 0.85) out.push({ m: `own:${gname}`, p: [p[0], p[1] + dz], r }); }
      }
      x += Math.max(1, k) + 2;
    } else if (d === 'rich') {
      if (!lane(x) && has('tree_planter_a')) out.push({ m: 'own:tree_planter_a', p: [cx(x), z], r: Math.floor(R() * 4) * 90 });
      else if (has('trough_horse_a') && R() < 0.5) out.push({ m: 'own:trough_horse_a', p: [cx(x), z], r: R() < 0.5 ? 0 : 180 });
      x += 3;
    } else if (d === 'crafts') {
      const r = R();
      if (r < 0.45 && has('cart_a')) { const turn = (R() - 0.5) * 16 + (R() < 0.5 ? 0 : 180); out.push({ m: 'own:cart_a', p: [cx(x), z], r: turn }, { m: `own:${R() < 0.5 ? 'cart_load_hay_a' : 'cart_load_sacks_a'}`, p: [cx(x), z], r: turn }); }
      else if (r < 0.75 && has('trough_horse_a')) out.push({ m: 'own:trough_horse_a', p: [cx(x), z], r: R() < 0.5 ? 0 : 180 });
      else if (has('cart_barrow_a')) out.push({ m: 'own:cart_barrow_a', p: [cx(x) + (R() - 0.5), z + (R() - 0.5)], r: R() * 360 });
      x += 3 + Math.floor(R() * 3);
    } else {
      if (R() < 0.5) out.push(R() < 0.5 && has('cart_barrow_a') ? { m: 'own:cart_barrow_a', p: [cx(x), z + (R() - 0.5)], r: R() * 360 } : { m: 'own:trough_a', p: [cx(x), z], r: R() < 0.5 ? 0 : 180 });
      x += 5 + Math.floor(R() * 3);
    }
  }
  return out;
}
