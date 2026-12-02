"""Skinned creatures for the creatures family: an armature, a mesh built from parts and skinned to it, and clips
authored as keyframes. Executed by families/creatures/build.py (imported), never on its own.

Frame (Blender, Z up; the glTF exporter turns it Y up): a creature stands on z = 0 at its origin and FACES -Y in
Blender, which is +Z in glTF. Its left is +X in Blender.

Parts are convex hulls placed by hand, as in props: ('hull', 'ramp:step', [points]). The material is the ramp and
the step (0 dark .. 4 light) picks one texel of the family's step strip for that ramp (textures/creatures/
steps_<ramp>.png, five texels in the ramp's own colours), so a creature is one material per ramp and still has
value blocks: a pale belly, dark claws. 'glow' parts are flat and emissive (eyes, embers).

Bones: [(name, head, tail, parent)], Blender coordinates. A part list per bone is skinned rigidly to that bone;
soft parts take a weight function of the vertex position (a slime's body bends between its bones).

Clips: clip(name, dur, keys, loop=True, beats=None), keys = [(t, {bone: pose})], pose = {'r': (x, y, z) degrees,
't': (x, y, z), 's': k or (x, y, z)}. Rotations and moves are in the ARMATURE's axes (X left, -Y forward, Z up),
about the bone's head, compounding down the chain: 'r': (20, 0, 0) on a neck turns the head nose-down by 20°
(+X turns -Y toward -Z), whatever the bone's own roll. A bone not keyed in a clip is keyed at rest at its start
and end, so no clip leaves a bone where the last one put it."""
import bpy, bmesh, math, os, json
from mathutils import Vector, Matrix, Quaternion, Euler
import kitlib
from kitlib import MATS, material, orient_out, ROOT

FPS = 24
# Keys sit on dyadic grids (moves and scales 1/1024, rotations 1/16384) and bone heads on 1/256, so every value the
# exporter writes is exact in float32; canon_glb snaps them back onto their grid, which removes the last-bit noise
# one platform's Blender adds and another's doesn't, and the GLB is the same everywhere.
TG, QG = 1024, 16384
STEP_RAMPS = ['ink', 'skin', 'wood', 'red', 'cloth', 'blue', 'purple', 'steel', 'stone', 'dirt', 'grass', 'pine', 'gold',
              'bone', 'autumn', 'moss', 'heath', 'shallows', 'sand', 'straw', 'shingle']
# the family's drawings are numbered .8xx: steps_<ramp> is <ramp>.8NN, NN its place in STEP_RAMPS
def mat_of(ramp):
    if ramp == 'glow': return 'glow'
    name = f'{ramp}.{801 + STEP_RAMPS.index(ramp)}'
    MATS[name] = f'creatures/steps_{ramp}'
    return name

# ---------------------------------------------------------------- parts (each a convex hull)
def hull(m, pts): return ('hull', m, [tuple(p) for p in pts])

def ell(m, c, r, n=8, rings=4, rot=0.0):
    """An ellipsoid of radii r = (rx, ry, rz) at c: n points round, rings rows between the poles (low poly)."""
    pts = [(c[0], c[1], c[2] - r[2]), (c[0], c[1], c[2] + r[2])]
    for j in range(1, rings + 1):
        ph = math.pi * j / (rings + 1) - math.pi / 2
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (j % 2)) / n + math.radians(rot)
            pts.append((c[0] + r[0] * math.cos(ph) * math.cos(a), c[1] + r[1] * math.cos(ph) * math.sin(a), c[2] + r[2] * math.sin(ph)))
    return hull(m, pts)

def _frame(a, b):
    d = (Vector(b) - Vector(a)).normalized()
    u = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
    x = d.cross(u).normalized(); y = d.cross(x).normalized()
    return d, x, y

def limb(m, a, b, ra, rb, n=6, sq=1.0):
    """A tapered rod from a (radius ra) to b (radius rb), n sides; sq squashes it across."""
    d, x, y = _frame(a, b)
    pts = []
    for p, r in ((Vector(a), ra), (Vector(b), rb)):
        for i in range(n):
            t = 2 * math.pi * (i + 0.5) / n
            pts.append(p + x * (r * math.cos(t)) + y * (r * sq * math.sin(t)))
    return hull(m, pts)

def cone(m, base, tip, r, n=6, sq=1.0):
    """A cone from a base ring of radius r at base to a point: horns, claws, spikes, ears."""
    d, x, y = _frame(base, tip)
    pts = [Vector(tip)] + [Vector(base) + x * (r * math.cos(2 * math.pi * i / n)) + y * (r * sq * math.sin(2 * math.pi * i / n)) for i in range(n)]
    return hull(m, pts)

def lathe(m, prof, n=8, c=(0, 0, 0), sx=1.0, sy=1.0, rot=None):
    """A turned solid about Z through c: prof = [(z, r), ...], convex."""
    pts = []
    for z, r in prof:
        for i in range(n):
            a = 2 * math.pi * i / n + (math.pi / n if rot is None else math.radians(rot))
            pts.append((c[0] + r * math.cos(a) * sx, c[1] + r * math.sin(a) * sy, c[2] + z))
    return hull(m, pts)

def boxp(m, lo, hi): return hull(m, [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])

def mirror(parts):
    """The parts mirrored across x = 0 (left to right)."""
    return [('hull', p[1], [(-x, y, z) for x, y, z in p[2]]) for p in parts]

def moved(parts, d):
    return [('hull', p[1], [(x + d[0], y + d[1], z + d[2]) for x, y, z in p[2]]) for p in parts]

def scaled(parts, k, about=(0, 0, 0)):
    ks = k if isinstance(k, (tuple, list)) else (k, k, k)
    return [('hull', p[1], [tuple(about[i] + (q[i] - about[i]) * ks[i] for i in range(3)) for q in p[2]]) for p in parts]

# ---------------------------------------------------------------- the creature
class Creature:
    def __init__(self, name, bones):
        self.name, self.bones = name, bones
        self.parts = []          # (bone or weight fn, part)
        self.clips = []          # (name, dur, keys, loop, beats)
        self.meta = {}
    def add(self, bone, parts):
        for p in parts if isinstance(parts, list) else [parts]: self.parts.append((bone, p))
        return self
    def clip(self, name, dur, keys, loop=True, beats=None, speed=None):
        """speed: the ground speed (units a second) a locomotion clip's feet are drawn for; play it faster or slower
        to match the creature's real speed."""
        self.clips.append((name, dur, keys, loop, dict(beats or {}, **({'speed': speed} if speed else {}))))
        return self

def _fcurves(act):
    try:
        return [fc for l in act.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]
    except AttributeError:
        return list(act.fcurves)

def _arm_rest(ao):
    return {b.name: b.matrix_local.to_3x3() for b in ao.data.bones}

def build_creature(cr):
    """Blender objects for one creature: the armature (named after the piece) with its skinned mesh as a child,
    its clips as NLA tracks. Returns the armature object."""
    arm = bpy.data.armatures.new(cr.name + '_rig')
    ao = bpy.data.objects.new(cr.name, arm)
    bpy.context.scene.collection.objects.link(ao)
    bpy.context.view_layer.objects.active = ao
    bpy.ops.object.mode_set(mode='EDIT')
    for name, head, tail, parent in cr.bones:
        # every bone points straight up with no roll, whatever its tail says: poses are given in the armature's
        # axes, so a bone's direction never shows, and an axis-aligned rest frame keeps the exporter's matrix
        # products exact (0 and ±1), so the GLB is the same on every platform. tail only sets the length.
        L = (Vector(tail) - Vector(head)).length
        head = tuple(round(c * 256) / 256 for c in head)   # dyadic, so float32 sums of heads are exact everywhere
        eb = arm.edit_bones.new(name); eb.head = head; eb.tail = (head[0], head[1], head[2] + max(L, 0.05)); eb.roll = 0.0
        if parent: eb.parent = arm.edit_bones[parent]
        eb.use_deform = True
    bpy.ops.object.mode_set(mode='OBJECT')
    # the mesh
    me = bpy.data.meshes.new(cr.name + '_mesh')
    mo = bpy.data.objects.new(cr.name + '_mesh', me)
    bpy.context.scene.collection.objects.link(mo)
    mats = []
    for _, p in cr.parts:
        ramp, _ = (p[1].split(':') + ['2'])[:2]
        mn = mat_of(ramp)
        if mn not in mats: mats.append(mn)
    for mn in mats: me.materials.append(material(mn))
    names = [b[0] for b in cr.bones]
    for n in names: mo.vertex_groups.new(name=n)
    bm = bmesh.new()
    dl = bm.verts.layers.deform.verify()
    uvl = bm.loops.layers.uv.verify()
    for bone, (_, m, pts) in cr.parts:
        ramp, step = (m.split(':') + ['2'])[:2]
        mi = mats.index(mat_of(ramp))
        tb = bmesh.new()
        # rounded, so the platform's libm (sin, cos) can't move a point by an ulp and flip a near-flat hull's faces
        bmesh.ops.convex_hull(tb, input=[tb.verts.new(tuple(round(c, 4) for c in p)) for p in pts])
        for v in [v for v in tb.verts if not v.link_faces]: tb.verts.remove(v)
        bmesh.ops.dissolve_limit(tb, angle_limit=0.001, verts=tb.verts[:], edges=tb.edges[:])
        if len(tb.faces) < 4: tb.free(); continue
        vm = {}
        for v in tb.verts:
            nv = bm.verts.new(v.co); vm[v] = nv
            ws = bone(v.co) if callable(bone) else {bone: 1.0}
            tot = sum(ws.values())
            for bn, w in ws.items():
                if w > 0: nv[dl][names.index(bn)] = w / tot
        made = []
        u = (int(step) + 0.5) / 5.0
        for f in tb.faces:
            nf = bm.faces.new([vm[v] for v in f.verts]); nf.material_index = mi; made.append(nf)
            for l in nf.loops: l[uvl].uv = (u, 0.5)
        tb.free()
        orient_out(made)
    bm.normal_update(); bm.to_mesh(me); bm.free()
    mo.parent = ao
    mod = mo.modifiers.new('armature', 'ARMATURE'); mod.object = ao
    # the clips
    rest = _arm_rest(ao)
    ao.animation_data_create()
    ao.rotation_mode = 'QUATERNION'
    for pb in ao.pose.bones: pb.rotation_mode = 'QUATERNION'
    dead = [c for c in cr.clips if c[0] == 'dead']
    if dead and not any(c[0] == 'corpse' for c in cr.clips):   # dead's last pose, held: what lies on the ground
        last = sorted(dead[0][2], key=lambda k: k[0])[-1][1]
        cr.clips.append(('corpse', 0.5, [(0.0, last), (0.5, last)], True, {}))
    for cname, dur, keys, loop, beats in cr.clips:
        act = bpy.data.actions.new(cname)   # the glTF animation's name; export_now drops it before the next creature
        ao.animation_data.action = act
        per = {n: [] for n in names}
        for t, pose in keys:
            for bn, p in pose.items(): per[bn].append((t, p))
        for bn in names:
            ks = sorted(per[bn], key=lambda k: k[0])
            if not ks: ks = [(0.0, {}), (dur, {})]
            if loop and abs(ks[-1][0] - dur) > 1e-6: ks.append((dur, ks[0][1]))
            pb = ao.pose.bones[bn]; R = rest[bn]; Ri = R.inverted()
            for t, p in ks:
                rx, ry, rz = p.get('r', (0, 0, 0))
                q = Euler((math.radians(rx), math.radians(ry), math.radians(rz)), 'XYZ').to_matrix()
                qq = (Ri @ q @ R).to_quaternion()
                if qq.w < 0: qq.negate()
                pb.rotation_quaternion = tuple(round(c * QG) / QG for c in qq)
                pb.location = tuple(round(c * TG) / TG for c in (Ri @ Vector(p.get('t', (0, 0, 0)))))
                s = p.get('s', 1.0); s = (s, s, s) if not isinstance(s, (tuple, list)) else s
                # scale in armature axes, onto the bone's own axes by how much each lies along each armature axis
                # (exact for axis-aligned bones, which is what squashing bones are: a blob's point up)
                pb.scale = tuple(round(sum(R[j][i] ** 2 * s[j] for j in range(3)) * TG) / TG for i in range(3))
                f = 1 + t * FPS
                pb.keyframe_insert('rotation_quaternion', frame=f); pb.keyframe_insert('location', frame=f); pb.keyframe_insert('scale', frame=f)
        # linear keys, exported as they are (no sampling): the GLB holds exactly the values set here, the same on
        # every platform; the game samples clips on a 12 fps clock anyway
        for fc in _fcurves(act):
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
        act.use_fake_user = True
        ao.animation_data.action = None
        for pb in ao.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
    def cm(c):
        b = {k: v for k, v in c[4].items() if k != 'speed'}
        return dict({'dur': round(c[1], 3), 'loop': c[3]}, **({'beats': b} if b else {}), **({'speed': round(c[4]['speed'], 2)} if 'speed' in c[4] else {}))
    cr.meta['clips'] = {c[0]: cm(c) for c in cr.clips}
    cr.meta['bones'] = names
    export_now(ao)
    return ao

import tempfile, shutil
STAGE = tempfile.mkdtemp(prefix='creatures-')
EXTRA = []   # pieces written straight to STAGE (items, the humanoid undead), not armature objects

def export_now(ao):
    """Export one creature as soon as it is built, its actions as they are (no sampling, so the GLB holds exactly
    the rounded keys set here, on every platform), then drop its actions: in ACTIONS mode the exporter takes every
    action whose channels fit the armature, and the next creature of a skeleton has the same bone names."""
    bpy.context.scene.render.fps = FPS
    bpy.ops.object.select_all(action='DESELECT')
    ao.select_set(True)
    for c in ao.children: c.select_set(True)
    bpy.context.view_layer.objects.active = ao
    acts = list(bpy.data.actions)   # only this creature's: each one's are dropped once it is exported
    name = ao.name; ao.name = 'rig'   # every skinned GLB's armature is `rig`, so a game's track paths match (figures too)
    bpy.ops.export_scene.gltf(filepath=os.path.join(STAGE, name + '.glb'), export_format='GLB',
                              use_selection=True, export_yup=True, export_apply=False,
                              export_materials='EXPORT', export_image_format='AUTO',
                              export_animations=True, export_animation_mode='ACTIONS', export_force_sampling=False,
                              export_anim_single_armature=True, export_def_bones=False, export_optimize_animation_size=False)
    ao.name = name
    canon_glb(os.path.join(STAGE, name + '.glb'))
    ao.animation_data.action = None
    for t in list(ao.animation_data.nla_tracks): ao.animation_data.nla_tracks.remove(t)
    for a in acts: bpy.data.actions.remove(a)

def canon_glb(path):
    """Rewrite a GLB in one canonical order: each animation's channels by bone and path, and the binary chunk laid
    out as the JSON first names each accessor (meshes, skins, animations, images). The exporter orders a bone's
    channels differently on different platforms; this makes the bytes depend only on the content."""
    import struct
    b = open(path, 'rb').read()
    jl = struct.unpack('<I', b[12:16])[0]; d = json.loads(b[20:20 + jl])
    bl = struct.unpack('<I', b[20 + jl:24 + jl])[0]; bin0 = b[28 + jl:28 + jl + bl]
    PATH = {'translation': 0, 'rotation': 1, 'scale': 2, 'weights': 3}
    for an in d.get('animations', []):
        chans = sorted(an['channels'], key=lambda c: (c['target'].get('node', -1), PATH[c['target']['path']]))
        samplers = []
        for c in chans:
            samplers.append(an['samplers'][c['sampler']]); c['sampler'] = len(samplers) - 1
        an['channels'], an['samplers'] = chans, samplers
    import array
    # key times onto the frame grid (one platform's exporter leaves them an ulp off, and then shares a time accessor
    # between channels where the other doesn't), before anything is laid out
    tbin = bytearray(bin0)
    for an in d.get('animations', []):
        for s_ in an['samplers']:
            a = d['accessors'][s_['input']]; v = d['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0)
            f = array.array('f', bytes(tbin[o:o + 4 * a['count']])); f = array.array('f', [round(x * FPS) / FPS for x in f])
            tbin[o:o + 4 * a['count']] = f.tobytes(); a['min'] = [min(f)]; a['max'] = [max(f)]
    def snap(ai, g):
        a = d['accessors'][ai]; v = d['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        n = a['count'] * {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]
        f = array.array('f', bytes(tbin[o:o + 4 * n])); f = array.array('f', [round(x * g) / g + 0.0 for x in f])
        tbin[o:o + 4 * n] = f.tobytes()
        if 'min' in a:
            k = len(a['min']); a['min'] = [min(f[i::k]) for i in range(k)]; a['max'] = [max(f[i::k]) for i in range(k)]
    done = set()
    for an in d.get('animations', []):
        for c in an['channels']:
            p = c['target']['path']; ai = an['samplers'][c['sampler']]['output']
            if p in ('translation', 'scale', 'rotation') and ai not in done: done.add(ai); snap(ai, QG if p == 'rotation' else TG)
    for sk in d.get('skins', []):
        if sk['inverseBindMatrices'] not in done: done.add(sk['inverseBindMatrices']); snap(sk['inverseBindMatrices'], TG)
    bin0 = bytes(tbin)
    acc_map, bv_map, new_acc, new_bv, out = {}, {}, [], [], bytearray()
    by_content = {}
    def bview(i):
        if i not in bv_map:
            v = dict(d['bufferViews'][i]); o = v.get('byteOffset', 0)
            while len(out) % 4: out.append(0)
            data = bin0[o:o + v['byteLength']]
            v['byteOffset'] = len(out); out.extend(data)
            bv_map[i] = len(new_bv); new_bv.append(v)
        return bv_map[i]
    def acc(i):
        if i not in acc_map:
            a = dict(d['accessors'][i])
            v = d['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0)
            key = (a['type'], a['componentType'], a['count'], bin0[o:o + v['byteLength'] - a.get('byteOffset', 0)])
            if key in by_content: acc_map[i] = by_content[key]; return acc_map[i]   # identical data: one accessor, whoever exported it
            a['bufferView'] = bview(a['bufferView'])
            acc_map[i] = by_content[key] = len(new_acc); new_acc.append(a)
        return acc_map[i]
    for m in d.get('meshes', []):
        for p in m['primitives']:
            for k in sorted(p['attributes']): p['attributes'][k] = acc(p['attributes'][k])
            if 'indices' in p: p['indices'] = acc(p['indices'])
    for sk in d.get('skins', []):
        if 'inverseBindMatrices' in sk: sk['inverseBindMatrices'] = acc(sk['inverseBindMatrices'])
    for an in d.get('animations', []):
        for s in an['samplers']: s['input'] = acc(s['input']); s['output'] = acc(s['output'])
    for im in d.get('images', []):
        if 'bufferView' in im: im['bufferView'] = bview(im['bufferView'])
    d['accessors'], d['bufferViews'] = new_acc, new_bv
    for nd in d.get('nodes', []):
        for k, g in (('translation', TG), ('scale', TG), ('rotation', QG)):
            if k in nd: nd[k] = [round(x * g) / g + 0.0 for x in nd[k]]
    while len(out) % 4: out.append(0)
    d['buffers'][0]['byteLength'] = len(out)
    js = json.dumps(d, separators=(',', ':')).encode()
    js += b' ' * ((4 - len(js) % 4) % 4)
    glb = struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(out)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(out), 0x004E4942) + bytes(out)
    open(path, 'wb').write(glb)

def build_item(name, parts):
    """A held item (no skeleton): its parts in its socket's frame (docs/figures.md, Sockets; in Blender the item runs
    along +Z and its flat faces -Y), exported at once like a creature."""
    me = bpy.data.meshes.new(name); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    mats = []
    for p in parts:
        mn = mat_of(p[1].split(':')[0])
        if mn not in mats: mats.append(mn)
    for mn in mats: me.materials.append(material(mn))
    bm = bmesh.new(); uvl = bm.loops.layers.uv.verify()
    for _, m, pts in parts:
        ramp, step = (m.split(':') + ['2'])[:2]
        tb = bmesh.new()
        bmesh.ops.convex_hull(tb, input=[tb.verts.new(tuple(round(c, 4) for c in p)) for p in pts])
        for v in [v for v in tb.verts if not v.link_faces]: tb.verts.remove(v)
        bmesh.ops.dissolve_limit(tb, angle_limit=0.001, verts=tb.verts[:], edges=tb.edges[:])
        if len(tb.faces) < 4: tb.free(); continue
        vm = {v: bm.verts.new(v.co) for v in tb.verts}; made = []
        for f in tb.faces:
            nf = bm.faces.new([vm[v] for v in f.verts]); nf.material_index = mats.index(mat_of(ramp)); made.append(nf)
            for l in nf.loops: l[uvl].uv = ((int(step) + 0.5) / 5.0 if ramp != 'glow' else 0.5, 0.5)
        tb.free(); orient_out(made)
    bm.normal_update(); bm.to_mesh(me); bm.free()
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.export_scene.gltf(filepath=os.path.join(STAGE, name + '.glb'), export_format='GLB', use_selection=True, export_yup=True,
                              export_apply=False, export_materials='EXPORT', export_image_format='AUTO', export_animations=False)
    canon_glb(os.path.join(STAGE, name + '.glb'))
    return ob

def export_creatures(objs):
    """kitlib.export for skinned pieces: each was exported when it was built (export_now); move them into place."""
    os.makedirs(kitlib.OUT, exist_ok=True)
    for n in [ao.name for ao in objs] + EXTRA: shutil.move(os.path.join(STAGE, n + '.glb'), os.path.join(kitlib.OUT, n + '.glb'))

# ---------------------------------------------------------------- the step strips
def draw_steps(ramps):
    import draw
    for r in ramps:
        w, h, rows = draw.save(r, r, [[0, 1, 2, 3, 4]])
        draw.png(os.path.join(ROOT, 'textures', 'creatures', f'steps_{r}.png'), w, h, rows)
