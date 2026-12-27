# Une petite boîte à dessiner : chaque forme est une distance signée (négative dedans), en points d'écran. On les
# assemble, puis on les encre sur une feuille transparente. Les bords sont lisses à toutes les tailles.
import re
import numpy as np

K = 2  # pixels par point : net jusque sur un écran 4K


class Feuille:
    """Une image transparente de « l » × « h » points."""

    def __init__(self, l, h):
        self.l, self.h = l, h
        y, x = np.mgrid[0:round(h * K), 0:round(l * K)]
        self.x, self.y = (x + .5) / K, (y + .5) / K
        self.rvb = np.zeros(self.x.shape + (3,))
        self.a = np.zeros(self.x.shape)

    def repere(self, x, y, tour=0., echelle=1.):
        """La même feuille vue d'un point : ses formes se donnent autour de lui, tournées de « tour » degrés. Réduites ou
        grossies, leurs distances sont à multiplier par « echelle »."""
        vue = Feuille.__new__(type(self))
        vue.l, vue.h = self.l, self.h
        X, Y = tourner(self.x - x, self.y - y, -tour)
        vue.x, vue.y = X / echelle, Y / echelle
        return vue

    # ---- formes -----------------------------------------------------------------------------------------------------
    def rond(self, x, y, r):
        return np.hypot(self.x - x, self.y - y) - r

    def boite(self, x, y, l, h, rayon=0., tour=0.):
        """Rectangle arrondi, donné par son milieu ; « tour » en degrés."""
        X, Y = tourner(self.x - x, self.y - y, -tour)
        dx, dy = np.abs(X) - l / 2 + rayon, np.abs(Y) - h / 2 + rayon
        return np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0) - rayon

    def poly(self, points, rayon=0.):
        """Polygone fermé, aux coins arrondis vers l'extérieur."""
        P = np.asarray(points, float)
        d = np.full(self.x.shape, np.inf)
        dedans = np.zeros(self.x.shape, bool)
        for a, b in zip(P, np.roll(P, -1, 0)):
            d = np.minimum(d, self._segment(a, b))
            if a[1] != b[1]:
                coupe = (a[1] > self.y) != (b[1] > self.y)
                dedans ^= coupe & (self.x < (b[0] - a[0]) * (self.y - a[1]) / (b[1] - a[1]) + a[0])
        return np.where(dedans, -d, d) - rayon

    def chemin(self, texte, rayon=0.):
        """Contour fermé écrit comme en SVG (M, L, C, Q, Z, en coordonnées absolues)."""
        return self.poly(aplatir(texte), rayon)

    def trait(self, points, largeur):
        """Ligne brisée aux bouts ronds ; « points » peut être un chemin."""
        P = aplatir(points) if isinstance(points, str) else np.asarray(points, float)
        d = np.full(self.x.shape, np.inf)
        for a, b in zip(P[:-1], P[1:]):
            d = np.minimum(d, self._segment(a, b))
        return d - largeur / 2

    def arc(self, x, y, r, debut, fin, largeur):
        """Arc de cercle, de « debut » à « fin » en degrés, dans le sens des aiguilles (0 : à droite)."""
        t = np.radians(np.linspace(debut, fin, max(8, int(abs(fin - debut) / 5))))
        return self.trait(np.c_[x + r * np.cos(t), y + r * np.sin(t)], largeur)

    def _segment(self, a, b):
        ex, ey = b[0] - a[0], b[1] - a[1]
        wx, wy = self.x - a[0], self.y - a[1]
        t = np.clip((wx * ex + wy * ey) / max(ex * ex + ey * ey, 1e-12), 0, 1)
        return np.hypot(wx - ex * t, wy - ey * t)

    # ---- encre ------------------------------------------------------------------------------------------------------
    def encrer(self, d, couleur, force=1.):
        """Pose une couleur (« RRVVBB », ou une par pixel) dans la forme, par-dessus ce qui est déjà là."""
        a = np.clip(.5 - d * K, 0, 1) * force
        c = teinte(couleur) if isinstance(couleur, str) else couleur
        reste = self.a * (1 - a)
        total = a + reste
        self.rvb = (c * a[..., None] + self.rvb * reste[..., None]) / np.maximum(total, 1e-9)[..., None]
        self.a = total

    def percer(self, d):
        self.a = self.a * np.clip(.5 + d * K, 0, 1)

    def halo(self, d, couleur, rayon, force):
        """Ombre douce autour de la forme, sous ce qui sera posé ensuite."""
        marge = np.minimum(np.minimum(self.x, self.l - self.x), np.minimum(self.y, self.h - self.y))
        a = np.exp(-(np.maximum(d, 0) / rayon) ** 2) * force * np.clip(marge / 4, 0, 1)
        reste = self.a * (1 - a)
        total = a + reste
        self.rvb = (teinte(couleur) * a[..., None] + self.rvb * reste[..., None]) / np.maximum(total, 1e-9)[..., None]
        self.a = total

    def degrade(self, haut, bas, de=0., a=None):
        """Une couleur par pixel, de haut en bas."""
        t = np.clip((self.y - de) / ((self.h if a is None else a) - de), 0, 1)[..., None]
        return teinte(haut) * (1 - t) + teinte(bas) * t

    def pixels(self):
        rvba = np.dstack([self.rvb, self.a])
        return (np.clip(rvba, 0, 1) * 255 + .5).astype(np.uint8)


def teinte(texte):
    return np.array([int(texte[i:i + 2], 16) for i in (0, 2, 4)]) / 255


def tourner(x, y, degres):
    c, s = np.cos(np.radians(degres)), np.sin(np.radians(degres))
    return x * c - y * s, x * s + y * c


def union(*formes):
    d = formes[0]
    for f in formes[1:]:
        d = np.minimum(d, f)
    return d


def fondre(a, b, k):
    """Union aux raccords arrondis."""
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def commun(*formes):
    d = formes[0]
    for f in formes[1:]:
        d = np.maximum(d, f)
    return d


def moins(a, *formes):
    for f in formes:
        a = np.maximum(a, -f)
    return a


def aplatir(texte, pas=14):
    """Un chemin SVG (M, L, C, Q, Z) en suite de points."""
    points = []
    for lettre, suite in re.findall(r'([MLCQZ])([^MLCQZ]*)', texte):
        v = [float(n) for n in re.findall(r'-?\d*\.?\d+', suite)]
        P = np.array(v).reshape(-1, 2)
        if lettre in 'ML':
            points += [tuple(p) for p in P]
        elif lettre in 'CQ':
            n = 3 if lettre == 'C' else 2
            for i in range(0, len(P), n):
                p0, reste = np.array(points[-1]), P[i:i + n]
                t = np.linspace(0, 1, pas + 1)[1:, None]
                if n == 3:
                    c = (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * reste[0] + 3 * (1 - t) * t * t * reste[1] + t ** 3 * reste[2]
                else:
                    c = (1 - t) ** 2 * p0 + 2 * (1 - t) * t * reste[0] + t * t * reste[1]
                points += [tuple(p) for p in c]
    return np.array(points)
