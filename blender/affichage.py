# Les images de l'affichage en jeu : cases de travers à moitié transparentes, médaillons des équipes, chrono, cœur, et icônes ;
# celles des menus sont dans affichage_menus.py. Tout est dessiné forme par forme, avec encre.py.
#
#   python affichage.py <dossier>            planches et aperçus dans <dossier>
#   python affichage.py <dossier> ranger     et en plus, les données du jeu
#
# Tailles en points : ceux d'un écran de 1080 de haut.
import os, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
from affichage_outils import *
import affichage_menus, affichage_lobby  # leurs dessins s'inscrivent avec ceux d'ici


@dessin(286, 138)
def PanneauArme(f):
    case(f, [(10, 9), (280, 4), (276, 128), (4, 133)], *KAKI, .56)


@dessin(126, 92)
def Case(f):
    case(f, [(8, 7), (121, 4), (117, 85), (4, 88)], *KAKI, .56)


@dessin(126, 92)
def CaseVive(f):
    case(f, [(8, 7), (121, 4), (117, 85), (4, 88)], 'FFC845', 'EE9E1C', .82)


@dessin(40, 40)
def Touche(f):
    """Une touche de clavier, pour rappeler laquelle presser."""
    aplat(f, f.boite(20, 20, 31, 31, 4), '3A361E', '2A2712', None, 2.4)


COUPES['Touche'] = 15, 15, 25, 25


# ---- panneaux et boutons de toutes tailles ---------------------------------------------------------------------------------
@dessin(168, 148)
def Toile(f):
    """Le panneau brun des menus et des tableaux."""
    aplat(f, biais(f, 46, 1, 6, 8, 8, 6, 7, 6, 6, 8), '5C5012', '463C08')


COUPES['Toile'] = 46, 46, 122, 102


@dessin(132, 84, *(f'Bouton_{n}' for n in TEINTES))
def _(f, nom):
    aplat(f, biais(f, 34, 1, 7, 5, 5, 7, 8, 6, 6, 8, False), *TEINTES[nom[7:]])


for n in TEINTES:
    COUPES[f'Bouton_{n}'] = 34, 34, 98, 50


@dessin(132, 132, 'Rond', 'RondVif')
def _(f, nom):
    haut, bas, force = ('FFC845', 'EE9E1C', .82) if nom == 'RondVif' else (*KAKI, .52)
    d = aplat(f, f.rond(66, 66, 60), haut, bas, None, 3.4, force)
    f.encrer(np.abs(d + 6.5) - 1.2, CREME, .5)


@dessin(132, 132)
def RondBleu(f):
    """Le compte à rebours avant de revenir en jeu."""
    d = f.rond(66, 66, 58)
    aplat(f, d, '4397FF', '1F62C8', None, 4)
    f.encrer(np.abs(d + 7) - 2, BLANC, .9)


@dessin(148, 132)
def Cliche(f):
    """Le bord d'une photo : un filet blanc cerné de noir ; la fenêtre du milieu est vide."""
    d = biais(f, 40, 1, 5, 7, 7, 5, 7, 6, 6, 7)
    f.encrer(d - TRAIT, ENCRE)
    f.encrer(d, CREME)
    f.encrer(d + 5, ENCRE)
    f.percer(d + 7.5)


COUPES['Cliche'] = 40, 40, 108, 84


# ---- bandes de vie et de points ----------------------------------------------------------------------------------------
@dessin(236, 60)
def Bande(f):
    """Le biseau gris où s'écrivent la vie et les points."""
    case(f, [(8, 9), (230, 5), (212, 53), (8, 55)], '8C8A83', '5F5D57', .56, 3)


@dessin(236, 60)
def BandeAlerte(f):
    """Le même, quand la vie est basse."""
    d = f.poly([(8, 9), (230, 5), (212, 53), (8, 55)], .6)
    f.halo(d, 'FF2A12', 6, .7)
    f.a *= np.clip(.5 + d * K, 0, 1)
    case(f, [(8, 9), (230, 5), (212, 53), (8, 55)], 'C8402A', '8E1E12', .62, 3)


# ---- score ----------------------------------------------------------------------------------------------------------
@dessin(256, 66, 'Ruban_Bleus', 'Ruban_Rouges')
def _(f, nom):
    """Du médaillon, à gauche, au chrono, à droite."""
    clair, vif, _ = EQUIPES[nom[6:]]
    d = f.poly([(4, 10), (252, 7), (252, 57), (4, 54)], .6)
    aplat(f, d, vif, vif, None, 3, .62)
    f.encrer(commun(d, f.y - 17), clair, .22)


@dessin(136, 136)
def Chrono(f):
    """Le cadran gris du temps qui reste ; deux barres rappellent qu'on peut s'arrêter."""
    d = f.rond(68, 68, 60)
    f.encrer(d - 4, ENCRE)
    f.encrer(d, f.degrade('6B6963', '3A3833', 8, 128))
    f.encrer(np.abs(d + 5) - 1.4, 'B9B6AB', .8)
    for x in (61, 75):
        f.encrer(f.boite(x, 97, 7, 19, 1), 'E9E6D8', .85)


@dessin(74, 58, 'Fanion_Bleus', 'Fanion_Rouges')
def _(f, nom):
    """Le petit drapeau où s'écrit le nombre de zones tenues."""
    clair, vif, _ = EQUIPES[nom[7:]]
    mat = f.boite(9, 29, 5, 52, 1)
    drap = f.chemin('M12 6 C28 1 42 13 68 6 L64 24 L69 42 C46 49 30 36 12 42 Z')
    f.encrer(union(mat, drap) - 3, ENCRE)
    f.encrer(mat, 'E9E6D8')
    f.encrer(drap, f.degrade(clair, vif, 0, 44))


# ---- emblèmes des équipes --------------------------------------------------------------------------------------------------
# Un médaillon plein, un anneau blanc, et le signe de l'équipe en blanc : l'ancre des Bleus, la roue dentée des Rouges.
def medaillon(f, equipe):
    clair, vif, sombre = EQUIPES[equipe]
    d = f.rond(76, 64, 56)
    f.encrer(d - 4, ENCRE)
    f.encrer(d, f.degrade(clair, vif, 0, 92))
    f.encrer(commun(np.abs(d + 5.5) - 1.8, d), BLANC, .95)
    return d + 9


@dessin(152, 128)
def Embleme_Bleus(f):
    dedans = medaillon(f, 'Bleus')
    f.encrer(commun(f.poly([(76, 64), (150, 20), (150, 128), (76, 128)]), dedans), EQUIPES['Bleus'][2], .28)
    signe = ancre(f.repere(76, 64, 0, 1.12)) * 1.12
    f.encrer(signe - 2.6, EQUIPES['Bleus'][2])
    f.encrer(signe, BLANC)


@dessin(152, 128)
def Embleme_Rouges(f):
    dedans = medaillon(f, 'Rouges')
    f.encrer(commun(f.poly([(76, 64), (150, 20), (150, 128), (76, 128)]), dedans), EQUIPES['Rouges'][2], .28)
    roue = engrenage(f, 76, 64, 27, 8, .60, .27, .42)
    foudre = eclair(f.repere(77, 64, 0, .80)) * .80
    f.encrer(union(roue, foudre) - 2.6, EQUIPES['Rouges'][2])
    f.encrer(roue, BLANC)
    f.encrer(foudre - 2.6, EQUIPES['Rouges'][2])
    f.encrer(foudre, BLANC)


# ---- mini-carte ---------------------------------------------------------------------------------------------------------
@dessin(192, 192)
def CadreCarte(f):
    """Le bord de la mini-carte ; la fenêtre du milieu est vide. Il déborde assez pour cacher les coins d'un carré de 176."""
    dehors = f.poly([(3, 6), (189, 2), (186, 188), (6, 185)], 1)
    dedans = f.poly([(11, 13), (181, 10), (178, 179), (13, 177)], 1)
    f.encrer(dehors, ENCRE)
    f.percer(dedans)


@dessin(44, 48, 'Curseur_Bleus', 'Curseur_Rouges')
def _(f, nom):
    """Le joueur, au milieu de sa carte ; il regarde vers le haut."""
    clair, vif, _ = EQUIPES[nom[8:]]
    d = f.poly([(22, 7), (34, 37), (22, 30.5), (10, 37)], 1.5)
    f.encrer(d - 5.5, ENCRE)
    f.encrer(d - 3, 'FFFDF4')
    f.encrer(d, vif)
    f.encrer(commun(d, f.x - 22), clair)


@dessin(150, 118)
def Cone(f):
    """Ce que voit le joueur : la lumière s'éteint en s'éloignant de la pointe, en bas."""
    angle = np.degrees(np.arctan2(np.abs(f.x - 75), 116 - f.y))
    f.a = np.clip((35 - angle) / 1.5, 0, 1) * .62 * np.clip(1 - np.hypot(f.x - 75, f.y - 116) / 116, 0, 1) ** .9
    f.rvb[:] = 1


@dessin(64, 64, 'Zone_Neutre', 'Zone_Bleus', 'Zone_Rouges')
def _(f, nom):
    """L'écusson d'une zone à tenir ; sa lettre est écrite dans le jeu."""
    clair, vif, _ = EQUIPES.get(nom[5:], ('BDB9A8', '8A8678', ''))
    d = f.poly([(9, 8), (55, 6), (53, 55), (11, 57)], 1)
    aplat(f, d, clair, vif, CREME, 3.2)


# ---- cœur et étoile -------------------------------------------------------------------------------------------------------
def coeur(f):
    return f.chemin('M45 79 C20 60 8 47 9 31 C10 16 20 9 30 10 C38 11 43 16 46 23 C50 15 57 10 66 12 C77 15 82 25 80 37 C77 52 64 65 45 79 Z')


@dessin(92, 92)
def CoeurBord(f):
    d = coeur(f)
    f.encrer(d - 6.6, ENCRE)
    f.encrer(d - 3.8, BLANC)
    f.encrer(d, '4A463A')


@dessin(92, 92)
def Coeur(f):
    """Le plein du cœur, en gris, pour être teinté et se vider par le haut."""
    d = coeur(f)
    f.encrer(d, f.degrade('FFFFFF', 'C4C4C4', 8, 80))
    f.encrer(f.repere(29, 29, -35).boite(0, 0, 20, 9, 4.5), BLANC, .8)


def etoile(f, x, y, r, creux=.52, rond=2.):
    P = []
    for i in range(10):
        X, Y = tourner(0, -(r if i % 2 == 0 else r * creux), i * 36)
        P.append((x + X, y + Y))
    return f.poly(P, rond)


@dessin(92, 92)
def Etoile(f):
    """L'insigne des points : une étoile sur un galon orange."""
    d = f.poly([(14, 12), (74, 8), (82, 44), (48, 84), (10, 48)], 1)
    f.encrer(d - 5.4, ENCRE)
    f.encrer(d - 2.4, BLANC)
    f.encrer(d, f.degrade('FFA53A', 'E0640E', 8, 80))
    f.encrer(etoile(f, 46, 40, 22, .46, 1), BLANC)


# ---- icônes au pochoir : blanches, teintées dans le jeu -----------------------------------------------------------------
JOUR = 2.6  # largeur des jours entre deux morceaux


def icone(faire):
    ATELIER[faire.__name__] = 64, 64, lambda f: f.encrer(faire(f.repere(32, 32)), BLANC)
    return faire


def balle(g, x=0., y=0., l=18., nez=22., douille=24., jour=JOUR):
    """Une cartouche debout ; (x, y) est le bas du nez."""
    m = l / 2
    pointe = g.chemin(f'M{x - m} {y} C{x - m} {y - nez * .55} {x - m * .5} {y - nez * .9} {x} {y - nez} '
                      f'C{x + m * .5} {y - nez * .9} {x + m} {y - nez * .55} {x + m} {y} Z')
    corps = g.boite(x, y + jour + douille / 2, l, douille, 1.2)
    culot = g.boite(x, y + 2 * jour + douille + 2, l + 3, 4.4, 1.2)
    return union(pointe, corps, culot)


@icone
def Tirer(g):
    b = g.repere(-3, 3, 45)
    rayons = [g.trait([(15, -6), (25, -3)], 4), g.trait([(17, -17), (26, -26)], 4), g.trait([(6, -15), (3, -25)], 4)]
    return union(balle(b, 0, -3, 17, 20, 21), *rayons)


@icone
def Viser(g):
    d = np.abs(g.rond(0, 0, 18.5)) - 2.7
    for i in range(4):
        X, Y = tourner(0, -20, i * 90)
        d = union(d, g.boite(X, Y, 5.4, 16, 1.6, i * 90))
    return union(d, g.rond(0, 0, 4))


@icone
def Recharger(g):
    tour = union(g.arc(0, 0, 22, -40, 235, 6.4), g.poly([(9, -25), (25, -21), (14, -8)], 1))
    return union(tour, balle(g.repere(0, 0, 25), 0, -1.5, 9.5, 11, 9.5, 1.8))


@icone
def Frapper(g):
    d = g.boite(0, 9, 47, 21, 8)
    for i in range(4):
        doigt = g.boite(-17.6 + 11.7 * i, -9, 10.4, 25, 5)
        d = union(moins(d, doigt - JOUR), doigt)
    pouce = g.boite(-6, 9, 32, 10.5, 5.2, -9)
    return union(moins(d, pouce - JOUR), pouce, g.boite(0, 25.5, 32, 7, 2))


@icone
def Courir(g):
    d = union(g.rond(11, -21, 6.6), g.trait([(5, -10), (-3, 6)], 11))
    d = union(d, g.trait([(5, -10), (16, -3), (23, -12)], 5.6), g.trait([(3, -11), (-9, -11), (-13, 0)], 5.6))
    d = union(d, g.trait([(-2, 6), (10, 9), (7, 23), (13, 24)], 7), g.trait([(-3, 7), (-8, 19), (-21, 21)], 7))
    return union(d, g.trait([(-27, -14), (-17, -14)], 3.6), g.trait([(-29, -4), (-21, -4)], 3.6), g.trait([(-27, 7), (-19, 7)], 3.6))


@icone
def Jetpack(g):
    d = g.boite(0, -6, 12, 22, 2)
    for s in (-1, 1):
        cuve = g.boite(s * 12, -8, 17, 36, 8.5)
        bague = g.boite(s * 12, -2, 20, JOUR)
        tuyere = g.poly([(s * 12 - 5, 13), (s * 12 + 5, 13), (s * 12 + 7.5, 18.5), (s * 12 - 7.5, 18.5)], .8)
        flamme = g.chemin(f'M{s * 12 - 5.5} 21.5 L{s * 12 + 5.5} 21.5 C{s * 12 + 5} 26 {s * 12 + 2} 28 {s * 12} 31 C{s * 12 - 2} 28 {s * 12 - 5} 26 {s * 12 - 5.5} 21.5 Z')
        d = union(moins(d, cuve - JOUR), moins(cuve, bague), tuyere, flamme)
    return d


def coeur_plein(g, y, t):
    """« t » : demi-largeur."""
    k = t / 24
    return g.chemin(f'M0 {y + 22 * k} C{-14 * k} {y + 11 * k} {-24 * k} {y + 2 * k} {-24 * k} {y - 9 * k} C{-24 * k} {y - 18 * k} {-17 * k} {y - 22 * k} {-11 * k} {y - 22 * k} '
                    f'C{-5 * k} {y - 22 * k} {-2 * k} {y - 18 * k} 0 {y - 13 * k} C{2 * k} {y - 18 * k} {5 * k} {y - 22 * k} {11 * k} {y - 22 * k} C{17 * k} {y - 22 * k} {24 * k} {y - 18 * k} {24 * k} {y - 9 * k} '
                    f'C{24 * k} {y + 2 * k} {14 * k} {y + 11 * k} 0 {y + 22 * k} Z')


@icone
def Kit(g):
    valise = moins(g.boite(0, 6, 52, 36, 6), g.boite(-19, 6, JOUR, 40), g.boite(19, 6, JOUR, 40), coeur_plein(g, 6.5, 11))
    poignee = commun(np.abs(g.boite(0, -14, 22, 16, 5)) - 2.6, g.y + 13.5)
    return union(valise, poignee)


@icone
def Botte(g):
    b = g.repere(-6, 1, -24)
    tige = b.chemin('M-14 -26 L6 -26 L7 -6 C9 0 16 1 23 4 C28 6 29 11 28 16 L-14 16 C-16 6 -13 -6 -14 -26 Z', .5)
    tige = moins(tige, b.boite(-4, -18, 40, JOUR), b.boite(9, -8, 12, 2.2, 1, 20), b.boite(11, -2, 12, 2.2, 1, 30))
    semelle = b.poly([(-14.5, 19), (28.5, 19), (28, 24), (3, 24), (1, 22.5), (-4, 22.5), (-5, 27), (-14, 27)], .5)
    choc = [g.trait([(23, 5), (28, 10)], 3.8), g.trait([(24, -7), (30, -7)], 3.8), g.trait([(19, -16), (24, -22)], 3.8)]
    return union(tige, semelle, *choc)


@icone
def Munitions(g):
    d = g.boite(0, 14, 54, 25, 4)
    d = moins(d, g.boite(0, 6.5, 60, JOUR), g.boite(0, 17, 17, 11, 2))
    d = union(d, g.boite(0, 17, 11, 5, 1))
    for i in (-1, 0, 1):
        d = union(d, g.chemin(f'M{15 * i - 5.5} -1.5 L{15 * i - 5.5} -14 C{15 * i - 5.5} -21 {15 * i - 2} -25 {15 * i} -27 C{15 * i + 2} -25 {15 * i + 5.5} -21 {15 * i + 5.5} -14 L{15 * i + 5.5} -1.5 Z'))
        d = moins(d, g.boite(15 * i, -11.5, 14, 2))
    return d


@icone
def Tonique(g):
    corps = fondre(g.boite(0, 9, 34, 38, 9), g.boite(0, -12, 13, 14, 2), 5)
    bouchon = g.boite(0, -23.5, 18, 8, 2.4)
    return union(moins(corps, etoile(g, 0, 10, 11, .5, .8), g.boite(0, -13, 40, 2)), bouchon)


@icone
def Cafe(g):
    tasse = g.chemin('M-22 -6 L16 -6 L13 20 C12 25 8 27 4 27 L-10 27 C-14 27 -18 25 -19 20 Z', .6)
    anse = moins(np.abs(g.boite(17, 7, 18, 17, 7)) - 2.7, tasse - JOUR)
    eclair = g.poly([(1, -2), (-11, 12), (-4, 12), (-8, 24), (6, 8), (-1, 8), (4, -2)])
    vapeur = [g.trait(f'M{x} -11 C{x - 6} -16 {x + 6} -21 {x} -27', 4) for x in (-13, -3, 7)]
    return union(moins(tasse, eclair), anse, *vapeur)


@icone
def Grenade(g):
    boule = g.rond(-3, 10, 18.5)
    boule = moins(boule, g.boite(-3, 10, 44, 2.2), np.abs(g.repere(-3, 10).rond(0, 0, 0) - 99) - 98.9 + 200, np.abs(np.hypot((g.x + 3) / .42, g.y - 10) - 18.5) * .42 - 1.1)
    col = g.boite(-3, -12, 16, 7, 1.8)
    levier = g.trait([(-3, -18.5), (12, -18), (22, -4)], 5.6)
    goupille = np.abs(g.rond(-17, -18, 6.6)) - 1.9
    return union(boule, col, levier, moins(goupille, g.boite(-3, -12, 20, 12)))


@icone
def Colis(g):
    return colis(g)


@icone
def Drapeau(g):
    mat = union(g.boite(-20, 2, 5.4, 55, 2.7), g.rond(-20, -26, 4.4))
    etoffe = g.chemin('M-14.5 -23 C-5 -29 4 -17 25 -23 L21 -9 L25 7 C6 12 -4 0 -14.5 6 Z', .6)
    return union(mat, etoffe)


@icone
def Crane(g):
    d = fondre(g.boite(0, -6, 47, 38, 18), g.boite(0, 17, 27, 17, 4), 4)
    yeux = [g.boite(s * 10.5, -3, 13, 13.5, 6, s * 10) for s in (-1, 1)]
    dents = [g.boite(x, 22, 2.2, 11, 1) for x in (-6.5, 0, 6.5)]
    return moins(d, *yeux, g.poly([(0, 6), (-3.6, 12), (3.6, 12)], .6), *dents)


@icone
def EtoileP(g):
    return etoile(g, 0, 2, 25, .5, 2.2)


@icone
def Bouclier(g):
    d = g.chemin('M0 -27 C8 -21 16 -19 24 -19 C25 4 18 19 0 28 C-18 19 -25 4 -24 -19 C-16 -19 -8 -21 0 -27 Z', .5)
    return moins(d, commun(np.abs(d + 6) - 1.2, np.abs(g.x) * -1 + 4))


@icone
def Cadenas(g):
    d = moins(g.boite(0, 11, 40, 32, 6), g.rond(0, 7, 4.6), g.poly([(-2, 8), (2, 8), (3.4, 19), (-3.4, 19)]))
    return union(d, commun(np.abs(g.boite(0, -7, 25, 34, 12)) - 3.2, g.y + 7.5))


@icone
def Fleche(g):
    return g.poly([(-13, -23), (17, 0), (-13, 23), (-5, 0)], 2)


@icone
def Retour(g):
    return union(g.poly([(-25, 0), (-4, -20), (-4, 20)], 1.5), g.boite(10, 0, 32, 15, 3))


@icone
def Reglages(g):
    return engrenage(g, 0, 0, 20, 8, .42, .30, .44)


@icone
def Podium(g):
    d = union(g.boite(-18.5, 17, 16, 20, 2), g.boite(0, 9.5, 16, 35, 2), g.boite(18.5, 20, 16, 14, 2))
    return union(d, etoile(g, 0, -19.5, 9, .5, .8))


@icone
def Cible(g):
    d = union(np.abs(g.rond(-2, 3, 21.5)) - 3, np.abs(g.rond(-2, 3, 11.6)) - 2.8, g.rond(-2, 3, 4))
    fleche = g.trait([(1, 0), (19, -18)], 4.4)
    plumes = g.poly([(17, -26), (17, -16), (27, -16), (31, -22), (23, -22), (23, -30)], .5)
    return union(moins(d, fleche - 2), fleche, plumes)


@icone
def Souris(g):
    d = moins(g.boite(0, 0, 34, 52, 17), g.boite(0, -14, JOUR, 26), g.boite(0, -1, 40, JOUR))
    molette = g.boite(0, -14, 7, 13, 3.5)
    return union(moins(d, molette - 2.4), molette)


@icone
def Son(g):
    d = g.poly([(-25, -8), (-16, -8), (-3, -20), (-3, 20), (-16, 8), (-25, 8)], 2)
    return union(d, g.arc(-3, 0, 14, -42, 42, 5.4), g.arc(-3, 0, 25, -42, 42, 5.4))


@icone
def Couronne(g):
    d = g.poly([(-25, -14), (-12, 1), (0, -20), (12, 1), (25, -14), (19, 14), (-19, 14)], 1.6)
    return union(d, g.boite(0, 22, 42, 7, 2), g.rond(-25, -17, 4), g.rond(0, -23, 4), g.rond(25, -17, 4))


def buste(g, x, y, t):
    return union(g.rond(x, y - 11 * t, 9.5 * t), commun(g.boite(x, y + 16 * t, 35 * t, 32 * t, 14 * t), g.y - y - 16 * t))


@icone
def Groupe(g):
    devant = buste(g, 0, 6, 1.05)
    derriere = union(buste(g, -17, -2, .82), buste(g, 17, -2, .82))
    return union(moins(derriere, devant - JOUR), devant)


@icone
def Perso(g):
    return buste(g, 0, 4, 1.35)


@icone
def Croix(g):
    return union(g.boite(0, 0, 54, 12, 3, 45), g.boite(0, 0, 54, 12, 3, -45))


@icone
def Coche(g):
    return g.trait([(-20, 2), (-6, 16), (21, -14)], 11)


@icone
def Eclair(g):
    return g.poly([(6, -28), (-19, 5), (-3, 5), (-8, 28), (19, -7), (3, -7), (12, -28)], .8)


@icone
def Oeil(g):
    g = g.repere(0, 6)
    blanc = g.chemin('M-29 1 C-20 -14 -10 -19 0 -19 C10 -19 20 -14 29 1 C20 14 10 18 0 18 C-10 18 -20 14 -29 1 Z')
    iris = moins(g.rond(0, -1, 11.5), g.rond(4.5, -5.5, 3.8))
    cils = [g.trait([(x, y), (x * 1.22, y - 7)], 4.4) for x, y in ((-18, -18), (0, -25), (18, -18))]
    return union(moins(blanc, blanc + 5.4), iris, *cils)


@icone
def Bond(g):
    fleche = union(g.poly([(0, -28), (19, -7), (-19, -7)], 1), g.boite(0, -1, 14, 16, 1))
    bas = g.repere(0, 6)
    eclats = [bas.trait([tourner(0, 11, a), tourner(0, 11 + l, a)], 5.4) for a, l in ((0, 9), (40, 12), (-40, 12), (80, 13), (-80, 13))]
    return union(fleche, *eclats)


@icone
def Tourelle(g):
    canon = union(g.boite(-14, -15, 32, 6, 1.5), g.boite(-28, -15, 5, 10, 1.5))
    corps = g.chemin('M-2 -25 L14 -25 C19 -25 23 -21 23 -15 C23 -9 19 -5 14 -5 L-2 -5 Z', 1)
    corps = moins(corps, g.boite(9, -15, 8, 8, 2))
    pivot = g.boite(5, 1.5, 12, 7, 1.5)
    pieds = [g.trait([(5, 7), (x, 26)], 5.6) for x in (-15, 5, 25)]
    return union(moins(canon, corps - JOUR), corps, moins(pivot, corps - JOUR), *pieds, *[g.boite(x, 27, 10, 4, 1.5) for x in (-15, 5, 25)])


# ---- classes ----------------------------------------------------------------------------------------------------------
@icone
def Soldat(g):
    d = np.full(g.x.shape, 99.)
    for i in range(3):
        y = -13 + 14 * i
        d = union(d, g.poly([(-23, y + 5), (0, y - 10), (23, y + 5), (23, y + 13), (0, y - 1.5), (-23, y + 13)], .5))
    return d


@icone
def Mitrailleur(g):
    d = np.full(g.x.shape, 99.)
    for i in (-1, 0, 1):
        d = union(d, balle(g, 17.5 * i, -7 - 3 * i, 12.5, 18, 22, 2.2))
    bande_ = g.boite(0, 9, 58, 7.5, 2, -9.7)
    return union(moins(d, bande_ - 2), bande_)


@icone
def Medecin(g):
    pouls = g.trait([(-30, 0), (-10, 0), (-5, -10), (3, 11), (8, 0), (30, 0)], 4.2)
    return moins(coeur_plein(g, 1, 26), pouls)


@icone
def Sniper(g):
    d = np.abs(g.rond(0, 0, 22.5)) - 3
    for i in range(4):
        X, Y = tourner(0, -17, i * 90)
        d = union(d, g.boite(X, Y, 3.4, 23, 1, i * 90))
    return union(d, g.rond(0, 0, 3.2))


@icone
def Furtif(g):
    d = g.chemin('M-24 -26 C-20 -22 -15 -18 -10 -16 C-4 -18 4 -18 10 -16 C15 -18 20 -22 24 -26 C27 -14 27 0 22 10 C16 21 7 27 0 27 C-7 27 -16 21 -22 10 C-27 0 -27 -14 -24 -26 Z', .5)
    yeux = [g.chemin(f'M{s * 5} 2 C{s * 9} -6 {s * 16} -8 {s * 21} -8 C{s * 21} 1 {s * 15} 7 {s * 5} 2 Z') for s in (-1, 1)]
    return moins(d, *yeux, g.boite(0, 15, 60, JOUR, 0, 0))


@icone
def Demolisseur(g):
    boule = g.rond(-5, 8, 19.5)
    eclat = moins(g.arc(-5, 8, 13, 185, 250, 3.4), g.rond(99, 99, 1))
    col = g.boite(6.5, -10, 13, 8, 2, 40)
    meche = g.trait('M10 -14 C14 -21 20 -20 21 -13', 3.8)
    feu = etoile(g, 23, -20, 9.5, .42, .4)
    return union(moins(boule, eclat, col - 2), col, moins(meche, feu - 1.6), feu)


@icone
def Ingenieur(g):
    c = g.repere(0, 0, 45)
    d = c.boite(0, 5, 11.5, 40, 3)
    tete = moins(c.rond(0, -18, 14), c.boite(0, -27, 10.5, 24, 1.5))
    oeil = moins(c.rond(0, 24, 9.8), c.rond(0, 24, 4.4))
    return moins(union(d, tete, oeil), c.boite(0, 4, 3, 24, 1.5))


# ---- planches ---------------------------------------------------------------------------------------------------------
COTE, ECART = 1024, 4  # la plus grande image que Roblox sait fabriquer ; de l'air entre deux dessins


def planches(images):
    """Range les images en planches carrées, par étagères ; rend les planches et la place de chacune."""
    feuilles, places = [], {}
    for nom in sorted(images, key=lambda n: (-images[n].shape[0], -images[n].shape[1], n)):
        h, l = images[nom].shape[:2]
        assert l <= COTE and h <= COTE, nom
        for n, f in enumerate(feuilles + [None]):
            if f is None:
                f = {'pixels': np.zeros((COTE, COTE, 4), np.uint8), 'etageres': [], 'bas': 0}
                feuilles.append(f)
            e = next((e for e in f['etageres'] if e[1] >= h and e[2] + l <= COTE), None)
            if e is None and f['bas'] + h <= COTE:
                e = [f['bas'], h, 0]
                f['etageres'].append(e)
                f['bas'] += h + ECART
            if e:
                f['pixels'][e[0]:e[0] + h, e[2]:e[2] + l] = images[nom]
                places[nom] = (n + 1, e[2], e[0], l, h)
                e[2] += l + ECART
                break
    return [f['pixels'] for f in feuilles], places


MILIEU = 28  # pixels


def resserrer(image, coupe):
    """Ramène à quelques pixels le milieu qui s'étire : Roblox sait l'agrandir, mais au lieu de le réduire il le coupe, et ses
    bords ne tombent plus en face des coins. Rend l'image et la place du nouveau milieu."""
    p = image / 255.
    p[..., :3] *= p[..., 3:]
    x0, y0, x1, y1 = (int(round(c * K)) for c in coupe)
    fins = []
    for debut, fin in ((y0, y1), (x0, x1)):
        n = min(MILIEU, fin - debut)
        somme = np.concatenate([np.zeros((1, *p.shape[1:])), np.cumsum(p[debut:fin], 0)])
        t = np.linspace(0, fin - debut, n + 1)
        i = np.minimum(t.astype(int), fin - debut - 1)
        f = (t - i)[:, None, None]
        somme = somme[i] * (1 - f) + somme[i + 1] * f
        p = np.concatenate([p[:debut], np.diff(somme, axis=0) * n / (fin - debut), p[fin:]]).swapaxes(0, 1)
        fins.append(debut + n)
    p[..., :3] /= np.maximum(p[..., 3:], 1e-4)
    return (p.clip(0, 1) * 255 + .5).astype(np.uint8), (x0, y0, fins[1], fins[0])


def ranger(groupes):
    """Écrit les planches pour le chantier, et le plan des dessins pour le jeu."""
    from atelier_brigade import compresser
    ici = os.path.dirname(os.path.abspath(__file__))
    dossier = os.path.join(ici, '..', 'jeu', 'atelier', 'donnees', 'Affichage')
    os.makedirs(dossier, exist_ok=True)
    for vieux in os.listdir(dossier):
        os.remove(os.path.join(dossier, vieux))
    lignes, n, toutes, coupes = [], 0, [], {}
    for images in groupes.values():
        for nom in images:
            if nom in COUPES:
                images[nom], coupes[nom] = resserrer(images[nom], COUPES[nom])
    for titre, images in groupes.items():
        pages, places = planches(images)
        toutes += pages
        lignes.append(f'\t{titre} = {{')
        for nom in images:
            p, x, y, l, h = places[nom]
            coupe = coupes.get(nom)
            fin = f', coupe = Rect.new({coupe[0]}, {coupe[1]}, {coupe[2]}, {coupe[3]})' if coupe else ''
            lignes.append(f'\t\t{nom} = {{ planche = {n + p}, x = {x}, y = {y}, l = {l}, h = {h}{fin} }},')
        lignes.append('\t},')
        n += len(pages)
    with ThreadPoolExecutor(4) as equipe:
        for i, texte in enumerate(equipe.map(lambda page: compresser(page.tobytes()), toutes)):
            for k in range(0, len(texte), 180000):
                with open(os.path.join(dossier, f'Planche{i + 1}_{k // 180000 + 1}.txt'), 'w', newline='') as f:
                    f.write(texte[k:k + 180000])
    with open(os.path.join(ici, '..', 'jeu', 'partage', 'Donnees', 'Dessins.luau'), 'w', encoding='utf8', newline='\n') as f:
        f.write('--!strict\n-- Généré par blender/affichage.py : ne pas modifier à la main. Où se trouve chaque dessin de l\'affichage, en pixels de sa\n'
                '-- planche ; « coupe » : le milieu, qui seul s\'étire.\n\n'
                f'return {{\n\tDENSITE = {K}, -- pixels par point d\'un écran de 1080 de haut\n\tPLANCHES = {n},\n' + '\n'.join(lignes) + '\n}\n')
    print('RANGE', n, 'planches', sum(os.path.getsize(os.path.join(dossier, f)) for f in os.listdir(dossier)) // 1024, 'Ko')


if __name__ == '__main__':
    dossier = sys.argv[1]
    os.makedirs(dossier, exist_ok=True)
    fond = np.array([118, 150, 176.])
    DESSINS = tous()
    noms = list(DESSINS)
    x = y = haut = 0
    W = 1500
    places = {}
    for nom in noms:
        h, l = DESSINS[nom].shape[:2]
        if x + l > W:
            x, y, haut = 0, y + haut + 10, 0
        places[nom] = (x, y)
        x += l + 10
        haut = max(haut, h)
    im = np.zeros((y + haut, W, 3)) + fond
    im[:, :, :] += (((np.indices(im.shape[:2]).sum(0) // 40) % 2) * 34)[..., None]
    for nom, (x, y) in places.items():
        d = DESSINS[nom] / 255.
        h, l = d.shape[:2]
        a = d[..., 3:]
        im[y:y + h, x:x + l] = im[y:y + h, x:x + l] * (1 - a) + d[..., :3] * 255 * a
    Image.fromarray(im.clip(0, 255).astype(np.uint8)).save(f'{dossier}/apercu.png')
    print('APERCU', len(noms), 'dessins')
    if 'ranger' in sys.argv:
        import silhouettes
        ranger({'Affichage': DESSINS, 'Armes': silhouettes.toutes(340, 144)})
