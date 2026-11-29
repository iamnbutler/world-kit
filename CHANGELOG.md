# Changelog

All notable changes to the kit are written here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow the rules in [CONVENTIONS](CONVENTIONS.md#versioning).

## Unreleased

First public release: a modular 3D pixel-art building kit of 1,143 pieces in seven families (houses 222, lines 143, ground 287, props 221, attachments 120, landmarks 72, vegetation 78), each built from hand-placed parts by a Python script run in Blender 5.3.0, exported as GLB with per-piece metadata. The pieces are drawn at 32 texels per unit on a palette of five-step ramps for an orthographic camera at 32° and 34 px per unit with a pixel pass. Metadata covers slots, sizes, holes and fits, open sides, decoration points, layers for cutaways, slices for spanning pieces, colourways and ambient motion. `make check` enforces the conventions, including a quiet budget for large surfaces. A slim preview renderer (`rig/`) shows any piece or family at the game camera. Code is MIT; the models, drawings and Blender files are CC0 1.0.

### Added

- Broadleaf trees, rebuilt to [the tree brief](docs/design/trees.md): `tree_oak_a`, `tree_birch_a`, `tree_willow_a` and `tree_apple_a`, each with `_spring`, `_autumn` and `_winter` builds (apple blossom in spring, apples in autumn). Branches grow into hand-placed crown lobes down to 1 px twigs; foliage is leaf clusters on its own materials, with `dark`, `pale` and `olive` colourways in summer and `early` and `late` in autumn. Also `tree_dead_struck_a` (a lightning-struck dead oak), stumps (`tree_stump_cut_a`, `tree_stump_axe_a`, `tree_stump_mossy_a`) and `log_fallen_c`, a fallen trunk about 8 long.
- Inland water in ground: shaped stream, river and pond pieces several cells across (`stream_*`, `river_*`, `pond_*`) and a waterfall in width and height slices (`waterfall_lip_*`, `waterfall_sheet_*`, `waterfall_pool_*`). Each carries its water in kit.json (`water`: regions with a level, a flow and a depth) and its mouths (`ends`), and the rig places that water with the piece, cuts the lawn round it (raised levels too) and draws inland water in layers by distance to the shore. A new motion kind, `pour`, for falling water. Two recipes, `hill-brook` and `river-gorge`.
- Inland cliffs, slopes and hills in ground, shaped across several cells like the inland water: rock and earth cliffs at 1.20, 2.40 and 3.60 (`cliff_rock_h*`, `cliff_earth_h*`: 3-cell reaches whose crest swings in and out, 1-cell spans, outer and inner corners), a cave mouth, a shelf, a seam of ivy and two cart ramps up a cliff; grassy and scree slopes for a 1.20 level's edge (`hill_slope_h12_*`); four hills (`hill_round_a`, `hill_long_a`, `hill_knoll_a`, `hill_twin_a`) and two scree fans. A new kit.json field, `lawn_cut`, lets a piece cut the lawn its own turf replaces; the rig cuts it from the ground's or a level's lawn. A recipe, `valley-falls`.
- Recipes (`recipes/`): sixteen common compositions of kit pieces, each a rig scene (`recipe:<name>`) with a few points on how its pieces go together. CI renders their thumbnails with the pieces' for the gallery's Recipes tab.
- Categories (`shared/categories.json`): 48 categories in 8 groups for browsing the kit, from rules over names, slots and metadata. A piece may be in several; `export/kit.json` carries each piece's list as `categories`, and `make index` fails if a piece is in none.

### Changed

- **Breaking:** inland water moved to the new style. The bank set (`edge_bank_a/b/c`, `_short_a`, `_corner_out_a`, `_corner_in_a`, `_curve_out_a`, `_curve_in_a`, `_ragged_a`) is rebuilt as low turf banks for water at −0.16 (same names, frames and origins); `edge_weir_a` sits on −0.16, and `edge_millrace_a` carries its own water. The town generator's river and stream, ponds, the moat, the village pond and the scenes and recipes with inland water draw it with `inland()` at −0.16; floating pieces placed at height 0 ride up to it. The sea and harbours are unchanged at −0.30.

### Removed

- The broadleaf trees, saplings, most pines, the tree stump and planter, and `tuft_flowers_a` are not in this release. They will be rebuilt under the same names.

### Before the public release

The kit was developed privately from 0.1.0 to 1.7.0. 0.1 started with one half-timbered wall bay (frame, infill, hole, window, door slices, a 45° gable roof) and the metadata format. 0.2–0.4 added the upper storey and jetty, chimneys, roof variation and the six house styles that restyle a piece by material role. 0.5 split the kit into families with their own builds; 0.6–0.9 added lines, ground, props, attachments, vegetation and landmarks, water's-edge pieces, terraces and farm plots. 1.0 settled the storeys at 3.30 and 2.80 and every roof at 40°. 1.1–1.2 made drawings calmer under a value budget. 1.3 added layers for cutaways and quiet roof ramps; 1.4 the quiet budget for every large surface and quiet plaster ramps; 1.5 slices for pieces that span a gap; 1.6 the `flyoff` and `bob` motion kinds; and 1.7 seven ramps for natural terrain. Index snapshots from 0.4.0 to 1.2.0 are kept in `releases/`.
