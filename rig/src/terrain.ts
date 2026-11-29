// A map's ground as levels on the 2.5 cell grid (CONVENTIONS "Levels"): one character per cell, level n at
// n x LEVEL_STEP. Pure data and lookups, so recipes, the generator and checks can use it without three.js; the rig
// draws it in levels.ts (the lawn of each level, and the masonry of the drops no kit piece covers).
//
//   rows    one string per row of cells, from min z to max z; '0'..'9' a level
//   faces   the same shape: what each cell's drops to lower neighbours are made of
//             'w'  masonry drawn by the rig: a rubble face, a dressed course every level and a coping on the crest
//             '-'  nothing drawn: a kit piece stands on that edge (a cliff, a slope, a quay, a ramp)
//             'x'  a stair or ramp cell: no lawn of its own, no faces, and its neighbours' drops go one level below it
//           Without faces every drop is '-', so a grid can replace a scene's level rects with no change in look.
//   rim     what the grid's outer edge shows where a level stands above the plot's ground: 's' a plain earth
//           section (a cutaway, for recipes), 'w' masonry, or nothing
//   haze    the post pass's height haze for this scene (pixel.ts): how far toward the haze colour each level below
//           the top level goes, in dithered half-level steps, at most 0.22. About 0.035 reads as depth without fog;
//           0 or absent is none
export const LEVEL_STEP = 1.2;
export const CELL = 2.5;

export type Terrain = { at: [number, number]; rows: string[]; faces?: string[]; rim?: 's' | 'w'; haze?: number };
export type LevelRect = { rect: [number, number, number, number]; y: number; level: number };

const num = (ch: string | undefined) => (ch !== undefined && ch >= '0' && ch <= '9' ? ch.charCodeAt(0) - 48 : null);

/** The cell (i, j) holding (x, z), or null off the grid. */
export function cellOf(t: Terrain, x: number, z: number): [number, number] | null {
  const i = Math.floor((x - t.at[0]) / CELL), j = Math.floor((z - t.at[1]) / CELL);
  return j >= 0 && j < t.rows.length && i >= 0 && i < t.rows[j].length ? [i, j] : null;
}
/** The level of the cell holding (x, z); off the grid, 0. */
export function levelAt(t: Terrain, x: number, z: number): number {
  const c = cellOf(t, x, z);
  return c ? num(t.rows[c[1]][c[0]]) ?? 0 : 0;
}
/** The ground's height at (x, z): the cell's level x LEVEL_STEP. A ground function for builders (slopes.ts onGround). */
export const heightAt = (t: Terrain, x: number, z: number): number => levelAt(t, x, z) * LEVEL_STEP;
export const groundOfTerrain = (t: Terrain) => (x: number, z: number): number => heightAt(t, x, z);

/** One rect per run of cells on one level above 0 along a row, skipping stair cells: the lawns the rig lays. */
export function levelRects(t: Terrain): LevelRect[] {
  const out: LevelRect[] = [];
  t.rows.forEach((row, j) => {
    const bare = (k: number) => t.faces?.[j]?.[k] === 'x';
    let i = 0;
    while (i < row.length) {
      let k = i;
      while (k < row.length && row[k] === row[i] && bare(k) === bare(i)) k++;
      const lv = num(row[i]);
      if (lv && !bare(i)) out.push({ rect: [t.at[0] + i * CELL, t.at[1] + j * CELL, t.at[0] + k * CELL, t.at[1] + (j + 1) * CELL], y: lv * LEVEL_STEP, level: lv });
      i = k;
    }
  });
  return out;
}

/** The highest level on the grid. */
export const topLevel = (t: Terrain): number => Math.max(0, ...t.rows.flatMap((r) => [...r].map((c) => num(c) ?? 0)));

/** Problems with a grid's shape and characters (recipes/check.ts). */
export function terrainProblems(t: Terrain): string[] {
  const out: string[] = [];
  const w = t.rows[0]?.length ?? 0;
  if (!t.rows.length || !w) out.push('terrain: no rows');
  t.rows.forEach((r, j) => {
    if (r.length !== w) out.push(`terrain: row ${j} is ${r.length} cells, not ${w}`);
    if (!/^[0-9]*$/.test(r)) out.push(`terrain: row ${j} "${r}" has a character that is no level (0-9)`);
  });
  if (t.faces) {
    if (t.faces.length !== t.rows.length) out.push(`terrain: faces has ${t.faces.length} rows, not ${t.rows.length}`);
    t.faces.forEach((r, j) => {
      if (r.length !== w) out.push(`terrain: faces row ${j} is ${r.length} cells, not ${w}`);
      if (!/^[w\-x.]*$/.test(r)) out.push(`terrain: faces row ${j} "${r}" has a character that is none of w - x .`);
    });
  }
  if (t.rim && !['s', 'w'].includes(t.rim)) out.push(`terrain: rim "${t.rim}" is not s or w`);
  return out;
}

/** A grid's rows from a fill level and rects of other levels (later rects win), for building one in code. */
export function gridOf(cols: number, rowsN: number, base: number, areas: { cells: [number, number, number, number]; level: number }[]): string[] {
  const g = Array.from({ length: rowsN }, () => Array(cols).fill(String(base)));
  for (const a of areas) for (let j = a.cells[1]; j < a.cells[3]; j++) for (let i = a.cells[0]; i < a.cells[2]; i++) if (g[j]?.[i] !== undefined) g[j][i] = String(a.level);
  return g.map((r) => r.join(''));
}
