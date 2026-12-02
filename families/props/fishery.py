# The Strand's fishery quay: the salting yard's trough and the eel-men's basket. Executed by
# families/props/build.py into its own namespace (it uses that file's parts, materials and helpers: barrel, basket,
# stick, blobp, rnd, split-fish ramps), kept apart so other work on build.py doesn't collide with it.
# Blender frame: front +Y (-Z in glTF).

SALT = 'bone.302'       # coarse salt: the fur_white drawing's grain, as table_fish_a's crushed ice
EEL, EEL_BELLY = 'ink.301', 'gold'   # an eel's near-black back (the props' black fur drawing), its dull yellow belly (flat)

def flat_fish(x, y, z, rot, L=0.42, seed=1):
    """A fish split and opened flat, flesh up, for the salt: a broad cream fan on a slightly bigger dark skin, widest
    near the head end and narrowing to the tail, the tail fin spread past it."""
    j = rnd(seed)
    w = 0.10 + 0.02 * j()
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    T = lambda u, v, h: (x + u * ca - v * sa, y + u * sa + v * ca, z + h)
    prof = [(-L / 2, 0.025), (-L / 4, w * 0.6), (L / 8, w), (L / 2 - 0.04, w * 0.85), (L / 2, w * 0.45)]
    skin = hull(SKIN, [T(u, s * (hw + 0.022), h) for u, hw in prof for s in (-1, 1) for h in (0.0, 0.02)], 0)
    flesh = hull(FLESH, [T(u, s * hw, h) for u, hw in prof for s in (-1, 1) for h in (0.02, 0.032)], 0)
    tail = hull(SKIN, [T(-L / 2 + 0.02, 0, 0.0), T(-L / 2 + 0.02, 0, 0.02), T(-L / 2 - 0.09, -0.06, 0.0), T(-L / 2 - 0.09, 0.06, 0.0),
                       T(-L / 2 - 0.09, -0.06, 0.015), T(-L / 2 - 0.09, 0.06, 0.015)], 0)
    return [skin, flesh, tail]

def salt_heap(x, y, z, rx, ry, h, seed):
    """A low drift of coarse salt: a ragged oval drawn in to a rounded crown."""
    j = rnd(seed)
    pts = []
    for k in range(8):
        a = 2 * math.pi * (k + 0.3 * j()) / 8
        pts += [(x + rx * (0.9 + 0.2 * j()) * math.cos(a), y + ry * (0.9 + 0.2 * j()) * math.sin(a), z),
                (x + rx * 0.55 * math.cos(a + 0.3), y + ry * 0.55 * math.sin(a + 0.3), z + h * (0.7 + 0.2 * j()))]
    pts.append((x, y, z + h))
    return hull(SALT, pts, 0)

def salting_trough():
    """The salting yard's trough (request salting_trough_a): a long plank trough 1.70 x 0.62 on two splayed trestles,
    its rim at 0.86, packed with split fish laid flesh-up in rows under drifts of coarse salt; a squat salt tub with a
    wooden scoop stuck in it at the -X end, front corner; two barrels of salted herring with their lids off at the +X
    end, packed in rings heads-out, the lid of one leant against it. Long axis X, front +Y (-Z in glTF)."""
    X0, X1, Y = -1.18, 0.52, 0.31        # the trough's ends along X and its half-width
    ZF, ZR = 0.66, 0.86                  # its floor's top and its rim
    T = 0.05                             # the planks
    ps = []
    # the box: a floor, two long sides and two ends, a heavier rim cap along the long sides, end battens
    ps += [(STAVE, (X0, -Y, ZF - 0.06), (X1, Y, ZF), 'x'),
           (STAVE, (X0, -Y, ZF - 0.06), (X1, -Y + T, ZR - 0.03), 'x'), (STAVE, (X0, Y - T, ZF - 0.06), (X1, Y, ZR - 0.03), 'x'),
           (STAVE, (X0, -Y + T, ZF - 0.06), (X0 + T, Y - T, ZR - 0.03), 'y'), (STAVE, (X1 - T, -Y + T, ZF - 0.06), (X1, Y - T, ZR - 0.03), 'y'),
           (TIMBER, (X0 - 0.03, -Y - 0.03, ZR - 0.05), (X1 + 0.03, -Y + T + 0.01, ZR), 'x'), (TIMBER, (X0 - 0.03, Y - T - 0.01, ZR - 0.05), (X1 + 0.03, Y + 0.03, ZR), 'x'),
           (TIMBER, (X0 - 0.03, -Y + T, ZR - 0.05), (X0 + T + 0.01, Y - T, ZR), 'y'), (TIMBER, (X1 - T - 0.01, -Y + T, ZR - 0.05), (X1 + 0.03, Y - T, ZR), 'y')]
    for x in (X0 + 0.04, X1 - 0.10):                                      # battens up the long sides near the ends
        for sy in (-1, 1):
            y0, y1 = sorted((sy * Y, sy * (Y + 0.03)))
            ps.append((TIMBER, (x, y0, ZF - 0.08), (x + 0.06, y1, ZR - 0.05), 'z'))
    # two trestles: splayed legs under a cross bearer, a stretcher low between them along X
    for x in (X0 + 0.28, X1 - 0.28):
        ps.append((TIMBER, (x - 0.05, -Y - 0.06, ZF - 0.16), (x + 0.05, Y + 0.06, ZF - 0.06), 'y'))
        for sy in (-1, 1):
            ps.append(stick(TIMBER, (x, sy * (Y + 0.08), 0.0), (x, sy * (Y - 0.06), ZF - 0.16), 0.08))
    ps.append(stick(TIMBER, (X0 + 0.28, 0.0, 0.22), (X1 - 0.28, 0.0, 0.22), 0.07))
    for sy in (-1, 1):
        ps.append((TIMBER, (X0 + 0.24, sy * 0.32 - 0.035, 0.20), (X0 + 0.32, sy * 0.32 + 0.035, 0.26), None))
        ps.append((TIMBER, (X1 - 0.32, sy * 0.32 - 0.035, 0.20), (X1 - 0.24, sy * 0.32 + 0.035, 0.26), None))
    # the pack: a bed of salt, split fish in three rows across, salt drifted over most of them, the -X end freshly laid
    zp = ZR - 0.10
    ps.append((SKIN, (X0 + T, -Y + T, ZF), (X1 - T, Y - T, zp), 'x'))                      # the layers under, all dark skin
    j = rnd(2120)
    x, k = X0 + 0.16, 0                                                    # laid across the trough, overlapping like shingles
    while x < X1 - 0.12:
        rot = (90 if k % 2 else -90) + 12 * (j() - 0.5)
        ps += flat_fish(x, 0.02 * (j() - 0.5), zp + 0.006 * (k % 2), rot, 0.40 + 0.04 * j(), 2130 + k)
        x += 0.23 + 0.03 * j(); k += 1
    for x, y, rx, ry, h in ((0.30, -0.08, 0.20, 0.16, 0.06), (0.05, 0.14, 0.16, 0.10, 0.05), (-0.42, -0.04, 0.12, 0.12, 0.04),
                            (0.40, 0.18, 0.08, 0.07, 0.035), (-0.16, -0.20, 0.10, 0.07, 0.03), (-0.78, 0.16, 0.09, 0.07, 0.03)):
        ps.append(salt_heap(x, y, zp + 0.02, rx, ry, h, int(4000 + 100 * x)))
    # the salt tub: a squat staved tub at the -X end's front corner, heaped with salt, a wooden scoop stuck in it
    tx, ty = X0 + 0.10, Y + 0.34
    ps += [lathe(STAVE, [(0.0, 0.22), (0.30, 0.25)], 10, c=(tx, ty, 0)), lathe(STAVE, [(0.30, 0.25), (0.34, 0.25)], 10, c=(tx, ty, 0), grain=0)]
    for z0 in (0.05, 0.22):
        ps.append(lathe(IRON, [(z0, barrel_r([(0.0, 0.22), (0.34, 0.255)], z0 + 0.04) + 0.015), (z0 + 0.05, barrel_r([(0.0, 0.22), (0.34, 0.255)], z0 + 0.05) + 0.015)], 10, c=(tx, ty, 0), grain=0))
    ps.append(lathe(SALT, [(0.33, 0.23), (0.38, 0.19), (0.43, 0.07)], 8, c=(tx, ty, 0), grain=0))
    ps.append(hull(TIMBER, [(tx + 0.02 + dx, ty - 0.04 + dy, 0.36) for dx in (-0.07, 0.07) for dy in (-0.06, 0.06)] + [(tx + 0.03 + dx, ty - 0.03 + dy, 0.33) for dx in (-0.05, 0.05) for dy in (-0.04, 0.04)]))   # the scoop's bowl, half buried
    ps.append(stick(TIMBER, (tx + 0.05, ty - 0.02, 0.38), (tx + 0.20, ty + 0.10, 0.64), 0.05))                                              # its handle, up out of the salt
    # two barrels of salted herring at the +X end, lids off: rings of fish heads-out under a dusting of salt
    for bx, by, k, seed in ((X1 + 0.36, -0.12, 1.0, 1), (X1 + 0.30, 0.42, 0.82, 2)):
        pr = [(h * k, r * k) for h, r in BARREL]
        ps += shift(barrel(k, 'open'), bx, by, 0.0)
        zt = pr[-1][0] - 0.07 * k
        ps.append(lathe(SALT, [(zt - 0.04, barrel_r(pr, zt) - 0.05 * k), (zt, barrel_r(pr, zt) - 0.05 * k)], 10, c=(bx, by, 0), grain=0))
        n = 7 if k == 1.0 else 6
        for i in range(n):
            a = 360.0 * i / n + 20 * seed
            r0 = 0.12 * k
            ps += fish_(bx + r0 * math.cos(math.radians(a)), by + r0 * math.sin(math.radians(a)), zt - 0.01, a, 0.20 * k, 'steel.301')
        ps.append(salt_heap(bx, by, zt + 0.02, 0.07 * k, 0.07 * k, 0.03, 5000 + seed))
    # the bigger barrel's lid leant against its front, standing on the ground
    lx, ly = X1 + 0.36, -0.12 - 0.40
    ps.append(hull(TIMBER, [(lx + 0.24 * math.cos(ang(i, 10)), ly + 0.06 * (0.24 * math.sin(ang(i, 10)) + 0.24) / 0.48 + dy, 0.24 + 0.24 * math.sin(ang(i, 10))) for i in range(10) for dy in (0.0, 0.035)], 2))
    return ps

# ---------------------------------------------------------------- the eel basket
def eel_path(pts, w=0.065, seed=1, belly=True):
    """An eel along a run of 3D points: a stick per stretch, thick at the head end (pts[0]) and thinning to the tail,
    a short pale belly strip under the front half. Each joint overlaps, so the body reads as one curve."""
    ps = []
    n = len(pts) - 1
    for i in range(n):
        ww = w * (1.0 - 0.35 * i / max(1, n - 1))
        ps.append(stick(EEL, pts[i], pts[i + 1], ww, ww * 0.9))
    hx, hy, hz = pts[0]; nx, ny, nz = pts[1]
    L = math.dist(pts[0], pts[1]) or 1
    ux, uy, uz = (hx - nx) / L, (hy - ny) / L, (hz - nz) / L
    ps.append(stick(EEL, (hx, hy, hz), (hx + ux * 0.05, hy + uy * 0.05, hz + uz * 0.05 - 0.005), w * 0.8, w * 0.7))   # the snout, blunt
    if belly:   # down the front two thirds, a little proud of the back's side, so each coil shows as a light line
        for i in range(max(1, (2 * n) // 3)):
            (ax, ay, az), (bx, by, bz) = pts[i], pts[i + 1]
            ww = w * (1.0 - 0.35 * i / max(1, n - 1))
            ps.append(stick(EEL_BELLY, (ax, ay, az - ww * 0.30), (bx, by, bz - ww * 0.30), ww * 1.08, ww * 0.45))
    return ps

EB = dict(c=(0.0, 0.0), r0=0.20, r1=0.27, h=0.42)   # the eel basket: its centre, foot and mouth radii, rim height

def eel_basket():
    """A wicker basket of live eels (request fish_basket_eels_a): a deep round basket 0.54 across and 0.42 to its rim,
    a thick rim band and two rope handles, a tangle of eels heaped in its mouth; two have slid out over the rim,
    one hanging down the front (+Y) and one over the -X side curling on the ground, the hanging one flicking.
    Beside it on the +X side a leister, the eel-man's spear, leant against the rim: an ash shaft 2.0 long with a
    flat iron head of five barbed tines at the top."""
    cx, cy = EB['c']
    r0, r1, H = EB['r0'], EB['r1'], EB['h']
    pr = [(0.0, r0), (H - 0.05, r1)]
    ps = ring(WICKER, pr, 0.045, 10) + [lathe(WICKER, [(0.0, r0 - 0.01), (0.05, r0 + 0.005)], 10)]
    ps += ring(TIMBER, [(H - 0.07, r1 + 0.02), (H + 0.01, r1 + 0.02)], 0.075, 10, grain=0)            # the rim band
    ps += ring(TIMBER, [(0.0, r0 + 0.015), (0.05, r0 + 0.02)], 0.05, 10, grain=0)                      # the foot hoop
    # the heap: a dark bed under coils lying every way, crowning a little over the rim
    zf = H - 0.06
    ps.append(lathe(EEL, [(zf - 0.04, r1 - 0.04), (zf + 0.02, r1 - 0.05), (zf + 0.06, 0.14)], 10, grain=0))
    coils = [
        [(-0.16, -0.08, zf + 0.06), (-0.05, -0.15, zf + 0.09), (0.08, -0.12, zf + 0.08), (0.15, -0.02, zf + 0.07), (0.10, 0.08, zf + 0.06)],
        [(0.14, 0.12, zf + 0.10), (0.02, 0.15, zf + 0.12), (-0.10, 0.10, zf + 0.11), (-0.14, -0.02, zf + 0.10), (-0.08, -0.06, zf + 0.12)],
        [(-0.03, 0.03, zf + 0.15), (0.07, 0.05, zf + 0.14), (0.10, -0.05, zf + 0.13), (0.02, -0.08, zf + 0.12)],
    ]
    for i, c in enumerate(coils):
        ps += eel_path(c, 0.062 - 0.004 * i, 2210 + i)
    # over the front rim and down the side, its tail end curled up off the wicker: this one flicks (EEL_FLICK)
    ps += eel_path([(-0.02, 0.06, zf + 0.10), (0.02, 0.18, H + 0.06), (0.05, r1 + 0.07, H + 0.03), (0.07, r1 + 0.11, H - 0.10),
                    (0.04, r1 + 0.12, H - 0.22), (0.10, r1 + 0.15, H - 0.30)], 0.066, 2220)
    # over the -X rim and down, its front on the ground curling away
    ps += eel_path([(-0.40, 0.22, 0.04), (-0.42, 0.06, 0.035), (-0.36, -0.06, 0.04), (-r1 - 0.08, -0.04, 0.14), (-r1 - 0.05, -0.02, H - 0.02),
                    (-r1 + 0.02, 0.0, H + 0.05), (-0.10, 0.02, zf + 0.10)], 0.064, 2230)
    # the leister: shaft foot on the ground +X, resting on the rim, the head up over the basket
    fx, fy = 0.44, -0.10
    rx, ry, rz = r1 + 0.05, -0.06, H + 0.02
    top = 1.95
    dx, dy, dz = rx - fx, ry - fy, rz
    k = top / dz
    tx, ty = fx + dx * k, fy + dy * k
    ps.append(stick(TIMBER, (fx, fy, 0.0), (tx, ty, top), 0.055))
    L = math.sqrt(dx * dx + dy * dy + dz * dz); ux, uy, uz = dx / L, dy / L, dz / L
    # the head: a socket, a crossbar across the shaft (along Y, so it shows broadside from the front and back), five tines
    hz = top
    ps.append(stick(IRON, (tx - ux * 0.12, ty - uy * 0.12, hz - uz * 0.12), (tx + ux * 0.02, ty + uy * 0.02, hz + uz * 0.02), 0.065))
    bx, by, bz = tx + ux * 0.02, ty + uy * 0.02, hz + uz * 0.02
    ps.append(stick(IRON, (bx, by - 0.15, bz), (bx, by + 0.15, bz), 0.05))
    for i, oy in enumerate((-0.13, -0.065, 0.0, 0.065, 0.13)):
        L_ = 0.26 if i == 2 else 0.22
        t0 = (bx, by + oy, bz)
        t1 = (bx + ux * L_, by + oy * 1.05 + uy * L_, bz + uz * L_)
        ps.append(stick(IRON, t0, t1, 0.04))
        if i in (0, 4):   # the outer tines' barbs, turned in
            ps.append(stick(IRON, (t1[0] - ux * 0.07, t1[1] - ux * 0.0, t1[2] - uz * 0.07), (t1[0] - ux * 0.11, t1[1] - math.copysign(0.035, oy), t1[2] - uz * 0.11), 0.035))
    return ps

def fishery_build(B):
    B('salting_trough_a', salting_trough())
    B('fish_basket_eels_a', eel_basket())

def fishery_meta(M, add):
    FQ = ['fishery', 'quay', 'strand', 'harbour']
    add([('salting_trough_a', 'salting')], 'salting_trough', ['yard', 'quay', 'wall_base'], ['quay'],
        salting_trough_a={'place': FQ + ['salting_yard'], 'trade': 'fisher', 'front': True,
                          'origin': 'bottom centre; the trough runs along X, its front -Z (glTF)',
                          'note': 'The salting yard\'s trough: a plank trough 1.70 long on two splayed trestles, its rim at 0.86, packed with split fish '
                                  'flesh-up under drifts of coarse salt; a salt tub with a wooden scoop at its -X end\'s front corner, and at its +X end two '
                                  'barrels of salted herring with their lids off (one lid leant on the bigger). About 2.4 x 1.2 in all. '
                                  'At a fishery\'s quay end, its back to a wall or to the smokehouse (smokehouse_a), near drying_rack_a and table_fish_a.'})
    add([('fish_basket_eels_a', 'eels')], 'fish_basket', ['yard', 'quay', 'wall_base'], ['quay'],
        fish_basket_eels_a={'place': FQ + ['race_cut', 'mud_flat', 'shore'], 'trade': 'fisher',
                            'origin': 'the centre of the basket\'s foot, at the ground',
                            'note': 'A deep wicker basket of live eels, 0.54 across and 0.42 to the rim, heaped over it with dark coils; one eel hangs down '
                                    'its front (-Z in glTF) and flicks, another has slid over the -X rim to the ground. A leister (a five-tined eel spear) '
                                    'stands on the +X side leant against the rim, its head up over the basket to about 2.1. At the Race-cut\'s edge or by a '
                                    'quay\'s steps, with creels_a and a bucket.'})
    # the eel hanging down the front flicks its tail end about the rim (glTF: Blender (x, y, z) -> (x, z, -y))
    r1, H = EB['r1'], EB['h']
    M['fish_basket_eels_a']['loop'] = dict(kind='flick', pivot=g(0.06, r1 + 0.09, H - 0.04), axis=[1, 0, 0], amp=18, freq=0.35,
                                           box=[-0.08, -0.05, -(r1 + 0.25), 0.20, H - 0.04, -(r1 + 0.055)])
