"""Family: houses. Walls, openings, corners, storeys, roofs,
chimneys, shop fronts, and the house styles.

  blender -b -P families/houses/build.py     (or: make build FAMILY=houses)

Every piece below is written out by hand: each box is a timber, a course, a ledge or a pane
placed on purpose, with its reason in a comment.
"""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shared'))
from kitlib import *
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'props'))
from parts import hull, add_hulls      # turned and hulled solids (the corner turret), as landmarks uses them
MATS['grass.202'] = 'ground/verge_grass'  # turf over the bank fronts, matched to the lawn (as props reads it)
MATS['grass.201'] = 'ground/tuft_grass'   # its tufts

def piece_h(name, parts):
    """a piece from shared parts plus ('hull', mat, points, grain) parts"""
    ob = piece(name, [p for p in parts if p[0] != 'hull'])
    hs = [p for p in parts if p[0] == 'hull']
    if hs: add_hulls(ob, hs)
    return ob

HG, HU = STOREY_GROUND, STOREY_UPPER    # 3.30 and 2.80 (kit 1.0; 3.90 and 3.20 before)
PT = HG - 0.20                           # posts stop under the top plate
CH75 = round(wall_top(1) + roof_apex(7.5) + 0.75, 3)   # gable chimney cap tops: 0.75 above the ridge
CH84 = round(wall_top(2) + roof_apex(8.4) + 0.75, 3)
PITCH = ROOF_PITCH
# Roof drawings are 8 units wide; strips read windows at offsets 0, 2.5 and 5 (7.5 of the 8), so gable ends and
# hips read the rest. Otherwise an end shows the same window as the plain strip and a cluster repeats along the roof.
END_U = 7.5
TPR = math.tan(math.radians(PITCH))     # rise per unit run of every main roof
PITCH_LOW = 32                          # the low-pitch deep-span set, roof_gable32_* (request roof_gable32_s100_strip)

# ================================================================ wedge footprints (request house_wedge_a)
# A house at the point of a fork or on a bend stands on a trapezoid, not a rectangle. The kit's wedge is the one that
# closes on the 2.5 bay grid with 60° and 120° corners: two parallel walls (the eaves), a narrow one 7.5 (1.25 + 2 bays
# + 1.25) and a wide one 12.5, and two legs 5.0 long (1.25 + a bay + 1.25) each turned 30° off square, so the house is
# 2.5 * sqrt(3) = 4.33 deep. Its roof is the s43 strip (two of them, a 5.0 ridge) and a skewed hip at each leg.
SPAN_WEDGE = 2.5 * math.sqrt(3)
SKEW = 30.0

def mitre_mirror(ob, theta, chamfer=None):
    """Make a corner of interior angle theta from one arm. ob holds arm A only: its outer face on y = 0 (building in
    -Y), running along -X from the corner and carried on past it. Cut it at the corner's bisector (and, if chamfer is
    given, square off the outer tip that far out along the bisector), then add its mirror image across the bisector as
    arm B. Both halves are cut on the same plane, so the open sections meet face to face and close each other."""
    from mathutils import Matrix
    t = math.radians(theta)
    u = Vector((-1 - math.cos(t), -math.sin(t), 0)).normalized()     # the bisector, pointing into the building
    n = Vector((-u.y, u.x, 0))
    if n.dot(Vector((-1, 0, 0))) > 0: n = -n                           # arm A's side is the negative one
    me = ob.data
    names = [m.name for m in me.materials]
    bm = bmesh.new(); bm.from_mesh(me)
    if chamfer:   # square off the sharp outer tip: cut, then close each cut body with a face of its own material
        r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-6,
                                   plane_co=-u * chamfer, plane_no=-u, clear_outer=True)
        cut = [e for e in r['geom_cut'] if isinstance(e, bmesh.types.BMEdge) and e.is_valid]
        made = bmesh.ops.holes_fill(bm, edges=cut, sides=0)['faces']
        for f in made:
            nb = [g for e in f.edges for g in e.link_faces if g is not f]
            if nb: f.material_index = nb[0].material_index
        bmesh.ops.recalc_face_normals(bm, faces=made)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-6, plane_co=(0, 0, 0), plane_no=n, clear_outer=True)
    d = bmesh.ops.duplicate(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:])['geom']
    M = Matrix.Identity(4)
    for i in range(3):
        for j in range(3): M[i][j] -= 2 * n[i] * n[j]
    bmesh.ops.transform(bm, matrix=M, verts=[e for e in d if isinstance(e, bmesh.types.BMVert)])
    bmesh.ops.reverse_faces(bm, faces=[e for e in d if isinstance(e, bmesh.types.BMFace)])
    bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts if abs(v.co.dot(n)) < 1e-5], dist=1e-5)
    bm.normal_update()
    planar_uvs(bm, [m.name for m in me.materials])   # world-scale planar UVs over both arms, as every piece has them
    bm.to_mesh(me); bm.free()
    return ob

def wedge_pieces(hip_cap, roof_params, roof):
    pieces = []
    # ---- Angled outside corners: wall_corner_out_a's layers (plinth, rubble and plaster, sole and top plates, mid
    # rail, a brace rising to the corner, a half-post at each arm's free end) on two 1.25 arms that meet at 60° or 120°
    # instead of 90°. Every course is mitred on the bisector, so the plinth and the plates turn the corner unbroken. The
    # heavy post is a parallelogram standing 0.22 proud of both faces, as the square post does; at 60° its outer tip
    # (and the plinth's) is cut square across the bisector, 0.34 out, so the point doesn't read as a spike.
    # Origin and frame as wall_corner_out_a: the footprint's outer corner, arm A along -X (outer face +Y, building -Y);
    # arm B leaves at the corner's angle, its outer face turned (sin a, -cos a). The angle is the footprint's inside one.
    def corner_ang(theta, C, H, upper):
        t = math.radians(theta); st, ct = math.sin(t), math.cos(t)
        rz = (0.80, 1.00) if upper else (1.30, 1.50)
        sp = (0.0, 0.20) if upper else (0.45, 0.65)
        tp = (H - 0.20, H)
        E = 1.5                                            # carried past the corner; the mitre cuts it back
        off = (-0.32, 0.22)                                # the post, measured out from each face
        post = [(((b + a * ct) / st), a) for a, b in ((off[0], off[0]), (off[0], off[1]), (off[1], off[1]), (off[1], off[0]))]
        xr = min((off[0] + y * ct) / st for y in (T0, T1))   # where the post's inner face crosses arm A's timber
        A = []
        if not upper:
            A += [('stone.001', (-C, -0.30, 0.00), (E, 0.20, 0.42), None),    # plinth, mitred round the corner
                  ('stone.001', (-C, -0.30, 0.42), (E, 0.26, 0.48), None),
                  ('stone', (-C, -0.30, 0.45), (E, 0.0, 1.30), None)]
        pz = 1.30 if not upper else 0.0
        A += [('bone', (-C, -0.30, pz), (E, 0.0, H - 0.04), None),
              ('wood', (-C, T0, sp[0]), (E, T1 + (0.06 if upper else 0), sp[1]), 'x'),
              ('wood', (-C, -0.31, tp[0]), (E, 0.20, tp[1]), 'x'),
              ('wood', (-C, T0, sp[1]), (-C + 0.10, T1, tp[0]), 'z'),      # half-post at the free end
              ('wood', (-C + 0.10, T0, rz[0]), (E, T1, rz[1]), 'x'),         # mid rail, runs into the post
              ('beam', 'wood', (-C + 0.19, rz[1]), (xr - 0.10, tp[0]), 0.13, (T0, 0.12)),
              ('pxy', 'wood', post, sp[0] if upper else 0.48, H - 0.01)]
        tip = 0.26 / math.sin(t / 2)
        return A, (0.34 if tip > 0.45 else None)
    for theta in (60, 120):
        for nm, H, up in ((f'wall_corner_out_{theta}_a', HG, False), (f'wall_corner_out_{theta}_u_a', HU, True)):
            parts, ch = corner_ang(theta, 1.25, H, up)
            pieces.append(mitre_mirror(piece(nm, parts), theta, ch))

    # ---- Skewed hip end: a hip end (as roof_gable40_*_hip) over an end wall turned SKEW off square, so the wedge's
    # legs are roofed. Three planes at PITCH from the front, back and end walls; their meeting lines are the two hips,
    # from the ridge end to the eave corners. Frame as the hip end: origin where the ridge line crosses the end wall's
    # outer face, wall-top height, the building in -X. The end wall leans in toward the front (+Y): the front corner is
    # 120°, the back one 60°. The ridge stops D2 / cos(skew) in from the origin (2.50 on the s43 wedge), so the strips
    # stay on the 2.5 grid. _b is the mirror (the end leaning in toward the back).
    def hip_skew(span, skew, finish='tile'):
        th, D2, OV, LIFT, TS, z = roof_params(span, finish)
        f = math.radians(skew); cf, sf = math.cos(f), math.sin(f)
        ye = D2 + OV
        xR = -D2 / cf                                       # ridge end
        xF = (OV - ye * sf) / cf                            # front eave corner (front and end eave lines meet)
        xB = (OV + ye * sf) / cf                            # back eave corner
        P = lambda x, y, h: (x, y, z(h))
        R = P(xR, 0, D2)
        front = [R, P(xF, ye, -OV), P(xR, ye, -OV)]
        back = [R, P(xR, -ye, -OV), P(xB, -ye, -OV)]
        end = [R, P(xB, -ye, -OV), P(xF, ye, -OV)]
        xo = lambda y: -y * sf / cf                         # the end wall's outer line
        xi = lambda y: (-0.30 - y * sf) / cf                # and its inner face
        FZ = LIFT + 0.12
        return [('slab', 'roof', front, th), ('slab', 'roof', back, th), ('slab', 'roof', end, th),
                hip_cap(R, P(xF, ye, -OV), finish), hip_cap(R, P(xB, -ye, -OV), finish),
                ('pxy', 'wood', [(xi(-D2), -D2), (xo(-D2), -D2), (xo(D2), D2), (xi(D2), D2)], 0.0, FZ),                 # frieze over the end wall
                ('pxy', 'wood', [(xR, D2 - 0.30), (xi(D2 - 0.30), D2 - 0.30), (xi(D2), D2), (xR, D2)], 0.0, FZ),         # and over the side walls
                ('pxy', 'wood', [(xR, -D2), (xi(-D2), -D2), (xi(-D2 + 0.30), -D2 + 0.30), (xR, -D2 + 0.30)], 0.0, FZ)]
    def flip_y(parts):
        out = []
        for p in parts:
            if p[0] == 'slab': out.append(('slab', p[1], [(x, -y, zz) for x, y, zz in p[2]][::-1]) + tuple(p[3:]))
            elif p[0] == 'pxy': out.append(('pxy', p[1], [(x, -y) for x, y in p[2]][::-1]) + tuple(p[3:]))
            else: raise ValueError(p[0])
        return out
    hs = hip_skew(SPAN_WEDGE, SKEW)
    pieces.append(piece('roof_gable40_s43_hip_skew30_a', hs, u_off=END_U))
    pieces.append(piece('roof_gable40_s43_hip_skew30_b', flip_y(hs), u_off=END_U))
    # The wedge's strip: the gable roof generator at the 4.33 span (apex 2.22 above the wall top), with a _b offset.
    ws, _, _ = roof(SPAN_WEDGE, 1.25)
    pieces.append(piece('roof_gable40_s43_strip', ws))
    pieces.append(piece('roof_gable40_s43_strip_b', ws, u_off=2.5))
    return pieces

def build():
    pieces = []
    # Plinth: rubble base course, 0.12 proud of the wall, with a cap course that oversails
    # by another 0.06 so the top edge catches light as a 1-2 px rim.
    # Plinth: dressed base course standing 0.20 proud, with a cap that oversails the timber
    # (0.26 vs 0.14) so the wall visibly sits on it and its top edge catches a lit rim.
    pieces.append(piece('plinth_rubble_a', [
        ('stone.001', (-W, -0.30, 0.00), (W, 0.20, 0.42), None),   # body, dressed blocks
        ('stone.001', (-W, -0.30, 0.42), (W, 0.26, 0.48), None),   # cap course (lit lip)
    ]))
    # Infill: rubble below the sill line, plaster above. The seam at z=1.3 hides behind the
    # window hole's sill rail. Starts on the plinth (0.45) and runs to the storey top (HG).
    infill_parts = [
        ('stone', (-W, -0.30, 0.45), (W, 0.0, 1.30), None),
        ('bone',  (-W, -0.30, 1.30), (W, 0.0, HG - 0.04), None),   # stops inside the top plate (no shared top face)
    ]
    # The window opening is cut from the infill with its edges buried inside the hole's
    # timbers (jambs x 0.50-0.62, sill rail z 1.30-1.50, lintel z 2.70-2.85), so no cut
    # face is ever seen and nothing z-fights.
    pieces.append(piece('infill_rubble_plaster__hole_window', infill_parts,
                        cutters=[((-0.56, -0.5, 1.40), (0.56, 0.5, 2.78))]))
    pieces.append(piece('infill_rubble_plaster__solid', infill_parts))
    # Frame: timber stands 0.14 proud of the infill, so every member shows a lit top and a
    # side face at 34 px/unit (about 4-5 px of depth). Half-posts at both ends: neighbouring
    # bays complete each post to 0.20; a corner post closes a wall end. The top plate is a
    # heavier beam (0.20 proud) that the next storey or the eave sits on.
    pieces.append(piece('wall_frame_post_a', [
        ('wood', (-W, T0, 0.45), (W, T1, 0.65), 'x'),          # sole plate
        ('wood', (-W, -0.31, PT), (W, 0.20, HG), 'x'),         # top plate, heavier; back 1 cm past the wall
        ('wood', (-W, T0, 0.65), (-1.15, T1, PT), 'z'),        # left half-post
        ('wood', (1.15, T0, 0.65), (W, T1, PT), 'z'),          # right half-post
    ]))
    # Hole (window, 1.00 x 1.20, sill at 1.50): the timbers that line the opening, full wall
    # depth so they form a 0.42-deep reveal. The lintel is a heavier member (0.18 proud) whose
    # end faces show against the posts and whose underside shades the window.
    pieces.append(piece('hole_window', [
        ('wood', (-1.15, T0, 1.30), (1.15, T1, 1.50), 'x'),    # sill rail
        ('wood', (-1.15, T0, 2.70), (1.15, 0.18, 2.86), 'x'),  # lintel rail, heavier
        ('wood', (-0.62, T0, 1.50), (-0.50, T1, 2.70), 'z'),   # left jamb
        ('wood', (0.50, T0, 1.50), (0.62, T1, 2.70), 'z'),     # right jamb
    ]))
    # Window insert: casement set deep, 0.31-0.38 behind the timber face, so the reveal reads
    # as a hole; a cross of glazing bars; dark glass; a sill board projecting 0.12 past the
    # timber to throw a shadow line. Origin: bottom centre of the hole (0, 0, 1.50).
    pieces.append(piece('window_grid_a', [
        ('blue.002', (-0.50, -0.24, 1.50), (0.50, -0.22, 2.70), None),  # glass: blue, its lower part darker (CRITIQUE §5)
        ('steel.001', (-0.40, -0.2195, 2.50), (-0.34, -0.2185, 2.56), None), ('steel.001', (-0.34, -0.2195, 2.44), (-0.28, -0.2185, 2.50), None),   # a two-texel diagonal glint
        ('wood', (-0.50, -0.24, 1.50), (-0.44, -0.17, 2.70), 'z'),     # casement left
        ('wood', (0.44, -0.24, 1.50), (0.50, -0.17, 2.70), 'z'),       # casement right
        ('wood', (-0.44, -0.24, 2.64), (0.44, -0.17, 2.70), 'x'),      # casement head
        ('wood', (-0.44, -0.24, 1.50), (0.44, -0.17, 1.56), 'x'),      # casement foot
        ('wood', (-0.03, -0.24, 1.56), (0.03, -0.17, 2.64), 'z'),      # mullion
        ('wood', (-0.44, -0.24, 2.07), (0.44, -0.18, 2.13), 'x'),      # transom (set back 1 cm: no z-fight)
        ('wood', (-0.64, -0.17, 1.44), (0.64, 0.26, 1.52), 'x'),       # sill board, 0.12 past the timber
    ], origin=(0, 0, 1.50)))
    # By day a third of the unlit windows show a curtain or a closed inner shutter behind the glass (CRITIQUE §5):
    # the same casement with fabric panels drawn to either side, or boards across the whole pane.
    base_win = pieces[-1]
    win_parts = lambda extra: [
        ('blue.002', (-0.50, -0.24, 1.50), (0.50, -0.22, 2.70), None),
        ('wood', (-0.50, -0.24, 1.50), (-0.44, -0.17, 2.70), 'z'), ('wood', (0.44, -0.24, 1.50), (0.50, -0.17, 2.70), 'z'),
        ('wood', (-0.44, -0.24, 2.64), (0.44, -0.17, 2.70), 'x'), ('wood', (-0.44, -0.24, 1.50), (0.44, -0.17, 1.56), 'x'),
        ('wood', (-0.03, -0.24, 1.56), (0.03, -0.17, 2.64), 'z'), ('wood', (-0.44, -0.24, 2.07), (0.44, -0.18, 2.13), 'x'),
        ('wood', (-0.64, -0.17, 1.44), (0.64, 0.26, 1.52), 'x')] + extra
    pieces.append(piece('window_grid_curtain_a', win_parts([
        ('cloth.001', (-0.44, -0.2195, 1.62), (-0.16, -0.2185, 2.64), None), ('cloth.001', (0.20, -0.2195, 1.70), (0.44, -0.2185, 2.64), None),
        ('cloth.001', (-0.44, -0.2195, 2.52), (0.44, -0.2185, 2.64), None)]), origin=(0, 0, 1.50)))     # two panels and a pelmet
    pieces.append(piece('window_grid_shutter_in_a', win_parts([
        ('wood.003', (-0.44, -0.2195, 1.56), (-0.01, -0.2185, 2.64), 'z'), ('wood.003', (0.01, -0.2195, 1.56), (0.44, -0.2185, 2.64), 'z')]), origin=(0, 0, 1.50)))
    # Shutters, open: two painted plank leaves folded back against the wall either side of
    # the opening, standing on the infill panels (front at 0.19, 5 cm proud of the timber),
    # each with two battens. Fits hole_window; same origin as the window insert.
    open_leaf = lambda x0, x1: [
        ('blue', (x0, 0.14, 1.53), (x1, 0.19, 2.68), 'z'),
        ('blue', (x0 + 0.03, 0.19, 1.68), (x1 - 0.03, 0.22, 1.78), 'x'),
        ('blue', (x0 + 0.03, 0.19, 2.42), (x1 - 0.03, 0.22, 2.52), 'x')]
    pieces.append(piece('shutters_open_plank_a', open_leaf(0.64, 1.13) + open_leaf(-1.13, -0.64), origin=(0, 0, 1.50)))
    # Shutters, closed: the two leaves shut inside the reveal, 0.21 behind the timber face,
    # battens outward. The plank drawing puts a board gap on x=0, which reads as the meeting line.
    pieces.append(piece('shutters_closed_plank_b', [
        ('red', (-0.50, -0.12, 1.52), (0.50, -0.07, 2.70), 'z'),
        ('red', (-0.46, -0.07, 1.66), (0.46, -0.04, 1.76), 'x'),
        ('red', (-0.46, -0.07, 2.44), (0.46, -0.04, 2.54), 'x'),
    ], origin=(0, 0, 1.50)))

    # ---- Solid bay (no opening): a mid rail at the sill line so bands line up with window
    # bays, and two braces rising from the rail ends to meet under the top plate. The braces
    # are the bay's "detail at the edges": they read as carpentry, not noise.
    pieces.append(piece('wall_frame_brace_a', [
        ('wood', (-1.15, T0, 1.30), (1.15, T1, 1.50), 'x'),                      # mid rail
        ('beam', 'wood', (-1.08, 1.50), (-0.10, PT), 0.13, (T0, 0.12)),          # left brace
        ('beam', 'wood', (1.08, 1.50), (0.10, PT), 0.13, (T0, 0.12)),            # right brace
    ]))
    # ---- Doorway, three slices of 1.25 (like the top row of a 9-slice): left + right make one
    # 2.5 bay with a 1.45 door; each middle slice widens it by 1.25 (2 middles = a 5.0 shop or
    # barn door). Each slice replaces frame + infill + plinth in its span and carries its share
    # of the heavy lintel (0.20 proud) and the stone step. Origin: bottom centre of the slice's
    # outer face. The door opening is z 0.15-2.75: 0.35 clear above a 2.4 hero.
    S = 0.625
    def door_slice(side):
        m = -1 if side == 'l' else 1           # mirror: left slice built, right is its mirror
        X = lambda x0, x1: (min(m * -x0, m * -x1), max(m * -x0, m * -x1)) if side == 'r' else (x0, x1)
        def b(mat, x0, y0, z0, x1, y1, z1, g=None):
            a0, a1 = X(x0, x1); return (mat, (a0, y0, z0), (a1, y1, z1), g)
        parts = [
            b('wood', -S, -0.31, PT, S, 0.20, HG, 'x'),          # top plate (continues the bays')
            b('wood', -0.25, T0, 2.75, S, 0.20, 2.97, 'x'),      # lintel share, heavy
            b('bone', -S, -0.30, 2.97, S, 0.0, HG - 0.04),        # plaster over the lintel
            b('stone.001', -0.25, -0.30, 0.00, S, 0.30, 0.15),   # door step, oversails the plinth
        ]
        if side in ('l', 'r'):
            parts += [
                b('wood', -S, T0, 0.65, -0.525, T1, PT, 'z'),        # half-post at the bay edge
                b('wood', -S, T0, 0.45, -0.25, T1, 0.65, 'x'),       # sole plate stub
                b('wood', -0.525, T0, 1.30, -0.25, T1, 1.50, 'x'),   # mid rail stub (bands line up)
                b('wood', -0.25, T0, 0.15, -0.09, 0.18, 2.75, 'z'),  # door post, heavy, on the step
                b('stone', -S, -0.30, 0.45, -0.25, 0.0, 1.30),       # rubble beside the door
                b('bone', -S, -0.30, 1.30, -0.25, 0.0, 2.97),        # plaster beside the door
                b('stone.001', -S, -0.30, 0.00, -0.25, 0.20, 0.42),  # plinth body stub
                b('stone.001', -S, -0.30, 0.42, -0.25, 0.26, 0.48),  # plinth cap stub
            ]
        else:   # middle slice: lintel and step run the full width
            parts[1] = b('wood', -S, T0, 2.75, S, 0.20, 2.97, 'x')
            parts[3] = b('stone.001', -S, -0.30, 0.00, S, 0.30, 0.15)
        return parts
    # Left/right are as seen from OUTSIDE. Outside is +Y here, so the viewer's left is +X:
    # the slice built with its post at -X is the right-hand slice.
    pieces.append(piece('door_slice_r', door_slice('l')))
    pieces.append(piece('door_slice_m', door_slice('m')))
    pieces.append(piece('door_slice_l', door_slice('r')))
    # Door leaves per slice (inserts): planks set 0.30 behind the timber face in the reveal,
    # two battens, and an iron ring on the leaf edge that meets the centre of a 2-slice door.
    def leaf(side):
        x0, x1 = {'l': (-0.09, S), 'm': (-S, S), 'r': (-S, 0.09)}[side]
        # battens run through to the slice edges that join another leaf; they stop 4 cm short
        # only at a door post (the outer end of the end slices)
        b0 = x0 + (0.04 if side == 'l' else 0.0); b1 = x1 - (0.04 if side == 'r' else 0.0)
        p = [('wood.001', (x0, -0.20, 0.15), (x1, -0.14, 2.75), 'z'),
             ('wood.001', (b0, -0.14, 0.55), (b1, -0.10, 0.67), 'x'),
             ('wood.001', (b0, -0.14, 2.20), (b1, -0.10, 2.32), 'x')]
        if side in ('l', 'r'):
            hx = 0.52 if side == 'l' else -0.52
            p.append(('steel', (hx - 0.03, -0.14, 1.30), (hx + 0.03, -0.08, 1.38), None))   # ring pull
        return p
    for sd, name in (('l', 'r'), ('m', 'm'), ('r', 'l')): pieces.append(piece('door_plank_' + name, leaf(sd)))
    # ---- Wall ends: a post that sits BEYOND the run's last bay (never over it), on its own
    # plinth block. Left/right as seen from outside (outside = +Y, so viewer's left = +X).
    end = lambda x0, x1: [('wood', (x0, -0.32, 0.48), (x1, 0.17, HG + 0.06), 'z'),
                          ('stone.001', (x0 - 0.02, -0.34, 0.00), (x1 + 0.02, 0.28, 0.48), None)]
    pieces.append(piece('wall_end_l', end(0.0, 0.26)))
    pieces.append(piece('wall_end_r', end(-0.26, 0.0)))
    # ---- Outside corner: its own L-shaped segment. Origin at the footprint's outer corner
    # (ground); outer faces are x=0 (facing +X) and y=0 (facing +Y); the building is in the -X/-Y
    # quadrant. Arm A runs along y=0 from x=0 to x=-1.25, arm B along x=0 from y=0 to y=-1.25.
    # Each arm is a half bay: plinth, rubble + plaster infill, sole and top plates, mid rail, a
    # brace rising to the corner, and the standard half-post at its free end (it pairs with the
    # next bay's half-post). Arm B stops at arm A's inner face, so no two members overlap and no
    # two faces are coplanar. A heavy corner post (0.54 square) stands 0.22 proud of both faces.
    def corner(C, H, upper):
        """L corner: arms of length C along both faces, storey height H. Lower storey: plinth,
        rubble below the 1.30 rail, plaster above, sole plate at 0.45. Upper storey: plaster
        only, heavy sole plate at 0-0.20, rail at 0.80. Arm B stops at arm A's inner face."""
        rz = (0.80, 1.00) if upper else (1.30, 1.50)          # mid rail
        sp = (0.0, 0.20) if upper else (0.45, 0.65)           # sole plate
        tp = (H - 0.20, H)                                     # top plate
        A, B = [], []
        if not upper:
            A += [('stone.001', (-C, -0.30, 0.00), (0.20, 0.20, 0.42), None),    # plinth wraps the corner
                  ('stone.001', (-C, -0.30, 0.42), (0.26, 0.26, 0.48), None),
                  ('stone', (-C, -0.30, 0.45), (0.0, 0.0, 1.30), None)]
            B += [('stone.001', (-0.30, -C, 0.00), (0.20, -0.30, 0.42), None),
                  ('stone.001', (-0.30, -C, 0.42), (0.26, -0.30, 0.48), None),
                  ('stone', (-0.30, -C, 0.45), (0.0, -0.30, 1.30), None)]
        pz = 1.30 if not upper else 0.0
        A += [('bone', (-C, -0.30, pz), (0.0, 0.0, H - 0.04), None),
              ('wood', (-C, T0, sp[0]), (-0.32, T1 + (0.06 if upper else 0), sp[1]), 'x'),
              ('wood', (-C, -0.31, tp[0]), (0.20, 0.20, tp[1]), 'x'),
              ('wood', (-C, T0, sp[1]), (-C + 0.10, T1, tp[0]), 'z'),      # half-post at the free end
              ('wood', (-C + 0.10, T0, rz[0]), (-0.32, T1, rz[1]), 'x'),
              ('beam', 'wood', (-C + 0.19, rz[1]), (-0.42, tp[0]), 0.13, (T0, 0.12))]
        B += [('bone', (-0.30, -C, pz), (0.0, -0.30, H - 0.04), None),
              ('wood', (T0, -C, sp[0]), (T1 + (0.06 if upper else 0), -0.32, sp[1]), 'y'),
              ('wood', (-0.31, -C, tp[0]), (0.20, -0.31, tp[1]), 'y'),
              ('wood', (T0, -C, sp[1]), (T1, -C + 0.10, tp[0]), 'z'),
              ('wood', (T0, -C + 0.10, rz[0]), (T1, -0.32, rz[1]), 'y'),
              ('beam_y', 'wood', (-C + 0.19, rz[1]), (-0.42, tp[0]), 0.13, (T0, 0.12))]
        post = [('wood', (-0.32, -0.32, sp[0] if upper else 0.48), (0.22, 0.22, H - 0.01), 'z')]
        return A + B + post
    A, B, post = corner(1.25, HG, False), [], []
    pieces.append(piece('wall_corner_out_a', A + B + post))

    # ================================================================ roof (gable, PITCH = 40°)
    # The generator builds roof shapes; the kit supplies the surface and the edge pieces. These
    # are cut for one case, a gable over a 7.5-deep house (span 7.5, pitch 40°), in 2.5 strips
    # along the ridge, so the demo house can wear them. Frame: origin at the ridge line, on the
    # wall-top plane (z=0 is the top of the top plates, world HG), outside of the front slope
    # = +Y. The roof sits LIFT above the plates so its underside clears the plates' 0.20
    # projection at the eave; rafter tails fill the eave.
    def roof(span, inward, pitch=PITCH, finish='tile', eave_course=True):
        """Gable roof pieces for one span: a 2.5 strip, a gable end covering `inward` of the end
        wall plus the verge, and a strip with no front eave (for under a cross gable).
        pitch: degrees; every height below follows it. finish: 'tile' (thin slab, raised eave
        course, ridge cap, rafter tails, barge boards) or 'thatch' (thick slab with a rounded
        nose at the eave and verge, a heavy ridge roll, no tails or boards). Pieces that carry a
        slope (strip, gable end, cut strip) need a variant per pitch; see CONVENTIONS.md."""
        tp = math.tan(math.radians(pitch))
        th = 0.16 if finish == 'tile' else 0.40          # slab thickness, normal to the slope
        D2, OV, LIFT = span / 2, 0.45, 0.24             # half span, eave overhang past the wall face, lift
        TS = th / math.cos(math.radians(pitch))         # slab thickness measured vertically
        under = lambda y: LIFT + (D2 - y) * tp          # underside height of the front slope at y (y >= 0)
        ye = D2 + OV                                    # eave line
        top = under(0) + TS
        def slab(y_end, front_side, x0, x1, caps):
            """One slope's slab from the ridge to y_end (front side: +y)."""
            if finish == 'thatch' and y_end == ye:
                poly = [(ye - 0.05, under(ye)), (0, under(0)), (0, top), (ye - 0.20, under(ye - 0.20) + TS), (ye + 0.10, under(ye) + TS * 0.55)]
            else:
                poly = [(y_end, under(y_end)), (0, under(0)), (0, top), (y_end, under(y_end) + TS)]
            if not front_side: poly = [(-y, z) for y, z in poly][::-1]
            return ('ext', 'roof', poly, x0, x1, None, caps)
        def eave_courses(x0, x1, caps, front=True):
            if finish != 'tile' or not eave_course: return []
            out = [('ext', 'roof', [(-ye, under(ye) + TS), (-ye - 0.02, under(ye) + TS + 0.04), (-ye + 0.30, under(ye - 0.30) + TS + 0.04), (-ye + 0.30, under(ye - 0.30) + TS)], x0, x1, None, caps)]
            if front: out.append(('ext', 'roof', [(ye, under(ye) + TS), (ye - 0.30, under(ye - 0.30) + TS), (ye - 0.30, under(ye - 0.30) + TS + 0.04), (ye + 0.02, under(ye) + TS + 0.04)], x0, x1, None, caps))
            return out
        def ridge(x0, x1, caps):
            if finish == 'thatch':   # a heavy rounded roll of straw along the ridge
                return [('ext', 'roof', [(0, top + 0.20), (0.30, top + 0.02), (0.30, top - 0.22), (-0.30, top - 0.22), (-0.30, top + 0.02)], x0, x1, 0, caps)]
            return [('ext', 'roof', [(0, top + 0.12), (0.17, top - 0.05), (0, top - 0.20), (-0.17, top - 0.05)], x0, x1, 0, caps)]
        def tails(x0, n, sides):
            if finish != 'tile': return []
            out = []
            for i in range(n):
                cx = x0 + 0.25 + i * 0.5
                for sgn in sides:
                    y0, y1 = D2 - 0.30, ye - 0.06
                    poly = [(y0, under(y0)), (y1, under(y1)), (y1, under(y1) - 0.12), (y0, under(y0) - 0.12)]
                    if sgn < 0: poly = [(-y, z) for y, z in poly][::-1]
                    out.append(('ext', 'wood', poly, cx - 0.045, cx + 0.045, 3))
            return out
        open_ = (False, False)
        def slope_strip(x0, x1, front=True):
            yf = ye if front else D2 - 0.35     # cut: starts 0.35 behind the wall line, hidden behind the cross gable's 0.30 face
            return ([slab(yf, True, x0, x1, open_), slab(ye, False, x0, x1, open_)] + eave_courses(x0, x1, open_, front)
                    + ridge(x0, x1, open_) + tails(x0, 5, (1, -1) if front else (-1,)))
        # Gable end: the plaster triangle over the end wall, its timber (king post, collar, two
        # struts), and the verge: the roof carried 0.30 past the gable; tile roofs get a barge board
        # along each rake whose top edge stands above the tiles as a lit rim. Origin: the end
        # wall's outer face plane (x=0) at the ridge line; the building is in -X.
        GV = 0.30 if finish == 'tile' else 0.40
        tri = [(-D2, 0.0), (D2, 0.0), (D2, under(D2)), (0, under(0)), (-D2, under(D2))]
        CZ = round(under(0) * 0.48, 2)                 # collar height
        CL = round(D2 - (CZ + 0.20 - LIFT) / tp - 0.40, 2)   # collar half-length: 0.40 inside the rake
        vcap = (False, True)
        gable = [
            ('ext', 'bone', tri, -0.30, 0.0, 0),
            ('wood', (0.0, -0.10, 0.0), (0.14, 0.10, under(0) - 0.05), 'z'),
        ] + ([   # collar and two struts; a narrow gable (s25: the collar would be 0.3 long) has the king post alone
            ('wood', (0.0, -CL, CZ), (0.14, CL, CZ + 0.20), 'y'),
            ('beam_y', 'wood', (-0.20, 0.30), (-(CL - 0.10), CZ), 0.13, (0.0, 0.12)),
            ('beam_y', 'wood', (0.20, 0.30), (CL - 0.10, CZ), 0.13, (0.0, 0.12)),
        ] if CL >= 0.5 else []) + [
            slab(ye, True, -inward, GV, vcap), slab(ye, False, -inward, GV, vcap),
        ] + eave_courses(-inward, GV, vcap) + ridge(-inward, GV + (0.06 if finish == 'tile' else 0.0), vcap)
        if finish == 'tile':
            gable += [
                ('ext', 'wood', [(ye + 0.02, under(ye) - 0.06), (0, under(0) - 0.06), (0, top + 0.06), (ye + 0.02, under(ye) + TS + 0.06)], GV, GV + 0.06, 3),
                ('ext', 'wood', [(-ye - 0.02, under(ye) - 0.06), (-ye - 0.02, under(ye) + TS + 0.06), (0, top + 0.06), (0, under(0) - 0.06)], GV, GV + 0.06, 3)]
        gable += tails(-inward, int(round(inward / 0.5)), (1, -1))
        return slope_strip(-1.25, 1.25), gable, slope_strip(-1.25, 1.25, front=False)
    strip, gable, strip_cut = roof(7.5, 1.25)
    pieces.append(piece('roof_gable40_s75_strip', strip))
    # strip variants read a different 2.5 window of the 8-unit roof drawing, so a run of
    # strips doesn't repeat its patches every 2.5
    pieces.append(piece('roof_gable40_s75_strip_b', strip, u_off=2.5))
    pieces.append(piece('roof_gable40_s75_strip_c', strip, u_off=5.0))
    pieces.append(piece('roof_gable40_s75_end', gable, u_off=END_U))
    # Turned front (cross gable): a 5.0-span gable roof turned 90 degrees and run back into the
    # main slope; the slopes meet in valleys by themselves. Under it, the main roof uses a strip
    # with no front eave, so the main eave does not cut through the cross gable's face.
    pieces.append(piece('roof_gable40_s75_strip_noeave', strip_cut))
    xs, xg, _ = roof(5.0, 1.25, eave_course=False)   # cross gable: no raised eave course (it ran into the main slope as a stub)
    pieces.append(piece('roof_gable40_s50_strip', xs))
    # offset variants (as s75): without them every 2.5 strip of a 5.0 roof shows the same window of the
    # drawing, and any cluster in it repeats down the roof like a stamp
    pieces.append(piece('roof_gable40_s50_strip_b', xs, u_off=2.5)); pieces.append(piece('roof_gable40_s50_strip_c', xs, u_off=5.0))
    pieces.append(piece('roof_gable40_s50_end', xg, u_off=END_U))
    # Narrow span (2.5): shop rows, booths, gatehouse rooms, a street-front range a third of a 7.5
    # house's roof (request roof_gable40_s25_strip). A main roof, so it keeps the raised eave course.
    ns, ng, ncut = roof(2.5, 1.25)
    pieces.append(piece('roof_gable40_s25_strip', ns))
    pieces.append(piece('roof_gable40_s25_strip_b', ns, u_off=2.5)); pieces.append(piece('roof_gable40_s25_strip_c', ns, u_off=5.0))
    pieces.append(piece('roof_gable40_s25_end', ng, u_off=END_U))
    pieces.append(piece('roof_gable40_s25_strip_noeave', ncut))

    # ---- Pent (single-pitch) main roof, high side on the street wall (request roof_pent40_s25_strip, and _s50).
    # Under the 32° camera a 40° slope facing away is never seen, so from the street the house is a full facade
    # topped by a roof line; from the back it shows one full slope down to a low eave, the lean-to look.
    # Frame as the gable strips: origin on the span's centre line on the wall-top plane, front (street, high) wall's
    # outer face at y = +span/2, back wall's at -span/2. The strip carries the raised front: a timbered plaster band
    # standing on the front wall's top plate up to the slab, a fascia board along the high edge (its top 0.06 over
    # the tiles, the lit roof line), and at the back the 0.45 eave with its raised course and rafter tails. The ends
    # (_end_l / _end_r, as seen from the street) carry the plaster cheek over each end wall, a corner post, the
    # 0.30 verge and a barge board along the rake; like a gable end they cover the strip's last 1.25 inward.
    def pent(span):
        tp, th = TPR, 0.16
        D2, OV, LIFT = span / 2, 0.45, ROOF_LIFT
        TS = th / math.cos(math.radians(PITCH))
        U = lambda y: LIFT + (y + D2) * tp          # slab underside at y: LIFT over the back wall, rising to the front
        yb, yf = -(D2 + OV), D2 + 0.24              # back eave line; front edge 0.10 past the band's timber face
        HT = U(D2)                                  # the band's height at its face, up to the slab
        RZ = (HT - 0.22, HT - 0.02)                 # head rail under the roof line (its back runs into the slab, unseen)
        rails = [round(HT * f, 2) for f in ((0.40,) if span < 4 else (0.33, 0.66))]   # mid rails, as a wall bay's sill rail
        open2 = (False, False)
        def slab(x0, x1, caps):
            return ('ext', 'roof', [(yf, U(yf)), (yb, U(yb)), (yb, U(yb) + TS), (yf, U(yf) + TS)], x0, x1, None, caps)
        def fascia(x0, x1, caps):
            return ('ext', 'wood', [(yf - 0.02, U(yf) - 0.06), (yf + 0.06, U(yf) - 0.06), (yf + 0.06, U(yf) + TS + 0.06), (yf - 0.02, U(yf) + TS + 0.06)], x0, x1, 3, caps)
        def eave_course(x0, x1, caps):
            return ('ext', 'roof', [(yb, U(yb) + TS), (yb - 0.02, U(yb) + TS + 0.04), (yb + 0.30, U(yb + 0.30) + TS + 0.04), (yb + 0.30, U(yb + 0.30) + TS)], x0, x1, None, caps)
        def tails(x0, n):
            y0, y1 = -(D2 - 0.30), yb + 0.06
            return [('ext', 'wood', [(y0, U(y0)), (y1, U(y1)), (y1, U(y1) - 0.12), (y0, U(y0) - 0.12)], cx - 0.045, cx + 0.045, 3)
                    for cx in (x0 + 0.25 + i * 0.5 for i in range(n))]
        def band(x0, x1):
            """The raised front between x0 and x1: plaster from the top plate to the slab, a head rail, mid rails."""
            return ([('ext', 'bone', [(D2 - 0.30, 0.0), (D2, 0.0), (D2, U(D2)), (D2 - 0.30, U(D2 - 0.30))], x0, x1, 0, open2),
                     ('wood', (x0, D2 + T0, RZ[0]), (x1, D2 + T1, RZ[1]), 'x')]
                    + [('wood', (x0, D2 + T0, z), (x1, D2 + T1, z + 0.18), 'x') for z in rails])
        # strip: half-posts at both edges pair with the next strip's, braces rising from the top mid rail to the head rail
        rt = rails[-1] + 0.18
        strip = [slab(-1.25, 1.25, open2), fascia(-1.25, 1.25, open2), eave_course(-1.25, 1.25, open2)] + tails(-1.25, 5) + band(-1.25, 1.25) + [
            ('wood', (-1.25, D2 + T0, 0.0), (-1.15, D2 + T1, RZ[0]), 'z'), ('wood', (1.15, D2 + T0, 0.0), (1.25, D2 + T1, RZ[0]), 'z'),
            ('beam', 'wood', (-1.08, rt), (-0.10, RZ[0]), 0.13, (D2 + T0, D2 + 0.12)),
            ('beam', 'wood', (1.08, rt), (0.10, RZ[0]), 0.13, (D2 + T0, D2 + 0.12))]
        # end (left as seen from the street: the building in -X, origin on the end wall's outer face plane)
        GV, vcap = 0.30, (False, True)
        end = [
            ('ext', 'bone', [(-D2, 0.0), (D2, 0.0), (D2, U(D2)), (-D2, U(-D2))], -0.30, 0.0, 0),        # the cheek over the end wall
            ('wood', (-0.30, D2 - 0.30, 0.0), (0.14, D2 + 0.14, RZ[1]), 'z'),                            # corner post
            slab(-1.25, GV, vcap), fascia(-1.25, GV + 0.06, vcap), eave_course(-1.25, GV, vcap),
            ('ext', 'wood', [(yf, U(yf) - 0.06), (yb - 0.02, U(yb) - 0.06), (yb - 0.02, U(yb) + TS + 0.06), (yf, U(yf) + TS + 0.06)], GV, GV + 0.06, 3),   # barge board
            ('ext', 'wood', [(yf, U(yf) - 0.04), (yb, U(yb) - 0.04), (yb, U(yb) + 0.01), (yf, U(yf) + 0.01)], -0.02, GV, 3),     # verge soffit (the front camera sees the slab's underside there)
            ('wood', (-1.25, D2 + T0, 0.0), (-1.15, D2 + T1, RZ[0]), 'z'),                               # half-post pairing with the strip's
        ] + tails(-1.25, 2) + band(-1.25, -0.30)
        for yc in ([0.0] if span < 4 else [-1.25, 0.0, 1.25]):                                         # studs on the cheek
            end.append(('wood', (0.0, yc - 0.08, 0.0), (0.14, yc + 0.08, U(yc - 0.08) - 0.02), 'z'))
        end.append(('wood', (0.0, -D2 + 0.02, 0.0), (0.14, D2 - 0.30, 0.14), 'y'))                     # sill along the cheek's foot
        return strip, end
    def mirror_x(parts):
        out = []
        for p in parts:
            if p[0] == 'ext':
                q = list(p); q[3], q[4] = -p[4], -p[3]
                if len(p) > 6: q[6] = (p[6][1], p[6][0])
                out.append(tuple(q))
            elif p[0] == 'beam':
                out.append(('beam', p[1], (-p[2][0], p[2][1]), (-p[3][0], p[3][1]), p[4], p[5]))
            else:
                m, lo, hi, gr = p
                out.append((m, (-hi[0], lo[1], lo[2]), (-lo[0], hi[1], hi[2]), gr))
        return out
    for span, tag in ((2.5, 's25'), (5.0, 's50')):
        ps, pe = pent(span)
        pieces.append(piece(f'roof_pent40_{tag}_strip', ps))
        pieces.append(piece(f'roof_pent40_{tag}_end_l', pe, u_off=END_U))
        pieces.append(piece(f'roof_pent40_{tag}_end_r', mirror_x(pe), u_off=END_U))

    # ================================================================ hip ends, L corners, inside wall corner
    # Hip end: replaces a gable end. The two side slopes stop on hip lines and a third slope
    # rises from the end wall, so the ridge stops D2 (half the span) in from the end wall. Same
    # frame as a gable end (origin: end wall outer face plane at the ridge line, wall-top height;
    # the building in -X), but it covers D2 inward, so the strips stop D2 from the end wall.
    # All planes at PITCH, slab and lift as the strips; a cap along each hip, a frieze board
    # closing the lift over the walls.
    def roof_params(span, finish, pitch=PITCH):
        th = 0.16 if finish == 'tile' else 0.40
        D2, OV, LIFT = span / 2, 0.45, 0.24
        TS = th / math.cos(math.radians(pitch))
        tp = math.tan(math.radians(pitch))
        ztop = lambda h: LIFT + h * tp + TS     # top surface at h units inside the wall line
        return th, D2, OV, LIFT, TS, ztop
    def hip_cap(a, b, finish):
        """A cap over a hip from a = (x, y, z) to b, on the top surface."""
        w, up, t = (0.13, 0.07, 0.12) if finish == 'tile' else (0.24, 0.16, 0.30)
        dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy); px, py = -dy / L * w, dx / L * w
        return ('slab', 'roof', [(a[0] + px, a[1] + py, a[2] + up), (b[0] + px, b[1] + py, b[2] + up), (b[0] - px, b[1] - py, b[2] + up), (a[0] - px, a[1] - py, a[2] + up)], t)
    def hip_end(span, finish='tile', pitch=PITCH):
        th, D2, OV, LIFT, TS, z = roof_params(span, finish, pitch)
        ye = D2 + OV
        P = lambda x, y, h: (x, y, z(h))
        front = [P(-D2, 0, D2), P(OV, ye, -OV), P(-D2, ye, -OV)]
        back = [P(-D2, 0, D2), P(-D2, -ye, -OV), P(OV, -ye, -OV)]
        end = [P(-D2, 0, D2), P(OV, -ye, -OV), P(OV, ye, -OV)]
        parts = [('slab', 'roof', front, th), ('slab', 'roof', back, th), ('slab', 'roof', end, th),
                 hip_cap(P(-D2, 0, D2), P(OV, ye, -OV), finish), hip_cap(P(-D2, 0, D2), P(OV, -ye, -OV), finish),
                 ('wood', (-0.30, -D2, 0.0), (0.0, D2, LIFT + 0.12), 'y'),                 # frieze over the end wall
                 ('wood', (-D2, D2 - 0.30, 0.0), (0.0, D2, LIFT + 0.12), 'x'),             # and over the side walls under the hip
                 ('wood', (-D2, -D2, 0.0), (0.0, -D2 + 0.30, LIFT + 0.12), 'x')]
        return parts
    # L corner, equal spans: the main range comes in from -X (ridge along X at y=0), the wing
    # leaves toward +Y (ridge along Y at x=0); the outer corner (+X, -Y side) is a hip, the inner
    # corner a valley. Origin: the centre of the square where the ranges cross, wall-top height.
    # It reaches E = 1.25 past the square along both ranges, so the strips on either side stay on
    # the 2.5 grid (house footprints are multiples of 2.5). sx = -1 mirrors it (main from +X).
    def roof_corner(span, sx=1, finish='tile', pitch=PITCH):
        th, D2, OV, LIFT, TS, z = roof_params(span, finish, pitch)
        E, o = 1.25, D2 + OV
        P = lambda x, y, h: (sx * x, y, z(h))
        back = [P(-D2 - E, 0, D2), P(0, 0, D2), P(o, -o, -OV), P(-D2 - E, -o, -OV)]
        east = [P(0, 0, D2), P(0, D2 + E, D2), P(o, D2 + E, -OV), P(o, -o, -OV)]
        front = [P(-D2 - E, 0, D2), P(-D2 - E, o, -OV), P(-o, o, -OV), P(0, 0, D2)]
        wing = [P(0, 0, D2), P(-o, o, -OV), P(-o, D2 + E, -OV), P(0, D2 + E, D2)]
        top = z(D2)
        rx = sorted((sx * (-D2 - E), 0.0)); xs = sorted((sx * (-D2 - E), sx * D2))
        cap = [(0, top + 0.12), (0.17, top - 0.05), (0, top - 0.20), (-0.17, top - 0.05)] if finish == 'tile' else \
              [(0, top + 0.20), (0.30, top + 0.02), (0.30, top - 0.22), (-0.30, top - 0.22), (-0.30, top + 0.02)]
        parts = [('slab', 'roof', back, th), ('slab', 'roof', east, th), ('slab', 'roof', front, th), ('slab', 'roof', wing, th),
                 hip_cap(P(0, 0, D2), P(o, -o, -OV), finish),
                 ('ext', 'roof', cap, rx[0], rx[1], 0, (False, False)),                         # main ridge
                 ('pxz', 'roof', cap, 0.0, D2 + E, 0),                                          # wing ridge
                 ('wood', (xs[0], -D2, 0.0), (xs[1], -D2 + 0.30, LIFT + 0.12), 'x'),                 # frieze over the back wall
                 ('wood', (min(sx * D2, sx * (D2 - 0.30)), -D2, 0.0), (max(sx * D2, sx * (D2 - 0.30)), D2 + E, LIFT + 0.12), 'y')]   # and the outer wing wall
        return parts
    for fin, fam in (('tile', 'gable40'), ('thatch', 'thatch40')):
        for span, tag in ((5.0, 's50'), (7.5, 's75'), (8.4, 's84'), (10.0, 's100')):
            pieces.append(piece(f'roof_{fam}_{tag}_hip', hip_end(span, fin), u_off=END_U))
        for span, tag in ((5.0, 's50'), (7.5, 's75'), (10.0, 's100')):
            pieces.append(piece(f'roof_{fam}_{tag}_corner_l', roof_corner(span, 1, fin)))
            pieces.append(piece(f'roof_{fam}_{tag}_corner_r', roof_corner(span, -1, fin)))
    # Party firewall: where two terraced houses share a wall, a masonry fin follows the roof
    # profile 0.35 above the tiles, with a coping, so the roofs read as two (a roof step) and a
    # stack can stand on it. Origin: the party wall's plane (x=0) at the ridge line, wall-top height.
    def firewall(span, finish='tile', pitch=PITCH):
        th, D2, OV, LIFT, TS, z = roof_params(span, finish, pitch)
        ye = D2 + OV + 0.05
        zr, ze = z(D2), z(-OV - 0.05)
        out = []
        for sg in (1, -1):
            q = [(0, zr - 0.45), (0, zr + 0.35), (sg * ye, ze + 0.30), (sg * ye, ze - 0.25)]
            if sg < 0: q = q[::-1]
            out.append(('ext', 'stone.001', q, -0.18, 0.18, 1))
            c = [(0, zr + 0.35), (0, zr + 0.45), (sg * (ye + 0.04), ze + 0.40), (sg * (ye + 0.04), ze + 0.30)]
            if sg < 0: c = c[::-1]
            out.append(('ext', 'stone.001', c, -0.24, 0.24, 1))      # coping
        return out
    for fin, fam in (('tile', 'gable40'), ('thatch', 'thatch40')):
        for span, tag in ((5.0, 's50'), (7.5, 's75'), (10.0, 's100')):
            pieces.append(piece(f'roof_{fam}_{tag}_firewall', firewall(span, fin)))
    pieces.append(piece('roof_gable40_s25_hip', hip_end(2.5), u_off=END_U))
    pieces.append(piece('roof_gable40_s25_firewall', firewall(2.5)))
    # Wide span (a barn, a hall): 10.0, tile and thatch
    for fin, fam in (('tile', 'gable40'), ('thatch', 'thatch40')):
        ws, wg, _ = roof(10.0, 1.25, finish=fin)
        pieces.append(piece(f'roof_{fam}_s100_strip', ws))
        pieces.append(piece(f'roof_{fam}_s100_strip_b', ws, u_off=2.5)); pieces.append(piece(f'roof_{fam}_s100_strip_c', ws, u_off=5.0))
        pieces.append(piece(f'roof_{fam}_s100_end', wg, u_off=END_U))
    # Inside wall corner (the re-entrant corner of an L footprint): two arms of 1.25 along the
    # two walls that meet, outer faces +Y (arm A, along +X) and +X (arm B, along +Y), so the
    # outside is the +X +Y quadrant; a post stands in the angle. Same layers as the outside corner.
    def corner_in(C, H):
        rz, sp, tpz = (1.30, 1.50), (0.45, 0.65), (H - 0.20, H)
        A = [('stone.001', (-0.30, -0.30, 0.00), (C, 0.20, 0.42), None), ('stone.001', (-0.30, -0.30, 0.42), (C, 0.26, 0.48), None),
             ('stone', (-0.30, -0.30, 0.45), (C, 0.0, 1.30), None), ('bone', (-0.30, -0.30, 1.30), (C, 0.0, H - 0.04), None),
             ('wood', (0.14, T0, sp[0]), (C, T1, sp[1]), 'x'), ('wood', (-0.31, -0.31, tpz[0]), (C, 0.20, tpz[1]), 'x'),
             ('wood', (C - 0.10, T0, sp[1]), (C, T1, tpz[0]), 'z'), ('wood', (0.14, T0, rz[0]), (C - 0.10, T1, rz[1]), 'x')]
        B = [('stone.001', (-0.30, 0.20, 0.00), (0.20, C, 0.42), None), ('stone.001', (-0.30, 0.26, 0.42), (0.26, C, 0.48), None),
             ('stone', (-0.30, 0.0, 0.45), (0.0, C, 1.30), None), ('bone', (-0.30, 0.0, 1.30), (0.0, C, H - 0.04), None),
             ('wood', (T0, 0.14, sp[0]), (T1, C, sp[1]), 'y'), ('wood', (-0.31, 0.20, tpz[0]), (0.20, C, tpz[1]), 'y'),
             ('wood', (T0, C - 0.10, sp[1]), (T1, C, tpz[0]), 'z'), ('wood', (T0, 0.14, rz[0]), (T1, C - 0.10, rz[1]), 'y')]
        post = [('wood', (-0.06, -0.06, 0.48), (0.20, 0.20, H - 0.01), 'z')]
        return A + B + post
    pieces.append(piece('wall_corner_in_a', corner_in(1.25, HG)))

    # ================================================================ upper storey + jetty
    # Upper storey: HU = 2.80 tall (ground HG = 3.30). Same 2.5 bays, same timber depth, plaster only.
    # Origin: bottom centre of the upper wall's outer face, on top of the jetty joists. The
    # window hole is the same 1.00 x 1.20 (sill at 1.00 here), so window_grid_a and both
    # shutters fit unchanged (their origin is the hole's bottom centre).
    pieces.append(piece('wall_frame_post_u', [
        ('wood', (-W, T0, 0.00), (W, 0.20, 0.20), 'x'),          # heavy sole plate on the joists
        ('wood', (-W, -0.31, HU - 0.20), (W, 0.20, HU), 'x'),    # top plate
        ('wood', (-W, T0, 0.20), (-1.15, T1, HU - 0.20), 'z'),
        ('wood', (1.15, T0, 0.20), (W, T1, HU - 0.20), 'z'),
    ]))
    up_infill = [('bone', (-W, -0.30, 0.0), (W, 0.0, HU - 0.04), None)]
    pieces.append(piece('infill_plaster_u__solid', up_infill))
    pieces.append(piece('infill_plaster_u__hole_window', up_infill, cutters=[((-0.56, -0.5, 0.90), (0.56, 0.5, 2.28))]))
    pieces.append(piece('hole_window_u', [
        ('wood', (-1.15, T0, 0.80), (1.15, T1, 1.00), 'x'),      # sill rail
        ('wood', (-1.15, T0, 2.20), (1.15, 0.18, 2.36), 'x'),    # lintel rail, heavy
        ('wood', (-0.62, T0, 1.00), (-0.50, T1, 2.20), 'z'),
        ('wood', (0.50, T0, 1.00), (0.62, T1, 2.20), 'z'),
    ]))
    # Solid upper bay: rail at the sill line, and braces that are NOT mirror images (one rises
    # to the left post, one down-brace) so a run of solid bays doesn't read as a stamp.
    pieces.append(piece('wall_frame_brace_u', [
        ('wood', (-1.15, T0, 0.80), (1.15, T1, 1.00), 'x'),
        ('beam', 'wood', (-1.06, 1.00), (-0.20, HU - 0.20), 0.13, (T0, 0.12)),
        ('beam', 'wood', (0.20, 1.00), (1.06, HU - 0.20), 0.13, (T0, 0.12)),
    ]))
    # Jetty, one bay: the floor joists of the upper storey run out past the lower wall and
    # carry the upper wall 0.45 further out. Joist ends (0.16 x 0.20) every 0.5 stand 0.17 past
    # the upper face plane, below the upper sole plate: a row of beam ends with shadow between.
    # A floor block fills behind them. Origin: the LOWER wall's origin raised to its top (HG);
    # the upper bay sits at (0, +0.45 out, +0.20 up) from here.
    J = 0.45
    jet = [('wood', (-W, -0.30, 0.0), (W, J - 0.28, 0.20), 'x')]   # floor zone, behind the joist ends
    for i in range(5):
        cx = -1.0 + i * 0.5
        jet.append(('wood', (cx - 0.08, J - 0.28, 0.0), (cx + 0.08, J + 0.17, 0.20), 'y'))
    pieces.append(piece('jetty_joists_a', jet))
    # Jetty corner: joist ends along both faces of the corner zone (1.25 lower arm, 1.70 upper
    # arm) and a heavy dragon-beam end at the corner itself. Origin: lower footprint corner at HG.
    jc = [('wood', (-1.25, -0.30, 0.0), (J - 0.28, J - 0.28, 0.20), 'x'),          # floor zone, arm A + corner
          ('wood', (J - 0.28, -1.25, 0.0), (J - 0.28 + 0.001, J - 0.28, 0.20), 'x')]
    jc = jc[:1] + [('wood', (-0.30, -1.25, 0.0), (J - 0.28, -0.30, 0.20), 'y')]        # floor zone, arm B
    for cx in (-1.0, -0.5):
        jc.append(('wood', (cx - 0.08, J - 0.28, 0.0), (cx + 0.08, J + 0.17, 0.20), 'y'))   # face A (+Y)
        jc.append(('wood', (J - 0.28, cx - 0.08, 0.0), (J + 0.17, cx + 0.08, 0.20), 'x'))   # face B (+X)
    jc.append(('wood', (-0.05, -0.05, -0.04), (J + 0.20, J + 0.20, 0.20), 'z'))            # dragon beam end
    pieces.append(piece('jetty_corner_a', jc))
    # Upper corner for a jettied storey: arms 1.70 (1.25 + the 0.45 jetty), so upper bays stay
    # on the same 2.5 grid as the bays below.
    pieces.append(piece('wall_corner_out_u_j45', corner(1.25 + J, HU, True)))
    # Upper corner with no jetty (flush upper storeys of a terrace): arms 1.25 like the ground corner.
    pieces.append(piece('wall_corner_out_u_a', corner(1.25, HU, True)))
    # Roof for the jettied upper footprint: span 7.5 + 2 x 0.45 = 8.4, gable end covering 1.70.
    strip, gable, _ = roof(7.5 + 2 * J, 1.25 + J)
    pieces.append(piece('roof_gable40_s84_strip', strip))
    pieces.append(piece('roof_gable40_s84_strip_b', strip, u_off=2.5))
    pieces.append(piece('roof_gable40_s84_strip_c', strip, u_off=5.0))
    pieces.append(piece('roof_gable40_s84_end', gable, u_off=END_U))
    # Low-pitch set for the deep spans (request roof_gable32_s100_strip, city-study; visibility.md rule 1): the same
    # tile strips, ends, hips, corners and firewalls at 32°, so a hall (10.0) or a jettied 3-storey house (8.4) keeps
    # its ridge 1.09 lower and hides less of the street behind it. The 40° set stays the default; this is an extra one.
    for span, tag, inward in ((10.0, 's100', 1.25), (8.4, 's84', 1.25 + J)):
        ls, lg, _ = roof(span, inward, pitch=PITCH_LOW)
        pieces.append(piece(f'roof_gable32_{tag}_strip', ls))
        pieces.append(piece(f'roof_gable32_{tag}_strip_b', ls, u_off=2.5))
        pieces.append(piece(f'roof_gable32_{tag}_strip_c', ls, u_off=5.0))
        pieces.append(piece(f'roof_gable32_{tag}_end', lg, u_off=END_U))
        pieces.append(piece(f'roof_gable32_{tag}_hip', hip_end(span, pitch=PITCH_LOW), u_off=END_U))
        pieces.append(piece(f'roof_gable32_{tag}_firewall', firewall(span, pitch=PITCH_LOW)))
    pieces.append(piece('roof_gable32_s100_corner_l', roof_corner(10.0, 1, pitch=PITCH_LOW)))
    pieces.append(piece('roof_gable32_s100_corner_r', roof_corner(10.0, -1, pitch=PITCH_LOW)))

    # ================================================================ chimney
    # Stone ridge stack: works on any gable roof of 40° or steeper. Origin: the ridge line at the
    # top of the tiles; the stack runs 1.2 down into the roof (hidden) and 1.1 above the ridge.
    # Dressed-stone body, an oversailing band near the top that throws a shadow line, a cap slab
    # that oversails again, and two clay pots with dark flues.
    ch = [
        ('stone.002', (-0.45, -0.35, -1.20), (0.45, 0.35, 0.80), None),         # stack, rubble
        ('stone.001', (-0.53, -0.43, 0.80), (0.53, 0.43, 0.92), None),      # oversailing band
        ('stone.002', (-0.45, -0.35, 0.92), (0.45, 0.35, 1.10), None),          # upper stack
        ('stone.001', (-0.56, -0.46, 1.10), (0.56, 0.46, 1.20), None),      # cap slab
    ]
    for px in (-0.22, 0.22):
        ch += [('roof', (px - 0.10, -0.10, 1.20), (px + 0.10, 0.10, 1.50), None),          # pot
               ('roof', (px - 0.12, -0.12, 1.50), (px + 0.12, 0.12, 1.56), None),          # pot rim
               ('ink', (px - 0.06, -0.06, 1.56), (px + 0.06, 0.06, 1.561), None)]          # flue
    pieces.append(piece('chimney_stone_ridge_a', ch))

    # ================================================================ stone ridge (request roof_ridge_stone_a)
    # Saddle-back granite ridge stones for the slate roofs (a reference photo of a chapel ridge: a row of pale stones
    # along the dark slate ridge, a little crested). Same frame as roof_gable40_s75_strip (origin: the ridge
    # line on the wall-top plane), so it lies on a strip at the strip's own place and turn. Each stone is 0.47
    # along the ridge with a 0.03 joint: legs lying down both 40° slopes 0.28 each way, a rounded back standing
    # 0.17 over the slates, the strip's own ridge cap hidden under it. A small rounded crest stands on every
    # stone's back. Weathered: heights jittered a centimetre or two, one stone in three the darker wet granite.
    # Granite (ground's stone.216/217: no style restyles it), so it stays stone when stone_slate turns the roof to slate.
    MATS['stone.216'] = 'ground/granite_block'; TILE_FOR['stone.216'] = 2.5
    MATS['stone.217'] = 'ground/granite_block_wet'; TILE_FOR['stone.217'] = 2.5
    RG_TP = math.tan(math.radians(PITCH))
    RG_TOP = 0.24 + 3.75 * RG_TP + 0.16 / math.cos(math.radians(PITCH))     # the s75 strip's ridge (LIFT + D2 tan + TS)
    def ridge_stones(x0, x1, seed, end=False):
        """Stones from x0 to x1 along X. end: the last stone (at x1) is a bigger saddle with a ball-ish finial, closing the verge."""
        rnd_ = __import__('random').Random(seed); out = []; n = max(1, int(round((x1 - x0) / 0.5))); L = (x1 - x0) / n
        for i in range(n):
            a, b = x0 + i * L + 0.015, x0 + (i + 1) * L - 0.015
            dz = rnd_.uniform(-0.012, 0.012); w = 0.28 + rnd_.uniform(-0.01, 0.02); mat = 'stone.217' if rnd_.random() < 0.33 else 'stone.216'
            last = end and i == n - 1
            k = 1.15 if last else 1.0
            leg = RG_TOP - w * k * RG_TP
            poly = [(-w * k, leg - 0.01), (w * k, leg - 0.01), (w * k, leg + 0.09 * k), (0.12 * k, RG_TOP + 0.11 * k + dz), (0.05, RG_TOP + 0.165 * k + dz),
                    (-0.05, RG_TOP + 0.165 * k + dz), (-0.12 * k, RG_TOP + 0.11 * k + dz), (-w * k, leg + 0.09 * k)]
            out.append(('ext', mat, poly, a, b, 0, (True, True)))
            c, h = (a + b) / 2, RG_TOP + 0.15 * k + dz                       # the crest: a small rounded knob on the back
            cr = [(-0.07, h), (0.07, h), (0.07, h + 0.07), (0.035, h + 0.11), (-0.035, h + 0.11), (-0.07, h + 0.07)]
            if last: cr = [(-0.10, h), (0.10, h), (0.10, h + 0.12), (0.05, h + 0.19), (-0.05, h + 0.19), (-0.10, h + 0.12)]
            hw = 0.10 if last else 0.065
            out.append(('ext', mat, cr, c - hw, c + hw, 0, (True, True)))
        return out
    pieces.append(piece('roof_ridge_stone_a', ridge_stones(-1.25, 1.25, 207)))
    pieces.append(piece('roof_ridge_stone_b', ridge_stones(-1.25, 1.25, 208)))
    pieces.append(piece('roof_ridge_stone_end_a', ridge_stones(-1.25, 0.36, 209, end=True)))

    # ================================================================ plaster stains (CRITIQUE §5.3)
    # Weathering on plaster, one step darker than the wall (material bone.003: the viewer gives it the house's
    # plaster tint a step down, and hides it on walls that aren't plaster). Thin shapes 3 mm proud of the plaster,
    # only where plaster shows: beside a window and between the posts, above the lintel, under the sill. Three
    # variants of each, placed by position so no two neighbouring bays match; under 8% of a bay's face.
    #  - foot: a ragged band just above the mid rail (ground, 1.50) or the sole plate (upper, 0.20)
    #  - eave: short drips under the top plate
    #  - sill: a streak under an upper window's sill rail
    import random
    def blobs(rng, x0, x1, z0, hmin, hmax, wmin, wmax, down=False, n=3):
        out, x = [], x0 + rng.uniform(0, 0.15)
        for _ in range(n):
            w = rng.uniform(wmin, wmax)
            if x + w > x1: break
            h = rng.uniform(hmin, hmax)
            zz0, zz1 = (z0 - h, z0) if down else (z0, z0 + h)
            out.append(('bone.003', (round(x, 3), 0.002, round(zz0, 3)), (round(x + w, 3), 0.005, round(zz1, 3)), None))
            if not down and rng.random() < 0.5:                     # a lighter-shaped tongue rising from the band
                tw = w * rng.uniform(0.2, 0.4); tx = x + rng.uniform(0, w - tw)
                out.append(('bone.003', (round(tx, 3), 0.002, round(zz1, 3)), (round(tx + tw, 3), 0.005, round(zz1 + h * rng.uniform(0.4, 0.9), 3)), None))
            x += w + rng.uniform(0.08, 0.3)
        return out
    for v, seed in zip('abc', (11, 23, 37)):
        rng = random.Random(seed)
        side = lambda z0, hmin, hmax: blobs(rng, -1.12, -0.66, z0, hmin, hmax, 0.12, 0.30, n=2) + blobs(rng, 0.66, 1.12, z0, hmin, hmax, 0.12, 0.30, n=2)
        pieces.append(piece(f'stain_foot_{v}', side(1.50, 0.05, 0.16)))
        pieces.append(piece(f'stain_foot_u_{v}', side(0.20, 0.05, 0.14)))
        pieces.append(piece(f'stain_eave_{v}', blobs(rng, -1.12, 1.12, PT, 0.06, 0.20, 0.05, 0.12, down=True, n=4)))
        pieces.append(piece(f'stain_eave_u_{v}', blobs(rng, -1.12, 1.12, HU - 0.20, 0.06, 0.18, 0.05, 0.12, down=True, n=4)))
        sx = rng.uniform(-0.35, 0.2)
        pieces.append(piece(f'stain_sill_u_{v}', [('bone.003', (round(sx, 3), 0.002, 0.42), (round(sx + rng.uniform(0.08, 0.16), 3), 0.005, 0.80), None),
                                                ('bone.003', (round(sx + 0.03, 3), 0.002, 0.30), (round(sx + 0.08, 3), 0.005, 0.42), None)]))

    # ================================================================ variation
    # Variants change the look, never the fit: every join height (sole plate 0.45-0.65, posts
    # 0.65-PT, plate top HG, rail 1.30-1.50) is the same as _a, so any variant sits beside
    # any other. Pegs: 4 cm square oak pegs standing 1.5 cm proud, at the joints a carpenter
    # would pin; at 34 px/unit they land as single dark-lit dots.
    peg = lambda x, z: ('wood', (x - 0.02, T1 - 0.01, z - 0.02), (x + 0.02, T1 + 0.015, z + 0.02), None)
    plate_y = (-0.31, 0.20)
    frame_common = [
        ('wood', (-W, T0, 0.45), (W, T1, 0.65), 'x'),
        ('wood', (-W, T0, 0.65), (-1.15, T1, PT), 'z'),
        ('wood', (1.15, T0, 0.65), (W, T1, PT), 'z'),
    ]
    # _b: the top plate has sagged: its underside dips 4 cm at mid-bay (top face stays level).
    pieces.append(piece('wall_frame_post_b', frame_common + [
        ('pxz', 'wood', [(-W, PT), (-0.4, PT - 0.035), (0.3, PT - 0.04), (W, PT), (W, HG), (-W, HG)], *plate_y),
        peg(-1.20, PT - 0.08), peg(1.20, PT - 0.08), peg(-1.20, 0.73), peg(1.20, 0.73), peg(-0.9, PT + 0.10), peg(0.9, PT + 0.10)]))
    # _c: a hand-hewn top plate, deeper at the right end than the left (a 5 cm taper), and
    # pegs paired at the post heads.
    pieces.append(piece('wall_frame_post_c', frame_common + [
        ('pxz', 'wood', [(-W, PT), (W, PT - 0.05), (W, HG), (-W, HG)], *plate_y),
        peg(-1.20, PT - 0.10), peg(-1.20, PT - 0.18), peg(1.20, PT - 0.13), peg(1.20, PT - 0.21), peg(-1.20, 0.73), peg(1.20, 0.73)]))
    rail = ('wood', (-1.15, T0, 1.30), (1.15, T1, 1.50), 'x')
    # brace _b: one long brace, rail at the left post to the plate near the right post.
    pieces.append(piece('wall_frame_brace_b', [rail,
        ('beam', 'wood', (-0.98, 1.50), (0.86, PT), 0.14, (T0, 0.12)),
        peg(-1.20, 1.40), peg(1.20, 1.40), peg(0.86, PT - 0.08)]))
    # brace _c: a long down-brace from the top-left corner to the rail, and a short knee brace
    # in the right corner.
    pieces.append(piece('wall_frame_brace_c', [rail,
        ('beam', 'wood', (-1.06, PT), (-0.22, 1.50), 0.14, (T0, 0.12)),
        ('beam', 'wood', (1.06, PT - 0.90), (0.52, PT), 0.12, (T0, 0.12)),
        peg(-1.20, 1.40), peg(1.20, 1.40), peg(-0.22, 1.58), peg(1.20, PT - 0.84)]))

    # ---- Lit window: the same casement with warm glowing glass, for dusk and night. Same hole,
    # same origin; swap it for window_grid_a when the lights are on. Its metadata names a light
    # point 0.3 in front of the glass so a scene can light the street from the kit alone.
    pieces.append(piece('window_grid_lit_a', [
        ('glow', (-0.50, -0.24, 1.50), (0.50, -0.22, 2.70), None),
        ('wood', (-0.50, -0.24, 1.50), (-0.44, -0.17, 2.70), 'z'),
        ('wood', (0.44, -0.24, 1.50), (0.50, -0.17, 2.70), 'z'),
        ('wood', (-0.44, -0.24, 2.64), (0.44, -0.17, 2.70), 'x'),
        ('wood', (-0.44, -0.24, 1.50), (0.44, -0.17, 1.56), 'x'),
        ('wood', (-0.03, -0.24, 1.56), (0.03, -0.17, 2.64), 'z'),
        ('wood', (-0.44, -0.24, 2.07), (0.44, -0.18, 2.13), 'x'),
        ('wood', (-0.64, -0.17, 1.44), (0.64, 0.26, 1.52), 'x'),
    ], origin=(0, 0, 1.50)))

    # ================================================================ styles: extra geometry
    # Thatch: the same roof cuts with the thatch finish (thick slab, rounded nose, ridge roll).
    for span, inward, tag in ((7.5, 1.25, 's75'), (7.5 + 2 * J, 1.25 + J, 's84')):
        tstrip, tgable, tcut = roof(span, inward, finish='thatch')
        pieces.append(piece(f'roof_thatch40_{tag}_strip', tstrip))
        pieces.append(piece(f'roof_thatch40_{tag}_strip_b', tstrip, u_off=2.5))
        pieces.append(piece(f'roof_thatch40_{tag}_strip_c', tstrip, u_off=5.0))
        pieces.append(piece(f'roof_thatch40_{tag}_end', tgable, u_off=END_U))
        if tag == 's75': pieces.append(piece('roof_thatch40_s75_strip_noeave', tcut))
    txs, txg, _ = roof(5.0, 1.25, finish='thatch')
    pieces.append(piece('roof_thatch40_s50_strip', txs)); pieces.append(piece('roof_thatch40_s50_end', txg, u_off=END_U))
    pieces.append(piece('roof_thatch40_s50_strip_b', txs, u_off=2.5)); pieces.append(piece('roof_thatch40_s50_strip_c', txs, u_off=5.0))
    # Stone ground floor: a heavy top plate only (the jetty and the upper storey sit on it), and
    # a stone corner: two rubble arms (role 'bone', so a style maps them to its ground wall
    # drawing) with dressed quoins alternating along the corner, and the plate across the top.
    pieces.append(piece('wall_frame_plates_a', [('wood', (-W, -0.31, PT), (W, 0.20, HG), 'x')]))
    q = []
    for i, z0 in enumerate([0.48, 0.98, 1.48, 1.98, 2.48]):          # quoins stop under the plate (2.94 < PT)
        l = 0.60 if i % 2 == 0 else 0.40
        q += [('stone.001', (-l, -0.04, z0), (0.04, 0.04, z0 + 0.46), None),      # quoin on face A (+Y), runs along -X
              ('stone.001', (-0.04, -l, z0), (0.04, -0.04, z0 + 0.46), None)]     # quoin on face B (+X), runs along -Y
    pieces.append(piece('wall_corner_out_stone_a', [
        ('stone.001', (-1.25, -0.30, 0.00), (0.20, 0.20, 0.42), None), ('stone.001', (-1.25, -0.30, 0.42), (0.26, 0.26, 0.48), None),
        ('stone.001', (-0.30, -1.25, 0.00), (0.20, -0.30, 0.42), None), ('stone.001', (-0.30, -1.25, 0.42), (0.26, -0.30, 0.48), None),
        ('bone', (-1.25, -0.30, 0.48), (0.0, 0.0, PT), None), ('bone', (-0.30, -1.25, 0.48), (0.0, -0.30, PT), None),
        ('wood', (-1.25, -0.31, PT), (0.20, 0.20, HG), 'x'), ('wood', (-0.31, -1.25, PT), (0.20, -0.31, HG), 'y'),
    ] + q))
    # Shop front, one bay: a wide opening 2.0 x 1.40 over a waist-high board front, a counter
    # shutter let down on two iron brackets as a sill to sell from, a heavy lintel, plaster
    # above, and a shelf of goods inside. Replaces frame, infill and plinth in its bay.
    pieces.append(piece('shopfront_bay_a', [
        ('stone.001', (-W, -0.30, 0.00), (W, 0.20, 0.42), None), ('stone.001', (-W, -0.30, 0.42), (W, 0.26, 0.48), None),
        ('wood', (-W, T0, 0.45), (W, T1, 0.65), 'x'),                      # sole plate
        ('wood.001', (-1.00, -0.24, 0.65), (1.00, -0.18, 0.92), 'z'),     # board front below the counter
        ('wood', (-W, T0, 0.65), (-1.00, T1, PT), 'z'), ('wood', (1.00, T0, 0.65), (W, T1, PT), 'z'),       # wide posts = jambs
        ('wood', (-1.00, T0, 0.92), (1.00, T1, 1.00), 'x'),               # sill
        ('wood.001', (-0.98, 0.14, 0.94), (0.98, 0.62, 1.00), 'x'),       # counter shutter, let down
        ('steel', (-0.80, 0.14, 0.78), (-0.76, 0.58, 0.82), None), ('steel', (0.76, 0.14, 0.78), (0.80, 0.58, 0.82), None),
        ('wood', (-W, T0, 2.40), (W, 0.20, 2.60), 'x'),                    # lintel, heavy
        ('bone', (-W, -0.30, 2.60), (W, 0.0, HG - 0.04), None),            # plaster above
        ('wood', (-W, -0.31, PT), (W, 0.20, HG), 'x'),                     # top plate
        ('wood', (-1.00, -0.70, 1.55), (1.00, -0.40, 1.60), 'x'),          # shelf inside
        ('roof', (-0.80, -0.65, 1.60), (-0.62, -0.47, 1.82), None), ('roof', (-0.50, -0.66, 1.60), (-0.30, -0.46, 1.76), None),
        ('gold', (-0.10, -0.62, 1.60), (0.12, -0.50, 1.74), None), ('roof', (0.30, -0.66, 1.60), (0.48, -0.48, 1.84), None),
        ('red.001', (0.60, -0.62, 1.60), (0.84, -0.50, 1.70), None),
        ('ink', (-1.00, -0.95, 1.00), (1.00, -0.90, 2.40), None),          # dark interior back
    ]))

    # ================================================================ holes for the landmarks family
    # Masonry bays with an arched door or a lancet window, a two-bay barn doorway, and a lean-to bay
    # closed by boards round a stable door. Each replaces frame, infill and plinth in its span; the
    # hole's origin is its bottom centre on the outer face, so C's leaves and glazing fit like
    # window_grid_a. Curved heads are stepped in 0.10 slices (3 texels): at 34 px/unit they read as
    # a clean curve and stay square-on to the pixel grid. Wall body: role 'bone' (a style maps it to
    # its ground wall drawing: rubble for stone_slate); dressed stones 'stone.001'.
    def masonry_bay(hw, sill, top, head, W2=W, plate=True):
        """A 2*W2 bay in masonry with an opening |x| < hw from sill to the head curve head(x) (top is
        the head's apex). Stepped slices above the opening, a voussoir ring 0.06 proud."""
        P = [('stone.001', (-W2, -0.30, 0.00), (W2, 0.20, 0.42), None), ('stone.001', (-W2, -0.30, 0.42), (W2, 0.26, 0.48), None)] if sill > 0.3 else \
            [('stone.001', (-W2, -0.30, 0.00), (-hw, 0.20, 0.42), None), ('stone.001', (-W2, -0.30, 0.42), (-hw, 0.26, 0.48), None),
             ('stone.001', (hw, -0.30, 0.00), (W2, 0.20, 0.42), None), ('stone.001', (hw, -0.30, 0.42), (W2, 0.26, 0.48), None)]
        base = 0.48 if sill > 0.3 else 0.0
        parts = P + [('bone', (-W2, -0.30, base if sill > 0.3 else 0.42), (-hw, 0.0, HG - 0.04), None), ('bone', (hw, -0.30, base if sill > 0.3 else 0.42), (W2, 0.0, HG - 0.04), None)]
        if sill > 0.3:
            parts += [('bone', (-hw, -0.30, base), (hw, 0.0, sill - 0.08), None),
                      ('stone.001', (-hw - 0.08, -0.30, sill - 0.10), (hw + 0.08, 0.12, sill), None)]          # sill stone
        else:
            parts += [('stone.001', (-hw, -0.30, 0.0), (hw, 0.30, 0.15), None)]                               # threshold step
        n = max(2, int(round(2 * hw / 0.10)))
        for i in range(n):
            x0, x1 = -hw + i * 2 * hw / n, -hw + (i + 1) * 2 * hw / n
            zc = head(min(abs(x0), abs(x1)) if x0 * x1 > 0 else 0.0)
            parts += [('bone', (x0, -0.30, zc), (x1, 0.0, HG - 0.04), None),
                      ('stone.001', (x0, -0.30, zc), (x1, 0.06, min(PT, zc + 0.22)), None)]                # voussoirs
        # jamb stones down both sides
        for sg in (-1, 1):
            parts.append(('stone.001', (min(sg * hw, sg * (hw + 0.14)), -0.30, max(sill, 0.15)), (max(sg * hw, sg * (hw + 0.14)), 0.06, head(hw)), None))
        if plate: parts.append(('wood', (-W2, -0.31, PT), (W2, 0.20, HG), 'x'))
        return parts
    r_arch = 0.60
    arch = lambda x: 0.15 + 2.70 - r_arch + math.sqrt(max(0.0, r_arch ** 2 - min(abs(x), r_arch) ** 2))
    pieces.append(piece('wall_door_arched_a', masonry_bay(0.60, 0.15, 2.85, arch)))
    lr = 0.60                                                     # lancet: a pointed head, two arcs of radius 0.6 from the opposite jambs
    LS = 1.30                                                     # lancet sill (1.50 before kit 1.0: the head now has to clear the lower plate)
    lanc = lambda x: LS + 1.6 - 0.52 + math.sqrt(max(0.0, lr ** 2 - (min(abs(x), 0.30) + 0.30) ** 2))
    pieces.append(piece('wall_lancet_a', masonry_bay(0.30, LS, LS + 1.6, lanc)))
    pieces.append(piece('window_lancet_a', [
        ('ink', (-0.30, -0.22, LS), (0.30, -0.20, LS + 1.58), None),                                           # leaded glass
        ('steel', (-0.30, -0.20, LS), (-0.26, -0.16, LS + 1.40), 'z'), ('steel', (0.26, -0.20, LS), (0.30, -0.16, LS + 1.40), 'z'),
        ('steel', (-0.02, -0.20, LS), (0.02, -0.17, LS + 1.54), 'z'),
        ('steel', (-0.28, -0.20, LS + 0.48), (0.28, -0.17, LS + 0.51), 'x'), ('steel', (-0.28, -0.20, LS + 0.96), (0.28, -0.17, LS + 0.99), 'x'),
    ], origin=(0, 0, LS)))
    # Ashlar upper storey (request wall_ashlar_u_a, guild-district): masonry bays with no timber, so 3-5 storey
    # guild halls read as stone all the way up. The upper match for wall_door_arched_a and wall_lancet_a: wall
    # body role 'bone' (a style maps it to its ground wall drawing), dressed stones 'stone.001'. Same frame and
    # origin as wall_frame_post_u + infill_plaster_u__*: bottom centre of the upper wall's outer face, at the
    # upper floor. A string course 0.20 proud at the floor line marks each storey; the body stops 1 cm under the
    # next floor line so stacked storeys never share a face.
    HT = HU - 0.01
    ash_course = [('stone.001', (-W, -0.30, 0.00), (W, 0.20, 0.22), None)]                 # string course, lit top 0.20 deep
    pieces.append(piece('wall_ashlar_u_a', ash_course + [('bone', (-W, -0.30, 0.20), (W, 0.0, HT), None)]))
    # Window bay: the upper window hole (1.00 x 1.20, sill 1.00, as hole_window_u) in a dressed surround: a sill
    # stone 0.10 proud, jambs 0.06 proud, a lintel 0.08 proud with a keystone. window_grid_a and the shutters fit.
    pieces.append(piece('wall_ashlar_u_window_a', ash_course + [
        ('bone', (-W, -0.30, 0.20), (-0.60, 0.0, HT), None), ('bone', (0.60, -0.30, 0.20), (W, 0.0, HT), None),
        ('bone', (-0.60, -0.30, 0.20), (0.60, 0.0, 0.92), None),                            # under the sill
        ('bone', (-0.60, -0.30, 2.30), (0.60, 0.0, HT), None),                              # over the lintel
        ('stone.001', (-0.66, -0.30, 0.86), (0.66, 0.10, 1.00), None),                      # sill stone
        ('stone.001', (-0.64, -0.30, 1.00), (-0.50, 0.06, 2.20), None), ('stone.001', (0.50, -0.30, 1.00), (0.64, 0.06, 2.20), None),   # jambs
        ('stone.001', (-0.72, -0.30, 2.20), (0.72, 0.08, 2.44), None),                      # lintel
        ('stone.001', (-0.10, -0.20, 2.21), (0.10, 0.11, 2.52), None),                      # keystone
    ]))
    # Outside corner, arms 1.25 (a stone storey stands flush, no jetty), like wall_corner_out_stone_a: the
    # string course wrapped round both arms, and dressed quoins alternating long and short up the corner.
    aq = []
    for i, z0 in enumerate([0.24, 0.74, 1.24, 1.74, 2.24]):
        l = 0.60 if i % 2 == 0 else 0.40
        aq += [('stone.001', (-l, -0.04, z0), (0.04, 0.04, z0 + 0.46), None),
               ('stone.001', (-0.04, -l, z0), (0.04, -0.04, z0 + 0.46), None)]
    pieces.append(piece('wall_corner_out_ashlar_u_a', [
        ('stone.001', (-1.25, -0.30, 0.00), (0.20, 0.20, 0.22), None), ('stone.001', (-0.30, -1.25, 0.00), (0.20, -0.30, 0.22), None),
        ('bone', (-1.25, -0.30, 0.20), (0.0, 0.0, HT), None), ('bone', (-0.30, -1.25, 0.20), (0.0, -0.30, HT), None),
    ] + aq))
    # Ashlar ground storey (request wall_ashlar_a): dressed-stone ground bays with no timber, so civic
    # buildings (a town's halls, its vault, the company halls) are stone from the ground up. Same bay grid,
    # holes and origins as the timber bays (bottom centre of the outer face, at ground), so wallRun and house4
    # can take them; each replaces frame + infill + plinth (+ hole) in its span. The body is the plinth role
    # 'stone.001' (ashlar in every style), so the bays read as dressed stone unstyled; relief does the rest: the
    # plinth (0.20 / 0.26 proud, as plinth_rubble_a), a sill course 0.06 proud at the timber mid-rail line
    # (1.36-1.48, so bands run on from timber neighbours) and a top course 0.12 proud under the wall-top plane,
    # stopping 1 cm under it so a wall_ashlar_u_a string course stacks on it with no shared face.
    GT = HG - 0.01
    def ash_base(x0, x1, plinth=True, course=True):
        p = [('stone.001', (x0, -0.30, PT), (x1, 0.12, GT), None)]                                    # top course
        if plinth: p += [('stone.001', (x0, -0.30, 0.00), (x1, 0.20, 0.42), None), ('stone.001', (x0, -0.30, 0.42), (x1, 0.26, 0.48), None)]
        if course: p += [('stone.001', (x0, -0.30, 1.36), (x1, 0.06, 1.48), None)]                   # sill course
        return p
    pieces.append(piece('wall_ashlar_a', ash_base(-W, W) + [('stone.001', (-W, -0.30, 0.48), (W, 0.0, PT), None)]))
    # Window bay: the ground window hole (1.00 x 1.20 at sill 1.50, as hole_window) in a dressed surround: the sill
    # course thickens to a sill stone 0.10 proud, jambs 0.08 proud, a lintel 0.08 proud with a keystone. The body
    # stops inside the surround so no cut face is coplanar with a dressing.
    pieces.append(piece('wall_ashlar_window_a', ash_base(-W, W) + [
        ('stone.001', (-W, -0.30, 0.48), (-0.60, 0.0, PT), None), ('stone.001', (0.60, -0.30, 0.48), (W, 0.0, PT), None),
        ('stone.001', (-0.60, -0.30, 0.48), (0.60, 0.0, 1.40), None),                         # under the sill
        ('stone.001', (-0.60, -0.30, 2.80), (0.60, 0.0, PT), None),                           # over the lintel
        ('stone.001', (-0.66, -0.30, 1.34), (0.66, 0.10, 1.50), None),                        # sill stone
        ('stone.001', (-0.64, -0.30, 1.50), (-0.50, 0.08, 2.70), None), ('stone.001', (0.50, -0.30, 1.50), (0.64, 0.08, 2.70), None),   # jambs
        ('stone.001', (-0.72, -0.30, 2.70), (0.72, 0.09, 2.94), None),                        # lintel
        ('stone.001', (-0.10, -0.20, 2.71), (0.10, 0.12, 3.02), None),                        # keystone
    ]))
    # Door slices (1.25 each, as door_slice_l / _m / _r): the same 1.43 x 2.60 opening at 0.15, so door_plank_*
    # fit. Each end slice carries a dressed jamb 0.08 proud (where the timber door post stands), the end slices and
    # middles share a lintel stone over the opening and the stone step. Mirrored like door_slice().
    def ash_door(side):
        m = -1 if side == 'l' else 1
        X = lambda x0, x1: (min(m * -x0, m * -x1), max(m * -x0, m * -x1)) if side == 'r' else (x0, x1)
        def b(x0, y0, z0, x1, y1, z1):
            a0, a1 = X(x0, x1); return ('stone.001', (a0, y0, z0), (a1, y1, z1), None)
        if side == 'm':
            return [b(-S, -0.30, PT, S, 0.12, GT), b(-S, -0.30, 0.00, S, 0.30, 0.15),
                    b(-S, -0.30, 2.75, S, 0.10, 2.99), b(-S, -0.30, 2.99, S, 0.0, PT)]
        return [
            b(-S, -0.30, PT, S, 0.12, GT),                                       # top course
            b(-0.32, -0.30, 0.00, S, 0.30, 0.15),                                # door step
            b(-0.32, -0.30, 2.75, S, 0.10, 2.99),                                # lintel share
            b(-0.28, -0.30, 2.99, S, 0.0, PT),                                   # body over the lintel
            b(-S, -0.30, 0.48, -0.28, 0.0, PT),                                  # body beside the door
            b(-0.30, -0.30, 0.15, -0.09, 0.08, 2.75),                            # dressed jamb, on the step
            b(-S, -0.30, 0.00, -0.30, 0.20, 0.42), b(-S, -0.30, 0.42, -0.30, 0.26, 0.48),   # plinth stub
            b(-S, -0.30, 1.36, -0.30, 0.06, 1.48),                               # sill course stub, stops at the jamb
        ]
    pieces.append(piece('wall_ashlar_door_r', ash_door('l')))
    pieces.append(piece('wall_ashlar_door_m', ash_door('m')))
    pieces.append(piece('wall_ashlar_door_l', ash_door('r')))
    # Outside corner, arms 1.25, as wall_corner_out_stone_a: plinth, sill and top courses wrapped round both arms,
    # dressed quoins 0.06 proud alternating long and short up the corner (clear of the sill course's top).
    gq = []
    for i, z0 in enumerate([0.48, 0.98, 1.50, 2.00, 2.50]):
        l = 0.60 if i % 2 == 0 else 0.40
        gq += [('stone.001', (-l, -0.06, z0), (0.06, 0.06, z0 + 0.46), None),
               ('stone.001', (-0.06, -l, z0), (0.06, -0.06, z0 + 0.46), None)]
    pieces.append(piece('wall_corner_out_ashlar_a', [
        ('stone.001', (-1.25, -0.30, 0.00), (0.20, 0.20, 0.42), None), ('stone.001', (-1.25, -0.30, 0.42), (0.26, 0.26, 0.48), None),
        ('stone.001', (-0.30, -1.25, 0.00), (0.20, -0.30, 0.42), None), ('stone.001', (-0.30, -1.25, 0.42), (0.26, -0.30, 0.48), None),
        ('stone.001', (-1.25, -0.30, 0.48), (0.0, 0.0, PT), None), ('stone.001', (-0.30, -1.25, 0.48), (0.0, -0.30, PT), None),
        ('stone.001', (-1.25, -0.30, 1.36), (0.07, 0.07, 1.48), None), ('stone.001', (-0.30, -1.25, 1.36), (0.07, -0.30, 1.48), None),
        ('stone.001', (-1.25, -0.30, PT), (0.12, 0.12, GT), None), ('stone.001', (-0.30, -1.25, PT), (0.12, -0.30, GT), None),
    ] + gq))
    # End posts: a dressed pier 0.30 wide BEYOND the run's last bay (never over it), as wall_end_l / _r: its own
    # plinth block, quoin blocks on its face, and a cap that closes the top course. Left/right as seen from outside.
    def ash_end(x0, x1):
        sg = 1 if x0 >= 0 else -1
        p = [('stone.001', (x0 - 0.02, -0.34, 0.00), (x1 + 0.02, 0.28, 0.48), None),           # plinth block
             ('stone.001', (x0, -0.32, 0.48), (x1, 0.10, PT), None),                            # pier
             ('stone.001', (x0 - 0.02, -0.34, PT), (x1 + 0.02, 0.15, HG + 0.04), None)]          # cap
        for i, z0 in enumerate([0.52, 1.02, 1.52, 2.02, 2.52]):
            w = 0.30 if i % 2 == 0 else 0.22
            a, c = (0.0, w) if sg > 0 else (-w, 0.0)
            p.append(('stone.001', (a, -0.32, z0), (c, 0.14, z0 + 0.44), None))                 # alternate blocks 0.04 proud of the pier
        return p
    pieces.append(piece('wall_ashlar_end_l', ash_end(0.0, 0.30)))
    pieces.append(piece('wall_ashlar_end_r', ash_end(-0.30, 0.0)))
    # Granite rubble walls (request wall_rubble_a): unplastered fieldstone bays with no timber, for
    # the island's chapel and keeper's cottage, which are stone from footing to gable. Same bay grid, holes and
    # origins as the ashlar set (bay bottom centre of the outer face, at ground), each replacing frame + infill +
    # plinth (+ hole). The body is the rubble role 'stone', so a style maps it (stone_slate's rubble now; a granite
    # style later) and it reads as fieldstone unstyled. Relief does the rest: no dressed plinth or courses, but a
    # footing of big flat stones and single fieldstones left proud of the face, a few to a bay. The larger
    # quoin-like stones (lintels, sills, jambs, quoins, and the odd long through-stone) are dressed granite,
    # 'stone.216', the island quay's stone (ground's own key and drawing, so a merged scene sees one granite), which
    # no style touches. The body stops 1 cm under the wall-top plane, as the ashlar bays', so roofs and upper
    # storeys stack with no shared face.
    MATS['stone.216'] = 'ground/granite_block'; TILE_FOR['stone.216'] = 2.5
    GR = 'stone.216'
    def rub_face(x0, x1, seed, holes=(), through=()):
        """Fieldstones on the face of a rubble span x0..x1: a footing course of big flat stones (0.05 proud) and
        rows of single stones 0.03 proud between, clear of holes [(hx0, hx1, hz0, hz1)]. through: long granite
        through-stones [(xa, xb, z)], 0.20 tall, 0.04 proud."""
        rng = random.Random(seed)
        P, x = [], x0
        while x < x1 - 0.05:                                           # footing: stones 0.34-0.62 wide, 0.24-0.34 tall
            w = rng.uniform(0.34, 0.62)
            xb = x1 if x1 - (x + w) < 0.25 else x + w
            if not any(hx0 - 0.02 < (x + xb) / 2 < hx1 + 0.02 and hz0 < 0.30 for hx0, hx1, hz0, hz1 in holes):
                P.append(('stone', (x + 0.01, -0.30, 0.0), (xb - 0.01, 0.05, rng.choice((0.24, 0.28, 0.30, 0.34))), None))
            x = xb
        for z in (0.62, 1.12, 1.66, 2.22, 2.74):                       # rows of single proud stones, staggered
            n = 1 if (x1 - x0) < 1.5 else 2
            for k in range(n):
                w, h = rng.uniform(0.26, 0.46), rng.choice((0.16, 0.19, 0.22))
                lo, hi = x0 + 0.08 + k * (x1 - x0) / n, x0 + (k + 1) * (x1 - x0) / n - 0.08 - w
                if hi <= lo: continue
                a = rng.uniform(lo, hi); zz = z + rng.uniform(-0.08, 0.08)
                if zz + h > PT + 0.10: continue
                if any(a < hx1 + 0.14 and a + w > hx0 - 0.14 and zz < hz1 + 0.34 and zz + h > hz0 - 0.14 for hx0, hx1, hz0, hz1 in holes): continue
                P.append(('stone', (a, -0.26, zz), (a + w, 0.03, zz + h), None))
        for xa, xb, z in through:
            P += rim((GR, (xa, -0.26, z), (xb, 0.04, z + 0.20), None))
        return P
    rub_body = lambda x0, x1, z0=0.0, z1=GT: ('stone', (x0, -0.30, z0), (x1, 0.0, z1), None)
    def rim(p, out=1, face=0.0, clamp=None):
        """A dressed granite stone and its joint: the drawing has no joints (they're the model's), so an 'ink' rim
        a texel wide (0.03) round the stone, 0.01 proud of the wall face it sits on, outlines it there.
        out: the face's outward axis (0 x, 1 y); clamp: (axis, lo, hi) keeps the rim off a neighbouring face."""
        a, b = list(p[1]), list(p[2])
        lo, hi = [v - 0.03 for v in a], [v + 0.03 for v in b]
        lo[out], hi[out] = face - 0.02, face + 0.01
        if clamp: i, c0, c1 = clamp; lo[i], hi[i] = max(lo[i], c0), min(hi[i], c1)
        lo[2] = max(lo[2], 0.0)                                         # never below the ground
        z0, z1 = (a[2] + 0.012 if a[2] > 0 else a[2]), b[2] - 0.012      # bed joints over a texel, so stacked stones part
        return [(p[0], (a[0], a[1], z0), (b[0], b[1], z1), None), ('ink', tuple(lo), tuple(hi), None)]
    pieces.append(piece('wall_rubble_a', [rub_body(-W, W)] + rub_face(-W, W, 185, through=[(-0.95, -0.25, 1.38)])))
    pieces.append(piece('wall_rubble_b', [rub_body(-W, W)] + rub_face(-W, W, 1851, through=[(0.20, 0.95, 2.02), (-1.10, -0.55, 0.86)])))
    # Half bay (request wall_rubble_half_a): a solid rubble span 1.25 wide, so a 2.5 doorway (the door slices) can
    # sit centred in a 5.0 end wall between corners: half + door_l + door_r + half. One proud stone a row, one short through-stone.
    pieces.append(piece('wall_rubble_half_a', [rub_body(-S, S)] + rub_face(-S, S, 1859, through=[(-0.40, 0.12, 1.92)])))
    # Window bay: a small window 0.80 x 1.00 at sill 1.50 (hole 'window_small'), deep set: the glazing stands 0.22
    # back in the 0.30 wall, so the reveal reads as a dark slot with a lit sill; a granite sill 0.08 proud and a long
    # granite lintel 0.08 proud over it, rough granite jambs alternating long and short in the reveal's edges.
    WX, WS, WT = 0.40, 1.50, 2.50
    rw = [rub_body(-W, -WX), rub_body(WX, W), rub_body(-WX, WX, 0.0, WS - 0.10), rub_body(-WX, WX, WT + 0.02, GT)]
    rw += rub_face(-W, W, 1852, holes=[(-WX - 0.20, WX + 0.20, WS - 0.14, WT + 0.30)])
    rw += rim((GR, (-0.56, -0.30, WS - 0.14), (0.56, 0.08, WS), None))                                  # sill stone
    rw += rim((GR, (-0.78, -0.30, WT), (0.78, 0.10, WT + 0.30), None))                                  # lintel
    for sg in (-1, 1):
        for z0, z1, l in ((WS, WS + 0.34, 0.24), (WS + 0.36, WS + 0.64, 0.16), (WS + 0.66, WT, 0.22)):  # jamb stones
            a, b = (WX - 0.01, WX + l) if sg > 0 else (-WX - l, -WX + 0.01)
            rw += rim((GR, (a, -0.30, z0), (b, 0.04, z1), None))
    rw += [('ink', (-WX, -0.24, WS), (WX, -0.22, WT), None),                                            # dark glass, set back
           ('wood', (-WX, -0.22, WS), (WX, -0.18, WS + 0.06), 'x'), ('wood', (-WX, -0.22, WT - 0.06), (WX, -0.18, WT), 'x'),
           ('wood', (-WX, -0.22, WS), (-WX + 0.06, -0.18, WT), 'z'), ('wood', (WX - 0.06, -0.22, WS), (WX, -0.18, WT), 'z'),
           ('wood', (-0.03, -0.22, WS), (0.03, -0.19, WT), 'z'), ('wood', (-WX, -0.22, WS + 0.47), (WX, -0.19, WS + 0.53), 'x')]
    pieces.append(piece('wall_rubble_window_a', rw))
    # Door slices (1.25 each, as the ashlar door): the door_2slice opening, 1.43 x 2.60 at 0.15, so door_plank_*
    # fit. The jambs are rough granite blocks alternating long and short, a granite step, and one long lintel
    # stone over the opening (each slice carries its share), rubble over it. Mirrored like ash_door().
    def rub_door(side):
        m = 1 if side == 'r' else -1                                         # 'r': the viewer's right end, its jamb on -X
        def b(mat, x0, y0, z0, x1, y1, z1):
            a0, a1 = (x0, x1) if m > 0 else (-x1, -x0); return (mat, (a0, y0, z0), (a1, y1, z1), None)
        if side == 'm':
            return [b(GR, -S, -0.30, 0.00, S, 0.30, 0.15), *rim(b(GR, -S, -0.30, 2.75, S, 0.08, 3.03), clamp=(0, -S, S)), b('stone', -S, -0.30, 3.03, S, 0.0, GT)]
        P = [b(GR, -0.34, -0.30, 0.00, S, 0.30, 0.15),                              # door step
             *rim(b(GR, -0.46, -0.30, 2.75, S, 0.08, 3.03), clamp=(0, -S, S)),                        # lintel share, bearing 0.37 on the jamb
             b('stone', -S, -0.30, 3.03, S, 0.0, GT),                              # rubble over the lintel
             b('stone', -S, -0.30, 0.00, -0.12, 0.0, 2.75)]                        # rubble beside the door, stopping inside the jambs
        for z0, z1, l in ((0.15, 0.62, 0.34), (0.64, 1.06, 0.22), (1.08, 1.56, 0.34), (1.58, 2.02, 0.22), (2.04, 2.73, 0.34)):
            P += rim(b(GR, -0.09 - l, -0.30, z0, -0.08, 0.04, z1))                 # jamb stones
        F = rub_face(-S, -0.09 - 0.34, 1853)
        P += [b(p[0], p[1][0], p[1][1], p[1][2], p[2][0], p[2][1], p[2][2]) for p in F]
        return P
    pieces.append(piece('wall_rubble_door_l', rub_door('l')))   # left and right as seen from outside
    pieces.append(piece('wall_rubble_door_m', rub_door('m')))
    pieces.append(piece('wall_rubble_door_r', rub_door('r')))
    # Outside corner, arms 1.25: rubble arms with the footing and proud stones, and big granite quoins alternating
    # long and short up the angle, 0.05 proud, 0.40-0.46 tall (larger than the ashlar quoins, as fieldstone corners are).
    rq = []
    for i, (z0, z1) in enumerate(((0.0, 0.46), (0.48, 0.90), (0.92, 1.38), (1.40, 1.82), (1.84, 2.30), (2.32, 2.74), (2.76, GT))):
        l = 0.62 if i % 2 == 0 else 0.38
        rq += rim((GR, (-l, -0.05, z0), (0.05, 0.05, z1), None), 1, 0.0, (0, -9, 0.0))
        rq += rim((GR, (-0.05, -l, z0), (0.05, -0.05, z1), None), 0, 0.0, (1, -9, 0.0))
    cf = rub_face(-1.25, -0.70, 1854)
    # arm B runs along -Y with its outer face +X: arm A's (along, out) = (x, y) becomes (y, x)
    cfB = [(p[0], (p[1][1], p[1][0], p[1][2]), (p[2][1], p[2][0], p[2][2]), None) for p in rub_face(-1.25, -0.70, 1855)]
    pieces.append(piece('wall_corner_out_rubble_a', [rub_body(-1.25, 0.0), ('stone', (-0.30, -1.25, 0.0), (0.0, -0.30, GT), None)] + cf + cfB + rq))
    # End posts: a pier 0.30 wide BEYOND the run's last bay, as wall_ashlar_end_l / _r: rubble, granite quoins
    # alternating up its outer edge and a flat granite cap that closes the wall top.
    def rub_end(x0, x1):
        sg = 1 if x0 >= 0 else -1
        p = [('stone', (x0, -0.32, 0.0), (x1, 0.04, PT), None),
             (GR, (x0 - 0.02, -0.34, PT), (x1 + 0.02, 0.10, HG + 0.04), None)]                 # cap
        for i, (z0, z1) in enumerate(((0.0, 0.46), (0.48, 0.90), (0.92, 1.38), (1.40, 1.82), (1.84, 2.30), (2.32, 2.74))):
            w = 0.30 if i % 2 == 0 else 0.20
            a, c = (x1 - w, x1 + 0.03) if sg > 0 else (x0 - 0.03, x0 + w)
            p += rim((GR, (a, -0.34, z0), (c, 0.08, z1), None), 1, 0.04, (0, x0 - 0.03, x1 + 0.03))
        return p
    pieces.append(piece('wall_rubble_end_l', rub_end(0.0, 0.30)))
    pieces.append(piece('wall_rubble_end_r', rub_end(-0.30, 0.0)))
    # Gable infill (the gable end for a rubble house): roof_gable40_s75_end with its plaster triangle and timbers
    # swapped for a rubble triangle, as gable_stepped_s75_a is a masonry gable for the ashlar set. No barge boards
    # (the slates oversail the stone), granite kneelers at both feet and a few granite through-stones.
    _, rg, _ = roof(7.5, 1.25)
    rg = [('ext', 'stone') + tuple(p[2:]) if p[:2] == ('ext', 'bone') else p for p in rg
          if not (p[0] in ('wood', 'beam_y') or (p[:2] == ('ext', 'wood') and abs(p[3] - 0.30) < 1e-6))]
    for sg in (-1, 1):
        rg += rim((GR, (-0.30, min(sg * 3.40, sg * 3.75), 0.0), (0.05, max(sg * 3.40, sg * 3.75), 0.22), None), 0, 0.0, (2, 0.0, 9))   # kneeler
        rg += rim((GR, (-0.30, min(sg * 1.30, sg * 2.00), 0.70), (0.04, max(sg * 1.30, sg * 2.00), 0.90), None), 0)      # through-stone
    rg += rim((GR, (-0.30, -0.35, 2.05), (0.04, 0.35, 2.25), None), 0)
    pieces.append(piece('gable_rubble_s75_a', rg, u_off=END_U))
    # Arcade bays (request wall_arcade_a, guild-district): an open stone arcade on the ground storey of a guild hall,
    # the upper storeys standing on its outer face and the real wall 2.5 behind it, so the square has shelter and
    # room for stalls under the building. Same bay grid and origin as wall_ashlar_a (bay bottom centre of the outer
    # face, at ground); each replaces frame + infill + plinth in its span. Half-piers at both bay edges, as the
    # timber bays' half-posts, make a 0.50 pier between neighbours; the face arch springs from an impost block and
    # is stepped in 0.10 slices like masonry_bay. Behind the face a segmental barrel vault runs along the street
    # (so a run of bays is one continuous walk), plastered (role plaster), springing at 2.30 off the back wall and
    # the face and rising to 3.17 under the upper floor. The back wall carries a shop door. Piers, arch, top course
    # and flagged floor are dressed stone 'stone.001' (ashlar in every style), as the ashlar bays.
    AD = 2.50                                                   # arcade depth, outer face to the back wall's face
    def arcade_bay(head, spring):
        p = ash_base(-W, W, plinth=False, course=False)                                           # top course, 0.12 proud
        p += [('stone.001', (-W, -AD - 0.30, 0.00), (W, 0.06, 0.12), None)]                              # flagged floor, a kerb 0.06 proud
        for sg in (-1, 1):                                                                         # half-piers at both bay edges
            a, c = (lambda u, v: (min(sg * u, sg * v), max(sg * u, sg * v)))(W, W - 0.25)
            a2, c2 = (lambda u, v: (min(sg * u, sg * v), max(sg * u, sg * v)))(W, W - 0.31)
            p += [('stone.001', (a2, -0.42, 0.00), (c2, 0.16, 0.36), None),                       # base block
                  ('stone.001', (a, -0.36, 0.36), (c, 0.10, spring - 0.16), None),                # shaft, 0.10 proud
                  ('stone.001', (a2, -0.42, spring - 0.16), (c2, 0.16, spring), None)]             # impost, oversails
        n = 20                                                                                     # the face arch, |x| < 1.0
        for i in range(n):
            x0, x1 = -1.0 + i * 0.10, -1.0 + (i + 1) * 0.10
            zc = head(min(abs(x0), abs(x1)) if x0 * x1 > 0 else 0.0)
            p += [('stone.001', (x0, -0.30, zc), (x1, 0.0, PT), None),                            # spandrel
                  ('stone.001', (x0, -0.30, zc), (x1, 0.06, min(PT - 0.02, zc + 0.24)), None)]    # voussoirs 0.06 proud
        for sg in (-1, 1):                                                                         # spandrel over the piers
            a, c = (min(sg * 1.0, sg * W), max(sg * 1.0, sg * W))
            p.append(('stone.001', (a, -0.30, spring), (c, 0.0, PT), None))
        VS, VT = 2.30, GT - 0.12                                                                   # vault springing and crown
        k = int(round((AD - 0.30) / 0.10))
        for i in range(k):                                                                         # segmental barrel, stepped in y
            y0, y1 = -AD + i * 0.10, -AD + (i + 1) * 0.10
            t = ((y0 + y1) / 2 + (AD + 0.30) / 2) / ((AD - 0.30) / 2)                               # -1 at the back wall, +1 behind the face
            zc = VS + (VT - VS) * math.sqrt(max(0.0, 1 - min(1.0, abs(t)) ** 2))
            p += [('bone', (-W, y0, round(zc, 3)), (W, y1, round(zc + 0.06, 3)), None),                    # plastered soffit
                  ('stone.001', (-W, y0, round(zc + 0.06, 3)), (W, y1, GT), None)]                       # masonry over it: the top reads as stone
        p += [('bone', (-W, -AD - 0.30, 0.12), (-0.60, -AD, PT), None),                             # back wall beside the door
              ('bone', (0.60, -AD - 0.30, 0.12), (W, -AD, PT), None),
              ('stone.001', (-W, -AD - 0.30, PT), (W, -AD, GT), None),                              # back wall's top course
              ('bone', (-0.60, -AD - 0.30, 2.36), (0.60, -AD, PT), None),                            # over the door
              ('stone.001', (-0.72, -AD - 0.30, 2.20), (0.72, -AD + 0.06, 2.36), None),            # door lintel
              ('stone.001', (-0.72, -AD - 0.30, 0.12), (-0.60, -AD + 0.06, 2.20), None),           # door jambs
              ('stone.001', (0.60, -AD - 0.30, 0.12), (0.72, -AD + 0.06, 2.20), None),
              ('wood.001', (-0.60, -AD - 0.22, 0.12), (0.60, -AD - 0.16, 2.20), 'z'),              # the shop door, shut
              ('steel', (0.40, -AD - 0.16, 1.10), (0.46, -AD - 0.12, 1.16), None),                 # its ring
              ('stone.001', (-W, -AD - 0.30, 0.12), (W, -AD + 0.04, 0.30), None)]                  # skirting course
        return p
    r_ar = 1.00
    round_head = lambda x: 1.95 + math.sqrt(max(0.0, r_ar ** 2 - min(abs(x), r_ar) ** 2))           # spring 1.95, apex 2.95
    pt_head = lambda x: 1.70 + math.sqrt(max(0.0, 1.4 ** 2 - (min(abs(x), 1.0) + 0.4) ** 2))        # two arcs r 1.4, apex 3.04
    pieces.append(piece('wall_arcade_a', arcade_bay(round_head, 1.95)))
    pieces.append(piece('wall_arcade_b', arcade_bay(pt_head, 1.70)))
    # Run ends: a dressed pier 0.30 wide BEYOND the run's last bay (as wall_ashlar_end_l / _r), carried back 2.80 as
    # a solid side wall that closes the walk and the vault's open end. Quoins on the front face, the top course
    # wrapped round. Left/right as seen from outside.
    def arcade_end(x0, x1):
        p = ash_end(x0, x1)
        p += [('stone.001', (x0, -AD - 0.30, 0.00), (x1, -0.32, 0.12), None),                       # floor under the side wall
              ('stone.001', (x0, -AD - 0.30, 0.12), (x1, -0.32, PT), None),                         # side wall, ashlar like the pier
              ('stone.001', (x0 - 0.02, -AD - 0.30, PT), (x1 + 0.02, -0.32, HG + 0.04), None)]      # its cap, as the pier's
        return p
    pieces.append(piece('wall_arcade_end_l', arcade_end(0.0, 0.30)))
    pieces.append(piece('wall_arcade_end_r', arcade_end(-0.30, 0.0)))
    # Hall doors (request door_hall_double_a, guild-district): a grand double door for guild halls, one ashlar bay
    # (2.5) whose opening is 2.0 wide under a round head, between two dressed pilasters on plinth blocks, with a
    # voussoir ring, a keystone and a coat-of-arms panel (a red shield with a gold cross) that breaks up through the
    # wall-top line. Two plank leaves (door role, so a style paints them) with iron strap hinges and ring pulls.
    # Same bay grid and origin as wall_ashlar_a, whose plinth, sill and top courses butt into the pilasters.
    #   _a:      the opening 2.0 x 2.75 (round head springing at 1.90, apex 2.90) set in the wall like every door;
    #            a cornice band replaces the top course, the panel rises to 3.60 in front of the upper string course.
    #   _tall_a: the Hall of Callings' door, 1.5 storeys: the opening 2.0 x 3.20 (springing 2.35, apex 3.35) in a
    #            frontispiece 0.44 proud of the wall, so the leaves stand in front of the upper storey's string
    #            course; an entablature at 3.60-3.80 and the arms panel with scrolls and a cap to 4.60.
    # The head is stepped in 0.10 slices like masonry_bay. Parts above the wall-top plane start at y -0.29, so their
    # back faces never sit on the upper bay's inner face.
    def hall_door(tall):
        hw, r = 1.0, 1.0
        zs = 2.35 if tall else 1.90                              # springing line
        head = lambda x: zs + math.sqrt(max(0.0, r * r - min(abs(x), r) ** 2))
        pf = 0.42 if tall else 0.12                              # pilaster face
        rf, rt = (0.54, 0.24) if tall else (0.22, 0.20)          # voussoir ring face and thickness, 0.10 proud of the pilasters
        top = 3.60 if tall else PT                               # where the pilasters and spandrels stop
        ly0, ly1 = (0.24, 0.32) if tall else (-0.20, -0.14)      # leaves (behind the pilaster face either way)
        P = []
        for sg in (-1, 1):
            xa, xb = sorted((sg * hw, sg * W))
            P += [('stone.001', (xa, -0.30, 0.00), (xb, pf + 0.16, 0.48 if not tall else 0.60), None),        # plinth block
                  ('stone.001', (xa, -0.29 if tall else -0.30, 0.0), (xb, pf, top), None),                   # pilaster
                  ('stone.001', (min(sg * (hw - 0.06), sg * W), -0.30, zs - 0.14), (max(sg * (hw - 0.06), sg * W), pf + 0.05, zs), None)]  # impost
        P.append(('stone.001', (-hw, -0.30, 0.00), (hw, pf + 0.24, 0.15), None))                             # threshold step
        n = 20
        for i in range(n):
            x0, x1 = -hw + i * 2 * hw / n, -hw + (i + 1) * 2 * hw / n
            zc = head(min(abs(x0), abs(x1)) if x0 * x1 > 0 else 0.0)
            P.append(('stone.001', (x0, -0.29 if tall else -0.30, zc), (x1, rf, zc + rt), None))              # voussoirs
            if zc + rt < top:
                P.append(('stone.001', (x0, -0.29 if tall else -0.30, zc + rt), (x1, pf - 0.04 if tall else 0.0, top), None))   # spandrel
            for xa, xb in ((x0, min(x1, 0.0)), (max(x0, 0.0), x1)):
                if xb > xa: P.append(('wood.001', (xa, ly0, 0.15), (xb, ly1, zc + 0.04), 'z'))                 # leaf, top buried in the ring
        P.append(('stone.001', (-0.12, -0.20, head(0) - 0.02), (0.12, rf + 0.04, head(0) + rt + 0.06), None))  # keystone
        P.append(('ink', (-0.02, ly0, 0.15), (0.02, ly1 + 0.01, head(0)), 'z'))                                # the leaves' meeting line
        for sg in (-1, 1):
            for z in ([0.50, 1.55, 2.60] if tall else [0.45, 1.25, 2.05]):
                xa, xb = sorted((sg * (hw - 0.02), sg * 0.16))
                P.append(('steel', (xa, ly1, z), (xb, ly1 + 0.025, z + 0.09), 'x'))                           # strap hinge
                xa, xb = sorted((sg * 0.16, sg * 0.10))
                P.append(('steel', (xa, ly1, z - 0.02), (xb, ly1 + 0.025, z + 0.11), None))                   # its spear end
            xa, xb = sorted((sg * 0.08, sg * 0.20))
            P.append(('steel', (xa, ly1, (1.30 if tall else 1.15)), (xb, ly1 + 0.04, (1.42 if tall else 1.27)), None))   # ring pull
        # coat of arms: a red shield with a gold cross on a dressed panel
        if tall:
            P += [('stone.001', (-W, -0.29, 3.60), (W, 0.50, 3.80), None),                                    # entablature
                  ('stone.001', (-0.52, -0.29, 3.80), (0.52, 0.42, 4.50), None),                              # panel
                  ('stone.001', (-0.80, -0.29, 3.80), (-0.52, 0.36, 4.00), None), ('stone.001', (0.52, -0.29, 3.80), (0.80, 0.36, 4.00), None),   # scrolls
                  ('stone.001', (-0.64, -0.29, 3.80), (-0.52, 0.38, 4.16), None), ('stone.001', (0.52, -0.29, 3.80), (0.64, 0.38, 4.16), None),
                  ('stone.001', (-0.64, -0.29, 4.50), (0.64, 0.48, 4.60), None)]                              # cap
            sz0, sz1, sy = 3.88, 4.42, 0.42
        else:
            P += [('stone.001', (-W, -0.30, PT), (W, 0.18, GT), None),                                         # cornice band (the top course)
                  ('stone.001', (-0.40, -0.20, 2.96), (0.40, 0.26, 3.60), None)]                              # panel, over the keystone
            sz0, sz1, sy = 3.02, 3.54, 0.26
        sm = sz0 + 0.18
        P.append(('pxz', 'red.001', [(-0.26, sm), (0.0, sz0), (0.26, sm), (0.26, sz1), (-0.26, sz1)], sy - 0.04, sy + 0.04))   # shield
        P.append(('gold', (-0.04, sy, sz0 + 0.06), (0.04, sy + 0.05, sz1 - 0.04), 'z'))                         # cross: pale
        P.append(('gold', (-0.22, sy, sz1 - 0.24), (0.22, sy + 0.05, sz1 - 0.16), 'x'))                         # cross: fess
        return P
    pieces.append(piece('door_hall_double_a', hall_door(False)))
    pieces.append(piece('door_hall_double_tall_a', hall_door(True)))
    # Ruined stone bays (request wall_stone_ruin_a, sandbox-ruins-road): ground bays for roofless buildings (the
    # ruined chapel), so a stone_slate house becomes a ruin by swapping bays. Same bay grid and origin as
    # wall_lancet_a (bay bottom centre, outer face), no top plate. The body is the rubble role 'stone', so the ruin
    # reads as rubble unstyled and in stone_slate (whose plaster role is that same rubble); the plinth, sill, jambs
    # and arch stones are 'stone.001'. The top is broken in steps of whole courses (0.25 tall, 0.25-0.75 wide, never
    # under 2 texels) between 1.5 and 3.0, with single stones left proud or set back on the step tops, so the
    # silhouette is jagged at game scale and the 0.30 wall top reads as a lit ledge from the 32° camera.
    def ruin_bay(steps, hole=None, chips=(), x0=-W):
        """steps: [(x1, top)] left to right from x0. hole(xc) -> (lo, hi) of the opening at column centre xc, or
        None. The body is cut into 0.125 columns (4 texels) so holes and steps need no boolean."""
        P = [('stone.001', (x0, -0.30, 0.00), (steps[-1][0], 0.20, 0.42), None), ('stone.001', (x0, -0.30, 0.42), (steps[-1][0], 0.26, 0.48), None)]
        a = x0
        for x1, top in steps:
            n = max(1, int(round((x1 - a) / 0.125)))
            for i in range(n):
                c0, c1 = a + i * (x1 - a) / n, a + (i + 1) * (x1 - a) / n
                h = hole((c0 + c1) / 2) if hole else None
                if h is None: P.append(('stone', (c0, -0.30, 0.48), (c1, 0.0, top), None))
                else:
                    lo, hi = h
                    P.append(('stone', (c0, -0.30, 0.48), (c1, 0.0, lo), None))
                    if hi < top - 0.01: P.append(('stone', (c0, -0.30, hi), (c1, 0.0, top), None))
            a = x1
        # chips: (x0, x1, z, dz, y_out): single stones on a step top, proud of the face (y_out > 0) or set back
        for cx0, cx1, z, dz, yo in chips:
            P.append(('stone', (cx0, -0.26 if yo >= 0 else -0.22, z), (cx1, yo, z + dz), None))
        return P
    # a: the lancet, its pointed head still whole under a hump of masonry, the top falling away to the right in
    # steps to 1.75 and to 2.55 on the left. The sill is chipped: its right half broken off and its stub sunk.
    rl = lambda xc: (LS - 0.10, lanc(max(0.0, abs(xc) - 0.06))) if abs(xc) < 0.30 else None
    ra = ruin_bay([(-0.90, 2.55), (-0.60, 2.80), (-0.30, 3.05), (0.30, 3.05), (0.55, 3.05), (0.80, 2.55), (1.00, 2.30), (W, 1.80)], rl,
                  chips=[(-1.20, -0.98, 2.55, 0.14, 0.04), (0.60, 0.76, 2.55, 0.12, -0.06), (1.02, 1.20, 1.80, 0.13, 0.03), (-0.56, -0.40, 3.05, 0.12, 0.02)])
    ra += [('stone.001', (-0.38, -0.30, LS - 0.12), (0.02, 0.12, LS), None),                     # sill, left half
           ('stone.001', (0.02, -0.30, LS - 0.16), (0.30, 0.04, LS - 0.06), None)]                # its broken right half, sunk
    for sg in (-1, 1):                                                                            # jambs, and the voussoir ring in 0.10 slices
        ra.append(('stone.001', (min(sg * 0.30, sg * 0.44), -0.30, LS), (max(sg * 0.30, sg * 0.44), 0.06, lanc(0.30)), None))
    for i in range(6):
        c0, c1 = -0.30 + i * 0.10, -0.20 + i * 0.10
        zc = lanc(min(abs(c0), abs(c1)) if c0 * c1 > 0 else 0.0)
        ra.append(('stone.001', (c0, -0.30, zc), (c1, 0.06, min(3.05, zc + 0.20)), None))
    pieces.append(piece('wall_stone_ruin_a', ra))
    # b: the ground window hole (1.00 at sill 1.50), its head and lintel fallen, so the break runs down into the
    # opening: a notch open to the sky between a tall left jamb (2.95) and a lower right one (2.30). Chipped sill.
    rw = lambda xc: (1.42, 9.0) if abs(xc) < 0.50 else None
    rb = ruin_bay([(-1.00, 2.45), (-0.50, 2.95), (0.50, 2.95), (0.80, 2.30), (W, 2.05)], rw,
                  chips=[(-1.15, -1.02, 2.45, 0.13, 0.03), (-0.86, -0.66, 2.95, 0.13, -0.08), (0.90, 1.10, 2.05, 0.14, 0.04)])
    rb += [('stone.001', (-0.60, -0.30, 1.36), (-0.10, 0.10, 1.50), None),                       # sill stone, the right end knocked off
           ('stone.001', (-0.10, -0.30, 1.36), (0.20, 0.02, 1.44), None),
           ('stone.001', (-0.64, -0.30, 1.50), (-0.50, 0.08, 2.80), None),                         # left jamb, standing
           ('stone.001', (0.50, -0.30, 1.50), (0.64, 0.08, 2.20), None)]                           # right jamb, broken lower
    pieces.append(piece('wall_stone_ruin_b', rb))
    # c: a solid bay knocked down further: the top falls from 2.35 at the left to 1.55, with a breach-like dip
    # in the middle, for stretches between window bays and for the long wall where it has come down most.
    rc = ruin_bay([(-0.75, 2.35), (-0.25, 2.05), (0.25, 1.55), (0.60, 1.80), (W, 2.10)],
                  chips=[(-1.10, -0.92, 2.35, 0.13, 0.04), (-0.20, 0.00, 2.05 - 0.50, 0.12, 0.03), (0.68, 0.86, 2.10, 0.13, -0.06)])
    pieces.append(piece('wall_stone_ruin_c', rc))
    # Broken corner: an outside corner (arms 1.25 along both walls, outer faces +X and -Z in glTF, as
    # wall_corner_out_stone_a), knocked down to 0.95-1.90 like a low wall: the quoins survive to 1.90 at the angle,
    # the arms step down away from it. Plinth wraps both arms.
    rcq = []
    for z0, l in ((0.48, 0.55), (0.98, 0.35), (1.44, 0.28)):          # the top quoin short, inside the angle's 1.88
        rcq += [('stone.001', (-l, -0.04, z0), (0.04, 0.04, z0 + 0.44), None), ('stone.001', (-0.04, -l, z0), (0.04, -0.04, z0 + 0.44), None)]
    rco = [('stone.001', (-1.25, -0.30, 0.00), (0.20, 0.20, 0.42), None), ('stone.001', (-1.25, -0.30, 0.42), (0.26, 0.26, 0.48), None),
           ('stone.001', (-0.30, -1.25, 0.00), (0.20, -0.30, 0.42), None), ('stone.001', (-0.30, -1.25, 0.42), (0.26, -0.30, 0.48), None)]
    for (a0, a1, top) in ((-1.25, -0.85, 1.20), (-0.85, -0.30, 1.55), (-0.30, 0.0, 1.88)):      # arm A (+Y face), outward from the angle
        rco.append(('stone', (a0, -0.30, 0.48), (a1, 0.0, top), None))
    for (b0, b1, top) in ((-1.25, -0.95, 0.95), (-0.95, -0.30, 1.40)):                             # arm B (+X face)
        rco.append(('stone', (-0.30, b0, 0.48), (0.0, b1, top), None))
    rco += [('stone', (-1.10, -0.26, 1.20), (-0.92, 0.03, 1.33), None), ('stone', (-0.26, -0.80, 1.40), (0.03, -0.62, 1.53), None)]
    pieces.append(piece('wall_corner_out_stone_ruin_a', rco + rcq))
    # Ruined gable (request gable_ruin_a, sandbox-ruins-road): the chapel's west gable left standing with the roof
    # gone, the silhouette that says "ruined chapel" from far off. It stands on the end wall in the roof end's frame
    # (as roof_gable40_s75_end and gable_stepped_s75_a: origin the end wall's outer face plane at the ridge line,
    # wall-top height, the building in -X), a triangle whose raking top is the lost roof's top surface, 0.30 thick,
    # body the rubble role 'stone' as the ruin bays. At the apex an empty bell-cote: two piers and a round-headed
    # opening with no bell, a coped cap, the cross broken to a stub. A small lancet lights the nave below it. The
    # left rake keeps its copings but for two stones; the right one has lost a bite of masonry above its middle,
    # its copings gone there, so the outline is broken against the sky from either face.
    def gable_ruin():
        _, D2, _, LIFT, TS, _ = roof_params(7.5, 'tile')
        GB = -0.30
        rk = lambda y: LIFT + (D2 - abs(y)) * TPR + TS                     # the lost roof's top surface
        BH, BO, BS, BSP, BT = 0.80, 0.30, 3.05, 3.65, 4.10                  # bell-cote half width, opening half width, sill, springing, pier top
        LH, LLO, LSP = 0.20, 1.10, 1.80                                     # gable lancet: half width, sill, springing
        bell_head = lambda y: BSP + math.sqrt(max(0.0, BO ** 2 - y ** 2))
        lanc_head = lambda y: LSP + math.sqrt(max(0.0, (2 * LH) ** 2 - (min(abs(y), LH) + LH) ** 2))
        # the top outline, left to right: (y0, y1, top(y)); the bite out of the right rake in whole courses
        segs = [(-D2, -2.30, rk), (-2.30, -1.75, lambda y: rk(y) - 0.16), (-1.75, -BH, rk), (-BH, BH, lambda y: BT),
                (BH, 1.05, rk), (1.05, 1.35, lambda y: 2.05), (1.35, 1.70, lambda y: 1.55 - (y - 1.35) * 0.15),
                (1.70, 2.10, lambda y: 1.05 + (y - 1.70) * 0.12), (2.10, 2.45, lambda y: 1.20 + (y - 2.10) * 0.5), (2.45, D2, rk)]
        holes = [(BO, BS, bell_head), (LH, LLO, lanc_head)]                 # centred: (half width, sill, head(y))
        P = []
        for y0, y1, top in segs:
            edges = [y0, y1]
            for hw, _, _ in holes:
                for e in (-hw, hw): edges.append(e)
            if y0 < 0 < y1:
                edges += [round(-BO + i * 0.06, 3) for i in range(int(round(2 * BO / 0.06)) + 1)]
            edges = sorted(set(round(e, 4) for e in edges if y0 <= e <= y1))
            for a, b in zip(edges[:-1], edges[1:]):
                if b - a < 0.005: continue
                ta, tb = top(a), top(b)
                cuts = [(lo, hd) for hw, lo, hd in holes if -hw - 1e-6 <= a and b <= hw + 1e-6]
                z0a = z0b = 0.0
                for lo, hd in sorted(cuts, key=lambda c: c[0]):
                    P.append(('ext', 'stone', [(a, z0a), (b, z0b), (b, lo), (a, lo)], GB, 0.0, 0))
                    z0a, z0b = hd(a), hd(b)
                P.append(('ext', 'stone', [(a, z0a), (b, z0b), (b, tb), (a, ta)], GB, 0.0, 0))
        # the string course it stands on, and kneelers at both feet
        P.append(('stone.001', (GB, -D2, 0.0), (0.06, D2, 0.20), None))
        for sg in (-1, 1):
            lo, hi = sorted((sg * 3.35, sg * (D2 + 0.10)))
            P.append(('stone.001', (GB - 0.04, lo, 0.0), (0.08, hi, 0.86), None))
        # raking copings, 0.14 deep, 0.06 proud of both faces; the right rake keeps them only below the bite
        for ya, yb in ((-3.35, -2.30), (-1.75, -BH), (2.45, 3.35)):
            P.append(('ext', 'stone.001', [(ya, rk(ya)), (yb, rk(yb)), (yb, rk(yb) + 0.14), (ya, rk(ya) + 0.14)], GB - 0.06, 0.06))
        P.append(('stone.001', (GB - 0.02, -2.22, rk(-2.22) - 0.16), (0.03, -1.92, rk(-1.92) - 0.04), None))   # a coping stone slipped into the gap
        # bell-cote: dressed jambs and sill, a voussoir ring, the coped cap, the cross broken off at the stub
        P.append(('stone.001', (GB - 0.04, -BO - 0.10, BS - 0.10), (0.08, BO + 0.10, BS), None))
        for sg in (-1, 1):
            lo, hi = sorted((sg * BO, sg * (BO + 0.12)))
            P.append(('stone.001', (GB - 0.02, lo, BS), (0.04, hi, BSP), None))
        n = 6
        for i in range(n):
            c0, c1 = -BO + i * 2 * BO / n, -BO + (i + 1) * 2 * BO / n
            P.append(('ext', 'stone.001', [(c0, bell_head(c0)), (c1, bell_head(c1)), (c1, min(BT, bell_head(c1) + 0.16)), (c0, min(BT, bell_head(c0) + 0.16))], GB - 0.02, 0.04))
        P.append(('ext', 'stone.001', [(-BH - 0.08, BT), (BH + 0.08, BT), (BH + 0.08, BT + 0.10), (0.0, BT + 0.46), (-BH - 0.08, BT + 0.10)], GB - 0.06, 0.06))
        P.append(('stone.001', (-0.21, -0.07, BT + 0.36), (-0.09, 0.07, BT + 0.58), None))
        # gable lancet: jambs, sill, and its pointed head in dressed stone
        P.append(('stone.001', (GB - 0.02, -LH - 0.08, LLO - 0.10), (0.06, LH + 0.08, LLO), None))
        for sg in (-1, 1):
            lo, hi = sorted((sg * LH, sg * (LH + 0.10)))
            P.append(('stone.001', (GB - 0.02, lo, LLO), (0.04, hi, LSP), None))
        for i in range(4):
            c0, c1 = -LH + i * LH / 2, -LH + (i + 1) * LH / 2
            P.append(('ext', 'stone.001', [(c0, lanc_head(c0)), (c1, lanc_head(c1)), (c1, lanc_head(c1) + 0.14), (c0, lanc_head(c0) + 0.14)], GB - 0.02, 0.04))
        return P, round(BT + 0.58, 3)
    gr_parts, GR_TOP = gable_ruin()
    META['pieces']['gable_ruin_a']['height'] = GR_TOP   # top of the cross stub above the wall-top plane
    pieces.append(piece('gable_ruin_a', gr_parts))
    # Stepped (crow-step) gable (request gable_stepped_s100_a, guild-district): a masonry gable wall that rises
    # above the roof in steps with stone copings, for tall gable-fronted guild houses on a square. It replaces a
    # roof end (same frame as roof_gable40_*_end: origin the end wall's outer face plane at the ridge line, wall-top
    # height; the building in -X) and carries the roof's last 1.25 itself, the slabs running into its back face,
    # so the strips stop 1.25 in as they do for a plain end. Body role 'bone' (the style's wall: ashlar, brick or
    # plaster), copings and dressed stones 'stone.001'. Each step's top stands 0.5 above the roof's top surface at
    # its inner edge; the eave shoulders are corbelled kneelers that cover the eave's 0.45 overhang. The body is
    # cut as columns in (y, z) less the window holes, so no boolean is needed.
    #   kind 'a': crow steps and a ball finial on the apex; 'b': the apex step holds a loading door and a hoist
    #   beam (merchant houses); 'c': a scrolled (Flemish) outline, two curved tiers and a round pediment.
    def stepped_gable(span, kind='a', steps=6):
        th, D2, OV, LIFT, TS, ztop = roof_params(span, 'tile')
        ye, GB = D2 + OV, -0.30                         # eave line; the gable's back face (the end wall is 0.30 thick)
        under = lambda y: LIFT + (D2 - abs(y)) * TPR
        rtop = lambda y: under(y) + TS                  # roof's top surface (tile slab) at y
        cols = []                                       # (y0, y1, top) on the +y half, outer first; mirrored below
        sh = (D2, ye + 0.05, round(rtop(D2) + 0.5, 3))  # the shoulder (kneeler) over the eave
        if kind in ('a', 'b'):
            yc = 0.50 if kind == 'a' else 0.65          # half the apex step (b: room for the loading door)
            w = (D2 - yc) / steps
            for k in range(1, steps + 1):
                yi = D2 - k * w
                cols.append((round(yi, 3), round(yi + w, 3), round(rtop(yi) + 0.5, 3)))
            ctop = round(cols[-1][2] + w * TPR, 3)
            cols.append((0.0, yc, ctop))
        else:
            # two convex (bell) tiers and a neck, in 0.10 slices (3 texels: reads as a curve, square to the grid)
            t1, t2, yn = round(D2 * 0.60, 2), round(D2 * 0.52, 2), 0.75 if span < 9 else 1.0   # tier 1 ends at t1; tier 2 rises from t2 to the neck
            H1 = round(rtop(t1) + 0.85, 2); H2 = round(rtop(yn) + 0.35, 2); HN = round(rtop(0) + 0.55, 2)
            def prof(y):
                if y >= t1:   # tier 1: a quarter ellipse from the shoulder up to H1 at t1
                    u = (y - t1) / (D2 - t1); return sh[2] + (H1 - sh[2]) * math.sqrt(max(0.0, 1 - u * u))
                if y >= t2: return H1                   # the ledge between the tiers
                if y >= yn + 0.15:                      # tier 2: a quarter ellipse up to H2
                    u = (y - yn - 0.15) / (t2 - yn - 0.15); return H1 + (H2 - H1) * math.sqrt(max(0.0, 1 - u * u))
                if y >= yn: return H2                   # a small ledge at the neck's foot
                return HN + 0.55 * math.sqrt(max(0.0, 1 - (y / yn) ** 2))   # neck with a round pediment
            edges = sorted(set([round(D2 - i * 0.10, 3) for i in range(int(round((D2 - t1) / 0.10)) + 1)]
                               + [t1, t2] + [round(t2 - i * 0.10, 3) for i in range(int((t2 - yn - 0.15) / 0.10) + 1)]
                               + [yn + 0.15, yn] + [round(yn - i * 0.10, 3) for i in range(int(round(yn / 0.10)) + 1)] + [0.0]))
            edges = [e for e in edges if 0.0 <= e <= D2]
            for y0, y1 in zip(edges[:-1], edges[1:]):
                if y1 - y0 < 0.02: continue
                cols.append((y0, y1, round(max(prof(y0), rtop(y0) + 0.35), 3)))
            cols.sort(key=lambda c: -c[0])
        # window holes (y0, y1, z0, z1) on the +y half, mirrored; 'door' marks the apex loading door
        holes = [(0.85, 1.65, 0.60, 1.80)]              # a loft window over each inner bay
        if kind == 'a': holes.append((-0.30, 0.30, 2.40, 3.30))
        if kind == 'c': holes.append((-0.30, 0.30, round(HN - 1.40, 2), round(HN - 0.30, 2)))
        if kind == 'b': holes.append((-0.50, 0.50, 2.30, 3.90))
        def rects():
            out = []
            allc = [(-y1, -y0, t) for y0, y1, t in cols if y0 > 0] + [(-cols[-1][1], cols[-1][1], cols[-1][2])] + [(y0, y1, t) for y0, y1, t in cols if y0 > 0]
            allc.append((-sh[1], -sh[0], sh[2])); allc.append((sh[0], sh[1], sh[2]))
            H = [(a, b, c, d) for a, b, c, d in holes] + [(-b, -a, c, d) for a, b, c, d in holes if a > 0]
            for y0, y1, t in allc:
                z0 = 0.0 if max(abs(y0), abs(y1)) <= D2 + 1e-6 else -0.40   # kneelers reach down over the eave
                pcs = [(y0, y1, z0, t)]
                for hy0, hy1, hz0, hz1 in H:
                    nxt = []
                    for a, b, c, d in pcs:
                        if hy1 <= a or hy0 >= b or hz1 <= c or hz0 >= d: nxt.append((a, b, c, d)); continue
                        if c < hz0: nxt.append((a, b, c, hz0))
                        if d > hz1: nxt.append((a, b, hz1, d))
                        if a < hy0: nxt.append((a, hy0, max(c, hz0), min(d, hz1)))
                        if b > hy1: nxt.append((hy1, b, max(c, hz0), min(d, hz1)))
                    pcs = nxt
                out += pcs
            return out, H, allc
        body, H, allc = rects()
        P = [('bone', (GB, a, c), (0.0, b, d), None) for a, b, c, d in body]
        # copings: 0.12 thick, 0.06 proud of both faces and past each step's outer edge where it drops
        for y0, y1, t in allc:
            o0 = 0.06 if y0 < 0 and not (abs(y0) < 1e-6) else 0.0
            o1 = 0.06 if y1 > 0 and not (abs(y1) < 1e-6) else 0.0
            if kind == 'c' and abs(y0) > 1e-6 and abs(y1) > 1e-6 and abs(y1) < sh[0] - 1e-6 and abs(y0) < sh[0] - 1e-6:
                o0 = o1 = 0.0                            # the curve's slices butt; only the outer ends overhang
            P.append(('stone.001', (GB - 0.06, y0 - o0, t), (0.06, y1 + o1, t + 0.12), None))
        # the string course the gable stands on, as the ashlar storeys' (0.20 proud), and the kneelers' corbels
        P.append(('stone.001', (GB, -D2, 0.0), (0.20, D2, 0.22), None))
        for sg in (1, -1):
            lo, hi = sorted((sg * D2, sg * (ye + 0.05)))
            P.append(('stone.001', (GB - 0.04, lo, -0.40), (0.10, hi, sh[2]), None))                       # kneeler block
            lo, hi = sorted((sg * D2, sg * (D2 + 0.30)))
            P.append(('stone.001', (GB, lo, -0.70), (0.06, hi, -0.40), None))                              # corbel, two courses
            lo, hi = sorted((sg * D2, sg * (D2 + 0.14)))
            P.append(('stone.001', (GB, lo, -0.98), (0.02, hi, -0.70), None))
        # window reveals: dark glass 0.20 back, a sill stone 0.10 proud, a lintel stone
        for hy0, hy1, hz0, hz1 in H:
            door = kind == 'b' and hy0 < 0 < hy1
            P.append(('wood.001' if door else 'ink', (GB, hy0, hz0), (-0.20, hy1, hz1), 'z' if door else None))
            P.append(('stone.001', (-0.20, hy0 - 0.08, hz0 - 0.12), (0.10, hy1 + 0.08, hz0), None))        # sill
            P.append(('stone.001', (-0.20, hy0 - 0.10, hz1), (0.08, hy1 + 0.10, hz1 + 0.20), None))        # lintel
            if not door: P.append(('stone.001', (-0.205, -0.03 + (hy0 + hy1) / 2, hz0), (-0.17, 0.03 + (hy0 + hy1) / 2, hz1), None))   # mullion
        if kind == 'b':   # hoist: a beam out over the door with an iron hook and a rope; ledged plank leaves
            P += [('wood', (-0.40, -0.09, 4.20), (1.05, 0.09, 4.40), 'x'),
                  ('wood', (0.0, -0.06, 3.95), (0.10, 0.06, 4.20), 'z'),                                         # a bracket under its root
                  ('steel', (0.88, -0.04, 3.70), (0.94, 0.04, 4.20), None), ('steel', (0.84, -0.06, 3.62), (0.98, 0.06, 3.70), None),
                  ('wood.001', (-0.205, -0.46, 2.70), (-0.17, 0.46, 2.78), 'x'), ('wood.001', (-0.205, -0.46, 3.40), (-0.17, 0.46, 3.48), 'x'),
                  ('wood.001', (-0.205, -0.02, 2.30), (-0.17, 0.02, 3.90), 'z')]
        apex = max(t for _, _, t in allc) + 0.12
        if kind == 'a':   # ball finial on a plinth
            P += [('stone.001', (GB - 0.04, -0.22, apex), (0.04, 0.22, apex + 0.18), None),
                  ('stone.001', (-0.21, -0.11, apex + 0.18), (-0.09, 0.11, apex + 0.40), None),
                  ('pxy', 'stone.001', [(-0.15 + 0.17 * math.cos(a * math.pi / 4), 0.17 * math.sin(a * math.pi / 4)) for a in range(8)], apex + 0.40, apex + 0.72),
                  ('stone.001', (-0.18, -0.03, apex + 0.72), (-0.12, 0.03, apex + 0.92), None)]
        if kind == 'c':   # small ball finials on the tier corners and a taller one on the pediment
            for sg in (1, -1):
                for yy, zz in ((t1, H1), (yn + 0.08, H2)):
                    P.append(('pxy', 'stone.001', [(-0.15 + 0.12 * math.cos(a * math.pi / 4), sg * yy + 0.12 * math.sin(a * math.pi / 4)) for a in range(8)], zz + 0.12, zz + 0.40))
            P += [('stone.001', (-0.21, -0.11, apex), (-0.09, 0.11, apex + 0.22), None),
                  ('pxy', 'stone.001', [(-0.15 + 0.16 * math.cos(a * math.pi / 4), 0.16 * math.sin(a * math.pi / 4)) for a in range(8)], apex + 0.22, apex + 0.52)]
        # the roof's last 1.25: both slopes from -1.25 into the gable's back face, eave courses, ridge cap, rafter tails
        poly = [(ye, under(ye)), (0, under(0)), (0, under(0) + TS), (ye, under(ye) + TS)]
        P += [('ext', 'roof', poly, -1.25, GB + 0.05, None, (False, False)),
              ('ext', 'roof', [(-y, z) for y, z in poly][::-1], -1.25, GB + 0.05, None, (False, False)),
              ('ext', 'roof', [(ye, under(ye) + TS), (ye - 0.30, under(ye - 0.30) + TS), (ye - 0.30, under(ye - 0.30) + TS + 0.04), (ye + 0.02, under(ye) + TS + 0.04)], -1.25, GB + 0.05, None, (False, False)),
              ('ext', 'roof', [(-ye, under(ye) + TS), (-ye - 0.02, under(ye) + TS + 0.04), (-ye + 0.30, under(ye - 0.30) + TS + 0.04), (-ye + 0.30, under(ye - 0.30) + TS)], -1.25, GB + 0.05, None, (False, False)),
              ('ext', 'roof', [(0, under(0) + TS + 0.12), (0.17, under(0) + TS - 0.05), (0, under(0) + TS - 0.20), (-0.17, under(0) + TS - 0.05)], -1.25, GB + 0.05, 0, (False, False))]
        for cx in (-1.0, -0.5):
            for sgn in (1, -1):
                y0, y1 = D2 - 0.30, ye - 0.06
                q = [(y0, under(y0)), (y1, under(y1)), (y1, under(y1) - 0.12), (y0, under(y0) - 0.12)]
                if sgn < 0: q = [(-y, z) for y, z in q][::-1]
                P.append(('ext', 'wood', q, cx - 0.045, cx + 0.045, 3))
        return P, round(apex + (0.92 if kind == 'a' else 0.52 if kind == 'c' else 0.0), 3)
    for nm, span, kind, n in (('gable_stepped_s100_a', 10.0, 'a', 6), ('gable_stepped_s100_b', 10.0, 'b', 6),
                              ('gable_stepped_s100_c', 10.0, 'c', 6), ('gable_stepped_s75_a', 7.5, 'a', 5)):
        parts, top = stepped_gable(span, kind, n)
        META['pieces'][nm]['height'] = top             # top of the finial (b: the apex coping) above the wall-top plane
        pieces.append(piece(nm, parts, u_off=END_U))
    # Barn doorway: two bays (5.0) in one piece, origin on the join between them; an opening 3.0 wide
    # and 2.8 high from the ground (carts; 3.2 before kit 1.0), jamb posts, a heavy lintel, boards or plaster above.
    pieces.append(piece('wall_barn_doorway_a', [
        ('stone.001', (-2.5, -0.30, 0.00), (-1.5, 0.20, 0.42), None), ('stone.001', (-2.5, -0.30, 0.42), (-1.5, 0.26, 0.48), None),
        ('stone.001', (1.5, -0.30, 0.00), (2.5, 0.20, 0.42), None), ('stone.001', (1.5, -0.30, 0.42), (2.5, 0.26, 0.48), None),
        ('bone', (-2.5, -0.30, 0.48), (-1.5, 0.0, HG - 0.04), None), ('bone', (1.5, -0.30, 0.48), (2.5, 0.0, HG - 0.04), None),
        ('bone', (-1.5, -0.30, 3.00), (1.5, 0.0, HG - 0.04), None),
        ('wood', (-2.5, T0, 0.45), (-1.5, T1, 0.65), 'x'), ('wood', (1.5, T0, 0.45), (2.5, T1, 0.65), 'x'),          # sole plates
        ('wood', (-2.5, T0, 0.65), (-2.4, T1, PT), 'z'), ('wood', (2.4, T0, 0.65), (2.5, T1, PT), 'z'),              # half-posts at the ends
        ('wood', (-1.72, T0, 0.0), (-1.50, T1 + 0.04, 3.00), 'z'), ('wood', (1.50, T0, 0.0), (1.72, T1 + 0.04, 3.00), 'z'),   # jamb posts
        ('wood', (-1.85, T0, 2.80), (1.85, 0.22, 3.02), 'x'),                                                         # lintel
        ('beam', 'wood', (-2.30, 2.10), (-1.80, 2.80), 0.13, (T0, 0.12)), ('beam', 'wood', (2.30, 2.10), (1.80, 2.80), 0.13, (T0, 0.12)),
        ('wood', (-1.5, T0, 1.30), (-2.4, T1, 1.50), 'x') if False else ('wood', (-2.4, T0, 1.30), (-1.72, T1, 1.50), 'x'),
        ('wood', (1.72, T0, 1.30), (2.4, T1, 1.50), 'x'),
        ('wood', (-2.5, -0.31, PT), (2.5, 0.20, HG), 'x'),                                                            # top plate
        ('ink', (-1.5, -0.95, 0.0), (1.5, -0.90, 2.80), None),                                                        # dark inside
    ]))
    # A passage (a pend, an inn's carriage arch): the barn doorway with nothing inside, so the lane or yard
    # beyond shows through it instead of a black panel (CRITIQUE §5).
    pieces.append(piece('wall_passage_a', [
        ('stone.001', (-2.5, -0.30, 0.00), (-1.5, 0.20, 0.42), None), ('stone.001', (-2.5, -0.30, 0.42), (-1.5, 0.26, 0.48), None),
        ('stone.001', (1.5, -0.30, 0.00), (2.5, 0.20, 0.42), None), ('stone.001', (1.5, -0.30, 0.42), (2.5, 0.26, 0.48), None),
        ('bone', (-2.5, -0.30, 0.48), (-1.5, 0.0, HG - 0.04), None), ('bone', (1.5, -0.30, 0.48), (2.5, 0.0, HG - 0.04), None),
        ('bone', (-1.5, -0.30, 3.00), (1.5, 0.0, HG - 0.04), None),
        ('wood', (-2.5, T0, 0.45), (-1.5, T1, 0.65), 'x'), ('wood', (1.5, T0, 0.45), (2.5, T1, 0.65), 'x'),          # sole plates
        ('wood', (-2.5, T0, 0.65), (-2.4, T1, PT), 'z'), ('wood', (2.4, T0, 0.65), (2.5, T1, PT), 'z'),              # half-posts at the ends
        ('wood', (-1.72, T0, 0.0), (-1.50, T1 + 0.04, 3.00), 'z'), ('wood', (1.50, T0, 0.0), (1.72, T1 + 0.04, 3.00), 'z'),   # jamb posts
        ('wood', (-1.85, T0, 2.80), (1.85, 0.22, 3.02), 'x'),                                                         # lintel
        ('beam', 'wood', (-2.30, 2.10), (-1.80, 2.80), 0.13, (T0, 0.12)), ('beam', 'wood', (2.30, 2.10), (1.80, 2.80), 0.13, (T0, 0.12)),
        ('wood', (-1.5, T0, 1.30), (-2.4, T1, 1.50), 'x') if False else ('wood', (-2.4, T0, 1.30), (-1.72, T1, 1.50), 'x'),
        ('wood', (1.72, T0, 1.30), (2.4, T1, 1.50), 'x'),
        ('wood', (-2.5, -0.31, PT), (2.5, 0.20, HG), 'x'),                                                            # top plate
    ]))
    # Lean-to bay closed by boards round a stable door 1.2 x 2.2 (origin as leanto_bay_a; the hole's
    # bottom centre is on the front at (0, 2.40, 0)).
    pieces.append(piece('leanto_bay_door_a', [
        ('wood', (-1.25, 2.30, 0.0), (-1.15, 2.50, 2.20), 'z'), ('wood', (1.15, 2.30, 0.0), (1.25, 2.50, 2.20), 'z'),
        ('wood', (-1.25, 2.28, 2.20), (1.25, 2.52, 2.38), 'x'),
        ('wood.001', (-1.15, 2.36, 0.0), (-0.68, 2.44, 2.20), 'z'), ('wood.001', (0.68, 2.36, 0.0), (1.15, 2.44, 2.20), 'z'),
        ('wood', (-0.68, 2.30, 0.0), (-0.60, 2.50, 2.20), 'z'), ('wood', (0.60, 2.30, 0.0), (0.68, 2.50, 2.20), 'z'),   # door frame
        ('ext', 'roof', [(-0.10, HG - 0.43), (2.85, 2.22), (2.85, 2.40), (-0.10, HG - 0.25)], -1.25, 1.25, None, (False, False)),
        ('ext', 'roof', [(-0.10, HG - 0.32), (0.30, HG - 0.32), (0.30, HG - 0.20), (-0.10, HG - 0.20)], -1.25, 1.25, 0, (False, False)),
        ('ink', (-0.60, 1.20, 0.0), (0.60, 1.25, 2.20), None),
    ]))

    # ================================================================ extensions that break the box
    TSx = 0.16 / math.cos(math.radians(45))             # porch and dormer gables are 45° (small roofs)
    TSm = 0.16 / math.cos(math.radians(PITCH))          # a main roof slab, measured vertically
    # ---- Gabled porch over a door. Origin: the wall's outer face at ground, centred on the
    # door. Two posts on a stone floor carry side plates and a front tie beam with knee braces;
    # a small 45° gable roof runs out from the wall (ridge perpendicular to it), with a plaster
    # tympanum, king post and barge boards on its front.
    PD = 0.30                                                    # porch 0.30 lower than before kit 1.0, under the 3.30 eave
    hp = lambda ax: 2.81 - PD + (1.05 - abs(ax))                      # porch roof underside at x
    porch = [
        ('stone.001', (-1.05, 0.30, 0.0), (1.05, 1.70, 0.20), None),            # floor
        ('wood', (-0.93, 1.42, 0.20), (-0.77, 1.58, 2.75 - PD), 'z'), ('wood', (0.77, 1.42, 0.20), (0.93, 1.58, 2.75 - PD), 'z'),   # posts
        ('wood', (-0.95, 0.14, 2.75 - PD), (-0.75, 1.62, 2.93 - PD), 'y'), ('wood', (0.75, 0.14, 2.75 - PD), (0.95, 1.62, 2.93 - PD), 'y'),   # side plates
        ('wood', (-1.00, 1.40, 2.75 - PD), (1.00, 1.60, 2.93 - PD), 'x'),       # front tie beam
        ('beam', 'wood', (-0.77, 2.30 - PD), (-0.42, 2.75 - PD), 0.10, (1.44, 1.56)),     # knee braces
        ('beam', 'wood', (0.77, 2.30 - PD), (0.42, 2.75 - PD), 0.10, (1.44, 1.56)),
        ('pxz', 'roof', [(-1.20, hp(1.20)), (0, hp(0)), (0, hp(0) + TSx), (-1.20, hp(1.20) + TSx)], -0.05, 1.82, 4),
        ('pxz', 'roof', [(1.20, hp(1.20)), (1.20, hp(1.20) + TSx), (0, hp(0) + TSx), (0, hp(0))], -0.05, 1.82, 4),
        ('roof', (-0.12, -0.05, hp(0) + TSx - 0.06), (0.12, 1.86, hp(0) + TSx + 0.10), None),           # ridge cap
        ('pxz', 'bone', [(-0.90, 2.93 - PD), (0.90, 2.93 - PD), (0, 3.74 - PD)], 1.44, 1.56, 0),        # tympanum
        ('wood', (-0.07, 1.56, 2.93 - PD), (0.07, 1.64, 3.76 - PD), 'z'),                               # king post
        ('pxz', 'wood', [(-1.22, hp(1.22) - 0.08), (0, hp(0) - 0.08), (0, hp(0) + TSx + 0.05), (-1.22, hp(1.22) + TSx + 0.05)], 1.82, 1.88, 1),   # barge boards
        ('pxz', 'wood', [(1.22, hp(1.22) - 0.08), (1.22, hp(1.22) + TSx + 0.05), (0, hp(0) + TSx + 0.05), (0, hp(0) - 0.08)], 1.82, 1.88, 1),
    ]
    pieces.append(piece('porch_gable_a', porch))

    # ---- Stone porch (request porch_stone_a): the keeper's cottage porch, a small gabled porch of
    # granite rubble with a round-arched opening, its 45° roof the house's roof role (slate in stone_slate). Built on
    # the rubble set (rub_face, rim, granite 'stone.216'): side walls and a front gable 0.30 thick, 2.5 x 1.8 on the
    # ground, granite quoins up both front corners, a ring of granite voussoirs round the arch on granite jambs, a
    # granite threshold and kneelers. Its eaves stand at 1.62 and its ridge at 3.20, under the cottage's 3.30 eave.
    # The opening is dark: an ink lining 0.36 back from the face, so it reads as a doorway from every yaw. It
    # carries its own entrance, so it stands in front of a plain rubble bay (wall_rubble_a), not the door slices
    # (whose 2.75 door head would clash with its roof). Origin: the host wall's outer face at ground, bay centre.
    PSW, PSD, PSZ = 1.25, 1.80, 2.87                              # half width, depth (front face), roof underside at the ridge
    hq = lambda ax: PSZ - abs(ax)                                  # roof underside at x (45°)
    PSE = hq(PSW)                                                  # eave on the outer wall face, 1.62
    AR, AO, AS = 0.45, 0.67, 1.50                                  # arch: opening radius, voussoir outer radius, springing
    arc = lambda r, x: AS + math.sqrt(max(0.0, r * r - x * x))
    ps = []
    for sg in (-1, 1):                                             # side walls, up into the roof slab
        a, c = (min(sg * (PSW - 0.30), sg * PSW), max(sg * (PSW - 0.30), sg * PSW))
        ps.append(('stone', (a, 0.0, 0.0), (c, PSD - 0.30, PSE + 0.12), None))
    for i in range(25):                                            # front gable in 0.10 columns, the arch cut out
        x0, x1 = -PSW + i * 0.10, -PSW + (i + 1) * 0.10
        xi = min(abs(x0), abs(x1)) if x0 * x1 > 0 else 0.0
        xo = max(abs(x0), abs(x1))
        top = min(hq(xi), hq(xo) + 0.18)
        if xo <= AR + 1e-6: ps.append(('stone', (x0, PSD - 0.30, arc(AO, xo) - 0.04), (x1, PSD, top), None))
        else: ps.append(('stone', (x0, PSD - 0.30, 0.0), (x1, PSD, top), None))
    n = 7                                                          # voussoirs: 7 stones, joints showing the ink behind
    for k in range(n):
        t0, t1 = math.pi * k / n + 0.035, math.pi * (k + 1) / n - 0.035
        q = [(AR * math.cos(t0), AS + AR * math.sin(t0)), (AO * math.cos(t0), AS + AO * math.sin(t0)),
             (AO * math.cos(t1), AS + AO * math.sin(t1)), (AR * math.cos(t1), AS + AR * math.sin(t1))]
        ps.append(('pxz', GR, list(reversed(q)), PSD - 0.30, PSD + 0.05, 1))
        t0, t1 = math.pi * k / n, math.pi * (k + 1) / n
        q = [(AR * math.cos(t0), AS + AR * math.sin(t0)), ((AO + 0.03) * math.cos(t0), AS + (AO + 0.03) * math.sin(t0)),
             ((AO + 0.03) * math.cos(t1), AS + (AO + 0.03) * math.sin(t1)), (AR * math.cos(t1), AS + AR * math.sin(t1))]
        ps.append(('pxz', 'ink', list(reversed(q)), PSD + 0.005, PSD + 0.02, 1))
    for sg in (-1, 1):                                             # jamb stones, alternating long and short
        for z0, z1, l in ((0.10, 0.52, 0.30), (0.54, 0.96, 0.20), (0.98, 1.48, 0.30)):
            a, b = (AR - 0.01, AR + l) if sg > 0 else (-AR - l, -AR + 0.01)
            ps += rim((GR, (a, PSD - 0.30, z0), (b, PSD + 0.04, z1), None), 1, PSD)
        for z0, z1, l in ((0.0, 0.40, 0.50), (0.42, 0.80, 0.30), (0.82, 1.22, 0.50), (1.24, PSE, 0.30)):   # quoins
            xa, xb = (PSW - l, PSW + 0.05) if sg > 0 else (-PSW - 0.05, -PSW + l)
            ps += rim((GR, (xa, PSD - 0.05, z0), (xb, PSD + 0.05, z1), None), 1, PSD, (0, -PSW, PSW))
            xa, xb = (PSW - 0.05, PSW + 0.05) if sg > 0 else (-PSW - 0.05, -PSW + 0.05)
            ps += rim((GR, (xa, PSD - (0.80 - l), z0), (xb, PSD + 0.05, z1), None), 0, sg * PSW, (1, 0.0, PSD))
        xa, xb = (PSW - 0.28, PSW + 0.07) if sg > 0 else (-PSW - 0.07, -PSW + 0.28)
        ps += rim((GR, (xa, PSD - 0.30, PSE - 0.02), (xb, PSD + 0.07, PSE + 0.20), None), 1, PSD)        # kneeler
    ps += [(GR, (-AR - 0.10, PSD - 0.42, 0.0), (AR + 0.10, PSD + 0.16, 0.10), None),                    # threshold
           ('ink', (-AR - 0.05, PSD - 0.40, 0.10), (AR + 0.05, PSD - 0.36, AS + AR + 0.05), None)]       # dark inside
    # face stones: footing and proud rubble on the front (round the arch) and on both side walls
    for p in rub_face(-PSW + 0.28, PSW - 0.28, 1921, holes=[(-AO, AO, 0.0, AS + AO)]):
        lo, hi = p[1], p[2]
        if hi[2] > hq(max(abs(lo[0]), abs(hi[0]))) - 0.10: continue
        ps.append((p[0], (lo[0], lo[1] + PSD, lo[2]), (hi[0], hi[1] + PSD, hi[2]), None))
    for sg, seed in ((-1, 1922), (1, 1923)):
        for p in rub_face(0.05, PSD - 0.55, seed):
            lo, hi = p[1], p[2]
            if hi[2] > PSE - 0.06: continue
            xa, xb = (PSW + lo[1], PSW + hi[1]) if sg > 0 else (-PSW - hi[1], -PSW - lo[1])
            ps.append((p[0], (xa, lo[0], lo[2]), (xb, hi[0], hi[2]), None))
    RO = PSW + 0.12                                                # roof: the slates oversail the stone
    ps += [('pxz', 'roof', [(-RO, hq(RO)), (0, hq(0)), (0, hq(0) + TSx), (-RO, hq(RO) + TSx)], -0.05, PSD + 0.12, 4),
           ('pxz', 'roof', [(RO, hq(RO)), (RO, hq(RO) + TSx), (0, hq(0) + TSx), (0, hq(0))], -0.05, PSD + 0.12, 4),
           ('roof', (-0.12, -0.05, hq(0) + TSx - 0.06), (0.12, PSD + 0.15, hq(0) + TSx + 0.10), None)]    # ridge cap
    pieces.append(piece('porch_stone_a', ps))

    # ---- Rubble porch with a coped gable (request porch_rubble_a): the croft's
    # front porch over a rubble door bay (wall_rubble_door_l/m/r). Rubble side walls and front gable 0.30 thick, 2.5
    # wide and 2.0 deep, a steep 50° slate roof (role roof) whose ridge runs back from the face and slides under the
    # main 40° roof's eave. The front gable is carried up past the slates as a coped parapet: granite coping stones
    # stepping up both rakes from kneelers at the feet to a small apex stone, the pale rim that outlines the gable in
    # the reference. A round-headed doorway (granite voussoirs on alternating jambs, dark inside), granite quoins
    # up the front corners, a granite step out front and a flagged floor at the house door's step level inside.
    # Origin: the host wall's outer face at ground, the door bay's centre (as porch_stone_a).
    PRW, PRD, PRT = 1.25, 2.00, 3.10                              # half width, depth (front face), slate top at the ridge
    tnr = math.tan(math.radians(50)); TSr = 0.16 / math.cos(math.radians(50))
    rtop = lambda ax: PRT - abs(ax) * tnr                         # slate top surface at x
    rund = lambda ax: rtop(ax) - TSr                              # slate underside
    cz = lambda ax: rtop(ax) + 0.10                               # coping underside: the parapet stands proud of the slates
    CH = 0.20 / math.cos(math.radians(50))                        # coping thickness, measured vertically
    pr = []
    for sg in (-1, 1):                                            # side walls, their tops following the roof's underside
        a, c = 0.95, 1.25
        pr.append(('pxz', 'stone', [(sg * a, 0.0), (sg * c, 0.0), (sg * c, rund(c) + 0.03), (sg * a, rund(a) + 0.03)][::sg], 0.0, PRD - 0.30, 1))
    for i in range(25):                                           # front gable in 0.10 columns up under the coping, the arch cut out
        x0, x1 = -PRW + i * 0.10, -PRW + (i + 1) * 0.10
        xo = max(abs(x0), abs(x1)); top = cz(xo) + 0.06
        if xo <= AR + 1e-6: pr.append(('stone', (x0, PRD - 0.30, arc(AO, xo) - 0.04), (x1, PRD, top), None))
        else: pr.append(('stone', (x0, PRD - 0.30, 0.0), (x1, PRD, top), None))
    for k in range(n):                                            # voussoirs, as porch_stone_a's
        t0, t1 = math.pi * k / n + 0.035, math.pi * (k + 1) / n - 0.035
        q = [(AR * math.cos(t0), AS + AR * math.sin(t0)), (AO * math.cos(t0), AS + AO * math.sin(t0)),
             (AO * math.cos(t1), AS + AO * math.sin(t1)), (AR * math.cos(t1), AS + AR * math.sin(t1))]
        pr.append(('pxz', GR, list(reversed(q)), PRD - 0.30, PRD + 0.05, 1))
        t0, t1 = math.pi * k / n, math.pi * (k + 1) / n
        q = [(AR * math.cos(t0), AS + AR * math.sin(t0)), ((AO + 0.03) * math.cos(t0), AS + (AO + 0.03) * math.sin(t0)),
             ((AO + 0.03) * math.cos(t1), AS + (AO + 0.03) * math.sin(t1)), (AR * math.cos(t1), AS + AR * math.sin(t1))]
        pr.append(('pxz', 'ink', list(reversed(q)), PRD + 0.005, PRD + 0.02, 1))
    KZ = 1.50                                                     # kneelers' bed
    for sg in (-1, 1):
        for z0, z1, l in ((0.16, 0.56, 0.30), (0.58, 0.98, 0.20), (1.00, 1.48, 0.30)):             # jamb stones
            a, b = (AR - 0.01, AR + l) if sg > 0 else (-AR - l, -AR + 0.01)
            pr += rim((GR, (a, PRD - 0.30, z0), (b, PRD + 0.04, z1), None), 1, PRD)
        for z0, z1, l in ((0.0, 0.40, 0.50), (0.42, 0.80, 0.30), (0.82, 1.20, 0.50), (1.22, KZ - 0.02, 0.30)):   # quoins
            xa, xb = (PRW - l, PRW + 0.05) if sg > 0 else (-PRW - 0.05, -PRW + l)
            pr += rim((GR, (xa, PRD - 0.05, z0), (xb, PRD + 0.05, z1), None), 1, PRD, (0, -PRW, PRW))
            xa, xb = (PRW - 0.05, PRW + 0.05) if sg > 0 else (-PRW - 0.05, -PRW + 0.05)
            pr += rim((GR, (xa, PRD - (0.80 - l), z0), (xb, PRD + 0.05, z1), None), 0, sg * PRW, (1, 0.0, PRD))
        # kneeler: a block at the gable's foot, its top the coping's start
        xa, xb = (PRW - 0.36, PRW + 0.07) if sg > 0 else (-PRW - 0.07, -PRW + 0.36)
        pr += rim((GR, (xa, PRD - 0.36, KZ), (xb, PRD + 0.06, cz(PRW - 0.36) + CH - 0.02), None), 1, PRD)
        # coping: three stones up each rake, joints a texel apart, each a parallelogram in the gable's plane
        xs = [PRW - 0.36, 0.86, 0.46, 0.10]
        for j in range(3):
            xa_, xb_ = xs[j] - (0.0 if j == 0 else 0.015), xs[j + 1] + 0.015
            if j == 2: xb_ = 0.10
            poly = [(xa_, cz(xa_)), (xb_, cz(xb_)), (xb_, cz(xb_) + CH), (xa_, cz(xa_) + CH)]
            poly = [(sg * x, z) for x, z in poly]
            pr.append(('pxz', GR, poly if sg < 0 else poly[::-1], PRD - 0.36, PRD + 0.07, 1))
            pr.append(('pxz', 'ink', [(sg * x, z) for x, z in ((xa_ + 0.015, cz(xa_ + 0.015) - 0.02), (xa_ - 0.012, cz(xa_ - 0.012) - 0.02),
                       (xa_ - 0.012, cz(xa_ - 0.012) + CH + 0.01), (xa_ + 0.015, cz(xa_ + 0.015) + CH + 0.01))][::(-1 if sg < 0 else 1)], PRD - 0.34, PRD + 0.04, 1)) if j else None
    pr = [p for p in pr if p is not None]
    for sg in (-1, 1):                                            # a dark joint under the coping on the face, so the rim reads off the rubble
        xa_, xb_ = PRW - 0.36, 0.0
        poly = [(sg * x, z) for x, z in ((xa_, cz(xa_) - 0.035), (xb_, cz(xb_) - 0.035), (xb_, cz(xb_) + 0.005), (xa_, cz(xa_) + 0.005))]
        pr.append(('pxz', 'ink', poly if sg < 0 else poly[::-1], PRD, PRD + 0.015, 1))
    # apex stone: a squat block with a pyramid cap astride the two rakes' last coping stones
    pr += [(GR, (-0.16, PRD - 0.38, cz(0.10)), (0.16, PRD + 0.06, cz(0.0) + CH + 0.04), None),
           ('pxz', GR, [(-0.17, cz(0.0) + CH + 0.04), (0.17, cz(0.0) + CH + 0.04), (0.0, cz(0.0) + CH + 0.14)][::-1], PRD - 0.36, PRD + 0.04, 1)]
    # floor and steps: flags inside at the door bay's step level, a threshold in the opening, a big step out front
    pr += [(GR, (-0.95, 0.30, 0.0), (0.95, PRD - 0.30, 0.14), None),
           (GR, (-AR - 0.06, PRD - 0.32, 0.0), (AR + 0.06, PRD + 0.02, 0.16), None),
           *rim((GR, (-0.70, PRD, 0.0), (0.70, PRD + 0.36, 0.10), None), 1, PRD + 0.36, (0, -0.73, 0.73)),
           ('ink', (-AR - 0.05, PRD - 0.40, 0.16), (AR + 0.05, PRD - 0.36, AS + AR + 0.05), None)]       # dark inside
    for p in rub_face(-PRW + 0.28, PRW - 0.28, 2081, holes=[(-AO, AO, 0.0, AS + AO)]):              # face stones
        lo, hi = p[1], p[2]
        if hi[2] > cz(max(abs(lo[0]), abs(hi[0]))) - 0.12: continue
        pr.append((p[0], (lo[0], lo[1] + PRD, lo[2]), (hi[0], hi[1] + PRD, hi[2]), None))
    for sg, seed in ((-1, 2082), (1, 2083)):
        for p in rub_face(0.05, PRD - 0.55, seed):
            lo, hi = p[1], p[2]
            if hi[2] > rund(PRW) - 0.10: continue
            xa, xb = (PRW + lo[1], PRW + hi[1]) if sg > 0 else (-PRW - hi[1], -PRW - lo[1])
            pr.append((p[0], (xa, lo[0], lo[2]), (xb, hi[0], hi[2]), None))
    RO = PRW + 0.12                                               # roof: slates oversail the side walls, stop behind the parapet
    pr += [('pxz', 'roof', [(-RO, rtop(RO) - TSr), (0, rund(0)), (0, rtop(0)), (-RO, rtop(RO))][::-1], -0.05, PRD - 0.30, 4),
           ('pxz', 'roof', [(RO, rtop(RO) - TSr), (RO, rtop(RO)), (0, rtop(0)), (0, rund(0))][::-1], -0.05, PRD - 0.30, 4),
           ('roof', (-0.10, -0.05, rtop(0) - 0.06), (0.10, PRD - 0.30, rtop(0) + 0.08), None)]        # ridge cap
    pieces.append(piece('porch_rubble_a', pr))

    # ---- Gable dormer for a 40° roof of this kit (LIFT 0.24, slab 0.16) of span 8.4 or more (kit 1.0: on the
    # s84 roof of a two-storey house; on s75 its ridge would stand above the main ridge).
    # Origin: the roof's wall line, i.e. the host wall's outer face at the wall-top height
    # (top of the top plates), centred on the dormer. Its front stands 1.0 behind the wall line
    # on the main slope; its cheeks and its own gable roof run back into the main roof, so the
    # main roof needs no cut. A real recessed window with a projecting sill.
    hd = lambda ax: 2.62 + (1.05 - abs(ax))                      # dormer roof underside at x
    dorm = [
        ('bone', (-0.85, -1.25, 1.20), (-0.36, -1.00, 2.70), None), ('bone', (0.36, -1.25, 1.20), (0.85, -1.00, 2.70), None),
        ('bone', (-0.36, -1.25, 1.20), (0.36, -1.00, 1.65), None), ('bone', (-0.36, -1.25, 2.40), (0.36, -1.00, 2.70), None),
        ('wood', (-0.95, -1.27, 1.20), (-0.81, -0.93, 2.84), 'z'), ('wood', (0.81, -1.27, 1.20), (0.95, -0.93, 2.84), 'z'),   # corner posts
        ('wood', (-0.95, -1.27, 2.70), (0.95, -0.93, 2.84), 'x'),                                                               # top plate
        ('wood', (-0.46, -1.12, 1.57), (0.46, -0.86, 1.65), 'x'),                                                               # sill
        ('wood', (-0.46, -1.10, 2.40), (0.46, -0.92, 2.50), 'x'),                                                               # lintel
        ('wood', (-0.42, -1.10, 1.65), (-0.36, -0.94, 2.40), 'z'), ('wood', (0.36, -1.10, 1.65), (0.42, -0.94, 2.40), 'z'),   # jambs
        ('ink', (-0.36, -1.22, 1.65), (0.36, -1.20, 2.40), None),                                                               # glass, recessed
        ('wood', (-0.025, -1.20, 1.65), (0.025, -1.14, 2.40), 'z'), ('wood', (-0.36, -1.20, 2.00), (0.36, -1.15, 2.05), 'x'),
        ('ext', 'bone', [(-1.00, 1.25), (-1.00, 2.70), (-2.70, 2.70)], -0.85, -0.75, 0),                                       # cheeks
        ('ext', 'bone', [(-1.00, 1.25), (-1.00, 2.70), (-2.70, 2.70)], 0.75, 0.85, 0),
        ('pxz', 'roof', [(-1.10, hd(1.10)), (0, hd(0)), (0, hd(0) + TSx), (-1.10, hd(1.10) + TSx)], -4.20, -0.75, 4),
        ('pxz', 'roof', [(1.10, hd(1.10)), (1.10, hd(1.10) + TSx), (0, hd(0) + TSx), (0, hd(0))], -4.20, -0.75, 4),
        ('roof', (-0.10, -3.60, hd(0) + TSx - 0.06), (0.10, -0.92, hd(0) + TSx + 0.08), None),                                 # ridge cap
        ('pxz', 'bone', [(-0.80, 2.84), (0.80, 2.84), (0, 3.55)], -1.25, -1.00, 0),                                            # gable plaster
        ('pxz', 'wood', [(-1.12, hd(1.12) - 0.08), (0, hd(0) - 0.08), (0, hd(0) + TSx + 0.05), (-1.12, hd(1.12) + TSx + 0.05)], -0.75, -0.69, 1),
        ('pxz', 'wood', [(1.12, hd(1.12) - 0.08), (1.12, hd(1.12) + TSx + 0.05), (0, hd(0) + TSx + 0.05), (0, hd(0) - 0.08)], -0.75, -0.69, 1),
    ]
    pieces.append(piece('dormer_gable_a', dorm))

    # ---- Gable dormers sized for other spans (request dormer_gable_s100_a, guild-district): the same build as
    # dormer_gable_a, made from numbers so each fits its host roof. F: the front's outer face this far behind the
    # wall line (same origin as dormer_gable_a); hw: half width to the cheeks' outer faces; zt: top of the top
    # plate; win: (half width, sill, head) of the window, two lights when wide; door: a loading door and a hoist
    # beam in place of the window. Its walls start in the main slab, its roof runs back until the main roof
    # covers the ridge, so the main roof needs no cut; the ridge stays below the host's apex.
    TOPM = lambda d: ROOF_LIFT + d * TPR + TSm                    # main roof's top surface at d inside the wall line
    def gable_dormer(F, hw, zt, win, door=False):
        y = lambda d: -F + d                                     # d: + out of the front face, - into the roof
        zb = round(TOPM(F) - 0.09, 2)                             # walls start inside the main slab
        zp = zt - 0.14                                            # top plate underside
        hd = lambda ax: zt - 0.12 + (hw + 0.10 - abs(ax))         # dormer roof underside at x
        ridge = hd(0) + TSx
        R = round((ridge - TOPM(0)) / TPR + 0.10, 2)              # roof runs back until the main roof covers its ridge
        Fb = round((zp - TOPM(0)) / TPR, 2)                       # cheeks end where the main roof meets the top plate
        wx, ws, wt = win
        P = [
            ('bone', (-hw, y(-0.25), zb), (-wx, y(0), zp), None), ('bone', (wx, y(-0.25), zb), (hw, y(0), zp), None),
            ('bone', (-wx, y(-0.25), zb), (wx, y(0), ws), None), ('bone', (-wx, y(-0.25), wt), (wx, y(0), zp), None),
            ('wood', (-hw - 0.10, y(-0.27), zb), (-hw + 0.04, y(0.07), zt), 'z'), ('wood', (hw - 0.04, y(-0.27), zb), (hw + 0.10, y(0.07), zt), 'z'),   # corner posts
            ('wood', (-hw - 0.10, y(-0.27), zp), (hw + 0.10, y(0.07), zt), 'x'),                                   # top plate
            ('wood', (-wx - 0.10, y(-0.10), wt), (wx + 0.10, y(0.08), wt + 0.10), 'x'),                            # lintel
            ('wood', (-wx - 0.06, y(-0.10), ws), (-wx, y(0.06), wt), 'z'), ('wood', (wx, y(-0.10), ws), (wx + 0.06, y(0.06), wt), 'z'),   # jambs
            ('ext', 'bone', [(y(0), zb + 0.05), (y(0), zp), (-Fb, zp)], -hw, -hw + 0.10, 0),                       # cheeks
            ('ext', 'bone', [(y(0), zb + 0.05), (y(0), zp), (-Fb, zp)], hw - 0.10, hw, 0),
            ('pxz', 'roof', [(-hw - 0.25, hd(hw + 0.25)), (0, hd(0)), (0, hd(0) + TSx), (-hw - 0.25, hd(hw + 0.25) + TSx)], -R, y(0.25), 4),
            ('pxz', 'roof', [(hw + 0.25, hd(hw + 0.25)), (hw + 0.25, hd(hw + 0.25) + TSx), (0, hd(0) + TSx), (0, hd(0))], -R, y(0.25), 4),
            ('roof', (-0.10, -R + 0.60, ridge - 0.06), (0.10, y(0.08), ridge + 0.08), None),                      # ridge cap
            ('pxz', 'bone', [(-hw + 0.05, zt), (hw - 0.05, zt), (0, zt + hw - 0.14)], y(-0.25), y(0), 0),          # gable plaster
            ('pxz', 'wood', [(-hw - 0.27, hd(hw + 0.27) - 0.08), (0, hd(0) - 0.08), (0, hd(0) + TSx + 0.05), (-hw - 0.27, hd(hw + 0.27) + TSx + 0.05)], y(0.25), y(0.31), 1),   # barge boards
            ('pxz', 'wood', [(hw + 0.27, hd(hw + 0.27) - 0.08), (hw + 0.27, hd(hw + 0.27) + TSx + 0.05), (0, hd(0) + TSx + 0.05), (0, hd(0) - 0.08)], y(0.25), y(0.31), 1),
        ]
        if not door:
            P += [('wood', (-wx - 0.10, y(-0.12), ws - 0.08), (wx + 0.10, y(0.14), ws), 'x'),                       # sill
                  ('ink', (-wx, y(-0.22), ws), (wx, y(-0.20), wt), None),                                           # glass, recessed
                  ('wood', (-wx, y(-0.20), (ws + wt) / 2 + 0.05), (wx, y(-0.15), (ws + wt) / 2 + 0.10), 'x')]       # transom
            P += [('wood', (-0.04, y(-0.20), ws), (0.04, y(-0.14), wt), 'z')] if wx > 0.36 else \
                 [('wood', (-0.025, y(-0.20), ws), (0.025, y(-0.14), wt), 'z')]                                    # mullion (two lights) or glazing bar
        else:
            P += [('wood', (-wx - 0.10, y(-0.12), ws - 0.06), (wx + 0.10, y(0.12), ws), 'x'),                       # threshold
                  ('wood.001', (-wx, y(-0.18), ws), (-0.01, y(-0.10), wt), 'z'), ('wood.001', (0.01, y(-0.18), ws), (wx, y(-0.10), wt), 'z'),   # two plank leaves
                  ('wood', (-wx, y(-0.10), ws + 0.25), (wx, y(-0.06), ws + 0.33), 'x'), ('wood', (-wx, y(-0.10), wt - 0.33), (wx, y(-0.06), wt - 0.25), 'x'),   # ledges
                  ('ink', (-0.012, y(-0.18), ws), (0.012, y(-0.09), wt), None)]                                     # the leaves' meeting line
            zh = zp + 0.28                                                                                          # hoist beam out of the gable,
            P += [('wood', (-0.10, y(-1.60), zh), (0.10, y(1.70), zh + 0.22), 'y'),                              # its end past the main eave
                  ('beam_y', 'wood', (y(0.0), zh - 0.50), (y(0.55), zh), 0.10, (-0.05, 0.05)),                       # a brace under it
                  ('wood', (-0.09, y(1.48), zh - 0.20), (0.09, y(1.66), zh), None),                                 # pulley block
                  ('steel', (-0.035, y(1.54), ws + 0.10), (0.035, y(1.61), zh - 0.20), None),                       # rope
                  ('wood.001', (-0.22, y(1.35), ws - 0.36), (0.22, y(1.79), ws + 0.08), 'z'),                       # a crate on the hook
                  ('wood', (-0.23, y(1.34), ws - 0.04), (0.23, y(1.80), ws + 0.02), 'x'),                           # its band
                  ('steel', (-0.08, y(1.50), ws + 0.08), (0.08, y(1.65), ws + 0.14), None)]                         # hook
        return P
    pieces.append(piece('dormer_gable_s100_a', gable_dormer(1.00, 0.85, 3.09, (0.44, 1.65, 2.65))))
    pieces.append(piece('dormer_gable_s75_a', gable_dormer(0.80, 0.70, 2.34, (0.30, 1.35, 1.95))))
    pieces.append(piece('dormer_hoist_a', gable_dormer(1.00, 0.85, 3.09, (0.42, 1.35, 2.75), door=True)))

    # ---- Gable-end chimney: an outside stack against an end wall, from the ground to 0.75
    # above the ridge. Origin: the end wall's outer face at ground, centred. A wide rubble base
    # with sloped dressed shoulders, a narrower stack through the verge, an oversailing band,
    # a cap slab and two pots. One piece per house height (and jetty: the s84 stack stands 0.45
    # further out so it clears the jettied upper wall).
    def gable_chimney(htop, off):
        c = [('stone.001', (-0.90, 0.0, 0.0), (0.90, 0.90 + off, 0.42), None),
             ('stone.002', (-0.85, 0.0, 0.42), (0.85, 0.85 + off, 2.60), None),
             ('pxz', 'stone.001', [(-0.85, 2.60), (0.85, 2.60), (0.50, 3.30), (-0.50, 3.30)], 0.0, 0.85 + off, 0),
             ('stone.002', (-0.50, 0.05 + off, 3.30), (0.50, 0.80 + off, htop - 0.40), None),
             ('stone.001', (-0.58, -0.03 + off, htop - 0.40), (0.58, 0.88 + off, htop - 0.28), None),
             ('stone.002', (-0.50, 0.05 + off, htop - 0.28), (0.50, 0.80 + off, htop - 0.10), None),
             ('stone.001', (-0.60, -0.05 + off, htop - 0.10), (0.60, 0.90 + off, htop), None)]
        if off > 0: c.append(('stone.002', (-0.50, 0.0, 2.60), (0.50, off + 0.10, 3.30), None))   # back of the stack, behind the shoulders
        for px in (-0.22, 0.22):
            yc = 0.425 + off
            c += [('roof', (px - 0.10, yc - 0.10, htop), (px + 0.10, yc + 0.10, htop + 0.30), None),
                  ('roof', (px - 0.12, yc - 0.12, htop + 0.30), (px + 0.12, yc + 0.12, htop + 0.36), None),
                  ('ink', (px - 0.06, yc - 0.06, htop + 0.36), (px + 0.06, yc + 0.06, htop + 0.361), None)]
        return c
    pieces.append(piece('chimney_gable_s75_a', gable_chimney(CH75, 0.0)))
    pieces.append(piece('chimney_gable_s84_a', gable_chimney(CH84, 0.45)))

    # ---- Lean-to, one 2.5 bay against a host wall. Origin: the host wall's outer face at
    # ground, bay centre; it reaches 2.5 out. Half-posts at the bay edges pair with the next bay
    # like wall bays do; a low board front with a sill, a plate, and a single-slope roof from
    # HG - 0.3 at the wall down to 2.2 at the eave (about 13° since kit 1.0) with a flashing course along the wall.
    pieces.append(piece('leanto_bay_a', [
        ('wood', (-1.25, 2.30, 0.0), (-1.15, 2.50, 2.20), 'z'), ('wood', (1.15, 2.30, 0.0), (1.25, 2.50, 2.20), 'z'),
        ('wood', (-1.25, 2.28, 2.20), (1.25, 2.52, 2.38), 'x'),
        ('wood.001', (-1.15, 2.36, 0.0), (1.15, 2.44, 1.00), 'z'),
        ('wood', (-1.15, 2.32, 0.95), (1.15, 2.50, 1.02), 'x'),
        ('ext', 'roof', [(-0.10, HG - 0.43), (2.85, 2.22), (2.85, 2.40), (-0.10, HG - 0.25)], -1.25, 1.25, None, (False, False)),
        ('ext', 'roof', [(-0.10, HG - 0.32), (0.30, HG - 0.32), (0.30, HG - 0.20), (-0.10, HG - 0.20)], -1.25, 1.25, 0, (False, False)),   # flashing course
    ]))
    # Lean-to end: the boarded side wall that closes a run of lean-to bays, with a corner post
    # and a verge board covering the roof's cut end. Origin: host wall face at ground, on the
    # run's end line.
    pieces.append(piece('leanto_end_a', [
        ('ext', 'wood.001', [(0.0, 0.0), (2.30, 0.0), (2.30, 2.20), (0.0, HG - 0.45)], -0.04, 0.04, 3),
        ('wood', (-0.08, 2.30, 0.0), (0.08, 2.50, 2.38), 'z'),
        ('ext', 'wood', [(-0.10, HG - 0.50), (2.88, 2.14), (2.88, 2.46), (-0.10, HG - 0.18)], -0.06, 0.06, 1),
    ]))

    # ---- External stair up to an upper-storey door. Origin: ground, directly below the
    # landing's wall edge on the UPPER wall's face plane (for a jettied house that is 0.45 in
    # front of the lower wall, which the stringers clear). Landing at the upper floor (HG + 0.40 = 3.70,
    # the top of the upper sole plate); the flight runs down along +X over 3.4 in 14 risers.
    HL = HG + JETTY_RISE + 0.20; NS = 12; R = HL / NS; G = 3.4 / NS
    st = [('wood.001', (-0.70, 0.16, HL - 0.10), (0.70, 1.25, HL), 'x'),                                  # landing boards
          ('wood', (-0.74, 0.14, HL - 0.30), (0.74, 1.29, HL - 0.10), 'x'),                                # landing beam
          ('wood', (-0.70, 1.10, 0.0), (-0.56, 1.24, HL - 0.30), 'z'), ('wood', (0.56, 1.10, 0.0), (0.70, 1.24, HL - 0.30), 'z'),   # posts
          ('wood', (-0.70, 1.18, HL), (0.70, 1.24, HL + 0.90), None) if False else ('wood', (-0.70, 1.17, HL + 0.86), (0.70, 1.25, HL + 0.94), 'x'),   # landing rail
          ('wood', (-0.70, 1.15, HL), (-0.60, 1.25, HL + 0.94), 'z')]
    for yy in ((0.20, 0.28), (1.10, 1.18)):                                                             # stringers
        st.append(('pxz', 'wood', [(0.70, HL + 0.02), (0.70 + 3.4 + 0.05, 0.12), (0.70 + 3.4 + 0.05, -0.02), (0.70, HL - 0.30)], yy[0], yy[1], 1))
    for i in range(1, NS):                                                                              # treads
        z = HL - i * R; x0 = 0.70 + (i - 1) * G
        st.append(('wood.001', (x0, 0.28, z - 0.05), (x0 + G + 0.03, 1.10, z), 'x'))
    st += [('pxz', 'wood', [(0.70, HL + 0.92), (0.70 + 3.4, 0.98), (0.70 + 3.4, 0.90), (0.70, HL + 0.84)], 1.16, 1.22, 1),   # handrail
           ('wood', (0.62, 1.13, HL), (0.74, 1.25, HL + 0.96), 'z'), ('wood', (0.70 + 3.4 - 0.08, 1.13, 0.0), (0.70 + 3.4 + 0.04, 1.25, 1.02), 'z')]
    pieces.append(piece('stair_ext_wood_a', st))
    # Upper-storey door: a framed plank door for a solid upper bay (fits infill_plaster_u__solid
    # with wall_frame_post_u), reached by the external stair. Origin: the upper bay's origin.
    pieces.append(piece('door_upper_a', [
        ('wood', (-0.58, -0.02, 0.20), (-0.44, 0.16, 2.30), 'z'), ('wood', (0.44, -0.02, 0.20), (0.58, 0.16, 2.30), 'z'),
        ('wood', (-0.62, -0.02, 2.30), (0.62, 0.18, 2.46), 'x'),
        ('wood.001', (-0.44, -0.02, 0.20), (0.44, 0.05, 2.30), 'z'),
        ('wood.001', (-0.40, 0.05, 0.55), (0.40, 0.08, 0.65), 'x'), ('wood.001', (-0.40, 0.05, 1.85), (0.40, 0.08, 1.95), 'x'),
        ('steel', (0.30, 0.05, 1.20), (0.36, 0.11, 1.28), None),
    ]))
    # ================================================================ balconies (request balcony_u_a, town-reference)
    # A balcony in front of door_upper_a, so a front has a place people stand above the street. Origin: the upper
    # bay's origin (bottom centre of the upper wall's outer face, at the upper floor), like the door it serves.
    # Timber: a plank deck 2.2 x 0.9 on the door role (planks) at the door's threshold, carried by three joists out
    # of the sole plate and two raking brackets, a rail 1.1 above the deck with sawn balusters 0.12 wide, 0.30 apart
    # (as edge_retain_balustrade_a), posts at the front corners. The brackets run back to y -0.50: in a flush front
    # that end is buried in the wall below; under a jetty (0.45) it reaches the lower wall's face.
    BD0, BD1, BX = 0.16, 1.06, 1.10                   # deck back (into the sole plate), deck front, half width
    BT = 0.21                                         # deck top: 1 cm over the sole plate and the door's sill
    BR = BT + 1.10                                    # rail top
    def bal_run_x(y0, y1, x0, x1, z0, z1, mat='wood'):
        n = int((x1 - x0 - 0.12) / 0.30)
        x_ = lambda i: (x0 + x1) / 2 + (i - (n - 1) / 2) * 0.30
        return [(mat, (x_(i) - 0.06, y0, z0), (x_(i) + 0.06, y1, z1), 'z') for i in range(n)]
    def bal_run_y(x0, x1, y0, y1, z0, z1, mat='wood'):
        n = int((y1 - y0 - 0.12) / 0.30)
        y_ = lambda i: (y0 + y1) / 2 + (i - (n - 1) / 2) * 0.30
        return [(mat, (x0, y_(i) - 0.06, z0), (x1, y_(i) + 0.06, z1), 'z') for i in range(n)]
    bal = [('wood.001', (-BX, BD0, BT - 0.08), (BX, BD1, BT), 'y'),                       # deck planks, run out from the wall
           ('wood', (-BX - 0.02, BD1, BT - 0.16), (BX + 0.02, BD1 + 0.08, BT + 0.02), 'x')]   # rim board, its top a lit edge
    for jx in (-0.95, 0.0, 0.95):                                                       # joists out of the sole plate
        bal.append(('wood', (jx - 0.07, 0.0, BT - 0.22), (jx + 0.07, BD1, BT - 0.08), 'y'))
    for jx in (-0.95, 0.95):                                                            # raking brackets under the outer joists
        bal.append(('beam_y', 'wood', (-0.50, -1.10), (BD1 - 0.12, BT - 0.20), 0.13, (jx - 0.065, jx + 0.065)))
    PY0, PY1 = BD1 - 0.04, BD1 + 0.08                                                   # the front rail's line
    bal += [('wood', (-BX - 0.02, PY0, BT), (-BX + 0.12, PY1, BR + 0.06), 'z'),          # corner posts, a little over the rail
            ('wood', (BX - 0.12, PY0, BT), (BX + 0.02, PY1, BR + 0.06), 'z'),
            ('wood', (-BX + 0.12, PY0 - 0.02, BR - 0.10), (BX - 0.12, PY1 + 0.02, BR), 'x'),      # front handrail
            ('wood', (-BX + 0.12, PY0, BT + 0.06), (BX - 0.12, PY1, BT + 0.14), 'x'),            # front bottom rail
            ('wood', (-BX - 0.02, BD0 + 0.04, BR - 0.10), (-BX + 0.12, PY0, BR), 'y'),           # side handrails, back to the wall
            ('wood', (BX - 0.12, BD0 + 0.04, BR - 0.10), (BX + 0.02, PY0, BR), 'y'),
            ('wood', (-BX - 0.02, BD0 + 0.04, BT + 0.06), (-BX + 0.10, PY0, BT + 0.14), 'y'),    # side bottom rails
            ('wood', (BX - 0.10, BD0 + 0.04, BT + 0.06), (BX + 0.02, PY0, BT + 0.14), 'y')]
    bal += bal_run_x(PY0 + 0.02, PY1 - 0.02, -BX + 0.12, BX - 0.12, BT + 0.14, BR - 0.10)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * (BX - 0.09), sx * (BX - 0.01)))
        bal += bal_run_y(x0, x1, BD0 + 0.04, PY0, BT + 0.14, BR - 0.10)
    pieces.append(piece('balcony_u_a', bal))
    # Stone: the same balcony for ashlar fronts (wall_ashlar_u_a), all dressed stone on the plinth role: a slab
    # 2.3 x 0.9 with a moulded front edge, on two corbels of three stepped courses; a plinth rail, balusters 0.12
    # with a wider middle, a heavy top rail and square end piers at the front corners. The deck top stands at 0.24,
    # 2 cm over the ashlar string course (0.22). The corbels run back into the wall below (flush, no jetty).
    ST = 0.24; SR = ST + 1.10; SX = 1.15; SF = 1.04
    sb = [('stone.001', (-SX, 0.10, ST - 0.18), (SX, SF, ST), None),                     # slab
          ('stone.001', (-SX - 0.03, SF - 0.10, ST - 0.24), (SX + 0.03, SF + 0.03, ST - 0.12), 'x')]   # moulded front edge
    for cx in (-0.80, 0.80):                                                            # corbels: three courses stepping out
        for (z0, z1, yo, hw) in ((-0.86, -0.58, 0.28, 0.13), (-0.58, -0.32, 0.58, 0.14), (-0.32, ST - 0.18, 0.88, 0.15)):
            sb.append(('stone.001', (cx - hw, -0.30, z0), (cx + hw, yo, z1), None))
    SY0, SY1 = SF - 0.30, SF - 0.08                                                     # the front rail's line
    sb += [('stone.001', (-SX, SY0 - 0.02, ST), (-SX + 0.24, SY1 + 0.02, SR + 0.04), 'z'),          # end piers
           ('stone.001', (SX - 0.24, SY0 - 0.02, ST), (SX, SY1 + 0.02, SR + 0.04), 'z'),
           ('stone.001', (-SX - 0.02, SY0 - 0.04, SR + 0.04), (-SX + 0.26, SY1 + 0.04, SR + 0.10), None),   # their caps
           ('stone.001', (SX - 0.26, SY0 - 0.04, SR + 0.04), (SX + 0.02, SY1 + 0.04, SR + 0.10), None),
           ('stone.001', (-SX + 0.24, SY0, ST), (SX - 0.24, SY1, ST + 0.10), 'x'),                         # plinth rail
           ('stone.001', (-SX + 0.24, SY0 - 0.02, SR - 0.12), (SX - 0.24, SY1 + 0.02, SR), 'x'),          # top rail
           ('stone.001', (-SX, 0.06, ST), (-SX + 0.20, SY0 - 0.02, ST + 0.10), 'y'),                       # side plinth rails
           ('stone.001', (SX - 0.20, 0.06, ST), (SX, SY0 - 0.02, ST + 0.10), 'y'),
           ('stone.001', (-SX, 0.06, SR - 0.12), (-SX + 0.20, SY0 - 0.02, SR), 'y'),                       # side top rails
           ('stone.001', (SX - 0.20, 0.06, SR - 0.12), (SX, SY0 - 0.02, SR), 'y')]
    def s_baluster(cx, cy, z0, z1, along):
        """A baluster 0.12 thick, swelling to 0.18 over its lower middle (across the run); along: 'x' or 'y'."""
        zm0, zm1 = z0 + (z1 - z0) * 0.18, z0 + (z1 - z0) * 0.52
        a, b = (0.06, 0.06)
        w = lambda h: ((cx - h, cy - b, ), (cx + h, cy + b)) if along == 'x' else ((cx - a, cy - h), (cx + a, cy + h))
        (p0, p1), (q0, q1) = w(0.06), w(0.09)
        return [('stone.001', (p0[0], p0[1], z0), (p1[0], p1[1], zm0), None), ('stone.001', (q0[0], q0[1], zm0), (q1[0], q1[1], zm1), None),
                ('stone.001', (p0[0], p0[1], zm1), (p1[0], p1[1], z1), None)]
    yc = (SY0 + SY1) / 2
    n = int((2 * (SX - 0.24) - 0.12) / 0.30)
    for i in range(n):
        sb += s_baluster((i - (n - 1) / 2) * 0.30, yc, ST + 0.10, SR - 0.12, 'x')
    for sx in (-1, 1):
        for yy in (0.32, 0.62):
            sb += s_baluster(sx * (SX - 0.10), yy, ST + 0.10, SR - 0.12, 'y')
    pieces.append(piece('balcony_u_stone_a', sb))
    # ================================================================ flat roof with a parapet (request roof_flat_parapet_a, city-study)
    # A roof terrace instead of a slope, for hill and port districts and to break long runs of pitched roofs
    # (visibility.md rules 2 and 9). The roof is laid in 2.5 x 2.5 tiles on the footprint's 2.5 grid (a 7.5 x 7.5
    # house: four corners, four edges, one deck). Origin: the tile's centre on the wall-top plane; the tile runs
    # x, y in -1.25..1.25 and its front edge (+Y here, -Z in glTF) stands over the wall's outer face. Each tile is
    # a deck of quiet flags (ground's square_flags drawing, one per tile, unstyled: stone.210), top 0.08 above the
    # wall top, and a parapet on each open side: 0.30 thick on the wall line, plaster role (the style's wall), a
    # dressed cornice at its foot 0.24 proud that covers the top plate (0.20) and corner posts, and a coping 0.06
    # proud of both faces that catches a lit rim. 0.90 to the top of the coping; the deck runs into the parapet.
    FH, FP, FD = 1.25, 0.30, 0.08          # half tile, parapet thickness, deck top
    FC, FT = 0.82, 0.90                    # coping bottom, coping top (parapet height above the wall top)
    MATS['stone.210'] = 'ground/square_flags'; TILE_FOR['stone.210'] = 2.5
    def flat_tile(sides, spout=False):
        """sides: subset of 'front' (+Y), 'back' (-Y), 'xp' (+X), 'xn' (-X) that carry a parapet."""
        P = [('stone.210', (-FH, -FH, FD - 0.20), (FH, FH, FD), None)]       # the deck
        # each parapet run as (axis, sign): front/back run along X, xp/xn along Y. Runs on X take the
        # full width (and the corners); runs on Y stop inside them, so no two boxes share a face.
        has = lambda s: s in sides
        for s in sides:
            sg = 1 if s in ('front', 'xp') else -1
            o0, o1 = sorted((sg * FH, sg * (FH - FP)))                       # across: the wall line
            c0, c1 = sorted((sg * (FH + 0.24), sg * (FH - FP)))              # cornice, 0.24 proud
            k0, k1 = sorted((sg * (FH + 0.06), sg * (FH - FP - 0.06)))       # coping, 0.06 proud of both faces
            if s in ('front', 'back'):
                P += [('bone', (-FH, o0, 0.0), (FH, o1, FC), 'x'),
                      ('stone.001', (-FH - (0.24 if has('xn') else 0), c0, 0.01), (FH + (0.24 if has('xp') else 0), c1, 0.14), 'x'),
                      ('stone.001', (-FH - (0.06 if has('xn') else 0), k0, FC), (FH + (0.06 if has('xp') else 0), k1, FT), 'x')]
            else:
                lo = -FH + (FP if has('back') else 0); hi = FH - (FP if has('front') else 0)
                clo = -FH + (FP if has('back') else 0); chi = FH - (FP if has('front') else 0)
                klo = -FH + (FP + 0.06 if has('back') else 0); khi = FH - (FP + 0.06 if has('front') else 0)
                # a Y run's cornice stops where the X run's (0.24 proud, full length) begins: inside the parapet line
                P += [('bone', (o0, lo, 0.0), (o1, hi, FC), 'y'),
                      ('stone.001', (c0, clo, 0.01), (c1, chi, 0.14), 'y'),
                      ('stone.001', (k0, klo, FC), (k1, khi, FT), 'y')]
        if spout:   # a lead rain spout through the front parapet at deck level, 0.30 past the cornice
            P += [('steel', (-0.07, FH - FP - 0.02, FD), (0.07, FH + 0.54, FD + 0.10), 'y'),
                  ('steel', (-0.09, FH + 0.46, FD - 0.06), (0.09, FH + 0.54, FD + 0.12), None)]
        return P
    pieces.append(piece('roof_flat_parapet_a', flat_tile(('front',), spout=True)))
    pieces.append(piece('roof_flat_parapet_corner_a', flat_tile(('front', 'xp'))))
    pieces.append(piece('roof_flat_parapet_end_a', flat_tile(('front', 'xp', 'xn'))))
    pieces.append(piece('roof_flat_parapet_both_a', flat_tile(('front', 'back'))))
    pieces.append(piece('roof_flat_deck_a', flat_tile(())))
    # Stair head: a small roofed hatch with a door, where the house stair comes up onto the terrace. It stands on
    # any flat tile in that tile's frame (same origin), 1.40 x 1.40, clear of a parapet on its back or sides; turn it
    # so the door (+Y) faces open deck. Plaster walls on the plaster role between timber corner posts, a stone
    # footing, a plank door in a timber frame, a pent roof on the roof role falling towards the door.
    SX, SY0, SY1 = 0.70, -0.90, 0.50       # half width, back, front (door face)
    SZB, SZF = 2.75, 2.45                  # wall tops at the back and the front
    zr = lambda y: SZF + (SY1 - y) * (SZB - SZF) / (SY1 - SY0)   # roof underside over y
    sh = [
        ('ext', 'bone', [(SY0, 0.06), (SY1, 0.06), (SY1, SZF), (SY0, SZB)], -SX, SX, 0),
        ('stone.001', (-SX - 0.04, SY0 - 0.04, 0.06), (SX + 0.04, SY1 + 0.04, 0.30), None),           # footing course
    ]
    for cx in (-SX, SX):                                                                            # corner posts
        for cy in (SY0, SY1):
            sh.append(('wood', (cx - 0.08, cy - 0.08, 0.30), (cx + 0.08, cy + 0.08, zr(cy) - 0.01), 'z'))
    sh.append(('wood', (-SX - 0.08, SY1 - 0.06, SZF - 0.16), (SX + 0.08, SY1 + 0.10, SZF - 0.02), 'x'))    # front head beam
    sh += [('wood', (-0.52, SY1, 0.06), (-0.40, SY1 + 0.08, 2.13), 'z'), ('wood', (0.40, SY1, 0.06), (0.52, SY1 + 0.08, 2.13), 'z'),   # door jambs
           ('wood', (-0.52, SY1, 2.13), (0.52, SY1 + 0.10, 2.27), 'x'),                                                               # lintel
           ('wood.001', (-0.40, SY1 - 0.02, 0.06), (0.40, SY1 + 0.03, 2.13), 'z'),                                                    # door
           ('wood.001', (-0.36, SY1 + 0.03, 0.45), (0.36, SY1 + 0.06, 0.55), 'x'), ('wood.001', (-0.36, SY1 + 0.03, 1.60), (0.36, SY1 + 0.06, 1.70), 'x'),
           ('steel', (0.24, SY1 + 0.03, 1.05), (0.31, SY1 + 0.10, 1.12), None)]
    ya, yb = SY1 + 0.28, SY0 - 0.16                                                                # roof: 0.28 over the door, 0.16 at the back
    sh.append(('ext', 'roof', [(ya, zr(ya)), (yb, zr(yb)), (yb, zr(yb) + 0.12), (ya, zr(ya) + 0.12)], -SX - 0.16, SX + 0.16, 4))
    sh.append(('ext', 'wood', [(ya + 0.02, zr(ya) - 0.04), (ya + 0.02, zr(ya) + 0.13), (ya - 0.04, zr(ya) + 0.13), (ya - 0.04, zr(ya) - 0.04)], -SX - 0.17, SX + 0.17, 1))   # fascia board
    pieces.append(piece('roof_flat_stairhead_a', sh))
    # Corner turret (request wall_turret_corner_a, town-reference): a round turret corbelled out of a house's upper
    # corner, so a roofline breaks without adding roof area. Frame: as wall_corner_out_u_a, origin the upper
    # footprint's outer corner at the upper floor (the jetty line, 3.50 on a jettied house), outward +X and +Y here
    # (+X and -Z in glTF). The drum (2.0 across, plaster on the plaster role, timber plates and rails) is centred
    # 0.25 out on the diagonal, so it swallows the corner post and stands 1.25 proud of both faces. Below it a
    # stepped stone corbel tapers back into the corner of the storey below (0.45 in on a jettied house). Two pieces
    # so the cutaway works: the drum (_u, layer upper, one upper storey to the 6.30 eave; _u_tall for two, to 9.10)
    # and the cap (layer roof), a 55° cone on the roof role with a flared eave, a lead finial and a pennant.
    TR, TC, TN = 1.0, 0.25, 16                     # drum radius, centre offset on the diagonal, sides
    TA = TR * math.cos(math.pi / TN)                # apothem: the flat a window sits on
    def t_ring(cx, cy, z, r, n=TN):
        return [(cx + r * math.cos(math.pi / n + 2 * math.pi * i / n), cy + r * math.sin(math.pi / n + 2 * math.pi * i / n), z) for i in range(n)]
    def t_lathe(mat, prof, c=(TC, TC), grain=0):
        return hull(mat, [p for z, r in prof for p in t_ring(c[0], c[1], z, r)], grain)
    def t_box(mat, th, t0, t1, r0, r1, z0, z1, grain=0):
        """a box on the drum at bearing th (degrees from +X towards +Y): t across the face, r out from the centre"""
        a = math.radians(th); ca, sa = math.cos(a), math.sin(a)
        return hull(mat, [(TC + r * ca - t * sa, TC + r * sa + t * ca, z) for t in (t0, t1) for r in (r0, r1) for z in (z0, z1)], grain)
    def t_window(th, z0, z1, lights=1):
        """a small casement on the drum: glass set 0.08 behind a timber frame, a heavier head, a sill that throws a
        shadow; lights=2 is a pair under one head with a mullion between. The frame reaches back past the curve."""
        lw, mw = (0.44, 0.0) if lights == 1 else (0.30, 0.08)
        hw = lw * lights / 2 + mw / 2 * (lights - 1)
        back = TA - 0.04 - hw * hw / (2 * TR)
        P = [t_box('blue.002', th, -hw, hw, back, TA + 0.01, z0, z1),
             t_box('wood', th, -hw - 0.08, -hw, back, TA + 0.09, z0, z1, 3), t_box('wood', th, hw, hw + 0.08, back, TA + 0.09, z0, z1, 3),
             t_box('wood', th, -hw - 0.11, hw + 0.11, back, TA + 0.11, z1, z1 + 0.12, 1),
             t_box('wood', th, -hw - 0.12, hw + 0.12, back, TA + 0.15, z0 - 0.08, z0, 1),
             t_box('wood', th, -hw, hw, back, TA + 0.04, (z0 + z1) / 2 - 0.03, (z0 + z1) / 2 + 0.03, 1)]      # transom
        if lights == 2: P.append(t_box('wood', th, -mw / 2, mw / 2, back, TA + 0.09, z0, z1, 3))
        P.append(t_box('steel.001', th, -hw + 0.06, -hw + 0.12, back, TA + 0.015, z1 - 0.20, z1 - 0.14))      # a two-texel glint
        return P
    def t_storey(z):
        """one storey of drum from z: plaster, the sole plate ring, the mid rail ring under the sills, the windows
        (one on each face, a pair on the diagonal), and studs where the drum dies into the walls"""
        P = [t_lathe('bone', [(z + 0.02, TR), (z + HU - 0.04, TR)]),
             t_lathe('wood', [(z, TR + 0.07), (z + 0.20, TR + 0.07)]),
             t_lathe('wood', [(z + 0.80, TR + 0.05), (z + 0.96, TR + 0.05)])]
        P += t_window(0, z + 1.15, z + 2.05) + t_window(90, z + 1.15, z + 2.05) + t_window(45, z + 1.15, z + 2.05, 2)
        for th in (-24, 114):
            P.append(t_box('wood', th, -0.07, 0.07, TA - 0.10, TA + 0.07, z + 0.20, z + HU - 0.20, 3))
        return P
    # the corbel: four stone courses, each a step out from the one below (1.00, 0.80, 0.61, 0.41 across the radius), from the drum's ring down to a small
    # boss in the corner of the storey below (centre -0.30, -0.30), with a moulded band under the sole plate
    C1, ZB = (-0.30, -0.30), -1.24
    lerp = lambda t: (TC + (C1[0] - TC) * t, TC + (C1[1] - TC) * t, TR + (0.22 - TR) * t)
    corbel = [t_lathe('stone.001', [(-0.17, TR + 0.06), (0.02, TR + 0.06)])]
    for k in range(4):
        t0, t1 = k / 4, (k + 1) / 4
        (ax, ay, ar), (bx, by, br) = lerp(t0), lerp(t1)
        za, zb = -0.17 + (ZB + 0.17) * t0, -0.17 + (ZB + 0.17) * t1
        # each course a plumb band (its face catches light), set out from the one below (the step's underside is shadow)
        corbel.append(hull('stone.001', t_ring(ax, ay, za + (0.01 if k == 0 else 0.0), ar) + t_ring(ax, ay, zb - 0.01, ar), 0))   # 1 cm into the band / next course
    corbel.append(t_lathe('stone.001', [(ZB - 0.16, 0.08), (ZB - 0.08, 0.15), (ZB + 0.02, 0.15)], c=C1))
    top = [t_lathe('wood', [(HU - 0.20, TR + 0.08), (HU, TR + 0.08)])]
    pieces.append(piece_h('wall_turret_corner_u_a', corbel + t_storey(0.0) + top))
    tall_top = [t_lathe('wood', [(2 * HU - 0.20, TR + 0.08), (2 * HU, TR + 0.08)])]
    pieces.append(piece_h('wall_turret_corner_u_tall_a', corbel + t_storey(0.0) + t_storey(HU) + tall_top))
    # the cap: origin as the drum's, on the wall-top plane (the drum's top). A flared eave 0.24 past the drum with a
    # timber fascia ring, a 55° cone (steep is right on a small footprint, visibility.md rule 1), a lead collar, a
    # spike 0.07 square (two texels), a gilt ball and a red pennant along the diagonal, so it reads from every yaw.
    CR = 1.06; CT = 0.14 + CR * math.tan(math.radians(55))
    d = (math.sqrt(0.5), math.sqrt(0.5)); n_ = (-d[1], d[0])
    pen = lambda s, z: (TC + d[0] * s, TC + d[1] * s, z)
    cap = [t_lathe('roof', [(-0.06, TR + 0.24), (0.04, TR + 0.24), (0.24, TR)], grain=4),
           t_lathe('roof', [(0.14, CR), (CT, 0.05)], grain=4),
           t_lathe('wood', [(-0.10, TR + 0.26), (0.0, TR + 0.26)]),
           t_lathe('steel', [(CT - 0.14, 0.12), (CT + 0.02, 0.12), (CT + 0.14, 0.06)], grain=0),
           ('steel', (TC - 0.035, TC - 0.035, CT + 0.10), (TC + 0.035, TC + 0.035, CT + 1.26), 'z'),
           t_lathe('gold', [(CT + 0.48, 0.05), (CT + 0.53, 0.10), (CT + 0.63, 0.10), (CT + 0.68, 0.05)], grain=0),
           hull('red.001', [(x + n_[0] * e, y + n_[1] * e, z) for (x, y, z) in (pen(0.03, CT + 0.96), pen(0.03, CT + 1.22), pen(0.50, CT + 1.06))
                             for e in (-0.025, 0.025)], 0)]
    pieces.append(piece_h('wall_turret_corner_cap_a', cap))

    # ---- Oriel window (request oriel_u_a, town-reference): a one-bay timber box on stepped corbels, standing
    # over a hole_window_u bay of an upper storey, the rich house's front feature. Built in the upper bay's frame
    # (z from the upper floor, +Y out) with its origin at the hole's bottom centre (0, 0, 1.00), the same point as
    # window_grid_a's and the hole's under_window, so it goes where the window would. The bay keeps its frame,
    # hole and infill; the box stands on their timber face (0.14) and covers the hole. Box 1.64 wide and 0.60
    # out from the timber, glass on the front and both cheeks (three lights and two), its own lead pent roof
    # tucking under the bay's top plate, and a corbelled base of three courses carrying the floor beam.
    OX, OF = 0.82, 0.74                                         # half width and front face of the box's posts
    otop = lambda y: 2.60 - 0.55 * (y - 0.18)                   # top of the pent roof's slab at y (29°)
    ori = []
    for sg in (-1, 1):
        X = lambda a, b: (min(sg * a, sg * b), max(sg * a, sg * b))
        def ob(mat, x0, y0, z0, x1, y1, z1, gr=None):
            a0, a1 = X(x0, x1); ori.append((mat, (a0, y0, z0), (a1, y1, z1), gr))
        ob('wood', 0.68, OF - 0.14, 0.78, OX, OF, 2.00, 'z')    # front corner post
        ob('wood', 0.68, 0.15, 0.78, OX, 0.27, 2.00, 'z')       # back post against the wall
        ob('wood', 0.74, 0.15, 0.96, 0.86, 0.62, 1.06, 'y')     # cheek sill rail (butts the front one)
        ob('wood', 0.74, 0.15, 2.00, 0.86, 0.62, 2.12, 'y')     # cheek head rail
        ob('blue.002', 0.78, 0.27, 1.06, 0.80, OF - 0.14, 2.00)  # cheek glass, edge-on from the street
        ob('wood', 0.80, 0.41, 1.06, 0.83, 0.47, 2.00, 'z')     # cheek mullion
        ob('wood', 0.80, 0.27, 1.70, 0.825, OF - 0.14, 1.76, 'y')   # cheek transom
        ob('wood', 0.20, 0.70, 1.06, 0.26, 0.73, 2.00, 'z')     # front mullions: three lights
    ori += [
        ('wood', (-0.86, 0.15, 0.62), (0.86, 0.78, 0.78), 'x'),            # floor beam, a lit rim past the posts
        ('wood', (-0.74, 0.15, 0.49), (0.74, 0.62, 0.63), 'x'),            # corbelled base: three courses, each stepping
        ('wood', (-0.60, 0.15, 0.36), (0.60, 0.46, 0.50), 'x'),            # 0.14 in from the sides and 0.16 back, so the
        ('wood', (-0.44, 0.15, 0.22), (0.44, 0.31, 0.37), 'x'),            # box reads as carried, not standing on legs
        ('wood.001', (-0.80, 0.15, 0.78), (0.80, 0.70, 0.97), 'x'),        # boarded apron under the lights (door role)
        ('wood', (-0.84, 0.62, 0.96), (0.84, 0.78, 1.06), 'x'),            # front sill rail, 0.04 proud of the posts
        ('blue.002', (-0.68, 0.68, 1.06), (0.68, 0.70, 2.00), None),       # front glass
        ('wood', (-0.68, 0.70, 1.70), (0.68, 0.725, 1.76), 'x'),           # front transom
        ('steel.001', (-0.52, 0.7005, 1.86), (-0.46, 0.7015, 1.92), None), ('steel.001', (-0.46, 0.7005, 1.80), (-0.40, 0.7015, 1.86), None),   # a glint
        ('wood', (-0.84, 0.62, 2.00), (0.84, 0.78, 2.12), 'x'),            # front head rail
        ('ext', 'bone', [(0.15, 2.11), (0.77, 2.11), (0.77, 2.13), (0.15, 2.49)], -OX, OX, 0),        # plaster under the roof
        ('ext', 'steel', [(0.12, otop(0.12)), (0.92, otop(0.92)), (0.92, otop(0.92) - 0.12), (0.12, otop(0.12) - 0.12)], -0.94, 0.94, 4),   # pent roof, lead
    ] + [('ext', 'steel', [(0.14, otop(0.14) - 0.01), (0.93, otop(0.93) - 0.01), (0.93, otop(0.93) + 0.04), (0.14, otop(0.14) + 0.04)], x - 0.03, x + 0.03, 4)
         for x in (-0.62, -0.21, 0.21, 0.62)] + [                       # lead rolls down the slope, 2 texels wide
        ('wood', (-0.94, 0.92, otop(0.92) - 0.16), (0.94, 0.96, otop(0.92) + 0.01), 'x'),             # fascia board at the eave
    ]
    pieces.append(piece('oriel_u_a', ori, origin=(0, 0, 1.00)))
    # ================================================================ bank fronts (request wall_bank_front_a, town-reference)
    # A dwelling dug into a terrace bank: its front stands flush in a stack of three edge_retain_h12 runs (3.6),
    # in the retaining edge's frame (origin the middle of the edge line at the lower ground, the bank on -Y, the
    # lower ground on +Y), and turf runs over its top, so the home shows a whole front and no roof. Limewashed
    # rubble (role plaster) between dressed piers whose quoins take the neighbouring runs' copings and base
    # course; a dressed band at 3.40 under a turf lip that oversails 0.14 with grass hanging over it; the lawn
    # on top at 3.60 meets ground_rise_top_h12_a. A short rubble stack with a clay pot stands in the lawn.
    def bank_body(x0, x1, holes):
        """the limewashed front from x0 to x1, cut into 0.125 columns round holes [(xc, hw, sill, head(dx))]"""
        P = []
        n = max(1, int(round((x1 - x0) / 0.125)))
        edges = sorted(set([round(x0 + i * (x1 - x0) / n, 4) for i in range(n + 1)] + [round(xc + s * hw, 4) for xc, hw, _, _ in holes for s in (-1, 1)]))
        for a, b in zip(edges[:-1], edges[1:]):
            m = (a + b) / 2
            h = next(((sl, hd(min(abs(a - xc), abs(b - xc)))) for xc, hw, sl, hd in holes if abs(m - xc) < hw), None)
            if h is None: P.append(('bone', (a, -0.45, 0.20), (b, 0.0, 3.40), None)); continue
            lo, hi = h
            if lo > 0.21: P.append(('bone', (a, -0.45, 0.20), (b, 0.0, lo - 0.02), None))      # 2 cm under the sill stone: no shared face
            if hi < 3.37: P.append(('bone', (a, -0.45, hi + 0.02), (b, 0.0, 3.40), None))
        return P
    def bank_frame(hw):
        """piers, base course, band, turf lip and hanging grass for a front 2*hw wide"""
        P = [('stone.001', (-hw, -0.45, -0.10), (hw, 0.12, 0.20), 'x'),                         # base course, as the runs'
             ('stone.001', (-hw + 0.30, -0.45, 3.40), (hw - 0.30, 0.10, 3.52), 'x'),            # dressed band under the turf
             ('grass.202', (-hw, -0.45, 3.52), (hw, 0.16, 3.64), None),                           # turf lip, 4 cm over the lawn
             ('stone', (-hw, -0.49, -0.10), (hw, -0.45, 3.52), None)]                           # back skin: rubble, as the runs' core (the bank hides it)
        for sg in (-1, 1):
            a, b = sorted((sg * hw, sg * (hw - 0.30)))
            P.append(('stone.001', (a, -0.45, 0.20), (b, 0.08, 3.52), None))                    # pier: the runs' copings die into it
            for i, z0 in enumerate((0.24, 0.70, 1.26, 1.72, 2.48, 2.94)):                       # quoins 0.04 proud, long and short, clear of the copings
                w = 0.30 if i % 2 == 0 else 0.20
                q0, q1 = sorted((sg * (hw - 0.30), sg * (hw - 0.30 + w)))
                P.append(('stone.001', (q0, -0.45, z0), (q1, 0.12, z0 + 0.42), None))
        # grass over the lip: ragged tufts hanging down the band's face, a few standing on the lawn edge
        rnd = random.Random(int(hw * 100))
        x = -hw + 0.10
        while x < hw - 0.20:
            w = 0.16 + 0.14 * rnd.random()
            if rnd.random() < 0.7:
                P.append(('grass.201', (x, 0.10, 3.52 - (0.08 + 0.16 * rnd.random())), (x + w, 0.17, 3.60), None))
            x += w + 0.06 + 0.20 * rnd.random()
        for tx in (-hw + 0.45, -0.35 * hw, 0.25 * hw, hw - 0.60):
            P += [('pxy', 'grass.201', [(tx - 0.14, -0.02), (tx - 0.07, -0.08), (tx + 0.07, -0.08), (tx + 0.14, -0.02), (tx + 0.07, 0.05), (tx - 0.07, 0.05)], 3.60, 3.70),
                  ('pxy', 'grass.201', [(tx - 0.08, -0.03), (tx - 0.04, -0.06), (tx + 0.04, -0.06), (tx + 0.08, -0.03), (tx + 0.04, 0.01), (tx - 0.04, 0.01)], 3.70, 3.74)]
        return P
    def bank_window(xc, hw, sill=1.30, head=2.20):
        """a small casement deep in the reveal, a dressed sill and a timber lintel; the casement 2 cm into the reveal's sides"""
        hw += 0.02
        return [('blue.002', (xc - hw, -0.30, sill), (xc + hw, -0.28, head), None),
                ('wood', (xc - hw, -0.30, sill), (xc - hw + 0.06, -0.22, head), 'z'), ('wood', (xc + hw - 0.06, -0.30, sill), (xc + hw, -0.22, head), 'z'),
                ('wood', (xc - hw, -0.30, head - 0.06), (xc + hw, -0.22, head), 'x'), ('wood', (xc - hw, -0.30, sill), (xc + hw, -0.22, sill + 0.06), 'x'),
                ('wood', (xc - 0.03, -0.30, sill + 0.06), (xc + 0.03, -0.23, head - 0.06), 'z'),
                ('stone.001', (xc - hw - 0.06, -0.30, sill - 0.10), (xc + hw + 0.06, 0.10, sill), None),      # sill stone
                ('wood', (xc - hw - 0.12, -0.30, head), (xc + hw + 0.12, 0.08, head + 0.16), 'x')]            # timber lintel
    def bank_door(xc):
        """a round-headed plank door 1.20 x 2.60 on a stone step: threshold 0.20, springing 2.20, crown 2.80"""
        R, SP = 0.60, 2.20
        RL = R + 0.04                                                                                           # the leaf runs 4 cm into the jambs and ring
        arc = [(xc + RL * math.cos(math.pi * i / 8), SP + RL * math.sin(math.pi * i / 8)) for i in range(9)]
        P = [('pxz', 'wood.001', [(xc + RL, 0.19)] + arc + [(xc - RL, 0.19)], -0.26, -0.20),                 # leaf, 0.20 back in the reveal
             ('wood.001', (xc - 0.56, -0.20, 0.55), (xc + 0.56, -0.16, 0.67), 'x'), ('wood.001', (xc - 0.56, -0.20, 1.90), (xc + 0.56, -0.16, 2.02), 'x'),   # battens
             ('ink', (xc - 0.54, -0.16, 0.58), (xc - 0.10, -0.14, 0.64), None), ('ink', (xc - 0.54, -0.16, 1.93), (xc - 0.10, -0.14, 1.99), None),          # strap hinges
             ('steel', (xc + 0.36, -0.20, 1.20), (xc + 0.44, -0.12, 1.28), None),                               # ring pull
             ('stone.001', (xc - R, -0.45, 0.14), (xc + R, 0.0, 0.20), 'x'),                                    # threshold
             ('stone.001', (xc - 0.86, 0.0, 0.0), (xc + 0.86, 0.46, 0.17), 'x')]                                # the step, out on the lower ground
        for sg in (-1, 1):                                                                                      # dressed jambs 0.08 proud
            a, b = sorted((xc + sg * (R - 0.02), xc + sg * (R + 0.16)))   # 2 cm into the opening: no face shared with the plaster
            P.append(('stone.001', (a, -0.45, 0.20), (b, 0.08, SP), None))
        n = 7
        for i in range(n):                                                                                      # voussoirs, the keystone proud
            a0, a1 = math.pi * i / n + 0.015, math.pi * (i + 1) / n - 0.015
            ro, y1 = (0.94, 0.12) if i == n // 2 else (0.84, 0.08)
            P.append(('pxz', 'stone.001', [(xc + r * math.cos(t), SP + r * math.sin(t)) for r, t in ((R, a0), (ro, a0), (ro, a1), (R, a1))], -0.45, y1))
        return P
    def bank_door_hole(xc):
        return (xc, 0.60, 0.20, lambda d: 2.20 + math.sqrt(max(0.0, 0.36 - d * d)))
    def bank_win_hole(xc, hw, sill=1.30, head=2.20):
        return (xc, hw, sill, lambda d: head)
    def bank_stack(x, y):
        """a short rubble stack standing in the lawn, a cap and a clay pot"""
        return [('stone.002', (x - 0.22, y - 0.22, 3.50), (x + 0.22, y + 0.22, 4.06), None),
                ('stone.001', (x - 0.28, y - 0.28, 4.06), (x + 0.28, y + 0.28, 4.14), None),
                ('roof', (x - 0.09, y - 0.09, 4.14), (x + 0.09, y + 0.09, 4.38), None),
                ('roof', (x - 0.11, y - 0.11, 4.38), (x + 0.11, y + 0.11, 4.43), None),
                ('ink', (x - 0.05, y - 0.05, 4.43), (x + 0.05, y + 0.05, 4.431), None)]
    # a: 5.0 wide (two spans of the h12 stack x3): the door in the middle, a small window either side
    holes_a = [bank_door_hole(0.0), bank_win_hole(-1.42, 0.34), bank_win_hole(1.42, 0.34)]
    pieces.append(piece('wall_bank_front_a', bank_body(-2.20, 2.20, holes_a) + bank_frame(2.50) + bank_door(0.0)
                        + bank_window(-1.42, 0.34) + bank_window(1.42, 0.34) + bank_stack(1.40, -0.25)))
    # b: one span (2.5), a single wider window bay and a plank bench under it, for a bank home's other room
    holes_b = [bank_win_hole(0.0, 0.48, 1.20, 2.20)]
    bench = [('wood', (-0.75, 0.10, 0.20), (-0.65, 0.40, 0.58), 'z'), ('wood', (0.65, 0.10, 0.20), (0.75, 0.40, 0.58), 'z'),     # legs
             ('wood.001', (-0.85, 0.06, 0.58), (0.85, 0.44, 0.66), 'x')]                                                          # seat
    pieces.append(piece('wall_bank_front_b', bank_body(-0.95, 0.95, holes_b) + bank_frame(1.25)
                        + bank_window(0.0, 0.48, 1.20, 2.20) + bench + bank_stack(-0.55, -0.25)))
    pieces += found_pieces()          # foundations and undercrofts down to lower ground (slopes.py)
    pieces += wedge_pieces(hip_cap, roof_params, roof)
    pieces += market_houses()
    pieces += cottage_pieces(roof, gable_chimney, rim, GR, rub_face, rub_body)   # cottages.py
    return pieces

# ---------------------------------------------------------------- metadata (kit.json)
# Written by hand per piece. Coordinates are in the EXPORTED glTF frame (Y up, the wall's
# outer face facing -Z), relative to the piece origin. "open" lists the sides a piece joins
# a neighbour on; "closed" the sides that finish themselves. Directions are unit vectors.
BAY = {'width': 2.5, 'height': HG, 'grid': 2.5}
META = {
  'units': '1 = 1 world unit; glTF Y up; wall outer face faces -Z; origin = bottom centre of the outer face',
  'wall_thickness': 0.30, 'timber_proud': 0.14, 'texel_density': 32,
  # kit 1.0: storey heights and the roof pitch. wall_top(n) = ground (n = 1), else ground + jetty_rise + (n - 1) * upper
  # (one jetty; storeys above the first upper stack flush).
  'storeys': {'ground': HG, 'upper': HU, 'jetty_rise': JETTY_RISE, 'wall_top': [round(wall_top(n), 3) for n in (1, 2, 3)],
              'wall_top_flush': [round(wall_top_flush(n), 3) for n in (1, 2, 3)]},
  'roof': {'pitch': PITCH, 'lift': ROOF_LIFT, 'apex_note': 'apex = top of the slab at the ridge above the wall-top plane; each roof piece has apex and ridge_cap_top'},
  'holes': {
    'window': {'width': 1.00, 'height': 1.20, 'sill': 1.50, 'bottom_centre': g(0, 0, 1.50)},
    'door_2slice': {'width': 1.43, 'height': 2.60, 'sill': 0.15, 'note': 'door_slice_l + door_slice_r; each door_slice_m adds 1.25'},
  },
  'pieces': {
    'plinth_rubble_a': {'slot': 'plinth', 'size': [2.5, 0.48], 'open': ['left', 'right'],
        'decor': [{'name': 'wall_base', 'at': g(0, 0.26, 0.48), 'facing': OUT_DIR}]},
    'wall_frame_post_a': {'slot': 'frame', 'size': [2.5, HG], 'open': ['left', 'right', 'top'], 'note': 'half-posts at both edges; neighbours complete each post'},
    'wall_frame_brace_a': {'slot': 'frame_addon', 'fits': ['infill_rubble_plaster__solid'], 'size': [2.5, HG]},
    'infill_rubble_plaster__solid': {'slot': 'infill', 'hole': None, 'size': [2.5, HG], 'open': ['left', 'right']},
    'infill_rubble_plaster__hole_window': {'slot': 'infill', 'hole': 'window', 'size': [2.5, HG], 'open': ['left', 'right']},
    'hole_window': {'slot': 'hole', 'hole': 'window', 'size': [2.3, 1.56],
        'decor': [{'name': 'under_window', 'at': g(0, 0.0, 1.50), 'facing': OUT_DIR},   # the hole's bottom centre on the outer face (the sill line)
                  {'name': 'beside_window_l', 'at': g(0.88, 0.14, 1.50), 'facing': OUT_DIR},
                  {'name': 'beside_window_r', 'at': g(-0.88, 0.14, 1.50), 'facing': OUT_DIR}]},
    'window_grid_a': {'slot': 'insert', 'fits': 'window', 'origin': 'hole bottom centre'},
    'shutters_open_plank_a': {'slot': 'insert_addon', 'fits': 'window', 'origin': 'hole bottom centre', 'with': 'window_grid_a'},
    'shutters_closed_plank_b': {'slot': 'insert_addon', 'fits': 'window', 'origin': 'hole bottom centre', 'with': 'window_grid_a'},
    'door_slice_l': {'slot': 'wall_slice', 'size': [1.25, HG], 'open': ['right'], 'closed': [], 'pair': 'door_slice_r', 'note': 'left as seen from outside; replaces frame+infill+plinth in its span',
        'decor': [{'name': 'beside_door', 'at': g(0.40, 0.26, 0.0), 'facing': OUT_DIR}, {'name': 'over_door_lamp', 'at': g(0.40, 0.14, 2.60), 'facing': OUT_DIR}]},
    'door_slice_m': {'slot': 'wall_slice', 'size': [1.25, HG], 'open': ['left', 'right'], 'repeat': True},
    'door_slice_r': {'slot': 'wall_slice', 'size': [1.25, HG], 'open': ['left'], 'pair': 'door_slice_l',
        'decor': [{'name': 'beside_door', 'at': g(-0.40, 0.26, 0.0), 'facing': OUT_DIR}, {'name': 'over_door_lamp', 'at': g(-0.40, 0.14, 2.60), 'facing': OUT_DIR}]},
    'door_plank_l': {'slot': 'insert', 'fits': 'door_slice_l', 'origin': 'slice origin (breaks the hole-origin rule: the hole spans slices)'},
    'door_plank_m': {'slot': 'insert', 'fits': 'door_slice_m', 'origin': 'slice origin'},
    'door_plank_r': {'slot': 'insert', 'fits': 'door_slice_r', 'origin': 'slice origin'},
    'wall_end_l': {'slot': 'wall_end', 'size': [0.26, HG + 0.06], 'origin': 'the run end line, outer face; extends outward to the viewer\'s left', 'closes': 'the left end of a straight run'},
    'wall_end_r': {'slot': 'wall_end', 'size': [0.26, HG + 0.06], 'origin': 'the run end line, outer face; extends to the viewer\'s right', 'closes': 'the right end of a straight run'},
    'roof_gable40_s75_strip': {'slot': 'roof', 'size': [2.5, 7.5], 'pitch': PITCH, 'span': 7.5,
        'origin': 'ridge line on the wall-top plane (top of the top plates)', 'open': ['left', 'right'],
        'note': 'demo cut for a 7.5 span; the generator should build its own slopes with roof_tiles at 32 texels/unit along the slope'},
    'roof_gable40_s75_end': {'slot': 'roof_gable', 'size': [1.55, 7.5], 'pitch': PITCH, 'span': 7.5,
        'origin': 'end wall outer face plane at the ridge line, wall-top height', 'open': ['inward (joins a strip at x=-1.25)'],
        'note': 'gable triangle with king post, collar, struts; verge overhang 0.30 with barge boards'},
    'wall_frame_post_u': {'slot': 'frame', 'storey': 'upper', 'size': [2.5, HU], 'open': ['left', 'right', 'top']},
    'wall_frame_brace_u': {'slot': 'frame_addon', 'storey': 'upper', 'fits': ['infill_plaster_u__solid'], 'size': [2.5, HU]},
    'infill_plaster_u__solid': {'slot': 'infill', 'storey': 'upper', 'hole': None, 'size': [2.5, HU], 'open': ['left', 'right']},
    'infill_plaster_u__hole_window': {'slot': 'infill', 'storey': 'upper', 'hole': 'window', 'size': [2.5, HU], 'open': ['left', 'right']},
    'hole_window_u': {'slot': 'hole', 'storey': 'upper', 'hole': 'window', 'size': [2.3, 1.56], 'note': 'window sill at 1.00 on the upper storey',
        'decor': [{'name': 'under_window', 'at': g(0, 0.0, 1.00), 'facing': OUT_DIR}]},
    'wall_corner_out_u_a': {'slot': 'corner_outside', 'storey': 'upper', 'size': [1.25, 1.25, HU], 'origin': 'upper footprint outer corner, at the upper floor',
        'outward': [[1, 0, 0], [0, 0, -1]], 'note': 'no jetty: an upper storey standing flush on the one below (terraces); arms 1.25 as wall_corner_out_a'},
    'jetty_joists_a': {'slot': 'jetty', 'size': [2.5, 0.2], 'jetty': 0.45, 'origin': 'lower wall origin raised to the top of the lower storey (HG)',
        'note': 'upper bay goes at +0.45 outward, +0.20 up from this origin'},
    'jetty_corner_a': {'slot': 'jetty_corner', 'jetty': 0.45, 'origin': 'lower footprint outer corner at HG', 'outward': [[1, 0, 0], [0, 0, -1]]},
    'wall_corner_out_u_j45': {'slot': 'corner_outside', 'storey': 'upper', 'size': [1.7, 1.7, HU], 'origin': 'upper footprint outer corner, at the upper floor',
        'outward': [[1, 0, 0], [0, 0, -1]], 'note': 'arms 1.70 = 1.25 + the 0.45 jetty, so upper bays stay on the 2.5 grid'},
    'roof_gable40_s84_strip': {'slot': 'roof', 'size': [2.5, 8.4], 'pitch': PITCH, 'span': 8.4, 'origin': 'ridge line on the wall-top plane', 'open': ['left', 'right']},
    'roof_gable40_s84_end': {'slot': 'roof_gable', 'size': [2.0, 8.4], 'pitch': PITCH, 'span': 8.4, 'origin': 'end wall outer face plane at the ridge line, wall-top height',
        'open': ['inward (joins a strip at x=-1.70)']},
    'roof_ridge_stone_a': {'slot': 'roof_ridge', 'size': [2.5, 0.40], 'pitch': PITCH, 'span': 7.5, 'fits': 'roof_gable40_s75_strip', 'open': ['left', 'right'],
        'variants': ['roof_ridge_stone_a', 'roof_ridge_stone_b'],
        'origin': 'ridge line on the wall-top plane, as roof_gable40_s75_strip: lay it at the strip\'s own position and turn',
        'note': 'A stone ridge for the slate roofs (request roof_ridge_stone_a): five saddle-back granite ridge stones per 2.5, legs down both 40° slopes, a rounded back 0.17 over the slates and a small crest on each, weathered (heights a little uneven, one in three darker). Granite, so no style changes it; runs along roof_gable40_s75_strip end to end'},
    'roof_ridge_stone_b': {'slot': 'roof_ridge', 'variant_of': 'roof_ridge_stone_a', 'size': [2.5, 0.40], 'pitch': PITCH, 'span': 7.5, 'fits': 'roof_gable40_s75_strip', 'open': ['left', 'right'],
        'origin': 'ridge line on the wall-top plane, as roof_gable40_s75_strip', 'note': 'the same, its stones weathered differently, so a run doesn\'t repeat'},
    'roof_ridge_stone_end_a': {'slot': 'roof_ridge', 'variant_of': 'roof_ridge_stone_a', 'size': [1.61, 0.48], 'pitch': PITCH, 'span': 7.5, 'fits': 'roof_gable40_s75_end', 'open': ['left'],
        'origin': 'end wall outer face plane at the ridge line, wall-top height, as roof_gable40_s75_end: lay it with the gable end',
        'note': 'the ridge over a gable end: three stones from 1.25 inside the end wall out over the verge, the last a bigger saddle with a taller crest closing the ridge'},
    'chimney_stone_ridge_a': {'slot': 'chimney', 'size': [1.12, 2.76], 'origin': 'ridge line, top of the tiles', 'fits': 'any gable ridge, pitch >= 40',
        'decor': [{'name': 'smoke', 'at': g(-0.22, 0, 1.56), 'facing': [0, 1, 0]}, {'name': 'smoke', 'at': g(0.22, 0, 1.56), 'facing': [0, 1, 0]}]},
    'wall_frame_post_b': {'slot': 'frame', 'variant_of': 'wall_frame_post_a', 'size': [2.5, HG], 'open': ['left', 'right', 'top'], 'note': 'sagging top plate, pegs'},
    'wall_frame_post_c': {'slot': 'frame', 'variant_of': 'wall_frame_post_a', 'size': [2.5, HG], 'open': ['left', 'right', 'top'], 'note': 'tapered top plate, paired pegs'},
    'wall_frame_brace_b': {'slot': 'frame_addon', 'variant_of': 'wall_frame_brace_a', 'fits': ['infill_rubble_plaster__solid'], 'size': [2.5, HG], 'note': 'one long brace'},
    'wall_frame_brace_c': {'slot': 'frame_addon', 'variant_of': 'wall_frame_brace_a', 'fits': ['infill_rubble_plaster__solid'], 'size': [2.5, HG], 'note': 'down-brace and knee brace'},
    'roof_gable40_s75_strip_noeave': {'slot': 'roof', 'variant_of': 'roof_gable40_s75_strip', 'size': [2.5, 7.5], 'pitch': PITCH, 'span': 7.5,
        'origin': 'ridge line on the wall-top plane', 'open': ['left', 'right'], 'note': 'front slope stops at the wall line: use under a cross gable'},
    'roof_gable40_s50_strip_b': {'slot': 'roof', 'variant_of': 'roof_gable40_s50_strip', 'size': [2.5, 5.0], 'pitch': PITCH, 'span': 5.0, 'origin': 'ridge line on the wall-top plane', 'open': ['left', 'right'], 'note': 'tile drawing offset 2.5'},
    'roof_gable40_s50_strip_c': {'slot': 'roof', 'variant_of': 'roof_gable40_s50_strip', 'size': [2.5, 5.0], 'pitch': PITCH, 'span': 5.0, 'origin': 'ridge line on the wall-top plane', 'open': ['left', 'right'], 'note': 'tile drawing offset 5.0'},
    'roof_gable40_s50_strip': {'slot': 'roof', 'size': [2.5, 5.0], 'pitch': PITCH, 'span': 5.0, 'origin': 'ridge line on the wall-top plane', 'open': ['left', 'right'],
        'note': 'cross gable: run back from the front wall into the main roof'},
    'roof_gable40_s50_end': {'slot': 'roof_gable', 'size': [1.55, 5.0], 'pitch': PITCH, 'span': 5.0, 'origin': 'wall outer face plane at the ridge line, wall-top height',
        'open': ['inward'], 'note': 'cross gable front: place on a front wall, ridge perpendicular to the main ridge'},
    'roof_gable40_s75_strip_b': {'slot': 'roof', 'variant_of': 'roof_gable40_s75_strip', 'size': [2.5, 7.5], 'pitch': PITCH, 'span': 7.5, 'origin': 'ridge line on the wall-top plane', 'open': ['left', 'right'], 'note': 'tile drawing offset 2.5'},
    'roof_gable40_s75_strip_c': {'slot': 'roof', 'variant_of': 'roof_gable40_s75_strip', 'size': [2.5, 7.5], 'pitch': PITCH, 'span': 7.5, 'origin': 'ridge line on the wall-top plane', 'open': ['left', 'right'], 'note': 'tile drawing offset 5.0'},
    'roof_gable40_s84_strip_b': {'slot': 'roof', 'variant_of': 'roof_gable40_s84_strip', 'size': [2.5, 8.4], 'pitch': PITCH, 'span': 8.4, 'origin': 'ridge line on the wall-top plane', 'open': ['left', 'right'], 'note': 'tile drawing offset 2.5'},
    'roof_gable40_s84_strip_c': {'slot': 'roof', 'variant_of': 'roof_gable40_s84_strip', 'size': [2.5, 8.4], 'pitch': PITCH, 'span': 8.4, 'origin': 'ridge line on the wall-top plane', 'open': ['left', 'right'], 'note': 'tile drawing offset 5.0'},
    'stain_foot_a': {'slot': 'decal', 'fits': 'ground plaster bay', 'origin': 'bay bottom centre, outer face', 'note': 'plaster weathering, one step darker (bone.003)'},
    'stain_foot_b': {'slot': 'decal', 'fits': 'ground plaster bay', 'origin': 'bay bottom centre, outer face', 'note': 'plaster weathering, one step darker (bone.003)'},
    'stain_foot_c': {'slot': 'decal', 'fits': 'ground plaster bay', 'origin': 'bay bottom centre, outer face', 'note': 'plaster weathering, one step darker (bone.003)'},
    'stain_foot_u_a': {'slot': 'decal', 'fits': 'upper plaster bay', 'origin': 'bay bottom centre, outer face', 'note': 'plaster weathering, one step darker (bone.003)'},
    'stain_foot_u_b': {'slot': 'decal', 'fits': 'upper plaster bay', 'origin': 'bay bottom centre, outer face', 'note': 'plaster weathering, one step darker (bone.003)'},
    'stain_foot_u_c': {'slot': 'decal', 'fits': 'upper plaster bay', 'origin': 'bay bottom centre, outer face', 'note': 'plaster weathering, one step darker (bone.003)'},
    'stain_eave_a': {'slot': 'decal', 'fits': 'ground plaster bay under its top plate', 'origin': 'bay bottom centre, outer face', 'note': 'plaster weathering, one step darker (bone.003)'},
    'stain_eave_b': {'slot': 'decal', 'fits': 'ground plaster bay under its top plate', 'origin': 'bay bottom centre, outer face', 'note': 'plaster weathering, one step darker (bone.003)'},
    'stain_eave_c': {'slot': 'decal', 'fits': 'ground plaster bay under its top plate', 'origin': 'bay bottom centre, outer face', 'note': 'plaster weathering, one step darker (bone.003)'},
    'stain_eave_u_a': {'slot': 'decal', 'fits': 'upper plaster bay under its top plate', 'origin': 'bay bottom centre, outer face', 'note': 'plaster weathering, one step darker (bone.003)'},
    'stain_eave_u_b': {'slot': 'decal', 'fits': 'upper plaster bay under its top plate', 'origin': 'bay bottom centre, outer face', 'note': 'plaster weathering, one step darker (bone.003)'},
    'stain_eave_u_c': {'slot': 'decal', 'fits': 'upper plaster bay under its top plate', 'origin': 'bay bottom centre, outer face', 'note': 'plaster weathering, one step darker (bone.003)'},
    'stain_sill_u_a': {'slot': 'decal', 'fits': 'upper window bay', 'origin': 'bay bottom centre, outer face', 'note': 'plaster weathering, one step darker (bone.003)'},
    'stain_sill_u_b': {'slot': 'decal', 'fits': 'upper window bay', 'origin': 'bay bottom centre, outer face', 'note': 'plaster weathering, one step darker (bone.003)'},
    'stain_sill_u_c': {'slot': 'decal', 'fits': 'upper window bay', 'origin': 'bay bottom centre, outer face', 'note': 'plaster weathering, one step darker (bone.003)'},
    'window_grid_curtain_a': {'slot': 'insert', 'fits': 'window', 'origin': 'hole bottom centre', 'variant_of': 'window_grid_a', 'when': 'day', 'note': 'curtains drawn to either side behind the glass'},
    'window_grid_shutter_in_a': {'slot': 'insert', 'fits': 'window', 'origin': 'hole bottom centre', 'variant_of': 'window_grid_a', 'when': 'day', 'note': 'closed inner shutter boards behind the glass'},
    'window_grid_lit_a': {'slot': 'insert', 'fits': 'window', 'origin': 'hole bottom centre', 'variant_of': 'window_grid_a', 'when': 'lights on',
        'lights': [{'at': g(0, 0.30, 0.60), 'color': '#ffb468', 'intensity': 7, 'distance': 4.5}]},
    'wall_corner_out_a': {'slot': 'corner_outside', 'size': [1.25, 1.25, HG + 0.08], 'origin': 'outer corner of the footprint, ground',
        'outward': [[1, 0, 0], [0, 0, -1]], 'open': ['arm ends (half-posts)'], 'note': 'L segment, two half-bay arms; walls start 1.25 from the corner; rotate so the outward axes match the two walls',
        'decor': [{'name': 'corner_base', 'at': g(0.30, 0.30, 0.0), 'facing': [0.707, 0, -0.707]}]},
  },
}

# Thatch roof pieces fit exactly where their tile counterparts do: same metadata, other finish.
for k in list(META['pieces']):
    if k.startswith('roof_gable40_') and not k.endswith('noeave') or k == 'roof_gable40_s75_strip_noeave':
        META['pieces'][k.replace('roof_gable40_', 'roof_thatch40_')] = dict(META['pieces'][k], finish='thatch', thickness=0.40)
for k in [k for k in META['pieces'] if k.startswith('roof_gable40_')]:
    META['pieces'][k].setdefault('finish', 'tile')
META['pieces'].update({
    'wall_frame_plates_a': {'slot': 'frame', 'size': [2.5, HG], 'open': ['left', 'right'], 'note': 'top plate only: for stone or brick ground floors with no frame'},
    'wall_corner_out_stone_a': {'slot': 'corner_outside', 'size': [1.25, 1.25, HG], 'origin': 'outer corner of the footprint, ground',
        'outward': [[1, 0, 0], [0, 0, -1]], 'note': 'stone arms (role plaster, so a style maps its ground wall drawing) with dressed quoins'},
    'shopfront_bay_a': {'slot': 'wall_bay', 'size': [2.5, HG], 'open': ['left', 'right'], 'note': 'replaces frame + infill + plinth; opening 2.0 x 1.40 over a counter at 1.0',
        'decor': [{'name': 'over_shop', 'at': g(0, 0.20, 2.75), 'facing': OUT_DIR}, {'name': 'beside_door', 'at': g(-1.45, 0.26, 0.0), 'facing': OUT_DIR}]},
})
# ---------------------------------------------------------------- styles
# A style names the surface of every role a house piece has. Roles are the material names the
# pieces carry: timber 'wood', door planks 'wood.001', plaster 'bone', rubble 'stone', plinth
# 'stone.001', roof covering 'roof', shutters 'blue' (open) and 'red' (closed). Each maps to
# [ramp, drawing]; drawings are textures/d32/style/<drawing>@<ramp>.png. 'plaster' is per
# storey: ground and upper. 'frame' and 'roof_finish' pick geometry: 'post' = timber frame,
# 'plates' = top plate only with the stone corner; 'braces' adds the brace pieces to solid
# bays; roof_finish 'tile' or 'thatch' picks the roof piece family. Tiled roofs use the quiet roof ramps
# clay (from roof) and terra (from red), chroma <= 0.06 (kit 1.3, visibility.md rule 6).
def style(timber, plaster_g, plaster_u, roof, paint, rubble=('stone', 'rubble'), door=None, frame='post', braces=True, finish='tile', note=''):
    return {'timber': list(timber), 'plaster': {'ground': list(plaster_g), 'upper': list(plaster_u)}, 'rubble': list(rubble),
            'plinth': ['stone', 'ashlar'], 'roof': list(roof), 'door': list(door or ('wood', 'planks')),
            'shutter_open': [paint, 'planks'], 'shutter_closed': [paint, 'planks'],
            'frame': frame, 'braces': braces, 'roof_finish': finish, 'note': note}
META['roles'] = {'wood': 'timber', 'wood.001': 'door', 'bone': 'plaster', 'stone': 'rubble', 'stone.001': 'plinth', 'roof': 'roof', 'blue': 'shutter_open', 'red': 'shutter_closed'}
META['styles'] = {
    'oak_limewash': style(('wood', 'timber'), ('bone', 'plaster3'), ('bone', 'plaster3'), ('clay', 'tiles'), 'cloth',
        note='dark oak frame, warm white limewash, quiet terracotta, green shutters'),
    'stone_slate': style(('stone', 'timber'), ('stone', 'rubble'), ('bone', 'plaster3'), ('steel', 'slate'), 'blue', frame='plates', braces=False,
        note='rubble stone ground floor, weathered grey timber above, slate roof, blue shutters'),
    'brick_tar': style(('ink', 'timber'), ('roof', 'brick'), ('dirt', 'plaster3'), ('clay', 'tiles_dark'), 'pine', door=('pine', 'planks'),
        note='near-black frame with brick nogging below, ochre wash above, quiet dark terracotta, pine-green paint'),
    'thatch_pink': style(('wood', 'timber'), ('skin', 'plaster2'), ('skin', 'plaster2'), ('dirt', 'thatch'), 'blue', braces=False, finish='thatch',
        note='pink-washed cottage, few braces, straw thatch'),
    'boarded_shingle': style(('wood', 'timber'), ('wood', 'boards'), ('dirt', 'plaster3'), ('wood', 'shingle'), 'gold', rubble=('wood', 'boards'),
        note='vertical boarding below, ochre above, wood shingle roof, yellow paint'),
    'redtile_ochre': style(('dirt', 'timber'), ('dirt', 'plaster3'), ('dirt', 'plaster3'), ('terra', 'tiles'), 'red', door=('red', 'planks'),
        note='light-brown frame, ochre wash, quiet red tiles, red paint'),
}

# Colour blocking: each style's swatch of plaster, shutter-paint and door ramps. A generator picks
# one of each per house (neighbours never share both plaster and paint), so same-style houses
# read as different owners. Plaster swaps only where the style's plaster is a plaster drawing
# (brick, boards and rubble keep theirs). Every pair here has its drawing in textures/d32/style/. A plaster
# entry may name its drawing (ramp:drawing): skin and steel use the calmer plaster2 (CRITIQUE.md section 2).
SWATCH = {
    'oak_limewash':    {'plaster': ['bone', 'skin:plaster2', 'dirt'], 'paint': ['cloth', 'red', 'blue', 'pine'], 'door': ['wood', 'pine', 'red']},
    'stone_slate':     {'plaster': ['bone', 'steel:plaster2', 'skin:plaster2'], 'paint': ['blue', 'steel', 'pine', 'red'], 'door': ['wood', 'blue']},
    'brick_tar':       {'plaster': ['dirt', 'bone', 'skin:plaster2'], 'paint': ['pine', 'red', 'cloth'], 'door': ['pine', 'wood', 'red']},
    'thatch_pink':     {'plaster': ['skin:plaster2', 'bone', 'steel:plaster2'], 'paint': ['blue', 'cloth', 'purple'], 'door': ['wood', 'blue']},
    'boarded_shingle': {'plaster': ['dirt', 'bone', 'steel:plaster2'], 'paint': ['gold', 'red', 'pine'], 'door': ['wood', 'red']},
    'redtile_ochre':   {'plaster': ['dirt', 'skin:plaster2', 'bone'], 'paint': ['red', 'blue', 'pine'], 'door': ['red', 'wood', 'blue']},
}
for _k, _v in SWATCH.items(): META['styles'][_k]['swatch'] = _v

META['pieces'].update({
    'porch_gable_a': {'slot': 'extension', 'size': [2.44, 4.2], 'reach': 1.88, 'origin': 'wall outer face at ground, centred on the door', 'fits': 'door_2slice',
        'note': 'gabled porch, ridge perpendicular to the wall; posts on a stone floor'},
    'porch_stone_a': {'slot': 'extension', 'size': [2.74, 3.2], 'reach': 1.97, 'origin': 'host wall outer face at ground, bay centre', 'fits': 'wall_rubble_a',
        'note': 'gabled porch of granite rubble for the keeper\'s cottage: walls 2.5 x 1.8, a round-arched opening 0.90 x 1.95 with granite voussoirs, jambs, quoins and threshold, '
                'a dark inside; 45° roof (role roof: slate in stone_slate), eaves 1.62, ridge 3.20 under a one-storey 3.30 eave. Carries its own entrance: '
                'stand it in front of a plain rubble bay (wall_rubble_a), not the door slices',
        'decor': [{'name': 'door', 'at': g(0, 1.96, 0.10), 'facing': OUT_DIR}, {'name': 'beside_door', 'at': g(-0.95, 1.90, 0.0), 'facing': OUT_DIR},
                  {'name': 'gable_apex', 'at': g(0, 1.85, 2.45), 'facing': OUT_DIR}]},
    'porch_rubble_a': {'slot': 'extension', 'size': [2.74, 3.6], 'reach': 2.36, 'origin': 'host wall outer face at ground, door bay centre (the middle of wall_rubble_door_m)', 'fits': 'wall_rubble_door_m',
        'pitch': 50, 'host_pitch': PITCH,
        'note': 'the croft\'s front porch: rubble walls 2.5 x 2.0 over a rubble door bay (wall_rubble_door_l/m/r), a steep 50° slate roof (role roof) with its ridge running back from the face, '
                'sliding under the main 40° roof\'s eave (ridge 3.18, meeting the main eave\'s edge 0.45 out). The front gable stands up past the slates as a coped parapet: '
                'granite coping stepping up both rakes from kneelers to an apex stone, 3.6 at the top. A round-headed doorway 0.90 x 1.95 with granite voussoirs and jambs, '
                'quoins up the front corners, a granite step out front and a flagged floor inside at the house door\'s step (0.14). porch_stone_a is the plain-bay version with slates over its gable',
        'decor': [{'name': 'door', 'at': g(0, 2.18, 0.10), 'facing': OUT_DIR}, {'name': 'beside_door', 'at': g(-0.95, 2.10, 0.0), 'facing': OUT_DIR},
                  {'name': 'gable_apex', 'at': g(0, 2.04, 3.10), 'facing': OUT_DIR}]},
    'dormer_gable_a': {'slot': 'roof_extension', 'size': [2.2, 2.75], 'reach_in': 4.2, 'origin': 'roof wall line: host wall outer face at the wall-top height, dormer centre', 'pitch': 45, 'host_pitch': PITCH,
        'note': 'its own little gable is 45°; sits on a 40° roof of this kit with a half span of 4.2 or more (the s84 roof of a two-storey house; place it at wall_top(2)); needs no roof cut', 'decor': [{'name': 'under_window', 'at': g(0, -1.00, 1.65), 'facing': OUT_DIR}]},
    'dormer_gable_s100_a': {'slot': 'roof_extension', 'size': [2.2, 3.05], 'reach_in': 4.51, 'origin': 'roof wall line: host wall outer face at the wall-top height, dormer centre', 'pitch': 45, 'host_pitch': PITCH, 'fits': 'roof_gable40_s100_strip',
        'note': 'a taller dormer_gable_a with a two-light window 0.88 x 1.00 under a transom; its own 45° gable; front 1.0 behind the wall line; for the 10.0-span roof of a 4- or 5-storey house; needs no roof cut', 'decor': [{'name': 'under_window', 'at': g(0, -1.00, 1.65), 'facing': OUT_DIR}]},
    'dormer_gable_s75_a': {'slot': 'roof_extension', 'size': [1.9, 2.3], 'reach_in': 3.43, 'origin': 'roof wall line: host wall outer face at the wall-top height, dormer centre', 'pitch': 45, 'host_pitch': PITCH, 'fits': 'roof_gable40_s75_strip',
        'note': 'a smaller dormer_gable_a (window 0.60 x 0.60) whose ridge stays under the 7.5-span roof\'s apex; its own 45° gable; front 0.8 behind the wall line; needs no roof cut', 'decor': [{'name': 'under_window', 'at': g(0, -0.80, 1.35), 'facing': OUT_DIR}]},
    'dormer_hoist_a': {'slot': 'roof_extension', 'variant_of': 'dormer_gable_s100_a', 'size': [2.2, 3.05], 'reach': 1.7, 'reach_in': 4.51, 'origin': 'roof wall line: host wall outer face at the wall-top height, dormer centre', 'pitch': 45, 'host_pitch': PITCH, 'fits': 'roof_gable40_s100_strip',
        'note': "a merchant's attic loading dormer: the s100 dormer with a two-leaf loading door 0.84 x 1.40 and a hoist beam out of its gable, 1.7 past the front (0.7 past the wall line, clear of the eave), with a pulley block, rope and a crate on the hook; needs no roof cut"},
    'chimney_gable_s75_a': {'slot': 'chimney', 'size': [1.8, round(CH75 + 0.36, 2)], 'origin': 'end wall outer face at ground, centred', 'fits': 'roof_gable40_s75_end',
        'decor': [{'name': 'smoke', 'at': g(-0.22, 0.425, CH75 + 0.36), 'facing': [0, 1, 0]}, {'name': 'smoke', 'at': g(0.22, 0.425, CH75 + 0.36), 'facing': [0, 1, 0]}]},
    'chimney_gable_s84_a': {'slot': 'chimney', 'size': [1.8, round(CH84 + 0.36, 2)], 'origin': 'lower end wall outer face at ground, centred (stack clears the 0.45 jetty)', 'fits': 'roof_gable40_s84_end',
        'decor': [{'name': 'smoke', 'at': g(-0.22, 0.425 + 0.45, CH84 + 0.36), 'facing': [0, 1, 0]}, {'name': 'smoke', 'at': g(0.22, 0.425 + 0.45, CH84 + 0.36), 'facing': [0, 1, 0]}]},
    'leanto_bay_a': {'slot': 'extension', 'size': [2.5, HG - 0.20], 'reach': 2.85, 'open': ['left', 'right'], 'origin': 'host wall outer face at ground, bay centre',
        'note': 'single-slope roof from HG - 0.3 at the wall to 2.2 at the eave; runs of bays close with leanto_end_a'},
    'leanto_end_a': {'slot': 'extension_end', 'size': [2.5, HG - 0.18], 'origin': 'host wall outer face at ground, on the run end line'},
    'stair_ext_wood_a': {'slot': 'extension', 'size': [4.2, round(HG + JETTY_RISE + 0.20 + 1.0, 2)], 'reach': 1.25, 'origin': 'ground below the landing wall edge, on the upper wall face plane; flight runs down along +X',
        'note': 'landing at HG + 0.40 = 3.70 (upper floor of a two-storey house); reaches door_upper_a'},
    'door_upper_a': {'slot': 'insert', 'fits': 'infill_plaster_u__solid', 'storey': 'upper', 'origin': 'upper bay origin', 'note': 'framed plank door for the external stair'},
    'balcony_u_a': {'slot': 'extension', 'storey': 'upper', 'fits': 'door_upper_a', 'size': [2.24, 2.47], 'reach': 1.14, 'origin': 'upper bay origin (as door_upper_a): bottom centre of the upper wall\'s outer face, at the upper floor',
        'note': 'timber balcony in front of an upper door: plank deck 2.2 x 0.9 (door role) at the threshold, three joists and two raking brackets, rail 1.1 with balusters 0.12 at 0.30. '
                'The brackets run back to 0.50 behind the face: buried in a flush front, they reach the lower wall under a 0.45 jetty',
        'decor': [{'name': 'deck', 'at': g(x_, 0.80, 0.21), 'facing': [0, 1, 0]} for x_ in (-0.75, 0.75)] +
                 [{'name': 'flag', 'at': g(x_, 1.12, 1.37), 'facing': OUT_DIR} for x_ in (-1.05, 1.05)]},
    'balcony_u_stone_a': {'slot': 'extension', 'storey': 'upper', 'variant_of': 'balcony_u_a', 'fits': 'wall_ashlar_u_a', 'size': [2.36, 2.30], 'reach': 1.07, 'origin': 'upper bay origin: bottom centre of the upper wall\'s outer face, at the upper floor',
        'note': 'dressed stone balcony (plinth role) for ashlar fronts: slab 2.3 x 0.9, deck top 0.24 (over the string course), two corbels of three stepped courses into the wall below, '
                'balusters 0.12 swelling to 0.18, end piers with caps; rail top 1.1 over the deck. Flush fronts only (no jetty)',
        'decor': [{'name': 'deck', 'at': g(x_, 0.45, 0.24), 'facing': [0, 1, 0]} for x_ in (-0.70, 0.70)] +
                 [{'name': 'post_top', 'at': g(x_, 0.85, 1.44), 'facing': [0, 1, 0]} for x_ in (-1.03, 1.03)]},
})

# Hip ends, L corners, the wide span and the inside wall corner
for fam, fin in (('gable40', 'tile'), ('thatch40', 'thatch')):
    for tag, span in (('s50', 5.0), ('s75', 7.5), ('s84', 8.4), ('s100', 10.0)):
        META['pieces'][f'roof_{fam}_{tag}_hip'] = {'slot': 'roof_hip', 'pitch': PITCH, 'span': span, 'finish': fin, 'size': [span / 2 + 0.45, span],
            'origin': 'end wall outer face plane at the ridge line, wall-top height (as the gable end)', 'replaces': f'roof_{fam}_{tag}_end',
            'covers_inward': span / 2, 'note': 'hipped end: the strips stop span/2 in from the end wall (a gable end covers 1.25)'}
    for tag, span in (('s50', 5.0), ('s75', 7.5), ('s100', 10.0)):
        for hand, desc in (('l', 'main range from -X, wing toward +Y in Blender (glTF -Z); outer hip on the +X side'),
                           ('r', 'mirrored: main range from +X, wing toward glTF -Z; outer hip on the -X side')):
            META['pieces'][f'roof_{fam}_{tag}_corner_{hand}'] = {'slot': 'roof_corner', 'pitch': PITCH, 'span': span, 'finish': fin, 'size': [span + 1.25 + 0.45, span + 1.25 + 0.45],
                'origin': 'centre of the square where two equal-span ranges cross, wall-top height', 'reach': 1.25,
                'note': f'L junction of two ranges of span {span}: {desc}. It reaches 1.25 past the square along both ranges; strips continue from there.'}
    META['pieces'][f'roof_{fam}_s100_strip'] = {'slot': 'roof', 'size': [2.5, 10.0], 'pitch': PITCH, 'span': 10.0, 'finish': fin, 'origin': 'ridge line on the wall-top plane', 'open': ['left', 'right']}
    META['pieces'][f'roof_{fam}_s100_strip_b'] = {'slot': 'roof', 'variant_of': f'roof_{fam}_s100_strip', 'size': [2.5, 10.0], 'pitch': PITCH, 'span': 10.0, 'finish': fin, 'origin': 'ridge line on the wall-top plane', 'open': ['left', 'right'], 'note': 'tile drawing offset 2.5'}
    META['pieces'][f'roof_{fam}_s100_strip_c'] = {'slot': 'roof', 'variant_of': f'roof_{fam}_s100_strip', 'size': [2.5, 10.0], 'pitch': PITCH, 'span': 10.0, 'finish': fin, 'origin': 'ridge line on the wall-top plane', 'open': ['left', 'right'], 'note': 'tile drawing offset 5.0'}
    META['pieces'][f'roof_{fam}_s100_end'] = {'slot': 'roof_gable', 'size': [1.55, 10.0], 'pitch': PITCH, 'span': 10.0, 'finish': fin, 'origin': 'end wall outer face plane at the ridge line, wall-top height'}
for fam, fin in (('gable40', 'tile'), ('thatch40', 'thatch')):
    for tag, span in (('s50', 5.0), ('s75', 7.5), ('s100', 10.0)):
        META['pieces'][f'roof_{fam}_{tag}_firewall'] = {'slot': 'roof_party', 'pitch': PITCH, 'span': span, 'finish': fin, 'size': [0.48, span + 1.0],
            'origin': 'the party wall plane at the ridge line, wall-top height', 'note': 'masonry fin over a party wall between two terraced roofs, 0.35 above the finish, with a coping; a ridge stack may stand on it'}
META['holes'].update({
    'door_arched': {'width': 1.2, 'height': 2.7, 'sill': 0.15, 'head': 'semicircle r 0.6', 'bottom_centre': [0, 0.15, 0]},
    'lancet': {'width': 0.6, 'height': 1.6, 'sill': 1.3, 'head': 'pointed (two arcs r 0.6)', 'bottom_centre': [0, 1.3, 0]},
    'barn_door': {'width': 3.0, 'height': 2.8, 'sill': 0.0, 'note': 'two bays; the piece origin is the join between them', 'bottom_centre': [0, 0, 0]},
    'stable_door': {'width': 1.2, 'height': 2.2, 'sill': 0.0, 'note': 'in the front of leanto_bay_door_a, 2.40 out from the host wall', 'bottom_centre': [0, 0, -2.40]},
})
META['pieces'].update({
    'wall_door_arched_a': {'slot': 'wall_slice', 'size': [2.5, HG], 'hole': 'door_arched', 'open': ['left', 'right'], 'origin': 'bay bottom centre, outer face', 'note': 'masonry bay (role plaster: the style\'s ground wall), voussoirs and jambs; replaces frame, infill and plinth'},
    'wall_lancet_a': {'slot': 'wall_slice', 'size': [2.5, HG], 'hole': 'lancet', 'open': ['left', 'right'], 'origin': 'bay bottom centre, outer face'},
    'wall_ashlar_u_a': {'slot': 'wall_slice', 'storey': 'upper', 'size': [2.5, HU], 'hole': None, 'open': ['left', 'right'], 'origin': 'bottom centre of the upper wall\'s outer face, at the upper floor',
        'note': 'masonry upper bay (role plaster: the style\'s ground wall), string course 0.20 proud at the floor line; replaces wall_frame_post_u + infill_plaster_u__solid'},
    'wall_ashlar_u_window_a': {'slot': 'wall_slice', 'storey': 'upper', 'variant_of': 'wall_ashlar_u_a', 'size': [2.5, HU], 'hole': 'window', 'open': ['left', 'right'], 'origin': 'bottom centre of the upper wall\'s outer face, at the upper floor',
        'note': 'window 1.00 x 1.20 at sill 1.00 (as hole_window_u) in a dressed surround; window_grid_a and the shutters fit; replaces wall_frame_post_u + infill_plaster_u__hole_window + hole_window_u',
        'decor': [{'name': 'under_window', 'at': g(0, 0.10, 1.00), 'facing': OUT_DIR}]},
    'wall_corner_out_ashlar_u_a': {'slot': 'corner_outside', 'storey': 'upper', 'size': [1.25, 1.25, HU], 'origin': 'upper footprint outer corner, at the upper floor',
        'outward': [[1, 0, 0], [0, 0, -1]], 'note': 'masonry arms (role plaster) with dressed quoins and the string course; arms 1.25: an ashlar storey stands flush, no jetty'},
    'window_lancet_a': {'slot': 'insert', 'fits': 'lancet', 'origin': 'hole bottom centre', 'note': 'leaded glass in an iron frame'},
    'wall_passage_a': {'slot': 'wall_double', 'variant_of': 'wall_barn_doorway_a', 'size': [5.0, HG], 'hole': 'barn_door', 'open': ['left', 'right'], 'origin': 'the join between its two bays, outer face, at ground', 'note': 'a passage through the building (pend, carriage arch): no dark inside; use the same piece front and back'},
    'wall_barn_doorway_a': {'slot': 'wall_double', 'size': [5.0, HG], 'hole': 'barn_door', 'open': ['left', 'right'], 'origin': 'the join between its two bays, outer face, at ground', 'note': 'replaces two bays (frame, infill, plinth); leaves are the landmarks family\'s barn_doors_a'},
    'leanto_bay_door_a': {'slot': 'extension', 'variant_of': 'leanto_bay_a', 'size': [2.5, HG - 0.20], 'reach': 2.85, 'hole': 'stable_door', 'open': ['left', 'right'], 'origin': 'host wall outer face at ground, bay centre'},
})
META['pieces'].update({
    'wall_ashlar_a': {'slot': 'wall_bay', 'size': [2.5, HG], 'hole': None, 'open': ['left', 'right'], 'origin': 'bay bottom centre, outer face',
        'note': 'dressed-stone ground bay (role plinth: ashlar in every style) with its own plinth, a sill course at 1.36-1.48 and a top course 0.12 proud; replaces frame + infill + plinth. Pairs with wall_ashlar_u_a upstairs',
        'decor': [{'name': 'wall_base', 'at': g(0, 0.26, 0.48), 'facing': OUT_DIR}]},
    'wall_ashlar_window_a': {'slot': 'wall_bay', 'variant_of': 'wall_ashlar_a', 'size': [2.5, HG], 'hole': 'window', 'open': ['left', 'right'], 'origin': 'bay bottom centre, outer face',
        'note': 'window 1.00 x 1.20 at sill 1.50 (as hole_window) in a dressed surround with a keystone; window_grid_a and shutters_closed_plank_b fit (open shutters stand 0.14 off the stone face); replaces frame + infill + plinth + hole_window',
        'decor': [{'name': 'under_window', 'at': g(0, 0.0, 1.50), 'facing': OUT_DIR},
                  {'name': 'beside_window_l', 'at': g(0.88, 0.06, 1.50), 'facing': OUT_DIR},
                  {'name': 'beside_window_r', 'at': g(-0.88, 0.06, 1.50), 'facing': OUT_DIR},
                  {'name': 'wall_base', 'at': g(0, 0.26, 0.48), 'facing': OUT_DIR}]},
    'wall_ashlar_door_l': {'slot': 'wall_slice', 'size': [1.25, HG], 'open': ['right'], 'pair': 'wall_ashlar_door_r', 'origin': 'slice bottom centre, outer face',
        'note': 'left as seen from outside; the door_2slice opening (1.43 x 2.60 at 0.15) as door_slice_l, so door_plank_l fits; dressed jamb and lintel',
        'decor': [{'name': 'beside_door', 'at': g(0.40, 0.26, 0.0), 'facing': OUT_DIR}, {'name': 'over_door_lamp', 'at': g(0.40, 0.08, 2.60), 'facing': OUT_DIR}]},
    'wall_ashlar_door_m': {'slot': 'wall_slice', 'size': [1.25, HG], 'open': ['left', 'right'], 'repeat': True, 'origin': 'slice bottom centre, outer face',
        'note': 'widens an ashlar door by 1.25, as door_slice_m; door_plank_m fits'},
    'wall_ashlar_door_r': {'slot': 'wall_slice', 'size': [1.25, HG], 'open': ['left'], 'pair': 'wall_ashlar_door_l', 'origin': 'slice bottom centre, outer face',
        'note': 'right as seen from outside, as door_slice_r; door_plank_r fits',
        'decor': [{'name': 'beside_door', 'at': g(-0.40, 0.26, 0.0), 'facing': OUT_DIR}, {'name': 'over_door_lamp', 'at': g(-0.40, 0.08, 2.60), 'facing': OUT_DIR}]},
    'wall_corner_out_ashlar_a': {'slot': 'corner_outside', 'size': [1.25, 1.25, HG], 'origin': 'outer corner of the footprint, ground',
        'outward': [[1, 0, 0], [0, 0, -1]], 'note': 'dressed-stone arms 1.25 with the plinth, sill and top courses wrapped round and quoins up the corner; the ground match for wall_corner_out_ashlar_u_a',
        'decor': [{'name': 'corner_base', 'at': g(0.30, 0.30, 0.0), 'facing': [0.707, 0, -0.707]}]},
    'wall_ashlar_end_l': {'slot': 'wall_end', 'size': [0.34, HG + 0.04], 'origin': 'the run end line, outer face; extends outward to the viewer\'s left', 'closes': 'the left end of a straight ashlar run'},
    'wall_ashlar_end_r': {'slot': 'wall_end', 'size': [0.34, HG + 0.04], 'origin': 'the run end line, outer face; extends to the viewer\'s right', 'closes': 'the right end of a straight ashlar run'},
    'wall_arcade_a': {'slot': 'wall_bay', 'size': [2.5, HG], 'depth': 2.80, 'hole': None, 'open': ['left', 'right'], 'origin': 'bay bottom centre, outer face (the upper storeys stand on it)',
        'note': 'open stone arcade bay: a round arch 2.0 wide (spring 1.95, apex 2.95) between half-piers (0.50 piers between neighbours), a plastered barrel vault running along the run (2.30 at its sides, 3.17 at the crown), a flagged floor 0.12 up and the real wall 2.50 behind the face with a shut shop door; replaces frame + infill + plinth. Ends: wall_arcade_end_l / _r. Pairs with wall_ashlar_u_a upstairs',
        'decor': [{'name': 'stall', 'at': g(0, -1.40, 0.12), 'facing': OUT_DIR}, {'name': 'vault_hang', 'at': g(0, -1.40, 3.17), 'facing': [0, -1, 0]}, {'name': 'pier_l', 'at': g(1.25, 0.16, 0.0), 'facing': OUT_DIR}]},
    'wall_arcade_b': {'slot': 'wall_bay', 'variant_of': 'wall_arcade_a', 'size': [2.5, HG], 'depth': 2.80, 'hole': None, 'open': ['left', 'right'], 'origin': 'bay bottom centre, outer face (the upper storeys stand on it)',
        'note': 'as wall_arcade_a with a pointed arch (two arcs r 1.4, spring 1.70, apex 3.04)',
        'decor': [{'name': 'stall', 'at': g(0, -1.40, 0.12), 'facing': OUT_DIR}, {'name': 'vault_hang', 'at': g(0, -1.40, 3.17), 'facing': [0, -1, 0]}, {'name': 'pier_l', 'at': g(1.25, 0.16, 0.0), 'facing': OUT_DIR}]},
    'wall_arcade_end_l': {'slot': 'wall_end', 'size': [0.34, HG + 0.04], 'depth': 2.80, 'origin': 'the run end line, outer face; extends outward to the viewer\'s left', 'closes': 'the left end of an arcade run: a dressed pier and a solid side wall back to the real wall'},
    'wall_arcade_end_r': {'slot': 'wall_end', 'size': [0.34, HG + 0.04], 'depth': 2.80, 'origin': 'the run end line, outer face; extends to the viewer\'s right', 'closes': 'the right end of an arcade run: a dressed pier and a solid side wall back to the real wall'},
    'door_hall_double_a': {'slot': 'wall_bay', 'size': [2.5, 3.60], 'hole': None, 'open': ['left', 'right'], 'origin': 'bay bottom centre, outer face',
        'note': 'grand double door, leaves built in: opening 2.0 x 2.75 under a round head (springing 1.90) between dressed pilasters, a keystone and a coat-of-arms panel rising to 3.60 in front of an ashlar upper storey\'s string course (not under a jetty). Replaces frame + infill + plinth in an ashlar ground run (wall_ashlar_a). Pairs with step_perron_a',
        'decor': [{'name': 'beside_door', 'at': g(-1.12, 0.34, 0.0), 'facing': OUT_DIR}, {'name': 'beside_door', 'at': g(1.12, 0.34, 0.0), 'facing': OUT_DIR},
                  {'name': 'over_door_lamp', 'at': g(-1.12, 0.12, 2.40), 'facing': OUT_DIR}, {'name': 'over_door_lamp', 'at': g(1.12, 0.12, 2.40), 'facing': OUT_DIR}]},
    'door_hall_double_tall_a': {'slot': 'wall_bay', 'variant_of': 'door_hall_double_a', 'size': [2.5, 4.60], 'hole': None, 'open': ['left', 'right'], 'origin': 'bay bottom centre, outer face',
        'note': 'the Hall of Callings\' door, 1.5 storeys: opening 2.0 x 3.20 (springing 2.35) in a frontispiece 0.44 proud, leaves in front of the upper string course; entablature at 3.60-3.80 and an arms panel with scrolls to 4.60, over an ashlar upper bay. Replaces frame + infill + plinth in an ashlar ground run. Pairs with step_perron_a',
        'decor': [{'name': 'beside_door', 'at': g(-1.12, 0.64, 0.0), 'facing': OUT_DIR}, {'name': 'beside_door', 'at': g(1.12, 0.64, 0.0), 'facing': OUT_DIR},
                  {'name': 'over_door_lamp', 'at': g(-1.12, 0.42, 2.60), 'facing': OUT_DIR}, {'name': 'over_door_lamp', 'at': g(1.12, 0.42, 2.60), 'facing': OUT_DIR}]},
    'wall_stone_ruin_a': {'slot': 'wall_bay', 'size': [2.5, 3.05], 'hole': 'lancet', 'open': ['left', 'right'], 'origin': 'bay bottom centre, outer face', 'ruin': True,
        'note': 'ruined rubble bay for a roofless building: the lancet (as wall_lancet_a) still whole under a hump of masonry, the top broken in steps to 2.55 (left) and 1.80 (right), the sill chipped; no top plate, no glazing. Body role rubble, so stone_slate and unstyled both read as rubble. Replaces wall_lancet_a or a frame + infill + plinth bay',
        'edges': {'left': 2.55, 'right': 1.80},
        'decor': [{'name': 'wall_base', 'at': g(-0.80, 0.26, 0.48), 'facing': OUT_DIR}]},
    'wall_stone_ruin_b': {'slot': 'wall_bay', 'variant_of': 'wall_stone_ruin_a', 'size': [2.5, 2.95], 'open': ['left', 'right'], 'origin': 'bay bottom centre, outer face', 'ruin': True,
        'note': 'ruined bay with the ground window hole (1.00 wide, sill 1.50) whose head has fallen: a notch open to the sky between a tall left jamb and a lower right one; chipped sill. Top 2.45 / 2.95 / 2.30 / 2.05',
        'edges': {'left': 2.45, 'right': 2.05},
        'decor': [{'name': 'wall_base', 'at': g(0, 0.26, 0.48), 'facing': OUT_DIR}]},
    'wall_stone_ruin_c': {'slot': 'wall_bay', 'variant_of': 'wall_stone_ruin_a', 'size': [2.5, 2.35], 'hole': None, 'open': ['left', 'right'], 'origin': 'bay bottom centre, outer face', 'ruin': True,
        'note': 'solid ruined bay knocked down further: the top falls from 2.35 to a dip at 1.55 and rises to 2.10, a fallen stone in the dip',
        'edges': {'left': 2.35, 'right': 2.10},
        'decor': [{'name': 'wall_base', 'at': g(0, 0.26, 0.48), 'facing': OUT_DIR}]},
    'wall_corner_out_stone_ruin_a': {'slot': 'corner_outside', 'size': [1.25, 1.25, 1.88], 'origin': 'outer corner of the footprint, ground', 'ruin': True,
        'outward': [[1, 0, 0], [0, 0, -1]], 'note': 'broken outside corner, as wall_corner_out_stone_a knocked down to a low wall: quoins to 1.88 at the angle, the arms stepping down to 1.20 and 0.95 at their ends; plinth round both arms',
        'decor': [{'name': 'corner_base', 'at': g(0.30, 0.30, 0.0), 'facing': [0.707, 0, -0.707]}]},
})
# Stepped gables: replace a roof end (roof_gable40_s100_end / _s75_end) in its frame and carry the roof's last 1.25
for nm, span, note in (('gable_stepped_s100_a', 10.0, 'crow steps (6 a side), stone copings, a ball finial on the apex; a loft window pair and one in the apex step'),
                       ('gable_stepped_s100_b', 10.0, 'crow steps with a loading door in the apex step and a hoist beam over it (merchant houses)'),
                       ('gable_stepped_s100_c', 10.0, 'scrolled (Flemish) outline: two curved tiers with ball finials and a round pediment'),
                       ('gable_stepped_s75_a', 7.5, 'crow steps (5 a side) for a 7.5 span, as gable_stepped_s100_a')):
    META['pieces'][nm] = {'slot': 'roof_gable', 'pitch': PITCH, 'span': span, 'finish': 'tile', 'size': [1.31, round(span + 1.0, 2)],
        'origin': 'end wall outer face plane at the ridge line, wall-top height (as the gable end)', 'replaces': f'roof_gable40_s{int(span * 10)}_end',
        'covers_inward': 1.25, 'apex': round(roof_apex(span), 3),
        **({'variant_of': 'gable_stepped_s100_a'} if nm[-1] != 'a' else {}),
        'note': note + '. Masonry gable (role plaster: the style\'s wall), 0.30 thick, standing on the end wall; each step 0.5 above the roof; '
                'corbelled kneelers cover the eave. Pairs with wall_ashlar_u_a, or a brick style on timber storeys'}
META['pieces']['gable_ruin_a'] = {'slot': 'roof_gable', 'pitch': PITCH, 'span': 7.5, 'size': [0.42, 7.7], 'ruin': True,
    'origin': 'end wall outer face plane at the ridge line, wall-top height (as the gable end)', 'replaces': 'roof_gable40_s75_end',
    'note': 'a roofless chapel\'s stone gable: a rubble triangle 0.30 thick whose raking top is the lost 40° roof\'s top surface, '
            'standing on the end wall where the roof end was (no roof carried). An empty bell-cote at the apex (piers, a round-headed '
            'opening 0.60 wide, a coped cap, the cross broken to a stub), a small lancet below it, kneelers at both feet. The left rake keeps '
            'its copings but for one slipped stone; the right has lost a bite of masonry above its middle. Pairs with wall_stone_ruin_a-c and '
            'the end wall\'s lancet bays; 3.3 + its height from the ground on a one-storey end wall'}
# Granite rubble set (request wall_rubble_a): the ashlar set's slots and origins in unplastered fieldstone
META['holes']['window_small'] = {'width': 0.8, 'height': 1.0, 'sill': 1.5, 'note': 'glazing built in, 0.22 back in the wall (a deep reveal)', 'bottom_centre': [0, 1.5, 0]}
_RUB = 'granite rubble (role rubble, so a style maps it) with a footing of big flat stones and single fieldstones proud of the face; dressings in granite (stone.216, never restyled)'
META['pieces'].update({
    'wall_rubble_a': {'slot': 'wall_bay', 'size': [2.5, HG], 'hole': None, 'open': ['left', 'right'], 'origin': 'bay bottom centre, outer face',
        'note': _RUB + ', one long granite through-stone; replaces frame + infill + plinth. No timber, no plaster: the island\'s chapel and keeper\'s cottage',
        'decor': [{'name': 'wall_base', 'at': g(0, 0.05, 0.30), 'facing': OUT_DIR}]},
    'wall_rubble_half_a': {'slot': 'wall_bay', 'variant_of': 'wall_rubble_a', 'size': [1.25, HG], 'hole': None, 'open': ['left', 'right'], 'origin': 'half-bay bottom centre, outer face',
        'note': _RUB + ', half a bay (1.25): with the door slices between two of these a 2.5 doorway sits centred in a 5.0 wall between corners',
        'decor': [{'name': 'wall_base', 'at': g(0, 0.05, 0.30), 'facing': OUT_DIR}]},
    'wall_rubble_b': {'slot': 'wall_bay', 'variant_of': 'wall_rubble_a', 'size': [2.5, HG], 'hole': None, 'open': ['left', 'right'], 'origin': 'bay bottom centre, outer face',
        'note': 'as wall_rubble_a with other stones and two through-stones, so a run doesn\'t repeat',
        'decor': [{'name': 'wall_base', 'at': g(0, 0.05, 0.30), 'facing': OUT_DIR}]},
    'wall_rubble_window_a': {'slot': 'wall_bay', 'variant_of': 'wall_rubble_a', 'size': [2.5, HG], 'hole': 'window_small', 'open': ['left', 'right'], 'origin': 'bay bottom centre, outer face',
        'note': 'a small window 0.80 x 1.00 at sill 1.50, deep set (four-pane glazing 0.22 back) under a long granite lintel, granite sill and jamb stones; the glazing is built in, so window_grid_a doesn\'t fit',
        'decor': [{'name': 'under_window', 'at': g(0, 0.08, 1.50), 'facing': OUT_DIR}, {'name': 'wall_base', 'at': g(0, 0.05, 0.30), 'facing': OUT_DIR}]},
    'wall_rubble_door_l': {'slot': 'wall_slice', 'size': [1.25, HG], 'open': ['right'], 'pair': 'wall_rubble_door_r', 'origin': 'slice bottom centre, outer face',
        'note': 'left as seen from outside; the door_2slice opening (1.43 x 2.60 at 0.15) as door_slice_l, so door_plank_l fits; rough granite jamb, step and a long lintel',
        'decor': [{'name': 'beside_door', 'at': g(0.40, 0.30, 0.0), 'facing': OUT_DIR}, {'name': 'over_door_lamp', 'at': g(0.40, 0.08, 2.60), 'facing': OUT_DIR}]},
    'wall_rubble_door_m': {'slot': 'wall_slice', 'size': [1.25, HG], 'open': ['left', 'right'], 'repeat': True, 'origin': 'slice bottom centre, outer face',
        'note': 'widens a rubble door by 1.25, as door_slice_m; door_plank_m fits'},
    'wall_rubble_door_r': {'slot': 'wall_slice', 'size': [1.25, HG], 'open': ['left'], 'pair': 'wall_rubble_door_l', 'origin': 'slice bottom centre, outer face',
        'note': 'right as seen from outside, as door_slice_r; door_plank_r fits',
        'decor': [{'name': 'beside_door', 'at': g(-0.40, 0.30, 0.0), 'facing': OUT_DIR}, {'name': 'over_door_lamp', 'at': g(-0.40, 0.08, 2.60), 'facing': OUT_DIR}]},
    'wall_corner_out_rubble_a': {'slot': 'corner_outside', 'size': [1.25, 1.25, HG], 'origin': 'outer corner of the footprint, ground',
        'outward': [[1, 0, 0], [0, 0, -1]], 'note': 'rubble arms 1.25 with the footing and proud stones, big granite quoins (0.62 / 0.38) up the angle from the ground to the wall top',
        'decor': [{'name': 'corner_base', 'at': g(0.30, 0.30, 0.0), 'facing': [0.707, 0, -0.707]}]},
    'wall_rubble_end_l': {'slot': 'wall_end', 'size': [0.35, HG + 0.04], 'origin': 'the run end line, outer face; extends outward to the viewer\'s left', 'closes': 'the left end of a straight rubble run'},
    'wall_rubble_end_r': {'slot': 'wall_end', 'size': [0.35, HG + 0.04], 'origin': 'the run end line, outer face; extends to the viewer\'s right', 'closes': 'the right end of a straight rubble run'},
    'gable_rubble_s75_a': {'slot': 'roof_gable', 'pitch': PITCH, 'span': 7.5, 'finish': 'tile', 'size': [1.55, 7.5], 'apex': round(roof_apex(7.5), 3),
        'origin': 'end wall outer face plane at the ridge line, wall-top height (as the gable end)', 'replaces': 'roof_gable40_s75_end', 'covers_inward': 1.25,
        'note': 'roof_gable40_s75_end with a rubble gable triangle (role rubble) in place of the plaster and timbers, no barge boards, granite kneelers and through-stones. The gable for a wall_rubble_* house'},
})
# slices (kit 1.5, CONVENTIONS "Spanning pieces: slices"): the arcade was always built as a run: bays (mids,
# one arch each between half piers) closed by end caps outside the run's ends
for _k in ('wall_arcade_a', 'wall_arcade_b'): META['pieces'][_k].update(slice_meta('mid', 'wall_arcade', 2.5))
META['pieces']['wall_arcade_end_l'].update(slice_meta('cap_l', 'wall_arcade', 0.0))
META['pieces']['wall_arcade_end_r'].update(slice_meta('cap_r', 'wall_arcade', 0.0))
META['pieces']['wall_corner_in_a'] = {'slot': 'corner_in', 'size': [1.25, HG], 'origin': 'the inside corner, outer face planes, at ground',
    'note': 'arms 1.25 along both walls; outer faces +X and -Z (glTF), like wall_corner_out_a, but the outside is the quadrant between them'}

# The narrow 2.5 span (tile only): as the s50 set, plus a no-eave strip as s75's
S25 = {'pitch': PITCH, 'span': 2.5, 'finish': 'tile'}
META['pieces'].update({
    'roof_gable40_s25_strip': {'slot': 'roof', 'size': [2.5, 2.5], **S25, 'origin': 'ridge line on the wall-top plane', 'open': ['left', 'right'],
        'note': 'a 2.5-deep range (shop rows, booths, gatehouse rooms): two corners and no bay between on the end walls'},
    'roof_gable40_s25_strip_b': {'slot': 'roof', 'variant_of': 'roof_gable40_s25_strip', 'size': [2.5, 2.5], **S25, 'origin': 'ridge line on the wall-top plane', 'open': ['left', 'right'], 'note': 'tile drawing offset 2.5'},
    'roof_gable40_s25_strip_c': {'slot': 'roof', 'variant_of': 'roof_gable40_s25_strip', 'size': [2.5, 2.5], **S25, 'origin': 'ridge line on the wall-top plane', 'open': ['left', 'right'], 'note': 'tile drawing offset 5.0'},
    'roof_gable40_s25_strip_noeave': {'slot': 'roof', 'variant_of': 'roof_gable40_s25_strip', 'size': [2.5, 2.5], **S25, 'origin': 'ridge line on the wall-top plane', 'open': ['left', 'right'],
        'note': 'front slope stops at the wall line: use under a cross gable or against a taller front'},
    'roof_gable40_s25_end': {'slot': 'roof_gable', 'size': [1.55, 2.5], **S25, 'origin': 'end wall outer face plane at the ridge line, wall-top height',
        'open': ['inward'], 'note': 'king post only (no collar: the gable is too narrow for one)'},
    'roof_gable40_s25_hip': {'slot': 'roof_hip', **S25, 'size': [1.7, 2.5], 'origin': 'end wall outer face plane at the ridge line, wall-top height (as the gable end)',
        'replaces': 'roof_gable40_s25_end', 'covers_inward': 1.25, 'note': 'hipped end: the strips stop span/2 = 1.25 in from the end wall, as for the gable end'},
    'roof_gable40_s25_firewall': {'slot': 'roof_party', **S25, 'size': [0.48, 3.5], 'origin': 'the party wall plane at the ridge line, wall-top height',
        'note': 'masonry fin over a party wall between two terraced roofs, 0.35 above the finish, with a coping; a ridge stack may stand on it'},
})

# Pent roofs (s25, s50): one slope, high on the street wall. apex = the tile slab's top at the high (front) edge.
for tag, span in (('s25', 2.5), ('s50', 5.0)):
    D2 = span / 2; TSp = 0.16 / math.cos(math.radians(PITCH))
    U = lambda y: ROOF_LIFT + (y + D2) * TPR
    P = {'pitch': PITCH, 'span': span, 'finish': 'tile', 'shape': 'pent', 'high_side': 'front', 'apex': round(U(D2) + TSp, 3)}
    rise = round(U(D2), 2)
    META['pieces'].update({
        f'roof_pent40_{tag}_strip': {'slot': 'roof', 'size': [2.5, span], **P, 'origin': 'span centre line on the wall-top plane (front wall outer face at +span/2, the high side)',
            'open': ['left', 'right'],
            'decor': [{'name': 'under_eave', 'at': g(0, -D2, -0.45), 'facing': [0, 0, 1]},
                      {'name': 'roof_edge', 'at': g(0, -(D2 + 0.45), round(U(-(D2 + 0.45)) + TSp + 0.05, 3)), 'facing': [0, 0, 1]}],
            'note': f'a single-pitch (pent) main roof for a {span}-deep range whose back faces a yard or court: the front wall carries on {rise} above the wall top '
                    'as a timbered plaster band to a fascia (the roof line), so from the street the slope is never seen; the back is one full slope to a 0.45 eave. '
                    f'Ends: roof_pent40_{tag}_end_l / _r'},
        f'roof_pent40_{tag}_end_l': {'slot': 'roof_gable', 'size': [1.61, span], **P, 'side': 'l', 'origin': 'end wall outer face plane at the span centre line, wall-top height; the building in -X',
            'open': ['inward'], 'note': 'left end as seen from the street: the plaster cheek over the end wall (low at the back, high at the front), a corner post, the 0.30 verge and barge board; covers the last 1.25 inward like a gable end'},
        f'roof_pent40_{tag}_end_r': {'slot': 'roof_gable', 'size': [1.61, span], **P, 'side': 'r', 'origin': 'end wall outer face plane at the span centre line, wall-top height; the building in +X',
            'open': ['inward'], 'note': f'right end as seen from the street: roof_pent40_{tag}_end_l mirrored'},
    })
# Flat roof tiles (request roof_flat_parapet_a, city-study): 2.5 x 2.5 on the footprint's 2.5 grid, origin the tile's
# centre on the wall-top plane. Parapet sides in the exported frame: front = -Z (the wall's outer face side, as a wall
# piece), back = +Z, and +X / -X. Decor: 'deck' at the tile centre on the deck, 'deck_parapet' at the foot of each
# parapet's inner face (pots, a bench, a laundry pole), facing the deck.
FLAT = {'slot': 'roof_flat', 'size': [2.5, 2.5], 'origin': "the tile's centre on the wall-top plane", 'deck_top': 0.08, 'parapet_height': 0.90}
def flat_meta(parapets, note, extra=()):
    pt = {'front': (g(0, 0.95, 0.08), [0, 0, 1]), 'back': (g(0, -0.95, 0.08), [0, 0, -1]),
          'xp': (g(0.95, 0, 0.08), [-1, 0, 0]), 'xn': (g(-0.95, 0, 0.08), [1, 0, 0])}
    name = {'front': 'front', 'back': 'back', 'xp': '+x', 'xn': '-x'}
    m = {**FLAT, 'parapet': [name[s] for s in parapets], 'open': [name[s] for s in ('front', 'back', 'xp', 'xn') if s not in parapets],
         'decor': [{'name': 'deck', 'at': g(0, 0, 0.08), 'facing': [0, 1, 0]}] + [{'name': 'deck_parapet', 'at': pt[s][0], 'facing': pt[s][1]} for s in parapets] + list(extra),
         'note': note}
    if not parapets: m.pop('parapet_height')
    return m
META['pieces'].update({
    'roof_flat_parapet_a': flat_meta(('front',), 'flat roof terrace tile with a parapet on its front (the wall line): flag deck, plaster parapet 0.30 thick '
        'on a dressed cornice, a coping, a lead rain spout. Edges of a flat roof between its corners'),
    'roof_flat_parapet_corner_a': flat_meta(('front', 'xp'), 'corner tile: parapets on the front (-Z) and +X, as wall_corner_out_a\'s outward faces; turn it as that piece'),
    'roof_flat_parapet_end_a': flat_meta(('front', 'xp', 'xn'), 'end tile of a 2.5-deep run: parapets on three sides, open at the back (+Z)'),
    'roof_flat_parapet_both_a': flat_meta(('front', 'back'), 'middle tile of a 2.5-deep run: parapets front and back, open at +X and -X'),
    'roof_flat_deck_a': flat_meta((), 'deck only: the inside of a flat roof, and its edge along a party wall'),
    'roof_flat_stairhead_a': {'slot': 'roof_flat_addon', 'fits': ['roof_flat_deck_a', 'roof_flat_parapet_a', 'roof_flat_parapet_corner_a', 'roof_flat_parapet_end_a', 'roof_flat_parapet_both_a'],
        'size': [1.72, 2.92], 'origin': "the tile's origin (centre on the wall-top plane): place it with the tile it stands on",
        'note': 'a roofed hatch where the stair comes up onto the terrace, 1.40 x 1.40 on the deck, clear of a parapet on its back or sides; '
                'door on its front (-Z): turn it so the door faces open deck. Plaster walls (role plaster), timber posts, a plank door, a pent roof (role roof)',
        'decor': [{'name': 'over_door_lamp', 'at': g(-0.61, 0.52, 1.95), 'facing': OUT_DIR}, {'name': 'beside_door', 'at': g(0.95, 0.80, 0.08), 'facing': OUT_DIR}]},
})

# Corner turret (request wall_turret_corner_a): drum and cap, placed together at an upper outer corner
TURRET = {'origin': 'upper footprint outer corner, at the upper floor (the jetty line), as wall_corner_out_u_a; turn it as that piece',
          'outward': [[1, 0, 0], [0, 0, -1]], 'drum': {'centre': g(0.25, 0.25, 0), 'radius': 1.0}}
META['pieces'].update({
    'wall_turret_corner_u_a': {'slot': 'turret', 'storey': 'upper', 'size': [2.19, round(HU + 1.40, 2)], **TURRET, 'hangs_below': 1.40,
        'pairs': 'wall_turret_corner_cap_a',
        'note': 'a round turret corbelled out of an upper corner, one storey of drum to the eave (6.30 on a two-storey jettied house): plaster '
                '(role plaster) with timber plates and a mid rail, a small casement on each face and a pair on the diagonal. A stepped stone '
                'corbel (role plinth) hangs 1.40 below the floor line, tapering into the corner of the storey below (0.45 in on a jettied house). '
                'Stands with the corner piece (wall_corner_out_u_j45 or _u_a), whose post it swallows. One accent per few houses, on corners and '
                'square fronts. Cap: wall_turret_corner_cap_a at the wall top'},
    'wall_turret_corner_u_tall_a': {'slot': 'turret', 'storey': 'upper', 'storeys': 2, 'variant_of': 'wall_turret_corner_u_a',
        'size': [2.19, round(2 * HU + 1.40, 2)], **TURRET, 'hangs_below': 1.40, 'pairs': 'wall_turret_corner_cap_a',
        'note': 'wall_turret_corner_u_a with two storeys of drum, for a three-storey house (eave 9.10); a floor ring at the second storey'},
    'wall_turret_corner_cap_a': {'slot': 'turret_cap', 'size': [2.47, 3.01], 'fits': ['wall_turret_corner_u_a', 'wall_turret_corner_u_tall_a'],
        'origin': "the turret's origin raised to the wall-top plane (the drum's top): place it with the drum",
        'note': 'a conical cap at 55° on the roof role with a flared eave 0.24 past the drum and a timber fascia ring; apex 1.65 above the eave, '
                'a lead finial with a gilt ball and a red pennant to 2.91. Turns with the drum: the pennant points out on the corner diagonal'},
})

# Wedge footprints (request house_wedge_a, guild-district): angled corners, the s43 strip and its skewed hip ends
WEDGE = ('the kit wedge: eaves 7.5 (front, narrow) and 12.5 (back) on the 2.5 grid, legs 5.0 turned 30° off square, 4.33 deep: '
         'front corners wall_corner_out_120_a, back corners wall_corner_out_60_a, two roof_gable40_s43_strip and a skewed hip at each leg')
for theta in (60, 120):
    t = math.radians(theta)
    arm_b = [round(math.sin(t), 3), 0, round(math.cos(t), 3)]
    tip = 0.30 / math.sin(t / 2)
    corner_pt = [{'name': 'corner_base', 'at': g(round(tip * math.cos(t / 2), 3), round(tip * math.sin(t / 2), 3), 0.0),
                  'facing': [round(math.cos(t / 2), 3), 0, round(-math.sin(t / 2), 3)]}]
    common = {'slot': 'corner_outside', 'angle': theta, 'outward': [[0, 0, -1], arm_b], 'open': ['arm ends (half-posts)']}
    META['pieces'][f'wall_corner_out_{theta}_a'] = dict(common, size=[1.25, 1.25, HG + 0.08], origin='outer corner of the footprint, ground',
        decor=corner_pt,
        note=f'as wall_corner_out_a, but the footprint\'s inside angle at the corner is {theta}° (not 90): arm A along -X (outward -Z), arm B '
             f'leaving at {theta}° (outward {arm_b}); every course mitred on the bisector, the post a parallelogram 0.22 proud of both faces'
             + (', its sharp tip and the plinth\'s cut square 0.34 out' if theta == 60 else '') + '. Arms 1.25, so walls start 1.25 from the corner. ' + WEDGE)
    META['pieces'][f'wall_corner_out_{theta}_u_a'] = dict(common, storey='upper', size=[1.25, 1.25, HU], origin='upper footprint outer corner, at the upper floor',
        note=f'the {theta}° corner for a flush upper storey (no jetty), as wall_corner_out_u_a; arms 1.25. ' + WEDGE)
S43 = {'pitch': PITCH, 'span': round(SPAN_WEDGE, 3), 'finish': 'tile'}
META['pieces'].update({
    'roof_gable40_s43_strip': {'slot': 'roof', 'size': [2.5, round(SPAN_WEDGE, 3)], **S43, 'origin': 'ridge line on the wall-top plane', 'open': ['left', 'right'],
        'note': 'the gable roof at the wedge\'s 4.33 span (2.5 * sqrt 3): ' + WEDGE},
    'roof_gable40_s43_strip_b': {'slot': 'roof', 'variant_of': 'roof_gable40_s43_strip', 'size': [2.5, round(SPAN_WEDGE, 3)], **S43, 'origin': 'ridge line on the wall-top plane',
        'open': ['left', 'right'], 'note': 'tile drawing offset 2.5'},
})
for hand, lean in (('a', 'front (glTF -Z)'), ('b', 'back (glTF +Z)')):
    META['pieces'][f'roof_gable40_s43_hip_skew30_{hand}'] = {'slot': 'roof_hip', **S43, 'skew': SKEW, 'size': [round(SPAN_WEDGE / 2 / math.cos(math.radians(SKEW)) + (0.45 + (SPAN_WEDGE / 2 + 0.45) * math.sin(math.radians(SKEW))) / math.cos(math.radians(SKEW)), 2), round(SPAN_WEDGE + 0.9, 2)],
        'origin': 'where the ridge line crosses the end wall\'s outer face, wall-top height (the building in -X, as the hip end)',
        'covers_inward': round(SPAN_WEDGE / 2 / math.cos(math.radians(SKEW)), 3), 'apex': round(roof_apex(SPAN_WEDGE), 3),
        'note': f'a hip end over an end wall turned 30° off square, leaning in toward the {lean}: that side\'s corner is 120°, the other 60°. '
                'The ridge stops 2.50 in from the origin (strips stop there); the hips run to the eave corners. '
                + ('Mirror of _a. ' if hand == 'b' else '') + 'On the kit wedge the east leg takes _a and the west leg _b turned 180°. ' + WEDGE}

# Eave and gable points (for bird boxes, dovecotes, swallows' nests). under_eave: on the plaster
# just under the top plate, at the strip's centre (= a bay centre), front and back. gable_apex:
# on the gable face above the collar. Both in each roof piece's own frame.
EAVE_FRONT = [0, 0, -1]; EAVE_BACK = [0, 0, 1]
for k, m in META['pieces'].items():
    if not k.startswith(('roof_gable40_', 'roof_thatch40_')) or 'span' not in m: continue
    D2 = m['span'] / 2
    if m['slot'] == 'roof':
        pts = [{'name': 'under_eave', 'at': g(0, -D2, -0.45), 'facing': [0, 0, 1]}]
        if not k.endswith('noeave'): pts.append({'name': 'under_eave', 'at': g(0, D2, -0.45), 'facing': EAVE_FRONT})
        # ridge and roof_edge on the finished top surface (tile courses / thatch), every span
        th = k.startswith('roof_thatch40_')
        top, cap = (0.34, 0.54) if th else (0.05, 0.116)
        TSt = 0.16 / math.cos(math.radians(PITCH))       # the points sit on the tile slab plus the finish's own lift
        pts.append({'name': 'ridge', 'at': g(0, 0, round(D2 * TPR + ROOF_LIFT + TSt + cap, 3)), 'facing': [0, 1, 0]})
        if not k.endswith('noeave'): pts.append({'name': 'roof_edge', 'at': g(0, D2 + 0.45, round(ROOF_LIFT - 0.45 * TPR + TSt + top, 3)), 'facing': OUT_DIR})
        m['apex'] = round(roof_apex(m['span'], 'thatch' if th else 'tile'), 3)        # top of the slab at the ridge, above the wall-top plane
        m['ridge_cap_top'] = round(D2 * TPR + ROOF_LIFT + TSt + cap, 3)
        m['decor'] = [d for d in m.get('decor', []) if d['name'] not in ('ridge', 'roof_edge')]
        m['decor'] = [d for d in m.get('decor', []) if d['name'] != 'under_eave'] + pts
    elif m['slot'] == 'roof_gable':
        CZ = round((ROOF_LIFT + D2 * TPR) * 0.48, 2)
        m['apex'] = round(roof_apex(m['span'], m.get('finish', 'tile')), 3)
        m['decor'] = [d for d in m.get('decor', []) if d['name'] != 'gable_apex'] + [{'name': 'gable_apex', 'at': g(0.14, 0, CZ + 0.55), 'facing': [1, 0, 0]}]

META['pieces']['oriel_u_a'] = {'slot': 'extension', 'storey': 'upper', 'fits': 'hole_window_u', 'size': [1.88, 2.44], 'reach': 0.96,
    'origin': 'the hole bottom centre, as window_grid_a ((0, 0, 1.00) in the upper bay): place it at hole_window_u\'s under_window point',
    'replaces': 'window_grid_a', 'with': ['wall_frame_post_u', 'infill_plaster_u__hole_window', 'hole_window_u'],
    'note': 'a one-bay oriel window for a rich house front: a timber box 1.64 wide and 0.60 out from the timber face, on a corbelled base stepping in three courses, '
            'glass on the front (three lights) and both cheeks, its own lead pent roof (with rolls) tucked under the bay\'s top plate. '
            'From 0.22 to 2.66 above the upper floor; the bay keeps its frame, infill and hole, and the box covers the window'}

# Bank fronts (request wall_bank_front_a, town-reference): in the ground family's retaining-edge frame, for a stack of three edge_retain_h12 runs
BANK = {'slot': 'bank_front', 'rise': 3.60, 'levels': 3, 'top': 3.60, 'walkable': False, 'roof_share': 0,
        'origin': 'middle of the edge line at the lower ground, as edge_retain_h12_a; the bank (upper level, lawn at 3.60) on +Z, the lower ground on -Z',
        'faces': {'outside': 'a dwelling front (-Z)'}, 'open': ['left', 'right']}
META['pieces'].update({
    'wall_bank_front_a': dict(BANK, size=[5.0, 1.0, 4.43], replaces='two spans of edge_retain_h12_a stacked x3 (levels 0, 1.2, 2.4)',
        decor=[{'name': 'door', 'at': g(0, 0.46, 0.17), 'facing': OUT_DIR}, {'name': 'smoke', 'at': g(1.40, -0.25, 4.43), 'facing': [0, 1, 0]},
               {'name': 'beside_door', 'at': g(-0.95, 0.12, 0.0), 'facing': OUT_DIR}, {'name': 'under_window', 'at': g(-1.42, 0.10, 1.30), 'facing': OUT_DIR},
               {'name': 'under_window', 'at': g(1.42, 0.10, 1.30), 'facing': OUT_DIR}],
        note='a home dug into a terrace bank, so a dwelling shows a whole front and no roof (visibility.md rule 2: roof share zero) and the slope above stays lawn. '
             'Limewashed rubble (role plaster) between dressed piers 0.30 wide whose quoins take the neighbouring runs\' copings; the runs\' base course carries on '
             'across. A round-headed plank door 1.20 x 2.60 (voussoirs, a proud keystone) on a stone step 0.46 out, two small casements with timber lintels. '
             'A dressed band at 3.40, then a turf lip 4 cm over the lawn, oversailing 0.16 with grass hanging over it; the lawn behind is ground_rise_top_h12_a '
             'on the third level. A short rubble stack with a clay pot stands in the lawn 0.25 behind the face (smoke point on it). Pairs with wall_bank_front_b'),
    'wall_bank_front_b': dict(BANK, size=[2.5, 1.0, 4.43], variant_of='wall_bank_front_a', replaces='one span of edge_retain_h12_a stacked x3',
        decor=[{'name': 'smoke', 'at': g(-0.55, -0.25, 4.43), 'facing': [0, 1, 0]}, {'name': 'under_window', 'at': g(0, 0.10, 1.20), 'facing': OUT_DIR}],
        note='one span of a bank home: a single wider window bay (two lights, 1.00 wide) over a plank bench, the same piers, band, turf lip and a stack. '
             'Beside wall_bank_front_a for a longer home (the piers meet), or alone as a bank room whose door is elsewhere'),
})

# The low-pitch deep-span set (request roof_gable32_s100_strip): same frames and fits as the 40° pieces of the same
# span, with the heights worked out at 32°. Don't mix pitches along one ridge; a 32° hall beside a 40° house is fine.
TPL = math.tan(math.radians(PITCH_LOW)); TSL = 0.16 / math.cos(math.radians(PITCH_LOW))
APL = lambda span: round(ROOF_LIFT + span / 2 * TPL + TSL, 3)
LOWNOTE = 'low-pitch (32°) set for deep spans: ridge {:.2f} lower than the 40° piece of the same span; frames and fits as roof_gable40_{}'
for tag, span, end_w in (('s100', 10.0, 1.55), ('s84', 8.4, 2.0)):
    D2 = span / 2
    base = {'pitch': PITCH_LOW, 'span': span, 'finish': 'tile'}
    rows = {f'roof_gable32_{tag}_strip': {'slot': 'roof', 'size': [2.5, span], 'origin': 'ridge line on the wall-top plane', 'open': ['left', 'right']}}
    for v, off in (('b', 2.5), ('c', 5.0)):
        rows[f'roof_gable32_{tag}_strip_{v}'] = dict(rows[f'roof_gable32_{tag}_strip'], variant_of=f'roof_gable32_{tag}_strip', note=f'tile drawing offset {off}')
    for k in list(rows):
        rows[k].update(apex=APL(span), ridge_cap_top=round(D2 * TPL + ROOF_LIFT + TSL + 0.116, 3),
            decor=[{'name': 'under_eave', 'at': g(0, -D2, -0.45), 'facing': [0, 0, 1]}, {'name': 'under_eave', 'at': g(0, D2, -0.45), 'facing': EAVE_FRONT},
                   {'name': 'ridge', 'at': g(0, 0, round(D2 * TPL + ROOF_LIFT + TSL + 0.116, 3)), 'facing': [0, 1, 0]},
                   {'name': 'roof_edge', 'at': g(0, D2 + 0.45, round(ROOF_LIFT - 0.45 * TPL + TSL + 0.05, 3)), 'facing': OUT_DIR}])
    rows[f'roof_gable32_{tag}_end'] = {'slot': 'roof_gable', 'size': [end_w, span], 'origin': 'end wall outer face plane at the ridge line, wall-top height', 'apex': APL(span),
        'decor': [{'name': 'gable_apex', 'at': g(0.14, 0, round((ROOF_LIFT + D2 * TPL) * 0.48, 2) + 0.55), 'facing': [1, 0, 0]}]}
    rows[f'roof_gable32_{tag}_hip'] = {'slot': 'roof_hip', 'size': [D2 + 0.45, span], 'origin': 'end wall outer face plane at the ridge line, wall-top height (as the gable end)',
        'replaces': f'roof_gable32_{tag}_end', 'covers_inward': D2, 'apex': APL(span), 'note': 'hipped end: the strips stop span/2 in from the end wall (a gable end covers 1.25)'}
    rows[f'roof_gable32_{tag}_firewall'] = {'slot': 'roof_party', 'size': [0.48, span + 1.0], 'origin': 'the party wall plane at the ridge line, wall-top height',
        'note': 'masonry fin over a party wall between two terraced roofs, 0.35 above the finish, with a coping; a ridge stack may stand on it'}
    if tag == 's100':
        for hand, desc in (('l', 'main range from -X, wing toward +Y in Blender (glTF -Z); outer hip on the +X side'),
                           ('r', 'mirrored: main range from +X, wing toward glTF -Z; outer hip on the -X side')):
            rows[f'roof_gable32_s100_corner_{hand}'] = {'slot': 'roof_corner', 'size': [span + 1.7, span + 1.7], 'origin': 'centre of the square where two equal-span ranges cross, wall-top height',
                'reach': 1.25, 'apex': APL(span), 'note': f'L junction of two ranges of span {span}: {desc}. It reaches 1.25 past the square along both ranges; strips continue from there.'}
    for k, m in rows.items():
        m = {**base, **m}
        m['note'] = LOWNOTE.format(roof_apex(span) - APL(span), k[len('roof_gable32_'):]) + ('. ' + m['note'][0].upper() + m['note'][1:] if 'note' in m else '')
        META['pieces'][k] = m

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'market.py')).read())   # the market district's shop fronts (market.py)
market_houses_meta(META['pieces'])
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'slopes.py')).read())   # houses on changes of level
found_meta(META['pieces'])
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cottages.py')).read())   # village cottages: cob walls, cottage gables, chimneys and roofs
cottage_meta(META); cottage_meta_low(META); cottage_meta_home(META)

def layer(name, m, lo, hi):
    """kit.json `layer` (kitlib LAYERS). Window and door inserts, shutters and ground stains are `ground`, as
    built for the ground storey; the builders tag the ones they set upstairs `upper` on the placed prop."""
    if name.startswith('plinth_found_'): return 'ground'                     # under the ground storey (slopes.py)
    if name.startswith(('oven_', 'gable_cruck_')): return 'whole'          # cottages.py: a bread oven, a cruck frame (ground to the gable)
    if name.startswith(('roof_', 'chimney_', 'dormer_', 'gable_')): return 'roof'
    if name.startswith('wall_turret_corner_cap'): return 'roof'                # the turret's cone
    if name.startswith(('leanto_', 'porch_', 'stair_', 'wall_bank_front_')): return 'whole'
    if name == 'door_hall_double_tall_a': return 'whole'                     # rises half a storey into the upper one     # ground to their own roof, or up to the upper floor
    if name.startswith('jetty_') or '_u_' in name + '_' or str(m.get('fits', '')).startswith('infill_plaster_u'): return 'upper'
    return 'ground'

if __name__ == '__main__':
    run('houses', build, META, layer=layer)
