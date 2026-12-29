"""Où se trouve chaque chose à Mont-Boucan, avec les mesures du plan (voir carte_regles) : moitié sud, celle des Bleus.

L'île tourne autour d'un volcan creux. En en faisant le tour, on croise tour à tour une cascade et un temple ; vers chaque camp, un village sur
pilotis d'un côté, un hydravion tombé de l'autre, et un arbre géant au milieu de la clairière. Pour bouger un quartier, on ne change que sa ligne."""
from math import radians, sin, cos

# ------------------------------------------------------------------ le volcan, autour de l'origine ; les angles partent de l'est et tournent vers le sud
FOND = 6.                                     # sol du cratère, et de la butte qui porte le volcan
GALERIE = 17.                                 # la galerie du cratère et la corniche du dehors, au même niveau
R_FOND, R_GALERIE, R_CORNICHE, R_PIED = 30., 36., 57., 66.     # rayons : le cratère, sa paroi en haut, la corniche, le pied
BRECHE, TUNNEL, GROTTE, PORTE_PONT = 135., 40., 92., 18.       # angles des passages : à ciel ouvert, couvert, vers la clairière et vers le pont
LARGE_BRECHE, LARGE_TUNNEL, LARGE_GROTTE = 8., 5., 4.6         # demi-largeurs
LAVE = 13., 18.                               # l'anneau de lave autour du socle
COULEE = 166.                                 # angle où la lave tombe dans le cratère
COULEES = 79., 111.                           # angles des deux coulées du dehors, de part et d'autre de la grotte

# ------------------------------------------------------------------ le reste : décalage x, hauteur du sol, décalage z, angle
PLACES = dict(Volcan=(0, 0, 0, 0), Massif=(0, 0, 0, 0), Pont=(0, 0, 0, 0), Temple=(-122, 3, 50, 0), Village=(-92, .6, 160, 0), Baobab=(12, 3, 188, 0), Epave=(121, 2, 170, -24), Camp=(0, 0, 160, 0), Passerelle=(0, 0, 0, 0))
PLATEAU = 18.                                 # dessus du massif de la cascade
LAGON = (109., 64., 20., 17.)                 # centre et demi-axes
CHUTE = (128., 62., 8.)                       # pied de la grande chute : x, z, demi-largeur
RIVIERE = [(109, 70), (115, 90), (124, 110), (137, 128), (154, 143), (178, 154), (212, 160)]
CRIQUE = [(-210, 162), (-168, 160), (-136, 160)]


def rayon(a, r): return r * cos(radians(a)), r * sin(radians(a))     # un point autour du volcan


def place(modele):
    """La place d'un modèle, d'après son nom : « CampBleus », « Temple2 »…"""
    nom = modele.replace('Bleus', '').replace('Rouges', '').rstrip('0123456789'); return PLACES.get(nom, (0, 0, 0, 0))


def ici(quoi, x, z, y=0.):
    """Un point donné près de la place d'origine d'un bâtiment -> (x, z, y) là où il est vraiment."""
    X, Y, Z, a = PLACES[quoi]; c, s = cos(radians(a)), sin(radians(a)); return X + c * x + s * z, Z - s * x + c * z, Y + y


def emprise(quoi, x0, x1, z0, z1):
    """Un rectangle au sol, déplacé de même."""
    a, b = ici(quoi, x0, z0), ici(quoi, x1, z1); return (*sorted((a[0], b[0])), *sorted((a[1], b[1])))
