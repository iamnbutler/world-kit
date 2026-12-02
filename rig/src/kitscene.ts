// Shared helpers for kit scenes. Family scene files
// (src/families/<family>.ts) import from here and never from scenes.ts.
import type { Prop, SceneDesc, TimeDesc } from '../../families/houses/scenes';

export const DAY: TimeDesc = { sun: { dir: [-0.55, 1, 0.75], color: '#fff2dc', intensity: 2.5 }, sky: '#cfe0ff', ground: '#8a7458', hemi: 1.45, bg: '#1a1622', lights: false };
export const NIGHT: TimeDesc = { sun: { dir: [0.4, 1, 0.6], color: '#8ea6ff', intensity: 0.14 }, sky: '#1e2452', ground: '#0a0814', hemi: 0.22, bg: '#04030a', lights: true, tint: [0.34, 0.4, 0.74] } as TimeDesc;
export const DAWN: TimeDesc = { sun: { dir: [1, 0.2, -0.35], color: '#ffb48a', intensity: 1.25 }, sky: '#d8b8c8', ground: '#6a5048', hemi: 1.35, bg: '#1c1620', lights: false, tint: [1.02, 0.86, 0.8] } as TimeDesc;
export const WINTER_DAY: TimeDesc = { sun: { dir: [-0.55, 0.8, 0.75], color: '#f4f6ff', intensity: 2.1 }, sky: '#dfe8ff', ground: '#9aa0b0', hemi: 1.5, bg: '#1a1a26', lights: false, tint: [0.94, 0.97, 1.04] } as TimeDesc;
export const RAIN: TimeDesc = { sun: { dir: [-0.3, 1, 0.4], color: '#c8d0dc', intensity: 0.85 }, sky: '#8c96aa', ground: '#3a3e48', hemi: 1.3, bg: '#14161e', lights: true, tint: [0.78, 0.82, 0.9] } as TimeDesc;
export const DUSK: TimeDesc = { sun: { dir: [-1, 0.42, 0.25], color: '#ff9a62', intensity: 1.15 }, sky: '#6a68b0', ground: '#3a2a3a', hemi: 0.95, bg: '#120e1c', lights: true };

/** A kit piece standing on the ground at (x, z), turned r degrees (0 = its outer face toward -Z, away from the default camera; 180 = toward it). */
export const ground = (m: string, x: number, z: number, r = 0, y = 0): Prop => ({ m: `own:${m}`, p: [x, z], y, r });
/** A piece fixed to a wall face: wall plane z = wz facing +Z (face 1) or -Z (face -1), at x and height y.
 *  light: [outward, dy] from the mount for a warm point light (lanterns). */
export const onWall = (m: string, x: number, wz: number, y: number, face: 1 | -1, light?: [number, number]): Prop =>
  ({ m: `own:${m}`, p: [x, wz], y, r: face > 0 ? 180 : 0, ...(light ? { pl: [x, y + light[1], wz + face * light[0]] as [number, number, number] } : {}) });

/** The stand-in for scale on every sheet: Dawnmere's Vanguard (families/figures), 2.4 tall. */
export const HERO = 'own:figure_vanguard_medium';

/** A kit sheet: pieces in rows on plain ground, outer faces toward the default camera.
 *  rows: lists of piece names (or [name, spacing]); every row starts at x0, rows step dz. */
export function sheet(name: string, rows: (string | [string, number])[][], o: { dx?: number; dz?: number; hero?: boolean } = {}): SceneDesc {
  const dx = o.dx ?? 3, dz = o.dz ?? 4, props: Prop[] = [];
  rows.forEach((row, j) => {
    let x = -((row.length - 1) * dx) / 2;
    for (const it of row) { const [m, w] = typeof it === 'string' ? [it, dx] : it; props.push(ground(m, x, (j - (rows.length - 1) / 2) * dz, 180)); x += w; }
  });
  return {
    name, size: [40, 32], base: 'grass', focus: [0, 0], time: 'day', times: { day: DAY, dusk: DUSK }, regions: [], props, lights: [],
    actors: o.hero === false ? [] : [{ id: 'hero', model: HERO, at: [-((rows[0]?.length ?? 1) * dx) / 2 - 1.5, 0], face: 15, do: { type: 'idle' as const } }],
  };
}
