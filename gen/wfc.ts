// Generator 3, areas: a small block resolved by wave function collapse on a grid of
// 2.5-unit cells. Each tile has a socket on each side (N, E, S, W); neighbours must match.
// The socket table is written here (no kit ships one), following marian42's scheme: a socket
// id per face, rotated variants generated automatically. Global rules checked after solving
// (restart on failure, like Felix Turner's backtracking): every plot touches a path or the
// square, and the path network is one piece reaching the entry.
//
// The tile set includes tees, crosses and path-to-cobble transitions, so the solver isn't starved;
// town.ts lays the kit's own ground pieces on the solved cells.
import { rng } from './types';

type S = 'p' | 'g' | 'c' | 'f';
type Tile = { name: string; sockets: [S, S, S, S]; weight: number; standin?: string };
const BASE: Tile[] = [
  { name: 'path_straight', sockets: ['p', 'g', 'p', 'g'], weight: 1.2 },
  { name: 'path_corner', sockets: ['p', 'p', 'g', 'g'], weight: 0.6 },
  { name: 'path_end', sockets: ['p', 'g', 'g', 'g'], weight: 0.35 },
  { name: 'path_tee', sockets: ['p', 'p', 'p', 'g'], weight: 0.35, standin: 'path tee — Nature & Terrain premium (path junctions)' },
  { name: 'path_cross', sockets: ['p', 'p', 'p', 'p'], weight: 0.12, standin: 'path cross — Nature & Terrain premium (path junctions)' },
  { name: 'plot', sockets: ['g', 'g', 'g', 'g'], weight: 9 },
  { name: 'field', sockets: ['f', 'f', 'f', 'f'], weight: 2.2 },
  { name: 'field_edge', sockets: ['f', 'g', 'g', 'g'], weight: 0.6 },
  { name: 'square', sockets: ['c', 'c', 'c', 'c'], weight: 0.8 },
  { name: 'square_edge', sockets: ['c', 'g', 'g', 'g'], weight: 0.6 },
  { name: 'path_to_square', sockets: ['c', 'g', 'p', 'g'], weight: 0.6, standin: 'path-to-cobble transition — Nature & Terrain premium' },
];
// which sockets may touch (symmetric)
const OK = new Set(['p-p', 'g-g', 'c-c', 'f-f']);
const fits = (a: S, b: S) => OK.has(`${a}-${b}`);

export type Variant = { tile: Tile; rot: number; sockets: [S, S, S, S] }; // rot in quarter turns clockwise (seen from above, N up)
const VARIANTS: Variant[] = [];
for (const t of BASE) {
  const seen = new Set<string>();
  for (let r = 0; r < 4; r++) {
    const s = [0, 1, 2, 3].map((i) => t.sockets[(i - r + 4) % 4]) as [S, S, S, S];
    const k = s.join('');
    if (seen.has(k)) continue;
    seen.add(k);
    VARIANTS.push({ tile: t, rot: r, sockets: s });
  }
}
export const SOCKET_TABLE = VARIANTS.map((v) => ({ tile: v.tile.name, rot: v.rot * 90, N: v.sockets[0], E: v.sockets[1], S: v.sockets[2], W: v.sockets[3], standin: !!v.tile.standin }));

const DIRS: [number, number][] = [[0, -1], [1, 0], [0, 1], [-1, 0]]; // N E S W (z down)

export type BlockSpec = { x: number; z: number; w: number; h: number; seed: number; entry: { side: 'N' | 'S' | 'E' | 'W'; at: number }; weights?: Record<string, number>; maxRoad?: number };
export type Block = { cells: (Variant | null)[]; w: number; h: number; tries: number; spec: BlockSpec; plots?: number[] };

export const wfcFails: Record<string, number> = {};
export function solveBlock(spec: BlockSpec): Block {
  const { w, h } = spec;
  for (let attempt = 0; attempt < 400; attempt++) {
    const R = rng(spec.seed * 7919 + attempt);
    const dom: number[][] = Array.from({ length: w * h }, () => VARIANTS.map((_, i) => i));
    // border: outside sockets must be grass, except the entry
    const border = (x: number, y: number, d: number): S | null => {
      const ox = x + DIRS[d][0], oy = y + DIRS[d][1];
      if (ox >= 0 && oy >= 0 && ox < w && oy < h) return null;
      const side = 'NESW'[d];
      const along = side === 'N' || side === 'S' ? x : y;
      return side === spec.entry.side && along === spec.entry.at ? 'p' : 'g';
    };
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) for (let d = 0; d < 4; d++) {
      const b = border(x, y, d);
      if (b) dom[y * w + x] = dom[y * w + x].filter((vi) => VARIANTS[vi].sockets[d] === b);
    }
    // a main street: the first three cells in from the entry carry the road straight on
    for (let k = 0; k < 3; k++) {
      const ex = spec.entry.side === 'N' || spec.entry.side === 'S' ? spec.entry.at : spec.entry.side === 'W' ? k : w - 1 - k;
      const ey = spec.entry.side === 'W' || spec.entry.side === 'E' ? spec.entry.at : spec.entry.side === 'N' ? k : h - 1 - k;
      const din = 'NESW'.indexOf(spec.entry.side), dout = (din + 2) % 4;
      dom[ey * w + ex] = dom[ey * w + ex].filter((vi) => VARIANTS[vi].sockets[din] === 'p' && (k < 2 ? VARIANTS[vi].sockets[dout] === 'p' || VARIANTS[vi].sockets[(din + 1) % 4] === 'p' : true));
    }
    const propagate = (start: number[]) => {
      const stack = [...start];
      while (stack.length) {
        const ci = stack.pop()!; const cx = ci % w, cy = Math.floor(ci / w);
        for (let d = 0; d < 4; d++) {
          const nx = cx + DIRS[d][0], ny = cy + DIRS[d][1];
          if (nx < 0 || ny < 0 || nx >= w || ny >= h) continue;
          const ni = ny * w + nx, od = (d + 2) % 4;
          const before = dom[ni].length;
          dom[ni] = dom[ni].filter((vj) => dom[ci].some((vi) => fits(VARIANTS[vi].sockets[d], VARIANTS[vj].sockets[od])));
          if (dom[ni].length === 0) return false;
          if (dom[ni].length < before) stack.push(ni);
        }
      }
      return true;
    };
    if (!propagate(dom.map((_, i) => i))) { wfcFails.init = (wfcFails.init ?? 0) + 1; continue; }
    let ok = true;
    for (;;) {
      let best = -1, bestE = Infinity;
      for (let i = 0; i < dom.length; i++) if (dom[i].length > 1) { const e = dom[i].length + R() * 0.5; if (e < bestE) { bestE = e; best = i; } }
      if (best < 0) break;
      const ws = dom[best].map((vi) => spec.weights?.[VARIANTS[vi].tile.name] ?? VARIANTS[vi].tile.weight);
      let r = R() * ws.reduce((a, b) => a + b, 0), pick = dom[best][0];
      for (let k = 0; k < ws.length; k++) { r -= ws[k]; if (r <= 0) { pick = dom[best][k]; break; } }
      dom[best] = [pick];
      if (!propagate([best])) { ok = false; break; }
    }
    if (!ok) { wfcFails.contradiction = (wfcFails.contradiction ?? 0) + 1; continue; }
    const cells = dom.map((d) => VARIANTS[d[0]]);
    // global rules
    const isRoad = (i: number) => /^path|^square/.test(cells[i].tile.name);
    let bad = false;
    // every plot touches a road: grass cells beside a road are house plots; the rest are yards
    const touches = (i: number) => { const x = i % w, y = Math.floor(i / w); return DIRS.some(([dx, dy]) => { const nx = x + dx, ny = y + dy; return nx >= 0 && ny >= 0 && nx < w && ny < h && isRoad(ny * w + nx); }); };
    const plotIx = cells.map((c, i) => (c.tile.name === 'plot' && touches(i) ? i : -1)).filter((i) => i >= 0);
    // one connected road network that includes the entry cell
    const ex = spec.entry.side === 'W' ? 0 : spec.entry.side === 'E' ? w - 1 : spec.entry.at;
    const ey = spec.entry.side === 'N' ? 0 : spec.entry.side === 'S' ? h - 1 : spec.entry.at;
    const seen = new Set<number>([ey * w + ex]); const q = [ey * w + ex];
    while (q.length) { const i = q.pop()!; const x = i % w, y = Math.floor(i / w); for (const [dx, dy] of DIRS) { const ni = (y + dy) * w + x + dx; if (x + dx >= 0 && y + dy >= 0 && x + dx < w && y + dy < h && !seen.has(ni) && isRoad(ni)) { seen.add(ni); q.push(ni); } } }
    const roads = cells.filter((_, i) => isRoad(i)).length;
    if (!bad && seen.size !== roads) { bad = true; wfcFails.disconnected = (wfcFails.disconnected ?? 0) + 1; }
    if (!bad && (roads < 6 || roads > cells.length * (spec.maxRoad ?? 0.4))) { bad = true; wfcFails.roadCount = (wfcFails.roadCount ?? 0) + 1; }
    const plots = plotIx.length;
    if (!bad && plots < cells.length * 0.25) { bad = true; wfcFails.fewPlots = (wfcFails.fewPlots ?? 0) + 1; }
    if (!bad) return { cells, w, h, tries: attempt + 1, spec, plots: plotIx };
  }
  return { cells: Array(w * h).fill(null), w, h, tries: 400, spec };
}

