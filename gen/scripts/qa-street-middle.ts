// CRITIQUE §7.1: the middle 60% of the main street's width stays clear of every prop (ground tiles, decals
// and animals that move aside don't count). Lists what stands there over many towns, by kind and by source.
// bun gen/scripts/qa-street-middle.ts [seeds=1-60] [--list]
import { composeTown, dressTown } from '../town';
import { seasonalize, squareArea } from '../furniture';
import { readFileSync } from 'node:fs';
const meta = JSON.parse(readFileSync('export/kit.json', 'utf8'));
const [s0, s1] = (process.argv[2] ?? '1-60').split('-').map(Number), list = process.argv.includes('--list'), BAY = 2.5;
const base = (m: string) => m.replace(/^own:/, '').split('#')[0].split('~')[0].split('@')[0].replace(/_(spring|summer|autumn|winter)$/, '');
const IGNORE = /^(tuft_|pigeons|geese|chickens|cat_|dog_|leaves|puddle|snow_)/;
const hits = new Map<string, number>(); let towns = 0; const where: string[] = [];
for (let seed = s0; seed <= (s1 ?? s0); seed++) for (const river of [false, true]) {
  const season = ['summer', 'autumn', 'winter', 'spring'][seed % 4] as any;
  const t: any = composeTown(seed, { river, season, levels: seed % 2 === 1 }); towns++;
  const zN = t.Z + t.HN * BAY, zS = t.Z + (t.HN + t.HST) * BAY, zc = (zN + zS) / 2, half = 0.3 * (zS - zN), sq = t.square ? squareArea(t.square.c, t.square.w, t.square.h) : null;
  for (const [props, from] of [[t.props, 'town'], [seasonalize(dressTown(t, meta), meta, season), 'dress']] as [any[], string][]) for (const p of props) {
    if (!p.m.startsWith('own:')) continue;
    const n = base(p.m); if (IGNORE.test(n) || meta.pieces[n]?.slot !== 'prop_ground') continue;
    if (Math.abs(p.p[1] - zc) >= half) continue;
    if (sq && Math.abs(p.p[0] - sq.c[0]) < sq.w / 2 + 0.5 && Math.abs(p.p[1] - sq.c[1]) < sq.h / 2 + 0.5) continue;   // the square is its own place
    const cx = Math.floor((p.p[0] - t.X) / BAY), cy = Math.floor((p.p[1] - t.Z) / BAY);
    if (cx < 0 || cx >= t.W || t.kinds[cy * t.W + cx] === 'square') continue;                            // inside the town, not a square
    if (t.river && Math.abs(p.p[0] - t.river.x) < (t.river.cols.length * BAY) / 2 + 0.5) continue;      // the bridge
    hits.set(`${n} (${from})`, (hits.get(`${n} (${from})`) ?? 0) + 1);
    if (list && where.length < 16) where.push(`${river ? -seed : seed} ${n} [${p.p.map((v: number) => v.toFixed(1))}] ${(p.p[1] - zc).toFixed(2)} off the middle, street ${(zS - zN).toFixed(1)} wide (${from})`);
  }
}
const total = [...hits.values()].reduce((a, b) => a + b, 0);
console.log(`street middle (60%) over ${towns} towns: ${total} props`);
for (const [n, k] of [...hits].sort((a, b) => b[1] - a[1]).slice(0, 25)) console.log(`  ${k}× ${n}`);
for (const w of where) console.log('   ', w);
