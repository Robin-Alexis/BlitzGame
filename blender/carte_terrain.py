"""Le sol d'une île, pour toutes les maps qui en ont une : bruits, distances, et la classe Sol.

Tout est défini pour la moitié sud ; la moitié nord est la même, tournée de 180°. Le relief est calculé une fois, sur une grille d'une unité du
plan, puis lu par tous : le dessin du sol, ses volumes, les objets posés, la mini-carte. Fort-Fracas a son propre sol (fort_terrain.py), à cause
de son bunker enterré ; il se sert des mêmes bruits et des mêmes distances."""
from functools import cached_property
from fort_outils import *

MER = EAU / KY                                # le niveau de l'eau, sur le plan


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
def deux_cotes(f, x, z): return f(x, z), f(-x, -z)      # une chose, et sa jumelle de l'autre moitié


def lisse1(v, n):
    """Moyenne glissante, deux fois ; les bouts ne bougent pas."""
    for _ in range(2): q = np.r_[2 * v[0] - v[n:0:-1], v, 2 * v[-1] - v[-2:-n - 2:-1]]; v = np.convolve(q, np.ones(2 * n + 1) / (2 * n + 1), 'valid')
    return v


# ------------------------------------------------------------------ couper des triangles
def moitie(P, d):
    """La part d'un polygone où d est positif ; P et d ont une ligne par sommet."""
    R = []
    for i in range(len(P)):
        j = (i + 1) % len(P)
        if d[i] >= 0: R.append(P[i])
        if d[i] * d[j] < 0: R.append(P[i] + (P[j] - P[i]) * d[i] / (d[i] - d[j]))
    return np.array(R).reshape(-1, P.shape[1])


def partager(A, T, f):
    """Coupe les triangles là où f, donné par sommet, change de signe : les sommets, les triangles où f est positif, puis les autres."""
    s = f[T] >= 0; D = np.concatenate([A, f[:, None]], 1); r, neufs, i = ([T[s.all(1)]], [T[~s.any(1)]]), [A], len(A)
    for t in T[s.any(1) & ~s.all(1)]:
        for k, q in ((1, r[0]), (-1, r[1])): P = moitie(D[t], k * D[t][:, -1]); q.append(i + np.array([(0, j, j + 1) for j in range(1, len(P) - 1)], int).reshape(-1, 3)); neufs.append(P[:, :-1]); i += len(P)
    return np.concatenate(neufs), np.concatenate(r[0]), np.concatenate(r[1])


# ------------------------------------------------------------------ le sol
class Sol:
    """Le sol d'une île. Chaque map en fait sa sorte : elle donne sa côte, ses chemins, et dit la hauteur qu'elle veut (dessiner), sa couleur
    (teinte), où l'on ne le voit pas (cache) et où personne ne va (desert)."""
    COTE = []                                 # z, puis demi-largeur à l'ouest et à l'est
    BOUT = 302.                               # où l'île finit, au sud
    ROUTES = []                               # points, largeur : moitié sud
    TUILES = 3, 2                             # morceaux du dessin, en x et en z
    ROCHE, TERRE, SECHE = 'E3CFA8', 'Terre', 0.   # teinte des falaises ; matière du sol ; en dessous de cette hauteur, en studs au-dessus de l'eau, un fond de rivière
    MELE = .35, .72                           # dans la couleur d'une falaise : la part du sol d'à côté, et celle de la roche
    ECART, PIRE, VIDE = .28, .95, 12          # studs entre une dalle et le relief voulu, là où l'on marche, en moyenne et au pire ; cases d'un pas qu'une dalle du bord couvre au-delà de la côte

    def __init__(s):
        s.GX, s.GZ = np.arange(-212., 213.), np.arange(0., 317.); s.XS, s.ZS = np.linspace(-205.2, 205.2, 153), np.linspace(0, 307.8, 115)   # la grille du relief ; celle du dessin, aux cases de 2,7
        s.LIGNES = [(lisser(P, 3.), l) for P, l in s.ROUTES]; s.grille = np.meshgrid(s.GX, s.GZ, indexing='ij')

    # ---- à donner par la map
    def dessiner(s, x, z): raise NotImplementedError
    def teinte(s, x, z, ny): return np.broadcast_to(coul('B7C75C'), (*np.shape(x), 3))
    def cache(s, x, z): return np.zeros(np.shape(x), bool)
    def desert(s, x, z): return np.zeros(np.shape(x), bool)

    # ---- outils
    def lire(s, H, x, z):
        """Lit une grille en un point ; au nord, c'est la moitié sud tournée."""
        x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); q = np.where(z < 0, -1., 1.); u, w = np.clip(x * q - s.GX[0], 0, len(s.GX) - 1.001), np.clip(z * q - s.GZ[0], 0, len(s.GZ) - 1.001); i, j = u.astype(int), w.astype(int); a, b = u - i, w - j
        return (H[i, j] * (1 - a) + H[i + 1, j] * a) * (1 - b) + (H[i, j + 1] * (1 - a) + H[i + 1, j + 1] * a) * b

    def vers(s, x, z, L, marge=60.):
        """Distance au bord de la plus proche de ces lignes (points, largeur) et de leurs jumelles."""
        r = np.full(np.shape(x), marge)
        for P, l in L:
            for q in (P, -P):
                (a, c), (b, d) = q.min(0) - marge, q.max(0) + marge; k = (x >= a) & (x <= b) & (z >= c) & (z <= d)
                if k.any(): r[k] = np.minimum(r[k], distance(x[k], z[k], q) - l / 2)
        return r

    @cached_property
    def _routes(s): return s.vers(*s.grille, s.LIGNES)
    def aux_routes(s, x, z): return s.lire(s._routes, x, z)

    def hors_cote(s, x, z):
        """Distance au bord de l'île, comptée vers le large."""
        q = np.array(s.COTE, float); l = np.where(x < 0, np.interp(z, q[:, 0], q[:, 1]), np.interp(z, q[:, 0], q[:, 2])); f = lambda a, b: 3.4 * brume(a * 0 + 7 * np.sign(a), b, 19, 8) + 1.6 * brume(a * 0 + 7 * np.sign(a), b, 8, 9); return np.maximum(np.abs(x) - l - jumelle(f, x, z), z - s.BOUT - 2.5 * brume(x, x * 0, 12, 35))

    def bosses(s, h, x, z, collines):
        """Ajoute des collines (x, z, demi-axes, hauteur, angle), longues et douces, et leurs jumelles."""
        for cx, cz, rx, rz, ht, a in collines:
            c, n = cos(radians(a)), sin(radians(a)); f = lambda p, q: (lambda p, q: ht * (1 - doux(np.hypot(((p - cx) * c + (q - cz) * n) / rx, (-(p - cx) * n + (q - cz) * c) / rz))))(p + 7 * brume(p, q, 37, 5), q + 7 * brume(p, q, 37, 6)); h = h + sum(deux_cotes(f, x, z))
        return h

    def aplanir(s, h, x, z, plateaux):
        """Met à plat le terrain sous un quartier : rectangle, hauteur, largeur du raccord."""
        for e, y, l in plateaux:
            for k in deux_cotes(lambda a, b: 1 - doux(rect(a, b, *e) / l), x, z): h = h * (1 - k) + y * k
        return h

    def entailler(s, h, x, z, bord=10.):
        """Les chemins : à plat en travers, adoucis en long ; ils entaillent les collines."""
        for P, l in s.LIGNES:
            n = max(2, round(len(P) / 40 * 6)); y = lisse1(s.lire(h, *P.T), min(n, len(P) // 3))
            for sg in (1, -1):
                Q = P * sg; (a, c), (b, d) = Q.min(0) - 20, Q.max(0) + 20
                if d < 0: continue
                k = np.ix_((s.GX >= a) & (s.GX <= b), (s.GZ >= c) & (s.GZ <= d)); e, t = suivre(x[k], z[k], Q); k_ = 1 - doux((e - l / 2 + 1.) / bord); h[k] = h[k] * (1 - k_) + np.interp(t, np.arange(len(P)), y) * k_
        return h

    @cached_property
    def voulu(s): return s.dessiner(*(q.copy() for q in s.grille))      # la hauteur voulue, sur la grille

    # ---- volumes : il en faut le moins possible, sans que ça se sente
    @cached_property
    def dalles(s):
        """Le sol en dalles, plates ou penchées : une ligne x0, x1, z0, z1, hauteur au milieu, pente en x, pente en z (hauteurs en studs). On coupe
        l'île en deux là où les deux moitiés collent le mieux au relief, et ainsi de suite, jusqu'à ce qu'une dalle suffise : larges dans les prés,
        longues contre les talus. Au bord du vide, une dalle s'arrête sur une ligne de la maille dessinée : sinon, le dessin plongerait avant elle,
        et l'on marcherait sur rien."""
        GX, GZ = s.GX, s.GZ; x, z = np.meshgrid(GX[:-1] + .5, GZ[:-1] + .5, indexing='ij'); H = np.maximum(s.lire(s.voulu, x, z) * KY, EAU - 5); raide = np.hypot(np.gradient(H, axis=0) / KX, np.gradient(H, axis=1) / KZ); large = s.hors_cote(x, z)
        W = np.where((large > -7) & (raide > 1.1) | (raide > 1.3) | (H < EAU - .5) & (large > -4), .05, 1.); W[(large > 3) & (H < EAU - 2) | s.desert(x, z)] = 0; W[(large > -4) & (raide > 1.4)] = 0; plein = W > 0   # on marche partout, sauf sur les talus raides ; pas de sol sur la falaise, ni là où personne ne va
        X0, X1, Z0, Z1 = (np.isin(np.arange(len(G)), np.ceil(L - G[0] - 1e-6) if vers < 0 else np.floor(L - G[0] + 1e-6)) for G, L in ((GX, s.XS), (GZ, s.ZS)) for vers in (-1, 1)); LX = np.where(GX > 0, X1, X0)   # où couper une dalle dont le vide est à l'ouest, à l'est, au nord ou au sud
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
        I = np.zeros((10, len(GX), len(GZ))); I[:, 1:, 1:] = (np.stack([np.ones_like(H), x, z, x * x, z * z, x * z, H, x * H, z * H, H * H]) * W).cumsum(1).cumsum(2)
        def plan(*q):
            """Le plan qui colle le mieux au relief dans un rectangle (ou plusieurs d'un coup) : poids, milieu, hauteur, pentes, somme des écarts au carré."""
            a, b, c, d = np.broadcast_arrays(*map(np.atleast_1d, q)); t = I[:, b, d] - I[:, a, d] - I[:, b, c] + I[:, a, c]; n = np.maximum(t[0], 1e-6); mx, mz, mh = t[1] / n, t[2] / n, t[6] / n; a, b, c = t[3] / n - mx ** 2 + .02, t[4] / n - mz ** 2 + .02, t[5] / n - mx * mz; p, q = t[7] / n - mx * mh, t[8] / n - mz * mh; d = np.maximum(a * b - c * c, 1e-9); gx, gz = (p * b - q * c) / d, (q * a - p * c) / d
            return t[0], mx, mz, mh, gx, gz, np.maximum(t[9] / n - mh ** 2 - gx * p - gz * q, 0) * t[0]
        n_plan = lambda *q: float(plan(*q)[6][0]); pile, r = [(0, len(GX) - 1, 0, len(GZ) - 1)], []
        while pile:
            a, b, c, d = A = pile.pop(); w = plein[a:b, c:d]
            if not w.any(): continue
            i, j = np.where(w.any(1))[0], np.where(w.any(0))[0]; a, b, c, d = a + i[0], a + i[-1] + 1, c + j[0], c + j[-1] + 1; cote = (large[a:b, c:d] > -8).any()
            if cote:
                (a, b, c, d), coupe = border((a, b, c, d), A)
                if coupe and n_plan(a, b, c, d) <= s.ECART ** 2 * (b - a) * (d - c): pile += [(a, b, c, coupe[1]), (a, b, coupe[1], d)] if coupe[0] else [(a, coupe[1], c, d), (coupe[1], b, c, d)]; continue
            n, mx, mz, mh, gx, gz, e = (float(q[0]) for q in plan(a, b, c, d)); q = np.s_[a:b, c:d]; xm, zm = (GX[a] + GX[b]) / 2, (GZ[c] + GZ[d]) / 2; h = mh + gx * (xm - mx) + gz * (zm - mz)
            if (not cote or (~plein[q]).sum() <= s.VIDE) and e <= s.ECART ** 2 * (b - a) * (d - c) and abs(gx * gz) * max(b - a, d - c) < 2.7 and (np.abs(H[q] - h - gx * (x[q] - xm) - gz * (z[q] - zm)) * (W[q] == 1)).max() <= s.PIRE: r.append((GX[a], GX[b], GZ[c], GZ[d], h, gx, gz)); continue
            m = 2 if n > .5 * (b - a) * (d - c) else 4; i, j = np.arange(a + m, b - m + 1), np.arange(c + m, d - m + 1)
            if cote: i, j = i[LX[i]], j[Z1[j]]
            if not len(i) + len(j): r.append((GX[a], GX[b], GZ[c], GZ[d], h, gx, gz)); continue
            k = int(np.argmin(np.r_[plan(a, i, c, d)[6] + plan(i, b, c, d)[6], plan(a, b, c, j)[6] + plan(a, b, j, d)[6]])); pile += [(a, i[k], c, d), (i[k], b, c, d)] if k < len(i) else [(a, b, c, j[k - len(i)]), (a, b, j[k - len(i)], d)]
        return np.array(r)

    @cached_property
    def relief(s):
        """La hauteur du sol telle qu'on la dessine : celle voulue, tenue à un quart de stud des dalles, pour que les pieds se posent sur ce qu'on voit."""
        GX, GZ, H = s.GX, s.GZ, s.voulu; S, W, M = np.zeros_like(H), np.zeros_like(H), np.full_like(H, -99.); rampe = lambda v, a, b: np.clip(np.minimum(v - a, b - v) / 2.4 + .5, 0, 1)
        for x0, x1, z0, z1, h, gx, gz in s.dalles:
            i, j = slice(*np.searchsorted(GX, (x0 - 1.2, x1 + 1.2))), slice(*np.searchsorted(GZ, (z0 - 1.2, z1 + 1.2))); w = rampe(GX[i], x0, x1)[:, None] * rampe(GZ[j], z0, z1)[None]; y = (h + gx * (GX[i] - (x0 + x1) / 2)[:, None] + gz * (GZ[j] - (z0 + z1) / 2)[None]) / KY; S[i, j] += w * y; W[i, j] += w; M[i, j] = np.where(w > .005, np.maximum(M[i, j], y), M[i, j])
        S = S / np.maximum(W, 1e-6); S += .3 * np.maximum(M - S, 0) * (s.hors_cote(*s.grille) > -4); R = np.where(W > .005, S + np.clip(H - S, -.25 / KY, .25 / KY), H); R[:, 0] = (R[:, 0] + R[::-1, 0]) / 2; return R

    def hauteur(s, x, z): r = s.lire(s.relief, x, z); return r if np.ndim(r) else float(r)
    def normale(s, x, z, e=.9): gx, gz = (s.hauteur(x + e, z) - s.hauteur(x - e, z)) / (2 * e), (s.hauteur(x, z + e) - s.hauteur(x, z - e)) / (2 * e); return unite(np.stack([-gx, np.ones_like(gx), -gz], -1))

    def appui(s, x, z):
        """Hauteur, en studs, du volume de sol sous un point du plan : là où les pieds se posent."""
        q = -1 if z < 0 else 1; x, z = x * q, z * q; D = s.dalles; D = D[(D[:, 0] <= x) & (D[:, 1] >= x) & (D[:, 2] <= z) & (D[:, 3] >= z)]
        if not len(D): raise ValueError(f'pas de sol en {x:.0f}, {z:.0f}')
        return round(float((D[:, 4] + D[:, 5] * (x - (D[:, 0] + D[:, 1]) / 2) + D[:, 6] * (z - (D[:, 2] + D[:, 3]) / 2)).max()), 2)

    def collisions(s, m, ep=2.5, bord=.3):
        """Le terrain de la moitié sud en volumes, déjà à la taille du jeu. Une dalle penchée mord un peu sur ses voisines, surtout
        si elle penche dans les deux sens, car elle est alors de travers : pas de fente."""
        for x0, x1, z0, z1, h, gx, gz in s.dalles:
            lx, lz = (x1 - x0) * KX, (z1 - z0) * KZ; gx, gz = gx / KX, gz / KZ; mat = 'Rock' if hypot(gx, gz) > 1 else 'Sand'
            if abs(gx) * lx + abs(gz) * lz < .12: m.bloc(x0 * KX, x1 * KX, h - ep, h, z0 * KZ, z1 * KZ, mat); continue
            n, t = unite((-gx, 1, -gz)), unite((1, gx, 0)); m.bloc_libre(np.array([(x0 + x1) / 2 * KX, h, (z0 + z1) / 2 * KZ]) - n * ep / 2, (lx * hypot(1, gx) + bord + min(.5, abs(gx * gz) / (1 + gx * gx) * lz / 2) * 2, ep, lz * hypot(1, gz) * hypot(1, gx * gz / (1 + gx * gx)) + bord), np.stack([t, n, np.cross(t, n)], 1), mat)

    # ---- dessin
    def dessin(s, m, i, j):
        """Une tuile du sol : la roche affleure là où c'est raide."""
        X_, Z_ = np.meshgrid(s.XS[i], s.ZS[j], indexing='ij'); H = s.hauteur(X_, Z_); N = s.normale(X_, Z_); C = s.teinte(X_, Z_, N[..., 1]); V = np.stack([X_, H, Z_], -1).reshape(-1, 3); a, b = X_.shape; q = np.arange(a * b).reshape(a, b); croise = np.abs(H[:-1, :-1] - H[1:, 1:]) > np.abs(H[1:, :-1] - H[:-1, 1:]); p, q, r, t = q[:-1, :-1], q[1:, :-1], q[1:, 1:], q[:-1, 1:]
        T = np.concatenate([np.stack([p, q, np.where(croise, t, r)], -1).reshape(-1, 3), np.stack([np.where(croise, q, p), r, t], -1).reshape(-1, 3)]); T = T[~s.cache(V[:, 0], V[:, 2])[T].all(1) & (V[T][:, :, 1].max(1) > MER - 4)]
        pente = s.normale(V[:, 0], V[:, 2], 2.)[:, 1] - np.where(s.hors_cote(V[:, 0], V[:, 2]) > -11, .79, .62); A, doux_, raide = partager(np.concatenate([V, N.reshape(-1, 3), C.reshape(-1, 3)], 1), T, pente); V, n, C = A[:, :3], A[:, 3:6], A[:, 6:]
        m.ajouter(s.TERRE, V, n, doux_, teinte=C, uv=V[:, [0, 2]] * SERRE / 17); m.ajouter('Roche', V, n, raide, teinte=np.clip(C * s.MELE[0] + coul(s.ROCHE) * s.MELE[1], 0, 1.1), uv=np.stack([V[:, 0] + V[:, 2], -V[:, 1]], 1) * SERRE / 30)

    def tuiles(s, orner=lambda m, n, *e: None):
        """Les morceaux de la moitié sud, à la taille du jeu ; les mêmes servent, tournés, à la moitié nord. Les volumes sont tous dans le premier.
        orner : ce qui pousse sur un morceau (modèle, numéro, x0, x1, z0, z1)."""
        r = []; a, b = s.TUILES; coupes = lambda n, k: [slice(round(q * (n - 1) / k), round((q + 1) * (n - 1) / k) + 1) for q in range(k)]
        for n, (i, j) in enumerate((i, j) for i in coupes(len(s.XS), a) for j in coupes(len(s.ZS), b)): m = Modele(f'Sol{n + 1}'); s.dessin(m, i, j); orner(m, n, s.XS[i][0], s.XS[i][-1], s.ZS[j][0], s.ZS[j][-1]); r.append(agrandir(m))
        s.collisions(r[0]); return r
