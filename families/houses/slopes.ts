// Houses on changes of level: lift a built house (house4, house2, houseRow, any Prop[] of house pieces) onto a level
// and carry its ground storey's walls down to lower ground on foundation pieces (plinth_found_*, slopes.py).
//
// The ground is a function (x, z) -> height, usually the scene's levels (groundOf). Each ground-storey bay is
// sampled a little outside its face: a bay over lower ground gets a foundation whose rise is the drop, a whole bay
// when both its halves drop the same, two half bays when a level's edge crosses it (edges fall on the 2.5 grid, which
// is a bay's middle). Corners take a corner piece. Rises are the levels' steps, 1.20, 2.40 or 3.60; a drop that
// isn't one of them is an error, so a house never hangs or sinks.
import type { Prop } from './scenes';
import { house4, placeProps } from './builders';

type V2 = [number, number];
export type Level = { rect: [number, number, number, number]; y: number; holes?: [number, number][][] };
const STEP = 1.2, RISES = ['h12', 'h24', 'h36'] as const;

/** The ground at (x, z): the highest level whose rect holds the point, else base. */
export const groundOf = (levels: Level[], base = 0) => (x: number, z: number): number =>
  levels.reduce((y, L) => (x >= L.rect[0] - 1e-6 && x <= L.rect[2] + 1e-6 && z >= L.rect[1] - 1e-6 && z <= L.rect[3] + 1e-6 ? Math.max(y, L.y) : y), base);

const pieceOf = (m: string) => m.slice(4).split('#')[0].split('@')[0].split('!')[0];
const suffix = (m: string) => { const i = m.search(/[#@!]/); return i < 0 ? '' : m.slice(i); };
const rad = (r = 0) => (r * Math.PI) / 180;
/** A piece's local +X and its outward normal (local -Z) in the world, for a turn r. */
const axes = (r = 0): [V2, V2] => [[Math.cos(rad(r)), -Math.sin(rad(r))], [-Math.sin(rad(r)), -Math.cos(rad(r))]];

/** Which foundation a whole bay gets. i counts the bays the house puts on foundations, so a run varies. */
export type BayPick = (b: { rise: string; i: number; x: number; z: number; r: number }) => string;
const defaultPick: BayPick = ({ rise, i, x, z }) => {
  const h = Math.abs(Math.round(x * 3.1 + z * 1.7 + i));
  if (rise === 'h12') return h % 3 === 1 ? 'b' : 'a';
  if (rise === 'h24') return h % 2 ? 'window_a' : 'a';
  return h % 3 === 0 ? 'window_a' : 'a';
};

const WIDE = /^wall_(passage|barn_doorway)_a$/;
const BAY = /^(plinth_rubble_a|shopfront_bay_a|shopfront_shutter_[a-z_]+)$/, SLICE = /^door_slice_[lmr]$/, CORNER = /^wall_corner_out(_stone|_ashlar|_rubble)?_a$/;

/**
 * Lift a house's pieces by y and stand its ground storey on foundations down to ground(x, z).
 * overhang: the outward direction [x, z] of a wall that stands 1.25 past a terrace's edge: its bays and corners over the
 * drop hang on plinth_overhang_* (timber platforms on struts down to the edge's face) instead of standing on foundations.
 * pick chooses a whole bay's foundation (its rise, h12/h24/h36, and a count); `pick` returning e.g. 'door_a' on an
 * h36 bay makes an undercroft door. style is carried onto the foundations (#style, so their rubble follows the house).
 */
export function onGround(props: Prop[], y: number, ground: (x: number, z: number) => number, opt: { pick?: BayPick; style?: string; g?: string; overhang?: V2 } = {}): Prop[] {
  const pick = opt.pick ?? defaultPick;
  const out: Prop[] = [];
  const rise = (x: number, z: number) => {
    const d = y - ground(x, z), n = Math.round(d / STEP);
    if (d < 0.05) return null;
    if (Math.abs(d - n * STEP) > 0.02 || n > 3) throw new Error(`onGround: a drop of ${d.toFixed(2)} at (${x.toFixed(2)}, ${z.toFixed(2)}) is not 1.20, 2.40 or 3.60`);
    return { tag: RISES[n - 1], at: y - n * STEP };
  };
  const sty = (m: string) => (opt.style ? `${m}#${opt.style}` : m);
  let i = 0, low = Infinity;
  for (const p of props) {
    if ((p.y ?? 0) > 0.05 || !p.m.startsWith('own:')) continue;
    const name = pieceOf(p.m), [ax, n] = axes(p.r), g = p.g ?? opt.g;
    const sample = (t: number) => rise(p.p[0] + ax[0] * t + n[0] * 0.4, p.p[1] + ax[1] * t + n[1] * 0.4);
    const half = (t: number, s: ReturnType<typeof rise>) => {
      if (!s) return;
      out.push({ m: sty(`own:plinth_found_${s.tag}_half_a`), p: [p.p[0] + ax[0] * t, p.p[1] + ax[1] * t], r: p.r, y: s.at, g });
      low = Math.min(low, s.at);
    };
    const out2 = opt.overhang, faces = (v: V2) => !!out2 && v[0] * out2[0] + v[1] * out2[1] > 0.7;
    if (out2 && ((BAY.test(name) && faces(n)) || (CORNER.test(name) && (faces(n) || faces(ax))))) {
      // hanging out past a terrace's edge: a timber platform at the floor, struts down to the edge's face 1.25 in
      // any drop will do: the struts reach the edge's face, not the ground
      const q: V2 = BAY.test(name) ? [p.p[0] + n[0] * 0.4, p.p[1] + n[1] * 0.4] : [p.p[0] + (ax[0] + n[0]) * 0.4, p.p[1] + (ax[1] + n[1]) * 0.4];
      if (y - ground(q[0], q[1]) > 0.05) out.push({ m: sty(`own:plinth_overhang_${BAY.test(name) ? 'a' : 'corner_a'}`), p: p.p, r: p.r, y, g });
      continue;
    }
    if (BAY.test(name)) {
      const a = sample(-0.625), b = sample(0.625);
      if (a && b && a.tag === b.tag) {
        out.push({ m: sty(`own:plinth_found_${a.tag}_${pick({ rise: a.tag, i: i++, x: p.p[0], z: p.p[1], r: p.r ?? 0 })}`), p: p.p, r: p.r, y: a.at, g });
        low = Math.min(low, a.at);
      } else { half(-0.625, a); half(0.625, b); }
    } else if (SLICE.test(name)) half(0, sample(0));
    else if (WIDE.test(name)) { half(-1.875, sample(-1.875)); half(1.875, sample(1.875)); }   // a passage's piers; its opening runs down to the ground
    else if (CORNER.test(name)) {
      // the corner's two outward faces are local +X and -Z: sample out along the diagonal
      const s = rise(p.p[0] + (ax[0] + n[0]) * 0.4, p.p[1] + (ax[1] + n[1]) * 0.4);
      if (s) { out.push({ m: sty(`own:plinth_found_${s.tag}_corner_a`), p: p.p, r: p.r, y: s.at, g }); low = Math.min(low, s.at); }
    }
  }
  const lifted = props.map((p) => ({ ...p, y: (p.y ?? 0) + y, ...(p.pl ? { pl: [p.pl[0], p.pl[1] + y, p.pl[2]] as [number, number, number] } : {}) }));
  // the dark inside, carried down: each ground-storey core gets one under it to the lowest foundation's foot
  if (low < y) for (const p of props) {
    const c = p.m.match(/^core:([\d.]+)x([\d.]+)x([\d.]+)$/);
    if (!c || (p.y ?? 0) > 0.05) continue;
    out.push({ m: `core:${c[1]}x${(y - low - 0.05).toFixed(2)}x${c[3]}`, p: p.p, r: p.r, y: low, g: p.g });
  }
  return [...lifted, ...out];
}

/** Drop the ground-storey pieces of a house that stand inside a town wall's masonry (its back against the wall):
 *  those whose origin lies past the wall's inner face line, given as a point on it and the outward normal (toward
 *  the outside). An upper storey's back wall stays: it stands over the walk, looking out onto it. base is the
 *  house's floor (the y it was lifted to). */
export function backToWall(props: Prop[], at: V2, out: V2, base = 0, keep = /^own:(roof_|chimney_|wall_corner_out)/): Prop[] {
  return props.filter((p) => keep.test(p.m) || (p.y ?? 0) > base + 1 || (p.p[0] - at[0]) * out[0] + (p.p[1] - at[1]) * out[1] < -0.01);
}

const segLen = (ss: string[]) => ss.reduce((a, s) => a + (/^d[lmr]$/.test(s) ? 1.25 : s === 'pend' ? 5 : 2.5), 0);
type Block = { walls: Parameters<typeof house4>[2]; opt?: Parameters<typeof house4>[4] };
/**
 * A split-level house: two blocks side by side along its local X, the right one `rise` above the left (a level up,
 * 1.20, or down, -1.20), one building (one outline group). Each is a house4 of its own walls. List the shared walls
 * solid: they stand back to back on x = 0, the lower block's gable against the higher one's wall, so only the higher
 * block's wall shows, over the lower roof, and the ridge steps. The higher block's side over the lower one stands on a
 * foundation down to the lower block's floor. Built round (0, 0), front +Z, then turned by r and moved to at.
 */
export function splitLevel(at: V2, r: number, y: number, ground: (x: number, z: number) => number, left: Block, right: Block, rise = STEP, opt: { style?: string; pick?: BayPick } = {}): Prop[] {
  const wl = segLen(left.walls.front) + 2.5, wr = segLen(right.walls.front) + 2.5;
  const g = `split@${at[0]},${at[1]}`;
  const one = (b: Block, cx: number, yy: number) =>
    onGround(placeProps(house4(cx, 0, b.walls, true, { lit: true, ...b.opt }), at[0], at[1], r).map((p) => ({ ...p, g })), yy, ground, { style: b.opt?.style ?? opt.style, pick: opt.pick, g });
  return [...one(left, -wl / 2, y), ...one(right, wr / 2, y + rise)];
}
