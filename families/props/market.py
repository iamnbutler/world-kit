# The market district's props: kinds of stall and trader (a butcher's shambles as slices, a fishmonger's slab, a
# cloth merchant, a potter, a spice and herb seller, a baker's barrow), a stall built against a house front, and the
# clutter that fills a market's gaps (tall crate stacks, handcarts, spilled sacks, baskets on poles).
# Executed by families/props/build.py into its own namespace (it uses that file's parts, goods and materials), kept
# apart so other work on build.py doesn't collide with it. The props family's own material numbers .360-.379 are
# this file's.
#
# Variety: every stall picks its goods from a seeded generator (mk_rand), so two stalls of one kind, or two bays of
# the shambles, never carry the same goods in the same places, and no two crates in a stack are the same size.
# Frame: as the rest of props, Blender Z up, a stall's customer side (its front) +Y here, -Z in glTF.
import random as _random
MATS.update({
    'purple.360': None, 'pine.361': None, 'gold.362': None, 'autumn.363': None, 'red.364': None, 'ink.365': None,
    'bone.366': None, 'blue.367': None, 'skin.368': None, 'dirt.369': None, 'grass.370': None,
})
GLAZE_GREEN, CLOTH_PURPLE, SAFFRON, CINNAMON, PAPRIKA, PEPPER = 'pine.361', 'purple.360', 'gold.362', 'autumn.363', 'red.364', 'ink.365'
FLOUR, GLAZE_BLUE, PLUCKED, CLOVE, HERB = 'bone.366', 'blue.367', 'skin.368', 'dirt.369', 'grass.370'
WEATHERED = 'stone.302'
BOLT_COLOURS = ['red.301', 'blue.302', 'bone.301', CLOTH_PURPLE, GLAZE_GREEN, SAFFRON, 'red.364', 'cloth', 'blue.367', CINNAMON]

def mk_rand(seed):
    return _random.Random(seed)

def mk_recolour(parts, m):
    """The parts with their materials swapped by m (a weathered crate, a glazed pot)."""
    out = []
    for p in parts:
        if p[0] == 'hull': out.append(('hull', m.get(p[1], p[1]), p[2], p[3]))
        elif p[0] in ('ext', 'pxz', 'pxy', 'slab', 'beam', 'beam_y'): out.append((p[0], m.get(p[1], p[1])) + tuple(p[2:]))
        else: out.append((m.get(p[0], p[0]),) + tuple(p[1:]))
    return out

def mk_mshift(parts, dx=0.0, dy=0.0, dz=0.0):
    """parts.shift for every part kind (boxes, hulls, extrusions, prisms): goods laid on a counter."""
    out = []
    for p in parts:
        k = p[0]
        if k == 'hull': out.append(('hull', p[1], [(x + dx, y + dy, z + dz) for x, y, z in p[2]], p[3]))
        elif k == 'ext': out.append((k, p[1], [(y + dy, z + dz) for y, z in p[2]], p[3] + dx, p[4] + dx) + tuple(p[5:]))
        elif k == 'pxz': out.append((k, p[1], [(x + dx, z + dz) for x, z in p[2]], p[3] + dy, p[4] + dy) + tuple(p[5:]))
        elif k == 'pxy': out.append((k, p[1], [(x + dx, y + dy) for x, y in p[2]], p[3] + dz, p[4] + dz) + tuple(p[5:]))
        elif k == 'beam': out.append((k, p[1], (p[2][0] + dx, p[2][1] + dz), (p[3][0] + dx, p[3][1] + dz), p[4], (p[5][0] + dy, p[5][1] + dy)))
        else:
            m, lo, hi, gr = p
            out.append((m, (lo[0] + dx, lo[1] + dy, lo[2] + dz), (hi[0] + dx, hi[1] + dy, hi[2] + dz), gr))
    return out

def mk_canopy(a, b, x0, x1, yb, zb, yf, zf, n=10, t=0.05, closed=(True, True), valance=True):
    """A striped cloth pitched from the back (yb, zb) down to the front (yf, zf), between x0 and x1, in n stripes
    of a and b, with a pointed valance along the front (the stall cloths' way)."""
    poly = [(yb, zb), (yf, zf), (yf, zf + t), (yb, zb + t)]
    xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    ps = []
    for i in range(n):
        m = a if i % 2 == 0 else b
        ps.append(('ext', m, poly, xs[i], xs[i + 1], 4, (closed[0] and i == 0, closed[1] and i == n - 1)))
        if valance:
            drop = 0.30 if i % 2 == 0 else 0.22
            ps.append(('pxz', m, [(xs[i], zf + 0.02), (xs[i + 1], zf + 0.02), (xs[i + 1], zf - drop + 0.08), ((xs[i] + xs[i + 1]) / 2, zf - drop), (xs[i], zf - drop + 0.08)], yf - 0.01, yf + 0.04, 3))
    return ps

def mk_counter(x0, x1, y0, y1, z=0.95, legs=True):
    """A plank counter top from y0 (back) to y1 (front) at z, a boarded front and two trestle legs."""
    ps = [(STAVE, (x0, y0, z - 0.06), (x1, y1, z), 'x'), (TIMBER, (x0, y1 - 0.06, z - 0.12), (x1, y1, z), 'x'),
          (STAVE, (x0 + 0.06, y1 - 0.08, 0.08), (x1 - 0.06, y1 - 0.03, z - 0.12), 'z')]
    if legs:
        for x in (x0 + 0.10, x1 - 0.10):
            ps.append((TIMBER, (x - 0.05, y0 + 0.04, 0.0), (x + 0.05, y0 + 0.14, z - 0.06), 'z'))
    return ps

# ---------------------------------------------------------------- the butcher's shambles: a row of bays, as slices
# A shambles is a street of butchers' benches under one pent roof: each 2.5 bay a heavy bench (the shamble) with a
# hook rail along the front under the eave, a low board screen behind, the roof boards falling to the customers.
# stall_shambles_l + n x stall_shambles_mid_* + stall_shambles_r (5.0 and up). Each bay carries its half of a post at
# each seam (two neighbours make a whole post), the l and r a whole post and a side screen at their outer ends.
# What hangs and lies on each bay is drawn from the bay's own seed, so two mids never match.
SH_YF, SH_YB, SH_ZF, SH_ZB = 0.80, -0.80, 2.30, 2.78    # front and back post lines; roof underside over them
SH_BENCH = 0.92
def sh_roof_z(y): return SH_ZF + (SH_ZB - SH_ZF) * (SH_YF - y) / (SH_YF - SH_YB)

def poultry(x, y, zt, m=PLUCKED):
    """A plucked bird hanging by its feet from zt: legs, a plump body, the neck down."""
    return [(TIMBER, (x - 0.012, y - 0.012, zt - 0.10), (x + 0.012, y + 0.012, zt), 'z'),
            lathe(m, [(zt - 0.40, 0.05), (zt - 0.34, 0.10), (zt - 0.22, 0.12), (zt - 0.12, 0.07)], 8, c=(x, y, 0), sy=0.8, grain=0),
            lathe(m, [(zt - 0.56, 0.025), (zt - 0.40, 0.03)], 6, c=(x, y, 0), grain=0)]

def hare(x, y, zt):
    """A hare hanging by its hind legs: a long brown body, ears down."""
    return [lathe('dirt.302', [(zt - 0.52, 0.04), (zt - 0.42, 0.08), (zt - 0.20, 0.08), (zt - 0.06, 0.03)], 8, c=(x, y, 0), sy=0.7, grain=0),
            (('dirt.302'), (x - 0.03, y - 0.012, zt - 0.66), (x - 0.005, y + 0.012, zt - 0.50), None),
            (('dirt.302'), (x + 0.005, y - 0.012, zt - 0.64), (x + 0.03, y + 0.012, zt - 0.50), None)]

def flitch(x, y, zt, h=0.48):
    return [(MEAT, (x - 0.15, y - 0.03, zt - h), (x + 0.15, y + 0.03, zt), 'z'), (FAT, (x - 0.15, y - 0.032, zt - h), (x - 0.08, y + 0.032, zt), 'z'),
            (RIND, (x - 0.15, y - 0.045, zt - h), (x + 0.15, y - 0.03, zt), 'z')]

def pig_head(x, y, z, turn=0.0):
    ca, sa = math.cos(turn), math.sin(turn)
    T = lambda u, v, w: (x + u * ca - v * sa, y + u * sa + v * ca, z + w)
    return [hull('skin.301', [T(u, v, w) for u, v, w in ((-0.14, -0.12, 0), (-0.14, 0.12, 0), (0.12, -0.10, 0), (0.12, 0.10, 0), (-0.12, -0.10, 0.20), (-0.12, 0.10, 0.20), (0.04, 0, 0.22), (0.20, -0.06, 0.04), (0.20, 0.06, 0.04), (0.22, 0, 0.12))]),
            hull('skin.301', [T(-0.06, s * 0.08, 0.18) for s in (-1, 1)] + [T(-0.14, s * 0.16, 0.26) for s in (-1, 1)] + [T(-0.02, s * 0.12, 0.22) for s in (-1, 1)]),
            (MEAT, T(0.20, -0.04, 0.05), T(0.24, 0.04, 0.10), None) if turn == 0.0 else lathe(MEAT, [(z + 0.05, 0.035), (z + 0.10, 0.035)], 6, c=T(0.22, 0, 0)[:2] + (0,), grain=0)]

def butcher_bay(R, x0, x1):
    """The goods of one shambles bay between x0 and x1: hangers on the rail and joints, a block and trays on the bench."""
    ps, yr, zr = [], SH_YF - 0.10, 2.10
    hangers = [ham, lambda x, y, z: sausages(x, y, z, tuple(R.choice((3, 4, 5)) for _ in range(R.choice((2, 3))))), poultry, poultry, hare, flitch]
    xs, x = [], x0 + 0.22 + R.random() * 0.12
    while x < x1 - 0.22:
        xs.append(x); x += 0.30 + R.random() * 0.22
    for x in xs:
        if R.random() < 0.15: continue          # an empty hook now and then
        drop = 0.10 + R.random() * 0.08
        ps += hook(x, yr, zr, zr - drop) + R.choice(hangers)(x, yr, zr - drop)
    z = SH_BENCH + 0.10
    spots = sorted(R.sample([0.15, 0.40, 0.65, 0.90], 3))
    things = R.sample(['block', 'joint', 'chops', 'head', 'offal', 'board'], 3)
    for f, th in zip(spots, things):
        cx = x0 + 0.15 + (x1 - x0 - 0.30) * f; cy = 0.25 + R.random() * 0.15
        if th == 'block':
            ps += [lathe(TIMBER, [(z, 0.19), (z + 0.22, 0.18)], 10, c=(cx, cy, 0), grain=3), lathe(ENDG, [(z + 0.22, 0.17), (z + 0.24, 0.17)], 10, c=(cx, cy, 0), grain=0),
                   (IRON, (cx - 0.11, cy - 0.012, z + 0.19), (cx + 0.04, cy + 0.012, z + 0.33), None), stick(TIMBER, (cx + 0.04, cy, z + 0.30), (cx + 0.20, cy, z + 0.34), 0.05)]
        elif th == 'joint':
            L = 0.12 + R.random() * 0.06
            ps += [lathe(MEAT, [(-L, 0.07), (-L + 0.04, 0.10), (L - 0.04, 0.10), (L, 0.07)], 8, axis='x', c=(cx, cy, z + 0.10), grain=0),
                   lathe(FAT, [(-0.012, 0.104), (0.012, 0.104)], 8, axis='x', c=(cx, cy, z + 0.10), grain=0)]
        elif th == 'chops':
            ps.append((STAVE, (cx - 0.22, cy - 0.15, z), (cx + 0.22, cy + 0.15, z + 0.03), 'x'))
            for i in range(R.choice((3, 4, 5))):
                px, py = cx - 0.14 + 0.09 * i, cy + (0.05 if i % 2 else -0.05)
                ps += [lathe(MEAT, [(z + 0.03, 0.055), (z + 0.06, 0.05)], 8, c=(px, py, 0), sx=1.2, grain=0), (FAT, (px + 0.05, py - 0.012, z + 0.03), (px + 0.09, py + 0.012, z + 0.055), None)]
        elif th == 'head':
            ps += pig_head(cx, cy, z, R.choice((0.0, 0.0, 0.5)))
        elif th == 'offal':
            ps += [lathe(CLAY, [(z, 0.10), (z + 0.08, 0.15)], 8, c=(cx, cy, 0), grain=0), blobp(MEAT, (cx - 0.03, cy, z + 0.08), 0.07, sq=0.6, seed=R.randrange(999)),
                   blobp('red.302', (cx + 0.05, cy + 0.03, z + 0.08), 0.06, sq=0.6, seed=R.randrange(999))]
        else:
            ps += [(STAVE, (cx - 0.20, cy - 0.12, z), (cx + 0.20, cy + 0.12, z + 0.03), 'x'), (IRON, (cx - 0.10, cy - 0.02, z + 0.03), (cx + 0.08, cy + 0.02, z + 0.045), None),
                   stick(TIMBER, (cx + 0.08, cy, z + 0.04), (cx + 0.18, cy + 0.02, z + 0.04), 0.035)]
    if R.random() < 0.6:   # a bucket or a basket under the bench
        bx = x0 + 0.3 + R.random() * (x1 - x0 - 0.6)
        ps += mk_mshift(bucket(water=False), bx, -0.25, 0.0) if R.random() < 0.5 else mk_mshift(basket(), bx, -0.20, 0.0)
    return ps

def shambles(left, right, seed):
    H = 1.25
    R = mk_rand(seed)
    X = lambda kind, side, e: (e if kind == 'end' else H) * side
    ps = []
    for kind, side in ((left, -1), (right, 1)):
        if kind == 'end': xa, xb = sorted((side * 1.17 - 0.08, side * 1.17 + 0.08))
        else: xa, xb = sorted((side * H, side * (H - 0.08)))
        ps += [(TIMBER, (xa, SH_YF - 0.08, 0.0), (xb, SH_YF + 0.08, SH_ZF), 'z'), (TIMBER, (xa, SH_YB - 0.08, 0.0), (xb, SH_YB + 0.08, SH_ZB), 'z')]
        xc = (xa + xb) / 2
        ps.append(rod(TIMBER, (SH_YF + 0.08, SH_ZF - 0.04), (SH_YB - 0.08, SH_ZB - 0.04), 0.12, (max(xa, xc - 0.06), min(xb, xc + 0.06)), plane='y'))   # rafter
        ps.append((TIMBER, (max(xa, xc - 0.05), SH_YB + 0.08, SH_BENCH - 0.18), (min(xb, xc + 0.05), SH_YF - 0.08, SH_BENCH - 0.10), 'y'))   # bench bearer
        if kind == 'end':   # the side screen: boards up to the bench, a rail over them
            ps += [(STAVE, (xc - 0.03, SH_YB + 0.08, 0.10), (xc + 0.03, SH_YF - 0.08, 1.30), 'z'), (TIMBER, (xc - 0.05, SH_YB, 1.26), (xc + 0.05, SH_YF, 1.34), 'y')]
    lo, hi = X(left, -1, 1.25), X(right, 1, 1.25)
    ps += [(TIMBER, (lo, SH_YF - 0.07, SH_ZF - 0.14), (hi, SH_YF + 0.07, SH_ZF), 'x'),      # front plate
           (TIMBER, (lo, SH_YB - 0.07, SH_ZB - 0.14), (hi, SH_YB + 0.07, SH_ZB), 'x'),      # back plate
           (TIMBER, (lo, SH_YF - 0.14, 2.08), (hi, SH_YF - 0.06, 2.14), 'x'),               # the hook rail
           ('stone.301', (lo, -0.10, SH_BENCH), (hi, SH_YF - 0.02, SH_BENCH + 0.10), 'x'),   # the bench: a stone slab, scrubbed
           (TIMBER, (lo, SH_YF - 0.10, SH_BENCH - 0.12), (hi, SH_YF + 0.02, SH_BENCH), 'x'),   # the timber under its front edge
           (STAVE, (lo, SH_YB - 0.04, 0.10), (hi, SH_YB + 0.04, 1.30), 'z'),                # the back screen
           (TIMBER, (lo, SH_YB - 0.06, 1.26), (hi, SH_YB + 0.06, 1.36), 'x')]
    ro = X(left, -1, 1.32), X(right, 1, 1.32)
    # the pent roof: boards over the rafters, falling to the customers, a fascia along the front
    ps.append(('ext', STAVE, [(SH_YB - 0.25, sh_roof_z(SH_YB - 0.25)), (SH_YF + 0.22, sh_roof_z(SH_YF + 0.22)), (SH_YF + 0.22, sh_roof_z(SH_YF + 0.22) + 0.06), (SH_YB - 0.25, sh_roof_z(SH_YB - 0.25) + 0.06)],
               ro[0], ro[1], 4, (left == 'end', right == 'end')))
    ps.append((TIMBER, (ro[0], SH_YF + 0.18, sh_roof_z(SH_YF + 0.22) - 0.14), (ro[1], SH_YF + 0.26, sh_roof_z(SH_YF + 0.22) + 0.06), 'x'))
    ps += butcher_bay(R, lo + (0.10 if left == 'end' else 0.0), hi - (0.10 if right == 'end' else 0.0))
    return ps

# ---------------------------------------------------------------- the fishmonger's slab
def fish_kinds(R, x, y, z, rot):
    """One fish, picked: cod (big, grey), mackerel (blue), herring (small, silver), bream (deep, pink-grey)."""
    k = R.random()
    if k < 0.25: return fish_(x, y, z, rot, 0.46 + R.random() * 0.08, 'steel')
    if k < 0.55: return fish_(x, y, z, rot, 0.28 + R.random() * 0.04, 'blue.302')
    if k < 0.85: return fish_(x, y, z, rot, 0.20 + R.random() * 0.03, 'steel.301')
    return fish_(x, y, z, rot, 0.30, 'skin.301')

def crab(x, y, z, R):
    a = R.random() * 6.28
    ps = [lathe('red', [(z, 0.07), (z + 0.04, 0.10), (z + 0.07, 0.06)], 8, c=(x, y, 0), sx=1.3, grain=0)]
    for s in (-1, 1):
        ps.append(stick('red', (x + s * 0.08 * math.cos(a), y + s * 0.08 * math.sin(a), z + 0.04), (x + s * 0.18 * math.cos(a + 0.4), y + s * 0.18 * math.sin(a + 0.4), z + 0.02), 0.04))
    return ps

def stall_slab(kind, seed):
    """A fishmonger's slab: a dressed stone slab on a rubble base, tilted down to the customers so the wet runs off
    into a gutter at its foot, fish laid in rows on it. a: 2.4 long, out in the open with a pail, a tub of eels and a
    cutting board; b: 1.8 long under a plank hood on two posts, crabs and a basket of mussels."""
    R = mk_rand(seed)
    W = 1.20 if kind == 'a' else 0.90
    zb, zf = 0.96, 0.84          # the slab's top at the back and the front
    ps = [('stone', (-W + 0.05, -0.42, 0.0), (W - 0.05, 0.38, 0.78), None),
          hull(DRESSED, [(sx * W, -0.48, zb - 0.10) for sx in (-1, 1)] + [(sx * W, -0.48, zb) for sx in (-1, 1)]
               + [(sx * W, 0.50, zf - 0.10) for sx in (-1, 1)] + [(sx * W, 0.50, zf) for sx in (-1, 1)], 1),
          hull(DRESSED, [(sx * W, 0.50, zf - 0.10) for sx in (-1, 1)] + [(sx * W, 0.58, zf - 0.10) for sx in (-1, 1)] + [(sx * W, 0.50, zf + 0.04) for sx in (-1, 1)] + [(sx * W, 0.58, zf + 0.04) for sx in (-1, 1)], 1),   # the lip
          (DRESSED, (-W, 0.40, 0.0), (W, 0.75, 0.06), 'x'), ('ink', (-W + 0.04, 0.50, 0.06), (W - 0.04, 0.65, 0.07), None)]   # the gutter
    zt = lambda y: zb + (zf - zb) * (y + 0.48) / 0.98
    rows = (-0.30, -0.02, 0.26) if kind == 'a' else (-0.25, 0.10)
    for y in rows:
        x = -W + 0.18 + R.random() * 0.10
        while x < W - 0.18:
            ps += fish_kinds(R, x, y + (R.random() - 0.5) * 0.08, zt(y), 80 + R.random() * 25 - (0 if R.random() < 0.7 else 180))
            x += 0.14 + R.random() * 0.10
    if kind == 'a':
        ps += [(STAVE, (W - 0.50, -0.45, zt(-0.45) + 0.0), (W - 0.12, -0.20, zt(-0.45) + 0.04), 'x'), (IRON, (W - 0.40, -0.34, zt(-0.34) + 0.04), (W - 0.20, -0.31, zt(-0.34) + 0.06), None)]
        ps += mk_mshift(bucket(water=True), -W - 0.35, 0.10, 0.0) + mk_mshift(bucket(water=False), W + 0.30, -0.25, 0.0)
        ps += ring(STAVE, [(0.0, 0.26), (0.34, 0.28)], 0.04, 10, c=(W + 0.38, 0.32, 0)) + [lathe(STAVE, [(0.0, 0.25), (0.04, 0.25)], 10, c=(W + 0.38, 0.32, 0), grain=0)]
        for k in range(4):   # eels coiled in the tub
            a = k * 1.6
            ps.append(lathe('ink', [(0.26, 0.20 - 0.04 * k), (0.30, 0.20 - 0.04 * k)], 10, c=(W + 0.38 + 0.02 * math.cos(a), 0.32 + 0.02 * math.sin(a), 0), grain=0))
    else:
        for sx in (-1, 1):
            ps += [(TIMBER, (sx * (W + 0.02) - 0.06, -0.62, 0.0), (sx * (W + 0.02) + 0.06, -0.50, 2.45), 'z'),
                   rod(TIMBER, (-0.56, 2.30), (0.70, 2.02), 0.10, (sx * (W + 0.02) - 0.05, sx * (W + 0.02) + 0.05), plane='y')]
        ps.append(('ext', STAVE, [(-0.70, 2.42), (0.80, 2.08), (0.80, 2.14), (-0.70, 2.48)], -W - 0.18, W + 0.18, 4))
        ps.append((TIMBER, (-W - 0.18, 0.74, 1.96), (W + 0.18, 0.82, 2.14), 'x'))
        for i in range(3): ps += crab(-0.55 + 0.30 * i + R.random() * 0.1, 0.32, zt(0.32), R)
        ps += mk_recolour(mk_mshift(basket('apples'), W + 0.40, 0.10, 0.0), {FILL['apples']: PEPPER})   # a basket of mussels
        ps += mk_mshift(bucket(water=True), -W - 0.32, -0.10, 0.0)
        for i in range(4):   # a string of dried fish on the hood's front rail
            ps += hook(-0.6 + 0.4 * i, 0.78, 1.96, 1.86) + fish_(-0.6 + 0.4 * i, 0.78, 1.60, 90, 0.26, 'autumn.302')
    return ps

# ---------------------------------------------------------------- the cloth merchant
def stall_bolts(seed):
    """A draper's booth, 2.6 wide: a counter at the front with a bolt unrolled over it and down its face, folded lengths
    stacked beside it, the ell rule and shears; behind it a tall rack of three shelves of bolts lying end-on, every
    bolt its own colour and girth, and a few standing in a basket at the end; a striped cloth over all on two poles."""
    R = mk_rand(seed)
    ps = mk_counter(-1.20, 1.20, -0.10, 0.55, 0.95)
    # the rack: two uprights each end, three shelves, a back board
    for x in (-1.24, 1.24):
        for y in (-0.70, -0.30):
            ps.append((TIMBER, (x - 0.05, y - 0.05, 0.0), (x + 0.05, y + 0.05, 2.30), 'z'))
    ps.append((STAVE, (-1.20, -0.74, 0.20), (1.20, -0.70, 2.20), 'z'))
    for z in (0.30, 0.95, 1.60):
        ps.append((STAVE, (-1.22, -0.72, z - 0.05), (1.22, -0.28, z), 'x'))
        x = -1.10
        while x < 1.08:
            r = 0.08 + R.random() * 0.05
            m = R.choice(BOLT_COLOURS)
            ps.append(lathe(m, [(-0.70, r), (-0.30, r)], 8, axis='y', c=(x + r, 0, z + r), grain=0))
            ps.append(lathe(ENDG, [(-0.30, 0.025), (-0.28, 0.025)], 6, axis='y', c=(x + r, 0, z + r), grain=0))   # the board core's end
            x += 2 * r + 0.02 + R.random() * 0.03
    # the counter: one bolt being sold, its length run out over the front and hanging down
    z = 0.95
    m = R.choice(BOLT_COLOURS)
    bx = -0.60 + R.random() * 0.4
    ps += [lathe(m, [(bx - 0.30, 0.10), (bx + 0.30, 0.10)], 8, axis='x', c=(0, 0.05, z + 0.10), grain=1),
           (m, (bx - 0.28, 0.05, z), (bx + 0.28, 0.58, z + 0.02), 'x'), (m, (bx - 0.28, 0.57, 0.30), (bx + 0.28, 0.59, z + 0.02), 'z')]
    for k in range(2 + R.randrange(2)):   # folded lengths, stacked
        x = 0.25 + 0.36 * k
        for h in range(2 + R.randrange(3)):
            ps.append((R.choice(BOLT_COLOURS), (x - 0.15, 0.10, z + 0.05 * h), (x + 0.15, 0.40, z + 0.05 * h + 0.045), 'x'))
    ps += [(TIMBER, (-1.10, 0.40, z), (-0.10, 0.44, z + 0.03), 'x'),                    # the ell rule
           stick(IRON, (0.95, 0.30, z + 0.01), (1.12, 0.42, z + 0.01), 0.04), stick(IRON, (0.95, 0.36, z + 0.01), (1.12, 0.30, z + 0.01), 0.04)]   # shears
    # bolts standing in a tall basket at the +X end
    ps += mk_mshift(basket(tall=True)[:2], 1.55, 0.10, 0.0)
    for k in range(4):
        a = k * 1.57 + 0.4
        ps.append(lathe(R.choice(BOLT_COLOURS), [(0.20, 0.07), (1.10 + 0.1 * (k % 2), 0.07)], 8, c=(1.55 + 0.07 * math.cos(a), 0.10 + 0.07 * math.sin(a), 0), grain=3))
    # the canopy
    for x in (-1.32, 1.32):
        ps.append((TIMBER, (x - 0.045, 0.78, 0.0), (x + 0.045, 0.87, 2.24), 'z'))
    ps += mk_canopy('purple.360', 'bone.301', -1.40, 1.40, -0.85, 2.52, 1.05, 2.16)
    return ps

# ---------------------------------------------------------------- the potter
def pot_kind(R, x, y, z):
    """One piece of pottery, picked and sized: a jug with a handle, a bowl, a pitcher, a stack of dishes, a cup, a
    tall jar, some glazed green, cream or blue, most bare red earthenware."""
    g = R.random()
    m = GLAZE_GREEN if g < 0.22 else (FLOUR if g < 0.34 else (GLAZE_BLUE if g < 0.42 else CLAY))
    k = R.choice(('jug', 'bowl', 'pitcher', 'dishes', 'cup', 'jar', 'bowl', 'jug'))
    s = 0.85 + R.random() * 0.35
    if k == 'jug':
        return [lathe(m, [(z, 0.07 * s), (z + 0.08 * s, 0.11 * s), (z + 0.18 * s, 0.10 * s), (z + 0.26 * s, 0.05 * s), (z + 0.30 * s, 0.06 * s)], 8, c=(x, y, 0), grain=0),
                hull(m, [(x + 0.09 * s, y + dy, z + 0.22 * s) for dy in (-0.015, 0.015)] + [(x + 0.15 * s, y + dy, z + 0.16 * s) for dy in (-0.015, 0.015)] + [(x + 0.08 * s, y + dy, z + 0.08 * s) for dy in (-0.015, 0.015)] + [(x + 0.11 * s, y + dy, z + 0.14 * s) for dy in (-0.015, 0.015)])]
    if k == 'bowl':
        return [lathe(m, [(z, 0.06 * s), (z + 0.06 * s, 0.14 * s), (z + 0.08 * s, 0.15 * s)], 10, c=(x, y, 0), grain=0), lathe('ink', [(z + 0.075 * s, 0.12 * s), (z + 0.081 * s, 0.12 * s)], 10, c=(x, y, 0), grain=0)]
    if k == 'pitcher':
        return [lathe(m, [(z, 0.08 * s), (z + 0.15 * s, 0.12 * s), (z + 0.30 * s, 0.09 * s), (z + 0.40 * s, 0.07 * s)], 8, c=(x, y, 0), grain=0)]
    if k == 'dishes':
        return [lathe(m, [(z + 0.025 * i, 0.15 * s), (z + 0.025 * i + 0.02, 0.15 * s)], 10, c=(x, y, 0), grain=0) for i in range(3 + R.randrange(4))]
    if k == 'cup':
        return [lathe(m, [(z, 0.04), (z + 0.09, 0.05)], 8, c=(x + dx, y, 0), grain=0) for dx in (-0.06, 0.06)]
    return [lathe(m, [(z, 0.08 * s), (z + 0.14 * s, 0.13 * s), (z + 0.36 * s, 0.10 * s), (z + 0.44 * s, 0.06 * s)], 8, c=(x, y, 0), grain=0),
            lathe(m, [(z + 0.44 * s, 0.07 * s), (z + 0.48 * s, 0.07 * s)], 8, c=(x, y, 0), grain=0)]

def stall_potter(seed):
    """A potter's staging, 2.4 wide: three plank steps rising to the back (0.45, 0.85, 1.25), each lined with pots of
    every kind, glazed and bare, no two alike; big storage jars stand on the ground in front and at one end, a crate of
    straw for packing; a striped cloth over all on four poles."""
    R = mk_rand(seed)
    ps = []
    steps = ((0.40, 0.45), (0.0, 0.85), (-0.40, 1.25))
    for y, z in steps:
        ps.append((STAVE, (-1.15, y - 0.20, z - 0.05), (1.15, y + 0.20, z), 'x'))
        ps.append((STAVE, (-1.15, y + 0.17, 0.0), (1.15, y + 0.20, z - 0.05), 'z'))
        for x in (-1.08, 1.08):
            ps.append((TIMBER, (x - 0.05, y - 0.18, 0.0), (x + 0.05, y + 0.15, z - 0.05), 'z'))
        x = -1.02
        while x < 0.98:
            ps += pot_kind(R, x + 0.08, y + (R.random() - 0.5) * 0.08, z)
            x += 0.22 + R.random() * 0.12
    for x, y in ((-1.55, 0.55), (1.50, 0.70), (-0.70, 0.95)):
        s = 0.9 + R.random() * 0.4
        m = CLAY if R.random() < 0.7 else GLAZE_GREEN
        ps += [lathe(m, [(0.0, 0.14 * s), (0.20 * s, 0.24 * s), (0.50 * s, 0.22 * s), (0.66 * s, 0.13 * s)], 10, c=(x, y, 0), grain=0),
               lathe(m, [(0.66 * s, 0.14 * s), (0.72 * s, 0.14 * s)], 10, c=(x, y, 0), grain=0)]
    ps += mk_mshift(crate(0.26, 0.20, 0.34, 'hay', 0.04), 1.55, -0.25, 0.0)
    for x in (-1.30, 1.30):
        for y in (-0.70, 0.75):
            ps.append((TIMBER, (x - 0.045, y - 0.045, 0.0), (x + 0.045, y + 0.045, 2.30 if y > 0 else 2.62), 'z'))
    ps += mk_canopy('blue.302', 'bone.301', -1.38, 1.38, -0.80, 2.62, 0.95, 2.22)
    return ps

# ---------------------------------------------------------------- the spice and herb seller
def mk_heap(m, x, y, z, r, h):
    """A cone of ground spice."""
    return lathe(m, [(z, r), (z + h * 0.6, r * 0.55), (z + h, 0.02)], 8, c=(x, y, 0), grain=0)

def open_sack(R, x, y, m):
    """A sack rolled down to a fat lip, heaped with m."""
    s = 0.85 + R.random() * 0.25
    return ([lathe(BURLAP, [(0.0, 0.16 * s), (0.06, 0.22 * s), (0.30 * s, 0.23 * s)], 8, c=(x, y, 0))] + ring(BURLAP, [(0.26 * s, 0.23 * s), (0.36 * s, 0.24 * s)], 0.07, 8, c=(x, y, 0))
            + [lathe(m, [(0.30 * s, 0.18 * s), (0.36 * s, 0.17 * s), (0.42 * s, 0.07 * s)], 8, c=(x, y, 0), grain=0)])

def mk_herb_bunch(x, y, zt, m, R):
    """A bunch of dried herbs hung head down by a string: a tied stem bundle over a loose head."""
    L = 0.28 + R.random() * 0.12
    return [(TIMBER, (x - 0.01, y - 0.01, zt - 0.08), (x + 0.01, y + 0.01, zt), 'z'),
            lathe(m, [(zt - 0.08 - L, 0.04), (zt - 0.08 - L * 0.6, 0.09), (zt - 0.08 - L * 0.25, 0.06), (zt - 0.08, 0.03)], 6, c=(x, y, 0), grain=3)]

SPICES = [SAFFRON, PAPRIKA, CINNAMON, PEPPER, HERB, CLOVE, 'gold.301', FLOUR]
def stall_spice(seed):
    """A spice and herb seller: a low table (0.70) with bowls and cones of ground spice, jars and a cinnamon bundle; open
    sacks of whole spice in front on the ground, rolled down; a pole frame over the back hung with bunches of dried herbs
    and a striped cloth across its top. Every bowl and sack its own spice."""
    R = mk_rand(seed)
    z = 0.70
    ps = mk_counter(-1.05, 1.05, -0.35, 0.30, z)
    order = SPICES[:]; R.shuffle(order)
    for i, x in enumerate((-0.80, -0.48, -0.16, 0.16, 0.48, 0.80)):
        m = order[i % len(order)]
        y = -0.05 + (R.random() - 0.5) * 0.12
        k = R.random()
        if k < 0.5:
            ps += [lathe(STAVE, [(z, 0.10), (z + 0.06, 0.14)], 8, c=(x, y, 0), grain=0), mk_heap(m, x, y, z + 0.05, 0.12, 0.10 + R.random() * 0.06)]
        elif k < 0.8:
            ps += [lathe(CLAY, [(z, 0.06), (z + 0.10, 0.09), (z + 0.18, 0.06), (z + 0.21, 0.065)], 8, c=(x, y, 0), grain=0), lathe(m, [(z + 0.19, 0.05), (z + 0.215, 0.05)], 8, c=(x, y, 0), grain=0)]
        else:
            ps += [mk_heap(m, x, y, z, 0.13, 0.16)]
    for k in range(5):   # a bundle of cinnamon sticks
        ps.append(lathe(CINNAMON, [(-0.18, 0.018), (0.18, 0.018)], 6, axis='x', c=(0, 0.18 + 0.02 * (k % 3), z + 0.02 + 0.03 * (k // 3)), grain=1))
    xs = [-1.10, -0.62, -0.12, 0.38, 0.88]
    R.shuffle(order)
    for i, x in enumerate(xs[:3 + R.randrange(3)]):
        ps += open_sack(R, x + (R.random() - 0.5) * 0.1, 0.62 + (R.random() - 0.5) * 0.12, order[i])
    # the frame and its herbs
    for x in (-1.15, 1.15):
        ps.append((TIMBER, (x - 0.05, -0.55, 0.0), (x + 0.05, -0.45, 2.20), 'z'))
    ps += [(TIMBER, (-1.20, -0.55, 2.04), (1.20, -0.45, 2.12), 'x'), (TIMBER, (-1.20, -0.40, 1.76), (1.20, -0.34, 1.82), 'x')]
    for x in (-1.15, 1.15): ps.append((TIMBER, (x - 0.03, -0.45, 1.76), (x + 0.03, -0.34, 1.82), 'y'))
    x = -1.0
    while x < 1.0:
        ps += mk_herb_bunch(x, -0.37, 1.76, R.choice((HERB, HERB, 'grass.301', SAFFRON, CLOVE, FLOUR)), R)
        x += 0.14 + R.random() * 0.10
    ps += mk_canopy('red.301', 'bone.301', -1.28, 1.28, -0.60, 2.24, 0.70, 2.04, n=8)
    for x in (-1.24, 1.24): ps.append((TIMBER, (x - 0.04, 0.66, 0.0), (x + 0.04, 0.74, 2.06), 'z'))
    return ps

# ---------------------------------------------------------------- handcarts and the baker's barrow
def handcart_body(Lx=0.75, Ly=0.42, zb=0.52, sides=0.26):
    """A small two-wheeled push cart, its body along X from -Lx to Lx, wheels at x 0.15, two handles out to -X resting
    on a leg. Returns the parts and the bed's top."""
    ps = [(STAVE, (-Lx, -Ly, zb - 0.06), (Lx, Ly, zb), 'x')]
    for s in (-1, 1):
        ps += [(STAVE, (-Lx, s * Ly - 0.025, zb - 0.06), (Lx, s * Ly + 0.025, zb + sides), 'x'), (TIMBER, (-Lx - 0.02, s * Ly - 0.04, zb + sides), (Lx + 0.02, s * Ly + 0.04, zb + sides + 0.05), 'x')]
        ps.append(rod(TIMBER, (-Lx + 0.10, zb - 0.04), (-Lx - 0.62, zb + 0.12), 0.07, (s * (Ly - 0.10) - 0.035, s * (Ly - 0.10) + 0.035)))
        ps.append((TIMBER, (-Lx + 0.05, s * (Ly - 0.10) - 0.035, 0.0), (-Lx + 0.12, s * (Ly - 0.10) + 0.035, zb - 0.06), 'z'))
        y0, y1 = sorted((s * (Ly + 0.04), s * (Ly + 0.12)))
        ps += wheel(0.15, 0.40, y0, y1, R=0.40, rim=0.06, n=10)
    ps += [(STAVE, (Lx - 0.05, -Ly, zb - 0.06), (Lx, Ly, zb + sides), 'y'), (STAVE, (-Lx, -Ly, zb - 0.06), (-Lx + 0.05, Ly, zb + sides * 0.6), 'y'),
           (TIMBER, (0.10, -Ly - 0.10, zb - 0.16), (0.20, Ly + 0.10, zb - 0.06), 'y')]
    return ps, zb

def mk_loaf(R, x, y, z):
    k = R.random()
    if k < 0.45:
        r = 0.08 + R.random() * 0.03
        return [lathe(CRUST, [(z, r), (z + r * 0.6, r * 0.9), (z + r * 1.0, r * 0.4)], 8, c=(x, y, 0), grain=0)]
    if k < 0.8:
        L = 0.16 + R.random() * 0.08
        return [lathe(CRUST, [(-L, 0.03), (-L + 0.05, 0.055), (L - 0.05, 0.055), (L, 0.03)], 8, axis='x', c=(x, y, z + 0.05), sy=0.8, grain=0)]
    return [blobp(CRUST, (x + 0.05 * i - 0.05, y, z + 0.04), 0.05, sq=0.7, seed=R.randrange(999)) for i in range(3)]   # a plaited loaf

def barrow_baker(kind, seed):
    """The baker's barrow: a handcart with a board tray across its sides heaped with loaves of every shape, a cloth
    thrown half back over them. a: a basket of rolls on the end and a pretzel pole; b: the cloth over most of the
    load, a bread chest open on the bed and a sack of flour at its foot."""
    R = mk_rand(seed)
    ps, zb = handcart_body()
    zt = zb + 0.26 + 0.05
    ps.append((STAVE, (-0.80, -0.50, zt), (0.80, 0.50, zt + 0.04), 'x'))
    ps += [(TIMBER, (-0.80, -0.52, zt), (0.80, -0.48, zt + 0.10), 'x'), (TIMBER, (-0.80, 0.48, zt), (0.80, 0.52, zt + 0.10), 'x')]
    z = zt + 0.04
    if kind == 'a':
        for i in range(10):
            ps += mk_loaf(R, -0.62 + 0.14 * (i % 5) + R.random() * 0.03, -0.30 + 0.30 * (i // 5) + R.random() * 0.05, z)
        ps += [hull('bone.301', [(x, y, z + dz) for x in (0.12, 0.78) for y in (-0.48, 0.48) for dz in (0.0, 0.03)] + [(0.10, y, z + 0.10) for y in (-0.48, 0.48)], 1)]   # the cloth, thrown back
        ps += mk_mshift(basket(), 0.55, 0.15, z)
        for i in range(5): ps.append(blobp(CRUST, (0.50 + 0.07 * (i % 3), 0.10 + 0.08 * (i // 3), z + 0.22), 0.05, sq=0.7, seed=R.randrange(999)))
        # the pretzel pole at the -X corner
        ps.append((TIMBER, (-0.80, 0.42, 0.0), (-0.74, 0.48, 1.90), 'z'))
        for k in range(3):
            zz = 1.40 + 0.18 * k
            ps += ring(CRUST, [(-0.02, 0.07), (0.02, 0.07)], 0.025, 8, axis='y', c=(-0.68, 0.45, zz))
    else:
        for i in range(6):
            ps += mk_loaf(R, -0.62 + 0.20 * (i % 3), -0.25 + 0.40 * (i // 3), z)
        ps.append(hull('bone.301', [(x, y, z + dz) for x in (-0.20, 0.78) for y in (-0.48, 0.48) for dz in (0.0, 0.04)] + [(x, 0.0, z + 0.20) for x in (-0.10, 0.70)], 1))   # the cloth, humped over the load
        ps += mk_mshift(mk_recolour(sack('slumped'), {BURLAP: 'bone.301'}), 1.10, 0.20, 0.0)
        ps += mk_spill_fan(FLOUR, 1.20, 0.30, 0.9, 0.45, 0.40, R.randrange(999))
    return ps

def handcart(kind, seed):
    """A small push cart. a: empty, tipped forward onto its front edge so it rests out of the way; b: loaded with a
    crate, a keg and sacks, each its own size."""
    R = mk_rand(seed)
    ps, zb = handcart_body()
    if kind == 'b':
        ps += mk_mshift(crate(0.22 + R.random() * 0.06, 0.20, 0.36), -0.35, -0.12, zb)
        ps += mk_mshift(barrel(0.62), 0.32, 0.12, zb)
        ps += mk_mshift(sack('lying'), -0.30, 0.20, zb + 0.02)
        ps += mk_mshift(mk_recolour(sack('tied'), {BURLAP: 'dirt.301'}), 0.40, -0.18, zb)
    else:
        ps += mk_mshift(basket(), 0.30, 0.0, zb)
        ps += [(STAVE, (-0.60, -0.20, zb), (0.0, 0.20, zb + 0.03), 'x')]   # a loose board on the bed
    return ps

# ---------------------------------------------------------------- crates stacked high
def crate_stack(seed, levels):
    """Crates stacked three or four high against a wall: each its own size, every other one weathered grey, a few set
    askew on the one under, an open one of produce or a sack on top."""
    R = mk_rand(seed)
    ps, z = [], 0.0
    cols = [(-0.38, 0.0), (0.38, 0.05)] if R.random() < 0.6 else [(0.0, 0.0)]
    for cx, cy in cols:
        z = 0.0
        n = levels - (1 if cx > 0 and len(cols) > 1 and R.random() < 0.6 else 0)
        for k in range(n):
            hx, hy = 0.24 + R.random() * 0.10, 0.22 + R.random() * 0.10
            h = 0.36 + R.random() * 0.24
            dx, dy = (R.random() - 0.5) * 0.10, (R.random() - 0.5) * 0.10
            if k == n - 1 and R.random() < 0.6:
                fill = R.choice(('apples', 'oranges', 'cabbages', 'grain'))
                c = crate(hx, hy, h * 0.6, fill, 0.04)
            else:
                c = crate(hx, hy, h)
            if R.random() < 0.45: c = mk_recolour(c, {STAVE: WEATHERED})
            ps += mk_mshift(c, cx + dx, cy + dy, z)
            z += h - 0.005
    if R.random() < 0.7:
        ps += mk_mshift(sack('lying'), 0.0, 0.40, 0.0)
    return ps

# ---------------------------------------------------------------- sacks spilled
def mk_spill_fan(m, x, y, a, L, W, seed):
    """Loose grain or flour run out over the ground from (x, y) toward angle a: low overlapping drifts, highest at the
    sack's mouth and thinning out L along, W wide at the end."""
    ca, sa = math.cos(a), math.sin(a)
    j = rnd(seed); ps = []
    for k in range(7):
        f = k / 6
        u = L * f * (0.9 + 0.2 * j()); v = (j() - 0.5) * W * f
        r = 0.20 - 0.10 * f + 0.04 * j(); sq = 0.22 - 0.12 * f
        ps.append(blobp(m, (x + u * ca - v * sa, y + u * sa + v * ca, r * sq * 0.8), r, sq=sq, n=10, seed=seed + k))
    return ps

def sack_spill(kind, seed):
    """Sacks spilled: a: a grain sack burst on its side, the grain fanned over the ground, a scoop in it, two full sacks
    and an open one behind; b: flour sacks on a pallet, one fallen and split white over the paving, a measure beside it."""
    R = mk_rand(seed)
    if kind == 'a':
        ps = mk_mshift(sack('lying'), 0.0, 0.0, 0.0) + mk_spill_fan(FILL['grain'], 0.36, 0.0, 0.2 + R.random() * 0.4, 0.85, 0.70, R.randrange(999))
        for i in range(6): ps.append(blobp(FILL['grain'], (0.70 + R.random() * 0.5, -0.2 + R.random() * 0.6, 0.02), 0.04, sq=0.5, seed=R.randrange(999)))
        ps += [stick(STAVE, (0.75, 0.10, 0.04), (1.05, 0.25, 0.06), 0.06), lathe(STAVE, [(0.0, 0.07), (0.07, 0.08)], 8, c=(0.70, 0.08, 0), grain=0)]   # a scoop
        ps += mk_mshift(sack('tied'), -0.45, -0.45, 0.0) + mk_mshift(sack('slumped'), 0.10, -0.55, 0.0) + mk_mshift(sack('open'), -0.60, 0.25, 0.0)
        return ps
    WH = {BURLAP: 'bone.301'}
    ps = [(TIMBER, (-0.70, -0.50, 0.0), (0.70, 0.50, 0.12), 'x')]
    for x in (-0.36, 0.36):
        ps += mk_mshift(mk_recolour(sack('lying'), WH), x, -0.24, 0.12) + mk_mshift(mk_recolour(sack('lying'), WH), x, 0.24, 0.12)
    ps += mk_mshift(mk_recolour(sack('lying'), WH), 0.0, 0.0, 0.12 + 0.24 + 0.005)
    ps += mk_mshift(mk_recolour(sack('slumped'), WH), 1.05, 0.30, 0.0) + mk_spill_fan(FLOUR, 1.25, 0.35, -0.6 + R.random() * 0.3, 0.75, 0.60, R.randrange(999))
    ps += [lathe(STAVE, [(0.0, 0.11), (0.16, 0.12)], 8, c=(0.95, -0.40, 0), grain=0), lathe(FLOUR, [(0.13, 0.10), (0.16, 0.10)], 8, c=(0.95, -0.40, 0), grain=0)]   # the measure
    return ps

# ---------------------------------------------------------------- baskets on poles
def hanging_basket(R, x, y, zt, m=WICKER):
    """A basket hung by its handle from zt: an arched handle and a body of one of three shapes."""
    s = 0.75 + R.random() * 0.45
    h = R.choice((0.18, 0.24, 0.30)) * s
    zb = zt - 0.22 * s - h
    return [stick(TIMBER, (x - 0.14 * s, y, zb + h), (x, y, zt), 0.03), stick(TIMBER, (x + 0.14 * s, y, zb + h), (x, y, zt), 0.03),
            lathe(m, [(zb, 0.10 * s), (zb + h, 0.17 * s)], 8, c=(x, y, 0), grain=3), lathe('ink', [(zb + h - 0.005, 0.14 * s), (zb + h + 0.001, 0.14 * s)], 8, c=(x, y, 0), grain=0)]

def basket_pole(kind, seed):
    """a: a basket-seller's pole: a pole across two forked posts at 1.90 hung with baskets of every size, more stacked
    nested on the ground below. b: a yoke and its pair of baskets set down: the carrying pole across the two baskets'
    handles, one basket of apples, one of cabbages."""
    R = mk_rand(seed)
    if kind == 'a':
        ps = []
        for x in (-1.10, 1.10):
            ps += [(TIMBER, (x - 0.05, -0.05, 0.0), (x + 0.05, 0.05, 1.86), 'z'), stick(TIMBER, (x, 0, 1.80), (x - 0.12, 0, 2.02), 0.05), stick(TIMBER, (x, 0, 1.80), (x + 0.12, 0, 2.02), 0.05)]
        ps.append(lathe(TIMBER, [(-1.30, 0.045), (1.30, 0.045)], 6, axis='x', c=(0, 0, 1.92), grain=1))
        x = -0.90
        while x < 0.92:
            ps += hanging_basket(R, x, 0.0, 1.88, WICKER if R.random() < 0.7 else WEATHERED)
            x += 0.30 + R.random() * 0.12
        z = 0.0
        for k in range(3):   # nested baskets on the ground
            r = 0.30 - 0.03 * k
            ps += mk_mshift(ring(WICKER, [(0.0, r - 0.06), (0.20, r)], 0.04), 0.55, 0.45, z)
            z += 0.06
        ps += mk_mshift(basket(tall=True), -0.55, 0.45, 0.0)
        return ps
    ps = mk_mshift(basket('apples'), -0.65, 0.0, 0.0) + mk_mshift(basket('cabbages'), 0.65, 0.0, 0.0)
    for x in (-0.65, 0.65):
        ps += [stick(TIMBER, (x - 0.18, 0, 0.28), (x, 0, 0.62), 0.03), stick(TIMBER, (x + 0.18, 0, 0.28), (x, 0, 0.62), 0.03)]
    ps.append(stick(TIMBER, (-1.05, 0.0, 0.60), (1.05, 0.0, 0.66), 0.07))
    return ps

# ---------------------------------------------------------------- a stall built against a house front
# Origin: the wall face at ground (the shopfront's or wall's outer face), the stall out along +Y here (-Z in glTF).
def stall_lean(kind, seed):
    """A stall built onto a house front, 2.4 wide and 1.4 out: a boarded pent roof hung off the wall at 2.75 on two iron
    stays and falling to two front posts, a counter between the posts and the wall, goods on it, a striped valance. a:
    a cobbler's (shoes in pairs on the counter, boots hung from the eave, a last on a stool); b: a chandler's (candles
    hung in bunches, rope coils, a lantern, tallow in a tub)."""
    R = mk_rand(seed)
    D = 1.40
    ps = []
    for x in (-1.15, 1.15):
        ps.append((TIMBER, (x - 0.06, D - 0.12, 0.0), (x + 0.06, D, 2.22), 'z'))
        ps.append(rod(TIMBER, (0.05, 2.70), (D - 0.06, 2.22), 0.10, (x - 0.05, x + 0.05), plane='y'))
        ps.append(stick(IRON, (x, 0.04, 1.90), (x, 0.80, 2.48), 0.03))
    ps.append(('ext', STAVE, [(0.02, 2.78), (D + 0.20, 2.16), (D + 0.20, 2.22), (0.02, 2.84)], -1.28, 1.28, 4))
    ps += [(TIMBER, (-1.24, D - 0.10, 2.10), (1.24, D, 2.22), 'x'), (TIMBER, (-1.28, 0.0, 2.72), (1.28, 0.10, 2.86), 'x')]
    ps += mk_canopy('red.301', 'bone.301', -1.28, 1.28, D + 0.19, 2.17, D + 0.20, 2.165, n=10, t=0.0, valance=True)[1::2]
    z = 0.95
    ps += [(STAVE, (-1.10, D - 0.60, z - 0.06), (1.10, D - 0.04, z), 'x'), (STAVE, (-1.10, D - 0.10, 0.10), (1.10, D - 0.05, z - 0.06), 'z')]
    if kind == 'a':
        x = -0.95
        while x < 0.90:
            m = R.choice(('dirt.302', 'wood.304', 'ink.301', 'red'))
            for dx in (0.0, 0.10):
                ps.append(hull(m, [(x + dx + u, D - 0.40 + v, z + w) for u in (-0.035, 0.035) for v, w in ((-0.12, 0.0), (0.12, 0.0), (-0.10, 0.07), (0.0, 0.05))]))
            x += 0.28 + R.random() * 0.10
        for i in range(4):   # boots hung by their laces from the eave rail
            bx = -0.90 + 0.55 * i + R.random() * 0.1
            ps += [(TIMBER, (bx - 0.01, D - 0.05, 1.80), (bx + 0.01, D - 0.03, 2.10), 'z'), ('dirt.302', (bx - 0.05, D - 0.10, 1.48), (bx + 0.05, D, 1.80), 'z'),
                   ('dirt.302', (bx - 0.05, D - 0.10, 1.44), (bx + 0.05, D + 0.10, 1.52), 'y')]
        ps += mk_mshift(stool('round'), 1.55, D - 0.30, 0.0)
    else:
        for i in range(5):   # bunches of candles hung by their wicks
            bx = -0.95 + 0.45 * i + R.random() * 0.1
            ps.append((TIMBER, (bx - 0.01, D - 0.05, 1.86), (bx + 0.01, D - 0.03, 2.10), 'z'))
            for k in range(4):
                ps.append(lathe(FLOUR, [(1.40 + 0.04 * k, 0.018), (1.86, 0.018)], 6, c=(bx - 0.06 + 0.04 * k, D - 0.04, 0), grain=3))
        for x in (-0.70, -0.30):
            ps += ring('dirt.301', [(z, 0.14), (z + 0.10, 0.14)], 0.06, 8, c=(x, D - 0.35, 0))
        ps += [lathe(STAVE, [(z, 0.12), (z + 0.18, 0.13)], 8, c=(0.30, D - 0.35, 0), grain=0), lathe(FLOUR, [(z + 0.15, 0.11), (z + 0.17, 0.11)], 8, c=(0.30, D - 0.35, 0), grain=0)]
        ps += [lathe(IRON, [(z, 0.08), (z + 0.22, 0.07), (z + 0.30, 0.02)], 6, c=(0.75, D - 0.35, 0), grain=0)]
    return ps

def market_build(B):
    B('stall_shambles_l', shambles('end', 'half', 11)); B('stall_shambles_r', shambles('half', 'end', 14))
    B('stall_shambles_mid_a', shambles('half', 'half', 12)); B('stall_shambles_mid_b', shambles('half', 'half', 13)); B('stall_shambles_mid_c', shambles('half', 'half', 17))
    B('stall_slab_a', stall_slab('a', 21)); B('stall_slab_b', stall_slab('b', 22))
    B('stall_bolts_a', stall_bolts(31)); B('stall_bolts_b', stall_bolts(32))
    B('stall_potter_a', stall_potter(41)); B('stall_potter_b', stall_potter(42))
    B('stall_spice_a', stall_spice(51)); B('stall_spice_b', stall_spice(52))
    B('barrow_baker_a', barrow_baker('a', 61)); B('barrow_baker_b', barrow_baker('b', 62))
    B('handcart_a', handcart('a', 71)); B('handcart_b', handcart('b', 72))
    B('crate_stack_a', crate_stack(81, 3)); B('crate_stack_b', crate_stack(82, 4)); B('crate_stack_c', crate_stack(83, 4))
    B('sacks_spilled_a', sack_spill('a', 91)); B('sacks_spilled_b', sack_spill('b', 92))
    B('basket_pole_a', basket_pole('a', 101)); B('basket_pole_b', basket_pole('b', 102))
    B('stall_lean_a', stall_lean('a', 111)); B('stall_lean_b', stall_lean('b', 112))

def market_meta(M):
    MK = 'market_square'
    def put(name, prop, state, place, attach=('street',), cluster=('market',), **kw):
        m = dict(slot='prop_ground', origin='bottom centre', prop=prop, state=state, attach=list(attach), cluster=list(cluster), place=place)
        m.update(kw); M[name] = m
    def group(names, prop, place, notes, **kw):
        for i, (n, state) in enumerate(names):
            extra = dict(kw)
            if i == 0: extra['states'] = [x for x, _ in names]
            else: extra['variant_of'] = names[0][0]
            put(n, prop, state, place, note=notes[n], **extra)
    ST = ['market_street', MK, 'shambles']
    SH = {'l': 'The left end bay: a whole post pair and a side screen at its outer end.', 'r': 'The right end bay.',
          'mid_a': 'One bay: half posts at both seams.', 'mid_b': 'Another bay, its goods drawn apart from mid_a\'s.', 'mid_c': 'A third bay, its own goods again.'}
    for k, t in SH.items():
        n = f'stall_shambles_{k}'
        M[n] = dict(slice_meta('mid' if k.startswith('mid') else k, 'stall_shambles', 2.5, 2.5), slot='prop_ground', prop='stall_shambles', state=k, attach=['street'], cluster=['market'],
                    place=ST, front=True, trade='butcher', counter=SH_BENCH + 0.10, origin='bottom centre of the bay; the customers\' side faces -Z (glTF)',
                    note='A butchers\' shambles: a row of heavy benches under one boarded pent roof falling to the customers (2.30 at the front posts, 2.78 at the back), '
                         'a hook rail under the eave hung with hams, sausages, flitches, plucked birds and hares, and on each bench a block and cleaver, joints, chops, a pig\'s head or offal, '
                         'drawn per bay so no two bays carry the same; a low board screen behind. Any length = stall_shambles_l + n x stall_shambles_mid_* + stall_shambles_r. ' + t)
    group([('stall_slab_a', 'open'), ('stall_slab_b', 'hooded')], 'stall_slab', ST + ['quay'], {
        'stall_slab_a': 'A fishmonger\'s slab 2.4 long: dressed stone on a rubble base, tilted down to the customers (0.96 to 0.84) over a gutter at its foot, '
                        'three rows of fish laid across it (cod, mackerel, herring and bream mixed), a cutting board and knife, a pail of water, an empty pail and a tub of eels. Front -Z (glTF).',
        'stall_slab_b': 'A shorter slab (1.8) under a plank hood on two posts at the back, a string of dried fish on the hood\'s front rail, two rows of fish and three crabs, a basket of mussels and a pail.'},
        front=True, trade='fishmonger', theme='fish', counter=0.90)
    group([('stall_bolts_a', 'draper'), ('stall_bolts_b', 'draper, other bolts')], 'stall_bolts', ST, {
        'stall_bolts_a': 'A cloth merchant\'s booth, 2.6 wide and 1.6 deep: a counter with one bolt being sold run out over it and down its front, folded lengths in stacks, '
                         'the ell rule and shears; behind it a rack of three shelves of bolts lying end-on, each its own colour and girth; bolts standing in a tall basket at +X; '
                         'a purple and cream striped cloth over all on two front poles. Front -Z (glTF).',
        'stall_bolts_b': 'As stall_bolts_a with its bolts and folded lengths drawn again: stand the two side by side or apart and they don\'t match.'},
        front=True, trade='draper', theme='cloth', counter=0.95)
    group([('stall_potter_a', 'potter'), ('stall_potter_b', 'potter, other wares')], 'stall_potter', ST, {
        'stall_potter_a': 'A potter\'s staging, 2.6 wide: three plank steps rising to the back (0.45, 0.85, 1.25) lined with jugs, bowls, pitchers, stacked dishes, cups and jars, '
                          'bare red earthenware and some glazed green, cream or blue, no two alike; big storage jars on the ground in front and at the ends, a crate of straw for packing, '
                          'a blue and cream cloth over all on four poles. Front -Z (glTF).',
        'stall_potter_b': 'As stall_potter_a with its wares drawn again.'},
        front=True, trade='potter', theme='pottery')
    group([('stall_spice_a', 'spices'), ('stall_spice_b', 'spices, other order')], 'stall_spice', ST, {
        'stall_spice_a': 'A spice and herb seller, 2.6 wide: a low table (0.70) with bowls and cones of ground spice and jars, a bundle of cinnamon; open sacks of whole spice '
                         'rolled down on the ground in front; a pole frame behind hung with bunches of dried herbs, a red and cream cloth over its top. Every bowl and sack its own spice. Front -Z (glTF).',
        'stall_spice_b': 'As stall_spice_a with its spices and sacks drawn again.'},
        front=True, trade='spicer', theme='spice', counter=0.70)
    group([('barrow_baker_a', 'loaves'), ('barrow_baker_b', 'covered')], 'barrow_baker', ST + ['street'], {
        'barrow_baker_a': 'A baker\'s barrow, 2.2 long along X (handles to -X): a handcart with a tray heaped with round, long and plaited loaves, a cloth thrown back, a basket of rolls and a pole of pretzels.',
        'barrow_baker_b': 'The barrow with its cloth humped over most of the loaves and a flour sack slumped at its foot (+X).'},
        trade='baker', theme='bread', attach=['street', 'beside_door'])
    group([('handcart_a', 'empty'), ('handcart_b', 'loaded')], 'handcart', ['market_street', MK, 'street', 'yard'], {
        'handcart_a': 'A small two-wheeled push cart, 2.2 long along X (handles to -X, resting on a leg), a basket and a loose board on its bed.',
        'handcart_b': 'The push cart loaded with a crate, a keg and sacks.'}, cluster=['market', 'yard'])
    group([('crate_stack_a', 'three high'), ('crate_stack_b', 'four high'), ('crate_stack_c', 'four high, other crates')], 'crate_stack', ['market_street', MK, 'yard', 'quay', 'wall_base'], {
        'crate_stack_a': 'Crates stacked three high, every one its own size and set a little askew, some weathered grey, an open one of produce on top, a sack lying at its foot. Against a wall or a stall\'s back.',
        'crate_stack_b': 'Four high: about 2.0 tall, so it hides a little behind it.', 'crate_stack_c': 'Four high, drawn again.'},
        attach=['wall_base', 'street', 'yard'], cluster=['market', 'yard', 'cellar'])
    group([('sacks_spilled_a', 'grain'), ('sacks_spilled_b', 'flour')], 'sacks_spilled', ['market_street', MK, 'yard', 'mill'], {
        'sacks_spilled_a': 'A grain sack burst on its side, the grain fanned out over the ground with a scoop in it, two full sacks and an open one behind.',
        'sacks_spilled_b': 'Flour sacks on a pallet, one fallen off and split white over the paving, a measure of flour beside it.'}, cluster=['market', 'yard'])
    group([('basket_pole_a', 'basket seller'), ('basket_pole_b', 'yoke set down')], 'basket_pole', ['market_street', MK], {
        'basket_pole_a': 'A basket-seller\'s pole across two forked posts at 1.9, 2.6 long along X, hung with baskets of every size; nested baskets and a pannier on the ground before it.',
        'basket_pole_b': 'A carrying yoke set down across its two baskets, apples in one and cabbages in the other, 2.1 long along X.'})
    group([('stall_lean_a', 'cobbler'), ('stall_lean_b', 'chandler')], 'stall_lean', ['market_street', 'street'], {
        'stall_lean_a': 'A stall built onto a house front, 2.6 wide and 1.5 out: a boarded pent roof hung off the wall at 2.75 on iron stays, falling to two front posts, '
                        'a counter between them with shoes in pairs, boots hung from the eave, a stool at +X: a cobbler\'s. Stand it at a shopfront or window bay, its origin on the wall face.',
        'stall_lean_b': 'The same stall as a chandler\'s: bunches of candles hung by their wicks, coils of rope, a tub of tallow, a lantern.'},
        attach=['wall_base', 'beside_door'], front=True, origin='the wall face at ground; the stall runs out 1.5 along -Z (glTF)')
