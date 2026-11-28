// CRITIQUE §4.3: the camera's side of the main street (south, +z, at yaw 0) keeps a 4-unit band clear of
// trees, and anything growing there stays under 1.2 tall. Counts what breaks it over many towns.
// bun gen/scripts/qa-street-front.ts [seeds=1-60] [--list]
import { composeTown, dressTown } from '../town';
import { seasonalize } from '../furniture';
import { readFileSync } from 'node:fs';
const meta = JSON.parse(readFileSync('export/kit.json', 'utf8'));
const [s0, s1] = (process.argv[2] ?? '1-60').split('-').map(Number), list = process.argv.includes('--list');
const BAY = 2.5, BAND = 4, LOW = 1.2;
const base = (m: string) => m.replace(/^own:/, '').split('#')[0].split('~')[0].replace(/_(spring|summer|autumn|winter)$/, '');
const GROWS = /^(tree_(?!stump|planter)|bush_|hedge_)/;
const height = (n: string, p?: any) => (meta.pieces[n]?.size?.[1] ?? 0) * (p?.s?.[1] ?? 1);
const hits = new Map<string, number>(), src = { town: 0, dress: 0 }; let towns = 0; const where: string[] = [];
for (let seed = s0; seed <= (s1 ?? s0); seed++) for (const river of [false, true]) {
  const season = ['summer', 'autumn', 'winter', 'spring'][seed % 4] as any;
  const t: any = composeTown(seed, { river, season, levels: seed % 2 === 1 }); towns++;
  const zS = t.Z + (t.HN + t.HST) * BAY;
  const check = (props: any[], from: 'town' | 'dress') => { for (const p of props) {
    const n = base(p.m); if (!GROWS.test(n)) continue;
    const dz = p.p[1] - zS; if (dz < 0 || dz >= BAND) continue;
    const tree = n.startsWith('tree_'), tall = height(n, p) >= LOW;
    if (!tree && !tall) continue;
    hits.set(n, (hits.get(n) ?? 0) + 1); src[from]++;
    if (list && where.length < 30) where.push(`${river ? -seed : seed} ${n} [${p.p.map((v: number) => v.toFixed(1))}] dz ${dz.toFixed(1)} (${from})`);
  } };
  check(t.props, 'town'); check(seasonalize(dressTown(t, meta), meta, season), 'dress');
}
const total = [...hits.values()].reduce((a, b) => a + b, 0);
console.log(`street front (${BAND} south of the street) over ${towns} towns: ${total} trees or growth over ${LOW} tall (town ${src.town}, dressing ${src.dress})`);
for (const [n, k] of [...hits].sort((a, b) => b[1] - a[1])) console.log(`  ${k}× ${n}`);
for (const w of where) console.log('   ', w);
