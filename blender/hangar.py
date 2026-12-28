"""Le décor des menus : un hangar à bateaux ouvert sur la mer, où le héros attend sur une plaque tournante (client/Hangar.luau).
Bâti par objets.py, qui le range avec les autres modèles communs à toutes les maps.

Repère du jeu : le héros est à l'origine, face au sud (z+), où se tient la caméra ; la porte et la mer sont au nord. Le soleil vient du
sud-ouest, à 53° de haut : il entre par les verrières du versant ouest et tombe juste sur le héros."""
from carte_objets import *

MUR, BAS_DU_TOIT, FAITE = 21., 12., 18.5        # demi-largeur, puis hauteurs
NORD, SUD = -30., 21.
PORTE, LINTEAU = 12.5, 11.                      # demi-largeur et hauteur de la porte
QUAI, EAU = -41., -4.2                          # bord du quai, niveau de la mer (celui des maps)
FERMES = (-29.2, -19.4, -9.6, .2, 10.4, 20.6)   # les portiques d'acier
VERRIERE = (5.2, 13.4)                          # de part et d'autre du faîte
PLATEAU = 4.4                                   # rayon de la plaque tournante

ACIER_VERT, ACIER_VERT2 = '47776F', '33564F'
TOLE_CLAIRE, TOLE_TOIT, SOUBASSEMENT = 'E9DFC4', 'BFC5BC', '8E8A74'
BETON, JAUNE_SOL, NOIR = 'CDC4AE', 'F0B92E', '2B2A2A'
PENTE = np.degrees(np.arctan2(FAITE - BAS_DU_TOIT, MUR))


def toit_en(x): return FAITE - (FAITE - BAS_DU_TOIT) * abs(x) / MUR


# ------------------------------------------------------------------ charpente
def poutrelle(m, a, b, l, h, haut, teinte=ACIER_VERT):
    """Profilé en I entre deux points ; « haut » : le sens de sa hauteur."""
    a, b = np.asarray(a, float), np.asarray(b, float); z = unite(b - a); x = unite(np.cross(haut, z)); y = np.cross(z, x)
    poutre(m, a, b, .16, h - .2, 'Metal', eclaircir(teinte, .82), 0, haut=haut)
    for s in (-1, 1): poutre(m, a + y * s * (h / 2 - .1), b + y * s * (h / 2 - .1), l, .2, 'Metal', teinte, .05, haut=haut)


def boulons(m, points, z):
    for x, y in points: rond(m, x, y, z, .13, .1, 'Metal', eclaircir(ACIER_VERT, 1.25), 6, .03, axe='z')


def portique(m, z):
    for s in (-1, 1):
        x = s * (MUR - .55); y = toit_en(x) - .55
        poutrelle(m, (x, 0, z), (x, y, z), .7, 1.0, (1, 0, 0)); poutrelle(m, (s * (MUR - .3), toit_en(MUR - .3) - .55, z), (0, FAITE - .55, z), .7, .95, (0, 1, 0))
        boite(m, *sorted((x - .75, x + .75)), 0, .22, z - .7, z + .7, 'Metal', ACIER_VERT2, .05, sans='y')
        coude = [(s * (MUR - 1.0), y - 2.6), (s * (MUR - 1.0), y - .1), (s * (MUR - 4.4), toit_en(MUR - 4.4) - 1.0)]
        prisme(m, coude, z - .09, z + .09, 'Metal', ACIER_VERT2, .03, dos=True); boulons(m, [(s * (MUR - 1.35), y - 1.5), (s * (MUR - 1.35), y - .7), (s * (MUR - 2.4), y - .62), (s * (MUR - 3.3), y - .4)], z + .09)
    prisme(m, [(-2.6, toit_en(2.6) - 1.02), (2.6, toit_en(2.6) - 1.02), (0, FAITE - 2.1)][::-1], z - .09, z + .09, 'Metal', ACIER_VERT2, .03, dos=True); boulons(m, [(-1.5, FAITE - 1.75), (1.5, FAITE - 1.75), (0, FAITE - 1.65)], z + .09)


def toiture(m):
    """Deux versants de tôle ; chaque travée a sa verrière, simple châssis ouvert par où passe le soleil."""
    long = MUR / cos(radians(PENTE)) + .7; v0, v1 = (v / cos(radians(PENTE)) for v in VERRIERE)
    for s in (-1, 1):
        with m.repere((0, FAITE, 0), rz=-s * PENTE):
            pan = lambda a, b, z0, z1: [boite(m, *sorted((s * p, s * q)), 0, .2, z0, z1, 'Tole', TOLE_TOIT, 0, fil='x') for p, q in zip(tranches(a, b, 4.5), tranches(a, b, 4.5)[1:])]
            pan(0, v0, NORD - .6, SUD); pan(v1, long, NORD - .6, SUD); bord = NORD - .6
            for z0, z1 in zip(FERMES, FERMES[1:]):
                pan(v0, v1, bord, z0 + .9); bord = z1 - .9; cadre = lambda *q: boite(m, *q, 'Metal', 'EFE9D8', .04)
                for v in (v0, v1): cadre(*sorted((s * (v - .15), s * (v + .15))), -.12, .3, z0 + .75, z1 - .75)
                for z in (z0 + .9, z1 - .9): cadre(*sorted((s * v0, s * v1)), -.12, .3, z - .15, z + .15)
                for k in (1, 2): z = z0 + .9 + (z1 - z0 - 1.8) * k / 3; cadre(*sorted((s * v0, s * v1)), .05, .2, z - .06, z + .06)
            pan(v0, v1, bord, SUD)
            for v in (2.4, v0 - .5, v1 + .5, 18.2): boite(m, *sorted((s * (v - .16), s * (v + .16))), -.42, 0, NORD, SUD, 'Metal', ACIER_VERT2, 0, pas=10.)
    boite(m, -.7, .7, FAITE - .1, FAITE + .3, NORD - .7, SUD, 'Metal', eclaircir(TOLE_TOIT, .9), .1, pas=9.)


# ------------------------------------------------------------------ murs
def long_pan(m, s):
    """Mur ouest (-1) ou est (1) : soubassement de béton, tôle claire, bandeau de fenêtres."""
    with m.repere((s * MUR, 0, 0), ry=-s * 90):  # vu de l'intérieur : x le long du mur, z vers soi
        a, b = (-SUD, -NORD) if s < 0 else (NORD, SUD)
        m.grille('Crepi', (a, 0, .3), X * (b - a), Y * 1.7, 12, 1, teinte=SOUBASSEMENT); m.grille('Crepi', (a, 1.7, 0), X * (b - a), Z * .3, 12, 1, Y, teinte=eclaircir(SOUBASSEMENT, 1.15))
        for y0, y1, n in ((1.7, 8.0, 2), (10.6, BAS_DU_TOIT + .3, 1)): m.grille('Tole', (a, y0, 0), X * (b - a), Y * (y1 - y0), 12, n, teinte=TOLE_CLAIRE)
        boite(m, a, b, 7.8, 8.05, 0, .3, 'Metal', ACIER_VERT2, .05, sans='zxX', pas=9.); boite(m, a, b, 10.55, 10.8, 0, .3, 'Metal', ACIER_VERT2, .05, sans='zxX', pas=9.)
        k = round((b - a) / 3.4)
        for i in range(k):
            p = a + (b - a) * i / k; q = a + (b - a) * (i + 1) / k; image(m, 'vitre1', p, q, 8.05, 10.55, .04); boite(m, p - .1, p + .1, 8.05, 10.55, .04, .24, 'Metal', 'EFE9D8', .03, sans='zyY')
            boite(m, p + .1, q - .1, 9.2, 9.34, .04, .18, 'Metal', 'EFE9D8', 0, sans='zxX')


def pignon(m):
    """Mur nord, percé de la grande porte."""
    for s in (-1, 1):
        x0 = PORTE if s > 0 else -MUR; m.grille('Crepi', (x0, 0, NORD + .3), X * (MUR - PORTE), Y * 1.7, 3, 1, teinte=SOUBASSEMENT); m.grille('Crepi', (x0, 1.7, NORD), X * (MUR - PORTE), Z * .3, 3, 1, Y, teinte=eclaircir(SOUBASSEMENT, 1.15))
        m.grille('Tole', (x0, 1.7, NORD), X * (MUR - PORTE), Y * (LINTEAU - 1.7), 3, 3, teinte=TOLE_CLAIRE)
    xs = np.linspace(-MUR, MUR, 25); t = np.linspace(0, 1, 5); nappe(m, np.array([[(x, LINTEAU + (toit_en(x) - LINTEAU) * v, NORD) for v in t] for x in xs]), 'Tole', TOLE_CLAIRE)
    # l'encadrement de la porte, à rayures jaunes et noires
    for s in (-1, 1):
        a, b = sorted((s * PORTE, s * (PORTE + .55))); n = 14
        for i in range(n): y0, y1 = LINTEAU * i / n, LINTEAU * (i + 1) / n; boite(m, a, b, y0, y1, NORD - .6, NORD + .42, 'Lisse', JAUNE_SOL if i % 2 else NOIR, .03, sans='yY')
    boite(m, -PORTE - .55, PORTE + .55, LINTEAU, LINTEAU + .5, NORD - .6, NORD + .42, 'Metal', ACIER_VERT2, .06, pas=5.)
    # le fronton : client/Hangar y pose le logo du jeu
    x, y, h, z = 6.8, 11.95, 3.6, NORD + .05
    boite(m, -x, x, y, y + h, z - .1, z + .3, 'Bois', ACIER_VERT2, .1, sans='z'); boite(m, -x + .2, x - .2, y + .2, y + h - .2, z + .3, z + .36, 'Lisse', 'F3E2B8', .03, sans='z')
    eclairer(m, 0, y + h - .2, 2 * x, z, 3)


def vantail(m, s):
    """Porte coulissante, poussée de côté sur son rail : planches, cadre et écharpe."""
    a, b = sorted((s * (PORTE + .4), s * (MUR - .9))); z = NORD + .75; y0, y1 = .25, LINTEAU + .1; n = 9
    for i in range(n): p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; m.grille('Bois', (p, y0, z), X * (q - p - .03), Y * (y1 - y0), 1, 4, teinte=eclaircir('B98F62', .92 + .05 * ((i * 5) % 4)), fil='y')
    for p in ((a, a + .55, y0, y1), (b - .55, b, y0, y1), (a, b, y0, y0 + .6), (a, b, y1 - .6, y1), (a, b, 5.3, 5.9)): boite(m, *p, z, z + .22, 'Bois', 'E4D3AE', .05, sans='z')
    for u, v in ((y0 + .6, 5.3), (5.9, y1 - .6)): poutre(m, (a + .5, u + .1, z + .1), (b - .5, v - .1, z + .1), .2, .5, 'Bois', 'D9C69E', .04)
    for x in (a + 1.2, b - 1.2): boite(m, x - .3, x + .3, y1 - .3, y1 + 1.0, z + .2, z + .34, 'Metal', NOIR, .04); rond(m, x, y1 + .95, z - .02, .42, .3, 'Metal', FER2, 12, .06, axe='z')


def rail(m):
    y = LINTEAU + 1.0; boite(m, -MUR + .4, MUR - .4, y - .28, y, NORD + .62, NORD + .92, 'Metal', FER, .04, pas=6.)
    for x in np.linspace(-MUR + 1.4, MUR - 1.4, 9): boite(m, x - .16, x + .16, y - .2, y + .45, NORD, NORD + .7, 'Metal', ACIER_VERT2, .04, sans='z')


def banniere(m, nom, x, y, l, z):
    """Les couleurs d'une équipe, en toile qui ondule un peu, pendues à leur barre."""
    f, a, b, c, d, L, H = PLAN[nom]; h = l * H / L; u, v = np.linspace(0, 1, 9), np.linspace(0, 1, 9); onde = lambda p, q: .16 * q * sin(p * 7.5 + .6 + q * 1.4) + .05 * sin(p * 14)
    V = np.array([[(x + (p - .5) * l * (1 - .05 * q), y - h * q, z + onde(p, q)) for q in v] for p in u]); uv = np.array([[(a + (c - a) * p, b + (d - b) * q) for q in v] for p in u])
    nappe(m, V, f, uv=uv, envers=np.cross(V[1, 0] - V[0, 0], V[0, 1] - V[0, 0])[2] < 0)
    tuyau(m, [(x - l / 2 - .5, y + .1, z), (x + l / 2 + .5, y + .1, z)], .16, 'Bois', '8A5F3E', 7); [boule(m, x + s * (l / 2 + .55), y + .1, z, .27, 'Metal', 'D9A441', 9, 6) for s in (-1, 1)]
    [tuyau(m, [(x + s * l * .38, y + .1, z), (x, y + 1.15, z - .1)], .05, 'Metal', FER, 4) for s in (-1, 1)]


# ------------------------------------------------------------------ sol et plaque tournante
def dallage(m):
    """Dalles de béton coulées, joints sombres, marquages usés et rails du chariot à bateaux."""
    m.grille('Lisse', (-MUR, -.06, NORD), X * 2 * MUR, Z * (SUD - NORD), 2, 2, Y, teinte='6E675A'); g = np.random.default_rng(4); xs = np.linspace(-MUR, MUR, 8); zs = np.linspace(NORD, SUD, 10)
    for i in range(7):
        for j in range(9): m.grille('Crepi', (xs[i] + .05, 0, zs[j] + .05), X * (xs[i + 1] - xs[i] - .1), Z * (zs[j + 1] - zs[j] - .1), 3, 3, Y, teinte=eclaircir(BETON, g.uniform(.91, 1.03)))
    trait = lambda x0, x1, z0, z1, c=JAUNE_SOL: m.grille('Lisse', (x0, .025, z0), X * (x1 - x0), Z * (z1 - z0), 1, max(1, round((z1 - z0) / 5)), Y, teinte=c)
    for s in (-1, 1):
        for z0, z1 in ((-27.4, -21), (-20.4, -13.2), (-12.6, -6.6), (6.5, 13), (13.6, 20)): trait(*sorted((s * 7.2, s * 7.55)), z0, z1)
        for z0, z1 in ((NORD - 11, -PLATEAU - .75), (PLATEAU + .75, SUD)):  # les rails, dans leur gorge
            trait(s * 2.2 - .32, s * 2.2 + .32, z0, z1, '4A453C'); boite(m, s * 2.2 - .13, s * 2.2 + .13, -.05, .1, z0, z1, 'Metal', 'C9CED0', .04, sans='y', pas=6.)
    n = 10; l = 2 * PORTE / n
    for i in range(n):  # rayures au pas de la porte
        with m.repere((-PORTE + l * (i + .5), .03, NORD + 1.5), rx=-90): image(m, 'rayures', -l / 2, l / 2, -.62, .62)
    for x, z, r in ((-9.5, 3.5, 1.5), (-8.2, 5.0, .7), (10.6, -6.4, 1.2), (4.6, -17.5, .9)):  # taches d'huile
        q = np.linspace(0, 2 * pi, 15)[:-1]; k = r * (1 + .16 * np.sin(q * 3 + x) + .1 * np.sin(q * 5 + z)); m.ajouter('Lisse', np.c_[np.r_[x, x + k * np.cos(q)], np.full(15, .02), np.r_[z, z + k * np.sin(q) * .8]], [(0, 1, 0)] * 15, [(0, 1 + i, 1 + (i + 1) % 14) for i in range(14)], teinte='7F7769')
    q = np.linspace(0, 2 * pi, 49)  # la fosse de la plaque tournante, cerclée de jaune et de noir
    for i in range(48):
        c = JAUNE_SOL if (i // 2) % 2 else NOIR; P = [(r * cos(t), .035, r * sin(t)) for r, t in ((PLATEAU + .12, q[i]), (PLATEAU + .72, q[i]), (PLATEAU + .72, q[i + 1]), (PLATEAU + .12, q[i + 1]))]; m.ajouter('Lisse', P, [(0, 1, 0)] * 4, [(0, 1, 2), (0, 2, 3)], teinte=c)
    tourner(m, [(PLATEAU + .12, .03), (PLATEAU + .02, -.03)], 'Metal', NOIR, 48)


def plateau(m):
    """La plaque tournante, à part : elle tourne avec le héros. Son dessus est à 0,3 du sol."""
    h = .3; tourner(m, [(PLATEAU, 0), (PLATEAU, h - .08), (PLATEAU - .08, h), (PLATEAU - .5, h)], 'Metal', 'E0E4E2', 48, lisse=25); tourner(m, [(PLATEAU - .5, h), (PLATEAU - .58, h - .05), (PLATEAU - .66, h)], 'Metal', NOIR, 48)
    r, q = PLATEAU - .66, np.linspace(0, 2 * pi, 41)
    for a, b, c in ((r, 2.92, '93A09D'), (2.92, 2.74, JAUNE_SOL), (2.74, 1.5, '93A09D'), (1.5, 0, '93A09D')):  # un anneau peint sur la tôle
        V = np.array([[(p * cos(t), h, p * sin(t)) for p in (a, max(b, 1e-3))] for t in q]); nappe(m, V, 'Metal', c, uv=V[..., [0, 2]] / 5., envers=np.cross(V[1, 0] - V[0, 0], V[0, 1] - V[0, 0])[1] < 0)
    for s in (-1, 1): l = float(np.sqrt(PLATEAU ** 2 - 2.2 ** 2)) - .7; boite(m, s * 2.2 - .13, s * 2.2 + .13, h - .02, h + .09, -l, l, 'Metal', 'D5DADB', .04, sans='y')
    for i in range(12): a = radians(30 * i + 15); rond(m, cos(a) * (PLATEAU - .29), h, sin(a) * (PLATEAU - .29), .13, .09, 'Metal', 'C98B2E', 6, .03)


# ------------------------------------------------------------------ mobilier
def ratelier(m, l=6.4):
    """Râtelier d'armes : panneau de bois, deux traverses entaillées, cinq fusils debout."""
    boite(m, -l / 2, l / 2, .5, 6.6, 0, .25, 'Bois', 'A9764A', .06, sans='z', fil='x'); [boite(m, x - .2, x + .2, .2, 6.9, .1, .45, 'Bois', '7A5236', .06, fil='y') for x in (-l / 2, l / 2)]
    boite(m, -l / 2, l / 2, .3, .75, .1, 1.35, 'Bois', '8A5F3E', .08, fil='x'); boite(m, -l / 2, l / 2, 4.3, 4.65, .1, .95, 'Bois', '8A5F3E', .06, fil='x')
    for i in range(5):
        x = -l / 2 + l * (i + .5) / 5; long = i % 2 == 0; bois = ('B5703A', '8F5630')[i % 2]
        with m.repere((x, .75, .75), rx=-5, ry=0):
            prisme(m, [(-.34, 0), (.34, .05), (.24, 1.35), (.16, 1.9), (-.12, 1.9), (-.3, 1.2)], -.13, .13, 'Bois', bois, .05, dos=True, fil='y'); boite(m, -.2, .2, 1.8, 3.2, -.15, .15, 'Metal', '4A5260', .05); boite(m, -.24, .16, 3.1, 4.1, -.14, .14, 'Bois', bois, .06, fil='y')
            tuyau(m, [(-.02, 3.2, 0), (-.02, 5.7 if long else 4.9, 0)], .08, 'Metal', '39404C', 7); boite(m, -.1, .06, 5.45 if long else 4.65, 5.6 if long else 4.8, -.08, .16, 'Metal', '39404C', 0)
            prisme(m, [(.18, 2.1), (.75, 2.0), (.85, 2.45), (.18, 2.6)], -.09, .09, 'Metal', '39404C', .03, dos=True) if long else rond(m, .5, 2.4, -.12, .42, .24, 'Metal', '39404C', 14, .05, axe='z')


def vestiaires(m, n=4):
    """Armoires de tôle kaki, numérotées, et ce qu'on pose dessus."""
    for i in range(n):
        x0 = (i - n / 2) * 1.9; c = eclaircir('8F9465', (1, .95, 1.04, .98)[i % 4]); boite(m, x0 + .03, x0 + 1.87, .25, 6.4, -.9, .9, 'Metal', eclaircir(c, .8), .06, sans='y'); boite(m, x0 + .12, x0 + 1.78, .4, 6.25, .9, .98, 'Metal', c, .04, sans='z')
        for y in (5.0, 5.3, 5.6, 1.0, 1.3): boite(m, x0 + .5, x0 + 1.4, y, y + .12, .97, 1.03, 'Metal', eclaircir(c, .55), 0, sans='z')
        boite(m, x0 + 1.45, x0 + 1.6, 3.0, 3.7, .97, 1.14, 'Metal', 'C9CED0', .03, sans='z')
    boite(m, -n * .95, n * .95, 0, .25, -.8, .8, 'Metal', NOIR, 0, sans='yY')
    with m.repere((-2.2, 6.4, 0), ry=12): munitions(m)
    with m.repere((1.4, 6.4, .1), ry=-20): tourner(m, [(1.05, 0), (1.12, .12), (.98, .22), (.94, .6), (.72, 1.0), (.36, 1.2), (0, 1.26)], 'Metal', '6E7547', 18, lisse=60)


def suspension(m, x, y, z):
    """Lampe d'atelier émaillée, au bout de sa chaîne."""
    tuyau(m, [(x, toit_en(x) - .5, z), (x, y + 1.4, z)], .06, 'Metal', NOIR, 5)
    with m.repere((x, y, z)): tourner(m, [(1.35, 0), (1.3, .1), (.75, .62), (.34, .82), (.3, 1.3), (.12, 1.45), (0, 1.45)], 'Metal', '3F6B63', 20, lisse=50); tourner(m, [(.34, .78), (.72, .56), (1.3, .04)], 'Lisse', 'F6F0DE', 20, lisse=60); boule(m, 0, .3, 0, .34, 'Lisse', 'FFF3C4', 10, 7)


def palan(m, z=-14.6, x=6.2):
    """Pont roulant : une poutre qui court d'un mur à l'autre, son chariot, sa chaîne et son croc."""
    y = 11.9; poutrelle(m, (-MUR + 1.1, y, z), (MUR - 1.1, y, z), .8, 1.1, (0, 1, 0), 'E2A92E')
    for s in (-1, 1): boite(m, *sorted((s * (MUR - 2.0), s * (MUR - 1.0))), y - .5, y + .5, z - 1.4, z + 1.4, 'Metal', 'B9821B', .08)
    with m.repere((x, 0, z)):
        boite(m, -.9, .9, y - 1.5, y - .62, -.6, .6, 'Metal', 'D3402F', .12); [rond(m, k, y - .52, s * .3 - .1, .24, .2, 'Metal', NOIR, 10, .04, axe='z') for k in (-.5, .5) for s in (-1, 1)]; rond(m, .9, y - 1.1, 0, .42, .5, 'Metal', FER, 12, .08, axe='x')
        for k in range(9): a = 90 * (k % 2); yy = y - 1.75 - .42 * k; [tuyau(m, [(.13 * cos(q) * cos(radians(a)), yy + .27 * sin(q), .13 * cos(q) * sin(radians(a))) for q in np.linspace(0, 2 * pi, 9)[:-1]], .05, 'Metal', 'AEB8BE', 4, boucle=True)]
        b = y - 5.75; boite(m, -.28, .28, b - .1, b + .5, -.2, .2, 'Metal', 'E2A92E', .08); q = np.radians(np.linspace(95, -170, 11)); tuyau(m, np.c_[.42 * np.cos(q) + .1, b - .75 + .5 * np.sin(q), np.zeros(11)], .13, 'Metal', 'AEB8BE', 8, rayons=np.linspace(.17, .07, 11))


def caisses(m, places):
    for forme, x, y, z, a in places:
        with m.repere((x, y, z), ry=a): forme(m)


def meubler(m):
    petite = lambda q: caisse(q, 3., 'D9A868', 'A9764A', 'etiq_boulon'); kaki = lambda q: caisse(q, 3.4, 'A9A56A', '6E6B3C', 'etiq_fragile', h=2.4); fut = lambda q: bidon(q); orange = lambda q: bidon(q, 'E07A3A')
    with m.fantome():
        caisses(m, [(petite, -10.2, 0, -25.6, 14), (kaki, -9.9, 3.0, -25.8, -8), (petite, -6.9, 0, -26.6, -22), (fut, -11.2, 0, -21.4, 20), (orange, -8.4, 0, -22.6, 80),
                    (kaki, 10.4, 0, -25.6, -12), (kaki, 10.1, 2.4, -25.8, 9), (petite, 7.2, 0, -26.8, 25), (tonneau, 12.6, 0, -22.4, 0), (tonneau, 10.0, 0, -21.6, 30),
                    (elevateur, -12.6, 0, -13.2, 38), (lambda q: sacs(q, 4, 3), 13.2, 0, -15.6, -62)])
        with m.repere((MUR - 1.3, 0, -23.4), ry=-90): vestiaires(m)
        with m.repere((MUR - .3, 0, -14.6), ry=-90): ratelier(m)
        with m.repere((MUR - 1.8, 0, -5.6), ry=-90): etabli(m)
        with m.repere((-MUR + 1.7, 0, -22.6), ry=90): etagere(m)
        with m.repere((-MUR + 1.8, 0, -5.0), ry=90): etabli(m)
        with m.repere((-15.2, 0, 2.8), ry=74): touret(m)
        with m.repere((MUR, 0, 0), ry=-90): [affiche(m, *q) for q in (('recrute', -19.0, 2.6, 2.6, -2), ('cible', -9.9, 3.2, 2.6, 0))]
    for x, y, z in ((-7.6, 9.4, -4.7), (7.6, 9.4, -4.7), (-8.4, 8.6, -19.4), (8.4, 8.6, -19.4)): suspension(m, x, y, z)
    palan(m); banniere(m, 'fanion_bleu', -16.6, 10.0, 4.0, NORD + 1.5); banniere(m, 'fanion_rouge', 16.6, 10.0, 4.0, NORD + 1.5)


# ------------------------------------------------------------------ dehors
def vedette(m):
    """La vedette du port, amarrée au quai, l'avant à l'est : on ne voit d'elle que ce qui dépasse."""
    L, l = 30., 4.; k = 17; s = np.linspace(-1, 1, k); W = l * (1 - np.clip(s, 0, 1) ** 2.4) ** .75 * np.where(s < 0, 1 - .16 * s ** 2, 1); W[-1] = .05; haut = 4.4 + 1.9 * np.clip(s, 0, 1) ** 2
    q = np.array([1, .86, .5, .14, 0]); P = [[(s[i] * L / 2 + (1.8 * v if i == k - 1 else 0), -1.2 + (haut[i] + 1.2) * v, sg * W[i] * (.42 + .58 * v ** .7)) for sg, v in [(-1, v) for v in q] + [(1, v) for v in q[::-1]]] for i in range(k)]; V = np.array(P)
    c = np.stack([np.tile(coul(t), (k, 1)) for t in ('F6EBD2', '5E7F8C', '5E7F8C', 'B5473A', '8F3328', '8F3328', 'B5473A', '5E7F8C', '5E7F8C', 'F6EBD2')], 1); nappe(m, V, 'Lisse', c, envers=np.cross(V[6, 1] - V[5, 1], V[5, 2] - V[5, 1])[2] > 0)
    D = np.r_[V[:, 0], V[::-1, -1]]; m.ajouter('Bois', D - (0, .5, 0), [(0, 1, 0)] * (2 * k), trianguler(D[:, [0, 2]]), teinte='C9A070', fil='x'); [tuyau(m, V[:, j], .16, 'Metal', 'F6EBD2', 6) for j in (0, -1)]
    boite(m, -7.5, 4.5, 3.6, 7.2, -2.5, 2.5, 'Metal', 'EFE6CF', .22); boite(m, -4.2, 4.0, 7.2, 10.2, -2.2, 2.2, 'Metal', 'EFE6CF', .22); boite(m, -4.8, 4.8, 10.1, 10.5, -2.7, 2.7, 'Metal', '5E7F8C', .12)
    for x in np.linspace(-3.4, 3.2, 5): image(m, 'vitre1', x - .6, x + .6, 8.1, 9.7, 2.23); [boite(m, *p, 2.2, 2.32, 'Metal', '5E7F8C', .02, sans='z') for p in ((x - .72, x - .6, 8.0, 9.8), (x + .6, x + .72, 8.0, 9.8), (x - .72, x + .72, 9.7, 9.85), (x - .72, x + .72, 7.95, 8.1))]
    for x in (-6.2, -3.6, -1.0, 1.6): rond(m, x, 5.5, 2.45, .52, .16, 'Metal', 'C98B2E', 14, .05, axe='z'); rond(m, x, 5.5, 2.55, .38, .1, 'Lisse', '8CC6D8', 14, .03, axe='z')
    bouee = np.linspace(0, 2 * pi, 17)[:-1]; tuyau(m, [(3.7 + .72 * cos(t), 5.45 + .72 * sin(t), 2.62) for t in bouee], .2, 'Lisse', 'E8743A', 7, boucle=True)
    tuyau(m, [(-.5, 10.5, 0), (-.5, 17.5, 0)], .2, 'Metal', 'F6EBD2', 8); [tuyau(m, [(-.5 - w, y, 0), (-.5 + w, y, 0)], .1, 'Metal', 'F6EBD2', 6) for y, w in ((14.2, 2.2), (16.2, 1.3))]; [tuyau(m, [(-.5, 17.2, 0), (x, 10.5, z)], .04, 'Metal', FER, 4) for x, z in ((-4.4, 2.4), (-4.4, -2.4), (4.2, 2.4))]
    with m.repere((2.0, 10.5, 0), ry=25): rond(m, 0, 0, 0, .3, 1.4, 'Metal', FER2, 8); boite(m, -1.7, 1.7, 1.4, 2.1, -.25, .25, 'Metal', 'EFE6CF', .12)
    for y, c1, c2 in ((14.0, '2E7BFF', 'FFF6E2'), (12.6, 'F03A45', 'FFD23F')):  # deux pavillons de signaux
        V = np.array([[(-2.5 - 2.2 * u, y - 1.3 * v - .12 * u, .22 * sin(u * 5) * u) for v in (0, .5, 1)] for u in np.linspace(0, 1, 6)]); [nappe(m, V, 'Lisse', cases=np.tile(np.stack([coul(c1), coul(c2)]), (5, 1, 1)), envers=e) for e in (False, True)]
    boite(m, -12.6, -9.0, 3.8, 5.4, -1.9, 1.9, 'Bois', 'A9764A', .1, fil='x'); rond(m, -6.0, 7.2, 0, .8, 2.6, 'Metal', 'D3402F', 14, .1); rond(m, -6.0, 9.0, 0, .86, .5, 'Metal', NOIR, 14, .05)
    with m.repere((9.6, 4.6, 0)): rond(m, 0, 0, 0, 1.3, .7, 'Metal', FER2, 16, .1); rond(m, 0, .7, 0, .5, .8, 'Metal', FER, 10, .06); boite(m, -1.1, .9, 1.4, 2.4, -.7, .7, 'Metal', '7E8F6B', .14); tuyau(m, [(.8, 2.0, 0), (4.4, 2.5, 0), (4.5, 2.51, 0), (5.2, 2.61, 0)], .2, 'Metal', '55605A', 9, rayons=[.24, .2, .32, .32])


def dehors(m):
    """Le quai, la vedette, la mer et des îles : tout ce qu'encadre la porte."""
    n = 10
    for i in range(n): a, b = -45 + 9 * i, -36 + 9 * i; m.grille('Dalles', (a, 0, QUAI + 1.6), X * (b - a), Z * (NORD - QUAI - 1.6), 2, 2, Y, teinte='DCCFB4'); boite(m, a, b, -.9, .12, QUAI, QUAI + 1.6, 'Taille', eclaircir('EBDDBD', .95 + .05 * (i % 2)), .14, sans='y')
    m.grille('Pierre', (45, EAU - 1, QUAI + .2), -X * 90, Y * (-EAU + .2), 10, 1, -Z, teinte='D8C9A6')
    with m.fantome():
        for x in (-9, 2.6, 13): m.O, sauve = m.O + np.array([x, .1, QUAI + 1.9]), m.O; bitte(m); m.O = sauve
        with m.repere((-13.5, 0, QUAI + 4.4), ry=18): casiers(m)
        with m.repere((3.5, EAU, QUAI - 6.4)): vedette(m)
        for x, z, r, g, e in ((-120, -330, 46, 3, .5), (-70, -360, 30, 7, .62), (96, -420, 60, 5, .42), (170, -380, 40, 9, .5)):
            with m.repere((x, EAU, z)): rocher(m, r, g, e, 'CDB88F')
        with m.repere((-46, EAU, -190), ry=70): voilier(m)
        with m.repere((52, EAU, -250), ry=-60): voilier(m, 'F7D9A0', '2F78C8')
        with m.repere((-20, EAU, -84)): bouee_mer(m)
        for x, y, z, l, g in ((-95, 74, -430, 92, 5), (60, 112, -500, 120, 1), (150, 60, -470, 80, 9), (-210, 120, -520, 110, 3)):
            with m.repere((x, y, z)): nuage(m, g, l)
    # la mer : claire au pied du quai, puis la couleur du large (atelier/chantier/Mer.luau), avec des crêtes
    zs = np.array([QUAI + .2, -52, -70, -100, -150, -240, -420, -700]); xs = np.linspace(-520, 520, 21); t = np.clip((QUAI - zs) / 200, 0, 1) ** .5; C = coul('4FB3B8') * (1 - t[:, None]) + coul('3D82B4') * t[:, None]
    V = np.array([[(x, EAU, z) for z in zs] for x in xs]); nappe(m, V, 'Lisse', np.tile(C, (21, 1, 1)), envers=np.cross(V[1, 0] - V[0, 0], V[0, 1] - V[0, 0])[1] < 0); g = np.random.default_rng(11)
    for _ in range(90):
        z = -QUAI + 260 * g.uniform(0, 1) ** 1.7; x = g.uniform(-.75, .75) * (z + 30); l = g.uniform(2, 5) * (1 + z / 160); e = .12 + z / 700; u = np.linspace(-1, 1, 6)
        V = np.array([[(x + l * q, EAU + .04 + z / 4000, -z - (1 - q * q) * l * .12 + s * e * (1 - q * q)) for s in (-1, 1)] for q in u]); nappe(m, V, 'Lisse', 'CFEDEC', envers=np.cross(V[2, 0] - V[1, 0], V[1, 1] - V[1, 0])[1] < 0)


# ------------------------------------------------------------------ tout le lieu
def hangar(m):
    with m.fantome():
        [portique(m, z) for z in FERMES]; toiture(m); [long_pan(m, s) for s in (-1, 1)]; pignon(m); rail(m); [vantail(m, s) for s in (-1, 1)]; dallage(m)
    meubler(m); dehors(m)
