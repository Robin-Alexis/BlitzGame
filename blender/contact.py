"""Contact entre les mains et les armes : énergie, dérivées et minimisation (numpy, numba, scipy ; aucun rendu).

Une main est un petit nuage de boules rangées par os (squelette.OS), une arme est faite de grilles de distances (volumes.py). Une correction x compte 11 nombres : déplacement (3), rotation (3), doigts (3), avant-bras (2), comme gestes.Clip.correction.
Chaque résidu vaut environ 1 quand le défaut devient gênant ; la solution est la somme de carrés la plus petite."""
import numpy as np
from math import sin, cos, sqrt, atan2, exp, acos, pi, radians
from numba import njit
from scipy.linalg import solveh_banded
import gestes, volumes as V, squelette as Q

MIROIR = np.diag([-1., 1, 1, 1])

OS = Q.OS; NOS, BRAS = len(OS), len(OS) - 1; _a = [Q.ARTICULATIONS[k] for k in OS[:-1]]
PIV = np.array([a[0] for a in _a] + [Q.POIGNET], float); AXE = np.array([a[1] for a in _a], float); OUV = np.radians([a[2] for a in _a]); PAR = np.array([-1 if a[3] is None else OS.index(a[3]) for a in _a]); DOIGT = np.array([-1 if a[4] is None else Q.COMMANDES[a[4]] for a in _a])
PLI, PLI_MAX, PLI_FIN = gestes.PLI, gestes.PLI_MAX, gestes.PLI_FIN
N = 11
MOU, GENE = .03, .05          # un gant s'écrase de MOU sans que cela se voie ; GENE au-delà, c'est gênant
PLI_NATUREL, PLI_PAS = radians(35), radians(18)
TORSION, TORSION_PAS = radians(85), radians(22)


# ---------------------------------------------------------------- la main
def couvrir(vol, mini=.045, part=.96):
    """Boules (centre, rayon) qui remplissent une pièce, de la plus grosse à la plus petite."""
    P, h, _ = vol.points(vol.pas); libre = np.ones(len(P), bool); C, r = [], []
    while libre.mean() > 1 - part:
        i = int(np.argmax(np.where(libre, h, -1))); a = h[i]
        if a < mini: break
        C.append(P[i]); r.append(a); libre &= ((P - P[i]) ** 2).sum(1) > (a * .97) ** 2
    return np.array(C), np.array(r)


class Boules:
    """Les deux mains en boules, et les coussinets qui doivent toucher ce qu'elles tiennent."""
    def __init__(s, mains, pas=.055):
        c, a = couvrir(mains.vol['Paume']); C, r, g = [c], [a], [0] * len(a); m = mains.doigts
        for X, R, k, A, J in m.values():
            t = np.append(np.arange(J[0], A[-1], pas), A[-1]); C.append(np.stack([np.interp(t, A, X[:, i]) for i in range(3)], 1)); r.append(np.interp(t, A, R)); n = np.maximum(np.searchsorted(J, t, 'right'), 1); g += [int(k[-1]) - len(J) + int(i) for i in n]
        X, R = mains.bras; C.append(X[::2]); r.append(R[::2]); g += [BRAS] * len(R[::2])
        s.C, s.r, s.g = np.concatenate(C), np.concatenate(r), np.array(g); s.bras = s.g == BRAS; s.mou = np.where(s.bras, .02, MOU); doigts = ('Majeur', 'Annulaire', 'Petit')

        def coussinet(n, i, u):
            """Point de la peau du côté de l'objet tenu, à la part u de la phalange i."""
            X, R, k, A, J = m[n]; S = [0, *J, A[-1]]; t = S[i] + (S[i + 1] - S[i]) * u; lire = lambda q: np.array([np.interp(q, A, X[:, j]) for j in range(3)]); p = lire(t); d = gestes.norme(lire(t + .02) - lire(t - .02)); e = -p * (1, 1, 0); return OS.index(f'{n}{i}'), p + gestes.norme(e - d * (e @ d)) * np.interp(t, A, R)
        s.coussinets = {'paume': [(0, s._vers(mains.vol['Paume'], np.array((0, y, z), float), np.array((1., 0, 0)))) for y, z in ((-.1, -.16), (-.12, .0), (-.1, .15), (-.24, -.05))],
                        'index': [coussinet('Index', 2, .7)], 'doigts': [coussinet(n, 2, .7) for n in doigts], 'bouts': [coussinet(n, 3, .7) for n in ('Index', *doigts)], 'pouce': [coussinet('Pouce', 2, .6)]}

    @staticmethod
    def _vers(vol, p, v):
        """Premier point de la surface en partant de p dans la direction v."""
        v = v / np.linalg.norm(v)
        for t in np.arange(0, .6, .005):
            if V.lire(vol, (p + v * t)[None], np.eye(4))[0] < 0: return p + v * t
        raise ValueError('coussinet hors de la main')

    def cote(s, cote): return s.C * (1 if cote == 'D' else -1, 1, 1)


def grilles(volumes, noms):
    """Met bout à bout les grilles de distances de plusieurs pièces."""
    d = np.concatenate([volumes[k].d.ravel() for k in noms]); n = np.array([volumes[k].d.shape for k in noms]); return d, np.concatenate([[0], np.cumsum(n.prod(1))[:-1]]), n, np.array([volumes[k].o for k in noms]), volumes[noms[0]].pas


# ---------------------------------------------------------------- noyau
@njit(cache=True)
def plier(x, y, z, ex, ez):
    n = sqrt(x * x + y * y + z * z) + 1e-12; x, y, z = x / n, y / n, z / n; n = sqrt(x * x + z * z); a = atan2(n, -y); pli = a
    if a > PLI: a = PLI + (PLI_MAX - PLI) * (1 - exp(-(a - PLI) / (PLI_MAX - PLI)))
    k = sin(a) / max(n, 1e-6); x, z = x * k + ex, z * k + ez; n = sqrt(x * x + z * z)
    if n > PLI_FIN: x, z = x * PLI_FIN / n, z * PLI_FIN / n
    return x, z, pli


@njit(cache=True)
def chaine(x, R0, t0, u0, coude, cote, T):
    """Matrices 3x4 des morceaux (repère de l'arme) ; rend la pliure voulue du poignet."""
    a = sqrt(x[3] ** 2 + x[4] ** 2 + x[5] ** 2); E = np.eye(3)
    if a > 1e-9:
        kx, ky, kz = x[3] / a, x[4] / a, x[5] / a; c, s = cos(a), sin(a); q = 1 - c
        E[0, 0], E[0, 1], E[0, 2] = c + kx * kx * q, kx * ky * q - kz * s, kx * kz * q + ky * s
        E[1, 0], E[1, 1], E[1, 2] = ky * kx * q + kz * s, c + ky * ky * q, ky * kz * q - kx * s
        E[2, 0], E[2, 1], E[2, 2] = kz * kx * q - ky * s, kz * ky * q + kx * s, c + kz * kz * q
    for i in range(3):
        T[0, i, 3] = t0[i] + R0[i, 0] * x[0] + R0[i, 1] * x[1] + R0[i, 2] * x[2]
        for j in range(3): T[0, i, j] = R0[i, 0] * E[0, j] + R0[i, 1] * E[1, j] + R0[i, 2] * E[2, j]
    for k in range(1, BRAS):
        u = min(max(u0[DOIGT[k]] + x[6 + DOIGT[k]], -.2), 1.15); b = OUV[k] * (1 - u) * cote; c, s = cos(b), sin(b); q = 1 - c; kx, ky, kz = AXE[k, 0] * cote, AXE[k, 1], AXE[k, 2]; px, py, pz = PIV[k, 0] * cote, PIV[k, 1], PIV[k, 2]; p = PAR[k]
        E[0, 0], E[0, 1], E[0, 2] = c + kx * kx * q, kx * ky * q - kz * s, kx * kz * q + ky * s
        E[1, 0], E[1, 1], E[1, 2] = ky * kx * q + kz * s, c + ky * ky * q, ky * kz * q - kx * s
        E[2, 0], E[2, 1], E[2, 2] = kz * kx * q - ky * s, kz * ky * q + kx * s, c + kz * kz * q
        ax, ay, az = px - E[0, 0] * px - E[0, 1] * py - E[0, 2] * pz, py - E[1, 0] * px - E[1, 1] * py - E[1, 2] * pz, pz - E[2, 0] * px - E[2, 1] * py - E[2, 2] * pz
        for i in range(3):
            for j in range(3): T[k, i, j] = T[p, i, 0] * E[0, j] + T[p, i, 1] * E[1, j] + T[p, i, 2] * E[2, j]
            T[k, i, 3] = T[p, i, 0] * ax + T[p, i, 1] * ay + T[p, i, 2] * az + T[p, i, 3]
    px, py, pz = PIV[BRAS, 0] * cote, PIV[BRAS, 1], PIV[BRAS, 2]; e0, e1, e2 = coude[0] - T[0, 0, 3], coude[1] - T[0, 1, 3], coude[2] - T[0, 2, 3]
    dx, dz, pli = plier(T[0, 0, 0] * e0 + T[0, 1, 0] * e1 + T[0, 2, 0] * e2 - px, T[0, 0, 1] * e0 + T[0, 1, 1] * e1 + T[0, 2, 1] * e2 - py, T[0, 0, 2] * e0 + T[0, 1, 2] * e1 + T[0, 2, 2] * e2 - pz, x[9], x[10])
    dy = -sqrt(max(1 - dx * dx - dz * dz, 0.)); k = 1 / max(1 - dy, 1e-6)
    B = np.array([[1 - dx * dx * k, -dx, -dx * dz * k], [dx, -dy, dz], [-dx * dz * k, -dz, 1 - dz * dz * k]])
    ax, ay, az = px - B[0, 0] * px - B[0, 1] * py - B[0, 2] * pz, py - B[1, 0] * px - B[1, 1] * py - B[1, 2] * pz, pz - B[2, 0] * px - B[2, 1] * py - B[2, 2] * pz
    for i in range(3):
        for j in range(3): T[BRAS, i, j] = T[0, i, 0] * B[0, j] + T[0, i, 1] * B[1, j] + T[0, i, 2] * B[2, j]
        T[BRAS, i, 3] = T[0, i, 0] * ax + T[0, i, 1] * ay + T[0, i, 2] * az + T[0, i, 3]
    return pli


@njit(cache=True)
def sonder(d, deb, n, o, pas, A, x, y, z, out):
    """Distance signée d'un point (repère de l'arme) à une pièce, et sa pente dans le repère de l'arme."""
    a = (A[0, 0] * x + A[0, 1] * y + A[0, 2] * z + A[0, 3] - o[0]) / pas; b = (A[1, 0] * x + A[1, 1] * y + A[1, 2] * z + A[1, 3] - o[1]) / pas; c = (A[2, 0] * x + A[2, 1] * y + A[2, 2] * z + A[2, 3] - o[2]) / pas
    if not (0 <= a < n[0] - 1 and 0 <= b < n[1] - 1 and 0 <= c < n[2] - 1): return 9.
    i, j, k = int(a), int(b), int(c); u, v, w = a - i, b - j, c - k; q = deb + (i * n[1] + j) * n[2] + k; J, I = n[2], n[1] * n[2]
    d000, d001, d010, d011, d100, d101, d110, d111 = d[q], d[q + 1], d[q + J], d[q + J + 1], d[q + I], d[q + I + 1], d[q + I + J], d[q + I + J + 1]
    e00, e01, e10, e11 = d000 * (1 - w) + d001 * w, d010 * (1 - w) + d011 * w, d100 * (1 - w) + d101 * w, d110 * (1 - w) + d111 * w; f0, f1 = e00 * (1 - v) + e01 * v, e10 * (1 - v) + e11 * v
    g0 = (f1 - f0) / pas; g1 = ((e01 - e00) * (1 - u) + (e11 - e10) * u) / pas; g2 = (((d001 - d000) * (1 - v) + (d011 - d010) * v) * (1 - u) + ((d101 - d100) * (1 - v) + (d111 - d110) * v) * u) / pas
    for m in range(3): out[m] = A[0, m] * g0 + A[1, m] * g1 + A[2, m] * g2
    return f0 * (1 - u) + f1 * u


@njit(cache=True)
def torsion(B, cote):
    """Rotation de l'avant-bras (repère de la caméra) autour de lui-même depuis le pouce en l'air (radians ; positif quand la paume se tourne vers le ciel)."""
    f0, f1, f2 = B[0, 1], B[1, 1], B[2, 1]; n = sqrt(f1 * f1 + f2 * f2)
    if n < .2: return 0.
    a = (-B[1, 2] * f2 + B[2, 2] * f1) / n; q = (0., -f2 / n, f1 / n); c0, c1, c2 = f1 * q[2] - f2 * q[1], f2 * q[0] - f0 * q[2], f0 * q[1] - f1 * q[0]
    return atan2(B[0, 2] * c0 + B[1, 2] * c1 + B[2, 2] * c2, a) * cote


@njit(cache=True)
def porter(M, a):
    """Point a d'un morceau, déplacé par M (3x4)."""
    return M[0, 0] * a[0] + M[0, 1] * a[1] + M[0, 2] * a[2] + M[0, 3], M[1, 0] * a[0] + M[1, 1] * a[1] + M[1, 2] * a[2] + M[1, 3], M[2, 0] * a[0] + M[2, 1] * a[1] + M[2, 2] * a[2] + M[2, 3]


@njit(cache=True)
def pencher(T, k, a, v, ech, eps, J):
    """Pente, pour chaque nombre de la correction, d'un point a du morceau k projeté sur v ; T[N] = place, T[j] = place décalée de eps."""
    x, y, z = porter(T[N, k], a)
    for j in range(N): p, q, r = porter(T[j, k], a); J[j] = ((p - x) * v[0] + (q - y) * v[1] + (r - z) * v[2]) / eps * ech


@njit(cache=True)
def ajouter(J, res, G, H):
    for a in range(N):
        if J[a] == 0: continue
        G[a] += J[a] * res
        for b in range(N): H[a, b] += J[a] * J[b]


@njit(cache=True)
def trame(x, R0, t0, u0, coude, W, cote, C, r, g, mou, poids, A, vis, D, deb, n, o, pas, K, kg, kp, cible, nature, G, H):
    """Énergie d'une image ; ajoute sa pente à G et sa courbure à H. W = rotation arme -> caméra (pour la torsion)."""
    T = np.empty((N + 1, NOS, 3, 4)); pli = np.empty(N + 1); eps = 1e-4; y = x.copy(); pli[N] = chaine(x, R0, t0, u0, coude, cote, T[N]); E = 0.; out = np.empty(3); J = np.empty(N); w = np.empty(3)
    for j in range(N): y[j] += eps; pli[j] = chaine(y, R0, t0, u0, coude, cote, T[j]); y[j] = x[j]
    for s in range(len(r)):  # boules enfoncées dans l'arme ou dans l'autre main
        if poids[s] <= 0: continue
        px, py, pz = porter(T[N, g[s]], C[s]); q = sqrt(poids[s]) / GENE
        for p in range(len(deb)):
            if not vis[p]: continue
            d = sonder(D, deb[p], n[p], o[p], pas, A[p], px, py, pz, out); f = r[s] - d - mou[s]
            if f > 0: res = f * q; E += .5 * res * res; pencher(T, g[s], C[s], out, -q, eps, J); ajouter(J, res, G, H)
    for s in range(len(kg)):  # coussinets qui cherchent le contact
        px, py, pz = porter(T[N, kg[s]], K[s]); m = 9.
        for p in range(len(deb)):
            if not (vis[p] and cible[p]): continue
            d = sonder(D, deb[p], n[p], o[p], pas, A[p], px, py, pz, out)
            if d < m: m = d; w[:] = out
        if m > .3: E += .5 * (kp[s] * .3 / .1) ** 2; continue
        if m > 0: res = kp[s] * m / .1; E += .5 * res * res; pencher(T, kg[s], K[s], w, kp[s] / .1, eps, J); ajouter(J, res, G, H)
    if nature > 0:  # poignet peu plié, avant-bras peu tordu
        if pli[N] > PLI_NATUREL:
            res = nature * (pli[N] - PLI_NATUREL) / PLI_PAS; E += .5 * res * res
            for j in range(N): J[j] = nature * (pli[j] - pli[N]) / eps / PLI_PAS
            ajouter(J, res, G, H)
        R = np.empty((3, 3)); f0, e = 0., 0.
        for j in range(N, -1, -1):
            for i in range(3):
                for k in range(3): R[i, k] = W[i, 0] * T[j, BRAS, 0, k] + W[i, 1] * T[j, BRAS, 1, k] + W[i, 2] * T[j, BRAS, 2, k]
            f = torsion(R, cote)
            if j == N:
                f0 = f; e = abs(f0) - TORSION
                if e <= 0: break
            else: d = f - f0; d = d - 2 * pi * round(d / (2 * pi)); J[j] = nature * (1 if f0 > 0 else -1) * d / eps / TORSION_PAS
        if e > 0: res = nature * e / TORSION_PAS; E += .5 * res * res; ajouter(J, res, G, H)
    return E


@njit(cache=True)
def boules_main(x, R0, t0, u0, coude, cote, C, g):
    """Centres des boules d'une main dans le repère de l'arme."""
    T = np.empty((NOS, 3, 4)); chaine(x, R0, t0, u0, coude, cote, T); P = np.empty((len(g), 3))
    for s in range(len(g)):
        for i in range(3): P[s, i] = T[g[s], i, 0] * C[s, 0] + T[g[s], i, 1] * C[s, 1] + T[g[s], i, 2] * C[s, 2] + T[g[s], i, 3]
    return P


@njit(cache=True)
def film(X, R0, t0, U0, coude, W, cote, C, r, g, mou, poids, A, vis, D, deb, n, o, pas, K, kg, KP, cible, nature, G, H):
    """Somme des images d'un geste : une énergie, une pente et une courbure par image."""
    E = 0.; F = len(X)
    for f in range(F): G[f] = 0; H[f] = 0; E += trame(X[f], R0[f], t0[f], U0[f], coude[f], W[f], cote, C, r, g, mou, poids[f], A[f], vis[f], D, deb, n, o, pas, K, kg, KP[f], cible[f], nature, G[f], H[f])
    return E


# ---------------------------------------------------------------- recherche d'une prise
@njit(cache=True)
def intention(x, R0, t0, u0, cote, c, axe, poids_axe, dos, poids_dos, vers, poids_vers, voulu, poids_doigts, centre, r):
    """Écarts à la prise demandée : place sur l'objet, axe de la main, côté de son dos, direction des doigts, fermeture."""
    T = np.empty((NOS, 3, 4)); chaine(x, R0, t0, u0, np.array([0., -5., 0.]), cote, T); p = np.empty(3); k = 0
    for i in range(3): p[i] = T[0, i, 0] * centre[0] * cote + T[0, i, 1] * centre[1] + T[0, i, 2] * centre[2] + T[0, i, 3] - c[i]
    long = p[0] * axe[0] + p[1] * axe[1] + p[2] * axe[2]; r[k] = long / .45; k += 1
    for i in range(3): r[k] = (p[i] - long * axe[i]) / .35; k += 1
    z0, z1, z2 = T[0, 0, 2], T[0, 1, 2], T[0, 2, 2]; q = poids_axe / .6; r[k] = (z1 * axe[2] - z2 * axe[1]) * q; r[k + 1] = (z2 * axe[0] - z0 * axe[2]) * q; r[k + 2] = (z0 * axe[1] - z1 * axe[0]) * q; k += 3
    r[k] = poids_dos * (1 - cote * (T[0, 0, 0] * dos[0] + T[0, 1, 0] * dos[1] + T[0, 2, 0] * dos[2])); k += 1
    r[k] = poids_vers * (1 - T[0, 0, 1] * vers[0] - T[0, 1, 1] * vers[1] - T[0, 2, 1] * vers[2]); k += 1
    for i in range(3): r[k] = (u0[i] + x[6 + i] - voulu[i]) * poids_doigts[i]; k += 1
    r[k] = x[9] * 2; r[k + 1] = x[10] * 2; return k + 2


@njit(cache=True)
def chercher(M0, U0, P, coude, W, cote, C, r, g, mou, poids, A, vis, D, deb, n, o, pas, K, kg, KP, cible, wf, nature, c, axe, poids_axe, dos, poids_dos, vers, poids_vers, voulu, poids_doigts, centre, tours):
    """Affine chaque départ M0[k] (repère de l'objet tenu ; P[f] le mène dans le repère de l'arme). Rend énergies et corrections."""
    nc, F = len(M0), len(P); X = np.zeros((nc, N)); Es = np.empty(nc); a, b = np.empty(16), np.empty(16); I = np.eye(3); O = np.zeros(3)

    def total(x, k, G, H):
        G[:] = 0; H[:] = 0; E = 0.; g1, h1 = np.empty(N), np.empty((N, N)); Rk, tk = M0[k, :3, :3].copy(), M0[k, :3, 3].copy()
        for f in range(F):
            g1[:] = 0; h1[:] = 0; R = P[f, :3, :3].copy(); e = trame(x, R @ Rk, R @ tk + P[f, :3, 3], U0[k], coude[f], W[f], cote, C, r, g, mou, poids[f], A[f], vis[f], D, deb, n, o, pas, K, kg, KP[f], cible[f], nature, g1, h1); E += wf[f] * e; G += wf[f] * g1; H += wf[f] * h1
        m = intention(x, Rk, tk, U0[k], cote, c, axe, poids_axe, dos, poids_dos, vers, poids_vers, voulu, poids_doigts, centre, a); J = np.empty((m, N)); y = x.copy()
        for j in range(N): y[j] += 1e-4; intention(y, Rk, tk, U0[k], cote, c, axe, poids_axe, dos, poids_dos, vers, poids_vers, voulu, poids_doigts, centre, b); J[:, j] = (b[:m] - a[:m]) / 1e-4; y[j] = x[j]
        v = a[:m].copy(); E += .5 * (v * v).sum(); G += J.T @ v; H += J.T @ J; return E
    G, H, G2, H2 = np.empty(N), np.empty((N, N)), np.empty(N), np.empty((N, N)); borne = np.array([.12] * 3 + [.35] * 3 + [.3] * 3 + [.2] * 2)
    for k in range(nc):
        x = np.zeros(N); E = total(x, k, G, H); l = .1
        for _ in range(tours):
            B = H.copy()
            for i in range(N): B[i, i] += l * (H[i, i] + .5)
            d = np.linalg.solve(B, -G); m = np.abs(d / borne).max(); d = d / max(m, 1.); y = x + d; e = total(y, k, G2, H2)
            if e < E: gain = E - e; x, E = y, e; G[:], H[:] = G2, H2; l = max(l * .4, 1e-4)
            else: gain = 1.; l *= 4
            if l > 1e4 or gain < 1e-4 * (1 + E): break
        X[k], Es[k] = x, E
    return Es, X


# ---------------------------------------------------------------- une main dans une scène
class Probleme:
    """Une main d'un geste à quelques instants : tout ce qu'il faut pour calculer l'énergie d'une correction."""
    def __init__(s, scene, boules, c, cote, T, M0=None, U0=None, autre=True, coussinets=(), cibles=None):
        s.c, s.cote, s.T, s.b, F = c, cote, np.asarray(T, float), boules, len(T); s.signe = 1 if cote == 'D' else -1; I = np.eye(4); q = 'G' if cote == 'D' else 'D'
        s.noms = list(scene.vol); s.mains = ['Main' + q + k for k in OS] if autre and (q == 'D' or c.H['G'] or c.f.get('gauche')) else []; s.G = scene.grilles(q if s.mains else None)
        M = [c.place_ecrite(cote, t) for t in T] if M0 is None else M0; s.R0 = np.array([m[:3, :3] for m in M]); s.t0 = np.array([m[:3, 3] for m in M]); s.U0 = np.array([c.doigts(cote, t) for t in T]) if U0 is None else np.array(U0, float)
        Wm = [c.monde(t) for t in T]; s.W = np.array([w[:3, :3] for w in Wm]); s.coude = np.array([(gestes.inv(w) @ np.append(c.coude(cote, t), 1))[:3] for t, w in zip(T, Wm)]); s.ecran = np.array([c.ecran(t) for t in T])
        s.vis = np.array([[c.visible(k, t) for k in s.noms] for t in T]); s.A = np.array([[gestes.inv(c.place(k, t))[:3] if v else I[:3] for k, v in zip(s.noms, l)] for t, l in zip(T, s.vis)])
        if s.mains:  # l'autre main compte comme autant de pièces de plus
            L = [c.main_entiere(q, t) for t in T]; m = MIROIR if q == 'G' else I; s.A = np.concatenate([s.A, np.array([[(m @ gestes.inv(l[k]))[:3] for k in OS] for l in L])], 1); s.vis = np.concatenate([s.vis, np.ones((F, NOS), bool)], 1); s.noms = s.noms + s.mains
        s.C = boules.cote(cote); s.poids = np.ones((F, len(boules.r))); s.K = np.array([p * (s.signe, 1, 1) for k in coussinets for _, p in boules.coussinets[k]]).reshape(-1, 3); s.kg = np.array([g for k in coussinets for g, _ in boules.coussinets[k]], int); s.KP = np.ones((F, len(s.kg)))
        s.cible = np.array([[k in cibles or ('Main' in cibles and k in s.mains) if cibles else k not in s.mains for k in s.noms] for _ in T])

    def regarder(s, X=None, dehors=.04):
        """Ne compte vraiment que ce que le joueur voit (avec une marge)."""
        X = np.zeros((len(s.T), N)) if X is None else X; h = np.tan(radians(35)) * 1.12
        for f in range(len(s.T)):
            P = boules_main(X[f], s.R0[f], s.t0[f], s.U0[f], s.coude[f], s.signe, s.C, s.b.g); Q = P @ s.ecran[f][:3, :3].T + s.ecran[f][:3, 3]; y = Q[:, 1] + s.b.r
            s.poids[f] = np.where((y > .1) & (np.abs(Q[:, 0]) - s.b.r < y * h * 16 / 9) & (np.abs(Q[:, 2]) - s.b.r < y * h), 1., dehors)

    def calculer(s, X, nature=0.):
        F = len(X); G, H = np.empty((F, N)), np.empty((F, N, N)); E = film(X, s.R0, s.t0, s.U0, s.coude, s.W, s.signe, s.C, s.b.r, s.b.g, s.b.mou, s.poids, s.A, s.vis, *s.G, s.K, s.kg, s.KP, s.cible, nature, G, H); return E, G, H


def verifier():
    """Le noyau et le moteur de gestes doivent placer la main au même endroit."""
    a = np.random.default_rng(3); pire = 0
    for i in range(40):
        cote = 1 if i % 2 else -1; m = gestes.triedre(a.normal(size=3), a.normal(size=3), a.normal(size=3)); u = a.uniform(-.1, 1.1, 3); x = a.normal(size=N) * .3; e = a.normal(size=3) * 4; T = np.empty((NOS, 3, 4)); chaine(x, m[:3, :3].copy(), m[:3, 3].copy(), u, e, cote, T)
        k = np.eye(4); k[:3, :3], k[:3, 3] = gestes.tourner(x[3:6]), x[:3]; M = m @ k; p = np.array((Q.POIGNET[0] * cote, *Q.POIGNET[1:])); q = gestes.plier(M[:3, :3].T @ (e - M[:3, 3]) - p, x[9:11])
        for n, b in gestes.articuler(np.clip(u + x[6:9], -.2, 1.15), cote, gestes.bras_de(q)).items(): pire = max(pire, np.abs((M @ b)[:3] - T[OS.index(n)]).max())
    assert pire < 1e-9, pire
