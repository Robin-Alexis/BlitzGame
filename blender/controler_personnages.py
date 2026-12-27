"""Contrôles chiffrés des personnages rangés pour le jeu (jeu/atelier/donnees_personnages), dans plusieurs poses.
   python controler_personnages.py <Classe> [Classe ...]
« Vu de dos » : de 26 directions, part des points du personnage où le premier triangle rencontré est vu de dos ; dans Roblox, on verrait au travers.
Un personnage sain : 20 000 triangles au plus, 4 os au plus par point, aucune normale à l'envers, aucune miette, moins de 0,1 % vu de dos."""
import itertools, sys
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import personnages as M, ranger_personnages as R, vue_personnages as V
from personnages_formes import aretes
from squelette import unite

DIRECTIONS = [unite(np.array(d, float)) for d in itertools.product((-1, 0, 1), repeat=3) if any(d)]
ATTENDUES = ('modele', 'debout', 'tir', 'course', 'epaule', 'accroupi')


def morceaux(P, F, aire):
    """Nombre de morceaux séparés une fois les points de même place soudés, et combien sont minuscules."""
    u = np.unique(np.rint(P * 2e4).astype(int), axis=0, return_inverse=True)[1].ravel(); G = u[F]; E = aretes(G); n = u.max() + 1
    k, m = connected_components(coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (n, n)), directed=False); m = m[G[:, 0]]; X = P[F]
    bas, haut = np.full((k, 3), 9.), np.full((k, 3), -9.); np.minimum.at(bas, m, X.min(1)); np.maximum.at(haut, m, X.max(1)); surface = np.bincount(m, aire, k)
    return (surface > 0).sum(), ((surface > 0) & (np.linalg.norm(haut - bas, axis=1) < .05)).sum()


def vu_de_dos(P, F, T=700):
    """Part de ce qu'on voit qui est l'envers d'un triangle."""
    vus = dos = 0; c = (P.min(0) + P.max(0)) / 2; P = P - c; k = T * .48 / np.linalg.norm(P, axis=1).max()
    for d in DIRECTIONS:
        a = unite(np.cross(d, (0, 1., 0) if abs(d[1]) < .9 else (1., 0, 0))); b = np.cross(a, d); S = np.stack([T / 2 + P @ a * k, T / 2 - P @ b * k], 1)
        num = V._tramer(S[F], (P @ d + 20)[F], T, T)[1]; X = P[F[num[num >= 0]]]; vus += len(X); dos += (np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]) @ d < 0).sum()
    return dos / vus


def controler(classe):
    t = R.relire(R.SORTIE, classe); P, N, F, W, uv = (t[k] for k in ('P', 'N', 'F', 'W', 'uv')); o = M.charger(classe).OSSATURE
    X = P[F]; n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); aire = np.linalg.norm(n, axis=1) / 2; a, b = uv[F[:, 1]] - uv[F[:, 0]], uv[F[:, 2]] - uv[F[:, 0]]
    envers = aire[(n * N[F].mean(1)).sum(1) < 0].sum() / aire.sum(); k, miettes = morceaux(P, F, aire); somme = W.sum(1); normes = np.linalg.norm(N, axis=1)
    print(f'{classe} : {len(F)} triangles, {len(P)} points, {(W > 0).sum(1).max()} os au plus, poids {somme.min():.3f} à {somme.max():.3f}, normales {normes.min():.2f} à {normes.max():.2f}')
    print(f'  normales à l\'envers {envers:.2%}, triangles plats {(aire < 1e-7).sum()}, sans image {(np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]) < 2e-9).sum()}, {k} morceaux dont {miettes} miettes')
    r = {p: vu_de_dos(P if p == 'modele' else o.suivre(P / o.echelle, N, W, o.poser(V.POSES[p]))[0], F) for p in ATTENDUES}
    print('  vu de dos :', ', '.join(f'{p} {x:.2%}' for p, x in r.items()), flush=True)


if __name__ == '__main__':
    for c in sys.argv[1:]: controler(c)
