"""Floating things on the wisp skeleton: a core that hovers, three flame tongues and a trail of sparks under it.
The cinder wisp: about 0.8 H overall, hovering with its core at 1.0."""
from rig import Creature, ell, cone, hull, limb
from motion import *

def wisp_bones(z=1.0):
    return [('root', (0, 0, 0), (0, 0, 0.3), None),
            ('core', (0, 0, z), (0, 0, z + 0.3), 'root'),
            ('flame_b', (0, 0.08, z + 0.15), (0, 0.3, z + 0.9), 'core'),
            ('flame_l', (0.14, 0.0, z + 0.12), (0.3, 0.12, z + 0.65), 'core'),
            ('flame_r', (-0.14, 0.0, z + 0.12), (-0.3, 0.12, z + 0.65), 'core'),
            ('sparks', (0, 0, z - 0.2), (0, 0, z - 0.5), 'core')]

def cinder_wisp(name='wisp_cinder_a'):
    z = 1.0
    cr = Creature(name, wisp_bones(z))
    cr.add('core', [ell('glow', (0, 0, z), (0.3, 0.28, 0.3), n=8, rings=3),
                    ell('autumn:0', (0.1, -0.27, z + 0.05), (0.04, 0.03, 0.06), n=5, rings=1), ell('autumn:0', (-0.1, -0.27, z + 0.05), (0.04, 0.03, 0.06), n=5, rings=1),
                    hull('autumn:3', [(0.3, 0.05, z - 0.05), (-0.3, 0.05, z - 0.05), (0.22, 0.25, z + 0.05), (-0.22, 0.25, z + 0.05), (0, 0.3, z - 0.2), (0, 0.05, z + 0.3), (0.2, -0.1, z + 0.2), (-0.2, -0.1, z + 0.2)])])
    cr.add('flame_b', [cone('autumn:3', (0, 0.1, z + 0.15), (0, 0.32, z + 0.95), 0.22, n=6), cone('autumn:1', (0, 0.26, z + 0.7), (0, 0.38, z + 1.05), 0.08, n=4)])
    for s, x in (('l', 1), ('r', -1)):
        cr.add(f'flame_{s}', [cone('autumn:2', (x * 0.14, 0.02, z + 0.1), (x * 0.33, 0.15, z + 0.7), 0.15, n=5), cone('autumn:1', (x * 0.28, 0.12, z + 0.55), (x * 0.38, 0.18, z + 0.82), 0.06, n=4)])
    cr.add('sparks', [ell('autumn:4', (0.08, 0.02, z - 0.4), (0.04, 0.04, 0.04), n=4, rings=1), ell('autumn:3', (-0.1, 0.08, z - 0.58), (0.035, 0.035, 0.035), n=4, rings=1),
                      ell('autumn:4', (0.02, -0.05, z - 0.75), (0.03, 0.03, 0.03), n=4, rings=1)])
    flick = lambda p, a: {'flame_b': R(a * S(p, 0.2), 0, 6 * S(p * 2)), 'flame_l': R(a * 0.7 * S(p, 0.35), 8 * S(p, 0.1), 0), 'flame_r': R(a * 0.7 * S(p, 0.5), -8 * S(p, 0.3), 0)}
    cr.clip('idle', 1.2, cyc(1.2, 8, lambda p: merge({'core': {'t': (0, 0, 0.07 * S(p)), 's': 1 + 0.05 * S(p, 0.12)}, 'sparks': T(0, 0, -0.06 * S(p * 2))}, flick(p, 8))))
    cr.clip('fidget', 0.9, keys((0, {}), (0.2, {'core': {'s': 1.18}, 'flame_b': {'s': 1.3}}), (0.32, {'core': {'s': 0.94}, 'flame_l': R(0, 20, 0)}),
                                (0.5, {'core': {'s': 1.05}, 'sparks': T(0.25, 0, 0.3)}), (0.9, {})), loop=False)
    cr.clip('walk', 0.96, cyc(0.96, 8, lambda p: merge({'core': RT((5, 0, 0), (0, 0, 0.06 * S(p))), 'flame_b': R(-16), 'flame_l': R(-12), 'flame_r': R(-12),
                                                        'sparks': T(0, 0.1, 0)}, flick(p, 7))), speed=1.5)
    cr.clip('run', 0.48, cyc(0.48, 6, lambda p: merge({'core': RT((12, 0, 0), (0, 0, 0.05 * S(p))), 'flame_b': R(-38), 'flame_l': R(-30), 'flame_r': R(-30),
                                                        'sparks': T(0, 0.25, 0.05)}, flick(p, 6))), speed=4.0)
    swell = {'core': {'s': 1.27, 't': (0, 0.05, 0.05)}, 'flame_b': {'s': 1.25}, 'flame_l': R(0, 14, 0), 'flame_r': R(0, -14, 0)}
    cr.clip('attack', 0.6, keys((0, {}), (0.18, swell), (0.26, merge(swell, {'core': {'s': 1.05}})), (0.32, {'core': RT((18, 0, 0), (0, -0.3, -0.05)), 'flame_b': R(-40), 'flame_l': R(-30), 'flame_r': R(-30)}),
                                (0.44, {'core': T(0, -0.1, 0), 'flame_b': R(-12)}), (0.6, {})), loop=False, beats={'impact': 0.32})
    cr.clip('cast', 0.28, keys((0, {}), (0.14, swell), (0.28, merge(swell, {'core': {'s': 1.04}}))), loop=False)
    cr.clip('channel', 0.24, keys((0, swell), (0.12, merge(swell, {'core': {'s': 1.06}}, flick(0.25, 10)))))
    cr.clip('release', 0.4, keys((0, swell), (0.05, {'core': RT((14, 0, 0), (0, -0.2, 0)), 'flame_b': R(-30)}), (0.2, {'core': {'s': 0.9}}), (0.4, {})), loop=False, beats={'release': 0.05})
    cr.clip('hurt', 0.34, keys((0, {}), (0.05, {'core': RT((-14, 0, 0), (0, 0.18, 0.06)), 'flame_b': R(25), 'flame_l': R(20), 'flame_r': R(20)}), (0.16, {'core': {'s': 0.9}}), (0.34, {})), loop=False)
    out = {'root': T(0, 0, -0.82), 'core': {'s': 0.45}, 'flame_b': {'s': 0.35}, 'flame_l': {'s': 0.3}, 'flame_r': {'s': 0.3}, 'sparks': {'s': 0.2}}
    cr.clip('dead', 1.0, keys((0, {}), (0.12, {'core': {'s': 1.3}, 'flame_b': {'s': 1.4}}), (0.35, {'core': {'s': 0.7}, 'root': T(0, 0, -0.3), 'flame_b': {'s': 0.6}}),
                               (0.7, merge(out, {'root': T(0, 0, 0.05)})), (1.0, out)), loop=False)
    cr.meta.update(skeleton='wisp', height=2.05, radius=0.6, foes=['cinder-wisp'], hover=z, corpse=False)
    return cr

def build():
    return [cinder_wisp()]
