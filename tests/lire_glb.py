"""Extrait la boîte de chaque pièce d'un .glb pour simuler l'import Roblox :  python lire_glb.py <fichier.glb> <sortie.json>"""
import sys, json, struct
b = open(sys.argv[1], 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; g = json.loads(b[20:20 + n]); r = []
for x in g['nodes']:
    if 'mesh' not in x: continue
    assert 'rotation' not in x and 'scale' not in x, x['name']
    ps = g['meshes'][x['mesh']]['primitives']; a = [g['accessors'][p['attributes']['POSITION']] for p in ps]
    lo = [min(q['min'][i] for q in a) for i in range(3)]; hi = [max(q['max'][i] for q in a) for i in range(3)]; t = x.get('translation', [0, 0, 0])
    r.append(dict(nom=x['name'], centre=[(l + h) / 2 + o for l, h, o in zip(lo, hi, t)], local=[(l + h) / 2 for l, h in zip(lo, hi)], taille=[h - l for l, h in zip(lo, hi)],
                  tris=sum(g['accessors'][p['indices']]['count'] for p in ps) // 3, prim=len(ps), textures=len(g.get('images', []))))
json.dump(r, open(sys.argv[2], 'w'))
print(sys.argv[1].split('/')[-1], len(r), 'pièces, max', max(p['tris'] for p in r), 'triangles,', r[0]['textures'], 'images, matières par pièce :', {p['prim'] for p in r})
