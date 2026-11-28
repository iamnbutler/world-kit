// Shared types for the generators. Each generator is a pure function of its parameters and
// a seed: same input, same pieces. Pieces are kit models (by manifest key) or stand-ins
// (plain geometry, marked so the page can label them). Attachment points are where
// decoration may go; each knows its kind and which way faces a road.
export type V2 = [number, number];
export type Piece = {
  m: string;                 // manifest key, or 'standin:<name>' / 'roof:<id>' for generated meshes
  p: [number, number, number];
  r?: number;                // yaw, radians
  s?: [number, number, number];
  remap?: { only?: string[]; ramps?: Record<string, string>; pattern?: 'shingle' };
  standin?: string;          // why this is a stand-in: the missing piece it replaces
  tag?: string;              // owner generator id
};
export type AttachKind = 'wallBase' | 'blankWall' | 'corner' | 'door' | 'roofEdge' | 'post' | 'pathEdge' | 'plotCorner';
export type Attach = { kind: AttachKind; p: V2; n: number /* outward normal yaw: atan2(nx, nz) */; road: boolean; len?: number; tag?: string };
export type GenOut = { pieces: Piece[]; attach: Attach[]; roofs?: RoofSpec[]; clear?: { p: V2; r: number }[] };
export type RoofSpec = { id: string; poly: V2[]; base: number; pitch: number; eave: number; style: 'kit-tiles' | 'courses'; ramp?: string };

/** Small deterministic RNG (mulberry32). */
export function rng(seed: number) {
  let a = seed >>> 0;
  const f = () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  return Object.assign(f, {
    pick: <T,>(xs: T[]) => xs[Math.floor(f() * xs.length)],
    range: (a: number, b: number) => a + (b - a) * f(),
  });
}
export const yawOf = (dx: number, dz: number) => Math.atan2(-dz, dx); // rotation.y that turns local +x onto (dx, dz)
export const normalYaw = (nx: number, nz: number) => Math.atan2(nx, nz);
export const BAY = 2.5;     // both modular kits on one grid: 2 m × 1.25
