# ================================================================ land: inland cliffs, hills, scree
# Run by build.py into its own globals (it uses the build's helpers: hexa, tufts, round_stone, cr_spline ...).
#
# Landscape pieces are shaped, not tiled: an outline or a cliff's crest is a curve through hand-placed points, its
# width and height vary all along it, and a piece spans several cells and joins its neighbours only at fixed ends
# (CONVENTIONS "Land"). Two kinds of surface:
# - terrain: a heightfield of smooth-shaded triangles over the piece's footprint (hills, scree, cliff tops). Its
#   height dips under the lawn (-0.08) toward the footprint's edge, so the lawn draws the hill's outline where the
#   two cross: the outline is a contour, soft and irregular, never the footprint's rectangle.
# - rock: a cliff face as columns of stacked tiers along the crest curve, each tier stepped back from the one below,
#   so the face leans back, its strata read as horizontal ledges at the kit camera (they survive the 0.85 squash),
#   and the face's plan wanders with the crest.
# A cliff's top is its own turf just under the level's lawn; where the crest swings back behind the edge line the
# level's lawn would hang over the drop, so the piece carries `lawn_cut` (kit.json), the area the rig cuts out of
# the lawn at that height, as water cuts it.
import bmesh, zlib
from kitlib import material, planar_uvs

LAND_META = {}                                    # filled as pieces are built, merged into META
LAWN = -0.08                                      # the lawn's shader height over a level (groundY)
TURF = -0.11                                      # a piece's own turf top: just under the lawn, so the lawn wins

def smax(a, b, k=0.6):
    """A smooth maximum: two hills melt into one another over k instead of meeting in a crease."""
    h = max(k - abs(a - b), 0.0) / k
    return max(a, b) + h * h * k * 0.25

def smoothstep(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)

def ln_noise(seed, n=4, amp=1.0):
    """A smooth closed wander round the angle, sum of a few low harmonics, about -amp..amp."""
    r = random.Random(seed); hs = [(k, r.uniform(0, 2 * math.pi), r.uniform(0.4, 1.0) / k) for k in range(2, 2 + n)]
    tot = sum(a for _, _, a in hs)
    return lambda th: amp * sum(a * math.sin(k * th + p) for k, p, a in hs) / tot

def blob(cx, cy, rx, ry, ang, h, dip=0.35, rough=0.14, shape=1.0, seed=1):
    """One hill: an elliptic dome h high whose foot dips `dip` under the ground, its outline wandering by `rough`
    (a fraction of the radius) round the angle. shape > 1 flattens the top (a plateau), < 1 sharpens it."""
    wn = ln_noise(seed, 4, rough); c, s = math.cos(ang), math.sin(ang)
    def f(x, y):
        dx, dy = x - cx, y - cy; u, v = (dx * c + dy * s) / rx, (-dx * s + dy * c) / ry
        r = math.hypot(u, v) / (1.0 + wn(math.atan2(v, u)))
        if r >= 1.0: return -dip - (r - 1.0) * 0.5
        t = 0.5 * (1 + math.cos(math.pi * r ** shape))
        return (h + dip) * t - dip
    return f

def bumps(seed, amp=0.06, wl=1.6):
    """Low rolling bumps over a surface, so slopes aren't one smooth shell."""
    r = random.Random(seed); ws = [(r.uniform(0, 2 * math.pi), r.uniform(0.6, 1.4) * 2 * math.pi / wl, r.uniform(0, 2 * math.pi)) for _ in range(4)]
    return lambda x, y: amp * sum(math.sin(k * (x * math.cos(a) + y * math.sin(a)) + p) for a, k, p in ws) / 4

# ---------------------------------------------------------------- terrain: a heightfield of triangles
def heightfield(x0, y0, x1, y1, step, hf, mat=lambda x, y, z, slope: 'grass.202', floor=-0.14, keep=lambda x, y: True, smooth=True):
    """Triangles over the rectangle on a `step` grid, z = hf(x, y); the grid's diagonals alternate so the facets
    don't line up. A triangle wholly under `floor` (hidden by the lawn) is left out. Returns ('tri', mat, pts)
    parts: smooth-shaded, sharing corners, wound counter-clockwise from above."""
    nx, ny = max(1, round((x1 - x0) / step)), max(1, round((y1 - y0) / step))
    X = [x0 + (x1 - x0) * i / nx for i in range(nx + 1)]; Y = [y0 + (y1 - y0) * j / ny for j in range(ny + 1)]
    Z = [[hf(x, y) for x in X] for y in Y]
    out = []
    for j in range(ny):
        for i in range(nx):
            a, b, c, d = (X[i], Y[j], Z[j][i]), (X[i + 1], Y[j], Z[j][i + 1]), (X[i + 1], Y[j + 1], Z[j + 1][i + 1]), (X[i], Y[j + 1], Z[j + 1][i])
            tris = [(a, b, c), (a, c, d)] if (i + j) % 2 == 0 else [(a, b, d), (b, c, d)]
            for t in tris:
                if max(p[2] for p in t) < floor: continue
                cx, cy, cz = (sum(p[k] for p in t) / 3 for k in range(3))
                if not keep(cx, cy): continue
                ux, uy, uz = (t[1][k] - t[0][k] for k in range(3)); vx, vy, vz = (t[2][k] - t[0][k] for k in range(3))
                nz = ux * vy - uy * vx; nn = math.sqrt((uy * vz - uz * vy) ** 2 + (uz * vx - ux * vz) ** 2 + nz ** 2) or 1
                out.append(('tri', mat(cx, cy, cz, math.degrees(math.acos(max(-1, min(1, nz / nn))))), list(t), smooth))
    return out

def add_tris(ob, tris):
    """Add ('tri', mat, pts) faces to a piece's mesh: corners shared (so a surface is one smooth sheet), shaded
    smooth, given world-scale UVs like every other part."""
    me = ob.data; names = [m.name for m in me.materials]
    for _, mname, *_ in tris:
        if mname not in names: me.materials.append(material(mname)); names.append(mname)
    bm = bmesh.new(); bm.from_mesh(me)
    gl = bm.faces.layers.int.get('grain') or bm.faces.layers.int.new('grain')
    vs = {}
    def v(p):
        k = (round(p[0], 4), round(p[1], 4), round(p[2], 4))
        if k not in vs: vs[k] = bm.verts.new(k)
        return vs[k]
    for _, mname, pts, smooth in tris:
        try: f = bm.faces.new([v(p) for p in pts])
        except ValueError: continue                    # a repeated face
        f.material_index = names.index(mname); f[gl] = 0; f.smooth = smooth
    bm.normal_update(); planar_uvs(bm, names); bm.to_mesh(me); bm.free()

def land_piece(name, parts, **meta):
    """A piece from the build's parts plus hulls (rounded stones) and terrain triangles."""
    LAND_META[name] = meta
    ob = piece(name, [q for q in parts if q[0] not in ('hull', 'tri')])
    hs = [q for q in parts if q[0] == 'hull']
    if hs: add_hulls(ob, hs)
    ts = [q for q in parts if q[0] == 'tri']
    if ts: add_tris(ob, ts)
    return ob

def cut_reg(poly, y):
    """A `lawn_cut` region for kit.json from a Blender-frame outline: glTF (x, z), at height y over the origin."""
    return {'poly': [[round(x, 3) + 0.0, round(-y_, 3) + 0.0] for x, y_ in poly], 'y': round(y, 3)}

# ---------------------------------------------------------------- curves
def resample(pts, step):
    """Points every `step` along a polyline (its last point kept), each with its unit tangent."""
    seg = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])]
    total = sum(seg); n = max(2, round(total / step)); out = []
    i, acc = 0, 0.0
    for k in range(n + 1):
        s = total * k / n
        while i < len(seg) - 1 and acc + seg[i] < s: acc += seg[i]; i += 1
        t = (s - acc) / seg[i] if seg[i] else 0.0
        a, b = pts[i], pts[i + 1]
        tx, ty = (b[0] - a[0]) / (seg[i] or 1), (b[1] - a[1]) / (seg[i] or 1)
        out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, tx, ty, s))
    return out, total

def crest_curve(ctrl, step=0.05):
    """A crest through hand-placed points, sampled every `step`: (x, y, nx, ny, s), n the outward normal (toward the
    drop, Blender +Y when the crest runs along +X)."""
    pts, total = resample(cr_spline(ctrl, n_per=10), step)
    return [(x, y, -ty, tx, s) for x, y, tx, ty, s in pts], total

def at_s(cv, s):
    """The crest sample at arc length s (linear between samples)."""
    for a, b in zip(cv, cv[1:]):
        if b[4] >= s:
            t = (s - a[4]) / ((b[4] - a[4]) or 1)
            nx, ny = a[2] + (b[2] - a[2]) * t, a[3] + (b[3] - a[3]) * t; L = math.hypot(nx, ny) or 1
            return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, nx / L, ny / L)
    return cv[-1][:4]

# ---------------------------------------------------------------- rock: a cliff face of stratified blocks
ROCK, ROCK_DARK = 'stone.216', 'stone.217'       # the outcrops' granite: no drawn joints, the blocks make them
def rock_block(c0, c1, z0, z1, f, back, seed, mat):
    """A block of the face between crest samples c0 and c1 (x, y, nx, ny), from z0 to z1, its front f out from the
    crest: a hull rounded at the front edges (the top drawn in, the middle a little proud), so stacked blocks read
    as weathered strata, not as boxes."""
    r = random.Random(seed)
    def at(c, d, slide=0.0):
        tx, ty = c1[0] - c0[0], c1[1] - c0[1]; L = math.hypot(tx, ty) or 1
        return (c[0] + c[2] * d + tx / L * slide, c[1] + c[3] * d + ty / L * slide)
    h = z1 - z0; ins = min(0.10, h * 0.25, math.hypot(c1[0] - c0[0], c1[1] - c0[1]) * 0.15)
    pts = []
    tilt = r.uniform(-0.04, 0.04) if h > 0.25 else 0.0              # strata dip a little, each block its own way
    for z, df, sl in ((z0, 0.0, 0.0), (z0 + h * 0.55, 0.03, 0.0), (z1 - ins * 0.4, -ins * 0.5, ins * 0.5), (z1, -ins * (1.0 + r.random()), ins)):
        for c, sg in ((c0, 1), (c1, -1)):
            zz = z + (tilt * sg if z > z0 + h * 0.5 else 0.0)
            pts += [(*at(c, back, sg * sl), zz), (*at(c, f + df, sg * sl), zz)]
    return hull(mat, pts)

def rock_column(c0, c1, z_tiers, fronts, back, seed, ledges=True, mats=None):
    """One column of the face: per tier (z0, z1, front) one to three blocks side by side, each its own depth and a
    little narrower than its share, so the dark core behind shows between them as joints. Where a tier's top is
    left by the one above (a ledge 0.12 or more deep) it carries grass, heather or moss."""
    rnd = random.Random(seed); p = []
    face, dark, core = mats or (ROCK, ROCK_DARK, 'stone.215')
    def lerp(t): return tuple(c0[k] + (c1[k] - c0[k]) * t for k in range(4))
    L = math.hypot(c1[0] - c0[0], c1[1] - c0[1])
    for k, ((z0, z1), f) in enumerate(zip(z_tiers, fronts)):
        n = 2 if L > 1.6 and rnd.random() < 0.35 else 1               # mostly one broad block a tier: quiet planes
        cuts = sorted([0.0, 1.0] + [rnd.uniform(0.25, 0.75) if n == 2 else (i + rnd.uniform(0.3, 0.7)) / n for i in range(n - 1)])
        for a, b in zip(cuts, cuts[1:]):
            gap = min(0.03, (b - a) * L * 0.08) / (L or 1)
            fb = f + rnd.uniform(-0.04, 0.04) if n > 1 else f
            p.append(rock_block(lerp(a + gap), lerp(b - gap), z0, z1 - rnd.uniform(0.0, 0.05), fb, back, seed * 7 + k * 5 + int(a * 10),
                                dark if k == 0 else face))
        nxt = fronts[k + 1] if k + 1 < len(fronts) else None
        if ledges and nxt is not None and f - nxt >= 0.16 and rnd.random() < 0.22:   # a plant now and then, not on every ledge
            d = (f + nxt) / 2 - 0.02; m = 0.3 + 0.4 * rnd.random()
            cx, cy = c0[0] + (c1[0] - c0[0]) * m + c0[2] * d, c0[1] + (c1[1] - c0[1]) * m + c0[3] * d
            u = rnd.random(); rr = min(0.32, (f - nxt) * 0.9)
            if u < 0.6: p += oc_plant('g', cx, cy, z1 - 0.02, rr, seed * 13 + k)
            elif u < 0.75: p += oc_plant('h', cx, cy, z1 - 0.02, rr, seed * 13 + k)
            else: p.append(('pxy', 'pine', rhexa(cx, cy, c0[2], c0[3], rr * 1.4, rr * 0.8), z1 - 0.03, z1 + 0.02))
    # the core: dark rock just behind the fronts, so joints and the gaps between rounded blocks read dark
    for (z0, z1), f in zip(z_tiers, fronts):
        q = [(c0[0] + c0[2] * back, c0[1] + c0[3] * back), (c1[0] + c1[2] * back, c1[1] + c1[3] * back),
             (c1[0] + c1[2] * (f - 0.10), c1[1] + c1[3] * (f - 0.10)), (c0[0] + c0[2] * (f - 0.10), c0[1] + c0[3] * (f - 0.10))]
        p.append(('pxy', core, q, z0, z1 - 0.02))
    return p

def rock_face(cv, total, hc, seed, foot=None, back=-0.70, widths=(1.2, 2.4), tier_h=(0.55, 1.05), ends=0.75, keep=lambda s: True, mats=None, z_from=lambda s: -0.16, shelf=None):
    """A cliff face along a crest curve: columns of random widths, each a stack of tiers from under the ground to
    the crest (hc), the lowest `foot` out from the crest (0.4 a level of rise by default), each higher tier stepped
    back by an uneven share, so some steps are ledges and some barely show; the top tier at the crest. Within
    `ends` of either end the face settles to the end profile (foot 0.30) so it meets the next piece."""
    rnd = random.Random(seed); p = []
    foot = foot if foot is not None else 0.30 * hc
    s = 0.0
    while s < total - 1e-6:
        w = rnd.uniform(*widths); s1 = min(total, s + w)
        if total - s1 < widths[0] * 0.6: s1 = total
        if keep((s + s1) / 2):
            c0, c1 = at_s(cv, max(0.0, s - 0.02)), at_s(cv, min(total, s1 + 0.02))
            edge = min(s, total - s1) < ends
            top = hc - 0.20                                            # under the turf, tilt and all
            breaks = [shelf[0] - 0.12, top] if shelf and not edge else [top]
            zs, z = [], z_from((s + s1) / 2)
            for zb in breaks:                                          # tiers up to each break (a shelf, the top)
                while z < zb - 1e-6:
                    t = rnd.uniform(*tier_h); z1 = min(zb, z + t)
                    if zb - z1 < tier_h[0] * 0.6: z1 = zb
                    zs.append((z, z1)); z = z1
            f0 = 0.30 if edge else foot * rnd.uniform(0.85, 1.15)
            wts = [rnd.uniform(0.5, 1.0) for _ in zs[1:]]; tw = sum(wts) or 1
            fr, f = [f0], f0
            for wv in wts: f -= (f0 - 0.03) * wv / tw; fr.append(f)
            if shelf and not edge:                                     # a walkable shelf: everything above it set back
                fr = [f + (shelf[1] if z1 <= breaks[0] + 1e-6 else 0.0) for (_, z1), f in zip(zs, fr)]
            p += rock_column(c0, c1, zs, fr, back, seed * 101 + int(s * 100), mats=mats)
        s = s1
    return p

def turf_top(cv, hc, back_poly, lip=True):
    """The cliff's top: turf from the crest back over `back_poly` (the piece's back corners, right to left), just
    under the level's lawn; along the crest a lip rolling over the edge."""
    crest = [(c[0], c[1]) for c in cv]
    p = [('pxy', 'grass.202', crest + back_poly, hc - 0.24, hc + TURF)]
    if lip:
        prof = [('grass.202', [((-0.10, hc + TURF), (0.03, hc + TURF - 0.02), 0.04), ((0.03, hc + TURF - 0.02), (0.07, hc + TURF - 0.10), 0.04)])]
        p += iw_sweep([(c[0], c[1], c[2], c[3]) for c in cv[::2]] + [cv[-1][:4]], prof, body=False)
    return p

def foot_scree(cv, total, seed, foot, n_per=0.8, reach=(0.0, 0.8), zf=-0.12):
    """Fallen stones along a cliff's foot: a few boulders, more small stones, thinning out from the face."""
    rnd = random.Random(seed); p = []
    for k in range(int(total * n_per)):
        s = rnd.uniform(0.6, total - 0.6); c = at_s(cv, s); d = foot + rnd.uniform(*reach) ** 1.5
        x, y = c[0] + c[2] * d, c[1] + c[3] * d
        if rnd.random() < 0.25:
            r = rnd.uniform(0.18, 0.32); p.append(round_stone(x, y, zf, r, r * 0.8, r * 1.1, seed * 7 + k, mat='stone.209' if rnd.random() < 0.5 else 'stone.217'))
        else:
            w = rnd.uniform(0.08, 0.16); p.append(('pxy', 'stone.209', rhexa(x, y, c[2], c[3], w, w * 0.8), zf, rnd.uniform(0.0, 0.04)))
    return p

# ---------------------------------------------------------------- cliff pieces
# The edge frame (edge_rock_h12_a, cliff_sea_h24_a): the edge line along X, the high ground on Blender -Y (glTF +Z),
# the face toward glTF -Z, the origin on the line at the lower ground. A reach's crest is straight on the line for
# its last 0.75 at each end with the face's foot 0.30 out, so reaches, spans and corners of one height join in any
# order, and an h12 cliff meets edge_rock_h12_* and edge_cliff_* spans.
FACE = {'rock': dict(mats=None, widths=(1.2, 2.4), tier_h=(0.55, 1.05), lean=0.30),
        'earth': dict(mats=('dirt.202', 'dirt.202', 'dirt.204'), widths=(1.6, 3.0), tier_h=(0.40, 0.80), lean=0.45)}

def ends_ctrl(L, pts):
    """A reach's crest: the straight runs on the line at both ends, the hand-placed points between."""
    return [(-L / 2, 0.0), (-L / 2 + 0.40, 0.0), (-L / 2 + 0.75, 0.0)] + list(pts) + [(L / 2 - 0.75, 0.0), (L / 2 - 0.40, 0.0), (L / 2, 0.0)]

def earth_stones(cv, total, hc, seed, foot):
    """Stones bedded in an earth face: a few, low on it, where the bank has washed off them."""
    rnd = random.Random(seed); p = []
    for k in range(int(total * 0.7)):
        s = rnd.uniform(0.9, total - 0.9); c = at_s(cv, s); z = rnd.uniform(0.0, hc * 0.55)
        d = foot * (1 - z / hc) * 0.9; r = rnd.uniform(0.14, 0.26)
        p.append(round_stone(c[0] + c[2] * d, c[1] + c[3] * d, z - r * 0.5, r, r * 0.8, r * 1.1, seed * 11 + k, mat='stone.209'))
    return p

def cliff_piece(name, kind, hc, ctrl, back_poly, front_poly, seed, extra=(), face_kw=None, scree=True, **meta):
    """A cliff piece: the face along the crest through ctrl, its turf top back to back_poly, fallen stones at the
    foot, and the lawn cut: the crest closed by front_poly (points on the low side, from the crest's end back to its
    start), the area where the level's lawn would hang over the drop."""
    fk = dict(FACE[kind]); fk.update(face_kw or {}); lean = fk.pop('lean')
    cv, total = crest_curve(ctrl)
    foot = lean * hc
    parts = rock_face(cv, total, hc, seed, foot=foot, **fk) + turf_top(cv, hc, back_poly)
    if scree: parts += foot_scree(cv, total, seed + 3, foot * 1.05)
    if kind == 'earth': parts += earth_stones(cv, total, hc, seed + 5, foot)
    cut = [(c[0], c[1]) for c in cv[::5]] + [cv[-1][:2]] + list(front_poly)
    return land_piece(name, parts + list(extra), lawn_cut=[cut_reg(cut, hc)], **meta), cv, total

def cliff_reach(name, kind, hc, pts, seed, L=7.5, **kw):
    front = max(1.0, max(p[1] for p in pts) + 0.6)
    return cliff_piece(name, kind, hc, ends_ctrl(L, pts), [(L / 2, -1.25), (-L / 2, -1.25)], [(L / 2, front), (-L / 2, front)], seed, **kw)

def cliff_corner(name, kind, hc, turn, seed, **kw):
    """An outer corner (the level a headland, its crest swinging round outside the corner point) or an inner one
    (a cove, the crest drawn back behind it). Legs 2.5 along the two edge lines, as the edge frame's corners."""
    if turn == 'out':
        ctrl = [(-2.5, 0.0), (-2.1, 0.0), (-1.75, 0.0), (-0.95, 0.22), (-0.15, 0.42), (0.40, -0.10), (0.25, -0.95), (0.0, -1.75), (0.0, -2.1), (0.0, -2.5)]
        return cliff_piece(name, kind, hc, ctrl, [(-2.5, -2.5)], [(1.5, -2.5), (1.5, 1.5), (-2.5, 1.5)], seed, **kw)
    ctrl = [(0.0, 2.5), (0.0, 2.1), (0.0, 1.75), (-0.25, 0.95), (-0.55, 0.05), (0.05, -0.50), (0.95, -0.25), (1.75, 0.0), (2.1, 0.0), (2.5, 0.0)]
    return cliff_piece(name, kind, hc, ctrl, [(2.5, -1.25), (-1.25, -1.25), (-1.25, 2.5)], [(2.5, 2.5)], seed, **kw)

def ivy_seam(cv, s, hc, foot, seed, length=None):
    """A seam of ivy down the face from the lip: lobes of leaves against the rock, widest at the top and thinning
    as it hangs, wandering a little side to side."""
    rnd = random.Random(seed); p = []
    z = hc - 0.08; zl = hc - (length or hc * 0.7); w = 0.85
    while z > zl:
        c = at_s(cv, s + rnd.uniform(-0.12, 0.12)); d = foot * (1 - z / hc) + 0.06
        x, y = c[0] + c[2] * d, c[1] + c[3] * d; r = w * rnd.uniform(0.42, 0.55); pts = []
        for dx, dy, dz in oc_spiral(18):
            tx, ty = c[3], -c[2]
            pts.append((x + tx * dx * r + c[2] * dy * 0.10, y + ty * dx * r + c[3] * dy * 0.10, z + dz * r * 0.6))
        p.append(hull('pine', pts))
        z -= r * 0.75; w = max(0.30, w * 0.86)
    return p

def cliff_cave(name, hc, seed, L=5.0, mouth=(-0.70, 0.70), top=1.55, **meta):
    """A cliff two cells long with a cave mouth in it (a mouth only: dark inside, no interior): the face's columns
    over the mouth start at its head, a dark back 0.6 in, a tongue of trodden earth out of it."""
    cv, total = crest_curve(ends_ctrl(L, [(-1.6, 0.25), (-0.4, 0.45), (0.8, 0.30), (1.6, 0.10)]))
    foot = FACE['rock']['lean'] * hc
    def mid(sv): return at_s(cv, sv)[0]
    inside = lambda sv: mouth[0] < mid(sv) < mouth[1]
    parts = rock_face(cv, total, hc, seed, foot=foot, widths=(0.45, 0.80), tier_h=(0.55, 1.05), z_from=lambda sv: top if inside(sv) else -0.16)
    parts += turf_top(cv, hc, [(L / 2, -1.25), (-L / 2, -1.25)]) + foot_scree(cv, total, seed + 3, foot * 1.05)
    c = at_s(cv, total / 2 + 0.0)
    dx0, dx1 = mouth
    back = [(dx0, c[1] - 0.6), (dx1, c[1] - 0.6), (dx1, c[1] - 0.45), (dx0, c[1] - 0.45)]
    parts.append(('pxy', 'ink.201', back, -0.16, top + 0.05))                                 # the dark
    parts += [('pxy', 'ink.201', [(dx0, c[1] - 0.6), (dx0 + 0.02, c[1] - 0.6), (dx0 + 0.02, c[1] + foot), (dx0, c[1] + foot)], -0.16, top),
              ('pxy', 'ink.201', [(dx1 - 0.02, c[1] - 0.6), (dx1, c[1] - 0.6), (dx1, c[1] + foot), (dx1 - 0.02, c[1] + foot)], -0.16, top),
              ('pxy', 'ink.201', [(dx0, c[1] - 0.6), (dx1, c[1] - 0.6), (dx1, c[1] + foot * 0.5), (dx0, c[1] + foot * 0.5)], top - 0.04, top + 0.02)]
    parts += [('pxy', 'dirt.202', [(dx0 + 0.1, c[1] - 0.45), (dx1 - 0.1, c[1] - 0.45), (dx1 + 0.2, c[1] + foot + 0.9), (dx0 - 0.1, c[1] + foot + 1.1)], -0.12, -0.065)]
    parts += [round_stone(dx0 - 0.05, c[1] + foot * 0.7, -0.14, 0.24, 0.20, 0.42, seed + 1, mat='stone.216'),
              round_stone(dx1 + 0.08, c[1] + foot * 0.75, -0.14, 0.20, 0.18, 0.34, seed + 2, mat='stone.217')]
    cut = [(q[0], q[1]) for q in cv[::5]] + [cv[-1][:2], (L / 2, 1.2), (-L / 2, 1.2)]
    return land_piece(name, parts, lawn_cut=[cut_reg(cut, hc)], **meta)

def cliff_ramp(name, hc, seed, L, run, **meta):
    """A cart ramp up a cliff: an earth ramp built against the face, 1.3 wide, climbing along +X from the lower
    ground at the -X end to the top, where its head swings out over the crest to meet the level. A turf bank falls
    from its outer edge; the face stands above it, the crest on the line."""
    x0 = -L / 2 + 0.6; x1 = x0 + run; head = (x1 - 0.3, x1 + 1.5)         # the climb, and the head on the top
    cv, total = crest_curve(ends_ctrl(L, [(x0 + run * 0.3, 0.05), (x0 + run * 0.7, -0.05)]))
    foot = FACE['rock']['lean'] * hc
    keep = lambda sv: not (head[0] - 0.2 < at_s(cv, sv)[0] < head[1] + 0.2)
    parts = rock_face(cv, total, hc, seed, foot=foot, keep=keep) + turf_top(cv, hc, [(L / 2, -1.25), (-L / 2, -1.25)])
    top = hc + TURF; y0, y1 = 0.15, foot + 1.45                               # the ramp's inner and outer edges
    def rise(x):
        if x <= x0: return -0.2 + (x - x0) * 0.3
        if x >= x1: return top
        return top * smoothstep(0, 1, (x - x0) / run) * 0.15 + top * ((x - x0) / run) * 0.85
    def hf(x, y):
        r = rise(x) if x <= head[1] + 0.4 else top - (x - head[1] - 0.4) * 1.1   # past the head its far side falls away
        out = y - y1
        h = r if out <= 0 else r - out * 1.15 - out * out * 0.2                  # the bank off the outer edge
        if y < y0 and x < head[0]: h = min(h, r)
        return max(h, -0.3)
    def mat(x, y, z, slope):
        return 'dirt.202' if y0 - 0.1 < y < y1 - 0.1 and z > -0.06 and slope < 30 else 'grass.202'
    parts += heightfield(-L / 2, 0.0, L / 2, y1 + 2.4, 0.2, hf, mat, keep=lambda x, y: not (y < 0.25 and x > head[1] + 0.6))
    parts += [('grass.202', (head[0], -1.25, hc - 0.30), (head[1], 0.25, top), None)]   # the head joins the top behind
    rnd = random.Random(seed)
    for k in range(5):                                                              # kerb stones along the outer edge
        x = x0 + run * (0.15 + 0.17 * k) + rnd.uniform(-0.2, 0.2); parts.append(round_stone(x, y1 - 0.05, rise(x) - 0.10, 0.16, 0.13, 0.22, seed * 5 + k, mat='stone.216'))
    cut = [(q[0], q[1]) for q in cv[::5]] + [cv[-1][:2], (L / 2, 1.0), (-L / 2, 1.0)]
    ym = round(-(y0 + y1) / 2, 2)                                             # the ramp's centre line, glTF
    return land_piece(name, parts, lawn_cut=[cut_reg(cut, hc)], ramp={'from': [round(x0, 2), 0.0, ym], 'to': [round(x1, 2), round(top, 2), ym], 'width': round(y1 - y0 - 0.2, 2)}, **meta)

# ---------------------------------------------------------------- where a cliff stops
def wall_pier(x0, x1, hc):
    """A dressed pier on the edge line from x0 to x1, the height of a drop of hc: a rubble body as edge_retain_h12's
    (face 6 cm battered, on the line), quoins 0.30 tall alternating long and short on the side toward the cliff, a
    base course, and a coping 4 cm over the level, so masonry (edge_retain_h12_*, or the rig's drawn wall) runs on
    from it and a rock or earth face stops against it."""
    p = [('ext', 'stone', [(-0.45, -0.10), (0.06, -0.10), (0.0, hc - 0.06), (-0.45, hc - 0.06)], x0, x1, 4),
         ('stone.001', (x0, -0.45, -0.10), (x1, 0.12, 0.20), 'x'),
         ('stone.001', (x0 - 0.04, -0.40, hc - 0.06), (x1, 0.10, hc + 0.04), 'x')]
    z, k = 0.20, 0
    while z < hc - 0.07:
        z1 = min(hc - 0.06, z + 0.30); w = 0.55 if k % 2 == 0 else 0.32
        p.append(('stone.001', (x0 - 0.02, -0.47, z), (x0 + w, 0.09, z1 - 0.02), 'x')); z = z1; k += 1
    return p

def cliff_wall_end(name, kind, hc, seed, **meta):
    """One cell where a cliff stops against masonry: the cliff's face from the -X end (on the line, foot 0.30 out, as
    every cliff piece's end) to 0.40 short of the +X end, then a dressed pier to the +X end. Lay it at the last cell
    of a cliff run with its +X end toward the wall; mirror it (scale x -1) for a wall on the cliff's -X side."""
    xp = 0.35
    ctrl = [(-1.25, 0.0), (-0.85, 0.0), (-0.50, 0.0), (-0.10, 0.12), (xp - 0.15, 0.0), (xp, 0.0)]
    piece_, cv, total = cliff_piece(name, kind, hc, ctrl, [(xp, -1.25), (-1.25, -1.25)], [(xp, 1.0), (-1.25, 1.0)], seed,
                                    extra=wall_pier(xp, 1.25, hc) + [('grass.202', (xp, -1.25, hc - 0.24), (1.25, -0.40, hc + TURF), None)], scree=False)
    return piece_

def cliff_slope_end(name, kind, seed, **meta):
    """One cell, an h12 edge, where a cliff gives way to a grassy slope along the same line: rock (or earth) at the -X
    end, meeting any h12 cliff piece there; the face sinking into a turf shoulder; at the +X end the slope's end
    profile (crest on the line, the fall 1.6 out), meeting hill_slope_h12_* there."""
    hc = 1.20; top = hc + TURF; L = 2.5
    cv, total = crest_curve([(-1.25, 0.0), (-0.85, 0.0), (-0.50, 0.0), (0.0, 0.08), (0.50, 0.0), (0.85, 0.0), (1.25, 0.0)])
    lean = FACE[kind]['lean'] * hc
    run = lambda x: lean + (1.6 - lean) * smoothstep(-0.9, 1.05, x)            # the fall's reach out from the crest
    def hf(x, y):
        if y <= 0: return top
        t = y / run(x)
        return top - (top + 0.30) * (t * t * (3 - 2 * t) if t < 1 else 1.0 + (t - 1) * 0.3)
    parts = heightfield(-L / 2, -1.25, L / 2, 2.0, 0.2, hf, lambda x, y, z, sl: 'dirt.202' if kind == 'earth' and sl > 50 else 'grass.202')
    fk = dict(FACE[kind]); fk.pop('lean')
    # the face over the first half, its tiers dying out as the slope takes over
    parts += rock_face(cv, total, hc, seed, foot=lean, keep=lambda sv: sv < 1.15, **fk)
    parts += turf_top(cv, hc, [(L / 2, -1.25), (-L / 2, -1.25)])
    rnd = random.Random(seed + 3)
    for k in range(4):                                                         # stones where the face sinks in
        x = rnd.uniform(-0.1, 0.9); y = rnd.uniform(0.2, run(x) * 0.8)
        parts.append(round_stone(x, y, hf(x, y) - 0.12, 0.20, 0.16, 0.24, seed * 13 + k, mat='stone.216'))
    cut = [(c[0], c[1]) for c in cv[::5]] + [cv[-1][:2], (L / 2, 1.4), (-L / 2, 1.4)]
    return land_piece(name, parts, lawn_cut=[cut_reg(cut, hc)], **meta)

# ---------------------------------------------------------------- slopes: a level's edge as a grassy fall
def sdist(cv, x, y):
    """Signed distance from (x, y) to a crest curve, positive on its outward side, and the arc length there."""
    best, bs, sg = 1e9, 0.0, 1.0
    for a, b in zip(cv, cv[1:]):
        vx, vy = b[0] - a[0], b[1] - a[1]; L2 = vx * vx + vy * vy or 1e-9
        t = max(0.0, min(1.0, ((x - a[0]) * vx + (y - a[1]) * vy) / L2))
        qx, qy = a[0] + vx * t, a[1] + vy * t; d = math.hypot(x - qx, y - qy)
        if d < best: best, bs, sg = d, a[4] + (b[4] - a[4]) * t, 1.0 if (x - qx) * a[2] + (y - qy) * a[3] >= 0 else -1.0
    return best * sg, bs

def slope_piece(name, hc, ctrl, box, seed, run=1.6, runs=0.9, scree=False, front_poly=(), **meta):
    """A level's edge as a slope: turf falling from the crest (through ctrl) to under the lawn over `run`, the run
    swelling and narrowing along the crest by up to `runs` (fixed at both ends, so slopes join). box: the heightfield's
    extent (x0, y0, x1, y1), the top behind the crest included (the level's lawn covers it).
    scree: the middle of the fall loose stone instead of turf."""
    cv, total = crest_curve(ctrl); wn = wob(seed, runs, (1, 2, 3)); top = hc + TURF; bm_ = bumps(seed + 1, 0.05, 1.3)
    def hf(x, y):
        d, sv = sdist(cv, x, y); rn = run + abs(wn(sv / total)) * 1.0 + wn(sv / total) * 0.4
        if d <= 0: return top
        t = d / rn
        return top - (top + 0.30) * (t * t * (3 - 2 * t) if t < 1 else 1.0 + (t - 1) * 0.3) + bm_(x, y) * min(t, 1 - min(t, 1)) * 2
    def mat(x, y, z, slope):
        if scree:
            d, sv = sdist(cv, x, y)
            if 0.15 < d < (run + 0.5) * 0.9 and z > 0.0: return 'stone.209'
        return 'grass.202'
    x0, y0, x1, y1 = box
    parts = heightfield(x0, y0, x1, y1, 0.25, hf, mat)
    rnd = random.Random(seed + 7)
    n = int(total * (4.0 if scree else 0.8))
    for k in range(n):                                                     # stones on the fall (many, for scree)
        sv = rnd.uniform(0.6, total - 0.6); c = at_s(cv, sv); d = rnd.uniform(0.2, run * 1.1)
        x, y = c[0] + c[2] * d, c[1] + c[3] * d; z = hf(x, y)
        if z < -0.05: continue
        if scree:
            w = rnd.uniform(0.10, 0.22) * (1 + d / run)                        # sorted: bigger stones roll further
            parts.append(round_stone(x, y, z - w * 0.4, w, w * 0.8, w * 0.8, seed * 31 + k, mat='stone.216' if rnd.random() < 0.6 else 'stone.217'))
        elif rnd.random() < 0.6: parts += oc_plant('g', x, y, z - 0.03, rnd.uniform(0.16, 0.24), seed * 37 + k)
        else: parts.append(round_stone(x, y, z - 0.12, 0.20, 0.16, 0.26, seed * 41 + k, mat='stone.216'))
    cut = [(c[0], c[1]) for c in cv[::5]] + [cv[-1][:2]] + list(front_poly)
    return land_piece(name, parts, lawn_cut=[cut_reg(cut, hc)], **meta)

# ---------------------------------------------------------------- scree fans
def scree_fan(name, seed, w=2.2, apex=1.5, reach=2.4, **meta):
    bm_ = bumps(seed, 0.05, 0.9)
    """A fan of fallen stone against a cliff's foot: its apex up in a gully of the face, spreading out over the
    ground below; the stones grade from grit at the top to boulders at the toe."""
    def hf(x, y):
        u = x / w; r = math.hypot(u * reach, y) / reach
        if y < -0.2: return -0.3
        return (apex + 0.3) * max(0.0, 1 - r) ** 1.8 - 0.3 - max(0.0, abs(u) - 1) * 0.4 + bm_(x, y) * min(1.0, r * 3)
    parts = heightfield(-w - 0.4, -0.2, w + 0.4, reach + 0.3, 0.2, hf, lambda x, y, z, sl: 'stone.209')
    rnd = random.Random(seed)
    for k in range(60):
        a = rnd.uniform(-1, 1); t = rnd.random() ** 0.7
        x, y = a * w * t, t * reach * (1 - abs(a) * 0.3); z = hf(x, y)
        if z < -0.06: continue
        r = 0.05 + 0.20 * t ** 1.5
        parts.append(round_stone(x, y, z - r * 0.4, r, r * 0.8, r * 0.85, seed * 7 + k, mat='stone.216' if rnd.random() < 0.6 else 'stone.217'))
    return land_piece(name, parts, **meta)

# ---------------------------------------------------------------- hills
def hill(name, blobs_, fx, fy, step=0.25, seed=1, rocks=(), dress=(), **meta):
    """A hill over a footprint fx x fy round the origin: the smooth max of hand-placed blobs, with low bumps; a few
    stones crop out, rough grass in clumps over the slopes."""
    bf = [blob(*b, seed=seed + k) for k, b in enumerate(blobs_)]
    bm_ = bumps(seed + 50)
    def hf(x, y):
        h = bf[0](x, y)
        for f in bf[1:]: h = smax(h, f(x, y))
        return h + bm_(x, y) * smoothstep(-0.1, 0.5, h)
    parts = heightfield(-fx / 2, -fy / 2, fx / 2, fy / 2, step, hf)
    for k, (x, y, r, h) in enumerate(rocks):                       # rock breaking through the turf, a tuft at its foot
        z = hf(x, y); parts.append(round_stone(x, y, z - h * 0.5, r, r * 0.8, h, seed * 13 + k, mat='stone.216'))
        parts += oc_plant('g', x + r * 0.9, y + r * 0.5, hf(x + r * 0.9, y + r * 0.5) - 0.02, 0.22, seed * 17 + k)
    rnd = random.Random(seed + 90)
    for k in range(int(fx * fy / 8)):                                # clumps of rough grass over the slopes
        x, y = rnd.uniform(-fx / 2, fx / 2), rnd.uniform(-fy / 2, fy / 2); z = hf(x, y)
        if z > 0.15: parts += oc_plant('g', x, y, z - 0.03, rnd.uniform(0.16, 0.26), seed * 19 + k)
    top = max(hf(x * 0.25, y * 0.25) for x in range(int(-fx * 2), int(fx * 2)) for y in range(int(-fy * 2), int(fy * 2)))
    return land_piece(name, parts + list(dress), top=round(top, 2), **meta), hf

# ---------------------------------------------------------------- the pieces
REACH = {   # hand-placed crests for the 3-cell reaches: (y at x) between the straight ends; +y out over the drop
    'a': [(-2.2, 0.35), (-1.3, 0.75), (-0.5, 0.25), (0.2, -0.65), (0.9, -0.85), (1.6, -0.30), (2.3, 0.45)],
    'b': [(-2.4, -0.30), (-1.7, -0.80), (-0.9, -0.45), (-0.2, 0.40), (0.6, 0.90), (1.5, 0.55), (2.3, -0.15)],
    'c': [(-2.3, 0.50), (-1.5, 0.20), (-0.8, -0.55), (0.0, -0.40), (0.7, 0.30), (1.4, 0.80), (2.3, 0.30)],
}
SPAN = {'a': [(-0.25, 0.30), (0.35, 0.15)], 'b': [(-0.30, -0.25), (0.30, -0.10)]}
def sd(*k): return zlib.crc32('/'.join(map(str, k)).encode()) % 997       # a seed that is the same on every run

def land():
    P = []
    for hc, tag in ((1.20, 'h12'), (2.40, 'h24'), (3.60, 'h36')):
        for kind, vs in (('rock', 'ab'), ('earth', 'a')):
            base = f'cliff_{kind}_{tag}'
            for v in vs:
                key = {'h12': 'a', 'h24': 'b', 'h36': 'c'}[tag] if v == 'a' else 'a' if tag != 'h12' else 'c'
                P.append(cliff_reach(f'{base}_reach_{v}', kind, hc, REACH[key] if kind == 'rock' else REACH[{'h12': 'b', 'h24': 'c', 'h36': 'a'}[tag]],
                                     sd(base, v))[0])
            P.append(cliff_reach(f'{base}_a', kind, hc, SPAN['a' if kind == 'rock' else 'b'], sd(base, 'span'), L=2.5)[0])
            P.append(cliff_corner(f'{base}_corner_out_a', kind, hc, 'out', sd(base, 'out'))[0])
            P.append(cliff_corner(f'{base}_corner_in_a', kind, hc, 'in', sd(base, 'in'))[0])
    # details
    P.append(cliff_cave('cliff_rock_h24_cave_a', 2.40, 211))
    cv, total = crest_curve(ends_ctrl(2.5, SPAN['a']))
    P.append(cliff_reach('cliff_rock_h24_ivy_a', 'rock', 2.40, SPAN['a'], 223, L=2.5, extra=ivy_seam(cv, total * 0.45, 2.40, FACE['rock']['lean'] * 2.40, 229))[0])
    P.append(cliff_reach('cliff_rock_h36_ledge_a', 'rock', 3.60, REACH['b'], 233, face_kw=dict(shelf=(1.20, 0.75)))[0])
    P.append(cliff_ramp('cliff_rock_h12_ramp_a', 1.20, 241, 7.5, 4.2))
    P.append(cliff_ramp('cliff_rock_h24_ramp_a', 2.40, 251, 10.0, 6.4))
    # where a cliff stops: against masonry (a pier), or giving way to a grassy slope
    for hc, tag in ((1.20, 'h12'), (2.40, 'h24'), (3.60, 'h36')):
        for kind in ('rock', 'earth'):
            P.append(cliff_wall_end(f'cliff_{kind}_{tag}_wall_end_a', kind, hc, sd('wall_end', kind, tag)))
    for kind in ('rock', 'earth'):
        P.append(cliff_slope_end(f'cliff_{kind}_h12_slope_end_a', kind, sd('slope_end', kind)))
    # slopes: a level's edge as a grassy fall, and as scree
    for v, key in (('a', 'a'), ('b', 'c')):
        pts = [(x, y * 0.8) for x, y in REACH[key]]
        P.append(slope_piece(f'hill_slope_h12_reach_{v}', 1.20, ends_ctrl(7.5, pts), (-3.75, -1.25, 3.75, 3.6), 300 + ord(v),
                             front_poly=[(3.75, 1.4), (-3.75, 1.4)]))
    P.append(slope_piece('hill_slope_h12_scree_a', 1.20, ends_ctrl(7.5, [(x, y * 0.6) for x, y in REACH['b']]), (-3.75, -1.25, 3.75, 3.6), 321, scree=True,
                         front_poly=[(3.75, 1.4), (-3.75, 1.4)]))
    co = [(-2.5, 0.0), (-2.1, 0.0), (-1.75, 0.0), (-0.95, 0.20), (-0.15, 0.35), (0.35, -0.10), (0.20, -0.95), (0.0, -1.75), (0.0, -2.1), (0.0, -2.5)]
    P.append(slope_piece('hill_slope_h12_corner_out_a', 1.20, co, (-2.5, -2.5, 3.4, 3.4), 331, front_poly=[(1.5, -2.5), (1.5, 1.5), (-2.5, 1.5)]))
    ci = [(0.0, 2.5), (0.0, 2.1), (0.0, 1.75), (-0.20, 0.95), (-0.45, 0.05), (0.05, -0.40), (0.95, -0.20), (1.75, 0.0), (2.1, 0.0), (2.5, 0.0)]
    P.append(slope_piece('hill_slope_h12_corner_in_a', 1.20, ci, (-1.25, -1.25, 2.5, 2.5), 341, front_poly=[(2.5, 2.5)]))
    # scree fans for a cliff's foot
    P.append(scree_fan('scree_fan_a', 351))
    P.append(scree_fan('scree_fan_b', 361, w=1.9, apex=2.2, reach=2.8))
    # hills on any lawn or level
    P.append(hill('hill_round_a', [(-0.4, 0.2, 4.2, 3.0, 0.3, 1.3, 0.4), (2.0, -0.9, 2.6, 2.0, -0.5, 0.8), (-2.8, -0.8, 2.0, 1.6, 0.8, 0.5)], 10.0, 7.5, seed=61,
                  rocks=[(1.2, 0.9, 0.34, 0.40), (1.6, 1.3, 0.22, 0.26), (-2.1, 1.6, 0.26, 0.30), (2.6, -1.4, 0.30, 0.34)])[0])
    P.append(hill('hill_long_a', [(-2.6, 0.3, 4.0, 2.2, 0.15, 0.9, 0.35, 0.16, 1.4), (2.4, -0.3, 4.2, 2.4, -0.10, 1.1, 0.35, 0.14, 1.4)], 15.0, 7.5, seed=71,
                  rocks=[(-4.2, 1.0, 0.28, 0.30)])[0])
    P.append(hill('hill_knoll_a', [(0.0, 0.0, 2.8, 2.5, 0.6, 0.8, 0.30)], 7.5, 7.5, seed=81,
                  rocks=[(0.3, -0.2, 0.55, 0.70), (-0.4, 0.3, 0.40, 0.55), (0.8, 0.5, 0.30, 0.40), (-0.9, -0.6, 0.26, 0.30)])[0])
    P.append(hill('hill_twin_a', [(-2.0, -0.6, 3.2, 2.6, 0.5, 1.5, 0.4), (2.2, 0.8, 3.0, 2.4, -0.3, 1.1, 0.4), (0.2, 0.0, 2.0, 1.8, 0.0, 0.7)], 12.5, 10.0, seed=91,
                  rocks=[(-2.4, -0.3, 0.30, 0.34)])[0])
    return P

_EDGE = 'the edge line at the lower ground; the upper level on +Z, the face toward -Z'
def land_meta():
    notes = {}
    walk = {'rock': 'stratified granite in broad tiers', 'earth': 'an earth bank in broad steps, stones bedded in it'}
    for hc, tag in ((1.20, 'h12'), (2.40, 'h24'), (3.60, 'h36')):
        for kind in ('rock', 'earth'):
            base = f'cliff_{kind}_{tag}'; E = dict(slot='ground_edge', edge=f'cliff_{kind}', rise=hc, walkable=False, layer_y=hc)
            for v in ('a', 'b'):
                notes[f'{base}_reach_{v}'] = dict(E, size=[7.5, hc], footprint=[7.5, 3.0], open=['left', 'right'], origin=f'{_EDGE}; the upper level at y {hc:.2f}; 3 cells along X',
                    note=f'A {tag} cliff, 3 cells along: {walk[kind]}, its crest swinging out and back across the edge line and straight on it for the last 0.75 at each end, so it joins any {base}_* piece (and at h12 edge_rock_h12_* and edge_cliff_*)')
            notes[f'{base}_a'] = dict(E, size=[2.5, hc], footprint=[2.5, 2.0], open=['left', 'right'], origin=f'{_EDGE}; the upper level at y {hc:.2f}',
                note=f'One cell of the {tag} {kind} cliff, its crest bowing a little: for filling between reaches and corners')
            for t in ('out', 'in'):
                notes[f'{base}_corner_{t}_a'] = dict(E, slot='ground_edge_corner', size=[2.9, hc], footprint=[2.9, 2.9],
                    **(CORNER_OUT_G if t == 'out' else CORNER_IN_G),
                    note=f'The {tag} {kind} cliff turning a corner, legs 2.5 along both edge lines: ' + ('a rounded headland round the corner point' if t == 'out' else 'a cove drawn back behind the corner point'))
    for hc, tag in ((1.20, 'h12'), (2.40, 'h24'), (3.60, 'h36')):
        for kind in ('rock', 'earth'):
            notes[f'cliff_{kind}_{tag}_wall_end_a'] = dict(slot='ground_edge', edge=f'cliff_{kind}', rise=hc, walkable=False, layer_y=hc, size=[2.5, hc + 0.04], footprint=[2.5, 2.0],
                open=['left'], ends={'left': f'cliff_{kind}_{tag}', 'right': 'retain'}, origin=f'{_EDGE}; the upper level at y {hc:.2f}',
                note=f'The last cell of a {tag} {kind} cliff, stopping against masonry: the face from the -X end (joining any cliff_{kind}_{tag}_* piece) to a dressed pier '
                     f'at the +X end, flush with the edge line, its coping 4 cm over the level, so edge_retain_h12_* (stacked to {tag}) or the rig\'s drawn wall runs on from it. '
                     'Mirror it (scale x -1) for masonry on the -X side')
    for kind in ('rock', 'earth'):
        notes[f'cliff_{kind}_h12_slope_end_a'] = dict(slot='ground_edge', edge=f'cliff_{kind}', rise=1.20, walkable=False, layer_y=1.20, size=[2.5, 1.20], footprint=[2.5, 2.0],
            open=['left', 'right'], ends={'left': f'cliff_{kind}_h12', 'right': 'slope'}, origin=f'{_EDGE}; the upper level at y 1.20',
            note=f'One cell of an h12 edge where the {kind} cliff gives way to a grassy slope: the face at the -X end (joining cliff_{kind}_h12_* and edge_rock_h12_*), '
                 'sinking into a turf shoulder, the slope\'s end profile at the +X end (joining hill_slope_h12_*). Mirror it (scale x -1) for the slope on the -X side')
    notes.update({
        'cliff_rock_h24_cave_a': dict(slot='ground_edge', edge='cliff_rock', rise=2.40, walkable=False, size=[5.0, 2.40], footprint=[5.0, 3.0], open=['left', 'right'],
            origin=f'{_EDGE}; the upper level at y 2.40; 2 cells along X', note='Two cells of the h24 rock cliff with a cave mouth 1.4 wide and 1.7 high at its middle: dark inside (a mouth only, no interior), boulders at its jambs, a tongue of trodden earth out of it'),
        'cliff_rock_h24_ivy_a': dict(slot='ground_edge', edge='cliff_rock', rise=2.40, walkable=False, size=[2.5, 2.40], footprint=[2.5, 2.0], open=['left', 'right'], variant_of='cliff_rock_h24_a',
            origin=f'{_EDGE}; the upper level at y 2.40', note='cliff_rock_h24_a with a seam of ivy hanging from the lip two thirds of the way down the face'),
        'cliff_rock_h36_ledge_a': dict(slot='ground_edge', edge='cliff_rock', rise=3.60, walkable=False, size=[7.5, 3.60], footprint=[7.5, 3.5], open=['left', 'right'], ledge=1.08,
            origin=f'{_EDGE}; the upper level at y 3.60; 3 cells along X', note='Three cells of the h36 rock cliff with a rock shelf about 0.75 deep along it at 1.08, the face above set back: a ledge path, a perch for a lookout or a goat'),
        'cliff_rock_h12_ramp_a': dict(slot='ground_edge', edge='cliff_rock', rise=1.20, walkable=True, size=[7.5, 1.20], footprint=[7.5, 4.5], open=['left', 'right'],
            origin=f'{_EDGE}; the upper level at y 1.20; 3 cells along X', note='Three cells of the h12 rock cliff with an earth cart ramp built against it, climbing along +X from the lower ground to the top, where its head meets the level; a turf bank falls off its outer edge, kerb stones along it'),
        'cliff_rock_h24_ramp_a': dict(slot='ground_edge', edge='cliff_rock', rise=2.40, walkable=True, size=[10.0, 2.40], footprint=[10.0, 5.5], open=['left', 'right'],
            origin=f'{_EDGE}; the upper level at y 2.40; 4 cells along X', note='Four cells of the h24 rock cliff with an earth ramp climbing 2.4 along it (about 20 degrees), its head meeting the level'),
        'scree_fan_a': dict(slot='ground_decal', walkable=False, size=[5.2, 1.5], footprint=[5.2, 2.7], origin='on the edge line at a cliff\'s foot, the fan spreading on -Z', note='A fan of fallen stone at a cliff\'s foot, grit at the top grading to boulders at its toe; set it under a gully of an h12 or h24 face'),
        'scree_fan_b': dict(slot='ground_decal', walkable=False, size=[4.0, 2.4], footprint=[4.0, 2.3], origin='on the edge line at a cliff\'s foot, the fan spreading on -Z', variant_of='scree_fan_a', note='A narrower, steeper fan, its apex 2.4 up: for an h24 or h36 face'),
    })
    SL = dict(slot='ground_edge', edge='slope', rise=1.20, walkable=True, layer_y=1.20)
    for v in 'ab':
        notes[f'hill_slope_h12_reach_{v}'] = dict(SL, size=[7.5, 1.20], footprint=[7.5, 4.8], open=['left', 'right'], origin=f'{_EDGE}; the upper level at y 1.20; 3 cells along X',
            note='A level\'s edge 1.20 high as a grassy slope, 3 cells along: the crest wandering across the edge line, the fall widening and narrowing (1.6-3.0 out), clumps of rough grass and a stone or two on it; the crest on the line and the fall 1.6 at both ends, so slopes join')
    notes['hill_slope_h12_scree_a'] = dict(SL, size=[7.5, 1.20], footprint=[7.5, 4.8], open=['left', 'right'], variant_of='hill_slope_h12_reach_a', origin=f'{_EDGE}; the upper level at y 1.20; 3 cells along X',
        note='The slope as scree: loose stone down the middle of the fall, the stones bigger toward its foot, turf at the crest and the toe')
    notes['hill_slope_h12_corner_out_a'] = dict(SL, slot='ground_edge_corner', size=[3.4, 1.20], footprint=[5.9, 5.9], **CORNER_OUT_G, note='The slope round an outer corner: a rounded shoulder')
    notes['hill_slope_h12_corner_in_a'] = dict(SL, slot='ground_edge_corner', size=[3.0, 1.20], footprint=[3.75, 3.75], **CORNER_IN_G, note='The slope round an inner corner: a hollow')
    H_ = dict(slot='hill', walkable=True, origin='centre of its footprint, at the ground it stands on (the lawn, or a raised level at its height)')
    notes.update({
        'hill_round_a': dict(H_, size=[10.0, 1.3], footprint=[10.0, 7.5], note='A rounded hill, 4 x 3 cells, with two lower shoulders; stones crop out of its flank'),
        'hill_long_a': dict(H_, size=[15.0, 1.1], footprint=[15.0, 7.5], note='A long low ridge, 6 x 3 cells, two broad flat-topped swells'),
        'hill_knoll_a': dict(H_, size=[7.5, 0.9], footprint=[7.5, 7.5], note='A small knoll, 3 x 3 cells, rock breaking through its crown: a spot for a cairn, a lookout or a lone tree'),
        'hill_twin_a': dict(H_, size=[12.5, 1.5], footprint=[12.5, 10.0], note='A hill with two summits and a saddle between, 5 x 4 cells'),
    })
    for n, mm in LAND_META.items():
        m = dict(notes[n], **{k: v for k, v in mm.items() if v is not None})
        m.pop('layer_y', None)
        if m.get('slot') == 'hill': m['size'] = [m['size'][0], m.pop('top', m['size'][1])]
        META['pieces'][n] = m
