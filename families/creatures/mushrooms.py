"""The mushrooms: a tapered stem that bends from the root (more toward the top), a cap that lags the sway, two little
root-feet and a face on the stem under the cap's shadow, on the `stalk` skeleton. Sizes from new-game's bestiary
(H = 2.4; the art's px are H / 32): a puffcap 0.65 H, a shelfcap about 1 H, the Gillmother 2 H."""
import math
from rig import Creature, ell, cone, hull, lathe, limb, mirror
from motion import *

def stalk_bones(sh, ch, fw, extra=()):
    """sh: stem height, ch: cap height above it, fw: half the feet's spread."""
    b = [('root', (0, 0, 0), (0, 0, 0.2), None),
         ('stem', (0, 0, 0.05), (0, 0, sh * 0.5), 'root'),
         ('stem2', (0, 0, sh * 0.5), (0, 0, sh), 'stem'),
         ('cap', (0, 0, sh), (0, 0, sh + ch), 'stem2'),
         ('foot_l', (fw, 0, 0.1), (fw, -0.25, 0.1), 'root'),
         ('foot_r', (-fw, 0, 0.1), (-fw, -0.25, 0.1), 'root')]
    return b + list(extra)

def stem_weights(sh, caps=()):
    def w(co):
        z = co.z / sh
        if z < 0.3: return {'stem': 1.0}
        if z < 0.7: t = (z - 0.3) / 0.4; return {'stem': 1 - t, 'stem2': t}
        return {'stem2': 1.0}
    return w

def stem(m, sh, r0, r1, n=8):
    """A stem flaring at the root, tapering up, one step darker on its right (−X) half by the light."""
    return lathe(m, [(0.0, r0 * 1.25), (0.12 * sh, r0), (0.6 * sh, (r0 + r1) / 2), (sh, r1)], n)

def eyes(m, z, r, k=1.0, brow=None):
    """Two eyes on the stem's front at height z (stem radius r there) and, if brow, a slanted brow over each."""
    ps = []
    for x in (1, -1):
        X = x * r * 0.42
        y = -math.sqrt(max(0.0, r * r - X * X)) - 0.015
        ps.append(ell(m, (X, y, z), (0.06 * k, 0.04 * k, 0.085 * k), n=6, rings=2))
        if brow:
            ps.append(hull(brow, [(x * r * 0.15, y - 0.03, z + 0.13 * k), (x * r * 0.75, y + 0.03, z + 0.2 * k), (x * r * 0.15, y + 0.05, z + 0.13 * k),
                                  (x * r * 0.75, y + 0.1, z + 0.2 * k), (x * r * 0.45, y + 0.0, z + 0.19 * k)]))
    return ps

def cap_dome(m, z0, rx, rz, ry=None, n=10, lip=0.12):
    """A dome cap: rings from the lip (a little under z0) to the crown."""
    ry = ry or rx
    prof = [(-lip * rz, 0.86), (0.0, 1.0), (0.35 * rz, 0.93), (0.65 * rz, 0.72), (0.88 * rz, 0.42), (rz, 0.08)]
    pts = []
    for h, k in prof:
        for i in range(n):
            a = 2 * math.pi * i / n
            pts.append((rx * k * math.cos(a), ry * k * math.sin(a), z0 + h))
    return hull(m, pts)

def spots(m, z0, rx, rz, places, size=0.1):
    """Small spots on a dome cap: places = [(azimuth from the front toward +X, height fraction)]."""
    ps = []
    for az, f in places:
        k = {0.25: 0.95, 0.5: 0.8, 0.75: 0.55}.get(f, 0.9)
        a = math.radians(-90 + az)
        r = rx * (0.98 if f <= 0.3 else 0.93 if f <= 0.5 else 0.72 if f <= 0.7 else 0.45)
        z = z0 + rz * f
        ps.append(ell(m, (r * math.cos(a), r * math.sin(a), z), (size, size, size * 0.6), n=5, rings=1))
    return ps

def feet(m, fw, r=0.13):
    return {'foot_l': [ell(m, (fw, -0.08, 0.08), (r, r * 1.4, r * 0.6), n=6, rings=2)], 'foot_r': [ell(m, (-fw, -0.08, 0.08), (r, r * 1.4, r * 0.6), n=6, rings=2)]}

def mushroom_clips(cr, sh, k=1.0, caster=True, boss=False):
    cs = lambda a, b: {'s': (a, a, b)}
    cr.clip('idle', 1.76, cyc(1.76, 8, lambda p: {'stem': R(0, 3 * S(p), 0), 'stem2': R(1.5 * S(p, 0.2), 4 * S(p, 0.1), 0), 'cap': {'r': (0, -3 * S(p, 0.25), 0), 's': (1 + 0.025 * S(p), 1 + 0.025 * S(p), 1 + 0.05 * S(p))}}))
    cr.clip('fidget', 0.96, keys((0, {}), (0.2, {'cap': cs(1.08, 0.78), 'stem2': R(-6)}), (0.3, {'cap': cs(0.94, 1.2), 'stem2': R(10)}),
                                 (0.42, {'cap': R(0, 8, 0), 'stem2': R(2)}), (0.54, {'cap': R(0, -7, 0)}), (0.66, {'cap': R(0, 4, 0)}), (0.96, {})), loop=False)
    def waddle(p, a=7.0, lift=0.1):
        return {'root': RT((0, a * S(p), 0), (0, 0, 0.03 * k * abs(S(p)))), 'stem2': R(4, -a * 0.5 * S(p, 0.12), 0), 'cap': R(0, -a * 0.6 * S(p, 0.25), 0),
                'foot_l': T(0, -0.1 * k * C(p), lift * k * max(0.0, S(p))), 'foot_r': T(0, 0.1 * k * C(p), lift * k * max(0.0, -S(p)))}
    cr.clip('walk', 0.96, cyc(0.96, 8, lambda p: waddle(p, 6, 0.08)), speed=round(0.9 * k, 2))
    cr.clip('run', 0.48, cyc(0.48, 6, lambda p: merge(waddle(p, 9, 0.14), {'stem': R(8)})), speed=round(2.6 * k, 2))
    rear = {'stem': R(-10), 'stem2': R(-14), 'cap': R(-8), 'root': T(0, 0.1 * k, 0)}
    butt = {'stem': R(18), 'stem2': R(24), 'cap': R(10), 'root': T(0, -0.3 * k, 0)}
    cr.clip('attack', 0.53, keys((0, {}), (0.09, rear), (0.24, merge(rear, {'stem2': R(-2)})), (0.3, butt), (0.39, merge(butt, {'cap': cs(1.1, 0.85)})), (0.53, {})),
            loop=False, beats={'impact': 0.3})
    if caster:
        gather = {'cap': {'s': (1.08, 1.08, 0.7)}, 'stem2': R(-4)}
        cr.clip('cast', 0.26, keys((0, {}), (0.13, merge(gather, {'cap': cs(0.98, 1.1)})), (0.26, gather)), loop=False)
        cr.clip('channel', 0.24, keys((0, gather), (0.12, merge(gather, {'cap': R(0, 3, 0)}))))
        cr.clip('release', 0.4, keys((0, gather), (0.06, {'cap': cs(1.12, 1.3), 'stem2': R(-6)}), (0.17, {'cap': cs(0.95, 0.92)}), (0.28, {'cap': cs(1.02, 1.04)}), (0.4, {})),
                loop=False, beats={'release': 0.06})
    cr.clip('hurt', 0.39, keys((0, {}), (0.05, {'stem2': R(-14, 6, 0), 'cap': R(-8, -6, 0)}), (0.14, {'stem2': R(6, -4, 0), 'cap': R(6, 4, 0)}), (0.26, {'stem2': R(-2)}), (0.39, {})), loop=False)
    over = {'stem': R(30, 0, 18), 'stem2': R(40, 0, 20), 'cap': RT((50, 30, 0), (0.55 * sh, -0.2 * sh, -0.55 * sh)), 'foot_l': R(0, 0, 0)}
    cr.clip('dead', 1.19, keys((0, {}), (0.1, {'stem2': R(0, 8, 0), 'cap': R(0, -8, 0)}), (0.2, {'stem2': R(0, -8, 0), 'cap': R(0, 8, 0)}),
                               (0.45, {'stem': R(20, 0, 10), 'stem2': R(30, 0, 14), 'cap': R(14, 10, 0)}), (0.7, over),
                               (0.85, merge(over, {'cap': T(0, 0, 0.06 * sh)})), (1.19, merge(over, {'stem2': {'s': (0.85, 0.85, 0.85)}}))), loop=False)
    seed = {'root': {'s': 0.12}}
    cr.clip('spawn', 0.55, keys((0, seed), (0.12, {'root': {'s': (0.4, 0.4, 0.6)}, 'cap': cs(0.5, 0.5)}), (0.26, {'root': {'s': (0.85, 0.85, 1.1)}, 'cap': cs(0.8, 1.1)}),
                                (0.38, {'cap': cs(1.15, 0.9)}), (0.47, {'cap': cs(0.97, 1.03)}), (0.55, {})), loop=False)

def mushroom(name, foes, sh, r0, r1, cap, capz, stemm, eye, extra=None, fw=None, caster=True, k=1.0, brow=None, height=None):
    """cap: parts on the cap bone; capz: the cap's height above the stem top (for its bone)."""
    fw = fw if fw is not None else r0 * 0.9
    cr = Creature(name, stalk_bones(sh, capz, fw))
    cr.add(stem_weights(sh), [stem(stemm + ':2', sh, r0, r1)] + eyes(eye, sh * 0.5, (r0 + r1) / 2 * 1.02, k=max(1.1, k), brow=brow))
    cr.add('cap', cap)
    for b, ps in feet(stemm + ':1', fw, 0.12 * max(k, 0.6)).items(): cr.add(b, ps)
    for b, ps in (extra or {}).items(): cr.add(b, ps)
    mushroom_clips(cr, sh, k, caster)
    cr.meta.update(skeleton='stalk', foes=list(foes))
    return cr

def build():
    out = []
    # puffcap: an ember-red dome with bone spots on a pale stem; spores puff from the cap top
    sh, rx, rz = 0.95, 0.82, 0.58
    out.append(mushroom('mushroom_puffcap_a', ['puffcap'], sh, 0.28, 0.24,
                        [cap_dome('autumn:2', sh - 0.05, rx, rz)] + spots('stone:4', sh - 0.05, rx, rz, [(10, 0.5), (70, 0.3), (-60, 0.45), (180, 0.5), (120, 0.75), (-130, 0.7), (0, 0.85)], 0.09),
                        rz, 'stone', 'glow', brow='autumn:0'))
    out[-1].meta.update(height=round(sh + rz, 2), radius=0.75)
    # sporeling (and the glade-sporeling): a puffcap at half size, hopping
    k = 0.48
    out.append(mushroom('mushroom_sporeling_a', ['sporeling', 'glade-sporeling'], sh * k + 0.08, 0.17, 0.15,
                        [cap_dome('autumn:2', sh * k + 0.04, rx * k * 1.15, rz * k * 1.1)] + spots('stone:4', sh * k + 0.04, rx * k * 1.15, rz * k * 1.1, [(15, 0.5), (-70, 0.4), (150, 0.5), (0, 0.85)], 0.06),
                        rz * k, 'stone', 'glow', caster=False, k=0.7))
    out[-1].meta.update(height=round(sh * k + 0.08 + rz * k * 1.1, 2), radius=0.42)
    # rotcap: a tall narrow dark cap with warts, no spots
    sh, rx, rz = 1.15, 0.6, 0.78
    warts = [ell('dirt:0', (0.55 * math.cos(math.radians(a)), 0.55 * math.sin(math.radians(a)), sh + 0.1 + z), (0.07, 0.07, 0.07), n=5, rings=1) for a, z in ((-80, 0.1), (-20, 0.25), (60, 0.05), (150, 0.2), (220, 0.12), (-130, 0.3))]
    out.append(mushroom('mushroom_rotcap_a', ['rotcap'], sh, 0.27, 0.22, [cap_dome('dirt:1', sh - 0.08, rx, rz, n=9, lip=0.2)] + warts, rz, 'stone', 'glow', caster=False, brow='stone:0'))
    out[-1].meta.update(height=round(sh + rz, 2), radius=0.6)
    # glowcap: a moss-green cap whose spots shine (the healer)
    sh, rx, rz = 1.05, 0.75, 0.6
    out.append(mushroom('mushroom_glowcap_a', ['glowcap'], sh, 0.24, 0.2,
                        [cap_dome('grass:2', sh - 0.05, rx, rz)] + spots('grass:4', sh - 0.05, rx, rz, [(0, 0.5), (60, 0.3), (-55, 0.35), (120, 0.55), (-140, 0.5), (180, 0.3), (30, 0.85)], 0.1),
                        rz, 'stone', 'glow', brow='grass:0'))
    out[-1].meta.update(height=round(sh + rz, 2), radius=0.6)
    # shelfcap: a bracket fungus, three shelves stacked up a thick stem (the tank)
    sh, r0, r1 = 1.95, 0.42, 0.34
    shelves = []
    for bone, z, s in (('shelf1', 0.62, 1.0), ('shelf2', 1.12, 0.8), ('shelf3', 1.6, 0.62)):
        rx = 0.95 * s
        pts = [(rx * math.cos(a) * 1.0, rx * 0.8 * math.sin(a) + 0.02, z + dz) for a in [math.radians(t) for t in range(0, 360, 36)] for dz in (-0.04 * s, 0.13 * s)]
        pts += [(0, 0, z + 0.22 * s)]
        shelves.append((bone, z, [hull('dirt:2', pts), lathe('dirt:3', [(z + 0.1 * s, rx * 0.72), (z + 0.15 * s, rx * 0.55)], 10)]))
    extra_bones = [(b, (0, 0, z), (0, -0.5, z), 'stem' if z < sh * 0.5 else 'stem2') for b, z, _ in shelves]
    cr = Creature('mushroom_shelfcap_a', stalk_bones(sh, 0.3, 0.38, extra_bones))
    cr.add(stem_weights(sh), [stem('dirt:1', sh, r0, r1)] + eyes('glow', 0.95, 0.4, k=1.2, brow='dirt:0'))
    cr.add('cap', [lathe('dirt:3', [(sh - 0.05, 0.4), (sh + 0.12, 0.32), (sh + 0.25, 0.1)], 9)])
    for bn, z, ps in shelves: cr.add(bn, ps)
    for b, ps in feet('dirt:0', 0.38, 0.15).items(): cr.add(b, ps)
    mushroom_clips(cr, sh, 1.0, caster=True)
    # the shelves lag the sway, each more than the one under it
    lag = lambda t, d: {f'shelf{i}': R(0, -2.5 * i * S(t / d, 0.1 * i), 0) for i in (1, 2, 3)}
    cr.clips = [(n, d, [(t, merge(p, lag(t, d))) for t, p in ks] if n == 'idle' else ks, l, b) for n, d, ks, l, b in cr.clips]
    cr.meta.update(skeleton='stalk', foes=['shelfcap'], height=round(sh + 0.25, 2), radius=0.95)
    out.append(cr)
    out.append(sporemother())
    out.append(gillmother())
    return out

def sporemother():
    sh, rx, rz = 1.2, 1.2, 0.82
    gills = lathe('dirt:1', [(sh - 0.2, rx * 0.86), (sh - 0.08, rx * 0.95), (sh - 0.12, 0.4)], 12)
    cap = [cap_dome('stone:2', sh - 0.05, rx, rz, n=12), gills] + spots('gold:3', sh - 0.05, rx, rz, [(0, 0.5), (50, 0.3), (-45, 0.3), (100, 0.55), (-110, 0.5), (170, 0.35), (25, 0.85), (-150, 0.75)], 0.12)
    cr = mushroom('mushroom_sporemother_a', ['sporemother'], sh, 0.46, 0.4, cap, rz, 'dirt', 'glow', k=1.2, brow='dirt:0')
    cr.meta.update(height=round(sh + rz, 2), radius=1.2, rank='elite')
    return cr

def gillmother():
    sh, rx, rz = 2.8, 2.85, 1.8
    sprouts = []
    sp_bones = []
    for i, (x, y) in enumerate(((0.6, -0.4), (-0.75, 0.1), (0.1, 0.75))):
        z = sh - 0.05 + rz * 0.9
        b = f'sprout{i + 1}'
        sp_bones.append((b, (x, y, z - 0.1), (x, y, z + 0.7), 'cap'))
        sprouts.append((b, [limb('dirt:3', (x, y, z - 0.1), (x, y, z + 0.6), 0.1, 0.08, n=5), cap_dome('autumn:2', z + 0.58, 0.32, 0.26, n=7)]))
    cr = Creature('mushroom_gillmother_a', stalk_bones(sh, rz, 0.95, sp_bones))
    cr.add(stem_weights(sh), [stem('dirt:2', sh, 0.95, 0.82, n=10)] + eyes('glow', sh * 0.5, 0.92, k=2.2, brow='dirt:0')
           + [limb('dirt:1', (x * 0.9, -0.3, 0.2), (x * 0.8, -0.35, 1.6), 0.05, 0.04, n=4) for x in (1, -1)])   # bark streaks
    lichen = [ell('pine:3', (rx * 0.94 * math.cos(math.radians(a)), rx * 0.94 * math.sin(math.radians(a)), sh + 0.45), (0.4, 0.36, 0.16), n=6, rings=1) for a in (-60, 40, 160)]
    gl = lathe('dirt:0', [(sh - 0.3, rx * 0.86), (sh - 0.1, rx * 0.96), (sh - 0.2, 1.0)], 14)
    cr.add('cap', [cap_dome('dirt:2', sh - 0.05, rx, rz, n=14), gl] + lichen + spots('glow', sh - 0.05, rx, rz, [(10, 0.3), (-50, 0.5), (75, 0.5), (140, 0.3), (-140, 0.35), (200, 0.6)], 0.18))
    for b, ps in sprouts: cr.add(b, ps)
    for b, ps in feet('dirt:1', 0.95, 0.3).items(): cr.add(b, ps)
    mushroom_clips(cr, sh, 2.0, caster=True, boss=True)
    for i in (1, 2, 3):   # the sproutlings sway late on the cap
        cr.clips = [(n, d, [(t, merge(p, {f'sprout{i}': R(6 * S(t / d, 0.1 * i), 8 * S(t / d, 0.3 + 0.1 * i), 0)})) for t, p in ks] if n == 'idle' else ks, l, b) for n, d, ks, l, b in cr.clips]
    slam = {'stem': R(-8), 'stem2': R(-12), 'cap': {'r': (-10, 0, 0), 's': (1.05, 1.05, 0.9)}}
    cr.clip('slam', 1.2, keys((0, {}), (0.4, slam), (0.62, merge(slam, {'stem2': R(-4)})), (0.72, {'stem': R(14), 'stem2': R(22), 'cap': RT((14, 0, 0), (0, 0, -0.2))}),
                              (0.9, {'stem': R(10), 'stem2': R(14)}), (1.2, {})), loop=False, beats={'impact': 0.72})   # Cap Slam
    cr.meta.update(skeleton='stalk', foes=['gillmother'], height=round(sh + rz + 0.6, 2), radius=2.85, rank='boss')
    return cr
