// Shared Playwright harness: opens the page at a fixed art resolution with a manual clock.
import { chromium, type Page, type Browser } from 'playwright';
import sharp from 'sharp';

export const URL = process.env.URL ?? 'http://127.0.0.1:5193/';
// Captures hide the party and townsfolk (?nochars) unless opts.chars; animals are props and stay.
export async function open(opts: { scene?: string; time?: string; art?: string; scale?: number; chars?: boolean } = {}): Promise<{ browser: Browser; page: Page; W: number; H: number }> {
  const [W, H] = (opts.art ?? '854x480').split('x').map(Number);
  const s = opts.scale ?? 2;
  const browser = await chromium.launch({ channel: 'chromium', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--disable-gpu-vsync', '--disable-frame-rate-limit'] });
  const page = await browser.newPage({ viewport: { width: W * s, height: H * s } });
  page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') console.log('[page]', m.type(), m.text().slice(0, 300)); });
  page.on('pageerror', (e) => console.log('[pageerror]', e.message));
  await page.goto(`${URL}?scene=${opts.scene ?? 'town'}${opts.time ? '&time=' + opts.time : ''}&art=${W}x${H}&manual&noui${opts.chars ? '' : '&nochars'}`);
  await page.waitForFunction(() => (window as any).__api?.ready, null, { timeout: 120000 });
  // browser.close() can hang after a heavy scene (C found it: std-set wrote seed 7 and then waited forever).
  // Give it 5 s; scripts end with process.exit so a lingering browser never holds them.
  const close0 = browser.close.bind(browser);
  (browser as any).close = () => Promise.race([close0().catch(() => {}), new Promise((r) => setTimeout(r, 5000))]);
  return { browser, page, W, H };
}
export async function set(page: Page, s: Record<string, unknown>) { await page.evaluate((s) => (window as any).__api.set(s), s); }
export async function advance(page: Page, dt: number, n = 1) { await page.evaluate(([dt, n]) => (window as any).__api.advance(dt, n), [dt, n]); }
export async function grab(page: Page, W: number, H: number): Promise<Buffer> {
  const b64 = await page.evaluate(() => (window as any).__api.grab());
  return Buffer.from(b64, 'base64');
}
export async function savePng(rgba: Buffer, W: number, H: number, file: string, scale = 2) {
  // drop the outline-flag alpha for viewing
  const rgb = Buffer.alloc(W * H * 3);
  for (let i = 0, j = 0; i < rgba.length; i += 4, j += 3) { rgb[j] = rgba[i]; rgb[j + 1] = rgba[i + 1]; rgb[j + 2] = rgba[i + 2]; }
  await sharp(rgb, { raw: { width: W, height: H, channels: 3 } }).resize(W * scale, H * scale, { kernel: 'nearest' }).png().toFile(file);
}
export async function screenshot(page: Page, file: string) { await page.screenshot({ path: file }); }
