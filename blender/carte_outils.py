"""Kit de construction de la map : boîtes biseautées, murs percés, sols, escaliers, formes tournées, tuyaux, découpes.
Repère du jeu : x vers l'est, y vers le haut, z vers le sud ; 1 unité = 1 stud. Tout s'ajoute à un Modele, rangé par matière,
avec une teinte qui multiplie la texture. Les collisions se posent en même temps, en blocs et en rampes simples."""
from contextlib import contextmanager
from math import pi, sin, cos, hypot, atan2, radians, ceil
import numpy as np
from carte_regles import K, KX, KY, KZ, grand

# côté d'une image en studs : plus c'est petit, plus la matière est serrée
TUILE = dict(Pierre=16, Granit=20, Dalles=18, Paves=16, Crepi=18, Bois=10, Tuiles=6, Tole=8, Coque=20, Metal=10, Lisse=8, Taille=11, Herbe=12, Sable=16, Roche=30, Feuillage=5, Terre=17, Rempart=16, Ecailles=7, Basalte=30, Ecorce=11, Lave=22, Chaume=9, Cascade=14)
BLANC = (1., 1., 1.)
X, Y, Z = np.eye(3)


def coul(c):
    """« F2DDB0 », (r, g, b) ou un tableau par sommet."""
    if isinstance(c, str): return np.array([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.asarray(c, float)


def eclaircir(c, k): return tuple(np.clip(coul(c) * k, 0, 1.25))
def meler(a, b, t): return tuple(coul(a) * (1 - t) + coul(b) * t)
def tranches(a, b, pas): return np.linspace(a, b, max(1, ceil((b - a) / pas - 1e-6)) + 1)
def tourne(a, axe='y'):
    c, s = cos(radians(a)), sin(radians(a)); return np.array({'x': [[1, 0, 0], [0, c, -s], [0, s, c]], 'y': [[c, 0, s], [0, 1, 0], [-s, 0, c]], 'z': [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[axe])
def unite(v): v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


class Modele:
    """Formes visibles rangées par matière, et collisions."""
    dessine = True      # faux : on ne garde que les volumes, bien plus vite (carte_construire --controle)
    def __init__(s, nom): s.nom, s.mat, s.col, s.R, s.O, s.e, s.solide, s.fin = nom, {}, [], np.eye(3), np.zeros(3), 1., True, True   # fin : arêtes adoucies

    @contextmanager
    def repere(s, o=(0, 0, 0), ry=0, rx=0, rz=0, ech=1., miroir=False):
        """Tout ce qui est ajouté dans ce bloc est tourné, agrandi puis déplacé."""
        R, O, e = s.R, s.O, s.e; s.O = O + R @ (np.asarray(o, float) * e); s.R = R @ tourne(ry) @ tourne(rx, 'x') @ tourne(rz, 'z') @ np.diag([-1. if miroir else 1., 1, 1]); s.e = e * ech
        try: yield s
        finally: s.R, s.O, s.e = R, O, e

    @contextmanager
    def fantome(s):
        """Décor sans collision."""
        a, s.solide = s.solide, False
        try: yield s
        finally: s.solide = a

    def ajouter(s, mat, V, N, T, teinte=BLANC, uv=None, axe=None, fil=None, ech_uv=1.):
        if not s.dessine: return
        V, N, T = np.asarray(V, float).reshape(-1, 3), np.asarray(N, float).reshape(-1, 3), np.asarray(T, int).reshape(-1, 3); C = np.array(np.broadcast_to(coul(teinte), V.shape)); P = V * s.e @ s.R.T + s.O; Q = unite(N @ s.R.T)
        if uv is None:
            n = N.mean(0) if axe is None else np.eye(3)[axe]; droit = np.allclose(np.abs(s.R), np.rint(np.abs(s.R)), atol=1e-6); A = P if droit else V * s.e; n = s.R @ n if droit else n
            if axe is not None and N.mean(0)[axe] < 0: n = -n
            a = int(np.argmax(np.abs(n))); sg = 1. if n[a] >= 0 else -1.
            u, v, au, av = (A[:, 0], A[:, 2] * sg, 0, 2) if a == 1 else (A[:, 0] * sg, -A[:, 1], 0, 1) if a == 2 else (-A[:, 2] * sg, -A[:, 1], 2, 1)
            if fil is not None:
                f = np.eye(3)['xyz'.index(fil)]; f = np.abs(s.R @ f) if droit else f; k = int(np.argmax(f))
                if k == av: u, v = v, u
            uv = np.stack([u, v], 1) / TUILE[mat] * ech_uv
        g = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); sens = (g * (Q[T[:, 0]] + Q[T[:, 1]] + Q[T[:, 2]])).sum(1); T = np.where((sens < 0)[:, None], T[:, [0, 2, 1]], T); T = T[np.linalg.norm(g, axis=1) > 1e-6]
        if len(T): s.mat.setdefault(mat, []).append((P, Q, np.asarray(uv, float), C, T))

    def grille(s, mat, o, du, dv, nu, nv, normale=None, **k):
        """Parallélogramme découpé en nu × nv cases."""
        if not s.dessine: return
        o, du, dv = (np.asarray(q, float) for q in (o, du, dv)); a, b = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing='ij'); V = o + a[..., None] * du + b[..., None] * dv; n = unite(np.cross(du, dv)) if normale is None else np.asarray(normale, float)
        i = np.arange((nu + 1) * (nv + 1)).reshape(nu + 1, nv + 1); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); s.ajouter(mat, V, np.broadcast_to(n, V.shape), np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]), **k)

    # -------------------------------------------------------------- collisions
    def _col(s, forme, c, t, R, mat):
        if s.solide and min(t) > .02: s.col.append(dict(forme=forme, c=s.R @ (np.asarray(c, float) * s.e) + s.O, t=np.asarray(t, float) * s.e, R=s.R @ R, mat=mat))
    def bloc(s, x0, x1, y0, y1, z0, z1, mat='Slate'): s._col('Bloc', ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)), np.eye(3), mat)
    def bloc_libre(s, c, t, R, mat='Slate'): s._col('Bloc', c, t, np.asarray(R, float), mat)
    def cylindre(s, cx, cz, r, y0, y1, mat='Slate'): s._col('Cylindre', (cx, (y0 + y1) / 2, cz), (y1 - y0, 2 * r, 2 * r), tourne(90, 'z'), mat)
    def boule(s, x, y, z, r, mat='Slate'): s._col('Sphere', (x, y, z), (2 * r,) * 3, np.eye(3), mat)
    def rampe(s, x0, x1, y0, y1, z0, z1, vers, mat='Slate'):
        """Pente qui monte de y0 à y1 vers 'x', 'X', 'z' ou 'Z' (majuscule : vers le grand côté)."""
        a = {'Z': 0, 'X': 90, 'z': 180, 'x': 270}[vers]; l, p = (x1 - x0, z1 - z0) if vers in 'zZ' else (z1 - z0, x1 - x0); s._col('Rampe', ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (l, y1 - y0, p), tourne(a), mat)

    def fondre(s):
        """Une maille par matière, sommets identiques réunis : {matière: (positions, normales, uv, teintes, triangles)}."""
        r = {}
        for mat, L in s.mat.items():
            d = np.cumsum([0] + [len(q[0]) for q in L[:-1]]); P, N, U, C = (np.concatenate([q[k] for q in L]) for k in range(4)); T = np.concatenate([q[4] + a for q, a in zip(L, d)])
            cle = np.concatenate([np.rint(P * 2000), np.rint(N * 100), np.rint(U * 4000), np.rint(C * 255)], 1).astype(np.int64); _, un, inv = np.unique(cle, axis=0, return_index=True, return_inverse=True); T = inv.reshape(-1)[T]; T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]; r[mat] = (P[un], N[un], U[un], C[un], T)
        return r

    def triangles(s): return sum(len(q[4]) for L in s.mat.values() for q in L)


# ------------------------------------------------------------------ boîtes
def boite(m, x0, x1, y0, y1, z0, z1, mat, teinte=BLANC, b=.12, sans='', fil=None, pas=7., arete=1.10, col=None):
    """Boîte aux arêtes adoucies. sans : faces absentes, 'xXyYzZ' (minuscule : petit côté). col : matière de collision."""
    lo, hi = np.array([x0, y0, z0], float), np.array([x1, y1, z1], float); b = min(b, .45 * (hi - lo).min()) if m.fin and b >= .05 and (hi - lo).min() >= .24 else 0.; a_face = lambda a, s: 'xyz'[a] not in sans if s < 0 else 'XYZ'[a] not in sans
    if col: m.bloc(x0, x1, y0, y1, z0, z1, col)
    if not m.dessine: return
    if fil is None and mat == 'Bois': fil = 'xyz'[int(np.argmax(hi - lo))]
    ld = [(lo[a] + (b if a_face(a, -1) else 0), hi[a] - (b if a_face(a, 1) else 0)) for a in range(3)]; clair = np.clip(coul(teinte) * arete, 0, 1.3)
    for a in range(3):
        p, q = (a + 1) % 3, (a + 2) % 3; nu, nv = (len(tranches(*ld[k], pas)) - 1 for k in (p, q))
        for sg in (-1, 1):
            if not a_face(a, sg): continue
            o = np.zeros(3); o[a] = hi[a] if sg > 0 else lo[a]; o[p], o[q] = ld[p][0], ld[q][0]; du, dv, n = np.zeros(3), np.zeros(3), np.zeros(3); du[p], dv[q], n[a] = ld[p][1] - ld[p][0], ld[q][1] - ld[q][0], sg; m.grille(mat, o, du, dv, nu, nv, n, teinte=teinte, fil=fil)
    if b < .02: return
    for q in range(3):  # arêtes le long de q
        a, p = (q + 1) % 3, (q + 2) % 3; t = tranches(*ld[q], pas)
        for sa in (-1, 1):
            for sp in (-1, 1):
                if not (a_face(a, sa) and a_face(p, sp)): continue
                V, N = np.zeros((2 * len(t), 3)), np.zeros((2 * len(t), 3)); V[:, q] = np.repeat(t, 2); bord = lambda k, s, e: (hi[k] - e if s > 0 else lo[k] + e); V[0::2, a], V[0::2, p], V[1::2, a], V[1::2, p] = bord(a, sa, 0), bord(p, sp, b), bord(a, sa, b), bord(p, sp, 0); N[0::2, a], N[1::2, p] = sa, sp
                i = np.arange(len(t) - 1) * 2; m.ajouter(mat, V, N, np.concatenate([np.stack([i, i + 1, i + 3], 1), np.stack([i, i + 3, i + 2], 1)]), teinte=clair, axe=a if (a == 1) == (sa > 0) or p != 1 else p, fil=fil)
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                if a_face(0, sx) and a_face(1, sy) and a_face(2, sz):
                    s = np.array([sx, sy, sz]); c = np.where(s > 0, hi, lo); V = np.array([c - s * b * (1 - e) for e in np.eye(3)]); m.ajouter(mat, V, np.eye(3) * s, [[0, 1, 2]], teinte=clair, axe=1, fil=fil)


def poutre(m, a, b, l, h, mat, teinte=BLANC, bi=.08, col=None, haut=(0, 1, 0), pas=30.):
    """Barre droite entre deux points, de section l × h."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a); z = unite(b - a); x = np.cross(haut, z)
    if np.linalg.norm(x) < 1e-4: x = np.cross((1, 0, 0), z)
    x = unite(x); y = np.cross(z, x); R, O = m.R, m.O; m.O = O + R @ ((a + b) / 2 * m.e); m.R = R @ np.stack([x, y, z], 1); boite(m, -l / 2, l / 2, -h / 2, h / 2, -L / 2, L / 2, mat, teinte, bi, fil='z', pas=pas, col=col); m.R, m.O = R, O


# ------------------------------------------------------------------ prismes : découpes à plat épaissies
def trianguler(contour, trous=()):
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    return np.array(tessellate_polygon([[Vector((*p, 0)) for p in c] for c in (contour, *trous)]), int).reshape(-1, 3)


def retrait(P, e):
    """Contour (sens direct) rentré de e."""
    P = np.asarray(P, float); d = unite(np.roll(P, -1, 0) - P); n = np.stack([-d[:, 1], d[:, 0]], 1); n0 = np.roll(n, 1, 0); k = unite(n + n0); return P + k * (e / np.maximum((k * n).sum(1), .35))[:, None]


def direct(P): P = np.asarray(P, float); x, y = P.T; return P if (x * np.roll(y, -1) - y * np.roll(x, -1)).sum() > 0 else P[::-1]


def prisme(m, contour, w0, w1, mat, teinte=BLANC, b=.08, trous=(), dos=False, lisse=28, arete=1.10, fil=None, cotes=True):
    """Découpe tracée dans le plan (x, y) et épaissie de w0 à w1 (vers la face avant). dos : fermer aussi l'arrière."""
    sg = 1. if w1 > w0 else -1.; clair = np.clip(coul(teinte) * arete, 0, 1.3); cs = [direct(contour)] + [direct(t)[::-1] for t in trous]; rentres = [retrait(c, b) if b > 0 else c for c in cs]
    plat = np.concatenate(rentres); T = trianguler(rentres[0], rentres[1:]); m.ajouter(mat, np.c_[plat, np.full(len(plat), w1)], np.tile([0, 0, sg], (len(plat), 1)), T, teinte=teinte, fil=fil)
    if dos: plat = np.concatenate(cs); m.ajouter(mat, np.c_[plat, np.full(len(plat), w0)], np.tile([0, 0, -sg], (len(plat), 1)), T, teinte=teinte, fil=fil)
    for c, r in zip(cs, rentres):
        n = len(c); d = np.roll(c, -1, 0) - c; L = np.linalg.norm(d, axis=1); nf = unite(np.stack([d[:, 1], -d[:, 0]], 1)); av = np.roll(nf, 1, 0); doux = (nf * av).sum(1) > cos(radians(lisse)); ns = np.where(doux[:, None], unite(nf + av), nf); ne = np.where(np.roll(doux, -1)[:, None], unite(nf + np.roll(nf, -1, 0)), nf); s = np.cumsum(L) - L
        c2, r2 = np.roll(c, -1, 0), np.roll(r, -1, 0); z = np.zeros((n, 1)); w = lambda p, q: np.c_[p, np.full(n, q)]; q = np.arange(n)[:, None]; T = np.concatenate([q + [0, n, 3 * n], q + [0, 3 * n, 2 * n]]); N2 = lambda a: np.c_[a, z]
        f = 'z' if fil == 'z' else None
        if cotes: uv = np.concatenate([np.stack([np.full(n, w0) if fil != 'z' else np.full(n, w0), -s], 1), np.stack([np.full(n, w0), -(s + L)], 1), np.stack([np.full(n, w1), -s], 1), np.stack([np.full(n, w1), -(s + L)], 1)]) / TUILE[mat]; m.ajouter(mat, np.concatenate([w(c, w0), w(c2, w0), w(c, w1 - sg * b), w(c2, w1 - sg * b)]), np.concatenate([N2(ns), N2(ne)] * 2), T, teinte=teinte, uv=uv)
        if b > 0: F = np.tile([0, 0, sg], (n, 1)); m.ajouter(mat, np.concatenate([w(c, w1 - sg * b), w(c2, w1 - sg * b), w(r, w1), w(r2, w1)]), np.concatenate([N2(ns), N2(ne), F, F]), T, teinte=clair, axe=2)


# ------------------------------------------------------------------ murs percés
class Trou:
    """Ouverture dans un mur : de u0 à u1, de y0 à y1 ; arc : hauteur de la partie arrondie."""
    def __init__(s, u0, u1, y0, y1, arc=0., **k): s.u0, s.u1, s.y0, s.y1, s.arc, s.k = u0, u1, y0, y1, arc, k
    u, l, h = property(lambda s: (s.u0 + s.u1) / 2), property(lambda s: s.u1 - s.u0), property(lambda s: s.y1 - s.y0)
    def courbe(s, n=12):
        """Points de l'arc, de gauche à droite."""
        if s.arc <= 0: return np.array([[s.u0, s.y1], [s.u1, s.y1]])
        a = np.linspace(pi, 0, n + 1); return np.stack([s.u + cos_(a) * s.l / 2, s.y1 - s.arc + sin_(a) * s.arc], 1)
cos_, sin_ = np.cos, np.sin


def arche(u, l, h, y0=0., arc=None, **k): return Trou(u - l / 2, u + l / 2, y0, y0 + h, l / 2 if arc is None else arc, **k)
def porte(u, l, h, y0=0., **k): return Trou(u - l / 2, u + l / 2, y0, y0 + h, 0., **k)


def place_mur(axe, w):
    """Passe des coordonnées du mur (le long, hauteur, épaisseur) à celles du modèle."""
    return (lambda u, y, d=0.: np.stack(np.broadcast_arrays(u, y, w + d), -1)) if axe == 'x' else (lambda u, y, d=0.: np.stack(np.broadcast_arrays(w + d, y, u), -1))


def mur(m, axe, u0, u1, w0, w1, y0, y1, avant, arriere=None, trous=(), bouts='', dessus=None, tableau=None, pas=4.5, col='Slate', n_arc=12, lignes=()):
    """Mur le long de x ou de z, épais de w0 à w1. avant : (matière, teinte) de la face w0 ; arriere : celle de la face w1 ;
    tableau : celle de l'intérieur des ouvertures ; dessus : celle du dessus. bouts : 'a' et 'b' pour fermer les extrémités."""
    trous = list(trous); arcs = [t.courbe(n_arc) for t in trous]; U = {u0, u1, *lignes}; H = {y0, y1}
    for t, c in zip(trous, arcs): U |= set(np.round(c[:, 0], 5)) | {t.u0, t.u1}; H |= {t.y0, t.y1, t.y1 - t.arc} & {h for h in (t.y0, t.y1, t.y1 - t.arc) if y0 <= h <= y1}
    def serrer(E): L = sorted(E); L = [L[0]] + [b for a, b in zip(L, L[1:]) if b - a > 1e-4]; return np.concatenate([tranches(a, b, pas)[:-1] for a, b in zip(L, L[1:])] + [[L[-1]]])
    U, H = serrer(U), serrer(H); polys = []
    for a, b in zip(U, U[1:]):
        c = (a + b) / 2; bas = [(t, np.interp([a, b], q[:, 0], q[:, 1])) for t, q in zip(trous, arcs) if t.u0 < c < t.u1]
        for d, e in zip(H, H[1:]):
            P = [(a, d), (b, d), (b, e), (a, e)]
            for t, (ha, hb) in bas:
                if e <= t.y0 + 1e-6 or d >= max(ha, hb) - 1e-6: continue
                if e <= min(ha, hb) + 1e-6: P = []; break
                P = [(a, max(d, ha)), (b, max(d, hb)), (b, e), (a, e)] if e >= max(ha, hb) - 1e-6 else ([(a, e), (b, hb), (b, e)] if hb < ha else [(b, e), (a, e), (a, ha)])
                if e < max(ha, hb) - 1e-6:  # l'arc coupe le haut de la case
                    k = (e - ha) / (hb - ha); x = a + k * (b - a); P = [(x, e), (b, max(d, hb)), (b, e)] if hb < ha else [(a, max(d, ha)), (x, e), (a, e)]
            if P: polys.append(P)
    for w, sg, f in ((w0, -1, avant), (w1, 1, arriere)):
        if f is None: continue
        pl = place_mur(axe, w); n = np.array([0, 0, sg]) if axe == 'x' else np.array([sg, 0, 0]); V, T = [], []
        for P in polys: k = len(V); V += P; T += [(k, k + i, k + i + 1) for i in range(1, len(P) - 1)]
        V = np.array(V); m.ajouter(f[0], pl(V[:, 0], V[:, 1]), np.tile(n, (len(V), 1)), T, teinte=f[1], fil=f[2] if len(f) > 2 else None)
    ep = w1 - w0; pl = place_mur(axe, w0); du = np.array([1, 0, 0]) if axe == 'x' else np.array([0, 0, 1]); dw = np.array([0, 0, 1]) if axe == 'x' else np.array([1, 0, 0]); tb = tableau or avant
    for t, q in zip(trous, arcs):
        haut = t.y1 - t.arc
        for u, sg in ((t.u0, 1), (t.u1, -1)): m.grille(tb[0], pl(u, t.y0), dw * ep, Y * (haut - t.y0), 1, max(1, ceil((haut - t.y0) / 3)), du * sg, teinte=tb[1])
        if t.y0 > y0 + .01: m.grille(tb[0], pl(t.u0, t.y0), du * t.l, dw * ep, 1, 1, Y, teinte=tb[1])
        if t.arc <= 0: m.grille(tb[0], pl(t.u0, t.y1), du * t.l, dw * ep, 1, 1, -Y, teinte=tb[1])
        else:
            nq = np.stack([(t.u - q[:, 0]) / (t.l / 2) ** 2, -(q[:, 1] - haut) / t.arc ** 2], 1); nq = unite(nq); k = len(q); s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
            V = np.concatenate([pl(q[:, 0], q[:, 1]), pl(q[:, 0], q[:, 1], ep)]); N = np.tile(nq[:, :1] * du + nq[:, 1:] * Y, (2, 1)); i = np.arange(k - 1); m.ajouter(tb[0], V, N, np.concatenate([np.stack([i, i + 1, i + k + 1], 1), np.stack([i, i + k + 1, i + k], 1)]), teinte=tb[1], uv=np.stack([np.tile(s, 2), np.repeat([0, ep], k)], 1) / TUILE[tb[0]])
    for q, u, sg in (('a', u0, -1), ('b', u1, 1)):
        if q in bouts: m.grille((avant or arriere)[0], pl(u, y0), dw * ep, Y * (y1 - y0), 1, max(1, ceil((y1 - y0) / pas)), du * sg, teinte=(avant or arriere)[1])
    if dessus: m.grille(dessus[0], pl(u0, y1), du * (u1 - u0), dw * ep, max(1, ceil((u1 - u0) / pas)), 1, Y, teinte=dessus[1])
    if col: blocs_mur(m, axe, u0, u1, w0, w1, y0, y1, trous, col)


def blocs_mur(m, axe, u0, u1, w0, w1, y0, y1, trous, mat):
    """Le même mur en blocs de collision ; les arcs sont approchés par trois marches de chaque côté."""
    pose = (lambda a, b, d, e: m.bloc(a, b, d, e, w0, w1, mat)) if axe == 'x' else (lambda a, b, d, e: m.bloc(w0, w1, d, e, a, b, mat)); U = sorted({u0, u1} | {round(v, 5) for t in trous for v in (t.u0, t.u1)}); piles = []
    for a, b in zip(U, U[1:]):
        c, L, y = (a + b) / 2, [], y0
        for t in sorted((t for t in trous if t.u0 < c < t.u1), key=lambda t: t.y0):
            if t.y0 > y + .01: L.append((round(y, 4), round(t.y0, 4)))
            y = max(y, t.y1)
        if y < y1 - .01: L.append((round(y, 4), round(y1, 4)))
        if piles and piles[-1][2] == L: piles[-1][1] = b
        else: piles.append([a, b, L])
    for a, b, L in piles:
        for d, e in L: pose(a, b, d, e)
    for t in trous:
        if t.arc < .8: continue
        for f0, f1 in ((0, .10), (.10, .28), (.28, .55)):  # du bord vers le milieu
            h = t.y1 - t.arc + t.arc * np.sqrt(max(0, 1 - (1 - (f0 + f1) / 2 * 1.) ** 2)); d = t.l / 2
            pose(t.u0 + f0 * d, t.u0 + f1 * d, h, t.y1); pose(t.u1 - f1 * d, t.u1 - f0 * d, h, t.y1)


@contextmanager
def sur_mur(m, axe, w, sens):
    """Repère collé à une face de mur : x vers la droite quand on la regarde, y en haut, z vers soi. Donne la fonction « le long du mur → x »."""
    a = {('x', 1): 0, ('x', -1): 180, ('z', 1): 90, ('z', -1): 270}[axe, sens]; o = (0, 0, w) if axe == 'x' else (w, 0, 0); k = {('x', 1): 1, ('x', -1): -1, ('z', 1): -1, ('z', -1): 1}[axe, sens]
    with m.repere(o, ry=a): yield lambda u: k * u


def encadrer(m, t, vers, larg=1., ep=.35, mat='Taille', teinte='F6E3B8', haut_bloc=1.7, seuil=False, cle=True, graine=0):
    """Pierres d'encadrement d'une ouverture : piédroits en harpe, claveaux et clé d'arc. À appeler dans sur_mur ; vers : fonction de sur_mur."""
    r = np.random.default_rng(graine); u, haut = vers(t.u), t.y1 - t.arc; d = t.l / 2; n = max(1, round((haut - t.y0) / haut_bloc)); h = (haut - t.y0) / n
    for i in range(n):
        for sg in (-1, 1): k = larg * (1.38 if (i + (sg > 0)) % 2 else 1.); a, b = sorted((u + sg * (d - .06), u + sg * (d + k))); c = eclaircir(teinte, r.uniform(.93, 1.05)); boite(m, a, b, t.y0 + i * h + .03, t.y0 + (i + 1) * h - .03, -.2, ep, mat, c, .1, sans='z'); m.grille(mat, (a, t.y0 + i * h + .03, -.2), X * (b - a), Y * (h - .06), 1, 1, -Z, teinte=c)
    if t.arc > 0:
        k = max(5, 2 * round((d + t.arc) * 1.15 / 2) + 1); a = np.linspace(pi, 0, k + 1)
        for i in range(k):
            milieu = cle and i == k // 2; e = .02; a0, a1 = a[i] - e, a[i + 1] + e; ext = larg * (1.5 if milieu else 1.); pts = [(u + cos(q) * (d + f - .06 * (f == 0)), haut + sin(q) * (t.arc + f - .06 * (f == 0))) for q, f in ((a0, 0), (a1, 0), (a1, ext), (a0, ext))]
            prisme(m, pts, -.2, ep * (1.5 if milieu else 1.), mat, eclaircir(teinte, 1.04 if milieu else r.uniform(.93, 1.05)), .1, dos=True)
    else:
        boite(m, u - d - larg * 1.15, u + d + larg * 1.15, t.y1 - .06, t.y1 + larg * 1.05, -.2, ep * 1.15, mat, teinte, .12, sans='z')
        if cle: prisme(m, [(u - .5, t.y1 - .22), (u + .5, t.y1 - .22), (u + .75, t.y1 + larg * 1.3), (u - .75, t.y1 + larg * 1.3)], -.2, ep * 1.7, mat, eclaircir(teinte, 1.05), .1)
    if seuil: boite(m, u - d - larg * 1.2, u + d + larg * 1.2, t.y0 - .55, t.y0 + .05, -.2, ep * 1.55, mat, teinte, .12, sans='z')


# ------------------------------------------------------------------ sols, escaliers
def sol(m, x0, x1, z0, z1, y, mat, teinte=BLANC, trous=(), xs=(), zs=(), pas=5., col=None, dessous=False, fil=None, ep=1.5, chant=0.):
    """Sol plat découpé en cases, moins des rectangles (x0, x1, z0, z1). xs, zs : lignes de découpe en plus, pour des ombres nettes au pied des murs.
    chant : de combien ses bords descendent, quand il est posé sur un autre et qu'on verrait dessous."""
    def lignes(a, b, L): L = sorted({a, b, *(v for v in L if a < v < b)}); L = [L[0]] + [q for p, q in zip(L, L[1:]) if q - p > .05]; L[-1] = b; return np.concatenate([tranches(p, q, pas)[:-1] for p, q in zip(L, L[1:])] + [[b]])
    A = lignes(x0, x1, list(xs) + [v for t in trous for v in t[:2]]); B = lignes(z0, z1, list(zs) + [v for t in trous for v in t[2:4]]); i = np.arange(len(A) * len(B)).reshape(len(A), len(B)); V = np.stack(np.meshgrid(A, B, indexing='ij'), -1).reshape(-1, 2); cx, cz = (A[1:] + A[:-1]) / 2, (B[1:] + B[:-1]) / 2; plein = np.ones((len(cx), len(cz)), bool)
    for t in trous: plein &= ~((cx[:, None] > t[0]) & (cx[:, None] < t[1]) & (cz[None] > t[2]) & (cz[None] < t[3]))
    q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1)[plein]; T = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); sert = np.unique(T); inv = np.zeros(len(V), int); inv[sert] = np.arange(len(sert)); V = V[sert]; m.ajouter(mat, np.c_[V[:, 0], np.full(len(V), y), V[:, 1]], np.tile(-Y if dessous else Y, (len(V), 1)), inv[T], teinte=teinte, fil=fil)
    if col: blocs_sol(m, x0, x1, z0, z1, y - ep, y, trous, col)
    if chant:
        for o, u, n in (((x0, z1), X * (x1 - x0), Z), ((x1, z0), X * (x0 - x1), -Z), ((x0, z0), Z * (z1 - z0), -X), ((x1, z1), Z * (z0 - z1), X)): m.grille(mat, (o[0], y - chant, o[1]), u, Y * chant, max(1, round(np.abs(u).sum() / pas)), 1, n, teinte=teinte)


def rectangles(x0, x1, z0, z1, trous):
    """Découpe un rectangle troué en rectangles pleins, le moins possible."""
    A = sorted({x0, x1} | {min(max(v, x0), x1) for t in trous for v in t[:2]}); B = sorted({z0, z1} | {min(max(v, z0), z1) for t in trous for v in t[2:4]}); libre = {(i, j) for i in range(len(A) - 1) for j in range(len(B) - 1) if not any(t[0] < (A[i] + A[i + 1]) / 2 < t[1] and t[2] < (B[j] + B[j + 1]) / 2 < t[3] for t in trous)}; r = []
    while libre:
        i, j = min(libre, key=lambda q: (q[1], q[0])); a = i
        while (a + 1, j) in libre: a += 1
        b = j
        while all((k, b + 1) in libre for k in range(i, a + 1)): b += 1
        libre -= {(k, l) for k in range(i, a + 1) for l in range(j, b + 1)}; r.append((A[i], A[a + 1], B[j], B[b + 1]))
    return r


def blocs_sol(m, x0, x1, z0, z1, y0, y1, trous, mat):
    for a, b, c, d in rectangles(x0, x1, z0, z1, trous): m.bloc(a, b, y0, y1, c, d, mat)


def escalier(m, x0, x1, z0, z1, y0, y1, vers, mat='Dalles', teinte=BLANC, marches=None, joues=None, col='Slate', plein=True, bi=.12, nez=.18):
    """Marches qui montent de y0 à y1 vers 'x', 'X', 'z' ou 'Z'. joues : (matière, teinte) des côtés pleins. La collision est une pente lisse."""
    haut = y1 - y0; n = marches or marches_pour(haut); h = haut / n; en_z = vers in 'zZ'; a, b = (z0, z1) if en_z else (x0, x1); monte = vers.isupper(); p = (b - a) / n
    for i in range(n):
        d0, d1 = (a + i * p, a + (i + 1) * p) if monte else (b - (i + 1) * p, b - i * p); d0, d1 = (d0 - nez, d1) if monte else (d0, d1 + nez); y = y0 + (i + 1) * h; bas = y - h - .05 if plein else y - .45; s = ('Z' if monte else 'z') if en_z else ('X' if monte else 'x'); g = 1 + .03 * ((i * 7) % 3 - 1)
        if en_z: boite(m, x0, x1, bas, y, d0, d1, mat, eclaircir(teinte, g), bi, sans='y' * plein + s * plein, fil='x')
        else: boite(m, d0, d1, bas, y, z0, z1, mat, eclaircir(teinte, g), bi, sans='y' * plein + s * plein, fil='z')
    if joues:
        w, sg = (b, 1) if monte else (a, -1); w += sg * .05   # le dos, sous la dernière marche
        if en_z: m.grille(joues[0], (x0 - .05, y0, w), X * (x1 - x0 + .1), Y * (haut - .03), 2, 4, Z * sg, teinte=joues[1])
        else: m.grille(joues[0], (w, y0, z0 - .05), Z * (z1 - z0 + .1), Y * (haut - .03), 2, 4, X * sg, teinte=joues[1])
        for w, sg in (((x0, -1), (x1, 1)) if en_z else ((z0, -1), (z1, 1))):
            P = [(a, y0), (b, y0), (b, y1 - .02), (b - p if monte else b, y1 - .02)] if monte else [(a, y0), (b, y0), (a + p, y1 - .02), (a, y1 - .02)]
            if monte: P = [(a, y0), (b, y0), (b, y1 - .03), (b - p, y1 - .03), (a, y0 + h - .03)]
            else: P = [(a, y0), (b, y0), (b, y0 + h - .03), (a + p, y1 - .03), (a, y1 - .03)]
            T = trianguler(P); V = np.array(P); d = w + sg * .05; V = np.c_[np.full(len(V), d), V[:, 1], V[:, 0]] if en_z else np.c_[V, np.full(len(V), d)]; m.ajouter(joues[0], V, np.tile((X if en_z else Z) * sg, (len(V), 1)), T, teinte=joues[1])
    if col: m.rampe(x0, x1, y0, y1, z0, z1, vers, col)


# ------------------------------------------------------------------ formes tournées et tuyaux
def tourner(m, profil, mat, teinte=BLANC, n=16, a0=0., a1=360., lisse=40, ech_uv=1., c=(0, 0), uv_tour=None, teintes=None):
    """Surface de révolution autour de y ; profil : [(rayon, hauteur)] de bas en haut, vu de l'extérieur. teintes : une couleur par segment."""
    p = np.asarray(profil, float); d = np.diff(p, axis=0); nf = unite(np.stack([d[:, 1], -d[:, 0]], 1)); t = np.radians(np.linspace(a0, a1, n + 1)); s = np.r_[0, np.cumsum(np.hypot(*d.T))]; rm = max(p[:, 0].max(), .01); tour = uv_tour or max(1, round(2 * pi * rm / TUILE[mat])) * (a1 - a0) / 360
    for i in range(len(d)):
        if np.hypot(*d[i]) < 1e-5: continue
        lim = cos(radians(lisse)); na = unite(nf[i] + nf[i - 1]) if i > 0 and (nf[i] * nf[i - 1]).sum() > lim else nf[i]; nb = unite(nf[i] + nf[i + 1]) if i + 1 < len(d) and (nf[i] * nf[i + 1]).sum() > lim else nf[i]
        q = lambda k, nn: (np.stack([p[k, 0] * np.cos(t) + c[0], np.full(n + 1, p[k, 1]), p[k, 0] * np.sin(t) + c[1]], 1), np.stack([nn[0] * np.cos(t), np.full(n + 1, nn[1]), nn[0] * np.sin(t)], 1)); (Va, Na), (Vb, Nb) = q(i, na), q(i + 1, nb); j = np.arange(n); k = n + 1
        u = -np.linspace(0, tour, n + 1); uv = np.concatenate([np.stack([u, np.full(k, -s[i] / TUILE[mat] * ech_uv)], 1), np.stack([u, np.full(k, -s[i + 1] / TUILE[mat] * ech_uv)], 1)]); m.ajouter(mat, np.concatenate([Va, Vb]), np.concatenate([Na, Nb]), np.concatenate([np.stack([j, j + 1, j + k + 1], 1), np.stack([j, j + k + 1, j + k], 1)]), teinte=teintes[i] if teintes else teinte, uv=uv)


def rond(m, x, y, z, r, h, mat, teinte=BLANC, n=12, b=.08, axe='y', col=None, dessous=False):
    """Cylindre à bords adoucis posé en (x, y, z), haut de h le long de axe."""
    with m.repere((x, y, z), rx={'z': 90}.get(axe, 0), rz={'x': -90}.get(axe, 0)):
        tourner(m, ([(0, 0), (r - b, 0), (r, b)] if dessous else [(r, 0)]) + [(r, h - b), (r - b, h), (0, h)], mat, teinte, n)
        if col: m.cylindre(0, 0, r, 0, h, col)


def tuyau(m, points, r, mat, teinte=BLANC, n=6, bouts=True, boucle=False, rayons=None):
    """Tube le long d'une ligne brisée."""
    P = np.asarray(points, float); k = len(P); R = np.full(k, r) if rayons is None else np.asarray(rayons, float); d = np.roll(P, -1, 0) - np.roll(P, 1, 0) if boucle else np.gradient(P, axis=0); d = unite(d); h = np.array([0, 1., 0]) if abs(d[0][1]) < .9 else np.array([1., 0, 0]); u = unite(np.cross(d[0], h)); a = np.linspace(0, 2 * pi, n + 1); V, N, uv = [], [], []; s = 0.
    for i in range(k + boucle):
        q = i % k; u = unite(u - d[q] * (u @ d[q])); v = np.cross(d[q], u); o = np.cos(a)[:, None] * u + np.sin(a)[:, None] * v; V.append(P[q] + o * R[q]); N.append(o); s += np.linalg.norm(P[q] - P[q - 1]) if i else 0; uv.append(np.stack([np.full(n + 1, s), a * R.mean()], 1) / TUILE[mat])
    j = np.arange(n); T = np.concatenate([np.concatenate([np.stack([j, j + 1, j + n + 2], 1), np.stack([j, j + n + 2, j + n + 1], 1)]) + i * (n + 1) for i in range(len(V) - 1)]); m.ajouter(mat, np.concatenate(V), np.concatenate(N), T, teinte=teinte, uv=np.concatenate(uv))
    if bouts and not boucle:
        for q, sg in ((0, -1), (-1, 1)): m.ajouter(mat, V[q][:-1], np.tile(d[q] * sg, (n, 1)), [(0, i, i + 1) for i in range(1, n - 1)], teinte=teinte, axe=1)


def chainette(a, b, creux, n=10):
    """Câble qui pend entre deux points."""
    t = np.linspace(0, 1, n + 1)[:, None]; P = np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t; P[:, 1] -= creux * 4 * (t * (1 - t))[:, 0]; return P


def boule(m, x, y, z, r, mat, teinte=BLANC, n=12, k=8, aplat=1., bas=-90):
    a = np.radians(np.linspace(bas, 90, k + 1))
    with m.repere((x, y, z)): tourner(m, np.stack([np.cos(a) * r, np.sin(a) * r * aplat], 1), mat, teinte, n, lisse=80)


def nappe(m, V, mat, teinte=BLANC, uv=None, envers=False, lisse=True, fil=None, cases=None):
    """Surface quelconque donnée par une grille de points (n × k × 3) ; normales douces. cases : une teinte par case, sans fondu."""
    V = np.asarray(V, float); a, b = V.shape[:2]; gu, gv = np.gradient(V, axis=0), np.gradient(V, axis=1); N = unite(np.cross(gu, gv)) * (-1 if envers else 1); i = np.arange(a * b).reshape(a, b); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); T = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    if cases is not None: m.ajouter(mat, V.reshape(-1, 3)[T].reshape(-1, 3), N.reshape(-1, 3)[T].reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3), teinte=np.repeat(np.tile(np.asarray(cases, float).reshape(-1, 3), (2, 1)), 3, 0), uv=None if uv is None else np.asarray(uv, float).reshape(-1, 2)[T].reshape(-1, 2), fil=fil); return
    if not lisse:
        P = V.reshape(-1, 3)[T]; g = unite(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])); g = np.where(((g * N.reshape(-1, 3)[T[:, 0]]).sum(1) < 0)[:, None], -g, g); c = coul(teinte); c = c.reshape(-1, 3)[T].reshape(-1, 3) if c.ndim > 1 else c; m.ajouter(mat, P.reshape(-1, 3), np.repeat(g, 3, 0), np.arange(len(T) * 3).reshape(-1, 3), teinte=c, uv=None if uv is None else np.asarray(uv, float).reshape(-1, 2)[T].reshape(-1, 2), fil=fil); return
    c = coul(teinte); m.ajouter(mat, V.reshape(-1, 3), N.reshape(-1, 3), T, teinte=c.reshape(-1, 3) if c.ndim > 1 else c, uv=None if uv is None else np.asarray(uv, float).reshape(-1, 2), fil=fil)


# ------------------------------------------------------------------ du plan à la taille du jeu
SERRE = 1.2                                          # les images grandissent moins que les murs : elles restent nettes
ETIRE = dict(haut=1., rond=1.)                       # pendant qu'on bâtit sur le plan : ce que deviendra une hauteur, et ce qu'il faut ôter à la largeur d'un rond


@contextmanager
def plan():
    """Une map est bâtie sur un plan serré, puis agrandie de K (voir carte_regles), moins en hauteur qu'en largeur. Pendant qu'on bâtit, les
    images sont plus serrées, les marches plus nombreuses et les ronds plus étroits d'autant."""
    avant = dict(TUILE); TUILE.update({n: v / SERRE for n, v in avant.items()}); ETIRE.update(haut=KY, rond=KY / KX)
    try: yield
    finally: TUILE.update(avant); ETIRE.update(haut=1., rond=1.)


@contextmanager
def bien_rond(m, x, y, z=0., axe='x'):
    """Repère posé là, sur un mur ou tout ce qui est debout : un rond qu'on y dessine le reste une fois la map agrandie ; axe : le côté où il s'étale à plat."""
    with m.repere((x, y, z)): m.R = m.R @ np.diag([ETIRE['rond'] if axe == k else 1 for k in 'xyz']); yield m


def bille(m, x, y, z, r, mat, teinte, n=12, k=8): boule(m, x, y, z, r, mat, teinte, n, k, 1 / ETIRE['rond'])   # une boule qui reste ronde, elle aussi
def marches_pour(h): return max(2, round(h * ETIRE['haut'] / .95))      # combien de marches pour monter de h : elles font un peu moins d'un stud dans le jeu


def deplacer(m, x, y, z, a):
    """Emmène un bâtiment, construit autour de sa place d'origine, là où le plan de la map le met."""
    R, o = tourne(a), np.array([x, y, z], float); m.mat = {mat: [(P @ R.T + o, N @ R.T, U, C, T) for P, N, U, C, T in L] for mat, L in m.mat.items()}
    for q in m.col: q['c'], q['R'] = R @ np.asarray(q['c'], float) + o, R @ np.asarray(q['R'], float)
    return m


def agrandir(m):
    """Étire un modèle bâti sur le plan. Une boîte penchée resterait de travers : ses deux grandes faces suivent les murs, le reste au plus juste."""
    k = np.array(K)
    for mat, L in m.mat.items(): m.mat[mat] = [(P * k, unite(N / k), U, C, T) for P, N, U, C, T in L]
    for q in m.col:
        R, t = np.asarray(q['R'], float), np.asarray(q['t'], float); A = R * k[:, None]; q['c'] = np.asarray(q['c'], float) * k
        if q['forme'] == 'Bloc' and np.abs(R[1]).max() < .999:
            i = int(np.argmin(t)); j, l = sorted({0, 1, 2} - {i}, key=lambda a: abs(R[1, a])); B = np.empty((3, 3)); B[:, i] = unite(R[:, i] / k); B[:, j] = unite(A[:, j]); B[:, l] = np.cross(B[:, i], B[:, j]); B[:, l] *= np.sign(np.linalg.det(B)); q['R'], q['t'] = B, t * np.abs((A * B).sum(0))
        else: e = np.linalg.norm(A, axis=0); q['t'] = t * (e if q['forme'] in ('Bloc', 'Rampe') else [e.mean()] * 3 if q['forme'] == 'Sphere' else [e[0], *[(e[1] + e[2]) / 2] * 2])
    return m
