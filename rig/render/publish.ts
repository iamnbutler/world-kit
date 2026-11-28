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
// one's text, pieces and scene, and its images, uploaded the same way.
//
// Writes go through the gallery's media API (WK_MEDIA_API, default https://world-kit.nate.rip) with the key in
// WK_MEDIA_KEY. CI holds the keys; nobody else needs this.
import { createHash } from 'node:crypto';
import { existsSync, readFileSync } from 'node:fs';
import { join, resolve } from 'node:path';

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
if (!existsSync(indexFile)) { console.error(`no ${indexFile}: run render.ts first`); process.exit(1); }
const rendered: Rendered = JSON.parse(readFileSync(indexFile, 'utf8'));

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
if (kitSha && existsSync(recipesFile)) {
  for (const [name, e] of Object.entries(JSON.parse(readFileSync(recipesFile, 'utf8')) as Record<string, any>)) {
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
const queue = [...jobs];
await Promise.all(Array.from({ length: 8 }, async () => { for (let j = queue.shift(); j; j = queue.shift()) await j(); }));

if (kitSha) {
  const index = JSON.stringify({ kit: kitSha, made: new Date().toISOString(), base: `${PUB}/cas/sha256/`, pieces: out, recipes }, null, 1) + '\n';
  await put(`renders/index/${kitSha}.json`, index, 'application/json');
  if (argv.includes('--main')) await put('renders/index/main.json', index, 'application/json');   // last, once everything it names is there
  console.log(`${Object.keys(out).length} pieces and ${Object.keys(recipes).length} recipes: ${sent} images uploaded, ${kept} already there; renders/index/${kitSha}.json${argv.includes('--main') ? ' and main.json' : ''}`);
} else {
  console.log(links.join('\n'));
  console.log(`${sent + kept} images under previews/${preview}/`);
}
