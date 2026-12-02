# The Cycles reference: a scene exported from the rig (rig/styles/capture.ts --glb) rendered with path tracing, at the
# same cameras as every other style. Real bounce light, soft sun shadows and sky light; no post beyond the denoiser.
#
#   blender -b --factory-startup -P rig/styles/cycles.py -- <glb dir> <scene> <out dir> [samples]
#
# The ground and water come in as plain meshes (__ground, __water); their colour is the top-down bake the export wrote
# (<scene>-ground.png), mapped by world position.
import bpy, json, math, os, sys
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
GLB_DIR, NAME, OUT = argv[0], argv[1], argv[2]
SAMPLES = int(argv[3]) if len(argv) > 3 else 128
OUT_W, OUT_H = 1600, 1000
meta = json.load(open(os.path.join(GLB_DIR, NAME + '.json')))
W, D = meta['size']

for o in list(bpy.data.objects): bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=os.path.join(GLB_DIR, NAME + '.glb'))

def t2b(v):   # three.js (y up, z south) to Blender (z up, y north)
    return Vector((v[0], -v[2], v[1]))

bake = bpy.data.images.load(os.path.join(GLB_DIR, NAME + '-ground.png'))

def ground_material(name, water):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    bsdf = N['Principled BSDF']
    geo = N.new('ShaderNodeNewGeometry')
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'], sep.inputs[0])
    # u = (x + W/2) / W, v = (y + D/2) / D (north, +y in Blender, is the bake's top row)
    mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY_ADD'; mu.inputs[1].default_value = 1 / W; mu.inputs[2].default_value = 0.5
    mv = N.new('ShaderNodeMath'); mv.operation = 'MULTIPLY_ADD'; mv.inputs[1].default_value = 1 / D; mv.inputs[2].default_value = 0.5
    L.new(sep.outputs['X'], mu.inputs[0]); L.new(sep.outputs['Y'], mv.inputs[0])
    comb = N.new('ShaderNodeCombineXYZ'); L.new(mu.outputs[0], comb.inputs['X']); L.new(mv.outputs[0], comb.inputs['Y'])
    tex = N.new('ShaderNodeTexImage'); tex.image = bake; tex.interpolation = 'Linear'; tex.extension = 'EXTEND'
    L.new(comb.outputs[0], tex.inputs['Vector']); L.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.06 if water else 0.92
    bsdf.inputs['Specular IOR Level'].default_value = 0.6 if water else 0.25
    return m

gmat, wmat = ground_material('ground_bake', False), ground_material('water_bake', True)
seen = set()
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    if o.name.startswith('__ground') or o.name.startswith('__water'):
        o.data.materials.clear(); o.data.materials.append(wmat if o.name.startswith('__water') else gmat)
        continue
    has_col = len(o.data.color_attributes) > 0
    col_name = o.data.color_attributes[0].name if has_col else None
    for slot in o.material_slots:
        m = slot.material
        if not m or not m.use_nodes or (m.name, col_name) in seen: continue
        seen.add((m.name, col_name))
        nt = m.node_tree; N = nt.nodes; L = nt.links
        bsdf = next((n for n in N if n.type == 'BSDF_PRINCIPLED'), None)
        for n in N:
            if n.type == 'TEX_IMAGE': n.interpolation = 'Closest'
        if not bsdf: continue
        bsdf.inputs['Roughness'].default_value = 0.85
        bsdf.inputs['Metallic'].default_value = 0.0
        bsdf.inputs['Specular IOR Level'].default_value = 0.3
        if has_col:
            # the palette colour is in the vertex colours; the base colour (factor or drawing) multiplies it
            bc = bsdf.inputs['Base Color']
            vc = N.new('ShaderNodeVertexColor'); vc.layer_name = col_name
            mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
            if bc.is_linked:
                src = bc.links[0].from_socket
                if src.node.type == 'VERTEX_COLOR': continue
                L.new(src, mul.inputs['A'])
            else:
                mul.inputs['A'].default_value = tuple(bc.default_value)
            L.new(vc.outputs['Color'], mul.inputs['B'])
            L.new(mul.outputs['Result'], bc)

sc = bpy.context.scene
# sun from the scene's own day light
sd = t2b(meta['sun']['dir']).normalized()
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 4.2; sun.angle = math.radians(2.5)
c = meta['sun']['color'].lstrip('#'); sun.color = tuple((int(c[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))
so = bpy.data.objects.new('sun', sun); sc.collection.objects.link(so)
so.rotation_euler = (-sd).to_track_quat('-Z', 'Y').to_euler()
# sky: a soft blue dome (what the camera sees of it is replaced by the comparison's backdrop: film is transparent)
world = bpy.data.worlds.new('sky'); sc.world = world; world.use_nodes = True
bgn = world.node_tree.nodes['Background']
sky = meta['sky'].lstrip('#'); bgn.inputs['Color'].default_value = (*[(int(sky[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)], 1)
bgn.inputs['Strength'].default_value = 1.1

sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 6
sc.render.film_transparent = True
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = OUT_W, OUT_H, 100
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'
sc.view_settings.exposure = 0.0

cd = bpy.data.cameras.new('cam'); cd.type = 'ORTHO'; cd.clip_start = 1; cd.clip_end = 200
cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
os.makedirs(OUT, exist_ok=True)
for s in meta['shots']:
    if len(argv) > 4 and s['view'] not in argv[4].split(','): continue
    yaw, el = math.radians(s['yaw']), math.radians(s['elevation'])
    fwd = (-math.sin(yaw) * math.cos(el), -math.sin(el), -math.cos(yaw) * math.cos(el))
    f = (s['focus'][0], s.get('focusY', 0), s['focus'][1])
    pos = [f[i] - fwd[i] * 70 for i in range(3)]
    cam.location = t2b(pos)
    cam.rotation_euler = t2b(fwd).to_track_quat('-Z', 'Y').to_euler()
    cd.ortho_scale = OUT_W / (s['ppu'] * 2)
    sc.render.filepath = os.path.join(OUT, f"{NAME}-{s['view']}-cycles-raw.png")
    bpy.ops.render.render(write_still=True)
    print('RENDERED', sc.render.filepath)
