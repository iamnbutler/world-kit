// Frame cost of the town at the game camera (CRITIQUE §9): draw calls per frame (all passes), triangles,
// meshes in the scene, and frame time (median and p95 of n frames, each finished on the GPU).
//   URL=http://127.0.0.1:<port>/ bun rig/scripts/perf.ts [seeds=7,12,22] [n=120]
import { open, set, advance } from './browser';
const seeds = (process.argv[2] ?? '7,12,22').split(',').map(Number), n = Number(process.argv[3] ?? 120);
for (const seed of seeds) {
  const { browser, page } = await open({ scene: `corner&seed=${seed}` });
  const t = await page.evaluate(() => (window as any).__town);
  await set(page, { focus: t.focus, focusY: 1, elevation: 32, ppu: 34, yaw: 0, time: 'day' }); await advance(page, 1 / 30, 10);
  const r = await page.evaluate((n) => (window as any).__api.bench(n), n);
  console.log(`seed ${seed}: ${r.calls} calls, ${(r.tris / 1000).toFixed(0)}k tris, ${r.meshes} meshes, ${r.median.toFixed(1)} ms median, ${r.p95.toFixed(1)} ms p95`);
  await browser.close();
}
process.exit(0);
