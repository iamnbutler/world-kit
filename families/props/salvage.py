# The breakers' yard and the anchor smith's on the Strand (requests anchor_a, chain_heap_a, timber_salvage_a, figurehead_a):
# a ship's anchor lying on the quay and one stood up half-forged, a heap of anchor chain, salvaged ship timbers stacked and
# heaped, and a carved figurehead off a wreck. Executed by families/props/build.py into its own namespace (it uses that
# file's parts and materials), kept apart so other work on build.py doesn't collide with it.
GREY_OAK = 'stone.302'   # old timber gone grey (props/weathered_wood): the inner faces of salvaged planking
BLACK_IRON = 'ink.302'    # flat ink: fresh-forged iron still black from the fire (the burrow mouth's flat ink, reused)

def bx(mat, lo, hi, grain=0):
    """A box as a hull, so it can be moved and turned with the hulls."""
    return hull(mat, [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])], grain)

def xf(parts, f):
    """Map every point of a list of hull parts through f."""
    return [('hull', p[1], [f(q) for q in p[2]], p[3]) for p in parts]

def rot_z(a, c=(0.0, 0.0)):
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    return lambda q: (c[0] + (q[0] - c[0]) * ca - (q[1] - c[1]) * sa, c[1] + (q[0] - c[0]) * sa + (q[1] - c[1]) * ca, q[2])

def rot_x(a, c=(0.0, 0.0)):
    """Turn about the X axis through (y, z) = c by a degrees (+Y toward +Z)."""
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    return lambda q: (q[0], c[0] + (q[1] - c[0]) * ca - (q[2] - c[1]) * sa, c[1] + (q[1] - c[0]) * sa + (q[2] - c[1]) * ca)

def minz(parts): return min(q[2] for p in parts for q in p[2])

# ---------------------------------------------------------------- chain
CH_L, CH_W, CH_BAR = 0.40, 0.26, 0.08   # a heavy link: big enough that its eye shows at 34 px per unit
CH_PITCH = CH_L - 2 * CH_BAR

def _unit(v):
    n = math.sqrt(sum(c * c for c in v)) or 1.0
    return [c / n for c in v]

def _cross(a, b): return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]

def link(mat, c, t, n, n_seg=6):
    """One oval link centred at c: long axis t, short axis n (unit vectors), its bar CH_BAR thick across both."""
    b = _cross(t, n)
    ps = []
    for i in range(n_seg):
        pts = []
        for a in (2 * math.pi * (i - 0.5) / n_seg, 2 * math.pi * (i + 0.5) / n_seg):
            for ru, rv in ((CH_L / 2, CH_W / 2), (CH_L / 2 - CH_BAR, CH_W / 2 - CH_BAR)):
                u, v = ru * math.cos(a), rv * math.sin(a)
                for s in (-CH_BAR / 2, CH_BAR / 2):
                    pts.append(tuple(c[k] + u * t[k] + v * n[k] + s * b[k] for k in range(3)))
        ps.append(hull(mat, pts, 0))
    return ps

def path_every(path, step):
    """Points every `step` along a polyline."""
    out = [path[0]]; carry = 0.0
    for a, b in zip(path, path[1:]):
        seg = math.dist(a, b); d = step - carry
        while d <= seg:
            out.append(tuple(a[k] + (b[k] - a[k]) * d / seg for k in range(3))); d += step
        carry = seg - (d - step)
    return out

def link_chain(mat, path, roll_seed=0, flat_first=True, edge_mat=None):
    """Links along a path, every other one turned on edge. A link is flat when its eye faces up."""
    pts = path_every(path, CH_PITCH); j = rnd(roll_seed + 5); ps = []
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        c = tuple((a[k] + b[k]) / 2 for k in range(3))
        t = _unit([b[k] - a[k] for k in range(3)])
        side = _unit(_cross([0, 0, 1], t)) if abs(t[2]) < 0.95 else [1, 0, 0]
        up = _cross(t, side)
        r = math.radians((j() - 0.5) * 30)
        flat = (i % 2 == 0) == flat_first
        base, other = (side, up) if flat else (up, side)
        n = [base[k] * math.cos(r) + other[k] * math.sin(r) for k in range(3)]
        ps += link(mat if flat else (edge_mat or mat), c, t, n)
    return ps

def chain_heap():
    """A heap of heavy chain about 1.4 x 1.0 x 0.5, flaked down as it was paid out of a hawse: runs of chain lying side by
    side along X, turning at their ends, in three tiers each stepped in and laid over the one below, so the links show
    in rows; one end trails out across the ground toward +X, the other lies over the top of the heap."""
    j = rnd(211)
    path = [(0.95, -0.42, CH_BAR / 2 + 0.005), (0.78, -0.40, CH_BAR / 2 + 0.01)]   # the trailing end
    for tier, (ys, hx) in enumerate((((-0.40, -0.13, 0.14, 0.41), 0.50), ((0.27, 0.0, -0.27), 0.36), ((0.0,), 0.22))):
        z = CH_BAR / 2 + 0.02 + 0.14 * tier
        for i, y in enumerate(ys):
            sx = 1 if (i + tier) % 2 == 0 else -1
            path += [(sx * (hx + 0.04 * j()), y + 0.03 * (j() - 0.5), z + 0.02 * j()), (-sx * (hx + 0.04 * j()), y + 0.03 * (j() - 0.5), z + 0.02 * j())]
    path += [(0.22, 0.12, 0.36), (0.40, 0.30, 0.22), (0.55, 0.46, CH_BAR / 2 + 0.02)]   # the other end, slid down the heap's flank
    core = hull(BLACK_IRON, [(sx * 0.48, sy * 0.36, 0.0) for sx in (-1, 1) for sy in (-1, 1)] + [(sx * 0.30, sy * 0.20, 0.22) for sx in (-1, 1) for sy in (-1, 1)], 0)
    return [core] + link_chain(IRON, path, roll_seed=3, edge_mat=BLACK_IRON)   # a dark core under the tiers shows through the links' eyes

# ---------------------------------------------------------------- the anchor
AN_L = 2.40            # shank, crown to the eye
AN_R = 0.78            # the arms' arc: centred on the shank AN_R above the crown
AN_STOCK = AN_L - 0.24 # where the stock crosses the shank

def anchor_parts(mat=IRON, stock=True, palms=(True, True), ring=True):
    """An admiralty anchor standing on its crown: shank up +Z, arms in the X-Z plane curving up from the crown,
    a broad palm on each, a tapered timber stock across along Y near the top, the ring through the eye.
    Returns named groups (lists of hulls) so the pose can find what touches the ground."""
    z0 = 0.10
    P = lambda a, off, s: (s * (AN_R + off) * math.cos(math.radians(a)), 0.0, z0 + AN_R + (AN_R + off) * math.sin(math.radians(a)))
    G = {'shank': [lathe(mat, [(z0, 0.10), (AN_L - 0.16, 0.072)], 8, rot=22.5, grain=3),
                   lathe(mat, [(AN_L - 0.18, 0.08), (AN_L - 0.02, 0.085), (AN_L + 0.02, 0.06)], 8, rot=22.5, grain=0)],   # the eye's boss
         'crown': [hull(mat, [(sx * 0.20, sy * 0.085, z) for sx in (-1, 1) for sy in (-1, 1) for z in (z0 + 0.02, z0 + 0.16)]
                         + [(0.0, sy * 0.08, 0.0) for sy in (-1, 1)] + [(sx * 0.08, sy * 0.08, z0 + 0.26) for sx in (-1, 1) for sy in (-1, 1)])]}
    angs = [-90, -72, -54, -36, -20]
    for s, key in ((1, 'arm+'), (-1, 'arm-')):
        arm = []
        for i, (a0, a1) in enumerate(zip(angs, angs[1:])):
            p0, p1 = P(a0 - 2, 0, s), P(a1 + 2, 0, s)
            w = 0.15 - 0.012 * i
            arm.append(stick(mat, p0, p1, 0.13 - 0.008 * i, w))
        if palms[0 if s > 0 else 1]:
            arm.append(hull(mat, [(x, sy * 0.05, z) for sy in (-1, 1) for x, _, z in
                                  (P(-44, -0.04, s), P(-44, 0.04, s), P(-26, -0.19, s), P(-26, 0.19, s), P(-14, -0.12, s), P(-14, 0.12, s), P(-3, 0.0, s))], 0))
        else:   # the palm not yet fitted: the arm ends square, a scarf cut to take it
            arm.append(stick(mat, P(-22, 0, s), P(-12, 0, s), 0.10, 0.12))
        G[key] = arm
    if stock:
        G['stock'] = [lathe(TIMBER, [(-1.10, 0.10), (-0.20, 0.205), (0.20, 0.205), (1.10, 0.10)], 4, axis='y', rot=45, c=(0, 0, AN_STOCK), grain=2)]
        G['bands'] = [lathe(mat, [(y0, r), (y0 + 0.06, r)], 4, axis='y', rot=45, c=(0, 0, AN_STOCK), grain=0)
                      for y0, r in ((-0.30, 0.215), (0.24, 0.215), (-0.90, 0.135), (0.84, 0.135))]
    if ring:
        G['ring'] = ring(mat, [(-0.035, 0.24), (0.035, 0.24)], 0.075, 12, axis='y', c=(0, 0, AN_L + 0.16), grain=0)
    return G

def anchor_lying():
    """The anchor as it lies on a quay: the stock flat on the ground across the shank, so the arms stand on edge, the
    lower palm resting on the ground and the upper one raised; the ring folded down flat and a stub of link_chain from it.
    The shank runs along Y, the crown at +Y up in the air, the stock along X."""
    G = anchor_parts(ring=False)
    turn = rot_z(90)
    def pose(th):
        f = rot_x(90 + th)
        return {k: xf(xf(v, turn), f) for k, v in G.items()}
    lo, hi = 5.0, 60.0
    for _ in range(40):   # tip it until the lower palm and the stock (or the shank's end) touch the ground together
        th = (lo + hi) / 2; Q = pose(th)
        low = min(minz(Q['arm+']), minz(Q['arm-']))
        if low < min(minz(Q['stock']), minz(Q['shank'])): lo = th
        else: hi = th
    Q = pose(th)
    ground = min(minz(v) for v in Q.values())
    ps = [p for v in Q.values() for p in xf(v, lambda q: (q[0], q[1], q[2] - ground))]
    # the eye: where the ring lies folded down on the ground, and the link_chain off it
    ey = rot_x(90 + th)((0.0, 0.0, AN_L))[1]
    ps += ring(IRON, [(0.0, 0.24), (0.075, 0.24)], 0.075, 12, c=(0.0, ey - 0.20, 0.0), grain=0)
    ps += link_chain(IRON, [(0.0, ey - 0.40, CH_BAR / 2), (0.10, ey - 0.62, CH_BAR / 2), (0.34, ey - 0.78, CH_BAR / 2), (0.60, ey - 0.84, CH_BAR / 2)], roll_seed=9, flat_first=False)
    ys = [q[1] for p in ps for q in p[2]]
    return xf(ps, lambda q: (q[0], q[1] - (max(ys) + min(ys)) / 2, q[2]))

def anchor_forging():
    """A new anchor stood up on its crown in the smith's yard, half-forged and still black: no stock or ring yet, one
    palm not yet fitted (it lies on the ground by the block). The crown sits in a notched baulk along X and two shores
    lean in to the shank from either side."""
    G = anchor_parts(BLACK_IRON, stock=False, palms=(True, False), ring=False)
    ps = [p for v in G.values() for p in xf(v, lambda q: (q[0], q[1], q[2] + 0.16))]
    ps += [(TIMBER, (-0.55, -0.22, 0.0), (0.55, 0.22, 0.12), 'x'),                      # the baulk the crown sits in
           (TIMBER, (-0.55, -0.22, 0.12), (-0.18, 0.22, 0.20), 'x'), (TIMBER, (0.18, -0.22, 0.12), (0.55, 0.22, 0.20), 'x')]
    for sx, sy in ((1, 1), (-1, -1)):   # two shores from the ground on the diagonals, clamped to the shank by an iron band
        ps += [stick(TIMBER, (sx * 0.62, sy * 0.70, 0.0), (sx * 0.07, sy * 0.08, 1.62), 0.09),
               (TIMBER, (sx * 0.62 - 0.12, sy * 0.70 - 0.12, 0.0), (sx * 0.62 + 0.12, sy * 0.70 + 0.12, 0.05), None)]   # a sole board under its foot
    ps.append(lathe(IRON, [(1.56, 0.115), (1.70, 0.115)], 8, rot=22.5, grain=0))
    # the loose palm, lying flat on the ground beside the baulk
    palm = [(0.0, 0.04), (0.0, -0.04), (0.20, 0.19), (0.20, -0.19), (0.34, 0.12), (0.34, -0.12), (0.46, 0.0)]
    ps.append(hull(BLACK_IRON, [(0.70 + u * 0.94 - v * 0.34, -0.52 + u * 0.34 + v * 0.94, z) for u, v in palm for z in (0.0, 0.08)], 0))
    return ps

# ---------------------------------------------------------------- salvaged ship timbers
def plank(top, lo, hi, tar_up=False, holes=True, seed=1):
    """A length of a ship's outer planking lying flat along X: tarred on its outer face, its inner face weathered grey
    and pierced by treenail holes in pairs at each frame it was fastened to. tar_up: lying outer face up."""
    (x0, y0, z0), (x1, y1, z1) = lo, hi
    t = 0.022
    ps = [(TAR, (x0, y0, z1 - t if tar_up else z0), (x1, y1, z1 if tar_up else z0 + t), 'x'),
          (GREY_OAK if tar_up else top, (x0, y0, z0 if tar_up else z0 + t), (x1, y1, z1 - t if tar_up else z1), 'x')]
    if holes and not tar_up:
        j = rnd(seed); x = x0 + 0.14 + 0.10 * j(); ym = (y0 + y1) / 2
        while x < x1 - 0.10:
            for dy in (-0.055, 0.055):
                ps.append(('ink', (x - 0.03, ym + dy - 0.03, z1), (x + 0.03, ym + dy + 0.03, z1 + 0.004), None))
            x += 0.34 + 0.06 * j()
    return ps

def frame_arc(mat, x0, x1, y, z, rise, w=0.15, d=0.14, skew=0.0, n=6):
    """A ship's frame (a rib) lying on its side, resting on its two ends so its curve arches up: x0..x1 along X at y.
    skew tips the arch toward one end (a frame's curve is never even)."""
    pts = []
    for i in range(n + 1):
        f = i / n; x = x0 + (x1 - x0) * f
        pts.append((x, y, z + d / 2 + rise * math.sin(math.pi * f) * (1 + skew * (f - 0.5))))
    ps = []
    for a, b in zip(pts, pts[1:]):
        t = _unit([b[k] - a[k] for k in range(3)])
        ps.append(stick(mat, tuple(a[k] - t[k] * 0.025 for k in range(3)), tuple(b[k] + t[k] * 0.025 for k in range(3)), w, d))
    return ps

def knee(mat, arm, leg, t=0.14, s=0.17):
    """A grown knee in its own frame: one arm along +X on the ground, the leg up +Z, a throat across the inside corner,
    t thick along Y about y = 0."""
    return [bx(mat, (0.0, -t / 2, 0.0), (arm, t / 2, s), 1), bx(mat, (0.0, -t / 2, 0.0), (s, t / 2, leg), 3),
            hull(mat, [(x, y, z) for y in (-t / 2, t / 2) for x, z in ((s, s), (s + 0.30, s), (s, s + 0.26), (s + 0.12, s + 0.10))], 1)]

def timber_stack():
    """Salvaged timbers stickered in a pile 3.0 x 1.6 x 1.2, long along X: three bearers; a length of keel with its
    scarf and bolt stubs and three courses of planking, tarred faces down and treenail holes showing; stickers
    across; on top three frames arching up and two knees, one stood up. A short futtock leans on the -X end."""
    ps = [(TIMBER, (x - 0.08, -0.76, 0.0), (x + 0.08, 0.76, 0.14), 'y') for x in (-1.12, -0.04, 1.04)]
    # the keel along the back (+Y), its scarfed end stepped down at +X, iron bolt stubs along its top
    ps += [(TIMBER, (-1.48, 0.38, 0.14), (1.10, 0.72, 0.48), 'x'), (TIMBER, (1.10, 0.38, 0.14), (1.47, 0.72, 0.30), 'x')]
    ps += [(IRON, (x - 0.03, 0.52, 0.48), (x + 0.03, 0.58, 0.53), None) for x in (-1.20, -0.55, 0.15, 0.80)]
    # planking in front of it: three courses, stickered
    z = 0.14; j = rnd(215)
    for course in range(3):
        y = -0.74 + 0.03 * j()
        while y < 0.10:
            w = 0.22 + 0.06 * j()
            x0 = -1.42 + 0.12 * j() + (0.20 if course == 2 else 0.0); x1 = 1.36 - 0.14 * j() - (0.15 if course == 2 else 0.0)
            ps += plank(GREY_OAK, (x0, y, z), (x1, min(y + w, 0.30), z + 0.08), tar_up=(course == 2 and int(y * 10) % 2 == 0) or (course == 1 and j() < 0.4), seed=course * 7 + int(y * 100))
            y += w + 0.025
        z += 0.08
        ps += [(TIMBER, (x - 0.035, -0.74, z), (x + 0.035, 0.32 if course < 2 else 0.74, z + 0.04), 'y') for x in (-1.12, -0.04, 1.04)]   # stickers
        z += 0.04
    # z is now 0.50: the keel's top is under the last stickers. Frames arching on top, one weathered grey
    ps += frame_arc(TIMBER, -1.30, 0.95, -0.46, z, 0.50, skew=0.6)
    ps += frame_arc(GREY_OAK, -1.10, 1.05, -0.24, z, 0.42, skew=-0.4)
    ps += frame_arc(TIMBER, -0.95, 0.90, -0.02, z, 0.34, skew=0.3)
    # two knees on the keel side: one stood up with its leg in the air, one lying on its side
    ps += xf(knee(TIMBER, 0.72, 0.58), lambda q: (q[0] + 0.05, q[1] + 0.52, q[2] + z))
    ps += xf(knee(TIMBER, 0.62, 0.50), lambda q: (-0.35 - q[0], 0.40 + q[2], z + 0.07 + q[1]))
    # a futtock leaning against the -X end
    ps.append(stick(TIMBER, (-1.52, -0.30, 0.0), (-1.36, -0.12, 0.78), 0.15, 0.13))
    ps.append(stick(TIMBER, (-1.36, -0.12, 0.76), (-1.30, 0.02, 1.02), 0.14, 0.12))
    return ps

def strake(top, a, b, w=0.24, roll=0.0, tar_up=False):
    """One long strake from a to b (its centre line, the bottom face), w wide, rolled about its length by roll degrees."""
    t = _unit([b[k] - a[k] for k in range(3)])
    side = _unit(_cross([0, 0, 1], t)); up = _cross(t, side)
    r = math.radians(roll)
    s = [side[k] * math.cos(r) + up[k] * math.sin(r) for k in range(3)]
    n = [up[k] * math.cos(r) - side[k] * math.sin(r) for k in range(3)]
    def slab(m, h0, h1):
        return hull(m, [tuple(p[k] + u * w / 2 * s[k] + h * n[k] for k in range(3)) for p in (a, b) for u in (-1, 1) for h in (h0, h1)], 1)
    return [slab(TAR, 0.05, 0.072), slab(top, 0.0, 0.05)] if tar_up else [slab(TAR, 0.0, 0.022), slab(top, 0.022, 0.072)]

def strake_heap():
    """A loose heap of strakes stripped off a hull, about 3.0 x 1.3 x 0.5: long planks thrown down across one another,
    the lower ones flat, the upper ones propped on them at a slant, a few lying tarred face up."""
    ps = []
    ps += strake(GREY_OAK, (-1.45, -0.40, 0.0), (1.30, -0.28, 0.0), 0.24)
    ps += strake(GREY_OAK, (-1.30, 0.05, 0.0), (1.42, -0.02, 0.0), 0.26, tar_up=True)
    ps += strake(GREY_OAK, (-1.20, 0.40, 0.0), (1.10, 0.48, 0.0), 0.22)
    ps += strake(GREY_OAK, (-1.50, -0.10, 0.25), (1.20, 0.25, 0.072), 0.24, roll=-4)
    ps += strake(GREY_OAK, (-1.05, -0.62, 0.0), (1.35, 0.20, 0.30), 0.23, roll=6, tar_up=True)
    ps += strake(GREY_OAK, (-1.40, 0.45, 0.072), (1.05, -0.22, 0.38), 0.22, roll=-8)
    ps += strake(GREY_OAK, (-0.60, -0.55, 0.37), (1.50, 0.10, 0.072), 0.20, roll=5)
    for x, y in ((-0.80, 0.50), (0.30, 0.47), (-0.20, -0.36), (0.75, -0.30)):   # treenail holes on the flat ones
        for dy in (-0.05, 0.05): ps.append(('ink', (x - 0.03, y + dy - 0.03, 0.072), (x + 0.03, y + dy + 0.03, 0.076), None))
    return ps

# ---------------------------------------------------------------- the figurehead
FH_PAINT, FH_SASH, FH_SKIN, FH_HAIR = 'blue', 'red', 'bone', 'gold'

def figurehead():
    """The Gannet's figurehead, salvaged and propped against a wall: a woman carved to the waist rising out of a scrolled
    bracket, her skirts sweeping back into it, leaning forward as she did off the bow; her right hand at her breast, her
    left forearm held out with a gannet perched on it, wings folded. Painted blue and white with gilt hair and trim,
    flaking to grey wood. Front +Y (glTF -Z); her back is flat where she was cut off the stem: stand it to a wall."""
    j = rnd(217)
    ps = []
    # the bracket: a scrolled block, a volute each side, the sawn-off stem behind
    ps += [bx(TIMBER, (-0.22, -0.30, 0.0), (0.22, 0.20, 0.30), 2), bx(FH_HAIR, (-0.23, 0.10, 0.26), (0.23, 0.22, 0.32), 1)]
    for sx in (-1, 1):
        ps += ring(TIMBER, [(sx * 0.17, 0.13), (sx * 0.24, 0.13)], 0.07, 8, axis='x', c=(0, 0.16, 0.16), grain=0)
        ps.append(lathe(FH_HAIR, [(sx * 0.18, 0.05), (sx * 0.245, 0.05)], 6, axis='x', c=(0, 0.16, 0.16), grain=0))
    ps.append(bx(GREY_OAK, (-0.16, -0.36, 0.0), (0.16, -0.24, 1.55), 3))
    # skirts rising out of the bracket, swept back, leaning her forward
    ps.append(lathe(FH_PAINT, [(0.28, 0.25), (0.60, 0.27), (0.95, 0.23), (1.12, 0.19)], 8, sy=0.78, c=(0, -0.08, 0), lean=(0, 0.12)))
    ps.append(lathe(FH_SASH, [(1.08, 0.21), (1.18, 0.20)], 8, sy=0.82, c=(0, 0.06, 0), grain=0))
    # bodice, shoulders, the bare neck and breast painted white
    ps.append(lathe(FH_PAINT, [(1.16, 0.19), (1.36, 0.21), (1.52, 0.22)], 8, sy=0.80, c=(0, 0.08, 0), lean=(0, 0.05)))
    ps.append(hull(FH_PAINT, [(sx * 0.26, y, z) for sx in (-1, 1) for y in (0.0, 0.20) for z in (1.50, 1.60)] + [(0.0, 0.10, 1.47)]))
    ps.append(hull(FH_SKIN, [(sx * 0.13, 0.27, 1.50) for sx in (-1, 1)] + [(sx * 0.16, y, 1.63) for sx in (-1, 1) for y in (0.06, 0.24)] + [(0.0, 0.30, 1.44)]))
    ps.append(lathe(FH_SKIN, [(1.60, 0.065), (1.74, 0.06)], 6, c=(0, 0.17, 0), grain=0))
    # head turned a little to her left, toward the bird; gilt hair in a knot, falling down her back
    ps.append(blobp(FH_SKIN, (0.03, 0.22, 1.86), 0.125, sq=1.18, seed=31))
    ps.append(blobp(FH_HAIR, (0.0, 0.14, 1.93), 0.13, sq=0.95, seed=32))
    ps.append(blobp(FH_HAIR, (-0.02, 0.06, 2.02), 0.08, seed=33))
    ps.append(hull(FH_HAIR, [(sx * 0.12, y, z) for sx in (-1, 1) for y, z in ((0.10, 1.90), (-0.02, 1.88), (0.02, 1.50), (-0.08, 1.52))]))
    # right arm down, the hand at her breast
    ps += [stick(FH_SKIN, (-0.25, 0.10, 1.57), (-0.30, 0.20, 1.32), 0.095), stick(FH_SKIN, (-0.30, 0.20, 1.32), (-0.08, 0.31, 1.45), 0.085),
           blobp(FH_SKIN, (-0.06, 0.33, 1.46), 0.055, seed=34)]
    # left arm out, the forearm level and forward, the gannet perched on it
    ps += [stick(FH_SKIN, (0.25, 0.10, 1.57), (0.34, 0.24, 1.33), 0.095), stick(FH_SKIN, (0.34, 0.24, 1.33), (0.30, 0.60, 1.38), 0.085),
           blobp(FH_SKIN, (0.30, 0.63, 1.38), 0.055, seed=35)]
    ps += xf(gannet(0.0, 0.0, 0.0), lambda q: (0.30 + q[0] * 1.25, 0.42 + q[1] * 1.25, 1.43 + q[2] * 1.25))   # a size up, so it reads on her arm
    # paint flaked off: grey wood showing through on the skirts and bodice
    for k in range(9):
        z = 0.40 + 1.05 * j(); a = math.radians(-60 + 300 * j())
        r = 0.25 if z < 1.0 else 0.20
        cx, cy = r * math.cos(a), -0.08 + 0.12 * z / 1.12 + 0.78 * r * math.sin(a) + 0.01
        ps.append(hull(GREY_OAK, [(cx + dx * math.sin(a), cy - dx * math.cos(a) * 0.8, z + dz) for dx in (-0.05, 0.04) for dz in (-0.04, 0.05)]
                       + [(cx * 1.06, cy + 0.02 * math.sin(a), z)], 0))
    # propped: leant back against the wall behind (-Y), a wedge under the bracket's front
    ps = xf(ps, rot_x(-7, c=(-0.36, 0.0)))
    ps.append(hull(TIMBER, [(x, y, z) for x in (-0.20, 0.20) for y, z in ((0.0, 0.0), (0.30, 0.0), (0.24, 0.035))] + [(x, 0.0, 0.06) for x in (-0.20, 0.20)], 1))
    return ps

def gannet(x, y, z):
    """A gannet 0.42 long sitting on a perch at (x, y, z), facing +Y: white body, pale head, long pointed bill, the
    wings folded with black tips crossing over the tail."""
    ps = [hull('bone', [(x + sx * 0.075, y + dy, z + dz) for sx in (-1, 1) for dy, dz in ((-0.10, 0.02), (0.08, 0.02), (-0.08, 0.13), (0.07, 0.14))]
               + [(x, y - 0.20, z + 0.07), (x, y + 0.13, z + 0.08)]),
          blobp('bone', (x, y + 0.13, z + 0.19), 0.055, seed=41),
          hull(FH_HAIR, [(x + sx * 0.035, y + 0.14, z + 0.22) for sx in (-1, 1)] + [(x, y + 0.10, z + 0.24), (x, y + 0.17, z + 0.17)]),   # the yellow crown
          hull('steel', [(x + sx * 0.022, y + 0.17, z + dz) for sx in (-1, 1) for dz in (0.16, 0.20)] + [(x, y + 0.29, z + 0.165)])]       # the bill
    for sx in (-1, 1):   # folded wings, black at the tips
        ps += [hull('bone', [(x + sx * 0.08, y + dy, z + dz) for dy, dz in ((0.06, 0.12), (0.06, 0.05), (-0.12, 0.10), (-0.12, 0.05))]
                    + [(x + sx * 0.04, y + 0.04, z + 0.15)]),
               hull(BLACK_IRON, [(x + sx * 0.07, y - 0.10, z + 0.11), (x + sx * 0.07, y - 0.10, z + 0.05), (x + sx * 0.02, y - 0.26, z + 0.07),
                                 (x + sx * 0.04, y - 0.10, z + 0.12), (x + sx * 0.03, y - 0.24, z + 0.09)])]
    return ps

# ---------------------------------------------------------------- build and metadata
def salvage_build(B):
    B('anchor_a', anchor_lying())
    B('anchor_b', anchor_forging())
    B('chain_heap_a', chain_heap())
    B('timber_salvage_a', timber_stack())
    B('timber_salvage_b', strake_heap())
    B('figurehead_a', figurehead())

def salvage_meta(add):
    SY = ['quay', 'harbour', 'breakers_yard', 'smith_yard']
    add([('anchor_a', 'lying'), ('anchor_b', 'forging')], 'anchor', ['quay', 'yard', 'wall_base'], ['quay', 'yard'],
        anchor_a={'place': SY, 'trade': 'smith',
                  'origin': 'bottom centre; the shank runs along Z in glTF (crown toward -Z), the stock along X',
                  'note': 'A ship\'s anchor 2.2 across the stock and 2.7 long, lying as it falls on a quay: the timber stock flat on the ground, so the arms stand on edge, '
                          'one palm on the ground and the other raised 1.5 high; the ring folded down flat with a stub of link_chain. For the anchor smith\'s yard and the breakers\' quay; '
                          'pairs with chain_heap_a. Any turn.'},
        anchor_b={'place': ['smith_yard', 'yard', 'breakers_yard'], 'trade': 'smith', 'front': True,
                  'note': 'A new anchor stood up on its crown at the smith\'s, still black from the fire: shank 2.6 tall, no stock or ring yet, one palm not yet fitted '
                          '(it lies by the baulk). Sits in a notched baulk along X, two shores leaning in along Z. By the forge and anvil_a.'})
    add([('chain_heap_a', 'heap')], 'chain_heap', ['quay', 'yard', 'wall_base'], ['quay', 'yard'],
        chain_heap_a={'place': SY, 'trade': 'smith',
                      'note': 'A heap of heavy anchor link_chain 1.4 x 1.0, 0.5 high, the links big enough to read; one end trails 0.4 out toward +X. Beside anchor_a, at a quay edge or in the breakers\' yard.'})
    add([('timber_salvage_a', 'stacked'), ('timber_salvage_b', 'heap of strakes')], 'timber_salvage', ['quay', 'yard', 'wall_base'], ['quay', 'yard'],
        timber_salvage_a={'place': ['breakers_yard', 'quay', 'harbour', 'shipyard'], 'trade': 'shipwright', 'origin': 'bottom centre; the pile runs along X',
                          'note': 'Timbers stripped from a hull, stickered in a pile 3.0 x 1.6, 1.1 high: a length of keel along the back (+Z in glTF), three courses of tarred planking '
                                  'with treenail holes, three frames arching on top, two knees, a futtock leant on the -X end. Beside ship_hull_stripped_a, its stripped side toward the pile.'},
        timber_salvage_b={'place': ['breakers_yard', 'quay', 'harbour', 'shipyard'], 'trade': 'shipwright', 'origin': 'bottom centre; the strakes run along X',
                          'note': 'A lighter heap of strakes 3.0 x 1.3, 0.5 high, thrown down across one another, some tarred face up. Beside timber_salvage_a or alone.'})
    add([('figurehead_a', 'propped')], 'figurehead', ['wall_base', 'yard'], ['quay', 'yard'],
        figurehead_a={'place': ['breakers_yard', 'quay', 'inn', 'tavern_front', 'yard'], 'front': True,
                      'origin': 'bottom centre of the bracket; her back (+Z in glTF) is flat and leans back 7 degrees',
                      'note': 'The Gannet\'s figurehead, salvaged: a woman carved to the waist with a gannet on her outstretched arm, blue and white with gilt hair, '
                              'paint flaking, 2.1 tall. Stand it with its back to a wall or the end of timber_salvage_a, the origin 0.4 out, facing out (-Z in glTF).'})
