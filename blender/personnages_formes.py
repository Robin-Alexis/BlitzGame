"""Formes lisses en distance signée (négative dedans, positive dehors) : de quoi modeler un personnage comme de la pâte, puis en tirer un maillage.
Une forme se construit avec les fonctions du premier bloc, se combine avec les opérations du second, et mailler() en fait des triangles.
Repère : celui de Roblox, un stud par unité, Y vers le haut, l'avant du personnage vers -Z, sa droite vers +X (python système, sans Blender)."""
import os
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from math import pi
from numba import njit
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from skimage.measure import marching_cubes
from peau import _cone, souple
from squelette import tourner, unite

FILS, MORCEAU = ThreadPoolExecutor(os.cpu_count() or 8), 10000   # une forme est calculée par morceaux, sur tous les coeurs
LOIN = .35   # au-delà, une distance approchée suffit : plus que toutes les épaisseurs posées et tous les raccords
TETRA = np.array([[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]]) / 3 ** .5


# ---------------------------------------------------------------- noyaux rapides
@njit(cache=True, nogil=True, fastmath=True)
def _hors(x, y, z, lo, hi):
    """Distance d'un point à une boîte."""
    a = max(lo[0] - x, 0., x - hi[0]); b = max(lo[1] - y, 0., y - hi[1]); c = max(lo[2] - z, 0., z - hi[2]); return np.sqrt(a * a + b * b + c * c)


@njit(cache=True, nogil=True, fastmath=True)
def _tube(P, S, lo, hi):
    """Distance à une suite de troncs de cône S = (a, b, ra, rb) contenue dans la boîte lo, hi. Loin d'elle (LOIN), la distance à la boîte suffit."""
    r = np.empty(len(P))
    for i in range(len(P)):
        m = _hors(P[i, 0], P[i, 1], P[i, 2], lo, hi)
        if m < LOIN:
            m = 1e9
            for j in range(len(S)): m = min(m, _cone(P[i, 0], P[i, 1], P[i, 2], S[j]))
        r[i] = m
    return r


@njit(cache=True, nogil=True, fastmath=True)
def _rang(x, z, u, T):
    """Place d'un point dans la coupe de rang u (1 = sur le bord) et ses pentes en x et z. T = centre x, z, demi-largeur, avant, arrière, arrondi."""
    u = min(max(u, 0.), len(T) - 1.0001); i = int(u); f = u - i; g = 1 - f; cx = T[i, 0] * g + T[i + 1, 0] * f; cz = T[i, 1] * g + T[i + 1, 1] * f; a = T[i, 2] * g + T[i + 1, 2] * f
    k = 3 if z < cz else 4; b = T[i, k] * g + T[i + 1, k] * f; n = T[i, 5] * g + T[i + 1, 5] * f; p = abs(x - cx) / a + 1e-9; q = abs(z - cz) / b + 1e-9
    pn = np.exp(n * np.log(p)); qn = np.exp(n * np.log(q)); s = pn + qn; r = np.exp(np.log(s) / n); return r, r / s * pn / p / a, r / s * qn / q / b


@njit(cache=True, nogil=True, fastmath=True)
def _vers_bord(x, y, z, T, t0, pas):
    """Distance estimée au bord du volume (positive dehors) et le pas (dx, dy, dz) qui y mène."""
    u = min(max((y - t0) / pas, 0.), len(T) - 1.0001); v, gx, gz = _rang(x, z, u, T); a, b = max(u - .5, 0.), min(u + .5, len(T) - 1.0001)
    gt = (_rang(x, z, b, T)[0] - _rang(x, z, a, T)[0]) / ((b - a) * pas); h = 3 * np.sqrt(gx * gx + gz * gz); gt = min(max(gt, -h), h)
    gx *= 1. if x >= T[int(u), 0] else -1.; gz *= 1. if z >= T[int(u), 1] else -1.; g = np.sqrt(gx * gx + gz * gz + gt * gt); d = (v - 1) / g; return d, -d * gx / g, -d * gt / g, -d * gz / g


@njit(cache=True, nogil=True, fastmath=True)
def _fuseau(P, T, t0, pas, lo, hi):
    """Distance à un volume donné par ses coupes le long de Y ; T = une coupe tous les « pas » depuis t0. Une première estimation mène près du bord, une
    seconde corrige, sans jamais déplacer le bord : une épaisseur posée sur le volume (vêtement, cheveux) est la même partout."""
    r = np.empty(len(P))
    for i in range(len(P)):
        d = _hors(P[i, 0], P[i, 1], P[i, 2], lo, hi)
        if d < LOIN:
            d, dx, dy, dz = _vers_bord(P[i, 0], P[i, 1], P[i, 2], T, t0, pas); c = min(max((.40 - abs(d)) / .20, 0.), 1.)
            if c > 0: s = 1. if d > 0 else -1.; d += c * s * min(max(_vers_bord(P[i, 0] + dx, P[i, 1] + dy, P[i, 2] + dz, T, t0, pas)[0] * s, -.35 * abs(d)), abs(d))
        r[i] = d
    return r


@njit(cache=True, nogil=True, fastmath=True)
def _ruban(P, S, w, r):
    """Distance à une bande plate : S = (a, b, demi-largeurs, demi-épaisseurs), w = direction de la largeur, r = arrondi des bords."""
    d = np.empty(len(P))
    for i in range(len(P)):
        m = 1e9; pw = P[i, 0] * w[0] + P[i, 1] * w[1] + P[i, 2] * w[2]
        for j in range(len(S)):
            aw = S[j, 0] * w[0] + S[j, 1] * w[1] + S[j, 2] * w[2]; bw = S[j, 3] * w[0] + S[j, 4] * w[1] + S[j, 5] * w[2]; vv = pv = pp = 0.
            for k in range(3): v = S[j, 3 + k] - S[j, k] - (bw - aw) * w[k]; p = P[i, k] - S[j, k] - (pw - aw) * w[k]; vv += v * v; pv += p * v; pp += p * p
            t = min(max(pv / (vv + 1e-12), 0.), 1.); h = np.sqrt(max(pp - 2 * t * pv + t * t * vv, 0.)); x = abs(pw - aw - t * (bw - aw)) - S[j, 6] - t * (S[j, 7] - S[j, 6]) + r; y = h - S[j, 8] - t * (S[j, 9] - S[j, 8]) + r; m = min(m, np.sqrt(max(x, 0.) ** 2 + max(y, 0.) ** 2) + min(max(x, y), 0.) - r)
        d[i] = m
    return d


@njit(cache=True, nogil=True, fastmath=True)
def _oeuf(P, c, r, R):
    """Distance à un ellipsoïde ; les colonnes de R sont ses axes."""
    d = np.empty(len(P)); m = -min(r[0], r[1], r[2])
    for i in range(len(P)):
        a = b = 0.
        for k in range(3): q = ((P[i, 0] - c[0]) * R[0, k] + (P[i, 1] - c[1]) * R[1, k] + (P[i, 2] - c[2]) * R[2, k]) / r[k]; a += q * q; b += (q / r[k]) ** 2
        a = np.sqrt(a) + 1e-9; d[i] = max(a * (a - 1) / (np.sqrt(b) + 1e-9), m)
    return d


@njit(cache=True, nogil=True, fastmath=True)
def _coussin(P, c, b, R, n, m):
    """Distance à une boîte gonflée : n = carrure de face, m = carrure de profil."""
    d = np.empty(len(P)); mini = -min(b[0], b[1], b[2])
    for i in range(len(P)):
        x, y, z = [abs(((P[i, 0] - c[0]) * R[0, k] + (P[i, 1] - c[1]) * R[1, k] + (P[i, 2] - c[2]) * R[2, k]) / b[k]) + 1e-9 for k in range(3)]
        a = (x ** n + y ** n) ** (1 / n) + 1e-9; r = (a ** m + z ** m) ** (1 / m); k = r ** (1 - m); g = k * a ** (m - n); d[i] = max((r - 1) / np.sqrt((g * x ** (n - 1) / b[0]) ** 2 + (g * y ** (n - 1) / b[1]) ** 2 + (k * z ** (m - 1) / b[2]) ** 2), mini)
    return d


# ---------------------------------------------------------------- forme
class Forme:
    """Une distance signée. f(P) pour des points (n, 3) ; les opérations rendent toujours une nouvelle forme."""
    def __init__(s, f): s.f = f
    def __call__(s, P): return s.f(P) if len(P) <= MORCEAU else np.concatenate(list(FILS.map(s.f, np.array_split(P, -(-len(P) // MORCEAU)))))
    def autour(s, P, e): return s((P[None] + e * TETRA[:, None]).reshape(-1, 3)).reshape(4, -1)   # aux quatre coins d'un tétraèdre de rayon e
    def pente(s, P, e=6e-4): return s.autour(P, e).T @ TETRA * (.75 / e)
    def __or__(s, o): return Forme(lambda P: np.minimum(s.f(P), o.f(P)))
    def __and__(s, o): return Forme(lambda P: np.maximum(s.f(P), o.f(P)))
    def __sub__(s, o): return Forme(lambda P: np.maximum(s.f(P), -o.f(P)))
    def __neg__(s): return Forme(lambda P: -s.f(P))
    def grossi(s, e): return Forme((lambda P: s.f(P) - e(P)) if callable(e) else (lambda P: s.f(P) - e))
    def fondu(s, o, k): return Forme(lambda P: fondre(s.f(P), o.f(P), k))                    # réunion au raccord arrondi
    def taille(s, o, k): return Forme(lambda P: -fondre(-s.f(P), -o.f(P), k))                  # partie commune, arête arrondie
    def creuse(s, o, k): return Forme(lambda P: -fondre(-s.f(P), o.f(P), k))                   # on enlève o, arête arrondie
    def pose(s, o=(0, 0, 0), R=None, e=1.):
        """La même forme, agrandie, tournée puis posée en o. Les colonnes de R sont les axes de la forme."""
        o = np.array(o, float); return Forme((lambda P: s.f((P - o) / e) * e) if R is None else (lambda P: s.f((P - o) @ R / e) * e))
    def double(s, e=.0):
        """La forme et son miroir gauche-droite ; e arrondit le raccord au milieu."""
        def f(P): Q = P.copy(); Q[:, 0] = np.sqrt(P[:, 0] ** 2 + e * e) if e else np.abs(P[:, 0]); return s.f(Q)
        return Forme(f)
    def miroir(s): return Forme(lambda P: s.f(P * (-1, 1, 1)))


def fondre(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def reunir(k, *f):
    """Réunion de plusieurs formes, raccords arrondis de k."""
    def g(P):
        r = f[0](P)
        for x in f[1:]: r = fondre(r, x(P), k)
        return r
    return Forme(g)
def union(*f): return Forme(lambda P: np.minimum.reduce([x(P) for x in f]))
def champ(f): return Forme(f)


# ---------------------------------------------------------------- volumes
def boule(c, r): c = np.array(c, float); return Forme(lambda P: np.linalg.norm(P - c, axis=1) - r)


def oeuf(c, r, R=None):
    """Ellipsoïde de rayons r, tourné par R (colonnes = axes)."""
    c, r, R = np.array(c, float), np.array(r, float), np.ascontiguousarray(np.eye(3) if R is None else R, float); return Forme(lambda P: _oeuf(np.ascontiguousarray(P, float), c, r, R))


def boite(c, demi, rond, R=None):
    """Boîte aux arêtes rondes."""
    c, b = np.array(c, float), np.array(demi, float) - rond
    def f(P): q = np.abs(P - c if R is None else (P - c) @ R) - b; return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - rond
    return Forme(f)


def coussin(c, demi, n=4., R=None):
    """Boîte gonflée : plus n est grand, plus elle est carrée ; n peut être donné par axe largeur-hauteur puis épaisseur."""
    c, b, R = np.array(c, float), np.array(demi, float), np.ascontiguousarray(np.eye(3) if R is None else R, float); n, m = map(float, n if isinstance(n, tuple) else (n, n))
    return Forme(lambda P: _coussin(np.ascontiguousarray(P, float), c, b, R, n, m))


def rond(c, axe, r, demi, arrondi=.02, creux=0.):
    """Cylindre d'axe donné, aux bords arrondis (ou anneau si creux > 0 : rayon du trou)."""
    c, a = np.array(c, float), unite(axe)
    def f(P): Q = P - c; h = Q @ a; d = np.sqrt(np.maximum((Q * Q).sum(1) - h * h, 0)); u = d - r if not creux else np.maximum(d - r, creux - d); q = np.stack([u + arrondi, np.abs(h) - demi + arrondi], 1); return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - arrondi
    return Forme(f)


def tore(c, axe, R, r, plat=1.):
    """Anneau : grand rayon R, petit rayon r ; plat étire la section le long de l'axe."""
    c, a = np.array(c, float), unite(axe)
    def f(P): Q = P - c; h = Q @ a; d = np.sqrt(np.maximum((Q * Q).sum(1) - h * h, 0)) - R; return oeuf((0, 0, 0), (r, r * plat, 1e3))(np.stack([d, h, 0 * d], 1))
    return Forme(f)


def courbe(points, n=8):
    """Courbe douce passant par les points (Catmull-Rom centripète), n pas entre deux ; marche aussi pour les rayons rangés en dernière colonne."""
    p = np.array(points, float)
    if len(p) == 2: return p[0] + (p[1] - p[0]) * np.linspace(0, 1, n + 1)[:, None]
    q = np.concatenate([[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]]); r = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1:i + 3]; t1 = np.linalg.norm((b - a)[:3]) ** .5 + 1e-6; t2 = t1 + np.linalg.norm((c - b)[:3]) ** .5 + 1e-6; t3 = t2 + np.linalg.norm((d - c)[:3]) ** .5 + 1e-6; t = np.linspace(t1, t2, n + 1)[:-1, None]
        A, B, C = a + (b - a) * t / t1, b + (c - b) * (t - t1) / (t2 - t1), c + (d - c) * (t - t2) / (t3 - t2); D, E = A + (B - A) * t / t2, B + (C - B) * (t - t1) / (t3 - t1); r.append(D + (E - D) * (t - t1) / (t2 - t1))
    return np.concatenate(r + [p[-1:]])


def tube(points, rayons, n=8):
    """Boudin le long d'une courbe douce ; rayons = un nombre ou un par point."""
    p = np.array(points, float); r = np.broadcast_to(np.asarray(rayons, float), len(p)); q = courbe(np.concatenate([p, r[:, None]], 1), n); S = np.concatenate([q[:-1, :3], q[1:, :3], q[:-1, 3:], q[1:, 3:]], 1); p_, r_ = q[:, :3], q[:, 3:]; lo, hi = (p_ - r_).min(0), (p_ + r_).max(0); return Forme(lambda P: _tube(np.ascontiguousarray(P, float), S, lo, hi))


def ruban(points, large, epais, travers=(1, 0, 0), n=6):
    """Bande de tissu le long d'une courbe douce ; large et epais = demi-largeur et demi-épaisseur (un nombre ou un par point), travers = sens de la largeur."""
    p = np.array(points, float); l, e = (np.broadcast_to(np.asarray(x, float), len(p)) for x in (large, epais)); q = courbe(np.concatenate([p, l[:, None], e[:, None]], 1), n); S = np.concatenate([q[:-1, :3], q[1:, :3], q[:-1, 3:4], q[1:, 3:4], q[:-1, 4:], q[1:, 4:]], 1); w = unite(travers).astype(float); r = float(np.min(e)) * .85
    return Forme(lambda P: _ruban(np.ascontiguousarray(P, float), S, w, r))


def fuseau(coupes, k=.03, bas=True, haut=True, pas=.02):
    """Volume donné par ses coupes le long de Y : (y, centre x, centre z, demi-largeur, avant, arrière, arrondi) ; arrondi 2 = ovale, plus = plus carré.
    Les bouts sont coupés net, arête arrondie de k (bas ou haut faux : le volume continue)."""
    c = np.array(sorted(coupes), float); y = np.arange(c[0, 0], c[-1, 0] + pas * .5, pas); T = np.stack([souple(y, c[:, 0], c[:, j]) for j in range(1, 7)], 1) if len(c) > 2 else np.stack([np.interp(y, c[:, 0], c[:, j]) for j in range(1, 7)], 1); y0, y1 = c[0, 0], c[-1, 0]; x, z, a, av, ar = T.T[:5]
    lo, hi = np.array([(x - a).min(), y0 if bas else -1e9, (z - av).min()]), np.array([(x + a).max(), y1 if haut else 1e9, (z + ar).max()])
    def f(P):
        P = np.ascontiguousarray(P, float); d = _fuseau(P, T, y0, pas, lo, hi)
        if bas: d = -fondre(-d, P[:, 1] - y0, k)
        if haut: d = -fondre(-d, y1 - P[:, 1], k)
        return d
    return Forme(f)


def polygone(points, r=.05, vue='xy', cote=0):
    """Contour dessiné à plat, coins arrondis de r, infini en profondeur ; vue = plan du dessin ; cote = -1 : seulement devant (z < 0), 1 : seulement derrière."""
    v = np.array(points, float); i, j = ['xyz'.index(c) for c in vue]; c = v.mean(0); n = len(v); A = ((v * (np.roll(v, -1, 0)[:, ::-1] * (1, -1))).sum()) / 2; e = np.roll(v, -1, 0) - v; no = unite(np.stack([e[:, 1], -e[:, 0]], 1)) * (1 if A > 0 else -1)
    d0 = (v * no).sum(1) - r; u = np.array([np.linalg.solve(np.stack([no[k - 1], no[k]]), [d0[k - 1], d0[k]]) for k in range(n)])          # contour rentré de r, puis regonflé
    def f(P):
        p = P[:, (i, j)]; d = np.full(len(P), 1e18); s = np.ones(len(P))
        for k in range(n):
            a, b = u[k], u[(k + 1) % n]; w, g = p - a, b - a; q = w - g * np.clip((w @ g) / (g @ g + 1e-12), 0, 1)[:, None]; d = np.minimum(d, (q * q).sum(1)); c1, c2, c3 = p[:, 1] >= a[1], p[:, 1] < b[1], g[0] * w[:, 1] > g[1] * w[:, 0]; s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
        r_ = s * np.sqrt(d) - r; return np.maximum(r_, -cote * P[:, 2]) if cote else r_
    return Forme(f)


def revolution(profil, c, axe, k=.01):
    """Volume tourné comme au tour de potier : profil = (place le long de l'axe, rayon)."""
    a = unite(axe); x = unite(np.cross(a, (0, 0, 1.) if abs(a[2]) < .9 else (0, 1., 0))); return fuseau([(t, 0, 0, max(r, .004), max(r, .004), max(r, .004), 2.) for t, r in profil], k, pas=.008).pose(c, np.stack([x, a, np.cross(x, a)], 1))


def tranche(p, n, demi): p, n = np.array(p, float), unite(n); return Forme(lambda P: np.abs((P - p) @ n) - demi)


# ---------------------------------------------------------------- repères
def axes(avant, haut=(0, 1, 0)):
    """Repère posé sur une surface : colonnes = largeur, hauteur, dehors (« avant » est le dehors)."""
    z = unite(avant); x = unite(np.cross(haut, z)); return np.stack([x, np.cross(z, x), z], 1)


def rotation(x=0., y=0., z=0.):
    """Rotation en degrés autour de X, puis Y, puis Z."""
    r = np.radians; return tourner((0, 0, r(z))) @ tourner((0, r(y), 0)) @ tourner((r(x), 0, 0))


def poser_sur(f, p, vers):
    """Le point de la surface f atteint depuis p dans la direction « vers », et la normale à cet endroit."""
    p, v = np.array(p, float), unite(vers); t = np.linspace(0, 3, 600); d = f(p + v * t[:, None]); k = np.flatnonzero((d[:-1] < 0) & (d[1:] >= 0)); k = k[-1] if len(k) else 0; t = t[k] + (t[k + 1] - t[k]) * d[k] / (d[k] - d[k + 1] + 1e-12); q = p + v * t; return q, unite(f.pente(q[None])[0])


def sur_axe(f, axe, a, y):
    """Point de la surface d'un membre, vu depuis son axe (x, z) : angle a en degrés (0 = devant, 90 = vers la droite), hauteur y."""
    a = np.radians(a); return poser_sur(f, (axe[0], y, axe[1]), (np.sin(a), 0, -np.cos(a)))


def plisser(f, axe, plis, k=.075):
    """Grands plis de tissu dessinés un par un autour d'un axe (x, z) : pli = ([(angle, hauteur), ...], grosseur). Chaque pli s'éteint à ses deux bouts."""
    for points, r in plis:
        q = courbe(np.array([(a / 60, y, 0) for a, y in points], float), 4); n = len(q); w = np.sin(np.pi * np.linspace(.04, .96, n)) ** .7; X = []
        for (a, y, _), v in zip(q, w): x, no = sur_axe(f, axe(y) if callable(axe) else axe, a * 60, y); X.append(x - no * r * (1.25 - .75 * v))
        f = f.fondu(tube(X, .012 + r * w, 2), k)
    return f


# ---------------------------------------------------------------- maillage
def etendue(f, lo=(-3.4, -3.4, -2.2), hi=(3.4, 3.6, 2.4), h=.085):
    """Boîte qui contient la forme."""
    ax = [np.arange(lo[i], hi[i] + h, h) for i in range(3)]; G = np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3); q = G[f(G) < h * .8]; assert len(q), 'forme vide'; return q.min(0) - h, q.max(0) + h


def sans_poches(V, F):
    """Retire les poches vides enfermées dans la matière : personne ne les voit, et leurs parois ressortiraient une fois la maille allégée."""
    n = len(V); k = connected_components(coo_matrix((np.ones(2 * len(F)), (F[:, [0, 1]].ravel(), F[:, [1, 2]].ravel())), (n, n)), directed=False)[1]; T = V[F] - V.mean(0)
    v = np.bincount(k[F[:, 0]], (np.cross(T[:, 0], T[:, 1]) * T[:, 2]).sum(1), k.max() + 1); garde = (v * v[np.abs(v).argmax()] > 0)[k]
    if garde.all(): return V, F
    return V[garde], (np.cumsum(garde) - 1)[F[garde[F[:, 0]]]]


def mailler(f, h, tours=4, boite_=None):
    """Triangles de la surface f = 0, tous les points exactement dessus : points, triangles, normales exactes. h = côté d'une maille."""
    lo, hi = boite_ or etendue(f); g = 4; n = np.ceil((hi - lo) / (h * g)).astype(int) + 1; C = np.stack(np.meshgrid(*[lo[i] + h * g * (np.arange(n[i]) + .5) - h * .5 for i in range(3)], indexing='ij'), -1)
    gros = f(C.reshape(-1, 3)).reshape(n); pres = np.abs(gros) < h * g * 1.9; v = np.repeat(np.repeat(np.repeat(np.clip(gros, -h * 3, h * 3), g, 0), g, 1), g, 2); m = np.repeat(np.repeat(np.repeat(pres, g, 0), g, 1), g, 2); I = np.argwhere(m); val = np.empty(len(I))
    for i in range(0, len(I), 400000): val[i:i + 400000] = f(lo + I[i:i + 400000] * h)
    v[m] = val; V, F, _, _ = marching_cubes(v, 0., allow_degenerate=False); V, F = sans_poches(V * h + lo, F[:, ::-1]); V = ramener(f, V, h, 2); E = aretes(F); deg = np.maximum(np.bincount(E.ravel(), minlength=len(V)), 1)[:, None]
    for _ in range(tours): V = ramener(f, V + .5 * (voisins(V, E) / deg - V), h, 1)
    V = ramener(f, V, h, 1); N = unite(f.pente(V)); T = V[F]; C = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    if (C * N[F].mean(1)).sum() < 0: F = F[:, ::-1]
    return V, F, N


def ramener(f, V, h, fois):
    """Points poussés sur la surface, jamais de plus d'une maille à la fois."""
    for _ in range(fois): g = f.pente(V); d = g * (f(V) / np.maximum((g * g).sum(1), .1))[:, None]; l = np.linalg.norm(d, axis=1, keepdims=True); V = V - d * np.minimum(1, h * .8 / np.maximum(l, 1e-9))
    return V


def aretes(F): E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), axis=1).astype(np.int64); m = E.max() + 1; k = np.unique(E[:, 0] * m + E[:, 1]); return np.stack([k // m, k % m], 1)


def voisins(V, E):
    """Somme des voisins de chaque point."""
    n = len(V); return np.stack([np.bincount(E[:, 0], V[E[:, 1], k], n) + np.bincount(E[:, 1], V[E[:, 0], k], n) for k in range(V.shape[1])], 1)


def couper(V, F, m):
    """Enlève la partie du maillage où m > 0 (m = une valeur par point), en coupant les triangles bien net."""
    vu = m <= 0; k = vu[F].sum(1); garde = [F[k == 3]]; V = list(V); neufs = {}; m = np.asarray(m, float)
    def milieu(a, b):
        c = (min(a, b), max(a, b))
        if c not in neufs: t = m[c[0]] / (m[c[0]] - m[c[1]]); neufs[c] = len(V); V.append(V[c[0]] + (V[c[1]] - V[c[0]]) * t)
        return neufs[c]
    T = []
    for f in F[(k == 1) | (k == 2)]:
        i = int(np.argmax(vu[f] if vu[f].sum() == 1 else ~vu[f])); a, b, c = int(f[i]), int(f[(i + 1) % 3]), int(f[(i + 2) % 3]); p, q = milieu(a, b), milieu(a, c)
        T += [(a, p, q)] if vu[a] else [(p, b, c), (p, c, q)]
    F = np.concatenate(garde + ([np.array(T)] if T else [])); u, inv = np.unique(F, return_inverse=True); return np.array(V)[u], inv.reshape(-1, 3)
