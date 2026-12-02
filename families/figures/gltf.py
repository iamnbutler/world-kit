"""A small glTF 2.0 (GLB) writer for the figures: a skinned mesh on the humanoid skeleton, and actions on it.

Blender's exporter computes a skeleton's joint transforms, inverse bind matrices and animation values in single precision,
and those last bits differ between machines (arm64 and x86 round them differently), so a figure built on a Mac didn't match
CI's build. Here everything that lands in the file is computed in double precision from rig.py's frames and rounded, so the
same sources give the same bytes everywhere. Pure Python; no bpy.

Frames: rig48's body space is x the figure's right, y up, z forward. glTF is Y up with the figure facing +Z, so a rig point
(x, y, z) is (-x, y, z) in glTF (the figure's right is -X). Each joint keeps its bone's axes: Y along the bone (as Blender's
bones run, and as its exporter writes them), Z its roll axis, X = Y x Z.
"""
import json, math, struct

R = 6   # decimals every number is rounded to

def rnd(v): return round(v, R) + 0.0

def G(v): return [-v[0], v[1], v[2]]
def cross(a, b): return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def norm(a):
    l = math.sqrt(dot(a, a)) or 1.0
    return [a[0] / l, a[1] / l, a[2] / l]

def frame_g(head, axes, unit):
    """a bone's world frame in glTF: (rotation columns [x, y, z], translation)"""
    y = norm(G(axes[1])); z = G(axes[2]); z = norm([z[i] - y[i] * dot(z, y) for i in range(3)]); x = cross(y, z)
    return [x, y, z], [head[0] * -unit, head[1] * unit, head[2] * unit]

def inv(f):
    (x, y, z), t = f
    # the transpose of an orthonormal rotation, and its translation brought back
    rt = [[x[0], x[1], x[2]], [y[0], y[1], y[2]], [z[0], z[1], z[2]]]   # rows = columns of R
    cols = [[rt[0][c], rt[1][c], rt[2][c]] for c in range(3)]
    return cols, [-dot(x, t), -dot(y, t), -dot(z, t)]

def mul(a, b):
    """compose frames a then b (a's space holds b): R = Ra Rb, t = Ra tb + ta"""
    (ra, ta), (rb, tb) = a, b
    def app(r, v): return [r[0][i] * v[0] + r[1][i] * v[1] + r[2][i] * v[2] for i in range(3)]
    return [app(ra, c) for c in rb], [app(ra, tb)[i] + ta[i] for i in range(3)]

def quat(r):
    """unit quaternion [x, y, z, w] of rotation columns r"""
    m00, m10, m20 = r[0]; m01, m11, m21 = r[1]; m02, m12, m22 = r[2]
    tr = m00 + m11 + m22
    if tr > 0:
        s = math.sqrt(tr + 1.0) * 2; w = 0.25 * s; x = (m21 - m12) / s; y = (m02 - m20) / s; z = (m10 - m01) / s
    elif m00 > m11 and m00 > m22:
        s = math.sqrt(1.0 + m00 - m11 - m22) * 2; w = (m21 - m12) / s; x = 0.25 * s; y = (m01 + m10) / s; z = (m02 + m20) / s
    elif m11 > m22:
        s = math.sqrt(1.0 + m11 - m00 - m22) * 2; w = (m02 - m20) / s; x = (m01 + m10) / s; y = 0.25 * s; z = (m12 + m21) / s
    else:
        s = math.sqrt(1.0 + m22 - m00 - m11) * 2; w = (m10 - m01) / s; x = (m02 + m20) / s; y = (m12 + m21) / s; z = 0.25 * s
    q = [x, y, z, w]; l = math.sqrt(sum(c * c for c in q))
    return [c / l for c in q]

def local_frames(bones, F, unit):
    """{bone: local (rotation, translation)} in glTF from rig.frames() output F"""
    W = {b: frame_g(F[b][0], F[b][2], unit) for b, _ in bones}
    out = {}
    for b, p in bones:
        out[b] = W[b] if p is None else mul(inv(W[p]), W[b])
    return out, W

class GLB:
    def __init__(self):
        self.bin = bytearray(); self.doc = {'asset': {'version': '2.0', 'generator': 'world-kit figures'}, 'buffers': [],
                                            'bufferViews': [], 'accessors': []}
    def view(self, data, target=None):
        while len(self.bin) % 4: self.bin += b'\0'
        bv = {'buffer': 0, 'byteOffset': len(self.bin), 'byteLength': len(data)}
        if target: bv['target'] = target
        self.bin += data; self.doc['bufferViews'].append(bv); return len(self.doc['bufferViews']) - 1
    def acc(self, vals, typ, comp=5126, target=None, minmax=False, normalized=False):
        n = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[typ]
        fmt = {5126: 'f', 5125: 'I', 5123: 'H', 5121: 'B'}[comp]
        flat = [x for v in vals for x in (v if n > 1 else [v])]
        data = struct.pack('<' + fmt * len(flat), *flat)
        a = {'bufferView': self.view(data, target), 'componentType': comp, 'count': len(vals), 'type': typ}
        if normalized: a['normalized'] = True
        if minmax:
            cols = [[v[i] if n > 1 else v for v in vals] for i in range(n)]
            f32 = lambda x: struct.unpack('<f', struct.pack('<f', x))[0]
            a['min'] = [f32(min(c)) for c in cols]; a['max'] = [f32(max(c)) for c in cols]
        self.doc['accessors'].append(a); return len(self.doc['accessors']) - 1
    def write(self, path):
        while len(self.bin) % 4: self.bin += b'\0'
        self.doc['buffers'] = [{'byteLength': len(self.bin)}]
        js = json.dumps(self.doc, separators=(',', ':')).encode()
        while len(js) % 4: js += b' '
        out = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(self.bin))
        out += struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(self.bin), 0x004E4942) + bytes(self.bin)
        open(path, 'wb').write(out)

def write_figure(path, name, M, bones, F_rest, unit, cell_uv, palette_png, clips=None, glow=(('glow', 0),)):
    """M: kit.Mesh in rig space (None: no mesh); bones: rig.BONES; F_rest: rig.frames() at rest; clips: {name: [F per sample]}
    at 30 a second, keyed with rotations on every joint and translations on root, hips and socket_shield."""
    g = GLB(); d = g.doc
    order = [b for b, _ in bones]; idx = {b: i for i, b in enumerate(order)}
    loc, W = local_frames(bones, F_rest, unit)
    nodes = []
    for b, p in bones:
        (r, t) = loc[b]; q = quat(r)
        n = {'name': b, 'rotation': [rnd(c) for c in q], 'translation': [rnd(c) for c in t]}
        kids = [idx[c] for c, pp in bones if pp == b]
        if kids: n['children'] = kids
        nodes.append(n)
    rig_i = len(nodes); nodes.append({'name': 'rig', 'children': [idx[b] for b, p in bones if p is None]})
    d['nodes'] = nodes; d['scenes'] = [{'name': 'Scene', 'nodes': [rig_i]}]; d['scene'] = 0
    if M is not None:
        # flat-shaded: every face its own vertices; triangulated as fans (the parts' faces are convex)
        pos, nrm, uv, jnt, wgt, idx_tri = [], [], [], [], [], {0: [], 1: []}
        for face, col in M.f:
            pts = [[rnd(c) for c in [-M.v[i][0] * unit, M.v[i][1] * unit, M.v[i][2] * unit]] for i in reversed(face)]
            nn = [0.0, 0.0, 0.0]
            for i in range(len(pts)):
                a, b2 = pts[i], pts[(i + 1) % len(pts)]
                nn[0] += (a[1] - b2[1]) * (a[2] + b2[2]); nn[1] += (a[2] - b2[2]) * (a[0] + b2[0]); nn[2] += (a[0] - b2[0]) * (a[1] + b2[1])
            nn = [rnd(c) for c in norm(nn)]
            u, v = cell_uv(col); u, v = rnd(u), rnd(1 - v)
            mat = 1 if col in glow else 0
            base = len(pos)
            for k, i in enumerate(reversed(face)):
                pos.append(pts[k]); nrm.append(nn); uv.append([u, v])
                w = sorted(((x, b2) for b2, x in M.w[i].items() if x > 0), key=lambda t: (-t[0], idx[t[1]]))[:4]
                s = sum(x for x, _ in w) or 1.0
                # weights as bytes (normalised), the rounding left over on the heaviest so they sum to 255
                js = [idx[b2] for _, b2 in w] + [0] * (4 - len(w)); ws = [int(round(x / s * 255)) for x, _ in w] + [0] * (4 - len(w))
                ws[0] += 255 - sum(ws)
                jnt.append(js); wgt.append(ws)
            for k in range(1, len(face) - 1): idx_tri[mat] += [base, base + k, base + k + 1]
        a_pos = g.acc(pos, 'VEC3', target=34962, minmax=True); a_n = g.acc(nrm, 'VEC3', target=34962); a_uv = g.acc(uv, 'VEC2', target=34962)
        a_j = g.acc(jnt, 'VEC4', comp=5121, target=34962); a_w = g.acc(wgt, 'VEC4', comp=5121, target=34962, normalized=True)
        prims = []
        for mat in (0, 1):
            if not idx_tri[mat]: continue
            comp = 5123 if len(pos) < 65536 else 5125
            prims.append({'attributes': {'POSITION': a_pos, 'NORMAL': a_n, 'TEXCOORD_0': a_uv, 'JOINTS_0': a_j, 'WEIGHTS_0': a_w},
                          'indices': g.acc(idx_tri[mat], 'SCALAR', comp=comp, target=34963), 'material': mat})
        d['meshes'] = [{'name': name, 'primitives': prims}]
        img = g.view(palette_png)
        d['images'] = [{'name': 'figures_palette', 'mimeType': 'image/png', 'bufferView': img}]
        d['samplers'] = [{'magFilter': 9728, 'minFilter': 9728, 'wrapS': 33071, 'wrapT': 33071}]
        d['textures'] = [{'sampler': 0, 'source': 0}]
        d['materials'] = [{'name': 'palette', 'pbrMetallicRoughness': {'baseColorTexture': {'index': 0}, 'metallicFactor': 0.0, 'roughnessFactor': 1.0}},
                          {'name': 'glow', 'emissiveFactor': [1.0, 0.62, 0.25], 'pbrMetallicRoughness': {'baseColorFactor': [1.0, 0.62, 0.25, 1.0], 'metallicFactor': 0.0, 'roughnessFactor': 1.0}}]
        ibm = []
        for b in order:
            (r, t) = inv(W[b])
            ibm.append([rnd(c) for c in r[0] + [0.0] + r[1] + [0.0] + r[2] + [0.0] + t + [1.0]])
        d['skins'] = [{'name': 'rig', 'joints': list(range(len(order))), 'inverseBindMatrices': g.acc(ibm, 'MAT4'), 'skeleton': idx[order[0]]}]
        mi = len(nodes); nodes.append({'name': name, 'mesh': 0, 'skin': 0}); nodes[rig_i]['children'].append(mi)
    if clips:
        anims = []
        for cname, Fs in clips.items():
            times = [rnd(i / 30) for i in range(len(Fs))]
            a_t = g.acc(times, 'SCALAR', minmax=True)
            chans, samps = [], []
            per = [local_frames(bones, F, unit)[0] for F in Fs]
            for b in order:
                qs, prev = [], None
                for L in per:
                    q = quat(L[b][0])
                    if prev is not None and dot(q, prev) + q[3] * prev[3] < 0: q = [-c for c in q]   # the short way round
                    prev = q; qs.append([rnd(c) for c in q])
                samps.append({'input': a_t, 'output': g.acc(qs, 'VEC4'), 'interpolation': 'LINEAR'})
                chans.append({'sampler': len(samps) - 1, 'target': {'node': idx[b], 'path': 'rotation'}})
                if b in ('root', 'hips', 'socket_shield', 'cloth', 'hair', 'socket_nock'):
                    ts = [[rnd(c) for c in L[b][1]] for L in per]
                    samps.append({'input': a_t, 'output': g.acc(ts, 'VEC3'), 'interpolation': 'LINEAR'})
                    chans.append({'sampler': len(samps) - 1, 'target': {'node': idx[b], 'path': 'translation'}})
            anims.append({'name': cname, 'channels': chans, 'samplers': samps})
        d['animations'] = anims
    g.write(path)
