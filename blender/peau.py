"""La peau des mains : une seule surface lisse, du poignet au bout des doigts, et les os qui la plient (python système, sans Blender). Le gant est dans gants.py.
   python peau.py <dossier>      écrit Peau.npz, que brigade_mains.py habille (dépliage, écrou, os) dans Blender
Chaque doigt est un tube autour d'une courbe douce qui passe par ses articulations ; paume et doigts se fondent l'un dans l'autre.
Il n'y a donc aucune jointure : quand la main bouge, chaque point suit un mélange de ses os les plus proches, et la peau s'étire sans se casser.
Deux doigts voisins ne sont jamais dans la même nappe (index et annulaire d'un côté, majeur et petit de l'autre, sur la même paume) : le pli
entre eux est leur vraie rencontre, il reste net dans toutes les poses.
Repère : voir squelette.py. Main droite, dans la pose squelette.POSE_PEAU ; la gauche est son miroir."""
import os, sys
import numpy as np
from math import pi
from numba import njit
import squelette as Q
from squelette import unite

PEAU, REVERS_, MANCHE, LAITON = range(4)  # surfaces, dans l'ordre que lit peinture_mains.py
CHAINES = [*Q.CENTRES]                      # Index, Majeur, Annulaire, Petit, Pouce
MAILLE = .036                               # côté d'un carreau de peau
BOUT = -1.52                                # la peau s'arrête là, cachée sous la manche retroussée
# Paume et poignet : un seul volume lisse, donné par ses contours en travers de la main : y, dos (x), creux (x), demi-largeur, arrondi (2 = ovale, plus = plus carré)
PALME = np.array([(-2.2, .457, -.137, .316, 2.), (-1.9, .452, -.132, .309, 2.), (-1.6, .441, -.121, .296, 2.), (-1.35, .427, -.107, .277, 2.), (-1.1, .406, -.086, .25, 2.), (-.9, .385, -.065, .226, 2.), (-.76, .373, -.053, .212, 2.), (-.66, .37, -.05, .21, 2.), (-.55, .377, -.04, .226, 2.1), (-.42, .387, .002, .272, 2.25), (-.28, .402, .058, .326, 2.4), (-.15, .413, .122, .358, 2.5), (-.03, .415, .18, .36, 2.5), (.1, .41, .2, .35, 2.5)])
FIN_PALME, MILIEU = .02, .008  # fin de la paume entre les doigts, décalage en largeur
LARGEURS = {'Index': (.16, .145, .1), 'Majeur': (.16, .145, .1), 'Annulaire': (.16, .145, .1), 'Petit': (.15, .125, .09), 'Pouce': (.22, .15)}  # demi-longueur de peau qui plie à chaque articulation
COUPES = {n: (.16, .13) if n == 'Pouce' else (.14, .13, .1) for n in CHAINES}  # jusqu'où chaque coude est arrondi
PLI_POIGNET = .15
NAPPES = (('Index', 'Annulaire', 'Pouce'), ('Majeur', 'Petit', 'Pouce'))


# ---------------------------------------------------------------- lignes des doigts
def souple(x, X, Y):
    """Courbe lisse sans bosse passant par les points (X, Y)."""
    X, Y = np.array(X, float), np.array(Y, float); h, p = np.diff(X), np.diff(Y) / np.diff(X); m = np.zeros(len(X)); m[0], m[-1] = p[0], p[-1]; ok = p[:-1] * p[1:] > 0; a, b = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]
    with np.errstate(divide='ignore', invalid='ignore'): m[1:-1] = np.where(ok, (a + b) / (a / p[:-1] + b / p[1:]), 0)
    i = np.clip(np.searchsorted(X, x, 'right') - 1, 0, len(h) - 1); t = (x - X[i]) / h[i]; return Y[i] * (2 * t ** 3 - 3 * t * t + 1) + h[i] * m[i] * (t ** 3 - 2 * t * t + t) + Y[i + 1] * (3 * t * t - 2 * t ** 3) + h[i] * m[i + 1] * (t ** 3 - t * t)


def douce(x): x = np.clip(x * .5 + .5, 0, 1); return x * x * x * (x * (6 * x - 15) + 10)


def parts(s, J, larg):
    """Part de chaque os d'un doigt (paume comprise) à l'abscisse s : la bascule se fait en douceur autour de chaque articulation J."""
    r, reste = [], np.ones(len(s))
    for j, w in zip(J, larg): b = douce((s - j) / w); r.append(reste * (1 - b)); reste = reste * b
    return np.stack(r + [reste], 1)


def ligne(points, rayons, coupe):
    """Ligne centrale d'un doigt : une courbe ronde, sans coude, qui passe tout près de ses articulations.
    Rend points, rayons, abscisses, et l'abscisse de chaque articulation."""
    P, r = np.array(points, float), np.array(rayons, float); L = np.linalg.norm(np.diff(P, axis=0), axis=1); S = np.concatenate([[0], np.cumsum(L)]); X, A = [P[0]], [0.]
    for j in range(1, len(P) - 1):
        c = min(coupe[j - 1], L[j - 1] * .49, L[j] * .49); a, b = P[j] + (P[j - 1] - P[j]) * c / L[j - 1], P[j] + (P[j + 1] - P[j]) * c / L[j]
        for t in np.linspace(0, 1, 10): X.append((1 - t) ** 2 * a + 2 * t * (1 - t) * P[j] + t * t * b); A.append(S[j] + (2 * t - 1) * c)
    A = np.array(A + [S[-1]]); return np.array(X + [P[-1]]), souple(A, S, r), A, S[1:-1]


def lignes(B=None):
    """Ligne centrale de chaque doigt, de la paume à l'extrémité, dans la pose donnée (matrices des os)."""
    B = B or Q.POSE_PEAU; r = {}
    for n in CHAINES: C, R = Q.CENTRES[n], Q.RAYONS[n]; r[n] = ligne([np.array(Q.RACINES[n], float)] + [Q.porter(B[f'{n}{max(i, 1)}'], c) for i, c in enumerate(C)], (.12 if n == 'Pouce' else .06, *R), COUPES[n])
    return r


# ---------------------------------------------------------------- forme : distance signée à la peau
@njit(cache=True)
def _cone(px, py, pz, s):
    """Distance d'un point au tronc de cône s = (a, b, ra, rb), terminé par deux boules."""
    dx, dy, dz = s[3] - s[0], s[4] - s[1], s[5] - s[2]; L2 = dx * dx + dy * dy + dz * dz + 1e-18; h = s[6] - s[7]; a2 = L2 - h * h; i = 1 / L2; qx, qy, qz = px - s[0], py - s[1], pz - s[2]; y = qx * dx + qy * dy + qz * dz; z = y - L2
    ux, uy, uz = qx * L2 - dx * y, qy * L2 - dy * y, qz * L2 - dz * y; x2 = ux * ux + uy * uy + uz * uz; y2, z2 = y * y * L2, z * z * L2; k = np.sign(h) * h * h * x2
    if np.sign(z) * a2 * z2 > k: return np.sqrt(x2 + z2) * i - s[7]
    if np.sign(y) * a2 * y2 < k: return np.sqrt(x2 + y2) * i - s[6]
    return (np.sqrt(max(x2 * a2 * i, 0.)) + y * h) * i - s[6]


@njit(cache=True)
def _fondre(a, b, k): h = min(max(.5 + .5 * (b - a) / k, 0.), 1.); return b + (a - b) * h - k * h * (1 - h)  # réunion de deux formes, raccord arrondi


@njit(cache=True)
def _paume(x, y, z, T, y0, pas):
    """Distance (premier ordre) au volume de la paume ; T = contours tous les « pas » depuis y0."""
    u = min(max((y - y0) / pas, 0.), len(T) - 1.001); i = int(u); u -= i; dos, creux, a, n = [T[i, k] * (1 - u) + T[i + 1, k] * u for k in range(4)]; b = (dos - creux) / 2; p, q = abs(x - (dos + creux) / 2) / b, abs(z - MILIEU * min(max((y + .6) / .5, 0.), 1.)) / a
    r = (p ** n + q ** n) ** (1 / n)
    if r < .3: return -.1
    k = r ** (1 - n); return (r - 1) / np.sqrt((k * p ** (n - 1) / b) ** 2 + (k * q ** (n - 1) / a) ** 2)


@njit(cache=True)
def _champ(P, S, deb, T, y0, pas, kd, kt):
    """Distance à la main : doigts S[deb[c]:deb[c+1]], le dernier est le pouce ; raccords doigts-paume kd, pouce-paume kt. Rend aussi l'écart entre
    le doigt le plus proche et la paume : au-delà de kd, le doigt n'y change plus rien."""
    r, q = np.empty(len(P)), np.empty(len(P)); n = len(deb) - 1
    for i in range(len(P)):
        x, y, z = P[i]; d = -_fondre(-_paume(x, y, z, T, y0, pas), FIN_PALME - y, .1); f = 9.; pouce = 9.
        for c in range(n):
            m = 9.
            for j in range(deb[c], deb[c + 1]): m = min(m, _cone(x, y, z, S[j]))
            if c < n - 1: f = min(f, m)
            else: pouce = m
        q[i] = f - d; r[i] = _fondre(_fondre(d, f, kd), pouce, kt)
    return r, q


class Forme:
    """La main comme distance signée, dans une pose donnée des os ; doigts = ceux qu'on dessine, le pouce en dernier."""
    KD, KT, PAS = .078, .15, .01

    def __init__(s, B=None, doigts=CHAINES):
        s.lignes = lignes(B); S, s.deb = [], [0]
        for n in doigts: X, R, *_ = s.lignes[n]; S += [(*X[i], *X[i + 1], R[i], R[i + 1]) for i in range(len(X) - 1)]; s.deb.append(len(S))
        s.S, s.deb = np.array(S, float).reshape(-1, 8), np.array(s.deb); y = np.arange(PALME[0, 0], PALME[-1, 0] + .005, s.PAS); s.T = np.stack([souple(y, PALME[:, 0], PALME[:, k]) for k in range(1, 5)], 1)

    def champ(s, P): return _champ(np.ascontiguousarray(P, float), s.S, s.deb, s.T, PALME[0, 0], s.PAS, s.KD, s.KT)
    def __call__(s, P): return s.champ(P)[0]
    def pente(s, P): e = 2e-4; return np.stack([(s(P + d) - s(P - d)) / (2 * e) for d in np.eye(3) * e], 1)


# ---------------------------------------------------------------- maillage
def carreaux(f, lo, hi, h):
    """Surface f = 0 en carreaux à quatre côtés, un point par cube traversé (positions grossières)."""
    ax = [np.arange(lo[i] - 2 * h, hi[i] + 3 * h, h) for i in range(3)]; G = np.stack(np.meshgrid(*ax, indexing='ij'), -1); s = f(G.reshape(-1, 3)).reshape(G.shape[:3]) < 0
    c = sum(s[i:s.shape[0] - 1 + i, j:s.shape[1] - 1 + j, k:s.shape[2] - 1 + k].astype(int) for i in (0, 1) for j in (0, 1) for k in (0, 1)); actif = (c > 0) & (c < 8); num = np.full(c.shape, -1); num[actif] = np.arange(actif.sum()); X = np.argwhere(actif) * h + [a[0] + h / 2 for a in ax]; faces = []
    for a in range(3):
        b, e = [(1, 2), (2, 0), (0, 1)][a]; S = np.moveaxis(s, (a, b, e), (0, 1, 2)); M = np.moveaxis(num, (a, b, e), (0, 1, 2)); x = np.argwhere(S[:-1, 1:-1, 1:-1] != S[1:, 1:-1, 1:-1]) + (0, 1, 1); i, j, k = x.T; faces.append(np.stack([M[i, j - 1, k - 1], M[i, j, k - 1], M[i, j, k], M[i, j - 1, k]], 1))
    return X, np.concatenate(faces)


def mailler(f, lo, hi, h, tours=24):
    """Surface f = 0 en petits carreaux réguliers, tous à quatre côtés, ramenés exactement sur elle ; rend points, carreaux et normales exactes."""
    for essai in range(8):  # la grille glisse un peu tant qu'un carreau est ambigu (arête commune à plus de deux carreaux)
        X, F = carreaux(f, np.array(lo) - h * .13 * essai, hi, h); E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]])
        if np.unique(np.sort(E, axis=1), axis=0, return_counts=True)[1].max() == 2: break
    else: raise RuntimeError('maillage ambigu')
    E = aretes(F); deg = np.bincount(E.ravel(), minlength=len(X))[:, None]

    def ramener(X, fois=1):
        for _ in range(fois): g = f.pente(X); X = X - g * (f(X) / np.maximum((g * g).sum(1), .2))[:, None]
        return X
    X = ramener(X, 3)
    for _ in range(tours): X = ramener(X + .6 * (voisins(X, E) / deg - X))
    X = ramener(X, 3); N = unite(f.pente(X)); C = np.cross(X[F[:, 2]] - X[F[:, 0]], X[F[:, 3]] - X[F[:, 1]]); return X, np.where(((C * N[F].mean(1)).sum(1) < 0)[:, None], F[:, ::-1], F), N


def aretes(F): return np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]), axis=1), axis=0)
def voisins(V, E): M = np.zeros_like(V); np.add.at(M, E[:, 0], V[E[:, 1]]); np.add.at(M, E[:, 1], V[E[:, 0]]); return M


# ---------------------------------------------------------------- poids des os
def abscisse(P, X, R, A):
    """Pour chaque point : distance à un doigt et position le long de sa ligne."""
    a, b = X[:-1], X[1:]; d = b - a; L2 = (d * d).sum(1); t = np.clip(((P[:, None] - a) * d).sum(2) / L2, 0, 1); q = a + d * t[..., None]; e = np.linalg.norm(P[:, None] - q, axis=2) - (R[:-1] + (R[1:] - R[:-1]) * t); i = e.argmin(1); k = np.arange(len(P)); return e[k, i], A[i] + (A[i + 1] - A[i]) * t[k, i]


def poids(P, E, l, doigts):
    """Part de chaque os dans le mouvement de chaque point de la peau (n, os), quatre os au plus."""
    W = np.zeros((len(P), len(Q.OS))); num = {k: i for i, k in enumerate(Q.OS)}; D, V = [], []
    for n in doigts:
        X, R, A, J = l[n]; d, s = abscisse(P, X, R, A); v = np.zeros_like(W); v[:, [num['Paume']] + [num[f'{n}{i + 1}'] for i in range(len(J))]] = parts(s, J, LARGEURS[n]); D.append(d); V.append(v)
    D = np.stack(D, 1); phi = np.exp(-(D - D.min(1, keepdims=True)) / .035); phi /= phi.sum(1, keepdims=True)
    for c, v in enumerate(V): W += phi[:, c:c + 1] * v
    b = douce((P[:, 1] - Q.POIGNET[1]) / PLI_POIGNET); W *= b[:, None]; W[:, num['Bras']] += 1 - b; deg = np.bincount(E.ravel(), minlength=len(P))[:, None]
    for _ in range(14): W = .5 * W + .5 * voisins(W, E) / deg
    return resserrer(W)


def resserrer(W):
    """Quatre os au plus par point, en 255es, somme exacte."""
    W = np.where(W >= np.sort(W, 1)[:, -4:-3], W, 0); W = np.where(W < .004, 0, W); W /= W.sum(1, keepdims=True); I = np.floor(W * 255); manque = (255 - I.sum(1)).astype(int); r = np.argsort(-(W * 255 - I), axis=1)
    for k in range(manque.max(initial=0)): q = manque > k; I[np.flatnonzero(q), r[q, k]] += 1
    return I / 255


# ---------------------------------------------------------------- manche retroussée
def tournee(y, r, n, ecart=0.):
    """Surface tournée autour de l'avant-bras : contour (y, r) parcouru d'un bout à l'autre, plus un écart au rayon (contour, angle) ; rend points,
    carreaux, normales et dépliage (la couture est dessous)."""
    m = len(y); W = pi + 2 * pi * np.arange(n) / n; R = r[:, None] + ecart * np.ones((m, n)); P = np.stack([Q.POIGNET[0] + R * np.cos(W), np.repeat(y[:, None], n, 1), Q.POIGNET[2] + R * np.sin(W)], -1); ty, tr = np.gradient(y), np.gradient(r); N = unite(np.stack([-ty[:, None] * np.cos(W), np.repeat(tr[:, None], n, 1), -ty[:, None] * np.sin(W)], -1))
    if np.any(ecart): X = unite(np.cross(np.gradient(P, axis=0), np.roll(P, -1, 1) - np.roll(P, 1, 1))); N = X * np.sign((X * N).sum(2, keepdims=True))
    i, j = [x.ravel() for x in np.meshgrid(np.arange(m - 1), np.arange(n), indexing='ij')]; k = (j + 1) % n; F = np.stack([i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j], 1); P, N = P.reshape(-1, 3), N.reshape(-1, 3); fin = 1 - .72 * douce((-2.45 - y) / .4)  # plus loin, la manche n'est jamais à l'écran : elle prend moins de place dans l'image
    s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(y), np.diff(r)) * (fin[1:] + fin[:-1]) / 2)]); large = 2 * pi * r / n * fin
    U = np.stack([np.stack([(j + a - n / 2) * large[i + b], s[i + b]], 1) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))], 1); C = np.cross(P[F[:, 2]] - P[F[:, 0]], P[F[:, 3]] - P[F[:, 1]]); q = (C * N[F].mean(1)).sum(1) < 0; F[q], U[q] = F[q][:, ::-1], U[q][:, ::-1]; return P, F, N, U


REVERS = (-1.26, -1.7)  # la manche est retroussée entre ces deux hauteurs ; avant, l'avant-bras est nu
ECROU = -1.56           # hauteur de l'écrou de laiton, posé sur le revers


def revers():
    """La toile roulée sur elle-même : une large bande aux bords ronds, posée sur l'avant-bras (contour y, r)."""
    e = .024; a = np.linspace(-.5 * pi, .5 * pi, 8); y0, y1 = REVERS[0] - e, REVERS[1] + e; r0, r1 = .318, .336; Y = np.linspace(y0 - .03, y1 + .03, 15); u = (y0 - Y) / (y0 - y1)
    bande = r0 + e + .002 + (r1 - r0) * u + .006 * np.sin(pi * u) - .009 * np.exp(-((Y + 1.425) / .014) ** 2)  # le creux : la bande est roulée deux fois
    c = np.array([(-1.5, .297), (-1.38, .295)] + [(y0 + e * np.cos(t), r0 + e * np.sin(t)) for t in a] + list(zip(Y, bande)) + [(y1 - e * np.cos(t), r1 + e * np.sin(t)) for t in a[::-1]] + [(-1.63, .309), (-1.57, .307)]); return c[:, 0], c[:, 1]


def manche(debut=-1.6, fin=-5.4):
    """La manche sous le revers, qui s'élargit vers le coude."""
    y = np.concatenate([np.arange(debut, -3., -.065), [-3.1, -3.3, -3.6, -4., -4.6, fin]]); return y, souple(-y, [1.55, 1.7, 1.86, 2.3, 3.4, 5.5], [.3, .316, .336, .37, .45, .585])


def drape(y, a, force=1.):
    """Plis de la toile, à la hauteur y et à l'angle a : écart au rayon moyen (stud), doux et en spirale, plus marqué près du revers."""
    y, a = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float)); v = np.zeros(y.shape)
    for k, m, p, f in ((2, 5.4, .4, .45), (3, -6.3, 2.1, .3), (1, 10.5, 4., .4)): v += f * (.5 + .5 * np.sin(k * a + m * y + p + .7 * np.sin(1.9 * y + k + a))) ** 2.2
    return force * (.020 + .020 * np.exp(-((y + 1.93) / .32) ** 2)) * (v - .42)


def rayon_nu(y): return np.maximum(*[souple(np.asarray(y, float), PALME[:, 0], c) for c in ((PALME[:, 1] - PALME[:, 2]) / 2, PALME[:, 3])])


def rayon_bras(y):
    """Rayon du bras à la hauteur y : avant-bras nu, revers, puis manche."""
    y = np.asarray(y, float); r = np.where(y > REVERS[0] - .1, rayon_nu(np.maximum(y, PALME[0, 0])), 0)
    for Y, R, plus in ((*revers(), 0), (*manche(), .008)):
        for i in np.flatnonzero(np.diff(Y)):
            t = (y - Y[i]) / (Y[i + 1] - Y[i]); r = np.maximum(r, np.where((t >= 0) & (t <= 1), R[i] + (R[i + 1] - R[i]) * t + plus, 0))
    return r


def nappe(i):
    """Une nappe de peau : la paume et quelques doigts, sans ce que l'autre nappe montre déjà ou cache toujours."""
    f, autre = Forme(None, NAPPES[i]), Forme(None, NAPPES[1 - i]); X, F, N = mailler(f, (-.55, -1.7, -.66), (.52, .72, .62), MAILLE); W = poids(X, aretes(F), f.lignes, NAPPES[i]); g = X[F][:, :, 1].min(1) > BOUT; e = autre(X)
    siens = W[:, [k for k, n in enumerate(Q.OS) if n.rstrip('123') in NAPPES[i][:2]]].sum(1)
    if i: g &= ((e > 5e-4) | (e < -5e-4) & (e > -.07) & (siens > .03))[F].any(1)         # la paume et le pouce, confondus, sont dans la première nappe
    else: g &= ~((e < -.04) & (W[:, 0] > .97))[F].all(1)                                 # fond de la paume, toujours sous la racine des autres doigts
    F = F[g]; v = np.unique(F); num = np.full(len(X), -1); num[v] = np.arange(len(v)); return (X[v], num[F], N[v], None, W[v], PEAU), (X, W)


def modeler():
    """Toute la main droite et son bras, sauf l'écrou de laiton : points, carreaux, normales, dépliage (aucun pour la peau), poids des os et surface.
    Le gant (gants.py) couvre la paume : la peau qu'il cache n'est pas gardée."""
    import gants
    peaux, pleines = zip(nappe(0), nappe(1)); peaux, gant = gants.enfiler(peaux, pleines); l = [*peaux, *gant]; bras = np.zeros((1, len(Q.OS))); bras[0, -1] = 1
    for (y, r), n, s in ((revers(), 34, REVERS_), (manche(), 30, MANCHE)): a = pi + 2 * pi * np.arange(n) / n; P, F, N, U = tournee(y, r, n, drape(y[:, None], a, .35 if s == REVERS_ else 1.)); l.append((P, F, N, U, np.repeat(bras, len(P), 0), s))
    return l


# ---------------------------------------------------------------- pose
def matrices(A, cote=1):
    """Matrices de peau (os, 3, 4) : elles mènent les points modelés à la pose A (gestes.articuler), même mélange que dans le jeu."""
    return np.array([(A[k] @ np.linalg.inv(Q.modelee(k, cote)))[:3] for k in Q.OS])


def plier(P, N, W, A, cote=1):
    """Points et normales de la peau quand les os prennent la pose A."""
    M = np.tensordot(W, matrices(A, cote), 1); return np.einsum('nij,nj->ni', M[:, :, :3], P) + M[:, :, 3], unite(np.einsum('nij,nj->ni', M[:, :, :3], N))


def boules():
    """Chaque doigt en suite de boules, main fermée : {doigt: (centres, rayons, os, abscisses, articulations)}. L'os d'une boule est celui qui la
    porte le plus ; sa place est la moyenne entre la peau exacte main fermée et la peau exacte dans la pose modelée."""
    M = matrices({**Q.plier_doigts(), 'Bras': np.eye(4)}); r = {}
    for n, (X, R, A, J) in lignes().items():
        num = np.array([0] + [Q.OS.index(f'{n}{i + 1}') for i in range(len(J))]); w = parts(A, J, LARGEURS[n]); Y = np.einsum('kij,nj->nki', M[num][:, :, :3], X) + M[num][:, :, 3]; k = np.searchsorted(J, A, 'right'); r[n] = (.5 * (np.einsum('nk,nki->ni', w, Y) + Y[np.arange(len(X)), k]), R, num[k], A, J)
    return r


def charger(dossier):
    """La peau déjà modelée (Peau.npz), sinon on la refait."""
    f = f'{dossier}/Peau.npz'
    if not os.path.exists(f): return modeler()
    d = np.load(f); return [tuple(d[c + str(i)] if c + str(i) in d else None for c in 'PFNUW') + (int(d[f's{i}']),) for i in range(int(d['n']))]


def main(dossier):
    r = {}
    for i, (P, F, N, U, W, s) in enumerate(modeler()): r.update({f'P{i}': P, f'F{i}': F, f'N{i}': N, f'W{i}': W, f's{i}': s}); r.update({f'U{i}': U} if U is not None else {})
    np.savez(f'{dossier}/Peau.npz', n=i + 1, ecrou=(ECROU, float(rayon_bras(ECROU)), float(rayon_bras(ECROU - .05) - rayon_bras(ECROU + .05)) / .1), **r); print('PEAU', sum(2 * len(r[f'F{k}']) for k in range(i + 1)), 'triangles')


if __name__ == '__main__': main(sys.argv[1])
