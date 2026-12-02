// The shared palette: one 5-step ramp per material family, dark → light, hue-shifted
// (shadows lean cool/purple, lights lean warm) the way pixel artists build ramps.
// Every kit colour is remapped to its nearest entry at load, and the pixel pass
// quantises every final pixel back onto this palette.
export const RAMPS: Record<string, string[]> = {
  ink:     ['#120e18', '#1e1828', '#2c2438', '#3c3248', '#4e4458'],
  skin:    ['#5a2f34', '#8e4c44', '#c47a5a', '#e8a77c', '#f8d4ac'],
  wood:    ['#2a1a20', '#4c2c28', '#764632', '#a46c40', '#cc9a5c'],
  red:     ['#3a1428', '#6c1e30', '#a6303a', '#d6584a', '#f08e6a'],
  cloth:   ['#16262a', '#1e463a', '#2c6a44', '#52984c', '#94c860'],
  blue:    ['#181a3c', '#24366a', '#34589a', '#4c86c2', '#8abee0'],
  purple:  ['#24163c', '#3e2a64', '#5e428e', '#8664b2', '#b698d6'],
  steel:   ['#1e2030', '#383e52', '#5e6678', '#929aa8', '#cdd2d8'],
  stone:   ['#28242e', '#46404c', '#6a646c', '#958d8a', '#c4baac'],
  dirt:    ['#36262a', '#5a4034', '#806048', '#a8865c', '#d0b482'],
  grass:   ['#1a2c26', '#284630', '#3e6436', '#62843e', '#98aa52'],
  pine:    ['#122226', '#1a3a32', '#245438', '#3a7440', '#6a9a4c'],
  gold:    ['#3c2818', '#78501c', '#b48626', '#e2bc42', '#fae68a'],
  bone:    ['#463e4a', '#7a7074', '#b0a69c', '#d8cebc', '#f2ecdc'],
  roof:    ['#381a22', '#682a28', '#984232', '#c26846', '#e09868'],
  autumn:  ['#3c1c1c', '#7a3220', '#b85a24', '#e08a34', '#f6c25a'],
  // Quiet roof ramps (kit 1.3, visibility.md rule 6): `roof` and `red` at the same OKLab lightness and
  // hue per step, chroma cut to 0.03-0.06 (steps 1-3 <= 0.06), so roofs, the largest planes at the game
  // camera, sit near plaster and stone and the fronts and people lead the eye. Used only by the roof role
  // (styles and district roof picks); kept last so every older ramp id stays put.
  clay:    ['#311f23', '#553835', '#7b564e', '#a27a6b', '#c5a38e'],
  terra:   ['#301d26', '#543438', '#7e5453', '#a77972', '#caa192'],
  // Quiet plaster ramps (kit 1.4, quiet audit; request plaster_colours_a): gold, blue, cloth and red at the same OKLab
  // lightness and hue per step, chroma capped at 0.045-0.065, for painted plaster a whole street can wear (lime-wash
  // ochre, woad blue, sage, rose). Used only by the plaster role (swatches p=ochre:plaster3); kept last.
  ochre:   ['#3c2818', '#6f5433', '#a38b61', '#cfbf90', '#f0e6b9'],
  woad:    ['#1a1c33', '#2c3959', '#465a7f', '#6585a8', '#93bdd9'],
  sage:    ['#16262a', '#1e463a', '#3d664b', '#6e8f6b', '#a8be96'],
  rose:    ['#341a27', '#5a3137', '#825251', '#aa7870', '#cea08f'],
  // Terrain ramps (kit 1.7, CONVENTIONS.md "Quiet budget"): natural ground for the coastal set, quiet by default.
  // sand: pale and warm (body 3); wetsand: darker and cooler (body 2), step 4 a cool sheen for the swash line only;
  // moss: yellow-green, quieter than grass (body 3); shingle: cool grey-brown, apart from granite's stone (body 2-3);
  // shallows: turquoise water over sand (body 2-3); straw: dry grass, straw gold with olive shadows (body 3).
  // Each sits at least 0.042 mean OKLab dE from every older ramp. Not snapped to: used by name (a natural ground
  // shader's ramp id, or a textured kit material named `sand`, `sand.201` ...). Kept last so every older id stays put.
  sand:     ['#4e3d46', '#7d6259', '#a78c76', '#ccb395', '#ead8bc'],
  wetsand:  ['#24222e', '#4c3735', '#665445', '#807262', '#8fa2a9'],
  moss:     ['#1a2517', '#363b1e', '#555625', '#787536', '#a19755'],
  shingle:  ['#282e3a', '#4e4a5b', '#7d6860', '#978375', '#b3a595'],
  shallows: ['#1a3040', '#1e5561', '#317f81', '#5da7a2', '#96cec4'],
  straw:    ['#2a311a', '#575129', '#86723b', '#ae965a', '#cfbd85'],
  // heath (kit 1.7): heather's mat, dull brown-purple on steps 0-3 (chroma <= 0.046); step 4
  // is the bloom (mauve, chroma 0.085), for sparse flecks only. Vegetation pieces reach it by colourway or by name.
  heath:    ['#211c2b', '#473345', '#6b4e5e', '#8e6c79', '#b984ad'],
  // Figure ramps (families/figures): Dawnmere's class colours (new-game tools/art/palette.mjs), one per hero
  // profession, carried by the figures' palette atlas. Never snapped to; kept last so every older id stays put.
  vanguard:  ['#420106', '#913a32', '#bc7163', '#e7a999', '#ffe9e2'],
  lancer:    ['#361304', '#764831', '#bb8464', '#e2b597', '#ffeadc'],
  wraith:    ['#102321', '#3c5550', '#6e8c85', '#a5c8bd', '#daf6eb'],
  mystic:    ['#0a222d', '#2d4e5b', '#547f8e', '#7db3c3', '#a9ebfa'],
  warden:    ['#132501', '#355003', '#627d1f', '#a4b86e', '#eaf6bb'],
  bard:      ['#2f1132', '#70366c', '#ae5f9d', '#eb9ecf', '#fee7f2'],
  arcanist:  ['#201544', '#5d4e8a', '#8d7eb2', '#c0b2dc', '#f3eaff'],
  lumen:     ['#291d02', '#584b26', '#8b7e4f', '#c0b67b', '#f8f1ab'],
  invoker:   ['#011a4e', '#204e8f', '#4588d4', '#81befd', '#e1f1ff'],
  ebbkeeper: ['#370f18', '#6c373d', '#a66264', '#e3918e', '#fee9e6'],
};
// Ramps only a style's roof role uses: kit albedo never snaps onto them.
// Terrain ramps: picked by name (natural ground, or a kit material named after one), never by nearest colour.
export const TERRAIN = ['sand', 'wetsand', 'moss', 'shingle', 'shallows', 'straw', 'heath'];
// Figure ramps: the class colours, carried by name in the figures' palette atlas (exact colours), never by nearest colour.
export const FIGURE = ['vanguard', 'lancer', 'wraith', 'mystic', 'warden', 'bard', 'arcanist', 'lumen', 'invoker', 'ebbkeeper'];
export const ROLE_ONLY = ['clay', 'terra', 'ochre', 'woad', 'sage', 'rose', ...TERRAIN, ...FIGURE];
// Emissive entries: flames, lantern glass, eye glow. Never lit, never banded.
export const GLOW = ['#ffd27a', '#ff9a3a', '#fff2c4', '#ff6a2a', '#7af0ff'];

export type Entry = { hex: string; ramp: string; step: number; rgb: [number, number, number]; lab: [number, number, number] };

function hexRgb(h: string): [number, number, number] {
  const n = parseInt(h.slice(1), 16);
  return [(n >> 16) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255];
}
const toLin = (c: number) => (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4);
export function oklab([r, g, b]: [number, number, number]): [number, number, number] {
  const R = toLin(r), G = toLin(g), B = toLin(b);
  const l = Math.cbrt(0.4122214708 * R + 0.5363325363 * G + 0.0514459929 * B);
  const m = Math.cbrt(0.2119034982 * R + 0.6806995451 * G + 0.1073969566 * B);
  const s = Math.cbrt(0.0883024619 * R + 0.2817188376 * G + 0.6299787005 * B);
  return [0.2104542553 * l + 0.793617785 * m - 0.0040720468 * s, 1.9779984951 * l - 2.428592205 * m + 0.4505937099 * s, 0.0259040371 * l + 0.7827717662 * m - 0.808675766 * s];
}

export const ENTRIES: Entry[] = [];
for (const [ramp, steps] of Object.entries(RAMPS)) steps.forEach((hex, step) => { const rgb = hexRgb(hex); ENTRIES.push({ hex, ramp, step, rgb, lab: oklab(rgb) }); });
for (const hex of GLOW) { const rgb = hexRgb(hex); ENTRIES.push({ hex, ramp: 'glow', step: 4, rgb, lab: oklab(rgb) }); }

/** The palette entry with exactly this colour (sRGB 0..1), or null: the figures' atlas carries exact palette colours,
 *  the class ramps among them, which nearestAlbedo() never picks. */
const EXACT = new Map(ENTRIES.filter((e) => e.ramp !== 'glow').map((e) => [e.hex.toLowerCase(), e]));
export function exactEntry(rgb: [number, number, number]): Entry | null {
  const h = '#' + rgb.map((c) => Math.round(c * 255).toString(16).padStart(2, '0')).join('');
  return EXACT.get(h) ?? null;
}

// Ramps that kit albedo may snap to. Ink is reserved for outlines; glow for emissives; clay and terra for roofs.
const ALBEDO = ENTRIES.filter((e) => e.ramp !== 'ink' && e.ramp !== 'glow' && !ROLE_ONLY.includes(e.ramp));

/** Nearest palette entry for a kit albedo (sRGB 0..1). Chroma is weighted up so a
 *  dull green does not fall onto grey stone. */
export function nearestAlbedo(rgb: [number, number, number], allowed?: string[]): Entry {
  const [L, a, b] = oklab(rgb);
  let best = ALBEDO[0], bd = Infinity;
  for (const e of ALBEDO) {
    if (allowed && !allowed.includes(e.ramp)) continue;
    const d = (L - e.lab[0]) ** 2 + 2.2 * ((a - e.lab[1]) ** 2 + (b - e.lab[2]) ** 2);
    if (d < bd) { bd = d; best = e; }
  }
  return best;
}
export function entry(ramp: string, step: number): Entry {
  return ENTRIES.find((e) => e.ramp === ramp && e.step === step)!;
}

// ---- ramp tables for the pixel pass ----
export const RAMP_NAMES = Object.keys(RAMPS);           // index = ramp id written by materials
export const GLOW_ID = RAMP_NAMES.length;                // emissive entries live in slot GLOW_ID
export const rampId = (name: string) => (name === 'glow' ? GLOW_ID : RAMP_NAMES.indexOf(name));
export const WARM = ['#f6c25a', '#fae68a', '#ffd27a'];   // lamp/fire pools may land here

function fromLab([L, a, b]: [number, number, number]): [number, number, number] {
  const l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3;
  const m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3;
  const s = (L - 0.0894841775 * a - 1.291485548 * b) ** 3;
  const lin = [4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s, -0.0041960863 * l - 0.7034186147 * m + 1.707614701 * s];
  return lin.map((c) => { c = Math.min(1, Math.max(0, c)); return c <= 0.0031308 ? 12.92 * c : 1.055 * c ** (1 / 2.4) - 0.055; }) as [number, number, number];
}
/** Palette variant per time of day. Dusk is a palette swap (cooler, slightly darker),
 *  the way 2D games do night, not a light colour. */
export function rampTable(variant: 'day' | 'dusk'): { rgb: [number, number, number][]; lab: [number, number, number][] } {
  const rgb: [number, number, number][] = [], lab: [number, number, number][] = [];
  const push = (c: [number, number, number]) => { rgb.push(c); lab.push(oklab(c)); };
  for (const name of RAMP_NAMES) for (const hex of RAMPS[name]) {
    const c = hexRgb(hex);
    if (variant === 'day' || name === 'ink') { push(c); continue; }
    const [L, a, b] = oklab(c);
    push(fromLab([L * 0.88 - 0.01, a * 0.8 + 0.012, b * 0.62 - 0.03]));
  }
  for (const hex of GLOW) push(hexRgb(hex));
  return { rgb, lab };
}
export const warmTable = () => { const rgb = WARM.map(hexRgb); return { rgb, lab: rgb.map(oklab) }; };
