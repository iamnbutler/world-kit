// Depth caps (CONVENTIONS Sizes, visibility.md rule 2): a building's longer side is at most 7.5 for one or two
// storeys, 10 where the roof is broken (an L house's cross gable) or on three storeys; the s84 and s100 roofs only
// on three storeys, halls and landmarks. Counts every generated house over the seeds; no browser.
// bun gen/scripts/qa-depth.ts [seeds=1-60] [path to town.ts]
const [range = '1-60', mod = '../town'] = process.argv.slice(2);
const { composeTown } = await import(mod);
const [s0, s1] = range.split('-').map(Number);
const nm = (m: string) => m.replace(/^own:/, '').split('#')[0].split('@')[0].split('~')[0];
let n = 0, long = 0, longBad = 0, deep = 0, deepBad = 0; const by: Record<string, number> = {}; const bad: string[] = [];
for (let seed = s0; seed <= (s1 ?? s0); seed++) for (const river of [false, true]) {
  const t = composeTown(seed, { river, season: 'summer', levels: seed % 2 === 1 });
  for (const h of t.houses as any[]) {
    n++;
    const W = t.layout?.W ?? t.W;
    const xs = h.cells.map((i: number) => i % W), ys = h.cells.map((i: number) => Math.floor(i / W));
    const side = Math.max(Math.max(...xs) - Math.min(...xs) + 1, Math.max(...ys) - Math.min(...ys) + 1) * 2.5;
    const broken = h.ext.some((e: string) => /L wing/.test(e)) || h.storeys >= 3 || h.ext.includes('pend');
    const key = `${h.storeys}st ${side}`; by[key] = (by[key] ?? 0) + 1;
    if (side > 7.5) { long++; if (!broken) { longBad++; bad.push(`seed ${seed}${river ? 'r' : ''} ${h.g}: ${side} long, ${h.storeys} storeys (${h.ext.join(', ')})`); } }
    if (h.props.some((p: any) => /^roof_(gable|thatch)40_s(84|100)_/.test(nm(p.m)))) { deep++; if (h.storeys < 3 && !h.ext.includes('pend')) { deepBad++; bad.push(`seed ${seed}${river ? 'r' : ''} ${h.g}: s84/s100 roof on ${h.storeys} storeys`); } }
  }
}
console.log(`houses ${n} · longer side > 7.5: ${long} (${longBad} unbroken, under three storeys) · s84/s100 roofs: ${deep} (${deepBad} under three storeys, pends aside)`);
console.log('  by storeys and longer side:', Object.entries(by).sort().map(([k, v]) => `${k}: ${v}`).join(' · '));
for (const b of bad.slice(0, 8)) console.log('  ' + b);
process.exit(longBad + deepBad ? 1 : 0);
