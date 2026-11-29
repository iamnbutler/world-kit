import { readFileSync } from 'node:fs';
import { RECIPES } from './recipes';
const kit = JSON.parse(readFileSync('export/kit.json', 'utf8'));
const r = RECIPES.find((x) => x.name === process.argv[2])!;
for (const p of r.build(kit).props) if (eval(process.argv[3])) console.log(p.m, p.p.map((v) => v.toFixed(2)).join(','), (p.y ?? 0).toFixed(2), p.r);
