# Documentation

## Rules

- [`CONVENTIONS.md`](../CONVENTIONS.md): every size, origin, hole, naming rule, material, the quiet budget, colourways, joins, decoration points, metadata, motion and versioning. The binding reference.

## Design

Why the kit looks the way it does, and how to judge it.

- [Rationale](design/rationale.md): why our own kit, few parts combined, drawn pixel surfaces, the value plan.
- [Style guide](design/style-guide.md): value and contrast rules, shape, and how to judge a piece.
- [Camera and visibility](design/camera-and-visibility.md): what the 32° camera sees, and the rules for houses, roofs and towns that follow.
- [Slices](design/slices.md): why spanning pieces are built as ends and a tiling middle.
- [Trees](design/trees.md): how trees should read at the kit camera.
- [Levels](design/levels.md): why a map's levels are 1.20 apart on the cell grid, what reads at the game camera, and what the renderer draws instead of pieces.

## Guides

- [Adding or changing a piece](guides/adding-a-piece.md): from an idea to a committed GLB.
- [The families](guides/families.md): what each family holds, its sizes, metadata and ramps.
- Each family's placing notes: [lines](../families/lines/README.md), [ground](../families/ground/README.md), [props](../families/props/README.md), [attachments](../families/attachments/README.md), [landmarks](../families/landmarks/README.md).

## Prompts

- [New piece](prompts/new-piece.md): a self-contained prompt for an AI coding assistant adding a piece in the house style.

## Tools

- [Recipes](../recipes/README.md): common compositions (a house, a shop front, a terrace, a market, a bridge, a town gate…), each a scene that shows how the pieces go together. Most are internal demos; the gallery lists only the ones in `recipes/gallery.ts`.
- [The rig](../rig/README.md): the preview renderer, and how a scene asks for a piece.
