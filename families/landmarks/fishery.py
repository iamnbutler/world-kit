# The Strand fishery quay's landmark: the fish smokehouse. Executed by families/landmarks/build.py into its own
# namespace (it uses that file's parts and materials: STONE, ASHLAR, TIMBER, PLANK, IRON, quad_y), kept apart so other
# work on build.py doesn't collide with it.
#
# A smokehouse is a tall, narrow, nearly blind house: the fish hang in tiers on racks right up into the roof over
# slow oak fires on the floor, and the smoke finds its way out through a louvred lantern along the ridge. It is drawn
# in the houses family's roles (rubble 'stone', dressed 'stone.001', roof covering 'roof', timber 'wood'), so give it
# the style of the houses round it (own:smokehouse_a#stone_slate) and its stone and roof match them.
MATS['autumn.302'] = 'props/crust'   # the props family's crust drawing, reused under its number: smoked fish, gold-brown
SOOT, KIPPER = 'ink.301', 'autumn.302'   # soot is the props' black fur drawing (registered above in build.py): matt, not glinting

SH_X, SH_Y = 1.70, 2.30         # half the footprint: 3.4 across the gables (X), 4.6 deep along the ridge (Y)
SH_T = 0.40                     # the walls
SH_TOP = 3.60                   # the wall head: taller than a storey, the racks go up into the roof
SH_E, SH_V = 0.25, 0.20         # eaves out over the side walls, verges out over the gables

def sh_roof():
    zr = SH_TOP + 0.08
    e = SH_X + SH_E
    apex = zr + e * math.tan(math.radians(ROOF_PITCH))
    return zr, e, apex

def kipper(x, y, z, L=0.30, face='y'):
    """A split fish hung tail-up from a rail at (x, y, z), smoked gold-brown, broadside to +-Y (face 'y') or +-X."""
    w, t = 0.065, 0.015
    prof = [(0.0, 0.02), (0.06, 0.035), (0.14, w), (L - 0.06, w * 0.9), (L, 0.03)]
    if face == 'y': pts = [(x + s * hw, y + d, z - h) for h, hw in prof for s in (-1, 1) for d in (-t, t)]
    else: pts = [(x + d, y + s * hw, z - h) for h, hw in prof for s in (-1, 1) for d in (-t, t)]
    return hull(KIPPER, pts, 0)

def smokehouse():
    """The fish smokehouse (request smokehouse_a): a tall narrow rubble house 3.4 x 4.6, walls to 3.6 under a 40 degree
    roof with a louvred lantern along the ridge (smoke leaks from it), a low door in the front gable standing ajar,
    a top-hung hatch propped open in the +X wall; through both, tiers of gold-brown fish hang on racks in the dark.
    The walls are blackened under the eaves and verges and the roof sooted round the lantern. Front +Y (-Z in glTF)."""
    X, Y, T, TOP = SH_X, SH_Y, SH_T, SH_TOP
    zr, e, apex = sh_roof()
    tn = math.tan(math.radians(ROOF_PITCH))
    ps = []
    # the plinth course all round, but across the door
    ps += [(ASHLAR, (-X - 0.05, -Y - 0.05, 0.0), (X + 0.05, -Y + T, 0.30), None),
           (ASHLAR, (-X - 0.05, -Y + T, 0.0), (-X + T, Y + 0.05, 0.30), None), (ASHLAR, (X - T, -Y + T, 0.0), (X + 0.05, Y + 0.05, 0.30), None),
           (ASHLAR, (-X + T, Y - T, 0.0), (-0.45, Y + 0.05, 0.30), None), (ASHLAR, (0.45, Y - T, 0.0), (X - T, Y + 0.05, 0.30), None)]
    # the walls: rubble, a door in the front gable (0.90 x 1.70), a hatch in the +X wall (0.90 x 0.75, sill at 1.55)
    DX, DZ = 0.45, 1.70
    HY0, HY1, HZ0, HZ1 = -0.55, 0.35, 1.55, 2.30
    ps += [(STONE, (-X, -Y, 0.30), (X, -Y + T, TOP), None),                                          # back
           (STONE, (-X, -Y + T, 0.30), (-X + T, Y, TOP), None),                                      # -X side
           (STONE, (X - T, -Y + T, 0.30), (X, HY0, TOP), None), (STONE, (X - T, HY1, 0.30), (X, Y, TOP), None),   # +X side round the hatch
           (STONE, (X - T, HY0, 0.30), (X, HY1, HZ0), None), (STONE, (X - T, HY0, HZ1), (X, HY1, TOP), None),
           (STONE, (-X + T, Y - T, 0.30), (-DX, Y, TOP), None), (STONE, (DX, Y - T, 0.30), (X - T, Y, TOP), None),  # front round the door
           (STONE, (-DX, Y - T, DZ), (DX, Y, TOP), None)]
    for y0, y1 in ((-Y, -Y + T), (Y - T, Y)):                                                         # the gables
        ps.append(('pxz', STONE, [(-X, TOP), (X, TOP), (X, zr + SH_E * tn - 0.02), (0.0, apex - 0.04), (-X, zr + SH_E * tn - 0.02)], y0, y1, 1))
    # dressed quoins up the four corners, a lintel and jambs at the door, a sill and lintel at the hatch
    for sx in (-1, 1):
        for sy in (-1, 1):
            for k, z in enumerate((0.30, 0.82, 1.34, 1.86, 2.38, 2.90)):
                l = 0.40 if k % 2 == 0 else 0.26
                xa, xb = sorted((sx * (X + 0.03), sx * (X - 0.28))); ya, yb = sorted((sy * (Y + 0.03), sy * (Y - l)))
                xc, xd = sorted((sx * (X + 0.03), sx * (X - (0.66 - l)))); yc, yd = sorted((sy * (Y + 0.03), sy * (Y - 0.28)))
                ps += [(ASHLAR, (xa, ya, z), (xb, yb, min(z + 0.48, TOP)), None), (ASHLAR, (xc, yc, z), (xd, yd, min(z + 0.48, TOP)), None)]
    ps += [(ASHLAR, (-DX - 0.22, Y - T, DZ), (DX + 0.22, Y + 0.04, DZ + 0.26), 'x')]
    for sx in (-1, 1):   # door jambs: two dressed stones each side
        xa, xb = sorted((sx * DX, sx * (DX + 0.18)))
        ps += [(ASHLAR, (xa, Y - 0.02, 0.30), (xb, Y + 0.03, 0.95), None), (ASHLAR, (xa, Y - 0.02, 1.00), (xb, Y + 0.03, DZ), None)]
    ps += [(ASHLAR, (X - 0.02, HY0 - 0.12, HZ0 - 0.12), (X + 0.05, HY1 + 0.12, HZ0), 'y'), (ASHLAR, (X - 0.02, HY0 - 0.12, HZ1), (X + 0.05, HY1 + 0.12, HZ1 + 0.16), 'y')]
    # inside: the dark, with a pocket behind the door and one behind the hatch where the racks of fish show
    IX0, IX1, IY0, IY1 = -X + T, X - T, -Y + T, Y - T
    PD, PH = 0.70, 0.55                    # the pockets' depth in from the door and the hatch
    ps += [('ink', (IX0, IY0, 0.0), (IX1 - PH, IY1 - PD, TOP + 0.6), None),
           ('ink', (IX0, IY1 - PD, 0.0), (-DX - 0.05, IY1, TOP + 0.6), None), ('ink', (DX + 0.05, IY1 - PD, 0.0), (IX1 - PH, IY1, TOP + 0.6), None),
           ('ink', (-DX - 0.05, IY1 - PD, DZ + 0.05), (DX + 0.05, IY1, TOP + 0.6), None), ('ink', (-DX - 0.05, IY1 - PD - 0.02, 0.0), (DX + 0.05, IY1 - PD, DZ + 0.05), None),
           ('ink', (IX1 - PH, IY0, 0.0), (IX1, HY0 - 0.05, TOP + 0.6), None), ('ink', (IX1 - PH, HY1 + 0.05, 0.0), (IX1, IY1, TOP + 0.6), None),
           ('ink', (IX1 - PH, HY0 - 0.05, 0.0), (IX1, HY1 + 0.05, HZ0 - 0.05), None), ('ink', (IX1 - PH, HY0 - 0.05, HZ1 + 0.05), (IX1, HY1 + 0.05, TOP + 0.6), None),
           ('ink', (IX1 - PH - 0.02, HY0 - 0.05, HZ0 - 0.05), (IX1 - PH, HY1 + 0.05, HZ1 + 0.05), None),
           ('ink', (-DX - 0.05, IY1 - PD, 0.0), (DX + 0.05, IY1, 0.02), None)]                     # the floor in the doorway, dark with ash
    # the racks: two tiers of fish on rails across the door pocket, a tier along the hatch pocket
    for z, off in ((1.55, 0.0), (1.10, 0.09)):
        yr = IY1 - 0.30 - off
        ps.append((TIMBER, (-DX - 0.05, yr - 0.03, z), (DX + 0.05, yr + 0.03, z + 0.06), 'x'))
        for i in range(5):
            ps.append(kipper(-0.34 + 0.17 * i + (0.05 if off else 0.0), yr, z, 0.30 + 0.04 * ((i + int(off * 100)) % 2)))
    xr = IX1 - 0.28
    ps.append((TIMBER, (xr - 0.03, HY0 - 0.05, HZ1 - 0.10), (xr + 0.03, HY1 + 0.05, HZ1 - 0.04), 'y'))
    for i in range(5):
        ps.append(kipper(xr, HY0 + 0.10 + 0.175 * i, HZ1 - 0.10, 0.32 + 0.04 * (i % 2), face='x'))
    # the door: planks on ledges, standing ajar outward on the -X jamb (turned 65 degrees), a ring latch
    a = math.radians(65)
    ca, sa = math.cos(a), math.sin(a)
    D = lambda u, v, z: (-DX + 0.02 + u * ca - v * sa, Y + 0.04 + u * sa + v * ca, z)
    ps.append(hull(PLANK, [D(u, v, z) for u in (0.0, 0.86) for v in (0.0, 0.06) for z in (0.30, DZ - 0.04)], 3))
    for z in (0.55, 1.35):
        ps.append(hull(TIMBER, [D(u, v, zz) for u in (0.06, 0.80) for v in (0.06, 0.10) for zz in (z, z + 0.10)], 1))
    ps.append(hull(IRON, [D(u, v, zz) for u in (0.70, 0.78) for v in (0.10, 0.13) for zz in (0.98, 1.08)], 0))
    # the hatch shutter: hung from the top, propped out on a stick
    b = math.radians(55)
    cb, sb = math.cos(b), math.sin(b)
    S = lambda w, d, y: (X + 0.06 + w * sb + d * cb, y, HZ1 + 0.02 - w * cb + d * sb)
    ps.append(hull(PLANK, [S(w, d, y) for w in (0.0, 0.80) for d in (0.0, 0.06) for y in (HY0 - 0.04, HY1 + 0.04)], 2))
    sx_, _, sz_ = S(0.78, 0.0, 0.0)
    ps.append(hull(TIMBER, [(X + 0.02 + dx, HY0 + 0.10 + dy, HZ0 - 0.02) for dx in (0.0, 0.05) for dy in (-0.025, 0.025)] +
                           [(sx_ - 0.02 + dx, HY0 + 0.10 + dy, sz_) for dx in (0.0, 0.05) for dy in (-0.025, 0.025)], 0))   # the prop stick
    # the roof: two slabs from the eaves to the ridge, verges out over the gables
    YV = Y + SH_V
    for s in (-1, 1):
        ps.append(hull('roof', [(s * e, y, zr + dz) for y in (-YV, YV) for dz in (0.0, 0.12)] + [(0.0, y, apex + dz) for y in (-YV, YV) for dz in (0.0, 0.14)], 4))
    ps.append(('stone.001', (-0.16, -YV, apex + 0.02), (0.16, YV, apex + 0.18), 'y'))                    # the ridge
    # the lantern: a louvred box 0.9 across and 2.6 long along the ridge, a little gabled cap over it
    LX, LY, L0, L1 = 0.45, 1.30, apex + 0.10, apex + 0.80
    ps.append(('ink', (-LX + 0.06, -LY + 0.06, L0 - 0.20), (LX - 0.06, LY - 0.06, L1), None))         # the dark inside the louvres
    for sx in (-1, 1):
        for sy in (-1, 1):
            ps.append((TIMBER, (sx * LX - 0.06, sy * LY - 0.06, L0 - 0.30), (sx * LX + 0.06, sy * LY + 0.06, L1), 'z'))
        ps.append((TIMBER, (sx * LX - 0.05, -LY, L0 - 0.30), (sx * LX + 0.05, LY, L0 - 0.18), 'y'))   # the sole along each side
        for k in range(3):   # louvre boards, sloping out and down
            z = L0 - 0.10 + 0.25 * k
            ps.append(hull(PLANK, [(sx * (LX - 0.04), y, z + 0.20) for y in (-LY + 0.06, LY - 0.06)] + [(sx * (LX - 0.04), y, z + 0.14) for y in (-LY + 0.06, LY - 0.06)]
                                  + [(sx * (LX + 0.07), y, z) for y in (-LY + 0.06, LY - 0.06)] + [(sx * (LX + 0.07), y, z + 0.06) for y in (-LY + 0.06, LY - 0.06)], 2))
    for sy in (-1, 1):   # the lantern's ends: louvred the same way
        for k in range(3):
            z = L0 - 0.10 + 0.25 * k
            y0 = sy * (LY - 0.04); y1 = sy * (LY + 0.07)
            ps.append(hull(PLANK, [(x, y0, z + 0.20) for x in (-LX + 0.06, LX - 0.06)] + [(x, y0, z + 0.14) for x in (-LX + 0.06, LX - 0.06)]
                                  + [(x, y1, z) for x in (-LX + 0.06, LX - 0.06)] + [(x, y1, z + 0.06) for x in (-LX + 0.06, LX - 0.06)], 1))
    ec = LX + 0.18; ca_ = L1 + ec * 0.6
    for s in (-1, 1):
        ps.append(hull('roof', [(s * ec, y, L1 + dz) for y in (-LY - 0.15, LY + 0.15) for dz in (0.0, 0.08)] + [(0.0, y, ca_ + dz) for y in (-LY - 0.15, LY + 0.15) for dz in (0.0, 0.10)], 4))
    # soot: the walls blackened in a ragged band under the eaves and up the gables under the verges, the roof round the lantern
    j = random.Random(213)
    def band(face, u0, u1, ztop, depth):
        """Ragged soot on a wall face: strips 0.25 wide, each running down from ztop a jittered depth."""
        out, u = [], u0
        while u < u1 - 0.01:
            w = min(0.25, u1 - u)
            d = depth * (0.55 + 0.6 * j.random())
            zt = ztop(u + w / 2) if callable(ztop) else ztop
            out.append((face, u, u + w, zt - d, zt))
            u += w
        return out
    soot = []
    for sx in (-1, 1):   # the side walls under the eaves
        soot += [('x', sx, y0, y1, z0, z1) for _, y0, y1, z0, z1 in band('x', -Y, Y, TOP, 1.0)]
    for sy in (-1, 1):   # the gables, following the roof up to the apex
        ztop = lambda u: zr + (e - abs(u)) * tn - 0.05
        soot += [('y', sy, u0, u1, z0, min(z1, ztop(u0), ztop(u1))) for _, u0, u1, z0, z1 in band('y', -X, X, ztop, 1.0)]
    for f, s, u0, u1, z0, z1 in soot:
        if z1 - z0 < 0.05: continue
        if f == 'x':
            xa, xb = sorted((s * X, s * (X + 0.012)))
            if s > 0 and u1 > HY0 - 0.15 and u0 < HY1 + 0.15 and z0 < HZ1 + 0.18: z0 = max(z0, HZ1 + 0.18)   # not over the hatch's lintel
            if z1 - z0 >= 0.05: ps.append((SOOT, (xa, u0, z0), (xb, u1, z1), None))
        else:
            ya, yb = sorted((s * Y, s * (Y + 0.012)))
            ps.append((SOOT, (u0, ya, z0), (u1, yb, z1), None))
    z_at = lambda u: zr + 0.12 + (e - u) * tn + 0.012
    for s in (-1, 1):   # the roof sooted round the lantern's foot: ragged strips running a little way down the slope
        y = -LY + 0.05
        while y < LY - 0.05:
            w = 0.22
            d = 0.10 + 0.22 * j.random()
            ps.append(hull(SOOT, [(s * u, yy, z_at(u) + dz) for u in (LX + 0.04, LX + 0.04 + d) for yy in (y, min(y + w, LY - 0.05)) for dz in (0.0, 0.015)], 0))
            y += w
    # fuel: a heap of split oak logs against the -X wall's front end
    for i, (x, y, z, rot) in enumerate(((-X - 0.30, Y - 0.70, 0.12, 0), (-X - 0.30, Y - 0.98, 0.12, 0), (-X - 0.30, Y - 1.26, 0.12, 0),
                                        (-X - 0.28, Y - 0.84, 0.34, 0), (-X - 0.28, Y - 1.12, 0.34, 0), (-X - 0.26, Y - 0.98, 0.55, 0))):
        ps.append(lathe(TIMBER, [(-0.28, 0.12), (0.28, 0.115)], 6, axis='x', c=(x, y, z), rot=i * 9, grain=1))
        ps.append(lathe('wood.303', [(0.278, 0.105), (0.29, 0.105)], 6, axis='x', c=(x, y, z), rot=i * 9, grain=0))
    return ps

def fishery_land_build(B):
    B('smokehouse_a', smokehouse())

def fishery_land_meta(M):
    zr, e, apex = sh_roof()
    L1 = apex + 0.80
    M['smokehouse_a'] = {'slot': 'landmark', 'landmark': 'smokehouse', 'front': True, 'place': ['fishery', 'quay', 'strand', 'harbour'], 'trade': 'fisher',
        'origin': 'the centre of its 3.4 x 4.6 footprint, at the ground; the door faces -Z (glTF), the ridge runs along Z',
        'decor': [{'name': 'smoke', 'at': g(0, -0.6, L1 + 0.05), 'facing': [0, 1, 0]}, {'name': 'smoke', 'at': g(0, 0.6, L1 + 0.05), 'facing': [0, 1, 0]}],
        'note': 'The fishery\'s smokehouse: a tall narrow rubble house 3.4 across and 4.6 deep, walls to 3.6 under a 40 degree roof with a louvred '
                'lantern along the ridge (to about 6.0), smoke rising from it (two smoke points on the lantern). A low door (0.9 x 1.7) in the front '
                'gable stands ajar on tiers of gold-brown fish hung in the dark, and a hatch in the +X wall is propped open on more; the walls are '
                'blackened under the eaves and up the gables, the roof sooted round the lantern, split oak logs heaped by the -X wall. '
                'Drawn in the houses family\'s roles, so give it the style of the houses round it (own:smokehouse_a#stone_slate). '
                'At a fishery\'s quay end, its door to the yard, with salting_trough_a and drying_rack_a near it.'}
