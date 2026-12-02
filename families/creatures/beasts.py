"""Four-legged beasts on one quadruped skeleton: the bramble hound and the thornback boar (and their elites).
Blender frame, facing -Y, left +X. Sizes against the hero (2.4): the hound stands 1.8 to its ears, the boar 2.3 at
the hump (new-game's bestiary art: 0.75 H and about 1 H)."""
from rig import Creature, ell, limb, cone, hull, mirror, lathe
from motion import *

LEGS = ('fl', 'fr', 'rl', 'rr')
LEG_BONES = [f'leg_{l}_{s}' for l in LEGS for s in ('up', 'lo')]

def quad_bones(d):
    """The quadruped skeleton from a few landmarks: d = dict(back, hip_y, sh_y, sh_x, hip_x, knee, neck, head,
    snout, jaw, tail, tail2). Every quadruped has the same bone names, so clips can be shared."""
    bz, sy, hy = d['back'], d['sh_y'], d['hip_y']
    b = [('root', (0, 0, 0), (0, 0, 0.3), None),
         ('body', (0, (sy + hy) / 2, bz), (0, (sy + hy) / 2 - 0.3, bz), 'root'),
         ('chest', (0, (sy + hy) / 2, bz), (0, sy - 0.1, bz + 0.08), 'body'),
         ('hips', (0, (sy + hy) / 2, bz), (0, hy + 0.2, bz + 0.03), 'body'),
         ('neck', d['neck'][0], d['neck'][1], 'chest'),
         ('head', d['neck'][1], d['head'], 'neck'),
         ('jaw', d['jaw'][0], d['jaw'][1], 'head'),
         ('tail', d['tail'][0], d['tail'][1], 'hips'),
         ('tail2', d['tail'][1], d['tail2'], 'tail')]
    for side, x in (('l', 1), ('r', -1)):
        for end, y, xx, par in (('f', sy, d['sh_x'], 'chest'), ('r', hy, d['hip_x'], 'hips')):
            kz, ky = d['knee']
            top = (x * xx, y, bz - 0.02)
            knee = (x * xx, y + (ky if end == 'r' else -ky * 0.3), kz)
            b.append((f'leg_{end}{side}_up', top, knee, par))
            b.append((f'leg_{end}{side}_lo', knee, (x * xx, y - 0.02, 0.06), f'leg_{end}{side}_up'))
    return b

# ---------------------------------------------------------------- the shared quadruped clips
def gait(dur, swing, lift, bob, pitch, phases, n=8, head=4.0, tail=10.0):
    """A running cycle in place: each leg swings swing° about its phase, the lower leg folds lift° while it comes
    forward; the body bobs (units) and rocks (degrees) twice a cycle; head and tail counter it a beat late."""
    def f(p):
        pose = {}
        for leg, ph in zip(LEGS, phases):
            s, c = S(p, ph), C(p, ph)
            pose[f'leg_{leg}_up'] = R(swing * s)
            pose[f'leg_{leg}_lo'] = R(lift * max(0.0, -c) * (1 if leg[0] == 'f' else -0.6))
        pose['root'] = T(0, 0, bob * (0.5 + 0.5 * C(p, 0.0) ** 2) - bob * 0.5)
        pose['body'] = R(pitch * S(p, 0.15))
        pose['neck'] = R(-head * S(p, 0.3))
        pose['tail'] = R(tail * 0.6 + tail * S(p, 0.45))
        pose['tail2'] = R(tail * 0.5 * S(p, 0.6))
        return pose
    return cyc(dur, n, f)

def breathe(dur, heave=0.02, pant=0.0, wag=0.0, n=8):
    def f(p):
        pose = {'body': T(0, 0, heave * S(p)), 'chest': R(-1.5 * S(p)), 'neck': R(2.5 * S(p, 0.12)),
                'tail': R(0, 0, wag * S(p * 2, 0.2)), 'tail2': R(0, 0, wag * 0.8 * S(p * 2, 0.35))}
        if pant: pose['jaw'] = R(pant * (0.5 + 0.5 * S(p * 4)))
        return pose
    return cyc(dur, n, f)

def quad_death(side=1, lie=0.0):
    """Falls onto its side (left down for side 1), legs stiff; lie is how high the body rests when down."""
    k = side
    return keys((0.0, {}),
                (0.12, ({'neck': R(-25), 'body': T(0, 0.05, 0.08)}, {})),
                (0.30, ({'root': RT((0, 30 * k, 0), (-0.3 * k, 0, 0.05)), 'neck': R(-10)}, held(R(-10), ['leg_fl_up', 'leg_fr_up']))),
                (0.55, ({'root': RT((0, 88 * k, 0), (-lie * k, 0, 0.0)), 'neck': R(8, 0, 0), 'tail': R(-20)},
                        {b: R(-22 if 'f' in b else 22) for b in ('leg_fl_up', 'leg_fr_up', 'leg_rl_up', 'leg_rr_up')})),
                (0.68, ({'root': RT((0, 82 * k, 0), (-lie * k, 0, 0.06)), 'neck': R(10)}, {})),
                (0.85, ({'root': RT((0, 86 * k, 0), (-lie * k, 0, 0.0)), 'neck': R(14), 'jaw': R(12)},
                        {b: R(-26 if 'f' in b else 26) for b in ('leg_fl_up', 'leg_fr_up', 'leg_rl_up', 'leg_rr_up')})),
                (1.1, ({'root': RT((0, 86 * k, 0), (-lie * k, 0, 0.0)), 'neck': R(14), 'jaw': R(12)},
                       {b: R(-26 if 'f' in b else 26) for b in ('leg_fl_up', 'leg_fr_up', 'leg_rl_up', 'leg_rr_up')})))

def quad_hit(dur=0.36):
    return keys((0.0, {}), (0.06, {'body': T(0, 0.14, 0.03), 'chest': R(-8), 'neck': R(-18), 'jaw': R(10)}),
                (0.16, {'body': T(0, 0.04, 0), 'chest': R(3), 'neck': R(6)}), (0.26, {'chest': R(-1), 'neck': R(-2)}), (dur, {}))

# ---------------------------------------------------------------- the bramble hound
def hound(name, old=False):
    d = dict(back=1.05, sh_y=-0.5, hip_y=0.5, sh_x=0.19, hip_x=0.19, knee=(0.55, 0.12),
             neck=((0, -0.6, 1.2), (0, -0.86, 1.5)), head=(0, -1.38, 1.5), jaw=((0, -1.0, 1.43), (0, -1.33, 1.37)),
             tail=((0, 0.7, 1.16), (0, 1.02, 1.22)), tail2=(0, 1.32, 1.1))
    cr = Creature(name, quad_bones(d))
    fur, dark, pale, thorn = ('steel:2', 'steel:1', 'steel:3', 'pine:2') if old else ('dirt:2', 'dirt:1', 'dirt:3', 'pine:3')
    muzzle = 'steel:4' if old else 'dirt:3'
    cr.add('chest', [ell(fur, (0, -0.3, 1.1), (0.31, 0.5, 0.34), n=8, rings=3), ell(pale, (0, -0.32, 0.88), (0.22, 0.36, 0.17), n=6, rings=2), ell(fur, (0, -0.62, 1.22), (0.27, 0.2, 0.28), n=8, rings=2)])
    cr.add('hips', [ell(fur, (0, 0.4, 1.08), (0.26, 0.38, 0.27), n=8, rings=3)])
    # the thorn ridge along the spine, raked back: what reads at a distance
    for y, z, h, bone in ((-0.62, 1.4, 0.30, 'chest'), (-0.38, 1.44, 0.36, 'chest'), (-0.12, 1.44, 0.32, 'chest'), (0.16, 1.36, 0.30, 'hips'), (0.42, 1.33, 0.26, 'hips'), (0.64, 1.27, 0.2, 'hips')):
        cr.add(bone, cone(thorn, (0, y, z - 0.04), (0, y + h * 0.75, z + h * 1.25), 0.1, n=4))
    for x in (0.09, -0.09):
        for y, z in ((-0.5, 1.28), (-0.22, 1.32), (0.3, 1.26)):
            cr.add('chest' if y < 0 else 'hips', cone(thorn, (x * 1.6, y, z), (x * 3.2, y + 0.15, z + 0.26), 0.06, n=4))
    cr.add('neck', [limb(fur, (0, -0.58, 1.18), (0, -0.86, 1.5), 0.23, 0.17, n=6)])
    head = [ell(fur, (0, -0.96, 1.57), (0.21, 0.23, 0.19), n=8, rings=3),
            limb(muzzle, (0, -1.05, 1.52), (0, -1.4, 1.47), 0.12, 0.085, n=6),
            ell(dark if not old else 'steel:0', (0, -1.4, 1.48), (0.045, 0.04, 0.035), n=6, rings=2),
            ell('glow', (0.1, -1.1, 1.62), (0.035, 0.03, 0.03), n=6, rings=2), ell('glow', (-0.1, -1.1, 1.62), (0.035, 0.03, 0.03), n=6, rings=2)]
    for x in (1, -1):
        head.append(cone(dark, (x * 0.09, -0.9, 1.68), (x * 0.15, -0.84, 1.96), 0.06, n=4, sq=0.6))
    if old:
        head.append(limb(muzzle, (0.13, -1.0, 1.66), (0.15, -1.18, 1.48), 0.025, 0.02, n=4))   # a scar over the eye
    cr.add('head', head)
    cr.add('jaw', [limb(fur, (0, -1.0, 1.42), (0, -1.32, 1.38), 0.065, 0.045, n=6)])
    cr.add('tail', [limb(fur, (0, 0.68, 1.16), (0, 1.04, 1.23), 0.09, 0.1, n=5)])
    cr.add('tail2', [limb(fur, (0, 1.02, 1.22), (0, 1.26, 1.13), 0.1, 0.08, n=5), cone(thorn, (0, 1.24, 1.14), (0, 1.46, 1.02), 0.08, n=4)])
    for side, x in (('l', 1), ('r', -1)):
        X = x * 0.19
        cr.add(f'leg_f{side}_up', [limb(fur, (X, -0.5, 1.08), (X, -0.46, 0.55), 0.14, 0.085, n=6)])
        cr.add(f'leg_f{side}_lo', [limb(dark, (X, -0.46, 0.55), (X, -0.5, 0.1), 0.075, 0.06, n=5), ell(dark, (X, -0.56, 0.05), (0.08, 0.12, 0.06), n=6, rings=2)])
        cr.add(f'leg_r{side}_up', [ell(fur, (X, 0.44, 0.92), (0.13, 0.24, 0.26), n=6, rings=2), limb(fur, (X, 0.5, 1.0), (X, 0.62, 0.55), 0.13, 0.08, n=6)])
        cr.add(f'leg_r{side}_lo', [limb(dark, (X, 0.62, 0.55), (X, 0.52, 0.1), 0.075, 0.06, n=5), ell(dark, (X, 0.47, 0.05), (0.08, 0.12, 0.06), n=6, rings=2)])
    # clips (bestiary timings: idle 8x150 breath, run 6x80 gallop, strike impact about 0.3 s, death about 1 s)
    cr.clip('idle', 1.6, breathe(1.6, 0.018, pant=9, wag=8))
    cr.clip('fidget', 1.2, keys((0, {}), (0.25, {'neck': R(38), 'head': R(12), 'body': T(0, -0.05, -0.04), 'tail': R(15)}),
                                (0.4, {'neck': R(34), 'head': R(18), 'tail': R(20)}), (0.55, {'neck': R(38), 'head': R(10), 'tail': R(15)}),
                                (0.7, {'neck': R(34), 'head': R(18), 'tail': R(20)}), (0.95, {'neck': R(5), 'tail': R(6)}), (1.2, {})), loop=False)
    cr.clip('walk', 0.9, gait(0.9, 20, 38, 0.03, 2, (0.0, 0.5, 0.75, 0.25), head=2.0, tail=6.0), speed=1.4)
    cr.clip('run', 0.48, gait(0.48, 34, 55, 0.09, 6, (0.0, 0.08, 0.5, 0.58)), speed=4.8)
    lunge = {'body': T(0, -0.5, 0.06), 'chest': R(-5), 'neck': R(-22), 'head': R(-6), 'jaw': R(32),
             'leg_fl_up': R(-45), 'leg_fr_up': R(-40), 'leg_rl_up': R(30), 'leg_rr_up': R(28), 'leg_rl_lo': R(-10), 'leg_rr_lo': R(-10), 'tail': R(-10)}
    coil = {'body': T(0, 0.18, -0.12), 'chest': R(6), 'neck': R(14), 'head': R(-8), 'jaw': R(14), 'leg_rl_up': R(-18), 'leg_rr_up': R(-18),
            'leg_rl_lo': R(26), 'leg_rr_lo': R(26), 'leg_fl_up': R(8), 'leg_fr_up': R(8), 'tail': R(-15)}
    cr.clip('attack', 0.62, keys((0, {}), (0.16, coil), (0.25, merge(coil, {'body': T(0, 0.03, -0.02)})), (0.31, lunge),
                                  (0.38, merge(lunge, {'jaw': R(-30), 'neck': R(10)})), (0.5, {'body': T(0, -0.15, 0), 'neck': R(4)}), (0.62, {})),
            loop=False, beats={'impact': 0.31})
    cr.clip('cast', 0.7, keys((0, {}), (0.2, {'body': R(-14), 'chest': R(-10), 'leg_fl_up': R(-30), 'leg_fr_up': R(-24), 'neck': R(-30), 'jaw': R(30)}),
                               (0.5, {'body': R(-16), 'chest': R(-10), 'leg_fl_up': R(-34), 'leg_fr_up': R(-20), 'neck': R(-34), 'jaw': R(36)}), (0.7, {})),
            loop=False, beats={'release': 0.2})   # the roar: rears and howls (hounds don't cast; a war-cry)
    cr.clip('hurt', 0.36, quad_hit(), loop=False)
    cr.clip('dead', 1.1, quad_death(1, 0.95), loop=False)
    cr.meta.update(skeleton='quad', height=1.96, radius=0.75 if not old else 0.9)
    return cr

# ---------------------------------------------------------------- the thornback boar
def boar(name, k=1.0, old=False, tusker=False):
    d = dict(back=1.45, sh_y=-0.55, hip_y=0.75, sh_x=0.3, hip_x=0.27, knee=(0.62, 0.1),
             neck=((0, -0.75, 1.55), (0, -1.0, 1.45)), head=(0, -1.75, 0.95), jaw=((0, -1.25, 1.02), (0, -1.6, 0.8)),
             tail=((0, 1.15, 1.5), (0, 1.35, 1.42)), tail2=(0, 1.5, 1.2))
    bones = quad_bones(d)
    if k != 1.0: bones = [(n, tuple(c * k for c in h), tuple(c * k for c in t), p) for n, h, t, p in bones]
    cr = Creature(name, bones)
    hide, dark, mane, thorn, tusk, snout = 'dirt:1', 'dirt:0', 'dirt:0', 'pine:2', 'dirt:4', 'dirt:3'
    if old: hide, mane = 'dirt:1', 'steel:2'
    P = []   # (bone, part) in the boar's own units, scaled by k below
    P += [('chest', ell(hide, (0, -0.42, 1.55), (0.52, 0.62, 0.72), n=10, rings=4)),        # the shoulder hump
          ('chest', ell(dark, (0, -0.2, 1.2), (0.42, 0.55, 0.38), n=8, rings=2)),
          ('hips', ell(hide, (0, 0.62, 1.38), (0.42, 0.55, 0.45), n=8, rings=3)),
          ('hips', ell(dark, (0, 0.35, 1.15), (0.38, 0.45, 0.32), n=8, rings=2))]
    # the mane and the thorn ridge
    P += [('chest', hull(mane, [(0.14, -0.9, 1.95), (-0.14, -0.9, 1.95), (0.18, -0.2, 2.32), (-0.18, -0.2, 2.32), (0.12, 0.25, 2.05), (-0.12, 0.25, 2.05), (0, -0.5, 2.36), (0.3, -0.4, 1.9), (-0.3, -0.4, 1.9)]))]
    for y, z, h, bone in ((-0.72, 2.12, 0.38, 'chest'), (-0.45, 2.3, 0.5, 'chest'), (-0.15, 2.32, 0.52, 'chest'), (0.18, 2.12, 0.44, 'hips'), (0.48, 1.92, 0.36, 'hips'), (0.78, 1.8, 0.28, 'hips')):
        P.append((bone, cone(thorn, (0, y, z - 0.1), (0, y + h * 0.6, z + h * 0.8), 0.1, n=4)))
        for x in (1, -1): P.append((bone, cone(thorn, (x * 0.16, y + 0.05, z - 0.16), (x * 0.4, y + h * 0.45, z + h * 0.45), 0.07, n=4)))
    P += [('neck', ell(hide, (0, -0.92, 1.42), (0.38, 0.3, 0.38), n=8, rings=2))]
    head = [hull(hide, [(0.32, -1.0, 1.72), (-0.32, -1.0, 1.72), (0.36, -0.98, 1.15), (-0.36, -0.98, 1.15), (0.2, -1.72, 1.05), (-0.2, -1.72, 1.05),
                        (0.2, -1.72, 0.78), (-0.2, -1.72, 0.78), (0.3, -1.3, 1.0), (-0.3, -1.3, 1.0)]),
            lathe(snout, [(0, 0.19), (0.06, 0.19)], 8, c=(0, 0, 0)),                        # placeholder, replaced below
            ell('glow', (0.25, -1.22, 1.5), (0.04, 0.035, 0.035), n=6, rings=2), ell('glow', (-0.25, -1.22, 1.5), (0.04, 0.035, 0.035), n=6, rings=2),
            hull(dark, [(0.34, -1.12, 1.62), (-0.34, -1.12, 1.62), (0.3, -1.3, 1.58), (-0.3, -1.3, 1.58), (0.32, -1.08, 1.74), (-0.32, -1.08, 1.74)])]   # the brow
    head[1] = hull(snout, [(x * 0.2, y, z) for x in (1, -1) for y in (-1.71, -1.79) for z in (0.8, 1.04)] + [(0.13, -1.8, 1.08), (-0.13, -1.8, 1.08)])
    for x in (1, -1):
        head.append(cone(dark, (x * 0.27, -1.0, 1.65), (x * 0.45, -0.82, 1.95), 0.1, n=4, sq=0.5))   # ears
        tl = 1.25 if tusker else 1.0
        head.append(limb(tusk, (x * 0.2, -1.55, 0.86), (x * 0.3, -1.78, 0.98), 0.06, 0.05, n=5))
        head.append(cone(tusk, (x * 0.3, -1.76, 0.97), (x * (0.36 + 0.06 * tl), -1.86 - 0.05 * tl, 1.2 + 0.15 * tl), 0.05, n=5))   # tusks hook up past the snout
    if old or tusker:
        head.append(limb('dirt:4', (0.3, -1.05, 1.5), (0.22, -1.4, 1.2), 0.03, 0.03, n=4))
        P.append(('chest', limb('dirt:4', (0.5, -0.7, 1.75), (0.52, -0.2, 1.35), 0.035, 0.035, n=4)))
        P.append(('chest', limb('dirt:4', (0.52, -0.55, 1.95), (0.53, -0.05, 1.55), 0.035, 0.035, n=4)))
    P += [('head', p) for p in head]
    P += [('jaw', hull(dark, [(0.16, -1.25, 1.0), (-0.16, -1.25, 1.0), (0.13, -1.62, 0.8), (-0.13, -1.62, 0.8), (0.12, -1.3, 0.85), (-0.12, -1.3, 0.85)]))]
    P += [('tail', limb(hide, (0, 1.12, 1.5), (0, 1.36, 1.4), 0.06, 0.05, n=4)), ('tail2', cone(mane, (0, 1.34, 1.42), (0, 1.48, 1.12), 0.08, n=4))]
    for side, x in (('l', 1), ('r', -1)):
        Xf, Xr = x * 0.3, x * 0.27
        P += [(f'leg_f{side}_up', limb(hide, (Xf, -0.55, 1.4), (Xf, -0.58, 0.62), 0.2, 0.14, n=6)),
              (f'leg_f{side}_lo', limb(dark, (Xf, -0.58, 0.62), (Xf, -0.57, 0.12), 0.12, 0.1, n=6)),
              (f'leg_f{side}_lo', hull(dark, [(Xf + a, -0.57 + b, z) for a in (-0.11, 0.11) for b in (-0.12, 0.1) for z in (0.0, 0.14)])),
              (f'leg_r{side}_up', ell(hide, (Xr, 0.72, 1.2), (0.17, 0.3, 0.34), n=6, rings=2)),
              (f'leg_r{side}_up', limb(hide, (Xr, 0.75, 1.3), (Xr, 0.85, 0.62), 0.17, 0.12, n=6)),
              (f'leg_r{side}_lo', limb(dark, (Xr, 0.85, 0.62), (Xr, 0.74, 0.12), 0.11, 0.09, n=6)),
              (f'leg_r{side}_lo', hull(dark, [(Xr + a, 0.73 + b, z) for a in (-0.1, 0.1) for b in (-0.12, 0.1) for z in (0.0, 0.14)]))]
    for bone, p in P:
        cr.add(bone, ('hull', p[1], [tuple(c * k for c in q) for q in p[2]]))
    # clips: heavy; idle 8x200 shoulder heave and a snort, run a low charge, attack = head low then a tusk toss
    cr.clip('idle', 1.6, keys(*[(1.6 * i / 8, {'chest': {'s': (1, 1, 1 + 0.025 * S(i / 8))}, 'neck': R(3 * S(i / 8, 0.15)),
                                                 'head': R(-6 if i == 7 else 0), 'tail': R(0, 0, 14 * S(i / 4))}) for i in range(8)]))
    paw = {'leg_fl_up': R(-28), 'leg_fl_lo': R(40)}
    cr.clip('fidget', 1.3, keys((0, {}), (0.2, paw), (0.35, {'leg_fl_up': R(10)}), (0.55, paw), (0.7, {'leg_fl_up': R(10)}),
                                (0.95, {'neck': R(-6), 'head': R(-14), 'body': T(0, 0.05, 0)}), (1.1, {'neck': R(4)}), (1.3, {})), loop=False)
    cr.clip('walk', 1.0, gait(1.0, 16, 30, 0.04 * k, 1.5, (0.0, 0.5, 0.75, 0.25), head=3.0, tail=8.0), speed=round(1.3 * k, 2))
    cr.clip('run', 0.56, [(t, merge(p, {'neck': R(14), 'head': R(8)})) for t, p in gait(0.56, 28, 50, 0.1 * k, 4, (0.0, 0.5, 0.45, 0.95))], speed=round(3.6 * k, 2))
    low = {'body': T(0, 0.2 * k, -0.1 * k), 'chest': R(10), 'neck': R(20), 'head': R(16), 'leg_rl_up': R(-14), 'leg_rr_up': R(-14), 'leg_rl_lo': R(20), 'leg_rr_lo': R(20)}
    toss = {'body': T(0, -0.55 * k, 0.05 * k), 'chest': R(-8), 'neck': R(-10), 'head': R(-34), 'jaw': R(16),
            'leg_fl_up': R(-30), 'leg_fr_up': R(-24), 'leg_rl_up': R(26), 'leg_rr_up': R(24)}
    cr.clip('attack', 0.72, keys((0, {}), (0.2, low), (0.3, merge(low, {'chest': R(2)})), (0.38, toss), (0.48, merge(toss, {'head': R(-12)})), (0.6, {'body': T(0, -0.15 * k, 0)}), (0.72, {})),
            loop=False, beats={'impact': 0.38})
    rear = {'body': R(-22), 'leg_fl_up': R(-40), 'leg_fr_up': R(-30), 'leg_fl_lo': R(35), 'leg_fr_lo': R(30), 'neck': R(-20), 'head': R(-15), 'jaw': R(25), 'root': T(0, 0.25 * k, 0)}
    cr.clip('cast', 0.8, keys((0, {}), (0.22, rear), (0.42, merge(rear, {'body': R(-4)})), (0.55, {'body': R(6), 'neck': R(10)}), (0.8, {})),
            loop=False, beats={'release': 0.5})   # the squealing rear-up: Shield Wall, a stomp
    cr.clip('hurt', 0.36, quad_hit(), loop=False)
    cr.clip('dead', 1.2, quad_death(-1, 1.25 * k), loop=False)
    cr.meta.update(skeleton='quad', height=round(2.36 * k, 2), radius=round(0.9 * k, 2))
    return cr

def build():
    out = [hound('hound_bramble_a'), hound('hound_brindle_a', old=True), boar('boar_thornback_a'), boar('boar_gorebrow_a', k=1.2, old=True),
           boar('boar_tusker_a', k=1.3, tusker=True)]
    out[0].meta['foes'] = ['bramblehound']; out[1].meta['foes'] = ['old-brindle']
    out[2].meta['foes'] = ['thornback']; out[3].meta['foes'] = ['old-gorebrow']; out[4].meta['foes'] = ['old-tusker']
    return out
