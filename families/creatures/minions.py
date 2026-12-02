"""The Wraith's minions (raised from corpses: new-game data/minions.ts, tools/art/minions.mjs) and the crawling skull.
They must not read as the foe skeletons: bulky, hunched, stitched peat with bone bolted on as plates, a bone
half-mask (the master's), cold tide eyes. The thrall and the colossus stand on the `brute` skeleton; the spitter,
the mite and the crawling skull scuttle on the `crawler` skeleton (legs leg_{l,r}{1..n}_{up,lo})."""
import math
from rig import Creature, ell, cone, hull, lathe, limb, boxp, mirror
from motion import *

PEAT, PEAT_D, PLATE, PLATE_L, STITCH, EYE = 'dirt:1', 'dirt:0', 'stone:3', 'stone:4', 'pine:2', 'shallows:4'

# ---------------------------------------------------------------- the brute (thrall, colossus)
def brute_bones(k):
    S_ = lambda p: tuple(c * k for c in p)
    b = [('root', (0, 0, 0), (0, 0, 0.3), None),
         ('hips', S_((0, 0.15, 0.62)), S_((0, 0.15, 0.9)), 'root'),
         ('torso', S_((0, 0.1, 0.7)), S_((0, -0.2, 1.6)), 'hips'),
         ('head', S_((0, -0.42, 1.18)), S_((0, -0.75, 1.1)), 'torso'),
         ('jaw', S_((0, -0.62, 1.02)), S_((0, -0.8, 0.85)), 'head')]
    for side, x in (('l', 1), ('r', -1)):
        b += [(f'arm_{side}_up', S_((x * 0.52, -0.2, 1.38)), S_((x * 0.7, -0.42, 0.85)), 'torso'),
              (f'arm_{side}_lo', S_((x * 0.7, -0.42, 0.85)), S_((x * 0.66, -0.55, 0.2)), f'arm_{side}_up'),
              (f'leg_{side}', S_((x * 0.3, 0.18, 0.6)), S_((x * 0.32, 0.15, 0.0)), 'hips')]
    return b

def brute(name, k=1.0, ribs=False):
    cr = Creature(name, brute_bones(k))
    P = []
    P += [('torso', ell(PEAT, (0, 0.05, 1.25), (0.62, 0.55, 0.55), n=10, rings=4)),            # the hump
          ('torso', ell(PEAT_D, (0, -0.22, 0.95), (0.48, 0.4, 0.38), n=8, rings=2)),
          ('hips', ell(PEAT_D, (0, 0.2, 0.68), (0.45, 0.38, 0.3), n=8, rings=2))]
    # bone plates bolted onto the hump: what says "made", and catches the light
    for x, y, z, w in ((0.0, 0.05, 1.78, 0.3), (0.35, 0.15, 1.6, 0.22), (-0.35, 0.15, 1.6, 0.22), (0.0, 0.42, 1.48, 0.25)):
        P.append(('torso', hull(PLATE, [(x + a * w, y + b * w * 0.8, z + c) for a in (-1, 1) for b in (-1, 1) for c in (-0.04, 0.06)] + [(x, y, z + 0.12)])))
    for x in (0.2, -0.2):   # stitches between them
        P.append(('torso', limb(STITCH, (x, -0.25, 1.62), (x * 1.3, 0.35, 1.68), 0.035, 0.035, n=4)))
    if ribs:
        for i, z in enumerate((1.25, 1.05, 0.85)):
            for x in (1, -1):
                P.append(('torso', limb(PLATE, (x * 0.15, -0.52, z), (x * 0.58, -0.28, z - 0.06), 0.05, 0.04, n=4)))
                P.append(('torso', limb(PLATE, (x * 0.58, -0.28, z - 0.06), (x * 0.66, 0.05, z - 0.1), 0.04, 0.035, n=4)))
    P += [('head', ell(PEAT, (0, -0.58, 1.14), (0.26, 0.24, 0.22), n=8, rings=3)),
          ('head', hull(PLATE_L, [(0.02, -0.82, 1.02), (0.02, -0.82, 1.32), (0.27, -0.62, 1.32), (0.27, -0.62, 1.02), (0.12, -0.8, 1.38), (0.02, -0.7, 1.4), (0.25, -0.55, 1.2)])),   # the master's half-mask
          ('head', ell(EYE, (0.12, -0.84, 1.2), (0.045, 0.03, 0.04), n=6, rings=1)), ('head', ell(EYE, (-0.12, -0.8, 1.2), (0.045, 0.03, 0.04), n=6, rings=1)),
          ('jaw', hull(PLATE, [(x, y, z) for x in (-0.14, 0.14) for y, z in ((-0.62, 1.04), (-0.8, 0.86), (-0.7, 1.04), (-0.78, 0.92))]))]
    for side, x in (('l', 1), ('r', -1)):
        P += [(f'arm_{side}_up', limb(PEAT, (x * 0.52, -0.2, 1.38), (x * 0.7, -0.42, 0.85), 0.17, 0.13, n=6)),
              (f'arm_{side}_up', hull(PLATE, [(x * 0.48, -0.32, 1.5), (x * 0.7, -0.32, 1.48), (x * 0.48, -0.02, 1.52), (x * 0.72, -0.02, 1.42), (x * 0.62, -0.18, 1.62)])),
              (f'arm_{side}_lo', limb(PEAT_D, (x * 0.7, -0.42, 0.85), (x * 0.66, -0.55, 0.3), 0.12, 0.1, n=6)),
              (f'arm_{side}_lo', ell(PEAT, (x * 0.66, -0.57, 0.22), (0.15, 0.16, 0.12), n=6, rings=2))]
        for i in (-1, 0, 1):   # bone claws
            P.append((f'arm_{side}_lo', cone(PLATE_L, (x * 0.66 + i * 0.07, -0.66, 0.2), (x * 0.66 + i * 0.09, -0.86, 0.04), 0.035, n=4)))
        P += [(f'leg_{side}', limb(PEAT_D, (x * 0.3, 0.18, 0.62), (x * 0.32, 0.15, 0.1), 0.16, 0.15, n=6)),
              (f'leg_{side}', ell(PEAT_D, (x * 0.32, 0.08, 0.07), (0.17, 0.22, 0.08), n=6, rings=1))]
    for bone, p in P: cr.add(bone, ('hull', p[1], [tuple(c * k for c in q) for q in p[2]]))
    # clips (minions.mjs): lumbering, the body drops on every footfall, arms swing opposite and late
    cr.clip('idle', 1.68, cyc(1.68, 8, lambda p: {'torso': {'r': (2 * S(p), 0, 0), 's': (1, 1, 1 - 0.03 * S(p))}, 'head': R(-2 * S(p, 0.12), 0, 0),
                                                   'arm_l_up': R(-3 * S(p, 0.25)), 'arm_r_up': R(-3 * S(p, 0.25))}))
    cr.clip('fidget', 1.2, keys((0, {}), (0.25, {'arm_r_up': R(-50, 0, -30), 'arm_r_lo': R(-60), 'head': R(0, 0, 15)}),
                                (0.4, {'arm_r_up': R(-55, 0, -25), 'arm_r_lo': R(-70)}), (0.55, {'arm_r_up': R(-50, 0, -30), 'arm_r_lo': R(-60)}),
                                (0.7, {'arm_r_up': R(-55, 0, -25), 'arm_r_lo': R(-70)}), (1.2, {})), loop=False)   # scratches a plate
    def lumber(p, a, drop):
        return {'root': T(0, 0, -drop * k * abs(C(p))), 'hips': R(0, 6 * S(p), 0), 'torso': R(4, -4 * S(p, 0.1), 0),
                'leg_l': R(a * S(p)), 'leg_r': R(-a * S(p)), 'arm_l_up': R(-a * 0.8 * S(p, 0.12)), 'arm_r_up': R(a * 0.8 * S(p, 0.12)),
                'arm_l_lo': R(-10), 'arm_r_lo': R(-10), 'head': R(-3 * C(p * 2, 0.1))}
    cr.clip('walk', 1.1, cyc(1.1, 8, lambda p: lumber(p, 22, 0.06)), speed=round(1.1 * k, 2))
    cr.clip('run', 0.66, cyc(0.66, 8, lambda p: merge(lumber(p, 34, 0.1), {'torso': R(12)})), speed=round(2.6 * k, 2))
    up = {'torso': R(-14), 'arm_l_up': R(-150, 0, 15), 'arm_r_up': R(-150, 0, -15), 'arm_l_lo': R(-20), 'arm_r_lo': R(-20), 'head': R(-10), 'jaw': R(20), 'root': T(0, 0.1 * k, 0)}
    slam = {'torso': R(30), 'arm_l_up': R(-20), 'arm_r_up': R(-20), 'arm_l_lo': R(-10), 'arm_r_lo': R(-10), 'head': R(10), 'root': T(0, -0.25 * k, -0.08 * k)}
    cr.clip('attack', 0.55, keys((0, {}), (0.09, up), (0.25, merge(up, {'torso': R(-3)})), (0.32, slam), (0.42, merge(slam, {'torso': R(-6)})), (0.55, {})),
            loop=False, beats={'impact': 0.32})
    cr.clip('hurt', 0.26, keys((0, {}), (0.06, {'torso': R(-10, 6, 0), 'head': R(-14)}), (0.15, {'torso': R(3, -4, 0)}), (0.26, {})), loop=False)
    down = {'root': RT((0, 0, 0), (0, -0.2 * k, -0.35 * k)), 'hips': R(35), 'torso': R(55), 'head': R(20), 'jaw': R(18),
            'arm_l_up': R(30, 0, 40), 'arm_r_up': R(30, 0, -40), 'arm_l_lo': R(-20), 'arm_r_lo': R(-20), 'leg_l': R(-60), 'leg_r': R(-50)}
    cr.clip('dead', 0.95, keys((0, {}), (0.07, {'torso': R(-12), 'head': R(-15)}), (0.3, merge(down, {'root': T(0, 0, 0.2 * k)}, {'torso': R(-25)})), (0.55, down),
                               (0.95, merge(down, {'torso': {'s': (1.08, 1.08, 0.85)}}))), loop=False)
    deep = {'root': T(0, 0, -1.9 * k), 'arm_l_up': R(-160, 0, 10), 'arm_r_up': R(-160, 0, -10)}
    cr.clip('spawn', 0.76, keys((0, deep), (0.18, merge(deep, {'root': T(0, 0, 0.6 * k)})), (0.36, {'root': T(0, 0, -0.7 * k), 'arm_l_up': R(-120, 0, 20), 'arm_r_up': R(-120, 0, -20), 'torso': R(-10)}),
                                (0.55, {'root': T(0, 0, -0.1 * k), 'arm_l_up': R(-40), 'arm_r_up': R(-40), 'torso': R(10)}), (0.76, {})), loop=False)   # the raise: claws first
    cr.meta.update(skeleton='brute')
    return cr

# ---------------------------------------------------------------- the crawlers (spitter, mite, crawling skull)
def crawler_bones(n, spread, body_z, length, k=1.0):
    """n legs a side, splayed out to spread, along length, the body at body_z."""
    S_ = lambda p: tuple(c * k for c in p)
    b = [('root', (0, 0, 0), (0, 0, 0.2 * k), None), ('body', S_((0, 0, body_z)), S_((0, 0, body_z + 0.2)), 'root'),
         ('head', S_((0, -length * 0.45, body_z)), S_((0, -length * 0.45, body_z + 0.2)), 'body')]
    for side, x in (('l', 1), ('r', -1)):
        for i in range(n):
            y = -length * 0.3 + length * 0.6 * i / max(1, n - 1)
            b += [(f'leg_{side}{i + 1}_up', S_((x * 0.18, y, body_z)), S_((x * spread * 0.6, y, body_z + 0.15)), 'body'),
                  (f'leg_{side}{i + 1}_lo', S_((x * spread * 0.6, y, body_z + 0.15)), S_((x * spread, y - 0.05, 0.02)), f'leg_{side}{i + 1}_up')]
    return b

def crawler_legs(cr, n, spread, body_z, length, m_up, m_lo, r=0.05, k=1.0):
    for side, x in (('l', 1), ('r', -1)):
        for i in range(n):
            y = -length * 0.3 + length * 0.6 * i / max(1, n - 1)
            cr.add(f'leg_{side}{i + 1}_up', ('hull', m_up, [tuple(c * k for c in q) for q in limb(m_up, (x * 0.16, y, body_z), (x * spread * 0.6, y, body_z + 0.15), r * 1.2, r, n=4)[2]]))
            cr.add(f'leg_{side}{i + 1}_lo', ('hull', m_lo, [tuple(c * k for c in q) for q in limb(m_lo, (x * spread * 0.6, y, body_z + 0.15), (x * spread, y - 0.05, 0.02), r, r * 0.6, n=4)[2]]))

def scuttle(n, dur, swing, lift, bob=0.03):
    """Alternating tripods (or pairs): each leg sweeps forward and back about the vertical and lifts as it comes forward."""
    def f(p):
        pose = {'body': T(0, 0, bob * abs(S(p * 2))), 'head': R(0, 0, 3 * S(p))}
        for side, sx in (('l', 1), ('r', -1)):
            for i in range(n):
                ph = 0.5 * ((i + (0 if side == 'l' else 1)) % 2)
                pose[f'leg_{side}{i + 1}_up'] = R(0, -sx * lift * max(0.0, S(p, ph)), sx * swing * C(p, ph))
        return pose
    return cyc(dur, 8, f)

def crawler_clips(cr, n, k, spit=False, top=0.5):
    """top: the height of the body's back, which it lands on when it dies on its back."""
    legs = [f'leg_{s}{i + 1}_up' for s in 'lr' for i in range(n)]
    cr.clip('idle', 1.2, cyc(1.2, 8, lambda p: {'body': T(0, 0, 0.015 * k * S(p)), 'head': R(3 * S(p, 0.2), 0, 0)}))
    cr.clip('fidget', 0.9, keys((0, {}), (0.2, {'head': R(0, 0, 25)}), (0.4, {'head': R(0, 0, -25)}), (0.6, {'head': R(0, 0, 10), 'body': R(0, 5, 0)}), (0.9, {})), loop=False)
    cr.clip('walk', 0.64, scuttle(n, 0.64, 14, 16, 0.015 * k), speed=round(1.3 * k, 2))
    cr.clip('run', 0.4, scuttle(n, 0.4, 22, 24, 0.03 * k), speed=round(3.2 * k, 2))
    if spit:   # the maw rears back and swells, then spits
        rear = {'head': {'r': (-30, 0, 0), 's': 1.25}, 'body': R(-10)}
        cr.clip('attack', 0.6, keys((0, {}), (0.2, rear), (0.3, merge(rear, {'head': {'s': 1.05}})), (0.36, {'head': {'r': (15, 0, 0), 's': (0.9, 1.2, 0.9)}, 'body': R(6), 'root': T(0, -0.08 * k, 0)}),
                                    (0.6, {})), loop=False, beats={'release': 0.36})
        cr.clip('cast', 0.26, keys((0, {}), (0.26, rear)), loop=False)
        cr.clip('channel', 0.24, keys((0, rear), (0.12, merge(rear, {'head': {'s': 1.05}}))))
        cr.clip('release', 0.4, keys((0, rear), (0.06, {'head': {'r': (15, 0, 0), 's': (0.9, 1.2, 0.9)}}), (0.4, {})), loop=False, beats={'release': 0.06})
    else:
        back = merge({'body': RT((-14, 0, 0), (0, 0.08 * k, 0.05 * k))}, {l: R(0, 0, 0) for l in legs})
        cr.clip('attack', 0.45, keys((0, {}), (0.12, back), (0.18, {'body': RT((12, 0, 0), (0, -0.25 * k, 0)), 'head': R(15)}), (0.27, {'body': T(0, -0.1 * k, 0)}), (0.45, {})),
                loop=False, beats={'impact': 0.18})
    cr.clip('hurt', 0.28, keys((0, {}), (0.05, {'body': RT((0, 14, 0), (0, 0.08 * k, 0))}), (0.14, {'body': R(0, -8, 0)}), (0.28, {})), loop=False)
    flip = merge({'root': RT((0, 175, 0), (0, 0, top + 0.04))}, {l: R(0, (25 if l[4] == 'l' else -25), 0) for l in legs})
    curl = merge(flip, {l: R(0, (70 if l[4] == 'l' else -70), 0) for l in legs})
    cr.clip('dead', 0.9, keys((0, {}), (0.1, {'body': T(0, 0, 0.2 * k)}), (0.35, merge(flip, {'root': T(0, 0, 0.25 * k)})), (0.5, flip), (0.9, curl)), loop=False)

def spitter():
    k = 1.0; n = 2; bz = 0.55; L = 1.3
    cr = Creature('minion_spitter_a', crawler_bones(n, 0.95, bz, L))
    cr.add('body', [ell(PEAT, (0, 0.05, bz + 0.05), (0.42, 0.6, 0.3), n=8, rings=3), ell(PEAT_D, (0, 0.05, bz - 0.12), (0.34, 0.5, 0.18), n=8, rings=2)])
    for y, h in ((-0.25, 0.34), (0.05, 0.42), (0.35, 0.34), (0.6, 0.24)):   # back spikes
        cr.add('body', cone(PLATE, (0, y, bz + 0.28), (0, y + 0.15, bz + 0.28 + h), 0.08, n=4))
    cr.add('body', hull(PLATE_L, [(x, y, bz + 0.3) for x in (-0.22, 0.22) for y in (-0.35, 0.3)] + [(0, -0.05, bz + 0.36)]))
    cr.add('head', [limb(PLATE, (0, -0.4, bz + 0.05), (0, -0.85, bz + 0.12), 0.2, 0.15, n=6), ell(PEAT_D, (0, -0.88, bz + 0.12), (0.1, 0.03, 0.1), n=6, rings=1),
                    ell(EYE, (0.16, -0.55, bz + 0.24), (0.04, 0.03, 0.04), n=5, rings=1), ell(EYE, (-0.16, -0.55, bz + 0.24), (0.04, 0.03, 0.04), n=5, rings=1),
                    hull(PLATE_L, [(0.02, -0.5, bz + 0.18), (0.2, -0.5, bz + 0.18), (0.02, -0.62, bz + 0.32), (0.2, -0.48, bz + 0.3), (0.12, -0.65, bz + 0.2)])])
    crawler_legs(cr, n, 0.95, bz, L, PLATE, 'stone:1', 0.06)
    crawler_clips(cr, n, k, spit=True, top=bz + 0.3)
    cr.meta.update(skeleton='crawler', legs=n, foes=['grave-spitter'], height=1.1, radius=0.68, corpse=False)
    return cr

def mite():
    k = 1.0; n = 3; bz = 0.3; L = 0.6
    cr = Creature('minion_mite_a', crawler_bones(n, 0.48, bz, L))
    cr.add('body', [ell(PEAT_D, (0, 0.03, bz), (0.25, 0.32, 0.16), n=8, rings=2),
                    hull(PLATE, [(x * 0.3, y, bz + 0.08) for x in (-1, 1) for y in (-0.3, 0.36)] + [(0, -0.36, bz + 0.12), (0, 0.42, bz + 0.1), (0, 0.0, bz + 0.38), (0.22, 0.0, bz + 0.3), (-0.22, 0.0, bz + 0.3)]),
                    limb(STITCH, (0, -0.25, bz + 0.33), (0, 0.3, bz + 0.33), 0.03, 0.03, n=4)])
    cr.add('head', [ell(PEAT, (0, -0.32, bz + 0.0), (0.14, 0.12, 0.1), n=6, rings=2), ell(EYE, (0.07, -0.42, bz + 0.05), (0.03, 0.02, 0.03), n=4, rings=1),
                    ell(EYE, (-0.07, -0.42, bz + 0.05), (0.03, 0.02, 0.03), n=4, rings=1),
                    cone(PLATE_L, (0.06, -0.4, bz - 0.03), (0.1, -0.56, bz - 0.06), 0.03, n=4), cone(PLATE_L, (-0.06, -0.4, bz - 0.03), (-0.1, -0.56, bz - 0.06), 0.03, n=4)])
    crawler_legs(cr, n, 0.48, bz, L, 'stone:2', 'stone:1', 0.03)
    crawler_clips(cr, n, 0.5, top=bz + 0.2)
    cr.meta.update(skeleton='crawler', legs=n, foes=['grave-mite'], height=0.72, radius=0.38, corpse=False)
    return cr

def crawling_skull():
    """The bestiary's swarm skeleton: a skull scuttling on three finger-bone legs a side. Bone in stone, flame eyes."""
    n = 3; bz = 0.32; L = 0.42
    cr = Creature('undead_skull_crawler_a', crawler_bones(n, 0.42, bz, L))
    cr.add('body', [ell('stone:3', (0, 0.02, bz + 0.12), (0.24, 0.27, 0.22), n=8, rings=3), ell('stone:4', (0.06, -0.08, bz + 0.26), (0.13, 0.13, 0.08), n=6, rings=1)])
    cr.add('head', [hull('stone:2', [(x, y, z) for x in (-0.16, 0.16) for y in (-0.22, -0.32) for z in (bz - 0.06, bz + 0.06)]),
                    ell('ink:0', (0.09, -0.22, bz + 0.13), (0.07, 0.05, 0.065), n=6, rings=1), ell('ink:0', (-0.09, -0.22, bz + 0.13), (0.07, 0.05, 0.065), n=6, rings=1),
                    ell('glow', (0.09, -0.26, bz + 0.13), (0.03, 0.02, 0.03), n=4, rings=1), ell('glow', (-0.09, -0.26, bz + 0.13), (0.03, 0.02, 0.03), n=4, rings=1)] +
           [boxp('stone:4', (x - 0.02, -0.34, bz - 0.06), (x + 0.02, -0.3, bz)) for x in (-0.1, -0.035, 0.035, 0.1)])
    crawler_legs(cr, n, 0.42, bz, L, 'stone:3', 'stone:2', 0.028)
    crawler_clips(cr, n, 0.45, top=bz + 0.3)
    cr.meta.update(skeleton='crawler', legs=n, foes=['crawling-skull'], height=0.6, radius=0.36)
    return cr

def build():
    t = brute('minion_thrall_a'); t.meta.update(foes=['grave-thrall'], height=1.86, radius=0.7, corpse=False)
    c = brute('minion_colossus_a', k=1.65, ribs=True); c.meta.update(foes=['grave-colossus'], height=3.07, radius=1.15, corpse=False, rank='elite')
    return [t, spitter(), mite(), c, crawling_skull()]
