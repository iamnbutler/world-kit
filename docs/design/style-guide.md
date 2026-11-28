# Style guide

How a piece should read at the game camera, and how to judge it. The hard limits are in [`CONVENTIONS.md`](../../CONVENTIONS.md) ("Quiet budget", "Materials and textures"); this page gives the rules behind them. Percentages are the share of a drawing's texels at each ramp step (step 0 darkest, step 4 lightest).

## Value and contrast

**The one rule behind the rest:** a town reads well when large surfaces stay quiet and contrast is spent at edges, openings and props. When every surface uses three or four ramp steps in near-equal shares, nothing leads.

**Every large surface** (roof, road, wall infill, grass):
- one body step covers at least 75% of the drawing;
- one neighbouring step may cover up to 15%;
- anything two steps from the body is for joints and shadow lines only, under 8%.

CONVENTIONS' quiet budget is the checked form of this: large surfaces at most 25% off the body step, 10% lighter, 6% two or more steps away, luma sd 22; roofs at most 8% off the body, one step either side. `python3 shared/quiet.py` prints every drawing's numbers, and `make check` fails a large surface over the budget.

### Roofs

- Keep tiles chunky (16 texels) with a lit lower lip; no thin course lines.
- The body step covers almost the whole roof. Lighter tiles only as the lit lip and a few single tiles.
- Darker tiles in a few clusters of 3 to 8 touching tiles, never single dark tiles (they read as holes).
- The darkest steps only for joints and the shadow under a lip.
- Thatch is close to one value, with a darker band under the ridge and at the eave.
- No mark repeats at the 2.5 strip period.
- Roof patches and moss: at most one per four ridge pieces on a house, and none on a small roof.
- Roof colours stay quiet: roofs are the largest planes on screen, so they sit near plaster and dirt in chroma. Saturation belongs to fronts, doors and people.

**Check:** at the game camera a roof reads as one colour with a few soft areas of wear. If single tiles can be counted, it is still too contrasty.

### Roads and paving

- Cobble joints at most a fifth of the area, one texel wide; stones on one step, a few lighter in small groups.
- Worn paving is flatter than unworn, not brighter: the same setts and joints, a few a step lighter. A track drawn a step lighter throughout reads as a road marking.
- No line down the centre of a street; a gutter, if any, runs along one kerb.
- The road should be the quietest large area in the frame.

### Edges and grass

- Where paving meets grass, the boundary wanders (up to 0.3 along a 2.5 piece), in several profiles and their mirrors, so neighbours never match. A strip of bare earth between stone and grass helps on some of the edge.
- Grass is two values in broad soft areas, darker under trees and along hedges, worn at gates. Few light marks.

### Walls

- Rubble: stones on two neighbouring steps, joints one step down, no lightest step except a few lit top edges.
- Brick: one body step with single lighter bricks and one-texel mortar; never the lightest step.
- Plaster: one value, with stains a step darker at the foot, under sills and under the eave, drawn as shapes, not speckle.
- Day windows are glass with a glint, not solid black; some show a curtain or an inner shutter.
- Wide openings show closed doors by default.

### Where colour goes

- Plaster mostly pale; tints are for some houses, and neighbours don't share one.
- Paint (doors, shutters) and cloth (awnings, stall covers, flags) carry the saturated colour.
- Light marks are the loud ones: a lighter texel on a mid surface reads as a fleck, a dark joint as texture. Spend the budget on joints.
- Nothing fixed per tile that the eye can count: a light element in a tile repeats every 2 or 2.5 units down a street. Put it in a variant.

## Shape

- Strong silhouettes, 2–3 values per part, chunky hoops, rims and frames standing proud of the body.
- Nothing thinner than 0.06 for props (0.04 for iron rods on attachments): it vanishes at 34 px per unit.
- Open containers show their contents; an empty one needs a dark floor well below the rim to read as open.
- Finished on every side: the camera turns.

## Judging a piece

Judge it the way the game shows it, never in Blender's viewport:
1. **At the game camera:** orthographic, 32° above the horizon, 34 px per unit, through the palette-quantised pixel pass. `make preview` opens the piece or its family sheet this way.
2. **From all 8 yaws,** every 45°. Q and E turn the view. Backs, ends and tops count as much as fronts.
3. **By day first.** Dusk flatters everything, so the day view is the one that decides. Then check dusk, where lights and lit windows must work.
4. **Beside the hero** (about 2.4 tall) and beside the pieces it will stand with: a door should read as a door beside the hero, a barrel as a barrel beside a wall.
5. **Compare before and after** at the same camera and yaw when changing an existing piece.

An export succeeding is not done. If something looks wrong and you couldn't fix it, say so in the pull request and show it.
