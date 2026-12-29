"""L'arbre géant de Mont-Boucan : un baobab si gros qu'on y a bâti. Une rampe de planches s'enroule autour du tronc jusqu'à un balcon ; de là-haut, on
tient toute la clairière."""
from boucan_bois import *

BALCON = 14.                                  # hauteur du balcon
DEPART, TOUR = 150., 270.                     # d'où part la rampe, et de combien elle tourne
R0, R1, RB = 6.5, 10.8, 14.                   # la rampe, entre deux rayons ; le bord du balcon
A0, A1 = DEPART + TOUR - 360, DEPART + 120    # le balcon, d'un angle à l'autre : il passe au-dessus du bas de la rampe
GUET = 232.                                   # de cet angle au bout, la corde est basse : le canon de la mitrailleuse passe au-dessus
BRANCHES = [(20, 12.5, 30.5), (75, 13.5, 28.6), (135, 12., 31.2), (190, 14., 29.4), (245, 12.4, 31.6), (305, 13.4, 28.8)]    # angle, portée, hauteur du bout
RACINES = [(112, 11.6), (85, 10.8), (48, 11.), (8, 11.4), (330, 10.6), (290, 11.2), (252, 10.4)]
def pente(a): return BALCON * (a - DEPART) / TOUR       # hauteur de la rampe à cet angle


def bois_(m):
    """Tronc, branches et racines, d'un seul morceau."""
    profil = lambda y: np.interp(y, (-1, 0, 1.6, 4, 9, 16, 21, 24, 27), (8., 7.2, 6.5, 6.2, 6.1, 5.8, 5.3, 4.5, 3.)); p = lambda a, r, y: (r * cos(radians(a)), y, r * sin(radians(a)))
    def f(x, y, z):
        r, a = np.hypot(x, z), np.arctan2(z, x); d = np.maximum((r - profil(y) - .26 * np.sin(7 * a + .9 * np.sin(y * .16)) - .16 * np.sin(12 * a + 1.3 - .1 * y)) * .95, y - 25.)
        for b, l, h in BRANCHES: d = plus(d, plus(capsule(x, y, z, p(b, 1.8, 20), p(b, l * .55, h - 4.6), 2.5, 1.7), capsule(x, y, z, p(b, l * .55, h - 4.6), p(b, l, h), 1.7, .75), .6), 1.5)
        for b, l in RACINES: d = plus(d, capsule(x, y, z, p(b, 5.2, 1.9), p(b + 5, l, -.5), 1.15, .6), 1.)
        return d - .16 * bruit3(x, y, z, 4, 401)
    teinte = lambda P, N: coul('CDB49B') * (1 + .10 * bruit3(*P.T, 6, 403) + .06 * bruit3(*P.T, 2.5, 404))[:, None] * (1 - .28 * doux((2.2 - P[:, 1]) / 3))[:, None]
    sculpter(m, f, (-15.5, 15.5, -.6, 33.4, -15.5, 15.5), (.95, 1.25), teinte, False, .25, 'Ecorce', debout=True)
    m.cylindre(0, 0, 6.2, -1, 22, 'Wood'); m.cylindre(0, 0, 4., 22, 25, 'Wood')
    for b, l in RACINES: a, c = np.array(p(b, 5.4, 1.7)), np.array(p(b + 4, l - 1., -.1)); d = unite(c - a); u = unite(np.cross(np.cross(d, Y), d)); m.bloc_libre((a + c) / 2, (1.5, 1.5, np.linalg.norm(c - a)), np.stack([np.cross(u, d), u, d], 1), 'Wood')
    for b, l, h in BRANCHES: a, c = np.array(p(b, 4., 22.)), np.array(p(b, l - 1, h - .8)); d = unite(c - a); u = unite(np.cross(np.cross(d, Y), d)); m.bloc_libre((a + c) / 2, (2., 2., np.linalg.norm(c - a)), np.stack([np.cross(u, d), u, d], 1), 'Wood')


def houppes(m):
    """Le feuillage : des coussins plats au bout des branches, comme un vrai baobab."""
    g = np.random.default_rng(6)
    for i, (b, l, h) in enumerate(BRANCHES):
        c, s = cos(radians(b)), sin(radians(b)); boules(m, l * c, h + .6, l * s, 6.2, ('7FBF45', '8CCB4E', '74B440')[i % 3], 8, 20 + i, .5, (1.15, .22, 1.15), (9, 6), -90)
        for k in (-1, 1): q = b + k * 24; boules(m, l * .74 * cos(radians(q)), h - .8 + g.uniform(-.4, 1.2), l * .74 * sin(radians(q)), 4.2, '86C74A', 5, 40 + 2 * i + k, .5, (1.1, .2, 1.1), (8, 5), -90)
    boules(m, 0, 30.6, 0, 7., '93D153', 9, 60, .5, (1.1, .25, 1.1), (9, 6), -90)


def rampe_(m):
    fin = DEPART + TOUR; spire(m, R0 - .4, R1, DEPART, fin, 0, BALCON); planches_rondes(m, R0 - .3, R1, DEPART, fin, .1, BALCON, 50, graine=1); [tuyau(m, cercle_plat(r, DEPART + 4, fin, -.25, BALCON - .45, 26), .27, 'Ecorce', ECORCE2, 6) for r in (R0 + .8, R1 - .5)]
    for a in (205, 238, 271, 304, 337, 370, 402): c, s = (R1 - .3) * cos(radians(a)), (R1 - .3) * sin(radians(a)); rondin(m, (c, -1.5, s), (c, pente(a) - .3, s), .4, ECORCE2, bouts=(False, False))
    garde(m, cercle_plat(R1 - .1, DEPART + 62, fin, pente(DEPART + 62), BALCON, 9), 2.6, 6., milieu=True)


def balcon(m):
    spire(m, R0 - .4, RB, A0, A1, BALCON, BALCON, .8); planches_rondes(m, R0 - .3, RB, A0, A1, BALCON, BALCON, 38, graine=2); [tuyau(m, cercle_plat(r, A0 + 1, A1 - 1, BALCON - .7, BALCON - .7, 18), .3, 'Ecorce', ECORCE2, 6) for r in (R0 + 1.4, RB - 1.)]
    for a in np.linspace(A0 + 4, A1 - 4, 7): c, s = cos(radians(a)), sin(radians(a)); r = RB - .8; rondin(m, (r * c, -1.5, r * s), (r * c, BALCON - .4, r * s), .46, ECORCE2, bouts=(False, False)); rondin(m, (5.6 * c, BALCON - 1.1, 5.6 * s), (13.9 * c, BALCON - 1.1, 13.9 * s), .34, ECORCE_, col=None)
    P = lambda a, r: (r * cos(radians(a)), BALCON, r * sin(radians(a))); garde(m, cercle_plat(RB - .2, A0 + 1, GUET, BALCON, BALCON, 8), 2.6, 6.); garde(m, cercle_plat(RB - .2, GUET, A1 - 1, BALCON, BALCON, 2), 1.15, 6., milieu=False); garde(m, [P(A0 + 1, RB - .2), P(A0 + 1, R1 + .1)], 2.6, 4.); garde(m, [P(A1 - 1, RB - .2), P(A1 - 1, R0 + .1)], 2.6, 4.)
    # un guet couvert de paille, tourné vers la route
    a = 178; c, s = 10.6 * cos(radians(a)), 10.6 * sin(radians(a)); [rondin(m, (c + x, BALCON - .3, s + z), (c + x, BALCON + 7., s + z), .26, ECORCE_, 6) for x in (-2.5, 2.5) for z in (-2.7, 2.7)]; paillasse(m, c, BALCON + 6.9, s, 5., 3.8, graine=4)


def baobab(): m = Modele('Baobab'); bois_(m); houppes(m); rampe_(m); balcon(m); return m
