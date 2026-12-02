"""The whole creatures roster in rows, idling, beside a 2.4 grey hero, at the game camera (32 degrees): one image.
  blender -b --factory-startup -P tools/creatures/lineup.py -- OUT.png PX [HD]
PX 34 is the kit's close camera; 7.5 puts the hero at 18 px (the far zoom). Without HD the frame is rendered at PX and
blown up 3x with no smoothing, like the pixel pass; with HD it is rendered at 4x, smooth."""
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
OUT, PX = argv[0], float(argv[1]); BLOW = int(argv[2]) if len(argv) > 2 else 3; HD = False
TURN = math.radians(-35)   # every piece turned three-quarters to the camera
meta = json.load(open(os.path.join(ROOT, 'export', 'kit.json')))['pieces']
B.clear(); sc = bpy.context.scene; sc.render.fps = 30
sc.render.engine = 'BLENDER_EEVEE'; sc.render.filter_size = 1.5 if HD else 0.0; sc.eevee.taa_render_samples = 16 if HD else 1; sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.55, 0.6, 0.7, 1)
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun); sun.data.energy = 3.2; sun.rotation_euler = (math.radians(50), 0, math.radians(-140))
gm = bpy.data.materials.new('g'); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.36, 0.42, 0.3, 1)
bpy.ops.mesh.primitive_plane_add(size=400); bpy.context.object.data.materials.append(gm)
ROWS = [
    ['hound_bramble_a', 'hound_brindle_a', 'boar_thornback_a', 'boar_gorebrow_a', 'bird_squallgull_a', 'wisp_cinder_a', 'minion_thrall_a', 'minion_spitter_a', 'minion_mite_a', 'undead_skull_crawler_a', 'minion_colossus_a'],
    ['slime_ling_a', 'slime_bog_a', 'slime_ember_a', 'slime_frost_a', 'slime_pearl_a', 'slime_blight_a', 'slime_brood_a', 'slime_spumeling_a', 'mushroom_sporeling_a', 'mushroom_puffcap_a', 'mushroom_rotcap_a', 'mushroom_glowcap_a', 'mushroom_shelfcap_a', 'mushroom_sporemother_a'],
    ['undead_rattlebones_a', 'undead_bonearcher_a', 'undead_shieldbearer_a', 'undead_bonecaller_a', 'undead_graveknight_a', 'bogfolk_archer_a', 'bogfolk_shaman_a', 'spirit_currents_a', 'spirit_depths_a', 'spirit_maelstrom_a', 'undead_lastkeeper_a'],
    ['boar_tusker_a', 'slime_bogking_a', 'mushroom_gillmother_a', 'undead_marrowlord_a', 'boss_ungrounded_a', 'boss_haldrask_a', 'boss_kelvast_a', 'boss_rime_a'],
]
REF, _, _ = B.armature('rig_ref', B.ADULT); REF.hide_render = True
HUM = cliplib.humanoid(B.LOOKS)
def hero(x, y):
    m = bpy.data.materials.get('hero') or bpy.data.materials.new('hero'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.5, 0.5, 0.55, 1)
    for loc, sz in (((0.17, 0, 0.5), (0.2, 0.22, 1.0)), ((-0.17, 0, 0.5), (0.2, 0.22, 1.0)), ((0, 0, 1.4), (0.62, 0.34, 0.85)), ((0.42, 0, 1.25), (0.16, 0.16, 0.8)), ((-0.42, 0, 1.25), (0.16, 0.16, 0.8))):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(loc[0] + x, loc[1] + y, loc[2])); o = bpy.context.object; o.scale = sz; o.data.materials.append(m)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.28, location=(x, y, 2.12), segments=10, ring_count=6); bpy.context.object.data.materials.append(m)
def place_creature(name, x, y):
    before = set(bpy.data.objects); acts0 = set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, 'export', 'creatures', name + '.glb'))
    new = [o for o in bpy.data.objects if o not in before]
    ao = [o for o in new if o.type == 'ARMATURE'][0]
    if ao.animation_data:
        for t in list(ao.animation_data.nla_tracks): ao.animation_data.nla_tracks.remove(t)
    idle = [a for a in bpy.data.actions if a not in acts0 and a.name.split('_rig')[0].split('.')[0] == 'idle']
    if idle: ao.animation_data_create(); ao.animation_data.action = idle[0]; ao.animation_data.action_slot = idle[0].slots[0]
    for o in new:
        if o.parent is None: o.location.x += x; o.location.y += y; o.rotation_mode = 'XYZ'; o.rotation_euler.z += TURN
def place_figure(fid, x, y):
    if fid in undead.FOES: k = undead.FOES[fid][0]; body = undead.body_of(k); M, _ = undead.figure_mesh(fid)
    else: k = 1.0; M, _, body = undead.folk_mesh(fid)
    arm, F, J = B.armature('rig_' + fid, body); B.mesh_object('mesh_' + fid, M, arm)
    for it in meta[fid]['items']:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, 'export', meta[it]['path']))
        for io in [o for o in bpy.data.objects if o not in before and o.type == 'MESH']:
            s = meta[it]['socket']; io.parent = arm; io.parent_type = 'BONE'; io.parent_bone = s
            io.matrix_parent_inverse = Matrix.Translation((0, -arm.data.bones[s].length, 0)); io.rotation_euler = Euler((-math.pi / 2, 0, 0)); io.location = (0, 0, 0)
    act = B.bake_action(REF, 'idle_' + fid, B.ADULT, HUM['idle']['samples'], 30)
    arm.animation_data_create(); arm.animation_data.action = act; arm.animation_data.action_slot = act.slots[0]
    arm.location = (x, y, 0); arm.rotation_euler.z = TURN
y = 0.0; width = 0.0; ymax = 0.0
for r, row in enumerate(ROWS):
    depth = max((meta[n]['footprint'][1] if 'footprint' in meta[n] else 1.2 * meta[n].get('motion_scale', 1)) for n in row)
    x = 0.0; hero(x, y); x += 1.4
    for n in row:
        fw = meta[n]['footprint'][0] if 'footprint' in meta[n] else 1.3 * meta[n].get('motion_scale', 1)
        x += fw / 2 + 0.35
        (place_figure if meta[n]['slot'] == 'figure' else place_creature)(n, x, y)
        x += fw / 2 + 0.35
    width = max(width, x); y += depth + 2.6; ymax = y
sc.frame_set(1)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
el = math.radians(32); d = Vector((0, -math.cos(el), math.sin(el)))
cx, cy = width / 2, ymax / 2 - 1.3
cam.location = Vector((cx, cy, 1.5)) + d * 80; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
Wu = width + 1.0; Hu = ymax * math.sin(el) + 7.5
cam.data.ortho_scale = max(Wu, Hu)
k = 4 if HD else 1
sc.render.resolution_x, sc.render.resolution_y = int(Wu * PX) * k, int(Hu * PX) * k
p = os.path.join(bpy.app.tempdir, 'l.png'); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
im = bpy.data.images.load(p); ww, hh = im.size; a = np.array(im.pixels[:], np.float32).reshape(hh, ww, 4); bpy.data.images.remove(im)
if BLOW > 1: a = a.repeat(BLOW, 0).repeat(BLOW, 1)
img = bpy.data.images.new('o', a.shape[1], a.shape[0], alpha=True); img.pixels = a.ravel(); img.filepath_raw = OUT; img.file_format = 'PNG'; img.save()
print('LINEUP', OUT, a.shape[1], a.shape[0])
