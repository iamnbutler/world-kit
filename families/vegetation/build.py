"""Family: vegetation. Trees, bushes, grass tufts, flowers, rocks and heaps, each scripted here from
hand-placed parts and convex hulls (the props family's `parts`), on our ramps and drawings.

  python3 families/vegetation/draw.py
  blender -b -P families/vegetation/build.py     (or: make build FAMILY=vegetation)
"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'shared'))
sys.path.insert(0, os.path.join(HERE, '..', 'props'))
from kitlib import *
from parts import *
import bpy, bmesh
sys.path.insert(0, os.path.join(HERE, '..', '..', 'shared'))
from draw import RAMPS


MATS.update({   # vegetation drawings, numbered .5xx
    'grass.501': 'vegetation/leaves', 'grass.502': 'vegetation/leaves_light', 'pine.501': 'vegetation/needles', 'pine.502': 'vegetation/ivy',
    'wood.501': 'vegetation/bark', 'wood.502': 'vegetation/endgrain', 'stone.501': 'vegetation/rock', 'gold.501': 'vegetation/hay',
    'dirt.501': 'vegetation/burlap', 'dirt.502': 'vegetation/soil', 'red.501': 'vegetation/petals_red', 'bone.501': 'vegetation/petals_white',
    'blue.501': 'vegetation/petals_blue', 'autumn.502': 'vegetation/leaves_autumn', 'gold.504': 'vegetation/leaves_autumn_light', 'bone.502': 'vegetation/blossom_white',
    'red.502': 'vegetation/blossom_pink', 'gold.503': 'vegetation/grass_dry', 'bone.503': 'vegetation/snow', 'purple.501': 'vegetation/petals_purple', 'autumn.501': 'vegetation/fruit', 'pine.503': 'vegetation/moss',
    'pine.504': 'vegetation/gorse', 'gold.505': 'vegetation/gorse_flowers', 'purple.502': 'vegetation/heather',
    'stone.502': 'vegetation/rock_wet', 'pine.505': 'vegetation/seaweed', 'dirt.503': 'vegetation/wrack', 'bone.504': 'vegetation/barnacles',
    'grass.505': 'vegetation/lily', 'pine.506': 'vegetation/lily_dark',
    'blue.503': 'vegetation/larkspur', 'blue.502': 'vegetation/larkspur_pale', 'red.503': 'vegetation/thrift',
    'heath.501': 'vegetation/heather_heath',   # heather's quiet mat (rule 9), bloom flecks drawn in
    'sage.501': 'vegetation/moss', 'ochre.501': 'vegetation/gorse_flowers', 'grass.509': 'ground/verge_grass',   # lichen, quiet gorse flowers (rule 9), turf lips round the heath's rocks
    'rose.501': 'vegetation/thrift', 'ochre.502': 'vegetation/petals_white',   # quiet sea pinks and small yellow flowers (rule 9)
    'moss.501': 'vegetation/petals_blue',    # gorse drifts' flowers: petals_blue is only mottle(3), so on the moss ramp a step-3 olive mottle (no step-4 lights), quiet by default; bloom -> gold
    'woad.501': 'vegetation/petals_blue',    # woad: squill's quiet blue-violet (rule 9)
    'grass.506': 'vegetation/leaves', 'grass.507': 'vegetation/leaves_light',   # crown masses of trees built to the interim tree rules (docs/design/trees.md)
    'pine.507': 'vegetation/needles', 'grass.508': 'vegetation/leaves_light', 'dirt.504': 'vegetation/bark',   # the tall Scots pines' pads, lit tops, grey-brown lower trunk (and the heather drifts' old stems)
})
LEAF, LEAF_L, NEEDLE, IVY, BARK, END, ROCK, HAY, SACK = 'grass.501', 'grass.502', 'pine.501', 'pine.502', 'wood.501', 'wood.502', 'stone.501', 'gold.501', 'dirt.501'
META = {'pieces': {}}
P = lambda name, parts: make(name, parts, META)

# ---------------------------------------------------------------- (a) scripted
def rnd(seed):
    s = [seed]
    def r():
        s[0] = (s[0] * 1103515245 + 12345) & 0x7fffffff
        return s[0] / 0x7fffffff
    return r

DIRS = [(math.cos(t) * math.sqrt(1 - z * z), math.sin(t) * math.sqrt(1 - z * z), z)
        for k in range(18) for z, t in [(1 - 2 * (k + 0.5) / 18, k * 2.39996)]]   # 18 directions on a sphere (golden spiral)
def blob(mat, c, r, seed=1, sq=1.0, flat=None, sx=1.0):
    """An irregular convex lump: 18 directions, each radius jittered by +-18%. flat: clip at this z."""
    j = rnd(seed); pts = []
    for dx, dy, dz in DIRS:
        k = r * (0.82 + 0.36 * j())
        z = c[2] + dz * k * sq
        if flat is not None: z = max(z, flat)
        pts.append((c[0] + dx * k * sx, c[1] + dy * k, z))
    return hull(mat, pts)

def trunk(h, r0, r1, n=7, lean=(0, 0)):
    ps = [lathe(BARK, [(0.0, r0 * 1.45), (0.25, r0 * 1.05), (h, r1)], n, lean=lean)]
    return ps

def tree_broad():
    """Trunk with two limbs and a canopy of eleven lumps: big low ring, smaller crown."""
    ps = trunk(3.2, 0.24, 0.15)
    ps += [rod(BARK, (0.0, 2.2), (0.85, 3.3), 0.16, (-0.08, 0.08)), rod(BARK, (0.0, 2.6), (-0.75, 3.5), 0.14, (-0.07, 0.07)),
           rod(BARK, (0.0, 2.4), (0.6, 3.4), 0.13, (-0.065, 0.065), plane='y')]
    for i, (a, rr, z, r) in enumerate([(0, 1.05, 3.3, 0.95), (72, 1.1, 3.2, 0.9), (144, 1.0, 3.4, 1.0), (216, 1.1, 3.25, 0.9), (288, 1.0, 3.35, 0.95),
                                       (36, 0.6, 4.1, 0.9), (156, 0.6, 4.15, 0.85), (276, 0.6, 4.05, 0.9), (0, 0.0, 4.7, 0.8),
                                       (100, 0.9, 2.75, 0.6), (250, 0.9, 2.8, 0.55)]):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        ps.append(blob(LEAF if z < 4.0 else LEAF_L, (rr * ca, rr * sa, z), r, seed=i + 3, sq=0.8))
    return ps

def tree_pine():
    """A straight trunk under six tiers of drooping boughs, each tier an 9-sided cone turned a
    half step from the one below, so the edge reads ragged from every side."""
    ps = trunk(5.8, 0.18, 0.08, 6)
    for k, (z0, R, h) in enumerate([(0.9, 1.55, 1.5), (1.7, 1.35, 1.4), (2.5, 1.15, 1.3), (3.3, 0.95, 1.2), (4.1, 0.72, 1.1), (4.85, 0.48, 1.1)]):
        rot = 20.0 * (k % 2)
        ps.append(hull(NEEDLE, [(R * math.cos(math.radians(rot + 40 * i)), R * math.sin(math.radians(rot + 40 * i)), z0 - (0.12 if i % 2 else 0.0)) for i in range(9)]
                       + [(R * 0.75 * math.cos(math.radians(rot + 20 + 40 * i)), R * 0.75 * math.sin(math.radians(rot + 20 + 40 * i)), z0 + 0.12) for i in range(9)]
                       + [(0, 0, z0 + h)]))
    return ps

def bush(seed=1, mats=None):
    a_, b_ = mats or (LEAF, LEAF_L)
    ps = []
    for i, (x, y, z, r) in enumerate([(0.0, 0.0, 0.55, 0.5), (0.42, 0.1, 0.42, 0.4), (-0.4, 0.12, 0.40, 0.42), (0.1, -0.38, 0.40, 0.4),
                                      (-0.12, 0.38, 0.38, 0.38), (0.12, 0.05, 0.85, 0.36)]):
        ps.append(blob(a_ if z < 0.7 else b_, (x, y, z), r, seed=seed + i, sq=0.85, flat=0.0))
    return ps

def hedge(mats=None):
    """A clump of hedge 1.8 long along X, flat-topped as if clipped."""
    a_, b_ = mats or (LEAF, LEAF_L)
    ps = []
    for i, x in enumerate((-0.65, -0.2, 0.25, 0.68)):
        ps.append(blob(a_, (x, 0.0, 0.5), 0.52, seed=40 + i, sq=1.0, flat=0.0))
        ps.append(blob(b_, (x + 0.1, 0.02, 0.92), 0.42, seed=50 + i, sq=0.6))
    return ps

def tuft(flowers=False, seed=1, mat=None):
    """Grass blades: thin wedges (0.05 at the root) fanning out from a point, 0.3-0.45 tall."""
    j = rnd(seed); ps = []
    for i in range(9):
        a = math.radians(i * 40 + 15 * j()); h = 0.30 + 0.15 * j(); lean = 0.10 + 0.08 * j()
        ca, sa = math.cos(a), math.sin(a)
        bx, by = 0.06 * ca, 0.06 * sa; tx, ty = (0.06 + lean) * ca, (0.06 + lean) * sa
        px, py = -sa * 0.03, ca * 0.03
        ps.append(hull(mat or ('grass.502' if i % 3 else LEAF), [(bx + px, by + py, 0), (bx - px, by - py, 0), (bx, by, 0.0) if False else (bx + ca * 0.03, by + sa * 0.03, 0),
                                                         (bx - ca * 0.02, by - sa * 0.02, 0.0), (tx, ty, h), (tx + ca * 0.02, ty + sa * 0.02, h - 0.05)]))
    if flowers:
        for i, (a, m) in enumerate([(30, 'red.501'), (150, 'bone.501'), (270, 'red.501')]):
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            ps.append(rod(LEAF, (0.0, 0.0), (0.0, 0.42), 0.04, (-0.02, 0.02)) if i == 9 else
                      hull(LEAF, [(0.05 * ca - 0.02, 0.05 * sa - 0.02, 0), (0.05 * ca + 0.02, 0.05 * sa - 0.02, 0), (0.05 * ca, 0.05 * sa + 0.02, 0),
                                  (0.16 * ca - 0.02, 0.16 * sa - 0.02, 0.44), (0.16 * ca + 0.02, 0.16 * sa - 0.02, 0.44), (0.16 * ca, 0.16 * sa + 0.02, 0.44)]))
            ps.append(blob(m, (0.16 * ca, 0.16 * sa, 0.48), 0.07, seed=60 + i, sq=0.8))
    return ps

def rocks():
    return [blob(ROCK, (0.0, 0.0, 0.18), 0.62, seed=71, sq=0.75, flat=0.0, sx=1.25),
            blob(ROCK, (0.75, 0.35, 0.05), 0.32, seed=72, sq=0.8, flat=0.0),
            blob('pine.503', (-0.15, -0.05, 0.62), 0.32, seed=73, sq=0.25)]   # a cap of moss

def sack_lying(c, rot=0.0):
    """A full sack on its side (as props' sack_lying_a), turned rot degrees about Z at c."""
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot)); out = []
    cz = 0.24 * 0.50 * math.cos(math.radians(22.5))
    for p in [lathe(SACK, [(-0.32, 0.15), (-0.27, 0.23), (-0.12, 0.25), (0.08, 0.25), (0.20, 0.21), (0.26, 0.12)], axis='x', c=(0, 0, cz), sy=0.50, grain=1),
              lathe('wood', [(0.24, 0.06), (0.30, 0.06)], 6, axis='x', c=(0, 0, cz), grain=0)]:
        out.append(('hull', p[1], [(c[0] + x * ca - y * sa, c[1] + x * sa + y * ca, c[2] + z) for x, y, z in p[2]], p[3]))
    return out

def sack_pile():
    """Five sacks: three on the ground, two across them, each sagging into the gaps."""
    ps = []
    for x, y, rot in ((-0.42, -0.05, 4), (0.12, 0.05, -6), (0.62, -0.08, 8)):
        ps += sack_lying((x, y, 0.0), 90 + rot)
    for x, y, rot in ((-0.16, 0.0, 85), (0.38, 0.02, 97)):
        ps += sack_lying((x, y, 0.19), rot)
    return ps

def hay_bale(z=0.0, x=0.0, rot=False):
    """A bale 0.9 x 0.48 x 0.42 with chamfered edges and two twine bands."""
    hx, hy, h, e = (0.45, 0.24, 0.42, 0.06) if not rot else (0.24, 0.45, 0.42, 0.06)
    pts = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (0, 1):
                zz = z + sz * h
                pts += [(x + sx * (hx - e), sy * hy, zz + (0 if sz == 0 else 0)) if sz else (x + sx * hx, sy * (hy - e), zz),
                        (x + sx * hx, sy * (hy - e), z + (h - e if sz else e)), (x + sx * (hx - e), sy * (hy - e), zz)]
    ps = [hull(HAY, pts, 1 if not rot else 2)]
    for b in (-0.18, 0.18):
        if not rot: ps.append(('wood', (x + b - 0.025, -hy - 0.012, z + 0.02), (x + b + 0.025, hy + 0.012, z + h + 0.012), None))
        else: ps.append(('wood', (x - hx - 0.012, b - 0.025, z + 0.02), (x + hx + 0.012, b + 0.025, z + h + 0.012), None))
    return ps

def hay_stack():
    return hay_bale(0.0, -0.47) + hay_bale(0.0, 0.47) + hay_bale(0.42, 0.0, rot=True)

def log_pile():
    """Logs along X in a pyramid, 4-3-2, sawn ends showing, on two chocks."""
    ps = []
    for k, n in enumerate((4, 3, 2)):
        r = 0.15
        for i in range(n):
            y = (i - (n - 1) / 2) * 2 * r * 1.02; z = 0.06 + r + k * 2 * r * 0.86; L = 1.6 - (0.1 if (i + k) % 2 else 0.0)
            ps.append(lathe(BARK, [(-L / 2, r), (L / 2, r)], 7, axis='x', c=(0, y, z), grain=1))
            for s in (-1, 1): ps.append(lathe(END, [(s * L / 2 - 0.004, r - 0.015), (s * L / 2 + s * 0.012, r - 0.015)], 7, axis='x', c=(0, y, z), grain=0))
    for x in (-0.5, 0.5): ps.append(('wood', (x - 0.06, -0.7, 0.0), (x + 0.06, 0.7, 0.07), 'y'))
    return ps

def ivy_s():
    """Ivy on a wall (attachments' wall_base frame: ground z -0.48, plaster y -0.26): small flat
    leaves (0.16 across, 0.05 thick) strung along three stems, stepping out from the wall."""
    j = rnd(91); ps = []
    stems = [[(0.0, -0.48), (0.05, 0.4), (-0.1, 1.3), (0.05, 2.2), (-0.05, 3.0)], [(0.0, 0.0), (0.45, 0.6), (0.55, 1.4), (0.7, 2.0)],
             [(0.0, 0.2), (-0.5, 0.8), (-0.6, 1.6), (-0.45, 2.2)]]
    for si, st in enumerate(stems):
        for (x0, z0), (x1, z1) in zip(st, st[1:]):
            ps.append(rod('wood', (x0, z0), (x1, z1), 0.045, (-0.13, -0.085)))
            n = int(math.hypot(x1 - x0, z1 - z0) / 0.09)
            for k in range(n):
                t = k / n; x = x0 + (x1 - x0) * t + (j() - 0.5) * 0.3; z = z0 + (z1 - z0) * t + (j() - 0.5) * 0.12
                if z < 0.02: continue
                w = 0.08 + 0.04 * j(); yf = -0.10 + 0.09 * j()
                ps.append(hull(IVY if j() > 0.3 else 'grass.501', [(x - w, yf - 0.05, z), (x + w, yf - 0.05, z + 0.02), (x, yf - 0.05, z + w * 1.3), (x, yf - 0.05, z - w),
                                                                    (x - w * 0.6, yf, z), (x + w * 0.6, yf, z + 0.02), (x, yf, z + w * 0.8)]))
    ps.append(blob(IVY, (0.0, 0.05, -0.30), 0.22, seed=93, sq=0.9, flat=-0.48))   # roots at the plinth
    return ps

# ---------------------------------------------------------------- (b) kit meshes, re-materialled
# Each kit face takes the palette ramp nearest its colour, then one of our drawings on that ramp.


import mathutils

def build():
    """Every vegetation piece, scripted."""
    ps = []
    B = lambda name, parts: ps.append(P(name, parts))
    B('bush_round_a_autumn', bush(mats=(AUT, AUT_L))); B('bush_round_a_winter', bush_winter()); B('bush_round_a_spring', bush(mats=(LEAF_L, LEAF_L)))
    B('bush_hedge_a_autumn', hedge((AUT, AUT_L))); B('bush_hedge_a_winter', bush_winter(True))
    B('heap_stooks_a', stooks())
    B('grass_tall_a', tall_grass())
    B('tree_tub_clipped_a', tub_tree('a')); B('tree_tub_clipped_b', tub_tree('b'))
    B('thrift_a', thrift('a')); B('thrift_b', thrift('b'))
    B('bush_round_b', bush_leggy()); B('bush_round_c', bush_low())
    B('mushrooms_a', mushrooms('a')); B('mushrooms_b', mushrooms('b'))
    B('rock_water_a', water_rocks('a')); B('rock_water_b', water_rocks('b')); B('rock_water_c', water_rocks('c'))
    B('bracken_coastal_a', bracken()); B('bracken_coastal_b', bracken(0.45, 16, seed=1, h=0.6))
    B('larkspur_a', larkspur()); B('larkspur_b', larkspur(0.65, seed=1, spikes=6, seeding=1)); B('larkspur_c', larkspur(0.6, seed=2, spikes=3, seeding=0))
    B('bramble_a', bramble()); B('bramble_b', bramble(0.6, seed=1))
    B('fern_a', fern()); B('fern_b', fern(0.6, seed=1, n=9)); B('fern_c', fern(1.45, seed=2, n=14)); B('fern_d', fern(0.85, seed=3, n=11, curl=4))
    B('log_fallen_a', fallen_log()); B('log_fallen_b', fallen_log(2.5, hollow=True))
    B('log_fallen_c', fallen_log(7.5, r0=0.46, r1=0.26, limbs=((0.3, 80, 0.4, 0.45, True), (0.52, 30, 0.05, 1.0, False), (0.6, -30, 0.0, 0.35, True), (0.78, 150, 0.05, 1.1, False), (0.86, -60, -0.2, 0.8, False))))
    for kind in ('cut', 'axe', 'mossy'): B('tree_stump_%s_a' % kind, stump(kind))
    B('tree_dead_struck_a', dead_tree())
    B('lily_pad_a', lily_pads('a')); B('lily_pad_b', lily_pads('b')); B('lily_pad_c', lily_pads('c'))
    B('reeds_water_a', reeds_clump()); B('reeds_water_b', reeds_clump(0.62, seed=1)); B('reeds_water_a_winter', reeds_clump(winter=True))
    B('rock_b', rock_slab()); B('rock_c', rock_split()); B('rock_d', rock_big())
    for kind in 'abc': B('rock_reef_' + kind, reef(REEFS[kind], seed='abc'.index(kind)))
    B('rock_shore_a', shore_rocks('a')); B('rock_shore_b', shore_rocks('b')); B('rock_shore_c', shore_rocks('c'))
    B('heather_a', heather_mat()); B('heather_b', heather_mat(0.65, seed=1))
    B('heather_drift_a', heather_drift([(-0.55, 0.15, 0.95, 0.45), (0.75, -0.3, 0.8, 0.38), (0.3, 0.75, 0.55, 0.3), (-0.9, -0.75, 0.45, 0.26), (1.15, 0.55, 0.35, 0.22)]))
    B('heather_drift_b', heather_drift([(x, y, R, H) for x, y, R, H in ((-1.0, 0.15, 0.55, 0.32), (0.0, 0.05, 0.6, 0.36), (1.0, 0.2, 0.5, 0.3),
                                                                       (-0.6, -0.4, 0.45, 0.22), (0.55, -0.45, 0.45, 0.22), (-0.1, -0.75, 0.3, 0.16), (1.2, -0.7, 0.28, 0.15))], seed=1, ground=bank_z))
    for kind in 'abc': B('rock_tor_' + kind, tor(*TORS[kind], seed='abc'.index(kind)))
    for kind in 'abc': B('rock_halfburied_' + kind, halfburied(*HALFBURIED[kind], seed='abc'.index(kind)))
    B('tuft_squill_a', squill(18)); B('tuft_squill_b', squill(8, seed=1, centres=((-0.3, -0.2), (0.35, 0.3))))
    B('tuft_verge_heath_a', verge(2.5, 0.8, 22)); B('tuft_verge_heath_b', verge(2.5, 0.7, 11, seed=1, weights=(4, 1, 5, 2, 2, 1)))
    B('tuft_verge_heath_short_a', verge(1.25, 0.8, 11, seed=2)); B('tuft_verge_heath_clump_a', verge_clump())
    B('gorse_a', gorse()); B('gorse_b', gorse(0.7, seed=1, flowers=28))
    B('gorse_drift_a', gorse_drift(drift_lumps(17, 3.35, 2.0, 1.05, 0))); B('gorse_drift_b', gorse_drift(drift_lumps(15, 4.6, 1.2, 0.6, 1, arc=0.45), seed=1, per=7))
    for kind in 'abc': B('tree_pine_scots_tall_' + kind, scots_pine(kind))
    for sp in SPECIES:
        for season in SEASONS: B('tree_%s_a%s' % (sp, '' if season == 'summer' else '_' + season), broadleaf(sp, season))
    B('tuft_grass_a_autumn', tuft(seed=5, mat=DRY)); B('tuft_grass_a_winter', snow_tuft())
    B('bush_round_a', bush()); B('bush_hedge_a', hedge()); B('rock_a', rocks()); B('tuft_grass_a', tuft(seed=5))
    B('heap_sacks_a', sack_pile()); B('heap_hay_a', hay_stack()); B('heap_logs_a', log_pile())
    return ps


# ---------------------------------------------------------------- seasons
# Every season variant is `<piece>_<season>` with `season` and `variant_of` in the metadata; summer is
# the plain piece; a season takes other leaf materials.
AUT, AUT_L, BLOSSOM_W, BLOSSOM_P, DRY, SNOW = 'autumn.502', 'gold.504', 'bone.502', 'red.502', 'gold.503', 'bone.503'


# ---------------------------------------------------------------- the coastal set: the island's wind-bent pines
def limb(mat, a, b, r0, r1, n=6, grain=3):
    """A round limb from point a (radius r0) to b (r1): one convex hull of two rings square to a -> b."""
    a, b = mathutils.Vector(a), mathutils.Vector(b); d = (b - a).normalized()
    u = d.cross(mathutils.Vector((0, 0, 1)) if abs(d.z) < 0.9 else mathutils.Vector((1, 0, 0))).normalized(); v = d.cross(u)
    pts = [tuple(c + (u * math.cos(t) + v * math.sin(t)) * r) for c, r in ((a, r0), (b, r1)) for t in (k * 2 * math.pi / n for k in range(n))]
    return hull(mat, pts, grain)


# ---------------------------------------------------------------- the coastal set: the tall Scots pines that set the island's scale
# Built to the interim tree rules (docs/design/trees.md): real trunk and limbs; the crown pads are a few flattened
# high-jitter masses on their own materials (PAD body, PAD_L its lit top) so the leaf-card step can replace them.
PAD, PAD_L, RED_BARK, GREY_BARK = 'pine.507', 'grass.508', BARK, 'dirt.504'   # foxy red-brown above, grey-brown below
SCOTS = {   # spine [(x, y, z, r)], pads [(x, y, z, rx, ry, th)]: each pad is a cloud of 3-4 flat masses
    'a': ([(0, 0, 0, 0.30), (0.05, 0.02, 2.6, 0.24), (0.28, 0.05, 5.0, 0.19), (0.12, 0.1, 7.2, 0.14), (0.3, 0.05, 8.9, 0.09)],
          [(-1.25, 1.2, 7.1, 1.4, 1.2, 0.43), (1.2, -1.2, 7.95, 1.35, 1.15, 0.43), (-0.15, 0.25, 9.2, 1.25, 1.05, 0.46), (0.7, 1.45, 6.35, 0.75, 0.65, 0.29)]),
    'b': ([(0, 0, 0, 0.22), (0.04, 0.0, 1.8, 0.18), (0.12, 0.05, 3.6, 0.13), (0.05, 0.05, 5.4, 0.08)],
          [(-0.85, 0.55, 3.6, 1.15, 1.05, 0.52), (0.9, -0.45, 4.2, 1.1, 1.0, 0.52), (0.0, 0.2, 5.7, 1.15, 1.05, 0.6), (0.3, -1.1, 3.0, 0.8, 0.75, 0.38)]),
}
def scots_parts(spine, pads, seed, ox=0.0, lean=0.0):
    """A Scots pine's parts: a bare trunk up the spine (grey-brown bark on its lower 40%, foxy red-brown above), a limb from the trunk out to each pad, two dead stubs below the crown, and the pads (flat, tiered
    cloud-like masses, dark needles, a lit cap on each). lean shears the tree along X (per unit of height); ox shifts it."""
    S = lambda x, y, z: (ox + x + lean * z, y, z)
    sp = [(S(x, y, z), r) for x, y, z, r in spine]; H = sp[-1][0][2]
    def at(z):   # the trunk's centre and radius at height z
        for (a, ra), (b, rb) in zip(sp, sp[1:]):
            if a[2] <= z <= b[2]:
                t = (z - a[2]) / (b[2] - a[2]); return tuple(a[i] + (b[i] - a[i]) * t for i in range(3)), ra + (rb - ra) * t
        return sp[-1]
    r0 = spine[0][3]
    ps = [lathe(GREY_BARK, [(0.0, r0 * 1.5), (0.2, r0 * 1.12), (0.45, r0 * 1.02)], 7, c=(ox, 0, 0))]  # root flare
    for (a, ra), (b, rb) in zip(sp, sp[1:]):
        if a[2] < H * 0.4 < b[2]:   # split the segment at 40% so the tone change sits there, not at a spine joint
            t = (H * 0.4 - a[2]) / (b[2] - a[2]); m = tuple(a[i] + (b[i] - a[i]) * t for i in range(3)); rm = ra + (rb - ra) * t
            ps += [limb(GREY_BARK, a, m, ra, rm, 7), limb(RED_BARK, m, b, rm, rb, 7)]
        else: ps.append(limb(GREY_BARK if b[2] <= H * 0.4 else RED_BARK, a, b, ra, rb, 7))
    for z, dx, dy in ((H * 0.45, -0.5, 0.25), (H * 0.55, 0.45, -0.3)):                              # dead stubs
        c, r = at(z); ps.append(limb(RED_BARK, c, (c[0] + dx, c[1] + dy, c[2] + 0.25), r * 0.35, r * 0.2, 5))
    j = rnd(3000 + seed); masses = []
    for i, (x, y, z, rx, ry, th) in enumerate(pads):
        c0, rr = at(min(z - 0.35, H - 0.1)); pc = S(x, y, z)
        ps.append(limb(RED_BARK, c0, (pc[0] * 0.8 + c0[0] * 0.2, pc[1] * 0.8 + c0[1] * 0.2, z - th * 0.3), rr * 0.6, rr * 0.35, 5))
        for m in range(4 if rx > 1.0 else 3):   # the pad: a ring of flat masses round its centre, the middle one highest
            a = m * 2.1 + j() * 0.8; d = 0.0 if m == 0 else 0.5 + 0.15 * j()
            mc = (pc[0] + math.cos(a) * rx * d * 0.7, pc[1] + math.sin(a) * ry * d * 0.7, z + (0.08 if m == 0 else -0.06 * j()))
            r = (rx + ry) / 2 * (0.75 if m == 0 else 0.55 + 0.1 * j())
            body = blob_j(PAD, mc, r, seed=3100 + seed * 50 + i * 5 + m, sq=th / r * 0.45, jit=0.3)
            ps.append(body); masses.append((tuple(round(v, 2) for v in mc), round(r, 2)))
            top = [p for p in body[2] if p[2] >= mc[2] + th * 0.15]
            if len(top) >= 5:   # the lit top: the mass's upper points, a little in and up
                ps.append(hull(PAD_L, [(mc[0] + (p[0] - mc[0]) * 0.9, mc[1] + (p[1] - mc[1]) * 0.9, p[2] + 0.035) for p in top]))
    return ps, masses

SCOTS_MASSES = {}
def scots_pine(kind='a'):
    if kind == 'c':   # a pair leaning apart: an a at 0.9 scale leaning -X and a b drawn up leaning +X, feet 1.3 apart
        sa, pa = SCOTS['a']; sb, pb = SCOTS['b']
        k = 0.9; A = scots_parts([(x * k, y * k, z * k, r * k) for x, y, z, r in sa], [(x * k, y * k, z * k, rx * k, ry * k, th * k) for x, y, z, rx, ry, th in pa[:3]], 7, ox=-0.65, lean=-0.07)
        k2 = 1.25; B_ = scots_parts([(x, y, z * k2, r * 1.1) for x, y, z, r in sb], [(x * 1.05, y, z * k2, rx, ry, th) for x, y, z, rx, ry, th in pb[:3]], 8, ox=0.65, lean=0.09)
        SCOTS_MASSES['c'] = A[1] + B_[1]; return A[0] + B_[0]
    ps, SCOTS_MASSES[kind] = scots_parts(*SCOTS[kind], seed=0 if kind == 'a' else 1)
    return ps

# ---------------------------------------------------------------- the coastal set: the coastal heath
GORSE, GORSE_F = 'pine.504', 'gold.505'
def gorse(k=1.0, seed=0, flowers=52, fmat=GORSE_F):
    """Gorse in flower (request gorse_a): a low, lumpy dome of dark spiny green (seven lumps, flat on the
    ground) dotted with bright yellow: small flower lumps set into the lumps' upper surfaces, most on the
    sunny top, so it reads as gorse and not as a round bush with fruit."""
    j = rnd(400 + seed); ps = []; lumps = []
    for i, (x, y, z, r) in enumerate([(0.0, 0.0, 0.45, 0.52), (0.45, 0.12, 0.36, 0.42), (-0.45, 0.1, 0.34, 0.42), (0.12, -0.42, 0.34, 0.40),
                                      (-0.2, 0.42, 0.32, 0.38), (0.5, -0.3, 0.26, 0.32), (0.05, 0.08, 0.72, 0.36)]):
        c = (x * k, y * k, z * k); rr = r * k * (0.92 + 0.16 * j()); lumps.append((c, rr))
        ps.append(blob(GORSE, c, rr, seed=410 + seed * 10 + i, sq=0.9, flat=0.0))
    for n in range(flowers):
        c, rr = lumps[n % len(lumps)]
        a = j() * 6.283; el = 0.25 + 0.9 * j()                   # elevation: 0.25-1.15 rad, so most flowers face up
        d = (math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el))
        p = (c[0] + d[0] * rr * 0.86, c[1] + d[1] * rr * 0.86, c[2] + d[2] * rr * 0.86 * 0.9)
        if p[2] < 0.12 * k: continue
        ps.append(blob(fmat, p, (0.06 + 0.03 * j()) * max(k, 0.85), seed=500 + n + seed * 50, sq=0.7))
    return ps

GORSE_DF = 'moss.501'
def gorse_drift(lumps, seed=0, per=9):
    """A drift of gorse (request gorse_drift_a): several bushes grown into one mound, dark spiny lumps (flat on
    the ground, overlapping), with the flowers in clusters of rounded heads (0.10-0.16) over each lump's sunny
    top, so it reads as a mass of bloom from above, green at the sides and foot. lumps: (x, y, z, r)."""
    j = rnd(3700 + seed); ps = []
    for i, (x, y, z, r) in enumerate(lumps):
        rr = r * (0.92 + 0.16 * j())
        ps.append(blob(GORSE, (x, y, z), rr, seed=3710 + seed * 40 + i, sq=0.85, flat=0.0))
        for n in range(per + (1 if rr > 0.5 else 0)):
            a = j() * 6.283; el = 0.55 + 0.9 * j()                     # mostly on the top
            d = (math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el))
            p = (x + d[0] * rr * 0.84, y + d[1] * rr * 0.84, z + d[2] * rr * 0.84 * 0.85)
            if p[2] < 0.25: continue
            ps.append(blob(GORSE_DF, p, 0.10 + 0.06 * j(), seed=3800 + seed * 80 + i * 6 + n, sq=0.6))
    return ps

def drift_lumps(n, L, W, H, seed, arc=0.0):
    """n lumps over an ellipse L x W, highest in the middle (H), lower and smaller to the rim; arc bends the
    drift's long axis into a curve (its centre that far towards -Y), to hug a rock's foot."""
    j = rnd(3900 + seed); out = []
    for i in range(n):
        a = i * 2.39996 + j() * 0.6; d = math.sqrt((i + 0.5) / n) * (0.85 + 0.2 * j())
        x, y = math.cos(a) * d * (L / 2 - 0.35), math.sin(a) * d * (W / 2 - 0.3)
        y -= arc * (1 - (2 * x / L) ** 2)
        r = (0.62 - 0.22 * d) * min(1.0, W / 1.6) * (0.9 + 0.2 * j())
        top = H * (1 - 0.55 * d * d) * (0.9 + 0.15 * j())
        out.append((x, y, max(r * 0.55, top - r * 0.85 * 0.85), r))
    return out

HEATHER = 'heath.501'   # quiet by default (CONVENTIONS.md "Quiet budget"); the bloom is a colourway
def heather_mat(k=1.0, seed=0):
    """A low mat of heather (request heather_a), about 2.0 across and 0.3 high: twenty-six flattened lumps in an
    irregular patch, mostly heath mat (quiet, with bloom flecks; the bloom colourway puts it in flower), with brown (last year's stems) and dark green shoots mixed in,
    so it reads purple-brown and not as a purple rug. Lower and thinner towards the edge."""
    j = rnd(600 + seed); ps = []; n = 26
    for i in range(n):
        a = i * 2.39996 + j() * 0.8; d = (0.1 + 0.8 * math.sqrt((i + 0.5) / n)) * k * (0.85 + 0.3 * j())
        x, y = math.cos(a) * d * 1.05, math.sin(a) * d * 0.95
        edge = d / k                                    # 0 in the middle to ~0.95 at the rim
        r = (0.26 - 0.08 * edge + 0.06 * j()) * k; h = (0.25 - 0.13 * edge) * k * (0.85 + 0.3 * j())
        u = j(); mat = HEATHER if u < 0.62 else (BARK if u < 0.84 else IVY)
        ps.append(blob(mat, (x, y, h - r * 0.45), r, seed=610 + seed * 40 + i, sq=h / r, flat=0.0))
    return ps

STEM = 'dirt.504'   # the drifts' old stems: the bark drawing on the duller dirt ramp, so they don't read as orange bracken
def heather_drift(mounds, seed=0, ground=None):
    """A drift of heather in mounds (request heather_drift_a): each mound a dome of flattened lumps, mostly
    heath mat (quiet, bloom flecks; the colourways put it in flower), with brown old stems and dark green
    shoots mixed in, higher and fuller at a mound's heart, so the drift reads as soft rolling mounds and not as
    one rug. mounds: (x, y, R, H). ground(x, y) -> (z, tilt_y): the surface it grows on (a bank's edge for _b)."""
    j = rnd(4000 + seed); ps = []
    for m, (mx, my, R, H) in enumerate(mounds):
        n = max(8, int(R * R * 26))
        for i in range(n):
            a = i * 2.39996 + j() * 0.8; d = R * math.sqrt((i + 0.5) / n) * (0.85 + 0.25 * j())
            x, y = mx + math.cos(a) * d * 1.05, my + math.sin(a) * d * 0.95; e = d / R
            r = 0.2 + 0.1 * (1 - e) + 0.06 * j(); h = H * (1 - 0.7 * e * e) * (0.85 + 0.3 * j())
            u = j(); mat = HEATHER if u < 0.66 else (STEM if u < 0.85 else IVY)
            z0 = 0.0
            if ground: z0 = ground(x, y)
            ps.append(blob(mat, (x, y, z0 + h * 0.45), r, seed=4010 + seed * 400 + m * 60 + i, sq=h * 0.55 / r, flat=z0 - 0.04 if ground else 0.0))
    return ps

BANK = 0.6
def bank_z(x, y):
    """A bank's edge along X at y 0: level turf behind (y > 0, z 0), a face dropping 0.6 over 0.45 in front."""
    return 0.0 if y >= 0 else max(-BANK, y * BANK / 0.45)

# ---------------------------------------------------------------- the coastal set: the shore
# Harbour frame (ground family water): origin at ground, the sea's surface at -0.30, its bed at -0.60.
WS, BED = -0.30, -0.60
ROCK_WET, SEAWEED, WRACK, BARN = 'stone.502', 'pine.505', 'dirt.503', 'bone.504'
SPIRAL = [(math.cos(t) * math.sqrt(1 - z * z), math.sin(t) * math.sqrt(1 - z * z), z)
          for k in range(40) for z, t in [(1 - 2 * (k + 0.5) / 40, k * 2.39996)]]
def shore_stone(x, y, rx, ry, top, seed, rot=0.0, weed=SEAWEED, crust=True, crust_mat=None, crust_depth=0.16, to_bed=False, bed=BED, wet=None):
    """One granite rock standing on the sea bed, its top at `top`: a faceted lump (40 directions, radii
    jittered) clipped flat at the bed, then three skins from its own points: a wet dark sleeve below -0.02,
    a weed skirt round the waterline (wider, up to -0.16, so it shows above the water), and pale barnacle crust over the top."""
    j = rnd(700 + seed); zc = WS + 0.05; ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    rz = (top - zc) / 1.12
    pts = []
    for dx, dy, dz in SPIRAL:
        k = 0.80 + 0.32 * j()
        px, py, pz = dx * rx * k, dy * ry * k, max(bed, zc + dz * rz * k * (1.0 if dz > 0 else 1.6))
        if dz > 0.55: pz = zc + (pz - zc) * 0.88 + 0.12 * rz * k   # flatten the crown a little: slabs, not domes
        if to_bed and dz < -0.45: pz = bed                           # a low rock still stands on the bed
        pts.append((x + px * ca - py * sa, y + px * sa + py * ca, pz))
    def skin(mat, sel, grow, dz=0.0):
        q = [p for p in pts if sel(p[2])]
        if len(q) < 5: return []
        return [hull(mat, [(x + (p[0] - x) * grow, y + (p[1] - y) * grow, p[2] + dz) for p in q])]
    ps = [hull(ROCK, pts)]
    wet_top, weed_top = -0.02, -0.16
    if to_bed:   # fresh-water rocks: the bands follow the rock's own top, so a low one isn't all weed
        wet_top, weed_top = max(WS + 0.06, min(-0.02, top - 0.12)), max(WS + 0.02, min(-0.16, top - 0.2))
    if wet is not None: wet_top = wet                                # spray: the wet band reaches higher on an exposed reef
    ps += skin(ROCK_WET, lambda z: z <= wet_top, 1.05)
    ps += skin(weed, lambda z: z <= weed_top, 1.12)
    if crust and top > WS + 0.15: ps += skin(crust_mat or BARN, lambda z: z >= top - crust_depth, 1.02, 0.012)
    return ps

def shore_rocks(kind='a'):
    """Wet coastal rocks (request rock_shore_a), half in the sea: a: a cluster of low granite slabs and
    skerries 3.0 x 2.0, about 0.9 from the bed; b: one boulder; c: one long, low slab."""
    if kind == 'b':
        return shore_stone(0.0, 0.0, 0.72, 0.62, 0.42, 11, rot=20) + shore_stone(0.7, 0.45, 0.24, 0.2, -0.16, 12, weed=WRACK, crust=False)
    if kind == 'c':
        return shore_stone(0.0, 0.0, 1.5, 0.45, 0.12, 21, rot=-8, weed=WRACK) + shore_stone(-1.15, 0.5, 0.3, 0.24, -0.18, 22, crust=False)
    return (shore_stone(-0.35, 0.05, 1.0, 0.68, 0.28, 1, rot=12) + shore_stone(0.85, -0.35, 0.55, 0.45, 0.10, 2, rot=-25, weed=WRACK)
            + shore_stone(0.95, 0.55, 0.42, 0.34, -0.02, 3, rot=40) + shore_stone(-1.15, -0.62, 0.32, 0.26, -0.14, 4, crust=False, weed=WRACK)
            + shore_stone(0.25, 0.8, 0.26, 0.2, -0.18, 5, crust=False))

# ---------------------------------------------------------------- the coastal set: the offshore reef (request rock_reef_a)
REEF_BED = -2.2     # deep water: the reef's rocks go down to here, under the wreck's keel (1.9 under the surface)
def reef(stones, seed=0):
    """An offshore reef: dark wet granite rocks standing out of deep water, a spine of big ones along X with
    smaller skerries and awash ledges beside it. Each rock reaches the deep bed; a wet dark band rises 0.3 above
    the water (spray), a collar of brown wrack (or green weed) at the waterline, and pale barnacle crust over the
    tops. stones: (x, y, rx, ry, top, rot, weed)."""
    ps = []
    for i, (x, y, rx, ry, top, rot, weed) in enumerate(stones):
        ps += shore_stone(x, y, rx, ry, top, 900 + seed * 30 + i, rot=rot, weed=WRACK if weed == 'w' else SEAWEED, crust=top > WS + 0.2,
                          crust_depth=min(0.3, 0.12 + 0.12 * (top - WS)), to_bed=True, bed=REEF_BED, wet=min(top - 0.12, WS + 0.3))
    return ps

REEFS = {
    'a': [(-3.2, 0.3, 0.7, 0.55, 0.3, 20, 'w'), (-2.1, 0.0, 0.95, 0.75, 0.85, -10, 'w'), (-0.8, 0.25, 0.85, 0.7, 0.55, 30, 's'), (0.4, -0.1, 1.05, 0.8, 1.15, 5, 'w'),
          (1.7, 0.2, 0.8, 0.65, 0.7, -25, 'w'), (2.9, -0.15, 0.75, 0.6, 0.4, 40, 's'), (3.7, 0.3, 0.4, 0.35, -0.05, 0, 'w'),
          (-1.4, -1.2, 0.5, 0.4, 0.1, 15, 'w'), (0.9, 1.3, 0.55, 0.45, 0.25, -30, 's'), (-2.6, 1.3, 0.4, 0.35, -0.12, 0, 'w'), (2.3, -1.4, 0.45, 0.35, -0.15, 50, 's'),
          (-0.2, -1.5, 0.35, 0.3, -0.18, 0, 'w'), (1.2, -0.95, 0.4, 0.35, 0.3, 10, 'w')],
    'b': [(-1.1, 0.1, 0.8, 0.65, 0.7, 10, 'w'), (0.2, -0.15, 0.7, 0.6, 0.45, -20, 'w'), (1.3, 0.25, 0.55, 0.45, 0.2, 35, 's'), (-0.3, 0.85, 0.4, 0.32, -0.1, 0, 'w'),
          (1.0, -0.8, 0.35, 0.3, -0.16, 20, 's')],
    'c': [(0.0, 0.0, 0.85, 0.8, 2.2, 15, 'w'), (0.75, -0.55, 0.35, 0.3, 0.05, 40, 'w'), (-0.7, 0.5, 0.3, 0.25, -0.15, 0, 's')],
}

# ---------------------------------------------------------------- more rocks (request rock_b, sandbox forest)
MOSS = 'pine.503'
def stone_pts(x, y, rx, ry, h, seed, rot=0.0, crown=0.85):
    """A faceted boulder's points: 40 directions, radii jittered, sunk 0.06 into the ground, its top
    flattened by `crown` (1 a dome, lower a flatter top)."""
    j = rnd(800 + seed); ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot)); pts = []
    zc = h * 0.42
    for dx, dy, dz in SPIRAL:
        k = 0.80 + 0.32 * j()
        pz = zc + dz * (h - zc) * k * (crown if dz > 0.5 else 1.0) if dz > 0 else max(-0.06, zc + dz * zc * 1.6 * k)
        px, py = dx * rx * k, dy * ry * k
        pts.append((x + px * ca - py * sa, y + px * sa + py * ca, pz))
    return pts

def moss_cap(pts, below, grow=1.03, mat=MOSS):
    q = [p for p in pts if p[2] >= below]
    if len(q) < 5: return []
    cx = sum(p[0] for p in q) / len(q); cy = sum(p[1] for p in q) / len(q)
    return [hull(mat, [(cx + (p[0] - cx) * grow, cy + (p[1] - cy) * grow, p[2] + 0.015) for p in q])]

def rock_slab():
    """rock_b: a flat mossy slab, 1.6 x 1.2 and 0.5 high, moss over most of its top, a chip beside it."""
    a = stone_pts(0.0, 0.0, 0.8, 0.6, 0.48, 1, rot=10, crown=0.45)
    return [hull(ROCK, a)] + moss_cap(a, 0.24, 1.02) + [hull(ROCK, stone_pts(0.78, -0.42, 0.18, 0.14, 0.14, 2))]

def rock_split():
    """rock_c: a tall boulder split in two, 1.4 x 1.2 and 1.4 high: one lump cut by a plane along Y, the
    halves leaning apart so the crack (0.10 at the top) shows dark, moss on the shaded top of one half."""
    a = stone_pts(0.0, 0.0, 0.7, 0.6, 1.4, 11, crown=0.9); out = []
    for side in (-1, 1):
        half = [(min(p[0], -0.03) if side < 0 else max(p[0], 0.03), p[1], p[2]) for p in a]
        lean = 0.06 * side
        half = [(px + lean * max(0.0, pz) / 1.4, py, pz) for px, py, pz in half]
        out.append(hull(ROCK, half))
        if side > 0: out += moss_cap(half, 1.0, 1.03)
    return out

def rock_big():
    """rock_d: a big landmark boulder for a clearing, 3.0 x 2.5 and 1.8 high, a smaller stone against its
    foot, moss over its top."""
    a = stone_pts(0.0, 0.0, 1.45, 1.2, 1.8, 21, rot=-15, crown=0.75)
    return ([hull(ROCK, a)] + moss_cap(a, 1.25, 1.03)
            + [hull(ROCK, stone_pts(1.25, 0.85, 0.42, 0.34, 0.5, 22, rot=30))])

# ---------------------------------------------------------------- the coastal set: granite tors (request rock_tor_a)
LICHEN, GORSE_Q, TURF = 'sage.501', 'ochre.501', 'grass.509'
def turf_lip(x, y, rx, ry, seed, n=None, small=False):
    """A lip of turf round a block's foot: flat grass lumps on its rim, lapping over the stone, so it reads as
    grown from the ground with no bottom edge showing. small: half again as many, smaller lumps (0.14-0.24),
    a broken fringe rather than a ring of pads (the tors)."""
    j = rnd(3300 + seed); n = n or max(5, int((rx + ry) * 4)); out = []
    if small: n = int(n * 1.5)
    for i in range(n):
        a = i * 6.283 / n + j() * 0.5; k = 0.92 + 0.1 * j()
        r = 0.14 + 0.10 * j() if small else 0.2 + 0.12 * j()
        out.append(blob(TURF, (x + math.cos(a) * rx * k, y + math.sin(a) * ry * k, 0.0), r, seed=3310 + seed * 20 + i, sq=0.45, flat=0.0))
    return out

def lichen_spots(pts, below, seed, n=None):
    """Two or three small flat lichen patches (0.08-0.13 across, squashed to 0.15) on a block's top, set a little
    into the stone between the top's centre and its rim, so they read as patches and not as one cap."""
    q = [p for p in pts if p[2] >= below]
    if len(q) < 3: return []
    j = rnd(3600 + seed); top = max(p[2] for p in q)
    cx = sum(p[0] for p in q) / len(q); cy = sum(p[1] for p in q) / len(q)
    q.sort(key=lambda p: math.atan2(p[1] - cy, p[0] - cx)); n = n or 2 + (seed % 2); out = []
    for i in range(n):
        p = q[(int(i * len(q) / n + j() * len(q) / n)) % len(q)]; t = 0.45 + 0.3 * j()
        c = (cx + (p[0] - cx) * t, cy + (p[1] - cy) * t, top + (p[2] - top) * t - 0.01)
        out.append(blob(LICHEN, c, 0.08 + 0.05 * j(), seed=3610 + seed * 5 + i, sq=0.15))
    return out

def tor(blocks, plants, seed=0):
    """A granite tor: rounded, jointed blocks (faceted boulders with flattened tops, so they read as blocks)
    stacked one or two high, the lowest sunk into turf with a broken turf lip round them, small lichen patches on the tops, and
    gorse (quiet flowers, rule 9) and heather (quiet mat) growing out of the cracks.
    blocks: (x, y, z0, rx, ry, h, rot, lichen); plants: ('g' | 'h', x, y, z, k)."""
    ps = []
    for i, (x, y, z0, rx, ry, h, rot, li) in enumerate(blocks):
        pts = [(px, py, pz + z0) for px, py, pz in stone_pts(x, y, rx, ry, h, 40 + seed * 20 + i, rot=rot, crown=0.55)]
        ps.append(hull(ROCK, pts))
        if li: ps += lichen_spots(pts, z0 + h * li, seed * 20 + i)
        if z0 <= 0.0: ps += turf_lip(x, y, rx, ry, seed * 20 + i, small=True)
    for i, (kind, x, y, z, k) in enumerate(plants):
        if kind == 'g': ps += shift(gorse(k, seed=20 + seed * 10 + i, flowers=int(40 * k), fmat=GORSE_Q), x, y, z)
        else: ps += shift(heather_mat(k, seed=20 + seed * 10 + i), x, y, z)
    return ps

TORS = {
    'a': ([(-1.15, 0.2, 0.0, 0.85, 0.72, 1.0, 15, 0.8), (0.3, -0.3, 0.0, 1.0, 0.8, 1.15, -20, None), (1.4, 0.45, 0.0, 0.6, 0.55, 0.8, 40, 0.75),
           (-0.25, 0.9, 0.0, 0.7, 0.5, 0.7, 5, 0.75), (1.15, -0.95, 0.0, 0.45, 0.4, 0.5, 60, None),
           (0.15, -0.2, 0.95, 0.72, 0.58, 0.95, 25, 0.7), (-1.05, 0.25, 0.85, 0.5, 0.45, 0.55, -30, 0.6)],
          [('g', -0.55, -0.75, 0.0, 0.55), ('g', 1.0, 0.95, 0.0, 0.45), ('h', -1.7, -0.5, 0.0, 0.35), ('h', 1.75, -0.25, 0.0, 0.3), ('g', 0.95, 0.1, 0.75, 0.3)]),
    'b': ([(-1.85, 0.0, 0.0, 0.7, 0.6, 0.75, 10, 0.75), (-0.75, 0.1, 0.0, 0.75, 0.65, 0.95, -15, 0.8), (0.45, -0.1, 0.0, 0.8, 0.6, 0.85, 30, None),
           (1.55, 0.15, 0.0, 0.65, 0.55, 0.7, -40, 0.75), (2.2, -0.35, 0.0, 0.35, 0.3, 0.35, 0, None), (0.2, 0.0, 0.75, 0.5, 0.42, 0.3, 20, 0.5)],
          [('g', -0.15, 0.6, 0.0, 0.4), ('h', 1.0, -0.6, 0.0, 0.3), ('h', -1.4, 0.65, 0.0, 0.28), ('g', -2.35, -0.45, 0.0, 0.3)]),
    'c': ([(0.0, 0.0, 0.0, 1.05, 0.95, 1.05, 0, 0.85), (0.9, 0.55, 0.0, 0.45, 0.4, 0.55, 30, None), (0.05, -0.05, 0.98, 0.8, 0.7, 0.85, 35, 0.8),
           (-0.05, 0.1, 1.78, 0.55, 0.5, 0.7, -10, 0.55)],
          [('g', -0.75, -0.7, 0.0, 0.45), ('h', 0.85, -0.65, 0.0, 0.3), ('g', 0.55, 0.25, 0.95, 0.25)]),
}

# ---------------------------------------------------------------- the coastal set: rocks half buried in turf (request rock_halfburied_a)
THRIFT_Q, YELLOW_Q = 'rose.501', 'ochre.502'
def flower_sprig(x, y, mat, seed, n=4, hk=1.0):
    """A few small flowers (0.05-0.07 heads) on short stems over a pinch of leaves, 0.15 high: the heath's little flowers."""
    j = rnd(3500 + seed); ps = [blob(LEAF, (x, y, 0.02), 0.09, seed=3510 + seed, sq=0.6, flat=0.0)]
    for k in range(n):
        a = k * 2.39996 + j(); d = 0.03 + 0.07 * j(); fx, fy = x + math.cos(a) * d, y + math.sin(a) * d; h = (0.09 + 0.07 * j()) * hk
        ps.append(limb(LEAF, (x, y, 0.02), (fx, fy, h), 0.014, 0.012, 4))
        ps.append(blob(mat, (fx, fy, h + 0.02), 0.035 + 0.012 * j(), seed=3520 + seed * 10 + k, sq=0.8))
    return ps

def halfburied(stones, plants, seed=0):
    """Granite boulders sunk into turf: each a faceted boulder pushed down by `sink`, so only its rounded top
    shows; a turf lip laps over every edge, lichen on the bigger tops, and sea pinks, little flowers and grass
    tufts in the gaps (quiet by default, rule 9). stones: (x, y, rx, ry, h, sink, rot, lichen);
    plants: ('t' thrift | 'w' white | 'y' yellow | 'g' grass, x, y, size)."""
    ps = []
    for i, (x, y, rx, ry, h, sink, rot, li) in enumerate(stones):
        pts = [(px, py, pz - sink) for px, py, pz in stone_pts(x, y, rx, ry, h, 60 + seed * 20 + i, rot=rot, crown=0.7)]
        ps.append(hull(ROCK, pts))
        if li: ps += moss_cap(pts, h * li - sink, 1.02, mat=LICHEN)
        ps += turf_lip(x, y, rx * 0.97, ry * 0.97, 40 + seed * 20 + i, n=max(4, int((rx + ry) * 5)))
    for i, (kind, x, y, k) in enumerate(plants):
        if kind == 't': ps += thrift_cushion(x, y, k, 40 + seed * 10 + i, flowers=max(3, int(k * 25)), fmat=THRIFT_Q)
        elif kind == 'g': ps += [(p[0], p[1], [(px * k + x, py * k + y, pz * k) for px, py, pz in p[2]], p[3]) for p in tuft(seed=60 + seed * 10 + i, mat=TURF)]
        else: ps += flower_sprig(x, y, 'bone.501' if kind == 'w' else YELLOW_Q, 60 + seed * 10 + i)
    return ps

def heather_tuft(x, y, k, seed):
    """A small tuft of heather: three to four flattened lumps of heath mat over a brown stem or two."""
    j = rnd(4200 + seed); ps = []
    for i in range(3 + (seed % 2)):
        a = i * 2.1 + j(); d = 0.08 * k * j() + 0.05 * k
        mat = HEATHER if i != 1 else BARK
        r = (0.13 + 0.05 * j()) * k; h = (0.16 + 0.06 * j()) * k
        ps.append(blob(mat, (x + math.cos(a) * d, y + math.sin(a) * d, h * 0.45), r, seed=4210 + seed * 7 + i, sq=h * 0.55 / r, flat=0.0))
    return ps

def verge(L, W, n, seed=0, weights=(4, 2, 4, 2, 2, 2)):
    """Path-edge planting (request tuft_verge_heath_a): a strip L along X, W deep, the path on its -Y side. n
    plants placed along it with jitter: heather tufts, gorse sprigs and tussocks mostly at the back (+Y),
    sea pinks and small yellow and white flowers mostly at the front, so the path's edge is a ragged line of
    plants. Quiet by default (rule 9). weights: heather, gorse, tussock, thrift, yellow, white."""
    j = rnd(4300 + seed); ps = []; kinds = 'hgtpyw'; tot = sum(weights)
    for i in range(n):
        u = j() * tot; kind = kinds[-1]
        for kk, w in zip(kinds, weights):
            if u < w: kind = kk; break
            u -= w
        if i % 5 == 2 and weights[(i // 5) % 6]: kind = kinds[(i // 5) % 6]   # every kind turns up somewhere along the strip
        x = -L / 2 + 0.12 + (L - 0.24) * (i + 0.2 + 0.6 * j()) / n
        back = kind in 'hgt'
        y = (0.05 + 0.4 * j() if back else -0.4 + 0.5 * j()) * W
        sd = seed * 100 + i
        if kind == 'h': ps += heather_tuft(x, y, 1.0 + 0.4 * j(), sd)
        elif kind == 'g': ps += shift(gorse(0.26 + 0.1 * j(), seed=60 + sd, flowers=10, fmat=GORSE_Q), x, y, 0.0)
        elif kind == 't': ps += [(p[0], p[1], [(px * kt + x, py * kt + y, pz * kt) for px, py, pz in p[2]], p[3]) for kt in (0.65 + 0.25 * j(),) for p in tuft(seed=70 + sd, mat=TURF if i % 2 else LEAF)]
        elif kind == 'p': ps += thrift_cushion(x, y, 0.11 + 0.04 * j(), 70 + sd, flowers=4, fmat=THRIFT_Q)
        else: ps += flower_sprig(x, y, 'bone.501' if kind == 'w' else YELLOW_Q, 80 + sd, n=3 + int(2 * j()))
    return ps

def verge_clump(seed=0):
    """A round clump for a path's inner bend, about 0.9 across: heather and a gorse sprig at its heart, flowers round it."""
    ps = heather_tuft(0.05, 0.05, 1.3, seed) + shift(gorse(0.3, seed=90 + seed, flowers=12, fmat=GORSE_Q), -0.18, 0.12, 0.0)
    ps += [(p[0], p[1], [(px * 0.8 + 0.22, py * 0.8 - 0.1, pz * 0.8) for px, py, pz in p[2]], p[3]) for p in tuft(seed=91 + seed, mat=TURF)]
    ps += thrift_cushion(-0.25, -0.25, 0.12, 92 + seed, flowers=4, fmat=THRIFT_Q) + flower_sprig(0.3, 0.25, YELLOW_Q, 93 + seed) + flower_sprig(0.1, -0.35, 'bone.501', 94 + seed)
    return ps

SQUILL = 'woad.501'
def squill(n, R=0.7, seed=0, centres=((-0.25, 0.2), (0.3, -0.15), (0.05, 0.45))):
    """A loose patch of small blue-violet wildflowers low in short turf (request tuft_squill_a): n sprigs of
    two to four tiny heads on short stems, 0.15 high, drawn round a few centres so the patch is clumpy and thins
    out at its rim, not an even sprinkle. Quiet (woad) by default, rule 9."""
    j = rnd(4500 + seed); ps = []
    for i in range(n):
        cx, cy = centres[i % len(centres)]; a = j() * 6.283; d = R * 0.65 * math.sqrt(j())
        x, y = max(-R, min(R, cx + math.cos(a) * d)), max(-R, min(R, cy + math.sin(a) * d))
        ps += flower_sprig(x, y, SQUILL, 4600 + seed * 100 + i, n=2 + int(3 * j()), hk=0.62)
    return ps

HALFBURIED = {
    'a': ([(-0.72, 0.08, 0.6, 0.48, 0.85, 0.32, 15, 0.8), (0.38, -0.18, 0.52, 0.42, 0.75, 0.28, -25, 0.8), (0.98, 0.38, 0.3, 0.26, 0.5, 0.17, 40, None),
           (-0.08, 0.5, 0.24, 0.2, 0.36, 0.12, 0, None)],
          [('t', -0.12, -0.32, 0.17), ('t', 0.62, 0.45, 0.13), ('y', -0.45, 0.55, 1), ('w', 1.2, -0.2, 1), ('g', 0.05, 0.08, 0.7), ('g', -1.25, -0.35, 0.8), ('y', 0.9, -0.5, 1)]),
    'b': ([(0.0, 0.0, 0.95, 0.62, 0.36, 0.2, 10, 0.7)],
          [('t', 0.85, 0.45, 0.13), ('g', -0.95, -0.4, 0.75), ('w', -0.6, 0.55, 1), ('y', 0.7, -0.55, 1)]),
    'c': ([(x, y, r, r * 0.82, r * 1.3, r * 0.35, a, None) for x, y, r, a in
           ((-0.8, 0.2, 0.28, 10), (-0.35, -0.3, 0.16, 50), (0.05, 0.35, 0.22, -20), (0.45, -0.1, 0.3, 35), (0.85, 0.4, 0.12, 0), (-0.95, -0.45, 0.12, 70),
            (0.25, -0.55, 0.1, 15), (-0.25, 0.65, 0.09, 40), (0.95, -0.4, 0.17, -30), (-0.55, 0.05, 0.08, 0), (0.6, 0.6, 0.08, 20), (0.15, 0.05, 0.07, 0))],
          [('g', -0.05, -0.05, 0.65), ('y', 0.55, 0.25, 1), ('t', -0.6, -0.65, 0.12)]),
}

# ---------------------------------------------------------------- overgrowth (request grass_tall_a, sandbox ruins road)
def blade(mat, a, h, lean, w, base_r=0.08, seed_head=None):
    """One long grass blade from near the centre, out along angle a: two hull segments (a bend), 0.07 wide
    at the root, so it reads at 34 px per unit; seed_head (a material) adds a narrow seed spike at the tip."""
    ca, sa = math.cos(a), math.sin(a); px, py = -sa * w / 2, ca * w / 2; t = 0.03
    p0 = (base_r * ca, base_r * sa, 0.0); p1 = ((base_r + lean * 0.35) * ca, (base_r + lean * 0.35) * sa, h * 0.6); p2 = ((base_r + lean) * ca, (base_r + lean) * sa, h)
    seg = lambda A, B, wa, wb: hull(mat, [(A[0] + px * wa + dx, A[1] + py * wa + dy, A[2]) for dx, dy in ((ca * t, sa * t), (-ca * t, -sa * t))] + [(A[0] - px * wa, A[1] - py * wa, A[2])]
                                      + [(B[0] + px * wb + dx, B[1] + py * wb + dy, B[2]) for dx, dy in ((ca * t, sa * t), (-ca * t, -sa * t))] + [(B[0] - px * wb, B[1] - py * wb, B[2])])
    out = [seg(p0, p1, 1.0, 0.8), seg(p1, p2, 0.8, 0.35)]
    if seed_head:
        out.append(lathe(seed_head, [(0.0, 0.035), (0.10, 0.045), (0.22, 0.01)], 5, c=(p2[0], p2[1], p2[2] - 0.06), lean=(lean * 0.25 * ca, lean * 0.25 * sa)))
    return out

def tall_grass(seed=0):
    """grass_tall_a: long seeding grass and weeds 0.9 across and 0.9 high (3-4 tufts tall), for wall feet,
    a roofless nave and road verges: twenty-two arching blades in two greens, dry seed heads on a third
    of them, two cow-parsley stems with flat white umbels, and a dock (broad leaves, a rust seed spike)."""
    j = rnd(900 + seed); ps = []
    for i in range(22):
        a = i * 2.39996 + j() * 0.4; h = 0.45 + 0.4 * j(); lean = 0.12 + 0.22 * j()
        mat = LEAF_L if i % 3 else LEAF
        ps += blade(mat, a, h, lean, 0.075 + 0.02 * j(), seed_head=DRY if i % 3 == 1 else None)
    for k, (x, y, h) in enumerate(((0.12, 0.18, 0.88), (-0.2, -0.05, 0.74))):        # cow parsley
        ps.append(limb(LEAF, (x, y, 0.0), (x + 0.04, y - 0.03, h), 0.03, 0.022, 4))
        ps.append(lathe('bone.501', [(0.0, 0.05), (0.035, 0.16), (0.07, 0.12)], 7, c=(x + 0.04, y - 0.03, h - 0.02)))
    ps += [blob(IVY, (0.28 * math.cos(a) - 0.18, 0.28 * math.sin(a) - 0.2, 0.06), 0.16, seed=950 + n, sq=0.45, flat=0.0)    # dock leaves
           for n, a in enumerate((0.3, 2.4, 4.4))]
    ps.append(limb(BARK, (-0.18, -0.2, 0.0), (-0.2, -0.22, 0.62), 0.05, 0.025, 5))             # the dock's rust-brown seed spike
    return ps

# ---------------------------------------------------------------- still water (requests lily_pad_a, reeds_water_a)
LILY, LILY_D = 'grass.505', 'pine.506'
def lily_pad(cx, cy, R, notch, mat):
    """One floating pad, flat on the surface (top 0.02 proud of -0.30), with its notch: two convex halves either
    side of a 30-degree cut from the rim to the centre, over a darker rim disc 0.03 wider and 0.01 lower."""
    n0 = math.radians(notch); out = []
    for a0, a1 in ((n0 + math.radians(15), n0 + math.pi), (n0 + math.pi, n0 + math.radians(345))):
        for m_, r_, z0, z1, inset in ((mat, R, WS - 0.01, WS + 0.02, 0.0), ('pine.503', R + 0.03, WS - 0.02, WS + 0.01, 0.0)):
            arc = [a0 + (a1 - a0) * k / 6 for k in range(7)]
            ring = [(cx, cy)] + [(cx + math.cos(a) * r_, cy + math.sin(a) * r_) for a in arc]
            out.append(hull(m_, [(x, y, z) for x, y in ring for z in (z0, z1)]))
    return out

LILY_PADS = {'a': [(0.0, 0.0, 0.22, 30, LILY), (0.42, 0.18, 0.17, 200, LILY_D), (-0.38, 0.22, 0.15, 120, LILY), (0.15, -0.34, 0.13, 290, LILY_D), (-0.30, -0.25, 0.10, 60, LILY)],
             'c': [(0.0, 0.0, 0.32, 45, LILY)]}
def lily_pads(kind='a'):
    """lily_pad_a: five round pads 0.2-0.45 across in two greens, each with its notch and darker rim, flat on the
    surface; b: the same with a pink-white flower; c: one big pad."""
    pads = LILY_PADS['c' if kind == 'c' else 'a']; ps = []
    for p in pads: ps += lily_pad(*p)
    if kind == 'b':   # a water lily: white petals round a pink heart, 0.16 across, on the second pad's lee
        x, y = 0.30, 0.10
        ps.append(lathe('bone.501', [(0.0, 0.05), (0.04, 0.085), (0.075, 0.06)], 8, c=(x, y, WS + 0.02)))
        ps.append(lathe('red.502', [(0.0, 0.035), (0.05, 0.04), (0.10, 0.015)], 6, c=(x, y, WS + 0.03)))
    return ps

def reeds_clump(k=1.0, seed=0, winter=False):
    """reeds_water_a: a clump of reeds and bulrushes standing in shallow water off the bank, rooted on the bed
    (-0.60) and rising 1.0-1.5 above the origin: sixteen upright blades in two greens (pale straw in winter) and
    four bulrushes, each a brown head 0.12 thick on its own stem, standing above the blades."""
    j = rnd(1000 + seed); ps = []; mats = ('dirt.502', DRY) if winter else (LEAF_L, LEAF)
    for i in range(int(16 * k + 0.5)):
        a = i * 2.39996 + j() * 0.5; h = (0.85 + 0.45 * j()) * k - BED; lean = (0.06 + 0.2 * j()) * k
        ps += shift(blade(mats[i % 2], a, h, lean, 0.07, base_r=0.05 + 0.18 * j() * k), dz=BED)
    for i in range(max(2, int(4 * k + 0.5))):
        a = i * 1.7 + 0.6 + j() * 0.4; rr = (0.10 + 0.15 * j()) * k; top = (1.3 + 0.25 * j()) * k
        x, y = math.cos(a) * rr, math.sin(a) * rr
        ps.append(limb('dirt.502' if winter else LEAF, (x * 0.5, y * 0.5, BED), (x, y, top), 0.03, 0.025, 4))
        ps.append(lathe(BARK, [(0.0, 0.045), (0.03, 0.06), (0.22, 0.06), (0.26, 0.04)], 6, c=(x, y, top - 0.30)))
        ps.append(limb(DRY, (x, y, top - 0.08), (x, y, top + 0.06), 0.015, 0.01, 4))       # the spike above the head
    return ps

# ---------------------------------------------------------------- the wild wood (sandbox forest)
def moss_strip(a, b, r, lo=35, hi=145, th=0.05):
    """Moss lying along the top of a round limb from a to b (radius r): a circular segment of its upper arc
    (lo..hi degrees from the side), standing th proud, as a convex prism."""
    a, b = mathutils.Vector(a), mathutils.Vector(b); d = (b - a).normalized()
    u = d.cross(mathutils.Vector((0, 0, 1))).normalized(); v = d.cross(u)
    if v.z < 0: v = -v
    pts = []
    for c in (a, b):
        for t in range(lo, hi + 1, 22):
            t = math.radians(t); pts.append(tuple(c + (u * math.cos(t) + v * math.sin(t)) * (r + th)))
    return hull(MOSS, pts)

def fallen_log(L=4.5, hollow=False, r0=0.37, r1=0.31, limbs=()):
    """log_fallen_a: a fallen trunk along X, 0.75 thick, lying with a slight bend, bark with irregular lumps of moss
    along its top; at -X its root plate (a clod of soil, 1.1 across, standing up off the ground with
    roots torn out round it), at +X a broken end of pale splinters. hollow (log_fallen_b, 2.5 long): no root plate, a
    sawn-off hollow end at -X (a pale ring round a dark heart) and the broken end at +X."""
    x0, x1 = -L / 2 + (0.0 if hollow else 0.35), L / 2
    xm = (x0 + x1) / 2 + 0.2
    A, M, B = (x0, 0.0, r0 - 0.04), (xm, 0.08, (r0 + r1) / 2 - 0.04), (x1, -0.04, r1 - 0.04)
    rm = (r0 + r1) / 2
    ps = [limb(BARK, A, M, r0, rm, 8, grain=1), limb(BARK, M, B, rm, r1, 8, grain=1)]
    # moss in irregular flattened lumps along the top (more towards the root end), a few hanging down one side
    j = rnd(1101)
    for k in range(int(L * 1.6)):
        t = (k + 0.5 * j()) / (L * 1.6); P = [A[i] + (B[i] - A[i]) * t + (M[i] - (A[i] + B[i]) / 2) * 4 * t * (1 - t) for i in range(3)]
        r = r0 + (r1 - r0) * t; side = (j() - 0.5) * r * 0.9
        if j() < 0.25 + 0.4 * (1 - t):
            ps.append(blob(MOSS, (P[0], P[1] + side, P[2] + math.sqrt(max(0.0, r * r - side * side)) - 0.02), 0.16 + 0.14 * j(), seed=1110 + k, sq=0.35, sx=1.6))
    for k in range(5):
        t = math.radians(k * 72 + 20); h = 0.12 + 0.22 * j()
        cy, cz = math.cos(t) * r1 * 0.55, math.sin(t) * r1 * 0.55
        ps.append(hull(END, [(x1 - 0.02, B[1] + cy + dy, B[2] + cz + dz) for dy, dz in ((-0.09, -0.07), (0.09, -0.07), (0.0, 0.09))] + [(x1 + h, B[1] + cy * 1.2, B[2] + cz * 1.2)]))
    if hollow:   # a sawn-off end: pale ring, dark heart, set 0.01 out of the bark
        ps.append(lathe(END, [(x0 - 0.012, r0 - 0.03), (x0 + 0.01, r0 - 0.03)], 8, axis='x', c=(0, A[1], A[2]), grain=0))
        ps.append(lathe('ink', [(x0 - 0.02, r0 - 0.13), (x0 + 0.01, r0 - 0.13)], 8, axis='x', c=(0, A[1], A[2]), grain=0))
    else:        # the root plate: a disc of soil tilted back off the ground, roots spread round its rim
        pc = (x0 - 0.12, 0.0, 0.50); R = 0.55
        for k, (dy, dz, r) in enumerate(((0.0, 0.05, 0.42), (0.28, -0.12, 0.30), (-0.3, -0.1, 0.32), (0.12, 0.3, 0.28), (-0.2, 0.26, 0.26))):
            ps.append(blob('dirt.502', (pc[0] - 0.05, pc[1] + dy, max(r * 0.7, pc[2] + dz)), r, seed=1130 + k, sx=0.45, flat=-0.04))
        for k in range(10):
            a = math.radians(k * 36 + 10 + 12 * j())
            p0 = (pc[0] - 0.05, pc[1] + math.cos(a) * R * 0.6, max(0.0, pc[2] + math.sin(a) * R * 0.6))
            p1 = (pc[0] - 0.25 - 0.3 * j(), pc[1] + math.cos(a) * (R + 0.2 + 0.2 * j()), max(-0.02, pc[2] + math.sin(a) * (R + 0.2 + 0.2 * j())))
            ps.append(limb(BARK, p0, p1, 0.075, 0.035, 5))
    for t, a, up, n, broken in limbs:   # limbs off the trunk: (along, angle round it, rise, length, broken off short)
        P = [A[i] + (B[i] - A[i]) * t + (M[i] - (A[i] + B[i]) / 2) * 4 * t * (1 - t) for i in range(3)]; r = r0 + (r1 - r0) * t
        d = V((0.45, math.cos(math.radians(a)), math.sin(math.radians(a)) + up)).normalized(); base = V(P) + V((0, math.cos(math.radians(a)), math.sin(math.radians(a)))) * r * 0.6
        tip = base + d * n; rr = r * 0.38
        if tip.z < 0.06: tip.z = 0.06 + rr * 0.3                        # a limb on the ground side rests on it, it doesn't sink
        ps.append(limb(BARK, tuple(base), tuple(tip), rr, rr * (0.75 if broken else 0.35), 6 if broken else 5))
        if broken: ps.append(hull(END, [tuple(tip + V(((j() - 0.5) * rr, (j() - 0.5) * rr, (j() - 0.5) * rr))) for _ in range(5)] + [tuple(tip + d * 0.1)]))
        else:      # a dead side branch: two forks and their twigs
            for k in (-1, 1):
                e = tip + V((0.3, k * 0.35, 0.12 + 0.1 * j())); ps.append(limb(BARK, tuple(tip), tuple(e), rr * 0.35, 0.02, 3))
                ps.append(limb(BARK, tuple(e), tuple(e + V((0.25, k * 0.1, 0.15))), 0.02, 0.015, 3))
    return ps

def stump(kind='cut'):
    """tree_stump_*: a felled tree's stump. cut: fresh, a level saw cut 0.5 high showing pale end grain, buttress roots
    and chips round it. axe: the same with an axe left in it. mossy: an old one, lower and wider, its top rotted
    into jagged grey shards round a dark hollow, moss over it, toadstools at its foot."""
    j = rnd({'cut': 1700, 'axe': 1720, 'mossy': 1740}[kind]); ps = []
    if kind == 'mossy':
        r, h = 0.44, 0.38
        ps += stump_roots(GREY_BARK, r, 5, 1741)
        ps.append(lathe(GREY_BARK, [(0.0, r * 1.25), (0.15, r * 1.05), (h, r)], 9))
        for k in range(7):   # the rotted rim: shards of grey wood, a dark hollow inside
            a0, a1 = k * 2 * math.pi / 7 + 0.1, (k + 1) * 2 * math.pi / 7 - 0.05; top = h + 0.1 + 0.3 * j()
            pts = [(math.cos(a) * rr, math.sin(a) * rr, z) for a in (a0, a1) for rr in (r * 0.98, r * 0.62) for z in (h - 0.05,)]
            am = (a0 + a1) / 2 + (j() - 0.5) * 0.3; pts.append((math.cos(am) * r * 0.85, math.sin(am) * r * 0.85, top))
            ps.append(hull('dirt.504' if k % 3 else END, pts))
        ps.append(lathe('ink', [(h - 0.04, r * 0.64), (h - 0.01, r * 0.64)], 9))
        for k, (a, z, rr, sq) in enumerate(((0.4, h + 0.03, 0.22, 0.35), (2.6, h + 0.05, 0.18, 0.4), (4.2, 0.24, 0.17, 0.7), (5.0, 0.1, 0.16, 0.6))):
            d = r * (0.55 if z > h - 0.1 else 1.02); ps.append(blob(MOSS, (math.cos(a) * d, math.sin(a) * d, z), rr, seed=1750 + k, sq=sq, sx=0.9))
        ps += toadstool(0.62, -0.3, 0.16, 0.07, 41, (0.1, -0.05)) + toadstool(0.52, -0.48, 0.11, 0.05, 42) + toadstool(-0.6, 0.35, 0.13, 0.06, 43, (-0.1, 0.05))
        return ps
    r, h = 0.34, 0.5
    ps += stump_roots(BARK, r, 5, 1701 if kind == 'cut' else 1721)
    ps.append(lathe(BARK, [(0.0, r * 1.2), (0.2, r * 1.03), (h, r)], 9))
    ps.append(lathe(END, [(h - 0.02, r * 0.96), (h + 0.012, r * 0.96)], 9))   # the saw cut, a little proud of the bark
    for k in range(7):                                                      # chips on the ground
        a = j() * 2 * math.pi; d = r * 1.7 + 0.45 * j(); cx, cy = math.cos(a) * d, math.sin(a) * d; w = 0.05 + 0.03 * j(); t = j() * math.pi
        ps.append(hull(END, [(cx + math.cos(t) * w * sx - math.sin(t) * w * 0.5 * sy, cy + math.sin(t) * w * sx + math.cos(t) * w * 0.5 * sy, z)
                             for sx in (-1, 1) for sy in (-1, 1) for z in (0.0, 0.03)]))
    if kind == 'axe':   # the head buried blade-down in the cut, the haft angled up and out along +X
        top = h + 0.012
        ps.append(hull('steel', [(x, y, z) for x, y, z in ((-0.035, -0.13, top - 0.06), (0.035, -0.13, top - 0.06), (-0.035, 0.13, top - 0.06), (0.035, 0.13, top - 0.06),
                                                          (-0.05, -0.05, top + 0.16), (0.05, -0.05, top + 0.16), (-0.05, 0.05, top + 0.16), (0.05, 0.05, top + 0.16))]))
        ps.append(limb('wood', (-0.04, 0.0, top + 0.07), (0.72, 0.0, top + 0.42), 0.032, 0.03, 6))
        ps.append(limb('wood', (0.72, 0.0, top + 0.42), (0.77, 0.0, top + 0.43), 0.04, 0.035, 6))   # the knob at the haft's end
    return ps

def frond(a, length, rise, droop, mats, j, pairs=9, lean=0.0, tip_mat=None, curl=False, base=(0.0, 0.0, 0.0)):
    """One fern frond out along angle a: a rachis rising from base and arching over (rise, then droop at the
    tip), with leaflets in pairs that shorten towards the tip: flat tetrahedra 0.05 thick, so the edge reads
    feathered. tip_mat colours the last third (bracken's rust tips); curl ends it in a fiddlehead instead."""
    ca, sa = math.cos(a), math.sin(a); px, py = -sa, ca; ps = []
    def P(t):
        return (base[0] + ca * length * t, base[1] + sa * length * t, base[2] + rise * math.sin(math.pi * t * 0.75) - droop * t * t + lean * t)
    n = pairs if not curl else max(3, pairs // 2)
    tmax = 1.0 if not curl else 0.55
    for k in range(n + 1):
        t0, t1 = tmax * k / (n + 1), tmax * (k + 1) / (n + 1)
        ps.append(limb(mats[0], P(t0), P(t1), 0.022, 0.018, 4))
    for k in range(1, n + 1):
        t = tmax * k / (n + 1); c = P(t); w = 0.07 + 0.17 * (1 - t / tmax) * (1 if not curl else 0.8) * length / 0.6
        mat = (tip_mat if (tip_mat and t > 0.7) else mats[k % len(mats)])
        for side in (-1, 1):
            off = 0.02 * side
            tip = (c[0] + px * side * w + ca * w * 0.35, c[1] + py * side * w + sa * w * 0.35, c[2] - w * 0.25 - 0.02 * j())
            ps.append(hull(mat, [(c[0] - ca * 0.04, c[1] - sa * 0.04, c[2]), (c[0] + ca * 0.05, c[1] + sa * 0.05, c[2] + 0.01), tip,
                                 (c[0] + px * off, c[1] + py * off, c[2] + 0.035)]))
    if curl:   # a fiddlehead: a small tight coil at the end of the stalk
        c = P(tmax); ps.append(blob(mats[0], (c[0] + ca * 0.05, c[1] + sa * 0.05, c[2] + 0.05), 0.065, seed=int(a * 100) % 97, sq=1.0))
    return ps

def fern(k=1.0, seed=0, n=12, curl=0, mats=None):
    """fern_a: a clump of woodland fern (male fern) 1.0 across and 0.7 high: n fronds from one crown, arching
    out and over, light green; k scales it (b small, c tall); curl fronds of the n are young fiddleheads (d)."""
    j = rnd(1200 + seed); ps = []; mats = mats or (LEAF_L, LEAF_L, LEAF)
    for i in range(n):
        a = i * 2.39996 + 0.3 * j(); L = (0.42 + 0.14 * j()) * k
        ps += frond(a, L, (0.45 + 0.2 * j()) * k, (0.12 + 0.1 * j()) * k, mats, j, pairs=8, curl=i < curl)
    ps.append(blob(LEAF, (0.0, 0.0, 0.04), 0.1 * k, seed=1299 + seed, sq=0.6, flat=0.0))     # the crown
    return ps

def bramble(k=1.0, seed=0):
    """bramble_a: a low, irregular bramble thicket 2.2 x 1.6 and 1.0 high, the undergrowth that blocks walking:
    arching canes (bark) springing from the middle and rooting again where their tips touch down, dark leaves
    in uneven flat lumps along them (lower and more ragged than a bush), and a scatter of blackberries,
    black and red."""
    j = rnd(1300 + seed); ps = []
    for i in range(9):                                   # canes: arcs from near the middle out to the ground
        a = i * 2.39996 + 0.4 * j(); L = (0.7 + 0.45 * j()) * k; h = (0.45 + 0.3 * j()) * k
        ca, sa = math.cos(a) * 1.25, math.sin(a) * 0.85
        P = lambda t: (ca * L * t + 0.1 * math.cos(a), sa * L * t + 0.1 * math.sin(a), max(0.0, h * math.sin(math.pi * t)) + 0.02)
        for n in range(4):
            ps.append(limb(BARK, P(n / 4), P((n + 1) / 4), 0.035, 0.03, 4))
        for n, t in enumerate((0.25, 0.5, 0.72, 0.9)):    # leaf lumps along the cane, down to where its tip roots
            t += 0.06 * (j() - 0.5); c = P(t); r = (0.2 + 0.1 * j()) * k * (0.75 + 0.5 * math.sin(math.pi * t))
            ps.append(blob(IVY if (i + n) % 3 else LEAF, (c[0], c[1], c[2]), r, seed=1310 + i * 5 + n, sq=0.6, flat=0.0))
            if j() < 0.55:
                for b in range(2):
                    d = (j() - 0.5) * 0.3 * k
                    ps.append(blob('ink' if j() < 0.6 else 'red.501', (c[0] * 1.08 + d, c[1] * 1.08 - d * 0.5, c[2] + r * 0.45), 0.055, seed=1360 + i * 7 + n * 2 + b, sq=1.0))
    for n in range(5):                                   # the low heart of the thicket
        a = n * 1.26 + j(); r = 0.45 * k * j()
        ps.append(blob(IVY, (math.cos(a) * r * 1.3, math.sin(a) * r, 0.15 * k), (0.36 + 0.1 * j()) * k, seed=1390 + n, sq=0.75, flat=0.0))
    return ps

# ---------------------------------------------------------------- the island's flowers (zone 1)
LARK, LARK_P = 'blue.503', 'blue.502'
def larkspur(k=1.0, seed=0, spikes=9, seeding=2):
    """larkspur_a: a clump of blue larkspur in flower, 0.9 across and 1.1 high, the island's namesake: spikes
    of florets stacked and tapering to the tip, deep blue and pale blue, on green stems over a low mound of
    fine leaves; `seeding` of the spikes have gone over to brown pods."""
    j = rnd(1400 + seed); ps = []
    for n in range(6):                                    # the low mound of fine, cut leaves
        a = n * 1.05 + j(); r = 0.24 * k * j()
        ps.append(blob(LEAF_L if n % 2 else LEAF, (math.cos(a) * r, math.sin(a) * r, 0.1 * k), (0.16 + 0.06 * j()) * k, seed=1410 + n + seed * 20, sq=0.7, flat=0.0))
    for i in range(spikes):
        a = i * 2.39996 + 0.3 * j(); rr = (0.14 + 0.24 * j()) * k; top = (0.75 + 0.35 * j()) * k
        x, y = math.cos(a) * rr, math.sin(a) * rr; tx, ty = x * 1.35, y * 1.35
        ps.append(limb(LEAF, (x * 0.4, y * 0.4, 0.05), (tx, ty, top), 0.025, 0.02, 4))
        gone = i < seeding; mat = LARK if i % 3 else LARK_P
        n = 7
        for m in range(n):                                # florets from 45% of the stem up, shrinking to the tip
            t = m / (n - 1); z = top * (0.5 + 0.48 * t)
            f = 0.55 + 0.45 * t * 0
            cx, cy = x * 0.4 + (tx - x * 0.4) * z / top, y * 0.4 + (ty - y * 0.4) * z / top
            r = (0.075 - 0.045 * t) * max(k, 0.75)
            if gone:
                if m % 2: ps.append(lathe(BARK, [(0.0, 0.025), (0.07, 0.03), (0.1, 0.01)], 4, c=(cx + 0.03, cy, z)))
            else:
                ps.append(blob(mat, (cx, cy, z), r, seed=1430 + i * 10 + m + seed * 100, sq=1.1))
    return ps

def bracken(R=0.95, n=44, seed=0, h=0.55):
    """bracken_coastal_a: bracken on a coastal heath, a spreading patch about 2.0 across and 0.8 high: n upright
    stalks, each carrying a near-flat blade held out sideways (bracken's habit, unlike a fern's arching
    crown), green with rust-brown tips; lower at the patch's edge."""
    j = rnd(1500 + seed); ps = []
    for i in range(n):
        a = i * 2.39996 + 0.5 * j(); d = R * math.sqrt((i + 0.5) / n) * (0.8 + 0.3 * j())
        x, y = math.cos(a) * d, math.sin(a) * d; edge = d / R
        top = h * (1.0 - 0.4 * edge) * (0.8 + 0.4 * j())
        ps.append(limb(LEAF, (x, y, 0.0), (x, y, top), 0.022, 0.018, 4))
        fa = a + (j() - 0.5) * 1.6
        ps += frond(fa, (0.55 + 0.2 * j()) * (1.0 - 0.3 * edge), 0.10, 0.12, (LEAF_L, LEAF), j, pairs=8, tip_mat=BARK if i % 2 else None, base=(x, y, top))
    return ps

def water_rocks(kind='a'):
    """rock_water_a: a mossy boulder half in fresh water (a pond's middle, a river's edge), 1.4 x 1.1 and 0.5 above
    the surface: the shore rocks' wet band and dark weed at the waterline, moss over its top instead of barnacles.
    b: a flat stepping-sized rock, 0.15 above the water; c: three small rocks together."""
    M_ = dict(weed=SEAWEED, crust_mat=MOSS, to_bed=True)
    if kind == 'b':
        return shore_stone(0.0, 0.0, 0.42, 0.32, WS + 0.15, 41, rot=15, crust_depth=0.08, **M_)
    if kind == 'c':
        return (shore_stone(-0.25, 0.0, 0.3, 0.25, WS + 0.28, 51, rot=30, crust_depth=0.1, **M_) + shore_stone(0.32, 0.18, 0.22, 0.18, WS + 0.18, 52, crust_depth=0.08, **M_)
                + shore_stone(0.1, -0.32, 0.18, 0.15, WS + 0.12, 53, crust=False, weed=SEAWEED, to_bed=True))
    return shore_stone(0.0, 0.0, 0.7, 0.55, WS + 0.5, 31, rot=-10, crust_depth=0.24, **M_)

def toadstool(x, y, h, r, seed, lean=(0.0, 0.0)):
    """One fly agaric: a pale stem with a ring, a red domed cap (r across its rim) with white flecks on top."""
    j = rnd(1600 + seed); tx, ty = x + lean[0] * h, y + lean[1] * h
    ps = [limb('bone.501', (x, y, 0.0), (tx, ty, h), r * 0.32, r * 0.24, 6),
          lathe('bone.501', [(0.0, r * 0.4), (0.03, r * 0.42)], 6, c=(x + lean[0] * h * 0.6, y + lean[1] * h * 0.6, h * 0.6)),
          lathe('red.501', [(0.0, r), (r * 0.25, r * 0.95), (r * 0.55, r * 0.7), (r * 0.75, r * 0.3)], 8, c=(tx, ty, h - r * 0.1))]
    for k in range(3 if r > 0.08 else 1):
        a = k * 2.1 + j(); d = r * 0.4 * j()
        ps.append(blob('bone.501', (tx + math.cos(a) * d, ty + math.sin(a) * d, h - r * 0.1 + r * 0.62), 0.028, seed=1650 + seed * 5 + k, sq=0.6))
    return ps

def mushrooms(kind='a'):
    """mushrooms_a: a cluster of fly agarics 0.5 across and 0.3 high, five red caps of three sizes and one going
    over (flat, leaning); b: bracket fungus on a short sawn stump, 0.5 across: four shelves in tiers."""
    if kind == 'b':
        ps = [lathe(BARK, [(0.0, 0.24), (0.06, 0.2), (0.38, 0.18)], 8), lathe(END, [(0.375, 0.165), (0.40, 0.165)], 8, grain=0)]
        for k, (a, z, w) in enumerate(((20, 0.10, 0.17), (60, 0.20, 0.13), (-30, 0.27, 0.11), (200, 0.15, 0.12))):
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); px, py = -sa, ca
            c = (ca * 0.19, sa * 0.19)
            pts = [(c[0] + px * w * u + ca * w * 0.75 * math.sqrt(max(0, 1 - u * u)), c[1] + py * w * u + sa * w * 0.75 * math.sqrt(max(0, 1 - u * u)), z + dz)
                   for u in (-1, -0.5, 0, 0.5, 1) for dz in (0.0, 0.035)] + [(c[0] - ca * 0.03 + px * w * u, c[1] - sa * 0.03 + py * w * u, z + dz) for u in (-1, 1) for dz in (0.0, 0.035)]
            ps.append(hull('gold.504' if k % 2 else 'bone.501', pts))
        return ps
    ps = []
    for k, (x, y, h, r, lean) in enumerate(((0.0, 0.0, 0.26, 0.12, (0, 0)), (0.16, 0.1, 0.18, 0.09, (0.1, 0.05)), (-0.14, 0.08, 0.15, 0.08, (-0.15, 0.05)),
                                            (0.06, -0.15, 0.12, 0.065, (0, -0.1)), (-0.06, -0.06, 0.08, 0.05, (0, 0)))):
        ps += toadstool(x, y, h, r, k, lean)
    ps.append(lathe('red.501', [(0.0, 0.11), (0.02, 0.1), (0.035, 0.05)], 8, c=(0.2, -0.12, 0.09)))     # one going over: flat
    ps.append(limb('bone.501', (0.17, -0.1, 0.0), (0.2, -0.12, 0.09), 0.03, 0.025, 5))
    return ps

def bush_leggy(seed=0):
    """bush_round_b: a leggy woodland shrub (hazel coppice, elder) 1.8 x 1.4 and 1.5 high: seven thin stems fanning
    out from one stool, bare below, carrying an uneven crown of leaf lumps lopsided to one side, gaps between."""
    j = rnd(1700 + seed); ps = [blob(BARK, (0.0, 0.0, 0.05), 0.16, seed=1701, sq=0.6, flat=0.0)]
    tops = []
    for i in range(7):
        a = i * 2.39996 + 0.3 * j(); rr = 0.35 + 0.4 * j(); h = 0.95 + 0.45 * j()
        t = (math.cos(a) * rr * 1.2 + 0.15, math.sin(a) * rr * 0.9, h)
        ps.append(limb(BARK, (math.cos(a) * 0.06, math.sin(a) * 0.06, 0.0), (t[0] * 0.55, t[1] * 0.55, h * 0.6), 0.04, 0.032, 5))
        ps.append(limb(BARK, (t[0] * 0.55, t[1] * 0.55, h * 0.6), t, 0.032, 0.022, 5)); tops.append(t)
    for i, t in enumerate(tops):
        for m in range(2):
            ps.append(blob(LEAF if (i + m) % 3 else LEAF_L, (t[0] + (j() - 0.5) * 0.25, t[1] + (j() - 0.5) * 0.25, t[2] - 0.1 * m + 0.05), 0.24 + 0.1 * j(), seed=1710 + i * 3 + m, sq=0.8))
    return ps

def bush_low(seed=0):
    """bush_round_c: a low, spreading shrub 2.0 x 1.5 and 0.7 high, wider than it is tall, flat-topped lumps
    sprawling out to one side."""
    j = rnd(1800 + seed); ps = []
    for i in range(9):
        a = i * 2.39996; d = 0.7 * math.sqrt((i + 0.5) / 9)
        x, y = math.cos(a) * d * 1.3 + 0.1, math.sin(a) * d
        ps.append(blob(LEAF if i % 3 else LEAF_L, (x, y, 0.32 - 0.12 * d), 0.36 + 0.08 * j(), seed=1810 + i, sq=0.55, flat=0.0))
    return ps

def thrift_cushion(x, y, r, seed, flowers=7, fmat='red.503'):
    """One sea-pink cushion: a dense low dome of grass-like leaves (r across) with pink pom-poms on short stalks."""
    j = rnd(1900 + seed)
    ps = [blob(IVY, (x, y, r * 0.35), r, seed=1910 + seed, sq=0.55, flat=0.0), blob(LEAF, (x + r * 0.2, y - r * 0.15, r * 0.45), r * 0.6, seed=1911 + seed, sq=0.55)]
    for k in range(flowers):
        a = k * 2.39996 + j(); d = r * 0.7 * math.sqrt(j()); h = r * 0.55 + 0.08 + 0.08 * j()
        fx, fy = x + math.cos(a) * d, y + math.sin(a) * d
        ps.append(limb(LEAF, (fx * 0.9 + x * 0.1, fy * 0.9 + y * 0.1, r * 0.4), (fx, fy, h), 0.016, 0.014, 4))
        ps.append(blob(fmat, (fx, fy, h + 0.03), 0.05 + 0.015 * j(), seed=1920 + seed * 20 + k, sq=0.9))
    return ps

def thrift(kind='a'):
    """thrift_a: sea pinks, one cushion 0.5 across and 0.25 high, for cliff tops, rock crevices and the machair;
    b: a drift of three cushions about 1.1 across."""
    if kind == 'b':
        return thrift_cushion(-0.3, 0.05, 0.24, 1, 7) + thrift_cushion(0.25, -0.15, 0.2, 2, 5) + thrift_cushion(0.15, 0.32, 0.16, 3, 4)
    return thrift_cushion(0.0, 0.0, 0.24, 0, 8)

# ---------------------------------------------------------------- trees to the interim tree rules (docs/design/trees.md)
# Real branching (here the kit oak's own trunk and limbs), foliage as a few irregular masses on their own leaf
# materials (CROWN, CROWN_L), so the leaf-card step can replace them wholesale; the masses' centres and radii go in
# the piece's notes as its crown ellipsoid.
CROWN, CROWN_L = 'grass.506', 'grass.507'
def blob_j(mat, c, r, seed=1, sq=1.0, jit=0.36):
    """An irregular convex mass: 40 directions, radii jittered by +-jit (the plain blob is +-18%)."""
    j = rnd(seed); pts = []
    for dx, dy, dz in SPIRAL:
        k = r * (1 - jit + 2 * jit * j()); pts.append((c[0] + dx * k, c[1] + dy * k, c[2] + dz * k * sq))
    return hull(mat, pts)


def tub_tree(kind='a'):
    """tree_tub_clipped_a: a clipped tree in a square timber tub, for pairs either side of an inn or hall door or
    along a terrace: a tub 0.7 square and 0.62 high, planked (wood.001, so its colourways repaint the tub alone),
    corner posts with ball finials, soil at the top; in it a clipped column, a slim cypress-like cone to 2.6
    (solid: a clipped shape reads as one smooth mass, docs/design/trees.md). b: a lollipop ball on a clear stem."""
    T, h, w, pw = 'wood.001', 0.62, 0.31, 0.05
    ps = [(T, (-w + 0.02, -w + 0.02, 0.04), (w - 0.02, w - 0.02, h - 0.04), None)]                      # the planked box
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * (w - pw), sy * (w - pw)
            ps.append((T, (cx - pw, cy - pw, 0.0), (cx + pw, cy + pw, h + 0.02), 'z'))                  # corner posts
            ps.append(lathe(T, [(0.0, 0.035), (0.03, 0.06), (0.08, 0.055), (0.11, 0.02)], 8, c=(cx, cy, h + 0.02)))   # ball finials
    for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)):                                                     # the rim, a little proud
        ps.append((T, (-w if sy else (w - 0.07 if sx > 0 else -w), -w if sx else (w - 0.07 if sy > 0 else -w), h - 0.06),
                      (w if sy else (w if sx > 0 else -w + 0.07), w if sx else (w if sy > 0 else -w + 0.07), h), None))
    ps.append(('dirt.502', (-w + 0.07, -w + 0.07, h - 0.08), (w - 0.07, w - 0.07, h - 0.03), None))       # soil
    if kind == 'b':
        ps.append(limb(BARK, (0.0, 0.0, h - 0.05), (0.0, 0.0, 1.5), 0.045, 0.035, 6))
        ps.append(lathe(IVY, [(1.42, 0.08), (1.52, 0.28), (1.68, 0.4), (1.9, 0.42), (2.1, 0.32), (2.24, 0.1)], 12))
    else:
        ps.append(lathe(IVY, [(h - 0.05, 0.12), (h + 0.05, 0.25), (1.1, 0.29), (1.7, 0.24), (2.2, 0.14), (2.6, 0.03)], 12))
    return ps

def bush_winter(hedge_=False):
    """Bare twigs in a low mass, snow lying on top."""
    if hedge_:
        ps = [blob(BARK, (x, 0.0, 0.45), 0.46, seed=40 + i, sq=0.95, flat=0.0) for i, x in enumerate((-0.65, -0.2, 0.25, 0.68))]
        ps += [blob(SNOW, (x + 0.05, 0.0, 0.86), 0.42, seed=60 + i, sq=0.35) for i, x in enumerate((-0.65, -0.2, 0.25, 0.68))]
        return ps
    ps = [blob(BARK, (x, y, z), r * 0.85, seed=10 + i, sq=0.85, flat=0.0) for i, (x, y, z, r) in enumerate([(0.0, 0.0, 0.5, 0.5), (0.4, 0.1, 0.4, 0.4), (-0.38, 0.12, 0.38, 0.4)])]
    return ps + [blob(SNOW, (0.0, 0.0, 0.82), 0.40, seed=20, sq=0.35), blob(SNOW, (0.38, 0.1, 0.66), 0.28, seed=21, sq=0.3)]

def stooks():
    """A stook: eight sheaves of grain stood leaning together in two rows, bound at the waist, for
    harvest stubble. About 0.9 x 0.6 x 1.0."""
    ps = []
    for i, (x, y) in enumerate([(-0.30, -0.14), (-0.10, -0.16), (0.10, -0.16), (0.30, -0.14), (-0.30, 0.14), (-0.10, 0.16), (0.10, 0.16), (0.30, 0.14)]):
        lean = (-x * 0.25, -y * 0.9)
        ps.append(lathe(HAY, [(0.0, 0.10), (0.35, 0.08), (0.55, 0.06), (0.95, 0.10)], 6, c=(x, y, 0), lean=lean, grain=3))
        ps.append(lathe('wood', [(0.52, 0.075), (0.58, 0.075)], 6, c=(x + lean[0] * 0.55, y + lean[1] * 0.55, 0), grain=0))
    return ps

def snow_tuft():
    return [blob(SNOW, (0.0, 0.0, 0.0), 0.32, seed=31, sq=0.35, flat=0.0)] + [blob(DRY, (0.08 * i - 0.08, 0.05, 0.10), 0.05, seed=32 + i, sq=2.2) for i in range(3)]

# ---------------------------------------------------------------- broadleaf trees (docs/design/trees.md)
# One skeleton per species, four builds (summer, autumn, spring, winter). The crown lobes are placed by hand; the
# branches grow into them by space colonisation (each twig reaches for the crown points nearest it, so limbs compete
# for the volume and the crown's shape comes out of the lobes), and the radii follow the pipe model (r^2.1 of a
# fork = the sum of its children's), down to twigs 1 px across. Foliage is clusters at the twig ends, on its own
# materials, so a card crown can replace it wholesale.
FOL, FOL_L, FOL_S = 'pine.508', 'grass.510', 'grass.511'            # summer body, lit top; spring's fresh green
FOL_A, FOL_AL = 'autumn.503', 'gold.506'                            # autumn russet, ochre
BIRCH_BARK, BLOOM, APPLE = 'bone.505', 'bone.506', 'red.504'         # birch bark, apple blossom, apples
MATS.update({FOL: 'vegetation/leaves', FOL_L: 'vegetation/leaves_light', FOL_S: 'vegetation/leaves', FOL_A: 'vegetation/leaves_autumn',
             FOL_AL: 'vegetation/leaves_autumn_light', BIRCH_BARK: 'vegetation/bark_birch', BLOOM: 'vegetation/blossom_white', APPLE: 'vegetation/petals_red'})
V = mathutils.Vector
TIP_R, PIPE = 0.017, 2.1

def colonise(lobes, stem, seed, n=320, step=0.3, kill=0.42, reach=1.5, up=0.0, jit=0.25, shell=0.45):
    """Grow a skeleton from the stem's top into the lobes [(centre, (rx, ry, rz))]. Returns nodes [(pos, parent)].
    shell: attractors are kept in the outer part of each lobe (|u| >= shell), so branches fill the crown's skin."""
    j = rnd(seed); vol = [rx * ry * rz for _, (rx, ry, rz) in lobes]; att = []
    for (c, (rx, ry, rz)), w in zip(lobes, vol):
        k = 0
        while k < round(n * w / sum(vol)):
            u = V((j() * 2 - 1, j() * 2 - 1, j() * 2 - 1))
            if shell <= u.length <= 1.0: att.append(V((c[0] + u.x * rx, c[1] + u.y * ry, c[2] + u.z * rz))); k += 1
    nodes = [(V(p), i - 1) for i, p in enumerate(stem)]
    best = [None] * len(att)                                         # each attractor's nearest node (index, distance)
    def near(lo):
        for a, p in enumerate(att):
            if p is None: continue
            for i in range(lo, len(nodes)):
                d = (nodes[i][0] - p).length
                if d < reach and (best[a] is None or d < best[a][1]): best[a] = (i, d)
    near(0)
    for _ in range(80):
        pull = {}
        for a, p in enumerate(att):
            if p is None or best[a] is None: continue
            i = best[a][0]; pull.setdefault(i, V((0, 0, 0))); pull[i] += (p - nodes[i][0]).normalized()
        if not pull: break
        lo = len(nodes)
        for i, d in sorted(pull.items()):
            d = d.normalized() + V((0, 0, up)) + V(((j() - 0.5) * jit, (j() - 0.5) * jit, (j() - 0.5) * jit))
            nodes.append((nodes[i][0] + d.normalized() * step, i))
        for a, p in enumerate(att):
            if p is not None and any((nodes[i][0] - p).length < kill for i in range(lo, len(nodes))): att[a] = None
        near(lo)
    return nodes

def radii(nodes, scale=1.0):
    """Pipe-model radius at each node, from TIP_R at the tips."""
    kids = [[] for _ in nodes]
    for i, (_, p) in enumerate(nodes):
        if p >= 0: kids[p].append(i)
    r = [0.0] * len(nodes)
    for i in reversed(range(len(nodes))):
        r[i] = TIP_R if not kids[i] else sum(r[k] ** PIPE for k in kids[i]) ** (1 / PIPE)
    return [TIP_R + (x - TIP_R) * scale for x in r], kids   # scale thickens limbs and trunk, never the twigs

def sides(r): return 8 if r > 0.14 else 6 if r > 0.06 else 4 if r > 0.03 else 3

def branches(nodes, r, kids, mat, merge=0.985):
    """A limb hull per run of nodes: straight-ish single-child runs are joined into one hull, so a twig is a few
    hulls, not one per growth step."""
    ps = []
    def run(i):
        for k in kids[i]:
            a, b = i, k
            while len(kids[b]) == 1:                                  # follow a straight single-child run
                c = kids[b][0]
                if (nodes[b][0] - nodes[a][0]).normalized().dot((nodes[c][0] - nodes[b][0]).normalized()) < merge or r[a] > 0.06: break
                b = c
            ps.append(limb(mat, tuple(nodes[a][0]), tuple(nodes[b][0]), r[a] if a == i else r[k], r[b], sides(r[a])))
            stack.append(b)
    stack = [0]
    while stack: run(stack.pop())
    return ps

def stump_roots(mat, r, n, seed):
    """A stump's buttresses: short and thick, from low on its side (0.2) into the ground just past its foot."""
    j = rnd(seed); ps = []
    for k in range(n):
        a = k * 2 * math.pi / n + j() * 0.5; L = r * (1.45 + 0.35 * j())
        ps.append(limb(mat, (math.cos(a) * r * 0.75, math.sin(a) * r * 0.75, 0.16 + 0.06 * j()), (math.cos(a) * L, math.sin(a) * L, -0.03), r * 0.32, r * 0.12, 5))
    return ps

def flare(mat, r0, roots, seed, c=(0.0, 0.0)):
    """Root flare: a turned foot and `roots` buttresses running out and down into the ground."""
    j = rnd(seed); ps = [lathe(mat, [(0.0, r0 * 1.55), (0.22, r0 * 1.15), (0.5, r0 * 1.0)], 8, c=(c[0], c[1], 0))]
    for k in range(roots):
        a = k * 2 * math.pi / roots + j() * 0.6; L = r0 * (2.0 + 1.2 * j())
        ps.append(limb(mat, (c[0] + math.cos(a) * r0 * 0.5, c[1] + math.sin(a) * r0 * 0.5, 0.45 + 0.2 * j()),
                       (c[0] + math.cos(a) * L, c[1] + math.sin(a) * L, -0.03), r0 * 0.42, r0 * 0.12, 5))
    return ps

def tips(nodes, kids): return [i for i in range(len(nodes)) if not kids[i]]

def clusters(nodes, kids, d=0.6, keep=1.0, seed=0, upto=None):
    """Leaf cluster centres: the twig tips gathered greedily, highest first, into clumps d apart; each centre is
    the mean of the tips it took. keep < 1 drops some (autumn's thinning)."""
    j = rnd(seed + 77); left = sorted([i for i in tips(nodes, kids) if upto is None or i < upto], key=lambda i: -nodes[i][0].z); out = []
    while left:
        i = left[0]; grp = [k for k in left if (nodes[k][0] - nodes[i][0]).length < d]
        left = [k for k in left if k not in grp]
        c = sum((nodes[k][0] for k in grp), V((0, 0, 0))) / len(grp)
        if j() < keep: out.append((c, len(grp)))
    return out

def core(mat, lobes, k, seed):
    """The crown's inner mass: one jittered ellipsoid per lobe at k of its size, so the gaps between clusters
    show leaf shadow, not sky, and the clusters read as the broken edge of one crown."""
    ps = []
    for i, (c, (rx, ry, rz)) in enumerate(lobes):
        j = rnd(seed * 31 + i); ps.append(hull(mat, [(c[0] + dx * rx * k * (0.85 + 0.3 * j()), c[1] + dy * ry * k * (0.85 + 0.3 * j()), c[2] + dz * rz * k * (0.85 + 0.3 * j())) for dx, dy, dz in DIRS]))
    return ps

def foliage(cl, crown, mats, R=0.5, seed=0, sq=0.78, cap=0.6):
    """A hull per cluster, sized by how many tips it gathered. mats(i, h, j) picks (body, lit) for the cluster;
    h is its height in the crown (0 bottom, 1 top). Clusters in the upper part take a lit cap from their top points,
    lit by the crown's height, not each its own way: the low ones stay dark."""
    (cx, cy, cz), (rx, ry, rz) = crown; j = rnd(seed + 900); ps = []
    for i, (c, n) in enumerate(cl):
        h = max(0.0, min(1.0, (c.z - (cz - rz)) / (2 * rz)))
        rr = R * (0.7 + 0.12 * min(n, 5)) * (0.85 + 0.3 * j())
        body_m, lit_m = mats(i, h, j)
        body = blob(body_m, tuple(c), rr, seed=seed * 100 + i, sq=sq)
        jj = rnd(seed * 100 + i + 5000)
        body = hull(body_m, [(c.x + (p[0] - c.x) * (0.8 + 0.4 * jj()), c.y + (p[1] - c.y) * (0.8 + 0.4 * jj()), p[2]) for p in body[2]])
        ps.append(body)
        if lit_m and h > cap:
            top = [p for p in body[2] if p[2] >= c.z + rr * sq * 0.25]
            if len(top) >= 4: ps.append(hull(lit_m, [(c.x + (p[0] - c.x) * 0.88, c.y + (p[1] - c.y) * 0.88, p[2] + 0.04) for p in top]))
    return ps

def summer_mats(i, h, j): return (FOL, FOL_L)
def spring_mats(i, h, j): return (FOL_S, FOL_L)
def autumn(mix):
    """Autumn clusters: mix = (russet, ochre, green) shares; the rest are russet with an ochre top."""
    a, b, c = mix
    def mats(i, h, j):
        x = j()
        return (FOL_A, None) if x < a else (FOL_AL, None) if x < a + b else (FOL, None) if x < a + b + c else (FOL_A, FOL_AL)
    return mats

SEASONS = ('summer', 'autumn', 'spring', 'winter')
TREES = {}
def skeleton(kind):
    """One skeleton per species, cached: (nodes, radii, kids, crown ellipsoid, strands). A species may add
    drooping twig ends (droop) or weeping strands hung from its outer clusters (weep), before the radii are taken."""
    if kind in TREES: return TREES[kind]
    S = SPECIES.get(kind) or DEAD
    nodes = colonise(S['lobes'], S['stem'], S['seed'], **S.get('grow', {}))
    kids = [[] for _ in nodes]
    for i, (_, p) in enumerate(nodes):
        if p >= 0: kids[p].append(i)
    j = rnd(S['seed'] + 400); strands = []; n0 = len(nodes) if S.get('weep') else None   # leaf clusters stay off the strands' ends
    if S.get('droop'):                                               # birch: each twig end hangs a short pendulous tip
        for i in [i for i in range(len(nodes)) if not kids[i] and nodes[i][1] >= 0]:
            d = nodes[i][0] - nodes[nodes[i][1]][0]
            nodes.append((nodes[i][0] + V((d.x * 0.6, d.y * 0.6, -S['droop'] * (0.7 + 0.6 * j()))), i))
    if S.get('weep'):                                                # willow: strands from the outer clusters down to near the ground
        lo, top = S['weep']; ends = [k for k in range(len(nodes)) if not kids[k]]
        for c, n in clusters(nodes, kids, 0.5, seed=S['seed'] + 3):
            i = min(ends, key=lambda k: (nodes[k][0] - c).length)
            p0 = nodes[i][0]; out = V((p0.x, p0.y, 0)); out = out.normalized() if out.length > 0.01 else V((1, 0, 0))
            if (p0.z < top - 0.9 and V((p0.x, p0.y, 0)).length < 1.0): continue   # strands hang from the crown's skin only
            end = lo + (p0.z - lo) * 0.25 * j() + 0.5 * j(); prev = i; pts = [p0]
            for t in (0.2, 0.45, 0.72, 1.0):
                q = p0 + out * (0.35 * math.sin(t * math.pi * 0.8) + 0.12) + V(((j() - 0.5) * 0.12, (j() - 0.5) * 0.12, -(p0.z - end) * t))
                nodes.append((q, prev)); prev = len(nodes) - 1; pts.append(q)
            strands.append(pts)
    r, kids = radii(nodes, S.get('scale', 1.0))
    lo = [min(c[i] - rr[i] for c, rr in S['lobes']) for i in range(3)]; hi = [max(c[i] + rr[i] for c, rr in S['lobes']) for i in range(3)]
    crown = (tuple((a + b) / 2 for a, b in zip(lo, hi)), tuple((b - a) / 2 for a, b in zip(lo, hi)))
    TREES[kind] = (nodes, r, kids, crown, strands, n0); return TREES[kind]

def curtain(mat, pts, w, seed):
    """A willow strand's leaves: one long, narrow hull down the strand, wider at the top and ragged."""
    j = rnd(seed); out = []
    for k, p in enumerate(pts[1:]):
        ww = w * (1.0 - 0.45 * k / len(pts))
        for a in range(4):
            t = a * math.pi / 2 + j(); out.append((p.x + math.cos(t) * ww * (0.7 + 0.5 * j()), p.y + math.sin(t) * ww * (0.7 + 0.5 * j()), p.z + (j() - 0.5) * 0.1))
    return hull(mat, out)

def fruit(cl, mat, n, R, seed, ground=0):
    """Apples on the clusters' lower outer skin, and `ground` windfalls round the foot."""
    j = rnd(seed); ps = []
    for i, (c, _) in enumerate(cl):
        if j() > n: continue
        a = j() * 2 * math.pi; ps.append(blob(mat, (c.x + math.cos(a) * R * 0.8, c.y + math.sin(a) * R * 0.8, c.z - R * 0.35), 0.075, seed=seed + i, sq=0.9))
    for k in range(ground):
        a = j() * 2 * math.pi; d = 0.6 + 1.3 * j(); ps.append(blob(mat, (math.cos(a) * d, math.sin(a) * d, 0.06), 0.075, seed=seed + 300 + k, sq=0.8, flat=0.0))
    return ps

def blossom_mats(i, h, j): return (BLOOM, None) if j() < 0.72 else (FOL_S, None)

def stem(pts):
    """A trunk's spine: points (x, y, z) every ~0.3 up to its top, interpolated so the skeleton's radii flow down it."""
    out = []
    for a, b in zip(pts, pts[1:]):
        n = max(1, round((V(b) - V(a)).length / 0.3))
        out += [tuple(a[k] + (b[k] - a[k]) * t / n for k in range(3)) for t in range(n)]
    return out + [pts[-1]]

SPECIES = {
    # oak: a short stout trunk that forks low into heavy crooked limbs, a broad crown of a few lobes, wider than tall
    'oak': dict(seed=11, bark=BARK, roots=5, stem=stem([(0, 0, 0), (0.08, -0.05, 1.1), (0.02, 0.06, 2.0)]),
                lobes=[((0.0, 0.0, 4.0), (1.5, 1.4, 1.2)), ((-1.3, 0.5, 3.3), (1.15, 1.05, 0.95)), ((1.35, -0.4, 3.45), (1.15, 1.1, 1.0)),
                       ((0.3, 1.25, 3.2), (0.9, 0.85, 0.85)), ((-0.3, -1.2, 3.25), (0.95, 0.85, 0.85)), ((0.5, 0.2, 4.85), (0.9, 0.85, 0.6))],
                grow=dict(n=300, step=0.3, jit=0.55, kill=0.42, reach=1.6), R=0.62, d=0.62, scale=1.7, autumn=(0.55, 0.3, 0.05), place=['field', 'hedgerow', 'wood', 'green', 'wood_edge'],
                notes=dict(summer='A broad oak, about 5.5 across and 5.4 high: a short stout trunk with a flared, rooted foot, forking low into crooked limbs under a broad crown of dark green clusters, lit on top.',
                           autumn='The oak in autumn: russet and ochre clusters with a little green left, the crown thinned to about 70%, so limbs show through.',
                           spring='The oak in spring: smaller clusters of fresh bright green, the limbs showing between them.',
                           winter='The oak in winter: the bare branches, from the trunk down to 1 px twigs.')),
    # birch: a slim pale trunk, a narrow oval crown of small light clusters, its twig ends hanging
    'birch': dict(seed=23, bark=BIRCH_BARK, foot=GREY_BARK, roots=3, stem=stem([(0, 0, 0), (0.1, 0.0, 1.5), (0.05, 0.08, 3.0), (0.18, 0.05, 4.4)]),
                  lobes=[((0.1, 0.0, 4.9), (1.05, 1.0, 1.5)), ((0.25, 0.1, 6.5), (0.75, 0.7, 0.95)), ((-0.45, 0.3, 3.9), (0.75, 0.7, 0.8)), ((0.6, -0.35, 4.2), (0.75, 0.7, 0.8)),
                         ((-0.15, 0.2, 3.1), (0.65, 0.6, 0.6))],
                  grow=dict(n=260, step=0.28, jit=0.35, kill=0.38, reach=1.4, up=0.15), droop=0.3, R=0.34, d=0.42, scale=1.2, core=0.68, cap=0.45, autumn=(0.2, 0.68, 0.05),
                  place=['wood', 'wood_edge', 'heath', 'clearing'],
                  notes=dict(summer='A silver birch, about 2.8 across and 7.1 high: a slim white trunk with dark lenticels, grey and fissured at the foot, a narrow oval crown of small light clusters, its twig ends hanging.',
                             autumn='The birch in autumn: thinned yellow clusters with a little russet, the white limbs showing through.',
                             spring='The birch in spring: small fresh green clusters, sparse.',
                             winter='The birch in winter: the pale limbs and their hanging twigs.')),
    # willow: a short leaning trunk, a low dome of limbs, curtains of leaf strands falling almost to the ground
    'willow': dict(seed=37, bark=GREY_BARK, roots=5, stem=stem([(0, 0, 0), (0.2, 0.05, 0.9), (0.45, 0.1, 1.8)]),
                   lobes=[((0.3, 0.0, 3.6), (1.9, 1.8, 1.0)), ((0.5, 0.2, 4.4), (1.2, 1.1, 0.65)), ((-0.6, -0.3, 3.2), (1.0, 0.9, 0.7))],
                   grow=dict(n=260, step=0.3, jit=0.4, kill=0.4, reach=1.6, up=0.25), weep=(0.7, 4.8), weep_w=0.15, sway_y=0.5, R=0.48, d=0.55, scale=1.6, core=0.7, cap=0.65, autumn=(0.15, 0.72, 0.05),
                   place=['riverbank', 'pond_edge', 'green', 'water_meadow'],
                   notes=dict(summer='A weeping willow, about 4.5 across and 5.1 high: a short leaning grey trunk, a low dome of limbs and curtains of narrow leaf strands falling to about 1 above the ground.',
                              autumn='The willow in autumn: thinned yellow and russet strands.',
                              spring='The willow in spring: fresh pale-green strands.',
                              winter='The willow in winter: the bare dome of limbs with long thin twigs hanging from it.')),
    # apple: a short crooked trunk and a low, wide crown of crooked limbs, for orchards
    'apple': dict(seed=53, bark=BARK, roots=3, stem=stem([(0, 0, 0), (0.12, -0.05, 0.6), (0.05, 0.05, 1.1)]),
                  lobes=[((0.0, 0.0, 2.5), (1.6, 1.5, 0.9)), ((0.5, -0.3, 2.95), (0.95, 0.9, 0.6)), ((-0.7, 0.45, 2.25), (0.95, 0.85, 0.6))],
                  grow=dict(n=220, step=0.26, jit=0.7, kill=0.36, reach=1.4, up=-0.05), R=0.45, d=0.5, scale=1.5, core=0.7, cap=0.6, autumn=(0.35, 0.5, 0.06),
                  place=['orchard', 'garden', 'yard'],
                  notes=dict(summer='An apple tree, about 3.6 across and 3.6 high: a short crooked trunk under a low, wide crown, a few green apples showing. Set in rows 4-5 apart for an orchard.',
                             autumn='The apple tree in autumn: yellowing, thinned leaves, red apples on the branches and a few windfalls round the foot.',
                             spring='The apple tree in blossom: white flower clusters among fresh green.',
                             winter='The apple tree in winter: the bare crooked limbs.')),
}

# a dead oak struck by lightning: the twigs long gone, limbs snapped to splintered ends, the trunk split from the
# top with a pale scar down one side, grey dead wood
DEAD = dict(seed=71, bark=GREY_BARK, roots=5, stem=stem([(0, 0, 0), (0.1, 0.05, 1.2), (0.0, 0.1, 2.4), (0.15, 0.0, 3.3)]),
            lobes=[((0.0, 0.0, 4.3), (1.2, 1.1, 0.9)), ((-1.5, 0.4, 3.4), (1.0, 0.9, 0.8)), ((1.6, -0.3, 3.7), (1.0, 0.9, 0.8)), ((0.2, 1.3, 3.2), (0.8, 0.7, 0.7)),
                   ((-0.3, -1.4, 3.6), (0.8, 0.8, 0.7))],
            grow=dict(n=220, step=0.32, jit=0.7, kill=0.45, reach=1.8), scale=1.9)
def dead_tree():
    nodes, r, kids, crown, _, _ = skeleton('dead'); j = rnd(7100)
    n_tips = [0] * len(nodes)                                         # prune to the limbs: keep what carried 3 or more twigs
    for i in reversed(range(len(nodes))):
        n_tips[i] = max(1, sum(n_tips[k] for k in kids[i]))
    keep = [n_tips[i] >= 3 for i in range(len(nodes))]
    kids2 = [[k for k in ks if keep[k]] for ks in kids]
    ps = flare(GREY_BARK, r[0], 5, 71) + branches(nodes, r, kids2, GREY_BARK)
    for i in range(1, len(nodes)):                                    # a splintered end on every snapped limb
        if keep[i] and not kids2[i] and nodes[i][1] >= 0:
            p, d = nodes[i][0], (nodes[i][0] - nodes[nodes[i][1]][0]).normalized(); rr = r[i]
            for k in range(3):
                a = k * 2.1 + j(); o = V((math.cos(a) * rr * 0.6, math.sin(a) * rr * 0.6, 0))
                ps.append(hull(END, [tuple(p + o + V(((j() - 0.5) * rr, (j() - 0.5) * rr, (j() - 0.5) * rr))) for _ in range(3)] + [tuple(p + o + d * (0.08 + 0.12 * j()))]))
    top = V(DEAD['stem'][-1]); rt = r[len(DEAD['stem']) - 1]
    for k, (dx, dy, h) in enumerate(((0.12, -0.05, 0.75), (-0.1, 0.06, 0.45), (0.02, 0.12, 0.6))):   # the split top: pale shards standing up
        b = top + V((dx, dy, -0.1)); ps.append(hull(END, [tuple(b + V((math.cos(a) * rt * 0.5, math.sin(a) * rt * 0.5, 0))) for a in (0, 2.1, 4.2)] + [tuple(b + V((dx * 1.5, dy * 1.5, h)))]))
    for z0, z1 in ((0.5, 3.4),):                                      # the scar: a pale strip down the +Y side, charred at its edges
        n = 6
        for k in range(n):
            za, zb = z0 + (z1 - z0) * k / n, z0 + (z1 - z0) * (k + 1) / n
            def side(z, w, out):
                c = [p for p, _ in [(nodes[i][0], 0) for i in range(len(DEAD['stem']))] if abs(p.z - z) < 0.31][0]; rr = r[0] * (1.0 - z / 6) * 0.98
                return [(c.x + w, c.y + rr + out, z), (c.x - w, c.y + rr + out, z), (c.x + w * 1.4, c.y + rr * 0.7, z), (c.x - w * 1.4, c.y + rr * 0.7, z)]
            w = 0.07 + 0.03 * math.sin(k * 1.7)
            ps.append(hull('ink', side(za, w + 0.035, 0.0) + side(zb, w + 0.035, 0.0)))
            ps.append(hull(END, side(za, w, 0.015) + side(zb, w, 0.015)))
    return ps

def broadleaf(kind, season='summer'):
    nodes, r, kids, crown, strands, n0 = skeleton(kind); S = SPECIES[kind]
    ps = flare(S.get('foot', S['bark']), r[0], S['roots'], S['seed']) + branches(nodes, r, kids, S['bark'])
    if season == 'winter': return ps
    k, R, d, sd, cap = S.get('core', 0.72), S['R'], S['d'], S['seed'], S.get('cap', 0.6)
    keep, body, kc, kr, mats = {'summer': (1.0, FOL, k, R, summer_mats), 'spring': (0.9, FOL_S, k * 0.8, R * 0.85, spring_mats),
                                'autumn': (0.7, FOL_AL if S['autumn'][1] > S['autumn'][0] else FOL_A, k * 0.55, R * 0.95, autumn(S['autumn']))}[season]
    if kind == 'apple' and season == 'spring': kc, kr, mats = k * 0.75, R * 0.55, blossom_mats
    cl = clusters(nodes, kids, d * (0.62 if mats is blossom_mats else 1.0), keep=keep, seed=sd, upto=n0)
    ps += core(body, S['lobes'], kc, sd) + foliage(cl, crown, mats, kr, sd + SEASONS.index(season), cap=cap)
    j = rnd(sd + 700)
    for i, st in enumerate(strands):                                  # willow curtains, thinned like the crown in autumn
        if j() < keep: ps.append(curtain((FOL_AL if j() < 0.75 else FOL_A) if season == 'autumn' else body, st, S['weep_w'], sd * 10 + i))
    if kind == 'apple' and season in ('summer', 'autumn'):
        ps += fruit(cl, APPLE if season == 'autumn' else FOL_L, 0.45 if season == 'autumn' else 0.25, kr, sd + 50, 5 if season == 'autumn' else 0)
    return ps

def meta():
    G = ['street', 'yard', 'wall_base']
    M = {
        'bush_round_a': {'attach': G, 'cluster': ['yard']},
        'bush_hedge_a': {'attach': G, 'cluster': ['yard'], 'note': 'A clipped clump 2.4 long along X.'},
        'rock_a': {'attach': ['yard', 'street'], 'cluster': ['yard'], 'note': 'A boulder with a moss cap and a smaller stone beside it.'},
        'tuft_grass_a': {'attach': G, 'cluster': ['yard']},
        'heap_sacks_a': {'attach': G, 'cluster': ['cellar', 'market', 'yard'], 'note': 'Five sacks, three below and two across them.'},
        'heap_hay_a': {'attach': G, 'cluster': ['yard'], 'note': 'Three bales, two below and one across.'},
        'heap_logs_a': {'attach': G, 'cluster': ['yard'], 'note': 'Logs along X in a 4-3-2 pile on two chocks.'},
    }
    WATER = {'attach': ['water'], 'cluster': ['water'], 'origin': 'at ground level (y 0), as the harbour pieces: the water surface is at -0.30, its bed at -0.60'}
    # lily pads: each pad turns a few degrees now and then about its own centre (the rig has no bob kind yet; shift is the nearest)
    # each pad bobs on its own (kind bob: up a pixel and back, never under the surface), out of step with the others
    pad_loop = lambda pads: [dict(kind='bob', pivot=[x, WS, -y], amp=1, freq=0.10 + 0.025 * i, box=[x - R - 0.05, WS - 0.05, -y - R - 0.05, x + R + 0.05, WS + 0.2, -y + R + 0.05])
                             for i, (x, y, R, _, _) in enumerate(pads)]
    M['lily_pad_a'] = dict(WATER, place=['pond_mid', 'pond_deep', 'river_slow'], variants=['lily_pad_a', 'lily_pad_b', 'lily_pad_c'], loop=pad_loop(LILY_PADS['a']),
                           note='Five floating pads 0.2-0.45 across, flat on the surface, each with its notch and a darker rim. More than 0.6 from the shore; never on fast rivers.')
    M['lily_pad_b'] = dict(WATER, place=['pond_mid', 'pond_deep', 'river_slow'], variant_of='lily_pad_a', loop=pad_loop(LILY_PADS['a']), note='As lily_pad_a with a pink-white water lily.')
    M['lily_pad_c'] = dict(WATER, place=['pond_mid', 'pond_deep', 'river_slow'], variant_of='lily_pad_a', loop=pad_loop(LILY_PADS['c']), note='A single big pad, 0.7 across.')
    RS = lambda y: dict(kind='sway', pivot=[0, y, 0], axis='wind', amp=3, freq=0.35)
    M['reeds_water_a'] = dict(WATER, place=['pond_edge', 'river_edge', 'shallows'], variants=['reeds_water_a', 'reeds_water_b'], sway=RS(WS),
                              note='Reeds and bulrushes standing in shallow water off the bank, rooted on the bed and rising 1.0-1.5. Scatter a few along a bank so the shoreline is not a straight fringe.')
    M['reeds_water_b'] = dict(WATER, place=['pond_edge', 'river_edge', 'shallows'], variant_of='reeds_water_a', sway=RS(WS), note='A smaller clump, about 0.6 across and 0.9 tall.')
    M['reeds_water_a_winter'] = dict(WATER, place=['pond_edge', 'river_edge', 'shallows'], variant_of='reeds_water_a', season='winter', sway=RS(WS), note='Dry, bleached reeds with their brown heads.')
    M['tree_tub_clipped_a'] = {'attach': ['beside_door', 'street', 'yard'], 'cluster': ['yard'], 'place': ['inn_door', 'hall_door', 'terrace'], 'variants': ['tree_tub_clipped_a', 'tree_tub_clipped_b'],
                               'note': 'A clipped column (a slim cypress-like cone) to 2.6 in a square timber tub 0.7 with corner finials. Set in pairs either side of an inn or hall door, or along a terrace. Thin, so not an occluder; solid, as clipped shapes stay (docs/design/trees.md).'}
    M['tree_tub_clipped_b'] = {'attach': ['beside_door', 'street', 'yard'], 'cluster': ['yard'], 'place': ['inn_door', 'hall_door', 'terrace'], 'variant_of': 'tree_tub_clipped_a',
                               'note': 'A lollipop: a clipped ball 0.85 across on a clear stem, to 2.25, in the same tub.'}
    M['thrift_a'] = {'attach': G, 'cluster': ['yard'], 'place': ['cliff_top', 'rock_crevice', 'machair'], 'variants': ['thrift_a', 'thrift_b'],
                     'note': 'Sea pinks: a cushion of grass-like leaves 0.5 across and 0.25 high with pink pom-pom flowers. For cliff tops, rock crevices and the machair.'}
    M['thrift_b'] = {'attach': G, 'cluster': ['yard'], 'place': ['cliff_top', 'machair'], 'variant_of': 'thrift_a', 'note': 'A drift of three cushions, about 1.1 across.'}
    M['bush_round_b'] = {'attach': G, 'cluster': ['yard'], 'place': ['forest', 'hedgerow', 'yard'], 'variant_of': 'bush_round_a', 'note': 'A leggy woodland shrub (hazel coppice, elder), 1.8 x 1.4 and 1.5 high: thin stems bare below an uneven, lopsided crown.'}
    M['bush_round_c'] = {'attach': G, 'cluster': ['yard'], 'place': ['forest', 'yard', 'path_edge'], 'variant_of': 'bush_round_a', 'note': 'A low, spreading shrub, 2.0 x 1.5 and 0.7 high.'}
    M['mushrooms_a'] = {'attach': ['yard', 'wall_base'], 'cluster': ['yard'], 'place': ['forest', 'tree_foot', 'log'], 'variants': ['mushrooms_a', 'mushrooms_b'],
                        'note': 'A cluster of fly agarics, 0.5 across and 0.3 high: red caps with white flecks. Small detail at tree feet and beside fallen logs.'}
    M['mushrooms_b'] = {'attach': ['yard', 'wall_base'], 'cluster': ['yard'], 'place': ['forest', 'tree_foot'], 'variant_of': 'mushrooms_a', 'note': 'Bracket fungus in tiers on a short sawn stump, 0.5 across and 0.4 high.'}
    RW = {'attach': ['water'], 'cluster': ['water'], 'place': ['pond_mid', 'river_edge'], 'origin': 'at ground level (y 0), as the harbour pieces and rock_shore_*: the water surface is at -0.30 and the rock stands on its bed at -0.60, so place it at y 0 in a water cell'}
    M['rock_water_a'] = dict(RW, variants=['rock_water_a', 'rock_water_b', 'rock_water_c'], note='A mossy boulder half in fresh water, 1.4 x 1.1, 0.5 above the surface: a wet dark band and weed at the waterline, moss over its top.')
    M['rock_water_b'] = dict(RW, variant_of='rock_water_a', note='A flat stepping-sized rock, 0.8 x 0.6, 0.15 above the water.')
    M['rock_water_c'] = dict(RW, variant_of='rock_water_a', note='Three small rocks together.')
    BK = {'attach': ['yard', 'field', 'wall_base'], 'cluster': ['yard'], 'place': ['heath', 'old_field', 'ruin'], 'sway': dict(kind='sway', pivot=[0, 0.1, 0], axis='wind', amp=2, freq=0.3)}
    M['bracken_coastal_a'] = dict(BK, variants=['bracken_coastal_a', 'bracken_coastal_b'], note='Bracken on a coastal heath: a spreading patch about 2.0 across, knee high, near-flat fronds held out on upright stalks, green with rust-brown tips. Swallows old fields and ruin walls. The woodland fern is fern_a.')
    M['bracken_coastal_b'] = dict(BK, variant_of='bracken_coastal_a', note='A single clump, about 1.0 across.')
    LK = {'attach': ['yard', 'field', 'wall_base'], 'cluster': ['yard'], 'place': ['cliff_ledge', 'machair', 'churchyard'], 'sway': dict(kind='sway', pivot=[0, 0.1, 0], axis='wind', amp=3, freq=0.32)}
    M['larkspur_a'] = dict(LK, variants=['larkspur_a', 'larkspur_b', 'larkspur_c'], note='Blue larkspur in flower, 0.9 across and 1.1 high: tall spikes of deep and pale blue florets, two gone to seed. For cliff ledges, the machair behind the beaches and the churchyard.')
    M['larkspur_b'] = dict(LK, variant_of='larkspur_a', note='A smaller clump, six spikes.')
    M['larkspur_c'] = dict(LK, variant_of='larkspur_a', note='A sparse ledge clump: three short spikes.')
    M['bramble_a'] = {'attach': ['yard', 'field', 'wall_base'], 'cluster': ['yard'], 'place': ['forest', 'ruin', 'hedgerow'], 'variants': ['bramble_a', 'bramble_b'],
                      'note': 'A low, irregular bramble thicket about 2.2 x 1.6 and 1.0 high: arching canes, dark leaves, blackberries. Undergrowth that blocks walking.'}
    M['bramble_b'] = {'attach': ['yard', 'field', 'wall_base'], 'cluster': ['yard'], 'place': ['forest', 'ruin', 'hedgerow'], 'variant_of': 'bramble_a', 'note': 'A smaller clump, for a ruin\'s corners and wall feet.'}
    FERN = {'attach': ['yard', 'field', 'wall_base'], 'cluster': ['yard'], 'place': ['forest', 'tree_foot', 'path_edge']}
    M['fern_a'] = dict(FERN, variants=['fern_a', 'fern_b', 'fern_c', 'fern_d'], sway=dict(kind='sway', pivot=[0, 0.05, 0], axis='wind', amp=3, freq=0.3),
                       note='A clump of woodland fern, 1.0 across and 0.7 high: fronds arching out and over from one crown. Forest ground cover at tree feet and path edges.')
    M['fern_b'] = dict(FERN, variant_of='fern_a', sway=M['fern_a']['sway'], note='Small, about 0.6 across.')
    M['fern_c'] = dict(FERN, variant_of='fern_a', sway=M['fern_a']['sway'], note='Tall, about 1.4 across and 1.0 high.')
    M['fern_d'] = dict(FERN, variant_of='fern_a', sway=M['fern_a']['sway'], note='Unfurling in spring: four of its fronds still curled into fiddleheads.')
    M['log_fallen_a'] = {'attach': ['yard', 'field'], 'cluster': ['yard'], 'place': ['forest', 'clearing'], 'variants': ['log_fallen_a', 'log_fallen_b', 'log_fallen_c'],
                         'note': 'A fallen trunk 4.5 along X, 0.75 thick, its root plate standing up at -X and a broken end at +X; moss along its top. Solid along its length: block its footprint. Sit on it in a clearing.'}
    M['log_fallen_c'] = {'attach': ['yard', 'field'], 'cluster': ['yard'], 'place': ['forest', 'clearing', 'path_edge'], 'variant_of': 'log_fallen_a',
                         'note': 'A long fallen trunk, about 8 along X with its root plate and branches, 0.9 thick at its root plate (-X) tapering to 0.5 at its broken crown end (+X): limbs broken off short along it, '
                                 'two dead side branches forking near the crown end, moss along its top. Solid along its length: block its footprint. Lay it across a path edge or a clearing.'}
    SM = {'attach': ['yard', 'field'], 'cluster': ['yard'], 'place': ['forest', 'clearing', 'wood_edge', 'woodyard'], 'variants': ['tree_stump_cut_a', 'tree_stump_axe_a', 'tree_stump_mossy_a']}
    M['tree_stump_cut_a'] = dict(SM, note='A freshly felled stump, 0.7 across and 0.5 high: a level saw cut of pale end grain, buttress roots running into the ground, wood chips round it. Sit on it; block its footprint.')
    M['tree_stump_axe_a'] = dict(SM, variant_of='tree_stump_cut_a', variants=None, note='The fresh stump with an axe left in it, buried blade-down in the cut, its haft angled up along +X. For a woodcutter\'s clearing.')
    M['tree_stump_mossy_a'] = dict(SM, variant_of='tree_stump_cut_a', variants=None, place=['forest', 'clearing'],
                                   note='An old stump, 0.9 across and up to 0.75 high: grey bark, its top rotted into jagged shards round a dark hollow, moss over it, three toadstools at its foot.')
    for k in ('tree_stump_axe_a', 'tree_stump_mossy_a'): M[k].pop('variants')
    M['tree_dead_struck_a'] = {'attach': ['yard', 'field'], 'cluster': ['yard'], 'place': ['heath', 'field', 'wood_edge', 'ruin', 'hilltop'],
                               'sway': dict(kind='lean', pivot=[0, 2.4, 0], amp=1, freq=0.15, box=[-2.6, 2.4, -2.2, 2.6, 5.4, 2.2]),
                               'note': 'A dead oak struck by lightning, about 4 across and 4.9 high: grey dead wood, no twigs, every limb snapped to a splintered end, the trunk split at the top into pale shards '
                                       'with a scar charred at its edges running down its +Y side. A landmark for a heath, a field corner or a ruin; it reads in every season.'}
    M['log_fallen_b'] = {'attach': ['yard', 'field'], 'cluster': ['yard'], 'place': ['forest', 'clearing'], 'variant_of': 'log_fallen_a', 'note': 'A short length (2.5 along X), hollow at its sawn -X end, broken at +X.'}
    M['grass_tall_a'] = {'attach': G, 'cluster': ['yard'], 'place': ['wall_foot', 'verge', 'ruin'], 'note': 'Long seeding grass and weeds (cow parsley, a dock), 0.9 across and high: overgrowth along wall feet, in a roofless nave and on road verges.'}
    M['rock_b'] = {'attach': ['yard', 'street'], 'cluster': ['yard'], 'place': ['forest', 'clearing', 'path_edge'], 'note': 'A flat mossy slab, 1.6 x 1.2 and 0.5 high. Low enough to sit on.'}
    M['rock_c'] = {'attach': ['yard', 'street'], 'cluster': ['yard'], 'place': ['forest', 'clearing'], 'note': 'A tall boulder split in two, 1.4 high, the crack along Y.'}
    M['rock_d'] = {'attach': ['yard'], 'cluster': ['yard'], 'place': ['clearing', 'heath'], 'note': 'A big landmark boulder, about 3.0 x 2.5 and 1.8 high, for a clearing.'}
    SH = {'attach': ['water_edge'], 'in_water': True, 'cluster': ['shore'], 'place': ['shore', 'sea_edge'], 'origin': 'at ground level (y 0), as the harbour pieces: the sea surface is at -0.30 and the rocks stand on its bed at -0.60'}
    M['rock_shore_a'] = dict(SH, variants=['rock_shore_a', 'rock_shore_b', 'rock_shore_c'], note='Wet coastal rocks half in the sea: low granite slabs and skerries, weed at the waterline, barnacle-pale tops. A cluster 3.0 x 2.0.')
    M['rock_shore_b'] = dict(SH, variant_of='rock_shore_a', note='A single shore boulder with a skerry beside it.')
    M['rock_shore_c'] = dict(SH, variant_of='rock_shore_a', note='A long, low slab, about 3.0 along X, barely above the water.')
    TR = {'attach': ['yard', 'field'], 'cluster': ['yard'], 'place': ['heath', 'path_edge', 'cliff_top']}
    M['rock_tor_a'] = dict(TR, variants=['rock_tor_a', 'rock_tor_b', 'rock_tor_c'],
                           note='A granite tor, about 4 x 3 and 1.8 high: rounded, jointed pale-grey blocks stacked one or two high, lichen on their tops, sunk into turf with a turf lip round the foot, '
                                'and gorse and heather growing out of the cracks (quiet by default; colourway bloom puts both in flower, for a few patches). Breaks the heath and lines paths. Solid: block its footprint. '
                                'Keep the tall ones off the camera side of a path.')
    M['rock_tor_b'] = dict(TR, variant_of='rock_tor_a', note='A long, low tor, about 5 x 2 and 1.0 high, a row of blocks with one on top.')
    M['rock_tor_c'] = dict(TR, variant_of='rock_tor_a', note='A tall stack, about 2.5 across and 2.5 high: three blocks piled on a broad base.')
    HB = {'attach': ['yard', 'field', 'street'], 'cluster': ['yard'], 'place': ['tor_foot', 'path_edge', 'quay_end', 'heath']}
    M['rock_halfburied_a'] = dict(HB, variants=['rock_halfburied_a', 'rock_halfburied_b', 'rock_halfburied_c'],
                                  note='Rock-to-turf transition, about 2.5 x 1.5 and 0.4 high: four granite boulders sunk to half their height, a turf lip over every edge, sea pinks, '
                                       'small flowers and grass in the gaps (quiet by default; colourway bloom for a few patches). Set where a tor meets grass, along path sides and at the quay wall\'s landward end, '
                                       'so rocks never look dropped on the ground. Low: walk round, not over.')
    M['rock_halfburied_b'] = dict(HB, variant_of='rock_halfburied_a', note='A single flat slab almost flush with the turf, about 1.9 x 1.2 and 0.1 proud. Walkable over.')
    M['rock_halfburied_c'] = dict(HB, variant_of='rock_halfburied_a', note='Clitter: a scatter of a dozen fist-to-knee stones sunk in turf, about 2.2 x 1.4.')
    RF = {'attach': ['water'], 'cluster': ['shore'], 'place': ['reef', 'offshore', 'sea']}
    M['rock_reef_a'] = dict(RF, variants=['rock_reef_a', 'rock_reef_b', 'rock_reef_c'],
                            note='The offshore reef, about 8 x 4: a long low ridge of dark wet granite rocks along X standing out of deep water, the highest 1.15 above the origin, with skerries and awash ledges beside it; '
                                 'a collar of brown weed at the waterline, a wet band above it, pale barnacled tops. Harbour frame: y 0 is ground level, the sea surface -0.30; the rocks go down to -2.2, '
                                 'so set it in deep water. With ship_wreck_reef_a: run it along the wreck\'s X and centre it about +7..8 along that X from the wreck\'s origin, so the ridge runs out ahead of the bow with the forefoot on its spine. Foam rings come from the water renderer. Not walkable.')
    M['rock_reef_b'] = dict(RF, variant_of='rock_reef_a', note='A smaller reef cluster, about 4 x 2.5, the highest rock 0.7 above the origin.')
    M['rock_reef_c'] = dict(RF, variant_of='rock_reef_a', note='A single sea stack, about 2 across, standing 2.5 out of the water, a skerry and a ledge at its foot.')
    VG = {'attach': ['yard', 'field', 'street'], 'cluster': ['yard'], 'place': ['path_edge', 'verge', 'heath']}
    M['tuft_verge_heath_a'] = dict(VG, variants=['tuft_verge_heath_a', 'tuft_verge_heath_b', 'tuft_verge_heath_short_a', 'tuft_verge_heath_clump_a'],
                                   note='Path-edge planting, a strip 2.5 along X, 0.8 deep and 0.4 high: low heather, gorse sprigs and tussock grass at the back (+Y), sea pinks and small yellow and white flowers '
                                        'at the front (-Y, the path side), so a path\'s edge is plants, not a line. Lay along path_foot_* on the turf either side (turn 180 for the far side). '
                                        'Quiet by default (rule 9); colourway bloom for a few patches. Walkable over.')
    M['tuft_verge_heath_b'] = dict(VG, variant_of='tuft_verge_heath_a', note='A sparser strip, 2.5 long: half the plants, more grass.')
    M['tuft_verge_heath_short_a'] = dict(VG, variant_of='tuft_verge_heath_a', note='A short strip, 1.25 long, for path_foot_short_a and to break a run.')
    M['tuft_verge_heath_clump_a'] = dict(VG, variant_of='tuft_verge_heath_a', note='A round clump about 0.9 across for a path\'s inner bend (path_foot_bend_a) or a fork\'s crotch.')
    SQ = {'attach': G, 'cluster': ['yard'], 'place': ['heath', 'turf', 'path_edge', 'churchyard']}
    M['tuft_squill_a'] = dict(SQ, variants=['tuft_squill_a', 'tuft_squill_b'],
                              note='A loose patch of small blue-violet wildflowers (spring squill, wild thyme), about 1.5 across and 0.15 high, low in short turf: the heath\'s third colour between the gorse and the heather. '
                                   'Quiet by default (rule 9, woad); colourways bloom (blue) and thyme (purple) for patches. Walkable over.')
    M['tuft_squill_b'] = dict(SQ, variant_of='tuft_squill_a', note='A sparser patch: eight sprigs round two centres.')
    M['heather_a'] = {'attach': ['yard', 'field', 'street'], 'cluster': ['yard'], 'place': ['heath', 'coast'], 'variants': ['heather_a', 'heather_b'],
                      'note': 'A low mat of heather, dull brown-purple with sparse bloom flecks, about 2.0 across and 0.3 high: ground cover on the coastal heath. Colourway bloom (in flower, purple) for patches only. Walkable over.'}
    HD = {'attach': ['yard', 'field', 'street'], 'cluster': ['yard'], 'place': ['heath', 'rock_foot', 'bank']}
    M['heather_drift_a'] = dict(HD, variants=['heather_drift_a', 'heather_drift_b'],
                                note='A drift of heather in soft mounds, about 3 x 2.5 and 0.45 high, flowing between rocks and over low banks: bigger and softer than heather_a. Quiet by default (rule 9: the dull brown-purple heath mat); '
                                     'colourways pink (rose) and lilac (purple) in flower for patches, a group of 3-8 together at most about one placement in five; out (brown) out of flower. Walkable over.')
    M['heather_drift_b'] = dict(HD, place=['bank', 'terrace_edge'], variant_of='heather_drift_a',
                                note='A strip of heather, about 3 long, draping over a 0.6 bank edge. Its origin is the top of the edge: level ground behind (+Y), the 0.6 face dropping in front (-Y) over 0.45.')
    M['heather_b'] = {'attach': ['yard', 'field', 'street'], 'cluster': ['yard'], 'place': ['heath', 'coast'], 'variant_of': 'heather_a', 'note': 'A smaller patch, about 1.3 across.'}
    M['gorse_a'] = {'attach': ['yard', 'field', 'street'], 'cluster': ['yard'], 'place': ['heath', 'coast', 'path_edge'], 'variants': ['gorse_a', 'gorse_b'],
                    'note': 'Gorse in flower: dark spiny green dotted with yellow, knee to waist high. Clumps of it on the coastal heath and along paths.'}
    GD = {'attach': ['yard', 'field'], 'cluster': ['yard'], 'place': ['heath', 'rock_foot', 'path_edge']}
    M['gorse_drift_a'] = dict(GD, variants=['gorse_drift_a', 'gorse_drift_b'],
                              note='A drift of gorse, about 3 x 2 and 1.1 high: several bushes grown into one mound, dark spiny green under clusters of flowers. Quiet by default (rule 9: dull olive flowers); '
                                   'colourway bloom (gold, step 3) is the heath\'s main mass of colour, for patches round rocks and along paths, a few per view; out (no flowers) for other seasons and islands. Blocks walking.')
    M['gorse_drift_b'] = dict(GD, variant_of='gorse_drift_a', note='A long, low drift, about 4 x 1.2 and 0.7 high, curved to hug a rock\'s foot (the rock on its concave, +Y side).')
    M['gorse_b'] = {'attach': ['yard', 'field', 'street'], 'cluster': ['yard'], 'place': ['heath', 'coast', 'path_edge'], 'variant_of': 'gorse_a', 'note': 'A smaller, younger gorse with fewer flowers.'}
    for kind in 'abc': scots_pine(kind)   # fills SCOTS_MASSES for the notes
    CM = lambda kind: ' Built to docs/design/trees.md (interim rules): the pads are flat masses on their own materials (pine.507, lit tops grass.508) for the leaf-card step to replace. Crown masses (centre x, y, z in Blender frame; radius): ' + \
        '; '.join(f'({c[0]}, {c[1]}, {c[2]}) r {r}' for c, r in SCOTS_MASSES[kind]) + '.'
    SP = {'attach': ['yard', 'field'], 'cluster': ['yard'], 'place': ['skyline', 'heath', 'coast', 'wood_edge']}
    M['tree_pine_scots_tall_a'] = dict(SP, variants=['tree_pine_scots_tall_a', 'tree_pine_scots_tall_b', 'tree_pine_scots_tall_c'],
                                       note='The tall Scots pine that sets the island\'s scale, about 5 across and 10 high (twice a chapel ridge): a bare trunk, grey-brown at the foot and red-brown above, '
                                            'with one kink, branching only in its top third into flat, tiered cloud-like pads. Alone or in pairs on the skyline and the island\'s edges: '
                                            '10 tall hides about 16 units of ground behind it, so keep it off the camera side of paths.' + CM('a'))
    M['tree_pine_scots_tall_b'] = dict(SP, place=['wood', 'heath', 'wood_edge'], variant_of='tree_pine_scots_tall_a',
                                       note='A younger Scots pine, about 6.5 high, its rounder crown lower on the trunk: the NW wood\'s mass.' + CM('b'))
    M['tree_pine_scots_tall_c'] = dict(SP, variant_of='tree_pine_scots_tall_a',
                                       note='A pair of Scots pines from one spot, leaning apart (about 9 and 7 high), for the skyline.' + CM('c'))
    M['heap_stooks_a'] = {'attach': ['field', 'yard'], 'cluster': ['field'], 'place': ['field_autumn'], 'season': 'autumn', 'note': 'A stook of eight sheaves: scatter in rows on autumn stubble (gen/fields.ts).'}
    # ambient motion (viewer/src/anim.ts): trees sway about their foot in the wind, a degree or less, so
    # the crown moves a pixel or two. Variants inherit it.
    # (a lean: the crown above `y` slides sideways on screen by whole pixels, up to amp, without
    # turning, so its lit and shaded clusters move rigidly instead of flickering)
    L = lambda y, amp=1, f=0.22: dict(kind='lean', pivot=[0, y, 0], amp=amp, freq=f, box=[-4, y, -4, 4, 12, 4])
    M['tree_pine_scots_tall_a']['sway'] = L(5.8, amp=2, f=0.18); M['tree_pine_scots_tall_b']['sway'] = L(2.6, f=0.22)   # under the lowest pad
    M['tree_pine_scots_tall_c']['sway'] = dict(L(3.8, amp=2, f=0.2), box=[-5, 3.8, -4, 5, 12, 4])
    for sp, S in SPECIES.items():   # broadleaf trees: one entry per season, the summer build the base
        nodes, r, kids, crown, _, _ = skeleton(sp); (cx, cy, cz), (rx, ry, rz) = crown
        y0 = S.get('sway_y', round(cz - rz, 2)); base = 'tree_%s_a' % sp   # the willow's curtains hang below its lobes, so its crown box starts at the knee
        pad = S['R'] * 1.6 + S.get('weep_w', 0) + 0.1                # the box holds everything the lean moves: the grown twigs plus their clusters
        up = [n for n, _ in nodes if n.z >= y0]
        x0, x1 = min(n.x for n in up) - pad, max(n.x for n in up) + pad; b0, b1 = min(n.y for n in up) - pad, max(n.y for n in up) + pad
        box = [round(x0, 2), y0, round(-b1, 2), round(x1, 2), round(max(n.z for n in up) + pad, 2), round(-b0, 2)]
        lobes = '; '.join(f'({c[0]}, {c[1]}, {c[2]}) r ({q[0]}, {q[1]}, {q[2]})' for c, q in S['lobes'])
        common = dict(attach=['yard', 'field'], cluster=['yard'], place=S['place'], sway=dict(kind='lean', pivot=[0, y0, 0], amp=S.get('amp', 1), freq=S.get('freq', 0.2), box=box))
        crown_note = (' Built to docs/design/trees.md: branches grown into the crown lobes, radii by the pipe model down to 1 px twigs; foliage on its own materials '
                      f'({FOL} body, {FOL_L} lit top; spring {FOL_S}; autumn {FOL_A}, {FOL_AL}). Crown lobes (centre x, y, z in Blender frame; radii): {lobes}.')
        for season in SEASONS:
            name = base if season == 'summer' else base + '_' + season
            M[name] = dict(common, note=S['notes'][season] + crown_note)
            if season == 'summer': M[name]['variants'] = [base] + [base + '_' + s for s in SEASONS[1:]]
            else: M[name].update(season=season, variant_of=base)
    for m in M.values(): m.update(slot='prop_ground', origin='bottom centre')
    variants = ['bush_round_a_autumn', 'bush_round_a_winter', 'bush_round_a_spring', 'bush_hedge_a_autumn', 'bush_hedge_a_winter', 'tuft_grass_a_autumn', 'tuft_grass_a_winter']
    for v in variants:
        base, season = v.rsplit('_', 1)
        M[v] = dict(M.get(base, {}), season=season, variant_of=base)
        M[v].pop('variants', None)
        if season == 'winter' and base.startswith('tree_'): M[v]['note'] = 'Bare branches.'
    return M
META['pieces'] = meta()

def layer(name, m, lo, hi):
    """kit.json `layer`, and `fade_box` on the trees: a tree is one mesh, so it's `whole`, and its crown is the box
    above the sway pivot (sway.box, glTF frame: [x0, y0, z0, x1, y1, z1]) that a renderer fades to show what's under
    it. Bushes, tufts, rocks and heaps are `ground`."""
    sw = m.get('sway')
    if isinstance(sw, dict) and sw.get('kind') == 'lean' and sw.get('box'):
        m['fade_box'] = list(sw['box']); return 'whole'
    m.pop('fade_box', None)
    return 'ground'

if __name__ == '__main__':
    run('vegetation', build, META, layer=layer)
