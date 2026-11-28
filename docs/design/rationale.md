# Why the kit looks the way it does

world-kit is made for a top-down pixel-art game whose renderer draws 3D models live at low resolution and passes each frame through a pixel filter. This page says why the kit exists and the ideas every piece follows. The numbers are in [`CONVENTIONS.md`](../../CONVENTIONS.md); how to judge a piece is in the [style guide](style-guide.md).

## Why our own kit

Bought and free kits didn't work under this renderer:
- **They look generic.** A town built from a stock kit looks like every other town built from it.
- **Photo and painted textures turn to noise.** At 34 screen pixels per unit, a photographic stone wall becomes speckle, and normal maps add more of it.
- **Several kits never look like one game.** Each has its own scale, texel density and palette, and mixing them shows.

So the kit is drawn for this one camera and this one pixel pass, with one palette and one texel density across every piece.

## Few parts, combined

Variety comes from multiplying a few parts, not from modelling many whole buildings:
- **A wall bay is three things:** a timber frame, an infill (for example rubble below, plaster above), and a hole of a standard size.
- **Openings are separate inserts** that fit those holes: doors, windows, shutters.
- **frames × infills × holes × inserts** gives the variety, so each part must work with every other part in its slot.

The same idea carries to every family. Lines are spans, posts, corners and ends. Spanning pieces are slices: two ends and a middle that tiles ([slices](slices.md)). Props come in states (closed, open, full, empty, lying, broken) so clusters don't repeat a shape.

## Drawn pixel surfaces

Textures are drawn as pixel art, texel by texel, never painted or photographed:
- **32 texels per unit,** sampled with nearest filtering and no mipmaps, so one texel lands close to one screen pixel at 34 px per unit. It can't be exact on every face, because the angled camera squashes walls and ground by different amounts; features that must survive the squash are 2 texels tall or run horizontally.
- **One five-step ramp per material.** The renderer quantises each material onto its own ramp, so a drawing holds values (step 0 dark to 4 light), not final colours. Each material is named after its ramp, which is also why a colourway can re-ink a piece onto another ramp and keep every detail.

## The value plan

- **Roof tops are the lightest building faces, wall fronts the darkest.**
- **Ground is calm.** Large surfaces (roofs, walls, roads, grass) keep to one main value with small accents.
- **Detail belongs at building edges and openings,** and on doors, shutters, signs and props. That is where contrast and saturation are spent.

The measured form of this is the quiet budget in CONVENTIONS and the value rules in the [style guide](style-guide.md).

## Detail is geometry or drawn texels, never noise

- A stone wall is a few drawn stones with dark gaps, not a speckle.
- A roof is drawn tile courses with a lit rim at the eave and visible edge thickness.
- Anything thinner than about 0.06 is lost at this camera, so small detail is either thick enough to be geometry or it is drawn into the surface.

## Depth on the face

What stops a house front looking flat is relief, not texture:
- timber stands 0.14 proud of the infill (heavy members 0.20);
- openings are recessed;
- a plinth runs along the base, 0.48 tall;
- the jetty carries the upper storey 0.45 out, and the eaves throw a dark band under the roof.

## Seen from every side

The camera is orthographic, 32° above the horizon, at 34 px per unit, and it turns in 45° steps. Every piece is seen from all sides, so backs and tops are modelled and finished like fronts.

## Judged after the pixel pass

Blender's viewport is not the judge, and an export succeeding is not done. A piece is judged after the pixel pass at the game camera, from every 45° yaw, by day and then at dusk ([style guide](style-guide.md), "Judging a piece"). `make preview` opens it that way.
