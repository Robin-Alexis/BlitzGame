"""Visages d'adultes, beaux et réguliers, comme les héros d'un jeu cartoon moderne : volumes doux, mâchoire nette, nez droit, les deux côtés pareils.
Aucun visage n'est déformé : ce qui distingue un personnage, c'est sa carrure, sa coiffure, sa barbe et sa tenue ; ses blessures sont peintes, ou posées à
plat. Repère du visage : le milieu entre les yeux et la nuque, l'avant vers -Z, le menton à -0,56, le sommet du crâne à +0,60 ; Visage.poser le met à sa
taille et à sa place sur le corps."""
import numpy as np
from personnages_formes import *
from peinture_personnages import *


def sym(P): return np.abs(P) * (1, 0, 0) + P * (0, 1, 1)   # tout ramené du côté droit


class Visage:
    """large, machoire, menton, front = carrure (1 = Malo) ; joue = creux des joues ; nez = (largeur, longueur) ; oeil = (écart, hauteur, rayon) ;
    ouvert = (haut, bas) de l'oeil ; regard = pente des paupières (0 = doux) ; bouche = (demi-largeur, hauteur, sourire) ; levres = épaisseur ;
    oreille = taille ; cou = rayon. Tout est sculpté du côté droit : le gauche est son miroir exact."""

    def __init__(s, centre=(0, 1.64, -.02), e=.874, large=1., machoire=1., menton=1., front=1., joue=1., nez=(1., 1.), oeil=(.170, .030, .093),
                 ouvert=(.027, -.045), regard=.08, bouche=(.122, -.294, .026), levres=1., oreille=1., cou=.255):
        s.centre, s.e, s.ouvert, s.nez = np.array(centre, float), e, ouvert, nez; x, h, r = oeil; s.oeil, s.r = np.array([x, h, -.318]), r
        s.cil, s.cil_bas = unite((-regard, 1, .20)), unite((.05, 1, -.10))
        f = s._os(s._crane(large, machoire, front), large, machoire, menton, joue); f = s._nez(s._orbites(f), *nez); s.levre, f = s._bouche(f, *bouche, levres)
        s.nue = f.double(.010); s.pavillon = s._oreille(oreille).double(); s.globe = s.poser(boule(s.oeil, r))
        s.forme = reunir(.05, s.poser(reunir(.02, s.nue, s.pavillon)), s._cou(cou))

    # --- repères
    def poser(s, f): return f.pose(s.centre, None, s.e)                                      # du repère du visage au corps
    def ici(s, P): return (P - s.centre) / s.e                                               # et l'inverse, pour des points
    def sur(s, x, y, plus=0.): p, n = poser_sur(s.nue, (x, y, 0), (0, 0, -1)); return p + n * plus   # point du visage vu de face

    # --- sculpture
    def _crane(s, l, m, fr):
        c = [(-.565, 0, -.250, .085 * m, .130, .08, 2.3), (-.53, 0, -.225, .150 * m, .220, .16, 2.5), (-.46, 0, -.170, .232 * m, .280, .24, 2.7), (-.36, 0, -.10, .298 * m, .338, .29, 2.8),
             (-.24, 0, -.04, .345 * (l + m) / 2, .383, .35, 2.7), (-.12, 0, .0, .378 * l, .408, .42, 2.5), (0, 0, .02, .394 * l, .420, .46, 2.5), (.12, 0, .03, .402 * l, .442, .48, 2.5),
             (.25, 0, .04, .400 * l * fr, .440, .465, 2.35), (.40, 0, .05, .360 * l * fr, .388, .415, 2.2), (.52, 0, .06, .280 * l * fr, .290, .315, 2.1), (.60, 0, .06, .16 * l, .16, .18, 2.)]
        return fuseau(c, .06)

    def _os(s, f, l, m, menton, joue):
        """Arcade, tempes, pommettes, joues, mâchoire et menton : tout est fondu, aucune arête."""
        f = f.fondu(tube([(0, .112, -.392), (.10, .128, -.406), (.21, .134, -.376), (.300 * l, .104, -.296), (.350 * l, .04, -.19)], (.034, .044, .044, .036, .028)), .060)
        f = f.creuse(oeuf((.485 * l, .16, -.20), (.080, .16, .16)), .10)
        f = f.fondu(oeuf((.248 * l, -.090, -.262), (.112, .075, .100), rotation(y=-36, z=-6)), .130).creuse(oeuf((.430 * l, -.245, -.300), (.080, .115, .150), rotation(y=-30)), .10 * joue + .001)
        f = f.fondu(tube([(.322 * m, -.10, .06), (.332 * m, -.265, .030), (.290 * m, -.388, -.080), (.205 * m, -.466, -.220), (.12 * m, -.502, -.315)], (.035, .054, .060, .055, .045)), .060)
        return f.fondu(oeuf((0, -.285, -.342), (.165, .125, .112)), .08).fondu(coussin((0, -.470, -.385), (.142 * menton, .082 * menton, .112), (3.2, 2.6)), .050)

    def _orbites(s, f):
        """Orbites douces sous l'arcade, deux paupières autour du globe."""
        x, h, _ = o = s.oeil; r = s.r; k = r / .086; f = f.creuse(oeuf((x + .004, h + .004, -.470), (.112 * k, .072 * k, .092)), .055)
        haut = boule(o, r + .018).taille(champ(lambda P: -((P - o - (0, s.ouvert[0], 0)) @ s.cil)), .010); bas = boule(o, r + .011).taille(champ(lambda P: (P - o - (0, s.ouvert[1], 0)) @ s.cil_bas), .010)
        return f.fondu(haut, .022).fondu(bas, .030)

    def _nez(s, f, a, b):
        """Nez droit : l'arête, le bout, une aile, une narine."""
        y = lambda v: v * b; f = f.fondu(tube([(0, .085, -.382), (0, y(.02), -.430), (0, y(-.050), -.482), (0, y(-.108), -.520)], np.array((.030, .033, .037, .042)) * a), .044)
        f = f.fondu(oeuf((0, y(-.118), -.526), (.048 * a, .042, .044)), .026).fondu(oeuf((.052 * a, y(-.138), -.474), (.031 * a, .030, .046), rotation(y=-12)), .024)
        return f.creuse(oeuf((.026 * a, y(-.168), -.500), (.015, .010, .022), rotation(y=14, x=8)), .010)

    def _bouche(s, f, w, y, sourire, levres):
        """Bouche fermée, un léger sourire égal des deux côtés. Rend aussi sa ligne, d'un coin à l'autre."""
        f = f.creuse(tube([(0, y - .076, -.500), (.080, y - .066, -.484)], (.014, .006)), .045); x = np.linspace(0, w, 7); u = x / w; plein = np.sqrt(np.clip(1 - u ** 2, 0, 1)) + .04
        q = np.array([poser_sur(f, (a, y + sourire * (a / w) ** 2, 0), (0, 0, -1))[0] for a in x]); v = lambda dy, dz: q + np.stack([0 * u, dy, dz + 0 * u], 1)
        f = f.fondu(tube(v(.010 + .005 * plein, .010), .003 + .011 * levres * plein, 3), .022).fondu(tube(v(-.012 - .010 * plein, .010), .003 + .016 * levres * plein ** 1.3, 3), .028)
        return np.concatenate([q[:0:-1] * (-1, 1, 1), q]), f.creuse(tube(q + (0, 0, -.004), .003 + .006 * plein ** .5, 3), .012)

    def _oreille(s, t):
        """Pavillon, ourlet, conque, lobe."""
        R = rotation(y=-24, x=-10); o = np.array([.386, -.020, .055]); P = lambda x, y, z: o + R @ (np.array([x, y, z]) * t)
        base = oeuf(P(.022, .0, .035), np.array((.024, .125, .080)) * t, R).fondu(oeuf(P(.018, -.108, .008), np.array((.018, .045, .034)) * t, R), .03)
        ourlet = tube([P(.018, .005, -.030), P(.034, .070, -.026), P(.044, .118, .020), P(.048, .098, .078), P(.046, .020, .104), P(.038, -.060, .078), P(.026, -.112, .034)], np.array((.010, .015, .018, .018, .017, .014, .010)) * t)
        return base.fondu(ourlet, .014).creuse(oeuf(P(.050, -.004, .026), np.array((.030, .070, .042)) * t, R), .020)

    def _cou(s, r):
        """Cou solide, ses deux muscles de côté."""
        c = fuseau([(.80, 0, .05, r * 1.22, r * 1.05, r * 1.15, 2.2), (1.02, 0, .045, r * 1.06, r * .98, r * 1.04, 2.2), (1.22, 0, .035, r, r * .92, r, 2.2), (1.52, 0, .03, r * 1.02, r * .84, r * 1.10, 2.2)], .03)
        return c.fondu(tube([(r * .98, 1.50, .06), (r * .74, 1.24, -r * .46), (r * .34, .98, -r * .82)], (.036, .042, .028)).double(.03), .070)


# ---------------------------------------------------------------- poils
def _hasard(i, g): v = np.sin(i * 12.9898 + g * 78.233) * 43758.5453; return v - np.floor(v)


class Barbe:
    """Barbe et cheveux courts, bien taillés : une seule masse qui suit la peau, avec quelques grandes mèches douces qui descendent vers le menton.
    haut = (angles, hauteurs) du bord sur les joues et les tempes (0 devant, 3,14 derrière) ; bas = (z, hauteurs) du bord sous la mâchoire et à la nuque ;
    epais = épaisseur ; large, relief = largeur et creux des mèches ; moustache = grosseur (0 : aucune) ; volume = une forme en plus, pour une barbe longue."""
    def __init__(s, t, haut, bas, epais=.020, large=.150, relief=.009, moustache=1., volume=None):
        s.dessus = t.nue.fondu(volume, .07) if volume else t.nue; s.t, s.haut, s.bas, s.epais, s.large, s.relief = t, haut, bas, epais, large, relief; L = t.levre; w = L[-1, 0]; y = lambda x: float(np.interp(x, L[:, 0], L[:, 1])); f = Forme(s._distance)
        if moustache: f = f.fondu(tube([t.sur(0, y(0) + .038, .001), t.sur(w * .45, y(w * .45) + .032, .006), t.sur(w * 1.08, y(w) + .002, .003), t.sur(w * 1.40, y(w) - .070, -.004)], np.array((.026, .027, .022, .018)) * moustache).double(.006), .022)
        s.forme = t.poser(f)

    def ici(s, q):
        """Place dans la mèche (-1 à 1), son numéro, distance au bord de la barbe (positive dedans)."""
        a = np.arctan2(np.abs(q[:, 0]), -q[:, 2]); c = np.arctan2(a * .40, q[:, 1] + 1.10) * .85 / s.large + .5; i = np.floor(c); u = 2 * (c - i) - 1; L = s.t.levre; w = L[-1, 0]; dy = q[:, 1] - np.interp(q[:, 0], L[:, 0], L[:, 1])
        bouche = (np.hypot(q[:, 0] / (w * 1.03), np.where(dy > 0, dy / .020, -dy / .038)) - 1) * .036 + (q[:, 2] > -.2)
        return u, i, np.minimum.reduce([np.interp(a, *s.haut) - q[:, 1], q[:, 1] - np.interp(q[:, 2], *s.bas) - .020 * u ** 2, bouche, s.t.pavillon(q) - .016])

    def _distance(s, q):
        d = s.dessus(q); r = np.where(d > 0, d, .1); i = np.flatnonzero(np.abs(d) < .20)
        if len(i): u, _, b = s.ici(q[i]); e = s.epais * pas(b, -.012, .060) - s.relief * (.5 - .5 * np.cos(np.pi * u)) * pas(b, .0, .06); r[i] = np.maximum(-fondre(-(d[i] - e), b, .010), -(s.t.nue(q[i]) + .05))
        return r

    def peindre(s, couleur):
        """Une seule couleur : chaque mèche un peu plus claire au milieu, de longs coups de pinceau, le bord qui se fond dans la peau."""
        def f(p):
            q = s.t.ici(p.P); u, k, b = s.ici(q); a = np.arctan2(np.abs(q[:, 0]), -q[:, 2]); poil = bruit(np.stack([(k + u * .5) * 1.6, q[:, 1] * .9 + a, 0 * a], 1), 4.2, 2, g=3) - .5
            return p.uni(couleur) * (.94 + .30 * (.5 + .5 * np.cos(np.pi * u)) + .46 * poil + .12 * (_hasard(k, 5) - .5))[:, None], {'ombre': .8, 'arete': .4, 'creux': .5}
        return f


def sourcil(t, contour, epais=.022, k=.010):
    """Sourcil droit, posé sur l'arcade : contour = points (x, y) vus de face, du nez à la tempe puis retour."""
    return t.poser(t.nue.grossi(epais).taille(polygone(contour, .015, 'xy', -1), k))


# ---------------------------------------------------------------- peinture
def peindre_oeil(t, iris, grand=.64, blanc='E4DCCD'):
    """L'oeil : blanc chaud, iris cerclé (grand = sa taille), pupille, un reflet au milieu en haut ; l'ombre de la paupière."""
    def f(p):
        d = unite(t.ici(p.P) - t.oeil); a, b = d[:, 0], d[:, 1]; r = np.hypot(a, b); devant = d[:, 2] < 0; X = vers(p.uni(blanc), 'B98870', .30 * pas(np.abs(a), .55, .95)); c = hexa(iris)
        I = vers(plat(c * .66, p.n), np.clip(c * 1.5 + .06, 0, 1), pas(-b, -.30, .45)); I = vers(I, c * .22, pas(r, grand - .13, grand - .03)); X = vers(X, I, pas(-(r - grand), 0, .05) * devant); X = vers(X, '0B090C', pas(-(r - .44 * grand), 0, .05) * devant)
        X = vers(X, 'FFFFFF', pas(-(np.hypot(a, (b - .20) * 1.2) - .12), 0, .05) * devant); return fonce(X, .42 * pas(d[:, 1], .06, .42)), {'ombre': .20, 'arete': 0, 'creux': 0}
    return f


def peindre_visage(t, teint='CF9264', rouge='C2563A', cils='2A1512', extra=None):
    """Peau unie, un peu de chaleur aux joues, au nez et aux oreilles ; paupières et lèvres à peine teintées, un trait sombre pour les cils et la bouche.
    extra(p, q, X) ajoute les blessures et ce qui est propre au personnage (q = repère du visage)."""
    def f(p):
        q = t.ici(p.P); g = sym(q); X = p.uni(teint); tache = lambda c, r: pas(np.exp(-(((g - c) / r) ** 2).sum(1)), .05, .85)
        for c, r, k in (((.245, -.125, -.38), (.120, .085, .16), .26), ((0, -.130, -.56), (.070, .060, .09), .28), ((.43, -.02, .08), (.07, .16, .12), .40)): X = vers(X, rouge, k * tache(c, r))
        X = vers(X, 'EDB785', .22 * pas(p.rond, .10, .60) * pas(p.D[:, 1], -.30, .45)); o = np.linalg.norm(g - t.oeil, axis=1) - t.r; yeux = g[:, 2] < -.26
        hau = (g - t.oeil - (0, t.ouvert[0], 0)) @ t.cil; ba = (g - t.oeil - (0, t.ouvert[1], 0)) @ t.cil_bas; paup = pas(.030 - o, 0, .012) * yeux
        X = vers(X, 'A96844', .45 * paup * (hau > 0)); X = vers(X, 'B0664A', .35 * paup * trait(ba, .010)); X = vers(X, cils, .95 * pas(-hau, -.017, -.007) * paup * (hau > -.03) * (g[:, 1] > t.oeil[1] - .012))
        L = t.levre; w = L[-1, 0]; dy = q[:, 1] - np.interp(q[:, 0], L[:, 0], L[:, 1]); bouche = q[:, 2] < -.28; bord = np.sqrt(np.clip(1 - (g[:, 0] / w) ** 2, 0, 1))
        X = vers(X, 'B4614A', .58 * bord * bouche * pas(.045 * bord - np.where(dy > 0, dy * 1.6, -dy), 0, .012)); X = vers(X, '4A1C14', .85 * bouche * trait(dy, .0062) * pas(w + .010 - g[:, 0], 0, .016))
        X = vers(X, '4A1C14', .75 * pas(-(((g - (.026 * t.nez[0], -.168 * t.nez[1], -.500)) / (.018, .013, .028)) ** 2).sum(1), -1.3, -.6)); return (extra(p, q, X) if extra else X), {'ombre': .50, 'creux': .20, 'arete': .12}
    return f


def peindre_sourcil(t, couleur, extra=None):
    """Poils couchés vers la tempe, le dessus un peu plus clair."""
    def f(p):
        q = t.ici(p.P); g = sym(q); X = p.uni(couleur) * (1 + .40 * pas(p.D[:, 1], .1, .8) + .30 * (bruit(np.stack([g[:, 0] * .35 + g[:, 1] * .2, g[:, 1] - g[:, 0] * .35, 0 * g[:, 0]], 1), 42, 2, g=7) - .5))[:, None]
        return (extra(p, q, X) if extra else X), {'ombre': .7, 'arete': .5}
    return f
