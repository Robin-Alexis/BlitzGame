"""Contrôle de ce que voit le joueur pendant les gestes : mains qui bouchent la vue, mains qui filent d'un bond.
   python ecran_brigade.py <dossier masques> [--ips 30] [Nom ...]      (PROCESSUS=3 : calculs en parallèle)
   vue   = part de l'écran cachée par une main et son bras, et leur distance à la caméra
   bond  = chemin fait à l'écran en une image (part de sa hauteur, à 60 images par seconde), comparé à l'allure juste autour"""
import sys, os
from concurrent.futures import ProcessPoolExecutor
from math import radians, tan
import numpy as np
import peau, volumes as V, vue_rapide
from collisions_brigade import discret

LARGEUR, HAUTEUR = 128, 72
CHAMP = tan(radians(35))
# au-delà, le défaut se voit
VUE_MAX, PRES_MAX = .35, .35  # part de l'écran, distance à la caméra (stud)
BOND_MAX, BOND_RELATIF = .1, 2.4  # part de la hauteur d'écran par image, et combien de fois l'allure autour
FRANCS = ('Tir', 'Melee')  # gestes secs exprès


def projeter(X):
    y = np.maximum(X[..., 1], .03); k = HAUTEUR / 2 / CHAMP
    return X[..., 1] > .03, np.stack([LARGEUR / 2 + X[..., 0] / y * k, HAUTEUR / 2 - X[..., 2] / y * k], -1), 1 / y


def dans_le_champ(X, marge=0.): y = np.abs(X[..., 1]) * CHAMP; return (np.abs(X[..., 0]) < y * LARGEUR / HAUTEUR + marge) & (np.abs(X[..., 2]) < y + marge)


def cache(s, c, t):
    """Pour chaque main : (part de l'écran cachée, distance à la caméra)."""
    W = c.ecran(t); im = np.zeros((HAUTEUR, LARGEUR, 3)); prof = np.full((HAUTEUR, LARGEUR), 1 / 60.); pres = {}

    def peindre(X, F, couleur):
        vu, E, Z = projeter(X); g = vu[F].all(1)
        if g.any(): vue_rapide._peindre(E[F[g]], Z[F[g]], np.tile(couleur, (g.sum(), 1)), im, prof)
    for k, A in s.visibles(c, t).items():
        M = W @ np.linalg.inv(A); X = (s.tri[k] @ M[:3, :3].T + M[:3, 3]).reshape(-1, 3); peindre(X, np.arange(len(X)).reshape(-1, 3), (0., 0., 0.))
    for i, q in enumerate('DG'):
        if q == 'G' and not c.H['G'] and not c.f.get('gauche'): continue
        e = 1 if q == 'D' else -1; os_ = c.main_entiere(q, t); pres[q] = 9.
        for P, F, N, _, B, _ in s.gant:
            X, _ = peau.plier(P * (e, 1, 1), N * (e, 1, 1), B, os_, e); X = X @ W[:3, :3].T + W[:3, 3]
            peindre(X, np.concatenate([F[:, :3], F[:, [0, 2, 3]]]), np.eye(3)[i]); y = X[(X[:, 1] > -.05) & dans_le_champ(X, .1), 1]; pres[q] = min(pres[q], y.min(initial=9.))
    return {q: (im[..., 'DG'.index(q)].mean(), d) for q, d in pres.items()}


def bonds(c, cote):
    """Instants où la main part d'un coup sec, à l'écran : (instant, chemin, combien de fois l'allure autour). Un chargeur ou une culasse qui claque (marque du geste) est voulu."""
    T = np.arange(0, c.duree + 1e-6, 1 / 60); X = np.array([(c.ecran(t) @ c.place_main(cote, t))[:3, 3] for t in T]); vu = (X[:, 1] > .3) & dans_le_champ(X); y = np.maximum(X[:, 1], .3) * CHAMP * 2
    v = np.linalg.norm(np.diff(np.c_[X[:, 0] / y, X[:, 2] / y], axis=0), axis=1); r = []
    for i in np.flatnonzero(vu[1:] & vu[:-1] & (v > BOND_MAX)):
        k = v[i] / v[max(0, i - 6):i + 7].mean()
        if any(abs(T[i] - m) < .09 for m, _ in c.marques): continue
        if k > BOND_RELATIF and v[i] == v[max(0, i - 3):i + 4].max(): r.append((T[i], v[i], k))
    return r


def controler(a):
    dossier, nom, ips = a; s = vue_rapide.preparer(dossier, nom); r = []
    for n, c in s.clips.items():
        vus = {}
        for t in ([0.] if n == 'Repos' else np.arange(0, c.duree + 1e-6, 1 / ips)):
            for q, (part, pres) in cache(s, c, t).items(): vus.setdefault(q, []).append((float(t), float(part), float(pres)))
        for q, l in vus.items():
            r.append((n, q, max(l, key=lambda x: x[1]), min(l, key=lambda x: x[2]), [] if n in FRANCS or c.boucle else bonds(c, q)))
    return r


def main():
    a = sys.argv[1:]; ips = 30
    if '--ips' in a: i = a.index('--ips'); ips = float(a[i + 1]); del a[i:i + 2]
    dossier, noms = a[0], a[1:] or list(V.fiches()); total = 0
    with ProcessPoolExecutor(min(int(os.environ.get('PROCESSUS', 3)), len(noms)), initializer=discret) as ex:
        for nom, r in zip(noms, ex.map(controler, [(dossier, n, ips) for n in noms])):
            pire = max(r, key=lambda x: x[2][1]); l = []
            for n, q, vue, pres, b in r:
                if vue[1] > VUE_MAX: l.append(f'{n} {q} cache {vue[1]:.0%} de la vue à {vue[0]:.2f} s')
                if pres[2] < PRES_MAX: l.append(f'{n} {q} à {pres[2]:.2f} stud de la caméra à {pres[0]:.2f} s')
                l += [f'{n} {q} bond de {v:.0%} à {t:.2f} s ({k:.1f} fois l\'allure autour)' for t, v, k in b]
            total += len(l); print('ECRAN', f'{nom:16s}', 'OK' if not l else f'{len(l)} à voir', f'  (au plus {pire[2][1]:.0%} : {pire[0]} {pire[1]} à {pire[2][0]:.2f} s)'); [print('   -', x) for x in l]
    print('TOTAL', total)


if __name__ == '__main__': main()
