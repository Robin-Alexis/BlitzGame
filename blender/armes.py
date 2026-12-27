"""Dessins originaux des armes et de l'amulette. y = avant, z = haut, origine = centre de la poignée."""
from atelier import *
from math import cos, sin, pi, radians

ACIER = lambda: matiere('metal', 'A9B2BD')
SOMBRE = lambda: matiere('metal', '4A505C')
LAITON = lambda: matiere('metal', 'E0A63A')
CUIVRE = lambda: matiere('metal', 'C9713F')
GOMME = lambda: matiere('caoutchouc', '23262E')
P = lambda c: matiere('peinture', c)
LUEUR = lambda c, f=3: matiere('lueur', c, f)


def rangee(n, f):
    return [f(i) for i in range(n)]


def manometre(c, r, sens=-1):
    """Petit cadran de pression sur le flanc."""
    x, y, z = c
    tour([(0, r * .7), (.04 * sens, r), (.1 * sens, r), (.11 * sens, r * .86), (.085 * sens, r * .82), (.085 * sens, 0)], LAITON(), c, 'X', 24)
    tour([(0, r * .8), (.012 * sens, r * .8), (.012 * sens, 0)], matiere('lueur', 'FFF3D0', .4), (x + .083 * sens, y, z), 'X', 24, rond=0)
    boite((x + .105 * sens, y + r * .22, z + r * .2), (.012, r * .8, .025), matiere('peinture', 'D62828'), .004, (45, 0, 0))


def cloueuse():  # fusil d'assaut : cloueuse à rouleau
    A, B = P('12877F'), P('F2E8D5')
    corps = profil([(-.62, .5), (-.5, .42), (.22, .4), (.34, .3), (1.0, .3), (1.12, .42), (1.3, .5), (1.3, .92), (1.16, 1.06), (-.3, 1.06), (-.62, .92)], .56, A, chanfrein=.09)
    percer(corps, *rangee(4, lambda i: boite((0, .62 + i * .15, .93), (.8, .07, .12), gravure(0), .02, (-25, 0, 0))))
    profil([(-.42, .56), (.42, .56), (.52, .66), (.52, .84), (-.3, .84), (-.42, .76)], .62, B, chanfrein=.03)
    boite((.315, .12, .7), (.03, .5, .13), SOMBRE(), .02)           # fenêtre d'éjection
    boite((.34, -.02, .7), (.07, .1, .07), ACIER(), .02)
    # garde-main ajouré
    g = profil([(1.24, .46), (1.4, .4), (2.2, .46), (2.34, .56), (2.34, .9), (2.24, .98), (1.24, .98)], .46, SOMBRE(), chanfrein=.07)
    percer(g, *rangee(4, lambda i: boite((0, 1.48 + i * .21, .76), (.8, .1, .22), gravure(0), .03, (-20, 0, 0))))
    profil([(1.38, .36), (2.16, .42), (2.1, .5), (1.4, .48)], .4, B, chanfrein=.04)
    canon(2.2, 2.95, .1, .06, ACIER(), z=.74, bagues=[(2.42, .08, .15), (2.55, .05, .13)])
    tour([(2.86, .13), (2.92, .19), (3.1, .19), (3.16, .15), (3.16, .08), (2.95, .07), (2.95, 0)], P('F07F2E'), (0, 0, .74), 'Y', 8, pi / 8)
    for s in (-1, 1): boite((s * .15, 3.17, .74), (.045, .16, .09), ACIER(), .015)
    # rouleau de clous
    tour([(-.24, 0), (-.24, .27), (-.3, .3), (-.3, .42), (-.24, .47), (.24, .47), (.3, .42), (.3, .3), (.24, .27), (.24, 0)], P('F07F2E'), (0, .72, .02), 'X', 32)
    for s in (-1, 1): rangee(5, lambda i: boite((s * .25, .72 + .2 * cos(2 * pi * i / 5), .02 + .2 * sin(2 * pi * i / 5)), (.03, .13, .05), SOMBRE(), .01, (math.degrees(2 * pi * i / 5), 0, 0)))
    tour([(-.34, 0), (-.34, .1), (-.3, .15), (.3, .15), (.34, .1), (.34, 0)], ACIER(), (0, .72, .02), 'X', 16)
    for i in range(14):
        a = 2 * pi * i / 14
        tour([(-.325, 0), (-.325, .035), (.325, .035), (.325, 0)], LAITON(), (0, .72 + .365 * cos(a), .02 + .365 * sin(a)), 'X', 8, rond=0)
    # crosse évidée
    c = profil([(-.56, .56), (-.95, .5), (-1.4, .16), (-1.58, .16), (-1.58, .98), (-1.2, .98), (-.56, .9)], .34, A, chanfrein=.07)
    percer(c, profil([(-.86, .64), (-1.0, .62), (-1.36, .38), (-1.36, .8), (-.86, .8)], .8, gravure(0), chanfrein=0, rond=0))
    boite((0, -1.63, .57), (.38, .13, .86), GOMME(), .05)
    rangee(4, lambda i: boite((0, -1.7, .3 + i * .18), (.34, .04, .07), GOMME(), .015))
    # tuyau d'air, viseurs, vis
    cable([(.2, -.62, .66), (.34, -.8, .5), (.44, -.4, .32), (.42, .15, .3), (.36, .4, .42), (.24, .5, .52)], .05, P('F07F2E'))
    for y in (-.62, .5): tore((.24 if y > 0 else .2, y, .54 if y > 0 else .66), .055, .025, LAITON(), 'Y')
    boite((0, .3, 1.1), (.24, 1.3, .07), SOMBRE(), .02)
    rangee(9, lambda i: boite((0, -.27 + i * .143, 1.15), (.26, .07, .05), SOMBRE(), .012))
    for s in (-1, 1): boite((s * .11, -.2, 1.28), (.05, .16, .2), SOMBRE(), .02)
    profil([(2.0, .94), (2.3, .94), (2.2, 1.24), (2.14, 1.24)], .05, P('F07F2E'), chanfrein=.01)
    manometre((-.3, .86, .72), .13)
    for y, z in ((-.5, .8), (1.02, .62), (-.35, .6)):
        for s in (-1, 1): vis((s * .285, y, z), .05, ACIER(), 'X', s)
    poignee(GOMME(), SOMBRE(), P('F07F2E'))


def agrafeuse():  # mitraillette : agrafeuse géante
    A, B = P('6C3FC5'), P('F6C945')
    c = profil([(-.52, .46), (.3, .42), (.42, .34), (.86, .34), (.98, .46), (1.5, .5), (1.5, .8), (-.46, .86), (-.52, .8)], .5, A, chanfrein=.08)
    percer(c, *rangee(3, lambda i: tour([(-1, .055), (1, .055)], gravure(0), (0, 1.02 + i * .17, .64), 'X', 16, rond=0)))
    # levier supérieur, légèrement ouvert comme une agrafeuse
    profil([(-.5, .84), (1.36, .88), (1.62, .8), (1.74, .9), (1.68, 1.02), (1.3, 1.12), (.1, 1.16), (-.36, 1.12), (-.52, 1.0)], .4, B, chanfrein=.09)
    profil([(-.1, 1.12), (1.0, 1.1), (.9, 1.2), (0, 1.22)], .28, GOMME(), chanfrein=.03)
    rangee(8, lambda i: boite((0, .06 + i * .115, 1.215), (.24, .05, .04), GOMME(), .012))
    tour([(-.33, .08), (-.3, .14), (.3, .14), (.33, .08)], ACIER(), (0, -.36, .84), 'X', 24)
    cable([(0, .75, .82), (0, .8, .9), (0, .85, .82), (0, .9, .9), (0, .95, .82)], .02, ACIER())
    # nez
    profil([(1.44, .44), (1.78, .46), (1.92, .56), (1.92, .74), (1.8, .84), (1.44, .84)], .44, ACIER(), chanfrein=.05)
    canon(1.8, 2.16, .12, .065, SOMBRE(), z=.65, bagues=[(1.96, .06, .15)])
    rangee(3, lambda i: boite((0, 1.54 + i * .1, .84), (.47, .04, .05), SOMBRE(), .01))
    # chargeur courbé rempli d'agrafes
    m = profil([(.4, .4), (.82, .4), (.9, .0), (1.06, -.42), (1.14, -.56), (.76, -.7), (.68, -.52), (.5, -.06)], .27, SOMBRE(), chanfrein=.04)
    percer(m, profil([(.6, .2), (.7, .2), (.76, -.05), (.9, -.42), (.8, -.46), (.66, -.07)], .8, gravure(0), chanfrein=0, rond=0))
    for i in range(7):
        t = i / 6; boite((0, .65 + .2 * t * t, .15 - .55 * t), (.15, .13, .055), LAITON(), .012, (-22 * t, 0, 0))
    profil([(1.1, -.52), (1.18, -.6), (.78, -.78), (.72, -.66)], .33, B, chanfrein=.03)
    # poignée avant
    tour([(-.42, 0), (-.42, .1), (-.34, .13), (-.05, .105), (.2, .13), (.28, .15), (.34, .15)], GOMME(), (0, 1.36, .14), 'Z', 20)
    rangee(4, lambda i: tore((0, 1.36, -.2 + i * .1), .115, .018, GOMME(), 'Z', 20, 8))
    # crosse en tige
    for s in (-1, 1): cable([(s * .17, -.4, .66), (s * .17, -.9, .66), (s * .17, -1.26, .6), (s * .13, -1.36, .4), (s * .1, -1.36, .2)], .04, ACIER())
    profil([(-1.28, .1), (-1.44, .1), (-1.48, .5), (-1.44, .82), (-1.3, .82)], .4, GOMME(), chanfrein=.05)
    # viseurs et détails
    for s in (-1, 1): boite((s * .1, -.3, 1.2), (.045, .1, .13), SOMBRE(), .015)
    profil([(1.24, 1.08), (1.4, 1.04), (1.34, 1.26), (1.29, 1.26)], .05, P('FF5D8F'), chanfrein=.01)
    boite((.262, .1, .66), (.03, .42, .14), SOMBRE(), .015)
    boite((.3, .22, .66), (.09, .08, .08), ACIER(), .02)
    boite((-.258, .3, .64), (.02, .5, .09), B, .008)
    for y, z in ((-.42, .56), (.86, .44), (1.4, .58)):
        for s in (-1, 1): vis((s * .252, y, z), .045, LAITON(), 'X', s)
    poignee(GOMME(), SOMBRE(), P('FF5D8F'))


def boulonneur():  # pompe : boulonneuse à deux canons
    A, B, bois = P('B3262E'), P('EFE6D2'), matiere('bois', '8A4B22')
    c = profil([(-.56, .52), (-.4, .4), (.3, .4), (.42, .3), (.86, .3), (.98, .42), (.98, .98), (.84, 1.08), (-.24, 1.08), (-.56, .9)], .62, A, chanfrein=.1)
    percer(c, boite((.3, .26, .74), (.2, .5, .22), gravure(0), .04))
    boite((.26, .26, .74), (.02, .46, .18), SOMBRE(), .005)
    profil([(-.44, .62), (.0, .62), (.06, .7), (.0, .84), (-.44, .84)], .67, B, chanfrein=.02)
    # canons jumeaux et écrou en bout
    for s in (-1, 1):
        canon(.9, 2.72, .155, .105, ACIER(), x=s * .165, z=.84, bagues=[(1.02, .1, .185), (2.2, .05, .175), (2.3, .05, .175), (2.4, .05, .175)])
    ec = tour([(2.5, .36), (2.56, .43), (2.84, .43), (2.9, .36)], LAITON(), (0, 0, .84), 'Y', 6, 0, rond=.02)
    percer(ec, *[tour([(2.6, .13), (3.2, .13)], gravure(0), (s * .165, 0, .84), 'Y', 24, rond=0) for s in (-1, 1)])
    tour([(1.0, 0), (1.0, .09), (2.5, .09), (2.5, 0)], SOMBRE(), (0, 0, .55), 'Y', 18)
    boite((0, 2.3, .67), (.2, .12, .34), SOMBRE(), .03)
    # pompe en bois
    b = profil([(1.18, .36), (1.28, .28), (2.0, .28), (2.12, .38), (2.12, .6), (2.02, .68), (1.28, .68), (1.18, .6)], .5, bois, chanfrein=.1)
    percer(b, *rangee(6, lambda i: boite((0, 1.35 + i * .12, .36), (.8, .045, .26), gravure(0), .012)))
    for y in (1.16, 2.14): boite((0, y, .48), (.42, .06, .32), ACIER(), .03)
    # crosse en bois
    profil([(-.5, .52), (-.72, .46), (-1.1, .3), (-1.56, .06), (-1.64, .12), (-1.6, .82), (-1.0, .88), (-.5, .86)], .4, bois, chanfrein=.11)
    boite((0, -1.66, .46), (.42, .1, .8), GOMME(), .04, (-3, 0, 0))
    profil([(-1.46, .02), (-1.52, .02), (-1.5, .88), (-1.44, .88)], .44, LAITON(), chanfrein=.01)
    # roue à cliquet
    r = [(.2 if i % 2 else .255) for i in range(24)]
    bm_pts = [(-.12 + r[i] * cos(2 * pi * i / 24), .98 + r[i] * sin(2 * pi * i / 24)) for i in range(24)]
    profil(bm_pts, .16, LAITON(), chanfrein=0, rond=.008)
    tour([(-.14, 0), (-.14, .08), (-.11, .12), (.11, .12), (.14, .08), (.14, 0)], SOMBRE(), (0, -.12, .98), 'X', 20)
    # boulons de réserve
    for i in range(4):
        y = -.2 + i * .17
        tour([(-.12, 0), (-.12, .055), (.12, .055), (.12, 0)], ACIER(), (-.38, y, .72), 'Z', 14)
        tour([(.1, .06), (.12, .085), (.2, .085), (.22, .06), (.22, 0)], LAITON(), (-.38, y, .72), 'Z', 6)
    boite((-.35, .06, .68), (.12, .76, .1), GOMME(), .02)
    boule((0, 2.7, 1.32), .05, P('2EC4B6'))
    boite((0, 2.7, 1.27), (.04, .06, .06), SOMBRE(), .01)
    for y, z in ((-.46, .56), (.9, .46), (.72, .96)):
        for s in (-1, 1): vis((s * .315, y, z), .06, LAITON(), 'X', s)
    poignee(GOMME(), SOMBRE(), LAITON())


def betonniere():  # mitrailleuse lourde : bétonnière
    A, B = P('F2A516'), P('27567B')
    c = profil([(-.98, .5), (-.84, .36), (.42, .36), (.62, .48), (.62, 1.02), (.46, 1.16), (-.6, 1.16), (-.98, .96)], .84, A, chanfrein=.13)
    percer(c, *rangee(5, lambda i: boite((0, -.76 + i * .15, .84), (1.2, .07, .26), gravure(0), .02, (-22, 0, 0))))
    profil([(-.1, .5), (.5, .5), (.5, .66), (-.02, .66)], .9, SOMBRE(), chanfrein=.02)
    tour([(-1.36, .0), (-1.36, .2), (-1.3, .3), (-.96, .34), (-.9, .34)], SOMBRE(), (0, 0, .74), 'Y', 28)
    rangee(4, lambda i: tore((0, -1.0 - i * .08, .74), .335 - i * .008, .022, ACIER(), 'Y', 28, 8))
    # pot d'échappement
    cable([(.3, -.7, 1.08), (.3, -.7, 1.34), (.3, -.86, 1.5), (.3, -1.1, 1.52)], .085, ACIER())
    tore((.3, -.7, 1.17), .1, .03, LAITON(), 'Z', 20)
    tour([(-1.2, .12), (-1.04, .12), (-1.04, 0)], SOMBRE(), (.3, 0, 1.52), 'Y', 18)
    # poignée de transport
    cable([(-.18, -.56, 1.1), (-.18, -.56, 1.36), (-.18, -.44, 1.5), (-.18, .24, 1.5), (-.18, .38, 1.36), (-.18, .38, 1.1)], .06, ACIER())
    tour([(-.4, .07), (-.37, .1), (.17, .1), (.2, .07)], GOMME(), (-.18, 0, 1.49), 'Y', 18)
    # trémie à munitions et bande
    t = profil([(-.6, -.02), (.26, -.02), (.4, .5), (.4, .62), (-.74, .62), (-.74, .5)], .52, P('4F6B2A'), x=-.72, chanfrein=.06)
    profil([(-.8, .6), (.46, .6), (.46, .7), (-.8, .7)], .6, SOMBRE(), x=-.72, chanfrein=.03)
    for i in range(7):
        a = i / 6
        tour([(-.16, 0), (-.16, .045), (.08, .045), (.16, .015), (.16, 0)], LAITON(), (-.62 + .26 * a, .1, .76 + .2 * sin(a * pi)), 'Y', 10)
    boite((-.985, -.16, .3), (.02, .5, .2), P('F2E8D5'), .006)
    manometre((-.43, .3, .98), .12)
    for y in (-.86, .5):
        for s in (-1, 1): vis((s * .425, y, .56 if y > 0 else .6), .065, ACIER(), 'X', s)
    poignee(GOMME(), SOMBRE(), P('E4572E'))
    # --- partie qui tourne : cuve + canons (axe à z = .74)
    R = dict(rotor=True)
    tour([(.6, .2), (.62, .36), (.74, .42), (.82, .56), (1.02, .68), (1.32, .68), (1.62, .5), (1.8, .4), (1.86, .4), (1.86, 0)], B, (0, 0, .74), 'Y', 36, **R)
    for y, r in ((1.0, .69), (1.34, .69)): tore((0, y, .74), r, .035, P('E4572E'), 'Y', 36, 8, **R)
    for k in range(3):
        pts = []
        for i in range(9):
            q = i / 8; y = .84 + q * .86; rr = .6 + .1 * sin(q * pi) - .12 * q * q; a = 2 * pi * k / 3 + q * 2.0
            pts.append((rr * cos(a), y, .74 + rr * sin(a)))
        cable(pts, .05, ACIER(), 4, **R)
    tour([(1.8, .42), (1.84, .47), (1.96, .47), (2.0, .42)], LAITON(), (0, 0, .74), 'Y', 30, **R)
    for i in range(5):
        a = 2 * pi * i / 5 + pi / 2
        canon(1.9, 3.5, .115, .07, ACIER(), x=.27 * cos(a), z=.74 + .27 * sin(a), n=16, bagues=[(3.38, .1, .135)], **R)
    for y in (2.55, 3.15): tour([(y - .05, .1), (y - .05, .43), (y + .05, .43), (y + .05, .1)], SOMBRE(), (0, 0, .74), 'Y', 30, **R)
    tour([(1.9, .1), (3.3, .1), (3.36, .06), (3.36, 0)], SOMBRE(), (0, 0, .74), 'Y', 16, **R)


def theodolite():  # sniper : instrument de géomètre
    A, B = P('EDE6D6'), P('2F4F7F')
    profil([(-.58, .5), (-.44, .42), (.34, .4), (.46, .34), (.94, .34), (1.06, .46), (1.36, .5), (1.36, .86), (1.22, .96), (-.4, .96), (-.58, .86)], .48, A, chanfrein=.08)
    profil([(-.36, .48), (1.2, .52), (1.12, .62), (-.3, .6)], .53, B, chanfrein=.02)
    # règle graduée
    r = profil([(1.3, .5), (3.3, .56), (3.4, .64), (3.4, .78), (1.3, .8)], .24, P('F0B429'), chanfrein=.04)
    for i in range(15):
        g = .2 if i % 5 == 0 else .11
        for s in (-1, 1): boite((s * .121, 1.5 + i * .125, .78 - g / 2 - .02), (.012, .022, g), GOMME(), 0)
    canon(1.3, 4.3, .085, .05, ACIER(), z=.9, bagues=[(1.42, .12, .13), (2.5, .06, .115), (3.42, .1, .13)])
    fr = tour([(4.16, .1), (4.2, .16), (4.62, .16), (4.66, .12), (4.66, .06), (4.4, .055), (4.4, 0)], SOMBRE(), (0, 0, .9), 'Y', 20)
    percer(fr, *rangee(3, lambda i: boite((0, 4.28 + i * .12, .9), (.6, .055, .12), gravure(0), .015)))
    # lunette
    tour([(-.62, .19), (-.6, .24), (-.42, .24), (-.36, .18), (.0, .16), (.62, .16), (.76, .25), (1.06, .27), (1.1, .25), (1.1, .215), (1.0, .2), (1.0, 0)], B, (0, 0, 1.42), 'Y', 32)
    tour([(-.62, .19), (-.56, .17), (-.56, 0)], SOMBRE(), (0, 0, 1.42), 'Y', 32)
    boule((0, .96, 1.42), .2, LUEUR('22C9BC', .8), (1, .45, 1))
    boule((0, -.57, 1.42), .16, matiere('lueur', '1C5C66', .3), (1, .3, 1))
    for y in (-.5, .9): tore((0, y, 1.42), .245 if y < 0 else .268, .018, LAITON(), 'Y')
    tour([(.14, .1), (.24, .1), (.27, .13), (.35, .13), (.37, .11), (.37, 0)], LAITON(), (0, .28, 1.42), 'Z', 20)
    for s in (-1, 1): tour([(.14 * s, .09), (.22 * s, .09), (.25 * s, .125), (.35 * s, .125), (.37 * s, .1), (.37 * s, 0)], LAITON(), (0, .28, 1.42), 'X', 20)
    for y in (-.2, .58):
        profil([(y - .09, .92), (y + .09, .92), (y + .06, 1.3), (y - .06, 1.3)], .2, SOMBRE(), chanfrein=.02)
        tore((0, y, 1.42), .17, .035, SOMBRE(), 'Y')
    # cercle gradué (rapporteur)
    tour([(.25, 0), (.25, .27), (.29, .27), (.3, .25), (.3, 0)], LAITON(), (0, .72, .72), 'X', 36)
    for i in range(18):
        a = 2 * pi * i / 18
        boite((.303, .72 + .215 * cos(a), .72 + .215 * sin(a)), (.012, .07, .018), GOMME(), 0, (math.degrees(a), 0, 0))
    tour([(.28, 0), (.28, .07), (.35, .06), (.35, 0)], P('E4572E'), (0, .72, .72), 'X', 16)
    # niveau à bulle
    tour([(-.02, .05), (0, .065), (.4, .065), (.42, .05)], LUEUR('8FD61F', .7), (-.27, .5, .74), 'Y', 16)
    for y in (.5, .9): tour([(-.05, .05), (-.05, .085), (.05, .085), (.05, .05)], LAITON(), (-.27, y, .74), 'Y', 16)
    # verrou, chargeur, crosse, trépied replié
    cable([(.2, -.1, .8), (.4, -.12, .78), (.5, -.16, .66)], .035, ACIER()); boule((.52, -.17, .62), .075, P('E4572E'))
    profil([(.5, .36), (.88, .36), (.94, -.02), (.6, -.08)], .28, SOMBRE(), chanfrein=.04)
    profil([(.58, -.06), (.96, .0), (.96, -.08), (.58, -.14)], .33, P('E4572E'), chanfrein=.02)
    c = profil([(-.52, .54), (-.9, .48), (-1.3, .18), (-1.7, .1), (-1.7, .9), (-.52, .9)], .32, B, chanfrein=.07)
    percer(c, profil([(-.84, .64), (-1.02, .6), (-1.34, .36), (-1.42, .66), (-.84, .74)], .8, gravure(0), chanfrein=0, rond=0))
    profil([(-.8, .92), (-1.5, .92), (-1.46, 1.08), (-.9, 1.08)], .3, A, chanfrein=.06)
    boite((0, -1.75, .5), (.36, .12, .84), GOMME(), .05)
    boite((0, 1.9, .5), (.3, .26, .18), SOMBRE(), .03)
    for s in (-1, 1):
        cable([(s * .1, 1.95, .48), (s * .13, 3.1, .5)], .05, P('E4572E')); cable([(s * .13, 2.8, .5), (s * .14, 3.4, .51)], .035, ACIER())
        boule((s * .14, 3.44, .51), .06, GOMME())
    for y, z in ((-.46, .74), (1.24, .74)):
        for s in (-1, 1): vis((s * .245, y, z), .05, LAITON(), 'X', s)
    poignee(GOMME(), SOMBRE(), P('E4572E'))


def rivet():  # pistolet : riveteuse à air
    A = P('E8622C')
    c = profil([(-.42, .5), (-.3, .4), (.96, .4), (1.06, .5), (1.06, .62), (-.42, .62)], .4, SOMBRE(), chanfrein=.05)
    s0 = profil([(-.52, .62), (1.12, .62), (1.2, .7), (1.2, .92), (1.04, 1.04), (-.4, 1.04), (-.52, .94)], .48, A, chanfrein=.09)
    percer(s0, *rangee(5, lambda i: boite((0, -.36 + i * .1, .82), (.8, .045, .28), gravure(0), .01, (-14, 0, 0))))
    boite((0, -.16, .82), (.4, .56, .3), SOMBRE(), .02)
    boite((.235, .52, .86), (.04, .36, .13), ACIER(), .015)
    # nez de rivetage
    tour([(1.12, .17), (1.2, .2), (1.38, .2), (1.44, .15), (1.6, .15), (1.66, .12), (1.66, .07), (1.5, .06), (1.5, 0)], ACIER(), (0, 0, .82), 'Y', 28)
    rangee(3, lambda i: tore((0, 1.235 + i * .06, .82), .2, .014, LAITON(), 'Y', 28, 8))
    # bonbonne d'air sous le canon
    tour([(.72, 0), (.73, .06), (.8, .125), (1.36, .125), (1.44, .07), (1.5, .06), (1.5, 0)], P('2C7DA0'), (0, 0, .32), 'Y', 24)
    for y in (.9, 1.24): tore((0, y, .32), .125, .022, LAITON(), 'Y', 24)
    boite((0, .98, .42), (.12, .3, .1), SOMBRE(), .02)
    cable([(0, 1.48, .32), (0, 1.62, .36), (.0, 1.6, .56), (0, 1.42, .64)], .03, CUIVRE())
    # chien et piston
    tour([(-.78, 0), (-.78, .1), (-.72, .14), (-.64, .14), (-.62, .08), (-.5, .08)], LAITON(), (0, 0, .82), 'Y', 20)
    for s in (-1, 1): boite((s * .1, -.36, 1.08), (.055, .1, .1), SOMBRE(), .015)
    profil([(.94, 1.02), (1.1, 1.0), (1.04, 1.14), (.98, 1.14)], .05, P('8CE99A'), chanfrein=.008)
    boite((0, .3, 1.045), (.1, .8, .025), SOMBRE(), .008)
    manometre((-.24, .76, .82), .1)
    for y in (-.3, .9):
        for s in (-1, 1): vis((s * .2, y, .5), .045, LAITON(), 'X', s)
    poignee(GOMME(), SOMBRE(), LAITON())


def medaillon():
    """Le Médaillon des Marées. Il pend sous le poing (origine = poing) et se balance : tout est « rotor »."""
    ARG, CUI = matiere('metal', 'C4D0DA'), CUIVRE()
    R = dict(rotor=True)
    C = (0, 0, -1.18)  # centre du disque, face vers le joueur (-y)
    # chaîne : maillons alternés
    n = 6
    for i in range(n):
        o = tore((0, 0, 0), .052, .018, LAITON(), 'Y', 12, 6, **R)
        o.data.transform(Matrix.Translation((0, 0, .12 - i * .105)) @ Matrix.Rotation((i % 2) * pi / 2, 4, 'Z') @ Matrix.Diagonal((1, 1, 1.5, 1)))
    # bélière en forme de vague double
    for s in (-1, 1): cable([(0, 0, -.52), (s * .16, 0, -.5), (s * .2, 0, -.62), (s * .1, 0, -.68), (s * .07, 0, -.6)], .035, ARG, rayons=[1.2, 1.1, 1, .8, .5], **R)
    boule((0, -.02, -.54), .06, LUEUR('FF6A3D', .7), **R)
    # disque : cuvette de cuivre dans un cerclage d'argent
    tour([(-.06, 0), (-.035, .3), (-.05, .5), (.05, .5), (.08, .3), (.09, 0)], CUI, C, 'Y', 48, **R)
    tore(C, .53, .06, ARG, 'Y', 44, 8, **R)
    for r in (.455, .6): tore((0, -.045 if r < .5 else 0, C[2]), r, .014, LAITON(), 'Y', 44, 5, **R)
    # cordage torsadé autour du cerclage
    for i in range(40):
        a = 2 * pi * i / 40
        boite((.53 * cos(a), -.055, C[2] + .53 * sin(a)), (.022, .03, .085), ARG, .008, (0, -math.degrees(a) + 60, 0), 2, **R)
    # huit vaguelettes rayonnantes à l'extérieur, une sur deux plus grande
    for i in range(12):
        a = 2 * pi * i / 12 + pi / 12
        L = .2 if i % 2 else .13
        def pt(r, d): return (r * cos(a + d), 0, C[2] + r * sin(a + d))
        cable([pt(.57, -.05), pt(.6 + L * .6, -.02), pt(.6 + L, .1), pt(.6 + L * .8, .19)], .045, ARG if i % 2 else CUI, 5, rayons=[1.3, 1, .7, .25], **R)
    # grande vague en spirale (nautile) gravée en relief
    pts, ra = [], []
    for i in range(34):
        q = i / 33; a = -1.0 + q * 4.1 * pi; r = .43 * (1 - q) ** .85 + .155
        if r < .17: break
        pts.append((r * cos(a), -.065, C[2] + r * sin(a))); ra.append(1.15 - .55 * q)
    cable(pts, .036, ARG, 5, rayons=ra, **R)
    for i in range(3, len(pts) - 8, 2):  # stries du coquillage
        x, y, z = pts[i]; d = Vector((x, 0, z - C[2])); d2 = d * .82
        cable([(d.x, -.055, d.z + C[2]), (d2.x, -.06, d2.z + C[2])], .013, LAITON(), 2, n=2, **R)
    # émaux turquoise et perle lumineuse
    for i in range(6):
        a = 2 * pi * i / 6 + .3
        boule((.385 * cos(a), -.045, C[2] + .385 * sin(a)), .042, LUEUR('12B5A6', .7), (1, .7, 1), 14, **R)
    tore((0, -.07, C[2]), .165, .03, LAITON(), 'Y', 36, 10, **R)
    boule((0, -.075, C[2]), .15, LUEUR('35D6E8', 1.1), (1, .8, 1), 28, **R)
    for i in range(4):  # griffes de sertissage
        a = pi / 4 + i * pi / 2
        cable([(.18 * cos(a), -.07, C[2] + .18 * sin(a)), (.15 * cos(a), -.15, C[2] + .15 * sin(a)), (.09 * cos(a), -.185, C[2] + .09 * sin(a))], .02, ARG, 4, rayons=[1.3, 1, .6], **R)
    # trois gouttes suspendues
    for s, h in ((-1, .74), (0, .9), (1, .74)):
        x = s * .3
        cable([(x, 0, C[2] - h + .28 if s else C[2] - .58), (x, 0, C[2] - h + .1)], .014, LAITON(), 2, n=2, **R)
        tour([(-.12, 0), (-.1, .04), (-.05, .065), (.0, .055), (.09, .0)], LUEUR('12B5A6' if s else 'FF6A3D', .8), (x, 0, C[2] - h), 'Z', 16, lisse=80, **R)
        tour([(.02, .055), (.05, .045), (.1, .02), (.1, 0)], ARG, (x, 0, C[2] - h), 'Z', 14, **R)
    # chaîne enroulée autour du poing
    for i in range(16):
        a = 2 * pi * i / 16
        o = tore((0, 0, 0), .05, .017, LAITON(), 'Y', 12, 6)
        o.data.transform(Matrix.Translation((.33 * cos(a), .3 * sin(a) + .03, .04 + .05 * sin(a * 2))) @ Matrix.Rotation(a + pi / 2, 4, 'Z') @ Matrix.Rotation((i % 2) * pi / 2, 4, 'X') @ Matrix.Diagonal((1.45, 1, 1, 1)))


def gant(cote=1):
    """Poing ganté fermé autour d'un axe vertical ; l'avant-bras part vers l'arrière (-y)."""
    cuir, fonce, tissu = matiere('cuir', 'B9793A'), matiere('cuir', '5A3A22'), matiere('caoutchouc', '34405A')
    def capsules(pts, r):
        out = []
        for a, b in zip(pts, pts[1:]):
            a, b = Vector(a), Vector(b); d = b - a
            bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=10, radius=r)
            for v in bm.verts:
                if v.co.z > 0: v.co.z += d.length
            me = bpy.data.meshes.new('c'); bm.to_mesh(me); bm.free()
            me.transform(Matrix.Translation(a) @ Vector((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4())
            o = bpy.data.objects.new('c', me); bpy.context.scene.collection.objects.link(o); out.append(o)
        return out
    def souder(objs, voxel, mat, tris):
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs: o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        if len(objs) > 1: bpy.ops.object.join()
        o = bpy.context.view_layer.objects.active
        r = o.modifiers.new('r', 'REMESH'); r.mode, r.voxel_size = 'VOXEL', voxel
        s = o.modifiers.new('s', 'SMOOTH'); s.factor, s.iterations = .5, 5
        _n = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        d = tris / max(1, len(_n.polygons) * 2)
        o.modifiers.clear(); o.data = _n
        if d < 1:
            k = o.modifiers.new('d', 'DECIMATE'); k.ratio = d
            o.data = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear()
        me = o.data; bpy.data.objects.remove(o)
        return __import__('atelier')._poser(me, mat, lisse=80)
    c = cote
    # quatre doigts repliés, chacun soudé séparément pour garder les plis
    for i, z in enumerate((.27, .1, -.07, -.23)):
        r = (.095, .1, .097, .086)[i]; k = (1, 1.03, 1, .93)[i]
        souder(capsules([(c * .3 * k, -.12, z), (c * .33 * k, .16, z), (c * .1, .34 * k, z), (-c * .16, .26 * k, z), (-c * .23, .08, z)], r), .028, cuir, 700)
        tour([(-.03, .05), (0, .075), (.025, .05), (.03, 0)], fonce, (c * (.3 * k + r * .75), .06, z), 'X', 14)
    souder(capsules([(c * .22, -.3, .16), (c * .28, -.12, .2)], .15) + capsules([(c * .22, -.32, -.1), (c * .28, -.12, -.12)], .15) + capsules([(c * .05, -.34, .12), (c * .05, -.34, -.12)], .15) + capsules([(c * .12, -.6, .0), (c * .14, -.36, .02)], .17), .035, cuir, 1100)
    souder(capsules([(c * .02, -.36, .2), (-c * .2, -.2, .3), (-c * .26, .02, .31), (-c * .2, .2, .29)], .1), .028, cuir, 700)
    # poignet, sangle, manche
    M = Matrix.Translation((c * .12, -.6, 0))
    a = tour([(-.3, .28), (-.26, .31), (.0, .27), (.04, .23)], fonce, (c * .13, -.62, 0), 'Y', 24)
    tour([(-.08, .28), (-.07, .305), (.0, .3), (.01, .27)], matiere('cuir', 'D9A05B'), (c * .13, -.66, 0), 'Y', 24)
    boite((c * .43, -.69, .02), (.04, .13, .15), LAITON(), .015)
    tour([(-2.3, .47), (-1.2, .4), (-.34, .315), (-.3, .345), (-.2, .34), (-.18, .3), (-.18, 0)], tissu, (c * .13, -.62, 0), 'Y', 28, lisse=80)
    for y, r in ((-1.25, .385), (-1.65, .41), (-2.1, .44)): tore((c * .13, y, 0), r, .035, tissu, 'Y', 28, 8)


ARMES = {'Cloueuse': cloueuse, 'Agrafeuse': agrafeuse, 'Boulonneur': boulonneur, 'Betonniere': betonniere,
         'Theodolite': theodolite, 'Medaillon': medaillon, 'Rivet': rivet, 'GantDroit': lambda: gant(1), 'GantGauche': lambda: gant(-1)}
