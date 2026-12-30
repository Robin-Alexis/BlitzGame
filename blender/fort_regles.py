"""Les règles de Fort-Fracas, au même format que port_regles.py (voir carte_regles) : rien que des points et des nombres, pour la moitié sud (celle des Bleus).

Tout ce qui parle d'un lieu est écrit avec les mesures du plan, puis passe en studs. « chez » : près d'un bâtiment, qu'il suit quand on le
déplace (voir fort_plan) ; « dehors » : dans la campagne, posé sur le volume du sol."""
from math import radians, sin, cos
from carte_regles import EAU, TIR, KX, KY, KZ, grand
from fort_plan import PLACES, ici
from fort_terrain import ABRI, appui


def chez(quoi, x, z, y=0.): return grand(*ici(quoi, x, z, y))
def dehors(x, z): return (*grand(x, z), appui(x, z))
def vise(x, z, y): return x * KX, y * KY, z * KZ


NOM = 'Fort-Fracas'
DEMI_ARENE = (224, 432)     # au-delà, tomber à l'eau est mortel ; l'île est plus large : ce rectangle tient dedans
RIVAGE = (224, 344)         # où l'eau commence, sous l'île ; multiples de 4 (voir jeu/atelier/chantier/Mer)
TREMPLINS = [               # x, z, sol, puis le point visé (x, y, z)
    (*dehors(15, 246), *vise(14, 174, 3.1)), (*dehors(-15, 246), *vise(-14, 174, 3.1)),                     # du camp à la place du village
    (*dehors(-22, 82), *vise(*ici('Fort', -24.6, 30.8, 16))),                                               # du pied de la butte au bastion
    (*chez('Fort', 15., 31., 16), 24 * KX, appui(24, 101), 101 * KZ),                                       # du rempart à la plaine du village
    (*dehors(-85, -6), *vise(*ici('Fort', -47.6, -8.6, 26)))]                                              # du pied de la butte, à l'ouest, à la terrasse de la rotonde
BONUS = [                   # trousses de soin : x, z, sol
    chez('Auberge', -19.2, 78.4), chez('Forge', 20.6, 74.6, 10), chez('Fort', -42., 29.6, 16), chez('Fort', -47.8, 9.6, 26), chez('Fort', 21.8, 30.6, 4), chez('Chapelle', -73.8, 72.4),
    chez('Hameau', 86.2, 53.4), chez('Phare', 153, 8.5, 25), chez('Bunker', -117., 71.9), dehors(105, 207), chez('PetitFort', -93.2, 77.), dehors(153, 122), dehors(-92, 90)]
DEPARTS = [chez('Camp', x, z)[:2] for x, z in ((-14, 108), (-7, 112), (-26, 106), (-22, 102.7), (-14, 115), (0, 108), (0, 116), (14, 115), (22, 102.7), (26, 106), (7, 112), (14, 108))]     # d'où l'on voit bien une porte : dans la cour, pas dans les baraques
PORTES = [chez('Camp', x, 98)[:2] for x in (-30, 0, 30)]     # sorties du camp
PORTE = grand(9, 0, 9.8)[::2]                   # leur largeur et leur hauteur
STAND = chez('Camp', -43.4, 107.5)[:2]          # porte du stand de tir, dans la cour du camp
# Pour les modes de jeu : voir carte_regles
ZONES = [chez('Village', 0, 167.7, .08), chez('Fort', 0, 0, 4)]
DRAPEAU = dehors(-12, 234)
COLIS = [dehors(*p) for p in ((-62, 126), (62, 122), (-142, 108), (150, 127), (-140, 186), (98, 76), (-70, 212), (131, 222))]
SOLO = [dehors(*p) for p in ((-36, 92), (52, 98), (-134, 34), (150, 38), (-138, 146), (146, 160), (-104, 150), (-150, 220), (74, 194), (-56, 200), (80, 33), (120, 98))]
_a = radians(ABRI[2]); _u, _w = 4.7 * KX, -6.6  # dans le bunker, tout contre la fente (voir fort_reperes.bunker)
MITRAILLEUSES = [           # x, z, sol, angle (0 : vers le nord), puis jusqu'où elle tourne de chaque côté, se lève et s'abaisse : en degrés
    (ABRI[0] * KX + _u * cos(_a) + _w * sin(_a), ABRI[1] * KZ - _u * sin(_a) + _w * cos(_a), chez('Bunker', 0, 0, .08)[2], ABRI[2], 30, 4, 6), (-71.1, 0, chez('Fort', 0, 0, 5)[2], 90, 38, 16, 9)]
MOUETTES = [                # les deux moitiés : centre (x, y, z), rayon, durée d'un tour (négative : dans l'autre sens), décalage
    (12, 84, 60, 84, 34, 0), (12, 91, 60, 92, 34, .5), (-70, 78, 200, 72, -30, 0), (-70, 83, 200, 78, -30, .42),
    (230, 62, 0, 34, 19, .2), (190, 66, 170, 62, -26, .7), (0, 104, 0, 190, 64, .1), (0, 101, 0, 180, 64, .16)]
