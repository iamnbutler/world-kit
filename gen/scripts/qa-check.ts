// Headless placement checks: runs the generator (composeTown + dressTown +
// seasonalize, as the corner scene does) over many seeds and flags placement faults on free-standing
// props: towns (with and without the river) and villages (gen/village.ts, the form by seed).
// No browser: bun gen/scripts/qa-check.ts [seeds=1-60] [--list kind] [--town | --village] (both by default) [--density d]
import { composeTown, dressTown } from '../town';
import { composeVillage } from '../village';
import { seasonalize, squareArea } from '../furniture';
import { readFileSync } from 'node:fs';
const meta = JSON.parse(readFileSync('export/kit.json', 'utf8'));
const BAY = 2.5, ROAD = new Set(['path', 'square', 'trans', 'street']);
const [s0, s1] = (process.argv[2] ?? '1-60').split('-').map(Number), only = process.argv.includes('--list') ? process.argv[process.argv.indexOf('--list') + 1] : '';
const name = (m: string) => m.startsWith('own:') ? m.slice(4).split('#')[0] : '';
// things that should never stand on a road cell (trees, bushes, pens, hay, crops, logs)
const NOT_ON_ROAD = /^(tree_(?!planter)|bush_|hedge_|stump_|pig_pen|hay|haystack|heap_stooks|log_pile|woodpile|rock_|tuft_)/;
const SOLID = (n: string, pc: any) => pc?.slot === 'prop_ground' && !/^(tuft_|flowers_|pigeons|geese|chickens|cat_|dog_|leaves|puddle|snow_)/.test(n);
type Hit = { seed: number | string; kind: string; what: string; at: [number, number]; note?: string };
const hits: Hit[] = [];
const SEASONS = ['summer', 'autumn', 'winter', 'spring'];
const DENS = process.argv.includes('--density') ? Number(process.argv[process.argv.indexOf('--density') + 1]) : undefined;   // default: the town's own (dense)
const towns = !process.argv.includes('--village'), villages = !process.argv.includes('--town');
const FORMS = ['green', 'street', 'crossroads'] as const;
const runs: { seed: number; label: number | string; make: (season: any) => any }[] = [];
for (let seed = s0; seed <= (s1 ?? s0); seed++) {
  if (towns) for (const river of [false, true]) runs.push({ seed, label: river ? -seed : seed, make: (season) => composeTown(seed, { river, season, levels: seed % 2 === 1, density: DENS }) });
  if (villages) runs.push({ seed, label: `v${seed}${FORMS[seed % 3][0]}`, make: (season) => composeVillage(seed, { season, form: FORMS[seed % 3] }) });
}
for (const run of runs) {
  const seed = run.seed;
  const season = SEASONS[seed % 4] as any;
  const t = run.make(season);
  const props = seasonalize([...t.props, ...dressTown(t, meta)], meta, season) as any[];
  const hit = (kind: string, what: string, at: [number, number], note?: string) => hits.push({ seed: run.label, kind, what, at: [+at[0].toFixed(2), +at[1].toFixed(2)], note });
  const cellOf = (x: number, z: number) => { const i = Math.floor((x - t.X) / BAY), j = Math.floor((z - t.Z) / BAY); return i < 0 || j < 0 || i >= t.W || j >= t.H ? -1 : j * t.W + i; };
  const houseCell = new Map<number, string>(); for (const h of t.houses) for (const c of h.cells) houseCell.set(c, h.g);
  const doors = t.houses.map((h) => h.door);
  const solids: { n: string; p: [number, number]; y: number; r: number; h: number }[] = [], thin: { n: string; p: [number, number] }[] = [], cloths: any[] = [], frames: any[] = [];
  for (const p of props) {
    const n = name(p.m); if (!n) continue; const pc = meta.pieces[n];
    if (!pc) { hit('missing', n, p.p); continue; }
    if (pc.slot !== 'prop_ground' || p.g) continue;            // house parts and attachments ride their house
    const [x, z] = p.p, c = cellOf(x, z), k = c >= 0 ? t.kinds[c] : 'outside';
    if (NOT_ON_ROAD.test(n) && ROAD.has(k) && !inSquare(t, x, z)) hit('on-road', n, p.p, k);
    if (c >= 0 && houseCell.has(c)) {                           // inside a house body (not just against its wall)
      const i = c % t.W, j = Math.floor(c / t.W), lx = (x - t.X) / BAY - i, lz = (z - t.Z) / BAY - j;
      const inner = [[-1, 0], [1, 0], [0, -1], [0, 1]].every(([di, dj]) => houseCell.get((j + dj) * t.W + i + di) === houseCell.get(c)) || (lx > 0.3 && lx < 0.7 && lz > 0.3 && lz < 0.7);
      if (inner) hit('in-house', n, p.p, houseCell.get(c));
    }
    if (/^(lamppost|signpost|flagpole|bunting_pole|hitching)/.test(n)) thin.push({ n, p: p.p });
    if (n.startsWith('stall_cloth')) cloths.push(p); if (n.startsWith('stall_frame')) frames.push(p);
    if (SOLID(n, pc) && !thin.some((q) => q.p === p.p)) {
      for (const d of doors) if (Math.hypot(x - d[0], z - d[1]) < 0.75) hit('door', n, p.p, `door ${d.map((v) => v.toFixed(1))}`);
      const fp = pc.footprint ?? pc.size ?? [0.5, 0.5], s = typeof p.s === 'number' ? p.s : 1;
      solids.push({ n, p: p.p, y: p.y ?? 0, h: (pc.size?.[1] ?? 0.5) * s, r: (/^tree_(?!planter)/.test(n) ? 0.5 : Math.min(fp[0], fp[1]) / 2) * s });
    }
    if (!(Math.abs(x) <= t.size[0] / 2 && Math.abs(z) <= t.size[1] / 2)) hit('off-map', n, p.p);
    for (const L of t.levels) {                                  // upper level: the prop's y should be the level's
      const [x0, z0, x1, z1] = L.rect, inR = x > x0 + 0.3 && x < x1 - 0.3 && z > z0 + 0.3 && z < z1 - 0.3;
      if (inR && (p.y ?? 0) < L.y - 0.05 && !(L.holes ?? []).some((hp) => inPoly([x, z], hp))) hit('level-y', n, p.p, `y ${p.y ?? 0} vs ${L.y}`);
    }
  }
  for (const q of thin) for (const A of solids) if (A.r > 0.3 && Math.hypot(q.p[0] - A.p[0], q.p[1] - A.p[1]) < A.r) hit('pole-in', `${q.n} in ${A.n}`, q.p);
  for (const c of cloths) if (!frames.some((f) => Math.hypot(f.p[0] - c.p[0], f.p[1] - c.p[1]) < 0.05 && (f.y ?? 0) === (c.y ?? 0))) hit('orphan-cloth', name(c.m), c.p, `y ${c.y ?? 0}`);
  for (let a = 0; a < solids.length; a++) for (let b = a + 1; b < solids.length; b++) {
    const A = solids[a], B = solids[b], d = Math.hypot(A.p[0] - B.p[0], A.p[1] - B.p[1]);
    const [lo, hi] = A.y <= B.y ? [A, B] : [B, A], stacked = hi.y >= lo.y + 0.9 * lo.h;   // one resting on the other
    if (d < 0.7 * (A.r + B.r) && d > 0.05 && Math.abs(A.y - B.y) < 0.3 && !stacked && A.r > 0.25 && B.r > 0.25 && !(A.n.startsWith('stall') && B.n.startsWith('stall'))) hit('overlap', `${A.n} × ${B.n}`, A.p, d.toFixed(2));
  }
}
// the square's recipe may green its own patch, which can sit on the widened street (h 0)
function inSquare(t: any, x: number, z: number) { if (!t.square) return false; const q = squareArea(t.square.c, t.square.w, t.square.h); return Math.abs(x - q.c[0]) <= q.w / 2 + 0.5 && Math.abs(z - q.c[1]) <= q.h / 2 + 0.5; }
function inPoly(p: [number, number], poly: [number, number][]) { let c = false; for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) { const [xi, zi] = poly[i], [xj, zj] = poly[j]; if ((zi > p[1]) !== (zj > p[1]) && p[0] < ((xj - xi) * (p[1] - zi)) / (zj - zi) + xi) c = !c; } return c; }
const by = new Map<string, Hit[]>(); for (const h of hits) by.set(h.kind, [...(by.get(h.kind) ?? []), h]);
for (const [k, hs] of by) {
  const what = new Map<string, number>(); for (const h of hs) { const key = h.what.replace(/_(spring|autumn|winter)/g, ''); what.set(key, (what.get(key) ?? 0) + 1); }
  console.log(`\n${k}: ${hs.length} (seeds ${new Set(hs.map((h) => h.seed)).size})`);
  for (const [w, n] of [...what].sort((a, b) => b[1] - a[1]).slice(0, 12)) console.log(`  ${n}× ${w}`);
  if (k === only) for (const h of hs) console.log('   ', JSON.stringify(h));
}
