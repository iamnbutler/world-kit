// List the generated props near a point: bun gen/scripts/qa-near.ts seed x z [r=2] [river] [levels 0/1] [season]
import { composeTown, dressTown } from '../town';
import { seasonalize } from '../furniture';
import { readFileSync } from 'node:fs';
const meta = JSON.parse(readFileSync('export/kit.json', 'utf8'));
const [seed, x, z, r = '2', river = '0', levels, season = 'summer'] = process.argv.slice(2);
const t = composeTown(+seed, { river: river === '1', season: season as any, levels: levels === undefined ? undefined : levels === '1' });
const ps = seasonalize([...t.props, ...dressTown(t, meta)], meta, season) as any[];
console.log('square', JSON.stringify(t.square && { c: t.square.c, w: t.square.w, h: t.square.h, hall: t.square.hall }), 'levels', JSON.stringify(t.levels.map((l) => l.rect)));
for (const p of ps) { const d = Math.hypot(p.p[0] - +x, p.p[1] - +z); if (d < +r && !/ground_|path_|edge_grass/.test(p.m)) console.log(d.toFixed(2), p.m, p.p.map((v: number) => +v.toFixed(2)), 'y', p.y ?? 0, p.g ?? ''); }
