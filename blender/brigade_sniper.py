"""Les 6 fusils à lunette : bois orange, marine, écrivain, glacier, Noël et foudre.
Le joueur les voit de derrière et par la gauche : c'est là que se trouve le soin (oculaire, flanc gauche, dessus du canon)."""
from brigade_base import *
from random import Random

ACAJOU, TURQUOISE, VERMILLON, ENCRE = '7E2F1C', '12A9B4', 'C81E2E', '20222E'
CUIVRE_POLI = lambda: OR('E2793A')


# ------------------------------------------------------------------ détails partagés
def fente(y, z, x, dy, dz, mat=None, incl=0):
    """Ouverture ou filet sur les deux flancs."""
    cotes(lambda s: boite((s * x, y, z), (.03, dy, dz), mat or FOND(), .012, (incl, 0, 0)))


def rivets(points, r=.03, mat=None):
    """Têtes rondes tournées vers le joueur."""
    for p in points: tour([(.01, 0), (.01, r), (-.012, r * .9), (-.024, r * .5), (-.026, 0)], mat or OR('FFC24A'), p, 'Y', 8, rond=0, lisse=80)


def glacons(points, mat, r=.05):
    """Glaçons pendus : (x, y, z, longueur)."""
    for x, y, z, L in points: tour([(-.03, 0), (0, r), (.35 * L, r * .62), (.8 * L, r * .24), (L, 0)], mat, (0, 0, 0), 'Z', 7, rond=0, lisse=50).data.transform(Matrix.Translation((x, y, z)) @ Matrix.Rotation(pi, 4, 'X'))


def ecrin(c, dy, mat, larg=.27, haut=.12):
    """Entrée du chargeur : cadre et fond noir."""
    boite((0, c, .42), (larg + .1, dy + .12, haut), mat, .03); puits((0, c, .42 - haut / 2 - .004), (larg - .04, dy - .04, .015))


def poupee(c, h):
    """Poupée russe, tournée vers le joueur."""
    x, y, z = c; k = h / .3; V, J = EMAIL('D8242F'), EMAIL('F7B733')
    tour([(0, 0), (0, .07 * k), (.015 * k, .082 * k), (.07 * k, .098 * k), (.13 * k, .09 * k), (.18 * k, .068 * k)], V, c, 'Z', 18, rond=0, lisse=80); tour([(.17 * k, .07 * k), (.2 * k, .078 * k), (.25 * k, .068 * k), (.285 * k, .036 * k), (.3 * k, 0)], J, c, 'Z', 18, rond=0, lisse=80)
    boule((x, y - .048 * k, z + .222 * k), .046 * k, P('FBE3C8'), (1, .75, 1), 12)
    for s in (-1, 1): boule((x + s * .017 * k, y - .083 * k, z + .228 * k), .0075 * k, FOND(), seg=6); boule((x + s * .027 * k, y - .078 * k, z + .21 * k), .009 * k, P('EE6A66'), (1, .6, .8), 6)
    boule((x, y - .07 * k, z + .095 * k), .05 * k, J, (1, .6, 1.1), 12); boule((x, y - .1 * k, z + .097 * k), .022 * k, V, (1, .6, 1), 8)


# ------------------------------------------------------------------ 1. bois orange
@arme('Babouchka', budget=16000, viseur=1.76, bouche=(0, 4.2, .95), position=(0.95, -1.42, -2.05), tenue=(4, 4, -2), gauche=sous(1.55, .5), droite=CROSSE, recharge='droit',
      pivots={'Chargeur': (0, .78, .4), 'Culasse': (.3, .42, 1.0)}, optique=(-.5, .92, 1.76, .125))
def babouchka():  # semi-automatique à bois orange : garde-main d'acier percé, frein de bouche doré, petite lunette sur une arche, poupée russe pour tourelle
    W, A, T, N, O = B('D9772B'), ACIER(), BLEUI(), NOIR(), OR(); z = .95
    # canon, frein de bouche à fentes, guidon sous son capuchon
    canon(1.0, 3.7, .088, .05, T, z=z, bagues=[(3.52, .1, .12)], n=22); f = tour([(3.62, .1), (3.66, .15), (4.14, .15), (4.2, .125), (4.2, .072), (3.8, .066), (3.8, 0)], O, (0, 0, z), 'Y', 26, rond=.01)
    percer(f, *[boite((0, 3.76 + i * .1, z + .02), (.5, .045, .13), gravure(0), 0) for i in range(4)]); jonc(3.63, 0.06, .1, .165, A, z=z)
    loft([(3.18, 1.0, .3, .24), (3.42, 1.0, .3, .24)], N, sub=1, expo=3.4); guidon_tunnel(3.3, 1.12, N, .115, .12); boite((0, 3.3, .8), (.1, .16, .2), N, .02); cyl(2.9, 3.6, .036, A, z=.74, n=10)
    # garde-main d'acier percé
    tole_percee(2.1, 3.02, .168, A, 1.0, 4, 3, .046, n=20); cyl(2.08, 3.04, .12, FOND(), z=1.0, n=16); jonc(3.04, 0.12, .1, .182, N, z=1.0); jonc(2.09, 0.1, .1, .182, N, z=1.0)
    # bois : fût, garde-main à fentes, crosse
    loft([(-.3, .66, .46, .38), (.3, .63, .46, .4), (1.0, .66, .45, .41), (1.6, .72, .42, .39), (2.1, .77, .37, .36), (2.62, .8, .3, .32)], W, expo=3); loft([(2.58, .8, .32, .34), (2.7, .81, .3, .32)], N, sub=1)
    loft([(1.14, 1.02, .32, .35), (1.6, 1.02, .32, .34), (2.06, 1.01, .31, .33)], W, expo=2.6)
    for i in range(3): fente(1.34 + i * .25, 1.03, .166, .15, .055, incl=16)
    for y, h, w in ((1.12, .62, .43), (2.08, .56, .4)): loft([(y - .05, .86, h, w), (y + .05, .86, h, w)], T, sub=1, arrondi=.012, expo=3)
    crosse_fusil(W, T, .72)
    # boîtier d'acier, capot nervuré, fenêtre d'éjection
    loft([(-.62, .9, .24, .28), (-.5, .93, .34, .35), (.2, .95, .38, .37), (1.08, .95, .36, .36)], T, expo=3.4, sub=2); loft([(-.46, 1.12, .1, .24), (.16, 1.14, .12, .26)], A, expo=3); [boite((0, -.36 + i * .12, 1.183 + i * .007), (.22, .045, .03), N, .01) for i in range(4)]
    boite((.17, .42, 1.0), (.05, .56, .17), FOND(), .02); boite((0, .52, .44), (.27, .84, .14), T, .03); puits((0, .78, .375), (.2, .4, .02)); pontet(N, A, .0, .5, .44, .0, fusil=True)
    with piece('Culasse'): boite((.185, .42, 1.0), (.04, .5, .12), A, .014); axe_x(.18, .4, .045, A, .56, 1.0, 12); boule((.45, .56, 1.0), .088, OR(), seg=16)
    with piece('Chargeur'):
        loft([(-.3, .82, .42, .23), (.02, .8, .44, .24), (.36, .78, .44, .24)], A, 'Z', expo=5, n=20); loft([(-.35, .825, .47, .27), (-.27, .82, .47, .27)], N, 'Z', expo=5, sub=1, arrondi=.012)
        for s in (-1, 1): [boite((s * .122, .81 + dy, .0), (.022, .05, .5), T, .01, (-4, 0, 0)) for dy in (-.11, 0, .11)]
    # lunette courte, haut perchée sur une arche
    a = profil([(-.22, 1.1), (.72, 1.1), (.6, 1.42), (.52, 1.62), (-.02, 1.62), (-.1, 1.42)], .15, N, chanfrein=.03); percer(a, axe_x(-.3, .3, .15, gravure(0), .25, 1.31, 20, 0)); [vis((-.085, y, 1.18), .045, O, 'X', -1) for y in (.62, -.12)]
    grande_lunette(-.5, .92, 1.76, .125, OR('F2762E'), A, '35D0DA', (.02, .5), 1.55, 1.45); axe_x(-.27, -.1, .085, A, .26, 1.76, 14); axe_x(-.3, -.26, .06, O, .26, 1.76, 12); axe_z(1.85, 1.9, .1, A, 0, .26, 16); poupee((0, .26, 1.9), .25)
    # foulard à pois noué à la crosse, médaillon fleuri
    F = matiere('pois', VERMILLON); loft([(2.052, .84, .6, .44), (2.18, .84, .66, .49), (2.32, .84, .62, .47), (2.46, .84, .64, .48), (2.56, .84, .57, .42)], F, expo=2.6, sub=2); boule((-.25, 2.3, .62), .1, F, (.8, 1.1, 1), 12)
    for dy, dz, dx in ((-.13, -.4, 0), (.12, -.34, .018)): boyau([(2.3, .6, .1, .05), (2.3 + dy * .6, .6 + dz * .5, .2, .04), (2.3 + dy, .6 + dz, .26, .03)], F, n=10, sub=2, arrondi=0, x=-.265 - dx)
    for s in (-1, 1):
        axe_x(s * .15, s * .212, .19, O, -1.62, .43, 26); axe_x(s * .2, s * .222, .15, EMAIL(VERMILLON), -1.62, .43, 24); boule((s * .226, -1.62, .43), .034, O, (.5, 1, 1), 10)
        for i in range(6): t = pi / 3 * i; boule((s * .222, -1.62 + .075 * cos(t), .43 + .075 * sin(t)), .036, P('FFF3DC'), (.4, 1, 1), 6)


# ------------------------------------------------------------------ 2. marine
def bobine(x, z, y0, y1, r):
    """Bobine violette et cuivre à pointe turquoise."""
    n = 6; p = (y1 - y0) / n; cyl(y0 - .03, y1, r * .78, FOND(), x=x, z=z, n=12, rond=0)
    for i in range(n): tore((x, y0 + (i + .5) * p, z), r * .84, p * .5, EMAIL('8E52D8') if i % 2 else CUIVRE_POLI(), 'Y', 14, 5)
    tour([(y1 - .02, r * 1.05), (y1 + .05, r * 1.12), (y1 + .1, r * .95), (y1 + .3, r * .5), (y1 + .46, r * .16), (y1 + .5, 0)], EMAIL(TURQUOISE), (x, 0, z), 'Y', 16, rond=0, lisse=50); bague(y1 - .03, y1 + .03, r * .9, r * 1.2, OR(), x=x, z=z, n=16, rond=0)


@arme('LongueVue', budget=16000, viseur=1.68, bouche=(0, 4.02, .95), position=(0.95, -1.42, -2.1), tenue=(4, 4, -2), gauche=sous(1.95, .5), droite=CROSSE, recharge='verrou',
      pivots={'Culasse': (0, -.1, .95), 'Chargeur': (0, .72, .42)}, optique=(-.78, 1.42, 1.68, .15))
def longue_vue():  # fusil de marine : acajou, cuivres, longue-vue turquoise à bagues dorées, quatre bobines et une barre de gouvernail
    W, O, E, C, N = B(ACAJOU), OR(), EMAIL(TURQUOISE), CUIVRE_POLI(), NOIR(); z = .95
    # canon d'émail cerclé d'or, bouche en pavillon
    tour([(1.0, .15), (1.5, .145), (3.4, .115), (3.4, .05), (3.1, .05), (3.1, 0)], E, (0, 0, z), 'Y', 26); [jonc(y, 0.1, .1, .165 - .006 * i, O, z=z, n=26) for i, y in enumerate((2.72, 3.02, 3.32))]
    tour([(3.36, .11), (3.44, .135), (3.62, .13), (3.78, .165), (3.92, .24), (3.98, .262), (4.02, .25), (4.0, .2), (3.86, .13), (3.6, .075), (3.6, 0)], O, (0, 0, z), 'Y', 28, rond=0, lisse=55); guidon(3.5, 1.06, 1.26, O, .04)
    # fût d'acajou à filets dorés
    loft([(-.3, .66, .46, .38), (.3, .62, .46, .4), (1.0, .64, .46, .42), (1.7, .7, .44, .4), (2.4, .77, .38, .36)], W, expo=3); loft([(2.36, .77, .4, .38), (2.54, .78, .36, .34)], O, sub=2); loft([(1.42, .7, .49, .45), (1.52, .7, .49, .45)], O, sub=1, arrondi=.012); fente(1.98, .72, .2, .62, .045, O)
    # boîtier de cuivre et plaque à rivets, d'où partent les bobines
    tour([(-.44, .13), (-.4, .19), (.98, .2), (1.04, .17)], O, (0, 0, z), 'Y', 28); boite((.07, .32, z + .14), (.25, .5, .16), FOND(), .03); ecrin(.72, .48, O, .24, .136); pontet(O, C, .0, .46, .44, .0, fusil=True)
    loft([(.52, .84, .74, 1.06), (.6, .84, .74, 1.06)], O, expo=3.6, n=28, sub=1, arrondi=.018); rivets([(s * a, .515, .84 + b) for s in (-1, 1) for a, b in ((.44, .27), (.44, -.27), (.24, .3), (.24, -.3))], .034)
    for s in (-1, 1): [bobine(s * .37, h, .64, 1.14, .115) for h in (.99, .69)]
    with piece('Culasse'):
        tour([(-.7, 0), (-.7, .09), (-.64, .15), (-.44, .15), (-.4, .112), (.6, .112), (.62, .08)], C, (0, 0, z), 'Y', 20)
        axe_x(0, .18, .1, C, -.14, z, 12); cable([(.1, -.14, z), (.3, -.15, z), (.42, -.17, z - .1), (.45, -.19, z - .26)], .05, O, 4); boule((.45, -.195, z - .34), .1, E, seg=16); tore((.45, -.195, z - .25), .055, .022, O, 'Z', 14, 6)
    with piece('Chargeur'):
        loft([(-.12, .74, .42, .25), (.36, .72, .42, .25)], O, 'Z', expo=5, n=20, sub=1); loft([(-.17, .745, .47, .29), (-.09, .74, .47, .29)], N, 'Z', expo=5, sub=1, arrondi=.012); cotes(lambda s: axe_x(s * .11, s * .142, .1, E, .73, .13, 18)); cotes(lambda s: tore((s * .134, .73, .13), .1, .02, C, 'X', 18, 6))
    # longue-vue et son anse de cuivre
    grande_lunette(-.78, 1.42, 1.68, .15, E, O, '3FD6E4', (.02, .16, .72, .86), 1.72, 1.5); [collier(y, 1.68, .155, O, 1.12, .12) for y in (-.1, .98)]
    cable([(-.13, .98, 1.5), (-.3, .9, 1.44), (-.33, .6, 1.36), (-.33, .2, 1.36), (-.3, -.06, 1.42), (-.13, -.12, 1.52)], .032, O, 4, n=2)
    # barre de gouvernail : elle règle la lunette
    axe_x(-.32, -.12, .045, O, .44, 1.68, 12); tore((-.3, .44, 1.68), .13, .026, W, 'X', 24, 8); [tige((-.3, .44 + .03 * cos(a), 1.68 + .03 * sin(a)), (-.3, .44 + .2 * cos(a), 1.68 + .2 * sin(a)), .015, O, 6) for a in (pi / 4 * i for i in range(8))]; axe_z(1.8, 1.93, .085, O, 0, .44, 16)
    # crosse : filets, hublot, large talon doré
    crosse_fusil(W, O, .72); boyau([(-1.86, .42, .86, .42), (-2.32, .38, .96, .43)], O, sub=2, arrondi=.02); fente(-1.6, .43, .19, .42, .04, O, 4)
    for s in (-1, 1): axe_x(s * .13, s * .2, .15, O, -1.2, .47, 24); axe_x(s * .19, s * .214, .105, E, -1.2, .47, 22); boule((s * .205, -1.2, .47), .055, CRISTAL('FFE07A'), (.5, 1, 1), 12)


# ------------------------------------------------------------------ 3. écrivain
def plume(s, c, k=1.):
    """Plume d'oie à l'encre sur un flanc : barbes, tuyau, trois gouttes."""
    f = nouvelles(lambda: (profil([(-.02, -.02), (.1, -.1), (.3, -.13), (.42, -.09), (.4, -.055), (.52, -.05), (.62, .02), (.52, .075), (.41, .06), (.43, .095), (.3, .125), (.1, .085)], .02, EMAIL(ENCRE), chanfrein=0, rond=0), tige((0, -.2, -.015), (0, .56, .02), .018, OR('FFC964'), 5), axe_x(-.012, .012, .03, EMAIL(ENCRE), -.27, -.05, 10, 0), axe_x(-.012, .012, .018, EMAIL(ENCRE), -.2, -.1, 8, 0), axe_x(-.012, .012, .014, EMAIL(ENCRE), -.31, .03, 8, 0)))
    deplacer(f, Matrix.Translation((s * c[0], c[1], c[2])) @ Matrix.Rotation(radians(24), 4, 'X') @ Matrix.Scale(k, 4))


def jambes(pts, mat, haut, larg=.075, ecart=(.13, .215), ep=.02):
    """Deux jambes de force qui descendent en V d'une lunette jusqu'aux flancs. pts dans le plan (y, z)."""
    z0 = min(h for _, h in pts); a = atan2(ecart[1] - ecart[0], haut - z0)
    for s in (-1, 1): deplacer([profil(pts, larg, mat, chanfrein=ep, rond=.008)], Matrix.Translation((s * ecart[1], 0, z0)) @ Matrix.Rotation(-s * a, 4, 'Y') @ Matrix.Translation((0, 0, -z0)))


@arme('PointFinal', budget=16000, viseur=1.68, bouche=(0, 4.25, .9), position=(1.0, -1.5, -2.1), tenue=(5, 4, -2), gauche=sous(1.72, .4), recharge='droit',
      pivots={'Chargeur': (0, .94, .3), 'Culasse': (.3, .3, 1.0)}, optique=(-.86, 1.7, 1.68, .2))
def point_final():  # l'écrivain : fusil lourd à plaques d'or, grosse lunette basse sur ses jambes de force, canon épais ; machine à écrire dans la carcasse, réservoir d'encre nervuré, plume sur le flanc
    O, O2, L, N, A, C = OR('F6B42E'), OR('FFD679'), EMAIL(ENCRE), NOIR(), M('5E6B7C'), P('F2DFB6'); z, q = .9, 1.68
    # deux flancs à crans, ouverts par le dessus
    flanc = [(-1.04, .66), (-.76, .42), (.5, .42), (.62, .32), (1.4, .32), (1.54, .42), (1.84, .46), (1.84, 1.02), (1.66, 1.14), (1.2, 1.14), (1.1, 1.03), (.78, 1.03), (.66, 1.17), (.2, 1.17), (.08, 1.05), (-.5, 1.05), (-.62, 1.18), (-1.04, 1.18)]
    for s in (-1, 1): profil(flanc, .11, O, x=s * .2, chanfrein=.034, rond=.01)
    boite((0, .4, .68), (.32, 2.76, .5), N, .02); profil([(-1.02, .66), (-.8, .5), (-.6, .5), (-.6, 1.12), (-1.02, 1.12)], .4, O, chanfrein=.03)
    for s in (-1, 1):  # panneaux de parchemin, plume, fentes, vis
        profil([(-.84, .66), (-.68, .52), (.42, .52), (.5, .62), (.5, .88), (.42, .97), (-.84, .97)], .02, C, x=s * .252, chanfrein=0, rond=.006); profil([(.72, .5), (1.42, .5), (1.62, .6), (1.7, .76), (1.62, .92), (.72, .92)], .02, C, x=s * .252, chanfrein=0, rond=.006); plume(s, (.262, -.3, .71), 1.02)
        for y, h, dy, dz in ((1.02, .78, .34, .075), (1.42, .78, .2, .075), (.96, .6, .22, .045)): boite((s * .26, y, h), (.02, dy, dz), FOND(), .008)
        for y, h in ((-.94, 1.09), (.3, 1.09), (1.58, 1.05), (1.72, .54)): vis((s * .256, y, h), .035, O2, 'X', s)
    # machine à écrire : deux rangées de touches, puis l'éventail des frappes
    for i in range(6):
        for s in (-1, 1): axe_z(.94, 1.0 + .016 * i, .05, O2, s * .068, -.48 + i * .125 + .03 * s, 10, 0); axe_z(.99, 1.012 + .016 * i, .04, C, s * .068, -.48 + i * .125 + .03 * s, 10, 0)
    for k in range(-3, 4): tige((k * .02, .34, .95), (k * .045, .74, 1.1 - .012 * k * k), .014, A, 5); boite((k * .045, .75, 1.105 - .012 * k * k), (.032, .06, .05), O2, 0)
    cyl(1.04, 1.8, .115, A, z=1.0, n=16); [jonc(1.14 + i * .15, .05, .11, .135, O2, z=1.0, n=16) for i in range(4)]
    # bloc avant en deux morceaux, sabot dessous
    bloc = lambda a, b: profil([(a, .52), (a + .14, .38), (b - .16, .38), (b, .54), (b, 1.04), (b - .16, 1.22), (a + .14, 1.22), (a, 1.08)], .58, O, chanfrein=.12, rond=.014)
    bloc(1.82, 2.18); bloc(2.26, 2.86); boite((0, 2.22, .8), (.42, .3, .62), FOND(), .02); profil([(2.3, .42), (2.34, .26), (2.68, .26), (2.8, .42)], .32, O, chanfrein=.04); [boite((s * .295, 2.56, .8), (.02, .3, .34), C, .008) for s in (-1, 1)]; [boite((s * .3, 2.48 + i * .08, .8), (.024, .03, .26), FOND(), 0) for s in (-1, 1) for i in range(3)]
    # canon épais, filet turquoise dessous, bouche profonde
    tour([(2.76, .225), (4.06, .205), (4.16, .215), (4.23, .2), (4.25, .165), (4.25, .115), (3.85, .1), (3.85, 0)], O, (0, 0, z), 'Y', 30, rond=0, lisse=40); jonc(2.94, .1, .2, .25, O2, z=z, n=30); jonc(4.02, .07, .2, .228, O2, z=z, n=30); fente(3.5, z, .2, .78, .05, None); boite((0, 3.46, z - .195), (.1, .9, .06), EMAIL('14A08C'), .015)
    # crosse à fenêtre, dans la ligne du dessus
    k = profil([(-.98, 1.18), (-2.2, 1.29), (-2.46, 1.08), (-2.46, .32), (-2.14, .1), (-1.56, .5), (-.98, .62)], .32, O, chanfrein=.06, rond=.014); trou = [(-1.6, .94), (-1.98, .98), (-2.14, .87), (-2.14, .56), (-2.0, .45), (-1.6, .68)]
    c = (-1.88, .73); percer(k, profil([(c[0] + (y - c[0]) * 1.13, c[1] + (h - c[1]) * 1.13) for y, h in trou], .8, gravure(0), chanfrein=0, rond=0)); b = profil([(c[0] + (y - c[0]) * 1.22, c[1] + (h - c[1]) * 1.22) for y, h in trou], .27, L, chanfrein=0, rond=.008); percer(b, profil(trou, .8, gravure(0), chanfrein=0, rond=0))
    boite((0, -2.48, .7), (.34, .09, .84), G(), .03); profil([(-1.1, 1.15), (-1.36, 1.17), (-1.44, 1.24), (-1.04, 1.215)], .33, N, chanfrein=.01); fente(-1.24, .88, .162, .06, .34, C, -8)
    # réservoir d'encre nervuré entre deux mâchoires
    profil([(1.24, .46), (1.52, .46), (1.42, .06), (1.24, -.06), (1.2, .06)], .36, O, chanfrein=.04); profil([(.56, .47), (.7, .47), (.7, .0), (.6, .06)], .35, O, chanfrein=.03); puits((0, .95, .425), (.24, .46, .02))
    with piece('Chargeur'):
        loft([(-.36, .98, .46, .25), (.4, .95, .46, .25)], EMAIL('1D2C4E'), 'Z', expo=6, n=20, sub=1); [boite((s * .127, .78 + i * .078, .02), (.028, .036, .66), EMAIL('47659C'), .01, (2, 0, 0)) for s in (-1, 1) for i in range(6)]
        profil([(.7, -.3), (1.26, -.3), (1.32, -.4), (1.2, -.52), (.8, -.52), (.68, -.42)], .35, O, chanfrein=.045); cotes(lambda s: boite((s * .178, 1.0, -.41), (.012, .3, .06), EMAIL('14A08C'), .004))
    profil([(.67, .1), (.63, -.5), (.5, -.65), (-.16, -.71), (-.16, -.6), (.45, -.55), (.53, -.45), (.56, .1)], .2, O, chanfrein=.03)
    # levier de chariot : la culasse
    boite((.262, .3, 1.0), (.012, .8, .07), FOND(), 0)
    with piece('Culasse'): axe_x(.2, .34, .045, A, .46, 1.0, 12); cable([(.33, .46, 1.0), (.42, .48, 1.03), (.5, .44, 1.08)], .032, O2, 4, n=2); boule((.51, .43, 1.09), .075, L, (1, 1, 1), 14)
    # grosse lunette à étages
    tour([(-.76, 0), (-.76, .235), (-.84, .245), (-.872, .262), (-.866, .284), (-.82, .295), (-.3, .29), (-.04, .215), (.64, .21), (.66, .165), (.78, .165), (.8, .2), (.86, .22), (1.6, .22), (1.68, .21), (1.7, .19), (1.6, .165), (1.6, 0)], O, (0, 0, q), 'Y', 32, rond=0, lisse=38)
    jonc(-.775, .03, .2, .242, G(), z=q, n=28); verre_bombe((0, -.775, q), .215, -1, '1FA9B8'); verre_bombe((0, 1.61, q), .16, 1, '2BC4CE'); jonc(-.29, .05, .28, .3, O2, z=q, n=32); jonc(.72, .07, .16, .18, L, z=q, n=26)
    for a, y, dy in ((115, .38, .3), (65, .38, .3), (180, .5, .14), (115, 1.2, .3), (150, 1.2, .3)): deplacer([boite((0, 0, 0), (.02, dy, .055), FOND(), .006)], Matrix.Translation((.213 * cos(radians(a)), y, q + .213 * sin(radians(a)))) @ Matrix.Rotation(-radians(a), 4, 'Y'))
    jambes([(-.54, 1.5), (-.2, 1.5), (-.14, 1.26), (.04, 1.2), (.04, 1.1), (-.96, 1.1), (-.92, 1.2)], O, 1.5); jambes([(.84, 1.52), (1.06, 1.52), (1.2, 1.08), (.76, 1.08)], O, 1.52, .06); boite((0, .95, 1.36), (.12, .14, .3), N, .02)
    poignee_pistolet(M('4A3A32'), O, O2, garde_z=.42, plaquettes=G('2B2622'))


# ------------------------------------------------------------------ 4. glacier
def flocon(y, z, r, mat, ep=.03):
    """Flocon à six branches autour du canon."""
    for k in range(6):
        a = pi / 6 + pi / 3 * k; u, v = Vector((cos(a), 0, sin(a))), Vector((-sin(a), 0, cos(a))); c = Vector((0, y, z)); tige(c + u * r * .3, c + u * r, ep, mat, 6)
        for q, L in ((.6, .3), (.8, .2)): [tige(c + u * r * q, c + u * r * (q + L * .75) + v * s * r * L, ep * .8, mat, 5) for s in (-1, 1)]


@arme('GrandFroid', budget=16000, viseur=1.72, bouche=(0, 4.0, .92), position=(0.98, -1.5, -2.15), tenue=(5, 4, -2), gauche=sous(1.75, .4), recharge='droit',
      pivots={'Chargeur': (0, .84, .34), 'Culasse': (.28, .25, 1.02)}, optique=(-.6, 1.3, 1.72, .16))
def grand_froid():  # le marchand de glaces des sommets : carrosserie turquoise givrée, canon pris dans la glace, flocon à la bouche, parfums en réglette, esquimaux en chargeur
    T, T2, K, A, N, I = EMAIL('1796BE'), EMAIL('62D3E8'), NOIR(), ACIER(), P('F4FBFF'), GLACE(); z = .92
    # carrosserie à facettes, montagnes en relief sur les flancs
    profil([(-.86, .66), (-.66, .43), (1.24, .43), (1.46, .58), (1.46, 1.04), (1.22, 1.22), (-.46, 1.22), (-.86, 1.06)], .46, T, chanfrein=.1, rond=.018)
    for s in (-1, 1):
        profil([(-.7, .66), (-.5, .9), (-.38, .8), (-.14, 1.08), (.1, .82), (.24, .92), (.46, .7), (.52, .62), (-.66, .62)], .024, T2, x=s * .234, chanfrein=0, rond=.008)
        for a, b, c in ((-.5, .9, .1), (-.14, 1.08, .15), (.24, .92, .08)): profil([(a - c * .72, b - c), (a - c * .3, b - c * .78), (a, b - c * 1.05), (a + c * .32, b - c * .78), (a + c * .78, b - c), (a, b + .006)], .034, N, x=s * .236, chanfrein=0, rond=.006)
    # joue sombre, évents et filet clair : la caisse se lit en trois plans
    profil([(.62, .46), (1.2, .46), (1.4, .6), (1.4, .98), (1.24, 1.1), (.96, 1.1)], .475, K, chanfrein=.02, rond=.01); [fente(1.0 + i * .1, .84 - i * .02, .242, .05, .3 - i * .04, T2, 26) for i in range(3)]; profil([(-.52, 1.195), (1.2, 1.195), (1.1, 1.255), (-.4, 1.255)], .3, T2, chanfrein=.02)
    # canon d'émail clair, manchon noir, gangue de glace et flocon
    tour([(1.4, .17), (3.5, .16)], T2, (0, 0, z), 'Y', 26); tour([(1.36, .2), (1.4, .235), (1.62, .235), (1.68, .2)], K, (0, 0, z), 'Y', 26); jonc(1.71, 0.06, .16, .2, A, z=z, n=26)
    tour([(3.42, .14), (3.46, .2), (3.9, .185), (4.0, .16), (4.0, .1), (3.7, .085), (3.7, 0)], A, (0, 0, z), 'Y', 24); flocon(3.66, z, .44, EMAIL('A6ECF6'), .034)
    al = Random(4)
    def cristal(c, d, k): tour([(-.05, 0), (0, .07), (.5, .06), (.62, .02), (.64, 0)], I, (0, 0, 0), 'Z', 6, rond=0, lisse=12).data.transform(Matrix.Translation(c) @ Vector((0, 0, 1)).rotation_difference(Vector(d)).to_matrix().to_4x4() @ Matrix.Scale(k, 4))
    for k in range(9): a = 2 * pi * k / 9 + .2; cristal((.12 * cos(a), 3.24 + .12 * al.random(), z + .12 * sin(a)), (cos(a) * .5, .8, sin(a) * .5), .38 + .22 * al.random())  # couronne derrière le flocon
    for s in (-1, 1): [cristal((s * .2, y, h), (s * .75, dy, dz), k) for y, h, dy, dz, k in ((1.3, .56, .5, -.35, .42), (1.36, .7, .8, .1, .5), (1.24, .46, .2, -.6, .34))]  # pousses de glace à l'avant de la caisse
    glacons([(.05, 3.62, z - .16, .36), (-.06, 3.42, z - .15, .27), (.02, 3.22, .62, .42), (-.05, 3.0, .62, .26), (.06, 2.78, .62, .33)], I, .055)
    # réglette de parfums sous le canon
    boite((0, 2.42, .66), (.2, 1.5, .13), K, .03); [boite((0, 1.82 + i * .165, .66), (.23, .14, .16), EMAIL(c), .03) for i, c in enumerate(('E8356F', '8BCB3F', 'F7C52E', '3E7BE8', 'E8356F', '8BCB3F', 'F7C52E', '3E7BE8'))]; [boite((0, y, .77), (.13, .1, .16), K, .02) for y in (1.74, 3.1)]
    # neige posée sur le canon et la carrosserie
    loft([(1.86, z + .15, .05, .12), (2.2, z + .165, .09, .2), (2.7, z + .16, .08, .18), (3.1, z + .16, .1, .2), (3.36, z + .15, .05, .12)], N, expo=2.1, n=12, arrondi=.02); loft([(-.8, 1.06, .1, .2), (-.6, 1.2, .1, .34), (-.3, 1.24, .08, .36), (-.12, 1.22, .04, .2)], N, expo=2.2, n=12, arrondi=.02)
    # crosse taillée, gros talon noir
    k = profil([(-.76, 1.12), (-1.5, 1.2), (-2.14, 1.2), (-2.2, 1.1), (-2.2, .12), (-2.0, .1), (-1.4, .5), (-.76, .56)], .36, T, chanfrein=.07, rond=.016); percer(k, profil([(-1.24, .9), (-1.84, .94), (-1.84, .52), (-1.5, .7), (-1.24, .74)], .8, gravure(0), chanfrein=0, rond=0)); profil([(-1.0, 1.06), (-1.9, 1.12), (-1.9, 1.02), (-1.0, .98)], .38, T2, chanfrein=.012)
    profil([(-2.16, 1.24), (-2.42, 1.22), (-2.5, .6), (-2.42, .0), (-2.16, .04)], .42, G(), chanfrein=.05); [boite((0, -2.46 + .02 * abs(i - 2), .2 + i * .2), (.36, .07, .05), K, .015) for i in range(5)]
    # esquimaux
    ecrin(.84, .74, K, .34)
    with piece('Chargeur'):
        for i, g in enumerate(('F28FB0', 'BFD98A', 'F6E3B0')):
            y = .59 + i * .25; loft([(-.4, y, .19, .28), (-.36, y, .215, .31), (.1, y, .215, .31)], P(g), 'Z', n=16, expo=3.2, sub=1, arrondi=.02); loft([(-.02, y, .235, .33), (.34, y, .235, .33), (.4, y, .2, .29)], P('4E2C1A'), 'Z', n=16, expo=3.2, sub=1, arrondi=.015)
            [boule((dx, y, -.03), .045, P('4E2C1A'), (1, 2.45, 1.2), 10) for dx in (-.09, .03, .1)]; boite((0, y, -.52), (.11, .035, .3), B('E3C48B'), .015)
    # armement : un pompon de laine
    boite((.232, .2, 1.02), (.014, .72, .12), FOND(), 0)
    with piece('Culasse'): axe_x(.22, .42, .042, A, .42, 1.02, 12); boule((.49, .42, 1.02), .11, matiere('tricot', 'D8393F'), seg=16)
    # bloc-lunette, thermomètre sur le flanc gauche, neige
    profil([(-.24, 1.2), (.98, 1.2), (.9, 1.5), (.78, 1.6), (-.06, 1.6), (-.2, 1.5)], .3, T, chanfrein=.05, rond=.014); grande_lunette(-.6, 1.3, 1.72, .16, T2, K, '8CF0F2', (.1, .62), 1.6, 1.45, gorge=G())
    axe_x(-.31, -.12, .1, K, .36, 1.72, 16); axe_x(-.33, -.3, .07, A, .36, 1.72, 16); loft([(.7, 1.9, .06, .14), (.98, 1.94, .1, .26), (1.22, 1.93, .07, .2)], N, expo=2.1, n=12, arrondi=.02)
    boite((-.162, .34, 1.4), (.03, .72, .13), P('F6ECD8'), .02); axe_x(-.2, -.17, .052, EMAIL('E8252F'), .02, 1.4, 14); tige((-.186, .04, 1.4), (-.186, .42, 1.4), .02, EMAIL('E8252F'), 8); tige((-.184, .42, 1.4), (-.184, .64, 1.4), .02, VERRE('BFEFF8'), 8); [boite((-.18, .14 + i * .08, 1.44), (.012, .012, .035), K, 0) for i in range(7)]
    poignee_pistolet(G(), K, T2, garde_z=.42, plaquettes=T)


# ------------------------------------------------------------------ 5. Noël
def grelot(c, r):
    """Grelot doré, fendu."""
    x, y, z = c; O = OR(); boule(c, r, O, seg=14); tore(c, r * .98, r * .12, O, 'Z', 14, 5); boite((x, y, z - r * .72), (r * 1.3, r * .24, r * .5), FOND(), 0); boule((x, y, z - r * .5), r * .2, FOND(), seg=6)


def houx(c, mat, k=1.):
    """Deux feuilles à piquants et trois baies, sur le flanc gauche."""
    for sens in (-1, 1):
        pts = [(0, 0), (.09, .07), (.13, .045), (.2, .09), (.25, .055), (.36, .0), (.25, -.055), (.2, -.09), (.13, -.045), (.09, -.07)]; f = nouvelles(lambda: (profil(pts, .022, mat, chanfrein=0, rond=.006), boite((-.013, .16, 0), (.012, .3, .014), EMAIL('7CC46A'), 0)))
        deplacer(f, Matrix.Translation(c) @ Matrix.Rotation(radians(18 if sens > 0 else 162), 4, 'X') @ Matrix.Scale(k, 4))
    for y, z in ((0, .035), (-.035, -.03), (.035, -.03)): boule((c[0] - .02, c[1] + y * k, c[2] + z * k), .036 * k, EMAIL('E0202E'), seg=10)


@arme('PereFouettard', budget=16000, viseur=1.72, bouche=(0, 4.1, .94), position=(0.98, -1.46, -2.12), tenue=(5, 4, -2), gauche=sous(1.72, .42), recharge='droit',
      pivots={'Chargeur': (0, .84, .34), 'Culasse': (.28, .25, 1.02)}, optique=(-.66, 1.24, 1.72, .15))
def pere_fouettard():  # la liste des pas-sages : canon en sucre d'orge, laque rouge, fourrure blanche, parchemin cacheté, sac de charbon en chargeur et botte en guise de crosse
    R, O, K, A, N, F, I = EMAIL('B5182A'), OR(), NOIR(), ACIER(), P('F4FBFF'), matiere('pelage', 'F1EDE6'), GLACE('BFEFFA'); z = .94
    # caisse de traîneau : laque rouge, filets d'or, côtes d'ivoire
    profil([(-.78, .64), (-.6, .44), (1.1, .44), (1.28, .6), (1.28, 1.06), (1.06, 1.22), (-.42, 1.22), (-.78, 1.08)], .44, R, chanfrein=.1, rond=.022); boite((0, .24, 1.215), (.2, 1.3, .05), O, .02); fente(.3, .545, .222, 1.5, .035, O)
    for i in range(4): loft([(.46 + i * .2, .85, .56, .475), (.55 + i * .2, .85, .56, .475)], P('F6ECD8'), expo=4, n=24, sub=1, arrondi=.02)
    # fût sombre entre deux manchettes de fourrure
    loft([(1.26, .82, .56, .44), (1.8, .84, .5, .42), (2.3, .87, .42, .38)], B('5A2418'), expo=3); [loft([(y - .1, c, h, w), (y, c, h + .07, w + .07), (y + .1, c, h, w)], F, expo=2.3, n=22, arrondi=.05) for y, c, h, w in ((1.3, .84, .62, .5), (2.36, .88, .48, .44))]
    # canon en sucre d'orge, pavillon doré, neige et glaçons
    tour([(2.3, .15), (3.72, .14)], matiere('rayure', 'C4202B'), (0, 0, z), 'Y', 24); [jonc(y, 0.09, .13, .18, O, z=z, n=24) for y in (2.56, 3.02, 3.46)]
    tour([(3.62, .15), (3.68, .185), (3.8, .185), (3.94, .22), (4.06, .3), (4.1, .29), (4.06, .24), (3.9, .15), (3.7, .085), (3.7, 0)], O, (0, 0, z), 'Y', 26, rond=0, lisse=55)
    loft([(2.5, z + .15, .05, .14), (2.76, z + .165, .1, .24), (3.3, z + .16, .09, .22), (3.7, z + .19, .1, .24), (3.96, z + .24, .06, .16)], N, expo=2.1, n=12, arrondi=.02)
    glacons([(.04, 3.9, z - .19, .34), (-.07, 3.72, z - .16, .24), (.05, 3.3, z - .12, .4), (-.05, 3.14, z - .12, .28), (.02, 2.8, z - .12, .22)], I, .052)
    # patin de traîneau, roulé en volute
    v = [(0, 2.3, .52), (0, 2.6, .47), (0, 2.95, .47)] + [(0, 3.1 + (.2 - .034 * i) * sin(i * .62), .67 - (.2 - .034 * i) * cos(i * .62)) for i in range(6)]
    for s in (-1, 1): cable([(s * .13, y, h) for _, y, h in v], .034, O, 3, n=2); tige((s * .13, 2.62, .47), (s * .08, 2.62, .84), .024, O, 8)
    # parchemin déroulé sur le flanc gauche, cachet de cire
    L = matiere('liste', 'F3E0B4'); boite((-.236, .02, .84), (.02, .66, .44), L, .006)
    for h in (1.08, .62): cyl(-.33, .37, .055, L, x=-.262, z=h, n=14, rond=0); [boule((-.262, .02 + s * .39, h), .052, O, (1, 1, 1), 12) for s in (-1, 1)]
    axe_x(-.285, -.24, .085, EMAIL('D01F2D'), -.16, .7, 14); axe_x(-.294, -.28, .055, EMAIL('E8404A'), -.16, .7, 14)
    # botte de cuir : la semelle sert de talon
    C = CUIR('2B2126'); boyau([(-.72, .84, .52, .4), (-1.2, .84, .5, .38), (-1.7, .82, .56, .39), (-2.02, .7, .66, .4), (-2.12, .36, .62, .4), (-2.1, .06, .5, .38), (-2.08, -.18, .34, .32)], C, expo=2.6, sub=3, arrondi=.06); loft([(-.94, .84, .56, .46), (-.82, .84, .64, .53), (-.7, .84, .56, .46)], F, expo=2.3, n=22, arrondi=.05)
    boyau([(-2.36, 1.02, .16, .42), (-2.42, .5, .13, .43), (-2.38, .05, .12, .41), (-2.26, -.32, .1, .34)], G('3A2A22'), expo=4, sub=3, arrondi=.02); boite((0, -2.32, .98), (.38, .22, .26), G('3A2A22'), .03)
    loft([(-1.62, .82, .58, .42), (-1.5, .82, .57, .415)], CUIR('6B3A22'), sub=1, arrondi=.012); cotes(lambda s: bague(-.02, .02, .07, .1, O, axe='X', c=(s * .21, -1.56, .84), n=4)); [grelot((-.24, -1.56 + dy, .56), .06) for dy in (-.13, .02, .17)]
    # sac de charbon
    ecrin(.84, .66, K, .32); S = matiere('kraft', 'A98455')
    with piece('Chargeur'):
        loft([(-.66, .86, .5, .3), (-.54, .86, .66, .41), (-.32, .85, .7, .44), (-.12, .84, .48, .31), (-.01, .84, .35, .25), (.2, .84, .34, .25), (.33, .84, .48, .3)], S, 'Z', expo=2.4, n=20, sub=3, arrondi=.05); loft([(-.05, .84, .4, .29), (.03, .84, .4, .29)], CUIR('8A4B27'), 'Z', expo=2.4, n=18, sub=1, arrondi=.02)
        for x, y, h, r in ((.04, .68, .32, .1), (-.06, .86, .34, .12), (.05, 1.02, .32, .1)): boule((x, y, h), r, EMAIL('23242C'), (1, 1.1, .8), 6)
        cotes(lambda s: axe_x(s * .2, s * .226, .1, P('4A3325'), .85, -.34, 6))
    boite((.226, .2, 1.02), (.014, .5, .12), FOND(), 0)
    with piece('Culasse'): axe_x(.21, .4, .042, O, .42, 1.02, 12); grelot((.47, .42, 1.02), .1)
    # lunette rouge cerclée d'or, neige et houx
    grande_lunette(-.66, 1.24, 1.72, .15, R, O, '54D8EE', (.06, .62), 1.64, 1.5); [collier(y, 1.72, .155, O, 1.2, .12) for y in (-.08, .78)]; axe_z(1.84, 1.95, .09, O, 0, .34, 16)
    for a, b, c in ((-.6, -.26, .25), (.02, .24, .16), (.86, 1.2, .23)): loft([(a, 1.72 + c * .92, .05, c * .9), ((a + b) / 2, 1.72 + c + .02, .1, c * 1.25), (b, 1.72 + c * .92, .05, c * .9)], N, expo=2.1, n=12, arrondi=.02)
    houx((-.2, .34, 1.66), EMAIL('1F8A45'), 1.05)
    poignee_pistolet(B('5A2418'), O, O, garde_z=.42, plaquettes=C)


# ------------------------------------------------------------------ 6. foudre
COQ = [(.62, .72), (.5, .66), (.5, .56), (.5, .42), (.34, .22), (.2, .14), (.2, 0), (.1, 0), (.08, .14), (-.12, .22), (-.34, .26), (-.52, .44), (-.56, .68), (-.46, .9), (-.3, .92), (-.28, .74), (-.2, .6), (.02, .5), (.2, .62), (.26, .8), (.24, .92), (.32, .88), (.36, 1.), (.42, .9), (.5, .96), (.5, .84), (.54, .8)]
ECLAIR = [(.06, .34), (-.12, -.02), (.0, -.02), (-.08, -.34), (.14, .06), (.02, .06), (.12, .34)]


@arme('Paratonnerre', budget=18000, viseur=1.74, bouche=(0, 4.0, .92), position=(0.98, -1.44, -2.15), tenue=(5, 4, -2), gauche=devant(1.42, .04), recharge='droit',
      pivots={'Chargeur': (0, .72, .3), 'Culasse': (.3, .0, 1.0)}, optique=(-.62, .78, 1.74, .13))
def paratonnerre():  # la foudre en bouteille : grosse bobine bleue, arceaux de cuivre, isolateurs de verre, coq de girouette et bocal d'éclairs en chargeur
    O, C, W, K, E, L, V = OR(), CUIVRE_POLI(), B('8A3520'), NOIR(), EMAIL('1D62E8'), LUEUR('8FE4FF', 2.5), CRISTAL('63C8FF'); z = .92
    # chaudière dorée, cadran tourné vers le joueur
    tour([(-.6, .0), (-.6, .24), (-.54, .3), (-.3, .32), (.42, .32), (.5, .28)], O, (0, 0, z), 'Y', 28); jonc(-0.02, 0.36, .3, .338, K, z=z, n=28); [jonc(y, 0.06, .3, .355, C, z=z, n=28) for y in (-.22, .18)]
    tour([(-.64, 0), (-.64, .2), (-.6, .22)], P('F6ECD8'), (0, 0, z), 'Y', 24, rond=0); tore((0, -.63, z), .215, .03, C, 'Y', 26, 8); [boite((.15 * cos(a), -.645, z + .15 * sin(a)), (.012, .01, .045), K, 0, (0, 90 - degrees(a), 0)) for a in (radians(-30 + 30 * i) for i in range(9))]; tige((.02, -.655, z - .03), (-.09, -.655, z + .13), .012, EMAIL('E0202E'), 5); boule((0, -.655, z), .03, O, (1, .5, 1), 10)
    # grosse bobine : anneaux bleus, lueur entre les spires, flasques et arceaux
    cyl(.46, 2.34, .25, FOND(), z=z, n=18, rond=0); [tore((0, .66 + i * .164, z), .315, .062, E, 'Y', 22, 6) for i in range(11)]; [tore((0, .742 + i * .164, z), .29, .03, L, 'Y', 18, 4) for i in range(10)]
    for y in (.5, 2.44): tour([(y - .07, .2), (y - .07, .4), (y - .04, .43), (y + .04, .43), (y + .07, .4), (y + .07, .2)], O, (0, 0, z), 'Y', 28); tore((0, y, z), .43, .024, C, 'Y', 28, 6)
    for k in range(4): a = pi / 4 + pi / 2 * k; u = (cos(a), sin(a)); cable([(u[0] * r, y, z + u[1] * r) for y, r in ((.46, .4), (.62, .46), (1.05, .47), (1.47, .475), (1.9, .47), (2.32, .46), (2.48, .4))], .03, C, 2, n=2); [boule((u[0] * .42, y, z + u[1] * .42), .05, O, seg=10) for y in (.46, 2.48)]
    # nez : tiges de cuivre qui convergent, pointe de paratonnerre
    [cable([(cos(a) * r, y, z + sin(a) * r) for y, r in ((2.46, .33), (2.7, .3), (2.94, .17), (3.2, .06))], .024, C, 2, n=1) for a in (pi / 4 * i for i in range(8))]; tore((0, 2.72, z), .27, .026, O, 'Y', 22, 6); tour([(2.46, .17), (2.8, .12), (3.1, .035), (3.14, 0)], L, (0, 0, z), 'Y', 14, rond=0, lisse=80)
    boule((0, 3.24, z), .105, O, seg=16); cyl(3.2, 3.78, .036, O, z=z, n=12); tour([(3.38, .05), (3.42, .1), (3.48, .115), (3.54, .1), (3.58, .05)], V, (0, 0, z), 'Y', 16, rond=0, lisse=80); boule((0, 3.68, z), .05, C, seg=12); tour([(3.74, .03), (3.77, .065), (3.86, .04), (4.0, 0)], O, (0, 0, z), 'Y', 12, rond=0, lisse=40)
    # coq de girouette
    axe_z(1.33, 1.42, .05, O, 0, 2.44, 12); profil([(2.44 + .3 * y, 1.4 + .27 * h) for y, h in COQ], .034, OR('FFD064'), chanfrein=0, rond=0); tige((0, 2.2, 1.41), (0, 2.72, 1.41), .014, O, 6)
    # poignée avant tournée
    tour([(-.44, 0), (-.44, .09), (-.4, .13), (-.3, .14), (-.05, .115), (.2, .135), (.34, .15), (.4, .12)], W, (0, 1.42, 0), 'Z', 20, rond=0, lisse=60); axe_z(.36, .47, .17, O, 0, 1.42, 20); axe_z(-.48, -.42, .1, O, 0, 1.42, 16); boite((0, 1.42, .5), (.24, .3, .1), O, .03)
    # bocal d'éclairs
    profil([(-.52, .74), (-.4, .46), (.98, .46), (1.04, .62), (.5, .8)], .34, O, chanfrein=.05); ecrin(.72, .44, C, .34, .1)
    with piece('Chargeur'):
        tour([(-.4, 0), (-.4, .17), (-.34, .2), (.14, .2), (.2, .16), (.24, .15)], EMAIL('123A9C'), (0, .72, 0), 'Z', 22, rond=0, lisse=60); axe_z(-.47, -.36, .215, W, 0, .72, 22, .02); axe_z(.2, .34, .17, O, 0, .72, 20); tore((0, .72, -.33), .2, .024, O, 'Z', 22, 6); tore((0, .72, .14), .2, .022, O, 'Z', 22, 6)
        for s in (-1, 1): profil([(.72 + y * .85, -.1 + h * .62) for y, h in ECLAIR], .03, L, x=s * .2, chanfrein=0, rond=0)
        [tige((.2 * cos(a), .72 + .2 * sin(a), -.36), (.2 * cos(a), .72 + .2 * sin(a), .15), .016, O, 6) for a in (pi / 4, 3 * pi / 4, 5 * pi / 4, 7 * pi / 4)]
    # armement : manette à boule de verre
    boite((.31, -.02, 1.0), (.06, .56, .1), FOND(), .012)
    with piece('Culasse'): axe_x(.29, .46, .042, O, .14, 1.0, 12); boule((.52, .14, 1.0), .095, V, seg=16); tore((.45, .14, 1.0), .055, .02, O, 'X', 14, 6)
    # lunette dorée entre deux isolateurs de verre reliés à la bobine
    grande_lunette(-.62, .78, 1.74, .13, E, O, '4FC8FF', (.0, .34), 1.62, 1.45); [collier(y, 1.74, .135, O, 1.2, .12) for y in (-.12, .46)]
    for s in (-1, 1):
        axe_z(1.18, 1.36, .05, O, s * .27, .3, 12); boule((s * .27, .3, 1.46), .125, V, seg=18); tore((s * .27, .3, 1.36), .075, .024, C, 'Z', 16, 6); boule((s * .27, .3, 1.6), .035, O, seg=10); cable([(s * .27, .32, 1.6), (s * .3, .5, 1.62), (s * .33, .62, 1.45), (s * .3, .56, 1.25)], .018, C, 4, n=2)
    # crosse de laiton ouverte, appui et talon d'acajou
    cable([(0, -.56, 1.08), (0, -1.1, 1.12), (0, -1.7, 1.12), (0, -2.24, 1.08)], .06, O, 4); cable([(0, -.52, .76), (0, -1.0, .66), (0, -1.6, .42), (0, -2.24, .16)], .06, O, 4); loft([(-1.94, 1.13, .2, .24), (-1.5, 1.15, .24, .27), (-1.0, 1.13, .2, .24)], W, expo=2.4); cable([(0, -1.2, 1.06), (0, -1.36, .84), (0, -1.24, .7), (0, -1.42, .58)], .032, C, 4)
    loft([(1.24, -2.3, .18, .32), (.95, -2.34, .22, .36), (.4, -2.3, .2, .36), (.0, -2.28, .18, .32)], W, 'Z', expo=2.6); [loft([(h - .05, -2.3, .26, .38), (h + .05, -2.3, .26, .38)], O, 'Z', expo=2.8, sub=1, arrondi=.012) for h in (1.16, .1)]
    poignee_pistolet(W, O, C, garde_z=.5, plaquettes=B('6A2716'))
