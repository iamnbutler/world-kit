"""Review sheets for skinned creatures, rendered in Blender at the game camera (orthographic, 32° above the horizon)
from the exported GLBs: one row per piece, one cell per clip moment, a 2.4 grey hero column for scale.

  blender -b -P families/creatures/sheet.py -- OUT.png [--px N] [--hd] [--yaw DEG] [--cols idle,move@0.3,...] piece ...

--px: screen pixels per world unit (34 is the kit camera, close; 7.5 puts the hero at 18 px, the far zoom).
Without --hd each cell is rendered at that size with no anti-aliasing and blown up 3x, like the pixel pass;
with --hd it is rendered at 4x with anti-aliasing (the stylised full-resolution look).
A column is clip@fraction (of its duration); the default set shows idle, move, attack's tell and impact, cast,
hit and death's last frame. Not part of the build; renders go wherever OUT says (renders/ is not committed)."""
import bpy, sys, os, json, math
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv.pop(0)
PX, HD, YAW, COLS, BG = 34.0, False, -30.0, None, (0.36, 0.42, 0.3)
pieces = []
while argv:
    a = argv.pop(0)
    if a == '--px': PX = float(argv.pop(0))
    elif a == '--hd': HD = True
    elif a == '--yaw': YAW = float(argv.pop(0))
    elif a == '--cols': COLS = argv.pop(0).split(',')
    else: pieces.append(a)
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
meta = json.load(open(os.path.join(ROOT, 'export', 'creatures', 'kit.json')))['pieces']
if not pieces or pieces == ['all']: pieces = sorted(meta)

DEFAULT = ['idle@0', 'run@0.3', 'attack@tell', 'attack@impact', 'cast@0.6', 'hurt@0.15', 'dead@1']
cols = COLS or DEFAULT

for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
sc.render.film_transparent = False
sc.render.filter_size = 1.5 if HD else 0.0
sc.eevee.taa_render_samples = 16 if HD else 1
sc.render.image_settings.file_format = 'PNG'
sc.view_settings.view_transform = 'Standard'
world = bpy.data.worlds.new('w'); sc.world = world
world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (0.55, 0.6, 0.7, 1); world.node_tree.nodes['Background'].inputs[1].default_value = 0.9
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = 3.2; sun.rotation_euler = (math.radians(50), 0, math.radians(-140))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'
gm = bpy.data.materials.new('ground'); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*BG, 1)
gm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 1
bpy.ops.mesh.primitive_plane_add(size=60); ground = bpy.context.object; ground.data.materials.append(gm)

def hero():
    m = bpy.data.materials.new('hero'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.5, 0.5, 0.55, 1)
    objs = []
    for loc, sz in (((0.17, 0, 0.5), (0.2, 0.22, 1.0)), ((-0.17, 0, 0.5), (0.2, 0.22, 1.0)), ((0, 0, 1.4), (0.62, 0.34, 0.85)), ((0.42, 0, 1.25), (0.16, 0.16, 0.8)), ((-0.42, 0, 1.25), (0.16, 0.16, 0.8))):
        bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.scale = sz; o.data.materials.append(m); objs.append(o)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.28, location=(0, 0, 2.12), segments=10, ring_count=6); o = bpy.context.object; o.data.materials.append(m); objs.append(o)
    return objs

def aim(target, span_w, span_h, w_px, h_px):
    el = math.radians(32); yaw = math.radians(YAW)
    d = Vector((math.sin(yaw) * math.cos(el), -math.cos(yaw) * math.cos(el), math.sin(el)))
    cam.location = Vector(target) + d * 40
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    cam.data.ortho_scale = max(w_px, h_px) / PX
    sc.render.resolution_x, sc.render.resolution_y = w_px * (4 if HD else 1), h_px * (4 if HD else 1)

def render_cell():
    path = os.path.join(bpy.app.tempdir, 'cell.png')
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size
    a = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1]
    bpy.data.images.remove(img)
    return a

def frac_of(m, clip, f):
    c = m['clips'].get(clip)
    if not c: return None
    if f == 'tell': return max(0.0, (c.get('beats', {}).get('impact', c['dur'] * 0.4) - 0.07)) / c['dur']
    if f == 'impact': return c.get('beats', {}).get('impact', c['dur'] * 0.5) / c['dur']
    return float(f)

rows = []
for name in pieces:
    m = meta[name]
    before = set(bpy.data.objects); acts0 = set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, 'export', 'creatures', name + '.glb'))
    new = [o for o in bpy.data.objects if o not in before]
    ao = [o for o in new if o.type == 'ARMATURE'][0]
    acts = {a.name.split('|')[-1].split('_' + ao.name)[0].split('.')[0]: a for a in bpy.data.actions if a not in acts0}
    if ao.animation_data:
        for t in list(ao.animation_data.nla_tracks): ao.animation_data.nla_tracks.remove(t)
    else: ao.animation_data_create()
    w_u, h_u = m['size'][0], m['size'][1] + (m.get('hover', 0) if any(c.split('@')[0] in ('fly', 'takeoff', 'fly_cast', 'land') for c in cols) else 0)
    span = max(w_u * 1.15, h_u * 1.25 + 0.6, 2.8)
    cw = int(math.ceil(span * PX / 2) * 2); ch = int(math.ceil(max(h_u * 1.2 + 0.8, 2.9) * PX * 0.95 / 2) * 2)
    tgt = (0, 0, min(h_u, 4.0) * 0.48 if h_u < 3.5 else h_u * 0.45)
    cells = []
    for o in new: o.hide_render = True
    hs = hero()
    aim(tgt, span, span, cw, ch); cells.append(render_cell())
    for o in hs: bpy.data.objects.remove(o)
    for o in new: o.hide_render = False
    for col in cols:
        clip, f = (col.split('@') + ['0'])[:2]
        fr = frac_of(m, clip, f)
        if fr is None or clip not in acts:
            cells.append(np.zeros((ch, cw, 4), np.float32) + np.array([*BG, 1.0], np.float32) * 0.6); continue
        act = acts[clip]
        ao.animation_data.action = act
        if hasattr(ao.animation_data, 'action_slot') and act.slots: ao.animation_data.action_slot = act.slots[0]
        f0, f1 = act.frame_range
        sc.frame_set(int(round(f0 + (f1 - f0) * fr)))
        aim(tgt, span, span, cw, ch)
        cells.append(render_cell())
    rows.append(cells)
    for o in new: bpy.data.objects.remove(o)

K = 1 if HD else 3
W = max(sum(c.shape[1] for c in r) for r in rows)
Hh = sum(max(c.shape[0] for c in r) for r in rows)
sheet = np.ones((Hh, W, 4), np.float32) * np.array([*BG, 1], np.float32)
y = 0
for r in rows:
    x = 0; rh = max(c.shape[0] for c in r)
    for c in r:
        sheet[y:y + c.shape[0], x:x + c.shape[1]] = c; x += c.shape[1] + 0
    y += rh
if not HD: sheet = sheet.repeat(K, axis=0).repeat(K, axis=1)
img = bpy.data.images.new('sheet', sheet.shape[1], sheet.shape[0], alpha=True)
img.pixels = sheet[::-1].ravel()
img.filepath_raw = OUT; img.file_format = 'PNG'; img.save()
print('SHEET', OUT, sheet.shape[1], 'x', sheet.shape[0], 'cols: hero,', ','.join(cols))
