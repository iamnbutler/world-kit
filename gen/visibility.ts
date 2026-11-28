// Per-view occlusion under the kit camera (docs/design/camera-and-visibility.md rules 3 and 7).
//
// The camera is orthographic, 32° above the horizon, so a height h hides 1.6 h of ground behind it, away
// from the camera. This builds a heightmap of everything that stands up and doesn't fade (house cores,
// roofs as prisms, chimneys, landmarks, the town wall) and, for each view, marches from a ground point
// toward the camera: the point is hidden if anything along that line stands above the line of sight.
// Trees aren't counted: their crowns fade (kit fade_box).
//
// Views are named by the side the camera stands on: 'S' is yaw 0 (the camera south of the town, looking
// north), then every 45°. The four axis views are S, E, N, W.
import type { Prop } from '../families/houses/scenes';

export const TAN32 = Math.tan((32 * Math.PI) / 180);
export const VIEWS: { name: string; c: [number, number] }[] = ['S', 'SE', 'E', 'NE', 'N', 'NW', 'W', 'SW'].map((name, k) => {
  const a = (k * Math.PI) / 4;   // S = +Z, E = +X, N = -Z, W = -X: the direction toward the camera
  return { name, c: [Math.sin(a), Math.cos(a)] as [number, number] };
});
export const AXIS = ['S', 'E', 'N', 'W'];

export type HeightMap = { x0: number; z0: number; res: number; nx: number; nz: number; h: Float32Array; at: (x: number, z: number) => number };

const nm = (m: string) => (m.startsWith('own:') ? m.slice(4).split('#')[0].split('@')[0].split('!')[0] : '');
const TAN40 = Math.tan((40 * Math.PI) / 180);

/** A heightmap (top of whatever stands there, world y) over [x0, z0]-[x1, z1] at res, from placed props. */
export function heightMap(props: Prop[], meta: any, rect: [number, number, number, number], res = 0.5): HeightMap {
  const [x0, z0, x1, z1] = rect, nx = Math.ceil((x1 - x0) / res), nz = Math.ceil((z1 - z0) / res);
  const h = new Float32Array(nx * nz);
  // stamp a shape given in its local frame: (lx, lz) half extents, top(lx, lz) the height there
  const stamp = (p: Prop, hx: number, hz: number, top: (lx: number, lz: number) => number) => {
    const t = ((p.r ?? 0) * Math.PI) / 180, co = Math.cos(t), si = Math.sin(t), [cx, cz] = p.p;
    const R = Math.hypot(hx, hz);
    const i0 = Math.max(0, Math.floor((cx - R - x0) / res)), i1 = Math.min(nx - 1, Math.ceil((cx + R - x0) / res));
    const j0 = Math.max(0, Math.floor((cz - R - z0) / res)), j1 = Math.min(nz - 1, Math.ceil((cz + R - z0) / res));
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
      const wx = x0 + (i + 0.5) * res - cx, wz = z0 + (j + 0.5) * res - cz;
      // world = (lx co + lz si, -lx si + lz co): the inverse
      const lx = wx * co - wz * si, lz = wx * si + wz * co;
      if (Math.abs(lx) > hx || Math.abs(lz) > hz) continue;
      const v = top(lx, lz), k = j * nx + i;
      if (v > h[k]) h[k] = v;
    }
  };
  for (const p of props) {
    const y = p.y ?? 0;
    if (p.m.startsWith('core:')) {
      const [w, hh, d] = p.m.slice(5).split('x').map(Number);
      stamp(p, w / 2 + 0.3, d / 2 + 0.3, () => y + hh);   // the core sits 0.3 inside the walls
      continue;
    }
    const n = nm(p.m); if (!n) continue;
    const pc = meta.pieces[n]; if (!pc) continue;
    const slot: string = pc.slot ?? '';
    if (/^roof/.test(slot) && pc.apex && pc.span) {
      // a roof as a prism: its ridge on local z = 0, falling at 40° to the eaves (0.45 past the walls)
      const len = (pc.size?.[0] ?? 2.5) / 2, half = pc.span / 2 + 0.45;
      stamp(p, len, half, (_lx, lz) => y + Math.max(0.1, pc.apex - Math.abs(lz) * TAN40));
    } else if (slot === 'chimney') {
      stamp(p, 0.55, 0.55, () => y + (pc.size?.[1] ?? 2));
    } else if (slot === 'landmark' || slot === 'extension' || slot === 'extension_end') {
      const fp = pc.footprint ?? [pc.size?.[0] ?? 1, 1];
      stamp(p, fp[0] / 2, fp[1] / 2, () => y + (pc.size?.[1] ?? 3));
    } else if (p.g === 'town-wall' && /^line_/.test(slot)) {
      stamp(p, (pc.size?.[0] ?? 2.5) / 2, 0.6, () => y + (pc.size?.[1] ?? 4));
    }
  }
  const at = (x: number, z: number) => { const i = Math.floor((x - x0) / res), j = Math.floor((z - z0) / res); return i < 0 || j < 0 || i >= nx || j >= nz ? 0 : h[j * nx + i]; };
  return { x0, z0, res, nx, nz, h, at };
}

/** Is the ground point (x, z) at height y hidden from the camera on side c? reach: how far to march. */
export function hidden(H: HeightMap, x: number, z: number, y: number, c: [number, number], reach = 40): boolean {
  const own = H.at(x, z);
  if (own > y + 0.05) return false;   // standing on or in a building: not a ground point
  for (let t = 0.25; t <= reach; t += 0.25) if (H.at(x + c[0] * t, z + c[1] * t) > y + t * TAN32 + 0.05) return true;
  return false;
}

/** The share of points hidden per view. pts: [x, z, y] ground points. */
export function hiddenShare(H: HeightMap, pts: [number, number, number][], views = VIEWS): Record<string, number> {
  const out: Record<string, number> = {};
  for (const v of views) out[v.name] = pts.length ? pts.filter(([x, z, y]) => hidden(H, x, z, y, v.c)).length / pts.length : 0;
  return out;
}
