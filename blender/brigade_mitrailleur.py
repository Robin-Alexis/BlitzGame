"""Les 2 mitrailleuses du Mitrailleur."""
from brigade_base import *


@arme('GrosseMarthe', viseur=1.92, bouche=(0, 3.75, .8), position=(1.1, -1.75, -2.05), gauche={'c': [-.56, 1.62, 1.38], 'axe': [-.08, .96, -.22], 'bras': [-.45, -.3, -.85]}, recharge='bande',
      pivots={'Capot': (0, 1.08, 1.24), 'Chargeur': (-.74, .55, .45), 'Culasse': (.27, .2, .7)})
def grosse_marthe():  # Browning 1917 : énorme manchon à eau, bande de toile, caisse à munitions
    O, T, S = P('6B7A3C'), BLEUI(), NOIR(); z = .86
    # manchon à eau
    tour([(1.1, 0), (1.1, .34), (1.18, .47), (1.32, .51), (3.12, .51), (3.26, .47), (3.36, .38), (3.36, 0)], O, (0, 0, z), 'Y', 36, rond=.02)
    for y in (1.3, 2.2, 3.06): bague(y - .055, y + .055, .49, .545, LAITON(), z=z, n=36, rond=.014)
    for i in range(10):  # rivets des cerclages
        a = 2 * pi * i / 10
        for y in (1.3, 3.06): boule((.545 * cos(a), y, z + .545 * sin(a)), .028, LAITON(), seg=8)
    canon(3.3, 3.8, .16, .1, S, z=.8, bagues=[(3.42, .12, .23), (3.7, .12, .2)])
    # bouchon de remplissage, vidange et tuyau de vapeur
    axe_z(z + .46, z + .62, .1, LAITON(), .0, 2.72, 12); axe_z(z + .6, z + .66, .13, LAITON(), .0, 2.72, 6)
    axe_z(z - .64, z - .44, .08, LAITON(), 0, 2.86, 12)
    cable([(0, 2.86, .24), (.06, 2.84, .1), (.2, 2.4, .1), (.24, 1.7, .22), (.2, 1.15, .36)], .06, G('3A3F2A'), 5)
    # guidon
    profil([(2.9, 1.36), (3.14, 1.36), (3.08, 1.5), (2.96, 1.5)], .27, S, chanfrein=.02); profil([(2.95, 1.48), (3.09, 1.48), (3.05, 1.7), (2.99, 1.7)], .07, S, chanfrein=.012); guidon(3.02, 1.68, 1.92, S)
    for s in (-1, 1): boite((s * .125, 3.02, 1.58), (.035, .1, .22), S, .012)
    # boîtier riveté
    profil([(-.86, .46), (1.18, .42), (1.18, 1.2), (-.7, 1.2), (-.86, 1.06)], .5, S, chanfrein=.045)
    for s in (-1, 1):
        profil([(-.72, .54), (.98, .5), (.98, .9), (-.72, .9)], .03, T, x=s * .258, chanfrein=.012)
        for y in (-.62, -.1, .42, .9):
            for h in (.58, .84): boule((s * .275, y, h), .03, ACIER(), seg=8)
    boite((0, .68, 1.06), (.56, .56, .15), FOND(), .012)
    tour([(-1.12, 0), (-1.12, .1), (-1.08, .15), (-.94, .17), (-.84, .2)], LAITON(), (0, 0, .82), 'Y', 18)
    with piece('Capot'):
        profil([(-.16, 1.2), (1.12, 1.2), (1.12, 1.3), (.98, 1.38), (.1, 1.38), (-.16, 1.3)], .47, T, chanfrein=.045)
        for i in range(3): boite((0, .25 + i * .22, 1.385), (.3, .07, .03), S, .01)
        axe_x(-.27, .27, .065, LAITON(), 1.08, 1.24, 14); boite((0, -.2, 1.27), (.2, .12, .07), LAITON(), .02)
        hausse(.02, 1.36, S, .32, .28); boite((0, -.04, 1.5), (.2, .05, .04), S, .01)
    # poignée de transport décalée à gauche
    for y in (1.34, 1.94): cable([(-.24, y, 1.28), (-.42, y, 1.37), (-.56, y, 1.4)], .055, S, 4)
    loft([(1.2, 1.4, .15, .15), (1.62, 1.41, .19, .19), (2.06, 1.4, .15, .15)], BOIS(), x=-.56, expo=2.2)
    # caisse à munitions (part avec la bande)
    boite((-.34, .55, .36), (.3, .5, .1), S, .025); boite((-.3, .55, .52), (.08, .34, .4), S, .02)
    with piece('Chargeur'):
        boite((-.76, .55, .46), (.5, .92, .74), O, .045); boite((-.76, .55, .86), (.54, .96, .1), O, .03)
        for y in (.22, .88): boite((-.76, y, .46), (.515, .05, .75), S, .012)
        boite((-1.018, .55, .52), (.012, .5, .2), P('F2C230'), .004); rangee(3, lambda i: boite((-1.026, .4 + i * .15, .52), (.008, .05, .12), S, .003))
        boite((-1.02, .55, .82), (.05, .2, .12), LAITON(), .015)
        cable([(-.76, .22, .92), (-.76, .26, 1.03), (-.76, .84, 1.03), (-.76, .88, .92)], .028, S, 4)
        # bande de toile et ses cartouches
        ch = [(-.62, .93), (-.6, 1.08), (-.5, 1.19), (-.37, 1.17), (-.27, 1.09), (-.16, 1.07), (-.05, 1.07), (.06, 1.07)]
        cable([(x, .68, h - .03) for x, h in ch], .03, matiere('cuir', 'C9B27A'), 4); cable([(x, .52, h - .03) for x, h in ch], .03, matiere('cuir', 'C9B27A'), 4)
        for x, h in ch: balle((x, .36, h), .05, .56, n=9)
    # poignée, détente, levier d'armement
    poignee_pistolet(S, T, ACIER(), plaquettes=BOIS(), garde_z=.42)
    boite((.262, .5, 1.0), (.02, .7, .07), FOND(), .006)
    with piece('Culasse'): axe_x(.24, .5, .05, ACIER(), .78, 1.0, 12); boule((.52, .78, 1.0), .09, ACIER(), seg=14)


@arme('ScieSauteuse', viseur=1.54, bouche=(0, 3.5, .82), position=(.95, -1.4, -1.8), gauche=sous(1.72, .47), recharge='bande',
      pivots={'Capot': (0, 1.1, 1.0), 'Chargeur': (-.5, .62, .6), 'Culasse': (.22, .85, .74)})
def scie_sauteuse():  # MG 42 : manchon ajouré, tambour et crosse rouge brun, bipied
    T, S, R = BLEUI(), NOIR(), P('8C3A25'); z = .82
    # manchon à fenêtres et canon visible au travers
    m = profil([(1.08, .6), (2.86, .62), (2.96, .7), (2.96, .98), (2.86, 1.04), (1.08, 1.04)], .4, T, chanfrein=.07)
    percer(m, *rangee(6, lambda i: boite((0, 1.36 + i * .26, .83), (.9, .185, .24), gravure(0), .05, seg=2)))
    percer(m, *rangee(6, lambda i: boite((0, 1.36 + i * .26, 1.05), (.2, .185, .2), gravure(0), .05, seg=2)))
    cyl(1.0, 3.0, .125, ACIER(), z=z, n=20)
    # cache-flamme en cloche
    tour([(2.92, .13), (2.98, .22), (3.1, .22), (3.14, .16), (3.22, .155), (3.46, .25), (3.52, .25), (3.52, .19), (3.32, .11), (3.1, .1), (3.1, 0)], S, (0, 0, z), 'Y', 24)
    bague(3.0, 3.08, .2, .24, ACIER(), z=z)
    # guidon, hausse
    profil([(2.6, 1.02), (2.86, 1.02), (2.76, 1.3), (2.66, 1.3)], .1, S, chanfrein=.02); guidon(2.71, 1.28, 1.54, S)
    boite((0, 1.42, 1.06), (.22, .42, .06), S, .02); hausse(1.3, 1.08, S, .26, .28)
    # bipied
    boite((0, 2.42, .58), (.3, .22, .12), S, .03); axe_x(-.2, .2, .06, LAITON(), 2.42, .54, 12)
    for s in (-1, 1):
        cable([(s * .1, 2.42, .54), (s * .2, 2.48, .2), (s * .42, 2.6, -.55)], .055, S, 4)
        boite((s * .305, 2.535, -.14), (.12, .08, .6), S, .025, (9, 16 * -s, 0)); boite((s * .44, 2.62, -.6), (.18, .28, .08), S, .03, (-4, 0, 0))
    # boîtier et capot
    profil([(-.76, .58), (-.6, .48), (1.02, .46), (1.14, .56), (1.14, 1.0), (-.76, 1.0)], .42, S, chanfrein=.05)
    for s in (-1, 1): boite((s * .212, -.05, .82), (.03, 1.1, .06), T, .014)
    boite((0, .62, .99), (.44, .5, .05), FOND(), .012)
    with piece('Capot'):
        profil([(-.34, 1.0), (1.14, 1.0), (1.14, 1.1), (1.02, 1.18), (-.2, 1.18), (-.34, 1.1)], .43, T, chanfrein=.05)
        for s in (-1, 1): boite((s * .11, .36, 1.185), (.05, 1.05, .035), T, .014)
        axe_x(-.24, .24, .06, ACIER(), 1.1, 1.02, 12); boite((0, -.38, 1.06), (.22, .1, .1), S, .025)
    # tambour de bande à gauche
    boite((-.28, .62, .84), (.2, .5, .22), S, .03)
    with piece('Chargeur'):
        c = (-.6, 0, .66)
        tour([(.22, 0), (.22, .2), (.26, .34), (.34, .4), (.92, .4), (1.02, .34), (1.1, .2), (1.13, 0)], R, c, 'Y', 32, rond=.02)
        for y in (.42, .84): bague(y - .035, y + .035, .39, .425, S, c=(c[0], y, c[2]) if 0 else (c[0], 0, c[2]), n=32)
        tour([(1.08, .1), (1.17, .1), (1.17, 0)], LAITON(), c, 'Y', 6)
        cable([(-.86, .42, .96), (-.92, .44, 1.1), (-.92, .82, 1.1), (-.86, .84, .96)], .03, S, 4)
        boite((-.34, .62, .9), (.22, .46, .14), S, .025)
        for i in range(4): balle((-.32 + i * .1, .42, 1.0 + .02 * sin(i)), .042, .46, n=8)
    # crosse en queue de poisson, poignée
    boyau([(-.66, .77, .42, .36), (-1.0, .78, .34, .3), (-1.35, .74, .42, .3), (-1.75, .66, .72, .33), (-2.12, .6, 1.0, .35)], R)
    boyau([(-2.08, .6, 1.02, .37), (-2.2, .6, 1.02, .37)], S, sub=1, arrondi=.03)
    bague(-.74, -.62, .22, .27, ACIER(), z=.77, n=20)
    poignee_pistolet(S, T, ACIER(), plaquettes=R, garde_z=.46)
    boite((.214, .4, .72), (.02, 1.1, .08), FOND(), .008)
    with piece('Culasse'): axe_x(.18, .42, .05, ACIER(), .86, .72, 12); boite((.45, .86, .7), (.09, .13, .22), ACIER(), .03)


# Place de l'arme : le tireur se tient 4,2 studs derrière le pivot (0, 1.8, -.07), son œil 1,35 plus haut, l'arme exactement parallèle à son regard ; position et tenue en découlent.
@arme('Mitrailleuse', viseur=1.28, bouche=(0, 6.15, -.07), position=(-.11, -1.074, -1.768), tenue=(3.2, 0, -6), recharge='poste', coudeG=(-1.75, -1.5, -3.3), coudeD=(1.45, -1.5, -3.3), sansVisee=True,
      droite={'c': [.42, -.02, 0], 'axe': [0, 0, 1], 'bras': [.3, -.86, -.4], 'genre': 'poignee'}, pivots={'Capot': (0, 2.06, .36), 'Chargeur': (-.84, 1.59, -.13), 'Culasse': (.34, 1.3, .1)})
def moulin_a_paroles():  # mitrailleuse de position, sur son pied : manchon à ailettes, bouclier bas pour dégager la vue, poignées en bêche
    O, F, S, T = P('66734A'), P('525E3C'), NOIR(), BLEUI(); z = -.07
    # canon : bague de culasse, manchon à ailettes, cache-flamme
    tour([(2.5, 0), (2.5, .30), (2.58, .36), (2.8, .36), (2.86, .27), *[(2.86 + i * .3 + a, r) for i in range(7) for a, r in ((0, .25), (.05, .335), (.15, .335), (.2, .25))], (4.96, .27)], O, (0, 0, z), 'Y', 32, rond=.012)
    jonc(2.69, .1, .35, .385, LAITON(), z=z, n=32); canon(4.94, 6.15, .16, .12, S, z=z, bagues=[(5.06, .2, .38), (5.32, .06, .2)], n=28)
    tour([(5.68, .15), (5.74, .23), (6.1, .3), (6.15, .3), (6.15, .22), (5.96, .125)], S, (0, 0, z), 'Y', 28); jonc(6.0, .07, .27, .315, LAITON(), z=z, n=28)
    profil([(4.98, .27), (5.18, .27), (5.12, .5), (5.02, .5)], .1, S, chanfrein=.02); guidon(5.07, .48, .62, S)
    # boîtier : flancs renforcés, rivets, fenêtre d'éjection
    profil([(.45, -.27), (2.55, -.27), (2.55, .37), (.45, .37)], .68, O, chanfrein=.07)
    for s in (-1, 1):
        profil([(.56, -.2), (2.44, -.2), (2.44, -.02), (.56, -.02)], .05, F, x=s * .345, chanfrein=.018)
        for y in (.68, 1.12, 2.0, 2.36): boule((s * .372, y, -.11), .036, ACIER(), seg=10)
        for y in (.62, 2.42): boule((s * .335, y, .2), .036, ACIER(), seg=10)
    boite((.335, 1.62, .16), (.04, .62, .18), FOND(), .01); boite((.36, 1.3, .1), (.03, 1.0, .07), FOND(), .008)
    # couloir d'alimentation, sous le capot
    boite((0, 1.6, .345), (.52, .84, .07), S, .015); boite((0, 1.6, .375), (.44, .74, .03), FOND(), .006)
    with piece('Capot'):
        profil([(1.08, .37), (2.12, .37), (2.12, .45), (2.0, .53), (1.2, .53), (1.08, .47)], .58, F, chanfrein=.04)
        for i in range(3): boite((0, 1.42 + i * .2, .535), (.36, .07, .03), S, .01)
        axe_x(-.33, .33, .072, LAITON(), 2.06, .4, 14); boite((0, 1.07, .43), (.24, .1, .09), LAITON(), .02); boite((0, 1.6, .365), (.4, .7, .02), S, .006)
    hausse(.82, .36, S, .2, .3); boite((0, .74, .46), (.22, .04, .05), S, .012)
    # berceau et tourillons : c'est par là que l'arme tient sur son pied
    boite((0, 1.8, -.4), (.96, 1.0, .2), S, .05)
    for s in (-1, 1): profil([(1.44, -.46), (2.16, -.46), (2.08, -.02), (1.96, .1), (1.64, .1), (1.52, -.02)], .13, S, x=s * .42, chanfrein=.03); tour([(0, 0), (0, .17), (s * .05, .17), (s * .08, .12), (s * .08, 0)], ACIER(), (s * .485, 1.8, z), 'X', 20)
    # bouclier : deux tôles rabattues vers le tireur, basses au milieu ; chacune est dessinée dans le plan (y, z) puis mise en place
    for s in (-1, 1):
        def tole():
            profil([(0, -.69), (1.12, -.69), (1.3, -.45), (1.3, .3), (1.08, .52), (.42, .52), (.26, .34), (0, .34)], .1, O, chanfrein=.03); boite((0, .72, -.62), (.16, 1.0, .07), F, .02); boite((0, 1.24, -.08), (.16, .07, .66), F, .02)
            for y, h in ((.2, -.52), (1.12, -.5), (1.14, .2), (.5, .42)): cotes(lambda q: boule((q * .05, y, h), .042, ACIER(), seg=10))
            if s < 0: [tour([(-.045 + .01 * k, 0), (-.045 + .01 * k, r), (-.05 - .012 * k, r - .012), (-.05 - .012 * k, 0)], m, (0, .74, -.06), 'X', 28, rond=0) for k, (r, m) in enumerate(((.27, P('E2B23A')), (.19, F), (.1, P('E2B23A'))), 1)]
        deplacer(nouvelles(tole), Matrix.Translation((s * .2, 2.66, 0)) @ Matrix.Rotation(radians(-104 * s), 4, 'Z'))
    # arrière : plaque, deux barres, poignées en bêche, détente à palette sous les pouces
    boite((0, .43, .04), (.74, .08, .84), S, .04)
    for a, b in ((-.26, -.24), (.26, -.24), (-.26, .3), (.26, .3)): vis((a, .39, b), .055, LAITON(), 'Y', -1)
    for h in (-.42, .48): boite((0, .4, h), (1.02, .12, .11), S, .03)
    for s in (-1, 1):
        for h, k in ((-.42, -.46), (.48, .53)): cable([(s * .42, .42, h), (s * .42, .2, h), (s * .42, .06, k), (s * .42, -.04, k)], .051, S, 5)
        loft([(-.44, 0, .22, .22), (-.26, 0, .27, .26), (.03, 0, .285, .275), (.32, 0, .27, .26), (.51, 0, .22, .22)], BOIS(), 'Z', expo=2.1, x=s * .42)
        for h, d in ((-.47, -1), (.54, 1)): tour([(0, .13), (.05 * d, .12), (.09 * d, .07), (.09 * d, 0)], LAITON(), (s * .42, 0, h), 'Z', 20)
    boite((0, .19, .26), (.15, .44, .09), S, .025); profil([(-.06, .16), (.0, .16), (.0, .42), (-.06, .42)], .4, P('C9503C'), chanfrein=.02); rangee(3, lambda i: boite((0, -.064, .21 + i * .08), (.3, .02, .03), P('E0705A'), .008))
    # caisse à cartouches et sa console, à gauche
    boite((-.52, 1.59, -.5), (.56, .7, .07), S, .025)
    with piece('Chargeur'):
        boite((-.84, 1.59, -.13), (.66, 1.02, .68), F, .045); boite((-.84, 1.59, .24), (.72, 1.08, .1), O, .03)
        for y in (1.24, 1.94): boite((-.84, y, -.13), (.675, .05, .69), S, .012)
        boite((-.84, 1.074, -.1), (.42, .012, .26), P('F2C230'), .004); rangee(4, lambda i: boite((-.975 + i * .09, 1.066, -.1), (.045, .008, .17), S, .003))
        boite((-1.19, 1.59, .2), (.05, .2, .12), LAITON(), .015); cable([(-1.0, 1.22, .28), (-1.0, 1.26, .43), (-1.0, 1.92, .43), (-1.0, 1.96, .28)], .035, S, 5)
        ch = [(-.66, .27), (-.64, .41), (-.55, .51), (-.43, .49), (-.34, .42), (-.23, .4), (-.12, .4), (-.01, .4)]
        for y in (1.46, 1.66): cable([(x, y, h - .035) for x, h in ch], .03, matiere('cuir', 'C9B27A'), 4)
        for x, h in ch: balle((x, 1.3, h), .052, .6, n=9)
    # levier d'armement, à droite
    with piece('Culasse'): axe_x(.3, .56, .048, ACIER(), 1.3, .1, 12); boule((.6, 1.3, .1), .085, P('C9503C'), seg=14)
