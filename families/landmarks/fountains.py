# Fountains at the scale of a square: centrepieces 3 x 3 cells, a wall fountain against a house front, a horse
# trough fountain. Executed by families/landmarks/build.py into its own namespace (it uses that file's parts and
# materials), kept apart so other work on build.py doesn't collide with it.
#
# A big fountain is parts at one origin: a basin (its rim, its plinth steps and the water it holds) and a centre that
# stands in it (a tiered column with a statue, or a group of spouting figures), plus spout figures on the basin's
# `spout` points. Any centre goes in either basin. The basin's water is a region in kit.json (`water`, inland, at the
# basin's own surface height), drawn by the renderer like every inland water, so it joins the kit's ponds and streams;
# the small water held up in bowls is painted in the mesh. Falling water is a sheet of the ground family's falls
# drawing with light streaks that `pour` down it (CONVENTIONS "Motion").
MATS.update({'stone.211': 'ground/square_strip', 'stone.301': 'props/stone_dressed', 'shallows.222': 'ground/falls', 'bone.201': 'ground/foam',
             'shallows.601': None})
TILE_FOR['stone.211'] = 2.5
F_ASH, F_PALE, F_CARVE, F_FALL, F_FOAM, F_POOL = 'stone.001', 'stone.211', 'stone.301', 'shallows.222', 'bone.201', 'shallows.601'
FOUNTAIN_LOOPS = {}                                   # piece -> its pour specs, gathered as the falls are built
FOUNTAIN_WATER = {}                                   # piece -> its water regions (glTF)
_C8 = math.cos(math.pi / 8)

def fn_blob(mat, c, r, sq=1.0, n=9, seed=1):
    """A small irregular lump (a head, a fist, a fish's head)."""
    R = random.Random(seed); pts = []
    for zz, rr in ((-0.6, 0.8), (0.0, 1.0), (0.6, 0.8)):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (zz > 0)) / n; k = r * rr * (0.88 + 0.24 * R.random())
            pts.append((c[0] + k * math.cos(a), c[1] + k * math.sin(a), c[2] + zz * r * sq))
    return hull(mat, pts + [(c[0], c[1], c[2] - r * sq), (c[0], c[1], c[2] + r * sq)])

def fn_poly(r_apothem, n, rot=0.0):
    """A regular n-gon's corners by its apothem, its flats facing the axes when rot is 0 (n divisible by 4)."""
    rc = r_apothem / math.cos(math.pi / n)
    return [(rc * math.cos(math.pi / n + 2 * math.pi * k / n + rot), rc * math.sin(math.pi / n + 2 * math.pi * k / n + rot)) for k in range(n)]

def fn_region(pts, y, depth=0.45):
    """A water region in the glTF frame from Blender (x, y) points."""
    return {'poly': [[round(x, 3), round(-y, 3)] for x, y in pts], 'y': round(y, 3), 'inland': True, 'depth': depth}

def fn_fall(name, c, face, w, z0, z1, seed, t=0.04, period=0.22, speed=1.4, streaks=True):
    """A sheet of falling water on one axis face: c its centre (x, y), face one of '+x' '-x' '+y' '-y' (the side the
    camera sees streaks on), w wide, from z1 down to z0. Light streaks a hair in front of it pour down; their spec is
    recorded for the piece. Returns the parts."""
    nx, ny = {'+x': (1, 0), '-x': (-1, 0), '+y': (0, 1), '-y': (0, -1)}[face]
    ux, uy = -ny, nx
    def box(u0, u1, n0, n1, za, zb, mat):
        xs = [c[0] + ux * u + nx * n for u in (u0, u1) for n in (n0, n1)]; ys = [c[1] + uy * u + ny * n for u in (u0, u1) for n in (n0, n1)]
        return (mat, (min(xs), min(ys), za), (max(xs), max(ys), zb), 'z')
    ps = [box(-w / 2, w / 2, -t, 0.0, z0 - 0.02, z1, F_FALL)]
    if not streaks: return ps
    R = random.Random(seed); u = -w / 2 + R.uniform(0.0, 0.03)
    while u < w / 2 - 0.04:
        sw = R.uniform(0.04, 0.06); o = R.uniform(0.0, period); L = R.uniform(0.06, 0.12)
        z = z0 + o - period
        while z < z1 - L:
            ps.append(box(u, min(u + sw, w / 2), 0.005, 0.013, max(z, z0 - period), z + L, F_FOAM))
            z += period
        u += sw + R.uniform(0.05, 0.09)
    xs = [c[0] + ux * u_ + nx * n for u_ in (-w / 2 - 0.02, w / 2 + 0.02) for n in (0.003, 0.016)]
    ys = [c[1] + uy * u_ + ny * n for u_ in (-w / 2 - 0.02, w / 2 + 0.02) for n in (0.003, 0.016)]
    lo, hi = g(min(xs), max(ys), z0 - period - 0.02), g(max(xs), min(ys), z1 + 0.02)
    FOUNTAIN_LOOPS.setdefault(name, []).append({'kind': 'pour', 'box': [round(min(a, b), 3) for a, b in zip(lo, hi)] + [round(max(a, b), 3) for a, b in zip(lo, hi)],
                                                'dir': [0, -1, 0], 'speed': speed, 'period': period})
    return ps

def fn_jet(p0, v, drop, w=0.06, n=7):
    """A spouting jet: a parabola from p0 leaving along v (dx, dy, dz per unit t), falling `drop` below p0 at its end,
    as a chain of short rods, light water."""
    # z(t) = z0 + vz t - k t^2 with z(1) = z0 - drop
    k = v[2] + drop
    pts = [(p0[0] + v[0] * t, p0[1] + v[1] * t, p0[2] + v[2] * t - k * t * t) for t in [i / n for i in range(n + 1)]]
    return [stick_(F_FALL, pts[i], pts[i + 1], w) for i in range(n)] + [lathe(F_FOAM, [(pts[-1][2] - 0.01, 0.10), (pts[-1][2] + 0.015, 0.07)], 7, c=(pts[-1][0], pts[-1][1], 0), grain=0)]

# ---------------------------------------------------------------- basins, 3 x 3 cells (7.5), origin at their centre
FB_WATER = 0.55            # the basins' water surface
FB_FLOOR = 0.16            # the basin floor a centre stands on
def basin_octagon():
    """An octagonal basin 6.5 across the flats on a plinth step 7.2 across: a rim wall to seat height (0.62) under a
    pale coping, the coping's stones of their own lengths (one chipped, one sunk a little), moss at the plinth's foot on
    the north and west, water at 0.55."""
    R = random.Random(5)
    ps = [lathe(F_ASH, [(0.0, 3.60 / _C8), (0.16, 3.60 / _C8)], 8, rot=22.5, grain=0),
          lathe(F_ASH, [(0.10, 2.95 / _C8), (FB_FLOOR, 2.95 / _C8)], 8, rot=22.5, grain=0)]                 # the floor (under the water)
    ps += ring(F_ASH, [(0.16, 3.25 / _C8), (0.62, 3.25 / _C8)], 0.34 / _C8, 8, rot=0, grain=0)            # the rim wall
    for k in range(8):                                                                                     # the coping, stone by stone
        a0, a1 = math.radians(-22.5 + 45 * k), math.radians(22.5 + 45 * k)
        cuts = [0.0, 1.0] if k in (1, 4, 6) else [0.0, R.uniform(0.35, 0.65), 1.0]
        for j in range(len(cuts) - 1):
            b0, b1 = a0 + (a1 - a0) * cuts[j] + 0.004, a0 + (a1 - a0) * cuts[j + 1] - 0.004
            top = 0.72 - (0.02 if (k, j) in ((3, 0), (6, 0)) else 0.0)
            ro, ri = 3.31 / _C8, 2.88 / _C8
            pts = []
            for b in (b0, b1):
                # the corners of the octagon sit at the segment edges; points along a flat stay on the flat
                for rr in (ro, ri):
                    f = math.cos(math.radians(22.5)) / math.cos(b - math.radians(45 * k))
                    pts += [(rr * f * math.cos(b), rr * f * math.sin(b), 0.62), (rr * f * math.cos(b), rr * f * math.sin(b), top)]
            ps.append(hull(F_PALE, pts))
    for x, y, w, d in ((-1.4, 3.42, 0.9, 0.22), (-3.42, 0.8, 0.22, 1.1), (-3.0, 2.6, 0.5, 0.5), (2.2, 3.40, 0.4, 0.16)):
        ps.append(('pxy', 'pine.503', [(x - w / 2, y), (x - w / 4, y - d / 2), (x + w / 4, y - d / 2), (x + w / 2, y), (x + w / 4, y + d / 2), (x - w / 4, y + d / 2)], 0.0, 0.17))
    return ps

def basin_round():
    """A round basin 6.4 across on two plinth steps, a lower rim (0.50) under a broad rounded coping, and four pale
    pedestals on the rim at the diagonals for spout figures."""
    ps = [lathe(F_ASH, [(0.0, 3.66), (0.12, 3.66)], 24, grain=0), lathe(F_ASH, [(0.10, 3.42), (0.26, 3.42)], 24, grain=0),
          lathe(F_ASH, [(0.10, 2.90), (FB_FLOOR, 2.90)], 24, grain=0)]
    ps += ring(F_ASH, [(0.26, 3.20), (0.50, 3.20)], 0.28, 24, grain=0)
    ps += ring(F_PALE, [(0.50, 3.24), (0.56, 3.27), (0.62, 3.20)], 0.38, 24, grain=0)
    for k in range(4):
        a = math.radians(45 + 90 * k); x, y = 3.04 * math.cos(a), 3.04 * math.sin(a)
        ps += [lathe(F_ASH, [(0.60, 0.36), (0.66, 0.36)], 8, c=(x, y, 0), rot=22.5 + 45 * k, grain=0),
               lathe(F_PALE, [(0.66, 0.30), (0.96, 0.27)], 8, c=(x, y, 0), rot=22.5 + 45 * k, grain=0),
               lathe(F_ASH, [(0.96, 0.34), (1.04, 0.34)], 8, c=(x, y, 0), rot=22.5 + 45 * k, grain=0)]
    for x, y, w, d in ((3.55, -1.2, 0.18, 0.9), (0.6, -3.56, 1.0, 0.18), (-2.7, -2.5, 0.4, 0.4)):
        ps.append(('pxy', 'pine.503', [(x - w / 2, y), (x - w / 4, y - d / 2), (x + w / 4, y - d / 2), (x + w / 2, y), (x + w / 4, y + d / 2), (x - w / 4, y + d / 2)], 0.0, 0.13))
    return ps

# ---------------------------------------------------------------- centres (stand at a basin's origin)
def figure_pourer(z, seed=3):
    """A robed figure 1.6 tall, standing, an urn on her left shoulder tipped forward (+Y) and pouring; her right arm
    down at her side. In carved stone."""
    M = F_CARVE
    ps = [lathe(M, [(z, 0.30), (z + 0.55, 0.25), (z + 0.95, 0.19)], 9, sy=0.78, grain=3),              # the robe, falling to the plinth
          lathe(M, [(z + 0.93, 0.20), (z + 1.20, 0.22), (z + 1.33, 0.15)], 9, sy=0.70, grain=3),        # the body
          lathe(M, [(z + 1.31, 0.07), (z + 1.38, 0.07)], 7, grain=0),                                    # the neck
          fn_blob(M, (0.0, 0.01, z + 1.48), 0.12, sq=1.15, seed=seed),                                   # the head
          fn_blob(M, (0.0, -0.05, z + 1.52), 0.10, sq=0.9, seed=seed + 1),                               # its knot of hair, behind
          stick_(M, (0.21, 0.0, z + 1.26), (0.25, 0.03, z + 0.90), 0.10),                                # right arm down
          fn_blob(M, (0.25, 0.04, z + 0.86), 0.05, seed=seed + 2),
          stick_(M, (-0.21, 0.0, z + 1.26), (-0.27, 0.06, z + 1.48), 0.10),                             # left arm up to the urn
          hull(M, [(-0.32 + 0.11 * math.cos(a), 0.06 + 0.11 * math.sin(a), z + 1.40 + dz) for a in [k * math.pi / 4 for k in range(8)] for dz in (0.0, 0.22)]
               + [(-0.32, 0.22, z + 1.62)])]                                                             # the urn, tipped forward
    return ps

def centre_tiered():
    """A tiered centre: a moulded pedestal standing in the basin, a baluster shaft, a broad lower bowl (2.9 across) and
    a small upper bowl, each brimming and spilling through notches in its lip in arcs, and on top a robed figure pouring
    from an urn. 5.0 tall."""
    N = 'fountain_centre_tiered_a'
    ps = [lathe(F_ASH, [(0.10, 0.78), (0.70, 0.74)], 8, rot=22.5, grain=0), lathe(F_PALE, [(0.70, 0.82), (0.80, 0.82)], 8, rot=22.5, grain=0),
          lathe(F_CARVE, [(0.80, 0.34), (1.00, 0.26), (1.20, 0.34), (1.45, 0.22), (1.62, 0.36)], 10, grain=3)]
    # the lower bowl: a shallow cup with a rolled lip, water brimming in it
    ps += [lathe(F_CARVE, [(1.50, 0.40), (1.72, 1.20), (1.80, 1.40)], 16, grain=0)] + ring(F_CARVE, [(1.78, 1.46), (1.92, 1.46)], 0.10, 16, grain=0)
    for k in range(8):                                  # spills over the lip through eight notches, arcing out to the basin
        a = math.radians(22.5 + 45 * k); ca, sa = math.cos(a), math.sin(a)
        ps += fn_jet((1.44 * ca, 1.44 * sa, 1.89), (0.55 * ca, 0.55 * sa, 0.10), 1.89 - FB_WATER, w=0.09, n=6)
    # the upper shaft and bowl
    ps += [lathe(F_CARVE, [(1.92, 0.24), (2.20, 0.16), (2.55, 0.20), (2.70, 0.30)], 10, grain=3),
           lathe(F_CARVE, [(2.66, 0.26), (2.86, 0.70), (2.90, 0.74)], 12, grain=0)] + ring(F_CARVE, [(2.88, 0.80), (2.98, 0.80)], 0.08, 12, grain=0)
    circle = lambda r, n: [(r * math.cos(2 * math.pi * (k + 0.5) / n), r * math.sin(2 * math.pi * (k + 0.5) / n)) for k in range(n)]
    FOUNTAIN_WATER[N] = [fn_region(circle(1.37, 16), 1.88, 0.3), fn_region(circle(0.72, 12), 2.95, 0.2)]
    for k in range(4):                                  # the upper bowl spills the same way into the lower
        a = math.radians(45 + 90 * k); ca, sa = math.cos(a), math.sin(a)
        ps += fn_jet((0.78 * ca, 0.78 * sa, 2.97), (0.30 * ca, 0.30 * sa, 0.06), 2.97 - 1.88, w=0.07, n=5)
    # the figure's plinth and the figure, her urn pouring into the upper bowl
    ps += [lathe(F_ASH, [(2.96, 0.24), (3.20, 0.22)], 8, rot=22.5, grain=0), lathe(F_PALE, [(3.20, 0.28), (3.26, 0.28)], 8, rot=22.5, grain=0)]
    ps += figure_pourer(3.26)
    ps += fn_jet((-0.32, 0.30, 4.74), (0.02, 0.20, 0.06), 1.78, w=0.05, n=6)
    return ps

def centre_figures():
    """A group of spouting figures on a rock: a heap of rough boulders standing out of the water, three fish arched
    over it spouting up and out, and on its top a boy holding up a great fish that spouts high. 3.9 tall."""
    N = 'fountain_centre_figures_a'; M = F_CARVE; R = random.Random(9); ps = []
    for x, y, z, r in ((0.0, 0.0, 0.40, 0.95), (0.55, 0.40, 0.35, 0.60), (-0.60, 0.30, 0.30, 0.55), (0.10, -0.62, 0.30, 0.58), (0.05, 0.05, 1.10, 0.62), (-0.15, 0.10, 1.55, 0.40)):
        pts = []
        for k in range(9):
            a = 2 * math.pi * (k + R.random() * 0.4) / 9; f = 0.85 + 0.3 * R.random()
            pts += [(x + r * f * math.cos(a), y + r * f * math.sin(a), max(FB_FLOOR, z - r * 0.7)), (x + 0.7 * r * f * math.cos(a + 0.2), y + 0.7 * r * f * math.sin(a + 0.2), z + r * 0.45)]
        ps.append(hull('stone.501', pts + [(x, y, z + r * 0.62)]))
    ps += [('pxy', 'pine.503', [(0.5, 0.6), (0.8, 0.5), (0.9, 0.8), (0.6, 0.95)], FB_WATER - 0.05, FB_WATER + 0.06)]
    # three fish arched over the rock's flanks, heads down, tails up, each spouting a jet out over the basin
    for k, a_deg in enumerate((90, 210, 330)):
        a = math.radians(a_deg); ca, sa = math.cos(a), math.sin(a)
        P_ = lambda r, z: (r * ca, r * sa, z)
        ps += [stick_(M, P_(0.55, 1.15), P_(0.85, 0.95), 0.22), stick_(M, P_(0.85, 0.95), P_(1.02, 0.70), 0.20),
               fn_blob(M, P_(1.08, 0.66), 0.15, sq=0.9, seed=40 + k),
               stick_(M, P_(0.55, 1.15), P_(0.40, 1.42), 0.14),
               hull(M, [P_(0.38, 1.40), (0.40 * ca - 0.16 * sa, 0.40 * sa + 0.16 * ca, 1.62), (0.40 * ca + 0.16 * sa, 0.40 * sa - 0.16 * ca, 1.62), P_(0.30, 1.50), P_(0.45, 1.50)])]
        ps += fn_jet(P_(1.20, 0.68), (ca * 1.10, sa * 1.10, 0.45), 0.68 - FB_WATER + 0.55, w=0.06)
    # the boy on top: legs astride, arms up holding a fish head-up, its mouth spouting a tall jet
    z = 1.90
    ps += [stick_(M, (-0.10, 0.0, z), (-0.06, 0.0, z + 0.42), 0.10), stick_(M, (0.10, 0.0, z), (0.06, 0.0, z + 0.42), 0.10),
           lathe(M, [(z + 0.40, 0.14), (z + 0.70, 0.13), (z + 0.80, 0.10)], 8, sy=0.75, grain=3),
           fn_blob(M, (0.0, 0.0, z + 0.92), 0.11, sq=1.1, seed=51),
           stick_(M, (-0.13, 0.0, z + 0.74), (-0.10, 0.02, z + 1.05), 0.07), stick_(M, (0.13, 0.0, z + 0.74), (0.10, 0.02, z + 1.05), 0.07),
           stick_(M, (0.0, 0.05, z + 0.90), (0.0, 0.07, z + 1.35), 0.16), fn_blob(M, (0.0, 0.07, z + 1.38), 0.10, seed=52),
           hull(M, [(0.0, 0.03, z + 0.86), (-0.12, 0.05, z + 0.72), (0.12, 0.05, z + 0.72), (0.0, 0.10, z + 0.80)])]
    ps += fn_jet((0.0, 0.08, z + 1.46), (0.0, 0.0, 0.35), -0.20, w=0.07, n=4)
    ps += [lathe(F_FALL, [(z + 1.70, 0.05), (z + 1.80, 0.12), (z + 1.86, 0.06)], 7, c=(0.0, 0.08, 0), grain=0)]
    ps += [lathe(F_FOAM, [(FB_WATER - 0.01, 0.55), (FB_WATER + 0.02, 0.45)], 9, c=(0.1, 0.5, 0), grain=0)]
    return ps

def spout_fish():
    """A spout figure for a basin's `spout` point: a carved fish standing on its head on a small block, tail curled up,
    spouting a jet that arcs 1.6 out over the basin (+Y, -Z in glTF) and falls to the water 0.5 under its foot."""
    M = F_CARVE
    ps = [(F_PALE, (-0.18, -0.18, 0.0), (0.18, 0.18, 0.08), None),
          stick_(M, (0.0, 0.02, 0.06), (0.0, 0.05, 0.34), 0.24), stick_(M, (0.0, 0.05, 0.34), (0.0, -0.05, 0.60), 0.20),
          stick_(M, (0.0, -0.05, 0.60), (0.0, -0.18, 0.74), 0.12),
          hull(M, [(0.0, -0.17, 0.72), (-0.18, -0.30, 0.88), (0.18, -0.30, 0.88), (0.0, -0.22, 0.80), (-0.04, -0.14, 0.70), (0.04, -0.14, 0.70)]),
          fn_blob(M, (0.0, 0.10, 0.14), 0.15, sq=0.9, seed=61)]
    ps += fn_jet((0.0, 0.22, 0.14), (0.0, 1.55, 0.42), 0.14 + 0.45, w=0.06)
    return ps

# ---------------------------------------------------------------- a wall fountain against a house front
# Origin: the wall's outer face at ground, at the middle of the fountain; it stands out along +Y (-Z in glTF).
FW_WATER = 0.56
def wall_fountain(wide):
    """A dressed stone front against the wall, pilasters and an entablature, an arched niche, a mask spouting into a
    half-round (or long) basin, a step in front. wide: two bays, three masks, a long trough and a pediment."""
    N = 'fountain_wall_b' if wide else 'fountain_wall_a'
    W = 2.30 if wide else 1.10                      # half width of the front
    ps = [(F_ASH, (-W, 0.01, 0.0), (W, 0.28, 2.46), 'z'),                                         # the back slab
          (F_ASH, (-W - 0.06, 0.01, 0.0), (W + 0.06, 0.34, 0.22), None)]                           # its plinth
    for x in ((-W + 0.12, W - 0.12) if not wide else (-W + 0.12, -0.78, 0.78, W - 0.12)):       # pilasters with caps
        ps += [(F_PALE, (x - 0.13, 0.20, 0.22), (x + 0.13, 0.40, 2.30), 'z'), (F_ASH, (x - 0.17, 0.18, 2.24), (x + 0.17, 0.44, 2.38), None)]
    ps += [(F_ASH, (-W - 0.10, 0.01, 2.38), (W + 0.10, 0.46, 2.58), 'x'), (F_PALE, (-W - 0.14, 0.01, 2.58), (W + 0.14, 0.52, 2.68), 'x')]   # entablature, cornice
    if wide:   # a pediment
        ps.append(('pxz', F_ASH, [(-W - 0.06, 2.68), (W + 0.06, 2.68), (0.0, 3.40)], 0.01, 0.40))
        ps.append(('pxz', F_PALE, [(-W - 0.16, 2.66), (-W + 0.06, 2.66), (0.0, 3.40), (0.0, 3.52)], 0.01, 0.46))
        ps.append(('pxz', F_PALE, [(W - 0.06, 2.66), (W + 0.16, 2.66), (0.0, 3.52), (0.0, 3.40)], 0.01, 0.46))
        ps.append(fn_blob(F_CARVE, (0.0, 0.42, 2.98), 0.14, sq=1.0, seed=71))
    else:      # a lunette over the cornice
        ps.append(('pxz', F_ASH, [(-0.70 * math.cos(math.radians(a)), 2.68 + 0.70 * math.sin(math.radians(a))) for a in range(0, 181, 30)], 0.01, 0.40))
        ps.append(('pxz', F_PALE, [(-0.84 * math.cos(math.radians(a)), 2.66 + 0.84 * math.sin(math.radians(a))) for a in range(0, 181, 30)], 0.02, 0.30))
        ps.append(fn_blob(F_CARVE, (0.0, 0.42, 2.95), 0.13, seed=72))
    masks = (-1.55, 0.0, 1.55) if wide else (0.0,)
    for k, mx in enumerate(masks):
        # an arched niche, its back a step darker (rubble), the mask in it: a lion's head with a ruff
        nw = 0.44
        ps.append(('pxz', 'stone', [(mx - nw, 0.62), (mx + nw, 0.62), (mx + nw, 1.62)] + [(mx + nw * math.cos(math.radians(a)), 1.62 + nw * math.sin(math.radians(a))) for a in range(30, 151, 30)] + [(mx - nw, 1.62)], 0.27, 0.29))
        ps.append(('pxz', F_PALE, [(mx - nw - 0.08, 1.58), (mx - nw, 1.58), (mx - nw, 1.66), (mx - nw - 0.08, 1.66)], 0.20, 0.36))
        ps.append(('pxz', F_PALE, [(mx + nw, 1.58), (mx + nw + 0.08, 1.58), (mx + nw + 0.08, 1.66), (mx + nw, 1.66)], 0.20, 0.36))
        ps += [hull(F_CARVE, [(mx + 0.24 * math.cos(a), 0.29, 1.32 + 0.26 * math.sin(a)) for a in [j * math.pi / 5 for j in range(10)]] + [(mx, 0.40, 1.32)]),
               fn_blob(F_CARVE, (mx, 0.42, 1.30), 0.14, sq=1.05, seed=80 + k),
               ('steel', (mx - 0.03, 0.50, 1.18), (mx + 0.03, 0.74, 1.24), 'y')]                    # the pipe out of its mouth
        # a stain of wet moss down the niche under the mask
        ps.append(('pxz', 'pine.503', [(mx - 0.10, FW_WATER + 0.10), (mx + 0.12, FW_WATER + 0.10), (mx + 0.06, 1.12), (mx - 0.05, 1.12)], 0.29, 0.30))
        ps += fn_fall(N, (mx, 0.74), '+y', 0.08, FW_WATER, 1.20, 90 + k, t=0.04, period=0.16, speed=1.3)
        ps.append(lathe(F_FOAM, [(FW_WATER - 0.01, 0.16), (FW_WATER + 0.02, 0.11)], 7, c=(mx, 0.78, 0), grain=0))
    # the basin: half round in front of the narrow one; a long trough with rounded ends in front of the wide one
    if wide:
        L = W - 0.10; D = 1.05
        outline = [(-L, 0.28)] + [(-L + 0.5 - 0.5 * math.cos(math.radians(a)), 0.28 + D - 0.5 + 0.5 * math.sin(math.radians(a))) for a in range(0, 91, 30)] \
                  + [(L - 0.5 + 0.5 * math.cos(math.radians(a)), 0.28 + D - 0.5 + 0.5 * math.sin(math.radians(a))) for a in range(90, -1, -30)] + [(L, 0.28)]
    else:
        R_ = 0.95
        outline = [(R_ * math.cos(math.radians(a)), 0.28 + R_ * math.sin(math.radians(a))) for a in range(0, 181, 20)][::-1]
        outline = outline[::-1]
    def inset(pts, d):                                  # the outline pulled in by d toward its centre of the wall line
        cx = sum(p[0] for p in pts) / len(pts); cy = 0.28
        return [(cx + (x - cx) * (1 - d / max(0.4, math.hypot(x - cx, y - cy))), cy + (y - cy) * (1 - d / max(0.4, math.hypot(x - cx, y - cy)))) for x, y in pts]
    inner = inset(outline, 0.14)
    for i in range(len(outline) - 1):                   # the basin's wall, segment by segment, and its coping
        a, b, c_, d_ = outline[i], outline[i + 1], inner[i + 1], inner[i]
        ps.append(hull(F_ASH, [(p[0], p[1], z) for p in (a, b, c_, d_) for z in (0.0, 0.60)]))
        ps.append(hull(F_PALE, [(p[0], p[1], z) for p in (a, b, c_, d_) for z in (0.60, 0.68)]))
    ps.append(('pxy', F_ASH, inner, 0.0, 0.20))         # its floor
    FOUNTAIN_WATER[N] = [fn_region(inner, FW_WATER, 0.35)]
    # a worn step in front, moss in its corners
    sw = W - 0.20
    ps += [(F_PALE, (-sw, 0.28 + (1.10 if wide else 0.98), -0.03), (sw, 0.28 + (1.45 if wide else 1.33), 0.09), 'x'),
           ('pxy', 'pine.503', [(-W, 0.30), (-W + 0.30, 0.30), (-W + 0.22, 0.55), (-W, 0.50)], 0.0, 0.012),
           ('pxy', 'pine.503', [(W - 0.24, 0.30), (W, 0.30), (W, 0.46), (W - 0.18, 0.52)], 0.0, 0.012)]
    return ps

# ---------------------------------------------------------------- a horse trough fountain, 2 x 1 cells
FT_WATER = 0.60
def trough_fountain():
    """A square stone pillar 2.4 tall with a ball on its cap and an iron lamp bracket, spouting from a lion mask on
    each side into a long trough at horse height, a low dog trough at its foot on +Y; a splash of wet flags and straw
    at the trough ends. 5.0 x 2.0, origin at its centre."""
    N = 'fountain_trough_a'
    ps = [(F_ASH, (-0.46, -0.46, 0.0), (0.46, 0.46, 0.30), None), (F_ASH, (-0.38, -0.38, 0.30), (0.38, 0.38, 2.10), 'z'),
          (F_PALE, (-0.44, -0.44, 2.10), (0.44, 0.44, 2.24), None), lathe(F_PALE, [(2.24, 0.14), (2.32, 0.20)], 8, grain=0),
          fn_blob(F_CARVE, (0.0, 0.0, 2.50), 0.22, sq=1.0, seed=91),
          (F_PALE, (-0.40, -0.40, 1.60), (0.40, 0.40, 1.66), None)]                                   # a string course
    ps += [('steel', (-0.03, 0.38, 1.90), (0.03, 0.88, 1.96), 'y'), ('steel', (-0.03, 0.40, 1.60), (0.03, 0.46, 1.96), 'z'),
           ('steel', (-0.09, 0.78, 1.54), (0.09, 0.96, 1.58), None), ('glow', (-0.07, 0.80, 1.58), (0.07, 0.94, 1.76), None),
           ('steel', (-0.09, 0.78, 1.76), (0.09, 0.96, 1.80), None), ('steel', (-0.02, 0.85, 1.80), (0.02, 0.89, 1.90), None)]
    regions = []
    for s in (-1, 1):
        x0, x1 = s * 0.50, s * 2.40
        lo, hi = min(x0, x1), max(x0, x1)
        ps += [(F_ASH, (lo, -0.50, 0.0), (hi, -0.38, 0.72), 'x'), (F_ASH, (lo, 0.38, 0.0), (hi, 0.50, 0.72), 'x'),
               (F_ASH, ((x1 - s * 0.12) if s > 0 else x1, -0.38, 0.0), ((x1) if s > 0 else x1 + 0.12, 0.38, 0.72), None),
               (F_ASH, (lo, -0.38, 0.0), (hi, 0.38, 0.22), None),
               (F_PALE, (lo - 0.02, -0.54, 0.72), (hi + 0.02, -0.36, 0.78), 'x'), (F_PALE, (lo - 0.02, 0.36, 0.72), (hi + 0.02, 0.54, 0.78), 'x'),
               (F_PALE, ((x1 - s * 0.14) if s > 0 else x1 - 0.02, -0.36, 0.72), ((x1 + 0.02) if s > 0 else x1 + 0.14, 0.36, 0.78), None)]
        ix0, ix1 = (0.50, x1 - 0.12) if s > 0 else (x1 + 0.12, -0.50)
        regions.append(fn_region([(ix0, -0.38), (ix1, -0.38), (ix1, 0.38), (ix0, 0.38)], FT_WATER, 0.3))
        # the mask on the pillar's face and its spout falling into the trough
        ps += [fn_blob(F_CARVE, (s * 0.42, 0.0, 1.22), 0.14, sq=1.05, seed=95 + s), ('steel', (min(s * 0.50, s * 0.72), -0.03, 1.10), (max(s * 0.50, s * 0.72), 0.03, 1.16), 'x')]
        ps += fn_fall(N, (s * 0.72, 0.0), '+x' if s > 0 else '-x', 0.07, FT_WATER, 1.12, 100 + s, t=0.04, period=0.16)
        ps.append(lathe(F_FOAM, [(FT_WATER - 0.01, 0.13), (FT_WATER + 0.02, 0.09)], 7, c=(s * 0.80, 0.0, 0), grain=0))
        # wet flags at the trough's end, a wisp of straw
        ps.append(('pxy', 'steel', [(x1 + s * 0.05, -0.30), (x1 + s * 0.40, -0.20), (x1 + s * 0.45, 0.15), (x1 + s * 0.10, 0.35)][::s], 0.0, 0.006))
    ps.append(('pxy', 'gold', [(-2.55, 0.55), (-2.20, 0.62), (-2.25, 0.68), (-2.58, 0.62)], 0.0, 0.012))
    # the dog trough at the pillar's foot, filled by the overflow
    ps += [(F_ASH, (-0.36, 0.46, 0.0), (0.36, 0.86, 0.26), None), (F_POOL, (-0.28, 0.52, 0.20), (0.28, 0.80, 0.235), None)]
    FOUNTAIN_WATER[N] = regions
    return ps

FOUNTAIN_PARTS = {}
def fountain_parts():
    """Every fountain's parts, built once: the meta reads the water and pour specs they record."""
    if not FOUNTAIN_PARTS:
        for n, f in (('fountain_basin_octagon_a', basin_octagon), ('fountain_basin_round_a', basin_round), ('fountain_centre_tiered_a', centre_tiered),
                     ('fountain_centre_figures_a', centre_figures), ('fountain_spout_fish_a', spout_fish), ('fountain_wall_a', lambda: wall_fountain(False)),
                     ('fountain_wall_b', lambda: wall_fountain(True)), ('fountain_trough_a', trough_fountain)):
            FOUNTAIN_PARTS[n] = f()
    return FOUNTAIN_PARTS

def fountains_build(B):
    for n, ps in fountain_parts().items(): B(n, ps)

def fountains_meta(M):
    fountain_parts()
    oct_in = fn_poly(2.91, 8)
    FOUNTAIN_WATER['fountain_basin_octagon_a'] = [fn_region(oct_in, FB_WATER, 0.5)]
    FOUNTAIN_WATER['fountain_basin_round_a'] = [fn_region([(2.92 * math.cos(2 * math.pi * k / 24), 2.92 * math.sin(2 * math.pi * k / 24)) for k in range(24)], FB_WATER, 0.5)]
    centre = lambda: {'name': 'fountain_centre', 'at': g(0, 0, FB_FLOOR), 'facing': [0, 1, 0], 'note': 'where a fountain_centre_* stands: place it at the basin\'s origin and turn'}
    spouts_oct = [{'name': 'spout', 'at': g(3.10 * math.cos(math.radians(a)), 3.10 * math.sin(math.radians(a)), 0.72), 'facing': [round(-math.cos(math.radians(a)), 3), 0, round(math.sin(math.radians(a)), 3)]} for a in (0, 90, 180, 270)]
    spouts_rnd = [{'name': 'spout', 'at': g(3.04 * math.cos(math.radians(a)), 3.04 * math.sin(math.radians(a)), 1.04), 'facing': [round(-math.cos(math.radians(a)), 3), 0, round(math.sin(math.radians(a)), 3)]} for a in (45, 135, 225, 315)]
    SET = ['fountain_basin_octagon_a | fountain_basin_round_a', 'fountain_centre_tiered_a | fountain_centre_figures_a', 'fountain_spout_fish_a on spout points (optional)']
    F = lambda **kw: dict({'slot': 'landmark', 'landmark': 'fountain', 'place': ['square_centre'], 'set': SET}, **kw)
    M['fountain_basin_octagon_a'] = F(footprint_cells=[3, 3], water=FOUNTAIN_WATER['fountain_basin_octagon_a'], water_surface=FB_WATER, decor=[centre()] + spouts_oct,
        origin='centre of its 3 x 3 cells (a cell centre), at ground',
        note='The basin of a square\'s big fountain: an octagon 6.5 across the flats on a plinth step 7.2 across, its rim wall to seat height under a pale coping of uneven stones, water at 0.55 (kit.json water, drawn as inland water). '
             'Stand a fountain_centre_* at its origin; fountain_spout_fish_a on its spout points (the coping\'s middles on the axes) if wanted. Lay the square\'s paving under it; ground_square_moss_* behind it')
    M['fountain_basin_round_a'] = F(footprint_cells=[3, 3], water=FOUNTAIN_WATER['fountain_basin_round_a'], water_surface=FB_WATER, decor=[centre()] + spouts_rnd,
        origin='centre of its 3 x 3 cells (a cell centre), at ground',
        note='A wide round basin 6.4 across on two plinth steps, a low rim under a broad rounded coping, water at 0.55, and four pale pedestals on the rim at the diagonals: a spout figure on each (spout points, 1.04 up, facing the middle) and fountain_centre_figures_a in the middle')
    M['fountain_centre_tiered_a'] = F(fits='fountain_basin_octagon_a', water=FOUNTAIN_WATER['fountain_centre_tiered_a'], origin='the basin\'s origin, at ground (it stands on the basin floor at 0.16)',
        note='A tiered centre 5.0 tall: a moulded pedestal, a baluster shaft, a lower bowl 2.9 across spilling in eight arcs and an upper bowl in four, a robed figure on top pouring from an urn. In either basin')
    M['fountain_centre_figures_a'] = F(fits='fountain_basin_round_a', origin='the basin\'s origin, at ground (it stands on the basin floor at 0.16)',
        note='A group of spouting figures 3.9 tall: a heap of rough boulders out of the water, three fish arched over its flanks spouting jets out over the basin, a boy on top holding up a great fish that spouts high. In either basin')
    M['fountain_spout_fish_a'] = F(origin='its foot on a basin\'s spout point, turned to the point\'s facing (it spouts along -Z in glTF)', attach=['spout'],
        note='A carved fish on its head on a small block, tail curled up, spouting a jet 1.6 out over the basin into the water below its foot')
    M['fountain_wall_a'] = dict(slot='landmark', landmark='fountain', front=True, place=['square_edge', 'street_edge'], attach=['wall'], water=FOUNTAIN_WATER['fountain_wall_a'], water_surface=FW_WATER,
        loop=FOUNTAIN_LOOPS.get('fountain_wall_a', []), origin='the wall\'s outer face at ground, at the fountain\'s middle; it stands 1.6 out along -Z in glTF',
        note='A wall fountain one bay wide against a house front: a dressed front with pilasters, an entablature and a lunette, an arched niche with a lion mask spouting into a half-round basin (water at 0.56), a worn step in front. '
             'Set it on a blank bay of a front or a gable (no door or window in its 2.3), turned like the wall')
    M['fountain_wall_b'] = dict(M['fountain_wall_a'], water=FOUNTAIN_WATER['fountain_wall_b'], loop=FOUNTAIN_LOOPS.get('fountain_wall_b', []), variant_of='fountain_wall_a',
        origin='the wall\'s outer face at ground, at the fountain\'s middle; it stands 1.75 out along -Z in glTF',
        note='The wall fountain two bays wide: four pilasters, a pediment, three lion masks in niches spouting into one long trough with rounded ends. Set it on two blank bays')
    M['fountain_trough_a'] = dict(slot='landmark', landmark='fountain', place=['square_edge', 'street', 'inn_yard', 'gate'], water=FOUNTAIN_WATER['fountain_trough_a'], water_surface=FT_WATER,
        loop=FOUNTAIN_LOOPS.get('fountain_trough_a', []), footprint_cells=[2, 1], origin='centre of its 2 x 1 cells (a grid line\'s middle between two cells), at ground; the troughs run along X',
        lights=[{'at': g(0.0, 0.87, 1.67), 'color': '#ffb060', 'intensity': 3, 'distance': 4}],
        note='A horse trough fountain: a square pillar 2.4 tall with a ball on its cap and a lamp on a bracket (+Y side, -Z in glTF), lion masks on its ±X faces spouting into a long trough each side at a horse\'s height (water at 0.60), '
             'a dog trough at its foot. For a square\'s edge, a street by an inn or a town gate; leave a cell clear at each end for a horse')

FOUNTAIN_LAYER = {'fountain_centre_tiered_a': 'whole', 'fountain_centre_figures_a': 'whole', 'fountain_wall_a': 'whole', 'fountain_wall_b': 'whole'}
