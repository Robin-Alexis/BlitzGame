"""Les règles de Fort-Fracas, au même format que carte_regles.py : rien que des nombres, en studs, pour la moitié sud (celle des Bleus).

Tout ce qui parle d'un lieu est écrit avec les mesures du plan, celles de fort_terrain, fort_fort et fort_village."""
from math import radians, sin, cos
from carte_regles import EAU, TIR, KX, KY, KZ, grand

NOM = 'Fort-Fracas'
DEMI_ARENE = (150, 210)     # au-delà, tomber à l'eau est mortel
RIVAGE = (144, 196)         # où l'eau commence, sous l'île ; multiples de 4 (voir jeu/atelier/chantier/Mer)
TREMPLINS = [               # x, z, sol, puis le point visé (x, y, z)
    (*grand(x, z, y), a * KX, b * KY, c * KZ) for x, z, y, a, b, c in (
        (-30.4, 58.6, 0, -24.6, 16, 30.8), (15., 31., 16, 15., 10, 63.4), (-62.6, -8.2, 0, -47.6, 26, -8.6))]
BONUS = [grand(*p) for p in (   # trousses de soin : x, z, sol
    (-19.2, 78.4, 0), (20.6, 74.6, 10), (-42., 29.6, 16), (-47.8, 9.6, 26), (-73.6, 55.2, 0), (86, 8.5, 25), (-73.8, 72.4, 0), (86.2, 53.4, 0), (21.8, 30.6, 4))]
DEPARTS = [grand(*p) for p in ((-14, 108), (-7, 112), (-26, 106), (26, 106), (7, 112), (14, 108))]
PORTES = [grand(*p) for p in ((-30, 98), (0, 98), (30, 98))]     # sorties du camp
PORTE = grand(9, 0, 9.8)[::2]                   # leur largeur et leur hauteur
STAND = grand(-43.4, 107.5)                 # porte du stand de tir, dans la cour du camp
MANNEQUINS = [              # x, z, sol, puis en studs le va-et-vient (x, z) et la durée d'un aller-retour
    (*grand(*p), *q) for p, q in (((0, 90.6, 0), (9, 0, 7)), ((-12, 16, 4), (8, 0, 6.5)), ((0, 30.8, 16), (9, 0, 7)), ((58.4, 72, 0), (0, 7, 6)), ((-60.5, 34, 0), (0, 8, 6.5)), ((14, 66, 10), (0, 0, 0)))]
_a = radians(-45.); _u, _w = 4.7 * KX, -6.6  # dans le bunker, tout contre la fente (voir fort_reperes.bunker)
MITRAILLEUSES = [           # x, z, sol, angle (0 : vers le nord), puis jusqu'où elle tourne de chaque côté, se lève et s'abaisse : en degrés
    (-76 * KX + _u * cos(_a) + _w * sin(_a), 50 * KZ - _u * sin(_a) + _w * cos(_a), .1, -45, 30, 4, 6), (-71.1, 0, 5 * KY, 90, 38, 16, 14)]
MOUETTES = [                # les deux moitiés : centre (x, y, z), rayon, durée d'un tour (négative : dans l'autre sens), décalage
    (12, 60, 27, 62, 27, 0), (12, 66, 27, 68, 27, .5), (-39, 66, -66, 54, -24, 0), (-39, 70, -66, 58, -24, .42),
    (129, 48, 0, 28, 17, .2), (-120, 62, 36, 56, -24, .7), (0, 80, 0, 130, 52, .1), (0, 78, 0, 122, 52, .16)]
