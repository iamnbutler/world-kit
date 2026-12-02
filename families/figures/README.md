# figures

Dawnmere's people as rigged 3D models: the humanoid skeleton, heroes and foes in light, medium and heavy gear, the
townsfolk and the folk drawn from them, their held items and tools, and the motion library. The contract other work builds on (bones, sockets, clips, scale, making a new figure) is
[docs/figures.md](../../docs/figures.md).

| File | What |
|---|---|
| `build.py` | builds every look in the snapshot: armatures, skinned meshes, items, actions; writes `export/figures/` |
| `rig.py` | the skeleton and rig48's pose solver (`joints()`), and the bone frames actions are keyed with |
| `kit.py` | mesh primitives (faceted tubes, ellipsoids, plates, skirts) and new-game's palette onto the kit's ramps |
| `garments.py` | the body (head, face, hair, hands) and rig48's garment kits |
| `items.py` | rig48's item kits, each in its socket's frame |
| `clips.py` | the motion library: rig48's clips and the derived ones (walk, turns, block, stun, corpse), and their metadata |
| `town.py` | the town clips (sweep, hammer, carry, sell, wave) and the tools they hold |
| `folk.py` | body frames and builds, and the folk generator (`figure_folk_NN`) |
| `palette.py` | the palette atlas (`textures/figures/palette.png`) and each colour's cell |
| `scenes.ts` | the rig's scenes: `figures`, `figures_far`, `figures_moves`, `figures_moves_<look>` |
| `rig48_clips.json` | the design snapshot: rig48's bodies, looks and clips (`tools/figures/dump_rig48.ts`) |

```sh
make build FAMILY=figures
make preview FAMILY=figures
make figures LOOKS=vanguard,lancer      # shots through the pixel pass and clip sheets into renders/figures/
```
