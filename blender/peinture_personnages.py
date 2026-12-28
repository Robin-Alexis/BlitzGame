"""Les personnages, étape 3 : la peinture (python système).
   python peinture_personnages.py <Classe> <dossier>      lit <Classe>_leger.npz (personnages_maillage.py) ; écrit <Classe>.npz et <Classe>_Bleus.png, _Rouges.png
Tout dépend de la place du point sur le personnage, jamais du dépliage : aucun raccord visible. Comme sur une figurine peinte à la main, la couleur porte
déjà la lumière : jour qui vient du haut, ombres froides dans les creux, arêtes éclaircies. Elle est tirée de la forme exacte : le moindre pli est peint.
Ce fichier donne la lumière et les matières communes ; chaque classe (personnages_<classe>.py) dit quelle matière va où."""
import sys
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from math import pi
from numba import njit, prange
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import distance_transform_edt, map_coordinates
import personnages as M
from peindre_brigade import bruit, hexa, pas, vers
from peinture_mains import ancre, engrenage
from personnages_formes import TETRA, ramener
from squelette import unite

EQUIPES = ('Bleus', 'Rouges')
# Couleurs communes aux sept classes : celles des gants sont les mêmes qu'à la première personne
GANTS = {'Bleus': {'gant': '24407F', 'gant_noir': '141F3D', 'gant_clair': '86A3D8', 'signe': 'ancre'},
         'Rouges': {'gant': '93222A', 'gant_noir': '4A0F17', 'gant_clair': 'E09084', 'signe': 'engrenage'}}
BLANC = 'F3F1EA'
FROID, CHAUD = (.46, .48, .64), (1.09, 1.05, .98)   # teinte de l'ombre et du plein jour


# ---------------------------------------------------------------- lumière douce : ce qui est coincé reçoit moins de ciel
@njit(cache=True, parallel=True, fastmath=True)
def _marcher(P, N, D, G, lo, h, R):
    """Part de ciel visible en chaque point : rayons D envoyés à travers la grille de distances G."""
    r = np.empty(len(P)); nx, ny, nz = G.shape; e = .45 * h
    for i in prange(len(P)):
        s = w = 0.
        for k in range(len(D)):
            c = N[i, 0] * D[k, 0] + N[i, 1] * D[k, 1] + N[i, 2] * D[k, 2]
            if c < .08: continue
            t = h * .9; v = 1.
            for _ in range(18):
                x = (P[i, 0] + N[i, 0] * e + D[k, 0] * t - lo[0]) / h; y = (P[i, 1] + N[i, 1] * e + D[k, 1] * t - lo[1]) / h
                z = (P[i, 2] + N[i, 2] * e + D[k, 2] * t - lo[2]) / h; a, b, c_ = int(x), int(y), int(z)
                if a < 0 or b < 0 or c_ < 0 or a >= nx - 1 or b >= ny - 1 or c_ >= nz - 1: break
                x -= a; y -= b; z -= c_
                d = ((G[a, b, c_] * (1 - x) + G[a + 1, b, c_] * x) * (1 - y) + (G[a, b + 1, c_] * (1 - x) + G[a + 1, b + 1, c_] * x) * y) * (1 - z) \
                    + ((G[a, b, c_ + 1] * (1 - x) + G[a + 1, b, c_ + 1] * x) * (1 - y) + (G[a, b + 1, c_ + 1] * (1 - x) + G[a + 1, b + 1, c_ + 1] * x) * y) * z
                if d < .004: v = min(t / R, 1.); break
                t += max(d, .4 * h)
                if t > R: break
            s += v * c; w += c
        r[i] = s / w
    return r


def directions(n=110): k = np.arange(n) + .5; y = 1 - 2 * k / n; a = pi * (1 + 5 ** .5) * k; r = np.sqrt(1 - y * y); return np.stack([r * np.cos(a), y, r * np.sin(a)], 1)


class Lumiere:
    """Ombres douces d'un personnage entier, dans la pose modelée ; r = sortie de personnages.fabriquer."""
    PAS, PORTEE = .034, .70

    def __init__(s, r):
        r = [x for x in r if x[0].cachant]; V = [v for p, v, *_ in r] + [v * (-1, 1, 1) for p, v, *_ in r if p.double]
        s.lo = np.min([v.min(0) for v in V], 0) - .3; hi = np.max([v.max(0) for v in V], 0) + .3; n = np.ceil((hi - s.lo) / s.PAS).astype(int) + 1
        G = np.full(n, 9.); ax = [s.lo[i] + s.PAS * np.arange(n[i]) for i in range(3)]
        for p, v, *_ in r:
            for c in ((1, -1) if p.double else (1,)):
                x = v * (c, 1, 1); a = np.maximum(((x.min(0) - s.lo) / s.PAS).astype(int) - 3, 0); b = np.minimum(((x.max(0) - s.lo) / s.PAS).astype(int) + 5, n)
                q = np.stack(np.meshgrid(*[ax[i][a[i]:b[i]] for i in range(3)], indexing='ij'), -1).reshape(-1, 3)
                z = G[a[0]:b[0], a[1]:b[1], a[2]:b[2]]; np.minimum(z, p.forme(q * (c, 1, 1)).reshape(b - a), out=z)
        loin = distance_transform_edt(G > 0) * s.PAS - s.PAS * .5; s.G = np.where(np.abs(G) < 1.4 * s.PAS, G, np.where(G > 0, loin, -s.PAS)); s.D = directions()

    def __call__(s, P, N): return _marcher(np.ascontiguousarray(P, float), np.ascontiguousarray(N, float), s.D, s.G, s.lo, s.PAS, s.PORTEE)


# ---------------------------------------------------------------- relief : ce que la forme exacte a de plus fin que les triangles
def relief(f, P, e):
    """Normale et courbure de la surface f autour de P, vues à l'échelle e : courbure > 0 sur une arête, < 0 dans un creux (1 = arrondi de rayon e)."""
    v = f.autour(P, e); return unite(v.T @ TETRA), 6 * (v.mean(0) - f(P)) / e


# ---------------------------------------------------------------- outils de peintre
def plat(c, n): return np.repeat((hexa(c) if isinstance(c, str) else np.asarray(c, np.float32))[None], n, 0).astype(np.float32)
def trait(x, large): return np.exp(-(x / large) ** 2)
def ligne(X, points):
    """Distance de chaque point (x, y) à une ligne brisée, et sa place le long de cette ligne (0 à 1)."""
    p = np.array(points, float); d = np.full(len(X), 1e9); u = np.zeros(len(X)); l = np.linalg.norm(np.diff(p, axis=0), axis=1); s = np.concatenate([[0], np.cumsum(l)]) / l.sum()
    for i in range(len(l)):
        v = p[i + 1] - p[i]; t = np.clip((X - p[i]) @ v / (v @ v), 0, 1); e = np.linalg.norm(X - p[i] - t[:, None] * v, axis=1); m = e < d; d = np.where(m, e, d); u = np.where(m, s[i] + t * (s[i + 1] - s[i]), u)
    return d, u
def entre(x, a, b, flou=.01): return pas(x, a - flou, a + flou) * (1 - pas(x, b - flou, b + flou))
def fonce(X, k): return X * np.clip(1 - np.asarray(k), 0, 2).reshape(-1, 1)


class Point:
    """Ce que voit un peintre : P, N = place et normale dans la pose modelée ; H, Hn = les mêmes, bras pendant ; D = normale sur le corps debout ;
    L = part de ciel ; arete, creux, rond = relief (fin, fin, large) ; c = couleurs de l'équipe ; o = ossature."""
    FIN, LARGE = .011, .045

    def __init__(s, piece, P, N, L, couleurs, equipe, ossature):
        s.piece, s.P, s.N, s.L, s.c, s.equipe, s.o, s.n = piece, P.astype(float), N.astype(float), L, couleurs, equipe, ossature, len(P); s._memo = {}

    def _une_fois(s, k, f):
        if k not in s._memo: s._memo[k] = f()
        return s._memo[k]

    @property
    def H(s): return s._une_fois('H', lambda: s.o.pendre(s.P))
    @property
    def Hn(s): return s._une_fois('Hn', lambda: s.N @ s.o.tour)
    @property
    def fin(s): return s._une_fois('fin', lambda: relief(s.piece.gravee, s.P, s.FIN))
    @property
    def D(s): return s._une_fois('D', lambda: s.o.debout(s.P, s.fin[0]))
    @property
    def arete(s): return np.clip(s.fin[1], 0, 2)
    @property
    def creux(s): return np.clip(-s.fin[1], 0, 2)
    @property
    def rond(s): return s._une_fois('rond', lambda: relief(s.piece.tout, s.P, s.LARGE)[1])
    def teinte(s, nom): return hexa(s.c.get(nom, nom))
    def uni(s, nom): return nom(s) if callable(nom) else plat(s.teinte(nom), s.n)   # une couleur de la palette, ou un motif (camouflage...)


_MOTS = {}
def mot(texte, x, y, haut, police='bahnschrift.ttf'):
    """Un mot peint au pochoir : part couverte aux places (x, y), centrées sur le mot ; haut = hauteur des lettres."""
    if texte not in _MOTS:
        q = ImageFont.truetype(police, 96); q.set_variation_by_axes([700, 85]) if police.startswith('bahn') else None; g = q.getbbox(texte)
        im = Image.new('L', (g[2] - g[0] + 24, g[3] - g[1] + 24), 0); ImageDraw.Draw(im).text((12 - g[0], 12 - g[1]), texte, 255, q); _MOTS[texte] = np.asarray(im, np.float32) / 255
    im = _MOTS[texte]; e = (im.shape[0] - 24) / haut; return map_coordinates(im, [im.shape[0] / 2 - y * e, x * e + im.shape[1] / 2], order=1, cval=0.)


def embleme(p, equipe=None): return ancre if GANTS[equipe or p.equipe]['signe'] == 'ancre' else engrenage


def finir(p, X, ombre=1., arete=1., creux=1.):
    """La lumière peinte : jour du haut, ombres froides, creux marqués, arêtes éclaircies, et la tête plus claire que les pieds."""
    jour = pas(p.L, .06, .92); t = pas(.60 * jour + .40 * (.5 + .5 * p.D[:, 1]), .16, .86) * ombre + 1 - ombre; X = X * (np.array(FROID) + (np.array(CHAUD) - FROID) * t[:, None])
    c = creux * np.clip(.40 * pas(p.creux, .12, .85) + .50 * pas(-p.rond, .08, .80), 0, .75); X = X * (1 - c[:, None] * np.array([.78, .84, .60])); X = X * (1 + .16 * arete * pas(p.rond, .12, .90) * jour)[:, None]
    a = arete * pas(p.arete, .22, .95) * (.35 + .65 * jour); X = X * (1 + .40 * a)[:, None] + (.030 * a)[:, None]
    touche = bruit(p.P, 6.5, 2, etire=(1, .45, 1), g=11) - .5; X = X * (1 + .10 * touche)[:, None]
    return np.clip(X * (.90 + .13 * pas(p.P[:, 1], -3., 1.2))[:, None], 0, 1)


def peindre_piece(piece, P, N, L, module, equipe):
    """Couleur finale d'une pièce : sa matière, puis la lumière peinte. peindre rend la couleur, ou (couleur, réglages de finir)."""
    p = Point(piece, P, N, L, {**GANTS[equipe], **module.PALETTES[equipe]}, equipe, module.OSSATURE); r = piece.peindre(p); X, k = r if isinstance(r, tuple) else (r, {})
    return finir(p, X, **k)


def peindre_points(piece, P, N, L, module, equipe, morceau=30000, fils=6):
    """peindre_piece par morceaux, sur plusieurs fils : rapide, et peu de mémoire."""
    if not len(P): return np.zeros((0, 3))
    with ThreadPoolExecutor(fils) as x: return np.concatenate(list(x.map(lambda i: peindre_piece(piece, P[i:i + morceau], N[i:i + morceau], L[i:i + morceau], module, equipe), range(0, len(P), morceau))))


# ---------------------------------------------------------------- matières communes
def tissu(p, couleur, grain=.05, ech=2.4, use=.35):
    """Toile : grandes nuances, grain, arêtes et coutures un peu blanchies par l'usure."""
    X = p.uni(couleur) * (1 + .20 * (bruit(p.P, ech, 3, g=3) - .5) + grain * 2 * (bruit(p.P, 30, 2, g=8) - .5))[:, None]
    return vers(X, np.clip(X * 1.35 + .05, 0, 1), use * pas(p.arete, .35, 1.1) * pas(bruit(p.P, 9, 2, g=6), .3, .6))


def cuir(p, couleur, use=.6):
    """Cuir éraflé : taches sombres, arêtes usées jusqu'au fauve, fines griffures."""
    X = p.uni(couleur) * (1 + .34 * (bruit(p.P, 3.6, 3, g=5) - .5) + .10 * (bruit(p.P, 24, 2, g=6) - .5))[:, None]; fauve = np.clip(p.uni(couleur) * np.array([1.75, 1.62, 1.45]) + .06, 0, 1)
    X = vers(X, fauve, use * pas(p.arete, .22, .9) * pas(bruit(p.P, 8, 3, g=9), .30, .62)); g = bruit(p.P, 15, 2, etire=(1, .22, 1), g=13); return vers(X, fauve, use * .55 * pas(g, .70, .78) * pas(bruit(p.P, 3, 2, g=2), .45, .65))


def metal(p, couleur, eclat='D9DEDF', use=.6, rouille=None):
    """Acier peint à la main : bandes claires et sombres selon l'orientation, arêtes à nu, éraflures."""
    n = p.D; q = n[:, 1] * .75 - n[:, 2] * .30 + .10 * (bruit(p.P, 5, 2, g=2) - .5); X = p.uni(couleur) * (.70 + .46 * pas(q, -.7, .75))[:, None]; X = vers(X, eclat, .34 * trait(q - .56, .13) + .10 * trait(q + .22, .08))
    e = bruit(p.P, 11, 2, etire=(.35, 1, 1), g=17); X = vers(X, eclat, use * np.maximum(.85 * pas(p.arete, .25, .85) * pas(bruit(p.P, 10, 2, g=4), .28, .55), .55 * pas(e, .72, .78) * pas(bruit(p.P, 3.2, 2, g=8), .48, .62)))
    return vers(X, rouille, .45 * pas(bruit(p.P, 6, 3, g=19), .60, .76) * pas(-p.arete, -.3, 0)) if rouille else X


def couture(X, d, le_long, clair, large=.009, pas_=.056, force=.8):
    """Piqûre : petits points clairs le long d'une ligne (d = distance à la ligne), dans un sillon à peine sombre."""
    t = np.abs((le_long / pas_) % 1 - .5); X = X * (1 - .24 * trait(d, large * 2.2))[:, None]; return vers(X, clair, force * trait(d, large) * pas(.34 - t, 0, .08))


def poussiere(p, X, ou, couleur='B59F77', force=.6, ech=5.):
    """Terre et poussière : plus il y en a (ou = 0 à 1), plus les taches se rejoignent ; elle s'accroche aux creux et aux dessus."""
    t = bruit(p.P, ech, 3, g=21) * .75 + bruit(p.P, ech * 4, 2, g=23) * .25; return vers(X, couleur, force * pas(t - (1 - ou) * .62, .02, .30) * (.70 + .30 * pas(p.creux, 0, .5)) * pas(ou, .01, .25))


# ---------------------------------------------------------------- gant
def peindre_gant(p):
    """Le même gant qu'à la première personne : cuir lisse, paume sombre, sangle, emblème blanc sur le dos de la main."""
    h = p.o.vers_main(p.H); n = p.Hn * M.AXES_MAIN; y = h[:, 1]; paume = pas(-n[:, 0], .30, .55) * pas(y, -.68, -.60) * (h[:, 0] < .22)
    X = p.uni('gant') * (1 + .16 * (bruit(p.H, 5, 3, g=4) - .5))[:, None]; X = vers(X, p.c['gant_noir'], .85 * paume); X = fonce(X, .45 * trait(M.poing(h)[1], .022))
    a = np.arctan2(h[:, 2], h[:, 0] - .16); X = vers(X, p.c['gant_noir'], entre(y, -.865, -.735, .008)); rabat = entre(y, -.852, -.748, .007) * entre(a * .30, -.34, .20, .007)
    X = vers(X, p.c['gant'], rabat); X = couture(X, np.where(rabat > .5, np.minimum(np.abs(y + .762), np.abs(y + .838)), 9), a * .30, p.c['gant_clair'], .008, .046, .7)
    X = vers(X, p.c['gant_noir'], .9 * pas(-y, .93, .945)); d = embleme(p)((h[:, 2] - .012) / .19, (y + .30) / .19) * .19
    X = vers(X, BLANC, .96 * pas(-d, -.006, .006) * (n[:, 0] > .35) * (h[:, 0] > .15)); return vers(X, np.clip(X * 1.35 + .07, 0, 1), .45 * pas(n[:, 0] * .5 + .5 * p.Hn[:, 1], .45, .9) * (d > .01)), {'arete': .5}


# ---------------------------------------------------------------- images finales
def echantillon(im, uv):
    """Couleur d'une image aux places uv, comme sur la carte graphique (interpolée)."""
    h, l = im.shape[:2]; x, y = uv[:, 0] * l - .5, uv[:, 1] * h - .5; i, j = np.floor(x).astype(int), np.floor(y).astype(int); a, b = (x - i)[:, None], (y - j)[:, None]
    g = lambda i, j: im[np.clip(j, 0, h - 1), np.clip(i, 0, l - 1)]; return (g(i, j) * (1 - a) + g(i + 1, j) * a) * (1 - b) + (g(i, j + 1) * (1 - a) + g(i + 1, j + 1) * a) * b


def reposer(f, V, F):
    """Points de la maille allégée remis sur la vraie forme. Près d'un bord, la surface la plus proche est parfois celle d'à côté, cachée : un point qui
    glisserait ainsi est remis le long de sa normale, sur la première surface rencontrée en venant de dehors. Un triangle qui se retournerait garde sa place."""
    T = V[F]; C = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n = unite(np.stack([np.bincount(F.ravel(), np.repeat(C[:, k], 3), len(V)) for k in range(3)], 1) + 1e-12)
    Q = ramener(f, V, .03, 3); d = Q - V; glisse = np.linalg.norm(d - (d * n).sum(1, keepdims=True) * n, axis=1); k = np.flatnonzero((glisse > .014) | ((unite(f.pente(Q)) * n).sum(1) < .2))
    if len(k):
        t = np.linspace(.03, -.04, 36); v = f((V[k, None] + n[k, None] * t[:, None]).reshape(-1, 3)).reshape(len(k), -1); i = (v <= 0).argmax(1); r = np.arange(len(k)); j = np.maximum(i - 1, 0)
        a, b = v[r, j], v[r, i]; u = np.where((i > 0) & (b <= 0), t[j] + (t[i] - t[j]) * a / np.maximum(a - b, 1e-9), 0); Q[k] = V[k] + n[k] * u[:, None]
    for _ in range(4):
        X = Q[F]; mal = (unite(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]) + 1e-15) * unite(C + 1e-15)).sum(1) < .3
        if not mal.any(): break
        k = np.unique(F[mal]); Q[k] = V[k]
    return Q


def coins(f, V, F):
    """Normales exactes à chaque coin de triangle ; là où deux formes se rencontrent, chaque côté garde la sienne et l'arête reste nette. Pour ne pas prendre
    celle de la face d'à côté, on la lit un peu à l'intérieur du triangle et un peu au-dessus de lui. Un grand triangle qu'elle regarde de travers prend la sienne ;
    un petit garde celle de la surface : de travers ou non, il s'y fond."""
    c = V[F]; N = unite(f.pente(V))[F]; g = np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]); aire = np.linalg.norm(g, axis=1); long = np.linalg.norm(c - np.roll(c, 1, 1), axis=2).max(1); haut = (aire / np.maximum(long, 1e-12))[:, None, None]; plein = haut > .005; g = (g / np.maximum(aire, 1e-12)[:, None])[:, None]
    q = c + (c.mean(1, keepdims=True) - c) * .16 + np.where(plein, g * np.clip(.10 * long, .002, .012)[:, None, None], 0); n = unite(f.pente(q.reshape(-1, 3))).reshape(-1, 3, 3)
    n = np.where((N * n).sum(2, keepdims=True) > .80, N, n); return np.where((n * g).sum(2, keepdims=True) < np.interp(haut, (.03, .045, .08), (-2, .55, .82)), g, n)


def main(classe, dossier, T=1024, sur=2):
    from peinture_mains import toile
    module = M.charger(classe); o = module.OSSATURE; pieces = [p for p in module.pieces() if p.peindre]; d = np.load(f'{dossier}/{classe}_leger.npz'); assert [p.nom for p in pieces] == list(d['noms']); l = []
    for i, p in enumerate(pieces):
        V, F, U = d[f'V{i}'], d[f'F{i}'], d[f'U{i}']
        milieu = np.abs(V[:, 0]) < .004 if p.double else np.zeros(len(V), bool); k = ~milieu[F].all(1); F, U = F[k], U[k]   # la coupe au milieu du corps, entre les deux moitiés, ne se voit pas
        V = reposer(p.forme, V, F); V[milieu, 0] = -.002; l.append((p, V, F, U, coins(p.tout, V, F)))   # et les deux moitiés se recouvrent d'un cheveu : pas de fente
    lumiere = Lumiere([(p, V) for p, V, *_ in l]); t = T * sur; uv = np.concatenate([U for *_, U, _ in l])
    r, s = toile(uv, np.concatenate([np.concatenate([V[F], N], 2) for _, V, F, _, N in l]).astype(np.float32), np.repeat(np.arange(len(l)), [len(x[2]) for x in l]).astype(np.int64), t); plein = s >= 0
    for i, (p, V, F, U, _) in enumerate(l):  # chaque triangle doit retrouver sa place dans l'image
        k = np.clip((U.mean(1) * t).astype(int), 0, t - 1); d_ = np.linalg.norm(r[k[:, 1], k[:, 0], :3] - V[F].mean(1), axis=1)
        aire = np.linalg.norm(np.cross(V[F][:, 1] - V[F][:, 0], V[F][:, 2] - V[F][:, 0]), axis=1); faux = aire[(s[k[:, 1], k[:, 0]] != i) | (d_ > .12)].sum() / aire.sum()
        if faux > .01: print('  ATTENTION', p.nom, f'{faux:.1%} de la surface mal rangée dans l image', flush=True)
    ims = {q: np.zeros((t, t, 3), np.float32) for q in EQUIPES}
    for i, (p, *_) in enumerate(l):
        q = np.flatnonzero((s == i).ravel())
        for k in range(0, len(q), 400000):
            z = q[k:k + 400000]; a = r.reshape(-1, 6)[z].astype(float); P, N = ramener(p.forme, a[:, :3], .012, 1), unite(a[:, 3:]); L = np.maximum(lumiere(P, N), p.jour)
            for eq in EQUIPES: ims[eq].reshape(-1, 3)[z] = peindre_points(p, P, N, L, module, eq)
    couvre = plein.reshape(T, sur, T, sur).mean((1, 3)); proche = distance_transform_edt(couvre == 0, return_distances=False, return_indices=True)  # les bords débordent : pas de liseré
    for eq in EQUIPES:
        X = (ims[eq] * plein[..., None]).reshape(T, sur, T, sur, 3).sum((1, 3)) / np.maximum(couvre * sur * sur, 1e-6)[..., None]
        Image.fromarray((np.clip(X[proche[0], proche[1]], 0, 1) * 255 + .5).astype(np.uint8)).save(f'{dossier}/{classe}_{eq}.png')
    P, N, U, W, F, C = [], [], [], [], [], []; n = 0
    for i, (p, V, G, uv, no) in enumerate(l):
        w = o.poids_piece(p, V); k = np.concatenate([G.reshape(-1, 1), np.rint(no.reshape(-1, 3) * 120), np.rint(uv.reshape(-1, 2) * 16000)], 1).astype(np.int64)
        _, un, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1, 3); v = G.reshape(-1)[un]
        for c in ((1, -1) if p.double else (1,)):
            P.append(V[v] * (c, 1, 1) * o.echelle); N.append(no.reshape(-1, 3)[un] * (c, 1, 1)); U.append(uv.reshape(-1, 2)[un]); W.append(w[v] if c > 0 else w[v][:, M.GAUCHE])
            F.append((inv if c > 0 else inv[:, ::-1]) + n); C.append(p.corps(V[v]) if callable(p.corps) else np.full(len(un), p.corps)); n += len(un)
    np.savez(f'{dossier}/{classe}.npz', P=np.concatenate(P), N=np.concatenate(N), uv=np.concatenate(U), W=np.concatenate(W), F=np.concatenate(F), corps=np.concatenate(C))
    print('PEINT', classe, f'{plein.mean():.0%} de l image,', n, 'points,', sum(len(f) for f in F), 'triangles', flush=True)


if __name__ == '__main__': main(*sys.argv[1:3])
