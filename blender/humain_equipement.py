"""La garde-robe : ce qui se pose sur un vrai corps habille (humain_corps.py). Sangles, ceintures, gilets et poches s'appuient sur une « toile tendue » par-dessus les
vetements ; bottes et guetres suivent la vraie jambe ; coiffes et foulards suivent la tete et le cou. Chaque outil rend des Piece deja peintes."""
from humain_corps import *
from personnages import Piece, SOL
from skimage.measure import marching_cubes
from scipy.ndimage import spline_filter


# ---------------------------------------------------------------- toile tendue
class Tendue:
    """Surface tendue par-dessus des formes : elle saute les plis et les creux plus etroits que 2r. C'est la qu'une sangle ou un gilet s'appuie vraiment."""
    def __init__(s, formes, lo, hi, r=.11, pas_=.032):
        s.lo, s.hi, s.pas = np.array(lo, float), np.array(hi, float), pas_; ax = [np.arange(s.lo[i], s.hi[i] + pas_, pas_) for i in range(3)]; s.hi = np.array([a[-1] for a in ax]); G = np.stack(np.meshgrid(*ax, indexing='ij'), -1); sh = G.shape[:3]; G = G.reshape(-1, 3)
        d = np.minimum.reduce([f(G) for f in formes]).reshape(sh); V = marching_cubes(d, r)[0] * pas_ + s.lo; e = cKDTree(V).query(G, workers=-1)[0].reshape(sh); s.g = spline_filter(gaussian_filter(np.where(d < r, r - e, r + e), .9), 3); s.forme = Forme(s._en)
    def _en(s, P): C = np.clip(P, s.lo, s.hi); return map_coordinates(s.g, ((C - s.lo) / s.pas).T, order=3, mode='nearest', prefilter=False) + np.linalg.norm(P - C, axis=1)


def sans_bras(c, t0=.08):
    """La place des bras : au-dela de l'epaule et au-dessus d'une ligne qui part de l'aisselle. Ni gilet ni sangle n'y va."""
    a, b, _ = c.bras; u = unite(b - a); p, v = a + (-.10, -.345, 0), np.array([.917, .399, 0]); return Forme(lambda P: np.maximum(t0 - (P - a) @ u, -(P - p) @ v)).double()


def tronc(c, *habits, r=.11):
    """Le buste habille, tendu d'un trait : sans les bras, la tete ni les jambes. Gilets, sangles et poches s'y posent."""
    b, y = sans_bras(c), c.O.points['cou'][1] - .06; coupe = champ(lambda P: np.maximum.reduce([P[:, 1] - y, -.60 - P[:, 1], np.abs(P[:, 0]) - .72]))
    return Tendue([f.creuse(b, .01).taille(coupe, .01) for f in (c.nue, *[h.forme for h in habits])], (-.98, -.84, -.84), (.98, y + .20, .84), r).forme


def epaule_haut(c, T, x=.285): return poser_sur(T, (x, .92, c.bras[0][2]), (0, 1, 0))[0][1]   # la hauteur du dessus de l'epaule, pres du cou


def jambe(c, *habits, r=.08): droite = champ(lambda P: np.maximum(.055 - P[:, 0], P[:, 0] - .72)); return Tendue([f.taille(droite, .01) for f in (c.nue, *[h.forme for h in habits])], (-.20, SOL + .1, -.60), (.98, -.02, .60), r, .028).forme


def cale(f, x, y, avant=True): return poser_sur(f, (x, y, 0), (0, 0, -1 if avant else 1))   # la surface, vue de face ou de dos


# ---------------------------------------------------------------- pantalon dans la botte, manches retroussees
def mollet(c, haut):
    """Le plus petit rayon de la jambe nue a cette hauteur."""
    V = c.nu; q = (np.abs(V[:, 1] - haut + .04) < .05) & (V[:, 0] > 0); a = c.axe_jambe(V[q, 1]); return np.percentile(np.hypot(V[q, 0] - a[:, 0], V[q, 2] - a[:, 1]), 4)


def bas_rentre(c, haut, bouffe=.034):
    """Retouche d'un pantalon : au-dessus de haut il bouffe un peu, dessous il entre dans la botte."""
    rayon = mollet(c, haut) * .93
    def f(X, N):
        a = c.axe_jambe(X[:, 1]); x = np.abs(X[:, 0]); d = np.stack([x - a[:, 0], X[:, 2] - a[:, 1]], 1); r = np.linalg.norm(d, axis=1); y = X[:, 1]; t = pas(haut + .13 - y, 0, .12); m = np.minimum(r, rayon); r2 = (r + bouffe * np.exp(-((y - haut - .15) / .085) ** 2) * (r > .08)) * (1 - t) + m * t
        k = r2 / np.maximum(r, 1e-6); return np.stack([np.sign(X[:, 0]) * (a[:, 0] + d[:, 0] * k), y, a[:, 1] + d[:, 1] * k], 1)
    return f


def sous(haut): return lambda C, W: C[:, 1] > haut - .11   # la partie du pantalon cachee dans la botte n'existe pas


BRAS_R = [RANG[a + b] for a in ('Right', 'Left') for b in ('UpperArm', 'LowerArm', 'Hand')]
def manche_a(c, t): return lambda C, W: (W[:, BRAS_R].sum(1) < .5) | (c.le_long(C * np.where(C[:, :1] < 0, (-1, 1, 1), (1, 1, 1))) < t)   # manche coupee a la place t du bras


def peau_bras(c, de): return lambda C, W: (W[:, BRAS_R].sum(1) > .5) & (c.le_long(C * np.where(C[:, :1] < 0, (-1, 1, 1), (1, 1, 1))) > de) & (c.le_long(C * np.where(C[:, :1] < 0, (-1, 1, 1), (1, 1, 1))) < 2.10)


def autour_bras(c, P, t):
    """Distance a l'axe du bras droit, et place le long, pour un revers ou un brassard."""
    a, b, m = c.bras; u = unite((b - a) if t < 1 else (m - b)); o = a if t < 1 else b; Q = P - o; h = Q @ u; return np.linalg.norm(Q - h[:, None] * u, axis=1), h - (t if t < 1 else t - 1) * np.linalg.norm((b - a) if t < 1 else (m - b))


def revers(c, manche, t, demi=.062, epais=.026, couleur='veste'):
    """Le revers d'une manche roulee, en deux tours."""
    a, b, m = c.bras; T = Tendue([manche.forme], *_boite_bras(c, t), r=.05, pas_=.02).forme
    def f(P): r, h = autour_bras(c, P, t); return np.maximum(np.maximum(T(P) - epais - .010 * (h > 0), -(T(P) + .03)), np.abs(h) - demi)
    f = Forme(lambda P: -fondre(-T(P) + epais + .010 * pas(autour_bras(c, P, t)[1], -.006, .006), demi - np.abs(autour_bras(c, P, t)[1]), .022)).taille(champ(lambda P: autour_bras(c, P, t)[0] - .34), .01)
    def peindre(p): h = autour_bras(c, p.P * np.where(p.P[:, :1] < 0, (-1, 1, 1), (1, 1, 1)), t)[1]; X = tissu(p, couleur, .05, use=.3) * 1.05; X = fonce(X, .40 * trait(h - .002, .008)); return couture(X, h - demi + .020, p.P[:, 2] * 1.3, np.clip(X * 1.4 + .05, 0, 1), .006, .040, .4)
    return Piece('revers', f, peindre, .020, double=True, corps=True, sans=() if t > 1 else ('LowerArm',))


def _boite_bras(c, t): a, b, m = c.bras; o = a + (b - a) * t if t < 1 else b + (m - b) * (t - 1); return o - .36, o + .36


def brassard(c, manche, t, demi=.10, epais=.020, couleur='blanc', signe=None, cote=1):
    """Un brassard sur le haut du bras (cote = 1 a droite, -1 a gauche) ; signe(x, y) = distance au dessin."""
    T = Tendue([manche.forme], *_boite_bras(c, t), r=.05, pas_=.02).forme; f = Forme(lambda P: -fondre(-T(P) + epais, demi - np.abs(autour_bras(c, P, t)[1]), .018)).taille(champ(lambda P: autour_bras(c, P, t)[0] - .34), .01); a, b, m = c.bras; u = unite(b - a); o = a + (b - a) * t; lat = unite(np.cross(u, (0, 0, 1)))
    def peindre(p):
        Q = (p.P * (cote, 1, 1) - o); h = Q @ u; an = np.arctan2(Q[:, 2], Q @ -lat if (Q @ -lat).mean() > 0 else Q @ lat); X = tissu(p, couleur, .05); X = couture(X, np.abs(h) - demi + .020, an * .2, np.clip(X * .7, 0, 1), .006, .040, .5)
        if signe: d = signe(an * .20 / .075, -h / .075) * .075; X = vers(X, p.uni('equipe'), .95 * pas(-d, -.004, .004) * (np.abs(an) < 1.2))
        return X
    return Piece('brassard', f if cote > 0 else f.miroir(), peindre, .018, cote and None, detail=1.2)


# ---------------------------------------------------------------- ceinture, bretelles, gilet, poches
def ceinture(T, y, demi=.074, epais=.040, couleur='cuir', boucle_='laiton', trous=True):
    f = bande(T, y, demi, epais, .016); q, n = cale(T, 0, y); b = boucle(q + n * (epais + .004), axes(n), (demi * 1.10, demi * .92), .015)
    def peindre(p):
        x, h = p.P[:, 0], p.P[:, 1] - y; X = cuir(p, couleur, .7) if couleur.startswith('cuir') else tissu(p, couleur, .07, use=.5); X = couture(X, np.abs(h) - demi + .022, np.arctan2(x, -p.P[:, 2]) * .45, p.c['fil'], .006, .040, .45)
        if trous: t = np.hypot((np.abs(x) - .12) % .07 - .035, h) - .009; X = fonce(X, .7 * pas(-t, 0, .006) * (p.P[:, 2] < 0) * (np.abs(x) < .34))
        return X
    return [Piece('ceinture', f, peindre, .022, place=1.2, corps=True), Piece('boucle', b, lambda p: metal(p, boucle_, use=.7), .012, True, detail=1.5)]


def bretelles(T, y, couleur='toile', demi=.050, epais=.026, avant=((0., .20), (.75, .285), (1.3, .33)), dos=((0., .10), (.60, .22), (1.3, .33)), bouts=True):
    """Deux sangles de la ceinture aux epaules, rapprochees dans le dos ; passants de metal devant."""
    a, d = np.array(avant), np.array(dos)
    def place(P): t = pas(P[:, 2], -.08, .14); h = P[:, 1] - y; return (1 - t) * np.interp(h, a[:, 0], a[:, 1]) + t * np.interp(h, d[:, 0], d[:, 1])
    f = T.grossi(epais).taille(champ(lambda P: np.abs(np.abs(P[:, 0]) - place(P)) - demi), .010).taille(champ(lambda P: y + .02 - P[:, 1]), .02).creuse(T.grossi(-.03), .005)
    def peindre(p): e = np.abs(np.abs(p.P[:, 0]) - place(p.P)); X = tissu(p, couleur, .08, use=.55) if not couleur.startswith('cuir') else cuir(p, couleur, .7); X = fonce(X, .10 * (np.abs((p.P[:, 1] / .018) % 1 - .5) > .25)); return couture(X, e - demi + .015, p.P[:, 1], np.clip(X * 1.5 + .06, 0, 1), .006, .040, .5)
    l = [Piece('bretelles', f, peindre, .020)]
    if bouts: q, n = cale(T, float(np.interp(.38, a[:, 0], a[:, 1])), y + .38); l.append(Piece('passants', boucle(q + n * (epais + .004), axes(n), (demi * 1.35, .036), .010), lambda p: metal(p, 'laiton'), .009, 'UpperTorso', True, detail=1.6))
    return l


def emmanchure(c, dedans=.10):
    """Le trou du bras dans un gilet : droit le long de l'epaule, arrondi sous l'aisselle."""
    a = c.bras[0]; p, v = a + (-.10, -.345, 0), np.array([.917, .399, 0]); return Forme(lambda P: -fondre(np.abs(P[:, 0]) - a[0] + dedans, (P * np.where(P[:, :1] < 0, (-1, 1, 1), (1, 1, 1)) - p) @ v, .10))


def gilet(c, T, y0, epais=.055, ouvert=0., cou=(.285, .10), couleur='gilet', bord='gilet_noir', piqure=None, emman=.10, haut_dos=None, grave=None, poids_=1.):
    """Gilet pose sur la chemise, du bas y0 aux epaules : emmanchures, encolure en V, ouverture devant (largeur) ; piqure(p) = distance aux lignes de couture, creusees."""
    base = c.O.points['cou']; col = lambda P: np.hypot(P[:, 0], (P[:, 2] - base[2] - .02) * 1.05) - cou[0] - np.clip(P[:, 1] - 1.25, 0, 1) * .4; v = lambda P: np.where(P[:, 2] < base[2], np.abs(P[:, 0]) * .80 - (P[:, 1] - (1.02 - cou[1])) * .55, 9.)
    f = T.grossi(epais).creuse(T.grossi(-.02), .012).taille(champ(lambda P: y0 - P[:, 1]), .022).creuse(emmanchure(c, emman), .025).creuse(champ(lambda P: np.minimum(col(P) + 9 * (P[:, 1] < .9), v(P))), .025)
    if ouvert: f = f.creuse(champ(lambda P: np.where(P[:, 2] < 0, np.abs(P[:, 0]) - ouvert, 9.)), .020)
    trou = emmanchure(c, emman)
    def peindre(p):
        P = p.P; X = tissu(p, couleur, .06, use=.35); d = np.minimum.reduce([P[:, 1] - y0, trou(P), np.where(P[:, 1] > .9, col(P), 9), v(P), np.where(P[:, 2] < 0, np.abs(P[:, 0]) - ouvert, 9) if ouvert else 9 + 0 * P[:, 0]]); X = np.where((d < .040)[:, None], tissu(p, bord, .05, use=.45), X); X = fonce(X, .35 * trait(d - .042, .007))
        if piqure: l = piqure(P); X = fonce(X, .38 * trait(l, .010)); X = couture(X, l + .0, P[:, 0] + P[:, 1], np.clip(X * 1.5, 0, 1), .005, .036, .35)
        return X, {'creux': 1.1}
    return Piece('gilet', f, peindre, .024, place=1.3, corps=True, sans=('UpperArm', 'LowerArm'), grave=grave)


def poche(T, x, y, demi=(.11, .12, .042), avant=True, couleur='toile', os=True, double=True, depuis=None, vers_=None, bouton='laiton', sale=.3, **k):
    p = Poche(T, depuis or (x, y, 0), vers_ or (.10 if x > .2 else 0, 0, -1 if avant else 1), demi, **k); return Piece('poche', p.forme, peindre_poche(p, couleur, couleur, bouton, sale=sale), .018, os, double, detail=1.1)


def normale(f, P, e=1e-3):
    """La normale d'une forme, calculee sur place : a utiliser a l'interieur d'une autre forme (Forme.pente y attendrait sans fin)."""
    k = np.array([(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)], float); return unite(sum(f.f(P + e * d)[:, None] * d for d in k))


def bandouliere(T, o, n, demi=.062, epais=.022, sangle=True, cartouches=True, couleur='cuir', haut=None, pas_=.052, nom='bande'):
    """Bande de cartouches (ou simple sangle) en travers du torse, dans le plan passant par o et de travers n ; elle fait le tour du corps."""
    o, n = np.array(o, float), unite(n); u = unite(np.cross(n, (0, 0, 1.))); w = np.cross(n, u); th = np.linspace(-pi, pi, 181); q = np.array([poser_sur(T, o, np.cos(a) * u + np.sin(a) * w)[0] for a in th]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    def lieu(P): Q = P - o; a = np.arctan2(Q @ w, Q @ u); return Q @ n / np.sqrt(np.clip(1 - (normale(T, P) @ n) ** 2, .16, 1)), np.interp(a, th, l)
    k = round(l[-1] / pas_); pas2 = l[-1] / k; ok = (lambda P: P[:, 1] - haut) if haut is not None else None
    if not cartouches:
        f = T.grossi(epais).taille(champ(lambda P: (np.abs(lieu(P)[0]) - demi) * .6), .008).creuse(T.grossi(-.03), .005)
        def peindre(p): h, s_ = lieu(p.P); X = cuir(p, couleur, .6) if couleur.startswith('cuir') else tissu(p, couleur, .08, use=.4); return couture(X, np.abs(h) - demi + .014, s_, np.clip(X * 1.5 + .05, 0, 1), .006, .040, .45), {'arete': .5}
        return [Piece(nom, f, peindre, .018)]
    def bosse(P): h, s_ = lieu(P); v = (s_ / pas2) % 1 * 2 - 1; r = np.interp(h / demi, (-1.05, -.95, .30, .42, .80, 1.05), (.80, 1., 1., .74, .55, .0)); return epais + .034 * np.sqrt(np.clip(r * r - v * v, 0, 1))
    balles = T.grossi(bosse).taille(champ(lambda P: (np.abs(lieu(P)[0]) - demi * 1.04) * .6), .006).creuse(T.grossi(-.02), .005)
    toile_ = T.grossi(epais + .022).taille(champ(lambda P: (np.abs(lieu(P)[0] + demi * .30) - demi * .30) * .6), .008).creuse(T.grossi(-.02), .005)
    def peindre_b(p):
        h, s_ = lieu(p.P); v = (s_ / pas2) % 1 * 2 - 1; X = metal(p, 'laiton', 'E2C680', use=.25) * .92; X = np.where((h > demi * .36)[:, None], metal(p, 'cuivre', 'E9B089', use=.3), X); X = fonce(X, .55 * pas(np.abs(v), .70, 1.) + .35 * trait(h - demi * .36, .006)); return X, {'arete': .4}
    return [Piece(nom, balles, peindre_b, .013, detail=1.3), Piece('attaches', toile_, lambda p: (tissu(p, 'toile_noire', .07), {'arete': .4}), .018, detail=.7)]


def grenade(f, x, y, vers_=None, gros=1., couleur='grenade'):
    """Grenade a main accrochee sur une sangle ou un gilet."""
    q, n = poser_sur(f, (x, y, 0), vers_ or (0, 0, -1)); g = gros; o = q + n * .052 * g; corps = oeuf(o, (.056 * g, .072 * g, .056 * g)); tete = rond(o + (0, .078 * g, 0), (0, 1, 0), .024 * g, .020 * g, .006); cuil = ruban([o + (0, .100 * g, 0) + n * .010, o + (0, .070 * g, 0) + n * .050 * g, o + (0, -.02 * g, 0) + n * .066 * g], .014 * g, .006, (1, 0, 0)); an = tore(o + np.array([.036 * g, .088 * g, 0]), (.3, 0, 1), .020 * g, .0045)
    def peindre(p):
        d = p.P - o; a = np.arctan2(d @ np.cross((0, 1, 0), n), d @ n); X = cuir(p, couleur, .35); e = np.minimum(np.abs(np.mod(a, pi / 4) - pi / 8) * .056, np.abs(np.mod(d[:, 1] + .5, .036 * g) - .018 * g)); c = corps(p.P) < .004; X = fonce(X, .55 * trait(e, .006) * c); return np.where((~c)[:, None], metal(p, 'laiton', use=.5), X), {'arete': .6}
    return Piece('grenade', union(corps, tete, cuil, an), peindre, .011, 'UpperTorso', detail=1.1)


def jumelles(T, y=.56, couleur='noir'):
    """Jumelles pendues au cou."""
    q, n = cale(T, 0, y); o = q + n * .060; tubes = union(*[tube([o + (s_ * .058, .085, .004), o + (s_ * .062, .02, 0), o + (s_ * .066, -.075, -.004)], (.034, .040, .050), 3) for s_ in (1, -1)]); pont = boite(o + (0, .01, 0), (.05, .035, .018), .010); f = union(tubes, pont)
    def peindre(p): X = cuir(p, couleur, .4); h = p.P[:, 1] - o[1]; X = vers(X, p.uni('laiton'), .8 * trait(h + .058, .007) + .8 * trait(h - .070, .006)); return X, {'arete': .7}
    return Piece('jumelles', f, peindre, .013, 'UpperTorso', detail=1.1)


def sacoche(T, x=.60, y=-.32, couleur='toile', signe=None, cote=-1, demi=(.17, .15, .060)):
    """Besace sur la hanche."""
    p = Poche(T, (0, y, 0), (cote, 0, .15), demi, rabat=.40, droit=1., sort=.75, n=(7., 3.6)); fp = peindre_poche(p, couleur, couleur, None, sale=.3)
    def peindre(pt):
        X, k = fp(pt); q = p.ici(pt.P)
        if signe: d = signe(q[:, 0] / .070, (q[:, 1] - .01) / .070) * .070; X = vers(X, pt.uni('equipe'), .95 * pas(-d, -.004, .004) * (q[:, 2] > 0))
        return X, k
    return Piece('sacoche', p.forme, peindre, .018, 'LowerTorso', detail=1.1)


def stethoscope(c, T):
    """Pose autour du cou, le pavillon sur la poitrine."""
    b = c.O.points['cou']; a = [cale(T, x, y) for x, y in ((.17, b[1] - .40), (.13, b[1] - .56), (.05, b[1] - .72), (-.02, b[1] - .88))]; g = [cale(T, x, y) for x, y in ((-.17, b[1] - .40), (-.13, b[1] - .56), (-.05, b[1] - .72))]; nuque = [(.20, b[1] - .20, b[2] - .14), (.24, b[1] - .12, b[2] + .04), (.12, b[1] - .08, b[2] + .24), (-.12, b[1] - .08, b[2] + .24), (-.24, b[1] - .12, b[2] + .04), (-.20, b[1] - .20, b[2] - .14)]
    f = tube([a[3][0] + a[3][1] * .03, *[q + n * .030 for q, n in a[2::-1]], *nuque, *[q + n * .030 for q, n in g]], .015, 6); q, n = a[3]; pav = rond(q + n * .034, n, .046, .018, .008)
    return [Piece('tuyau', f, lambda p: (cuir(p, 'tuyau', .2), {'arete': .5}), .010, sans=('UpperArm',), detail=.9), Piece('pavillon', pav, lambda p: metal(p, 'metal'), .010, 'UpperTorso', detail=1.2)]


def outils(T, x, y, couleur='cuir'):
    """Pochette a outils : une cle et un tournevis depassent."""
    p = Poche(T, (0, y, 0), (x, 0, .62), (.105, .125, .055), rabat=.0, droit=1., sort=.75); R, o = p.R, p.c; cle = union(tube([o + R @ (-.035, .05, 0), o + R @ (-.035, .24, .005)], .015, 2), rond(o + R @ (-.035, .275, .005), R[:, 2], .040, .012, .006, .020)).creuse(boite(o + R @ (-.035, .315, .005), (.014, .030, .03), .003, R), .003); tv = union(tube([o + R @ (.045, .05, 0), o + R @ (.045, .15, .0)], .010, 2), coussin(o + R @ (.045, .205, 0), (.024, .060, .024), 4., R))
    return [Piece('trousse', p.corps, lambda q: (cuir(q, couleur, .7), {'arete': .6}), .018, True), Piece('cle', cle, lambda q: metal(q, 'boucle', use=.6), .010, True), Piece('tournevis', tv, lambda q: (cuir(q, 'equipe', .3), {'arete': .6}), .011, True)]


# ---------------------------------------------------------------- jambes et pieds
class Botte(Brodequin):
    """Botte de combat : le pied du brodequin, la tige sur la vraie jambe jusqu'a « haut »."""
    def __init__(s, c, J, haut=-2.18, epais=.040, long=.80, large=.84, tourne=-7., ourlet_=True):
        super().__init__(c.O, large, long, tige=.16, tourne=tourne); s.haut = haut; tige = J.grossi(epais).taille(champ(lambda P: P[:, 1] - haut), .016).taille(champ(lambda P: SOL + .30 - P[:, 1]), .05); f = s.cuir.fondu(tige, .10)
        if ourlet_: f = f.fondu(J.grossi(epais + .016).taille(champ(lambda P: np.abs(P[:, 1] - haut + .030) - .030), .012), .010)
        s.cuir = f.taille(champ(lambda P: SOL + .06 - P[:, 1]), .02)
    def pieces(s, place=1.2): return [Piece('botte', s.cuir, s.peindre, .022, double=True, coupe=0, place=place, corps=True), Piece('semelle', s.semelle, s.peindre_semelle, .022, double=True, place=.7, detail=.7, coupe=1, corps=True)]


def guetre(c, J, haut=-2.20, epais=.036, couleur='guetre', n=3):
    """Guetre de toile sur la vraie jambe, trois pattes bouclees sur le cote."""
    k = c.O.points['cheville']; bas = lambda P: k[1] - .02 - P[:, 1] + .55 * np.clip(.06 - P[:, 2] + k[2], -.05, .5) - .10; pied = Brodequin(c.O, .92, .92, tige=.16, tourne=-7.).cuir; nue = J.grossi(epais).fondu(pied.grossi(.020), .06)
    f = nue.taille(champ(lambda P: P[:, 1] - haut), .016).taille(champ(bas), .016).fondu(J.grossi(epais + .014).taille(champ(lambda P: np.abs(P[:, 1] - haut + .028) - .026), .012), .010); ys = [haut - .13 - .135 * i for i in range(n)]; q = [poser_sur(nue, (c.axe_jambe(np.array([y]))[0][0], y, c.axe_jambe(np.array([y]))[0][1]), (1, 0, -.18)) for y in ys]
    pattes = union(*[bande(nue, y, .024, .014, .010).taille(champ(lambda P, o=o: o[0] - .15 - P[:, 0]), .01) for (o, _), y in zip(q, ys)]); boucles = union(*[boucle(o + axes(n_ * (1, 0, 1))[:, 2] * .017, axes(n_ * (1, 0, 1)), (.034, .032), .009) for o, n_ in q])
    def peindre(p):
        P = p.P; a = c.axe_jambe(P[:, 1]); an = np.arctan2(np.abs(P[:, 0]) - a[:, 0], -(P[:, 2] - a[:, 1])); X = tissu(p, couleur, .07, use=.4); b = (an - 1.15) * .19; X = fonce(X, .45 * trait(b, .008)); X = couture(X, b - .022, P[:, 1], p.c['fil'], .006, .040, .5); X = couture(X, P[:, 1] - haut + .058, an * .2, p.c['fil'], .006, .040, .45); return poussiere(p, X, .9 * pas(-P[:, 1], 2.30, 2.85), force=.6)
    return [Piece('guetre', f, peindre, .022, double=True, place=1.1, corps=True), Piece('pattes', pattes, lambda p: cuir(p, 'cuir', .6), .016, double=True, detail=.8), Piece('boucles', boucles, lambda p: metal(p, 'laiton'), .010, double=True, detail=.8)]


def genouillere(c, J, couleur='toile_noire', plaque='acier', epais=.030):
    """Genouillere : une coque et deux sangles."""
    g = c.O.points['genou']; a = c.axe_jambe(np.array([g[1]]))[0]; cx = g[0]; contour = polygone([(cx - .125, g[1] + .15), (cx + .125, g[1] + .15), (cx + .155, g[1]), (cx + .115, g[1] - .17), (cx - .115, g[1] - .17), (cx - .155, g[1])], .05, 'xy', -1); base = J.grossi(epais).taille(contour, .03)
    coque = J.grossi(epais + .030).taille(polygone([(cx - .085, g[1] + .10), (cx + .085, g[1] + .10), (cx + .112, g[1]), (cx + .080, g[1] - .115), (cx - .080, g[1] - .115), (cx - .112, g[1])], .04, 'xy', -1), .030)
    sangles = union(*[bande(J, g[1] + y, .026, .014, .010) for y in (.105, -.125)])
    return [Piece('genou', base, lambda p: tissu(p, couleur, .06), .020, double=True, sans=('Foot',)), Piece('coque', coque, lambda p: cuir(p, plaque, .5), .016, double=True, detail=1.1), Piece('sangles', sangles, lambda p: tissu(p, couleur, .06) * .8, .018, double=True, detail=.8)]


def etui(c, J, couleur='cuir', cote=1):
    """Etui de pistolet sur la cuisse, avec sa sangle."""
    h = c.O.points['hanche']; y = h[1] - .52; a = c.axe_jambe(np.array([y]))[0]; q, n = poser_sur(J, (h[0] + .02, y, 0), (1, 0, -.05)); R = axes(unite(n * (1, .2, 1))); corps = coussin(q + n * .045 + R[:, 1] * -.02, (.082, .165, .050), (4., 3.), R); rab = coussin(q + n * .055 + R[:, 1] * .105, (.092, .075, .058), (4., 3.), R); crosse = coussin(q + n * .050 + R[:, 1] * .195 + R[:, 0] * .035, (.040, .070, .028), (4., 3.), R @ rotation(z=-14))
    sangle = bande(J, y - .05, .026, .016, .010); m = lambda f: f if cote > 0 else f.miroir()
    return [Piece('etui', m(corps | rab), lambda p: cuir(p, couleur, .7), .017, True), Piece('crosse', m(crosse), lambda p: cuir(p, 'bois', .4), .012, True), Piece('sangle_etui', m(sangle), lambda p: cuir(p, couleur, .6), .018)]


# ---------------------------------------------------------------- cou, tete
def cheche(c, T, couleur='foulard', gros=.082, haut=.0, pan=True, col=.275):
    """Echarpe roulee deux fois autour du cou, avec ou sans pan sur la poitrine."""
    b = c.O.points['cou']; o = np.array([0, b[1] - .10 + haut, b[2] - .015]); h = unite((0, 1, -.30))
    def anneau(o, h, R, r, plat, n, g):
        f = tore(o, h, R, r, plat)
        def torsade(P): Q = P - o; y = Q @ h; a = np.arctan2(Q[:, 0], -Q[:, 2]); u = np.arctan2(y, np.hypot(Q[:, 0], Q[:, 2]) - R); return .015 * (np.abs(np.sin(a * n + u * 1.6 + .6 * np.sin(a * 2 + g))) ** .7 - .55)
        return f.grossi(torsade)
    f = reunir(.022, anneau(o, h, col, gros, 1.05, 3.5, 1.), anneau(o + (0, -.095, -.035), unite((0, 1, -.42)), col + .045, gros * .92, .95, 2.5, 2.3))
    if pan:
        q = [cale(T, x, y) for x, y in ((-.05, b[1] - .36), (-.075, b[1] - .52), (-.10, b[1] - .70), (-.115, b[1] - .86))]; f = reunir(.03, f, ruban([o + (-.05, -.13, -col - .05), *[x + n * .040 for x, n in q]], (.060, .095, .110, .118, .112), .022, (1, -.1, 0)).grossi(lambda P: .008 * np.sin(P[:, 0] * 46 + 3 * P[:, 1])))
    def peindre(p): return fonce(tissu(p, couleur, .06, use=.25), .30 * pas(-p.rond, .1, .8)), {'creux': 1.1}
    return Piece('foulard', f, peindre, .018, place=1.3, detail=1.2, sans=('UpperArm',))


def _tour(q): return np.arctan2(q[:, 0], -q[:, 2])
def bonnet(t, couleur='laine', epais=.040, bord=(.245, .34), rev=.095):
    """Bonnet de laine a cotes, au bord roule."""
    h = lambda q: q[:, 1] - (bord[0] - bord[1] * (q[:, 2] + .30) * .55 - .02 * np.exp(-((np.abs(q[:, 0]) - .42) / .1) ** 2)); crane = oeuf((0, .235, .075), (.445, .445, .545)); base = t.nue.grossi(epais).fondu(crane, .08); cote = lambda q: .0065 * np.cos(_tour(q) * 34)
    f = base.taille(champ(lambda q: -h(q)), .02).fondu(base.grossi(.022).taille(champ(lambda q: np.abs(h(q) - rev * .5) - rev * .5), .022), .010)
    def peindre(p): q = t.ici(p.P); r = pas(rev - h(q), -.006, .006); X = tissu(p, couleur, .10, use=.2); X = fonce(X, .26 * (.5 - .5 * np.cos(_tour(q) * 34)) * pas(.60 - q[:, 1], -.1, .15)); X = fonce(X, .40 * trait(h(q) - rev, .008)); return X * (1 - .10 * r)[:, None], {'creux': 1.}
    return Piece('bonnet', t.poser(f), peindre, .016, 'Head', place=1.8, detail=1.3, corps=True, grave=lambda P: cote(t.ici(P)))


def casquette(t, couleur='veste', visiere='veste_noire', signe=True, arriere=False, militaire=False):
    """Casquette a visiere (arriere = portee a l'envers) ; militaire = calotte droite et plate de soldat."""
    s = -1. if arriere else 1.; bord = .225; crane = t.nue.grossi(.026).fondu(oeuf((0, .27, .06), (.445, .385 if not militaire else .33, .535)), .06)
    if militaire: crane = crane.fondu(fuseau([(.22, 0, .055, .455, .520, .500, 2.1), (.40, 0, .055, .462, .530, .500, 2.15), (.525, 0, .06, .455, .515, .490, 2.2)], .05), .03)
    h = lambda q: q[:, 1] - bord + .10 * (q[:, 2] * s + .1); calotte = crane.taille(champ(lambda q: -h(q)), .014); bandeau = crane.grossi(.010).taille(champ(lambda q: np.abs(h(q) - .040) - .038), .010)
    def vis(q): z = -q[:, 2] * s; x = q[:, 0]; y0 = bord - .012 - .34 * (z - .46) - .55 * x * x; out = (np.hypot(x / .345, np.maximum(z - .36, 0) / .40) - 1) * .33; return np.maximum(np.abs(q[:, 1] - y0) - .022, np.maximum(out, .36 - z))
    v = Forme(vis).grossi(.004); f = calotte.fondu(bandeau, .006)
    def peindre(p):
        q = t.ici(p.P); a = _tour(q); X = tissu(p, couleur, .06, use=.4); c = np.minimum.reduce([np.abs(np.mod(a + pi / 3 * .5, pi / 3) - pi / 3 * .5) * np.hypot(q[:, 0], q[:, 2])]); X = fonce(X, .30 * trait(c, .008) * (h(q) > .085) * (not militaire)); X = couture(X, np.where(h(q) > .085, c - .018, 9), q[:, 1] + a * .1, np.clip(X * 1.5 + .05, 0, 1), .005, .034, .4)
        X = fonce(X, .35 * trait(h(q) - .080, .008)); X = couture(X, h(q) - .018, a * .5, np.clip(X * 1.5 + .05, 0, 1), .005, .034, .4)
        if signe: d = (signe if callable(signe) else embleme(p))(q[:, 0] / .085 * (1 if not arriere else -1), (q[:, 1] - .345) / .085) * .085; X = vers(X, 'F1ECDD', .94 * pas(-d, -.004, .004) * (q[:, 2] * s < 0))
        return X
    def peindre_v(p): q = t.ici(p.P); z = -q[:, 2] * s; X = tissu(p, visiere, .05, use=.5); e = (1 - np.hypot(q[:, 0] / .345, np.maximum(z - .36, 0) / .40)) * .33; return couture(X, np.minimum(np.abs(e - .03), np.abs(e - .07)), q[:, 0], np.clip(X * 1.5 + .05, 0, 1), .005, .034, .45)
    return [Piece('casquette', t.poser(f), peindre, .016, 'Head', place=1.8, detail=1.3, corps=True), Piece('visiere', t.poser(v), peindre_v, .010, 'Head', place=1.4, detail=1.2)]


def bandana(t, couleur='bandana', bord=.215, haut=.115):
    """Bandeau de tissu noue derriere la tete."""
    h = lambda q: q[:, 1] - bord + .16 * (q[:, 2] + .1); pli = lambda q: .006 * np.sin(h(q) * 95 + 2.2 * np.sin(_tour(q) * 3)); b = t.nue.grossi(.020).taille(champ(lambda q: np.abs(h(q) - haut / 2) - haut / 2), .012).grossi(pli); z = poser_sur(t.nue, (0, bord - .055, 0), (0, 0, 1))[0][2] - .490; n = oeuf((0, bord - .055, .515 + z), (.060, .050, .045)); p1 = ruban(np.array([(0, bord - .06, .53), (.05, bord - .17, .585), (.075, bord - .33, .585), (.105, bord - .46, .60)]) + (0, 0, z), (.030, .050, .056, .030), .012, (1, .2, .1)); p2 = ruban(np.array([(0, bord - .06, .53), (-.05, bord - .15, .59), (-.06, bord - .27, .60), (-.095, bord - .37, .60)]) + (0, 0, z), (.030, .048, .052, .028), .012, (1, -.3, .1))
    return Piece('bandana', t.poser(reunir(.015, b, n, p1, p2)), lambda p: (tissu(p, couleur, .06, use=.25), {'creux': 1.2}), .013, 'Head', place=1.6, detail=1.3)


# ---------------------------------------------------------------- dos
def sac(T, y=.42, demi=(.30, .33, .16), couleur='sac', rouleau='laine', courroies='cuir'):
    """Sac de toile au milieu du dos, couverture roulee dessus."""
    a, b, e = demi; q, n = cale(T, 0, y, False); o = np.array([0, y, q[2] + e * .80]); corps = coussin(o, (a, b, e), (5.5, 3.2)); rab = coussin(o + (0, b * .60, .012), (a + .014, b * .42, e + .018), (5.5, 3.2)); cotes = coussin(o + (a + .035, -b * .30, -.01), (.062, b * .48, e * .66), (4., 3.)).double(); f = union(corps, rab, cotes)
    cou = union(corps, rab).grossi(.013).taille(champ(lambda P: np.maximum(np.abs(np.abs(P[:, 0]) - a * .5) - .028, o[2] - e * .7 - P[:, 2])), .008)
    def peindre(p): P = p.P; X = tissu(p, couleur, .07, use=.45); r = rab(P) < .004; X = fonce(X, .10 * ~r); d = np.where(r, P[:, 1] - (o[1] + b * .18) - .024, 9); X = couture(X, d, P[:, 0], p.c['fil'], .006, .040, .5); X = couture(X, np.where(cotes(P) < .004, P[:, 1] - o[1] - b * .10, 9), P[:, 2], p.c['fil'], .006, .040, .5); return poussiere(p, X, .30 * pas(-P[:, 1], -.4, .2))
    l = [Piece('sac', f, peindre, .026, 'UpperTorso', detail=.8), Piece('courroies', cou, lambda p: cuir(p, courroies, .7), .020, 'UpperTorso', detail=.7)]
    if rouleau:
        m = o + (0, b + .10, -.03); L = a + .10; R = revolution([(-L, .02), (-L + .005, .09), (-L + .025, .115), (L - .025, .115), (L - .005, .09), (L, .02)], m, (1, 0, 0), .01).grossi(froisse(5., .012, (1.6, .6, .6))); liens = Forme(lambda P: R(P) - .015).taille(champ(lambda P: np.abs(np.abs(P[:, 0]) - a * .72) - .026), .008)
        def pr(p): q = p.P - m; X = tissu(p, rouleau, .08, use=.3); s_ = np.abs(np.abs(q[:, 0]) - L + .001) < .030; r = np.hypot(q[:, 1], q[:, 2]); return fonce(X, .45 * s_ * trait(((r + .014 * np.arctan2(q[:, 1], q[:, 2]) / pi) / .030) % 1 - .5, .22))
        l += [Piece('rouleau', R, pr, .026, 'UpperTorso', detail=.9), Piece('liens', liens, lambda p: cuir(p, courroies, .7), .020, 'UpperTorso', detail=.7)]
    return l


def radio(T, x=-.30, y=.78, epais=.03):
    r = Poche(T.grossi(epais), (x, y, 0), (0, 0, -1), (.066, .115, .040), rabat=.18, droit=.95, n=(8, 5)); c = r.c; antenne = tube([c + (-.042, .09, .010), c + (-.066, .27, .03), c + (-.092, .48, .06)], (.015, .010, .008)).fondu(boule(c + (-.093, .49, .061), .014), .008); mol = rond(c + (.028, .126, .005), (0, 1, 0), .022, .020, .006)
    def peindre(p):
        q = r.ici(p.P); f = q[:, 2] > .02; X = cuir(p, 'radio', .35); X = fonce(X, .7 * f * (np.abs(q[:, 0]) < .044) * entre(q[:, 1], -.085, -.010, .004) * pas(np.abs((q[:, 1] / .020) % 1 - .5), .22, .30)); e = f * entre(q[:, 0], -.042, .042, .003) * entre(q[:, 1], .016, .054, .003); X = vers(X, 'A9D8A0', .85 * e); return vers(X, p.uni('equipe'), pas(-(np.hypot(q[:, 0] - .030, q[:, 1] - .080) - .012), 0, .004) * f)
    return [Piece('radio', union(r.forme, mol), peindre, .013, 'UpperTorso', place=1.2, detail=1.4), Piece('antenne', antenne, lambda p: cuir(p, 'radio', .3), .008, 'UpperTorso', cachant=False, detail=1.6)]


# ---------------------------------------------------------------- uniforme
def coeur(x, y):
    """Distance à un coeur haut d'environ deux unités, centré."""
    x, y = np.abs(x) * .55, y * .55 + .56; m = .5 * np.maximum(x + y, 0)
    return np.where(x + y > 1, np.hypot(x - .25, y - .75) - 2 ** .5 / 4, np.sqrt(np.minimum(x * x + (y - 1) ** 2, (x - m) ** 2 + (y - m) ** 2)) * np.sign(x - y)) / .55


def camo(a, b, c_, d, ech=2.3, g=0):
    """Camouflage : de grandes taches a bords nets, quatre tons ; il suit le corps bras pendants, donc il est continu sur les manches."""
    def f(p):
        q = p.H * (1, .72, 1) + .07 * (np.stack([bruit(p.H, 9, 2, g=g + k) for k in (31, 37, 41)], 1) - .5); n1, n2, n3 = (bruit(q + o, ech * e, 2, g=g + k) for o, e, k in ((0, 1., 1), (3.1, 1.15, 5), (7.7, 1.5, 9))); X = p.uni(a); X = vers(X, p.uni(b), pas(n1, .515, .530)); X = vers(X, p.uni(c_), pas(n2, .560, .575)); return vers(X, p.uni(d), pas(n3, .640, .655))
    return f


def ecusson(c, t0=.40, taille_=.072):
    """Ecusson de l'equipe cousu en haut des deux manches (a donner a habit(..., extra=))."""
    a, b, _ = c.bras; u = unite(b - a); L = np.linalg.norm(b - a); lat = unite(np.cross(u, (0, 0, 1.))); lat = lat * np.sign(lat[0]); ecu = lambda x, y: np.maximum(np.abs(x) - .80 + .55 * np.clip(-y - .1, 0, 2) ** 2, np.abs(y) - 1.)
    def f(p, X):
        Q = p.P * np.where(p.P[:, :1] < 0, (-1, 1, 1), (1, 1, 1)) - a; h = (Q @ u - t0 * L) / taille_; an = np.arctan2(Q[:, 2], Q @ lat); r = np.linalg.norm(Q - (Q @ u)[:, None] * u, axis=1); x = an * r / taille_ * np.sign(p.P[:, 0]); d = ecu(x, -h) * taille_; ok = (np.abs(an) < 1.1) & (r < .40) & (np.abs(h) < 1.6)
        X = vers(X, 'F1ECDD', pas(-d, -.004, .003) * ok); X = vers(X, p.uni('equipe'), pas(-d - .010, -.003, .003) * ok); e = embleme(p)(x / .66, -h / .66) * taille_ * .66; return vers(X, 'F1ECDD', .96 * pas(-e, -.003, .003) * ok)
    return f


def poches_poitrine(T, couleur='veste', y=.70, x=.245, demi=(.112, .118, .024)): return poche(T, x, y, demi, couleur=couleur, droit=.35, sort=.62, rabat=.30, os='UpperTorso', sale=.12, n=(8., 4.))


def epaulettes(c, T, couleur='veste_noire'):
    """Pattes d'epaule boutonnees."""
    e = c.bras[0]; z = e[2]; top = epaule_haut(c, T) + .10; f = T.grossi(.024).taille(champ(lambda P: P[:, 1] - top), .01).taille(polygone([(.235, z - .055), (e[0] - .06, z - .050), (e[0] - .015, z), (e[0] - .06, z + .050), (.235, z + .055)], .02, 'xz').double() & champ(lambda P: .75 - P[:, 1]), .010).creuse(T.grossi(-.03), .004)
    def peindre(p): x, zz = np.abs(p.P[:, 0]), p.P[:, 2] - z; X = tissu(p, couleur, .06, use=.4); X = couture(X, np.minimum(.050 - np.abs(zz), 9) - .012, x, np.clip(X * 1.5 + .05, 0, 1), .005, .034, .5); o = np.hypot(x - .285, zz); return vers(X, p.uni('laiton'), pas(.018 - o, -.002, .002))
    return Piece('epaulettes', f, peindre, .016, sans=('UpperArm',), detail=.9)


def porte_plaque(c, T, y0=.10, epais=.060, couleur='gilet', bord='gilet_noir', haut=1.0, large=.335, chargeurs=3, coul_ch=None, ecart_cou=.070, sous=None):
    """Gilet de combat moderne : une plaque devant, une derriere, larges bretelles, ceinture ventrale, passants cousus et porte-chargeurs.
    sous = le foulard porte par-dessus : les bretelles s'arretent dessous."""
    ep = lambda P: np.interp(P[:, 1], (y0, haut), (large, large * .80)); flanc = lambda P: np.abs(P[:, 0]) - ep(P); base = T.grossi(epais); dedans = T.grossi(-.02)
    plaques = base.taille(champ(lambda P: np.maximum(y0 - P[:, 1], P[:, 1] - haut)), .030).taille(champ(flanc), .030)
    z0 = c.bras[0][2]; cou = np.abs(c.nu[np.abs(c.nu[:, 1] - c.O.points['cou'][1] - .02) < .03][:, 0]).max(); xb = max(.272, cou + ecart_cou); top = epaule_haut(c, T, xb) + epais + .02; bret = T.grossi(epais * .72).taille(champ(lambda P: np.abs(np.abs(P[:, 0]) - xb) - .072), .016).taille(champ(lambda P: np.maximum(haut - .10 - P[:, 1], P[:, 1] - top)), .02); ventre = T.grossi(epais * .60).taille(champ(lambda P: np.abs(P[:, 1] - y0 - .150) - .118), .020)
    f = union(plaques, bret, ventre).creuse(dedans, .008).creuse(sans_bras(c), .02); f = f.creuse(sous.forme.grossi(.05), .01) if sous else f
    def peindre(p):
        P = p.P; X = tissu(p, couleur, .07, use=.30); pl = (P[:, 1] < haut + .01) & (flanc(P) < .004) & (np.abs(P[:, 2]) > .05); d = np.minimum(np.minimum(P[:, 1] - y0, haut - P[:, 1]), -flanc(P)); X = np.where((pl & (d < .034))[:, None], tissu(p, bord, .05, use=.4), X); X = fonce(X, .35 * trait(d - .036, .006) * pl)
        l = (P[:, 1] - y0 - .06) % .098; dans = pl & (d > .045); X = np.where((dans & (l < .046))[:, None], X * 1.16, X); X = fonce(X, dans * (.45 * trait(l - .046, .006) + .30 * trait(l, .005))); X = fonce(X, .42 * trait((P[:, 0] % .078) - .039, .005) * (dans & (l < .046)))
        m = dans & (np.abs(P[:, 0]) < .135) & (np.abs(P[:, 1] - haut + .105) < .052) & (P[:, 2] < 0); X = np.where(m[:, None], p.uni('equipe') * (.92 + .16 * bruit(P, 40, 1, g=3))[:, None], X); e = embleme(p)(P[:, 0] / .040, (P[:, 1] - haut + .105) / .040) * .040; return vers(X, 'F1ECDD', .95 * pas(-e, -.003, .003) * m), {'creux': 1.}
    l = [Piece('gilet', f, peindre, .023, place=1.4, corps=True, sans=('UpperArm', 'LowerArm'))]; G = T.grossi(epais)
    for i in range(chargeurs): x = (i - (chargeurs - 1) / 2) * .178; p_ = Poche(G, (x, y0 + .155, 0), (0, 0, -1), (.078, .135, .038), rabat=.26, droit=.75, sort=.75, n=(7., 3.6)); l.append(Piece(f'chargeur{i}', p_.forme, peindre_poche(p_, coul_ch or bord, coul_ch or bord, None, sale=.15), .017, 'UpperTorso', detail=1.))
    return l


class Ajuste:
    """Une tete vue par un couvre-chef : ses mesures sont ramenees a celles pour lesquelles il est dessine. centre, demi : l'interieur du casque."""
    def __init__(s, t, centre, demi, bas=.12):
        q = t.ici(t.forme.maille[0]); q = q[(q[:, 1] > bas) & (np.abs(q[:, 0]) < .47)]; c, r = np.array(centre, float), np.array(demi, float); milieu = (q[:, 2].min() + q[:, 2].max()) / 2; e = np.array([np.abs(q[:, 0]).max() / r[0], q[:, 1].max() / (c[1] + r[1]), (q[:, 2].max() - q[:, 2].min()) / 2 / r[2]])
        for _ in range(12):
            d = np.array([0, 0, milieu - c[2] * e[2]]); k = np.linalg.norm(((q - d) / e - c) / r * np.where((q - d) / e < c, (1, 0, 1), 1.), axis=1).max()
            if k <= 1: break
            e *= 1 + (k - 1) * .7
        s.t, s.e, s.d, s.nue = t, e, d, t.nue
    def ici(s, P): return (s.t.ici(P) - s.d) / s.e
    def poser(s, f): return s.t.poser(Forme(lambda q: f((q - s.d) / s.e) * s.e.min()))


DOME = (0, .115, .040), (.490, .515, .570)
def coiffer(t): return Ajuste(t, DOME[0], np.array(DOME[1]) - .045)


def casque_leger(t, couleur='olive', bande_='equipe', signe=None):
    """Casque de combat moderne sous sa housse, echancre aux oreilles : platine devant, rails sur les cotes, jugulaire. t = coiffer(tete)."""
    dehors = oeuf(*DOME); bas = lambda q: q[:, 1] - np.interp(q[:, 2], (-.55, -.32, -.12, .10, .22, .34, .60), (.190, .165, .125, .150, .085, -.050, -.120))
    coque = dehors.taille(champ(lambda q: -bas(q)), .016).creuse(dehors.grossi(-.036), .010).fondu(Forme(lambda q: np.hypot(dehors(q) + .004, bas(q) - .006) - .016), .010); dedans = dehors.grossi(-.010).taille(champ(lambda q: .09 - bas(q)), .01)
    platine = dehors.grossi(.024).taille(boite((0, .470, -.50), (.062, .062, .24), .02), .012); rails = dehors.grossi(.022).taille(polygone([(-.24, .195), (.10, .205), (.14, .255), (.05, .285), (-.22, .270)], .015, 'zy').double() & champ(lambda q: .30 - np.abs(q[:, 0])), .010); r1, r2 = t.poser(platine), t.poser(rails)
    jug = tube([(.455, .13, -.02), (.450, -.06, -.02), (.425, -.24, -.07), (.340, -.400, -.17), (.170, -.485, -.27), (0, -.500, -.30)], .015, 5).double()
    def peindre(p):
        q = t.ici(p.P); h = bas(q); X = tissu(p, couleur, .07, use=.25); X = vers(X, p.uni(bande_), entre(h, .030, .078, .003)) if bande_ else X; a = np.arctan2(q[:, 0], .04 - q[:, 2]); c = np.minimum(np.abs(np.abs(q[:, 0]) - .165), np.abs(h - .004)); X = fonce(X, .28 * trait(c, .008)); X = couture(X, np.where(h > .09, np.abs(np.abs(q[:, 0]) - .165) - .016, 9), q[:, 2] + q[:, 1], np.clip(X * 1.5 + .05, 0, 1), .005, .034, .4)
        c_ = np.sign(q[:, 0]); d = (signe or embleme(p))((q[:, 2] - .16) * c_ / .072, (q[:, 1] - .375) / .072) * .072; X = vers(X, 'EDE9DC', .94 * pas(-d, -.004, .004) * (np.abs(q[:, 0]) > .20)); return np.where((dehors(q) < -.026)[:, None], cuir(p, 'doublure', .2), X), {'creux': .8, 'arete': .3}
    return [Piece('casque', t.poser(coque), peindre, .013, 'Head', place=1.8, detail=1.4, corps=lambda P: bas(t.ici(P)) > .10), Piece('sous_casque', t.poser(dedans), None, .040), Piece('platine', union(r1, r2), lambda p: (cuir(p, 'noir', .25), {'arete': .5}), .012, 'Head', detail=1.2), Piece('jugulaire', t.poser(jug), lambda p: (cuir(p, 'noir', .2), {'arete': .4}), .010, 'Head')]


def chapeau(t, couleur='olive', bande_='veste_noire'):
    """Chapeau de brousse de tireur : calotte souple, bandeau a passants, large bord qui ondule."""
    b = .205; crane = t.nue.grossi(.034).fondu(oeuf((0, .30, .125), (.455, .400, .610)), .07); h = lambda q: q[:, 1] - b + .06 * (q[:, 2] - .12); rho = lambda q: np.hypot(q[:, 0] / .455, (q[:, 2] - .125) / .610)
    def bord(q): r = rho(q); a = np.arctan2(q[:, 0], .125 - q[:, 2]); y = -.015 - .150 * (r - 1) + .030 * np.cos(2 * a + pi) * (r - 1) / .4 + .016 * np.sin(5 * a + .7) * np.clip(r - 1, 0, 1) / .4; return np.maximum(np.abs(h(q) - y) - .021, np.maximum(r - 1.44, .93 - r) * .48)
    calotte = crane.taille(champ(lambda q: -h(q) - .010), .012); f = calotte.fondu(Forme(bord), .030); ban = crane.grossi(.012).taille(champ(lambda q: np.abs(h(q) - .058) - .034), .010)
    def peindre(p):
        q = t.ici(p.P); r = rho(q); X = tissu(p, couleur, .07, use=.3); b_ = (r > 1.02) & (h(q) < .03)
        for k in (1.12, 1.20, 1.28, 1.36): X = fonce(X, .16 * trait((r - k) * .5, .005) * b_)
        return X, {'creux': .9, 'arete': .4}
    def ruban_(p): q = t.ici(p.P); a = np.arctan2(q[:, 0], .125 - q[:, 2]); X = tissu(p, bande_, .07, use=.3); return fonce(X, .5 * trait((a * 3.2) % 1 - .5, .03)), {'arete': .4}
    cordon = tube([(.455, .16, .10), (.470, -.02, .02), (.445, -.22, -.03), (.330, -.42, -.12), (.150, -.60, -.20), (0, -.72, -.22)], .010, 5).double()
    return [Piece('chapeau', t.poser(f), peindre, .012, 'Head', place=1.8, detail=1.4, corps=lambda P: rho(t.ici(P)) < 1.05), Piece('ruban', t.poser(ban), ruban_, .014, 'Head', detail=1.2)]


def ecouteurs(t, micro=True, arceau=None, couleur='noir'):
    """Casque radio : une coque sur chaque oreille, un micro devant la bouche ; arceau = hauteur du dessus de la tete, pour le porter seul."""
    o = np.array([.490, -.045, .205]); coque = coussin(o, (.052, .150, .118), (3.2, 2.6)); f = coque.fondu(coussin(o + (.045, 0, 0), (.024, .100, .078), (3.2, 2.6)), .02)
    Q = t.ici(t.forme.maille[0]); joue = lambda x, y, d: (lambda r: r[0] + r[1] * d)(poser_sur(t.nue, (0, y, -.02), (x, 0, -1)))
    if arceau:
        from scipy.spatial import ConvexHull
        C = Q[np.abs(Q[:, 2] - .19) < .035][:, :2]; E = ConvexHull(C).equations; a = np.linspace(.12, pi / 2, 9); D = np.stack([np.cos(a), np.sin(a)], 1); m = np.array([0, .16]); r = [min(-(e[:2] @ m + e[2]) / (e[:2] @ d) for e in E if e[:2] @ d > 1e-6) for d in D]   # l'arceau suit le dessus des cheveux
        f = f.fondu(ruban([(.515, .02, .205), *[(*(m + d * (e + .036)), .19) for d, e in zip(D, r)]], .036, .022, (0, 0, 1)), .015)
    l = [Piece('ecouteurs', t.poser(f), lambda p: (vers(cuir(p, couleur, .3), p.uni('equipe'), .9 * pas(.036 - np.hypot(t.ici(p.P)[:, 1] - o[1], t.ici(p.P)[:, 2] - o[2]), -.003, .003) * (np.abs(t.ici(p.P)[:, 0]) > .54)), {'arete': .5}), .014, 'Head', True, place=1.3, detail=1.2)]
    if micro: b = joue(-.42, -.330, .050); l.append(Piece('micro', t.poser(tube([o * (-1, 1, 1) + (-.02, -.08, -.06), *[joue(-x, y, .060) for x, y in ((9., -.250), (3.2, -.290), (1.8, -.310), (1.15, -.322), (.75, -.328))], b], .012, 4).fondu(oeuf(b, (.040, .025, .025)), .01)), lambda p: (cuir(p, couleur, .2), {'arete': .4}), .009, 'Head', detail=1.4, cache=None))
    return l


def masque_lunettes(t, y=.30, couleur='noir', verre='verre', sur=None, z=.0):
    """Lunettes de protection relevees sur le front, le bonnet ou le casque (sur = sa forme)."""
    s_ = sur or t.nue.grossi(.012); contour = polygone([(-.225, y + .085), (.225, y + .085), (.255, y + .01), (.205, y - .085), (.060, y - .080), (0, y - .045), (-.060, y - .080), (-.205, y - .085), (-.255, y + .01)], .04, 'xy', -1); corps = s_.grossi(.060).taille(contour, .035).creuse(s_.grossi(-.02), .006); vitre = s_.grossi(.070).taille(contour.grossi(-.034), .02).creuse(s_.grossi(.02), .006); el = s_.grossi(.018).taille(champ(lambda q: np.abs(q[:, 1] - y + .10 * (q[:, 2] + .4)) - .038), .010).taille(champ(lambda q: np.where(q[:, 2] < 0, .235 - np.abs(q[:, 0]), -1.)), .01)
    def pv(p): q = t.ici(p.P); w = q[:, 1] * .8 + q[:, 0] * .6; X = vers(p.uni(verre) * .45, 'E6F1F2', .70 * entre((w * 4.2) % 1., .30, .48, .06)); return X, {'ombre': .5, 'arete': .2}
    def pe(p): q = t.ici(p.P); return vers(tissu(p, couleur, .05), p.uni('equipe'), .9 * trait(q[:, 1] - y + .10 * (q[:, 2] + .4), .012)), {'arete': .4}
    return [Piece('masque', t.poser(corps), lambda p: (cuir(p, couleur, .25), {'arete': .4}), .013, 'Head', place=1.5, detail=1.3), Piece('verres', t.poser(vitre), pv, .013, 'Head', place=1.6, detail=1.2), Piece('elastique', t.poser(el), pe, .013, 'Head')]


# ---------------------------------------------------------------- base commune
def peau_tete(t, *habits, **k): return [Piece('peau', rentrer(t.forme, *habits), peindre_peau_(t, **k), .010, place=4., detail=2.2, corps=True)]
def peindre_peau_(t, **k): return NT.peindre_peau(t, **k)
def yeux(t, iris): return Piece('oeil', t.globes, NT.peindre_iris(t, iris), .008, 'Head', place=5., detail=2.)
def gants(O, **k): return Piece('gant', O.lever(O.gant(**k)), peindre_gant, .020, double=True, place=1.4, detail=1.3)
def bras_nus(c, de, *habits, **k): n = Nu(c, peau_bras(c, de)); rentrer(n.forme, *habits); return Piece('bras', n.forme, n.peindre(k['peau'], k.get('ton', (1, 1, 1)), k.get('vif', .92)), .02, place=1.6, detail=1.2, corps=True, jour=.5)
EPAULES = lambda V: np.maximum(.34 - np.abs(V[:, 0]), .50 - V[:, 1])   # sous un gilet, la chemise reste entiere pres du bras : elle glisse quand il bouge


def habit(nom, h, couleur, place=1.3, extra=None, **k):
    def f(p):
        r = h.tissu(p, couleur, **k); return (extra(p, r[0]), r[1]) if extra else r
    return Piece(nom, h.forme, f, .02, place=place, detail=1.1, corps=True, garde=EPAULES if nom in ('chemise', 'haut', 'veste') else None)


def adoucir(l, arete=.45):
    """Les tissus et les cuirs n'ont pas de bord blanc : seul le metal brille sur ses aretes."""
    def f(g):
        def h(p): r = g(p); X, k = r if isinstance(r, tuple) else (r, {}); return X, {'arete': arete, **k}
        return h
    for p in l:
        if p.peindre and p.nom not in ('boucle', 'boucles', 'passants', 'cercles', 'pavillon', 'cle', 'peau', 'oeil', 'gant'): p.peindre = f(p.peindre)
    return l
