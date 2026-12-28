"""Où se trouve chaque chose à Port-Boulon, avec les mesures du plan (voir carte_regles). Moitié sud ; la moitié nord est la même, tournée.

Le port descend en terrasses vers une immense cale sèche, au milieu : la ville haute, le quai, puis le fond de la cale. Ce sont ces niveaux
qui abritent, pas des objets. Un bâtiment est écrit autour de sa place d'origine, celle du premier plan de la map, puis posé ici d'un seul
bloc : ses murs, ses volumes, ses trousses, ses objets et ses tremplins le suivent. Pour bouger un quartier, on ne change que sa ligne."""
from math import radians, sin, cos

HAUT, MI, FOND = 8., 4., -14.                 # sol de la ville haute, de la terrasse du grand escalier, de la cale sèche
# décalage x, hauteur du sol, décalage z, angle : on tourne autour de l'origine, puis on déplace
PLACES = dict(
    Halle=(-8, HAUT, 82, 0), Cafe=(54, HAUT, 90, 0), Hangar=(96, 0, 120, 0), Base=(0, 0, 153, 0), Maisons=(0, 0, 153, 0), Pecheurs=(-98, 0, 131, -90),
    Phare=(80, 0, 0, 0), Horloge=(-80, 0, 0, 0), RempartEst=(80, 0, 0, 0))

# ------------------------------------------------------------------ rectangles du sol : x0, x1, z0, z1
COTE = 170.                                   # où les quais finissent, à l'est et à l'ouest
SUD = 250.                                    # le mur qui ferme le port, au sud ; les bases sont derrière
CALE = (104., 35.)                            # demi-longueur et demi-largeur de la cale sèche, au niveau du quai
FOND_CALE, GRADINS = 60., (20., 25., 30., 35.)   # demi-longueur de son fond plat ; où commence chaque gradin
ESCALIERS_CALE, PIED_CALE, TETE_CALE = ((-26., -18.), (44., 52.)), 14., 34.75   # ses deux escaliers, en x ; d'où à où ils montent, par-dessus les gradins
VILLE, AILES, TERRASSE = (-84., 76., 124., 200.), ((-84., -34., 116., 124.), (40., 76., 116., 124.)), (-34., 40., 108., 124.)
GRAND_ESCALIER = (-14., 14., 96., 108., 112., 124.)   # deux volées : du quai à la terrasse, de la terrasse à la ville haute
PERRON = (-14., 14., 200., 210., 215., 225.)  # deux volées aussi, de la ville haute à la rue du port
TALUS = (-84., 76., 200., 222.)               # la pente d'herbe, de part et d'autre du perron
RAMPE_EST, RAMPE_OUEST = (76., 90., 160., 190., 200.), (-98., -84., 154., 184., 200.)   # x, x, pied, tête, bout du palier
MAISONS = (-98., -84., 116., 146.)            # la rangée du port de pêche, adossée à la ville haute
BASSIN, MOLE = (-170., -130., 56., 150.), (-170., -160., 84., 150.)
PONTON = (-151., -130., 104., 109.)
PLAGE = (-176., -134., 158., 204.)            # le sable descend vers l'ouest
LANCEMENT = (112., 176., 118., 144.)          # la cale de lancement descend vers l'est, avec la carcasse du navire
JARDIN = (-166., -126., 209., 243.)
HANGAR_, TOUR_E, TOUR_O, REMPART_ = (122., 158., 164., 204.), (142., 160., -9., 9.), (-160., -142., -9., 9.), (160., 170., 0., 97.)
PLACE = (5., 149.)                            # le milieu de la place du Boulon
JARDINS = ((-82, -20, 181, 199), (20, 74, 181, 199))     # les pelouses de la ville haute
EPERON = (75., 5., 2.9)                       # la pointe de pierre qui partage chaque rampe de la cale : où elle commence, sa demi-largeur, son coin coupé
SQUARES = ((-124.6, -104.4, 59.3, 82.7), (74.7, 102.7, 59.3, 82.7))     # deux pelouses sur le quai
MASSIFS = ((-121.5, -108, 67.5, 74.5), (80, 97.5, 65, 72), (112, 127, 209.6, 214.6), (153, 165, 209.6, 214.6))      # grands massifs plantés, tenus par un mur : on s'abrite derrière
ROND = (0., 190.5, 4.6)                       # le massif rond en haut du perron : x, z, rayon
BOULES = (120., 154., 217.4, 237.4)           # le terrain de boules, derrière le hangar
ROSE = (123.5, 28., 11.2)                     # la rose des vents de l'esplanade du phare : x, z, demi-côté


def place(modele):
    """La place d'un modèle, d'après son nom : « HalleBleus », « Phare »… ; ceux qui sont écrits à leur vraie place n'y sont pas."""
    return PLACES.get(modele.replace('Bleus', '').replace('Rouges', ''), (0, 0, 0, 0))


def ici(quoi, x, z, y=0.):
    """Un point donné près de la place d'origine d'un bâtiment -> (x, z, y) là où il est vraiment."""
    X, Y, Z, a = PLACES[quoi]; c, s = cos(radians(a)), sin(radians(a)); return X + c * x + s * z, Z - s * x + c * z, Y + y


def pente_lancement(x): return -8. * (min(max(x, LANCEMENT[0]), LANCEMENT[1]) - LANCEMENT[0]) / (LANCEMENT[1] - LANCEMENT[0])
def pente_plage(x): return -6. * min(max(PLAGE[1] - x, 0.), 56.) / (PLAGE[1] - PLAGE[0])
