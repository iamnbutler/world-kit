"""Storm birds on the `bird` skeleton: the squall-gull (the Ungrounded's add) and the Ungrounded, a storm-bird boss that
takes wing for its aloft phase (new-game has no art for either: it borrows the thornback and the wisp; these follow the
boss data: Squall Breath, Tail Lash, Gale Call on the ground; take-off, Fork Lightning and Skyfall aloft; a landing).
The wings are built spread (pointing out along X) and every grounded clip folds them back along the body."""
import math
from rig import Creature, ell, cone, hull, limb
from motion import *

def bird_bones(k):
    S_ = lambda p: tuple(c * k for c in p)
    b = [('root', (0, 0, 0), (0, 0, 0.2 * k), None), ('body', S_((0, 0.05, 0.75)), S_((0, 0.05, 0.95)), 'root'),
         ('neck', S_((0, -0.3, 0.85)), S_((0, -0.42, 1.1)), 'body'), ('head', S_((0, -0.42, 1.1)), S_((0, -0.5, 1.25)), 'neck'),
         ('beak', S_((0, -0.55, 1.1)), S_((0, -0.85, 1.06)), 'head'), ('tail', S_((0, 0.45, 0.78)), S_((0, 0.85, 0.82)), 'body')]
    for side, x in (('l', 1), ('r', -1)):
        b += [(f'wing_{side}', S_((x * 0.22, -0.12, 0.92)), S_((x * 0.7, -0.08, 0.92)), 'body'),
              (f'wing_{side}2', S_((x * 0.7, -0.08, 0.92)), S_((x * 1.3, 0.05, 0.9)), f'wing_{side}'),
              (f'leg_{side}', S_((x * 0.12, 0.1, 0.5)), S_((x * 0.12, 0.08, 0.0)), 'body')]
    return b

def fold(a=0.0):
    """Wings folded back along the body (a: lifted a little off it)."""
    return {'wing_l': R(0, 8 - a, 82), 'wing_r': R(0, -8 + a, -82), 'wing_l2': R(0, 0, 6), 'wing_r2': R(0, 0, -6)}

def flap(p, amp=42.0, sweep=8.0):
    s = S(p)
    return {'wing_l': R(0, -amp * s, sweep * C(p)), 'wing_r': R(0, amp * s, -sweep * C(p)), 'wing_l2': R(0, -amp * 0.5 * S(p, 0.1), 0), 'wing_r2': R(0, amp * 0.5 * S(p, 0.1), 0)}

def bird(name, k, body, belly, wing, tip, beak, crest=None):
    cr = Creature(name, bird_bones(k))
    P = [('body', ell(body, (0, 0.05, 0.78), (0.36, 0.52, 0.38), n=8, rings=3)), ('body', ell(belly, (0, -0.12, 0.62), (0.28, 0.38, 0.26), n=8, rings=2)),
         ('neck', limb(body, (0, -0.28, 0.85), (0, -0.42, 1.1), 0.2, 0.15, n=6)),
         ('head', ell(body, (0, -0.46, 1.16), (0.18, 0.2, 0.17), n=8, rings=2)),
         ('head', ell('glow', (0.1, -0.56, 1.2), (0.03, 0.025, 0.03), n=4, rings=1)), ('head', ell('glow', (-0.1, -0.56, 1.2), (0.03, 0.025, 0.03), n=4, rings=1)),
         ('beak', cone(beak, (0, -0.56, 1.12), (0, -0.88, 1.06), 0.07, n=5, sq=0.8)),
         ('tail', hull(wing, [(-0.16, 0.42, 0.8), (0.16, 0.42, 0.8), (-0.24, 0.92, 0.8), (0.24, 0.92, 0.8), (0, 0.42, 0.85), (0, 0.9, 0.85), (0, 0.98, 0.79)]))]
    if crest:
        P += [('head', cone(crest, (0, -0.38 + 0.08 * i, 1.26), (0, -0.2 + 0.12 * i, 1.45 - 0.05 * i), 0.05, n=4)) for i in range(3)]
    for side, x in (('l', 1), ('r', -1)):
        P += [(f'wing_{side}', hull(wing, [(x * 0.3, -0.2, 0.95), (x * 0.3, 0.2, 0.92), (x * 0.72, -0.14, 0.93), (x * 0.72, 0.22, 0.9), (x * 0.45, 0.0, 0.97), (x * 0.45, 0.05, 0.87)])),
              (f'wing_{side}2', hull(wing, [(x * 0.7, -0.12, 0.93), (x * 0.7, 0.24, 0.9), (x * 1.32, 0.0, 0.9), (x * 1.2, 0.32, 0.88), (x * 1.0, 0.0, 0.95)])),
              (f'wing_{side}2', hull(tip, [(x * 1.05, 0.02, 0.92), (x * 1.0, 0.32, 0.89), (x * 1.38, 0.04, 0.9), (x * 1.25, 0.36, 0.88), (x * 1.2, 0.12, 0.93)])),
              (f'leg_{side}', limb('stone:1', (x * 0.12, 0.1, 0.5), (x * 0.12, 0.08, 0.05), 0.035, 0.03, n=4)),
              (f'leg_{side}', hull('stone:1', [(x * 0.12 + a, b, 0.0) for a in (-0.08, 0.08) for b in (-0.12, 0.1)] + [(x * 0.12, 0.08, 0.05)]))]
    for bone, p in P: cr.add(bone, ('hull', p[1], [tuple(c * k for c in q) for q in p[2]]))
    F = fold()
    cr.clip('idle', 1.4, cyc(1.4, 8, lambda p: merge(F, {'body': T(0, 0, 0.01 * k * S(p)), 'neck': R(4 * S(p, 0.1)), 'head': R(0, 0, 10 * S(p * 0.5)), 'tail': R(3 * S(p, 0.3))})))
    cr.clip('fidget', 1.0, keys((0, F), (0.2, merge(fold(30), {'body': R(0, 6, 0)})), (0.4, F), (0.55, merge(F, {'neck': R(30, 0, 20), 'head': R(20)})), (0.8, F), (1.0, F)), loop=False)   # ruffles, preens
    cr.clip('walk', 0.7, cyc(0.7, 8, lambda p: merge(F, {'body': RT((0, 6 * S(p), 0), (0, 0, 0.02 * k * abs(S(p)))), 'leg_l': R(22 * S(p)), 'leg_r': R(-22 * S(p)), 'neck': R(6 * C(p * 2))})), speed=round(0.9 * k, 2))
    aloft = lambda p, h: merge(flap(p), {'root': T(0, 0, h * k + 0.12 * k * C(p)), 'body': R(14), 'leg_l': R(50), 'leg_r': R(50), 'neck': R(-12), 'tail': R(-6 * S(p, 0.2))})
    cr.clip('run', 0.5, cyc(0.5, 8, lambda p: aloft(p, 0.9)), speed=round(3.6 * k, 2))    # it flies to close the distance
    peck_back = merge(fold(10), {'neck': R(-30), 'head': R(-15), 'beak': R(14), 'body': R(-8)})
    peck = merge(fold(25), {'neck': R(50), 'head': R(20), 'body': RT((16, 0, 0), (0, -0.25 * k, 0)), 'beak': R(-4)})
    cr.clip('attack', 0.5, keys((0, F), (0.14, peck_back), (0.24, merge(peck_back, {'neck': R(-4)})), (0.3, peck), (0.38, merge(peck, {'beak': R(16)})), (0.5, F)),
            loop=False, beats={'impact': 0.3})
    cr.clip('hurt', 0.34, keys((0, F), (0.05, merge(fold(30), {'body': RT((-12, 10, 0), (0, 0.1 * k, 0)), 'neck': R(-20)})), (0.18, merge(F, {'body': R(3)})), (0.34, F)), loop=False)
    sprawl = {'root': RT((0, 80, 0), (-0.55 * k, 0, 0.32 * k)), 'wing_l': R(0, -20, 30), 'wing_r': R(0, 40, -10), 'neck': R(30, 0, 30), 'head': R(20), 'leg_l': R(-40), 'leg_r': R(-30)}
    cr.clip('dead', 1.0, keys((0, F), (0.12, merge(flap(0.25), {'body': T(0, 0, 0.15 * k), 'neck': R(-30)})), (0.45, merge(sprawl, {'root': T(0, 0, 0.3 * k)})), (0.65, sprawl), (1.0, sprawl)), loop=False)
    cr.meta.update(skeleton='bird')
    return cr, F, aloft

def squall_gull():
    cr, F, aloft = bird('bird_squallgull_a', 1.0, 'steel:3', 'steel:4', 'steel:2', 'blue:1', 'blue:3')
    cr.meta.update(foes=['squall-gull'], height=1.32, radius=0.55, note='flies to close (run is a flight loop at 0.9 up)')
    return cr

def ungrounded():
    k = 3.3
    cr, F, aloft = bird('boss_ungrounded_a', k, 'blue:2', 'blue:3', 'blue:1', 'blue:0', 'steel:3', crest='blue:4')
    H = 2.6
    breath_tell = merge(fold(25), {'neck': R(-35), 'head': R(-20), 'beak': R(20), 'body': R(-10)})
    breath = merge(fold(25), {'neck': R(30), 'head': R(10), 'beak': R(30), 'body': R(8)})
    cr.clip('cast', 0.5, keys((0, F), (0.4, breath_tell), (0.5, merge(breath_tell, {'neck': R(-3)}))), loop=False)               # Squall Breath's tell
    cr.clip('channel', 0.5, keys((0, breath), (0.25, merge(breath, {'head': R(0, 0, 6)}))))
    cr.clip('release', 0.6, keys((0, breath_tell), (0.12, breath), (0.6, F)), loop=False, beats={'release': 0.12})
    lash_tell = merge(F, {'body': R(0, 0, 30), 'tail': R(10, 0, 30), 'neck': R(0, 0, -40)})
    lash = merge(fold(20), {'body': R(0, 0, -70), 'tail': R(-10, 0, -50), 'neck': R(0, 0, 50)})
    cr.clip('lash', 1.0, keys((0, F), (0.4, lash_tell), (0.55, lash), (0.7, merge(lash, {'tail': R(0, 0, 20)})), (1.0, F)), loop=False, beats={'impact': 0.55})   # Tail Lash: the rear cone
    gale = merge(flap(0.25, 60), {'neck': R(-40), 'head': R(-20), 'beak': R(30), 'body': R(-10)})
    cr.clip('roar', 1.4, keys((0, F), (0.4, gale), (1.0, merge(gale, flap(0.75, 20))), (1.4, F)), loop=False, beats={'release': 0.4})   # Gale Call
    crouch = merge(fold(15), {'root': T(0, 0, -0.1 * k), 'body': R(12), 'neck': R(15)})
    cr.clip('takeoff', 1.2, keys((0, F), (0.3, crouch), (0.5, merge(flap(0.25, 60), {'root': T(0, 0, 0.5 * k)})), (0.75, merge(flap(0.75), {'root': T(0, 0, 1.4 * k)})),
                                 (1.0, merge(flap(0.25), {'root': T(0, 0, 2.2 * k)})), (1.2, aloft(0.0, H))), loop=False)
    cr.clip('fly', 0.8, cyc(0.8, 8, lambda p: aloft(p, H)))
    cr.clip('fly_cast', 0.8, keys((0, aloft(0.0, H)), (0.4, merge(aloft(0.25, H), {'neck': R(-30), 'beak': R(25)})), (0.8, aloft(0.0, H))), loop=False, beats={'release': 0.4})   # Fork Lightning, Skyfall
    cr.clip('land', 1.0, keys((0, aloft(0.0, H)), (0.35, merge(flap(0.25, 55), {'root': T(0, 0, 1.2 * k), 'body': R(-20)})), (0.65, merge(flap(0.75, 50), {'root': T(0, 0, 0.2 * k), 'body': R(-10)})),
                              (0.8, crouch), (1.0, F)), loop=False, beats={'impact': 0.8})
    cr.meta.update(foes=['ungrounded'], rank='boss', height=round(1.45 * k, 2), radius=2.2, hover=round(H * k, 2),
                   note='aloft phase: takeoff, then fly (loop) and fly_cast, then land; its add is bird_squallgull_a')
    return cr

def build():
    return [squall_gull(), ungrounded()]
