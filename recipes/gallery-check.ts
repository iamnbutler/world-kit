// The public gallery lists only the recipes in recipes/gallery.ts, whatever else exists or was published before.
// Runs main's real path, plan.ts then publish.ts, against a media store faked on localhost, from a published index
// that still holds every recipe (as main.json did before the gallery was curated), with a demo added since that
// nobody promoted. Checks:
//   - plan.ts renders no demo, and its fingerprints (the next index's `inputs`) cover only the gallery;
//   - publish.ts --carry lists exactly the gallery, in its order: a changed one freshly rendered, the rest carried
//     over intact; no demo carried over from the old index or picked up from a render folder that has them all;
//   - publish.ts without --carry (a whole render folder, as `make recipes` writes) lists only the gallery too;
//   - plan.ts --also refuses a demo, and --full renders only the gallery.
//
//   bun recipes/gallery-check.ts        (make index first; CI runs it)
import { spawnSync } from 'node:child_process';
import { mkdtempSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { RECIPES } from './recipes';
import { GALLERY } from './gallery';

const REPO = join(import.meta.dir, '..');
const T = mkdtempSync(join(tmpdir(), 'wk-gallery-'));
const NEW = 'new-demo';
let bad = 0;
const ok = (cond: boolean, what: string) => { console.log(`${cond ? '  ✓' : '  ✗'} ${what}`); if (!cond) bad++; };
const eq = (a: unknown, b: unknown) => JSON.stringify(a) === JSON.stringify(b);

// a recipe added after the gallery was chosen, loaded into the same RECIPES the scripts import
const preload = join(T, 'new-demo.ts');
writeFileSync(preload, `import { RECIPES } from ${JSON.stringify(join(REPO, 'recipes/recipes.ts'))};
const base = RECIPES.find((r) => r.name === 'fountain-court')!;
RECIPES.push({ ...base, name: ${JSON.stringify(NEW)}, title: 'A new demo', blurb: 'Not promoted' });\n`);
const run = (script: string, args: string[], env: Record<string, string> = {}) =>
  spawnSync('bun', ['--preload', preload, join(REPO, script), ...args], { cwd: REPO, encoding: 'utf8', env: { ...process.env, ...env } });
const LOOK = ['--look', 'recipes/gallery.ts'];

// this commit's fingerprints, from a plan against nothing
const p0 = run('rig/render/plan.ts', [...LOOK, '--against', join(T, 'none.json'), '--out', join(T, 'p0')]);
if (p0.status !== 0) { console.error(p0.stdout, p0.stderr); process.exit(1); }
const cur = JSON.parse(readFileSync(join(T, 'p0/inputs.json'), 'utf8'));

// the old index: every piece and every recipe of the time (not the new demo), each with an image; the gallery's
// fingerprints match this commit's but crossroads', so only it should render
const png = (tag: string) => Buffer.concat([Buffer.from('89504e470d0a1a0a', 'hex'), Buffer.from(tag)]);
const sha = (b: Buffer) => new Bun.CryptoHasher('sha256').update(b).digest('hex');
const OLD = RECIPES.filter((r) => r.name !== NEW).map((r) => r.name);
const oldRecipes = Object.fromEntries(OLD.map((n) => {
  const r = RECIPES.find((x) => x.name === n)!;
  return [n, { v: `old-${n}`, title: r.title, blurb: r.blurb, views: { y45: { sha256: sha(png(`old ${n}`)), w: 10, h: 10 } } }];
}));
const old = {
  kit: 'old', made: '2026-12-02T14:39:05.229Z', base: 'x', recipes: oldRecipes,
  pieces: Object.fromEntries(Object.keys(cur.pieces).map((n) => [n, { v: 'p', views: { y45: { sha256: sha(png(n)), w: 1, h: 1 } } }])),
  inputs: { ...cur, recipes: Object.fromEntries(OLD.map((n) => [n, n === 'crossroads' ? 'changed' : (cur.recipes[n] ?? 'unchanged')])) },
};
console.log(`old index: ${Object.keys(old.pieces).length} pieces, ${OLD.length} recipes; this commit: ${RECIPES.length + 1} recipes with the new demo, gallery ${GALLERY.join(', ')}`);
writeFileSync(join(T, 'old.json'), JSON.stringify(old));

console.log('plan.ts against the old index');
const plan = run('rig/render/plan.ts', [...LOOK, '--against', join(T, 'old.json'), '--out', join(T, 'plan')]);
if (plan.status !== 0) { console.error(plan.stdout, plan.stderr); process.exit(1); }
const toRender = readFileSync(join(T, 'plan/recipes.txt'), 'utf8').split('\n').filter(Boolean);
const inputs = JSON.parse(readFileSync(join(T, 'plan/inputs.json'), 'utf8'));
ok(eq(toRender, ['crossroads']), `renders only the changed gallery recipe: ${toRender.join(' ') || '(none)'}`);
ok(eq(Object.keys(inputs.recipes), [...GALLERY]), `fingerprints only the gallery: ${Object.keys(inputs.recipes).length} recipes`);

// a render folder holding the planned recipe and, as a local `make recipes` would leave, two demos
const R = join(T, 'renders');
const rendered: Record<string, unknown> = {};
for (const n of new Set([...toRender, 'fountain-court', NEW])) {
  mkdirSync(join(R, 'recipes', n), { recursive: true });
  writeFileSync(join(R, 'recipes', n, 'y45.png'), png(`new ${n}`));
  const r = RECIPES.find((x) => x.name === n) ?? { title: 'A new demo', blurb: 'Not promoted' };
  rendered[n] = { v: `new-${n}`, title: r.title, blurb: r.blurb, views: { y45: [10, 10] } };
}
writeFileSync(join(R, 'recipes/index.json'), JSON.stringify(rendered));
writeFileSync(join(R, 'index.json'), '{}');   // no pieces rendered

// the media store, on localhost: keeps whatever is PUT
const store = new Map<string, Buffer>();
const server = Bun.serve({ port: 0, hostname: '127.0.0.1', async fetch(req) {
  const key = new URL(req.url).pathname.replace('/api/media/pub/', '');
  store.set(key, Buffer.from(await req.arrayBuffer()));
  return Response.json({ exists: false });
} });
const env = { WK_MEDIA_API: `http://127.0.0.1:${server.port}`, WK_MEDIA_KEY: 'test' };
// publish.ts is run without the preload: it doesn't see the new demo's recipe, only its renders
const publish = (args: string[]) => new Promise<{ status: number | null; out: string }>((done) => {
  const p = Bun.spawn(['bun', join(REPO, 'rig/render/publish.ts'), '--dir', R, ...args], { cwd: REPO, env: { ...process.env, ...env }, stdout: 'pipe', stderr: 'pipe' });
  Promise.all([new Response(p.stdout).text(), new Response(p.stderr).text(), p.exited]).then(([o, e, s]) => done({ status: s, out: o + e }));
});
const mainIndex = () => JSON.parse(store.get('renders/index/main.json')!.toString());
const uploaded = (n: string) => store.has(`cas/sha256/${sha(png(`new ${n}`)).slice(0, 2)}/${sha(png(`new ${n}`))}.png`);

console.log('publish.ts --carry (main, after a partial render)');
const p1 = await publish(['--index', 'abc', '--main', '--inputs', join(T, 'plan/inputs.json'), '--carry', join(T, 'plan/prev.json')]);
ok(p1.status === 0, `publishes: ${p1.out.trim().split('\n').pop()}`);
if (p1.status === 0) {
  const ix = mainIndex();
  ok(eq(Object.keys(ix.recipes), [...GALLERY]), `main.json lists ${Object.keys(ix.recipes).join(', ')}`);
  ok(!('fountain-court' in ix.recipes) && !(NEW in ix.recipes), 'fountain-court and the new demo are not in it');
  ok(eq(Object.keys(ix.inputs.recipes), [...GALLERY]), "its fingerprints are the gallery's");
  ok(ix.recipes.crossroads?.v === 'new-crossroads' && ix.recipes.crossroads.views.y45.sha256 === sha(png('new crossroads')), 'crossroads: the fresh render, its image uploaded');
  for (const n of GALLERY.filter((n) => n !== 'crossroads')) ok(eq(ix.recipes[n], oldRecipes[n]), `${n}: carried over intact (${ix.recipes[n]?.title})`);
  ok(Object.keys(ix.pieces).length === Object.keys(cur.pieces).length, `every piece still listed (${Object.keys(ix.pieces).length})`);
  ok(!uploaded('fountain-court') && !uploaded(NEW), "no demo's image uploaded");
}

console.log('publish.ts without --carry (a whole render folder)');
store.clear();
const p2 = await publish(['--index', 'def', '--main']);
ok(p2.status === 0, `publishes: ${p2.out.trim().split('\n').pop()}`);
if (p2.status === 0) ok(eq(Object.keys(mainIndex().recipes), GALLERY.filter((n) => n in rendered)), `main.json lists ${Object.keys(mainIndex().recipes).join(', ') || '(none)'}`);
server.stop(true);

console.log('plan.ts --also and --full');
const also = run('rig/render/plan.ts', [...LOOK, '--against', join(T, 'old.json'), '--out', join(T, 'also'), '--also', 'fountain-court']);
ok(also.status !== 0, `--also fountain-court is refused: ${(also.stderr || also.stdout).trim().split('\n').pop()}`);
const full = run('rig/render/plan.ts', [...LOOK, '--against', join(T, 'old.json'), '--out', join(T, 'full'), '--full']);
const fullList = full.status === 0 ? readFileSync(join(T, 'full/recipes.txt'), 'utf8').split('\n').filter(Boolean) : [];
ok(eq(fullList, [...GALLERY]), `--full renders ${fullList.join(', ')}`);

rmSync(T, { recursive: true, force: true });
if (bad) { console.error(`${bad} check${bad === 1 ? '' : 's'} failed`); process.exit(1); }
console.log('the public gallery lists only recipes/gallery.ts');
