"""Ce que les sept classes partagent : couleurs des deux équipes, camouflages, et les morceaux d'uniforme (pantalon, chemise, brodequins, ceinturon).
Chaque classe est décrite dans son fichier, personnages_<classe>.py : un vrai corps (humain_corps.py), son visage (humain_visage.py), de vrais habits, et notre matériel
par-dessus (humain_equipement.py)."""
from humain_equipement import *
from humain_visage import Barbe_, Coupe, SOURIRE, bouc, commun, corpulence

COMMUN = {
    'acier': '475A50', 'eclat': 'C3D0C0', 'metal': 'A9B3B4', 'boucle': 'A9B3B4', 'laiton': 'D2A040', 'cuivre': 'B5683C', 'verre': '8FB3B8', 'ambre': 'F2B23C',
    'cuir': '65321D', 'cuir_noir': '46281B', 'doublure': '4A2F1F', 'botte': '62351F', 'lacet': '33231A', 'gomme': '2E2620', 'bois': 'BC7F42', 'noir': '26292E', 'tuyau': '2B2F36',
    'toile': 'A79C63', 'toile_noire': '7C7343', 'coyote': '9A7F55', 'coyote_noir': '6E5838', 'olive': '676B48', 'olive_noir': '474B34', 'terre': '6B5136', 'sable': 'A8966A', 'nuit': '33363B',
    'kaki': '978250', 'guetre': '7D7A4B', 'fil': 'EAD9A6', 'sac': '9C8D4E', 'laine': '4C5140', 'laine_noire': '38465A', 'grenade': '4E5B3C', 'radio': '3C4640', 'blanc': 'EFEADC'}
BLEU = {'equipe': '2F7DE8', 'veste': '3C679F', 'veste_noire': '2A4870', 'veste_claire': '6E93BE', 'foulard': '1C62D2', 'gilet': '2F5FA8', 'gilet_noir': '21447C', 'bandana': '2566D2'}
ROUGE = {'equipe': 'DE352E', 'veste': 'A03E2E', 'veste_noire': '702A20', 'veste_claire': 'C2715A', 'foulard': 'D3222A', 'gilet': 'A8322B', 'gilet_noir': '78231E', 'bandana': 'CF2A2A'}


def palettes(**c):
    """Les couleurs des deux équipes ; c = couleurs propres à la classe."""
    return {'Bleus': {**COMMUN, **BLEU, **c}, 'Rouges': {**COMMUN, **ROUGE, **c}}


CAMO_HAUT = camo('veste', 'veste_noire', 'veste_claire', 'olive_noir')      # la veste : la couleur de l'équipe
CAMO_BAS = camo('sable', 'olive', 'terre', 'nuit', g=20)
CAMO_CASQUE = camo('olive', 'sable', 'terre', 'nuit', g=60)
CAMO_SOMBRE = camo('gris', 'gris_noir', 'gris_clair', 'nuit', g=40)

# Une sangle en travers du torse : un point de son plan, et sa direction. BIAIS descend sur la hanche, HAUT s'arrête au-dessus de la ceinture ; le 2 part de l'autre épaule.
BIAIS, BIAIS2 = ((0, .86, 0), (.871, .492, 0)), ((0, .86, 0), (-.871, .492, 0))
HAUT, HAUT2 = ((0, .95, 0), (.829, .559, 0)), ((0, .95, 0), (-.829, .559, 0))


def JAMBES(u, v): return (u > .355) & (u < .715)                             # la part de l'image de l'uniforme qui habille les jambes
def CHEMISE(u, v): return ~JAMBES(u, v) & ~(((v > .69) & (u < .31)) | ((u > .71) & (v > .79)))
def morceau(n): return lambda bas, haut, k: k == n                           # un morceau d'habit, reconnu à son nombre de faces


def pantalon(c, H): return Habit(c, 'male_casualsuit01', image=JAMBES, retouche=bas_rentre(c, H), garde=sous(H))      # rentré dans des bottes hautes jusqu'à H
def chemise(c, M_): return Habit(c, 'male_casualsuit01', image=CHEMISE, garde=manche_a(c, M_))                       # manches roulées à M_ (0 épaule, 1 coude, 2 poignet)
def cargo(J, couleur, gros=1.): return poche(J, .5, -.98, (.135 * gros, .155 * gros, .042), depuis=(.34, -.98, 0), vers_=(1, 0, .05), couleur=couleur, droit=.7, sort=.5, sale=.4)


def brodequins(c):
    b = Brodequin(c.O, long=.80, large=.84, tige=.20, tourne=-7.); return [Piece('botte', b.cuir, b.peindre, .022, double=True, coupe=0, place=1.1, corps=True), Piece('semelle', b.semelle, b.peindre_semelle, .022, double=True, place=.7, detail=.7, coupe=1, corps=True)]


def ceinturon(T, Y, couleur='toile', demi=(.078, .108, .052), **k):
    """La ceinture et ses quatre cartouchières."""
    G = T.grossi(.034); toile_ = 'toile' if couleur.startswith('cuir') else couleur
    return [*ceinture(T, Y, couleur=couleur, trous=couleur.startswith('cuir'), **k), *[poche(G, x, Y - .01, demi, depuis=(0, Y - .01, 0), vers_=(np.sin(a), 0, -np.cos(a)), couleur=toile_, droit=.9, sort=.80) for x, a in ((.2, .46), (.4, .98))]]
