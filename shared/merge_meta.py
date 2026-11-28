"""Merge every family's export/<family>/kit.json into the index export/kit.json (generated,
not committed: families never conflict on it).

  python3 shared/merge_meta.py

The index has the kit version (shared/VERSION), the shared fields from the houses family
(units, holes, roles, styles, ...), and every piece with its family and GLB path. Fails if two
families define the same piece name.

Colourways come from families/<family>/colourways.json (groups of piece names or globs, each with a list of
colourways), not from the family's build, so declaring or changing one needs no Blender rebuild. Each matched
piece gets them as `colourways` in the index. Fails if a group names no piece, or a piece is in two groups.
"""
import fnmatch, json, os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
EXP = os.path.join(ROOT, 'export')
index = {'kit_version': open(os.path.join(ROOT, 'shared', 'VERSION')).read().strip(), 'families': {}, 'pieces': {}}
errors = []
fams = sorted(d for d in os.listdir(EXP) if os.path.isfile(os.path.join(EXP, d, 'kit.json')))
for fam in fams:
    meta = json.load(open(os.path.join(EXP, fam, 'kit.json')))
    index['families'][fam] = sorted(meta.get('pieces', {}))
    if fam == 'houses':   # the shared conventions live with the houses family
        for k, v in meta.items():
            if k not in ('pieces', 'family'): index[k] = v
    for name, m in meta.get('pieces', {}).items():
        if name in index['pieces']:
            errors.append(f'{name}: defined by both {index["pieces"][name]["family"]} and {fam}')
        index['pieces'][name] = dict(m, family=fam, path=f'{fam}/{name}.glb')
    cwf = os.path.join(ROOT, 'families', fam, 'colourways.json')
    if os.path.isfile(cwf):
        mine, seen = meta.get('pieces', {}), {}
        for g in json.load(open(cwf)).get('groups', []):
            hits = sorted({n for pat in g['pieces'] for n in mine if fnmatch.fnmatchcase(n, pat)})
            if not hits: errors.append(f'{fam}/colourways.json: {g["pieces"]} names no {fam} piece')
            for n in hits:
                if n in seen: errors.append(f'{n}: in two colourway groups ({seen[n]} and {g["pieces"]})')
                seen[n] = g['pieces']
                index['pieces'][n]['colourways'] = g['colourways']
if errors:
    print('\n'.join('FAIL ' + e for e in errors)); sys.exit(1)
json.dump(index, open(os.path.join(EXP, 'kit.json'), 'w'), indent=1)
print(f'index: {len(index["pieces"])} pieces in {len(fams)} families ({", ".join(fams)})')
