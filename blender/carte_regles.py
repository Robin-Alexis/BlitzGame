"""Les règles de Port-Boulon : ce que le jeu doit savoir en plus du décor. Rien que des nombres, en studs : x vers l'est, z vers le sud, y vers le haut.
Tout est donné pour la moitié sud, celle des Bleus ; la moitié nord, celle des Rouges, s'obtient par un demi-tour.
carte_ranger.py en tire jeu/partage/Donnees/Carte/PortBoulon.luau ; fort_regles.py est la même chose pour Fort-Fracas.

Chaque map est dessinée sur un plan serré, puis agrandie de K : de grands espaces, sans rien redessiner. Tout ce qui parle d'un lieu est
donc écrit ici avec les mesures du plan, celles de carte_ville et carte_port, et passe à la taille du jeu par « grand »."""
K = KX, KY, KZ = 1.5, 1.3, 1.5              # largeur, hauteur, longueur ; KX = KZ, pour que ce qui est tourné garde sa forme
def grand(x, z, *y): return (round(x * KX, 2), round(z * KZ, 2), *(round(h * KY, 2) for h in y))


EAU = -4.2              # niveau de la mer, en studs : le même pour toutes les maps
FOND_DE_CALE = -14.     # sur le plan
DEMI_ARENE = (132, 180)  # au-delà, tomber à l'eau est mortel
RIVAGE = (132, 180)      # où l'eau commence ; multiples de 4, la maille du terrain de Roblox
TREMPLINS = [           # x, z, sol, puis le point visé (x, y, z)
    (*grand(x, z, y), a * KX, b * KY, c * KZ) for x, z, y, a, b, c in (
        (45.6, 9.6, FOND_DE_CALE, 56.5, 0, 14.5), (57.4, 21.4, 0, 66.0, 13, 5.6), (-16.8, 81.0, 0, -29.2, 13, 53.0))]
BONUS = [grand(*p) for p in (   # trousses de soin : x, z, sol
    (71, 0, 0), (-44, 64.2, 0), (31, 78, 0), (40, 24, FOND_DE_CALE), (0, 6.6, 15), (83, 62, 10), (-83, 57, 10), (-5.8, 60.4, 0))]
DEPARTS = [grand(*p) for p in ((-32, 110), (-20, 112.5), (-9, 110), (9, 110), (20, 112.5), (32, 110))]
PORTES = [grand(*p) for p in ((-30, 98), (0, 98), (30, 98))]     # sorties de la base
PORTE = grand(9, 0, 9.8)[::2]               # leur largeur et leur hauteur
STAND = grand(-41.4, 107.5)                 # porte du stand de tir, dans la cour de la base
# Pour les modes de jeu : zones à prendre (celle de la moitié sud, puis celle du milieu), drapeau, colis, et où l'on arrive quand chacun joue pour soi
ZONES = [(-1.2, 57.2, 0), (0, 0, -18.2)]
DRAPEAU = (15.2, 124.8, 0)
COLIS = [(-66.8, 88.8, 16.9), (103.2, 28.8, 0), (-82.2, 54.2, 0), (-26.2, 92.2, 0), (105.8, 131.8, 0), (-106.2, 73.2, 0)]
SOLO = [(-1.2, 57.2, 0), (103.2, 28.8, 0), (-82.2, 54.2, 0), (-24.8, 71.2, 0), (105.8, 131.8, 0), (-106.2, 130.8, 0), (15.2, 124.8, 0), (-106.2, 73.2, 0)]
MITRAILLEUSES = []      # x, z, sol, angle (0 : vers le nord), puis jusqu'où elle tourne de chaque côté, se lève et s'abaisse : en degrés
MOUETTES = [            # les deux moitiés : centre (x, y, z), rayon, durée d'un tour (négative : dans l'autre sens), décalage
    (15, 60, 30, 64, 27, 0), (15, 64, 30, 68, 27, .5), (-45, 70, -60, 54, -24, 0), (-45, 66, -60, 60, -24, .42),
    (105, 46, 0, 56, 21, .2), (-108, 49, 45, 60, -24, .7), (0, 84, 0, 130, 52, .1), (0, 81, 0, 122, 52, .16)]


TIR = dict(z=2816, largeur=96, derriere=16, fond=-137, tapis=(-20, 4), rayon=3)   # le stand de tir, au large (à deux plaques de mer de l'arène, voir jeu/atelier/chantier/Mer) : le tireur est vers son milieu et regarde le fond


def luau(R):
    """Le module de règles d'une map ; R : carte_regles ou fort_regles."""
    v = lambda *a: 'Vector3.new(' + ', '.join(f'{round(float(q), 2) + 0:g}' for q in a) + ')'; v2 = lambda q: f'Vector2.new({q[0]}, {q[1]})'; t = lambda L, n='\t\t': ''.join(f'{n}{x},\n' for x in L); deux = lambda L: [(sg * x, y, sg * z) for sg in (1, -1) for x, z, y in L]
    table = lambda L: '{\n' + t(L) + '\t}' if L else '{}'; camp = lambda L: ''.join(f'\t\t{nom} = {{\n' + t([v(sg * x, 0, sg * z) for x, z in L], '\t\t\t') + '\t\t},\n' for nom, sg in (('Bleus', 1), ('Rouges', -1)))
    sauts = [f'{{ de = {v(sg * x, y, sg * z)}, vers = {v(sg * a, b, sg * c)} }}' for sg in (1, -1) for x, z, y, a, b, c in R.TREMPLINS]
    affuts = [f'{{ pied = {v(sg * x, y, sg * z)}, angle = {(a + (0 if sg > 0 else 180)) % 360:g}, debattement = {d:g}, haut = {h:g}, bas = {b:g} }}' for sg in (1, -1) for x, z, y, a, d, h, b in R.MITRAILLEUSES]
    (a, b), zones = R.ZONES, []; zones = [(a[0], a[2], a[1]), (b[0], b[2], b[1]), (-a[0], a[2], -a[1])]
    vols = [f'{{ centre = {v(x, y, z)}, rayon = {r:g}, tour = {d:g}, phase = {p:g} }}' for x, y, z, r, d, p in R.MOUETTES]
    return ('--!strict\n-- Écrit par blender/carte_ranger.py à partir de blender/' + R.__name__ + '.py : ne pas modifier ici.\n-- En studs, au niveau du sol : x vers l\'est, z vers le sud. Les Bleus sont au sud, les Rouges au nord.\n\nreturn table.freeze({\n'
        f'\tEAU = {R.EAU},\n\tDEMI_ARENE = {v2(R.DEMI_ARENE)}, -- au-delà, tomber à l\'eau est mortel\n\tRIVAGE = {v2(R.RIVAGE)}, -- où l\'eau commence\n\tDEPARTS = {{\n{camp(R.DEPARTS)}\t}},\n\tPORTES = {{ -- sorties des bases\n{camp(R.PORTES)}\t}},\n\tPORTE = {v2(R.PORTE)}, -- leur largeur et leur hauteur\n'
        f'\tSTAND = {{ -- portes du stand de tir, dans la cour des bases\n\t\tBleus = {v(R.STAND[0], 0, R.STAND[1])},\n\t\tRouges = {v(-R.STAND[0], 0, -R.STAND[1])},\n\t}},\n\tSTAND_DE_TIR = {{ -- au large ; DERRIERE et FOND sont comptés depuis ORIGINE, où se tient le tireur\n\t\tORIGINE = {v(0, 0, TIR["z"])},\n\t\tLARGEUR = {TIR["largeur"]},\n\t\tDERRIERE = {TIR["derriere"]},\n\t\tFOND = {TIR["fond"]},\n\t\tTAPIS = {v(TIR["tapis"][0], 0, TIR["tapis"][1])},\n\t\tRAYON_TAPIS = {TIR["rayon"]},\n\t}},\n'
        f'\tZONES = {{ -- A, B et C\n{t([v(*p) for p in zones])}\t}},\n\tDRAPEAUX = {{\n\t\tBleus = {v(R.DRAPEAU[0], R.DRAPEAU[2], R.DRAPEAU[1])},\n\t\tRouges = {v(-R.DRAPEAU[0], R.DRAPEAU[2], -R.DRAPEAU[1])},\n\t}},\n'
        f'\tCOLIS = {table([v(*p) for p in deux(R.COLIS)])},\n\tSOLO = {table([v(*p) for p in deux(R.SOLO)])}, -- où l\'on arrive quand chacun joue pour soi\n'
        f'\tTROUSSES = {table([v(*p) for p in deux(R.BONUS)])},\n\tTREMPLINS = {table(sauts)},\n\tMITRAILLEUSES = {table(affuts)}, -- 0° : vers le nord ; débattement de chaque côté, vers le haut et vers le bas\n\tMOUETTES = {table(vols)},\n}})\n')
