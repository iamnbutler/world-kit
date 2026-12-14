// Upload thumbnails from render.ts (renders/<piece>/<view>.png, renders/index.json) to the kit's media store,
// world-kit-media (public, https://world-kit-media.nate.rip), which the piece gallery reads.
//
//   bun rig/render/publish.ts --index <kit sha> [--main]     each image once, by content, under cas/sha256/…, then
//                                                            renders/index/<kit sha>.json (and renders/index/main.json
//                                                            with --main); MEDIA_KEY
//   bun rig/render/publish.ts --preview <prefix>             the images under previews/<prefix>/<piece>/<view>.png, for a
//                                                            pull request's before/after; prints their URLs; PREVIEW_KEY
//   ... --dir <dir>                                          where render.ts wrote (default renders/)
//
// With --index, the recipes render.ts --recipes wrote (<dir>/recipes/) go in the same index under `recipes`: each
// one's text, pieces and scene, and its images, uploaded the same way. Only the public gallery's recipes
// (recipes/gallery.ts), in its order: any other in the folder (a local `make recipes` renders them all) or in the
// previous index is an internal demo, and is neither uploaded nor listed.
//
//   ... --inputs <plan>/inputs.json --carry <plan>/prev.json
//                                                            a partial render (plan.ts): every piece and recipe the kit has
//                                                            that wasn't rendered keeps its entry from the index plan.ts
//                                                            compared with, so the new index still lists the whole kit; it
//                                                            fails rather than publish one that doesn't. The fingerprints
//                                                            go in the index (`inputs`), for the next plan to compare with.
//
// Writes go through the gallery's media API (WK_MEDIA_API, default https://world-kit.nate.rip) with the key in
// WK_MEDIA_KEY. CI holds the keys; nobody else needs this.
import { createHash } from 'node:crypto';
import { existsSync, readFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { GALLERY } from '../../recipes/gallery';

const argv = process.argv.slice(2);
const arg = (k: string) => { const i = argv.indexOf(k); return i >= 0 ? argv[i + 1] : undefined; };
const DIR = resolve(arg('--dir') ?? join(import.meta.dir, '../../renders'));
const API = process.env.WK_MEDIA_API ?? 'https://world-kit.nate.rip';
const PUB = process.env.WK_MEDIA_URL ?? 'https://world-kit-media.nate.rip';
const KEY = process.env.WK_MEDIA_KEY ?? '';
const kitSha = arg('--index'), preview = arg('--preview');
if (!kitSha === !preview) { console.error('give --index <kit sha> [--main] or --preview <prefix>'); process.exit(1); }
if (!KEY) { console.error('WK_MEDIA_KEY is not set'); process.exit(1); }
if (preview && !/^[a-z0-9][a-z0-9_.\/-]{0,120}$/.test(preview)) { console.error('a preview prefix is letters, digits and ._-/'); process.exit(1); }

type Rendered = Record<string, { v: string; views: Record<string, [number, number]> }>;
const indexFile = join(DIR, 'index.json');
// a partial render (--carry) may have rendered no pieces at all, only recipes or nothing
if (!existsSync(indexFile) && !argv.includes('--carry')) { console.error(`no ${indexFile}: run render.ts first`); process.exit(1); }
const rendered: Rendered = existsSync(indexFile) ? JSON.parse(readFileSync(indexFile, 'utf8')) : {};

async function put(key: string, body: Uint8Array | string, type: string) {
  for (let i = 0; ; i++) {
    const r = await fetch(`${API}/api/media/pub/${key}`, { method: 'PUT', body, headers: { authorization: `Bearer ${KEY}`, 'content-type': type } }).catch((e) => e as Error);
    if (r instanceof Response && r.ok) return (await r.json()) as { exists?: boolean };
    if (i >= 4 || (r instanceof Response && r.status < 500)) throw new Error(`${key}: ${r instanceof Response ? `${r.status} ${await r.text()}` : r.message}`);
    await Bun.sleep(500 * 2 ** i);
  }
}

const jobs: (() => Promise<void>)[] = [];
const out: Record<string, { v: string; views: Record<string, { sha256: string; w: number; h: number }> }> = {};
const links: string[] = [];
let sent = 0, kept = 0;
for (const [piece, e] of Object.entries(rendered)) {
  out[piece] = { v: e.v, views: {} };
  for (const [view, [w, h]] of Object.entries(e.views)) {
    const file = join(DIR, piece, `${view}.png`);
    if (!existsSync(file)) continue;
    const body = readFileSync(file);
    const sha = createHash('sha256').update(body).digest('hex');
    out[piece].views[view] = { sha256: sha, w, h };
    const key = preview ? `previews/${preview}/${piece}/${view}.png` : `cas/sha256/${sha.slice(0, 2)}/${sha}.png`;
    if (preview) links.push(`${piece} ${view}: ${PUB}/${key}`);
    jobs.push(async () => { (await put(key, body, 'image/png')).exists ? kept++ : sent++; });
  }
}
// the recipes (render.ts --recipes), in the order they're listed in; with --index only
const recipesFile = join(DIR, 'recipes', 'index.json');
const recipes: Record<string, any> = {};
const demos: string[] = [];
if (kitSha && existsSync(recipesFile)) {
  for (const [name, e] of Object.entries(JSON.parse(readFileSync(recipesFile, 'utf8')) as Record<string, any>)) {
    if (!GALLERY.includes(name)) { demos.push(name); continue; }
    const views: Record<string, { sha256: string; w: number; h: number }> = {};
    for (const [view, [w, h]] of Object.entries(e.views as Record<string, [number, number]>)) {
      const file = join(DIR, 'recipes', name, `${view}.png`);
      if (!existsSync(file)) continue;
      const body = readFileSync(file), sha = createHash('sha256').update(body).digest('hex');
      views[view] = { sha256: sha, w, h };
      jobs.push(async () => { (await put(`cas/sha256/${sha.slice(0, 2)}/${sha}.png`, body, 'image/png')).exists ? kept++ : sent++; });
    }
    recipes[name] = { ...e, views };
  }
}
// a partial render: the rest of the kit from the index the plan compared with
const inputsFile = arg('--inputs'), carryFile = arg('--carry');
if (!inputsFile !== !carryFile || (inputsFile && !kitSha)) { console.error('--inputs and --carry go together, with --index'); process.exit(1); }
const inputs = inputsFile ? JSON.parse(readFileSync(inputsFile, 'utf8')) as { pieces: Record<string, string>; recipes: Record<string, string> } : null;
// an inputs.json from before the gallery fingerprints demos too: they go, so the next plan doesn't count them
if (inputs) inputs.recipes = Object.fromEntries(GALLERY.filter((n) => inputs.recipes[n]).map((n) => [n, inputs.recipes[n]]));
let carried = 0;
if (inputs) {
  const prev = JSON.parse(readFileSync(carryFile!, 'utf8')) as { pieces?: Record<string, any>; recipes?: Record<string, any> };
  const missing: string[] = [];
  for (const n of Object.keys(inputs.pieces)) if (!out[n]) { if (prev.pieces?.[n]) { out[n] = prev.pieces[n]; carried++; } else missing.push(n); }
  for (const n of Object.keys(inputs.recipes)) if (!recipes[n]) { if (prev.recipes?.[n]) { recipes[n] = prev.recipes[n]; carried++; } else missing.push(`recipe ${n}`); }
  if (missing.length) { console.error(`neither rendered nor in the previous index, so the index would be incomplete: ${missing.join(', ')}`); process.exit(1); }
  // what the kit no longer has goes, and the old index's demos with it; pieces by name
  for (const n of Object.keys(out)) if (!inputs.pieces[n]) delete out[n];
  for (const n of Object.keys(recipes)) if (!inputs.recipes[n]) delete recipes[n];
}
const piecesOut = Object.fromEntries(Object.entries(out).sort(([a], [b]) => a.localeCompare(b)));
const recipesOut = Object.fromEntries(GALLERY.filter((n) => recipes[n]).map((n) => [n, recipes[n]]));
if (demos.length) console.log(`internal demos, not in the gallery (recipes/gallery.ts), left out: ${demos.join(', ')}`);

const queue = [...jobs];
await Promise.all(Array.from({ length: 8 }, async () => { for (let j = queue.shift(); j; j = queue.shift()) await j(); }));

if (kitSha) {
  const index = JSON.stringify({ kit: kitSha, made: new Date().toISOString(), base: `${PUB}/cas/sha256/`, pieces: piecesOut, recipes: recipesOut, ...(inputs ? { inputs } : {}) }, null, 1) + '\n';
  await put(`renders/index/${kitSha}.json`, index, 'application/json');
  if (argv.includes('--main')) await put('renders/index/main.json', index, 'application/json');   // last, once everything it names is there
  console.log(`${Object.keys(piecesOut).length} pieces and ${Object.keys(recipesOut).length} recipes (${carried} carried over unchanged): ${sent} images uploaded, ${kept} already there; renders/index/${kitSha}.json${argv.includes('--main') ? ' and main.json' : ''}`);
} else {
  console.log(links.join('\n'));
  console.log(`${sent + kept} images under previews/${preview}/`);
}
