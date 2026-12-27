"""Le terrain de Fort-Fracas : une île sculptée (butte du fort, buttes du phare et du moulin, dune du bunker, plage, falaises), ses
chemins de sable et sa rue. Tout est défini pour la moitié sud ; la moitié nord est la même, tournée de 180°.
Comme tout ce qui se bâtit ici, il est écrit avec les mesures du plan, puis agrandi (voir fort_regles)."""
from fort_outils import *

# ------------------------------------------------------------------ emprises (x0, x1, z0, z1), moitié sud
H0, H1, H2 = 4., 16., 26.                     # cour du fort, remparts, terrasse des rotondes
AUBERGE, FORGE = (-25, -7, 66, 87), (7, 25, 60, 78)
PORCHE, EPICERIE = (-52, -33, 72, 87), (33, 52, 70, 87)
HAMEAU = [(65, 76, 74.5, 85.5), (79, 91, 46, 58), (63, 72, 29.5, 38.5)]   # la deuxième se visite
BASE = (-46, 46, 97, 122)
BUTTE, R_BUTTE = 86., 17.                     # phare à l'est, moulin à l'ouest
ABRI = (-76., 50., -45.)                      # le bunker : centre et angle ; il regarde le nord-est
DEMI_ABRI = (9.5, 7.)
CHAPELLE, PETIT_FORT = (-80, -67.5, 66, 84), (-99, -87, 70, 82)
EMPRISES = [AUBERGE, FORGE, PORCHE, EPICERIE, CHAPELLE, PETIT_FORT, *HAMEAU]
PLAGE = (92., 18., 88.)                       # début de la pente, puis d'où à où en z
MER = EAU / KY                                # le niveau de l'eau, sur le plan

RUE = 1                                       # la rue goudronnée, devant le camp ; les autres sont en sable tassé
ROUTES = [  # points, largeur : moitié sud
    ([(0, 97.6), (0, 86), (.6, 72), (0, 58), (0, 46), (0, 35)], 10.5),
    ([(-99, 90.5), (-80, 92.4), (-58, 91.6), (-30, 92.6), (0, 92.2), (30, 92.6), (58, 91.8), (80, 92.6), (96, 90.6)], 8.6),
    ([(57.5, 89), (59.5, 78), (57.4, 66), (62.5, 50), (74.5, 41), (76.2, 29), (69.5, 20), (66.6, 10), (66, 0)], 7.),
    ([(-57.5, 89), (-58.4, 76), (-61.5, 62), (-59.6, 48), (-63.6, 33), (-68, 21), (-66.4, 10), (-66, 0)], 7.),
    ([(-64, 5.5), (-58, 3.4), (-50.5, 2.6)], 5.4), ([(64, 5.5), (58, 4.4), (52.5, 3.4)], 5.4),
    ([(60.5, 54.5), (44, 50.5), (22, 52.6), (0, 52.4), (-22, 53), (-44, 51.4), (-59.8, 49.5)], 6.2)]


# ------------------------------------------------------------------ bruit
def brume(x, z, pas, graine=0):
    """Bruit doux entre -1 et 1, dont les taches font « pas » studs."""
    r = np.random.default_rng(graine).uniform(-1, 1, (64, 64)); x, z = np.asarray(x, float) / pas, np.asarray(z, float) / pas; i, j = np.floor(x).astype(int), np.floor(z).astype(int); u, v = doux(x - i), doux(z - j); q = lambda a, b: r[(i + a) % 64, (j + b) % 64]; return (q(0, 0) * (1 - u) + q(1, 0) * u) * (1 - v) + (q(0, 1) * (1 - u) + q(1, 1) * u) * v


def jumelle(f, x, z, l=14.):
    """Rend f identique des deux côtés de la ligne du milieu, où les deux moitiés se touchent."""
    w = doux(np.abs(z) / l); a = f(x, z); return np.where(w >= 1, a, a * w + (1 - w) * .5 * (a + f(-x, -z)))


def rect(x, z, x0, x1, z0, z1): return np.hypot(np.maximum(np.maximum(x0 - x, x - x1), 0), np.maximum(np.maximum(z0 - z, z - z1), 0))


def distance(x, z, P):
    """Distance à une ligne brisée."""
    P = np.asarray(P, float); d = np.full(np.shape(x), 1e9)
    for a, b in zip(P, P[1:]): v = b - a; t = np.clip(((x - a[0]) * v[0] + (z - a[1]) * v[1]) / (v @ v), 0, 1); d = np.minimum(d, np.hypot(x - a[0] - t * v[0], z - a[1] - t * v[1]))
    return d


LIGNES = [(lisser(P, 4.), l) for P, l in ROUTES]
def aux_routes(x, z): return np.min([distance(x, z, P) - l / 2 for P, l in LIGNES], 0)
def aux_maisons(x, z): return np.min([rect(x, z, *e) for e in (*EMPRISES, BASE, (-26, 26, 56, 90))], 0)
def dans_abri(x, z): a = radians(-ABRI[2]); u, w = x - ABRI[0], z - ABRI[1]; return u * cos(a) + w * sin(a), -u * sin(a) + w * cos(a)   # repère du bunker


# ------------------------------------------------------------------ relief
def _sud(x, z):
    fort = 4 * (1 - doux(rect(x, z, -48, 48, -44, 44) / 10)); butte = 5 * (1 - doux((np.hypot(np.abs(x) - BUTTE, z) - R_BUTTE) / 10)); h = np.maximum(fort, butte)
    creux = doux((np.minimum(aux_routes(x, z), aux_maisons(x, z)) - 1) / 7) * (1 - doux(h / .6)); h = h + creux * jumelle(lambda a, b: .75 * brume(a, b, 15, 3) + .3 * brume(a, b, 7, 4), x, z)
    u, w = dans_abri(x, z); h = np.maximum(h, 7.4 * (1 - doux((np.hypot(np.maximum(np.maximum(-15 - u, u + 6), 0), np.maximum(np.abs(w + .5) - 4.5, 0)) - .5) / 9)))   # la dune contre le bunker ; elle reste sous sa fente de tir
    d, a, b = PLAGE; plage = doux((z - a) / 11) * doux((b - z) / 9) * (x > 0); pente = -.285 * np.maximum(x - d, 0) - .02 * np.maximum(x - 104, 0) ** 1.4; bord = np.abs(x) - 100.6 - 1.4 * jumelle(lambda p, q: brume(p * 0, q, 9, 8), x, z); falaise = h - 14 * doux(bord / 6.5)
    return np.where(x > d - 4, falaise * (1 - plage) + (np.minimum(h, .4) * doux((d + 6 - x) / 8) + pente) * plage, falaise)


def hauteur(x, z):
    """Hauteur du sol, partout sur l'île."""
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); s = np.where(z < 0, -1., 1.); r = _sud(np.atleast_1d(x * s), np.atleast_1d(z * s)); return r if np.ndim(x) else float(r[0])


def normale(x, z, e=.6): gx, gz = (hauteur(x + e, z) - hauteur(x - e, z)) / (2 * e), (hauteur(x, z + e) - hauteur(x, z - e)) / (2 * e); return unite(np.stack([-gx, np.ones_like(gx), -gz], -1))


def verdure(x, z):
    """De 0 (sable) à 1 (herbe)."""
    n = jumelle(lambda a, b: .8 * brume(a, b, 21, 11) + .45 * brume(a, b, 9, 12) + .2 * brume(a, b, 4, 13), x, z); champ = .55 * (1 - doux((rect(x, z, -104, -64, 20, 84) - 2) / 16)); butte = .35 * (1 - doux((np.hypot(np.abs(x) - BUTTE, z) - 14) / 16)); fort = .35 * (1 - doux((rect(x, z, -52, 52, -48, 48) - 2) / 8))
    d, a, b = PLAGE; plage = doux((x - d + 12) / 10) * doux((z - a + 6) / 9) * doux((b + 4 - z) / 8); ville = .5 * (1 - doux((rect(x, z, -30, 30, 54, 97) - 1) / 8)); route = .55 * (1 - doux((aux_routes(x, z) - .6) / 3.2)); return doux((n + .08 + champ + butte + fort - 1.6 * plage - ville - route) / .75)


def teinte_sol(x, z, ny):
    g = verdure(x, z)[..., None]; n = jumelle(lambda a, b: brume(a, b, 12, 21) * .6 + brume(a, b, 5, 22) * .4, x, z)[..., None]; sable = coul('F3DFA6') * (1 + .05 * n); ocre = coul('E6C68E'); sec, vert = coul('D3D07E'), coul('A3C75C'); q = np.clip(.5 + n * .8, 0, 1); h = sec * (1 - q) + vert * q; mi = sable * .5 + coul('D8CF88') * .5
    c = np.where(g < .5, sable * (1 - 2 * g) + mi * 2 * g, mi * (2 - 2 * g) + h * (2 * g - 1)); r = 1 - doux((aux_routes(x, z) - .1) / 1.5)[..., None]; c = c * (1 - .55 * r) + ocre * .55 * r; m = 1 - doux((hauteur(x, z) - MER + .1) / 1.6)[..., None]; return c * (1 - m) + coul('C9AE7C') * m   # sable mouillé au bord de l'eau


def sous_toit(x, z):
    """Vrai dans une maison : son plancher cache le sol, qui est plat à cet endroit."""
    return np.any([(x > a) & (x < b) & (z > c) & (z < d) for a, b, c, d in EMPRISES], 0)


def hors(x, z):
    """Vrai là où le sol ne se voit pas, et dépasserait : sous la cour du fort, les buttes et le bunker."""
    u, w = dans_abri(x, z); r = (np.abs(u) < DEMI_ABRI[0] - .8) & (np.abs(w) < DEMI_ABRI[1] - .8); return r | ((np.abs(x) < 34) & (np.abs(z) < 27)) | ((np.abs(x) < 28) & (np.abs(z) < 34)) | ((np.abs(x) < 50) & (np.abs(z) < 11.5)) | (np.hypot(np.abs(x) - BUTTE, z) < 8)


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


BANDES = dict(Ouest=(-124, -40), Centre=(-40, 40), Est=(40, 124))
def terrain(m, x0, x1, pas=2.5):
    X_, Z_ = np.meshgrid(np.linspace(x0, x1, round((x1 - x0) / pas) + 1), np.linspace(0, 99, 41), indexing='ij'); H = hauteur(X_, Z_); N = normale(X_, Z_); V = np.stack([X_, H, Z_], -1).reshape(-1, 3); a, b = X_.shape; i = np.arange(a * b).reshape(a, b); croise = np.abs(H[:-1, :-1] - H[1:, 1:]) > np.abs(H[1:, :-1] - H[:-1, 1:]); p, q, r, s = i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]
    T = np.concatenate([np.stack([p, q, np.where(croise, s, r)], -1).reshape(-1, 3), np.stack([np.where(croise, q, p), r, s], -1).reshape(-1, 3)])
    A, T = ouvrir_abri(np.concatenate([V, N.reshape(-1, 3), teinte_sol(X_, Z_, N[..., 1]).reshape(-1, 3)], 1), T); V, n, C = A[:, :3], A[:, 3:6], A[:, 6:]; c = V[T].mean(1); T = T[~hors(c[:, 0], c[:, 2]) & ~sous_toit(V[:, 0], V[:, 2])[T].all(1) & (V[T][:, :, 1].max(1) > MER - 5)]; c = V[T].mean(1); u, w = dans_abri(c[:, 0], c[:, 2]); raide = (n[T][:, :, 1].mean(1) < .80) & ~((np.abs(u + 6) < 22) & (np.abs(w) < 19) & (c[:, 0] > -97))   # la dune reste en sable
    m.ajouter('Terre', V, n, T[~raide], teinte=C, uv=V[:, [0, 2]] * SERRE / 17); m.ajouter('Roche', V, n, T[raide], teinte=np.clip(C * .35 + coul('E3CFA8') * .72, 0, 1.1), uv=np.stack([V[:, 0] + V[:, 2], -V[:, 1]], 1) * SERRE / 30)


def pente(m, x, z, c):
    """Dalle penchée sous une case du terrain ; au bord du bunker, plusieurs petites, pour ne pas dépasser dedans."""
    u, w = dans_abri(*np.meshgrid(np.linspace(x, x + c, 5), np.linspace(z, z + c, 5), indexing='ij')); dedans = (np.abs(u) < DEMI_ABRI[0] - .3) & (np.abs(w) < DEMI_ABRI[1] - .3)
    if dedans.any() and c > .6: [pente(m, x + i, z + j, c / 2) for i in (0, c / 2) for j in (0, c / 2)]
    elif not dedans.any(): q = hauteur(*np.meshgrid([x, x + c], [z, z + c], indexing='ij')) * KY; dalle_penchee(m, (x + c / 2) * KX, (z + c / 2) * KZ, c * KX, q, 'Rock' if q.max() - q.min() > c * KX else 'Sand', bord=.35 if c > 2 else .1)


def collisions_sol(m, x0, x1, c=4.):
    """Le terrain en volumes, déjà à la taille du jeu : de grandes dalles là où c'est plat, des dalles penchées ailleurs."""
    X_, Z_ = np.meshgrid(np.arange(x0, x1 + .1, c), np.arange(0, 100.1, c), indexing='ij'); H = hauteur(X_, Z_) * KY; a, b = X_.shape; plat = {}
    for i in range(a - 1):
        for j in range(b - 1):
            q = H[i:i + 2, j:j + 2]
            if q.max() < EAU - 5: continue
            if q.max() - q.min() < .16: plat.setdefault(round(float(q.mean()) * 20) / 20, set()).add((i, j))
            else: pente(m, X_[i, j], Z_[i, j], c)
    for y, libre in plat.items():
        while libre:
            i, j = min(libre, key=lambda q: (q[1], q[0])); k = i
            while (k + 1, j) in libre: k += 1
            l = j
            while all((p, l + 1) in libre for p in range(i, k + 1)): l += 1
            libre -= {(p, q) for p in range(i, k + 1) for q in range(j, l + 1)}; m.bloc(X_[i, 0] * KX, (X_[k, 0] + c) * KX, y - 2, y, Z_[0, j] * KZ, (Z_[0, l] + c) * KZ, 'Sand')


def herbes(m, x0, x1, graine, n=320):
    """Quelques touffes là où c'est vert."""
    g = np.random.default_rng(graine); x, z = g.uniform(max(x0, -101), min(x1, 101), n), g.uniform(1, 96, n); v = verdure(x, z); garde = (g.random(n) < .75 * v ** 1.5) & ~hors(x, z) & ~sous_toit(x, z) & (aux_routes(x, z) > .4) & (normale(x, z)[:, 1] > .85) & ((np.abs(x) > 40) | (z > 45)); x, z = x[garde], z[garde]; brins(m, x, z, hauteur(x, z), graine)


def sols(nom, s):
    """Une des trois bandes de la moitié sud."""
    x0, x1 = BANDES[nom]; m = Modele(f'Sol{nom}{s["nom"]}'); terrain(m, x0, x1); goudron(m, *ROUTES[RUE], hauteur, lambda x, z: x0 <= x < x1, 90); herbes(m, x0, x1, 5 + len(nom)); agrandir(m); collisions_sol(m, x0, x1); return m


def les_sols(s): return [sols(n, s) for n in BANDES]
