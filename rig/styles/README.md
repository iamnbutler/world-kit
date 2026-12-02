# Render-style explorations

The kit's scenes drawn without the pixel pass, in five styles, for comparing directions. Exploration only: the rig's
pixel pass stays the default, and a style is only drawn when the rig is opened with `?style=<name>`.

| Style | How |
|---|---|
| `diorama` | Full resolution, soft PCF shadows, SSAO, AgX tone map, light grade |
| `tiltshift` | The diorama with a low camera-relative key light, saturation, bloom and depth of field along the ground |
| `toon` | The rig's banded lighting in two steps, a lavender sky for coloured shade, antialiased ink lines from depth, id and creases |
| `painterly` | The diorama's light, a generalised Kuwahara filter, pigment edges, paper grain |
| `cycles` | The scene exported as a GLB (the ground and water baked to an albedo image) and path-traced in Blender Cycles |

```sh
make serve                                   # then /?scene=recipe:castle&style=toon (any scene, any style)
bun rig/styles/capture.ts renders/styles --glb    # every shot (shots.ts) in every rig style, and the GLBs for Cycles
blender -b --factory-startup -P rig/styles/cycles.py -- renders/styles/glb castle renders/styles 128
bun rig/styles/page.ts renders/styles        # the comparison page: renders/styles/index.html
```

`cycles.py` writes `<scene>-<view>-cycles-raw.png` with a transparent background; composite it on the page's backdrop
(`#e6e3d6` to `#c9c6b4`, top to bottom) as `<scene>-<view>-cycles.png`, e.g. with ImageMagick:
`convert -size 1600x1000 gradient:'#e6e3d6'-'#c9c6b4' raw.png -composite out.png`.

| File | What |
|---|---|
| `styles.ts` | The styles: each one's light and grade, and the post passes (resolve, AO, comp, DOF, Kuwahara, paper); the ground smoothing; the GLB and ground-bake export |
| `shots.ts` | The scenes and cameras every style is captured at |
| `capture.ts` | Drives the rig headless through every shot and style |
| `cycles.py` | The Cycles render of an exported scene at the same cameras |
| `page.ts`, `notes.ts` | The comparison page and its words on each style |
