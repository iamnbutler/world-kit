// Ragged edges where a road surface meets grass.
// The pieces (families/ground/build.py) each wander up to 0.3 either side of the tile line, four
// profiles per surface, mirrored with scale x -1. edgeFor picks the profile and the mirror from the
// edge's place along its line, so two neighbouring pieces never match, and gives about a third of a
// cobble edge, in runs of two, the bare-earth strip (CRITIQUE.md 4.1). Deterministic: no draws.
import type { V2 } from './types';

const PROFILES = 'abcd';
const hash = (a: number, b: number) => (((a * 73856093) ^ (b * 19349663)) >>> 0) % 9973;

/** The piece (without 'own:') and scale for a grass edge at p, turned r degrees (as placed). */
export function edgeFor(surf: 'cobble' | 'path', p: V2, r: number, seed = 0): { m: string; s?: [number, number, number] } {
  const ew = Math.round(((r % 180) + 180) % 180) !== 90;           // the edge runs along X at turns 0 / 180
  const along = Math.round((ew ? p[0] : p[1]) / 2.5), line = Math.round((ew ? p[1] : p[0]) / 1.25) * 2 + (ew ? 0 : 1);
  const h = hash(line, seed);
  const k = (((along * 3 + h) % 8) + 8) % 8;                       // steps of 3 mod 8: the profile always changes
  // A mirrored edge is placed with scale x -1. Anything that bakes world matrices (rig/src/merge.ts, an exporter)
  // must flip triangle winding when the determinant is negative, or mirrored pieces render inside out.
  const mirror = k >= 4;
  const s: [number, number, number] | undefined = mirror ? [-1, 1, 1] : undefined;
  if (surf === 'cobble' && hash(Math.floor(along / 2) + 7919, h) % 3 === 0) return { m: 'edge_cobble_grass_earth_a', s: along % 2 ? [-1, 1, 1] : undefined };
  return { m: `edge_${surf}_grass_${PROFILES[k % 4]}`, s };
}
