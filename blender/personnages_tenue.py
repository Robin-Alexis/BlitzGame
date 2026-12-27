"""De quoi habiller un soldat : poches, sangles, boucles, guêtres, brodequins, plis de tissu ; formes et peinture, réglables pour chaque classe.
Tout est donné dans le repère du corps d'échelle 1, côté droit (personnages.py)."""
import numpy as np
from math import pi
from personnages import SOL
from personnages_formes import *
from peinture_personnages import *


def sym(P): return np.abs(P) * (1, 0, 0) + P * (0, 1, 1)   # tout ramené du côté droit
def panneau(corps, contour, epais, k=.03): return corps.grossi(epais).taille(contour, k)       # une épaisseur posée sur le corps, dans un contour, aux bords ronds
def bande(corps, y, demi, epais, k=.02): return corps.grossi(epais).taille(champ(lambda P: np.abs(P[:, 1] - y) - demi), k)   # ceinture, sangle, revers


def froisse(ech=5., haut=.010, etire=(1, 1, 1), ou=None):
    """Petits plis de tissu : des crêtes douces, pour Piece.grave ou Forme.grossi ; ou(P) = 0 à 1, là où il y en a."""
    def f(P): h = haut * (1 - 2.2 * np.abs(bruit(P, ech, 2, etire=etire, g=41) - .5) * 2); return h * ou(P) if ou else h
    return f


# ---------------------------------------------------------------- poches
class Poche:
    """Une poche posée sur une surface, avec son rabat. Le point est cherché depuis « depuis » dans la direction « vers » ; demi = demi-largeur, demi-hauteur,
    demi-épaisseur ; droit = 1 : elle pend droit, 0 : elle suit la pente ; sort = part de l'épaisseur qui dépasse."""
    def __init__(s, f, depuis, vers_, demi, rabat=.42, droit=.75, sort=.55, n=(6., 3.4), tourne=0.):
        q, no = poser_sur(f, depuis, vers_); no = unite(no * (1, 1 - droit, 1)); s.R = axes(no) @ rotation(z=tourne); s.demi = np.array(demi, float); a, b, e = s.demi
        s.c = q + no * e * sort; s.corps = coussin(s.c, s.demi, n, s.R); s.haut = s.c + s.R[:, 1] * b * (1 - rabat); s.bas_rabat = b * (1 - 2 * rabat) - .010
        s.rabat = coussin(s.haut + s.R[:, 2] * .006, (a + .010, b * rabat + .010, e + .012), n, s.R); s.forme = s.corps | s.rabat

    def ici(s, P): return (P - s.c) @ s.R


def peindre_poche(s, couleur, rabat=None, bouton='laiton', fil='fil', sale=.35):
    """Toile de la poche, rabat, piqûres tout autour, bouton de métal, terre dans le bas."""
    def f(p):
        q = s.ici(p.P); a, b, e = s.demi; r = s.rabat(p.P) < .005; X = np.where(r[:, None], tissu(p, rabat or couleur), tissu(p, couleur)); devant = q[:, 2] > e * .30
        d = np.where(r, np.minimum(a + .010 - np.abs(q[:, 0]), q[:, 1] - s.bas_rabat), np.minimum(a - np.abs(q[:, 0]), q[:, 1] + b)) - .024
        X = couture(X, np.where(devant, d, 9), q[:, 0] + q[:, 1], p.c.get(fil, fil), .007, .040, .50); X = poussiere(p, X, sale * pas(-q[:, 1], -b, b)); o = np.hypot(q[:, 0], q[:, 1] - s.bas_rabat - .040) + 9 * ~devant
        X = fonce(X, .45 * trait(o - .024, .007)); X = vers(X, p.uni(bouton) * (.80 + 9 * np.clip(q[:, 1] - s.bas_rabat - .040, -.03, .03))[:, None], pas(-o, -.023, -.017)) if bouton else X; return X, {'creux': .5}
    return f


def boucle(c, R, demi, gros=.014, ardillon=True):
    """Boucle rectangulaire : un cadre de métal posé en c (R = largeur, hauteur, dehors) et son ardillon."""
    a, b = demi; cadre = boite(c, (a, b, gros), gros * .8, R).creuse(boite(c, (a - gros * 1.9, b - gros * 1.9, .2), .008, R), .008)
    return cadre.fondu(tube([c + R @ np.array([-a + gros, 0, gros * .6]), c + R @ np.array([a - gros * .5, 0, gros * .9])], gros * .55, 2), .004) if ardillon else cadre


# ---------------------------------------------------------------- pieds
_AVANT = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)   # colonnes : largeur, avant, haut


class Brodequin:
    """Gros soulier montant de droite, sous l'articulation de la cheville : cuir, semelle à talon, bout dur, lacets."""
    def __init__(s, o, large=1., long=1., bout=1., tourne=-9., tige=.30, gros=1.):
        k = o.points['cheville']; s.R = rotation(y=tourne) @ _AVANT; s.o = np.array([k[0], SOL, k[2]]); l, g = large, long; s.long = g
        c = [(-.25, 0, .16, .10 * l, .13, .10, 2.2), (-.20, 0, .16, .150 * l, .145, .22, 2.4), (-.08, 0, .16, .170 * l, .155, .33, 2.5), (.08, 0, .16, .168 * l, .155, .34, 2.5), (.24, 0, .15, .182 * l, .145, .235, 2.6),
             (.40, 0, .14, .210 * l, .135, .165 * bout, 2.6), (.54, 0, .13, .212 * l, .125, .140 * bout, 2.5), (.64, 0, .12, .175 * l, .115, .120 * bout, 2.2), (.70, 0, .11, .11 * l, .09, .08 * bout, 2.)]
        pied = fuseau([(t * g, *r) for t, *r in c], .05).pose(s.o, s.R); haut = tube([k + (0, -.06, .02), k + (-.002, tige, .025)], (.165 * gros, .150 * gros)); s.axe = k
        s.cuir = pied.fondu(haut, .10).taille(champ(lambda P: SOL + .06 - P[:, 1]), .02)
        sem = fuseau([(t * g + (-.028 if t < 0 else .028), x, z, w + .030, b, h, n) for t, x, z, w, b, h, n in c], .05).pose(s.o, s.R); dessous = champ(lambda P: SOL - P[:, 1])
        cambre = champ(lambda P: np.maximum(np.abs(s.ici(P)[:, 1] - .055 * g) - .055, P[:, 1] - SOL - .042))
        s.semelle = sem.taille(champ(lambda P: P[:, 1] - SOL - .100), .018).taille(dessous, .012).creuse(cambre, .012)

    def ici(s, P): return (P - s.o) @ s.R     # largeur, avant, hauteur

    def peindre(s, p):
        """Cuir brun usé : bout dur, piqûres, languette, lacets, poussière près du sol."""
        q = s.ici(p.P); x, av, y = q[:, 0], q[:, 1], q[:, 2]; g = s.long; X = cuir(p, 'botte', .75); bord = av - .455 * g + .5 * x * x; X = fonce(X, .16 * pas(bord, -.004, .004)); X = fonce(X, .60 * trait(bord, .007))
        X = couture(X, bord + .024, x, p.c['fil'], .007, .038, .5); quartier = av - .10 * g - .35 * np.abs(x) + .30 * (y - .3); X = fonce(X, .45 * trait(quartier, .007) * (np.abs(x) > .055)); X = couture(X, np.where(np.abs(x) > .07, quartier + .022, 9), y, p.c['fil'], .007, .038, .45)
        ou = pas(.085 - np.abs(x), 0, .010) * (av > -.02) * pas(.40 * g - av, 0, .02); X = fonce(X, .35 * ou); le = y - .62 * np.clip(av, 0, 1); u = (le / .075) % 1; v = x / .078
        d = np.minimum.reduce([np.abs((v * c + 1) / 2 - (u + k)) for c in (1, -1) for k in (-1, 0, 1)]); X = vers(X, p.c['lacet'], .9 * ou * pas(.13 - d, 0, .05)); return poussiere(p, X, .85 * pas(-y, -.30, -.04), force=.72)

    def peindre_semelle(s, p):
        """Gomme sombre, couche de cuir claire, terre séchée."""
        y = p.P[:, 1] - SOL; X = p.uni('gomme') * (1 + .16 * (bruit(p.P, 9, 2, g=4) - .5))[:, None]; X = vers(X, p.teinte('botte') * 1.05, .8 * pas(y, .062, .068)); X = fonce(X, .5 * trait(y - .064, .006)); return poussiere(p, X, .9 * pas(-y, -.12, -.01), force=.75)


class Guetre:
    """Guêtre de toile de droite, de la cheville à mi-mollet, avec ses pattes bouclées sur le côté. haut = hauteur du bord ; mollet, bas = rayons."""
    def __init__(s, o, haut=-2.24, mollet=.212, bas=.172, avance=.16):
        k = o.points['cheville']; g = o.points['genou']; x = lambda y: np.interp(y, (k[1], g[1]), (k[0], g[0])); s.haut, s.x = haut, x
        corps = tube([(x(haut + .02), haut + .02, .035), (x(-2.44), -2.44, .042), (x(-2.62), -2.62, .028), (k[0], k[1] - .02, .012), (k[0], k[1] - .11, -.01)], (mollet, mollet * .985, bas * 1.02, bas, bas * 1.10))
        sens = rotation(y=-9); cou_de_pied = oeuf(k + sens @ (0, -.06, -.12), (.140, .112, avance + .05), sens @ rotation(x=-24)); s.bas_bord = lambda P: k[1] - .115 - P[:, 1] + .42 * np.clip(.02 - P[:, 2], -.06, .5)
        s.nue = corps.fondu(cou_de_pied, .08); f = s.nue.taille(champ(lambda P: P[:, 1] - haut), .018).taille(champ(s.bas_bord), .016); ourlet = tore((x(haut), haut - .030, .037), (0, 1, 0), mollet - .002, .020, 1.6); s.forme = f.fondu(ourlet, .012); s.pattes = []
        for y in (haut - .13, haut - .27, haut - .41):
            q, n = sur_axe(s.nue, (x(y), .03), 100, y); s.pattes.append((q, axes(n * (1, 0, 1)), y))
        s.sangles = union(*[bande(s.nue, y, .026, .016, .010).taille(champ(lambda P, q=q: q[0] - .14 - P[:, 0]), .01) for q, _, y in s.pattes]); s.boucles = union(*[boucle(q + R[:, 2] * .020, R, (.036, .034), .009) for q, R, _ in s.pattes])

    def peindre(s, p):
        P = p.P; X = tissu(p, 'guetre', .07, use=.5); bord = P[:, 2] + .07 - 1.0 * (P[:, 0] - s.x(P[:, 1])); X = fonce(X, .45 * trait(bord, .008) * (P[:, 0] > s.x(P[:, 1]))); X = couture(X, np.where(P[:, 0] > s.x(P[:, 1]), bord - .026, 9), P[:, 1], p.c['fil'], .007, .040, .5)
        X = couture(X, P[:, 1] - s.haut + .060, np.arctan2(P[:, 2], P[:, 0] - s.x(P[:, 1])) * .2, p.c['fil'], .007, .040, .45); X = couture(X, s.bas_bord(P) + .035, P[:, 2], p.c['fil'], .007, .040, .45); return poussiere(p, X, .95 * pas(-P[:, 1], 2.35, 2.90), force=.62)
