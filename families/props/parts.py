"""Hull parts for hand-built props: turned solids, open rings, convex hulls and square-ended rods,
on top of the shared box / pxy / ext / beam parts.
Used by families/props/build.py and families/attachments/build.py. A candidate for shared/kitlib.

A hull part is ('hull', material, [points], grain): the convex hull of points placed by hand.
Every hull is convex, so its faces are turned outward by construction.
"""
from kitlib import *
def ang(i, n, rot=None):
    return math.radians((180.0 / n if rot is None else rot) + 360.0 * i / n)

def lathe(mat, prof, n=8, axis='z', c=(0, 0, 0), sx=1.0, sy=1.0, rot=None, grain=3, lean=(0, 0)):
    """A turned solid: rings of radius r at heights h along axis, prof = [(h, r), ...] with a
    convex profile. sx, sy squash the section; lean shifts each ring by h * lean (a slumped sack)."""
    pts = []
    for h, r in prof:
        for i in range(n):
            a = ang(i, n, rot); u, v = r * math.cos(a) * sx, r * math.sin(a) * sy
            if axis == 'z': pts.append((c[0] + u + h * lean[0], c[1] + v + h * lean[1], c[2] + h))
            elif axis == 'x': pts.append((c[0] + h, c[1] + u, c[2] + v))
            else: pts.append((c[0] + u, c[1] + h, c[2] + v))
    return ('hull', mat, pts, grain)

def ring(mat, prof, t, n=8, axis='z', c=(0, 0, 0), rot=None, grain=3, tops=None):
    """An open-topped wall (staves, a rim, a hoop): n convex segments between the profile and the
    profile pulled in by t. tops: per-segment top height (a broken barrel's staves)."""
    out = []
    for i in range(n):
        a0, a1 = ang(i - 0.5, n, rot), ang(i + 0.5, n, rot)
        pr = prof
        if tops:
            top = tops[i]; pr = [(h, r) for h, r in prof if h < top]
            h0, r0 = [(h, r) for h, r in prof if h < top][-1]; h1, r1 = next((h, r) for h, r in prof if h >= top)
            pr = pr + [(top, r0 + (r1 - r0) * (top - h0) / (h1 - h0))]
        pts = []
        for h, r in pr:
            for a in (a0, a1):
                for rr in (r, r - t):
                    u, v = rr * math.cos(a), rr * math.sin(a)
                    if axis == 'z': pts.append((c[0] + u, c[1] + v, c[2] + h))
                    elif axis == 'x': pts.append((c[0] + h, c[1] + u, c[2] + v))
                    else: pts.append((c[0] + u, c[1] + h, c[2] + v))
        out.append(('hull', mat, pts, grain))
    return out

def hull(mat, pts, grain=0): return ('hull', mat, pts, grain)

def rod(mat, a, b, w, d, plane='x', grain=None):
    """A square-ended timber from centre-line point a to b, w across in its plane and spanning d
    (lo, hi) in depth. plane 'x': a, b are (x, z), depth in y; plane 'y': a, b are (y, z), depth in x.
    (The shared beam cuts its ends plumb, which stretches a shallow beam far past its ends.)"""
    (au, az), (bu, bz) = a, b
    L = math.hypot(bu - au, bz - az); nu, nz = -(bz - az) / L * w / 2, (bu - au) / L * w / 2
    pts = []
    for u, z in ((au + nu, az + nz), (au - nu, az - nz), (bu + nu, bz + nz), (bu - nu, bz - nz)):
        for dd in d: pts.append((u, dd, z) if plane == 'x' else (dd, u, z))
    if grain is None: grain = 1 if (plane == 'x' and abs(bu - au) > abs(bz - az)) else (2 if abs(bu - au) > abs(bz - az) else 3)
    return hull(mat, pts, grain)

def add_hulls(ob, hulls):
    me = ob.data
    names = [m.name for m in me.materials]
    for _, mname, _, _ in hulls:
        if mname not in names: me.materials.append(material(mname)); names.append(mname)
    bm = bmesh.new(); bm.from_mesh(me)
    gl = bm.faces.layers.int.get('grain') or bm.faces.layers.int.new('grain')
    for _, mname, pts, grain in hulls:
        tb = bmesh.new()
        bmesh.ops.convex_hull(tb, input=[tb.verts.new(p) for p in pts])
        for v in [v for v in tb.verts if not v.link_faces]: tb.verts.remove(v)
        bmesh.ops.dissolve_limit(tb, angle_limit=0.001, verts=tb.verts[:], edges=tb.edges[:])
        if len(tb.faces) < 4: tb.free(); continue        # coplanar points: no solid to make
        vm = {v: bm.verts.new(v.co) for v in tb.verts}
        made = []
        for f in tb.faces:
            nf = bm.faces.new([vm[v] for v in f.verts]); nf.material_index = names.index(mname); nf[gl] = grain; made.append(nf)
        tb.free()
        orient_out(made)
    bm.normal_update(); planar_uvs(bm, names); bm.to_mesh(me); bm.free()

def make(name, parts, meta):
    """A piece from shared parts and hulls; records its measured size and footprint in meta['pieces'][name]."""
    ob = piece(name, [p for p in parts if p[0] != 'hull'])
    hs = [p for p in parts if p[0] == 'hull']
    if hs: add_hulls(ob, hs)
    vs = [v.co for v in ob.data.vertices]
    x0, x1 = min(v.x for v in vs), max(v.x for v in vs); y0, y1 = min(v.y for v in vs), max(v.y for v in vs)
    z0, z1 = min(v.z for v in vs), max(v.z for v in vs)
    m = meta['pieces'].setdefault(name, {})
    m['size'] = [round(x1 - x0, 2), round(z1 - min(z0, 0.0), 2)]   # [width, height]: the full height for a piece hung below its origin
    m['footprint'] = [round(x1 - x0, 2), round(y1 - y0, 2)]
    return ob

def shift(parts, dx=0.0, dy=0.0, dz=0.0):
    """Move a list of parts (boxes and hulls) by (dx, dy, dz): goods placed on a counter or in a cart."""
    out = []
    for p in parts:
        if p[0] == 'hull': out.append(('hull', p[1], [(x + dx, y + dy, z + dz) for x, y, z in p[2]], p[3]))
        elif p[0] == 'pxy': out.append(('pxy', p[1], [(x + dx, y + dy) for x, y in p[2]], p[3] + dz, p[4]))
        elif p[0] in ('beam', 'beam_y', 'ext', 'pxz'): raise ValueError('shift: box and hull parts only')
        else: out.append((p[0], (p[1][0] + dx, p[1][1] + dy, p[1][2] + dz), (p[2][0] + dx, p[2][1] + dy, p[2][2] + dz), p[3]))
    return out

def bumps(mat, spots, r=0.07):
    """Produce heaped above a fill: small round lumps (each 0.14 across) at (x, y, z)."""
    return [lathe(mat, [(0, r * 0.7), (r * 0.6, r), (r * 1.3, r * 0.6)], 6, c=(x, y, z), grain=0) for x, y, z in spots]
