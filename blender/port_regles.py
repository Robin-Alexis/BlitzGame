"""Les règles de Port-Boulon (voir carte_regles) : rien que des points et des nombres, pour la moitié sud, celle des Bleus.

Tout est écrit avec les mesures du plan, puis passe en studs. « chez » : près d'un bâtiment, qu'il suit quand on le déplace (voir port_plan)."""
from carte_regles import EAU, TIR, KX, KY, KZ, grand
from port_plan import FOND, H_ESTACADE, H_JARDIN, H_KIOSQUE, HAUT, MITRAILLE, PLACE, ici


def chez(quoi, x, z, y=0.): return grand(*ici(quoi, x, z, y))
def vise(x, z, y): return x * KX, y * KY, z * KZ


DEMI_ARENE = (192, 416)     # au-delà, tomber à l'eau est mortel : le bassin, la plage et la cale de lancement sont en dehors, la cale sèche dedans
RIVAGE = (192, 416)         # où l'eau commence ; multiples de 4 (voir jeu/serveur/Mer)
TREMPLINS = [               # x, z, sol, puis le point visé (x, y, z)
    (*grand(-52, 240, 0), *vise(-105, 207, 0)), (*grand(52, 240, 0), *vise(105, 190, 0)),       # de la base au port de pêche et au chantier
    (*grand(-48, 8, FOND), *vise(-50, 52, 0)),                                                  # du fond de la cale au quai
    (*chez('Phare', 57.4, 21.4), *vise(*ici('Phare', 66, 5.6, 13))),                            # du quai à la terrasse du phare
    (*chez('Halle', -11.6, 74), *vise(*ici('Halle', -29.2, 53, 13)))]                           # de la ville haute au toit de la halle
BONUS = [                   # trousses de soin : x, z, sol
    chez('Phare', 71, 0), chez('Halle', -44, 64.2), chez('Hangar', 31, 78), chez('Hangar', 31, 60, 9.5), grand(0, 6.6, 15), chez('RempartEst', 83, 62, 10), chez('Cafe', -5.8, 60.4),
    grand(-65.4, 119.6, 0), grand(58, 119.6, 0), grand(-122, 181, H_ESTACADE + .16), grand(56, 9, FOND), grand(-165, 104, 0), grand(-99.3, 253, 0), grand(137.9, 253, 0), grand(-70, 64.5, HAUT), grand(134.6, 90.4, 0)]
DEPARTS = [chez('Base', x, z)[:2] for x, z in ((-7, 110), (7, 110), (-17, 112), (17, 112), (-26.5, 113), (26.5, 113), (-33, 110), (33, 110), (-5.5, 116), (5.5, 116), (-30, 104), (30, 104))]     # d'où l'on voit bien une porte : ni le long du mur, ni derrière un palmier
PORTES = [chez('Base', x, 98)[:2] for x in (-30, 0, 30)]     # sorties de la base
PORTE = grand(9, 0, 9.8)[::2]                   # leur largeur et leur hauteur
STAND = chez('Base', -41.4, 107.5)[:2]          # porte du stand de tir, dans la cour de la base
# Pour les modes de jeu : zones à prendre (celle de la moitié sud, puis celle du milieu), drapeau, colis, et où l'on arrive quand chacun joue pour soi
ZONES = [grand(*PLACE, HAUT + H_KIOSQUE), grand(0, 0, FOND)]
DRAPEAU = grand(22, 235, 0)
COLIS = [grand(*p) for p in ((-92, 96, 0), (50, 76, 0), (5, 173, HAUT), (-145, 226, H_JARDIN[0]), (100, 214, 0), (123, 106, 0), (0, 74, 0), (-122, 28, 0))]
SOLO = [grand(*p) for p in ((-120, 40, 0), (123.5, 28, 0), (-44, 100, 0), (62, 100, 0), (-121, 138, 0), (98, 138, 0), (-26, 174, HAUT), (62, 174, HAUT), (-110, 226, 0), (128, 245.4, 0), (18, 231, 0), (58, 40, 0))]
MITRAILLEUSES = [(*grand(sum(MITRAILLE) / 2, 62.7, HAUT), 0, 40, 12, 16)]        # sur le toit de l'entrepôt, face à la cale : x, z, sol, angle (0 : vers le nord), puis jusqu'où elle tourne de chaque côté, se lève et s'abaisse : en degrés
MOUETTES = [                # les deux moitiés : centre (x, y, z), rayon, durée d'un tour (négative : dans l'autre sens), décalage
    (15, 76, 45, 84, 31, 0), (15, 81, 45, 90, 31, .5), (-60, 86, -110, 72, -28, 0), (-60, 81, -110, 80, -28, .42),
    (222, 64, 0, 58, 22, .2), (-222, 68, 40, 66, -26, .7), (0, 112, 0, 190, 64, .1), (0, 109, 0, 180, 64, .16)]
