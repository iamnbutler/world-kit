// The comparison page: shots as rows, styles as columns, each image full size (click to open it alone), and a note on
// each style: what it is, what it costs to run in a game, what it suits.
//
//   bun rig/styles/page.ts <dir with the captures>      writes <dir>/index.html (images as JPEG beside it in img/)
import { readdirSync, mkdirSync, writeFileSync, existsSync } from 'node:fs';
import { join, resolve } from 'node:path';
import sharp from 'sharp';
import { SHOTS } from './shots';
import { NOTES, RANK } from './notes';

const DIR = resolve(process.argv[2] ?? 'renders/styles');
const IMG = join(DIR, 'img'); mkdirSync(IMG, { recursive: true });
const styles = NOTES.map((n) => n.key);
const files = new Set(readdirSync(DIR));
const esc = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');

const rows: string[] = [];
for (const s of SHOTS) {
  const name = s.scene.replace(/^recipe:/, '');
  const cells: string[] = [];
  for (const k of styles) {
    const f = `${name}-${s.view}-${k}.png`;
    if (!files.has(f)) { cells.push('<td class="missing">—</td>'); continue; }
    // lossless for the pixel pass (its edges are the point); high-quality JPEG for the rest, to keep the page light
    const out = k === 'pixel' ? f : f.replace(/\.png$/, '.jpg');
    if (!existsSync(join(IMG, out))) {
      if (k === 'pixel') await sharp(join(DIR, f)).png({ palette: true, colours: 256 }).toFile(join(IMG, out));
      else await sharp(join(DIR, f)).jpeg({ quality: 90, mozjpeg: true }).toFile(join(IMG, out));
    }
    cells.push(`<td><a href="img/${out}" target="_blank"><img src="img/${out}" loading="lazy" alt="${esc(name)} ${s.view}, ${k}"></a></td>`);
  }
  const label = s.view === 'game' ? 'game camera: 32°, game zoom' : `closer: ${s.elevation}°, 2× zoom`;
  rows.push(`<tr><th class="row"><b>${esc(name.replace(/-/g, ' '))}</b><br><span>${label}</span></th>${cells.join('')}</tr>`);
}

const head = NOTES.map((n) => `<th><div class="sn">${esc(n.title)}</div></th>`).join('');
const notes = NOTES.map((n) => `<section class="note" id="${n.key}">
  <h3>${esc(n.title)} <span class="verdict">${esc(n.verdict)}</span></h3>
  <p>${n.what}</p>
  <p><b>Cost in a game.</b> ${n.cost}</p>
  <p><b>Suits.</b> ${n.suits}</p>
  <p><b>Doesn't suit.</b> ${n.not}</p>
</section>`).join('\n');

const html = `<!doctype html><html><head><meta charset="utf-8"><title>world-kit without the pixel pass: five render styles</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
:root { --bg: #f4f1ea; --ink: #2a2522; --mute: #6d655c; --rule: #ddd5c8; }
body { margin: 0; background: var(--bg); color: var(--ink); font: 15px/1.5 -apple-system, system-ui, sans-serif; }
header, .notes, .rank { max-width: 1100px; margin: 0 auto; padding: 24px; }
h1 { font-size: 26px; margin: 8px 0; } h2 { font-size: 19px; margin: 28px 0 8px; }
header p { color: var(--mute); max-width: 860px; }
.grid { overflow-x: auto; padding: 0 12px 24px; }
table { border-collapse: separate; border-spacing: 6px; }
th { position: sticky; top: 0; background: var(--bg); text-align: left; font-weight: 600; padding: 6px 4px; z-index: 1; }
th.row { position: sticky; left: 0; min-width: 140px; max-width: 150px; font-weight: 400; vertical-align: top; padding-top: 10px; z-index: 2; }
th.row span { color: var(--mute); font-size: 13px; }
td img { display: block; width: 480px; height: auto; border-radius: 3px; box-shadow: 0 1px 3px rgba(0,0,0,.15); }
td.missing { width: 480px; text-align: center; color: var(--mute); }
.sn { font-size: 15px; }
.zoom { margin: 0 0 8px; color: var(--mute); font-size: 13px; }
.zoom button { font: inherit; margin-left: 4px; }
.note { border-top: 1px solid var(--rule); padding: 8px 0; }
.note h3 { margin: 10px 0 4px; font-size: 17px; }
.verdict { font-weight: 400; color: var(--mute); font-size: 14px; margin-left: 6px; }
.note p { margin: 6px 0; max-width: 900px; }
ol li { margin: 6px 0; }
code { font-size: 13px; }
</style></head><body>
<header>
<h1>world-kit without the pixel pass: five render styles</h1>
<p>The same kit pieces, recipes and cameras, drawn five ways besides the current pixel pass. Rows are three recipe scenes (a village green, a castle yard, a river gorge with a mill), each at the game's own camera (orthographic, 32° above the horizon, the game's zoom) and at a closer view. Columns are the styles; the pixel pass is the first column, as the game shows it today. Every image is 1600 × 1000 and frames exactly the same view; click one to open it full size.</p>
<p>Nothing changes how the kit or the game renders by default: the styles are an opt-in <code>?style=</code> on the rig, in <code>rig/styles/</code>, on the <code>render-styles</code> branch.</p>
</header>
<div class="grid">
<p class="zoom">Image width: <button onclick="z(480)">small</button><button onclick="z(720)">medium</button><button onclick="z(1600)">full (1:1)</button></p>
<table><thead><tr><th class="row"></th>${head}</tr></thead><tbody>
${rows.join('\n')}
</tbody></table></div>
<div class="rank">${RANK}</div>
<div class="notes"><h2>The styles</h2>
${notes}
</div>
<script>function z(w){ document.querySelectorAll('td img').forEach(i => i.style.width = w + 'px'); document.querySelectorAll('td.missing').forEach(i => i.style.width = w + 'px'); }</script>
</body></html>`;
writeFileSync(join(DIR, 'index.html'), html);
console.log(join(DIR, 'index.html'));
