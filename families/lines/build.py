"""Family: lines. Fences, low stone walls, hedges, town wall: span, post, corner,
end, gate. See docs/brief-lines-ground.md and families/lines/README.md (how a generator fills a run).

  blender -b -P families/lines/build.py     (or: make build FAMILY=lines)

Frame (Blender, Z up): a line runs along X. Its OUTER face is the plane y = 0 and faces +Y
(glTF -Z); the body stands behind it (y < 0, the inside). Origin: bottom centre of the outer
face, on the run line, like a wall bay. Spans are 2.5 long (short spans 1.25) and carry half a
post at each end where the type has posts, so two neighbours make one post.

Corners: origin on the corner of the two outer lines. Both pieces have their outward faces on +X
and +Y (glTF +X and -Z), like the houses' outside corner.
- corner_out (convex: the outside wraps round it): the two runs leave the origin along -X and -Y.
- corner_in (concave: the outside is inside the turn): the runs leave along +X and +Y.
In both the runs go right up to the origin; the corner piece covers or fills the square where they
meet. Every piece below is placed by hand.
"""
import sys, os
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'shared'))
sys.path.insert(0, os.path.join(HERE, '..', 'props'))
from kitlib import *
import kitlib
exec(open(os.path.join(HERE, 'draw.py')).read(), {'__file__': os.path.join(HERE, 'draw.py'), '__name__': 'lines_draw'})

MATS['grass.101'] = 'lines/hedge_leaves'      # clipped hedge
MATS['stone.101'] = 'lines/townwall_blocks'   # town wall masonry
MATS['pine'] = None                           # moss, flat
MATS['stone.102'] = 'lines/wall_calm'         # wall redesign: calm face
MATS['stone.103'] = 'lines/wall_dress'        # dressed stone: quoins, courses, coping
MATS['stone.104'] = 'lines/wall_calm_base'    # the darker base
MATS['steel'] = None
MATS['bone.105'] = None                      # bollard rope, flat (chain: the steel colourway)
MATS['steel.106'] = 'landmarks/slate_quiet'  # the tall wall's walk roof: landmarks' quiet slate, reused
MATS['wood.101'] = 'lines/wattle'            # woven hazel hurdle (request hurdle_span_a)
MATS['gold.101'] = 'props/hay'               # the pen's hay rack (request hurdle_pen_a): props' hay, reused
MATS['blue.101'] = 'props/water'             # the pen's water trough (request hurdle_pen_a): props' water, reused

def octo(cx, cy, r, ry=None):
    """Octagon (x, y) centred on cx, cy: a post, ball or turret in plan."""
    ry = r if ry is None else ry
    return [(cx + r * math.cos(math.radians(22.5 + 45 * i)), cy + ry * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]

def chamfer(x0, y0, x1, y1, c):
    """A rectangle in plan with its corners cut by c (clipped hedge, rounded pier)."""
    return [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]

# ================================================================ fence (paling)
# Posts, then two rails nailed to the posts' outer faces, then pales nailed to the rails. Outside
# shows pales; inside shows posts and rails. Depth 0.20: posts y -0.20..-0.08, rails -0.08..-0.04,
# pales -0.04..0. Pales 0.13 wide on a 0.208 pitch (12 to a span), pointed, standing 0.10 clear of
# the ground so grass shows under them.
FD = 0.20
PITCH = 2.5 / 12
def pale(xc, top, w=0.13, point=0.07, flat=False):
    x0, x1 = xc - w / 2, xc + w / 2
    poly = [(x0, 0.10), (x1, 0.10), (x1, top), (x0, top)] if flat else [(x0, 0.10), (x1, 0.10), (x1, top - point), (xc, top), (x0, top - point)]
    return ('pxz', 'wood', poly, -0.04, 0.0, 3)

def fence_span(L, tops, missing=(), flat=(), centre_post=True, lean=None):
    h = L / 2
    p = [('wood', (-h, -0.20, 0.0), (-h + 0.07, -0.08, 1.10), 'z'),        # half-posts: neighbours make a 0.14 post
         ('wood', (h - 0.07, -0.20, 0.0), (h, -0.08, 1.10), 'z'),
         ('wood', (-h, -0.21, 1.10), (-h + 0.08, -0.07, 1.14), 'x'),       # half-caps
         ('wood', (h - 0.08, -0.21, 1.10), (h, -0.07, 1.14), 'x'),
         ('wood', (-h, -0.08, 0.28), (h, -0.04, 0.38), 'x'),               # low rail
         ('wood', (-h, -0.08, 0.78), (h, -0.04, 0.88), 'x')]               # high rail
    if centre_post:
        p += [('wood', (-0.07, -0.20, 0.0), (0.07, -0.08, 1.10), 'z'), ('wood', (-0.08, -0.21, 1.10), (0.08, -0.07, 1.14), 'x')]
    n = round(L / PITCH)
    for k in range(n):
        if k in missing: continue
        p.append(pale(-h + PITCH / 2 + k * PITCH, tops[k], flat=k in flat))
    return p

FENCE_TOPS_A = [1.00, 1.02, 1.00, 1.03, 1.01, 1.00, 1.02, 1.00, 1.01, 1.03, 1.00, 1.02]
FENCE_TOPS_B = [1.01, 1.00, 1.03, 1.00, 1.02, 0.99, 1.01, 1.03, 0.84, 1.00, 1.02, 1.00]   # pale 8 snapped off
FENCE_TOPS_C = [1.06, 1.03, 1.00, 0.98, 0.96, 0.95, 0.95, 0.96, 0.98, 1.00, 1.03, 1.06]   # dips to the middle

def fence_post(x0, x1, y0, y1, top, cap=0.02):
    return [('wood', (x0, y0, 0.0), (x1, y1, top), 'z'),
            ('wood', (x0 - cap, y0 - cap, top), (x1 + cap, y1 + cap, top + 0.05), 'x'),
            ('pxy', 'wood', octo((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) * 0.32), top + 0.05, top + 0.10)]   # a turned knob

def gate_leaf(x0, x1, tops, hinge_left=True):
    """A paling gate leaf from x0 to x1: two ledges and a brace behind its pales."""
    p = [('wood', (x0 + 0.02, -0.08, 0.22), (x1 - 0.02, -0.04, 0.32), 'x'),
         ('wood', (x0 + 0.02, -0.08, 0.80), (x1 - 0.02, -0.04, 0.90), 'x')]
    a, b = ((x0 + 0.10, 0.32), (x1 - 0.10, 0.80)) if hinge_left else ((x1 - 0.10, 0.32), (x0 + 0.10, 0.80))
    p.append(('beam', 'wood', a, b, 0.08, (-0.08, -0.045)))
    n = len(tops); pitch = (x1 - x0) / n
    for k in range(n): p.append(pale(x0 + pitch * (k + 0.5), tops[k], w=pitch - 0.06))
    p.append(('steel', (x0 + 0.03 if hinge_left else x1 - 0.20, -0.004, 0.27), (x0 + 0.20 if hinge_left else x1 - 0.03, 0.006, 0.30), 'x'))   # hinge straps
    p.append(('steel', (x0 + 0.03 if hinge_left else x1 - 0.20, -0.004, 0.83), (x0 + 0.20 if hinge_left else x1 - 0.03, 0.006, 0.86), 'x'))
    return p

# ================================================================ wattle hurdles (request hurdle_span_a, sandbox-hamlet-edge)
# The cheap moveable fence of sheep pens and kitchen gardens: hazel rods woven through upright sails,
# one hurdle to a 2.5 span, in the fence's run frame (outer face y = 0, body behind, origin bottom centre
# of the outer line) so lineRun lays it like fence_span_a. The panel is the wattle drawing on a slab
# 0.06 thick (y -0.105..-0.045), standing 0.05 clear of the ground on its sails, 0.98 to the top; a
# thicker twisted binder runs along the top and the foot. The hurdle stops 0.03 short of each span end,
# so two neighbours leave a 0.06 slot for the stake (hurdle_post_a) they're tied to. A twilly hole near
# the top middle, where a carrier puts his arm through. Sails are rough rods (the wood ramp, flat timber)
# poking a few cm above the top binder and driven into the ground below the foot.
HY0, HY1 = -0.105, -0.045               # panel depth
HYC = (HY0 + HY1) / 2
HD = 0.15
def hurdle(x0, x1, top=0.98, foot=0.05, sails=10, tilt=0.0, hole=0.0):
    """A wattle hurdle from x0 to x1. tilt raises the top at x1 (a hurdle not quite level). hole: the x of
    the twilly hole, a hand-hold through the panel just under the top binder (the panel is built round it)."""
    W = x1 - x0
    zt = lambda x: top + tilt * (x - x0) / W
    ha, hb = hole - 0.09, hole + 0.09
    pan = lambda a, b, lo, hi: ('pxz', 'wood.101', [(a, lo(a)), (b, lo(b)), (b, hi(b)), (a, hi(a))], HY0, HY1, 3)
    up = lambda x: zt(x) - 0.06
    p = [pan(x0, ha, lambda x: foot, up), pan(hb, x1, lambda x: foot, up),
         pan(ha, hb, lambda x: foot, lambda x: zt(x) - 0.25), pan(ha, hb, lambda x: zt(x) - 0.12, up),
         ('pxz', 'wood', [(x0, foot - 0.01), (x1, foot - 0.01), (x1, foot + 0.07), (x0, foot + 0.07)], HY0 - 0.012, HY1 + 0.012, 1),        # foot binder
         ('pxz', 'wood', [(x0, zt(x0) - 0.08), (x1, zt(x1) - 0.08), (x1, zt(x1)), (x0, zt(x0))], HY0 - 0.015, HY1 + 0.015, 1)]               # top binder, twisted rods
    for k in range(sails):
        xc = x0 + 0.03 + k * (W - 0.06) / (sails - 1)
        w = 0.065 if k in (0, sails - 1) else 0.045           # the end sails are stouter
        lift = 0.06 if k % 3 else 0.09
        p.append(('pxz', 'wood', [(xc - w / 2, 0.0), (xc + w / 2, 0.0), (xc + w / 2, zt(xc) + lift - 0.02), (xc, zt(xc) + lift), (xc - w / 2, zt(xc) + lift - 0.02)],
                  HYC - w / 2, HYC + w / 2, 3))
    return p

def hurdle_post(xc=0.0, top=1.16):
    """A rough split stake at a joint, driven in on the panel line, with two withy ties round it."""
    return [('pxy', 'wood', octo(xc, HYC, 0.055), 0.0, top - 0.06),
            ('pxy', 'wood', [(x, y) for x, y in octo(xc, HYC, 0.045)], top - 0.06, top),                   # the split, weathered top
            ('pxy', 'wood.101', octo(xc, HYC, 0.075, 0.06), 0.30, 0.37),                                    # withy ties: twisted hazel rings
            ('pxy', 'wood.101', octo(xc, HYC, 0.075, 0.06), 0.82, 0.89)]

def gate_hurdle(x0, x1, top=0.98, foot=0.10):
    """A gate hurdle: the sheep fold's open, framed hurdle of split ash. Two heads (stiles), five bars
    closer at the foot (lambs), a middle upright and two braces from its foot up to the heads."""
    y0, y1 = HY0 + 0.005, HY1 - 0.005
    p = [('wood', (x0, y0, foot), (x0 + 0.07, y1, top + 0.04), 'z'), ('wood', (x1 - 0.07, y0, foot), (x1, y1, top + 0.04), 'z')]
    for z in (foot + 0.04, foot + 0.20, foot + 0.38, foot + 0.60, top - 0.09):
        p.append(('wood', (x0 + 0.07, y0 - 0.012, z), (x1 - 0.07, y1 + 0.012, z + 0.075), 'x'))
    xm = (x0 + x1) / 2
    p.append(('wood', (xm - 0.035, y1 + 0.012, foot + 0.04), (xm + 0.035, y1 + 0.03, top - 0.015), 'z'))     # middle upright, on the outer face
    p.append(('beam', 'wood', (xm - 0.06, foot + 0.12), (x0 + 0.14, top - 0.06), 0.06, (y1 + 0.012, y1 + 0.03)))   # braces
    p.append(('beam', 'wood', (xm + 0.06, foot + 0.12), (x1 - 0.14, top - 0.06), 0.06, (y1 + 0.012, y1 + 0.03)))
    return p

def hurdle_gate_parts():
    """hurdle_gate_a: two stakes inside the span ends with withy rings, a gate hurdle hung between them, shut."""
    hg = hurdle_post(-1.17, 1.20) + hurdle_post(1.17, 1.20) + gate_hurdle(-1.08, 1.08)
    hg += [('pxy', 'wood.101', octo(-1.12, HYC, 0.10, 0.06), z, z + 0.07) for z in (0.22, 0.86)]   # the withy rings it hangs on
    hg.append(('pxy', 'wood.101', octo(1.12, HYC, 0.10, 0.06), 0.62, 0.69))                     # and the ring that shuts it
    return hg

def hurdle_corner(cx=HYC, cy=HYC, top=1.18):
    """The corner stake (request hurdle_pen_a): a stouter split stake where the two panel lines cross, so both
    hurdles' ends tie to it; three withy ties, wider than a joint's, hugging both panels."""
    return [('pxy', 'wood', octo(cx, cy, 0.065), 0.0, top - 0.06),
            ('pxy', 'wood', octo(cx, cy, 0.052), top - 0.06, top),
            ('pxy', 'wood.101', octo(cx, cy, 0.085), 0.28, 0.35),
            ('pxy', 'wood.101', octo(cx, cy, 0.085), 0.58, 0.65),
            ('pxy', 'wood.101', octo(cx, cy, 0.085), 0.84, 0.91)]

# ---- the ox pen (request hurdle_pen_a): a square of eight hurdle spans 5.0 a side, the gate in the front
# (+Y, glTF -Z) side's right span, a corner stake at each corner and a joint stake mid-side; inside, a hay rack
# (a cratch: a V of slats on two trestle ends, full of hay) against the back and a plank water trough along the left.
# Each side is the line pieces in their own run frame (outer face y = 0, body behind), turned into place, so the
# pen is exactly what lineRun lays from hurdle_span_a/_b, hurdle_post_a, hurdle_gate_a and hurdle_corner_a.
PEN = 2.5            # half the pen's side (outer lines at +-2.5)

def hay_rack(L=1.5):
    """A free-standing cratch, long axis X, centred on the origin: two trestle ends (two legs, a cross bar and a
    bottom rail between them), a V of slats from the bottom rail up to two top rails, full of hay."""
    h = L / 2; p = []
    for x in (-h, h - 0.07):
        for y in (-0.33, 0.26):
            p.append(('wood', (x, y, 0.0), (x + 0.07, y + 0.07, 1.16), 'z'))                               # legs
        p.append(('wood', (x - 0.005, -0.34, 0.48), (x + 0.075, 0.34, 0.55), 'y'))                         # cross bar
    p.append(('wood', (-h, -0.035, 0.52), (h, 0.035, 0.59), 'x'))                                         # bottom rail
    for y in (-0.33, 0.26): p.append(('wood', (-h - 0.03, y, 1.08), (h + 0.03, y + 0.07, 1.15), 'x'))     # top rails
    p.append(('ext', 'gold.101', [(-0.27, 1.04), (0.0, 0.60), (0.27, 1.04), (0.20, 1.14), (0.0, 1.18), (-0.20, 1.14)], -h + 0.08, h - 0.08, 4))   # the hay
    n = 7
    for k in range(n):
        x = -h + 0.14 + k * (L - 0.28) / (n - 1)
        for sgn in (-1, 1):   # slats from the bottom rail out to each top rail, in front of the hay
            p.append(('beam_y', 'wood', (sgn * 0.02, 0.56), (sgn * 0.30, 1.12), 0.0625, (x - 0.03, x + 0.03)))
    return p

def water_trough(L=1.4):
    """A plank trough on two feet, long axis X, centred on the origin, banded with iron and full of water."""
    hx, hy, H = L / 2, 0.24, 0.42
    p = [('wood.001', (-hx, -hy, 0.06), (hx, -hy + 0.05, H), 'x'), ('wood.001', (-hx, hy - 0.05, 0.06), (hx, hy, H), 'x'),
         ('wood.001', (-hx, -hy + 0.05, 0.06), (-hx + 0.05, hy - 0.05, H - 0.01), 'y'), ('wood.001', (hx - 0.05, -hy + 0.05, 0.06), (hx, hy - 0.05, H - 0.01), 'y'),
         ('wood.001', (-hx + 0.05, -hy + 0.05, 0.06), (hx - 0.05, hy - 0.05, 0.12), 'x'),
         ('blue.101', (-hx + 0.05, -hy + 0.05, 0.30), (hx - 0.05, hy - 0.05, 0.34), None)]
    for x in (-hx + 0.20, hx - 0.20):
        p.append(('wood', (x - 0.06, -hy - 0.04, 0.0), (x + 0.06, hy + 0.04, 0.08), 'y'))                # feet
        p += [('steel', (x - 0.03, -hy - 0.012, 0.08), (x + 0.03, -hy + 0.01, H + 0.012), None), ('steel', (x - 0.03, hy - 0.01, 0.08), (x + 0.03, hy + 0.012, H + 0.012), None)]
    return p

def compose(name, groups):
    """One piece from groups of parts, each (parts, turn in degrees about Z, (dx, dy)): every group is built in
    its own frame (so its UVs and grain are its own), turned and moved into place, then all are joined."""
    obs = []
    for i, (parts, rot, (dx, dy)) in enumerate(groups):
        ob = piece(f'{name}__{i}', parts)
        ob.rotation_euler = (0, 0, math.radians(rot)); ob.location = (dx, dy, 0)
        obs.append(ob)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in obs: ob.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=False)
    bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = name; ob.data.name = name
    return ob

def hurdle_pen():
    a = lambda x0, x1: hurdle(x0, x1)
    b = lambda x0, x1, hole: hurdle(x0, x1, top=0.96, tilt=0.05, sails=9, hole=hole)
    front = hurdle(-2.47, -0.03) + shift(hurdle_gate_parts(), 1.25)                       # the gate's left stake ties the joint
    back = a(-2.47, -0.03) + b(0.03, 2.47, 1.13) + hurdle_post(0.0)
    left = b(-2.47, -0.03, -1.37) + a(0.03, 2.47) + hurdle_post(0.0)
    right = a(-2.47, -0.03) + a(0.03, 2.47) + hurdle_post(0.0)
    c = PEN + HYC
    corners = hurdle_corner(c, c) + hurdle_corner(-c, c) + hurdle_corner(c, -c) + hurdle_corner(-c, -c)
    return compose('hurdle_pen_a', [(front, 0, (0, PEN)), (back, 180, (0, -PEN)), (right, -90, (PEN, 0)), (left, 90, (-PEN, 0)),
                                    (corners, 0, (0, 0)),
                                    (hay_rack(), 0, (0.55, -1.95)),       # against the back, the oxen's heads to it
                                    (water_trough(), 90, (-1.90, 0.20))])  # along the left side

# ================================================================ iron railings (request fence_iron_span_a)
# Wrought-iron railings on a low dressed-stone kerb, for a churchyard or a good street. Kerb 0.24
# deep (y -0.24..0) and 0.27 high, two stones to a span. The railing stands on the kerb's centre
# line (y -0.12): two flat rails and 15 square bars on a 2.5/16 pitch, each 0.0625 (2 texels) so it
# survives the squash, ending in a spear head 3 texels wide. Half-standards at the span ends make a
# plain 0.125 standard with the neighbour. All iron is the steel ramp, flat and dark.
IK, IY, IB = 0.24, -0.12, 0.0625       # kerb depth, railing line, bar size
def iron_kerb(x0, x1, stones, top=0.27, d=IK, gap=0.015):
    prof = [(-d, 0.0), (0.0, 0.0), (0.0, top - 0.05), (-0.03, top), (-d + 0.03, top), (-d, top - 0.05)]
    p = []; L = (x1 - x0) / stones
    for k in range(stones):
        p.append(('ext', 'stone.001', prof, x0 + k * L + gap / 2, x0 + (k + 1) * L - gap / 2, 4))
    return p

def spear(xc, z, y=IY, w=0.10, h=0.13):
    """A spear head on a bar: a collar, then a flat leaf-shaped point, 3 texels wide, 2 deep."""
    return [('steel', (xc - 0.045, y - 0.045, z - 0.03), (xc + 0.045, y + 0.045, z), None),
            ('pxz', 'steel', [(xc - 0.016, z), (xc + 0.016, z), (xc + w / 2, z + h * 0.35), (xc, z + h), (xc - w / 2, z + h * 0.35)], y - IB / 2, y + IB / 2, 3)]

def iron_bar(xc, z0, z1, y=IY, head=True):
    p = [('steel', (xc - IB / 2, y - IB / 2, z0), (xc + IB / 2, y + IB / 2, z1), 'z')]
    return p + (spear(xc, z1) if head else [])

def iron_span(L=2.5, n=16, top=1.17):
    h = L / 2; pitch = L / n
    p = iron_kerb(-h, h, 2)
    p += [('steel', (-h, IY - 0.04, 0.36), (h, IY + 0.04, 0.36 + IB), 'x'),        # bottom rail
          ('steel', (-h, IY - 0.04, 1.00), (h, IY + 0.04, 1.00 + IB), 'x'),        # top rail
          ('steel', (-h, IY - IB, 0.25), (-h + IB, IY + IB, 1.10), 'z'),           # half-standards
          ('steel', (h - IB, IY - IB, 0.25), (h, IY + IB, 1.10), 'z'),
          ('steel', (-h, IY - 0.075, 1.10), (-h + 0.075, IY + 0.075, 1.14), 'x'),
          ('steel', (h - 0.075, IY - 0.075, 1.10), (h, IY + 0.075, 1.14), 'x')]
    for k in range(1, n):
        p += iron_bar(-h + k * pitch, 0.26, top)
    return p

def iron_post(cx, cy, block=0.30):
    """A heavy iron standard on a kerb block: 0.14 square, a collar, an urn and a ball finial."""
    b = block / 2
    return [('stone.001', (cx - b, cy - b, 0.0), (cx + b, cy + b, 0.31), None),
            ('stone.001', (cx - b + 0.03, cy - b + 0.03, 0.31), (cx + b - 0.03, cy + b - 0.03, 0.35), None),
            ('steel', (cx - 0.07, cy - 0.07, 0.35), (cx + 0.07, cy + 0.07, 1.22), 'z'),
            ('steel', (cx - 0.095, cy - 0.095, 1.22), (cx + 0.095, cy + 0.095, 1.27), None),
            ('pxy', 'steel', octo(cx, cy, 0.06), 1.27, 1.31),
            ('pxy', 'steel', octo(cx, cy, 0.09), 1.31, 1.40),
            ('pxy', 'steel', octo(cx, cy, 0.05), 1.40, 1.43),
            ('pxy', 'steel', octo(cx, cy, 0.06), 1.43, 1.52)]

def iron_gate_leaf(x0, x1, hinge_left=True):
    """One leaf of an iron gate: a frame of 2-texel flats, bars rising toward the meeting stile, a
    band of lozenges (a scroll band) between the top rail and a band rail."""
    p = [('steel', (x0, IY - IB / 2, 0.10), (x1, IY + IB / 2, 0.10 + IB), 'x'),
         ('steel', (x0, IY - IB / 2, 0.42), (x1, IY + IB / 2, 0.42 + IB), 'x'),
         ('steel', (x0, IY - IB / 2, 1.02), (x1, IY + IB / 2, 1.02 + IB), 'x'),
         ('steel', (x0, IY - IB / 2, 0.86), (x1, IY + IB / 2, 0.86 + IB * 0.7), 'x')]
    hx, mx = (x0, x1) if hinge_left else (x1, x0)
    p += [('steel', (min(hx, hx + (0.08 if hinge_left else -0.08)), IY - 0.04, 0.06), (max(hx, hx + (0.08 if hinge_left else -0.08)), IY + 0.04, 1.30), 'z')]   # hinge stile
    n = 6; w = x1 - x0
    for k in range(n):
        f = (k + 0.5) / n
        xc = x0 + w * f
        t = f if hinge_left else 1 - f            # 0 at the hinge, 1 at the meeting stile
        p += iron_bar(xc, 0.10, 1.22 + 0.22 * t * t)
    p += iron_bar(mx + (-0.035 if hinge_left else 0.035), 0.10, 1.46)              # meeting stile
    for k in range(n):                                                                # lozenges in the band
        xc = x0 + w * (k + 1) / n if hinge_left else x0 + w * k / n
        if abs(xc - mx) < 0.05 or abs(xc - hx) < 0.05: continue
        p.append(('pxz', 'steel', [(xc, 0.895), (xc + 0.05, 0.96), (xc, 1.025), (xc - 0.05, 0.96)], IY - 0.025, IY + 0.025, 3))
    return p

def iron_gate():
    """gate_iron_a: two stone piers with ball finials inside the span's ends, a flush threshold, two leaves."""
    p = pier(-1.25, -0.85, IY - 0.20, IY + 0.20, 1.45, ball=True) + pier(0.85, 1.25, IY - 0.20, IY + 0.20, 1.45, ball=True)
    p += iron_kerb(-1.25, -0.85, 1) + iron_kerb(0.85, 1.25, 1)
    p.append(('stone.001', (-0.85, IY - 0.14, 0.0), (0.85, IY + 0.14, 0.04), None))  # threshold
    p += iron_gate_leaf(-0.84, -0.01, True) + iron_gate_leaf(0.01, 0.84, False)
    p.append(('steel', (-0.05, IY - 0.05, 0.62), (0.05, IY + 0.05, 0.74), None))    # latch box
    for sx in (-1, 1):                                                                 # pintles into the piers
        for z in (0.22, 1.10):
            a, b = sorted((sx * 0.84, sx * 0.86)); p.append(('steel', (a, IY - 0.03, z), (b, IY + 0.03, z + 0.06), None))
    return p

# ================================================================ low stone wall
# Rubble body 0.45 thick on a footing course 3 cm proud each side, under saddleback coping stones
# (a ridge down the middle, two lit slopes), each stone its own length and ridge height so the top
# line is uneven. Two-sided.
LD = 0.45
def coping(x0, lens, ridges, gap=0.015, skip=()):
    p = []; x = x0
    for i, (l, r) in enumerate(zip(lens, ridges)):
        if i not in skip:
            prof = [(-0.50, 0.84), (0.05, 0.84), (0.05, 0.92), (-0.225, r), (-0.50, 0.92)]
            p.append(('ext', 'stone.001', prof, x + gap / 2, x + l - gap / 2, 4))
        x += l
    return p

def lowwall_span(L, lens, ridges, skip=(), extra=()):
    h = L / 2
    return [('stone', (-h, -0.48, 0.0), (h, 0.03, 0.16), None),     # footing course
            ('stone', (-h, -0.45, 0.14), (h, 0.0, 0.86), None),     # rubble body
            ] + coping(-h, lens, ridges, skip=skip) + list(extra)

def pier(x0, x1, y0, y1, top, ball=False):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    p = [('stone.001', (x0, y0, 0.0), (x1, y1, top), None),
         ('stone.001', (x0 - 0.05, y0 - 0.05, top), (x1 + 0.05, y1 + 0.05, top + 0.10), None)]   # cap, oversailing
    if ball:
        r = (x1 - x0) * 0.30
        p += [('pxy', 'stone.001', octo(cx, cy, r * 0.7), top + 0.10, top + 0.15),
              ('pxy', 'stone.001', octo(cx, cy, r), top + 0.15, top + 0.43),
              ('pxy', 'stone.001', octo(cx, cy, r * 0.65), top + 0.43, top + 0.50)]
    return p

# ================================================================ hedge
# A clipped box hedge 0.84 deep and 1.30 tall, slightly bulging, its upper edges clipped back.
# Clumps stand proud on the face and top at hand-picked places so the silhouette is not a ruler.
HD = 0.84
HEDGE_PROF = [(-0.80, 0.0), (0.0, 0.0), (0.04, 0.30), (0.04, 1.08), (-0.08, 1.30), (-0.72, 1.30), (-0.84, 1.08), (-0.84, 0.30)]
def lump_face(x, z, w, hgt, y_face, d, back=False):
    """A clump on a vertical face: a flat hexagon in (x, z), d proud of the face at y_face."""
    poly = [(x - w / 2, z), (x - w / 4, z - hgt / 2), (x + w / 4, z - hgt / 2), (x + w / 2, z), (x + w / 4, z + hgt / 2), (x - w / 4, z + hgt / 2)]
    return ('pxz', 'grass.101', poly, (y_face - d) if back else y_face - 0.04, (y_face + 0.04) if back else y_face + d, 1)
def lump_top(x, y, w, dpt, z0=1.24, z1=1.37):
    poly = [(x - w / 2, y), (x - w / 4, y - dpt / 2), (x + w / 4, y - dpt / 2), (x + w / 2, y), (x + w / 4, y + dpt / 2), (x - w / 4, y + dpt / 2)]
    return ('pxy', 'grass.101', poly, z0, z1)

def hedge_span(L, front, top, back=()):
    h = L / 2
    p = [('ext', 'grass.101', HEDGE_PROF, -h, h, 4)]
    p += [lump_face(x, z, w, hh, 0.04, d) for x, z, w, hh, d in front]
    p += [lump_face(x, z, w, hh, -0.84, d, back=True) for x, z, w, hh, d in back]
    p += [lump_top(x, y, w, dd) for x, y, w, dd in top]
    return p

def hedge_block(x0, y0, x1, y1, top=1.30):
    """A clipped hedge block in plan: chamfered body to 1.08, a top tier set in to `top`."""
    return [('pxy', 'grass.101', chamfer(x0, y0, x1, y1, 0.12), 0.0, top - 0.22),
            ('pxy', 'grass.101', chamfer(x0 + 0.10, y0 + 0.10, x1 - 0.10, y1 - 0.10, 0.10), top - 0.24, top)]

# ================================================================ town wall
# 1.60 thick, the walk at 4.20 behind a parapet 0.40 thick; merlons 0.70 wide on a 1.25 rhythm
# (crenels 0.55, one centred on every span joint, so runs of any spans keep the rhythm). A battered
# plinth on both faces, a string course under the parapet, a kerb on the walk's town side.
TD = 1.60
WALK = 4.20
PLINTH_PROF = [(-1.70, 0.0), (0.25, 0.0), (0.25, 0.40), (0.0, 0.62), (-1.60, 0.62), (-1.70, 0.52)]
def merlon(x0, x1, y0=-0.40, y1=0.0, z0=5.03, z1=5.75):
    return [('stone.101', (x0, y0, z0), (x1, y1, z1), None),
            ('stone.001', (x0 - 0.02, y0 - 0.03, z1), (x1 + 0.02, y1 + 0.03, z1 + 0.10), None)]

def townwall_span(L, extra=(), cut=()):
    h = L / 2
    p = [('ext', 'stone.101', PLINTH_PROF, -h, h, 4),
         ('stone.101', (-h, -TD, 0.40), (h, 0.0, 4.12), None),           # body
         ('stone.001', (-h, -0.42, 4.05), (h, 0.08, 4.24), None),       # string course under the parapet
         ('stone.101', (-h, -TD, 4.10), (h, -0.40, WALK), None),        # walk paving (the wall's own blocks: ashlar read as a dark checker from above)
         ('stone.001', (-h, -1.62, 4.10), (h, -1.45, 4.38), None),      # kerb on the town side of the walk
         ('stone.101', (-h, -0.40, 4.20), (h, 0.0, 4.97), None),        # parapet
         ('stone.001', (-h, -0.43, 4.97), (h, 0.03, 5.03), None)]       # parapet coping (the crenel sills)
    k = 0
    while -h + 1.25 * k < h - 0.01:
        c = -h + 0.625 + 1.25 * k
        p += merlon(c - 0.35, c + 0.35); k += 1
    return p + list(extra)

def slit(x, z0, z1, y=0.0, face=1):
    """An arrow slit on a face at y (face +1 outward, -1 inward): dark slot in a dressed surround."""
    s = face
    return [('ink', (x - 0.05, y - 0.004 * s if s > 0 else y - 0.012, z0), (x + 0.05, y + 0.012 if s > 0 else y + 0.004, z1), None),
            ('stone.001', (x - 0.14, min(y, y + 0.05 * s), z0 - 0.10), (x + 0.14, max(y, y + 0.05 * s), z0), None),
            ('stone.001', (x - 0.14, min(y, y + 0.05 * s), z1), (x + 0.14, max(y, y + 0.05 * s), z1 + 0.10), None)]

def putlog(x, z, y, face=1):
    """A put-log hole (scaffold socket): a small dark square on the face."""
    return ('ink', (x - 0.07, y - 0.004 if face > 0 else y - 0.012, z - 0.07), (x + 0.07, y + 0.012 if face > 0 else y + 0.004, z + 0.07), None)

# ================================================================ town wall: one massing, a finish parameter
# The finish is t1, chosen from a sheet of treatments. The builders
# still take the finish as a parameter, so a later change of finish only swaps STY. Every one shares: a dark plinth with a
# chamfered top (0-0.86), calm faces, a dressed string course at 4.02-4.22 standing 0.10 proud (a
# shadow line under it), a dressed coping at 5.00-5.10 over the parapet, merlons 0.75 wide on a
# 1.25 rhythm with dressed caps. Detail only at edges: quoins, slits, the gate arch.
#   t1 crenellated: calm ashlar; square towers and turrets, crenellated like the wall
#   t2 limewashed: pale render with the same stone dressings; round towers and turrets, slate cones
#   t3 roofed: calm ashlar; towers, turrets and the gatehouse under timber hoardings and tile roofs
STY = {'t1': dict(face='stone.102', top='cren', shape='square'),
       't2': dict(face='bone', top='cone', shape='round'),
       't3': dict(face='stone.102', top='roof', shape='square')}
BASE, DRESS = 'stone.104', 'stone.103'
def merlons_x(x0, x1, y0, y1, z0, face, n=None):
    """Merlons along X between x0..x1, corner merlons at both ends, on a ~1.25 rhythm."""
    L = x1 - x0; n = n or max(2, round(L / 1.25) + 1); out = []
    for k in range(n):
        c = x0 + 0.375 + (L - 0.75) * k / (n - 1)
        out += [(face, (c - 0.375, y0, z0), (c + 0.375, y1, z0 + 0.75), None), (DRESS, (c - 0.415, y0 - 0.04, z0 + 0.75), (c + 0.415, y1 + 0.04, z0 + 0.85), None)]
    return out
def merlons_y(y0, y1, x0, x1, z0, face, n=None):
    L = y1 - y0; n = n or max(2, round(L / 1.25) + 1); out = []
    for k in range(1, n - 1):   # the corners come from the X runs
        c = y0 + 0.375 + (L - 0.75) * k / (n - 1)
        out += [(face, (x0, c - 0.375, z0), (x1, c + 0.375, z0 + 0.75), None), (DRESS, (x0 - 0.04, c - 0.415, z0 + 0.75), (x1 + 0.04, c + 0.415, z0 + 0.85), None)]
    return out
def box_top(x0, y0, x1, y1, z, face):
    """A flat crenellated top on a rectangle in plan: coping, then merlons round the edge."""
    return ([(DRESS, (x0 - 0.06, y0 - 0.06, z), (x1 + 0.06, y1 + 0.06, z + 0.10), None)]
            + merlons_x(x0, x1, y0, y0 + 0.35, z + 0.10, face) + merlons_x(x0, x1, y1 - 0.35, y1, z + 0.10, face)
            + merlons_y(y0, y1, x0, x0 + 0.35, z + 0.10, face) + merlons_y(y0, y1, x1 - 0.35, x1, z + 0.10, face))
def cone(cx, cy, r, z):
    """A slate cone in pixel steps, with a finial."""
    out, k = [], 0
    while r > 0.12:
        out.append(('pxy', 'steel', octo(cx, cy, r), z, z + 0.32)); z += 0.32; r *= 0.76; k += 1
    return out + [('pxy', 'steel', octo(cx, cy, 0.06), z, z + 0.45)]
def hoard_roof(x0, y0, x1, y1, z):
    """A timber hoarding oversailing the top, then a tile roof ridged along the longer side."""
    out = [('wood.001', (x0 - 0.18, y0 - 0.18, z), (x1 + 0.18, y1 + 0.18, z + 0.70), 'z')]
    for k in range(int((x1 - x0) / 0.6)):   # dark slots in the hoarding
        x = x0 + 0.30 + k * 0.6
        out += [('ink', (x - 0.06, y0 - 0.19, z + 0.25), (x + 0.06, y0 - 0.17, z + 0.50), None), ('ink', (x - 0.06, y1 + 0.17, z + 0.25), (x + 0.06, y1 + 0.19, z + 0.50), None)]
    zr = z + 0.70
    if x1 - x0 >= y1 - y0:
        cy, hw = (y0 + y1) / 2, (y1 - y0) / 2 + 0.45
        out.append(('ext', 'roof', [(cy - hw, zr), (cy + hw, zr), (cy, zr + hw * 1.0)], x0 - 0.45, x1 + 0.45, 4))
    else:
        cx, hw = (x0 + x1) / 2, (x1 - x0) / 2 + 0.45
        out.append(('ext', 'roof', [(cx - hw, zr), (cx + hw, zr), (cx, zr + hw * 1.0)], y0 - 0.45, y1 + 0.45, 4) if False else
                   ('pxz', 'roof', [(cx - hw, zr), (cx + hw, zr), (cx, zr + hw)], y0 - 0.45, y1 + 0.45, 4))
    return out
def quoins(x, y, sx, sy, z0, z1):
    """Alternating long and short dressed blocks up a vertical corner at (x, y); sx, sy point into the body."""
    out, k, z = [], 0, z0
    while z < z1 - 0.05:
        a, b = (0.40, 0.22) if k % 2 == 0 else (0.22, 0.40)
        xa, xb = sorted((x + 0.02 * -sx, x + a * sx)); ya, yb = sorted((y + 0.02 * -sy, y + b * sy))
        out.append((DRESS, (xa, ya, z), (xb, yb, min(z1, z + 0.64)), None)); z += 0.66; k += 1
    return out

def tw_span(st, L=2.5):
    h, F = L / 2, STY[st]['face']
    p = [(BASE, (-h, -1.72, 0.0), (h, 0.12, 0.75), None),
         ('ext', BASE, [(-1.72, 0.75), (0.12, 0.75), (0.0, 0.86), (-1.60, 0.86)], -h, h, 4),
         (F, (-h, -TD, 0.80), (h, 0.0, 4.06), None),
         (DRESS, (-h, -0.44, 4.02), (h, 0.10, 4.22), 'x'),
         (F, (-h, -TD, 4.06), (h, -0.40, WALK), None),
         (DRESS, (-h, -1.64, 4.10), (h, -1.46, 4.42), 'x'),
         (F, (-h, -0.40, 4.20), (h, 0.0, 5.00), None),
         (DRESS, (-h, -0.46, 5.00), (h, 0.06, 5.10), 'x')]
    for k in range(round(L / 1.25)):
        c = -h + 0.625 + 1.25 * k
        p += [(F, (c - 0.375, -0.40, 5.10), (c + 0.375, 0.0, 5.85), None), (DRESS, (c - 0.415, -0.44, 5.85), (c + 0.415, 0.04, 5.95), None)]
    return p

def tw_turret(st, cx, cy, z0, z1):
    """A corner turret on corbels from z0, body to z1, its top per treatment."""
    F, shape, top = STY[st]['face'], STY[st]['shape'], STY[st]['top']
    out = []
    if shape == 'round':
        for k, r in enumerate((0.45, 0.62, 0.80)):
            out.append(('pxy', DRESS, octo(cx, cy, r), z0 + 0.25 * k, z0 + 0.25 * (k + 1)))
        out += [('pxy', F, octo(cx, cy, 0.84), z0 + 0.75, z1), ('pxy', DRESS, octo(cx, cy, 0.92), z1, z1 + 0.10)]
        out += cone(cx, cy, 0.95, z1 + 0.10)
        out += [('ink', (cx + 0.76, cy - 0.06, z1 - 1.2), (cx + 0.80, cy + 0.06, z1 - 0.4), None), ('ink', (cx - 0.06, cy + 0.76, z1 - 1.2), (cx + 0.06, cy + 0.80, z1 - 0.4), None)]
        return out
    for k, hw in enumerate((0.40, 0.56, 0.72)):
        out.append((DRESS, (cx - hw, cy - hw, z0 + 0.25 * k), (cx + hw, cy + hw, z0 + 0.25 * (k + 1)), None))
    out.append((F, (cx - 0.75, cy - 0.75, z0 + 0.75), (cx + 0.75, cy + 0.75, z1), None))
    out += [('ink', (cx + 0.74, cy - 0.06, z1 - 1.2), (cx + 0.77, cy + 0.06, z1 - 0.4), None), ('ink', (cx - 0.06, cy + 0.74, z1 - 1.2), (cx + 0.06, cy + 0.77, z1 - 0.4), None)]
    out += box_top(cx - 0.75, cy - 0.75, cx + 0.75, cy + 0.75, z1, F) if top == 'cren' else hoard_roof(cx - 0.75, cy - 0.75, cx + 0.75, cy + 0.75, z1)
    return out

def tw_corner(st):
    F = STY[st]['face']
    p = [(BASE, (-1.0, -1.0, 0.0), (0.12, 0.12, 0.75), None),
         (DRESS, (-0.44, -0.44, 4.02), (0.10, 0.10, 4.22), None),
         (DRESS, (-0.46, -0.46, 5.00), (0.06, 0.06, 5.10), None)]
    p += quoins(0.0, 0.0, -1, -1, 0.86, 4.02)
    return p + tw_turret(st, 0.10, 0.10, 3.30, 6.40)

def tw_tower(st):
    F, shape, top = STY[st]['face'], STY[st]['shape'], STY[st]['top']
    p = []
    if shape == 'round':
        cy = -0.6
        p += [('pxy', BASE, octo(0, cy, 2.12), 0.0, 0.80), ('pxy', F, octo(0, cy, 2.0), 0.80, 6.40),
              ('pxy', DRESS, octo(0, cy, 2.08), 4.02, 4.22), ('pxy', DRESS, octo(0, cy, 2.18), 6.20, 6.40),
              ('pxy', F, octo(0, cy, 2.12), 6.40, 7.00), ('pxy', DRESS, octo(0, cy, 2.20), 7.00, 7.10)]
        p += cone(0, cy, 2.30, 7.10)
        ap = 2.0 * math.cos(math.radians(22.5))
        p += [('ink', (-0.05, cy + ap - 0.01, 2.0), (0.05, cy + ap + 0.012, 3.0), None), ('ink', (-0.05, cy + ap - 0.01, 5.0), (0.05, cy + ap + 0.012, 5.9), None),
              ('wood.001', (-0.50, cy - ap - 0.04, 0.80), (0.50, cy - ap + 0.02, 2.60), 'z'), (DRESS, (-0.66, cy - ap - 0.08, 0.0), (0.66, cy - ap + 0.02, 0.80), None)]
        cut = [((-2.4, -1.45, WALK), (2.4, -0.55, 6.10))]
    else:
        x0, y0, x1, y1 = -1.8, -2.3, 1.8, 1.1
        p += [(BASE, (x0 - 0.12, y0 - 0.12, 0.0), (x1 + 0.12, y1 + 0.12, 0.75), None),
              ('ext', BASE, [(y0 - 0.12, 0.75), (y1 + 0.12, 0.75), (y1, 0.86), (y0, 0.86)], x0 - 0.12, x1 + 0.12, 4),
              (F, (x0, y0, 0.80), (x1, y1, 4.02), None), (DRESS, (x0 - 0.10, y0 - 0.10, 4.02), (x1 + 0.10, y1 + 0.10, 4.22), None),
              # the walk's tunnel built round, not cut: walls either side of it, a lintel course over
              (F, (x0, -0.55, 4.22), (x1, y1, 6.10), None), (F, (x0, y0, 4.22), (x1, -1.45, 6.10), None), (F, (x0, y0, 6.10), (x1, y1, 6.40), None)]
        for sx in (-1, 1):   # a dressed head over each tunnel mouth
            a, b = sorted((sx * 1.80, sx * 1.86)); p.append((DRESS, (a, -1.60, 5.90), (b, -0.40, 6.20), None))
        for (qx, sx) in ((x0, 1), (x1, -1)):
            for (qy, sy) in ((y0, 1), (y1, -1)):
                p += quoins(qx, qy, sx, sy, 0.86, 4.02) + quoins(qx, qy, sx, sy, 4.22, 6.40)
        p += [('ink', (-0.05, y1 - 0.005, 2.0), (0.05, y1 + 0.012, 3.0), None), ('ink', (-0.05, y1 - 0.005, 5.0), (0.05, y1 + 0.012, 5.9), None),
              ('wood.001', (-0.50, y0 - 0.04, 0.80), (0.50, y0 + 0.02, 2.60), 'z'), (DRESS, (-0.66, y0 - 0.08, 0.0), (0.66, y0 + 0.02, 0.80), None),
              (DRESS, (-0.66, y0 - 0.08, 2.60), (0.66, y0 + 0.02, 2.82), None)]
        p += box_top(x0, y0, x1, y1, 6.40, F) if top == 'cren' else hoard_roof(x0, y0, x1, y1, 6.40)
        cut = []
    return p, cut

def tw_gate(st):
    F, shape, top = STY[st]['face'], STY[st]['shape'], STY[st]['top']
    gh = []
    STEPS = [(1.30, 2.60), (1.10, 3.00), (0.80, 3.25), (0.40, 3.40)]
    for s_ in (-1, 1):
        lo, hi = sorted((s_ * 2.62, s_ * 1.30)); gh.append((BASE, (lo, -2.22, 0.0), (hi, 0.82, 0.75), None))
        lo, hi = sorted((s_ * 2.50, s_ * 1.30)); gh.append((F, (lo, -2.10, 0.75), (hi, 0.70, WALK), None))
        for k, (hw, zh) in enumerate(STEPS):
            nxt = STEPS[k + 1][0] if k + 1 < len(STEPS) else 0.0
            lo, hi = sorted((s_ * hw, s_ * nxt)); gh.append((F, (lo, -2.10, zh), (hi, 0.70, WALK), None))
    gh += [(F, (-2.50, -0.55, WALK), (2.50, 0.70, 6.20), None), (F, (-2.50, -2.10, WALK), (2.50, -1.45, 6.20), None),
           (F, (-2.50, -2.10, 6.20), (2.50, 0.70, 6.40), None),
           (DRESS, (-2.60, -2.20, 4.02), (2.60, 0.80, 4.22), None)]
    for yy0, yy1 in ((0.70, 0.80), (-2.20, -2.10)):     # the arch: dressed voussoirs, the one rich detail
        gh += [(DRESS, (-1.45, yy0, 0.75), (-1.30, yy1, 2.60), None), (DRESS, (1.30, yy0, 0.75), (1.45, yy1, 2.60), None),
               (DRESS, (-1.45, yy0, 2.60), (-1.10, yy1, 3.15), None), (DRESS, (1.10, yy0, 2.60), (1.45, yy1, 3.15), None),
               (DRESS, (-1.25, yy0, 3.00), (-0.80, yy1, 3.45), None), (DRESS, (0.80, yy0, 3.00), (1.25, yy1, 3.45), None),
               (DRESS, (-0.95, yy0, 3.25), (-0.40, yy1, 3.65), None), (DRESS, (0.40, yy0, 3.25), (0.95, yy1, 3.65), None),
               (DRESS, (-0.55, yy0, 3.40), (0.55, yy1, 3.80), None)]
    for (qx, sx) in ((-2.50, 1), (2.50, -1)):
        for (qy, sy) in ((-2.10, 1), (0.70, -1)):
            gh += quoins(qx, qy, sx, sy, 0.80, 4.02) + quoins(qx, qy, sx, sy, 4.22, 6.40)
    gh += [('ink', (-1.85, 0.69, 4.6), (-1.75, 0.712, 5.6), None), ('ink', (1.75, 0.69, 4.6), (1.85, 0.712, 5.6), None)]
    if top == 'cren': gh += box_top(-2.50, -2.10, 2.50, 0.70, 6.40, F)
    elif top == 'roof': gh += hoard_roof(-2.50, -2.10, 2.50, 0.70, 6.40)
    else:   # round: a parapet, and two round turrets on the outer corners under cones
        gh += [(F, (-2.50, -2.10, 6.40), (2.50, 0.70, 6.90), None), (DRESS, (-2.56, -2.16, 6.90), (2.56, 0.76, 7.00), None)]
        for sx in (-1, 1): gh += tw_turret(st, sx * 2.45, 0.65, 3.6, 7.40)
    return gh

def bricked_fill():
    """Rubble walling up tw_gate's arch: the stepped opening filled through, 0.10 back from each face,
    with a dark reveal round it inside the arch ring."""
    yo, yi = 0.60, -2.00            # the gate's faces are at 0.70 and -2.10
    STEPS = [(1.30, 0.0, 2.60), (1.10, 2.60, 3.00), (0.80, 3.00, 3.25), (0.40, 3.25, 3.40)]
    # a dark core fills the opening; the rubble faces sit 0.07 inside its edge, so a shadowed reveal
    # runs between the infill and the dressed arch ring and the ring still reads round it
    R, RT = 0.08, 0.22     # the camera looks down 32 deg, so the ring's edge hides ~0.12 of the reveal under it
    out = [('ink', (-hw, yi + 0.15, z0), (hw, yo - 0.15, z1), None) for hw, z0, z1 in STEPS]
    for ya, yb in ((yo - 0.15, yo), (yi, yi + 0.15)):
        for k, (hw, z0, z1) in enumerate(STEPS):   # each step's rubble is cut back R from its sides, RT from its top
            out.append(('stone', (-hw + R, ya, z0 - RT if k else z0), (hw - R, yb, z1 - RT), None))
    for y, s in ((yo, 1), (yi, -1)):
        # proud blocks, 0.04 out of the infill face: rough, uneven coursing
        for x0, x1, z0, z1 in ((-1.23, -0.62, 0.0, 0.42), (0.15, 0.95, 0.0, 0.36), (-0.45, 0.20, 0.78, 1.10),
                               (0.70, 1.23, 1.05, 1.40), (-1.23, -0.75, 1.62, 1.95), (-0.10, 0.55, 2.05, 2.36),
                               (-0.80, -0.20, 2.62, 2.92) if s > 0 else (0.25, 0.80, 2.62, 2.92)):
            ya, yb = sorted((y, y + 0.04 * s)); out.append(('stone', (x0, ya, z0), (x1, yb, z1), None))
        # two reused dressed stones (spolia) set in the fill
        for x0, x1, z0, z1 in (((-0.95, -0.40, 1.20, 1.45), (0.45, 0.95, 2.70, 2.92)) if s > 0 else ((0.40, 0.95, 1.40, 1.65), (-0.95, -0.45, 0.45, 0.70))):
            ya, yb = sorted((y, y + 0.03 * s)); out.append((DRESS, (x0, ya, z0), (x1, yb, z1), None))
        # a rubble footing at the base of the fill
        ya, yb = sorted((y, y + 0.14 * s)); out.append(('stone', (-1.23, ya, 0.0), (1.23, yb, 0.18), None))
    # spilt stones and a tuft at the outer foot, one stone on the town side
    out += [loose(-0.70, 1.02, 0.0, 0.24, 0.18, 0.12, 0.4, 'stone'), loose(0.85, 1.10, 0.0, 0.20, 0.16, 0.10, -0.3, 'stone'),
            loose(0.35, -2.40, 0.0, 0.22, 0.18, 0.12, 0.2, 'stone')]
    out += tuft(-1.18, 0.82, 0.0) + tuft(1.05, 0.80, 0.0, 0.16)
    return out

def tw_water_gate(st):
    """The wall carried over a river 5.0 wide (banks at x = +-2.5) on a stepped arch, a grille
    hanging part-raised in it; three spans (7.5) long, the same plinth, string course, walk,
    parapet and merlon rhythm as the spans, quoins up the abutments."""
    F = STY[st]['face']
    h, BED_, p = 3.75, -0.60, []
    STEPS = [(2.5, 1.70), (2.2, 2.10), (1.7, 2.40), (1.0, 2.60)]   # half width, head height: 2.0 clear over the water
    for s_ in (-1, 1):
        lo, hi = sorted((s_ * h, s_ * 2.5))
        p += [(BASE, (lo, -1.72, BED_), (hi, 0.12, 0.75), None), (F, (lo, -TD, 0.75), (hi, 0.0, 4.06), None)]
        for k, (hw, zh) in enumerate(STEPS):
            nxt = STEPS[k + 1][0] if k + 1 < len(STEPS) else 0.0
            a, b = sorted((s_ * hw, s_ * nxt)); p.append((F, (a, -TD, zh), (b, 0.0, 4.06), None))
        p += quoins(s_ * 2.5, 0.0, -s_, -1, BED_ + 0.6, 4.02) + quoins(s_ * 2.5, -TD, -s_, 1, BED_ + 0.6, 4.02)
    for yy0, yy1 in ((0.0, 0.10), (-TD - 0.10, -TD)):                       # voussoirs on both faces
        for k, (hw, zh) in enumerate(STEPS):
            nxt = STEPS[k + 1][0] if k + 1 < len(STEPS) else 0.0
            for s_ in (-1, 1):
                a, b = sorted((s_ * (hw + 0.16), s_ * nxt)); p.append((DRESS, (a, yy0, zh), (b, yy1, zh + 0.20), None))
    p += [(DRESS, (-h, -0.44, 4.02), (h, 0.10, 4.22), 'x'), (F, (-h, -TD, 4.06), (h, -0.40, WALK), None),
          (DRESS, (-h, -1.64, 4.10), (h, -1.46, 4.42), 'x'), (F, (-h, -0.40, 4.20), (h, 0.0, 5.00), None),
          (DRESS, (-h, -0.46, 5.00), (h, 0.06, 5.10), 'x')]
    for k in range(6):
        c = -h + 0.625 + 1.25 * k
        p += [(F, (c - 0.375, -0.40, 5.10), (c + 0.375, 0.0, 5.85), None), (DRESS, (c - 0.415, -0.44, 5.85), (c + 0.415, 0.04, 5.95), None)]
    # the water grille, part raised: bars down to 0.4 over the water, in a slot mid-wall
    for k in range(9):
        x = -2.0 + 0.5 * k
        p.append(('steel', (x - 0.04, -0.84, 0.10), (x + 0.04, -0.76, 1.70), 'z'))
    p += [('steel', (-2.1, -0.85, z), (2.1, -0.75, z + 0.06), 'x') for z in (0.30, 0.90, 1.50)]
    return p

def moat_edge(L=2.5):
    """A moat's stone revetment (counterscarp or scarp), in the wall's dark base stone and its dressed
    coping: water on +Z (as banks), plumb from the bed to a coping just over the ground."""
    hh = L / 2
    return [(BASE, (-hh, -0.04, -0.60), (hh, 0.40, -0.02), None), (DRESS, (-hh, -0.10, -0.04), (hh, 0.42, 0.04), 'x')]

def drawbridge(up=False):
    """A timber drawbridge 2.6 wide across a moat 5.0 wide, hinged at the gatehouse's outer face
    (y = 0.70 here): down it spans to the far bank (deck 0.10 high); up it stands against the gate.
    Chains run from its far corners to the gatehouse face above the arch."""
    p = []
    if not up:
        p += [('wood.001', (-1.30, 0.72, 0.02), (1.30, 6.40, 0.10), 'y')]
        for x in (-1.20, 0.0, 1.20): p.append(('wood', (x - 0.07, 0.72, -0.06), (x + 0.07, 6.40, 0.02), 'y'))
        for sx in (-1, 1):
            p.append(('beam_y', 'steel', (6.30, 0.12), (0.80, 4.60), 0.04, (sx * 1.26 - 0.02, sx * 1.26 + 0.02)))
    else:
        p += [('wood.001', (-1.30, 0.72, 0.02), (1.30, 0.80, 5.70), 'z')]
        for z in (0.6, 2.8, 5.0): p.append(('wood', (-1.30, 0.80, z), (1.30, 0.88, z + 0.16), 'x'))
        for sx in (-1, 1):
            a, b = sorted((sx * 1.24, sx * 1.28)); p.append(('steel', (a, 0.80, 4.60), (b, 0.84, 5.62), 'z'))   # chains, slack, up against the gate
    return p

# ================================================================ town wall, ruined (sandbox-ruins-road)
# The same massing and stones as t1, with the top gone: each wall is two dressed leaves (0.40 thick)
# round a rubble core ('stone'), and each of the three stands to its own ragged height, segment by
# segment, so the top steps in both X and Y and the core shows wherever the face stones have fallen.
# Moss ('pine') lies on the broken tops, grass tufts stand out of them, loose dressed blocks lie on
# the tops and at the foot. No string course or coping survives except where the wall still
# stands above 4.22.
LEAF = 0.40
def tuft(x, y, z, h=0.20):
    """A grass tuft standing on a top at z: two blades crossed in plan, each 0.07 thick."""
    return [('pxz', 'grass', [(x - 0.09, z), (x + 0.09, z), (x + 0.03, z + h), (x - 0.03, z + h * 0.8)], y - 0.035, y + 0.035, 1),
            ('pxy', 'grass', [(x - 0.035, y - 0.08), (x + 0.035, y - 0.08), (x + 0.035, y + 0.08), (x - 0.035, y + 0.08)], z, z + h * 0.7)]

def loose(x, y, z, w=0.26, d=0.20, h=0.14, turn=0.0, mat=None):
    """A fallen block lying on a surface at z, turned in plan by `turn` (radians)."""
    c, s = math.cos(turn), math.sin(turn)
    pts = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
    return ('pxy', mat or DRESS, [(x + px * c - py * s, y + px * s + py * c) for px, py in pts], z, z + h)

def heap(cx, cy, rx, ry, z=0.0, seed=0):
    """A heap of tumbled blocks (wall face, dressed and core stone mixed), not a solid mound: a ring of
    blocks on the ground, a smaller ring on them, one on top, each turned its own way."""
    mats = (F1_, BASE, DRESS, F1_, 'stone')
    out, k = [], seed
    for ring, (f, n, hgt) in enumerate(((1.0, 6, 0.0), (0.5, 3, 0.14), (0.0, 1, 0.27))):
        for i in range(n):
            a = 2 * math.pi * (i + 0.37 * ring + 0.13 * seed) / n
            w = 0.24 + 0.08 * ((k * 7) % 3) / 2; d = 0.18 + 0.05 * ((k * 5) % 3) / 2
            out.append(loose(cx + rx * f * 0.75 * math.cos(a), cy + ry * f * 0.75 * math.sin(a), z + hgt, w, d, 0.14, a + 0.3 * (k % 3), mats[k % len(mats)]))
            k += 1
    return out

def moss(x, y, z, w=0.30, d=0.24):
    """A moss patch on a top: a flat irregular hexagon, smaller than the stone it lies on."""
    return ('pxy', 'pine', [(x - w / 2, y), (x - w / 4, y - d / 2), (x + w / 3, y - d / 2.4), (x + w / 2, y + d / 8), (x + w / 5, y + d / 2), (x - w / 3, y + d / 2.3)], z, z + 0.04)

def leaf_face(x0, x1, y0, y1, z0, z1, holes=()):
    """A dressed leaf box with stones missing: each hole (hx0, hx1, hz0, hz1) is left open, so the core behind shows."""
    parts, xs = [], sorted({x0, x1} | {h[0] for h in holes} | {h[1] for h in holes})
    for a, b in zip(xs, xs[1:]):
        zs = [(z0, z1)]
        for hx0, hx1, hz0, hz1 in holes:
            if hx0 <= a and b <= hx1:
                zs = [(lo, hi) for lo, hi in ((zz0, min(zz1, hz0)) for zz0, zz1 in zs) if hi > lo] + \
                     [(lo, hi) for lo, hi in ((max(zz0, hz1), zz1) for zz0, zz1 in zs) if hi > lo]
        parts += [(F1_, (a, y0, lo), (b, y1, hi), None) for lo, hi in zs]
    return parts

F1_ = 'stone.102'
def ruin_wall(segs, holes_out=(), holes_in=(), y_out=0.0, y_in=-TD, plinth=True, z_base=0.80):
    """A town-wall body broken off at the top. segs: (x0, x1, z_outer, z_core, z_inner) left to right."""
    p = []
    x0, x1 = segs[0][0], segs[-1][1]
    if plinth:
        p += [(BASE, (x0, y_in - 0.12, 0.0), (x1, y_out + 0.12, 0.75), None),
              ('ext', BASE, [(y_in - 0.12, 0.75), (y_out + 0.12, 0.75), (y_out, 0.86), (y_in, 0.86)], x0, x1, 4)]
    for a, b, zo, zc, zi in segs:
        clip = lambda hs: [(max(h[0], a), min(h[1], b), h[2], h[3]) for h in hs if h[0] < b and h[1] > a]
        p += leaf_face(a, b, y_out - LEAF, y_out, z_base, zo, clip(holes_out))
        p += leaf_face(a, b, y_in, y_in + LEAF, z_base, zi, clip(holes_in))
        zr = max(z_base, zc - 0.45)   # the core: mortared face stone, its broken top a band of rubble
        p += [(F1_, (a, y_in + LEAF - 0.06, z_base), (b, y_out - LEAF + 0.06, zr), None), ('stone', (a, y_in + LEAF - 0.06, zr), (b, y_out - LEAF + 0.06, zc), None)]
        for hx0, hx1, hz0, hz1 in list(holes_out):   # the core showing in the holes, 0.10 back from the face
            if hx0 < b and hx1 > a: p.append(('stone', (max(hx0, a), y_out - LEAF, hz0), (min(hx1, b), y_out - 0.10, min(hz1, zo)), None))
        for hx0, hx1, hz0, hz1 in list(holes_in):
            if hx0 < b and hx1 > a: p.append(('stone', (max(hx0, a), y_in + 0.10, hz0), (min(hx1, b), y_in + LEAF, min(hz1, zi)), None))
        if zo > 4.30:   # the string course survives where the face still stands above it
            p.append((DRESS, (a, y_out - 0.44, 4.02), (b, y_out + 0.10, 4.22), 'x'))
    return p

def moss_on(segs, picks, y_out=0.0, y_in=-TD):
    """Moss mats on the broken tops: picks are (segment index, which: 'o', 'c', 'i', inset)."""
    out = []
    for k, which, inset in picks:
        a, b, zo, zc, zi = segs[k]
        y0, y1, z = {'o': (y_out - LEAF, y_out, zo), 'c': (y_in + LEAF - 0.06, y_out - LEAF + 0.06, zc), 'i': (y_in, y_in + LEAF, zi)}[which]
        out.append(moss((a + b) / 2 + inset, (y0 + y1) / 2, z, min(b - a - 0.08, 0.34), min(y1 - y0 - 0.08, 0.30)))
    return out

# span segments (x0, x1, outer, core, inner). Ends meet at 4.20 (a), 3.20 (b), 2.40 (c), so a run
# steps down a > b > c either way, each joint a step, the end faces showing the core.
RUIN_SEGS = {
    'a': [(-1.25, -0.85, 4.20, 4.10, 4.20), (-0.85, -0.30, 4.60, 4.40, 4.05), (-0.30, 0.05, 4.30, 4.50, 3.70),
          (0.05, 0.50, 3.70, 3.95, 3.55), (0.50, 0.90, 3.95, 3.80, 3.95), (0.90, 1.25, 4.20, 4.05, 4.20)],
    'b': [(-1.25, -0.80, 3.20, 3.10, 3.20), (-0.80, -0.35, 3.55, 3.35, 3.00), (-0.35, 0.10, 3.00, 3.25, 2.80),
          (0.10, 0.55, 2.75, 2.85, 3.15), (0.55, 0.95, 3.40, 3.20, 3.35), (0.95, 1.25, 3.20, 3.05, 3.20)],
    'c': [(-1.25, -0.85, 2.40, 2.30, 2.40), (-0.85, -0.45, 2.10, 2.35, 2.75), (-0.45, 0.00, 2.70, 2.55, 2.20),
          (0.00, 0.40, 2.00, 2.15, 2.05), (0.40, 0.85, 2.55, 2.30, 2.45), (0.85, 1.25, 2.40, 2.25, 2.40)],
}
def tw_span_ruin(v):
    s = RUIN_SEGS[v]
    if v == 'a':
        p = ruin_wall(s, holes_out=[(-0.30, 0.20, 3.10, 3.75), (0.55, 0.95, 1.60, 2.00)], holes_in=[(-0.95, -0.45, 2.70, 3.20)])
        p += moss_on(s, [(1, 'c', 0.06), (3, 'o', 0.04), (3, 'c', 0.0), (4, 'i', 0.06)])
        p += tuft(-0.55, -0.80, 4.40) + tuft(0.30, -0.20, 3.70) + tuft(0.70, -1.40, 3.95, 0.16)
        p += [loose(0.25, -1.10, 3.95, turn=0.4), loose(0.70, -0.80, 3.80, 0.22, 0.18, 0.12, -0.3),
              loose(-1.00, 0.40, 0.0, 0.30, 0.22, 0.16, 0.5), loose(0.40, -2.00, 0.0, 0.28, 0.20, 0.14, -0.6, F1_)]
        p += [putlog(-0.70, 2.30, 0.0), putlog(0.10, 2.30, -TD, -1)]
    elif v == 'b':
        p = ruin_wall(s, holes_out=[(0.10, 0.70, 2.20, 2.75), (-1.05, -0.65, 1.30, 1.75)], holes_in=[(0.30, 0.80, 2.30, 2.80)])
        p += moss_on(s, [(2, 'c', 0.0), (3, 'o', 0.05), (1, 'i', 0.05), (4, 'c', 0.04)])
        p += tuft(-0.10, -0.80, 3.25) + tuft(0.35, -0.20, 2.75) + tuft(-0.60, -1.40, 3.00, 0.16)
        p += [loose(0.30, -0.80, 2.85, turn=-0.5), loose(-0.55, -0.20, 3.55, 0.22, 0.18, 0.12, 0.3),
              loose(0.60, 0.42, 0.0, 0.30, 0.24, 0.16, -0.4), loose(-0.20, 0.30, 0.0, 0.24, 0.20, 0.12, 0.7, F1_),
              loose(-0.70, -2.00, 0.0, 0.28, 0.20, 0.14, 0.3)]
    else:
        p = ruin_wall(s, holes_out=[(-0.85, -0.35, 1.45, 2.00)], holes_in=[(0.00, 0.55, 1.20, 1.70)])
        p += moss_on(s, [(1, 'c', 0.0), (3, 'o', 0.04), (3, 'c', 0.0), (2, 'i', 0.05), (4, 'c', 0.05)])
        p += tuft(-0.60, -0.80, 2.35) + tuft(0.20, -0.20, 2.00) + tuft(0.20, -1.00, 2.15, 0.24) + tuft(0.60, -1.40, 2.45, 0.16)
        p += [loose(0.15, -0.70, 2.15, turn=0.6), loose(-0.20, -1.40, 2.20, 0.22, 0.18, 0.12, -0.2),
              loose(-0.40, 0.45, 0.0, 0.32, 0.24, 0.16, 0.3), loose(0.35, 0.65, 0.0, 0.26, 0.20, 0.13, -0.7, F1_),
              loose(0.80, 0.35, 0.0, 0.22, 0.18, 0.12, 0.2), loose(-0.30, -2.05, 0.0, 0.30, 0.22, 0.14, -0.4)]
    return p

def tw_end_ruin():
    """Where the wall breaks off: a broken end centred on the run's end (0.9 wide, like townwall_end_a).
    The leaves are toothed: alternate courses stick out where the next stones were torn away; the
    rubble core stands highest in the middle; spill at the foot on both sides, so it closes either end."""
    s = [(-0.45, -0.20, 3.30, 3.75, 3.05), (-0.20, 0.10, 3.70, 4.00, 3.55), (0.10, 0.45, 3.05, 3.60, 3.40)]
    p = ruin_wall(s, holes_out=[(0.10, 0.45, 2.10, 2.60)], holes_in=[(-0.45, -0.20, 1.90, 2.40)])
    for k, (z0, z1) in enumerate(((0.86, 1.52), (1.52, 2.18), (2.18, 2.84))):   # toothing: every other course stands out
        for sx in (-1, 1):
            if (k + (sx > 0)) % 2: continue
            a, b = sorted((sx * 0.45, sx * 0.68))
            p += [(F1_, (a, -LEAF, z0), (b, 0.0, z1 - 0.02), None), (F1_, (a, -TD, z0 + 0.20), (b, -TD + LEAF, z1 + 0.18), None)]
    for sx in (-1, 1):   # rubble spill: a low heap of core stuff and a few dressed blocks either side
        cx = sx * 0.95
        p += heap(cx, -0.80, 0.40, 0.70, seed=1 if sx > 0 else 4) + [loose(cx + sx * 0.20, 0.25, 0.0, 0.30, 0.22, 0.15, 0.5 * sx), loose(cx - sx * 0.05, -1.85, 0.0, 0.26, 0.20, 0.14, -0.4 * sx)]
    p += moss_on(s, [(1, 'c', 0.0), (0, 'o', 0.04), (2, 'i', 0.04)])
    p += tuft(0.0, -0.80, 4.00) + tuft(-0.30, -0.20, 3.30, 0.16)
    return p

def tw_tower_ruin():
    """townwall_tower_a broken off at about half height: four walls 0.60 thick round an open shell,
    each to its own jagged top (the corners stand highest, held by their quoins), the door on the town
    side gone to a ragged gap, a rubble heap inside and fallen stones at the foot."""
    x0, y0, x1, y1, T = -1.8, -2.3, 1.8, 1.1, 0.60
    p = [(BASE, (x0 - 0.12, y0 - 0.12, 0.0), (x1 + 0.12, y1 + 0.12, 0.75), None),
         ('ext', BASE, [(y0 - 0.12, 0.75), (y1 + 0.12, 0.75), (y1, 0.86), (y0, 0.86)], x0 - 0.12, x1 + 0.12, 4),
         ('stone', (x0 + T, y0 + T, 0.75), (x1 - T, y1 - T, 0.95), None)]          # the floor: rubble fill
    def run_x(y_a, y_b, xs, tops, gap=None):
        out = []
        for (a, b), z in zip(zip(xs, xs[1:]), tops):
            if gap and a >= gap[0] and b <= gap[1]:
                out.append((F1_, (a, y_a, 0.80), (b, y_b, gap[2]), None) if gap[2] > 0.80 else None); continue
            out.append((F1_, (a, y_a, 0.80), (b, y_b, z), None))
        return [o for o in out if o]
    def run_y(x_a, x_b, ys, tops):
        return [(F1_, (x_a, a, 0.80), (x_b, b, z), None) for (a, b), z in zip(zip(ys, ys[1:]), tops)]
    # outside (y1, +Y): high at the corners, a broken dip in the middle
    p += run_x(y1 - T, y1, [x0, -1.25, -0.70, -0.15, 0.45, 1.05, x1], [5.05, 4.60, 3.95, 3.60, 4.25, 4.75])
    # town side (y0): the door gap, its lintel gone and the wall over it fallen
    p += run_x(y0, y0 + T, [x0, -1.20, -0.60, 0.60, 1.20, x1], [4.70, 3.90, 0.0, 3.40, 4.30], gap=(-0.60, 0.60, 0.0))
    # the sides (x0, x1): where the walk came in at 4.20, now broken below it
    p += run_y(x0, x0 + T, [y0 + T, -1.45, -0.55, 0.20, y1 - T], [4.20, 3.70, 3.35, 4.10])
    p += run_y(x1 - T, x1, [y0 + T, -1.45, -0.55, 0.20, y1 - T], [3.80, 3.30, 3.65, 4.40])
    # quoins up the corners, to each corner's height: they hold, so the corners stand highest
    for (qx, sx, qy, sy, zq) in ((x0, 1, y0, 1, 4.70), (x1, -1, y0, 1, 4.30), (x0, 1, y1, -1, 5.05), (x1, -1, y1, -1, 4.75)):
        p += quoins(qx, qy, sx, sy, 0.86, zq - 0.05)
    # door jambs: the dressed reveal left standing to 2.0 on one side, torn lower on the other
    p += [(DRESS, (-0.72, y0 - 0.06, 0.80), (-0.60, y0 + T, 2.10), None), (DRESS, (0.60, y0 - 0.06, 0.80), (0.72, y0 + T, 1.45), None),
          (DRESS, (-0.66, y0 - 0.08, 0.0), (0.66, y0 + 0.02, 0.80), None)]          # the threshold step
    # a slit still in the outer face, and a string course stub on the high corner
    p += [('ink', (-1.55, y1 - 0.005, 2.6), (-1.45, y1 + 0.012, 3.5), None), (DRESS, (x0 - 0.10, y1 - 0.6, 4.02), (-1.25, y1 + 0.10, 4.22), None),
          ('ink', (1.30, y1 - 0.005, 2.0), (1.40, y1 + 0.012, 2.9), None)]
    # inside: a heap of the fallen top
    p += heap(0.2, -0.5, 0.90, 0.80, 0.95, seed=2) + [loose(-0.50, 0.10, 0.95, 0.30, 0.22, 0.15, 0.4), loose(0.80, -1.20, 0.95, 0.28, 0.20, 0.14, -0.5)]
    # moss on the tops, grass out of the cracks
    p += [moss(x0 + 0.30, y1 - 0.30, 5.05), moss(0.15, y1 - 0.30, 3.60, 0.34), moss(x1 - 0.30, -0.15, 3.65, 0.30, 0.34),
          moss(x0 + 0.30, -0.20, 3.35, 0.26, 0.40), moss(0.90, y0 + 0.30, 3.40)]
    p += tuft(-0.40, y1 - 0.30, 3.95) + tuft(0.10, y1 - 0.30, 3.60, 0.24) + tuft(x1 - 0.30, -1.00, 3.30) + tuft(x0 + 0.30, -1.00, 3.70, 0.16) + tuft(0.9, y0 + 0.3, 3.40)
    # fallen stones at the foot: a spill through the door gap and blocks out on the field side
    p += heap(0.0, y0 - 0.55, 0.70, 0.40, seed=3) + heap(0.0, y1 + 0.50, 0.60, 0.32, seed=5) + [
          loose(0.80, y0 - 0.70, 0.0, 0.32, 0.24, 0.16, 0.5), loose(-0.85, y0 - 0.85, 0.0, 0.28, 0.22, 0.14, -0.3, F1_),
          loose(-0.40, y1 + 0.55, 0.0, 0.34, 0.24, 0.18, 0.3), loose(0.30, y1 + 0.85, 0.0, 0.26, 0.20, 0.13, -0.6, F1_),
          loose(1.10, y1 + 0.45, 0.0, 0.30, 0.22, 0.15, 0.9),
          loose(x1 + 0.50, -0.40, 0.0, 0.30, 0.22, 0.15, 1.2), loose(x0 - 0.45, 0.30, 0.0, 0.26, 0.20, 0.14, 0.2)]
    return p

# ================================================================ lane arch (request gate_arch_lane_a)
# A masonry arch carried across a lane mouth between two house walls, with no house on it. Semicircular:
# a dressed ring through the wall's depth, voussoirs and a keystone proud on both faces, calm stone
# spandrels, a saddleback coping on top. The ends are open: they butt against the house walls, which
# read as its piers (the jambs below the springing are the masonry between the opening and the wall).
# piers=True stands it on its own two piers instead, proud of both faces, quoined, ball-capped.
LANE_WIDE = (5.0, 1.80, 1.40, 0.45, 4.30, 9)       # W, r, spring, ring, top, voussoirs: the 5.0 lane arch
LANE_NARROW = (2.5, 0.90, 1.90, 0.35, 3.55, 7)     # the narrow one, for stair heads
def lane_arch(W, r, spring, ring, top, nv, D=0.9, piers=False):
    h, R, F = W / 2, r + ring, STY['t1']['face']
    p = []
    pt = lambda rad, th: (rad * math.cos(th), spring + rad * math.sin(th))
    M = nv * 2
    for i in range(M):                                    # the ring core and the spandrels, one slice per step
        a0, a1 = math.pi * i / M, math.pi * (i + 1) / M
        i0, i1, o0, o1 = pt(r, a0), pt(r, a1), pt(R, a0), pt(R, a1)
        p.append(('pxz', DRESS, [i0, i1, o1, o0], -D, 0.0))
        p.append(('pxz', F, [o0, o1, (o1[0], top), (o0[0], top)], -D, 0.0))
    for s_ in (-1, 1):
        lo, hi = sorted((s_ * r, s_ * h))
        p += [(BASE, (lo, -D - 0.03, 0.0), (hi, 0.03, 0.45), None),                       # plinth
              (F, (lo, -D, 0.45), (hi, 0.0, spring - 0.14), None),                        # jamb
              (DRESS, (lo - (0.04 if s_ > 0 else 0.0), -D - 0.05, spring - 0.14), (hi + (0.04 if s_ < 0 else 0.0), 0.05, spring), None)]   # impost, 0.04 into the opening
        if h - R > 0.02:
            lo, hi = sorted((s_ * R, s_ * h)); p.append((F, (lo, -D, spring), (hi, 0.0, top), None))
    gap = 0.05
    for k in range(nv):                                   # voussoirs proud on both faces, a gap between each
        a0, a1 = math.pi * k / nv + gap / R, math.pi * (k + 1) / nv - gap / R
        am = (a0 + a1) / 2
        key = k == nv // 2
        Ro = R + (0.18 if key else 0.0)
        poly = [pt(r, a0), pt(r, a1), pt(Ro, a1), pt(Ro, am), pt(Ro, a0)]
        pr = 0.08 if key else 0.04
        p += [('pxz', DRESS, poly, 0.0, pr), ('pxz', DRESS, poly, -D - pr, -D)]
    p.append(('ext', DRESS, [(-D - 0.06, top - 0.02), (0.06, top - 0.02), (0.06, top + 0.08), (-D / 2, top + 0.30), (-D - 0.06, top + 0.08)], -h, h, 4))
    if piers:
        ph = top + 0.30
        for s_ in (-1, 1):
            lo, hi = sorted((s_ * r, s_ * h))
            p += [(BASE, (lo - 0.03, -D - 0.15, 0.0), (hi + 0.03, 0.15, 0.50), None),
                  (F, (lo, -D - 0.12, 0.50), (hi, 0.12, ph), None),
                  (DRESS, (lo - 0.06, -D - 0.18, ph), (hi + 0.06, 0.18, ph + 0.14), None)]
            cx, cy = s_ * (r + h) / 2, -D / 2
            p += [('pxy', DRESS, octo(cx, cy, 0.18), ph + 0.14, ph + 0.20), ('pxy', DRESS, octo(cx, cy, 0.24), ph + 0.20, ph + 0.50),
                  ('pxy', DRESS, octo(cx, cy, 0.14), ph + 0.50, ph + 0.56)]
            p += quoins(s_ * h, 0.12, -s_, -1, 0.56, ph) + quoins(s_ * h, -D - 0.12, -s_, 1, 0.56, ph)
    return p

# ---- the lane arch as slices (kit 1.5, CONVENTIONS "Spanning pieces: slices"): any lane width is
# l + n x mid + r. l and r carry a pier (or the open end against a house wall), the jamb and a quarter of the
# ring from the springing to the crown, ending in half the keystone, so l + r alone is the round arch above.
# A mid is the flat crown at the crown's height: the ring as a jack arch of straight voussoirs, the spandrel
# and the coping. A key mid has a keystone at its centre, for the middle of an odd count. The worn mid
# (mid_b) has lost two voussoirs and grown moss on its coping, to mix in anywhere.
def lane_arch_l(W, r, spring, ring, top, nv, D=0.9, piers=False):
    """The left half of lane_arch(), in the arch's frame (x from -W/2 to 0)."""
    h, R, F = W / 2, r + ring, STY['t1']['face']
    p = []
    pt = lambda rad, th: (rad * math.cos(th), spring + rad * math.sin(th))
    M = nv * 2
    for i in range(nv, M):                                # theta from pi/2 (the crown) to pi (the left springing)
        a0, a1 = math.pi * i / M, math.pi * (i + 1) / M
        i0, i1, o0, o1 = pt(r, a0), pt(r, a1), pt(R, a0), pt(R, a1)
        p.append(('pxz', DRESS, [i0, i1, o1, o0], -D, 0.0))
        p.append(('pxz', F, [o0, o1, (o1[0], top), (o0[0], top)], -D, 0.0))
    p += [(BASE, (-h, -D - 0.03, 0.0), (-r, 0.03, 0.45), None),
          (F, (-h, -D, 0.45), (-r, 0.0, spring - 0.14), None),
          (DRESS, (-h, -D - 0.05, spring - 0.14), (-r + 0.04, 0.05, spring), None)]
    if h - R > 0.02: p.append((F, (-h, -D, spring), (-R, 0.0, top), None))
    gap = 0.05
    for k in range(nv // 2, nv):
        key = k == nv // 2
        a0, a1 = (math.pi / 2 if key else math.pi * k / nv + gap / R), math.pi * (k + 1) / nv - gap / R
        Ro = R + (0.18 if key else 0.0)
        if key: poly = [pt(r, a0), pt(r, a1), pt(Ro, a1), pt(Ro, a0)]
        else: am = (a0 + a1) / 2; poly = [pt(r, a0), pt(r, a1), pt(Ro, a1), pt(Ro, am), pt(Ro, a0)]
        pr = 0.08 if key else 0.04
        p += [('pxz', DRESS, poly, 0.0, pr), ('pxz', DRESS, poly, -D - pr, -D)]
    p.append(('ext', DRESS, [(-D - 0.06, top - 0.02), (0.06, top - 0.02), (0.06, top + 0.08), (-D / 2, top + 0.30), (-D - 0.06, top + 0.08)], -h, 0.0, 4))
    if piers:
        ph = top + 0.30
        p += [(BASE, (-h - 0.03, -D - 0.15, 0.0), (-r + 0.03, 0.15, 0.50), None),
              (F, (-h, -D - 0.12, 0.50), (-r, 0.12, ph), None),
              (DRESS, (-h - 0.06, -D - 0.18, ph), (-r + 0.06, 0.18, ph + 0.14), None)]
        cx, cy = -(r + h) / 2, -D / 2
        p += [('pxy', DRESS, octo(cx, cy, 0.18), ph + 0.14, ph + 0.20), ('pxy', DRESS, octo(cx, cy, 0.24), ph + 0.20, ph + 0.50),
              ('pxy', DRESS, octo(cx, cy, 0.14), ph + 0.50, ph + 0.56)]
        p += quoins(-h, 0.12, 1, -1, 0.56, ph) + quoins(-h, -D - 0.12, 1, 1, 0.56, ph)
    return p

def lane_arch_mid(L, r, spring, ring, top, nv, D=0.9, key=False, worn=False):
    """One module of flat crown, in its own frame (x from -L/2 to L/2)."""
    R, F = r + ring, STY['t1']['face']
    zi, zo = spring + r, spring + R
    a = L / 2
    p = [(DRESS, (-a, -D, zi), (a, 0.0, zo), None), (F, (-a, -D, zo), (a, 0.0, top), None),
         ('ext', DRESS, [(-D - 0.06, top - 0.02), (0.06, top - 0.02), (0.06, top + 0.08), (-D / 2, top + 0.30), (-D - 0.06, top + 0.08)], -a, a, 4)]
    n = max(1, round(L / (math.pi * r / nv)))           # straight voussoirs as wide as the ring's at the intrados
    w, gap = L / n, 0.05
    for k in range(n):
        x0, x1 = -a + k * w + gap / 2, -a + (k + 1) * w - gap / 2
        if worn and k in (1,): continue                   # one voussoir fallen from each face
        p += [(DRESS, (x0, 0.0, zi), (x1, 0.04, zo), None), (DRESS, (x0, -D - 0.04, zi), (x1, -D, zo), None)]
    if key:
        kw = math.pi * R / nv / 2 - 0.05
        p += [(DRESS, (-kw / 2, 0.0, zi), (kw / 2, 0.08, zo + 0.18), None), (DRESS, (-kw / 2, -D - 0.08, zi), (kw / 2, -D, zo + 0.18), None)]
    if worn: p += [moss(-0.55, -D / 2 + 0.05, top + 0.22, 0.42, 0.30), moss(0.62, -D / 2 - 0.08, top + 0.20, 0.30, 0.24)]
    return p

# ================================================================ city gatehouse (request gate_city_a, guild-district)
# The gate where a 15-wide processional street passes the inner (tall) wall into the upper city. Two
# 16-sided drum towers project on the field side; between them, recessed 1.0 behind the wall line,
# a round arch 6.0 wide and 7.0 to its crown, a portcullis hanging part-raised in its head (6.0
# clear under it), and the room over the arch: a crest panel and two lights outside, three windows
# on the town side. Crenellated like t1, the towers on corbelled parapets standing above the block.
# Its ends carry 3.5 of an 11-tall wall (walk 9.35, 3.0 deep, outer face on the run line), the
# section townwall_tall_* is to join.
CG_TOP, CG_WALK, CG_D = 11.60, 9.35, 3.0
def ngon(cx, cy, r, n=16):
    """A polygon in plan with a facet facing each of +-X and +-Y (n divisible by 4)."""
    return [(cx + r * math.cos(math.radians(180 / n + 360 / n * i)), cy + r * math.sin(math.radians(180 / n + 360 / n * i))) for i in range(n)]

def ring(cx, cy, ri, ro, z0, z1, mat, n=16, keep=lambda i: True):
    """A ring in plan (a parapet, a corbel course) as n sectors; keep(i) picks which (merlons)."""
    out = []
    for i in range(n):
        if not keep(i): continue
        a0, a1 = math.radians(180 / n + 360 / n * i), math.radians(180 / n + 360 / n * (i + 1))
        out.append(('pxy', mat, [(cx + ri * math.cos(a0), cy + ri * math.sin(a0)), (cx + ro * math.cos(a0), cy + ro * math.sin(a0)),
                                 (cx + ro * math.cos(a1), cy + ro * math.sin(a1)), (cx + ri * math.cos(a1), cy + ri * math.sin(a1))], z0, z1))
    return out

def drum(cx, cy, r, F):
    """A drum tower: battered dark plinth, string courses, slits on the field faces, a corbelled
    parapet with eight merlons, to 14.0."""
    ap = r * math.cos(math.radians(180 / 16))   # apothem: where a facet's face lies
    p = [('pxy', BASE, ngon(cx, cy, r + 0.14), 0.0, 0.75), ('pxy', BASE, ngon(cx, cy, r + 0.07), 0.75, 0.86),
         ('pxy', F, ngon(cx, cy, r), 0.86, 12.20),
         ('pxy', DRESS, ngon(cx, cy, r + 0.09), 4.00, 4.20), ('pxy', DRESS, ngon(cx, cy, r + 0.09), 8.00, 8.20)]
    for k, dr in enumerate((0.12, 0.24, 0.36)):   # corbels stepping out under the parapet
        p += ring(cx, cy, r - 0.4, r + dr, 12.20 + 0.20 * k, 12.40 + 0.20 * k, DRESS)
    ro = r + 0.40
    p += [('pxy', F, ngon(cx, cy, ro - 0.42), 12.80, 12.90)]              # the roof leads, inside the parapet
    p += ring(cx, cy, ro - 0.42, ro, 12.80, 13.15, F) + ring(cx, cy, ro - 0.46, ro + 0.05, 13.15, 13.25, DRESS)
    p += ring(cx, cy, ro - 0.42, ro, 13.25, 13.90, F, keep=lambda i: i % 2 == 0)
    p += ring(cx, cy, ro - 0.46, ro + 0.04, 13.90, 14.00, DRESS, keep=lambda i: i % 2 == 0)
    sx = 1 if cx > 0 else -1
    for z0, z1 in ((2.2, 3.3), (5.6, 6.8), (9.4, 10.6)):                  # slits: on the field face and the outer side
        p += [('ink', (cx - 0.06, cy + ap - 0.01, z0), (cx + 0.06, cy + ap + 0.012, z1), None)]
        a, b = sorted((cx + sx * (ap - 0.01), cx + sx * (ap + 0.012)))
        p += [('ink', (a, cy - 0.06, z0 + 0.5), (b, cy + 0.06, z1 + 0.5), None)]
    return p

def city_gate(sliced=False):
    """sliced: without the crest panel and the room's middle window, which go on gate_city_key_a and
    gate_city_crest_a, so that clip_x() can cut its two ends from it."""
    F = STY['t1']['face']
    X0, X1, YF, YB = -4.20, 4.20, -1.0, -4.90        # the block between the towers: arch face YF, town face YB
    r, spring, R = 3.0, 4.0, 3.60                     # the arch: radius, springing, outer edge of the ring
    p = [(BASE, (X0, YB - 0.12, 0.0), (X1, YF + 0.12, 0.75), None),
         ('ext', BASE, [(YB - 0.12, 0.75), (YF + 0.12, 0.75), (YF, 0.86), (YB, 0.86)], X0, X1, 4)]
    pt = lambda rad, th: (rad * math.cos(th), spring + rad * math.sin(th))
    M_ = 24
    for i in range(M_):                               # the arch ring and the spandrels, through the block
        a0, a1 = math.pi * i / M_, math.pi * (i + 1) / M_
        i0, i1, o0, o1 = pt(r, a0), pt(r, a1), pt(R, a0), pt(R, a1)
        p.append(('pxz', F, [i0, i1, o1, o0], YB, YF))
    for s_ in (-1, 1):                                # jambs, and the walls beside and over the ring
        lo, hi = sorted((s_ * r, s_ * 4.20))
        p += [(F, (lo, YB, 0.86), (hi, YF, spring), None), (DRESS, (lo - (0.05 if s_ > 0 else 0), YB - 0.06, spring - 0.20), (hi + (0.05 if s_ < 0 else 0), YF + 0.06, spring), None)]
        lo, hi = sorted((s_ * R, s_ * 4.20)); p.append((F, (lo, YB, spring), (hi, YF, spring + R), None))
    for i in range(M_ // 2):                          # the spandrels: from the ring out to the block's sides
        a0, a1 = math.pi * i / M_, math.pi * (i + 1) / M_
        for s_ in (-1, 1):
            o0, o1 = pt(R, a0), pt(R, a1)
            xa, xb = s_ * o0[0], s_ * o1[0]
            p.append(('pxz', F, [(xa, o0[1]), (xb, o1[1]), (xb, spring + R + 0.02), (xa, spring + R + 0.02)], YB, YF))
    p += [(F, (X0, YB, spring + R), (X1, YF, CG_TOP), None)]
    nv = 13                                           # voussoirs proud on both faces, a keystone at the crown
    for k in range(nv):
        a0, a1 = math.pi * k / nv + 0.05 / R, math.pi * (k + 1) / nv - 0.05 / R
        am, key = (a0 + a1) / 2, k == nv // 2
        Ro = R + (0.22 if key else 0.0)
        poly = [pt(r, a0), pt(r, a1), pt(Ro, a1), pt(Ro, am), pt(Ro, a0)]
        pr = 0.10 if key else 0.05
        p += [('pxz', DRESS, poly, YF, YF + pr), ('pxz', DRESS, poly, YB - pr, YB)]
    p += [(DRESS, (X0 - 0.06, YB - 0.10, 7.90), (X1 + 0.06, YF + 0.10, 8.10), 'x')]     # string course: the room's floor line
    for (qx, sx) in ((X0, 1), (X1, -1)):                                                 # quoins up the town-side corners
        p += quoins(qx, YB, sx, 1, 0.86, 7.90) + quoins(qx, YB, sx, 1, 8.10, CG_TOP)
    p += box_top(X0, YB, X1, YF, CG_TOP, F)
    # the portcullis, part raised: oak-dark iron grid in the arch head, bottom 6.0 (teeth to 5.85)
    py0, py1 = YF - 0.40, YF - 0.30
    for k in range(-5, 6):
        x = 0.48 * k
        ztop = spring + math.sqrt(max(0.0, r * r - x * x)) - 0.02
        if ztop < 6.10: continue
        p += [('steel', (x - 0.05, py0, 5.85), (x + 0.05, py1, ztop), 'z')]
    for z in (6.05, 6.45, 6.85):
        hw = math.sqrt(r * r - (z + 0.06 - spring) ** 2) - 0.02
        p.append(('steel', (-hw, py0 - 0.01, z), (hw, py1 + 0.01, z + 0.08), 'x'))
    # outside: a crest panel over the keystone and two lights in dressed surrounds
    cz = 8.35
    if not sliced: p += city_crest(YF)
    for x in (-2.0, 2.0):
        p += [(DRESS, (x - 0.38, YF - 0.02, 8.70), (x + 0.38, YF + 0.08, 10.65), None),
              ('ink', (x - 0.22, YF + 0.08, 8.86), (x + 0.22, YF + 0.10, 10.30), None),
              (DRESS, (x - 0.46, YF - 0.02, 8.62), (x + 0.46, YF + 0.12, 8.74), None)]
    # town side: three windows of the room, mullioned, with sills and hood moulds
    for x in ((-2.4, 2.4) if sliced else (-2.4, 0.0, 2.4)):
        p += [('ink', (x - 0.45, YB - 0.012, 8.70), (x + 0.45, YB + 0.004, 10.30), None),
              (DRESS, (x - 0.05, YB - 0.04, 8.70), (x + 0.05, YB, 10.30), None),
              (DRESS, (x - 0.58, YB - 0.10, 8.56), (x + 0.58, YB, 8.70), None),
              (DRESS, (x - 0.58, YB - 0.10, 10.30), (x + 0.58, YB, 10.48), None)]
    # the tall wall's stubs either side: 3.0 deep, walk 9.35, parapet, coping and merlons to 11.0
    for s_ in (-1, 1):
        a, b = sorted((s_ * 4.0, s_ * 7.5))
        p += [(BASE, (a, -CG_D - 0.12, 0.0), (b, 0.12, 0.75), None),
              ('ext', BASE, [(-CG_D - 0.12, 0.75), (0.12, 0.75), (0.0, 0.86), (-CG_D, 0.86)], a, b, 4),
              (F, (a, -CG_D, 0.80), (b, 0.0, CG_WALK - 0.14), None),
              (DRESS, (a, -0.44, CG_WALK - 0.18), (b, 0.10, CG_WALK + 0.02), 'x'),
              (F, (a, -CG_D, CG_WALK - 0.14), (b, -0.40, CG_WALK), None),
              (DRESS, (a, -CG_D - 0.02, CG_WALK - 0.10), (b, -CG_D + 0.16, CG_WALK + 0.18), 'x'),
              (F, (a, -0.40, CG_WALK - 0.10), (b, 0.0, 10.15), None),
              (DRESS, (a, -0.46, 10.15), (b, 0.06, 10.25), 'x')]
        for c in (s_ * 5.625, s_ * 6.875):   # merlons on the 1.25 rhythm, a crenel on the end joint
            p += [(F, (c - 0.375, -0.40, 10.25), (c + 0.375, 0.0, 10.90), None), (DRESS, (c - 0.415, -0.44, 10.90), (c + 0.415, 0.04, 11.00), None)]
        # a door from the walk into the room over the arch, in the block's side face
        xf = s_ * 4.20; a, b = sorted((xf, xf + s_ * 0.012))
        p += [('ink', (a, -2.55, CG_WALK), (b, -1.55, CG_WALK + 1.95), None)]
        a, b = sorted((xf, xf + s_ * 0.08)); p += [(DRESS, (a, -2.70, CG_WALK + 1.95), (b, -1.40, CG_WALK + 2.13), None)]
        p += drum(s_ * 5.20, 0.80, 2.30, F)
    return p

def city_crest(YF=-1.0, cz=8.35):
    """The crest panel over the city gate's keystone: a dressed frame, a blue shield, a gold cross."""
    return [(DRESS, (-0.62, YF - 0.02, cz), (0.62, YF + 0.10, cz + 1.55), None),
            ('pxz', 'blue', [(-0.42, cz + 1.38), (0.42, cz + 1.38), (0.42, cz + 0.70), (0.22, cz + 0.32), (0.0, cz + 0.18), (-0.22, cz + 0.32), (-0.42, cz + 0.70)], YF + 0.10, YF + 0.14),
            ('pxz', 'gold', [(-0.08, cz + 1.30), (0.08, cz + 1.30), (0.08, cz + 0.30), (-0.08, cz + 0.30)], YF + 0.14, YF + 0.17),
            ('pxz', 'gold', [(-0.36, cz + 1.00), (0.36, cz + 1.00), (0.36, cz + 0.86), (-0.36, cz + 0.86)], YF + 0.14, YF + 0.17)]

# ---- the city gate as slices (kit 1.5): gate_city_l / _r are the gatehouse cut at its centre line (a drum
# tower, the wall stub, half the block, a quarter of the arch with half the keystone, half the portcullis);
# a mid is 2.5 of the block over a flat crown at the arch's crown (7.0): straight voussoirs, the portcullis's
# bars, the string course, a window of the room on the town side, the battlements on a 1.25 rhythm. The key
# mid adds the keystone and the crest panel. l + r + gate_city_crest_a (at the origin) is gate_city_a, less
# the room's middle window; the street through it is 6.0 + n x 2.5 wide.
def city_gate_mid(L=2.5, key=False):
    F = STY['t1']['face']
    YF, YB, a = -1.0, -4.90, L / 2
    r, spring, R = 3.0, 4.0, 3.60
    zi, zo = spring + r, spring + R
    p = [(BASE, (-a, YB - 0.12, 0.0), (a, YF + 0.12, 0.75), None), ('ext', BASE, [(YB - 0.12, 0.75), (YF + 0.12, 0.75), (YF, 0.86), (YB, 0.86)], -a, a, 4),
         (F, (-a, YB, zi), (a, YF, CG_TOP), None),
         (DRESS, (-a, YB - 0.10, 7.90), (a, YF + 0.10, 8.10), 'x'),
         (DRESS, (-a, YB - 0.06, CG_TOP), (a, YF + 0.06, CG_TOP + 0.10), None)]
    n = 3; w = L / n
    for k in range(n):                                  # straight voussoirs on both faces
        x0, x1 = -a + k * w + 0.025, -a + (k + 1) * w - 0.025
        p += [(DRESS, (x0, YF, zi), (x1, YF + 0.05, zo), None), (DRESS, (x0, YB - 0.05, zi), (x1, YB, zo), None)]
    if key:
        p += [(DRESS, (-0.30, YF, zi), (0.30, YF + 0.10, zo + 0.22), None), (DRESS, (-0.30, YB - 0.10, zi), (0.30, YB, zo + 0.22), None)]
        p += city_crest(YF)
    py0, py1 = YF - 0.40, YF - 0.30                     # the portcullis: bars every 0.5, half bars on the seams
    for k in range(6):
        x = -a + 0.5 * k
        p.append(('steel', (max(-a, x - 0.05), py0, 5.85), (min(a, x + 0.05), py1, zi - 0.02), 'z'))
    for z in (6.05, 6.45, 6.85): p.append(('steel', (-a, py0 - 0.01, z), (a, py1 + 0.01, z + 0.08), 'x'))
    p += [('ink', (-0.45, YB - 0.012, 8.70), (0.45, YB + 0.004, 10.30), None), (DRESS, (-0.05, YB - 0.04, 8.70), (0.05, YB, 10.30), None),
          (DRESS, (-0.58, YB - 0.10, 8.56), (0.58, YB, 8.70), None), (DRESS, (-0.58, YB - 0.10, 10.30), (0.58, YB, 10.48), None)]
    for c in (-0.625, 0.625):                           # battlements front and back, on the walls' 1.25 rhythm
        for y0, y1 in ((YB, YB + 0.35), (YF - 0.35, YF)):
            p += [(F, (c - 0.375, y0, CG_TOP + 0.10), (c + 0.375, y1, CG_TOP + 0.85), None), (DRESS, (c - 0.415, y0 - 0.04, CG_TOP + 0.85), (c + 0.415, y1 + 0.04, CG_TOP + 0.95), None)]
    return p

# ================================================================ tall town wall (request townwall_tall_a, guild-district)
# The inner wall of a capital, about twice the market town's: the section gate_city_a's stubs carry
# (3.0 deep, walk 9.35, parapet, coping and merlons to 11.0 on the 1.25 rhythm, outer face on the run
# line), so a run butts against the city gate. The walk is covered: a lean-to tile roof rests on a
# timber plate laid over the merlon caps and rises inward to a post-and-plate frame on the town-side
# kerb (posts on the span joints and middles), shedding rain out over the field. An arrow slit in
# every merlon, under the eave. The roof is landmarks' quiet slate, calm against the stone. On the town side each span is a blind arch (the arcade that carries
# the walk), its back in the dark base stone so the recess reads; impost and key in dressed stone.
TT_D, TT_WALK = CG_D, CG_WALK
TT_RS = 0.32                          # the walk roof's slope, rise per unit run (about 18 degrees)
TT_TH = 0.14                          # roof slab, measured plumb
TT_EAVE, TT_BACK = 0.12, -3.12        # the roof's outer eave and its back edge over the town-side frame
def tt_rz(y):
    """Underside of the walk roof at y: through the plate on the merlon caps (11.12 at y -0.44)."""
    return 11.12 - TT_RS * (y + 0.44)
TT_TOP = round(tt_rz(TT_BACK) + TT_TH, 2)      # 12.12, the roof's back edge: the span's highest point

def tt_roof(x0, x1, back=TT_BACK, eave=TT_EAVE):
    return [('ext', 'steel.106', [(back, tt_rz(back)), (eave, tt_rz(eave)), (eave, tt_rz(eave) + TT_TH), (back, tt_rz(back) + TT_TH)], x0, x1, 4)]

def tt_frame(x0, x1, posts):
    """The town-side frame under the roof's back edge: kerb, posts at `posts`, a plate."""
    p = [(DRESS, (x0, -TT_D - 0.02, TT_WALK - 0.10), (x1, -TT_D + 0.16, TT_WALK + 0.18), 'x'),     # the walk's kerb, as gate_city_a
         ('wood.001', (x0, -TT_D - 0.02, 11.76), (x1, -TT_D + 0.16, 11.92), 'x')]                 # plate
    for a, b in posts:
        p.append(('wood.001', (a, -TT_D + 0.01, TT_WALK + 0.18), (b, -TT_D + 0.13, 11.76), 'z'))
    return p

def tt_top(x0, x1, merlons):
    """Everything from the walk up on a straight run x0..x1: string course, walk, parapet, coping,
    merlons (centres) each with a slit, the plate over them, the frame and the roof."""
    F = STY['t1']['face']
    p = [(DRESS, (x0, -0.44, TT_WALK - 0.18), (x1, 0.10, TT_WALK + 0.02), 'x'),     # string course under the parapet
         (F, (x0, -TT_D, TT_WALK - 0.14), (x1, -0.40, TT_WALK), None),             # walk
         (F, (x0, -0.40, TT_WALK - 0.10), (x1, 0.0, 10.15), None),                 # parapet
         (DRESS, (x0, -0.46, 10.15), (x1, 0.06, 10.25), 'x'),                      # coping (the crenel sills)
         ('wood.001', (x0, -0.44, 11.0), (x1, 0.04, 11.10), 'x')]                  # plate on the merlon caps, over the crenels
    for c in merlons:
        p += [(F, (c - 0.375, -0.40, 10.25), (c + 0.375, 0.0, 10.90), None), (DRESS, (c - 0.415, -0.44, 10.90), (c + 0.415, 0.04, 11.0), None),
              ('ink', (c - 0.05, -0.004, 10.33), (c + 0.05, 0.012, 10.84), None)]
    return p

def tt_span(L=2.5, arch=True):
    h, F = L / 2, STY['t1']['face']
    p = [(BASE, (-h, -TT_D - 0.12, 0.0), (h, 0.12, 0.75), None),
         ('ext', BASE, [(-TT_D - 0.12, 0.75), (0.12, 0.75), (0.0, 0.86), (-TT_D, 0.86)], -h, h, 4)]
    if arch:
        # the blind arch on the town side: piers 0.35 at each end (two spans make a 0.70 pier), the
        # recess 0.50 deep, springing at 6.40 under a stepped head to 7.30
        R, s, back = h - 0.35, 6.40, -TT_D + 0.50
        p += [(F, (-h, back, 0.80), (h, 0.0, TT_WALK - 0.14), None),
              (F, (-h, -TT_D, 0.80), (-R, back, TT_WALK - 0.14), None), (F, (R, -TT_D, 0.80), (h, back, TT_WALK - 0.14), None),
              (F, (-R, -TT_D, s + 0.90), (R, back, TT_WALK - 0.14), None),
              (BASE, (-R, back - 0.02, 0.80), (R, back, s + 0.90), None)]          # the recess's back, dark
        for hw0, hw1, z in ((R, R - 0.20, s + 0.30), (R - 0.20, R - 0.50, s + 0.58), (R - 0.50, 0.0, s + 0.78)):
            for sx in (-1, 1):
                a, b = sorted((sx * hw0, sx * hw1)); p.append((F, (a, -TT_D, z), (b, back, s + 0.90), None))
        for sx in (-1, 1):   # imposts on the piers' faces
            a, b = sorted((sx * h, sx * (R - 0.04))); p.append((DRESS, (a, -TT_D - 0.06, s - 0.14), (b, -TT_D + 0.02, s), 'x'))
        p.append((DRESS, (-0.16, -TT_D - 0.06, s + 0.70), (0.16, -TT_D + 0.02, s + 1.02), None))   # key over the head
    else:
        p.append((F, (-h, -TT_D, 0.80), (h, 0.0, TT_WALK - 0.14), None))
    p.append((DRESS, (-h, -0.06, 4.40), (h, 0.10, 4.60), 'x'))     # string course on the field face, as the towers'
    mer = [-h + 0.625 + 1.25 * k for k in range(round(L / 1.25))]
    posts = [(-h, -h + 0.07), (h - 0.07, h)] + ([(-0.07, 0.07)] if L > 2 else [])
    return p + tt_top(-h, h, mer) + tt_frame(-h, h, posts) + tt_roof(-h, h)

def tt_end():
    """The run closed: a pier 0.9 wide proud 0.15 of both faces, quoined, a stone end wall closing
    the walk up under the roof, the roof carried over it. Symmetric: closes either end."""
    F = STY['t1']['face']
    yo, yi = 0.15, -TT_D - 0.15
    p = [(BASE, (-0.57, yi - 0.12, 0.0), (0.57, yo + 0.12, 0.75), None), (F, (-0.45, yi, 0.75), (0.45, yo, TT_WALK + 0.02), None),
         (DRESS, (-0.50, -0.46, TT_WALK - 0.18), (0.50, yo + 0.04, TT_WALK + 0.02), None),
         ('ext', F, [(yi, TT_WALK), (yo, TT_WALK), (yo, tt_rz(yo)), (yi, tt_rz(yi))], -0.45, 0.45, 4)]
    for qx, sx in ((-0.45, 1), (0.45, -1)):
        for qy, sy in ((yi, 1), (yo, -1)): p += quoins(qx, qy, sx, sy, 0.86, TT_WALK - 0.18)
    p += [('ink', (-0.06, yo - 0.004, 10.0), (0.06, yo + 0.012, 10.70), None), ('ink', (-0.06, yi - 0.012, 10.2), (0.06, yi + 0.004, 10.9), None)]
    return p + tt_roof(-0.60, 0.60, back=yi - 0.12, eave=yo + 0.12)

def tt_tower_body(x0, y0, x1, y1, top, doors):
    """A square tower block x0..x1, y0..y1 to `top`, crenellated; quoins on every corner, the
    wall's string course carried round, doors (ink) where the walk enters: (face, a, b)."""
    F = STY['t1']['face']
    p = [(BASE, (x0 - 0.12, y0 - 0.12, 0.0), (x1 + 0.12, y1 + 0.12, 0.75), None),
         ('ext', BASE, [(y0 - 0.12, 0.75), (y1 + 0.12, 0.75), (y1, 0.86), (y0, 0.86)], x0 - 0.12, x1 + 0.12, 4),
         (F, (x0, y0, 0.80), (x1, y1, top), None),
         (DRESS, (x0 - 0.10, y0 - 0.10, 4.40), (x1 + 0.10, y1 + 0.10, 4.60), None),
         (DRESS, (x0 - 0.10, y0 - 0.10, TT_WALK - 0.18), (x1 + 0.10, y1 + 0.10, TT_WALK + 0.02), None)]
    for (qx, sx) in ((x0, 1), (x1, -1)):
        for (qy, sy) in ((y0, 1), (y1, -1)):
            p += quoins(qx, qy, sx, sy, 0.86, 4.40) + quoins(qx, qy, sx, sy, 4.60, TT_WALK - 0.18) + quoins(qx, qy, sx, sy, TT_WALK + 0.02, top)
    for face, a, b in doors:   # walk doors: dark openings 1.0 wide, 2.0 high, under a dressed lintel
        if face in ('-x', '+x'):
            xf = x0 if face == '-x' else x1; sx = -1 if face == '-x' else 1
            u, v = sorted((xf, xf + sx * 0.012)); w0, w1 = sorted((xf - sx * 0.004, xf + sx * 0.08))
            p += [('ink', (u, a, TT_WALK), (v, b, TT_WALK + 2.0), None), (DRESS, (w0, a - 0.14, TT_WALK + 2.0), (w1, b + 0.14, TT_WALK + 2.18), None)]
        else:
            yf = y0 if face == '-y' else y1; sy = -1 if face == '-y' else 1
            u, v = sorted((yf, yf + sy * 0.012)); w0, w1 = sorted((yf - sy * 0.004, yf + sy * 0.08))
            p += [('ink', (a, u, TT_WALK), (b, v, TT_WALK + 2.0), None), (DRESS, (a - 0.14, w0, TT_WALK + 2.0), (b + 0.14, w1, TT_WALK + 2.18), None)]
    return p + box_top(x0, y0, x1, y1, top, F)

def tt_tower():
    """On the run, centred on a span joint: 4.4 wide, standing 1.6 out on the field side and 0.4 in
    on the town side, to 13.0 and crenellated. The walk passes through it; slits up the field face,
    a door at the foot on the town side."""
    x0, y0, x1, y1 = -2.2, -TT_D - 0.40, 2.2, 1.60
    p = tt_tower_body(x0, y0, x1, y1, 13.0, [('-x', -2.30, -1.10), ('+x', -2.30, -1.10)])
    for z0, z1 in ((2.4, 3.5), (6.0, 7.1), (10.2, 11.3)):
        p += [('ink', (-0.06, y1 - 0.005, z0), (0.06, y1 + 0.012, z1), None), (DRESS, (-0.18, y1 - 0.004, z0 - 0.12), (0.18, y1 + 0.05, z0), None)]
        for xf, s_ in ((x0, -1), (x1, 1)):
            a, b = sorted((xf, xf + s_ * 0.012)); p.append(('ink', (a, 0.55, z0 + 0.4), (b, 0.67, z1 + 0.4), None))
    p += [('wood.001', (-0.55, y0 - 0.04, 0.80), (0.55, y0 + 0.02, 2.70), 'z'), (DRESS, (-0.72, y0 - 0.08, 0.0), (0.72, y0 + 0.02, 0.80), None),
          (DRESS, (-0.72, y0 - 0.08, 2.70), (0.72, y0 + 0.02, 2.92), None),
          ('ink', (-0.06, y0 - 0.012, 6.0), (0.06, y0 + 0.004, 7.1), None)]
    return p

def tt_corner_out():
    """The outside turn: a square tower over the corner (3.8 square, standing 0.4 proud of both outer
    faces) that both runs and their roofs run into; doors where the walks come in."""
    x0, y0, x1, y1 = -TT_D - 0.40, -TT_D - 0.40, 0.40, 0.40
    p = tt_tower_body(x0, y0, x1, y1, 13.0, [('-x', -2.30, -1.10), ('-y', -2.30, -1.10)])
    for z0, z1 in ((2.4, 3.5), (6.0, 7.1), (10.2, 11.3)):
        a, b = sorted((x1, x1 + 0.012)); c_, d_ = sorted((y1, y1 + 0.012))
        p += [('ink', (a, -1.56, z0), (b, -1.44, z1), None), ('ink', (-1.56, c_, z0), (-1.44, d_, z1), None)]
    return p

def tt_corner_in():
    """The inside turn: fills the square behind both runs. Walk, kerb, frame and parapet turn the
    corner; the two walk roofs meet in a valley on the diagonal."""
    F = STY['t1']['face']
    p = [(BASE, (-TT_D - 0.12, -TT_D - 0.12, 0.0), (0.0, 0.0, 0.75), None), (F, (-TT_D, -TT_D, 0.75), (0.0, 0.0, TT_WALK - 0.14), None),
         (F, (-TT_D, -TT_D, TT_WALK - 0.14), (0.0, 0.0, TT_WALK), None),
         (F, (-0.40, -0.40, TT_WALK - 0.10), (0.0, 0.0, 10.15), None), (DRESS, (-0.46, -0.46, 10.15), (0.06, 0.06, 10.25), None),
         (F, (-0.40, -0.40, 10.25), (0.0, 0.0, 10.90), None), (DRESS, (-0.44, -0.44, 10.90), (0.04, 0.04, 11.0), None),
         ('wood.001', (-0.44, -0.44, 11.0), (0.04, 0.04, 11.10), None),
         (DRESS, (-TT_D - 0.02, -TT_D - 0.02, TT_WALK - 0.10), (0.0, -TT_D + 0.16, TT_WALK + 0.18), None),
         (DRESS, (-TT_D - 0.02, -TT_D - 0.02, TT_WALK - 0.10), (-TT_D + 0.16, 0.0, TT_WALK + 0.18), None),
         ('wood.001', (-TT_D - 0.02, -TT_D - 0.02, 11.76), (0.0, -TT_D + 0.16, 11.92), None),
         ('wood.001', (-TT_D - 0.02, -TT_D - 0.02, 11.76), (-TT_D + 0.16, 0.0, 11.92), None),
         ('wood.001', (-TT_D + 0.01, -TT_D + 0.01, TT_WALK + 0.18), (-TT_D + 0.13, -TT_D + 0.13, 11.76), 'z')]
    top = lambda t: tt_rz(t) + TT_TH
    B, E = TT_BACK, TT_EAVE
    p += [('slab', 'steel.106', [(B, B, top(B)), (E, B, top(B)), (E, E, top(E))], TT_TH),     # under the run along +X: slopes to +Y
          ('slab', 'steel.106', [(B, B, top(B)), (E, E, top(E)), (B, E, top(B))], TT_TH)]     # under the run along +Y: slopes to +X
    return p

# ---- the tall wall's post and stair (request townwall_tall_stair_a): the pieces left out of townwall_tall_a
def tt_post():
    """A buttress over a span joint on the field face (+y), as townwall_post_a but for the tall wall:
    1.0 wide, two stages (1.2 out to the string course at 4.4, 0.8 out above it), each with a dressed
    weathering, dying into the face under the walk's string course. Quoined; on the plinth."""
    F = STY['t1']['face']
    p = [('ext', BASE, [(-0.05, 0.0), (1.32, 0.0), (1.32, 0.75), (1.20, 0.86), (-0.05, 0.86)], -0.62, 0.62, 4),
         ('ext', F, [(-0.05, 0.80), (1.20, 0.80), (1.20, 4.40), (-0.05, 4.40)], -0.50, 0.50, 4),
         ('ext', DRESS, [(-0.05, 4.40), (1.26, 4.40), (1.26, 4.52), (0.80, 4.96), (-0.05, 4.96)], -0.54, 0.54, 4),    # first weathering
         ('ext', F, [(-0.05, 4.96), (0.80, 4.96), (0.80, 7.70), (-0.05, 8.70)], -0.44, 0.44, 4),
         ('ext', DRESS, [(-0.05, 8.70), (0.80, 7.70), (0.86, 7.70), (0.86, 7.80), (-0.05, 8.86)], -0.48, 0.48, 4)]    # the top weathering
    for qx, sx in ((-0.50, 1), (0.50, -1)): p += quoins(qx, 1.20, sx, -1, 0.86, 4.40)
    for qx, sx in ((-0.44, 1), (0.44, -1)): p += quoins(qx, 0.80, sx, -1, 4.96, 7.70)
    return p

TTS_N, TTS_H = 63, 9.55               # risers and the top landing, 0.02 over the walk's kerb (9.53)
TTS_IN, TTS_MID, TTS_OUT = -TT_D - 0.02, -4.25, -5.40      # the stair's two flights: upper (inner) and lower (outer)
TTS_N1 = 34                           # risers in the lower flight, its last the half landing
def tt_stair(sign):
    """A dog-leg stair against the town face, 7.5 long over three spans, 2.4 deep. The lower flight
    (outer) climbs toward +X*sign from the ground to a half landing at the far end; the upper flight
    (against the wall) climbs back to a landing between two of the frame's posts, reaching over the
    kerb onto the walk with one 0.20 step down. Open edges, as townwall_stair_*: a parapet hid every
    tread at the game camera. Quoins up the tall corner at the foot. sign 1: climbs toward +X first."""
    F, r = STY['t1']['face'], TTS_H / TTS_N
    X = lambda a, b: tuple(sorted((sign * a, sign * b)))
    xs, xh, xe, xl = -3.75, 2.70, 3.75, -2.59            # foot, half landing's start, far end, top landing's edge
    g1 = (xh - xs) / (TTS_N1 - 1); g2 = (xh - xl) / (TTS_N - TTS_N1 - 1)
    PW = 0.0                                             # no parapets: they hid every tread at the game camera
    hh = r * TTS_N1
    st = []
    def step(xa, xb, y0, y1, top):
        a, b = X(xa, xb)
        return [(F, (a, y0, 0.0), (b, y1, top - 0.04), None), (DRESS, (a, y0, top - 0.04), (b, y1, top), 'x')]
    for k in range(TTS_N1 - 1):                          # lower flight, outer strip
        st += step(xs + k * g1, xs + (k + 1) * g1, TTS_OUT + PW, TTS_MID, r * (k + 1))
    st += step(xh, xe, TTS_OUT + PW, TTS_IN, hh)          # half landing, both strips
    for k in range(TTS_N - TTS_N1 - 1):                  # upper flight, inner strip, climbing back
        st += step(xh - (k + 1) * g2, xh - k * g2, TTS_MID + PW, TTS_IN, hh + r * (k + 1))
    st += step(xs, xl, TTS_MID + PW, TTS_IN, TTS_H)       # top landing
    a, b = X(-3.66, xl); st.append((DRESS, (a, TTS_IN, TTS_H - 0.04), (b, -2.70, TTS_H), 'x'))   # threshold over the kerb
    for qx, sx in ((xs, 1),):                             # quoins up the tall corner at the foot of the upper flight
        st += quoins(sign * qx, TTS_MID, sign * sx, 1, 0.0, TTS_H - 0.04)
    return st

# ================================================================ bollards and chain (request fence_bollard_chain_a)
# A short bollard 0.30 square and 0.90 tall at each span's start (-X), a rope swagged from its
# collar to the next span's bollard, BC_SAG down at the middle: the edge of a terrace, a café or a
# quay where a fence would be too much. Outer face on y = 0 like every line; the bollard stands on
# y -0.30..0 and the rope runs at its middle. The rope is its own flat material (bone.105) so a
# colourway can make it a chain (steel) or an old hemp (dirt) without touching the bollard.
BC, BC_Y, BC_TIE, BC_SAG, BC_W = 0.30, -0.15, 0.70, 0.25, 0.09
def bollard(x0, y0, w=BC):
    """A bollard with its -X, -Y corner at x0, y0: a timber shaft, a rope collar, a cap and a ridge."""
    x1, y1, c = x0 + w, y0 + w, 0.03
    return [('pxy', 'wood', chamfer(x0 + 0.01, y0 + 0.01, x1 - 0.01, y1 - 0.01, c), 0.0, 0.80),
            ('pxy', 'bone.105', chamfer(x0 - 0.005, y0 - 0.005, x1 + 0.005, y1 + 0.005, c), BC_TIE - 0.06, BC_TIE + 0.04),   # the collar the rope hangs from
            ('pxy', 'wood', chamfer(x0, y0, x1, y1, c), 0.80, 0.83),                                             # the cap
            ('ext', 'wood', [(y0 + 0.02, 0.83), (y1 - 0.02, 0.83), ((y0 + y1) / 2, 0.90)], x0 + 0.02, x1 - 0.02, 4)]   # a weathered ridge, sheds rain
def bc_swag(x0, x1, sag=BC_SAG, n=14):
    """The rope, a parabola from x0 to x1 hanging sag at the middle: n plumb-cut quads, BC_W deep and thick."""
    pts = [(x0 + (x1 - x0) * k / n, BC_TIE - 0.02 - 4 * sag * (k / n) * (1 - k / n)) for k in range(n + 1)]
    out = []
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        t = BC_W / 2 * math.hypot(bx - ax, bz - az) / (bx - ax)
        out.append(('pxz', 'bone.105', [(ax, az - t), (bx, bz - t), (bx, bz + t), (ax, az + t)], BC_Y - BC_W / 2, BC_Y + BC_W / 2))
    return out
def bc_span(L, sag=BC_SAG):
    h = L / 2
    return bollard(-h, -BC) + bc_swag(-h + BC - 0.02, h + 0.03, sag)   # the rope buries 3 cm in the next span's bollard

# ================================================================ dry-stone field wall (request drystone_wall_span_a)
# An unmortared wall of rounded granite fieldstones for old field boundaries on the heath: no coping and
# no mortar, a row of rounded top stones for a lumpy skyline, pale lichen and moss on the stones, grass at
# the foot. 0.66 deep and plumb (a stepped batter read as a ruled line at the game camera), the body to 0.88 and
# the top stones to 1.00-1.12. Outer face y = 0 like every line; two-sided. The face is the fieldstone
# drawing (stone.107); the top stones and loose stones are the same drawing, so they read as one stone.
DS = 'stone.107'
MATS[DS] = 'lines/drystone'
DS_D, DS_LIFT, DS_BODY = 0.66, 0.50, 0.88
LICHEN = 'bone.105'     # flat bone, reused from the bollard rope: pale lichen
def rot(pts, cx, cy, t):
    c, s = math.cos(t), math.sin(t)
    return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts]

def rstone(cx, cy, z, w, d, h, turn=0.0, mat=DS):
    """A rounded fieldstone lying at z: a chamfered block and a smaller chamfered cap on it, so its
    silhouette is a lump, not a brick. turn: radians in plan."""
    lo = [(x - w / 2, y - d / 2) for x, y in chamfer(0, 0, w, d, min(w, d) * 0.30)]
    hi = [(x - w / 2, y - d / 2) for x, y in chamfer(0.05, 0.04, w - 0.05, d - 0.04, min(w, d) * 0.28)]
    return [('pxy', mat, rot(lo, cx, cy, turn), z, z + h * 0.68),
            ('pxy', mat, rot(hi, cx, cy, turn), z + h * 0.68 - 0.005, z + h)]

def ds_body(x0, x1, top=DS_BODY, y_out=0.0, d=DS_D):
    """The body between x0 and x1, plumb: a batter drawn as a ledge read as a ruled line at the game camera."""
    return [(DS, (x0, y_out - d, 0.0), (x1, y_out, top), None)]

def ds_tops(x0, lens, tops, skip=(), seed=0, y_out=0.0, z=DS_BODY - 0.02):
    """Top stones along the run from x0: each its own length and height, a hair apart, nudged in depth."""
    p, x = [], x0
    for i, (l, t) in enumerate(zip(lens, tops)):
        if i not in skip:
            k = (i * 7 + seed * 3) % 5
            d = 0.48 + 0.02 * (k % 3)
            p += rstone(x + l / 2, y_out - DS_D / 2 + 0.015 * (k - 2), z, l - 0.02, d, t - z, turn=0.04 * (k - 2))
        x += l
    return p

def ds_tufts(x0, x1, seed=0, y_out=0.0, d=DS_D, step=0.34):
    """Grass at the foot of both faces, never in a row: heights and nudges from the seed."""
    p, x, k = [], x0 + 0.12, seed
    while x < x1 - 0.08:
        h = 0.13 + 0.05 * ((k * 5) % 3)
        p += tuft(x, y_out + 0.04, 0.0, h)
        p += tuft(x + 0.15 * ((k % 3) - 1) / 2 + 0.08, y_out - d - 0.04, 0.0, 0.12 + 0.05 * ((k * 3) % 3))
        x += step + 0.07 * ((k * 7) % 3); k += 1
    return p

def lichen_face(x, z, w=0.12, h=0.07, y_out=0.0, back=False):
    """A pale lichen patch on a face: a flat lozenge standing 0.01 proud of the face it sits on."""
    poly = [(x - w / 2, z), (x - w / 4, z - h / 2), (x + w / 3, z - h / 2.2), (x + w / 2, z + h / 6), (x + w / 5, z + h / 2), (x - w / 3, z + h / 2.4)]
    inset = 0.0
    if back:
        fy = y_out - DS_D + inset
        return ('pxz', LICHEN, poly, fy - 0.01, fy + 0.02, 1)
    fy = y_out - inset
    return ('pxz', LICHEN, poly, fy - 0.02, fy + 0.01, 1)

DS_LENS_A = [0.30, 0.36, 0.28, 0.40, 0.32, 0.30, 0.26, 0.28]
DS_TOPS_A = [1.04, 1.08, 1.01, 1.10, 1.05, 1.02, 1.07, 1.03]
def ds_span(L, lens, tops, skip=(), extra=(), seed=0, lichen=()):
    h = L / 2
    p = ds_body(-h, h) + ds_tops(-h, lens, tops, skip, seed) + ds_tufts(-h, h, seed)
    for x, z, back in lichen: p.append(lichen_face(x, z, back=back))
    return p + list(extra)

def ds_curve(sign, segs=6, turn=15.0):
    """A span bent `turn` degrees in plan (15: radius 9.55; the gentle ones 7.5 and 5, request
    drystone_wall_curve_gentle_a): the outer line an arc 2.5 long between ends on y = 0 (x = +-1.246 at 15), the end
    faces radial (turned turn / 2). sign +1 bulges outward (+Y: a convex turn), -1 inward."""
    T = math.radians(turn); R = 2.5 / T; s = R * (1 - math.cos(T / 2))
    cy = (-R + s) if sign > 0 else (R - s)                 # the arc's centre
    def pt(r, a):                                          # a = angle from the chord's normal, -T/2..T/2
        return (r * math.sin(a), cy + sign * r * math.cos(a)) if sign > 0 else (r * math.sin(a), cy - r * math.cos(a))
    ro = R; ri = R - DS_D if sign > 0 else R + DS_D
    ins = (lambda r, dd: r - dd) if sign > 0 else (lambda r, dd: r + dd)
    p = []
    for k in range(segs):
        a0, a1 = -T / 2 + T * k / segs, -T / 2 + T * (k + 1) / segs
        q = [pt(ro, a0), pt(ro, a1), pt(ri, a1), pt(ri, a0)]
        p.append(('pxy', DS, q, 0.0, DS_BODY))
    # top stones and tufts along the arc's middle line
    rm = (ro + ri) / 2; acc = -1.25
    for i, (l, t) in enumerate(zip(DS_LENS_A, [1.06, 1.02, 1.09, 1.04, 1.08, 1.01, 1.05, 1.07])):
        a = (acc + l / 2) / R; cx, cyy = pt(rm, a)
        p += rstone(cx, cyy, DS_BODY - 0.02, l - 0.02, 0.48 + 0.02 * (i % 3), t - DS_BODY + 0.02, turn=a + 0.03 * ((i % 3) - 1))
        acc += l
    k = 0; acc = -1.10
    while acc < 1.15:
        a = acc / R
        for r, hh in ((ins(ro, -0.04), 0.14 + 0.05 * (k % 3)), (ins(ri, 0.04), 0.12 + 0.05 * ((k * 2) % 3))):
            x, y = pt(r, a); p += tuft(x, y, 0.0, hh)
        acc += 0.36 + 0.06 * (k % 3); k += 1
    p.append(lichen_face(-0.55, 0.62, y_out=pt(ro, -0.55 / R)[1]))
    return p

def ds_ragged(x0, x1, segs, seed=0):
    """A broken body: segs (x0, x1, top) left to right, each its own height; top stones only where it
    still stands above the lift, a few loose ones lying on the lower stretches."""
    p = []
    for a, b, t in segs:
        p += ds_body(a, b, t)
        if t > DS_LIFT + 0.20:
            n = max(1, round((b - a) / 0.32)); l = (b - a) / n
            p += ds_tops(a, [l] * n, [t + 0.14 + 0.03 * ((i + seed) % 3) for i in range(n)], seed=seed, z=t - 0.02)
    return p

def spill(cx, cy, n, spread_x, spread_y, seed=0, z=0.0):
    """Fallen fieldstones lying on the grass: n rounded stones, sizes and turns from the seed."""
    p = []
    for i in range(n):
        k = (i * 11 + seed * 5) % 17
        a = 2.399 * (i + seed)                                       # the golden angle, so they don't line up
        rr = 0.35 + 0.65 * ((k % 7) / 6)
        w = 0.22 + 0.05 * (k % 4); d = 0.18 + 0.04 * (k % 3)
        p += rstone(cx + spread_x * rr * math.cos(a), cy + spread_y * rr * math.sin(a), z, w, d, 0.13 + 0.03 * (k % 3), turn=a)
    return p

def ds_stile():
    """A step stile: two long through-stones stand out of both faces as steps (climb either side), the
    top stones over the crossing left out and one flat crossing stone laid in their place."""
    lens = [0.30, 0.36, 0.28, 0.40, 0.32, 0.30, 0.26, 0.28]
    p = ds_body(-1.25, 1.25) + ds_tops(-1.25, lens, DS_TOPS_A, skip=(4, 5), seed=2) + ds_tufts(-1.25, 1.25, 2)
    for x, z in ((-0.42, 0.30), (-0.04, 0.58)):
        p.append((DS, (x - 0.18, -DS_D - 0.34, z - 0.11), (x + 0.18, 0.34, z), None))      # a through-stone, 0.34 out each side
    p.append((DS, (0.31, -DS_D - 0.04, DS_BODY - 0.02), (0.93, 0.04, DS_BODY + 0.08), None))  # the flat crossing stone on top
    return p

GP_X0, GP_X1, GP_TOP = 0.70, 1.14, 1.34      # pier inner and outer faces (each side), body top
def ds_pier(sx, seed=0):
    """A square rubble gate pier on the side sx (-1 left, +1 right): the fieldstone body 0.08 deeper than the
    wall each side, corner stones a hair proud in alternating courses (so it reads built, not a block), a
    flat cap stone oversailing 0.05, a lumpy top stone on it."""
    a, b = sorted((sx * GP_X0, sx * GP_X1))
    y0, y1 = -DS_D - 0.06, 0.06
    p = [(DS, (a, y0, 0.0), (b, y1, GP_TOP), None)]
    zs = [0.0, 0.24, 0.46, 0.70, 0.92, 1.12]
    for i, z in enumerate(zs):
        hgt = (zs[i + 1] if i + 1 < len(zs) else GP_TOP) - z - 0.02
        long_x = (i + seed) % 2 == 0                        # long on the face, then long on the side
        lx, ly = (0.28, 0.20) if long_x else (0.18, 0.30)
        xi = sx * GP_X0                                    # the opening's corner: it shows most
        xa, xb = sorted((xi - sx * 0.02, xi + sx * lx))    # 0.02 proud into the opening
        for ya, yb in ((y1 - ly, y1 + 0.02), (y0 - 0.02, y0 + ly)):    # front corner, back corner, 0.02 proud of the face
            p.append((DS, (xa, ya, z + 0.01), (xb, yb, z + 0.01 + hgt), None))
    cap = [(x - 0.05, y - 0.05) for x, y in chamfer(a, y0, b + 0.10, y1 + 0.10, 0.04)]
    p.append(('pxy', DS, cap, GP_TOP, GP_TOP + 0.11))                                  # the flat cap stone, oversailing 0.05, its corners knocked off
    # the wall's end tied in: the body runs to the span seam, its top stones lap into the pier's side
    c, d = sorted((sx * GP_X1 - sx * 0.02, sx * 1.25))
    p += ds_body(c, d)
    p += rstone(sx * 1.10, -DS_D / 2 + 0.01, DS_BODY - 0.02, 0.30, 0.50, 0.20, turn=0.05 * sx)      # its last top stone, half into the pier
    p.append((DS, (min(sx * GP_X1, sx * 1.22), -DS_D - 0.09, 0.30), (max(sx * GP_X1, sx * 1.22), 0.09, 0.40), None))   # a through tie-stone, pier to wall
    p += tuft(sx * 0.80, 0.10, 0.0, 0.17) + tuft(sx * 1.05, -DS_D - 0.10, 0.0, 0.15) + tuft(sx * 1.18, 0.08, 0.0, 0.13)
    p.append(lichen_face(sx * 0.98, 0.84 + 0.12 * seed))
    return p

def ds_gate_piers():
    return ds_pier(-1, 0) + ds_pier(1, 1) + tuft(-0.30, -0.20, 0.0, 0.12) + tuft(0.42, -0.50, 0.0, 0.14)

def ds_field_gate():
    """A five-bar timber field gate across the 1.40 opening, in the wall's middle, hung on iron crooks in the
    left pier and shut against the right: hanging stile, head stile, five bars, a brace from the hinge foot."""
    yb, yf = -DS_D / 2 - 0.04, -DS_D / 2 + 0.04
    g = [('wood', (-0.69, yb - 0.01, 0.08), (-0.59, yf + 0.01, 1.14), 'z'),        # hanging stile, stout
         ('wood', (0.60, yb, 0.10), (0.68, yf, 1.10), 'z')]                     # head stile
    for zb in (0.18, 0.39, 0.60, 0.81, 1.02):
        g.append(('wood', (-0.59, yb + 0.01, zb), (0.60, yf - 0.01, zb + 0.07), 'x'))
    g += [('beam', 'wood', (-0.58, 0.22), (0.40, 1.04), 0.08, (yf - 0.01, yf + 0.03)),
          ('steel', (-0.76, yb, 0.22), (-0.55, yf, 0.27), 'x'), ('steel', (-0.76, yb, 0.98), (-0.55, yf, 1.03), 'x'),
          ('steel', (0.56, yb - 0.01, 0.88), (0.74, yf + 0.01, 0.94), 'x')]      # the hinge straps and the latch
    return g

def ds_creep():
    """A sheep creep (a smoot): a square hole through the foot of the wall, 0.50 wide and 0.55 high, under a
    long lintel stone, with upright jamb stones each side and the flat stone that blocks it leaning by it."""
    lens = DS_LENS_A
    p = ds_body(-1.25, -0.25) + ds_body(0.25, 1.25)
    p += [(DS, (-0.26, -DS_D, 0.69), (0.26, 0.0, DS_BODY), None)]                    # the wall over the lintel
    p += [(DS, (-0.44, -DS_D - 0.03, 0.55), (0.44, 0.03, 0.70), None)]                          # the lintel
    for x in (-0.40, 0.25):
        p.append((DS, (x, -DS_D - 0.02, 0.0), (x + 0.15, 0.02, 0.55), None))                      # jamb stones
    p += ds_tops(-1.25, lens, [1.05, 1.02, 1.08, 1.03, 1.09, 1.04, 1.01, 1.06], seed=3)
    p += ds_tufts(-1.25, -0.45, 3) + ds_tufts(0.45, 1.25, 4)
    p.append(('ext', DS, [(0.18, 0.0), (0.27, 0.0), (0.07, 0.54), (0.01, 0.52)], 0.48, 0.96, 4))   # the blocking slab, leant on the outer face
    return p

# ================================================================ pole fence (request fence_pole_span_a)
# The cattle pen's rustic fence: crooked unsawn poles in three rails, lashed with withies to round driven
# posts, grey and weathered. The fence rail's run frame: outer face y = 0, rails in front (y -0.075..0), posts
# behind them (centre y -0.14), depth 0.22. Spans carry a half post at each end (a neighbour makes the other
# half) and one post in the middle, as the pen in the reference has a post every 1.25. Every part is laid
# out in (s, d): s along the run line, d across it (d = y on a straight span); fp_map bends that frame round
# an arc for the curve, so one set of parts makes both.
POLE = 'stone.105'
MATS[POLE] = 'props/weathered_wood'   # props' old timber gone grey (signpost_old_a), reused
WITHY = 'wood.101'                    # the hurdle's wattle: a hazel withy tie
FP_D, FP_PY, FP_PR, FP_TOP = 0.22, -0.14, 0.065, 1.14
FP_RAILS = (0.34, 0.66, 0.98)
FP_TURN = 22.5
FP_R = 2.5 / math.radians(FP_TURN)    # 6.37: sixteen curves close a ring 12.7 across

def fp_map(sign):
    """(s, d) -> (x, y). 0: straight. +1: the run line an arc of 2.5 bulging to +Y (a convex turn), -1 bowing
    in; the ends at the chord ends on y = 0, the end lines radial."""
    if not sign: return lambda s, d: (s, d)
    R = FP_R; sag = R * (1 - math.cos(1.25 / R))
    if sign > 0:
        cy = -R + sag
        return lambda s, d: ((R + d) * math.sin(s / R), cy + (R + d) * math.cos(s / R))
    cy = R - sag
    return lambda s, d: ((R - d) * math.sin(s / R), cy - (R - d) * math.cos(s / R))

def fp_hash(*k):
    """A steady pseudo-random number in -1..1 from integers, so the crooks are the same every build."""
    v = 0
    for i in k: v = (v * 73 + i * 151 + 17) % 1009
    return (v / 504.0) - 1.0

def fp_post(f, s, top, r=FP_PR, half=0, mat=POLE, d=FP_PY):
    """A round driven post at s, its head rounded off. half +1: only the half toward +s (a span's left end),
    -1 the half toward -s; the flat side lies on the span's end line, so two neighbours make one post."""
    angs = [-90, -45, 0, 45, 90] if half > 0 else [90, 135, 180, 225, 270] if half < 0 else [22.5 + 45 * i for i in range(8)]
    def poly(rr): return [f(s + rr * math.cos(math.radians(a)), d + rr * math.sin(math.radians(a))) for a in angs]
    return [('pxy', mat, poly(r), 0.0, top - 0.04), ('pxy', mat, poly(r * 0.72), top - 0.045, top)]

def fp_tie(f, s, z, half=0, d=FP_PY, r=FP_PR):
    """A withy tie binding a rail to a post: a band round both, 0.05 tall."""
    s0 = s - r - 0.012 if half <= 0 else s
    s1 = s + r + 0.012 if half >= 0 else s
    q = [f(s0, d - r - 0.012), f(s1, d - r - 0.012), f(s1, 0.012), f(s0, 0.012)]
    return ('pxy', WITHY, q, z - 0.025, z + 0.025)

def fp_pole(f, pts, th=0.085, w=0.075, d=-0.0375, mat=POLE):
    """A crooked pole through pts [(s, z centre, d nudge), ...]: one slab per stretch, w wide and th thick."""
    out = []
    for (s0, z0, n0), (s1, z1, n1) in zip(pts, pts[1:]):
        a, b = d + n0, d + n1
        q = [(s0, a - w / 2, z0 + th / 2), (s1, b - w / 2, z1 + th / 2), (s1, b + w / 2, z1 + th / 2), (s0, a + w / 2, z0 + th / 2)]
        out.append(('slab', mat, [f(s, dd) + (z,) for s, dd, z in q], th))
    return out

def fp_rail(f, s0, s1, zc, seed, bow=0.035, sub=1, sag=0.0):
    """A rail from s0 to s1 at zc: three crooked stretches (the knots off line by up to `bow` in height and a
    third of that in plan), true at its ends so neighbours meet; sub splits each stretch (for the curve's
    bend); sag drops the middle."""
    L = s1 - s0
    ks = [s0, s0 + L * (0.33 + 0.06 * fp_hash(seed, 1)), s0 + L * (0.67 + 0.06 * fp_hash(seed, 2)), s1]
    zs = [zc, zc + bow * fp_hash(seed, 3) - sag * 0.8, zc + bow * fp_hash(seed, 4) - sag, zc]
    ns = [0.0, 0.010 * fp_hash(seed, 5), 0.010 * fp_hash(seed, 6), 0.0]
    pts = [(ks[0], zs[0], ns[0])]
    for i in range(3):
        for j in range(1, sub + 1):
            t = j / sub
            pts.append((ks[i] + (ks[i + 1] - ks[i]) * t, zs[i] + (zs[i + 1] - zs[i]) * t, ns[i] + (ns[i + 1] - ns[i]) * t))
    th = 0.08 + 0.012 * fp_hash(seed, 7)
    return fp_pole(f, pts, th=th)

def fp_span(sign=0, seed=0, mid_top=1.19, sags=(0, 0, 0), skip_ties=()):
    f = fp_map(sign); sub = 2 if sign else 1
    p = fp_post(f, -1.25, FP_TOP, half=1) + fp_post(f, 1.25, FP_TOP, half=-1)
    ms = 0.03 * fp_hash(seed, 9)
    p += fp_post(f, ms, mid_top, r=FP_PR + 0.008)
    for k, zc in enumerate(FP_RAILS):
        p += fp_rail(f, -1.25, 1.25, zc, seed * 10 + k, sub=sub, sag=sags[k])
        for s, h in ((-1.25, 1), (ms, 0), (1.25, -1)):
            if (k, h) not in skip_ties: p.append(fp_tie(f, s, zc, h, r=FP_PR + (0.008 if h == 0 else 0)))
    return p

def fp_gate():
    """Replaces a span: two stout posts inside the span ends, a leaf of the same poles hung on withy rings
    between them, shut: two stiles, four rails, a brace rising from the hinge foot."""
    f = fp_map(0)
    p = fp_post(f, -1.16, 1.30, r=0.09) + fp_post(f, 1.16, 1.27, r=0.09)
    p += [fp_tie(f, -1.16, z, 0, r=0.09) for z in (0.30, 0.98)] + [fp_tie(f, 1.16, 0.70, 0, r=0.09)]
    for s, top in ((-0.99, 1.12), (0.99, 1.10)):                     # stiles, just in front of the posts' faces
        p.append(('pxy', POLE, [(s - 0.045, -0.12), (s + 0.045, -0.12), (s + 0.045, -0.075), (s - 0.045, -0.075)], 0.12, top))
    for k, zc in enumerate((0.20, 0.48, 0.76, 1.04)):
        p += fp_rail(f, -1.03, 1.03, zc, 50 + k, bow=0.02)
    p.append(('beam', POLE, (-0.90, 0.24), (0.88, 0.98), 0.075, (-0.12, -0.075)))   # the brace, behind the rails
    return p

# ================================================================ round paddock fence (request fence_rail_round_a)
# The ox pen's post-and-rail fence: rough split posts (an irregular five-sided section, as a log split in quarters
# leaves them) every 2.5 with two split rails run through mortises in them, grey weathered timber. Its own line in
# the fence's run frame (outer face y = 0, body behind): posts and rails on one centre line at d = FR_PY. Spans carry
# a half post at each end, cut on the end line, so neighbours make one post. Curves bend the same parts round an arc
# 2.5 long (fr_map): 15 and 7.5 degrees, as asked, and a tight 36 so ten close a pen 8 across.
FR_D, FR_PY, FR_TOP = 0.20, -0.10, 1.20   # depth: the post's 0.205 across its line
FR_RAILS = (0.48, 0.92)
FR_POST = [(-0.095, -0.070), (0.065, -0.095), (0.110, 0.012), (0.040, 0.090), (-0.090, 0.070)]   # (s, d) offsets: a split quarter

def fr_map(turn, sign):
    """As fp_map for an arc 2.5 long that turns `turn` degrees: (s, d) -> (x, y), the chord ends on y = 0."""
    if not sign: return lambda s, d: (s, d)
    R = 2.5 / math.radians(turn); sag = R * (1 - math.cos(1.25 / R))
    if sign > 0:
        cy = -R + sag
        return lambda s, d: ((R + d) * math.sin(s / R), cy + (R + d) * math.cos(s / R))
    cy = R - sag
    return lambda s, d: ((R - d) * math.sin(s / R), cy - (R - d) * math.cos(s / R))

def fr_clip(poly, keep):
    """Clip a convex (s, d) polygon to s >= 0 (keep +1) or s <= 0 (keep -1)."""
    out = []
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        ia, ib = keep * a[0] >= 0, keep * b[0] >= 0
        if ia: out.append(a)
        if ia != ib:
            t = a[0] / (a[0] - b[0]); out.append((0.0, a[1] + (b[1] - a[1]) * t))
    return out

def fr_post(f, s, top, half=0, k=1.0, seed=0):
    """A split post at s: the five-sided section (k scales it), a rough top cut a little down to one side.
    half +1/-1: only the half toward +s/-s, cut on the end line (a joint post is always the same, so halves meet)."""
    sec = [(u * k + (0.008 * fp_hash(seed, i) if not half else 0.0), v * k) for i, (u, v) in enumerate(FR_POST)]
    if half: sec = fr_clip(sec, half)
    pl = lambda q, sc: [f(s + u * sc, FR_PY + v * sc) for u, v in q]
    return [('pxy', POLE, pl(sec, 1.0), 0.0, top - 0.05), ('pxy', POLE, pl(sec, 0.78), top - 0.055, top)]

def fr_rails(f, s0, s1, seed, sub=1, sags=(0.0, 0.0), zs=FR_RAILS):
    """Split rails from s0 to s1, through the posts: crooked a little, true at the ends."""
    out = []
    for k, zc in enumerate(zs):
        sd = seed * 10 + k; L = s1 - s0; sg = sags[k] if k < len(sags) else 0.0
        ks = [s0, s0 + L * (0.35 + 0.05 * fp_hash(sd, 1)), s0 + L * (0.68 + 0.05 * fp_hash(sd, 2)), s1]
        zz = [zc, zc + 0.025 * fp_hash(sd, 3) - sg * 0.8, zc + 0.025 * fp_hash(sd, 4) - sg, zc]
        ns = [0.0, 0.010 * fp_hash(sd, 5), 0.010 * fp_hash(sd, 6), 0.0]
        pts = [(ks[0], zz[0], ns[0])]
        for i in range(3):
            for j in range(1, sub + 1):
                t = j / sub
                pts.append((ks[i] + (ks[i + 1] - ks[i]) * t, zz[i] + (zz[i + 1] - zz[i]) * t, ns[i] + (ns[i + 1] - ns[i]) * t))
        out += fp_pole(f, pts, th=0.11 + 0.01 * fp_hash(sd, 7), w=0.07, d=FR_PY)
    return out

def fr_span(turn=0.0, sign=0, seed=0, sags=(0.0, 0.0)):
    f = fr_map(turn, sign); sub = 3 if sign else 1
    return fr_post(f, -1.25, FR_TOP, half=1) + fr_post(f, 1.25, FR_TOP, half=-1) + fr_rails(f, -1.25, 1.25, seed, sub, sags)

def fr_gate():
    """Replaces a straight span: two stout split posts inside the span ends, a leaf of split timber hung on iron straps
    between them, shut: two stiles, three rails and a brace rising from the hinge foot; the span's half posts at the ends."""
    f = fr_map(0, 0)
    p = fr_post(f, -1.25, FR_TOP, half=1) + fr_post(f, 1.25, FR_TOP, half=-1)
    p += fr_rails(f, -1.25, -1.10, 61) + fr_rails(f, 1.10, 1.25, 62)                  # the rail stubs into the joint posts
    p += fr_post(f, -1.10, 1.32, k=1.0, seed=71) + fr_post(f, 1.10, 1.28, k=1.0, seed=72)
    for s, top in ((-0.96, 1.10), (0.96, 1.08)):                                     # stiles
        p.append(('pxy', POLE, [(s - 0.045, FR_PY - 0.035), (s + 0.045, FR_PY - 0.035), (s + 0.045, FR_PY + 0.035), (s - 0.045, FR_PY + 0.035)], 0.14, top))
    p += fr_rails(f, -1.00, 1.00, 63, zs=(0.30, 0.66, 1.02))
    p.append(('beam', POLE, (-0.88, 0.32), (0.86, 1.00), 0.08, (FR_PY - 0.075, FR_PY - 0.035)))   # brace, on the leaf's outer face
    for z in (0.36, 0.96):                                                           # strap hinges round the hinge post
        p.append(('steel', (-1.18, FR_PY - 0.105, z), (-0.80, FR_PY - 0.085, z + 0.05), 'x'))
    return p

exec(open(os.path.join(HERE, 'garden.py')).read())   # the hurdle line's garden pieces (garden.py)

def build():
    P = []
    # ------------------------------------------------------------ town wall, ruined (requests townwall_span_ruin_a, _end_, _tower_)
    for v in 'abc': P.append(piece(f'townwall_span_ruin_{v}', tw_span_ruin(v)))
    P.append(piece('townwall_end_ruin_a', tw_end_ruin()))
    P.append(piece('townwall_tower_ruin_a', tw_tower_ruin()))
    P.append(piece('gate_townwall_water_a', tw_water_gate('t1')))
    P.append(piece('townwall_moat_edge_a', moat_edge()))
    P.append(piece('townwall_moat_edge_short_a', moat_edge(1.25)))
    P.append(piece('townwall_moat_edge_corner_a', [(BASE, (-0.44, -0.44, -0.60), (0.04, 0.04, -0.02), None), (DRESS, (-0.48, -0.48, -0.04), (0.10, 0.10, 0.04), None)]))
    P.append(piece('gate_townwall_drawbridge_a', drawbridge()))
    P.append(piece('gate_townwall_drawbridge_up_a', drawbridge(True)))
    # ------------------------------------------------------------ lane arch (request gate_arch_lane_a)
    P.append(piece('gate_arch_lane_a', lane_arch(5.0, 1.80, 1.40, 0.45, 4.30, 9)))
    P.append(piece('gate_arch_lane_piers_a', lane_arch(5.0, 1.80, 1.40, 0.45, 4.30, 9, piers=True)))
    P.append(piece('gate_arch_lane_narrow_a', lane_arch(2.5, 0.90, 1.90, 0.35, 3.55, 7)))
    # ------------------------------------------------------------ city gatehouse (request gate_city_a)
    P.append(piece('gate_city_a', city_gate()))
    # ------------------------------------------------------------ fence
    P.append(piece('fence_span_a', fence_span(2.5, FENCE_TOPS_A)))
    P.append(piece('fence_span_b', fence_span(2.5, FENCE_TOPS_B, missing=(4,), flat=(8,))))   # a pale lost, one snapped
    P.append(piece('fence_span_c', fence_span(2.5, FENCE_TOPS_C)))
    P.append(piece('fence_span_short_a', fence_span(1.25, [1.01, 1.00, 1.02, 1.00, 1.03, 1.01], centre_post=False)))
    # A stouter post for a span joint: stands 1.30, sits behind the rails (1 cm clear of the
    # half-posts' faces), a cap and a turned knob on top.
    P.append(piece('fence_post_a', fence_post(-0.10, 0.10, -0.24, -0.075, 1.25)))
    # End post: centred on the run's end, 1 cm proud of the pales, so the rail ends bury in it.
    P.append(piece('fence_end_a', fence_post(-0.09, 0.09, -0.23, 0.01, 1.18)))
    # Corner post: covers the square where two runs meet ((-0.20..0)^2), 2 cm proud of both outer
    # faces. The same post closes an outside or an inside turn (metadata: turns, legs per turn).
    P.append(piece('fence_corner_a', fence_post(-0.22, 0.02, -0.22, 0.02, 1.20)))
    # Gate: two heavy gate posts inside the span's ends, two leaves of pales rising to the middle.
    g = fence_post(-1.25, -1.07, -0.23, 0.01, 1.24) + fence_post(1.07, 1.25, -0.23, 0.01, 1.24)
    g += gate_leaf(-1.05, -0.01, [0.94, 0.97, 1.00, 1.03, 1.05], hinge_left=True)
    g += gate_leaf(0.01, 1.05, [1.05, 1.03, 1.00, 0.97, 0.94], hinge_left=False)
    g.append(('steel', (-0.06, -0.005, 0.60), (0.06, 0.008, 0.66), 'x'))      # latch
    P.append(piece('gate_fence_a', g))
    w = fence_post(-0.625, -0.47, -0.23, 0.01, 1.22) + fence_post(0.47, 0.625, -0.23, 0.01, 1.22)
    w += gate_leaf(-0.45, 0.45, [0.98, 1.00, 1.02, 1.00], hinge_left=True)
    w.append(('steel', (0.36, -0.005, 0.60), (0.44, 0.008, 0.66), 'x'))
    P.append(piece('gate_fence_wicket_a', w))
    # ------------------------------------------------------------ wattle hurdles (request hurdle_span_a)
    P.append(piece('hurdle_span_a', hurdle(-1.22, 1.22)))
    P.append(piece('hurdle_span_b', hurdle(-1.22, 1.22, top=0.96, tilt=0.05, sails=9, hole=-0.12)))   # older, a little out of level
    P.append(piece('hurdle_post_a', hurdle_post()))
    P.append(piece('hurdle_gate_a', hurdle_gate_parts()))   # two stakes, a gate hurdle hung between them on withy rings, shut
    # the corner stake and the ox pen (request hurdle_pen_a)
    P.append(piece('hurdle_corner_a', hurdle_corner()))
    P.append(hurdle_pen())
    # ------------------------------------------------------------ iron railings (request fence_iron_span_a)
    P.append(piece('fence_iron_span_a', iron_span()))
    P.append(piece('fence_iron_post_a', iron_post(0.0, IY)))
    P.append(piece('fence_iron_corner_a', iron_post(-IK / 2, -IK / 2, block=0.32)))
    P.append(piece('gate_iron_a', iron_gate()))

    # ------------------------------------------------------------ bollards and chain (request fence_bollard_chain_a)
    P.append(piece('fence_bollard_chain_a', bc_span(2.5)))
    P.append(piece('fence_bollard_chain_short_a', bc_span(1.25, 0.15)))
    P.append(piece('fence_bollard_chain_end_a', bollard(0.0, -BC)))                  # beyond the run end: the last rope buries in it
    P.append(piece('fence_bollard_chain_corner_a', bollard(-BC, -BC, BC + 0.03)))    # over the corner square, 3 cm proud of both outer faces

    # ------------------------------------------------------------ rail fence (field fence)
    # Rough posts and two rails nailed across their outer faces: what bounds a field or a paddock.
    # Depth 0.24: posts y -0.22..-0.04, rails -0.09..0 (in front of the posts, as nailed).
    def rail(x0, x1, zc):   # a rail of hexagonal section along X
        return ('ext', 'wood', [(-0.09, zc), (-0.07, zc - 0.05), (-0.02, zc - 0.05), (0.0, zc), (-0.02, zc + 0.05), (-0.07, zc + 0.05)], x0, x1, 1)
    def rpost(x0, x1, y0, y1, top, slant=0.04):   # a post with its top cut on a slant (sheds rain, catches light)
        return ('pxz', 'wood', [(x0, 0.0), (x1, 0.0), (x1, top - slant), (x0, top)], y0, y1, 3)
    def rail_span(L, rails):
        h = L / 2
        return [rpost(-h, -h + 0.08, -0.22, -0.04, 1.05, 0.0), rpost(h - 0.08, h, -0.22, -0.04, 1.05, 0.0)] + rails
    P.append(piece('fence_rail_span_a', rail_span(2.5, [rail(-1.25, 1.25, 0.48), rail(-1.25, 1.25, 0.88)])))
    # b: the lower rail has sagged to the middle
    P.append(piece('fence_rail_span_b', rail_span(2.5, [rail(-1.25, 1.25, 0.88),
        ('beam', 'wood', (-1.25, 0.48), (0.0, 0.40), 0.10, (-0.09, 0.0)), ('beam', 'wood', (0.0, 0.40), (1.25, 0.48), 0.10, (-0.09, 0.0))])))
    # c: the top rail has broken: one half still nailed, the other fallen against the post
    P.append(piece('fence_rail_span_c', rail_span(2.5, [rail(-1.25, 1.25, 0.48), rail(-1.25, 0.05, 0.88),
        ('beam', 'wood', (0.20, 0.06), (1.17, 0.70), 0.10, (-0.09, 0.0))])))
    P.append(piece('fence_rail_span_short_a', rail_span(1.25, [rail(-0.625, 0.625, 0.48), rail(-0.625, 0.625, 0.88)])))
    P.append(piece('fence_rail_post_a', [rpost(-0.10, 0.10, -0.24, -0.03, 1.18)]))
    P.append(piece('fence_rail_end_a', [rpost(-0.10, 0.10, -0.24, 0.02, 1.15)]))     # 2 cm proud of the rails: their ends bury in it
    P.append(piece('fence_rail_corner_a', [rpost(-0.24, 0.02, -0.24, 0.02, 1.15, 0.05)]))
    # Gate: a five-bar field gate between two stout posts, its brace rising from the hinge foot.
    fg = [rpost(-1.25, -1.07, -0.24, 0.02, 1.25), rpost(1.07, 1.25, -0.24, 0.02, 1.25),
          ('wood', (-1.05, -0.10, 0.10), (-0.97, -0.02, 1.12), 'z'), ('wood', (0.97, -0.10, 0.10), (1.05, -0.02, 1.12), 'z')]
    for zb in (0.16, 0.38, 0.60, 0.82, 1.04):
        fg.append(('wood', (-0.97, -0.09, zb), (0.97, -0.03, zb + 0.07), 'x'))
    fg += [('beam', 'wood', (-0.93, 0.20), (0.35, 1.04), 0.08, (-0.03, 0.0)),
           ('steel', (-1.07, -0.012, 0.18), (-0.90, 0.002, 0.23), 'x'), ('steel', (-1.07, -0.012, 0.98), (-0.90, 0.002, 1.03), 'x'),
           ('steel', (0.92, -0.012, 0.86), (1.09, 0.002, 0.92), 'x')]
    P.append(piece('gate_fence_rail_a', fg))

    # ------------------------------------------------------------ pole fence (request fence_pole_span_a)
    P.append(piece('fence_pole_span_a', fp_span(0, 1)))
    P.append(piece('fence_pole_span_b', fp_span(0, 2, mid_top=1.24, sags=(0.05, 0.0, 0.03), skip_ties=((2, 0), (0, -1)))))   # older: sagging, ties gone
    P.append(piece('fence_pole_curve_a', fp_span(1, 3)))
    P.append(piece('fence_pole_curve_b', fp_span(-1, 4)))
    P.append(piece('fence_pole_post_a', fp_post(fp_map(0), 0.0, 1.30, r=0.085) + [fp_tie(fp_map(0), 0.0, z, 0, r=0.085) for z in FP_RAILS]))
    P.append(piece('fence_pole_end_a', fp_post(fp_map(0), 0.0, 1.26, r=0.085) + [fp_tie(fp_map(0), 0.0, z, 0, r=0.085) for z in FP_RAILS]))
    P.append(piece('gate_fence_pole_a', fp_gate()))

    # ------------------------------------------------------------ round paddock fence (request fence_rail_round_a)
    P.append(piece('fence_rail_round_a', fr_span(seed=1)))
    P.append(piece('fence_rail_round_b', fr_span(seed=2, sags=(0.04, 0.02))))
    P.append(piece('fence_rail_round_curve_a', fr_span(15.0, 1, 3)))
    P.append(piece('fence_rail_round_curve_b', fr_span(7.5, 1, 4)))
    P.append(piece('fence_rail_round_curve_c', fr_span(36.0, 1, 5)))
    P.append(piece('gate_fence_rail_round_a', fr_gate()))
    P.append(piece('fence_rail_round_end_a', fr_post(fr_map(0, 0), 0.0, 1.24, k=1.0, seed=81)))

    # ------------------------------------------------------------ low stone wall
    LENS = [0.42, 0.36, 0.30, 0.44, 0.38, 0.32, 0.28]
    P.append(piece('lowwall_span_a', lowwall_span(2.5, LENS, [1.00, 1.02, 0.99, 1.01, 1.03, 1.00, 1.01])))
    # b: one coping stone gone (the rubble top shows), moss on two stones and at the foot
    P.append(piece('lowwall_span_b', lowwall_span(2.5, [0.30, 0.40, 0.34, 0.46, 0.30, 0.36, 0.34], [1.01, 0.99, 1.02, 1.00, 1.01, 1.02, 1.00], skip=(4,), extra=[
        ('pine', (-0.95, -0.36, 0.98), (-0.62, -0.10, 1.03), None),
        ('pine', (0.70, -0.38, 0.99), (0.98, -0.08, 1.04), None),
        ('pine', (-1.10, 0.02, 0.0), (-0.40, 0.10, 0.10), None),
        ('pine', (0.30, -0.56, 0.0), (0.95, -0.47, 0.08), None)])))
    # c: through-stones: long bonding stones that stick out of both faces, and a raised coping stone
    P.append(piece('lowwall_span_c', lowwall_span(2.5, [0.36, 0.44, 0.28, 0.40, 0.36, 0.30, 0.36], [1.00, 1.03, 1.00, 1.06, 1.01, 0.99, 1.02], extra=[
        ('stone.001', (-0.80, -0.51, 0.46), (-0.48, 0.06, 0.58), None),
        ('stone.001', (0.42, -0.51, 0.34), (0.70, 0.06, 0.46), None)])))
    P.append(piece('lowwall_span_short_a', lowwall_span(1.25, [0.40, 0.30, 0.35, 0.20], [1.01, 0.99, 1.02, 1.00])))
    # Pier for a span joint: dressed stone, 0.60 square, standing 1.20 with an oversailing cap.
    P.append(piece('lowwall_post_a', pier(-0.30, 0.30, -0.53, 0.08, 1.20)))
    # End: a squared quoin end a little taller than the coping, centred on the run's end.
    P.append(piece('lowwall_end_a', pier(-0.28, 0.28, -0.51, 0.06, 0.98)))
    # Corner: a square stone block over the meeting square, with a flat corner stone on top.
    cn = [('stone', (-0.48, -0.48, 0.0), (0.03, 0.03, 0.16), None),
          ('stone', (-0.45, -0.45, 0.14), (0.0, 0.0, 0.86), None),
          ('stone.001', (-0.52, -0.52, 0.84), (0.07, 0.07, 1.05), None)]
    P.append(piece('lowwall_corner_a', cn))
    # joint (request lowwall_joint_a, the low wall's match for townwall_joint_a): where two spans meet
    # at an angle, a dressed pier on the bisector, wider than the post and proud of both faces by more
    # than a turned span's face swings out at its edge (hw * sin(turn / 2)), so it hides the V gap on
    # the convex face and the crossed span ends on the concave one. Footing course carried round it,
    # a broad oversailing cap and a saddleback capstone laid across the wall (ridge along y), so it
    # reads as a joint stone and not a post. _a: turns up to 15 degrees (0.70 wide), _b: up to 30 (0.90).
    def lw_joint(hw, pr):
        y0, y1 = -LD - pr, pr
        cy = (y0 + y1) / 2
        return [('stone', (-hw - 0.03, y0 - 0.03, 0.0), (hw + 0.03, y1 + 0.03, 0.16), None),          # footing
                ('stone.001', (-hw, y0, 0.14), (hw, y1, 0.98), None),                                  # pier
                ('stone.001', (-hw - 0.05, y0 - 0.05, 0.98), (hw + 0.05, y1 + 0.05, 1.08), None),      # cap, oversailing
                ('pxz', 'stone.001', [(-hw + 0.01, 1.08), (hw - 0.01, 1.08), (hw - 0.01, 1.13), (0.0, 1.24), (-hw + 0.01, 1.13)],
                 y0 - 0.02, y1 + 0.02, 3)]                                                            # capstone, ridge across the wall
    P.append(piece('lowwall_joint_a', lw_joint(0.35, 0.09)))
    P.append(piece('lowwall_joint_b', lw_joint(0.45, 0.15)))
    # Gate: two tall piers with ball finials inside the span's ends and a pair of boarded leaves.
    lg = pier(-1.25, -0.75, -0.53, 0.08, 1.25, ball=True) + pier(0.75, 1.25, -0.53, 0.08, 1.25, ball=True)
    for x0, x1 in ((-0.74, -0.01), (0.01, 0.74)):
        lg += [('wood.001', (x0, -0.26, 0.08), (x1, -0.20, 0.98), 'z'),
               ('wood', (x0 + 0.03, -0.20, 0.20), (x1 - 0.03, -0.16, 0.30), 'x'),
               ('wood', (x0 + 0.03, -0.20, 0.76), (x1 - 0.03, -0.16, 0.86), 'x'),
               ('wood', (x0 + 0.03, -0.30, 0.20), (x1 - 0.03, -0.26, 0.30), 'x'),     # ledges on the back too
               ('wood', (x0 + 0.03, -0.30, 0.76), (x1 - 0.03, -0.26, 0.86), 'x')]
    lg.append(('steel', (-0.08, -0.17, 0.52), (0.08, -0.15, 0.58), 'x'))
    P.append(piece('gate_lowwall_a', lg))

    # ------------------------------------------------------------ dry-stone field wall (request drystone_wall_span_a)
    P.append(piece('drystone_wall_span_a', ds_span(2.5, DS_LENS_A, DS_TOPS_A, seed=0, lichen=((-0.70, 0.66, False), (0.55, 0.30, False), (0.20, 0.72, True)))))
    # b: a top stone gone, moss on two stones, a cleared field boulder at the foot
    P.append(piece('drystone_wall_span_b', ds_span(2.5, [0.34, 0.28, 0.38, 0.30, 0.36, 0.26, 0.32, 0.26], [1.06, 1.02, 1.09, 1.00, 1.05, 1.08, 1.03, 1.06], skip=(3,), seed=1,
        lichen=((0.85, 0.70, False), (-0.40, 0.36, True)), extra=[
            moss(-0.86, -0.33, 1.06, 0.26, 0.30), moss(0.62, -0.33, 1.05, 0.24, 0.30)] + rstone(0.62, 0.30, 0.0, 0.46, 0.38, 0.30, turn=0.3))))
    # c: through-stones standing out of both faces, one big top stone
    P.append(piece('drystone_wall_span_c', ds_span(2.5, [0.32, 0.26, 0.36, 0.30, 0.38, 0.34, 0.28, 0.26], [1.03, 1.07, 1.02, 1.06, 1.13, 1.04, 1.08, 1.02], seed=2,
        lichen=((-0.20, 0.68, False), (0.90, 0.28, True)), extra=[
            (DS, (-0.86, -DS_D - 0.08, 0.40), (-0.56, 0.08, 0.50), None), (DS, (0.40, -DS_D - 0.08, 0.62), (0.68, 0.08, 0.71), None)])))
    P.append(piece('drystone_wall_span_short_a', ds_span(1.25, [0.30, 0.36, 0.28, 0.31], [1.05, 1.09, 1.02, 1.07], seed=3, lichen=((0.20, 0.64, False),))))
    # end: a squared-off end of big stones, a hair proud of the span it closes, the top two stones heavier
    end = [(DS, (-0.30, -DS_D - 0.02, 0.0), (0.30, 0.02, 0.92), None)]
    end += rstone(-0.13, -DS_D / 2, 0.90, 0.30, 0.56, 0.24, 0.05) + rstone(0.15, -DS_D / 2 + 0.02, 0.90, 0.28, 0.52, 0.20, -0.06)
    end += tuft(-0.20, 0.06, 0.0, 0.18) + tuft(0.18, -DS_D - 0.06, 0.0, 0.15) + tuft(0.34, -0.30, 0.0, 0.16) + [lichen_face(-0.10, 0.70, y_out=0.0)]
    P.append(piece('drystone_wall_end_a', end))
    # corner: the meeting square, a hair proud of both runs, big stones on top
    cn = [(DS, (-DS_D - 0.02, -DS_D - 0.02, 0.0), (0.02, 0.02, 0.90), None)]
    cn += rstone(-0.33, -0.33, 0.88, 0.58, 0.54, 0.24, 0.3) + tuft(0.06, 0.05, 0.0, 0.16) + tuft(-0.70, -0.72, 0.0, 0.14)
    P.append(piece('drystone_wall_corner_a', cn))
    P.append(piece('drystone_wall_curve_a', ds_curve(1)))
    P.append(piece('drystone_wall_curve_b', ds_curve(-1)))
    # gentle curves (request drystone_wall_curve_gentle_a): 7.5 and 5 degrees, for the round churchyard wall
    P.append(piece('drystone_wall_curve_gentle_a', ds_curve(1, 4, 7.5)))
    P.append(piece('drystone_wall_curve_gentle_b', ds_curve(-1, 4, 7.5)))
    P.append(piece('drystone_wall_curve_gentle_c', ds_curve(1, 3, 5.0)))
    P.append(piece('drystone_wall_curve_gentle_d', ds_curve(-1, 3, 5.0)))
    # tumbled: half height, the top gone to a ragged line, its stones spilled on both sides
    tm = ds_ragged(-1.25, 1.25, [(-1.25, -0.85, 0.74), (-0.85, -0.35, 0.56), (-0.35, 0.30, 0.44), (0.30, 0.80, 0.58), (0.80, 1.25, 0.70)], seed=4)
    tm += spill(-0.10, 0.38, 6, 0.70, 0.22, 1) + spill(0.30, -DS_D - 0.36, 5, 0.70, 0.20, 2)
    tm += rstone(-0.05, -0.33, 0.44, 0.34, 0.42, 0.16, 0.4) + rstone(0.55, -0.30, 0.58, 0.30, 0.40, 0.15, -0.3)
    tm += ds_tufts(-1.25, 1.25, 5) + [moss(-0.62, -0.33, 0.57, 0.30, 0.30)]
    P.append(piece('drystone_wall_tumbled_a', tm))
    # gap: two ends standing, stepped down into the gap, fallen stones between
    gp = ds_ragged(-1.25, 1.25, [(-1.25, -0.95, DS_BODY), (-0.95, -0.72, 0.62)], seed=5) + ds_ragged(-1.25, 1.25, [(0.70, 0.98, 0.54), (0.98, 1.25, DS_BODY)], seed=6)
    gp += spill(0.0, -0.33, 7, 0.55, 0.55, 3) + spill(-0.45, 0.30, 2, 0.20, 0.10, 4) + spill(0.30, -DS_D - 0.25, 2, 0.20, 0.10, 5)
    gp += ds_tufts(-1.25, -0.70, 6) + ds_tufts(0.70, 1.25, 7) + tuft(-0.25, -0.05, 0.0, 0.18) + tuft(0.38, -0.55, 0.0, 0.16)
    P.append(piece('drystone_wall_gap_a', gp))
    # collapsed: a low rubble line in the grass where a wall was, grown over
    cl = [(DS, (-1.25, -DS_D - 0.06, 0.0), (1.25, 0.06, 0.12), None), (DS, (-1.25, -DS_D + 0.06, 0.11), (1.25, -0.06, 0.20), None)]
    xs = [-1.08, -0.78, -0.50, -0.20, 0.08, 0.36, 0.66, 0.95]
    for i, x in enumerate(xs):
        k = (i * 5) % 7
        cl += rstone(x, -DS_D / 2 + 0.05 * ((k % 3) - 1), 0.18, 0.26 + 0.03 * (k % 3), 0.24 + 0.03 * (k % 2), 0.12 + 0.03 * (k % 3), turn=0.5 * k)
    cl += spill(0.1, 0.20, 3, 0.9, 0.10, 6) + spill(-0.2, -DS_D - 0.20, 3, 0.9, 0.10, 7)
    cl += ds_tufts(-1.25, 1.25, 8, step=0.22) + tuft(-0.64, -0.30, 0.20, 0.16) + tuft(0.22, -0.36, 0.20, 0.14) + tuft(0.80, -0.28, 0.20, 0.17)
    P.append(piece('drystone_wall_collapsed_a', cl))
    P.append(piece('drystone_wall_stile_a', ds_stile()))
    P.append(piece('drystone_wall_creep_a', ds_creep()))
    # ------------------------------------------------------------ churchyard gate (request gate_drystone_piers_a)
    # Two square rubble piers inside the span's ends, taller than the wall, flat granite cap stones;
    # the wall's last stretch (x 1.20-1.25) and its top stones run into each pier's outer side, so the run
    # ties in. _a: open, no leaf (the churchyard way); _b: a five-bar timber field gate hung on the left pier, shut.
    P.append(piece('gate_drystone_piers_a', ds_gate_piers()))
    P.append(piece('gate_drystone_piers_b', ds_gate_piers() + ds_field_gate()))

    # ------------------------------------------------------------ hedge
    P.append(piece('hedge_span_a', hedge_span(2.5,
        front=[(-0.80, 0.70, 0.55, 0.40, 0.07), (0.35, 0.95, 0.60, 0.36, 0.06), (0.95, 0.45, 0.45, 0.34, 0.06)],
        top=[(-0.40, -0.40, 0.70, 0.50), (0.75, -0.30, 0.55, 0.45)],
        back=[(-0.20, 0.80, 0.60, 0.40, 0.06)])))
    P.append(piece('hedge_span_b', hedge_span(2.5,
        front=[(-0.95, 0.40, 0.50, 0.34, 0.06), (-0.10, 0.75, 0.70, 0.44, 0.08), (0.80, 1.00, 0.50, 0.32, 0.05)],
        top=[(-0.75, -0.45, 0.60, 0.45), (0.20, -0.40, 0.80, 0.55)],
        back=[(0.70, 0.55, 0.55, 0.36, 0.06), (-0.80, 0.95, 0.45, 0.30, 0.05)])))
    P.append(piece('hedge_span_c', hedge_span(2.5,
        front=[(-0.40, 0.95, 0.55, 0.36, 0.06), (0.55, 0.55, 0.65, 0.40, 0.07)],
        top=[(-1.00, -0.35, 0.45, 0.40), (-0.05, -0.45, 0.60, 0.50), (0.90, -0.40, 0.50, 0.45)],
        back=[(-0.60, 0.45, 0.60, 0.36, 0.06), (0.40, 0.95, 0.50, 0.32, 0.05)])))
    P.append(piece('hedge_span_short_a', hedge_span(1.25,
        front=[(0.10, 0.80, 0.50, 0.36, 0.06)], top=[(-0.20, -0.40, 0.50, 0.45)], back=[(0.20, 0.60, 0.45, 0.32, 0.05)])))
    # Post: a clipped pillar at a joint with a ball on top (topiary), a little proud of both faces.
    hp = [('pxy', 'grass.101', chamfer(-0.50, -0.92, 0.50, 0.10, 0.14), 0.0, 1.55),
          ('pxy', 'grass.101', octo(0, -0.41, 0.28), 1.55, 1.62),
          ('pxy', 'grass.101', octo(0, -0.41, 0.42), 1.62, 1.96),
          ('pxy', 'grass.101', octo(0, -0.41, 0.28), 1.96, 2.06)]
    P.append(piece('hedge_post_a', hp))
    # End: the run's end clipped round in plan.
    P.append(piece('hedge_end_a', [('pxy', 'grass.101', chamfer(-0.44, -0.86, 0.44, 0.06, 0.16), 0.0, 1.08),
                                   ('pxy', 'grass.101', chamfer(-0.34, -0.76, 0.34, -0.04, 0.12), 1.06, 1.30)]))
    hc = hedge_block(-0.88, -0.88, 0.08, 0.08)
    P.append(piece('hedge_corner_a', hc))
    # joint (request hedge_joint_a, the hedge's match for townwall_joint_a and lowwall_joint_a): where two spans
    # meet at an angle, a clipped hedge block on the bisector, wider than the run and proud of both faces by more
    # than a turned span's face swings out at its end (hw * sin(turn)), so it hides the V gap on the convex face
    # and the crossed span ends on the concave one. A little taller than the run, with clumps on top, so it reads
    # as the hedge bulging at the turn and not as a post. _a: turns up to 15 degrees, _b: up to 30.
    def hedge_joint(hw, pr, k):
        top = 1.40
        return hedge_block(-hw, -HD - pr, hw, 0.04 + pr, top) + [lump_top(-hw * 0.35, -0.40 + 0.06 * k, hw * 0.9, 0.5, top - 0.06, top + 0.06),
                                                                 lump_top(hw * 0.4, -0.46, hw * 0.7, 0.42, top - 0.06, top + 0.04)]
    P.append(piece('hedge_joint_a', hedge_joint(0.48, 0.13, 1)))
    P.append(piece('hedge_joint_b', hedge_joint(0.62, 0.20, -1)))
    # Gate: a hedge arch (clear height 2.55, over the hero) on two clipped pillars, a wicket gate.
    ga = hedge_block(-1.25, -0.86, -0.70, 0.06, 2.70) + hedge_block(0.70, -0.86, 1.25, 0.06, 2.70)
    ga.append(('ext', 'grass.101', [(-0.78, 2.55), (-0.02, 2.55), (0.02, 2.75), (-0.08, 3.05), (-0.72, 3.05), (-0.82, 2.75)], -1.25, 1.25, 4))
    for x0, x1, hl in ((-0.68, -0.01, True), (0.01, 0.68, False)):
        ga += [('wood', (x0 + 0.02, -0.46, 0.22), (x1 - 0.02, -0.42, 0.32), 'x'), ('wood', (x0 + 0.02, -0.46, 0.78), (x1 - 0.02, -0.42, 0.88), 'x')]
        n = 4; pt = (x1 - x0) / n
        for k in range(n):
            xc = x0 + pt * (k + 0.5); top = 0.98 + (0.03 * k if hl else 0.03 * (n - 1 - k))
            ga.append(('pxz', 'wood', [(xc - 0.06, 0.10), (xc + 0.06, 0.10), (xc + 0.06, top - 0.06), (xc, top), (xc - 0.06, top - 0.06)], -0.42, -0.38, 3))
    P.append(piece('gate_hedge_a', ga))

    # ------------------------------------------------------------ town wall (finish t1)
    # One massing for every piece (see the treatments above): a dark chamfered plinth, calm faces, a
    # dressed string course and coping, merlons 0.75 on a 1.25 rhythm, detail only at the edges.
    F1 = STY['t1']['face']
    P.append(piece('townwall_span_a', tw_span('t1') + [putlog(-0.70, 2.30, 0.0), putlog(0.80, 2.30, 0.0), putlog(0.10, 2.30, -TD, -1)]))
    P.append(piece('townwall_span_b', tw_span('t1') + slit(0.0, 2.10, 3.10) + [putlog(-0.90, 2.30, -TD, -1), putlog(0.90, 2.30, -TD, -1)]))
    P.append(piece('townwall_span_c', tw_span('t1') + [(DRESS, (0.42, -0.30, 3.92), (0.62, 0.42, 4.04), 'y'), ('ink', (0.44, -0.004, 2.60), (0.60, 0.010, 3.92), None), putlog(0.0, 2.30, -TD, -1)]))
    P.append(piece('townwall_span_short_a', tw_span('t1', 1.25) + [putlog(0.0, 2.30, 0.0)]))
    # post: a buttress over a span joint, in the wall's stone, its weathering in dressed stone
    P.append(piece('townwall_post_a', [('ext', F1, [(-0.05, 0.0), (0.80, 0.0), (0.80, 0.86), (0.30, 3.70), (-0.05, 3.95)], -0.42, 0.42, 4),
                                       ('ext', BASE, [(-0.05, 0.0), (0.92, 0.0), (0.92, 0.75), (-0.05, 0.75)], -0.54, 0.54, 4),
                                       ('ext', DRESS, [(-0.05, 3.62), (0.36, 3.62), (0.36, 3.74), (-0.05, 3.96)], -0.46, 0.46, 4)]))
    # end: the run closed in the wall's stone, proud 0.15 of both faces, quoined, an end merlon
    te = [(BASE, (-0.57, -1.87, 0.0), (0.57, 0.27, 0.75), None), (F1, (-0.45, -1.75, 0.75), (0.45, 0.15, 4.97), None),
          (DRESS, (-0.50, -1.80, 4.97), (0.50, 0.20, 5.07), None), (F1, (-0.45, -0.45, 5.07), (0.45, 0.15, 5.85), None), (DRESS, (-0.49, -0.49, 5.85), (0.49, 0.19, 5.95), None)]
    for qx, sx in ((-0.45, 1), (0.45, -1)):
        for qy, sy in ((-1.75, 1), (0.15, -1)): te += quoins(qx, qy, sx, sy, 0.86, 4.97)
    P.append(piece('townwall_end_a', te))
    # joint (request townwall_joint_a): where two spans meet at a shallow angle, a pier set on the
    # bisector that hides the V gap and the overlap on both faces: a buttress pier on the outside to
    # the coping with a merlon on it, the walk and kerb carried across, a raking buttress on the town
    # side. _a covers turns up to 15 degrees either way (0.9 wide), _b up to 30 (1.4 wide).
    def tw_joint(hw):
        F = F1
        jt = [(BASE, (-hw - 0.12, -2.42, 0.0), (hw + 0.12, 0.82, 0.75), None),
              ('ext', BASE, [(-2.42, 0.75), (0.82, 0.75), (0.70, 0.86), (-2.30, 0.86)], -hw - 0.12, hw + 0.12, 4),
              (F, (-hw, -TD, 0.80), (hw, 0.70, 4.06), None),                                   # core and the outer pier
              (F, (-hw, -0.40, 4.06), (hw, 0.70, 5.00), None),                                 # pier up through the parapet
              (DRESS, (-hw - 0.05, -0.44, 4.02), (hw + 0.05, 0.80, 4.22), 'x'),                 # string course round the pier
              (DRESS, (-hw - 0.06, -0.46, 5.00), (hw + 0.06, 0.76, 5.10), 'x'),                 # coping
              (F, (-0.40, -0.40, 5.10), (0.40, 0.70, 5.85), None),                             # the pier's merlon
              (DRESS, (-0.44, -0.44, 5.85), (0.44, 0.74, 5.95), None),
              (F, (-hw, -TD, 4.06), (hw, -0.40, WALK), None),                                  # walk carried across
              (DRESS, (-hw, -1.64, 4.10), (hw, -1.46, 4.42), 'x'),                              # kerb
              ('ext', F, [(-1.55, 0.80), (-2.30, 0.80), (-2.30, 1.10), (-1.95, 3.30), (-1.55, 3.62)], -hw, hw, 4),   # town-side buttress
              ('ext', DRESS, [(-1.55, 3.50), (-1.97, 3.16), (-1.99, 3.28), (-1.55, 3.64)], -hw - 0.03, hw + 0.03, 4)]
        jt += quoins(-hw, 0.70, 1, -1, 0.86, 4.02) + quoins(hw, 0.70, -1, -1, 0.86, 4.02)
        return jt
    P.append(piece('townwall_joint_a', tw_joint(0.45)))
    P.append(piece('townwall_joint_b', tw_joint(0.70)))
    P.append(piece('townwall_corner_out_a', tw_corner('t1')))
    # inside corner: fills the square behind both runs; walk, kerb and parapet turn the corner
    ci = [(BASE, (-1.72, -1.72, 0.0), (0.0, 0.0, 0.75), None), (F1, (-TD, -TD, 0.75), (0.0, 0.0, 4.06), None),
          (F1, (-TD, -TD, 4.06), (-0.40, -0.40, WALK), None),
          (DRESS, (-1.64, -1.64, 4.10), (-1.46, 0.0, 4.42), None), (DRESS, (-1.64, -1.64, 4.10), (0.0, -1.46, 4.42), None),
          (F1, (-0.40, -0.40, 4.20), (0.0, 0.0, 5.00), None), (DRESS, (-0.46, -0.46, 5.00), (0.06, 0.06, 5.10), None),
          (F1, (-0.40, -0.40, 5.10), (0.0, 0.0, 5.85), None), (DRESS, (-0.44, -0.44, 5.85), (0.04, 0.04, 5.95), None)]
    P.append(piece('townwall_corner_in_a', ci))
    tp, cut = tw_tower('t1')
    P.append(piece('townwall_tower_a', tp, cutters=cut))
    P.append(piece('gate_townwall_a', tw_gate('t1')))
    # Doors for the gate, closed: two oak leaves set 0.6 back in the passage, iron bands and studs.
    dr = []
    for x0, x1 in ((-1.29, -0.005), (0.005, 1.29)):
        dr += [('wood.001', (x0, -0.66, 0.0), (x1, -0.56, 2.58), 'z')]
        for z in (0.45, 1.30, 2.15):
            dr.append(('steel', (x0 + 0.04, -0.555, z), (x1 - 0.04, -0.535, z + 0.08), 'x'))
    dr += [('wood.001', (-1.09, -0.66, 2.58), (1.09, -0.56, 2.98), 'z'), ('wood.001', (-0.79, -0.66, 2.98), (0.79, -0.56, 3.23), 'z'),
           ('wood.001', (-0.39, -0.66, 3.23), (0.39, -0.56, 3.38), 'z')]      # the fixed arch head over the leaves
    P.append(piece('gate_townwall_doors_a', dr))
    # Doors open: each leaf swung in against the passage wall.
    do = []
    for s in (-1, 1):
        x0, x1 = (s * 1.30 - 0.10, s * 1.30) if s > 0 else (s * 1.30, s * 1.30 + 0.10)
        do += [('wood.001', (x0, -1.95, 0.0), (x1, -0.66, 2.58), 'y')]
        for z in (0.45, 1.30, 2.15):
            xs = (x0 - 0.02, x0) if s > 0 else (x1, x1 + 0.02)
            do.append(('steel', (xs[0], -1.91, z), (xs[1], -0.70, z + 0.08), 'y'))
    do += [('wood.001', (-1.09, -0.66, 2.58), (1.09, -0.56, 2.98), 'z'), ('wood.001', (-0.79, -0.66, 2.98), (0.79, -0.56, 3.23), 'z'),
           ('wood.001', (-0.39, -0.66, 3.23), (0.39, -0.56, 3.38), 'z')]
    P.append(piece('gate_townwall_doors_open_a', do))
    # The gatehouse with its arch walled up (request gate_bricked_a, a town's north gate): the
    # passage filled with rough rubble set 0.10 back from both faces, inside the dressed arch ring,
    # so the ring still frames it. The infill is the rubble drawing, not the wall's calm ashlar:
    # newer, coarser work. A few blocks stand proud, two reused dressed stones sit in it, and
    # spilt mortar and stones lie at its foot.
    P.append(piece('gate_bricked_a', tw_gate('t1') + bricked_fill()))
    # Stair up to the walk, against the town-side face: 28 risers of 0.15 (the kit's step) over
    # three spans (7.5), 1.15 wide, a dressed tread on each block. The last tread is level with
    # the walk; the walk's kerb (0.18) is the only lip between them.
    def stair(sign):
        # 29 risers of 0.152 to a landing at 4.40 that reaches over the walk's kerb (top 4.38), so
        # the stair meets the walk with one ordinary 0.20 step down instead of climbing the kerb
        n, g_, rise = 29, 6.70 / 29, 4.40 / 29
        st = []
        for k in range(n):
            xa, xb = sorted((sign * (-3.75 + k * g_), sign * (-3.75 + (k + 1) * g_)))
            top = rise * (k + 1)
            st += [(STY['t1']['face'], (xa, -2.75, 0.0), (xb, -TD + 0.02, top - 0.04), None),
                   (DRESS, (xa, -2.77, top - 0.04), (xb, -TD + 0.02, top), 'x')]
        xa, xb = sorted((sign * 2.95, sign * 3.75))
        st += [(STY['t1']['face'], (xa, -2.75, 0.0), (xb, -TD + 0.02, 4.36), None),
               (DRESS, (xa, -2.77, 4.36), (xb, -1.30, 4.40), 'x')]      # the landing, over the kerb
        return st
    P.append(piece('townwall_stair_l', stair(1)))
    P.append(piece('townwall_stair_r', stair(-1)))
    # ------------------------------------------------------------ lane arch slices (kit 1.5)
    for nm, (W, r, sp, rg, tp, nv), mod in (('gate_arch_lane', LANE_WIDE, 2.5), ('gate_arch_lane_narrow', LANE_NARROW, 1.25)):
        h = W / 2
        for pr in ((False, True) if nm == 'gate_arch_lane' else (False,)):
            tag = '_piers' if pr else ''
            lp = lane_arch_l(W, r, sp, rg, tp, nv, piers=pr)
            P.append(piece(f'{nm}{tag}_l', shift(lp, h / 2)))
            P.append(piece(f'{nm}{tag}_r', shift(mirror_x(lp), -h / 2)))
        P.append(piece(f'{nm}_mid_a', lane_arch_mid(mod, r, sp, rg, tp, nv)))
        P.append(piece(f'{nm}_key_a', lane_arch_mid(mod, r, sp, rg, tp, nv, key=True)))
        if nm == 'gate_arch_lane': P.append(piece(f'{nm}_mid_b', lane_arch_mid(mod, r, sp, rg, tp, nv, worn=True)))
    # ------------------------------------------------------------ city gate slices (kit 1.5)
    cg = city_gate(sliced=True)
    P += [piece('gate_city_l', shift(clip_x(cg, -7.5, 0.0), 3.75)), piece('gate_city_r', shift(clip_x(cg, 0.0, 7.5), -3.75)),
          piece('gate_city_mid_a', city_gate_mid()), piece('gate_city_key_a', city_gate_mid(key=True)),
          piece('gate_city_crest_a', city_crest())]
    # ------------------------------------------------------------ tall town wall (request townwall_tall_a, guild-district)
    P.append(piece('townwall_tall_span_a', tt_span() + [putlog(x, z, 0.0) for x, z in ((-0.70, 2.30), (0.80, 2.30), (-0.30, 5.40), (0.60, 7.80))]))
    P.append(piece('townwall_tall_span_b', tt_span() + slit(0.0, 2.40, 3.50) + slit(0.0, 6.20, 7.40)))
    P.append(piece('townwall_tall_span_c', tt_span() + [(DRESS, (0.42, -0.30, TT_WALK - 0.30), (0.62, 0.42, TT_WALK - 0.18), 'y'),
                                                       ('ink', (0.44, -0.004, 6.60), (0.60, 0.010, TT_WALK - 0.30), None), putlog(-0.60, 2.30, 0.0)]))
    P.append(piece('townwall_tall_span_short_a', tt_span(1.25, arch=False) + [putlog(0.0, 2.30, 0.0)]))
    P.append(piece('townwall_tall_end_a', tt_end()))
    P.append(piece('townwall_tall_corner_out_a', tt_corner_out()))
    P.append(piece('townwall_tall_corner_in_a', tt_corner_in()))
    P.append(piece('townwall_tall_tower_a', tt_tower()))
    # the post and stair left out of townwall_tall_a (request townwall_tall_stair_a)
    P.append(piece('townwall_tall_post_a', tt_post()))
    P.append(piece('townwall_tall_stair_a', tt_stair(1)))
    P.append(piece('townwall_tall_stair_b', tt_stair(-1)))
    P += castle_line_pieces()
    P += wallhouse_pieces()          # houses against the wall, footings down a level's edge (wallhouse.py)
    garden_build(P)
    return P

# ================================================================ metadata
OUT_ = OUT_DIR                 # outside: glTF -Z
IN_ = [0, 0, 1]                # inside: glTF +Z
UP = [0, 1, 0]
def base(y_out, y_in, x=0.0): return [{'name': 'line_base', 'side': 'outside', 'at': g(x, y_out, 0), 'facing': OUT_},
                                      {'name': 'line_base', 'side': 'inside', 'at': g(x, y_in, 0), 'facing': IN_}]
def top(x, y, z): return [{'name': 'post_top', 'at': g(x, y, z), 'facing': UP}]
CORNER_OUT = {'origin': 'corner of the two outer lines, at ground', 'outward': [[1, 0, 0], [0, 0, -1]], 'legs': [[-1, 0, 0], [0, 0, 1]], 'turn': 'out'}
CORNER_IN = {'origin': 'corner of the two outer lines, at ground', 'outward': [[1, 0, 0], [0, 0, -1]], 'legs': [[1, 0, 0], [0, 0, -1]], 'turn': 'in'}
# one piece for both turns where they are the same shape: legs per turn
CORNER_BOTH = {'origin': 'corner of the two outer lines, at ground', 'outward': [[1, 0, 0], [0, 0, -1]], 'turns': ['out', 'in'],
               'legs': {'out': [[-1, 0, 0], [0, 0, 1]], 'in': [[1, 0, 0], [0, 0, -1]]}, 'note': 'closes an outside or an inside turn (same shape)'}
FENCE_FACES = {'outside': 'pales (-Z)', 'inside': 'posts and rails (+Z)'}
TW_FACES = {'outside': 'parapet and merlons (-Z)', 'inside': 'walk and kerb (+Z)'}
def span(kind, L, H, D, faces, decor, **kw):
    return dict({'slot': 'line_span', 'line': kind, 'size': [L, H], 'depth': D, 'open': ['left', 'right'], 'faces': faces, 'decor': decor}, **kw)

META = {'pieces': {}}
M = META['pieces']
# fence
for v, note in (('a', 'even pointed pales'), ('b', 'one pale missing, one snapped'), ('c', 'pale tops dip to the middle')):
    M[f'fence_span_{v}'] = span('fence', 2.5, 1.14, FD, FENCE_FACES, base(0.0, -FD), note=note, **({'variant_of': 'fence_span_a'} if v != 'a' else {}))
M['fence_span_short_a'] = span('fence', 1.25, 1.14, FD, FENCE_FACES, base(0.0, -FD), note='half span: no centre post')
M['fence_post_a'] = {'slot': 'line_post', 'line': 'fence', 'size': [0.20, 1.40], 'origin': 'on the run line at a span joint', 'faces': 'two-sided', 'decor': top(0, -0.157, 1.40)}
M['fence_end_a'] = {'slot': 'line_end', 'line': 'fence', 'size': [0.18, 1.33], 'origin': 'the run end on the outer line; symmetric, closes either end', 'faces': 'two-sided', 'decor': top(0, -0.11, 1.33)}
M['fence_corner_a'] = dict({'slot': 'line_corner', 'line': 'fence', 'size': [0.24, 1.35], 'faces': 'two-sided', 'decor': top(-0.10, -0.10, 1.35)}, **CORNER_BOTH)
M['gate_fence_a'] = {'slot': 'line_gate', 'line': 'fence', 'size': [2.5, 1.39], 'depth': 0.24, 'open': ['left', 'right'], 'opening': 2.10, 'faces': FENCE_FACES,
                     'decor': top(-1.16, -0.11, 1.39) + top(1.16, -0.11, 1.39), 'note': 'replaces one span; two leaves, closed'}
M['gate_fence_wicket_a'] = {'slot': 'line_gate', 'line': 'fence', 'size': [1.25, 1.37], 'depth': 0.24, 'open': ['left', 'right'], 'opening': 0.90, 'faces': FENCE_FACES,
                            'decor': top(-0.55, -0.11, 1.37) + top(0.55, -0.11, 1.37), 'note': 'replaces a short span; one leaf'}
# wattle hurdles (request hurdle_span_a)
HURDLE_FACES = 'two-sided'
M['hurdle_span_a'] = span('hurdle', 2.5, 1.07, HD, HURDLE_FACES, base(0.0, -HD), note='a woven wattle hurdle: hazel rods through upright sails, a twilly hole at the top; sheep pens, kitchen gardens. 0.06 slots at the span ends for hurdle_post_a')
M['hurdle_span_b'] = span('hurdle', 2.5, 1.10, HD, HURDLE_FACES, base(0.0, -HD), variant_of='hurdle_span_a', note='an older hurdle, nine sails, its top a little out of level')
M['hurdle_post_a'] = {'slot': 'line_post', 'line': 'hurdle', 'size': [0.15, 1.16], 'origin': 'on the run line at a span joint; also closes a run end', 'faces': 'two-sided', 'decor': top(0, HYC, 1.16)}
M['hurdle_gate_a'] = {'slot': 'line_gate', 'line': 'hurdle', 'size': [2.5, 1.20], 'depth': 0.20, 'open': ['left', 'right'], 'opening': 2.0, 'faces': 'two-sided',
                      'decor': top(-1.17, HYC, 1.20) + top(1.17, HYC, 1.20), 'note': 'replaces one span; a framed gate hurdle of split ash hung on withy rings between two stakes, shut'}
M['hurdle_corner_a'] = dict({'slot': 'line_corner', 'line': 'hurdle', 'size': [0.17, 1.18], 'faces': 'two-sided', 'decor': top(HYC, HYC, 1.18),
                             'note': 'a stout split stake where the two panel lines cross, three withy ties; the hurdles run up to the origin and tie to it'}, **CORNER_BOTH)
M['hurdle_pen_a'] = {'slot': 'prop_ground', 'line': 'hurdle', 'origin': 'bottom centre of the pen', 'size': [5.0, 1.20], 'footprint': [5.0, 5.0], 'front': True,
                     'attach': ['yard'], 'place': ['farm_yard', 'field_edge'], 'trade': 'farm',
                     'decor': [{'name': 'gate', 'at': g(1.25, PEN, 0), 'facing': OUT_}, {'name': 'animal', 'at': g(0.4, -0.6, 0), 'facing': [0, 0, 1]},
                               {'name': 'animal', 'at': g(-0.6, 0.5, 0), 'facing': [0, 0, 1]}],
                     'parts': [{'piece': 'hurdle_span_a', 'count': 5}, {'piece': 'hurdle_span_b', 'count': 2}, {'piece': 'hurdle_gate_a', 'count': 1},
                               {'piece': 'hurdle_post_a', 'count': 3}, {'piece': 'hurdle_corner_a', 'count': 4}],
                     'note': 'an ox pen of wattle hurdles 5.0 x 5.0 (two spans a side): the gate in the front (-Z) side\'s right span, a cratch of hay against the back and a plank water trough along the left side; room for two oxen (ox_a, ox_b at the animal points). Laid from the hurdle line pieces, so a bigger or odd-shaped pen is lineRun of the same'}

garden_meta(M)

# iron railings (request fence_iron_span_a)
IRON_FACES = 'two-sided'
M['fence_iron_span_a'] = span('fence_iron', 2.5, 1.30, IK, IRON_FACES, base(0.0, -IK), note='wrought-iron railings with spear tops on a dressed-stone kerb; churchyards, good streets')
M['fence_iron_post_a'] = {'slot': 'line_post', 'line': 'fence_iron', 'size': [0.30, 1.52], 'origin': 'on the run line at a span joint; also closes a run end', 'faces': 'two-sided', 'decor': top(0, IY, 1.52)}
M['fence_iron_corner_a'] = dict({'slot': 'line_corner', 'line': 'fence_iron', 'size': [0.32, 1.52], 'faces': 'two-sided', 'decor': top(-IK / 2, -IK / 2, 1.52)}, **CORNER_BOTH)
M['gate_iron_a'] = {'slot': 'line_gate', 'line': 'fence_iron', 'size': [2.5, 1.95], 'depth': 0.40, 'open': ['left', 'right'], 'opening': 1.70, 'faces': 'two-sided',
                    'decor': top(-1.05, IY, 1.95) + top(1.05, IY, 1.95), 'note': 'replaces one span; two iron leaves between stone piers with ball finials, closed'}
# rail fence
RAIL_FACES = {'outside': 'rails (-Z)', 'inside': 'posts (+Z)'}
for v, note in (('a', 'two straight rails'), ('b', 'the lower rail sagging'), ('c', 'the top rail broken, half of it fallen')):
    M[f'fence_rail_span_{v}'] = span('fence_rail', 2.5, 1.05, 0.24, RAIL_FACES, base(0.0, -0.24), note=note, **({'variant_of': 'fence_rail_span_a'} if v != 'a' else {}))
M['fence_rail_span_short_a'] = span('fence_rail', 1.25, 1.05, 0.24, RAIL_FACES, base(0.0, -0.24), note='half span')
M['fence_rail_post_a'] = {'slot': 'line_post', 'line': 'fence_rail', 'size': [0.20, 1.18], 'origin': 'on the run line at a span joint', 'faces': 'two-sided', 'decor': top(0, -0.135, 1.16)}
M['fence_rail_end_a'] = {'slot': 'line_end', 'line': 'fence_rail', 'size': [0.20, 1.15], 'origin': 'the run end on the outer line; symmetric', 'faces': 'two-sided', 'decor': top(0, -0.11, 1.13)}
M['fence_rail_corner_a'] = dict({'slot': 'line_corner', 'line': 'fence_rail', 'size': [0.26, 1.15], 'faces': 'two-sided', 'decor': top(-0.11, -0.11, 1.12)}, **CORNER_BOTH)
M['gate_fence_rail_a'] = {'slot': 'line_gate', 'line': 'fence_rail', 'size': [2.5, 1.25], 'depth': 0.26, 'open': ['left', 'right'], 'opening': 2.10, 'faces': RAIL_FACES,
                          'decor': top(-1.16, -0.11, 1.23) + top(1.16, -0.11, 1.23), 'note': 'five-bar field gate, closed'}
# pole fence (request fence_pole_span_a): its own line, the rail fence's run frame
POLE_FACES = {'outside': 'rails (-Z)', 'inside': 'posts (+Z)'}
FPN = 'crooked unsawn poles in three rails, withy-tied to round driven posts, grey and weathered; cattle pens'
M['fence_pole_span_a'] = span('fence_pole', 2.5, 1.19, FP_D, POLE_FACES, base(0.0, -FP_D), note=f'{FPN}; half posts at the ends, one in the middle')
M['fence_pole_span_b'] = span('fence_pole', 2.5, 1.24, FP_D, POLE_FACES, base(0.0, -FP_D), variant_of='fence_pole_span_a', note='older: the low and top rails sagging, two ties gone')
_PT = math.radians(FP_TURN / 2); _PC = FP_R * math.sin(_PT)
for v, sgn, turn in (('a', 1, 'out'), ('b', -1, 'in')):
    M[f'fence_pole_curve_{v}'] = span('fence_pole', round(2 * _PC, 3), 1.19, FP_D, POLE_FACES, base(0.0, -FP_D), turn=FP_TURN, turns=turn, **({'variant_of': 'fence_pole_curve_a'} if v == 'b' else {}),
        origin='the chord\'s centre on the run line: the run line is an arc 2.5 long between ends at x = -+%.3f; place it turned to the bisector of the two runs (11.25 degrees each way), like a joint' % _PC,
        ends=[{'at': g(-_PC, 0, 0), 'facing': [round(-math.cos(_PT), 4), 0, round(sgn * math.sin(_PT), 4)]}, {'at': g(_PC, 0, 0), 'facing': [round(math.cos(_PT), 4), 0, round(sgn * math.sin(_PT), 4)]}],
        note=('bends 22.5 degrees, bulging to the outside (a convex turn); ' if sgn > 0 else 'bends 22.5 degrees, bowing to the inside (a concave turn); ') + 'sixteen close a round pen 12.7 across (radius 6.37 to the outer face); `ends` are the run line\'s ends and the way the run leaves each')
# round paddock fence (request fence_rail_round_a): its own line, the fence's run frame
FR_FACES = 'two-sided'
FRN = 'rough split posts every 2.5 with two split rails through them, grey weathered timber; the ox pen'
M['fence_rail_round_a'] = span('fence_rail_round', 2.5, FR_TOP, FR_D, FR_FACES, base(0.0, -FR_D), note=f'{FRN}; half posts at the ends')
M['fence_rail_round_b'] = span('fence_rail_round', 2.5, FR_TOP, FR_D, FR_FACES, base(0.0, -FR_D), variant_of='fence_rail_round_a', note='the rails sagging a little')
for v, turn, ringnote in (('a', 15.0, None), ('b', 7.5, None), ('c', 36.0, 'ten close the ox pen, a ring 8 across')):
    _frt = math.radians(turn / 2); _frR = 2.5 / math.radians(turn); _frc = _frR * math.sin(_frt)
    M[f'fence_rail_round_curve_{v}'] = span('fence_rail_round', round(2 * _frc, 3), FR_TOP, FR_D, FR_FACES, base(0.0, -FR_D), turn=turn, turns='out',
        **({'variant_of': 'fence_rail_round_curve_a'} if v != 'a' else {}),
        origin="the chord's centre on the run line: the run line is an arc 2.5 long between ends at x = -+%.3f; place it turned to the bisector of the two runs (%g degrees each way), like a joint" % (_frc, turn / 2),
        ends=[{'at': g(-_frc, 0, 0), 'facing': [round(-math.cos(_frt), 4), 0, round(math.sin(_frt), 4)]}, {'at': g(_frc, 0, 0), 'facing': [round(math.cos(_frt), 4), 0, round(math.sin(_frt), 4)]}],
        note='bends %g degrees, bulging to the outside (a convex turn): %d close a ring %.1f across' % (turn, round(360 / turn), 2 * _frR) + ('; ' + ringnote if ringnote else '') + "; `ends` are the run line's ends and the way the run leaves each")
M['fence_rail_round_end_a'] = {'slot': 'line_end', 'line': 'fence_rail_round', 'size': [0.21, 1.24], 'origin': 'the run end on the run line; symmetric', 'faces': 'two-sided', 'decor': top(0, FR_PY, 1.24),
                               'note': 'a whole split post closing a run (or standing over a joint); the rails end in its mortises'}
M['gate_fence_rail_round_a'] = {'slot': 'line_gate', 'line': 'fence_rail_round', 'size': [2.5, 1.32], 'depth': FR_D + 0.04, 'open': ['left', 'right'], 'opening': 1.95, 'faces': FR_FACES,
                                'decor': top(-1.10, FR_PY, 1.32) + top(1.10, FR_PY, 1.28), 'note': 'replaces one straight span: a braced gate of split timber on iron straps between two stout split posts, shut'}
M['fence_pole_post_a'] = {'slot': 'line_post', 'line': 'fence_pole', 'size': [0.17, 1.30], 'origin': 'on the run line at a span joint', 'faces': 'two-sided', 'decor': top(0, FP_PY, 1.30),
                          'note': 'a stouter driven post over a joint, the rails withy-tied to it'}
M['fence_pole_end_a'] = {'slot': 'line_end', 'line': 'fence_pole', 'size': [0.17, 1.26], 'origin': 'the run end on the run line; symmetric', 'faces': 'two-sided', 'decor': top(0, FP_PY, 1.26),
                         'note': 'a stout post closing a run; the rail ends bury in it'}
M['gate_fence_pole_a'] = {'slot': 'line_gate', 'line': 'fence_pole', 'size': [2.5, 1.30], 'depth': FP_D + 0.02, 'open': ['left', 'right'], 'opening': 2.14, 'faces': POLE_FACES,
                          'decor': top(-1.16, FP_PY, 1.30) + top(1.16, FP_PY, 1.27), 'note': 'replaces one span; a braced gate of the same poles hung on withy rings between two stout posts, shut'}
# bollards and chain (request fence_bollard_chain_a)
BC_FACES = 'two-sided'
M['fence_bollard_chain_a'] = span('fence_bollard_chain', 2.5, 0.90, BC, BC_FACES, base(0.0, -BC) + top(-1.10, BC_Y, 0.90), rise=BC_SAG, post_at='start',
    note='a bollard 0.30 square, 0.90 tall, at the span start (-X) and a rope swagged to the next span\'s bollard, 0.25 deep; terrace, café or quay edges. Close the run with fence_bollard_chain_end_a',
    )
M['fence_bollard_chain_short_a'] = span('fence_bollard_chain', 1.25, 0.90, BC, BC_FACES, base(0.0, -BC), rise=0.15, post_at='start', note='half span, the rope 0.15 deep')
M['fence_bollard_chain_short_a']['decor'] = base(0.0, -BC) + top(-0.475, BC_Y, 0.90)
M['fence_bollard_chain_end_a'] = {'slot': 'line_end', 'line': 'fence_bollard_chain', 'size': [BC, 0.90], 'origin': 'the run end (the last span\'s +X end) on the outer line; the bollard stands beyond it, on +X',
                                  'faces': 'two-sided', 'decor': top(0.15, BC_Y, 0.90), 'note': 'the bollard that closes a run; the run\'s start is closed by its first span\'s own bollard'}
M['fence_bollard_chain_corner_a'] = dict({'slot': 'line_corner', 'line': 'fence_bollard_chain', 'size': [0.33, 0.90], 'faces': 'two-sided', 'decor': top(-0.135, -0.135, 0.90)}, **CORNER_BOTH)
# low wall
for v, note in (('a', 'saddleback coping'), ('b', 'a coping stone missing, moss'), ('c', 'through-stones, one raised coping stone')):
    M[f'lowwall_span_{v}'] = span('lowwall', 2.5, 1.06, LD, 'two-sided', base(0.03, -0.48), note=note, **({'variant_of': 'lowwall_span_a'} if v != 'a' else {}))
M['lowwall_span_short_a'] = span('lowwall', 1.25, 1.02, LD, 'two-sided', base(0.03, -0.48), note='half span')
M['lowwall_post_a'] = {'slot': 'line_post', 'line': 'lowwall', 'size': [0.70, 1.30], 'origin': 'on the run line at a span joint', 'faces': 'two-sided', 'decor': top(0, -0.225, 1.30)}
M['lowwall_end_a'] = {'slot': 'line_end', 'line': 'lowwall', 'size': [0.66, 1.08], 'origin': 'the run end on the outer line; symmetric', 'faces': 'two-sided', 'decor': top(0, -0.225, 1.08)}
M['lowwall_corner_a'] = dict({'slot': 'line_corner', 'line': 'lowwall', 'size': [0.59, 1.05], 'faces': 'two-sided', 'decor': top(-0.225, -0.225, 1.05)}, **CORNER_BOTH)
LJOINT = {'slot': 'line_joint', 'line': 'lowwall', 'faces': 'two-sided', 'turns': ['out', 'in'],
          'origin': 'on the run line at the span joint, turned to the bisector of the two runs (half the turn each way)'}
M['lowwall_joint_a'] = dict(LJOINT, size=[0.80, 1.24], depth=0.73, turn_max=15, decor=top(0, -0.225, 1.24),
                            note='a dressed pier over a joint where the run turns up to 15 degrees either way, a capstone laid across the wall')
M['lowwall_joint_b'] = dict(LJOINT, size=[1.00, 1.24], depth=0.85, turn_max=30, variant_of='lowwall_joint_a', decor=top(0, -0.225, 1.24),
                            note='the wider joint, for turns up to 30 degrees either way')
M['gate_lowwall_a'] = {'slot': 'line_gate', 'line': 'lowwall', 'size': [2.5, 1.85], 'depth': LD, 'open': ['left', 'right'], 'opening': 1.50, 'faces': 'two-sided',
                       'decor': top(-1.0, -0.225, 1.85) + top(1.0, -0.225, 1.85), 'note': 'two piers with ball finials, boarded leaves'}
# dry-stone field wall (request drystone_wall_span_a): its own line, unmortared, uncoped
DSB = base(0.02, -DS_D - 0.02)
DSN = 'rounded granite fieldstones laid dry, no coping or mortar; a lumpy row of top stones, lichen, grass at the foot'
for v, note in (('a', 'even top stones'), ('b', 'a top stone gone, moss, a cleared field boulder at the foot'), ('c', 'through-stones out of both faces, one big top stone')):
    M[f'drystone_wall_span_{v}'] = span('drystone_wall', 2.5, 1.13 if v == 'c' else 1.10, DS_D, 'two-sided', DSB, note=f'{DSN}; {note}', **({'variant_of': 'drystone_wall_span_a'} if v != 'a' else {}))
M['drystone_wall_span_short_a'] = span('drystone_wall', 1.25, 1.09, DS_D, 'two-sided', DSB, note='half span')
M['drystone_wall_end_a'] = {'slot': 'line_end', 'line': 'drystone_wall', 'size': [0.64, 1.14], 'depth': DS_D + 0.04, 'origin': 'the run end on the outer line; symmetric, closes either end', 'faces': 'two-sided',
                            'decor': top(0, -DS_D / 2, 1.14), 'note': 'a squared end of big stones, 0.02 proud of the span it closes'}
M['drystone_wall_corner_a'] = dict({'slot': 'line_corner', 'line': 'drystone_wall', 'size': [0.70, 1.12], 'faces': 'two-sided', 'decor': top(-0.33, -0.33, 1.12)}, **CORNER_BOTH)
_T = math.radians(7.5); _C = 2.5 / math.radians(15) * math.sin(_T)
for v, sgn, turn in (('a', 1, 'out'), ('b', -1, 'in')):
    M[f'drystone_wall_curve_{v}'] = span('drystone_wall', round(2 * _C, 3), 1.09, DS_D, 'two-sided', DSB, turn=15, turns=turn, **({'variant_of': 'drystone_wall_curve_a'} if v == 'b' else {}),
        origin='the chord\'s centre on the run line: the run line is an arc 2.5 long between ends at x = -+%.3f; place it turned to the bisector of the two runs (7.5 degrees each way), like a joint' % _C,
        ends=[{'at': g(-_C, 0, 0), 'facing': [round(-math.cos(_T), 4), 0, round(sgn * math.sin(_T), 4)]}, {'at': g(_C, 0, 0), 'facing': [round(math.cos(_T), 4), 0, round(sgn * math.sin(_T), 4)]}],
        note=('bends 15 degrees, bulging to the outside (a convex turn); ' if sgn > 0 else 'bends 15 degrees, bowing to the inside (a concave turn); ') + 'chain them to follow the land, one per 15 degrees; `ends` are the run line\'s ends and the way the run leaves each')
for v, sgn, turn, deg in (('a', 1, 'out', 7.5), ('b', -1, 'in', 7.5), ('c', 1, 'out', 5.0), ('d', -1, 'in', 5.0)):
    _gt = math.radians(deg / 2); _gR = 2.5 / math.radians(deg); _gc = _gR * math.sin(_gt)
    M[f'drystone_wall_curve_gentle_{v}'] = span('drystone_wall', round(2 * _gc, 3), 1.09, DS_D, 'two-sided', DSB, turn=deg, turns=turn, **({'variant_of': 'drystone_wall_curve_gentle_a'} if v != 'a' else {}),
        origin="the chord's centre on the run line: the run line is an arc 2.5 long between ends at x = -+%.3f; place it turned to the bisector of the two runs (%g degrees each way), like a joint" % (_gc, deg / 2),
        ends=[{'at': g(-_gc, 0, 0), 'facing': [round(-math.cos(_gt), 4), 0, round(sgn * math.sin(_gt), 4)]}, {'at': g(_gc, 0, 0), 'facing': [round(math.cos(_gt), 4), 0, round(sgn * math.sin(_gt), 4)]}],
        note='bends %g degrees, %s; a ring of them alone is %d spans, radius %.1f (mix with the 15-degree curve, radius 9.55, for between); `ends` are the run line\'s ends and the way the run leaves each'
             % (deg, 'bulging to the outside (a convex turn)' if sgn > 0 else 'bowing to the inside (a concave turn)', round(360 / deg), _gR))
M['drystone_wall_tumbled_a'] = span('drystone_wall', 2.5, 0.89, DS_D, 'two-sided', DSB, variant_of='drystone_wall_span_a', state='tumbled', note='half height, the top fallen to a ragged line (0.44-0.74), its stones spilled on both sides')
M['drystone_wall_gap_a'] = span('drystone_wall', 2.5, 1.10, DS_D, 'two-sided', DSB, variant_of='drystone_wall_span_a', state='gap', opening=1.40, note='two broken ends 0.55 long standing at the seams, fallen stones on the grass between (1.40 clear)')
M['drystone_wall_collapsed_a'] = span('drystone_wall', 2.5, 0.36, DS_D + 0.12, 'two-sided', DSB, variant_of='drystone_wall_span_a', state='collapsed', note='a low rubble line in the grass where the wall was')
M['drystone_wall_stile_a'] = {'slot': 'line_gate', 'line': 'drystone_wall', 'size': [2.5, 1.10], 'depth': DS_D + 0.68, 'open': ['left', 'right'], 'opening': 0, 'crossing': 'step stile', 'faces': 'two-sided',
                              'decor': DSB, 'note': 'replaces a span: two through-stones as steps out of both faces (treads at 0.30 and 0.58) and a flat crossing stone on top at 0.96'}
M['drystone_wall_creep_a'] = {'slot': 'line_gate', 'line': 'drystone_wall', 'size': [2.5, 1.09], 'depth': DS_D + 0.27, 'open': ['left', 'right'], 'opening': 0.50, 'clear_height': 0.55, 'faces': 'two-sided',
                              'decor': DSB, 'note': 'replaces a span: a sheep creep, a hole 0.50 x 0.55 through the foot under a lintel stone, its blocking slab leant on the outer face'}
M['gate_drystone_piers_a'] = {'slot': 'line_gate', 'line': 'drystone_wall', 'size': [2.5, 1.45], 'depth': DS_D + 0.22, 'open': ['left', 'right'], 'opening': 1.40, 'faces': 'two-sided',
                              'decor': DSB + top(-0.92, -DS_D / 2, 1.45) + top(0.92, -DS_D / 2, 1.45),
                              'note': 'replaces a span: the churchyard gate, two square rubble piers (0.44 x 0.78, 1.45 to the cap) with flat granite cap stones, the wall\'s ends running into their outer sides; open, no leaf. A lamp (keeper_lamp_a) often stands by it'}
M['gate_drystone_piers_b'] = dict(M['gate_drystone_piers_a'], variant_of='gate_drystone_piers_a', state='shut',
                              note='replaces a span: the same piers with a five-bar timber field gate across the opening, hung on the left pier on iron straps, shut against the right')
# hedge
for v in 'abc':
    M[f'hedge_span_{v}'] = span('hedge', 2.5, 1.37, HD, 'two-sided', base(0.04, -0.84), **({'variant_of': 'hedge_span_a'} if v != 'a' else {}))
M['hedge_span_short_a'] = span('hedge', 1.25, 1.37, HD, 'two-sided', base(0.04, -0.84), note='half span')
M['hedge_post_a'] = {'slot': 'line_post', 'line': 'hedge', 'size': [1.0, 2.06], 'origin': 'on the run line at a span joint', 'faces': 'two-sided', 'decor': top(0, -0.41, 2.06), 'note': 'clipped pillar with a topiary ball'}
M['hedge_end_a'] = {'slot': 'line_end', 'line': 'hedge', 'size': [0.88, 1.30], 'origin': 'the run end on the outer line; symmetric', 'faces': 'two-sided', 'decor': top(0, -0.40, 1.30)}
M['hedge_corner_a'] = dict({'slot': 'line_corner', 'line': 'hedge', 'size': [0.96, 1.30], 'faces': 'two-sided', 'decor': top(-0.40, -0.40, 1.30)}, **CORNER_BOTH)
HJOINT = {'slot': 'line_joint', 'line': 'hedge', 'faces': 'two-sided', 'turns': ['out', 'in'],
          'origin': 'on the run line at the span joint, turned to the bisector of the two runs (half the turn each way)'}
M['hedge_joint_a'] = dict(HJOINT, size=[0.96, 1.46], depth=1.14, turn_max=15, decor=top(0, -0.40, 1.46),
                          note='a clipped hedge block over a joint where the run turns up to 15 degrees either way, a little taller than the run')
M['hedge_joint_b'] = dict(HJOINT, size=[1.24, 1.46], depth=1.28, turn_max=30, variant_of='hedge_joint_a', decor=top(0, -0.40, 1.46),
                          note='the wider joint, for turns up to 30 degrees either way')
M['gate_hedge_a'] = {'slot': 'line_gate', 'line': 'hedge', 'size': [2.5, 3.05], 'depth': HD, 'open': ['left', 'right'], 'opening': 1.40, 'clear_height': 2.55, 'faces': 'two-sided',
                     'note': 'hedge arch over a two-leaf wicket gate'}
# town wall
TW_WALK = lambda x=0.0: [{'name': 'walk', 'at': g(x, -1.0, WALK), 'facing': UP}]
for v, note in (('a', 'put-log holes'), ('b', 'arrow slits'), ('c', 'drain spout and stain, rubble repair')):
    M[f'townwall_span_{v}'] = span('townwall', 2.5, 5.85, TD, TW_FACES, base(0.25, -1.70) + TW_WALK(), walk=WALK, note=note, **({'variant_of': 'townwall_span_a'} if v != 'a' else {}))
M['townwall_span_short_a'] = span('townwall', 1.25, 5.85, TD, TW_FACES, base(0.25, -1.70) + TW_WALK(), walk=WALK, note='half span: one merlon')
M['townwall_post_a'] = {'slot': 'line_post', 'line': 'townwall', 'size': [0.92, 3.95], 'origin': 'on the run line at a span joint', 'faces': 'outside only (a buttress)', 'note': 'buttress'}
M['townwall_end_a'] = {'slot': 'line_end', 'line': 'townwall', 'size': [0.90, 5.85], 'origin': 'the run end on the outer line; symmetric', 'faces': TW_FACES, 'decor': top(0, -0.15, 5.85)}
JOINT = {'slot': 'line_joint', 'line': 'townwall', 'depth': 3.0, 'faces': TW_FACES, 'walk': WALK, 'turns': ['out', 'in'],
         'origin': 'on the run line at the span joint, turned to the bisector of the two runs (half the turn each way)'}
M['townwall_joint_a'] = dict(JOINT, size=[0.9, 5.95], turn_max=15, note='a pier over a joint where the run turns up to 15 degrees either way: buttress outside with a merlon, raking buttress on the town side',
                             decor=top(0, 0.15, 5.95) + [{'name': 'walk', 'at': g(0, -1.0, WALK), 'facing': UP}])
M['townwall_joint_b'] = dict(JOINT, size=[1.4, 5.95], turn_max=30, variant_of='townwall_joint_a', note='the wider joint, for turns up to 30 degrees either way',
                             decor=top(0, 0.15, 5.95) + [{'name': 'walk', 'at': g(0, -1.0, WALK), 'facing': UP}])
M['townwall_corner_out_a'] = dict({'slot': 'line_corner', 'line': 'townwall', 'size': [1.25, 7.90], 'faces': TW_FACES, 'walk': WALK, 'note': 'quoin and a corbelled turret (bartizan) on the corner'}, **CORNER_OUT)
M['townwall_corner_in_a'] = dict({'slot': 'line_corner', 'line': 'townwall', 'size': [1.70, 5.85], 'faces': TW_FACES, 'walk': WALK, 'decor': [{'name': 'walk', 'at': g(-1.0, -1.0, WALK), 'facing': UP}]}, **CORNER_IN)
M['townwall_tower_a'] = {'slot': 'line_tower', 'line': 'townwall', 'size': [3.90, 8.70], 'origin': 'on the run line, centred on a span joint (covers 1.95 each way)', 'faces': TW_FACES, 'walk': WALK,
                         'note': 'the walk passes through in a tunnel; door on the town side',
                         'decor': [{'name': 'line_base', 'side': 'inside', 'at': g(1.2, -2.45, 0), 'facing': IN_}, {'name': 'tower_top', 'at': g(0, -0.6, 8.01), 'facing': UP}]}
M['gate_townwall_a'] = {'slot': 'line_gate', 'line': 'townwall', 'size': [5.0, 8.20], 'depth': 3.10, 'open': ['left', 'right'], 'opening': 2.60, 'clear_height': 2.60, 'faces': TW_FACES, 'walk': WALK,
                        'note': 'gatehouse: replaces two spans (5.0), not one; doors are inserts',
                        'decor': [{'name': 'gate', 'side': 'outside', 'at': g(0, 0.85, 0), 'facing': OUT_}, {'name': 'gate', 'side': 'inside', 'at': g(0, -2.25, 0), 'facing': IN_}]}
for st in ('t1',):
    M['gate_townwall_water_a'] = {'slot': 'line_gate', 'line': 'townwall', 'size': [7.5, 5.95], 'depth': TD, 'open': ['left', 'right'], 'opening': 5.0, 'clear_height': 2.0,
        'water_surface': -0.30, 'faces': TW_FACES, 'walk': WALK,
        'origin': 'on the run line over the river\'s centre line; replaces three spans (7.5) where the wall crosses a river 5.0 wide (banks at x = +-2.5)',
        'note': 'the wall on a stepped arch over the water, a grille part-raised in it'}
M['townwall_moat_edge_a'] = {'slot': 'ground_edge', 'edge': 'moat', 'size': [2.5, 0.64], 'open': ['left', 'right'], 'water_surface': -0.30,
    'origin': 'middle of the moat\'s edge line, at ground; the water on +Z (as banks)', 'note': 'stone revetment for either side of a moat'}
M['townwall_moat_edge_short_a'] = {'slot': 'ground_edge', 'edge': 'moat', 'size': [1.25, 0.64], 'open': ['left', 'right'], 'origin': 'as townwall_moat_edge_a'}
M['townwall_moat_edge_corner_a'] = dict({'slot': 'ground_edge_corner', 'edge': 'moat', 'size': [0.58, 0.64]}, **CORNER_BOTH)
M['gate_townwall_drawbridge_a'] = {'slot': 'line_insert', 'fits': 'gate_townwall_a', 'size': [2.6, 0.10], 'walkable': True,
    'origin': "the gate's origin and turn: hinged at the gatehouse's outer face (0.70 out), spanning a moat 5.0 wide that starts 1.25 out", 'note': 'down'}
M['gate_townwall_drawbridge_up_a'] = {'slot': 'line_insert', 'fits': 'gate_townwall_a', 'size': [2.6, 5.70], 'origin': "the gate's origin and turn", 'note': 'raised against the gate'}
M['gate_townwall_doors_a'] = {'slot': 'line_insert', 'fits': 'gate_townwall_a', 'origin': 'the gate\'s origin', 'note': 'closed'}
M['townwall_stair_l'] = {'slot': 'line_stair', 'line': 'townwall', 'size': [7.5, 4.20], 'risers': 29, 'riser': 0.152, 'going': round(6.70 / 29, 3), 'width': 1.15, 'landing': 4.40,
                         'origin': 'on the run line at the middle of three spans; the stair stands against the town-side face (+Z), 1.15 deep',
                         'rises_toward': [1, 0, 0], 'note': 'left as seen from outside: climbs toward +X to a landing at 4.40 (x 2.95..3.75) over the walk kerb; one 0.20 step down onto the walk',
                         'decor': [{'name': 'stair_foot', 'at': g(-3.95, -2.2, 0), 'facing': [-1, 0, 0]}]}
M['townwall_stair_r'] = dict(M['townwall_stair_l'], rises_toward=[-1, 0, 0], note='right as seen from outside: climbs toward -X to a landing at 4.40 (x -3.75..-2.95) over the walk kerb; one 0.20 step down onto the walk',
                             decor=[{'name': 'stair_foot', 'at': g(3.95, -2.2, 0), 'facing': [1, 0, 0]}])
RUIN_NOTE = {'a': 'high: broken top 3.55-4.60, ends at 4.20', 'b': 'middle: broken top 2.75-3.55, ends at 3.20', 'c': 'low: broken top 2.00-2.75, ends at 2.40'}
for v in 'abc':
    M[f'townwall_span_ruin_{v}'] = span('townwall', 2.5, max(max(sg[2:]) for sg in RUIN_SEGS[v]), TD, {'outside': 'face (-Z)', 'inside': 'face (+Z)'}, base(0.12, -1.72),
        state='ruin', note=RUIN_NOTE[v] + '; no walk, parapet or merlons. A run steps down a > b > c toward a breach, either way',
        **({'variant_of': 'townwall_span_ruin_a'} if v != 'a' else {}))
M['townwall_end_ruin_a'] = {'slot': 'line_end', 'line': 'townwall', 'size': [0.90, 4.00], 'state': 'ruin', 'origin': 'the run end on the outer line; symmetric, closes either side of a breach',
                            'faces': TW_FACES, 'note': 'broken end: toothed leaves, rubble core, spill at the foot (townwall_end_a is the built end)'}
M['townwall_tower_ruin_a'] = {'slot': 'line_tower', 'line': 'townwall', 'size': [3.90, 5.10], 'state': 'ruin', 'origin': 'as townwall_tower_a: on the run line, centred on a span joint (covers 1.95 each way)',
                              'faces': TW_FACES, 'note': 'broken off at half height, an open shell: no walk through it, the town-side door a ragged gap; fallen stones round the foot',
                              'decor': [{'name': 'line_base', 'side': 'inside', 'at': g(0, -2.45, 0), 'facing': IN_}]}
M['gate_bricked_a'] = {'slot': 'line_gate', 'line': 'townwall', 'size': [5.0, 8.20], 'depth': 3.10, 'open': ['left', 'right'], 'opening': 0.0, 'state': 'blocked', 'faces': TW_FACES, 'walk': WALK,
                       'variant_of': 'gate_townwall_a',
                       'note': 'gate_townwall_a with its arch walled up in rough rubble on both faces: no passage, takes no doors. Replaces two spans (5.0) like the gate'}
M['gate_townwall_doors_open_a'] = {'slot': 'line_insert', 'fits': 'gate_townwall_a', 'origin': 'the gate\'s origin', 'note': 'open, leaves against the passage walls'}

# lane arch (request gate_arch_lane_a): two-sided, the same face front and back
def lane_decor(r, h, key_z, D=0.9, piers=False):
    yo, yi, x = (0.15 if piers else 0.05), -D - (0.15 if piers else 0.05), (r + h) / 2
    d = []
    for side, y, f in (('outside', yo, OUT_), ('inside', yi, IN_)):
        d += [{'name': 'beside_door', 'side': side, 'at': g(-x, y, 0.0), 'facing': f}, {'name': 'beside_door', 'side': side, 'at': g(x, y, 0.0), 'facing': f},
              {'name': 'over_door_lamp', 'side': side, 'at': g(0.0, 0.08 if y > 0 else -D - 0.08, key_z), 'facing': f}]
    return d
LANE_NOTE = 'masonry arch over a lane mouth, no house on it; two-sided'
M['gate_arch_lane_a'] = {'slot': 'line_gate', 'line': 'lane_arch', 'size': [5.0, 4.60], 'depth': 0.9, 'open': ['left', 'right'], 'opening': 3.6, 'clear_height': 3.2, 'faces': 'two-sided',
    'origin': 'bottom centre of the outer face; the ends (x = +-2.5) butt against the house walls either side of the lane',
    'note': LANE_NOTE + ': its ends butt against the two house walls, which read as its piers', 'decor': lane_decor(1.8, 2.5, 3.45)}
M['gate_arch_lane_piers_a'] = {'slot': 'line_gate', 'line': 'lane_arch', 'variant_of': 'gate_arch_lane_a', 'size': [5.0, 5.30], 'depth': 1.2, 'open': [], 'opening': 3.6, 'clear_height': 3.2, 'faces': 'two-sided',
    'origin': 'bottom centre of the outer face (the piers stand 0.15 proud of it)',
    'note': 'the lane arch on its own two piers with ball finials: a free-standing gate at a stair head or terrace edge', 'decor': lane_decor(1.8, 2.5, 3.45, piers=True)}
M['gate_arch_lane_narrow_a'] = {'slot': 'line_gate', 'line': 'lane_arch', 'variant_of': 'gate_arch_lane_a', 'size': [2.5, 3.85], 'depth': 0.9, 'open': ['left', 'right'], 'opening': 1.8, 'clear_height': 2.8, 'faces': 'two-sided',
    'origin': 'bottom centre of the outer face; the ends (x = +-1.25) butt against the walls either side',
    'note': LANE_NOTE + ', narrow: for stair heads', 'decor': lane_decor(0.9, 1.25, 3.0)}
# the lane arch as slices (kit 1.5): any lane width = l + n x mid + r; the one-piece arches above are assemblies
def lane_slice_decor(x, D, piers):
    yo, yi = (0.15 if piers else 0.05), -D - (0.15 if piers else 0.05)
    return [{'name': 'beside_door', 'side': 'outside', 'at': g(x, yo, 0.0), 'facing': OUT_}, {'name': 'beside_door', 'side': 'inside', 'at': g(x, yi, 0.0), 'facing': IN_}]
for nm, (W, r, sp, rg, tp, nv), mod, op in (('gate_arch_lane', LANE_WIDE, 2.5, 'gate_arch_lane_a'), ('gate_arch_lane_narrow', LANE_NARROW, 1.25, 'gate_arch_lane_narrow_a')):
    h, H = W / 2, tp + 0.30
    common = {'slot': 'line_gate', 'line': 'lane_arch', 'depth': 0.9, 'clear_height': round(sp + r, 2), 'faces': 'two-sided'}
    for pr in ((False, True) if nm == 'gate_arch_lane' else (False,)):
        tag = '_piers' if pr else ''
        for side, sx in (('l', -1), ('r', 1)):
            M[f'{nm}{tag}_{side}'] = dict(common, **slice_meta(side, nm, h, mod), size=[h, H + (0.70 if pr else 0.0)], depth=1.2 if pr else 0.9,
                open=['right' if side == 'l' else 'left'] if pr else ['left', 'right'],
                origin=f'bottom centre of its run on the outer face; the {"pier" if pr else "open end, against a house wall,"} is at x = {sx * h / 2:+.3g}, the crown seam at x = {-sx * h / 2:+.3g}',
                note=f'the {"left" if side == "l" else "right"} end of a lane arch{" on its own pier with a ball finial" if pr else ""}: jamb, impost and a quarter of the ring (r {r}) up to the crown, ending in half the keystone. '
                     f'{nm}_l + {nm}_r alone is the round arch ({W:g} wide); add {nm}_mid_* between them for a wider lane (flat crown at {sp + r:.2f})',
                decor=lane_slice_decor(-sx * r / 2, 0.9, pr))
    for v, kw in (('mid_a', {}), ('key_a', {'key': True}), ('mid_b', {'worn': True})):
        if v == 'mid_b' and nm != 'gate_arch_lane': continue
        M[f'{nm}_{v}'] = dict(common, **slice_meta('key' if v.startswith('key') else 'mid', nm, mod, mod), size=[mod, H], open=['left', 'right'],
            origin='bottom centre of its run on the outer face (the lane runs under it)',
            note={'mid_a': f'one {mod:g} of the lane arch\'s flat crown: the ring as a jack arch of straight voussoirs at {sp + r:.2f}, the spandrel and the coping',
                  'key_a': 'the flat crown with a keystone at its centre: the middle mid of an odd count',
                  'mid_b': 'a worn mid: a voussoir fallen from each face, moss on the coping; mixes with any ends'}[v],
            **({'variant_of': f'{nm}_mid_a'} if v != 'mid_a' else {}),
            decor=([{'name': 'over_door_lamp', 'side': 'outside', 'at': g(0.0, 0.08, sp + r + rg), 'facing': OUT_}, {'name': 'over_door_lamp', 'side': 'inside', 'at': g(0.0, -0.98, sp + r + rg), 'facing': IN_}] if v == 'key_a' else []))
    M[op]['slice_set'] = nm; M[op]['assembly'] = assembly((f'{nm}_l', -h / 2), (f'{nm}_r', h / 2))
M['gate_arch_lane_piers_a']['slice_set'] = 'gate_arch_lane'
M['gate_arch_lane_piers_a']['assembly'] = assembly(('gate_arch_lane_piers_l', -1.25), ('gate_arch_lane_piers_r', 1.25))

M['gate_city_a'] = {'slot': 'line_gate', 'line': 'townwall_tall', 'size': [15.0, 14.0], 'depth': 8.0, 'open': ['left', 'right'], 'opening': 6.0, 'clear_height': 6.0,
    'faces': {'outside': 'drum towers, the arch, the crest (-Z)', 'inside': 'the room\'s three windows (+Z)'}, 'walk': CG_WALK,
    'origin': 'bottom centre of the outer face, on the run line (the tall wall\'s outer face); the towers stand 3.1 out on the field side, the block 4.9 in on the town side',
    'joins': {'line': 'townwall_tall', 'section': {'depth': CG_D, 'walk': CG_WALK, 'top': 11.0}, 'note': 'ends at x = +-7.5 carry the tall wall\'s section, open, for townwall_tall_* to butt against'},
    'note': 'city gatehouse over a 15-wide street: two drum towers (to 14.0), a round arch 6.0 wide and 7.0 to the crown, the portcullis hanging part-raised (6.0 clear under it), the room over the arch with a door from the walk on each side; replaces six spans of 2.5',
    'decor': [{'name': 'gate', 'side': 'outside', 'at': g(0, -0.85, 0), 'facing': OUT_}, {'name': 'gate', 'side': 'inside', 'at': g(0, -5.05, 0), 'facing': IN_},
              {'name': 'over_door_lamp', 'side': 'outside', 'at': g(-3.9, -0.94, 3.4), 'facing': OUT_}, {'name': 'over_door_lamp', 'side': 'outside', 'at': g(3.9, -0.94, 3.4), 'facing': OUT_},
              {'name': 'over_door_lamp', 'side': 'inside', 'at': g(-3.9, -4.96, 3.4), 'facing': IN_}, {'name': 'over_door_lamp', 'side': 'inside', 'at': g(3.9, -4.96, 3.4), 'facing': IN_}]}

# the city gate as slices (kit 1.5)
_cg_walk = {'line': 'townwall_tall', 'faces': M['gate_city_a']['faces'], 'walk': CG_WALK, 'clear_height': 6.0}
for side, sx in (('l', -1), ('r', 1)):
    M[f'gate_city_{side}'] = dict({'slot': 'line_gate', 'size': [7.5, 14.0], 'depth': 8.0, 'open': ['left', 'right'],
        'origin': f'bottom centre of its run on the run line (the tall wall\'s outer face); the wall stub\'s end is at x = {sx * 3.75:+.2f}, the arch\'s centre seam at x = {-sx * 3.75:+.2f}',
        'note': f'the {"left" if side == "l" else "right"} half of the city gatehouse: a drum tower, the tall wall\'s stub with a door from the walk into the room, half the block over a quarter of the arch (r 3.0, half the keystone) and half the portcullis. gate_city_l + gate_city_r + gate_city_crest_a = gate_city_a (less the room\'s middle window); add gate_city_mid_a / key_a for a street 6.0 + n x 2.5 wide',
        'joins': M['gate_city_a']['joins'],
        'decor': [{'name': 'over_door_lamp', 'side': 'outside', 'at': g(sx * 0.15, -0.94, 3.4), 'facing': OUT_},
                  {'name': 'over_door_lamp', 'side': 'inside', 'at': g(sx * 0.15, -4.96, 3.4), 'facing': IN_}]},
        **_cg_walk, **slice_meta(side, 'gate_city', 7.5))
for v, sl_ in (('mid_a', 'mid'), ('key_a', 'key')):
    M[f'gate_city_{v}'] = dict({'slot': 'line_gate', 'size': [2.5, 12.55], 'depth': 3.9, 'open': ['left', 'right'], 'opening': 2.5,
        'origin': 'bottom centre of its run on the run line; the block stands 1.0 to 4.9 behind it',
        'note': {'mid_a': '2.5 of the city gate\'s block over a flat crown at 7.0: straight voussoirs, the portcullis bars, the string course, a window of the room on the town side, battlements',
                 'key_a': 'the city gate\'s middle mid: the flat crown with a keystone and the crest panel over it'}[v],
        'decor': [{'name': 'gate', 'side': 'outside', 'at': g(0, -0.85, 0), 'facing': OUT_}, {'name': 'gate', 'side': 'inside', 'at': g(0, -5.05, 0), 'facing': IN_}],
        **({'variant_of': 'gate_city_mid_a'} if v == 'key_a' else {})}, **_cg_walk, **slice_meta(sl_, 'gate_city', 2.5))
M['gate_city_crest_a'] = {'slot': 'line_insert', 'fits': 'gate_city_l', 'size': [1.24, 1.55], 'origin': 'the gate\'s origin: at the seam of gate_city_l and _r (x = 0 of an l + r gate)',
    'note': 'the crest panel over the city gate\'s keystone, for a gate of l + r only (gate_city_key_a carries its own)'}
M['gate_city_a']['slice_set'] = 'gate_city'
# tall town wall (request townwall_tall_a): the section gate_city_a's ends carry
TT_FACES = {'outside': 'merlons with slits under the walk roof\'s eave (-Z)', 'inside': 'blind arches, the walk\'s posts and roof (+Z)'}
TT_WALKPT = lambda x=0.0: [{'name': 'walk', 'at': g(x, -1.6, TT_WALK), 'facing': UP}]
TT_JOIN = {'joins': {'piece': 'gate_city_a', 'note': 'same section as the city gate\'s ends (depth 3.0, walk 9.35): a run butts against them'}}
for v, note in (('a', 'put-log holes'), ('b', 'arrow slits in the face'), ('c', 'a drain spout from the walk, its stain')):
    M[f'townwall_tall_span_{v}'] = span('townwall_tall', 2.5, TT_TOP, TT_D, TT_FACES, base(0.12, -TT_D - 0.12) + TT_WALKPT(), walk=TT_WALK,
        note='the inner wall of a capital: a covered walk at 9.35 (merlons to 11.0 under a lean-to roof, a slit in each merlon), a blind arch on the town side; ' + note,
        **TT_JOIN, **({'variant_of': 'townwall_tall_span_a'} if v != 'a' else {}))
M['townwall_tall_span_short_a'] = span('townwall_tall', 1.25, TT_TOP, TT_D, TT_FACES, base(0.12, -TT_D - 0.12) + TT_WALKPT(), walk=TT_WALK, note='half span: one merlon, no arch', **TT_JOIN)
M['townwall_tall_end_a'] = {'slot': 'line_end', 'line': 'townwall_tall', 'size': [0.90, 12.42], 'origin': 'the run end on the outer line; symmetric', 'faces': TT_FACES, 'walk': TT_WALK,
                            'note': 'a quoined pier closing the run, a stone end wall shutting the walk under the roof'}
M['townwall_tall_corner_out_a'] = dict({'slot': 'line_corner', 'line': 'townwall_tall', 'size': [3.80, 13.95], 'faces': TT_FACES, 'walk': TT_WALK,
    'note': 'a square tower over the corner (0.4 proud of both outer faces, to 13.0 and crenellated); both walks enter it by doors',
    'decor': [{'name': 'tower_top', 'at': g(-1.5, -1.5, 13.10), 'facing': UP}]}, **CORNER_OUT)
M['townwall_tall_corner_in_a'] = dict({'slot': 'line_corner', 'line': 'townwall_tall', 'size': [3.12, TT_TOP], 'faces': TT_FACES, 'walk': TT_WALK,
    'note': 'fills the square behind both runs; the walk roofs meet in a valley', 'decor': [{'name': 'walk', 'at': g(-1.6, -1.6, TT_WALK), 'facing': UP}]}, **CORNER_IN)
M['townwall_tall_tower_a'] = {'slot': 'line_tower', 'line': 'townwall_tall', 'size': [4.40, 13.95], 'origin': 'on the run line, centred on a span joint (covers 2.2 each way)', 'faces': TT_FACES, 'walk': TT_WALK,
    'note': 'square, 1.6 out on the field side, to 13.0 and crenellated; the walk passes through by doors in its sides; a door at the foot on the town side',
    'decor': [{'name': 'line_base', 'side': 'inside', 'at': g(0, -TT_D - 0.52, 0), 'facing': IN_}, {'name': 'tower_top', 'at': g(0, -0.9, 13.10), 'facing': UP}]}

# the post and stair left out of townwall_tall_a (request townwall_tall_stair_a)
M['townwall_tall_post_a'] = {'slot': 'line_post', 'line': 'townwall_tall', 'size': [1.24, 8.86], 'origin': 'on the run line at a span joint', 'faces': 'outside only (a buttress)',
    'note': 'a two-stage buttress on the field face: 1.2 out to the string course at 4.4, 0.8 out above, dying into the face under the walk'}
TTS = {'slot': 'line_stair', 'line': 'townwall_tall', 'size': [7.5, TTS_H], 'depth': round(-TTS_OUT - TT_D, 2), 'risers': TTS_N, 'riser': round(TTS_H / TTS_N, 3),
       'going': round(6.45 / (TTS_N1 - 1), 3), 'width': round(TTS_MID - TTS_OUT, 2), 'landing': TTS_H, 'half_landing': round(TTS_H / TTS_N * TTS_N1, 2), 'walk': TT_WALK,
       'origin': 'on the run line at the middle of three spans; the stair stands against the town-side face (+Z), 2.4 deep', **TT_JOIN}
M['townwall_tall_stair_a'] = dict(TTS, rises_toward=[1, 0, 0],
    note='a dog-leg: the outer flight climbs toward +X to a half landing at x 2.70..3.75, the flight against the wall climbs back toward -X to a landing at 9.55 (x -3.66..-2.59, between two of the frame\'s posts) over the kerb; one 0.20 step down onto the walk',
    decor=[{'name': 'stair_foot', 'at': g(-3.95, -4.75, 0), 'facing': [-1, 0, 0]}, {'name': 'walk', 'at': g(-3.12, -1.6, TT_WALK), 'facing': UP}])
M['townwall_tall_stair_b'] = dict(TTS, rises_toward=[-1, 0, 0], variant_of='townwall_tall_stair_a',
    note='the mirror of townwall_tall_stair_a: the outer flight climbs toward -X, the flight against the wall back toward +X to the landing at x 2.59..3.66',
    decor=[{'name': 'stair_foot', 'at': g(3.95, -4.75, 0), 'facing': [1, 0, 0]}, {'name': 'walk', 'at': g(3.12, -1.6, TT_WALK), 'facing': UP}])

# ---- snow: the top surfaces a winter pass may cap (snow_cap_a), in the piece's frame
# (glTF, y up): `at` the centre of the surface, `size` its extent in x and z.
def snow(x, y, z, sx, sz): return {'at': g(x, y, z), 'size': [round(sx, 3), round(sz, 3)]}
for k, m in M.items():
    L_ = (m.get('size') or [2.5])[0]
    if k.startswith('fence_span') or k.startswith('fence_rail_span'):
        top = 0.93 if 'rail' in k else 0.88
        m['snow'] = [snow(0, -0.045 if 'rail' in k else -0.06, top, L_, 0.06)]
    elif k in ('fence_post_a', 'fence_end_a', 'fence_rail_post_a', 'fence_rail_end_a'):
        m['snow'] = [snow(0, -0.13, (m['size'][1]) - 0.08, 0.2, 0.2)]
    elif k in ('fence_corner_a', 'fence_rail_corner_a'):
        m['snow'] = [snow(-0.10, -0.10, m['size'][1] - 0.08, 0.26, 0.26)]
    elif k.startswith('fence_bollard_chain'):
        x_ = {'fence_bollard_chain_a': -1.10, 'fence_bollard_chain_short_a': -0.475, 'fence_bollard_chain_end_a': 0.15}.get(k, -0.135)
        m['snow'] = [snow(x_, -0.135 if 'corner' in k else BC_Y, 0.85, 0.30, 0.30)]
    elif k.startswith('hurdle_span'): m['snow'] = [snow(0, HYC, 0.98, L_ - 0.06, 0.09)]
    elif k in ('hurdle_post_a', 'hurdle_end_a'): m['snow'] = [snow(0, HYC, m['size'][1], 0.10, 0.10)]
    elif k == 'hurdle_corner_a': m['snow'] = [snow(HYC, HYC, 1.18, 0.10, 0.10)]
    elif k == 'fence_iron_span_a': m['snow'] = [snow(0, -IK / 2, 0.27, L_, IK - 0.06)]
    elif k == 'gate_iron_a': m['snow'] = [snow(-1.05, IY, 1.55, 0.5, 0.5), snow(1.05, IY, 1.55, 0.5, 0.5)]
    elif k.startswith('lowwall_span'):
        m['snow'] = [snow(0, -0.225, 1.01, L_, 0.50)]
    elif k == 'lowwall_post_a': m['snow'] = [snow(0, -0.225, 1.30, 0.70, 0.70)]
    elif k == 'lowwall_end_a': m['snow'] = [snow(0, -0.225, 1.08, 0.66, 0.66)]
    elif k == 'lowwall_corner_a': m['snow'] = [snow(-0.225, -0.225, 1.05, 0.59, 0.59)]
    elif k == 'lowwall_joint_a': m['snow'] = [snow(0, -0.225, 1.08, 0.80, 0.73)]
    elif k == 'lowwall_joint_b': m['snow'] = [snow(0, -0.225, 1.08, 1.00, 0.85)]
    elif k == 'gate_lowwall_a': m['snow'] = [snow(-1.0, -0.225, 1.35, 0.6, 0.6), snow(1.0, -0.225, 1.35, 0.6, 0.6)]
    elif k.startswith('drystone_wall'):
        if 'collapsed' in k: pass
        elif 'tumbled' in k: m['snow'] = [snow(0, -DS_D / 2, 0.56, L_, 0.50)]
        elif 'gap' in k: m['snow'] = [snow(-1.07, -DS_D / 2, 0.98, 0.36, 0.48), snow(1.07, -DS_D / 2, 0.98, 0.36, 0.48)]
        elif 'corner' in k: m['snow'] = [snow(-0.33, -0.33, 1.04, 0.56, 0.52)]
        elif 'end' in k: m['snow'] = [snow(0, -DS_D / 2, 1.06, 0.56, 0.50)]
        else: m['snow'] = [snow(0, -DS_D / 2, 1.00, L_, 0.48)]
    elif k.startswith('hedge_span'): m['snow'] = [snow(0, -0.40, 1.30, L_, 0.64)]
    elif k == 'hedge_post_a': m['snow'] = [snow(0, -0.41, 2.06, 0.40, 0.40)]
    elif k == 'hedge_end_a': m['snow'] = [snow(0, -0.40, 1.30, 0.68, 0.68)]
    elif k == 'hedge_corner_a': m['snow'] = [snow(-0.40, -0.40, 1.30, 0.76, 0.76)]
    elif k == 'hedge_joint_a': m['snow'] = [snow(0, -0.40, 1.40, 0.76, 0.94)]
    elif k == 'hedge_joint_b': m['snow'] = [snow(0, -0.40, 1.40, 1.04, 1.08)]
    elif k.startswith('townwall_span') and '_t' not in k:
        sn = [snow(0, -0.20, 5.03, L_, 0.46), snow(0, -1.0, WALK, L_, 1.2)]
        for kk in range(round(L_ / 1.25)):
            sn.append(snow(-L_ / 2 + 0.625 + 1.25 * kk, -0.20, 5.95, 0.74, 0.46))
        m['snow'] = sn
    elif k == 'townwall_end_a': m['snow'] = [snow(0, -0.15, 5.85, 0.9, 0.6)]
    elif k == 'townwall_tower_a': m['snow'] = [snow(0, -0.6, 8.01, 3.6, 3.4)]
    elif k == 'gate_townwall_a': m['snow'] = [snow(0, -0.7, 7.51, 5.0, 2.8)]
    elif k == 'gate_city_a': m['snow'] = [snow(0, -2.95, CG_TOP + 0.10, 8.4, 3.9), snow(-5.2, 0.8, 12.90, 3.8, 3.8), snow(5.2, 0.8, 12.90, 3.8, 3.8),
                                          snow(-5.9, -1.7, CG_WALK, 3.2, 2.6), snow(5.9, -1.7, CG_WALK, 3.2, 2.6)]
    elif k.startswith('gate_arch_lane'): m['snow'] = [snow(0, -0.45, 3.70 if 'narrow' in k else 4.45, L_, 0.9)]
    elif k == 'townwall_corner_in_a': m['snow'] = [snow(-1.0, -1.0, WALK, 1.2, 1.2)]
    elif k.startswith('townwall_tall_stair'):
        sx = 1 if k.endswith('_a') else -1
        m['snow'] = [snow(sx * 3.12, -TT_D - 0.70, TTS_H, 1.07, 1.40)]
    elif k in ('townwall_tall_tower_a', 'townwall_tall_corner_out_a'):
        cx, cy, w, d = (0, -0.9, 4.4, 5.0) if 'tower' in k else (-1.5, -1.5, 3.8, 3.8)
        m['snow'] = [snow(cx, cy, 13.10, w, d)]

exec(open(os.path.join(HERE, 'castle.py')).read())   # the castle's curtain, hoarding, portcullis, barbican and round towers
castle_line_meta(M)
exec(open(os.path.join(HERE, 'wallhouse.py')).read())   # houses against the town wall, and its footings
wallhouse_meta(M)

def layer(name, m, lo, hi):
    """kit.json `layer`: the town wall's own pieces (spans, posts, corners, ends, towers, gatehouses, stairs) are
    one structure from the ground to the wall walk, `whole`; fences, hedges, low walls, gate leaves, moat edges `ground`."""
    if name in CASTLE_LINE_LAYER: return CASTLE_LINE_LAYER[name]
    if name.startswith('gate_arch_lane'): return 'whole'   # a lane arch: ground to coping, one structure
    if name.startswith('gate_city'): return 'whole'       # the city gatehouse, like gate_townwall_a
    if name.startswith(('townwall_', 'gate_townwall')) and m.get('slot') not in ('line_insert', 'ground_edge', 'ground_edge_corner'): return 'whole'
    return 'ground'

if __name__ == '__main__':
    run('lines', build, META, layer=layer)
    # The lane arches can hide a hero walking under or behind them (request: `occludes`). Lines pieces are
    # otherwise cut by layer, so only these are flagged, after run() has written kit.json.
    kp = os.path.join(kitlib.OUT, 'kit.json'); km = json.load(open(kp))
    for nm in [k for k in km['pieces'] if k.startswith('gate_arch_lane')]:
        if nm in km['pieces']: km['pieces'][nm]['occludes'] = True
    json.dump(km, open(kp, 'w'), indent=1)
