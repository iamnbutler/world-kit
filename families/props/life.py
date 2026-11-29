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
GOAT_DROP = 0.08   # the body sits this much lower than a sheep's on shorter legs, so a goat isn't all leg
def goat(m, pose='stand', horns=True, beard=False, belly=None):
    return xform(goat_upper(m, pose, horns, beard, belly), z=-GOAT_DROP) + goat_legs(m)

def goat_legs(m):
    ps = []
    for lx in (-0.21, 0.16):
        for ly in (-0.075, 0.075):
            ps += [aleg(m, lx, ly, 0.06, 0.50 - GOAT_DROP, 0.065), aleg(BLACK, lx, ly, 0.0, 0.06, 0.065)]
    return ps

def goat_upper(m, pose, horns, beard, belly):
    """One goat, about 0.95 long and 0.80 to the top of its head standing: a lean barrel of a body on long thin
    legs, a short upturned tail, a wedge head on a raised neck, ears out to the side, horns sweeping back.
    pose 'graze': head down to the grass; 'look': head up and turned a little toward -Y."""
    b = belly or m
    ps = [lathe(m, [(-0.32, 0.08), (-0.25, 0.15), (0.14, 0.16), (0.25, 0.11)], 8, axis='x', c=(0, 0, 0.56), sy=0.80, grain=1),
          hull(b, [(-0.20, -0.09, 0.46), (0.12, -0.09, 0.46), (-0.20, 0.09, 0.46), (0.12, 0.09, 0.46), (-0.16, 0.0, 0.40), (0.08, 0.0, 0.40)])]   # the belly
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

GOATS = [(0.0, 0.0, 15, 1.25), (0.98, -0.52, 160, 1.15), (-0.78, 0.50, 290, 0.85)]   # x, y, heading, scale: billy, nanny, kid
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
    """A dabbling duck 0.36 long (ducks() draws it 1.25 times that), floating (or standing at 0 when up), head toward +X: a boat of a body with an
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
DUCK_K = 1.25   # ducks at life size vanish at this camera: drawn a quarter over
def ducks():
    """Four ducks afloat on a pond, two drakes (grey, a green head and a white collar, a chestnut breast) and two
    brown ducks, paddling in loose company."""
    return [p for x, y, r, k in DUCKS for p in xform(DRAKE() if k == 'd' else HEN_DUCK(), x * DUCK_K, y * DUCK_K, r, DUCK_K, WL * (1 - DUCK_K))]   # scaled about the waterline

DUCKS_BANK = [(0.0, 0.0, 330, 'h'), (0.34, 0.18, 120, 'd'), (-0.30, 0.22, 60, 'h')]
def ducks_bank():
    """Three ducks out of the water on a bank or a yard, standing on orange legs."""
    return [p for x, y, r, k in DUCKS_BANK for p in xform(DRAKE(up=True) if k == 'd' else HEN_DUCK(up=True), x * DUCK_K, y * DUCK_K, r, DUCK_K)]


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


# ---------------------------------------------------------------- a gibbet
def chain(p0, p1, n):
    """A short chain from p0 down to p1: n links, alternately turned, each a little iron block."""
    out = []
    for i in range(n):
        a = [p0[k] + (p1[k] - p0[k]) * i / n for k in range(3)]; b = [p0[k] + (p1[k] - p0[k]) * (i + 1) / n for k in range(3)]
        w, d = (0.05, 0.02) if i % 2 else (0.02, 0.05)
        out.append(hull(IRON, [(a[0] + sx * w / 2, a[1] + sy * d / 2, a[2] - 0.01) for sx in (-1, 1) for sy in (-1, 1)] +
                              [(b[0] + sx * w / 2, b[1] + sy * d / 2, b[2] + 0.01) for sx in (-1, 1) for sy in (-1, 1)]))
    return out

def gibbet():
    """A gibbet by the road, 4.1 tall: a weathered square post on a heap of stones, braced at its foot, an arm
    out 1.3 toward +X at 3.8 on a diagonal brace, and an iron cage hung from it on a chain, empty, its door
    hanging open, bones in its floor. A crow sits on the arm's end."""
    W = 'stone.302'   # timber gone grey
    ps = [(W, (-0.12, -0.12, 0.0), (0.12, 0.12, 4.02), 'z'),
          (W, (-0.20, -0.09, 3.76), (1.42, 0.09, 3.96), 'x'),
          stick(W, (0.08, 0.0, 3.05), (0.86, 0.0, 3.80), 0.11)]
    for a in (0, 120, 240):   # struts at the foot
        c, s_ = math.cos(math.radians(a + 30)), math.sin(math.radians(a + 30))
        ps.append(stick(W, (0.70 * c, 0.70 * s_, 0.02), (0.10 * c, 0.10 * s_, 0.95), 0.09))
    ps += fieldstones(9, 0.36, 81, k0=0.12) + [hull('dirt', [(0.55 * math.cos(ang(i, 8)), 0.50 * math.sin(ang(i, 8)), 0.0) for i in range(8)] +
                                                             [(0.30 * math.cos(ang(i, 8)), 0.28 * math.sin(ang(i, 8)), 0.09) for i in range(8)])]
    CX, ZT, ZB, R = 1.20, 2.82, 1.40, 0.30     # the cage: its axis, top and bottom, radius
    ps += [(IRON, (CX - 0.03, -0.03, 3.68), (CX + 0.03, 0.03, 3.76), None)] + chain((CX, 0.0, 3.68), (CX, 0.0, ZT + 0.16), 5)
    ps.append(lathe(IRON, [(ZT, R * 0.55), (ZT + 0.12, 0.10), (ZT + 0.16, 0.05)], 8, c=(CX, 0, 0), grain=0))      # its domed top
    ps += ring(IRON, [(ZT - 0.04, R), (ZT + 0.02, R)], 0.04, 10, c=(CX, 0, 0), grain=0)
    ps += ring(IRON, [(ZB + 0.55, R), (ZB + 0.60, R)], 0.04, 10, c=(CX, 0, 0), grain=0)
    ps.append(lathe(IRON, [(ZB - 0.03, R), (ZB + 0.03, R)], 10, c=(CX, 0, 0), grain=0))                       # its floor
    for i in range(10):   # the bars; the two at the front are the door's, swung open
        a = 2 * math.pi * (i + 0.5) / 10
        if i in (2, 3): continue
        ps.append(stick(IRON, (CX + R * math.cos(a), R * math.sin(a), ZB), (CX + R * math.cos(a), R * math.sin(a), ZT), 0.035))
    hx, hy = CX + R * math.cos(2 * math.pi * 2.0 / 10), R * math.sin(2 * math.pi * 2.0 / 10)   # the door's hinge side
    for k, (dx, dy) in enumerate(((0.10, 0.22), (0.20, 0.26))):
        ps.append(stick(IRON, (hx + dx, hy + dy, ZB + 0.04), (hx + dx, hy + dy, ZT - 0.04), 0.035))
    ps += [stick(IRON, (hx, hy, ZB + 0.57), (hx + 0.22, hy + 0.27, ZB + 0.57), 0.035), stick(IRON, (hx, hy, ZT - 0.03), (hx + 0.22, hy + 0.27, ZT - 0.03), 0.035)]
    ps += [stick('bone', (CX - 0.16, -0.08, ZB + 0.05), (CX + 0.12, 0.10, ZB + 0.07), 0.04), stick('bone', (CX - 0.05, 0.16, ZB + 0.05), (CX + 0.10, -0.12, ZB + 0.06), 0.035),
           blobp('bone', (CX + 0.04, -0.14, ZB + 0.09), 0.07, sq=0.85, seed=83)]   # bones on the cage floor
    ps += xform(crow(), 1.30, 0.0, 180, z=3.96)
    return ps

def crow():
    """A crow perched, 0.30 long, head toward +X."""
    return [lathe(BLACK, [(-0.10, 0.03), (-0.05, 0.055), (0.05, 0.055), (0.09, 0.035)], 6, axis='x', c=(0, 0, 0.09), grain=0),
            hull(BLACK, [(-0.08, -0.03, 0.08), (-0.08, 0.03, 0.08), (-0.08, 0.0, 0.12), (-0.20, -0.03, 0.05), (-0.20, 0.03, 0.05)]),   # tail
            blobp(BLACK, (0.10, 0.0, 0.15), 0.04, seed=85), hull('ink', [(0.13, -0.015, 0.14), (0.13, 0.015, 0.14), (0.13, 0.0, 0.165), (0.19, 0.0, 0.145)]),
            aleg('ink', 0.0, -0.02, 0.0, 0.05, 0.02), aleg('ink', 0.0, 0.02, 0.0, 0.05, 0.02)]


# ---------------------------------------------------------------- roadside crosses
def cross_roadside(kind):
    """A cross where roads meet. 'stone': a dressed stone cross 2.9 tall on three square steps (1.5, 1.1, 0.75),
    a tapered shaft with chamfered arms, lichen on it, flowers left on the top step. 'timber': a timber cross 2.7
    tall under a little gabled roof of boards, on a rough stone footing, a painted board on its shaft and a
    wreath hung on the arm."""
    ps = []
    if kind == 'stone':
        for i, (h, w) in enumerate(((0.20, 0.75), (0.20, 0.55), (0.18, 0.37))):
            z0 = sum(x for x, _ in ((0.20, 0), (0.20, 0), (0.18, 0))[:i])
            ps.append((ASHLAR, (-w, -w, z0), (w, w, z0 + h), None))
        ps.append(hull(DRESSED, [(sx * 0.15, sy * 0.13, 0.58) for sx in (-1, 1) for sy in (-1, 1)] + [(sx * 0.11, sy * 0.095, 2.40) for sx in (-1, 1) for sy in (-1, 1)]))
        ps.append(hull(DRESSED, [(sx * 0.48, sy * 0.09, z) for sx in (-1, 1) for sy in (-1, 1) for z in (2.08, 2.30)] + [(sx * 0.52, 0.0, 2.19) for sx in (-1, 1)]))   # arms, pointed ends
        ps.append(hull(DRESSED, [(sx * 0.11, sy * 0.095, z) for sx in (-1, 1) for sy in (-1, 1) for z in (2.30, 2.78)] + [(0.0, 0.0, 2.84)]))                      # the head
        ps += [hull('pine', [(-0.16, 0.135, 0.62), (0.05, 0.135, 0.62), (-0.15, 0.14, 0.95), (-0.03, 0.14, 0.80)]),
               hull('pine', [(0.30, 0.095, 2.12), (0.46, 0.095, 2.12), (0.30, 0.095, 2.27), (0.42, 0.10, 2.24)]),
               hull('pine', [(sx * 0.76, sy, 0.0) for sx in (-1,) for sy in (-0.75, -0.40)] + [(-0.74, -0.70, 0.12), (-0.74, -0.45, 0.10), (-0.70, -0.60, 0.20)])]
        for i, (x, m) in enumerate(((-0.20, 'red.402'), (0.02, 'gold'), (0.22, 'bone'))):   # flowers on the top step
            ps += [stick('grass', (x, 0.28, 0.58), (x + 0.03, 0.25, 0.74), 0.025), blobp(m, (x + 0.03, 0.25, 0.76), 0.04, seed=90 + i)]
    else:
        W = TIMBER
        ps += fieldstones(7, 0.26, 91, k0=0.10) + [hull('dirt', [(0.36 * math.cos(ang(i, 8)), 0.34 * math.sin(ang(i, 8)), 0.0) for i in range(8)] +
                                                                [(0.20 * math.cos(ang(i, 8)), 0.18 * math.sin(ang(i, 8)), 0.10) for i in range(8)])]
        ps += [(W, (-0.09, -0.09, 0.0), (0.09, 0.09, 2.55), 'z'), (W, (-0.62, -0.08, 1.92), (0.62, 0.08, 2.08), 'x')]
        for sx in (-1, 1):   # the little roof: two boards pitched over the head, gable ends to the front and back
            ps.append(hull('wood.001', [(0.0, y, 2.86) for y in (-0.34, 0.34)] + [(sx * 0.78, y, 2.32) for y in (-0.34, 0.34)] +
                                        [(0.0, y, 2.80) for y in (-0.34, 0.34)] + [(sx * 0.78, y, 2.26) for y in (-0.34, 0.34)]))
        ps.append((W, (-0.05, -0.36, 2.80), (0.05, 0.36, 2.90), 'y'))   # the ridge board
        ps += [(DRESSED, (-0.14, 0.09, 1.28), (0.14, 0.115, 1.62), None), ('blue', (-0.11, 0.115, 1.31), (0.11, 0.125, 1.59), None),
               ('gold', (-0.02, 0.125, 1.36), (0.02, 0.13, 1.54), None), ('gold', (-0.07, 0.125, 1.46), (0.07, 0.13, 1.50), None)]   # the painted board
        for i in range(8):   # a wreath of greenery hung on the left arm
            a = 2 * math.pi * i / 8
            ps.append(blobp('grass' if i % 3 else 'red.402', (-0.42 + 0.12 * math.cos(a), 0.10, 1.82 + 0.12 * math.sin(a)), 0.045, sq=0.8, seed=95 + i))
    return ps


# ---------------------------------------------------------------- a toll gate
TG_SPAN = 4.2   # pivot post to rest post: the bar closes a road up to 3.8 wide
def tollgate_bar(raised):
    """A toll bar: a squared post with an iron pivot at 1.05, a long pole painted in red and white bands reaching
    TG_SPAN along +X to a forked rest post, its short end at -X weighted with a box of stones. raised: swung up
    to about 70 degrees, the rest post empty. Origin at the foot of the pivot post."""
    W = TIMBER
    ps = [(W, (-0.13, -0.13, 0.0), (0.13, 0.13, 1.18), 'z'), lathe(W, [(1.18, 0.12), (1.24, 0.06)], 8, grain=0),
          (IRON, (-0.15, -0.06, 0.96), (0.15, 0.06, 1.12), None)]
    ps += [blobp(STONE, (0.20, 0.14, 0.05), 0.08, sq=0.6, seed=101), blobp(STONE, (-0.18, -0.16, 0.05), 0.07, sq=0.6, seed=102)]
    # the forked rest post at the far side
    ps += [(W, (TG_SPAN - 0.08, -0.08, 0.0), (TG_SPAN + 0.08, 0.08, 0.86), 'z'),
           stick(W, (TG_SPAN, 0.0, 0.82), (TG_SPAN, -0.12, 1.08), 0.06), stick(W, (TG_SPAN, 0.0, 0.82), (TG_SPAN, 0.12, 1.08), 0.06)]
    a = math.radians(70 if raised else 0)
    D = lambda r: (r * math.cos(a), 0.0, 1.04 + r * math.sin(a))
    bands = [(-0.95, 0.10, W), (0.10, 0.65, 'bone'), (0.65, 1.20, 'red'), (1.20, 1.75, 'bone'), (1.75, 2.30, 'red'),
             (2.30, 2.85, 'bone'), (2.85, 3.40, 'red'), (3.40, 3.95, 'bone'), (3.95, TG_SPAN + 0.18, 'red')]
    for r0, r1, m in bands:
        w = 0.13 - 0.035 * max(0.0, r0) / TG_SPAN   # the pole tapers toward its tip
        ps.append(stick(m, D(r0), D(r1), w, w * 0.9))
    c0, c1 = D(-0.95), D(-0.45)   # the counterweight: a box of stones on the short end
    ps.append(hull(STAVE, [(c0[0] + dx, sy * 0.17, c0[2] + dz) for dx, dz in ((0.0, -0.20), (0.0, 0.10)) for sy in (-1, 1)] +
                          [(c1[0] + dx, sy * 0.17, c1[2] + dz) for dx, dz in ((0.0, -0.20), (0.0, 0.10)) for sy in (-1, 1)]))
    for k in range(3):
        f = 0.2 + 0.3 * k; q = [c0[i] + (c1[i] - c0[i]) * f for i in range(3)]
        ps.append(blobp(STONE, (q[0], 0.04 * (k - 1), q[2] + 0.12), 0.08, sq=0.7, seed=105 + k))
    return ps

def tollgate_booth():
    """The toll keeper's booth, 1.6 wide and 1.4 deep, 2.9 to the ridge: a timber-framed box on a stone sill,
    boarded below and open above a counter at 1.05 on its road side (+Y here, -Z in glTF) under a propped
    shutter, a door at +X, a gabled shingle roof, a lantern on a bracket by the hatch and the toll board beside it.
    Big enough for the keeper to stand in."""
    HX, HY, ZE = 0.80, 0.70, 2.30     # half width, half depth, eaves
    W, B = TIMBER, 'wood.001'
    ps = [(STONE, (-HX - 0.05, -HY - 0.05, 0.0), (HX + 0.05, HY + 0.05, 0.16), None)]
    for sx in (-1, 1):
        for sy in (-1, 1): ps.append((W, (sx * HX - 0.07, sy * HY - 0.07, 0.16), (sx * HX + 0.07, sy * HY + 0.07, ZE), 'z'))   # corner posts
    ps += [(B, (-HX, -HY, 0.16), (HX, -HY + 0.05, ZE - 0.02), 'z'),                     # the back, boarded
           (B, (-HX, -HY, 0.16), (-HX + 0.05, HY, ZE - 0.02), 'z'),                     # the -X side
           (B, (-HX, HY - 0.05, 0.16), (HX, HY, 1.00), 'z'),                            # the front below the counter
           (W, (-HX - 0.04, HY - 0.10, 1.00), (HX + 0.04, HY + 0.16, 1.07), 'x'),         # the counter
           (B, (-HX, HY - 0.05, 1.95), (HX, HY, ZE - 0.02), 'z'),                       # the front above the hatch
           ('ink', (-HX + 0.06, HY - 0.06, 1.07), (HX - 0.06, HY - 0.055, 1.95), None),   # the dark inside
           ('ink', (-HX + 0.06, -HY + 0.05, 0.16), (HX - 0.06, HY - 0.06, 0.18), None)]
    ps += [(B, (HX - 0.05, -HY, 0.16), (HX, -0.30, ZE - 0.02), 'z'), (B, (HX - 0.05, 0.40, 0.16), (HX, HY, ZE - 0.02), 'z'),
           (B, (HX - 0.05, -0.30, 2.06), (HX, 0.40, ZE - 0.02), 'z'),
           ('red', (HX - 0.02, -0.30, 0.18), (HX + 0.03, 0.40, 2.06), 'z'), (IRON, (HX + 0.03, 0.26, 1.04), (HX + 0.06, 0.30, 1.12), None)]   # the door
    ps += [(W, (-HX - 0.05, sy * HY - 0.05, ZE - 0.10), (HX + 0.05, sy * HY + 0.05, ZE), 'x') for sy in (-1, 1)]   # wall plates
    # the propped shutter over the hatch, swung up and out
    ps += [hull('red', [(-HX + 0.04, HY + 0.02, 1.98), (HX - 0.04, HY + 0.02, 1.98), (-HX + 0.04, HY + 0.06, 2.01), (HX - 0.04, HY + 0.06, 2.01),
                        (-HX + 0.04, HY + 0.52, 1.72), (HX - 0.04, HY + 0.52, 1.72), (-HX + 0.04, HY + 0.56, 1.75), (HX - 0.04, HY + 0.56, 1.75)]),
           stick(W, (-HX + 0.10, HY + 0.10, 1.07), (-HX + 0.10, HY + 0.50, 1.73), 0.035), stick(W, (HX - 0.10, HY + 0.10, 1.07), (HX - 0.10, HY + 0.50, 1.73), 0.035)]
    # the roof: a gable across X, shingles, ridge at 2.92, eaves out 0.25
    RZ = 2.92
    for sy in (-1, 1):
        ps.append(hull('roof', [(x, 0.0, RZ) for x in (-HX - 0.22, HX + 0.22)] + [(x, sy * (HY + 0.28), ZE - 0.12) for x in (-HX - 0.22, HX + 0.22)] +
                               [(x, 0.0, RZ - 0.08) for x in (-HX - 0.22, HX + 0.22)] + [(x, sy * (HY + 0.28), ZE - 0.20) for x in (-HX - 0.22, HX + 0.22)]))
    for sx in (-1, 1):   # gable boards
        ps.append(hull(B, [(sx * HX + d, y, z) for d in (-0.03, 0.03) for y, z in ((-HY, ZE), (HY, ZE), (0.0, RZ - 0.10))]))
    ps.append((W, (-HX - 0.24, -0.05, RZ - 0.06), (HX + 0.24, 0.05, RZ + 0.04), 'x'))
    # the lantern on its bracket at the front's -X post, and the toll board on the +X post
    ps += [(IRON, (-HX - 0.03, HY + 0.07, 2.02), (-HX + 0.03, HY + 0.40, 2.06), None)] + shift(lantern_head(0, 0, 0, hang=True), -HX, HY + 0.36, 2.02)
    ps += [(W, (HX + 0.02, HY + 0.07, 1.20), (HX + 0.05, HY + 0.09, 1.90), None),
           ('bone.003', (HX + 0.06, HY + 0.02, 1.30), (HX + 0.60, HY + 0.06, 1.88), None)]
    for z in (1.40, 1.52, 1.64, 1.76):
        ps.append(('ink', (HX + 0.12, HY + 0.06, z), (HX + 0.12 + 0.26 + 0.12 * ((z * 10) % 2), HY + 0.07, z + 0.035), None))
    ps.append(lathe(STAVE, [(0.0, 0.17), (0.30, 0.19), (0.55, 0.17)], 8, c=(-HX - 0.30, HY - 0.20, 0), grain=3))   # a keg by the door to sit on
    return ps


# ================================================================ market extras
def scale_steelyard():
    """A steelyard for weighing sacks and carcasses, 2.4 tall: three poles lashed into a tripod, an iron
    steelyard hung from the lashing on a hook, a sack of grain on its short arm's hook, the pea (the sliding
    weight) out on its long arm. Turn it so the beam (along X) shows."""
    ps = []
    for i in range(3):
        a = math.radians(90 + 120 * i)
        ps.append(stick(TIMBER, (0.95 * math.cos(a), 0.95 * math.sin(a), 0.0), (0.06 * math.cos(a), 0.06 * math.sin(a), 2.40), 0.08))
    ps.append(lathe('wood.302', [(2.18, 0.10), (2.34, 0.10)], 8, grain=0))                          # the lashing
    ps += chain((0.0, 0.0, 2.18), (0.0, 0.0, 1.86), 3)
    Z = 1.80
    ps += [(IRON, (-0.30, -0.025, Z - 0.03), (0.85, 0.025, Z + 0.03), 'x'), (IRON, (-0.04, -0.03, Z - 0.02), (0.04, 0.03, Z + 0.08), None)]   # the beam and its fulcrum
    for i in range(6): ps.append(('ink', (0.12 + 0.12 * i, -0.027, Z - 0.012), (0.135 + 0.12 * i, 0.027, Z + 0.012), None))                 # notches
    ps += [lathe(IRON, [(Z - 0.22, 0.07), (Z - 0.10, 0.09), (Z - 0.04, 0.04)], 8, c=(0.62, 0, 0), grain=0), (IRON, (0.60, -0.015, Z - 0.06), (0.64, 0.015, Z + 0.04), None)]   # the pea
    ps += chain((-0.24, 0.0, Z - 0.02), (-0.24, 0.0, Z - 0.30), 3)
    ps += shift(sack('tied'), -0.24, 0.0, Z - 0.30 - 0.43)                                       # a sack hung on the hook
    ps += shift(sack('slumped'), 0.40, -0.40, 0.0) + shift(sack('tied'), -0.55, 0.30, 0.0)
    return ps

def scale_balance():
    """A merchant's balance on a small table, 1.2 x 0.6 at 0.78: a turned post with a beam across, two brass pans
    hung by cords, one heaped with spice, a box of graded weights and a stack of them beside it. Front (the side
    the buyer stands at) +Y here, -Z in glTF."""
    ps = [(STAVE, (-0.60, -0.30, 0.72), (0.60, 0.30, 0.78), 'x')]
    for sx in (-1, 1):
        ps += [(TIMBER, (sx * 0.52 - 0.04, sy * 0.24 - 0.04, 0.0), (sx * 0.52 + 0.04, sy * 0.24 + 0.04, 0.72), 'z') for sy in (-1, 1)]
        ps.append((TIMBER, (sx * 0.52 - 0.03, -0.24, 0.18), (sx * 0.52 + 0.03, 0.24, 0.24), 'y'))
    Z = 0.78
    ps += [(TIMBER, (-0.08, -0.08, Z), (0.08, 0.08, Z + 0.05), None), lathe(TIMBER, [(Z + 0.05, 0.035), (Z + 0.62, 0.03)], 8, grain=3),
           lathe('gold', [(Z + 0.62, 0.035), (Z + 0.68, 0.0)], 6, grain=0),
           ('gold', (-0.40, -0.02, Z + 0.56), (0.40, 0.02, Z + 0.60), 'x'), hull('gold', [(-0.02, 0.025, Z + 0.58), (0.02, 0.025, Z + 0.58), (0.0, 0.025, Z + 0.44)])]   # the beam and pointer
    for sx in (-1, 1):
        x = sx * 0.38
        ps += [stick('wood', (x, 0.0, Z + 0.56), (x - 0.10, -0.06, Z + 0.10), 0.015), stick('wood', (x, 0.0, Z + 0.56), (x + 0.10, -0.06, Z + 0.10), 0.015),
               stick('wood', (x, 0.0, Z + 0.56), (x, 0.11, Z + 0.10), 0.015),
               lathe('gold', [(Z + 0.06, 0.06), (Z + 0.10, 0.13), (Z + 0.11, 0.13)], 10, c=(x, 0, 0), grain=0)]
    ps += [lathe('autumn.301', [(Z + 0.10, 0.10), (Z + 0.15, 0.05)], 8, c=(-0.38, 0, 0), grain=0)]   # spice heaped in the left pan
    ps += [(STAVE, (0.18, 0.08, Z), (0.50, 0.26, Z + 0.06), 'x'), ('ink', (0.20, 0.10, Z + 0.055), (0.48, 0.24, Z + 0.06), None)]
    for i, (x, r, h) in enumerate(((0.24, 0.035, 0.04), (0.31, 0.03, 0.035), (0.38, 0.025, 0.03), (0.44, 0.02, 0.025))):
        ps.append(lathe(IRON, [(Z + 0.06, r), (Z + 0.06 + h, r)], 6, c=(x, 0.17, 0), grain=0))
    ps += [lathe(IRON, [(Z, 0.06), (Z + 0.05, 0.06)], 8, c=(-0.12, 0.18, 0), grain=0), lathe(IRON, [(Z + 0.05, 0.045), (Z + 0.09, 0.045)], 8, c=(-0.12, 0.18, 0), grain=0)]
    ps += shift(sack('open'), 0.30, 0.55, 0.0) + shift(basket(), -0.70, 0.35, 0.0)
    return ps

ICE = 'bone.302'
def table_fish():
    """The fishwife's table, 1.9 x 0.8 at 0.85: a trestle table with a raised rim holding a bed of crushed ice,
    fish laid head to tail on it (silver, blue-backed and a red one), a big fish across the end, a knife; a creel
    of fish and a bucket under it. Front +Y here (-Z in glTF)."""
    Z = 0.85
    ps = [(STAVE, (-0.95, -0.40, Z - 0.06), (0.95, 0.40, Z), 'x')]
    for sx in (-1, 1):   # trestles
        for sy in (-1, 1): ps.append(stick(TIMBER, (sx * 0.78, sy * 0.36, 0.0), (sx * 0.78, sy * 0.24, Z - 0.06), 0.07))
        ps.append((TIMBER, (sx * 0.78 - 0.035, -0.30, Z - 0.14), (sx * 0.78 + 0.035, 0.30, Z - 0.06), 'y'))
    ps += [(TIMBER, (-0.97, -0.42, Z), (0.97, -0.36, Z + 0.10), 'x'), (TIMBER, (-0.97, 0.36, Z), (0.97, 0.42, Z + 0.10), 'x'),
           (TIMBER, (-0.97, -0.36, Z), (-0.91, 0.36, Z + 0.10), 'y'), (TIMBER, (0.91, -0.36, Z), (0.97, 0.36, Z + 0.10), 'y')]
    ps.append((ICE, (-0.91, -0.36, Z), (0.91, 0.36, Z + 0.06), 'x'))
    j = rnd(121)
    for i in range(16):   # lumps of ice
        ps.append(blobp(ICE, (-0.84 + 1.68 * j(), -0.30 + 0.60 * j(), Z + 0.065), 0.04 + 0.025 * j(), sq=0.6, seed=130 + i))
    for k in range(5):
        for r in (-1, 1):
            x, y = -0.66 + 0.26 * k, 0.15 * r + 0.02 * (k % 2)
            ps += fish_(x, y, Z + 0.07, 90 + (180 if (k + (r > 0)) % 2 else 0), 0.30, 'steel' if (k + r) % 3 else 'blue.302')
    ps += fish_(0.70, 0.0, Z + 0.075, 10, 0.44, 'steel') + fish_(-0.80, 0.18, Z + 0.075, 160, 0.26, 'red')
    ps += [(IRON, (0.40, 0.30, Z + 0.10), (0.60, 0.33, Z + 0.115), None), (TIMBER, (0.60, 0.30, Z + 0.10), (0.72, 0.33, Z + 0.125), None)]   # the knife on the rim
    ps += shift(basket(), -0.40, 0.0, 0.0) + fish_(-0.40, 0.0, 0.42, 20, 0.24) + fish_(-0.36, 0.04, 0.44, 150, 0.24, 'blue.302')
    ps += bucket(True, (0.42, -0.05, 0.0))
    return ps

def rack_meat():
    """A butcher's hook rack to stand outside a shambles, 2.2 wide and 2.3 tall: two A-frame ends joined by a
    rail at 2.05 with iron hooks along it, hung with a side of pork, two hams, a string of sausages, a brace of
    fowl by the feet and a hare; a chopping block and a gutter board under it."""
    ps = []
    yr, zr = 0.0, 2.05
    for sx in (-1, 1):
        x = sx * 1.08
        ps += [stick(TIMBER, (x, -0.42, 0.0), (x, -0.02, zr + 0.14), 0.08), stick(TIMBER, (x, 0.42, 0.0), (x, 0.02, zr + 0.14), 0.08),
               (TIMBER, (x - 0.035, -0.28, 0.60), (x + 0.035, 0.28, 0.67), 'y')]
    ps.append((TIMBER, (-1.16, -0.05, zr), (1.16, 0.05, zr + 0.10), 'x'))
    ps += hook(-0.80, yr, zr, zr - 0.14) + ham(-0.80, yr, zr - 0.14)
    ps += hook(-0.40, yr, zr, zr - 0.10) + [(MEAT, (-0.58, -0.03, zr - 1.05), (-0.22, 0.03, zr - 0.12), 'z'), (FAT, (-0.58, -0.033, zr - 1.05), (-0.50, 0.033, zr - 0.12), 'z'),
                                            (RIND, (-0.58, 0.03, zr - 1.05), (-0.22, 0.045, zr - 0.12), 'z')]   # a side of pork, cut face out
    ps += hook(0.0, yr, zr, zr - 0.12) + sausages(0.0, yr, zr - 0.12, (5, 6, 4))
    ps += hook(0.36, yr, zr, zr - 0.10)
    for dx in (-0.06, 0.06):   # a brace of fowl hung by the feet, heads down
        ps += [lathe('bone.302', [(zr - 0.58, 0.04), (zr - 0.48, 0.09), (zr - 0.26, 0.08), (zr - 0.18, 0.04)], 8, c=(0.36 + dx, 0, 0), sy=0.8, grain=0),
               stick('bone.302', (0.36 + dx, 0, zr - 0.62), (0.36 + dx * 1.4, 0, zr - 0.74), 0.03), stick('gold', (0.36 + dx, 0, zr - 0.20), (0.36, 0, zr - 0.10), 0.02)]
    ps += hook(0.76, yr, zr, zr - 0.16) + ham(0.76, yr, zr - 0.16)
    ps += [lathe(TIMBER, [(0.0, 0.22), (0.62, 0.21)], 10, c=(-0.10, 0.62, 0), grain=3), lathe(ENDG, [(0.62, 0.20), (0.64, 0.20)], 10, c=(-0.10, 0.62, 0), grain=0),
           (IRON, (-0.22, 0.61, 0.58), (-0.06, 0.63, 0.74), None), stick(TIMBER, (-0.06, 0.62, 0.71), (0.12, 0.62, 0.75), 0.05)]   # the block and cleaver
    ps.append((STAVE, (-1.0, -0.22, 0.0), (1.0, 0.22, 0.04), 'x'))   # a board under the drip
    return ps


# ================================================================ more animals
def quad(m, xb, r, z, sy=0.85, legs=(), lw=0.07, hoof=BLACK, hz=0.08):
    """A four-legged body: a turned barrel along X from xb[0] to xb[1] of radius r at height z, legs at (x, y) down to
    the ground, tapering, with hooves."""
    x0, x1 = xb
    ps = [lathe(m, [(x0, r * 0.55), (x0 + (x1 - x0) * 0.12, r), (x1 - (x1 - x0) * 0.12, r * 0.98), (x1, r * 0.6)], 10, axis='x', c=(0, 0, z), sy=sy, grain=1)]
    for lx, ly in legs:
        ps += [hull(m, [(lx + dx, ly + dy, z - r * 0.3) for dx in (-lw, lw) for dy in (-lw * 0.8, lw * 0.8)] + [(lx + dx, ly + dy, hz) for dx in (-lw * 0.5, lw * 0.5) for dy in (-lw * 0.45, lw * 0.45)]),
               hull(hoof, [(lx + dx, ly + dy, zz) for dx in (-lw * 0.55, lw * 0.55) for dy in (-lw * 0.5, lw * 0.5) for zz in (0.0, hz)])]
    return ps

def headparts(m, root, d, L, w0, w1, h0, h1):
    """A head as a tapered box from root along direction d (x, z), L long: w and h at the poll (0) and the muzzle (1).
    Returns the hull and a function P(a, y, c) for points on it."""
    ux, uz = d; n = math.hypot(ux, uz); ux, uz = ux / n, uz / n; px, pz = -uz, ux
    P = lambda a, y, c: (root[0] + ux * a + px * c, y, root[1] + uz * a + pz * c)
    pts = [P(0.0, s * w0, c) for s in (-1, 1) for c in (h0 / 2, -h0 / 2)] + [P(L, s * w1, c) for s in (-1, 1) for c in (h1 / 2, -h1 / 2)]
    return hull(m, pts), P

PALE = 'bone.302'
def deer(pose):
    """A red deer, head toward +X, 1.5 long and 1.16 at the withers (built 1.1 times that). 'stag': standing alert, head up,
    a branched pair of antlers to about 2.2, a shaggy neck. 'hind': no antlers, grazing, head down to the grass. A pale rump
    patch and a short tail on both."""
    m = CHESTNUT
    ps = quad(m, (-0.62, 0.52), 0.24, 0.92, 0.80, [(-0.44, -0.11), (-0.44, 0.11), (0.36, -0.11), (0.36, 0.11)], 0.055, BLACK, 0.06)
    ps += [hull(PALE, [(-0.64, sy * 0.13, 0.80) for sy in (-1, 1)] + [(-0.64, sy * 0.13, 1.04) for sy in (-1, 1)] + [(-0.55, sy * 0.17, 0.82) for sy in (-1, 1)] + [(-0.55, sy * 0.15, 1.06) for sy in (-1, 1)]),
           stick(m, (-0.62, 0.0, 1.04), (-0.70, 0.0, 0.96), 0.06)]
    if pose == 'stag':
        ps.append(hull(m, [(0.30, sy * 0.15, 0.80) for sy in (-1, 1)] + [(0.40, sy * 0.15, 1.12) for sy in (-1, 1)] +
                          [(0.62, sy * 0.10, 1.52) for sy in (-1, 1)] + [(0.74, sy * 0.10, 1.48) for sy in (-1, 1)] + [(0.56, 0.0, 0.74)]))   # the neck, shaggy at the throat
        head, P = headparts(m, (0.66, 1.56), (0.9, -0.45), 0.36, 0.08, 0.045, 0.16, 0.08)
        ps.append(head)
        for s in (-1, 1):
            b = P(0.02, s * 0.05, 0.07)
            pts = [b, (b[0] - 0.06, b[1] + s * 0.10, b[2] + 0.18), (b[0] - 0.16, b[1] + s * 0.20, b[2] + 0.36), (b[0] - 0.22, b[1] + s * 0.24, b[2] + 0.48)]
            ps += [stick('bone.301', a, c, 0.04) for a, c in zip(pts, pts[1:])]
            for k, (q, dx, dz) in enumerate(((pts[1], 0.14, 0.04), (pts[2], 0.10, 0.10), (pts[3], 0.06, 0.12), (pts[3], -0.10, 0.10))):   # tines
                ps.append(stick('bone.301', q, (q[0] + dx, q[1] + s * 0.03, q[2] + dz), 0.03))
            ps.append(hull(m, [P(-0.02, s * 0.06, 0.02), P(0.03, s * 0.06, 0.02), P(-0.02, s * 0.06, 0.06), (P(-0.02, 0, 0)[0] - 0.02, s * 0.20, P(0, 0, 0.10)[2])]))   # ears
    else:
        ps.append(hull(m, [(0.30, sy * 0.13, 0.80) for sy in (-1, 1)] + [(0.40, sy * 0.13, 1.06) for sy in (-1, 1)] +
                          [(0.72, sy * 0.07, 0.30) for sy in (-1, 1)] + [(0.82, sy * 0.07, 0.42) for sy in (-1, 1)]))
        head, P = headparts(m, (0.80, 0.36), (0.25, -1.0), 0.32, 0.075, 0.04, 0.15, 0.07)
        ps.append(head)
        for s in (-1, 1):
            ps.append(hull(m, [P(-0.02, s * 0.06, 0.02), P(0.03, s * 0.06, 0.02), P(-0.02, s * 0.06, 0.06), (P(-0.06, 0, 0)[0] - 0.04, s * 0.20, P(-0.06, 0, 0.12)[2] + 0.06)]))
    ps += [hull(BLACK, [P(0.36, sy * 0.03, 0.03) for sy in (-1, 1)] + [P(0.36, sy * 0.03, -0.03) for sy in (-1, 1)] + [P(0.32, sy * 0.045, 0.0) for sy in (-1, 1)])]   # the nose
    ps += [blobp(BLACK, P(0.10, s * 0.075, 0.03), 0.016, seed=150 + s) for s in (-1, 1)]
    return ps

def dog_sitting():
    """A dog sitting up on its haunches, head toward +X, 0.62 to the ears: a brown farm dog with a pale chest
    and a black saddle, ears half up, its tail round its feet."""
    m = BROWN
    ps = [lathe(m, [(0.0, 0.14), (0.06, 0.17), (0.20, 0.14)], 8, c=(-0.08, 0, 0), sy=0.80, grain=0),          # the haunches
          hull(m, [(-0.16, sy * 0.10, 0.10) for sy in (-1, 1)] + [(0.06, sy * 0.10, 0.10) for sy in (-1, 1)] + [(-0.06, sy * 0.10, 0.46) for sy in (-1, 1)] + [(0.10, sy * 0.09, 0.44) for sy in (-1, 1)]),   # the body, upright
          hull(PALE, [(0.07, sy * 0.07, 0.16) for sy in (-1, 1)] + [(0.11, sy * 0.06, 0.42) for sy in (-1, 1)] + [(0.13, 0.0, 0.30)]),   # the chest
          hull(BLACK, [(-0.12, sy * 0.105, 0.20) for sy in (-1, 1)] + [(-0.07, sy * 0.10, 0.44) for sy in (-1, 1)] + [(-0.16, 0.0, 0.32), (-0.10, 0.0, 0.47)])]   # the saddle
    for sy in (-1, 1):
        ps += [aleg(m, 0.10, sy * 0.06, 0.0, 0.30, 0.055), hull(m, [(0.08, sy * 0.06, 0.0), (0.20, sy * 0.06, 0.0), (0.08, sy * 0.06, 0.04), (0.18, sy * 0.06, 0.04),
                                                                     (0.08, sy * 0.09, 0.0), (0.20, sy * 0.09, 0.0), (0.08, sy * 0.09, 0.04), (0.18, sy * 0.09, 0.04)]),
               hull(m, [(-0.18, sy * 0.13, 0.0), (0.04, sy * 0.13, 0.0), (-0.18, sy * 0.15, 0.10), (-0.02, sy * 0.15, 0.08), (-0.18, sy * 0.09, 0.0), (0.04, sy * 0.09, 0.0)])]   # the hind feet
    ps.append(blobp(m, (0.06, 0.0, 0.52), 0.085, sq=0.9, seed=161))
    ps.append(hull(m, [(0.10, sy * 0.04, z) for sy in (-1, 1) for z in (0.48, 0.55)] + [(0.22, sy * 0.025, z) for sy in (-1, 1) for z in (0.48, 0.52)]))   # the muzzle
    ps += [blobp(BLACK, (0.225, 0.0, 0.51), 0.018, seed=162)] + [blobp(BLACK, (0.12, s * 0.045, 0.56), 0.012, seed=163 + s) for s in (-1, 1)]
    for s in (-1, 1):   # ears half up, the tips folded forward
        ps += [hull(BLACK, [(0.02, s * 0.05, 0.58), (0.07, s * 0.05, 0.58), (0.02, s * 0.07, 0.58), (0.05, s * 0.09, 0.66)]),
               hull(BLACK, [(0.05, s * 0.09, 0.66), (0.03, s * 0.08, 0.64), (0.10, s * 0.09, 0.62)])]
    ps.append(rod(m, (-0.18, 0.13), (0.10, 0.15), 0.045, (0.0, 0.05), plane='x'))   # the tail round the feet
    return ps

def donkey(packs):
    """A grey donkey, head toward +X, 1.25 long and 0.95 at the withers: a deep body on short legs, a big head
    with long ears, a pale muzzle and belly, a dark cross over the shoulders, a tufted tail. packs: a pack saddle
    with two wicker panniers of goods and a rolled blanket, a lead rope hanging. Without: grazing."""
    m = GREY
    ps = quad(m, (-0.52, 0.42), 0.25, 0.68, 0.88, [(-0.36, -0.12), (-0.36, 0.12), (0.30, -0.12), (0.30, 0.12)], 0.06, BLACK, 0.06)
    ps.append(hull(PALE, [(-0.30, sy * 0.10, 0.46) for sy in (-1, 1)] + [(0.26, sy * 0.10, 0.46) for sy in (-1, 1)] + [(-0.20, 0.0, 0.42), (0.16, 0.0, 0.42)]))
    ps.append(hull(BLACK, [(0.14, sy * 0.225, 0.62) for sy in (-1, 1)] + [(0.20, sy * 0.225, 0.62) for sy in (-1, 1)] + [(0.14, 0.0, 0.94), (0.20, 0.0, 0.94)]))   # the shoulder cross
    ps.append(hull(BLACK, [(-0.50, -0.02, 0.92), (0.40, -0.02, 0.92), (-0.50, 0.02, 0.92), (0.40, 0.02, 0.92), (-0.50, 0.0, 0.945), (0.40, 0.0, 0.945)]))   # the dorsal stripe
    ps += [stick(m, (-0.52, 0.0, 0.84), (-0.60, 0.0, 0.42), 0.05), blobp(BLACK, (-0.60, 0.0, 0.38), 0.05, sq=1.2, seed=171)]
    if packs:
        ps.append(hull(m, [(0.30, sy * 0.13, 0.62) for sy in (-1, 1)] + [(0.34, sy * 0.13, 0.86) for sy in (-1, 1)] + [(0.56, sy * 0.09, 1.10) for sy in (-1, 1)] + [(0.66, sy * 0.09, 1.04) for sy in (-1, 1)] + [(0.50, 0.0, 0.56)]))
        head, P = headparts(m, (0.62, 1.10), (0.75, -0.70), 0.40, 0.09, 0.07, 0.17, 0.12)
        ps.append(head)
        ps.append(hull(PALE, [P(0.30, sy * 0.075, c) for sy in (-1, 1) for c in (0.065, -0.065)] + [P(0.41, sy * 0.07, c) for sy in (-1, 1) for c in (0.06, -0.06)]))
        # the pack saddle: a pad, two cross trees, a pannier each side, a blanket roll on top
        ps += [hull('red.301', [(-0.30, sy * 0.27, 0.70) for sy in (-1, 1)] + [(0.20, sy * 0.27, 0.70) for sy in (-1, 1)] + [(-0.28, sy * 0.20, 0.98) for sy in (-1, 1)] + [(0.18, sy * 0.20, 0.98) for sy in (-1, 1)])]
        for x in (-0.18, 0.08):
            ps += [stick(TIMBER, (x, -0.22, 0.90), (x, 0.0, 1.08), 0.05), stick(TIMBER, (x, 0.22, 0.90), (x, 0.0, 1.08), 0.05)]
        for sy in (-1, 1):
            ps.append(lathe(WICKER, [(0.0, 0.17), (0.32, 0.19)], 8, c=(-0.05, sy * 0.40, 0.56), sx=1.35, sy=0.75, grain=3))
            ps.append(lathe(FILL['apples'] if sy < 0 else FILL['cabbages'], [(0.31, 0.17), (0.35, 0.12)], 8, c=(-0.05, sy * 0.40, 0.56), sx=1.35, sy=0.70, grain=0))
            ps.append(stick('wood', (-0.05, sy * 0.30, 0.88), (-0.05, sy * 0.22, 0.98), 0.03))
        ps.append(lathe('blue.302', [(-0.28, 0.08), (0.18, 0.08)], 8, axis='x', c=(0, 0, 1.08), grain=1))
        ps += [stick('wood', P(0.34, 0.0, -0.06), (0.95, 0.06, 0.70), 0.025), stick('wood', (0.95, 0.06, 0.70), (1.0, 0.10, 0.02), 0.025)]   # the lead rope
    else:
        ps.append(hull(m, [(0.30, sy * 0.13, 0.62) for sy in (-1, 1)] + [(0.34, sy * 0.13, 0.86) for sy in (-1, 1)] + [(0.66, sy * 0.08, 0.28) for sy in (-1, 1)] + [(0.76, sy * 0.08, 0.40) for sy in (-1, 1)]))
        head, P = headparts(m, (0.74, 0.38), (0.30, -1.0), 0.38, 0.09, 0.07, 0.17, 0.12)
        ps.append(head)
        ps.append(hull(PALE, [P(0.28, sy * 0.075, c) for sy in (-1, 1) for c in (0.065, -0.065)] + [P(0.39, sy * 0.07, c) for sy in (-1, 1) for c in (0.06, -0.06)]))
    for s in (-1, 1):   # the long ears
        b = P(0.0, s * 0.06, 0.06)
        ps.append(hull(m, [b, (b[0] + 0.04, b[1], b[2]), (b[0], b[1] + s * 0.02, b[2] + 0.02), (b[0] - 0.12, b[1] + s * 0.10, b[2] + 0.26), (b[0] - 0.09, b[1] + s * 0.11, b[2] + 0.27)]))
        ps.append(blobp(BLACK, P(0.12, s * 0.09, 0.03), 0.015, seed=175 + s))
    return ps

def life_build(B):
    B('torch_standing_a', torch_standing('pole')); B('torch_standing_b', torch_standing('cresset')); B('torch_standing_c', torch_standing('out'))
    B('campfire_spit_a', campfire_spit('boar')); B('campfire_spit_b', campfire_spit('fowl'))
    B('brazier_b', brazier_pedestal())
    B('goats_a', goats()); B('ducks_a', ducks()); B('ducks_b', ducks_bank())
    B('milestone_a', milestone('post')); B('milestone_b', milestone('slab'))
    B('horse_cart_a', horse_cart('sacks')); B('horse_cart_b', horse_cart('hay'))
    B('gibbet_a', gibbet()); B('cross_roadside_a', cross_roadside('stone')); B('cross_roadside_b', cross_roadside('timber'))
    B('tollgate_bar_a', tollgate_bar(False)); B('tollgate_bar_b', tollgate_bar(True)); B('tollgate_booth_a', tollgate_booth())
    B('scale_steelyard_a', scale_steelyard()); B('scale_balance_a', scale_balance()); B('table_fish_a', table_fish()); B('rack_meat_a', rack_meat())
    # deer and donkey a tenth over their first size and the small beasts a quarter, so they read at the camera;
    # the deer stays under horse_a's withers
    B('deer_a', xform(deer('stag'), k=1.1)); B('deer_b', xform(deer('hind'), k=1.1)); B('dog_sitting_a', xform(dog_sitting(), k=1.25))
    B('donkey_a', xform(donkey(True), k=1.1)); B('donkey_b', xform(donkey(False), k=1.1))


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
                 'note': 'Three goats loose, 2.4 x 1.6: a white billy with horns and a beard (1.15 to its horn tips), a brown nanny grazing, a black and white kid. On a verge, a common, a farm yard or a hill. Any turn.'})
    add([('ducks_a', 'ducks afloat'), ('ducks_b', 'ducks on the bank')], 'animal', ['water'], ['water'],
        ducks_a={'place': ['pond_mid', 'pond_edge', 'river_slow', 'mill_pond'],
                 'note': 'Four ducks afloat (two green-headed drakes, two brown ducks), each 0.45 long, over about 1.6 x 1.4. Built for water at -0.30; at height 0 on inland water they ride up to its surface. '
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
    add([('gibbet_a', 'empty cage')], 'gibbet', ['street', 'road_edge'], ['road'],
        gibbet_a={'place': ['crossroads', 'roadside', 'town_approach', 'hill_top'],
                  'note': 'A gibbet 4.0 tall: a grey weathered post on a heap of stones, braced at its foot, its arm out 1.3 toward +X with an empty iron cage hung on a chain, '
                          'the door hanging open, bones on its floor, a crow on the arm. At a crossroads or on a rise by the road into town, 2 or more off the road; turn the arm over the verge, not the road.'})
    add([('cross_roadside_a', 'stone'), ('cross_roadside_b', 'timber')], 'cross_roadside', ['street', 'road_edge'], ['road'],
        cross_roadside_a={'front': True, 'place': ['crossroads', 'roadside', 'green', 'churchyard_gate'],
                          'note': 'A dressed stone cross 2.8 tall on three square steps 1.5 across, lichened, flowers left on the top step (the front, -Z in glTF). '
                                  'In the corner of a crossroads or on a village green, its front to the road.'},
        cross_roadside_b={'front': True, 'place': ['crossroads', 'roadside', 'field_edge', 'path_edge'],
                          'note': 'A timber wayside cross 2.9 tall under a small gabled board roof, on a heap of stones, a painted board on its shaft (-Z in glTF) and a wreath on its arm. '
                                  'Humbler than cross_roadside_a: a field corner, a hill path, a lane end.'})
    add([('tollgate_bar_a', 'closed'), ('tollgate_bar_b', 'raised'), ('tollgate_booth_a', 'booth')], 'tollgate', ['street', 'road_edge'], ['road'],
        tollgate_bar_a={'place': ['road', 'bridge_end', 'town_approach'], 'origin': 'the foot of the pivot post; the bar reaches 4.2 along +X to the rest post',
                        'set': ['tollgate_bar_a | tollgate_bar_b with tollgate_booth_a beside the pivot post, its hatch to the road'],
                        'note': 'A toll bar across a road up to 3.8 wide: a squared pivot post at the road\'s edge, a pole banded red and white to a forked rest post on the far edge, '
                                'its short end weighted with a box of stones. Set the pivot post 0.2 off one road edge and turn the bar across the road.'},
        tollgate_bar_b={'origin': 'as tollgate_bar_a', 'note': 'The same toll bar swung up to 70 degrees, the road open; the rest post stands empty.'},
        tollgate_booth_a={'front': True, 'place': ['road', 'bridge_end', 'town_approach'],
                          'lights': [{'at': g(-0.80, 0.70 + 0.36, 1.78), 'color': '#ffc070', 'intensity': 6, 'distance': 5}],
                          'note': 'The toll keeper\'s booth, 1.6 x 1.4 and 2.9 tall: a boarded timber box, open over a counter at 1.05 on its road side (-Z in glTF) under a propped red shutter, '
                                  'a red door at +X, a gabled roof, a lantern by the hatch and the toll board. Set it beside tollgate_bar_*\'s pivot post, its hatch to the road.'})
    MK = ['market_square', 'market_street', 'quay', 'shambles']
    add([('scale_steelyard_a', 'steelyard'), ('scale_balance_a', 'balance')], 'scale', ['street', 'yard'], ['market'],
        scale_steelyard_a={'place': MK + ['mill', 'granary', 'weighhouse'], 'note': 'A steelyard hung in a pole tripod 1.9 across and 2.4 tall, a sack on its hook and two more at its feet; '
                                                                                  'the beam runs along X, so turn it to show. For a weighhouse, a mill door, a granary or a market\'s corner.'},
        scale_balance_a={'front': True, 'place': MK + ['weighhouse', 'spice_stall'], 'top': 0.775,
                         'note': 'A merchant\'s brass balance on a small table 1.2 x 0.6 (top 0.78), spice heaped in one pan, a box of weights, an open sack and a basket at its feet. The buyer\'s side is -Z in glTF.'})
    add([('table_fish_a', 'fish on ice')], 'table_fish', ['street', 'wall_base'], ['market', 'quay'],
        table_fish_a={'front': True, 'place': ['market_square', 'market_street', 'quay', 'fish_market'],
                      'note': 'A fishwife\'s trestle table 1.9 x 0.8 at 0.85 with a rimmed bed of crushed ice, fish laid head to tail on it, a big one across the end and a knife on the rim; '
                              'a basket of fish and a bucket of water under it. Front -Z in glTF. On a quay or in a fish market, two or three end to end.'})
    add([('rack_meat_a', 'hung')], 'rack_meat', ['street', 'wall_base', 'yard'], ['market'],
        rack_meat_a={'place': ['shambles', 'market_street', 'butcher_yard', 'inn_yard'],
                     'note': 'A butcher\'s hook rack 2.3 wide and 2.2 tall: two A-frame ends and a rail along X hung with two hams, a side of pork, sausages and a brace of fowl; '
                             'a chopping block with a cleaver in front (-Z in glTF) and a drip board under. Outside a butcher\'s shop or in a shambles.'})
    add([('deer_a', 'stag'), ('deer_b', 'hind grazing')], 'animal', ['yard', 'street'], ['wild'],
        deer_a={'place': ['forest_edge', 'clearing', 'hill_slope', 'meadow'],
                'note': 'A red deer stag standing alert, 1.65 long, 1.28 at the withers and 2.4 to the antler tips, head toward +X. At a wood\'s edge looking out, by itself or with deer_b behind it.'},
        deer_b={'place': ['forest_edge', 'clearing', 'meadow'], 'note': 'A red deer hind, no antlers, grazing with her head down. Two or three near the trees, turned different ways.'})
    add([('dog_sitting_a', 'dog sitting')], 'animal', ['yard', 'street', 'beside_door'], ['yard'],
        dog_sitting_a={'place': ['doorstep', 'farm_yard', 'inn_yard', 'cart_side', 'gate'],
                       'note': 'A brown farm dog sitting up, 0.8 to the ears, a pale chest and a black saddle, head toward +X: by a door, a cart or a gate, looking out. With dog_lying_a.'})
    add([('donkey_a', 'with panniers'), ('donkey_b', 'grazing')], 'animal', ['yard', 'street'], ['yard', 'market', 'road'],
        donkey_a={'place': ['road', 'market_street', 'inn_yard', 'farm_yard', 'mill'],
                  'note': 'A grey donkey under a pack saddle, 1.4 long and 1.05 at the withers, head toward +X: wicker panniers of apples and cabbages, a blue blanket roll, a lead rope to the ground. '
                          'On a road or by a market stall or an inn door.'},
        donkey_b={'place': ['verge', 'paddock', 'farm_yard', 'common'], 'note': 'The donkey bare, grazing on a verge or in a paddock.'})
    K = DUCK_K
    M['ducks_a']['loop'] = [dict(kind='bob', pivot=list(g(x * K, y * K, -0.30)), amp=1, freq=round(0.1 + 0.025 * i, 3),
                                 box=[round(K * (x - 0.26), 3), -0.40, round(K * (-y - 0.26), 3), round(K * (x + 0.26), 3), 0.1, round(K * (-y + 0.26), 3)])
                            for i, (x, y, r, k) in enumerate(DUCKS)]
    M['ducks_b']['loop'] = [dict(kind='peck', pivot=[round(x * K, 3), 0.04, round(-y * K, 3)], axis=[round(-math.sin(math.radians(-r)), 3), 0, round(-math.cos(math.radians(-r)), 3)], amp=20, freq=round(0.3 + 0.05 * i, 3),
                                 box=[round(K * (x - 0.22), 3), -0.01, round(K * (-y - 0.22), 3), round(K * (x + 0.22), 3), 0.5, round(K * (-y + 0.22), 3)]) for i, (x, y, r, k) in enumerate(DUCKS_BANK)]
    def goat_tail(x, y, r, k):   # the tail's root in Blender, from goat()'s (-0.28, 0, 0.64), turned and scaled with the goat
        ca, sa = math.cos(math.radians(r)), math.sin(math.radians(r))
        tx, ty, tz = x + k * (-0.30 * ca), y + k * (-0.30 * sa), k * (0.66 - GOAT_DROP)
        return dict(kind='flick', pivot=g(tx, ty, tz), axis=[round(ca, 3), 0, round(-sa, 3)], amp=20, freq=0.3,
                    box=[round(tx - 0.10, 3), round(tz - 0.04, 3), round(-ty - 0.10, 3), round(tx + 0.10, 3), round(tz + 0.14, 3), round(-ty + 0.10, 3)])
    M['goats_a']['loop'] = [goat_tail(*GOATS[0]), goat_tail(*GOATS[2])]
