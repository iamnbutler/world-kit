"""Review sheets for the figures family, rendered in Blender from the same build code (no GLB round trip):
  blender -b --factory-startup -P tools/figures/look.py -- lineup OUT.png [tier] [yaw]     (LOOKS=a,b,... picks the looks)
  blender -b --factory-startup -P tools/figures/look.py -- clips OUT.png <look> [tier] [clip,clip,...]
  blender -b --factory-startup -P tools/figures/look.py -- turn OUT.png <look> [tier]
The camera is the kit's: orthographic, 32 degrees above the horizon, 34 px per world unit (scale=1), sharp. A lineup
renders every look side by side; clips renders one look, a row per clip, 8 moments across each; turn renders 8 yaws.
For the pixel pass and the real game camera, use the rig (make figures)."""
import bpy, os, sys, math
from mathutils import Matrix, Vector, Euler
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'families', 'figures'))
import build as B
import rig, garments, clips as cliplib, items as itemkit
import numpy as np

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
MODE, OUT = argv[0], argv[1]
PX = int(os.environ.get("PX", 34))

def scene_setup(w, h, ortho):
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_WORKBENCH'
    sh = sc.display.shading
    sh.light = 'STUDIO'; sh.color_type = 'TEXTURE'; sh.show_shadows = True; sh.shadow_intensity = 0.35
    sh.show_object_outline = True; sh.object_outline_color = (0.07, 0.06, 0.1)
    sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    sc.world = sc.world or bpy.data.worlds.new('w'); sc.world.color = (0.36, 0.42, 0.33)
    sc.display.render_aa = 'OFF' if ortho < 0 else '8'
    cam = bpy.data.cameras.new('cam'); cam.type = 'ORTHO'; cam.ortho_scale = abs(ortho)
    co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
    return co

def aim(co, target, yaw_deg=0, elev=32, dist=40):
    """the camera looking at target from the figure's front (-Y in Blender) turned by yaw, elev above the horizon"""
    y, e = math.radians(yaw_deg), math.radians(elev)
    d = Vector((math.sin(y) * math.cos(e), -math.cos(y) * math.cos(e), math.sin(e)))
    co.location = Vector(target) + d * dist
    co.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()

def ground():
    me = bpy.data.meshes.new('ground'); me.from_pydata([(-200, -200, 0), (200, -200, 0), (200, 200, 0), (-200, 200, 0)], [], [(0, 1, 2, 3)])
    ob = bpy.data.objects.new('ground', me); bpy.context.scene.collection.objects.link(ob)
    m = bpy.data.materials.new('groundm'); m.diffuse_color = (0.34, 0.4, 0.3, 1); me.materials.append(m)

def hang(arm, nm, IM, socket):
    IM.v = [[-p[0], p[1], p[2]] for p in IM.v]
    io = B.mesh_object(f'{nm}_{arm.name}', IM, None, reverse=False)
    io.parent = arm; io.parent_type = 'BONE'; io.parent_bone = socket
    bl = arm.data.bones[socket].length
    io.matrix_parent_inverse = Matrix.Translation((0, -bl, 0))
    io.rotation_euler = Euler((-math.pi / 2, 0, 0))
    return io

def place_figure(look_id, tier, at=(0, 0, 0), armor=None, name=None, holds=None):
    """holds: a clip's tools {socket: piece}; the look's own items on those sockets are left off"""
    L = B.LOOKS[look_id]; armor = armor or L['look']['loadout']['armor']; holds = holds or {}
    item_look = L.get('_template', look_id)   # a folk figure holds its template's items
    arm, F, J = B.armature(name or f'rig_{look_id}_{tier}_{at[0]:.1f}', L['body'])
    M = garments.figure(J, rig.pose(), L['look'], {'head': tier, 'torso': tier, 'legs': tier}, armor)
    ob = B.mesh_object(f'mesh_{arm.name}', M, arm)
    TL = B.LOOKS[item_look]
    for iid, it in TL['look']['items'].items():
        held = B.held_items(item_look, TL)
        for nm, IM, socket in itemkit.build(item_look, iid, it, TL):
            if nm not in held or socket in holds: continue
            hang(arm, nm, IM, socket)
    import town
    for nm, iid, socket, hand, IM in town.items():
        if holds.get(socket) == nm: hang(arm, nm, IM, socket)
    arm.location = at
    for m in bpy.data.materials:
        m.use_backface_culling = False
    return arm, L

def act_for(arm, L, clip):
    c = cliplib.clips_for(L['_id'], L)[clip] if isinstance(clip, str) else clip
    return B.bake_action(arm, f'{arm.name}_{clip}', L['body'], c['samples'], 30), c

def render(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)

def load(path):
    im = bpy.data.images.load(path); w, h = im.size
    a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4); bpy.data.images.remove(im); return a

def save(arr, path):
    h, w = arr.shape[:2]; im = bpy.data.images.new('out', w, h, alpha=True)
    im.pixels = arr.ravel().tolist(); im.filepath_raw = path; im.file_format = 'PNG'; im.save()

for k, v in B.LOOKS.items(): v['_id'] = k
import folk
FOLK = []
for nm, FL, t, desc in folk.generate(B.LOOKS):   # the folk (folk.py), placed by piece name: figure_folk_01 ...
    B.LOOKS[nm] = dict(FL, _id=t, _template=t); FOLK.append(nm)
looks = os.environ['LOOKS'].split(',') if os.environ.get('LOOKS') else cliplib.HEROES + cliplib.FOES
if looks == ['folk']: looks = FOLK
if looks == ['town']: looks = [k for k, v in B.LOOKS.items() if v.get('kind') == 'townsfolk' and not k.startswith('figure_folk_')]
B.clear()
bpy.context.scene.render.fps = 30

if MODE == 'lineup':
    tier = argv[2] if len(argv) > 2 else 'medium'; yaw = float(argv[3]) if len(argv) > 3 else 20
    tiers = ['light', 'medium', 'heavy'] if tier == 'all' else [tier]
    gap = 1.6; n = len(looks)
    for r, t in enumerate(tiers):
        for i, lk in enumerate(looks):
            arm, L = place_figure(lk, t, ((i - (n - 1) / 2) * gap, r * 2.2, 0))
            act_for(arm, L, os.environ.get('CLIP', 'idle'))
    bpy.context.scene.frame_set(int(os.environ.get('FRAME', 0)))
    ground()
    W = int((n * gap + 1) * PX); H = int((2.2 * len(tiers) + 1.6) * PX * 0.95)
    co = scene_setup(W, H, W / PX); bpy.context.scene.camera.data.ortho_scale = W / PX
    aim(co, (float(os.environ.get('CX', 0)), 1.1 * len(tiers), float(os.environ.get('CZ', 1.2))), yaw)
    if os.environ.get('ZOOM'): co.data.ortho_scale /= float(os.environ['ZOOM'])
    render(OUT)

elif MODE == 'grid':
    # townsfolk and crowds: the looks wrapped into rows of PER (default 9), seen at the kit camera from yaw
    yaw = float(argv[2]) if len(argv) > 2 else 0; per = int(os.environ.get('PER', 9)); gap = 1.5; dz = 2.4
    nr = (len(looks) + per - 1) // per
    for i, lk in enumerate(looks):
        r, c = divmod(i, per)
        arm, L = place_figure(lk, 'medium', ((c - (per - 1) / 2) * gap, r * dz, 0))
        act_for(arm, L, os.environ.get('CLIP', 'idle'))
    bpy.context.scene.frame_set(int(os.environ.get('FRAME', 0)))
    ground()
    W = int((per * gap + 0.6) * PX); H = int((dz * nr * math.sin(math.radians(32)) + 3.4) * PX)
    co = scene_setup(W, H, W / PX)
    aim(co, (0, dz * (nr - 1) / 2, 1.2), yaw)
    render(OUT)

elif MODE == 'turn':
    lk = argv[2]; tier = argv[3] if len(argv) > 3 else 'medium'
    arm, L = place_figure(lk, tier); ground()
    act_for(arm, L, 'idle')
    bpy.context.scene.frame_set(0)
    cw, ch = int(2.2 * PX * 1.4), int(3.0 * PX * 1.4)
    co = scene_setup(cw, ch, 2.2 * 1.4 / 1.4 * 1.4)
    co.data.ortho_scale = cw / (PX * 1.4)
    cells = []
    for y in range(0, 360, 45):
        aim(co, (0, 0, 1.15), y); p = f'/tmp/_turn_{y}.png'; render(p); cells.append(load(p))
    save(np.concatenate(cells, axis=1), OUT)

elif MODE == 'clips':
    lk = argv[2]; tier = argv[3] if len(argv) > 3 else 'medium'
    # `humanoid`: the shared library, played by the Vanguard
    all_clips = cliplib.humanoid(B.LOOKS) if lk == 'humanoid' else cliplib.clips_for(lk, B.LOOKS[lk])
    if lk == 'humanoid': lk = 'vanguard'
    L = B.LOOKS[lk]
    names = argv[4].split(',') if len(argv) > 4 else list(all_clips)
    ground()
    S = 1.25   # zoom over the kit camera
    cw, ch = int(3.2 * PX * S), int(3.0 * PX * S)
    co = scene_setup(cw, ch, 3.2); co.data.ortho_scale = cw / (PX * S)
    rows = []
    for name in names:
        c = all_clips[name]
        for o in list(bpy.data.objects):
            if o.name not in ('ground', 'cam'): bpy.data.objects.remove(o)
        arm, _ = place_figure(lk, tier, holds=c.get('holds'))
        act = B.bake_action(arm, f'{lk}_{name}', L['body'], c['samples'], 30)
        nf = len(c['samples']) - 1
        row = []
        for j in range(8):
            fr = round(j * nf / 7) if nf else 0
            bpy.context.scene.frame_set(fr)
            aim(co, (0, 0.2, 1.0), float(os.environ.get('YAW', 30)))
            p = f'/tmp/_clip_{j}.png'; render(p); a = load(p)
            if c['beats'].get('impact') is not None and abs(fr / 30 - c['beats']['impact']) < 0.5 / 7 * c['dur'] + 1e-6:
                a[:4, :, :3] = [0.9, 0.3, 0.2]   # a red bar over the frame nearest the impact beat
            row.append(a)
        # the clip's name: a dark band down the left edge, one notch per letter is no use; the order is the docs' list
        rows.append(np.concatenate(row, axis=1))
        print('ROW', name)
    save(np.concatenate(rows[::-1], axis=0), OUT)
    open(OUT + '.txt', 'w').write('\n'.join(names) + '\n')
