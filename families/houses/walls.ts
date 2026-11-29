// Houses in and against the town wall.
//
// wallHouse(): a house built into the wall's line (a Wiekhaus). The wall's masonry is its ground storey on the outer
// side: townwall_house_base_* (lines) take the wall's slots under it, and the house's timber storeys stand on them,
// jettied 0.45 out over the wall's face on struts, the roof's ridge along the wall. On the town side it is a house like
// any other. Lay townwall_span_house_end_l / _r in the slots either side, so the walk stops short of the jetty.
//
// leanTo(): a half-gable house against a wall taller than it (townwall_tall_*): its back line in the wall's masonry,
// one roof slope (roof_pent40_*) falling from the wall to the street, its end walls half gables.
import type { Prop } from './scenes';
import { house2, house4, placeProps, wallTopFlush, styled } from './builders';

type V2 = [number, number];
type Walls = Parameters<typeof house4>[2];
const segW = (ss: string[]) => ss.reduce((a, s) => a + (/^d[lmr]$/.test(s) ? 1.25 : s === 'pend' ? 5 : 2.5), 0);
const pieceOf = (m: string) => m.slice(4).split('#')[0];

/**
 * A house built into the town wall. at: the run line at the house's middle; r: the run's turn (as the wall's slices:
 * outer face -Z before the turn). The house reaches d inward. lower: its ground storey's town-side walls (front, left,
 * right as house4 lists them; the back is the wall); upper: its jettied storey (all four). base: the wall slots under it,
 * left to right as seen from the town (townwall_house_base_ + 'a' | 'b' | 'c' | 'door_a'). curtain: in the castle's
 * curtain (townwall_curtain_house_base_*, no door: the curtain's foot has no way out). y: the house's level, for a
 * house on a terrace's wall, its slots standing on townwall_footing_* laid at the lower ground.
 */
export function wallHouse(at: V2, r: number, lower: Omit<Walls, 'back'>, upper: Walls, opt: { base?: string[]; storeys?: 2 | 3; style?: string; vary?: number; lit?: boolean; chimney?: number; g?: string; curtain?: boolean; y?: number } = {}): Prop[] {
  const w = segW(lower.front) + 2.5, d = segW(lower.right) + 2.5;
  const back = Array(Math.round((w - 2.5) / 2.5)).fill('solid');
  // house2's jettied storey lists the same run as the storey below (its corners take the 0.45)
  if (segW(upper.front) !== w - 2.5 || segW(upper.back) !== w - 2.5 || segW(upper.right) !== d - 2.5 || segW(upper.left) !== d - 2.5) throw new Error('wallHouse: upper walls must run as long as the lower ones');
  const built = house2(0, d / 2, { ...lower, back }, upper, opt.chimney ?? 0, { vary: opt.vary, lit: opt.lit ?? true, style: opt.style, storeys: opt.storeys });
  // the ground storey's back wall and back corners are the wall's: drop them (the jetty joists along the back stay)
  const kept = built.filter((p) => !((p.y ?? 0) < 0.05 && Math.abs(p.p[1]) < 0.05 && p.m.startsWith('own:') && !/^jetty_/.test(pieceOf(p.m))));
  const n = Math.round(w / 2.5), vs = opt.base ?? Array.from({ length: n }, (_, k) => (k === Math.floor(n / 2) && !opt.curtain ? 'door_a' : 'abcb'[k % 4]));
  const set = opt.curtain ? 'townwall_curtain_house_base_' : 'townwall_house_base_';
  // the slots run left to right as seen from outside (+X before the turn is the town's left): the list is from the town
  const bases: Prop[] = vs.map((v, k) => ({ m: `own:${set}${v}`, p: [-w / 2 + 1.25 + 2.5 * k, 0] as V2, r: 0, g: kept.find((p) => p.g)?.g }));
  const g = opt.g ?? `wallhouse@${at[0]},${at[1]}`;
  const Y = opt.y ?? 0;   // on a terrace: stand the slots on townwall_footing_* at the lower ground
  return placeProps([...kept, ...bases], at[0], at[1], r).map((p) => ({ ...p, g, y: (p.y ?? 0) + Y, ...(p.pl ? { pl: [p.pl[0], p.pl[1] + Y, p.pl[2]] as [number, number, number] } : {}) }));
}

/**
 * A half-gable house against a wall taller than it. at: the point on the wall's town face at the house's middle; r:
 * the turn that puts the house's front (+Z before the turn) away from the wall. walls as house4's (list the back solid:
 * it's in the masonry); span 2.5 or 5.0 deep. The roof rises 40° from the front eave to the wall: 2.55 over 2.5, 4.64
 * over 5.0, so under townwall_tall's walk (9.35) a 5.0-deep lean-to has one storey and a 2.5-deep one two.
 */
export function leanTo(at: V2, r: number, walls: Walls, opt: { storeys?: number; style?: string; vary?: number; lit?: boolean; g?: string } = {}): Prop[] {
  const w = segW(walls.front) + 2.5, d = segW(walls.right) + 2.5;
  if (d !== 2.5 && d !== 5) throw new Error('leanTo: the pent roofs span 2.5 or 5.0');
  const S = d === 5 ? 's50' : 's25', NS = opt.storeys ?? 1, RT = wallTopFlush(NS);
  // the back line sits 0.02 inside the masonry, so the back wall (and the pent's high band) never shows
  const local = house4(0, d / 2 - 0.02, walls, false, { vary: opt.vary, lit: opt.lit ?? true, storeys: NS }).map((p) => ({ ...p, m: p.m.split('#')[0] }));
  const g = local.find((p) => p.g)?.g;
  for (let x = -w / 2 + 2.5, k = 0; x < w / 2 - 1.25; x += 2.5, k++) local.push({ m: `own:roof_pent40_${S}_strip`, p: [x, d / 2 - 0.02], y: RT, r: 0, g });
  // turned so the pent's high side (its front, as built) is against the wall
  local.push({ m: `own:roof_pent40_${S}_end_l`, p: [w / 2, d / 2 - 0.02], y: RT, r: 0, g }, { m: `own:roof_pent40_${S}_end_r`, p: [-w / 2, d / 2 - 0.02], y: RT, r: 0, g });
  return placeProps(styled(local, opt.style), at[0], at[1], r).map((p) => ({ ...p, g: opt.g ?? `leanto@${at[0]},${at[1]}` }));
}

/**
 * wallHouse() turned: the house's ridge runs into the town and its gable faces out over the wall (a house end-on to
 * the wall, its gable jettied over the face). walls are house2's own (front, right, back, left); its LEFT side stands
 * in the wall, on the slots (as many as its depth: 3 for the 7.5-deep jettied house), and its front faces along the
 * wall to the left as seen from the town. lowerLeft is dropped (the wall is that storey).
 */
export function wallHouseGable(at: V2, r: number, lower: Omit<Walls, 'left'>, upper: Walls, opt: { base?: string[]; storeys?: 2 | 3; style?: string; vary?: number; lit?: boolean; chimney?: number; g?: string; curtain?: boolean; y?: number } = {}): Prop[] {
  const w = segW(lower.front) + 2.5, d = segW(lower.right) + 2.5;
  if (segW(upper.front) !== w - 2.5 || segW(upper.back) !== w - 2.5 || segW(upper.right) !== d - 2.5 || segW(upper.left) !== d - 2.5) throw new Error('wallHouseGable: upper walls must run as long as the lower ones');
  const left = Array(Math.round((d - 2.5) / 2.5)).fill('solid');
  // built with its left wall on x = 0, then turned -90: the left wall lies on the run line, the house reaching inward
  const built = placeProps(house2(w / 2, 0, { ...lower, left }, upper, opt.chimney ?? 0, { vary: opt.vary, lit: opt.lit ?? true, style: opt.style, storeys: opt.storeys }), 0, 0, -90);
  const kept = built.filter((p) => !((p.y ?? 0) < 0.05 && Math.abs(p.p[1]) < 0.05 && p.m.startsWith('own:') && !/^jetty_/.test(pieceOf(p.m))));
  const n = Math.round(d / 2.5), vs = opt.base ?? Array.from({ length: n }, (_, k) => (k === Math.floor(n / 2) && !opt.curtain ? 'door_a' : 'abcb'[k % 4]));
  const set = opt.curtain ? 'townwall_curtain_house_base_' : 'townwall_house_base_';
  const bases: Prop[] = vs.map((v, k) => ({ m: `own:${set}${v}`, p: [-d / 2 + 1.25 + 2.5 * k, 0] as V2, r: 0 }));
  const g = opt.g ?? `wallhouse@${at[0]},${at[1]}`, Y = opt.y ?? 0;
  return placeProps([...kept, ...bases], at[0], at[1], r).map((p) => ({ ...p, g, y: (p.y ?? 0) + Y, ...(p.pl ? { pl: [p.pl[0], p.pl[1] + Y, p.pl[2]] as [number, number, number] } : {}) }));
}
