"""Sculpter la roche, la terre ou le bois : une forme est une fonction de l'espace, négative dedans et positive dehors. On la creuse, on la fond avec
une autre, on lui ajoute du bruit, puis « sculpter » en fait une maille. Bon pour ce que les boîtes ne savent pas faire : falaises, grottes,
volcans, troncs. Les volumes de collision, eux, se posent à part, en blocs simples.

Une forme qui est la même tournée de 180° se sculpte par moitié (moitie=True) : on ne garde que z > 0, et les deux moitiés se joignent au point près."""
from carte_terrain import *


# ------------------------------------------------------------------ mélanger des formes
def plus(a, b, k=0.):
    """L'une et l'autre ; k : largeur du raccord fondu."""
    if not k: return np.minimum(a, b)
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def sauf(a, b, k=0.): return -plus(-a, b, k)                     # a, creusée de b
def dans(a, b, k=0.): return -plus(-a, -b, k)                    # leur partie commune


def capsule(x, y, z, a, b, r0, r1=None):
    """Bras rond de a à b, de rayon r0 à r1."""
    a, b = np.asarray(a, float), np.asarray(b, float); v = b - a; t = np.clip(((x - a[0]) * v[0] + (y - a[1]) * v[1] + (z - a[2]) * v[2]) / (v @ v), 0, 1); return np.sqrt((x - a[0] - t * v[0]) ** 2 + (y - a[1] - t * v[1]) ** 2 + (z - a[2] - t * v[2]) ** 2) - (r0 + t * ((r0 if r1 is None else r1) - r0))


def pave(x, y, z, x0, x1, y0, y1, z0, z1, r=0.):
    """Boîte aux arêtes arrondies."""
    q = [np.maximum(a + r - v, v - b + r) for v, a, b in ((x, x0, x1), (y, y0, y1), (z, z0, z1))]; return np.sqrt(sum(np.maximum(p, 0) ** 2 for p in q)) + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - r


def voute(v, y, sol, l, h, r=None):
    """Coupe d'un tunnel : murs droits, puis une voûte ; l : demi-largeur, h : hauteur au milieu."""
    k = r or min(l, h * .6); return np.maximum(np.hypot(np.maximum(np.abs(v) - l + k, 0), np.maximum(y - sol - h + k, 0)) - k, sol - y)


def bruit3(x, y, z, pas, graine=0, double=False):
    """Bruit dans l'espace, entre -1 et 1 ; double : le même des deux côtés de la map."""
    f = lambda a, b: .5 * (brume(a + .73 * y, b - .41 * y, pas, graine) + brume(a * .8 - b * .6 + 17, y * 1.1 + .3 * a, pas, graine + 1)); return 1.3 * (jumelle(f, x, z, pas) if double else f(x, z))


# ------------------------------------------------------------------ la forme et ses volumes
def ecart(cols, x, y, z, loin=6.):
    """Distance au plus proche des volumes « cols », négative dedans, au plus « loin » ; et vrai là où ce volume est dessous ou dessus, plutôt qu'à côté."""
    P = np.stack(np.broadcast_arrays(x, y, z), -1).reshape(-1, 3); D, plat = np.full(len(P), float(loin)), np.zeros(len(P), bool)
    for v in cols:
        R, t, f = np.asarray(v['R'], float), np.asarray(v['t'], float) / 2, v['forme']; g = np.flatnonzero((np.abs(P - v['c']) < np.abs(R) @ t + loin).all(1))
        if not len(g): continue
        q = (P[g] - v['c']) @ R; haut = np.abs(R[1])
        if f == 'Cylindre': A, haut = np.stack([np.abs(q[:, 0]) - t[0], np.hypot(q[:, 1], q[:, 2]) - t[1]], 1), haut[:1].tolist() + [0.]
        elif f == 'Sphere': A, haut = np.linalg.norm(q, axis=1)[:, None] - t[0], [0.]
        else: A = np.abs(q) - t
        if f == 'Rampe': n = unite((0, t[2], -t[1])); A, haut = np.c_[A, q @ n], [*haut, 1.]
        d = np.sqrt((np.maximum(A, 0) ** 2).sum(1)) + np.minimum(A.max(1), 0); k = d < D[g]; D[g[k]] = d[k]; plat[g[k]] = (np.asarray(haut)[A.argmax(1)] > .7)[k]
    return D.reshape(np.shape(x)), plat.reshape(np.shape(x))


def serrer(f, cols, dehors, dedans, sol=.12):
    """La forme f, ramenée contre ses volumes : là où l'on passe, ce que l'on voit est ce que l'on touche. dehors(x, y, z), dedans(x, y, z) : de combien une
    paroi peut dépasser de son volume (négatif : elle s'en retire), ou rester en retrait (négatif : elle le couvre) ; sol : le même écart, pour ce sur
    quoi l'on marche."""
    faits = {}
    def g(x, y, z):
        x, y, z = np.broadcast_arrays(x, y, z); cle = (x.shape, float(x.sum()), float(y.sum()), float((x * z).sum()))
        if x.size > 1e5 and cle in faits: return faits[cle]
        D, plat = ecart(cols, x, y, z); a, b = dehors(x, y, z), dedans(x, y, z); r = np.minimum(np.maximum(f(x, y, z), D - np.where(plat, np.where(a < 0, sol, np.minimum(a, sol)) + np.maximum(a - 1.5, 0), a)), D + np.where(plat, np.clip(b, 0, sol) + np.maximum(b - 1.5, 0), b))
        if x.size > 1e5: faits.clear(); faits[cle] = r
        return r
    return g
def rebord(y, *hauts): return sum((y < h + .8) * doux((y - h + 3.4) / 1.6) for h in hauts)      # 1 juste sous le bord d'un sol : la maille y couvre l'arête au lieu de la rogner
def jumeaux(cols): return cols + [dict(v, c=np.asarray(v['c'], float) * (-1, 1, -1), R=np.asarray(v['R'], float) * np.array([-1, 1, -1])[:, None]) for v in cols]      # et les mêmes, dans l'autre moitié


# ------------------------------------------------------------------ de la forme à la maille
def graduer(a, b, pas): n = max(2, ceil((b - a) / pas) + 1); return np.linspace(a, b, n)


def mailler(f, xs, ys, zs, moitie=False):
    """Un sommet par case que la surface traverse, au milieu de ses croisements avec les arêtes ; quatre cases autour d'une arête coupée font un
    carré. Donne les sommets, les triangles tournés vers le dehors, et la pente de f en chaque sommet."""
    if moitie: pas = zs[1] - zs[0]; zs = np.arange(-.5, (zs[-1] / pas) + 1) * pas; n = ceil(max(-xs[0], xs[-1]) / (xs[1] - xs[0])); xs = np.arange(-n, n + 1) * (xs[1] - xs[0])
    G = xs, ys, zs; F = f(*np.meshgrid(*G, indexing='ij')); F = np.where(np.abs(F) < 1e-6, 1e-6, F); S = F < 0; n = np.array(F.shape); P, C = np.zeros((*(n - 1), 3)), np.zeros(n - 1); coupes = []
    for a in range(3):
        c, d = (a + 1) % 3, (a + 2) % 3; u, v = (tuple(slice(None, -1) if k == a else slice(None) for k in range(3)), tuple(slice(1, None) if k == a else slice(None) for k in range(3))); cr = S[u] != S[v]; I = np.argwhere(cr); t = F[u][cr] / (F[u][cr] - F[v][cr]); Q = np.stack([G[k][I[:, k]] for k in range(3)], 1); Q[:, a] += t * (G[a][I[:, a] + 1] - G[a][I[:, a]]); quatre = []
        for p, q in ((-1, -1), (0, -1), (0, 0), (-1, 0)):
            J = I.copy(); J[:, c] += p; J[:, d] += q; ok = ((J >= 0) & (J < n - 1)).all(1); np.add.at(P, tuple(J[ok].T), Q[ok]); np.add.at(C, tuple(J[ok].T), 1); quatre.append((J, ok))
        ok = np.all([q[1] for q in quatre], 0)
        if moitie and a == 2: ok &= (I[:, 2] > 0) | (Q[:, 0] > 0)      # sur la ligne du milieu, chaque moitié ne garde que sa part
        J = np.stack([q[0] for q in quatre], 1)[ok]; coupes.append((J, S[u][cr][ok]))
    num = -np.ones(n - 1, int); plein = C > 0; num[plein] = np.arange(plein.sum()); V = P[plein] / C[plein][:, None]
    if moitie: k = np.argwhere(plein)[:, 2] == 0; V[k, 2] = 0.
    T = []
    for J, dedans in coupes: q = num[J[..., 0], J[..., 1], J[..., 2]]; q = np.where(dedans[:, None], q, q[:, ::-1]); d = np.linalg.norm(V[q[:, 0]] - V[q[:, 2]], axis=1) > np.linalg.norm(V[q[:, 1]] - V[q[:, 3]], axis=1); T.append(np.where(d[:, None, None], np.stack([q[:, [0, 1, 3]], q[:, [1, 2, 3]]], 1), np.stack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]], 1)).reshape(-1, 3))
    T = np.concatenate(T); s = np.unique(T); inv = np.zeros(len(V), int); inv[s] = np.arange(len(s)); V, T = V[s], inv[T]; e = .35 * np.array([xs[1] - xs[0], ys[1] - ys[0], zs[1] - zs[0]])
    g = np.stack([f(*(V + e * d).T) - f(*(V - e * d).T) for d in np.eye(3)], 1) / e; return V, T, unite(g)


def morceaux(T, part=.05):
    """Les triangles des vrais morceaux : le bruit laisse parfois flotter un caillou à côté de la forme. part : de quoi compter."""
    pere = np.arange(T.max() + 1)
    while True:
        p = pere[T].min(1); q = pere.copy(); np.minimum.at(q, pere[T].reshape(-1), np.repeat(p, 3)); q = q[q]
        if (q == pere).all(): break
        pere = q
    p = pere[T[:, 0]]; return np.bincount(p)[p] > part * len(T)


def cotes(T, n):
    """De quel côté projeter l'image sur chaque triangle (0 : x, 1 : y, 2 : z). C'est le côté qu'il regarde, sauf si ses voisins en préfèrent un autre et
    que l'image n'y est pas trop étirée : sans ça, une paroi bosselée a l'air rapiécée."""
    A = np.sort(T[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2), 1); cle = A[:, 0].astype(np.int64) * (int(T.max()) + 1) + A[:, 1]; o = np.argsort(cle, kind='stable'); m = cle[o][1:] == cle[o][:-1]; p, q = o[:-1][m] // 3, o[1:][m] // 3
    def voisins(v, soi): r = v * soi; np.add.at(r, p, v[q]); np.add.at(r, q, v[p]); return r
    N = n
    for _ in range(4): N = unite(voisins(N, 1.))
    permis = np.abs(n) > .5; permis[np.arange(len(n)), np.abs(n).argmax(1)] = True; a = np.where(permis, np.abs(N) * (1, .9, 1), -1).argmax(1)
    for _ in range(5): a = np.where(permis, voisins(np.eye(3)[a], .9), -1).argmax(1)
    return a


def sculpter(m, f, boite_, pas, teinte, moitie=False, taille=.55, mat='Roche', dessus=None, garder=None, debout=False):
    """Met une forme en maille. boite_ : x0, x1, y0, y1, z0, z1 ; pas : côté des cases (en x et z, en y) ; teinte(sommets, normales) ; taille : de 0, lisse,
    à 1, à facettes ; dessus : (matière, teinte, pente à partir de laquelle c'est du sol, ou une fonction du lieu qui la donne) ; garder(centres, normales) : les triangles à garder ; debout : le fil de l'image
    monte, pour un tronc."""
    if not m.dessine: return
    x0, x1, y0, y1, z0, z1 = boite_; V, T, G = mailler(f, graduer(x0, x1, pas[0]), graduer(y0, y1, pas[1]), np.arange(z0, z1 + pas[0], pas[0]) if moitie else graduer(z0, z1, pas[0]), moitie); T = T[morceaux(T)]
    n = unite(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]))
    if garder is not None: k = garder(V[T].mean(1), n); T, n = T[k], n[k]
    s, inv = np.unique(T, return_inverse=True); V, G, T = V[s], G[s], inv.reshape(-1, 3); C = teinte(V, G)
    haut = n[:, 1] > ((dessus[2](V[T].mean(1)) if callable(dessus[2]) else dessus[2]) if dessus else 9.)
    if haut.any(): t = T[haut]; m.ajouter(dessus[0], V, G, t, teinte=dessus[1](V, G), uv=V[:, [0, 2]] * SERRE / 17)
    t, n = T[~haut], n[~haut]; P, N = V[t].reshape(-1, 3), unite(np.repeat(n, 3, 0) * taille + G[t].reshape(-1, 3) * (1 - taille)); a = cotes(t, n).repeat(3); uv = np.where((a == 0)[:, None], P[:, [2, 1]] * (1, -1), np.where((a == 1)[:, None], P[:, [0, 2]], P[:, [0, 1]] * (1, -1))) / TUILE[mat]; uv = np.where((a == 1)[:, None], uv, uv[:, ::-1]) if debout else uv
    m.ajouter(mat, P, N, np.arange(len(P)).reshape(-1, 3), teinte=C[t].reshape(-1, 3), uv=uv)
