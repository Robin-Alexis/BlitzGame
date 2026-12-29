"""Les matières de la map, peintes par calcul : pierre, crépi, pavés, bois, tôle...
   python carte_textures.py <dossier de sortie> [Nom ...]
Chaque image se répète sans couture. Les matières claires (crépi, tôle, coque, métal, lisse) sont presque blanches :
la couleur leur vient des sommets du modèle. Côté en studs de chaque image : TUILE, dans carte_outils.py."""
import sys, os
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from PIL import Image

hexa = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255
adoucir = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def bruit(n, taille, graine, etire=(1, 1)):
    """Bruit doux de moyenne 0 et d'écart 1, dont les taches font « taille » pixels ; se répète sans couture."""
    r = np.random.default_rng(graine).normal(size=(n, n)); f = np.fft.fftfreq(n) * n
    d = np.sqrt((f[:, None] * etire[0]) ** 2 + (f[None] * etire[1]) ** 2) * taille / n
    x = np.fft.ifft2(np.fft.fft2(r) * np.exp(-(d * 1.6) ** 2)).real; return ((x - x.mean()) / x.std()).astype(np.float32)


def peinture(im, force=1.0, graine=0):
    """Touche de pinceau : taches nettes à la place des dégradés, puis un peu de mordant."""
    n = len(im); k = max(3, n // 200) | 1
    m = np.stack([nd.median_filter(im[..., c], size=k, mode='wrap') for c in range(3)], -1)
    flou = np.stack([nd.gaussian_filter(m[..., c], 1.2, mode='wrap') for c in range(3)], -1)
    return np.clip(m + (m - flou) * .7 * force, 0, 1)


def enregistrer(dossier, nom, im):
    Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)).save(f'{dossier}/{nom}.png'); print(nom, im.shape[0], 'moyenne', im.mean((0, 1)).round(2), flush=True)


# ------------------------------------------------------------------ blocs : pierre de taille, pavés, planches
def appareil(n, rangs, largeur, graine, jeu=.25, regulier=False):
    """Rangées de blocs décalés : numéro du bloc, distance au bord en pixels, place dans le bloc (0-1 en x et en y)."""
    r = np.random.default_rng(graine); h = np.ones(rangs) if regulier else r.uniform(1 - jeu, 1 + jeu, rangs); y = np.concatenate([[0], np.cumsum(h / h.sum())]) * n; y = np.rint(y).astype(int)
    ident, bx, by, u, v = (np.zeros((n, n), np.float32) for _ in range(5)); num = 0; X = np.arange(n) + .5
    for a, b in zip(y, y[1:]):
        k = max(2, round(n / largeur)); w = r.uniform(1 - jeu, 1 + jeu, k); x = np.cumsum(w / w.sum()) * n + r.uniform(0, n); x = np.sort(x % n)
        i = np.searchsorted(x, X) % k; g = x[i - 1]; d = x[i]; L = (d - g) % n; p = (X - g) % n
        ident[a:b] = num + i; bx[a:b] = np.minimum(p, L - p); u[a:b] = p / L; Y = np.arange(a, b)[:, None] + .5 - a; by[a:b] = np.minimum(Y, b - a - Y); v[a:b] = Y / (b - a); num += k
    return ident.astype(int), bx, by, u, v


def coins_ronds(bx, by, r):
    """Distance au bord d'un rectangle aux coins arrondis."""
    x, y = np.maximum(r - bx, 0), np.maximum(r - by, 0); return np.where((bx < r) & (by < r), r - np.hypot(x, y), np.minimum(bx, by))


def cellules(n, nombre, graine, detente=6, haut=1.):
    """Pierres de forme libre (Voronoï détendu) : numéro, distance au bord, place dans la pierre. haut : combien de fois plus hautes que larges."""
    r = np.random.default_rng(graine); t = np.array([n / haut, n]); p = r.uniform(0, 1, (nombre, 2)) * t; g = np.stack(np.meshgrid((np.arange(n) + .5) / haut, np.arange(n) + .5, indexing='ij'), -1).reshape(-1, 2)
    petit = g[::7]
    for _ in range(detente):
        i = cKDTree(p, boxsize=t).query(petit)[1]; e = (petit - p[i] + t / 2) % t - t / 2
        p = (p + np.stack([np.bincount(i, e[:, k], nombre) / np.maximum(np.bincount(i, minlength=nombre), 1) for k in (0, 1)], 1)) % t
    d, i = cKDTree(p, boxsize=t).query(g, k=2); a, b = p[i[:, 0]], p[i[:, 1]]; e = (b - a + t / 2) % t - t / 2; q = (g - a + t / 2) % t - t / 2
    bord = (np.linalg.norm(e, axis=1) / 2 - (q * e).sum(1) / np.linalg.norm(e, axis=1)); return i[:, 0].reshape(n, n), bord.reshape(n, n).astype(np.float32), q.reshape(n, n, 2).astype(np.float32)


def blocs_peints(n, ident, bord, haut, gauche, couleurs, joint, graine, larg_joint, relief=1.0, usure=1.0, variation=.05):
    """Chaque bloc a sa teinte, un dégradé, une arête claire du côté du soleil et une arête sombre en dessous."""
    r = np.random.default_rng(graine); k = ident.max() + 1; base = np.stack([hexa(c) for c in couleurs])[r.integers(0, len(couleurs), k)] * (1 + r.normal(0, variation, (k, 1)))
    bord = bord + bruit(n, n / 40, graine + 1) * 1.6 * usure; im = base[ident]; e = larg_joint
    im = im * (1 + .07 * relief * haut)[..., None]                                                                   # plus clair vers le haut
    im = im * (1 + .035 * bruit(n, n / 14, graine + 2) + .022 * bruit(n, n / 60, graine + 3, (1, .35)))[..., None]     # coups de brosse
    lum = np.clip(haut * .75 + gauche * .45, -1, 1); arete = adoucir(e, e + 2, bord) * (1 - adoucir(e + 5, e + 11, bord))
    im = im + (np.array([1, .97, .86]) - im) * (arete * np.clip(lum, 0, 1) * .62 * relief)[..., None]; im = im * (1 - .30 * relief * arete * np.clip(-lum, 0, 1))[..., None]
    trou = (bruit(n, n / 90, graine + 5) > 2.35) & (bord > e + 8); trou = nd.gaussian_filter(trou.astype(np.float32), 1.5, mode='wrap'); im = im * (1 - .28 * trou * usure)[..., None]
    j = hexa(joint) * (1 + .10 * bruit(n, n / 50, graine + 6))[..., None]; return j + (im - j) * adoucir(e - 1.5, e + 1, bord)[..., None]


def direction(u, v, bx, by):
    """De quel côté du bloc est ce point : +1 en haut ou à gauche, -1 en bas ou à droite, 0 loin des bords."""
    pres = bx < by; return np.where(pres, 0, np.where(v < .5, 1, -1)) * 1., np.where(pres, np.where(u < .5, 1, -1), 0) * 1.


def pierre(n, rangs, largeur, couleurs, joint, graine, e=3.2, rond=9, **o):
    i, bx, by, u, v = appareil(n, rangs, largeur, graine); h, g = direction(u, v, bx, by); return peinture(blocs_peints(n, i, coins_ronds(bx, by, rond), h * .7 + (1 - 2 * v) * .5, g, couleurs, joint, graine, e, **o))


def libre(n, nombre, couleurs, joint, graine, e=3.5, **o):
    i, bord, q = cellules(n, nombre, graine); t = np.sqrt(n * n / nombre) / 2; return peinture(blocs_peints(n, i, bord, np.clip(-q[..., 0] / t, -1, 1), np.clip(-q[..., 1] / t, -1, 1), couleurs, joint, graine, e, **o))


# ------------------------------------------------------------------ les matières
def Pierre(n=1024): return pierre(n, 8, 230, ['EBD2A2', 'E3C48F', 'EFDCB4', 'DDBB86', 'E8CA9B', 'E6C08A'], 'A47C50', 11)
def Granit(n=1024): return pierre(n, 5, 330, ['B7B4AB', 'A8A79F', 'C3BEB1', 'B0ACA6', 'BDB6A6'], '6B6660', 23, e=4.0, rond=12, usure=1.3)
def Dalles(n=1024): return libre(n, 46, ['E9D9B5', 'DFCBA2', 'ECDEBD', 'D8C296', 'E4D2AB'], 'AE8E60', 5, variation=.03)


def Paves(n=1024):
    i, bx, by, u, v = appareil(n, 13, 104, 31, jeu=.16); h, g = direction(u, v, bx, by)
    im = blocs_peints(n, i, coins_ronds(bx, by, 17), h * .6 + (1 - 2 * v) * .6, g, ['E2D6BC', 'D6C8AB', 'ECE2CB', 'CDBD9E', 'DCCDB2'], '9C8258', 31, 4.5, variation=.06); return peinture(im)


def Crepi(n=1024):
    im = np.full((n, n, 3), .945, np.float32) * (1 + .022 * bruit(n, 210, 1) + .016 * bruit(n, 60, 2) + .014 * bruit(n, 16, 3, (1, .3)))[..., None]
    t = bruit(n, 120, 4); im *= (1 - .045 * adoucir(.6, 1.6, t))[..., None] * np.where((t > .6)[..., None], np.array([1, .985, .955]), 1)                         # taches de soleil et d'humidité
    creux = np.abs(bruit(n, 85, 7) * .8 + .35 * bruit(n, 22, 8)); rare = adoucir(.9, 1.5, bruit(n, 170, 9)); f = (1 - adoucir(.012, .035, creux)) * rare; im *= (1 - .22 * f)[..., None]  # fissures fines
    e = nd.shift(f, (2, 1), mode='wrap', order=1); im += (.04 * e * (1 - f))[..., None]; return peinture(im)


def Bois(n=1024):
    """Planches couchées : le fil du bois suit l'axe horizontal de l'image."""
    i, bx, by, u, v = appareil(n, 8, 620, 41, jeu=.12); r = np.random.default_rng(41); k = i.max() + 1; bord = coins_ronds(bx, by, 5) + bruit(n, 30, 42) * .9
    base = np.stack([hexa(c) for c in ('D9AE76', 'CFA068', 'E2BB86', 'C99A63', 'D6A86F')])[r.integers(0, 5, k)][i] * (1 + r.normal(0, .035, (k, 1))[i])
    fil = np.zeros((n, n), np.float32); X = np.arange(n)
    for a in range(k): m = i == a; fil[m] = bruit(n, 7, 100 + a, (1, .05))[m] * .5 + bruit(n, 20, 200 + a, (1, .05))[m] * .5
    im = base * (1 + .045 * fil + .03 * (1 - 2 * v))[..., None]; veine = 1 - adoucir(.03, .12, np.abs(fil - .55)); im *= (1 - .15 * veine)[..., None]
    a = adoucir(2.5, 4, bord) * (1 - adoucir(6, 11, bord)); h, _ = direction(u, v, bx, by); im = im + (np.array([1, .93, .78]) - im) * (a * np.clip(h, 0, 1) * .5)[..., None]; im *= (1 - .25 * a * np.clip(-h, 0, 1))[..., None]
    clou = np.hypot((np.minimum(u, 1 - u) - .035) * 620, (v - .5) * n / 8 * 1.0); im = np.where((clou < 5)[..., None], hexa('7A5A3E'), im); im = np.where(((clou >= 5) & (clou < 7) & (v < .5))[..., None], im * 1.12, im)
    return peinture(hexa('6E4A2C') + (im - hexa('6E4A2C')) * adoucir(1, 3.2, bord)[..., None], .8)


def Tuiles(n=512):
    """Tuiles rondes : 5 colonnes et 5 rangs."""
    c = n / 5; r = np.random.default_rng(51); y, x = np.mgrid[:n, :n] + .5; col = (x // c).astype(int); dec = (r.uniform(-.06, .06, 5) * c)[col]; Y = (y + dec) % n; rang = (Y // c).astype(int); u, v = x % c / c, Y % c / c
    base = np.stack([hexa(q) for q in ('D9734A', 'CF6640', 'E28658', 'C75C3A', 'DD7C4C')])[r.integers(0, 5, (5, 5))][rang, col] * (1 + r.normal(0, .04, (5, 5))[rang, col])[..., None]
    rond = np.sin(np.pi * u); im = base * (.60 + .46 * rond ** .7)[..., None]; im += (np.array([1, .86, .62]) - im) * (np.exp(-((u - .36) / .09) ** 2) * .30 * adoucir(.02, .2, v))[..., None]
    im *= (1 - .42 * np.exp(-(v / .10) ** 2))[..., None]; im += (np.array([1, .84, .62]) - im) * (np.exp(-((v - .95) / .035) ** 2) * .4 * rond)[..., None]; return peinture(im * (1 + .03 * bruit(n, 24, 52))[..., None])


def Tole(n=512):
    """Tôle ondulée claire : dix ondes, deux joints."""
    y, x = np.mgrid[:n, :n] + .5; o = np.cos(2 * np.pi * x / (n / 10)); v = (y % (n / 2)) / (n / 2); im = np.full((n, n, 3), .84, np.float32) * (1 + .13 * o)[..., None]; im += (.10 * adoucir(.80, .98, o))[..., None]
    im *= (1 - .30 * np.exp(-(v / .02) ** 2) - .10 * np.exp(-(v / .10) ** 2))[..., None]; im += (.09 * np.exp(-((v - .985) / .012) ** 2))[..., None]
    vis = np.hypot(((x / (n / 10)) % 2 - 1) * n / 10, (v - .05) * n / 2); im = np.where((vis < 4)[..., None], .55, im); r = adoucir(.7, 1.7, bruit(n, 46, 61) + .9 * np.exp(-(v / .12) ** 2)); im = im * (1 - r[..., None] * np.array([.05, .13, .20]))
    return peinture(im * (1 + .02 * bruit(n, 40, 62, (.25, 1)))[..., None])


def Coque(n=1024):
    """Grandes plaques rivetées, presque blanches."""
    i, bx, by, u, v = appareil(n, 4, 420, 71, jeu=.1, regulier=True); r = np.random.default_rng(71); bord = np.minimum(bx, by); im = np.full((n, n, 3), .90, np.float32) * (1 + r.normal(0, .018, i.max() + 1)[i] + .02 * (1 - 2 * v) + .016 * bruit(n, 130, 72) + .012 * bruit(n, 24, 73, (.25, 1)))[..., None]
    h, g = direction(u, v, bx, by); im *= (1 - .36 * np.exp(-(bord / 2.2) ** 2))[..., None]; im += (.09 * np.exp(-((bord - 6) / 2.5) ** 2) * np.clip(h + g, 0, 1))[..., None]
    y, x = np.mgrid[:n, :n] + .5; pas = 32
    for d, t in ((by, x), (bx, y)):
        q = np.hypot((t % pas) - pas / 2, d - 17); ok = np.maximum(bx, by) > 24; s = np.where(d is by, 1, 1); im = np.where(((q < 5.5) & ok)[..., None], im * .93 * s, im); im *= (1 - .32 * np.exp(-((q - 6) / 1.6) ** 2) * ok)[..., None]
        w = np.hypot((t % pas) - pas / 2 + 1.5, d - 17 + (1.5 if d is by else 0)); im += (.12 * np.exp(-(w / 2.2) ** 2) * ok)[..., None]
    coul = adoucir(1.0, 2.0, bruit(n, 26, 75, (.12, 1))) * adoucir(.1, .5, v); im = im * (1 - coul[..., None] * np.array([.04, .075, .11])); return peinture(im, .8)


def Metal(n=512):
    im = np.full((n, n, 3), .87, np.float32) * (1 + .03 * bruit(n, 70, 81) + .022 * bruit(n, 9, 82, (1, .12)))[..., None]; r = np.abs(bruit(n, 60, 83, (1, .2)) * .9 + .3 * bruit(n, 14, 84)); f = (1 - adoucir(.01, .03, r)) * adoucir(.8, 1.4, bruit(n, 80, 85)); im += (.10 * f)[..., None]
    t = adoucir(1.5, 2.3, bruit(n, 34, 86)); return peinture(im * (1 - t[..., None] * np.array([.05, .10, .15])))


def Lisse(n=256): return peinture(np.full((n, n, 3), .93, np.float32) * (1 + .020 * bruit(n, 60, 91) + .012 * bruit(n, 16, 92, (1, .4)))[..., None])


def Taille(n=512):
    """Pierre taillée unie, claire : encadrements, corniches, marches."""
    im = np.full((n, n, 3), .93, np.float32) * (1 + .030 * bruit(n, 90, 101) + .028 * bruit(n, 18, 102, (1, .3)) + .012 * bruit(n, 6, 103))[..., None]; t = adoucir(.5, 1.7, bruit(n, 60, 104)); im *= 1 - t[..., None] * np.array([.02, .05, .10])
    trou = nd.gaussian_filter((bruit(n, 9, 105) > 2.45).astype(np.float32), 1.1, mode='wrap'); clair = nd.shift(trou, (3, 1), mode='wrap', order=1); im = im * (1 - .34 * trou)[..., None] + (.07 * clair * (1 - trou))[..., None]
    f = (1 - adoucir(.012, .04, np.abs(bruit(n, 70, 106) + .3 * bruit(n, 18, 107)))) * adoucir(1.0, 1.6, bruit(n, 110, 108)); return peinture(im * (1 - .20 * f)[..., None])


def Herbe(n=512):
    r = np.random.default_rng(95); a = adoucir(-1.1, 1.1, bruit(n, 80, 95) + .5 * bruit(n, 24, 96))[..., None]; im = hexa('8FAE45') * (1 - a) + hexa('B7C75C') * a; y, x = np.mgrid[:n, :n]
    for k in range(2600):  # brins
        cx, cy, L, s, c = r.uniform(0, n), r.uniform(0, n), r.uniform(7, 16), r.uniform(-.5, .5), r.choice(['7E9E3C', 'C9D46C', '9DBB4C', 'D8DD84'], p=[.34, .2, .36, .1]); t = np.arange(int(L)); w = 1.6 * (1 - t / L) + .6
        for q in range(-1, 2): i, j = ((cy - t) % n).astype(int), ((cx + s * t + q * (w > 1)) % n).astype(int); im[i, j] = im[i, j] * .35 + hexa(c) * .65
    return peinture(im, .6)


def Feuillage(n=512):
    """Feuilles qui se recouvrent, presque blanches : les buissons et les couronnes d'arbres donnent leur vert."""
    r = np.random.default_rng(99); im = np.full((n, n), .52, np.float32); g = np.arange(-34, 35); Y, X = np.meshgrid(g, g, indexing='ij'); m = 620; ordre = r.permutation(m); k = int(np.ceil(m ** .5))
    for z, i in enumerate(ordre):
        cx, cy = (i % k + r.uniform(0, 1)) * n / k, (i // k + r.uniform(0, 1)) * n / k; a = r.normal(0, .75); L = r.uniform(34, 48); t = (Y * np.cos(a) + X * np.sin(a)) / L + .5; q = (X * np.cos(a) - Y * np.sin(a)) / L; larg = .30 * np.sin(np.pi * np.clip(t, 0, 1) ** .8) ** .75
        d = (larg - np.abs(q)) * L; ok = (t > 0) & (t < 1); ombre = np.where((t > -.1) & (t < 1.12), adoucir(-6, 1, d), 0) * .38; val = (.70 + .24 * z / m) * (.80 + .26 * t) * r.uniform(.95, 1.05); val = val * (1 - .16 * (1 - adoucir(.6, 1.6, np.abs(q) * L))) + .10 * (1 - adoucir(1.5, 4, d)) * (q < 0)
        i0, j0 = (np.rint(cy).astype(int) + g) % n, (np.rint(cx).astype(int) + g) % n; c = im[np.ix_(i0, j0)] * (1 - ombre); f = adoucir(-.4, .8, d) * ok; im[np.ix_(i0, j0)] = c * (1 - f) + val * f
    im = np.clip(im, 0, 1)[..., None]; return peinture(im * (1 - (1 - im) * np.array([.35, .0, .55])), .5)


def Sable(n=512):
    r = np.random.default_rng(97); im = hexa('EBD5A5') * (1 + .035 * bruit(n, 90, 97) + .025 * bruit(n, 20, 98, (1, .35)))[..., None]; y, x = np.mgrid[:n, :n]
    for _ in range(170):
        cx, cy, t = r.uniform(0, n), r.uniform(0, n), r.uniform(1.5, 5); d = np.hypot((x - cx + n / 2) % n - n / 2, ((y - cy + n / 2) % n - n / 2) * 1.35); c = hexa(r.choice(['D3B684', 'F5E6C2', 'C6A878', 'E0C596'])); im = np.where((d < t)[..., None], c, im); o = np.hypot((x - cx + n / 2) % n - n / 2, ((y - cy - t * .8 + n / 2) % n - n / 2) * 1.6); im = np.where(((d >= t) & (o < t))[..., None], im * .86, im)
    return peinture(im, .7)


def Roche(n=1024):
    """Falaise : grandes facettes taillées, arêtes claires vers le haut."""
    h = np.zeros((n, n), np.float32); im = np.full((n, n, 3), 1., np.float32) * hexa('D9C4A0')
    for nombre, f, g in ((26, .15, 111), (110, .09, 112)):
        i, bord, q = cellules(n, nombre, g, 1); r = np.random.default_rng(g); k = i.max() + 1; t = np.sqrt(n * n / nombre) / 2; pente = r.normal(0, .5, (k, 2)); im *= (1 + f * (r.normal(0, .6, k)[i] - q[..., 0] / t * .6 + (q * pente[i]).sum(-1) / t))[..., None]
        b = bord + bruit(n, 26, g + 5) * 2; haut = np.clip(-q[..., 0] / t, -1, 1); im = im + (np.array([1, .95, .82]) - im) * ((1 - adoucir(3, 13, b)) * adoucir(1, 3, b) * np.clip(haut, 0, 1) * .55)[..., None]; im *= (1 - .33 * (1 - adoucir(0, 4, b)))[..., None]
    return peinture(im * (1 + .03 * bruit(n, 12, 119, (1, .5)))[..., None])


def Basalte(n=1024):
    """Roche de volcan : de hautes facettes serrées, des strates usées, peu de fentes ; presque grise, la couleur vient des sommets."""
    im = np.full((n, n, 3), 1., np.float32) * hexa('D9D0C8') * (1 + .05 * bruit(n, 150, 120) + .04 * bruit(n, 60, 121, (.45, 1)))[..., None]; fente = np.clip(.55 + .5 * bruit(n, 120, 122), .12, 1)
    for nombre, f, g, l in ((30, .17, 123, 1.9), (120, .10, 124, 2.3)):
        i, bord, q = cellules(n, nombre, g, 2, l); r = np.random.default_rng(g); k = i.max() + 1; t = np.sqrt(n * n / nombre / l) / 2; pente = r.normal(0, .55, (k, 2)); im *= (1 + f * (r.normal(0, .55, k)[i] - np.clip(q[..., 0] / t, -1.4, 1.4) * .5 + (q * pente[i]).sum(-1) / t))[..., None]
        b = bord + bruit(n, 24, g + 5, (.5, 1)) * 2.4; soleil = np.clip(-q[..., 0] / t * .8 - q[..., 1] / t * .5, 0, 1); im = im + (np.array([1, .96, .90]) - im) * ((1 - adoucir(2.5, 9, b)) * adoucir(.5, 2.5, b) * soleil * .5)[..., None]; im *= (1 - .42 * fente * (1 - adoucir(0, 3.4, b)))[..., None]
    s = np.sin(np.arange(n)[:, None] / n * 2 * np.pi * 9 + 1.6 * bruit(n, 170, 126) + .5 * bruit(n, 40, 127)); im *= (1 - .10 * adoucir(.62, .95, s) + .05 * adoucir(.55, .95, -s))[..., None]; trou = nd.gaussian_filter((bruit(n, 9, 128) > 2.1).astype(np.float32), 1.2, mode='wrap'); return peinture(im * (1 - .30 * trou)[..., None] * (1 + .03 * bruit(n, 11, 129, (.6, 1)))[..., None])


def Ecorce(n=512):
    """Écorce : de longues plaques bombées, serrées les unes contre les autres, des creux sombres entre elles ; claire, la couleur vient des sommets.
    Le fil suit x, comme celui du bois."""
    im = np.full((n, n, 3), 1., np.float32) * hexa('DECBB4') * (1 + .05 * bruit(n, 120, 196) + .035 * bruit(n, 14, 195, (1.6, .22)))[..., None]
    for nombre, f, g, l, creux, e in ((34, .055, 191, 5., .40, 3.6), (96, .035, 192, 5.5, .15, 2.2)):
        i, bord, q = cellules(n, nombre, g, 3, l); r = np.random.default_rng(g); t = np.sqrt(n * n / nombre / l) / 2; b = bord / np.maximum(np.hypot(*np.gradient(bord)), .15) + bruit(n, 30, g + 9, (2., .5)) * 1.5; cote = np.clip(q[..., 1] / t, -1, 1); im *= (1 + f * r.normal(0, 1., i.max() + 1)[i] - .05 * cote)[..., None]
        im = im + (np.array([1, .95, .84]) - im) * ((1 - adoucir(e + 2, e + 8, b)) * adoucir(e - 1, e + 1.5, b) * np.clip(-cote, 0, 1) * .5)[..., None]; im = im * (1 - creux * (1 - adoucir(.4 * e, e, b))[..., None] * np.array([.88, 1., 1.08]))
    return peinture(im.transpose(1, 0, 2), .8)


def Terre(n=512):
    """Sol nu presque blanc, à coups de pinceau et petits cailloux : la couleur des sommets en fait du sable ou de l'herbe, sans couture."""
    r = np.random.default_rng(131); im = np.full((n, n, 3), .915, np.float32) * (1 + .030 * bruit(n, 90, 131) + .022 * bruit(n, 20, 132, (1, .4)))[..., None]; y, x = np.mgrid[:n, :n]
    for _ in range(1500):  # brins et coups de pinceau
        cx, cy, L, s, k = r.uniform(0, n), r.uniform(0, n), r.uniform(6, 15), r.uniform(-.6, .6), r.choice([.88, .93, 1.07, 1.10], p=[.22, .28, .3, .2]); t = np.arange(int(L)); w = 1.6 * (1 - t / L) + .6
        for q in range(-1, 2): i, j = ((cy - t) % n).astype(int), ((cx + s * t + q * (w > 1)) % n).astype(int); im[i, j] = im[i, j] * (.35 + .65 * k)
    for _ in range(60):  # cailloux
        cx, cy, t = r.uniform(0, n), r.uniform(0, n), r.uniform(1.8, 4.6); u, v = (x - cx + n / 2) % n - n / 2, (y - cy + n / 2) % n - n / 2; d = np.hypot(u, v * 1.35); o = np.hypot(u, (v - t * .8) * 1.6); im = np.where(((d >= t) & (o < t))[..., None], im * .84, im); im = np.where((d < t)[..., None], np.array([1.0, .985, .95]) * r.uniform(.88, 1.0), im)
    return peinture(im, .7)


def Rempart(n=1024):
    """Grands blocs de calcaire presque lisses, aux joints à peine marqués ; claire : la couleur vient des sommets."""
    i, bx, by, u, v = appareil(n, 7, 300, 141, jeu=.18); h, g = direction(u, v, bx, by); bord = coins_ronds(bx, by, 6) + bruit(n, 30, 142) * 1.2; r = np.random.default_rng(143); im = np.array([.950, .940, .915]) * (1 + r.normal(0, .020, i.max() + 1))[i][..., None]
    im = im * (1 + .020 * (1 - 2 * v) + .030 * bruit(n, 170, 144) + .020 * bruit(n, 46, 145) + .014 * bruit(n, 12, 146, (1, .35)))[..., None]; lum = h * .7 + g * .4; arete = adoucir(1.5, 3, bord) * (1 - adoucir(4, 9, bord)); im = im * (1 + .055 * arete * np.clip(lum, -1, 1))[..., None]
    j = (1 - adoucir(.6, 3.2, bord)) * (.55 + .45 * adoucir(-1.2, .6, bruit(n, 80, 147))); im = im * (1 - j[..., None] * np.array([.20, .25, .33])); usure = adoucir(.9, 1.7, bruit(n, 70, 148)); im = im * (1 - usure[..., None] * np.array([.03, .06, .11]))
    trou = nd.gaussian_filter((bruit(n, 10, 149) > 2.5).astype(np.float32), 1.3, mode='wrap'); return peinture(im * (1 - .30 * trou)[..., None], .8)


def Ecailles(n=512):
    """Couverture en écailles rondes : 6 colonnes et 8 rangs, chacun recouvre le suivant."""
    k, rangs = 6, 8; l, c = n / k, n / rangs; r = np.random.default_rng(151); base = np.stack([hexa(q) for q in ('ECE7DA', 'E0DACB', 'F2EEE3', 'D5CEBE', 'E6E0D2')])[r.integers(0, 5, (rangs, k))] * (1 + r.normal(0, .02, (rangs, k, 1))); y, x = np.mgrid[:n, :n] + .5; im = np.zeros((n, n, 3)); vu = np.zeros((n, n), bool)
    for q in (-1, 0, 1):   # le rang du dessus d'abord : il recouvre celui d'en dessous
        j = (y // c).astype(int) + q; X = x / l - .5 * (j % 2); i = np.floor(X).astype(int); u = X - i - .5; t = y / c - j; bas = 1.0 + .62 * np.sqrt(np.clip(1 - (u / .5) ** 2, 0, 1)) - .12; d = (bas - t) * c; ok = (d > 0) & (t > -1) & ~vu
        if q == -1: ok &= t > 0
        e = base[j % rangs, i % k] * (1 + .05 * np.cos(np.pi * u) - .10 * np.clip(1.2 - t, 0, 1))[..., None]; bord = np.exp(-(np.maximum(d - 2.5, 0) / 3.) ** 2); e = e + (1 - e) * (.55 * bord * adoucir(1.5, 3, d))[..., None]; e = e * (1 - .45 * (1 - adoucir(0, 2.2, d)))[..., None]
        ombre = 1 - .30 * np.exp(-np.maximum(((y / c - (j - 1)) - (1.0 + .62 * np.sqrt(np.clip(1 - ((((X + .5) % 1) - .5) / .5) ** 2, 0, 1)) - .12)) * c, 0) / 7.); im = np.where(ok[..., None], e * ombre[..., None], im); vu |= ok
    return peinture(im * (1 + .025 * bruit(n, 60, 152) + .02 * bruit(n, 14, 153))[..., None])


def Lave(n=512):
    """Lave : une croûte sombre en plaques, et le feu qui passe entre elles."""
    i, bord, q = cellules(n, 34, 161, 3); j, fin, _ = cellules(n, 150, 162, 2); r = np.random.default_rng(163); large = 13 + 9 * bruit(n, 120, 164); b = bord + bruit(n, 26, 165) * 3.4 + bruit(n, 9, 166) * 1.3 - large; k = np.clip(-b / 15, 0, 1)   # 0 : au bord d'une plaque, 1 : au milieu d'une fente
    feu = np.stack([np.interp(k, (0, .22, .6, 1), c) for c in ((.86, 1.0, 1.0, 1.0), (.22, .46, .72, .92), (.06, .08, .16, .42))], -1) * (1 + .05 * bruit(n, 18, 167, (1, .5)))[..., None]
    plaque = np.stack([hexa(c) for c in ('4A2C2C', '3C2529', '553231', '432A2E')])[r.integers(0, 4, i.max() + 1)][i] * (1 + .13 * bruit(n, 22, 168) + .08 * bruit(n, 7, 169))[..., None]; veine = (1 - adoucir(.5, 2.6, fin + bruit(n, 14, 170) * .8)) * adoucir(2, 12, b); plaque = plaque * (1 - .35 * veine)[..., None] + np.array([.62, .14, .03]) * (.55 * veine)[..., None]
    rouge = np.exp(-np.maximum(b, 0) / 5.5); plaque = plaque + np.array([.72, .17, .03]) * (.85 * rouge)[..., None]; haut = nd.shift(b, (3, 2), mode='wrap', order=1) - b; plaque = plaque + (.10 * np.clip(haut / 3, 0, 1) * adoucir(2, 6, b))[..., None]; return peinture(np.where((b < 0)[..., None], feu, plaque), .7)


def Chaume(n=512):
    """Toit de paille : quatre rangs de bottes, brins couchés vers le bas."""
    y, x = np.mgrid[:n, :n] + .5; c = n / 4; r = np.random.default_rng(171); brin = .55 * bruit(n, 5, 171, (1, .05)) + .45 * bruit(n, 13, 172, (1, .09)); Y = (y + 9 * bruit(n, 34, 173, (1, .02)) + 5 * bruit(n, 9, 174, (1, .02))) % n; v = (Y % c) / c; rang = (Y // c).astype(int); im = np.full((n, n, 3), 1., np.float32) * hexa('DDB56C') * (1 + r.normal(0, .035, 4))[rang][..., None]
    im = im * (1 + .115 * brin)[..., None]; im = im + (np.array([1, .93, .70]) - im) * (.34 * adoucir(.35, 1.0, v) * adoucir(-.4, 1.2, brin))[..., None]; im = im * (1 - .50 * np.exp(-(v / .11) ** 2) - .12 * (1 - v))[..., None]; t = adoucir(.8, 1.9, bruit(n, 60, 175)); return peinture(im * (1 - t[..., None] * np.array([.05, .10, .10])), .7)


def Cascade(n=512):
    """Eau qui tombe : de longs filets blancs sur du bleu clair."""
    a, b, c = bruit(n, 46, 181, (1, .06)), bruit(n, 17, 182, (1, .05)), bruit(n, 7, 183, (1, .05)); f = .5 * a + .35 * b + .3 * c; t = adoucir(-1.1, .9, f)[..., None]; im = hexa('58BAD8') * (1 - t) + hexa('B4E6F0') * t; e = adoucir(.35, .95, f + .25 * bruit(n, 30, 184, (1, .3)))[..., None]; im = im + (np.array([1., 1., 1.]) - im) * e * .9; return peinture(im * (1 + .02 * bruit(n, 60, 185, (1, .3)))[..., None], .6)


MATIERES = [Pierre, Granit, Dalles, Paves, Crepi, Bois, Tuiles, Tole, Coque, Metal, Lisse, Taille, Herbe, Feuillage, Sable, Roche, Terre, Rempart, Ecailles, Basalte, Ecorce, Lave, Chaume, Cascade]
def une(nom, dossier): enregistrer(dossier, nom, globals()[nom]())


if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    dossier, *noms = sys.argv[1:]; os.makedirs(dossier, exist_ok=True); noms = noms or [f.__name__ for f in MATIERES]
    with ProcessPoolExecutor(3) as p: list(p.map(une, noms, [dossier] * len(noms)))
