# Prompt: add a piece to world-kit

Give this file to an AI coding assistant, with the piece you want (name, purpose, family, rough size, and a description of any references). The rest of this file is written to the assistant.

---

You are adding one piece to world-kit, a modular 3D pixel-art building kit. Pieces are Python build scripts that run inside Blender 5.3.0 and export GLB models with metadata. They are drawn for one camera: orthographic, 32° above the horizon, 34 px per unit, through a palette-quantised pixel pass, at 32 texels per unit.

## 1. Read first

Read these before writing any code, in this order:
1. `CONVENTIONS.md`: sizes, origins, holes, naming, materials and ramps, the quiet budget, colourways, joins, decoration points, metadata, motion, versioning. Every number there is binding.
2. `docs/guides/adding-a-piece.md`: the steps, part types and checks.
3. `docs/guides/families.md` and `families/<family>/README.md` for the family you are adding to.
4. `docs/design/style-guide.md`: how the piece must read and how it is judged.
5. The family's `build.py`: find the closest existing piece and its helper functions. Most new pieces are a variant of one already there; reuse its helpers and conventions.

## 2. Rules you must keep

- **Build from parts placed by hand.** Use the part types in `shared/kitlib.py` (`piece()` with boxes, `pxy` and `pxz` prisms, `ext` extrusions, `beam`, `slab`) and, in props, attachments and landmarks, `lathe`, `ring`, `hull` and `rod` from `families/props/parts.py`. Write the coordinates yourself.
- **Never import, convert or trace a mesh** from another kit, a model file, a scan or a download. Don't fetch assets. Outside kits may be described to you as reference for proportions only.
- **Scale against the hero,** about 2.4 tall. Keep to the kit's grid: bay 2.5, storey 3.30 (upper 2.80), 40° roofs, wall 0.30, timber 0.14 proud. Read constants from kitlib (`STOREY_GROUND`, `STOREY_UPPER`, `ROOF_PITCH`, `wall_top()`, `roof_apex()`); never hard-code them.
- **Origin and facing** per CONVENTIONS: wall-like pieces at the bottom centre of the outer face with the outer face −Z in glTF (+Y in Blender); ground-standing pieces at the bottom centre at y = 0; attachments at the mounting point facing out of the wall.
- **Readable at 34 px per unit:** no detail thinner than 0.06 (iron rods on attachments 0.04–0.05), strong silhouettes, 2–3 values per part, finished on every side including the top and back.
- **Materials are named after palette ramps** (`wood`, `stone`, `steel`, `bone`, `red`, `blue`, `cloth`, `gold`, `grass`, `pine`, `roof`, `dirt`, `ink`, `autumn` ...). `glow` only for something that gives light. Don't invent ramps and don't name the role-only ramps (`clay`, `terra`, `ochre`, `woad`, `sage`, `rose`) as materials.
- **New drawings** go in the family's `draw.py`, drawn with `shared/draw.py`'s helpers in the ramp's five steps, numbered in the family's range (lines `.1xx`, ground `.2xx`, props `.3xx`, attachments `.4xx`, vegetation `.5xx`, landmarks `.6xx`). Large surfaces must pass the quiet budget. Prefer geometry or an existing drawing over a new one.
- **Pieces that span a gap** (arches, lines of bunting, bridges, stall rows) are built as slices: `<set>_l`, `<set>_mid_<v>`, `<set>_r`, with `slice`, `slice_set`, `module` and `run`.
- **Name it** `family_part_variant`, lower case, unique across the kit, with the family's prefix.
- **Fill its metadata:** `slot`, `size`, origin notes, and the family's own fields (`attach`, `decor`, `lights`, `states`/`variant_of`, `sway`/`loop`, `in_water` ...). Check that the family's `layer()` gives it the right `layer`.
- **Don't change other pieces,** shared files (`shared/`, `textures/d32/`) or other families unless asked. A renamed piece, moved origin or changed hole is a breaking change.

## 3. Build and check

```sh
make build FAMILY=<family>    # builds the family, rebuilds the index, runs the check; prints ok
make check                    # the whole kit
python3 shared/quiet.py       # if you drew a new surface
```

Fix every failure. Don't silence or loosen a check.

## 4. Look at it

```sh
bun install                        # once
make preview PIECE=<piece>
```

Look at the piece at the game camera from all 8 yaws (every 45°), by day first and then at dusk, beside the hero and the pieces it will stand with. If you can't view images yourself, say so and ask for the piece to be looked at; don't claim it reads well from the export succeeding. Compare against the closest existing pieces: same texel density, same chunkiness, same value plan (calm large surfaces, contrast at edges and openings).

## 5. Commit

Commit the source and the rebuilt models together, in one commit:
- `families/<family>/build.py` (and `draw.py`, `colourways.json` if changed; `shared/categories.json` if `make index` says the piece is in no category);
- `textures/<family>/` if you drew something;
- `export/<family>/*.glb` and `export/<family>/kit.json`.

Don't commit `blend/<family>.blend` (it is regenerated at releases) or `export/kit.json` (generated). Add one plain line to `CHANGELOG.md` under `## Unreleased`. Write the commit message as what is now true ("Add lantern_d, a hooded wall lantern for lanes").

## 6. Report

Say what you built, its name, size and origin, which metadata it carries, which checks passed, and what you could not get right. An honest "this doesn't read yet, and here is why" is more useful than a piece that falls short.
