# The harbour capstan (request capstan_a): quay furniture for hauling a ship in to the wall, or a boat up a slip.
# Executed by families/props/build.py into its own namespace (it uses that file's parts and materials), kept apart
# so other work on build.py doesn't collide with it.
#
# A waisted timber barrel standing on an iron-bound octagonal step, the iron pawl ring at its foot, a broad
# drumhead on top with four square sockets for the bars. Three bars are shipped and stick out level, so it spans
# 1.6 across; the fourth lies out of its socket, leant against the barrel. Three turns of rope round the waist,
# the hauling part running off to the quay edge along -Y (glTF +Z) and lying on the ground.
CP_BASE = 0.20                                                     # top of the step the barrel turns on
CP_HEAD = (0.80, 1.00)                                             # the drumhead's foot and top
CP_BAR_Z = 0.90                                                    # the bars' centre line, through the sockets
CP_BAR_R = 0.80                                                    # how far out a shipped bar reaches (1.6 across)
CP_SOCKETS = (20, 110, 200, 290)                                   # the sockets' bearings, degrees from +X
CP_EMPTY = 290                                                     # the socket whose bar is out

def cp_barrel_r(z):
    """The barrel's radius at height z: full at the foot and under the head, waisted where the rope turns."""
    prof = [(CP_BASE, 0.31), (0.36, 0.27), (0.62, 0.25), (CP_HEAD[0], 0.29)]
    for (z0, r0), (z1, r1) in zip(prof, prof[1:]):
        if z0 <= z <= z1: return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return prof[-1][1]

def capstan():
    ps = []
    # the step: an octagon of timber on a granite pad, an iron hoop round its top edge, bolt heads
    ps += [lathe(DRESSED, [(0.0, 0.56), (0.06, 0.55)], 8, rot=22.5, grain=0),
           lathe(TIMBER, [(0.06, 0.50), (CP_BASE, 0.49)], 8, rot=22.5, grain=0),
           ] + ring(IRON, [(0.12, 0.515), (CP_BASE - 0.01, 0.505)], 0.04, 8, rot=22.5, grain=0)
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        ps.append((IRON, (0.42 * math.cos(a) - 0.035, 0.42 * math.sin(a) - 0.035, CP_BASE), (0.42 * math.cos(a) + 0.035, 0.42 * math.sin(a) + 0.035, CP_BASE + 0.03), None))
    # the pawl ring at the barrel's foot, and two iron pawls that drop into it, pinned to the step
    ps.append(lathe(IRON, [(CP_BASE, 0.36), (CP_BASE + 0.07, 0.355)], 12, grain=0))
    for a in (60, 240):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        ps.append(stick(IRON, (c * 0.47, s * 0.47, CP_BASE + 0.03), (c * 0.37 - s * 0.10, s * 0.37 + c * 0.10, CP_BASE + 0.07), 0.06, 0.05))
    # the barrel, twelve-sided and waisted, with eight whelps (raised ribs) the rope rides on
    ps.append(lathe(TIMBER, [(z, cp_barrel_r(z) - 0.03) for z in (CP_BASE + 0.07, 0.36, 0.62, CP_HEAD[0])], 12, grain=3))
    for k in range(8):
        a = math.radians(45 * k + 22.5); c, s = math.cos(a), math.sin(a)
        pts = []
        for z in (CP_BASE + 0.07, 0.36, 0.62, CP_HEAD[0]):
            r = cp_barrel_r(z)
            for w in (-0.035, 0.035):
                for rr in (r - 0.06, r):
                    pts.append((c * rr - s * w, s * rr + c * w, z))
        ps.append(hull(STAVE, pts, 3))
    # the drumhead: a broad disc with an iron band top and bottom, a turned cap, the sockets dark on its side
    ps += [lathe(TIMBER, [(CP_HEAD[0], 0.36), (CP_HEAD[0] + 0.03, 0.40), (CP_HEAD[1] - 0.03, 0.40), (CP_HEAD[1], 0.37)], 12, grain=0),
           lathe(IRON, [(CP_HEAD[0] + 0.02, 0.415), (CP_HEAD[0] + 0.06, 0.415)], 12, grain=0),
           lathe(IRON, [(CP_HEAD[1] - 0.06, 0.415), (CP_HEAD[1] - 0.02, 0.415)], 12, grain=0),
           lathe(STAVE, [(CP_HEAD[1], 0.24), (CP_HEAD[1] + 0.04, 0.22), (CP_HEAD[1] + 0.07, 0.12)], 8, grain=0),
           lathe(IRON, [(CP_HEAD[1] + 0.06, 0.07), (CP_HEAD[1] + 0.10, 0.05)], 6, grain=0)]   # the spindle's head
    for b in CP_SOCKETS:
        a = math.radians(b); c, s = math.cos(a), math.sin(a)
        ps.append(hull('ink', [(c * r - s * w, s * r + c * w, CP_BAR_Z + h) for r in (0.33, 0.405) for w in (-0.06, 0.06) for h in (-0.06, 0.06)], 0))
        if b == CP_EMPTY: continue
        # a shipped bar: square at the socket, tapering to a rounded grip at its outer end
        ps.append(hull(TIMBER, [(c * r - s * w, s * r + c * w, CP_BAR_Z + h) for r, hw in ((0.30, 0.045), (CP_BAR_R - 0.08, 0.035)) for w in (-hw, hw) for h in (-hw, hw)], 1 if abs(c) > abs(s) else 2))
        ps.append(hull(STAVE, [(c * r - s * w, s * r + c * w, CP_BAR_Z + h) for r in (CP_BAR_R - 0.12, CP_BAR_R) for w in (-0.042, 0.042) for h in (-0.042, 0.042)], 0))   # the worn grip
    # the fourth bar, out of its socket and leant against the barrel under the empty one
    a = math.radians(CP_EMPTY); c, s = math.cos(a), math.sin(a)
    foot, top = (c * 0.98 + s * 0.12, s * 0.98 - c * 0.12, 0.0), (c * 0.38 + s * 0.05, s * 0.38 - c * 0.05, 0.72)
    ps.append(stick(TIMBER, foot, top, 0.08, 0.08))
    # three turns of rope round the waist, and the hauling part running off along -Y to the edge, then lying slack
    for k, z in enumerate((0.40, 0.48, 0.56)):
        ps += ring(BURLAP, [(z, cp_barrel_r(z) + 0.055), (z + 0.07, cp_barrel_r(z + 0.07) + 0.055)], 0.09, 12, rot=k * 7, grain=0)
    r0 = cp_barrel_r(0.44) + 0.02
    ps += [stick(BURLAP, (r0, -0.02, 0.44), (0.42, -0.42, 0.24), 0.08),
           stick(BURLAP, (0.42, -0.42, 0.24), (0.38, -0.66, 0.04), 0.08),
           stick(BURLAP, (0.38, -0.66, 0.04), (0.20, -0.80, 0.04), 0.08)]
    # the standing part's end, coiled down on the step behind
    ps += ring(BURLAP, [(CP_BASE, 0.16), (CP_BASE + 0.06, 0.16)], 0.07, 10, c=(-0.30, 0.25, 0.0), grain=0)
    return ps

def capstan_build(B):
    B('capstan_a', capstan())

def capstan_meta(M):
    M['capstan_a'] = dict(slot='prop_ground', origin='bottom centre (the spindle\'s axis)', prop='capstan', state='bars shipped', states=['capstan_a'],
        attach=['quay', 'yard'], cluster=['quay'], place=['quay', 'harbour', 'slipway_head', 'dock'], walkable=False, top=CP_HEAD[1],
        decor=[{'name': 'rope', 'at': g(0.20, -0.80, 0.04), 'facing': [0, 0, 1]}],
        note='A harbour capstan, 1.6 across its bars and 1.1 tall: a waisted timber barrel with whelps on an iron-bound octagonal step, an iron pawl ring at its foot, '
             'a broad drumhead with four square sockets. Three bars are shipped level (at 0.90); the fourth lies out, leant against the barrel under its empty socket. '
             'Three turns of rope round the waist, the hauling part running off along +Z (glTF) to the `rope` point. Stand it 1.5-2.5 back from a quay edge with that side to the water, '
             'or at the head of a slipway (slipway_*) to haul boats up the ways.')
