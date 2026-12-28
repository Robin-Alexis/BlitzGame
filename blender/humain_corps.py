"""Un vrai corps humain (MakeHuman, domaine public CC0) et de vrais habits, mis dans la pose et a la taille de nos personnages.
Corps(...) : le corps regle, ses quinze os (Ossature) et ses poids ; .tete(...) : son visage (humain_visage.Naturel) ; Habit(corps, ...) : un vetement pose dessus,
avec ses plis, sa place dans l'image d'origine et ses poids."""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
import peau, personnages as M
from personnages_formes import *
from peinture_personnages import *
from personnages_tenue import *
from squelette import tourner, unite
import humain_base as H, humain_visage as NT
from humain_visage import _BASE, corpulence, catmull, couper_uv, _triangle, une_fois, ECH, YEUX

NU = 13380      # les points du corps ; apres, des reperes
RANG = M.RANG


def _parts():
    """Poids du corps d'origine, regroupes : tronc, cou, tete, et les membres de nos quinze os."""
    r = {}
    def vers_(k):
        c = {'l': 'Left', 'r': 'Right'}.get(k[-1], '') if k[-2:-1] == '_' else ''
        if k.startswith('neck'): return 'cou'
        if k.startswith('head'): return 'tete'
        for a, b in (('upperarm', 'UpperArm'), ('lowerarm', 'LowerArm'), ('hand', 'Hand'), ('thumb', 'Hand'), ('index', 'Hand'), ('middle', 'Hand'), ('ring', 'Hand'), ('pinky', 'Hand'), ('thigh', 'UpperLeg'), ('calf', 'LowerLeg'), ('foot', 'Foot'), ('ball', 'Foot')):
            if k.startswith(a): return c + b
        return 'tronc'
    for k, v in H.poids().items(): r[vers_(k)] = r.get(vers_(k), 0) + v
    t = sum(r.values()); return {k: v / t for k, v in r.items()}


GROUPES, PARTS = H.GROUPES, _parts()


def tourner_vers(a, b):
    """La plus petite rotation qui mene la direction a sur b."""
    a, b = unite(np.array(a, float)), unite(np.array(b, float)); v = np.cross(a, b); c = a @ b; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)


class OssatureHumaine(M.Ossature):
    """Les os d'un vrai corps : articulations et poids viennent de lui."""
    def __init__(s, X, W, **k): super().__init__(**k); s.arbre, s.WX = cKDTree(X), W
    def poids(s, P, k=10): d, i = s.arbre.query(P, k, workers=-1); w = np.exp(-((d - d[:, :1]) / .05) ** 2); w /= w.sum(1, keepdims=True); return peau.resserrer((s.WX[i] * w[..., None]).sum(1))
    def debout(s, P, N):
        """Normales sur le corps debout : celles des bras redescendent."""
        W = s.poids(P); c = np.where(P[:, :1] < 0, -1., 1.) * (1, 0, 0) + (0, 1, 1); b = sum(W[:, RANG[a + k]] for a in ('Right', 'Left') for k in M.MEMBRES[:3])[:, None]; n = N * c; return unite(n * (1 - b) + (n @ s.tour) * b) * c


class Corps:
    """reglages, corps = curseurs MakeHuman ; tete = grosseur de la tete a cote d'une vraie ; haut = taille en studs ; main, arme = tailles du gant et des armes ; pieds = ecart des chevilles hors des hanches."""
    def __init__(s, reglages=None, corps=None, tete=1.15, haut=5.116, main=.38, arme=.46, ecart=34., pieds=.07, echelle=1.):
        W = H.appliquer(_BASE[0], {**(corps or corpulence()), **(reglages or {})}); J = lambda n: s.W[GROUPES['joint-' + n]].mean(0); s.W = W; p = PARTS
        cou, crane = J('neck'), J('head'); ax = crane - cou; t = pas((W - cou) @ ax / (ax @ ax), -.1, 1.); s.W = W = W + (W - cou) * ((tete - 1) * (p['tete'] + p['cou'] * t))[:, None]
        y0 = W[:NU, 1].min(); k = s.k = haut / (W[:NU, 1].max() - y0); z0 = (J('r-upper-leg')[2] + J('r-shoulder')[2]) / 2; s.origine = np.array([0, y0, z0]); s.vers = lambda P: np.stack([-P[:, 0] * k, (P[:, 1] - y0) * k + M.SOL + .05, -(P[:, 2] - z0) * k], 1); j = lambda n: s.vers(J(n)[None])[0]
        e, c, m, h, g, a = (j('r-' + n) for n in ('shoulder', 'elbow', 'hand', 'upper-leg', 'knee', 'ankle')); taille = (j('spine-4') + j('spine-3')) / 2; cou, crane = j('neck'), j('head'); s.pivot_cou = cou + (crane - cou) * .40
        # poids : la taille et le cou plient sur une petite hauteur, le reste comme le vrai corps
        X = s.vers(W); up = pas(X[:, 1], taille[1] - .22, taille[1] + .22); ax = crane - cou; t = pas((X - cou) @ ax / (ax @ ax), -.05, .95); Q = np.zeros((len(X), 15)); Q[:, RANG['LowerTorso']] = p['tronc'] * (1 - up); Q[:, RANG['UpperTorso']] = p['tronc'] * up + p['cou'] * (1 - t); Q[:, RANG['Head']] = p['tete'] + p['cou'] * t
        for n in M.OS[3:]: Q[:, RANG[n]] = p[n]
        s.Q = Q / Q.sum(1, keepdims=True)
        # pose : avant-bras dans le prolongement du bras, jambes presque droites
        tour = tourner((0, 0, np.radians(ecart))); Ra = tourner_vers(m - c, tour @ (0, -1., 0)); th = np.arctan2(a[0] - h[0], h[1] - a[1]) - np.arctan2(pieds, h[1] - a[1]); Rj = tourner((0, 0, -th)); s.places = {k_: np.eye(4) for k_ in M.OS}; mir = np.diag([-1., 1, 1])
        def autour_(R, o, avant=np.eye(4)): m_ = np.eye(4); m_[:3, :3] = R; m_[:3, 3] = o - R @ o; return avant @ m_
        bras, jambe = autour_(Ra, c), autour_(Rj, h); a2 = (jambe @ (*a, 1))[:3]; pied = np.eye(4); pied[:3, 3] = a2 - a; miroir = lambda T: np.diag([-1., 1, 1, 1]) @ T @ np.diag([-1., 1, 1, 1])
        for n, T in (('LowerArm', bras), ('Hand', bras), ('UpperLeg', jambe), ('LowerLeg', jambe), ('Foot', pied)): s.places['Right' + n] = T; s.places['Left' + n] = miroir(T)
        s.X = s.poser(X, s.Q); m2, g2 = (bras @ (*m, 1))[:3], (jambe @ (*g, 1))[:3]; pendre = lambda x: e + tour.T @ (x - e); z = lambda v: v * (0, 1, 1)
        Y, F = np.concatenate([s.X[:NU], s.Q[:NU]], 1), _BASE[1]; Y, F = catmull(Y, F); s.nu = Y[:, :3]
        s.bras = np.array([e, c, m2]); s.Fnu, s.Unu, s.Wnu = F, couper_uv(_BASE[2]), np.clip(Y[:, 3:], 0, 1); s.nue = Forme(Lisse(s.nu, _normales(s.nu, F)))
        j_ = (s.Wnu[:, RANG['RightLowerLeg']] > .5) & (np.abs(s.nu[:, 0]) > .02); a_ = s.nu[j_]; ys = np.linspace(a_[:, 1].min(), a_[:, 1].max(), 14); cs = np.array([a_[np.abs(a_[:, 1] - y) < .07][:, [0, 2]].mean(0) for y in ys]); s.axe_jambe = lambda y: np.stack([np.interp(y, ys, cs[:, 0]), np.interp(y, ys, cs[:, 1])], -1)
        s.O = OssatureHumaine(Y[:, :3], np.clip(Y[:, 3:], 0, 1), echelle=echelle, main=main, arme=arme, ecart=ecart, bassin=z(j('pelvis')), taille=z(taille), cou=z(s.pivot_cou), epaule=e, coude=pendre(c), poignet=pendre(m2), hanche=h, genou=g2, cheville=a2)

    def poser(s, X, Q):
        """Points de la pose d'origine -> pose modelee."""
        T = np.array([s.places[k][:3] for k in M.OS]); m = np.tensordot(Q, T, 1); return np.einsum('nij,nj->ni', m[:, :, :3], X) + m[:, :, 3]

    def le_long(s, P):
        """Place le long du bras droit : 0 a l'epaule, 1 au coude, 2 au poignet (P du cote droit)."""
        a, b, m = s.bras; u, v = (P - a) @ (b - a) / ((b - a) @ (b - a)), (P - b) @ (m - b) / ((m - b) @ (m - b)); return np.where(u < 1, u, 1 + np.maximum(v, 0))

    def tete(s, **k):
        """Le visage de ce corps (les memes outils que naturel.Naturel), a sa place."""
        e = s.k / ECH; o = s.W[GROUPES['helper-l-eye']], s.W[GROUPES['helper-r-eye']]; return NT.Naturel(W=s.W, e=e, vers_corps=s.vers, cou=None, **k)


def _double(X, F, N, v, pres=.05):
    """Ces points du bord ont-ils un autre pan du meme tissu juste dessus ou juste dessous ? (patte de boutonnage)"""
    from scipy.sparse import coo_matrix
    m = len(X); i = np.concatenate([F, np.roll(F, 1, 1), np.roll(F, 2, 1), np.roll(F, 3, 1)]).reshape(-1); j = np.tile(F.reshape(-1), 4); A = (coo_matrix((np.ones(len(i)), (i, j)), (m, m)).tocsr() > 0).astype(np.int8); B = ((A[v] @ A) @ A).tolil(); voisins_ = cKDTree(X).query_ball_point(X[v], pres); return np.array([any((N[q] @ N[p] > .3) and q not in s for q in l) for p, l, s in zip(v, voisins_, map(set, B.rows))])


def ourler(Y, F, U, large, ep):
    """Replie le bord des tissus vers l'interieur : on voit leur epaisseur, jamais un trou. Y = points et colonnes en plus."""
    if not large: return Y, F, U
    X = Y[:, :3]; m = len(X); E = np.stack([F, np.roll(F, -1, 1)], 2).reshape(-1, 2); UE = np.stack([U, np.roll(U, -1, 1)], 2).reshape(-1, 2, 2); S_ = np.sort(E, 1); _, inv, nb = np.unique(S_[:, 0].astype(np.int64) * m + S_[:, 1], return_inverse=True, return_counts=True); b = nb[inv] == 1; E, UE = E[b], UE[b]
    c = np.cross(X[F[:, 2]] - X[F[:, 0]], X[F[:, 3]] - X[F[:, 1]]); N = np.zeros((m, 3)); [np.add.at(N, F[:, i], c) for i in range(4)]; N = unite(N); d = np.zeros((m, 3)); t = np.cross(X[E[:, 1]] - X[E[:, 0]], N[E[:, 0]]); np.add.at(d, E[:, 0], t); np.add.at(d, E[:, 1], t); d = unite(d + 1e-12)
    v = np.unique(E); r = np.full(m, -1); r[v] = np.arange(len(v)); k = len(v); g = np.where(_double(X, F, N, v), .10, 1.)[:, None]; ep, large = ep * g, large * g; a = Y[v].copy(); a[:, :3] = X[v] + d[v] * ep * .4 - N[v] * ep * .5; b1 = Y[v].copy(); b1[:, :3] = X[v] - N[v] * ep; b2 = Y[v].copy(); b2[:, :3] = X[v] - N[v] * ep * 1.15 - d[v] * large
    i0, i1 = E[:, 0], E[:, 1]; n0, n1 = r[i0] + m, r[i1] + m; G = [np.stack([i1, i0, n0, n1], 1), np.stack([n1, n0, n0 + k, n1 + k], 1), np.stack([n1 + k, n0 + k, n0 + 2 * k, n1 + 2 * k], 1)]; u = np.stack([UE[:, 1], UE[:, 0], UE[:, 0], UE[:, 1]], 1)
    return np.concatenate([Y, a, b1, b2]), np.concatenate([F, *G]), np.concatenate([U, u, u, u])


class Lisse:
    """Distance signee a un maillage fin ; les voisins de l'autre face d'un tissu ne comptent pas."""
    def __init__(s, V, N): s.V, s.N, s.arbre = V, N, cKDTree(V)
    def __call__(s, P):
        d, i = s.arbre.query(P, k=9, workers=-1); r = d[:, -1:] ** 2 + 1e-9; n = s.N[i]; w = (np.exp(-3.2 * (d * d - d[:, :1] ** 2) / (r - d[:, :1] ** 2 * .98)) * np.clip(1 - d * d / r, 0, 1) + 1e-9) * ((n * n[:, :1]).sum(2) > .15); v = np.einsum('ijk,ijk->ij', P[:, None] - s.V[i], n); f = (w * v).sum(1) / w.sum(1); loin = d[:, 0] > .05; return np.where(loin, np.sign(f) * d[:, 0], f)


def _image(nom, mode, taille=2048):
    im = H.image(nom, mode); return np.asarray(im if im.size[0] == taille else im.resize((taille, taille), Image.LANCZOS), np.float32) / 255


def lire(im, uv): y, x = (1 - uv[:, 1]) * im.shape[0] - .5, uv[:, 0] * im.shape[1] - .5; f = lambda a: map_coordinates(a, [y, x], order=1, mode='nearest').astype(float); return f(im) if im.ndim == 2 else np.stack([f(im[:, :, c]) for c in range(im.shape[2])], 1)


class Etoffe:
    """Ce que les images d'un habit disent de son tissu : relief des plis, coutures, usure."""
    def __init__(s, nom):
        d = _image(f'habits/{nom}_couleur', 'RGBA'); l = d[:, :, :3].mean(2); plein = (d[:, :, 3] > .5) & (d[:, :, :3].max(2) > .03); g = lambda a, k: gaussian_filter(a.astype(np.float32), k); s.detail = np.where(plein, np.clip(l / np.maximum(g(l * plein, 48) / np.maximum(g(plein, 48), 1e-3), .02), .4, 1.7), 1).astype(np.float32); s.couleur = d
        n = _image(f'habits/{nom}_relief', 'RGB') * 2 - 1; z = np.maximum(n[:, :, 2], .25); s.a, s.b = n[:, :, 0] / z, n[:, :, 1] / z; bad = (np.abs(s.a) + np.abs(s.b)) > 2.4; s.a[bad] = 0; s.b[bad] = 0
        def courbe_(k): c = gaussian_filter(s.a, k, order=(0, 1)) - gaussian_filter(s.b, k, order=(1, 0)); return (c / max(np.percentile(np.abs(c[plein]), 97), 1e-6)).astype(np.float32)
        s.fin, s.large = courbe_(2.5), courbe_(9.)


class Toile:
    """Un maillage fin et ouvert, avec sa place dans une image : distance signee, poids des os, et « couvre » (ce qu'il cache vraiment : jamais ce qui sort par ses ouvertures)."""
    def tendre(s, Y, F, U, fin):
        for _ in range(fin): Y, F = catmull(Y, F); U = couper_uv(U)
        s.V, s.W = Y[:, :3], np.clip(Y[:, 3:], 0, 1); s.F = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); s.tuv = np.concatenate([U[:, [0, 1, 2]], U[:, [0, 2, 3]]]); s.N = NT.normales(s.V, s.F); T = s.V[s.F]; s.arbre_t = cKDTree(T.mean(1))
        e1, e2, d1, d2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0], s.tuv[:, 1] - s.tuv[:, 0], s.tuv[:, 2] - s.tuv[:, 0]; det = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]; det = np.where(np.abs(det) < 1e-12, 1e-12, det)[:, None]; s.T, s.B_ = unite((e1 * d2[:, 1:] - e2 * d1[:, 1:]) / det + 1e-12), unite((e2 * d1[:, :1] - e1 * d2[:, :1]) / det + 1e-12)
        s.lisse = Lisse(s.V, s.N); s.forme = Forme(s.lisse); s.forme.maille = (s.V, s.F, s.N); a = cKDTree(s.V); s.forme.couvre = couvrir(s.V, s.F, s.lisse)
        def poids(P): e, i = a.query(P, 6, workers=-1); w = np.exp(-((e - e[:, :1]) / .03) ** 2); w /= w.sum(1, keepdims=True); return peau.resserrer((s.W[i] * w[..., None]).sum(1))
        s.forme.poids = poids

    def triangle(s, P): _, i = s.arbre_t.query(P, k=8, workers=-1); T = s.V[s.F]; return _triangle(P.astype(float), T[:, 0], T[:, 1], T[:, 2], i.astype(np.int64))
    def uv(s, P): t, w = une_fois(('h', id(s)), P, s.triangle); return (s.tuv[t] * w[:, :, None]).sum(1)


def bords(F):
    """Points du bord d'un maillage ouvert."""
    E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1).astype(np.int64); m = E.max() + 1; k, n = np.unique(E[:, 0] * m + E[:, 1], return_counts=True); k = k[n == 1]; return np.unique(np.r_[k // m, k % m])


def couvrir(V, F, lisse, marge=.05):
    """Distance signee, mais toujours positive la ou le point le plus proche est au bord d'une ouverture."""
    b = bords(F); arbre = cKDTree(V)
    if not len(b): return Forme(lisse)
    pres = cKDTree(V[b]).query(V, workers=-1)[0] < marge; return Forme(lambda P: np.where(pres[arbre.query(P, workers=-1)[1]], 1., lisse(P)))


def rentrer(forme, *habits, sous=.022):
    """La peau ne perce jamais un habit : elle passe dessous, sauf pres de ses ouvertures."""
    V, F, NV = forme.maille; V = V.copy()
    for h in habits:
        b = cKDTree(h.V[bords(h.F)]); d, i = h.lisse.arbre.query(V, workers=-1); e = h.lisse(V); k = (d < .09) & (e > -sous) & (e < .07) & ((h.N[i] * NV).sum(1) > .15); w = pas(b.query(V, workers=-1)[0], .03, .08) * k; V -= h.N[i] * ((e + sous) * w)[:, None]
    forme.maille = (V, F, NT.normales(V, F)); forme.couvre = couvrir(V, F, forme.f); return forme


class Nu(Toile):
    """Un morceau de vraie peau (bras...) : garde(C, W) choisit les faces du corps."""
    def __init__(s, c, garde): k = garde(c.nu[c.Fnu].mean(1), c.Wnu[c.Fnu].mean(1)); v, inv = np.unique(c.Fnu[k], return_inverse=True); s.tendre(np.concatenate([c.nu[v], c.Wnu[v]], 1), inv.reshape(-1, 4), c.Unu[k], 1)

    def peindre(s, peau_, ton=(1, 1, 1), vif=.92, extra=None):
        def f(p):
            X = NT.lire_image(NT.image_peau(peau_), s.uv(p.P)); m = X.mean(1, keepdims=True); X = np.clip((m + (X - m) * vif) * np.array(ton), 0, 1); X = X * (1 - (1 - pas(p.L, .02, .75))[:, None] * np.array([.10, .17, .20])); return (extra(p, X) if extra else X), {'ombre': .25, 'creux': .45, 'arete': .0}
        return f


_etoffes = {}
class Habit(Toile):
    """Un vetement : nom = son dossier ; choix(bas, haut, nombre de faces) = garde un morceau (boite en decimetres) ; image(u, v) = garde une part de l'image ; garde(C, W) = garde des faces selon leur place et leurs os ;
    ourlet = (largeur, epaisseur) du bord replie ; retouche(X, N) = place finale ; gonfle = plus large."""
    def __init__(s, corps, nom, choix=None, image=None, fin=1, ourlet=(.05, .014), retouche=None, gonfle=0., garde=None):
        h = H.Pose('habits/' + nom, corps.W); X, I, K, F, U = h.P, h.I, h.K, h.F, h.U; Q = np.clip((corps.Q[I] * K[:, :, None]).sum(1), 0, None); Q /= Q.sum(1, keepdims=True); c = _morceaux(F, len(X))
        if choix: ok = [k for k in np.unique(c[F[:, 0]]) if choix(X[c == k].min(0), X[c == k].max(0), (c[F[:, 0]] == k).sum())]; q = np.isin(c[F[:, 0]], ok); F, U = F[q], U[q]
        if image: q = image(*U.mean(1).T); F, U = F[q], U[q]
        Y = corps.poser(corps.vers(X), Q); v = np.unique(F); n = _normales(Y, F)
        if gonfle: Y = Y + n * (gonfle(Y)[:, None] if callable(gonfle) else gonfle)
        if retouche: Y[v] = retouche(Y[v], n[v])
        if garde: q = garde(Y[F].mean(1), Q[F].mean(1)); F, U = F[q], U[q]
        v, inv = np.unique(F, return_inverse=True); F = inv.reshape(-1, 4); s.tendre(*ourler(np.concatenate([Y[v], Q[v]], 1), F, U, *ourlet), fin)
        if nom not in _etoffes: _etoffes[nom] = Etoffe(nom)
        s.etoffe_ = _etoffes[nom]

    def relever(s, p, force=1.):
        """Donne au point peint les plis de l'image : normale, aretes, creux."""
        e = s.etoffe_; t, w = une_fois(('h', id(s)), p.P, s.triangle); uv = s.uv(p.P); a, b = lire(e.a, uv) * force, lire(e.b, uv) * force; N, c = p.fin; n = unite(N + s.T[t] * a[:, None] * .75 + s.B_[t] * b[:, None] * .75); f = lire(e.fin, uv) * force; g = lire(e.large, uv) * force; r = p.rond
        p._memo['fin'] = (n, c * .45 + .11 * f); p._memo['rond'] = r * .55 + .17 * g; p._memo.pop('D', None); return uv

    def tissu(s, p, couleur, detail=.8, force=1., grain=.05, use=.35):
        uv = s.relever(p, force); return tissu(p, couleur, grain, use=use) * (1 + detail * np.clip(lire(s.etoffe_.detail, uv) - 1, -.30, .25))[:, None], {'arete': .5, 'creux': .55}


def _normales(X, F): c = np.cross(X[F[:, 2]] - X[F[:, 0]], X[F[:, 3]] - X[F[:, 1]]); N = np.zeros_like(X); [np.add.at(N, F[:, i], c) for i in range(4)]; return unite(N + 1e-12)
def _morceaux(F, n): E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]]]); return connected_components(coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (n, n)), directed=False)[1]
