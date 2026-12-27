"""Pack « Curiosités » : 12 créations originales, chacune avec sa propre idée."""
from armes import *
import random

CRISTAL = lambda c: matiere('cristal', c)
def pol(r, a, y=0, z0=0): return (r * cos(a), y, z0 + r * sin(a))
def tourner(objs, c, ax, deg):
    M = Matrix.Translation(c) @ Matrix.Rotation(radians(deg), 4, ax) @ Matrix.Translation(-Vector(c))
    return deplacer(objs, M)
def nouvelles(f):
    n = len(PIECES); f(); return PIECES[n:]
def cristal(c, L, r, vers, coul, n=6, **k):
    """Pointe de cristal à facettes, orientée vers « vers »."""
    o = tour([(-.12 * L, 0), (0, r * .8), (.55 * L, r), (L, 0)], CRISTAL(coul), (0, 0, 0), 'Z', n, rond=0, lisse=5, **k)
    o.data.transform(Matrix.Translation(c) @ Vector((0, 0, 1)).rotation_difference(Vector(vers)).to_matrix().to_4x4()); return o


def gobelune():  # lance-bonbons
    A, B = P('FF7EB6'), P('FFF4E0'); C = ['FF4D6D', 'FFD23F', '3EC1D3', '7ED957', 'A06CD5']
    tour([(-.72, 0), (-.7, .2), (-.5, .36), (.0, .42), (.6, .4), (.95, .32), (1.0, .3)], A, (0, 0, .72), 'Y', 32, lisse=60)
    for y in (-.36, .72): tore((0, y, .72), .4 if y < 0 else .385, .045, B, 'Y')
    tour([(.98, .24), (1.0, .34), (1.1, .34), (1.14, .26), (1.7, .27), (1.95, .34), (2.12, .44), (2.2, .44), (2.2, .34), (1.9, .22), (1.6, .2), (1.6, 0)], B, (0, 0, .72), 'Y', 32, lisse=50)
    for k in range(3): cable([(.29 * cos(a := q * 5 + k * 2.09) * (1 + .12 * q), 1.16 + q * .7, .72 + .29 * sin(a) * (1 + .12 * q)) for q in [i / 14 for i in range(15)]], .045, P('FF4D6D'), 3)
    tore((0, 2.2, .72), .39, .06, A, 'Y')
    G = (0, .1, 1.62); random.seed(4)
    for i in range(46):  # globe rempli de boules
        z = 1 - 2 * (i + .5) / 46; t = i * 2.39996; r = math.sqrt(1 - z * z)
        boule((G[0] + .4 * r * cos(t), G[1] + .4 * r * sin(t), G[2] + .4 * z), .115, P(C[random.randrange(5)]), seg=12)
    boule(G, .4, P('FFD23F'), seg=16)
    for ax in 'XY': tore(G, .53, .028, LAITON(), ax, 40, 8)
    tour([(1.06, .3), (1.1, .36), (1.18, .36), (1.24, .28)], LAITON(), (0, .1, 0), 'Z', 28)
    tour([(2.08, .2), (2.12, .27), (2.2, .24), (2.26, .1), (2.34, .09), (2.38, 0)], A, (0, .1, 0), 'Z', 24, lisse=50)
    tour([(.38, 0), (.38, .13), (.45, .13), (.47, .05), (.62, .05), (.62, 0)], LAITON(), (0, .3, .72), 'X', 18)
    boite((.6, .4, .72), (.06, .3, .07), LAITON(), .02); boule((.7, .54, .72), .09, P('3EC1D3'))
    boite((-.4, .15, .72), (.05, .5, .22), B, .04)
    for i in range(3): boule((-.43, -.02 + i * .17, .72), .06, LUEUR(C[i], .7), seg=12)
    poignee(P('3EC1D3'), LAITON(), P('FF4D6D'))


def poulpeur():  # pompe pieuvre
    A, V = P('E2563B'), P('F7B79B')
    boule((0, -.62, .98), .52, A, (.86, 1.25, .92), 32); boule((0, -.02, .8), .4, A, (1, 1.1, .95), 28)
    for s in (-1, 1):
        boule((s * .33, -.02, .98), .2, P('FFF6E3'), (.75, 1, 1), 20); boule((s * .42, .03, .99), .125, LUEUR('F2B705', .7), (.6, 1, 1), 16)
        boite((s * .505, .05, .99), (.04, .16, .05), GOMME(), .015)
        tore((s * .33, -.02, 1.0), .205, .04, A, 'X', 24, 8)
    for i in range(7): boule((.24 * sin(i * 2.4), -.95 + i * .1, 1.42 - .012 * (i - 3) ** 2), .05 + .02 * (i % 2), V, (1, 1, .5), 10)
    for s in (-1, 1):  # deux tromblons
        tour([(.2, .15), (1.5, .14), (1.52, .18), (1.62, .18), (1.64, .15), (2.1, .17), (2.42, .27), (2.5, .27), (2.5, .22), (2.2, .1), (2.2, 0)], LAITON(), (s * .2, 0, .78), 'Y', 24)
        for y in (.6, 1.05): tore((s * .2, y, .78), .155, .025, SOMBRE(), 'Y', 24)
    for k in range(6):  # tentacules enroulés
        a0 = 2 * pi * k / 6 + .3; sens = 1 if k % 2 else -1; pts, ra = [], []
        for i in range(16):
            q = i / 15; a = a0 + sens * q * 3.4; rx, rz = .33 + .16 * (1 - q) + .05 * q, .24 + .14 * (1 - q) + .05 * q
            pts.append((rx * cos(a), .1 + q * (1.7 + .13 * k), .78 + rz * sin(a))); ra.append(1.25 - q * .85)
        e = Vector(pts[-1]); d = (e - Vector((0, e.y, .78))).normalized()
        for j, (u, v) in enumerate(((.1, .13), (.17, .1), (.16, .0), (.09, .0))): pts.append(tuple(e + d * u + Vector((0, v, 0)))); ra.append(.36 - j * .05)
        cable(pts, .1, A, 3, rayons=ra)
        for i in range(2, 15, 1):
            p = Vector(pts[i]); o = (p - Vector((0, p.y, .78))).normalized()
            boule(tuple(p + o * .1 * ra[i] * .82), .05 * ra[i], V, seg=8)
    cable([(0, -1.1, .9), (0, -1.5, .75), (0, -1.75, .95), (0, -1.6, 1.12), (0, -1.48, .98)], .13, A, 5, rayons=[1.5, 1.1, .8, .55, .3])
    poignee(P('2A7F86'), LAITON(), LAITON())


def scaphandre():  # canon de plongée
    CU = CUIVRE(); c = (0, .95, .78)
    boule(c, .66, CU, (1, 1, 1), 36)
    tour([(.3, .5), (.36, .72), (.46, .74), (.52, .6)], LAITON(), (0, 0, .78), 'Y', 36)
    for i in range(12): vis(pol(.67, 2 * pi * i / 12, .47, .78), .05, SOMBRE(), 'Y', 1)
    tour([(1.44, .42), (1.5, .5), (1.66, .5), (1.72, .44), (2.15, .42), (2.2, .5), (2.36, .5), (2.4, .44), (2.4, .36), (1.8, .32), (1.8, 0)], LAITON(), (0, 0, .78), 'Y', 32)
    for i in range(8): vis(pol(.46, 2 * pi * i / 8, 2.37, .78), .045, SOMBRE(), 'Y', 1)
    boule((0, 1.86, .78), .25, LUEUR('35D6E8', .9), seg=20)
    for s in (-1, 1):
        x = s * .56
        tour([(0, .3), (.06 * s, .34), (.16 * s, .34), (.18 * s, .29), (.18 * s, .24), (.1 * s, .23), (.1 * s, 0)], LAITON(), (x, .95, .84), 'X', 28)
        tour([(.0, 0), (.0, .23), (.012 * s, 0)], LUEUR('2BB7C9', .5), (x + s * .11, .95, .84), 'X', 24, rond=0)
        for j in (-1, 0, 1): cable([(x + s * .17, .95 + j * .11, .62), (x + s * .24, .95 + j * .11, .84), (x + s * .17, .95 + j * .11, 1.06)], .018, LAITON(), 3)
        tour([(-1.2, 0), (-1.18, .12), (-1.08, .2), (.12, .2), (.22, .12), (.3, .05), (.3, 0)], P('E9B824'), (s * .22, 0, .84), 'Y', 24, lisse=50)
        for y in (-.95, -.2): tore((s * .22, y, .84), .205, .025, SOMBRE(), 'Y', 24)
        cable([(s * .22, .28, .84), (s * .5, .3, .7), (s * .62, .1, .45), (s * .56, .5, .3), (s * .3, .62, .36)], .055, GOMME(), 6)
    profil([(-.7, .42), (.5, .42), (.5, .66), (-.7, .66)], .5, P('1D4E63'), chanfrein=.06)
    tour([(0, .06), (.18, .06), (.18, 0)], LAITON(), (0, .95, 1.42), 'Z', 14); tore((0, .95, 1.6), .17, .035, P('D62828'), 'Z', 24)
    for a in (0, pi / 2): boite((0, .95, 1.6), (.32, .035, .035) if a else (.035, .32, .035), P('D62828'), .01)
    cable([(0, -.8, 1.02), (0, -.8, 1.3), (0, -.66, 1.42), (0, -.1, 1.42), (0, .04, 1.3), (0, .04, 1.02)], .055, LAITON()); tour([(-.62, .06), (-.58, .09), (-.18, .09), (-.14, .06)], GOMME(), (0, 0, 1.41), 'Y', 16)
    manometre((-.26, .1, .54), .11); poignee(GOMME(), SOMBRE(), P('D62828'))


def tonnerre():  # fusil à foudre
    A, B = P('22356F'), P('F2C230')
    c = profil([(-.6, .5), (-.46, .4), (.34, .4), (.5, .3), (.92, .3), (1.05, .44), (1.05, .98), (.86, 1.1), (-.2, 1.1), (-.6, .92)], .54, A, chanfrein=.1)
    percer(c, boite((-.3, .18, .78), (.2, .6, .3), gravure(0), .05))
    for i in range(3):  # lampes
        tour([(-.14, .05), (-.1, .08), (.08, .08), (.14, .03), (.14, 0)], LUEUR('5CC8FF', .9), (-.24, -.02 + i * .2, .8), 'Z', 14, lisse=50); tour([(-.17, .07), (-.11, .09), (-.09, .05)], LAITON(), (-.24, -.02 + i * .2, .8), 'Z', 14)
    profil([(.26, 1.02), (.1, .8), (.24, .8), (.12, .54), (.44, .86), (.3, .86), (.42, 1.02)], .57, B, chanfrein=0, rond=.008)
    tour([(1.0, .2), (2.7, .13), (2.7, 0)], SOMBRE(), (0, 0, .76), 'Y', 20)
    cable([(cos(q * 88) * (.27 - .085 * q), 1.12 + q * 1.35, .76 + sin(q * 88) * (.27 - .085 * q)) for q in [i / 150 for i in range(151)]], .04, CUIVRE(), 1, n=2)
    for y, r in ((1.08, .4), (1.8, .36), (2.5, .32)):
        tore((0, y, .76), r, .055, ACIER(), 'Y', 36); 
        for i in range(3): boite(pol(r * .62, 2 * pi * i / 3 + pi / 2, y, .76), (.05, .05, r * .8), SOMBRE(), .01, (0, -degrees(2 * pi * i / 3), 0))
    boule((0, 2.98, .76), .19, LUEUR('8FE3FF', 1.1), seg=24)
    for i in range(3):
        a = 2 * pi * i / 3 + pi / 2; q = lambda r, y: (r * cos(a), y, .76 + r * sin(a))
        cable([q(.32, 2.5), q(.44, 2.75), q(.4, 3.05), q(.24, 3.3), q(.12, 3.36)], .055, B, 5, rayons=[1.2, 1.1, .9, .6, .3])
    for s in (-1, 1): cable([(s * .2, -.5, .56), (s * .22, -1.0, .5), (s * .2, -1.42, .3), (s * .1, -1.5, .3)], .045, ACIER())
    profil([(-1.36, .04), (-1.54, .04), (-1.58, .96), (-1.4, .96)], .42, A, chanfrein=.06); boite((0, -1.62, .5), (.36, .09, .8), GOMME(), .03)
    tour([(-1.2, 0), (-1.2, .15), (-.64, .15), (-.6, .1), (-.6, 0)], CUIVRE(), (0, 0, .78), 'Y', 20)
    boite((0, .1, 1.14), (.22, .9, .06), SOMBRE(), .02)
    for s in (-1, 1): boite((s * .1, -.12, 1.24), (.045, .12, .16), SOMBRE(), .015)
    boule((0, 1.8, 1.22), .05, LUEUR('8FE3FF', 1)); manometre((-.28, .78, .7), .12); poignee(GOMME(), SOMBRE(), B)


def prisme():  # sniper de cristal
    ARG = matiere('metal', 'C4D0DA'); A = P('3B2A6B'); c1, c2 = '9B5CFF', '4FD8FF'
    profil([(-.6, .54), (-.4, .4), (.4, .4), (.56, .34), (.9, .36), (1.2, .52), (1.7, .6), (1.7, .92), (1.2, 1.02), (.2, 1.06), (-.3, 1.0), (-.6, .88)], .44, A, chanfrein=.1)
    cristal((0, 1.3, .78), 3.3, .27, (0, 1, 0), c1)
    for i in range(6):
        a = 2 * pi * i / 6 + .4; L = .7 + .28 * (i % 3); cristal((.2 * cos(a), 1.5 + .1 * (i % 2), .78 + .2 * sin(a)), L, .1, (cos(a) * .42, 1, sin(a) * .42), c2 if i % 2 else c1)
    for i in range(4):  # griffes d'argent
        a = pi / 4 + i * pi / 2; q = lambda r, y: (r * cos(a), y, .78 + r * sin(a))
        cable([q(.26, 1.2), q(.42, 1.6), q(.42, 2.1), q(.33, 2.6), q(.25, 2.75)], .05, ARG, 6, rayons=[1.4, 1.2, 1, .7, .3])
    for y, r in ((1.32, .33), (2.2, .4)): tore((0, y, .78), r, .035, LAITON(), 'Y')
    # crosse en volute
    cable([(0, -.5, .72), (0, -.95, .74), (0, -1.45, .7), (0, -1.66, .4), (0, -1.45, .12), (0, -1.16, .24), (0, -1.2, .46), (0, -1.36, .44)], .13, ARG, 8, rayons=[1.4, 1.2, 1.1, 1, .9, .75, .6, .35])
    cristal((0, -1.3, .74), .46, .13, (0, -.5, 1), c2); cristal((0, -1.0, .78), .34, .1, (0, -.3, 1), c1)
    # lunette : un anneau et une lentille à facettes
    for y in (-.25, .45): cable([(0, y, 1.0), (0, y, 1.2)], .05, ARG)
    tour([(-.42, .2), (-.38, .25), (-.28, .25), (-.24, .19), (.4, .18), (.5, .26), (.62, .28), (.66, .24), (.66, .2), (.6, .19), (.6, 0)], ARG, (0, 0, 1.42), 'Y', 28)
    tour([(.6, .19), (.68, .1), (.7, 0)], CRISTAL(c2), (0, 0, 1.42), 'Y', 8, rond=0, lisse=5); tour([(-.42, .19), (-.38, 0)], CRISTAL(c2), (0, 0, 1.42), 'Y', 8, rond=0, lisse=5)
    for s in (-1, 1):
        cable([(s * .225, -.3 + q * 1.3, .72 + .1 * sin(q * 9)) for q in [i / 12 for i in range(13)]], .022, LAITON(), 3); cristal((s * .2, .28, .76), .16, .11, (s, 0, 0), c2, 8)
    poignee(matiere('cuir', '2B2140'), ARG, LAITON())


def musette():  # fusil-accordéon
    bois_, R, N = matiere('bois', '7A2E1D'), P('C81D3A'), P('F8F1DF')
    for y0, y1 in ((-.62, .06), (1.12, 1.62)):
        profil([(y0, .2), (y1, .2), (y1, 1.26), (y0, 1.26)], .74, bois_, chanfrein=.07)
        for z in (.24, 1.22):
            for y in (y0 + .04, y1 - .04): boite((0, y, z), (.77, .11, .11), LAITON(), .03)
    n = 8; pts = [(.04, .3)]
    for i in range(n): pts += [(.08 + i * .13, .47), (.145 + i * .13, .36)]
    o = tour(pts + [(1.14, .3)], R, (0, 0, .73), 'Y', 4, pi / 4, rond=.012, lisse=20); o.data.transform(Matrix.Translation((0, 0, .73)) @ Matrix.Diagonal((1, 1, 1.42, 1)) @ Matrix.Translation((0, 0, -.73)))
    for i in range(n):
        for sx in (-1, 1):
            for sz in (-1, 1): boite((sx * .325, .08 + i * .13, .73 + sz * .463), (.05, .05, .07), LAITON(), .012)
    for i in range(7):  # touches et boutons nacrés
        boite((-.385, 1.19 + i * .06, .66), (.06, .052, .52), N, .008)
    for i in (0, 1, 3, 4, 5): boite((-.42, 1.22 + i * .06, .8), (.05, .032, .28), GOMME(), .008)
    for i in range(4):
        for j in range(3): boule((-.385, -.5 + i * .14 + .04 * (j % 2), .46 + j * .2), .05, N, (.6, 1, 1), 12)
    for x, z, L in ((-.2, .92, 2.55), (.2, .92, 2.4), (0, .56, 2.75)):  # trois pavillons
        tour([(1.6, .13), (1.62, .16), (1.7, .16), (1.72, .1), (L - .45, .1), (L - .15, .16), (L, .27), (L + .03, .27), (L + .02, .22), (L - .25, .09), (L - .25, 0)], LAITON(), (x, 0, z), 'Y', 24)
    cable([(0, -.5, 1.26), (0, -.42, 1.5), (0, .3, 1.62), (0, 1.15, 1.5), (0, 1.3, 1.26)], .05, matiere('cuir', '3B2418'), 6)
    for y in (-.5, 1.3): boite((0, y, 1.27), (.18, .16, .07), LAITON(), .02)
    boite((0, .95, .22 - .06), (.3, .3, .12), LAITON(), .03)
    boule((0, 2.72, .9), .05, P('2EC4B6')); boite((-.38, -.28, 1.1), (.03, .5, .12), LAITON(), .01)
    deplacer(PIECES[:], Matrix.Translation((0, 0, .2))); poignee(matiere('bois', '3E1A12'), LAITON(), LAITON())


def fanfare():  # lance-fusées trompette
    L, T = LAITON(), P('9C1631')
    tour([(-.9, 0), (-.9, .08), (-.86, .15), (-.74, .13), (-.6, .07), (1.5, .09), (1.9, .13), (2.3, .23), (2.62, .42), (2.84, .72), (2.9, .76), (2.93, .74), (2.86, .66), (2.6, .34), (2.2, .16), (1.9, .1), (1.9, 0)], L, (0, 0, .98), 'Y', 40, lisse=50)
    tore((0, 2.91, .98), .75, .035, L, 'Y', 48)
    for s, e in ((-1, 0), (1, .12)):  # boucles de tubes
        x = s * .13
        cable([(x, -.35, .98), (x, -.62 - e, .96), (x, -.78 - e, .78), (x, -.62 - e, .58), (x, -.2, .56), (x, .9, .56), (x, 1.36 + e, .58), (x, 1.52 + e, .78), (x, 1.36 + e, .96), (x, 1.0, .98)], .065, L, 6)
        for y in (-.3, .95): tore((x, y, .56), .07, .02, ACIER(), 'Y', 16)
    for i in range(3):  # pistons
        y = .1 + i * .27
        tour([(.38, 0), (.38, .08), (.42, .12), (1.22, .12), (1.26, .09), (1.26, .04), (1.42 + .05 * (i == 1), .04), (1.44 + .05 * (i == 1), .1), (1.5 + .05 * (i == 1), .1), (1.5 + .05 * (i == 1), 0)], ACIER(), (0, y, 0), 'Z', 20)
        for z in (.5, .8, 1.14): tore((0, y, z), .12, .018, L, 'Z', 20, 6)
        boule((0, y, 1.5 + .05 * (i == 1)), .085, P('F6F0E2'), (1, 1, .4), 14)
    # bannière et pompons
    pts = [(1.0, .5), (1.72, .5), (1.72, -.06), (1.54, .08), (1.36, -.16), (1.18, .08), (1.0, -.06)]
    profil(pts, .05, T, chanfrein=0, rond=.012); profil([(1.06, .44), (1.66, .44), (1.66, .38), (1.06, .38)], .07, L, chanfrein=0, rond=.006)
    profil([(1.36, .32), (1.42, .2), (1.5, .16), (1.42, .1), (1.36, -.02), (1.3, .1), (1.22, .16), (1.3, .2)], .07, L, chanfrein=0, rond=.006)
    cable([(0, .95, .52), (0, 1.77, .52)], .03, ACIER()); 
    for y in (.95, 1.77): boule((0, y, .52), .05, L)
    for y in (1.0, 1.72): cable([(.0, y, .48), (.05, y, .3), (.05, y, .1)], .018, L); tour([(-.12, .07), (.04, .05), (.08, .02)], P('F2C14E'), (.05, y, .08), 'Z', 12)
    tour([(1.5, 0), (1.5, .09), (2.02, .2), (2.1, .2), (2.1, .16), (2.04, 0)], T, (0, .0, .98), 'Y', 24)
    profil([(-.1, .36), (.92, .36), (.86, .46), (-.04, .46)], .3, matiere('bois', '5B2A1A'), chanfrein=.03)
    poignee(matiere('bois', '5B2A1A'), L, L)


def gobemouche():  # lance-spores plante carnivore
    V, V2, M_ = P('4C9A2A'), P('8CC63F'), P('D7263D'); T = matiere('peinture', 'C4622D')
    tour([(-.95, 0), (-.95, .3), (-.88, .34), (.0, .46), (.02, .54), (.24, .56), (.26, .5), (.2, .44), (.1, .4), (.1, 0)], T, (0, 0, .76), 'Y', 32, lisse=40)
    tour([(.1, 0), (.12, .42), (.18, .3), (.24, 0)], matiere('cuir', '3A2417'), (0, 0, .76), 'Y', 24, rond=0)
    tore((0, -.45, .76), .42, .025, P('F2E3C6'), 'Y')
    for k in range(3):
        cable([(cos(a := q * 5 + k * 2.09) * (.22 - .06 * q), .12 + q * 1.75, .76 + sin(a) * (.22 - .06 * q)) for q in [i / 14 for i in range(15)]], .12, V if k else V2, 3, rayons=[1.2 - .2 * i / 14 for i in range(15)])
    boule((0, 1.95, .76), .34, V, (1, .9, 1), 24)
    def machoire(s):
        bm = bmesh.new(); N = 14; g = []
        for i in range(N + 1):
            t = i / N; w = .5 * sin(pi * min(1, .16 + t * .86)) ** .6; g.append([(w * cos(pi * j / 10), 1.95 + t * 1.0, s * (.03 + .36 * sin(pi * j / 10) * sin(pi * (.12 + .8 * t)))) for j in range(11)])
        vs = [[bm.verts.new(p) for p in l] for l in g]
        for i in range(N):
            for j in range(10): bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
        me = bpy.data.meshes.new('m'); bm.to_mesh(me); bm.free(); o = __import__('atelier')._poser(me, V, lisse=80)
        me2 = me.copy(); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness, m.offset = .07, 0; __import__('atelier')._appliquer(o)
        me2.transform(Matrix.Translation((0, 2.4, 0)) @ Matrix.Diagonal((.86, .88, .8, 1)) @ Matrix.Translation((0, -2.4, 0))); i2 = __import__('atelier')._poser(me2, M_, lisse=80)
        k = i2.modifiers.new('s', 'SOLIDIFY'); k.thickness = .05; __import__('atelier')._appliquer(i2)
        r = [o, i2]
        for i in range(4, N + 1, 1):
            for j in (0, 10):
                p = g[i][j]; q = tour([(0, .035), (.2, 0)], P('FFF3D6'), (0, 0, 0), 'Z', 6, rond=0); q.data.transform(Matrix.Translation(p) @ Vector((0, 0, 1)).rotation_difference(Vector(((-1 if j else 1) * .35, .25, -s))).to_matrix().to_4x4()); r.append(q)
        for i in range(6): r.append(boule((.26 * sin(i * 2.1), 2.2 + i * .1, s * (.33 + .02 * (i % 2))), .05, V2, (1, 1, .6), 8))
        return r
    for s in (1, -1): deplacer(machoire(s), Matrix.Translation((0, 0, .76)) @ Matrix.Translation((0, 1.9, 0)) @ Matrix.Rotation(s * radians(24), 4, 'X') @ Matrix.Translation((0, -1.9, 0)))
    cable([(0, 1.9, .74), (0, 2.4, .72), (.05, 2.8, .82), (.12, 3.0, 1.0)], .09, P('FF6F91'), 6, rayons=[1.3, 1.1, .8, .4]); boule((0, 2.25, .78), .15, LUEUR('C8F53C', .9))
    for a, y, L in ((.5, .5, .62), (2.6, .55, .62), (1.57, .95, .5), (3.9, .9, .42), (5.5, 1.0, .42)):  # feuilles
        o = boule((0, L * .55, 0), L * .5, V2, (.42, 1, .09), 16); o.data.transform(Matrix.Translation((.16 * cos(a), y, .76 + .16 * sin(a))) @ Matrix.Rotation(-(a - pi / 2) * 1, 4, 'Y') @ Matrix.Rotation(radians(48), 4, 'X'))
    for i, (x, y, z) in enumerate(((-.42, -.2, .92), (-.45, -.42, .8), (-.4, -.05, .72))): boule((x, y, z), .11 - .015 * i, LUEUR('C8F53C', .8), seg=14)
    poignee(matiere('bois', '6A4424'), P('4C9A2A'), P('8CC63F'))


def lanterne():
    """Lanterne des Brumes : pend au poing comme l'amulette."""
    F, R = SOMBRE(), dict(rotor=True)
    for i in range(4):
        o = tore((0, 0, 0), .06, .02, F, 'Y', 12, 6, **R); o.data.transform(Matrix.Translation((0, 0, .1 - i * .115)) @ Matrix.Rotation((i % 2) * pi / 2, 4, 'Z') @ Matrix.Diagonal((1, 1, 1.4, 1)))
    cable([(-.42, 0, -.95), (-.48, 0, -.55), (-.2, 0, -.3), (.2, 0, -.3), (.48, 0, -.55), (.42, 0, -.95)], .03, LAITON(), 6, **R)
    tour([(-.42, 0), (-.44, .07), (-.52, .1), (-.6, .3), (-.72, .5), (-.8, .52), (-.8, .4), (-.76, 0)], P('1F5C57'), (0, 0, 0), 'Z', 6, rond=.015, lisse=20, **R)
    tour([(-1.62, 0), (-1.62, .3), (-1.56, .46), (-1.46, .5), (-1.4, .42), (-1.36, 0)], P('1F5C57'), (0, 0, 0), 'Z', 6, rond=.015, lisse=20, **R)
    for i in range(6):
        a = 2 * pi * i / 6; cable([pol(.42, a)[:1] + (.42 * sin(a), -1.42), (.46 * cos(a), .46 * sin(a), -1.1), (.42 * cos(a), .42 * sin(a), -.78)], .032, LAITON(), 4, **R)
        am = a + pi / 6; boule((.5 * cos(am), .5 * sin(am), -.72), .035, LAITON(), seg=8, **R)
        cable([(.3 * cos(a), .3 * sin(a), -.62), (.44 * cos(a), .44 * sin(a), -.7), (.64 * cos(a), .64 * sin(a), -.7), (.7 * cos(a), .7 * sin(a), -.58)], .03, LAITON(), 4, rayons=[1, 1.1, .8, .4], **R)
    tour([(-.4, 0), (-.34, .16), (-.2, .23), (-.02, .17), (.14, .07), (.26, 0)], LUEUR('3DF0C2', 1), (0, 0, -1.05), 'Z', 20, lisse=80, **R)
    for k in range(3): cable([(cos(a := q * 6 + k * 2.09) * (.3 - .1 * q), sin(a) * (.3 - .1 * q), -1.36 + q * .56) for q in [i / 9 for i in range(10)]], .03, LUEUR('B6FFE9', .8), 3, rayons=[.4, .8, 1, 1, 1, 1, .9, .7, .5, .2], **R)
    cable([(.0, 0, -1.6), (.0, 0, -1.72)], .05, LAITON(), **R); tour([(-.2, 0), (-.12, .09), (.0, .06), (.04, 0)], CRISTAL('3DF0C2'), (0, 0, -1.78), 'Z', 6, rond=0, lisse=5, **R)
    pts = [(.15 * cos(a) , .15 * sin(a)) for a in [radians(50 + i * 26) for i in range(11)]]  # croissant de lune en façade
    cable([(x - .02, -.47, z - .6 + 0) for x, z in pts], .035, LAITON(), 4, rayons=[.2, .5, .8, 1, 1.2, 1.25, 1.2, 1, .8, .5, .2], **R)
    for i in range(14):
        a = 2 * pi * i / 14; o = tore((0, 0, 0), .055, .018, F, 'Y', 12, 6); o.data.transform(Matrix.Translation((.33 * cos(a), .3 * sin(a) + .03, .04)) @ Matrix.Rotation(a + pi / 2, 4, 'Z') @ Matrix.Rotation((i % 2) * pi / 2, 4, 'X') @ Matrix.Diagonal((1.5, 1, 1, 1)))


def grimoire():
    """Livre ouvert tenu par le dos ; les pages regardent le joueur (-y)."""
    CU, PA, L = matiere('peinture', '5A1E6B'), matiere('cuir', 'F1E2BD'), LAITON(); z0 = .92
    tour([(-.62, 0), (-.62, .1), (.62, .1), (.62, 0)], CU, (0, .1, z0), 'Z', 18)
    for z in (-.42, 0, .42): tore((0, .1, z0 + z), .1, .025, L, 'Z', 20, 8)
    for s in (-1, 1):
        def moitie():
            boite((s * .5, .1, z0), (.94, .07, 1.32), CU, .03); boite((s * .46, .0, z0), (.82, .15, 1.18), PA, .025)
            for i in range(5): boite((s * .875, -.05 + i * .028, z0), (.012, .008, 1.16), matiere('cuir', 'B99E63'), 0)
            for z in (-.6, .6):
                boite((s * .88, .1, z0 + z), (.24, .1, .2), L, .025); vis((s * .9, .15, z0 + z), .035, SOMBRE(), 'Y', 1)
            for i in range(8 if s < 0 else 4): boite((s * .47, -.08, z0 + .44 - i * .12), (.6 - .14 * (i % 3), .012, .032), matiere('peinture', '4A2A5E'), 0)
            if s > 0:
                tore((.47, -.085, z0 - .24), .2, .016, matiere('peinture', '8E2DE2'), 'Y', 28, 6)
                for i in range(6): boite((.47 + .1 * cos(i * pi / 3), -.085, z0 - .24 + .1 * sin(i * pi / 3)), (.2, .012, .018), matiere('peinture', '8E2DE2'), 0, (0, -math.degrees(i * pi / 3), 0))
            # couverture extérieure
            tore((s * .5, .145, z0), .26, .03, L, 'Y', 32, 8); cristal((s * .5, .12, z0), .16, .14, (0, 1, 0), 'C04CFF', 8)
        tourner(nouvelles(moitie), (0, .08, z0), 'Z', s * -20)
    R = dict(rotor=True)  # anneau de runes qui flotte devant les pages
    tore((0, -.42, z0), .5, .02, LUEUR('C04CFF', 1), 'Y', 44, 6, **R); tore((0, -.42, z0), .4, .012, LUEUR('FFD76A', .9), 'Y', 40, 5, **R)
    for i in range(8):
        a = 2 * pi * i / 8; boite(pol(.45, a, -.42, z0), (.035, .02, .07), LUEUR('FFD76A', .9), .005, (0, 45 * (i % 2) - math.degrees(a), 0), **R)
    boule((0, -.42, z0), .13, LUEUR('C04CFF', 1.1), seg=20, **R)
    for i in range(3): cable([pol(.13 + .24 * q, 2 * pi * i / 3 + q * 2.4, -.42, z0) for q in [j / 6 for j in range(7)]], .028, LUEUR('E3A6FF', .9), 3, rayons=[1, 1, .9, .8, .6, .4, .15], **R)
    cable([(.04, .02, z0 - .6), (.06, -.06, z0 - .8), (.02, -.05, z0 - 1.0), (.08, -.1, z0 - 1.2)], .03, P('D7263D'), 4)
    tour([(-.34, 0), (-.34, .16), (-.26, .2), (.16, .15), (.3, .19), (.34, .12)], L, (0, .02, .02), 'Z', 20)


def eclipse():  # mitraillette SF à anneau
    A, N, G = P('F1F3F7'), P('20242F'), '35D6E8'
    c = profil([(-.7, .62), (-.4, .38), (.4, .38), (.62, .5), (1.12, .52), (1.2, .7), (1.12, .96), (.5, 1.12), (-.3, 1.12), (-.74, .94)], .5, A, chanfrein=.13)
    percer(c, profil([(-.36, .72), (.62, .72), (.72, .8), (.62, .88), (-.3, .88)], .8, gravure(0), chanfrein=0, rond=0)); profil([(-.32, .75), (.6, .75), (.66, .8), (.6, .85), (-.28, .85)], .36, LUEUR(G, .9), chanfrein=.02)
    y = 1.72; tour([(y - .16, .5), (y - .12, .62), (y + .12, .62), (y + .16, .5), (y + .1, .44), (y - .1, .44), (y - .16, .5)], A, (0, 0, .76), 'Y', 40)
    tore((0, y, .76), .445, .035, LUEUR(G, 1), 'Y', 44, 8); tore((0, y - .15, .76), .56, .02, N, 'Y', 44, 6); tore((0, y + .15, .76), .56, .02, N, 'Y', 44, 6)
    for i in range(8): boite(pol(.62, 2 * pi * i / 8 + pi / 8, y, .76), (.12, .2, .05), N, .02, (0, -math.degrees(2 * pi * i / 8 + pi / 8) + 90, 0))
    for i in range(3):
        a = 2 * pi * i / 3 - pi / 2; q = lambda r, yy: (r * cos(a), yy, .76 + r * sin(a)); cable([q(.16, 1.05), q(.36, 1.3), q(.52, 1.6)], .06, N, 5)
        cable([q(.55, 1.85), q(.52, 2.3), q(.3, 2.75), q(.2, 2.85)], .065, A, 6, rayons=[1.3, 1.2, .8, .4])
    boule((0, y, .76), .2, LUEUR(G, 1.1), seg=24); tour([(1.1, .13), (1.42, .1), (1.5, .04), (1.5, 0)], N, (0, 0, .76), 'Y', 20)
    for r in (.27, .33): tourner([tore((0, y, .76), r, .014, LAITON(), 'Y', 36, 6)], (0, y, .76), 'X' if r < .3 else 'Z', 40)
    profil([(.42, .4), (.72, .46), (.82, -.2), (.58, -.3), (.46, -.1)], .22, N, chanfrein=.05); profil([(.6, .1), (.68, .1), (.73, -.14), (.64, -.16)], .24, LUEUR(G, .9), chanfrein=0, rond=.008)
    profil([(-.68, .66), (-1.16, .6), (-1.3, .3), (-1.42, .3), (-1.36, .92), (-.7, .9)], .3, N, chanfrein=.06); profil([(-1.3, .24), (-1.46, .24), (-1.42, .98), (-1.3, .98)], .36, A, chanfrein=.05)
    boite((0, .1, 1.16), (.18, .7, .06), N, .02); tore((0, -.1, 1.33), .13, .022, N, 'Y', 24, 8); boule((0, -.1, 1.33), .02, LUEUR('FF4D6D', 1), seg=8); boule((0, y, 1.43), .035, LUEUR('FF4D6D', 1), seg=10)
    for s in (-1, 1): vis((s * .25, -.44, .62), .05, LAITON(), 'X', s); vis((s * .25, .98, .66), .045, LAITON(), 'X', s)
    poignee(N, N, LUEUR(G, .9))


def flibuste():  # pistolet de pirate à deux canons
    B, L = matiere('bois', '6E3318'), LAITON()
    profil([(1.5, .44), (1.5, .62), (.1, .74), (-.22, .72), (-.46, .5), (-.58, .1), (-.62, -.36), (-.5, -.5), (-.22, -.5), (-.14, -.34), (-.16, .0), (-.02, .26), (.2, .36), (.9, .38)], .36, B, chanfrein=.09, rond=.025)
    boule((0, -.4, -.46), .25, L, (.86, 1.05, .8), 24); tore((0, -.4, -.32), .21, .03, L, 'Z', 24); boule((0, -.43, -.66), .07, P('12B5A6'), seg=14)
    for x, z in ((-.13, .82), (.13, .82)):
        tour([(-.08, .1), (0, .14), (.12, .14), (.16, .115), (1.3, .1), (1.62, .12), (1.86, .2), (1.94, .2), (1.94, .16), (1.7, .065), (1.7, 0)], ACIER(), (x, 0, z), 'Y', 8, pi / 8, rond=.01, lisse=20)
        for y in (.5, 1.16): tour([(y - .05, .12), (y - .03, .15), (y + .03, .15), (y + .05, .12)], L, (x, 0, z), 'Y', 20)
    for s in (-1, 1):  # platine et chien en forme de vague
        profil([(-.36, .46), (.34, .46), (.44, .56), (.34, .72), (-.24, .7), (-.4, .58)], .05, L, x=s * .19, chanfrein=.012)
        cable([(s * .24, .02, .56), (s * .25, -.14, .74), (s * .24, -.18, .96), (s * .2, -.02, 1.08), (s * .16, .1, 1.02), (s * .16, .07, .94)], .055, ACIER(), 6, rayons=[1.4, 1.1, 1, .9, .7, .4]); boite((s * .16, .12, .98), (.07, .1, .06), P('D9D2C5'), .012, (-20, 0, 0))
        profil([(.2, .7), (.32, .7), (.34, .98), (.26, 1.02)], .06, ACIER(), x=s * .18, chanfrein=.01)
        for y in (-.24, .3): vis((s * .213, y, .58), .035, SOMBRE(), 'X', s)
        cable([(s * .185, .5 + q * .8, .52 + .05 * sin(q * 14)) for q in [i / 12 for i in range(13)]], .018, L, 3)
    tour([(.7, 0), (.7, .035), (1.72, .035), (1.72, .06), (1.8, .06), (1.8, 0)], L, (0, 0, .5), 'Y', 12)
    boite((0, 1.4, .52), (.4, .12, .24), L, .03); cable([(0, .1, .34), (0, .1, .0), (0, .3, -.12), (0, .54, .0), (0, .6, .34)], .036, L); cable([(0, .3, .36), (0, .35, .2), (0, .3, .06)], .035, ACIER())
    profil([(1.76, .98), (1.92, .98), (1.84, 1.16)], .045, P('D7263D'), chanfrein=0, rond=.008)
    cable([(.16, -.46, -.5), (.24, -.5, -.72), (.14, -.44, -.92)], .02, P('D7263D')); tour([(-.2, .08), (.0, .05), (.06, .02)], P('D7263D'), (.14, -.44, -.95), 'Z', 12)


degrees = math.degrees
ARMES.update({'Gobelune': gobelune, 'Poulpeur': poulpeur, 'Scaphandre': scaphandre, 'Tonnerre': tonnerre, 'Prisme': prisme, 'Musette': musette,
              'Fanfare': fanfare, 'GobeMouche': gobemouche, 'Lanterne': lanterne, 'Grimoire': grimoire, 'Eclipse': eclipse, 'Flibuste': flibuste})
