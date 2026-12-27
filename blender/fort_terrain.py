"""Le terrain de Fort-Fracas : une grande île de collines autour du fort, sur sa butte. Le relief sert d'abri : on se cache derrière une
colline, dans un chemin creux ou contre un talus, pas derrière des caisses.

Tout est défini pour la moitié sud ; la moitié nord est la même, tournée de 180°. Le relief est calculé une fois, sur une grille, puis lu par
tous : le dessin du sol, ses volumes, les objets posés, la mini-carte. Mesures du plan, agrandies ensuite (voir fort_regles) ; où se trouve
chaque bâtiment : fort_plan.py."""
from functools import lru_cache
from fort_outils import *
from fort_plan import PLACES, place, ici, emprise

# ------------------------------------------------------------------ bâtiments, autour de leur place d'origine (x0, x1, z0, z1)
H0, H1, H2 = 4., 16., 26.                     # cour du fort, remparts, terrasse des rotondes
AUBERGE, FORGE = (-25, -7, 66, 87), (7, 25, 60, 78)
PORCHE, EPICERIE = (-52, -33, 72, 87), (33, 52, 70, 87)
HAMEAU = [(52, 63, 78, 89), (79, 91, 46, 58), (52, 61, 24, 33)]   # la deuxième se visite
BASE = (-46, 46, 97, 122)
CHAPELLE, PETIT_FORT = (-80, -67.5, 66, 84), (-99, -87, 70, 82)
BUTTE, R_BUTTE = 153., 17.                    # phare à l'est, moulin à l'ouest
ABRI = (-115., 66.5, -90.)                    # le bunker : centre et angle ; il regarde la route, à l'est
DEMI_ABRI = (9.5, 7.)
LOGIS = [(-32, -19, 197, 208), (18, 31, 190, 201)]                 # les deux maisons fermées au sud de la place
GRANDE_PLACE = (-26, 26, 146.4, 189)          # la place du village, dallée
FERME = (98, 118, 200, 215)                   # la ferme en ruine, au sud-est
CHAMPS = [('ble', 146.5, 171, 45, 66.5), ('vigne', 41, 65, 194, 212), ('lavande', -151, -129, 121.5, 139.5)]   # cultures basses : on marche dedans
PRES = [(46, 112, 34, .75), (-34, 118, 20, .5), (-152, 214, 34, .85), (-126, 92, 28, .7), (126, 228, 32, .7), (24, 80, 18, .4)]   # là où l'herbe revient : x, z, rayon, force
CAMP = emprise('Camp', *BASE)
EMPRISES = [emprise(q, *e) for q, e in (('Auberge', AUBERGE), ('Forge', FORGE), ('Porche', PORCHE), ('Epicerie', EPICERIE), ('Chapelle', CHAPELLE), ('PetitFort', PETIT_FORT), *(('Hameau', e) for e in HAMEAU))] + LOGIS
MER = EAU / KY                                # le niveau de l'eau, sur le plan

# ------------------------------------------------------------------ l'île
COTE = [  # z, puis demi-largeur à l'ouest et à l'est
    (-60, 184, 182), (-34, 192, 191), (0, 195, 195), (30, 193, 192), (52, 186, 188), (72, 172, 182), (88, 160, 176), (104, 156, 171), (120, 160, 171), (136, 170, 177), (156, 175, 187), (180, 182, 190), (200, 193, 186), (214, 194, 176), (228, 182, 168), (242, 166, 164), (258, 152, 156), (274, 138, 140), (290, 112, 122), (302, 80, 92), (330, 20, 20)]
PLAGE = (74., 150.)                           # d'où à où en z, à l'est
PIED = [(46, 257.4), (60, 256), (100, 249), (150, 240), (205, 230)]  # le pied de la crête qui ferme l'île derrière le camp : |x|, z
COLLINES = [  # x, z, demi-axes, hauteur, angle : longues et douces, elles se fondent les unes dans les autres
    (-42, 229, 34, 19, 6., 10), (54, 226, 35, 19, 6.4, -12), (-94, 192, 42, 27, 8.4, 22), (-74, 106, 34, 27, 7.8, -30), (-160, 66, 27, 46, 7.4, 0), (-148, 156, 34, 24, 5.8, -20), (-142, 234, 34, 20, 6.2, 10),
    (86, 106, 34, 29, 8.4, 25), (84, 178, 42, 25, 7.4, -15), (106, 48, 27, 32, 6.4, 10), (162, 188, 30, 33, 9.4, 0), (134, 236, 36, 20, 6.2, -10), (-98, 26, 25, 20, 4.6, 0), (30, 92, 25, 18, 3., 10)]
PLATEAUX = [  # terrain mis à plat sous un quartier : rectangle, hauteur, largeur du raccord
    ((-50, 50, -46, 46), H0 + PLACES['Fort'][1], 34.), ((-46, 46, 116, 206), PLACES['Village'][1], 20.), ((-50, 50, 247, 290), 0., 12.), ((114, 155, 72, 142), PLACES['Hameau'][1], 13.),
    ((-128, -111, 140, 164), PLACES['Chapelle'][1], 15.), ((-179, -158, 197, 217), PLACES['PetitFort'][1], 17.), ((94, 122, 196, 219), PLACES['Ferme'][1], 12.)]
RUE, SENTIER = 1, 0
ROUTES = [  # points, largeur, pavée ou de terre : moitié sud
    ([(0, 257.6), (1, 248), (12, 235), (15, 221), (6, 207), (0, 197), (0, 189)], 11., RUE), ([(0, 146.4), (0, 128), (-1, 114), (-10, 100), (-13, 84), (-6, 67), (0, 53), (0, 38)], 11., RUE),
    ([(-26, 155), (-40, 154), (-60, 146), (-80, 132), (-92, 112), (-92, 86), (-93, 62), (-106, 38), (-126, 21), (-141.6, 7)], 9., RUE), ([(26, 147), (42, 146), (60, 142), (82, 140), (104, 130), (122, 118), (130, 104), (130, 84), (129, 60), (132, 38), (141.6, 9)], 9., RUE),
    ([(-51, 0), (-70, 4), (-96, -3), (-120, 2), (-142, 0)], 7., SENTIER), ([(-30, 257.6), (-36, 247), (-58, 233), (-88, 222), (-122, 211), (-150, 208), (-164, 208)], 7., SENTIER), ([(-92, 221), (-106, 204), (-116, 184), (-119.7, 166), (-119.7, 160)], 6., SENTIER),
    ([(-43, 172), (-62, 176), (-86, 172), (-104, 158), (-113, 147)], 6., SENTIER), ([(-111, 146), (-100, 134), (-91, 116)], 6., SENTIER), ([(30, 257.6), (38, 246), (62, 236), (84, 224), (97, 210)], 7., SENTIER), ([(108, 200), (122, 184), (130, 164), (131, 142), (130, 112)], 7., SENTIER)]


# ------------------------------------------------------------------ bruit et distances
def brume(x, z, pas, graine=0):
    """Bruit doux entre -1 et 1, dont les taches font « pas » studs."""
    r = np.random.default_rng(graine).uniform(-1, 1, (64, 64)); x, z = np.asarray(x, float) / pas, np.asarray(z, float) / pas; i, j = np.floor(x).astype(int), np.floor(z).astype(int); u, v = doux(x - i), doux(z - j); q = lambda a, b: r[(i + a) % 64, (j + b) % 64]; return (q(0, 0) * (1 - u) + q(1, 0) * u) * (1 - v) + (q(0, 1) * (1 - u) + q(1, 1) * u) * v


def jumelle(f, x, z, l=14.):
    """Rend f identique des deux côtés de la ligne du milieu, où les deux moitiés se touchent."""
    w = doux(np.abs(z) / l); a = f(x, z); return np.where(w >= 1, a, a * w + (1 - w) * .5 * (a + f(-x, -z)))


def rect(x, z, x0, x1, z0, z1): return np.hypot(np.maximum(np.maximum(x0 - x, x - x1), 0), np.maximum(np.maximum(z0 - z, z - z1), 0))


def suivre(x, z, P):
    """Distance à une ligne brisée, et place du point le plus proche, comptée en points de la ligne."""
    P = np.asarray(P, float); d, s = np.full(np.shape(x), 1e9), np.zeros(np.shape(x))
    for i, (a, b) in enumerate(zip(P, P[1:])): v = b - a; t = np.clip(((x - a[0]) * v[0] + (z - a[1]) * v[1]) / (v @ v), 0, 1); q = np.hypot(x - a[0] - t * v[0], z - a[1] - t * v[1]); p = q < d; d, s = np.where(p, q, d), np.where(p, i + t, s)
    return d, s


def distance(x, z, P): return suivre(x, z, P)[0]


LIGNES = [(lisser(P, 3.), l, g) for P, l, g in ROUTES]
def dans_abri(x, z): a = radians(-ABRI[2]); u, w = x - ABRI[0], z - ABRI[1]; return u * cos(a) + w * sin(a), -u * sin(a) + w * cos(a)   # repère du bunker
def pied_crete(x): return np.interp(np.abs(x), *zip(*PIED))


# ------------------------------------------------------------------ relief, sur une grille d'une unité
GX, GZ = np.arange(-212., 213.), np.arange(0., 317.)


def lire(H, x, z):
    """Lit une grille en un point ; au nord, c'est la moitié sud tournée."""
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); s = np.where(z < 0, -1., 1.); u, w = np.clip(x * s - GX[0], 0, len(GX) - 1.001), np.clip(z * s - GZ[0], 0, len(GZ) - 1.001); i, j = u.astype(int), w.astype(int); a, b = u - i, w - j
    return (H[i, j] * (1 - a) + H[i + 1, j] * a) * (1 - b) + (H[i, j + 1] * (1 - a) + H[i + 1, j + 1] * a) * b


def lisse1(v, n):
    """Moyenne glissante, deux fois ; les bouts ne bougent pas."""
    for _ in range(2): q = np.r_[2 * v[0] - v[n:0:-1], v, 2 * v[-1] - v[-2:-n - 2:-1]]; v = np.convolve(q, np.ones(2 * n + 1) / (2 * n + 1), 'valid')
    return v


def deux_cotes(f, x, z): return f(x, z), f(-x, -z)      # une chose, et sa jumelle de l'autre moitié


@lru_cache(None)
def _routes():
    """Distance au bord des routes : (toutes, les pavées), sur la grille."""
    x, z = np.meshgrid(GX, GZ, indexing='ij'); r = np.full((2, *x.shape), 60.)
    for P, l, g in LIGNES:
        for sg in (1, -1):
            Q = P * sg; (a, c), (b, d) = Q.min(0) - 60, Q.max(0) + 60
            if d < 0: continue
            k = np.ix_((GX >= a) & (GX <= b), (GZ >= c) & (GZ <= d)); e = distance(x[k], z[k], Q) - l / 2; r[0][k] = np.minimum(r[0][k], e)
            if g == RUE: r[1][k] = np.minimum(r[1][k], e)
    return r


def aux_routes(x, z, pavees=False): return lire(_routes()[int(pavees)], x, z)
def aux_champs(x, z, k=slice(None)): s = np.where(np.asarray(z) < 0, -1., 1.); return np.min([rect(x * s, z * s, *e) for _, *e in CHAMPS[k]], 0)


def hors_cote(x, z):
    """Distance au bord de l'île, comptée vers le large."""
    q = np.array(COTE, float); l = np.where(x < 0, np.interp(z, q[:, 0], q[:, 1]), np.interp(z, q[:, 0], q[:, 2])); f = lambda a, b: 3.4 * brume(a * 0 + 7 * np.sign(a), b, 19, 8) + 1.6 * brume(a * 0 + 7 * np.sign(a), b, 8, 9); return np.maximum(np.abs(x) - l - jumelle(f, x, z), z - 302 - 2.5 * brume(x, x * 0, 12, 35))


@lru_cache(None)
def _dessin():
    """La hauteur voulue, sur la grille."""
    x, z = np.meshgrid(GX, GZ, indexing='ij'); h = 1.5 + jumelle(lambda a, b: 1.5 * brume(a, b, 46, 3) + .45 * brume(a, b, 19, 4), x, z, 30.)
    for cx, cz, rx, rz, ht, a in COLLINES:
        c, s = cos(radians(a)), sin(radians(a)); f = lambda p, q: (lambda p, q: ht * (1 - doux(np.hypot(((p - cx) * c + (q - cz) * s) / rx, (-(p - cx) * s + (q - cz) * c) / rz))))(p + 7 * brume(p, q, 37, 5), q + 7 * brume(p, q, 37, 6)); h = h + sum(deux_cotes(f, x, z))
    # la dune contre le bunker : elle reste sous sa fente de tir, et donne accès à son toit
    y0 = PLACES['Bunker'][1]; u, w = dans_abri(x, z); d = rect(u, w, -13, 27, -13, 15); k = 1 - doux(d / 13); h = h * (1 - k) + y0 * k; h = np.maximum(h, y0 + 7.4 * (1 - doux((np.hypot(np.maximum(np.maximum(-15 - u, u + 6), 0), np.maximum(np.abs(w + .5) - 4.5, 0)) - .5) / 9)))
    for e, y, l in PLATEAUX:
        for k in deux_cotes(lambda a, b: 1 - doux(rect(a, b, *e) / l), x, z): h = h * (1 - k) + y * k
    for sg in (1, -1): k = 1 - doux((np.hypot(x - sg * BUTTE, z) - R_BUTTE) / 24); h = h * (1 - k) + (5 + PLACES['Phare'][1]) * k
    # routes : à plat en travers, adoucies en long ; elles entaillent les collines
    for P, l, g in sorted(LIGNES, key=lambda q: q[2]):
        n = max(2, round(len(P) / 40 * 6)); y = lisse1(lire(h, *P.T), min(n, len(P) // 3))
        for sg in (1, -1):
            Q = P * sg; (a, c), (b, d) = Q.min(0) - 20, Q.max(0) + 20
            if d < 0: continue
            k = np.ix_((GX >= a) & (GX <= b), (GZ >= c) & (GZ <= d)); e, s = suivre(x[k], z[k], Q); k_ = 1 - doux((e - l / 2 + 1.) / (13. if g == RUE else 10.)); h[k] = h[k] * (1 - k_) + np.interp(s, np.arange(len(P)), y) * k_
    for k in deux_cotes(lambda a, b: 1 - doux(rect(a, b, -56, -50.4, -5.4, 5.4) / 6), x, z): h = np.where(np.abs(x) > 49, h * (1 - k) + (4.95 + PLACES['Fort'][1]) * k, h)   # la brèche des rotondes : on y entre de plain-pied
    # la crête derrière le camp : une falaise plantée de pins, plus haute au dos du camp
    a = np.abs(x); d = z - pied_crete(x) - .8 - 1.2 * brume(x, x * 0, 9, 31) * doux((a - 50) / 8); flanc = 9. * doux(d / 5.5) + 10. * doux((d - 7) / 17) + 3.6 * brume(x, z, 13, 32) * doux(d / 9); dos = 12.5 + 13. * doux((z - 284.5) / 8.5) + 2.6 * brume(x, z, 11, 33) * doux((z - 287) / 5); c = doux((a - 47) / 5); h = h + np.where(z > 225, dos * (1 - c) * (z > 282) + flanc * c, 0)
    # la mer : falaises partout, sauf la plage
    d = hors_cote(x, z); p = doux((z - PLAGE[0] + 6) / 16) * doux((PLAGE[1] + 6 - z) / 16) * (x > 0); falaise = h * (1 - doux(d / 7)) - 12 * doux(d / 7) - 2.4 * doux((d + 5) / 6) * (1 - doux(d / 3)) * (h > 2.5); pente = MER - .235 * (d + 7); t = np.clip(.5 + (h - pente) / 6, 0, 1); sable = h * (1 - t) + pente * t - 1.5 * t * (1 - t); return falaise * (1 - p) + np.maximum(sable, -12) * p


# ------------------------------------------------------------------ volumes du sol : il en faut le moins possible, sans que ça se sente
ECART, PIRE = .28, .95                        # studs entre une dalle et le relief voulu, là où l'on marche : en moyenne, et au pire
VIDE = 12                                     # cases d'un pas qu'une dalle du bord peut couvrir au-delà de la côte : plus, et l'île serait en escalier


@lru_cache(None)
def dalles():
    """Le sol en dalles, plates ou penchées : une ligne x0, x1, z0, z1, hauteur au milieu, pente en x, pente en z (hauteurs en studs). On coupe
    l'île en deux là où les deux moitiés collent le mieux au relief, et ainsi de suite, jusqu'à ce qu'une dalle suffise : larges dans les prés,
    longues contre les talus. Le trou du bunker est respecté. Au bord du vide, une dalle s'arrête sur une ligne de la maille dessinée : sinon, le
    dessin plongerait avant elle, et l'on marcherait sur rien."""
    x, z = np.meshgrid(GX[:-1] + .5, GZ[:-1] + .5, indexing='ij'); H = np.maximum(lire(_dessin(), x, z) * KY, EAU - 5); raide = np.hypot(np.gradient(H, axis=0) / KX, np.gradient(H, axis=1) / KZ); large = hors_cote(x, z); u, w = dans_abri(x, z); trou = (np.abs(u) < DEMI_ABRI[0]) & (np.abs(w) < DEMI_ABRI[1])
    W = np.where((large > -7) & (raide > 1.1) | (raide > 1.3) | (H < EAU - .5), .05, 1.); W[(large > 3) & (H < EAU - 2) | (z > pied_crete(x) + np.where(np.abs(x) < CAMP[1], 25, 3)) | trou] = 0; W[(large > -4) & (raide > 1.4) & (z < pied_crete(x) - 1)] = 0; plein = W > 0   # on marche partout, sauf sur les talus raides (peu importe) ; pas de sol sur la falaise, ni là où personne ne va
    X0, X1, Z0, Z1 = (np.isin(np.arange(len(G)), np.ceil(L - G[0] - 1e-6) if vers < 0 else np.floor(L - G[0] + 1e-6)) for G, L in ((GX, XS), (GZ, ZS)) for vers in (-1, 1)); LX = np.where(GX > 0, X1, X0)   # où couper une dalle dont le vide est à l'ouest, à l'est, au nord ou au sud
    def border(q, A):
        """Ramène sur une ligne de la maille les côtés de la dalle q qui donnent sur le vide, sans sortir de A ; ou dit où la couper, si un côté n'y donne qu'en partie."""
        q = list(q); a, b, c, d = q
        for k, L, vers in ((0, X0, -1), (1, X1, 1), (2, Z0, -1), (3, Z1, 1)):
            t = q[k] - (vers < 0); n = len(GX) - 1 if k < 2 else len(GZ) - 1
            if not 0 <= t < n: continue
            vide = ~(plein[t, c:d] if k < 2 else plein[a:b, t]); p, r = (A[k], q[k + 1] - 1) if vers < 0 else (q[k - 1] + 1, A[k])
            if vide.all(): v = np.flatnonzero(L[p:r + 1]) + p; v = v[(q[k] - v) * vers <= 2]; q[k] = int(v[np.abs(v - q[k]).argmin()]) if len(v) else q[k]
            elif vide.any() and not L[q[k]]:
                u = np.flatnonzero(vide[1:] != vide[:-1]) + 1; u = u[(u >= 2) & (u <= len(vide) - 2)]
                if len(u): return q, (k < 2, int(u[0]) + (c if k < 2 else a))
        return q, None
    i, j = np.where(trou); T = i.min(), i.max() + 1, j.min(), j.max() + 1; I = np.zeros((10, len(GX), len(GZ))); I[:, 1:, 1:] = (np.stack([np.ones_like(H), x, z, x * x, z * z, x * z, H, x * H, z * H, H * H]) * W).cumsum(1).cumsum(2)
    def plan(*q):
        """Le plan qui colle le mieux au relief dans un rectangle (ou plusieurs d'un coup) : poids, milieu, hauteur, pentes, somme des écarts au carré."""
        a, b, c, d = np.broadcast_arrays(*map(np.atleast_1d, q)); s = I[:, b, d] - I[:, a, d] - I[:, b, c] + I[:, a, c]; n = np.maximum(s[0], 1e-6); mx, mz, mh = s[1] / n, s[2] / n, s[6] / n; a, b, c = s[3] / n - mx ** 2 + .02, s[4] / n - mz ** 2 + .02, s[5] / n - mx * mz; p, q = s[7] / n - mx * mh, s[8] / n - mz * mh; d = np.maximum(a * b - c * c, 1e-9); gx, gz = (p * b - q * c) / d, (q * a - p * c) / d
        return s[0], mx, mz, mh, gx, gz, np.maximum(s[9] / n - mh ** 2 - gx * p - gz * q, 0) * s[0]
    n_plan = lambda *q: float(plan(*q)[6][0]); pile, r = [(0, len(GX) - 1, 0, len(GZ) - 1)], []
    while pile:
        a, b, c, d = A = pile.pop(); w = plein[a:b, c:d]
        if not w.any(): continue
        i, j = np.where(w.any(1))[0], np.where(w.any(0))[0]; a, b, c, d = a + i[0], a + i[-1] + 1, c + j[0], c + j[-1] + 1; touche = a < T[1] and b > T[0] and c < T[3] and d > T[2]; cote = not touche and (large[a:b, c:d] > -8).any()
        if cote:
            (a, b, c, d), coupe = border((a, b, c, d), A)
            if coupe and n_plan(a, b, c, d) <= ECART ** 2 * (b - a) * (d - c): pile += [(a, b, c, coupe[1]), (a, b, coupe[1], d)] if coupe[0] else [(a, coupe[1], c, d), (coupe[1], b, c, d)]; continue
        n, mx, mz, mh, gx, gz, e = (float(q[0]) for q in plan(a, b, c, d)); q = np.s_[a:b, c:d]; xm, zm = (GX[a] + GX[b]) / 2, (GZ[c] + GZ[d]) / 2; h = mh + gx * (xm - mx) + gz * (zm - mz)
        if not touche and (not cote or (~plein[q]).sum() <= VIDE) and e <= ECART ** 2 * (b - a) * (d - c) and abs(gx * gz) * max(b - a, d - c) < 2.7 and (np.abs(H[q] - h - gx * (x[q] - xm) - gz * (z[q] - zm)) * (W[q] == 1)).max() <= PIRE: r.append((GX[a], GX[b], GZ[c], GZ[d], h, gx, gz)); continue
        m = 2 if touche or n > .5 * (b - a) * (d - c) else 4; i, j = (np.arange(a + m, b - m + 1), np.arange(c + m, d - m + 1)) if not touche else (np.array([k for k in T[:2] if a < k < b], int), np.array([k for k in T[2:] if c < k < d], int))
        if cote: i, j = i[LX[i]], j[Z1[j]]
        if not len(i) + len(j): r.append((GX[a], GX[b], GZ[c], GZ[d], h, gx, gz)); continue
        k = int(np.argmin(np.r_[plan(a, i, c, d)[6] + plan(i, b, c, d)[6], plan(a, b, c, j)[6] + plan(a, b, j, d)[6]])); pile += [(a, i[k], c, d), (i[k], b, c, d)] if k < len(i) else [(a, b, c, j[k - len(i)]), (a, b, j[k - len(i)], d)]
    return np.array(r)


@lru_cache(None)
def relief():
    """La hauteur du sol telle qu'on la dessine : celle voulue, tenue à un quart de stud des dalles, pour que les pieds se posent sur ce qu'on voit."""
    H = _dessin(); S, W, M = np.zeros_like(H), np.zeros_like(H), np.full_like(H, -99.); rampe = lambda v, a, b: np.clip(np.minimum(v - a, b - v) / 2.4 + .5, 0, 1)
    for x0, x1, z0, z1, h, gx, gz in dalles():
        i, j = slice(*np.searchsorted(GX, (x0 - 1.2, x1 + 1.2))), slice(*np.searchsorted(GZ, (z0 - 1.2, z1 + 1.2))); w = rampe(GX[i], x0, x1)[:, None] * rampe(GZ[j], z0, z1)[None]; y = (h + gx * (GX[i] - (x0 + x1) / 2)[:, None] + gz * (GZ[j] - (z0 + z1) / 2)[None]) / KY; S[i, j] += w * y; W[i, j] += w; M[i, j] = np.where(w > .005, np.maximum(M[i, j], y), M[i, j])
    S = S / np.maximum(W, 1e-6); S += .3 * np.maximum(M - S, 0) * (hors_cote(*np.meshgrid(GX, GZ, indexing='ij')) > -4); R = np.where(W > .005, S + np.clip(H - S, -.25 / KY, .25 / KY), H); R[:, 0] = (R[:, 0] + R[::-1, 0]) / 2; return R


def hauteur(x, z): r = lire(relief(), x, z); return r if np.ndim(r) else float(r)
def normale(x, z, e=.9): gx, gz = (hauteur(x + e, z) - hauteur(x - e, z)) / (2 * e), (hauteur(x, z + e) - hauteur(x, z - e)) / (2 * e); return unite(np.stack([-gx, np.ones_like(gx), -gz], -1))
def sol_de(quoi): dy = PLACES[quoi][1]; return lambda x, z: hauteur(*ici(quoi, x, z)[:2]) - dy   # le terrain, vu d'un bâtiment qui n'est pas encore à sa place


# ------------------------------------------------------------------ couleurs
def verdure(x, z):
    """De 0 (sable) à 1 (herbe)."""
    n = jumelle(lambda a, b: .7 * brume(a, b, 34, 11) + .5 * brume(a, b, 13, 12) + .22 * brume(a, b, 5, 13), x, z); h = hauteur(x, z); colline = .34 * doux((h - 2.5) / 5) - .5 * (1 - doux((rect(x, z, -46, 46, 108, 206) - 1) / 14)) - .4 * (1 - doux((rect(np.abs(x), np.abs(z), 0, 52, 236, 262) - 1) / 14)) - .25 * (1 - doux((rect(x, z, -50, 50, -46, 46) - 1) / 10))
    for a, b, r, f in PRES: colline = colline + f * (1 - doux(np.hypot(np.where(z < 0, -x, x) - a, np.abs(z) - b) / r))
    s, t = (np.where(z < 0, -x, x), np.abs(z)); plage = doux((s - 128) / 16) * doux((t - PLAGE[0] + 10) / 14) * doux((PLAGE[1] + 8 - t) / 14); route = .75 * (1 - doux((aux_routes(x, z) - .4) / 4.2)); return doux((n + .41 + colline - 1.6 * plage - route) / .75) * doux(aux_champs(x, z) / 2)


def teinte_sol(x, z, ny):
    g = verdure(x, z)[..., None]; n = jumelle(lambda a, b: brume(a, b, 12, 21) * .6 + brume(a, b, 5, 22) * .4, x, z)[..., None]; m = jumelle(lambda a, b: brume(a, b, 55, 23), x, z)[..., None]; sable = coul('F0DBA2') * (1 + .05 * n); ocre = coul('E0BE86'); sec, vert = coul('D0CD78'), coul('9CC457'); q = np.clip(.62 + n * .55 + m * .5, 0, 1); h = sec * (1 - q) + vert * q; mi = sable * .5 + coul('D2CC82') * .5
    c = np.where(g < .5, sable * (1 - 2 * g) + mi * 2 * g, mi * (2 - 2 * g) + h * (2 * g - 1))
    for i, (nom, *_) in enumerate(CHAMPS): k = .85 * (1 - doux((aux_champs(x, z, slice(i, i + 1)) + .3) / 1.6))[..., None]; c = c * (1 - k) + coul('E3C06A' if nom == 'ble' else 'C99F68') * (1 + .06 * n) * k
    r = 1 - doux((aux_routes(x, z) + .3) / 1.8)[..., None]; c = c * (1 - .62 * r) + ocre * .62 * r; m = 1 - doux((hauteur(x, z) - MER + .1) / 1.6)[..., None]; return c * (1 - m) + coul('C9AE7C') * m   # sable mouillé au bord de l'eau


# ------------------------------------------------------------------ ce que cachent les bâtiments
def sous_toit(x, z):
    """Vrai dans une maison ou sur la place : leur plancher cache le sol, qui est plat à cet endroit."""
    a, b, c, d = GRANDE_PLACE; return np.any([(x > a) & (x < b) & (z > c) & (z < d) for a, b, c, d in (*EMPRISES, (a + .6, b - .6, c + .6, d - .6))], 0)


def hors(x, z):
    """Vrai là où le sol ne se voit pas, et dépasserait : sous la cour du fort, les tours et le bunker, et dans le camp, qui a le sien."""
    u, w = dans_abri(x, z); a, b = np.abs(x), np.abs(z); return ((np.abs(u) < DEMI_ABRI[0] - .8) & (np.abs(w) < DEMI_ABRI[1] - .8)) | ((a < 34) & (b < 27)) | ((a < 28) & (b < 34)) | ((a < 50) & (b < 11.5)) | (np.hypot(a - BUTTE, z) < 8) | ((a < 45.2) & (b > CAMP[2] + .8) & (b < CAMP[3] + .6))


def moitie(P, d):
    """La part d'un polygone où d est positif ; P et d ont une ligne par sommet."""
    R = []
    for i in range(len(P)):
        j = (i + 1) % len(P)
        if d[i] >= 0: R.append(P[i])
        if d[i] * d[j] < 0: R.append(P[i] + (P[j] - P[i]) * d[i] / (d[i] - d[j]))
    return np.array(R).reshape(-1, P.shape[1])


def ouvrir_abri(A, T, jeu=.1):
    """Coupe les triangles du sol au ras des murs du bunker, pour que la dune ne dépasse ni dedans, ni dans ses ouvertures. A : une ligne par sommet, x, y et z d'abord."""
    u, w = dans_abri(A[:, 0], A[:, 2]); D = np.stack([u, -u, w, -w], 1) - np.repeat(np.array(DEMI_ABRI) - jeu, 2); loin = (D[T] >= 0).all(1).any(1); neufs, n = [], A.shape[1]   # D > 0 : dehors, de ce côté-là
    for t in T[~loin]:
        reste = np.concatenate([A[t], D[t]], 1)
        for k in range(n, n + 4):
            dehors, reste = moitie(reste, reste[:, k]), moitie(reste, -reste[:, k])
            if len(dehors) > 2: neufs.append(dehors[:, :n])
            if len(reste) < 3: break
    T = [T[loin]]; A = [A]; i = len(A[0])
    for P in neufs: T.append(i + np.array([(0, k, k + 1) for k in range(1, len(P) - 1)])); A.append(P); i += len(P)
    return np.concatenate(A), np.concatenate(T)


def partager(A, T, f):
    """Coupe les triangles là où f, donné par sommet, change de signe : les sommets, les triangles où f est positif, puis les autres."""
    s = f[T] >= 0; D = np.concatenate([A, f[:, None]], 1); r, neufs, i = ([T[s.all(1)]], [T[~s.any(1)]]), [A], len(A)
    for t in T[s.any(1) & ~s.all(1)]:
        for k, q in ((1, r[0]), (-1, r[1])): P = moitie(D[t], k * D[t][:, -1]); q.append(i + np.array([(0, j, j + 1) for j in range(1, len(P) - 1)], int).reshape(-1, 3)); neufs.append(P[:, :-1]); i += len(P)
    return np.concatenate(neufs), np.concatenate(r[0]), np.concatenate(r[1])


# ------------------------------------------------------------------ dessin du sol
XS, ZS = np.linspace(-205.2, 205.2, 153), np.linspace(0, 307.8, 115)   # des cases de 2,7
TUILES = {f'{a}{b}': (i, j) for a, i in (('Ouest', slice(0, 52)), ('Centre', slice(51, 102)), ('Est', slice(101, 153))) for b, j in (('Milieu', slice(0, 58)), ('Bord', slice(57, 115)))}


def terrain(m, i, j):
    """Une tuile du sol. Sous une route pavée, il descend un peu : la chaussée le couvre sans qu'il la perce."""
    X_, Z_ = np.meshgrid(XS[i], ZS[j], indexing='ij'); H = hauteur(X_, Z_); N = normale(X_, Z_); C = teinte_sol(X_, Z_, N[..., 1]); H = H - .42 * (1 - doux((aux_routes(X_, Z_, True) + 1.6) / 1.5)) * (np.abs(Z_ - GRANDE_PLACE[2]) > 1) * (np.abs(Z_ - GRANDE_PLACE[3]) > 1)
    V = np.stack([X_, H, Z_], -1).reshape(-1, 3); a, b = X_.shape; q = np.arange(a * b).reshape(a, b); croise = np.abs(H[:-1, :-1] - H[1:, 1:]) > np.abs(H[1:, :-1] - H[:-1, 1:]); p, q, r, s = q[:-1, :-1], q[1:, :-1], q[1:, 1:], q[:-1, 1:]
    T = np.concatenate([np.stack([p, q, np.where(croise, s, r)], -1).reshape(-1, 3), np.stack([np.where(croise, q, p), r, s], -1).reshape(-1, 3)])
    A, T = ouvrir_abri(np.concatenate([V, N.reshape(-1, 3), C.reshape(-1, 3)], 1), T); V, n, C = A[:, :3], A[:, 3:6], A[:, 6:]; c = V[T].mean(1); T = T[~hors(c[:, 0], c[:, 2]) & ~sous_toit(V[:, 0], V[:, 2])[T].all(1) & (V[T][:, :, 1].max(1) > MER - 4)]; pente = normale(V[:, 0], V[:, 2], 2.)[:, 1] - np.where((hors_cote(V[:, 0], V[:, 2]) > -11) | (V[:, 2] > pied_crete(V[:, 0]) - 2), .79, .45); A, doux_, raide = partager(A, T, pente); V, n, C = A[:, :3], A[:, 3:6], A[:, 6:]   # la roche affleure aux falaises ; ailleurs, les talus restent en terre
    m.ajouter('Terre', V, n, doux_, teinte=C, uv=V[:, [0, 2]] * SERRE / 17); m.ajouter('Roche', V, n, raide, teinte=np.clip(C * .35 + coul('E3CFA8') * .72, 0, 1.1), uv=np.stack([V[:, 0] + V[:, 2], -V[:, 1]], 1) * SERRE / 30)


def chaussee(m, P, larg, dans, graine=0):
    """Route de pavés blonds, un peu bombée, aux bords mangés par la terre. dans : garder ce point (x, z) ?"""
    g = np.random.default_rng(graine); L = lisser(P, 2.4); k = len(L); ok = np.array([dans(*p) for p in (L[1:] + L[:-1]) / 2])
    if not ok.any(): return
    d = unite(np.gradient(L, axis=0)); n = np.stack([-d[:, 1], d[:, 0]], 1); r = [lisse1(np.interp(np.arange(k), np.arange(0, k + 12, 5), g.uniform(-.7, .5, len(np.arange(0, k + 12, 5)))), 2) * np.clip(np.minimum(np.arange(k), np.arange(k)[::-1]) / 2, 0, 1) for _ in (0, 1)]; w = larg / 2
    v = np.stack([-w - .7 + r[0], -w + r[0], np.full(k, -w * .62), np.full(k, -w * .22), np.full(k, w * .22), np.full(k, w * .62), w - r[1], w + .7 - r[1]], 1); Q = L[:, None] + n[:, None] * v[..., None]; H = hauteur(Q[..., 0], Q[..., 1]) + np.array([-.34, .05, .10, .13, .13, .10, .05, -.34]); V = np.stack([Q[..., 0], H, Q[..., 1]], -1)
    i = np.arange(k * 8).reshape(k, 8); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1)[ok].reshape(-1, 4); s = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]; b = brume(Q[..., 0], Q[..., 1], 11, graine + 3) * .6 + brume(Q[..., 0], Q[..., 1], 4, graine + 4) * .4; bord = np.array([1, .55, .12, 0, 0, .12, .55, 1])[None, :, None]; C = (coul('EADBB6') * (1 + .09 * b)[..., None]) * (1 - bord) + coul('D2B27C') * bord
    m.ajouter('Paves', V, normale(Q[..., 0], Q[..., 1]), np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]], teinte=C.reshape(-1, 3), uv=np.stack([v, np.broadcast_to(s[:, None], v.shape)], -1).reshape(-1, 2) * SERRE / 16)


def herbes(m, x0, x1, z0, z1, graine, n=1000):
    """Touffes d'herbe là où c'est vert, et par endroits des fleurs des champs."""
    g = np.random.default_rng(graine); x, z = g.uniform(x0, x1, n), g.uniform(z0, z1, n); v = verdure(x, z); garde = (g.random(n) < .85 * v ** 1.6) & ~hors(x, z) & ~sous_toit(x, z) & (aux_routes(x, z) > .5) & (aux_champs(x, z) > 1) & (normale(x, z)[:, 1] > .84) & (hors_cote(x, z) < -4) & (rect(np.abs(x), z, 0, 52, 0, 46) > .5) & (z < pied_crete(x) - 1); x, z = x[garde], z[garde]; f = brume(x, z, 26, 41) > .3
    brins(m, x[~f], z[~f], hauteur(x[~f], z[~f]), graine, (.3, .62), (.55, 1.15), n=5)
    if f.any(): fleurs_des_champs(m, x[f], z[f], graine + 1)


def fleurs_des_champs(m, X_, Z_, graine):
    """Coquelicots, boutons d'or et bleuets, par bouquets d'une même couleur."""
    g = np.random.default_rng(graine); V, N, C, T = [], [], [], []
    for x, z in zip(X_, Z_):
        c = coul(('D9483A', 'D9483A', 'F1C53E', 'F6EFE0', '6F86D6')[int(g.integers(5))]); n = int(g.integers(5, 10)); a = g.uniform(0, 6.3, n); d = 1.7 * np.sqrt(g.random(n)); px, pz = x + d * np.cos(a), z + d * np.sin(a); y = hauteur(px, pz)
        for p, q, s, b in zip(px, pz, y, a):
            h, r, k = g.uniform(.35, .75), g.uniform(.11, .16), len(V); u = np.array([cos(b), 0, sin(b)]); o = np.array([p, s - .05, q]); t = o + Y * h; F = [t + np.array([r * cos(b + i * 1.2566), .13, r * sin(b + i * 1.2566)]) for i in range(5)]   # en coupe : elles se voient aussi de côté
            V += [o - u * .04, o + u * .04, t, t - Y * .05, *F]; N += [Y] * 9; C += [coul('6E9A45')] * 3 + [c * .45] + [c] * 5; T += [(k, k + 1, k + 2), (k, k + 2, k + 1), *((k + 3, k + 4 + i, k + 4 + (i + 1) % 5) for i in range(5)), *((k + 3, k + 4 + (i + 1) % 5, k + 4 + i) for i in range(5))]
    if V: m.mat.setdefault('Lisse', []).append((np.array(V) * m.e @ m.R.T + m.O, np.array(N) @ m.R.T, np.full((len(V), 2), .5), np.clip(np.array(C), 0, 1.2), np.array(T)))


def rangs(m, mat, x0, x1, z0, z1, pas, larg, haut, pied, dessus, graine):
    """Des plantes en longs rangs bombés qui suivent le relief. pied, dessus : leurs teintes."""
    g = np.random.default_rng(graine); x = np.linspace(x0, x1, int((x1 - x0) / 1.4) + 1)[:, None]; p, q = np.array([-1., -.8, 0, .8, 1.]), np.array([-.12, .62, 1., .62, -.12])
    for z in np.arange(z0 + pas / 2, z1, pas): a, b = 1 + .22 * g.uniform(-1, 1, (len(x), 5)), 1 + .3 * g.uniform(-1, 1, (len(x), 1)); a[[0, -1]] *= .35; z_ = z + larg / 2 * p * b; t = np.clip(q * a, 0, 1)[..., None]; nappe(m, np.stack([np.broadcast_to(x, z_.shape), hauteur(np.broadcast_to(x, z_.shape), z_) + haut * q * a, z_], -1), mat, coul(pied) * (1 - t) + coul(dessus) * t * (.9 + .2 * g.random((len(x), 5, 1))), envers=True)


def champ(m, nom, x0, x1, z0, z1, graine):
    """Un champ cultivé : du blé mûr, des rangs de vigne sur leurs piquets, ou de la lavande."""
    g = np.random.default_rng(graine)
    if nom == 'ble': x, z = np.meshgrid(np.arange(x0 + .8, x1, 1.75), np.arange(z0 + .8, z1, 1.75)); x, z = x.ravel() + g.uniform(-.5, .5, x.size), z.ravel() + g.uniform(-.5, .5, x.size); brins(m, x, z, hauteur(x, z), graine, (.16, .42), (1.05, 1.5), ('E5BE58', 'EDCF78', 'D9AC48'), 5)
    elif nom == 'lavande': rangs(m, 'Feuillage', x0, x1, z0, z1, 2.25, 1.2, .5, '7C8A5C', 'A3AD86', graine); x, z = np.meshgrid(np.arange(x0 + .5, x1, .85), np.arange(z0 + 1.125, z1, 2.25)); x, z = x.ravel() + g.uniform(-.25, .25, x.size), z.ravel() + g.uniform(-.2, .2, x.size); brins(m, x, z, hauteur(x, z) + .2, graine, (.3, .6), (.6, 1.), ('9C84D4', '8A70C6', 'B09BE0'), 7)
    else: rangs(m, 'Feuillage', x0, x1, z0, z1, 3.6, 1.25, 1.35, '6E8E46', 'A5CC62', graine); [tuyau(m, [(x, hauteur(x, z) - .3, z), (x, hauteur(x, z) + 1.75, z)], .09, 'Bois', '8A603C', 4) for z in np.arange(z0 + 1.8, z1, 3.6) for x in np.linspace(x0 + .4, x1 - .4, 5)]


def appui(x, z):
    """Hauteur, en studs, du volume de sol sous un point du plan : là où les pieds se posent."""
    s = -1 if z < 0 else 1; x, z = x * s, z * s; D = dalles(); D = D[(D[:, 0] <= x) & (D[:, 1] >= x) & (D[:, 2] <= z) & (D[:, 3] >= z)]; return round(float((D[:, 4] + D[:, 5] * (x - (D[:, 0] + D[:, 1]) / 2) + D[:, 6] * (z - (D[:, 2] + D[:, 3]) / 2)).max()), 2)


def collisions_sol(m, ep=2.5, bord=.3):
    """Le terrain de la moitié sud en volumes, déjà à la taille du jeu. Une dalle penchée mord un peu sur ses voisines, surtout
    si elle penche dans les deux sens, car elle est alors de travers : pas de fente."""
    for x0, x1, z0, z1, h, gx, gz in dalles():
        lx, lz = (x1 - x0) * KX, (z1 - z0) * KZ; gx, gz = gx / KX, gz / KZ; mat = 'Rock' if hypot(gx, gz) > 1 else 'Sand'
        if abs(gx) * lx + abs(gz) * lz < .12: m.bloc(x0 * KX, x1 * KX, h - ep, h, z0 * KZ, z1 * KZ, mat); continue
        n, t = unite((-gx, 1, -gz)), unite((1, gx, 0)); m.bloc_libre(np.array([(x0 + x1) / 2 * KX, h, (z0 + z1) / 2 * KZ]) - n * ep / 2, (lx * hypot(1, gx) + bord + min(.5, abs(gx * gz) / (1 + gx * gx) * lz / 2) * 2, ep, lz * hypot(1, gz) * hypot(1, gx * gz / (1 + gx * gx)) + bord), np.stack([t, n, np.cross(t, n)], 1), mat)


def les_sols():
    """Les tuiles de la moitié sud ; les mêmes servent, tournées, à la moitié nord. Les volumes sont tous dans la première."""
    r = []
    for n, (nom, (i, j)) in enumerate(TUILES.items()):
        m = Modele(f'Sol{nom}'); terrain(m, i, j); x0, x1, z0, z1 = XS[i][0], XS[i][-1], ZS[j][0], ZS[j][-1]
        for k, (P, l, g) in enumerate(ROUTES):
            if g == RUE: chaussee(m, P, l, lambda x, z: x0 <= x < x1 and z0 <= z < z1, 90 + k)
        herbes(m, x0, x1, z0, min(z1, 262), 5 + n); [champ(m, *q, 60 + k) for k, q in enumerate(CHAMPS) if x0 <= q[1] < x1 and z0 <= q[3] < z1]; agrandir(m); r.append(m)
    collisions_sol(r[0]); return r
