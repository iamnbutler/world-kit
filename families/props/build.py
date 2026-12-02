"""Family: props. Loose clutter that stands on the ground: barrels, crates, sacks,
baskets, pots, buckets, carts, stall parts, a well. See docs/brief-props.md and CATALOGUE.md.

  python3 families/props/draw.py            (the props drawings -> textures/props/)
  blender -b -P families/props/build.py     (or: make build FAMILY=props)

The props, each rebuilt by hand after a CC0 kit file (reference only, no meshes imported):
- barrel_a, barrel_open_a, barrel_apples_a, barrel_small_a, barrel_lying_a, barrel_broken_a
    (Quaternius Fantasy Props Barrel, Barrel_Apples; KayKit barrel)
- crate_a, crate_small_a, crate_long_a, crate_open_a, crate_apples_a,
  crate_shallow_a, crate_shallow_apples_a, crate_shallow_cabbages_a
    (QFP Crate_Wooden, FarmCrate_*; KayKit crate_A_big/small, crate_long_*, crate_open)
- sack_a, sack_slumped_a, sack_open_a, sack_lying_a      (QFP Bag; KayKit sack)
- basket_a, basket_apples_a, basket_tall_a              (a village pack fruit_basket)
- pot_a, pot_small_a, pot_broken_a                      (QFP Vase_2, Vase_4, Vase_Rubble_Medium)
- bucket_a, bucket_water_a                              (QFP Bucket_Wooden_1; KayKit bucket_*)
- cart_a, cart_load_sacks_a, cart_load_hay_a, cart_barrow_a   (QMV Prop_Wagon; KayKit wheelbarrow)
- stall_frame_a, stall_cloth_red_a, stall_cloth_blue_a, stall_goods_produce_a, stall_goods_pots_a
    (QFP Stall_Empty, Stall_Cart_Empty)
- well_base_a, well_frame_a, well_bucket_a, well_cover_a      (a village pack well and well cover)

Parts: the shared box / pxy / ext / beam parts, plus 'hull' (below): the convex hull of points
placed by hand, for frusta, bulged barrels, wheel rims and ring segments. Every hull is convex,
so its faces are turned outward by construction, like the shared parts.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shared'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kitlib import *

# the props drawings (families/props/draw.py), numbered in the props range .3xx
MATS.update({
    'dirt.301': 'props/burlap', 'wood.302': 'props/wicker', 'roof.301': 'props/terracotta',
    'red.302': 'props/apples', 'autumn.301': 'props/oranges', 'grass.301': 'props/cabbages',
    'blue.301': 'props/water', 'red.301': 'props/canvas_red', 'blue.302': 'props/canvas_blue',
    'bone.301': 'props/canvas_cream', 'gold.301': 'props/grain', 'gold.302': 'props/hay', 'stone.301': 'props/stone_dressed', 'autumn.302': 'props/crust', 'wood.303': 'props/endgrain', 'autumn.303': 'props/fur_ginger', 'steel.301': 'props/fur_grey', 'dirt.302': 'props/fur_brown',
    'bone.302': 'props/fur_white', 'skin.301': 'props/hide_pink', 'wood.304': 'props/hide_chestnut', 'ink.301': 'props/fur_black',
    'dirt.304': 'ground/sand_wet',   # the ground family's wet sand, reused: the silt in boat_wreck_a (dirt.303 is the tannery's liquor)
    'stone.302': 'props/weathered_wood',   # old timber gone grey (signpost_old_a)
    'stone.303': None,  # flat stone mid, a dark weathered shore rock under white gulls (gulls_a)
    'bone.303': None,   # flat bone mid, a pale warm grey: a herring gull's mantle (gulls_a)
})
STAVE, TIMBER, IRON = 'wood.001', 'wood', 'steel'
BURLAP, WICKER, CLAY, WATER = 'dirt.301', 'wood.302', 'roof.301', 'blue.301'
FILL = {'apples': 'red.302', 'oranges': 'autumn.301', 'cabbages': 'grass.301', 'grain': 'gold.301', 'hay': 'gold.302'}

from parts import *
P = lambda name, parts: make(name, parts, META)   # META is defined below, before build() runs

# ---------------------------------------------------------------- the props
BARREL = [(0.0, 0.27), (0.42, 0.33), (0.84, 0.27)]
def barrel_r(prof, h):
    for (h0, r0), (h1, r1) in zip(prof, prof[1:]):
        if h0 <= h <= h1: return r0 + (r1 - r0) * (h - h0) / (h1 - h0)
    return prof[-1][1]

def barrel(k=1.0, top='lid', tops=None):
    """Staves bulging at the middle, two iron hoops, a rim. top: 'lid' closed, 'open' empty,
    or a FILL name (heaped produce). k scales it (the small keg)."""
    pr = [(h * k, r * k) for h, r in BARREL]
    H = pr[-1][0]
    ps = []
    if top == 'lid':
        ps.append(lathe(STAVE, [(h, r) for h, r in pr[:2]] + [(H - 0.04 * k, barrel_r(pr, H - 0.04 * k))]))
        ps += ring(STAVE, [(H - 0.06 * k, barrel_r(pr, H - 0.06 * k)), (H, pr[-1][1])], 0.05 * k)     # the rim
        ps.append(lathe(TIMBER, [(H - 0.05 * k, pr[-1][1] - 0.045 * k), (H - 0.025 * k, pr[-1][1] - 0.045 * k)], grain=2))   # lid
    else:
        ps += ring(STAVE, pr, 0.05 * k, tops=tops)
        floor = {'open': 0.30, 'broken': 0.10}.get(top, 0.62) * k
        ps.append(lathe(TIMBER if top in ('open', 'broken') else FILL[top], [(floor - 0.04, barrel_r(pr, floor) - 0.03), (floor, barrel_r(pr, floor) - 0.03)], grain=2))
        if top in FILL:
            ps += bumps(FILL[top], [(0.08 * k, 0.06 * k, floor), (-0.10 * k, -0.04 * k, floor), (0.0, -0.13 * k, floor), (-0.04 * k, 0.12 * k, floor)])
    for z0, z1 in ((0.13, 0.22), (0.62, 0.71)):
        if tops and z1 * k > min(tops): continue      # a broken barrel has lost its top hoop
        r = max(barrel_r(pr, z0 * k), barrel_r(pr, z1 * k)) + 0.022 * k
        ps += ring(IRON, [(z0 * k, r), (z1 * k, r)], 0.05 * k) if top != 'lid' else [lathe(IRON, [(z0 * k, r), (z1 * k, r)])]
    return ps

def barrel_lying():
    """A closed barrel on its side along X, on two chocks. Its lowest stave face rests on the ground."""
    cz = 0.33 * math.cos(math.radians(22.5))
    ps = [lathe(STAVE, [(-0.42, 0.27), (0.0, 0.33), (0.38, barrel_r(BARREL, 0.80))], axis='x', c=(0, 0, cz), grain=1)]
    ps += ring(STAVE, [(0.36, barrel_r(BARREL, 0.78)), (0.42, 0.27)], 0.05, axis='x', c=(0, 0, cz), grain=1)
    ps.append(lathe(TIMBER, [(0.37, 0.225), (0.395, 0.225)], axis='x', c=(0, 0, cz), grain=3))
    for x0, x1 in ((-0.29, -0.20), (0.20, 0.29)):
        r = max(barrel_r(BARREL, x0 + 0.42), barrel_r(BARREL, x1 + 0.42)) + 0.022
        ps.append(lathe(IRON, [(x0, r), (x1, r)], axis='x', c=(0, 0, cz), grain=0))
    for x in (-0.30, 0.30):   # chocks either side, stopping it rolling
        for s in (-1, 1):
            ps.append(hull(TIMBER, [(x - 0.05, s * 0.24, 0), (x + 0.05, s * 0.24, 0), (x - 0.05, s * 0.38, 0), (x + 0.05, s * 0.38, 0),
                                    (x - 0.05, s * 0.30, 0.09), (x + 0.05, s * 0.30, 0.09), (x - 0.05, s * 0.38, 0.09), (x + 0.05, s * 0.38, 0.09)], 1))
    return ps

def crate(hx=0.30, hy=0.30, h=0.60, fill=None, wall=None):
    """A plank box with a heavier frame on its edges, standing proud by 2 cm.
    wall: None closed; a thickness = open topped, with a floor, and fill heaped inside."""
    ps = []
    if wall is None:
        ps.append((STAVE, (-hx, -hy, 0.0), (hx, hy, h - 0.02), 'z'))
    else:
        t = wall
        ps += [(STAVE, (-hx, -hy, 0.0), (hx, -hy + t, h - 0.02), 'x'), (STAVE, (-hx, hy - t, 0.0), (hx, hy, h - 0.02), 'x'),
               (STAVE, (-hx, -hy + t, 0.0), (-hx + t, hy - t, h - 0.02), 'y'), (STAVE, (hx - t, -hy + t, 0.0), (hx, hy - t, h - 0.02), 'y'),
               (STAVE, (-hx + t, -hy + t, 0.0), (hx - t, hy - t, 0.06), 'x')]
        if fill:
            fz = h - 0.10 if h > 0.3 else h - 0.07
            ps.append((FILL[fill], (-hx + t, -hy + t, fz - 0.04), (hx - t, hy - t, fz), None))
            sx, sy = hx - t - 0.08, hy - t - 0.08
            ps += bumps(FILL[fill], [(-sx * 0.6, -sy * 0.4, fz), (sx * 0.5, -sy * 0.5, fz), (sx * 0.1, sy * 0.5, fz), (-sx * 0.1, 0.0, fz + 0.02), (sx * 0.8, sy * 0.4, fz)])
    px, py = hx + 0.02, hy + 0.02
    for sx in (-1, 1):
        for sy in (-1, 1):
            ps.append((TIMBER, (sx * px - 0.05, sy * py - 0.05, 0.0), (sx * px + 0.05, sy * py + 0.05, h), 'z'))
    bands = (0.0, h - 0.08) if h > 0.3 else (h - 0.08,)
    for z0 in bands:
        ps += [(TIMBER, (-px + 0.05, -py, z0), (px - 0.05, -py + 0.04, z0 + 0.08), 'x'), (TIMBER, (-px + 0.05, py - 0.04, z0), (px - 0.05, py, z0 + 0.08), 'x'),
               (TIMBER, (-px, -py + 0.05, z0), (-px + 0.04, py - 0.05, z0 + 0.08), 'y'), (TIMBER, (px - 0.04, -py + 0.05, z0), (px, py - 0.05, z0 + 0.08), 'y')]
    return ps

SACK = [(0.0, 0.17), (0.06, 0.235), (0.22, 0.25), (0.36, 0.19), (0.43, 0.10)]
def sack(kind='tied'):
    if kind == 'tied':
        return [lathe(BURLAP, SACK, sy=0.82),
                lathe(TIMBER, [(0.41, 0.075), (0.47, 0.075)], 6, sy=0.82, grain=0),                        # the tie
                lathe(BURLAP, [(0.46, 0.06), (0.52, 0.11), (0.55, 0.07)], 6, sy=0.82, rot=0)]            # the ears
    if kind == 'slumped':   # lower and wider, leaning over, its top folded flat
        return [lathe(BURLAP, [(0.0, 0.20), (0.06, 0.27), (0.18, 0.28), (0.30, 0.21), (0.36, 0.13)], sy=0.78, lean=(0.22, 0.0)),
                hull(BURLAP, [(0.02, -0.12, 0.33), (0.20, -0.12, 0.33), (0.02, 0.12, 0.33), (0.20, 0.12, 0.33), (0.06, -0.10, 0.40), (0.24, -0.10, 0.38), (0.06, 0.10, 0.40), (0.24, 0.10, 0.38)])]
    if kind == 'open':      # top rolled down to a thick lip, grain heaped inside
        body = [(0.0, 0.18), (0.06, 0.25), (0.22, 0.26), (0.34, 0.23)]
        return ([lathe(BURLAP, body, sy=0.85)] + ring(BURLAP, [(0.30, 0.25), (0.40, 0.25)], 0.07)
                + [lathe(FILL['grain'], [(0.33, 0.19), (0.39, 0.17), (0.44, 0.08)], grain=0)])
    if kind == 'lying':     # a full sack on its side along X: a flat, wide pillow, the tied neck at +X
        cz = 0.24 * 0.50 * math.cos(math.radians(22.5))
        return [lathe(BURLAP, [(-0.32, 0.15), (-0.27, 0.23), (-0.12, 0.25), (0.08, 0.25), (0.20, 0.21), (0.26, 0.12)], axis='x', c=(0, 0, cz), sx=1.0, sy=0.50, grain=1),
                lathe(BURLAP, [(-0.13, 0.255), (-0.09, 0.255)], axis='x', c=(0, 0, cz), sx=1.0, sy=0.52, grain=0),        # a seam band
                lathe(TIMBER, [(0.24, 0.06), (0.30, 0.06)], 6, axis='x', c=(0, 0, cz), grain=0),
                lathe(BURLAP, [(0.29, 0.05), (0.35, 0.11), (0.38, 0.07)], 6, axis='x', c=(0, 0, cz), rot=0, grain=0)]

def basket(fill=None, tall=False):
    if tall:   # a lidded pannier
        pr = [(0.0, 0.16), (0.50, 0.215)]
        return [lathe(WICKER, pr, 8), lathe(TIMBER, [(0.0, 0.17), (0.07, 0.175)], 8, grain=0),
                lathe(WICKER, [(0.48, 0.235), (0.54, 0.235), (0.60, 0.17), (0.63, 0.07)], 8),             # the lid
                lathe(TIMBER, [(0.62, 0.05), (0.69, 0.05)], 6, grain=0)]                                    # its knob
    pr = [(0.0, 0.19), (0.24, 0.27)]
    ps = ring(WICKER, pr, 0.045) + [lathe(WICKER, [(0.0, 0.18), (0.05, 0.195)])]
    ps += ring(TIMBER, [(0.20, 0.285), (0.27, 0.285)], 0.07, grain=0)                                     # thick rim band
    for s in (-1, 1):   # two lugs for carrying
        ps.append((TIMBER, (s * 0.27 - 0.04, -0.06, 0.18), (s * 0.27 + 0.04, 0.06, 0.30), 'z'))
    if fill:
        ps.append(lathe(FILL[fill], [(0.16, 0.24), (0.20, 0.25)], grain=0))
        ps += bumps(FILL[fill], [(0.08, 0.05, 0.19), (-0.09, -0.04, 0.19), (0.0, -0.12, 0.19), (-0.05, 0.11, 0.19), (0.12, -0.10, 0.18)])
    return ps

JAR = [(0.0, 0.13), (0.08, 0.20), (0.26, 0.25), (0.42, 0.19), (0.50, 0.11)]
def pot(small=False, broken=False):
    if broken:   # the bottom of a jar with a jagged break, and shards beside it
        pr = JAR[:4]
        ps = ring(CLAY, pr, 0.04, tops=[0.30, 0.22, 0.36, 0.17, 0.26, 0.33, 0.20, 0.25]) + [lathe(CLAY, [(0.0, 0.13), (0.05, 0.17)])]
        for x, y, a, s in ((0.40, 0.10, 20, 1.0), (0.30, -0.24, 75, 0.8), (-0.36, 0.22, 140, 0.9)):
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            pts = [(-0.09, -0.06, 0), (0.09, -0.07, 0), (0.08, 0.06, 0), (-0.07, 0.07, 0), (-0.07, -0.04, 0.06), (0.08, -0.05, 0.05), (0.0, 0.06, 0.06)]
            ps.append(hull(CLAY, [(x + s * (px * ca - py * sa), y + s * (px * sa + py * ca), pz) for px, py, pz in pts]))
        return ps
    if small:
        return [lathe(CLAY, [(0.0, 0.09), (0.05, 0.14), (0.16, 0.17), (0.27, 0.13), (0.31, 0.10)]),
                *ring(CLAY, [(0.28, 0.125), (0.36, 0.13)], 0.04)]
    return [lathe(CLAY, JAR), lathe(CLAY, [(0.48, 0.10), (0.57, 0.09)]),
            *ring(CLAY, [(0.54, 0.12), (0.63, 0.14)], 0.045)]

def bucket(water=False, c=(0, 0, 0)):
    pr = [(0.0, 0.15), (0.34, 0.19)]
    ps = ring(STAVE, pr, 0.035) + [lathe(STAVE, [(0.0, 0.14), (0.05, 0.145)])]
    for z0 in (0.05, 0.25):
        r = barrel_r(pr, z0 + 0.06) + 0.018
        ps += ring(IRON, [(z0, r), (z0 + 0.06, r)], 0.04, grain=0)
    if water: ps.append(lathe(WATER, [(0.24, 0.17), (0.27, 0.175)], grain=0))
    ps += [(IRON, (-0.22, -0.035, 0.22), (-0.18, 0.035, 0.36), None), (IRON, (0.18, -0.035, 0.22), (0.22, 0.035, 0.36), None)]  # lugs
    ps += [hull(IRON, [(-0.22, -0.03, 0.34), (-0.16, -0.03, 0.34), (-0.22, 0.03, 0.34), (-0.16, 0.03, 0.34),
                       (-0.12, -0.03, 0.50), (-0.06, -0.03, 0.52), (-0.12, 0.03, 0.50), (-0.06, 0.03, 0.52)]),
           hull(IRON, [(0.22, -0.03, 0.34), (0.16, -0.03, 0.34), (0.22, 0.03, 0.34), (0.16, 0.03, 0.34),
                       (0.12, -0.03, 0.50), (0.06, -0.03, 0.52), (0.12, 0.03, 0.50), (0.06, 0.03, 0.52)]),
           (IRON, (-0.08, -0.03, 0.49), (0.08, 0.03, 0.55), 'x')]                                           # the handle
    return shift(ps, *c) if c != (0, 0, 0) else ps

def wheel(cx, cz, y0, y1, R=0.55, rim=0.08, n=12):
    """A spoked wheel in the x-z plane: a rim of n segments, six spokes, a hub."""
    ps = ring(TIMBER, [(y0, R), (y1, R)], rim, n, axis='y', c=(cx, 0, cz), grain=0)
    for a in (30, 90, 150):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        L = R - rim + 0.01
        ps.append(('beam', TIMBER, (cx - L * ca, cz - L * sa), (cx + L * ca, cz + L * sa), 0.07, (y0 + 0.015, y1 - 0.015)))
    ps.append(lathe(IRON, [(y0 - 0.04, 0.10), (y1 + 0.04, 0.10)], 8, axis='y', c=(cx, 0, cz), grain=0))
    return ps

def cart():
    """A two-wheeled hand cart, 2.0 long along X, its side (and wheel) facing out (-Z in glTF).
    Bed -0.45..0.94, wheels on the axle at x 0.25, handles out to -1.0 resting on a leg."""
    ps = [(STAVE, (-0.45, -0.44, 0.50), (0.94, 0.44, 0.58), 'x')]                                        # bed
    for s in (-1, 1):
        ps += [(STAVE, (-0.45, s * 0.40 - 0.03, 0.48), (0.94, s * 0.40 + 0.03, 0.84), 'x'),              # side boards
               (TIMBER, (-0.47, s * 0.40 - 0.05, 0.84), (0.96, s * 0.40 + 0.05, 0.92), 'x')]             # top rail
        for x in (-0.38, 0.25, 0.86):                                                                     # stakes
            ps.append((TIMBER, (x - 0.04, s * 0.46 - 0.03, 0.44), (x + 0.04, s * 0.46 + 0.03, 0.98), 'z'))
        ps.append(rod(TIMBER, (-0.30, 0.58), (-1.00, 0.70), 0.09, (s * 0.30 - 0.045, s * 0.30 + 0.045)))   # handles
        ps.append((TIMBER, (-0.66, s * 0.30 - 0.04, 0.0), (-0.58, s * 0.30 + 0.04, 0.64), 'z'))          # rest leg
        ps += wheel(0.25, 0.55, s * 0.53 - 0.05 if s > 0 else -0.58, s * 0.53 + 0.05 if s > 0 else -0.48)
    ps += [(STAVE, (0.94, -0.40, 0.48), (1.00, 0.40, 0.84), 'y'), (STAVE, (-0.51, -0.40, 0.48), (-0.45, 0.40, 0.84), 'y')]   # end boards
    ps.append((TIMBER, (0.20, -0.50, 0.50), (0.30, 0.50, 0.58 - 0.09), 'y'))                              # axle block
    return ps

# The convoy's ox-cart (request ox_cart_a): a big two-wheeled timber cart with a pole for a yoke. Origin on the
# ground under the axle; the bed runs along X, the pole out to +X. Unhitched, the pole rests on a forked prop.
OC_BED, OC_HX, OC_HY, OC_R, OC_POLE, OC_TIP = 0.95, 1.20, 0.72, 0.68, 3.25, 1.29   # bed top; bed half length, half width; wheel radius; pole tip x, height (ox_yoke_pair_a's pole point)
def ox_cart():
    ps = []
    z0 = OC_BED - 0.08
    for k in range(9):                                                    # floor planks across
        x0 = -OC_HX + k * 2 * OC_HX / 9
        ps.append((STAVE, (x0 + 0.01, -OC_HY, z0), (x0 + 2 * OC_HX / 9 - 0.01, OC_HY, OC_BED), 'y'))
    for s in (-1, 1):
        ps.append((TIMBER, (-OC_HX - 0.05, s * (OC_HY - 0.10) - 0.07, z0 - 0.16), (OC_HX + 0.05, s * (OC_HY - 0.10) + 0.07, z0), 'x'))   # side beams
        for x in (-1.12, -0.56, 0.0, 0.56, 1.12):                         # rack stakes
            ps.append((TIMBER, (x - 0.045, s * (OC_HY + 0.02) - 0.04, z0 - 0.10), (x + 0.045, s * (OC_HY + 0.02) + 0.04, OC_BED + 0.62), 'z'))
        for z in (OC_BED + 0.04, OC_BED + 0.28):                          # two side boards
            ps.append((STAVE, (-OC_HX, s * OC_HY - 0.03, z), (OC_HX, s * OC_HY + 0.03, z + 0.18), 'x'))
        ps.append((TIMBER, (-OC_HX - 0.04, s * OC_HY - 0.05, OC_BED + 0.56), (OC_HX + 0.04, s * OC_HY + 0.05, OC_BED + 0.64), 'x'))      # top rail
        yw = s * (OC_HY + 0.16)
        ps += wheel(0.0, OC_R, yw - 0.06, yw + 0.06, R=OC_R, rim=0.10, n=14)
        ps.append((IRON, (-0.10, yw - 0.07 if s < 0 else yw - 0.07, OC_R - 0.10), (0.10, yw + 0.07, OC_R + 0.10), None))
    ps.append((TIMBER, (-0.08, -OC_HY - 0.24, OC_R - 0.08), (0.08, OC_HY + 0.24, OC_R + 0.08), 'y'))                                   # the axle
    for x, h in ((-OC_HX - 0.03, 0.46), (OC_HX + 0.03, 0.46)):            # end boards: the tail board lower
        ps.append((STAVE, (x - 0.03, -OC_HY + 0.03, OC_BED), (x + 0.03, OC_HY - 0.03, OC_BED + h), 'y'))
    # the pole: from under the bed out to the yoke, a cross bar at its tip; a forked prop holds it level
    ps.append(stick(TIMBER, (-0.60, 0.0, z0 - 0.10), (OC_POLE, 0.0, OC_TIP), 0.12))
    ps.append(stick(TIMBER, (OC_HX - 0.05, -0.55, z0 - 0.08), (OC_HX + 0.70, 0.0, z0 - 0.10 + (OC_TIP - z0 + 0.10) * (OC_HX + 1.30) / (OC_POLE + 0.60)), 0.08))                                   # hounds bracing the pole
    ps.append(stick(TIMBER, (OC_HX - 0.05, 0.55, z0 - 0.08), (OC_HX + 0.70, 0.0, z0 - 0.10 + (OC_TIP - z0 + 0.10) * (OC_HX + 1.30) / (OC_POLE + 0.60)), 0.08))
    ps.append((IRON, (OC_POLE - 0.10, -0.08, OC_TIP - 0.07), (OC_POLE + 0.02, 0.08, OC_TIP + 0.07), None))                                               # the ring for the yoke pin
    for s in (-1, 1):
        ps.append(stick(TIMBER, (OC_POLE - 0.55 + s * 0.12, s * 0.18, 0.0), (OC_POLE - 0.55, 0.0, OC_TIP - 0.10), 0.06))                       # the prop's legs
    return ps
def ox_cart_load():
    """Crates, sacks, a trunk and a bundle piled on the bed, the back half under a tarp roped down."""
    z = OC_BED
    ps = shift(crate(0.30, 0.30, 0.56), 0.80, -0.36, z) + shift(crate(0.30, 0.28, 0.50), 0.80, 0.34, z) + shift(crate(0.26, 0.26, 0.44), 0.78, -0.30, z + 0.56)
    ps += shift(sack('tied'), 0.22, 0.42, z) + shift(sack('lying'), 0.20, -0.36, z) + shift(sack('slumped'), 0.20, -0.30, z + 0.24)
    ps += [(TIMBER, (-0.05, -0.62, z), (0.12, 0.62, z + 0.10), 'y')]       # a chock between the stacks
    # the trunk on its side at the front of the tarp
    ps += [(STAVE, (-0.30, 0.05, z), (0.10, 0.62, z + 0.42), 'y'), (IRON, (-0.31, 0.04, z + 0.36), (0.11, 0.63, z + 0.40), 'y'), (IRON, (-0.31, 0.04, z + 0.08), (0.11, 0.63, z + 0.12), 'y')]
    # the tarp over the rear: a heaped cover to below the side rails, its skirt hanging over the tail board
    T = BURLAP
    ps.append(hull(T, [(-1.24, -0.74, z + 0.30), (0.05, -0.74, z + 0.30), (-1.24, 0.74, z + 0.30), (0.05, 0.74, z + 0.30),
                       (-1.20, -0.62, z + 0.82), (0.0, -0.64, z + 0.88), (-1.20, 0.62, z + 0.80), (0.0, 0.64, z + 0.86),
                       (-0.95, -0.25, z + 1.02), (-0.20, 0.30, z + 1.08), (-0.55, 0.0, z + 1.10), (-0.95, 0.30, z + 0.98)], 1))
    ps.append(hull(T, [(-1.26, -0.60, z + 0.10), (-1.30, -0.60, z + 0.10), (-1.26, 0.60, z + 0.10), (-1.30, 0.60, z + 0.10),
                       (-1.24, -0.62, z + 0.80), (-1.30, -0.62, z + 0.70), (-1.24, 0.62, z + 0.80), (-1.30, 0.62, z + 0.70)], 2))
    for x in (-0.95, -0.45):                                               # ropes over it, tied to the rails
        pts = [(x, -0.78, z + 0.60), (x, -0.62, z + 0.92), (x, -0.25, z + 1.06), (x, 0.25, z + 1.06), (x, 0.62, z + 0.92), (x, 0.78, z + 0.60)]
        ps += [stick(TIMBER, a, b, 0.05) for a, b in zip(pts, pts[1:])]
    return ps

# The island's four-wheeled farm wagon (request wagon_four_a): a long plank bed on two axles, the small
# front wheels on a turning bolster (a round fifth wheel and a king pin) so they can lock under the bed, a reach pole
# joining the axles, and a pole out to +X from the front axle to ox_yoke_pair_a's pole point. Origin on the ground under
# the middle of the bed; the bed runs along X.
WG_BED, WG_HX, WG_HY = 1.05, 1.55, 0.62               # bed top; bed half length, half width
WG_RX, WG_RR, WG_FX, WG_FR = -0.98, 0.62, 1.02, 0.42  # rear axle x, wheel radius; front axle x, wheel radius
WG_POLE, WG_TIP = 3.85, 1.29                          # pole tip x, height (ox_yoke_pair_a's pole point)
def wagon_four():
    ps = []
    z0 = WG_BED - 0.08
    n = 11
    for k in range(n):                                                    # floor planks across
        x0 = -WG_HX + k * 2 * WG_HX / n
        ps.append((STAVE, (x0 + 0.01, -WG_HY, z0), (x0 + 2 * WG_HX / n - 0.01, WG_HY, WG_BED), 'y'))
    for s in (-1, 1):
        ps.append((TIMBER, (-WG_HX - 0.05, s * (WG_HY - 0.12) - 0.07, z0 - 0.15), (WG_HX + 0.05, s * (WG_HY - 0.12) + 0.07, z0), 'x'))   # sills
        # side boards flaring out a little, two deep, on raves (top rails) held by iron-tipped stakes
        for zb, ob in ((WG_BED + 0.02, 0.0), (WG_BED + 0.20, 0.05)):
            yi, yo = s * (WG_HY + ob), s * (WG_HY + ob + 0.06)
            ps.append(hull(STAVE, [(x, y, zb) for x in (-WG_HX, WG_HX) for y in (yi, yo)] +
                                  [(x, y + s * 0.07, zb + 0.24) for x in (-WG_HX, WG_HX) for y in (yi, yo)], 1))
        yr = s * (WG_HY + 0.15)
        ps.append((TIMBER, (-WG_HX - 0.10, yr - 0.05, WG_BED + 0.44), (WG_HX + 0.10, yr + 0.05, WG_BED + 0.52), 'x'))      # rave
        for x in (-1.40, -0.70, 0.0, 0.70, 1.40):                          # stakes, leaning out with the boards
            ps.append(stick(TIMBER, (x, s * (WG_HY + 0.02), z0 - 0.12), (x, yr, WG_BED + 0.54), 0.08))
        # wheels: big at the back, small at the front, iron caps on the hubs
        yw = s * (WG_HY + 0.26)
        ps += wheel(WG_RX, WG_RR, yw - 0.06, yw + 0.06, R=WG_RR, rim=0.09, n=14)
        ps += wheel(WG_FX, WG_FR, yw - 0.05, yw + 0.05, R=WG_FR, rim=0.08, n=12)
    for x, r, h in ((WG_RX, WG_RR, 0.0), (WG_FX, WG_FR, 0.0)):             # the axles
        ps.append((TIMBER, (x - 0.07, -WG_HY - 0.36, r - 0.07), (x + 0.07, WG_HY + 0.36, r + 0.07), 'y'))
    # rear bolster up to the sills; front bolster on the axle, the round fifth wheel and king pin under the sills
    ps.append((TIMBER, (WG_RX - 0.08, -WG_HY + 0.02, WG_RR + 0.07), (WG_RX + 0.08, WG_HY - 0.02, z0 - 0.15), 'y'))
    ps.append((TIMBER, (WG_FX - 0.08, -WG_HY + 0.10, WG_FR + 0.07), (WG_FX + 0.08, WG_HY - 0.10, WG_FR + 0.24), 'y'))
    ps.append(lathe(IRON, [(WG_FR + 0.24, 0.36), (WG_FR + 0.30, 0.36)], 12, c=(WG_FX, 0, 0), grain=0))
    ps.append((TIMBER, (WG_FX - 0.09, -WG_HY + 0.02, WG_FR + 0.30), (WG_FX + 0.09, WG_HY - 0.02, z0 - 0.15), 'y'))  # the bed's front bolster
    ps.append(lathe(IRON, [(WG_FR + 0.02, 0.05), (z0 - 0.10, 0.05)], 6, c=(WG_FX, 0, 0), grain=0))                    # king pin
    ps.append(stick(TIMBER, (WG_RX - 0.25, 0.0, WG_RR + 0.04), (WG_FX + 0.05, 0.0, WG_FR + 0.13), 0.10))               # the reach
    for x, h in ((-WG_HX - 0.03, 0.42), (WG_HX + 0.03, 0.62)):            # end boards: the head board higher
        ps.append((STAVE, (x - 0.03, -WG_HY + 0.03, WG_BED), (x + 0.03, WG_HY - 0.03, WG_BED + h), 'y'))
    # the pole: between hounds off the front axle, out to the yoke, a ring at its tip; a forked prop holds it up
    pz = lambda x: WG_FR + (WG_TIP - WG_FR) * (x - WG_FX) / (WG_POLE - WG_FX)
    ps.append(stick(TIMBER, (WG_FX - 0.10, 0.0, pz(WG_FX - 0.10)), (WG_POLE, 0.0, WG_TIP), 0.12))
    for s in (-1, 1):
        ps.append(stick(TIMBER, (WG_FX - 0.05, s * 0.42, WG_FR + 0.02), (WG_FX + 0.95, 0.0, pz(WG_FX + 0.95)), 0.08))      # hounds
    ps.append((IRON, (WG_POLE - 0.10, -0.08, WG_TIP - 0.07), (WG_POLE + 0.02, 0.08, WG_TIP + 0.07), None))
    for s in (-1, 1):
        ps.append(stick(TIMBER, (WG_POLE - 0.60 + s * 0.12, s * 0.18, 0.0), (WG_POLE - 0.60, 0.0, pz(WG_POLE - 0.60) - 0.06), 0.06))
    return ps
def wagon_four_load():
    """Sacks and barrels: two barrels standing at the head, one lying, sacks piled to the tail."""
    z = WG_BED
    ps = shift(barrel(), 1.15, -0.30, z) + shift(barrel(), 1.15, 0.32, z) + shift(barrel(0.66), 0.55, 0.36, z)
    ps += shift(barrel_lying(), 0.48, -0.28, z)
    ps += shift(sack('lying'), -0.20, -0.32, z) + shift(sack('lying'), -0.20, 0.30, z) + shift(sack('lying'), -0.18, 0.0, z + 0.22)
    ps += shift(sack('tied'), -0.80, -0.34, z) + shift(sack('slumped'), -0.85, 0.30, z) + shift(sack('lying'), -1.25, 0.0, z)
    ps += shift(sack('tied'), -0.62, 0.02, z + 0.12)
    return ps

def barrow():
    """A wheelbarrow, 1.4 long along X: one wheel at +X, the tray, two handles and legs at -X."""
    ps = [hull(STAVE, [(-0.30, -0.24, 0.30), (0.30, -0.24, 0.30), (-0.30, 0.24, 0.30), (0.30, 0.24, 0.30),
                       (-0.30, -0.24, 0.35), (0.30, -0.24, 0.35), (-0.30, 0.24, 0.35), (0.30, 0.24, 0.35)], 1)]   # tray floor
    for s in (-1, 1):   # flared sides, front and back
        ps.append(hull(STAVE, [(-0.32, s * 0.24, 0.30), (0.32, s * 0.24, 0.30), (-0.42, s * 0.36, 0.62), (0.44, s * 0.36, 0.62),
                               (-0.32, s * 0.19, 0.30), (0.32, s * 0.19, 0.30), (-0.42, s * 0.31, 0.62), (0.44, s * 0.31, 0.62)], 1))
    ps.append(hull(STAVE, [(0.30, -0.22, 0.30), (0.30, 0.22, 0.30), (0.35, -0.22, 0.30), (0.35, 0.22, 0.30),
                           (0.50, -0.33, 0.62), (0.50, 0.33, 0.62), (0.44, -0.33, 0.62), (0.44, 0.33, 0.62)], 2))
    ps.append(hull(STAVE, [(-0.30, -0.22, 0.30), (-0.30, 0.22, 0.30), (-0.35, -0.22, 0.30), (-0.35, 0.22, 0.30),
                           (-0.44, -0.33, 0.62), (-0.44, 0.33, 0.62), (-0.38, -0.33, 0.62), (-0.38, 0.33, 0.62)], 2))
    for s in (-1, 1):
        ps.append(rod(TIMBER, (0.62, 0.21), (-0.72, 0.42), 0.07, (s * 0.17 - 0.035, s * 0.17 + 0.035)))       # handle arms
        ps.append((TIMBER, (-0.38, s * 0.17 - 0.035, 0.0), (-0.31, s * 0.17 + 0.035, 0.32), 'z'))                  # legs
    ps += ring(TIMBER, [(-0.05, 0.21), (0.05, 0.21)], 0.06, 10, axis='y', c=(0.62, 0, 0.21), grain=0)
    ps.append(lathe(IRON, [(-0.08, 0.06), (0.08, 0.06)], 6, axis='y', c=(0.62, 0, 0.21), grain=0))
    ps += [rod(TIMBER, (0.62 - 0.15, 0.21), (0.62 + 0.15, 0.21), 0.06, (-0.03, 0.03)),
           rod(TIMBER, (0.62, 0.21 - 0.15), (0.62, 0.21 + 0.15), 0.06, (-0.03, 0.03))]
    return ps

# The stall: 2.5 wide (a bay) along X, its front (the counter) facing out (+Y here, -Z in glTF).
SF, SB = 0.50, -0.50          # front and back post lines
def stall_frame():
    ps = []
    for x in (-1.10, 1.10):
        ps.append((TIMBER, (x - 0.06, SF - 0.06, 0.0), (x + 0.06, SF + 0.06, 2.30), 'z'))                 # front posts
        ps.append((TIMBER, (x - 0.06, SB - 0.06, 0.0), (x + 0.06, SB + 0.06, 2.62), 'z'))                 # back posts
        ps.append(rod(TIMBER, (SF + 0.06, 2.25), (SB - 0.06, 2.57), 0.10, (x - 0.05, x + 0.05), plane='y'))   # side rafters
        ps.append((TIMBER, (x - 0.05, SB + 0.06, 0.88), (x + 0.05, SF - 0.06, 0.96), 'y'))                # counter bearers
    ps += [(TIMBER, (-1.18, SF - 0.06, 2.18), (1.18, SF + 0.06, 2.30), 'x'),                               # front lintel
           (TIMBER, (-1.18, SB - 0.06, 2.50), (1.18, SB + 0.06, 2.62), 'x'),                               # back lintel
           (STAVE, (-1.22, -0.04, 0.92), (1.22, SF + 0.10, 1.00), 'x'),                                    # counter top
           (TIMBER, (-1.22, SF + 0.06, 0.88), (1.22, SF + 0.12, 1.00), 'x'),                               # counter edge
           (STAVE, (-1.04, SF - 0.03, 0.10), (1.04, SF + 0.03, 0.88), 'z'),                                # front boards
           (TIMBER, (-1.04, SB - 0.04, 0.96), (1.04, SB + 0.04, 1.04), 'x')]                               # back rail
    return ps

def stall_cloth(colour):
    """The sloped cloth roof in stripes of two ramps, overhanging the front, with a pointed valance."""
    a, b = {'red': ('red.301', 'bone.301'), 'blue': ('blue.302', 'bone.301')}[colour]
    yb, zb, yf, zf, t = SB - 0.14, 2.66, SF + 0.34, 2.20, 0.05
    poly = [(yb, zb), (yf, zf), (yf, zf + t), (yb, zb + t)]
    xs = [-1.30 + 0.26 * i for i in range(11)]
    ps = []
    for i in range(10):
        m = a if i % 2 == 0 else b
        ps.append(('ext', m, poly, xs[i], xs[i + 1], 4, (i == 0, i == 9)))
        x0, x1 = xs[i], xs[i + 1]
        drop = 0.30 if i % 2 == 0 else 0.22
        ps.append(('pxz', m, [(x0, zf + 0.02), (x1, zf + 0.02), (x1, zf - drop + 0.08), ((x0 + x1) / 2, zf - drop), (x0, zf - drop + 0.08)], yf - 0.01, yf + 0.04, 3))
    return ps

# The double stall: two stall_frame_a counters back to back under one ridged cloth. Each counter sits where
# stall_frame_a's would with its origin at (0, s * SD), so any stall_goods_* fits either side at that origin.
SD = 0.775
def stall_double(colour):
    a, b = {'red': ('red.301', 'bone.301'), 'blue': ('blue.302', 'bone.301')}[colour]
    zr, ze, ye, t = 2.76, 2.22, 1.45, 0.05      # cloth: ridge height, eave height, eave line, thickness
    ps = []
    for x in (-1.10, 1.10):
        ps.append((TIMBER, (x - 0.07, -0.07, 0.0), (x + 0.07, 0.07, 2.72), 'z'))                          # ridge posts
        for s in (-1, 1):
            yf = s * (SD + SF)
            ps.append((TIMBER, (x - 0.06, yf - 0.06, 0.0), (x + 0.06, yf + 0.06, 2.30), 'z'))              # front posts
            ps.append(rod(TIMBER, (yf, 2.25), (0.0, 2.68), 0.10, (x - 0.05, x + 0.05), plane='y'))         # rafters
            y0, y1 = sorted((0.07 * s, s * (SD + SF - 0.06)))
            ps.append((TIMBER, (x - 0.05, y0, 0.88), (x + 0.05, y1, 0.96), 'y'))                          # counter bearers
    ps.append((TIMBER, (-1.18, -0.06, 2.60), (1.18, 0.06, 2.72), 'x'))                                     # ridge beam
    ps.append((STAVE, (-1.03, -0.03, 0.10), (1.03, 0.03, 1.30), 'z'))                                      # the screen between the halves
    ps.append((TIMBER, (-1.03, -0.05, 1.26), (1.03, 0.05, 1.34), 'x'))
    for s in (-1, 1):
        Y = lambda y: tuple(sorted((s * (SD + y[0]), s * (SD + y[1]))))
        def bx(m, x0, x1, y, z0, z1, g):
            ya, yb = Y(y); ps.append((m, (x0, ya, z0), (x1, yb, z1), g))
        bx(TIMBER, -1.18, 1.18, (SF - 0.06, SF + 0.06), 2.18, 2.30, 'x')                                  # front lintel
        bx(STAVE, -1.22, 1.22, (-0.04, SF + 0.10), 0.92, 1.00, 'x')                                       # counter top
        bx(TIMBER, -1.22, 1.22, (SF + 0.06, SF + 0.12), 0.88, 1.00, 'x')                                  # counter edge
        bx(STAVE, -1.04, 1.04, (SF - 0.03, SF + 0.03), 0.10, 0.88, 'z')                                   # front boards
        # the cloth: one slope per side, in stripes, and a pointed valance along its eave
        poly = [(0.0, zr), (s * ye, ze), (s * ye, ze + t), (0.0, zr + t)]
        xs = [-1.30 + 0.26 * i for i in range(11)]
        for i in range(10):
            m = a if i % 2 == 0 else b
            ps.append(('ext', m, poly, xs[i], xs[i + 1], 4, (i == 0, i == 9)))
            x0, x1 = xs[i], xs[i + 1]
            drop = 0.30 if i % 2 == 0 else 0.22
            ya, yb = sorted((s * (ye - 0.01), s * (ye + 0.04)))
            ps.append(('pxz', m, [(x0, ze + 0.02), (x1, ze + 0.02), (x1, ze - drop + 0.08), ((x0 + x1) / 2, ze - drop), (x0, ze - drop + 0.08)], ya, yb, 3))
    ps.append(('ext', a, [(-0.09, zr + 0.02), (0.0, zr + 0.10), (0.09, zr + 0.02)], -1.34, 1.34, 4))       # the ridge, a rolled seam
    return ps

# ---- a stall row as slices (kit 1.5, CONVENTIONS "Spanning pieces: slices"): stall_double's section (two counters
# back to back under one ridged cloth) in bays of 2.5, so a market row of any length is one continuous stall:
# stall_run_l + n x stall_run_mid_* + stall_run_r (5.0 and up; 2.5 is stall_double_a). Each slice is one bay with its
# origin at the bay's centre on the ground. A bay carries half of each post at a seam (two neighbours make a whole
# post), the l and r a whole post at their outer end, with the closed ends of the lintels, counters and cloth there.
# Goods: any stall_goods_* at each bay's counters, glTF (0, 0, -0.775) unturned and (0, 0, 0.775) turned 180.
def stall_run(colour, left, right):
    a, b = {'red': ('red.301', 'bone.301'), 'blue': ('blue.302', 'bone.301')}[colour]
    zr, ze, ye, t, H = 2.76, 2.22, 1.45, 0.05, 1.25
    ps = []
    def ext(kind, side, end, seam=H):         # how far a member reaches at one side: to the seam, or to its own end
        return (end if kind == 'end' else seam) * side
    for kind, side in ((left, -1), (right, 1)):
        if kind == 'end': xa, xb, w = side * 1.10 - 0.07, side * 1.10 + 0.07, None
        else: xa, xb = sorted((side * H, side * (H - 0.07)))
        if kind == 'end': x0, x1 = xa, xb
        else: x0, x1 = xa, xb
        xc = (x0 + x1) / 2
        ps.append((TIMBER, (x0, -0.07, 0.0), (x1, 0.07, 2.72), 'z'))                                       # ridge post (or half of it)
        for s in (-1, 1):
            yf = s * (SD + SF)
            ps.append((TIMBER, (x0 + 0.01, yf - 0.06, 0.0), (x1 - 0.01 if kind == 'end' else x1, yf + 0.06, 2.30), 'z'))   # front post
            ps.append(rod(TIMBER, (yf, 2.25), (0.0, 2.68), 0.10, (max(x0, xc - 0.05), min(x1, xc + 0.05)), plane='y'))   # rafter
            y0, y1 = sorted((0.07 * s, s * (SD + SF - 0.06)))
            ps.append((TIMBER, (max(x0, xc - 0.05), y0, 0.88), (min(x1, xc + 0.05), y1, 0.96), 'y'))          # counter bearer
    X = lambda e: (ext(left, -1, e), ext(right, 1, e))
    lo, hi = X(1.18); ps.append((TIMBER, (lo, -0.06, 2.60), (hi, 0.06, 2.72), 'x'))                       # ridge beam
    lo, hi = X(1.03); ps += [(STAVE, (lo, -0.03, 0.10), (hi, 0.03, 1.30), 'z'), (TIMBER, (lo, -0.05, 1.26), (hi, 0.05, 1.34), 'x')]   # the screen
    for s in (-1, 1):
        Y = lambda y: tuple(sorted((s * (SD + y[0]), s * (SD + y[1]))))
        def bx(m, e, y, z0, z1, g):
            ya, yb = Y(y); x0, x1 = X(e); ps.append((m, (x0, ya, z0), (x1, yb, z1), g))
        bx(TIMBER, 1.18, (SF - 0.06, SF + 0.06), 2.18, 2.30, 'x')                                            # front lintel
        bx(STAVE, 1.22, (-0.04, SF + 0.10), 0.92, 1.00, 'x')                                                 # counter top
        bx(TIMBER, 1.22, (SF + 0.06, SF + 0.12), 0.88, 1.00, 'x')                                            # counter edge
        bx(STAVE, 1.04, (SF - 0.03, SF + 0.03), 0.10, 0.88, 'z')                                             # front boards
        poly = [(0.0, zr), (s * ye, ze), (s * ye, ze + t), (0.0, zr + t)]
        c0, c1 = X(1.30)
        xs = [c0 + (c1 - c0) * i / 10 for i in range(11)]
        for i in range(10):
            m = a if i % 2 == 0 else b
            ps.append(('ext', m, poly, xs[i], xs[i + 1], 4, (i == 0 and left == 'end', i == 9 and right == 'end')))
            x0, x1 = xs[i], xs[i + 1]
            drop = 0.30 if i % 2 == 0 else 0.22
            ya, yb = sorted((s * (ye - 0.01), s * (ye + 0.04)))
            ps.append(('pxz', m, [(x0, ze + 0.02), (x1, ze + 0.02), (x1, ze - drop + 0.08), ((x0 + x1) / 2, ze - drop), (x0, ze - drop + 0.08)], ya, yb, 3))
    lo, hi = X(1.34); ps.append(('ext', a, [(-0.09, zr + 0.02), (0.0, zr + 0.10), (0.09, zr + 0.02)], lo, hi, 4))   # the ridge seam
    return ps

def stall_goods(kind):
    """Goods standing on the counter top (1.00), set back from its front edge."""
    z = 0.995
    if kind == 'produce':
        return (shift(crate(0.30, 0.18, 0.24, 'apples', 0.04), -0.72, 0.22, z) + shift(crate(0.30, 0.18, 0.24, 'oranges', 0.04), -0.04, 0.24, z)
                + shift(crate(0.30, 0.18, 0.24, 'cabbages', 0.04), 0.66, 0.20, z) + shift(basket('apples'), 0.70, -0.24, z))
    if kind == 'pots':
        return (shift(pot(), -0.70, 0.05, z) + shift(pot(small=True), -0.18, 0.22, z) + shift(pot(small=True), 0.22, 0.10, z)
                + shift(pot(small=True), 0.62, 0.24, z) + shift(basket(), 0.80, -0.22, z))

def well_base():
    ps = ring('stone', [(0.0, 0.80), (0.70, 0.80)], 0.20, 12, grain=0)                                    # rubble wall
    ps += ring('stone.001', [(0.69, 0.85), (0.82, 0.85)], 0.29, 12, grain=0)                               # dressed cap
    ps.append(lathe(WATER, [(0.36, 0.62), (0.40, 0.62)], 12, grain=0))
    return ps

def well_frame():
    """Two posts, a ridge beam, a winch with a crank and a small plank roof, over well_base_a."""
    ps = []
    for x in (-0.94, 0.94):
        ps.append((TIMBER, (x - 0.07, -0.07, 0.0), (x + 0.07, 0.07, 2.16), 'z'))
        ps.append((TIMBER, (x - 0.11, -0.11, 0.0), (x + 0.11, 0.11, 0.16), 'z'))                         # post foot
    ps += [(TIMBER, (-1.10, -0.06, 2.16), (1.10, 0.06, 2.28), 'x'),                                         # ridge beam
           lathe(TIMBER, [(-0.87, 0.08), (0.87, 0.08)], 8, axis='x', c=(0, 0, 1.40), grain=1),              # winch roller
           (IRON, (1.01, -0.03, 1.37), (1.06, 0.03, 1.43), None), (IRON, (1.06, -0.03, 1.22), (1.11, 0.03, 1.43), None),
           (IRON, (1.06, -0.12, 1.20), (1.11, -0.03, 1.26), None)]                                          # crank
    for s in (-1, 1):   # two roof slopes, planks laid down the slope
        poly = [(0.0, 2.22), (s * 0.72, 1.84), (s * 0.72, 1.90), (0.0, 2.30)]
        ps.append(('ext', 'wood.001', poly, -1.16, 1.16, 4))
    ps.append((TIMBER, (-1.18, -0.08, 2.26), (1.18, 0.08, 2.34), 'x'))                                      # ridge cap
    return ps

def well_bucket():
    """The rope from the winch (at 1.40) and a bucket hanging in the well mouth."""
    return [(TIMBER, (-0.03, -0.11, 0.98), (0.03, -0.05, 1.40), 'z')] + bucket(c=(0.0, -0.08, 0.62))

def well_cover():
    """A plank lid on the cap, with two battens and an iron ring: a well with no frame."""
    return [lathe('wood.001', [(0.81, 0.62), (0.86, 0.62)], 12, grain=2),
            (TIMBER, (-0.50, -0.30, 0.86), (0.50, -0.20, 0.92), 'x'), (TIMBER, (-0.50, 0.20, 0.86), (0.50, 0.30, 0.92), 'x'),
            (IRON, (-0.06, -0.06, 0.86), (0.06, 0.06, 0.90), None)]

# ---------------------------------------------------------------- yard and house extras
def leg(p0, p1, w=0.05):
    """A square-sectioned leg from foot p0 to top p1 (a splayed stool leg)."""
    return hull(TIMBER, [(x + dx, y + dy, z) for x, y, z in (p0, p1) for dx in (-w / 2, w / 2) for dy in (-w / 2, w / 2)], 3)

def stool(kind):
    if kind == 'round':   # three splayed legs under a round seat
        ps = [lathe(TIMBER, [(0.40, 0.17), (0.46, 0.17)], 8, grain=0)]
        for a in (90, 210, 330):
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            ps.append(leg((0.17 * ca, 0.17 * sa, 0.0), (0.09 * ca, 0.09 * sa, 0.41)))
        return ps
    ps = [(PLANK_, (-0.19, -0.19, 0.42), (0.19, 0.19, 0.47), 'x')]
    for sx in (-1, 1):
        for sy in (-1, 1):
            ps.append((TIMBER, (sx * 0.15 - 0.03, sy * 0.15 - 0.03, 0.0), (sx * 0.15 + 0.03, sy * 0.15 + 0.03, 0.42), 'z'))
    ps += [(TIMBER, (-0.12, -0.165, 0.14), (0.12, -0.135, 0.19), 'x'), (TIMBER, (-0.12, 0.135, 0.14), (0.12, 0.165, 0.19), 'x')]
    return ps
PLANK_ = 'wood.001'

def trough(fill):
    """A long plank trough on two feet, banded with iron: water for horses or hay for beasts."""
    hx, hy, h = 0.70, 0.24, 0.42
    ps = [(STAVE, (-hx, -hy, 0.06), (hx, -hy + 0.05, h), 'x'), (STAVE, (-hx, hy - 0.05, 0.06), (hx, hy, h), 'x'),
          (STAVE, (-hx, -hy + 0.05, 0.06), (-hx + 0.05, hy - 0.05, h - 0.01), 'y'), (STAVE, (hx - 0.05, -hy + 0.05, 0.06), (hx, hy - 0.05, h - 0.01), 'y'),
          (STAVE, (-hx + 0.05, -hy + 0.05, 0.06), (hx - 0.05, hy - 0.05, 0.12), 'x')]
    for x in (-0.50, 0.50):
        ps.append((TIMBER, (x - 0.06, -hy - 0.04, 0.0), (x + 0.06, hy + 0.04, 0.08), 'y'))                      # feet
        ps += [(IRON, (x - 0.03, -hy - 0.012, 0.08), (x + 0.03, -hy + 0.01, h + 0.012), None), (IRON, (x - 0.03, hy - 0.01, 0.08), (x + 0.03, hy + 0.012, h + 0.012), None)]
    if fill == 'water':
        ps.append((WATER, (-hx + 0.05, -hy + 0.05, 0.30), (hx - 0.05, hy - 0.05, 0.34), None))
    else:
        ps.append(hull(FILL['hay'], [(-hx + 0.05, -hy + 0.05, 0.30), (hx - 0.05, -hy + 0.05, 0.30), (-hx + 0.05, hy - 0.05, 0.30), (hx - 0.05, hy - 0.05, 0.30),
                                     (-0.55, -0.12, 0.48), (0.50, -0.10, 0.50), (-0.50, 0.12, 0.47), (0.55, 0.10, 0.49), (0.0, 0.0, 0.54)], 1))
    return ps

CHEST_LID = [(-0.25, 0.0), (0.25, 0.0), (0.25, 0.08), (0.18, 0.15), (0.0, 0.18), (-0.18, 0.15), (-0.25, 0.08)]   # (y, z) above the rim
def chest(open_):
    """A strongbox: plank body, rounded lid, iron bands and corners, a gold lock plate. Its front
    (the lock) faces out (-Z in glTF). Open: the lid stands back on its hinge, gold heaped inside."""
    hx, H = 0.42, 0.42
    ps = [(STAVE, (-hx, -0.25, 0.0), (hx, 0.25, H), 'x')] if not open_ else [
        (STAVE, (-hx, -0.25, 0.0), (hx, -0.20, H), 'x'), (STAVE, (-hx, 0.20, 0.0), (hx, 0.25, H), 'x'),
        (STAVE, (-hx, -0.20, 0.0), (-hx + 0.05, 0.20, H), 'y'), (STAVE, (hx - 0.05, -0.20, 0.0), (hx, 0.20, H), 'y'),
        (STAVE, (-hx + 0.05, -0.20, 0.0), (hx - 0.05, 0.20, 0.06), 'x'),
        hull('gold', [(-hx + 0.05, -0.20, 0.30), (hx - 0.05, -0.20, 0.30), (-hx + 0.05, 0.20, 0.30), (hx - 0.05, 0.20, 0.30),
                      (-0.25, -0.10, 0.44), (0.25, -0.12, 0.45), (-0.22, 0.12, 0.43), (0.26, 0.10, 0.44), (0.0, 0.0, 0.49)])]
    if open_:   # the lid turned back 105 degrees about the back hinge (y = -0.25, z = H)
        a = math.radians(105); ca, sa = math.cos(a), math.sin(a)
        lid = [(-0.25 + (y + 0.25) * ca - z * sa, H + (y + 0.25) * sa + z * ca) for y, z in CHEST_LID]
        ps.append(('ext', STAVE, lid, -hx, hx, 1))
        band = [(-0.25 + (y + 0.25) * ca - z * sa, H + (y + 0.25) * sa + z * ca) for y, z in [(-0.26, -0.01), (0.26, -0.01), (0.26, 0.09), (0.19, 0.165), (0.0, 0.195), (-0.19, 0.165), (-0.26, 0.09)]]
        for x in (-0.28, 0.28): ps.append(('ext', IRON, band, x - 0.04, x + 0.04, 1))
    else:
        ps.append(('ext', STAVE, [(y, H + z) for y, z in CHEST_LID], -hx, hx, 1))
        for x in (-0.28, 0.28):
            ps.append(('ext', IRON, [(y, H + z) for y, z in [(-0.26, -0.01), (0.26, -0.01), (0.26, 0.09), (0.19, 0.165), (0.0, 0.195), (-0.19, 0.165), (-0.26, 0.09)]], x - 0.04, x + 0.04, 1))
        ps.append(('gold', (-0.06, 0.25, H - 0.12), (0.06, 0.27, H + 0.04), None))                                  # lock plate
    for x in (-0.28, 0.28):   # iron bands down the body
        ps += [(IRON, (x - 0.04, -0.262, 0.0), (x + 0.04, -0.25, H), None), (IRON, (x - 0.04, 0.25, 0.0), (x + 0.04, 0.262, H), None)]
    for sx in (-1, 1):        # corner caps
        for sy in (-1, 1):
            ps.append((IRON, (sx * hx - 0.04 + 0.01 * sx, sy * 0.25 - 0.04, 0.0), (sx * hx + 0.04 + 0.01 * sx, sy * 0.25 + 0.04, 0.08), None))
    return ps

def table():
    """A trestle table, 1.6 long: a plank top on two A-frame trestles with a stretcher. Top at 0.76."""
    ps = [(STAVE, (-0.80, -0.36, 0.71), (0.80, 0.36, 0.76), 'x')]
    for x in (-0.58, 0.58):
        ps += [rod(TIMBER, (-0.30, 0.0), (-0.04, 0.70), 0.07, (x - 0.035, x + 0.035), plane='y'),
               rod(TIMBER, (0.30, 0.0), (0.04, 0.70), 0.07, (x - 0.035, x + 0.035), plane='y'),
               (TIMBER, (x - 0.05, -0.30, 0.64), (x + 0.05, 0.30, 0.71), 'y')]
    ps.append((TIMBER, (-0.58, -0.035, 0.30), (0.58, 0.035, 0.37), 'x'))
    return ps


# ---------------------------------------------------------------- street furniture (squares, street edges, junctions)
STONE, ASHLAR, GLASS, DRESSED = 'stone', 'stone.001', 'glow', 'stone.301'
def lantern_head(x, y, z, hang=False):
    """A square iron lantern with lit glass, 0.32 tall, standing on (or hanging from) a point."""
    b = z if not hang else z - 0.38
    return [(IRON, (x - 0.11, y - 0.11, b), (x + 0.11, y + 0.11, b + 0.04), None),
            (GLASS, (x - 0.08, y - 0.08, b + 0.04), (x + 0.08, y + 0.08, b + 0.24), None),
            *[(IRON, (x + sx * 0.085 - 0.022, y + sy * 0.085 - 0.022, b + 0.04), (x + sx * 0.085 + 0.022, y + sy * 0.085 + 0.022, b + 0.24), None)
              for sx in (-1, 1) for sy in (-1, 1)],
            hull(IRON, [(x + sx * 0.13, y + sy * 0.13, b + 0.24) for sx in (-1, 1) for sy in (-1, 1)] + [(x + sx * 0.13, y + sy * 0.13, b + 0.27) for sx in (-1, 1) for sy in (-1, 1)]
                 + [(x - 0.02, y - 0.02, b + 0.38), (x + 0.02, y + 0.02, b + 0.38), (x - 0.02, y + 0.02, b + 0.38), (x + 0.02, y - 0.02, b + 0.38)])]

def lamppost(kind):
    if kind == 'iron':     # an iron post on a stone foot, the lantern on top
        return ([(ASHLAR, (-0.22, -0.22, 0.0), (0.22, 0.22, 0.30), None), lathe(IRON, [(0.30, 0.11), (0.42, 0.07)], 8, grain=0),
                 (IRON, (-0.045, -0.045, 0.42), (0.045, 0.045, 2.80), 'z'), (IRON, (-0.16, -0.025, 2.40), (0.16, 0.025, 2.45), None),
                 (IRON, (-0.07, -0.07, 2.78), (0.07, 0.07, 2.84), None)] + lantern_head(0, 0, 2.84))
    if kind == 'wood':     # a timber post with an arm and a hanging lantern
        return ([(TIMBER, (-0.08, -0.08, 0.0), (0.08, 0.08, 3.05), 'z'), (TIMBER, (-0.08, -0.04, 2.86), (0.68, 0.04, 2.96), 'x'),
                 rod(TIMBER, (0.06, 2.45), (0.42, 2.88), 0.07, (-0.035, 0.035)), (IRON, (0.56, -0.015, 2.62), (0.60, 0.015, 2.86), None)]
                + lantern_head(0.58, 0, 2.62, hang=True))
    # a double post: two arms with a lantern hanging from each, for a square
    return ([(ASHLAR, (-0.24, -0.24, 0.0), (0.24, 0.24, 0.34), None), (IRON, (-0.05, -0.05, 0.34), (0.05, 0.05, 3.20), 'z'),
             (IRON, (-0.72, -0.025, 3.02), (0.72, 0.025, 3.08), None), lathe(IRON, [(3.20, 0.07), (3.32, 0.03)], 8, grain=0),
             rod(IRON, (0.05, 2.70), (0.45, 3.02), 0.045, (-0.022, 0.022)), rod(IRON, (-0.05, 2.70), (-0.45, 3.02), 0.045, (-0.022, 0.022)),
             (IRON, (0.62, -0.015, 2.74), (0.65, 0.015, 3.02), None), (IRON, (-0.65, -0.015, 2.74), (-0.62, 0.015, 3.02), None)]
            + lantern_head(0.635, 0, 2.74, hang=True) + lantern_head(-0.635, 0, 2.74, hang=True))

def newel_lantern(b):
    """The newel lamps' lantern from a stem top at b to 2.30: a scrolled iron collar, a square frame round tall
    glowing glass with corner posts, a flared pyramid cap and a ball finial. Glass centre at b + 0.33."""
    return [(IRON, (-0.09, -0.09, b), (0.09, 0.09, b + 0.05), None),
            *[rod(IRON, (sx * 0.03, b - 0.10), (sx * 0.15, b + 0.05), 0.04, (-0.02, 0.02)) for sx in (-1, 1)],     # the scroll brackets
            (IRON, (-0.16, -0.16, b + 0.05), (0.16, 0.16, b + 0.10), None),
            (GLASS, (-0.115, -0.115, b + 0.10), (0.115, 0.115, b + 0.48), None),
            *[(IRON, (sx * 0.125 - 0.03, sy * 0.125 - 0.03, b + 0.10), (sx * 0.125 + 0.03, sy * 0.125 + 0.03, b + 0.48), None)
              for sx in (-1, 1) for sy in (-1, 1)],
            (IRON, (-0.13, -0.13, b + 0.27), (0.13, 0.13, b + 0.30), None),                                      # a glazing bar round the middle
            hull(IRON, [(sx * 0.18, sy * 0.18, b + 0.48) for sx in (-1, 1) for sy in (-1, 1)] + [(sx * 0.18, sy * 0.18, b + 0.52) for sx in (-1, 1) for sy in (-1, 1)]
                 + [(sx * 0.035, sy * 0.035, b + 0.63) for sx in (-1, 1) for sy in (-1, 1)]),
            lathe(IRON, [(b + 0.63, 0.035), (b + 0.66, 0.045), (b + 0.70, 0.035)], 8, grain=0)]

NEWEL_B = 1.60   # the newel lamps' stem top: the lantern runs from here to 2.30
def lamppost_newel(kind):
    """A lantern on a short dressed pier (request lamppost_newel_a): a plinth course 0.60 square, a shaft 0.50, a moulded
    cap 0.60 square at 1.30 (the balustrade end pier's proportions), an iron foot plate and a short stem, the lantern to
    2.30. 'iron': the same lantern on a plain iron post with a stone footing, for rope-and-bollard edges."""
    if kind == 'pier':
        ps = [(ASHLAR, (-0.30, -0.30, 0.0), (0.30, 0.30, 0.16), None),
              (ASHLAR, (-0.27, -0.27, 0.16), (0.27, 0.27, 0.22), None),
              (DRESSED, (-0.25, -0.25, 0.22), (0.25, 0.25, 1.08), 'z'),
              (ASHLAR, (-0.27, -0.27, 1.08), (0.27, 0.27, 1.14), None),
              (ASHLAR, (-0.30, -0.30, 1.14), (0.30, 0.30, 1.24), None),
              hull(ASHLAR, [(sx * 0.30, sy * 0.30, 1.24) for sx in (-1, 1) for sy in (-1, 1)] + [(sx * 0.22, sy * 0.22, 1.30) for sx in (-1, 1) for sy in (-1, 1)]),
              (IRON, (-0.12, -0.12, 1.30), (0.12, 0.12, 1.34), None),
              lathe(IRON, [(1.34, 0.08), (1.40, 0.05), (1.52, 0.045), (1.56, 0.07), (NEWEL_B, 0.07)], 8, grain=0)]
    else:
        ps = [(ASHLAR, (-0.17, -0.17, 0.0), (0.17, 0.17, 0.14), None),
              lathe(IRON, [(0.14, 0.11), (0.22, 0.07), (0.30, 0.05)], 8, grain=0),
              (IRON, (-0.04, -0.04, 0.30), (0.04, 0.04, NEWEL_B - 0.06), 'z'),
              (IRON, (-0.06, -0.06, 0.95), (0.06, 0.06, 1.00), None),                         # a collar to tie a rope to
              lathe(IRON, [(NEWEL_B - 0.06, 0.05), (NEWEL_B, 0.07)], 8, grain=0)]
    return ps + newel_lantern(NEWEL_B)

ARCH_HX, ARCH_SPRING, ARCH_CROWN = 1.25, 2.62, 3.315   # the arch lamp: uprights at +-1.25, springing 2.62, crown centre-line 3.315
def lamppost_arch():
    """An iron lamp arch over a path or a garden gate (request lamppost_arch_a): two slim uprights 2.5 apart on small
    stone footings, a segmental arch between them, a C-scroll curling in under each shoulder, a ball finial on the crown
    and a lantern on a short chain from the crown, its foot at 2.80 (clear headroom under it). Bars 0.07 square, so the
    arc holds at 34 px per unit; 0.26 deep at the footings, otherwise 0.07."""
    hw, d = 0.035, (-0.035, 0.035)
    ps = []
    for sx in (-1, 1):
        x = sx * ARCH_HX
        ps += [(ASHLAR, (x - 0.13, -0.13, 0.0), (x + 0.13, 0.13, 0.14), None),
               lathe(IRON, [(0.14, 0.08), (0.20, 0.06), (0.26, 0.045)], 8, c=(x, 0, 0), grain=0),
               (IRON, (x - hw, -hw, 0.26), (x + hw, hw, ARCH_SPRING + 0.04), 'z'),
               (IRON, (x - 0.055, -0.055, 1.00), (x + 0.055, 0.055, 1.05), None)]                 # a collar a third of the way up
    # the arch: a circle through both springings and the crown, cut into short straight bars
    rise = ARCH_CROWN - ARCH_SPRING
    R = (ARCH_HX ** 2 + rise ** 2) / (2 * rise); cz = ARCH_CROWN - R; a0 = math.asin(ARCH_HX / R)
    n = 14
    pts = [(R * math.sin(-a0 + 2 * a0 * i / n), cz + R * math.cos(-a0 + 2 * a0 * i / n)) for i in range(n + 1)]
    for a, b in zip(pts, pts[1:]):
        # stretch each bar a little past its ends so the joints close on the outside of the curve
        ux, uz = b[0] - a[0], b[1] - a[1]; L = math.hypot(ux, uz); e = 0.02 / L
        ps.append(rod(IRON, (a[0] - ux * e, a[1] - uz * e), (b[0] + ux * e, b[1] + uz * e), 0.07, d))
    # a C-scroll in each shoulder: it leaves the upright, rolls up under the arch and in, and ends in a boss
    for sx in (-1, 1):
        c = (sx * 1.02, 2.62); m = 18
        sp = []
        for i in range(m + 1):
            t = i / m; ang = 2 * math.pi * 0.95 * t; r = 0.195 - 0.105 * t
            sp.append((c[0] + sx * r * math.cos(ang), c[1] + r * math.sin(ang)))
        for a, b in zip(sp, sp[1:]): ps.append(rod(IRON, a, b, 0.065, d))
        e = sp[-1]
        ps.append(lathe(IRON, [(-0.045, 0.0), (-0.03, 0.035), (0.03, 0.035), (0.045, 0.0)], 8, axis='y', c=(e[0], 0, e[1]), grain=0))
    # the crown: a ball finial on top, a hook and a short chain under it, the lantern hanging from the chain
    top, under = ARCH_CROWN + 0.035, ARCH_CROWN - 0.035
    ps += [lathe(IRON, [(top - 0.01, 0.03), (top + 0.02, 0.045), (top + 0.06, 0.05), (top + 0.10, 0.03), (top + 0.11, 0.0)], 8, grain=0),
           (IRON, (-0.03, -0.03, under - 0.03), (0.03, 0.03, under), None),
           (IRON, (-0.018, -0.018, under - 0.12), (0.018, 0.018, under - 0.02), None)]
    return ps + lantern_head(0, 0, under - 0.12, hang=True)

def lean_parts(parts, kx, ky, z0):
    """Lean a list of box and hull parts: each point moves by (z - z0) * (kx, ky), so a post stands a little
    crooked from z0 up. Boxes become hulls (grain x, y, z -> 1, 2, 3)."""
    G = {'x': 1, 'y': 2, 'z': 3, None: 0}
    out = []
    for p in parts:
        if p[0] == 'hull': pts, mat, gr = p[2], p[1], p[3]
        else:
            (x0, y0, za), (x1, y1, zb) = p[1], p[2]
            pts, mat, gr = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (za, zb)], p[0], G[p[3]]
        out.append(('hull', mat, [(x + (z - z0) * kx, y + (z - z0) * ky, z) for x, y, z in pts], gr))
    return out

def keeper_lamp(lit):
    """The lamp keepers' lamp standard, 3.2 tall: a rough granite foot, an iron post leaning a little off true
    (salt wind), a crossbar at 2.2 with upturned ends that the keeper's ladder rests on, and a big four-sided
    lantern with a pierced cap and a ring to lift it by. lit: glowing glass, else dark (ink) glass."""
    glass = GLASS if lit else 'ink'
    foot = [hull(ASHLAR, [(-0.24, -0.22, 0.0), (0.23, -0.24, 0.0), (0.24, 0.22, 0.0), (-0.22, 0.24, 0.0),
                         (-0.19, -0.17, 0.30), (0.17, -0.19, 0.28), (0.19, 0.17, 0.31), (-0.17, 0.18, 0.29), (0.0, 0.0, 0.33)], 0)]
    up = [lathe(IRON, [(0.27, 0.11), (0.36, 0.09), (0.44, 0.06)], 8, grain=0),
          (IRON, (-0.045, -0.045, 0.44), (0.045, 0.045, 2.68), 'z'),
          (IRON, (-0.065, -0.065, 1.20), (0.065, 0.065, 1.27), None),                       # a collar half way up
          (IRON, (-0.30, -0.035, 2.16), (0.30, 0.035, 2.23), None),                         # the ladder rest
          (IRON, (-0.30, -0.035, 2.23), (-0.24, 0.035, 2.33), None), (IRON, (0.24, -0.035, 2.23), (0.30, 0.035, 2.33), None),
          rod(IRON, (-0.04, 1.96), (-0.22, 2.17), 0.05, (-0.025, 0.025)), rod(IRON, (0.04, 1.96), (0.22, 2.17), 0.05, (-0.025, 0.025)),
          (IRON, (-0.10, -0.10, 2.66), (0.10, 0.10, 2.72), None)]
    b = 2.72   # the lantern: a frame round tall glass, a pyramid cap and a lifting ring
    up += [(IRON, (-0.14, -0.14, b), (0.14, 0.14, b + 0.05), None),
           (glass, (-0.10, -0.10, b + 0.05), (0.10, 0.10, b + 0.29), None),
           *[(IRON, (sx * 0.105 - 0.03, sy * 0.105 - 0.03, b + 0.05), (sx * 0.105 + 0.03, sy * 0.105 + 0.03, b + 0.29), None)
             for sx in (-1, 1) for sy in (-1, 1)],
           hull(IRON, [(sx * 0.16, sy * 0.16, b + 0.29) for sx in (-1, 1) for sy in (-1, 1)] + [(sx * 0.16, sy * 0.16, b + 0.32) for sx in (-1, 1) for sy in (-1, 1)]
                + [(sx * 0.03, sy * 0.03, b + 0.42) for sx in (-1, 1) for sy in (-1, 1)]),
           (IRON, (-0.07, -0.02, b + 0.42), (-0.035, 0.02, b + 0.50), None), (IRON, (0.035, -0.02, b + 0.42), (0.07, 0.02, b + 0.50), None),
           (IRON, (-0.07, -0.02, b + 0.47), (0.07, 0.02, b + 0.51), None)]
    return foot + lean_parts(up, 0.028, 0.012, 0.30)

def sign_arm(direction, z, k):
    """A pointing board 0.72 long from the post toward direction (+x, -x, +y, -y)."""
    L, h, t = 0.72, 0.17, 0.025
    poly = [(0.06, z), (L - 0.10, z), (L, z + h / 2), (L - 0.10, z + h), (0.06, z + h)]
    sg = {'+x': 1, '-x': -1, '+y': 1, '-y': -1}[direction]
    if direction in ('+x', '-x'):
        ps = [('pxz', STAVE, [(sg * a, b) for a, b in poly], -t, t, 1)]
        ps += [('ink', (sg * 0.20 - 0.10, -t - 0.006, z + 0.06), (sg * 0.20 + 0.10, t + 0.006, z + 0.11), None)] if sg > 0 else [('ink', (-0.30, -t - 0.006, z + 0.06), (-0.10, t + 0.006, z + 0.11), None)]
    else:
        ps = [('ext', STAVE, [(sg * a, b) for a, b in poly], -t, t, 1)]
        ps += [('ink', (-t - 0.006, min(sg * 0.10, sg * 0.30), z + 0.06), (t + 0.006, max(sg * 0.10, sg * 0.30), z + 0.11), None)]
    return ps

def signpost(arms):
    ps = [(TIMBER, (-0.07, -0.07, 0.0), (0.07, 0.07, 2.30), 'z'), hull(TIMBER, [(sx * 0.09, sy * 0.09, 2.30) for sx in (-1, 1) for sy in (-1, 1)] + [(0, 0, 2.42)]),
          (STONE, (-0.18, -0.18, 0.0), (0.18, 0.18, 0.14), None)]
    for k, d in enumerate(arms): ps += sign_arm(d, 2.02 - 0.24 * k, k)
    return ps

def signpost_old():
    """A forgotten road's signpost, 2.3 tall (request signpost_old_a): signpost_b's post gone grey with weather
    (props/weathered_wood), leaning toward +X off a tilted, half-sunk stone foot, a moss cap on its top. One arm
    still points +X, drooping at the tip, its lettering mostly worn off; the -X arm has snapped off 0.2 out, leaving
    a splintered stub, and lies in the grass at the foot. Tufts of grass grow round the stone."""
    OLD = 'stone.302'
    KX, KY = 0.085, 0.015     # the lean: toward +X, a little toward +Y
    up = [(OLD, (-0.07, -0.07, 0.10), (0.07, 0.07, 2.30), 'z'),
          hull(OLD, [(sx * 0.09, sy * 0.09, 2.30) for sx in (-1, 1) for sy in (-1, 1)] + [(0, 0, 2.42)]),
          hull('grass', [(sx * 0.07, sy * 0.06, 2.33) for sx in (-1, 1) for sy in (-1, 1)] + [(0.02, -0.01, 2.40)], 0)]   # moss on the cap
    # the surviving arm (+X), drooping: its tip has dropped 0.09
    L, h, t, z = 0.72, 0.17, 0.025, 1.98
    dz = lambda x: -0.09 * (x / L) ** 1.5
    poly = [(0.06, z), (L - 0.10, z), (L, z + h / 2), (L - 0.10, z + h), (0.06, z + h)]
    up.append(hull(OLD, [(x, y, zz + dz(x)) for x, zz in poly for y in (-t, t)], 1))
    for x0, x1 in ((0.14, 0.22), (0.30, 0.34)):    # what is left of the lettering: two worn scraps
        up.append(hull('ink', [(x, y, zz + dz(x)) for x in (x0, x1) for y in (-t - 0.006, t + 0.006) for zz in (z + 0.065, z + 0.105)], 0))
    # the broken arm's stub (-X): a short board ending in splinters
    zb = z - 0.24
    up.append(hull(OLD, [(x, y, zz) for x in (-0.06, -0.20) for y in (-t, t) for zz in (zb, zb + h)], 1))
    up.append(hull(OLD, [(x, y, zz) for y in (-t, t) for x, zz in ((-0.20, zb), (-0.20, zb + 0.10), (-0.29, zb + 0.02))], 1))
    up.append(hull(OLD, [(x, y, zz) for y in (-t, t * 0.4) for x, zz in ((-0.20, zb + 0.10), (-0.20, zb + h), (-0.25, zb + h - 0.02))], 1))
    ps = lean_parts(up, KX, KY, 0.0)
    # the stone foot, tilted and half sunk
    ps.append(hull(STONE, [(-0.19, -0.18, 0.0), (0.18, -0.19, 0.0), (0.19, 0.18, 0.0), (-0.18, 0.19, 0.0),
                           (-0.18, -0.17, 0.13), (0.17, -0.18, 0.07), (0.18, 0.17, 0.06), (-0.17, 0.18, 0.12)], 0))
    # the fallen arm, flat in the grass at -X, its broken end toward the post, its point away
    a = math.radians(-14); ca, sa = math.cos(a), math.sin(a)
    X0, Y0 = -0.30, 0.02
    arm = [(0.0, -0.085), (0.38, -0.085), (0.48, 0.0), (0.38, 0.085), (0.0, 0.085), (0.04, 0.02), (-0.03, -0.03)]
    pts = []
    for u, v in arm:
        x, y = X0 - (u * ca - v * sa), Y0 + (u * sa + v * ca)
        pts += [(x, y, 0.0), (x, y, 0.045 + 0.012 * (u / 0.48))]
    ps.append(hull(OLD, pts, 1))
    for x0, x1 in ((-0.52, -0.58),):
        ps.append(hull('ink', [(x, Y0 + (X0 - x) * math.tan(-a) * 0 + dy, zz) for x in (x0, x1) for dy in (-0.02, 0.02) for zz in (0.04, 0.06)], 0))
    # grass round the foot
    for i, (x, y, r) in enumerate(((0.20, 0.10, 0.08), (-0.16, 0.20, 0.07), (0.12, -0.21, 0.065), (-0.22, -0.14, 0.06), (-0.70, 0.12, 0.06))):
        ps.append(blobp('grass', (x, y, r * 0.4), r, sq=0.8, seed=150 + i))
    return ps

LIME = 'bone'
def shrine_box(BZ):
    """The wayside shrine's roofed box from its floor at BZ: a limewashed plank box 0.60 wide and 0.44 deep, open to the front
    (+Y, -Z in glTF) as a candle niche: a blue-painted back with a gold cross, two lit candles on the sill (the sill runs
    0.06 proud in front as a ledge), a planked gable under a steep shingled roof that overhangs the niche, and an iron
    cross on the front gable apex."""
    T = BZ + 0.62    # the box's top (the roof's eave line)
    ps = [(STAVE, (-0.31, -0.22, BZ), (0.31, 0.28, BZ + 0.06), 'x'),                                   # the sill and ledge
          (LIME, (-0.30, -0.22, BZ + 0.06), (0.30, -0.16, T), 'x'),                                    # the back, limewashed
          ('blue', (-0.24, -0.16, BZ + 0.06), (0.24, -0.15, T - 0.04), None),                          # painted inside
          *[(LIME, (sx * 0.30 - 0.06 * (sx > 0), -0.16, BZ + 0.06), (sx * 0.30 + 0.06 * (sx < 0), 0.16, T), 'z') for sx in (-1, 1)],
          *[(TIMBER, (sx * 0.31 - 0.07 * (sx > 0), 0.14, BZ + 0.06), (sx * 0.31 + 0.07 * (sx < 0), 0.22, T), 'z') for sx in (-1, 1)],   # front posts
          (TIMBER, (-0.31, 0.14, T - 0.08), (0.31, 0.22, T), 'x'),                                     # the lintel
          (STAVE, (-0.30, -0.22, T - 0.04), (0.30, 0.16, T), 'x'),                                     # the ceiling
          ('gold', (-0.035, -0.15, BZ + 0.22), (0.035, -0.135, BZ + 0.50), None),                      # the cross on the back
          ('gold', (-0.11, -0.15, BZ + 0.38), (0.11, -0.135, BZ + 0.45), None)]
    for x, h in ((-0.15, 0.16), (0.15, 0.12)):                                                         # two candles, lit
        ps += [lathe('bone', [(0.0, 0.04), (h, 0.04)], 6, c=(x, 0.06, BZ + 0.06), grain=0),
               (GLASS, (x - 0.035, 0.025, BZ + 0.06 + h), (x + 0.035, 0.095, BZ + 0.06 + h + 0.09), None)]
    for gy0, gy1 in ((-0.22, -0.17), (0.16, 0.21)):                                                    # the gables, planked
        ps.append(hull(STAVE, [(x, y, z) for y in (gy0, gy1) for x, z in ((-0.30, T), (0.30, T), (0.0, T + 0.30))], 1))
    for s in (-1, 1):                                                                                  # the roof, two shingled slabs
        ps.append(hull(STAVE, [(x, y, z) for y in (-0.32, 0.36) for x, z in ((s * 0.46, T - 0.08), (s * 0.46, T + 0.00), (0.0, T + 0.36), (0.0, T + 0.44))], 2))
    ps += [(TIMBER, (-0.04, -0.34, T + 0.38), (0.04, 0.38, T + 0.46), 'y'),                            # the ridge board
           (IRON, (-0.025, 0.31, T + 0.44), (0.025, 0.36, T + 0.66), None), (IRON, (-0.08, 0.31, T + 0.55), (0.08, 0.36, T + 0.60), None)]
    return ps

def shrine_wayside(kind):
    """A small roofed wayside shrine, 2.3 tall to its cross (request shrine_wayside_a): 'plinth', the box on a dressed stone pier
    with a base step and a moulded cap, for a town corner; 'post', on a timber post braced under the sill, on a stone
    foot, for a country road."""
    if kind == 'plinth':
        BZ = 1.02
        return [(ASHLAR, (-0.36, -0.30, 0.0), (0.36, 0.34, 0.12), None),
                (DRESSED, (-0.24, -0.20, 0.12), (0.24, 0.22, BZ - 0.08), 'z'),
                hull(ASHLAR, [(x, y, z) for x, y, z in [(sx * 0.24, sy * 0.21, BZ - 0.12) for sx in (-1, 1) for sy in (-1, 1)]
                              + [(sx * 0.33, sy * 0.27, BZ - 0.06) for sx in (-1, 1) for sy in (-1, 1)] + [(sx * 0.33, sy * 0.27, BZ) for sx in (-1, 1) for sy in (-1, 1)]]),
                ] + shrine_box(BZ)
    BZ = 1.08
    return [(ASHLAR, (-0.17, -0.17, 0.0), (0.17, 0.17, 0.12), None),
            (TIMBER, (-0.08, -0.08, 0.0), (0.08, 0.08, BZ), 'z'),
            rod(TIMBER, (-0.06, BZ - 0.42), (-0.26, BZ), 0.06, (-0.03, 0.03)), rod(TIMBER, (0.06, BZ - 0.42), (0.26, BZ), 0.06, (-0.03, 0.03))] + shrine_box(BZ)

# ---------------------------------------------------------------- planter box (request planter_box_a)
MATS.update({'grass.401': 'attachments/herbs', 'red.402': 'attachments/roses',   # the doorstep planters' drawings, reused
             'dirt': None, 'purple': None})                                                                  # soil and lavender, flat
def planter_box(kind):
    """A long timber planter, 1.5 x 0.45 (request planter_box_a): plank sides between corner posts on two sleepers, a cap rail
    round the rim, soil, and a row of greens spilling over the long sides. 'flowers' dots them with red, gold, cream and blue
    heads; 'herbs' is a kitchen-herb box, upright lavender spikes over sage and parsley."""
    hx, hy, T = 0.72, 0.20, 0.36
    ps = [(TIMBER, (x - 0.06, -hy - 0.03, 0.0), (x + 0.06, hy + 0.03, 0.05), 'y') for x in (-0.50, 0.50)]          # sleepers
    for sy in (-1, 1): ps.append((STAVE, (-hx, min(sy * hy, sy * (hy - 0.04)), 0.05), (hx, max(sy * hy, sy * (hy - 0.04)), T), 'x'))   # long sides
    for sx in (-1, 1): ps.append((STAVE, (min(sx * hx, sx * (hx - 0.04)), -hy + 0.04, 0.05), (max(sx * hx, sx * (hx - 0.04)), hy - 0.04, T), 'y'))   # ends
    for sx in (-1, 1):
        for sy in (-1, 1):                                                                                        # corner posts, proud
            x0, y0 = sx * (hx + 0.02), sy * (hy + 0.02)
            ps.append((TIMBER, (min(x0, x0 - sx * 0.08), min(y0, y0 - sy * 0.08), 0.0), (max(x0, x0 - sx * 0.08), max(y0, y0 - sy * 0.08), T + 0.06), 'z'))
    ps += [(TIMBER, (-hx - 0.03, sy * hy - 0.035, T), (hx + 0.03, sy * hy + 0.035, T + 0.04), 'x') for sy in (-1, 1)]   # cap rail
    ps += [(TIMBER, (sx * hx - 0.035, -hy + 0.035, T), (sx * hx + 0.035, hy - 0.035, T + 0.04), 'y') for sx in (-1, 1)]
    ps += [(IRON, (x - 0.025, sy * hy - 0.01 * (sy < 0) - 0.002, 0.10), (x + 0.025, sy * hy + 0.01 * (sy > 0) + 0.002, T - 0.02), None)
           for x in (-0.25, 0.25) for sy in (-1, 1)]                                                              # iron straps
    ps.append(('dirt', (-hx + 0.04, -hy + 0.04, T - 0.06), (hx - 0.04, hy - 0.04, T - 0.01), None))               # soil
    j = rnd(41 if kind == 'flowers' else 47)
    xs = [-0.56 + 0.224 * i for i in range(6)]
    for i, x in enumerate(xs):                                                                                    # the greens
        ps.append(blobp('grass.401', (x + 0.03 * (j() - 0.5), 0.0, T + 0.05), 0.16 + 0.02 * j(), sq=0.75 if kind == 'flowers' else 0.6, seed=50 + i))
    for i, x in enumerate(xs[::2]):                                                                               # trailing over the front and back
        for sy in (-1, 1):
            ps.append(blobp('grass.401', (x + 0.11 + 0.06 * sy, sy * (hy + 0.03), T - 0.02), 0.07, sq=1.5, seed=60 + i + 5 * (sy > 0)))
    if kind == 'flowers':
        cols = ['red.402', 'gold', 'bone', 'blue', 'red.402', 'gold', 'bone']
        for i in range(24):
            x = -0.64 + 1.28 * (i + 0.5 * j()) / 24; y = 0.28 * (j() - 0.5); z = T + 0.12 + 0.05 * j() - 0.06 * abs(y) / 0.14
            ps.append((cols[i % len(cols)], (x - 0.05, y - 0.05, z), (x + 0.05, y + 0.05, z + 0.07), None))
    else:
        for i in range(12):                                                                                       # lavender, the back half
            x = -0.62 + 1.24 * (i + 0.3 + 0.4 * j()) / 12; y = 0.02 + 0.10 * j(); h = 0.30 + 0.05 * j()
            ps += [('grass', (x - 0.015, y - 0.015, T + 0.10), (x + 0.015, y + 0.015, T + h - 0.10), None),
                   hull('purple', [(x + dx, y + dy, z) for dx in (-0.04, 0.04) for dy in (-0.04, 0.04) for z in (T + h - 0.14, T + h - 0.04)] +
                        [(x, y, T + h)])]
        for i, x in enumerate((-0.45, 0.05, 0.50)):                                                               # sage, grey-green, at the front
            ps.append(blobp('grass', (x, -0.10, T + 0.12), 0.10, sq=0.7, seed=70 + i))
    return ps

# ---------------------------------------------------------------- planted urn (request urn_planted_a)
URN_FLOWERS = {'mixed': ['red.402', 'gold', 'bone', 'red.402', 'blue', 'gold'],
               'blue': ['blue', 'bone', 'blue', 'bone', 'blue'],
               'autumn': ['autumn.301', 'gold', 'red.001', 'autumn.301', 'gold']}
def urn_planted(kind):
    """A turned stone urn of flowers, 1.0 tall and 0.6 across the trailing greens (request urn_planted_a): a square
    plinth 0.30 (it sits on a pier cap 0.36 or more: lamppost_newel_a's, the balustrade's end and corner piers),
    a moulded foot, a short stem with a knop, a bowl swelling to 0.52 across under a rolled lip, soil, a mound of
    greens with trails hanging over the lip, and flower heads over them. kind: 'mixed' (red, gold, cream, blue),
    'blue' (blue and white), 'autumn' (rust, gold and red)."""
    ps = [(ASHLAR, (-0.15, -0.15, 0.0), (0.15, 0.15, 0.06), None),
          lathe(DRESSED, [(0.06, 0.14), (0.10, 0.14), (0.14, 0.09)], 10, grain=0),            # the foot
          lathe(DRESSED, [(0.14, 0.075), (0.24, 0.065)], 10, grain=0),                          # the stem
          lathe(ASHLAR, [(0.20, 0.08), (0.22, 0.11), (0.25, 0.11), (0.27, 0.08)], 10, grain=0),  # the knop
          lathe(DRESSED, [(0.26, 0.11), (0.33, 0.19), (0.45, 0.245), (0.54, 0.255)], 12, grain=0),   # the bowl
          lathe(ASHLAR, [(0.53, 0.25), (0.555, 0.285), (0.60, 0.285), (0.615, 0.26)], 12, grain=0),  # the rolled lip
          lathe('dirt', [(0.58, 0.24), (0.60, 0.24)], 12, grain=0)]
    seed = {'mixed': 11, 'blue': 13, 'autumn': 17}[kind]
    j = rnd(seed)
    ps.append(blobp('grass.401', (0, 0, 0.70), 0.22, sq=0.55, seed=seed))                      # the mound of greens
    for i in range(5):
        a = 2 * math.pi * (i + 0.3 * j()) / 5
        ps.append(blobp('grass.401', (0.13 * math.cos(a), 0.13 * math.sin(a), 0.76 + 0.04 * j()), 0.10, sq=0.9, seed=seed + 10 + i))
    for i in range(5):                                                                          # trailing over the lip
        a = 2 * math.pi * (i + 0.5 + 0.3 * j()) / 5; r = 0.28 + 0.015 * j(); L = 0.04 + 0.04 * j()
        ps.append(blobp('grass.401', (r * math.cos(a), r * math.sin(a), 0.58 - L), 0.055, sq=1.0 + 8 * L, seed=seed + 20 + i))
    cols = URN_FLOWERS[kind]
    for i in range(16):                                                                         # flower heads over the greens
        a = 2 * math.pi * (i * 0.618 + 0.1 * j()); r = 0.22 * math.sqrt((i + 0.5) / 16)
        x, y = r * math.cos(a), r * math.sin(a); z = 0.86 + 0.06 * j() - 0.35 * r
        ps.append((cols[i % len(cols)], (x - 0.045, y - 0.045, z), (x + 0.045, y + 0.045, z + 0.07), None))
    for i in range(5):                                                                          # a few on the trails
        a = 2 * math.pi * (i + 0.5) / 5 + 0.3; x, y = 0.30 * math.cos(a), 0.30 * math.sin(a)
        ps.append((cols[(i + 2) % len(cols)], (x - 0.04, y - 0.04, 0.53), (x + 0.04, y + 0.04, 0.595), None))
    return ps

def noticeboard(kind):
    papers = [(-0.55, 1.30, 0.22, 0.28, 'bone'), (-0.26, 1.42, 0.18, 0.22, 'bone'), (-0.02, 1.18, 0.24, 0.30, 'red.001'), (0.28, 1.36, 0.20, 0.26, 'bone'),
              (-0.40, 1.00, 0.20, 0.20, 'bone'), (0.30, 1.02, 0.24, 0.20, 'gold')]
    if kind == 'roofed':   # two posts, a plank board, a little pent roof and pinned notices
        ps = [(TIMBER, (x - 0.06, -0.06, 0.0), (x + 0.06, 0.06, 2.10), 'z') for x in (-0.78, 0.78)]
        ps += [(STAVE, (-0.74, -0.03, 0.86), (0.74, 0.03, 1.78), 'x'), (TIMBER, (-0.80, -0.05, 0.82), (0.80, 0.05, 0.88), 'x'),
               ('ext', STAVE, [(-0.30, 1.98), (0.32, 1.98), (0.32, 2.03), (0.0, 2.24), (-0.30, 2.03)], -0.92, 0.92, 4)]
        ps += [(m, (x, 0.03, z), (x + w, 0.042, z + h), None) for x, z, w, h, m in papers]
        return ps
    ps = [(TIMBER, (-0.06, -0.06, 0.0), (0.06, 0.06, 1.70), 'z'), (STAVE, (-0.42, -0.03, 0.98), (0.42, 0.03, 1.58), 'x'),
          hull(TIMBER, [(-0.46, -0.05, 1.58), (0.46, -0.05, 1.58), (-0.46, 0.05, 1.58), (0.46, 0.05, 1.58), (0, -0.05, 1.74), (0, 0.05, 1.74)])]
    ps += [(m, (x * 0.6, 0.03, z * 0.8 + 0.12), (x * 0.6 + w * 0.8, 0.042, z * 0.8 + 0.12 + h * 0.8), None) for x, z, w, h, m in papers[:4]]
    return ps

def guild_notices(seed, face=1):
    """Dozens of notices pinned over the guild board's face (the +Y side, or -Y with face=-1): a staggered, jittered
    scatter of paper rectangles, cream and plaster-white with a few gold, some sealed with a red wax square; a few
    gaps, and the middle of the top rows left clear for the guild shield."""
    import random
    rnd = random.Random(seed)
    ps, y0 = [], 0.045
    for r in range(5):
        for c in range(9 if r % 2 == 0 else 8):
            cx = -2.06 + c * 0.515 + (0.2575 if r % 2 else 0.0) + rnd.uniform(-0.08, 0.08)
            cz = 1.08 + r * 0.29 + rnd.uniform(-0.05, 0.05)
            if rnd.random() < 0.16 or (abs(cx) < 0.40 and cz > 1.80): continue
            w, h = rnd.uniform(0.20, 0.34), rnd.uniform(0.16, 0.27)
            m = rnd.choice(['bone', 'bone', 'bone.301', 'bone.301', 'bone.301', 'gold'])
            lift = 0.005 * ((r % 2) * 2 + c % 2)      # overlapping neighbours sit a hair apart, never coplanar
            a, b = y0 + lift, y0 + lift + 0.012
            ps.append((m, (cx - w / 2, a if face > 0 else -b, cz - h / 2), (cx + w / 2, b if face > 0 else -a, cz + h / 2), None))
            if rnd.random() < 0.38:                    # a red wax seal near the foot of the sheet
                ps.append(('red.001', (cx - 0.04, b if face > 0 else -(b + 0.012), cz - h / 2 + 0.03), (cx + 0.04, b + 0.012 if face > 0 else -b, cz - h / 2 + 0.11), None))
    return ps

def guild_shield(f):
    """The guild's shield pinned at the top middle of a board face (f = +1 front, -1 back): a gold rim, a red field."""
    y = f * 0.04
    rim = [(0.0, 1.92), (0.22, 2.08), (0.22, 2.40), (-0.22, 2.40), (-0.22, 2.08)]
    fld = [(0.0, 1.98), (0.17, 2.11), (0.17, 2.35), (-0.17, 2.35), (-0.17, 2.11)]
    return [('pxz', 'gold', rim, min(y, y + f * 0.03), max(y, y + f * 0.03), 1),
            ('pxz', 'red.001', fld, min(y + f * 0.03, y + f * 0.04), max(y + f * 0.03, y + f * 0.04), 1)]

GUILD_X = 2.35   # the guild board's post centres
GUILD_LX, GUILD_LY, GUILD_LZ = 2.36, 0.42, 2.40   # a guild-board lantern's glass centre (front face; the back's is mirrored)
def guild_lantern(x, y, top):
    """A lantern on an iron hook under the guild board's roof: a rod from the roof's underside (top) down to the lantern."""
    return [(IRON, (x - 0.015, y - 0.015, 2.64), (x + 0.015, y + 0.015, top), None)] + lantern_head(x, y, 2.64, hang=True)
def noticeboard_guild(kind):
    """The guild notice wall (request noticeboard_guild_a), 5.0 x 1.2 x 3.2: two heavy posts on stone pads, a plank
    board 4.6 wide framed in timber, dozens of notices round a gold-and-red guild shield, a little tiled
    roof 5.0 long and a lit lantern hung under the eave at each end, in front of the post. 'pent': the roof falls to
    the front (+Y, -Z in glTF), notices on the front only. 'double': freestanding, a gabled roof and notices on both faces."""
    X = GUILD_X
    ps = []
    for sx in (-1, 1):
        x = sx * X
        ps += [(ASHLAR, (x - 0.20, -0.22, 0.0), (x + 0.20, 0.22, 0.18), None),
               (TIMBER, (x - 0.10, -0.10, 0.18), (x + 0.10, 0.10, 2.86), 'z'),
               rod(TIMBER, (x - sx * 0.10, 2.36), (x - sx * 0.46, 2.76), 0.09, (-0.05, 0.05))]                   # a knee brace up to the plate
    # the board: vertical planks between a sill rail and a head rail, and the top plate on the posts
    ps += [(STAVE, (-2.30, -0.04, 0.92), (2.30, 0.04, 2.56), 'z'),
           (TIMBER, (-2.34, -0.07, 0.84), (2.34, 0.07, 0.96), 'x'),
           (TIMBER, (-2.34, -0.07, 2.52), (2.34, 0.07, 2.68), 'x'),
           (TIMBER, (-2.50, -0.11, 2.74), (2.50, 0.11, 2.86), 'x')]
    ps += guild_notices(7)
    faces = (1,) if kind == 'pent' else (1, -1)
    for f in faces: ps += guild_shield(f)
    if kind == 'pent':
        # a single slope of tiles, high at the back, falling over the board's face; rafters under it at the posts
        ps += [('ext', 'roof', [(-0.62, 3.06), (0.64, 2.66), (0.64, 2.76), (-0.62, 3.20)], -2.50, 2.50, 4),
               (TIMBER, (-2.50, 0.56, 2.60), (2.50, 0.64, 2.72), 'x')]                                             # a fascia under the eave
        ps += [rod(TIMBER, (-0.56, 3.00), (0.60, 2.64), 0.10, (sx * X - 0.06, sx * X + 0.06), plane='y') for sx in (-1, 1)]
        return ps + guild_lantern(-GUILD_LX, GUILD_LY, 2.78) + guild_lantern(GUILD_LX, GUILD_LY, 2.78)
    # double: a low gable over both faces, the ridge along the board
    ps += guild_notices(19, face=-1)
    ps += [('ext', 'roof', [(-0.64, 2.80), (0.0, 3.14), (0.0, 3.24), (-0.64, 2.90)], -2.50, 2.50, 4),
           ('ext', 'roof', [(0.0, 3.14), (0.64, 2.80), (0.64, 2.90), (0.0, 3.24)], -2.50, 2.50, 4)]
    ps += [(TIMBER, (-2.50, sy - 0.04, 2.74), (2.50, sy + 0.04, 2.86), 'x') for sy in (-0.60, 0.60)]          # eave plates
    ps += [(TIMBER, (sx * X - 0.06, -0.64, 2.70), (sx * X + 0.06, 0.64, 2.80), 'y') for sx in (-1, 1)]         # tie beams under them
    ps += [(TIMBER, (sx * X - 0.06, -0.06, 2.86), (sx * X + 0.06, 0.06, 3.12), 'z') for sx in (-1, 1)]         # king posts to the ridge
    ps += [rod(TIMBER, (sy * 0.58, 2.80), (0.0, 3.10), 0.10, (sx * X - 0.06, sx * X + 0.06), plane='y') for sx in (-1, 1) for sy in (-1, 1)]
    return ps + guild_lantern(GUILD_LX, GUILD_LY, 2.96) + guild_lantern(-GUILD_LX, -GUILD_LY, 2.96)   # one to light each face

def pump(kind):
    if kind == 'iron':     # a cast-iron pump on a stone step, spout over a stone trough
        ps = [(ASHLAR, (-0.30, -0.30, 0.0), (0.30, 0.30, 0.20), None), lathe(IRON, [(0.20, 0.13), (0.30, 0.10), (1.20, 0.09), (1.34, 0.12)], 8, grain=0),
              lathe(IRON, [(1.34, 0.08), (1.44, 0.03)], 8, grain=0), (IRON, (-0.035, 0.05, 0.98), (0.035, 0.36, 1.06), None), (IRON, (-0.035, 0.30, 0.90), (0.035, 0.36, 1.00), None),
              rod(IRON, (0.0, 1.28), (-0.55, 1.62), 0.05, (-0.025, 0.025), plane='y'), (IRON, (-0.03, -0.04, 1.24), (0.03, 0.04, 1.34), None)]
        ps += [(STONE, (-0.32, 0.22, 0.0), (0.32, 0.28, 0.40), None), (STONE, (-0.32, 0.78, 0.0), (0.32, 0.84, 0.40), None),
               (STONE, (-0.38, 0.22, 0.0), (-0.32, 0.84, 0.40), None), (STONE, (0.32, 0.22, 0.0), (0.38, 0.84, 0.40), None),
               (STONE, (-0.32, 0.28, 0.0), (0.32, 0.78, 0.12), None), (WATER, (-0.32, 0.28, 0.30), (0.32, 0.78, 0.33), None)]
        return ps
    # a boxed timber pump with a lead spout and an iron handle, over a round stone basin
    ps = [(STAVE, (-0.13, -0.13, 0.0), (0.13, 0.13, 1.50), 'z'), hull(TIMBER, [(sx * 0.17, sy * 0.17, 1.50) for sx in (-1, 1) for sy in (-1, 1)] + [(0, 0, 1.68)]),
          (IRON, (-0.04, 0.13, 0.86), (0.04, 0.42, 0.94), None), (IRON, (-0.04, 0.36, 0.78), (0.04, 0.42, 0.88), None),
          rod(IRON, (0.13, 1.30), (0.55, 1.10), 0.05, (-0.025, 0.025)), (IRON, (0.13, -0.03, 1.26), (0.18, 0.03, 1.34), None)]
    ps += [shift_part(p, 0, 0.62) for p in ring(STONE, [(0.0, 0.40), (0.42, 0.40)], 0.10, 10, grain=0)]
    ps += [shift_part(lathe(STONE, [(0.0, 0.32), (0.10, 0.32)], 10, grain=0), 0, 0.62), shift_part(lathe(WATER, [(0.32, 0.31), (0.35, 0.31)], 10, grain=0), 0, 0.62)]
    return ps

def shift_part(p, dx, dy, dz=0.0):
    return ('hull', p[1], [(x + dx, y + dy, z + dz) for x, y, z in p[2]], p[3])

def fountain(kind):
    if kind == 'large':    # an octagonal basin, a column with an upper bowl, water in both
        ps = ring(ASHLAR, [(0.0, 1.30), (0.50, 1.30)], 0.18, 8, rot=22.5, grain=0) + ring(ASHLAR, [(0.50, 1.38), (0.60, 1.38)], 0.30, 8, rot=22.5, grain=0)
        ps += [lathe(STONE, [(0.0, 1.14), (0.10, 1.14)], 8, rot=22.5, grain=0), lathe(WATER, [(0.36, 1.14), (0.40, 1.14)], 8, rot=22.5, grain=0),
               lathe(DRESSED, [(0.0, 0.32), (0.50, 0.24), (1.20, 0.17)], 8, grain=0)]
        ps += ring(ASHLAR, [(1.20, 0.30), (1.32, 0.55), (1.40, 0.58)], 0.07, 10, grain=0)
        ps += [lathe(WATER, [(1.30, 0.50), (1.33, 0.50)], 10, grain=0), lathe(DRESSED, [(1.33, 0.10), (1.60, 0.07), (1.72, 0.12), (1.80, 0.04)], 8, grain=0)]
        return ps
    # a small round trough fountain: a basin and a short spouting column at its back
    ps = ring(STONE, [(0.0, 0.80), (0.48, 0.80)], 0.14, 12, grain=0) + ring(ASHLAR, [(0.46, 0.86), (0.54, 0.86)], 0.22, 12, grain=0)
    ps += [lathe(STONE, [(0.0, 0.66), (0.10, 0.66)], 12, grain=0), lathe(WATER, [(0.36, 0.66), (0.40, 0.66)], 12, grain=0),
           (ASHLAR, (-0.20, -0.86, 0.0), (0.20, -0.56, 1.30), None), hull(ASHLAR, [(sx * 0.24, -0.88 + sy * 0.0 + (0.34 if sy else 0), 1.30) for sx in (-1, 1) for sy in (0, 1)] + [(0, -0.71, 1.48)]),
           (IRON, (-0.03, -0.56, 0.86), (0.03, -0.30, 0.92), None)]
    return ps

def market_cross():
    """Three octagonal steps, a tall shaft and a stone cross: the centre of a market square."""
    return [lathe(ASHLAR, [(0.0, 1.30), (0.22, 1.30)], 8, rot=22.5, grain=0), lathe(ASHLAR, [(0.20, 0.98), (0.42, 0.98)], 8, rot=22.5, grain=0),
            lathe(ASHLAR, [(0.40, 0.66), (0.62, 0.66)], 8, rot=22.5, grain=0), lathe(DRESSED, [(0.60, 0.32), (0.90, 0.28)], 8, rot=22.5, grain=0),
            lathe(DRESSED, [(0.90, 0.18), (3.10, 0.14)], 8, rot=22.5, grain=3), lathe(DRESSED, [(3.08, 0.19), (3.20, 0.19)], 8, rot=22.5, grain=0),
            (DRESSED, (-0.08, -0.08, 3.20), (0.08, 0.08, 3.84), None), (DRESSED, (-0.32, -0.08, 3.44), (0.32, 0.08, 3.60), None)]

def hitching(kind):
    def ring_(x, y, z):   # an iron tie ring on a post face, 0.12 across
        return [(IRON, (x - 0.06, y, z - 0.06), (x + 0.06, y + 0.04, z - 0.02), None), (IRON, (x - 0.06, y, z + 0.02), (x + 0.06, y + 0.04, z + 0.06), None),
                (IRON, (x - 0.06, y, z - 0.02), (x - 0.02, y + 0.04, z + 0.02), None), (IRON, (x + 0.02, y, z - 0.02), (x + 0.06, y + 0.04, z + 0.02), None)]
    if kind == 'post':
        return [(TIMBER, (-0.09, -0.09, 0.0), (0.09, 0.09, 1.15), 'z'), hull(TIMBER, [(sx * 0.11, sy * 0.11, 1.15) for sx in (-1, 1) for sy in (-1, 1)] + [(0, 0, 1.26)])] + ring_(0, 0.09, 0.95)
    L = 1.0 if kind == 'rail' else 1.3
    ps = [(TIMBER, (x - 0.08, -0.08, 0.0), (x + 0.08, 0.08, 1.08), 'z') for x in (-L, L)]
    ps += [(TIMBER, (-L - 0.12, -0.06, 0.94), (L + 0.12, 0.06, 1.04), 'x')] + ring_(-L / 2, 0.06, 0.88) + ring_(L / 2, 0.06, 0.88)
    if kind == 'trough': ps += shift(trough('water'), 0, 0.55, 0)
    return ps

def pole(kind):
    """A tall pole for bunting across a square: its hook at 3.2, the lines' mount height."""
    ps = [(STONE, (-0.20, -0.20, 0.0), (0.20, 0.20, 0.18), None), (IRON, (-0.03, 0.06, 3.17), (0.03, 0.12, 3.25), None)]
    if kind == 'plain': return ps + [lathe(TIMBER, [(0.18, 0.07), (3.60, 0.05)], 8, grain=3), lathe('gold', [(3.60, 0.08), (3.72, 0.05)], 8, grain=0)]
    ps += [lathe(TIMBER, [(0.18, 0.08), (4.40, 0.05)], 8, grain=3), lathe('gold', [(4.40, 0.09), (4.52, 0.05)], 8, grain=0)]
    for z, m in ((0.9, 'red.001'), (1.9, 'red.001'), (2.9, 'red.001')):   # painted bands
        ps.append(lathe(m, [(z, 0.085), (z + 0.30, 0.08)], 8, grain=0))
    return ps

def crown_post():
    """The Crown Post (request post_crown_a): a tall carved timber post on a stone foot, 0.6 square and 3.8 tall, with a
    gilt crown on top, a named landmark at a street corner. A square base block, an octagonal shaft carved with
    collars and two painted bands, a flared capital and abacus, then the crown: a gold band with four tall points on the
    diagonals and four short ones between, round a red cap, an orb and a cross."""
    G, R = 'gold', 'red.001'
    ps = [(ASHLAR, (-0.30, -0.30, 0.0), (0.30, 0.30, 0.20), None),
          hull(ASHLAR, [(sx * 0.30, sy * 0.30, 0.20) for sx in (-1, 1) for sy in (-1, 1)] + [(sx * 0.23, sy * 0.23, 0.27) for sx in (-1, 1) for sy in (-1, 1)]),
          (TIMBER, (-0.20, -0.20, 0.27), (0.20, 0.20, 0.78), 'z'),                                                    # the square base block
          hull(TIMBER, [(sx * 0.20, sy * 0.20, 0.78) for sx in (-1, 1) for sy in (-1, 1)] + [(sx * 0.155, sy * 0.155, 0.86) for sx in (-1, 1) for sy in (-1, 1)]),
          lathe(TIMBER, [(0.84, 0.17), (2.74, 0.15)], 8, rot=22.5, grain=3)]                                          # the octagonal shaft
    for z in (1.10, 1.78, 2.42):                                                                                       # carved collars
        ps.append(lathe(TIMBER, [(z, 0.17), (z + 0.03, 0.20), (z + 0.09, 0.20), (z + 0.12, 0.17)], 8, rot=22.5, grain=0))
    ps += [lathe(R, [(1.36, 0.17), (1.62, 0.165)], 8, rot=22.5, grain=0), lathe(G, [(1.46, 0.172), (1.52, 0.171)], 8, rot=22.5, grain=0),
           lathe(R, [(2.04, 0.162), (2.28, 0.158)], 8, rot=22.5, grain=0),
           lathe(TIMBER, [(2.74, 0.16), (2.84, 0.22), (2.94, 0.27)], 8, rot=22.5, grain=0),                              # the flared capital
           (TIMBER, (-0.28, -0.28, 2.94), (0.28, 0.28, 3.04), None),                                                   # the abacus
           lathe(G, [(3.04, 0.22), (3.10, 0.25), (3.22, 0.25)], 8, rot=22.5, grain=0),                                  # the crown's band
           lathe(R, [(3.22, 0.20), (3.38, 0.18), (3.50, 0.10), (3.54, 0.03)], 8, rot=22.5, grain=0)]                    # its red cap
    for i in range(8):                                                                                                 # the points: tall on the diagonals
        a = math.radians(45 + 45 * i); c, s_ = math.cos(a), math.sin(a); top = 3.56 if i % 2 == 0 else 3.40; w = 0.08 if i % 2 == 0 else 0.065
        P_ = lambda r, t, z: (r * c - t * s_, r * s_ + t * c, z)
        ps.append(hull(G, [P_(r, t, 3.20) for r in (0.19, 0.255) for t in (-w, w)] + [P_(0.20, 0, top), P_(0.245, 0, top)]))
        if i % 2 == 0: ps.append(lathe(G, [(top - 0.02, 0.0), (top + 0.02, 0.035), (top + 0.06, 0.0)], 6, c=(0.222 * c, 0.222 * s_, 0), grain=0))
    ps += [lathe(G, [(3.52, 0.04), (3.56, 0.08), (3.63, 0.08), (3.67, 0.04)], 8, grain=0),                          # the orb
           (G, (-0.032, -0.032, 3.67), (0.032, 0.032, 3.80), None), (G, (-0.09, -0.032, 3.71), (0.09, 0.032, 3.77), None)]   # and its cross
    return ps


# ---------------------------------------------------------------- farmyard
HAYM, CRUST, ENDG = 'gold.302', 'autumn.302', 'wood.303'
def blobp(mat, c, r, sq=1.0, n=10, seed=1):
    """A small irregular lump (heads, hands, loaves): two rings and two poles, jittered."""
    j = rnd(seed); pts = []
    for zz, rr in ((-0.6, 0.8), (0.0, 1.0), (0.6, 0.8)):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (zz > 0)) / n; k = r * rr * (0.88 + 0.24 * j())
            pts.append((c[0] + k * math.cos(a), c[1] + k * math.sin(a), c[2] + zz * r * sq))
    pts += [(c[0], c[1], c[2] - r * sq), (c[0], c[1], c[2] + r * sq)]
    return hull(mat, pts)

def rnd(seed):
    s_ = [seed]
    def r():
        s_[0] = (s_[0] * 1103515245 + 12345) & 0x7fffffff
        return s_[0] / 0x7fffffff
    return r

def scarecrow(coat, tilt):
    ps = [(TIMBER, (-0.04, -0.04, 0.0), (0.04, 0.04, 1.92), 'z'), (TIMBER, (-0.58, -0.035, 1.40), (0.58, 0.035, 1.47), 'x'),
          blobp(BURLAP, (0, 0, 1.98), 0.14, seed=3),
          lathe(HAYM, [(2.08, 0.24), (2.11, 0.24)], 10, c=(0, 0, 0), grain=0),
          lathe(HAYM, [(2.10, 0.13), (2.22, 0.11), (2.27 + tilt, 0.04)], 8, grain=0),
          hull(coat, [(-0.18, -0.09, 1.50), (0.18, -0.09, 1.50), (-0.18, 0.09, 1.50), (0.18, 0.09, 1.50),
                      (-0.24, -0.11, 0.95), (0.24, -0.11, 0.95), (-0.24, 0.11, 0.95), (0.24, 0.11, 0.95)]),
          (coat, (-0.50, -0.07, 1.30), (-0.14, 0.07, 1.50), 'x'), (coat, (0.14, -0.07, 1.30), (0.50, 0.07, 1.50), 'x')]
    for s_ in (-1, 1): ps.append(blobp(HAYM, (s_ * 0.56, 0, 1.36), 0.07, sq=1.3, seed=5 + s_))
    ps.append(blobp(HAYM, (0, 0, 0.92), 0.12, sq=0.7, seed=9))   # straw poking out under the coat
    return ps

def skep(x=0.0, y=0.0, z=0.0):
    return [lathe(HAYM, [(z, 0.22), (z + 0.14, 0.21), (z + 0.27, 0.16), (z + 0.35, 0.08), (z + 0.38, 0.0)], 10, c=(x, y, 0), grain=1),
            ('ink', (x - 0.05, y + 0.19, z), (x + 0.05, y + 0.23, z + 0.05), None)]

def beehive(kind):
    if kind == 'single':   # one skep on a stool, under a small straw hood
        ps = [(TIMBER, (-0.26, -0.26, 0.44), (0.26, 0.26, 0.50), 'x')] + [(TIMBER, (sx * 0.20 - 0.03, sy * 0.20 - 0.03, 0), (sx * 0.20 + 0.03, sy * 0.20 + 0.03, 0.44), 'z') for sx in (-1, 1) for sy in (-1, 1)]
        return ps + skep(0, 0, 0.50) + [lathe(HAYM, [(0.86, 0.32), (0.94, 0.24), (1.02, 0.04)], 10, grain=1)]
    ps = [(STAVE, (-0.85, -0.25, 0.44), (0.85, 0.25, 0.50), 'x')] + [(TIMBER, (x - 0.04, -0.20, 0), (x + 0.04, 0.20, 0.44), 'z') for x in (-0.7, 0.7)]
    for x in (-0.55, 0.0, 0.55): ps += skep(x, 0, 0.50)
    return ps

def chicken(x, y, rot, m='bone'):
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    T = lambda u, v, w: (x + u * ca - v * sa, y + u * sa + v * ca, w)
    body = [T(u, v, w) for u, v, w in [(-0.11, -0.06, 0.10), (-0.11, 0.06, 0.10), (0.08, -0.07, 0.08), (0.08, 0.07, 0.08), (-0.12, 0, 0.22), (0.06, -0.06, 0.18),
                                       (0.06, 0.06, 0.18), (0.0, 0.0, 0.06), (-0.16, 0.0, 0.25)]]
    head = [T(u, v, w) for u, v, w in [(0.08, -0.035, 0.18), (0.08, 0.035, 0.18), (0.15, 0, 0.20), (0.10, 0, 0.28), (0.12, 0, 0.17)]]
    return [hull(m, body), hull(m, head), hull('red.001', [T(0.09, -0.012, 0.27), T(0.09, 0.012, 0.27), T(0.13, 0, 0.25), T(0.10, 0, 0.31)]),
            hull('gold', [T(dx, dy, w) for dx in (-0.01, 0.01) for dy in (-0.012, 0.012) for w in (0.0, 0.07)])]   # the leg

def coop(kind):
    if kind == 'hut':   # a raised plank hen house with a ramp, and two hens
        ps = [(TIMBER, (sx * 0.45 - 0.04, sy * 0.35 - 0.04, 0.0), (sx * 0.45 + 0.04, sy * 0.35 + 0.04, 0.42), 'z') for sx in (-1, 1) for sy in (-1, 1)]
        ps += [(STAVE, (-0.52, -0.42, 0.40), (0.52, 0.42, 1.05), 'x'), ('ext', STAVE, [(-0.50, 1.02), (0.50, 1.02), (0.50, 1.08), (0.0, 1.38), (-0.50, 1.08)], -0.60, 0.60, 4),
               ('ink', (-0.12, 0.42, 0.42), (0.12, 0.44, 0.68), None), rod(STAVE, (0.43, 0.44), (1.05, 0.0), 0.06, (-0.12, 0.12), plane='y')]
        for t in (0.25, 0.5, 0.75):
            ps.append((TIMBER, (-0.12, 0.43 + 0.62 * t - 0.02, 0.44 - 0.44 * t + 0.02), (0.12, 0.43 + 0.62 * t + 0.02, 0.44 - 0.44 * t + 0.05), 'x'))
        return ps + chicken(0.6, 1.2, 200) + chicken(-0.5, 0.9, 30, 'gold')
    # an A-frame ark along X: plank sides, a dark door at one end, a hen beside it
    ps = [('ext', STAVE, [(-0.55, 0.0), (0.55, 0.0), (0.0, 0.85)], -0.80, 0.80, 4), ('ink', (0.80, -0.14, 0.0), (0.81, 0.14, 0.32), None),
          ('ext', TIMBER, [(-0.62, 0.0), (-0.52, 0.0), (0.04, 0.92), (-0.04, 0.92)], -0.84, -0.76, 4), ('ext', TIMBER, [(0.52, 0.0), (0.62, 0.0), (0.04, 0.92), (-0.04, 0.92)], -0.84, -0.76, 4)]
    return ps + chicken(1.1, 0.4, 160, 'gold')

def haystack(kind):
    if kind == 'rick':   # a round rick on a pole, its top drawn in
        return [lathe(HAYM, [(0.0, 0.95), (0.55, 1.05), (1.30, 0.85), (1.95, 0.35), (2.15, 0.08)], 12, grain=1),
                lathe(TIMBER, [(2.0, 0.05), (2.55, 0.04)], 6, grain=3), lathe(TIMBER, [(1.30, 0.86), (1.36, 0.86)], 12, grain=0)]
    # a long loaf-shaped rick along X with a thatched ridge, roped down
    pts = []
    for x in (-1.5, -1.3, 1.3, 1.5):
        e = 0.2 if abs(x) > 1.4 else 0.0
        pts += [(x, -0.8 + e, 0.0), (x, 0.8 - e, 0.0), (x, -0.85 + e, 0.8), (x, 0.85 - e, 0.8), (x, -0.4 + e, 1.5 - e), (x, 0.4 - e, 1.5 - e), (x, 0.0, 1.85 - 1.5 * e)]
    ps = [hull(HAYM, pts, 1)]
    for x in (-0.7, 0.0, 0.7):
        ps.append(hull(TIMBER, [(x - 0.025, yy, zz) for yy, zz in ((-0.87, 0.6), (0.87, 0.6), (-0.45, 1.53), (0.45, 1.53), (0, 1.88))] + [(x + 0.025, yy, zz) for yy, zz in ((-0.87, 0.6), (0.87, 0.6), (-0.45, 1.53), (0.45, 1.53), (0, 1.88))]))
    return ps

def log_stack(x0, x1, rows, y0, D, r=0.11):
    """Logs into the store (along Y), sawn ends to the front, rows bottom up."""
    ps, z = [], 0.08
    for k in range(rows):
        x = x0 + (r if k % 2 else 0.0)
        while x + 2 * r <= x1:
            cx, cz = x + r, z + r
            ps += [lathe(TIMBER, [(y0, r), (y0 + D, r)], 6, axis='y', c=(cx, 0, cz), grain=2),
                   lathe(ENDG, [(y0 + D - 0.004, r - 0.012), (y0 + D + 0.012, r - 0.012)], 6, axis='y', c=(cx, 0, cz), grain=0)]
            x += 2 * r + 0.006
        z += 2 * r * 0.86
    return ps

def woodshed(kind):
    W = 1.3 if kind == 'long' else 0.75
    ps = [(TIMBER, (x - 0.06, -0.50 - 0.06, 0.0), (x + 0.06, -0.50 + 0.06, 2.10), 'z') for x in (-W, W)]
    ps += [(TIMBER, (x - 0.06, 0.50 - 0.06, 0.0), (x + 0.06, 0.50 + 0.06, 1.75), 'z') for x in (-W, W)]
    ps += [('ext', STAVE, [(-0.68, 2.10), (0.72, 1.66), (0.72, 1.72), (-0.68, 2.16)], -W - 0.15, W + 0.15, 4),
           (TIMBER, (-W - 0.06, -0.56, 1.98), (W + 0.06, -0.44, 2.08), 'x'), (TIMBER, (-W - 0.06, 0.44, 1.64), (W + 0.06, 0.56, 1.74), 'x'),
           (STAVE, (-W + 0.06, -0.54, 0.0), (W - 0.06, -0.48, 1.95), 'z'),
           (TIMBER, (-W, -0.45, 0.0), (W, -0.37, 0.07), 'x'), (TIMBER, (-W, 0.30, 0.0), (W, 0.38, 0.07), 'x')]
    ps += log_stack(-W + 0.08, W - 0.08, 6 if kind == 'long' else 3, -0.46, 0.86)
    if kind != 'long':
        ps += [lathe(TIMBER, [(0.0, 0.22), (0.42, 0.22)], 8, c=(W + 0.55, 0.40, 0), grain=3), lathe(ENDG, [(0.415, 0.21), (0.43, 0.21)], 8, c=(W + 0.55, 0.40, 0), grain=0)]
    return ps

# ---------------------------------------------------------------- smithy
def anvil():
    ps = [lathe(TIMBER, [(0.0, 0.27), (0.48, 0.25)], 8, grain=3), lathe(ENDG, [(0.475, 0.24), (0.49, 0.24)], 8, grain=0),
          hull(IRON, [(-0.18, -0.12, 0.49), (0.18, -0.12, 0.49), (-0.18, 0.12, 0.49), (0.18, 0.12, 0.49), (-0.10, -0.07, 0.62), (0.10, -0.07, 0.62), (-0.10, 0.07, 0.62), (0.10, 0.07, 0.62)]),
          hull(IRON, [(-0.24, -0.11, 0.62), (0.18, -0.11, 0.62), (-0.24, 0.11, 0.62), (0.18, 0.11, 0.62), (-0.24, -0.11, 0.76), (0.18, -0.11, 0.76), (-0.24, 0.11, 0.76), (0.18, 0.11, 0.76)]),
          hull(IRON, [(0.18, -0.09, 0.66), (0.18, 0.09, 0.66), (0.18, -0.10, 0.76), (0.18, 0.10, 0.76), (0.44, 0.0, 0.74), (0.44, 0.0, 0.76)]),   # the horn
          (IRON, (-0.20, -0.03, 0.76), (0.10, 0.03, 0.80), None)]   # a hammer lying on the face
    return ps

def forge():
    """A stone hearth against a back wall, a bed of glowing coals, a hood and chimney, and bellows."""
    ps = [(ASHLAR, (-0.75, -0.55, 0.0), (0.75, -0.25, 2.40), None),
          (STONE, (-0.70, -0.25, 0.0), (0.70, 0.45, 0.75), None),
          (GLASS, (-0.40, -0.15, 0.75), (0.40, 0.30, 0.79), None)]
    j = rnd(21)
    for i in range(7): ps.append(blobp('ink', (-0.32 + 0.11 * i, -0.05 + 0.25 * j(), 0.80), 0.06, sq=0.5, seed=30 + i))
    ps += [hull(ASHLAR, [(-0.80, -0.25, 1.55), (0.80, -0.25, 1.55), (-0.80, 0.45, 1.55), (0.80, 0.45, 1.55), (-0.30, -0.25, 2.30), (0.30, -0.25, 2.30), (-0.30, 0.05, 2.30), (0.30, 0.05, 2.30)]),
           (ASHLAR, (-0.30, -0.55, 2.30), (0.30, 0.05, 3.10), None),
           hull(BURLAP, [(0.72, -0.10, 0.45), (0.72, 0.30, 0.45), (1.35, 0.05, 0.40), (1.35, 0.15, 0.40), (0.72, -0.05, 0.65), (0.72, 0.25, 0.65), (1.30, 0.10, 0.48)]),
           (TIMBER, (0.95, 0.00, 0.0), (1.05, 0.20, 0.45), 'z'), rod(TIMBER, (1.30, 0.50), (1.65, 0.85), 0.05, (0.07, 0.13))]
    return ps

def quench_tub():
    pr = [(0.0, 0.33), (0.45, 0.36)]
    ps = ring(STAVE, pr, 0.045, 8) + [lathe(STAVE, [(0.0, 0.32), (0.05, 0.32)], 8)]
    for z0 in (0.06, 0.32): ps += ring(IRON, [(z0, barrel_r(pr, z0) + 0.022), (z0 + 0.07, barrel_r(pr, z0 + 0.07) + 0.022)], 0.04, 8, grain=0)
    ps += [lathe(WATER, [(0.36, 0.33), (0.39, 0.33)], 8, grain=0), rod(IRON, (0.12, 0.30), (0.35, 0.75), 0.04, (-0.02, 0.02))]   # tongs left in it
    return ps

def tool_rack():
    """A standing rack: two posts and a rail, tongs and hammers hung on pegs, a sledge leaning on it."""
    ps = [(TIMBER, (x - 0.05, -0.05, 0.0), (x + 0.05, 0.05, 1.60), 'z') for x in (-0.65, 0.65)]
    ps += [(TIMBER, (-0.72, -0.04, 1.45), (0.72, 0.04, 1.55), 'x'), (TIMBER, (-0.72, -0.30, 0.0), (-0.58, 0.30, 0.08), 'y'), (TIMBER, (0.58, -0.30, 0.0), (0.72, 0.30, 0.08), 'y')]
    for i, x in enumerate((-0.45, -0.22, 0.0, 0.22, 0.45)):
        if i % 2: ps += [(IRON, (x - 0.02, 0.04, 0.90), (x + 0.02, 0.08, 1.48), None), (IRON, (x - 0.07, 0.04, 0.84), (x + 0.07, 0.08, 0.92), None)]   # tongs
        else: ps += [(TIMBER, (x - 0.02, 0.04, 1.05), (x + 0.02, 0.08, 1.48), 'z'), (IRON, (x - 0.08, 0.03, 1.00), (x + 0.08, 0.09, 1.08), None)]  # hammers
    ps += [rod(TIMBER, (0.30, 0.0), (0.06, 1.30), 0.05, (0.62, 0.68), plane='y'), hull(IRON, [(0.58, 0.24, 0.0), (0.72, 0.24, 0.0), (0.58, 0.40, 0.0), (0.72, 0.40, 0.0),
                                                                                              (0.58, 0.26, 0.14), (0.72, 0.26, 0.14), (0.58, 0.38, 0.14), (0.72, 0.38, 0.14)])]
    return ps

def grindstone():
    ps = [(TIMBER, (x - 0.05, -0.30, 0.0), (x + 0.05, 0.30, 0.08), 'y') for x in (-0.25, 0.25)]
    ps += [(TIMBER, (x - 0.04, -0.04, 0.08), (x + 0.04, 0.04, 0.62), 'z') for x in (-0.25, 0.25)]
    ps += [lathe(DRESSED, [(-0.08, 0.34), (0.08, 0.34)], 12, axis='x', c=(0, 0, 0.58), grain=0), lathe(IRON, [(-0.30, 0.03), (0.30, 0.03)], 6, axis='x', c=(0, 0, 0.58), grain=0),
           (IRON, (0.30, -0.02, 0.45), (0.34, 0.02, 0.60), None), (TIMBER, (0.30, -0.02, 0.42), (0.42, 0.02, 0.46), 'x'),
           (STAVE, (-0.22, 0.12, 0.08), (0.22, 0.42, 0.26), 'x'), (WATER, (-0.19, 0.15, 0.22), (0.19, 0.39, 0.25), None)]
    return ps

# ---------------------------------------------------------------- training yard (requests training_dummy_a, weapon_rack_a)
def stick(mat, p0, p1, w, d=None):
    """A square-ended rod between two 3D points, w across (d deep; default w): leaning staves, spears, blades."""
    d = w if d is None else d
    ax = [b - a for a, b in zip(p0, p1)]; L = math.sqrt(sum(c * c for c in ax)); ax = [c / L for c in ax]
    up = (0, 0, 1) if abs(ax[2]) < 0.9 else (0, 1, 0)
    u = [ax[1] * up[2] - ax[2] * up[1], ax[2] * up[0] - ax[0] * up[2], ax[0] * up[1] - ax[1] * up[0]]
    n = math.sqrt(sum(c * c for c in u)); u = [c / n for c in u]
    v = [ax[1] * u[2] - ax[2] * u[1], ax[2] * u[0] - ax[0] * u[2], ax[0] * u[1] - ax[1] * u[0]]
    pts = [tuple(p[i] + su * w / 2 * u[i] + sv * d / 2 * v[i] for i in range(3)) for p in (p0, p1) for su in (-1, 1) for sv in (-1, 1)]
    return hull(mat, pts, 3 if abs(ax[2]) > 0.7 else (1 if abs(ax[0]) >= abs(ax[1]) else 2))

def disc(mat, c, r, t, tilt=0.0, n=10, grain=0):
    """A round board facing +Y (a shield), t thick, leaning back by tilt radians about X."""
    pts = []
    for i in range(n):
        a = ang(i, n)
        for dy in (0.0, t):
            x, z, y = r * math.cos(a), r * math.sin(a), dy
            pts.append((c[0] + x, c[1] + y * math.cos(tilt) + z * math.sin(tilt), c[2] + z * math.cos(tilt) - y * math.sin(tilt)))
    return hull(mat, pts, grain)

def dummy(kind):
    """A drill dummy: post in a dressed stone foot, a straw-stuffed sacking body bound with rope, padded arms on a
    crossbar, a sack head under a dented iron pot helm; patched, with a painted target on the chest.
    'quintain': the arms on an iron pivot, a painted shield on one and a club on the other."""
    ROPE = 'wood'
    ps = [(STONE, (-0.22, -0.22, 0.0), (0.22, 0.22, 0.18), None), (TIMBER, (-0.08, -0.08, 0.18), (0.08, 0.08, 0.30), None),
          (TIMBER, (-0.05, -0.05, 0.30), (0.05, 0.05, 1.90), 'z')]
    body = [(0.92, 0.17), (1.02, 0.23), (1.30, 0.25), (1.50, 0.24), (1.60, 0.16)]
    ps.append(lathe(BURLAP, body, 10, sx=1.05, sy=0.72))
    for z in (1.08, 1.40): ps.append(lathe(ROPE, [(z, barrel_r(body, z) + 0.012), (z + 0.035, barrel_r(body, z + 0.035) + 0.012)], 10, sx=1.05, sy=0.72, grain=0))
    ps.append(blobp(HAYM, (0, 0, 0.92), 0.13, sq=0.6, seed=11))   # straw out of the bottom
    # the chest target (a red ring on cream) and two patches, on the front (+Y, out toward the viewer at yaw 0)
    yf = 0.25 * 0.72
    ps += [disc('red.301', (0.02, yf - 0.01, 1.28), 0.11, 0.025), disc('bone.301', (0.02, yf + 0.005, 1.28), 0.05, 0.02)]
    ps += [hull('bone.301', [(-0.20, yf - 0.06, 1.06), (-0.09, yf - 0.03, 1.06), (-0.20, yf - 0.06, 1.17), (-0.09, yf - 0.03, 1.17),
                             (-0.20, yf - 0.03, 1.06), (-0.09, yf + 0.0, 1.06), (-0.20, yf - 0.03, 1.17), (-0.09, yf + 0.0, 1.17)])]
    ps.append(blobp(HAYM, (0.17, yf - 0.03, 1.47), 0.05, sq=0.8, seed=13))   # a slash with the straw coming out
    # head: a tied sack, an iron pot helm
    ps += [lathe(ROPE, [(1.62, 0.06), (1.66, 0.06)], 8, grain=0), blobp(BURLAP, (0, 0, 1.79), 0.14, sq=1.05, seed=4),
           lathe(IRON, [(1.83, 0.165), (1.86, 0.165), (1.97, 0.15), (2.04, 0.09)], 10, grain=0)]
    if kind == 'plain':
        ps.append((TIMBER, (-0.50, -0.04, 1.40), (0.50, 0.04, 1.48), 'x'))
        for s in (-1, 1):
            ps += [lathe(BURLAP, [(0.0, 0.075), (0.30, 0.07)], 8, axis='x', c=(s * 0.18 if s > 0 else -0.48, 0, 1.44), grain=0),
                   blobp(HAYM, (s * 0.50, 0, 1.44), 0.06, sq=1.2, seed=7 + s)]
    else:   # the quintain: a longer arm on an iron collar, a shield at -X, a club hanging at +X
        ps += [lathe(IRON, [(1.36, 0.08), (1.52, 0.08)], 8, grain=0), (TIMBER, (-0.62, -0.045, 1.40), (0.62, 0.045, 1.49), 'x')]
        ps += [disc('blue', (-0.50, 0.06, 1.30), 0.26, 0.04), disc(IRON, (-0.50, 0.10, 1.30), 0.06, 0.03)] + ring(IRON, [(0.06, 0.27), (0.10, 0.27)], 0.03, 10, axis='y', c=(-0.50, 0, 1.30), grain=0)
        ps += [stick(TIMBER, (0.60, 0.0, 1.40), (0.62, 0.0, 1.10), 0.03), lathe(BURLAP, [(0.72, 0.07), (0.82, 0.11), (1.06, 0.10), (1.10, 0.04)], 8, c=(0.62, 0, 0), grain=0)]   # a sandbag on a cord
    return ps

def weapon_rack(kind):
    """'rack': a standing rack, two uprights on splayed feet, a notched foot rail and a top rail; four wooden practice
    swords upright, two spears at the ends, a painted round shield leaning on the front.
    'barrel': an open barrel of quarterstaves and blunted swords leaning every way."""
    ROPE = 'wood'
    ps = []
    if kind == 'rack':
        for x in (-0.70, 0.70):
            ps += [(TIMBER, (x - 0.05, -0.05, 0.0), (x + 0.05, 0.05, 1.45), 'z'), (TIMBER, (x - 0.06, -0.28, 0.0), (x + 0.06, 0.28, 0.09), 'y'),
                   stick(TIMBER, (x, -0.24, 0.08), (x, -0.03, 0.55), 0.05), stick(TIMBER, (x, 0.24, 0.08), (x, 0.03, 0.55), 0.05)]
        ps += [(TIMBER, (-0.76, -0.07, 0.16), (0.76, 0.07, 0.26), 'x'), (TIMBER, (-0.76, -0.045, 1.02), (0.76, 0.045, 1.12), 'x')]
        for i, x in enumerate((-0.38, -0.13, 0.12, 0.37)):   # swords, points in the foot rail, hilts above the top rail: pale ash wasters, two steel
            bm = 'steel.001' if i in (1, 2) else 'bone'
            ps += [hull(bm, [(x - 0.05, -0.015, 0.36), (x + 0.05, -0.015, 0.36), (x - 0.05, 0.015, 0.36), (x + 0.05, 0.015, 0.36), (x, -0.015, 0.22), (x, 0.015, 0.22),
                             (x - 0.05, -0.015, 1.30), (x + 0.05, -0.015, 1.30), (x - 0.05, 0.015, 1.30), (x + 0.05, 0.015, 1.30)]),
                   (IRON, (x - 0.13, -0.035, 1.30), (x + 0.13, 0.035, 1.36), 'x'),
                   (ROPE, (x - 0.03, -0.03, 1.36), (x + 0.03, 0.03, 1.50), 'z'), (IRON, (x - 0.05, -0.04, 1.50), (x + 0.05, 0.04, 1.56), None)]
        for x in (-0.60, 0.60):   # spears, butts on the ground, against the top rail, steel heads above it all
            ps += [(TIMBER, (x - 0.025, -0.025, 0.0), (x + 0.025, 0.025, 1.58), 'z'), (IRON, (x - 0.035, -0.035, 1.56), (x + 0.035, 0.035, 1.62), None),
                   hull('steel.001', [(x - 0.07, -0.02, 1.62), (x + 0.07, -0.02, 1.62), (x - 0.07, 0.02, 1.62), (x + 0.07, 0.02, 1.62),
                                      (x - 0.07, -0.02, 1.70), (x + 0.07, -0.02, 1.70), (x - 0.07, 0.02, 1.70), (x + 0.07, 0.02, 1.70), (x, 0.0, 1.92)])]
        ps += [disc('red', (0.40, 0.17, 0.33), 0.30, 0.04, tilt=0.25), disc(IRON, (0.40, 0.21, 0.34), 0.07, 0.03, tilt=0.25)]
    else:
        ps += barrel(top='open')
        for i, (dx, dy, lx, ly, top) in enumerate(((-0.10, -0.08, -0.30, -0.12, 1.75), (0.08, -0.10, 0.22, -0.20, 1.62), (0.02, 0.10, 0.10, 0.30, 1.70),
                                                    (-0.12, 0.06, -0.38, 0.16, 1.50))):   # quarterstaves
            ps.append(stick(TIMBER, (dx, dy, 0.30), (dx + lx, dy + ly, top), 0.06))
        for dx, dy, lx, ly in ((0.12, 0.04, 0.22, 0.10), (-0.02, -0.12, -0.06, -0.26), (0.0, 0.0, 0.04, 0.02)):   # blunted swords, hilts up
            top = 1.22
            ps += [stick('steel.001' if dx else 'bone', (dx, dy, 0.30), (dx + lx * 0.8, dy + ly * 0.8, top - 0.06), 0.09, 0.03),
                   stick(IRON, (dx + lx * 0.8 - 0.12, dy + ly * 0.8, top - 0.06), (dx + lx * 0.8 + 0.12, dy + ly * 0.8, top - 0.06), 0.06),
                   stick(ROPE, (dx + lx * 0.8, dy + ly * 0.8, top - 0.04), (dx + lx * 0.85, dy + ly * 0.85, top + 0.12), 0.045)]
    return ps

# ---------------------------------------------------------------- archery (request archery_butt_a)
def tilted(c, a):
    """Local (x, d, z) on a board leaning back by a radians about X (d forward, +Y) -> world point."""
    ca, sa = math.cos(a), math.sin(a)
    return lambda x, d, z: (c[0] + x, c[1] + d * ca - z * sa, c[2] + d * sa + z * ca)

def target_face(T, d0, r, n=16):
    """Painted rings on a target's face at depth d0: bone, blue, bone, red bull, each a little proud of the last."""
    ps = []
    for k, (m, rr) in enumerate((('bone.301', r), ('blue.302', r * 0.76), ('bone.301', r * 0.52), ('red.301', r * 0.28))):
        dd = d0 + 0.008 * k
        ps.append(hull(m, [T(rr * math.cos(ang(i, n)), d, rr * math.sin(ang(i, n))) for i in range(n) for d in (dd, dd + 0.012)], 0))
    return ps

def arrows(T, d0, hits):
    """Arrows stuck in a face at depth d0: (x, z, dx, dz) per arrow, a 0.04 shaft 0.5 out and red/bone fletching."""
    ps = []
    for i, (x, z, dx, dz) in enumerate(hits):
        p0, p1 = T(x, d0 - 0.05, z), T(x + dx, d0 + 0.50, z + dz)
        f0 = T(x + dx * 0.72, d0 + 0.36, z + dz * 0.72)
        ps += [stick(TIMBER, p0, p1, 0.04), stick('red.301' if i % 2 else 'bone.301', f0, p1, 0.11, 0.02)]
    return ps

TURF = 'grass.202'   # the ground family's verge turf drawing, reused
MATS['grass.202'] = 'ground/verge_grass'

def archery_butt(kind):
    """'boss': a round straw boss 1.4 across with painted rings, on a leaning three-legged timber easel, arrows in it.
    'turf': a turf butt, a sloping mound of sods against a planked backing wall, a painted target pinned on its face."""
    if kind == 'boss':
        a, cz = 0.26, 1.15
        T = tilted((0, 0, cz), a)
        zg = lambda d: (-cz - d * math.sin(a)) / math.cos(a)   # local z where the board plane at depth d meets the ground
        ps = [hull(HAYM, [T(r * math.cos(ang(i, 16)), d, r * math.sin(ang(i, 16))) for i in range(16)
                          for d, r in ((-0.12, 0.64), (-0.08, 0.70), (0.08, 0.70), (0.12, 0.64))], 1)]
        ps.append(hull('wood', [T(0.72 * math.cos(ang(i, 16)), d, 0.72 * math.sin(ang(i, 16))) for i in range(16) for d in (-0.03, 0.03)], 0))   # a rope band round the rim
        ps += target_face(T, 0.12, 0.60)
        for s in (-1, 1):   # the easel's two front legs behind the boss, splayed
            ps.append(stick(TIMBER, T(s * 0.56, -0.18, zg(-0.18)), T(s * 0.40, -0.18, 0.84), 0.08))
        ps += [stick(TIMBER, T(-0.70, -0.02, -0.74), T(0.70, -0.02, -0.74), 0.08, 0.30),   # the ledge the boss sits on
               stick(TIMBER, T(-0.55, -0.24, 0.62), T(0.55, -0.24, 0.62), 0.07),           # a top rail tying the legs
               stick(TIMBER, T(0, -0.24, 0.66), (0, -0.62, 0.0), 0.08),                    # the prop leg behind
               stick(TIMBER, (0, -0.48, 0.42), T(0, -0.24, -0.50), 0.05)]                  # a tie from the prop to the board
        ps += arrows(T, 0.15, [(0.06, 0.04, 0.02, -0.06), (-0.24, 0.20, -0.05, -0.02), (0.30, -0.22, 0.06, -0.08), (-0.12, -0.40, -0.02, -0.10)])
        return ps
    # the turf butt: a planked wall on posts, a mound of sods banked against it, the target pinned to the sloping face
    ps = [(TIMBER, (x - 0.06, -0.40, 0.0), (x + 0.06, -0.28, 1.75), 'z') for x in (-0.88, 0.0, 0.88)]
    ps += [(STAVE, (-0.95, -0.30, 0.0), (0.95, -0.22, 1.62), 'z'), (TIMBER, (-0.98, -0.31, 1.60), (0.98, -0.21, 1.70), 'x')]
    pts = []
    for s in (-1, 1):   # sods banked up, the ends sloping in toward the top
        pts += [(s * 0.92, -0.22, 0.0), (s * 0.92, 0.62, 0.0), (s * 0.90, 0.50, 0.25), (s * 0.84, -0.22, 0.70),
                (s * 0.70, -0.22, 1.42), (s * 0.70, -0.06, 1.40), (s * 0.82, 0.24, 0.72)]
    ps.append(hull(TURF, pts, 0))
    a = math.atan2(0.60, 1.16)   # the mound face's lean back from upright
    T = tilted((0, 0.22, 0.80), a)
    ps += [(TIMBER, (-0.02, -0.12, 1.30), (0.02, -0.06, 1.48), None)]   # a peg at the top
    ps += target_face(T, 0.005, 0.40)
    ps += arrows(T, 0.02, [(0.05, 0.06, 0.03, -0.06), (-0.20, -0.14, -0.04, -0.08), (0.26, 0.22, 0.05, -0.04)])
    ps.append(stick(TIMBER, (0.62, 0.30, 0.0), (0.66, 0.0 + 0.30, 0.03), 0.04))   # a stray arrow in the grass
    return ps

# ---------------------------------------------------------------- workshop
def spare_wheels(kind):
    if kind == 'standing':   # one wheel upright in a notched block
        return wheel(0.0, 0.55, -0.05, 0.05) + [(TIMBER, (-0.30, -0.16, 0.0), (0.30, -0.06, 0.12), 'x'), (TIMBER, (-0.30, 0.06, 0.0), (0.30, 0.16, 0.12), 'x')]
    ps = []   # two wheels lying flat, one on the other, slightly turned
    for k, (dz, rot) in enumerate(((0.0, 0), (0.11, 15))):
        z0 = 0.02 + dz
        ps += ring(TIMBER, [(z0, 0.55), (z0 + 0.10, 0.55)], 0.08, 12, rot=rot, grain=0)
        ps.append(lathe(IRON, [(z0 - 0.02, 0.10), (z0 + 0.14, 0.10)], 8, grain=0))
        for a in (rot, rot + 60, rot + 120):
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            ps.append(hull(TIMBER, [(sx * 0.46 * ca - w * sa, sx * 0.46 * sa + w * ca, zz) for sx in (-1, 1) for w in (-0.035, 0.035) for zz in (z0 + 0.025, z0 + 0.075)]))
    return ps

def sawhorse(kind):
    ps = []
    for x in (-0.45, 0.45):
        ps += [rod(TIMBER, (-0.28, 0.0), (0.0, 0.66), 0.06, (x - 0.03, x + 0.03), plane='y'), rod(TIMBER, (0.28, 0.0), (0.0, 0.66), 0.06, (x - 0.03, x + 0.03), plane='y')]
    ps += [(TIMBER, (-0.60, -0.05, 0.62), (0.60, 0.05, 0.72), 'x'), (TIMBER, (-0.45, -0.025, 0.25), (0.45, 0.025, 0.31), 'x')]
    if kind == 'log':   # a log across it, half sawn, sawdust below
        ps += [lathe(TIMBER, [(-0.75, 0.14), (0.85, 0.14)], 7, axis='x', c=(0, 0, 0.86), grain=1),
               lathe(ENDG, [(0.845, 0.13), (0.86, 0.13)], 7, axis='x', c=(0, 0, 0.86), grain=0), lathe(ENDG, [(-0.765, 0.13), (-0.75, 0.13)], 7, axis='x', c=(0, 0, 0.86), grain=0),
               hull(IRON, [(0.55, -0.01, 0.95), (0.55, 0.01, 0.95), (0.95, -0.01, 1.05), (0.95, 0.01, 1.05), (0.55, -0.01, 1.08), (0.55, 0.01, 1.08), (0.95, -0.01, 1.12), (0.95, 0.01, 1.12)]),
               lathe('wood.303', [(0.0, 0.18), (0.03, 0.10)], 8, c=(0.62, 0.0, 0), grain=0)]
    else:               # a plank across two horses' worth: a long board with a saw on it
        ps += [(STAVE, (-0.95, -0.15, 0.72), (0.95, 0.15, 0.77), 'x'), (IRON, (-0.20, -0.06, 0.77), (0.30, 0.06, 0.79), None), (TIMBER, (0.30, -0.03, 0.77), (0.42, 0.03, 0.81), 'x')]
    return ps

# ---------------------------------------------------------------- stall goods by theme (on the counter of stall_frame_a)
def fish_(x, y, z, rot, L=0.30, m='steel'):
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    T = lambda u, v, w: (x + u * ca - v * sa, y + u * sa + v * ca, z + w)
    return [hull(m, [T(-L / 2, 0, 0.02), T(L / 2 - 0.05, 0, 0.02), T(0, -0.06, 0.0), T(0, 0.06, 0.0), T(0, 0, 0.07), T(L / 2, 0, 0.025)]),
            hull(m, [T(-L / 2, 0, 0.025), T(-L / 2 - 0.09, -0.05, 0.0), T(-L / 2 - 0.09, 0.05, 0.0), T(-L / 2 - 0.09, 0, 0.05)])]

def goods(kind):
    z = 0.995
    if kind == 'fish':   # fish laid in two shallow crates, and a basket, with a hanging line of fish under the roof
        ps = shift(crate(0.34, 0.20, 0.24, None, 0.04), -0.62, 0.20, z) + shift(crate(0.34, 0.20, 0.24, None, 0.04), 0.18, 0.22, z) + shift(basket(), 0.85, -0.20, z)
        for cx in (-0.62, 0.18):
            for i in range(4): ps += fish_(cx - 0.20 + 0.13 * i, 0.22 + 0.04 * (i % 2), z + 0.18, 80 + 20 * i, 0.28, 'steel' if i % 3 else 'blue.302')
        for i in range(3): ps += fish_(0.85 - 0.08 + 0.08 * i, -0.20, z + 0.22, 30 * i, 0.24)
        return ps
    if kind == 'cloth':  # bolts of cloth across the counter and folded stacks
        ps = []
        for i, (m, y) in enumerate((('red.301', 0.30), ('blue.302', 0.10), ('bone.301', -0.10))):
            ps.append(lathe(m, [(-0.95, 0.09), (-0.25, 0.09)], 8, axis='x', c=(0, y, z + 0.09), grain=1))
        ps.append(lathe('cloth', [(-0.80, 0.09), (-0.10, 0.09)], 8, axis='x', c=(0, 0.20, z + 0.25), grain=1))
        for k, (x, m) in enumerate(((0.25, 'bone.301'), (0.55, 'red.301'), (0.85, 'blue.302'))):
            for h in range(3 - k % 2): ps.append((m if h % 2 == 0 else 'bone.301', (x - 0.13, 0.02, z + 0.06 * h), (x + 0.13, 0.34, z + 0.06 * h + 0.055), 'x'))
        return ps
    if kind == 'harvest':  # autumn: pumpkins and squashes, apples, a sheaf, onions in a basket
        ps = []
        for i, (x, y, r) in enumerate(((-0.80, 0.20, 0.17), (-0.48, 0.30, 0.14), (-0.62, 0.0, 0.13), (-0.22, 0.20, 0.16))):
            ps.append(lathe('autumn.301', [(z, r * 0.6), (z + r * 0.4, r), (z + r * 0.9, r * 0.9), (z + r * 1.3, r * 0.3)], 10, c=(x, y, 0), grain=0))   # pumpkins
            ps.append((TIMBER, (x - 0.02, y - 0.02, z + r * 1.3), (x + 0.02, y + 0.02, z + r * 1.3 + 0.06), 'z'))
        ps += shift(crate(0.30, 0.18, 0.24, 'apples', 0.04), 0.30, 0.22, z) + shift(basket('oranges'), 0.85, 0.05, z)
        ps += [lathe(HAYM, [(z, 0.10), (z + 0.30, 0.07), (z + 0.55, 0.12)], 6, c=(0.80, 0.42, 0), lean=(0, -0.1), grain=3)]
        return ps
    if kind == 'flowers':   # spring: buckets of cut flowers in rows, and potted seedlings
        ps = []
        for i, x in enumerate((-0.85, -0.55, -0.25, 0.05)):
            for j, y in enumerate((0.05, 0.32)):
                ps += shift(bucket(water=False), x, y, z)[:1]
                m = ['red.001', 'gold', 'bone.301', 'blue.302'][(i + j) % 4]
                ps += [blobp('grass.301', (x, y, z + 0.38), 0.13, sq=0.8, seed=70 + i * 2 + j)] + [blobp(m, (x + dx, y + dy, z + 0.46), 0.05, seed=80 + i * 7 + j * 3 + k) for k, (dx, dy) in enumerate(((-0.06, 0.0), (0.06, 0.03), (0.0, -0.06)))]
        for i, x in enumerate((0.40, 0.62, 0.84)):
            ps += [lathe(CLAY, [(z, 0.08), (z + 0.14, 0.10)], 8, c=(x, 0.15, 0), grain=0), blobp('grass.301', (x, 0.15, z + 0.20), 0.08, seed=90 + i)]
        return ps
    if kind == 'bread':  # round loaves on a board, long loaves in a basket, a tray of rolls
        ps = [(STAVE, (-0.95, 0.0, z), (-0.15, 0.42, z + 0.04), 'x')]
        for i, (x, y) in enumerate(((-0.80, 0.12), (-0.55, 0.30), (-0.32, 0.12), (-0.62, 0.0 + 0.1), (-0.32, 0.32))):
            ps.append(lathe(CRUST, [(z + 0.04, 0.11), (z + 0.10, 0.10), (z + 0.15, 0.05)], 8, c=(x, y, 0), grain=0))
        ps += shift(basket(), 0.25, 0.20, z)
        for i in range(4):
            a = math.radians(70 + 15 * i)
            ps.append(hull(CRUST, [(0.25 + 0.04 * i - 0.06 + dx, 0.10 + 0.06 * i + dy, z + 0.20 + dz) for dx, dy, dz in
                                   ((0, 0, 0), (0.05, 0, 0), (0, 0.05, 0), (0.05, 0.05, 0), (0.02 + 0.10 * math.cos(a), 0.02 + 0.10 * math.sin(a) * 0.3, 0.32), (0.04 + 0.10 * math.cos(a), 0.03 + 0.10 * math.sin(a) * 0.3, 0.32))]))
        ps += [(STAVE, (0.55, -0.05, z), (1.05, 0.35, z + 0.03), 'x')]
        for i in range(6): ps.append(blobp(CRUST, (0.64 + 0.15 * (i % 3), 0.06 + 0.17 * (i // 3), z + 0.07), 0.06, sq=0.7, seed=40 + i))
        return ps
    return stall_goods('pots')


# The scribes' stall (request stall_goods_books_a): books and scrolls on stall_frame_a's counter.
PAGES, PAPER, COVERS = 'bone.301', 'bone.003', ('red.001', 'blue.302', 'wood.304', 'grass', 'red', 'blue')
def book(x, y, z, w, d, t, cover, spine=-1):
    """A closed book lying flat, w along X and d along Y, t thick: two cover boards, a spine on the side spine
    (-1 = -Y, the back; +1 = +Y) and the page block between, inset on its three fore-edges so the pages show."""
    b, e = 0.014, 0.012
    y0, y1 = y - d / 2, y + d / 2
    sy0, sy1 = (y0, y0 + b) if spine < 0 else (y1 - b, y1)
    py0, py1 = (y0 + b, y1 - e) if spine < 0 else (y0 + e, y1 - b)
    return [(cover, (x - w / 2, y0, z), (x + w / 2, y1, z + b), 'x'), (cover, (x - w / 2, y0, z + t - b), (x + w / 2, y1, z + t), 'x'),
            (cover, (x - w / 2, sy0, z + b), (x + w / 2, sy1, z + t - b), 'x'),
            (PAGES, (x - w / 2 + e, py0, z + b), (x + w / 2 - e, py1, z + t - b), 'x')]

def scroll(x, y, z, L, r=0.045, axis='y', tie=None):
    """A rolled scroll lying along axis, its knobbed rod ends just proud; tie: a ramp for a band round its middle."""
    a0 = (y if axis == 'y' else x) - L / 2
    cc = (x, 0, z + r) if axis == 'y' else (0, y, z + r)
    ps = [lathe(PAPER, [(a0, r), (a0 + L, r)], 8, axis=axis, c=cc, grain=0),
          lathe(TIMBER, [(a0 - 0.025, 0.022), (a0 + 0.005, 0.022)], 6, axis=axis, c=cc, grain=0),
          lathe(TIMBER, [(a0 + L - 0.005, 0.022), (a0 + L + 0.025, 0.022)], 6, axis=axis, c=cc, grain=0)]
    if tie: ps.append(lathe(tie, [(a0 + L / 2 - 0.02, r + 0.006), (a0 + L / 2 + 0.02, r + 0.006)], 8, axis=axis, c=cc, grain=0))
    return ps

def stall_books():
    """Stacks of books, an open book on a slanted rest with an inkpot and quill, loose scrolls, and a pigeonhole
    rack of rolled scrolls at the back of the counter (+Y is the customer's side, as stall_frame_a's front)."""
    z = 0.995
    ps = []
    # three stacks of closed books at -X, each a little askew in size, spines to the customer on the front stack
    for sx, sy, n, sp in ((-0.86, 0.10, 4, -1), (-0.56, 0.16, 3, -1), (-0.74, 0.42, 2, 1)):
        h = z
        for i in range(n):
            w, d, t = 0.30 - 0.03 * ((i + n) % 2), 0.22 - 0.02 * (i % 3 == 2), 0.062 + 0.012 * (i % 2)
            ps += book(sx + 0.012 * (i % 3 - 1), sy + 0.01 * ((i * 2) % 3 - 1), h, w, d, t, COVERS[(i * 2 + n) % len(COVERS)], sp)
            h += t
    # the open book on a slanted rest, at the middle of the counter
    bx, y0, y1 = -0.10, 0.10, 0.46
    zl = lambda y: z + 0.05 + 0.14 * (y1 - y) / (y1 - y0)      # the rest's top falls toward the customer
    ps.append(hull(TIMBER, [(x, y, zz) for x in (bx - 0.22, bx + 0.22) for y, zz in ((y0, z), (y1, z), (y0, zl(y0)), (y1, zl(y1)))], 1))
    ps.append((TIMBER, (bx - 0.22, y1, z), (bx + 0.22, y1 + 0.04, zl(y1) + 0.05), 'x'))           # the lip that holds the book
    for s in (-1, 1):   # each half: a cover board and a page block, splayed up from the spine, a dark gutter between
        xa, xb = bx, bx + s * 0.21
        lo = lambda y, x: zl(y) + 0.004 + 0.04 * abs(x - xa) / 0.21
        ps.append(hull('red.001', [(x, y, lo(y, x) + dz) for x in (xa, xb) for y in (y0 + 0.02, y1 - 0.01) for dz in (0.0, 0.016)], 1))
        ps.append(hull(PAGES, [(x, y, lo(y, x) + 0.016 + dz) for x in (xa + s * 0.022, xb - s * 0.016) for y in (y0 + 0.034, y1 - 0.024) for dz in (0.0, 0.026)], 1))
        for k in range(3):   # lines of writing: a few dark rows across each page
            yy = y0 + 0.11 + 0.08 * k
            ps.append(hull('ink', [(x, y, lo(y, x) + 0.040 + dz) for x in (xa + s * 0.05, xb - s * 0.05) for y in (yy, yy + 0.035) for dz in (0.0, 0.006)], 0))
    # the inkpot and a quill standing in it, beside the open book
    ix, iy = 0.22, 0.40
    ps += [lathe('ink', [(0.0, 0.055), (0.07, 0.06), (0.09, 0.03), (0.11, 0.03)], 8, c=(ix, iy, z), grain=0),
           stick(PAGES, (ix, iy, z + 0.08), (ix - 0.06, iy - 0.05, z + 0.32), 0.035, 0.012)]
    # loose scrolls on the counter: two lying across, one tied with red
    ps += scroll(0.36, 0.30, z, 0.30, axis='x', tie='red.001') + scroll(0.48, 0.42, z, 0.26, axis='x')
    ps += scroll(0.42, 0.36, z + 0.09, 0.28, axis='x', tie='blue.302')
    # the pigeonhole rack at the back of the counter, its cells open to the customer, a scroll in most
    rx0, rx1, ry0, ry1, top = 0.30, 1.04, -0.04, 0.20, z + 0.60
    ps += [(STAVE, (rx0, ry0, z), (rx1, ry0 + 0.03, top), 'z'),                                         # back boards
           (TIMBER, (rx0 - 0.03, ry0 - 0.02, top), (rx1 + 0.03, ry1 + 0.02, top + 0.04), 'x')]            # top
    cols = [rx0 + (rx1 - rx0) * i / 4 for i in range(5)]
    for x in cols:
        ps.append((TIMBER, (x - 0.02, ry0, z), (x + 0.02, ry1, top), 'y'))
    rows = [z + (top - z) * j / 3 for j in range(4)]
    for zz in rows[:-1]:
        ps.append((TIMBER, (rx0, ry0, zz), (rx1, ry1, zz + 0.03), 'x'))
    for i in range(4):
        for j in range(3):
            if (i, j) in ((3, 2), (1, 0)): continue                                                       # two cells sold out
            cx, cz = (cols[i] + cols[i + 1]) / 2, rows[j] + 0.03
            k = (i + j) % 3
            for dx, dz in (((-0.05, 0.0), (0.05, 0.0), (0.0, 0.08)) if k == 0 else ((-0.045, 0.0), (0.045, 0.0)) if k == 1 else ((0.0, 0.0),)):
                ps += scroll(cx + dx, ry0 + 0.15 + 0.02 * k, cz + dz, 0.24, r=0.042)
    return ps


# The butcher's stall (request stall_goods_meat_a): a meat rail hung under stall_frame_a's front lintel, joints and
# strings of sausages on hooks from it, a chopping block with a cleaver, a tied joint and a tray of chops on the counter.
MEAT, FAT, RIND, LINK = 'red.304', 'bone.301', 'autumn.303', 'skin.301'
MATS['red.304'] = 'props/meat'   # raw meat: red marbled with fat
def hook(x, y, z0, z1):
    """An iron S-hook off the rail at z0 and a cord down to z1, where the goods hang."""
    return [(IRON, (x - 0.02, y - 0.02, z0 - 0.09), (x + 0.02, y + 0.02, z0), None), (TIMBER, (x - 0.015, y - 0.015, z1), (x + 0.015, y + 0.015, z0 - 0.08), 'z')]

def ham(x, y, zt):
    """A smoked ham hanging shank up from zt: a pear of brown rind, a red cut face at its foot, the knuckle bone on top."""
    zb = zt - 0.56
    return [lathe(RIND, [(zb + 0.02, 0.09), (zb + 0.10, 0.15), (zb + 0.24, 0.16), (zb + 0.38, 0.10), (zb + 0.47, 0.05)], 8, c=(x, y, 0), sy=0.8, grain=0),
            lathe(MEAT, [(zb, 0.08), (zb + 0.03, 0.10)], 8, c=(x, y, 0), sy=0.8, grain=0),
            lathe(FAT, [(zb + 0.46, 0.035), (zb + 0.56, 0.035)], 6, c=(x, y, 0), grain=0)]

def sausages(x, y, zt, lengths):
    """Strings of sausage links side by side, each hanging straight from zt: 0.11 links, 0.08 across, a little kinked."""
    ps = []
    for k, n in enumerate(lengths):
        cx = x + 0.09 * (k - (len(lengths) - 1) / 2)
        for i in range(n):
            z0 = zt - 0.115 * (i + 1); dx = 0.012 * (1 if (i + k) % 2 else -1)
            ps.append(lathe(LINK, [(z0, 0.022), (z0 + 0.02, 0.04), (z0 + 0.09, 0.04), (z0 + 0.11, 0.022)], 6, c=(cx + dx, y, 0), grain=0))
    return ps

def stall_meat():
    z, yr, zr = 0.995, 0.48, 2.06      # counter top; the meat rail's line and its underside
    ps = [(TIMBER, (-1.04, yr - 0.04, zr), (1.04, yr + 0.04, zr + 0.08), 'x')]                         # the rail, post to post
    for x in (-0.78, 0.78):                                                                              # iron straps up to the lintel
        ps.append((IRON, (x - 0.025, yr - 0.03, zr + 0.08), (x + 0.025, yr + 0.03, 2.18), None))
    # on the hooks, -X to +X: sausages, a ham, a flitch of bacon, sausages, a ham
    ps += hook(-0.86, yr, zr, zr - 0.14) + sausages(-0.86, yr, zr - 0.14, (4, 5, 3))
    ps += hook(-0.46, yr, zr, zr - 0.16) + ham(-0.46, yr, zr - 0.16)
    ps += hook(-0.05, yr, zr, zr - 0.14) + [(MEAT, (-0.20, yr - 0.03, zr - 0.62), (0.10, yr + 0.03, zr - 0.14), 'z'),
                                             (FAT, (-0.20, yr - 0.032, zr - 0.62), (-0.13, yr + 0.032, zr - 0.14), 'z'),
                                             (RIND, (-0.20, yr - 0.045, zr - 0.62), (0.10, yr - 0.03, zr - 0.14), 'z')]   # the flitch: rind behind, fat at its edge
    ps += hook(0.36, yr, zr, zr - 0.14) + sausages(0.36, yr, zr - 0.14, (3, 5))
    ps += hook(0.76, yr, zr, zr - 0.16) + ham(0.76, yr, zr - 0.16)
    # the chopping block, a cleaver bitten into its top
    bx, by = -0.64, 0.12
    ps += [lathe(TIMBER, [(z, 0.21), (z + 0.24, 0.20)], 10, c=(bx, by, 0), grain=3), lathe(ENDG, [(z + 0.24, 0.19), (z + 0.26, 0.19)], 10, c=(bx, by, 0), grain=0),
           (IRON, (bx - 0.12, by - 0.012, z + 0.21), (bx + 0.04, by + 0.012, z + 0.36), None),
           stick(TIMBER, (bx + 0.04, by, z + 0.33), (bx + 0.22, by, z + 0.37), 0.05)]
    # a tied joint on a board
    jx, jy = -0.08, 0.20
    ps += [(STAVE, (jx - 0.24, jy - 0.17, z), (jx + 0.24, jy + 0.17, z + 0.04), 'x'),
           lathe(MEAT, [(-0.17, 0.08), (-0.12, 0.12), (0.12, 0.12), (0.17, 0.08)], 8, axis='x', c=(jx, jy, z + 0.15), sy=1.0, grain=0)]
    for dx in (-0.08, 0.0, 0.08): ps.append(lathe(FAT, [(dx - 0.012, 0.124), (dx + 0.012, 0.124)], 8, axis='x', c=(jx, jy, z + 0.15), grain=0))
    # a tray of chops, each a red eye with its bone
    ps += [(STAVE, (0.38, -0.02, z), (0.96, 0.38, z + 0.03), 'x')] + [(TIMBER, (0.38, y0, z + 0.03), (0.96, y0 + 0.03, z + 0.06), 'x') for y0 in (-0.02, 0.35)]
    for i, (cx, cy) in enumerate(((0.50, 0.10), (0.66, 0.12), (0.82, 0.10), (0.52, 0.26), (0.68, 0.24), (0.84, 0.26))):
        ps += [lathe(MEAT, [(z + 0.03, 0.065), (z + 0.065, 0.06)], 8, c=(cx, cy, 0), sx=1.2, grain=0),
               (FAT, (cx + 0.06, cy - 0.015, z + 0.03), (cx + 0.11, cy + 0.015, z + 0.06), None)]
    return ps

# ---------------------------------------------------------------- squares: market, civic, tavern
def stall_trestle(colour):
    """A light trestle stall, 1.9 wide: a table on trestles under a canvas pitched on two poles."""
    a, b = {'red': ('red.301', 'bone.301'), 'blue': ('blue.302', 'bone.301')}[colour]
    ps = [(STAVE, (-0.95, -0.40, 0.76), (0.95, 0.40, 0.82), 'x')]
    for x in (-0.70, 0.70):
        ps += [rod(TIMBER, (-0.32, 0.0), (-0.04, 0.76), 0.06, (x - 0.03, x + 0.03), plane='y'), rod(TIMBER, (0.32, 0.0), (0.04, 0.76), 0.06, (x - 0.03, x + 0.03), plane='y')]
    ps += [(TIMBER, (x - 0.04, -0.04, 0.0), (x + 0.04, 0.04, 2.20), 'z') for x in (-1.05, 1.05)]
    ps += [(TIMBER, (-1.10, -0.04, 2.16), (1.10, 0.04, 2.24), 'x')]
    for i, (y0, y1) in enumerate(((-0.70, -0.42), (-0.42, -0.14), (-0.14, 0.14), (0.14, 0.42), (0.42, 0.70))):
        m = a if i % 2 == 0 else b
        f = lambda y: 2.24 - 0.55 * abs(y) / 0.70
        ps.append(hull(m, [(x, y, f(y) + dz) for x in (-1.15, 1.15) for y in (y0, y1) for dz in (0.0, 0.04)], 1))
    return ps

def awning_pole(colour):
    """A free-standing cloth canopy on four poles, 2.6 wide (X) and 2.0 deep: the cloth pitched from the back
    (2.55) down to the front (2.12) in the stall cloths' stripes, a pointed valance along the front and a short
    one down each side, two rails tying the pole heads, the poles on timber feet. Its front faces out (+Y here)."""
    a, b = {'red': ('red.301', 'bone.301'), 'blue': ('blue.302', 'bone.301')}[colour]
    yb, zb, yf, zf, t = -1.00, 2.55, 1.00, 2.12, 0.05
    f = lambda y: zf + (zb - zf) * (yf - y) / (yf - yb)     # the cloth's underside at y
    ps = []
    for x in (-1.15, 1.15):
        for y in (-0.82, 0.82):
            top = f(y) + t + 0.08
            ps.append((TIMBER, (x - 0.045, y - 0.045, 0.0), (x + 0.045, y + 0.045, top), 'z'))            # poles, through the cloth
            ps.append(lathe(TIMBER, [(top, 0.06), (top + 0.06, 0.03)], 6, c=(x, y, 0), grain=0))          # a knob on each pole
            ps.append((TIMBER, (x - 0.13, y - 0.13, 0.0), (x + 0.13, y + 0.13, 0.08), 'z'))                # feet
        ps.append(rod(TIMBER, (-0.82, f(-0.82) - 0.06), (0.82, f(0.82) - 0.06), 0.07, (x - 0.035, x + 0.035), plane='y'))   # side rails
    poly = [(yb, zb), (yf, zf), (yf, zf + t), (yb, zb + t)]
    xs = [-1.30 + 0.26 * i for i in range(11)]
    for i in range(10):
        m = a if i % 2 == 0 else b
        ps.append(('ext', m, poly, xs[i], xs[i + 1], 4, (i == 0, i == 9)))
        x0, x1 = xs[i], xs[i + 1]
        drop = 0.30 if i % 2 == 0 else 0.22
        ps.append(('pxz', m, [(x0, zf + 0.02), (x1, zf + 0.02), (x1, zf - drop + 0.08), ((x0 + x1) / 2, zf - drop), (x0, zf - drop + 0.08)], yf - 0.01, yf + 0.04, 3))
    for x0, x1 in ((-1.31, -1.26), (1.26, 1.31)):     # side valances, straight, following the slope
        ps.append(hull(a, [(x, y, f(y) + dz) for x in (x0, x1) for y in (yb, yf) for dz in (0.02, -0.16)], 1))
    return ps

def parasol_table(colour):
    """A café table under a cloth parasol, three stools round it (request parasol_table_a). A round timber top 0.9
    across at 0.76 on the parasol's own pole, which stands in a cross of feet; an octagonal canopy 2.0 across its
    corners in alternating gores of the stall cloths, its edge at 2.32 and its peak at 2.58, a pointed valance on
    each side and a knob on top. The stools stand at 0.78 out, so the whole thing sits inside the canopy's disc."""
    a, b = {'red': ('red.301', 'bone.301'), 'blue': ('blue.302', 'bone.301')}[colour]
    R, ze, zp, t = 1.0, 2.32, 2.58, 0.04          # canopy corner radius, edge height, peak height, thickness
    ps = [lathe(TIMBER, [(0.0, 0.045), (zp + 0.02, 0.035)], 6, grain=3),                                    # the pole
          lathe(STAVE, [(0.71, 0.45), (0.76, 0.45)], 8, rot=22.5, grain=0),                                 # the table top
          lathe(TIMBER, [(0.63, 0.20), (0.71, 0.20)], 8, rot=22.5, grain=0),                                # its bearer
          lathe(TIMBER, [(zp - 0.02, 0.07), (zp + 0.06, 0.07), (zp + 0.10, 0.03)], 6, grain=0),            # the knob
          lathe(TIMBER, [(2.00, 0.07), (2.08, 0.07)], 6, grain=0)]                                          # the runner under the ribs
    ps += [(TIMBER, (-0.34, -0.04, 0.0), (0.34, 0.04, 0.07), 'x'), (TIMBER, (-0.04, -0.34, 0.0), (0.04, 0.34, 0.07), 'y')]   # cross feet
    c = [(R * math.cos(math.radians(22.5 + 45 * i)), R * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]
    for i in range(8):
        m = a if i % 2 == 0 else b
        (x0, y0), (x1, y1) = c[i], c[(i + 1) % 8]
        ps.append(hull(m, [(0, 0, zp), (0, 0, zp + t), (x0, y0, ze), (x0, y0, ze + t), (x1, y1, ze), (x1, y1, ze + t)]))   # a gore
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2; k = 0.03 / math.hypot(mx, my)                               # the valance, a pointed flap
        flap = [(x0, y0, ze + 0.01), (x1, y1, ze + 0.01), (x1, y1, ze - 0.08), (mx, my, ze - 0.16), (x0, y0, ze - 0.08)]
        ps.append(hull(m, flap + [(x - x * k, y - y * k, z) for x, y, z in flap]))
        ps.append(hull(TIMBER, [(px + dx, py + dy, pz) for px, py, pz in ((x0 * 0.08, y0 * 0.08, 2.06), (x0 * 0.9, y0 * 0.9, ze - 0.005))
                                for dx in (-0.02, 0.02) for dy in (-0.02, 0.02)]))                           # a rib to each corner
    for ang_ in (30, 150, 270):
        ca, sa = math.cos(math.radians(ang_)), math.sin(math.radians(ang_))
        ps += shift(stool('round'), 0.78 * ca, 0.78 * sa, 0)
    return ps

def spill(kind):
    """Goods spilled at a stall's foot: crates and loose produce, or sacks and baskets."""
    if kind == 'crates':
        ps = crate() + shift(crate(0.21, 0.21, 0.42), 0.02, 0.0, 0.595) + shift(crate(0.34, 0.20, 0.26, 'apples', 0.04), 0.72, 0.30, 0)
        ps += shift(crate(wall=0.05, fill='apples'), -0.10, 0.72, 0)
        j = rnd(31)
        for i in range(9): ps.append(blobp(FILL['apples'], (0.20 + 0.9 * j() - 0.2, 0.95 + 0.6 * j(), 0.07), 0.07, sq=0.9, seed=60 + i))
        return ps
    ps = shift(sack('tied'), -0.45, 0.0, 0) + shift(sack('slumped'), 0.0, 0.25, 0) + shift(sack('open'), 0.50, -0.10, 0)
    ps += shift(basket('apples'), -0.20, 0.75, 0) + shift(basket(), 0.55, 0.65, 0) + shift(sack('lying'), 0.95, 0.55, 0)
    return ps

def well_canopy():
    """Four posts and a tiled pyramid roof over well_base_a (same origin), with a pulley and bucket."""
    ps = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            ps.append((TIMBER, (sx * 0.86 - 0.07, sy * 0.86 - 0.07, 0.0), (sx * 0.86 + 0.07, sy * 0.86 + 0.07, 2.20), 'z'))
    ps += [(TIMBER, (-0.96, -0.96, 2.14), (0.96, -0.84, 2.26), 'x'), (TIMBER, (-0.96, 0.84, 2.14), (0.96, 0.96, 2.26), 'x'),
           (TIMBER, (-0.96, -0.84, 2.14), (-0.84, 0.84, 2.26), 'y'), (TIMBER, (0.84, -0.84, 2.14), (0.96, 0.84, 2.26), 'y'),
           (TIMBER, (-0.90, -0.05, 2.14), (0.90, 0.05, 2.24), 'x')]
    ps.append(hull('roof', [(sx * 1.20, sy * 1.20, 2.26) for sx in (-1, 1) for sy in (-1, 1)] + [(sx * 1.20, sy * 1.20, 2.34) for sx in (-1, 1) for sy in (-1, 1)] + [(0, 0, 3.20)], 1))
    ps += [lathe('gold', [(3.18, 0.06), (3.36, 0.03)], 6, grain=0), lathe(IRON, [(2.04, 0.10), (2.14, 0.10)], 8, grain=0),
           (TIMBER, (-0.02, -0.02, 1.10), (0.02, 0.02, 2.04), 'z')] + shift(bucket(), 0.0, 0.0, 0.62)
    return ps

def stocks(kind):
    if kind == 'stocks':   # a low two-board stocks for feet, a bench behind
        return [(TIMBER, (x - 0.07, -0.07, 0.0), (x + 0.07, 0.07, 0.62), 'z') for x in (-0.70, 0.70)] + [
            (STAVE, (-0.80, -0.05, 0.20), (0.80, 0.05, 0.36), 'x'), (STAVE, (-0.80, -0.05, 0.37), (0.80, 0.05, 0.54), 'x'),
            ('ink', (-0.45, -0.06, 0.32), (-0.31, 0.06, 0.41), None), ('ink', (0.31, -0.06, 0.32), (0.45, 0.06, 0.41), None),
            (IRON, (0.76, -0.06, 0.35), (0.82, 0.06, 0.42), None), (STAVE, (-0.70, -0.62, 0.36), (0.70, -0.30, 0.42), 'x'),
            (TIMBER, (-0.60, -0.56, 0.0), (-0.50, -0.36, 0.36), 'z'), (TIMBER, (0.50, -0.56, 0.0), (0.60, -0.36, 0.36), 'z')]
    # a pillory on a raised stone platform: post, hinged boards with neck and wrist holes, steps
    ps = [(ASHLAR, (-0.90, -0.90, 0.0), (0.90, 0.90, 0.42), None), (ASHLAR, (-0.45, 0.90, 0.0), (0.45, 1.25, 0.21), None),
          (TIMBER, (-0.08, -0.08, 0.42), (0.08, 0.08, 2.30), 'z'), (STAVE, (-0.50, -0.06, 1.62), (0.50, 0.06, 1.78), 'x'), (STAVE, (-0.50, -0.06, 1.79), (0.50, 0.06, 1.95), 'x'),
          ('ink', (-0.07, -0.07, 1.73), (0.07, 0.07, 1.84), None), ('ink', (-0.36, -0.07, 1.74), (-0.26, 0.07, 1.83), None), ('ink', (0.26, -0.07, 1.74), (0.36, 0.07, 1.83), None),
          hull(TIMBER, [(sx * 0.12, sy * 0.12, 2.30) for sx in (-1, 1) for sy in (-1, 1)] + [(0, 0, 2.42)])]
    return ps

def tavern_table(kind):
    if kind == 'long':     # a trestle table with two benches, mugs and a jug
        ps = table() + [(STAVE, (-0.80, sy * 0.62 - 0.14, 0.42), (0.80, sy * 0.62 + 0.14, 0.47), 'x') for sy in (-1, 1)]
        for sy in (-1, 1):
            for x in (-0.60, 0.60): ps.append((TIMBER, (x - 0.04, sy * 0.62 - 0.10, 0.0), (x + 0.04, sy * 0.62 + 0.10, 0.42), 'z'))
        for x, y in ((-0.50, 0.18), (-0.10, -0.20), (0.35, 0.15)):
            ps += [lathe(STAVE, [(0.76, 0.05), (0.88, 0.05)], 6, c=(x, y, 0), grain=3), (IRON, (x + 0.05, y - 0.01, 0.79), (x + 0.08, y + 0.01, 0.85), None)]
        ps += [lathe(CLAY, [(0.76, 0.06), (0.84, 0.08), (0.94, 0.05), (0.98, 0.04)], 8, c=(0.62, -0.12, 0), grain=0)]
        return ps
    # a barrel standing as a table, with two stools and a tankard
    ps = barrel() + shift(stool('round'), 0.62, 0.20, 0) + shift(stool('square'), -0.55, -0.35, 0)
    ps += [lathe(STAVE, [(0.80, 0.05), (0.92, 0.05)], 6, c=(0.08, 0.05, 0), grain=3), (IRON, (0.13, 0.04, 0.83), (0.16, 0.06, 0.89), None)]
    return ps

def flagpole(kind):
    """A tall pole on a stone foot with a flag (static, hanging in a breeze), or a long banner on a crossbar."""
    ps = [(ASHLAR, (-0.25, -0.25, 0.0), (0.25, 0.25, 0.24), None), lathe(TIMBER, [(0.24, 0.07), (5.20, 0.045)], 8, grain=3), lathe('gold', [(5.20, 0.08), (5.34, 0.04)], 8, grain=0)]
    if kind == 'flag':
        ps += [hull('red.301', [(0.05, -0.02, 4.30), (0.05, 0.02, 4.30), (0.05, -0.02, 5.10), (0.05, 0.02, 5.10),
                                (1.25, -0.05, 4.38), (1.25, 0.01, 4.38), (1.25, -0.05, 5.02), (1.25, 0.01, 5.02)]),
               hull('gold', [(0.40, -0.06, 4.60), (0.40, 0.03, 4.60), (0.80, -0.06, 4.60), (0.80, 0.03, 4.60), (0.60, -0.06, 4.88), (0.60, 0.03, 4.88)])]
    else:
        ps += [(TIMBER, (-0.55, -0.03, 4.70), (0.55, 0.03, 4.78), 'x'),
               ('ext', 'blue.302', [(-0.025, 4.70), (0.025, 4.70), (0.025, 2.60), (0.0, 2.40), (-0.025, 2.60)], -0.48, 0.48, 3),
               ('gold', (-0.18, -0.035, 3.40), (0.18, 0.035, 3.80), None)]
    return ps

def statue(kind):
    """A figure on a moulded plinth, in dressed stone: a robed founder, or an urn on a column."""
    ps = [(ASHLAR, (-0.75, -0.75, 0.0), (0.75, 0.75, 0.20), None), (DRESSED, (-0.55, -0.55, 0.20), (0.55, 0.55, 1.30), None),
          (ASHLAR, (-0.65, -0.65, 1.30), (0.65, 0.65, 1.42), None), (DRESSED, (-0.22, 0.551, 0.55), (0.22, 0.56, 0.95), None)]   # a plaque
    if kind == 'figure':
        ps += [lathe(DRESSED, [(1.42, 0.34), (2.20, 0.26), (2.70, 0.22), (2.90, 0.15)], 8, sy=0.75, grain=3),        # robe
               blobp(DRESSED, (0, 0.02, 3.05), 0.15, sq=1.1, seed=77),                                                   # head
               rod(DRESSED, (0.20, 2.80), (0.50, 3.25), 0.11, (-0.06, 0.06)), (DRESSED, (0.47, -0.04, 3.20), (0.55, 0.04, 3.70), 'z'),   # arm raised with a staff
               rod(DRESSED, (-0.20, 2.80), (-0.30, 2.30), 0.11, (-0.06, 0.06))]
    else:
        ps += [lathe(DRESSED, [(1.42, 0.20), (2.60, 0.16)], 8, grain=3), lathe(ASHLAR, [(2.60, 0.24), (2.70, 0.24)], 8, grain=0),
               lathe(DRESSED, [(2.70, 0.12), (2.85, 0.22), (3.05, 0.20), (3.15, 0.10), (3.30, 0.04)], 8, grain=0)]
    return ps

SC_LAMP = 1.32     # the column statue's lamps: posts at the bottom step's corners, +-1.32
SC_LAMP_B = 2.30   # their lantern foot (lantern_head); glass centre 0.14 above it
SC_TOP = 5.62      # top of the column's abacus: the figure stands here
def statue_column():
    """A founder on a tall column for a big square (request statue_column_a): a three-step base 3.0 square with an iron
    lamp at each corner of the bottom step, a moulded pedestal with a bronze plaque on its front (+Y, -Z in glTF), a
    round shaft with a moulded foot and capital, all 5.0 from the top step to the abacus at 5.62, and an armoured figure
    2.4 tall on it: surcoat, cloak, a kite shield on the left arm and a sword raised forward in the right."""
    ps = [(ASHLAR, (-1.50, -1.50, 0.0), (1.50, 1.50, 0.22), None), (ASHLAR, (-1.18, -1.18, 0.22), (1.18, 1.18, 0.44), None),
          (ASHLAR, (-0.88, -0.88, 0.44), (0.88, 0.88, 0.66), None)]
    # the pedestal: a base course, the die with its plaque, a cornice
    ps += [(ASHLAR, (-0.80, -0.80, 0.66), (0.80, 0.80, 0.86), None), (DRESSED, (-0.68, -0.68, 0.86), (0.68, 0.68, 2.20), None),
           (ASHLAR, (-0.80, -0.80, 2.20), (0.80, 0.80, 2.36), None), ('gold', (-0.24, 0.68, 1.30), (0.24, 0.71, 1.68), None)]
    # the column: a moulded foot, a tapering shaft, a capital and abacus
    ps += [lathe(ASHLAR, [(2.36, 0.58), (2.46, 0.58), (2.56, 0.48)], 12, grain=0),
           lathe(DRESSED, [(2.56, 0.44), (5.20, 0.38)], 12, grain=3),
           lathe(ASHLAR, [(5.20, 0.40), (5.30, 0.46), (5.40, 0.56)], 12, grain=0),
           (ASHLAR, (-0.62, -0.62, 5.40), (0.62, 0.62, SC_TOP), None)]
    # the lamps: an iron post on a small foot at each corner of the bottom step
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * SC_LAMP, sy * SC_LAMP
            ps += [(IRON, (x - 0.09, y - 0.09, 0.22), (x + 0.09, y + 0.09, 0.40), None),
                   (IRON, (x - 0.04, y - 0.04, 0.40), (x + 0.04, y + 0.04, SC_LAMP_B), 'z'),
                   (IRON, (x - 0.07, y - 0.07, SC_LAMP_B - 0.06), (x + 0.07, y + 0.07, SC_LAMP_B), None)] + lantern_head(x, y, SC_LAMP_B)
    # the figure, in dressed stone
    z = SC_TOP
    ps += [(DRESSED, (-0.42, -0.36, z), (0.42, 0.36, z + 0.08), None)]                                  # its own slab
    for sx in (-1, 1):                                                                                     # armoured legs, a stride
        ps += [stick(DRESSED, (sx * 0.14, sx * 0.08, z + 0.08), (sx * 0.12, 0.0, z + 0.80), 0.17, 0.19),
               (DRESSED, (sx * 0.14 - 0.10, sx * 0.08 - 0.06, z + 0.08), (sx * 0.14 + 0.10, sx * 0.08 + 0.16, z + 0.18), None)]   # feet
    ps += [lathe(DRESSED, [(z + 0.62, 0.36), (z + 1.30, 0.27)], 8, sy=0.72, grain=3),                       # the surcoat skirt
           lathe(DRESSED, [(z + 1.28, 0.27), (z + 1.70, 0.33), (z + 1.86, 0.22)], 8, sy=0.68, grain=3),       # the chest
           (DRESSED, (-0.30, -0.22, z + 1.24), (0.30, 0.22, z + 1.32), None),                                 # the belt
           lathe(DRESSED, [(z + 1.84, 0.08), (z + 1.92, 0.08)], 8, grain=0),                                  # the neck
           lathe(DRESSED, [(z + 1.92, 0.14), (z + 2.10, 0.15), (z + 2.24, 0.12), (z + 2.30, 0.05)], 8, grain=0),   # the helmet
           (DRESSED, (-0.03, -0.03, z + 2.28), (0.03, 0.03, z + 2.42), None)]                                 # its crest spike
    ps += [blobp(DRESSED, (sx * 0.33, 0.0, z + 1.76), 0.14, sq=0.8, seed=91 + sx) for sx in (-1, 1)]        # pauldrons
    # the cloak, hanging from the shoulders behind (-Y) to the slab
    ps.append(hull(DRESSED, [(-0.32, -0.16, z + 1.80), (0.32, -0.16, z + 1.80), (-0.32, -0.24, z + 1.80), (0.32, -0.24, z + 1.80),
                             (-0.42, -0.24, z + 0.10), (0.42, -0.24, z + 0.10), (-0.42, -0.34, z + 0.10), (0.42, -0.34, z + 0.10)], 3))
    # right arm (+X) raised forward, the sword held up and out over the square
    sh, el, hd = (0.36, 0.02, z + 1.72), (0.46, 0.20, z + 1.95), (0.48, 0.34, z + 2.22)
    ps += [stick(DRESSED, sh, el, 0.14), stick(DRESSED, el, hd, 0.13), blobp(DRESSED, hd, 0.08, seed=95),
           stick(DRESSED, (0.48, 0.30, z + 2.16), (0.48, 0.42, z + 2.30), 0.07),                                # the grip
           stick(DRESSED, (0.32, 0.40, z + 2.33), (0.64, 0.40, z + 2.33), 0.07),                                # the cross guard
           stick(DRESSED, (0.48, 0.40, z + 2.30), (0.48, 0.66, z + 2.95), 0.09, 0.05)]                          # the blade
    # left arm (-X) bent, the kite shield on it facing out to the side and front
    ps += [stick(DRESSED, (-0.36, 0.02, z + 1.72), (-0.44, 0.06, z + 1.30), 0.14)]
    ps.append(hull(DRESSED, [(-0.50, -0.02, z + 1.62), (-0.50, 0.36, z + 1.62), (-0.56, -0.02, z + 1.62), (-0.56, 0.36, z + 1.62),
                             (-0.50, -0.04, z + 1.30), (-0.50, 0.38, z + 1.30), (-0.56, -0.04, z + 1.30), (-0.56, 0.38, z + 1.30),
                             (-0.50, 0.17, z + 0.80), (-0.56, 0.17, z + 0.80)], 3))
    ps += [blobp('gold', (-0.57, 0.17, z + 1.40), 0.05, seed=97)]                                            # the boss
    return ps

def fountain_tiered():
    """A large three-tier fountain for a big square: a 4.6 octagonal basin with a seat-height rim, a
    middle bowl, a top bowl and a finial; water in every tier."""
    ps = ring(ASHLAR, [(0.0, 2.30), (0.55, 2.30)], 0.22, 8, rot=22.5, grain=0) + ring(ASHLAR, [(0.55, 2.40), (0.66, 2.40)], 0.36, 8, rot=22.5, grain=0)
    ps += [lathe(STONE, [(0.0, 2.10), (0.12, 2.10)], 8, rot=22.5, grain=0), lathe(WATER, [(0.40, 2.10), (0.44, 2.10)], 8, rot=22.5, grain=0)]
    ps += [lathe(DRESSED, [(0.0, 0.55), (0.6, 0.42), (1.30, 0.30)], 8, grain=3)]
    ps += ring(ASHLAR, [(1.30, 0.50), (1.42, 1.05), (1.52, 1.10)], 0.08, 12, grain=0) + [lathe(WATER, [(1.42, 1.00), (1.45, 1.00)], 12, grain=0)]
    ps += [lathe(DRESSED, [(1.45, 0.22), (2.20, 0.16)], 8, grain=3)]
    ps += ring(ASHLAR, [(2.20, 0.30), (2.30, 0.60), (2.38, 0.62)], 0.07, 10, grain=0) + [lathe(WATER, [(2.30, 0.55), (2.33, 0.55)], 10, grain=0)]
    ps += [lathe(DRESSED, [(2.33, 0.10), (2.60, 0.08), (2.72, 0.13), (2.85, 0.04)], 8, grain=0)]
    for a in range(4):   # four spouting lion heads on the lower shaft
        ca, sa = math.cos(math.radians(45 + 90 * a)), math.sin(math.radians(45 + 90 * a))
        ps.append(blobp(DRESSED, (0.48 * ca, 0.48 * sa, 0.95), 0.12, seed=80 + a))
    return ps

def trough_horse():
    """A long stone horse trough, 1.8 long, full of water, with a cast-iron spout post at one end."""
    ps = [(STONE, (-0.90, -0.34, 0.0), (0.90, -0.24, 0.62), None), (STONE, (-0.90, 0.24, 0.0), (0.90, 0.34, 0.62), None),
          (STONE, (-0.90, -0.24, 0.0), (-0.80, 0.24, 0.62), None), (STONE, (0.80, -0.24, 0.0), (0.90, 0.24, 0.62), None),
          (STONE, (-0.80, -0.24, 0.0), (0.80, 0.24, 0.16), None), (WATER, (-0.80, -0.24, 0.50), (0.80, 0.24, 0.53), None),
          (ASHLAR, (-0.95, -0.38, 0.62), (0.95, -0.30, 0.68), None), (ASHLAR, (-0.95, 0.30, 0.62), (0.95, 0.38, 0.68), None)]
    ps += [lathe(IRON, [(0.0, 0.10), (1.10, 0.08), (1.25, 0.11)], 8, c=(1.10, 0, 0), grain=0), (IRON, (0.86, -0.03, 0.85), (1.10, 0.03, 0.92), None)]
    return ps

def wash_basin():
    """A round stone wash basin with water, a washboard leaning in it, a bucket and a basket of linen."""
    ps = ring(STONE, [(0.0, 0.70), (0.55, 0.70)], 0.12, 12, grain=0) + ring(ASHLAR, [(0.53, 0.75), (0.60, 0.75)], 0.20, 12, grain=0)
    ps += [lathe(STONE, [(0.0, 0.58), (0.10, 0.58)], 12, grain=0), lathe(WATER, [(0.42, 0.58), (0.45, 0.58)], 12, grain=0),
           rod(STAVE, (0.20, 0.30), (0.55, 0.95), 0.30, (-0.02, 0.02))]
    ps += shift(bucket(water=True), 0.95, 0.30, 0) + shift(basket(), -0.95, 0.20, 0)
    ps += [lathe('bone.301', [(0.14, 0.20), (0.24, 0.17), (0.30, 0.08)], 8, c=(-0.95, 0.20, 0), grain=0)]   # folded linen in the basket
    return ps


# ---------------------------------------------------------------- a washing stone (request washing_stone_a)
def washing_stone():
    """A flat washing slab at a river's edge, 1.4 x 0.9 x 0.4 (request washing_stone_a): a thick rough slab bedded on
    fieldstones, its top sloping down to the water (+Y, glTF -Z), a wet sheet spread on it and lapping over the water
    edge, a timber washing paddle lying across it and a basket of linen on the bank at +X."""
    X0, X1, Y0, Y1 = -0.66, 0.30, -0.38, 0.40
    top = lambda y: 0.40 - 0.15 * (y - Y0) / (Y1 - Y0)     # the slab's top, falling toward the water
    j = rnd(47)
    rim = [(-0.66, -0.20), (-0.52, -0.38), (0.10, -0.40), (0.30, -0.24), (0.27, 0.30), (0.08, 0.42), (-0.50, 0.38), (-0.68, 0.16)]
    pts = []
    for x, y in rim:
        pts += [(x, y, top(y) - 0.11), (x + 0.03 * (1 if x < 0 else -1), y * 0.94, top(y) + 0.005 * j())]
    ps = [hull(STONE, pts, 0)]
    # the body under the slab: a squat boulder bedded in the bank, a little inset, so the slab sits on it
    ps.append(hull(STONE, [(x * 0.84 - 0.03, y * 0.82, 0.0) for x, y in rim] + [(x * 0.68 - 0.03, y * 0.66, top(y) - 0.10) for x, y in rim], 0))
    for i, (x, y, r) in enumerate(((-0.56, 0.34, 0.13), (0.20, 0.36, 0.12), (-0.74, -0.04, 0.10), (0.30, -0.36, 0.09))):
        ps.append(blobp(STONE, (x, y, r * 0.40), r, sq=0.6, seed=300 + i))          # fieldstones packed round its foot
    # the wash: a wrung sheet lying twisted along the slab, one end lapping over the water edge
    L = 'bone.301'
    for k, (x0, x1, y) in enumerate(((-0.50, -0.26, 0.05), (-0.28, -0.06, 0.12))):
        ps.append(hull(L, [(x, y + dy, top(y + dy) + dz) for x in (x0, x1) for dy in (-0.06, 0.06) for dz in (0.0, 0.08 - 0.01 * k)], 0))
    ps.append(hull(L, [(x, y, z) for x in (-0.12, 0.02) for y, z in ((0.14, top(0.14) + 0.06), (0.36, top(0.36) + 0.02), (0.43, top(0.40) - 0.02), (0.45, top(0.40) - 0.16), (0.41, top(0.40) - 0.16))], 0))
    # the paddle (a washing bat), lying across the slab: a broad blade and a round-ish handle
    def on(x, y, h): return (x, y, top(y) + h)
    c, s_ = math.cos(math.radians(-28)), math.sin(math.radians(-28))
    R = lambda u, v: (0.04 + u * c - v * s_, -0.06 + u * s_ + v * c)
    blade = [on(*R(u, v), h) for u in (-0.04, 0.30) for v in (-0.075, 0.075) for h in (0.005, 0.045)]
    handle = [on(*R(u, v), h) for u in (-0.30, -0.04) for v in (-0.03, 0.03) for h in (0.01, 0.07)]
    ps += [hull(TIMBER, blade, 1), hull(TIMBER, handle, 1)]
    # the basket of linen on the bank beside it
    ps += shift(basket(), 0.50, -0.14, 0)
    ps += [lathe(L, [(0.14, 0.20), (0.24, 0.17), (0.30, 0.08)], 8, c=(0.50, -0.14, 0), grain=0)]
    return ps


# ---------------------------------------------------------------- town square seats (requests bench_tree_ring_a, bench_free_a)
def bench_free():
    """A free-standing park bench with a back, 1.7 long: two raked timber ends with arms, two seat planks at 0.45,
    two back boards. The sitter faces +Y (glTF -Z)."""
    ps = []
    for x in (-0.78, 0.78):
        ps += [(TIMBER, (x - 0.045, 0.14, 0.0), (x + 0.045, 0.23, 0.66), 'z'),                         # front leg, up to the arm
               rod(TIMBER, (-0.22, 0.0), (-0.30, 0.98), 0.09, (x - 0.045, x + 0.045), plane='y'),      # back leg, raked up into the back post
               (TIMBER, (x - 0.05, -0.24, 0.36), (x + 0.05, 0.24, 0.42), 'y'),                         # seat bearer
               (TIMBER, (x - 0.05, -0.30, 0.64), (x + 0.05, 0.27, 0.70), 'y'),                         # arm
               (TIMBER, (x - 0.04, -0.20, 0.10), (x + 0.04, 0.20, 0.16), 'y')]                         # foot rail
    ps.append((TIMBER, (-0.74, -0.04, 0.10), (0.74, 0.02, 0.16), 'x'))                                  # stretcher
    ps += [(STAVE, (-0.85, y0, 0.42), (0.85, y1, 0.47), 'x') for y0, y1 in ((-0.24, -0.04), (0.03, 0.25))]   # seat planks
    for z0, z1, y in ((0.58, 0.72, -0.255), (0.80, 0.94, -0.285)):                                      # back boards, leaning with the posts
        ps.append(hull(STAVE, [(sx * 0.85, y + dy, z) for sx in (-1, 1) for dy in (-0.025, 0.025) for z in (z0, z1)], 1))
    return ps

def bench_tree_ring():
    """An octagonal timber bench round a tree, 3.4 across its flats, seats facing out: a seat ring at 0.45 on two legs
    at every corner, a back ring to 0.9 on posts round the trunk, an open ground ring 2.3 across inside for the trunk
    and its roots. Flats face the four axes, so each 90 degree view looks square at a seat."""
    K = 1 / math.cos(math.radians(22.5))                   # apothem to corner radius
    A_OUT, A_IN, A_BACK = 1.70, 1.20, 1.18                 # seat front, seat back, back ring (apothems)
    ps = ring(STAVE, [(0.40, A_OUT * K), (0.47, A_OUT * K)], (A_OUT - 1.48) * K, rot=0, grain=2)             # outer seat plank
    ps += ring(STAVE, [(0.40, 1.41 * K), (0.47, 1.41 * K)], (1.41 - A_IN) * K, rot=0, grain=2)               # inner seat plank
    ps += ring(TIMBER, [(0.24, (A_OUT - 0.05) * K), (0.40, (A_OUT - 0.05) * K)], 0.05 * K, rot=0, grain=2)   # apron under the seat front
    ps += ring(STAVE, [(0.47, A_BACK * K), (0.84, A_BACK * K)], 0.06 * K, rot=0, grain=2)                  # the back board, solid
    ps += ring(TIMBER, [(0.84, (A_BACK + 0.03) * K), (0.90, (A_BACK + 0.03) * K)], 0.12 * K, rot=0, grain=2)   # its cap rail
    ps += ring(TIMBER, [(0.10, 1.40 * K), (0.16, 1.40 * K)], 0.06 * K, rot=0, grain=2)                     # low stretcher ring
    ps = [('hull', m, pts, (2, 1, 1, 2, 2, 1, 1, 2)[i % 8]) for i, (_, m, pts, _) in enumerate(ps)]   # grain along each side (segment i faces 45 i degrees)
    for i in range(8):
        a = math.radians(22.5 + 45 * i); ca, sa = math.cos(a), math.sin(a)
        for r, top in (((A_OUT - 0.12) * K, 0.40), ((A_BACK - 0.08) * K, 0.84)):                   # a front leg, a back post at each corner
            cx, cy = r * ca, r * sa
            ps.append(lathe(TIMBER, [(0.0, 0.065), (top, 0.065)], 4, c=(cx, cy, 0), rot=math.degrees(a) + 45, grain=3))
    return ps


# ---------------------------------------------------------------- alchemists' yard (requests alchemy_bench_a, cauldron_a)
def flask(mat, x, y, z, r=0.10, neck=0.10, tall=1.0):
    """A glass flask: a round body r across and a narrow neck with a lip, standing at (x, y, z)."""
    h = 2 * r * tall
    return [lathe(mat, [(0.0, r * 0.55), (h * 0.25, r), (h * 0.65, r), (h, r * 0.40)], 8, c=(x, y, z), grain=0),
            lathe(mat, [(h - 0.01, 0.035), (h + neck, 0.035)], 6, c=(x, y, z), grain=0),
            lathe(mat, [(h + neck, 0.05), (h + neck + 0.03, 0.05)], 6, c=(x, y, z), grain=0)]

def alchemy_bench():
    """A bench with a copper still on a brick athanor. The table (top 0.80) runs -X; the athanor stands at +X,
    its fire mouth glowing on the front (+Y), a flue at its back to 1.9. The alembic's beak runs down into a
    blue receiver on the table; red and green flasks, a mortar and a book beside it, jars on the shelf below."""
    ps = [(STAVE, (-1.00, -0.38, 0.75), (0.32, 0.38, 0.80), 'x')]
    for x in (-0.94, 0.24):
        for y in (-0.32, 0.32): ps.append((TIMBER, (x - 0.04, y - 0.04, 0.0), (x + 0.04, y + 0.04, 0.75), 'z'))
    ps += [(STAVE, (-0.98, -0.34, 0.16), (0.28, 0.34, 0.20), 'x')]                                   # the shelf
    ps += shift(pot(small=True), -0.62, 0.04, 0.20) + shift(pot(small=True), -0.30, -0.08, 0.20) + shift(crate(0.16, 0.14, 0.24), 0.02, 0.06, 0.20)
    # athanor: brick body on a stone foot, a stone top, an arched fire mouth glowing, an iron door frame, the flue
    ps += [(STONE, (0.36, -0.38, 0.0), (1.00, 0.34, 0.12), None), (CLAY, (0.40, -0.34, 0.12), (0.96, 0.30, 0.86), None),
           (ASHLAR, (0.36, -0.38, 0.86), (1.00, 0.34, 0.93), None),
           (GLASS, (0.56, 0.29, 0.20), (0.80, 0.32, 0.44), None), (IRON, (0.52, 0.30, 0.16), (0.84, 0.34, 0.20), None),
           (IRON, (0.52, 0.30, 0.44), (0.84, 0.34, 0.49), None), (IRON, (0.52, 0.30, 0.20), (0.56, 0.34, 0.44), None),
           (IRON, (0.80, 0.30, 0.20), (0.84, 0.34, 0.44), None),
           (CLAY, (0.74, -0.34, 0.93), (0.96, -0.12, 1.84), None), (ASHLAR, (0.71, -0.37, 1.84), (0.99, -0.09, 1.90), None)]
    # the still: a copper cucurbit on the athanor, its head, and the beak down to the receiver
    c = (0.58, 0.04, 0.93)
    ps += [lathe('gold', [(0.0, 0.12), (0.08, 0.19), (0.24, 0.19), (0.34, 0.11), (0.40, 0.07)], 10, c=c, grain=0),
           lathe('gold', [(0.39, 0.055), (0.50, 0.055)], 8, c=c, grain=0),
           lathe('gold', [(0.49, 0.12), (0.58, 0.14), (0.66, 0.08), (0.70, 0.04)], 10, c=c, grain=0),
           stick('gold', (0.48, 0.04, 1.52), (0.10, 0.04, 1.06), 0.06)]
    ps += flask('blue.002', 0.10, 0.04, 0.80, r=0.13, neck=0.06)                                   # the receiver
    ps += flask('red.001', -0.22, 0.16, 0.80, r=0.10, neck=0.12) + flask('grass', -0.42, -0.14, 0.80, r=0.08, neck=0.16, tall=1.4)
    ps += flask('blue.002', -0.24, -0.20, 0.80, r=0.06, neck=0.06)
    ps += [lathe(DRESSED, [(0.0, 0.08), (0.08, 0.11), (0.12, 0.11)], 8, c=(-0.72, 0.14, 0.80), grain=0),   # mortar and pestle
           stick(TIMBER, (-0.74, 0.14, 0.86), (-0.62, 0.08, 1.04), 0.05),
           ('red', (-0.86, -0.28, 0.80), (-0.58, -0.06, 0.88), None), ('bone.301', (-0.85, -0.27, 0.80), (-0.59, -0.07, 0.87), None)]   # a book
    return ps

def cauldron():
    """A big iron cauldron hung on a chain from a tripod over a small fire in a ring of stones. 1.0 across, 1.4 tall."""
    ps = []
    for i in range(3):
        a = math.radians(90 + 120 * i)
        ps.append(stick(IRON, (0.48 * math.cos(a), 0.48 * math.sin(a), 0.0), (0.03 * math.cos(a), 0.03 * math.sin(a), 1.40), 0.06))
    ps += [lathe(IRON, [(1.32, 0.06), (1.42, 0.06)], 6, grain=0), (IRON, (-0.03, -0.03, 0.96), (0.03, 0.03, 1.34), None)]   # the collar and chain
    ps += [stick(IRON, (-0.30, 0.0, 0.84), (0.0, 0.0, 0.98), 0.04), stick(IRON, (0.30, 0.0, 0.84), (0.0, 0.0, 0.98), 0.04)]   # the bail
    ps += [lathe(IRON, [(0.38, 0.20), (0.46, 0.31), (0.62, 0.35), (0.80, 0.30)], 10, grain=0),
           lathe(WATER, [(0.79, 0.27), (0.81, 0.27)], 10, grain=0)]
    ps += ring(IRON, [(0.78, 0.33), (0.84, 0.33)], 0.05, 10, grain=0)
    for i in range(9):   # the ring of stones
        a = 2 * math.pi * i / 9
        ps.append(blobp(STONE, (0.36 * math.cos(a), 0.36 * math.sin(a), 0.06), 0.08, sq=0.7, seed=60 + i))
    ps += [stick(TIMBER, (-0.24, -0.10, 0.04), (0.22, 0.12, 0.10), 0.07), stick(TIMBER, (-0.20, 0.16, 0.05), (0.20, -0.14, 0.11), 0.07)]
    ps += [hull(GLASS, [(-0.14, -0.10, 0.06), (0.14, -0.10, 0.06), (-0.14, 0.10, 0.06), (0.14, 0.10, 0.06), (0.0, 0.0, 0.34), (0.06, 0.03, 0.26)]),
           hull(GLASS, [(-0.18, 0.0, 0.06), (-0.04, -0.06, 0.06), (-0.06, 0.08, 0.06), (-0.11, 0.01, 0.24)])]
    return ps


# ---------------------------------------------------------------- the camp (request camp_hearth_a)
def camp_hearth(lit=True):
    """The camp's cooking fire on open ground, 1.6 across, 1.6 tall: a ring of fieldstones round an ash bed,
    logs leaned into a cone and burning, an iron tripod with a pot on a chain over the flames.
    lit=False: the camp has moved on, the tripod and pot gone; grey ash, charred ends, two stones knocked out."""
    ps = []
    n = 11
    for i in range(n):   # the ring: big fieldstones, irregular, packed close
        a = 2 * math.pi * (i + 0.3) / n
        r, k = 0.50 + 0.03 * math.sin(3.1 * i), 0.10 + 0.025 * ((i * 7) % 3) / 2
        if not lit and i in (3, 8):   # knocked out of the ring, lying a little way off
            r += 0.20
        ps.append(blobp(STONE, (r * math.cos(a), r * math.sin(a), k * 0.62), k, sq=0.65, seed=200 + i))
    ash = 'steel' if lit else 'stone.002'
    ps.append(lathe(ash, [(0.0, 0.44), (0.03, 0.40), (0.06, 0.22)], 10, grain=0))   # the ash bed, a low mound
    if lit:
        for i in range(5):   # logs leaned into a cone, their feet on the ring's inside
            a = math.radians(18 + 72 * i)
            ps.append(stick(TIMBER, (0.38 * math.cos(a), 0.38 * math.sin(a), 0.06), (0.06 * math.cos(a), 0.06 * math.sin(a), 0.34), 0.08))
        ps += [hull(GLASS, [(-0.17, -0.13, 0.05), (0.17, -0.13, 0.05), (-0.17, 0.13, 0.05), (0.17, 0.13, 0.05), (0.02, 0.01, 0.58), (0.07, -0.03, 0.40)]),
               hull(GLASS, [(-0.24, -0.02, 0.05), (-0.06, -0.10, 0.05), (-0.08, 0.10, 0.05), (-0.13, 0.02, 0.36)]),
               hull(GLASS, [(0.08, 0.04, 0.05), (0.24, 0.02, 0.05), (0.14, 0.16, 0.05), (0.15, 0.08, 0.32)])]
        for i in range(3):   # the tripod, legs outside the ring
            a = math.radians(90 + 120 * i)
            ps.append(stick(IRON, (0.74 * math.cos(a), 0.74 * math.sin(a), 0.0), (0.03 * math.cos(a), 0.03 * math.sin(a), 1.58), 0.065))
        ps += [lathe(IRON, [(1.50, 0.07), (1.60, 0.07)], 6, grain=0), (IRON, (-0.03, -0.03, 1.02), (0.03, 0.03, 1.52), None)]   # the collar and chain
        ps += [stick(IRON, (-0.22, 0.0, 0.92), (0.0, 0.0, 1.04), 0.04), stick(IRON, (0.22, 0.0, 0.92), (0.0, 0.0, 1.04), 0.04)]   # the bail
        ps += [lathe(IRON, [(0.68, 0.10), (0.73, 0.19), (0.84, 0.23), (0.94, 0.21)], 10, grain=0),   # the pot, a round-bellied kettle
               lathe('dirt.302', [(0.93, 0.18), (0.945, 0.18)], 10, grain=0)]                               # stew in it
        ps += ring(IRON, [(0.92, 0.215), (0.97, 0.215)], 0.04, 10, grain=0)
    else:
        for (x0, y0, x1, y1) in ((-0.30, -0.06, 0.10, 0.14), (0.04, -0.28, 0.20, 0.16), (-0.18, 0.24, 0.24, 0.02)):   # charred ends fallen in
            ps.append(stick('ink', (x0, y0, 0.07), (x1, y1, 0.10), 0.07))
    return ps


# ---------------------------------------------------------------- the camp's field oven (request camp_oven_a)
def camp_oven():
    """The camp's bread oven, 1.2 across and 2.0 to the top of its stack, after the island picture (crop 25): a squat
    rubble drum (the oven) packed round with clay, a round rubble chimney stack rising from it, tapering to a ring of
    rough cap stones round a sooty flue at 1.92. The fire mouth is at the front foot (+Y here, -Z in glTF): two jamb
    stones and a flat lintel round a black opening with embers glowing in it, a flat hearth stone before it. A bread peel
    leans on the stack at -X and a few split billets lie at +X, ready to feed it."""
    ps = []
    # the oven drum: rubble, bellied a little, its shoulder packed round with a clay collar where the stack rises
    ps.append(lathe(STONE, [(0.0, 0.50), (0.22, 0.53), (0.62, 0.50), (0.86, 0.40)], 10, grain=0))
    ps.append(lathe('dirt', [(0.72, 0.465), (0.86, 0.42), (0.98, 0.34)], 10, grain=0))
    # the stack: rubble, tapering, its top a ring of rough cap stones round the soot-black flue
    ps.append(lathe(STONE, [(0.86, 0.33), (1.30, 0.30), (1.80, 0.26)], 9, grain=0))
    j = rnd(187)
    for i in range(7):
        a = 2 * math.pi * (i + 0.2) / 7
        ps.append(blobp(STONE, (0.24 * math.cos(a), 0.24 * math.sin(a), 1.84 + 0.03 * j()), 0.085 + 0.02 * j(), sq=0.75, seed=400 + i))
    ps.append(lathe('ink', [(1.78, 0.17), (1.90, 0.17)], 8, grain=0))
    # through-stones jutting from the stack's courses, so it reads as laid rubble, not a pipe
    for (a, z) in ((40, 1.10), (160, 1.30), (275, 1.05), (100, 1.55), (220, 1.62), (330, 1.42)):
        r = 0.31 - 0.08 * (z - 0.86)
        ps.append(blobp(STONE, (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), z), 0.075, sq=0.6, seed=420 + a))
    # the fire mouth at the front foot: jambs, lintel, the black opening and the embers
    ps += [(STONE, (-0.27, 0.38, 0.0), (-0.15, 0.58, 0.36), None), (STONE, (0.15, 0.38, 0.0), (0.27, 0.58, 0.36), None),
           (ASHLAR, (-0.30, 0.36, 0.36), (0.30, 0.60, 0.45), 'x'),
           ('ink', (-0.15, 0.36, 0.02), (0.15, 0.50, 0.36), None),
           hull(GLASS, [(-0.13, 0.48, 0.02), (0.13, 0.48, 0.02), (-0.13, 0.58, 0.02), (0.13, 0.58, 0.02), (-0.05, 0.50, 0.17), (0.06, 0.52, 0.14)]),
           (STONE, (-0.30, 0.58, 0.0), (0.30, 0.80, 0.04), 'x')]
    # a long-handled bread peel leaning on the stack at -X, and split billets lying at +X
    ps += [stick(TIMBER, (-0.62, 0.08, 0.0), (-0.40, 0.04, 1.36), 0.05),
           hull(TIMBER, [(-0.69, 0.08 + dy, z) for dy in (-0.15, 0.15) for z in (0.02, 0.26)] + [(-0.66, 0.08 + dy, z) for dy in (-0.15, 0.15) for z in (0.02, 0.26)])]
    for (x0, y0, x1, y1, z) in ((0.48, 0.30, 0.56, -0.20, 0.05), (0.58, 0.32, 0.64, -0.18, 0.05), (0.53, 0.30, 0.60, -0.18, 0.13)):
        ps.append(stick(TIMBER, (x0, y0, z), (x1, y1, z), 0.09))
    return ps


# ---------------------------------------------------------------- a soldier's armour stand (request armour_stand_a)
LEATHER = 'wood.304'   # the hide_chestnut drawing, reused: a brown leather jack
def armour_stand_cross(kind):
    """A soldier's armour stand at the camp, 0.9 across the arms and 1.8 to the helmet's crown, after the island picture
    (crops 23, 26): a squared post driven straight into the ground (a little heaped earth round its foot) with a cross
    arm at the shoulders. 'mail': a mail shirt hung on the arms, its sleeves pulled over them to the elbow, falling to
    mid-thigh with a belt, a mail collar at the neck and a conical iron helm with a nasal on the post top.
    'jack': a brown leather jack instead, shorter, with laced front, no helmet (the post's top bare).
    Either way a painted round shield leans against the post's foot at the front (+Y here, -Z in glTF)."""
    ps = [(TIMBER, (-0.05, -0.05, 0.0), (0.05, 0.05, 1.56), 'z'), (TIMBER, (-0.47, -0.045, 1.34), (0.47, 0.045, 1.43), 'x')]
    ps.append(hull('dirt', [(0.17 * math.cos(ang(i, 8)), 0.15 * math.sin(ang(i, 8)), 0.0) for i in range(8)] +
                           [(0.08 * math.cos(ang(i, 6)), 0.07 * math.sin(ang(i, 6)), 0.06) for i in range(6)]))   # earth heaped round the foot
    if kind == 'mail':
        M = 'steel.001'
        body = [(0.58, 0.29), (0.66, 0.27), (0.96, 0.24), (1.20, 0.26), (1.38, 0.25), (1.46, 0.13)]
        ps.append(lathe(M, body, 10, sx=1.08, sy=0.62, grain=0))
        for sx in (-1, 1):   # sleeves hung over the arm, to the elbow, sagging a little
            x0, x1 = sx * 0.22, sx * 0.44
            ps.append(hull(M, [(x, y, z) for x in (x0, x1) for y in (-0.10, 0.10) for z in ((1.27, 1.47) if x == x0 else (1.24, 1.45))]))
        ps.append(lathe('wood', [(0.92, 0.245 + 0.014), (0.98, 0.245 + 0.014)], 10, sx=1.08, sy=0.62, grain=0))   # belt
        ps.append(('gold', (-0.045, 0.14, 0.91), (0.045, 0.17, 0.99), None))                                      # buckle
        ps.append(('ink', (-0.015, 0.16, 0.58), (0.015, 0.19, 0.76), 'z'))                                       # the hem's riding split
        ps.append(lathe(M, [(1.43, 0.14), (1.50, 0.11), (1.54, 0.08)], 10, grain=0))                             # mail collar
        # the helm: a conical iron cap on the post top, a brow band and a nasal on the front
        ps.append(lathe(IRON, [(1.52, 0.135), (1.60, 0.135), (1.70, 0.11), (1.78, 0.05), (1.82, 0.0)], 10, grain=0))
        ps.append(lathe(IRON, [(1.52, 0.15), (1.57, 0.15)], 10, grain=0))
        ps.append(('steel.001', (-0.02, 0.13, 1.42), (0.02, 0.165, 1.58), 'z'))
        field, sx_ = 'red', 0.10
    else:
        J = LEATHER
        body = [(0.70, 0.28), (0.78, 0.27), (1.00, 0.24), (1.22, 0.26), (1.38, 0.25), (1.46, 0.12)]
        ps.append(lathe(J, body, 10, sx=1.08, sy=0.64, grain=0))
        for sx in (-1, 1):
            x0, x1 = sx * 0.22, sx * 0.42
            ps.append(hull(J, [(x, y, z) for x in (x0, x1) for y in (-0.10, 0.10) for z in ((1.27, 1.47) if x == x0 else (1.25, 1.45))]))
        ps.append(lathe('wood', [(0.96, 0.245 + 0.014), (1.02, 0.245 + 0.014)], 10, sx=1.08, sy=0.64, grain=0))  # belt
        ps.append((IRON, (-0.04, 0.145, 0.95), (0.04, 0.175, 1.03), None))
        ps.append(('ink', (-0.012, 0.16, 1.05), (0.012, 0.18, 1.42), 'z'))                                       # the laced front
        for z in (1.12, 1.22, 1.32): ps.append(('bone', (-0.035, 0.165, z), (0.035, 0.185, z + 0.025), 'x'))  # its lacing
        ps.append(lathe(TIMBER, [(1.56, 0.05), (1.60, 0.03)], 8, grain=0))                                      # the bare post top, rounded off
        field, sx_ = 'blue', -0.08
    ps += round_shield((sx_, 0.22, 0.33), 0.31, 0.30, field)
    return ps


# ---------------------------------------------------------------- a yard brazier (request brazier_a)
def brazier():
    """An iron fire basket on three legs, lit: 0.7 across, 1.2 to the flame tips. Three splayed legs with curled
    feet and a tie ring carry a shallow dish at 0.60; eight bars flare up from it to a heavy rim at 0.96, with a
    band round their middle, so the glowing coals show between them from every side. Charred billets stand out
    of the coals and three tongues of flame rise to about 1.2."""
    ps = []
    for i in range(3):   # the legs: splayed out to curled feet, their tops under the dish
        a = math.radians(90 + 120 * i)
        c, s = math.cos(a), math.sin(a)
        ps += [stick(IRON, (0.30 * c, 0.30 * s, 0.03), (0.15 * c, 0.15 * s, 0.64), 0.065),
               hull(IRON, [(0.30 * c + dx, 0.30 * s + dy, z) for dx in (-0.05, 0.05) for dy in (-0.05, 0.05) for z in (0.0, 0.05)])]
    ps += ring(IRON, [(0.24, 0.265), (0.29, 0.265)], 0.045, 9, grain=0)                  # the tie ring between the legs
    ps.append(lathe(IRON, [(0.56, 0.08), (0.62, 0.19), (0.68, 0.23)], 10, grain=0))      # the dish
    ps.append(lathe(GLASS, [(0.66, 0.21), (0.82, 0.27), (0.90, 0.25), (0.97, 0.14)], 10, grain=0))   # the coals, heaped
    for i in range(8):   # the bars, flaring from the dish to the rim
        a = 2 * math.pi * (i + 0.5) / 8
        c, s = math.cos(a), math.sin(a)
        ps.append(stick(IRON, (0.225 * c, 0.225 * s, 0.64), (0.31 * c, 0.31 * s, 0.94), 0.065))
    ps += ring(IRON, [(0.78, 0.295), (0.83, 0.295)], 0.04, 10, grain=0)                  # the middle band
    ps += ring(IRON, [(0.92, 0.335), (0.99, 0.335)], 0.06, 10, grain=0)                  # the rim
    ps += [stick('ink', (-0.14, -0.06, 0.86), (-0.04, 0.02, 1.06), 0.07),                  # charred billets out of the coals
           stick('ink', (0.12, -0.08, 0.86), (0.06, 0.04, 1.02), 0.07),
           stick('ink', (0.02, 0.15, 0.86), (-0.02, 0.06, 1.04), 0.07)]
    ps += [hull(GLASS, [(-0.15, -0.12, 0.92), (0.15, -0.12, 0.92), (-0.15, 0.12, 0.92), (0.15, 0.12, 0.92), (0.02, 0.0, 1.22), (0.06, -0.03, 1.10)]),
           hull(GLASS, [(-0.22, -0.02, 0.92), (-0.08, -0.12, 0.92), (-0.08, 0.10, 0.92), (-0.14, 0.0, 1.12)]),
           hull(GLASS, [(0.08, 0.04, 0.92), (0.22, 0.02, 0.92), (0.12, 0.16, 0.92), (0.14, 0.08, 1.10)])]
    return ps


# ---------------------------------------------------------------- animals at their stations (research item 14)
# Chunky, static, facing +X (the head). Bodies are turned solids along X; legs are short hulls.
GINGER, GREY, BROWN, WHITE, PINK, CHESTNUT, BLACK = 'autumn.303', 'steel.301', 'dirt.302', 'bone.302', 'skin.301', 'wood.304', 'ink.301'
def aleg(mat, x, y, z0, z1, w=0.05):
    return hull(mat, [(x + dx, y + dy, z) for dx in (-w / 2, w / 2) for dy in (-w / 2, w / 2) for z in (z0, z1)])

def ear(mat, x, y, z, h=0.06):
    return hull(mat, [(x - 0.025, y - 0.02, z), (x + 0.025, y - 0.02, z), (x - 0.025, y + 0.02, z), (x + 0.025, y + 0.02, z), (x, y, z + h)])

def cat(kind, m=GINGER):
    if kind == 'sitting':
        return [lathe(m, [(0.0, 0.10), (0.10, 0.11), (0.22, 0.07)], 8, sy=0.85), blobp(m, (0.03, 0, 0.30), 0.075, seed=5),
                ear(m, 0.03, -0.04, 0.35), ear(m, 0.03, 0.04, 0.35), blobp('ink', (0.10, -0.025, 0.31), 0.012, seed=6), blobp('ink', (0.10, 0.025, 0.31), 0.012, seed=7),
                rod(m, (-0.10, 0.02), (0.12, 0.02), 0.04, (0.10, 0.14))]                                  # tail curled round the feet
    return [lathe(m, [(-0.18, 0.05), (-0.10, 0.09), (0.08, 0.085), (0.15, 0.05)], 8, axis='x', c=(0, 0, 0.085), sy=0.75, grain=1),
            blobp(m, (0.20, 0.02, 0.11), 0.07, seed=8), ear(m, 0.20, -0.02, 0.16), ear(m, 0.20, 0.06, 0.16),
            rod(m, (-0.17, 0.03), (-0.32, 0.02), 0.035, (0.06, 0.10)), aleg(m, 0.18, -0.06, 0.0, 0.03, 0.05), aleg(m, 0.18, 0.04, 0.0, 0.03, 0.05)]

def dog():
    """A dog lying at a door, head up, front paws forward."""
    m = BROWN
    return [lathe(m, [(-0.32, 0.08), (-0.18, 0.15), (0.16, 0.14), (0.28, 0.08)], 8, axis='x', c=(0, 0, 0.14), sy=0.8, grain=1),
            blobp(m, (0.40, 0, 0.26), 0.10, sq=0.9, seed=12), hull(m, [(0.44, -0.05, 0.20), (0.44, 0.05, 0.20), (0.44, -0.05, 0.28), (0.44, 0.05, 0.28), (0.56, -0.03, 0.21), (0.56, 0.03, 0.21), (0.56, -0.03, 0.25), (0.56, 0.03, 0.25)]),
            blobp('ink', (0.57, 0, 0.235), 0.022, seed=13),
            hull(BLACK, [(0.36, -0.10, 0.32), (0.40, -0.10, 0.32), (0.36, -0.14, 0.18), (0.40, -0.14, 0.20)]), hull(BLACK, [(0.36, 0.10, 0.32), (0.40, 0.10, 0.32), (0.36, 0.14, 0.18), (0.40, 0.14, 0.20)]),
            hull(m, [(0.20, -0.10, 0.0), (0.52, -0.10, 0.0), (0.20, -0.04, 0.0), (0.52, -0.04, 0.0), (0.20, -0.10, 0.06), (0.50, -0.10, 0.05), (0.20, -0.04, 0.06), (0.50, -0.04, 0.05)]),
            hull(m, [(0.20, 0.10, 0.0), (0.52, 0.10, 0.0), (0.20, 0.04, 0.0), (0.52, 0.04, 0.0), (0.20, 0.10, 0.06), (0.50, 0.10, 0.05), (0.20, 0.04, 0.06), (0.50, 0.04, 0.05)]),
            rod(m, (-0.30, 0.10), (-0.55, 0.03), 0.05, (0.08, 0.13))]

def pig(x=0.0, y=0.0, rot=0.0):
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    parts = [lathe(PINK, [(-0.36, 0.13), (-0.26, 0.24), (0.20, 0.24), (0.32, 0.16)], 8, axis='x', c=(0, 0, 0.34), sy=0.85, grain=1),
             blobp(PINK, (0.40, 0, 0.36), 0.14, sq=0.9, seed=17), lathe(PINK, [(0.48, 0.07), (0.56, 0.07)], 8, axis='x', c=(0, 0, 0.33), grain=0),
             ear(PINK, 0.38, -0.08, 0.46, 0.08), ear(PINK, 0.38, 0.08, 0.46, 0.08)]
    parts += [aleg(PINK, lx, ly, 0.0, 0.20, 0.08) for lx in (-0.22, 0.20) for ly in (-0.12, 0.12)]
    return [('hull', p[1], [(x + px * ca - py * sa, y + px * sa + py * ca, pz) for px, py, pz in p[2]], p[3]) for p in parts]

def pig_pen():
    """A small pen of rails round a mud patch, a pig and a trough."""
    ps = []
    for sx in (-1, 1):
        for sy in (-1, 1): ps.append((TIMBER, (sx * 1.0 - 0.05, sy * 0.8 - 0.05, 0.0), (sx * 1.0 + 0.05, sy * 0.8 + 0.05, 0.75), 'z'))
        ps += [(TIMBER, (sx * 1.0 - 0.03, -0.80, z), (sx * 1.0 + 0.03, 0.80, z + 0.07), 'y') for z in (0.30, 0.60)]
    for sy in (-1, 1): ps += [(TIMBER, (-1.0, sy * 0.80 - 0.03, z), (1.0, sy * 0.80 + 0.03, z + 0.07), 'x') for z in (0.30, 0.60)]
    ps += [(STAVE, (0.45, -0.70, 0.0), (0.92, -0.45, 0.22), 'x'), (BROWN, (0.50, -0.66, 0.16), (0.87, -0.49, 0.19), None)]
    return ps + pig(-0.15, 0.05, 15)

def goose(x, y, rot):
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    T = lambda u, v, w: (x + u * ca - v * sa, y + u * sa + v * ca, w)
    parts = [lathe(WHITE, [(-0.17, 0.05), (-0.10, 0.11), (0.08, 0.10), (0.14, 0.05)], 8, axis='x', c=(0, 0, 0.20), sy=0.8, grain=1),
             rod(WHITE, (0.10, 0.22), (0.18, 0.46), 0.05, (-0.025, 0.025)), blobp(WHITE, (0.19, 0, 0.48), 0.05, seed=21)]
    out = [('hull', p[1], [T(px, py, pz) for px, py, pz in p[2]], p[3]) for p in parts]
    out.append(hull('gold', [T(0.22, -0.015, 0.46), T(0.22, 0.015, 0.46), T(0.22, -0.015, 0.49), T(0.22, 0.015, 0.49), T(0.30, 0, 0.47)]))
    out += [hull('gold', [T(dx, dy, z) for dx in (-0.01, 0.01) for dy in (yy - 0.01, yy + 0.01) for z in (0.0, 0.12)]) for yy in (-0.04, 0.04)]
    return out

def horse():
    """A horse standing at a rail, head toward +X: a chestnut with a dark mane and tail, saddled."""
    m = CHESTNUT
    ps = [lathe(m, [(-0.66, 0.20), (-0.46, 0.33), (0.36, 0.32), (0.56, 0.22)], 10, axis='x', c=(0, 0, 1.15), sy=0.85, grain=1)]
    for lx in (-0.44, 0.38):
        for ly in (-0.14, 0.14):
            ps += [hull(m, [(lx + dx, ly + dy, z) for dx in (-0.06, 0.06) for dy in (-0.05, 0.05) for z in (0.95,)] + [(lx + dx, ly + dy, 0.12) for dx in (-0.04, 0.04) for dy in (-0.04, 0.04)]),
                   hull(BLACK, [(lx + dx, ly + dy, z) for dx in (-0.05, 0.05) for dy in (-0.05, 0.05) for z in (0.0, 0.12)])]
    ps += [hull(m, [(0.42, -0.12, 1.10), (0.42, 0.12, 1.10), (0.56, -0.12, 1.42), (0.56, 0.12, 1.42), (0.70, -0.09, 1.78), (0.70, 0.09, 1.78), (0.82, -0.09, 1.70), (0.82, 0.09, 1.70), (0.64, -0.12, 1.20), (0.64, 0.12, 1.20)]),   # neck
           hull(m, [(0.70, -0.10, 1.80), (0.70, 0.10, 1.80), (0.86, -0.10, 1.84), (0.86, 0.10, 1.84), (1.08, -0.07, 1.52), (1.08, 0.07, 1.52), (1.02, -0.07, 1.44), (1.02, 0.07, 1.44), (0.76, -0.10, 1.62), (0.76, 0.10, 1.62)]),   # head
           ear(m, 0.74, -0.06, 1.84, 0.12), ear(m, 0.74, 0.06, 1.84, 0.12),
           hull(BLACK, [(0.46, -0.03, 1.40), (0.46, 0.03, 1.40), (0.70, -0.03, 1.86), (0.70, 0.03, 1.86), (0.40, -0.03, 1.30), (0.64, 0.0, 1.86), (0.52, 0.0, 1.34)]),        # mane
           hull(BLACK, [(-0.64, -0.05, 1.28), (-0.64, 0.05, 1.28), (-0.70, -0.05, 1.20), (-0.70, 0.05, 1.20), (-0.80, -0.07, 0.62), (-0.80, 0.07, 0.62), (-0.74, 0.0, 0.58)]),  # tail
           hull('red', [(-0.18, -0.30, 1.12), (0.20, -0.30, 1.12), (-0.18, 0.30, 1.12), (0.20, 0.30, 1.12), (-0.16, -0.26, 1.46), (0.18, -0.26, 1.46), (-0.16, 0.26, 1.46), (0.18, 0.26, 1.46)]),  # saddle cloth
           hull(BROWN, [(-0.12, -0.18, 1.44), (0.14, -0.18, 1.44), (-0.12, 0.18, 1.44), (0.14, 0.18, 1.44), (-0.16, 0.0, 1.56), (0.18, 0.0, 1.54)])]   # saddle
    return ps

def pigeons():
    out = []
    for x, y, rot, m in ((0.0, 0.0, 20, GREY), (0.28, 0.18, 140, GREY), (-0.22, 0.26, 260, WHITE), (0.10, -0.30, 60, GREY), (-0.30, -0.12, 200, GREY)):
        ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        T = lambda u, v, w: (x + u * ca - v * sa, y + u * sa + v * ca, w)
        for p in [lathe(m, [(-0.09, 0.02), (-0.05, 0.05), (0.04, 0.05), (0.07, 0.03)], 6, axis='x', c=(0, 0, 0.07), grain=0), blobp(m, (0.08, 0, 0.13), 0.035, seed=31)]:
            out.append(('hull', p[1], [T(px, py, pz) for px, py, pz in p[2]], p[3]))
        out.append(hull('red.001', [T(0.11, -0.008, 0.125), T(0.11, 0.008, 0.125), T(0.14, 0, 0.12), T(0.11, 0, 0.14)]))
    return out


# ---------------------------------------------------------------- gulls on a shore rock (request gulls_a)
# Herring gulls, about 0.5 long and 0.33 tall standing, head toward +X: white body and head, a pale
# grey mantle and folded wings, black wing tips, a yellow bill, pink legs. One stands on the shingle
# with its wings up, about to go (the loop hops it); the flock loop takes the whole lot off.
GULL_BACK = 'bone.303'
def gull(x, y, z, rot, up=False):
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    T = lambda u, v, w: (x + u * ca - v * sa, y + u * sa + v * ca, z + w)
    parts = [lathe(WHITE, [(-0.20, 0.03), (-0.12, 0.07), (0.05, 0.08), (0.13, 0.05)], 8, axis='x', c=(0, 0, 0.18), sy=0.85, grain=0),
             blobp(WHITE, (0.15, 0, 0.29), 0.055, seed=61),                                                       # head
             hull(WHITE, [(0.06, -0.05, 0.20), (0.06, 0.05, 0.20), (0.14, -0.035, 0.30), (0.14, 0.035, 0.30), (0.11, 0, 0.18)]),   # neck
             hull('gold', [(0.19, -0.016, 0.275), (0.19, 0.016, 0.275), (0.19, -0.016, 0.30), (0.19, 0.016, 0.30), (0.27, 0, 0.278), (0.27, 0, 0.29)])]   # bill
    if up:   # wings raised in a V over the back, black at the tips
        for sv in (-1, 1):
            parts += [hull(GULL_BACK, [(-0.10, sv * 0.05, 0.22), (0.08, sv * 0.05, 0.24), (-0.12, sv * 0.06, 0.26), (0.06, sv * 0.06, 0.28),
                                       (-0.16, sv * 0.20, 0.44), (0.00, sv * 0.20, 0.46), (-0.14, sv * 0.21, 0.47), (0.02, sv * 0.21, 0.49)]),
                      hull(BLACK, [(-0.16, sv * 0.20, 0.44), (0.00, sv * 0.20, 0.46), (-0.14, sv * 0.21, 0.47), (0.02, sv * 0.21, 0.49),
                                   (-0.20, sv * 0.27, 0.54), (-0.10, sv * 0.27, 0.55), (-0.19, sv * 0.28, 0.56), (-0.09, sv * 0.28, 0.57)])]
            parts.append(hull(GULL_BACK, [(-0.12, sv * 0.06, 0.16), (0.06, sv * 0.065, 0.17), (-0.12, sv * 0.05, 0.24), (0.06, sv * 0.05, 0.25)]))
    else:    # folded wings: a grey saddle over the back, crossed black tips past the tail
        parts += [hull(GULL_BACK, [(-0.12, -0.075, 0.15), (0.06, -0.075, 0.17), (-0.12, 0.075, 0.15), (0.06, 0.075, 0.17),
                                   (-0.10, -0.05, 0.25), (0.04, -0.05, 0.27), (-0.10, 0.05, 0.25), (0.04, 0.05, 0.27), (-0.24, 0, 0.20)]),
                  hull(BLACK, [(-0.20, -0.035, 0.17), (-0.20, 0.035, 0.17), (-0.20, -0.03, 0.22), (-0.20, 0.03, 0.22), (-0.32, 0, 0.21), (-0.32, 0, 0.23)])]
    parts += [aleg(PINK, 0.0, ly, 0.0, 0.11, 0.03) for ly in (-0.03, 0.03)]
    return [('hull', p[1], [T(px, py, pz) for px, py, pz in p[2]], p[3]) for p in parts]

def shore_rock(cx, cy, rx, ry, h, seed):
    """A low weathered rock: a jittered dome, wider than tall, its top a little flattened."""
    j = rnd(seed); pts = []
    for zz, k in ((0.0, 1.0), (0.45, 0.92), (0.8, 0.66), (1.0, 0.3)):
        for i in range(9):
            a = 2 * math.pi * (i + 0.5 * (zz in (0.45, 1.0))) / 9; f = k * (0.86 + 0.22 * j())
            pts.append((cx + rx * f * math.cos(a), cy + ry * f * math.sin(a), h * zz * (0.94 + 0.08 * j())))
    return hull('stone.303', pts)

GULLS = [(0.14, 0.05, 0.30, 20), (-0.22, -0.12, 0.27, 200), (0.40, -0.18, 0.20, 320), (-0.50, 0.28, 0.0, 70)]   # (x, y, z, heading); the last one takes off
def gulls():
    ps = [shore_rock(-0.02, -0.05, 0.56, 0.38, 0.32, 71), shore_rock(0.42, -0.10, 0.26, 0.24, 0.22, 72), shore_rock(-0.30, 0.30, 0.16, 0.13, 0.10, 73)]
    for gx, gy, rr in ((0.05, 0.10, 0.06), (-0.30, 0.0, 0.05), (0.30, -0.20, 0.045)):   # white splashes on the rock top
        z_ = 0.30 if gx < 0.25 else 0.21
        ps.append(hull('bone', [(gx + rr * math.cos(a), gy + rr * 0.7 * math.sin(a), z_ - 0.03) for a in (0, 2.1, 4.2)] +
                       [(gx + rr * math.cos(a), gy + rr * 0.7 * math.sin(a), z_ + 0.012) for a in (1.0, 3.1, 5.2)]))
    for k, (gx, gy, gz, rot) in enumerate(GULLS): ps += gull(gx, gy, gz, rot, up=k == 3)
    return ps


# ---------------------------------------------------------------- pasture beasts (requests cow_a, sheep_flock_a)
def cow():
    """A brown cow standing, head toward +X and a little low: a deep round barrel of a body, short
    legs, a white blaze, short horns, a pink udder, a tufted tail. The neck and head are one part
    from the shoulder (glTF pivot (0.50, 1.02, 0)) so the loop can drop it to the grass."""
    m = BROWN
    ps = [lathe(m, [(-0.80, 0.20), (-0.70, 0.34), (-0.30, 0.40), (0.30, 0.40), (0.56, 0.30)], 10, axis='x', c=(0, 0, 1.02), sy=0.92, grain=1),   # body
          hull(m, [(-0.72, -0.20, 1.30), (-0.72, 0.20, 1.30), (-0.64, -0.10, 1.44), (-0.64, 0.10, 1.44), (-0.40, -0.14, 1.42), (-0.40, 0.14, 1.42), (-0.40, 0, 1.30)]),   # the hip bones
          hull(m, [(0.10, -0.14, 1.38), (0.10, 0.14, 1.38), (0.40, -0.10, 1.40), (0.40, 0.10, 1.40), (0.10, 0, 1.44), (0.36, 0, 1.44), (0.20, 0, 1.30)])]           # withers
    for lx in (-0.52, 0.36):
        for ly in (-0.19, 0.19):
            ps += [hull(m, [(lx + dx, ly + dy, 0.82) for dx in (-0.10, 0.10) for dy in (-0.08, 0.08)] + [(lx + dx, ly + dy, 0.10) for dx in (-0.055, 0.055) for dy in (-0.05, 0.05)]),
                   hull(BLACK, [(lx + dx, ly + dy, z) for dx in (-0.06, 0.06) for dy in (-0.055, 0.055) for z in (0.0, 0.10)])]
    ps.append(blobp(PINK, (-0.34, 0, 0.66), 0.13, sq=0.8, seed=41))                                                     # udder
    ps += [hull(m, [(0.42, -0.20, 0.86), (0.42, 0.20, 0.86), (0.42, -0.22, 1.30), (0.42, 0.22, 1.30), (0.86, -0.13, 0.98), (0.86, 0.13, 0.98), (0.88, -0.13, 1.22), (0.88, 0.13, 1.22),
                    (0.58, 0.0, 0.72)]),                                                                                   # neck and dewlap
           hull(m, [(0.84, -0.16, 1.30), (0.84, 0.16, 1.30), (0.82, -0.16, 1.06), (0.82, 0.16, 1.06), (1.24, -0.10, 0.96), (1.24, 0.10, 0.96), (1.18, -0.10, 0.82), (1.18, 0.10, 0.82),
                    (0.94, -0.17, 1.26), (0.94, 0.17, 1.26)]),                                                             # the head, long, sloping to the muzzle
           hull(WHITE, [(0.86, -0.07, 1.33), (0.86, 0.07, 1.33), (0.95, -0.07, 1.29), (0.95, 0.07, 1.29), (1.25, -0.05, 0.98), (1.25, 0.05, 0.98), (1.18, -0.05, 1.00), (1.18, 0.05, 1.00)]),   # the blaze
           hull(PINK, [(1.19, -0.10, 0.81), (1.19, 0.10, 0.81), (1.26, -0.10, 0.86), (1.26, 0.10, 0.86), (1.27, -0.08, 0.97), (1.27, 0.08, 0.97), (1.15, -0.10, 0.90), (1.15, 0.10, 0.90)])]   # muzzle
    for sy in (-1, 1):
        ps += [hull('bone', [(0.86, sy * 0.10, 1.27), (0.93, sy * 0.10, 1.27), (0.86, sy * 0.10, 1.35), (0.93, sy * 0.10, 1.35), (0.88, sy * 0.30, 1.43), (0.91, sy * 0.30, 1.47)]),     # horn
               hull(m, [(0.86, sy * 0.15, 1.15), (0.94, sy * 0.15, 1.15), (0.86, sy * 0.15, 1.24), (0.94, sy * 0.15, 1.24), (0.88, sy * 0.34, 1.14), (0.91, sy * 0.34, 1.19)]),     # ear
               blobp(BLACK, (1.02, sy * 0.15, 1.17), 0.035, seed=43 + sy)]                                                                                                       # eye
    ps += [hull(m, [(-0.78, -0.035, 1.30), (-0.78, 0.035, 1.30), (-0.74, -0.035, 1.36), (-0.74, 0.035, 1.36), (-0.84, -0.035, 0.62), (-0.84, 0.035, 0.62), (-0.81, 0.0, 0.62)]),   # tail
           hull(BLACK, [(-0.86, -0.05, 0.64), (-0.80, -0.05, 0.64), (-0.86, 0.05, 0.64), (-0.80, 0.05, 0.64), (-0.84, 0.0, 0.42)])]                                                 # its switch
    return ps

def sheep(x, y, rot, graze):
    """One sheep, 0.95 long: a lumpy wool body on bone, black face, ears and legs. graze: head down to the grass."""
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    W = WHITE
    parts = [lathe(W, [(-0.40, 0.14), (-0.30, 0.25), (0.18, 0.26), (0.30, 0.16)], 8, axis='x', c=(0, 0, 0.52), sy=0.92, grain=1),
             blobp(W, (-0.16, 0.0, 0.72), 0.14, sq=0.7, seed=51), blobp(W, (0.10, 0.0, 0.73), 0.13, sq=0.7, seed=52), blobp(W, (-0.36, 0.0, 0.58), 0.12, seed=53)]
    parts += [aleg(BLACK, lx, ly, 0.0, 0.34, 0.07) for lx in (-0.24, 0.16) for ly in (-0.11, 0.11)]
    if graze:   # neck down, muzzle in the grass
        parts += [hull(W, [(0.22, -0.13, 0.48), (0.22, 0.13, 0.48), (0.22, -0.13, 0.70), (0.22, 0.13, 0.70), (0.42, -0.08, 0.34), (0.42, 0.08, 0.34), (0.40, -0.08, 0.50), (0.40, 0.08, 0.50)]),
                  hull(BLACK, [(0.36, -0.075, 0.44), (0.36, 0.075, 0.44), (0.46, -0.08, 0.48), (0.46, 0.08, 0.48), (0.55, -0.05, 0.06), (0.55, 0.05, 0.06), (0.47, -0.05, 0.04), (0.47, 0.05, 0.04)])]
        ex, ez = 0.44, 0.42
    else:       # head up, looking
        parts += [hull(W, [(0.20, -0.13, 0.52), (0.20, 0.13, 0.52), (0.20, -0.13, 0.76), (0.20, 0.13, 0.76), (0.40, -0.08, 0.62), (0.40, 0.08, 0.62), (0.40, -0.08, 0.80), (0.40, 0.08, 0.80)]),
                  hull(BLACK, [(0.36, -0.075, 0.70), (0.36, 0.075, 0.70), (0.40, -0.08, 0.88), (0.40, 0.08, 0.88), (0.60, -0.05, 0.66), (0.60, 0.05, 0.66), (0.56, -0.05, 0.58), (0.56, 0.05, 0.58)])]
        ex, ez = 0.40, 0.84
    for sy in (-1, 1):
        parts.append(hull(BLACK, [(ex - 0.03, sy * 0.06, ez), (ex + 0.03, sy * 0.06, ez), (ex - 0.03, sy * 0.06, ez - 0.05), (ex + 0.03, sy * 0.06, ez - 0.05), (ex - 0.01, sy * 0.19, ez - 0.05), (ex + 0.01, sy * 0.19, ez - 0.03)]))
    return [('hull', p[1], [(x + px * ca - py * sa, y + px * sa + py * ca, pz) for px, py, pz in p[2]], p[3]) for p in parts]

SHEEP = [(-0.45, -0.32, 15, True), (0.52, -0.22, -20, False), (0.05, 0.38, 170, True), (-0.62, 0.42, 120, False)]   # x, y, heading, grazing
def sheep_flock():
    return [p for x, y, r, gz in SHEEP for p in sheep(x, y, r, gz)]


# ---------------------------------------------------------------- draught oxen (request ox_a)
# Big horned working oxen for the convoy, 2.5 long, head toward +X: a long deep barrel of a body, a hump of withers,
# a deep dewlap, short thick legs, a broad brow under wide horns that curve out, up and forward. Poses: 'stand',
# 'graze' (head down to the grass), 'lie' (couched, legs folded under, head up). ox_yoke_pair_a is two standing oxen
# under one neck yoke, the cart pole's ring at the yoke's middle.
DUN = 'dirt.307'
MATS['dirt.307'] = 'props/fur_dun'   # an ox's dun: short fur a step paler than fur_brown, on the dirt ramp
OX_NECK = (0.62, 1.15)   # Blender (x, z) of the neck root: the head turns and nods about it
def ox(pose='stand', m=BROWN, x=0.0, y=0.0, rot=0.0):
    lie = pose == 'lie'
    bz = 0.62 if lie else 1.12          # the body's axis height
    ps = [lathe(m, [(-1.00, 0.24), (-0.88, 0.42), (-0.30, 0.50), (0.35, 0.52), (0.70, 0.40)], 10, axis='x', c=(0, 0, bz), sy=0.88, grain=1),
          hull(m, [(0.15, -0.22, bz + 0.38), (0.15, 0.22, bz + 0.38), (0.55, -0.16, bz + 0.46), (0.55, 0.16, bz + 0.46), (0.30, 0, bz + 0.54), (0.70, 0, bz + 0.28)]),   # withers' hump
          hull(m, [(-0.92, -0.24, bz + 0.30), (-0.92, 0.24, bz + 0.30), (-0.70, -0.14, bz + 0.46), (-0.70, 0.14, bz + 0.46), (-0.45, 0, bz + 0.32)])]               # hip bones
    if lie:   # legs folded: forelegs tucked forward under the chest, the hind legs' haunches bulging out at the sides
        for sy in (-1, 1):
            ps += [hull(m, [(0.30, sy * 0.30, 0.02), (0.30, sy * 0.12, 0.02), (0.85, sy * 0.28, 0.02), (0.85, sy * 0.14, 0.02), (0.40, sy * 0.30, 0.30), (0.75, sy * 0.24, 0.20)]),
                   hull(BLACK, [(0.84, sy * 0.27, 0.0), (0.84, sy * 0.15, 0.0), (0.96, sy * 0.26, 0.0), (0.96, sy * 0.16, 0.0), (0.88, sy * 0.21, 0.12)]),
                   blobp(m, (-0.52, sy * 0.36, 0.34), 0.32, sq=0.95, seed=60 + sy)]   # the haunch, the hind leg folded under it
    else:
        for lx in (-0.68, 0.45):
            for ly in (-0.24, 0.24):
                ps += [hull(m, [(lx + dx, ly + dy, 0.90) for dx in (-0.13, 0.13) for dy in (-0.10, 0.10)] + [(lx + dx, ly + dy, 0.12) for dx in (-0.07, 0.07) for dy in (-0.065, 0.065)]),
                       hull(BLACK, [(lx + dx, ly + dy, zz) for dx in (-0.08, 0.08) for dy in (-0.07, 0.07) for zz in (0.0, 0.12)])]
    # the neck and dewlap, the head: hz drops the head (grazing), hx brings it forward
    hz, hx = {'stand': (0.0, 0.0), 'graze': (-0.88, 0.12), 'lie': (-0.36, 0.0)}[pose]
    nz = bz - 1.12   # the neck root follows the body down when lying
    ps += [hull(m, [(0.60, -0.26, 0.90 + nz), (0.60, 0.26, 0.90 + nz), (0.60, -0.28, 1.45 + nz), (0.60, 0.28, 1.45 + nz), (1.00 + hx, -0.17, 1.05 + hz), (1.00 + hx, 0.17, 1.05 + hz),
                    (1.02 + hx, -0.17, 1.32 + hz), (1.02 + hx, 0.17, 1.32 + hz), (0.72, 0.0, max(0.66 + nz, 0.05))]),
           hull(m, [(0.96 + hx, -0.20, 1.40 + hz), (0.96 + hx, 0.20, 1.40 + hz), (0.96 + hx, -0.19, 1.10 + hz), (0.96 + hx, 0.19, 1.10 + hz), (1.36 + hx, -0.13, 1.00 + hz),
                    (1.36 + hx, 0.13, 1.00 + hz), (1.32 + hx, -0.13, 0.86 + hz), (1.32 + hx, 0.13, 0.86 + hz)]),
           hull(BLACK, [(1.31 + hx, -0.13, 0.85 + hz), (1.31 + hx, 0.13, 0.85 + hz), (1.39 + hx, -0.12, 0.92 + hz), (1.39 + hx, 0.12, 0.92 + hz), (1.38 + hx, -0.10, 1.02 + hz), (1.38 + hx, 0.10, 1.02 + hz)])]
    for sy in (-1, 1):
        ps += [hull('bone', [(0.95 + hx, sy * 0.14, 1.36 + hz), (1.05 + hx, sy * 0.14, 1.36 + hz), (0.95 + hx, sy * 0.14, 1.46 + hz), (1.05 + hx, sy * 0.14, 1.46 + hz),
                             (1.00 + hx, sy * 0.46, 1.47 + hz), (1.07 + hx, sy * 0.46, 1.51 + hz)]),
               hull('bone', [(1.00 + hx, sy * 0.44, 1.45 + hz), (1.08 + hx, sy * 0.44, 1.52 + hz), (1.20 + hx, sy * 0.56, 1.66 + hz), (1.16 + hx, sy * 0.55, 1.68 + hz)]),   # horns
               hull(m, [(0.96 + hx, sy * 0.18, 1.22 + hz), (1.04 + hx, sy * 0.18, 1.22 + hz), (0.96 + hx, sy * 0.18, 1.30 + hz), (1.04 + hx, sy * 0.18, 1.30 + hz),
                        (0.98 + hx, sy * 0.36, 1.18 + hz), (1.01 + hx, sy * 0.36, 1.24 + hz)]),                                                                             # ears
               blobp(BLACK, (1.14 + hx, sy * 0.17, 1.25 + hz), 0.035, seed=70 + sy)]                                                                                          # eyes
    tz = bz - 1.12   # the tail: from the rump down the hocks, a dark switch
    tail_end = 0.62 + tz if not lie else 0.06
    ps += [hull(m, [(-1.02, -0.04, 1.40 + tz), (-1.02, 0.04, 1.40 + tz), (-1.03, -0.04, 1.46 + tz), (-1.03, 0.04, 1.46 + tz), (-1.08, -0.04, tail_end), (-1.08, 0.04, tail_end)]),
           hull(BLACK, [(-1.11, -0.06, tail_end + 0.02), (-1.04, -0.06, tail_end + 0.02), (-1.11, 0.06, tail_end + 0.02), (-1.04, 0.06, tail_end + 0.02), (-1.08, 0.0, max(tail_end - 0.22, 0.0))])]
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    return [('hull', p[1], [(x + px * ca - py * sa, y + px * sa + py * ca, pz) for px, py, pz in p[2]], p[3]) for p in ps]

OX_PAIR_Y = 0.56
def ox_yoke_pair():
    """Two oxen side by side under one neck yoke: a heavy beam across both necks just before the withers, a bow
    under each neck, and an iron ring at its middle for the cart's pole."""
    ps = ox('stand', BROWN, 0, OX_PAIR_Y) + ox('stand', DUN, 0, -OX_PAIR_Y)
    YX, YZ = 0.80, 1.47
    ps.append(hull(TIMBER, [(YX + dx, y, YZ + dz) for dx in (-0.08, 0.08) for y in (-1.02, 1.02) for dz in (-0.07, 0.09)], 2))
    for sy in (-1, 1):
        for yy in (sy * OX_PAIR_Y - 0.24, sy * OX_PAIR_Y + 0.24):
            ps.append(hull(TIMBER, [(YX + dx, yy + dy, z) for dx in (-0.035, 0.035) for dy in (-0.035, 0.035) for z in (0.98, YZ)], 3))
        ps.append(hull(TIMBER, [(YX + dx, sy * OX_PAIR_Y + dy, z) for dx in (-0.035, 0.035) for dy in (-0.26, 0.26) for z in (0.94, 1.00)], 2))
        ps.append(lathe(TIMBER, [(YZ + 0.09, 0.05), (YZ + 0.16, 0.035)], 6, c=(YX, sy * 1.02 - sy * 0.03, 0), grain=0))   # knobbed ends
    ps += ring(IRON, [(-0.03, 0.12), (0.03, 0.12)], 0.035, 8, axis='y', c=(YX + 0.10, 0, YZ - 0.18), grain=0)          # the pole ring, hanging
    ps.append(hull(IRON, [(YX + 0.10 + dx, dy, z) for dx in (-0.03, 0.03) for dy in (-0.03, 0.03) for z in (YZ - 0.10, YZ - 0.02)]))
    return ps

# ---------------------------------------------------------------- rabbits on the machair (request rabbits_a)
# Wild rabbits, about 0.36 long crouched, head toward +X: a grey-brown hump, long ears, the white scut
# showing at the back (what reads at 34 px a unit). Poses: 'graze' (head down, ears laid back), 'alert'
# (crouched, head and ears up), 'up' (sat up on its haunches, forepaws off the grass, ears tall).
# The loop sits one grazer up and hops the alert one; the warren is a turfed machair hummock with
# sandy scars and burrow mouths all round, spoil fanned out on the grass below each.
SAND, TURF, HOLE = 'dirt.306', 'grass.302', 'ink.302'
MATS.update({'dirt.306': 'ground/sand_dry',      # the ground family's dry sea sand, reused: the warren's scars and spoil
             'grass.302': 'ground/verge_grass',  # the ground family's verge turf, reused: the warren hummock
             'ink.302': None})                   # flat ink, no glass glints: the dark of a burrow mouth
def rabbit(x, y, rot, pose='graze', m=BROWN):
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    def rear_ear(sv, base, tip, w=0.045):   # one long ear, a flat blade from base to tip, dark at the tip
        (bx, bz), (tx, tz) = base, tip
        mx, mz = bx + (tx - bx) * 0.78, bz + (tz - bz) * 0.78
        yb, yt = sv * 0.022, sv * 0.03
        return [hull(m, [(bx - w / 2, yb - 0.012, bz), (bx + w / 2, yb - 0.012, bz), (bx - w / 2, yb + 0.012, bz), (bx + w / 2, yb + 0.012, bz),
                         (mx - w / 2, yt - 0.01, mz), (mx + w / 2, yt - 0.01, mz), (mx - w / 2, yt + 0.01, mz), (mx + w / 2, yt + 0.01, mz)]),
                hull(BLACK, [(mx - w / 2, yt - 0.01, mz), (mx + w / 2, yt - 0.01, mz), (mx - w / 2, yt + 0.01, mz), (mx + w / 2, yt + 0.01, mz),
                             (tx - 0.012, yt - 0.008, tz), (tx + 0.012, yt - 0.008, tz), (tx, yt + 0.008, tz)])]
    if pose == 'up':
        parts = [lathe(m, [(0.0, 0.085), (0.06, 0.10), (0.16, 0.075), (0.23, 0.05)], 8, c=(-0.03, 0, 0), sy=0.85, lean=(0.12, 0)),   # body upright
                 blobp(m, (0.05, 0, 0.27), 0.06, sq=0.9, seed=81),                                                    # head
                 blobp(WHITE, (-0.12, 0, 0.04), 0.04, seed=82),                                                       # scut on the grass
                 hull(WHITE, [(0.02, -0.04, 0.10), (0.02, 0.04, 0.10), (0.05, -0.035, 0.20), (0.05, 0.035, 0.20), (0.07, 0, 0.15)])]   # pale chest
        parts += [hull(m, [(0.06, sv * 0.03, 0.12), (0.06, sv * 0.05, 0.12), (0.10, sv * 0.03, 0.14), (0.10, sv * 0.05, 0.10)]) for sv in (-1, 1)]   # forepaws held up
        parts += [hull(m, [(-0.06, sv * 0.05, 0.0), (0.10, sv * 0.05, 0.0), (-0.06, sv * 0.09, 0.0), (0.10, sv * 0.09, 0.0), (-0.06, sv * 0.05, 0.05), (-0.06, sv * 0.09, 0.05)]) for sv in (-1, 1)]   # hind feet
        for sv in (-1, 1): parts += rear_ear(sv, (0.03, 0.31), (-0.01, 0.46))
        eye = (0.095, 0.285)
    else:
        hz = 0.07 if pose == 'graze' else 0.17
        parts = [lathe(m, [(-0.17, 0.05), (-0.12, 0.10), (0.0, 0.10), (0.08, 0.07), (0.12, 0.04)], 8, axis='x', c=(0, 0, 0.10), sy=0.85, grain=1),   # the hump
                 blobp(m, (0.15, 0, hz), 0.06, sq=0.9, seed=83),                                                     # head
                 hull(m, [(0.04, -0.05, 0.06), (0.04, 0.05, 0.06), (0.04, -0.05, 0.15), (0.04, 0.05, 0.15), (0.14, -0.04, hz - 0.03), (0.14, 0.04, hz - 0.03), (0.14, -0.04, hz + 0.04), (0.14, 0.04, hz + 0.04)]),   # neck
                 blobp(WHITE, (-0.18, 0, 0.12), 0.05, seed=84)]                                                     # scut, cocked up
        parts += [hull(m, [(-0.16, sv * 0.05, 0.0), (0.0, sv * 0.05, 0.0), (-0.16, sv * 0.09, 0.0), (0.0, sv * 0.09, 0.0), (-0.12, sv * 0.06, 0.07), (-0.12, sv * 0.09, 0.07)]) for sv in (-1, 1)]   # hind feet
        parts += [aleg(m, 0.10, sv * 0.035, 0.0, 0.06, 0.03) for sv in (-1, 1)]                                     # forepaws
        for sv in (-1, 1):
            parts += rear_ear(sv, (0.12, hz + 0.04), (-0.02, hz + 0.07)) if pose == 'graze' else rear_ear(sv, (0.13, hz + 0.04), (0.08, hz + 0.19))
        eye = (0.195, hz + 0.015)
    parts += [blobp(BLACK, (eye[0], sv * 0.035, eye[1]), 0.012, seed=85) for sv in (-1, 1)]
    return [('hull', p[1], [(x + px * ca - py * sa, y + px * sa + py * ca, pz) for px, py, pz in p[2]], p[3]) for p in parts]

RABBITS = [(-0.50, -0.22, 20, 'graze'), (0.22, -0.30, 200, 'graze'), (0.52, 0.22, 110, 'up'), (-0.18, 0.30, -40, 'alert')]   # x, y, heading, pose: [0] sits up, [3] hops
def rabbits():
    return [p for x, y, r, pose in RABBITS for p in rabbit(x, y, r, pose)]

WARREN = (0.9, 0.62, 0.38)   # the hummock's half-length, half-depth and height
HOLES = [(-100, 0.10), (-35, 0.08), (40, 0.09), (150, 0.10), (215, 0.08)]   # (heading of the mouth, deg from +X; mouth radius)
def warren():
    rx, ry, h = WARREN
    j = rnd(91); pts = []
    for zz, k in ((0.0, 1.0), (0.35, 0.95), (0.65, 0.80), (0.88, 0.52), (1.0, 0.18)):
        for i in range(14):
            a = 2 * math.pi * (i + 0.5 * (zz in (0.35, 0.88))) / 14; f = k * (0.97 + 0.05 * j())
            pts.append((rx * f * math.cos(a), ry * f * math.sin(a), h * zz * (0.97 + 0.05 * j())))
    ps = [hull(TURF, pts)]
    def surf(a, fr):   # a point on the hummock's flank at fraction fr of the way out, and its outward normal
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        u, v = rx * fr * ca, ry * fr * sa
        z = h * math.sqrt(max(0.0, 1 - fr * fr))
        n = (u / rx ** 2, v / ry ** 2, z / h ** 2); L = math.sqrt(sum(c * c for c in n))
        return (u, v, z), tuple(c / L for c in n)
    def disc(mat, c, n, r, rz, lift, t, nseg=10):   # a flat ellipse on the slope: r across, rz up the slope, lifted off it
        up = (0, 0, 1); e1 = (n[1] * up[2] - n[2] * up[1], n[2] * up[0] - n[0] * up[2], n[0] * up[1] - n[1] * up[0])
        L = math.sqrt(sum(c_ * c_ for c_ in e1)) or 1; e1 = tuple(c_ / L for c_ in e1)
        e2 = (n[1] * e1[2] - n[2] * e1[1], n[2] * e1[0] - n[0] * e1[2], n[0] * e1[1] - n[1] * e1[0])
        out = []
        for d in (lift - t, lift):
            for i in range(nseg):
                q = 2 * math.pi * i / nseg; cu, cv = r * math.cos(q), rz * math.sin(q)
                out.append(tuple(c[k] + n[k] * d + e1[k] * cu + e2[k] * cv for k in range(3)))
        return hull(mat, out)
    for a, r in HOLES:   # each mouth: a dark D in a sandy scar that runs down the flank into the spoil fanned on the grass
        c, n = surf(a, 0.90)
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        jj = rnd(int(a + 400))
        sc = disc(SAND, c, n, r * 1.6, r * 1.3, 0.035, 0.08, 9)[2]
        bx, by = rx * ca, ry * sa
        for q in range(9):   # the spoil: a low rounded fan on the grass, widest at the foot of the bank
            t_ = math.pi * (q / 8 - 0.5); rr = (0.17 + 0.05 * jj()) * (1 - 0.35 * abs(math.sin(t_)))
            px, py = math.cos(t_) * rr * 0.75, math.sin(t_) * rr * 1.3
            sc.append((bx + ca * px - sa * py, by + sa * px + ca * py, 0.0))
        sc.append((bx + ca * 0.05, by + sa * 0.05, 0.06))
        ps.append(hull(SAND, sc))
        ps.append(disc(HOLE, c, n, r * 1.35, r * 0.95, 0.07, 0.03, 8))     # the burrow mouth, wider than tall
    for k, (tx, ty) in enumerate(((-0.35, 0.15), (0.25, -0.20), (0.55, 0.30), (-0.60, -0.30))):   # tussocks on the top, the grass longer where the rabbits don't crop
        c, n = surf(math.degrees(math.atan2(ty / ry, tx / rx)), math.hypot(tx / rx, ty / ry))
        jj = rnd(120 + k)
        ps.append(hull('grass', [(c[0] + 0.07 * math.cos(q), c[1] + 0.07 * math.sin(q), c[2] - 0.02) for q in (0, 2.1, 4.2)] +
                       [(c[0] + 0.03 * jj() - 0.015, c[1] + 0.03 * jj() - 0.015, c[2] + 0.10)]))
    return ps

# ---------------------------------------------------------------- quay props (the riverside quarter)
NET = BURLAP   # tarred net reads as coarse brown weave at this scale
def float_(x, y, z, m='red.001'):
    return blobp(m, (x, y, z), 0.06, sq=0.8, seed=int(abs(x * 97 + y * 31 + z * 13)) + 1)

def net_rack():
    """Two posts and a rail 2.0 long with a net hung over it to dry, sagging, floats along its hem."""
    ps = [(TIMBER, (x - 0.06, -0.06, 0.0), (x + 0.06, 0.06, 1.70), 'z') for x in (-1.0, 1.0)]
    ps += [(TIMBER, (-1.10, -0.05, 1.58), (1.10, 0.05, 1.68), 'x')]
    for sy in (-1, 1):   # the net hangs both sides of the rail
        pts = []
        for x in (-0.90, 0.90):
            pts += [(x, sy * 0.05, 1.62), (x, sy * 0.07, 1.62)]
        pts += [(-0.85, sy * 0.22, 0.55), (0.85, sy * 0.22, 0.60), (0.0, sy * 0.30, 0.42), (-0.85, sy * 0.26, 0.55), (0.85, sy * 0.26, 0.60), (0.0, sy * 0.34, 0.42)]
        ps.append(hull(NET, pts, 3))
        for x in (-0.6, -0.2, 0.2, 0.6): ps.append(float_(x, sy * 0.30, 0.50 - 0.05 * (x == 0.2)))
    return ps

def net_heap():
    j = rnd(41)
    pts = [(math.cos(a) * r, math.sin(a) * r * 0.8, z) for a, r, z in [(2 * math.pi * k / 10, 0.55 + 0.1 * j(), 0.0) for k in range(10)]] + \
          [(math.cos(a) * 0.35, math.sin(a) * 0.30, 0.30) for a in [2 * math.pi * k / 7 for k in range(7)]] + [(0.05, 0.0, 0.45)]
    ps = [hull(NET, pts, 1)]
    for k in range(6):
        a = 2 * math.pi * k / 6 + 0.3
        ps.append(float_(math.cos(a) * 0.45, math.sin(a) * 0.36, 0.14 + 0.08 * (k % 2), 'red.001' if k % 2 else 'gold'))
    return ps

# ---------------------------------------------------------------- herb drying rack (request herb_rack_a)
def herb_bunch(x, y, z, kind, seed, L=0.40):
    """One bunch of herbs tied by the stalks and hung head-down from a rail at (x, y, z): a cord loop over the rail,
    the cut stalks above a twine tie, then the leaves fanning out and down to a ragged foot. kind: 'leaf' (the herb
    drawing), 'sage' (flat grey-green), 'lavender' (green stalks, purple heads at the foot), 'tansy' (gold heads)."""
    j = rnd(seed)
    t = z - 0.10                                                                                 # the tie
    ps = [('wood.001', (x - 0.032, y - 0.032, t + 0.04), (x + 0.032, y + 0.032, z + 0.02), None),       # cord over the rail
          ('gold', (x - 0.045, y - 0.045, t - 0.04), (x + 0.045, y + 0.045, t), None)]               # twine round the stalks
    for k in range(3):                                                                           # cut stalk ends above the twine
        a = 2 * math.pi * (k + j()) / 3
        ps.append(('grass', (x + 0.04 * math.cos(a) - 0.032, y + 0.04 * math.sin(a) - 0.032, t), (x + 0.04 * math.cos(a) + 0.032, y + 0.04 * math.sin(a) + 0.032, t + 0.04 + 0.03 * j()), None))
    leaf = {'leaf': 'grass.401', 'sage': 'grass', 'lavender': 'grass', 'tansy': 'grass.401'}[kind]
    w = 0.085 + 0.02 * j(); b = t - 0.05 - L
    ring = lambda zz, r, n=7: [(x + r * (0.85 + 0.3 * j()) * math.cos(2 * math.pi * (i + 0.5 * j()) / n),
                                y + r * (0.85 + 0.3 * j()) * math.sin(2 * math.pi * (i + 0.5 * j()) / n), zz) for i in range(n)]
    if kind in ('lavender', 'tansy'):   # stalks, then the flower heads massed at the foot
        head = 'purple' if kind == 'lavender' else 'gold'
        m = b + 0.16
        ps.append(hull(leaf, ring(t - 0.05, 0.045) + ring(m, w * 0.75)))
        ps.append(hull(head, ring(m + 0.02, w * 0.80) + ring(m - 0.08, w) + ring(b, w * 0.55, 5)))
    else:                               # a full leafy bunch, widest two thirds down
        ps.append(hull(leaf, ring(t - 0.04, 0.045) + ring(t - 0.04 - L * 0.7, w * 1.1, 9) + ring(b, w * 0.7, 6)))
        for k in range(3):                                                                       # ragged leaf tips at the foot
            a = 2 * math.pi * (k + 0.5 * j()) / 3
            ps.append(hull(leaf, ring(b + 0.10, 0.045, 5) + [(x + w * 0.6 * math.cos(a), y + w * 0.6 * math.sin(a), b - 0.07 - 0.03 * j())], 0))
    return ps

def herb_rack():
    """A free-standing A-frame drying rack 1.6 x 0.6 x 1.6 (request herb_rack_a): two splayed trestle ends on foot
    timbers, a ridge rail at 1.5 and a lower rail down each side at 0.85, every rail hung with bunches of herbs."""
    A, TOP = 0.70, 1.56
    ps = []
    for sx in (-1, 1):
        x = sx * A
        ps.append((TIMBER, (x - 0.06, -0.30, 0.0), (x + 0.06, 0.30, 0.08), 'y'))                        # foot timber
        for sy in (-1, 1):
            ps.append(rod(TIMBER, (sy * 0.25, 0.04), (sy * 0.02, TOP), 0.08, (x - 0.04, x + 0.04), plane='y'))   # legs
        ps.append((TIMBER, (x - 0.035, -0.15, 0.80), (x + 0.035, 0.15, 0.87), 'y'))                      # the cross tie
    ps.append((TIMBER, (-0.80, -0.045, TOP - 0.10), (0.80, 0.045, TOP - 0.01), 'x'))                     # ridge rail
    LR = 0.86
    for sy in (-1, 1):
        ps.append((TIMBER, (-0.80, sy * 0.155 - 0.035, LR - 0.07), (0.80, sy * 0.155 + 0.035, LR), 'x'))   # side rails
    kinds = ['leaf', 'lavender', 'sage', 'tansy', 'leaf', 'lavender', 'sage']
    for i, x in enumerate([-0.54 + 0.18 * k for k in range(7)]):                                         # under the ridge
        ps += herb_bunch(x, 0.0, TOP - 0.10, kinds[i], 200 + i, 0.42 + 0.06 * (i % 2))
    for sy in (-1, 1):                                                                                  # along each side
        for i, x in enumerate((-0.48, -0.16, 0.16, 0.48)):
            ps += herb_bunch(x + 0.06 * sy, sy * 0.155, LR - 0.07, kinds[(i * 2 + (sy > 0) + 1) % 7], 220 + i + 10 * (sy > 0), 0.34)
    return ps

# ---------------------------------------------------------------- fish drying rack (request drying_rack_a)
# A beach flake for split fish on the Strand: three crossed-pole trestles carry a ridge pole, the split fish hung
# in pairs over it by the tails; a lower rail down each side carries the backbones cut out of them, and a basket
# of heads stands at the foot. Long axis X; the same from front and back.
FLESH, SKIN = 'bone.003', 'steel'   # the opened fish's pale cream face; its dark skin round the edge and behind

def split_fish(x, y, z, sy, L=0.46, seed=1):
    """A fish split open and hung tail-up on a short cord from a rail at (x, y, z), its flesh facing outward (sy):
    a forked tail under the tie, then a slim cream body on a slightly bigger dark skin, widest low down and
    rounding off to the cut head end, hanging a little away from the rail as it goes down."""
    j = rnd(seed)
    w = 0.068 + 0.016 * j()
    lean = 0.05 + 0.03 * j()
    T0 = z - 0.07                                             # the tail's tie
    Y = lambda zz, t: y + sy * (lean * (z - zz) / L + t)
    prof = [(0.07, 0.020), (0.13, w * 0.55), (0.26, w * 0.95), (0.34, w), (L - 0.05, w * 0.75), (L, w * 0.30)]
    def plate(m, k, t0, t1, e=0.0):
        return hull(m, [(x + sx * (hw * k + e), Y(T0 - d, t), T0 - d - (e if d == L else 0.0)) for d, hw in prof for sx in (-1, 1) for t in (t0, t1)], 0)
    ps = [plate(SKIN, 1.0, 0.0, 0.020, 0.018), plate(FLESH, 1.0, 0.020, 0.030)]
    for sx in (-1, 1):                                        # the forked tail, spread under the tie
        ps.append(hull(SKIN, [(x + sx * 0.012, Y(T0, t), T0) for t in (0.0, 0.02)] + [(x + sx * 0.012, Y(T0 - 0.08, t), T0 - 0.08) for t in (0.0, 0.02)] +
                             [(x + sx * 0.085, Y(T0 + 0.01, t), T0 + 0.01) for t in (0.0, 0.02)], 0))
    ps.append(stick('wood.001', (x, y, z + 0.03), (x, Y(T0, 0.01), T0), 0.035))   # cord from the rail
    ps.append(('wood.001', (x - 0.035, y - 0.035, z - 0.01), (x + 0.035, y + 0.035, z + 0.08), None))
    return ps

def backbone(x, y, z, L=0.36, seed=1):
    """A fish's backbone with its ribs, hung tail-up from a rail: a pale spine, a few short rib pairs, a head."""
    j = rnd(seed)
    ps = [('bone', (x - 0.032, y - 0.02, z - L), (x + 0.032, y + 0.02, z), 'z')]
    for k in range(3):
        zz = z - 0.12 - 0.07 * k
        for sx in (-1, 1): ps.append(stick('bone', (x, y, zz), (x + sx * (0.09 - 0.015 * k), y, zz - 0.06), 0.032, 0.02))
    ps.append(hull(SKIN, [(x + sx * 0.04, y + t, z - L + 0.02) for sx in (-1, 1) for t in (-0.03, 0.03)] +
                         [(x + sx * 0.055, y + t, z - L - 0.06) for sx in (-1, 1) for t in (-0.035, 0.035)] + [(x, y, z - L - 0.13 - 0.02 * j())], 0))   # the head
    ps.append(('wood.001', (x - 0.03, y - 0.035, z - 0.01), (x + 0.03, y + 0.035, z + 0.08), None))
    return ps

def drying_rack():
    """A fish drying rack 2.2 x 0.6 x 1.6 (request drying_rack_a)."""
    TOP = 1.46
    ps = []
    for i, x in enumerate((-0.98, 0.0, 0.98)):     # crossed-pole trestles, crossing at the top, a lashing at the cross
        dx = (0.03, -0.02, 0.02)[i]
        for sy in (-1, 1):
            ps.append(stick(TIMBER, (x + dx * sy, sy * 0.29, 0.0), (x - dx * sy, -sy * 0.05, TOP + 0.16), 0.075))
        ps.append(('wood.001', (x - 0.06, -0.06, TOP - 0.10), (x + 0.06, 0.06, TOP - 0.02), None))
    ps.append(stick(TIMBER, (-1.10, 0.0, TOP + 0.03), (0.05, 0.01, TOP + 0.04), 0.09))   # the ridge pole, two lengths
    ps.append(stick(TIMBER, (-0.05, 0.01, TOP + 0.05), (1.10, -0.01, TOP + 0.02), 0.085))
    LR = 0.78
    for sy in (-1, 1):                                                                   # a lower rail down each side
        yy = sy * (0.29 * (1 - LR / (TOP + 0.04)) + 0.045)
        ps.append(stick(TIMBER, (-1.08, yy, LR), (1.08, yy, LR + 0.02), 0.065))
    for sy in (-1, 1):                                                                   # split fish over the ridge
        for i, x in enumerate((-0.80, -0.58, -0.36, -0.17, 0.19, 0.38, 0.60, 0.80)):
            xx = x + 0.04 * sy
            if i in ((2, 5) if sy < 0 else (1, 6)): continue                             # gaps, so they read as fish
            ps += split_fish(xx, sy * 0.05, TOP + 0.01, sy, 0.44 + 0.05 * ((i + (sy > 0)) % 2), 300 + i + 20 * (sy > 0))
    for sy in (-1, 1):                                                                   # backbones on the lower rails
        yy = sy * (0.29 * (1 - LR / (TOP + 0.04)) + 0.045)
        for i, x in enumerate((-0.76, -0.48, -0.20, 0.84) if sy < 0 else (-0.64, -0.34, 0.80)):
            ps += backbone(x, yy, LR - 0.02, 0.32 + 0.04 * (i % 2), 340 + i + 10 * (sy > 0))
    ps += shift(basket(), 0.49, 0.0, 0.0)                                             # heads in a basket at the foot
    for k in range(5):
        a = 2 * math.pi * k / 5
        ps.append(blobp(SKIN, (0.49 + 0.12 * math.cos(a), 0.12 * math.sin(a), 0.25 + 0.02 * (k % 2)), 0.06, 0.8, 8, 360 + k))
    return ps

# ---------------------------------------------------------------- tannery yard (request hide_frame_a)
MATS['dirt.303'] = 'props/liquor'
HIDE_RAW, HIDE_TAN, LIQUOR = 'skin.301', 'dirt.302', 'dirt.303'   # hide_pink (fresh, scraped), fur_brown (tanned), dark tan liquor

def slabxz(mat, pts, t=0.04, y=0.0):
    """A flat convex plate in the XZ plane, t thick about y: one panel of a stretched hide."""
    return hull(mat, [(x, y + dy, z) for x, z in pts for dy in (-t / 2, t / 2)], 0)

def hide(mat, cx, cz, k=1.0, y=0.0):
    """A whole hide pegged out flat: the body, four legs pulled to the corners, the neck at the top, the tail
    at the bottom, all one convex panel each so the outline is a hide's, not a cloth's. About 1.5 x 1.3 at k 1."""
    P_ = lambda pts: slabxz(mat, [(cx + x * k, cz + z * k) for x, z in pts], y=y)
    ps = [P_([(-0.44, -0.50), (0.44, -0.50), (0.56, -0.26), (0.58, 0.22), (0.44, 0.52), (-0.44, 0.52), (-0.58, 0.22), (-0.56, -0.26)])]
    for sx in (-1, 1):
        ps += [P_([(sx * 0.40, 0.30), (sx * 0.56, 0.20), (sx * 0.74, 0.60), (sx * 0.66, 0.64)]),       # forelegs, up and out
               P_([(sx * 0.42, -0.30), (sx * 0.56, -0.18), (sx * 0.74, -0.58), (sx * 0.64, -0.62)])]   # hind legs, down and out
    ps += [P_([(-0.16, 0.46), (0.16, 0.46), (0.10, 0.64), (-0.10, 0.64)]),     # the neck
           P_([(-0.05, -0.46), (0.05, -0.46), (0.02, -0.66), (-0.02, -0.66)])]  # the tail
    return ps

def hide_frame(kind):
    """A square frame of poles, 1.8 wide and 2.0 tall, with a hide laced into it by cords to all four sides.
    'stand': on two splayed feet, free-standing in a yard, a fresh scraped hide. 'lean': no feet, leaning back
    against a wall (its back toward -Y here, glTF +Z), a darker tanned hide."""
    W, T, R = 0.85, 0.10, 'wood.001'
    ps = [(TIMBER, (sx * W - T / 2, -T / 2, 0.0), (sx * W + T / 2, T / 2, 2.0), 'z') for sx in (-1, 1)]          # the posts
    ps += [(TIMBER, (-0.95, -0.045, 1.84), (0.95, 0.045, 1.94), 'x'), (TIMBER, (-0.95, -0.045, 0.24), (0.95, 0.045, 0.34), 'x')]  # top and bottom poles
    ps += [(IRON, (sx * W - 0.06, -0.06, z - 0.03), (sx * W + 0.06, 0.06, z + 0.03), None) for sx in (-1, 1) for z in (1.89, 0.29)]  # lashings
    mat = HIDE_RAW if kind == 'stand' else HIDE_TAN
    cz = 1.09
    ps += hide(mat, 0.0, cz, 0.98)
    # lacing: cords from the hide's edge to the frame, 3 per side and one to each leg tip
    ends = [(x, cz + 0.51, x, 1.84) for x in (-0.30, 0.0, 0.30)] + [(x, cz - 0.49, x, 0.34) for x in (-0.30, 0.30)] + \
           [(sx * 0.57, cz + z, sx * (W - T / 2), cz + z) for sx in (-1, 1) for z in (-0.05, 0.25)] + \
           [(sx * 0.70, cz + 0.60, sx * (W - T / 2), 1.80) for sx in (-1, 1)] + [(sx * 0.70, cz - 0.58, sx * (W - T / 2), 0.38) for sx in (-1, 1)]
    for x0, z0, x1, z1 in ends: ps.append(stick(R, (x0, 0.0, z0), (x1, 0.0, z1), 0.035))
    if kind == 'stand':
        for sx in (-1, 1):   # a foot timber across each post, braced up to it
            ps.append((TIMBER, (sx * W - 0.06, -0.24, 0.0), (sx * W + 0.06, 0.24, 0.10), 'y'))
            for sy in (-1, 1): ps.append(stick(TIMBER, (sx * W, sy * 0.20, 0.08), (sx * W, sy * 0.03, 0.55), 0.06))
        return ps
    return lean_parts(ps, 0.0, -0.26, 0.0)    # top 0.52 back: the frame's head rests on the wall

def tanning_vat():
    """The tannery's sunken round vat, 1.6 across: a stone kerb standing 0.30 out of the yard, a coping of dressed
    stone, dark liquor just under the lip, a hide trailing over the rim and a pole for working the skins."""
    ps = ring(STONE, [(0.0, 0.80), (0.24, 0.78)], 0.14, 10) + ring(STONE, [(0.24, 0.81), (0.30, 0.81)], 0.18, 10, grain=0)
    ps.append(lathe(LIQUOR, [(0.18, 0.64), (0.22, 0.64)], 10, grain=0))
    ps += [slabxz(HIDE_TAN, [(-0.30, 0.31), (0.30, 0.31), (0.24, 0.36), (-0.26, 0.36)], t=0.16, y=-0.70),     # a hide over the rim, into the liquor
           hull(HIDE_TAN, [(-0.26, -0.83, 0.33), (0.26, -0.83, 0.33), (-0.22, -0.84, 0.04), (0.20, -0.84, 0.06),
                           (-0.26, -0.76, 0.33), (0.26, -0.76, 0.33), (-0.22, -0.77, 0.04), (0.20, -0.77, 0.06)])]
    ps.append(stick(TIMBER, (0.20, 0.10, 0.22), (0.95, 0.55, 1.05), 0.06))   # the stirring pole, leaning out over the rim
    return ps

def quay_crane():
    """A timber hoist: a post on a stone footing, a raking jib out over the water (+Y here, glTF -Z),
    braced, with a block, rope and hook."""
    ps = [(STONE, (-0.40, -0.40, 0.0), (0.40, 0.40, 0.30), None), (TIMBER, (-0.12, -0.12, 0.30), (0.12, 0.12, 3.00), 'z'),
          rod(TIMBER, (0.0, 2.70), (1.70, 2.95), 0.14, (-0.07, 0.07), plane='y'),        # jib
          rod(TIMBER, (0.10, 1.70), (1.10, 2.78), 0.10, (-0.05, 0.05), plane='y'),        # brace
          (IRON, (-0.06, 1.62, 2.72), (0.06, 1.74, 2.90), None),                          # block
          (TIMBER, (-0.015, 1.665, 1.30), (0.015, 1.695, 2.72), 'z'),                      # rope
          (IRON, (-0.05, 1.63, 1.18), (0.05, 1.73, 1.30), None),                          # hook
          rod(TIMBER, (-0.12, 0.90), (-0.60, 0.90), 0.06, (-0.03, 0.03), plane='y'),       # a winch handle
          lathe(TIMBER, [(-0.28, 0.12), (0.28, 0.12)], 8, axis='x', c=(0, -0.30, 1.00), grain=1)]   # winch drum
    ps += shift(crate(0.21, 0.21, 0.42), 0.0, 1.70, 0.0)                                   # a crate under the hook
    return ps

def rope_coil():
    ps = []
    for z, r in ((0.0, 0.32), (0.07, 0.30), (0.14, 0.27)):
        ps += ring(NET, [(z, r), (z + 0.07, r)], 0.09, 12, grain=0)
    return ps

def creels():
    """Two wicker eel or lobster pots, half-barrels on their sides, one stacked on a crate."""
    def pot_(x, y, z, rot):
        ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        out = []
        for p in [hull(WICKER, [(u, r * math.cos(a), z + r * math.sin(a)) for u in (-0.32, 0.32) for r, a in [(0.22, math.pi * k / 6) for k in range(7)]], 1),
                  (WICKER, (-0.32, -0.23, z), (0.32, 0.23, z + 0.04), 'x')]:
            if p[0] == 'hull': out.append(('hull', p[1], [(x + px * ca - py * sa, y + px * sa + py * ca, pz) for px, py, pz in p[2]], p[3]))
            else: out.append(hull(p[0], [(x + px * ca - py * sa, y + px * sa + py * ca, pz) for px in (p[1][0], p[2][0]) for py in (p[1][1], p[2][1]) for pz in (p[1][2], p[2][2])], 1))
        out.append(('hull', 'ink', [(x + (0.33) * ca - v * 0.1 * sa, y + 0.33 * sa + v * 0.1 * ca, z + 0.04 + w * 0.12) for v in (-1, 1) for w in (0, 1)] + [(x + 0.30 * ca, y + 0.30 * sa, z + 0.10)], 0))
        return out
    return pot_(0.0, 0.0, 0.0, 0) + shift(crate(0.24, 0.24, 0.30), 0.75, 0.10, 0) + pot_(0.75, 0.10, 0.295, 20)

def oars():
    """A pair of oars leaning back against a wall (behind, -Y here: +Z in glTF)."""
    ps = []
    for x in (-0.18, 0.18):
        ps += [rod(TIMBER, (0.35, 0.0), (-0.20, 2.60), 0.06, (x - 0.03, x + 0.03), plane='y'),
               hull(STAVE, [(x + dx, y, z) for dx in (-0.09, 0.09) for y, z in ((0.40, 0.05), (0.30, 0.65), (0.33, 0.05), (0.24, 0.65))])]
    return ps

# ---------------------------------------------------------------- the keepers' landing (request boathook_rack_a)
def boathook_rack():
    """The keepers' landing gear by the quay steps, 1.4 x 0.5 x 2.4: two posts on a rough granite sill carry a top rail;
    three long boathooks stand in a foot board in front of it, leaning back on the rail, iron hook-and-spike heads above
    it all. A coiled line hangs from a peg on the rail with its end and an iron ring dangling; an iron arm out from
    the left post holds a lit lantern on its hook. Front +Y (glTF -Z)."""
    ps = [hull(ASHLAR, [(-0.70, -0.22, 0.0), (0.69, -0.23, 0.0), (0.70, 0.22, 0.0), (-0.68, 0.23, 0.0),
                        (-0.66, -0.18, 0.15), (0.65, -0.19, 0.14), (0.66, 0.18, 0.16), (-0.65, 0.19, 0.15)], 0)]
    for x in (-0.58, 0.58):
        ps += [(TIMBER, (x - 0.06, -0.06, 0.14), (x + 0.06, 0.06, 2.02), 'z'), (TIMBER, (x - 0.075, -0.075, 2.02), (x + 0.075, 0.075, 2.07), None)]
        ps.append(stick(TIMBER, (x - 0.30 * (1 if x > 0 else -1), 0.0, 1.70), (x - 0.04 * (1 if x > 0 else -1), 0.0, 1.45), 0.06))   # knee brace under the rail
    ps += [(TIMBER, (-0.66, -0.05, 1.70), (0.66, 0.05, 1.82), 'x'),                                  # the top rail
           (TIMBER, (-0.50, 0.10, 0.15), (0.12, 0.24, 0.24), 'x')]                                   # the foot board the butts stand in
    for x, tx, s in ((-0.40, -0.47, 1), (-0.18, -0.13, -1), (0.04, 0.00, 1)):   # the boathooks, leaning back on the rail, heads splayed a little
        top = (tx, 0.02, 2.22); d = (top[0] - x) / 2.02
        ps += [stick(STAVE, (x, 0.17, 0.20), top, 0.065),
               lathe(IRON, [(2.14, 0.045), (2.28, 0.038)], 6, c=(x + d * 1.94, 0.025, 0), grain=0),   # the ferrule
               stick(IRON, (tx, 0.02, 2.26), (tx + d * 0.2, 0.02, 2.44), 0.05),                        # the spike
               stick(IRON, (tx, 0.02, 2.28), (tx + 0.14 * s, 0.02, 2.36), 0.05),                       # the hook, out and down
               stick(IRON, (tx + 0.14 * s, 0.02, 2.36), (tx + 0.17 * s, 0.02, 2.22), 0.05)]
    # the coiled line, hung from a peg on the rail; its end hangs down to an iron mooring ring
    cx, cz, r = 0.34, 1.50, 0.19
    ps += [(TIMBER, (cx - 0.03, 0.04, 1.72), (cx + 0.03, 0.16, 1.78), 'y')]
    ps += ring(BURLAP, [(0.07, r), (0.17, r)], 0.07, 10, axis='y', c=(cx, 0, cz), grain=0)
    ps += [stick(BURLAP, (cx + 0.08, 0.15, cz - r + 0.03), (cx + 0.10, 0.17, 0.98), 0.05)]
    ps += ring(IRON, [(0.14, 0.09), (0.19, 0.09)], 0.04, 10, axis='y', c=(cx + 0.10, 0, 0.88), grain=0)
    # the lantern hook: an iron arm out forward from the left post's head, a lantern hung on it
    lx, ly = -0.58, 0.24
    ps += [(IRON, (lx - 0.025, 0.06, 1.94), (lx + 0.025, ly + 0.03, 1.99), None), stick(IRON, (lx, 0.06, 1.80), (lx, 0.16, 1.95), 0.04),   # arm and its stay
           (IRON, (lx - 0.02, ly - 0.02, 1.86), (lx + 0.02, ly + 0.02, 1.94), None)]
    ps += lantern_head(lx, ly, 1.86, hang=True)
    return ps

# ---------------------------------------------------------------- the keepers' fuel (request peat_stack_a)
MATS['dirt.305'] = 'props/peat'   # cut peat: dark fibrous turves
PEAT = 'dirt.305'
DRY = 'dirt.302'   # the fur_brown drawing, reused: turves dried paler on the face

def turf(c, u, w, n, L, t, d, mat=PEAT):
    """One cut turf, a brick L long along u, t thick along w and d deep along n (unit vectors), centred at c."""
    return hull(mat, [tuple(c[i] + a * u[i] * L / 2 + b * w[i] * t / 2 + e * n[i] * d / 2 for i in range(3))
                      for a in (-1, 1) for b in (-1, 1) for e in (-1, 1)], 0)

def peat_stack():
    """The keepers' peat stack by the house, 2.0 x 1.2 x 1.1, long along X: three courses of turves set on edge in
    herringbone on both long sides (leaning 45 degrees, the lean turning each course), each course stepped in a little;
    the ends built of flat turves in a brick bond; a ridged cap of turves laid down the slope. A dark core shows in the
    gaps between turves. Three loose turves drying on end at the front foot. Front +Y (glTF -Z)."""
    j = rnd(149); ps = []
    ps.append(hull(TAR, [(sx * 0.86, sy * 0.44, 0.0) for sx in (-1, 1) for sy in (-1, 1)] +
                        [(sx * 0.76, sy * 0.36, 0.75) for sx in (-1, 1) for sy in (-1, 1)] +
                        [(sx * 0.66, sy * 0.06, 1.02) for sx in (-1, 1) for sy in (-1, 1)], 0))   # the core
    L, T, D, A = 0.26, 0.09, 0.16, math.radians(45)
    CH = 0.25   # course height
    for k in range(3):
        lean = 1 if k % 2 == 0 else -1
        u = (math.cos(A) * lean, 0.0, math.sin(A)); w = (-math.sin(A) * lean, 0.0, math.cos(A))
        zc = k * CH + CH / 2
        xe = 0.98 - 0.15 * zc / 0.9 - 0.16 - 0.10   # the course's turves run up to the ends' flat turves
        nx = round(2 * xe / ((T + 0.05) / math.sin(A))) + 1
        pitch = 2 * xe / (nx - 1)
        x0 = -xe
        for sy in (-1, 1):
            yf = sy * (0.60 - 0.06 * k)
            cs = []
            for i in range(nx):
                x = x0 + i * pitch + (j() - 0.5) * 0.02
                c = (x, yf - sy * D / 2, zc + (j() - 0.5) * 0.02); cs.append(c)
                ps.append(turf((c[0], c[1] - sy * 0.01 * j(), c[2]), u, w, (0, 1, 0), L * (0.95 + 0.08 * j()), T, D, DRY if j() < 0.3 else PEAT))
            # the cut half-turves filling the course's ends against the flat end turves, flush with the face
            xo = 0.98 - 0.15 * zc / 0.9 - 0.16
            for c, side in ((cs[0], -1), (cs[-1], 1)):
                corners = [(c[0] + a * u[0] * L / 2 + b * w[0] * T / 2, c[2] + a * u[2] * L / 2 + b * w[2] * T / 2) for a in (-1, 1) for b in (-1, 1)]
                corners.sort(key=lambda q: q[1])
                bot, top = corners[0], corners[-1]
                mid = max(corners[1:3], key=lambda q: side * q[0])
                zb, zt = zc - CH / 2 + 0.01, zc + CH / 2 - 0.01
                chain = [(bot[0], zb), bot, mid, top, (top[0], zt)]
                for (ax, az), (bx, bz) in zip(chain, chain[1:]):
                    if abs(bz - az) < 0.01: continue
                    q = [(ax, az), (bx, bz), (side * xo, bz), (side * xo, az)]
                    if side * (ax - side * xo) > -0.01 and side * (bx - side * xo) > -0.01: continue
                    ps.append(hull(PEAT, [(qx, yf + dd, qz) for qx, qz in q for dd in (0.0, -sy * D)], 0))
    # the ends: flat turves along Y, three to a row, rows 0.11 high with a lit gap, offset each row (brick bond)
    rows = 10
    for r in range(rows):
        z = 0.02 + r * 0.112 + 0.05
        xe = 0.98 - 0.15 * min(z, 0.9) / 0.9
        half = 0.60 - 0.06 * min(2, int(z / CH)) if z < 0.74 else 0.44 - (z - 0.74) / 0.36 * 0.36
        off = 0.0 if r % 2 == 0 else 0.5
        n = 3
        pitch = 2 * half / n
        for sx in (-1, 1):
            for i in range(-1, n + 1):
                ya = -half + (i + off) * pitch + 0.02; yb = ya + pitch - 0.04
                ya, yb = max(ya, -half), min(yb, half)
                if yb - ya < 0.10: continue
                ps.append(turf((sx * (xe - 0.09), (ya + yb) / 2, z), (0, 1, 0), (0, 0, 1), (1, 0, 0), yb - ya, 0.095, 0.18, DRY if j() < 0.25 else PEAT))
    # the cap: turves laid flat down each slope like shingles, two staggered rows a side
    for sy in (-1, 1):
        for row, (ya, za, yb, zb_) in enumerate(((0.48, 0.74, 0.27, 0.89), (0.29, 0.87, 0.05, 1.03))):
            dy, dz = (yb - ya) * sy, zb_ - za; ln = math.hypot(dy, dz)
            uu = (0.0, dy / ln, dz / ln); nrm = (0.0, sy * dz / ln, (ya - yb) / ln)
            n = 5 if row == 0 else 4
            for i in range(n):
                x = (-0.68 + i * 0.34 if row == 0 else -0.51 + i * 0.34) + (j() - 0.5) * 0.03
                c = (x, sy * (ya + yb) / 2, (za + zb_) / 2 + 0.03)
                ps.append(turf(c, uu, (1, 0, 0), nrm, ln + 0.08, 0.31, 0.08))
    for x in (-0.48, 0.0, 0.48): ps.append(turf((x + (j() - 0.5) * 0.03, 0.0, 1.07), (1, 0, 0), (0, 1, 0), (0, 0, 1), 0.44, 0.22, 0.08))   # the ridge turves
    # loose turves drying at the front foot: two leaning together on end, one lying
    for x, s in ((0.38, 1), (0.50, -1)):
        a = math.radians(70)
        u = (math.cos(a) * s, 0.0, math.sin(a)); w = (-math.sin(a) * s, 0.0, math.cos(a))
        ps.append(turf((x, 0.82, 0.17), u, w, (0, 1, 0), 0.34, 0.10, 0.15))
    ps.append(turf((-0.45, 0.84, 0.055), (math.cos(0.3), math.sin(0.3), 0), (0, 0, 1), (-math.sin(0.3), math.cos(0.3), 0), 0.34, 0.10, 0.15))
    return ps

# ---------------------------------------------------------------- harbour boat (request boat_fishing_a)
# Hull stations along X, stern (-X) to stem (+X): (x, half-beam, sheer, keel). It floats like
# dock_boat_row_a: the water surface is at -0.30, the keel about -0.47 under it.
FB_ST = [(-2.55, 0.58, 0.52, -0.38), (-2.10, 0.80, 0.44, -0.44), (-1.10, 0.93, 0.37, -0.47), (0.0, 0.95, 0.35, -0.47),
         (1.00, 0.88, 0.38, -0.47), (1.80, 0.66, 0.48, -0.44), (2.35, 0.34, 0.62, -0.38), (2.72, 0.03, 0.78, -0.26)]
def fishing_boat():
    """A decked fishing boat 5.5 long: a full hull, painted bulwarks with a capping rail, a deck,
    a stub mast with its sail furled on the boom, a heap of net with floats aft, a hatch and a
    fish box, the rudder and tiller at the stern."""
    ps = []
    def sec(x, b, s, k, top):   # one cross-section of the hull up to height top
        return [(x, sy * yy, z) for sy in (-1, 1) for yy, z in ((b, top), (b * 0.97, 0.02), (b * 0.78, -0.24), (b * 0.32, k + 0.03))] + [(x, 0.0, k)]
    BW = 0.07                    # bulwark thickness
    deck = lambda s: s - 0.24    # the deck stands 0.24 under the sheer
    for (x0, b0, s0, k0), (x1, b1, s1, k1) in zip(FB_ST, FB_ST[1:]):
        ps.append(hull(STAVE, sec(x0, b0, s0, k0, deck(s0)) + sec(x1, b1, s1, k1, deck(s1)), 1))
        # deck planking, inside the bulwarks
        ps.append(hull(TIMBER, [(x, sy * max(b - BW, 0.0), deck(s) + dz) for x, b, s in ((x0, b0, s0), (x1, b1, s1)) for sy in (-1, 1) for dz in (-0.01, 0.02)], 1))
        for sy in (-1, 1):       # bulwark, painted, and its capping rail
            pts = [(x, sy * yy, z) for x, b, s in ((x0, b0, s0), (x1, b1, s1)) for yy in (b, max(b - BW, 0.0)) for z in (deck(s) - 0.02, s)]
            ps.append(hull(STAVE, pts, 1))
            # a painted top strake on the outside only
            ps.append(hull('blue', [(x, sy * yy, z) for x, b, s in ((x0, b0, s0), (x1, b1, s1)) for yy in (b, b + 0.02) for z in (s - 0.16, s - 0.02)], 1))
            ps.append(hull(TIMBER, [(x, sy * yy, z) for x, b, s in ((x0, b0, s0), (x1, b1, s1)) for yy in (b + 0.02, max(b - BW - 0.02, 0.0)) for z in (s, s + 0.05)], 1))
            # a rubbing strake along the side, a hand below the sheer
            if x0 > -2.5 and x1 < 2.5:
                ps.append(hull(TIMBER, [(x, sy * yy, z) for x, b, s in ((x0, b0, s0), (x1, b1, s1)) for yy in (b * 0.99, b * 0.99 + 0.04) for z in (s - 0.30, s - 0.22)], 1))
    ps.append(hull(STAVE, [(2.66, sy * 0.05, z) for sy in (-1, 1) for z in (-0.20, 0.92)] + [(2.80, sy * 0.04, z) for sy in (-1, 1) for z in (-0.10, 0.92)], 3))   # stem post
    ps.append(hull(TIMBER, [(-2.62, sy * 0.58, z) for sy in (-1, 1) for z in (-0.36, 0.58)] + [(-2.53, sy * 0.58, z) for sy in (-1, 1) for z in (-0.36, 0.58)], 2))  # transom
    # rudder hung on the transom, tiller over the stern
    ps.append(hull(TIMBER, [(x, sy * 0.04, z) for sy in (-1, 1) for x, z in ((-2.64, -0.40), (-2.64, 0.66), (-2.90, -0.30), (-2.90, 0.30), (-2.70, 0.66))], 3))
    ps.append(rod(TIMBER, (-2.70, 0.66), (-1.95, 0.72), 0.07, (-0.035, 0.035)))
    # stub mast forward, with a cap; the boom aft with the sail furled on it, and the gaff lowered on top
    MX = 0.95
    ps.append(lathe(TIMBER, [(deck(0.38), 0.085), (3.48, 0.06)], 8, c=(MX, 0, 0), grain=3))
    ps.append(lathe(TIMBER, [(3.42, 0.09), (3.52, 0.09)], 8, c=(MX, 0, 0), grain=0))
    ps.append(lathe(TIMBER, [(deck(0.38), 0.15), (deck(0.38) + 0.14, 0.12)], 8, c=(MX, 0, 0), grain=0))   # mast partner
    BZ0, BZ1, BX1 = 1.15, 1.05, -2.30
    ps.append(rod(TIMBER, (MX - 0.05, BZ0), (BX1, BZ1), 0.08, (-0.04, 0.04)))
    SAIL = 'red'   # a tanned (barked) sail, a dull red-brown
    bz = lambda x: BZ0 + (BZ1 - BZ0) * (MX - x) / (MX - BX1)
    furl = [(MX - 0.12, 0.10), (MX - 0.60, 0.17), (-0.80, 0.19), (-1.60, 0.15), (-2.05, 0.09)]   # (x, radius) along the boom
    for (xa, ra), (xb, rb_) in zip(furl, furl[1:]):
        pts = []
        for x, r in ((xa, ra), (xb, rb_)):
            for k in range(8):
                a = 2 * math.pi * (k + 0.5) / 8
                pts.append((x, r * math.cos(a), bz(x) + 0.06 + r * 0.9 * math.sin(a)))
        ps.append(hull(SAIL, pts, 1))
    for x in (MX - 0.45, -0.25, -1.20, -1.85):   # sail ties
        r = max(rr for xx, rr in furl if xx >= x) + 0.015
        ps.append(hull('wood.001', [(x + dx, r * math.cos(a), bz(x) + 0.06 + r * 0.9 * math.sin(a)) for dx in (-0.035, 0.035) for a in [2 * math.pi * (k + 0.5) / 8 for k in range(8)]], 0))
    ps.append(rod(TIMBER, (MX - 0.08, bz(MX) + 0.28), (-1.90, bz(-1.90) + 0.26), 0.07, (-0.035, 0.035)))   # gaff
    # forestay from the masthead to the stem head
    ps.append(stick('wood.001', (MX + 0.05, 0.0, 3.40), (2.74, 0.0, 0.90), 0.05))
    # deck gear: a hatch amidships, the net heaped aft with floats, a fish box by the tiller
    dk = deck(0.35)
    ps.append((TIMBER, (-0.55, -0.40, dk), (0.20, 0.40, dk + 0.14), 'x'))
    ps.append(('wood.001', (-0.48, -0.33, dk + 0.14), (0.13, 0.33, dk + 0.17), 'y'))
    j = rnd(77)
    nx, ny, nz = -1.35, 0.12, deck(0.40)
    pts = [(nx + math.cos(a) * r, ny + math.sin(a) * r * 0.75, nz) for a, r in [(2 * math.pi * k / 10, 0.52 + 0.08 * j()) for k in range(10)]] + \
          [(nx + math.cos(a) * 0.30, ny + math.sin(a) * 0.24, nz + 0.30) for a in [2 * math.pi * k / 7 for k in range(7)]] + [(nx + 0.05, ny, nz + 0.42)]
    ps.append(hull(NET, pts, 1))
    for k in range(6):
        a = 2 * math.pi * k / 6 + 0.3
        ps.append(float_(nx + math.cos(a) * 0.44, ny + math.sin(a) * 0.33, nz + 0.13 + 0.08 * (k % 2), 'red.001' if k % 2 else 'gold'))
    ps += shift(crate(0.22, 0.17, 0.24), -2.05, -0.38, deck(0.44))
    ps += fish_(-2.10, -0.42, deck(0.44) + 0.24, 20) + fish_(-2.00, -0.33, deck(0.44) + 0.25, 160)
    return ps

# ---------------------------------------------------------------- upturned boat (request boat_upturned_a)
# A rowing boat hauled out and turned keel-up on a beach or a quay, its stern propped on a block.
# Stations along X, stern (-X) to stem (+X): (x, half-beam at the gunwale, depth gunwale to keel).
UB_ST = [(-1.16, 0.40, 0.42), (-0.80, 0.50, 0.47), (0.0, 0.55, 0.50), (0.55, 0.49, 0.50), (0.92, 0.30, 0.50), (1.16, 0.03, 0.52)]
UB_W = [(0.0, 1.0), (0.30, 0.96), (0.58, 0.82), (0.82, 0.56), (1.0, 0.16)]   # half-width / half-beam at t (0 gunwale, 1 keel)
UB_STRAKES = (0.0, 0.27, 0.53, 0.78, 1.0)                                    # four clinker strakes a side, gunwale to keel
UB_PIVOT, UB_LIFT_X, UB_LIFT = 1.18, -0.92, 0.22                             # the stem rests on the ground, the stern on a block
TAR = 'ink.301'   # tar: the props' darkest drawing (fur_black) reads as a black, faintly streaked coat
def upturned_boat():
    """A clinker rowing boat 2.5 long lying keel-up: four lapped strakes a side (the sheer strake
    painted), a gunwale rail at the ground, a tarred keel strip along the top with the stem and
    sternpost, a transom at the stern; the stern propped on a squared block so it reads as a hull."""
    th = math.asin(UB_LIFT / (UB_PIVOT - UB_LIFT_X))
    c, s = math.cos(th), math.sin(th)
    def T(x, y, z):   # tip the boat about its stem foot: the stern rises
        dx = x - UB_PIVOT
        return (UB_PIVOT + dx * c + z * s, y, -dx * s + z * c)
    def w(t):
        for (t0, w0), (t1, w1) in zip(UB_W, UB_W[1:]):
            if t0 <= t <= t1: return w0 + (w1 - w0) * (t - t0) / (t1 - t0)
        return UB_W[-1][1]
    LAP, TH = 0.035, 0.05
    ps = []
    for (x0, b0, d0), (x1, b1, d1) in zip(UB_ST, UB_ST[1:]):
        for sy in (-1, 1):
            for k, (ta, tb) in enumerate(zip(UB_STRAKES, UB_STRAKES[1:])):
                # a strake: its gunwale-side (lower) edge stands proud by LAP over the one below it, the clinker step
                pts = []
                for x, b, d in ((x0, b0, d0), (x1, b1, d1)):
                    for t, out in ((ta, LAP), (tb, 0.0)):
                        yy = w(t) * b + out
                        pts += [T(x, sy * yy, t * d), T(x, sy * max(yy - TH, 0.0), t * d)]
                ps.append(hull('blue' if k == 0 else STAVE, pts, 1))
            # the gunwale rail along the ground edge
            ps.append(hull(TIMBER, [T(x, sy * yy, z) for x, b in ((x0, b0), (x1, b1)) for yy in (b + LAP + 0.03, b - 0.03) for z in (0.0, 0.07)], 1))
        # the tarred keel strip along the top
        ps.append(hull(TAR, [T(x, sy * 0.055, z) for x, d in ((x0, d0), (x1, d1)) for sy in (-1, 1) for z in (d - 0.02, d + 0.06)], 1))
    # stem post at the bow, raked, and the sternpost on the transom: tarred too
    ps.append(hull(TAR, [T(x, sy * 0.055, z) for sy in (-1, 1) for x, z in ((1.12, 0.58), (1.26, 0.58), (1.14, 0.0), (1.24, 0.0))], 3))
    ps.append(hull(TIMBER, [T(x, sy * yy, z) for x in (-1.20, -1.14) for sy in (-1, 1) for yy, z in ((0.43, 0.0), (0.42 * w(0.5), 0.21), (0.08, 0.44))], 2))   # transom
    ps.append(hull(TAR, [T(x, sy * 0.055, z) for x in (-1.25, -1.17) for sy in (-1, 1) for z in (0.0, 0.50)], 3))
    # the block under the stern gunwale, squared timber across the boat
    gz = T(UB_LIFT_X, 0, 0)[2]
    ps.append((TIMBER, (UB_LIFT_X + T(UB_LIFT_X, 0, 0)[0] - UB_LIFT_X - 0.09, -0.62, 0.0), (T(UB_LIFT_X, 0, 0)[0] + 0.09, 0.62, gz), 'y'))
    return shift(ps, -0.02, 0.0, 0.0)

# ---------------------------------------------------------------- a wreck in the mud (request boat_wreck_a)
# The ribs and keel of a sunk boat half in the mud of the Strand: the bottom is buried, so the frames rise
# straight out of the ground (z 0) like a ribcage. It lists a little to +Y, that side sunk deeper.
# Stations along X (stern -X, stem +X): the half-beam at the mud line scales by bw(x).
WR_SEC = [(0.50, 0.0), (0.62, 0.22), (0.66, 0.44), (0.61, 0.64), (0.52, 0.80)]   # (half-width, height) up one frame, amidships
WR_FRAMES = [(-1.30, 0.62, 0.48), (-1.02, 0.80, 0.74), (-0.74, 0.30, 0.78), (-0.46, 0.80, 0.80), (-0.18, 0.56, 0.62),
             (0.10, 0.80, 0.80), (0.38, 0.80, 0.40), (0.66, 0.74, 0.80), (0.94, 0.42, 0.66), (1.18, 0.62, 0.30)]   # (x, top -Y, top +Y)
def wreck():
    """A wreck 3.5 long buried to its bilge in the mud: a dark keel along the middle with the keelson on it,
    ten pairs of curved frames rising out of the silt (some snapped short, one side lower), a raked stem
    post at the bow and a stub of sternpost, a few grey strakes still nailed low on the -Y side and a
    and wet silt filling the hull between them."""
    j = rnd(37)
    bw = lambda x: max(0.0, 1.0 - (abs(x) / 1.62) ** 2.4)
    SINK = 0.10   # the +Y side sits this much lower: the list
    def sec(x, sy):   # the frame's outline at x on side sy, cut off at the mud line
        k = 0.30 + 0.70 * bw(x)
        return [(w * k, z - (SINK * (z / 0.80) if sy > 0 else 0.0)) for w, z in WR_SEC]
    def at(pts, z):   # half-width of an outline at height z
        for (w0, z0), (w1, z1) in zip(pts, pts[1:]):
            if z0 <= z <= z1: return w0 + (w1 - w0) * (z - z0) / max(z1 - z0, 1e-6)
        return pts[-1][0]
    ps = []
    # silt filling the hull: a low domed bank of mud between the frames
    MUD = 'dirt.304'   # the ground's wet sand (ground/sand_wet), so the silt reads as the Strand itself
    pts = []
    for k in range(-8, 9):
        x = 1.42 * k / 8
        w = (0.30 + 0.70 * bw(x)) * 0.58
        pts += [(x, sy * w, 0.0) for sy in (-1, 1)] + [(x * 0.95, sy * w * 0.85, 0.06 + 0.02 * j()) for sy in (-1, 1)]
    ps.append(hull(MUD, pts, 0))
    # the keel, tarred dark, just showing; the keelson on top of it inside
    ps.append(hull(TAR, [(x, sy * 0.07, z) for x in (-1.50, 1.50) for sy in (-1, 1) for z in (0.0, 0.07)], 1))
    ps.append(hull(TIMBER, [(x, sy * 0.07, z) for x in (-1.28, 1.20) for sy in (-1, 1) for z in (0.06, 0.16)], 1))
    # the frames: a pair to each station, three bent lengths a side up to its broken top
    for fx, top_n, top_p in WR_FRAMES:
        for sy, top in ((-1, top_n), (1, top_p)):
            o = sec(fx, sy)
            top = top - (SINK * top / 0.80 if sy > 0 else 0.0)
            zs = [z for _, z in o if z < top] + [top]
            for z0, z1 in zip(zs, zs[1:]):
                w0, w1 = at(o, z0), at(o, z1)
                ps.append(hull(TIMBER, [(fx + dx, sy * (w + dw), z) for dx in (-0.04, 0.04) for w, z in ((w0, z0), (w1, z1)) for dw in (0.0, -0.08)], 3))
            # a frame snapped short leans its broken end a little inward: a ragged tip
            if top < 0.6:
                ps.append(hull(TIMBER, [(fx + dx, sy * (at(o, top) - 0.04 + dw), top + dz) for dx in (-0.03, 0.03) for dw in (0.0, -0.06) for dz in (0.0, 0.07 if dw else 0.03)], 3))
        # a floor timber across the keel at each frame, half in the silt
        k = (0.30 + 0.70 * bw(fx)) * 0.50
        ps.append((TIMBER, (fx - 0.04, -k, 0.0), (fx + 0.04, k, 0.10), 'y'))
    # the stem post, raked forward, standing proudest at the bow; a stub of the sternpost
    ps.append(hull(TAR, [(x, sy * 0.06, z) for sy in (-1, 1) for x, z in ((1.42, 0.0), (1.56, 0.0), (1.66, 0.82), (1.76, 0.80))], 3))
    ps.append(hull(TAR, [(x, sy * 0.06, z) for sy in (-1, 1) for x, z in ((-1.52, 0.0), (-1.40, 0.0), (-1.50, 0.44), (-1.62, 0.40))], 3))
    # strakes still nailed to the -Y frames, low down and gap-toothed
    o = sec(0.0, -1)
    for xa, xb, za, zb in ((-1.12, -0.30, 0.00, 0.16), (-0.66, 0.50, 0.17, 0.31), (0.30, 1.00, 0.00, 0.15)):
        pts = []
        for x in (xa, xb):
            k = (0.30 + 0.70 * bw(x))
            for z in (za, zb):
                w = at(o, z) * k / (0.30 + 0.70 * bw(0.0))
                pts += [(x, -(w + 0.01), z), (x, -(w - 0.05), z)]
        ps.append(hull(STAVE, pts, 1))
    return ps

# ---------------------------------------------------------------- the landing boat (request boat_landing_a)
# The rowing boat the Race brought you in on, moored at the landing's water steps. It floats like
# dock_boat_row_a and boat_fishing_a: the water surface is at -0.30, the keel about -0.47 under it.
# Stations along X, stern (-X) to stem (+X): (x, half-beam at the gunwale, sheer, keel).
LB_ST = [(-1.98, 0.52, 0.40, -0.36), (-1.45, 0.70, 0.32, -0.44), (-0.55, 0.79, 0.26, -0.47), (0.40, 0.78, 0.26, -0.47),
         (1.10, 0.66, 0.30, -0.46), (1.62, 0.40, 0.40, -0.42), (1.98, 0.04, 0.54, -0.30)]
LB_FLOOR = -0.20   # floorboards (above the water surface, so the water plane never shows inside the boat)
def landing_boat():
    """A clinker rowing boat 4.2 long, afloat: four lapped strakes a side (the sheer strake painted)
    under a gunwale rail, a stem post and a transom, floorboards, three thwarts and stern sheets,
    two oars shipped fore and aft on the thwarts, and a lit lantern on a short pole at the bow."""
    def w(t):
        for (t0, w0), (t1, w1) in zip(UB_W, UB_W[1:]):
            if t0 <= t <= t1: return w0 + (w1 - w0) * (t - t0) / (t1 - t0)
        return UB_W[-1][1]
    def at(x):   # (half-beam, sheer, keel) at x, between stations
        for (x0, b0, s0, k0), (x1, b1, s1, k1) in zip(LB_ST, LB_ST[1:]):
            if x0 <= x <= x1:
                f = (x - x0) / (x1 - x0)
                return b0 + (b1 - b0) * f, s0 + (s1 - s0) * f, k0 + (k1 - k0) * f
        raise ValueError(x)
    def half(x, z):   # inner half-width of the hull at x, height z
        b, s, k = at(x)
        return w(min(max((s - z) / (s - k), 0.0), 1.0)) * b
    LAP, TH = 0.035, 0.05
    ps = []
    for (x0, b0, s0, k0), (x1, b1, s1, k1) in zip(LB_ST, LB_ST[1:]):
        for sy in (-1, 1):
            for k, (ta, tb) in enumerate(zip(UB_STRAKES, UB_STRAKES[1:])):
                # a strake: its keel-side edge stands proud by LAP over the one below it, the clinker step
                pts = []
                for x, b, s, kz in ((x0, b0, s0, k0), (x1, b1, s1, k1)):
                    for t, out in ((ta, 0.0), (tb, LAP)):
                        yy = w(t) * b + out
                        z = s - t * (s - kz)
                        pts += [(x, sy * yy, z), (x, sy * max(yy - TH, 0.0), z)]
                ps.append(hull('blue' if k == 0 else STAVE, pts, 1))
            # the gunwale rail capping the sheer strake
            ps.append(hull(TIMBER, [(x, sy * yy, z) for x, b, s in ((x0, b0, s0), (x1, b1, s1)) for yy in (b + 0.03, max(b - TH - 0.03, 0.0)) for z in (s - 0.03, s + 0.04)], 1))
        # the keel along the bottom
        ps.append(hull(TIMBER, [(x, sy * 0.05, z) for x, kz in ((x0, k0), (x1, k1)) for sy in (-1, 1) for z in (kz - 0.04, kz + 0.06)], 1))
        # floorboards between the strakes, at LB_FLOOR
        if x0 >= -1.98 and x1 <= 1.62:
            ps.append(hull(TIMBER, [(x, sy * (half(x, LB_FLOOR) - 0.01), LB_FLOOR + dz) for x in (x0, x1) for sy in (-1, 1) for dz in (-0.03, 0.0)], 1))
    # stem post, raked forward, standing proud of the sheer; the transom across the stern
    ps.append(hull(TIMBER, [(x, sy * 0.055, z) for sy in (-1, 1) for x, z in ((1.92, 0.64), (2.06, 0.66), (1.96, -0.30), (1.86, -0.38))], 3))
    ps.append(hull(TIMBER, [(x, sy * yy, z) for x in (-2.04, -1.97) for sy in (-1, 1) for yy, z in ((0.55, 0.44), (0.42, 0.05), (0.08, -0.38))], 2))
    # stern sheets: a bench round the stern; three thwarts across
    SZ = 0.10
    ps.append(hull(TIMBER, [(x, sy * (half(x, SZ) - 0.01), z) for x in (-1.96, -1.45) for sy in (-1, 1) for z in (SZ - 0.04, SZ)], 1))
    for tx in (-0.95, 0.05, 0.95):
        ps.append(hull(TIMBER, [(x, sy * (half(x, SZ) - 0.01), z) for x in (tx - 0.11, tx + 0.11) for sy in (-1, 1) for z in (SZ - 0.04, SZ)], 2))
    # rowlocks: a pair of iron crutches on the gunwale beside the middle thwart
    for sy in (-1, 1):
        b, s, _ = at(0.30)
        ps.append((IRON, (0.26, sy * b - 0.035, s + 0.04), (0.34, sy * b + 0.035, s + 0.13), None))
    # the oars, shipped fore and aft on the thwarts, blades aft over the stern sheets
    for y, d in ((-0.26, 0.0), (0.24, 0.12)):
        ps.append(stick(TIMBER, (1.30 + d, y, SZ + 0.045), (-0.80 + d, y, SZ + 0.045), 0.08))
        ps.append(hull(STAVE, [(x, y + dy, SZ + 0.02 + dz) for x in (-0.70 + d, -1.30 + d) for dy in (-0.10, 0.10) for dz in (0.0, 0.05)]))
        ps.append(hull('blue', [(x, y + dy, SZ + 0.02 + dz) for x in (-1.30 + d, -1.58 + d) for dy in (-0.10, 0.10) for dz in (0.0, 0.05)]))   # painted tips
    # a short bow pole on a little foredeck, the lantern standing on it
    ps.append(hull(TIMBER, [(1.45, sy * (half(1.45, 0.36) - 0.01), z) for sy in (-1, 1) for z in (0.33, 0.37)] + [(1.95, sy * 0.05, z) for sy in (-1, 1) for z in (0.48, 0.52)], 1))
    LX = 1.70
    LZ = 0.74   # the pole top: the lantern stands clear of the gunwale from every side
    ps.append((TIMBER, (LX - 0.045, -0.045, 0.37), (LX + 0.045, 0.045, LZ - 0.02), 'z'))
    ps.append((IRON, (LX - 0.07, -0.07, LZ - 0.04), (LX + 0.07, 0.07, LZ), None))
    ps += lantern_head(LX, 0.0, LZ)
    # the painter: a rope from the stem head, coiled on the foredeck
    ps.append(stick('wood.001', (2.04, 0.0, 0.60), (1.58, 0.0, 0.40), 0.05))
    return ps

# ---------------------------------------------------------------- the trading boat (request boat_canopy_a)
# A clinker trading boat 4.5 long moored along a boardwalk, goods stowed amidships under three hoops; its cloth
# canopy is boat_canopy_cloth_a (layer crown), on the same origin. It floats like boat_landing_a: water at -0.30.
# Stations along X, stern (-X) to stem (+X): (x, half-beam at the gunwale, sheer, keel); boat_landing_a's lines,
# 1.08 longer and 0.90 narrower, so it reads as a beamy cargo boat and not the rowing boat.
CB_ST = [(round(x * 1.08, 3), round(b * 0.90, 3), s, k) for x, b, s, k in LB_ST]
CB_HOOPS = (-0.80, 0.0, 0.80)   # the hoops' x
CB_TOP = 1.30                   # the hoops' crown
def cb_at(x):   # (half-beam, sheer, keel) at x, between stations
    for (x0, b0, s0, k0), (x1, b1, s1, k1) in zip(CB_ST, CB_ST[1:]):
        if x0 <= x <= x1:
            f = (x - x0) / (x1 - x0)
            return b0 + (b1 - b0) * f, s0 + (s1 - s0) * f, k0 + (k1 - k0) * f
    raise ValueError(x)
def cb_w(t):
    for (t0, w0), (t1, w1) in zip(UB_W, UB_W[1:]):
        if t0 <= t <= t1: return w0 + (w1 - w0) * (t - t0) / (t1 - t0)
    return UB_W[-1][1]
def cb_half(x, z):   # inner half-width of the hull at x, height z
    b, s, k = cb_at(x)
    return cb_w(min(max((s - z) / (s - k), 0.0), 1.0)) * b
def cb_arc(x, a, out=0.0):
    """A point on the hoop at x, angle a (0 at the +Y gunwale, pi at -Y), pushed out by out."""
    b, s, _ = cb_at(x)
    return (x, (b + out) * math.cos(a), s + (CB_TOP - s + out) * math.sin(a))

def canopy_boat():
    """A clinker trading boat 4.5 x 1.5: four lapped strakes a side under a gunwale rail (the sheer strake
    painted), stem post and transom, floorboards; amidships three bent hoops over the cargo (two crates, a
    barrel, sacks, baskets of apples and oranges, a jar); a thwart forward and stern sheets aft with a
    sculling oar over the transom; mooring lines off the stem and the stern to the +Y side, the boardwalk."""
    LAP, TH = 0.035, 0.05
    FL = LB_FLOOR
    ps = []
    for (x0, b0, s0, k0), (x1, b1, s1, k1) in zip(CB_ST, CB_ST[1:]):
        for sy in (-1, 1):
            for k, (ta, tb) in enumerate(zip(UB_STRAKES, UB_STRAKES[1:])):
                pts = []
                for x, b, s, kz in ((x0, b0, s0, k0), (x1, b1, s1, k1)):
                    for t, out in ((ta, 0.0), (tb, LAP)):
                        yy = cb_w(t) * b + out
                        z = s - t * (s - kz)
                        pts += [(x, sy * yy, z), (x, sy * max(yy - TH, 0.0), z)]
                ps.append(hull('blue' if k == 0 else STAVE, pts, 1))
            ps.append(hull(TIMBER, [(x, sy * yy, z) for x, b, s in ((x0, b0, s0), (x1, b1, s1)) for yy in (b + 0.03, max(b - TH - 0.03, 0.0)) for z in (s - 0.03, s + 0.04)], 1))
        ps.append(hull(TIMBER, [(x, sy * 0.05, z) for x, kz in ((x0, k0), (x1, k1)) for sy in (-1, 1) for z in (kz - 0.04, kz + 0.06)], 1))
        if x1 <= CB_ST[-2][0] + 0.01:
            ps.append(hull(TIMBER, [(x, sy * (cb_half(x, FL) - 0.01), FL + dz) for x in (x0, x1) for sy in (-1, 1) for dz in (-0.03, 0.0)], 1))
    xs, xe = CB_ST[0][0], CB_ST[-1][0]
    ps.append(hull(TIMBER, [(x, sy * 0.055, z) for sy in (-1, 1) for x, z in ((xe - 0.06, 0.66), (xe + 0.08, 0.68), (xe - 0.02, -0.30), (xe - 0.12, -0.38))], 3))   # stem post
    ps.append(hull(TIMBER, [(x, sy * yy, z) for x in (xs - 0.06, xs + 0.01) for sy in (-1, 1) for yy, z in ((0.50, 0.44), (0.38, 0.05), (0.08, -0.38))], 2))      # transom
    # stern sheets aft, a thwart forward; amidships is the hold
    SZ = 0.10
    ps.append(hull(TIMBER, [(x, sy * (cb_half(x, SZ) - 0.01), z) for x in (xs + 0.02, xs + 0.58) for sy in (-1, 1) for z in (SZ - 0.04, SZ)], 1))
    ps.append(hull(TIMBER, [(x, sy * (cb_half(x, SZ) - 0.01), z) for x in (1.18, 1.40) for sy in (-1, 1) for z in (SZ - 0.04, SZ)], 2))
    # the hoops: bent ash from gunwale to gunwale, a ridge batten along their crowns
    n = 8
    for hx in CB_HOOPS:
        for i in range(n):
            a0, a1 = math.pi * i / n, math.pi * (i + 1) / n
            p0, p1 = cb_arc(hx, a0), cb_arc(hx, a1)
            ps.append(hull(TIMBER, [(hx + dx, p[1] + dy, p[2] + dz) for p in (p0, p1) for dx in (-0.035, 0.035) for dy, dz in ((0, 0), (-0.045 * math.cos((a0 + a1) / 2), -0.045 * math.sin((a0 + a1) / 2)))], 0))
    ps.append(stick(TIMBER, (CB_HOOPS[0] - 0.10, 0.0, CB_TOP - 0.02), (CB_HOOPS[-1] + 0.10, 0.0, CB_TOP - 0.02), 0.05))
    # the cargo on the floorboards under the hoops
    ps += shift(crate(0.22, 0.20, 0.44), -0.55, -0.22, FL)
    ps += shift(crate(0.20, 0.18, 0.30, fill='apples', wall=0.04), -0.55, 0.24, FL)
    ps += shift(barrel(0.72), 0.05, -0.20, FL)
    ps += shift(sack('tied'), 0.10, 0.26, FL)
    ps += shift(sack('slumped'), 0.62, 0.22, FL)
    ps += shift(basket('oranges'), 0.62, -0.22, FL)
    ps += shift(sack('lying'), -0.55, -0.20, FL + 0.44)
    # a sculling oar over the transom, its blade trailing
    ps.append(stick(TIMBER, (xs + 0.70, 0.12, SZ + 0.30), (xs - 0.55, -0.05, -0.20), 0.07))
    ps.append(hull(STAVE, [(x, -0.05 + dy, z) for x, z in ((xs - 0.30, -0.08), (xs - 0.80, -0.32)) for dy in (-0.10, 0.10)] + [(x, -0.05 + dy, z + 0.04) for x, z in ((xs - 0.30, -0.08), (xs - 0.80, -0.32)) for dy in (-0.10, 0.10)], 1))
    # mooring lines: from the stem head and the transom out to the +Y side, down to the boardwalk
    ps.append(stick(NET, (xe + 0.02, 0.0, 0.66), (xe + 0.20, 0.55, 0.40), 0.045))
    ps.append(stick(NET, (xe + 0.20, 0.55, 0.40), (xe + 0.30, 1.10, 0.04), 0.045))
    ps.append(stick(NET, (xs - 0.02, 0.30, 0.44), (xs - 0.20, 0.70, 0.26), 0.045))
    ps.append(stick(NET, (xs - 0.20, 0.70, 0.26), (xs - 0.30, 1.10, 0.04), 0.045))
    return ps

def canopy_cloth():
    """The trading boat's canopy (request boat_canopy_a): a cloth bent over boat_canopy_a's three hoops, in
    panels of the stall cloths' red and cream canvas, open at both ends and stopping short of the gunwale so
    the cargo shows under it, with a cream hem along each side and the ends turned under."""
    a, b = 'red.301', 'bone.301'
    X0, X1 = CB_HOOPS[0] - 0.24, CB_HOOPS[-1] + 0.24
    A0, A1, n = math.radians(22), math.radians(158), 10
    t = 0.04
    xs = [X0 + (X1 - X0) * i / 8 for i in range(9)]
    ps = []
    for i in range(8):
        m = a if i % 2 == 0 else b
        for j in range(n):
            a0 = A0 + (A1 - A0) * j / n; a1 = A0 + (A1 - A0) * (j + 1) / n
            pts = [cb_arc(x, aa, o) for x in (xs[i], xs[i + 1]) for aa in (a0, a1) for o in (0.03, 0.03 + t)]
            ps.append(hull(m, pts, 0))
    for aa in (A0, A1):   # the hem: a cream band along each lower edge
        ps.append(hull(b, [cb_arc(x, ab, o) for x in (X0 - 0.01, X1 + 0.01) for ab in (aa, aa + (0.10 if aa == A0 else -0.10)) for o in (0.02, 0.03 + t + 0.015)], 1))
    for xx in (X0, X1):   # the ends turned under: a cream binding round each arch
        for j in range(n):
            a0 = A0 + (A1 - A0) * j / n; a1 = A0 + (A1 - A0) * (j + 1) / n
            ps.append(hull(b, [cb_arc(x, aa, o) for x in (xx - 0.015, xx + 0.015) for aa in (a0, a1) for o in (0.02, 0.03 + t + 0.015)], 0))
    return ps

META = {'pieces': {}}

# ---------------------------------------------------------------- camp
# The ridge tent: the ridge runs along Y, its door at +Y (-Z in glTF, front). Canvas slopes from the ridge (1.70)
# to a muddy hem at the ground, 1.9 long; an A-frame of crossed poles at each end holds a ridge pole in its crotch,
# guyed fore and aft and at the sides to pegs. 2.5 wide (side pegs), 3.0 deep (end pegs), 2.0 tall (pole tips).
CANVAS = 'bone.301'
TL, TX, TZ, TT = 0.95, 0.98, 1.70, 0.06       # half length, half width at the hem, ridge height, canvas thickness
def peg(x, y, lx=0.0, ly=0.0):
    """A tent peg driven in at (x, y), leaning away from the tent by (lx, ly)."""
    return stick(TIMBER, (x, y, -0.02), (x + lx * 0.06, y + ly * 0.06, 0.16), 0.06)

TN = (TZ / math.hypot(TX, TZ), TX / math.hypot(TX, TZ))   # the +X slope's outward normal (x, z)
def tent_slope_z(x):
    """Height of the canvas's inner face over |x|."""
    return TZ * (1 - abs(x) / TX)

def on_slope(s, x, y, out=0.0):
    """A point on the outer face of slope s (-1, +1) at |x| = x, pushed out along its normal by out."""
    return (s * (x + out * TN[0]), y, tent_slope_z(x) + TT + out * TN[1])

def tent(kind):
    """kind 'open': the door flaps tied back to the sides, a bedroll inside; 'closed': the door laced shut."""
    ps = []
    for s in (-1, 1):
        # one canvas slope, a slab from just past the ridge down to the ground, and a mud-stained hem band on it
        ps.append(hull(CANVAS, [(x, y, z + dz) for y in (-TL, TL) for x, z in ((-s * 0.03, TZ + 0.03 * TZ / TX), (s * TX, 0.0)) for dz in (0, TT)], 2))
        xh = TX * (1 - 0.18 / TZ)
        ps.append(hull(BURLAP, [on_slope(s, x, y, o) for y in (-TL - 0.01, TL + 0.01) for x in (xh, TX - 0.01) for o in (-0.01, 0.015)], 2))
        # the A-frame at each end: two crossed poles, crotch just over the ridge
        for e in (-1, 1):
            y = e * (TL + 0.05)
            ps.append(stick(TIMBER, (s * (TX + 0.03), y, 0.0), (-s * 0.13, y, 1.80 + 0.13 * 1.80 / (TX + 0.03) + 0.02), 0.07))
        # side guys from mid-slope out to pegs
        for e in (-1, 1):
            y = e * 0.50
            ps.append(stick('wood', (s * 0.50, y, tent_slope_z(0.50) + TT), (s * 1.18, y, 0.10), 0.035))
            ps.append(peg(s * 1.20, y, s, 0))
            ps.append(peg(s * (TX + 0.02), e * (TL - 0.08)))                                          # hem pegs at the corners
    ps.append(stick(TIMBER, (0, -TL - 0.22, 1.835), (0, TL + 0.22, 1.835), 0.065))                         # ridge pole in the crotches
    ps.append(lathe(CANVAS, [(-TL - 0.01, 0.05), (TL + 0.01, 0.05)], 6, axis='y', c=(0, 0, TZ + 0.06), grain=2))   # rolled ridge seam
    for e in (-1, 1):                                                                                     # end guys to pegs fore and aft
        for s in (-1, 1):
            ps.append(stick('wood', (0, e * (TL + 0.18), 1.82), (s * 0.40, e * 1.42, 0.10), 0.035))
            ps.append(peg(s * 0.42, e * 1.44, s * 0.3, e))
    # the back wall
    ps.append(hull(CANVAS, [(x, -TL + dy, z) for dy in (0.01, 0.05) for x, z in ((-TX + 0.05, 0.03), (TX - 0.05, 0.03), (0.0, TZ + 0.02))], 1))
    if kind == 'closed':
        ps.append(hull(CANVAS, [(x, TL - dy, z) for dy in (0.01, 0.05) for x, z in ((-TX + 0.05, 0.03), (TX - 0.05, 0.03), (0.0, TZ + 0.02))], 1))
        ps.append(hull(CANVAS, [(x, TL + 0.02, z) for x, z in ((-0.07, 0.03), (0.07, 0.03), (-0.025, TZ - 0.02), (0.025, TZ - 0.02))]
                       + [(x, TL - 0.01, z) for x, z in ((-0.07, 0.03), (0.07, 0.03), (-0.025, TZ - 0.02), (0.025, TZ - 0.02))], 3))  # the overlap
        for z in (0.45, 0.85, 1.25):                                                                      # toggles
            ps.append(('wood', (-0.05, TL + 0.02, z - 0.03), (0.05, TL + 0.05, z + 0.03), 'x'))
        return ps
    # inside: a groundsheet and a red wool bedroll with its head end rolled, a pack for a pillow, reaching the door
    ps.append((BURLAP, (-TX + 0.12, -TL + 0.06, 0.0), (TX - 0.12, TL - 0.05, 0.02), 'y'))
    ps.append(('red.001', (-0.48, -0.55, 0.02), (0.10, TL + 0.10, 0.09), 'y'))
    ps.append(lathe('red.001', [(-0.49, 0.10), (0.11, 0.10)], 8, axis='x', c=(0, -0.60, 0.11), grain=1))
    ps.append(blobp(BURLAP, (0.40, -0.55, 0.14), 0.15, sq=0.85, seed=7))
    # the door flaps, each folded back against its slope and tied: a thick drape from the ridge to the hem
    for s in (-1, 1):
        top, bot = 0.10, TX - 0.03
        drape = [(top, TL - 0.02), (bot, TL - 0.02), (bot, TL - 0.62), (0.50, TL - 0.30)]
        ps.append(hull(CANVAS, [on_slope(s, x, y, o) for x, y in drape for o in (0.0, 0.07)], 2))
        ps.append(stick(CANVAS, on_slope(s, top, TL - 0.03, 0.06), on_slope(s, bot, TL - 0.03, 0.06), 0.11))     # the rolled free edge
        ps.append(stick('wood', on_slope(s, 0.55, TL + 0.02, 0.13), on_slope(s, 0.55, TL - 0.50, 0.09), 0.04))   # the tie
    return ps

def tent_struck():
    """The tent struck: canvas folded in a stack, the poles bundled and tied, pegs, a coiled guy, the bedroll rolled."""
    ps = []
    for i, (dx, dy, hx, hy) in enumerate(((0.0, 0.0, 0.52, 0.34), (0.03, -0.02, 0.48, 0.31), (-0.02, 0.02, 0.44, 0.30))):
        z = 0.085 * i
        ps.append(hull(CANVAS, [(dx + sx * hx, dy + sy * hy, z + dz) for sx in (-1, 1) for sy in (-1, 1) for dz in (0, 0.08)]
                       + [(dx + sx * (hx + 0.03), dy, z + 0.04) for sx in (-1, 1)], 1))
    ps.append(hull(BURLAP, [(x, y, z) for x in (0.40, 0.47) for y in (-0.315, 0.335) for z in (0.17, 0.255)], 2))                     # the muddy hem, folded on top
    for x in (-0.20, 0.25):                                                                               # rope ties round the stack
        ps.append(('wood', (x - 0.025, -0.36, -0.005), (x + 0.025, 0.36, 0.265), 'z'))
    for i, (y, z) in enumerate(((0.55, 0.035), (0.62, 0.035), (0.69, 0.035), (0.585, 0.095), (0.655, 0.095))):
        ps.append(stick(TIMBER, (-1.05, y, z), (1.05 - 0.04 * i, y + 0.01, z), 0.065))                  # the poles, bundled
    for x in (-0.65, 0.60):
        ps.append(lathe('wood', [(x - 0.03, 0.105), (x + 0.03, 0.105)], 8, axis='x', c=(0, 0.62, 0.065), grain=0))
    ps.append(stick(TIMBER, (-1.15, 0.62, 0.035), (1.00, 0.62, 0.035), 0.065))                         # the ridge pole under them
    for i, (x, y, a) in enumerate(((0.95, -0.55, 10), (1.05, -0.45, 70), (0.90, -0.40, 130), (1.10, -0.62, 40))):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        ps.append(stick(TIMBER, (x - 0.09 * ca, y - 0.09 * sa, 0.03 + 0.03 * (i == 3)), (x + 0.09 * ca, y + 0.09 * sa, 0.03), 0.055))
    ps += ring('wood', [(0.0, 0.20), (0.045, 0.20)], 0.06, 10, c=(0.45, -0.62, 0.0), grain=0)            # coiled guy line
    ps.append(lathe('red.001', [(-0.38, 0.13), (0.38, 0.13)], 8, axis='x', c=(-0.55, -0.62, 0.125), grain=1))   # the bedroll
    for x in (-0.78, -0.32):
        ps.append(lathe('wood', [(x - 0.025, 0.14), (x + 0.025, 0.14)], 8, axis='x', c=(-0.55, -0.62, 0.125), grain=0))
    return ps

# ---------------------------------------------------------------- the officers' wall tent (request tent_large_a)
# A wall tent, the camp's centre: canvas side walls 0.95 high under a ridged roof (ridge 2.45) that overhangs them,
# the ridge carried on an upright pole at each end whose spike stands through the canvas (tips 2.76). 3.1 long (Y),
# 2.5 wide at the walls; guyed from the eaves and the pole tips to pegs: 3.5 wide and 5.0 deep with them. The door is
# in the front gable (+Y here, -Z in glTF), its two flaps rolled back and tied; a stove pipe rises through the +X slope
# at the back, capped, 2.8 tall. Inside: a groundsheet, a cot with a red blanket, a camp chest and a folding table.
LX, LL, LW, LR = 1.25, 1.55, 0.95, 2.45       # half width at the walls, half length, wall height, ridge height (inner faces)
LE = 0.08                                     # the roof's overhang past the walls
LD = 0.46                                     # half width of the door
def lt_z(x):
    """Height of the roof's inner face over |x| (it runs on past the wall to the eave)."""
    return LW + (LR - LW) * (1 - abs(x) / LX)

def tent_large():
    ps = []
    YR = LL + 0.06                                                                            # the roof runs a little past the gables
    for s in (-1, 1):
        # one roof slope: a slab from just past the ridge to the eave, the eave hem bound on its edge
        ps.append(hull(CANVAS, [(x, y, z + dz) for y in (-YR, YR) for x, z in ((-s * 0.03, lt_z(0.03) + 0.04), (s * (LX + LE), lt_z(LX + LE))) for dz in (0, TT)], 2))
        xe = LX + LE
        ps.append(hull(CANVAS, [(s * (xe + dx), y, lt_z(xe) + dz) for y in (-YR - 0.01, YR + 0.01) for dx in (-0.06, 0.02) for dz in (-0.08, TT + 0.02)], 1))   # the valance
        # the side wall, plumb, with a mud-stained hem along its foot
        ps.append((CANVAS, (min(s * LX, s * (LX - 0.05)), -LL, 0.0), (max(s * LX, s * (LX - 0.05)), LL, LW + 0.08), 'y'))
        ps.append((BURLAP, (min(s * (LX + 0.015), s * (LX - 0.06)), -LL - 0.01, 0.0), (max(s * (LX + 0.015), s * (LX - 0.06)), LL + 0.01, 0.16), 'y'))
        # eave guys: from the valance out and down to pegs, three a side
        for y in (-1.15, 0.0, 1.15):
            ps.append(stick('wood', (s * (xe + 0.02), y, lt_z(xe) - 0.02), (s * 1.70, y * 1.05, 0.10), 0.035))
            ps.append(peg(s * 1.72, y * 1.05, s, 0))
        for e in (-1, 1):
            ps.append(peg(s * (LX + 0.04), e * (LL - 0.06)))                                     # wall pegs at the corners
    # the ridge: a rolled seam on top, the ridge pole under it, an upright pole at each end, its spike through the canvas
    ps.append(lathe(CANVAS, [(-YR - 0.01, 0.055), (YR + 0.01, 0.055)], 6, axis='y', c=(0, 0, LR + 0.07), grain=2))
    ps.append(stick(TIMBER, (0, -LL - 0.03, LR - 0.05), (0, LL + 0.03, LR - 0.05), 0.08))
    for e in (-1, 1):
        y = e * (LL - 0.05)
        ps.append((TIMBER, (-0.05, y - 0.05, 0.0), (0.05, y + 0.05, LR + 0.06), 'z'))
        ps.append(lathe(TIMBER, [(LR + 0.06, 0.035), (2.70, 0.03), (2.76, 0.0)], 6, c=(0, y, 0), grain=0))      # the spike
        ps.append(lathe('wood', [(2.58, 0.045), (2.64, 0.045)], 6, c=(0, y, 0), grain=0))                         # the guys' lashing
        for s in (-1, 1):                                                                                 # end guys from the spike to pegs fore and aft
            ps.append(stick('wood', (0, y, 2.61), (s * 0.55, e * 2.42, 0.10), 0.035))
            ps.append(peg(s * 0.57, e * 2.44, s * 0.3, e))
    # the gables: the back closed, the front round a door
    def gable(y, x0, x1, zlo=0.0, zhi=None):
        pts = []
        for x in (x0, x1):
            zt = lt_z(x) + 0.03 if zhi is None else min(zhi, lt_z(x) + 0.03)
            pts += [(x, y, zlo), (x, y, zt)]
        if x0 < 0 < x1 and zhi is None: pts.append((0.0, y, LR + 0.05))
        return pts
    ps.append(hull(CANVAS, [(x, y + dy, z) for x, y, z in gable(-LL, -LX + 0.02, LX - 0.02) for dy in (0.0, 0.04)], 1))
    for s in (-1, 1):
        x0, x1 = sorted((s * (LX - 0.02), s * LD))
        ps.append(hull(CANVAS, [(x, y - dy, z) for x, y, z in gable(LL, x0, x1) for dy in (0.0, 0.04)], 1))
    ps.append(hull(CANVAS, [(x, LL - dy, z) for x, y, z in gable(LL, -LD, LD, zlo=1.80) for dy in (0.0, 0.04)], 1))   # over the door
    ps.append((BURLAP, (-LX + 0.02, -LL - 0.015, 0.0), (LX - 0.02, -LL + 0.05, 0.16), 'x'))                        # mud hems on the gables
    for s in (-1, 1):
        x0, x1 = sorted((s * (LX - 0.02), s * LD))
        ps.append((BURLAP, (x0, LL - 0.05, 0.0), (x1, LL + 0.015, 0.16), 'x'))
    # the door flaps, rolled back either side of the door and tied: a thick drape, wide at its foot, and a rolled edge
    for s in (-1, 1):
        ps.append(hull(CANVAS, [(s * x, LL + dy, z) for x, z in ((LD - 0.04, 1.80), (LD + 0.16, 1.80), (LD - 0.04, 0.02), (LD + 0.46, 0.02)) for dy in (0.0, 0.07)], 2))
        ps.append(stick(CANVAS, (s * (LD + 0.02), LL + 0.08, 1.78), (s * (LD + 0.36), LL + 0.08, 0.04), 0.12))
        ps.append(stick('wood', (s * (LD - 0.02), LL + 0.13, 0.95), (s * (LD + 0.34), LL + 0.13, 0.95), 0.04, 0.05))  # the tie
    # the stove pipe through the +X slope at the back: an iron thimble on the canvas, the pipe, a conical cap
    PX, PY = 0.70, -0.85
    zr = lt_z(PX) + TT
    ps.append(hull(IRON, [(PX + dx, PY + dy, lt_z(PX + dx) + TT + dz) for dx in (-0.14, 0.14) for dy in (-0.14, 0.14) for dz in (-0.01, 0.025)], 0))
    ps.append(lathe(IRON, [(zr - 0.30, 0.07), (2.66, 0.07)], 8, c=(PX, PY, 0), grain=0))
    ps.append(lathe(IRON, [(2.64, 0.085), (2.68, 0.085)], 8, c=(PX, PY, 0), grain=0))
    ps.append(lathe(IRON, [(2.72, 0.15), (2.74, 0.15), (2.84, 0.02)], 8, c=(PX, PY, 0), grain=0))
    for a in (45, 135, 225, 315):                                                                         # the cap's legs
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        ps.append(stick(IRON, (PX + 0.06 * ca, PY + 0.06 * sa, 2.66), (PX + 0.12 * ca, PY + 0.12 * sa, 2.73), 0.025))
    # inside: a groundsheet, a cot with a red blanket along -X, a camp chest at the back, a folding table by the door
    ps.append((BURLAP, (-LX + 0.08, -LL + 0.08, 0.0), (LX - 0.08, LL - 0.06, 0.02), 'y'))
    ps.append((TIMBER, (-1.10, -1.20, 0.30), (-0.42, 0.70, 0.36), 'y'))
    for x in (-1.06, -0.46):
        for y in (-1.16, 0.66):
            ps.append((TIMBER, (x - 0.025, y - 0.025, 0.02), (x + 0.025, y + 0.025, 0.30), 'z'))
    ps.append(('red.001', (-1.12, -0.90, 0.36), (-0.40, 0.72, 0.44), 'y'))
    ps.append(lathe('bone', [(-1.12, 0.09), (-0.40, 0.09)], 8, axis='x', c=(0, -1.02, 0.45), grain=1))  # the bolster
    ps.append((STAVE, (0.15, -1.40, 0.02), (0.95, -0.95, 0.52), 'x'))                                  # the chest
    ps.append((IRON, (0.13, -1.42, 0.40), (0.97, -0.93, 0.46), 'x'))
    ps.append((TIMBER, (0.12, -1.43, 0.52), (0.98, -0.92, 0.57), 'x'))
    ps.append((TIMBER, (0.20, 0.30, 0.70), (0.90, 0.95, 0.75), 'x'))                                    # the table
    for x, y in ((0.25, 0.35), (0.85, 0.35), (0.25, 0.90), (0.85, 0.90)):
        ps.append((TIMBER, (x - 0.025, y - 0.025, 0.02), (x + 0.025, y + 0.025, 0.70), 'z'))
    ps.append(('bone', (0.35, 0.45, 0.75), (0.70, 0.75, 0.77), 'x'))                                   # a map on it
    return ps

# ---------------------------------------------------------------- the camp's mess shelter (request mess_fly_a)
# A lean-to fly: tent_a's weathered canvas pitched as one sloping sheet, its open front (+Y here, -Z in glTF) high on
# a spar between two upright poles, its back pegged low with short guys. The canvas sags a little between the poles.
# 4.0 wide (X) with the front guys, 3.0 deep with the back pegs, 2.4 tall at the pole tips.
FX, FYF, FZF, FYB, FZB, FT = 1.85, 0.95, 2.25, -1.05, 1.55, 0.05   # half width; front edge y, z; back edge y, z; thickness
def fly_z(x, y):
    """The canvas's underside at (x, y): a straight slope front to back, sagging up to 0.10 between the poles."""
    t = (y - FYB) / (FYF - FYB)
    return FZB + (FZF - FZB) * t - 0.10 * (1 - (x / FX) ** 2) * (0.4 + 0.6 * t)

def mess_fly():
    ps = []
    xs = [-FX + 2 * FX * i / 8 for i in range(9)]
    ys = [FYB + (FYF - FYB) * j / 3 for j in range(4)]
    for i in range(8):                                   # the sheet in panels, so it can sag
        for j in range(3):
            q = [(x, y) for x in (xs[i], xs[i + 1]) for y in (ys[j], ys[j + 1])]
            ps.append(hull(CANVAS, [(x, y, fly_z(x, y) + dz) for x, y in q for dz in (0.0, FT)], 2))
    for i in range(8):
        x0, x1 = xs[i], xs[i + 1]
        # a mud-stained hem along the low back edge, hanging a short skirt
        ps.append(hull(BURLAP, [(x, y, fly_z(x, y) + dz) for x in (x0, x1) for y in (FYB - 0.02, FYB + 0.20) for dz in (-0.01, FT + 0.01)], 1))
        ps.append(hull(BURLAP, [(x, FYB - dy, fly_z(x, FYB) + dz) for x in (x0, x1) for dy in (0.0, 0.04) for dz in (-0.22, FT)], 1))
        # the rolled front hem
        ps.append(hull(CANVAS, [(x, FYF + dy, fly_z(x, FYF) + dz) for x in (x0, x1) for dy in (-0.05, 0.04) for dz in (-0.05, FT + 0.02)], 1))
    for x in (-0.62, 0.62):                              # two seams down the slope, where the cloths are sewn
        ps.append(hull('bone', [(x + dx, y, fly_z(x, y) + dz) for dx in (-0.035, 0.035) for y in (FYB + 0.20, FYF - 0.05) for dz in (FT - 0.01, FT + 0.025)], 2))
    # a patch sewn over a tear, low on one side
    ps.append(hull('bone', [(x, y, fly_z(x, y) + dz) for x in (-1.30, -0.95) for y in (-0.55, -0.25) for dz in (FT - 0.01, FT + 0.02)], 2))
    # two upright poles at the front corners, the spar between them carrying the front edge, knobs through grommets
    PX = FX - 0.10
    for s in (-1, 1):
        x = s * PX
        ps.append((TIMBER, (x - 0.055, FYF - 0.055, 0.0), (x + 0.055, FYF + 0.055, 2.40), 'z'))
        ps.append(lathe(TIMBER, [(2.40, 0.06), (2.46, 0.03)], 6, c=(x, FYF, 0), grain=0))
        ps.append(peg(x + s * 0.12, FYF, s, 0))          # a foot stake beside each pole
        # the front guys: from the pole head out and forward to a peg, a second one out to the side
        ps.append(stick('wood', (x, FYF + 0.03, 2.32), (s * 2.00, 1.45, 0.10), 0.04))
        ps.append(peg(s * 2.02, 1.47, s, 1))
        ps.append(stick('wood', (x + s * 0.03, FYF, 2.28), (s * 2.00, 0.30, 0.10), 0.04))
        ps.append(peg(s * 2.02, 0.28, s, 0))
    ps.append(stick(TIMBER, (-PX - 0.10, FYF, fly_z(PX, FYF) - 0.04), (PX + 0.10, FYF, fly_z(PX, FYF) - 0.04), 0.07))
    # the back: guys from each corner and the middle down to pegs behind
    for x in (-FX + 0.05, 0.0, FX - 0.05):
        z = fly_z(x, FYB)
        ps.append(stick('wood', (x, FYB, z - 0.02), (x * 1.04, -1.42, 0.10), 0.04))
        ps.append(peg(x * 1.04, -1.44, 0, -1))
    return ps

def mess_fly_struck():
    """The fly struck: the sheet folded in a long tied stack, the poles and spar bundled beside it, pegs, a coiled guy."""
    ps = []
    for i, (dx, dy, hx, hy) in enumerate(((0.0, 0.0, 0.70, 0.40), (0.04, -0.02, 0.66, 0.37), (-0.03, 0.02, 0.62, 0.35), (0.02, 0.0, 0.57, 0.33))):
        z = 0.08 * i
        ps.append(hull(CANVAS, [(dx + sx * hx, dy + sy * hy, z + dz) for sx in (-1, 1) for sy in (-1, 1) for dz in (0, 0.075)]
                       + [(dx + sx * (hx + 0.03), dy, z + 0.037) for sx in (-1, 1)], 1))
    ps.append(hull(BURLAP, [(x, y, z) for x in (0.52, 0.60) for y in (-0.33, 0.33) for z in (0.24, 0.32)], 2))   # the muddy hem on top
    for x in (-0.35, 0.30):                                                                              # rope ties round the stack
        ps.append(('wood', (x - 0.03, -0.42, -0.005), (x + 0.03, 0.42, 0.33), 'z'))
    for i, (y, z) in enumerate(((0.62, 0.04), (0.73, 0.04), (0.675, 0.12))):                           # two poles and the spar
        ps.append(stick(TIMBER, (-1.25 + 0.05 * i, y, z), (1.20 - 0.08 * i, y + 0.01, z), 0.08))
    for x in (-0.80, 0.75):
        ps.append(lathe('wood', [(x - 0.035, 0.12), (x + 0.035, 0.12)], 8, axis='x', c=(0, 0.675, 0.075), grain=0))
    for i, (x, y, a) in enumerate(((0.95, -0.62, 15), (1.08, -0.52, 75), (0.90, -0.48, 140), (1.12, -0.70, 40), (1.00, -0.58, 100))):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        ps.append(stick(TIMBER, (x - 0.09 * ca, y - 0.09 * sa, 0.03 + 0.03 * (i >= 3)), (x + 0.09 * ca, y + 0.09 * sa, 0.03), 0.055))
    ps += ring('wood', [(0.0, 0.22), (0.05, 0.22)], 0.065, 10, c=(-0.95, -0.62, 0.0), grain=0)        # coiled guy line
    return ps

# ---------------------------------------------------------------- the roadside (requests rug_a, cart_wreck_a, fire_ring_cold_a)
MATS['red.303'] = 'props/rug'   # the rug's knotted pattern: dark binding, light guards, a dark border band, a lozenge medallion
RUG = 'red.303'

def rug():
    """A patterned rug laid flat on the ground, 1.8 x 1.2 and 0.03 thick (request rug_a): the drawing is centred on the
    origin (world-scale UVs), so the border and medallion land on the rug. Cream fringes, knotted in tufts, at the short ends."""
    ps = [(RUG, (-0.90, -0.60, 0.0), (0.90, 0.60, 0.03), None)]
    for sx in (-1, 1):
        for i in range(11):   # tufts 0.0625 wide (two texels), 0.1 apart, 0.07 long, lower than the rug
            y = -0.50 + 0.10 * i
            L = 0.065 + 0.012 * ((i * 5) % 3)
            x0, x1 = (0.89, 0.90 + L) if sx > 0 else (-0.90 - L, -0.89)   # tucked 1 cm under the rug's end
            ps.append(('bone', (x0, y - 0.032, 0.0), (x1, y + 0.032, 0.014), 'x'))
    return ps

def tip_side(parts, dy=0.0, lift=0.0):
    """Turn boxes and hulls 90 degrees about X so the +Y side lies on the ground: (x, y, z) -> (x, z + dy, lift - y).
    A box stays a box; grain y and z swap."""
    out, sw = [], {'y': 'z', 'z': 'y', 2: 3, 3: 2}
    for p in parts:
        if p[0] == 'hull':
            out.append(('hull', p[1], [(x, z + dy, lift - y) for x, y, z in p[2]], sw.get(p[3], p[3])))
        else:
            m, lo, hi, gr = p
            out.append((m, (lo[0], lo[2] + dy, lift - hi[1]), (hi[0], hi[2] + dy, lift - lo[1]), sw.get(gr, gr)))
    return out

def wheel_flat(cx, cy, z0, rot=0, tilt=(0.0, 0.0)):
    """A cart wheel (R 0.55) lying flat, its rim from z0 to z0 + 0.10, the hub proud both sides; tilt (about X, about Y,
    in radians) leans it about its centre, so it can lie propped on something."""
    ps = ring(TIMBER, [(z0, 0.55), (z0 + 0.10, 0.55)], 0.08, 12, rot=rot, grain=0)
    ps.append(lathe(IRON, [(z0 - 0.02, 0.10), (z0 + 0.12, 0.10)], 8, grain=0))
    for a in (rot, rot + 60, rot + 120):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        ps.append(hull(TIMBER, [(sx * 0.46 * ca - w * sa, sx * 0.46 * sa + w * ca, zz) for sx in (-1, 1) for w in (-0.035, 0.035) for zz in (z0 + 0.025, z0 + 0.075)]))
    tx, ty = tilt; zc = z0 + 0.05
    def T(x, y, z):
        z -= zc
        y, z = y * math.cos(tx) - z * math.sin(tx), y * math.sin(tx) + z * math.cos(tx)
        x, z = x * math.cos(ty) + z * math.sin(ty), -x * math.sin(ty) + z * math.cos(ty)
        return (x + cx, y + cy, z + zc)
    return [('hull', p[1], [T(*q) for q in p[2]], p[3]) for p in ps]

def cart_wreck():
    """cart_a broken and tipped on its side (request cart_wreck_a): the +Y wheel still on the axle under it, the bed
    standing on edge with its open side facing -Y (glTF -Z, out), the top side board and rail snapped, one handle broken
    short, the upper wheel off and lying propped on a loose board beyond the cart's end, the broken handle in the grass."""
    ps = [(STAVE, (-0.45, -0.44, 0.50), (0.94, 0.44, 0.58), 'x')]                                                   # bed
    # the lower side (+Y), whole
    ps += [(STAVE, (-0.45, 0.37, 0.48), (0.94, 0.43, 0.84), 'x'), (TIMBER, (-0.47, 0.35, 0.84), (0.96, 0.45, 0.92), 'x')]
    for x in (-0.38, 0.25, 0.86):
        ps.append((TIMBER, (x - 0.04, 0.43, 0.44), (x + 0.04, 0.49, 0.98), 'z'))
    ps.append(rod(TIMBER, (-0.30, 0.58), (-1.00, 0.70), 0.09, (0.255, 0.345)))
    ps.append((TIMBER, (-0.66, 0.26, 0.0), (-0.58, 0.34, 0.64), 'z'))
    # the upper side (-Y), smashed: the side board in two with a gap, the rail snapped, a stake broken short
    ps += [(STAVE, (-0.45, -0.43, 0.48), (-0.02, -0.37, 0.84), 'x'), (STAVE, (0.46, -0.43, 0.48), (0.94, -0.37, 0.70), 'x'),
           (STAVE, (0.08, -0.43, 0.48), (0.38, -0.37, 0.62), 'x'),
           (TIMBER, (-0.47, -0.45, 0.84), (0.08, -0.35, 0.92), 'x'), (TIMBER, (0.62, -0.45, 0.84), (0.96, -0.35, 0.92), 'x')]
    for x, top in ((-0.38, 0.98), (0.25, 0.66), (0.86, 0.98)):
        ps.append((TIMBER, (x - 0.04, -0.49, 0.44), (x + 0.04, -0.43, top), 'z'))
    ps.append(rod(TIMBER, (-0.30, 0.58), (-0.70, 0.649), 0.09, (-0.345, -0.255)))                                    # the handle, snapped
    ps.append((TIMBER, (-0.66, -0.34, 0.06), (-0.58, -0.26, 0.64), 'z'))                                             # its rest leg
    ps += [(STAVE, (0.94, -0.40, 0.48), (1.00, 0.40, 0.84), 'y'), (STAVE, (-0.51, -0.40, 0.48), (-0.45, 0.40, 0.84), 'y')]   # end boards
    ps.append((TIMBER, (0.20, -0.50, 0.50), (0.30, 0.50, 0.58 - 0.09), 'y'))                                         # axle block
    ps.append(lathe(IRON, [(-0.62, 0.055), (-0.50, 0.055)], 8, axis='y', c=(0.25, 0, 0.55 - 0.045), grain=0))        # the bare axle end
    ps = tip_side(ps, dy=-0.55, lift=0.62)
    ps += wheel_flat(0.25, -0.045, 0.02, rot=10)                                                                     # the wheel still on, under it
    ps.append((STAVE, (0.60, -0.92, 0.0), (1.55, -0.70, 0.05), 'x'))                                                 # a loose side board
    ps += wheel_flat(0.98, -0.42, 0.06, rot=25, tilt=(-0.10, 0.0))                                                   # the wheel off, propped on it
    ps.append(stick(TIMBER, (-0.88, -0.72, 0.045), (-1.10, -0.48, 0.045), 0.09))                                    # the broken-off handle end
    j = rnd(77)
    for i, (x, y) in enumerate(((-0.20, 0.50), (0.05, 0.58), (0.30, 0.48), (-0.02, 0.36), (0.52, 0.62), (0.18, 0.70), (-0.38, 0.40), (0.70, 0.45))):
        ps.append(blobp(FILL['apples'], (x + 0.04 * j(), y, 0.065), 0.075, sq=0.9, seed=430 + i))                    # the load, rolled out of the open bed
    ps.append(hull(STAVE, [(x, y, z) for x in (-0.10, 0.62) for y in (0.30, 0.36) for z in (0.0, 0.05)], 1))     # a loose board among it
    return ps

def fire_ring_cold():
    """An old campfire, 1.0 across and under 0.2 tall (request fire_ring_cold_a): a ring of nine fieldstones, one rolled
    out, round a scorched patch of grey ash with charred ends of wood fallen in, two still brown at the unburnt end."""
    ps, n = [], 9
    for i in range(n):
        a = 2 * math.pi * (i + 0.2) / n
        r, k = 0.37 + 0.025 * math.sin(2.7 * i), 0.085 + 0.02 * ((i * 5) % 3) / 2
        if i == 6: r += 0.06
        ps.append(blobp(STONE, (r * math.cos(a), r * math.sin(a), k * 0.60), k, sq=0.70, seed=410 + i))
    ps.append(lathe('ink', [(0.0, 0.33), (0.012, 0.32)], 10, grain=0))                                               # the scorched ground
    ps.append(lathe('stone.002', [(0.0, 0.27), (0.025, 0.25), (0.05, 0.12)], 10, rot=11, grain=0))                   # the ash, a low mound
    for (x0, y0, x1, y1, z, end) in ((-0.24, -0.08, 0.10, 0.10, 0.05, None), (0.02, -0.24, 0.16, 0.10, 0.06, None),
                                     (-0.16, 0.22, 0.20, 0.04, 0.055, None), (0.50, -0.20, 0.22, -0.06, 0.04, 'out'),
                                     (-0.56, 0.08, -0.22, -0.04, 0.045, 'out')):
        if end:   # a log end that rolled out over the stones, its far end unburnt
            mx, my = x0 + 0.45 * (x1 - x0), y0 + 0.45 * (y1 - y0)
            ps += [stick(TIMBER, (x0, y0, z), (mx, my, z + 0.01), 0.075), stick('ink', (mx, my, z + 0.01), (x1, y1, z + 0.015), 0.07)]
        else:
            ps.append(stick('ink', (x0, y0, z), (x1, y1, z + 0.02), 0.065))
    return ps

# ---------------------------------------------------------------- the landing: what the Race brings in (request flotsam_a)
DRIFT = 'bone.003'   # bleached driftwood: the pale stained bone drawing, grey-cream with darker streaks
def flotsam():
    """What the Race catches against the landing stones, 2.0 x 1.0 x 0.3 (request flotsam_a): a bleached driftwood log
    along X with a root knob and a snapped branch, a broken oar (blade and half the loom), a bowed cask stave with a stub
    of iron hoop, and a tangle of net and rope with one float, the rope trailing over the log."""
    ps = []
    # the driftwood log: two lengths with a slight crook, a root knob at -X, a broken branch stub at +X
    ps += [stick(DRIFT, (-0.80, 0.16, 0.11), (-0.10, 0.06, 0.105), 0.22, 0.20),
           stick(DRIFT, (-0.14, 0.065, 0.10), (0.62, 0.18, 0.085), 0.18, 0.16),
           blobp(DRIFT, (-0.84, 0.17, 0.13), 0.15, sq=0.85, seed=501),
           stick(DRIFT, (0.40, 0.15, 0.12), (0.62, 0.38, 0.20), 0.07),
           stick(DRIFT, (-0.40, 0.03, 0.15), (-0.52, -0.16, 0.18), 0.06)]
    # the broken oar: a flat blade at -X, its tip painted, the loom snapped short with a ragged end, lying a little askew
    O = lambda x, y: (x, -0.40 + 0.10 * (x + 0.98), )
    ps.append(hull(STAVE, [O(x, 0)[:1] + (O(x, 0)[1] + sy * hw, z) for x, hw in ((-0.70, 0.07), (-0.50, 0.04)) for sy in (-1, 1) for z in (0.0, 0.04)], 1))
    ps.append(hull('blue', [O(x, 0)[:1] + (O(x, 0)[1] + sy * hw, z) for x, hw in ((-0.98, 0.09), (-0.95, 0.11), (-0.70, 0.11)) for sy in (-1, 1) for z in (0.0, 0.04)], 1))
    ps.append(stick(TIMBER, (-0.52, O(-0.52, 0)[1], 0.03), (0.02, O(0.02, 0)[1], 0.03), 0.065))
    ps.append(stick(TIMBER, (0.01, O(0.01, 0)[1] + 0.01, 0.03), (0.11, O(0.11, 0)[1] + 0.025, 0.05), 0.04))   # the splintered end
    # a cask stave, bowed, lying hollow side up across the front at +X, a bit of rusted hoop still on it
    pts = []
    for k in range(-3, 4):
        t = k / 3; x = 0.48 + 0.36 * t; y = -0.30 - 0.10 * t; z = 0.06 * (1 - t * t)
        hw = 0.075 - 0.015 * abs(t)
        pts += [(x + sy * hw * 0.27, y + sy * hw * 0.96, z + dz) for sy in (-1, 1) for dz in (0.0, 0.035)]
    ps.append(hull(STAVE, pts, 1))
    ps.append(hull(IRON, [(x + sy * 0.09 * 0.27, y + sy * 0.09 * 0.96, z) for x, y in ((0.66, -0.345), (0.71, -0.36)) for sy in (-1, 1) for z in (0.02, 0.09)], 0))
    # the net and rope tangle at +X: a low heap of net, rope loops across it, one float, the rope trailing over the log
    j = rnd(97)
    pts = [(0.76 + 0.27 * math.cos(a) * (0.85 + 0.3 * j()), 0.14 + 0.32 * math.sin(a) * (0.85 + 0.3 * j()), 0.0) for a in [2 * math.pi * k / 9 for k in range(9)]]
    pts += [(0.76 + 0.15 * math.cos(a), 0.14 + 0.19 * math.sin(a), 0.16 + 0.04 * j()) for a in [2 * math.pi * k / 6 for k in range(6)]]
    ps.append(hull(NET, pts, 1))
    ROPE = 'wood'
    ps += [stick(ROPE, (0.60, -0.08, 0.06), (0.98, 0.30, 0.07), 0.065),
           stick(ROPE, (0.62, 0.36, 0.07), (0.96, -0.02, 0.08), 0.065),
           stick(ROPE, (0.62, 0.14, 0.14), (0.30, 0.28, 0.19), 0.065),            # over the log
           stick(ROPE, (0.30, 0.28, 0.19), (0.05, 0.40, 0.03), 0.065),
           stick(ROPE, (0.05, 0.40, 0.03), (-0.35, 0.44, 0.03), 0.065)]
    ps.append(float_(0.92, 0.30, 0.10))
    return ps

def blanket_folded():
    """The blanket left folded on the quay where last night's arrival was pulled out (request flotsam_a, as flotsam_b):
    a heavy wool blanket folded in four, 0.62 x 0.44, a little askew, its top corner turned back and a dark wet hem."""
    ps = []
    for i, (dx, dy, a) in enumerate(((0.0, 0.0, 0), (0.015, -0.01, 3), (-0.01, 0.012, -2))):
        z = 0.035 * i
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        R = lambda x, y: (dx + x * ca - y * sa, dy + x * sa + y * ca)
        ps.append(hull(BLANKET, [R(x, y) + (z + dz,) for x in (-0.31, 0.31) for y in (-0.22, 0.22) for dz in (0.0, 0.036)]
                       + [R(-0.325, 0.0) + (z + 0.018,)], 1))                                                     # the rounded fold at -X
    ps.append(hull(BLANKET, [(x, y, 0.105 + dz) for x, y in ((0.30, 0.21), (0.10, 0.21), (0.30, 0.02)) for dz in (0.0, 0.02)], 1))   # the turned-back corner
    ps.append(hull(TAR, [(x, y, z) for x in (0.27, 0.33) for y in (-0.22, 0.22) for z in (0.0, 0.04)], 1))      # the hem, wet dark
    return ps
BLANKET = 'red.301'


# ---------------------------------------------------------------- the soldiers' camp at breakfast (request camp_kit_a)
# Eight small pieces to dress a camp round camp_hearth_a and the tents: a to h, each on its own origin.
SHIELD_FIELDS = ('red.301', 'blue.302', 'bone.301', 'red.301', 'blue.302')
def round_shield(c, r, lean, field):
    """A round shield, face toward +Y, its top leaning back (toward -Y) by lean radians: a plank back board, a painted
    field a little smaller on its face so the board shows as a rim, an iron boss."""
    t = 0.035
    sl, cl = math.sin(lean), math.cos(lean)
    at = lambda d: (c[0], c[1] + d * cl, c[2] + d * sl)          # a point d out from the board's back, along its normal
    return [disc(STAVE, c, r, t, tilt=-lean, n=12), disc(field, at(t - 0.01), r - 0.035, 0.02, tilt=-lean, n=12),
            disc(IRON, at(t + 0.005), 0.075, 0.04, tilt=-lean, n=8)]

def bedrolls():
    """a: two bedrolls unrolled on groundsheets to air, long axis X, side by side: one red wool, one grey, each with
    its head end still half rolled and a pack for a pillow; a pair of boots by one."""
    ps = []
    for y, wool, flip in ((-0.36, 'red.001', 1), (0.36, 'steel.301', -1)):
        ps.append((BURLAP, (-0.92, y - 0.32, 0.0), (0.92, y + 0.32, 0.02), 'x'))                    # groundsheet
        ps.append((wool, (-0.62, y - 0.27, 0.02), (0.62, y + 0.27, 0.07), 'x'))
        hx = 0.70 * flip
        ps.append(lathe(wool, [(-0.28, 0.095), (0.28, 0.095)], 8, axis='y', c=(hx, y, 0.105), grain=2))   # the rolled head end
        ps.append(blobp(BURLAP, (hx - 0.02 * flip, y, 0.27), 0.13, sq=0.75, seed=31 if flip > 0 else 37))   # the pack on it
        ps.append(('bone.301', (-0.62 if flip > 0 else 0.50, y - 0.27, 0.07), (-0.50 if flip > 0 else 0.62, y + 0.27, 0.09), 'x'))   # the foot turned back on its cream lining
    for dy in (-0.07, 0.07):                                                                         # boots, one fallen over
        ps += [('wood', (-1.10, dy - 0.045, 0.0), (-0.90, dy + 0.045, 0.07), 'x'), ('wood', (-1.10, dy - 0.045, 0.07), (-1.02, dy + 0.045, 0.30 if dy < 0 else 0.26), 'z')]
    return ps

def kit_bags():
    """b: kit bags thrown in a pile: three canvas duffels lying across each other, a burlap pack with a rolled
    blanket strapped on top, a sack slumped against them, straps over."""
    ps = []
    for (cx, cy, cz, ax, L, r, m) in ((0.0, -0.18, 0.17, 'x', 0.38, 0.17, 'bone.301'), (-0.10, 0.20, 0.16, 'x', 0.34, 0.16, BURLAP),
                                      (0.05, 0.02, 0.43, 'y', 0.30, 0.15, 'bone.301')):
        ps.append(lathe(m, [(-L, r * 0.55), (-L + 0.07, r), (L - 0.07, r), (L, r * 0.55)], 10, axis=ax, c=(cx, cy, cz), grain=1 if ax == 'x' else 2))
        for e in (-1, 1):                                                                            # tied ends
            ps.append(lathe('wood', [(e * L - 0.015, r * 0.58), (e * L + 0.015, r * 0.58)], 8, axis=ax, c=(cx, cy, cz), grain=0))
        k = 0.10                                                                                     # a strap round the middle
        ps.append(lathe('wood', [(-k - 0.025, r + 0.012), (-k + 0.025, r + 0.012)], 10, axis=ax, c=(cx, cy, cz), grain=0))
    # the pack, upright at +X, its flap and a red blanket roll on top
    ps += [(BURLAP, (0.45, -0.16, 0.0), (0.75, 0.10, 0.42), 'z'), ('wood', (0.43, -0.18, 0.30), (0.77, 0.12, 0.42), 'x'),
           lathe('red.001', [(0.40, 0.075), (0.80, 0.075)], 8, axis='x', c=(0, -0.03, 0.49), grain=1)]
    for x in (0.52, 0.68): ps.append(('wood', (x - 0.02, -0.20, 0.0), (x + 0.02, -0.16, 0.40), 'z'))   # shoulder straps
    ps.append(lathe(BURLAP, [(0.0, 0.16), (0.20, 0.17), (0.38, 0.11), (0.44, 0.05)], 8, c=(-0.58, -0.05, 0.0), lean=(-0.15, 0.0)))  # slumped sack
    ps.append(lathe('wood', [(0.38, 0.06), (0.42, 0.06)], 8, c=(-0.58, -0.05, 0.0), lean=(-0.15, 0.0), grain=0))
    return ps

def shield_stack():
    """c: round shields stacked against a log: four leaning in a row, overlapping, each a plain painted field
    (red, blue, cream, red) in an iron rim with a boss; two lie flat on the ground in front."""
    ps = [lathe(TIMBER, [(-0.72, 0.09), (0.72, 0.09)], 8, axis='x', c=(0, -0.30, 0.09), grain=1)]   # the log they lean on
    for i, x in enumerate((-0.48, -0.16, 0.16, 0.48)):
        ps += round_shield((x, -0.06 - 0.025 * i, 0.33), 0.33, 0.38 - 0.03 * i, SHIELD_FIELDS[i])
    for i, (x, y, z) in enumerate(((-0.25, 0.42, 0.0), (-0.22, 0.42, 0.045))):                      # two lying flat
        f = SHIELD_FIELDS[3 + i]
        ps += [lathe(IRON, [(z, 0.32), (z + 0.035, 0.32)], 12, c=(x + 0.03 * i, y, 0), grain=0),
               lathe(f, [(z + 0.005, 0.29), (z + 0.04, 0.29)], 12, c=(x + 0.03 * i, y, 0), grain=0)]
    ps.append(lathe(IRON, [(0.08, 0.07), (0.10, 0.065), (0.125, 0.03)], 8, c=(-0.19, 0.42, 0), grain=0))    # the top one's boss
    return ps

def spear_tripod():
    """d: spears piled in a tripod as soldiers stack them: five ash shafts, butts splayed in a ring 1.0 across,
    crossing and lashed at 1.55, leaf-shaped steel heads above; a shield leaning on its foot."""
    ps, tip = [], (0.0, 0.0, 1.55)
    for i in range(5):
        a = math.radians(90 + 72 * i)
        foot = (0.50 * math.cos(a), 0.50 * math.sin(a), 0.0)
        d = [t - f for t, f in zip(tip, foot)]; L = math.sqrt(sum(c * c for c in d)); d = [c / L for c in d]
        top = tuple(tip[k] + d[k] * 0.42 for k in range(3))
        head = tuple(top[k] + d[k] * 0.26 for k in range(3))
        ps.append(stick(TIMBER, foot, top, 0.065))
        ps.append(stick(IRON, tuple(top[k] - d[k] * 0.04 for k in range(3)), tuple(top[k] + d[k] * 0.04 for k in range(3)), 0.08))   # the socket
        mid = tuple(top[k] + d[k] * 0.09 for k in range(3))
        ps.append(stick('steel.001', top, mid, 0.13, 0.035)); ps.append(stick('steel.001', mid, head, 0.075, 0.03))
    ps.append(lathe('wood', [(1.48, 0.09), (1.58, 0.09)], 8, grain=0))                                # the lashing
    ps += round_shield((0.30, 0.36, 0.33), 0.32, 0.40, 'blue.302')
    return ps

def armour_stand():
    """e: an armour stand: a post on a cross foot with a shoulder bar, a mail shirt hung on it to the thighs with
    short sleeves, a leather belt, an iron cap on the post top; a pair of mailed gloves on the foot."""
    MAIL = 'steel.001'
    ps = [(TIMBER, (-0.40, -0.05, 0.0), (0.40, 0.05, 0.08), 'x'), (TIMBER, (-0.05, -0.32, 0.0), (0.05, 0.32, 0.08), 'y'),
          (TIMBER, (-0.045, -0.045, 0.08), (0.045, 0.045, 1.62), 'z'), (TIMBER, (-0.30, -0.04, 1.36), (0.30, 0.04, 1.44), 'x')]
    for sx in (-1, 1): ps.append(stick(TIMBER, (sx * 0.30, 0.0, 0.08), (sx * 0.04, 0.0, 0.40), 0.05))   # braces
    # the shirt: a tapered hauberk from the shoulder bar down to 0.62, flared at the hem, a split at the front
    body = [(0.62, 0.30), (0.70, 0.27), (0.98, 0.24), (1.22, 0.25), (1.40, 0.24), (1.47, 0.12)]
    ps.append(lathe(MAIL, body, 10, sx=1.08, sy=0.62, grain=0))
    for sx in (-1, 1):                                                                              # short sleeves hanging off the bar's ends
        ps.append(lathe(MAIL, [(1.12, 0.10), (1.40, 0.11), (1.46, 0.07)], 8, c=(sx * 0.33, 0, 0), lean=(sx * 0.04, 0), grain=0))
    ps.append(lathe('wood', [(0.98, 0.25 + 0.014), (1.04, 0.25 + 0.014)], 10, sx=1.08, sy=0.62, grain=0))   # belt
    ps.append(('gold', (-0.045, 0.14, 0.97), (0.045, 0.17, 1.05), None))                             # its buckle
    ps.append(('ink', (-0.015, 0.165, 0.62), (0.015, 0.19, 0.82), 'z'))                              # the hem's riding split
    ps += [lathe(IRON, [(1.60, 0.14), (1.64, 0.14), (1.74, 0.12), (1.80, 0.06)], 10, grain=0), lathe(IRON, [(1.58, 0.16), (1.61, 0.16)], 10, grain=0)]   # iron cap, brim
    ps += [blobp(MAIL, (0.18, 0.18, 0.10), 0.06, sq=0.6, seed=51), blobp(MAIL, (0.26, 0.12, 0.09), 0.055, sq=0.6, seed=53)]   # gloves
    return ps

def cook_table():
    """f: the cook's work table: a trestle table (table_a's) with a chopping board, a cleaver and chopped roots,
    a cabbage, a loaf, two iron pots and a ladle; a basket of onions and a bucket underneath."""
    T = 0.76
    ps = table()
    ps += [(STAVE, (-0.66, -0.22, T), (-0.16, 0.12, T + 0.04), 'x'),                                     # chopping board
           (IRON, (-0.32, -0.12, T + 0.04), (-0.20, -0.10, T + 0.10), None), ('wood', (-0.20, -0.12, T + 0.06), (-0.10, -0.10, T + 0.09), 'x')]  # cleaver on edge
    ps += bumps('autumn.301', [(-0.55, -0.02, T + 0.04), (-0.47, 0.04, T + 0.04), (-0.53, 0.08, T + 0.04)], r=0.04)   # chopped roots
    ps += bumps('grass.301', [(-0.62, 0.24, T)], r=0.08)                                               # a cabbage
    ps.append(blobp(CRUST, (-0.05, 0.22, T + 0.06), 0.09, sq=0.6, seed=61))                            # a loaf
    for (x, y, r, h) in ((0.22, -0.05, 0.16, 0.22), (0.56, 0.08, 0.12, 0.17)):                         # iron pots
        ps.append(lathe(IRON, [(T, r * 0.7), (T + h * 0.3, r), (T + h * 0.8, r), (T + h, r * 0.85)], 10, c=(x, y, 0), grain=0))
        ps += ring(IRON, [(T + h - 0.02, r * 0.88), (T + h + 0.02, r * 0.88)], 0.03, 10, c=(x, y, 0), grain=0)
    ps += [lathe('dirt.302', [(T + 0.20, 0.13), (T + 0.21, 0.13)], 10, c=(0.22, -0.05, 0), grain=0)]   # broth in the big one
    ps += [stick('wood', (0.22, -0.05, T + 0.12), (0.10, -0.22, T + 0.46), 0.035)]                     # the ladle's handle out of it
    ps += [lathe(WICKER, [(0.0, 0.16), (0.20, 0.20)], 8, c=(0.30, 0.0, 0.0)), *bumps('gold', [(0.28, 0.04, 0.17), (0.34, -0.06, 0.17), (0.24, -0.07, 0.17)], r=0.05)]   # onions
    ps += [lathe(STAVE, [(0.0, 0.13), (0.28, 0.15)], 8, c=(-0.40, 0.06, 0)), lathe(WATER, [(0.22, 0.135), (0.24, 0.135)], 8, c=(-0.40, 0.06, 0), grain=0)]   # bucket
    return ps

def water_butt():
    """g: a water butt on a stand: a lidded barrel (barrel_a) raised on a timber cradle at 0.42, a tap at the front
    over a bucket, a tin dipper hung on its hoop."""
    Z = 0.42
    ps = [(TIMBER, (-0.38, -0.36, 0.0), (-0.28, 0.36, Z), None), (TIMBER, (0.28, -0.36, 0.0), (0.38, 0.36, Z), None),
          (TIMBER, (-0.40, -0.40, Z - 0.08), (0.40, -0.30, Z), 'x'), (TIMBER, (-0.40, 0.30, Z - 0.08), (0.40, 0.40, Z), 'x'),
          (TIMBER, (-0.28, -0.04, 0.10), (0.28, 0.04, 0.18), 'x')]
    ps += shift(barrel(), 0, 0, Z)
    ps += [(IRON, (-0.03, 0.27, Z + 0.10), (0.03, 0.40, Z + 0.15), 'y'), (IRON, (-0.035, 0.36, Z + 0.03), (0.035, 0.42, Z + 0.15), None),   # the tap
           (TIMBER, (-0.05, 0.33, Z + 0.15), (0.05, 0.37, Z + 0.21), None)]
    ps += [lathe(STAVE, [(0.0, 0.13), (0.26, 0.15)], 8, c=(0.0, 0.40, 0)), lathe(WATER, [(0.20, 0.135), (0.22, 0.135)], 8, c=(0.0, 0.40, 0), grain=0)]   # bucket under it
    ps += [stick('steel.001', (0.34, 0.06, Z + 0.68), (0.37, 0.10, Z + 0.40), 0.04), lathe('steel.001', [(0.0, 0.07), (0.09, 0.08)], 8, c=(0.39, 0.12, Z + 0.30), grain=0)]   # dipper
    return ps

def company_standard():
    """h: the company standard: a tall staff on a cross foot weighted with stones, a crossbar carrying a hanging
    banner of one plain red field with a cream border and a swallowtail, a gilt finial; tassels at the crossbar ends.
    No emblem."""
    ps = [(TIMBER, (-0.45, -0.06, 0.0), (0.45, 0.06, 0.10), 'x'), (TIMBER, (-0.06, -0.45, 0.0), (0.06, 0.45, 0.10), 'y')]
    for i, (x, y) in enumerate(((0.32, 0.12), (-0.30, -0.14), (0.14, -0.32), (-0.16, 0.30))):
        ps.append(blobp(STONE, (x, y, 0.13), 0.09, sq=0.7, seed=71 + i))
    for sx in (-1, 1): ps.append(stick(TIMBER, (sx * 0.40, 0.0, 0.10), (sx * 0.04, 0.0, 0.50), 0.05))
    ps.append(lathe(TIMBER, [(0.10, 0.045), (2.90, 0.04)], 8, grain=3))
    ps += [lathe('gold', [(2.88, 0.06), (2.94, 0.075), (3.08, 0.0)], 8, grain=0), lathe('gold', [(2.82, 0.055), (2.88, 0.055)], 8, grain=0)]
    ps.append((TIMBER, (-0.42, 0.02, 2.62), (0.42, 0.08, 2.70), 'x'))                                    # the crossbar in front of the staff
    yf = 0.085
    # the banner: cream border, red field, a swallowtail at the foot
    ps.append(hull('bone.301', [(x, y, z) for y in (yf, yf + 0.03) for x, z in ((-0.40, 2.62), (0.40, 2.62), (0.40, 1.80), (-0.40, 1.80))]))
    for sx in (-1, 1):
        ps.append(hull('bone.301', [(x, y, z) for y in (yf, yf + 0.03) for x, z in ((sx * 0.40, 1.80), (0.0, 1.80), (0.0, 1.66), (sx * 0.40, 1.42))]))
        ps.append(hull('red.301', [(x, y, z) for y in (yf + 0.02, yf + 0.045) for x, z in ((sx * 0.33, 1.80), (0.0, 1.80), (0.0, 1.74), (sx * 0.33, 1.55))]))
        ps += [lathe('gold', [(2.48, 0.025), (2.60, 0.025)], 6, c=(sx * 0.43, 0.05, 0), grain=0), lathe('gold', [(2.40, 0.04), (2.48, 0.03)], 6, c=(sx * 0.43, 0.05, 0), grain=0)]
    for y0, y1 in ((yf + 0.02, yf + 0.045), (yf - 0.015, yf + 0.01)):                                 # the field, on both faces
        ps.append(hull('red.301', [(x, y, z) for y in (y0, y1) for x, z in ((-0.33, 2.55), (0.33, 2.55), (0.33, 1.80), (-0.33, 1.80))]))
    for sx in (-1, 1):
        ps.append(hull('red.301', [(x, y, z) for y in (yf - 0.015, yf + 0.01) for x, z in ((sx * 0.33, 1.80), (0.0, 1.80), (0.0, 1.74), (sx * 0.33, 1.55))]))
    return ps

# ---------------------------------------------------------------- the woodcutter's block (request chopping_block_a, sandbox-forest)
def billet(x, y, yaw, L=0.34, r=0.10, a0=0.0, mat=None):
    """A split quarter of a log lying on the ground along its yaw: a sector of a disc (apex and a 90 degree arc),
    rolled by a0, dropped so its lowest point rests at z = 0."""
    sec = [(0.0, 0.0)] + [(r * math.cos(a0 + math.pi / 2 * k / 3), r * math.sin(a0 + math.pi / 2 * k / 3)) for k in range(4)]
    w0 = min(w for _, w in sec)
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    pts = [(x + u * c - v * s, y + u * s + v * c, w - w0) for u in (-L / 2, L / 2) for v, w in sec]
    return hull(mat or ENDG, pts, 1 if abs(c) >= abs(s) else 2)

def chopping_block():
    """A woodcutter's block, 1.0 x 1.0, 0.85 to the axe handle: a squat elm stump with a root flare, its top sawn flat,
    an axe bitten into the top, split billets thrown round it, one more stood on end waiting, and chips."""
    T = 0.46
    ps = [lathe(TIMBER, [(0.0, 0.33), (0.05, 0.30), (0.14, 0.265), (T - 0.01, 0.255)], 9, grain=3),
          lathe(ENDG, [(T - 0.012, 0.24), (T + 0.004, 0.24)], 9, grain=0)]                             # the sawn top
    for i, a in enumerate((20, 95, 170, 250, 315)):   # roots, humped out of the flare into the ground
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        ps.append(hull(TIMBER, [(0.22 * ca - w * sa, 0.22 * sa + w * ca, 0.0) for w in (-0.07, 0.07)]
                               + [(0.44 * ca - w * sa, 0.44 * sa + w * ca, 0.0) for w in (-0.04, 0.04)]
                               + [(0.24 * ca, 0.24 * sa, 0.16), (0.42 * ca, 0.42 * sa, 0.035)]))
    # the axe, bitten into the top toward -X, its haft rising toward +X
    ps += [hull(IRON, [(xx, yy, zz) for yy in (-0.035, 0.035) for xx, zz in ((-0.10, 0.60), (0.03, 0.60))]
                      + [(xx, yy, zz) for yy in (-0.012, 0.012) for xx, zz in ((-0.15, T - 0.05), (0.06, T - 0.05))]),
           stick(TIMBER, (-0.02, 0.0, 0.56), (0.42, 0.0, 0.82), 0.065)]
    # one billet stood on end, waiting, between two roots
    bx, by = 0.36 * math.cos(math.radians(57)), 0.36 * math.sin(math.radians(57))
    ps.append(hull(ENDG, [(bx + v, by + w, zz) for zz in (0.0, 0.34) for v, w in ((0, 0), (0.14, 0), (0.12, 0.07), (0.07, 0.12), (0, 0.14))]))
    # split billets thrown round the block, in the gaps between the roots
    for a, rr, yaw, a0 in ((132, 0.36, 40, 0.3), (212, 0.37, 120, 2.0), (278, 0.37, 10, 3.7), (330, 0.35, 150, 1.1), (172, 0.37, 85, 4.4)):
        ps.append(billet(rr * math.cos(math.radians(a)), rr * math.sin(math.radians(a)), yaw, 0.36, 0.12, a0=a0))
    for i, (x, y) in enumerate(((0.10, -0.38), (-0.30, 0.38), (0.38, 0.22), (-0.42, -0.32), (0.02, -0.46))):   # chips
        ps.append(blobp(ENDG, (x, y, 0.012), 0.045, sq=0.25, n=6, seed=90 + i))
    return ps


# ---------------------------------------------------------------- the free bollard (request bollard_a, sandbox-harbour-dock)
# A mooring bollard to stand on a quay top or a dock, so a quay without edge_quay_b's built-in one still reads as a
# mooring. a: cast iron with a rope looped on its neck, running off toward the water (+Y, glTF -Z); b: the same, bare;
# c: a stout timber post, iron-banded. Each about 0.4 x 0.4 x 0.7.
BOLLARD = [(0.0, 0.20), (0.05, 0.20), (0.06, 0.15), (0.26, 0.13), (0.42, 0.105)]   # flange and the body to the waist
BOLLARD_HEAD = [(0.42, 0.105), (0.50, 0.19), (0.57, 0.20), (0.62, 0.17), (0.66, 0.11)]   # the flared head and its dome
def bollard(kind):
    if kind == 'timber':
        ps = [lathe(TIMBER, [(0.0, 0.16), (0.62, 0.15)], 8, grain=3),
              lathe(ENDG, [(0.62, 0.15), (0.66, 0.12), (0.69, 0.06)], 8, grain=0),                   # a sawn, chamfered top
              lathe(IRON, [(0.46, 0.165), (0.52, 0.165)], 8, grain=0),                               # an iron band
              lathe('stone.001', [(0.0, 0.20), (0.06, 0.19)], 8, grain=0)]                          # a stone it is socketed in
        return ps
    ps = [lathe(IRON, BOLLARD, 12, grain=0), lathe(IRON, BOLLARD_HEAD, 12, grain=0)]
    ps += [lathe(IRON, [(0.0, 0.04), (0.075, 0.035)], 6, c=(sx * 0.15, sy * 0.15, 0), grain=0)
           for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1))]                                     # bolt heads on the flange
    if kind == 'rope':
        ps += ring(NET, [(0.34, 0.17), (0.42, 0.155)], 0.05, 12, grain=0)                            # the loop round the neck
        ps += [stick(NET, (0.03, 0.15, 0.38), (0.06, 0.30, 0.12), 0.07),                            # the rope running off
               stick(NET, (0.06, 0.30, 0.12), (0.08, 0.40, 0.035), 0.07),
               stick(NET, (0.08, 0.40, 0.035), (0.09, 0.50, 0.035), 0.07)]                          # to the quay edge, toward the water
    return ps


# ---------------------------------------------------------------- cargo and luggage on the quay (request cargo_luggage_a)
# Four heaps to compose a busy harbour quay: the passengers' luggage, a cargo net of sacks (the derrick crane's
# load), barrels under a net, and a block of mixed crates with chalk marks. Built from hulls so parts can be turned.
CHALK, CORD = 'bone.303', TIMBER
def cl_box(mat, lo, hi, gr=1):
    return hull(mat, [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])], gr)
def cl_turn(ps, a, dx=0.0, dy=0.0, dz=0.0):
    """Turn parts a degrees about Z and move them; boxes become hulls."""
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); out = []
    for p in ps:
        if p[0] != 'hull': p = cl_box(p[0], p[1], p[2], {'x': 1, 'y': 2, 'z': 3}.get(p[3], 0))
        out.append(hull(p[1], [(x * ca - y * sa + dx, x * sa + y * ca + dy, z + dz) for x, y, z in p[2]], p[3]))
    return out
def cl_stick(mat, a, b, w=0.065, gr=1):
    d = [q - p for p, q in zip(a, b)]; L = math.sqrt(sum(c * c for c in d)); d = [c / L for c in d]
    u = (d[1], -d[0], 0.0) if abs(d[2]) < 0.99 else (1.0, 0.0, 0.0)
    n = math.hypot(u[0], u[1]) or 1.0; u = (u[0] / n, u[1] / n, 0.0)
    v = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0])
    return hull(mat, [tuple(p[i] + su * u[i] * w / 2 + sv * v[i] * w / 2 for i in range(3)) for p in (a, b) for su in (-1, 1) for sv in (-1, 1)], gr)

def trunk(L, W, H, body, dome=0.0, band=TIMBER):
    """A travelling trunk L x W x H along X: a box body, a flat or domed lid, two bands over it, iron corners,
    end handles and a brass lock plate on the front (+Y here, -Z in glTF)."""
    arc = [(y, H + dome * math.cos(math.asin(min(abs(y) / (W / 2), 1.0))) if dome else H) for y in [W / 2 * (k / 4.0) for k in range(-4, 5)]]
    ps = [cl_box(body, (-L / 2, -W / 2, 0.0), (L / 2, W / 2, H), 1)]
    if dome: ps.append(hull(body, [(x, y, z) for x in (-L / 2, L / 2) for y, z in arc] + [(x, y, H - 0.01) for x in (-L / 2, L / 2) for y in (-W / 2, W / 2)], 1))
    ps.append(cl_box('ink', (-L / 2 - 0.005, -W / 2 - 0.005, H - 0.035), (L / 2 + 0.005, W / 2 + 0.005, H - 0.015), 0))   # the lid's seam
    for x in (-L * 0.28, L * 0.28):
        ps.append(hull(band, [(x + d, y * 1.04 + (0.012 if y > 0 else -0.012), z + 0.012) for d in (-0.04, 0.04) for y, z in arc] +
                             [(x + d, sy * (W / 2 + 0.012), 0.0) for d in (-0.04, 0.04) for sy in (-1, 1)], 2))
    for sx in (-1, 1):
        for sy in (-1, 1):
            for z0, z1 in ((0.0, 0.07), (H - 0.07, H)):
                ps.append(cl_box(IRON, (sx * L / 2 - 0.05 * sx - 0.012, sy * W / 2 - 0.05 * sy - 0.012, z0), (sx * L / 2 + 0.012, sy * W / 2 + 0.012, z1), 0))
        ps.append(cl_box(IRON, (sx * (L / 2 + 0.035) - 0.02, -0.08, H * 0.55), (sx * (L / 2 + 0.035) + 0.02, 0.08, H * 0.55 + 0.05), 0))
    ps.append(cl_box('gold', (-0.05, W / 2, H - 0.12), (0.05, W / 2 + 0.015, H - 0.02), 0))
    return ps

def bundle(L, R, mat, cords=2):
    """A soft bundle rolled along X and tied with cord: an eight-sided roll a little squashed, cords round it."""
    ps = [lathe(mat, [(-L / 2, R * 0.75), (-L / 2 + 0.06, R), (L / 2 - 0.06, R * 0.96), (L / 2, R * 0.70)], 8, axis='x', c=(0, 0, R * 0.80), sx=1.0, sy=0.80, grain=1)]
    for k in range(cords):
        x = -L / 2 + L * (k + 1) / (cords + 1)
        ps.append(lathe(CORD, [(x - 0.025, R + 0.015), (x + 0.025, R + 0.015)], 8, axis='x', c=(0, 0, R * 0.80), sx=1.0, sy=0.82, grain=0))
    return ps

def cargo_luggage():
    """The passengers' luggage heaped on the quay, 1.5 x 1.0: a big plank trunk with a leather trunk on it,
    a domed chest-trunk, a cream bundle tied with cord, a carpet bag and a bedroll."""
    ps = cl_turn(trunk(0.92, 0.50, 0.46, STAVE), 6, -0.20, 0.20)
    ps += cl_turn(trunk(0.60, 0.38, 0.30, 'wood.304', band=IRON), -14, -0.24, 0.20, 0.46)
    ps += cl_turn(trunk(0.52, 0.36, 0.30, STAVE, dome=0.10, band=IRON), 78, 0.50, 0.22)
    ps += cl_turn(bundle(0.55, 0.16, 'bone.301'), -20, 0.32, -0.28)
    ps += cl_turn(sack('lying'), 160, -0.46, -0.24)
    ps += cl_turn(bundle(0.50, 0.11, 'blue.302', cords=2), 90, 0.10, -0.30, 0.0)
    return ps

NET_PROF = [(0.0, 0.80), (0.12, 1.0), (0.38, 1.0), (0.60, 0.84), (0.78, 0.56), (0.90, 0.28), (1.0, 0.06)]
def cargo_net():
    """A cargo net full of sacks, 1.2 x 1.0 and 0.85 high, lying on the quay as the crane set it down: the sacks
    bulge between the cords, a few tied ears poke out, and the net gathers at the top into an iron ring for the hook."""
    RX, RY, Hh = 0.60, 0.48, 0.80
    j = rnd(23)
    ps = [lathe(BURLAP, [(t * Hh, r) for t, r in NET_PROF], 10, sx=RX, sy=RY, grain=1)]
    # sacks bulging out between the cords
    for k in range(10):
        a = 2 * math.pi * (k + 0.5) / 10
        for t0, t1 in ((0.02, 0.38), (0.38, 0.72)):
            r0 = max(r for t, r in NET_PROF if t0 - 0.01 <= t <= t1 + 0.13)
            cx, cy = math.cos(a) * RX * r0 * 0.80, math.sin(a) * RY * r0 * 0.80
            zc = (t0 + t1) / 2 * Hh
            s = 0.16 + 0.04 * j()
            ps.append(lathe(BURLAP, [(zc - s * 0.9, s * 0.7), (zc, s), (zc + s * 0.9, s * 0.7)], 6, c=(cx, cy, 0), sx=1.0, sy=1.0, grain=0))
    for a, t in ((0.6, 0.66), (2.4, 0.70), (4.3, 0.62)):    # tied sack ears poking up through the meshes
        r = [rr for tt, rr in NET_PROF if tt >= t][0]
        x, y, z = math.cos(a) * RX * r * 0.9, math.sin(a) * RY * r * 0.9, t * Hh + 0.04
        ps += [lathe(CORD, [(z, 0.05), (z + 0.05, 0.05)], 6, c=(x, y, 0), grain=0), lathe(BURLAP, [(z + 0.04, 0.05), (z + 0.09, 0.09), (z + 0.12, 0.06)], 6, c=(x, y, 0), grain=0)]
    # the net: meridians up to the ring, three rings of mesh round it
    o = 1.07
    pt = lambda a, t: (math.cos(a) * RX * o * [r for (t0, r0), (t1, r1) in zip(NET_PROF, NET_PROF[1:]) if t0 <= t <= t1 for r in [r0 + (r1 - r0) * (t - t0) / (t1 - t0)]][0],
                       math.sin(a) * RY * o * [r for (t0, r0), (t1, r1) in zip(NET_PROF, NET_PROF[1:]) if t0 <= t <= t1 for r in [r0 + (r1 - r0) * (t - t0) / (t1 - t0)]][0], t * Hh + 0.01)
    top = (0.0, 0.0, Hh + 0.16)
    for k in range(10):
        a = 2 * math.pi * k / 10
        line = [pt(a, t) for t in (0.04, 0.20, 0.38, 0.55, 0.72, 0.86)] + [top]
        ps += [cl_stick(CORD, p, q) for p, q in zip(line, line[1:])]
    for t in (0.20, 0.45, 0.68):
        ring_ = [pt(2 * math.pi * (k + 0.5 * (t > 0.3)) / 10, t) for k in range(11)]
        ps += [cl_stick(CORD, p, q) for p, q in zip(ring_, ring_[1:])]
    ps.append(lathe(IRON, [(Hh + 0.14, 0.09), (Hh + 0.20, 0.09)], 8, grain=0))
    ps.append(hull(IRON, [(x, 0.0, Hh + 0.20 + z) for x, z in ((-0.09, 0.0), (0.09, 0.0), (-0.07, 0.14), (0.07, 0.14), (0.0, 0.20))] + [(0.0, d, Hh + 0.24) for d in (-0.02, 0.02)], 0))
    return ps

def cargo_barrels():
    """Four barrels stood together, 1.32 square, a net thrown over their tops and lashed down to the lower hoops."""
    ps = []
    for x in (-0.33, 0.33):
        for y in (-0.33, 0.33):
            ps += shift(barrel(), x, y)
    Z = 0.86
    for k, u in enumerate((-0.33, 0.33)):
        for ax in ('x', 'y'):
            a, b = ((-0.64, u, Z), (0.64, u, Z)) if ax == 'x' else ((u, -0.64, Z), (u, 0.64, Z))
            ps.append(cl_stick(CORD, a, b))
            for e in (a, b):   # down the sides to the lower hoop
                out = [c * 1.02 for c in e[:2]]
                ps.append(cl_stick(CORD, e, (out[0] * 1.0, out[1] * 1.0, 0.55)))
                ps.append(cl_stick(CORD, (out[0], out[1], 0.55), (e[0] * 0.98, e[1] * 0.98, 0.20)))
    for sx in (-1, 1):   # the lashing round the lower hoops
        ps.append(cl_stick(CORD, (sx * 0.66, -0.66, 0.20), (sx * 0.66, 0.66, 0.20)))
        ps.append(cl_stick(CORD, (-0.66, sx * 0.66, 0.20), (0.66, sx * 0.66, 0.20)))
    return ps

def chalk(face, marks):
    """Chalk marks on a crate face. face: (axis, plane coord, sign); marks: strokes ((u0, z0), (u1, z1)) in that face."""
    ax, c, s = face; out = []
    for (u0, z0), (u1, z1) in marks:
        f = lambda u, z: (c + s * 0.012, u, z) if ax == 'x' else (u, c + s * 0.012, z)
        out.append(cl_stick(CHALK, f(u0, z0), f(u1, z1), 0.06, 0))
    return out
def cargo_crates():
    """A block of mixed crates 1.5 x 1.0, two high at one end: a big crate with a smaller one on it, a long crate,
    two small ones in front; chalked with a cross, a ring, tallies and an arrow."""
    ps = shift(crate(0.30, 0.30, 0.60), -0.42, 0.16) + shift(crate(0.27, 0.22, 0.42), -0.40, 0.18, 0.60)
    ps += shift(crate(0.30, 0.22, 0.48), 0.38, 0.24) + shift(crate(0.20, 0.18, 0.38), 0.18, -0.29) + shift(crate(0.18, 0.17, 0.34), 0.56, -0.28)
    ring_ = [(0.04 + 0.09 * math.cos(2 * math.pi * k / 7), 0.19 + 0.09 * math.sin(2 * math.pi * k / 7)) for k in range(8)]
    ps += chalk(('y', 0.16 - 0.30, -1), [((-0.56, 0.18), (-0.30, 0.44)), ((-0.56, 0.44), (-0.30, 0.18))])        # a cross on the big crate's front
    ps += chalk(('y', 0.18 - 0.22, -1), [((-0.50 + 0.07 * k, 0.70), (-0.50 + 0.07 * k, 0.88)) for k in range(4)] + [((-0.53, 0.72), (-0.27, 0.86))])   # a tally gate
    ps += chalk(('y', -0.29 - 0.18, -1), [((0.18 + a - 0.04, z), (0.18 + b - 0.04, w)) for (a, z), (b, w) in zip(ring_, ring_[1:])])   # a ring
    ps += chalk(('x', 0.38 + 0.30, 1), [((0.10, 0.22), (0.38, 0.22)), ((0.38, 0.22), (0.30, 0.30)), ((0.38, 0.22), (0.30, 0.14))])   # an arrow
    ps += chalk(('x', -0.42 - 0.30, -1), [((0.02, 0.20), (0.30, 0.42)), ((0.02, 0.42), (0.30, 0.20))])
    return ps


# ---- big quay stacks (request cargo_stack_large_a): the concept's loaded quay, 2-3 across each, built from
# the family's own crate, barrel, sack and chest parts. a: crates three high under a net; b: barrels on their sides
# in a pyramid; c: sacks heaped on a pallet; d: chests and corded bales.
def cs_move(ps, dx=0.0, dy=0.0, dz=0.0):
    """shift() that also takes the chest's extruded parts (ext: poly in (y, z), run along X)."""
    out = []
    for p in ps:
        if p[0] == 'ext': out.append(('ext', p[1], [(y + dy, z + dz) for y, z in p[2]], p[3] + dx, p[4] + dx) + tuple(p[5:]))
        else: out += shift([p], dx, dy, dz)
    return out

def cs_net(boxes, lines_x, lines_y, lift=0.03):
    """A cargo net thrown over a block of boxes [(x0, y0, x1, y1, top)]: cords along X at each y in lines_x and along
    Y at each x in lines_y, each following the block's stepped profile (up the faces, over the tops) to the ground."""
    def prof(along, fixed, axis):
        edges = sorted({b[0] if axis == 'x' else b[1] for b in boxes} | {b[2] if axis == 'x' else b[3] for b in boxes})
        def h(u):
            hs = [b[4] for b in boxes if (b[0] <= u <= b[2] and b[1] <= fixed <= b[3]) if axis == 'x'] if axis == 'x' else \
                 [b[4] for b in boxes if (b[1] <= u <= b[3] and b[0] <= fixed <= b[2])]
            return max(hs) if hs else 0.0
        pts = []
        for e0, e1 in zip(edges, edges[1:]):
            hz = h((e0 + e1) / 2)
            if hz <= 0: continue
            pts += [(e0 - lift, hz + lift), (e1 + lift, hz + lift)]
        if not pts: return []
        pts = [(pts[0][0] - 0.02, 0.04)] + pts + [(pts[-1][0] + 0.02, 0.04)]
        q = [pts[0]]
        for a in pts[1:]:
            if abs(a[0] - q[-1][0]) > 0.01 or abs(a[1] - q[-1][1]) > 0.01: q.append(a)
        P3 = (lambda u, z: (u, fixed, z)) if axis == 'x' else (lambda u, z: (fixed, u, z))
        return [cl_stick(BURLAP, P3(*a), P3(*b), 0.065) for a, b in zip(q, q[1:])]   # pale hemp, so it reads over the crates
    ps = []
    for y in lines_x: ps += prof(None, y, 'x')
    for x in lines_y: ps += prof(None, x, 'y')
    return ps

def cargo_stack_crates():
    """a: crates three high, 2.3 x 1.6 and 2.0 to the top crate, a net thrown over the top two courses and lashed down
    the faces, a hook ring on top; a few crates stood loose at its foot."""
    C = []   # (cx, cy, z0, hx, hy, h)
    for x in (-0.74, 0.0, 0.74):
        for y in (-0.40, 0.40): C.append((x, y, 0.0, 0.34, 0.36, 0.66))
    for x, y, hx in ((-0.37, -0.40, 0.33), (0.37, -0.40, 0.33), (-0.40, 0.40, 0.30), (0.40, 0.40, 0.33)): C.append((x, y, 0.66, hx, 0.35, 0.64))
    C += [(-0.20, 0.02, 1.30, 0.32, 0.34, 0.58), (0.40, 0.10, 1.30, 0.22, 0.22, 0.44)]
    ps = []
    for cx, cy, z0, hx, hy, h in C: ps += shift(crate(hx, hy, h), cx, cy, z0)
    ps += shift(crate(0.21, 0.21, 0.42), 1.36, -0.55) + cl_turn(crate(0.24, 0.20, 0.40), 18, -1.30, 0.50)
    boxes = [(cx - hx - 0.02, cy - hy - 0.02, cx + hx + 0.02, cy + hy + 0.02, z0 + h) for cx, cy, z0, hx, hy, h in C]
    ps += cs_net(boxes, (-0.62, -0.20, 0.22, 0.62), (-0.95, -0.50, -0.05, 0.40, 0.85))
    top = max(b[4] for b in boxes)
    ps.append(lathe(IRON, [(top + 0.06, 0.08), (top + 0.11, 0.08)], 8, c=(-0.20, 0.02, 0), grain=0))
    ps += chalk(('y', 0.40 + 0.38, 1), [((-0.95, 0.20), (-0.55, 0.46)), ((-0.95, 0.46), (-0.55, 0.20))])
    ps += chalk(('y', 0.40 + 0.38, 1), [((0.52 + 0.08 * k, 0.86), (0.52 + 0.08 * k, 1.06)) for k in range(4)] + [((0.48, 0.88), (0.80, 1.04))])
    return ps

def barrel_side():
    """barrel_lying_a without its chocks: for stacking."""
    return barrel_lying()[:-4]

def cargo_stack_barrels():
    """b: barrels on their sides in a pyramid, two deep end to end: three, two, one; skids under the bottom course
    and chocks at its ends, 1.8 x 2.0 and 1.65 high; one barrel stood on end beside it."""
    cz = 0.33 * math.cos(math.radians(22.5)); D = 0.67; ps = []
    rows = [(cz, (-D, 0.0, D)), (cz + D * math.sin(math.radians(60)), (-D / 2, D / 2)), (cz + 2 * D * math.sin(math.radians(60)), (0.0,))]
    for z, ys in rows:
        for y in ys:
            for x in (-0.45, 0.45):
                ps += cl_turn(shift(barrel_side(), 0, 0, z - cz), 180 if (x > 0) == (y > 0.1) else 0, x, y)
    for x in (-0.62, 0.62):
        ps.append((TIMBER, (x - 0.06, -1.05, 0.0), (x + 0.06, 1.05, 0.06), 'y'))       # skids
        for s in (-1, 1):
            ps.append(hull(TIMBER, [(x - 0.06, s * 0.98, 0.06), (x + 0.06, s * 0.98, 0.06), (x - 0.06, s * 1.12, 0.06), (x + 0.06, s * 1.12, 0.06),
                                    (x - 0.06, s * 1.12, 0.20), (x + 0.06, s * 1.12, 0.20)], 1))
    ps += shift(barrel(), 1.30, -0.60)
    return ps

def pallet(hx, hy):
    """A plank pallet: three bearers along Y, deck boards along X with gaps."""
    ps = [(TIMBER, (x - 0.06, -hy, 0.0), (x + 0.06, hy, 0.08), 'y') for x in (-hx + 0.08, 0.0, hx - 0.08)]
    n = int(round(2 * hy / 0.22)); w = 2 * hy / n
    ps += [(STAVE, (-hx, -hy + i * w + 0.015, 0.08), (hx, -hy + (i + 1) * w - 0.015, 0.13), 'x') for i in range(n)]
    return ps

def cargo_stack_sacks():
    """c: sacks heaped on a pallet 1.6 x 1.2, laid in courses turned each way like bricks, four high and drawing in,
    two stood tied on top; a slumped sack and a lying one at its foot."""
    j = rnd(204); ps = pallet(0.80, 0.60); z = 0.13; dz = 0.235
    courses = [(0, [(-0.38, -0.30), (0.38, -0.30), (-0.38, 0.30), (0.38, 0.30)]),
               (90, [(-0.52, 0.0), (0.0, 0.02), (0.52, 0.0)]),
               (0, [(-0.32, -0.26), (0.36, -0.24), (-0.30, 0.28), (0.34, 0.26)]),
               (90, [(-0.27, 0.0), (0.27, 0.03)])]
    for k, (a, spots) in enumerate(courses):
        for i, (x, y) in enumerate(spots):
            ps += cl_turn(sack('lying'), a + (180 if (i + k) % 2 else 0) + 10 * (j() - 0.5), x, y, z + k * dz)
    top = z + len(courses) * dz
    ps += shift(sack('tied'), -0.18, 0.05, top - 0.03) + cl_turn(sack('tied'), 40, 0.26, -0.08, top - 0.03)
    ps += cl_turn(sack('slumped'), 200, 1.05, 0.35) + cl_turn(sack('lying'), 75, -1.02, -0.30)
    return ps

def bale(L, W, H, mat=BURLAP):
    """A corded bale of cloth or wool wrapped in sacking: a box with its edges rounded off, two cords round it."""
    c = 0.06
    pts = [(sx * (L / 2 - (c if e == 0 else 0)), sy * (W / 2 - (c if e == 1 else 0)), z) for sx in (-1, 1) for sy in (-1, 1) for e in (0, 1) for z in (c, H - c)]
    pts += [(sx * (L / 2 - c), sy * (W / 2 - c), z) for sx in (-1, 1) for sy in (-1, 1) for z in (0.0, H)]
    ps = [hull(mat, pts)]
    for x in (-L / 4, L / 4):
        ps += [(CORD, (x - 0.03, -W / 2 - 0.012, 0.03), (x + 0.03, W / 2 + 0.012, H + 0.012), None)]
    return ps

def cargo_stack_chests():
    """d: chests and corded bales, 2.2 x 1.4: two big bales side by side with a chest and a bale on them, a small bale
    on top; a chest and a bale at the foot."""
    ps = cl_turn(bale(1.00, 0.70, 0.62), 3, -0.55, 0.20) + cl_turn(bale(1.00, 0.70, 0.62), -4, 0.52, 0.18)
    ps += cs_move(chest(False), -0.50, 0.12, 0.62)
    ps += cl_turn(bale(0.80, 0.60, 0.50), 8, 0.50, 0.20, 0.62)
    ps += cl_turn(bale(0.62, 0.46, 0.40, 'bone.301'), -12, 0.42, 0.22, 1.12)
    ps += cs_move(chest(False), 0.10, -0.62)
    ps += cl_turn(bale(0.70, 0.50, 0.46), 70, -1.05, -0.50)
    return ps

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'trades.py')).read())   # the trade yards (trades.py)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'life.py')).read())   # torches, animals, market extras, road furniture (life.py)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'square.py')).read())   # a square's bollards and chain (square.py)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'capstan.py')).read())   # the harbour capstan (capstan.py)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'market.py')).read())   # the market district's stalls and clutter (market.py)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'salvage.py')).read())   # the Strand's anchors, chain, ship timbers, figurehead (salvage.py)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fishery.py')).read())   # the Strand fishery's salting trough and eel basket (fishery.py)

def build():
    ps = []
    B = lambda name, parts: ps.append(P(name, parts))
    B('barrel_a', barrel())
    B('barrel_open_a', barrel(top='open'))
    B('barrel_apples_a', barrel(top='apples'))
    B('barrel_small_a', barrel(k=0.66))
    B('barrel_lying_a', barrel_lying())
    B('barrel_broken_a', barrel(top='broken', tops=[0.84, 0.58, 0.44, 0.70, 0.80, 0.50, 0.30, 0.64])
      + [(STAVE, (0.30, -0.36, 0.0), (0.92, -0.26, 0.06), 'x'), (STAVE, (-0.18, 0.34, 0.0), (-0.08, 0.86, 0.06), 'y')])
    B('crate_a', crate())
    B('crate_small_a', crate(0.21, 0.21, 0.42))
    B('crate_long_a', crate(0.48, 0.24, 0.45))
    B('crate_open_a', crate(wall=0.05))
    B('crate_apples_a', crate(wall=0.05, fill='apples'))
    B('crate_shallow_a', crate(0.34, 0.20, 0.26, wall=0.04))
    B('crate_shallow_apples_a', crate(0.34, 0.20, 0.26, 'apples', 0.04))
    B('crate_shallow_cabbages_a', crate(0.34, 0.20, 0.26, 'cabbages', 0.04))
    B('sack_a', sack('tied'))
    B('sack_slumped_a', sack('slumped'))
    B('sack_open_a', sack('open'))
    B('sack_lying_a', sack('lying'))
    B('basket_a', basket())
    B('basket_apples_a', basket('apples'))
    B('basket_tall_a', basket(tall=True))
    B('pot_a', pot())
    B('pot_small_a', pot(small=True))
    B('pot_broken_a', pot(broken=True))
    B('bucket_a', bucket())
    B('bucket_water_a', bucket(water=True))
    B('cart_a', cart())
    B('cart_load_sacks_a', shift(sack('lying'), -0.05, -0.18, 0.575) + shift(sack('lying'), 0.40, 0.16, 0.575) + shift(sack('tied'), 0.62, -0.18, 0.575)
      + shift(sack('slumped'), -0.20, 0.18, 0.575))
    B('cart_load_hay_a', [hull(FILL['hay'], [(-0.42, -0.38, 0.57), (0.92, -0.38, 0.57), (-0.42, 0.38, 0.57), (0.92, 0.38, 0.57),
                                             (-0.50, -0.46, 0.95), (1.00, -0.46, 0.95), (-0.50, 0.46, 0.95), (1.00, 0.46, 0.95),
                                             (-0.30, -0.30, 1.18), (0.80, -0.28, 1.18), (-0.25, 0.30, 1.16), (0.84, 0.26, 1.20), (0.25, 0.0, 1.30)], 1)])
    B('cart_barrow_a', barrow())
    B('ox_cart_a', ox_cart()); B('ox_cart_b', ox_cart() + ox_cart_load())
    B('wagon_four_a', wagon_four()); B('wagon_four_b', wagon_four() + wagon_four_load())
    B('stall_frame_a', stall_frame())
    B('stall_cloth_red_a', stall_cloth('red'))
    B('stall_cloth_blue_a', stall_cloth('blue'))
    B('stall_goods_produce_a', stall_goods('produce'))
    B('stall_goods_pots_a', stall_goods('pots'))
    B('well_base_a', well_base())
    B('well_frame_a', well_frame())
    B('well_bucket_a', well_bucket())
    B('well_cover_a', well_cover())
    B('stool_a', stool('round'))
    B('stool_square_a', stool('square'))
    B('trough_a', trough('water'))
    B('trough_hay_a', trough('hay'))
    B('chest_a', chest(False))
    B('chest_open_a', chest(True))
    B('table_a', table())
    B('lamppost_a', lamppost('iron')); B('lamppost_b', lamppost('wood')); B('lamppost_c', lamppost('double'))
    B('lamppost_arch_a', lamppost_arch())
    B('lamppost_newel_a', lamppost_newel('pier')); B('lamppost_newel_iron_a', lamppost_newel('iron'))
    B('signpost_a', signpost(['+x', '-y'])); B('signpost_b', signpost(['+x', '-x', '+y'])); B('signpost_c', signpost(['+x', '+y', '-x', '-y'])); B('signpost_old_a', signpost_old())
    B('noticeboard_a', noticeboard('roofed')); B('noticeboard_b', noticeboard('small'))
    B('noticeboard_guild_a', noticeboard_guild('pent')); B('noticeboard_guild_b', noticeboard_guild('double'))
    B('pump_a', pump('iron')); B('pump_b', pump('wood'))
    B('fountain_a', fountain('large')); B('fountain_b', fountain('small')); B('marketcross_a', market_cross())
    B('hitching_post_a', hitching('post')); B('hitching_rail_a', hitching('rail')); B('hitching_rail_b', hitching('trough'))
    B('pole_a', pole('plain')); B('pole_b', pole('maypole'))
    B('post_crown_a', crown_post())
    B('scarecrow_a', scarecrow('blue.302', 0.0)); B('scarecrow_b', scarecrow('red.301', 0.06))
    B('beehive_a', beehive('single')); B('beehive_b', beehive('bench'))
    B('coop_a', coop('hut')); B('coop_b', coop('ark')); B('chickens_a', chicken(0, 0, 0) + chicken(0.35, 0.25, 140, 'gold') + chicken(-0.3, 0.3, 260))
    B('haystack_a', haystack('rick')); B('haystack_b', haystack('loaf'))
    B('woodshed_a', woodshed('long')); B('woodshed_b', woodshed('short'))
    B('chopping_block_a', chopping_block())
    B('anvil_a', anvil()); B('forge_a', forge()); B('quench_tub_a', quench_tub()); B('tool_rack_a', tool_rack()); B('grindstone_a', grindstone())
    B('training_dummy_a', dummy('plain')); B('training_dummy_b', dummy('quintain')); B('weapon_rack_a', weapon_rack('rack')); B('weapon_rack_b', weapon_rack('barrel'))
    B('archery_butt_a', archery_butt('boss')); B('archery_butt_b', archery_butt('turf'))
    B('wheel_spare_a', spare_wheels('standing')); B('wheel_spare_b', spare_wheels('flat'))
    B('sawhorse_a', sawhorse('log')); B('sawhorse_b', sawhorse('plank'))
    B('cat_sitting_a', cat('sitting')); B('cat_lying_a', cat('lying', GREY)); B('dog_lying_a', dog())
    B('pig_pen_a', pig_pen()); B('geese_a', goose(0, 0, 10) + goose(0.45, 0.30, 150) + goose(-0.35, 0.40, 300)); B('horse_a', horse()); B('pigeons_a', pigeons()); B('gulls_a', gulls()); B('cow_a', cow()); B('sheep_flock_a', sheep_flock())
    B('ox_a', ox('stand', BROWN)); B('ox_b', ox('graze', DUN)); B('ox_c', ox('lie', BROWN)); B('ox_yoke_pair_a', ox_yoke_pair())
    B('rabbits_a', rabbits()); B('rabbit_warren_a', warren())
    B('net_rack_a', net_rack()); B('net_heap_a', net_heap()); B('crane_quay_a', quay_crane()); B('rope_coil_a', rope_coil()); B('bollard_a', bollard('rope')); B('bollard_b', bollard('iron')); B('bollard_c', bollard('timber')); B('creels_a', creels()); B('oars_a', oars())
    B('hide_frame_a', hide_frame('stand')); B('hide_frame_b', hide_frame('lean')); B('tanning_vat_a', tanning_vat())
    B('stall_trestle_a', stall_trestle('red')); B('stall_trestle_b', stall_trestle('blue'))
    B('goods_spill_a', spill('crates')); B('goods_spill_b', spill('sacks'))
    B('well_canopy_a', well_canopy())
    B('stocks_a', stocks('stocks')); B('pillory_a', stocks('pillory'))
    B('tavern_table_a', tavern_table('long')); B('tavern_table_b', tavern_table('barrel'))
    B('flagpole_a', flagpole('flag')); B('flagpole_b', flagpole('banner'))
    B('statue_a', statue('figure')); B('statue_b', statue('urn'))
    B('statue_column_a', statue_column())
    B('fountain_c', fountain_tiered()); B('trough_horse_a', trough_horse()); B('wash_basin_a', wash_basin())
    B('stall_goods_harvest_a', goods('harvest')); B('stall_goods_flowers_a', goods('flowers'))
    B('alchemy_bench_a', alchemy_bench()); B('cauldron_a', cauldron())
    B('camp_hearth_a', camp_hearth()); B('camp_hearth_b', camp_hearth(lit=False))
    B('camp_oven_a', camp_oven())
    B('armour_stand_a', armour_stand_cross('mail')); B('armour_stand_b', armour_stand_cross('jack'))
    B('brazier_a', brazier())
    B('boat_fishing_a', fishing_boat()); B('boat_upturned_a', upturned_boat()); B('boat_landing_a', landing_boat()); B('boat_wreck_a', wreck())
    B('boat_canopy_a', canopy_boat()); B('boat_canopy_cloth_a', canopy_cloth())
    B('washing_stone_a', washing_stone())
    B('stall_double_a', stall_double('red')); B('stall_double_b', stall_double('blue'))
    B('stall_run_l', stall_run('red', 'end', 'half')); B('stall_run_r', stall_run('red', 'half', 'end'))
    B('stall_run_mid_a', stall_run('red', 'half', 'half')); B('stall_run_mid_b', stall_run('blue', 'half', 'half'))
    B('keeper_lamp_a', keeper_lamp(True)); B('keeper_lamp_b', keeper_lamp(False))
    B('stall_goods_fish_a', goods('fish')); B('stall_goods_cloth_a', goods('cloth')); B('stall_goods_bread_a', goods('bread'))
    B('stall_goods_books_a', stall_books()); B('stall_goods_meat_a', stall_meat())
    B('shrine_wayside_a', shrine_wayside('plinth')); B('shrine_wayside_b', shrine_wayside('post'))
    B('planter_box_a', planter_box('flowers')); B('planter_box_b', planter_box('herbs'))
    B('urn_planted_a', urn_planted('mixed')); B('urn_planted_b', urn_planted('blue')); B('urn_planted_c', urn_planted('autumn'))
    B('awning_pole_a', awning_pole('red')); B('awning_pole_b', awning_pole('blue'))
    B('bench_free_a', bench_free()); B('bench_tree_ring_a', bench_tree_ring())
    B('parasol_table_a', parasol_table('red')); B('parasol_table_b', parasol_table('blue'))
    B('herb_rack_a', herb_rack())
    B('drying_rack_a', drying_rack())
    B('rug_a', rug()); B('cart_wreck_a', cart_wreck()); B('fire_ring_cold_a', fire_ring_cold())
    B('tent_a', tent('open')); B('tent_b', tent('closed')); B('tent_struck_a', tent_struck())
    B('tent_large_a', tent_large())
    B('mess_fly_a', mess_fly()); B('mess_fly_struck_a', mess_fly_struck())
    B('flotsam_a', flotsam()); B('flotsam_b', blanket_folded())
    B('boathook_rack_a', boathook_rack())
    B('camp_kit_a', bedrolls()); B('camp_kit_b', kit_bags()); B('camp_kit_c', shield_stack()); B('camp_kit_d', spear_tripod())
    B('camp_kit_e', armour_stand()); B('camp_kit_f', cook_table()); B('camp_kit_g', water_butt()); B('camp_kit_h', company_standard())
    B('peat_stack_a', peat_stack())
    B('cargo_luggage_a', cargo_luggage()); B('cargo_luggage_b', cargo_net()); B('cargo_luggage_c', cargo_barrels()); B('cargo_luggage_d', cargo_crates())
    B('cargo_stack_large_a', cargo_stack_crates()); B('cargo_stack_large_b', cargo_stack_barrels()); B('cargo_stack_large_c', cargo_stack_sacks()); B('cargo_stack_large_d', cargo_stack_chests())
    castle_props(B)
    trades_build(B)
    life_build(B)
    square_props_build(B)
    capstan_build(B)
    market_build(B)
    salvage_build(B)
    fishery_build(B)
    return ps

# ---------------------------------------------------------------- metadata
# Every piece: slot prop_ground, origin bottom centre at y = 0. size [width, height] and
# footprint [x, z extent] are measured from the mesh at build time. Hand-written here:
#   prop: the prop it is a state of; state; states (on the first piece of a prop) or variant_of;
#   attach: where a generator may put it; cluster: which groups it belongs in (cellar, market,
#   yard, well); top: the height another prop may stand on; stack: what it may stand on;
#   front: true if it faces -Z like a wall (turn it like a wall piece); set + note: pieces that
#   go together at one origin.
STREET = ['wall_base', 'beside_door', 'street', 'yard']
def meta():
    M = {}
    def add(names, prop, attach, cluster, **kw):
        for i, (n, state) in enumerate(names):
            m = dict(slot='prop_ground', origin='bottom centre', prop=prop, state=state, attach=attach, cluster=cluster)
            if i == 0: m['states'] = [x for x, _ in names]
            else: m['variant_of'] = names[0][0]
            m.update(kw.get(n, {}))
            M[n] = m
    STACKABLE = ['crate_a', 'crate_long_a', 'barrel_a', 'table_a', 'chest_a']
    add([('barrel_a', 'closed'), ('barrel_open_a', 'open'), ('barrel_apples_a', 'apples'), ('barrel_small_a', 'small'),
         ('barrel_lying_a', 'lying'), ('barrel_broken_a', 'broken')], 'barrel', STREET, ['cellar', 'yard', 'market'],
        barrel_a={'top': 0.80}, barrel_small_a={'top': 0.53, 'stack': {'on': STACKABLE}},
        barrel_apples_a={'cluster': ['market']}, barrel_lying_a={'attach': ['wall_base', 'yard'], 'note': 'Lies along X on two chocks.'},
        barrel_broken_a={'attach': ['yard', 'wall_base'], 'cluster': ['yard'], 'note': 'Two loose staves lie beside it.'})
    add([('crate_a', 'closed'), ('crate_small_a', 'small'), ('crate_long_a', 'long'), ('crate_open_a', 'open'), ('crate_apples_a', 'apples'),
         ('crate_shallow_a', 'shallow'), ('crate_shallow_apples_a', 'shallow apples'), ('crate_shallow_cabbages_a', 'shallow cabbages')],
        'crate', STREET, ['cellar', 'yard', 'market'],
        crate_a={'top': 0.595, 'stack': {'on': ['crate_a', 'crate_long_a']}},
        crate_small_a={'top': 0.415, 'stack': {'on': ['crate_a', 'crate_long_a', 'barrel_a', 'crate_small_a']}},
        crate_long_a={'top': 0.445, 'stack': {'on': ['crate_long_a']}},
        crate_open_a={'stack': {'on': ['crate_a', 'crate_long_a']}},
        crate_apples_a={'cluster': ['market'], 'stack': {'on': ['crate_a', 'crate_long_a']}},
        crate_shallow_a={'stack': {'on': STACKABLE + ['crate_small_a', 'crate_shallow_a']}, 'top': 0.255},
        crate_shallow_apples_a={'cluster': ['market'], 'attach': STREET + ['stall'], 'stack': {'on': STACKABLE + ['crate_shallow_a']}},
        crate_shallow_cabbages_a={'cluster': ['market'], 'attach': STREET + ['stall'], 'stack': {'on': STACKABLE + ['crate_shallow_a']}})
    add([('sack_a', 'tied'), ('sack_slumped_a', 'slumped'), ('sack_open_a', 'open'), ('sack_lying_a', 'lying')], 'sack', STREET,
        ['cellar', 'yard', 'market'], sack_lying_a={'stack': {'on': ['sack_lying_a', 'crate_a', 'crate_long_a']}, 'top': 0.24,
                                                     'note': 'Lies along X, the tied neck at +X.'},
        sack_open_a={'cluster': ['market']})
    add([('basket_a', 'empty'), ('basket_apples_a', 'apples'), ('basket_tall_a', 'tall')], 'basket', STREET + ['stall'], ['market', 'yard'],
        basket_a={'stack': {'on': STACKABLE}}, basket_apples_a={'stack': {'on': STACKABLE}})
    add([('pot_a', 'jar'), ('pot_small_a', 'small'), ('pot_broken_a', 'broken')], 'pot', STREET + ['stall'], ['market', 'yard'],
        pot_small_a={'stack': {'on': STACKABLE}}, pot_broken_a={'cluster': ['yard'], 'note': 'Three shards lie around it.'})
    add([('bucket_a', 'empty'), ('bucket_water_a', 'water')], 'bucket', STREET, ['yard', 'well'],
        bucket_a={'stack': {'on': STACKABLE}}, bucket_water_a={'stack': {'on': STACKABLE}})
    add([('cart_a', 'empty'), ('cart_load_sacks_a', 'sacks'), ('cart_load_hay_a', 'hay'), ('cart_barrow_a', 'barrow')], 'cart', ['street', 'yard'], ['yard', 'market'],
        cart_a={'front': True, 'set': ['cart_a', 'cart_load_sacks_a', 'cart_load_hay_a'],
                'note': 'Hand cart, long axis X, its side and wheel facing out. Place one load piece at the same origin to fill it, or none.'},
        cart_load_sacks_a={'slot': 'prop_ground', 'fits': 'cart_a', 'note': 'Goes on cart_a, same origin and turn.'},
        cart_load_hay_a={'slot': 'prop_ground', 'fits': 'cart_a', 'note': 'Goes on cart_a, same origin and turn.'},
        cart_barrow_a={'front': True, 'note': 'Wheelbarrow, wheel at +X. A piece on its own.'})
    add([('ox_cart_a', 'empty'), ('ox_cart_b', 'loaded')], 'ox_cart', ['street', 'yard', 'quay', 'road'], ['yard', 'quay', 'camp'],
        ox_cart_a={'front': True, 'origin': 'the ground under the axle; the bed runs along X, the pole out to +X (glTF)',
                   'decor': [{'name': 'yoke', 'at': g(OC_POLE, 0, OC_TIP), 'facing': [1, 0, 0], 'note': 'the pole tip: the pole point of ox_yoke_pair_a (its pole point here, the pair facing +X)'}],
                   'note': 'The convoy\'s ox-cart, 4.5 long and 1.9 across the wheel hubs: a plank bed 2.4 x 1.45 at 0.95 with rack sides (stakes, two side boards, a top rail) and a low tail board, two spoked wheels 1.36 across on an iron-capped axle, '
                           'and a pole out to +X (3.25 from the axle) with hounds bracing it and a ring at its tip for the yoke pin. The pole climbs to its tip 1.29 up, at the pole point of ox_yoke_pair_a; unhitched, it rests on a forked prop. Its side and wheel face out (-Z in glTF).'},
        ox_cart_b={'front': True, 'origin': 'the ground under the axle (as ox_cart_a)',
                   'decor': [{'name': 'yoke', 'at': g(OC_POLE, 0, OC_TIP), 'facing': [1, 0, 0]}],
                   'note': 'The cart loaded for the road west: three crates stacked at the front, sacks and a trunk amidships, and the back half heaped under a brown canvas tarp roped down to the rails, its skirt over the tail board. 2.1 tall. The cart Pell drives.'})
    add([('wagon_four_a', 'empty'), ('wagon_four_b', 'loaded')], 'wagon_four', ['street', 'yard', 'quay', 'road', 'field_track'], ['yard', 'quay', 'farm'],
        wagon_four_a={'front': True, 'trade': 'farm', 'origin': 'the ground under the middle of the bed; the bed runs along X, the pole out to +X (glTF)',
                      'decor': [{'name': 'yoke', 'at': g(WG_POLE, 0, WG_TIP), 'facing': [1, 0, 0], 'note': 'the pole tip: the pole point of ox_yoke_pair_a (its pole point here, the pair facing +X)'}],
                      'note': 'The island\'s four-wheeled farm wagon, 5.5 long with its pole and 1.9 across the hubs: a plank bed 3.1 x 1.25 at 1.05 with flared side boards on raves and stakes, a high head board and a low tail board. '
                              'Big rear wheels (1.24 across) and small front wheels (0.84) that lock under the bed, on a turning bolster with a round iron fifth wheel and a king pin, a reach joining the axles. '
                              'The pole runs from the front axle between hounds to its tip 1.29 up, at the pole point of ox_yoke_pair_a; unhitched, it rests on a forked prop. Its side and wheels face out (-Z in glTF).'},
        wagon_four_b={'front': True, 'trade': 'farm', 'origin': 'the ground under the middle of the bed (as wagon_four_a)',
                      'decor': [{'name': 'yoke', 'at': g(WG_POLE, 0, WG_TIP), 'facing': [1, 0, 0]}],
                      'note': 'The wagon loaded: two barrels and a keg standing at the head, a barrel lying on chocks, sacks piled lying and standing to the tail.'})
    add([('stall_frame_a', 'frame'), ('stall_cloth_red_a', 'red top'), ('stall_cloth_blue_a', 'blue top'),
         ('stall_goods_produce_a', 'produce'), ('stall_goods_pots_a', 'pots')], 'stall', ['street', 'wall_base'], ['market'],
        stall_frame_a={'front': True, 'counter': 1.0, 'set': ['stall_frame_a', 'stall_cloth_red_a | stall_cloth_blue_a', 'stall_goods_produce_a | stall_goods_pots_a'],
                       'note': 'One bay wide; the counter faces out. Place one cloth top and at most one goods piece at the same origin and turn. '
                               'The origin is the centre of the posts; the cloth overhangs 0.34 in front of the front posts.'},
        stall_cloth_red_a={'slot': 'prop_ground', 'fits': 'stall_frame_a', 'note': 'Goes on stall_frame_a, same origin and turn.'},
        stall_cloth_blue_a={'slot': 'prop_ground', 'fits': 'stall_frame_a', 'note': 'Goes on stall_frame_a, same origin and turn.'},
        stall_goods_produce_a={'slot': 'prop_ground', 'fits': 'stall_frame_a', 'note': 'Stands on the counter of stall_frame_a, same origin and turn.'},
        stall_goods_pots_a={'slot': 'prop_ground', 'fits': 'stall_frame_a', 'note': 'Stands on the counter of stall_frame_a, same origin and turn.'})
    add([('well_base_a', 'base'), ('well_frame_a', 'frame'), ('well_bucket_a', 'bucket'), ('well_cover_a', 'cover')], 'well', ['street', 'yard'], ['well'],
        well_base_a={'set': ['well_base_a', 'well_frame_a', 'well_bucket_a'], 'top': 0.82,
                     'note': 'A well is well_base_a with either well_frame_a + well_bucket_a (open well) or well_cover_a (covered), all at one origin.'},
        well_frame_a={'slot': 'prop_ground', 'fits': 'well_base_a', 'note': 'Goes over well_base_a, same origin. The winch runs along X.'},
        well_bucket_a={'slot': 'prop_ground', 'fits': 'well_frame_a', 'note': 'Hangs from the winch of well_frame_a, same origin and turn.'},
        well_cover_a={'slot': 'prop_ground', 'fits': 'well_base_a', 'note': 'A plank lid on the cap of well_base_a, same origin.'})
    add([('stool_a', 'round'), ('stool_square_a', 'square')], 'stool', STREET, ['yard', 'market'],
        stool_a={'top': 0.455}, stool_square_a={'top': 0.465})
    add([('trough_a', 'water'), ('trough_hay_a', 'hay')], 'trough', ['street', 'yard', 'wall_base'], ['yard', 'well'],
        trough_a={'note': 'Long axis X. Beside a well, a stable door or a cart.'})
    add([('chest_a', 'closed'), ('chest_open_a', 'open')], 'chest', ['wall_base', 'beside_door', 'yard', 'stall'], ['cellar', 'market'],
        chest_a={'front': True, 'top': 0.59, 'note': 'The lock faces out (-Z in glTF).'}, chest_open_a={'front': True, 'note': 'Lid thrown back, gold heaped inside.'})
    add([('table_a', 'trestle')], 'table', ['street', 'yard'], ['market', 'yard'],
        table_a={'top': 0.755, 'note': 'Long axis X. Baskets, pots and shallow crates may stand on it (top 0.755).'})
    SQ, EDGE, JN = 'square_centre', 'street_edge', 'junction'
    # each lantern, plus (CRITIQUE §6) a low, soft pool light under it: from 3 up the lantern alone lit the
    # nearest wall but left the cobbles under the post dark at dusk, so posts read as unlit
    lamp = lambda *pts: [{'at': g(*p), 'color': '#ffc070', 'intensity': 10, 'distance': 7} for p in pts] + \
        [{'at': g(p[0], p[1], 1.1), 'color': '#ffb460', 'intensity': 5, 'distance': 4.5, 'pool': True} for p in pts[:1]]
    gd = lambda d: {'+x': [1, 0, 0], '-x': [-1, 0, 0], '+y': [0, 0, -1], '-y': [0, 0, 1]}[d]
    def add_sf(names, prop, place, **kw):
        add(names, prop, ['street'], ['street'], **{n: dict({'place': place}, **kw.get(n, {})) for n, _ in names})
    add_sf([('lamppost_a', 'iron'), ('lamppost_b', 'wood'), ('lamppost_c', 'double')], 'lamppost', [EDGE, JN, SQ],
           lamppost_a={'lights': lamp((0, 0, 2.98)),
                       'street': {'spacing': 10.0, 'stagger': 5.0, 'side': 'both', 'setback': 0.2, 'kerb_inset': 0.2, 'max_gap': 20.0, 'clear_of': {'door': 1.3, 'corner': 0.8},
                                  'use': 'streets and lanes 5+ wide; none in the poor district (wall lanterns only)',
                                  'rule': 'No regular rhythm (CRITIQUE §6). Place posts first at lane mouths, square corners, bridge ends and beside inn and shop doors, '
                                          'then one in any stretch over max_gap along a side. The base stands on the kerb line, at most setback (0.2) into the street. '
                                          'Keep clear_of doors along the frontage. spacing and stagger are the old even rhythm, kept for reference only.'}},
           lamppost_b={'lights': lamp((0.58, 0, 2.38)), 'note': 'The arm points +X: turn it over the street.',
                       'street': {'spacing': 8.0, 'stagger': 4.0, 'side': 'both', 'setback': 0.7, 'kerb_inset': 0.3, 'clear_of': {'door': 1.0, 'corner': 0.8},
                                  'use': 'narrow lanes and back streets', 'turn': 'arm (+X) toward the street centre'}},
           lamppost_c={'lights': lamp((0.635, 0, 2.50), (-0.635, 0, 2.50)), 'place': [SQ, JN], 'note': 'Two lanterns: for a square or a wide junction.',
                       'street': {'use': 'one at each corner of a square, 1.5 in from its edge, or at the corner of a junction', 'turn': 'arms along the diagonal'}})
    # the newel lamps: the lantern light at the glass, and the pool light just under the lantern (the pier fills 0..1.3)
    nl = [{'at': g(0, 0, NEWEL_B + 0.29), 'color': '#ffc070', 'intensity': 8, 'distance': 6},
          {'at': g(0, 0.0, NEWEL_B - 0.05), 'color': '#ffb460', 'intensity': 4, 'distance': 4.0, 'pool': True}]
    add_sf([('lamppost_newel_a', 'pier'), ('lamppost_newel_iron_a', 'iron')], 'lamppost_newel', ['stair_foot', 'stair_head', 'landing', 'gate_pier', 'balustrade_end'],
           lamppost_newel_a={'lights': nl,
                             'note': 'A dressed pier 0.6 square with a moulded cap at 1.30, an iron lantern on it to 2.30. A pair at the foot and head of a civic stair, '
                                     'one on a landing, a gate pier or the end of a balustrade run (it stands in for the run\'s end pier). Square: turn it to the stair.'},
           lamppost_newel_iron_a={'lights': nl, 'place': ['stair_foot', 'landing', 'path_edge', 'quay'],
                                  'note': 'The same lantern on a plain iron post 0.34 square at the foot, with a collar at 1.0 to tie a rope rail to: '
                                          'for rope-and-bollard edges, where a stone pier would be too heavy.'})
    # the arch lamp: the lantern glass hangs at 2.80..3.18 under the crown; the pool light is the lamp() one at 1.1
    add_sf([('lamppost_arch_a', 'arch')], 'lamppost_arch', ['path_edge', 'garden_gate', 'lane_mouth'],
           lamppost_arch_a={'lights': lamp((0, 0, 2.99)),
                            'note': 'An iron arch 2.5 between its uprights (2.76 over the footings) and 3.45 to the finial, the lantern hung from the crown on a short chain, '
                                    'clearing 2.80 under it. The arch spans X: stand it across a garden path, a gate or a lane mouth so the way runs along Z through it. '
                                    'Thin, so not an occluder; its pool of light on the path does the work.'})
    kb = 2.72 + 0.17 - 0.30   # the keeper's lantern glass centre, above the lean's foot
    add_sf([('keeper_lamp_a', 'lit'), ('keeper_lamp_b', 'unlit')], 'keeper_lamp', ['path_edge', 'landing', EDGE],
           keeper_lamp_a={'lit': True, 'pair': 'keeper_lamp_b', 'lights': lamp((round(kb * 0.028, 3), round(kb * 0.012, 3), 2.72 + 0.17)),
                          'note': 'A lamp-row standard: an iron standard 3.2 tall on a granite foot, leaning a little toward +X, with a ladder rest '
                                  '(crossbar at 2.2, along X) under a big lantern. Line a stepped path with them, about 6 apart, alternating sides. '
                                  'Lit: swap for keeper_lamp_b (same origin and turn) to put one out at dawn.'},
           keeper_lamp_b={'lit': False, 'pair': 'keeper_lamp_a', 'note': 'The same standard put out: dark glass, no light. Swap for keeper_lamp_a at dusk.'})
    add_sf([('signpost_a', 'two arms'), ('signpost_b', 'three arms'), ('signpost_c', 'four arms')], 'signpost', [JN],
           signpost_a={'arms': [gd('+x'), gd('-y')], 'note': 'arms: unit directions in the glTF frame, top first. Turn the post so they point down the roads.'},
           signpost_b={'arms': [gd('+x'), gd('-x'), gd('+y')]}, signpost_c={'arms': [gd('+x'), gd('+y'), gd('-x'), gd('-y')]})
    add_sf([('signpost_old_a', 'old')], 'signpost', [JN, 'road_side'],
           signpost_old_a={'variant_of': 'signpost_b', 'arms': [gd('+x')],
                           'note': 'A forgotten road\'s signpost, 2.3 tall: grey with weather, leaning toward +X off a tilted, half-sunk stone foot, moss on its cap. '
                                   'One arm still points +X, drooping, its lettering worn away; the -X arm has snapped off at a splintered stub and lies in the grass at the foot. '
                                   'For a ruined fork or an overgrown road. About 1.4 x 0.4.'})
    sh = lambda bz: [{'at': g(0, 0.06, bz + 0.26), 'color': '#ffb060', 'intensity': 4, 'distance': 3.5, 'flicker': 0.2}]
    add_sf([('shrine_wayside_a', 'on a stone pier'), ('shrine_wayside_b', 'on a post')], 'shrine_wayside', [JN, EDGE, 'road_side'],
           shrine_wayside_a={'front': True, 'lights': sh(1.02),
                             'note': 'A small roofed shrine 0.9 x 0.7, 2.3 tall to its cross, on a dressed stone pier: a limewashed candle niche with two lit candles under a shingled gable, '
                                     'a gold cross on its blue-painted back. The niche faces out (-Z in glTF): turn it to the street. For town corners and lane mouths.'},
           shrine_wayside_b={'front': True, 'lights': sh(1.08), 'place': ['road_side', JN, 'path_edge'],
                             'note': 'The same shrine on a braced timber post with a stone foot, for country roads and field tracks. The niche faces out (-Z in glTF).'})
    add_sf([('noticeboard_a', 'roofed'), ('noticeboard_b', 'small')], 'noticeboard', [SQ, EDGE],
           noticeboard_a={'front': True, 'note': 'Notices on the front face (-Z in glTF).'}, noticeboard_b={'front': True})
    gl = lambda sb: lamp((GUILD_LX, GUILD_LY, GUILD_LZ), (-GUILD_LX, sb * GUILD_LY, GUILD_LZ))
    add_sf([('noticeboard_guild_a', 'pent'), ('noticeboard_guild_b', 'double')], 'noticeboard_guild', [SQ, EDGE],
           noticeboard_guild_a={'front': True, 'lights': gl(1), 'place': [SQ, EDGE, 'wall_base'],
                                'note': 'The guild notice wall, 5.0 x 1.2 x 3.2: a board 4.6 wide of dozens of notices under a pent roof, a lantern hung under the eave at each end. '
                                        'Notices on the front face (-Z in glTF); the roof is high at the back, so it can stand against a hall front or a square edge.'},
           noticeboard_guild_b={'lights': gl(-1), 'place': [SQ],
                                'note': 'Double-sided: notices on both faces under a low gable, freestanding in the middle of a square. Its two lanterns hang at opposite corners, one lighting each face.'})
    add_sf([('pump_a', 'iron'), ('pump_b', 'wood')], 'pump', [SQ, JN, EDGE],
           pump_a={'front': True, 'note': 'The spout and trough face out (-Z in glTF).'}, pump_b={'front': True, 'note': 'The spout faces out over a round basin.'})
    add_sf([('fountain_a', 'large'), ('fountain_b', 'small'), ('marketcross_a', 'market cross')], 'square_centre', [SQ],
           fountain_a={'note': 'Octagonal basin 2.8 across with an upper bowl: the centre of a large square.'},
           fountain_b={'front': True, 'place': [SQ, EDGE], 'note': 'A round basin with a spout column at its back: a small square, or against a wall.'},
           marketcross_a={'note': 'Three steps, a shaft and a cross, 3.8 tall.'})
    add_sf([('hitching_post_a', 'post'), ('hitching_rail_a', 'rail'), ('hitching_rail_b', 'rail and trough')], 'hitching', [EDGE, SQ],
           hitching_post_a={'note': 'The ring faces out (-Z in glTF).'}, hitching_rail_a={'front': True}, hitching_rail_b={'front': True, 'note': 'A water trough in front of the rail.'})
    add_sf([('pole_a', 'plain'), ('pole_b', 'maypole')], 'pole', [SQ, EDGE],
           pole_a={'hook': [0, 3.21, -0.09], 'note': 'Hook at 3.2 on its -Z face: anchors bunting_* or laundry_line_* (attachments) between two poles, or a pole and a wall.'},
           pole_b={'hook': [0, 3.21, -0.09], 'note': 'Taller and banded red: a maypole for the square, with the same hook.'})
    add_sf([('post_crown_a', 'crown post')], 'post_crown', [JN, EDGE, SQ],
           post_crown_a={'landmark': 'crown_post', 'note': 'The Crown Post: a carved timber post 3.8 tall on a stone foot 0.6 square, a gilt crown on top. '
                                                         'A named landmark, one at each of a few street corners: set it on the corner itself, 0.4 in from both kerbs.'})
    FY, NF, SM, WS = 'farm_yard', 'near_fields', 'smithy', 'workshop'
    def add_t(names, prop, place, trade, attach=('yard',), **kw):
        add(names, prop, list(attach), ['yard'], **{n: dict({'place': place, 'trade': trade}, **kw.get(n, {})) for n, _ in names})
    add_t([('scarecrow_a', 'blue coat'), ('scarecrow_b', 'red coat')], 'scarecrow', [NF, FY], 'farm')
    add_t([('beehive_a', 'one skep'), ('beehive_b', 'bench of three')], 'beehive', [FY, NF], 'farm', beehive_a={'note': 'A straw skep on a stool under a straw hood.'})
    add_t([('coop_a', 'hen house'), ('coop_b', 'ark'), ('chickens_a', 'three hens')], 'coop', [FY], 'farm',
          coop_a={'front': True, 'note': 'Door and ramp face out (-Z in glTF); two hens included.'}, coop_b={'note': 'A-frame along X, door at +X.'},
          chickens_a={'attach': ['yard', 'street'], 'note': 'Three loose hens: scatter near coops and doors.'})
    add_t([('haystack_a', 'round rick'), ('haystack_b', 'loaf rick')], 'haystack', [FY, NF], 'farm', haystack_b={'note': 'Long axis X, 3.0 long.'})
    add_t([('woodshed_a', 'long log store'), ('woodshed_b', 'short, with block')], 'woodshed', [FY, WS], 'farm', ('yard', 'wall_base'),
          woodshed_a={'front': True, 'note': 'An open lean-to log store; sawn ends face out (-Z in glTF). Its back can stand against a house wall.'},
          woodshed_b={'front': True})
    add_t([('chopping_block_a', 'axe in the block')], 'chopping_block', [FY, WS, 'forest_path', 'woodcutter'], 'woodcutter', ('yard', 'street'),
          chopping_block_a={'set': ['chopping_block_a beside woodshed_a | heap_logs_a by a path'],
                            'note': 'A woodcutter\'s block, about 1.0 x 1.0 and 0.85 to the top of the axe haft: a squat stump with roots, sawn flat at 0.46, '
                                    'an axe bitten into its top (head toward -X, haft rising toward +X), a billet stood on end waiting, and split billets and chips '
                                    'thrown round it. Set it beside a log stack (woodshed_a, heap_logs_a) at a path edge in the woods or a yard. Any turn.'})
    add_t([('anvil_a', 'anvil'), ('forge_a', 'forge'), ('quench_tub_a', 'quench tub'), ('tool_rack_a', 'tool rack'), ('grindstone_a', 'grindstone')], 'smithy', [SM], 'smith',
          forge_a={'front': True, 'lights': [{'at': g(0, 0.05, 0.85), 'color': '#ff8a3a', 'intensity': 8, 'distance': 5}],
                   'note': 'Hearth, hood and chimney against its own back wall; coals glow. Set the anvil and quench tub in front of it.'},
          tool_rack_a={'front': True}, anvil_a={'note': 'Horn toward +X.'})
    add_t([('alchemy_bench_a', 'bench and still')], 'alchemy bench', ['alchemist', WS], 'alchemist', ('yard', 'wall_base'),
          alchemy_bench_a={'front': True, 'lights': [{'at': g(0.68, 0.40, 0.32), 'color': '#ff8a3a', 'intensity': 6, 'distance': 4}],
                           'note': 'Table at -X (top 0.80), the brick athanor and copper still at +X, its fire mouth glowing on the front (-Z in glTF). Its back can stand against a wall.'})
    add_t([('cauldron_a', 'cauldron')], 'cauldron', ['alchemist', WS, FY, 'camp'], 'alchemist',
          cauldron_a={'lights': [{'at': g(0, 0, 0.25), 'color': '#ff8a3a', 'intensity': 6, 'distance': 4}],
                      'note': 'An iron cauldron on a chain from a tripod over a small fire, 1.0 across: a yard or a camp.'})
    add_t([('camp_hearth_a', 'lit'), ('camp_hearth_b', 'cold')], 'camp_hearth', ['camp', 'open_ground'], 'camp',
          camp_hearth_a={'lights': [{'at': g(0, 0, 0.30), 'color': '#ff8a3a', 'intensity': 9, 'distance': 6, 'flicker': 0.3}],
                         'decor': [{'name': 'smoke', 'at': g(0, 0, 0.62), 'facing': [0, 1, 0]}],
                         'note': 'The camp\'s cooking fire, 1.6 across: fieldstones round burning logs, an iron tripod with a pot on a chain. '
                                 'The camp\'s centre: leave 1.5 clear round it to sit. Light (warm, flicker) and smoke at the fire.'},
          camp_hearth_b={'note': 'The same hearth after the camp has moved on: grey ash, charred ends, two stones knocked out of the ring; no tripod.'})
    add_t([('camp_oven_a', 'lit')], 'camp_oven', ['camp', 'open_ground'], 'camp',
          camp_oven_a={'front': True, 'place': ['camp', 'green'],
                       'lights': [{'at': g(0, 0.52, 0.14), 'color': '#ff8a3a', 'intensity': 6, 'distance': 4, 'flicker': 0.2}],
                       'decor': [{'name': 'smoke', 'at': g(0, 0, 1.92), 'facing': [0, 1, 0]}],
                       'set': ['camp_oven_a beside tent_a | tent_large_a, its mouth out to the camp, camp_kit_f (the cook\'s table) near it'],
                       'note': 'The camp\'s bread oven, 1.2 across: a squat rubble drum packed with clay, a round rubble stack to 2.0 with rough cap stones, '
                               'the fire mouth glowing at the front foot (-Z in glTF) over a flat hearth stone. A bread peel leans on it at -X, billets lie at +X. '
                               'Light (warm, flicker) at the mouth, smoke at the top. Set it beside a tent, its mouth out to the camp.'})
    add_t([('armour_stand_a', 'mail and helm'), ('armour_stand_b', 'leather jack')], 'armour_stand', ['camp', 'training_yard'], 'arms',
          armour_stand_a={'front': True, 'set': ['armour_stand_a | armour_stand_b beside a tent_a, two or three in a row along the camp\'s edge'],
                          'note': 'A soldier\'s armour stand, 0.9 x 0.5 x 1.8: a post driven into the ground with a cross arm, a belted mail shirt hung on it, '
                                  'a conical iron helm with a nasal on top, a red round shield leaning against its foot at the front (-Z in glTF).'},
          armour_stand_b={'front': True,
                          'note': 'The same stand with a brown leather jack, laced at the front, and no helmet; a blue shield at its foot.'})
    add_t([('brazier_a', 'lit')], 'brazier', ['yard_corner', SQ, 'gate', 'camp'], 'watch', attach=('yard', 'street'),
          brazier_a={'lights': [{'at': g(0, 0, 1.02), 'color': '#ff8a3a', 'intensity': 9, 'distance': 6, 'flicker': 0.3}],
                     'decor': [{'name': 'smoke', 'at': g(0, 0, 1.20), 'facing': [0, 1, 0]}],
                     'note': 'An iron fire basket on three legs, 0.7 across and 1.2 to the flame tips: glowing coals behind eight bars, billets and flames above the rim. '
                             'For a yard\'s corners, a gate or a square at night; set them in pairs or fours. Light (warm, flicker) and smoke at the fire.'})
    TY = 'training_yard'
    add_t([('training_dummy_a', 'dummy'), ('training_dummy_b', 'quintain')], 'training dummy', [TY], 'arms',
          training_dummy_a={'front': True, 'note': 'A drill dummy for the Hall of Arms yard; the painted target faces out (-Z in glTF).'},
          training_dummy_b={'front': True, 'note': 'The quintain: shield arm at -X, sandbag on a cord at +X, on an iron pivot collar.'})
    add_t([('weapon_rack_a', 'rack'), ('weapon_rack_b', 'barrel of staves')], 'weapon rack', [TY, SM], 'arms', ('yard', 'wall_base'),
          weapon_rack_a={'front': True, 'note': 'Four wooden practice swords, two spears, a red shield leaning on the front (-Z in glTF). Its back can stand against a wall.'},
          weapon_rack_b={'note': 'An open barrel of quarterstaves and blunted swords.'})
    add_t([('archery_butt_a', 'straw boss'), ('archery_butt_b', 'turf butt')], 'archery butt', [TY, 'bowyer'], 'arms', ('yard', 'wall_base'),
          archery_butt_a={'front': True, 'note': 'A straw boss 1.4 across, painted red, bone and blue, on a leaning timber easel, four arrows in it. Its face is -Z in glTF; shoot from that side.'},
          archery_butt_b={'front': True, 'note': 'A turf butt: a mound of sods against a planked backing wall, a painted target on its sloping face (-Z in glTF). Its back can stand against a wall.'})
    add_t([('wheel_spare_a', 'standing'), ('wheel_spare_b', 'lying flat'), ('sawhorse_a', 'with a log'), ('sawhorse_b', 'with a plank')], 'workshop', [WS, FY], 'wheelwright',
          wheel_spare_a={'attach': ['yard', 'wall_base']}, sawhorse_a={'trade': 'carpenter'}, sawhorse_b={'trade': 'carpenter'})
    TN = 'tannery'
    add_t([('herb_rack_a', 'herbs')], 'herb_rack', [FY, 'garden', 'house_front', 'yard'], 'alchemist', ('yard', 'wall_base'),
          herb_rack_a={'note': 'An A-frame drying rack 1.6 long (along X), 0.6 deep and 1.6 tall, a ridge rail and a rail down each side all hung with '
                               'bunches of herbs head-down: green leaf, grey sage, lavender and gold tansy. For a herbalist\'s or cottage yard, a kitchen garden, beside a door.'})
    add_t([('fire_ring_cold_a', 'cold')], 'fire_ring', ['camp', 'open_ground', 'roadside', 'ruins', 'beach'], 'camp', ('yard', 'street'),
          fire_ring_cold_a={'note': 'An old campfire, 1.0 across and 0.2 tall: nine fieldstones in a ring (one rolled out) round a scorched patch of grey ash '
                                    'and charred ends. Someone camped here once: by a road, in ruins, above a beach. Smaller and older than camp_hearth_b, with no camp round it. Any turn.'})
    add([('cart_wreck_a', 'wrecked')], 'cart_wreck', ['yard', 'street'], ['yard'],
        cart_wreck_a={'front': True, 'place': ['roadside', 'ruins', 'farm_yard', 'open_ground'],
                      'origin': 'bottom centre of the tipped bed; long axis along X, the handles toward -X',
                      'note': 'cart_a broken and tipped on its side, 2.6 x 1.4 and 1.2 tall: the bed on edge with its open side facing out (-Z in glTF), '
                              'the top board and rail smashed, one handle snapped, the top wheel off and lying propped on a loose board at +X, its load of apples rolled out in front. '
                              'By a forgotten road, in a ditch or in ruins; with goods_spill_b for a cart that went over on the way to market.'})
    add([('rug_a', 'laid out')], 'rug', ['street', 'yard'], ['market'],
        rug_a={'place': ['market_street', 'market_square', 'house_front', 'yard', 'camp'], 'walkable': True,
               'note': 'A patterned rug 1.8 x 1.2 (along X), flat on the ground (0.03), cream fringes at the short ends: a trader\'s pitch '
                       'with goods set on it, or a rug put out to air in a yard. Walk over it. Any turn; vary it with the colourways.'})
    add_t([('hide_frame_a', 'standing'), ('hide_frame_b', 'leaning'), ('tanning_vat_a', 'vat')], 'tannery', [TN, WS], 'tanner', ('yard', 'wall_base'),
          hide_frame_a={'note': 'A fresh hide laced into a frame of poles 1.8 wide and 2.0 tall (along X), on two braced feet: stand a row of them across a tannery yard.'},
          hide_frame_b={'front': True, 'note': 'The frame without feet, leaning back against a wall with a tanned hide in it: put the origin 0.35 out from the wall face, the wall behind (+Z in glTF).'},
          tanning_vat_a={'note': 'A sunken round vat 1.6 across, its stone kerb 0.30 above the yard, dark tan liquor inside, a tanned hide hung over its rim and a stirring pole. Set two or three near the hide frames.'})
    add([('planter_box_a', 'flowers'), ('planter_box_b', 'herbs')], 'planter_box', ['wall_base', 'beside_door', 'street'], ['street', 'market'],
        planter_box_a={'place': ['house_front', 'square_edge', 'street_edge', 'tavern_front'], 'top': 0.40,
                       'note': 'A long timber planter of flowers, 1.5 long (along X) and 0.45 deep: along a house front under the windows, or in a row at a square\'s edge. '
                               'Set its long side 0.1 out from a wall; vary _a and _b down a street.'},
        planter_box_b={'place': ['house_front', 'tavern_front', 'yard'], 'note': 'The same box as a kitchen-herb planter: lavender spikes over sage and parsley.'})
    URN_ON = 'Sits on a pier cap 0.36 square or more: lamppost_newel_a\'s pier (with no lantern), the end or corner pier of edge_retain_balustrade_*, a gate pier'
    add([('urn_planted_a', 'mixed'), ('urn_planted_b', 'blue and white'), ('urn_planted_c', 'autumn')], 'urn_planted', ['street', 'pier_cap'], ['street'],
        urn_planted_a={'place': ['balustrade_end', 'gate_pier', 'landing', 'stair_foot', 'terrace', 'square_edge'],
                       'note': 'A turned stone urn of flowers, 1.0 tall: a square plinth 0.30, a moulded foot and stem, a bowl 0.52 across, greens trailing over the lip '
                               'with red, gold, cream and blue flowers. ' + URN_ON + ', or on the ground at a stair landing or a terrace edge. Round: turn it any way; a pair flanks a stair or a gate.'},
        urn_planted_b={'place': ['balustrade_end', 'gate_pier', 'landing', 'stair_foot', 'terrace', 'square_edge'], 'note': 'urn_planted_a planted blue and white.'},
        urn_planted_c={'place': ['balustrade_end', 'gate_pier', 'landing', 'stair_foot', 'terrace', 'square_edge'], 'season': 'autumn',
                       'note': 'urn_planted_a planted for autumn: rust, gold and red heads.'})
    add([('bench_free_a', 'free-standing')], 'bench_free', ['street'], ['street'],
        bench_free_a={'front': True, 'place': ['square_centre', 'square_edge', 'green'],
                      'note': 'A timber bench with a back and arms, 1.7 long (along X), seat 0.45 up, for open paving and greens where there is no wall for bench_a or bench_b. '
                              'The sitter faces out (-Z in glTF): face it onto the square\'s middle, a fountain or a view; pairs face each other across a path.'})
    add([('bench_tree_ring_a', 'round a tree')], 'bench_tree_ring', ['street'], ['street'],
        bench_tree_ring_a={'place': ['square_centre', 'square_edge', 'green'], 'fits': 'tree_lime_a',
                           'note': 'An octagonal timber bench 3.4 across built round a tree, seats facing out on all eight sides (seat 0.45 up), its back ring 0.9 tall. '
                                   'Same origin as the tree: stand it on tree_lime_a (or any trunk under 1.0 across), the trunk through its open middle (2.3 across inside the back). Turn it in 45 degree steps.'})
    MK, SQ2, CL, ED = 'market_square', 'square_centre', 'chapel_close', 'square_edge'
    CARGO = ['quay', 'dock', 'pier', 'harbour', 'landing']
    add([('cargo_luggage_a', 'luggage'), ('cargo_luggage_b', 'net of sacks'), ('cargo_luggage_c', 'barrels netted'), ('cargo_luggage_d', 'crates chalked')], 'cargo', ['quay', 'dock', 'street', 'yard'], ['quay'],
        cargo_luggage_a={'place': CARGO, 'note': 'The passengers\' luggage heaped where the ship\'s boat or gangway landed it, 1.5 x 1.0 x 0.8: a big plank trunk with a leather trunk on it, a domed iron-bound trunk, a cream bundle tied with cord, a carpet bag and a blue bedroll. Any turn.'},
        cargo_luggage_b={'place': CARGO + ['crane_foot'], 'decor': [{'name': 'hook', 'at': g(0, 0, 1.04), 'facing': [0, 1, 0]}],
                         'note': 'A cargo net full of sacks, 1.3 x 1.05, 1.06 to the lifting ring, as the derrick crane (crane_derrick_a) set it down: sacks bulge between the cords and the net gathers into an iron ring for the hook (the hook point). Set one at the crane\'s foot, or hang one from its hook. Any turn.'},
        cargo_luggage_c={'place': CARGO, 'top': 0.88, 'note': 'Four barrels stood together, 1.35 square and 0.88 high, a net thrown over their tops and lashed to the lower hoops. Any turn; a crate_small_a or sack can stand on top.'},
        cargo_luggage_d={'place': CARGO, 'front': True, 'note': 'A block of mixed crates 1.5 x 1.0, 1.02 at its high end: a big crate with a smaller one on it, a long crate and two small ones in front, chalked with a cross, a tally, a ring and an arrow (most marks face out, -Z in glTF). Stack crate_a or crate_small_a beside it to build up the quay\'s blocks.'})
    add([('cargo_stack_large_a', 'crates netted'), ('cargo_stack_large_b', 'barrel pyramid'), ('cargo_stack_large_c', 'sacks on a pallet'), ('cargo_stack_large_d', 'chests and bales')], 'cargo_stack', ['quay', 'dock', 'yard'], ['quay'],
        cargo_stack_large_a={'place': CARGO, 'front': True, 'note': 'A big stack of crates three high, 2.3 x 1.6 and about 2.0 to the top, a net thrown over it and down its faces, an iron hook ring on top, two crates loose at its foot; chalk marks on the front (-Z in glTF). For a loaded quay: set two or three of these with cargo_luggage_* between.'},
        cargo_stack_large_b={'place': CARGO, 'note': 'Twelve barrels on their sides in a pyramid two deep (three, two, one), on skids with chocks, 1.8 x 2.2 and 1.65 high, one more barrel stood beside it. Any turn.'},
        cargo_stack_large_c={'place': CARGO + ['warehouse'], 'note': 'Sacks heaped on a plank pallet 1.6 x 1.2: four courses turned each way like bricks, two tied sacks stood on top (about 1.6 high), a slumped sack and a lying one at the foot. Any turn.'},
        cargo_stack_large_d={'place': CARGO + ['warehouse'], 'front': True, 'note': 'Chests and corded bales of sacking (the small one on top cream cloth), 2.2 x 1.4 and about 1.5 high: two big bales with a strongbox and a bale on them, a small bale on top, a chest (its lock out, -Z in glTF) and a bale at the foot.'})
    def add_q(names, prop, place, **kw):
        add(names, prop, ['street'], ['market'], **{n: dict({'place': place}, **kw.get(n, {})) for n, _ in names})
    add_q([('stall_trestle_a', 'red'), ('stall_trestle_b', 'blue')], 'stall_trestle', [MK],
          stall_trestle_a={'front': True, 'top': 0.815, 'note': 'A light trestle stall 1.9 wide. Goods sit on its table (top 0.815): shallow crates, baskets, pots.'}, stall_trestle_b={'front': True, 'top': 0.815})
    add_q([('goods_spill_a', 'crates'), ('goods_spill_b', 'sacks')], 'goods_spill', [MK], goods_spill_a={'note': 'Stacked crates, a crate of apples and apples rolled out: at a stall foot.'})
    add_q([('well_canopy_a', 'canopy')], 'well_canopy', [SQ2, MK], well_canopy_a={'fits': 'well_base_a', 'note': 'Instead of well_frame_a: four posts and a tiled pyramid roof over well_base_a, same origin.'})
    add_q([('stocks_a', 'stocks'), ('pillory_a', 'pillory')], 'punishment', [ED, MK], pillory_a={'note': 'On a raised platform with a step at +Y (glTF -Z).'})
    add_q([('tavern_table_a', 'long table'), ('tavern_table_b', 'barrel table')], 'tavern_table', [ED, 'tavern_front'],
          tavern_table_a={'note': 'Table, two benches, mugs and a jug: outside an inn, along a wall.'})
    add_q([('flagpole_a', 'flag'), ('flagpole_b', 'banner')], 'flagpole', [SQ2, ED, 'gate'], flagpole_a={'note': '5.3 tall; the flag flies toward +X.'})
    add_q([('statue_a', 'figure'), ('statue_b', 'urn column')], 'statue', [SQ2, CL], statue_a={'front': True, 'note': 'A robed figure with a staff on a plinth, 3.7 tall; the plaque faces out.'})
    sc = lambda: [{'at': g(sx * SC_LAMP, sy * SC_LAMP, SC_LAMP_B + 0.14), 'color': '#ffc070', 'intensity': 10, 'distance': 7} for sx in (-1, 1) for sy in (-1, 1)]
    add_q([('statue_column_a', 'column')], 'statue_column', [SQ2],
          statue_column_a={'front': True, 'lights': sc(),
                           'note': 'A founder on a column, 8.0 to the sword tip (figure 2.4 on a 5.0 column and pedestal), for the centre of a big square (70 x 50) '
                                   'where statue_a is too small at survey zoom. A three-step base 3.0 square with a lit lamp at each corner. '
                                   'The figure and the plaque face out (-Z in glTF): face it down the square\'s long axis or toward its main approach. Needs 4 x 4 clear.'})
    add_q([('fountain_c', 'tiered')], 'fountain_large', [SQ2], fountain_c={'note': 'Three tiers, 4.8 across, 2.9 tall: the centre of a large square. Needs a 6 x 6 clear centre.'})
    add_q([('trough_horse_a', 'horse trough'), ('wash_basin_a', 'wash basin')], 'water', [ED, 'street_edge', 'yard'],
          trough_horse_a={'note': 'Long axis X, spout post at +X.'}, wash_basin_a={'note': 'With a washboard, a bucket and a basket of linen.'})
    def add_a(names, place, **kw):
        add(names, 'animal', ['yard', 'street', 'beside_door'], ['yard'], **{n: dict({'place': place}, **kw.get(n, {})) for n, _ in names})
    add_a([('cat_sitting_a', 'cat sitting'), ('cat_lying_a', 'cat lying'), ('dog_lying_a', 'dog lying')], ['doorstep', 'tavern_front', 'wall_top'],
          cat_lying_a={'note': 'A grey cat curled lying, 0.2 tall: on a doorstep, a wall top (lowwall_*) or a barrel lid.'},
          dog_lying_a={'note': 'Lying with its head up, facing +X: at a tavern or a farmhouse door.'})
    add_a([('pig_pen_a', 'pig in a pen'), ('geese_a', 'geese')], ['farm_yard'], pig_pen_a={'trade': 'farm', 'note': 'A rail pen 2.0 x 1.6 with a pig and a trough.'}, geese_a={'trade': 'farm'})
    add_a([('horse_a', 'horse')], ['hitching_rail', 'stable', 'inn_yard'],
          horse_a={'note': 'A saddled chestnut, 1.95 tall at the ears, 1.9 long, head toward +X: stand it alongside a hitching rail, head to the rail.'})
    OXP = ['convoy', 'quay', 'pen', 'pasture', 'farm_yard', 'field_track', 'camp']
    add_a([('ox_a', 'standing'), ('ox_b', 'grazing'), ('ox_c', 'lying')], OXP,
          ox_a={'trade': 'farm', 'note': 'A big brown draught ox, 2.6 long, 1.66 at the withers and 1.75 at the horns, 1.2 across the horns, head toward +X: a deep barrel of a body, a hump of withers, a dewlap, wide horns curving forward. '
                                         'Loops: tail flick, a slow head turn. Two or three standing together on the quay or a track; in a pen with ox_b and ox_c.'},
          ox_b={'trade': 'farm', 'note': 'A dun ox grazing, its head down to the grass (1.66 at the withers); the loop nods it as it crops. In a pen or on the pasture beside ox_a.'},
          ox_c={'trade': 'farm', 'note': 'A brown ox couched on the ground, legs folded under, head up, 1.2 at the withers; the loop turns its head. In a pen (ground_pen_trampled_a) or at the camp.'})
    add_a([('ox_yoke_pair_a', 'yoked pair')], ['convoy', 'quay', 'field_track', 'road'],
          ox_yoke_pair_a={'trade': 'farm', 'front': True, 'footprint_note': '2.6 x 2.3',
                          'decor': [{'name': 'pole', 'at': g(0.90, 0, 1.29), 'facing': [-1, 0, 0]}],
                          'note': 'Two oxen side by side (brown on the left, dun on the right, looking along +X) under one neck yoke: a heavy beam across both necks with a bow under each, knobbed ends, '
                                  'an iron ring hanging at its middle. Put a cart behind them (ox_cart_a) with its pole tip at the pole point (0.90, 1.29, 0), the cart toward -X. Loops: both tails flick.'})
    add_a([('pigeons_a', 'pigeons')], ['square_centre', 'square_edge'], pigeons_a={'note': 'Five pigeons pecking: on a square near the fountain or the market cross.'})
    add_a([('gulls_a', 'gulls')], ['landing', 'shore', 'beach', 'strand', 'quay'],
          gulls_a={'origin': 'bottom centre of the rock',
                   'note': 'Four herring gulls on a low shore rock 1.5 x 1.0, 0.6 to the top of the tallest: three standing on the rock, white-splashed, one on the shingle '
                           'at -X with its wings up, about to go. The loop hops that one now and then; the flock loop takes them all off and brings them back. '
                           'At the landing or among the shore rocks above the tide line; any turn.'})
    add_a([('cow_a', 'cow'), ('sheep_flock_a', 'sheep')], ['pasture', 'meadow', 'farm_yard', 'field_track'],
          cow_a={'trade': 'farm', 'note': 'A brown cow with a white blaze, 2.1 long, 1.47 tall at the horns, head toward +X: one in a farmyard, two or three spread over a pasture, turned every way.'},
          sheep_flock_a={'trade': 'farm', 'note': 'Four sheep in a loose cluster 2.1 x 1.6, two grazing, two looking up: meadows, the field track, a hurdle pen. Turn it; two flocks a little apart read as a bigger one.'})
    add_a([('rabbits_a', 'rabbits'), ('rabbit_warren_a', 'warren')], ['machair', 'dune', 'pasture', 'meadow', 'field_track', 'shore'],
          rabbits_a={'note': 'Four wild rabbits spread over 1.5 x 1.0, 0.46 to the ear tips of the one sat up: two grazing, one alert, one sat up on its haunches. '
                             'The loop sits a grazer up now and then and hops the alert one. On machair turf or round rabbit_warren_a; any turn; '
                             'two groups a little apart read as a busy warren.'},
          rabbit_warren_a={'note': 'A turfed machair hummock 1.8 x 1.35, 0.44 tall, its flanks dug into five burrow mouths, each in a sandy scar with the spoil '
                                   'fanned out on the grass below. Mouths face every way: any turn. Set rabbits_a beside it, or a few of them round dunes and the field track.'})
    M['chickens_a']['trade'] = 'farm'
    M['pig_pen_a']['attach'] = ['yard']
    # ambient motion (viewer/src/anim.ts), glTF frame: wind on cloth and hanging lanterns, small loops on animals
    M['flagpole_a']['sway'] = dict(kind='flutter', pivot=[0, 4.7, 0], axis=[0, 1, 0], amp=10, freq=0.6, box=[0.03, 4.25, -0.08, 1.32, 5.15, 0.08])
    M['flagpole_b']['sway'] = dict(pivot=[0, 4.70, 0], axis=[1, 0, 0], amp=3, freq=0.35, box=[-0.5, 2.3, -0.07, 0.5, 4.69, 0.07])
    M['lamppost_b']['sway'] = dict(pivot=[0.58, 2.86, 0], axis=[1, 0, 0], amp=3, freq=0.5, box=[0.40, 2.2, -0.16, 0.76, 2.85, 0.16])
    M['lamppost_c']['sway'] = [dict(pivot=[sx * 0.635, 3.02, 0], axis=[1, 0, 0], amp=3, freq=0.5, box=[min(sx * 0.48, sx * 0.79), 2.3, -0.16, max(sx * 0.48, sx * 0.79), 3.01, 0.16]) for sx in (1, -1)]
    def birds(kind, at, amp, f, r=0.16, h=0.35):   # one loop per bird: at = [(x, z, heading deg)] in glTF
        return [dict(kind=kind, pivot=[x, 0.04, z], axis=[-math.sin(math.radians(a)), 0, -math.cos(math.radians(a))] if kind == 'peck' else [0, 1, 0], amp=amp, freq=f,
                     box=[x - r, -0.01, z - r, x + r, h, z + r]) for x, z, a in at]
    M['chickens_a']['loop'] = birds('peck', [(0, 0, 0), (0.35, -0.25, 140), (-0.3, -0.3, 260)], 28, 0.45)
    M['geese_a']['loop'] = birds('peck', [(0, 0, 10), (0.45, -0.30, 150), (-0.35, -0.40, 300)], 18, 0.3, r=0.24, h=0.6)
    M['pigeons_a']['loop'] = birds('hop', [(0.0, 0.0, 20), (0.28, -0.18, 140), (-0.22, -0.26, 260), (-0.30, 0.12, 200)], 90, 0.5, r=0.11, h=0.2) + \
        [dict(birds('flyoff', [(0.10, 0.30, 60)], 12, 1 / 18, r=0.11, h=0.2)[0], dir=[0.5, -0.866], away=5)] + \
        [dict(kind='flock', freq=0.04)]   # one pigeon goes on its own now and then; the whole lot goes rarely
    def gull_loop(x, y, z, a, kind, amp, f):   # one gull (glTF: x, -y): its box starts above the rock it stands on
        ax = [-math.sin(math.radians(a)), 0, -math.cos(math.radians(a))] if kind == 'peck' else [0, 1, 0]
        return dict(kind=kind, pivot=[x, z + 0.04, -y], axis=ax, amp=amp, freq=f, box=[x - 0.34, z + 0.05, -y - 0.34, x + 0.34, z + 0.62, -y + 0.34])
    def gull_off(x, y, z, a, f, chance):   # one gull flies off along its heading and comes back to the same spot (kind flyoff)
        return dict(gull_loop(x, y, z, a, 'flyoff', 12, f), dir=[round(math.cos(math.radians(a)), 3), round(-math.sin(math.radians(a)), 3)], away=7, chance=chance)
    # the wings-up gull on the shingle goes most often, the one on the rock's top now and then; the other two peck.
    # (No `flock`: it moves the whole piece, so it took the rock with it.)
    M['gulls_a']['loop'] = [gull_off(*GULLS[3], 1 / 16, 0.7), gull_off(*GULLS[0], 1 / 26, 0.5)] + \
        [gull_loop(x, y, z, a, 'peck', 15, 0.29 + 0.04 * k) for k, (x, y, z, a) in enumerate(GULLS[1:3])]
    M['cat_lying_a']['loop'] = dict(kind='flick', pivot=[-0.18, 0.08, -0.03], axis=[0, 1, 0], amp=25, freq=0.2, box=[-0.4, 0.0, -0.1, -0.19, 0.14, 0.06])
    M['dog_lying_a']['loop'] = dict(kind='flick', pivot=[-0.30, 0.10, 0], axis=[0, 1, 0], amp=22, freq=0.3, box=[-0.6, 0.0, -0.12, -0.31, 0.2, 0.12])
    M['cow_a']['loop'] = [dict(kind='flick', pivot=[-0.76, 1.33, 0], axis=[1, 0, 0], amp=12, freq=0.22, box=[-0.95, 0.38, -0.09, -0.785, 1.30, 0.09]),
                          dict(kind='shift', pivot=[0.50, 1.02, 0], axis=[0, 0, 1], amp=-40, freq=0.09, box=[0.47, 0.7, -0.4, 1.3, 1.5, 0.4])]   # tail flick; head down to the grass
    def sheep_head(x, y, r, gz):   # the head parts (neck, face, ears) of one sheep: a slow nod about the neck root
        pts = [q for p in sheep(x, y, r, gz)[-4:] for q in p[2]]
        ca, sa = math.cos(math.radians(r)), math.sin(math.radians(r))
        lo, hi = [min(q[i] for q in pts) for i in range(3)], [max(q[i] for q in pts) for i in range(3)]
        return dict(kind='shift', pivot=g(x + 0.24 * ca, y + 0.24 * sa, 0.60), axis=[-sa, 0, -ca], amp=-30 if gz else 35, freq=0.07 + 0.02 * (r % 3),
                    box=[round(v, 3) for v in (lo[0] - 0.01, lo[2] - 0.01, -hi[1] - 0.01, hi[0] + 0.01, hi[2] + 0.01, -lo[1] + 0.01)])
    M['sheep_flock_a']['loop'] = [sheep_head(*sh) for sh in SHEEP]
    def rabbit_box(x, y, r=0.22, h=0.5): return [x - r, -0.01, -y - r, x + r, h, -y + r]
    (sx_, sy_, sr_, _), (hx_, hy_, hr_, _) = RABBITS[0], RABBITS[3]
    M['rabbits_a']['loop'] = [dict(kind='shift', pivot=g(sx_ - 0.16 * math.cos(math.radians(sr_)), sy_ - 0.16 * math.sin(math.radians(sr_)), 0.0),   # a grazer sits up about its haunch
                                   axis=[-math.sin(math.radians(sr_)), 0, -math.cos(math.radians(sr_))], amp=45, freq=0.08, box=rabbit_box(sx_, sy_)),
                              dict(kind='hop', pivot=g(hx_, hy_, 0.04), axis=[0, 1, 0], amp=90, freq=0.3, box=rabbit_box(hx_, hy_))]
    # the oxen: a tail flick each; the head turns (standing, lying) or nods as it crops (grazing) about the neck root
    def ox_tail(lie=False, z=0.0, f=0.21): return dict(kind='flick', pivot=[-1.02, (0.90 if lie else 1.40), z], axis=[1, 0, 0], amp=12, freq=f, box=[-1.16, -0.01 if lie else 0.35, z - 0.09, -1.01, 1.0 if lie else 1.48, z + 0.09])
    M['ox_a']['loop'] = [ox_tail(), dict(kind='shift', pivot=[OX_NECK[0], OX_NECK[1], 0], axis=[0, 1, 0], amp=14, freq=0.07, box=[0.72, 0.6, -0.62, 1.8, 1.85, 0.62])]
    M['ox_b']['loop'] = [ox_tail(f=0.24), dict(kind='shift', pivot=[OX_NECK[0], OX_NECK[1], 0], axis=[0, 0, 1], amp=7, freq=0.18, box=[0.72, -0.05, -0.62, 1.9, 1.45, 0.62])]
    M['ox_c']['loop'] = [ox_tail(lie=True, f=0.15), dict(kind='shift', pivot=[OX_NECK[0], OX_NECK[1] - 0.50, 0], axis=[0, 1, 0], amp=18, freq=0.06, box=[0.72, 0.2, -0.62, 1.8, 1.4, 0.62])]
    M['ox_yoke_pair_a']['loop'] = [ox_tail(z=-OX_PAIR_Y, f=0.22), ox_tail(z=OX_PAIR_Y, f=0.17)]
    M['horse_a']['loop'] = [dict(kind='flick', pivot=[-0.66, 1.26, 0], axis=[1, 0, 0], amp=10, freq=0.25, box=[-0.85, 0.55, -0.1, -0.62, 1.3, 0.1]),
                            dict(kind='shift', pivot=[0.6, 1.4, 0], axis=[0, 0, 1], amp=-5, freq=0.12, box=[0.57, 1.1, -0.2, 1.12, 1.95, 0.2])]   # a 2 m pen stands in a yard, never by a door or on the street
    QU = ['quay', 'riverside']
    add([('net_rack_a', 'net rack'), ('net_heap_a', 'net heap'), ('rope_coil_a', 'rope coil'), ('creels_a', 'creels'), ('oars_a', 'oars'), ('crane_quay_a', 'quay crane')], 'quay', ['quay', 'yard', 'wall_base'], ['quay'],
        **{'net_rack_a': {'place': QU, 'trade': 'fisher', 'note': 'Two posts and a rail 2.0 long (along X) with a net hung to dry.'},
           'net_heap_a': {'place': QU, 'trade': 'fisher'}, 'rope_coil_a': {'place': QU, 'stack': {'on': ['crate_a', 'barrel_a']}},
           'creels_a': {'place': QU, 'trade': 'fisher', 'note': 'Two wicker eel or lobster pots, one on a crate.'},
           'oars_a': {'place': QU, 'trade': 'fisher', 'front': True, 'note': 'Leaning back against a wall: put the origin 0.3 out from the wall face, the wall behind (+Z in glTF).'},
           'crane_quay_a': {'place': ['quay'], 'front': True, 'note': 'A timber hoist 3.0 tall, the jib reaching 1.7 out over the water toward -Z (glTF): stand it at the quay edge, jib to the water.'}})
    add([('bollard_a', 'iron, roped'), ('bollard_b', 'iron'), ('bollard_c', 'timber')], 'bollard', ['quay', 'dock'], ['quay'],
        bollard_a={'place': QU + ['dock', 'harbour'], 'front': True,
                   'note': 'A cast-iron mooring bollard about 0.4 x 0.4 x 0.7, bolted to the quay top, a rope looped on its neck and running off '
                           '0.5 toward the water (-Z in glTF): stand it 0.5 back from a quay edge (edge_quay_a) or a dock edge, the rope to the water. '
                           'For a quay without edge_quay_b spans, so it still reads as a mooring.'},
        bollard_b={'place': QU + ['dock', 'harbour'], 'note': 'The iron bollard, bare: any turn, 0.3 back from the edge.'},
        bollard_c={'place': QU + ['dock', 'harbour', 'landing'], 'note': 'A stout timber bollard, iron-banded, socketed in a stone: for a rougher landing or a dock. Any turn.'})
    add([('boat_fishing_a', 'decked fishing boat')], 'boat', ['water'], ['quay'],
        boat_fishing_a={'slot': 'dock_boat', 'place': ['harbour', 'quay', 'dock'], 'trade': 'fisher', 'walkable': False, 'water_surface': -0.30,
                        'origin': 'centre of the boat at ground (it floats: keel about -0.47 under the -0.30 surface); long axis along X, bow at +X',
                        'decor': [{'name': 'mooring', 'at': g(2.78, 0, 0.85), 'facing': [1, 0, 0]}, {'name': 'mooring', 'at': g(-2.62, 0, 0.58), 'facing': [-1, 0, 0]}],
                        'note': 'Moor it off a quay (edge_quay_*) or alongside a dock (dock_span_*), its side 0.2 off the edge. Stub mast forward (3.5 tall), sail furled on the boom, a heap of net aft.'})
    add([('boat_landing_a', 'moored')], 'boat_landing', ['water'], ['quay'],
        boat_landing_a={'slot': 'dock_boat', 'place': ['landing', 'quay', 'dock', 'harbour'], 'walkable': False, 'water_surface': -0.30,
                        'origin': 'centre of the boat at ground (it floats: keel about -0.47 under the -0.30 surface); long axis along X, bow at +X',
                        'lights': [{'at': g(1.70, 0, 0.88), 'color': '#ffc070', 'intensity': 6, 'distance': 5}],
                        'decor': [{'name': 'mooring', 'at': g(2.04, 0, 0.62), 'facing': [1, 0, 0]}, {'name': 'mooring', 'at': g(-2.04, 0, 0.44), 'facing': [-1, 0, 0]}],
                        'note': 'The rowing boat the Race brought you in on: a clinker boat 4.2 long with a lit lantern on a short pole at the bow and the oars shipped. '
                                'Moor it at the foot of step_quay_a, its side 0.2 off the bottom step, bow out or along the quay.'})
    add([('boat_canopy_a', 'moored'), ('boat_canopy_cloth_a', 'canopy')], 'boat_canopy', ['water'], ['quay', 'market'],
        boat_canopy_a={'slot': 'dock_boat', 'place': ['harbour', 'quay', 'dock', 'boardwalk', 'market'], 'trade': 'trader', 'walkable': False, 'water_surface': -0.30,
                       'front': True, 'set': ['boat_canopy_a', 'boat_canopy_cloth_a'],
                       'origin': 'centre of the boat at ground (it floats: keel about -0.47 under the -0.30 surface); long axis along X, bow at +X',
                       'decor': [{'name': 'mooring', 'at': g(2.22, 0, 0.66), 'facing': [1, 0, 0]}, {'name': 'mooring', 'at': g(-2.20, 0, 0.44), 'facing': [-1, 0, 0]}],
                       'note': 'A clinker trading boat 4.5 x 1.5 with its cargo stowed amidships under three hoops (crates, a barrel, sacks, baskets of fruit). '
                               'Put boat_canopy_cloth_a on it, same origin and turn, for the canopy. Moor it along a boardwalk or a dock (dock_span_*) or a quay, '
                               'its front (-Z in glTF, +Y in the build) to the edge with its side 0.2 off: its two mooring lines run 1.1 out that way to the boards.'},
        boat_canopy_cloth_a={'slot': 'dock_boat', 'fits': 'boat_canopy_a', 'walkable': False,
                             'origin': 'as boat_canopy_a',
                             'note': 'The canopy over boat_canopy_a\'s hoops, same origin and turn: striped canvas, open at both ends, crown 1.38 above the water line. Vary it with the colourways.'})
    add([('boat_upturned_a', 'upturned')], 'boat_upturned', ['quay', 'yard'], ['quay'],
        boat_upturned_a={'place': ['beach', 'strand', 'quay', 'harbour'], 'trade': 'fisher',
                         'origin': 'bottom centre; long axis along X, bow at +X',
                         'note': 'A clinker rowing boat 2.5 long hauled out and turned keel-up, its stern propped on a block so it airs: on a beach above the tide line or a quay top. Vary the turn; two or three together with net_heap_a and oars_a.'})
    add([('drying_rack_a', 'split fish')], 'drying_rack', ['yard'], ['quay'],
        drying_rack_a={'place': ['strand', 'beach', 'shore', 'quay'], 'trade': 'fisher',
                       'origin': 'bottom centre; long axis along X',
                       'note': 'A fish flake 2.2 long (along X), 0.6 deep and 1.6 tall: three crossed-pole trestles carry a ridge pole hung with split fish on both sides, '
                               'a lower rail each side hung with the backbones, a basket of fish heads under it. On the Strand above the tide line, near boat_upturned_a and net_rack_a.'})
    add([('boat_wreck_a', 'wreck')], 'boat_wreck', ['yard'], ['quay'],
        boat_wreck_a={'place': ['strand', 'mud_flat', 'beach', 'shore'], 'trade': 'fisher',
                      'origin': 'bottom centre at the mud line; long axis along X, bow at +X',
                      'note': 'The ribs and keel of a sunk boat 3.5 long, buried to the bilge: frames rising from silt, a raked stem post at +X, a few strakes left on the -Y side. '
                              'On the Strand mud or a beach below the tide line. Any turn; on its own, or with hull_small_beached_a further up the shore.'})
    add([('flotsam_a', 'washed up'), ('flotsam_b', 'blanket')], 'flotsam', ['quay', 'yard'], ['quay'],
        flotsam_a={'place': ['landing', 'shore', 'beach', 'strand', 'quay'], 'walkable': False,
                   'origin': 'bottom centre; the log along X',
                   'note': 'What the tide race throws against the landing stones, 2.0 x 1.0 and 0.3 tall: a bleached driftwood log along X (root knob at -X, a snapped branch at +X), '
                           'a broken oar, a bowed cask stave with a stub of hoop, a tangle of net and rope with a red float, the rope trailing over the log. '
                           'At the foot of the landing steps or along the tide line among the rocks. Any turn.'},
        flotsam_b={'place': ['landing', 'quay', 'shore'], 'walkable': True,
                   'note': 'A red wool blanket folded in four on the quay top, 0.62 x 0.44, a corner turned back, its hem wet dark: left where last night\'s arrival was pulled out of the boat. '
                           'Beside the top of step_quay_a or boat_landing_a\'s mooring, near flotsam_a. Any turn.'})
    add([('washing_stone_a', 'washing')], 'washing_stone', ['yard'], ['quay'],
        washing_stone_a={'place': ['riverside', 'river_bank', 'shore', 'pond_edge'], 'front': True,
                         'origin': 'bottom centre on the bank; the slab slopes down to the water at -Z (glTF)',
                         'note': 'A flat washing slab 1.4 x 0.9 x 0.4 at the river\'s edge: a rough stone bedded on fieldstones, a wet sheet spread on it and lapping over the water side, '
                                 'a timber paddle lying across it and a basket of linen on the bank at +X. Set it with the water side (-Z) at the water line.'})
    add([('stall_double_a', 'red'), ('stall_double_b', 'blue')], 'stall_double', ['street'], ['market'],
        stall_double_a={'place': ['market_street', MK], 'counter': 1.0,
                        'counters': [{'at': [0, 0, -SD], 'yaw': 0}, {'at': [0, 0, SD], 'yaw': 180}],
                        'note': 'Two counters back to back under one ridged cloth, 2.6 wide (X) and 2.9 deep, for a line of stalls down a street\'s middle: '
                                'a counter faces each long side. Goods: any stall_goods_* at a counter (glTF (0, 0, -0.775) unturned, or (0, 0, 0.775) turned 180).'},
        stall_double_b={'place': ['market_street', MK]})
    RUN = {'l': 'the left end bay: a whole post pair at its outer end, the cloth and counters closed there, half posts at its seam',
           'r': 'the right end bay', 'mid_a': 'one 2.5 bay of the row, half posts at both seams (two neighbours make a whole post)',
           'mid_b': 'a mid bay under a blue cloth: mix with red bays for neighbouring traders sharing one frame'}
    add([('stall_run_l', 'red'), ('stall_run_mid_a', 'red'), ('stall_run_mid_b', 'blue'), ('stall_run_r', 'red')], 'stall_run', ['street'], ['market'],
        **{f'stall_run_{k}': dict(slice_meta(('mid' if k.startswith('mid') else k), 'stall_run', 2.5, 2.5), place=['market_street', MK], counter=1.0,
                                  counters=[{'at': [0, 0, -SD], 'yaw': 0}, {'at': [0, 0, SD], 'yaw': 180}],
                                  origin='the bay\'s centre on the ground; the row runs along X',
                                  note=f'A market stall row as slices: stall_double_a\'s section (two counters back to back under one ridged cloth, 2.9 deep) in 2.5 bays. '
                                       f'Any length = stall_run_l + n x stall_run_mid_* + stall_run_r (5.0 and up; 2.5 is stall_double_a). This slice: {v}. '
                                       'Goods: any stall_goods_* at each bay\'s counters.') for k, v in RUN.items()})
    add([('awning_pole_a', 'red'), ('awning_pole_b', 'blue')], 'awning_pole', ['street'], ['market'],
        awning_pole_a={'front': True, 'place': ['market_street', MK],
                       'note': 'A free-standing striped cloth canopy on four poles, 2.6 wide (X), 2.0 deep and 2.6 tall, the cloth falling to a pointed valance at the front (-Z in glTF). '
                               'Put it over a trestle table, a few crates or goods_spill_* so they read as a stall without stall_frame_a: the poles stand at x ±1.15, z ±0.82 and leave 2.2 x 1.5 clear between them.'},
        awning_pole_b={'front': True, 'place': ['market_street', MK], 'note': 'awning_pole_a in blue.'})
    add([('tent_a', 'open'), ('tent_b', 'closed'), ('tent_struck_a', 'struck')], 'tent', ['yard'], ['camp'],
        tent_a={'front': True, 'place': ['camp', 'green'],
                'set': ['tent_a | tent_b round camp_hearth_a', 'tent_struck_a when the camp packs up'],
                'note': 'A canvas ridge tent 1.9 long under a ridge at 1.70, on crossed A-frame poles (tips at 2.0), guyed to pegs: 2.5 wide and 3.0 deep with them. '
                        'The door faces out (-Z in glTF), its flaps tied back on the slopes so a red bedroll shows inside. Three round a fire: vary them with tent_b and the colourways.'},
        tent_b={'front': True, 'place': ['camp', 'green'], 'note': 'tent_a with its door laced shut.'},
        tent_struck_a={'place': ['camp', 'green'], 'note': 'The tent struck for the road: canvas folded in a tied stack, the poles bundled at +Y (glTF -Z), pegs, a coiled guy and the rolled bedroll. About 2.3 x 1.5.'})
    add([('tent_large_a', 'pitched')], 'tent_large', ['yard'], ['camp'],
        tent_large_a={'front': True, 'place': ['camp', 'green'],
                      'set': ['tent_large_a at the camp\'s head, its door toward camp_hearth_a, tent_a | tent_b round it'],
                      'decor': [{'name': 'smoke', 'at': g(0.70, -0.85, 2.80), 'facing': [0, 1, 0]}],
                      'note': 'The officers\' wall tent, the camp\'s centre: canvas side walls 0.95 high under a ridged roof (ridge 2.45) on two upright poles '
                              '(spikes 2.76), 3.1 long and 2.5 wide at the walls, guyed from the eaves and the pole tips: 3.5 wide and 5.0 deep with them. '
                              'The door faces out (-Z in glTF), its flaps rolled back and tied, a cot, chest and map table inside. '
                              'A stove pipe through the roof at the back right, with smoke at its cap. Colourways as tent_a.'})
    add([('mess_fly_a', 'pitched'), ('mess_fly_struck_a', 'struck')], 'mess_fly', ['yard'], ['camp'],
        mess_fly_a={'front': True, 'place': ['camp', 'green'],
                    'set': ['mess_fly_a over camp_hearth_a (at its open front) and table_a', 'mess_fly_struck_a when the camp packs up'],
                    'note': 'The camp\'s mess shelter: tent_a\'s weathered canvas pitched as one sloping fly, 3.7 wide, high at the open front (-Z in glTF) on a spar between two poles (tips 2.4), '
                            'lower at the back (1.55) with a mud-stained hem, guyed to pegs: 4.0 wide and 3.0 deep with them. Under it, 3.5 x 1.9 is clear and over 1.45 high: '
                            'set table_a under it and the cook fire (camp_hearth_a) just out from the front edge.'},
        mess_fly_struck_a={'place': ['camp', 'green'], 'note': 'The fly struck: the canvas folded in a tied stack, the two poles and the spar bundled at +Y (glTF -Z), pegs and a coiled guy. About 2.5 x 1.5.'})
    add([('boathook_rack_a', 'boathooks')], 'boathook_rack', ['quay', 'wall_base'], ['quay'],
        boathook_rack_a={'front': True, 'place': ['landing', 'quay', 'harbour'], 'trade': 'keeper',
                         'lights': [{'at': g(-0.58, 0.24, 1.62), 'color': '#ffc070', 'intensity': 6, 'distance': 5}],
                         'note': 'The keepers\' landing gear: a rack 1.4 long (along X) on a granite sill, three boathooks 2.4 tall standing in it, '
                                 'a coiled line with a mooring ring on a peg, and a lit lantern on an iron arm out from the left post (-X). '
                                 'Stand it at the head of the quay steps (step_quay_a), its back to the wall or the quay edge, front out (-Z in glTF).'})
    CK = ['camp', 'muster', 'training_yard']
    add([('camp_kit_a', 'bedrolls'), ('camp_kit_b', 'kit bags'), ('camp_kit_c', 'shields'), ('camp_kit_d', 'spear tripod'),
         ('camp_kit_e', 'armour stand'), ('camp_kit_f', 'cook\'s table'), ('camp_kit_g', 'water butt'), ('camp_kit_h', 'standard')],
        'camp_kit', ['yard'], ['camp'], **{n: dict({'place': CK, 'trade': 'soldier'}, **v) for n, v in dict(
        camp_kit_a={'walkable': True, 'set': ['camp_kit_* round camp_hearth_a among tent_a | tent_b'],
                    'note': 'A soldiers\' camp at breakfast, as eight pieces: lay them round camp_hearth_a and the tents. a: two bedrolls unrolled on '
                            'groundsheets to air, red and grey wool, long axis X, rolled head ends and packs at opposite ends, boots at -X. Walkable. About 2.2 x 1.4.'},
        camp_kit_b={'note': 'Kit bags thrown in a pile: canvas duffels across each other, a pack with a red blanket roll, a slumped sack. About 1.4 x 0.8 x 0.6.'},
        camp_kit_c={'front': True, 'note': 'Four round shields (plain red, blue, cream, red fields in iron rims) leaning on a log in a row, faces out (-Z in glTF); two more lying flat in front.'},
        camp_kit_d={'note': 'Five spears piled in a tripod, lashed at 1.55, heads to 2.2; a blue shield leaning on its foot. 1.0 across. Any turn.'},
        camp_kit_e={'front': True, 'note': 'An armour stand on a cross foot: a mail shirt with a belt on a shoulder bar, an iron cap on top, about 0.9 x 1.8; its front (buckle) is -Z in glTF.'},
        camp_kit_f={'front': True, 'top': 0.76, 'note': 'The cook\'s work table (table_a\'s trestles): chopping board and cleaver, roots, a cabbage, a loaf, two iron pots and a ladle; '
                                                       'onions in a basket and a bucket underneath. Long axis X; set it near camp_hearth_a.'},
        camp_kit_g={'front': True, 'note': 'A lidded water butt on a timber cradle at 0.42, the tap at the front (-Z in glTF) over a bucket, a dipper hung on the hoop.'},
        camp_kit_h={'front': True, 'note': 'The company standard: a 3.1 staff on a stone-weighted cross foot, a hanging banner of one plain red field in a cream border '
                                           'with a swallowtail, gilt finial and tassels; no emblem. The banner faces -Z in glTF. Plant it by the captain\'s tent.'},
    ).items()})
    add([('peat_stack_a', 'stacked')], 'peat_stack', ['yard', 'wall_base'], ['yard'],
        peat_stack_a={'front': True, 'place': ['croft', 'yard', 'keepers_house', 'moor_edge'], 'trade': 'keeper', 'top': 1.12,
                      'origin': 'bottom centre; the stack runs along X',
                      'note': 'The keepers\' fuel: a stack of cut peat 2.0 long (along X), 1.3 deep and 1.15 tall. Both long sides are three courses of turves set on edge in herringbone, '
                              'the lean turning each course; the ends are flat turves in a brick bond; a ridged cap of turves laid down the slopes. Two turves lean together drying at its front foot (-Z in glTF). '
                              'Beside the gable or back wall of a cottage or the keepers\' house, its back to the wall; near heap_logs_a and a creel.'})
    add([('parasol_table_a', 'red'), ('parasol_table_b', 'blue')], 'parasol_table', ['street', 'yard'], ['market'],
        parasol_table_a={'place': [ED, 'terrace', 'tavern_front', 'market_street'],
                         'note': 'A round café table 0.9 across under an octagonal cloth parasol 2.0 across (edge 2.32, peak 2.58), three stools round it 0.78 out: '
                                 'terraces, inn fronts and the edges of squares. Round, so turn it any way; set a few in a row, a and b mixed, for a lively square.'},
        parasol_table_b={'place': [ED, 'terrace', 'tavern_front', 'market_street'], 'note': 'parasol_table_a in blue.'})
    for n, theme in (('stall_goods_fish_a', 'fish'), ('stall_goods_cloth_a', 'cloth'), ('stall_goods_bread_a', 'bread'), ('stall_goods_harvest_a', 'harvest'), ('stall_goods_flowers_a', 'flowers'), ('stall_goods_books_a', 'books'), ('stall_goods_meat_a', 'meat')):
        M[n] = dict(M['stall_goods_produce_a'], state=theme, theme=theme, variant_of='stall_frame_a', note='Stands on the counter of stall_frame_a, same origin and turn.')
        M[n].pop('states', None)
    M['stall_goods_meat_a']['note'] = ('The butcher\'s stall. Stands on the counter of stall_frame_a, same origin and turn: a meat rail runs post to post just under '
                                       'the front lintel (2.06, strapped up to it), with two hams, a flitch of bacon and strings of sausages on hooks; on the counter a chopping block '
                                       'with a cleaver in it, a tied joint on a board and a tray of chops. Fits stall_double_a and the stall_run_* bays the same way.')
    M['stall_goods_harvest_a']['season'] = 'autumn'; M['stall_goods_flowers_a']['season'] = 'spring'
    M['stall_goods_produce_a']['theme'] = 'produce'; M['stall_goods_pots_a']['theme'] = 'pottery'
    M['stall_frame_a']['set'] = ['stall_frame_a', 'stall_cloth_red_a | stall_cloth_blue_a', 'stall_goods_* (theme: produce, pottery, fish, cloth, bread, books, meat)']
    # boats at their moorings ride the swell: a slow one-pixel bob (kind bob). The canopy cloth keeps the boat's spec,
    # so placed on the same spot it shares the boat's phase and the two move as one.
    for k, f in (('boat_fishing_a', 0.16), ('boat_landing_a', 0.2), ('boat_canopy_a', 0.14), ('boat_canopy_cloth_a', 0.14)):
        M[k]['loop'] = dict(kind='bob', amp=1, freq=f)
    M['boat_canopy_cloth_a']['in_water'] = False   # it stands on its boat: alone it's staged dry (CONVENTIONS "Pieces in water")
    castle_props_meta(add_t, add_q, M)
    trades_meta(M)
    life_meta(M, add, add_t)
    square_props_meta(M)
    capstan_meta(M)
    market_meta(M)
    salvage_meta(add)
    fishery_meta(M, add)
    return M
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'castle.py')).read())   # the castle's yard and siege props
META['pieces'] = meta()

def layer(name, m, lo, hi):
    """kit.json `layer`: a stall's cloth is the `crown` over its counter; pieces with their own roof on posts from the
    ground (the well's canopy, the woodsheds) are `whole`; everything else stands on the ground, `ground`."""
    if name.startswith('stall_cloth_') or name.startswith('parasol_table_') or name == 'boat_canopy_cloth_a': return 'crown'
    if name.startswith(('stall_shambles_', 'stall_lean_')): return 'whole'
    if name in ('well_canopy_a', 'woodshed_a', 'woodshed_b', 'awning_pole_a', 'awning_pole_b', 'mess_fly_a', 'forge_hood_a', 'forge_b') or name.startswith('pergola_'): return 'whole'
    return 'ground'

if __name__ == '__main__':
    run('props', build, META, layer=layer, occluders=True)
    # The arch lamp is wide and tall but only bars: it doesn't hide a hero (request lamppost_arch_a), so drop the
    # `occludes` its bounds earn it, after run() has written kit.json.
    import json, kitlib
    kp = os.path.join(kitlib.OUT, 'kit.json'); km = json.load(open(kp))
    if 'lamppost_arch_a' in km['pieces']: km['pieces']['lamppost_arch_a'].pop('occludes', None)
    json.dump(km, open(kp, 'w'), indent=1)
