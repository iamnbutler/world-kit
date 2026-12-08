// Screen-area census: which drawing covers how much of the frame at the kit camera (quiet-audit, kit 1.3).
// Renders the scene once per view with every mesh in a flat colour keyed by its drawing (texture), counts
// pixels, and writes the shares. Unmerged (?merge=0) so each mesh keeps its own material.
//   bun rig/scripts/census.ts <out.json> <scene> [yaws=0,90,180,270] [ppu=22]
//   scene: corner&seed=7 (a gen town), sandbox location keys work the same way (?scene=...)
import { open, set, advance } from './browser';
import { writeFileSync } from 'fs';
const [out, scene, yawsArg, ppuArg] = process.argv.slice(2);
const yaws = (yawsArg ?? '0,90,180,270').split(',').map(Number);
const ppu = Number(ppuArg ?? 22);
const { browser, page, W, H } = await open({ scene: `${scene}&merge=0` });
// the rig hands THREE to a scripted tick; keep it on window for the census
await page.evaluate(() => (window as any).__api.script('window.__THREE = THREE;'));
await advance(page, 1 / 30, 2);
if (process.env.DUMP) await page.evaluate(() => { (window as any).__censusDump = 1; });
await page.evaluate(() => (window as any).__api.script(null));
const town = await page.evaluate(() => (window as any).__town ?? null);
const focus = town?.focus ?? (await page.evaluate(() => (window as any).__api.focus));
const total: Record<string, number> = {};
let pix = 0;
for (const yaw of yaws) {
  await set(page, { focus, yaw: -yaw, elevation: 32, time: 'day', focusY: 2, ppu });
  await advance(page, 1 / 30, 4);
  const counts = await page.evaluate(([W, H]) => {
    const THREE = (window as any).__THREE; const world = (window as any).__world(); const rig = (window as any).__rig;
    const scene = world.scene;
    const keyOf = (m: any, o: any): string => {
      const map = m.map; const src = map?.image?.currentSrc || map?.image?.src || '';
      if (src && !src.startsWith('blob:') && !src.startsWith('data:')) return decodeURIComponent(src.replace(/^.*\/textures\//, '').replace(/\?.*$/, '').replace(/\.png$/, ''));
      if (map?.name) return 'glb:' + map.name;
      if (map?.userData?.src) return map.userData.src;
      if (o.userData.ground) return 'ground:' + (m.name || m.type);
      return 'flat:' + (o.userData.key ?? m.name ?? m.type);
    };
    const keys: string[] = []; const idx = new Map<string, number>(); const saved: [any, any][] = [];
    const mats = new Map<number, any>();
    scene.traverse((o: any) => {
      if (!o.isMesh && !o.isInstancedMesh) return; if (!o.visible) return;
      const ms = Array.isArray(o.material) ? o.material : [o.material];
      const ids = ms.map((m: any) => { const k = keyOf(m, o); if (!idx.has(k)) { idx.set(k, keys.length); keys.push(k); } return idx.get(k)!; });
      saved.push([o, o.material]);
      const mk = (id: number) => { if (!mats.has(id)) { const c = id + 1; mats.set(id, new THREE.MeshBasicMaterial({ color: new THREE.Color(((c >> 16) & 255) / 255, ((c >> 8) & 255) / 255, (c & 255) / 255), side: THREE.DoubleSide })); } return mats.get(id); };
      o.material = Array.isArray(o.material) ? ids.map(mk) : mk(ids[0]);
    });
    const r = (window as any).__censusR ??= new THREE.WebGLRenderer({ antialias: false });
    // flat-colour basic materials only: skip the synchronous getProgramInfoLog() round trip per program
    r.debug.checkShaderErrors = false;
    r.outputColorSpace = THREE.SRGBColorSpace; r.setSize(W, H, false); r.setClearColor(0x000000, 1);
    const rt = new THREE.WebGLRenderTarget(W, H); r.setRenderTarget(rt);
    const bg = scene.background; const fog = scene.fog; scene.background = null; scene.fog = null;
    const cam = rig.cam;
    r.render(scene, cam);
    const buf = new Uint8Array(W * H * 4); r.readRenderTargetPixels(rt, 0, 0, W, H, buf);
    scene.background = bg; scene.fog = fog; for (const [o, m] of saved) o.material = m;
    const c: Record<string, number> = {};
    for (let i = 0; i < buf.length; i += 4) { const id = (buf[i] << 16) | (buf[i + 1] << 8) | buf[i + 2]; const k = id ? keys[id - 1] ?? '?' + id : 'sky'; c[k] = (c[k] ?? 0) + 1; }
    let img = ''; if ((window as any).__censusDump) { for (let i = 0; i < buf.length; i += 0x8000) img += String.fromCharCode(...buf.subarray(i, i + 0x8000)); img = btoa(img); }
    return { c, img };
  }, [W, H]) as any;
  if (process.env.DUMP) { const sharp = (await import('sharp')).default; await sharp(Buffer.from(counts.img, 'base64'), { raw: { width: W, height: H, channels: 4 } }).flip().png().toFile(`${process.env.DUMP}-y${yaw}.png`); }
  for (const [k, v] of Object.entries(counts.c as Record<string, number>)) total[k] = (total[k] ?? 0) + v;
  pix += W * H;
}
const rows = Object.entries(total).sort((a, b) => b[1] - a[1]).map(([k, v]) => ({ drawing: k, share: +(v / pix).toFixed(5) }));
writeFileSync(out, JSON.stringify({ scene, yaws, ppu, pixels: pix, rows }, null, 1));
console.log(rows.slice(0, 40).map((r) => `${(r.share * 100).toFixed(2).padStart(6)}%  ${r.drawing}`).join('\n'));
await browser.close(); process.exit(0);
