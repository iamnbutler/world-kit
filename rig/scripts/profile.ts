// Per-pass frame profile of the town (CRITIQUE §9): sim tick, then cumulative ms at the end of each pass.
//   URL=http://127.0.0.1:<port>/ bun rig/scripts/profile.ts [seed=12] [extra url params]
import { open, set, advance } from './browser';
const seed = Number(process.argv[2] ?? 12), extra = process.argv[3] ?? '';
const { browser, page } = await open({ scene: `corner&seed=${seed}${extra}` });
const t = await page.evaluate(() => (window as any).__town);
await set(page, { focus: t.focus, focusY: 1, elevation: 32, ppu: 34, yaw: 0, time: 'day' }); await advance(page, 1 / 30, 10);
console.log(`seed ${seed}${extra}:`, JSON.stringify(await page.evaluate(() => (window as any).__api.profile(60))));
await browser.close(); process.exit(0);
