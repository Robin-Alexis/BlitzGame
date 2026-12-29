"""Le volcan de Mont-Boucan : un cratère creux où l'on entre par une brèche à ciel ouvert ou par un tunnel, de chaque côté. Au fond, un socle rond
entouré de lave : c'est la zone du milieu. Une galerie fait le tour à mi-hauteur ; on y monte par une rampe, par la grotte qui donne sur la
clairière ou par le pont suspendu. Dehors, une corniche court au même niveau.

La roche est sculptée (carte_roche) ; les volumes sont des anneaux de blocs, percés aux mêmes endroits. Tout est écrit pour la moitié sud."""
from carte_roche import *
from boucan_terrain import *

BASALTE, BRUN, CENDRE = '8C746C', 'BC8F75', '685B5C'
RAMPE = 75., 109., 24.4                       # de quel angle à quel angle monte la rampe, et son rayon intérieur
RIGOLE = 3.4                                  # demi-largeur de la rigole où la lave tombe
EBOULIS = 66., 81.5, 6.                       # la pente de pierres qui monte à la corniche : son angle, son pied, sa demi-largeur
FLANC = 5., 1.1                               # largeur et pente de ses côtés ; plus loin, un petit mur
PASSAGES = [(BRECHE, LARGE_BRECHE, None), (TUNNEL, LARGE_TUNNEL, 8.6)]    # au fond : angle, demi-largeur, hauteur (None : à ciel ouvert)
HAUTS = [(BRECHE, 11.4, None), (GROTTE, LARGE_GROTTE, 8.4), (PORTE_PONT, LARGE_GROTTE, 8.4)]    # au niveau de la galerie


def bosse(a, c, l): return np.exp(-(((a - c + 90) % 180 - 90) / l) ** 2)      # un relief à l'angle c, et le même en face
def suivant(x, z, a): c, s = rayon(a, 1.); return x * c + z * s, -x * s + z * c    # le long d'un passage, et en travers


def crete(a): return 50. + 30 * bosse(a, 62, 25) - 9 * bosse(a, 158, 14) - 9 * bosse(a, COULEES[0], 5) - 7 * bosse(a, COULEES[1], 5)     # le bord du cratère : une corne de chaque côté, une encoche où la lave déborde, et il s'abaisse vers la brèche
def dehors_(y, n=0.): return np.interp(y, (0, 6, 12, 16.5, 17.3, 21, 32, 37, 52, 70, 84), (69, 66.6, 65.4, 64.4, 57.6, 56.2, 53., 50., 46.6, 45.2, 44.6))
def dedans_(y): return np.interp(y, (0, 16.4, 17.2, 30, 52, 84), (30, 30, 36, 36.6, 38., 38.6))
def montee(a): return FOND + (GALERIE - FOND) * np.clip((a - RAMPE[0]) / (RAMPE[1] - RAMPE[0]), 0, 1)


def roche(x, y, z):
    """La forme du volcan entier."""
    r, a = np.hypot(x, z), np.degrees(np.arctan2(z, x)) % 180; n, p = bruit3(x, y, z, 17, 81, True), bruit3(x, y, z, 7, 83, True); haut = doux((y - 17) / 14) * (1 - .55 * doux((y - 52) / 22)); cote = np.abs(np.sin(np.radians(a) * 11 + 1.1 * n)) ** .8; u, v = suivant(x, z, COULEE)
    d = np.maximum(r - dehors_(y) - (1.1 + 1.9 * haut) * n - .6 * p + 1.7 * cote * (.45 + .55 * haut) - .5 - 1.7 * haut * np.sin(y * .42 + 3.2 * n), dedans_(y) + (.5 + .8 * haut) * n + .45 * p - r); d = dans(d, (y - crete(a) - 3.4 * bruit3(x, 0 * y + 40, z, 17, 81, True) - 1.3 * bruit3(x, 0 * y + 40, z, 7, 83, True)) * .8, 3.)
    s, t = suivant(x, z, EBOULIS[0]); d = plus(d, np.maximum((y - np.interp(np.abs(s), (62, 64.5, EBOULIS[1], 90), (GALERIE, GALERIE, FOND - .3, FOND - 7)) + FLANC[1] * np.maximum(np.abs(t) - EBOULIS[2], 0) - .5 * p * (np.abs(t) > 4.5)) * .74, 58 - np.abs(s)), 1.)    # l'éboulis
    d = plus(d, np.maximum(np.maximum(y - montee(a), RAMPE[2] - r + .4 * p), np.maximum(np.maximum(RAMPE[0] - a, a - 118) * .45, r - 33)), .8)            # la rampe et son palier
    d = sauf(d, np.maximum(np.maximum(np.abs(v) - RIGOLE - .3 * p, r - 36.4), y - 40), .8); d = sauf(d, np.hypot(np.hypot(v, y - 30.) * .9, np.maximum(r - 39, 0)) - 3.6, 1.)       # la rigole de la coulée, et le trou d'où elle sort
    for q, l, h in PASSAGES[1:]: d = sauf(d, voute(suivant(x, z, q)[1] + .3 * p, y, FOND - 2., l + .15, h + 2.4), .6)
    for q, l, h in HAUTS[1:]: d = sauf(d, np.maximum(voute(suivant(x, z, q)[1] + .3 * p, y, GALERIE, l + .15, h + .5), 33 - r), .5)
    v = np.abs(suivant(x, z, BRECHE)[1]); return sauf(d, v - np.interp(y, (16.4, 17.2, 30, 38, 60), (LARGE_BRECHE + .1, 11.6, 12.4, 17, 25)) - .5 * p - 1.6 * n * haut, .8)


def teinte_roche(P, N):
    x, y, z = P.T; n, p = bruit3(x, y, z, 12, 91, True), bruit3(x, y * 2.2, z, 5, 93, True); r, a = np.hypot(x, z), np.degrees(np.arctan2(z, x)) % 180; t = np.clip(.5 + .55 * n + .35 * p + .012 * (y - 24), 0, 1)[:, None]; c = coul(BASALTE) * (1 - t) + coul(BRUN) * t; k = (.6 * doux((np.sin(y * .95 + 2.2 * n) - .35) / .5) * (np.abs(N[:, 1]) < .6))[:, None]; c = c * (1 - k) + coul(CENDRE) * k
    chaud = (sum(1.1 * bosse(a, q, 6) for q in COULEES) * doux((r - 41) / 4) + 1.2 * bosse(a, COULEE, 8) * (r < 42) + .6 * doux((9.5 - y) / 3.5) * (r < 31))[:, None]; plat = (doux((N[:, 1] - .7) / .2) * (r < 56) * (y < 24))[:, None]; c = c * (1 - .7 * plat) + coul('A3908A') * (1 + .08 * p[:, None]) * .7 * plat; return c * (1 + np.clip(chaud, 0, 1.1) * np.array([.55, .10, -.12])) * (.93 + .10 * N[:, 1:2])     # là où l'on marche, plus clair


def teinte_dessus(P, N):
    """L'herbe de la corniche, qui se perd dans la cendre contre la paroi."""
    x, y, z = P.T; n = bruit3(x, y, z, 6, 95, True)[:, None]; r = np.hypot(x, z)[:, None]; k = doux((r - 55 + 4 * n) / 5) * (y[:, None] < 24); return coul('8D7A72') * (1 + .12 * n) * (1 - k) + coul('86B845') * (1 + .10 * n) * k


# ------------------------------------------------------------------ volumes
def anneau(m, r0, r1, y0, y1, a0, a1, pas=6.5, col='Basalt'):
    """Morceau d'anneau, en blocs tournés vers le centre."""
    n = max(1, ceil((a1 - a0) / pas - 1e-6)); d = (a1 - a0) / n
    for i in range(n): a = a0 + (i + .5) * d; c, s = rayon(a, 1.); m.bloc_libre((c * (r0 + r1) / 2, (y0 + y1) / 2, s * (r0 + r1) / 2), (2 * r1 * sin(radians(d / 2)) + .1, y1 - y0, r1 - r0), np.stack([(-s, 0, c), Y, (c, 0, s)], 1), col)


def bloc_passage(m, a, u0, u1, v0, v1, y0, y1, col='Basalt'):
    c, s = rayon(a, 1.); u, v = (u0 + u1) / 2, (v0 + v1) / 2; m.bloc_libre((c * u - s * v, (y0 + y1) / 2, s * u + c * v), (abs(u1 - u0), y1 - y0, abs(v1 - v0)), np.stack([(c, 0, s), Y, (-s, 0, c)], 1), col)


def etage(m, r0, r1, y0, y1, passages, a0=0., a1=180.):
    """Un étage du volcan, percé de ses passages : des anneaux entre eux, et des blocs droits le long de leurs parois."""
    coupes = sorted((a, l, h, float(np.degrees(np.arcsin(l / r0)))) for a, l, h in passages); bords = [a0] + [q for a, _, _, e in coupes for q in (a - e, a + e)] + [a1]
    for p, q in zip(bords[::2], bords[1::2]):
        if q - p > .2: anneau(m, r0, r1, y0, y1, p, q)
    for a, l, h, e in coupes:
        U = np.linspace(r0, r1, max(2, round((r1 - r0) / 9)) + 1)
        for u, w in zip(U, U[1:]):
            t = w * sin(radians(e)) + .3
            for sg in (-1, 1): bloc_passage(m, a, sqrt_(u, l) - .1, min(w, sqrt_(r1, (l + t) / 2)), sg * l, sg * t, y0, y1)
        if h: bloc_passage(m, a, sqrt_(r0, l), sqrt_(r1, l), -l, l, y0 + h, y1)
def sqrt_(r, v): return float(np.sqrt(r * r - v * v))


def pente(m, e):
    """L'éboulis : une planche inclinée, et ses deux flancs."""
    a, u1, l = e; u0 = 63.6; c, s = rayon(a, 1.); h = GALERIE - FOND; L = u1 - 64.5; d = unite((c * L, -h, s * L)); g = np.array([-s, 0, c])
    w, p = FLANC; u = unite(np.cross(np.cross(d, Y), d))
    for sg in (-1, 1): m.bloc_libre(np.array([c * (64.5 + u1) / 2, (GALERIE + FOND) / 2 - w * p - .1, s * (64.5 + u1) / 2]) + g * sg * (l + w - .6) - u * 3.5, (hypot(L, h) + .3, 7., 1.2), np.stack([d, u, np.cross(d, u)], 1), 'Basalt')
    for v0, v1, chute in ((-l, l, 0.), (-l - w, -l, -1.), (l, l + w, 1.)):
        t = unite(g * (v1 - v0) - Y * abs(chute) * p * (v1 - v0) * (1 if chute > 0 else -1)); n = np.cross(d, t); n = n * np.sign(n[1]); t = np.cross(n, d); o = np.array([c * (64.5 + u1) / 2, (GALERIE + FOND) / 2, s * (64.5 + u1) / 2]) + g * (v0 + v1) / 2 - Y * abs(chute) * p * w / 2; m.bloc_libre(o - n * 1.2, (hypot(L, h) + .3, 2.4, (v1 - v0) * (hypot(1, p) if chute else 1.) + .2), np.stack([d, n, t], 1), 'Basalt')


def volumes(m):
    etage(m, R_FOND, 65.3, FOND - 3, GALERIE, [(a, l, h and h + 3) for a, l, h in PASSAGES] + [], 0, COULEE - 7.); a = float(np.degrees(np.arcsin(RIGOLE / R_FOND)))
    anneau(m, R_FOND, 65.3, FOND - 3, GALERIE, COULEE - 7., COULEE - a); anneau(m, 36.4, 65.3, FOND - 3, GALERIE, COULEE - a, COULEE + a); anneau(m, R_FOND, 65.3, FOND - 3, GALERIE, COULEE + a, 180)     # la galerie s'ouvre au-dessus de la coulée
    etage(m, R_GALERIE, R_CORNICHE, GALERIE, 33., HAUTS)
    for a in np.arange(0, 180, 9.):
        if abs(a + 4.5 - BRECHE) > 21: anneau(m, 38.4, 48.4, 33., float(crete(np.array(a + 4.5))) - 2.5, a, a + 9, 9)
    pente(m, EBOULIS)
    n = 8; A = np.linspace(RAMPE[0], RAMPE[1], n + 1); r0, r1 = RAMPE[2] + .5, R_FOND + .4; k = (KY / KX)
    for a, b in zip(A, A[1:]):   # la rampe : des planches inclinées
        c, s = rayon((a + b) / 2, 1.); y = float(montee((a + b) / 2)); L = radians(b - a) * (r0 + r1) / 2; h = (GALERIE - FOND) / n; t = unite((-s * L, h, c * L)); n_ = unite(np.cross((c, 0, s), t)) * -1; n_ = n_ * np.sign(n_[1]); m.bloc_libre(np.array([c * (r0 + r1) / 2, y, s * (r0 + r1) / 2]) - n_ * 1., (hypot(L, h) + .35, 2., r1 - r0), np.stack([t, n_, np.cross(t, n_)], 1), 'Basalt'); anneau(m, r0, r1, FOND - 1, y - 1.2, a, b)
    anneau(m, r0, r1, FOND - 1, GALERIE, RAMPE[1], 118.)


# ------------------------------------------------------------------ la lave
def coulee(m, forme, a, larg, y0, y1, dehors=True, bord=.5, graine=0):
    """Une coulée qui suit la roche « forme », du haut y0 au bas y1 : bombée au milieu, ses bords s'enfoncent dans la pierre. Là où la roche avance ou
    recule d'un coup, elle passe dedans ou devant au lieu de faire une pointe."""
    if not m.dessine: return
    W = np.linspace(-1, 1, 7); pleins = []; y = np.arange(y0, y1 - .01, -.4); R = np.arange(28., 72., .2) if dehors else np.arange(44., 20., -.2); lignes = []
    for w in W:
        v = w * larg * (1 + .22 * np.sin(y * .5 + graine)); c, s = rayon(a, 1.); d = np.stack([forme(c * R - s * q, np.full_like(R, h), s * R + c * q) for h, q in zip(y, v)]); pleins.append((d < 0).any(1)); u = R[len(R) - 1 - np.argmax(d[:, ::-1] < 0, 1)]; lignes.append(np.stack([u, y, v], 1))
    L = np.stack(lignes, 1); L = L[len(y) - np.argmin(np.r_[np.array(pleins).all(0)[::-1], False]) + 1:]; k = L[:, 3:4, 0]; L[..., 0] = np.clip(L[..., 0], k - (1.6 if dehors else .5), k + (1. if dehors else 1.6)); lisser_ = lambda v, n=4: np.convolve(np.pad(v, n, 'edge'), np.ones(2 * n + 1) / (2 * n + 1), 'valid'); L[..., 0] = np.stack([np.maximum(v, lisser_(v)) if dehors else np.minimum(v, lisser_(v)) for v in L[..., 0].T], 1); m_ = L[:, 3]; e = np.r_[0, np.cumsum(np.hypot(*np.diff(m_[:, :2], axis=0).T))]; q = np.linspace(0, e[-1], max(4, round(e[-1] / 1.7))); L = np.stack([[np.interp(q, e, L[:, k, j]) for j in range(3)] for k in range(7)], 0).transpose(2, 0, 1); sens = 1 if dehors else -1
    o = (bord * (1 - np.abs(W) ** 2.4) - .28)[None, :]; pente = np.gradient(L[:, 3, 0]) / np.maximum(np.hypot(np.gradient(L[:, 3, 0]), np.gradient(L[:, 3, 1])), 1e-6); plat = np.clip(np.abs(pente), 0, 1)[:, None]; U, H = L[..., 0] + sens * o * (1 - .8 * plat), L[..., 1] + o * plat * 1.2; c, s = rayon(a, 1.); V = np.stack([c * U - s * L[..., 2], H, s * U + c * L[..., 2]], -1); nappe(m, V, 'Lave', uv=np.stack([np.broadcast_to((W * larg)[None], U.shape), np.broadcast_to(q[:, None], U.shape)], -1) / TUILE['Lave'], envers=np.cross(V[2, 3] - V[1, 3], V[1, 4] - V[1, 3]) @ (c * sens, .3, s * sens) < 0)


def dallage(m, r0, r1, a0, a1, y, teinte):
    """Anneau de basalte entre deux angles, qui peuvent dépendre du rayon. L'image tourne avec lui, un nombre entier de fois par demi-tour : pas de
    couture là où les deux moitiés du cratère se touchent."""
    r = np.linspace(r0, r1, 6); a, b = (np.broadcast_to(q(r) if callable(q) else float(q), r.shape) for q in (a0, a1)); A = a + (b - a) * np.linspace(0, 1, max(2, ceil((b - a).max() / 6)) + 1)[:, None]; R = np.broadcast_to(r, A.shape); tours = max(1, round(pi * (r0 + r1) / 2 / TUILE['Basalte'])); nappe(m, np.stack([R * np.cos(np.radians(A)), np.full(A.shape, y), R * np.sin(np.radians(A))], -1), 'Basalte', teinte, uv=np.stack([A / 180 * tours, R / TUILE['Basalte']], -1))


def soleil(m, y):
    """Un vieux soleil de pierre au milieu du socle : un disque, douze rayons, un anneau de dalles. Le centre de l'île."""
    secteur(m, 0, 0, .01, 7.4, 0, 180, y, 'Taille', CENDRE, n=24); g = np.random.default_rng(9)
    def dalles(r0, r1, n, teintes, h, jeu=.07):
        d = 180 / n
        for i in range(n): e = np.degrees(jeu / ((r0 + r1) / 2)); secteur(m, 0, 0, r0, r1, i * d + e, (i + 1) * d - e, y + h, 'Taille', eclaircir(teintes[i % len(teintes)], g.uniform(.93, 1.05)), n=max(1, round(d / 9)))
    dalles(5.6, 7.2, 10, ('D9B98A', 'CBA777'), .03); dalles(.01, 2.7, 3, ('F0C467',), .03, .04)
    for i in range(6):   # les rayons, un sur deux plus court
        a = (i + .5) * 30; r = 5.3 if i % 2 else 4.7; P = [rayon(a - 11.5, 3.), rayon(a + 11.5, 3.), rayon(a, r)]; m.ajouter('Taille', [(x, y + .03, z) for x, z in P], [Y] * 3, [(0, 1, 2)], teinte='EDA24C' if i % 2 else 'F0C467')


def cratere(m):
    """Le fond : le socle, les quatre passages, l'anneau de lave et ses bords de pierre. Le sol voisin (boucan_terrain) porte tout le monde : ici, rien que du dessin."""
    a0, a1 = LAVE; g = np.random.default_rng(5); y = FOND + .07; bord = lambda r: np.degrees(np.arcsin(2.9 / r))      # le bord de la rigole
    dallage(m, 7.3, a0, 0, 180, y, '9C8C80'); soleil(m, y); dallage(m, a1, 33., 0, lambda r: COULEE - bord(r), y, '8F7E74'); dallage(m, a1, 33., lambda r: COULEE + bord(r), 180, y, '8F7E74'); secteur(m, 0, 0, a0 - .2, a1 + .2, 0, 180, FOND - .28, 'Lave', n=40, k=2)
    P = [TUNNEL, BRECHE]
    for a in P: c, s = rayon(a, 1.); m.ajouter('Basalte', [(c * u - s * v, y + .04, s * u + c * v) for u, v in ((a0 - 1.2, -5.2), (a1 + 1.4, -5.2), (a1 + 1.4, 5.2), (a0 - 1.2, 5.2))], [Y] * 4, [(0, 1, 2), (0, 2, 3)], teinte='97877B')
    c, s = rayon(COULEE, 1.); m.ajouter('Lave', [(c * u - s * v, FOND - .2, s * u + c * v) for u, l in ((a1 - .4, 3.), (32., 3.2), (36.4, 4.4)) for v in (-l, l)], [Y] * 6, [(0, 1, 2), (1, 3, 2), (2, 3, 4), (3, 5, 4)])      # elle passe un peu sous les dalles : pas de jour
    def bordure(r, p, q):   # des pierres sombres, à hauteur de cheville
        n = max(1, round(radians(q - p) * r / 1.9)); d = (q - p) / n
        for i in range(n): a = p + (i + .5) * d; pierre(r + g.uniform(-.12, .12), a, radians(d) * r - .12)
    def pierre(r, a, l, angle=None):
        c, s = rayon(a, r)
        with m.repere((c, FOND, s), ry=-(a if angle is None else angle) + 90 + g.uniform(-4, 4)): boite(m, -l / 2, l / 2, -.6, g.uniform(.28, .5), -.55, .55, 'Taille', eclaircir(CENDRE, g.uniform(1.0, 1.35)), .16, sans='y')
    e = lambda r: float(np.degrees(np.arcsin(5.4 / r)))
    for r in LAVE:
        q = [0.] + [w for a in P for w in (a - e(r), a + e(r))] + [180.]
        for i in range(0, len(q), 2):
            if r == a1 and q[i] < COULEE < q[i + 1]: d = float(np.degrees(np.arcsin(2.9 / r))); bordure(r, q[i], COULEE - d); bordure(r, COULEE + d, q[i + 1])
            else: bordure(r, q[i], q[i + 1])
    for a in P:
        for sg in (-1, 1):
            for u in np.arange(a0 + .9, a1, 1.75): r = hypot(u, 5.5); pierre(r, a + sg * float(np.degrees(np.arctan2(5.5, u))), 1.6, a + 90)
    for sg in (-1, 1):
        for u in np.arange(a1 + 1.2, 30.6, 1.8): r = hypot(u, 2.9); pierre(r, COULEE + sg * float(np.degrees(np.arctan2(2.9, u))), 1.65, COULEE + 90)


def volcan():
    """Le volcan en trois morceaux, pour que le jeu n'affiche que ceux qu'on voit. Sa roche suit ses volumes là où l'on marche, et se libère au-dessus."""
    v = Modele('Volcan'); volumes(v); tete = lambda y: doux((y - np.where(y > 15.6, GALERIE, FOND) - 4.) / 2.); libre = lambda y: 9. * doux((y - 25.) / 6.)
    forme = serrer(roche, jumeaux(v.col), lambda x, y, z: .45 + .7 * tete(y) + libre(y) - .6 * (y > GALERIE) * (1 - tete(y)), lambda x, y, z: .7 + .5 * tete(y) + libre(y) - 1.1 * rebord(y, GALERIE)); r = []
    for i in range(3):
        m = Modele(f'Volcan{i + 1}'); garder = lambda c, n, i=i: ((np.degrees(np.arctan2(c[:, 2], c[:, 0])) // 60).clip(0, 2) == i) & (c[:, 1] > FOND - 2.2)
        sculpter(m, forme, (-86, 86, 2.6, 88, 0, 86), (1.6, 1.75), teinte_roche, True, .6, 'Basalte', dessus=('Terre', teinte_dessus, lambda c: np.where(np.hypot(c[:, 0], c[:, 2]) > 54, .8, 9.)), garder=garder)      # de l'herbe dehors ; dans le cratère, tout est de roche
        if i == 0: m.col += v.col; cratere(m)
        if i == 1: coulee(m, forme, COULEES[0], 3., 78, 5.4, bord=.8, graine=1); coulee(m, forme, COULEES[1], 3.2, 66, 5.4, bord=.8, graine=2)
        if i == 2: coulee(m, forme, COULEE, 2.6, 30.5, 5.6, False, .7, 3)
        r.append(m)
    return r
