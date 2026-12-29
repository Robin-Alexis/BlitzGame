"""Les règles de Mont-Boucan, au même format que fort_regles.py (voir carte_regles) : rien que des points et des nombres, pour la moitié sud (celle des
Bleus). « chez » : près d'un bâtiment, qu'il suit quand on le déplace (voir boucan_plan) ; « dehors » : posé sur le volume du sol ; « autour » : autour
du volcan, par un angle et un rayon."""
from math import radians, sin, cos
from carte_regles import EAU, TIR, KX, KY, KZ, grand
from boucan_plan import PLACES, FOND, GALERIE, PLATEAU, GROTTE, BRECHE, TUNNEL, COULEE, COULEES, R_FOND, LAVE as DOUVE, CHUTE, ici, rayon
from boucan_terrain import appui
from carte_terrain import MER


def chez(quoi, x, z, y=0.): return grand(*ici(quoi, x, z, y))
def dehors(x, z): return (*grand(x, z), appui(x, z))
def autour(a, r, y): return grand(*rayon(a, r), y)
def vise(x, z, y): return round(x * KX, 2), round(y * KY, 2), round(z * KZ, 2)
def pres(a, r, y): return *rayon(a, r), y       # un point autour de l'origine, pour chez


NOM = 'Mont-Boucan'
DEMI_ARENE = (224, 432)     # au-delà, tomber à l'eau est mortel ; l'île est plus large : ce rectangle tient dedans
RIVAGE = (4, 4)             # l'eau est partout : elle remplit seule la rivière, le lagon et la crique
_x, _z, _y = ici('Baobab', *pres(104, 11.6, 14.))
TREMPLINS = [               # x, z, sol, puis le point visé (x, y, z)
    (*dehors(15, 246), *vise(_x, _z, _y)),                                                        # du camp au balcon de l'arbre géant
    (*dehors(-15, 246), -33 * KX, appui(-33, 190), 190 * KZ),                                     # du camp à la route du village
    (*dehors(-3, 79), *vise(*rayon(GROTTE, 60.6), GALERIE)),                                      # du pied du volcan à sa corniche
    (*dehors(117, 6), *vise(136, 27, PLATEAU))]                                                   # du nord du massif à son plateau
BONUS = [                   # trousses de soin : x, z, sol
    chez('Village', 23.4, -20, 6.2), chez('Village', -51.5, 0, MER + 1.5 - PLACES['Village'][1]), chez('Temple', 0, 0, .07), chez('Epave', -6, 0, .25), chez('Baobab', *pres(212, 10.6, 14.)),
    autour(58, 26.4, FOND), autour(GROTTE, 46.6, GALERIE), grand(150, 27, PLATEAU), grand(132.6, 51, MER + 1.), dehors(-116, 110), dehors(62, 148), dehors(112, 218), dehors(-60, 219)]
DEPARTS = [chez('Camp', x, z)[:2] for x, z in ((-14, 108), (-7, 112), (-26, 106), (-22, 102.7), (-33, 112), (-20, 114), (20, 114), (33, 112), (22, 102.7), (26, 106), (7, 112), (14, 108))]
PORTES = [chez('Camp', x, 98)[:2] for x in (-30, 0, 30)]     # sorties du camp
PORTE = grand(9, 0, 9.8)[::2]                   # leur largeur et leur hauteur
STAND = chez('Camp', -43.4, 107.5)[:2]          # porte du stand de tir, dans la cour du camp
# Pour les modes de jeu : voir carte_regles
ZONES = [dehors(-92, 160), (0., 0., round(FOND * KY, 2))]
DRAPEAU = dehors(-3, 231)
COLIS = [*(dehors(*p) for p in ((-42, 187), (52, 200), (-52, 122), (54, 124), (-144, 98), (-132, 208), (150, 210))), grand(153.4, 44, PLATEAU)]
SOLO = [dehors(*p) for p in ((-24, 166), (60, 176), (-126, 90), (161, 198), (-136, 193), (93, 112), (-74, 92), (-141, 11), (26, 108), (74, 36), (100, 238))] + [grand(150, 52, PLATEAU)]
_a = 248.; _p = ici('Baobab', *pres(_a, 11.7, 14.))
MITRAILLEUSES = [           # x, z, sol, angle (0 : vers le nord), puis jusqu'où elle tourne de chaque côté, se lève et s'abaisse : en degrés
    (*grand(130.6, 23., PLATEAU), 90, 36, 14, 16), (*grand(*_p), 0, 40, 12, 14)]
# La lave brûle qui y met les pieds : des morceaux d'anneaux autour du volcan. Hauteur du sol, du rayon au rayon, angle du milieu, ouverture de chaque côté.
# Les quatre passages la coupent ; dehors, les deux coulées barrent la corniche : on saute par-dessus.
_arc = lambda a, b: (FOND, DOUVE[0] + .4, DOUVE[1] - .3, (a + b) / 2, (b - a) / 2 - 21.)
LAVE = [_arc(TUNNEL, BRECHE), _arc(BRECHE, TUNNEL + 180), (FOND, DOUVE[1] - .3, 36., COULEE, 5.4), *((GALERIE, 57.4, 65.4, a, 2.7) for a in COULEES)]
CRATERES = [(0., 0., FOND, R_FOND, *DOUVE, 58.)]        # x, z, hauteur du fond, rayon, les deux rayons de l'anneau de lave, et d'où sort la fumée
CHUTES = [(125.6, CHUTE[1], PLATEAU - 1.2, 122.8, MER, 2 * CHUTE[2] - 3.), (163.6, 62., 34., 161.2, PLATEAU, 7.)]     # le milieu de l'eau qui tombe : x, z, y en haut, puis x, y en bas, et sa largeur
MOUETTES = [                # les deux moitiés : centre (x, y, z), rayon, durée d'un tour (négative : dans l'autre sens), décalage
    (0, 132, 0, 120, 52, 0), (0, 138, 0, 132, 52, .06), (184, 62, 150, 70, -30, 0), (184, 68, 150, 76, -30, .45), (-190, 58, 236, 62, 28, .2), (-190, 63, 236, 56, 28, .7), (30, 78, 250, 80, -34, .3)]
