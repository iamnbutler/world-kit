"""The Ebbkeeper's water spirits (new-game tools/art/spirits.mjs): every spirit is the same calm hooded ancestor, a solid
hood and shoulders over a water body that pours down into the dark binding pool it stands in. The side shows by shape
and value, never colour alone: Currents (they help) a mid hood over a light body, upright, the water held up;
Depths (they hinder or strike) a deep hood over dark water, heavier, a wider pool, the water reaching down and out.
On the `spirit` skeleton: root, pool, body (the water column), chest, head (the hood), arm_l, arm_r (water arms).
They never walk: bound where the Ebbkeeper stands (`rooted`), and leave nothing when they go (`corpse: false`)."""
import math
from rig import Creature, ell, cone, hull, lathe, limb
from motion import *

def spirit_bones(k):
    S_ = lambda p: tuple(c * k for c in p)
    return [('root', (0, 0, 0), (0, 0, 0.2), None), ('pool', (0, 0, 0), (0, 0, 0.1), 'root'), ('body', (0, 0, 0.05), S_((0, 0, 1.3)), 'root'),
            ('chest', S_((0, 0, 1.3)), S_((0, 0, 1.75)), 'body'), ('head', S_((0, 0, 1.75)), S_((0, 0, 2.2)), 'chest'),
            ('arm_l', S_((0.36, -0.05, 1.62)), S_((0.45, -0.3, 1.1)), 'chest'), ('arm_r', S_((-0.36, -0.05, 1.62)), S_((-0.45, -0.3, 1.1)), 'chest')]

def spirit(name, side, k=1.0, elite=False, foes=()):
    """side: 'currents' or 'depths'."""
    cur = side == 'currents'
    hood, hood_l, body, body2, face, eye, pool = (('shallows:2', 'shallows:3', 'shallows:3', 'shallows:4', 'shallows:0', 'shallows:4', 'shallows:1') if cur else
                                                  ('shallows:1', 'shallows:2', 'shallows:0', 'ink:1', 'ink:0', 'shallows:3', 'shallows:0'))
    rx = (0.62 if cur else 0.78) * k
    cr = Creature(name, spirit_bones(k))
    cr.add('pool', [lathe(pool, [(0.0, rx), (0.03, rx)], 12, sy=0.85), lathe('shallows:3' if cur else 'shallows:2', [(0.0, rx + 0.05), (0.045, rx + 0.05), (0.045, rx - 0.04), (0.0, rx - 0.04)], 12, sy=0.85)])
    # the water body pours down from the shoulders and flares into the pool; two pour streaks run down it
    w = 1.0 if cur else 1.15
    cr.add('body', [lathe(body, [(0.02, 0.48 * w * k), (0.3 * k, 0.3 * w * k), (0.8 * k, 0.24 * w * k), (1.3 * k, 0.3 * w * k), (1.4 * k, 0.32 * k)], 9),
                    limb(body2, (0.1 * k, -0.27 * k, 1.25 * k), (0.16 * k, -0.33 * k, 0.15 * k), 0.035 * k, 0.05 * k, n=4),
                    limb(body2, (-0.13 * k, -0.25 * k, 1.1 * k), (-0.22 * k, -0.36 * k, 0.12 * k), 0.03 * k, 0.045 * k, n=4)])
    cr.add('chest', [ell(hood, (0, 0.02 * k, 1.55 * k), (0.42 * k, 0.3 * k, 0.22 * k), n=10, rings=3)])   # shoulders, solid
    cr.add('head', [hull(hood_l, [(x * 0.27 * k, y * k, z * k) for x in (-1, 1) for y, z in ((-0.2, 1.72), (-0.24, 2.05), (0.05, 2.28), (0.22, 2.1), (0.2, 1.72))] + [(0, -0.1 * k, 2.32 * k)]),   # the hood
                    hull(face, [(x * 0.17 * k, y * k, z * k) for x in (-1, 1) for y, z in ((-0.255, 1.78), (-0.27, 2.02), (-0.14, 2.04), (-0.14, 1.78))]),                      # the dark face
                    ell(eye, (0.075 * k, -0.27 * k, 1.94 * k), (0.03 * k, 0.015 * k, 0.025 * k), n=4, rings=1), ell(eye, (-0.075 * k, -0.27 * k, 1.94 * k), (0.03 * k, 0.015 * k, 0.025 * k), n=4, rings=1)])
    for s, x in (('l', 1), ('r', -1)):
        held = [limb(body, (x * 0.36 * k, -0.05 * k, 1.6 * k), (x * 0.45 * k, -0.3 * k, 1.1 * k), 0.09 * k, 0.07 * k, n=5)]
        if cur:   # the water held up and offered: a bowl of it in front
            held.append(ell(body2, (x * 0.28 * k, -0.42 * k, 1.12 * k), (0.12 * k, 0.1 * k, 0.08 * k), n=6, rings=1))
        else:     # the water reaching down and out: a tendril to the pool
            held.append(cone(body, (x * 0.45 * k, -0.3 * k, 1.12 * k), (x * 0.7 * k, -0.45 * k, 0.15 * k), 0.07 * k, n=4))
        cr.add(f'arm_{s}', held)
    if elite:   # Still Water and the Maelstrom carry one small gold accent; the Maelstrom a vortex round it
        cr.add('head', [ell('gold:3', (0, -0.22 * k, 2.2 * k), (0.06 * k, 0.03 * k, 0.05 * k), n=5, rings=1)])
        cr.add('pool', [hull('shallows:2', [(r * math.cos(math.radians(t + 50 * z)), r * 0.85 * math.sin(math.radians(t + 50 * z)), z) for r, z in ((rx * 1.15, 0.05), (rx * 0.95, 0.5 * k)) for t in range(0, 360, 45)] )])
    # clips (spirits.mjs, the v1/v2 rows): no vertical bob; the held water moves on its own period
    arms = lambda p, a: {'arm_l': R(a * S(p), 0, 4 * S(p, 0.25)), 'arm_r': R(a * S(p, 0.5), 0, -4 * S(p, 0.75))}
    cr.clip('idle', 1.6, cyc(1.6, 8, lambda p: merge(arms(p, 6), {'body': R(0, 1.5 * S(p, 0.3), 0), 'head': R(1.5 * S(p, 0.1))})))
    cr.clip('fidget', 1.0, keys((0, {}), (0.3, {'head': R(-10), 'arm_l': R(-30), 'arm_r': R(-30)}), (0.6, {'head': R(-12), 'arm_l': R(-34), 'arm_r': R(-34)}), (1.0, {})), loop=False)
    sunk = {'body': {'s': (1.25, 1.25, 0.05)}, 'pool': {'s': 1.15}}
    cr.clip('spawn', 0.9, keys((0, merge(sunk, {'pool': {'s': 0.2}})), (0.3, merge(sunk, {'pool': {'s': 1.0}})), (0.65, {'body': {'s': (0.95, 0.95, 1.08)}}), (0.9, {})), loop=False)   # rises out of the pool
    slump = {'chest': R(16), 'head': R(14), 'body': {'s': (1.08, 1.08, 0.88)}, 'arm_l': R(15), 'arm_r': R(15)}
    cr.clip('unsettled', 0.6, keys((0, slump), (0.15, merge(slump, {'body': R(0, 4, 0)})), (0.3, slump), (0.45, merge(slump, {'body': R(0, -4, 0)}))))   # loop while disturbed
    wind = {'chest': R(-10), 'arm_l': R(-60, 0, 20), 'arm_r': R(-60, 0, -20), 'head': R(-6)}
    lash = {'chest': R(14), 'arm_l': R(-80, 0, -10), 'arm_r': R(-80, 0, 10), 'head': R(6)}
    cr.clip('attack', 0.46, keys((0, {}), (0.12, wind), (0.2, lash), (0.32, merge(lash, {'chest': R(-4)})), (0.46, {})), loop=False, beats={'impact': 0.2})
    cr.clip('cast', 0.3, keys((0, {}), (0.3, wind)), loop=False)
    cr.clip('channel', 0.4, keys((0, wind), (0.2, merge(wind, arms(0.25, 6)))))
    cr.clip('release', 0.4, keys((0, wind), (0.08, lash), (0.4, {})), loop=False, beats={'release': 0.08})
    cr.clip('hurt', 0.3, keys((0, {}), (0.06, {'body': RT((0, 6, 0), (0, 0.05, 0)), 'head': R(-8)}), (0.15, {'body': R(0, -4, 0)}), (0.3, {})), loop=False)
    cr.clip('dead', 0.9, keys((0, {}), (0.12, {'head': R(-14), 'body': {'s': (0.95, 0.95, 1.08)}}), (0.5, merge(sunk, {'chest': R(10)})), (0.9, merge(sunk, {'pool': {'s': 0.3}}))), loop=False)
    cr.meta.update(skeleton='spirit', side=side, foes=list(foes), rooted=True, corpse=False, height=round(2.32 * k, 2), radius=round(rx, 2),
                   note='never walks; dead sinks it back into its pool and the pool soaks away (nothing is left)')
    return cr

CURRENTS = ['spirit-quickwater', 'spirit-swiftwater', 'spirit-hastewater', 'spirit-turning-tide', 'spirit-mist', 'spirit-wellspring', 'spirit-still-water']
DEPTHS = ['spirit-lash-spirit', 'spirit-torrent-spirit', 'spirit-dragwater', 'spirit-murk', 'spirit-cold-water', 'spirit-brackwater']

def build():
    return [spirit('spirit_currents_a', 'currents', foes=CURRENTS), spirit('spirit_depths_a', 'depths', foes=DEPTHS),
            spirit('spirit_maelstrom_a', 'depths', k=1.2, elite=True, foes=['spirit-maelstrom'])]
