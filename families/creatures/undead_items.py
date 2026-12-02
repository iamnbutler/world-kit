"""The undead's held items, each in its socket's frame (docs/figures.md: the grip at the origin, the item along +Y in
glTF, its flat facing +Z; a shield's face out along +Z, its top +Y). In Blender: along +Z, the flat facing -Y.
Sized for the figure that holds it (the Marrowlord's femur for a body 2.1 times the hero's)."""
import math
from rig import ell, limb, cone, hull, lathe, boxp

def blade(L, w, steel, edge, grip, guard, rust=None):
    ps = [limb(grip, (0, 0, -0.16), (0, 0, 0.14), 0.035, 0.035, n=5), ell(guard, (0, 0, -0.2), (0.05, 0.04, 0.05), n=5, rings=1),
          boxp(guard, (-w * 1.4, -0.035, 0.12), (w * 1.4, 0.035, 0.18)),
          hull(steel, [(x, y, z) for x in (-w, w) for y in (-0.018, 0.018) for z in (0.18, L * 0.85)] + [(0, 0, L)]),
          hull(edge, [(x, y, z) for x in (-w * 0.3, w * 0.3) for y in (-0.02, 0.02) for z in (0.2, L * 0.82)] + [(0, -0.01, L * 0.97)])]
    if rust:
        for z, x in ((0.4, 0.4), (0.62, -0.5), (0.8, 0.2)):
            ps.append(ell(rust, (x * w, 0, z * L), (w * 0.35, 0.03, 0.06), n=5, rings=1))
    return ps

def build():
    out = {}
    out['undead_item_rustblade_a'] = ('socket_main', blade(1.05, 0.06, 'steel:2', 'steel:3', 'dirt:1', 'dirt:2', rust='dirt:2'), 'sword', {'release': [0, 1.05, 0]})
    out['undead_item_greatsword_a'] = ('socket_main', blade(1.75, 0.085, 'steel:1', 'steel:3', 'dirt:0', 'steel:1'), 'sword', {'release': [0, 1.75, 0]})
    femur = [limb('steel:3', (0, 0, -0.25), (0, 0, 2.3), 0.09, 0.11, n=6), ell('steel:3', (0.07, 0, 2.45), (0.22, 0.18, 0.2), n=6, rings=2),
             ell('steel:2', (-0.1, 0, 2.38), (0.18, 0.16, 0.18), n=6, rings=2), ell('steel:2', (0, 0, -0.32), (0.16, 0.15, 0.14), n=6, rings=2),
             limb('dirt:0', (0, 0, -0.15), (0, 0, 0.35), 0.12, 0.12, n=6)]                     # the grip, bound in rag
    out['undead_item_femur_a'] = ('socket_main', femur, 'hammer', {'release': [0, 2.45, 0]})
    staff = [limb('dirt:1', (0, 0, -0.75), (0, 0, 1.25), 0.035, 0.03, n=5), ell('steel:3', (0, 0, 1.42), (0.13, 0.14, 0.15), n=7, rings=3),
             ell('steel:2', (0, -0.04, 1.32), (0.09, 0.08, 0.05), n=5, rings=1),
             ell('grass:4', (0.05, -0.12, 1.44), (0.03, 0.02, 0.03), n=4, rings=1), ell('grass:4', (-0.05, -0.12, 1.44), (0.03, 0.02, 0.03), n=4, rings=1),
             limb('dirt:0', (0, 0, 1.15), (0.1, 0.05, 0.95), 0.015, 0.015, n=4), limb('dirt:0', (0, 0, 1.15), (-0.08, -0.06, 0.92), 0.015, 0.015, n=4)]   # fetish strings
    out['undead_item_skullstaff_a'] = ('socket_main', staff, 'staff', {'release': [0, 1.42, 0.12]})
    lamp = [limb('dirt:1', (0, 0, -0.7), (0, 0, 1.3), 0.035, 0.03, n=5), limb('dirt:1', (0, 0, 1.28), (0, -0.25, 1.36), 0.025, 0.025, n=4),
            lathe('steel:1', [(1.04, 0.09), (1.08, 0.11)], 6, c=(0, -0.25, 0)), lathe('glow', [(1.08, 0.08), (1.24, 0.08)], 6, c=(0, -0.25, 0)),
            lathe('steel:1', [(1.24, 0.11), (1.28, 0.09), (1.33, 0.03)], 6, c=(0, -0.25, 0))]
    out['undead_item_lamp_a'] = ('socket_main', lamp, 'staff', {'release': [0, 1.16, 0.25]})
    disc = [lathe('dirt:2', [(-0.035, 0.44), (0.035, 0.44)], 12, c=(0, 0, 0)), lathe('steel:1', [(-0.045, 0.46), (0.045, 0.46), (0.045, 0.41), (-0.045, 0.41)], 12),
            ell('steel:2', (0, 0, 0.05), (0.1, 0.1, 0.06), n=6, rings=2)]
    # the disc is turned about Z (its face up); turn it to face out along -Y (Blender), its top +Z
    shield = [('hull', p[1], [(x, -z, y) for x, y, z in p[2]]) for p in disc]
    shield += [boxp('dirt:1', (-0.42, 0.0, x - 0.015), (0.42, 0.01, x + 0.015)) for x in (-0.15, 0.15)]
    out['undead_item_roundshield_a'] = ('socket_shield', shield, 'round', {})
    return out
