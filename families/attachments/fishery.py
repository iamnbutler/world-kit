# The Strand fishery quay's attachments: the harbourmaster's tide gauge. Executed by families/attachments/build.py
# into its own namespace (it uses that file's parts and materials), kept apart so other work on build.py doesn't
# collide with it.
#
# A tide board on the face of the tall quay (edge_quay_h18_*): origin on the quay's face line at its ground (the
# still water 0.30 under it, the paving 1.50 over it), facing out of the face like any attachment (+Y here, -Z in
# glTF), so turn it to the quay's face. The board is 3.2 tall, its foot in the mud at -0.70 and its head 0.94 over
# the coping, stayed back to the paving, so it reads from the quay as well as from the water.
MATS.update({'bone.403': None, 'ink.402': None, 'red.403': None})   # flat: the board's paint, its black marks, the pointer's red
for _m in ('pine', 'dirt'): MATS.setdefault(_m, None)               # flat: slime and mud at the foot
TG_X = 0.16                     # half the board's width
TG_Y0, TG_T = 0.15, 0.05        # the board's back off the face line (clear of the coping's 0.08 lip) and its thickness
TG_Z0, TG_Z1 = -0.70, 2.50      # foot (in the mud) and head
TG_FOOT = 0.305                 # the marks are in feet
TG_DATUM = -0.52                # 0 ft: just over the mud, the lowest water the gauge reads
TG_HW = 1.02                    # the old high-water line: the paint is bleached above it
GLYPH = {   # 3 x 5 block numerals, rows from the top
    '0': ['###', '#.#', '#.#', '#.#', '###'], '2': ['###', '..#', '###', '#..', '###'], '4': ['#.#', '#.#', '###', '..#', '..#'],
    '6': ['###', '#..', '###', '#.#', '###'], '8': ['###', '#.#', '###', '#.#', '###']}

def tide_gauge():
    """The harbourmaster's gauge (request tide_gauge_a): a painted board 0.32 wide and 3.2 tall on a timber backing,
    marked in feet (a black bar every foot, a tick at each half, block numerals on the even feet), held off the quay
    face by four iron straps and stayed from its head back to the paving. Under the old high-water line the paint
    is whole and the marks black; over it the sun has bleached the board grey and the marks to a faded grey. A red
    pointer on an iron arm stands at the low water it was frozen at. Weed and slime at the foot, a heap of mud round it."""
    yf = TG_Y0 + TG_T                                       # the painted face
    ps = [(TIMBER, (-TG_X - 0.03, TG_Y0 - 0.06, TG_Z0), (TG_X + 0.03, TG_Y0, TG_Z1 + 0.04), 'z'),       # the backing post, a little wider
          ('bone', (-TG_X, TG_Y0, TG_HW), (TG_X, yf - 0.005, TG_Z1), 'z'),                               # bleached over the old high water
          ('bone.403', (-TG_X, TG_Y0, TG_Z0), (TG_X, yf, TG_HW), 'z'),                                   # whole paint under it
          (TIMBER, (-TG_X - 0.04, TG_Y0 - 0.06, TG_Z1 + 0.02), (TG_X + 0.04, yf + 0.03, TG_Z1 + 0.10), 'x')]   # a cap over the head
    ps.append(('ink.402', (-TG_X, yf - 0.004, TG_HW - 0.035), (TG_X, yf + 0.004, TG_HW), None))       # the old tide mark, a dark line across
    # the marks: a bar every foot, a tick at each half foot, numerals on the even feet
    k = 0
    while True:
        z = TG_DATUM + k * TG_FOOT
        if z > TG_Z1 - 0.10: break
        m = 'ink.402' if z < TG_HW else 'steel'
        ps.append((m, (-TG_X, yf, z), (TG_X * (1.0 if k % 2 == 0 else 0.15), yf + 0.008, z + 0.06), None))   # full bars on the even feet
        zh = z + TG_FOOT / 2
        if zh < TG_Z1 - 0.10:
            ps.append(('ink.402' if zh < TG_HW else 'steel', (-TG_X, yf, zh), (-TG_X + 0.10, yf + 0.008, zh + 0.06), None))
        if k % 2 == 0 and str(k) in GLYPH:
            b = 0.06
            gx, gz = TG_X - 0.02 - 3 * b, z + 0.08 + 5 * b
            for r, row in enumerate(GLYPH[str(k)]):
                for c, ch in enumerate(row):
                    if ch == '#':
                        ps.append((m, (gx + c * b, yf, gz - (r + 1) * b), (gx + (c + 1) * b, yf + 0.008, gz - r * b), None))
        k += 1
    # four iron straps back to the face, bolted through the post
    for z in (-0.20, 0.55, 1.15, 2.05):
        ps += [(IRON, (-TG_X - 0.05, -0.02, z), (-TG_X - 0.01, TG_Y0 + 0.01, z + 0.06), None), (IRON, (TG_X + 0.01, -0.02, z), (TG_X + 0.05, TG_Y0 + 0.01, z + 0.06), None),
               (IRON, (-TG_X - 0.05, TG_Y0 - 0.065, z), (TG_X + 0.05, TG_Y0 - 0.055, z + 0.06), None)]
    # the stay from the head back over the coping to the paving, and its foot plate
    ps.append(rod(IRON, (0.08, TG_Z1 - 0.25), (-0.40, 1.56), 0.045, (-0.025, 0.025), plane='y'))
    ps.append((IRON, (-0.08, -0.46, 1.555), (0.08, -0.34, 1.58), None))
    # the pointer: an iron arm on the +X edge, a red arrow on it pointing in at the low water it was frozen at
    zp = TG_DATUM + 0.75 * TG_FOOT
    ps += [(IRON, (TG_X, TG_Y0 + 0.01, zp - 0.025), (TG_X + 0.20, yf + 0.03, zp + 0.025), None),
           (IRON, (TG_X - 0.02, TG_Y0, zp - 0.06), (TG_X + 0.03, yf + 0.03, zp + 0.06), None),
           ('pxz', 'red.403', [(TG_X + 0.07, zp), (TG_X + 0.20, zp - 0.09), (TG_X + 0.20, zp + 0.09)], yf + 0.03, yf + 0.06)]
    # the foot: green slime up the lowest feet, wrack strands, a heap of mud round it
    ps += [('pine', (-TG_X - 0.005, yf - 0.002, TG_Z0), (TG_X + 0.005, yf + 0.012, TG_DATUM + 0.10), None),
           ('pine', (-TG_X - 0.005, yf - 0.002, TG_DATUM + 0.10), (-0.02, yf + 0.012, TG_DATUM + 0.22), None)]
    for i, (x, h) in enumerate(((-0.13, 0.30), (-0.05, 0.18), (0.04, 0.26), (0.12, 0.14))):
        ps.append(('dirt', (x - 0.025, yf + 0.01, TG_DATUM - 0.05), (x + 0.025, yf + 0.03, TG_DATUM - 0.05 + h), 'z'))
    pts = []
    for i in range(10):
        a = 2 * math.pi * i / 10
        pts += [(0.36 * math.cos(a), TG_Y0 + 0.02 + 0.26 * math.sin(a), TG_Z0), (0.18 * math.cos(a), TG_Y0 + 0.02 + 0.14 * math.sin(a), TG_Z0 + 0.12)]
    ps.append(hull('dirt', [(x, max(y, -0.02), z) for x, y, z in pts], 0))
    return ps

def fishery_attachments_build(B):
    B('tide_gauge_a', tide_gauge())

def fishery_attachments_meta(add, M):
    add(['tide_gauge_a'], 'tide_gauge', ['quay_face', 'wall'],
        tide_gauge_a={'place': ['quay', 'harbour', 'strand', 'fishery'],
                      'origin': 'on the quay\'s face line at its ground (edge_quay_h18_* origin: the still water 0.30 under it, the paving 1.50 over it); faces out of the face',
                      'note': 'The harbourmaster\'s tide board: 0.32 wide and 3.2 tall, its foot in the mud at -0.70 and its head 0.94 over the coping, '
                              'stayed back to the paving. Marked in feet (a black bar every foot, block numerals 0 to 8 on the even feet), the paint bleached '
                              'grey above the old high-water line at 1.0, a red pointer frozen at low water, weed and mud at the foot. Put it on an '
                              'edge_quay_h18_mid_* face, at its origin turned to face the water (+Z in the quay\'s glTF frame), clear of the bollard on mid_b.'})
