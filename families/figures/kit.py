"""The figures family's part kit: rig48's garment and item kits (new-game tools/art/rig48/geom/kit.mjs, items.mjs) as low-poly
skinned meshes. Pure Python (no bpy), in rig48 body space (x the figure's right, y up, z forward, model units).

rig48 draws each frame as signed-distance parts built on that frame's posed joints. Here each part is built once, on the
rest pose's joints, as a handful of facets, and skinned to the bone it rides (a thigh tube to the thigh, a pauldron to the
upper arm), so posing the skeleton puts every part where rig48 would build it. Parts that span two bones (a robe's hem
following both legs, the neck) blend between them.

A part's colour is a palette entry (ramp, step): a material in a look names its ramp steps dark to light, and the part is
painted the step rig48 lights it with most (the third of four). The renderer's light does the shading.
"""
import math
from rig import add, sub, mul, dot, cross, length, norm, lerp, rotU, rotR, rotF, DEG, across, shield_normal

# ---------------------------------------------------------------- palette: new-game names -> kit ramps
# new-game's palette (tools/art/palette.mjs) onto world-kit's ramps (rig/src/palette.ts). The class ramps keep their own
# names: they are the kit's figure ramps, copied exactly. (kit ramp, step offset)
NG = {'stone': ('steel', 0), 'earth': ('dirt', 0), 'moss': ('grass', 0), 'tide': ('shallows', 0), 'ember': ('red', 0),
      'sun': ('gold', 1), 'hex': ('purple', 0), 'flame': ('autumn', 2), 'skin': ('skin', 1), 'iconbg': ('ink', 0)}
CLASSES = ['vanguard', 'lancer', 'wraith', 'mystic', 'warden', 'bard', 'arcanist', 'lumen', 'invoker', 'ebbkeeper']

def entry(name):
    """'stone2' -> ('steel', 2); 'ink1' -> ('ink', 2); 'bone' -> ('bone', 4); 'vanguard3' -> ('vanguard', 3)"""
    i = len(name)
    while i and name[i - 1].isdigit(): i -= 1
    ramp, step = name[:i], int(name[i:]) if i < len(name) else 0
    if ramp == 'bone': return ('bone', 4)
    if ramp == 'ink': return ('ink', 0 if step == 0 else 2)
    if ramp in CLASSES: return (ramp, step)
    if ramp in NG:
        r, off = NG[ramp]
        return (r, max(0, min(4, step + off)))
    from palette import ATLAS
    if ramp in ATLAS: return (ramp, max(0, min(4, step)))   # a kit ramp by its own name (the town's dyes, straw)
    raise ValueError(f'no kit ramp for new-game colour {name!r}')

# ---------------------------------------------------------------- mesh
class Mesh:
    """verts [pos], weights [{bone: w}], faces [(vert indices, (ramp, step))], all in rig space"""
    def __init__(self):
        self.v, self.w, self.f = [], [], []
    def vert(self, p, w):
        self.v.append(list(p)); self.w.append(dict(w)); return len(self.v) - 1
    def face(self, idx, col, out=None):
        """add a face; out: a point it must face away from (winding fixed to suit), or a direction it must face"""
        if out is not None and len(idx) >= 3:
            pts = [self.v[i] for i in idx]
            n = [0, 0, 0]
            for i in range(len(pts)):   # Newell
                a, b = pts[i], pts[(i + 1) % len(pts)]
                n = add(n, [(a[1] - b[1]) * (a[2] + b[2]), (a[2] - b[2]) * (a[0] + b[0]), (a[0] - b[0]) * (a[1] + b[1])])
            c = mul([sum(p[k] for p in pts) for k in range(3)], 1 / len(pts))
            d = sub(c, out[1]) if out[0] == 'from' else out[1]
            if dot(n, d) < 0: idx = idx[::-1]
        self.f.append((list(idx), col))

def _wfun(w):
    return w if callable(w) else (lambda p: w)

def ring_axes(d, ref):
    f = sub(ref, mul(d, dot(ref, d)))
    if length(f) < 1e-4:
        f = sub([0, 0, 1], mul(d, d[2])) if abs(d[2]) < 0.9 else sub([1, 0, 0], mul(d, d[0]))
    f = norm(f); x = norm(cross(f, d))
    return x, f

def _r2(r): return (r, r) if isinstance(r, (int, float)) else (r[0], r[1])

def tube(M, a, b, r0, r1, col, w, ref=(0, 0, 1), sides=8, bands=1, matFn=None, phase=None):
    """a faceted tube from a to b, elliptical radii r = rx | [rx, rf] (rf along ref), closed flat ends.
    matFn(t, al, n) -> colour overrides per facet (t along the tube, al the angle from ref, n its normal)."""
    d = sub(b, a)
    if length(d) < 1e-5: return
    d = norm(d); x, f = ring_axes(d, list(ref)); W = _wfun(w)
    (ax0, af0), (ax1, af1) = _r2(r0), _r2(r1)
    ph = (math.pi / sides) if phase is None else phase   # a flat facet faces forward, as rig48's faceting does
    rings = []
    for i in range(bands + 1):
        t = i / bands; c = lerp(a, b, t); rx = ax0 + (ax1 - ax0) * t; rf = af0 + (af1 - af0) * t
        ring = []
        for j in range(sides):
            al = ph + 2 * math.pi * j / sides
            p = add(c, add(mul(x, math.sin(al) * rx), mul(f, math.cos(al) * rf)))
            ring.append(M.vert(p, W(p)))
        rings.append(ring)
    for i in range(bands):
        for j in range(sides):
            q = [rings[i][j], rings[i][(j + 1) % sides], rings[i + 1][(j + 1) % sides], rings[i + 1][j]]
            c0 = lerp(a, b, (i + 0.5) / bands)
            colr = col
            if matFn:
                al = ph + 2 * math.pi * (j + 0.5) / sides
                n = norm(add(mul(x, math.sin(al)), mul(f, math.cos(al))))
                colr = matFn((i + 0.5) / bands, al, n) or col
            M.face(q, colr, ('from', c0))
    M.face(rings[0][:], col, ('dir', mul(d, -1)))
    M.face(rings[-1][:], col, ('dir', d))

def ellip(M, c, r, axes, col, w, lon=8, lat=6, cut=None, shell=None, matFn=None):
    """an ellipsoid at c with radii r = [rx, ry, rz] along axes (ax, ay, az); cut(pu) keeps the facets whose centre
    (in unit-sphere coordinates) passes, and a cut part is a shell `shell` thick (default 0.25) so it stays solid."""
    ax, ay, az = axes; W = _wfun(w); rx, ry, rz = r
    def at(u, v, k=1.0):
        # u around (0 = forward, +x to the right), v from the bottom pole (0) to the top (pi)
        s = math.sin(v); pu = [s * math.sin(u), -math.cos(v), s * math.cos(u)]
        p = add(c, add(mul(ax, pu[0] * rx * k), add(mul(ay, pu[1] * ry * k), mul(az, pu[2] * rz * k))))
        return p, pu
    def build(k, flip):
        grid = {}
        def V(i, j):
            if (i, j) not in grid:
                p, _ = at(2 * math.pi * j / lon + math.pi / lon, math.pi * i / lat, k)
                grid[(i, j)] = M.vert(p, W(p))
            return grid[(i, j)]
        made = 0
        for i in range(lat):
            for j in range(lon):
                uc, vc = 2 * math.pi * (j + 0.5) / lon + math.pi / lon, math.pi * (i + 0.5) / lat
                _, pu = at(uc, vc)
                if cut and not cut(pu): continue
                if i == 0: q = [V(0, 0), V(1, (j + 1) % lon), V(1, j)]
                elif i == lat - 1: q = [V(i, j), V(i, (j + 1) % lon), V(lat, 0)]
                else: q = [V(i, j), V(i, (j + 1) % lon), V(i + 1, (j + 1) % lon), V(i + 1, j)]
                colr = (matFn(pu) or col) if matFn else col
                pts = [M.v[x] for x in q]
                cc = mul([sum(p[k2] for p in pts) for k2 in range(3)], 1 / len(pts))
                M.face(q, colr, ('dir', sub(c, cc)) if flip else ('from', c))
                made += 1
        return made
    build(1.0, False)
    if cut:
        th = shell if shell else 0.25
        build(max(0.3, 1 - th / max(0.5, min(r))), True)

def plate(M, c, sr, su, sn, hw, hh, fn, col_back, w, thick=0.4, rows=None, two_sided=True):
    """rig48's plate: a flat shape in the plane (sr, su) at c, its outline wherever fn(x, y) is not None; fn returns the
    colour of the face there. Built as rows of trapezoids whose ends follow the outline, thick along sn."""
    W = _wfun(w); rows = rows or max(3, min(12, int(round(2 * hh / 0.8))))
    def extent(y):
        xs = [(-hw + 2 * hw * i / 48) for i in range(49)]
        hit = [x for x in xs if fn(x, y) is not None]
        return (min(hit), max(hit)) if hit else None
    ys = [-hh + 2 * hh * k / rows for k in range(rows + 1)]
    ex = [extent(y) for y in ys]
    # a boundary with no extent pinches the band to the point nearest the shape
    for k in range(len(ys)):
        if ex[k] is None:
            nb = [ex[j] for j in (k - 1, k + 1) if 0 <= j < len(ys) and ex[j] is not None and not isinstance(ex[j][0], str)]
            if nb: m = (nb[0][0] + nb[0][1]) / 2; ex[k] = ('pinch', m)
    def P(x, y, s): return add(c, add(mul(sr, x), add(mul(su, y), mul(sn, s * thick / 2))))
    for k in range(rows):
        e0, e1 = ex[k], ex[k + 1]
        if e0 is None or e1 is None or (isinstance(e0[0], str) and isinstance(e1[0], str)): continue
        lo0, hi0 = (e0[1], e0[1]) if isinstance(e0[0], str) else e0
        lo1, hi1 = (e1[1], e1[1]) if isinstance(e1[0], str) else e1
        ym = (ys[k] + ys[k + 1]) / 2; mlo, mhi = (lo0 + lo1) / 2, (hi0 + hi1) / 2
        # material runs across the band at its middle
        runs, prev, start = [], None, 0.0
        N = 16
        for i in range(N + 1):
            u = i / N; x = mlo + (mhi - mlo) * u
            m = fn(x, ym) if i < N else None
            if i == N or (m is not None and m != prev and prev is not None):
                if prev is not None: runs.append((start, u if i < N else 1.0, prev))
                start = u
            if m is not None: prev = m if i < N else prev
        if not runs: runs = [(0.0, 1.0, fn((mlo + mhi) / 2, ym) or col_back)]
        for s in (1, -1):
            for (u0, u1, m) in runs:
                xa0, xb0 = lo0 + (hi0 - lo0) * u0, lo0 + (hi0 - lo0) * u1
                xa1, xb1 = lo1 + (hi1 - lo1) * u0, lo1 + (hi1 - lo1) * u1
                pts = [P(xa0, ys[k], s), P(xb0, ys[k], s), P(xb1, ys[k + 1], s), P(xa1, ys[k + 1], s)]
                idx = [M.vert(p, W(p)) for p in pts]
                M.face(idx, m if (s > 0 or not two_sided or col_back is None) else col_back, ('dir', mul(sn, s)))
        # the band's two side walls
        for (x0, x1, side) in ((lo0, lo1, -1), (hi0, hi1, 1)):
            pts = [P(x0, ys[k], 1), P(x1, ys[k + 1], 1), P(x1, ys[k + 1], -1), P(x0, ys[k], -1)]
            idx = [M.vert(p, W(p)) for p in pts]
            M.face(idx, runs[0][2] if side < 0 else runs[-1][2], ('dir', mul(sr, side)))
    # caps on the first and last bands that exist
    for k, side in ((0, -1), (rows, 1)):
        e = ex[k]
        if e is None or isinstance(e[0], str): continue
        lo, hi = e
        pts = [P(lo, ys[k], 1), P(hi, ys[k], 1), P(hi, ys[k], -1), P(lo, ys[k], -1)]
        idx = [M.vert(p, W(p)) for p in pts]
        M.face(idx, fn((lo + hi) / 2, ys[k] - side * 0.01) or col_back, ('dir', mul(su, side)))

def frustum(M, top, bot, r, f, col, w, sides=12, rings=2, fold=None, hem=None, matFn=None, center=None):
    """rig48's skirt: a closed ring-to-ring shell from top {c, rx, rf} to bot, r and f its side and forward axes;
    fold(al, t) pushes the surface out, hem(al) scales the bottom ring; matFn(al, t) colours a facet."""
    grid = []
    for i in range(rings + 1):
        t = i / rings; cc = lerp(top['c'], bot['c'], t)
        rx = top['rx'] + (bot['rx'] - top['rx']) * t; rf = top['rf'] + (bot['rf'] - top['rf']) * t
        ring = []
        for j in range(sides):
            al = 2 * math.pi * j / sides
            k = 1 + (fold(al, t) if fold else 0) * 0.12
            if hem and i == rings: k *= hem(al)
            p = add(cc, add(mul(r, math.sin(al) * rx * k), mul(f, math.cos(al) * rf * k)))
            if hem and i == rings: p = add(p, [0, (1 - hem(al)) * 1.5, 0])
            ring.append(M.vert(p, w(p, al, t) if callable(w) else w))
        grid.append((ring, cc))
    for i in range(rings):
        for j in range(sides):
            q = [grid[i][0][j], grid[i][0][(j + 1) % sides], grid[i + 1][0][(j + 1) % sides], grid[i + 1][0][j]]
            al = 2 * math.pi * (j + 0.5) / sides; t = (i + 0.5) / rings
            cc = lerp(grid[i][1], grid[i + 1][1], 0.5)
            M.face(q, (matFn(al, t) or col) if matFn else col, ('from', cc))
    M.face(grid[0][0][:], col, ('dir', sub(grid[0][1], grid[1][1])))
    M.face(grid[-1][0][:], col, ('dir', sub(grid[-1][1], grid[0][1])))
