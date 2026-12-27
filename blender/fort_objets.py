"""Les objets propres à Fort-Fracas : jeep, poste de garde, barbelés, oliviers, jarres, dirigeable, avion,
vieille cité au loin, canon géant. Ils complètent le catalogue de carte_objets.py."""
from fort_reperes import *
from carte_objets import rocher

OLIVE, OLIVE2, ACIER = '8A9558', '68733F', '7C8D9C'


# ------------------------------------------------------------------ véhicules
def jeep(m):
    """Petite voiture tout-terrain, l'avant vers z+ ; une grosse roue de secours et un seau à l'arrière."""
    tole, sombre = lambda *q, **k: boite(m, *q, 'Lisse', OLIVE, k.pop('b', .12), **k), '3B3F3A'
    for x in (-1, 1):
        for z in (-2.9, 3.0): rond(m, x * 1.95 if x > 0 else x * 2.85, 1.25, z, 1.25, .9, 'Lisse', '34363A', 16, .22, axe='x', dessous=True); rond(m, x * 1.92 if x > 0 else x * 2.88, 1.25, z, .62, .96, 'Metal', OLIVE2, 12, .1, axe='x', dessous=True); boule(m, x * 2.86, 1.25, z, .2, 'Metal', ACIER, 6, 4)
    boite(m, -1.5, 1.5, .9, 1.5, -4.5, 4.4, 'Metal', sombre, .08); tole(-1.95, 1.95, 1.5, 1.8, -4.6, 1.3); u = lambda P: [(-z, y) for z, y in P]
    flanc = u([(-4.6, 1.5), (1.4, 1.5), (1.4, 3.5), (.9, 3.4), (.5, 2.2), (-1.5, 2.2), (-1.9, 3.3), (-4.6, 3.3)])   # côté échancré à la place de la porte
    with m.repere(ry=90):
        for x in (-1, 1): prisme(m, flanc, x * 1.95, x * 2.25, 'Lisse', OLIVE, .08, dos=True); prisme(m, u([(1.5, 2.5), (4.5, 2.4), (4.75, 2.05), (4.75, 1.85), (4.4, 2.15), (1.8, 2.25), (1.2, 1.6), (.9, 1.6)]), *sorted((x * 1.5, x * 2.95))[::1], 'Lisse', OLIVE2, .06, dos=True)
        [prisme(m, u([(-4.7, 2.9), (-1.6, 2.9), (-1.5, 2.6), (-4.7, 2.6)]), *sorted((x * 1.95, x * 2.95)), 'Lisse', OLIVE2, .06, dos=True) for x in (-1, 1)]
    tole(-1.95, 1.95, 1.5, 3.3, -4.75, -4.5); tole(-1.7, 1.7, 1.7, 3.2, 1.3, 4.5, b=.28); tole(-1.95, 1.95, 2.0, 3.55, 1.1, 1.5); tole(-1.85, 1.85, 1.5, 3.1, 4.45, 4.7)   # capot, tablier, calandre
    [boite(m, x - .1, x + .1, 1.75, 2.85, 4.68, 4.74, 'Lisse', '2B2E2C', 0, sans='z') for x in np.linspace(-.85, .85, 7)]; [rond(m, x * 1.4, 2.45, 4.62, .36, .2, 'Lisse', 'FFE9A8', 12, .06, axe='z') for x in (-1, 1)]; boite(m, -2.5, 2.5, 1.0, 1.45, 4.85, 5.15, 'Metal', sombre, .08); [boite(m, x * 1.2 - .12, x * 1.2 + .12, 1.1, 1.4, 4.3, 4.95, 'Metal', sombre, 0) for x in (-1, 1)]
    with m.repere((0, 3.5, 1.35), rx=-12):   # pare-brise
        [boite(m, x * 1.8 - .08, x * 1.8 + .08, 0, 1.75, -.08, .08, 'Metal', OLIVE2, .03) for x in (-1, 0, 1)]; [boite(m, -1.88, 1.88, y, y + .15, -.09, .09, 'Metal', OLIVE2, .03) for y in (0, 1.65)]; [m.grille('Lisse', (-1.8 if e > 0 else 1.8, .12, .01 * e), X * 3.6 * e, Y * 1.55, 1, 1, Z * e, teinte='BFE0EA') for e in (1, -1)]
    with m.repere((-.95, 3.25, .55), rx=62): tuyau(m, [(.52 * cos(a), 0, .52 * sin(a)) for a in np.linspace(0, 2 * pi, 13)[:-1]], .075, 'Lisse', sombre, 5, boucle=True); boite(m, -.5, .5, -.05, .05, -.06, .06, 'Metal', sombre, 0)
    for x in (-.95, .95): boite(m, x - .75, x + .75, 1.8, 2.5, -1.4, .0, 'Lisse', '7A6A48', .16); boite(m, x - .75, x + .75, 2.4, 3.9, -1.7, -1.35, 'Lisse', '7A6A48', .14)
    boite(m, -1.7, 1.7, 1.8, 2.5, -4.1, -3.1, 'Lisse', '7A6A48', .16); rond(m, .75, 2.6, -5.25, 1.15, .5, 'Lisse', '34363A', 16, .16, axe='z', dessous=True); rond(m, .75, 2.6, -5.3, .55, .1, 'Metal', OLIVE2, 12, .04, axe='z', dessous=True); boite(m, -1.7, -.8, 1.8, 3.1, -5.15, -4.75, 'Metal', 'B0432F', .1)
    m.bloc(-2.8, 2.8, 0, 3.4, -4.9, 4.8, 'Metal'); m.bloc(-1.9, 1.9, 3.4, 5.2, 1.0, 1.4, 'Metal')


def dirigeable(m):
    """Ballon dirigeable de réclame, le nez vers z+ ; il fait le tour de l'île."""
    n = 14; t = np.linspace(-1, 1, n + 1); r = lambda q: 9.5 * np.clip(1 - np.abs(q) ** (2.6 if q > 0 else 2.0), 0, 1) ** .62
    with m.repere(rx=90): tourner(m, [(float(r(q)), 32 * q) for q in t], 'Lisse', 'F3E3C0', 20, lisse=60, teintes=['C9503C' if i in (1, 2, n - 2) else 'F3E3C0' if i % 2 else 'EBD7AC' for i in range(n)])
    for a in range(4):
        with m.repere(rz=90 * a): boite(m, -.3, .3, 5.5, 12.5, -30, -21, 'Lisse', 'C9503C', .2); boite(m, -.28, .28, 5.5, 11.5, -32.5, -30.2, 'Lisse', '8F3428', .15)
    boite(m, -2.2, 2.2, -13.6, -10., -6, 7, 'Bois', 'A9764A', .4, fil='z'); [boite(m, *sorted((x * 2.18, x * 2.26)), -12.2, -10.9, z - .9, z + .9, 'Lisse', 'BFE0EA', 0) for x in (-1, 1) for z in (-3.6, -.6, 2.4, 5.2)]
    [tuyau(m, [(x * 1.8, -10.1, z), (x * 3.4, -7.6, z * 1.25)], .12, 'Metal', FER, 4) for x in (-1, 1) for z in (-5, 0, 6)]
    for x in (-1, 1): tuyau(m, [(x * 2, -11.5, -4), (x * 5, -11, -4)], .2, 'Metal', FER, 5); rond(m, x * 5, -11, -5.4, .8, 2.8, 'Metal', OLIVE2, 10, .2, axe='z', dessous=True); boite(m, x * 5 - .2, x * 5 + .2, -13.2, -8.8, -5.7, -5.5, 'Bois', '6B4A30', .04)
    for x in (-1, 1):
        with m.repere((x * 9.75, .2, 1), ry=90 * x): image(m, 'solde', -4.4, 4.4, -5.6, 5.6, .3, dos=True)


def avion(m):
    """Vieux biplan rouge, le nez vers z+."""
    c, c2 = 'C9503C', 'F3E3C0'
    with m.repere(rx=90): tourner(m, [(.25, -5.4), (.7, -3), (1.05, 0), (1.15, 2.2), (.95, 3.0), (.35, 3.4)], 'Lisse', c, 12, lisse=50)
    for y, l in ((-.75, 6.2), (1.9, 6.8)): boite(m, -l, l, y, y + .16, .2, 2.0, 'Lisse', c2, .05); [boite(m, *sorted((x * (l - 1.6), x * l)), y - .01, y + .175, .18, 2.02, 'Lisse', c, .04) for x in (-1, 1)]
    [tuyau(m, [(x, -.6, z), (x, 1.95, z)], .07, 'Bois', '6B4A30', 4) for x in (-4.6, 4.6, -1., 1.) for z in (.5, 1.7)]; boite(m, -2.2, 2.2, .1, .22, -5.3, -4.1, 'Lisse', c2, .04); boite(m, -.07, .07, .2, 1.9, -5.4, -4.2, 'Lisse', c, .04)
    rond(m, 0, 0, 3.35, .3, .35, 'Metal', 'E2B23A', 8, .06, axe='z'); boite(m, -2.2, 2.2, -.12, .12, 3.62, 3.7, 'Bois', '6B4A30', .03); boule(m, 0, 1.35, -.7, .42, 'Lisse', '6B4A30', 8, 6); [tuyau(m, [(x * .5, -1., 1.7), (x * 1.1, -2.1, 1.9)], .08, 'Metal', FER, 4) for x in (-1, 1)]; [rond(m, x * 1.1 - .1, -2.2, 1.9, .5, .24, 'Lisse', '34363A', 10, .06, axe='x', dessous=True) for x in (-1, 1)]


# ------------------------------------------------------------------ postes, obstacles
def guerite_bois(m, c):
    """Guérite de planches rayées aux couleurs de l'équipe, ouverte vers z+."""
    h, l = 7.4, 1.75; boite(m, -l - .2, l + .2, 0, .35, -l - .2, l + .2, 'Bois', BOIS2, .06, sans='y')
    for k in (90, 180, 270):
        with m.repere(ry=k): [boite(m, -l + i * .7, -l + (i + 1) * .7 - .03, .35, h, l - .2, l, 'Bois', (c, 'F6EBD2')[i % 2], .04, sans='yY', fil='y') for i in range(5)]
    boite(m, -l, l, h - 1.4, h, l - .2, l, 'Bois', c, .05, fil='x'); [boite(m, *sorted((x * l, x * (l - .4))), .35, h, l - .25, l + .05, 'Bois', 'F6EBD2', .05, sans='y', fil='y') for x in (-1, 1)]
    with m.repere(ry=45): tourner(m, [(0, h), (3.2, h), (3.2, h + .3), (.35, h + 2.6), (0, h + 2.6)], 'Bois', c, 4, lisse=5)
    boule(m, 0, h + 2.8, 0, .32, 'Metal', 'E2B23A', 8, 6); [m.bloc(*q, 'Wood') for q in ((-l, l, 0, h + 1, -l, -l + .3), (-l, -l + .3, 0, h + 1, -l, l), (l - .3, l, 0, h + 1, -l, l), (-l, l, h - .6, h + 1.4, -l, l))]


def barriere(m, c):
    """Barrière levée : la perche rayée est dressée, on passe à côté."""
    boite(m, -.65, .65, 0, 3.4, -.5, .5, 'Lisse', 'F6EBD2', .1, sans='y', col='Metal'); boite(m, -.7, .7, 1.2, 1.9, -.55, .55, 'Lisse', c, .08)
    with m.repere((0, 3.0, .75), rz=62):
        n = 9; [boite(m, 1.25 * i - 1.5, 1.25 * (i + 1) - 1.5, -.19, .19, -.16, .16, 'Lisse', (c, 'F6EBD2')[i % 2], 0, sans='xX' if 0 < i < n - 1 else '') for i in range(n)]; boite(m, -2.6, -1.4, -.55, .55, -.35, .35, 'Metal', FER, .08)
    rond(m, 0, 3.0, .45, .3, .7, 'Metal', FER, 10, .06, axe='z', dessous=True)


def herisson(m):
    """Trois poutrelles d'acier croisées : on se cache derrière, les jeeps n'y passent pas."""
    L = 2.75
    with m.repere((0, 1.55, 0), ry=20):
        for i, (d, h) in enumerate((((1, .72, .25), (0, 0, 1)), ((-1, .72, .25), (0, 0, 1)), ((.1, -.55, 1.15), (1, 0, 0)))):
            d = unite(np.array(d, float)) * L; e = unite(np.array(h, float)); w = unite(np.cross(d, e)); [poutre(m, tuple(-d + w * q), tuple(d + w * q), .56, .12, 'Metal', (ACIER, 'A0785A')[(i + k) % 3 == 0], .03, haut=tuple(w)) for k, q in enumerate((-.24, .24))]; poutre(m, tuple(-d), tuple(d), .12, .5, 'Metal', '66757F', 0, haut=tuple(w))
    m.bloc(-1.35, 1.35, 0, 2.7, -1.35, 1.35, 'Metal')


def barbeles(m, l=8.):
    """Rouleau de fil barbelé entre deux croix de bois."""
    for x in (-l / 2 + .3, l / 2 - .3): [poutre(m, (x, 0, q * 1.1), (x + .1 * q, 2.5, -q * .9), .22, .22, 'Bois', '7A5638', .04) for q in (-1, 1)]
    n = 9; t = np.linspace(0, n * 2 * pi, n * 7); tuyau(m, np.stack([-l / 2 + l * t / t[-1], 1.25 + 1.02 * np.sin(t), .95 * np.cos(t)], 1), .045, 'Metal', '5E6670', 3, bouts=False); tuyau(m, [(-l / 2, 1.3, 0), (l / 2, 1.3, 0)], .05, 'Metal', '5E6670', 3, bouts=False); m.bloc(-l / 2, l / 2, 0, 2.2, -.7, .7, 'Metal')


# ------------------------------------------------------------------ plantes et poteries
def olivier(m, h=12.6, graine=0):
    """Vieil olivier au tronc tordu, feuillage gris-vert, assez haut pour passer dessous sans avoir de feuilles dans les yeux."""
    g = np.random.default_rng(graine); tuyau(m, [(0, -.3, 0), (.42, h * .14, .18), (-.05, h * .32, -.08), (.35, h * .55, .2), (.3, h * .82, .25)], .5, 'Bois', '8D7A62', 8, rayons=[1.0, .68, .58, .36, .2]); C = [(2.7, .74, .7), (-2.3, .70, 1.5), (.2, .72, -2.6), (.4, .90, .3), (-1.5, .84, -1.), (1.9, .80, -1.3)]
    [tuyau(m, [(-.05, h * .28, -.08), (x * .3, h * .42, z * .3), (x * .62, h * .55, z * .62), (x * .85, h * y - .6, z * .85)], .3, 'Bois', '8D7A62', 6, rayons=[.42, .36, .27, .16]) for x, y, z in C[:3]]; [feuillage(m, x, h * y, z, g.uniform(1.75, 2.45), eclaircir('8FA673', g.uniform(.9, 1.12)), 8, 5, .72) for x, y, z in C]; m.cylindre(.1, 0, .85, 0, h * .6, 'Wood')


def grandes_feuilles(m, r=3.4, h=3.6, n=9, graine=0, teinte='6DB33F'):
    """Plante à grandes feuilles vives."""
    g = np.random.default_rng(graine)
    for i in range(n): a = 2 * pi * (i + g.uniform(-.25, .25)) / n; k = g.uniform(.6, 1.05); feuille(m, (.2 * cos(a), 0, .2 * sin(a)), (cos(a) * r * k, h * g.uniform(.75, 1.2), sin(a) * r * k), 1, eclaircir(teinte, g.uniform(.85, 1.15)), .42, r * .17, 4)


def jarre(m, x, z, h, teinte, couche=False):
    P = [(.30, 0), (.42, .06), (.78, .34), (.86, .58), (.62, .82), (.34, .9), (.36, .98), (.44, 1.), (.32, 1.), (.26, .9)]; k = h / 3.2
    with m.repere((x, .86 * k if couche else 0, z), rz=-90 if couche else 0, ry=35 if couche else 0): tourner(m, [(r * k * 1.05, y * h) for r, y in P], 'Lisse', teinte, 11, lisse=60, teintes=[eclaircir(teinte, (.92, 1, 1, 1.06, 1, .9, 1, 1, .5)[i]) for i in range(9)]); [tuyau(m, [(q * .45 * k, .88 * h, 0), (q * .95 * k, .84 * h, 0), (q * .86 * k, .66 * h, 0)], .1 * k, 'Lisse', teinte, 5) for q in (-1, 1)]


def jarres(m): jarre(m, -.9, 0, 3.4, 'C9764E'); jarre(m, 1.05, .35, 2.7, 'D98F5E'); jarre(m, .1, 1.5, 2.1, 'B5623C'); jarre(m, .4, -1.5, 2.3, 'D98F5E', True); m.bloc(-1.8, 1.9, 0, 2.6, -1.4, 1.6, 'Concrete')


# ------------------------------------------------------------------ au loin
def cite(m):
    """La vieille cité d'en face : remparts en gradins, maisons couleur de sable, grande coupole. Vue de loin, donc très simple."""
    m.fin = False; g = np.random.default_rng(44); C = ('F0DDB4', 'E8CF9E', 'F6E8C6', 'DCC08E', 'E9C9A0')
    for k, (R, y0, h) in enumerate(((78, -14, 24), (60, 8, 13), (42, 19, 12))):   # gradins
        n = 18; a = np.linspace(0, 360, n + 1); bosses = 1 + .10 * np.sin(np.radians(a) * 3 + k) + .06 * np.sin(np.radians(a) * 5); P = [(R * b * cos(radians(v)), R * b * .8 * sin(radians(v))) for v, b in zip(a[:-1], bosses)]
        rayon = np.array(P + P[:1]); V = np.stack([np.stack([rayon[:, 0] * q, np.full(n + 1, y), rayon[:, 1] * q], 1) for q, y in ((1.05, y0), (1., y0 + h), (1.03, y0 + h + .3), (1.03, y0 + h + 2.6))]); nappe(m, V, 'Rempart', ('E2BD85', 'EBC993', 'EED2A0')[k], uv=np.stack([np.tile(np.linspace(0, n * .9, n + 1), (4, 1)), np.repeat(-V[:, :1, 1] / 20, n + 1, 1)], -1), envers=np.cross(V[1, 0] - V[0, 0], V[0, 1] - V[0, 0]) @ np.array([rayon[0, 0], 0, rayon[0, 1]]) < 0, lisse=False)
        c = np.r_[[(0, y0 + h + 1., 0)], np.c_[rayon[:, 0] * 1.03, np.full(n + 1, y0 + h + 1.), rayon[:, 1] * 1.03]]; m.ajouter('Dalles', c, np.tile(Y, (n + 2, 1)), [(0, i + 1, i + 2) for i in range(n)], teinte='E9D3A4', uv=c[:, [0, 2]] / 24)
        for i in range((17, 13, 7)[k]):   # maisons du gradin
            v = 2 * pi * (i + g.uniform(-.2, .2)) / (17, 13, 7)[k]; q = (R - (11, 10, 9)[k]) * (1 + .1 * sin(3 * v + k)); x, z = q * cos(v), q * .8 * sin(v); l, p, H = g.uniform(9, 14), g.uniform(8, 11), g.uniform(9, 17)
            with m.repere((x, y0 + h, z), ry=-np.degrees(v) + 90 + g.uniform(-8, 8)):
                c = C[int(g.integers(5))]; boite(m, -l / 2, l / 2, 0, H, -p / 2, p / 2, 'Crepi', c, 0, sans='y'); boite(m, -l / 2 - .3, l / 2 + .3, H, H + 1., -p / 2 - .3, p / 2 + .3, 'Crepi', eclaircir(c, 1.06), 0, sans='y')
                for e in range(int(H // 5)):
                    for u in np.arange(-l / 2 + 2, l / 2 - 1, 3.2): boite(m, u - .65, u + .65, 2 + e * 5, 4.4 + e * 5, p / 2, p / 2 + .06, 'Lisse', '6A5F55', 0, sans='zyYxX')
                if i % 4 == 1: tourner(m, [(3., H + 1), (3., H + 2.4), (2.6, H + 4), (1.5, H + 5.2), (0, H + 5.7)], 'Crepi', 'F6E8C6', 10, lisse=60)
    y = 32.; boite(m, -11, 11, y, y + 17, -14, 13, 'Crepi', 'EFD9AC', 0, sans='y'); boite(m, -12, 12, y + 17, y + 18.6, -15, 14, 'Taille', PIERRE, 0); tourner(m, [(9, y + 18), (9, y + 24), (9.6, y + 24.5), (9.2, y + 25)], 'Crepi', 'F3E1B8', 20); a = np.radians(np.linspace(0, 90, 7)); tourner(m, [(9.2 * cos(t), y + 25 + 10.5 * sin(t)) for t in a], 'Ecailles', 'FFFFFF', 20, lisse=60); tourner(m, [(1.6, y + 35), (1.6, y + 38.6), (1.9, y + 39), (0, y + 42)], 'Crepi', 'F3E1B8', 8)
    for x in (-1, 1): boite(m, *sorted((x * 7, x * 13)), y, y + 27, 11, 17, 'Crepi', 'F3E1B8', 0, sans='y'); tourner(m, [(4.3, y + 27), (4.3, y + 27.8), (0, y + 35)], 'Tuiles', 'D98F5E', 4, c=(x * 10, 14), lisse=5); boite(m, x * 10 - 1.2, x * 10 + 1.2, y + 20.5, y + 25, 17, 17.06, 'Lisse', '6A5F55', 0, sans='zyYxX')


def canon_geant(m):
    """Le canon qui a tiré le gros boulet : trop grand pour son îlot, la bouche vers z+."""
    fer_, bois_ = '3F4756', '9C6B45'
    with m.repere((0, 11.5, 2), rx=62):
        tourner(m, [(0, -15), (1.4, -14.6), (1.8, -13.4), (1.2, -12.6), (4.4, -11.6), (6.4, -9.), (6.5, -5.5), (6.0, -5.), (6.0, -4.), (5.6, -3.6), (5.3, 6), (5.7, 6.4), (5.7, 7.4), (5.1, 7.8), (4.7, 17), (5.6, 18.4), (5.9, 20), (5.2, 20.6), (4.0, 20.6), (4.0, 12)], 'Metal', fer_, 24, lisse=35)
        [tuyau(m, [(6.2 * cos(a), -4.5, 6.2 * sin(a)) for a in np.linspace(0, 2 * pi, 21)[:-1]], .5, 'Metal', 'E2B23A', 6, boucle=True)]; rond(m, -7.2, 0, 0, 1.6, 14.4, 'Metal', fer_, 14, .2, axe='x', dessous=True)
    with m.repere(ry=90):
        for x in (-1, 1): prisme(m, [(-9, 0), (13, 0), (13, 3), (4, 12), (-2.5, 13.2), (-6.5, 12.4), (-9, 6)], *sorted((x * 6.6, x * 8.6)), 'Bois', bois_, .3, dos=True)
    for x in (-1, 1):
        for z in (-8, 5): rond(m, x * 8.8 if x > 0 else x * 10.4, 2.4, z, 3.0, 1.6, 'Bois', '7A5236', 18, .25, axe='x', dessous=True); rond(m, x * 8.7 if x > 0 else x * 10.6, 2.4, z, 1.0, 1.9, 'Metal', fer_, 10, .15, axe='x', dessous=True)
    boite(m, -6.6, 6.6, 1.6, 3.6, -11, 8, 'Bois', '8A603C', .2, fil='z')


def arche_rocher(m):
    """Arche creusée par la mer."""
    for (x, y, z, r, g_, k) in ((-15, 0, 0, 10, 3, 1.7), (15, 0, 1, 11, 6, 1.5), (0, 17, 0, 11.5, 9, .52)):
        with m.repere((x, y, z)): rocher(m, r, g_, k)
    m.col = []


CATALOGUE.update(
    Jeep=jeep, Dirigeable=dirigeable, Avion=avion, GueriteBleue=lambda m: guerite_bois(m, '2F78C8'), GueriteRouge=lambda m: guerite_bois(m, 'C9473A'), BarriereBleue=lambda m: barriere(m, '2F78C8'), BarriereRouge=lambda m: barriere(m, 'C9473A'),
    Herisson=herisson, Barbeles=barbeles, Olivier=olivier, Olivier2=lambda m: olivier(m, 11.6, 5), GrandesFeuilles=grandes_feuilles, GrandesFeuilles2=lambda m: grandes_feuilles(m, 2.5, 2.6, 7, 4, '86C24A'), Jarres=jarres,
    CaissePoudre=lambda m: caisse(m, 4., 'E0B67E', '9A6B46', 'etiq_poudre'), CaisseRations=lambda m: caisse(m, 3., '9FA873', '6E7A4C', 'etiq_rations'), CaisseFarine=lambda m: caisse(m, 3., 'E9D2A6', 'B08A58', 'etiq_farine'),
    AilesMoulin=ailes_moulin, AffutMitrailleuse=affut, Mitrailleuse=mitrailleuse, Cite=cite, CanonGeant=canon_geant, ArcheRocher=arche_rocher)
