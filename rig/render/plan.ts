// Which thumbnails main has to render: the pieces and recipes whose inputs differ from what the media store
// already holds (renders/index/main.json), so a routine merge renders a handful, not all 1,143.
//
//   bun rig/render/plan.ts --look '<git pathspecs>' [--against <url|file>] [--full] [--also 'a b'] [--out <dir>]
//
// A thumbnail's inputs, each reduced to a fingerprint:
//   look      every image: the git blobs under --look (the render code, the rig, the palette and lighting, the
//             browser and its libraries). When it differs from the published index's, everything renders.
//   a piece   its GLB (the drawings are baked into it), any drawing under textures/ of the same name as one of the
//             GLB's images, and its export/kit.json entry (which carries its colourway group, motion and lights,
//             less its `categories`: they only sort pieces for browsing, so re-sorting the kit renders nothing).
//   a recipe  only those in recipes/gallery.ts, the public gallery's (the rest are internal demos CI never renders):
//             its text and resolved scene (recipes/recipes.ts), the fingerprints of the pieces it places, the texture
//             sets and styles under textures/d*/ (which the rig loads at run time) and kit.json's shared fields (styles).
// A piece or recipe renders when its fingerprint differs from the published one, when the published index has no
// image for it, or when --full or --also names it. Diffing against what's published, not the previous commit,
// means a cancelled or failed run is caught up by the next. An index published before fingerprints existed has none:
// they're worked out from its kit commit (a git worktree of it) instead; failing that, everything renders.
//
// Writes <out>/pieces.txt and <out>/recipes.txt (names to render, one per line), <out>/inputs.json (this commit's
// fingerprints, for publish.ts to put in the new index) and <out>/prev.json (the index it compared with, which
// publish.ts --carry takes the unchanged entries from). Default out: renders/plan.
import { createHash } from 'node:crypto';
import { spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { basename, join, resolve } from 'node:path';
import { RECIPES } from '../../recipes/recipes';
import { GALLERY } from '../../recipes/gallery';

const REPO = join(import.meta.dir, '../..');
// bump to make every thumbnail render once more (a change to what the fingerprints cover)
const SCHEME = 1;
export type Inputs = { scheme: number; look: string; pieces: Record<string, string>; recipes: Record<string, string> };

const sha = (...parts: (string | Uint8Array)[]) => { const h = createHash('sha256'); for (const p of parts) h.update(p); return h.digest('hex').slice(0, 16); };
const git = (cwd: string, ...args: string[]) => {
  const r = spawnSync('git', args, { cwd, encoding: 'utf8', maxBuffer: 64 << 20 });
  if (r.status !== 0) throw new Error(`git ${args.join(' ')}: ${r.stderr.trim()}`);
  return r.stdout;
};
/** The image names a GLB embeds (its drawings, by the name they were drawn under). */
function glbImages(buf: Buffer): string[] {
  const len = buf.readUInt32LE(12);
  const j = JSON.parse(buf.subarray(20, 20 + len).toString('utf8'));
  return (j.images ?? []).map((im: { name?: string }) => im.name).filter(Boolean);
}
function walk(dir: string): string[] {
  return readdirSync(dir, { withFileTypes: true }).flatMap((e) => e.isDirectory() ? walk(join(dir, e.name)) : [join(dir, e.name)]);
}

/** The fingerprints of the kit checked out at root (export/kit.json built: make index). */
export async function inputs(root: string, look: string[], gallery: readonly string[] = GALLERY): Promise<Inputs> {
  const kit = JSON.parse(readFileSync(join(root, 'export/kit.json'), 'utf8'));
  const lookHash = sha(`scheme ${SCHEME}\n`, git(root, 'ls-files', '-s', '--', ...look));
  const texFiles = existsSync(join(root, 'textures')) ? walk(join(root, 'textures')).sort() : [];
  const byName = new Map<string, string[]>();
  for (const f of texFiles) { const n = basename(f).replace(/\.png$/, ''); byName.set(n, [...(byName.get(n) ?? []), f]); }
  const texBytes = new Map<string, Buffer>();
  const tex = (f: string) => { let b = texBytes.get(f); if (!b) texBytes.set(f, (b = readFileSync(f))); return b; };

  const pieces: Record<string, string> = {};
  for (const [name, entry] of Object.entries(kit.pieces as Record<string, any>)) {
    const glb = readFileSync(join(root, 'export', entry.path));
    const drawings = glbImages(glb).flatMap((n) => byName.get(n) ?? []);
    const { categories: _, ...drawn } = entry;
    pieces[name] = sha(JSON.stringify(drawn), '\0', glb, ...drawings.flatMap((f) => ['\0', f.slice(root.length), tex(f)]));
  }

  // `families` only lists the pieces, which recipes already cover one by one; `categories` only sorts them
  const { pieces: _, families: __, categories: ___, ...shared } = kit;
  // a family's drawings are baked into its GLBs; the rig loads only the texture sets and styles (own:<piece>@<set>,
  // #<style>) at run time
  const setTex = sha(...texFiles.filter((f) => /\/textures\/d\d+\//.test(f)).flatMap((f) => [f.slice(root.length), tex(f)]));
  const { RECIPES: all, recipeScene, recipePieces } = await import(join(root, 'recipes/recipes.ts'));
  const recipes: Record<string, string> = {};
  // in the gallery's order, which publish.ts keeps; an older commit's fingerprints (inputsAt) are of today's
  // gallery too, whether or not that commit had the list
  for (const name of gallery) {
    const r = all.find((x: { name: string }) => x.name === name);
    if (!r) continue;
    const used = recipePieces(r, kit).map((p: { piece: string }) => `${p.piece}=${pieces[p.piece] ?? 'missing'}`);
    const text = JSON.stringify({ title: r.title, blurb: r.blurb, about: r.about, notes: r.notes, size: r.size, scene: recipeScene(r, kit) });
    recipes[r.name] = sha(text, '\0', used.join('\n'), '\0', setTex, '\0', JSON.stringify(shared));
  }
  return { scheme: SCHEME, look: lookHash, pieces, recipes };
}

/** The fingerprints of an older kit commit, from a worktree of it inside renders/ (so it finds node_modules). */
async function inputsAt(commit: string, look: string[]): Promise<Inputs | null> {
  const dir = join(REPO, 'renders/plan-base');
  try {
    rmSync(dir, { recursive: true, force: true });
    spawnSync('git', ['worktree', 'prune'], { cwd: REPO });
    git(REPO, 'worktree', 'add', '--detach', '--force', dir, commit);
    const m = spawnSync('python3', ['shared/merge_meta.py'], { cwd: dir, encoding: 'utf8' });
    if (m.status !== 0) throw new Error(`make index at ${commit}: ${m.stderr}`);
    return await inputs(dir, look);
  } catch (e) {
    console.log(`::warning::couldn't work out the fingerprints of ${commit}: ${(e as Error).message.split('\n')[0]}`);
    return null;
  } finally {
    spawnSync('git', ['worktree', 'remove', '--force', dir], { cwd: REPO });
    rmSync(dir, { recursive: true, force: true });
  }
}

if (import.meta.main) {
  const argv = process.argv.slice(2);
  const arg = (k: string) => { const i = argv.indexOf(k); return i >= 0 ? argv[i + 1] : undefined; };
  const look = (arg('--look') ?? '').split(/\s+/).filter(Boolean);
  if (!look.length) { console.error("give --look '<git pathspecs>': what changes every image"); process.exit(1); }
  const OUT = resolve(arg('--out') ?? join(REPO, 'renders/plan'));
  const against = arg('--against') ?? `${process.env.WK_MEDIA_URL ?? 'https://world-kit-media.nate.rip'}/renders/index/main.json`;
  const also = new Set((arg('--also') ?? '').split(/[\s,]+/).filter(Boolean));

  const cur = await inputs(REPO, look);
  const demos = [...also].filter((n) => !cur.recipes[n] && RECIPES.some((r) => r.name === n));
  if (demos.length) { console.error(`internal demos, not in the public gallery (recipes/gallery.ts): ${demos.join(', ')}`); process.exit(1); }
  const unknown = [...also].filter((n) => !cur.pieces[n] && !cur.recipes[n]);
  if (unknown.length) { console.error('not a piece or recipe:', unknown.join(', ')); process.exit(1); }

  type Index = { kit?: string; inputs?: Inputs; pieces?: Record<string, unknown>; recipes?: Record<string, unknown> };
  let prev: Index = {};
  try {
    if (/^https?:/.test(against)) {
      const r = await fetch(against, { headers: { 'cache-control': 'no-cache' } });
      if (r.ok) prev = await r.json(); else console.log(`no published index (${r.status}): everything renders`);
    } else if (existsSync(against)) prev = JSON.parse(readFileSync(against, 'utf8'));
  } catch (e) { console.log(`couldn't read ${against}: ${(e as Error).message}; everything renders`); prev = {}; }

  let was: Inputs | null = prev.inputs?.scheme === SCHEME ? prev.inputs : null;
  if (!was && prev.inputs) console.log(`the published index's fingerprints are of scheme ${prev.inputs.scheme}, this is ${SCHEME}: everything renders`);
  else if (!was && prev.kit) { console.log(`the published index (kit ${prev.kit.slice(0, 10)}) has no fingerprints: working them out from that commit`); was = await inputsAt(prev.kit, look); }

  const full = argv.includes('--full') ? 'asked for (--full)' : !was ? 'nothing to compare with' : was.look !== cur.look ? 'the render code or the shared look changed' : '';
  const pick = (kind: 'pieces' | 'recipes') => Object.keys(cur[kind]).filter((n) =>
    full || also.has(n) || !prev[kind]?.[n] || was!.look !== cur.look || was![kind][n] !== cur[kind][n]);
  const pieces = pick('pieces'), recipes = pick('recipes');

  mkdirSync(OUT, { recursive: true });
  writeFileSync(join(OUT, 'pieces.txt'), pieces.map((n) => n + '\n').join(''));
  writeFileSync(join(OUT, 'recipes.txt'), recipes.map((n) => n + '\n').join(''));
  writeFileSync(join(OUT, 'inputs.json'), JSON.stringify(cur, null, 1) + '\n');
  writeFileSync(join(OUT, 'prev.json'), JSON.stringify(prev) + '\n');
  const list = (a: string[]) => a.length > 12 ? `${a.slice(0, 12).join(' ')} … (+${a.length - 12})` : a.join(' ');
  console.log(full ? `everything renders: ${full}` : `against kit ${prev.kit?.slice(0, 10)}, published ${(prev as any).made ?? '?'}`);
  console.log(`pieces: ${pieces.length} of ${Object.keys(cur.pieces).length}${pieces.length ? ': ' + list(pieces) : ''}`);
  console.log(`recipes: ${recipes.length} of the gallery's ${Object.keys(cur.recipes).length}${recipes.length ? ': ' + list(recipes) : ''} (${RECIPES.length - Object.keys(cur.recipes).length} internal demos not rendered)`);
  if (process.env.GITHUB_OUTPUT) writeFileSync(process.env.GITHUB_OUTPUT, `pieces=${pieces.length}\nrecipes=${recipes.length}\n`, { flag: 'a' });
}
