// The comparison page's words on each style (rig/styles/page.ts), in column order.
export type Note = { key: string; title: string; verdict: string; what: string; cost: string; suits: string; not: string };

export const NOTES: Note[] = [
  {
    key: 'pixel', title: 'Pixel pass (today)', verdict: 'the baseline',
    what: 'The rig as it is: the scene at art resolution (here 800 × 500, shown 2×), banded light, every colour quantised onto its material\'s five-step palette ramp, selective outlines and inner lines, the camera snapped to the art-pixel grid.',
    cost: 'The cheapest of all in fill: one geometry pass into a quarter-size MRT target and one full-screen pass. Its real cost is in the rules it imposes: stepped yaw, pixel-snapped camera and motion, drawings sized to one texel per art pixel.',
    suits: 'A cohesive, deliberately retro look where everything, including the procedural ground and water, was designed for it.',
    not: 'Zooming in or out (the pixel size is fixed to the world), smooth camera motion, and anyone who wants the 3D to read as 3D.',
  },
  {
    key: 'diorama', title: 'Smooth diorama', verdict: 'the safe modern indie look',
    what: 'The rig\'s own materials, unbanded, at full resolution: soft PCF sun shadows, a sky/ground hemisphere fill, screen-space AO in the creases, AgX tone mapping and a light grade. Drawn textures filtered smoothly (linear with mipmaps); the procedural ground has its material edges smoothed and its single-texel flecks removed.',
    cost: 'Ordinary real-time cost: one forward pass with shadows, a half-resolution SSAO and blur, a tone-map pass; roughly 2–4 ms at 1080p on a mid-range GPU. Antialiasing here is 2× supersampling for stills; in a game, MSAA or TAA. The rig already writes the normals and ids the AO needs (one MRT pass).',
    suits: 'Free cameras, zoom, rotation at any angle; a broad audience; scales to big towns. The kit\'s geometry and palette carry it well.',
    not: 'Hand-made charm: it is the look many low-poly games share. The 32 px drawings are soft at full resolution, and the ground (designed for the pixel pass) is the weakest surface.',
  },
  {
    key: 'tiltshift', title: 'Tilt-shift miniature', verdict: 'the most distinctive of the cheap ones',
    what: 'The diorama, with a lower warmer sun, more saturation, a vignette, a little bloom and depth of field whose plane of focus lies along the ground (as a tilted lens\'s does), so a band across the view is sharp from roots to roof ridges and the near and far ground melts away.',
    cost: 'The diorama plus one depth-of-field gather (96 taps here; a half-resolution bokeh in a game, about 1–2 ms) and a cheap bloom. The fixed high camera makes it stable: the focus band follows the camera\'s focus point.',
    suits: 'A toy-town, model-railway feel: builders, management and cosy games, a photo mode, trailers. It makes the kit look like a physical miniature.',
    not: 'Play that needs the edges of the screen (units, threats, UI targets) readable; close views, where the blur hides what you came to look at. It wants a wide shot.',
  },
  {
    key: 'toon', title: 'Toon / cel', verdict: 'closest to the kit\'s design intent',
    what: 'Two light bands (the rig\'s own banded lighting with coarser steps), a cool lavender sky so the shade side shifts hue rather than going grey, and ink lines from depth, outline-id and crease edges found at the supersampled size, so the lines are clean and antialiased.',
    cost: 'Nearly free on top of today\'s rig: the banding is already in every material and the MRT pass already writes depth, normals and outline ids; the ink is one full-screen pass (well under 1 ms). It keeps the pixel pass\'s machinery without its resolution.',
    suits: 'Strong silhouettes and readability at any zoom, a hand-drawn feel that matches the palette ramps, and a clean path from the pixel pass (same data, same rules for outlines).',
    not: 'Dense foliage: every leaf clump gets a line, which gets busy. The flat ground gets no lines at all, so it needs its own drawn detail.',
  },
  {
    key: 'painterly', title: 'Painterly', verdict: 'beautiful stills, costly and unstable in motion',
    what: 'The diorama\'s light, then a generalised Kuwahara filter (eight sectors, radius 12 px) that flattens colour into brush-like patches while keeping edges, a slight wobble, pigment pooling at colour edges, and paper grain and granulation.',
    cost: 'Heavy: the Kuwahara here is 625 taps per pixel (tens of ms on a mid GPU at 1080p). A game would run an anisotropic Kuwahara at half resolution (about 3–5 ms) and still fight shimmer as the camera moves: the strokes re-form every frame. Best baked: key art, menus, loading screens, or still backdrops.',
    suits: 'Storybook stills, slow or turn-based games with a mostly still camera, marketing art.',
    not: 'Small detail (figures, signs, flowers dissolve into the strokes), motion, and the kit\'s crisp drawings, which it deliberately erases.',
  },
  {
    key: 'cycles', title: 'Cycles reference', verdict: 'the reference, and a bake target',
    what: 'The same scene exported from the rig as a GLB (vertex colours and drawings intact; the ground and water baked to an albedo image) and path-traced in Blender Cycles: real bounce light, soft sun and sky shadows, AgX, 128 samples and the denoiser. Drawings kept crisp (closest filtering).',
    cost: 'Offline: about 2 minutes a frame on four CPU cores of the workbox. Not a real-time style; in a game it can only arrive as a bake: lightmaps or AO baked into vertex colours or textures for static pieces, or pre-rendered backdrops for a fixed camera (8 yaws × each zoom).',
    suits: 'Telling us what the light should look like: where the real-time styles\' AO and fill fall short. Key art. A target for baked lighting.',
    not: 'Anything that moves, changes time of day or is generated at run time, unless the bake is redone.',
  },
];

export const TITLE = 'world-kit without the pixel pass: five render styles';
export const INTRO = `<p>The same kit pieces, recipes and cameras, drawn five ways besides the current pixel pass. Rows are three recipe scenes (a village green, a castle yard, a river gorge with a mill), each at the game's own camera (orthographic, 32° above the horizon, the game's zoom) and at a closer view. Columns are the styles; the pixel pass is the first column, as the game shows it today. Every image is 1600 × 1000 and frames exactly the same view; click one to open it full size.</p>
<p>Nothing changes how the kit or the game renders by default: the styles are an opt-in <code>?style=</code> on the rig, in <code>rig/styles/</code>, on the <code>render-styles</code> branch. The toon range is on <a href="toon.html">its own page</a>.</p>`;
export const RANK = `<h2>Ranking: which directions are worth pursuing</h2><ol>
<li><b>Toon / cel.</b> The best value. It is almost entirely machinery the rig already has (banded light in every material, depth, normals and outline ids from the one MRT pass), so it costs well under a millisecond more than today. It keeps the kit's hand-drawn, palette-led character and the pixel pass's outline rules, but works at any zoom and any yaw. The castle and the river gorge are the strongest images on the page. To do: thin the lines inside foliage, and give the flat ground drawn detail of its own.</li>
<li><b>Tilt-shift miniature.</b> The most charming on wide shots: it makes the kit look like a physical model. Cheap (the diorama plus a depth-of-field pass). But blurred screen edges hurt play, and it is weak up close, so it fits best as a zoomed-out view, a photo mode or trailer look, or worn lightly over the diorama.</li>
<li><b>Smooth diorama.</b> The safe choice, and the base the tilt-shift and painterly passes sit on, so it is worth having regardless. On its own it is the generic low-poly look; the ground, designed for the pixel pass, is its weakest surface.</li>
<li><b>Cycles.</b> Not a game style but the reference: it shows what bounce light does for the kit (warm fill off the ground, soft contact shadows under every piece) that the real-time styles only approximate. Worth keeping as a bake path (lightmaps or AO in vertex colours for static scenes) and for key art.</li>
<li><b>Painterly.</b> Lovely stills, the wrong trade for a game: the heaviest pass by far, it shimmers in motion, and it erases the drawings and small detail the kit is built on. Use it for menus, loading screens and marketing.</li>
</ol>
<p>The pixel pass stays a strong, coherent look: it is the only one where the ground and water were designed for the style. Every other column shows the cost of that: the procedural ground and water read as pixel art at full resolution and needed smoothing here.</p>`;

// The toon range: the same toon machinery with the light and grade taken darker and moodier in five directions.
// Every variant costs the same as the first toon (only light colours, band levels and the grade differ).
export const TOON = {
  TITLE: 'world-kit toon: the range, from bright to moody',
  INTRO: `<p>The toon style, drawn six ways. The first column is the toon from the <a href="index.html">style comparison</a>. The other five keep its machinery (two flat light bands, coloured shade, ink lines) and change only the light and the grade: exposure, how dark the shade band sits, the sun's colour and angle, the sky colour that tints the shade, saturation and a vignette. All six cost the same to run, so any of them, or a blend of two, is a tuning choice rather than new work.</p>
<p>Same scenes and cameras as before. Click an image to open it at full size.</p>`,
  NOTES: [
    { key: 'toon', title: 'Toon (first pass)', verdict: 'bright, for reference',
      what: 'The first toon: exposure 1.6 through a filmic curve, lit band at full, a pale lavender sky. Bright because the exposure was pushed to make the dark palette greens read; whites clip.',
      cost: 'Under 1 ms above today\'s rig: banding is already in every material, and the ink is one full-screen pass over the depth, normal and id targets the rig already writes.',
      suits: 'A cheerful, high-key look.', not: 'Mood; whites and pale stone lose their detail.' },
    { key: 'toon-calm', title: 'Calm', verdict: 'the same look, toned down',
      what: 'The first toon with the exposure down (1.6 to 1.18), the shade band deeper (0.62 to 0.5 of full light), saturation back to nearly neutral, a warm cream backdrop and a faint vignette. Nothing clips, and the shade does more of the modelling.',
      cost: 'Same as the toon.', suits: 'The default for most of the game: bright enough to read everywhere, no longer glaring.', not: 'Strong atmosphere; it is the neutral one.' },
    { key: 'toon-overcast', title: 'Overcast', verdict: 'quiet and grey',
      what: 'A weak cool sun and a strong grey-blue sky, so the light bands sit close together and the shadows are faint; colour pulled down to 0.78 of its saturation, the blacks lifted slightly, a little cool.',
      cost: 'Same as the toon.', suits: 'A melancholy, northern feel; rain or a grey coast; a calm between more dramatic moments.', not: 'Readability of form: with the bands so close, shapes flatten, and the ink lines carry the image.' },
    { key: 'toon-golden', title: 'Golden hour', verdict: 'the warmest and most dramatic',
      what: 'A low amber sun from the camera\'s front left (it turns with the camera, so every yaw is lit the same way), long shadows in a dusty violet, the shade band at 0.42 so light and shadow are far apart, and a warm vignette.',
      cost: 'Same as the toon. The camera-relative sun means the shadow map is redrawn when the camera turns (it already is at each yaw step).', suits: 'Late afternoon, nostalgia, a hub town, key art.', not: 'All day: the long shadows cover much of the ground and colour shifts strongly (paths go orange, grass olive).' },
    { key: 'toon-dusk', title: 'Dusk', verdict: 'blue hour',
      what: 'The sun only a rose rim from behind left, a deep blue sky doing most of the light, the ink a deep navy rather than brown, and a heavy vignette. Lantern flames and glowing pieces stay bright against it.',
      cost: 'Same as the toon. With the recipes\' lamps lit (a real dusk scene with point lights), it costs what the rig\'s dusk already costs.', suits: 'Evening, quiet tension, a time-of-day cycle\'s end; anything with lanterns and lit windows.', not: 'Bright colours: reds and greens go dark, and the stone turns blue.' },
    { key: 'toon-grim', title: 'Grim', verdict: 'the darkest that still reads',
      what: 'Earthy and desaturated (0.62), more contrast, a pale hard sun, a grey-green sky, the shade band at 0.45, heavier and darker ink, and a closing vignette on a dark backdrop.',
      cost: 'Same as the toon.', suits: 'A harsher world: war, plague, a ruined region; it suits the castle and the stone best.', not: 'The village and fields, which lose their warmth; long play, which it makes heavy going.' },
  ],
  RANK: `<h2>Reading the range</h2><ul>
<li><b>Too bright, and the fix.</b> The first toon is bright because its exposure was pushed (1.6) to lift the palette's dark greens, which also clipped the whites. <b>Calm</b> is the direct fix: the same look with less exposure and a deeper shade band. That is the one I would make the default.</li>
<li><b>Mood is a handful of numbers.</b> Overcast, golden hour, dusk and grim are the same shader with different light colours, sun angle, band depth and grade, so they can be times of day or regions of the world, blended over time, at no extra cost.</li>
<li><b>Darker needs the shade band, not just exposure.</b> Lowering only the exposure makes everything muddy; dropping the shade band (from 0.62 to between 0.42 and 0.5) while keeping the lit band near full keeps the form readable, and is what makes golden hour and grim work.</li>
<li><b>Watch the palette's darks.</b> The kit's grass and pine ramps are already dark, so grim and dusk sit near the bottom of them. If a dark look is the direction, a lighter step or two on the grass ramp would give it more room.</li>
</ul>`,
};
