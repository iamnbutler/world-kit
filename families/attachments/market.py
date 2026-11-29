# The market district's attachments: the pentice, a pent roof on posts along a street front covering the pavement, as
# slices. Executed by families/attachments/build.py into its own namespace (it uses that file's parts and materials).
#
# A pentice runs along a house front at the ground storey's top: a ledger on the wall at 2.85-3.00 (under the top plate
# and any jetty), rafters falling 1.9 out over the pavement to a front plate on posts, a tiled roof, so shoppers walk
# dry along the fronts and traders set out under it. Slices along the wall (+X), origin on the wall face at the ground
# at the centre of the slice's 2.5 (the wall bay's origin, so a slice goes at each bay of the front it covers):
# awning_pentice_l + n x awning_pentice_mid_* + awning_pentice_r. Posts stand at the seams, half in each slice; the l
# and r carry a whole post and a boarded cheek closing the roof's end.
PE_Y, PE_WALL, PE_FRONT = 1.85, 3.00, 2.40      # the post line out from the wall; the roof's underside at the wall and over the posts
def pe_z(y): return PE_WALL + (PE_FRONT - PE_WALL) * y / PE_Y

def pentice(left, right, var='a'):
    H = 1.25
    X = lambda kind, side, e: (e if kind == 'end' else H) * side
    ps = []
    for kind, side in ((left, -1), (right, 1)):
        if kind == 'end': xa, xb = sorted((side * 1.12 - 0.09, side * 1.12 + 0.09))
        else: xa, xb = sorted((side * H, side * (H - 0.09)))
        xc = (xa + xb) / 2
        pa, pb = (xa - 0.04, xb + 0.04) if kind == 'end' else sorted((side * H, side * (H - 0.13)))
        ps += [('stone.001', (pa, PE_Y - 0.15, 0.0), (pb, PE_Y + 0.15, 0.18), None),                 # pad
               (TIMBER, (xa, PE_Y - 0.09, 0.18), (xb, PE_Y + 0.09, PE_FRONT - 0.14), 'z')]         # post
        da, db = max(xa, xc - 0.05), min(xb, xc + 0.05)
        ps.append(rod(TIMBER, (PE_Y - 0.09, PE_FRONT - 0.80), (PE_Y - 0.62, PE_FRONT - 0.12), 0.09, (da, db), plane='y'))      # brace back to the rafter
        ps.append(rod(TIMBER, (0.08, PE_WALL - 0.04), (PE_Y + 0.10, PE_FRONT - 0.10), 0.12, (da, db), plane='y'))              # rafter
        if kind == 'end':   # the cheek: boards closing the end under the roof, a short sole on the post
            ps.append(hull(PLANK, [(x, y, z) for x in (xc - 0.025, xc + 0.025) for y, z in ((0.05, PE_WALL - 0.02), (0.05, PE_WALL - 0.55), (PE_Y - 0.12, pe_z(PE_Y - 0.12) - 0.02), (PE_Y - 0.80, pe_z(PE_Y - 0.80) - 0.02))], 2))
    lo, hi = X(left, -1, 1.21), X(right, 1, 1.21)
    ps += [(TIMBER, (lo, 0.0, PE_WALL - 0.16), (hi, 0.12, PE_WALL + 0.02), 'x'),                    # the ledger on the wall
           (TIMBER, (lo, PE_Y - 0.10, PE_FRONT - 0.16), (hi, PE_Y + 0.10, PE_FRONT), 'x')]          # the front plate
    ro = X(left, -1, 1.32), X(right, 1, 1.32)
    yo = PE_Y + 0.32
    ps.append(('ext', 'roof', [(0.02, PE_WALL + 0.02), (yo, pe_z(yo) + 0.02), (yo, pe_z(yo) + 0.10), (0.02, PE_WALL + 0.10)], ro[0], ro[1], 4, (left == 'end', right == 'end')))
    ps.append(('ext', TIMBER, [(yo - 0.06, pe_z(yo) - 0.10), (yo + 0.02, pe_z(yo) - 0.10), (yo + 0.02, pe_z(yo) + 0.04), (yo - 0.06, pe_z(yo) + 0.04)], ro[0], ro[1], 4, (left == 'end', right == 'end')))   # fascia
    ps.append(('ext', 'stone.001', [(0.0, PE_WALL + 0.08), (0.10, PE_WALL + 0.08), (0.10, PE_WALL + 0.16), (0.0, PE_WALL + 0.20)], ro[0], ro[1], 4, (left == 'end', right == 'end')))   # flashing on the wall
    if var == 'b':   # a plank bench along the wall
        ps += [(PLANK, (-1.05, 0.30, 0.44), (1.05, 0.66, 0.50), 'x')] + [(TIMBER, (x - 0.05, 0.36, 0.0), (x + 0.05, 0.60, 0.44), 'z') for x in (-0.85, 0.85)]
    if var == 'c':   # a rail under the plate hung with a trader's wares: baskets, a pot, a lantern
        ps.append((TIMBER, (-1.10, PE_Y - 0.20, PE_FRONT - 0.30), (1.10, PE_Y - 0.14, PE_FRONT - 0.24), 'x'))
        for i, x in enumerate((-0.80, -0.30, 0.25, 0.75)):
            ps.append((IRON, (x - 0.01, PE_Y - 0.18, PE_FRONT - 0.50), (x + 0.01, PE_Y - 0.16, PE_FRONT - 0.30), None))
            zb = PE_FRONT - 0.50
            if i == 2:
                ps += [(IRON, (x - 0.10, PE_Y - 0.27, zb - 0.06), (x + 0.10, PE_Y - 0.07, zb), None), ('glow', (x - 0.07, PE_Y - 0.24, zb - 0.28), (x + 0.07, PE_Y - 0.10, zb - 0.06), None),
                       (IRON, (x - 0.09, PE_Y - 0.26, zb - 0.32), (x + 0.09, PE_Y - 0.08, zb - 0.28), None)]
            else:
                ps.append(lathe('wood.001' if i != 1 else 'roof.401', [(zb - 0.26, 0.10), (zb, 0.16)], 8, c=(x, PE_Y - 0.17, 0), grain=3))
    return ps

# ---------------------------------------------------------------- an awning strung between two houses, as slices
# awning_span_a's cloth (striped, SPAN_W wide along the street) for any gap: slices in the strung frame (CONVENTIONS
# "Spanning pieces: slices"), the line running out along -Z in glTF from the first wall at mount height. Two taut side
# ropes run the whole way at the anchor height; each mid's cloth is a panel slung between its two seams, sagging
# between them, so a run of n mids reads as n scallops of shade hung from the ropes. The l and r carry the wall plates.
SS_DIP = 0.30
def span_slice(part, a='red.401', b='bone.401', n=9, t=0.03, steps=6):
    half = SPAN_W / 2
    y0, y1 = (0.30 if part == 'l' else 0.04), (SMOD - 0.30 if part == 'r' else SMOD - 0.04)
    dip = lambda y: -4.0 * SS_DIP * ((y - y0) / (y1 - y0)) * (1 - (y - y0) / (y1 - y0)) - 0.04
    ys = [y0 + (y1 - y0) * i / steps for i in range(steps + 1)]
    w = SPAN_W / n; ps = []
    for i in range(n):
        for ya, yb in zip(ys, ys[1:]):
            za, zb = dip(ya), dip(yb)
            ps.append(('ext', a if i % 2 == 0 else b, [(ya, za), (yb, zb), (yb, zb - t), (ya, za - t)], -half + i * w, -half + (i + 1) * w, 4, (i == 0, i == n - 1)))
    for j in range(4):   # the pointed hem along both long edges
        ya, yb = y0 + (y1 - y0) * j / 4, y0 + (y1 - y0) * (j + 1) / 4; ym = (ya + yb) / 2
        za, zb = dip(ya) - t, dip(yb) - t
        hem = [(ya, za + 0.01), (yb, zb + 0.01), (yb, zb - 0.08), (ym, (za + zb) / 2 - 0.18), (ya, za - 0.08)]
        for x in (-half, half):
            ps.append(('ext', b if j % 2 == 0 else a, hem, x - 0.02, x + 0.02, 2))
    for x in (-half - 0.02, half + 0.02):   # the side ropes, taut at the anchor height, the full slice
        ps.append(rod(TIMBER, (0.0, 0.0), (SMOD, 0.0), 0.04, (x - 0.02, x + 0.02), plane='y'))
        for yy in (y0, y1):                  # ties down to the panel's corners
            ps.append(rod(TIMBER, (yy, 0.0), (yy, dip(yy) - t / 2), 0.03, (x - 0.015, x + 0.015), plane='y'))
        if part == 'l': ps.append((IRON, (x - 0.06, 0.0, -0.10), (x + 0.06, 0.06, 0.06), None))
        if part == 'r': ps.append((IRON, (x - 0.06, SMOD - 0.06, -0.10), (x + 0.06, SMOD, 0.06), None))
    return ysh(ps, -SMOD / 2)

def market_attachments(B):
    B('awning_pentice_l', pentice('end', 'half')); B('awning_pentice_r', pentice('half', 'end'))
    B('awning_span_l', span_slice('l')); B('awning_span_r', span_slice('r'))
    B('awning_span_mid_a', span_slice('mid')); B('awning_span_mid_b', span_slice('mid', 'blue.401', 'bone.401'))
    B('awning_pentice_mid_a', pentice('half', 'half')); B('awning_pentice_mid_b', pentice('half', 'half', 'b')); B('awning_pentice_mid_c', pentice('half', 'half', 'c'))

def market_attachments_meta(add, M):
    T = {'l': 'The left end: a whole post and a boarded cheek closing the roof\'s end.', 'r': 'The right end.',
         'mid_a': 'One bay: half a post at each seam.', 'mid_b': 'A bay with a plank bench along the wall under it.',
         'mid_c': 'A bay with a rail under the front plate hung with baskets, a pot and a lantern: a trader\'s display.'}
    names = [f'awning_pentice_{k}' for k in T]
    add(names, 'pentice', ['wall'], all={'mount_height': 0.0, 'front': True,
        'origin': 'the wall face at the ground, at the centre of the slice\'s 2.5 (a wall bay\'s origin); the roof runs out 2.2 along -Z (glTF)'})
    for k, t in T.items():
        n = f'awning_pentice_{k}'
        M[n].update(slice_meta('mid' if k.startswith('mid') else k, 'awning_pentice', 2.5, 2.5), place=['market_street', 'street', 'square_edge'],
                    note='A pentice: a tiled pent roof along a ground storey\'s front, from a ledger on the wall at 2.85-3.00 (under the top plate and any jetty) falling 1.9 out '
                         'to a front plate on posts at 2.40, so the pavement under it is covered. Any length = awning_pentice_l + n x awning_pentice_mid_* + awning_pentice_r, '
                         'a slice at each wall bay\'s origin. ' + t)
    S = {'l': 'The first wall\'s plates and the first 2.5: its panel starts 0.30 out from the wall.', 'r': 'The facing wall\'s plates and the last 2.5.',
         'mid_a': 'One panel, red and cream.', 'mid_b': 'One panel, blue and cream: mix with mid_a for neighbours\' cloths.'}
    add([f'awning_span_{k}' for k in S], 'awning_span', ['wall_pair', 'wall'], all={'mount_height': 4.5,
        'origin': 'the centre of its 2.5 of line, at the anchor height; the line runs out along -Z in glTF from the first wall'})
    for k, t in S.items():
        n = f'awning_span_{k}'
        M[n].update(slice_meta('mid' if k.startswith('mid') else k, 'awning_span', 2.5, 2.5, axis=[0, 0, -1]), place=['market_street', 'lane', 'street'],
                    sway=dict(pivot=[0, 0, 0], axis=[0, 0, 1], amp=1.5, freq=0.3),
                    note='Shade strung across a street between two facing walls at 4.5 (between the upper storeys): two taut side ropes 2.2 apart, and under them a striped panel '
                         'per 2.5 slung from seam to seam, sagging 0.3. Any gap = awning_span_l + n x awning_span_mid_* + awning_span_r; layer crown, so a renderer fades it. ' + t)
    if 'awning_pentice_mid_c' in M: M['awning_pentice_mid_c']['lights'] = [{'at': g(0.25, PE_Y - 0.17, PE_FRONT - 0.67), 'color': LIGHT, 'intensity': 6, 'distance': 5}]
