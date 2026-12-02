# creatures

Dawnmere's foes and beasts that aren't people: hounds, boars, slimes, wisps, and as the roster grows mushrooms, the
wraith's minions, the undead and the bosses. Each piece is **skinned**: one GLB holding an armature, a mesh skinned to
it, and its clips as glTF animations. Humanoid foes (bandits, archers, shamans, skeleton soldiers) come from the
figures family's humanoid skeleton, body and gear, not from here.

The design source is new-game: `shared/src/data` (`creatures.ts`, `bestiary/`, `bosses/`, `minions.ts`) for the roster
and the foe ids, and `tools/art` (`bestiary/*.mjs`, `creatures2.mjs`, `boar.mjs`, `minions.mjs`, the boss files) for
the looks, sizes against the hero and the clip beats. Nothing is imported or traced: every part is placed by hand.

```sh
make build FAMILY=creatures                                   # build, index, check
blender -b -P families/creatures/sheet.py -- renders/c.png all              # a review sheet at the game camera (34 px/unit)
blender -b -P families/creatures/sheet.py -- renders/far.png --px 7.5 all   # the far zoom: the hero is 18 px
```

## The frame

- Feet (or the underside) on the ground at the origin, **facing +Z in glTF** (−Y in Blender), as in the figures
  family: one rule for every skinned piece.
- The armature node is named `rig` in every GLB (as in figures), so a game's animation track paths match.
- Sizes are against the hero, 2.4 tall. A bramble hound stands 1.96 to its ears, a thornback boar 2.36 at the hump, a
  bog slime 1.2, the Bog King 5.25 with its crown.

## Skeletons

Pieces of one `skeleton` share its bone names, so a game can treat them alike (and later share clips):

| `skeleton` | Bones | Pieces |
|---|---|---|
| `quad` | `root`, `body` (the torso's pivot), `chest`, `hips`, `neck`, `head`, `jaw`, `tail`, `tail2`, `leg_{fl,fr,rl,rr}_{up,lo}` | hounds, boars |
| `blob` | `root`, `body` (at the ground; scale it to squash), `mid`, `top`; the gel's weights blend up them | slimes |
| `wisp` | `root`, `core` (hovers at `hover`), `flame_b`, `flame_l`, `flame_r`, `sparks` | the cinder wisp |

Parts are skinned rigidly to one bone (a hound is a puppet of hulls, which reads at the camera and keeps the mesh low),
except soft bodies, whose weights are a function of height.

## Clips

The names are the figures family's (rig48's), so the game asks every character the same way:

| Clip | | Pieces |
|---|---|---|
| `idle` | loop | all |
| `fidget` | once | all: a sniff, a paw and snort, a shiver |
| `walk`, `run` | loop, with `speed` | all; play at `actual speed / speed` |
| `attack` | once, `beats.impact` | all |
| `cast`, `channel`, `release` | once, loop, once (`beats.release`) | casters: slimes, wisps; beasts have `cast` alone (a roar or rear-up: Shield Wall, a war cry) |
| `hurt` | once | all |
| `dead`, `corpse` | once; loop (dead's last pose, held) | all (a wisp's corpse is a cinder at the ground, and it carries `corpse: false`: the game leaves nothing) |
| `spawn` | once | slimes (up from a puddle) |
| `split` | once | the brood slime and the Bog King (they burst; the game spawns the small ones) |
| `slam`, `submerge`, `submerged`, `rise` | | the Bog King's Royal Slam and sinking phase |

Clip metadata in kit.json: `clips: {name: {dur, loop, beats?: {impact | release: seconds}, speed?}}`. Clips are in
place: no root motion. The game turns and moves the piece.

## Metadata

`slot: creature`, `skeleton`, `size` [longest footprint side, height], `footprint` [x, z], `height`, `radius` (a body
radius for spacing), `facing`, `bones`, `clips`, `foes` (the new-game creature ids this piece draws), and where it
applies `rank: boss`, `hover`, `corpse: false`, `note`. `layer: whole`.

## Materials

One material per ramp (plus `glow` for eyes, embers and cores). Each ramp's material samples a five-texel strip in the
ramp's own colours, `textures/creatures/steps_<ramp>.png`, as `<ramp>.8NN`; a part's UVs sit on one texel, so the step
is its value block (a pale belly, dark legs) and the pixel pass keeps it on its ramp. Most creatures are two ramps and
glow; bosses take a third for a crown or a sword.

## The roster

| Piece | Foes | Notes |
|---|---|---|
| `hound_bramble_a` | bramblehound | lean hound with a raked thorn ridge, flame eyes |
| `hound_brindle_a` | old-brindle | the pack alpha: grizzled grey, scarred, a bigger body radius |
| `boar_thornback_a` | thornback | hump, thorn ridge, tusks hooking up past the snout |
| `boar_gorebrow_a` | old-gorebrow | 1.2×, grizzled mane, scars |
| `boar_tusker_a` | old-tusker | 1.3×, heavier tusks, scars (the island boss) |
| `slime_bog_a` | bog-slime | |
| `slime_ling_a` | slimeling, shore-slimeling | |
| `slime_ember_a` | ember-slime | glowing crown of coals and vents |
| `slime_frost_a` | frost-slime | crest of ice spikes |
| `slime_pearl_a` | pearl-slime | teardrop peak, a pearl at the front; not angry (a healer) |
| `slime_brood_a` | brood-slime | lumpy, slimelings showing at its surface |
| `slime_blight_a` | blight-slime | toxic heart, drips down its flanks |
| `slime_bogking_a` | king-slime | 2 H, gold crown, heavy brow, a swallowed sword and skull |
| `wisp_cinder_a` | cinder-wisp | a glowing core under three flame tongues |
