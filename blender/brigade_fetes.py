"""Les 5 armes de fête : la table, la forêt et le Nouvel An, à notre façon (les fusils d'hiver sont avec les snipers)."""
from brigade_base import *

ROUGE, CREME, BLANC, OR = lambda: P('C8382E'), lambda: P('F6ECD8'), lambda: P('F5F2EC'), lambda: M('F2B53A')
HETRE, CHOCO = lambda: B('C98B4E'), lambda: P('4E2C1A')
DRAGEES = ['E8505B', 'F9C74F', '6FBF73', '5AA9E6', 'B57EDC']
AMPOULES = ['FF3B30', 'FFC531', '35D05A', '3FA9FF']


def pointe(c, L, r, vers, mat, n=6, **k):
    """Pointe à facettes orientée (écaille, épine, glaçon)."""
    o = tour([(-.12 * L, 0), (0, r * .8), (.5 * L, r), (L, 0)], mat, (0, 0, 0), 'Z', n, rond=0, lisse=12, **k)
    o.data.transform(Matrix.Translation(c) @ Vector((0, 0, 1)).rotation_difference(Vector(vers).normalized()).to_matrix().to_4x4())
    return o


def orienter(objs, c, vers, repos=(0, 0, 1)):
    """Tourne des formes dessinées à l'origine vers une direction, puis les place."""
    return deplacer(objs, Matrix.Translation(c) @ Vector(repos).rotation_difference(Vector(vers).normalized()).to_matrix().to_4x4())


def coeur(y, z, t, n=20):
    """Contour d'un cœur dans le plan de profil."""
    r = []
    for i in range(n): a = 2 * pi * i / n; r.append((y + t * .0588 * 16 * sin(a) ** 3, z + t * .0588 * (13 * cos(a) - 5 * cos(2 * a) - 2 * cos(3 * a) - cos(4 * a) + 2)))
    return r


@arme('PainDEpices', viseur=1.81, bouche=(0, 3.34, .86), position=(.88, -1.45, -2.0), gauche=sous(1.62, .38), recharge='fioles', pivots={'Chargeur': (0, .3, 1.24), 'Culasse': (.2, -.72, 1.0)})
def pain_d_epices():  # la pâtissière : caisse en pain d'épices glacé, canon en gaufrette trempée, trois papillotes, crosse en rouleau à pâtisserie
    EP, N, CH, W = matiere('epices', 'A5622F'), BLANC(), CHOCO(), HETRE(); z = .86
    profil([(-.82, .6), (-.66, .44), (1.02, .44), (1.14, .56), (1.14, 1.02), (.98, 1.18), (-.66, 1.18), (-.82, 1.02)], .52, EP, chanfrein=.1, rond=.035)
    for s in (-1, 1):  # glaçage en vagues, fenêtre de sucre, dragées, cœur
        for h, e in ((1.06, 1), (.56, -1)): cable([(s * .262, -.7 + i * .072, h + .032 * e * (1 if i % 2 else -1)) for i in range(24)], .026, N, 2, n=2)
        axe_x(s * .245, s * .275, .165, CRISTAL('F7A82C'), .06, .82, 24); tore((s * .268, .06, .82), .172, .03, N, 'X', 26, 6); boite((s * .28, .06, .82), (.024, .32, .035), N, .008); boite((s * .282, .06, .82), (.024, .035, .32), N, .008)
        profil(coeur(.72, .82, .17), .05, P('D8434B'), x=s * .268, chanfrein=0, rond=.012); [boule((s * .262, y, h), .062, P(DRAGEES[k]), (.7, 1, 1), 12) for k, (y, h) in enumerate(((-.5, .9), (-.36, .72), (.4, .72), (.42, .94), (1.0, .82)))]
    # canon : gaufrette roulée, chocolat, vermicelles
    tour([(1.08, .2), (2.9, .2)], matiere('gaufrette', 'DFA75C'), (0, 0, z), 'Y', 28, rond=0); tore((0, 1.15, z), .215, .055, N, 'Y', 26, 8)
    tour([(2.6, .206), (2.66, .24), (3.34, .245), (3.42, .21), (3.42, .135), (3.05, .125), (3.05, 0)], CH, (0, 0, z), 'Y', 28, rond=.012)
    for i in range(9): a = 2 * pi * i / 9 + .2; L = .1 + .09 * ((i * 5) % 4) / 3; boule((.212 * cos(a), 2.62, z + .212 * sin(a)), .062, CH, (.62 if abs(cos(a)) > .7 else 1, L / .062, .62 if abs(sin(a)) > .7 else 1), 10)
    for i in range(16): a = 2.4 * i; y = 2.76 + .036 * i; o = boite((0, 0, 0), (.03, .1, .03), P(DRAGEES[i % 5]), .01); o.data.transform(Matrix.Rotation(a, 4, 'Y') @ Matrix.Translation((0, y, .245)) @ Matrix.Rotation(1.3 * i, 4, 'Z')); o.data.transform(Matrix.Translation((0, 0, z)))
    # bâtons de cannelle sous la main gauche, ficelle de cuisine
    C = B('8A4A25')
    for x, h, y0 in ((-.1, .52, 1.06), (.1, .52, 1.0), (0, .37, 1.08)): cyl(y0, 2.24 - abs(x), .095, C, x=x, z=h, n=14); tour([(2.235 - abs(x), 0), (2.235 - abs(x), .055), (2.25 - abs(x), .055), (2.25 - abs(x), 0)], FOND(), (x, 0, h), 'Y', 10, rond=0)
    for y in (1.2, 2.02, 2.08): cable([(.215 * cos(a), y, .47 + .2 * sin(a)) for a in (2 * pi * i / 10 for i in range(10))], .02, P('D8434B'), 3, True, n=2)
    for s in (-1, 1): cable([(-.2, 2.05, .5), (-.28, 2.05 + s * .1, .56), (-.3, 2.05 + s * .2, .46), (-.24, 2.05 + s * .1, .42), (-.2, 2.05, .48)], .02, P('D8434B'), 3, n=2)
    # papillotes en travers, sous leur baguette dorée
    boite((0, .3, 1.2), (.4, 1.4, .09), CH, .03)
    with piece('Chargeur'):
        for y, m in ((-.14, M('F2B53A')), (.3, M('A34BB8')), (.74, M('2FA36B'))):
            tour([(-.2, 0), (-.2, .05), (-.16, .125), (-.07, .165), (.07, .165), (.16, .125), (.2, .05), (.2, 0)], m, (0, y, 1.41), 'X', 12, rond=0, lisse=25); bague(-.05, .05, .15, .176, N, axe='X', c=(0, y, 1.41), n=12, rond=.004)
            for s in (-1, 1):
                q = nouvelles(lambda: [pointe((.02 * cos(a), .02 * sin(a), 0), .27, .06, (.62 * cos(a), .62 * sin(a), 1), m, 5) for a in (2 * pi * i / 7 for i in range(7))]); orienter(q, (s * .17, y, 1.41), (s, 0, 0)); tore((s * .2, y, 1.41), .045, .022, OR(), 'X', 12, 6)
        boite((0, .3, 1.6), (.075, 1.12, .05), OR(), .015); [boite((0, y, 1.565), (.05, .07, .06), OR(), .01) for y in (-.14, .3, .74)]
    # rouleau à pâtisserie, tirette bonbon
    def rouleau():
        tour([(-2.62, 0), (-2.62, .055), (-2.58, .09), (-2.4, .1), (-2.26, .07), (-2.2, .075), (-2.2, 0)], W, (0, 0, z - .02), 'Y', 18, rond=.01); tour([(-2.22, .15), (-2.17, .205), (-1.14, .205), (-1.09, .15)], W, (0, 0, z - .02), 'Y', 28, rond=.012); tour([(-1.12, .07), (-.98, .07), (-.92, .1), (-.76, .11)], W, (0, 0, z - .02), 'Y', 18, rond=.01)
        for y in (-1.3, -2.02): bague(y - .025, y + .025, .19, .213, P('D8434B'), z=z - .02, n=28, rond=0)
    tourner(nouvelles(rouleau), (0, -.8, z), 'X', 8)
    with piece('Culasse'): cyl(-1.0, -.7, .05, OR(), x=.2, z=1.0, n=10); boule((.2, -1.04, 1.0), .1, P(DRAGEES[3]), seg=16)
    # visée : dragée sur pique, deux points de glaçage ; poignée en tablette de chocolat
    tige((0, 3.02, 1.06), (0, 3.02, 1.75), .018, W, 6); boule((0, 3.02, 1.774), .036, P('E8505B'), seg=12); tige((0, -.56, 1.14), (0, -.56, 1.5), .03, W, 6); cotes(lambda s: boule((s * .125, -.56, 1.67), .042, N, seg=10)); cable([(-.125, -.56, 1.67), (-.1, -.56, 1.54), (0, -.56, 1.485), (.1, -.56, 1.54), (.125, -.56, 1.67)], .022, N, 3)
    poignee_pistolet(CH, OR(), P('E8505B'), garde_z=.4, stries=0)
    for s in (-1, 1):
        for i in range(4):
            for j in (-1, 1): zc = .22 - .19 * i; boite((s * .163, -.25 * (.46 - zc) / 1.08 - .035 + j * .085, zc), (.05, .15, .165), P('5F3821'), .02, (13, 0, 0))


def pomme_de_pin(x, y0, L, r, z, mat, clair, tour_=0):
    """Pomme de pin couchée, écailles en rangs décalés."""
    tour([(y0, 0), (y0 + .03, r * .6), (y0 + L * .4, r * .72), (y0 + L * .92, r * .25), (y0 + L, 0)], mat, (x, 0, z), 'Y', 10, rond=0, lisse=60)
    for i in range(5):
        t = i / 4; q = r * (1 - .72 * t ** 1.5); n = 8 if i < 3 else 6; y = y0 + .04 + L * .72 * t
        for k in range(n): a = tour_ + 2 * pi * (k + .5 * (i % 2)) / n; o = boule((0, 0, 0), .3 * q + .028, clair if (i + k) % 3 == 0 else mat, (1.15, .85, .42), 6); o.data.transform(Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, 'Y') @ Matrix.Translation((0, 0, q * .82)) @ Matrix.Rotation(radians(28), 4, 'X'))


@arme('GrandCerf', viseur=1.56, bouche=(0, 2.3, 1.06), position=(.62, -1.42, -1.95), gauche=sous(.98, .44), recharge='arbalete',
      pivots={'BrasG': (-.12, 2.02, .96), 'BrasD': (.12, 2.02, .96), 'CordeG': (-1.62, 1.02, .86), 'CordeD': (1.62, 1.02, .86), 'Chargeur': (0, 1.2, 1.04)})
def grand_cerf():  # trophée de chasse : la corde est tendue entre les bois du cerf, deux pommes de pin en guise de carreaux
    F, F2, F3, E, W, W2, K, L = matiere('pelage', '9A5F34'), matiere('pelage', 'EAD9BC'), matiere('pelage', 'B9986A'), P('EBDCBD'), BOIS(), NOYER(), NOIR(), LAITON()
    # fût, gorge de cuir, crosse à coussin de poils et petite queue
    loft([(-.72, .7, .42, .34), (0, .7, .42, .34), (1.0, .7, .38, .34), (1.64, .68, .34, .34)], W, expo=3.4); boite((0, .45, .915), (.17, 2.2, .05), CUIR('6B3F22'), .012); cotes(lambda s: boite((s * .15, .5, .905), (.05, 2.0, .07), W2, .015))
    boyau([(-.62, .68, .38, .3), (-1.0, .6, .34, .28), (-1.5, .52, .54, .32), (-2.04, .46, .78, .35)], W); boyau([(-2.0, .46, .84, .42), (-2.16, .455, .84, .42)], F3, arrondi=.05, expo=2.4)
    boyau([(-2.04, .2, .14, .14), (-2.26, .1, .24, .2), (-2.42, -.1, .2, .15), (-2.48, -.28, .06, .05)], F3, expo=2, n=12)  # la queue retombe : dressée, elle entrait dans l'image des écrans larges
    # écusson de bois
    def ecusson(t, e, m): return profil([(-.48 * t, .4 + .46 * t), (-.24 * t, .4 + .49 * t), (0, .4 + .44 * t), (.24 * t, .4 + .49 * t), (.48 * t, .4 + .46 * t), (.5 * t, .4 + .12 * t), (.42 * t, .4 - .22 * t), (.24 * t, .4 - .46 * t), (0, .4 - .62 * t), (-.24 * t, .4 - .46 * t), (-.42 * t, .4 - .22 * t), (-.5 * t, .4 + .12 * t)], e, m, chanfrein=.03, rond=.012)
    deplacer([ecusson(1, .1, W2)], Matrix.Translation((0, 1.64, 0)) @ Matrix.Rotation(pi / 2, 4, 'Z')); deplacer([ecusson(.82, .1, W)], Matrix.Translation((0, 1.672, 0)) @ Matrix.Rotation(pi / 2, 4, 'Z')); boite((0, 1.588, .14), (.32, .038, .14), L, .01); cotes(lambda s: vis((s * .13, 1.57, .14), .022, K, 'Y', -1))
    # encolure, écharpe, tête
    boyau([(1.66, .4, .6, .46), (1.88, .5, .54, .42), (2.04, .68, .44, .36), (2.14, .8, .3, .3)], F, n=22, expo=2.2)
    T = matiere('tricot', '2F7D55'); boyau([(1.74, .43, .68, .56), (1.9, .52, .64, .54)], T, n=22, expo=2.2, sub=2); boyau([(1.86, .36, .17, .07), (1.92, .1, .2, .08), (1.86, -.2, .2, .07), (1.88, -.34, .21, .06)], T, x=-.29, n=12, arrondi=.01); boule((-.28, 1.86, .4), .11, T, (.8, 1, 1), 12)
    loft([(1.92, .76, .3, .3), (2.06, .78, .42, .4), (2.28, .76, .42, .38), (2.52, .69, .3, .28), (2.76, .645, .22, .22)], F, n=22, expo=2.2); loft([(2.56, .655, .235, .25), (2.76, .645, .27, .27), (2.88, .635, .22, .22)], F2, n=20, expo=2.2); boule((0, 2.9, .7), .075, FOND(), (1.25, .8, .85), 14)
    cable([(-.1, 2.84, .575), (0, 2.885, .55), (.1, 2.84, .575)], .013, P('5B3420'), 3, n=1)
    for s in (-1, 1):  # yeux étonnés, sourcils, oreilles
        boule((s * .178, 2.24, .87), .085, P('F5F2EC'), (.75, 1, 1.1), 14); boule((s * .235, 2.265, .872), .048, FOND(), (.45, 1, 1.15), 12); boule((s * .254, 2.285, .895), .014, P('F5F2EC'), seg=6); boyau([(2.12, .96, .04, .08), (2.24, .995, .05, .09), (2.35, .965, .035, .07)], P('5B3420'), x=s * .17, n=8, arrondi=.008)
        o = tour([(-.04, .03), (.04, .085), (.18, .105), (.32, .06), (.4, 0)], F, (0, 0, 0), 'Z', 12, rond=0, lisse=70); q = tour([(.05, .04), (.17, .07), (.32, .02), (.33, 0)], matiere('pelage', 'E6B79E'), (0, 0, 0), 'Z', 10, rond=0, lisse=70)
        o.data.transform(Matrix.Diagonal((1, .5, 1, 1))); q.data.transform(Matrix.Translation((0, -.035, 0)) @ Matrix.Diagonal((1, .5, 1, 1))); deplacer([o, q], Matrix.Translation((s * .17, 2.02, .87)) @ Vector((0, 0, 1)).rotation_difference(Vector((s * .92, -.12, .12)).normalized()).to_matrix().to_4x4())
    boule((0, 1.98, .16), .1, L, seg=16); boite((0, 1.98, .1), (.21, .03, .02), FOND(), .004); axe_z(.24, .31, .03, L, 0, 1.97, 8)
    # bois : maître andouiller et trois cors de chaque côté, corde
    for s, n in ((-1, 'G'), (1, 'D')):
        with piece('Bras' + n):
            m = [(s * .12, 2.02, .92), (s * .3, 2.0, 1.12), (s * .78, 1.84, 1.18), (s * 1.24, 1.52, 1.06), (s * 1.5, 1.22, .93), (s * 1.62, 1.02, .86)]; cable(m, .088, E, 6, rayons=[1.15, 1.2, 1.05, .9, .72, .5]); tore((s * .125, 2.02, .965), .085, .035, B('8A5A34'), 'Z', 14, 6)
            for a, b, c, r in (((.42, 1.98, 1.14), (.44, 2.14, 1.34), (.4, 2.2, 1.6), .07), ((.86, 1.8, 1.15), (.98, 1.98, 1.36), (.98, 2.04, 1.64), .064), ((1.28, 1.48, 1.03), (1.5, 1.6, 1.2), (1.56, 1.62, 1.46), .054)): cable([(s * a[0], *a[1:]), (s * b[0], *b[1:]), (s * c[0], *c[1:])], r, E, 5, rayons=[1.05, .85, .2])
            tige((s * 1.0, 1.7, 1.1), (s * 1.0, 1.7, .9), .012, K, 6); boule((s * 1.0, 1.7, .85), .07, L, seg=12); boule((s * 1.62, 1.02, .86), .062, L, seg=12)
        with piece('Corde' + n): tige((s * 1.62, 1.02, .86), (0, .12, 1.0), .024, P('F0E2C0'))
    # noix, œilleton, guidon
    axe_x(-.11, .11, .1, L, .1, .94, 16); boite((0, -.24, 1.0), (.2, .18, .16), K, .03); boite((0, -.24, 1.23), (.05, .06, .35), K, .012); tore((0, -.24, 1.56), .15, .02, K, 'Y', 32, 8); tige((0, 1.62, .84), (0, 1.62, 1.51), .016, L, 8); boule((0, 1.62, 1.532), .028, P('E8505B'), seg=10)
    with piece('Chargeur'):
        for s in (-1, 1):
            x = s * .13; cyl(.3, 1.2, .026, HETRE(), x=x, z=1.04, n=8); pomme_de_pin(x, 1.12, .52, .135, 1.05, B('7A4526'), B('A9713F'), .12 + .2 * s)
            for i in range(3): a = 2 * pi * i / 3 + pi / 2; o = boite((0, .42, .07), (.012, .26, .1), P('2F7D55') if i else E, .004); o.data.transform(Matrix.Translation((x, 0, 1.04)) @ Matrix.Rotation(a, 4, 'Y'))
        boite((0, .86, 1.05), (.34, .06, .05), CUIR('6B3F22'), .012)
    poignee_pistolet(W2, K, P('E8505B'), garde_z=.51, plaquettes=W)


@arme('ChaudLesMarrons', viseur=2.05, bouche=(0, 2.7, 1.08), position=(1.1, -1.95, -2.4), gauche=sous(1.42, .64, -.05), recharge='boule', pivots={'Chargeur': (0, 1.95, 1.08), 'Culasse': (0, -.98, 1.08)})
def chaud_les_marrons():  # le poêle du marchand de marrons : chaudière en fonte, petite cheminée, cornet de papier journal, un marron géant dedans
    K, L, CU, V, BR, J = NOIR(), LAITON(), CUIVRE(), P('1F5C4A'), LUEUR('FF6A1A', 2.5), matiere('journal', 'EDE4D0'); z = 1.08
    # chaudière cerclée et rivetée
    tour([(-.98, 0), (-.97, .26), (-.86, .45), (-.72, .53), (-.6, .55), (1.06, .55), (1.18, .52), (1.28, .42), (1.28, 0)], K, (0, 0, z), 'Y', 36, rond=0, lisse=50)
    for y in (-.56, .22, 1.0):
        bague(y - .055, y + .055, .5, .588, L, z=z, n=36, rond=.014)
        for i in range(12): a = 2 * pi * i / 12 + .26; boule((.592 * cos(a), y, z + .592 * sin(a)), .026, CU, seg=6)
    # porte du foyer (à gauche) et plaque émaillée (à droite)
    for s in (-1, 1): boite((s * .545, -.17, z), (.1, .52, .5), K, .03)
    boite((-.592, -.17, z), (.03, .4, .38), BR, .01); [boite((-.606, -.33 + .08 * i, z), (.03, .035, .38), K, .006) for i in range(5)]; boite((-.606, -.17, z + .2), (.034, .46, .05), L, .01); boite((-.606, -.17, z - .2), (.034, .46, .05), L, .01); axe_x(-.68, -.59, .03, L, .02, z, 8); boule((-.69, .02, z), .045, L, seg=10)
    boite((.598, -.17, z), (.03, .46, .42), V, .02); boite((.606, -.17, z), (.024, .4, .36), P('F6ECD8'), .014)
    q = nouvelles(lambda: marron((0, 0, 0), .13, 12)); deplacer(q, Matrix.Translation((.618, -.17, z - .02)) @ Matrix.Diagonal((.42, 1, 1, 1)) @ Matrix.Rotation(pi / 2, 4, 'X'))
    # cheminée coudée, manomètre face au joueur
    x, h = -.43, z - .24  # le chapeau reste sous la ligne de mire
    cable([(x + .07, .62, z + .32), (x, .62, h + .74), (x, .62, h + .84)], .1, K, 5, n=4); tour([(h + .8, .1), (h + .82, .13), (h + .88, .13), (h + .9, .1)], L, (x, .62, 0), 'Z', 18); tour([(h + .98, .17), (h + 1.0, .175), (h + 1.12, .03), (h + 1.12, 0)], K, (x, .62, 0), 'Z', 18); [tige((x + .1 * cos(a), .62 + .1 * sin(a), h + .86), (x + .12 * cos(a), .62 + .12 * sin(a), h + 1.0), .012, K, 6) for a in (.5, 2.6, 4.7)]
    q = nouvelles(lambda: (tour([(-.06, .16), (.04, .17), (.06, .13), (.06, 0)], L, (0, 0, 0), 'Y', 22, rond=.01), tour([(-.07, 0), (-.07, .13), (-.05, .13), (-.05, 0)], P('F6ECD8'), (0, 0, 0), 'Y', 22, rond=0), [boite((.1 * sin(radians(a)), -.074, .1 * cos(radians(a))), (.012, .012, .036), P('C8382E') if a > 60 else FOND(), 0, (0, a, 0)) for a in range(-120, 121, 40)], boite((.03, -.078, .03), (.014, .012, .12), P('C8382E'), 0, (0, 45, 0))))
    deplacer([o for o in PIECES if o in q], Matrix.Translation((-.27, -.84, z + .5)) @ Matrix.Rotation(radians(-14), 4, 'X')); tige((-.24, -.72, z + .3), (-.27, -.8, z + .46), .04, L)
    # cornet de papier journal, bord en dents de scie
    tour([(1.2, .4), (1.36, .4), (2.62, .6), (2.62, .565), (1.7, .4), (1.35, .345), (1.0, .34), (1.0, 0)], J, (0, 0, z), 'Y', 44, rond=0, lisse=60)
    for i in range(22): a = 2 * pi * i / 22; o = tour([(0, .118), (.17, 0)], J, (0, 0, 0), 'Z', 4, tourne=pi / 4, rond=0, lisse=20); o.data.transform(Matrix.Translation((.584 * cos(a), 2.6, z + .584 * sin(a))) @ Matrix.Rotation(-a, 4, 'Y') @ Matrix.Rotation(radians(-90), 4, 'X') @ Matrix.Diagonal((.2, 1, 1, 1)))
    bague(1.24, 1.38, .36, .435, L, z=z, n=36, rond=.014); cable([(.51 * cos(a), 1.98, z + .51 * sin(a)) for a in (2 * pi * i / 14 for i in range(14))], .026, P('C8382E'), 3, True, n=2)
    # visée
    boite((0, .5, z + .6), (.16, .16, .12), L, .02); boite((0, .5, z + .71), (.05, .06, .16), K, .012); tore((0, .5, 2.05), .17, .022, L, 'Y', 32, 8); boite((0, 1.05, z + .64), (.1, .12, .12), L, .015); guidon(1.05, z + .69, 2.05, L)
    # manivelle de laiton
    tour([(-1.12, .09), (-1.1, .15), (-.94, .2), (-.9, .24)], L, (0, 0, z), 'Y', 20)
    with piece('Culasse'): cyl(-1.24, -1.06, .05, K, z=z, n=12); boite((.1, -1.22, z), (.3, .06, .09), L, .02); cyl(-1.52, -1.2, .036, K, x=.22, z=z, n=10); tour([(-1.54, .04), (-1.5, .066), (-1.3, .06), (-1.27, .04)], NOYER(), (.22, 0, z), 'Y', 14)
    # filet de marrons sous la chaudière, poignée
    boite((0, .3, .5), (.32, 1.3, .16), K, .04); poignee_pistolet(K, L, P('C8382E'), garde_z=.42, plaquettes=NOYER())
    with piece('Chargeur'): deplacer(nouvelles(lambda: marron((0, 0, 0), .385, 26, True)), Matrix.Translation((0, 1.95, z)))


def marron(c, r, seg=20, fendu=False):
    """Marron brillant : pointe vers l'avant, talon clair à l'arrière, croix ouverte par la cuisson."""
    boule(c, r, P('6B3218'), (1, .96, .94), seg); boule((c[0], c[1] - r * .3, c[2]), r * .83, P('D9B27C'), (1, .92, .93), seg); pointe((c[0], c[1] + r * .84, c[2]), r * .42, r * .16, (0, 1, 0), P('8A5230'), 6)
    if fendu:
        for a in (45, -45): o = boule((0, 0, 0), r * .5, P('F2C96B'), (1.05, .16, .1), 12); o.data.transform(Matrix.Translation((0, r * .1, r * .9)) @ Matrix.Rotation(radians(a), 4, 'Z'))


@arme('PapierCadeau', viseur=1.5, bouche=(0, 3.1, .8), position=(.82, -1.34, -1.78), gauche=sous(1.72, .4), recharge='droit', pivots={'Chargeur': (0, .84, .3), 'Culasse': (-.27, .72, .98)})
def papier_cadeau():  # emballé à la hâte : papier de nuit étoilée, carton, ruban doré, ciseaux en guise de hausse, crayon en guise de guidon
    N, KR, OR_, S, E = matiere('etoiles', '27356E'), matiere('kraft', 'C79A63'), OR(), P('F3E4B4'), CREME(); z = .8; CO = P('E8505B')
    # paquet principal, ruban, scotch
    loft([(-.8, z, .62, .42), (-.72, z, .7, .47), (.3, z, .73, .5), (1.36, z, .7, .47), (1.44, z, .62, .42)], N, expo=6, n=28, sub=2, arrondi=.02)
    for y in (-.36, 1.02): loft([(y - .055, z, .745, .515), (y + .055, z, .745, .515)], OR_, expo=6, n=28, sub=1, arrondi=.006)
    cotes(lambda s: loft([(-.7, z, .1, .02), (1.36, z, .1, .02)], OR_, expo=5, n=8, sub=1, x=s * .252, arrondi=.005))
    for s in (-1, 1):  # plis des bouts et morceaux de scotch de travers
        profil([(1.24, z + .3), (1.44, z), (1.24, z - .3)], .025, N, x=s * .238, chanfrein=0, rond=.006)
        for y, h, a in ((.52, .22, 12), (-.02, -.22, -9)) if s > 0 else ((.5, -.22, -9), (-.06, .22, 12)): boite((s * .25, y, z + h), (.014, .3, .1), S, .003, (a, 0, 0))
    for s in (-1, 1): boyau([(-.36 - s * .02, z + .004 * s, .05, .09), (-.36 + s * .14, z + .13, .1, .12), (-.36 + s * .3, z + .1, .13, .13), (-.36 + s * .28, z - .04, .1, .12), (-.36 + s * .1, z - .03, .05, .09)], OR_, x=-.31, n=10, arrondi=.01); boyau([(-.36 + s * .022, z + .004 * s, .05, .03 + .004 * s), (-.36 + s * .1, z - .2, .1, .03), (-.36 + s * .2, z - .36, .13, .025)], OR_, x=-.275, n=8, arrondi=.005)
    boule((-.315, -.36, z + .01), .065, OR_, seg=12)
    # avant : petit colis de carton ficelé
    loft([(1.38, z + .01, .62, .44), (2.34, z + .01, .58, .42)], KR, expo=6, n=24, sub=1, arrondi=.03)
    for y in (1.62, 2.12): loft([(y - .018, z + .01, .634, .456), (y + .018, z + .01, .626, .45)], CO, expo=6, n=24, sub=1, arrondi=.004)
    cotes(lambda s: loft([(1.42, z + .01, .036, .02), (2.32, z + .01, .036, .02)], CO, n=8, sub=1, x=s * .222, arrondi=.004)); boite((.228, 1.86, z + .16), (.014, .26, .15), E, .004, (-6, 0, 0)); boite((.236, 1.86, z + .16), (.008, .16, .02), P('5B3420'), 0, (-6, 0, 0))
    # rouleau de papier sous la main gauche, dont la feuille dépasse
    tour([(1.0, .165), (2.78, .165), (2.78, .115), (2.5, .11), (2.5, 0)], N, (0, 0, .42), 'Y', 26, rond=0); bague(2.72, 2.84, .09, .135, KR, z=.42, n=20); boyau([(2.42, .28, .02, .3), (2.44, .12, .02, .3), (2.38, -.06, .02, .3), (2.44, -.2, .02, .3), (2.54, -.22, .02, .3)], N, n=10, arrondi=0, sub=4)
    # canon : tube de carton cerclé
    tour([(2.28, .16), (3.02, .155)], KR, (0, 0, z), 'Y', 24, rond=0); tour([(2.94, .16), (2.97, .2), (3.1, .2), (3.14, .17), (3.14, .1), (2.8, .09), (2.8, 0)], OR_, (0, 0, z), 'Y', 24); bague(2.33, 2.43, .15, .2, OR_, z=z)
    # ciseaux plantés sur le dessus (hausse), crayon (guidon), dévidoir de scotch
    boite((0, -.12, 1.16), (.1, .42, .04), ACIER(), .01)
    cotes(lambda s: boite((s * .03, .16, 1.185), (.034, .66, .05), ACIER(), .01, (0, 0, s * 3))); axe_z(1.15, 1.23, .045, LAITON(), 0, -.12, 12)
    cotes(lambda s: tore((s * .22, -.3, 1.46), .1, .026, CO, 'Y', 24, 8)); cotes(lambda s: tige((s * .03, -.2, 1.18), (s * .165, -.3, 1.385), .024, CO, 8))
    axe_z(1.06, 1.36, .045, CO, 0, 2.04, 6, rond=0); axe_z(1.05, 1.1, .055, ACIER(), 0, 2.04, 10); tour([(1.36, .045), (1.45, .016), (1.5, 0)], B('E3C48B'), (0, 2.04, 0), 'Z', 8, rond=0)
    axe_x(.24, .33, .17, P('2E9DB3'), .56, z + .1, 26); axe_x(.25, .342, .11, S, .56, z + .1, 22); axe_x(.26, .35, .055, FOND(), .56, z + .1, 14)
    # petit cadeau en guise de chargeur
    profil([(.6, .5), (.64, .22), (1.1, .22), (1.12, .5)], .36, KR, chanfrein=.03); puits((0, .87, .213), (.22, .38, .015))
    with piece('Chargeur'):
        def f():
            boite((0, .87, -.12), (.3, .5, .86), P('F0755C'), .025); boite((0, .87, -.12), (.316, .1, .876), OR_, .008); boite((0, .87, -.16), (.316, .516, .1), OR_, .008); boite((0, .87, -.5), (.33, .53, .16), P('D85A46'), .02)
            for s in (-1, 1): cable([(0, .87, -.6), (s * .06, .78, -.7), (s * .2, .82, -.76), (s * .22, .94, -.68), (s * .08, .95, -.6)], .034, OR_, 4, True, n=2)
            boule((0, .87, -.61), .055, OR_, seg=10)
        tourner(nouvelles(f), (0, .87, .35), 'X', 7)
    # armement : une grosse punaise
    boite((-.258, .56, .98), (.02, .66, .07), FOND(), .005)
    with piece('Culasse'): tour([(-.24, .02), (-.33, .02), (-.33, .06), (-.38, .045), (-.42, .045), (-.45, .1), (-.48, .1), (-.48, 0)], CO, (0, .72, .98), 'X', 16)
    # crosse : colis triangulaire et son étiquette
    profil([(-.7, 1.08), (-1.4, 1.06), (-2.12, 1.12), (-2.2, 1.04), (-2.14, .12), (-1.98, .08), (-1.3, .42), (-.7, .54)], .4, KR, chanfrein=.05, rond=.02)
    boyau([(-1.6, 1.08, .06, .415), (-1.68, .245, .06, .415)], OR_, expo=8, n=12, sub=1, arrondi=0); [profil([(-1.61, 1.1), (-1.71, 1.1), (-1.78, .17), (-1.68, .21)], .014, OR_, x=s * .205, chanfrein=0, rond=0) for s in (-1, 1)]
    boite((-.215, -1.2, .8), (.014, .34, .2), E, .004, (14, 0, 0)); cable([(-.21, -1.02, .84), (-.225, -.9, .92), (-.21, -.74, .96)], .012, CO, 3, n=1); profil(coeur(-1.24, .8, .055), .02, CO, x=-.219, chanfrein=0, rond=0)
    boite((0, -2.2, .59), (.43, .1, 1.02), P('D85A46'), .035); poignee_pistolet(NOIR(), OR_, CO, garde_z=.4, plaquettes=KR)


@arme('DouzeCoups', viseur=2.82, bouche=(0, 1.3, 2.25), position=(.95, -2.42, -2.95), gauche=sous(.62, .3), recharge='coucou',
      pivots={'Oiseau': (0, .5, 2.06), 'Aiguille': (0, -.52, 1.3), 'Balancier': (0, -.46, .98)})
def douze_coups():  # la pendule du Nouvel An : un chalet à coucou ; à minuit pile, l'oiseau part du clocheton avec son chapeau de fête
    W, W2, E, R, V, L, K, T = NOYER(), BOIS(), CREME(), ROUGE(), P('2E7F6B'), LAITON(), NOIR(), B('6B3A22')
    # caisse du chalet, soubassement
    boite((0, .2, 1.02), (1.04, 1.16, .98), W2, .04); boite((0, .2, .47), (1.2, 1.36, .16), W, .04)
    for x in (-.5, .5):
        for y in (-.36, .76): boite((x, y, 1.02), (.12, .12, 1.0), W, .02)
    # pignons, toit à bardeaux, frise
    for y in (-.355, .755): deplacer([profil([(-.56, 1.44), (.56, 1.44), (0, 2.02)], .06, W2, chanfrein=0, rond=.01)], Matrix.Translation((0, y, 0)) @ Matrix.Rotation(pi / 2, 4, 'Z'))
    for s in (-1, 1):
        a = atan2(.62, .72); P0 = Matrix.Translation((0, .2, 2.1)) @ Matrix.Rotation(s * a, 4, 'Y'); deplacer([boite((s * .46, 0, -.04), (.98, 1.56, .07), W, .015)], P0)
        for i in range(5):
            for j in range(7): deplacer([boite((s * (.12 + .185 * i), -.78 + .2229 * (j + .5) + (.03 if i % 2 else -.03), .012 + .004 * ((i + j) % 2)), (.215, .205, .05), (T, W, B('84492A'))[(i * 2 + j * 5) % 3], .012, (0, s * 5, 0))], P0)
        for y in (-.6, 1.0): deplacer([boite((s * .46, y - .2 + .004 * s, -.05), (1.0, .06, .15), R, .015)], P0); [deplacer([boule((s * (.14 + .2 * i), y - .2 + (-.035 if y < 0 else .035), -.05), .038, E, (1, .4, 1), 10)], P0) for i in range(5)]
    # clocheton où se perche le coucou
    boite((0, .5, 2.02), (.5, .52, .14), W, .02); [boite((x, .5 + y, 2.1), (.06, .06, .12), W2, .012) for x in (-.2, .2) for y in (-.21, .21)]; axe_z(2.05, 2.1, .17, FOND(), 0, .5, 18, rond=0)
    # cadran (vers le joueur)
    tour([(-.12, .4), (.03, .4), (.03, 0)], L, (0, -.36, 1.3), 'Y', 36, rond=.012); tour([(-.125, 0), (-.125, .345), (-.1, .345), (-.1, 0)], P('F5F2EC'), (0, -.36, 1.3), 'Y', 36, rond=0)
    for i in range(12): a = radians(30 * i); G_ = i % 3 == 0; boite((.285 * sin(a), -.49, 1.3 + .285 * cos(a)), (.036 if G_ else .02, .02, .085 if G_ else .05), R if i == 0 else K, .003, (0, 30 * i, 0))
    boite((-.045, -.493, 1.385), (.03, .014, .19), K, .003, (0, -28, 0)); profil([(-.02, 0), (.02, 0), (0, .06)], .01, K, chanfrein=0, rond=0).data.transform(Matrix.Translation((-.1, -.494, 1.475)) @ Matrix.Rotation(radians(-28), 4, 'Y') @ Matrix.Rotation(pi / 2, 4, 'Z'))
    with piece('Aiguille'): boite((0, -.515, 1.42), (.026, .014, .27), K, .003); boule((0, -.515, 1.57), .035, K, (.8, .25, 1.3), 10); tour([(-.545, 0), (-.545, .03), (-.5, .035), (-.5, 0)], L, (0, 0, 1.3), 'Y', 12, rond=0)
    # balancier, pommes de pin au bout de leurs chaînes
    boite((0, -.4, .98), (.2, .1, .1), W, .02)
    with piece('Balancier'): tige((0, -.47, .98), (0, -.47, .3), .018, L, 8); tour([(-.03, 0), (-.03, .14), (.0, .165), (.03, .14), (.03, 0)], L, (0, -.47, .22), 'Y', 22, rond=0, lisse=40); tour([(-.045, 0), (-.045, .07), (-.02, .08), (-.02, 0)], R, (0, -.47, .22), 'Y', 14, rond=0)
    for s in (-1, 1):
        [tore((s * .5, .62, .38 - .075 * i), .03, .011, L, 'X' if i % 2 else 'Y', 8, 4) for i in range(4 + (s > 0) * 2)]; b = .12 - .15 * (s > 0); q = nouvelles(lambda: pomme_de_pin(0, 0, .42, .12, 0, B('7A4526'), B('A9713F'))); orienter(q, (s * .5, .62, b), (0, 0, -1), (0, 1, 0))
        # fenêtres à volets sur les flancs, cœur découpé
        boite((s * .522, .2, 1.1), (.03, .3, .36), LUEUR('FFCB6B', 1.6), .01); boite((s * .535, .2, 1.1), (.02, .03, .34), W, 0); boite((s * .534, .2, 1.1), (.02, .28, .03), W, 0)
        for d in (-1, 1): boite((s * .545, .2 + d * .25, 1.1), (.04, .18, .42), V, .012); profil(coeur(.2 + d * .25, 1.1, .045, 12), .02, E, x=s * .562, chanfrein=0, rond=0)
        boite((s * .56, .2, .86), (.1, .5, .07), W, .015); [boule((s * .59, .04 + .08 * i, .925), .045, P(DRAGEES[i % 3 if i != 2 else 1]), seg=8) for i in range(5)]
    # guirlande de fête, porte avant
    G2 = [(-.8 + 1.6 * i / 12, -.62, 1.44 + .58 * (1 - abs(i / 6 - 1)) - .075 * (i % 2)) for i in range(13)]; cable(G2, .013, V, 2, n=1); [boule((p[0], p[1] - .02, p[2] - .03), .036, LUEUR(AMPOULES[i % 4], 1.5), seg=8) for i, p in enumerate(G2[1::2])]
    boite((0, .79, 1.3), (.42, .05, .5), V, .02); boite((0, .815, 1.3), (.34, .03, .42), W, .015); boule((.12, .84, 1.28), .03, L, seg=8)
    # l'oiseau et son chapeau pointu
    with piece('Oiseau'):
        B1, B2 = P('3E8FC9'), P('F6ECD8'); boule((0, .5, 2.26), .165, B1, (.92, 1.12, 1.05), 20); boule((0, .56, 2.22), .135, B2, (.88, 1.05, .98), 16); boule((0, .6, 2.45), .118, B1, seg=18); [axe_z(2.075, 2.14, .018, P('F2913D'), s * .06, .5, 6) for s in (-1, 1)]
        pointe((0, .69, 2.44), .17, .05, (0, 1, -.06), P('F2913D'), 8); [boule((s * .078, .67, 2.485), .036, P('F5F2EC'), seg=10) for s in (-1, 1)]; [boule((s * .094, .692, 2.488), .02, FOND(), seg=8) for s in (-1, 1)]
        for s in (-1, 1): o = boule((0, 0, 0), .14, P('2B6FA3'), (.3, 1.15, .75), 12); o.data.transform(Matrix.Translation((s * .148, .44, 2.27)) @ Matrix.Rotation(radians(18), 4, 'X'))
        for i in (-1, 0, 1): o = boite((0, -.13, 0), (.07, .26, .025), P('2B6FA3'), .01); o.data.transform(Matrix.Translation((0, .37, 2.27)) @ Matrix.Rotation(radians(16 * i), 4, 'Z') @ Matrix.Rotation(radians(-24), 4, 'X'))
        tour([(2.53, 0), (2.53, .085), (2.545, .085), (2.74, .012), (2.74, 0)], P('D6408F'), (0, .59, 0), 'Z', 16, rond=0, lisse=60); [bague(h - .012, h + .012, q - .012, q + .008, P('F9C74F'), axe='Z', c=(0, .59, 0), n=16, rond=0) for h, q in ((2.59, .068), (2.66, .042))]; boule((0, .59, 2.75), .032, P('F9C74F'), seg=8)
    boite((0, .3, .36), (.34, .9, .12), K, .03); poignee_pistolet(K, L, R, garde_z=.32, haut=.36, bas=-.66, plaquettes=W2, garde_y=(.16, .6))
