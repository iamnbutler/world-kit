// CRITIQUE §6, street lamps: per town, the main street's posts (lamppost_a on the two street edges), how far
// each base stands into the street (at most 0.2), posts in the poor district (none, lanes included), and
// the longest stretch along a side without one. bun gen/scripts/qa-lamps.ts [seeds=1-60]
import { composeTown, dressTown } from '../town';
import { readFileSync } from 'node:fs';
const meta = JSON.parse(readFileSync('export/kit.json', 'utf8'));
const [s0, s1] = (process.argv[2] ?? '1-60').split('-').map(Number), BAY = 2.5;
let towns = 0, posts = 0, deep = 0, poorPosts = 0, maxIn = 0; const gaps: number[] = [];
for (let seed = s0; seed <= (s1 ?? s0); seed++) for (const river of [false, true]) {
  const t: any = composeTown(seed, { river, season: 'summer', levels: seed % 2 === 1 }); towns++;
  const props = [...t.props, ...dressTown(t, meta)], zN = t.Z + t.HN * BAY, zS = t.Z + (t.HN + t.HST) * BAY;
  const dist = (x: number) => t.districts[Math.min(2, Math.max(0, Math.floor(((x - t.X) / (t.W * BAY)) * 3)))];
  const lamps = props.filter((p: any) => /^own:lamppost_[ab]$/.test(p.m));
  poorPosts += lamps.filter((p: any) => dist(p.p[0]) === 'poor').length;
  for (const [edge, inward] of [[zN, 1], [zS, -1]]) {
    const side = lamps.filter((p: any) => p.m === 'own:lamppost_a' && Math.abs(p.p[1] - edge) < 1.5);
    posts += side.length;
    for (const p of side) { const into = (p.p[1] - edge) * inward; maxIn = Math.max(maxIn, into); if (into > 0.2 + 1e-3) deep++; }
    const xs = side.map((p: any) => p.p[0]).sort((a: number, b: number) => a - b), stops = [t.X + 1, ...xs, t.X + t.W * BAY - 1];
    // gaps that aren't wholly in the poor district
    // the square's frontage is lit by its recipe: a stretch across it isn't a gap
    const sq = t.square && (t.square.c[1] < zN) === (inward > 0) ? [t.square.c[0] - t.square.w / 2, t.square.c[0] + t.square.w / 2] : null;
    if (sq) stops.push(...sq);
    const third = (t.W * BAY) / 3; for (const x of [1, 2].map((k) => t.X + k * third)) if ((dist(x - 0.1) === 'poor') !== (dist(x + 0.1) === 'poor')) stops.push(x);
    stops.sort((a: number, b: number) => a - b);
    for (let k = 0; k + 1 < stops.length; k++) if (dist((stops[k] + stops[k + 1]) / 2) !== 'poor' && !(sq && stops[k] >= sq[0] - 1e-6 && stops[k + 1] <= sq[1] + 1e-6)) gaps.push(stops[k + 1] - stops[k]);
  }
}
gaps.sort((a, b) => a - b);
console.log(`lamps over ${towns} towns: ${posts} street posts (${(posts / towns).toFixed(1)} a town), ${deep} more than 0.2 into the street (deepest ${maxIn.toFixed(2)}), ${poorPosts} posts in the poor district, longest gap ${gaps.at(-1)?.toFixed(1)} (95th pct ${gaps[Math.floor(gaps.length * 0.95)]?.toFixed(1)})`);
