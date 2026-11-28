# The rig

The preview renderer for world-kit: a three.js scene drawn through a palette-quantised pixel pass at the game camera, with the kit's pieces loaded from `export/`. It is how a piece is judged: orthographic, 32° above the horizon, 34 px per unit, every material quantised onto its five-step ramp.

```sh
bun install                    # once, at the repo root
make preview                   # a family sheet (FAMILY=props) or one piece (PIECE=barrel_a)
```

`make preview` serves the rig locally and opens it on the piece or the family's sheet. In the view:
- **Q** and **E** turn the camera in 45° steps; judge a piece from all 8 yaws.
- `?time=dusk` (or `night`, `dawn`, `rain`) switches the mood. Judge by day first, then dusk.
- `?nomotion` stills ambient motion; `?art=854x480` fixes the art resolution; `?noui` hides the panel.

The rig serves the repo's own `export/` and `textures/` with no cache, so a rebuild shows on reload.

## What's where

| Path | What |
|---|---|
| `rig/src/pixel.ts`, `materials.ts`, `palette.ts` | The pixel pass, the lit materials and the palette ramps. `palette.ts` is the palette's source; `shared/draw.py`'s `RAMPS` mirrors it |
| `rig/src/camera.ts` | The game camera: orthographic, 32°, 34 px per unit, stepped yaw |
| `rig/src/assets.ts` | Loading kit pieces by asset key (below), styles, swatches and colourways |
| `rig/src/scene.ts`, `kitscene.ts` | The scene registry and helpers: `sheet()` lays pieces out in rows on plain ground |
| `rig/src/anim.ts` | Plays kit `sway` and `loop` motion on an 8 Hz clock |
| `rig/src/water.ts` | Water regions: surface at y −0.30, bed at −0.60 |
| `rig/src/main.ts` | Boot, the render loop and URL parameters |
| `rig/vite.ts` | The `/own/` route that serves the repo's files, and the shared Vite config |
| `families/<family>/scenes.ts` | Each family's sheet and test scenes |

## Scenes

A scene file exports `scenes`: a map of name to `SceneDesc`, or to a function returning one when the scene is costly to build. The rig finds `families/*/scenes.ts`, `gen/scenes.ts` and `recipes/scenes.ts` (the [recipes](../recipes/README.md), `recipe:<name>`) and opens `?scene=<name>`. A family's sheet uses `sheet()` from `kitscene.ts`:

```ts
sheet('props', [['barrel_a', 'barrel_open_a', 'barrel_lying_a'], ['crate_a', 'crate_small_a']])
```

## Asking for a kit piece

A scene `Prop`'s `m` is an asset key. World-kit pieces are `own:<piece>[@<texture set>][#<style>[~<swatch>]][!<colourway>]`:
- `own:cart_a` is the piece as exported;
- `own:cart_a@d16` draws it with another texture set (`textures/<set>/`);
- `own:wall_frame_post_a#oak_limewash~p=bone,s=cloth` is a house piece in a style, with a swatch (`p` plaster, `s` shutters, `d` door, `r` roof, each a ramp, optionally `ramp:drawing`);
- `own:cart_a!tarred` is a colourway from kit.json (CONVENTIONS, "Colourways"). Or set `c: 'tarred'` on the prop and leave `m` plain, which keeps every `m.split('#')` name lookup working;
- `own:cart_a!wood=blue,wood.001=red` is an ad-hoc remap: a material or bare ramp, then the ramp to draw it on.

`assets.ts` exports `reink(texture, fromRamp, toRamp)`, the step-for-step redraw that colourways use.

## Characters

The kit has no characters. A sheet places a hero beside the pieces for scale (`hero: false` leaves it out), using KayKit's CC0 characters. They aren't in this repo: set the `KAYKIT_DIR` environment variable to a folder holding them, and the rig serves it at `/kaykit/`. Without it, sheets show the pieces alone.
