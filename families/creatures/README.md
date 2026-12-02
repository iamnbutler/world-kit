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
blender -b -P tools/creatures/undead_sheet.py -- renders/undead.png          # the humanoid undead and bog folk, posed, items on
blender -b -P tools/creatures/lineup.py -- renders/lineup.png 34 1           # the whole roster idling beside the hero (7.5 3: far)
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
| `stalk` | `root`, `stem`, `stem2` (soft), `cap`, `foot_l`, `foot_r` (+ `shelf1..3`, `sprout1..3`) | mushrooms |
| `brute` | `root`, `hips`, `torso`, `head`, `jaw`, `arm_{l,r}_{up,lo}`, `leg_{l,r}` | the thrall, the colossus |
| `crawler` | `root`, `body`, `head`, `leg_{l,r}{1..n}_{up,lo}` (`legs`: n) | the spitter, the mite, the crawling skull |
| `giant` | `root`, `hips`, `chest`, `head`, `jaw`, `arm_{l,r}_{up,lo}` (+ `leg_{l,r}`) | Kelvast, Haldrask, Old Rime |
| `bird` | `root`, `body`, `neck`, `head`, `beak`, `tail`, `wing_{l,r}`, `wing_{l,r}2`, `leg_{l,r}` | the squall-gull, the Ungrounded |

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
| `slam`, `submerge`, `submerged`, `rise` | | the Bog King (Royal Slam, sinking); the Gillmother's Cap Slam; Kelvast's sink |
| `roar` | once, `beats.release` | giants (Bellow, Brinesong), the Ungrounded (Gale Call) |
| `stomp`, `fling`, `lash` | once | Haldrask (Cave In), Old Rime (Frozen Blows), the Ungrounded (Tail Lash) |
| `takeoff`, `fly`, `fly_cast`, `land` | once, loop, once, once | the Ungrounded's aloft phase |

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
| `slime_spumeling_a` | spumeling | foam lobes curling forward like a breaking wave |
| `mushroom_puffcap_a`, `_sporeling_a` | puffcap; sporeling, glade-sporeling | ember cap, bone spots |
| `mushroom_rotcap_a`, `_glowcap_a`, `_shelfcap_a` | rotcap, glowcap, shelfcap | warted dark cap; moss cap with bright spots; three bracket shelves |
| `mushroom_sporemother_a` | sporemother | elite: stone cap with gold spots over gills, bark stem |
| `mushroom_gillmother_a` | gillmother | boss, 2 H: lichen, glowing spots, three sproutlings on the cap |
| `minion_thrall_a`, `_colossus_a` | grave-thrall, grave-colossus | hunched peat with bolted bone plates and the master's half-mask; the colossus 1.65× with ribs |
| `minion_spitter_a`, `_mite_a` | grave-spitter, grave-mite | a crawler with a bone maw; a stitched bone shell |
| `undead_skull_crawler_a` | crawling-skull | a skull on three finger-bone legs a side |
| `boss_kelvast_a` | kelvast | wreck-barrel hull, stone shoulders and fists, kelp, a caged lantern-eye; stands waist-deep (origin at the waterline) |
| `boss_haldrask_a` | haldrask | stacked boulders, moss caps, a glowing chest crack |
| `boss_rime_a` | old-rime | a hooded snow giant on a drift, icicle beard, ice claws |
| `bird_squallgull_a` | squall-gull | grey storm gull; flies to close |
| `boss_ungrounded_a` | ungrounded | storm-bird, blue with a bright crest; take-off, flight and landing |

## The humanoid undead

The bestiary's skeletons and the Last Keeper are humanoids, so they are built on the figures family's `humanoid`
skeleton (docs/figures.md) by `undead.py`: a bone body (skull, jaw, spine, rib hoops, two-segment limbs; thin, grey,
flame eyes) plus gear from figures' garment kits (`helm`, `cowl`, `robe`, `trunk`, `pauldrons`, `panel`), written by
figures' exact glTF writer. They are `slot: figure` pieces: the game plays `figure_anims_humanoid` on them, then
`undead_anims` (their own `dead`, a collapse into a bone pile, `corpse`, and `spawn`, the reassembly; `rise` after the
Marrowlord's collapse is `spawn` too), and hangs their `items` on the sockets. The grave knight (1.15×) and the
Marrowlord (2.1×) are built big and carry `motion_scale`: play the libraries' root and hips moves that many times over.

| Piece | Foes | Items | Notes |
|---|---|---|---|
| `undead_rattlebones_a` | rattlebones | `undead_item_rustblade_a` | a loin rag; reassembles once |
| `undead_bonearcher_a` | bone-archer | `figure_item_warden_bow` | a grey hood |
| `undead_shieldbearer_a` | shieldbearer | rust blade, `undead_item_roundshield_a` | a helm with a nasal |
| `undead_bonecaller_a` | bonecaller | `undead_item_skullstaff_a` | dark hood and robe, moss eyes; the staff's skull eyes are its tell |
| `undead_graveknight_a` | grave-knight | `undead_item_greatsword_a` | elite, 1.15×: breastplate, pauldrons, a horned helm |
| `undead_marrowlord_a` | marrowlord | `undead_item_femur_a` | boss, 2.1×: bone crown, five ribs, an ember heart, rib pauldrons, a tattered cloak |
| `undead_lastkeeper_a` | last-keeper | `undead_item_lamp_a` | boss: the bonecaller's robe and hood with a lit lamp |

Items are in their socket's frame like figures' (`slot: figure_item`, `socket`, `family`, `points.release`).
`tools/creatures/undead_sheet.py` renders them posed through both libraries with their items on.

## The bog folk

Living humanoid foes are figures too: `undead.py` dresses a hero look's body and garments in the bog's colours.

| Piece | Foes | Items | Notes |
|---|---|---|---|
| `bogfolk_archer_a` | bog-archer | `figure_item_warden_bow` | the warden's body: moss skin, a grey hood with a wide brim, a grey jerkin; plays `figure_anims_warden` |
| `bogfolk_shaman_a` | mire-shaman | `undead_item_skullstaff_a` | the invoker's body in a moss robe, an antlered skull mask with flame eyes, bone beads; plays `figure_anims_invoker` |

## The Ebbkeeper's spirits

The fifteen spirits are one calm hooded ancestor over a water body pouring into its binding pool, on the `spirit`
skeleton (`root`, `pool`, `body`, `chest`, `head`, `arm_l`, `arm_r`). The side shows by shape and value: Currents (they
help) a mid hood over a light body, the water held up; Depths (they hinder or strike) a deep hood over dark water, a
wider pool, the water reaching down. Clips: `idle`, `fidget`, `spawn` (rises out of the pool), `unsettled` (loop),
`attack`, `cast`/`channel`/`release`, `hurt`, `dead` (sinks back; nothing is left). `rooted`, `corpse: false`.

| Piece | Foes | Colourways |
|---|---|---|
| `spirit_currents_a` | quickwater, swiftwater, hastewater, turning-tide, mist, wellspring, still-water | `tide`, `mist` |
| `spirit_depths_a` | lash-spirit, torrent-spirit, dragwater, murk, cold-water, brackwater | `deep`, `murk`, `brackwater` |
| `spirit_maelstrom_a` | maelstrom | the elite: 1.2×, a vortex round it, a gold accent |
