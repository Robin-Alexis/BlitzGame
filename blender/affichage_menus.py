# Les dessins des menus : les deux barres, les tuiles de travers, le papier des armes et ses fiches, le gros bouton et le logo.
# Ils rejoignent ceux d'affichage.py, qui les range sur les planches. Même papier, même encre, tailles en points d'un écran de
# 1080 de haut ; ceux notés « demi » sont dessinés deux fois trop petits, et agrandis dans le jeu.
import os
from PIL import Image
from affichage_outils import *

CARTES_POSTALES = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sortie', 'cartes_postales')
PAPIER = ('F6EBCB', 'DFCB9A')


def rentrer(coins, r):
    """Les coins d'un polygone, reculés vers son milieu : arrondis de « r », ils retombent à leur place."""
    c = np.array(coins, float)
    return c + np.sign(c.mean(0) - c) * r


# ---- la photo de la map -------------------------------------------------------------------------------------------------
@dessin(300, 150, 'Photo_FortFracas', 'Photo_PortBoulon')
def _(f, nom):
    """La map en photo (sortie/cartes_postales, deux fois plus large que haute), comme imprimée : peu de couleurs, et des points
    d'encre dans les ombres. En demi."""
    photo = Image.open(os.path.join(CARTES_POSTALES, nom[6:] + '.jpg')).convert('RGB').resize((f.x.shape[1], f.x.shape[0]), Image.LANCZOS)
    f.rvb = np.asarray(photo.quantize(72, dither=Image.Dither.NONE).convert('RGB')) / 255.
    ombre = np.clip(.42 - f.rvb @ [.3, .59, .11], 0, .42) / .42
    f.rvb = f.rvb * (1 - .22 * (ombre * trame(f, 150, 75, 420, 3.2))[..., None])
    f.a = np.ones(f.x.shape)


# ---- barres et champs ---------------------------------------------------------------------------------------------------
@dessin(72, 118, 'BarreHaut', 'BarreBas')
def _(f, nom):
    """La toile sombre du haut ou du bas de l'écran : elle s'étire d'un bord à l'autre et fait un peu d'ombre."""
    haut = nom == 'BarreHaut'
    d = (f.y if haut else f.h - f.y) - 98
    f.a = np.exp(-(np.maximum(d, 0) / 8) ** 2) * .42
    f.rvb[:] = teinte(ENCRE)
    f.encrer(d, ENCRE)
    f.encrer(d + 4.5, f.degrade('5E5A35', '37341D', 0 if haut else 22, 98 if haut else 118))
    liseret = np.abs(d + 11.5) - 1.3
    for x in (16, 56):  # deux ponts, comme sur un pochoir, tout au bout
        liseret = moins(liseret, f.boite(x, f.h / 2, 9, 200))
    f.encrer(liseret, CREME, .85)


for n in ('BarreHaut', 'BarreBas'):
    COUPES[n] = 30, 50, 42, 66


@dessin(120, 64)
def Compteur(f):
    """Le champ creux où s'écrit un nombre."""
    d = biais(f, 40, 5, 5, 6, 8, 7, 13, 5, 5, 13, False)
    f.encrer(d - 2.6, ENCRE)
    f.encrer(d, f.degrade('14120B', '3A3622'))
    f.encrer(np.abs(d + 1.2) - .8, '9A945A', .75)


COUPES['Compteur'] = 40, 28, 80, 36


# ---- tuiles et gros bouton ------------------------------------------------------------------------------------------------
TUILES = ('Kaki', 'Or', 'Rouge', 'Bleu')


@dessin(256, 180, *(f'Tuile_{n}' for n in TUILES))
def _(f, nom):
    """Une carte de travers : l'icône au milieu, le nom sur la bande sombre du bas."""
    clair, vif, _ = TEINTES[nom[6:]]
    d = f.poly(rentrer([(18, 13), (246, 7), (238, 165), (9, 172)], 6), 6)
    f.halo(d - 4, ENCRE, 7, .4)
    f.encrer(d - 4.2, ENCRE)
    f.encrer(d, f.degrade(clair, vif, 6, 128))
    f.encrer(d, BLANC, .30 * np.exp(-((f.x - 128) ** 2 + (f.y - 58) ** 2) / 58 ** 2))
    f.rvb = f.rvb * (1 - .17 * (trame(f, 246, 122, 120, 6.4) * (d < -1))[..., None])
    bande = 121 - .028 * f.x - f.y
    f.encrer(commun(d, bande), '241F14', .90)
    f.encrer(commun(d, np.abs(bande) - 1.6), ENCRE)
    bord = np.abs(d + 5.4) - 1.4
    for x, y in ((52, 13), (206, 167)):
        bord = moins(bord, f.boite(x, y, 17, 17))
    f.encrer(bord, CREME, .95)


@dessin(332, 112)
def GrosBouton(f):
    """« Jouer », en demi : une face verte, sa tranche, et trois chevrons qui filent vers la droite."""
    clair, vif, tranche = TEINTES['Vert']
    face = np.array([(14, 13), (321, 6), (326, 86), (8, 92)], float)
    d = f.poly(rentrer(face, 6), 6)
    socle = f.poly(rentrer(face + np.array([(0, 0), (0, 0), (0, 13), (0, 13)]), 6), 6)
    f.halo(socle - 3, ENCRE, 6, .42)
    f.encrer(socle - 3.4, ENCRE)
    f.encrer(socle, tranche)
    f.encrer(d, f.degrade('B5F06A', '37A23C', 4, 92))
    f.rvb = f.rvb * (1 - .13 * (trame(f, 320, 90, 170, 7) * (d < -1))[..., None])
    f.encrer(commun(d + 2, f.y - 40 + .02 * f.x), BLANC, .17)
    for i in range(3):
        x = 250 + 22 * i
        f.encrer(commun(d + 4, f.poly([(x, 24), (x + 11, 24), (x + 27, 47), (x + 11, 71), (x, 71), (x + 15, 47)], .6)), 'E9FFC4', (.22, .42, .70)[i])
    f.encrer(np.abs(d + 3.4) - 1.1, CREME, .95)


@dessin(200, 200)
def Points(f):
    """Un nuage de points d'imprimerie, en demi et en blanc, pour être teinté."""
    pas = 8.4
    X, Y = tourner(f.x - 100, f.y - 100, 33)
    gx, gy = (X / pas) % 1 - .5, (Y / pas) % 1 - .5
    grosseur = .70 * np.clip(1 - np.hypot(f.x - 100, f.y - 100) / 98, 0, 1) ** .62
    f.rvb[:] = 1
    f.a = np.clip((grosseur - np.hypot(gx, gy)) * pas * K, 0, 1)


# ---- papier, onglets, fiches ----------------------------------------------------------------------------------------------
@dessin(260, 260)
def Papier(f):
    """La grande feuille où sont épinglées les armes : du papier jauni, bruni sur les bords."""
    d = biais(f, 100, 4, 8, 12, 11, 8, 9, 7, 8, 12)
    f.halo(d - 3, ENCRE, 8, .45)
    f.encrer(d - 4, ENCRE)
    f.encrer(d, f.degrade(*PAPIER))
    f.encrer(d, '9C6F2E', np.exp(np.minimum(d, 0) / 13) * .42)
    f.encrer(np.abs(d + 10) - .9, '9C7B42', .5)


COUPES['Papier'] = 100, 100, 160, 160


@dessin(200, 118, 'Onglet', 'OngletVif')
def _(f, nom):
    """Un onglet posé sur le papier : ouvert en bas ; celui qu'on lit est de la même feuille."""
    vif = nom == 'OngletVif'
    y = 8 if vif else 20
    d = f.poly(rentrer([(20, y), (181, y - 2), (194, 150), (7, 150)], 6), 6)
    f.encrer(d - 4, ENCRE)
    f.encrer(d, f.degrade(BLANC, PAPIER[0], y, 60) if vif else f.degrade('9B9554', '625D31', y, 118))
    if vif:
        f.encrer(d, '9C6F2E', np.exp(np.minimum(d, 0) / 10) * .30 * np.clip((104 - f.y) / 60, 0, 1))
    else:
        f.encrer(np.abs(d + 5.6) - 1.2, CREME, .8)
        f.encrer(d, ENCRE, .34 * np.clip((f.y - 84) / 34, 0, 1))


for n in ('Onglet', 'OngletVif'):
    COUPES[n] = 80, 50, 120, 60


@dessin(180, 200, 'Fiche', 'FicheVive', 'FicheSombre')
def _(f, nom):
    """La fiche d'une arme : du bristol blanc ; bordée d'or si c'est celle qu'on porte ; à l'ombre si on ne peut pas la prendre."""
    d = biais(f, 70, 6, 8, 6, 6, 9, 6, 8, 8, 6)
    f.halo(d - 3, ENCRE, 5, .35)
    f.encrer(d - 3.8, ENCRE)
    if nom == 'FicheVive':
        f.encrer(d, f.degrade('FFE58A', 'EE9F22'))
        f.encrer(d + 8, ENCRE)
        d = d + 10.2
    f.encrer(d, f.degrade('6A6548', '423F2B') if nom == 'FicheSombre' else f.degrade('FFFEF8', 'EDE2C6'))
    f.encrer(np.abs(d + 6) - .8, 'C9B27A' if nom != 'FicheSombre' else '8F8A5E', .8)


for n in ('Fiche', 'FicheVive', 'FicheSombre'):
    COUPES[n] = 70, 80, 110, 120


@dessin(200, 98)
def Plaque(f):
    """La plaque claire où s'écrit la classe choisie : quatre rivets, une tranche."""
    d = biais(f, 60, 6, 6, 7, 12, 11, 10, 6, 6, 10, False)
    socle = biais(f, 60, 6, 6, 7, 5, 4, 10, 6, 6, 10, False)
    f.halo(socle - 3, ENCRE, 5, .35)
    f.encrer(socle - 3.4, ENCRE)
    f.encrer(socle, '9F8E5E')
    f.encrer(d, f.degrade('FFFDF3', 'E3D5AE', 6, 88))
    f.encrer(np.abs(d + 5) - .8, 'B7A268', .8)
    for x, y in ((24, 21), (176, 21), (22, 73), (178, 73)):
        f.encrer(f.rond(x, y, 4.4), '7D7045')
        f.encrer(f.rond(x - .8, y - .9, 2.6), 'E9DDB6')


COUPES['Plaque'] = 60, 44, 140, 52


@dessin(92, 98)
def Carre(f):
    """Un petit bouton clair, pour une flèche."""
    face = np.array([(9, 8), (84, 6), (82, 80), (7, 82)], float)
    d = f.poly(rentrer(face, 6), 6)
    socle = f.poly(rentrer(face + np.array([(0, 0), (0, 0), (0, 9), (0, 9)]), 6), 6)
    f.halo(socle - 3, ENCRE, 5, .35)
    f.encrer(socle - 3.4, ENCRE)
    f.encrer(socle, '9F8E5E')
    f.encrer(d, f.degrade('FFFDF3', 'E3D5AE', 6, 82))
    f.encrer(np.abs(d + 5) - .8, 'B7A268', .8)


@dessin(44, 48)
def Punaise(f):
    """Elle tient une feuille au mur."""
    f.halo(f.rond(24, 28, 12), ENCRE, 5, .5)
    f.encrer(f.rond(21, 20, 16.5), ENCRE)
    f.encrer(f.rond(21, 20, 14), f.degrade('FF8B72', 'B3172A', 6, 34))
    f.encrer(f.rond(21, 18, 8.6), '7A1019', .55)
    f.encrer(f.rond(21, 16.5, 8.2), f.degrade('FFA48C', 'E23B36', 8, 25))
    f.encrer(f.rond(17.6, 13.4, 2.6), BLANC, .85)


# ---- logo -----------------------------------------------------------------------------------------------------------------
# Les lettres sont celles de Luckiest Guy (Astigmatic, licence Apache 2.0), les mêmes que les titres du jeu : contour puis trou,
# 2048 unités pour un cadratin, la ligne de base à zéro, y vers le haut.
LETTRES = {
    'P': (1220, ['M1216 962 Q1216 865 1187 790 Q1158 715 1107.5 659 Q1057 603 989 564 Q921 525 843.5 500.5 Q766 476 683 464.5 Q600 453 520 452 L520 -14 '
                 'L54 -14 Q54 215 55 442 Q56 669 58 900 Q60 1022 59 1144 Q58 1266 64 1390 Q192 1428 320 1447 Q448 1466 584 1466 Q661 1466 738 1453.5 '
                 'Q815 1441 885.5 1414 Q956 1387 1016.5 1346.5 Q1077 1306 1121 1250 Q1165 1194 1190.5 1122.5 Q1216 1051 1216 962 Z',
                 'M772 928 Q772 993 732.5 1029.5 Q693 1066 630 1066 Q609 1066 586.5 1062.5 Q564 1059 544 1054 L532 762 Q546 760 559 760 Q572 760 586 760 '
                 'Q622 760 655.5 772 Q689 784 715 806.5 Q741 829 756.5 859.5 Q772 890 772 928 Z']),
    'A': (1282, ['M1312 86 L816 22 L756 248 L528 248 L478 22 L-32 72 L366 1404 L922 1432 Z', 'M720 554 L644 902 L570 554 Z']),
    'G': (1283, ['M1258 204 Q1211 145 1142 101 Q1073 57 994 28 Q915 -1 832 -15.5 Q749 -30 674 -30 Q529 -30 407 22 Q285 74 196.5 165.5 Q108 257 58 381 '
                 'Q8 505 8 648 Q8 757 33 861.5 Q58 966 104.5 1058.5 Q151 1151 218 1228.5 Q285 1306 370 1362 Q455 1418 556 1449 Q657 1480 772 1480 '
                 'Q815 1480 864 1476.5 Q913 1473 961.5 1464.5 Q1010 1456 1056 1441 Q1102 1426 1140 1404 L1112 1022 Q1056 1043 996.5 1050.5 '
                 'Q937 1058 880 1058 Q800 1058 730.5 1033.5 Q661 1009 609.5 963 Q558 917 528 851 Q498 785 498 702 Q498 650 512 601.5 Q526 553 554.5 515.5 '
                 'Q583 478 625.5 455 Q668 432 724 432 Q762 432 802.5 442 Q843 452 872 476 L876 554 L636 558 L648 858 Q797 863 946 866.5 Q1095 870 1246 876 Z']),
    'L': (926, ['M930 570 L888 126 L46 60 Q52 409 59.5 754 Q67 1099 78 1448 L598 1448 Q575 1229 554 1010.5 Q533 792 524 570 Q571 568 617 568 Q663 568 710 568 '
                'Q766 568 820 569 Q874 570 930 570 Z']),
    'E': (981, ['M998 1442 Q992 1348 987 1256 Q982 1164 974 1070 L550 1048 L540 922 L838 922 L816 612 L516 602 L506 456 L930 456 Q924 346 917.5 237.5 '
                'Q911 129 906 20 L44 0 L76 1442 Z']),
}
MOT = [('P', -8, 5), ('A', -5, 0), ('G', 2, -3), ('A', -3, -5), ('I', 4, -5), ('L', -3, -3), ('L', 3, 0), ('E', 7, 4)]  # lettre, tour, descente


def fenetre(f, x, y, tour, echelle, demi):
    """Un petit carré de la feuille autour de (x, y), vu comme par « repere » : dessiner dedans va bien plus vite."""
    h, l = f.x.shape
    a, b = max(0, int((y - demi) * K)), min(h, int((y + demi) * K))
    c, d = max(0, int((x - demi) * K)), min(l, int((x + demi) * K))
    vue = f.repere(x, y, tour, echelle)
    vue.x, vue.y = vue.x[a:b, c:d], vue.y[a:b, c:d]
    return vue, (slice(a, b), slice(c, d))


def lettre(g, nom):
    """Distance à une lettre, posée au milieu de « g » ; ses contours sont donnés en unités de la police."""
    large, contours = LETTRES[nom]
    formes = []
    for texte in contours:
        P = aplatir(texte, 6)
        formes.append(g.poly(np.c_[P[:, 0] - large / 2, 720 - P[:, 1]]))
    return moins(*formes)


def cartouche(g):
    """Le « I » : une balle debout, en unités de la police ; son étui, puis sa pointe."""
    etui = union(g.boite(0, 330, 410, 800, 40), g.boite(0, 690, 470, 96, 40))
    gorge = union(g.boite(-236, 610, 60, 52, 20), g.boite(236, 610, 60, 52, 20))
    pointe = g.chemin('M-170 -40 L-170 -260 C-170 -520 -90 -660 0 -760 C90 -660 170 -520 170 -260 L170 -40 Z', 10)
    return moins(etui, gorge), pointe


@dessin(508, 156)
def Logo(f):
    """« PAGAILLE », en demi : des lettres jetées de travers, le I est une cartouche, et derrière, un coup de peinture aux couleurs des
    deux équipes."""
    e = 78 / 1450
    larges = [(LETTRES[n][0] if n != 'I' else 500) * e for n, *_ in MOT]
    x = (508 - sum(larges)) / 2
    tout = np.full(f.x.shape, 99.)
    balle = {}
    for (nom, tour, bas), large in zip(MOT, larges):
        g, ici = fenetre(f, x + large / 2, 72 + bas, tour, e, 74)
        if nom == 'I':
            etui, pointe = cartouche(g)
            balle = {'ici': ici, 'etui': etui * e, 'pointe': pointe * e, 'x': g.x, 'y': g.y}
            d = union(etui, pointe) * e
        else:
            d = lettre(g, nom) * e
        tout[ici] = np.minimum(tout[ici], d)
        x += large
    # le coup de peinture
    for cote, (clair, vif, _) in ((-1, EQUIPES['Bleus']), (1, EQUIPES['Rouges'])):
        P = [(254, 58), (404, 50), (468, 40), (459, 52), (494, 55), (470, 66), (503, 76), (466, 84), (486, 97), (440, 99), (400, 111), (254, 113)]
        d = f.poly([(254 + cote * (x - 254), y + (4 if cote < 0 else 0)) for x, y in P], 1)
        f.encrer(d - 3, ENCRE)
        f.encrer(d, f.degrade(clair, vif, 40, 106))
        f.rvb = np.where((d < 0)[..., None], f.rvb * (1 - .16 * trame(f, 254 + cote * 240, 80, 190, 6)[..., None]), f.rvb)
    # l'épaisseur : le même mot, descendu
    epais = tout.copy()
    for k in range(1, 9):
        epais[k:] = np.minimum(epais[k:], tout[:-k])
    f.halo(epais - 8, ENCRE, 5, .4)
    f.encrer(epais - 8, ENCRE)
    f.encrer(epais - 5.4, CREME)
    f.encrer(epais - 3.2, ENCRE)
    f.encrer(epais, '9C3B12')
    f.encrer(tout, f.degrade('FFF6B8', 'FF9A1F', 28, 118))
    f.encrer(commun(tout + 1.6, f.y - 70 - 3 * np.sin(f.x / 26)), BLANC, .30)
    f.encrer(np.abs(tout + 1.3) - .7, 'FFFBE0', .8)
    # la cartouche : laiton et cuivre, ronds
    ici, bx, by = balle['ici'], balle['x'], balle['y']
    rond = np.clip(1 - (bx / 240) ** 2, 0, 1)[..., None]
    lueur = np.exp(-((bx + 90) / 60) ** 2)[..., None]
    for forme, sombre, clair in ((balle['pointe'], '7E2F12', 'F08A4E'), (balle['etui'], 'A8630F', 'FFD85A')):
        d = np.full(f.x.shape, 99.)
        d[ici] = forme
        c = np.zeros(f.rvb.shape)
        c[ici] = teinte(sombre) + (teinte(clair) - teinte(sombre)) * rond ** .7 + (1 - teinte(clair)) * lueur * .75
        f.encrer(d, c)
        f.encrer(np.abs(d) - .8, ENCRE)
    # trois impacts
    for x, y, r in ((143, 62, 3.6), (357, 52, 3.0), (441, 63, 2.7)):
        eclat = union(*[f.trait([(x, y), (x + r * 2.6 * np.cos(a), y + r * 2.6 * np.sin(a))], .9) for a in np.radians((20, 95, 160, 230, 305))])
        f.encrer(commun(eclat, tout + 1), '7A3208')
        f.encrer(f.rond(x, y, r + 1.2), 'FFF6D0')
        f.encrer(f.rond(x, y, r), '2A1206')
