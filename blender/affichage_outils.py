# Ce que partagent les dessins de l'affichage en jeu (affichage.py) et ceux des menus (affichage_menus.py) : les couleurs, les
# aplats de travers cernés de noir, et la liste où chaque dessin s'inscrit.
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from encre import Feuille, K, teinte, tourner, union, fondre, commun, moins, aplatir

TEINTES = {  # haut, bas, filet clair au bord
    'Vert': ('5DB006', '489000', 'A6D964'),
    'Prix': ('3B8E05', '2E7800', '72B53E'),
    'Or': ('FFCB45', 'F0A920', 'FFEDA8'),
    'Rouge': ('CB3C10', 'A92A04', 'F07C56'),
    'Kaki': ('7D7024', '655A15', 'BDB166'),
    'Sombre': ('4F4704', '3B3600', '8E8544'),
    'Bleu': ('4397FF', '2A7AE6', 'A4D0FF'),
    'Ardoise': ('26857C', '17645C', '84CDC2'),
    'Orange': ('F39133', 'DB6E12', 'FFC78C'),
    'Papier': ('E3E1CA', 'D5D2B6', 'FBFAEC'),
}

ENCRE, CREME, BLANC = '0E0C06', 'F6F3DF', 'FFFFFF'
KAKI = ('A79C57', '857B3C')  # les cases du jeu, à moitié transparentes
JAUNE, OCRE, ROUGE = 'FFCB3D', 'D98A1B', 'E23B36'
EQUIPES = {  # clair, vif, sombre
    'Bleus': ('5FB4FF', '1F6FD8', '123F86'),
    'Rouges': ('FF8468', 'C9271F', '7A130F'),
}
TRAIT, FILET = 4.2, 2.6  # épaisseurs du bord noir et du filet clair
ATELIER = {}  # nom → (largeur, hauteur, fonction qui dessine)
COUPES = {}  # nom → milieu qui s'étire (x0, y0, x1, y1), pour les panneaux de toutes tailles


def dessin(l, h, *noms):
    """Inscrit un dessin ; avec plusieurs noms, la fonction le fait une fois pour chacun."""
    def poser(faire):
        for nom in noms or (faire.__name__,):
            ATELIER[nom] = l, h, (lambda f, nom=nom: faire(f, nom)) if noms else faire
        return faire
    return poser


def rendre(nom):
    l, h, faire = ATELIER[nom]
    f = Feuille(l, h)
    faire(f)
    return f.pixels()


def tous():
    with ThreadPoolExecutor(8) as equipe:
        return dict(zip(ATELIER, equipe.map(rendre, ATELIER)))


# ---- aplats ----------------------------------------------------------------------------------------------------------------
def trame(f, x, y, portee, pas=5.2):
    """Points d'imprimerie qui rapetissent en s'éloignant de (x, y) : de 0 à 1."""
    X, Y = tourner(f.x, f.y, 33)
    gx, gy = (X / pas) % 1 - .5, (Y / pas) % 1 - .5
    grosseur = .62 * np.clip(1 - np.hypot(f.x - x, f.y - y) / portee, 0, 1) ** .8
    return np.clip((grosseur - np.hypot(gx, gy)) * pas * K, 0, 1)


def aplat(f, d, haut, bas, filet=None, trait=TRAIT, force=1., de=0., a=None):
    """Une forme pleine : un bord noir, une couleur, et parfois un filet clair juste dedans. Moins « forte », on voit au travers."""
    f.encrer(moins(d - trait, d) if force < 1 else d - trait, ENCRE)
    f.encrer(d, f.degrade(haut, bas, de, a), force)
    if filet:
        f.encrer(commun(d, -(d + FILET)), filet)
    return d


def case(f, coins, haut, bas, force, trait=3.4):
    """Une case du jeu : un quadrilatère un peu de travers, à moitié transparent."""
    return aplat(f, f.poly(coins, .6), haut, bas, None, trait, force)


def biais(f, c, r, hg, hd, bg, bd, gh, gb, dh, db, haut=True):
    """Un panneau de travers dont seul le milieu s'étire : ses bords sont droits dans les coins, larges de « c », et penchent
    entre les deux. Retraits : haut à gauche et à droite, bas à gauche et à droite, puis gauche et droite, en haut et en bas.
    « haut » : il s'étire aussi en hauteur."""
    l, h = f.l, f.h
    droite = [(l - dh - r, c), (l - db - r, h - c)] if haut else []
    gauche = [(gb + r, h - c), (gh + r, c)] if haut else []
    return f.poly([(gh + r, hg + r), (c, hg + r), (l - c, hd + r), (l - dh - r, hd + r), *droite,
                   (l - db - r, h - bd - r), (l - c, h - bd - r), (c, h - bg - r), (gb + r, h - bg - r), *gauche], r)


# ---- signes ----------------------------------------------------------------------------------------------------------
# Ceux qui se retrouvent aussi en relief dans le jeu, sur les drapeaux et les colis (accessoires.py).
def engrenage(f, x, y, r, dents=8, trou=.36, hauteur=.26, largeur=.40):
    d = f.rond(x, y, r)
    for i in range(dents):
        X, Y = tourner(0, -r * (1 + hauteur / 2 - .05), i * 360 / dents)
        pas = 360 / dents
        d = union(d, f.boite(x + X, y + Y, r * largeur, r * (hauteur + .1), r * .07, i * pas))
    return moins(d, f.rond(x, y, r * trou)) if trou else d


def ancre(g):
    """Au milieu de « g », haute de 66 points."""
    anneau = np.abs(g.rond(0, -27, 8.4)) - 2.5
    tige = g.poly([(-3.3, -19), (3.3, -19), (4.6, 28), (-4.6, 28)], .4)
    barre = union(g.boite(0, -11.5, 31, 6.4, 1.6), g.boite(-15, -11.5, 5, 9.6, 1.6), g.boite(15, -11.5, 5, 9.6, 1.6))
    bras = g.chemin('M0 35 C-15 33 -25 23 -27.5 9 L-31 11 L-24.5 -4.5 L-13.5 8.5 L-18.5 9.3 C-16 17.5 -9 23 0 24.5 '
                    'C9 23 16 17.5 18.5 9.3 L13.5 8.5 L24.5 -4.5 L31 11 L27.5 9 C25 23 15 33 0 35 Z', .3)
    return union(anneau, tige, barre, bras)


def eclair(g):
    return g.poly([(9, -37), (-13, 3), (-1.5, 3), (-9, 37), (14, -6), (2, -6), (15, -37)], .4)


def etoile5(f, x, y, r, creux=.5, rond=1.5):
    return f.poly([(x + (r if i % 2 == 0 else r * creux) * np.sin(i * np.pi / 5), y - (r if i % 2 == 0 else r * creux) * np.cos(i * np.pi / 5))
                   for i in range(10)], rond)


def colis(g):
    """Une caisse sous son parachute, dans un carré de 80 points."""
    toile = commun(g.rond(0, -4, 25), g.y + 5)
    for x in (-16.5, 0, 16.5):
        toile = moins(toile, np.hypot((g.x - x) / 1.25, g.y + 3) - 6.4)
    for s in (-1, 1):
        toile = moins(toile, np.abs(np.hypot((g.x) / .42, g.y + 4) - 25) * .42 - 1.1)
    fils = [g.trait([(x, -7), (x * .34, 9)], 2) for x in (-23.5, -8.5, 8.5, 23.5)]
    caisse = moins(g.boite(0, 19.5, 22, 19, 2), g.boite(0, 19.5, 26, 2, 0, 41), g.boite(0, 19.5, 26, 2, 0, -41))
    return union(toile, *fils, caisse)
