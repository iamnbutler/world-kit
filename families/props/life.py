# Small props and life: standing torches, a campfire with a spit, more braziers, animals (goats, ducks, a deer,
# a sitting dog, a donkey, a horse in a cart's shafts), market extras (scales, a fish table, a meat rack) and road
# furniture (milestones, a gibbet, roadside crosses, a toll gate). Executed by families/props/build.py into its own
# namespace, like trades.py and castle.py, so it uses the build's parts, materials and helpers; kept apart so other
# work on build.py doesn't collide with it. Blender frame: front +Y (-Z in glTF), animals head toward +X.

for _m in ('autumn', 'dirt', 'pine'): MATS.setdefault(_m, None)   # flat: duck legs, earth heaps, lichen

def xform(parts, x=0.0, y=0.0, rot=0.0, k=1.0, z=0.0):
    """Scale parts by k about the origin, turn them by rot degrees about Z, then move them to (x, y, z). Boxes
    become hulls so they can turn."""
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    T = lambda p: (x + k * (p[0] * ca - p[1] * sa), y + k * (p[0] * sa + p[1] * ca), z + k * p[2])
    out = []
    for p in parts:
        if p[0] == 'hull': out.append(('hull', p[1], [T(q) for q in p[2]], p[3]))
        elif p[0] in ('beam', 'beam_y', 'ext', 'pxz', 'pxy'): raise ValueError('xform: box and hull parts only')
        else:
            (x0, y0, z0), (x1, y1, z1) = p[1], p[2]
            out.append(('hull', p[0], [T((a, b, c)) for a in (x0, x1) for b in (y0, y1) for c in (z0, z1)], {'x': 1, 'y': 2, 'z': 3}.get(p[3], 0)))
    return out

def flame(x, y, z, h, w=0.10, lean=(0.0, 0.0)):
    """A tongue of flame: a squat base and a point h above it, leaning a little."""
    return hull(GLASS, [(x - w, y - w * 0.8, z), (x + w, y - w * 0.8, z), (x - w * 0.8, y + w, z), (x + w * 0.8, y + w, z),
                        (x + lean[0], y + lean[1], z + h), (x + lean[0] * 0.5 + w * 0.3, y + lean[1] * 0.5, z + h * 0.55)])

def fieldstones(n, r, seed, z=0.0, k0=0.09, out=()):
    """A ring of n rough fieldstones of radius r; the stones in out have rolled a little way off."""
    j = rnd(seed); ps = []
    for i in range(n):
        a = 2 * math.pi * (i + 0.3 * j()) / n
        rr, k = r * (0.95 + 0.1 * j()) + (0.18 if i in out else 0.0), k0 * (0.85 + 0.4 * j())
        ps.append(blobp(STONE, (rr * math.cos(a), rr * math.sin(a), z + k * 0.6), k, sq=0.65, seed=seed * 10 + i))
    return ps


# ================================================================ fire and light
# ---------------------------------------------------------------- standing torches
def torch_standing(kind):
    """A torch to light a path, a gate or a camp's edge, about 2.2 to the flame tip.
    'pole': a rough timber pole staked into a little heap of earth and stones, leaning a touch, its head bound in
    pitch-soaked rag, lit. 'cresset': an iron cresset, a cage of bars on a tall iron stem standing on three splayed
    feet, coals and a flame in it. 'out': the pole torch burnt out, its head charred black (by day, or an old camp)."""
    ps = []
    if kind in ('pole', 'out'):
        L = (0.06, -0.03)   # the lean of the pole's top
        top = 1.86
        ps.append(stick(TIMBER, (0.0, 0.0, 0.0), (L[0], L[1], top), 0.075))
        ps.append(hull('dirt', [(0.20 * math.cos(ang(i, 8)), 0.17 * math.sin(ang(i, 8)), 0.0) for i in range(8)] +
                               [(0.08 * math.cos(ang(i, 6)), 0.07 * math.sin(ang(i, 6)), 0.08) for i in range(6)]))   # earth heaped round its foot
        ps += [blobp(STONE, (0.16, 0.06, 0.04), 0.06, sq=0.7, seed=701), blobp(STONE, (-0.12, 0.13, 0.04), 0.055, sq=0.7, seed=702),
               blobp(STONE, (-0.06, -0.17, 0.035), 0.05, sq=0.7, seed=703)]
        hx, hy = L[0] * 0.96, L[1] * 0.96
        if kind == 'pole':
            ps.append(lathe(BURLAP, [(1.62, 0.055), (1.66, 0.085), (1.80, 0.09), (1.86, 0.07)], 8, c=(hx, hy, 0), grain=0))   # the rag binding
            ps += [(IRON, (hx - 0.05, hy - 0.05, 1.58), (hx + 0.05, hy + 0.05, 1.62), None)]                                   # an iron band under it
            ps.append(lathe('ink', [(1.86, 0.07), (1.90, 0.05)], 8, c=(hx, hy, 0), grain=0))                                    # the pitch, burning
            ps += [flame(hx, hy, 1.88, 0.40, 0.08, (0.03, -0.01)), flame(hx - 0.04, hy + 0.03, 1.88, 0.26, 0.05, (-0.04, 0.02)),
                   flame(hx + 0.05, hy - 0.02, 1.88, 0.22, 0.045, (0.04, -0.03))]
        else:
            ps.append(lathe('ink', [(1.64, 0.055), (1.68, 0.08), (1.80, 0.075), (1.84, 0.05)], 8, c=(hx, hy, 0), grain=0))   # charred head
            ps += [(IRON, (hx - 0.05, hy - 0.05, 1.58), (hx + 0.05, hy + 0.05, 1.62), None)]
    else:   # the iron cresset
        for i in range(3):   # splayed feet
            a = math.radians(90 + 120 * i); c, s = math.cos(a), math.sin(a)
            ps += [stick(IRON, (0.30 * c, 0.30 * s, 0.02), (0.05 * c, 0.05 * s, 0.40), 0.055),
                   hull(IRON, [(0.30 * c + dx, 0.30 * s + dy, z) for dx in (-0.045, 0.045) for dy in (-0.045, 0.045) for z in (0.0, 0.04)])]
        ps.append(lathe(IRON, [(0.34, 0.07), (0.44, 0.07)], 8, grain=0))                     # the collar where the feet meet
        ps.append((IRON, (-0.03, -0.03, 0.40), (0.03, 0.03, 1.92), 'z'))                     # the stem
        ps += [lathe(IRON, [(0.80, 0.055), (0.86, 0.055)], 8, grain=0), lathe(IRON, [(1.40, 0.05), (1.46, 0.05)], 8, grain=0)]   # knops on the stem
        ps.append(lathe(IRON, [(1.88, 0.05), (1.94, 0.16), (1.97, 0.17)], 8, grain=0))       # the cage's dish
        ps.append(lathe(GLASS, [(1.95, 0.15), (2.06, 0.17), (2.14, 0.10)], 8, grain=0))      # coals heaped in it
        for i in range(6):   # bars curving out and up, so the coals show between them
            a = 2 * math.pi * (i + 0.5) / 6; c, s = math.cos(a), math.sin(a)
            ps.append(stick(IRON, (0.16 * c, 0.16 * s, 1.95), (0.23 * c, 0.23 * s, 2.20), 0.045))
        ps += ring(IRON, [(2.17, 0.245), (2.22, 0.245)], 0.04, 10, grain=0)                   # the rim
        ps += [flame(0.0, 0.0, 2.10, 0.36, 0.09, (0.02, 0.01)), flame(-0.08, 0.04, 2.10, 0.22, 0.05, (-0.03, 0.02)),
               flame(0.07, -0.05, 2.10, 0.20, 0.05, (0.03, -0.02))]
    return ps


# ---------------------------------------------------------------- a campfire with a spit
def spit_fork(x, h=0.86):
    """A forked upright for a spit: a stake driven in, two short tines at its head."""
    return [stick(TIMBER, (x, 0.0, 0.0), (x, 0.0, h - 0.06), 0.07),
            stick(TIMBER, (x, 0.0, h - 0.10), (x, -0.08, h + 0.10), 0.05), stick(TIMBER, (x, 0.0, h - 0.10), (x, 0.08, h + 0.10), 0.05)]

def campfire_spit(kind):
    """A travellers' fire with a spit over it, 1.9 along X (the spit) and 1.1 across: a ring of fieldstones round an
    ash bed and burning logs, two forked uprights carrying an iron spit at 0.86 with a crank at +X.
    'boar': a whole young boar roasting, browned, a drip pan under it. 'fowl': two birds on the spit, a smaller fire,
    a kettle in the embers at the ring's edge and a log to sit on."""
    ps = fieldstones(9, 0.44, 31 if kind == 'boar' else 32)
    ps.append(lathe('steel', [(0.0, 0.38), (0.03, 0.34), (0.05, 0.18)], 10, grain=0))     # the ash bed
    n = 4 if kind == 'boar' else 3
    for i in range(n):   # logs laid in a star, burning at the middle
        a = math.radians(25 + 360 * i / n)
        ps.append(stick(TIMBER if i % 2 else 'ink', (0.36 * math.cos(a), 0.36 * math.sin(a), 0.05), (0.04 * math.cos(a), 0.04 * math.sin(a), 0.14), 0.08))
    if kind == 'boar':
        ps += [flame(0.0, 0.0, 0.06, 0.44, 0.13, (0.03, 0.0)), flame(-0.14, 0.06, 0.06, 0.28, 0.07, (-0.04, 0.02)), flame(0.13, -0.07, 0.06, 0.30, 0.07, (0.03, -0.03))]
    else:
        ps += [flame(0.0, 0.0, 0.06, 0.30, 0.10, (0.02, 0.0)), flame(0.10, 0.05, 0.06, 0.18, 0.05, (0.03, 0.02))]
    ps += spit_fork(-0.78) + spit_fork(0.78)
    Z = 0.86
    ps.append((IRON, (-0.90, -0.02, Z - 0.02), (0.92, 0.02, Z + 0.02), 'x'))                # the spit
    ps += [(IRON, (0.90, -0.02, Z - 0.20), (0.94, 0.02, Z + 0.02), None), (TIMBER, (0.88, -0.03, Z - 0.30), (0.96, 0.10, Z - 0.20), None)]   # the crank and its handle
    if kind == 'boar':
        C = 'autumn.302'   # the crust drawing: browned, crackled
        ps.append(lathe(C, [(-0.36, 0.06), (-0.28, 0.13), (0.10, 0.15), (0.24, 0.11), (0.32, 0.06)], 10, axis='x', c=(0, 0, Z), sy=0.85, grain=1))
        ps.append(hull(C, [(0.26, -0.07, Z - 0.06), (0.26, 0.07, Z - 0.06), (0.26, -0.06, Z + 0.07), (0.26, 0.06, Z + 0.07), (0.46, -0.03, Z - 0.02), (0.46, 0.03, Z - 0.02), (0.44, 0.0, Z + 0.03)]))   # the snout
        for sy in (-1, 1):
            ps.append(ear(C, 0.30, sy * 0.05, Z + 0.06, 0.06))
            ps += [stick(C, (0.14, sy * 0.06, Z - 0.08), (0.36, sy * 0.05, Z - 0.16), 0.05), stick(C, (-0.24, sy * 0.06, Z - 0.06), (-0.44, sy * 0.05, Z - 0.14), 0.05)]   # legs trussed fore and aft
        ps.append(blobp('red.302', (0.47, 0.0, Z + 0.0), 0.035, seed=711))   # an apple in its mouth
        ps += [(IRON, (-0.30, -0.16, 0.10), (0.30, 0.16, 0.13), None), (IRON, (-0.30, -0.16, 0.10), (0.30, -0.13, 0.16), None),
               (IRON, (-0.30, 0.13, 0.10), (0.30, 0.16, 0.16), None)]                     # the drip pan in front of the logs
    else:
        C = 'autumn.302'
        for bx in (-0.22, 0.20):   # two trussed birds
            ps.append(lathe(C, [(bx - 0.13, 0.04), (bx - 0.09, 0.09), (bx + 0.06, 0.09), (bx + 0.12, 0.05)], 8, axis='x', c=(0, 0, Z), sy=0.9, grain=1))
            for sy in (-1, 1): ps.append(stick(C, (bx + 0.06, sy * 0.05, Z - 0.04), (bx + 0.16, sy * 0.04, Z + 0.06), 0.04))   # drumsticks
        ps += [lathe(IRON, [(0.04, 0.09), (0.10, 0.12), (0.18, 0.11), (0.22, 0.07)], 8, c=(0.0, 0.50, 0), grain=0),          # the kettle in the embers
               stick(IRON, (-0.08, 0.50, 0.21), (0.0, 0.50, 0.30), 0.03), stick(IRON, (0.08, 0.50, 0.21), (0.0, 0.50, 0.30), 0.03)]
        ps.append(lathe(TIMBER, [(-0.50, 0.13), (0.50, 0.13)], 8, axis='x', c=(0.0, -0.78, 0.13), grain=1))                 # a log to sit on
        ps += [lathe('wood.303', [(-0.51, 0.12), (-0.50, 0.12)], 8, axis='x', c=(0.0, -0.78, 0.13), grain=0),
               lathe('wood.303', [(0.50, 0.12), (0.51, 0.12)], 8, axis='x', c=(0.0, -0.78, 0.13), grain=0)]
    return ps


# ---------------------------------------------------------------- braziers beyond brazier_a
def brazier_pedestal():
    """A fire bowl on a stone pedestal for a gate or a square's corner, 0.9 across the bowl and 1.6 to the flame tips:
    a square stepped stone foot, a short round shaft, a moulded neck and a wide shallow iron bowl with a rolled rim,
    coals heaped in it and flames over them."""
    ps = [(ASHLAR, (-0.36, -0.36, 0.0), (0.36, 0.36, 0.14), None), (ASHLAR, (-0.28, -0.28, 0.14), (0.28, 0.28, 0.24), None),
          lathe(ASHLAR, [(0.24, 0.17), (0.80, 0.15)], 10, grain=3), lathe(ASHLAR, [(0.80, 0.20), (0.88, 0.22), (0.92, 0.16)], 10, grain=0)]
    ps.append(lathe(IRON, [(0.92, 0.16), (0.98, 0.34), (1.06, 0.44)], 12, grain=0))         # the bowl
    ps += ring(IRON, [(1.04, 0.46), (1.10, 0.46)], 0.06, 12, grain=0)                     # its rolled rim
    ps.append(lathe(GLASS, [(1.02, 0.40), (1.10, 0.38), (1.16, 0.22)], 10, grain=0))      # the coals
    for (x0, y0, x1, y1) in ((-0.22, -0.08, 0.04, 0.06), (0.18, -0.12, 0.0, 0.08), (0.04, 0.22, -0.06, -0.02)):
        ps.append(stick('ink', (x0, y0, 1.10), (x1, y1, 1.22), 0.07))                     # billets in the coals
    ps += [flame(0.0, 0.0, 1.12, 0.48, 0.14, (0.03, 0.0)), flame(-0.20, 0.08, 1.12, 0.28, 0.07, (-0.04, 0.03)),
           flame(0.18, -0.10, 1.12, 0.30, 0.07, (0.04, -0.02)), flame(0.06, 0.20, 1.12, 0.22, 0.06, (0.02, 0.04))]
    return ps


# ================================================================ animals
# Bodies are turned solids along X, the head toward +X, as the animals in build.py. Sizes are set against the
# kit's horse (1.95 at the ears) and sheep, not against life: the kit's people and houses are compressed the
# same way.
def goat(m, pose='stand', horns=True, beard=False, belly=None):
    """One goat, about 0.95 long and 0.80 to the top of its head standing: a lean barrel of a body on long thin
    legs, a short upturned tail, a wedge head on a raised neck, ears out to the side, horns sweeping back.
    pose 'graze': head down to the grass; 'look': head up and turned a little toward -Y."""
    b = belly or m
    ps = [lathe(m, [(-0.32, 0.08), (-0.25, 0.15), (0.14, 0.16), (0.25, 0.11)], 8, axis='x', c=(0, 0, 0.56), sy=0.80, grain=1),
          hull(b, [(-0.20, -0.09, 0.46), (0.12, -0.09, 0.46), (-0.20, 0.09, 0.46), (0.12, 0.09, 0.46), (-0.16, 0.0, 0.40), (0.08, 0.0, 0.40)])]   # the belly
    for lx in (-0.21, 0.16):
        for ly in (-0.075, 0.075):
            ps += [aleg(m, lx, ly, 0.06, 0.50, 0.055), aleg(BLACK, lx, ly, 0.0, 0.06, 0.055)]
    ps.append(stick(m, (-0.28, 0.0, 0.64), (-0.36, 0.0, 0.74), 0.05))                     # the tail, up
    if pose == 'graze':
        neck = [(0.16, -0.07, 0.52), (0.16, 0.07, 0.52), (0.18, -0.07, 0.68), (0.18, 0.07, 0.68), (0.36, -0.05, 0.22), (0.36, 0.05, 0.22), (0.40, -0.05, 0.32), (0.40, 0.05, 0.32)]
        hx, hz, d = 0.40, 0.26, (0.04, -1.0)    # head root, and the direction the muzzle points (x, z)
    else:
        neck = [(0.14, -0.07, 0.56), (0.14, 0.07, 0.56), (0.20, -0.07, 0.70), (0.20, 0.07, 0.70), (0.30, -0.05, 0.80), (0.30, 0.05, 0.80), (0.36, -0.05, 0.86), (0.36, 0.05, 0.86)]
        hx, hz, d = 0.35, 0.86, (0.85, -0.55)
    ps.append(hull(m, neck))
    # the head: a wedge from the poll to a narrow muzzle 0.18 along d
    ux, uz = d; px, pz = -uz, ux          # along the head, and across it (up from the brow)
    P = lambda a, w, c: (hx + ux * a + px * c, w, hz + uz * a + pz * c)
    ps.append(hull(m, [P(0.0, s * 0.055, 0.04) for s in (-1, 1)] + [P(0.0, s * 0.055, -0.05) for s in (-1, 1)] +
                      [P(0.18, s * 0.03, 0.01) for s in (-1, 1)] + [P(0.17, s * 0.03, -0.04) for s in (-1, 1)]))
    ps += [blobp(BLACK, P(0.06, s * 0.057, 0.02), 0.014, seed=720 + s) for s in (-1, 1)]   # eyes
    for s in (-1, 1):   # ears out sideways
        e0 = P(-0.01, s * 0.05, 0.0)
        ps.append(hull(m, [e0, (e0[0] + 0.03, e0[1], e0[2]), (e0[0], e0[1], e0[2] + 0.03), (e0[0] - 0.02, e0[1] + s * 0.11, e0[2] - 0.03), (e0[0] + 0.01, e0[1] + s * 0.11, e0[2] - 0.02)]))
    if horns:
        for s in (-1, 1):
            h0 = P(0.01, s * 0.03, 0.05); h1 = (h0[0] - 0.07, h0[1] + s * 0.02, h0[2] + 0.09); h2 = (h1[0] - 0.08, h1[1] + s * 0.02, h1[2] + 0.01)
            ps += [stick('bone.301', h0, h1, 0.035), stick('bone.301', h1, h2, 0.03)]
    if beard:
        c0 = P(0.13, 0.0, -0.05)
        ps.append(hull(m, [(c0[0] - 0.02, -0.015, c0[2]), (c0[0] + 0.02, -0.015, c0[2]), (c0[0] - 0.02, 0.015, c0[2]), (c0[0] + 0.02, 0.015, c0[2]), (c0[0] - 0.01, 0.0, c0[2] - 0.09)]))
    return ps

GOATS = [(0.0, 0.0, 15, 1.0), (0.78, -0.42, 160, 0.92), (-0.62, 0.40, 290, 0.62)]   # x, y, heading, scale: billy, nanny, kid
def goats():
    """Three goats loose on a verge: a white billy with horns and a beard, head up; a brown nanny grazing; a black
    and white kid, small, looking about."""
    (x0, y0, r0, k0), (x1, y1, r1, k1), (x2, y2, r2, k2) = GOATS
    return (xform(goat(WHITE, 'look', True, True), x0, y0, r0, k0) + xform(goat(BROWN, 'graze', True, False, belly=BLACK), x1, y1, r1, k1) +
            xform(goat(BLACK, 'look', False, False, belly=WHITE), x2, y2, r2, k2))


# ---------------------------------------------------------------- ducks
# Floating pieces are built for water at -0.30 (CONVENTIONS "Pieces in water"); placed at 0 on inland water they
# ride up to its surface. Each duck sits low, its body a third under the line.
WL = -0.30
def duck(m_body, m_head, m_breast=None, ring=False, up=False):
    """A dabbling duck 0.36 long, floating (or standing at 0 when up), head toward +X: a boat of a body with an
    upturned tail, a round head on a short neck, a flat yellow bill."""
    z = 0.12 if up else WL + 0.045     # the body's centre line
    ps = [lathe(m_body, [(-0.16, 0.03), (-0.11, 0.07), (0.05, 0.075), (0.12, 0.05)], 8, axis='x', c=(0, 0, z), sy=0.85, grain=1),
          hull(m_body, [(-0.12, -0.035, z), (-0.12, 0.035, z), (-0.12, -0.03, z + 0.05), (-0.12, 0.03, z + 0.05), (-0.21, 0.0, z + 0.08), (-0.20, 0.0, z + 0.04)]),   # tail, up
          hull(m_head, [(0.07, -0.035, z + 0.03), (0.07, 0.035, z + 0.03), (0.11, -0.03, z + 0.12), (0.11, 0.03, z + 0.12), (0.12, 0.0, z + 0.02)]),   # neck
          blobp(m_head, (0.125, 0.0, z + 0.15), 0.045, seed=731),
          hull('gold', [(0.16, -0.022, z + 0.13), (0.16, 0.022, z + 0.13), (0.16, -0.02, z + 0.155), (0.16, 0.02, z + 0.155), (0.235, -0.018, z + 0.125), (0.235, 0.018, z + 0.13)])]
    if m_breast: ps.append(lathe(m_breast, [(0.03, 0.07), (0.07, 0.072), (0.12, 0.05)], 8, axis='x', c=(0, 0, z + 0.005), sy=0.86, grain=0))
    if ring: ps.append(lathe('bone.302', [(0.088, 0.035), (0.098, 0.035)], 8, axis='x', c=(0, 0, z + 0.075), grain=0))   # the drake's white collar
    ps += [blobp(BLACK, (0.145, s * 0.04, z + 0.165), 0.010, seed=735 + s) for s in (-1, 1)]
    for s in (-1, 1):   # a folded wing on each side, a step darker, a blue speculum at its back
        ps.append(hull(m_body if m_body != BROWN else 'dirt', [(-0.10, s * 0.062, z + 0.01), (0.04, s * 0.066, z + 0.01), (-0.10, s * 0.05, z + 0.06), (0.04, s * 0.055, z + 0.06), (-0.15, s * 0.04, z + 0.05)]))
        ps.append(hull('blue', [(-0.09, s * 0.067, z + 0.015), (-0.05, s * 0.068, z + 0.015), (-0.09, s * 0.064, z + 0.04), (-0.05, s * 0.065, z + 0.04)]))
    if up:
        ps += [aleg('autumn', 0.0, s * 0.03, 0.0, z - 0.05, 0.025) for s in (-1, 1)]
    return ps

DRAKE = lambda **kw: duck(GREY, 'grass', BROWN, ring=True, **kw)
HEN_DUCK = lambda **kw: duck(BROWN, BROWN, **kw)
DUCKS = [(0.0, 0.0, 20, 'd'), (0.42, 0.22, 35, 'h'), (-0.46, 0.30, 200, 'h'), (0.18, -0.48, 300, 'd')]   # x, y, heading, drake or duck
def ducks():
    """Four ducks afloat on a pond, two drakes (grey, a green head and a white collar, a chestnut breast) and two
    brown ducks, paddling in loose company."""
    return [p for x, y, r, k in DUCKS for p in xform(DRAKE() if k == 'd' else HEN_DUCK(), x, y, r)]

DUCKS_BANK = [(0.0, 0.0, 330, 'h'), (0.34, 0.18, 120, 'd'), (-0.30, 0.22, 60, 'h')]
def ducks_bank():
    """Three ducks out of the water on a bank or a yard, standing on orange legs."""
    return [p for x, y, r, k in DUCKS_BANK for p in xform(DRAKE(up=True) if k == 'd' else HEN_DUCK(up=True), x, y, r)]


# ================================================================ road furniture
def milestone(kind):
    """A milestone at a road's edge. 'post': a dressed stone post 0.40 wide and 0.95 tall with a rounded head, the
    miles cut in its front face (+Y here, -Z in glTF) as dark numerals and a pointing hand, set in a turf-grown
    footing. 'slab': an older, rougher stone, 0.75 tall and leaning back, lichened, one deep-cut numeral."""
    ps = []
    if kind == 'post':
        ps.append(hull('dirt', [(0.34 * math.cos(ang(i, 8)), 0.30 * math.sin(ang(i, 8)), 0.0) for i in range(8)] +
                               [(0.24 * math.cos(ang(i, 8)), 0.20 * math.sin(ang(i, 8)), 0.05) for i in range(8)]))
        ps.append((DRESSED, (-0.20, -0.15, 0.0), (0.20, 0.15, 0.72), 'z'))
        ps.append(hull(DRESSED, [(0.20 * math.cos(a), y, 0.72 + 0.20 * math.sin(a)) for a in [math.radians(t) for t in range(0, 181, 30)] for y in (-0.15, 0.15)]))   # the rounded head
        ps.append((DRESSED, (-0.23, -0.18, 0.0), (0.23, 0.18, 0.10), None))                 # a plinth course
        F = 0.152   # the front face, just proud of it
        ps += [('ink', (-0.10, F - 0.01, 0.56), (-0.06, F + 0.005, 0.68), None), ('ink', (-0.02, F - 0.01, 0.56), (0.02, F + 0.005, 0.68), None),
               ('ink', (0.06, F - 0.01, 0.56), (0.10, F + 0.005, 0.68), None)]                 # III
        ps += [('ink', (-0.12, F - 0.01, 0.40), (0.06, F + 0.005, 0.43), None), hull('ink', [(0.06, F - 0.01, 0.37), (0.06, F + 0.005, 0.37), (0.06, F - 0.01, 0.46), (0.06, F + 0.005, 0.46), (0.13, F - 0.01, 0.415), (0.13, F + 0.005, 0.415)])]   # an arrow
        ps += [('ink', (-0.06, F - 0.01, 0.24), (-0.02, F + 0.005, 0.32), None), ('ink', (0.02, F - 0.01, 0.24), (0.06, F + 0.005, 0.32), None)]   # II on the lower line
        ps += [blobp('grass', (0.22, 0.10, 0.04), 0.07, sq=0.6, seed=741), blobp('grass', (-0.24, -0.06, 0.035), 0.06, sq=0.6, seed=742)]
    else:
        L = 0.10   # the lean back (toward -Y)
        S = lambda x, y, z: (x, y - L * z, z)
        pts = []
        for z, w, d in ((0.0, 0.26, 0.13), (0.50, 0.24, 0.12), (0.68, 0.17, 0.11), (0.76, 0.06, 0.09)):
            pts += [S(sx * w, sy * d, z) for sx in (-1, 1) for sy in (-1, 1)]
        ps.append(hull(STONE, pts))
        ps.append(hull('pine', [S(-0.25, -0.126, 0.40), S(-0.06, -0.126, 0.52), S(-0.25, -0.126, 0.60), S(-0.24, -0.135, 0.46), S(-0.12, -0.135, 0.56)]))   # lichen on the back
        ps.append(hull('pine', [S(0.10, 0.125, 0.56), S(0.22, 0.12, 0.50), S(0.18, 0.125, 0.64), S(0.12, 0.13, 0.60)]))
        F = 0.126
        ps += [hull('ink', [S(-0.03, F, 0.30), S(0.03, F, 0.30), S(-0.03, F, 0.46), S(0.03, F, 0.46), S(-0.03, F - 0.015, 0.30), S(0.03, F - 0.015, 0.46)]),
               hull('ink', [S(-0.10, F, 0.30), S(-0.05, F, 0.30), S(-0.10, F, 0.46), S(-0.05, F, 0.46), S(-0.10, F - 0.015, 0.38)])]   # a deep-cut figure
        ps += [blobp('grass', (0.20, 0.12, 0.04), 0.08, sq=0.6, seed=743), blobp('grass', (-0.18, 0.14, 0.035), 0.07, sq=0.6, seed=744), blobp('grass', (0.05, -0.18, 0.03), 0.06, sq=0.6, seed=745)]
    return ps


# ================================================================ a horse in a cart's shafts
def harness():
    """A draught horse's harness over horse(): a padded collar round the neck's root with its hames, a saddle pad
    with a back band, traces running back along its sides, and blinkers."""
    ps = []
    # the collar: a thick ring standing round the neck's root, leaning back with the neck
    cx, cz = 0.50, 1.38
    for i in range(10):
        a0, a1 = 2 * math.pi * i / 10, 2 * math.pi * (i + 1) / 10
        pts = []
        for a in (a0, a1):
            for r in (0.15, 0.22):
                yy, zz = r * math.cos(a), r * math.sin(a) * 1.35
                for dx in (-0.05, 0.05): pts.append((cx + dx + 0.18 * zz / 0.30 * 0.5, yy, cz + zz))
        ps.append(hull(BLACK, pts, 0))
    for s in (-1, 1):   # the hames: brass-tipped bars up the collar's sides
        ps.append(stick('gold', (cx + 0.06, s * 0.21, cz - 0.24), (cx + 0.18, s * 0.17, cz + 0.30), 0.04))
    ps.append(hull(BLACK, [(-0.10, -0.29, 1.20), (0.12, -0.29, 1.20), (-0.10, 0.29, 1.20), (0.12, 0.29, 1.20),
                           (-0.08, -0.22, 1.47), (0.10, -0.22, 1.47), (-0.08, 0.22, 1.47), (0.10, 0.22, 1.47), (0.01, 0.0, 1.52)]))   # the saddle pad
    for s in (-1, 1):
        ps.append(stick(BLACK, (cx - 0.04, s * 0.30, 1.14), (-0.60, s * 0.32, 1.02), 0.05, 0.03))   # the traces
        ps.append(hull(BLACK, [(0.84, s * 0.10, 1.70), (0.94, s * 0.10, 1.66), (0.84, s * 0.10, 1.60), (0.94, s * 0.10, 1.57),
                               (0.84, s * 0.12, 1.70), (0.94, s * 0.12, 1.66), (0.84, s * 0.12, 1.60), (0.94, s * 0.12, 1.57)]))   # blinkers
    ps.append(hull(BLACK, [(-0.66, -0.20, 1.14), (-0.62, -0.20, 1.14), (-0.66, 0.20, 1.14), (-0.62, 0.20, 1.14),
                           (-0.66, -0.26, 0.98), (-0.62, -0.26, 0.98), (-0.66, 0.26, 0.98), (-0.62, 0.26, 0.98)]))   # the breeching
    return ps

HC_AX = -1.60   # the cart's axle, x; the horse stands with its shoulder ahead of the shaft ends
HC_R, HC_BED, HC_HY = 0.62, 0.92, 0.62
def horse_cart(load):
    """A horse between the shafts of a two-wheeled tip cart, 4.2 long along X (the horse's head toward +X): a
    chestnut in a collar and harness, the shafts in its tugs at the saddle, the cart's bed at 0.92 over a pair of
    big wheels at x -1.60. load 'sacks': sacks and a barrel; 'hay': a heaped load of hay roped down. Origin under
    the middle of the whole (horse and cart), so it sits on a road's centre line."""
    ps = xform(horse_body() + harness(), 0.65, 0.0, 0.0)
    z0 = HC_BED - 0.08
    x0, x1 = HC_AX - 0.95, HC_AX + 0.75
    for k in range(7):
        a = x0 + k * (x1 - x0) / 7
        ps.append((STAVE, (a + 0.01, -HC_HY, z0), (a + (x1 - x0) / 7 - 0.01, HC_HY, HC_BED), 'y'))
    for s in (-1, 1):
        ps.append((TIMBER, (x0 - 0.04, s * (HC_HY - 0.08) - 0.06, z0 - 0.14), (x1 + 0.02, s * (HC_HY - 0.08) + 0.06, z0), 'x'))   # the frame
        for z in (HC_BED + 0.02, HC_BED + 0.22):
            ps.append((STAVE, (x0, s * HC_HY - 0.03, z), (x1, s * HC_HY + 0.03, z + 0.17), 'x'))   # side boards
        for x in (x0 + 0.06, HC_AX, x1 - 0.06):
            ps.append((TIMBER, (x - 0.04, s * (HC_HY + 0.03) - 0.035, z0 - 0.10), (x + 0.04, s * (HC_HY + 0.03) + 0.035, HC_BED + 0.44), 'z'))
        yw = s * (HC_HY + 0.14)
        ps += wheel(HC_AX, HC_R, yw - 0.06, yw + 0.06, R=HC_R, rim=0.09, n=14)
        # the shaft: from under the bed out along the horse's side to its shoulder, rising a little
        ps.append(stick(TIMBER, (x0 + 0.20, s * 0.40, z0 - 0.08), (1.10, s * 0.36, 1.12), 0.08))
    ps.append((TIMBER, (HC_AX - 0.07, -HC_HY - 0.22, HC_R - 0.07), (HC_AX + 0.07, HC_HY + 0.22, HC_R + 0.07), 'y'))   # the axle
    ps += [(STAVE, (x0 - 0.06, -HC_HY + 0.03, HC_BED), (x0, HC_HY - 0.03, HC_BED + 0.38), 'y'), (STAVE, (x1, -HC_HY + 0.03, HC_BED), (x1 + 0.06, HC_HY - 0.03, HC_BED + 0.40), 'y')]
    z = HC_BED
    if load == 'sacks':
        ps += shift(sack('tied'), HC_AX - 0.55, -0.30, z) + shift(sack('tied'), HC_AX - 0.55, 0.28, z) + shift(sack('lying'), HC_AX - 0.05, 0.0, z)
        ps += shift(sack('slumped'), HC_AX - 0.30, 0.0, z + 0.26) + shift(barrel(0.85), HC_AX + 0.42, -0.24, z) + shift(crate(0.24, 0.24, 0.40), HC_AX + 0.44, 0.30, z)
    else:
        ps.append(hull(HAYM, [(x0 - 0.10, -HC_HY - 0.08, z + 0.20), (x1 + 0.10, -HC_HY - 0.08, z + 0.20), (x0 - 0.10, HC_HY + 0.08, z + 0.20), (x1 + 0.10, HC_HY + 0.08, z + 0.20),
                              (x0 + 0.05, -HC_HY - 0.02, z + 0.80), (x1 - 0.05, -HC_HY - 0.02, z + 0.84), (x0 + 0.05, HC_HY + 0.02, z + 0.80), (x1 - 0.05, HC_HY + 0.02, z + 0.84),
                              (x0 + 0.30, -0.30, z + 1.10), (x1 - 0.30, 0.25, z + 1.14), (HC_AX - 0.1, 0.0, z + 1.20)], 1))
        for x in (HC_AX - 0.55, HC_AX + 0.35):
            pts = [(x, -HC_HY - 0.12, z + 0.30), (x, -HC_HY - 0.06, z + 0.86), (x, -0.30, z + 1.15), (x, 0.30, z + 1.15), (x, HC_HY + 0.06, z + 0.86), (x, HC_HY + 0.12, z + 0.30)]
            ps += [stick(TIMBER, a, b, 0.045) for a, b in zip(pts, pts[1:])]
    return ps

def horse_body():
    """horse() without its saddle cloth and saddle (its last two parts): the bare horse for the harness."""
    return horse()[:-2]


def life_build(B):
    B('torch_standing_a', torch_standing('pole')); B('torch_standing_b', torch_standing('cresset')); B('torch_standing_c', torch_standing('out'))
    B('campfire_spit_a', campfire_spit('boar')); B('campfire_spit_b', campfire_spit('fowl'))
    B('brazier_b', brazier_pedestal())
    B('goats_a', goats()); B('ducks_a', ducks()); B('ducks_b', ducks_bank())
    B('milestone_a', milestone('post')); B('milestone_b', milestone('slab'))
    B('horse_cart_a', horse_cart('sacks')); B('horse_cart_b', horse_cart('hay'))


def life_meta(M, add, add_t):
    FIRE = lambda at, i=9, d=6, f=0.3: [{'at': g(*at), 'color': '#ff8a3a', 'intensity': i, 'distance': d, 'flicker': f}]
    SMOKE = lambda at: [{'name': 'smoke', 'at': g(*at), 'facing': [0, 1, 0]}]
    add_t([('torch_standing_a', 'lit'), ('torch_standing_b', 'cresset'), ('torch_standing_c', 'burnt out')], 'torch_standing',
          ['gate', 'path_edge', 'camp', 'yard_corner', 'bridge_end', 'roadside'], 'watch', attach=('yard', 'street'),
          torch_standing_a={'lights': FIRE((0.06, -0.03, 2.02), 7, 5),
                            'note': 'A rough timber torch staked into a heap of earth and stones, 2.3 to the flame tip, its head bound in pitch-soaked rag and burning. '
                                    'Line a path, a camp\'s edge or a gate\'s approach with them, 3 to 5 apart, never in a straight row; mix in torch_standing_c. '
                                    'For a wall, use torch_sconce_* (attachments).'},
          torch_standing_b={'lights': FIRE((0.0, 0.0, 2.24), 8, 6),
                            'note': 'An iron cresset 2.5 to the flame tip: a fire cage on a tall iron stem standing on three splayed feet. The better-kept torch: a gate, a bridge end, a lord\'s yard.'},
          torch_standing_c={'note': 'torch_standing_a burnt out, its head charred black: by day, at an old camp, or one dead torch in a lit row.'})
    add_t([('campfire_spit_a', 'boar'), ('campfire_spit_b', 'fowl')], 'campfire_spit', ['camp', 'open_ground', 'roadside', 'inn_yard'], 'camp', attach=('yard',),
          campfire_spit_a={'lights': FIRE((0.0, 0.0, 0.30)), 'decor': SMOKE((0.0, 0.0, 0.60)),
                           'note': 'A travellers\' fire, 1.9 along the spit (X) and 1.1 across: fieldstones round burning logs, an iron spit on two forked uprights at 0.86 '
                                   'with a young boar roasting on it, a drip pan under. The crank is at +X. Leave 1.2 clear round it to sit.'},
          campfire_spit_b={'lights': FIRE((0.0, 0.0, 0.24), 7, 5), 'decor': SMOKE((0.0, 0.0, 0.45)),
                           'note': 'A smaller fire with two fowl on the spit, a kettle in the embers at -Z (glTF) and a log to sit on at +Z.'})
    add_t([('brazier_b', 'pedestal')], 'brazier', ['gate', 'square_corner', 'bridge_end', 'castle_yard'], 'watch', attach=('street', 'yard'),
          brazier_b={'variant_of': 'brazier_a', 'lights': FIRE((0.0, 0.0, 1.26), 10, 7), 'decor': SMOKE((0.0, 0.0, 1.55)),
                     'note': 'A wide iron fire bowl 0.9 across on a stepped stone pedestal, 1.6 to the flame tips: the formal brazier, in pairs either side of a gate or a bridge end, '
                             'or at a square\'s corners. brazier_a is the yard\'s and the camp\'s.'})
    M['brazier_a']['states'] = ['brazier_a', 'brazier_b']
    del M['brazier_b']['states']
    AN = ['verge', 'farm_yard', 'common', 'roadside']
    add([('goats_a', 'three goats')], 'animal', ['yard', 'street'], ['yard'],
        goats_a={'place': AN + ['hill_slope'], 'trade': 'farm',
                 'note': 'Three goats loose, 2.0 x 1.4: a white billy with horns and a beard (0.80 at the head), a brown nanny grazing, a black and white kid. On a verge, a common, a farm yard or a hill. Any turn.'})
    add([('ducks_a', 'ducks afloat'), ('ducks_b', 'ducks on the bank')], 'animal', ['water'], ['water'],
        ducks_a={'place': ['pond_mid', 'pond_edge', 'river_slow', 'mill_pond'],
                 'note': 'Four ducks afloat (two green-headed drakes, two brown ducks) over about 1.3 x 1.0. Built for water at -0.30; at height 0 on inland water they ride up to its surface. '
                         'Keep them 0.6 in from a bank. Each bobs on its own.'},
        ducks_b={'attach': ['yard', 'street'], 'place': ['pond_bank', 'farm_yard', 'river_bank'], 'in_water': False,
                 'note': 'Three ducks standing out of the water on orange legs: on a pond\'s or a river\'s bank, near ducks_a, or in a farm yard. Any turn.'})
    RD = ['roadside', 'junction', 'road_edge']
    add([('milestone_a', 'dressed post'), ('milestone_b', 'old slab')], 'milestone', ['street', 'road_edge'], ['road'],
        milestone_a={'front': True, 'place': RD,
                     'note': 'A dressed stone milestone 0.46 wide and 0.92 tall with a rounded head, the miles cut on its face (-Z in glTF): III, an arrow, II. Face it onto the road, 0.6 off its edge.'},
        milestone_b={'front': True, 'place': RD + ['old_road', 'moor'],
                     'note': 'An older rough milestone 0.75 tall, leaning back, lichened, one deep-cut figure on its face (-Z in glTF): an old road, a moor track.'})
    add([('horse_cart_a', 'horse and cart, sacks'), ('horse_cart_b', 'horse and cart, hay')], 'animal', ['street', 'yard'], ['yard', 'market', 'road'],
        horse_cart_a={'front': True, 'place': ['road', 'market_street', 'inn_yard', 'farm_yard'], 'origin': 'bottom centre of the whole, under the shaft ends; the horse\'s head toward +X',
                      'note': 'A chestnut horse in collar and harness between the shafts of a two-wheeled cart, 4.3 long along X, the horse\'s head toward +X, '
                              'loaded with sacks, a barrel and a crate. Stand it on a road\'s centre line, heading along it; leave 1.0 clear either side.'},
        horse_cart_b={'front': True, 'place': ['road', 'farm_yard', 'field_edge'], 'origin': 'as horse_cart_a',
                      'note': 'horse_cart_a with a heaped load of hay roped down, 2.0 tall: haymaking, a farm road.'})
    for n in ('horse_cart_a', 'horse_cart_b'):   # horse_a's tail flick and slow nod, moved with the horse to x 0.65
        M[n]['loop'] = [dict(kind='flick', pivot=[0.65 - 0.66, 1.26, 0], axis=[1, 0, 0], amp=10, freq=0.25, box=[0.65 - 0.85, 0.55, -0.1, 0.65 - 0.62, 1.3, 0.1]),
                        dict(kind='shift', pivot=[0.65 + 0.6, 1.4, 0], axis=[0, 0, 1], amp=-5, freq=0.12, box=[0.65 + 0.57, 1.1, -0.2, 0.65 + 1.12, 1.95, 0.2])]
