"""Le temple oublié de Mont-Boucan : une pyramide à quatre degrés que la mousse a mangée. On la grimpe par ses deux escaliers, ou d'un degré à
l'autre en sautant. Un passage la traverse, de la route à la mer ; du haut, un puits de lumière y tombe tout droit. Un grand masque de lémurien
garde chaque entrée du passage."""
from boucan_bois import *

DEGRES = [(20., 0., 5.), (16., 5., 10.), (12., 10., 15.), (8., 15., 20.)]     # demi-largeur, bas, haut
ALLEE, VOUTE, PUITS = 4., 7.4, 2.7            # demi-largeur et hauteur du passage, demi-largeur du puits
PIED = 30.                                    # où commencent les escaliers
GRIS, CLAIRE, SOMBRE = 'D6D3B8', 'DCD3B4', 'A8A489'


def bandeau_(m, x0, x1, z0, z1, y, h=.9, d=.28, teinte=CLAIRE, cotes='xXzZ'):
    """Dalle de rive, tout autour d'un degré : elle dépasse à peine, pour ne gêner personne."""
    for c in cotes:
        q = {'x': (x0 - d, x0 + 1.5, z0 - d, z1 + d), 'X': (x1 - 1.5, x1 + d, z0 - d, z1 + d), 'z': (x0 + 1.5, x1 - 1.5, z0 - d, z0 + 1.5), 'Z': (x0 + 1.5, x1 - 1.5, z1 - 1.5, z1 + d)}[c]; boite(m, q[0], q[1], y - h, y + .02, q[2], q[3], 'Taille', teinte, .16, pas=2.6)


def massif_(m, x0, x1, y0, y1, z0, z1, sans='yY'): boite(m, x0, x1, y0, y1, z0, z1, 'Granit', GRIS, .2, sans=sans, pas=2.6, col='Slate')


def pyramide(m):
    for i, (r, y0, y1) in enumerate(DEGRES):
        if i < 2:   # le passage coupe les deux premiers degrés
            for s in (-1, 1): massif_(m, -r, r, y0 - (1.5 if i == 0 else 0), min(y1, VOUTE) if i else y1, *sorted((s * ALLEE, s * r)))
        if i == 1:
            for a, b in ((-r, -PUITS), (PUITS, r)): massif_(m, a, b, VOUTE, y1, -r, r, sans='Y'); 
            for s in (-1, 1): massif_(m, -PUITS, PUITS, VOUTE, y1, *sorted((s * PUITS, s * r)), sans='Y')
        if i > 1:
            for a, b in ((-r, -PUITS), (PUITS, r)): massif_(m, a, b, y0, y1, -r, r)
            for s in (-1, 1): massif_(m, -PUITS, PUITS, y0, y1, *sorted((s * PUITS, s * r)))
        bas = DEGRES[i + 1][0] if i < 3 else PUITS; trous = [(-bas, bas, -bas, bas)] + ([(-r, r, -ALLEE, ALLEE)] if i == 0 else []); sol(m, -r, r, -r, r, y1, 'Dalles', 'E2DFC6', trous, pas=2.6)
        if i == 0: [bandeau_(m, -r, r, *sorted((s * ALLEE, s * r)), y1, cotes='xX' + ('Z' if s > 0 else 'z')) for s in (-1, 1)]
        else: bandeau_(m, -r, r, -r, r, y1)
    # l'entrée du passage : deux montants, un linteau et le masque au-dessus
    for s in (-1, 1):
        with m.repere((s * 16., 0, 0), ry=90 * s):
            for q in (-1, 1): boite(m, *sorted((q * (ALLEE - .05), q * (ALLEE + 1.7))), 0, VOUTE, -.5, .75, 'Taille', CLAIRE, .2, sans='yz', pas=2.6, col='Slate')
            boite(m, -ALLEE - 2.6, ALLEE + 2.6, VOUTE - .05, VOUTE + 1.7, -.4, 1.0, 'Taille', CLAIRE, .22, sans='z', pas=2.6, col='Slate'); masque(m, 0, VOUTE + 6.1, .3); m.bloc(-4.4, 4.4, VOUTE + 1.7, VOUTE + 9.9, -.4, 1.4, 'Slate')
    # dedans
    sol(m, -20, 20, -ALLEE, ALLEE, .07, 'Dalles', 'CFC8AC', pas=2.6)
    for s in (-1, 1):
        for x in (-10.6, 10.6): boite(m, x - .8, x + .8, 0, VOUTE, *sorted((s * ALLEE, s * (ALLEE - .45))), 'Taille', SOMBRE, .14, sans='yY')
        with sur_mur(m, 'x', s * ALLEE, -s) as f: [lanterne(m, f(x), 5.6, 0, .9) for x in (-14, 14)]
    # les escaliers et leurs rampes
    for s, v in ((1, 'z'), (-1, 'Z')):
        a, b = sorted((s * PIED, s * 8.)); escalier(m, -4.6, 4.6, a, b, 0, 20, v, 'Taille', 'E9E1C6', joues=('Granit', GRIS), nez=.1)
        for q in (-1, 1): p0, p1 = np.array([q * 5.5, .2, s * (PIED + .6)]), np.array([q * 5.5, 20.2, s * 8.6]); poutre(m, p0, p1, 1.8, 2.2, 'Taille', CLAIRE, .2, col='Slate', pas=3.); boite(m, q * 5.5 - 1.35, q * 5.5 + 1.35, -1, 2.6, *sorted((s * (PIED - 1.2), s * (PIED + 1.6))), 'Taille', CLAIRE, .25, pas=2.6, col='Slate'); boite(m, q * 5.5 - 1.6, q * 5.5 + 1.6, 2.6, 3.2, *sorted((s * (PIED - 1.5), s * (PIED + 1.9))), 'Taille', 'F7EFD6', .16, col='Slate')


def masque(m, x, y, z, r=4.):
    """Tête de lémurien taillée dans la pierre : de grands yeux ronds, cerclés, dorés."""
    with bien_rond(m, x, y, z):
        for s in (-1, 1): rond(m, s * r * .78, r * .86, -.2, r * .40, .75, 'Taille', SOMBRE, 14, .12, axe='z'); rond(m, s * r * .78, r * .86, .4, r * .22, .3, 'Taille', '8E8A72', 12, .06, axe='z')
        a = np.linspace(0, 2 * pi, 25)[:-1]; prisme(m, [(r * (1 + .06 * cos(2 * t)) * cos(t), r * .98 * sin(t)) for t in a], -.4, .8, 'Taille', GRIS, .22)
        for s in (-1, 1): rond(m, s * r * .42, r * .20, .7, r * .37, .45, 'Taille', '7F7C68', 18, .14, axe='z'); rond(m, s * r * .42, r * .20, 1.0, r * .26, .35, 'Metal', 'F0B63A', 16, .1, axe='z'); rond(m, s * r * .42, r * .20, 1.3, r * .11, .12, 'Lisse', '2B2622', 10, .02, axe='z')
        prisme(m, [(-r * .16, r * .30), (r * .16, r * .30), (r * .30, -r * .42), (r * .12, -r * .62), (-r * .12, -r * .62), (-r * .30, -r * .42)], .5, 1.6, 'Taille', CLAIRE, .2); prisme(m, [(-r * .17, -r * .32), (r * .17, -r * .32), (0, -r * .55)], 1.5, 1.9, 'Lisse', '3A332D', .06)
        boite(m, -r * .42, r * .42, -r * .82, -r * .74, .5, .95, 'Lisse', '4A4238', .03, sans='z')


def pilier(m, x, z, y, h, casse=0., graine=0):
    """Pilier carré à bandeaux ; casse : de combien sa tête est penchée, rompue."""
    g = np.random.default_rng(graine); boite(m, x - 1.55, x + 1.55, y, y + .9, z - 1.55, z + 1.55, 'Taille', CLAIRE, .18, sans='y'); boite(m, x - 1.1, x + 1.1, y + .9, y + h, z - 1.1, z + 1.1, 'Granit', GRIS, .16, sans='yY' if casse else 'y', pas=2.2)
    if casse:
        with m.repere((x, y + h, z), ry=90 * int(g.integers(0, 4))): prisme(m, [(-1.1, 0), (1.1, 0), (1.1, casse * .25), (.3, casse * .5), (-.2, casse * .45), (-1.1, casse)], -1.1, 1.1, 'Granit', CLAIRE, .1, dos=True)
    else: boite(m, x - 1.5, x + 1.5, y + h, y + h + 1., z - 1.5, z + 1.5, 'Taille', CLAIRE, .18)
    m.bloc(x - 1.2, x + 1.2, y, y + h + casse * .5, z - 1.2, z + 1.2, 'Slate')


def terrasse_haute(m):
    """En haut : ce qui reste d'un petit sanctuaire, et la margelle du puits."""
    y = 20.; [pilier(m, x, z, y, h, k, i) for i, (x, z, h, k) in enumerate(((-6.4, -6.4, 7., 0), (6.4, -6.4, 7., 0), (-6.4, 6.4, 4.4, 1.6), (6.4, 6.4, 2.2, 1.2)))]; boite(m, -8.2, 8.2, y + 8., y + 9.5, -7.6, -5.2, 'Taille', CLAIRE, .22, pas=2.6, col='Slate'); boite(m, -7.4, 7.4, y + 9.5, y + 10.4, -7.1, -5.7, 'Taille', GRIS, .2, sans='y', pas=2.6, col='Slate')
    for s in (-1, 1): boite(m, *sorted((s * PUITS, s * (PUITS + .8))), y, y + .7, -PUITS - .8, PUITS + .8, 'Taille', 'F7EFD6', .14, sans='y', col='Slate'); boite(m, -PUITS, PUITS, y, y + .7, *sorted((s * PUITS, s * (PUITS + .8))), 'Taille', 'F7EFD6', .14, sans='y', col='Slate')


def obelisque(m, x, z, h=17.):
    with m.repere((x, 0, z)):
        boite(m, -2.6, 2.6, -1.5, 1.1, -2.6, 2.6, 'Taille', CLAIRE, .22, col='Slate'); boite(m, -2., 2., 1.1, 1.9, -2., 2., 'Taille', GRIS, .16, sans='y', col='Slate'); y = np.linspace(1.9, h, 6); r = np.linspace(1.5, 1.0, 6) * 2 ** .5; tourner(m, list(zip(r, y)), 'Granit', GRIS, 4, 45, 405, lisse=1, uv_tour=1); tourner(m, [(1.0 * 2 ** .5, h), (0, h + 1.7)], 'Metal', 'F0B63A', 4, 45, 405, lisse=1); m.bloc(-1.4, 1.4, 1.9, h + .6, -1.4, 1.4, 'Slate')


def tambour(m, x, z, a, l=4.2, r=1.7):
    """Morceau de colonne couché dans l'herbe : on s'abrite derrière."""
    with m.repere((x, 0, z), ry=a, rx=90): tourner(m, [(r - .15, 0), (r, .15), (r, l - .15), (r - .15, l)], 'Granit', GRIS, 14, lisse=30); [secteur(m, 0, 0, 0, r - .15, 0, 360, y, 'Granit', GRIS, y == 0, 14) for y in (0, l)]
    with m.repere((x, 0, z), ry=a): m.bloc(-r * .9, r * .9, -r, r * .86, 0, l, 'Slate')


def lianes(m, graine=3):
    """Quelques lianes et touffes sur les rives des degrés."""
    g = np.random.default_rng(graine)
    for i, (r, y0, y1) in enumerate(DEGRES):
        for s in (-1, 1):
            for axe in 'xz':
                for u in g.uniform(6.8, r - 1.2, 1 if i > 1 else 2) * g.choice((-1, 1), 1 if i > 1 else 2):
                    with sur_mur(m, axe, s * (r + .14), s) as f:
                        for k in range(4): x = f(u) + g.uniform(-1.3, 1.3); L = g.uniform(1.4, min(4.4, y1 - y0)); feuille(m, (x, y1 + .1, .02), (g.uniform(-.25, .25), -L, .10), 1, eclaircir('6FA83E', g.uniform(.85, 1.15)), -.04, .5, 4)
                        touffe(m, f(u), y1, -.8, 1.5, '86BE46', 6, 1., int(g.integers(99)))


def moussue(m, mats=('Granit', 'Taille', 'Dalles')):
    """La mousse : épaisse au pied et sur les rives, par taches ailleurs ; et des coulures sombres sous chaque degré."""
    for mat in mats:
        r = []
        for P, N, U, C, T in m.mat.get(mat, []):
            n, p = bruit3(*P.T, 7, 301), bruit3(*P.T, 2.6, 303); plat = N[:, 1] > .5; h = P[:, 1] % 5.; b = np.where(plat, doux((n + .5 * p + .05) / .5) * .72, .8 * doux((3.4 + 2.2 * n - P[:, 1]) / 3.) + .5 * doux((h - 3.3 + 1.2 * p) / 1.4) * doux((n + .25) / .5))[:, None]
            C = C * (1 + .12 * n + .05 * p)[:, None] * (1 - .16 * ~plat * doux((1.6 - h + p) / 1.6))[:, None]; r.append((P, N, U, C * (1 - b) + coul('86A650') * (1 + .15 * p)[:, None] * b, T))
        if r: m.mat[mat] = r


def temple():
    m = Modele('Temple'); pyramide(m); terrasse_haute(m); obelisque(m, 26.6, -15.); obelisque(m, 26.6, 15., 9.); tambour(m, -25.4, 12.5, 24); tambour(m, 21.8, 26.4, 70, 3.4); g = np.random.default_rng(2); [pierre_tombee(m, x, y, z, t, g) for x, y, z, t in ((26., 0, 11.2, 1.2), (24.4, 0, 18.4, .9), (-23.2, 0, -14.6, 1.5), (-22.4, 0, -17.4, .9), (13.4, 10, 13.6, .9), (-18.2, 5, 9.2, 1.), (4.6, 20, 5., .8))]
    moussue(m); lianes(m); return m
