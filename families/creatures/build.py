"""Family: creatures. Dawnmere's foes and beasts that aren't people: hounds, boars, slimes, wisps (and, as the roster
grows, mushrooms, the wraith's minions, the undead and the bosses), each a skinned piece with its own skeleton and
its clips baked in. Humanoid foes come from the figures family's body and gear instead.

  blender -b -P families/creatures/build.py     (or: make build FAMILY=creatures)

Each piece is one GLB: an armature (named after the piece), a mesh skinned to it, and one glTF animation per clip.
Parts are convex hulls placed by hand (rig.py), skinned rigidly to one bone, or with weights blended up a soft
body (slimes). Materials are palette ramps; each ramp's material samples a five-texel strip of that ramp's steps
(textures/creatures/steps_<ramp>.png, drawings .8xx), so a part's step is its value block. See README.md."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'shared'))
sys.path.insert(0, HERE)
import kitlib
from kitlib import *
import rig
import beasts, slimes, wisps, mushrooms, minions, giants, birds, spirits, undead_items
import subprocess, json

MODULES = [beasts, slimes, wisps, mushrooms, minions, giants, birds, spirits]
META = {'pieces': {}}

def size_of(ao):
    me = [c for c in ao.children if c.type == 'MESH'][0].data
    vs = [v.co for v in me.vertices]
    x0, x1 = min(v.x for v in vs), max(v.x for v in vs); y0, y1 = min(v.y for v in vs), max(v.y for v in vs)
    z0, z1 = min(v.z for v in vs), max(v.z for v in vs)
    return [round(max(x1 - x0, y1 - y0), 2), round(z1, 2)], [round(x1 - x0, 2), round(y1 - y0, 2)]

def build():
    rig.draw_steps(rig.STEP_RAMPS)
    objs = []
    for mod in MODULES:
        for cr in mod.build():
            ao = rig.build_creature(cr)
            size, fp = size_of(ao)
            m = {'slot': 'creature', 'size': size, 'footprint': fp, 'facing': [0, 0, 1],
                 'origin': 'between its feet (or under its body) on the ground; faces +Z in glTF'}
            m.update(cr.meta)
            META['pieces'][cr.name] = m
            objs.append(ao)
    for name, (socket, parts, fam, points) in undead_items.build().items():
        rig.build_item(name, parts)
        META['pieces'][name] = {'slot': 'figure_item', 'socket': socket, 'family': fam, 'hand': 'off' if socket == 'socket_shield' else 'main',
                                'points': points, 'look': 'undead'}
        rig.EXTRA.append(name)
    # the humanoid undead: figures-family bodies written by its exact glTF writer (undead.py, pure Python; Blender's own
    # interpreter, so every machine runs the same one)
    got = subprocess.run([sys.executable, os.path.join(HERE, 'undead.py'), rig.STAGE], check=True, capture_output=True, text=True).stdout
    for name, m in json.loads(got).items():
        META['pieces'][name] = m; rig.EXTRA.append(name)
    return objs

def layer(name, m, lo, hi): return 'whole'

kitlib.export = rig.export_creatures
if __name__ == '__main__':
    run('creatures', build, META, layer=layer)
