"""Les règles communes aux maps, et comment elles s'écrivent pour le jeu. Rien que des nombres, en studs : x vers l'est, z vers le sud, y vers le haut.
port_regles.py et fort_regles.py donnent celles de chaque map, pour la moitié sud, celle des Bleus ; la moitié nord, celle des Rouges, s'obtient
par un demi-tour. carte_ranger.py en tire jeu/partage/Donnees/Carte/<Map>.luau.

Chaque map est dessinée sur un plan serré, puis agrandie de K : de grands espaces, sans rien redessiner. Tout ce qui parle d'un lieu est donc
écrit avec les mesures du plan, et passe à la taille du jeu par « grand »."""
K = KX, KY, KZ = 1.5, 1.3, 1.5              # largeur, hauteur, longueur ; KX = KZ, pour que ce qui est tourné garde sa forme
def grand(x, z, *y): return (round(x * KX, 2), round(z * KZ, 2), *(round(h * KY, 2) for h in y))


EAU = -4.2              # niveau de la mer, en studs : le même pour toutes les maps
TIR = dict(z=2816, largeur=96, derriere=16, fond=-137, tapis=(-20, 4), rayon=3)   # le stand de tir, au large (à deux plaques de mer de l'arène, voir jeu/atelier/chantier/Mer) : le tireur est vers son milieu et regarde le fond


def luau(R):
    """Le module de règles d'une map ; R : port_regles ou fort_regles."""
    v = lambda *a: 'Vector3.new(' + ', '.join(f'{round(float(q), 2) + 0:g}' for q in a) + ')'; v2 = lambda q: f'Vector2.new({q[0]}, {q[1]})'; t = lambda L, n='\t\t': ''.join(f'{n}{x},\n' for x in L); deux = lambda L: [(sg * x, y, sg * z) for sg in (1, -1) for x, z, y in L]
    table = lambda L: '{\n' + t(L) + '\t}' if L else '{}'; camp = lambda L: ''.join(f'\t\t{nom} = {{\n' + t([v(sg * x, 0, sg * z) for x, z in L], '\t\t\t') + '\t\t},\n' for nom, sg in (('Bleus', 1), ('Rouges', -1)))
    sauts = [f'{{ de = {v(sg * x, y, sg * z)}, vers = {v(sg * a, b, sg * c)} }}' for sg in (1, -1) for x, z, y, a, b, c in R.TREMPLINS]
    affuts = [f'{{ pied = {v(sg * x, y, sg * z)}, angle = {(a + (0 if sg > 0 else 180)) % 360:g}, debattement = {d:g}, haut = {h:g}, bas = {b:g} }}' for sg in (1, -1) for x, z, y, a, d, h, b in R.MITRAILLEUSES]
    (a, b), zones = R.ZONES, []; zones = [(a[0], a[2], a[1]), (b[0], b[2], b[1]), (-a[0], a[2], -a[1])]
    lave = [f'{{ centre = {v(0, y * KY, 0)}, pres = {a * KX:g}, loin = {b * KX:g}, angle = {(c + q) % 360:g}, ouverture = {d:g} }}' for q in (0, 180) for y, a, b, c, d in getattr(R, 'LAVE', ())]
    crateres = [f'{{ fond = {v(x * KX, y * KY, z * KZ)}, rayon = {r * KX:g}, douve = Vector2.new({p * KX:g}, {q * KX:g}), gueule = {h * KY:g} }}' for x, z, y, r, p, q, h in getattr(R, 'CRATERES', ())]
    chutes = [f'{{ haut = {v(sg * x * KX, y * KY, sg * z * KZ)}, bas = {v(sg * a * KX, b * KY, sg * z * KZ)}, largeur = {l * KZ:g} }}' for sg in (1, -1) for x, z, y, a, b, l in getattr(R, 'CHUTES', ())]
    vols = [f'{{ centre = {v(x, y, z)}, rayon = {r:g}, tour = {d:g}, phase = {p:g} }}' for x, y, z, r, d, p in R.MOUETTES]
    return ('--!strict\n-- Écrit par blender/carte_ranger.py à partir de blender/' + R.__name__ + '.py : ne pas modifier ici.\n-- En studs, au niveau du sol : x vers l\'est, z vers le sud. Les Bleus sont au sud, les Rouges au nord.\n\nreturn table.freeze({\n'
        f'\tEAU = {R.EAU},\n\tDEMI_ARENE = {v2(R.DEMI_ARENE)}, -- au-delà, tomber à l\'eau est mortel\n\tRIVAGE = {v2(R.RIVAGE)}, -- où l\'eau commence\n\tDEPARTS = {{\n{camp(R.DEPARTS)}\t}},\n\tPORTES = {{ -- sorties des bases\n{camp(R.PORTES)}\t}},\n\tPORTE = {v2(R.PORTE)}, -- leur largeur et leur hauteur\n'
        f'\tSTAND = {{ -- portes du stand de tir, dans la cour des bases\n\t\tBleus = {v(R.STAND[0], 0, R.STAND[1])},\n\t\tRouges = {v(-R.STAND[0], 0, -R.STAND[1])},\n\t}},\n\tSTAND_DE_TIR = {{ -- au large ; DERRIERE et FOND sont comptés depuis ORIGINE, où se tient le tireur\n\t\tORIGINE = {v(0, 0, TIR["z"])},\n\t\tLARGEUR = {TIR["largeur"]},\n\t\tDERRIERE = {TIR["derriere"]},\n\t\tFOND = {TIR["fond"]},\n\t\tTAPIS = {v(TIR["tapis"][0], 0, TIR["tapis"][1])},\n\t\tRAYON_TAPIS = {TIR["rayon"]},\n\t}},\n'
        f'\tZONES = {{ -- A, B et C\n{t([v(*p) for p in zones])}\t}},\n\tDRAPEAUX = {{\n\t\tBleus = {v(R.DRAPEAU[0], R.DRAPEAU[2], R.DRAPEAU[1])},\n\t\tRouges = {v(-R.DRAPEAU[0], R.DRAPEAU[2], -R.DRAPEAU[1])},\n\t}},\n'
        f'\tCOLIS = {table([v(*p) for p in deux(R.COLIS)])},\n\tSOLO = {table([v(*p) for p in deux(R.SOLO)])}, -- où l\'on arrive quand chacun joue pour soi\n'
        f'\tTROUSSES = {table([v(*p) for p in deux(R.BONUS)])},\n\tTREMPLINS = {table(sauts)},\n\tMITRAILLEUSES = {table(affuts)}, -- 0° : vers le nord ; débattement de chaque côté, vers le haut et vers le bas\n\tMOUETTES = {table(vols)},\n'
        f'\tLAVE = {table(lave)}, -- des morceaux d\'anneaux : entre deux rayons, et de chaque côté d\'un angle, 0° vers l\'est et 90° vers le sud\n\tCRATERES = {table(crateres)},\n\tCHUTES = {table(chutes)}, -- l\'eau qui tombe\n}})\n')
