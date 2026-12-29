"""Les essais du jeu qui ne regardent que les volumes de la map, refaits sans Studio : bouts de rampes, champ des mitrailleuses, vols des tremplins.
Mêmes calculs et mêmes nombres que jeu/tests/Cases (Carte_Test, Postes_Test, Tremplins_Test), jeu/partage/Postes et jeu/simulation/Tremplins.
carte_controle.py s'en sert ; chaque fonction rend la liste de ce qui ne va pas."""
from math import radians, sin, cos, sqrt
import numpy as np

GRAVITE, ARC, ALLURE = 150., 9., 50.        # simulation/Tremplins : gravité, cloche au moins, allure à plat au plus
AVANCE, VITESSE_MAX = 1.1, 60.              # la même : un peu plus vite que nécessaire, et jamais plus que cela
PLATEAU = 2.5                               # rayon du plateau d'un tremplin (carte_objets.tremplin)
ELAN, CAPS = 7., (0, 45, -45, 90, -90)      # Tremplins_Test : studs de marche avant le tremplin, et par où l'on y vient
MARCHE_MAX = 1.6                            # studs : au-delà, un marcheur bute sur le bord du plateau, au lieu d'y monter
CARRURE, STATURE, LIBRE = 1., 5., 3.        # le corps : demi-largeur, hauteur ; la place à garder tout autour pendant qu'il monte
PIVOT, OEIL, CORPS = 3.15, np.array([0, 1.35, 4.2]), 3.3   # partage/Postes
DEGAGE = 15.                                # Postes_Test : studs, devant l'œil et l'axe de l'arme


def elan(de, vers):
    """Vitesse de départ vers le haut, durée et vitesse à plat d'un saut de tremplin : la même cloche que Tremplins.elan."""
    plat, haut = float(np.hypot(*(vers - de)[[0, 2]])), max(de[1], vers[1]) + ARC
    while True:
        v = sqrt(2 * GRAVITE * (haut - de[1])); T = v / GRAVITE + sqrt(2 * (haut - vers[1]) / GRAVITE)
        if plat / T < ALLURE: return v, T, plat / T
        haut += 1.


class Lieu:
    """Les volumes d'une map, et ce qu'on leur demande."""
    def __init__(s, volumes): s.V = volumes; s.C, s.B = np.array([v.c for v in volumes]), np.array([v.b for v in volumes])

    def pres(s, P, r): return [s.V[k] for k in np.flatnonzero((np.abs(s.C - P) <= s.B + r).all(1))]

    def rayon(s, o, d, l, cordes=False):
        """Le premier volume que touche un rayon, et à quelle distance. Comme pour Roblox, celui d'où il part ne compte pas ; les cordes (« Fabric ») laissent passer les balles, sauf si on les demande."""
        o, d = np.asarray(o, float), np.asarray(d, float); pire = (l, None); m = o + d * l / 2
        for v in s.pres(m, np.abs(d) * l / 2 + .01):
            if v.mat == 'Fabric' and not cordes: continue
            n, k = v.N @ d, v.D - v.N @ (o - v.c)      # dans le volume tant que n t <= k, pour chaque face
            if (k >= 0).all() or ((np.abs(n) < 1e-9) & (k < 0)).any(): continue
            with np.errstate(divide='ignore', invalid='ignore'): t = k / n
            entre, sort = t[n < -1e-9].max(initial=0.), t[n > 1e-9].min(initial=l)
            if entre <= sort and entre < pire[0]: pire = (entre, v)
        return pire

    def sol(s, x, z, haut, bas):
        """Hauteur du plus haut dessus entre « haut » et « bas » ; None s'il n'y en a pas."""
        X, Z = np.array([x]), np.array([z]); h = [float(v.tranche(X, Z)[1][0]) for v in s.V if abs(v.c[0] - x) <= v.b[0] and abs(v.c[2] - z) <= v.b[2] and v.c[1] - v.b[1] < haut]; return max((q for q in h if bas <= q <= haut), default=None)

    def corps(s, P, r, bas=.4):
        """Le premier volume qui entre dans un corps debout en P (ses pieds), élargi à r de demi-largeur."""
        X, Z = P[:1], P[2:]
        for v in s.pres(P + [0, STATURE / 2, 0], np.array([r, STATURE / 2 + .3, r])):
            y0, y1 = v.tranche(X, Z, r)
            if y1[0] > P[1] + bas and y0[0] < P[1] + STATURE and y1[0] > y0[0]: return v


def f(v): return '(' + ', '.join(f'{q:.1f}' for q in v) + ')'


def rampes(lieu):
    """Aux deux bouts d'une rampe, il faut un sol : à moins de 1,6 stud au-dessus ou au-dessous."""
    r = []
    for v in lieu.V:
        if v.forme != 'R' or v.c[2] < -12: continue
        for b, quoi in ((-1, 'en bas'), (1, 'en haut')):
            p = v.c + v.R @ np.array([0, b * v.e[1], b * (v.e[2] + .7)])
            if lieu.rayon(p + [0, 1.6, 0], (0, -1, 0), 3.2)[1] is None: r.append(f'rampe {v.nom} {f(v.c)} : elle ne mène à rien {quoi}, vers {f(p)}')
    return r


def escaliers(lieu, R):
    """Les vrais escaliers : ni une rampe que l'on saute, ni le dessus d'un mur, ni une pente qui entre dans la mer. Rend (volume, son pied)."""
    for v in lieu.V:
        if v.forme != 'R' or 2 * min(v.e[0], v.e[1]) < 3 or v.c[2] < -12: continue
        p = v.c + v.R @ [0, -v.e[1], -v.e[2]]
        if p[1] > R['EAU'] or abs(p[0]) < R['RIVAGE'][0] and abs(p[2]) < R['RIVAGE'][1]: yield v, p


def mitrailleuses(lieu, L):
    """Pour tous les caps permis : le tireur a sa place et un sol plat, et rien ne bouche son œil ni le canon, pas même une corde."""
    r = []
    for i, (x, z, y, angle, large, haut, bas) in enumerate(L):
        pied, vus = np.array([x, y, z]), set()
        for tour in np.r_[np.arange(-large, large, 3.), large]:
            a = radians(angle + tour); Ry = np.array([[cos(a), 0, sin(a)], [0, 1, 0], [-sin(a), 0, cos(a)]]); ici = pied + Ry @ np.array([0, 0, CORPS]); s = lieu.sol(ici[0], ici[2], y + 2, y - 2)
            if s is None or abs(s - y) > .14: vus.add(f'le tireur n\'a pas de sol plat, au cap {angle + tour:.0f}')
            q = lieu.corps(ici, CARRURE)
            if q: vus.add(f'le tireur est dans {q.nom}, au cap {angle + tour:.0f}')
            for h in (-bas, 0, haut):
                b = radians(h); M = Ry @ np.array([[1, 0, 0], [0, cos(b), -sin(b)], [0, sin(b), cos(b)]])
                for nom, d in (('l\'œil', OEIL), ('le canon', 0 * OEIL)):
                    t, q = lieu.rayon(pied + [0, PIVOT, 0] + M @ d, -M[:, 2], DEGAGE, True)
                    if q: vus.add(f'{nom} est bouché à {t:.0f} studs par {q.nom}, à la hauteur {h}')
        r += [f'mitrailleuse {i + 1} {f(pied)} : {q}' for q in sorted(vus)]
    return r


def venir(lieu, de, sens):
    """D'où un marcheur vient sur un tremplin, comme dans Tremplins_Test : (cap, hauteur du sol au départ), ou None."""
    for cap in CAPS:
        a = radians(cap); d = np.array([cos(a) * sens[0] + sin(a) * sens[2], 0, -sin(a) * sens[0] + cos(a) * sens[2]]); t, q = lieu.rayon(de - d * ELAN + [0, 5, 0], (0, -1, 0), 10.)
        if q and lieu.rayon(de + [0, 5, 0], -d, ELAN)[1] is None: return d, de[1] + 5 - t


def tremplins(lieu, L):
    """Un marcheur doit pouvoir monter sur le plateau, puis voler jusqu'au bout avec de la place autour de lui. lieu : sans les tremplins."""
    r = []
    for x, z, y, a, b, c in L:
        de, vers = np.array([x, y, z], float), np.array([a, b, c], float); sens = (vers - de) * [1, 0, 1]; sens /= np.linalg.norm(sens); ici = f'tremplin {f((x, z))}'; v = venir(lieu, de, sens)
        if v is None: r.append(f'{ici} : on ne peut pas y venir en marchant'); continue
        d, h = v
        for k in np.arange(ELAN, PLATEAU - .1, -.25):      # le sol, pas à pas, jusqu'au bord du plateau
            p = de - d * k; s = lieu.sol(p[0], p[2], h + 3., h - 3.)
            if s is None or s - h > 1.05: r.append(f'{ici} : le marcheur bute à {k:.1f} studs du plateau'); break
            h = s
        else:
            if y + 1.2 - h > MARCHE_MAX: r.append(f'{ici} : posé sur une pente, le bord du plateau fait une marche de {y + 1.2 - h:.1f} studs')
        for recul in (PLATEAU, 0.):                        # il décolle dès le bord, ou au milieu
            P = de - d * recul + [0, 1.2, 0]; vy, T, _ = elan(P, vers); t, pas = 0., 1 / 60; depart = P[1]; touche = None
            while t < T - .1 and not touche:
                D = (vers - P) * [1, 0, 1]; l = np.linalg.norm(D); P = P + D / max(l, 1e-6) * min(l / (T - t) * AVANCE, VITESSE_MAX) * pas + [0, vy * pas - GRAVITE * pas * pas / 2, 0]; vy -= GRAVITE * pas; t += pas; monte = vy > 0 and P[1] > depart + 3
                touche = lieu.corps(P, CARRURE + (LIBRE if monte else .3))
            if touche: r.append(f'{ici} : {"moins de 3 studs libres en montant" if monte else "le corps heurte"}, {touche.nom} vers {f(P)}'); break
    return r
