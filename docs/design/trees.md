# Trees at the kit camera

How trees should read at the game camera (orthographic, 32°, 34 px per unit, through the palette-quantised pixel pass), and what a tree piece in this kit should carry. The kit's broadleaf and pine trees are being rebuilt; this page is the brief for them.

## What goes wrong

- **Lollipops.** A crown made of solid spheres with a drawn leaf texture reads as stacked balls. Each lump gets its own terminator and its own outline, so the crown never reads as one mass.
- **Shader tricks don't fix it.** Fraying the edges or swapping normals on the same lumps still reads as lumps: the silhouette is the geometry. With the drawn texture gone, it flattens to one value at dusk.
- **Recoloured seasons look the same.** A colourway gives the same shapes in new colours. Autumn should thin and mix, spring should blossom, and winter should be bare branches that still read as a tree.
- **Winter sticks.** A bare tree made of a Y of three cylinders doesn't read. It needs a real branching structure down to 1-pixel twigs.

## What reads

- **One soft mass, broken into leaf clusters** at the edges and inside. The crown is lit as one shape (from an ellipsoid round it), not lump by lump.
- **A broken silhouette.** The crown edge breaks into single pixels, which the quantiser keeps crisp; small dark gaps inside the crown read as leaf shadow.
- **Real branching.** Branches compete for the crown's volume, so the crown shape is the input (a few lobes per species) and the skeleton comes out plausible. Trunks thin as they branch (a pipe-model radius, exponent about 2.1), down to twigs about 1 px across.
- **Root flare and a little twist** on the trunk: the best feature of the current oak, worth keeping.
- **Ramps:** branches on `wood` (`bone` for birch); summer foliage with `pine` for the body and the brighter `grass` step for the lit top, so crowns don't become the most saturated large shapes once roofs are quiet.

## Seasons are builds, not colourways

One skeleton, four builds, exported under the same names as now (`tree_oak_a`, `_autumn`, `_spring`, `_winter`):
- **Summer:** `pine` body, `grass` lit top.
- **Autumn:** a mix of `autumn`, `gold` and a little green, at about 70% of summer's foliage.
- **Spring:** blossom on `bone` among the green for fruit trees, or fresh `grass` for oaks.
- **Winter:** the branches alone.

Keep colourways for variety within a season (`dark`, `turning`, `yellowing`): they're cheap and right for that.

## Budget

- About 3k triangles per tree (around 2.5k for branches and 0.5k for foliage) is fine.
- A crown is about 140 × 120 px at 34 px per unit.
- Trees that sway can't be merged with the static scene, so draw calls add up fast: about 11 per tree over the colour and shadow passes when each tree is its own mesh. Drawn instanced, a whole species costs a couple of calls per pass. Build trees so their parts can be instanced.
- For forests and far trees, a per-yaw impostor (8 frames baked at this camera's elevation and pixel size) is nearly identical to the mesh and costs one quad per tree.

## What a tree piece carries

- `layer: whole`, and `fade_box`: the crown's box in the glTF frame, so a game can fade the crown to show what's under it. The crown ellipsoid's box is the right one.
- `sway` with `kind: lean` for the crown (whole pixels downwind, no turning), stepped on the 8 Hz clock (CONVENTIONS, "Motion").
- Foliage on its own material (`grass.5xx` / `pine.5xx`), separate from branches, so the foliage can be swapped wholesale for a card-based crown later.
- In the piece's notes: the crown masses' centres and radii, which become the crown ellipsoid.

## Building trees now

Until a card-based foliage material lands in the renderer:
- **Trunks and branches:** real geometry with the branching visible. That work carries over unchanged.
- **Foliage:** a few irregular masses (high jitter), not round spheres, on their own material. Don't spend time on leaf textures; a card crown would replace them.
- **Clipped and topiary shapes** (a tub tree's cone and ball, clipped hedges) stay solid: a clipped shape is meant to read as one smooth mass.
- **Shrubs and bushes** stay solid. At 1–1.5 units (about 40 px) cards add little.
- **Conifers:** tiered boughs read well; cards at the bough tips can come later.
