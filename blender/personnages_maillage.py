"""Les personnages, étape 2, dans Blender : alléger le modèle fin (là où c'est plat, peu de triangles ; là où ça tourne, davantage) et le déplier.
   lancer.py -- personnages_maillage.py <dossier> <Classe[:triangles]> [Classe ...]      <Classe>_fin.npz -> <Classe>_leger.npz
Les pièces doubles (bras, jambe...) ne sont gardées qu'une fois : la gauche est le miroir de la droite et partage son dessin."""
import sys
import bpy, bmesh
import numpy as np
from math import radians

TRIANGLES = 16000   # par personnage, pièces de gauche comprises


def objet(nom, V, F):
    me = bpy.data.meshes.new(nom); me.from_pydata(V.tolist(), [], F.tolist()); o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o); return o


def choisir(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o


def lire(o):
    me = o.data; me.calc_loop_triangles(); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', V); F = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', F); return V.reshape(-1, 3), F.reshape(-1, 3)


def alleger(pieces, double, detail, total):
    """Toutes les pièces ensemble : le nombre de triangles se répartit tout seul selon les rondeurs. detail > 1 : la pièce compte comme si elle était plus grande."""
    V, F, n = [], [], 0; debut = []
    for i, (v, f) in enumerate(pieces): V.append(v * detail[i] + (40 * i, 0, 0)); F.append(f + n); debut.append(n); n += len(v)
    o = objet('tout', np.concatenate(V), np.concatenate(F)); choisir(o); poids = np.array([2 if d else 1 for d in double]); compte = lambda X, T: np.bincount(np.rint(X[T[:, 0], 0] / 40).astype(int), minlength=len(pieces)); ratio = total / (np.array([len(f) for _, f in pieces]) * poids).sum(); lo, hi = 0., 1.
    for essai in range(7):  # le bon taux : les pièces doubles comptent deux fois
        m = o.modifiers.new('d', 'DECIMATE'); m.ratio = ratio; m.use_collapse_triangulate = True; e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = bpy.data.meshes.new_from_object(e); x = bpy.data.objects.new('x', me); X, T = lire(x); bpy.data.objects.remove(x); o.modifiers.remove(m); c = compte(X, T); t = (c * poids).sum()
        if abs(t - total) < .01 * total: break
        lo, hi = (ratio, hi) if t < total else (lo, ratio); ratio = min(max(ratio * total / t, lo), hi)
    bpy.data.objects.remove(o); num = np.rint(X[T[:, 0], 0] / 40).astype(int); r = []
    for i in range(len(pieces)): f = T[num == i]; u, inv = np.unique(f, return_inverse=True); r.append(((X[u] - (40 * i, 0, 0)) / detail[i], inv.reshape(-1, 3)))
    return r


def plaques(v, f, axe):
    """Coupe une pièce en deux plaques, celle qu'on voit depuis « axe » et l'autre, avec un bord sans dents ; rend un numéro par triangle."""
    n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); aire = np.linalg.norm(n, axis=1) + 1e-12; s = n[:, axe] / aire; E = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); k = np.tile(np.arange(len(f)), 3); o = np.lexsort(E.T); m = (E[o][1:] == E[o][:-1]).all(1); a, b = k[o][1:][m], k[o][:-1][m]
    for _ in range(3): q = s * aire; t = aire.copy(); np.add.at(q, a, (s * aire)[b]); np.add.at(q, b, (s * aire)[a]); np.add.at(t, a, aire[b]); np.add.at(t, b, aire[a]); s = q / t  # moyenne avec les triangles voisins
    c = s > 0
    for _ in range(6):  # les petits îlots rejoignent ce qui les entoure
        num = np.arange(len(f)); lien = c[a] == c[b]
        while True:
            x = num.copy(); np.minimum.at(x, a[lien], num[b[lien]]); np.minimum.at(x, b[lien], num[a[lien]]); x = x[x]
            if (x == num).all(): break
            num = x
        t = np.bincount(num, aire, len(f)); petit = t[num] < .07 * aire.sum(); bord = np.bincount(np.concatenate([num[a[~lien]], num[b[~lien]]]), minlength=len(f))[num] > 0
        if not (petit & bord).any(): break
        c = np.where(petit & bord, ~c, c)
    return num


def ouvrir(o, v, f, num):
    """Met une pièce à plat : plusieurs méthodes, on garde la première sans défaut, sinon la moins mauvaise. Rend les coins, à l'échelle de la pièce."""
    me = o.data; X = v[f]; vraie = np.linalg.norm(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]), axis=1); mieux = None
    for methode in ('MINIMUM_STRETCH', 'ANGLE_BASED', None):
        choisir(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        if methode == 'MINIMUM_STRETCH': bpy.ops.uv.unwrap(method=methode, fill_holes=True, no_flip=True, iterations=40, margin=.002)
        elif methode: bpy.ops.uv.unwrap(method=methode, fill_holes=True, margin=.002)
        else: bpy.ops.uv.smart_project(angle_limit=radians(66), island_margin=.002)
        bpy.ops.object.mode_set(mode='OBJECT'); U = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', U); U = U.reshape(-1, 3, 2); a, b = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]; s = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]; plate = np.abs(s); r = np.empty(len(f)); g = num if methode else np.zeros(len(f), int)
        for k in np.unique(g): q = g == k; e = np.sqrt(vraie[q].sum() / max(plate[q].sum(), 1e-12)); U[q] = (U[q] - U[q].reshape(-1, 2).mean(0)) * e; r[q] = plate[q] * e * e / np.maximum(vraie[q], 1e-12); s[q] *= np.sign(s[q].sum() or 1)
        defaut = vraie[(r < .3) | (r > 3.3) | (s < 0)].sum() / vraie.sum()
        if mieux is None or defaut < mieux[0]: mieux = defaut, U, g, methode
        if defaut < .04: break
    if mieux[3] != 'MINIMUM_STRETCH': print('DEPLIE', o.name, mieux[3] or 'en facettes', f'{mieux[0]:.1%}', flush=True)
    return mieux[1:3]


def deplier(pieces, place, coupe, noms, marge=.0018):
    """Dépliage en grandes plaques, à la même échelle partout sauf « place », puis rangement serré. Rend les coins (n, 3, 2) de chaque pièce."""
    objets = []
    for i, (v, f) in enumerate(pieces):
        o = objet(str(noms[i]), v, f); num = plaques(v, f, int(coupe[i])); bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
        for e in bm.edges: e.seam = bool(len(e.link_faces) == 2 and num[e.link_faces[0].index] != num[e.link_faces[1].index])
        bm.to_mesh(o.data); bm.free(); o.data.uv_layers.new(name='UVMap'); U, num = ouvrir(o, v, f, num); U = U * np.sqrt(place[i]) + (30 * i, 0) + (num % 7)[:, None, None] * (0, 5.)
        o.data.uv_layers.active.data.foreach_set('uv', U.astype(np.float32).ravel()); objets.append(o)
    bpy.ops.object.select_all(action='DESELECT')
    for o in objets: o.select_set(True)
    bpy.context.view_layer.objects.active = objets[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, rotate_method='ANY', scale=True, margin_method='FRACTION', margin=marge, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT'); r = []
    for o in objets: U = np.empty(len(o.data.loops) * 2); o.data.uv_layers.active.data.foreach_get('uv', U); r.append(U.reshape(-1, 3, 2))
    return r


def main(dossier, quoi):
    classe, _, total = quoi.partition(':'); d = np.load(f'{dossier}/{classe}_fin.npz'); n = int(d['n']); double, place, detail = d['double'], d['place'], d['detail']
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    p = alleger([(d[f'V{i}'], d[f'F{i}']) for i in range(n)], double, detail, int(total or TRIANGLES)); U = deplier(p, place, d['coupe'], d['noms']); r = {}
    for i, ((v, f), u) in enumerate(zip(p, U)): r.update({f'V{i}': v, f'F{i}': f, f'U{i}': u})
    aire = sum(np.abs((u[:, 1, 0] - u[:, 0, 0]) * (u[:, 2, 1] - u[:, 0, 1]) - (u[:, 1, 1] - u[:, 0, 1]) * (u[:, 2, 0] - u[:, 0, 0])).sum() / 2 for u in U)
    np.savez(f'{dossier}/{classe}_leger.npz', n=n, noms=d['noms'], double=double, **r); print('LEGER', classe, sum(len(f) * (1 + bool(s)) for (_, f), s in zip(p, double)), 'triangles ; image remplie a', f'{aire:.0%}', '|', ' '.join(f'{m}:{len(f)}' for m, (_, f) in zip(d['noms'], p)), flush=True)


if __name__ == '__main__':
    for q in sys.argv[2:]: main(sys.argv[1], q)
