"""figures: Dawnmere's rigged 3D characters. One humanoid skeleton every humanoid shares, a base body made from parameters,
gear by region and tier, items as attachments, and the motion library as actions on the skeleton. See README.md and
docs/figures.md.

The design source is new-game's rig48 (tools/art/rig48): its bodies, looks and clips, snapshot into rig48_clips.json by
tools/figures/dump_rig48.ts. Everything here is built by this script from parts; nothing is imported.

  make build FAMILY=figures
"""
import bpy, os, sys, json, math
from mathutils import Matrix, Vector, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'shared')); sys.path.insert(0, HERE)
import kitlib
from kitlib import run
import rig
from rig import ADULT, KID, BONES, PARENT, SOCKETS, pose, frames
from kit import Mesh, entry
import garments
import items as itemkit
import clips as cliplib
import gltf
from palette import cell_uv

DATA = json.load(open(os.path.join(HERE, 'rig48_clips.json')))
import tuning
tuning.apply(DATA['looks'])   # the kit's readability changes over rig48's looks
HERO = kitlib.HERO          # 2.4
# one rig48 model unit in world units: the reference adult's bare head tops out at HERO
UNIT = None

def unit_for():
    F, J = frames(ADULT, pose())
    top = J['head'][1] + 4.1   # the Vanguard's head radius hy: the reference adult
    return HERO / top
UNIT = unit_for()

# ---------------------------------------------------------------- rig space -> Blender
def P3(p): return Vector((round(-p[0] * UNIT, 5), round(-p[2] * UNIT, 5), round(p[1] * UNIT, 5)))
def D3(d): return Vector((-d[0], -d[2], d[1]))

def mat_of(head, axes):
    """Blender armature-space matrix of a bone: Y along it, Z its roll axis (rig space axes reflected into Blender)"""
    y = D3(axes[1]).normalized(); z = D3(axes[2]); z = (z - y * z.dot(y)).normalized(); x = y.cross(z)
    m = Matrix((x, y, z)).transposed().to_4x4(); m.translation = P3(head)
    return m

# ---------------------------------------------------------------- the palette material
def palette_material():
    m = bpy.data.materials.get('palette')
    if m: return m
    m = bpy.data.materials.new('palette'); m.use_nodes = True
    nt = m.node_tree; bsdf = nt.nodes.get('Principled BSDF'); bsdf.inputs['Roughness'].default_value = 1.0
    img = bpy.data.images.load(os.path.join(kitlib.ROOT, 'textures', 'figures', 'palette.png'), check_existing=True)
    img.name = 'figures_palette'
    tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = img; tex.interpolation = 'Closest'
    nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    return m

def glow_material():
    m = bpy.data.materials.get('glow')
    if m: return m
    m = bpy.data.materials.new('glow'); m.use_nodes = True
    bsdf = m.node_tree.nodes.get('Principled BSDF'); col = (1.0, 0.62, 0.25, 1)
    bsdf.inputs['Base Color'].default_value = col; bsdf.inputs['Emission Color'].default_value = col; bsdf.inputs['Emission Strength'].default_value = 1.0
    return m

# ---------------------------------------------------------------- armature
def armature(name, B):
    """the humanoid skeleton at rest (rig48's neutral pose) for body B"""
    arm = bpy.data.armatures.new(name); ob = bpy.data.objects.new(name, arm)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    for o in bpy.context.selected_objects: o.select_set(False)
    ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    F, J = frames(B, pose())
    for b, parent in BONES:
        head, tail, axes = F[b]
        eb = arm.edit_bones.new(b)
        eb.head = P3(head); eb.tail = P3(tail)
        eb.align_roll(D3(axes[2]))
        eb.use_deform = not b.startswith('socket_')
        if parent: eb.parent = arm.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    for pb in ob.pose.bones: pb.rotation_mode = 'QUATERNION'
    return ob, F, J

# ---------------------------------------------------------------- meshes
def mesh_object(name, M, arm_ob=None, glow=(('glow', 0),), reverse=True):
    """a Mesh (rig space) as a Blender object: palette UVs per face, skinned to arm_ob's bones by vertex groups"""
    me = bpy.data.meshes.new(name); ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    verts = [P3(p) for p in M.v]
    faces = [f[::-1] if reverse else f for f, _ in M.f]   # P3 is a reflection: the winding turns with it
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.materials.append(palette_material())
    if any(col in glow for _, col in M.f): me.materials.append(glow_material())
    uv = me.uv_layers.new(name='UVMap')
    for poly, (_, col) in zip(me.polygons, M.f):
        poly.material_index = 1 if col in glow else 0
        u, v = cell_uv(col)
        for li in poly.loop_indices: uv.data[li].uv = (u, v)
    for poly in me.polygons: poly.use_smooth = False
    me.update()
    if arm_ob is not None:
        groups = {}
        for i, w in enumerate(M.w):
            for b, x in w.items():
                if x <= 0: continue
                g = groups.get(b) or ob.vertex_groups.new(name=b); groups[b] = g
                g.add([i], round(x, 4), 'REPLACE')
        ob.parent = arm_ob
        mod = ob.modifiers.new('rig', 'ARMATURE'); mod.object = arm_ob
    return ob

# ---------------------------------------------------------------- actions
def bake_action(arm_ob, name, B, samples, fps, loc_bones=('root', 'hips', 'socket_shield')):
    """an action on arm_ob from rig48 pose samples: each sample solved on body B into bone frames, keyed as local
    rotations (and locations for the root, the hips and the shield socket), linearly between samples"""
    rest = {pb.name: pb.bone.matrix_local.copy() for pb in arm_ob.pose.bones}
    act = bpy.data.actions.new(name); act.use_fake_user = True
    slot = act.slots.new(id_type='OBJECT', name=arm_ob.name)
    from bpy_extras import anim_utils
    cb = anim_utils.action_ensure_channelbag_for_slot(act, slot)
    keys = {b: {'q': [], 'l': []} for b, _ in BONES}
    for i, P in enumerate(samples):
        F, _ = frames(B, P)
        M = {b: mat_of(F[b][0], F[b][2]) for b, _ in BONES}
        prevq = None
        for b, parent in BONES:
            if parent: basis = (rest[parent].inverted() @ rest[b]).inverted() @ (M[parent].inverted() @ M[b])
            else: basis = rest[b].inverted() @ M[b]
            q = basis.to_quaternion().normalized()
            ks = keys[b]['q']
            if ks and Quaternion(ks[-1][1]).dot(q) < 0: q.negate()   # the short way round from the last key
            ks.append((i, tuple(q)))
            if b in loc_bones: keys[b]['l'].append((i, tuple(basis.translation)))
    for b, _ in BONES:
        for comp, path, n in (('q', 'rotation_quaternion', 4), ('l', 'location', 3)):
            ks = keys[b][comp]
            if not ks: continue
            for k in range(n):
                fc = cb.fcurves.new(f'pose.bones["{b}"].{path}', index=k, group_name=b)
                co = []
                for (fr, val) in ks: co += [float(fr), round(val[k], 5) + 0.0]
                fc.keyframe_points.add(len(ks)); fc.keyframe_points.foreach_set('co', co)
                for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
                fc.update()
    arm_ob.animation_data_create()
    arm_ob.animation_data.action = act; arm_ob.animation_data.action_slot = slot
    return act

# ---------------------------------------------------------------- the build
LOOKS = DATA['looks']
TIERS = ('light', 'medium', 'heavy')
# new-game's armour looks (shared/src/data/items.ts ARMOR_LOOKS): each family is worn at one tier
ARMOR_TIER = {'ringmail': 'light', 'scale': 'medium', 'plate': 'heavy', 'jerkin': 'light', 'hunter': 'medium', 'thornweave': 'heavy',
              'linen': 'light', 'silk': 'medium', 'starweave': 'heavy'}
def armor_for(look, tier):
    """the look's armour family worn at this tier (its default if none is)"""
    return next((a for a in look['armors'] if ARMOR_TIER.get(a) == tier), look['loadout']['armor'])
DONE = {}    # piece name -> meta

def clear():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    for d in (bpy.data.meshes, bpy.data.armatures):
        for x in list(d):
            if x.users == 0: d.remove(x)

def export(name, obs, meta, anims=False):
    """one piece: its objects alone in the scene, exported, then cleared (every armature is named `rig`)"""
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.export_scene.gltf(filepath=os.path.join(kitlib.OUT, name + '.glb'), export_format='GLB', use_selection=True,
                              export_yup=True, export_apply=False, export_materials='EXPORT', export_image_format='AUTO',
                              export_animations=anims, export_animation_mode='ACTIONS', export_skins=True,
                              export_force_sampling=False, export_def_bones=False, export_reset_pose_bones=True,
                              export_anim_slide_to_zero=False, export_bake_animation=False, export_optimize_animation_size=False)
    DONE[name] = dict(meta, layer='whole')
    clear()

def held_items(look_id, L):
    """the item pieces a figure holds as it idles: each item's base piece, or the state its idle asks for (clips.item_state)"""
    st = cliplib.item_state([rig.pose(f) for f in L['clips']['idle']['frames']])
    out = []
    for iid, it in L['look']['items'].items():
        for nm, _, _ in itemkit.build(look_id, iid, it, L):
            base = f'figure_item_{look_id}_{iid}'
            if nm == base and (st.get('ribbon') == 'coil' or st.get('lute') == 'played'): continue
            if nm.endswith('_coil') and st.get('ribbon') != 'coil': continue
            if nm.endswith('_played') and st.get('lute') != 'played': continue
            if nm.endswith('_arrow') and not st.get('arrow'): continue
            if nm.endswith('_knife') and st.get('knife') is False: continue
            out.append(nm)
    return out

def png_bytes():
    return open(os.path.join(kitlib.ROOT, 'textures', 'figures', 'palette.png'), 'rb').read()

def figure(name, look_id, tiers, armor, meta, regions=garments.REGIONS, with_body=True):
    """a figure (or one region of one, or its bare body): the skeleton at rest and the skinned mesh, written by gltf.py
    (exact on every machine)"""
    L = LOOKS[look_id]; F, J = frames(L['body'], rig.pose())
    M = garments.figure(J, rig.pose(), L['look'], tiers, armor, regions=regions, with_body=with_body)
    if not M.f: return   # a region with nothing at this tier (the Vanguard's bare head in light gear) has no piece
    gltf.write_figure(os.path.join(kitlib.OUT, name + '.glb'), name, M, BONES, F, UNIT, cell_uv, png_bytes())
    DONE[name] = dict(meta, tris=tri_count(M), layer='whole')

def tri_count(M): return sum(len(f) - 2 for f, _ in M.f)

def library(name, B, look, clips, meta):
    """a motion library: the actions on the skeleton, with the look's light-tier body to play them on"""
    F, J = frames(B, rig.pose())
    tiers = {'head': 'light', 'torso': 'light', 'legs': 'light'}
    M = garments.figure(J, rig.pose(), look, tiers, look['loadout']['armor'])
    acts = {cname: [frames(B, P)[0] for P in c['samples']] for cname, c in clips.items()}
    gltf.write_figure(os.path.join(kitlib.OUT, name + '.glb'), name, M, BONES, F, UNIT, cell_uv, png_bytes(), clips=acts)
    DONE[name] = dict(meta, clips=cliplib.meta(clips, UNIT), layer='whole')

def skinned_item(nm, M, socket, look_id, it, L, iid):
    """an item that bends (the bow's string): written like a figure, skinned to the humanoid skeleton at the look's rest"""
    F, J = frames(L['body'], rig.pose())
    (r, t) = gltf.frame_g(F[socket][0], F[socket][2], UNIT)
    def world(q):   # socket-local (model units, glTF axes) -> rig space
        g = [r[0][k] * q[0] * UNIT + r[1][k] * q[1] * UNIT + r[2][k] * q[2] * UNIT + t[k] for k in range(3)]
        return [-g[0] / UNIT, g[1] / UNIT, g[2] / UNIT]
    M.v = [world(p) for p in M.v]
    names = {'socket': socket, 'nock': 'socket_nock'}
    M.w = [{names[b]: x for b, x in w.items()} for w in M.w]
    M.f = [(f[::-1], col) for f, col in M.f]   # local -> rig space is a reflection; write_figure reflects again
    gltf.write_figure(os.path.join(kitlib.OUT, nm + '.glb'), nm, M, BONES, F, UNIT, cell_uv, png_bytes())
    info = {k: [round(v[0] * UNIT, 4) + 0.0, round(v[1] * UNIT, 4) + 0.0, round(v[2] * UNIT, 4) + 0.0] for k, v in (M.info or {}).items() if k != 'edge'}
    DONE[nm] = {'slot': 'figure_item', 'look': look_id, 'item': iid, 'family': it['family'], 'socket': socket, 'hand': it['slot'],
                'skinned': True, 'points': info, 'tris': tri_count(M), 'layer': 'whole'}

def build():
    import palette
    palette.draw(os.path.join(kitlib.ROOT, 'textures', 'figures', 'palette.png'))
    bpy.context.scene.render.fps = DATA['fps']
    looks = [lk for lk in LOOKS]   # every look in the snapshot: heroes and foes in three tiers, townsfolk as they are
    for look_id in looks:
        L = LOOKS[look_id]; armor = L['look']['loadout']['armor']
        kind = 'foe' if look_id in cliplib.FOES else L['kind']
        held = held_items(look_id, L)
        common = {'look': look_id, 'kind': kind, 'skeleton': 'humanoid', 'clips': ['figure_anims_humanoid', f'figure_anims_{look_id}']}
        if kind == 'townsfolk':
            figure(f'figure_{look_id}', look_id, {'head': 'medium', 'torso': 'medium', 'legs': 'medium'}, armor,
                   dict(common, slot='figure', tier='medium', armor=armor, items=held))
            continue
        for t in TIERS:
            a = armor_for(L['look'], t)
            figure(f'figure_{look_id}_{t}', look_id, {'head': t, 'torso': t, 'legs': t}, a,
                   dict(common, slot='figure', tier=t, armor=a, items=held))
        # dressed region by region: the bare body, and each region in each tier's armour (the game's head and chest slots
        # are rig48's head and torso; its legs and feet, its legs; its hands go with the torso)
        figure(f'figure_{look_id}_body', look_id, {}, armor, dict(common, slot='figure_body', items=held), regions=())
        for r in garments.REGIONS:
            for t in TIERS:
                a = armor_for(L['look'], t)
                figure(f'figure_{look_id}_{r}_{t}', look_id, {r: t}, a, dict(common, slot='figure_gear', region=r, tier=t, armor=a),
                       regions=(r,), with_body=False)
    # the folk: many townsfolk drawn from the named ones by build, dyes, skin, hair and headwear (folk.py)
    import folk
    for name, FL, t, desc in folk.generate(LOOKS):
        LOOKS[name] = FL; armor = FL['look']['loadout']['armor']
        figure(name, name, {'head': 'medium', 'torso': 'medium', 'legs': 'medium'}, armor,
               {'look': name, 'kind': 'townsfolk', 'skeleton': 'humanoid', 'clips': ['figure_anims_humanoid', f'figure_anims_{t}'],
                'slot': 'figure', 'tier': 'medium', 'armor': armor, 'items': held_items(t, LOOKS[t]), 'folk': desc})
        del LOOKS[name]
    for look_id in looks:
        L = LOOKS[look_id]
        for iid, it in L['look']['items'].items():
            for nm, M, socket in itemkit.build(look_id, iid, it, L):
                if getattr(M, 'skinned', False):   # the bow: skinned to the figure's skeleton, its string to socket_nock
                    skinned_item(nm, M, socket, look_id, it, L, iid); continue
                M.v = [[-p[0], p[1], p[2]] for p in M.v]    # socket-local (glTF) -> rig space, so P3 lands it in the socket's frame
                ob = mesh_object(nm, M, None, reverse=False)
                info = {k: [round(-v[0] * UNIT, 4) + 0.0, round(v[1] * UNIT, 4) + 0.0, round(v[2] * UNIT, 4) + 0.0] for k, v in (M.info or {}).items() if k != 'edge'}
                export(nm, [ob], {'slot': 'figure_item', 'look': look_id, 'item': iid, 'family': it['family'], 'socket': socket,
                                  'hand': it['slot'], 'points': {k: [-v[0], v[1], v[2]] for k, v in info.items()}, 'tris': tri_count(M)})
    import town
    for nm, iid, socket, hand, M in town.items():   # the town clips' tools (clip meta `holds`)
        M.v = [[-p[0], p[1], p[2]] for p in M.v]
        ob = mesh_object(nm, M, None, reverse=False)
        export(nm, [ob], {'slot': 'figure_item', 'look': 'town', 'item': iid, 'family': 'tool', 'socket': socket, 'hand': hand,
                          'points': {k: [round(v[0] * UNIT, 4) + 0.0, round(v[1] * UNIT, 4) + 0.0, round(v[2] * UNIT, 4) + 0.0] for k, v in M.info.items()},
                          'tris': tri_count(M)})
    for look_id in looks:
        L = LOOKS[look_id]
        library(f'figure_anims_{look_id}', L['body'], L['look'], cliplib.clips_for(look_id, L),
                {'slot': 'figure_anims', 'look': look_id, 'skeleton': 'humanoid'})
    library('figure_anims_humanoid', ADULT, LOOKS['vanguard']['look'], cliplib.humanoid(LOOKS),
            {'slot': 'figure_anims', 'look': 'humanoid', 'skeleton': 'humanoid'})

if __name__ == '__main__':
    kitlib.OUT = os.path.join(kitlib.ROOT, 'export', 'figures')
    os.makedirs(kitlib.OUT, exist_ok=True)
    for f in os.listdir(kitlib.OUT):
        if f.endswith('.glb'): os.remove(os.path.join(kitlib.OUT, f))
    clear()
    build()
    meta = {'pieces': DONE, 'skeleton': cliplib.skeleton_meta(UNIT), 'family': 'figures'}
    json.dump(kitlib._round(meta), open(os.path.join(kitlib.OUT, 'kit.json'), 'w'), indent=1)
    print('META missing', [])
    print('BUILT', 'figures', sorted(DONE))
