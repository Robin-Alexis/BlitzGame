# Les dessins des menus : les deux barres, les cartes blanches, les onglets carrés, les rangées vertes des prix, le gros bouton
# et le logo. Ils rejoignent ceux d'affichage.py, qui les range sur les planches. Même trait noir, tailles en points d'un écran de
# 1080 de haut ; ceux notés « demi » sont dessinés deux fois trop petits, et agrandis dans le jeu.
import os
from PIL import Image, ImageOps
from affichage_outils import *

CARTES_POSTALES = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sortie', 'cartes_postales')


def rentrer(coins, r):
    """Les coins d'un polygone, reculés vers son milieu : arrondis de « r », ils retombent à leur place."""
    c = np.array(coins, float)
    return c + np.sign(c.mean(0) - c) * r


# ---- la photo de la map -------------------------------------------------------------------------------------------------
def imprimer(f, nom, milieu=(.5, .5), couleurs=72):
    """Une photo de sortie/cartes_postales sur toute la feuille, quitte à perdre ses bords (« milieu » : ce qu'on en garde), comme
    imprimée : peu de couleurs, et des points d'encre dans les ombres."""
    photo = Image.open(os.path.join(CARTES_POSTALES, nom + '.jpg')).convert('RGB')
    photo = ImageOps.fit(photo, (f.x.shape[1], f.x.shape[0]), Image.LANCZOS, centering=milieu)
    if couleurs:
        photo = photo.quantize(couleurs, dither=Image.Dither.NONE).convert('RGB')
    f.rvb = np.asarray(photo) / 255.
    f.a = np.ones(f.x.shape)
    if couleurs:
        ombre = np.clip(.42 - f.rvb @ [.3, .59, .11], 0, .42) / .42
        f.rvb = f.rvb * (1 - .22 * (ombre * trame(f, f.l / 2, f.h / 2, 420, 3.2))[..., None])


@dessin(300, 150, 'Photo_FortFracas', 'Photo_PortBoulon', 'Photo_MontBoucan')
def _(f, nom):
    """La map en photo, en demi."""
    imprimer(f, nom[6:])


# ---- barres et champs ---------------------------------------------------------------------------------------------------
@dessin(72, 104)
def BarreHaut(f):
    f.encrer(f.y - 104, ENCRE)
    f.encrer(f.y - 97, f.degrade('A89440', '756818', 0, 97))


@dessin(72, 160)
def BarreBas(f):
    f.encrer(-f.y, ENCRE)
    f.encrer(7 - f.y, f.degrade('544A06', '3D3800', 7, 160))


COUPES['BarreHaut'], COUPES['BarreBas'] = (30, 40, 42, 60), (30, 70, 42, 100)


@dessin(120, 74, 'Compteur', 'CompteurBleu')
def _(f, nom):
    """Le champ sombre où s'écrit un nombre ; bleu pour le niveau."""
    d = biais(f, 40, 1, 7, 5, 5, 7, 6, 6, 6, 6, False)
    aplat(f, d, *(('4A9BFF', '2C7FEE') if nom == 'CompteurBleu' else ('35471F', '26351A')))


COUPES['Compteur'] = COUPES['CompteurBleu'] = 40, 30, 80, 44


# ---- gros bouton ----------------------------------------------------------------------------------------------------------
@dessin(332, 100)
def GrosBouton(f):
    """« Jouer », en demi."""
    aplat(f, f.poly([(8, 9), (326, 5), (322, 95), (5, 92)], .6), '66BC0A', '438A00', 'B2E66C', 2.6)


@dessin(200, 200)
def Points(f):
    """Un nuage de points d'imprimerie, en demi et en blanc, pour être teinté."""
    pas = 8.4
    X, Y = tourner(f.x - 100, f.y - 100, 33)
    gx, gy = (X / pas) % 1 - .5, (Y / pas) % 1 - .5
    grosseur = .70 * np.clip(1 - np.hypot(f.x - 100, f.y - 100) / 98, 0, 1) ** .62
    f.rvb[:] = 1
    f.a = np.clip((grosseur - np.hypot(gx, gy)) * pas * K, 0, 1)


# ---- étal : le fond beige, ses onglets, ses cartes ------------------------------------------------------------------------
@dessin(120, 120)
def Papier(f):
    """Le fond beige où sont posées les cartes."""
    aplat(f, biais(f, 40, 1, 6, 6, 6, 6, 6, 6, 6, 6), 'E9D9BB', 'E3D1AF')


COUPES['Papier'] = 40, 40, 80, 80


@dessin(120, 116, 'Onglet', 'OngletVif')
def _(f, nom):
    """Un onglet carré ; celui qu'on lit est clair, un peu de travers, et fait de l'ombre."""
    if nom == 'Onglet':
        aplat(f, f.poly([(8, 8), (112, 8), (112, 108), (8, 108)], .6), '6B6019', '5C5112', None, 3)
        return
    d = f.poly([(4, 6), (115, 3), (117, 106), (7, 110)], .6)
    f.halo(f.poly([(10, 14), (112, 14), (112, 114), (10, 112)], .6), ENCRE, 4, .6)
    aplat(f, d, 'DEDBC4', 'D6D3B8', None, 3)


@dessin(180, 200, 'Fiche', 'FicheVive', 'FicheSombre')
def _(f, nom):
    """Une carte ; jaune si c'est celle qu'on regarde ou qu'on porte ; grise si on ne peut pas la prendre."""
    haut, bas = {'Fiche': ('FBF8F4', 'F3EFE8'), 'FicheVive': ('FBE08A', 'F6D674'), 'FicheSombre': ('A3A0A4', '8F8C90')}[nom]
    d = biais(f, 70, 1, 5, 6, 6, 5, 6, 5, 5, 6)
    aplat(f, d, haut, bas, BLANC if nom != 'FicheSombre' else None, 3.4)


for n in ('Fiche', 'FicheVive', 'FicheSombre'):
    COUPES[n] = 70, 80, 110, 120


@dessin(120, 66, 'Bandeau_Papier', 'Bandeau_Bleu', 'Bandeau_Gris')
def _(f, nom):
    """La bande en travers d'une carte : « Équipée », « Équiper », ou pourquoi on ne peut pas."""
    haut, bas = {'Papier': ('DDDAC4', 'D0CDB3'), 'Bleu': ('4397FF', '2A7AE6'), 'Gris': ('C9C7CB', 'B4B2B6')}[nom[8:]]
    aplat(f, biais(f, 40, 1, 7, 5, 5, 7, 5, 5, 5, 5, False), haut, bas, None, 3.4)


for n in ('Bandeau_Papier', 'Bandeau_Bleu', 'Bandeau_Gris'):
    COUPES[n] = 40, 26, 80, 40


@dessin(112, 68)
def Pastille(f):
    """L'étiquette verte au coin d'une carte."""
    aplat(f, f.poly([(4, 6), (108, 3), (105, 63), (14, 58)], .6), 'B4D6B4', 'A4C8A4', None, 3)


@dessin(200, 92)
def Plaque(f):
    """La plaque claire où s'écrit la classe choisie ; les flèches mordent sur ses bouts."""
    aplat(f, biais(f, 60, 1, 5, 6, 6, 5, 6, 6, 6, 6, False), 'DFDCC5', 'D3D0B5', None)


COUPES['Plaque'] = 60, 40, 140, 52


@dessin(92, 86)
def Carre(f):
    """Un petit bouton clair, pour une flèche."""
    aplat(f, f.poly([(6, 9), (86, 5), (84, 78), (8, 81)], .6), 'CFCDB2', 'BFBCA0', 'E8E6D2')


@dessin(64, 34)
def FlecheLongue(f):
    """Encore des cartes, ou une autre classe, de ce côté ; en blanc, pour être teintée."""
    d = f.poly([(4, 11), (38, 9), (38, 3), (61, 17), (38, 31), (38, 25), (4, 25)], .6)
    f.encrer(d, BLANC)


@dessin(160, 96)
def Halo(f):
    """La lumière derrière l'objet qu'on regarde, en demi et en blanc, pour être teintée."""
    loin = np.clip(1 - np.hypot((f.x - 80) / 78, (f.y - 48) / 46), 0, 1)
    f.rvb[:] = 1
    f.a = loin * loin * (3 - 2 * loin)


@dessin(74, 82)
def Bourse(f):
    """Le sac à côté de chaque prix."""
    panse = f.chemin('M28 28 C10 40 5 56 10 68 C14 78 60 78 64 68 C69 56 64 40 46 28 Z', 1)
    col = f.chemin('M27 25 C22 18 20 12 18 7 C25 11 29 5 37 7 C45 5 49 11 56 7 C54 12 52 18 47 25 Z', 1)
    lien = f.boite(37, 26, 24, 6, 2)
    f.encrer(union(panse, col, lien) - 3, ENCRE)
    f.encrer(panse, f.degrade('A9D8C2', '78B299', 28, 76))
    f.encrer(commun(panse, f.x - 24), BLANC, .22)
    f.encrer(col, '93C8B0')
    f.encrer(lien, 'E8A93A')
    branches = [(37 + (15 if i % 2 == 0 else 6.6) * np.sin(i * np.pi / 5), 53 - (15 if i % 2 == 0 else 6.6) * np.cos(i * np.pi / 5)) for i in range(10)]
    f.encrer(f.poly(branches, .8), '2F6A55')


# ---- logo -----------------------------------------------------------------------------------------------------------------
# Les lettres sont celles de Luckiest Guy (Astigmatic, licence Apache 2.0) : contour puis trou,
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
