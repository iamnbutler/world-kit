"""Review sheet for the creatures family's humanoid undead (families/creatures/undead.py): each one built in the scene
from the same code as its GLB, on the figures family's skeleton, holding its items, posed through the humanoid library
and its own undead clips. Camera as families/creatures/sheet.py (32 degrees, PX px per unit, 3x pixel blow-up).
  blender -b --factory-startup -P tools/creatures/undead_sheet.py -- OUT.png [PX]"""
import bpy, os, sys, math, json
import numpy as np
from mathutils import Matrix, Vector, Euler
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'families', 'figures'))
import build as B
import clips as cliplib
sys.path.append(os.path.join(ROOT, 'families', 'creatures'))
import undead
argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]; PX = float(argv[1]) if len(argv) > 1 else 34.0
B.clear(); sc = bpy.context.scene; sc.render.fps = 30
sc.render.engine = 'BLENDER_EEVEE'; sc.render.filter_size = 0.0; sc.eevee.taa_render_samples = 1; sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.55, 0.6, 0.7, 1)
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun); sun.data.energy = 3.2; sun.rotation_euler = (math.radians(50), 0, math.radians(-140))
gm = bpy.data.materials.new('g'); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.36, 0.42, 0.3, 1)
bpy.ops.mesh.primitive_plane_add(size=80); bpy.context.object.data.materials.append(gm)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
meta = json.load(open(os.path.join(ROOT, 'export', 'kit.json')))['pieces']
HUM = cliplib.humanoid(B.LOOKS); UND = undead.undead_clips()
ATTACK = {'sword': 'attack_sword', 'hammer': 'attack_hammer', 'staff': 'attack_staff', 'bow': 'attack_bow'}
def render():
    p = os.path.join(bpy.app.tempdir, 'c.png'); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(p); ww, hh = im.size; a = np.array(im.pixels[:], np.float32).reshape(hh, ww, 4)[::-1]; bpy.data.images.remove(im); return a
def undead_fcurves(act):
    return [fc for l in act.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]
REF, _, _ = B.armature('rig_ref', B.ADULT); REF.hide_render = True
rows = []
ONLY = argv[2].split(',') if len(argv) > 2 else None
for fid in list(undead.FOES) + list(undead.FOLK):
    if ONLY and fid not in ONLY: continue
    if fid in undead.FOES:
        k = undead.FOES[fid][0]; body = undead.body_of(k); M, _ = undead.figure_mesh(fid)
    else:
        k = 1.0; M, _, body = undead.folk_mesh(fid)
    arm, F, J = B.armature('rig_' + fid, body)
    B.mesh_object('mesh_' + fid, M, arm)
    fam = None
    for it in meta[fid]['items']:
        before = set(bpy.data.objects)
        path = os.path.join(ROOT, 'export', meta[it]['family'] if False else ('figures' if it.startswith('figure_') else 'creatures'), it + '.glb')
        bpy.ops.import_scene.gltf(filepath=path)
        for io in [o for o in bpy.data.objects if o not in before and o.type == 'MESH']:
            sock = meta[it]['socket']; io.parent = arm; io.parent_type = 'BONE'; io.parent_bone = sock
            io.matrix_parent_inverse = Matrix.Translation((0, -arm.data.bones[sock].length, 0)); io.rotation_euler = Euler((-math.pi / 2, 0, 0)); io.location = (0, 0, 0)
        if meta[it]['socket'] == 'socket_main': fam = meta[it]['family']
    cols = [('idle', HUM, 0.0), ('walk', HUM, 0.3), (ATTACK.get(fam, 'attack_sword'), HUM, 'tell'), (ATTACK.get(fam, 'attack_sword'), HUM, 'impact'),
            ('cast', HUM, 1.0), ('hurt', HUM, 0.3), ('dead', UND, 0.5), ('dead', UND, 1.0), ('spawn', UND, 0.6)]
    H = 2.4 * k; cw = int(max(2.8, 1.6 * k) * PX); ch = int((H + 1.0) * PX)
    cells = []
    for cname, lib, fr in cols:
        c = lib[cname]
        # as a game plays a library on a bigger body: the adult's rotations, the root and hips moves times k (motion_scale)
        act = B.bake_action(REF, f'{fid}_{cname}', B.ADULT, c['samples'], 30)
        if k != 1.0:
            for fc in undead_fcurves(act):
                if fc.data_path.endswith('location'):
                    for kp in fc.keyframe_points: kp.co[1] *= k
        arm.animation_data_create(); arm.animation_data.action = act; arm.animation_data.action_slot = act.slots[0]
        n = len(c['samples']) - 1
        if fr == 'tell': fr = max(0.0, c['beats'].get('impact', c['dur'] * 0.5) - 0.12) / c['dur']
        elif fr == 'impact': fr = c['beats'].get('impact', c['dur'] * 0.5) / c['dur']
        sc.frame_set(int(round(n * fr)))
        el, yaw = math.radians(32), math.radians(-30)
        d = Vector((math.sin(yaw) * math.cos(el), -math.cos(yaw) * math.cos(el), math.sin(el)))
        cam.location = Vector((0, 0, H * 0.45)) + d * 40; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        cam.data.ortho_scale = max(cw, ch) / PX; sc.render.resolution_x, sc.render.resolution_y = cw, ch
        cells.append(render())
    rows.append(cells)
    for o in [o for o in bpy.data.objects if o.type in ('ARMATURE', 'MESH') and o.name not in ('Plane', 'rig_ref')]: bpy.data.objects.remove(o)
W = max(sum(c.shape[1] for c in r) for r in rows); Hh = sum(r[0].shape[0] for r in rows)
sheet = np.ones((Hh, W, 4), np.float32) * np.array([0.36, 0.42, 0.3, 1], np.float32); y = 0
for r in rows:
    x = 0
    for c in r: sheet[y:y + c.shape[0], x:x + c.shape[1]] = c; x += c.shape[1]
    y += r[0].shape[0]
sheet = sheet.repeat(3, 0).repeat(3, 1)
img = bpy.data.images.new('s', sheet.shape[1], sheet.shape[0], alpha=True); img.pixels = sheet[::-1].ravel(); img.filepath_raw = OUT; img.file_format = 'PNG'; img.save()
print('SHEET', OUT)
