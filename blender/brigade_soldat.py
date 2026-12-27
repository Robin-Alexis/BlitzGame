"""Les 4 armes du Soldat."""
from brigade_base import *


@arme('Plombier', viseur=1.2, bouche=(0, 2.95, .78), position=(.8, -1.25, -1.75), gauche=sous(1.9, .52), recharge='cote',
      pivots={'Chargeur': (-.3, 1.0, .78), 'Culasse': (.2, .95, .78)})
def plombier():  # Sten Mk II : un tube, un chargeur couché à gauche, une crosse en fil
    T, S = BLEUI(), NOIR(); z = .78
    cyl(-.7, 1.62, .215, T, z=z, n=28)
    tour([(-.86, 0), (-.86, .1), (-.8, .19), (-.7, .24), (-.6, .24)], S, (0, 0, z), 'Y', 24)
    for y in (-.5, -.42, .52): bague(y, y + .05, .2, .238, S, z=z, n=28)
    # rainure du levier d'armement
    boite((.205, .5, z + .02), (.035, 1.16, .1), FOND(), .012)
    boite((.2, -.1, z + .02), (.04, .12, .2), FOND(), .012)
    # manchon percé, canon, guidon
    tole_percee(1.6, 2.52, .185, S, z, 5, 4, .05, 24)
    cyl(1.5, 2.6, .12, ACIER(), z=z)
    canon(2.45, 2.98, .15, .085, ACIER(), z=z, bagues=[(2.58, .12, .195), (2.9, .1, .175)])
    bague(1.56, 1.72, .18, .245, S, z=z, n=12, rond=.014)
    profil([(2.3, z + .16), (2.52, z + .16), (2.46, 1.04), (2.36, 1.04)], .07, S, chanfrein=.012); guidon(2.41, 1.0, 1.2, S)
    for s in (-1, 1): profil([(2.28, z + .15), (2.54, z + .15), (2.5, 1.08), (2.32, 1.08)], .035, S, x=s * .11, chanfrein=.01)
    oeilleton(-.5, z + .2, S)
    # logement du chargeur, tourné vers la gauche
    bague(.7, 1.3, .2, .275, S, z=z, n=28, rond=.02)
    boite((-.42, 1.0, z), (.5, .5, .33), S, .05); boite((-.626, 1.0, z), (.1, .56, .39), T, .035)
    puits((-.678, 1.0, z), (.02, .38, .21))
    axe_z(z + .15, z + .3, .05, LAITON(), -.4, 1.0, 12)
    with piece('Chargeur'):
        c = boite((-1.2, 1.0, z), (1.75, .36, .2), S, .035)
        for i in range(5): boite((-.95 - i * .2, 1.0, z), (.05, .378, .214), T, .012)
        boite((-2.09, 1.0, z), (.1, .43, .27), T, .035)
        for i in range(2): balle((-.36, .87 + i * .012, z - .045 + i * .09), .042, .27)
    # boîtier de détente, sélecteur
    profil([(-.3, .6), (-.26, .4), (.58, .38), (.72, .5), (.72, .66), (-.3, .66)], .27, T, chanfrein=.04)
    axe_x(-.2, .2, .055, LAITON(), .42, .53, 14)
    for y in (-.12, .62): cotes(lambda s: vis((s * .13, y, .55), .045, ACIER(), 'X', s))
    # crosse en tube, poignée garnie de bois
    cable([(0, -.72, z), (0, -1.2, z + .03), (0, -1.95, z + .03), (0, -2.12, z - .08), (0, -2.12, .12), (0, -2.02, -.02), (0, -1.86, -.02), (0, -1.1, .1), (0, -.52, .26), (0, -.28, .42)], .066, T, 6)
    cable([(0, -1.46, z + .02), (0, -1.5, .5), (0, -1.46, .04)], .045, T, 4)
    boite((0, -2.19, .4), (.22, .1, 1.0), S, .045)
    loft([(.44, -.03, .38, .27), (.2, -.07, .36, .31), (-.15, -.14, .37, .33), (-.5, -.23, .36, .31), (-.62, -.26, .35, .28)], BOIS(), 'Z', expo=3)
    boite((0, -.265, -.63), (.27, .35, .06), T, .02, (4, 0, 0))
    for z_ in (-.36, .16): cotes(lambda s: vis((s * .152, -.12 + z_ * .24, z_), .05, LAITON(), 'X', s))
    pontet(T, ACIER(), z=.46)
    with piece('Culasse'):
        axe_x(.14, .46, .05, ACIER(), .98, z + .02, 14); boule((.48, .98, z + .02), .085, ACIER(), seg=16)
        boite((.17, .98, z + .02), (.08, .3, .085), ACIER(), .015)


@arme('Cadence', viseur=1.21, bouche=(0, 3.12, .8), position=(.8, -1.25, -1.72), gauche={'c': [0, 1.0, .22], 'axe': [.05, -.05, 1], 'bras': [-.35, -.85, -.6]}, recharge='droit',
      pivots={'Chargeur': (0, .98, .3), 'Culasse': (-.2, .8, .8)})
def cadence():  # MP 40 : tube, long chargeur droit, carter en bakélite, crosse repliable
    T, S, K = BLEUI(), NOIR(), BAKELITE(); z = .8
    cyl(-.72, 1.3, .215, T, z=z, n=28)
    tour([(-.86, 0), (-.86, .13), (-.8, .2), (-.72, .235), (-.6, .235)], S, (0, 0, z), 'Y', 24)
    for i in range(7):  # cannelures du tube
        a = pi * (.14 + .72 * i / 6); boite((.212 * cos(a), .55, z + .212 * sin(a)), (.03, .9, .03), S, .008, (0, -degrees(a), 0))
    # canon, écrou, barre d'appui, guidon
    tour([(1.24, .2), (1.3, .26), (1.46, .26), (1.54, .18)], S, (0, 0, z), 'Y', 10, rond=.015)
    canon(1.4, 3.14, .118, .072, ACIER(), z=z, bagues=[(1.62, .07, .155), (3.0, .22, .16)])
    profil([(1.5, .62), (1.62, .56), (2.42, .58), (2.5, .5), (2.6, .54), (2.6, .72), (1.5, .72)], .15, K, chanfrein=.03)
    bague(2.6, 2.86, .1, .17, S, z=z, n=20)
    profil([(2.6, z + .14), (2.86, z + .14), (2.79, 1.06), (2.67, 1.06)], .08, S, chanfrein=.014); guidon(2.73, 1.03, 1.21, S)
    for s in (-1, 1): profil([(2.62, z + .13), (2.84, z + .13), (2.8, 1.1), (2.68, 1.1)], .032, S, x=s * .12, chanfrein=.01)
    oeilleton(-.44, z + .19, S)
    # logement du chargeur
    profil([(.66, .64), (.72, .16), (1.24, .16), (1.32, .3), (1.34, .64)], .36, T, chanfrein=.05)
    for i in range(3): cotes(lambda s: boite((s * .182, .82 + i * .16, .4), (.02, .05, .36), S, .008))
    puits((0, .98, .152), (.22, .4, .02)); axe_x(.16, .24, .06, LAITON(), 1.2, .34, 14)
    with piece('Chargeur'):
        boite((0, .98, -.42), (.215, .38, 1.55), S, .035)
        for i in range(6): cotes(lambda s: boite((s * .1, .98, -.98 + i * .16), (.03, .3, .045), T, .012))
        cotes(lambda s: boite((s * .108, .98, .0), (.012, .1, .3), LAITON(), .004))
        boite((0, .98, -1.21), (.28, .46, .1), T, .035)
        for i in range(2): balle((-.03 + i * .06, .84 + i * .012, .34 + i * .05), .042, .27)
    # carter en bakélite, poignée, crosse dépliée
    profil([(-.78, .66), (-.74, .46), (-.3, .4), (.66, .4), (.7, .52), (.7, .7), (-.78, .7)], .42, K, chanfrein=.06)
    for y in (-.6, .5): cotes(lambda s: vis((s * .212, y, .55), .055, LAITON(), 'X', s))
    poignee_pistolet(S, T, ACIER(), plaquettes=K, garde_z=.42)
    axe_x(-.26, .26, .13, S, -.72, .54, 18)
    for s in (-1, 1): cable([(s * .215, -.74, .54), (s * .215, -1.4, .44), (s * .215, -2.05, .32)], .05, T, 4)
    loft([(.88, -2.12, .16, .3), (.7, -2.08, .17, .46), (.3, -2.03, .14, .5), (-.1, -2.1, .17, .46), (-.32, -2.16, .15, .3)], S, 'Z', expo=3)
    # levier d'armement à gauche
    boite((-.205, .42, z + .04), (.03, .95, .08), FOND(), .01)
    with piece('Culasse'):
        cable([(-.18, .82, z + .04), (-.36, .82, z + .04), (-.42, .78, z + .05), (-.44, .68, z + .06)], .045, ACIER(), 4)
        boite((-.2, .82, z + .04), (.05, .22, .07), ACIER(), .012)


@arme('Camembert', viseur=1.34, bouche=(0, 3.2, .8), position=(.82, -1.28, -1.72), gauche=sous(1.84, .44), recharge='tambour',
      pivots={'Chargeur': (0, 1.02, .0), 'Culasse': (0, .7, 1.06)})
def camembert():  # Thompson 1928 : canon à ailettes, tambour, bois rouge
    T, S, W = BLEUI(), NOIR(), B('A8451F'); z = .8
    # boîtier usiné
    profil([(-.9, .56), (-.74, .46), (.42, .44), (1.16, .44), (1.16, .98), (1.08, 1.04), (-.42, 1.04), (-.9, .84)], .42, T, chanfrein=.05)
    profil([(-.6, .5), (.5, .47), (.5, .6), (-.6, .62)], .46, S, chanfrein=.02)
    boite((.2, .72, .82), (.035, .46, .17), FOND(), .01)
    # canon à ailettes et compensateur fendu
    tour([(1.1, .2), (1.16, .235), (1.26, .235), (1.3, .15)], S, (0, 0, z), 'Y', 20)
    pts = [(1.2, .12)]
    for i in range(11):
        y = 1.34 + i * .082; pts += [(y, .12), (y, .21 - i * .004), (y + .04, .21 - i * .004), (y + .04, .12)]
    tour(pts + [(2.6, .12), (2.6, .1)], ACIER(), (0, 0, z), 'Y', 24, rond=0)
    c = canon(2.52, 3.22, .18, .095, S, z=z, bagues=[(2.6, .12, .21)], n=24)
    percer(c, *rangee(4, lambda i: boite((0, 2.76 + i * .11, z + .16), (.5, .05, .2), gravure(0), .01)))
    profil([(2.52, z + .15), (2.72, z + .15), (2.68, 1.12), (2.58, 1.12)], .08, S, chanfrein=.015); guidon(2.63, 1.09, 1.34, S)
    # garde-main en bois, embout
    loft([(1.38, .52, .34, .36), (1.6, .5, .4, .42), (1.85, .5, .37, .39), (2.1, .51, .4, .42), (2.34, .54, .3, .34)], W, expo=3)
    boite((0, 1.4, .55), (.41, .07, .32), S, .03)
    # poignée et crosse en bois rouge
    poignee_pistolet(W, S, ACIER(), incl=.28, larg=.36, bas=-.66, stries=0, doigts=True, garde_z=.44)
    crosse([(-.76, .86, .5, .34), (-1.05, .86, .44, .34), (-1.45, .84, .24, .37), (-1.9, .84, .04, .4), (-2.3, .84, -.1, .4)], W, S)
    cotes(lambda s: vis((s * .19, -1.02, .66), .07, LAITON(), 'X', s))
    # hausse, levier d'armement sur le dessus, sélecteurs
    boite((0, .36, 1.045), (.12, .95, .02), FOND(), .006)
    boite((0, -.62, 1.02), (.26, .3, .1), S, .025); profil([(-.74, 1.04), (-.56, 1.04), (-.6, 1.185), (-.7, 1.185)], .16, S, chanfrein=.02)
    tore((0, -.65, 1.34), .15, .02, S, 'Y', 32, 8)
    for y in (-.18, .12): axe_x(-.29, -.2, .07, LAITON(), y, .62, 16); boite((-.27, y - .08, .67), (.04, .18, .05), LAITON(), .012, (30, 0, 0))
    with piece('Culasse'):
        axe_z(1.0, 1.14, .055, ACIER(), 0, .7, 14); tour([(0, .06), (.03, .11), (.1, .12), (.13, .09), (.13, 0)], ACIER(), (0, .7, 1.13), 'Z', 18)
    # tambour de 50 : axe parallèle au canon, rosace emboutie devant
    puits((0, 1.02, .436), (.3, .5, .02))
    with piece('Chargeur'):
        D, c = P('2C3A52'), (0, 1.02, -.1)
        tour([(-.27, 0), (-.27, .16), (-.25, .5), (-.22, .555), (.22, .555), (.25, .5), (.27, .16), (.27, 0)], D, c, 'Y', 40, rond=.02)
        for y in (-.2, .0, .2): bague(y - .022, y + .022, .54, .58, BLEUI(), c=c, n=40)
        for i in range(8):
            a = 2 * pi * i / 8; boite((c[0] + .32 * cos(a), c[1] + .262, c[2] + .32 * sin(a)), (.24, .03, .055), BLEUI(), .012, (0, -degrees(a), 0))
            boite((c[0] + .32 * cos(a), c[1] - .262, c[2] + .32 * sin(a)), (.24, .03, .055), BLEUI(), .012, (0, -degrees(a), 0))
        tour([(.2, .14), (.29, .13), (.3, .08), (.3, 0)], LAITON(), c, 'Y', 20); boite((0, c[1] + .32, c[2]), (.3, .05, .07), LAITON(), .018, (0, 35, 0))
        tour([(-.31, 0), (-.31, .09), (-.29, .13), (-.2, .14)], LAITON(), c, 'Y', 20)
        boite((0, 1.02, .4), (.24, .42, .22), S, .03)
        for i in range(2): balle((-.03 + i * .06, .88 + i * .012, .5 + i * .03), .045, .28)


@arme('Tempete', viseur=1.36, bouche=(0, 3.18, .74), position=(.82, -1.28, -1.72), gauche=sous(1.72, .5), recharge='droit',
      pivots={'Chargeur': (0, .82, .3), 'Culasse': (-.2, .8, .88)})
def tempete():  # StG 44 : tôle emboutie, chargeur courbe, crosse en bois droite
    T, S, W = BLEUI(), NOIR(), B('9C5426'); z = .74
    # boîtier supérieur embouti, avec ses nervures
    profil([(-.78, .62), (1.2, .62), (1.2, .98), (1.1, 1.08), (-.62, 1.08), (-.78, 1.0)], .38, T, chanfrein=.09)
    for s in (-1, 1):
        boite((s * .192, .25, .96), (.03, 1.5, .06), T, .014); boite((s * .192, -.12, .74), (.03, .9, .05), T, .014)
    boite((.196, .62, .84), (.03, .44, .16), FOND(), .01)
    profil([(-.7, .66), (-.62, .42), (.62, .4), (.7, .5), (.7, .66)], .35, S, chanfrein=.045)
    # logement du chargeur
    profil([(.54, .66), (.56, .18), (1.1, .14), (1.2, .3), (1.22, .66)], .33, T, chanfrein=.04)
    for i in range(3): cotes(lambda s: boite((s * .168, .7 + i * .16, .4), (.02, .05, .32), S, .008))
    puits((0, .83, .149), (.215, .42, .02)); axe_x(-.23, -.15, .065, LAITON(), .62, .42, 14)
    # garde-main en tôle percée, tube d'emprunt des gaz
    g = profil([(1.18, .56), (1.3, .5), (2.1, .5), (2.24, .6), (2.24, .94), (2.14, 1.02), (1.18, 1.02)], .42, S, chanfrein=.09)
    percer(g, *rangee(5, lambda i: tour([(-1, .05), (1, .05)], gravure(0), (0, 1.42 + i * .16, .86), 'X', 12, rond=0)))
    for i in range(5): cotes(lambda s: boite((s * .212, 1.4 + i * .17, .64), (.02, .06, .2), T, .01))
    cyl(2.2, 2.72, .075, T, z=.96); tour([(2.66, .1), (2.7, .12), (2.86, .12), (2.9, .06), (2.98, .05), (2.98, 0)], S, (0, 0, .96), 'Y', 16)
    canon(2.1, 3.2, .12, .072, ACIER(), z=z, bagues=[(3.06, .22, .165), (2.36, .08, .15)])
    profil([(2.62, z - .1), (2.92, z - .1), (2.92, 1.06), (2.62, 1.06)], .17, S, chanfrein=.03)
    guidon(2.77, 1.05, 1.36, S)
    for s in (-1, 1): profil([(2.66, 1.04), (2.88, 1.04), (2.83, 1.24), (2.71, 1.24)], .032, S, x=s * .12, chanfrein=.01)
    boite((0, -.46, 1.1), (.22, .22, .12), S, .02); oeilleton(-.46, 1.14, S)
    boite((0, .78, 1.1), (.2, .5, .07), S, .02); profil([(.62, 1.12), (1.0, 1.12), (.66, 1.18), (.6, 1.18)], .16, S, chanfrein=.015)
    # poignée et crosse
    poignee_pistolet(S, T, ACIER(), plaquettes=W, garde_z=.4)
    crosse([(-.72, 1.02, .56, .34), (-1.05, 1.02, .5, .34), (-1.45, 1.0, .34, .36), (-1.85, .98, .16, .38), (-2.26, .97, .04, .38)], W, S)
    boite((0, -.76, .79), (.4, .12, .5), S, .04)
    cotes(lambda s: vis((s * .165, -1.0, .78), .07, LAITON(), 'X', s))
    boite((-.196, .42, .9), (.02, .92, .07), FOND(), .008)
    with piece('Culasse'):
        axe_x(-.44, -.16, .048, ACIER(), .8, .9, 14); boule((-.45, .8, .9), .075, ACIER(), seg=14); boite((-.2, .8, .9), (.04, .24, .06), ACIER(), .012)
    with piece('Chargeur'):  # courbe en segments
        dev, der = [], []
        for i in range(9):
            t = i / 8; a = .55 * t; cx = .83 + 1.55 * (1 - cos(a)) * 1.25; cz = .36 - 1.62 * t
            nrm = (cos(a), sin(a) * .9); dev.append((cx + .2 * nrm[0], cz + .2 * nrm[1])); der.append((cx - .2 * nrm[0], cz - .2 * nrm[1]))
        profil(dev + der[::-1], .2, S, chanfrein=.03, rond=.012)
        for i in range(1, 8):
            m = ((dev[i][0] + der[i][0]) / 2, (dev[i][1] + der[i][1]) / 2); cotes(lambda s: boite((s * .1, *m), (.025, .3, .045), T, .01, (degrees(.55 * i / 8) * 1, 0, 0)))
        m = ((dev[-1][0] + der[-1][0]) / 2, (dev[-1][1] + der[-1][1]) / 2); boite((0, m[0] + .01, m[1] - .02), (.27, .5, .1), T, .03, (degrees(.55), 0, 0))
        for i in range(2): balle((-.03 + i * .06, .68 + i * .012, .4 + i * .05), .045, .32)
