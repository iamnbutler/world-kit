// Check every recipe against the kit: each piece it places is in export/kit.json (run `make index` first), no two
// copies of a piece stand at the same spot, its terrain grid (if any) is well formed, and the scene builds. Prints each recipe's pieces.
// Also that the public gallery's list (recipes/gallery.ts) names recipes that exist, each once.
//
//   bun recipes/check.ts            check, and list each recipe's piece count
//   bun recipes/check.ts --pieces   also list the pieces each one uses
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { RECIPES, recipePieces } from './recipes';
import { GALLERY } from './gallery';
import { terrainProblems } from '../rig/src/terrain';

const kit = JSON.parse(readFileSync(join(import.meta.dir, '../export/kit.json'), 'utf8'));
const names = new Set<string>();
let bad = 0;
const fail = (s: string) => { console.error(`  ✗ ${s}`); bad++; };
for (const r of RECIPES) {
  if (!/^[a-z0-9-]+$/.test(r.name)) fail(`${r.name}: a recipe's name is lower-case letters, digits and -`);
  if (names.has(r.name)) fail(`${r.name}: two recipes have this name`); names.add(r.name);
  if (!r.title || !r.blurb || !r.about || !r.notes?.length) fail(`${r.name}: needs a title, a blurb, an about and notes`);
  const built = r.build(kit);
  if (built.terrain) for (const e of terrainProblems(built.terrain)) fail(`${r.name}: ${e}`);
  const missing = recipePieces(r, kit).filter((p) => !kit.pieces[p.piece]);
  if (missing.length) fail(`${r.name}: not in the kit: ${missing.map((p) => p.piece).join(', ')}`);
  const seen = new Set<string>();
  for (const p of built.props) {
    if (!p.m.startsWith('own:')) continue;
    const k = `${p.m.split('#')[0]}@${p.p.map((v) => v.toFixed(2))},${(p.y ?? 0).toFixed(2)},${Math.round((((p.r ?? 0) % 360) + 360) % 360)}`;
    if (seen.has(k)) fail(`${r.name}: ${k} is placed twice`); seen.add(k);
  }
  const ps = recipePieces(r, kit);
  console.log(`${r.name}: ${ps.reduce((a, p) => a + p.n, 0)} placed, ${ps.length} different pieces`);
  if (process.argv.includes('--pieces')) console.log('  ' + ps.map((p) => `${p.piece}${p.n > 1 ? ' ×' + p.n : ''}`).join(', '));
}
for (const [i, n] of GALLERY.entries()) {
  if (!RECIPES.some((r) => r.name === n)) fail(`gallery.ts: ${n} is not a recipe`);
  if (GALLERY.indexOf(n) !== i) fail(`gallery.ts: ${n} is listed twice`);
}
console.log(`gallery: ${GALLERY.join(', ')}; ${RECIPES.length - GALLERY.length} internal demos`);
if (bad) { console.error(`${bad} problem${bad === 1 ? '' : 's'}`); process.exit(1); }
console.log(`${RECIPES.length} recipes, all pieces in the kit`);
