# More crops for the farm plots (barley, turnips, pumpkins, hops, flax) and a threshing floor. Executed by
# families/ground/build.py into its own namespace (it uses that file's ridges, blobs and tufts), kept apart so
# other work on build.py doesn't collide with it.
#
# Every crop is a piece on a furrow tile (field_furrow_*), same origin and turn, in three stages like the
# cabbages and wheat. Nothing repeats along a row: each plant is placed by a seeded draw (its own size, a
# step off the 0.5 pitch, now and then a gap or a lean), and each stage and crop has its own seed.
MATS['blue.201'] = None      # flax flowers: flat
MATS['autumn.202'] = None    # pumpkins: flat (autumn.201 is the beds' leaves)
MATS['dirt.209'] = None      # stubble and ripe flax stalks: a dull tan, flat

def crop_rnd(crop, stage): return random.Random(sum(map(ord, crop)) * 31 + stage)

def spots(R, pitch, jit=0.08, gap=0.10, x0=-H, x1=H):
    """Plant positions along a ridge: a pitch with a jitter, a gap now and then, never two gaps running."""
    out, x, last_gap = [], x0 + pitch * (0.3 + 0.5 * R.random()), False
    while x < x1 - 0.06:
        if not last_gap and R.random() < gap: last_gap = True
        else: out.append(x + (R.random() - 0.5) * 2 * jit); last_gap = False
        x += pitch * (0.85 + 0.3 * R.random())
    return out

def crop_blob(mat, x, y, w, d, z0, z1): return ('pxy', mat, hexa(x, y, w, d), z0, z1)

def clump(mat, x0, x1, y0, y1, z0, z1):
    """A length of standing crop with its corners cut, so a row reads as clumps rather than boxes."""
    c = min(0.06, (x1 - x0) / 3, (y1 - y0) / 3)
    return ('pxy', mat, [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)], z0, z1)

# ---------------------------------------------------------------- barley
def barley(stage):
    R = crop_rnd('barley', stage); z = RIDGE_TOP - 0.02; out = []
    for r, y in enumerate(RIDGES):
        if stage == 1:            # thin green shoots, sparser and finer than wheat's
            for x in spots(R, 0.20, 0.06, 0.12):
                out.append(crop_blob('grass', x, y + (R.random() - 0.5) * 0.10, 0.14 + 0.08 * R.random(), 0.10, z, z + 0.07 + 0.06 * R.random()))
        elif stage == 2:          # standing, green going pale, heads bowing: lengths of stand with the odd gap, the top rising and dipping
            top0 = 0.44 + 0.06 * R.random(); x = -H
            while x < H - 0.05:
                L = 0.25 + 0.45 * R.random(); xb = min(H, x + L)
                t = top0 + 0.12 * (R.random() - 0.5); w = 0.13 + 0.05 * R.random(); oy = (R.random() - 0.5) * 0.06
                out.append(clump('grass', x, xb, y + oy - w, y + oy + w, z, t))
                hx = x + 0.04
                while hx < xb - 0.04:      # heads: small, bowed to one side, in two tones
                    out.append(crop_blob('gold' if R.random() < 0.6 else 'grass', hx, y + oy + (R.random() - 0.3) * 0.2, 0.10 + 0.06 * R.random(), 0.12, t - 0.05, t + 0.01 + 0.03 * R.random()))
                    hx += 0.09 + 0.10 * R.random()
                x = xb + (0.10 + 0.15 * R.random() if R.random() < 0.25 else 0.0)
        else:                     # cut: patchy stubble on the ridges, the sheaves set up in stooks
            x = -H + 0.2 * R.random()
            while x < H - 0.1:
                L = 0.3 + 0.5 * R.random(); xb = min(H, x + L)
                out.append(crop_blob('dirt.209', (x + xb) / 2, y + (R.random() - 0.5) * 0.06, xb - x, 0.20 + 0.06 * R.random(), z - 0.01, z + 0.04 + 0.02 * R.random()))
                x = xb + 0.05 + 0.20 * R.random()
    if stage == 3:
        # stooks in loose lines across the rows, not on a grid: each 4-6 sheaves leant together, heads up
        for cx, cy in ((-0.78, -0.62), (0.12, -0.86), (0.86, -0.40), (-0.30, 0.18), (0.62, 0.52), (-0.92, 0.80), (0.10, 0.96)):
            cx += (R.random() - 0.5) * 0.14; cy += (R.random() - 0.5) * 0.12
            n = 5 + int(R.random() * 3); h = 0.56 + 0.14 * R.random(); rot = R.random() * math.pi
            for i in range(n):
                a = rot + 2 * math.pi * i / n; lean = 0.12 + 0.04 * R.random()
                bx, by = cx + 0.21 * math.cos(a), cy + 0.21 * math.sin(a)
                tx, ty = cx + (0.21 - lean) * math.cos(a), cy + (0.21 - lean) * math.sin(a)
                out.append(hull('gold.201', [(bx + dx, by + dy, z) for dx in (-0.08, 0.08) for dy in (-0.08, 0.08)]
                                + [(tx + dx, ty + dy, h * 0.78) for dx in (-0.09, 0.09) for dy in (-0.09, 0.09)], 3))
                out.append(hull('gold', [(tx + dx, ty + dy, h * 0.74) for dx in (-0.08, 0.08) for dy in (-0.08, 0.08)] + [(tx * 0.7 + cx * 0.3, ty * 0.7 + cy * 0.3, h)], 0))
            out.append(('wood', (cx - 0.05, cy - 0.015, h * 0.55), (cx + 0.05, cy + 0.015, h * 0.60), None))   # the band round the stook
    return out

# ---------------------------------------------------------------- turnips
def turnips(stage):
    R = crop_rnd('turnip', stage); z = RIDGE_TOP - 0.02; out = []
    for r, y in enumerate(RIDGES):
        for x in spots(R, 0.36 if stage > 1 else 0.24, 0.07, 0.12):
            s = 0.8 + 0.4 * R.random(); yy = y + (R.random() - 0.5) * 0.08
            if stage == 1:
                out += [crop_blob('grass', x - 0.03, yy, 0.10 * s, 0.06, z, z + 0.04), crop_blob('grass', x + 0.03, yy + 0.01, 0.09 * s, 0.06, z, z + 0.05)]
                continue
            # the leaves: a loose rosette of upright paddles, three or four, splayed
            n = 3 + int(R.random() * 2); L = (0.16 if stage == 2 else 0.24) * s
            for i in range(n):
                a = R.random() * 0.6 + 2 * math.pi * i / n
                lx, ly = x + L * 0.55 * math.cos(a), yy + L * 0.55 * math.sin(a)
                out.append(hull('grass' if i % 2 else 'pine', [(x + 0.02 * math.cos(a + 1.6), yy + 0.02 * math.sin(a + 1.6), z + 0.04), (x - 0.02 * math.cos(a + 1.6), yy - 0.02 * math.sin(a + 1.6), z + 0.04),
                                                            (lx + 0.06 * math.cos(a + 1.6), ly + 0.06 * math.sin(a + 1.6), z + L * 1.1), (lx - 0.06 * math.cos(a + 1.6), ly - 0.06 * math.sin(a + 1.6), z + L * 1.1),
                                                            (x + L * math.cos(a), yy + L * math.sin(a), z + L * 0.8)], 0))
            if stage == 3:   # the root's shoulder out of the soil: white, purple on top
                rr = 0.07 * s
                out += [('pxy', 'bone.209', octo_(x, yy, rr), z - 0.02, z + 0.05), ('pxy', 'purple', octo_(x, yy, rr * 0.9), z + 0.05, z + 0.09)]
    if stage == 3:   # two pulled and lying in the furrow, leaves and all
        for x, y, a in ((0.42, -0.26, 0.4), (-0.66, 0.74, 2.2)):
            out += [hull('bone.209', [(x + 0.08 * math.cos(a + t), y + 0.08 * math.sin(a + t), 0.0) for t in (0, 2.1, 4.2)] + [(x + 0.08 * math.cos(a + t), y + 0.08 * math.sin(a + t), 0.12) for t in (0, 2.1, 4.2)], 0),
                    hull('grass', [(x, y, 0.06), (x + 0.30 * math.cos(a), y + 0.30 * math.sin(a), 0.02), (x + 0.28 * math.cos(a + 0.4), y + 0.28 * math.sin(a + 0.4), 0.08), (x + 0.05, y, 0.10)], 0)]
    return out

# ---------------------------------------------------------------- pumpkins
def pumpkins(stage):
    """Pumpkins sprawl: a mat of big leaves wandering along and across the ridges, not a row of heads."""
    R = crop_rnd('pumpkin', stage); z = RIDGE_TOP - 0.02; out = []
    hills = [(-0.82, -0.78), (0.30, -0.95), (0.95, -0.15), (-0.20, -0.05), (-0.95, 0.55), (0.40, 0.70)]
    for hx, hy in hills:
        hx += (R.random() - 0.5) * 0.16; hy += (R.random() - 0.5) * 0.12
        if stage == 1:   # a hill of seed leaves
            for i in range(3):
                a = R.random() * 6.28
                out.append(crop_blob('grass', hx + 0.08 * math.cos(a), hy + 0.08 * math.sin(a), 0.14, 0.10, z, z + 0.05 + 0.03 * R.random()))
            continue
        # leaves: broad flat plates on short stalks, overlapping, out along two or three runners
        for run in range(2 + int(R.random() * 2)):
            a = R.random() * 6.28; L = (0.35 if stage == 2 else 0.55) * (0.8 + 0.4 * R.random())
            for k in range(3):
                t = (k + 0.6) / 3 * L
                lx, ly = hx + t * math.cos(a) + (R.random() - 0.5) * 0.06, hy + t * math.sin(a) + (R.random() - 0.5) * 0.06
                w = (0.18 if stage == 2 else 0.24) * (0.8 + 0.4 * R.random())
                top = z + 0.10 + 0.12 * R.random()
                out.append(('pxy', 'pine' if (k + run) % 2 else 'grass', octo_(lx, ly, w), top - 0.04, top))
                if stage == 3 and R.random() < 0.35:   # leaves going over: yellowing
                    out.append(('pxy', 'gold', octo_(lx + 0.03, ly, w * 0.6), top, top + 0.015))
        if stage >= 2:   # the fruit at the hill: small and green, or big and orange on its side, ribbed by its two tones
            r = (0.07 if stage == 2 else 0.15 + 0.08 * R.random())
            px, py = hx + 0.12 * (R.random() - 0.5), hy + 0.12 * (R.random() - 0.5)
            if stage == 2: out.append(hull('grass', [(px + r * math.cos(i * 0.785), py + r * math.sin(i * 0.785), zz) for i in range(8) for zz in (z, z + r * 1.4)], 0))
            else:
                out += [hull('autumn.202', [(px + r * math.cos(i * 0.785), py + r * 0.92 * math.sin(i * 0.785), zz) for i in range(8) for zz in (z + 0.01, z + r * 1.25)]
                             + [(px + r * 0.7 * math.cos(i * 1.57), py + r * 0.7 * math.sin(i * 1.57), zz) for i in range(4) for zz in (z - 0.02, z + r * 1.5)], 0),
                        ('wood', (px - 0.02, py - 0.02, z + r * 1.45), (px + 0.02, py + 0.02, z + r * 1.45 + 0.08), 'z')]
    if stage == 3:   # one more lying loose at the edge, cut
        out.append(hull('autumn.202', [(0.95 + 0.14 * math.cos(i * 0.785), 0.98 + 0.13 * math.sin(i * 0.785), zz) for i in range(8) for zz in (0.0, 0.20)], 0))
    return out

# ---------------------------------------------------------------- hops on poles
HOP_POLES = [(-0.625, -0.625), (0.625, -0.625), (-0.625, 0.625), (0.625, 0.625)]   # 1.25 apart, so rows run on tile to tile
def hops(stage):
    """Hop poles in pairs leant together, a bine up each pole on strings. Poles keep their own heights and leans."""
    R = crop_rnd('hops', stage); out = []
    for k, (px, py) in enumerate(HOP_POLES):
        h = 3.2 + 0.4 * R.random(); lx = (0.10 + 0.06 * R.random()) * (1 if px < 0 else -1); ly = (R.random() - 0.5) * 0.10
        top = (px + lx, py + ly, h)
        out.append(stick_('wood', (px, py, 0.0), top, 0.07))
        out.append(('pxy', 'dirt.204', octo_(px, py, 0.16), -0.02, 0.12))                       # the hill round its foot
        if stage == 1:   # young shoots trained up the string, a third of the way
            out.append(stick_('grass', (px + 0.05, py, 0.10), (px + 0.05 + lx * 0.3, py + ly * 0.3, 1.0 + 0.3 * R.random()), 0.05))
            out.append(crop_blob('grass', px + 0.08, py + 0.04, 0.16, 0.12, 0.08, 0.20))
            continue
        # the bine: overlapping leafy lumps up the pole, thicker in the middle, to the pole's top (stage 3) or most of the way
        reach = (0.62 if stage == 2 else 0.96) * h; n = int(reach / 0.26)
        for i in range(n):
            t = (i + 0.5) / n * reach / h
            cx, cy, cz = px + lx * t, py + ly * t, t * h
            w = 0.20 + 0.14 * math.sin(math.pi * t) + 0.10 * R.random()
            a0 = R.random() * 6.28; ox, oy = 0.07 * math.cos(a0), 0.07 * math.sin(a0)
            out.append(hull('pine' if i % 2 else 'grass', [(cx + ox + w * 0.5 * math.cos(a * 1.047 + a0), cy + oy + w * 0.5 * math.sin(a * 1.047 + a0), cz + dz)
                                                           for a in range(6) for dz in (-0.15 - 0.05 * R.random(), 0.15 + 0.05 * R.random())], 0))
            if R.random() < 0.55:   # a leaf standing off the bine
                a = R.random() * 6.28; lx2, ly2 = cx + (w * 0.5 + 0.10) * math.cos(a), cy + (w * 0.5 + 0.10) * math.sin(a)
                out.append(hull('grass', [(cx + 0.05 * math.cos(a + 1.6), cy + 0.05 * math.sin(a + 1.6), cz), (cx - 0.05 * math.cos(a + 1.6), cy - 0.05 * math.sin(a + 1.6), cz),
                                          (lx2 + 0.08 * math.cos(a + 1.6), ly2 + 0.08 * math.sin(a + 1.6), cz - 0.10), (lx2 - 0.08 * math.cos(a + 1.6), ly2 - 0.08 * math.sin(a + 1.6), cz - 0.10), (lx2, ly2, cz + 0.06)], 0))
            if stage == 3 and i > 1 and R.random() < 0.85:   # cones: pale clusters hanging off the bine
                a = R.random() * 6.28
                out.append(hull('gold', [(cx + w * 0.55 * math.cos(a) + dx, cy + w * 0.55 * math.sin(a) + dy, cz + dz) for dx in (-0.06, 0.06) for dy in (-0.06, 0.06) for dz in (-0.14, 0.02)], 0))
    # a wire along each row's heads, tying the poles
    for py in (-0.625, 0.625):
        out.append(('steel', (-H, py - 0.008, 2.90), (H, py + 0.008, 2.916), 'x'))
    return out

def stick_(mat, p0, p1, w):
    """A square rod between two points (poles, leaning sheaves)."""
    ax = [b - a for a, b in zip(p0, p1)]; L = math.sqrt(sum(c * c for c in ax)); ax = [c / L for c in ax]
    up = (0, 0, 1) if abs(ax[2]) < 0.9 else (0, 1, 0)
    u = [ax[1] * up[2] - ax[2] * up[1], ax[2] * up[0] - ax[0] * up[2], ax[0] * up[1] - ax[1] * up[0]]
    n = math.sqrt(sum(c * c for c in u)); u = [c / n for c in u]
    v = [ax[1] * u[2] - ax[2] * u[1], ax[2] * u[0] - ax[0] * u[2], ax[0] * u[1] - ax[1] * u[0]]
    return hull(mat, [tuple(p[i] + su * w / 2 * u[i] + sv * w / 2 * v[i] for i in range(3)) for p in (p0, p1) for su in (-1, 1) for sv in (-1, 1)], 3)

# ---------------------------------------------------------------- flax
def flax(stage):
    """Flax: fine, upright, close-sown; blue in flower; tan with round seed bolls when ripe."""
    R = crop_rnd('flax', stage); z = RIDGE_TOP - 0.02; out = []
    for r, y in enumerate(RIDGES):
        if stage == 1:
            for x in spots(R, 0.16, 0.05, 0.06):
                out.append(crop_blob('grass', x, y + (R.random() - 0.5) * 0.12, 0.12, 0.08, z, z + 0.06 + 0.06 * R.random()))
            continue
        top0 = (0.58 if stage == 2 else 0.64) + 0.06 * R.random(); x = -H
        while x < H - 0.05:   # the stand in lengths of its own height and width, a gap now and then, so it never reads as a slab
            L = 0.22 + 0.40 * R.random(); xb = min(H, x + L)
            t = top0 + 0.10 * (R.random() - 0.5); w = 0.10 + 0.05 * R.random(); oy = (R.random() - 0.5) * 0.08
            out.append(clump('grass' if stage == 2 else 'dirt.209', x, xb, y + oy - w, y + oy + w, z, t))
            hx = x + 0.03
            while hx < xb - 0.03:
                if stage == 2: out.append(crop_blob('blue.201' if R.random() < 0.85 else 'bone.209', hx, y + oy + (R.random() - 0.5) * 0.18, 0.09, 0.08, t - 0.02, t + 0.035))
                else: out.append(('pxy', 'gold', octo_(hx, y + oy + (R.random() - 0.5) * 0.16, 0.035), t - 0.01, t + 0.045))
                hx += 0.08 + 0.10 * R.random()
            x = xb + (0.08 + 0.14 * R.random() if R.random() < 0.3 else 0.0)
    return out

# ---------------------------------------------------------------- threshing floor
def threshing_floor():
    """An open threshing floor: a round of flagstones 4.6 across in a ring of kerb stones, swept, with threshed straw
    lying in drifts (never a ring), a heap of grain and chaff at one side. Flat enough to walk; the kerb 0.14 up."""
    R = random.Random(61); out = []
    RAD, N = 2.30, 18
    ring_ = [(RAD * math.cos(2 * math.pi * k / N), RAD * math.sin(2 * math.pi * k / N)) for k in range(N)]
    out.append(('pxy', 'stone.204', ring_, -0.03, 0.04))
    for k in range(N):   # kerb stones: each its own length and height, a joint between
        a0, a1 = 2 * math.pi * (k + 0.06) / N, 2 * math.pi * (k + 0.94) / N
        h = 0.11 + 0.04 * R.random()
        pts = [(r * math.cos(a), r * math.sin(a)) for a, r in ((a0, RAD - 0.02), (a1, RAD - 0.02), (a1, RAD + 0.24), (a0, RAD + 0.24))]
        out.append(('pxy', 'stone.001', pts, -0.03, h))
    # straw: drifts of threshed straw lying over the flags, by draw, thickest toward the middle
    for k in range(16):
        a = R.random() * 6.28; r = 1.9 * math.sqrt(R.random())
        x, y = r * math.cos(a), r * math.sin(a); w = 0.35 + 0.45 * R.random(); d = 0.20 + 0.25 * R.random()
        out.append(('pxy', 'gold.201', hexa(x, y, w, d), 0.03, 0.06 + 0.03 * R.random()))
    for k in range(22):  # loose stalks
        a = R.random() * 6.28; r = 2.0 * math.sqrt(R.random()); t = R.random() * 3.14
        x, y = r * math.cos(a), r * math.sin(a)
        out.append(('pxy', 'gold', [(x - 0.20 * math.cos(t) - 0.015 * math.sin(t), y - 0.20 * math.sin(t) + 0.015 * math.cos(t)), (x + 0.20 * math.cos(t) - 0.015 * math.sin(t), y + 0.20 * math.sin(t) + 0.015 * math.cos(t)),
                                    (x + 0.20 * math.cos(t) + 0.015 * math.sin(t), y + 0.20 * math.sin(t) - 0.015 * math.cos(t)), (x - 0.20 * math.cos(t) + 0.015 * math.sin(t), y - 0.20 * math.sin(t) - 0.015 * math.cos(t))], 0.04, 0.065))
    # the grain swept into a heap at one side, chaff round it
    out += [hull('gold', [(1.15 + 0.42 * math.cos(a * 0.785), -0.80 + 0.36 * math.sin(a * 0.785), 0.04) for a in range(8)] + [(1.18, -0.78, 0.30)], 0),
            ('pxy', 'bone.209', hexa(1.40, -0.45, 0.70, 0.40), 0.04, 0.055)]
    return out

def crops_build(P):
    def mk(name, parts):
        ob = piece(name, [q for q in parts if q[0] != 'hull']); add_hulls(ob, [q for q in parts if q[0] == 'hull']); return ob
    for st in (1, 2, 3):
        P.append(mk(f'crop_barley_{st}', barley(st)))
        P.append(mk(f'crop_turnip_{st}', turnips(st)))
        P.append(mk(f'crop_pumpkin_{st}', pumpkins(st)))
        P.append(mk(f'crop_hops_{st}', hops(st)))
        P.append(mk(f'crop_flax_{st}', flax(st)))
    P.append(mk('ground_threshing_floor_a', threshing_floor()))

CROP_MORE = {
    'barley': ([0.15, 0.58, 0.80], ['shoots', 'standing, green, heads bowing', 'cut and set up in stooks on the stubble']),
    'turnip': ([0.08, 0.26, 0.36], ['seedlings', 'leafy rosettes', 'big leaves, the white and purple roots\' shoulders out of the soil, two pulled']),
    'pumpkin': ([0.14, 0.30, 0.42], ['seed leaves on six hills', 'runners of broad leaves, small green fruit', 'big orange pumpkins under leaves going yellow, one cut']),
    'hops': ([1.30, 3.55, 3.60], ['poles leant in pairs, strings, shoots a third of the way up', 'bines most of the way up', 'bines to the pole tops, pale cones hanging']),
    'flax': ([0.15, 0.72, 0.74], ['fine shoots', 'in flower, blue', 'ripe: tan stalks with seed bolls']),
}
def crops_meta(Pm):
    for crop, (hs, notes) in CROP_MORE.items():
        for st in (1, 2, 3):
            Pm[f'crop_{crop}_{st}'] = {'slot': 'crop', 'crop': crop, 'stage': st, 'stages': 3, 'fits': 'field_furrow', 'size': [2.5, hs[st - 1]],
                'origin': 'the field tile\'s origin and turn', 'walkable': crop not in ('hops', 'pumpkin') and not (crop == 'barley' and st == 3),
                'blocks_sight': crop == 'hops' and st > 1, 'note': notes[st - 1] + ('. Poles 1.25 apart in two rows, so rows run on tile to tile.' if crop == 'hops' else '')}
    Pm['ground_threshing_floor_a'] = {'slot': 'ground_feature', 'size': [5.0, 0.30], 'footprint': [5.1, 5.1], 'walkable': True, 'surface': 'flag', 'trade': 'farm',
        'origin': 'the floor\'s centre at ground (a grid point: it covers 2 x 2 cells)',
        'note': 'An open threshing floor: a round of flagstones 4.6 across in a kerb of stones 0.11-0.15 high, threshed straw lying in drifts, the grain swept into a heap with its chaff at one side. '
                'Near the barn or the field\'s gate, with flail_a and stooks (heap_stooks_a) waiting at its edge.'}
