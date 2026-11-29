# Levels

How a map gets two, three or four levels of ground without a model for every corner. CONVENTIONS ("Levels") holds the binding rules; this page shows where they come from. The `hillside-street` recipe shows them together.

## Discrete levels, 1.20 apart

A map's ground is levels on the 2.5 cell grid, not a heightfield. Every kit piece that meets the ground needs flat ground: a house, a stall, a tile, a fence post. A 32° slope that faces away from the camera isn't seen, and a gentle one reads as nothing. Hard steps, with a face the camera can see from one side and a crest from the other, read in pixel art.

The step is 1.20, because the kit was already built on it before it was a rule:

| | |
|---|---|
| Stairs | 8 risers × 0.15 (`step_flight8_*`, `step_terrace_h12_*`) |
| Ramps | 1.20 over 3 cells, about 16% (`path_ramp_cobble_a`); 2.40 along 4 cells on a cliff (`cliff_rock_h24_ramp_a`) |
| Edges | `edge_retain_h12_*`, `edge_rock_h12_*`, `cliff_*_h12/h24/h36_*`, a waterfall sheet per 1.20 |
| Buildings | `plinth_found_h12/h24/h36_*`, `townwall_footing_h12/h24/h36_*`, the town wall's climbing spans |
| The hero | 2.4: two levels |
| A house | three levels (3.60) is a ground storey (3.30), the jetty (0.20) and a 0.10 sill, so a house on the low side can be entered upstairs from a street on the high side (`stair_bridge_*`) |

The alternatives don't fit: 0.60 is 17 px on screen (a kerb, not a level), 1.65 (half a storey) makes 11 risers and matches no piece, and 3.30 (a storey) is too coarse for terraces.

At the game camera (32°, 34 px per unit):

| Drop | Levels | Face on screen | Ground hidden behind it from above |
|---|---|---|---|
| 1.20 | 1 | 35 px | 1.9 |
| 2.40 | 2 | 69 px | 3.8 |
| 3.60 | 3 | 104 px | 5.8 |
| 4.80 | 4 | 138 px | 7.7 |

Four levels fit in one view. Beyond about six, the lower streets are buried from two of the four yaws.

The wild land around a town can stay a sculpted heightfield (world-studio's natural ground), held flat at the grid's levels where the two meet.

## What draws a drop

A drop needs a face, a crest, and corners where it turns. With a piece for each, a small scene needs dozens: a 3.60 bluff with a stair notch, a house dug into it and a house on its brink took 73 edge, stair and parapet pieces. Most were `edge_retain_h12_*` stacked three high, on corners that no one will build a piece for.

So the renderer draws plain masonry from the grid (`rig/src/levels.ts`): a rubble face at the kit retaining wall's scale, a dressed course under every level line (so a drop shows how many levels it is), and a coping 0.32 wide on the crest (so it reads from behind). It covers any height and any corner, the walls of pits and stair notches, and the foundation under a house on a brink. The same bluff takes 13 pieces: the stairs and parapets.

What the renderer doesn't draw, and why:

- **Rock and earth.** Drawn on a flat face they read as a striped band: no silhouette, no overhang, no crest swinging in and out. The cliff, slope and scree pieces are worth what they cost.
- **Stairs, ramps, arches, falls, quays.** People walk on them, or they carry detail.
- **Where a cliff stops.** A cliff ends against masonry at a dressed pier (`cliff_*_wall_end_a`), or gives way to a slope (`cliff_*_h12_slope_end_a`), so a natural edge and a built one can share a line.
- **Foundations with openings.** A cellar window, an undercroft door, a cart arch: `plinth_found_*`.

## Reading levels at the game camera

- **Looking uphill**, every drop faces the camera and reads, even 1.20.
- **From the side**, a drop is edge-on. It reads from its ends, from the sun's shadow (at two of the four yaws) and from what stands on it.
- **Looking downhill**, a drop is invisible except for its crest. A coping is the least a brink can have. Over 1.20, a brink that people walk beside gets a parapet, a fence or a hedge. From behind, a town on a bluff hides the drop and the bank under it entirely.
- **Height haze.** The post pass moves each pixel a little toward a haze colour for every level it is below the scene's top level, in dithered half-level steps, after quantising (`pixel.ts`). Lower ground sits back. It is the only aid that helps when looking downhill, at about 0.025 per level; much more reads as fog. Tinting lower ground before quantising was tried and dropped: it pushes setts and stones across ramp steps, and they speckle.
- **Outlines on crests.** These are free: pieces have their own, and the rig's masonry outlines against the ground behind it.
- **Hidden ground.** A drop of height h hides 1.6 h of ground behind it, plus 1.6 × the height of whatever stands on the brink. Nothing that must be reached goes there unless it can be reached another way. This is the lane rule from [camera and visibility](camera-and-visibility.md), with heights.

## Buildings

- **On one level** is the default.
- **On a brink**, the front stands on the edge line, and the drop under it is its foundation: the grid's masonry, or `plinth_found_*` where it has openings. `onGround()` (`families/houses/slopes.ts`) lays the pieces; a drop of more than 3.60 under a house is an error.
- **Built into a terrace**: a house on the low level with its back to the wall. A one-storey eave (3.54) stands over a 2.40 wall. A two-storey house under a 3.60 bluff reaches the street with its upper floor.
- **Straddling a step**: level edges fall on the 2.5 grid, the middle of a house bay, so a bay over a step stands on two half foundations.
