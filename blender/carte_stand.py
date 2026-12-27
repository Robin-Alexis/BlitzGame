"""Le stand de tir : un môle au large de la map. Un abri de bois et de tuiles pour le tireur, cinq couloirs de sable, un mur de conteneurs au fond.
Tout est donné autour du tireur (x vers la droite, z vers l'arrière) ; le jeu y ajoute les mannequins, les portes et les limites (serveur/StandDeTir)."""
from carte_objets import *
from carte_regles import *

L, D, F = TIR['largeur'] / 2, TIR['derriere'], TIR['fond']
QUAI, ABRI, H = 3.2, -9., 12.2          # largeur du bord de pierre, avant de l'abri, hauteur des poutres
MURETS, DISTANCES = (-30, -10, 10, 30), (10, 25, 50, 100)
POTEAUX = (-46, -27.6, -9.2, 9.2, 27.6, 46)
SARCELLE, CREME = '2C7C86', 'F6E3BC'


def mole(m):
    """Le môle : sable au milieu, bord de pierre, murs qui descendent dans l'eau."""
    x, z0, z1 = L - QUAI, F + QUAI, ABRI + .4; m.grille('Sable', (-x, 0, z0), X * 2 * x, Z * (z1 - z0), 16, 20, Y, teinte='F6E2B4'); m.grille('Bois', (-L, .03, ABRI), X * 2 * L, Z * (D - ABRI), 12, 3, Y, teinte='E2B981', fil='x'); boite(m, -L, L, -.5, .06, ABRI - .1, ABRI + .5, 'Bois', BOIS2, .08, fil='x')
    m.bloc(-L, L, -3, 0, F, D, 'Sand'); g = np.random.default_rng(3); t = lambda: eclaircir('F1E0BC', g.uniform(.92, 1.05))
    n = 27; p = (ABRI - F) / n
    for i in range(n): [boite(m, *sorted((s * x, s * L)), -.8, .14, F + i * p + .03, F + (i + 1) * p - .03, 'Taille', t(), .13, sans='yzZ' if 0 < i < n - 1 else 'y') for s in (-1, 1)]
    n = 16; p = 2 * x / n; [boite(m, -x + i * p + .03, -x + (i + 1) * p - .03, -.8, .14, F, F + QUAI, 'Taille', t(), .13, sans='yxX') for i in range(n)]
    for axe, w, sens, a, b in (('z', L, 1, F, D), ('z', -L, -1, F, D), ('x', F, -1, -L, L), ('x', D, 1, -L, L)):
        with sur_mur(m, axe, w, sens) as f: p, q = sorted((f(a), f(b))); m.grille('Granit', (p, -14, -.12), X * (q - p), Y * 13.4, round((q - p) / 9), 2, Z, teinte='DDD2C4')
    for s in (-1, 1):
        # poteaux et cordes le long de l'eau
        q = np.linspace(F + 1.4, ABRI - 3, 13)
        for i, z in enumerate(q): tourner(m, [(.42, .1), (.42, 3.3), (.5, 3.4), (.5, 3.65), (.3, 3.85), (0, 3.9)], 'Bois', 'B9824F', 8, lisse=35, c=(s * (L - .9), z), teintes=['B9824F', 'F6EBD2', 'D9483B', 'D9483B', 'D9483B']); m.cylindre(s * (L - .9), z, .45, 0, 3.8, 'Wood')
        for a, b in zip(q, q[1:]): [tuyau(m, chainette((s * (L - .9), y, a + .3), (s * (L - .9), y, b - .3), .75, 8), .11, 'Lisse', CORDE, 5, bouts=False) for y in (3.0, 1.7)]


def couloirs(m):
    """Murets entre les couloirs, lignes blanches et panneaux des distances."""
    for x in MURETS:
        parapet(m, 'z', F + 12, ABRI - 1.6, x - .55, x + .55, 0, 1.5, 'F3DDB4', pas=6.5, larg=.16)
        with m.repere((x, 0, ABRI - 1.9)): boite(m, -.95, .95, 0, 2.5, -.9, .9, 'Taille', PIERRE, .16, sans='y', col='Slate'); rond(m, 0, 2.5, 0, .55, .3, 'Taille', 'E2CC9C', 12, .08); boule(m, 0, 3.2, 0, .62, 'Taille', PIERRE, 12, 8)
    bords = [-L + QUAI, *(v + s for v in MURETS for s in (-.72, .72)), L - QUAI]
    for d in DISTANCES:
        for a, b in zip(bords[::2], bords[1::2]): m.grille('Lisse', (a, .03, -d - .25), X * (b - a), Z * .5, 2, 1, Y, teinte='FFF8E8')
        for s in (-1, 1):
            with m.repere((s * 30, 0, -max(d, 13))): boite(m, -.26, .26, 1.9, 5.4, -.26, .26, 'Bois', BOIS2, .06, sans='y', fil='y'); enseigne(m, f'd{d}', 0, 4.7, 5.2 if d < 60 else 6.4, .28, ep=.22); m.bloc(-.3, .3, 1.9, 6.6, -.3, .4, 'Wood')


def abri(m, retour='retour'):
    """L'abri du tireur : charpente, toit de tuiles, comptoir peint, mur du fond et sa porte."""
    bois = 'A9764A'; av, ar = ABRI + 1, D - 1.6
    for x in POTEAUX:
        for z in (av, ar):
            boite(m, x - .5, x + .5, .5, H, z - .5, z + .5, 'Bois', bois, .12, sans='yY', fil='y', col='Wood'); boite(m, x - .8, x + .8, 0, .7, z - .8, z + .8, 'Taille', PIERRE, .12, sans='y')
            for s in (-1, 1):
                if abs(x + s * 3) < 47: poutre(m, (x + s * .3, H - 3.2, z), (x + s * 3.0, H - .3, z), .55, .6, 'Bois', eclaircir(bois, .92), .08)
        boite(m, x - .45, x + .45, H - .1, H + .9, av - 1.4, ar + .6, 'Bois', eclaircir(bois, 1.05), .1, fil='z')
    for z in (av, 3.2, ar): boite(m, -L + .4, L - .4, H - .5, H + .5, z - .42, z + .42, 'Bois', eclaircir(bois, .96), .1, fil='x')
    toit_2pans(m, -L + .2, L - .2, av - .6, ar + .8, H + .9, 6.2, deb=1.2, rive=1.0); m.bloc(-L, L, H + 4, H + 5, av, ar, 'Wood')
    for s in (-1, 1):      # pignons de planches, ajourés d'un œil-de-bœuf
        with sur_mur(m, 'z', s * (L - .2), s) as f: a, b = sorted((f(av - .6), f(ar + .8))); c = (a + b) / 2; prisme(m, [(a, H + .5), (b, H + .5), (c, H + 6.9)], -.3, .1, 'Bois', 'C08A55', .0, dos=True, fil='y'); rond(m, c, H + 2.7, .1, 1.15, .2, 'Bois', 'F6EBD2', 16, .06, axe='z'); rond(m, c, H + 2.7, .2, .85, .14, 'Lisse', VERRE, 16, .04, axe='z')
    for x in (-36.8, -18.4, 0, 18.4, 36.8): lustre(m, x, H - .4, 3.2, 1.7, 'D9483B')
    with m.repere((0, 0, av - .7), ry=180): [store(m, x, H + .35, 18.2, 2.8, 'DB4437', 'FFF3DA', chute=1.0, retombe=.7, bandes=10) for x in (-36.8, -18.4, 0, 18.4, 36.8)]
    # côtés ouverts sur la mer : bord de bois et garde-corps ; derrière, le pied du mur
    for s in (-1, 1): boite(m, *sorted((s * (L - .5), s * (L + .06))), -.85, .08, ABRI - .1, D, 'Bois', BOIS2, .08, fil='z'); rambarde(m, [(s * (L - .8), 0, av + .5), (s * (L - .8), 0, ar - .5)], 3.3, SARCELLE, pas=4.4, r=.13, milieu=2)
    boite(m, -L, L, -.85, .1, D - .5, D + .32, 'Taille', 'E9D8B2', .1, fil='x')
    # comptoir
    a, z0, z1 = 32, -6.7, -5.2; boite(m, -a, a, 0, .5, z0 - .12, z1 + .12, 'Bois', BOIS2, .08, sans='y', fil='x'); n = 32; p = 2 * a / n
    for i in range(n): boite(m, -a + i * p + .03, -a + (i + 1) * p - .03, .4, 3.0, z0, z1, 'Bois', SARCELLE if i % 2 else CREME, .07, sans='yYxX' if 0 < i < n - 1 else 'yY', fil='y')
    boite(m, -a + .1, a - .1, .4, 3.0, z0 + .45, z1 - .45, 'Lisse', '3A2A20', 0, sans='yY'); boite(m, -a - .5, a + .5, 2.95, 3.32, z0 - .5, z1 + .5, 'Bois', 'E2B981', .11, fil='x'); m.bloc(-a, a, 0, 3.3, z0 - .3, z1 + .3, 'Wood')
    # mur du fond
    t = arche(0, 5.4, 7.4, arc=2.7, genre='porte'); mur(m, 'x', -L, L, D - 1, D, 0, H + .9, INTERIEUR, ('Crepi', 'F3CDA0'), [t], col=None); m.bloc(-L, L, 0, H + 1, D - 1, D, 'Slate')
    lambris(m, (('x', D - 1, -1, -L, L, [Trou(-3.9, 3.9, 0, 9)]),), 3.5, SARCELLE); bande(m, 'x', D, 1, -L, L, 0, 2.2, .3, 'Pierre', 'EFE2CC')
    with sur_mur(m, 'x', D - 1, -1) as f:
        encadrer(m, t, f, .95, .34, teinte=PIERRE); porte_bois(m, t, f, '285E96', prof=.35); enseigne(m, 'stand', 0, 8.35, 13.6, .12, lampes=0); image(m, retour, 4.6, 9.6, 5.3, 5.3 + 5 * 56 / 208, .05)
        for q in (-1, 1): lanterne(m, q * 5.6 if q < 0 else 11.4, 7.6, 0, 1.3)
        for nom, u, y, l, k in (('mouettes', -33.5, 4.7, 3.0, -3), ('recrute', -29.8, 4.5, 3.0, 2), ('perdu', 31.0, 4.6, 3.0, 3), ('fete', 34.6, 4.5, 3.1, -2), ('serre', 15.0, 4.6, 2.9, 2), ('poisson', -14.6, 4.6, 2.9, -2)): affiche(m, nom, u, y, l, k)
        for q in (-41.5, 41.5): image(m, 'fanion_bleu' if q < 0 else 'fanion_rouge', q - 1.7, q + 1.7, 5.2, 10.8, .06)


def tapis(m):
    """Le tapis à clous : il pique, pour essayer les armes qui soignent."""
    x, z = TIR['tapis']; r = TIR['rayon']
    with m.repere((x, .03, z)):
        tourner(m, [(r, 0), (r, .1), (r * .72, .12), (r * .42, .13), (0, .14)], 'Lisse', 'D9483B', 26, lisse=1, teintes=['8E2F33', 'D9483B', CREME, 'D9483B'])
        for i in range(26): a, d = i * 2.4, r * .9 * ((i + .5) / 26) ** .5; tourner(m, [(.12, .1), (.1, .16), (0, .62)], 'Metal', 'C3CDD9', 6, lisse=50, c=(d * cos(a), d * sin(a)))
        with m.repere((0, 0, -r - .55)): boite(m, -.2, .2, 0, 2.2, -.2, .2, 'Bois', BOIS2, .05, sans='y', fil='y'); enseigne(m, 'pique', 0, 2.1, 3.7, .2, ep=.2)


def stand(m, retour='retour'): mole(m); couloirs(m); abri(m, retour); tapis(m)   # retour : l'écriteau de la porte, propre à chaque map


CATALOGUE['StandDeTir'] = stand

# (objet, x, z, angle, hauteur du sol)
POSES_STAND = [('StandDeTir', 0, 0, 0, 0),
    *[(('ConteneurOrange', 'ConteneurBleu', 'ConteneurViolet', 'ConteneurOrange')[i], -30.3 + 20.2 * i, F + 7, 0, 0) for i in range(4)], *[(('ConteneurViolet', 'ConteneurOrange', 'ConteneurBleu')[i], -20.2 + 20.2 * i, F + 7.3, 0, 8.4) for i in range(3)],
    ('GrandeCaisse', -43.6, F + 7, 4, 0), ('Caisse', -43.8, F + 7.2, -9, 6), ('GrandeCaisse', 43.7, F + 7, -5, 0), ('CaisseMoyenne', 43.2, F + 7.4, 12, 6), ('Caisse', -34.4, F + 7.2, 6, 8.4), ('GrandeCaisse', 35.0, F + 7.2, -4, 8.4),
    ('Munitions', -36.2, -5.6, 8, 0), ('Tonneau', 35.4, -5.8, 0, 0), ('Tonneau', 38.0, -5.2, 40, 0), ('CaisseMoyenne', 43.6, 11.6, -10, 0), ('Caisse', 39.4, 12.0, 6, 0), ('Etagere', -22.6, D - 2.2, 180, 0), ('Etagere', 22.6, D - 2.2, 180, 0), ('Banc', -31.6, D - 2.4, 180, 0), ('Munitions', 32.6, D - 2.6, 180, 0), ('Tonneau', -6.6, D - 2.5, 25, 0), ('PotBoule', 6.4, D - 2.6, 0, 0), ('Tonneau', -40.4, 12.6, 0, 0), ('Tonneau', -43.0, 12.2, 70, 0), ('Touret', -43.4, 3.4, 90, 0),
    ('Sacs', -39, -20.4, 0, 0), ('Sacs', 39, -33.0, 4, 0), ('BidonOrange', 41.6, -56, 0, 0), ('BidonVert', 38.8, -56.6, 0, 0), ('Sacs', -39.4, -66, -5, 0), ('CaisseMoyenne', 42, -88, 10, 0), ('Tonneau', -42, -98, 0, 0), ('CaissePoisson', -41.4, -38, 12, 0),
    *[('Lampadaire', s * (L - 1.6), z, 90, 0) for s in (-1, 1) for z in (-32, -76, -118)], *[('Bitte', s * (L - 1.5), z, 40 * s, 0) for s in (-1, 1) for z in (-54, -98)], ('Cordage', 45.8, -44, 30, 0), ('Cordage', -45.6, -88, 200, 0)]


def poses_stand(): return [(n, x, y, z + TIR['z'], a) for n, x, z, a, y in POSES_STAND]


def large_stand():
    """Autour du môle : rochers, voiliers et bouées."""
    return [(n, x, EAU + y, z + TIR['z'], a, e) for n, x, y, z, a, e in (('Rocher1', -78, -1.5, -40, 20, 1.6), ('Rocher2', -92, -1, -58, 100, 1.2), ('Rocher3', 86, -2, -112, 40, 1.5), ('Rocher1', 104, -1.5, -92, 200, 1.0), ('Voilier', -170, 0, -260, 70, 1.4), ('Voilier', 210, 0, -190, 200, 1.4), ('BoueeMer', 64, 0, -30, 0, 1.0), ('BoueeMer', -66, 0, -120, 0, 1.0))]
