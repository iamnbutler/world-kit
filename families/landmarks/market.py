# The market district's landmark pieces: the two-storey market hall's arcade (as slices), the ridge turret over its
# room, and the weighhouse. Executed by families/landmarks/build.py into its own namespace (it uses that file's parts
# and materials), kept apart so other work on build.py doesn't collide with it.
#
# The two-storey market hall: an open ground floor (the market) under a room (the court, the guild's hall), on the
# house2 plan. The slices here are the ground storey only, 7.5 deep (the wall lines at y = +-3.75), with their top
# plates at STOREY_GROUND; the room above is the houses family's jettied upper storey (wall_frame_post_u bays,
# wall_corner_out_u_j45 corners and jetty_joists_a along every side, 8.4 deep) under an s84 roof, as house2 lays them,
# so the room takes a house style and lit windows like any house. A hall of n bays is
# hall_market_l + (n - 2) x hall_market_mid_* + hall_market_r (2 to 5 bays, 5.0 to 12.5 long); hall_turret_a sits on
# its ridge. Both long sides and both ends are open: a hall stands on a square and is seen from every side.
HM_D = 3.75                  # half the depth: the wall lines (the posts' and piers' outer faces)
HM_TOP = STOREY_GROUND       # top of the plates, where jetty_joists_a sit
HM_PL = HM_TOP - 0.24        # underside of the plates

def hm_x(kind, side, end, seam=1.25):
    """How far a member reaches toward one side of a slice: to its own end (an l or r end) or to the seam."""
    return (end if kind == 'end' else seam) * side

def quad_y(mat, pts4, y0, y1, grain=0):
    """A convex quad in the X-Z plane, (x, z) x4, made solid from y0 to y1."""
    return hull(mat, [(x, y, z) for x, z in pts4 for y in (y0, y1)], grain)

def quad_x(mat, pts4, x0, x1, grain=0):
    """The same for a quad in the Y-Z plane, (y, z) x4, solid from x0 to x1."""
    return hull(mat, [(x, y, z) for y, z in pts4 for x in (x0, x1)], grain)

def arch_brace(u_face, sgn, d0, d1, plane):
    """A curved arch brace from a post's face (at u_face, curving toward sgn) up into the plate's underside,
    spanning d0..d1 in depth."""
    Q = quad_y if plane == 'x' else quad_x
    return [Q(TIMBER, q, d0, d1, 1) for q in arch_quads(u_face, sgn)]

def hm_pad(x0, x1, y0, y1):
    return (ASHLAR, (x0, y0, 0.0), (x1, y1, 0.24), None)

def hall_timber(left, right, var='a'):
    """One bay of the timber hall: oak posts on stone pads at the wall lines, a top plate each side up to
    HM_TOP, an arch brace either side of each post under the plate, a tie beam across at each post line.
    left/right: 'end' (a corner post and the end's own posts, plate and braces) or 'half' (half a post on the seam)."""
    ps = []
    PW, PADW = 0.30, 0.46
    for kind, side in ((left, -1), (right, 1)):
        if kind == 'end':
            xa, xb = sorted((side * 1.25, side * (1.25 - PW)))              # posts flush with the end line
            pa, pb = sorted((side * 1.25 + side * 0.06, side * (1.25 - PADW) + side * 0.06))
        else:
            xa, xb = sorted((side * 1.25, side * (1.25 - PW / 2)))          # half a post on the seam
            pa, pb = sorted((side * 1.25, side * (1.25 - PADW / 2)))
        for sy in (-1, 1):
            ya, yb = sorted((sy * HM_D, sy * (HM_D - PW)))
            qa, qb = sorted((sy * (HM_D + 0.06), sy * (HM_D - PADW + 0.06)))
            ps += [hm_pad(pa, pb, qa, qb), (TIMBER, (xa, ya, 0.24), (xb, yb, HM_PL), 'z')]
            # arch braces off this post along the long side, into this bay
            ps += arch_brace(side * (1.25 - (PW if kind == 'end' else PW / 2)), -side, ya + 0.09, yb - 0.09, 'x')
        # the tie beam across at this post line, its braces down the posts
        ta, tb = sorted((side * 1.25, side * (1.25 - (0.24 if kind == 'end' else 0.12))))
        ps.append((TIMBER, (ta, -HM_D, HM_PL - 0.10), (tb, HM_D, HM_PL + 0.06), 'y'))
        if kind == 'end':
            # the end's own posts at y = +-1.25, the end plate, and arch braces across the end
            for yc in (-1.25, 1.25):
                ps += [hm_pad(pa, pb, yc - PADW / 2, yc + PADW / 2), (TIMBER, (xa, yc - PW / 2, 0.24), (xb, yc + PW / 2, HM_PL), 'z')]
            ps.append((TIMBER, (xa, -HM_D, HM_PL), (xb, HM_D, HM_TOP), 'y'))
            for yf, sg in ((-HM_D + PW, 1), (-1.25 + PW / 2, 1), (-1.25 - PW / 2, -1), (1.25 - PW / 2, -1), (1.25 + PW / 2, 1), (HM_D - PW, -1)):
                ps += arch_brace(yf, sg, xa + 0.09, xb - 0.09, 'y')
    lo, hi = hm_x(left, -1, 1.25), hm_x(right, 1, 1.25)
    for sy in (-1, 1):
        ya, yb = sorted((sy * HM_D, sy * (HM_D - 0.26)))
        ps.append((TIMBER, (lo, ya, HM_PL), (hi, yb, HM_TOP), 'x'))                        # the top plate
    if var == 'b':
        ps += hall_stair()
    if var == 'c':
        ps += hall_bench(-1)
    return ps

def arch_quads(u_face, sgn, R=0.78, zs=HM_PL - 0.70, t=0.12):
    """A quarter ring R across and t thick, from vertical at u_face (rising from zs) to level under the plate, in
    five convex segments."""
    out = []
    for k in range(5):
        a0, a1 = math.pi / 2 * k / 5, math.pi / 2 * (k + 1) / 5
        P_ = lambda a, r: (u_face + sgn * (R - r * math.cos(a)), min(zs + r * math.sin(a) * (HM_PL - zs) / R, HM_PL + 0.02))
        out.append([P_(a0, R), P_(a1, R), P_(a1, R - t), P_(a0, R - t)])
    return out

def hall_stair():
    """A steep boarded stair inside the bay, up from the floor to a trap in the room's floor: two strings, eleven
    treads, a hand rail; it climbs toward +X along the middle of the hall, its foot near -X."""
    ps, n = [], 11
    x0, x1, z1 = -1.00, 0.95, HM_TOP + 0.05
    for sy in (-0.42, 0.42):
        ps.append(rod(TIMBER, (x0, 0.10), (x1, z1), 0.16, (sy - 0.04, sy + 0.04)))
    for k in range(n):
        f = (k + 0.7) / n
        x, z = x0 + (x1 - x0) * f, 0.10 + (z1 - 0.10) * f
        ps.append((PLANK, (x - 0.09, -0.38, z - 0.04), (x + 0.09, 0.38, z + 0.02), 'y'))
    ps += [rod(TIMBER, (x0 + 0.15, 1.00), (x1, z1 + 0.85), 0.07, (0.46, 0.52)), (TIMBER, (x0 + 0.12, 0.46, 0.0), (x0 + 0.18, 0.52, 1.02), 'z')]
    ps.append(('ink', (0.55, -0.45, HM_TOP - 0.02), (1.05, 0.45, HM_TOP + 0.01), None))   # the trap's dark
    return ps

def hall_bench(sy):
    """A plank bench between the posts on one long side, for sellers and their baskets."""
    y0, y1 = sorted((sy * (HM_D - 0.30), sy * (HM_D - 0.72)))
    ps = [(PLANK, (-1.05, y0, 0.44), (1.05, y1, 0.50), 'x')]
    for x in (-0.85, 0.85):
        ps.append((TIMBER, (x - 0.05, y0 + 0.05, 0.0), (x + 0.05, y1 - 0.05, 0.44), 'z'))
    return ps

def hall_stone(left, right, var='a'):
    """One bay of the stone hall: ashlar piers at the bay lines carrying round arches on both long sides, the
    spandrels in rubble, a dressed string course to HM_TOP; at an end, three arches across the end too.
    var 'b': a low wall with a coping in the -Y arch, a seat for traders."""
    ps = []
    PW = 0.70              # piers: heavy, so the storey over them stands on masonry, not legs
    SPR = 1.60             # springing: low, so a solid band of wall runs over the crowns (2.50) under the course
    def arcade(u0, u1, d0, d1, plane):
        """An arch between pier faces u0 < u1 in a wall from depth d0 to d1: spandrels to the course, a ring."""
        out = []
        R = (u1 - u0) / 2; uc = (u0 + u1) / 2; n = 8
        Q = quad_y if plane == 'x' else quad_x
        for k in range(n):
            t0, t1 = math.pi * k / n, math.pi * (k + 1) / n
            a0, a1 = (uc - R * math.cos(t0), SPR + R * math.sin(t0)), (uc - R * math.cos(t1), SPR + R * math.sin(t1))
            out.append(Q(STONE, [a0, a1, (a1[0], HM_PL), (a0[0], HM_PL)], d0, d1, 0))
            ri = R + 0.18
            b0, b1 = (uc - ri * math.cos(t0), SPR + ri * math.sin(t0)), (uc - ri * math.cos(t1), SPR + ri * math.sin(t1))
            out.append(Q(ASHLAR, [a0, a1, b1, b0], d0 - 0.03, d1 + 0.03, 0))
        return out
    def pier(x0, x1, y0, y1):
        return [(STONE, (x0, y0, 0.0), (x1, y1, SPR - 0.14), None),
                (ASHLAR, (x0 - 0.04, y0 - 0.04, SPR - 0.14), (x1 + 0.04, y1 + 0.04, SPR), None),       # impost
                (ASHLAR, (x0 - 0.04, y0 - 0.04, 0.0), (x1 + 0.04, y1 + 0.04, 0.30), None),              # plinth
                (STONE, (x0, y0, SPR), (x1, y1, HM_PL), None)]
    faces = {}
    for kind, side in ((left, -1), (right, 1)):
        faces[side] = side * (1.25 - (PW if kind == 'end' else PW / 2))
        xa, xb = sorted((side * 1.25, faces[side]))
        for sy in (-1, 1):
            ya, yb = sorted((sy * HM_D, sy * (HM_D - PW)))
            ps += pier(xa, xb, ya, yb)
        if kind == 'end':
            for yc in (-1.25, 1.25):
                ps += pier(xa, xb, yc - PW / 2, yc + PW / 2)
            # three arches across the end, between the corner piers and the end's own piers
            for u0, u1 in ((-HM_D + PW, -1.25 - PW / 2), (-1.25 + PW / 2, 1.25 - PW / 2), (1.25 + PW / 2, HM_D - PW)):
                ps += arcade(u0, u1, xa, xb, 'y')
            ps.append((ASHLAR, (xa - 0.08 if side < 0 else xa, -HM_D - 0.08, HM_PL), (xb if side < 0 else xb + 0.08, HM_D + 0.08, HM_TOP), 'y'))   # the end's course
    for sy in (-1, 1):
        ya, yb = sorted((sy * HM_D, sy * (HM_D - PW)))
        ps += arcade(faces[-1], faces[1], ya, yb, 'x')
        lo, hi = hm_x(left, -1, 1.25 + 0.08), hm_x(right, 1, 1.25 + 0.08)
        ca, cb = sorted((sy * (HM_D + 0.08), sy * (HM_D - PW)))
        ps.append((ASHLAR, (lo, ca, HM_PL), (hi, cb, HM_TOP), 'x'))                       # the string course
    if var == 'b':
        y0, y1 = -HM_D, -HM_D + PW - 0.04
        ps += [(STONE, (faces[-1], y0, 0.0), (faces[1], y1, 0.52), None), (ASHLAR, (faces[-1], y0 - 0.04, 0.52), (faces[1], y1 + 0.06, 0.62), None)]
    if var == 'c':
        ps += hall_stair()
    return ps

# ---------------------------------------------------------------- the ridge turret
# Origin: the top of an s84 roof's ridge cap (the bell-cote's rule). Its stem drops 1.4 into the roof.
def hall_turret():
    """A louvred timber turret on the hall's ridge: a boarded stem, a belfry stage open on all four sides with louvre
    boards and a small bell, a clock dial on the two faces across the ridge (so the four views differ), an
    ogee-ish lead cap of two pitches, a gilt ball and a vane."""
    S = 0.62                 # half width of the stem
    ps = [(PLANK, (-S, -S, -1.40), (S, S, 0.70), 'z'),
          (TIMBER, (-S - 0.06, -S - 0.06, 0.62), (S + 0.06, S + 0.06, 0.76), None)]
    z0, z1 = 0.76, 1.78
    for sx in (-1, 1):
        for sy in (-1, 1):
            ps.append((TIMBER, (sx * S - 0.08, sy * S - 0.08, z0), (sx * S + 0.08, sy * S + 0.08, z1), 'z'))   # corner posts
    ps.append(('ink', (-S + 0.10, -S + 0.10, z0), (S - 0.10, S - 0.10, z1), None))                               # the dark inside
    for k in range(4):   # louvres on every face
        z = z0 + 0.16 + k * 0.22
        ps += [(PLANK, (-S + 0.08, -S - 0.02, z), (S - 0.08, -S + 0.10, z + 0.10), 'x'), (PLANK, (-S + 0.08, S - 0.10, z), (S - 0.08, S + 0.02, z + 0.10), 'x'),
               (PLANK, (-S - 0.02, -S + 0.08, z), (-S + 0.10, S - 0.08, z + 0.10), 'y'), (PLANK, (S - 0.10, -S + 0.08, z), (S + 0.02, S - 0.08, z + 0.10), 'y')]
    ps.append((TIMBER, (-S - 0.08, -S - 0.08, z1), (S + 0.08, S + 0.08, z1 + 0.12), None))
    # clock dials on the faces across the ridge (+-Y here), on the stem
    for sy in (-1, 1):
        ps.append(lathe('bone', [(sy * S, 0.38), (sy * (S + 0.05), 0.38)], 12, axis='y', c=(0, 0, 0.05), grain=0))
        ps += [rod('ink', (0.0, 0.05), (0.0, 0.32), 0.05, sorted((sy * (S + 0.05), sy * (S + 0.08)))),
               rod('ink', (0.0, 0.05), (0.20, -0.05), 0.05, sorted((sy * (S + 0.05), sy * (S + 0.08))))]
    # the cap: a steep lower pitch flaring out, then a spike
    zc = z1 + 0.12
    ps.append(hull('steel.601', [(sx * (S + 0.22), sy * (S + 0.22), zc) for sx in (-1, 1) for sy in (-1, 1)]
                   + [(sx * 0.34, sy * 0.34, zc + 0.55) for sx in (-1, 1) for sy in (-1, 1)], 4))
    ps.append(hull('steel.601', [(sx * 0.34, sy * 0.34, zc + 0.55) for sx in (-1, 1) for sy in (-1, 1)] + [(0, 0, zc + 1.55)], 4))
    ps += [lathe('gold', [(zc + 1.50, 0.0), (zc + 1.56, 0.08), (zc + 1.66, 0.09), (zc + 1.76, 0.0)], 8, grain=0),
           (IRON, (-0.025, -0.025, zc + 1.70), (0.025, 0.025, zc + 2.25), None),
           ('gold', (-0.02, 0.02, zc + 2.02), (0.02, 0.38, zc + 2.16), None), hull('gold', [(0, 0.38, zc + 2.0), (0, 0.38, zc + 2.18), (0, 0.50, zc + 2.09), (0.02, 0.44, zc + 2.09), (-0.02, 0.44, zc + 2.09)], 0)]
    # the bell, seen through the louvres
    ps.append(lathe('gold', [(z0 + 0.25, 0.20), (z0 + 0.38, 0.19), (z0 + 0.62, 0.11), (z0 + 0.70, 0.03)], 8, grain=0))
    return ps

def market_build(B):
    B('hall_market_l', hall_timber('end', 'half'))
    B('hall_market_mid_a', hall_timber('half', 'half'))
    B('hall_market_mid_b', hall_timber('half', 'half', 'b'))
    B('hall_market_mid_c', hall_timber('half', 'half', 'c'))
    B('hall_market_r', hall_timber('half', 'end'))
    B('hall_market_stone_l', hall_stone('end', 'half'))
    B('hall_market_stone_mid_a', hall_stone('half', 'half'))
    B('hall_market_stone_mid_b', hall_stone('half', 'half', 'b'))
    B('hall_market_stone_mid_c', hall_stone('half', 'half', 'c'))
    B('hall_market_stone_r', hall_stone('half', 'end'))
    B('hall_turret_a', hall_turret())
    B('weighhouse_a', weighhouse())

def market_meta(M):
    def hm(set_, part, note, v=None):
        return dict(slice_meta(part, set_, 2.5, 2.5), slot='landmark', landmark='market_hall', front=False, place=['square', 'market_street'],
                    floor_top=HM_TOP, origin='bottom centre of the bay, on the hall\'s long axis; the wall lines are at z +-3.75 (glTF)', note=note)
    common = ('The ground storey of a two-storey market hall, 7.5 deep, open on every side: hall_market_l + n x hall_market_mid_* + hall_market_r. '
              'The plates reach the ground storey\'s wall top (3.30): put the houses family\'s jetty_joists_a and jettied upper storey on them as house2 does '
              '(a hall_market recipe shows it), an s84 roof and hall_turret_a on the ridge. ')
    T = {'l': 'The -X end: corner posts and two posts across the end, arch braces under the end plate.',
         'mid_a': 'A plain bay: half a post on each seam, arch braces under the plates.',
         'mid_b': 'A bay with a steep stair up to a trap in the room\'s floor.',
         'mid_c': 'A bay with a plank bench between the posts on the -Z side (glTF +Z is the other long side).',
         'r': 'The +X end, as the l.'}
    for k, t in T.items():
        n = f'hall_market_{k}'
        M[n] = hm('hall_market', 'mid' if k.startswith('mid') else k, common + 'Oak posts on stone pads, arch-braced. ' + t)
    S = {'l': 'The -X end: corner piers and three round arches across the end.',
         'mid_a': 'A round arch on each long side between half piers.',
         'mid_b': 'As mid_a, with a low coped wall in the -Z side\'s arch (glTF +Z), a seat for traders.',
         'mid_c': 'As mid_a, with a steep stair up to a trap in the room\'s floor.',
         'r': 'The +X end, as the l.'}
    for k, t in S.items():
        n = f'hall_market_stone_{k}'
        M[n] = hm('hall_market_stone', 'mid' if k.startswith('mid') else k, 'The ground storey of a two-storey market hall in stone, 7.5 deep, open on every side: hall_market_stone_l + n x hall_market_stone_mid_* + hall_market_stone_r. '
                 'Heavy ashlar piers and low round arches (crown 2.50) under a solid band of rubble and a dressed string course to 3.30: stand the room on it flush, with no jetty '
                 '(the houses family\'s upper walls at 3.30, wall_corner_out_u_a, an s75 roof at wall_top_flush(2)), so the stone runs up to the timber. ' + t)
    M['hall_turret_a'] = {'slot': 'landmark', 'landmark': 'market_hall', 'origin': 'the top of the ridge cap (it drops 1.4 into the roof)', 'place': ['ridge'],
        'note': 'A louvred timber turret for a market hall\'s ridge, 1.24 square and 4.1 over the ridge: a boarded stem with a clock dial on the faces across the ridge '
                '(glTF +-Z), a belfry stage louvred on all sides with a small bell, a lead cap of two pitches, a gilt ball and vane. Its long faces show the dials, its ends the louvres, so each view differs.'}

MARKET_LAYER = {'hall_turret_a': 'roof', 'weighhouse_a': 'whole'}

# ---------------------------------------------------------------- the weighhouse
# The town's public weighbeam under its own roof: a small stone house 5.0 square, the front (-Z in glTF) one broad
# round arch a cart backs into, the great beam hung from a tie inside with its two platforms on chains, weights
# stacked by it, a toll board, the town's scales painted over the arch. It is drawn in the houses family's roles
# (rubble 'stone', dressed 'stone.001', plaster 'bone', timber 'wood', roof covering 'roof'), so give it a house style
# (#stone_slate) and it takes that style's stone and roof like a house beside it. A hipped roof of 40 degrees to a
# point, a gilt vane on top. Origin: the footprint's centre at the ground.
WH = 2.50          # half the footprint
WT = 0.40          # wall thickness
def weighhouse():
    top = 4.60                            # taller than a house's storey: the arch clears a loaded cart and shows under the eave
    ps = []
    # the plinth, all round but across the arch
    for y0, y1, x0, x1 in ((-WH - 0.06, WH + 0.06, -WH - 0.06, -WH + WT), (-WH - 0.06, WH + 0.06, WH - WT, WH + 0.06), (-WH - 0.06, -WH + WT, -WH, WH)):
        ps.append((ASHLAR, (x0, y0, 0.0), (x1, y1, 0.40), None))
    ps += [(ASHLAR, (-WH - 0.06, WH - WT, 0.0), (-1.70, WH + 0.06, 0.40), None), (ASHLAR, (1.70, WH - WT, 0.0), (WH + 0.06, WH + 0.06, 0.40), None)]
    # walls: back and sides in rubble with a window each (sides) and a door (back); the front is the arch
    def wall_x(x0, x1, y0, y1, holes):
        """A wall along X from x0 to x1 (depth y0..y1) with rectangular holes [(xa, xb, za, zb)] cut as boxes around them."""
        out, xs = [], [x0] + [v for h in holes for v in (h[0], h[1])] + [x1]
        for k in range(0, len(xs), 2): out.append(('stone', (xs[k], y0, 0.40), (xs[k + 1], y1, top), None))
        for xa, xb, za, zb in holes:
            out += [('stone', (xa, y0, 0.40), (xb, y1, za), None), ('stone', (xa, y0, zb), (xb, y1, top), None)]
        return out
    def wall_y(y0, y1, x0, x1, holes):
        out, ys = [], [y0] + [v for h in holes for v in (h[0], h[1])] + [y1]
        for k in range(0, len(ys), 2): out.append(('stone', (x0, ys[k], 0.40), (x1, ys[k + 1], top), None))
        for ya, yb, za, zb in holes:
            out += [('stone', (x0, ya, 0.40), (x1, yb, za), None), ('stone', (x0, ya, zb), (x1, yb, top), None)]
        return out
    ps += wall_x(-WH, WH, -WH, -WH + WT, [(-0.55, 0.55, 0.40, 2.45)])                       # back, with a door
    ps += wall_y(-WH + WT, WH, -WH, -WH + WT, [(-0.45, 0.45, 1.80, 2.80)])                  # -X side, a window
    ps += wall_y(-WH + WT, WH, WH - WT, WH, [(0.20, 1.10, 1.80, 2.80)])                     # +X side, a window off centre
    # dressed quoins at the corners and dressed surrounds on the openings
    for sx in (-1, 1):
        for sy in (-1, 1):
            for k, z in enumerate((0.40, 0.95, 1.50, 2.05, 2.60, 3.15, 3.70, 4.25)):
                l = 0.42 if k % 2 == 0 else 0.28
                ps += [(ASHLAR, (min(sx * (WH + 0.03), sx * (WH - 0.30)), min(sy * (WH + 0.03), sy * (WH - l)), z), (max(sx * (WH + 0.03), sx * (WH - 0.30)), max(sy * (WH + 0.03), sy * (WH - l)), min(z + 0.50, top)), None),
                       (ASHLAR, (min(sx * (WH + 0.03), sx * (WH - (0.70 - l))), min(sy * (WH + 0.03), sy * (WH - 0.30)), z), (max(sx * (WH + 0.03), sx * (WH - (0.70 - l))), max(sy * (WH + 0.03), sy * (WH - 0.30)), min(z + 0.50, top)), None)]
    ps += [(ASHLAR, (-0.67, -WH - 0.04, 2.45), (0.67, -WH + WT, 2.70), 'x'), ('ink', (-0.55, -WH + 0.12, 0.40), (0.55, -WH + 0.16, 2.45), None),
           (PLANK, (-0.52, -WH - 0.0, 0.40), (0.52, -WH + 0.08, 2.42), 'z'), (IRON, (-0.40, -WH - 0.02, 1.00), (0.20, -WH, 1.08), None), (IRON, (-0.40, -WH - 0.02, 1.90), (0.20, -WH, 1.98), None)]
    for x0, x1, y0, y1, zs in ((-WH - 0.04, -WH + WT, -0.57, 0.57, (1.68, 2.80)), (WH - WT, WH + 0.04, 0.08, 1.22, (1.68, 2.80))):
        ps += [(ASHLAR, (x0, y0, zs[0]), (x1, y1, zs[0] + 0.12), 'y'), (ASHLAR, (x0, y0, zs[1]), (x1, y1, zs[1] + 0.16), 'y'),
               ('ink', (x0 + 0.10, y0 + 0.12, zs[0] + 0.12), (x1 - 0.10, y1 - 0.12, zs[1]), None)]
        xo = x0 if x0 < 0 else x1
        ps += [(TIMBER, (min(xo, xo - 0.04 * (1 if x0 < 0 else -1)), y0 + 0.10, zs[0] + 0.12), (max(xo, xo - 0.04 * (1 if x0 < 0 else -1)), y1 - 0.10, zs[0] + 0.18), 'y')]
        for k in range(4):   # iron bars in the window
            yy = y0 + 0.20 + (y1 - y0 - 0.40) * k / 3
            ps.append((IRON, (x0 + 0.14, yy - 0.02, zs[0] + 0.12), (x1 - 0.14, yy + 0.02, zs[1]), None))
    # the front: piers either side of a round arch 3.4 wide springing at 2.0, rubble over it, a dressed ring and keystone
    R, SPR = 1.70, 2.55
    ps += [('stone', (-WH, WH - WT, 0.40), (-R, WH, top), None), ('stone', (R, WH - WT, 0.40), (WH, WH, top), None)]
    n = 10
    for k in range(n):
        t0, t1 = math.pi * k / n, math.pi * (k + 1) / n
        a0, a1 = (-R * math.cos(t0), SPR + R * math.sin(t0)), (-R * math.cos(t1), SPR + R * math.sin(t1))
        ps.append(quad_y('stone', [a0, a1, (a1[0], top), (a0[0], top)], WH - WT, WH))
        ri = R + 0.24
        b0, b1 = (-ri * math.cos(t0), SPR + ri * math.sin(t0)), (-ri * math.cos(t1), SPR + ri * math.sin(t1))
        ps.append(quad_y(ASHLAR, [a0, a1, b1, b0], WH - WT - 0.02, WH + 0.04))
    ps += [(ASHLAR, (-0.16, WH - 0.04, SPR + R - 0.06), (0.16, WH + 0.08, SPR + R + 0.34), None),
           (ASHLAR, (-R - 0.08, WH - WT, SPR - 0.16), (-R + 0.20, WH + 0.06, SPR), None), (ASHLAR, (R - 0.20, WH - WT, SPR - 0.16), (R + 0.08, WH + 0.06, SPR), None)]
    # the floor inside: flags, a step down to the street at the arch
    ps += [(ASHLAR, (-WH + WT, -WH + WT, 0.0), (WH - WT, WH - 0.02, 0.10), None)]
    # the cornice and the hipped roof
    ps.append((ASHLAR, (-WH - 0.10, -WH - 0.10, top - 0.14), (WH + 0.10, WH + 0.10, top), None))
    e = WH + 0.25; zr = top + 0.08; apex = zr + e * math.tan(math.radians(ROOF_PITCH))
    for k in range(4):   # four triangular faces, a slab each
        a = k * math.pi / 2
        c, s = math.cos(a), math.sin(a)
        P2 = lambda x, y, z: (x * c - y * s, x * s + y * c, z)
        ps.append(hull('roof', [P2(-e, -e, zr), P2(e, -e, zr), P2(-e, -e, zr + 0.10), P2(e, -e, zr + 0.10), P2(0, 0, apex), P2(0, 0, apex + 0.10)], 4))
    ps += [hull('roof', [(sx * e, sy * e, zr) for sx in (-1, 1) for sy in (-1, 1)] + [(0, 0, apex)], 4),
           ('stone.001', (-0.20, -0.20, apex - 0.10), (0.20, 0.20, apex + 0.28), None),                     # a dressed finial block
           (IRON, (-0.025, -0.025, apex + 0.28), (0.025, 0.025, apex + 1.30), None)]
    # the vane: a gilt balance on the rod, its pans swinging
    zv = apex + 1.10
    ps += [('gold', (-0.42, -0.02, zv), (0.42, 0.02, zv + 0.05), None)]
    for sx in (-1, 1):
        ps += [('gold', (sx * 0.40 - 0.01, -0.01, zv - 0.24), (sx * 0.40 + 0.01, 0.01, zv), None), lathe('gold', [(zv - 0.30, 0.04), (zv - 0.24, 0.12)], 8, c=(sx * 0.40, 0, 0), grain=0)]
    # inside: the tie beam across, the great beam hung from it, two platforms on chains
    zt = 3.20
    ps += [(TIMBER, (-WH + WT - 0.02, -0.14, zt), (WH - WT + 0.02, 0.14, zt + 0.30), 'x'),
           (IRON, (-0.06, -0.04, zt - 0.45), (0.06, 0.04, zt), None)]
    bz = zt - 0.55
    ps += [rod(TIMBER, (-1.45, bz + 0.10), (1.45, bz - 0.10), 0.18, (-0.10, 0.10)), lathe(IRON, [(-0.14, 0.09), (0.14, 0.09)], 8, axis='y', c=(0, 0, bz), grain=0)]
    for sx, zp, load in ((-1, 0.55, 'sack'), (1, 0.30, None)):
        px, ztop = sx * 1.30, bz - sx * 0.09
        for dx in (-0.36, 0.36):
            for dy in (-0.36, 0.36):
                ps.append(stick_(IRON, (px, 0.0, ztop), (px + dx, dy, zp + 0.06), 0.03))
        ps += [(PLANK, (px - 0.42, -0.42, zp), (px + 0.42, 0.42, zp + 0.06), 'x'), (IRON, (px - 0.44, -0.44, zp - 0.03), (px + 0.44, 0.44, zp), None)]
        if load:
            ps.append(lathe('dirt.301', [(zp + 0.06, 0.17), (zp + 0.12, 0.24), (zp + 0.32, 0.25), (zp + 0.46, 0.18), (zp + 0.52, 0.10)], 8, c=(px, 0, 0), sy=0.82))
    # weights stacked by the -X wall, a clerk's desk and the toll board by the +X wall
    for k, (w, h) in enumerate(((0.36, 0.20), (0.30, 0.18), (0.24, 0.15), (0.18, 0.12))):
        z0 = 0.10 + sum(hh for _, hh in ((0.36, 0.20), (0.30, 0.18), (0.24, 0.15), (0.18, 0.12))[:k])
        ps += [(IRON, (-1.85 - w / 2, -1.30 - w / 2, z0), (-1.85 + w / 2, -1.30 + w / 2, z0 + h), None), (IRON, (-1.87, -1.32, z0 + h), (-1.83, -1.28, z0 + h + 0.06), None)]
    ps += [(IRON, (-1.95, 1.20, 0.10), (-1.65, 1.50, 0.36), None), (IRON, (-1.65, 1.28, 0.10), (-1.45, 1.48, 0.28), None)]
    ps += [(PLANK, (1.40, -1.55, 0.95), (2.05, -0.75, 1.02), 'x')] + [(TIMBER, (x - 0.04, y - 0.04, 0.10), (x + 0.04, y + 0.04, 0.95), 'z') for x in (1.46, 1.99) for y in (-1.50, -0.80)]
    ps += [('bone', (1.45, -1.40, 1.02), (1.75, -1.05, 1.04), None), ('bone', (WH - WT - 0.04, -1.60, 1.40), (WH - WT, -0.60, 2.30), 'z'), (TIMBER, (WH - WT - 0.06, -1.64, 1.36), (WH - WT, -0.56, 1.40), 'y')]
    ps += [('ink', (WH - WT - 0.05, -1.50, 1.60 + 0.16 * k), (WH - WT - 0.04, -0.70 + (-0.2 if k % 2 else 0.0), 1.64 + 0.16 * k), None) for k in range(4)]
    return ps

def weighhouse_meta(M):
    M['weighhouse_a'] = {'slot': 'landmark', 'landmark': 'weighhouse', 'front': True, 'place': ['square', 'market_street', 'square_corner'],
        'origin': 'the centre of its 5.0 x 5.0 footprint, at the ground; the arch faces -Z (glTF)',
        'note': 'The public weighhouse: a stone house 5.0 square under a hipped roof to a point (walls to 4.6, apex about 7.2, a gilt balance on the vane to 8.5), '
                'its front one round arch 3.4 wide and 4.25 high that a cart backs into; inside, the great beam hung from a tie with its two platforms on chains, '
                'a sack on one, iron weights stacked by the -X wall, the clerk\'s desk and the toll board by the +X wall. A window in each side wall, a door at the back. '
                'Drawn in the houses family\'s roles, so give it the style of the houses round it (own:weighhouse_a#stone_slate) and its stone and roof match. '
                'Stand it at a square\'s corner or edge, the arch toward the square.'}
