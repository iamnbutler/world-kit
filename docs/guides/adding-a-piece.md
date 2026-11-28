# Adding or changing a piece

From an idea to a committed GLB. Read [`CONVENTIONS.md`](../../CONVENTIONS.md) first: it has every size, origin, hole, naming rule and metadata field this page refers to. Each family's own sizes and fields are in [families](families.md) and in `families/<family>/README.md`.

## Before you start

- **Prerequisites:** Blender **5.3.0** exactly, on your `PATH` as `blender` (or pass `BLENDER=/path/to/blender`), and Python 3. Other Blender versions change every GLB's bytes. To preview, you also need [Bun](https://bun.sh).
- **Pick the family** whose prefixes fit the piece (CONVENTIONS, "Naming"). A thing fixed to a wall at a decoration point is an attachment; a thing standing loose on the ground is a prop; a one-off structure off the bay grid is a landmark.
- **Name it** `family_part_variant`, lower case, unique across the kit: `barrel_lying_a`, `lantern_c`, `edge_bank_b`. Variants that change the look but not the fit are `_a`, `_b`, `_c`.
- **Decide whether it spans.** If a town needs it at more than one width (an arch, a line of bunting, a bridge, a stall row), build it as slices ([slices](../design/slices.md)).

## Size and frame

- **Units:** 1 unit = 1 world unit; Blender is Z up and the export is Y up. The hero is about **2.4** tall: size everything against that. A door (2.6) reads as a door beside the hero, a barrel is about 0.84, a crate 0.6.
- **Origin:**
  - wall-like pieces (walls, lines, edges, slices): the bottom centre of the outer face, on the run line, with the outer face toward −Z in glTF (+Y in Blender);
  - pieces standing on the ground (props, vegetation, landmarks): bottom centre at y = 0;
  - attachments: the mounting point on the wall face, facing out like a wall piece;
  - inserts: the bottom centre of the hole they fill;
  - ground tiles: the centre of the top face.
- **Front:** a piece with a front (a cart, a stall, a notice board) faces −Z like a wall. Loose props have none and can be turned freely.
- **Grid:** walls and lines run on the 2.5 bay; ground tiles are 2.5 × 2.5.

## Reading at 34 px per unit

The game camera is orthographic, 32° above the horizon, at 34 px per unit, so a barrel is about 28 px tall and a hero about 69 px.
- **No detail under 0.06** (iron rods on attachments may go to 0.04–0.05 square). Anything thinner vanishes or flickers.
- **Strong silhouettes:** hoops, rims, frames and lids stand proud of the body; wheels show their spokes.
- **2–3 values per part.** Big flat areas stay quiet; contrast goes at edges and openings.
- **Depth on the face:** timber 0.14 proud of infill, openings recessed. Anything flat on a wall stands off at least 0.15 so it clears the timber.
- **Finished on all sides,** tops and backs included: the camera turns in 45° steps.
- Features on a vertical face that must survive the camera's 0.85 squash are 2 texels tall or run horizontally.

## Ramps

Each material is named after a palette ramp (CONVENTIONS, "Materials and textures"). Use the ramps that fit the thing; the usual ones per family are in [families](families.md). In short:
- `wood` and `wood.001` (planks), `stone` and `stone.001` (ashlar), `steel` (iron), `bone` (plaster, pale cloth), `dirt`, `ink` (darkest: slits, holes, tar);
- `red`, `blue`, `cloth`, `gold`, `purple` for paint and cloth;
- `grass` for leaves, `pine` for moss and ivy, `autumn` for produce and autumn leaves, `roof` for terracotta;
- `glow` only for something that gives light (lamp glass, flames).

Don't name the role-only ramps (`clay`, `terra`, `ochre`, `woad`, `sage`, `rose`) as materials in ordinary pieces; they are for styles and colourways.

## Build it

1. **Write the parts** in `families/<family>/build.py`. A piece is a list of parts placed by hand, in Blender coordinates (Z up):
   - `(mat, lo, hi, grain)`: a box from corner `lo` to `hi`, `grain` `'x'`, `'y'` or `'z'` for wood running along that axis;
   - `('pxy', mat, poly, z0, z1)`: a vertical prism from a convex (x, y) polygon (posts, barrels);
   - `('pxz', mat, poly, y0, y1)`: a prism in the wall plane from an (x, z) polygon (members that sag or taper);
   - `('ext', mat, poly, x0, x1)`: a (y, z) polygon extruded along X (roofs, mouldings);
   - `('beam', mat, a, b, w, (y0, y1))`: a slanted timber in the wall plane, ends cut plumb;
   - `('slab', mat, points, thickness)`: a slab under a planar polygon (roof planes no extrusion fits);
   - props, attachments and landmarks also use `lathe`, `ring`, `hull` and `rod` from `families/props/parts.py` (turned solids, open rings, convex hulls placed by hand).

   `piece(name, parts)` in `shared/kitlib.py` builds the object and its world-scale UVs; the props-style families use `make(name, parts, META)`, which also measures `size` and `footprint`. Reuse the family's existing helpers: most pieces are a variant of something already there. Every part is convex and turned outward by construction.

   **Never import or convert a mesh** from another kit or file format. Outside kits may be looked at for reference only, and are credited in [`CREDITS.md`](../../CREDITS.md).
2. **Add it to `build()`** so the build exports it.
3. **Fill its metadata** in the family's `META['pieces']` (or its `meta()` function): at least `slot`, `size`, `origin` notes for exceptions, and the family's own fields ([families](families.md)). Add `decor` points other pieces can use, `lights` if it gives light, `sway`/`loop` if it moves, the slice fields if it spans, `in_water` if it stands in water. The build writes `layer` from the family's `layer()` function; check it puts your piece in the right layer.
4. **New drawings,** if it needs one: draw it in the family's `draw.py` with the helpers in `shared/draw.py` (`Canvas`, `save`, `png`, `RAMPS`), in the ramp's five steps, 32 texels per unit. Number it in the family's range (lines `.1xx`, ground `.2xx`, props `.3xx`, attachments `.4xx`, vegetation `.5xx`, landmarks `.6xx`) and register it: `MATS['wood.301'] = 'props/<file>'`. A drawing for a large surface must pass the quiet budget.
5. **Colourways,** if a town would repeat it in several colours: add a group in `families/<family>/colourways.json` (CONVENTIONS, "Colourways"). This needs no Blender run.

## Check it

```sh
make build FAMILY=props    # build the family, rebuild the index, run the check
make check                 # the check across the whole kit (make check FAMILY=props for one)
python3 shared/quiet.py    # every drawing's quiet-budget numbers
```

`make build` prints `ok` when the check passes. The check fails on unknown materials, inside-out faces, missing metadata (`layer`, slice fields), duplicate names, a large-surface drawing over the quiet budget, bad colourways and unknown motion kinds.

## Look at it

```sh
bun install                    # once
make preview PIECE=barrel_lying_a
make preview FAMILY=props      # the family sheet
```

`make preview` opens the rig at the game camera with the pixel pass. Judge the piece as the [style guide](../design/style-guide.md) says: from all 8 yaws (Q and E turn the view), by day first and then at dusk (`?time=dusk`), beside the hero and the pieces it stands with. An export succeeding isn't done.

## Commit it

Commit the source and the rebuilt output together, in one commit:
- `families/<family>/` (and `textures/<family>/` for new drawings);
- `export/<family>/*.glb` and `export/<family>/kit.json`.

`blend/<family>.blend` is regenerated only at releases, so leave it out unless you built with `BLEND=1` for a release. Add a line to `CHANGELOG.md` under `## Unreleased` saying what changed, in plain words. Then open a pull request ([CONTRIBUTING](../../CONTRIBUTING.md)).

## Changing an existing piece

- Keep its name, origin, size and fit unless the change is meant to break them: a rename, a moved origin or a changed hole is a breaking change (CONVENTIONS, "Versioning").
- Compare before and after at the same camera and yaw.
- Rebuild the whole family: `make build` re-exports every piece in it and removes the GLBs of pieces no longer built.
