"""Les gants : épais, lisses, un peu brillants, à la couleur de l'équipe. Ils couvrent toute la main, du bout des doigts au poignet.
Le gant est la forme de la main (peau.py) grossie : beaucoup sur le dos, peu du côté qui touche l'arme. Chaque point suit les mêmes os que la peau
juste dessous : rien ne la traverse, quelle que soit la pose, et aucun bord ne se voit aux articulations. De la peau, il ne reste que l'avant-bras.
Appelé par peau.py ; peinture_mains.py relit ici les repères de la main, la sangle et l'emblème."""
import numpy as np
from math import pi
from numba import njit, prange
from scipy.spatial import cKDTree
import peau, squelette as Q
from peau import CHAINES, PALME, unite

GANT, OURLET = 4, 5       # surfaces, à la suite de celles de peau.py
DOS, CREUX = .036, .014   # épaisseur sur le dos de la main et des doigts, et du côté qui touche l'arme
MAILLE = .037             # côté d'un carreau (Roblox refuse plus de 20 000 triangles par main)
FIN_BRAS = -.93           # le gant s'arrête là, sur l'avant-bras
SANGLE = (-.835, -.690)   # la bande qui serre le poignet
EMBLEME = (-.300, .165)   # hauteur du centre et rayon, au milieu du dos de la main
RENTRE = .05              # l'avant-bras continue un peu sous l'ourlet


def pas(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- repères sur la main modelée
@njit(cache=True, parallel=True)
def _doigts(P, X, R, A, D, L, deb):
    """Pour chaque point : doigt le plus proche, distance à sa peau, place le long de sa ligne (bout dépassé compris), écart côté dos et en largeur."""
    r = np.empty((len(P), 5), np.float32)
    for i in prange(len(P)):
        m = 1e9; x, y, z = P[i, 0], P[i, 1], P[i, 2]
        for c in range(len(deb) - 1):
            for j in range(deb[c], deb[c + 1] - 1):
                dx, dy, dz = X[j + 1, 0] - X[j, 0], X[j + 1, 1] - X[j, 1], X[j + 1, 2] - X[j, 2]; l2 = dx * dx + dy * dy + dz * dz + 1e-12; t = ((x - X[j, 0]) * dx + (y - X[j, 1]) * dy + (z - X[j, 2]) * dz) / l2; u = min(max(t, 0.), 1.)
                vx, vy, vz = x - X[j, 0] - dx * u, y - X[j, 1] - dy * u, z - X[j, 2] - dz * u; e = np.sqrt(vx * vx + vy * vy + vz * vz) - R[j] - (R[j + 1] - R[j]) * u
                if e < m:
                    m = e; s = A[j] + (A[j + 1] - A[j]) * u
                    if t > 1 and j == deb[c + 1] - 2: s += (t - 1) * np.sqrt(l2)
                    r[i, 0] = c; r[i, 1] = e; r[i, 2] = s
                    r[i, 3] = vx * (D[j, 0] * (1 - u) + D[j + 1, 0] * u) + vy * (D[j, 1] * (1 - u) + D[j + 1, 1] * u) + vz * (D[j, 2] * (1 - u) + D[j + 1, 2] * u)
                    r[i, 4] = vx * (L[j, 0] * (1 - u) + L[j + 1, 0] * u) + vy * (L[j, 1] * (1 - u) + L[j + 1, 1] * u) + vz * (L[j, 2] * (1 - u) + L[j + 1, 2] * u)
    return r


class Reperes:
    """Où sont les doigts, leurs jointures et le dos de la main."""
    def __init__(s):
        l = peau.lignes(); X, R, A, D, L = [], [], [], [], []; s.deb = [0]; s.fin, s.bout, s.J, s.poings, s.phalanges = [], [], [], [], []
        for n in CHAINES:
            x, r, a, j = l[n]; t = Q.unite(np.gradient(x, axis=0)); axe = Q.POSE_PEAU[n + '1'][:3, :3] @ np.array(Q.ARTICULATIONS[n + '2'][1]) * (-1 if n == 'Pouce' else 1); d = Q.unite(np.cross(t, axe)); X.append(x); R.append(r); A.append(a); D.append(d); L.append(np.cross(d, t)); s.deb.append(s.deb[-1] + len(x)); s.fin.append(a[-1]); s.bout.append(r[-1]); s.J.append([*j, 9.][:3] if n != 'Pouce' else [j[0], j[1], 9.])
            dos = lambda q: np.array([np.interp(q, a, x[:, i] + d[:, i] * r) for i in range(3)])
            if n != 'Pouce': s.poings.append(dos(j[0]))
            s.phalanges += [(dos(q), f) for q, f in (((j[1], 1.), (j[2], .75)) if n != 'Pouce' else ((j[1], 1.),))]
        s.X, s.R, s.A, s.D, s.L = (np.concatenate(v).astype(np.float64) for v in (X, R, A, D, L)); s.deb = np.array(s.deb); s.fin, s.bout, s.J, s.poings = np.array(s.fin), np.array(s.bout), np.array(s.J), np.array(s.poings)
        s.y = np.arange(-2.2, .1, .01); s.palme = [peau.souple(s.y, PALME[:, 0], PALME[:, k]) for k in (1, 2, 3)]

    def doigts(s, P): return _doigts(np.ascontiguousarray(P, np.float64), s.X, s.R, s.A, s.D, s.L, s.deb)

    def corps(s, P):
        """Place autour de la paume et de l'avant-bras : hauteur, cosinus (1 = dos, -1 = creux), écart au milieu du dos et du creux (stud)."""
        y = P[:, 1]; dos, creux, demi = (np.interp(y, s.y, q) for q in s.palme); a = (P[:, 0] - (dos + creux) / 2) / ((dos - creux) / 2); b = (P[:, 2] - peau.MILIEU * np.clip((y + .6) / .5, 0, 1)) / demi; r = np.hypot(a, b) + 1e-6; return y, a / r, demi * np.arctan2(b, a), demi * np.arctan2(b, -a)

    def cote(s, P):
        """1 sur le dos de la main et des doigts, -1 dans la paume et sous les doigts ; puis part du doigt (0 = paume) et mesures de doigts()."""
        f = s.doigts(P); c = f[:, 0].astype(int); q = pas(f[:, 2] - s.J[c, 0], -.07, .09) * pas(.16 - f[:, 1], 0, .08); return (1 - q) * s.corps(P)[1] + q * np.clip(f[:, 3] / s.bout[c], -1, 1), q, f


_R = []


def reperes():
    if not _R: _R.append(Reperes())
    return _R[0]


def sangle(P):
    """Distance au bord de la bande du poignet, positive dedans."""
    return np.minimum(P[:, 1] - SANGLE[0], SANGLE[1] - P[:, 1])


def patte(P):
    """Distance au bord de la patte qui se rabat sur la bande, positive dedans ; l'angle 0 est au milieu du dos, positif vers le pouce."""
    a = np.arctan2(P[:, 2], P[:, 0] - Q.POIGNET[0]) * .24; return np.minimum(np.minimum(sangle(P) - .012, a + .32), .15 - a)


def epaisseur(P):
    M = reperes(); e = CREUX + (DOS - CREUX) * pas(M.cote(P)[0], -.80, .10); poing = np.exp(-(((P[:, None] - M.poings[None]) / np.array([.12, .10, .085])) ** 2).sum(2)).max(1)
    return e + .010 * poing + .014 * pas(-P[:, 1], .52, .90) + .013 * pas(sangle(P), -.030, .042)


class Gant(peau.Forme):
    """Distance signée à la main gantée, coupée net au poignet (sauf si coupe est faux)."""
    coupe = True

    def __call__(s, P):
        a, b = s.champ(P)[0], FIN_BRAS - P[:, 1]; pres = np.abs(a) < .12; e = np.full(len(P), DOS); e[pres] = epaisseur(P[pres]); a = a - e
        if not s.coupe: return a
        h = np.clip(.5 + .5 * (a - b) / .008, 0, 1); return b + (a - b) * h + .008 * h * (1 - h)


# ---------------------------------------------------------------- pièces
def suivre(P, X, W):
    """Poids des os d'un point : ceux de la peau juste dessous."""
    d, k = cKDTree(X).query(P, 6); w = 1 / np.maximum(d, 1e-4) ** 2; w /= w.sum(1, keepdims=True); return peau.resserrer((W[k] * w[..., None]).sum(1))


def nappe(i, X, W):
    """Une nappe du gant, sur la nappe de peau X (poids W) : même partage des doigts, sans ce qui reste toujours caché."""
    f, autre, nue = Gant(None, peau.NAPPES[i]), Gant(None, peau.NAPPES[1 - i]), peau.Forme(None, peau.NAPPES[i]); P, F, N = peau.mailler(f, (-.60, FIN_BRAS - .08, -.71), (.60, .78, .67), MAILLE); V = suivre(P, X, W); e = autre(P)
    f.coupe = False; bas = P[:, 1] < FIN_BRAS + .06; N[bas] = unite(f.pente(P[bas]))  # au poignet, la lumière ignore la coupe : l'ourlet la cache
    siens = V[:, [k for k, n in enumerate(Q.OS) if n.rstrip('123') in peau.NAPPES[i][:2]]].sum(1); g = ~(nue(P) < .004)[F].all(1)  # la coupe du bras, dans la chair
    if i: g &= ((e > 5e-4) | (e < -5e-4) & (e > -.12) & (siens > .03))[F].any(1)
    else: g &= ~((e < -.05) & (V[:, 0] > .97))[F].all(1)
    F = F[g]; v = np.unique(F); num = np.full(len(P), -1); num[v] = np.arange(len(v)); return P[v], num[F], N[v], None, V[v], GANT


def ourlet(X, W, r=.021, n=34, m=8):
    """Le bord rond du gant, autour de l'avant-bras."""
    a, b = 2 * pi * np.arange(n) / n, 2 * pi * np.arange(m) / m; U = np.stack([np.cos(a), 0 * a, np.sin(a)], 1); c = np.array([Q.POIGNET[0], FIN_BRAS + .008, 0]); f = Gant(None, ()); lo, hi = np.zeros(n), np.full(n, .5); haut = np.array([0, .03, 0])
    for _ in range(26): k = (lo + hi) / 2; d = f(c + haut + U * k[:, None]) < 0; lo, hi = np.where(d, k, lo), np.where(d, hi, k)
    C = c + U * (lo - r * .55)[:, None]; T = np.array([0, 1., 0]); P = C[:, None] + r * (np.cos(b)[None, :, None] * U[:, None] + 1.25 * np.sin(b)[None, :, None] * T); N = unite(np.cos(b)[None, :, None] * U[:, None] + np.sin(b)[None, :, None] / 1.25 * T)
    i, j = [q.ravel() for q in np.meshgrid(np.arange(n), np.arange(m), indexing='ij')]; F = np.stack([i * m + j, i * m + (j + 1) % m, (i + 1) % n * m + (j + 1) % m, (i + 1) % n * m + j], 1); large, tour = 2 * pi * lo.mean() / n, 2 * pi * r * 1.12 / m
    G = np.stack([np.stack([(i + p) * large, (j + q) * tour], 1) for p, q in ((0, 0), (0, 1), (1, 1), (1, 0))], 1); P, N = P.reshape(-1, 3), N.reshape(-1, 3); K = np.cross(P[F[:, 2]] - P[F[:, 0]], P[F[:, 3]] - P[F[:, 1]]); q = (K * N[F].mean(1)).sum(1) < 0; F[q], G[q] = F[q][:, ::-1], G[q][:, ::-1]; return P, F, N, G, suivre(P, X, W), OURLET


def enfiler(nappes, pleines):
    """nappes = pièces de peau de peau.py, pleines = (points, poids) des nappes entières. Rend la peau encore visible, puis le gant et son ourlet."""
    r = []
    for P, F, N, U, W, s in nappes:
        F = F[(P[:, 1] < FIN_BRAS + RENTRE)[F].any(1)]; v = np.unique(F); num = np.full(len(P), -1); num[v] = np.arange(len(v))
        if len(F): r.append((P[v], num[F], N[v], U, W[v], s))
    return r, [nappe(i, *pleines[i]) for i in (0, 1)] + [ourlet(*(np.concatenate(q) for q in zip(*pleines)))]
