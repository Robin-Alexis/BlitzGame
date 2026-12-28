"""Ce que les alentours des deux maps ont en commun : la maille d'un terrain lointain, et les îlots, ajoutés au catalogue."""
from carte_stand import *


def bruit(x, z, graine=0.):
    from mathutils import noise, Vector
    return np.array([noise.noise(Vector((a, graine, b))) for a, b in zip(np.ravel(x), np.ravel(z))]).reshape(np.shape(x))


def relief(m, X_, Z_, H, solide=False):
    """Terrain en maille : herbe, sable près de l'eau, roche dans les pentes ; teintes mêlées aux frontières."""
    V = np.stack([X_, H, Z_], -1); gu, gv = np.gradient(V, axis=0), np.gradient(V, axis=1); N = unite(np.cross(gv, gu)); a, b = X_.shape; i = np.arange(a * b).reshape(a, b); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); T = np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]]; P, Q = V.reshape(-1, 3), N.reshape(-1, 3); T = T[P[T][:, :, 1].max(1) > EAU - 5]; h, n = P[T][:, :, 1].mean(1), Q[T][:, :, 1].mean(1); genre = np.where(h < EAU + 4.2, 1, np.where(n < .74, 2, 0)); v = bruit(P[:, 0] / 38, P[:, 2] / 38, 5.)
    for g, mat, c1, c2, ech in ((0, 'Herbe', '9CC060', 'C9CF7C', 26.), (1, 'Sable', 'F3DFAE', 'F8E8C2', 30.), (2, 'Roche', 'E0CBA6', 'D2B98E', 40.)):
        t = T[genre == g]
        if len(t): s = np.unique(t); inv = np.zeros(len(P), int); inv[s] = np.arange(len(s)); k = np.clip(v[s] * 1.4 + .5, 0, 1)[:, None]; m.ajouter(mat, P[s], Q[s], inv[t], teinte=coul(c1) * (1 - k) + coul(c2) * k, uv=P[s][:, [0, 2]] / ech if g < 2 else np.stack([P[s][:, 0] + P[s][:, 2], -P[s][:, 1]], 1) / ech)


def ile(m, graine, r=46., h=20.):
    g = np.random.default_rng(graine); a = np.linspace(-1.5, 1.5, 25); X_, Z_ = np.meshgrid(a * r, a * r * .8, indexing='ij'); d = np.hypot(X_ / r, Z_ / (r * .8)); d = d * (1 + .22 * bruit(X_ / r * 1.6, Z_ / r * 1.6, graine)); relief(m, X_, Z_, EAU + (h + 9) * np.clip(1 - d, 0, 1) ** .8 - 9 * np.clip(d, 0, 1) ** 3 + 1.0)


for k, (g, r, h) in enumerate(((3, 46., 22.), (8, 60., 30.), (14, 40., 16.))): CATALOGUE[f'Ile{k + 1}'] = lambda m, g=g, r=r, h=h: ile(m, g, r, h)
