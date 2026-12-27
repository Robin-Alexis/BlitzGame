"""Volumes des armes et des mains, pour savoir ce qui se traverse (numpy, numba et scipy ; aucun rendu, Blender inutile).

Chaque pièce devient une grille de distances : négative à l'intérieur, positive dehors. Un point d'une main est comparé à la grille
d'une pièce en une lecture, quelle que soit la pose. Unités : studs, dans le repère de modélisation (x droite, y avant, z haut)."""
import json, os, struct, sys
from unittest.mock import MagicMock
import numpy as np
from numba import njit
from scipy.ndimage import distance_transform_edt
import peau, squelette as Q
from peau import _cone

PAS = .03       # finesse des grilles
MARGE = .62     # distance connue autour d'une pièce ; au-delà, « loin » (une manche fait .5 de rayon)
LOIN = 9.
MANCHE = peau.REVERS[0]  # au-delà de cette longueur, l'avant-bras est couvert par la manche retroussée


def fiches():
    """Les fiches des armes ; elles sont dans les scripts de modélisation, qu'on charge ici sans Blender."""
    for m in ('bpy', 'bmesh', 'mathutils', 'mathutils.bvhtree', 'mathutils.noise'): sys.modules.setdefault(m, MagicMock())
    import brigade
    return {k: {a: b for a, b in f.items() if not callable(b)} for k, f in brigade.FICHES.items()}


def lire_maillages(dossier, nom):
    """{pièce: triangles (n, 3, 3)} dans le repère de modélisation, depuis <dossier>/<nom>.mesh"""
    b = open(f'{dossier}/{nom}.mesh', 'rb').read(); infos = json.load(open(f'{dossier}/{nom}.json'))['pieces']; n, = struct.unpack_from('<I', b, 4); o = 8; r = {}
    for _ in range(n):
        q, = struct.unpack_from('<H', b, o); o += 2; cle = b[o:o + q].decode(); o += q; np_, nt = struct.unpack_from('<II', b, o); o += 8
        P = np.frombuffer(b, '<f4', np_ * 3, o).reshape(-1, 3).astype(float); o += np_ * 32; T = np.frombuffer(b, '<u4', nt * 3, o).reshape(-1, 3); o += nt * 12
        court = cle.split('__')[1]; P = np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1) + np.array(infos[court]['centre']); r[court] = P[T]
    return r


@njit(cache=True)
def _croiser(T, nx, ny, nz):
    """Nombre d'enveloppes fermées autour de chaque case, en montant le long du troisième axe."""
    W = np.zeros((nx, ny, nz + 1), np.int32)
    for q in range(T.shape[0]):
        ax, ay, az = T[q, 0]; bx, by, bz = T[q, 1]; cx, cy, cz = T[q, 2]; det = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
        if det == 0: continue
        for i in range(max(0, int(np.ceil(min(ax, bx, cx)))), min(nx - 1, int(np.floor(max(ax, bx, cx)))) + 1):
            for j in range(max(0, int(np.ceil(min(ay, by, cy)))), min(ny - 1, int(np.floor(max(ay, by, cy)))) + 1):
                u = ((i - ax) * (cy - ay) - (cx - ax) * (j - ay)) / det; v = ((bx - ax) * (j - ay) - (i - ax) * (by - ay)) / det
                if u >= 0 and v >= 0 and u + v < 1:
                    k = int(np.ceil(az + u * (bz - az) + v * (cz - az)))
                    if k <= nz: W[i, j, max(k, 0)] += 1 if det < 0 else -1
    for i in range(nx):
        for j in range(ny):
            for k in range(1, nz + 1): W[i, j, k] += W[i, j, k - 1]
    return W[:, :, :nz]


class Volume:
    """Une pièce : grille de distances au repos."""
    def __init__(s, triangles, pas=PAS, marge=MARGE):
        s.pas = pas; T = triangles.astype(float); bas = T.reshape(-1, 3).min(0) - marge; s.o = bas + np.array([.0037, .0041, .0029]); s.n = np.ceil((T.reshape(-1, 3).max(0) + marge - bas) / pas).astype(int) + 1
        G = (T - s.o) / pas; n = s.n; votes = np.zeros(n, np.int8)  # trois directions, deux voix suffisent : une pièce mal fermée ne trompe pas
        for a, b, c in ((0, 1, 2), (1, 2, 0), (2, 0, 1)): votes += (np.moveaxis(_croiser(np.ascontiguousarray(G[:, :, [a, b, c]]), n[a], n[b], n[c]), (0, 1, 2), (a, b, c)) > 0).astype(np.int8)
        s.plein = votes >= 2
        s.d = ((distance_transform_edt(~s.plein) - distance_transform_edt(s.plein) - np.where(s.plein, -.5, .5)) * pas).astype(np.float32); s.volume = s.plein.sum() * pas ** 3

    @classmethod
    def forme(cls, f, bas, haut, pas=PAS, marge=MARGE):
        """Même chose à partir d'une distance signée connue exactement (les mains)."""
        s = cls.__new__(cls); s.pas = pas; s.o = np.array(bas, float) - marge + np.array([.0037, .0041, .0029]); s.n = np.ceil((np.array(haut, float) + marge - s.o) / pas).astype(int) + 1; G = s.o + np.stack(np.meshgrid(*map(np.arange, s.n), indexing='ij'), -1).reshape(-1, 3) * pas
        s.d = f(G).reshape(s.n).astype(np.float32); s.plein = s.d < 0; s.volume = s.plein.sum() * pas ** 3; return s

    def points(s, maille):
        """Points intérieurs régulièrement espacés, avec leur profondeur (positive)."""
        k = max(1, round(maille / s.pas)); I = np.argwhere(s.plein[k // 2::k, k // 2::k, k // 2::k]) * k + k // 2; return s.o + I * s.pas, -s.d[tuple(I.T)].astype(float), (k * s.pas) ** 3


@njit(cache=True)
def distances(d, o, pas, P, R, t):
    """Distance signée des points P (déplacés par R, t) à une pièce."""
    r = np.empty(len(P)); nx, ny, nz = d.shape
    for q in range(len(P)):
        x = (R[0, 0] * P[q, 0] + R[0, 1] * P[q, 1] + R[0, 2] * P[q, 2] + t[0] - o[0]) / pas; y = (R[1, 0] * P[q, 0] + R[1, 1] * P[q, 1] + R[1, 2] * P[q, 2] + t[1] - o[1]) / pas; z = (R[2, 0] * P[q, 0] + R[2, 1] * P[q, 1] + R[2, 2] * P[q, 2] + t[2] - o[2]) / pas
        if not (0 <= x < nx - 1 and 0 <= y < ny - 1 and 0 <= z < nz - 1): r[q] = LOIN; continue
        i, j, k = int(x), int(y), int(z); u, v, w = x - i, y - j, z - k
        r[q] = ((d[i, j, k] * (1 - w) + d[i, j, k + 1] * w) * (1 - v) + (d[i, j + 1, k] * (1 - w) + d[i, j + 1, k + 1] * w) * v) * (1 - u) + ((d[i + 1, j, k] * (1 - w) + d[i + 1, j, k + 1] * w) * (1 - v) + (d[i + 1, j + 1, k] * (1 - w) + d[i + 1, j + 1, k + 1] * w) * v) * u
    return r


def lire(vol, P, M):
    """Distances des points P à une pièce ; M mène du repère de P à celui de la pièce au repos."""
    return distances(vol.d, vol.o, vol.pas, P, np.ascontiguousarray(M[:3, :3]), np.ascontiguousarray(M[:3, 3]))


# ---------------------------------------------------------------- mains
MIROIR = np.array([-1., 1, 1])


@njit(cache=True)
def _cones(P, S):
    """Distance des points P à une réunion de troncs de cône S."""
    r = np.empty(len(P))
    for i in range(len(P)):
        m = LOIN
        for j in range(len(S)): m = min(m, _cone(P[i, 0], P[i, 1], P[i, 2], S[j]))
        r[i] = m
    return r


def chaine(X, R): return np.array([(*X[i], *X[i + 1], R[i], R[i + 1]) for i in range(len(X) - 1)])


class Mains:
    """Une grille de distances et des points intérieurs par os de la main fermée ; le bras (Bras) est coupé en avant-bras nu et manche."""
    def __init__(s, dossier=None, maille=.045):
        s.doigts = peau.boules(); s.vol, s.pts, S = {}, {}, {k: [] for k in Q.OS}
        for X, R, k, A, J in s.doigts.values():
            for i in range(len(X) - 1): S[Q.OS[k[i]]].append((*X[i], *X[i + 1], R[i], R[i + 1]))
        y = np.arange(-.86, -5.41, -.06); s.bras = np.stack([np.full(len(y), Q.POIGNET[0]), y, 0 * y], 1), peau.rayon_bras(y); S['Bras'] = chaine(*s.bras); paume = peau.Forme(None, ()); racines = np.array(S['Paume'])
        for k, c in S.items():
            c = np.array(c); X, R = np.concatenate([c[:, :3], c[:, 3:6]]), np.concatenate([c[:, 6], c[:, 7]])[:, None]; f = (lambda P, c=c: _cones(P, c)) if k != 'Paume' else lambda P: np.maximum(np.minimum(paume(P), _cones(P, racines)), -.70 - P[:, 1])
            s.vol[k] = Volume.forme(f, *(((X - R).min(0), (X + R).max(0)) if k != 'Paume' else ((-.1, -.72, -.44), (.46, .18, .44))))
            if k != 'Bras': s.pts[k] = s.vol[k].points(maille); continue
            P, h, v = s.vol[k].points(.08); q = P[:, 1] > MANCHE; s.pts['AvantBras'] = (P[q], h[q], v); s.pts['Manche'] = (P[~q], h[~q], v)
        s.gauche = {k: (P * MIROIR, h, v) for k, (P, h, v) in s.pts.items()}

    def points(s, cote): return s.pts if cote == 'D' else s.gauche

    def places(s, L):
        """Matrices par groupe de points, à partir de celles des os (gestes.Clip.main_entiere)."""
        return {**L, 'AvantBras': L['Bras'], 'Manche': L['Bras']}

    def distance(s, P, k, M, cote):
        """Distance des points P à l'os k de la main ; M mène du repère de P à celui de l'os."""
        if cote == 'G': M = np.diag([-1., 1, 1, 1]) @ M
        return lire(s.vol[k], P, M)
