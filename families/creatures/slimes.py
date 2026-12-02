"""The slimes: a gel dome on a flat contact patch, on a three-bone blob skeleton (body, mid, top) whose weights blend
up the body, so squash, stretch and lean bend the whole gel. Squash and stretch keep the volume (sx * sy * sz ~ 1).
Sizes from new-game's bestiary (H = 2.4): a bog slime 0.5 H, a slimeling 0.3 H, the Bog King 2 H."""
import math
from rig import Creature, ell, cone, hull, lathe, limb, boxp
from motion import *

def blob_bones(h):
    return [('root', (0, 0, 0), (0, 0, 0.2 * h), None),
            ('body', (0, 0, 0), (0, 0, 0.36 * h), 'root'),
            ('mid', (0, 0, 0.36 * h), (0, 0, 0.7 * h), 'body'),
            ('top', (0, 0, 0.7 * h), (0, 0, h), 'mid')]

def blob_weights(h):
    def w(co):
        z = co.z / h
        if z < 0.22: return {'body': 1.0}
        if z < 0.5: t = (z - 0.22) / 0.28; return {'body': 1 - t, 'mid': t}
        if z < 0.82: t = (z - 0.5) / 0.32; return {'mid': 1 - t, 'top': t}
        return {'top': 1.0}
    return w

def dome(m, w, h, n=10, rings=8, d=None):
    """The gel: an ellipse of half-width w/2 clipped flat 50° below its centre, so the patch is 0.64 of its width."""
    R, rz = w / 2, h / 1.766
    zc = rz * 0.766
    D = d if d else R
    pts = []
    for j in range(rings + 1):
        a = math.radians(-50 + 140 * j / rings)
        r, z = R * math.cos(a), zc + rz * math.sin(a)
        if j == rings: pts.append((0, 0, h)); continue
        for i in range(n):
            t = 2 * math.pi * (i + 0.5 * (j % 2)) / n
            pts.append((r * math.cos(t), r * D / R * math.sin(t), z))
    return hull(m, pts)

def radius_at(w, h, z):
    R, rz = w / 2, h / 1.766; zc = rz * 0.766
    s = max(-1.0, min(1.0, (z - zc) / rz))
    return R * math.cos(math.asin(s))

def surf(w, h, az, z, out=0.0):
    """A point on the gel at height z, az degrees round from the front (-Y) toward its left (+X), out beyond it."""
    r = radius_at(w, h, z) + out; t = math.radians(az)
    return (r * math.sin(t), -r * math.cos(t), z)

def face(ramp, w, h, angry=True, z=0.6, k=1.0):
    """Ink eyes (the ramp's darkest step) on the front (-Y) and a slanted brow over each: never merely cute."""
    ps = []
    zz = z * h; r = radius_at(w, h, zz)
    ex = 0.24 * w * 0.5 + 0.05
    for x in (1, -1):
        y = -math.sqrt(max(0.0, r * r - (ex) ** 2)) + 0.03
        e = 0.07 * k * max(1.0, h / 1.2) ** 0.5
        ps.append(ell(f'{ramp}:0', (x * ex, y, zz), (e, e * 0.8, e * 1.35), n=6, rings=2))
        if angry:
            ps.append(hull(f'{ramp}:0', [(x * (ex - e * 1.4), y - 0.02, zz + e * 1.7), (x * (ex + e * 1.6), y + 0.01, zz + e * 2.6),
                                         (x * (ex - e * 1.4), y + 0.08, zz + e * 1.7), (x * (ex + e * 1.6), y + 0.1, zz + e * 2.6),
                                         (x * (ex - e * 1.4), y + 0.02, zz + e * 2.2)]))
    return ps

def mouth(ramp, w, h, z=0.4):
    zz = z * h; r = radius_at(w, h, zz)
    return [hull(f'{ramp}:0', [(x * 0.16 * w * 0.5, -r + dy, zz + dz) for x in (1, -1) for dy in (0.0, 0.06) for dz in (0.0, 0.05)])]

def band(ramp, w, h):
    """The darker band along the base."""
    prof = [(0.0, radius_at(w, h, 0.0) + 0.02), (0.07 * h, radius_at(w, h, 0.07 * h) + 0.025), (0.13 * h, radius_at(w, h, 0.13 * h) + 0.012)]
    return lathe(f'{ramp}:1', prof, 10)

def shine(ramp, w, h):
    """The highlight, up and to the left (+X, the light's side) at the front."""
    zz = 0.78 * h; r = radius_at(w, h, zz)
    a = math.radians(-60)
    return ell(f'{ramp}:4', (r * 0.92 * math.cos(math.radians(-55)) * -1 * -1, r * 0.92 * math.sin(math.radians(-55)), zz), (0.08 * w, 0.05 * w, 0.05 * h), n=6, rings=2)

# ---------------------------------------------------------------- clips
def slime_clips(cr, h, w, caster=True, big=False):
    sq = lambda a, b: {'s': (a, a, b)}
    cr.clip('idle', 1.6, cyc(1.6, 8, lambda p: {'body': sq(1 + 0.03 * S(p), 1 - 0.05 * S(p)), 'top': R(2 * S(p, 0.2))}))
    cr.clip('fidget', 1.0, keys((0, {}), (0.12, {'mid': R(0, 6, 0), 'top': R(0, -8, 0)}), (0.24, {'mid': R(0, -6, 0), 'top': R(0, 9, 0)}),
                                (0.36, {'mid': R(0, 5, 0), 'top': R(0, -7, 0)}), (0.5, {'body': sq(0.94, 1.12)}), (0.62, {'body': sq(1.06, 0.9)}),
                                (0.8, {'body': sq(0.99, 1.02)}), (1.0, {})), loop=False)
    L = h * (0.38 if not big else 0.12)
    hop = [(0.00, {'body': sq(1.22, 0.68), 'top': R(-4)}), (0.08, {'body': sq(0.95, 1.08)}), (0.16, {'body': sq(1.14, 0.8)}),
           (0.24, {'root': T(0, 0, L * 0.25), 'body': sq(0.86, 1.3), 'top': R(6)}), (0.32, {'root': T(0, 0, L), 'body': sq(0.95, 1.08), 'mid': R(4)}),
           (0.40, {'root': T(0, 0, L * 0.55), 'body': sq(0.9, 1.18), 'mid': R(8), 'top': R(6)})]
    cr.clip('run', 0.48, hop, speed=round(2.4 * w, 2))
    Lw = L * 0.4
    cr.clip('walk', 0.64, [(0.00, {'body': sq(1.12, 0.82)}), (0.16, {'body': sq(0.97, 1.05)}), (0.3, {'root': T(0, 0, Lw), 'body': sq(0.92, 1.14), 'mid': R(4)}),
                           (0.44, {'root': T(0, 0, Lw * 0.6), 'body': sq(0.96, 1.06), 'top': R(4)}), (0.56, {'body': sq(1.06, 0.9)})], speed=round(0.9 * w, 2))
    back = {'root': T(0, 0.08 * w, 0), 'body': sq(1.1, 0.86), 'mid': R(-12), 'top': R(-10)}
    cr.clip('attack', 0.51, keys((0, {}), (0.09, back), (0.2, merge(back, {'body': sq(1.02, 0.97)})),
                                 (0.25, {'root': T(0, -0.34 * w, 0), 'body': sq(0.88, 1.18), 'mid': R(20), 'top': R(14)}),
                                 (0.31, {'root': T(0, -0.22 * w, 0), 'body': sq(1.18, 0.8), 'mid': R(6)}),
                                 (0.4, {'root': T(0, -0.05 * w, 0), 'body': sq(0.96, 1.06), 'top': R(-4)}), (0.51, {})), loop=False, beats={'impact': 0.25})
    if caster:
        gather = {'body': sq(1.15, 0.8), 'top': R(-4)}
        cr.clip('cast', 0.26, keys((0, {}), (0.14, merge(gather, {'body': sq(1.03, 0.97)})), (0.26, gather)), loop=False)
        cr.clip('channel', 0.24, keys((0, gather), (0.12, merge(gather, {'body': sq(1.02, 0.96)}))))
        cr.clip('release', 0.4, keys((0, gather), (0.06, {'body': sq(0.86, 1.3), 'top': R(8)}), (0.16, {'body': sq(1.12, 0.62 if big else 0.8), 'mid': R(0, 4, 0)}),
                                     (0.27, {'body': sq(0.97, 1.05), 'mid': R(0, -3, 0)}), (0.4, {})), loop=False, beats={'release': 0.06})
    cr.clip('hurt', 0.39, keys((0, {}), (0.05, {'body': sq(1.12, 0.84), 'mid': R(0, 12, 0), 'top': R(0, -6, 0)}), (0.12, {'mid': R(0, -9, 0), 'top': R(0, 6, 0)}),
                              (0.2, {'mid': R(0, 6, 0), 'top': R(0, -4, 0)}), (0.29, {'mid': R(0, -3, 0)}), (0.39, {})), loop=False)
    flat = {'body': sq(1.85, 0.08)}
    cr.clip('dead', 1.06, keys((0, {}), (0.1, {'body': sq(0.84, 1.32), 'top': R(-6)}), (0.3, {'body': sq(1.35, 0.55)}),
                                (0.5, {'body': sq(1.95, 0.1)}), (0.62, {'body': sq(1.8, 0.13)}), (1.06, flat)), loop=False)
    cr.clip('spawn', 0.55, keys((0, flat), (0.12, {'body': sq(1.4, 0.4)}), (0.26, {'body': sq(0.84, 1.25)}), (0.38, {'body': sq(1.1, 0.88)}),
                                (0.47, {'body': sq(0.97, 1.04)}), (0.55, {})), loop=False)

def split_clip(cr):
    """Brood and King: bulge, tear into lobes and fall apart; the game spawns the small ones where it lies."""
    sq = lambda a, b: {'s': (a, a, b)}
    cr.clip('split', 1.12, keys((0, {}), (0.14, {'body': sq(1.2, 0.9), 'mid': R(0, 6, 0)}), (0.28, {'body': sq(1.32, 0.82), 'mid': R(0, -8, 0), 'top': R(0, 10, 0)}),
                                (0.42, {'body': sq(1.5, 0.66), 'mid': R(0, 10, 0), 'top': R(0, -12, 0)}), (0.6, {'body': sq(1.8, 0.3)}),
                                (0.8, {'body': sq(1.9, 0.12)}), (1.12, {'body': sq(1.85, 0.08)})), loop=False)

# ---------------------------------------------------------------- the slimes
def slime(name, ramp, h, w, extra=(), angry=True, caster=True, foes=(), d=None):
    cr = Creature(name, blob_bones(h))
    wf = blob_weights(h)
    cr.add(wf, [dome(f'{ramp}:2', w, h, d=d), band(ramp, w, h), shine(ramp, w, h)] + face(ramp, w, h, angry) + list(extra))
    slime_clips(cr, h, w, caster)
    cr.meta.update(skeleton='blob', height=round(max(h, max(q[2] for p in extra for q in p[2]) if extra else h), 2), radius=round(w / 2, 2), foes=list(foes))
    return cr

def build():
    out = []
    H, W = 1.2, 1.65
    out.append(slime('slime_bog_a', 'grass', H, W, [ell('grass:4', (0.3, -0.55, 0.75), (0.07, 0.06, 0.07), n=5, rings=2), ell('grass:3', (-0.42, -0.4, 0.42), (0.06, 0.05, 0.06), n=5, rings=2),
                                                     ell('grass:4', (-0.15, -0.3, 1.02), (0.05, 0.05, 0.05), n=5, rings=2)], foes=['bog-slime']))
    out.append(slime('slime_ling_a', 'grass', 0.72, 0.98, [ell('grass:4', (0.2, -0.3, 0.45), (0.05, 0.05, 0.05), n=5, rings=2)], foes=['slimeling', 'shore-slimeling']))
    out[-1].meta['note'] = 'shore-slimeling: the same look; a brood slime and the Bog King split into these'
    ember = [ell('glow', (0, 0.02, 1.14), (0.3, 0.28, 0.1), n=7, rings=2), ell('glow', surf(1.5, 1.2, 50, 0.62, -0.03), (0.08, 0.08, 0.07), n=5, rings=1),
             ell('glow', surf(1.5, 1.2, -60, 0.5, -0.03), (0.07, 0.07, 0.06), n=5, rings=1), ell('glow', surf(1.5, 1.2, 150, 0.7, -0.03), (0.08, 0.08, 0.07), n=5, rings=1)] + mouth('autumn', 1.5, 1.2)
    out.append(slime('slime_ember_a', 'autumn', 1.2, 1.5, ember, foes=['ember-slime']))
    spikes = [cone('blue:4', (0.0, 0.05, 1.12), (0.02, 0.12, 1.75), 0.16, n=5), cone('blue:3', (0.36, 0.1, 1.02), (0.5, 0.18, 1.48), 0.13, n=5),
              cone('blue:3', (-0.34, 0.05, 1.04), (-0.46, 0.12, 1.4), 0.12, n=5), cone('blue:4', (0.12, 0.42, 0.95), (0.16, 0.6, 1.3), 0.1, n=4)]
    out.append(slime('slime_frost_a', 'blue', 1.28, 1.9, spikes, foes=['frost-slime']))
    pearl = [cone('stone:2', (0, 0.12, 1.08), (0, 0.42, 1.62), 0.3, n=8), ell('stone:4', (0, -0.58, 0.62), (0.11, 0.08, 0.11), n=6, rings=2)]
    out.append(slime('slime_pearl_a', 'stone', 1.25, 1.4, pearl, angry=False, foes=['pearl-slime']))
    brood = [ell('dirt:2', (0.85, 0.15, 0.5), (0.5, 0.5, 0.5), n=8, rings=3), ell('dirt:2', (-0.85, 0.3, 0.48), (0.52, 0.5, 0.48), n=8, rings=3),
             ell('dirt:2', (0.1, 0.85, 0.58), (0.55, 0.5, 0.55), n=8, rings=3), ell('dirt:2', (-0.3, 0.05, 1.45), (0.48, 0.45, 0.4), n=8, rings=3),
             ell('grass:2', surf(2.2, 1.55, 35, 0.5, -0.06), (0.2, 0.16, 0.18), n=6, rings=2), ell('grass:2', surf(2.2, 1.55, -45, 0.75, -0.06), (0.18, 0.15, 0.17), n=6, rings=2),
             ell('grass:2', surf(2.2, 1.55, 10, 1.15, -0.06), (0.16, 0.13, 0.15), n=6, rings=2)]
    cr = slime('slime_brood_a', 'dirt', 1.55, 2.2, brood, caster=False, foes=['brood-slime']); split_clip(cr); out.append(cr)
    drips = []
    for a in (25, 70, 120, 160, 210, 300):
        t = math.radians(a); r = radius_at(2.1, 1.55, 0.55)
        drips.append(cone('pine:4', (r * 1.0 * math.cos(t), r * 1.0 * math.sin(t), 0.7), (r * 1.08 * math.cos(t), r * 1.08 * math.sin(t), 0.2), 0.09, n=4))
    blight = [ell('grass:4', surf(2.1, 1.55, 0, 1.36, -0.08), (0.26, 0.16, 0.22), n=6, rings=2), ell('grass:4', surf(2.1, 1.55, 40, 1.2, -0.04), (0.09, 0.07, 0.09), n=5, rings=1),
              ell('grass:4', surf(2.1, 1.55, -100, 0.9, -0.04), (0.1, 0.08, 0.1), n=5, rings=1), ell('grass:4', surf(2.1, 1.55, 160, 1.0, -0.04), (0.12, 0.09, 0.12), n=5, rings=1)] + drips + mouth('pine', 2.1, 1.55)
    out.append(slime('slime_blight_a', 'pine', 1.55, 2.1, blight, foes=['blight-slime']))
    out.append(bog_king())
    # the spumeling (Kelvast's add): a clump of foam lobes, low and wide, heaped on top and curling forward like a breaking wave
    h, w = 1.3, 1.7
    lobes = [ell('shallows:3' if i % 3 else 'shallows:4', (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), z), (rr, rr, rr * 0.85), n=6, rings=2)
             for i, (a, r, z, rr) in enumerate(((0, 0.75, 0.25, 0.3), (60, 0.78, 0.22, 0.28), (120, 0.75, 0.25, 0.3), (180, 0.78, 0.22, 0.28), (240, 0.75, 0.25, 0.3), (300, 0.8, 0.2, 0.28),
                                                (30, 0.5, 0.75, 0.32), (150, 0.5, 0.7, 0.3), (270, 0.45, 0.78, 0.32), (90, 0.3, 1.05, 0.3), (210, 0.25, 1.02, 0.28)))]
    curl = [ell('shallows:4', (0, -0.35, 1.25), (0.42, 0.3, 0.2), n=7, rings=2), ell('shallows:3', (0, -0.6, 1.12), (0.32, 0.22, 0.17), n=6, rings=2),
            ell('shallows:4', (0, -0.78, 0.95), (0.2, 0.16, 0.14), n=6, rings=1)]
    eyes = [ell('glow', (x * 0.2, -0.7, 0.72), (0.06, 0.04, 0.07), n=5, rings=1) for x in (1, -1)]
    cr = Creature('slime_spumeling_a', blob_bones(h))
    cr.add(blob_weights(h), [dome('shallows:2', w * 0.9, h * 0.85)] + lobes + curl + eyes)
    slime_clips(cr, h, w, caster=False)
    cr.meta.update(skeleton='blob', foes=['spumeling'], height=round(h + 0.1, 2), radius=0.85, corpse=False, note='a foam clump; dead collapses into foam')
    out.append(cr)
    return out

def bog_king():
    h, w = 4.6, 5.0
    cr = Creature('slime_bogking_a', blob_bones(h))
    wf = blob_weights(h)
    crown = [lathe('gold:2', [(4.38, 0.75), (4.75, 0.7)], 10, c=(0, 0.05, 0))]
    for i, a in enumerate((90, 210, 330, 30, 150, 270)):
        t = math.radians(a); big = i < 3
        crown.append(cone('gold:3' if big else 'gold:2', (0.7 * math.cos(t), 0.05 + 0.7 * math.sin(t), 4.7), (0.78 * math.cos(t), 0.05 + 0.78 * math.sin(t), 5.25 if big else 5.0), 0.2 if big else 0.14, n=4))
    crown.append(ell('glow', (0, -0.68, 4.58), (0.13, 0.08, 0.13), n=6, rings=2))
    brow = [hull('blue:0', [(x * 0.2, -2.05, 3.12), (x * 0.95, -1.78, 3.42), (x * 0.2, -1.8, 3.12), (x * 0.95, -1.55, 3.42), (x * 0.55, -1.95, 3.42)]) for x in (1, -1)]
    sword = [limb('steel:3', (1.6, -1.55, 1.5), (2.65, -0.35, 2.95), 0.09, 0.06, n=4, sq=0.4), boxp('steel:1', (1.45, -1.75, 1.2), (1.75, -1.5, 1.55)),
             limb('steel:1', (1.25, -1.82, 1.22), (1.95, -1.4, 1.52), 0.05, 0.05, n=4)]
    skull = [ell('steel:4', (-1.85, -1.4, 1.2), (0.32, 0.3, 0.3), n=8, rings=3), ell('steel:1', (-1.95, -1.68, 1.22), (0.07, 0.04, 0.07), n=5, rings=1),
             ell('steel:1', (-1.72, -1.7, 1.22), (0.07, 0.04, 0.07), n=5, rings=1)]
    silt = [ell('blue:1', (0.9, -1.9, 0.35), (0.3, 0.2, 0.18), n=6, rings=1), ell('blue:1', (-0.6, -2.0, 0.3), (0.35, 0.2, 0.16), n=6, rings=1)]
    bubbles = [ell('blue:4', (0.6, -2.0, 1.9), (0.1, 0.08, 0.1), n=5, rings=1), ell('blue:4', (-0.9, -1.85, 2.5), (0.08, 0.06, 0.08), n=5, rings=1)]
    cr.add(wf, [dome('blue:2', w, h), band('blue', w, h), shine('blue', w, h)] + face('blue', w, h, angry=True, z=0.6, k=1.4) + mouth('blue', w, h, 0.4)
           + brow + crown + sword + skull + silt + bubbles)
    slime_clips(cr, h, w, caster=True, big=True)
    split_clip(cr)
    sq = lambda a, b: {'s': (a, a, b)}
    # Royal Slam: rises 4-10 px (0.3-0.8 units) and crashes; Royal Lob is cast/release. Sinking phase: submerge / rise.
    cr.clip('slam', 1.1, keys((0, {}), (0.25, {'body': sq(1.12, 0.84)}), (0.5, {'root': T(0, 0, 0.8), 'body': sq(0.88, 1.2), 'top': R(-6)}),
                              (0.62, {'root': T(0, 0, 0.9), 'body': sq(0.9, 1.16)}), (0.72, {'body': sq(1.35, 0.6)}), (0.82, {'body': sq(0.94, 1.08), 'mid': R(0, 3, 0)}),
                              (0.94, {'body': sq(1.04, 0.96), 'mid': R(0, -2, 0)}), (1.1, {})), loop=False, beats={'impact': 0.72})
    down = {'root': T(0, 0, -h * 0.85), 'body': sq(1.25, 0.7)}
    cr.clip('submerge', 1.0, keys((0, {}), (0.2, {'body': sq(1.12, 0.86)}), (0.6, {'root': T(0, 0, -h * 0.5), 'body': sq(1.2, 0.75)}), (1.0, down)), loop=False)
    cr.clip('submerged', 0.8, keys((0, down), (0.4, merge(down, {'root': T(0, 0, 0.08)}))))
    cr.clip('rise', 0.9, keys((0, down), (0.45, {'root': T(0, 0, -h * 0.2), 'body': sq(0.9, 1.15)}), (0.65, {'body': sq(1.1, 0.88)}), (0.9, {})), loop=False)
    cr.meta.update(skeleton='blob', height=5.25, radius=2.5, foes=['king-slime'], rank='boss')
    return cr
