// Ingest the characters: reads the KayKit adventurers (CC0, not part of this repo) in place from $KAYKIT_DIR and
// writes rig/public/manifest.json (run from the repo root; `bun run ingest`). Without KAYKIT_DIR, or with a folder
// that isn't there, it writes an empty manifest and scenes draw with no characters. The kit itself needs no
// manifest: it reads export/kit.json.
// one entry per model with kind, scale against one world unit, footprint and anchor
// from mesh bounds, forward direction, and (for characters) the retimed clip table.
//
// World unit: one KayKit "Dungeon" unit. A Dungeon wall tile is 4×4, a medium-rig
// character stands ~2.4 tall. Packs modelled at a different scale get a pack factor.
import { NodeIO, getBounds } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { readdirSync, writeFileSync, mkdirSync, existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

export const KAYKIT = process.env.KAYKIT_DIR ?? '';
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);

// Pack scale against the world unit (measured: City_Builder streetlight is 0.7 tall,
// a door-height lamp is ~3.3 in Halloween; Space_Base rocks are 0.5 across).
const PACK_SCALE: Record<string, number> = { Adventurers: 1 };   // the party and townsfolk; nothing else since the rig move
const PACKS = Object.keys(PACK_SCALE);
const CELL = 1; // footprint grid cell in world units

// Gameplay windows for an action game (seconds). Kit one-shots are 1–2 s.
const RETIME: Record<string, { window?: number; speed?: number; loop: boolean; role: string }> = {
  Idle_A: { speed: 1, loop: true, role: 'idle' },
  Walking_A: { speed: 1.25, loop: true, role: 'walk' },
  Running_A: { speed: 1.1, loop: true, role: 'run' },
  Melee_1H_Attack_Chop: { window: 0.55, loop: false, role: 'attack' },
  Melee_1H_Attack_Slice_Diagonal: { window: 0.5, loop: false, role: 'attack' },
  Melee_2H_Attack_Chop: { window: 0.7, loop: false, role: 'attack' },
  Melee_1H_Attack_Stab: { window: 0.45, loop: false, role: 'attack' },
  Ranged_Bow_Release: { window: 0.45, loop: false, role: 'attack' },
  Ranged_Magic_Spellcasting: { window: 0.6, loop: false, role: 'attack' },
  Ranged_Magic_Shoot: { window: 0.5, loop: false, role: 'attack' },
  Hit_A: { window: 0.3, loop: false, role: 'hit' },
  Death_A: { window: 0.8, loop: false, role: 'death' },
  Sit_Floor_Idle: { speed: 1, loop: true, role: 'sit' },
  Sit_Chair_Idle: { speed: 1, loop: true, role: 'sit' },
};

function kindOf(pack: string, name: string, skinned: boolean): string {
  const n = name.toLowerCase();
  if (skinned) return 'character';
  if (pack === 'Adventurers' || (pack === 'Skeletons' && !n.includes('arrow'))) return 'gear';
  if (/building|crypt|shrine|watertower/.test(n)) return 'building';
  if (/^wall|fence|gate|arch|barrier|pillar|column|stairs|primitive_(wall|slope)/.test(n)) return 'structure';
  if (/tree|bush|rock|grass|plant|haybale/.test(n)) return 'nature';
  if (/floor|road|path|base|terrain|tile/.test(n)) return 'ground';
  if (/lantern|torch|streetlight|candle|lamp/.test(n)) return 'light';
  return 'prop';
}

type Entry = Record<string, unknown>;
const models: Record<string, Entry> = {};

async function addModel(pack: string, rel: string) {
  const file = join(KAYKIT, pack, rel);
  const doc = await io.read(file);
  const root = doc.getRoot();
  const scene = root.getDefaultScene() ?? root.listScenes()[0];
  const b = getBounds(scene);
  const s = PACK_SCALE[pack];
  const size = [0, 1, 2].map((i) => (b.max[i] - b.min[i]) * s);
  const center = [0, 1, 2].map((i) => ((b.max[i] + b.min[i]) / 2) * s);
  const skinned = root.listSkins().length > 0;
  const name = rel.split('/').pop()!.replace(/\.(gltf|glb)$/, '');
  const kind = kindOf(pack, name, skinned);
  // Footprint: round, not ceil, so a 2.04-deep counter fits 2 cells.
  const footprint = [Math.max(1, Math.round(size[0] / CELL)), Math.max(1, Math.round(size[2] / CELL))];
  // Forward: KayKit models face +Z. For thin structures, forward is the thin axis.
  const forward = kind === 'structure' && size[0] < size[2] * 0.5 ? [1, 0, 0] : [0, 0, 1];
  models[`${pack}:${name}`] = {
    url: `/kaykit/${pack}/${rel}`,
    pack, name, kind, scale: s,
    size: size.map((v) => +v.toFixed(3)),
    // Anchor: the point that sits on the ground: centre of the footprint at min Y.
    anchor: [+center[0].toFixed(3), +(b.min[1] * s).toFixed(3), +center[2].toFixed(3)],
    originOffCentre: Math.hypot(center[0], center[2]) > 0.25,
    footprint, forward,
    materials: root.listMaterials().map((m) => m.getName()),
    meshes: root.listMeshes().length,
    ...(skinned ? { height: +size[1].toFixed(3) } : {}),
  };
}

const clips: Record<string, Entry> = {};
async function addClipLib(rel: string) {
  const doc = await io.read(join(KAYKIT, rel));
  for (const a of doc.getRoot().listAnimations()) {
    let dur = 0;
    for (const s of a.listSamplers()) {
      const t = s.getInput()?.getArray();
      if (t && t.length) dur = Math.max(dur, t[t.length - 1]);
    }
    const name = a.getName();
    const r = RETIME[name];
    const timeScale = r ? (r.window ? dur / r.window : r.speed ?? 1) : 1;
    if (clips[name]) continue;
    clips[name] = {
      lib: `/kaykit/${rel}`, duration: +dur.toFixed(3),
      ...(r ? { role: r.role, loop: r.loop, timeScale: +timeScale.toFixed(3), playedDuration: +(dur / timeScale).toFixed(3) } : {}),
    };
  }
}

if (!KAYKIT || !existsSync(KAYKIT)) {
  mkdirSync('rig/public', { recursive: true });
  writeFileSync('rig/public/manifest.json', JSON.stringify({ worldUnit: 'none', cell: CELL, packScale: {}, models: {}, clips: {} }));
  console.log(`ingest: no characters (${KAYKIT ? `${KAYKIT} not found` : 'set KAYKIT_DIR to the KayKit library to add them'})`);
  process.exit(0);
}

for (const pack of PACKS) {
  for (const group of ['gltf', 'characters']) {
    const dir = join(KAYKIT, pack, group);
    if (!existsSync(dir)) continue;
    for (const f of readdirSync(dir).filter((f) => /\.(gltf|glb)$/.test(f)).sort()) {
      await addModel(pack, `${group}/${f}`);
    }
  }
}
const animDir = 'Character_Animations/animations/Rig_Medium';
for (const f of readdirSync(join(KAYKIT, animDir)).filter((f) => f.endsWith('.glb')).sort()) {
  await addClipLib(`${animDir}/${f}`);
}

const kinds: Record<string, number> = {};
for (const m of Object.values(models)) kinds[m.kind as string] = (kinds[m.kind as string] ?? 0) + 1;
mkdirSync('rig/public', { recursive: true });
writeFileSync('rig/public/manifest.json', JSON.stringify({ worldUnit: 'KayKit Dungeon unit (wall tile = 4)', cell: CELL, packScale: PACK_SCALE, models, clips }, null, 1));
console.log(`ingest: ${Object.keys(models).length} models (${JSON.stringify(kinds)}), ${Object.keys(clips).length} clips, ${Object.values(clips).filter((c) => c.role).length} retimed`);
