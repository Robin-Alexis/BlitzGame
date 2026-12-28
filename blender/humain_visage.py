"""Visages naturels : la tête vient d'un vrai modèle humain (humain_base.py), réglée avec les curseurs faits par ses artistes (âge, mâchoire, nez, yeux...), avec de vraies
peaux, de vrais sourcils, et des poils dessinés un par un. Les gens sont inventés. Repère du visage : le milieu entre les yeux et la nuque, l'avant vers -Z, le menton
vers -0,56, le sommet du crâne vers +0,60 ; Naturel.poser le met à sa taille et à sa place sur le corps."""
import threading
import numpy as np
from numba import njit, prange
from PIL import Image
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates
from personnages_formes import *
from peinture_personnages import *
import humain_base as H

ECH, YEUX = .5225, np.array([0, .037, -.318])     # decimetres -> repere du visage ; les yeux toujours a la meme hauteur, pour que le casque aille a tous
COU = 1.93                                        # distance entre les yeux et l'endroit ou le cou est coupe (cache par le col)
ZONES = H.ZONES


def sym(P): return np.abs(P) * (1, 0, 0) + P * (0, 1, 1)   # tout ramené du côté droit


_vu = threading.local()
def une_fois(cle, q, f):
    """f(q), garde pour le meme lot de points (chaque fil a le sien)."""
    d = getattr(_vu, 'd', None)
    if d is None or _vu.q is not q: d = _vu.d = {}; _vu.q = q
    if cle not in d: d[cle] = f(q)
    return d[cle]


_BASE = H.V, H.Q, H.UV, H.ZONE


def catmull(V, Q):
    """Une subdivision de Catmull-Clark ; V peut porter des colonnes en plus (zones)."""
    n, m = len(V), len(Q); FP = V[Q].mean(1); E = np.stack([Q, np.roll(Q, -1, 1)], 2).reshape(-1, 2); S = np.sort(E, 1); cle = S[:, 0].astype(np.int64) * n + S[:, 1]; u, inv, nb = np.unique(cle, return_inverse=True, return_counts=True); a, b = u // n, u % n; ne = len(u)
    f = np.repeat(np.arange(m), 4); sf = np.zeros((ne, V.shape[1])); np.add.at(sf, inv, FP[f]); mil = (V[a] + V[b]) / 2; bord = nb == 1; EP = np.where(bord[:, None], mil, (V[a] + V[b] + sf) / 4)
    val = np.zeros(n); np.add.at(val, a, 1); np.add.at(val, b, 1); R = np.zeros_like(V); np.add.at(R, a, mil); np.add.at(R, b, mil); FF = np.zeros_like(V); nf = np.zeros(n); np.add.at(FF, Q.ravel(), FP[f]); np.add.at(nf, Q.ravel(), 1); v = np.maximum(val, 1)[:, None]
    VP = (FF / np.maximum(nf, 1)[:, None] + 2 * R / v + (v - 3) * V) / v; sb = np.zeros_like(V); cb = np.zeros(n); np.add.at(sb, a[bord], mil[bord]); np.add.at(sb, b[bord], mil[bord]); np.add.at(cb, a[bord], 1); np.add.at(cb, b[bord], 1); k = cb > 0; VP[k] = (sb[k] / np.maximum(cb[k], 1)[:, None] + V[k]) / 2
    e = inv.reshape(m, 4) + n; c = np.arange(m) + n + ne; pr = np.roll(e, 1, 1); return np.concatenate([VP, EP, FP]), np.stack([Q, e, np.repeat(c[:, None], 4, 1), pr], 2).reshape(-1, 4)


def couper_uv(U): m = (U + np.roll(U, -1, 1)) / 2; c = np.repeat(U.mean(1, keepdims=True), 4, 1); return np.stack([U, m, c, np.roll(m, 1, 1)], 2).reshape(-1, 4, 2)   # la place des images suit la meme coupe


def normales(V, F):
    T = V[F]; c = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); N = np.zeros_like(V)
    for i in range(3): np.add.at(N, F[:, i], c)
    return unite(N)


@njit(parallel=True, cache=True)
def _triangle(P, A, B_, C, idx):
    """Triangle le plus proche parmi des candidats, et la place du point dedans."""
    n = len(P); T = np.zeros(n, np.int64); W = np.zeros((n, 3))
    for i in prange(n):
        m = 1e9
        for j in idx[i]:
            a, b, c = A[j], B_[j], C[j]; u, v, w = b - a, c - a, P[i] - a; uu, uv, vv, wu, wv = (u * u).sum(), (u * v).sum(), (v * v).sum(), (w * u).sum(), (w * v).sum(); d = uu * vv - uv * uv + 1e-18; s, t = (vv * wu - uv * wv) / d, (uu * wv - uv * wu) / d
            s, t = max(0., s), max(0., t); k = s + t
            if k > 1: s, t = s / k, t / k
            r = w - u * s - v * t; e = (r * r).sum()
            if e < m: m = e; T[i] = j; W[i, 0] = 1 - s - t; W[i, 1] = s; W[i, 2] = t
    return T, W


@njit(parallel=True, cache=True)
def _poil(P, A, B_, ra, rb, c, idx, doux):
    """Part couverte par les poils les plus proches, et leur ton moyen."""
    n = len(P); K = np.zeros(n); T = np.zeros(n)
    for i in prange(n):
        reste, ton = 1., 0.
        for j in idx[i]:
            if j >= len(A): continue
            u = B_[j] - A[j]; w = P[i] - A[j]; t = min(1., max(0., (w * u).sum() / ((u * u).sum() + 1e-18))); r = w - u * t; d = (r * r).sum() ** .5; k = min(1., max(0., (ra[j] + (rb[j] - ra[j]) * t - d) / doux + .5)); ton += reste * k * c[j]; reste *= 1 - k
        K[i] = 1 - reste; T[i] = ton / max(1 - reste, 1e-6)
    return K, T


class Poils:
    """Des poils (segments a -> b, rayons, ton 0 a 1) poses sur la peau ; en(q) = part couverte et ton."""
    def __init__(s, A, B_, ra, rb, ton, k=14, doux=.0016): s.A, s.B, s.ra, s.rb, s.ton, s.k, s.doux = A, B_, ra, rb, ton, k, doux; s.arbre = cKDTree((A + B_) / 2); s.long = np.linalg.norm(B_ - A, axis=1).max() / 2 + ra.max() + doux
    def en(s, q):
        K, T = np.zeros(len(q)), np.zeros(len(q)); lo, hi = np.minimum(s.A, s.B).min(0) - .02, np.maximum(s.A, s.B).max(0) + .02; i = np.flatnonzero(((q > lo) & (q < hi)).all(1))
        if len(i): _, j = s.arbre.query(q[i], k=s.k, distance_upper_bound=s.long, workers=-1); K[i], T[i] = _poil(q[i], s.A, s.B, s.ra, s.rb, s.ton, j.astype(np.int64), s.doux)
        return K, T


class Lisse:
    """Distance signee a un maillage fin, lissee entre les points voisins ; rend aussi les zones."""
    def __init__(s, V, N, Z=None): s.V, s.N, s.Z, s.arbre = V, N, Z, cKDTree(V)
    def _voisins(s, P): d, i = s.arbre.query(P, k=9, workers=-1); r = d[:, -1:] ** 2 + 1e-9; return d, i, np.exp(-3.2 * (d * d - d[:, :1] ** 2) / (r - d[:, :1] ** 2 * .98)) * np.clip(1 - d * d / r, 0, 1) + 1e-9
    def __call__(s, P):
        d, i, w = s._voisins(P); v = np.einsum('ijk,ijk->ij', P[:, None] - s.V[i], s.N[i]); f = (w * v).sum(1) / w.sum(1); loin = d[:, 0] > .05; return np.where(loin, np.sign(f) * d[:, 0], f)
    def zones(s, P): return une_fois(('z', id(s)), P, s._zones)
    def _zones(s, P): _, i, w = s._voisins(P); return np.einsum('ij,ijk->ik', w, s.Z[i]) / w.sum(1)[:, None]


def corpulence(age=30, muscle=.5, poids=.5, type_=(1, 0, 0)):
    """Curseurs generaux : age en annees, muscle et poids de 0 a 1, type = parts (europeen, africain, asiatique)."""
    v = np.clip((age - 25) / 65, 0, 1); r = {}
    for t, k in zip(('caucasian', 'african', 'asian'), type_):
        for a, w in (('young', 1 - v), ('old', v)):
            if k * w: r[f'macrodetails/{t}-male-{a}'] = k * w
    ax = lambda x, bas, haut: [(bas, max(0, 1 - 2 * x)), ('average', 1 - abs(2 * x - 1)), (haut, max(0, 2 * x - 1))]
    for a, w in (('young', 1 - v), ('old', v)):
        for m, p in ax(muscle, 'min', 'max'):
            for g, q in ax(poids, 'min', 'max'):
                if w * p * q: r[f'macrodetails/universal-male-{a}-{m}muscle-{g}weight'] = w * p * q
    return r


class Naturel:
    """reglages = curseurs MakeHuman {'nose/nose-hump-incr': .3, 'eyes/*-eye-scale-incr': .2 (les deux cotes)...} ; corps = corpulence(...) ; sourcils = numero (1 a 14) ;
    coupe = Coupe ou None ; barbe = Barbe_ ou None (leur epaisseur est donnee a la peau elle-meme : aucun raccord)."""
    def __init__(s, reglages=None, corps=None, centre=(0, 1.64, -.02), e=.874, cou=.262, W=None, vers_corps=None, fin=2, sourcils=7, gros_sourcil=.0007, coupe=None, barbe=None):
        V, Q, UV, Z = _BASE; s.gros_sourcil = gros_sourcil; s.centre, s.e = np.array(centre, float), e; s.W = W = H.appliquer(V, {**(corps or corpulence()), **(reglages or {})}) if W is None else W; o = []
        for a, b in ((14670, 14742), (14598, 14670)): P = W[a:b]; c = np.linalg.lstsq(np.c_[2 * P, np.ones(len(P))], (P ** 2).sum(1), rcond=None)[0]; o.append((c[:3], np.sqrt(c[3] + c[:3] @ c[:3])))
        oy, oz = (o[0][0] + o[1][0])[1:] / 2; s.vers_tete = vers_ = lambda P: np.stack([-P[:, 0] * ECH, (P[:, 1] - oy) * ECH + YEUX[1], -(P[:, 2] - oz) * ECH + YEUX[2]], 1)   # demi-tour : l'avant vers -Z
        if vers_corps: s.centre = (vers_corps(o[0][0][None]) - vers_(o[0][0][None]) * e)[0]   # la tete d'un corps entier : a sa vraie place
        c = vers_(np.array([o[0][0]]))[0]; s.oeil, s.r = np.array([abs(c[0]), c[1], c[2]]), (o[0][1] + o[1][1]) / 2 * ECH
        k = (W[Q][:, :, 1] > oy - (COU if cou else 4.0)).all(1) & (np.abs(W[Q][:, :, 0]) < (1.7 if cou else 2.1)).all(1); Q, UV = Q[k], UV[k]; u, inv = np.unique(Q, return_inverse=True); X = np.concatenate([vers_(W[u]), np.stack([Z[n][u] for n in ZONES], 1)], 1); Q = inv.reshape(-1, 4)
        for _ in range(fin): X, Q = catmull(X, Q); UV = couper_uv(UV)
        P, Z = X[:, :3], np.clip(X[:, 3:], 0, 1); P = s._cou_au_col(P, cou) if cou else P.copy(); P[:, 2] += .030 * pas(Z[:, 3], .15, .6) * (P[:, 2] < -.3); F = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]); s.tuv = np.concatenate([UV[:, [0, 1, 2]], UV[:, [0, 2, 3]]]); N = normales(P, F)
        s.V, s.F, s.N, s.Z = P, F, N, Z; s.lisse = Lisse(P, N, Z); s.nue = Forme(s.lisse); s._reperes(); s.coupe, s.barbe = coupe, barbe; ep = np.zeros(len(P))
        for x in (coupe, barbe):
            if x is not None: x.t = s; ep = np.maximum(ep, x.epaisseur(P))
        if ep.max() > 0: P = P + N * ep[:, None]; N = normales(P, F); s.V, s.N = P, N; s.lisse = Lisse(P, N, Z); s.nue = Forme(s.lisse)
        s.arbre_t = cKDTree(P[F].mean(1)); s.forme = s.poser(s.nue); s.forme.maille = (P * e + s.centre, F, N); a = cKDTree(P[Z[:, 1] > .5]); s.pavillon = Forme(lambda q: a.query(q, workers=-1)[0] - .012); s.globe = s.poser(boule(s.oeil, s.r)); s.globes = s.poser(boule(s.oeil, s.r).double()); s.poil_sourcil = s._sourcils(sourcils) if sourcils else None
        for x in (coupe, barbe):
            if x is not None: x.planter()

    def poser(s, f): return f.pose(s.centre, None, s.e)                                      # du repère du visage au corps
    def ici(s, P): return (P - s.centre) / s.e                                               # et l'inverse, pour des points

    def _cou_au_col(s, P, rayon):
        """Le cou descend droit dans le col : rien ne depasse des vetements."""
        P = P.copy(); t = pas(-.62 - P[:, 1], 0, .16); ax = np.array([.0, .10]); d = P[:, [0, 2]] - ax; r = np.linalg.norm(d, axis=1); m = rayon / s.e; k = np.where(r > m, (m + (r - m) * .06) / np.maximum(r, 1e-6), 1); P[:, [0, 2]] = ax + d * (1 + (k - 1) * t)[:, None]; return P

    def _sourcils(s, n):
        """Les poils d'un vrai modele de sourcils, poses sur cette tete."""
        h = H.Pose(f'sourcils/{n:02d}', s.W); P, f = s.vers_tete(h.P), h.F
        a = f.min(1) // 3; b = f.max(1) // 3; l = np.unique(np.stack([a, b], 1)[a != b], axis=0); C = P[:len(P) // 3 * 3].reshape(-1, 3, 3).mean(1); l = l[(l < len(C)).all(1)]; P0, P1 = s.sur_la_peau(C[l[:, 0]]), s.sur_la_peau(C[l[:, 1]]); g = np.linalg.norm(P1 - P0, axis=1) < .05; h = np.cumsum(np.r_[1, (l[1:, 0] != l[:-1, 1])]); ton = np.random.default_rng(3).random(h.max() + 1)[h]
        return Poils(P0[g], P1[g], np.full(g.sum(), s.gros_sourcil), np.full(g.sum(), s.gros_sourcil * .5), ton[g], 26, .0013)

    def triangle(s, q): _, i = s.arbre_t.query(q, k=8, workers=-1); T = s.V[s.F]; return _triangle(q.astype(float), T[:, 0], T[:, 1], T[:, 2], i.astype(np.int64))
    def sur_la_peau(s, q): t, w = s.triangle(q); return (s.V[s.F[t]] * w[:, :, None]).sum(1)
    def uv(s, q): t, w = une_fois(('t', id(s)), q, s.triangle); return (s.tuv[t] * w[:, :, None]).sum(1)

    def _reperes(s):
        """Bouche, nez, menton : lus sur le visage lui-meme."""
        P, Z = s.V, s.Z; L = P[(Z[:, 0] > .5) & (P[:, 2] < -.2)]; w = np.abs(L[:, 0]).max(); y0, y1 = L[:, 1].min(), L[:, 1].max(); xs = np.linspace(0, w * .97, 9); l = []; D = P[(Z[:, 3] > .3) & (P[:, 2] < -.2)]
        for x in xs: g = np.exp(-((np.abs(D[:, 0]) - x) / .012) ** 2 + 60 * -(D[:, 2] + .5)) + 1e-12; l.append((x, (D[:, 1] * g).sum() / g.sum(), (D[:, 2] * g).sum() / g.sum()))
        l = np.array(l); l[1:-1, 1:] = (l[:-2, 1:] + 2 * l[1:-1, 1:] + l[2:, 1:]) / 4; s.levre = np.concatenate([l[:0:-1] * (-1, 1, 1), l]); s.lev = (y0, y1, w); s.nez = P[np.argmin(np.where((np.abs(P[:, 0]) < .02) & (P[:, 1] < s.oeil[1]) & (P[:, 1] > y1), P[:, 2], 9))]
        s.ouvert = (.03, -.04); s.cil, s.cil_bas = unite((-.08, 1, .2)), unite((.05, 1, -.1))

    def zone_barbe(s, q, haut=0., bas=-.70):
        """Ou pousse une barbe (0 a 1) ; haut > 0 = monte sur les joues."""
        y0, y1, w = s.lev; nx, ny, nz = s.nez; oy = s.oeil[1]; g = np.abs(q[:, 0]); a = np.degrees(np.arctan2(g, -q[:, 2] + .02)); l = np.interp(a, (0, 14, 26, 38, 55, 70, 82, 92), (ny - .034, ny - .044, y1 - .000, y1 - .030, y1 + .015 + haut, ny + .035 + haut, oy + .02, oy + .06)); Z = s.lisse.zones(q); t = lambda c, r: np.exp(-(((np.stack([g, q[:, 1]], 1) - np.array(c)) / np.array(r)) ** 2).sum(1))
        cou = np.interp(a, (0, 35, 62, 80, 100), (bas, bas + .02, bas + .13, bas + .26, bas + .42)) + .05 * (bruit(q, 7, 2, g=21) - .5); return pas(l - q[:, 1], -.016, .060) * pas(97 - a, 0, 13) * pas(q[:, 1], cou, cou + .13) * (1 - pas(Z[:, 0], .10, .45)) * (1 - .9 * t((w * .30, y0 - .030), (.040, .018))) * (1 - .55 * t((0, (y1 + ny) / 2 - .012), (.014, .05))) * (1 - pas(Z[:, 1], .15, .5))

    def semer(s, n, densite, grain=1):
        """n places au hasard sur la tete, gardees selon densite(q) (0 a 1) ; rend places et normales."""
        r = np.random.default_rng(grain); T = s.V[s.F]; a = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); k = densite(T.mean(1)) > .002; p = a * k; t = r.choice(len(T), n, p=p / p.sum()); u = np.sort(r.random((n, 2)), 1); w = np.stack([u[:, 0], u[:, 1] - u[:, 0], 1 - u[:, 1]], 1)[:, :, None]; P = (T[t] * w).sum(1); N = unite((s.N[s.F[t]] * w).sum(1)); g = r.random(n) < densite(P); return P[g], N[g], r

    def planter(s, P, N, r, direction, long, rayon, desordre=.35, k=12, doux=.0016):
        """Un poil par place, couche sur la peau selon direction(P)."""
        d = direction(P) + desordre * r.normal(size=P.shape); d = unite(d - (d * N).sum(1)[:, None] * N); L = (long(P) if callable(long) else long) * r.uniform(.6, 1.25, len(P)); return Poils(P, s.sur_la_peau(P + d * L[:, None]), np.full(len(P), rayon) * r.uniform(.8, 1.2, len(P)), np.full(len(P), rayon * .45), r.random(len(P)), k, doux)


def sens_barbe(q):
    """Les poils de barbe descendent, un peu vers l'arriere sur les joues, vers les cotes sous le nez."""
    c = np.sign(q[:, 0] + 1e-9); g = np.abs(q[:, 0]); m = np.exp(-((q[:, 1] + .30) / .05) ** 2) * (g < .16); return np.stack([c * (.10 + .75 * m), np.full(len(q), -1.), .25 * pas(g, .12, .35)], 1)


class Barbe_:
    """force = de trois jours (.3) a pleine (1) ; long = longueur des poils ; epais = volume (studs du visage) ; ou(q) = part gardee (bouc, moustache...)."""
    def __init__(s, force=.4, long=.014, epais=0., n=36000, haut=0., bas=-.70, ou=None, rayon=.0011, ombre=.42): s.force, s.long, s.epais, s.n, s.haut, s.bas, s.ou, s.rayon, s.ombre = force, long, epais, n, haut, bas, ou or (lambda q: np.ones(len(q))), rayon, ombre
    def zone(s, q): return s.t.zone_barbe(q, s.haut, s.bas) * s.ou(q)
    def epaisseur(s, P):
        if not s.epais: return np.zeros(len(P))
        t = np.where(P[:, 2] < .1, s.zone(P), 0); menton = np.exp(-((P[:, 0] / .16) ** 2 + ((P[:, 1] + .50) / .12) ** 2)); loin = pas(cKDTree(s.t.V[s.t.Z[:, 0] > .4]).query(P, workers=-1)[0], .012, .085); return s.epais * pas(t, .15, .95) * (.18 + .82 * loin) * (1 + .55 * menton) * (.82 + .36 * bruit(P * (1, .4, 1), 16, 2, g=9))
    def planter(s): P, N, r = s.t.semer(s.n, lambda q: np.where(q[:, 2] < .12, s.zone(q), 0) ** 1.3, 4); s.poils = s.t.planter(P, N, r, sens_barbe, s.long, s.rayon, k=16, doux=.0014)


class Coupe:
    """Cheveux courts : dessus, cotes = epaisseur ; front = hauteur de la ligne au milieu ; golfe = creux des tempes ; peigne = 'arriere', 'avant' ou 'cote' ; meches = force des meches."""
    EPI = np.array([.03, .56, .26])
    def __init__(s, dessus=.030, cotes=.012, front=.375, golfe=.05, peigne='arriere', long=.060, n=90000, meches=.5): s.dessus, s.cotes, s.front, s.golfe, s.peigne, s.long, s.n, s.meches = dessus, cotes, front, golfe, peigne, long, n, meches
    def sens(s, q):
        """Direction des poils : depuis l'epi vers le bas sur les cotes et la nuque ; dessus, selon le peigne."""
        d = q - s.EPI; bas = unite(d + (0, -.12, 0)); h = (s.haut(q) * pas(-q[:, 2], -.30, .05))[:, None]; c = {'arriere': (.10, .25, 1.), 'avant': (.12, -.2, -1.), 'cote': (1., .10, .35)}[s.peigne]; return unite(bas * (1 - h) + unite(np.array(c, float)) * h)
    def fil(s, q):
        """(en travers, le long) des poils : sert aux meches."""
        d = q - s.EPI; phi = np.arctan2(d[:, 0], -d[:, 2]); r = np.linalg.norm(d, axis=1); h = s.haut(q) * pas(-q[:, 2], -.30, .05); x, l = (q[:, 2], q[:, 0]) if s.peigne == 'cote' else (q[:, 0], q[:, 2]); return phi * .34 * (1 - h) + x * h, r * (1 - h) + l * h
    def meche(s, q, fin=22.): a, l = s.fil(q); g = bruit(np.stack([l * 2.2, a * 3, 0 * a], 1), 1.6, 2, g=13) - .5; return bruit(np.stack([(a + .05 * g) * fin, l * fin * .13, 0 * a + 3.7], 1), 1., 2, g=7)
    def zone(s, q, flou=.03):
        g = np.abs(q[:, 0]); a = np.degrees(np.arctan2(g, -q[:, 2] + .02)); oy = s.t.oeil[1]; f = s.front; Z = s.t.lisse.zones(q)
        b = np.interp(a, (0, 10, 24, 34, 43, 51, 59, 67, 74, 79, 86, 91, 97, 108, 120, 140, 180), (f - .008, f, f + s.golfe * .6, f + s.golfe, f + s.golfe * .35, f - .06, f - .14, f - .19, oy + .12, oy - .045, oy - .050, oy + .055, oy + .075, oy + .02, oy - .13, oy - .24, oy - .27)) + .034 * (bruit(q * (1, .4, 1), 20, 3, g=17) - .5); return pas(q[:, 1] - b, -flou, flou) * (1 - pas(Z[:, 1], .12, .4))
    def haut(s, q): return pas(q[:, 1], .16, .46)
    def epaisseur(s, P): z = s.zone(P, .035); return pas(z, .40, 1.) * (s.cotes + (s.dessus - s.cotes) * s.haut(P) * pas(s.zone(P, .12), .5, .95)) * (1 - s.meches * .5 + s.meches * s.meche(P, 15.))
    def planter(s):
        P, N, r = s.t.semer(s.n, lambda q: s.zone(q, .042) ** 1.2, 6); monte = lambda q: s.sens(q) * (1 - (b := 1 - pas(s.zone(q, .10), .5, .9))[:, None]) + (unite(s.sens(q) * (1, 0, .6) + (0, 1, 0)) if s.peigne != 'avant' else s.sens(q)) * b[:, None] * pas(-q[:, 2], .0, .15)[:, None]   # a la lisiere du front, ils montent
        s.poils = s.t.planter(P, N, r, monte, lambda q: (.30 * s.long + .70 * s.long * s.haut(q)) * (.35 + .65 * s.zone(q, .08)), .0015, .13, 16, .0018)


_peaux = {}
def image_peau(nom):
    """Une vraie peau, dans le depliage d'origine (nombres de 0 a 255)."""
    if isinstance(nom, tuple):
        if nom not in _peaux: a, b, k = nom; _peaux[nom] = (image_peau(a) * (1 - k) + image_peau(b) * k + .5).astype(np.uint8)
    elif nom not in _peaux: _peaux[nom] = np.asarray(H.image('peaux/' + nom))
    return _peaux[nom]


def lire_image(im, uv): y, x = (1 - uv[:, 1]) * im.shape[0] - .5, uv[:, 0] * im.shape[1] - .5; return np.stack([map_coordinates(im[:, :, c], [y, x], order=1, mode='nearest', output=np.float32) for c in range(3)], 1).astype(float) / 255


def peindre_peau(t, peau='young_caucasian_male', ton=(1, 1, 1), vif=.92, doux=0., poil='35251B', sourcil=None, barbe=None, cils=.75, levres=.62, levre='A8695A', extra=None):
    """La vraie peau, puis les poils un par un : barbe, cheveux, sourcils, cils. ton = teinte generale ; vif = couleur ; doux = part de grain retiree."""
    ox, oy, oz = t.oeil; y0, y1, w = t.lev; sourcil, barbe = sourcil or poil, barbe or poil
    def poser(X, k, ton_, c, force=1., clair=.55): return vers(X, np.clip(hexa(c) * (1 - clair * .5 + clair * ton_[:, None]) + .10 * (ton_[:, None] > .86), 0, 1), np.clip(k * force, 0, .97))
    def f(p):
        q = t.ici(p.P); im = image_peau(peau); X = lire_image(im, t.uv(q)); g = sym(q); X = X.mean(1, keepdims=True) + (X - X.mean(1, keepdims=True)) * vif; X = np.clip(X * np.array(ton), 0, 1)
        lv = pas(t.lisse.zones(q)[:, 0], .15, .75) * levres; X = vers(X, np.clip(hexa(levre) * (X.mean(1, keepdims=True) / .62) ** .5, 0, 1), lv)
        if t.barbe: b = t.barbe; z = np.where(q[:, 2] < .12, b.zone(q), 0); X = vers(X, np.clip(X * .55 + hexa(barbe) * .35, 0, 1), np.clip(z * b.ombre * (.7 + .6 * bruit(q, 30, 2, g=3)), 0, 1)); k, tn = b.poils.en(q); X = poser(X, k, tn, barbe, b.force)
        if t.coupe: c = t.coupe; z = c.zone(q, .045) ** 1.6; X = vers(X, hexa(poil) * .80, np.clip(z * (.30 + .60 * c.haut(q) + 11 * c.cotes), 0, .94)); k, tn = c.poils.en(q); X = poser(X, k, tn, poil, .80, .40); X = X * (1 + z * c.haut(q) * (.75 * (c.meche(q, 46.) - .5) + .55 * (c.meche(q, 15.) - .5)))[:, None]
        if t.poil_sourcil: k, tn = t.poil_sourcil.en(q); x0 = np.abs(t.poil_sourcil.A[:, 0]).min(); k = k * (.25 + .75 * pas(g[:, 0], x0 + .004, x0 + .070)) * (.55 + .45 * pas(-g[:, 0], -(np.abs(t.poil_sourcil.A[:, 0]).max() - .004), -(np.abs(t.poil_sourcil.A[:, 0]).max() - .060))); X = poser(X, k, tn, sourcil, .70)
        o = np.linalg.norm(g - t.oeil, axis=1) - t.r; av = q[:, 2] < -.25; haut = pas(g[:, 1] - oy, -.006, .010); X = vers(X, '1C100C', cils * pas(.0085 - o, 0, .0035) * av * haut); X = vers(X, 'B5705F', .35 * pas(.0075 - o, 0, .0035) * av * (1 - haut)); X = vers(X, '2A1814', .30 * cils * pas(.0125 - o, 0, .004) * av * (1 - haut) * pas(g[:, 0], ox - .03, ox + .06))
        X = X * (1 - (1 - pas(p.L, .02, .75))[:, None] * np.array([.09, .15, .17]))                                       # les creux d'une peau sont rouges, pas gris
        return (extra(p, q, X) if extra else X), {'ombre': .12, 'creux': .22, 'arete': .0}
    return f


def peindre_iris(t, iris='6B7F86', grand=.50, blanc='D8CEC6'):
    """Oeil naturel : blanc un peu rose dans les coins, iris a fibres cercle de sombre, ombre de la paupiere, petit reflet du meme cote."""
    def f(p):
        q = t.ici(p.P); c = np.where(q[:, 0] < 0, -1., 1.); d = unite(q - t.oeil * np.stack([c, 0 * c + 1, 0 * c + 1], 1)); a, b = d[:, 0], d[:, 1]; av = d[:, 2] < 0; r = np.hypot(a, b); an = np.arctan2(b, a); X = vers(p.uni(blanc), 'B97F70', .50 * pas(np.abs(a), .50, .92)); k = hexa(iris)
        fibre = bruit(np.stack([np.cos(an) * 9, np.sin(an) * 9, r * 3], 1), 1.6, 2, g=3); I = vers(plat(k * .55, p.n), np.clip(k * 1.20 + .02, 0, 1), np.clip(.25 + .60 * pas(-b, -.30, .40) + .6 * (fibre - .5), 0, 1)); I = vers(I, np.clip(k * np.array([1.35, 1.05, .70]), 0, 1), .40 * trait(r - grand * .50, .06)); I = vers(I, k * .16, pas(r, grand - .15, grand - .01))
        X = vers(X, I, pas(grand - r, -.015, .030) * av); X = vers(X, '060507', pas(.44 * grand - r, 0, .035) * av); X = fonce(X, .60 * pas(b, .0, .40) + .10 * pas(-b, .25, .6)); return vers(X, 'FFFFFF', .85 * pas(.060 - np.hypot(a + .15, b - .15), 0, .030) * av), {'ombre': .05, 'arete': 0, 'creux': 0}
    return f


# ---------------------------------------------------------------- réglages partagés par les sept visages
SOURIRE = {'expression/units/caucasian/mouth-corner-puller': .16}


def commun(r, ouvert=.35, poche=.5, nez=.25):
    """Reglages partages : regard eveille, peu de cernes, bout du nez plus fin."""
    d = {'expression/units/caucasian/eye-left-opened-up': ouvert, 'expression/units/caucasian/eye-right-opened-up': ouvert, 'eyes/*-eye-bag-decr': poche, 'nose/nose-point-width-decr': nez, 'nose/nose-nostrils-width-decr': nez, 'nose/nose-flaring-decr': nez}; return {**d, **r}


def bouc(q): g = np.abs(q[:, 0]); return pas(.172 - g - .10 * pas(-q[:, 1], .50, .66), -.012, .030)
def moustache(q): g = np.abs(q[:, 0]); return np.maximum(pas(q[:, 1] + .345, -.012, .02) * pas(.20 - g, -.02, .03), .26)
