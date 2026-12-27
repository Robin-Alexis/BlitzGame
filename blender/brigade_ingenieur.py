"""L'arme de l'Ingénieur."""
from brigade_base import *


@arme('Etincelle', viseur=1.775, bouche=(0, 2.9, .82), position=(.9, -1.62, -1.9), gauche=devant(1.42, .06), recharge='droit',
      pivots={'Chargeur': (0, .86, .3), 'Culasse': (0, .62, 1.34)})
def etincelle():  # sèche-cheveux de salon : turbine corail, bobine de cuivre, deux électrodes, grosse pile en chargeur
    C, E, CU, K, A, F = P('F0755C'), P('F6ECD8'), CUIVRE(), NOIR(), ACIER(), LUEUR('8CF4FF', 2.5); z = .82; T = (0, -.3, 1.02)
    # turbine ronde posée de côté, ouïes d'aération
    tour([(-.31, 0), (-.31, .26), (-.285, .4), (-.2, .5), (-.07, .54), (.07, .54), (.2, .5), (.285, .4), (.31, .26), (.31, 0)], C, T, 'X', 36, rond=0, lisse=60)
    bague(-.045, .045, .52, .562, E, axe='X', c=T, n=36, rond=.012)
    for s in (-1, 1):
        axe_x(s * .29, s * .33, .285, E, T[1], T[2], 28); axe_x(s * .31, s * .336, .235, K, T[1], T[2], 26, rond=0); axe_x(s * .32, s * .365, .075, CU, T[1], T[2], 16)
        for i in range(8): a = pi * i / 4 + .2; o = boite((0, 0, 0), (.03, .19, .035), E, .008); o.data.transform(Matrix.Translation((s * .338, T[1] + .152 * cos(a), T[2] + .152 * sin(a))) @ Matrix.Rotation(a + .35, 4, 'X'))
    # buse fuselée, jonc chromé
    loft([(-.1, .92, .74, .5), (.35, .9, .72, .52), (.85, .85, .6, .48), (1.3, .82, .5, .42)], C, expo=2.7, n=24); loft([(1.26, .82, .54, .46), (1.42, .82, .5, .43)], E, expo=2.6, n=24, sub=1, arrondi=.02)
    cotes(lambda s: loft([(-.02, .93, .05, .05), (.4, .92, .07, .06), (1.18, .84, .03, .05)], A, x=s * .245, n=10, arrondi=.01))
    # bobine de cuivre sur céramique, électrodes et arc électrique
    tour([(1.36, .19), (2.34, .165)], E, (0, 0, z), 'Y', 20, rond=0); [tore((0, 1.53 + i * .088, z), .213 - .003 * i, .038, CU, 'Y', 20, 6) for i in range(9)]
    for y, r in ((1.45, .27), (2.35, .245)): cyl(y - .035, y + .035, r, K, z=z, n=24)
    tour([(2.36, .15), (2.42, .15), (2.5, .1), (2.5, 0)], K, (0, 0, z), 'Y', 18)
    for s in (-1, 1): cable([(0, 2.34, z + s * .13), (0, 2.48, z + s * .27), (0, 2.68, z + s * .3), (0, 2.84, z + s * .19)], .038, CU, 4); boule((0, 2.86, z + s * .175), .066, A, seg=12)
    cable([(0, 2.86, z + .14), (.05, 2.87, z + .075), (-.05, 2.85, z + .03), (.045, 2.87, z - .03), (-.045, 2.85, z - .08), (0, 2.86, z - .14)], .02, F, 2, n=1)
    # logement et pile
    profil([(.58, .62), (.62, .2), (1.12, .2), (1.16, .62)], .36, K, chanfrein=.045); puits((0, .87, .195), (.24, .4, .015))
    with piece('Chargeur'):
        boite((0, .87, -.14), (.29, .47, .84), E, .035); boite((0, .87, -.4), (.302, .482, .34), C, .035); boite((0, .87, -.6), (.32, .5, .07), K, .02)
        for s in (-1, 1):  # éclair en relief
            profil([(.92, .16), (.78, -.06), (.87, -.06), (.8, -.27), (.98, -.0), (.89, -.0), (.98, .16)], .02, CU, x=s * .15, chanfrein=0, rond=.003)
        axe_z(.27, .34, .055, A, 0, .76, 14); axe_z(.27, .34, .075, A, 0, .99, 6)
    # interrupteur à couteau : la culasse
    boite((0, .55, 1.24), (.26, .86, .06), E, .02); cotes(lambda s: boite((s * .08, .24, 1.29), (.03, .14, .1), CU, .01))
    with piece('Culasse'): cotes(lambda s: boite((s * .08, .62, 1.31), (.028, .16, .15), CU, .01)); axe_x(-.21, .21, .05, K, .62, 1.4, 14)
    # visée : œilleton sur la turbine, tige à l'avant
    boite((0, -.3, 1.585), (.18, .2, .08), K, .02); tore((0, -.3, 1.775), .15, .02, K, 'Y', 32, 8); boite((0, 1.34, 1.32), (.05, .09, .58), K, .014); guidon(1.34, 1.59, 1.775, K)
    # poignée avant, crosse de tube et cordon tissé
    loft([(.6, 1.42, .3, .27), (.36, 1.42, .28, .25), (.1, 1.42, .33, .29), (-.16, 1.4, .27, .25), (-.42, 1.38, .32, .28)], K, 'Z', expo=2.5)
    cable([(0, -.76, 1.06), (0, -1.2, 1.06), (0, -1.96, 1.02)], .058, A, 4); cable([(0, -.72, .82), (0, -1.25, .6), (0, -1.96, .34)], .05, A, 4)
    loft([(1.16, -1.96, .16, .28), (.7, -2.0, .19, .34), (.2, -1.94, .16, .28)], C, 'Z', expo=2.6); [tore((0, -1.04 - .1 * i, 1.058 - .004 * i), .1, .047, G('5B3B2A'), 'Y', 16, 6) for i in range(7)]
    cable([(.06, -1.66, .97), (.12, -1.72, .8), (.06, -1.62, .56), (.02, -1.6, .36), (0, -1.6, .2)], .036, G('5B3B2A'), 5); tour([(-.02, .05), (.02, .085), (.13, .1), (.15, .08), (.15, 0)], E, (0, -1.6, .22), 'Z', 14).data.transform(Matrix.Translation((0, -1.6, .22)) @ Matrix.Rotation(pi, 4, 'X') @ Matrix.Translation((0, 1.6, -.22)))
    cotes(lambda s: axe_z(-.03, .09, .018, A, s * .045, -1.6, 8))
    poignee_pistolet(K, A, C, garde_z=.52, plaquettes=E)
