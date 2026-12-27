"""Les 2 armes du Démolisseur : le goûter et le barbecue."""
from brigade_base import *

CREME, HETRE = lambda: P('F3E7CF'), lambda: B('C98B4E')


def baguette(x, z, y0, y1, r, n=14):
    """Baguette bien cuite : croûte dorée et trois coups de lame."""
    C = matiere('pain', 'C98436'); L = y1 - y0
    loft([(y0, z, r * 1.5, r * 1.5), (y0 + L * .12, z, r * 2, r * 2), (y0 + L * .7, z, r * 1.96, r * 1.96), (y0 + L * .88, z, r * 1.42, r * 1.42), (y1, z, r * .5, r * .5)], C, expo=2, n=n, sub=3, arrondi=.02, x=x)
    for i in range(3):  # grignes : fentes claires en biais
        for a in (-62, 62): o = boule((0, 0, 0), .1, P('F6DFAF'), (.42, 1.25, .3), 10); o.data.transform(Matrix.Translation((x, y0 + L * (.44 + .17 * i), z)) @ Matrix.Rotation(radians(a), 4, 'Y') @ Matrix.Translation((0, 0, r * (.93 - .1 * i))) @ Matrix.Rotation(radians(28), 4, 'Z'))


@arme('QuatreHeures', viseur=2.58, bouche=(0, 3.2, .86), position=(1.15, -2.12, -2.3), gauche={'c': [0, .92, 1.9], 'axe': [-.05, .97, -.2], 'bras': [-.6, -.3, -.8]}, recharge='tubes', pivots={'Chargeur': (0, 2.0, .86)})
def quatre_heures():  # la boîte à goûter : une boîte à pain en fer, quatre baguettes prêtes à partir, une pendule arrêtée sur quatre heures
    E, V, N, A, W, S = CREME(), matiere('vichy', '2F6FB5'), P('27446E'), ACIER(), HETRE(), NOIR(); z, d = .86, .3
    # boîte émaillée, façade à quatre trous
    loft([(.56, z, 1.3, 1.3), (2.76, z, 1.3, 1.3)], E, expo=5.5, n=36, sub=2, arrondi=.05)
    f = loft([(2.72, z, 1.38, 1.38), (2.96, z, 1.38, 1.38)], N, expo=5.5, n=36, sub=1, arrondi=.035)
    percer(f, *[tour([(2.5, .245), (3.2, .245)], gravure(0), (sx * d, 0, z + sz * d), 'Y', 22, rond=0) for sx in (-1, 1) for sz in (-1, 1)])
    for sx in (-1, 1):
        for sz in (-1, 1): bague(2.9, 3.0, .235, .29, A, x=sx * d, z=z + sz * d, n=26, rond=.012); tour([(2.762, 0), (2.762, .24), (2.772, .24), (2.772, 0)], FOND(), (sx * d, 0, z + sz * d), 'Y', 20, rond=0)
    # torchon à carreaux noué autour, sangle, attaches
    loft([(.98, z, 1.345, 1.345), (1.78, z, 1.345, 1.345)], V, expo=5.5, n=36, sub=1, arrondi=.012)
    for s in (-1, 1):
        profil([(1.0, .72), (1.76, .72), (1.5, .3), (1.36, .16), (1.24, .34)], .035, V, x=s * .688, chanfrein=0, rond=.008)
        for y in (.76, 2.52): boite((s * .665, y, z + .16), (.06, .2, .3), A, .02); boite((s * .69, y, z + .06), (.05, .13, .14), A, .015)
    loft([(2.08, z, 1.335, 1.335), (2.2, z, 1.335, 1.335)], CUIR('8A4B27'), expo=5.5, n=36, sub=1, arrondi=.01); boite((-.68, 2.14, z), (.045, .18, .16), LAITON(), .015)
    # bloc arrière et pendules
    loft([(-.74, z, .76, .7), (-.46, z, 1.08, 1.04), (.1, z, 1.2, 1.2), (.62, z, 1.2, 1.2)], N, expo=4, n=28)
    for s in (-1, 1):
        axe_x(s * .54, s * .64, .37, A, .12, z, 32); axe_x(s * .6, s * .652, .315, P('F5F2EC'), .12, z, 32)
        for i in range(12): a = radians(30 * i); L = .075 if i % 3 == 0 else .04; boite((s * .656, .12 + s * (.275 - L / 2) * sin(a), z + (.275 - L / 2) * cos(a)), (.016, .026 if i % 3 else .036, L), S, 0, (-s * 30 * i, 0, 0))
        a = radians(120); boite((s * .664, .12 + s * .075 * sin(a), z + .075 * cos(a)), (.018, .045, .2), P('D62828'), .004, (-s * 120, 0, 0)); boite((s * .672, .12, z + .1), (.018, .035, .26), S, .004); axe_x(s * .64, s * .69, .046, LAITON(), .12, z, 12)
    # poignée de bois, anneau de visée
    cable([(0, .26, 1.4), (0, .32, 1.78), (0, .48, 1.9), (0, 1.36, 1.9), (0, 1.52, 1.78), (0, 1.56, 1.46)], .062, A, 5); loft([(.52, 1.9, .19, .19), (.92, 1.9, .23, .22), (1.32, 1.9, .19, .19)], W, expo=2.1)
    boite((0, 2.56, 1.53), (.24, .2, .1), S, .025); tige((0, 2.56, 1.5), (0, 2.56, 2.35), .036, S); axe_z(1.72, 1.8, .07, LAITON(), 0, 2.56, 12); tore((0, 2.56, 2.58), .24, .024, S, 'Y', 36, 8); tige((0, 2.56, 2.33), (0, 2.56, 2.56), .012, S, 6); boule((0, 2.56, 2.558), .024, P('D62828'), seg=10)
    # réveil : deux timbres de laiton et leur marteau, sous les yeux du joueur
    for s in (-1, 1): q = nouvelles(lambda: (tour([(0, .225), (.05, .22), (.13, .16), (.175, .07), (.18, 0)], LAITON(), (0, 0, 0), 'Z', 22, rond=0, lisse=60), axe_z(-.14, .03, .03, A, 0, 0, 8), boule((0, 0, .19), .035, A, seg=8))); deplacer(q, Matrix.Translation((s * .3, -.02, 1.53)) @ Matrix.Rotation(radians(s * 24), 4, 'Y'))
    tige((0, -.02, 1.4), (0, -.02, 1.72), .02, A, 6); axe_x(-.09, .09, .05, A, -.02, 1.72, 12)
    # crosse à coussin
    profil([(-.62, z + .1), (-1.5, z + .06), (-1.5, z - .2), (-.62, z - .24)], .3, W, chanfrein=.06); loft([(1.36, -1.58, .22, .42), (1.1, -1.6, .3, .5), (.62, -1.6, .3, .5), (.36, -1.58, .22, .42)], V, 'Z', expo=2.8)
    poignee_pistolet(S, S, P('D62828'), garde_z=.34, plaquettes=W)
    with piece('Chargeur'):  # le plateau et ses quatre baguettes
        boite((0, 2.3, z), (1.02, .07, 1.02), matiere('kraft', 'C79A63'), .02)
        for sx in (-1, 1):
            for sz in (-1, 1): baguette(sx * d, z + sz * d, 2.24, 3.34, .205)


def saucisse(a, b, r, mat, n=12):
    """Saucisse : boyau légèrement courbé, bouts pincés."""
    a, b = Vector(a), Vector(b); d = b - a; L = d.length
    o = tour([(-.03, 0), (-.02, r * .3), (.02, r * .75), (.09, r), (L - .09, r), (L - .02, r * .75), (L + .02, r * .3), (L + .03, 0)], mat, (0, 0, 0), 'Z', n, rond=0, lisse=80); o.data.transform(Matrix.Translation(a) @ Vector((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4()); return o


@arme('Barbecue', viseur=1.98, bouche=(0, 3.0, .92), position=(1.1, -1.75, -2.05), gauche=devant(1.5, -.02), recharge='disque',
      pivots={'Chargeur': (-.04, .3, 1.0)})
def barbecue():  # barbecue boule couché sur le flanc : couvercle à saucisses, cheminée à charbon en guise de canon
    N, A, W, S, BR, SA = P('363C49'), ACIER(), HETRE(), NOIR(), LUEUR('FF6A1A', 2.5), P('A9472B'); z, R = 1.0, .56; c = (0, .3, z)
    # cuve, cerclage, braises et grille
    tour([(-.03, 0), (-.03, R * .97)] + [(R * sin(a), R * cos(a)) for a in (radians(9 * i) for i in range(1, 10))] + [(R, 0)], N, c, 'X', 34, rond=0, lisse=60)
    bague(-.055, .045, R - .03, R + .045, A, axe='X', c=c, n=38, rond=.014); tour([(-.075, 0), (-.075, .3), (-.06, .47), (-.028, .49), (-.028, 0)], BR, c, 'X', 26, rond=0, lisse=80)
    for i in range(-3, 4): h = .13 * i; q = (.5 ** 2 - h * h) ** .5; tige((-.105, .3 - q, z + h), (-.105, .3 + q, z + h), .013, A, 6)
    axe_x(R - .03, R + .035, .17, A, .3, z, 24); [axe_x(R, R + .042, .036, FOND(), .3 + .1 * cos(a), z + .1 * sin(a), 10, rond=0) for a in (.78, 2.35, 3.93, 5.5)]
    with piece('Chargeur'):  # couvercle bombé, poignée de hêtre, trois saucisses dedans
        g = [radians(9 * i) for i in range(1, 10)]
        tour([(-R + .05, 0)] + [(-(R - .05) * sin(a), (R - .05) * cos(a)) for a in reversed(g[:-1])] + [(-.065, R - .05), (-.065, R + .005)] + [(-R * sin(a), R * cos(a)) for a in g[:-1]] + [(-R, 0)], N, c, 'X', 34, rond=0, lisse=60)
        cable([(-.44, .3, z + .24), (-.72, .3, z + .25), (-.79, .3, z + .16), (-.79, .3, z - .16), (-.72, .3, z - .25), (-.44, .3, z - .24)], .032, A, 4); axe_z(z - .17, z + .17, .068, W, -.785, .3, 16)
        for h in (-.19, 0, .19): q = .3 if h else .37; saucisse((-.21, .3 - q, z + h), (-.21, .3 + q, z + h), .08, SA)
        o = axe_x(-.035, .03, .1, A, 0, 0, 16); o.data.transform(Matrix.Translation((-R * .72, .3 + R * .52, z + R * .46)) @ Vector((-1, 0, 0)).rotation_difference(Vector((-.72, .52, .46))).to_matrix().to_4x4())
    # cheminée à charbon : tôle percée, feu dedans, bouche épaisse
    tole_percee(.62, 2.68, .335, A, .92, 6, 4, .058, 28); cyl(.66, 2.64, .262, BR, z=.92, n=22, rond=0)
    for y in (.8, 2.6): bague(y - .06, y + .06, .3, .372, S, z=.92, n=30, rond=.014)
    tour([(2.6, .33), (2.64, .4), (2.96, .4), (3.02, .36), (3.02, .25), (2.7, .23), (2.7, 0)], S, (0, 0, .92), 'Y', 30, rond=.014); tour([(2.69, 0), (2.69, .22), (2.72, .18), (2.74, 0)], BR, (0, 0, .92), 'Y', 18, rond=0)
    # thermomètre du couvercle (vers le joueur), fourchette et saucisse en guidon
    tour([(-.04, .17), (.05, .17), (.06, .13), (.06, 0)], A, (0, .02, 1.6), 'Y', 24, rond=.01); boite((0, .06, 1.48), (.12, .12, .2), S, .02); tour([(-.052, 0), (-.052, .135), (-.03, .135), (-.03, 0)], CREME(), (0, .02, 1.6), 'Y', 24, rond=0)
    for i in range(-3, 4): a = radians(35 * i); boite((.108 * sin(a), -.036, 1.6 + .108 * cos(a)), (.012, .014, .04), P('D62828') if i > 1 else S, 0, (0, degrees(a), 0))
    o = boite((0, 0, .045), (.016, .016, .12), P('D62828'), 0); o.data.transform(Matrix.Translation((0, -.04, 1.6)) @ Matrix.Rotation(radians(42), 4, 'Y'))
    boite((0, 2.8, 1.34), (.34, .14, .1), S, .02); cotes(lambda s: tige((s * .13, 2.8, 1.36), (s * .13, 2.8, 2.12), .016, A, 6)); saucisse((-.24, 2.8, 1.8), (.24, 2.8, 1.8), .058, SA)
    # crosse de hêtre et lanière
    cyl(-.62, -.2, .2, A, z=.9, n=20, rond=.02); boyau([(-.56, .9, .3, .27), (-.95, .86, .26, .23), (-1.4, .78, .42, .27), (-1.92, .7, .66, .32)], W); boyau([(-1.88, .7, .68, .34), (-1.98, .695, .68, .34)], S, sub=1, arrondi=.03); tore((0, -1.99, 1.06), .1, .026, CUIR('7A4526'), 'X', 18, 6)
    poignee_pistolet(S, S, P('D62828'), garde_z=.42, plaquettes=W); boite((0, .28, .47), (.3, .95, .14), S, .03)
    # poignée avant
    boite((0, 1.5, .5), (.26, .56, .16), S, .03); loft([(.46, 1.5, .28, .24), (.24, 1.5, .32, .29), (.0, 1.48, .27, .25), (-.24, 1.46, .32, .29), (-.44, 1.45, .28, .26)], W, 'Z', expo=2.2)
