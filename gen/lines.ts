// Generator 1, lines: a path in, a run of world-kit's line pieces out (spans, short spans,
// posts, corners, ends, gates).
//
// The fill itself is the lines family's lineRun() (viewer/src/families/lines.ts), so
// the generator follows that family's rules exactly (families/lines/README.md):
// - spans 2.5 and short spans 1.25, placed at slot centres, variants mixed;
// - outer face on the LEFT of travel;
// - corners at the vertex, covering the joint only;
// - the town gatehouse takes two spans.
//
// This file keeps the old generator API: outside on the RIGHT of travel, the gate as a distance
// along the path, and Attach points for decoration. So it reverses the path before handing it
// to lineRun(), and turns the gate distance into a slot index.
import { type GenOut, type Piece, type Attach, type V2, normalYaw } from './types';
import { lineRun } from '../families/lines/scenes';
import type { Prop } from '../families/houses/scenes';

type Kind = 'fence' | 'lowwall' | 'hedge' | 'townwall';
const DEPTH: Record<Kind, number> = { fence: 0.20, lowwall: 0.45, hedge: 0.84, townwall: 1.60 };
const GATE: Record<Kind, string> = { fence: 'gate_fence_a', lowwall: 'gate_lowwall_a', hedge: 'gate_hedge_a', townwall: 'gate_townwall_a' };

/** Slot index (0-based, in lineRun's fill order) that contains distance d along the path. */
function slotAt(path: V2[], d: number): number {
  let walked = 0, slot = 0;
  for (let i = 0; i < path.length - 1; i++) {
    const L = Math.hypot(path[i + 1][0] - path[i][0], path[i + 1][1] - path[i][1]);
    let t = 0;
    while (t < L - 0.01) {
      const w = L - t >= 2.5 - 0.01 ? 2.5 : 1.25;
      if (d >= walked + t && d < walked + t + w) return slot;
      t += w; slot++;
    }
    walked += L;
  }
  return Math.max(0, slot - 1);
}

/** A line along a polyline, outside on the RIGHT of travel (the old API). A path whose last point
 *  is within 0.1 of its first is a closed loop. gate: distance along the path for the gate
 *  centre, or null. */
export function genLine(kind: Kind, path: V2[], seed: number, gate: number | number[] | null = null, tag: string = kind): GenOut {
  let pts = path.map((p) => [p[0], p[1]] as V2);
  const closed = pts.length > 3 && Math.hypot(pts[0][0] - pts[pts.length - 1][0], pts[0][1] - pts[pts.length - 1][1]) < 0.1;
  if (closed) pts = pts.slice(0, -1);
  // outside on the right of travel = lineRun's outside-on-the-left along the reversed path
  const rev = [...pts].reverse();
  const total = rev.slice(1).reduce((a, b, i) => a + Math.hypot(b[0] - rev[i][0], b[1] - rev[i][1]), 0);
  const gates: Record<number, string> = {};
  for (const gd of gate === null ? [] : Array.isArray(gate) ? gate : [gate]) {
    let s = slotAt(closed ? [...rev, rev[0]] : rev, total - gd);
    if (kind === 'townwall') s = Math.max(0, s - 1);   // the gatehouse spans this slot and the next, centred on their joint
    gates[s] = GATE[kind];
  }
  const props: Prop[] = lineRun(kind, rev, { closed, gates, seed, g: tag });
  if (kind === 'townwall') for (const p of props.filter((q) => q.m === 'own:gate_townwall_a')) props.push({ ...p, m: 'own:gate_townwall_doors_a' });
  const pieces: Piece[] = props.map((p) => ({ m: p.m, p: [p.p[0], p.y ?? 0, p.p[1]], r: ((p.r ?? 0) * Math.PI) / 180, tag }));
  // decoration points: the inside foot of every span, every post, and the gate
  const attach: Attach[] = [];
  for (const p of props) {
    const n = p.m.slice(4), th = ((p.r ?? 0) * Math.PI) / 180;
    // the piece's inside is its local +Z (its outer face is z = 0, facing -Z)
    const inX = Math.sin(th), inZ = Math.cos(th);
    if (/_span_/.test(n)) {
      const k = DEPTH[kind] + 0.35;
      attach.push({ kind: 'wallBase', p: [p.p[0] + inX * k, p.p[1] + inZ * k], n: normalYaw(inX, inZ), road: false, len: /short/.test(n) ? 1.25 : 2.5, tag });
    } else if (/_post_|_end_/.test(n)) attach.push({ kind: 'post', p: [p.p[0], p.p[1]], n: normalYaw(-inX, -inZ), road: false, tag });
    else if (n.startsWith('gate_') && !/doors/.test(n)) attach.push({ kind: 'door', p: [p.p[0] + inX * (DEPTH[kind] + 0.8), p.p[1] + inZ * (DEPTH[kind] + 0.8)], n: normalYaw(inX, inZ), road: true, tag });
  }
  return { pieces, attach };
}

/** The town wall (our townwall pieces), outside on the right of travel. */
export const genWall = (path: V2[], seed: number, gate: number | number[] | null = null, tag = 'wall') => genLine('townwall', path, seed, gate, tag);
/** A fence (our fence pieces), outside on the right of travel. */
export const genFence = (path: V2[], seed: number, gate: number | null = null, tag = 'fence') => genLine('fence', path, seed, gate, tag);
