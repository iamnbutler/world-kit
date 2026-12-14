# world-kit

world-kit is a modular 3D building kit for top-down pixel-art games: half-timbered houses, fences and walls, streets and ground, props, things fixed to buildings, landmarks and plants. Every piece is a small Python build script that runs in Blender and writes a GLB model with metadata, so a generator or a level editor can snap pieces together without a hand-written table. The pieces are drawn for one camera and one pixel pass, so a whole town built from them reads as one game.

![A town built from world-kit pieces](https://world-kit-media.nate.rip/readme/town.png)

[Browse every piece](https://world-kit.nate.rip).

## The look

- **Camera:** orthographic, 32° above the horizon, 34 screen pixels per world unit. It turns in 45° steps, so every piece is finished on all sides.
- **Pixel pass:** each frame is rendered at low resolution and every material is quantised onto its own five-step palette ramp.
- **Textures:** drawn as pixel art, 32 texels per unit, sampled nearest with no mipmaps. Drawings hold values (ramp steps 0–4), not final colours.
- **Scale:** a wall bay is 2.5 wide, a ground storey 3.30 tall, roofs 40°; the hero is about 2.4 tall.
- **Values:** large surfaces (roofs, walls, roads, grass) stay quiet; contrast and colour go at edges, openings and props.

## What's in the kit

| Family | Pieces | What |
|---|---|---|
| houses | 222 | Walls, openings, corners, storeys, roofs, chimneys, shop fronts, extensions, house styles |
| lines | 143 | Fences, low and dry-stone walls, hedges, the town wall: spans, posts, corners, ends, gates, towers |
| ground | 287 | Cobble, path and flag tiles, kerbs, edges, steps, aprons, fields and crops, banks, bridges, docks |
| props | 221 | Barrels, crates, sacks, carts, stalls, a well, street furniture, trade yards, animals, boats |
| attachments | 120 | Lanterns, signs, window boxes, awnings, downpipes, ivy, bunting, roof clutter |
| landmarks | 72 | Windmill, watermill, chapel and church parts, towers, market hall, ruins, ships |
| vegetation | 78 | Bushes, ferns, heather, tufts, reeds, rocks, heaps, logs, tub trees, tall pines |
| creatures | 51 | Skinned foes with their clips: hounds, boars, slimes, mushrooms, wisps and water spirits, the Wraith's minions, the undead, bog folk, storm birds, bosses |

1,143 pieces in all. More trees are being rebuilt and will join vegetation.

## Quick start

### A. Use the models

The models are already built and committed; you need nothing else.
- `export/<family>/*.glb`: one GLB per piece.
- `export/<family>/kit.json`: each family's metadata.
- `make index` merges them into `export/kit.json`, the whole kit's index (generated, not committed). To pin a version, use `releases/kit-<version>.json`.

### B. Make a piece

You need **Blender 5.3.0 exactly** (other versions change every GLB's bytes), on your `PATH` as `blender` or passed as `BLENDER=…`, and **Python 3**. To preview, you also need [Bun](https://bun.sh).

```sh
make build FAMILY=props    # build one family, rebuild the index, run the check
make check                 # check the whole kit against CONVENTIONS
bun install                # once, for the preview
make preview               # open the rig at the game camera on a family sheet (FAMILY=…) or one piece (PIECE=…)
```

Then read [adding a piece](docs/guides/adding-a-piece.md).

### C. See how pieces compose

[Recipes](recipes/README.md) are common compositions built from kit pieces: a half-timbered house, a shop front, a terrace, a market corner, a fenced yard, a well square, a chapel, a bridge over a stream, a town gate and a few small scenes. Open any of them with `make preview SCENE=recipe:timber-house`. The gallery's Recipes tab shows only the ones picked as finished (`recipes/gallery.ts`); the rest are internal demos you open locally.

## Using the GLBs in your own engine

The GLBs work in any glTF loader (Godot, Unity, three.js and others).
- **Frame:** Y up, 1 unit = 1 world unit, no node transforms. Wall-like pieces face −Z (their outer face), with "left" and "right" as seen from outside.
- **Origins:** walls, lines and slices at the bottom centre of the outer face; ground-standing pieces at the bottom centre; inserts at the bottom centre of their hole; roofs on the ridge line at the wall-top plane; attachments at their mounting point; ground tiles at the centre of the top face.
- **Materials:** each is named after a palette ramp (`wood`, `stone`, `stone.001` …), and its texture holds that ramp's five steps. Use the drawn colours as they are, or map each ramp onto your own palette.
- **Filtering:** set textures to nearest, with no mipmaps, or the drawings blur.
- **Metadata** (`kit.json`, per piece; full list in [CONVENTIONS](CONVENTIONS.md#metadata-exportfamilykitjson-merged-into-exportkitjson)):
  - `slot`: what kind of part it is (`frame`, `insert`, `roof`, `line_span`, `ground_tile`, `prop_ground`, `prop_attached` …);
  - `size` [width, height], and `footprint` on loose pieces;
  - `hole` (the hole a wall piece has) or `fits` (the hole or piece it fills);
  - `open`: the sides that join a neighbour;
  - `decor`: decoration points, each a `name`, an `at` position and a `facing` vector, where other pieces attach;
  - `attach`: the points or places a piece may go;
  - `layer` (`ground`, `upper`, `roof`, `crown`, `whole`), `occludes` and `fade_box`, for cutting away or fading what hides a character;
  - `slice`, `slice_set`, `module`, `run`: spanning pieces built as ends and a tiling middle, to fill any width;
  - `colourways`: named recolourings, each a map from materials to ramps;
  - `sway` and `loop`: ambient motion (wind, birds, floating things) for your renderer to play;
  - `lights`: point lights on lamps and lanterns.

## Docs

- [CONVENTIONS.md](CONVENTIONS.md): every number and rule.
- [docs/](docs/README.md): design rationale, the style guide, camera and visibility, slices, trees, guides, and a prompt for AI coding assistants.
- [rig/README.md](rig/README.md): the preview renderer.

## Town generator

`gen/` builds a walled market town from a seed, using only kit pieces. See [docs/generator.md](docs/generator.md).

## Licence

| Paths | Licence |
|---|---|
| Code: `shared/`, `families/`, `rig/`, the `Makefile` and every other script | MIT ([LICENSE](LICENSE)) |
| Models, drawings and Blender files: `export/`, `textures/`, `blend/` | CC0 1.0 ([LICENSE-ASSETS](LICENSE-ASSETS)) |
| Images in `docs/` | CC0 1.0 ([LICENSE-ASSETS](LICENSE-ASSETS)) |

You can use the models in any project, commercial or not, with no credit required.

## Credits and contributing

- [CREDITS.md](CREDITS.md): tools, reference kits and inspiration.
- [CONTRIBUTING.md](CONTRIBUTING.md): how to add or change a piece and open a pull request.
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) and [SECURITY.md](SECURITY.md).
