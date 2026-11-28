// The rig's Vite plugin and config, shared by rig/ and every exploration:
// - /own/<path>    the kit repo (exports, textures), no cache, so every build is seen at once;
// - /kaykit/<path> the KayKit library from $KAYKIT_DIR, read-only in place (characters only, optional).
// Source files outside the app's own folder (families/, gen/, rig/) are allowed.
import { createReadStream, existsSync, statSync } from 'node:fs';
import { join, normalize } from 'node:path';
import { searchForWorkspaceRoot, type UserConfig } from 'vite';

export const REPO = join(__dirname, '..');
const KAYKIT = process.env.KAYKIT_DIR ?? '';
const types: Record<string, string> = { '.gltf': 'model/gltf+json', '.glb': 'model/gltf-binary', '.bin': 'application/octet-stream', '.png': 'image/png', '.jpg': 'image/jpeg', '.json': 'application/json' };

export function kitServe() {
  const mw = (req: any, res: any, next: any) => {
    const isK = req.url?.startsWith('/kaykit/'), isOwn = req.url?.startsWith('/own/');
    if (!isK && !isOwn) return next();
    if (isK && !KAYKIT) { res.statusCode = 404; return res.end(); }
    const base = isOwn ? REPO : KAYKIT;
    const rel = normalize(decodeURIComponent(req.url.slice(isOwn ? 5 : 8).split('?')[0]));
    const file = join(base, rel);
    if (!file.startsWith(base) || !existsSync(file) || !statSync(file).isFile()) { res.statusCode = 404; return res.end(); }
    res.setHeader('Content-Type', types[file.slice(file.lastIndexOf('.'))] ?? 'application/octet-stream');
    res.setHeader('Cache-Control', isOwn ? 'no-store' : 'max-age=3600');
    createReadStream(file).pipe(res);
  };
  return { name: 'kit-serve', configureServer: (s: any) => { s.middlewares.use(mw); }, configurePreviewServer: (s: any) => { s.middlewares.use(mw); } };
}
/** The config every app uses: the plugin, localhost, and source from anywhere in the kit or the app's own
 *  workspace. An app in another repo reaches the kit through links (rig/, families/ … into a world-kit checkout),
 *  so three.js is deduped: the rig and the app must share one copy, or the rig's objects aren't the app's. */
export function rigConfig(extra: UserConfig = {}): UserConfig {
  return {
    plugins: [kitServe()],
    resolve: { dedupe: ['three'] },
    server: { host: '127.0.0.1', fs: { allow: [REPO, searchForWorkspaceRoot(process.cwd())] } },
    preview: { host: '127.0.0.1' },
    ...extra,
  };
}
