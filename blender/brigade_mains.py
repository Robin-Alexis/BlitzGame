"""Les mains de la Brigade : peau nue, mitaine et manche retroussée à la couleur de l'équipe, un écrou de laiton.
Une main = un seul maillage plié par seize os (peau.py, squelette.py) : aucune pièce rapportée, donc aucun bord aux articulations.
   lancer.py -- brigade_mains.py <dossier>      lit Peau.npz (peau.py) ; écrit Mains.npz (de quoi peindre), Mains.json (tailles) et Mains.glb (MainD, MainG et leurs os)
La main gauche est le miroir exact de la droite (même dépliage, même peinture)."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brigade_base import *
import numpy as np
import squelette as Q
from gestes import triedre

PEAU, REVERS, MANCHE, LAITON_, GANT, OURLET = range(6)  # surfaces, dans l'ordre que lit peinture_mains.py
FINESSE = {PEAU: 1., REVERS: .8, MANCHE: .7, LAITON_: .8, GANT: 1.05, OURLET: .7}  # place donnée à chaque surface dans l'image


# ------------------------------------------------------------------ modèle
def ecrou(y0, r, pente):
    """L'écrou de laiton, insigne de la Brigade, posé à plat sur le côté du revers (hauteur, rayon et pente de la toile à cet endroit)."""
    n0 = len(PIECES); o = tour([(.0, 0), (.0, .058), (.018, .062), (.041, .058), (.048, .032), (.028, .028), (.026, 0)], LAITON(), (0, 0, 0), 'X', 6, rond=.005, lisse=30); del PIECES[n0:]
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.shade_smooth_by_angle(angle=radians(30)); me = o.data; me.calc_loop_triangles()
    R = Q.tourner(np.array([0, 0, np.arctan(pente)]))
    P = np.array([v.co for v in me.vertices]) @ R.T + (Q.POIGNET[0] + r - .012, y0, 0); F = np.array([t.vertices for t in me.loop_triangles]); L = np.array([t.loops for t in me.loop_triangles]); N = np.array([x.vector for x in me.corner_normals])[L] @ R.T; bpy.data.objects.remove(o)
    W = np.zeros((len(P), len(Q.OS))); W[:, -1] = 1; return P, F, N, P[F][:, :, 1:], W, LAITON_


def deplier_peau(P, F):
    """Dépliage de la peau en grandes plaques, à la même échelle partout."""
    me = bpy.data.meshes.new('peau'); me.from_pydata(P.tolist(), [], F.tolist()); o = bpy.data.objects.new('peau', me); bpy.context.scene.collection.objects.link(o); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=radians(66), island_margin=.01, area_weight=.6); bpy.ops.object.mode_set(mode='OBJECT')
    U = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', U); U = U.reshape(-1, 4, 2); X = P[F]; aire = lambda a, b: np.abs(a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]).sum() / 2; vraie = np.linalg.norm(np.cross(X[:, 2] - X[:, 0], X[:, 3] - X[:, 1]), axis=1).sum() / 2; bpy.data.objects.remove(o)
    return U * np.sqrt(vraie / aire(U[:, 2] - U[:, 0], U[:, 3] - U[:, 1]))


def main_droite(dossier):
    """La main droite en un seul objet : dépliage, normales exactes, poids des os. L'attribut « surface » dit quoi peindre."""
    P, F, N, U, W, S = [], [], [], [], [], []; n = 0; d = np.load(f'{dossier}/Peau.npz')
    for i, (p, f, no, u, w, s) in enumerate([[d[k + str(j)] if k + str(j) in d else None for k in 'PFNUWs'] for j in range(int(d['n']))] + [ecrou(*d['ecrou'])]):
        s = int(s); u = deplier_peau(p, f) if u is None else u; no = no if no.ndim == 3 else no[f]; P.append(p); F += (f + n).tolist(); N.append(no.reshape(-1, 3)); U.append((u * FINESSE[s]).reshape(-1, 2) + (20 * i, 0)); W.append(w); S += [s] * len(f); n += len(p)
    me = bpy.data.meshes.new('MainD'); me.from_pydata(np.concatenate(P).tolist(), [], F); me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.concatenate(U).astype(np.float32).ravel()); me.attributes.new('surface', 'INT', 'FACE').data.foreach_set('value', np.array(S, np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool))
    me.normals_split_custom_set(np.concatenate(N).tolist()); assert not me.validate(verbose=True); o = bpy.data.objects.new('MainD', me); bpy.context.scene.collection.objects.link(o); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, rotate_method='ANY', scale=True, margin_method='FRACTION', margin=.004, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT'); return o, np.concatenate(W)


def miroir(o):
    """La main gauche : même maillage retourné, normales comprises."""
    me = o.data.copy(); N = np.array([x.vector for x in o.data.corner_normals]) * (-1, 1, 1); me.transform(Matrix.Diagonal((-1, 1, 1, 1))); ordre = np.concatenate([np.array(list(p.loop_indices))[[0, *range(p.loop_total - 1, 0, -1)]] for p in me.polygons]); me.flip_normals(); me.normals_split_custom_set(N[ordre].tolist())
    g = bpy.data.objects.new('MainG', me); me.name = 'MainG'; bpy.context.scene.collection.objects.link(g); return g


def armer(o, W, cote):
    """Attache le maillage à ses seize os."""
    ar = bpy.data.objects.new('Os' + o.name[-1], bpy.data.armatures.new('Os' + o.name[-1])); bpy.context.scene.collection.objects.link(ar); bpy.ops.object.select_all(action='DESELECT'); ar.select_set(True); bpy.context.view_layer.objects.active = ar; bpy.ops.object.mode_set(mode='EDIT'); R = Q.repos(cote); E = ar.data.edit_bones
    for k in Q.OS:
        e = E.new(k); e.length = .12; e.matrix = Matrix(R[k].tolist())
        if Q.PARENTS[k]: e.parent = E[Q.PARENTS[k]]
    bpy.ops.object.mode_set(mode='OBJECT')
    for i, k in enumerate(Q.OS):
        g = o.vertex_groups.new(name=k)
        for v in np.unique(W[:, i][W[:, i] > 0]): g.add(np.flatnonzero(W[:, i] == v).tolist(), float(v), 'REPLACE')
    o.parent = ar; m = o.modifiers.new('Os', 'ARMATURE'); m.object = ar; return ar


# ------------------------------------------------------------------ pose dans Blender
def matrice(h):
    """Pose d'une main dans le repère de l'arme : Z le long de « axe », avant-bras droit vers « bras »."""
    return Matrix(triedre(h['c'], h['axe'], h['bras']).tolist())


def plier(ar, os):
    """Plie les os d'une main chargée dans Blender (« OsD » ou « OsG ») ; os = matrices de gestes.articuler. Rend {os: pose locale} pour pouvoir l'animer."""
    cote = -1 if ar.name.startswith('OsG') else 1; R = {k: np.array(ar.data.bones[k].matrix_local) for k in Q.OS}; pose = {k: os[k] @ np.linalg.inv(Q.modelee(k, cote)) @ R[k] for k in Q.OS}; r = {}
    for k in Q.OS:
        p = Q.PARENTS[k]; b = np.linalg.inv(pose[p] @ np.linalg.inv(R[p]) @ R[k]) @ pose[k] if p else np.linalg.inv(R[k]) @ pose[k]; x = ar.pose.bones[k]; x.rotation_mode = 'QUATERNION'; x.matrix_basis = r[k] = Matrix(b.tolist())
    return r


# ------------------------------------------------------------------ fichiers
def main(dossier):
    vider(); D, W = main_droite(dossier); me = D.data; me.calc_loop_triangles(); L = np.array([t.loops for t in me.loop_triangles]); V = np.array([v.co for v in me.vertices]); lire = lambda a, c, n: (lambda r: (a.foreach_get(c, r), r.reshape(-1, n))[1])(np.empty(len(me.loops) * n, np.float32)); vi = np.array([l.vertex_index for l in me.loops]); s = np.empty(len(me.polygons), np.int32); me.attributes['surface'].data.foreach_get('value', s)
    np.savez(f'{dossier}/Mains.npz', uv=lire(me.uv_layers.active.data, 'uv', 2)[L], N=lire(me.corner_normals, 'vector', 3)[L], sommet=vi[L], surface=s[[t.polygon_index for t in me.loop_triangles]], P=V, W=W); me.attributes.remove(me.attributes['surface'])
    infos = {}; G = miroir(D)
    for o, c in ((D, 1), (G, -1)): X = V * (c, 1, 1); lo, hi = X.min(0), X.max(0); infos[o.name] = {'centre': [round(float(x), 5) for x in (lo + hi) / 2], 'taille': [round(float(x), 5) for x in hi - lo], 'triangles': len(L), 'sommets': len(V)}; armer(o, W, c)
    json.dump({'pieces': infos}, open(f'{dossier}/Mains.json', 'w')); bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=f'{dossier}/Mains.glb', export_format='GLB', use_selection=True, export_materials='NONE', export_animations=False, export_rest_position_armature=True); print('MAINS', len(L), 'triangles,', len(V), 'points par main', flush=True)


if __name__ == '__main__': main(sys.argv[1])
