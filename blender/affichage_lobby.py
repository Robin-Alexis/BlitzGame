# Les dessins de l'écran d'arrivée, du lobby et de la boutique : les photos, les soldats détourés, les tuiles bleu pétrole, les pièces
# et les diamants. Ils rejoignent ceux d'affichage.py, qui les range sur les planches ; mêmes règles, mêmes outils.
from scipy.ndimage import distance_transform_edt
import silhouettes
from affichage_menus import CARTES_POSTALES, imprimer, rentrer
from affichage_outils import *
from PIL import Image
import os

CLASSES = ('Soldat', 'Mitrailleur', 'Medecin', 'Sniper', 'Furtif', 'Demolisseur', 'Ingenieur')


# ---- photos et portraits --------------------------------------------------------------------------------------------------
@dessin(400, 225)
def Fond(f):
    """Derrière l'écran d'arrivée : le fort au loin, dans des tons de vieux papier. Agrandi à tout l'écran."""
    imprimer(f, 'Fond', couleurs=0)
    gris = np.clip((f.rvb @ [.34, .50, .16] - .12) / .80, 0, 1)[..., None] ** .9
    f.rvb = teinte('5C5436') * (1 - gris) + teinte('EADFBD') * gris
    f.rvb = f.rvb * (1 - .10 * trame(f, 200, 225, 330, 4.4)[..., None])


@dessin(302, 226)
def Photo_Multi(f):
    imprimer(f, 'Multi', (.5, .62), 200)


@dessin(196, 226)
def Photo_Solo(f):
    imprimer(f, 'Solo', (.42, 1), 160)


@dessin(320, 86)
def Photo_Defis(f):
    imprimer(f, 'Defis', (0, .72), 160)


def contour(alpha, fin=4):
    """Distance signée au bord d'une image détourée, en points ; mesurée sur une image « fin » fois plus grande, pour un bord lisse."""
    h, l = alpha.shape
    plein = np.asarray(Image.fromarray(alpha.astype(np.float32)).resize((l * fin, h * fin), Image.BICUBIC)) > .5
    d = distance_transform_edt(~plein) - distance_transform_edt(plein)
    return d.reshape(h, fin, l, fin).mean((1, 3)) / fin / K


@dessin(140, 140, *(f'Portrait_{c}' for c in CLASSES))
def _(f, nom):
    """Un soldat en autocollant : détouré, un bord crème, un trait d'encre (blender/portraits.py fait l'image)."""
    cote = f.x.shape[0]
    image = np.asarray(Image.open(os.path.join(CARTES_POSTALES, nom + '.png')).resize((cote - 24, cote - 24), Image.LANCZOS), float) / 255
    toile = np.zeros((cote, cote, 4))
    toile[24:, 12:-12] = image
    d = contour(toile[..., 3])
    f.halo(d - 6, ENCRE, 5, .35)
    f.encrer(d - 5.6, ENCRE)
    f.encrer(d - 3.8, CREME)
    f.encrer(d - 1.2, ENCRE)
    c = np.clip((toile[..., :3] - .5) * 1.12 + .54, 0, 1)
    a = toile[..., 3]
    f.rvb = f.rvb * (1 - a[..., None]) + c * a[..., None]


# ---- cadres, tuiles et boutons ----------------------------------------------------------------------------------------------
@dessin(100, 100)
def Cadre(f):
    """Le bord fin d'une carte illustrée ; la fenêtre du milieu est vide, la photo passe dessous."""
    d = biais(f, 32, 4, 5, 8, 6, 7, 5, 7, 6, 8)
    f.halo(d - 3, ENCRE, 6, .45)
    f.encrer(d - 3, ENCRE)
    f.encrer(d, f.degrade('FFFCF0', 'EADFBF'))
    f.encrer(d + 4.6, ENCRE)
    f.percer(d + 6.6)


COUPES['Cadre'] = 32, 32, 68, 68

TUILES = ('Ardoise', 'Or', 'Orange')


@dessin(250, 158, *(f'Tuile_{n}' for n in TUILES))
def _(f, nom):
    """Une tuile de travers, un peu translucide : l'icône s'y découpe en sombre, le mot est écrit au bas. Elle s'étire tout
    entière, à cause de ses points."""
    clair, vif, tranche = TEINTES[nom[6:]]
    d = biais(f, 70, 6, 12, 6, 8, 14, 16, 7, 6, 14, False)
    f.halo(d - 2.6, ENCRE, 6, .34)
    f.a *= np.clip(.5 + (d - 1) * K, 0, 1)
    f.encrer(moins(d - 2.8, d + .4), ENCRE)
    f.encrer(d, f.degrade(clair, vif, 0, 122), .94)
    f.encrer(commun(d, 104 - f.y), tranche, .40 * np.clip((f.y - 96) / 46, 0, 1))
    f.rvb = f.rvb * (1 - .12 * (trame(f, 240, 20, 130, 6.4) * (d < -1))[..., None])
    f.encrer(np.abs(d + 3.4) - 1.5, 'FFFFFF', .62)


@dessin(72, 118)
def BarreLobby(f):
    """La bande bleu pétrole du bas du lobby : on devine le hangar derrière."""
    d = (f.h - f.y) - 98
    f.a = np.exp(-(np.maximum(d, 0) / 8) ** 2) * .34 * (d > 0)
    f.rvb[:] = teinte(ENCRE)
    f.encrer(moins(d, d + 3.4), ENCRE)
    f.encrer(d + 3.4, f.degrade('235A6E', '0F2D3A', 20, 118), .88)
    f.encrer(np.abs(d + 6.4) - 1.2, '9AD0DD', .75)


COUPES['BarreLobby'] = 30, 50, 42, 66


@dessin(66, 68, 'Petit_Vert', 'Petit_Bleu')
def _(f, nom):
    """Le petit carré au bout d'un compteur : « + » pour en avoir plus, « i » pour en savoir plus."""
    clair, vif, tranche = TEINTES[nom[6:]]
    face = np.array([(7, 6), (60, 5), (57, 56), (6, 58)], float)
    d = f.poly(rentrer(face, 5), 5)
    socle = f.poly(rentrer(face + np.array([(0, 0), (0, 0), (0, 5), (0, 5)]), 5), 5)
    f.encrer(socle - 2.6, ENCRE)
    f.encrer(socle, tranche)
    f.encrer(d, f.degrade(clair, vif, 5, 58))
    f.encrer(np.abs(d + 2.2) - 1.1, CREME, .9)


@dessin(78, 84)
def BoutonPoints(f):
    """Le bout gauche du gros bouton « Jouer », en demi : trois points, pour choisir la partie."""
    clair, vif, tranche = TEINTES['Vert']
    face = np.array([(6, 7), (73, 5), (73, 68), (4, 70)], float)
    d = f.poly(rentrer(face, 4), 4)
    socle = f.poly(rentrer(face + np.array([(0, 0), (0, 0), (0, 9), (0, 9)]), 4), 4)
    f.halo(socle - 2, ENCRE, 4, .42)
    f.encrer(socle - 2.4, ENCRE)
    f.encrer(socle, tranche)
    f.encrer(d, f.degrade('9FDF5C', '2C9038', 4, 70))
    f.encrer(np.abs(d + 2.4) - .8, CREME, .95)
    for y in (22, 37.5, 53):
        f.encrer(f.rond(38, y, 5.6), ENCRE)
        f.encrer(f.rond(38, y, 4), CREME)


@dessin(52, 58)
def Alerte(f):
    """Il y a quelque chose à voir ici."""
    d = f.poly(rentrer([(8, 9), (45, 5), (42, 49), (7, 52)], 4), 4)
    f.halo(d - 2, ENCRE, 4, .4)
    f.encrer(d - 2.6, ENCRE)
    f.encrer(d, f.degrade('FF7A62', 'C3222D', 6, 52))
    f.encrer(np.abs(d + 2.4) - .9, CREME, .9)
    point = union(f.poly([(21.6, 14), (30, 13.4), (27.8, 32.5), (23.2, 32.7)], 1), f.rond(25.4, 39.8, 3.6))
    f.encrer(point - 1.4, ENCRE)
    f.encrer(point, BLANC)


@dessin(210, 74)
def Tampon(f):
    """Un coup de tampon, à l'encre mal prise : le mot s'écrit dedans."""
    bord = np.abs(f.boite(105, 37, 190, 54, 7)) - 2.6
    f.encrer(bord, 'D7262E')
    f.encrer(np.abs(f.boite(105, 37, 178, 42, 4)) - .8, 'D7262E', .85)
    alea = np.random.default_rng(7)
    grain = np.zeros(f.x.shape)
    for x, y, r in zip(alea.uniform(0, 210, 90), alea.uniform(0, 74, 90), alea.uniform(.4, 2.2, 90)):
        grain = np.maximum(grain, np.clip(.5 - (f.rond(x, y, r)) * 1.4, 0, 1))
    f.a *= 1 - .85 * grain


@dessin(48, 48)
def Poignee(f):
    """Ce qu'on tire le long d'un réglage."""
    d = f.rond(24, 23, 17)
    f.halo(f.rond(24, 25, 18), ENCRE, 4, .4)
    f.encrer(f.rond(24, 25, 19.4), ENCRE)
    f.encrer(f.rond(24, 25, 17), '9F8E5E')
    f.encrer(d, f.degrade('FFFDF3', 'E3D5AE', 6, 40))
    f.encrer(f.rond(24, 23, 6), 'D98A1B')


# ---- pièces, diamants et le reste, en couleurs --------------------------------------------------------------------------------
def etoile5(f, x, y, r, creux=.5, rond=1.5):
    return f.poly([(x + (r if i % 2 == 0 else r * creux) * np.sin(i * np.pi / 5), y - (r if i % 2 == 0 else r * creux) * np.cos(i * np.pi / 5))
                   for i in range(10)], rond)


@dessin(88, 88)
def Piece(f):
    d = f.rond(44, 43, 36)
    f.encrer(f.rond(44, 46, 39), ENCRE)
    f.encrer(f.rond(44, 46, 36), 'A8630F')
    f.encrer(d, f.degrade('FFEFA0', 'F0A21E', 8, 80))
    f.encrer(f.rond(44, 43, 27.5), 'B8700F')
    f.encrer(f.rond(44, 44.4, 26.4), f.degrade('E8951B', 'FFCB45', 17, 71))
    e = etoile5(f, 44, 43.5, 17)
    f.encrer(e - 1.6, '9A5A0C')
    f.encrer(e, f.degrade('FFF8CF', 'FFD04A', 26, 62))
    f.encrer(moins(f.rond(44, 43, 34), f.rond(47, 48, 36)), BLANC, .75)


@dessin(92, 84)
def Diamant(f):
    table = [(27, 9), (65, 9)]
    ceinture = [(6, 32), (28, 32), (64, 32), (86, 32)]
    bas = (46, 77)
    tour = f.poly([*table, ceinture[3], bas, ceinture[0]], 1.6)
    f.halo(tour - 3, ENCRE, 4, .3)
    f.encrer(tour - 3.2, ENCRE)
    f.encrer(tour, '39B7E8')
    facettes = [([table[0], ceinture[0], ceinture[1]], 'A9F2FF'), ([table[0], table[1], ceinture[2], ceinture[1]], '6FDCF7'),
                ([table[1], ceinture[3], ceinture[2]], '34A9E2'), ([ceinture[0], ceinture[1], bas], '58CDF2'),
                ([ceinture[1], ceinture[2], bas], '2E98DC'), ([ceinture[2], ceinture[3], bas], '1767B8')]
    for coins, couleur in facettes:
        f.encrer(commun(f.poly(coins), tour), couleur)
    f.encrer(commun(f.trait([ceinture[0], ceinture[3]], 1.6), tour), 'E9FCFF', .8)
    f.encrer(f.poly([(31, 14), (49, 14), (40, 26), (26, 26)], .6), BLANC, .7)
    for x, y, r in ((20, 25, 5), (69, 44, 3.6)):
        f.encrer(union(f.poly([(x - r, y), (x, y - r * .28), (x + r, y), (x, y + r * .28)]), f.poly([(x, y - r), (x + r * .28, y), (x, y + r), (x - r * .28, y)])), BLANC)


@dessin(88, 92)
def Medaille(f):
    """Le niveau : un ruban, et une médaille étoilée."""
    ruban = union(f.poly([(18, 6), (40, 6), (52, 40), (32, 44)], 1), f.poly([(70, 6), (48, 6), (36, 40), (56, 44)], 1))
    disque = f.rond(44, 57, 26)
    tout = union(ruban, disque)
    f.halo(tout - 3, ENCRE, 4, .3)
    f.encrer(tout - 3.2, ENCRE)
    f.encrer(ruban, f.degrade('5FB2FF', '2467DE', 6, 44))
    f.encrer(commun(ruban, union(f.trait([(29, 6), (42, 42)], 5), f.trait([(59, 6), (46, 42)], 5))), CREME)
    f.encrer(disque - 2, ENCRE)
    f.encrer(disque, f.degrade('FFC48A', 'C0581F', 30, 84))
    f.encrer(f.rond(44, 57, 19.6), '8E3B10')
    f.encrer(f.rond(44, 58, 18.6), f.degrade('D9702B', 'F0964B', 38, 78))
    f.encrer(etoile5(f, 44, 57.4, 13), 'FFF1D2')


@dessin(88, 88)
def Trophee(f):
    """Les victoires."""
    coupe = f.chemin('M20 12 L68 12 C68 38 60 52 48 55 L48 62 L58 66 L58 72 L30 72 L30 66 L40 62 L40 55 C28 52 20 38 20 12 Z', 1.6)
    anses = union(*[np.abs(f.poly([(44 + s * 23, 19), (44 + s * 36, 19), (44 + s * 34, 36), (44 + s * 20, 42)], 4)) - 2.6 for s in (-1, 1)])
    pied = f.boite(44, 77, 40, 9, 2)
    tout = union(coupe, anses, pied)
    f.halo(tout - 3, ENCRE, 4, .3)
    f.encrer(tout - 3.2, ENCRE)
    f.encrer(anses, 'E39A1E')
    f.encrer(coupe, f.degrade('FFF0A0', 'EB9A1C', 12, 74))
    f.encrer(commun(coupe + 1, f.x - 34), BLANC, .30)
    f.encrer(commun(coupe, 56 - f.x), 'B8690E', .45)
    f.encrer(pied, f.degrade('7A4A22', '4A2A10', 70, 82))
    f.encrer(etoile5(f, 44, 31, 11.5) - 1.2, '9A5A0C')
    f.encrer(etoile5(f, 44, 31, 11.5), 'FFF8D8')


@dessin(110, 110)
def Cadeau(f):
    """Le cadeau du jour."""
    boite, couvercle = f.poly([(18, 48), (92, 48), (88, 100), (22, 100)], 2), f.boite(55, 42, 88, 17, 3)
    noeud = union(*[np.abs(f.repere(55 + s * 17, 22, s * 24).boite(0, 0, 27, 15, 7)) - 3.6 for s in (-1, 1)], f.boite(55, 27, 13, 13, 4))
    tout = union(boite, couvercle, noeud)
    f.halo(tout - 3, ENCRE, 5, .35)
    f.encrer(tout - 3.2, ENCRE)
    f.encrer(noeud, f.degrade('FFE88A', 'F0A31E', 10, 34))
    f.encrer(boite, f.degrade('5DC24A', '247A32', 48, 100))
    f.encrer(commun(boite, f.x - 40), BLANC, .12)
    f.encrer(commun(boite, f.boite(55, 74, 15, 70)), f.degrade('FFE07A', 'E8981C', 48, 100))
    f.encrer(commun(boite, 53 - f.y), ENCRE, .35)
    f.encrer(couvercle - 2, ENCRE)
    f.encrer(couvercle, f.degrade('8BE07A', '3C9E3E', 33, 51))
    f.encrer(commun(couvercle, f.boite(55, 42, 17, 30)), 'FFE07A')


def poser_arme(f, image, x, y, long, tour, clair, sombre):
    """Une arme de profil, tournée et teintée, son trait d'encre autour."""
    im = Image.fromarray(image)
    k = long * K / im.width
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS).rotate(tour, Image.BICUBIC, expand=True)
    toile = Image.new('RGBA', (f.x.shape[1], f.x.shape[0]))
    toile.paste(im, (round(x * K - im.width / 2), round(y * K - im.height / 2)))
    t = np.asarray(toile, float) / 255
    ton = t[..., :1]
    f.encrer(contour(t[..., 3]) - 2.6, ENCRE)
    f.encrer(-(t[..., 3] - .5) * 2 / K, teinte(sombre) * (1 - ton) + teinte(clair) * ton)


@dessin(190, 150)
def CaisseArmes(f):
    """Une caisse de bois d'où dépassent des armes : les packs de la boutique."""
    armes = silhouettes.quelques(('PointFinal', 'Cadence', 'QuatreHeures'), 340, 144)
    poser_arme(f, armes['QuatreHeures'], 128, 50, 116, -62, 'B9C08A', '3F4427')
    poser_arme(f, armes['PointFinal'], 66, 60, 124, -118, 'FFD86A', '8A5410')
    poser_arme(f, armes['Cadence'], 100, 50, 92, -88, 'A9B4C6', '2A3140')
    face, dessus = f.poly([(16, 76), (174, 72), (168, 140), (22, 143)], 1.5), f.poly([(12, 70), (178, 66), (178, 82), (12, 86)], 1.5)
    tout = union(face, dessus)
    f.encrer(tout - 3.4, ENCRE)
    f.encrer(face, f.degrade('C98A4B', '8A5424', 80, 143))
    for y in (100, 121):
        f.encrer(commun(face, f.boite(95, y, 200, 1.8)), '5A3312')
    for x, y in ((40, 92), (150, 92), (40, 131), (150, 130)):
        f.encrer(commun(face, f.rond(x, y, 1.8)), '4A2A10')
    f.encrer(dessus - 1.6, ENCRE)
    f.encrer(dessus, f.degrade('EBB06A', 'B4743A', 66, 86))
    for s in (-1, 1):  # les coins de fer
        fer = commun(tout, f.boite(95 + s * 77, 106, 17, 90))
        f.encrer(fer - .1, f.degrade('8C97AB', '3B4254', 66, 143))
        f.encrer(commun(fer, union(f.rond(95 + s * 77, 77, 2.4), f.rond(95 + s * 76, 132, 2.4))), 'E3E8F0')
    e = etoile5(f, 95, 112, 20, .46, 1.2)
    f.encrer(e - 1.8, '5A3312')
    f.encrer(e, 'FFF1D2')


# ---- icônes blanches ----------------------------------------------------------------------------------------------------------
def icone(faire):
    ATELIER[faire.__name__] = 64, 64, lambda f: f.encrer(faire(f.repere(32, 32)), BLANC)
    return faire


@icone
def Coupe(g):
    corps = g.chemin('M-15 -24 L15 -24 C15 -6 10 4 3.6 6 L3.6 13 L-3.6 13 L-3.6 6 C-10 4 -15 -6 -15 -24 Z', 1)
    anses = union(*[np.abs(g.poly([(s * 15, -19), (s * 25, -19), (s * 23, -8), (s * 12, -3)], 3)) - 2.4 for s in (-1, 1)])
    d = union(corps, moins(anses, corps - .4), g.boite(0, 16, 18, 5, 1.4), g.boite(0, 23.5, 30, 7, 1.6))
    return moins(d, etoile5(g, 0, -12, 7, .48, .5))


@icone
def Amis(g):
    """Deux soldats côte à côte, casqués, l'arme à l'épaule."""
    def soldat(x, y, t):
        casque = union(commun(g.rond(x, y - 11 * t, 10.6 * t), g.y - y + 9 * t), g.boite(x, y - 8.6 * t, 25 * t, 4 * t, 1.6 * t))
        tete = commun(g.rond(x, y - 6 * t, 7.4 * t), y - 5.4 * t - g.y)
        torse = commun(g.boite(x, y + 17 * t, 31 * t, 34 * t, 11 * t), g.y - y - 18 * t)
        return casque, tete, torse
    a, b = soldat(-10, 4, 1.05), soldat(14, 9, .92)
    fusil = g.trait([(-27, 14), (-24, -27)], 4.4)
    devant = union(*b)
    return union(moins(union(*a), devant - 2.6, fusil - 2.2), devant, moins(fusil, devant - 2.6))


@icone
def Bulle(g):
    grande = union(g.boite(-3, -5, 50, 36, 15), g.poly([(-17, 9), (-3, 12), (-19, 27)], .6))
    points = [g.rond(x, -5, 3.7) for x in (-15, -3, 9)]
    return moins(grande, *points)


@icone
def Manette(g):
    corps = g.chemin('M-15 -14 C-9 -18 -8 -13 0 -13 C8 -13 9 -18 15 -14 C24 -9 30 10 26 17 C22 23 15 16 11 9 L-11 9 C-15 16 -22 23 -26 17 C-30 10 -24 -9 -15 -14 Z', 1)
    croix = union(g.boite(-13, -3, 11, 3.8, .8), g.boite(-13, -3, 3.8, 11, .8))
    boutons = [g.rond(13 + x, -3 + y, 2.5) for x, y in ((0, -5), (0, 5), (-5, 0), (5, 0))]
    return moins(corps, croix, *boutons)


@icone
def Horloge(g):
    d = np.abs(g.rond(0, 2, 22)) - 3.2
    return union(d, g.trait([(0, 2), (0, -10)], 5), g.trait([(0, 2), (9, 7)], 5), g.boite(0, -25, 12, 5, 1.4))


@icone
def Caisse(g):
    """Une caisse et son couvercle, marquée d'une étoile."""
    corps = g.poly([(-25, -5), (25, -5), (23, 26), (-23, 26)], 2)
    return union(g.boite(0, -15, 57, 13, 2.6), moins(corps, etoile5(g, 0, 11, 11.5, .46, .6)))
