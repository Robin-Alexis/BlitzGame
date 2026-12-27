"""Le corps des personnages : bras, manches, pantalon, bandes de cartouches, avec leur peinture. Tout suit les articulations de la classe.
Côté droit, corps d'échelle 1 (personnages.py) ; le visage est dans personnages_visage.py, les accessoires dans personnages_tenue.py."""
import numpy as np
from math import pi
from scipy.spatial import cKDTree
from personnages_formes import *
from personnages_formes import _tube
from personnages_tenue import *
from peinture_personnages import *


# ---------------------------------------------------------------- bras
class Bras:
    """Bras droit pendant le long du corps ; t = 0 à l'épaule, 1 au coude, 2 au poignet. gros = force des muscles, poignet = son rayon."""

    def __init__(s, o, gros=1., poignet=.088):
        s.o, s.gros = o, gros; s.e, s.c, s.p = (o.points[k] for k in ('epaule', 'coude', 'poignet')); en, g = s.en, gros
        s.axe = tube([en(-.02), en(.32), en(.58), en(.84), en(1.), en(1.24, 0, -.006), en(1.52), en(1.78), en(2.)],
                     [.150 * g, .170 * g, .160 * g, .144 * g, .136 * g, .150 * g, .132 * g, .5 * (.112 * g + poignet * 1.15), poignet])
        s.nu = s._muscles()

    def en(s, t, dehors=0., arriere=0.):
        """Un point du bras, décalé vers l'extérieur et vers l'arrière (studs)."""
        a, b, u = (s.e, s.c, t) if t <= 1 else (s.c, s.p, t - 1); d = unite(b - a)
        return a + (b - a) * u + np.array([-d[1], d[0], 0]) * dehors + np.array([0, 0, arriere])

    def place(s, P):
        """La place t de chaque point le long du bras."""
        def part(a, b): d = b - a; return (P - a) @ d / (d @ d)
        haut, bas = part(s.e, s.c), part(s.c, s.p); return np.where(haut < 1, haut, 1 + np.maximum(bas, 0))

    def _muscles(s):
        """Deltoïde, biceps, triceps, avant-bras et coude, fondus les uns dans les autres."""
        en, g = s.en, s.gros; m = lambda pts, r, k: (tube([en(t, x * g, z * g) for t, x, z in pts], np.array(r) * g), k * g)
        f = s.axe
        for forme, k in (m([(.00, .020, 0), (.20, .050, 0), (.46, .045, 0)], (.140, .155, .070), .08),              # deltoïde
                         m([(.38, -.01, -.060), (.62, 0, -.082), (.92, 0, -.040)], (.070, .108, .050), .06),       # biceps
                         m([(.32, .01, .070), (.58, .02, .080), (.90, .01, .040)], (.070, .105, .050), .06),        # triceps
                         m([(.92, .035, -.030), (1.22, .060, -.020), (1.56, .020, -.006)], (.055, .085, .042), .06),  # dessus de l'avant-bras
                         m([(1.02, -.030, -.010), (1.28, -.045, -.010), (1.60, -.018, 0)], (.050, .078, .040), .06),
                         m([(.97, 0, .085), (1.04, 0, .085)], (.050, .046), .05)): f = f.fondu(forme, k)
        return f

    def manche(s, bout, rayons=(.150, .212, .222, .208, .200, .186, .170, .150), plis=1., ample=1.):
        """Manche de l'épaule à « bout » (moins de 1 : retroussée au-dessus du coude ; vers 1,9 : longue), avec ses grands plis."""
        en = s.en; r = np.array(rayons) * ample; pts = [s.e + (-.24, .022, .03), en(.03, -.02), en(.33), en(.66), en(.97), en(1.25), en(1.55), en(1.95)]
        n = 5 if bout < 1.1 else 8; f = tube(pts[:n], r[:n]).taille(champ(lambda P: s.place(P) - bout), .02)
        h = lambda t: en(t)[1]; axe = lambda y: (float(np.interp(y, (s.p[1], s.c[1], s.e[1]), (s.p[0], s.c[0], s.e[0]))), 0)
        l = [([(-140, h(.68)), (-80, h(.77)), (-20, h(.72))], .024), ([(0, h(.65)), (60, h(.73)), (130, h(.70))], .024), ([(-60, h(.46)), (0, h(.55)), (50, h(.52))], .022),
             ([(70, h(.36)), (130, h(.47)), (190, h(.42))], .024), ([(160, h(.65)), (200, h(.73)), (250, h(.67))], .022)]
        if bout > 1.1:   # au creux du coude, puis en spirale jusqu'au poignet
            l += [([(-80, h(.92)), (-10, h(1.00)), (62, h(.94))], .030), ([(-70, h(1.12)), (0, h(1.06)), (70, h(1.13))], .030), ([(95, h(.94)), (180, h(1.02)), (262, h(.95))], .024),
                  ([(-150, h(1.32)), (-60, h(1.40)), (20, h(1.34))], .022), ([(40, h(1.48)), (120, h(1.55)), (200, h(1.49))], .022), ([(-120, h(1.66)), (-30, h(1.72)), (60, h(1.67))], .020)]
        l = [(p, k * plis * ample) for p, k in l if min(y for _, y in p) > h(bout) + .03]
        return plisser(f, axe, l, .045) if plis else f

    def anneau(s, f, t, demi, epais, k=.02): return f.grossi(epais).taille(champ(lambda P: (np.abs(s.place(P) - t) - demi) * .8), k)   # revers, bracelet


def peindre_peau(bras, teint='peau', poil=None, tatouage=None, extra=None):
    """Peau des bras et du buste : chaude aux coudes, claire sur les volumes, ombrée dans les creux ; poils et tatouage (place t, taille) en option.
    extra(p, H, X) ajoute les blessures (H = bras droit pendant)."""
    def f(p):
        H = p.H; X = p.uni(teint) * (1 + .15 * (bruit(H, 6, 3, g=1) - .5) + .06 * (bruit(H, 34, 2, g=5) - .5))[:, None]; t = bras.place(H); clair = np.clip(p.teinte(teint) * 1.28 + .05, 0, 1); rouge = p.teinte(teint) * (.86, .56, .48)
        X = vers(X, rouge, .20 * pas(bruit(H, 3.2, 2, g=4), .48, .75) + .25 * trait(t - 1, .08) * (H[:, 2] > .05)); X = vers(X, clair, .26 * pas(p.rond, .12, .55) * p.L); X = vers(X, p.teinte(teint) * (.62, .42, .38), .45 * pas(1 - p.L, .2, .9))
        d = np.full(p.n, 9.)
        if tatouage:
            t0, r = tatouage; c = bras.en(t0); a = np.arctan2(H[:, 2] - c[2], H[:, 0] - c[0]); rayon = np.hypot(H[:, 2] - c[2], H[:, 0] - c[0]); d = embleme(p)((a + .45) * rayon / r, (H[:, 1] - c[1]) / r) * r; X = vers(X, p.c['encre'], .88 * pas(-d, -.004, .004) * (np.abs(a + .45) < 1.1) * (np.abs(H[:, 1] - c[1]) < r * 1.4))
        if poil: X = vers(X, p.uni(poil), .20 * pas(bruit(H * (1, .35, 1), 95, 2, g=31), .52, .74) * entre(t, 1.05, 1.9, .10) * (d > .01))
        return extra(p, H, X) if extra else X
    return f


def de_la_tete_au_corps(tete, corps, bas, haut):
    """Pour une peau d'un seul tenant : la peinture de la tête devient peu à peu celle du corps entre les hauteurs haut et bas."""
    def f(p):
        (X, a), (Y, b) = tete(p), corps(p); m = pas(p.P[:, 1], bas, haut); return Y + (X - Y) * m[:, None], {k: b.get(k, 1.) + (a.get(k, 1.) - b.get(k, 1.)) * m for k in ('ombre', 'creux', 'arete')}
    return f


# ---------------------------------------------------------------- drap
def pique(p, X, d, le_long, force=.55, clair=None): return couture(X, d, le_long, p.teinte(clair) if clair else np.clip(X * 1.55 + .06, 0, 1), .007, .042, force)


def drap(couleur, lignes_=None, sale=.10, use=.55, delave=.30, creux=1.25, grain=.06, extra=None):
    """Vêtement de toile, délavé : lignes_(p) rend ses coutures [(distance à la ligne, place le long de la ligne, piqûre de ce côté)] ; sale = poussière dans le bas."""
    def f(p):
        P = p.P; X = tissu(p, couleur, grain, use=use); X = vers(X, np.clip(p.teinte(couleur) * 1.22, 0, 1), delave * pas(bruit(P, 2.2, 3, g=12), .50, .72))
        for d, u, c in (lignes_(p) if lignes_ else ()): X = fonce(X, .40 * trait(d, .008)); X = pique(p, X, d + c * .022, u) if c else X
        X = vers(X, np.clip(p.teinte(couleur) * 1.5 + .06, 0, 1), .8 * delave * pas(p.rond, .16, .60) * pas(bruit(P, 7, 3, g=27), .44, .62)); X = poussiere(p, X, sale * 1.4 * pas(-P[:, 1], .2, .7) + sale * .6)
        return (extra(p, X) if extra else X), {'creux': creux}
    return f


# ---------------------------------------------------------------- pantalon
class Pantalon:
    """Bassin et jambe de droite, avec leurs grands plis. ample = grosseur des jambes ; bassin = coupes de fuseau (par défaut, sous une veste) ; bas, serre =
    hauteur et rayon du bas ; genou = pièce cousue au genou ; droit : il tombe sur la chaussure au lieu d'être rentré dedans."""

    def __init__(s, o, ample=1., bassin=None, bas=-2.34, serre=.198, genou=True, plis=1., droit=False, fourche=-1.06):
        h, g, k = (o.points[n][0] for n in ('hanche', 'genou', 'cheville')); s.g = g; s.x = lambda y: np.interp(y, (-2.74, -1.74, -.88, -.54), (k, g, h, h - .05))
        Y = [-.54, -.88, -1.30, -1.62, -1.76, -2.00, -2.22] + ([-2.45] if droit else []) + [bas]; Z = [.02, .01, -.01, -.03, -.03, .03, .038] + ([.030] if droit else []) + [.020 if droit else .032]
        R = np.array([.270, .280, .240, .210, .206, .212 if droit else .220, .208 if droit else .224] + ([.206] if droit else [])) * ample
        jambe = tube([(s.x(y), y, z) for y, z in zip(Y, Z)], [*R, serre]); s.bas = bas
        l = [([(118, -1.66), (180, -1.715), (242, -1.66)], .034), ([(110, -1.82), (180, -1.86), (250, -1.81)], .034), ([(130, -1.52), (185, -1.56), (236, -1.51)], .030), ([(-85, -.90), (-35, -1.05), (20, -1.13)], .036),
             ([(-78, -1.07), (-28, -1.22), (30, -1.29)], .032), ([(75, -.95), (120, -1.09), (178, -1.18)], .034), ([(-150, -.99), (-178, -1.11), (-215, -1.18)], .034), ([(-70, -1.36), (-20, -1.44), (32, -1.43)], .028)]
        l += [([(-175, -2.05), (-100, -2.13), (-15, -2.09)], .034), ([(-45, -2.02), (35, -2.12), (110, -2.07)], .036), ([(85, -2.09), (150, -2.14), (215, -2.07)], .034), ([(-120, -1.93), (-50, -1.99), (25, -1.95)], .028), ([(60, -1.95), (130, -2.00), (205, -1.95)], .028)]
        if droit: l += [([(-160, bas + .20), (-80, bas + .13), (0, bas + .19)], .030), ([(20, bas + .24), (100, bas + .16), (180, bas + .22)], .030), ([(-60, bas + .34), (20, bas + .28), (90, bas + .33)], .026)]
        s.jambe = plisser(jambe, lambda y: (float(s.x(y)), 0), [(p, r * plis) for p, r in l if min(y for _, y in p) > bas + .06], .048); s.genou = None
        if genou: x = np.array([(-.145, -1.53), (.150, -1.53), (.175, -1.74), (.145, -1.95), (-.135, -1.95), (-.170, -1.74)]) * (ample, 1) + (g, 0); s.genou = polygone(x, .05, 'xy', -1); s.jambe = s.jambe.grossi(lambda P: .008 * pas(-s.genou(P), -.006, .030))
        s.bassin = fuseau(bassin or [(-1.06, 0, .01, .28, .20, .24, 2.2), (-.94, 0, .01, .43, .285, .325, 2.3), (-.77, 0, 0, .478, .330, .362, 2.4), (-.62, 0, 0, .468, .322, .348, 2.4), (-.45, 0, 0, .435, .300, .315, 2.4), (-.29, 0, 0, .38, .270, .265, 2.4)], .05)
        s.forme = reunir(.07, s.bassin, s.jambe.taille(Forme(lambda P: .014 - P[:, 0]), .03).double())

    def grave(s, P): return .006 * pas(-s.genou(sym(P)), -.004, .008) if s.genou else 0 * P[:, 0]

    def peindre(s, couleur, genou='genou', sale=1., fil='fil', extra=None):
        """Gros drap : couture de côté, pièces cousues aux genoux, terre du genou aux chevilles."""
        def f(p):
            P, g = p.P, sym(p.P); X = tissu(p, couleur, .07, use=.5); X = vers(X, np.clip(p.teinte(couleur) * 1.20, 0, 1), .25 * pas(bruit(P, 2.2, 3, g=12), .50, .72))
            if s.genou: k = s.genou(g); X = vers(X, tissu(p, genou, .09, use=.8), pas(-k, -.004, .004)); X = couture(X, k + .026, np.arctan2(P[:, 1] + 1.74, g[:, 0] - s.g) * .2, p.teinte(fil), .007, .040, .55)
            c = np.where((g[:, 0] > s.x(P[:, 1]) + .04) & (P[:, 1] < -.7), P[:, 2] - .02, 9); X = fonce(X, .35 * trait(c, .008)); X = couture(X, c - .022, P[:, 1], p.teinte(fil), .007, .040, .40)
            ou = .95 * np.exp(-((P[:, 1] + 1.76) / .20) ** 2) * pas(-P[:, 2], -.02, .14) + .75 * pas(-P[:, 1], 1.85, 2.35) + .22; X = extra(p, X) if extra else X
            return poussiere(p, X, ou * sale, 'A58F69', .62)
        return f


# ---------------------------------------------------------------- cartouches
def tour(f, c, n, ecart, rayons=150):
    """Le tour que fait, sur la forme f, le plan passant par c (dans la forme) et de normale n : points et normales, à égale distance (à peu près « ecart »)."""
    n = unite(n); u = unite(np.cross(n, (0, 0, 1.))); v = np.cross(n, u); q = np.array([poser_sur(f, c, u * np.cos(a) + v * np.sin(a))[0] for a in np.linspace(0, 2 * pi, rayons, endpoint=False)]); q = np.concatenate([q, q[:1]])
    l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); k = int(round(l[-1] / ecart)); s = np.arange(k) * l[-1] / k; p = np.stack([np.interp(s, l, q[:, i]) for i in range(3)], 1); return p, unite(f.pente(p))


class Cartouches:
    """Des cartouches côte à côte : places (sur la bande), dehors, sens de la balle ; long, r = longueur et rayon ; sort = part du rayon qui dépasse."""
    PROFIL = (((-.47, 1.16), (-.45, 1.16)), ((-.42, 1.), (.08, 1.)), ((.08, 1.), (.15, .76)), ((.15, .76), (.27, .74)), ((.27, .74), (.40, .52)), ((.40, .52), (.48, .16)))   # (place, rayon) : culot, douille, collet, balle

    def __init__(s, places, dehors, sens, long=.26, r=.044, sort=.75):
        s.c = np.asarray(places) + np.asarray(dehors) * r * sort; s.a = np.broadcast_to(unite(np.asarray(sens, float)), s.c.shape); s.long, s.r = long, r; s.arbre = cKDTree(s.c)
        S = np.concatenate([np.concatenate([s.c + s.a * a * long, s.c + s.a * b * long, np.full((len(s.c), 1), ra * r), np.full((len(s.c), 1), rb * r)], 1) for (a, ra), (b, rb) in s.PROFIL]); lo, hi = s.c.min(0) - long, s.c.max(0) + long
        s.forme = Forme(lambda P: _tube(np.ascontiguousarray(P, float), S, lo, hi)).taille(champ(lambda P: -(s.place(P) + .47) * long), .006)

    def place(s, P): i = s.arbre.query(P)[1]; return ((P - s.c[i]) * s.a[i]).sum(1) / s.long   # -0,5 au culot, 0,5 à la pointe
    def boucles(s, f, demi=.034, ou=-.12): return s.forme.grossi(.013).taille(champ(lambda P: np.abs(s.place(P) - ou) * s.long - demi), .008)   # le cuir qui les tient

    def peindre(s, douille='laiton', balle='cuivre'):
        def f(p):
            x = s.place(p.P); X = np.where((x > .17)[:, None], metal(p, balle, 'DDA57C', use=.3), metal(p, douille, 'F2D48C', use=.35)); return fonce(X, .55 * trait(x + .425, .018) + .5 * trait(x - .165, .016)), {'ombre': .8}
        return f
