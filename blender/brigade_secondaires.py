"""Les 5 armes secondaires."""
from brigade_base import *


def chargeur_poignee(incl, bas, haut=.46, larg=.17, prof=.24, mat=None, talon=None):
    """Chargeur logé dans la poignée ; rend la direction de sortie."""
    f = lambda z: -incl * 1.25 * (haut - z) / (haut - bas)
    loft([(z, f(z) - .02, prof, larg) for z in (.34, 0, -.3, bas - .02)], mat or NOIR(), 'Z', expo=5, sub=1, arrondi=.012)
    loft([(bas - .015, f(bas) - .01, .39, .31), (bas - .09, f(bas - .09) - .01, .4, .32)], talon or NOIR(), 'Z', expo=4, sub=1, arrondi=.02)
    for i in range(2): balle((-.025 + i * .05, f(.34) - .14 + i * .012, .33 + i * .045), .042, .26, n=9)


@arme('Notaire', viseur=1.2, bouche=(0, 2.02, .88), position=(.87, -1.67, -2.77), tenue=(11, 0, 0), recharge='pistolet', pivots={'Culasse': (0, 0, .9), 'Chargeur': (0, -.1, -.1)}, glisse=(.27, -.62))
def notaire():  # Walther P38 : canon apparent, glissière ouverte, plaquettes de bakélite
    T, S, K = BLEUI(), NOIR(), BAKELITE(); z = .88
    profil([(-.54, .72), (-.5, .52), (-.24, .44), (.74, .44), (1.1, .52), (1.18, .62), (1.18, .74), (-.54, .74)], .3, S, chanfrein=.04)
    canon(.7, 2.04, .125, .072, ACIER(), z=z, bagues=[(1.96, .1, .145)]); profil([(1.0, .6), (1.5, .64), (1.56, .72), (1.56, .8), (1.0, .8)], .2, T, chanfrein=.03)
    profil([(1.78, z + .1), (1.98, z + .1), (1.93, 1.09), (1.85, 1.09)], .07, S, chanfrein=.012); guidon(1.89, 1.07, 1.2, S)
    with piece('Culasse'):
        for s in (-1, 1): profil([(-.3, .73), (1.2, .73), (1.24, .8), (1.2, .92), (.5, .98), (-.3, .98)], .075, T, x=s * .14, chanfrein=.02)
        profil([(-.56, .74), (.4, .74), (.4, 1.04), (.3, 1.09), (-.4, 1.09), (-.58, .98)], .335, T, chanfrein=.06)
        for s in (-1, 1): rangee(5, lambda i: boite((s * .169, -.46 + i * .075, .88), (.025, .035, .22), S, .008, (12, 0, 0)))
        hausse(-.32, 1.07, S, .07, .17); boite((.165, .22, .97), (.03, .26, .1), FOND(), .01); axe_x(-.21, -.16, .055, P('D62828'), -.18, .97, 12)
    profil([(-.5, .74), (-.66, .92), (-.72, 1.0), (-.62, 1.02), (-.52, .94)], .1, S, chanfrein=.02)
    poignee_pistolet(S, S, ACIER(), incl=.27, larg=.29, plaquettes=K, garde_z=.44, garde_y=(.2, .7))
    for s in (-1, 1): axe_x(s * .165, s * .19, .075, LAITON(), -.16, .22, 18); axe_x(s * .185, s * .2, .045, P('A5202A'), -.16, .22, 12)   # sceau du notaire
    with piece('Chargeur'): chargeur_poignee(.27, -.62)


@arme('Facteur', viseur=1.24, bouche=(0, 2.0, .9), position=(.87, -1.67, -2.77), tenue=(11, 0, 0), recharge='pistolet', pivots={'Culasse': (0, 0, .92), 'Chargeur': (0, -.1, -.1)}, glisse=(.17, -.62))
def facteur():  # TT-33 : glissière pleine, poignée droite, enveloppe en médaillon
    T, S, K = M('66727F'), NOIR(), P('3B2A20'); z = .92
    profil([(-.52, .72), (-.46, .5), (-.22, .45), (.72, .45), (1.1, .56), (1.72, .64), (1.8, .7), (1.8, .75), (-.52, .75)], .3, S, chanfrein=.04)
    canon(1.4, 2.0, .105, .066, ACIER(), z=z)
    with piece('Culasse'):
        o = profil([(-.6, .74), (1.86, .74), (1.9, .82), (1.88, 1.06), (1.8, 1.12), (-.46, 1.12), (-.6, 1.04)], .34, T, chanfrein=.07, rond=.02)
        bague(1.84, 1.93, .1, .16, S, z=z, n=20); boite((.165, .5, 1.0), (.03, .4, .13), FOND(), .012)
        for s in (-1, 1):
            rangee(7, lambda i: boite((s * .17, -.48 + i * .07, .9), (.022, .034, .24), S, .008)); boite((s * .171, .95, .84), (.012, 1.2, .025), S, .003)
        hausse(-.38, 1.1, S, .07, .17); profil([(1.62, 1.1), (1.8, 1.1), (1.75, 1.15), (1.67, 1.15)], .06, S, chanfrein=.01); guidon(1.71, 1.13, 1.24, S)
    profil([(-.5, .74), (-.62, .9), (-.72, .96), (-.64, 1.04), (-.5, .98)], .1, S, chanfrein=.02)
    poignee_pistolet(S, S, ACIER(), incl=.17, larg=.29, plaquettes=K, garde_z=.44, garde_y=(.2, .7))
    for s in (-1, 1):  # enveloppe
        boite((s * .172, -.1, .1), (.02, .2, .14), LAITON(), .012); boite((s * .184, -.055, .125), (.01, .11, .018), S, .002, (-35, 0, 0)); boite((s * .184, -.145, .125), (.01, .11, .018), S, .002, (35, 0, 0))
    with piece('Chargeur'): chargeur_poignee(.17, -.62)


@arme('GrosMot', viseur=1.36, bouche=(0, 2.62, 1.0), position=(.9, -1.72, -2.82), tenue=(9, 0, 0), recharge='barillet', pivots={'Barillet': (-.06, .45, .56), 'Chien': (0, -.26, .86), 'Balles': (0, .1, .84)}, cachees=('Balles',))
def gros_mot():  # Colt Python : bande ventilée, contrepoids sous le canon, grosse crosse en noyer
    T, S, W = M('4A6C96'), NOIR(), B('8A4522'); z = 1.0; c = .84
    # canon carré, bande ventilée, contrepoids
    profil([(.9, .7), (2.46, .7), (2.56, .8), (2.56, 1.12), (.9, 1.12)], .25, T, chanfrein=.06, rond=.02)
    r = boite((0, 1.72, 1.19), (.14, 1.66, .14), T, .02); percer(r, *rangee(4, lambda i: boite((0, 1.16 + i * .36, 1.165), (.5, .22, .06), gravure(0), .02)))
    tour([(2.3, 0), (2.3, .115), (2.62, .115), (2.62, .075), (2.36, .07), (2.36, 0)], ACIER(), (0, 0, z), 'Y', 20)
    profil([(2.2, 1.24), (2.5, 1.24), (2.44, 1.36), (2.38, 1.36)], .045, P('E0352B'), chanfrein=.01)
    # carcasse à fenêtre
    k = profil([(-.42, .74), (-.36, .5), (-.1, .42), (.88, .42), (.98, .56), (.98, 1.24), (.0, 1.26), (-.2, 1.18), (-.4, .98)], .32, T, chanfrein=.05)
    percer(k, boite((0, .45, c), (1, .68, .6), gravure(0), .02)); hausse(.02, 1.23, S, .06, .15)
    for y, h in ((-.2, .62), (.72, .48)): cotes(lambda s: vis((s * .16, y, h), .045, ACIER(), 'X', s))
    boite((-.18, -.06, .92), (.06, .16, .1), S, .02)
    with piece('Barillet'):
        b = tour([(.13, .0), (.13, .26), (.16, .285), (.7, .285), (.76, .25), (.76, 0)], T, (0, 0, c), 'Y', 36, rond=.008)
        percer(b, *[deplacer([tour([(.36, 0), (.36, .03), (.42, .062), (.95, .062), (.95, 0)], gravure(0), (0, 0, 0), 'Y', 12, rond=0)], Matrix.Translation((.3 * cos(a), 0, c + .3 * sin(a))))[0] for a in [pi / 6 + i * pi / 3 for i in range(6)]])
        for i in range(6):
            a = pi / 2 + i * pi / 3; x, h = .165 * cos(a), c + .165 * sin(a)
            tour([(.1, 0), (.1, .066), (.135, .066)], LAITON(), (x, 0, h), 'Y', 12, rond=0); tour([(.095, 0), (.095, .024), (.101, .024)], CUIVRE(), (x, 0, h), 'Y', 8, rond=0); tour([(.74, .06), (.765, .06), (.765, 0)], FOND(), (x, 0, h), 'Y', 12, rond=0)
        cyl(.74, 1.36, .034, ACIER(), z=c, n=10); cyl(1.26, 1.4, .05, ACIER(), z=c, n=10); boite((-.03, .82, .7), (.09, .1, .36), T, .02)
    with piece('Chien'): profil([(-.34, .78), (-.18, .78), (-.16, 1.06), (-.24, 1.12), (-.38, 1.2), (-.5, 1.22), (-.44, 1.12), (-.34, 1.02)], .1, S, chanfrein=.02)
    boyau([(-.14, .7, .46, .3), (-.24, .38, .4, .32), (-.28, .02, .4, .34), (-.36, -.36, .46, .37), (-.48, -.72, .54, .38)], W, sub=3, expo=2.8)
    for s in (-1, 1): axe_x(s * .15, s * .18, .08, LAITON(), -.24, .26, 18)
    pontet(T, ACIER(), .14, .68, .42, -.06, talon=-.16)
    with piece('Balles'):
        for i in range(6): a = pi / 2 + i * pi / 3; balle((.165 * cos(a), .1, c + .165 * sin(a)), .06, .56, n=10)
        tour([(-.02, 0), (-.02, .1), (.0, .12), (.02, .25), (.13, .25), (.15, .2)], S, (0, 0, c), 'Y', 20); tour([(-.22, 0), (-.22, .09), (-.18, .11), (-.02, .09)], P('D62828'), (0, 0, c), 'Y', 14)


@arme('Burette', viseur=1.28, bouche=(0, 2.7, .84), position=(.78, -1.2, -1.72), gauche={'c': [0, .9, .16], 'axe': [.05, -.05, 1], 'bras': [-.35, -.85, -.6]}, recharge='droit',
      pivots={'Chargeur': (0, .86, .3), 'Capot': (-.06, .4, 1.06), 'Culasse': (.24, .3, .7)})
def burette():  # M3 « grease gun » : corps tubulaire, bec verseur, chargeur long, crosse en fil
    T, S, R, A = M('6E7C74'), NOIR(), P('C8281E'), ACIER(); z = .84
    tour([(-.84, 0), (-.84, .14), (-.76, .22), (-.66, .245), (1.04, .245), (1.1, .22)], T, (0, 0, z), 'Y', 30, rond=.016)
    boite((0, .15, .575), (.06, 1.5, .05), T, .012); boite((0, .15, 1.09), (.05, 1.5, .03), T, .008)   # soudures
    tour([(1.02, .27), (1.06, .29), (1.24, .29), (1.3, .24), (1.36, .17)], S, (0, 0, z), 'Y', 12, rond=.012)
    tour([(1.3, .18), (1.44, .16), (2.3, .095), (2.6, .085), (2.62, .125), (2.72, .125), (2.72, .06), (2.5, .05), (2.5, 0)], LAITON(), (0, 0, z), 'Y', 22, rond=.008)
    bague(1.5, 1.6, .13, .18, A, z=z, n=20); boite((0, 2.66, z + .17), (.07, .12, .12), S, .012); guidon(2.66, z + .21, 1.28, S); boite((0, 1.16, z + .29), (.05, .12, .1), S, .012)
    bague(-.5, -.12, .23, .262, R, z=z, n=30, rond=.008)
    for s in (-1, 1): boule((s * .262, -.31, z - .02), .072, P('F6EDD6'), (.25, 1, 1), 14); tour([(0, .062), (.13, 0)], P('F6EDD6'), (0, 0, 0), 'Z', 12, rond=0).data.transform(Matrix.Translation((s * .262, -.31, z + .02)) @ Matrix.Diagonal((.25, 1, 1, 1)))
    oeilleton(-.62, z + .22, S)
    boite((.1, .4, z + .2), (.2, .5, .1), FOND(), .02)
    with piece('Capot'): boite((.09, .4, z + .235), (.26, .62, .05), S, .02, (0, 24, 0)); axe_z(z + .24, z + .3, .035, A, .02, .4, 10)
    boite((.24, .32, .7), (.06, .26, .22), S, .03)
    with piece('Culasse'): axe_x(.25, .33, .07, A, .32, .7, 14); boite((.35, .22, .78), (.05, .3, .07), A, .02, (-35, 0, 0)); boule((.38, .1, .86), .065, R, seg=14)
    profil([(-.44, .68), (-.34, .48), (.52, .46), (.6, .68)], .28, T, chanfrein=.03)
    profil([(.6, .66), (.64, .24), (1.08, .24), (1.14, .66)], .3, T, chanfrein=.04); puits((0, .86, .232), (.205, .355, .02))
    with piece('Chargeur'):
        boite((0, .86, -.4), (.19, .33, 1.6), S, .03)
        for i in range(7): cotes(lambda s: boite((s * .088, .86, -1.02 + i * .16), (.03, .25, .045), T, .01))
        boite((0, .86, -1.22), (.25, .4, .09), T, .03)
        for i in range(2): balle((-.03 + i * .06, .73 + i * .012, .4 + i * .05), .045, .25)
    for s in (-1, 1): cable([(s * .22, .1, .62), (s * .24, -.6, .62), (s * .24, -1.5, .6), (s * .2, -1.86, .56), (s * .14, -1.92, .3), (s * .06, -1.92, -.06), (0, -1.92, -.1)], .042, A, 5)
    poignee_pistolet(T, S, A, incl=.2, larg=.3, garde_z=.46, stries=5)


@arme('Balai', viseur=1.32, bouche=(0, 2.62, .94), position=(.9, -1.72, -2.77), tenue=(9, 0, 0), recharge='lame', pivots={'Culasse': (0, -.4, 1.0), 'Lame': (0, .1, 1.16), 'Chien': (0, -.5, .8)}, cachees=('Lame',))
def balai():  # Mauser C96 : magasin devant la détente, poignée en manche à balai
    T, S, W, A = BLEUI(), NOIR(), B('C98B3C'), ACIER(); z = .94
    tour([(1.06, .162), (1.2, .157), (1.32, .13), (2.4, .1), (2.42, .125), (2.62, .125), (2.62, .068), (2.4, .06), (2.4, 0)], A, (0, 0, z), 'Y', 22)
    profil([(2.44, z + .11), (2.6, z + .11), (2.56, 1.13), (2.5, 1.13)], .07, S, chanfrein=.01); guidon(2.53, 1.11, 1.32, S, prof=.05)
    profil([(-.56, .68), (-.46, .48), (.56, .44), (1.1, .44), (1.18, .58), (1.18, .92), (-.56, .92)], .29, T, chanfrein=.045)
    profil([(-.5, .9), (1.24, .9), (1.24, 1.02), (1.12, 1.08), (.62, 1.1), (-.4, 1.1), (-.5, 1.02)], .25, S, chanfrein=.04)
    for s in (-1, 1): boite((s * .143, .06, .7), (.02, .72, .22), S, .014); boite((s * .143, .84, .72), (.02, .42, .22), S, .014); boite((s * .15, .1, .7), (.02, .5, .1), T, .01)
    puits((0, .16, 1.1), (.15, .46, .02))
    # magasin allongé bleu
    profil([(.62, .5), (.66, -.34), (1.12, -.34), (1.16, .5)], .27, M('4F8FBE'), chanfrein=.04)
    for i in range(3): cotes(lambda s: boite((s * .136, .78 + i * .12, .06), (.018, .04, .5), T, .008))
    boite((0, .89, -.38), (.31, .54, .09), S, .03)
    boite((0, .72, 1.1), (.18, .5, .05), S, .015); profil([(.5, 1.12), (.94, 1.12), (.56, 1.2), (.48, 1.2)], .15, S, chanfrein=.012); hausse(.5, 1.14, S, .1, .18)
    with piece('Culasse'):
        cyl(-.66, .5, .08, A, z=1.02, n=14); boite((0, -.56, 1.02), (.38, .16, .15), A, .035); cotes(lambda s: rangee(3, lambda i: boite((s * .192, -.61 + i * .05, 1.02), (.014, .022, .12), S, .004)))
    with piece('Chien'): axe_x(-.05, .05, .13, S, -.68, .86, 18); bague(-.058, .058, .05, .1, A, axe='X', c=(0, -.68, .86), n=14); boite((0, -.56, .8), (.08, .2, .14), S, .02)
    # manche à balai : bois rond strié
    S_ = [(.5, -.2, .38, .3), (.24, -.22, .3, .26), (-.14, -.28, .3, .27), (-.48, -.36, .38, .32), (-.68, -.42, .42, .34)]
    loft(S_, W, 'Z', expo=2.2)
    for i in range(9):
        q = .2 - i * .085; k = min(range(4), key=lambda j: 0 if S_[j][0] >= q >= S_[j + 1][0] else 9); a, b = S_[k], S_[k + 1]; t = (a[0] - q) / (a[0] - b[0]); y, d, w = (a[j] + (b[j] - a[j]) * t for j in (1, 2, 3))
        loft([(q + .016, y, d + .02, w + .02), (q - .016, y, d + .02, w + .02)], W, 'Z', expo=2.2, sub=1, arrondi=.008)
    tore((0, -.45, -.78), .07, .024, A, 'X', 16, 8); boite((0, -.44, -.7), (.26, .32, .05), S, .02)
    pontet(T, A, .12, .62, .46, -.04, talon=-.14)
    with piece('Lame'):
        for i in range(6): balle((0, -.1, 1.2 + i * .1), .045, .5, n=9)
        boite((0, -.08, 1.45), (.12, .05, .66), A, .012)
