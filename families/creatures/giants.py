"""The giant bosses on the `giant` skeleton (hips, chest, head, jaw, two-bone arms, and legs when it walks):
Kelvast the Undertow (wreck and stone, waist-deep in a blowhole), Haldrask the Cairnbreaker (stacked boulders) and
Old Rime (packed snow on a drift). Sizes from new-game's boss art: Kelvast 2.5 H above the water, Haldrask 2.8 H,
Old Rime 3 H (H = 2.4). Kelvast and Rime are rooted (`rooted: true`): no walk or run."""
import math
from rig import Creature, ell, cone, hull, lathe, limb, boxp, mirror
from motion import *

def giant_bones(d, legs=False):
    """d: hips (z), chest (z), head (pos), shoulder (pos, left side), elbow, hand, and for legs hip_x and knee."""
    b = [('root', (0, 0, 0), (0, 0, 0.5), None),
         ('hips', (0, 0, d['hips']), (0, 0, d['hips'] + 0.5), 'root'),
         ('chest', (0, 0, d['chest']), (0, 0, d['chest'] + 0.5), 'hips'),
         ('head', d['head'], d['head'], 'chest'),
         ('jaw', d['jaw'], d['jaw'], 'head')]
    for side, x in (('l', 1), ('r', -1)):
        sh, el, ha = [(x * p[0], p[1], p[2]) for p in (d['shoulder'], d['elbow'], d['hand'])]
        b += [(f'arm_{side}_up', sh, el, 'chest'), (f'arm_{side}_lo', el, ha, f'arm_{side}_up')]
        if legs:
            b += [(f'leg_{side}', (x * d['hip_x'], 0, d['hips']), (x * d['hip_x'], 0, 0), 'hips')]
    return b

def giant_clips(cr, k, legs=False, idle_dur=2.0):
    cr.clip('idle', idle_dur, cyc(idle_dur, 8, lambda p: {'chest': {'r': (-1.5 * S(p), 0, 0), 's': (1 + 0.012 * S(p), 1 + 0.012 * S(p), 1 + 0.02 * S(p))}, 'head': R(2 * S(p, 0.15)),
                                                         'arm_l_up': R(-2 * S(p, 0.25), 0, 2 * S(p, 0.25)), 'arm_r_up': R(-2 * S(p, 0.25), 0, -2 * S(p, 0.25))}))
    cr.clip('fidget', 1.5, keys((0, {}), (0.4, {'head': R(0, 0, 30), 'chest': R(0, 0, 8)}), (0.8, {'head': R(0, 0, -30), 'chest': R(0, 0, -8)}),
                                (1.1, {'arm_r_up': R(-30, 0, 30), 'chest': R(0, -6, 0)}), (1.5, {})), loop=False)
    if legs:
        def lumber(p, a):
            return {'root': T(0, 0, -0.08 * k * abs(C(p))), 'hips': R(0, 7 * S(p), 0), 'chest': R(5, -5 * S(p, 0.1), 0), 'leg_l': R(a * S(p)), 'leg_r': R(-a * S(p)),
                    'arm_l_up': R(-a * 0.6 * S(p, 0.15)), 'arm_r_up': R(a * 0.6 * S(p, 0.15)), 'head': R(-2 * C(p * 2, 0.1))}
        cr.clip('walk', 1.5, cyc(1.5, 8, lambda p: lumber(p, 16)), speed=round(0.75 * k, 2))
        cr.clip('run', 1.0, cyc(1.0, 8, lambda p: merge(lumber(p, 24), {'chest': R(8)})), speed=round(1.6 * k, 2))
    up = {'chest': R(-10, 0, 10), 'arm_r_up': R(-160, 0, -10), 'arm_r_lo': R(-30), 'head': R(-8)}
    hit = {'chest': R(22, 0, -10), 'arm_r_up': R(-30, 0, 10), 'arm_r_lo': R(-10), 'head': R(10), 'hips': R(6)}
    cr.clip('attack', 1.0, keys((0, {}), (0.3, up), (0.5, merge(up, {'chest': R(-3)})), (0.6, hit), (0.75, merge(hit, {'chest': R(-4)})), (1.0, {})), loop=False, beats={'impact': 0.6})
    both = {'chest': R(-14), 'arm_l_up': R(-165, 0, 12), 'arm_r_up': R(-165, 0, -12), 'arm_l_lo': R(-25), 'arm_r_lo': R(-25), 'head': R(-14), 'jaw': R(16)}
    slam = {'chest': R(30), 'hips': R(8), 'arm_l_up': R(-35, 0, -5), 'arm_r_up': R(-35, 0, 5), 'arm_l_lo': R(-10), 'arm_r_lo': R(-10), 'head': R(14), 'root': T(0, 0, -0.1 * k)}
    cr.clip('cast', 0.6, keys((0, {}), (0.45, both), (0.6, merge(both, {'chest': R(-2)}))), loop=False)
    cr.clip('channel', 0.8, keys((0, both), (0.4, merge(both, {'chest': R(-3), 'arm_l_up': R(-4), 'arm_r_up': R(-4)}))))
    cr.clip('release', 0.9, keys((0, both), (0.18, slam), (0.35, merge(slam, {'chest': R(-5)})), (0.9, {})), loop=False, beats={'release': 0.18})
    wide = {'chest': R(-16), 'head': R(-28), 'jaw': R(28), 'arm_l_up': R(-60, 0, 70), 'arm_r_up': R(-60, 0, -70), 'arm_l_lo': R(-20), 'arm_r_lo': R(-20)}
    cr.clip('roar', 1.2, keys((0, {}), (0.3, wide), (0.9, merge(wide, {'head': R(-4)})), (1.2, {})), loop=False, beats={'release': 0.3})
    cr.clip('hurt', 0.5, keys((0, {}), (0.08, {'chest': R(-8, 0, 6), 'head': R(-12)}), (0.25, {'chest': R(3, 0, -2)}), (0.5, {})), loop=False)

# ---------------------------------------------------------------- Kelvast, the Undertow
def kelvast():
    k = 1.0
    d = dict(hips=0.6, chest=2.6, head=(0, -0.8, 4.2), jaw=(0, -1.0, 4.0), shoulder=(1.55, 0, 4.1), elbow=(2.25, -0.7, 2.7), hand=(2.1, -1.5, 1.0))
    cr = Creature('boss_kelvast_a', giant_bones(d))
    WOOD, WOOD_L, STONE, STONE_D, KELP, IRON = 'dirt:1', 'dirt:2', 'stone:2', 'stone:1', 'pine:2', 'stone:0'
    cr.add('hips', [lathe(WOOD, [(-1.0, 1.35), (0.4, 1.6), (1.6, 1.68), (2.7, 1.62)], 12),
                    lathe(IRON, [(0.55, 1.63), (0.72, 1.64)], 12), lathe(IRON, [(1.85, 1.7), (2.02, 1.7)], 12),
                    lathe('stone:4', [(-0.12, 1.75), (0.12, 2.05), (0.3, 1.8)], 14)])   # the foam ring at the waterline
    cr.add('chest', [lathe(WOOD, [(2.5, 1.64), (3.6, 1.72), (4.5, 1.42), (4.8, 0.9)], 12)] +
           [limb(WOOD_L, (x * 0.2, -1.66, z), (x * 1.3, -1.05, z - 0.25), 0.12, 0.1, n=5) for z in (3.0, 3.45, 3.9) for x in (1, -1)] +    # ship's ribs across the chest
           [ell('stone:3', p, (0.12, 0.08, 0.12), n=5, rings=1) for p in ((0.9, -1.45, 2.9), (-1.1, -1.3, 3.6), (0.4, -1.62, 2.4), (1.4, -0.7, 4.2))])    # barnacles
    for x in (1, -1):
        cr.add('chest', [ell(STONE, (x * 1.55, 0.05, 4.35), (0.95, 0.85, 0.75), n=8, rings=3), ell('pine:3', (x * 1.5, 0.05, 4.95), (0.6, 0.55, 0.2), n=6, rings=1)])
        cr.add('chest', [cone(KELP, (x * 1.0, -0.9, 4.4), (x * 1.3, -1.25, 2.9), 0.18, n=4), cone(KELP, (x * 2.1, -0.5, 4.2), (x * 2.25, -0.7, 2.8), 0.15, n=4)])
    cr.add('head', [ell(STONE_D, (0, -0.85, 4.35), (0.62, 0.55, 0.55), n=8, rings=3),
                    hull(STONE, [(x, y, z) for x in (-0.68, 0.68) for y, z in ((-1.35, 4.62), (-0.7, 4.85), (-1.2, 4.45))] + [(0, -1.45, 4.68)]),   # the stone brow
                    ell('glow', (0.2, -1.42, 4.38), (0.27, 0.18, 0.27), n=7, rings=2)] +                                                            # the caged lantern-eye
           [limb(IRON, (0.2 + dx, -1.6, 4.1), (0.2 + dx, -1.6, 4.66), 0.03, 0.03, n=4) for dx in (-0.18, 0.0, 0.18)] +
           [limb(WOOD, (x, y, 4.75), (x * 1.6 + 0.1, y + 0.3, 5.9 - abs(x) * 0.6), 0.09, 0.05, n=4) for x, y in ((0.35, -0.5), (-0.3, -0.4), (0.0, -0.2), (0.6, 0.0), (-0.65, 0.05))])   # a crown of broken spars
    cr.add('jaw', [hull(WOOD_L, [(x, y, z) for x in (-0.48, 0.48) for y, z in ((-0.85, 4.05), (-1.4, 3.85), (-1.3, 4.1), (-0.9, 3.7))])] +
           [cone(KELP, (x, -1.25, 3.85), (x * 1.3, -1.45, 2.6 + abs(x)), 0.14, n=4) for x in (-0.3, 0.0, 0.3)])   # the kelp beard
    for side, x in (('l', 1), ('r', -1)):
        cr.add(f'arm_{side}_up', [limb(STONE_D, (x * 1.55, 0, 4.1), (x * 2.25, -0.7, 2.7), 0.5, 0.42, n=7), ell(STONE, (x * 2.25, -0.7, 2.7), (0.5, 0.5, 0.5), n=7, rings=2)])
        cr.add(f'arm_{side}_lo', [limb(STONE_D, (x * 2.25, -0.7, 2.7), (x * 2.1, -1.4, 1.3), 0.42, 0.4, n=7), ell(STONE, (x * 2.1, -1.55, 0.95), (0.78, 0.75, 0.62), n=8, rings=3),
                                  ell('stone:3', (x * 2.0, -2.05, 1.15), (0.3, 0.2, 0.25), n=6, rings=1)])
    giant_clips(cr, k, legs=False, idle_dur=2.0)
    down = {'root': T(0, 0, -5.2), 'chest': R(10)}
    cr.clip('submerge', 1.0, keys((0, {}), (0.3, {'chest': R(-6), 'arm_l_up': R(-20, 0, 20), 'arm_r_up': R(-20, 0, -20)}), (1.0, down)), loop=False)
    cr.clip('submerged', 0.8, keys((0, down), (0.4, merge(down, {'root': T(0, 0, 0.15)}))))
    cr.clip('rise', 1.0, keys((0, down), (0.6, {'root': T(0, 0, 0.3), 'chest': R(-10), 'head': R(-14)}), (1.0, {})), loop=False)
    sag = {'root': T(0, 0, -2.4), 'chest': R(34), 'head': R(28), 'arm_l_up': R(-10, 0, 25), 'arm_r_up': R(-10, 0, -25), 'arm_l_lo': R(10), 'arm_r_lo': R(10)}
    cr.clip('dead', 1.4, keys((0, {}), (0.3, {'chest': R(-10), 'head': R(-20), 'jaw': R(22)}), (1.0, sag), (1.4, merge(sag, {'root': T(0, 0, -0.3)}))), loop=False)
    cr.meta.update(skeleton='giant', foes=['kelvast'], rank='boss', rooted=True, height=6.1, radius=2.5,
                   note='stands waist-deep: its origin is the waterline; the barrel runs 1.0 under it')
    return cr

# ---------------------------------------------------------------- Haldrask the Cairnbreaker
def haldrask():
    k = 1.0
    d = dict(hips=2.3, chest=3.0, head=(0, -1.35, 4.9), jaw=(0, -1.5, 4.7), shoulder=(1.75, -0.3, 5.0), elbow=(2.35, -0.7, 3.5), hand=(2.25, -1.1, 1.9),
             hip_x=0.85)
    cr = Creature('boss_haldrask_a', giant_bones(d, legs=True))
    ST, ST_D, ST_L, MOSS, EARTH = 'stone:2', 'stone:1', 'stone:3', 'pine:3', 'dirt:1'
    cr.add('hips', [ell(ST_D, (0, 0.1, 2.5), (1.25, 0.95, 0.75), n=8, rings=3, rot=10), ell(EARTH, (0, 0.0, 2.95), (1.0, 0.8, 0.5), n=8, rings=2)])
    cr.add('chest', [ell(ST, (0, 0.1, 4.0), (1.55, 1.2, 1.2), n=9, rings=3, rot=15), ell(ST_L, (0.2, 0.65, 5.0), (1.0, 0.8, 0.75), n=8, rings=2, rot=30),   # the hump behind the head
                     ell(MOSS, (0.2, 0.7, 5.62), (0.75, 0.55, 0.2), n=7, rings=1)])
    # the chest crack: the boss's tell, brightest on the slam and the bellow
    cr.add('chest', [hull('glow', [(0.08, -1.2, 4.6), (0.22, -1.18, 4.2), (0.02, -1.22, 3.8), (0.14, -1.2, 3.4), (0.0, -1.06, 4.0), (0.1, -1.08, 4.2)]),
                     hull('glow', [(0.14, -1.2, 4.0), (0.5, -1.12, 3.75), (0.15, -1.08, 3.9), (0.45, -1.04, 3.7)])])
    for x in (1, -1):
        cr.add('chest', [ell(ST, (x * 1.7, -0.2, 5.0), (0.95, 0.9, 0.8), n=8, rings=3, rot=20 * x), ell(MOSS, (x * 1.65, -0.15, 5.72), (0.62, 0.6, 0.18), n=6, rings=1)])
    cr.add('head', [ell(ST_D, (0, -1.45, 4.85), (0.62, 0.6, 0.52), n=8, rings=3), hull(ST, [(x, y, z) for x in (-0.66, 0.66) for y, z in ((-2.05, 5.08), (-1.35, 5.32), (-1.95, 4.9))] + [(0, -2.12, 5.12)]),
                    ell('glow', (0.24, -2.0, 4.95), (0.09, 0.06, 0.07), n=5, rings=1), ell('glow', (-0.24, -2.0, 4.95), (0.09, 0.06, 0.07), n=5, rings=1)])
    cr.add('jaw', [hull(ST_D, [(x, y, z) for x in (-0.5, 0.5) for y, z in ((-1.4, 4.7), (-2.0, 4.6), (-1.9, 4.35), (-1.4, 4.4))])])
    for side, x in (('l', 1), ('r', -1)):
        cr.add(f'arm_{side}_up', [ell(ST, (x * (1.75 + 0.3 * t), -0.3 - 0.2 * t, 5.0 - 1.5 * t), (0.62 - 0.08 * t, 0.6, 0.55), n=7, rings=2, rot=40 * t) for t in (0.0, 0.5, 1.0)])
        cr.add(f'arm_{side}_lo', [ell(ST_D, (x * (2.35 - 0.05 * t), -0.7 - 0.2 * t, 3.5 - 1.2 * t), (0.52, 0.52, 0.5), n=7, rings=2, rot=25 * t) for t in (0.4, 0.9)] +
               [ell(ST, (x * 2.25, -1.15, 1.85), (0.85, 0.8, 0.72), n=8, rings=3)])   # the fist
        cr.add(f'leg_{side}', [ell(ST_D, (x * 0.85, 0.05, 1.6), (0.62, 0.6, 0.65), n=7, rings=2), ell(ST, (x * 0.88, 0.0, 0.55), (0.66, 0.7, 0.58), n=7, rings=2)])
    giant_clips(cr, 1.6, legs=True, idle_dur=2.0)
    stomp = {'leg_l': R(-30), 'hips': R(0, -8, 0), 'chest': R(-6)}
    cr.clip('stomp', 1.0, keys((0, {}), (0.4, stomp), (0.55, {'leg_l': R(5), 'root': T(0, 0, -0.1), 'chest': R(10)}), (1.0, {})), loop=False, beats={'impact': 0.55})   # Cave In, Rumble
    cairn = {'root': T(0, 0, -1.6), 'hips': R(12), 'chest': {'r': (40, 0, 8), 's': (1.08, 1.08, 0.82)}, 'head': R(30), 'arm_l_up': R(10, 0, 50), 'arm_r_up': R(10, 0, -50),
             'arm_l_lo': R(20), 'arm_r_lo': R(20), 'leg_l': R(-70, 0, 20), 'leg_r': R(-65, 0, -20)}
    cr.clip('dead', 1.4, keys((0, {}), (0.25, {'chest': R(-12), 'head': R(-20), 'jaw': R(20)}), (0.8, merge(cairn, {'root': T(0, 0, 0.5)})), (1.1, cairn), (1.4, cairn)), loop=False)
    cr.meta.update(skeleton='giant', foes=['haldrask'], rank='boss', height=5.8, radius=2.2,
                   note='Growth: new-game swaps in 1.06x and 1.12x at 2 and 4 stacks; scale the piece in whole steps')
    return cr

# ---------------------------------------------------------------- Old Rime
def old_rime():
    d = dict(hips=1.8, chest=3.4, head=(0, -0.9, 6.0), jaw=(0, -1.15, 5.7), shoulder=(1.4, -0.2, 5.4), elbow=(2.3, -0.8, 4.0), hand=(2.4, -1.5, 2.3))
    cr = Creature('boss_rime_a', giant_bones(d))
    SNOW, SNOW_D, FIRN, ICE, ICE_L = 'stone:4', 'stone:3', 'stone:2', 'blue:3', 'blue:4'
    cr.add('root', [lathe(SNOW, [(0.0, 3.0), (0.4, 2.6), (1.1, 1.9), (1.6, 1.5)], 12, sx=1.0, sy=0.85)])   # the drift it rises from
    cr.add('hips', [lathe(SNOW_D, [(1.4, 1.55), (2.4, 1.6), (3.5, 1.55)], 11), lathe(FIRN, [(2.35, 1.62), (2.45, 1.62)], 11)])
    cr.add('chest', [lathe(SNOW, [(3.3, 1.58), (4.4, 1.7), (5.3, 1.5), (5.9, 0.9)], 11), lathe(FIRN, [(4.35, 1.72), (4.45, 1.72)], 11),
                     ell(SNOW_D, (0.8, -0.5, 5.4), (0.4, 0.3, 0.3), n=6, rings=1), ell(SNOW_D, (-1.0, -0.3, 4.9), (0.35, 0.3, 0.25), n=6, rings=1)])
    cr.add('head', [hull(SNOW, [(x * 0.85, y, z) for x in (-1, 1) for y, z in ((-1.4, 5.6), (-1.45, 6.4), (-0.4, 6.9), (0.3, 6.2), (0.2, 5.5))] + [(0, -1.2, 7.0), (0, 0.4, 6.7)]),   # the hood
                    hull('stone:0', [(x * 0.6, y, z) for x in (-1, 1) for y, z in ((-1.47, 5.7), (-1.5, 6.3), (-1.1, 6.35), (-1.1, 5.7))]),                                     # the hollow under it
                    ell('glow', (0.24, -1.5, 6.05), (0.09, 0.05, 0.07), n=5, rings=1), ell('glow', (-0.24, -1.5, 6.05), (0.09, 0.05, 0.07), n=5, rings=1)])
    cr.add('jaw', [cone(ICE if i % 2 else ICE_L, (x, -1.45, 5.65), (x * 1.1, -1.55, 4.7 + abs(x) * 0.8), 0.12, n=4) for i, x in enumerate((-0.45, -0.22, 0.0, 0.22, 0.45))])   # icicle beard
    for side, x in (('l', 1), ('r', -1)):
        cr.add(f'arm_{side}_up', [limb(SNOW_D, (x * 1.4, -0.2, 5.4), (x * 2.3, -0.8, 4.0), 0.55, 0.42, n=7)])
        cr.add(f'arm_{side}_lo', [limb(SNOW, (x * 2.3, -0.8, 4.0), (x * 2.4, -1.4, 2.5), 0.42, 0.34, n=7)] +
               [cone(ICE_L if i == 1 else ICE, (x * (2.4 + 0.18 * (i - 1)), -1.45, 2.5), (x * (2.45 + 0.3 * (i - 1)), -1.75, 1.6), 0.13, n=4) for i in range(3)])   # ice claws
    giant_clips(cr, 1.8, legs=False, idle_dur=2.0)
    back = {'chest': R(-10), 'arm_l_up': R(-60, 0, 40), 'arm_r_up': R(-60, 0, -40), 'arm_l_lo': R(-50), 'arm_r_lo': R(-50), 'head': R(-8)}
    fling = {'chest': R(18), 'arm_l_up': R(-90, 0, -10), 'arm_r_up': R(-90, 0, 10), 'arm_l_lo': R(0), 'arm_r_lo': R(0), 'head': R(8)}
    cr.clip('fling', 1.0, keys((0, {}), (0.35, back), (0.55, fling), (0.7, merge(fling, {'chest': R(-4)})), (1.0, {})), loop=False, beats={'release': 0.55})   # Frozen Blows
    drift = {'root': T(0, 0, -0.2), 'hips': {'s': (1.2, 1.2, 0.55)}, 'chest': {'r': (25, 0, 0), 's': (1.15, 1.15, 0.55)}, 'head': R(40), 'arm_l_up': R(10, 0, 40), 'arm_r_up': R(10, 0, -40)}
    cr.clip('dead', 1.4, keys((0, {}), (0.3, {'chest': R(-8), 'head': R(-16)}), (1.0, drift), (1.4, merge(drift, {'chest': {'s': (1.05, 1.05, 0.9)}}))), loop=False)
    cr.meta.update(skeleton='giant', foes=['old-rime'], rank='boss', rooted=True, height=7.0, radius=2.5)
    return cr

def build():
    return [kelvast(), haldrask(), old_rime()]
