"""Accessoires de la map. Chaque fonction bâtit un objet posé au sol à l'origine, tourné vers z+ (vers soi), avec ses collisions.
CATALOGUE : nom de l'objet → fonction qui remplit un Modele. Les objets répétés ne sont enregistrés qu'une fois dans le jeu."""
from carte_port import *

SAC, CORDE, TERRE, ACIER = 'DDBF8A', 'E3CB98', 'C0683F', 'AEB8BE'
VERTS = ('6FA544', '5C9440', '86B84E', '4E8648')


def fil_debout(m):
    """Tourne le fil du bois de la dernière forme ajoutée."""
    p, n, u, c, t = m.mat['Bois'][-1]; m.mat['Bois'][-1] = (p, n, u[:, ::-1].copy(), c, t)


# ------------------------------------------------------------------ marchandises
def caisse(m, c=4., teinte='E3B57C', cadre='B9824F', image_=None, h=None, haut=True):
    """Caisse de bois à cadre et écharpes."""
    h = h or c; d, e, r = c / 2, .42 * c / 4 + .06, .16; boite(m, -d + r, d - r, .1, h - .12, -d + r, d - r, 'Bois', teinte, .02, sans='y', fil='x'); m.bloc(-d, d, 0, h, -d, d, 'Wood')
    for x in (-1, 1):
        for z in (-1, 1): boite(m, *sorted((x * d, x * (d - e))), 0, h, *sorted((z * d, z * (d - e))), 'Bois', cadre, .07, sans='y', fil='y')
    for k in range(4):
        with m.repere(ry=90 * k):
            for y in (0, h - e): boite(m, -d + e, d - e, y, y + e, d - e, d - .02, 'Bois', eclaircir(cadre, 1.04), .06, sans='xXz', fil='x')
            if image_ and k % 2 == 0:
                l = PLAN[image_][5] / PLAN[image_][6]; a = min(c * .29, (h - 2 * e) * .42 * l); image(m, image_, -a, a, h / 2 - a / l, h / 2 + a / l, d - r + .03)
            else: poutre(m, (-d + e, e, d - .24), (d - e, h - e, d - .24), .2, e * .8, 'Bois', cadre, .05, haut=(0, 0, 1))
    if haut: [boite(m, x - e / 2, x + e / 2, h - .13, h + .04, -d + e, d - e, 'Bois', cadre, .04, sans='yzZ', fil='z') for x in (-d * .42, d * .42)]


def tonneau(m, teinte='B87B48', cercle=FER, r=1.35, h=3.7):
    """Tonneau à quatre cercles, douves debout."""
    n = 13; galbe = lambda a: r * (1 - .16 * (2 * a - 1) ** 2); tourner(m, [(galbe(a), h * a) for a in np.linspace(0, 1, 5)], 'Bois', teinte, n, lisse=80); L = m.mat['Bois']; L[-4:] = [(p, q, u[:, ::-1].copy(), c, t) for p, q, u, c, t in L[-4:]]
    tourner(m, [(r * .84, h), (r * .74, h), (r * .74, h - .25), (0, h - .25)], 'Bois', eclaircir(teinte, 1.05), n, lisse=1)
    for a in (.10, .32, .68, .90): k, e = h * a, .15 / h; tourner(m, [(galbe(a - e) + .07, k - .15), (galbe(a + e) + .07, k + .15)] + ([(galbe(a + e) - .02, k + .15)] if a < .5 else []), 'Metal', cercle, n, lisse=1)
    m.cylindre(0, 0, r, 0, h, 'Wood')


def bidon(m, teinte='2C8C84', bande_='F6EBD2', image_='danger', r=1.3, h=3.9):
    """Fût d'acier à deux moulures."""
    p = [(r - .1, 0), (r, .1), (r, .16), (r - .06, .25), (r - .06, h * .33 - .16), (r + .05, h * .33), (r - .06, h * .33 + .16), (r - .06, h * .67 - .16), (r + .05, h * .67), (r - .06, h * .67 + .16), (r - .06, h - .25), (r, h - .16), (r, h - .08), (r - .1, h), (r - .2, h - .16), (0, h - .16)]
    tourner(m, p, 'Metal', teinte, 14, lisse=35, teintes=[teinte] * 6 + [bande_] + [teinte] * 8); rond(m, .5, h - .16, .3, .2, .14, 'Metal', FER, 8, .04); m.cylindre(0, 0, r, 0, h, 'Metal')


def conteneur(m, teinte, image_, ouvert=False, L=20., l=8., h=8.4, claire='FFFFFF'):
    """Conteneur le long de x : parois ondulées, cornières, portes à barres."""
    a, b, e = L / 2, l / 2, .5; sombre = eclaircir(teinte, .74); k = 15; x0, x1 = -a + e, a - e; pas = (x1 - x0) / k; X_ = np.concatenate([[x0 + i * pas + pas * q for q in (0, .22, .5, .72)] for i in range(k)] + [[x1]]); D = np.array([0, .26, .26, 0] * k + [0])
    for sg in (1, -1):
        for inv in ((False, True) if ouvert else (False,)):
            V = np.array([[(x, y, sg * (b - .32 + d - (.08 if inv else 0))) for y in (e, h - e)] for x, d in zip(X_, D)]); g = np.array([0, 0, sg * (-1 if inv else 1)]); uv = np.stack(np.broadcast_arrays(X_[:, None] / 10, np.array([[-e, -h + e]]) / 10), -1); P = V.reshape(-1, 3); i = np.arange(len(X_) - 1) * 2; q = np.stack([i, i + 2, i + 3, i + 1], 1)
            for f in q: n = np.cross(P[f[1]] - P[f[0]], P[f[3]] - P[f[0]]); n = unite(n if n @ g > 0 else -n); m.ajouter('Metal', P[f], np.tile(n, (4, 1)), [(0, 1, 2), (0, 2, 3)], teinte=eclaircir(teinte, .80 if inv else 1.), uv=uv.reshape(-1, 2)[f])
        if image_:
            with m.repere((0, 0, 0), ry=0 if sg > 0 else 180): boite(m, -5.3, 5.3, h * .5 - 2.25, h * .5 + 2.25, b - .3, b - .01, 'Metal', teinte, .05, sans='z'); image(m, image_, -5.1, 5.1, h * .5 - 2.12, h * .5 + 2.12, b + .015)
    for y0, y1 in ((0, e), (h - e, h)):
        for z in (-1, 1): boite(m, -a, a, y0, y1, *sorted((z * b, z * (b - e))), 'Metal', sombre, .07)
        if not ouvert or y0 > 0:
            for x in (-1, 1): boite(m, *sorted((x * a, x * (a - e))), y0, y1, -b + e, b - e, 'Metal', sombre, .07, sans='zZ')
    for x in (-1, 1):
        for z in (-1, 1): boite(m, *sorted((x * (a - e), x * a)), e, h - e, *sorted((z * (b - e), z * b)), 'Metal', sombre, .07, sans='yY'); [boite(m, *sorted((x * (a - .7), x * (a + .05))), y, y + .7, *sorted((z * (b - .7), z * (b + .05))), 'Metal', eclaircir(teinte, .55), .08) for y in (-.0, h - .68)]
    n = 7; [boite(m, -a + e + (L - 2 * e) * i / n, -a + e + (L - 2 * e) * (i + 1) / n, h - .28, h - .06 - .08 * (i % 2), -b + e, b - e, 'Metal', eclaircir(teinte, 1.02), .04, sans='yxXzZ') for i in range(n)]
    if ouvert:
        m.grille('Bois', (-a, .32, -b + e), X * L, Z * (l - 2 * e), 5, 2, Y, teinte='C89A68', fil='x'); m.grille('Metal', (-a + e, h - .3, -b + e), X * (L - 2 * e), Z * (l - 2 * e), 4, 2, -Y, teinte=eclaircir(teinte, .7)); m.bloc(-a, a, 0, .32, -b, b, 'WoodPlanks'); m.bloc(-a, a, h - .5, h, -b, b, 'Metal'); [m.bloc(-a, a, .32, h - .5, *sorted((z * b, z * (b - .5))), 'Metal') for z in (-1, 1)]
        for x, z in ((-1, 1), (1, -1)):  # portes rabattues
            with m.repere((x * a, 0, z * (b - .1)), ry=0): boite(m, *sorted((0, x * 3.6)), .4, h - .4, *sorted((0, -z * .3)), 'Metal', teinte, .07, col='Metal'); [tuyau(m, [(x * u, .5, z * .12), (x * u, h - .5, z * .12)], .08, 'Metal', ACIER, 5) for u in (1.0, 2.6)]
    else:
        m.bloc(-a, a, 0, h, -b, b, 'Metal')
        for x in (-1, 1):
            with sur_mur(m, 'z', x * (a - .16), x) as f:
                for q in (-1, 1): boite(m, *sorted((q * .05, q * (b - e))), e, h - e, -.2, 0, 'Metal', teinte, .05, sans='z'); [tuyau(m, [(q * u, .45, .16), (q * u, h - .45, .16)], .09, 'Metal', ACIER, 5) for u in (.75, 2.4)]; [boite(m, *sorted((q * u, q * (u + .95))), 3.2, 3.42, .14, .32, 'Metal', FER, .04) for u in (.75, 2.4)]
                image(m, 'danger', 1.1, 2.1, 5.6, 6.7, .03)


def sac(m, x, y, z, a, teinte, r, l=1.9, h=.95, p=1.15):
    """Sac de sable : un coussin bien rempli, pincé aux deux bouts."""
    n = 9; q = np.linspace(0, 2 * pi, n + 1) + .3; u = np.array([-1, -.84, -.42, .42, .84, 1.]); k = np.array([.36, .8, 1.01, 1.01, .8, .36]) * r.uniform(.97, 1.04); rond_ = lambda v: np.sign(v) * np.abs(v) ** .8
    V = np.stack([np.stack([np.full(n + 1, ui * l / 2), h / 2 + rond_(np.sin(q)) * h / 2 * ki, rond_(np.cos(q)) * p / 2 * ki], 1) for ui, ki in zip(u, k)]); C = coul(teinte) * (np.array([.78, .94, 1.01, 1.01, .94, .78])[:, None, None] * (1 + .06 * np.sin(q))[None, :, None])
    with m.repere((x, y, z), ry=a): nappe(m, V, 'Crepi', C, np.stack(np.broadcast_arrays(u[:, None] * .3, q[None] * .06), -1), envers=np.cross(V[1, 0] - V[0, 0], V[0, 1] - V[0, 0])[2] < 0); [m.ajouter('Crepi', V[i][:-1], [(s, 0, 0)] * n, [(0, j, j + 1) for j in range(1, n - 1)], teinte=eclaircir(teinte, .66)) for i, s in ((0, -1), (-1, 1))]


def sacs(m, n=4, rangs=3, rayon=None, ouverture=150., graine=1):
    """Muret de sacs de sable, droit (le long de x) ou en arc."""
    r = np.random.default_rng(graine); l, h = 2.0, .9
    for j in range(rangs):
        for i in range(n + 1 if j % 2 else n):
            if rayon: a = ((i + (0 if j % 2 else .5)) / n - .5) * ouverture; a = np.clip(a, -ouverture / 2 + 5, ouverture / 2 - 5); sac(m, rayon * sin(radians(a)), j * h * .93, rayon * cos(radians(a)) - rayon, a, eclaircir(SAC, r.uniform(.9, 1.07)), r, 1.95 * (.6 if j % 2 and i in (0, n) else 1), h, 1.35)
            else: x = (i + (0 if j % 2 else .5)) * l - n * l / 2; court = j % 2 and i in (0, n); x += (l / 4 if i == 0 else -l / 4) * bool(court); sac(m, x, j * h * .93, r.uniform(-.06, .06), r.uniform(-5, 5), eclaircir(SAC, r.uniform(.9, 1.07)), r, 1.95 * (.52 if court else 1), h, 1.35)
    H = rangs * h * .95
    if rayon:  # une âme sombre bouche les jours entre les sacs
        q = np.radians(np.linspace(-ouverture / 2 + 4, ouverture / 2 - 4, 9)); [m.ajouter('Lisse', np.array([[(R * sin(a), y, R * cos(a) - rayon) for y in (0, H - .55)] for a in q]).reshape(-1, 3), np.repeat([(s * sin(a), 0, s * cos(a)) for a in q], 2, 0), [t for i in range(8) for t in ((2 * i, 2 * i + 2, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 1))], teinte='6B5836') for R, s in ((rayon + .3, 1), (rayon - .3, -1))]
        k = max(3, round(ouverture / 32)); [m.bloc_libre((rayon * sin(radians(a)), H / 2, rayon * cos(radians(a)) - rayon), (2 * rayon * sin(radians(ouverture / k / 2)) + .4, H, 1.2), tourne(a), 'Sand') for a in ((i + .5) / k * ouverture - ouverture / 2 for i in range(k))]
    else: m.bloc(-n * l / 2, n * l / 2, 0, H, -.62, .62, 'Sand')


def bitte(m, corde=True):
    """Bitte d'amarrage et son cordage."""
    rond(m, 0, 0, 0, 1.25, .25, 'Metal', FER2, 14, .08); tourner(m, [(.95, .25), (.72, .5), (.66, 1.5), (.74, 1.75), (1.12, 2.0), (1.16, 2.25), (.9, 2.5), (0, 2.62)], 'Metal', FER, 14, lisse=45); m.cylindre(0, 0, 1.0, 0, 2.5, 'Metal')
    if corde: a = np.linspace(0, 2 * pi, 12)[:-1]; [tuyau(m, [(k * cos(q), y + .05 * sin(q * 2 + i), k * sin(q)) for q in a], .16, 'Lisse', CORDE, 4, boucle=True) for i, (k, y) in enumerate(((.84, .72), (.82, 1.0), (.83, 1.27)))]


def cordage(m):
    """Cordage lové au sol."""
    a = np.linspace(0, 2 * pi, 15)[:-1]; [tuyau(m, [(k * cos(q), y, k * sin(q)) for q in a], .18, 'Lisse', eclaircir(CORDE, .92 + .06 * (i % 3)), 4, boucle=True) for i, (k, y) in enumerate(((1.35, .16), (1.3, .46), (1.22, .75), (.95, .16)))]; tuyau(m, [(1.2, .8, .3), (1.9, .3, .6), (2.4, .14, .2), (2.9, .14, -.3)], .16, 'Lisse', CORDE, 5)


def touret(m, cable='E8743A', r=2.7, l=3.2):
    """Bobine de câble, axe le long de x."""
    for x in (-1, 1):
        with m.repere((x * l / 2, r, 0), rz=-90): tourner(m, [(0, -.18), (r - .08, -.18), (r, -.1), (r, .1), (r - .08, .18), (0, .18)], 'Bois', 'D6A46C', 18, lisse=30); tourner(m, [(.5, .18 if x > 0 else -.3), (.5, .3 if x > 0 else -.18)], 'Metal', FER, 8); [boite(m, 1.7 * cos(q) - .13, 1.7 * cos(q) + .13, .17 if x > 0 else -.28, .28 if x > 0 else -.17, 1.7 * sin(q) - .13, 1.7 * sin(q) + .13, 'Metal', FER, 0) for q in np.linspace(0, 2 * pi, 7)[:-1]]
    k = 6; q = np.linspace(-pi / 2, pi / 2, 4); w = (l - .36) / k
    with m.repere((0, r, 0), rz=-90): tourner(m, [(r * .74 + w * .42 * cos(a), -l / 2 + .18 + w * (i + .5) + w / 2 * sin(a)) for i in range(k) for a in q], 'Lisse', cable, 12, lisse=70)
    m._col('Cylindre', (0, r, 0), (l + .36, 2 * r, 2 * r), np.eye(3), 'Wood'); [boite(m, -l / 2 - .3, l / 2 + .3, 0, .5, z - .3, z + .3, 'Bois', '9C6B45', .08, fil='x') for z in (-1.5, 1.5)]


def palette(m, charge='sacs'):
    """Palette et son chargement."""
    [boite(m, -2.4, 2.4, .42, .6, -2.4 + i * .98, -1.62 + i * .98, 'Bois', eclaircir('D2A46E', .93 + .04 * (i % 3)), .04, fil='x') for i in range(5)]; [boite(m, x - .25, x + .25, 0, .42, -2.4, 2.4, 'Bois', 'A9764A', .04, fil='z') for x in (-2.1, 0, 2.1)]; r = np.random.default_rng(4)
    if charge == 'sacs':
        for j in range(3): [sac(m, x if j % 2 else z, .6 + j * .82, z if j % 2 else x, 0 if j % 2 else 90, ('DECDA6', 'CDB88C')[(i + j) % 2], r, 2.2, .95, 1.5) for i, (x, z) in enumerate(((-1.1, -1.5), (1.1, -1.5), (-1.1, 0), (1.1, 0), (-1.1, 1.5), (1.1, 1.5)))]
        m.bloc(-2.4, 2.4, 0, 3.1, -2.4, 2.4, 'Sand')
    else:
        for i, (x, z, a, y) in enumerate(((-1.15, -1.1, 4, .6), (1.15, -1.15, -3, .6), (-1.1, 1.15, 2, .6), (1.2, 1.1, 7, .6), (0, 0, 15, 2.6))):
            with m.repere((x, y, z), ry=a): boite(m, -1, 1, 0, 2, -1, 1, 'Lisse', 'D9A868', .1, sans='y'); boite(m, -.22, .22, 1.9, 2.02, -1.01, 1.01, 'Lisse', 'F0D9A8', .01, sans='y'); image(m, 'etiq_fragile' if i % 2 else 'etiq_boulon', -.55, .55, .5, 1.45, 1.02)
        m.bloc(-2.4, 2.4, 0, 2.6, -2.4, 2.4, 'Cardboard'); m.bloc_libre((0, 3.6, 0), (2, 2, 2), tourne(15), 'Cardboard')


def munitions(m, teinte='6E7F45'):
    """Caisse de matériel peinte, couvercle à fermoirs."""
    boite(m, -2, 2, 0, 1.75, -1.1, 1.1, 'Bois', teinte, .08, sans='y', fil='x'); boite(m, -2.1, 2.1, 1.7, 2.25, -1.2, 1.2, 'Bois', eclaircir(teinte, 1.12), .1, fil='x'); [boite(m, x - .16, x + .16, 1.2, 2.0, 1.05, 1.3, 'Metal', 'E2B23A', .05) for x in (-1.2, 1.2)]; [boite(m, x - .14, x + .14, .02, 1.7, 1.02, 1.17, 'Bois', eclaircir(teinte, .8), .04, sans='z', fil='y') for x in (-1.85, 1.85)]; image(m, 'etiq_boulon', -.62, .62, .35, 1.42, 1.115)
    for x in (-1, 1): tuyau(m, [(x * 2.0, 1.2, -.5), (x * 2.25, .95, -.5), (x * 2.25, .95, .5), (x * 2.0, 1.2, .5)], .08, 'Lisse', CORDE, 5)
    m.bloc(-2.1, 2.1, 0, 2.25, -1.2, 1.2, 'Wood')


# ------------------------------------------------------------------ mobilier
def lampadaire(m, h=11.5):
    c = '2E4C56'; tourner(m, [(.95, 0), (.95, .5), (.7, .7), (.62, 1.6), (.72, 1.8), (.38, 2.1), (.28, 3), (.24, h * .75), (.36, h * .76), (.36, h * .79), (.2, h * .81), (.16, h)], 'Metal', c, 8, lisse=50); boule(m, 0, h + .1, 0, .28, 'Metal', 'E2B23A', 8, 6); m.cylindre(0, 0, .5, 0, h, 'Metal')
    for sg in (-1, 1):
        a = np.linspace(0, pi, 6); tuyau(m, [(0, h - 1.6, 0), (sg * .6, h - .9, 0)] + [(sg * (1.5 - .7 * cos(q)), h - .6 + .55 * sin(q), 0) for q in a], .11, 'Metal', c, 5, bouts=False)
        with m.repere((sg * 2.2, h - 2.35, 0)): lampe(m, .58, 1.4, c)


def banc(m, l=5.6):
    for x in (-1, 1): prisme(m, [(-1, 0), (-.6, 0), (-.45, 1.2), (.75, 1.2), (.95, 0), (1.3, 0), (1.1, 1.65), (-.45, 1.65), (-.95, 3.6), (-1.3, 3.6)], -.14, .14, 'Metal', '2E4C56', .05, dos=True) if False else None
    for x in (-l / 2 + .6, l / 2 - .6):
        with m.repere((x, 0, 0), ry=-90): prisme(m, [(-.95, 0), (-.6, 0), (-.5, 1.45), (.75, 1.45), (.85, 0), (1.2, 0), (1.05, 1.75), (-.5, 1.75), (-1.0, 3.7), (-1.3, 3.7)], -.13, .13, 'Metal', '2E4C56', .05, dos=True)
    for z in (-.35, .15, .65): boite(m, -l / 2, l / 2, 1.72, 1.95, z - .2, z + .2, 'Bois', 'C98B52', .06, fil='x')
    for y, z in ((2.35, -.62), (2.85, -.75), (3.35, -.88)): poutre(m, (-l / 2, y, z), (l / 2, y, z), .2, .4, 'Bois', 'C98B52', .06)
    m.bloc(-l / 2, l / 2, 0, 1.95, -.95, .95, 'Wood'); m.bloc(-l / 2, l / 2, 1.95, 3.7, -1.1, -.6, 'Wood')


def parasol(m, c1, c2, r=3.4, h=8., toile=True):
    """Table ronde, deux chaises et parasol rayé."""
    if toile: tuyau(m, [(0, 0, 0), (0, h, 0)], .12, 'Bois', 'E8D5B0', 6)
    rond(m, 0, 0, 0, .95, .3, 'Taille', PIERRE, 12, .08); rond(m, 0, 2.85, 0, 1.75, .2, 'Bois', 'D9A066', 16, .06, dessous=True); tourner(m, [(.7, .3), (.22, .6), (.2, 2.4), (.6, 2.85)], 'Metal', '2E4C56', 8)
    n = 10 if toile else 0
    for i in range(n):
        q = np.linspace(2 * pi * i / n, 2 * pi * (i + 1) / n, 3); c = c1 if i % 2 else c2
        for e in (False, True): V = np.array([[(k * r * cos(a), h - 1.75 * k ** 1.5 + (.0 if j != 1 else -.12 * k) - (.06 if e else 0), k * r * sin(a)) for k in (0.02, .5, 1.)] for j, a in enumerate(q)]); nappe(m, V, 'Lisse', eclaircir(c, .82) if e else c, envers=(np.cross(V[1, 1] - V[0, 1], V[0, 2] - V[0, 1])[1] < 0) != e)
        V = np.array([[(r * cos(a), h - 1.75 - (.12 if j == 1 else 0) - d * (1.25 if j == 1 else 1), r * sin(a)) for d in (0, .5)] for j, a in enumerate(q)]); [nappe(m, V, 'Lisse', eclaircir(c, .95), envers=((np.cross(V[1, 0] - V[0, 0], V[0, 1] - V[0, 0]) @ np.array([cos(q[1]), 0, sin(q[1])])) < 0) != e) for e in (False, True)]
    m.cylindre(0, 0, 1.7, 0, 3.05, 'Wood')
    if toile: boule(m, 0, h + .1, 0, .2, 'Metal', 'E2B23A', 8, 5); m.cylindre(0, 0, .3, 3, h, 'Wood')
    for a in (55, 200):
        with m.repere((2.75 * sin(radians(a)), 0, 2.75 * cos(radians(a))), ry=a + 180): chaise(m, c1)
    with m.repere((.6, 3.05, .5)): tourner(m, [(.42, 0), (.45, .04), (.16, .06), (.25, .2), (.3, .45), (.26, .45), (.2, .2), (0, .16)], 'Lisse', 'FFF6E2', 10)


def chaise(m, c):
    [tuyau(m, [(x, 0, z * 1.1), (x, 1.75, z)], .09, 'Metal', '2E4C56', 5) for x in (-.65, .65) for z in (-.6, .6)]; boite(m, -.8, .8, 1.72, 1.92, -.75, .75, 'Lisse', c, .08); q = np.linspace(0, pi, 7); tuyau(m, [(-.7, 1.8, -.7)] + [(-.7 * cos(a), 3.1 + .45 * sin(a), -.95) for a in q] + [(.7, 1.8, -.7)], .09, 'Metal', '2E4C56', 5); boite(m, -.6, .6, 2.6, 3.2, -1.0, -.86, 'Lisse', c, .05); m.bloc(-.8, .8, 0, 1.92, -.75, .75, 'Metal')


def pot(m, plante='laurier', r=1.1, h=1.9, graine=0):
    tourner(m, [(r * .62, 0), (r * .92, h * .78), (r * 1.08, h * .8), (r * 1.08, h), (r * .9, h), (r * .86, h * .86), (0, h * .86)], 'Lisse', TERRE, 12, lisse=30, teintes=[TERRE, TERRE, 'CF7A4E', 'CF7A4E', 'A85733', '6B4A33']); m.cylindre(0, 0, r, 0, h, 'Slate'); g = np.random.default_rng(graine)
    if plante == 'laurier': boules(m, 0, h + .8, 0, 1.3, VERTS[1], 6, graine, .9, (1, .8, 1), (7, 4)); [boule(m, *p, .24, 'Lisse', c, 5, 3, 1., -40) for p, c in (((1.12 * cos(a), h + 1.0 + .7 * sin(a * 3), 1.12 * sin(a)), 'F26D85') for a in g.uniform(0, 6.28, 7))]
    elif plante == 'boule': tuyau(m, [(0, h * .8, 0), (.05, h + 2.2, 0)], .14, 'Bois', '8C6444', 6); feuillage(m, 0, h + 3.1, 0, 1.45, VERTS[0], 11, 7)
    elif plante == 'agave': touffe(m, 0, h * .85, 0, 1.9, '7FB08A', 13, 1.0, graine, .3)
    else: touffe(m, 0, h * .85, 0, 1.6, VERTS[2], 14, 1.25, graine, .2)


def palmier(m, h=17., penche=2.4, graine=0, bac=True):
    """Palmier : tronc annelé, couronne de palmes retombantes."""
    g = np.random.default_rng(graine); n = 9; t = np.linspace(0, 1, n); axe = np.stack([penche * t ** 2, h * t, 0 * t], 1); P, R = [], []
    for i in range(n - 1): P += [axe[i], axe[i] * .12 + axe[i + 1] * .88]; k = 1 - .5 * t[i]; R += [.62 * k, .80 * k]
    P, R = np.array(P + [axe[-1]]), np.array(R + [.4]); q = np.linspace(0, 2 * pi, 12); V = P[:, None] + R[:, None, None] * np.stack([np.cos(q), 0 * q, np.sin(q)], 1); C = np.where(np.arange(len(P)) % 2, 1., 0.)[:, None, None] * (coul('DDB079') - coul('86592F')) + coul('86592F')   # anneaux en cornet : sombres au creux, clairs au bord
    nappe(m, V, 'Lisse', np.broadcast_to(C, V.shape)); som = axe[-1]; boule(m, *som, .95, 'Lisse', '9C8045', 8, 6, .8); [boule(m, *(som + (cos(a) * .85, -.75, sin(a) * .85)), .42, 'Lisse', 'A8683A', 7, 5) for a in (0.3, 2.2, 4.3)]
    for j in range(12):
        a = 2 * pi * (j + g.uniform(-.2, .2)) / 12; L = (6.8 if j % 2 else 5.8) * g.uniform(.92, 1.08); mont = (.52 if j % 2 else 1.0) + g.uniform(-.08, .08); d = np.array([cos(a), 0, sin(a)]); c = np.array([-sin(a), 0, cos(a)]); k = 5; s = np.linspace(0, 1, k + 1); mil = np.array([som + (0, .3, 0) + d * L * (q * .95 if j % 2 else q * .86) + Y * (L * (mont * q - 1.15 * q ** 2)) for q in s]); w = np.array([.14, 1.0, 1.25, 1.15, .75, .05]); V = []
        for q in range(k + 1): e = w[q] * (1.0 if q % 2 else .86); V.append([mil[q] + c * e - Y * e * .55, mil[q] + Y * .06, mil[q] - c * e - Y * e * .55])
        V = np.array(V); C = np.stack([np.tile(coul('5F9E42'), (k + 1, 1)), np.tile(coul('8CC256'), (k + 1, 1)), np.tile(coul('6BAA48'), (k + 1, 1))], 1) * np.linspace(.86, 1.08, k + 1)[:, None, None]
        for e in (False, True): nappe(m, V, 'Lisse', C * (.78 if e else 1), envers=(np.cross(V[2, 1] - V[1, 1], V[1, 2] - V[1, 1])[1] < 0) != e)
    m.cylindre(penche * .1, 0, .8, 0, h * .55, 'Wood')
    if bac: rond(m, 0, 0, 0, 2.2, 1.1, 'Taille', PIERRE, 16, .15); rond(m, 0, .9, 0, 1.8, .28, 'Lisse', '7A5638', 14, .05); touffe(m, 1.1, 1.1, .6, .9, VERTS[0], 6, 1, 3); touffe(m, -1.0, 1.1, -.5, .8, VERTS[2], 6, 1, 5); m.cylindre(0, 0, 2.2, 0, 1.1, 'Slate')


def cypres(m, h=17., r=2.0, graine=0):
    """Cyprès : ses feuilles descendent jusqu'au sol, on ne passe donc pas au travers."""
    g = np.random.default_rng(graine); tuyau(m, [(0, 0, 0), (0, 2, 0)], .35, 'Bois', '7A5638', 6); k = 9; n = 9; t = np.linspace(0, 1, k); V = np.array([[(r * (sin(pi * min(1, q * 1.02) ** .62) ** .8 * (1 + g.uniform(-.10, .10)) + .02) * cos(a), 1.2 + h * q + g.uniform(-.15, .15), r * (sin(pi * min(1, q * 1.02) ** .62) ** .8 * (1 + g.uniform(-.1, .1)) + .02) * sin(a)) for a in np.linspace(0, 2 * pi, n + 1)] for q in t]); V[:, -1] = V[:, 0]; C = np.tile(coul('4F8248'), (k, n + 1, 1)) * np.linspace(1.1, 1.7, k)[:, None, None]; nappe(m, V, 'Feuillage', C, np.stack(np.broadcast_arrays(np.linspace(0, 3, n + 1)[None], -(1.2 + h * t[:, None]) / 5), -1), envers=(np.cross(V[4, 0] - V[3, 0], V[3, 1] - V[3, 0]) @ np.array([1, 0, 0])) < 0); m.cylindre(0, 0, r * .8, 0, h * .75, 'Wood')


def pin(m, h=15., graine=0):
    """Pin parasol."""
    g = np.random.default_rng(graine); tuyau(m, [(0, 0, 0), (.5, h * .4, .2), (.2, h * .8, 0)], .5, 'Bois', '8F6242', 7, rayons=[.7, .5, .38]); [tuyau(m, [(.35, h * .6, .1), (x, h * .84, z)], .2, 'Bois', '8F6242', 5) for x, z in ((2.6, .8), (-2.2, 1.4), (.4, -2.6))]
    for x, y, z, r in ((0, .92, 0, 3.6), (3.0, .86, 1.0, 2.7), (-2.7, .87, 1.5, 2.8), (.6, .85, -3.0, 2.7), (-1.6, .95, -1.6, 2.5)): feuillage(m, x, h * y, z, r, eclaircir('5C9A4C', g.uniform(.9, 1.12)), 8, 5, .55)
    m.cylindre(.2, 0, .6, 0, h * .8, 'Wood')


def buisson(m, r=2., graine=0, teinte=VERTS[0]): boules(m, 0, r * .45, 0, r * 1.1, teinte, 5, graine, .8, (1, .45, 1), (7, 4))


def barque(m, coque='2C8C84', liston='F6EBD2', cale_=True):
    """Barque de pêche, le long de z, calée sur deux tins."""
    L, l, h, y0 = 11., 2.3, 2.3, .8; k = 13; s = np.linspace(-1, 1, k); W = l * (1 - np.abs(s) ** 2.6) ** .72; H = h + .7 * np.abs(s) ** 2.4 * (1 + .3 * s); W[0], W[-1] = .04, .04; f = np.array([0, .25, .45, .54, .72, .87, 1.]); P = lambda e: np.array([[(sg * max(0, (W[i] - e)) * sin(q * pi / 2) ** .75, y0 + .25 * abs(s[i]) ** 3 + e * .7 + (H[i] - e * .7 * (1 - q)) * (1 - cos(q * pi / 2)) ** .9, s[i] * (L / 2 - e)) for sg, q in [(-1, a) for a in f[:0:-1]] + [(1, a) for a in f]] for i in range(k)])
    V = P(0); c = [liston, coque, coque, 'F6EBD2', 'B5473A', 'B5473A']; nappe(m, V, 'Lisse', cases=np.tile(np.stack([coul(b) for b in c + c[::-1]]), (k - 1, 1, 1)), envers=np.cross(V[6, 8] - V[5, 8], V[5, 9] - V[5, 8])[0] < 0); I = P(.22); nappe(m, I, 'Bois', 'D9A870', envers=np.cross(I[6, 8] - I[5, 8], I[5, 9] - I[5, 8])[0] > 0, fil='z')
    for j in (0, -1): tuyau(m, (V[:, j] + I[:, j]) / 2 + (0, .05, 0), .2, 'Bois', 'A8683A', 6)
    for z in (-2.4, .2, 2.8): w = .95 * l * (1 - ((abs(z) + .45) / 5.5) ** 2.6) ** .72 - .3; boite(m, -w, w, y0 + 1.55, y0 + 1.75, z - .45, z + .45, 'Bois', 'C98B52', .05, fil='x')
    for x in (-1, 1): poutre(m, (x * .7, y0 + 2.0, -3.6), (x * 1.0, y0 + 2.2, 3.4), .16, .16, 'Bois', 'E8D5B0', .04); boite(m, *sorted((x * .55, x * .9)), y0 + 1.95, y0 + 2.1, -4.7, -3.3, 'Bois', 'E8D5B0', .04)
    if cale_: [boite(m, -1.9, 1.9, 0, .9, z - .35, z + .35, 'Bois', '9C6B45', .1, fil='x') for z in (-2.6, 2.6)]; [prisme(m, [(sg * 1.9, .85), (sg * .9, .85), (sg * 1.9, 1.7)], z - .3, z + .3, 'Bois', '9C6B45', .05, dos=True) for sg in (-1, 1) for z in (-2.6, 2.6)]
    m.bloc(-l + .2, l - .2, 0, y0 + h, -3.2, 3.2, 'Wood'); m.bloc(-1.4, 1.4, y0, y0 + h + .4, -5, 5, 'Wood')


def casiers(m):
    """Trois casiers à homards empilés et un filet."""
    for i, (x, y, z, a) in enumerate(((-1.35, 0, 0, 4), (1.4, 0, .1, -6), (0, 1.75, 0, 3))):
        with m.repere((x, y, z), ry=a):
            boite(m, -1.2, 1.2, 0, .18, -1.6, 1.6, 'Bois', 'B9824F', .04, fil='z'); q = np.linspace(0, pi, 7); V = np.array([[(1.08 * cos(t), .2 + 1.42 * sin(t) ** .8, w) for t in q] for w in (-1.5, 1.5)]); nappe(m, V, 'Lisse', '7C6A4A', envers=np.cross(V[1, 3] - V[0, 3], V[0, 4] - V[0, 3])[1] < 0); [m.ajouter('Lisse', np.r_[V[j]], [(0, 0, s)] * 7, [(0, o, o + 1) for o in range(1, 6)], teinte='5E5038') for j, s in ((0, -1), (1, 1))]
            for w in (-1.5, 0, 1.5): tuyau(m, [(1.15 * cos(t), .2 + 1.5 * sin(t) ** .8, w) for t in q], .09, 'Bois', 'E0B27A', 5)
            [tuyau(m, [(1.15 * cos(t), .2 + 1.5 * sin(t) ** .8, -1.55), (1.15 * cos(t), .2 + 1.5 * sin(t) ** .8, 1.55)], .06, 'Bois', 'E0B27A', 4, bouts=False) for t in q[1:-1:2]]
    [boule(m, x, .42, z, .42, 'Lisse', c, 8, 6) for x, z, c in ((2.9, 1.0, ORANGE), (3.2, .1, 'F6EBD2'), (-2.9, .9, ORANGE))]; m.bloc(-2.6, 2.6, 0, 1.75, -1.6, 1.6, 'Wood'); m.bloc(-1.2, 1.2, 1.75, 3.4, -1.6, 1.6, 'Wood')


def canon(m):
    """Vieux canon de rempart, bouche vers z+."""
    b = '9C6B45'
    for x in (-1, 1): prisme_cote(m, x * .85, .32, [(-2.4, .7), (1.7, .7), (1.7, 2.1), (.6, 2.3), (-.4, 1.75), (-1.4, 1.5), (-2.4, 1.2)], b); [rond_x(m, x * 1.15, .62, z, .62, .34 * x, '7A5236') for z in (-1.6, 1.1)]
    [boite(m, -.9, .9, .8, 1.15, z - .25, z + .25, 'Bois', b, .05) for z in (-1.6, 1.1)]
    with m.repere((0, 2.45, .6), rx=86): tourner(m, [(0, -3.1), (.2, -3.05), (.24, -2.75), (.12, -2.6), (.45, -2.5), (.72, -2.2), (.74, -1.2), (.82, -1.15), (.82, -.95), (.68, -.9), (.62, .4), (.68, .45), (.68, .62), (.56, .7), (.5, 2.5), (.72, 2.75), (.72, 3.0), (.42, 3.05), (.4, 2.2), (0, 2.2)], 'Metal', '4B5563', 11, lisse=35); tuyau(m, [(-1.05, 0, 0), (1.05, 0, 0)], .24, 'Metal', '4B5563', 8)
    m.bloc(-1.4, 1.4, 0, 2.3, -2.4, 1.9, 'Wood'); m.bloc(-.75, .75, 2.3, 3.2, -2.2, 3.6, 'Metal')
    [boule(m, 2.6 + x, .42 + y, -1.2 + z, .42, 'Metal', '3A3F4C', 8, 5) for x, y, z in ((0, 0, 0), (.84, 0, 0), (.42, 0, .73), (.42, .68, .25))]
def prisme_cote(m, x, ep, P, teinte, mat='Bois'):
    with m.repere((x, 0, 0), ry=-90): prisme(m, P, -ep / 2, ep / 2, mat, teinte, .06, dos=True)
def rond_x(m, x, y, z, r, h, teinte, mat='Bois', n=12):
    a, b = sorted((x, x + h)); rond(m, a, y, z, r, b - a, mat, teinte, n, .06, axe='x', dessous=True); [rond(m, q, y, z, r * .28, .08, 'Metal', FER, 8, .03, axe='x', dessous=True) for q in (a - .06, b - .02)]


def etal(m, c1, c2, denree='poisson', l=8.):
    """Étal de marché bâché, marchandises en cagettes inclinées."""
    p = 3.6; [boite(m, *sorted((x * (l / 2 - .3), x * l / 2)), 0, 7.6 if z < 0 else 6.7, *sorted((z * (p / 2 - .3), z * p / 2)), 'Bois', 'B9824F', .05, sans='y', fil='y') for x in (-1, 1) for z in (-1, 1)]; boite(m, -l / 2 + .1, l / 2 - .1, .5, 2.5, -p / 2 + .1, p / 2 - .15, 'Bois', eclaircir(c1, 1.0), .06, sans='', fil='x'); boite(m, -l / 2 - .1, l / 2 + .1, 2.45, 2.75, -p / 2 - .1, p / 2 + .1, 'Bois', 'E0B27A', .07, fil='x'); m.bloc(-l / 2, l / 2, 0, 2.75, -p / 2, p / 2, 'Wood'); n = 8; r = np.random.default_rng(len(denree))
    for i in range(n):
        a, b = -l / 2 - .5 + (l + 1) * i / n, -l / 2 - .5 + (l + 1) * (i + 1) / n; c = c1 if i % 2 else c2; V = np.array([[(x, 8.0 - .36 * (z + p / 2) + .12 * sin((z + p / 2) * .9), z) for z in np.linspace(-p / 2 - .5, p / 2 + 1.1, 4)] for x in (a, b)]); [nappe(m, V - (0, .06 * e, 0), 'Lisse', eclaircir(c, .8 if e else 1), envers=(np.cross(V[1, 0] - V[0, 0], V[0, 1] - V[0, 0])[1] < 0) != bool(e)) for e in (0, 1)]
        f = V[0, -1, 1]; z = p / 2 + 1.1; P = [(a, f), (a, f - .55), ((a + b) / 2, f - .85), (b, f - .55), (b, f)]; [m.ajouter('Lisse', [(x, y, z) for x, y in P], [(0, 0, s)] * 5, [(0, 1, 2), (0, 2, 3), (0, 3, 4)], teinte=eclaircir(c, .95)) for s in (1, -1)]
    k = 3; w = (l - .6) / k
    for i in range(k):
        with m.repere((-l / 2 + .3 + w * (i + .5), 2.85, .1), rx=14):
            boite(m, -w / 2 + .1, w / 2 - .1, 0, .16, -1.45, 1.45, 'Bois', 'D2A46E', .03, fil='x'); [boite(m, *q, 'Bois', 'E0B27A', .04) for q in ((-w / 2 + .08, w / 2 - .08, .1, .62, 1.38, 1.52), (-w / 2 + .08, w / 2 - .08, .1, .62, -1.52, -1.38), (-w / 2 + .08, -w / 2 + .2, .1, .55, -1.4, 1.4), (w / 2 - .2, w / 2 - .08, .1, .55, -1.4, 1.4))]
            if denree == 'poisson':
                m.grille('Lisse', (-w / 2 + .2, .4, -1.4), X * (w - .4), Z * 2.8, 1, 1, Y, teinte='D7EEF4')
                for j in range(4): poisson(m, -.75 + j * .5, .52, r.uniform(-.1, .1), 1.05, ('8FB4C9', 'E88A5C', 'B7C7A0')[i], r.uniform(-8, 8))
            elif denree == 'fruits': [boule(m, x + r.uniform(-.05, .05), .42 + y, z, .37, 'Lisse', ('E8743A', 'E2503C', 'F2C23A')[i], 6, 3, 1., -5) for y, L in ((0, 3), (.3, 2)) for x in np.linspace(-.7, .7, 3)[:L] + .35 * (y > 0) for z in np.linspace(-1.0, 1.0, 4)[:L + 1] + .33 * (y > 0)]
            else: [ecrou(m, x, .5 + r.uniform(0, .25), z, .46, ('AEB8BE', 'E2B23A', 'C98B52')[i], r.uniform(0, 60), r.uniform(-25, 25)) for x in np.linspace(-.6, .6, 2) for z in np.linspace(-.95, .95, 3)]
    if denree != 'fruits':
        with m.repere((0, 0, p / 2 - .14)): image(m, 'etiq_poisson' if denree == 'poisson' else 'etiq_boulon', -.75, .75, .85, 2.1, .02)


def poisson(m, x, y, z, l, teinte, a=0):
    with m.repere((x, y, z), ry=a): t = np.array([-1, -.8, -.4, .1, .55, .75]); w = np.array([.02, .16, .24, .2, .08, .05]); q = np.linspace(0, 2 * pi, 7); V = np.array([[(w[i] * .75 * cos(b), w[i] * .8 * sin(b), t[i] * l) for b in q] for i in range(6)]); C = np.tile(coul(teinte), (6, 7, 1)); C[:, [4, 5]] = coul('F2F2EA'); nappe(m, V, 'Lisse', C, envers=np.cross(V[3, 1] - V[2, 1], V[2, 2] - V[2, 1])[1] < 0); [m.ajouter('Lisse', [(0, 0, .7 * l), (-.22, .02, 1.02 * l), (.22, .02, 1.02 * l)], [(0, s, 0)] * 3, [(0, 1, 2)], teinte=eclaircir(teinte, .85)) for s in (1, -1)]
def ecrou(m, x, y, z, r, teinte, a=0, b=0):
    with m.repere((x, y, z), ry=a, rx=90 + b): prisme(m, [(r * cos(q), r * sin(q)) for q in np.radians(np.arange(0, 360, 60))], -r * .4, r * .4, 'Metal', teinte, .05, [[(r * .5 * cos(q), r * .5 * sin(q)) for q in np.linspace(0, 2 * pi, 9)[:-1]]], dos=True)


def panneau(m, L=(('quai1', 1), ('quai2', -1), ('cale', 1))):
    tuyau(m, [(0, 0, 0), (0, 8.2, 0)], .2, 'Bois', 'A8683A', 7); boule(m, 0, 8.3, 0, .3, 'Metal', 'E2B23A', 8, 6); rond(m, 0, 0, 0, .8, .3, 'Taille', PIERRE, 12, .08); m.cylindre(0, 0, .3, 0, 8, 'Wood')
    for i, (n, s) in enumerate(L):
        with m.repere((0, 6.4 - i * 1.4, 0), ry=(8, -12, 20)[i % 3]), m.repere((s * .9, 0, 0)):
            for k in (0, 180):
                with m.repere(ry=k): boite(m, -2, 2, 0, 1.2, 0, .3, 'Bois', 'E0B27A', .05, sans='z'); image(m, n, -1.85, 1.85, .02, 1.18, .315)


def reservoir(m, teinte='B9C4C6'):
    """Citerne de toit sur pieds."""
    [boite(m, x - .18, x + .18, 0, 2.2, z - .18, z + .18, 'Metal', FER2, .04, sans='yY') for x in (-1.5, 1.5) for z in (-1.5, 1.5)]; tourner(m, [(0, 2.1), (2.1, 2.1), (2.2, 2.3), (2.2, 3.5), (2.28, 3.6), (2.2, 3.7), (2.2, 5.1), (2.28, 5.2), (2.2, 5.3), (2.2, 6.4), (1.9, 6.9), (.5, 7.3), (.5, 7.6), (0, 7.65)], 'Metal', teinte, 16, lisse=30); tuyau(m, [(2.2, 2.8, 0), (2.9, 2.8, 0), (2.9, 0, 0)], .15, 'Metal', 'B5623C', 6); m.cylindre(0, 0, 2.2, 0, 7, 'Metal')


def tasse(m):
    """La grande tasse du Café Boulon."""
    tourner(m, [(2.2, 0), (3.6, .3), (4.4, .75), (4.5, .95), (4.3, .95), (2.4, .55), (0, .5)], 'Lisse', 'FFF6E2', 24, lisse=50); tourner(m, [(1.5, .5), (1.9, .9), (2.6, 2.1), (2.95, 3.6), (3.0, 4.6), (2.8, 4.65), (2.75, 4.2), (0, 4.2)], 'Lisse', 'FFF6E2', 24, lisse=50, teintes=['FFF6E2'] * 3 + ['C8412F'] + ['FFF6E2'] * 2 + ['6B3F28']); a = np.linspace(-1.35, 1.35, 9); tuyau(m, [(2.55 + 1.35 * cos(q), 2.9 + 1.25 * sin(q), 0) for q in a], .3, 'Lisse', 'FFF6E2', 8)
    for k in (0, 180):
        with m.repere((0, 2.75, 0), ry=k):
            with m.repere((0, 0, 2.62), rx=13): prisme(m, [(1.05 * cos(q), 1.05 * sin(q)) for q in np.radians(np.arange(0, 360, 60))], -.3, .28, 'Lisse', 'C8412F', .06, [[(.5 * cos(q), .5 * sin(q)) for q in np.linspace(0, 2 * pi, 13)[:-1]]])
    m.cylindre(0, 0, 4.2, 0, .8, 'Marble'); m.cylindre(0, 0, 2.7, .8, 4.6, 'Marble')
    for i, (x, h) in enumerate(((-.9, 3.0), (.2, 4.2), (1.1, 2.7))): t = np.linspace(0, 1, 9); tuyau(m, [(x + .55 * sin(q * 6 + i), 4.3 + h * q, .2 * (i - 1)) for q in t], .3, 'Lisse', 'FFFDF4', 6, rayons=.1 + .32 * np.sin(np.pi * t) ** .7)


def triporteur(m, teinte='E2503C', bache='FFF3DA', roue=True):
    """Petit triporteur de livraison, avant vers z+."""
    R = .95
    for x, z in ((0, 3.4), (-1.95, -2.5), (1.95, -2.5)): rond(m, x - .28, R, z, R, .56, 'Lisse', '3A3B45', 16, .14, axe='x', dessous=True); [rond(m, x + s * .28 - (.04 if s < 0 else 0), R, z, .5, .06, 'Metal', 'F6EBD2', 12, .02, axe='x', dessous=True) for s in (-1, 1)]
    k = [(-.6, 1.0), (4.1, 1.0), (4.45, 1.5), (4.4, 2.6), (3.75, 3.1), (3.1, 5.3), (2.6, 5.75), (.2, 5.8), (-.45, 5.4), (-.6, 4.6)]
    with m.repere(ry=-90): prisme(m, k, 0, 1.75, 'Metal', teinte, .22, lisse=40); prisme(m, k, 0, -1.75, 'Metal', teinte, .22, lisse=40)
    for x, s in ((1.76, 1), (-1.76, -1)):
        with sur_mur(m, 'z', x, s) as f: P = [(f(3.0), 3.2), (f(2.55), 5.0), (f(.4), 5.0), (f(.4), 3.2)]; prisme(m, P, -.02, .03, 'Lisse', '7FB8CC', 0); boite(m, *sorted((f(.2), f(.35))), 1.4, 5.1, 0, .05, 'Metal', eclaircir(teinte, .7), 0, sans='z'); boite(m, *sorted((f(2.2), f(2.7))), 2.55, 2.75, 0, .16, 'Metal', ACIER, .03, sans='z')
    with m.repere((0, 3.12, 3.78), rx=-16.5): boite(m, -1.45, 1.45, .12, 2.05, -.06, .05, 'Lisse', '8CC6D8', .02, sans='z'); boite(m, -.06, .06, .1, 2.1, 0, .1, 'Metal', teinte, .02, sans='z')
    [rond(m, x, 2.15, 4.35, .38, .22, 'Lisse', 'FFF0B8', 14, .06, axe='z') for x in (-1.05, 1.05)]; [tourner_z(m, x, 2.15, 4.32, .46) for x in (-1.05, 1.05)]; boite(m, -1.5, 1.5, 1.1, 1.4, 4.3, 4.62, 'Metal', ACIER, .1); prisme_garde(m, teinte); boite(m, -.5, .5, 1.55, 1.95, 4.42, 4.5, 'Lisse', 'FFF6E2', .03)
    boite(m, -1.9, 1.9, 1.35, 1.7, -4.4, -.55, 'Metal', FER2, .06); [boite(m, *q, 'Bois', 'C98B52', .06, fil=g) for q, g in (((-2.05, -1.85, 1.6, 2.9, -4.5, -.6), 'z'), ((1.85, 2.05, 1.6, 2.9, -4.5, -.6), 'z'), ((-2.05, 2.05, 1.6, 2.9, -4.6, -4.4), 'x'), ((-2.05, 2.05, 1.6, 2.9, -.75, -.55), 'x'))]; q = np.linspace(0, pi, 9)
    for e in (0, 1): V = np.array([[(-(2.0 - .08 * e) * cos(a), 2.85 + (2.6 - .08 * e) * sin(a) ** .55, z) for a in q] for z in (-4.5, -.65)]); nappe(m, V, 'Lisse', eclaircir(bache, .8 if e else 1), envers=(np.cross(V[1, 4] - V[0, 4], V[0, 5] - V[0, 4])[1] < 0) != bool(e))
    P = V[0]; m.ajouter('Lisse', np.r_[V[1]], [(0, 0, 1)] * 9, [(0, j, j + 1) for j in range(1, 8)], teinte=bache); m.ajouter('Lisse', np.r_[V[0]] + (0, 0, .4), [(0, 0, -1)] * 9, [(0, j, j + 1) for j in range(1, 8)], teinte='5E5038')
    for s in (-1, 1):
        with sur_mur(m, 'z', s * 2.03, s) as f: image(m, 'caisse2', f(-2.55) - 1.6, f(-2.55) + 1.6, 3.0, 4.33, .03)
    m.bloc(-1.8, 1.8, .3, 5.7, -.6, 4.4, 'Metal'); m.bloc(-2.05, 2.05, .3, 5.3, -4.6, -.6, 'Metal')
def tourner_z(m, x, y, z, r):
    with m.repere((x, y, z), rx=90): tourner(m, [(r, -.1), (r + .05, .1), (r - .06, .26)], 'Metal', ACIER, 14)
def prisme_garde(m, teinte):
    q = np.linspace(-.35, pi * .75, 8); V = np.array([[(x, .95 + 1.22 * sin(a), 3.4 + 1.22 * cos(a)) for a in q] for x in (-.5, .5)]); [nappe(m, V, 'Metal', eclaircir(teinte, .92 if not e else .6), envers=(np.cross(V[1, 3] - V[0, 3], V[0, 4] - V[0, 3])[1] < 0) != e) for e in (False, True)]


def elevateur(m, teinte='F2B632'):
    """Chariot élévateur, fourches vers z+."""
    for x in (-1, 1): rond_x(m, x * 1.15, .85, 1.5, .85, .6 * x, '3A3B45', 'Lisse'); rond_x(m, x * 1.05, .7, -2.0, .7, .5 * x, '3A3B45', 'Lisse')
    with m.repere(ry=-90): prisme(m, [(-3.0, .7), (2.0, .7), (2.0, 1.9), (.9, 1.9), (.5, 1.5), (-.6, 1.5), (-.8, 3.0), (-2.7, 2.9), (-3.1, 2.2)], 0, 1.35, 'Metal', teinte, .12); prisme(m, [(-3.0, .7), (2.0, .7), (2.0, 1.9), (.9, 1.9), (.5, 1.5), (-.6, 1.5), (-.8, 3.0), (-2.7, 2.9), (-3.1, 2.2)], 0, -1.35, 'Metal', teinte, .12)
    boite(m, -.8, .8, 1.5, 1.95, -.7, .6, 'Lisse', FER, .12); boite(m, -.8, .8, 1.9, 3.6, -1.0, -.65, 'Lisse', FER, .12); tuyau(m, [(0, 1.8, 1.5), (0, 3.1, 1.0)], .09, 'Metal', FER, 6); a = np.linspace(0, 2 * pi, 13)[:-1]
    with m.repere((0, 3.15, .98), rx=68): tuyau(m, [(.5 * cos(q), .5 * sin(q), 0) for q in a], .08, 'Lisse', FER, 5, boucle=True)
    for x in (-1.2, 1.2): tuyau(m, [(x, 2.8, -2.5), (x, 6.2, -1.9), (x, 6.2, 1.1), (x, 1.8, 1.7)], .13, 'Metal', FER, 6)
    [tuyau(m, [(-1.2, 6.2, z), (1.2, 6.2, z)], .1, 'Metal', FER, 5) for z in (-1.9, -1.1, -.3, .5, 1.1)]
    for x in (-.75, .75): boite(m, x - .16, x + .16, .3, 7.4, 2.1, 2.45, 'Metal', FER2, .05); boite(m, x - .22, x + .22, .25, .45, 2.45, 5.6, 'Metal', ACIER, .06); boite(m, x - .2, x + .2, .3, 1.9, 2.45, 2.7, 'Metal', ACIER, .05)
    [boite(m, -1.1, 1.1, y, y + .3, 2.3, 2.6, 'Metal', FER2, .05) for y in (1.6, 3.6, 7.2)]; m.bloc(-1.4, 1.4, .2, 3.0, -3.1, 2.5, 'Metal'); m.bloc(-1.3, 1.3, 3, 6.3, -2.5, 1.6, 'Metal')


def etabli(m):
    boite(m, -3.6, 3.6, 2.9, 3.3, -1.3, 1.3, 'Bois', 'C98B52', .08, fil='x'); [boite(m, x - .25, x + .25, 0, 2.9, z - .25, z + .25, 'Bois', '9C6B45', .05, sans='yY') for x in (-3.2, 3.2) for z in (-1, 1)]; boite(m, -3.2, 3.2, .8, 1.0, -1.1, 1.1, 'Bois', 'B9824F', .05, fil='x'); boite(m, 1.2, 3.0, 1.0, 2.2, -.8, .9, 'Metal', 'D3402F', .08); [boite(m, 1.3, 2.9, y, y + .06, .88, 1.0, 'Metal', ACIER, .02) for y in (1.35, 1.75, 2.1)]
    boite(m, -3.4, 3.4, 3.3, 6.6, -1.35, -1.2, 'Bois', 'E0B27A', .04, fil='x'); [ecrou(m, x, 5.6, -1.05, .42, c, 0, -90) for x, c in ((-2.6, ACIER), (-1.6, 'E2B23A'))]; [poutre(m, (x, 4.0, -1.08), (x + d, 6.0, -1.08), .12, .3, 'Metal', c, .04) for x, d, c in ((-.5, .2, ACIER), (.3, 0, 'D3402F'), (1.1, -.2, FER))]; boite(m, -2.6, -1.5, 3.3, 3.9, .1, 1.0, 'Metal', '2C6E74', .08); tuyau(m, [(-2.05, 3.75, .3), (-2.05, 4.3, .3), (-1.2, 4.6, .3)], .12, 'Metal', ACIER, 6); boite(m, .4, 1.4, 3.3, 3.75, .2, .8, 'Metal', 'F2B632', .06); m.bloc(-3.6, 3.6, 0, 3.3, -1.3, 1.3, 'Wood'); m.bloc(-3.4, 3.4, 3.3, 6.6, -1.4, -1.1, 'Wood')


def etagere(m, l=8.):
    c = '2C6E74'; r = np.random.default_rng(2); [boite(m, x - .14, x + .14, 0, 7.6, z - .14, z + .14, 'Metal', c, .04, sans='y') for x in (-l / 2, 0, l / 2) for z in (-1.1, 1.1)]
    for y in (.4, 2.9, 5.4):
        boite(m, -l / 2, l / 2, y, y + .2, -1.2, 1.2, 'Bois', 'D2A46E', .04, fil='x'); x = -l / 2 + .4
        while x < l / 2 - 1.2:
            w = r.uniform(1.0, 1.9); h = r.uniform(.9, 1.9); k = int(r.integers(4)); c2 = ('D9A868', 'E2503C', '5E8C84', 'E2B23A')[k]; w = min(w, l / 2 - .3 - x)
            if k < 3: boite(m, x, x + w, y + .2, y + .2 + h, -.9, .9, 'Lisse', c2, .07, sans='y')
            else: [tourner(m, [(.42, y + .2), (.42, y + 1.3), (.3, y + 1.4), (0, y + 1.4)], 'Metal', c2, 9, c=(x + .45, z)) for z in (-.5, .45)]
            x += w + .15
    m.bloc(-l / 2, l / 2, 0, 7.6, -1.2, 1.2, 'Wood')


def sous_marin(m):
    """Sous-marin de poche jaune, sur son ber, avant vers z-."""
    j, o, b = 'F6C233', ORANGE, 'FFF3DA'; cy = 5.6; Zs = np.array([-11.6, -11.2, -10, -7.6, -4.5, 0, 4.5, 7.5, 9.8, 11.4]); W = np.array([.05, 1.1, 2.2, 3.05, 3.4, 3.5, 3.35, 2.75, 1.8, .7]); a = np.linspace(0, 2 * pi, 19); V = np.array([[(w * cos(q), cy + w * 1.03 * sin(q), z) for q in a] for z, w in zip(Zs, W)]); C = np.tile(coul(j), (len(Zs) - 1, 18, 1)); C[:, 11:16] = coul(o); C[-2:] = coul(o); nappe(m, V, 'Coque', BLANC, np.stack(np.broadcast_arrays(Zs[:, None] / 16, a[None] * 3.4 / 16), -1), envers=np.cross(V[5, 0] - V[4, 0], V[4, 1] - V[4, 0])[0] < 0, cases=C)
    for z in (-6, 0, 5.8): k = np.interp(z, Zs, W); tuyau(m, [((k + .04) * cos(q), cy + (k + .04) * 1.03 * sin(q), z) for q in a[:-1]], .16, 'Metal', eclaircir(j, .82), 5, boucle=True)
    tourner(m, [(1.75, cy + 2.6), (1.6, cy + 6.0), (1.8, cy + 6.15), (1.8, cy + 6.5), (1.5, cy + 6.6), (0, cy + 6.6)], 'Coque', j, 18, lisse=30); tourner(m, [(1.68, cy + 5.0), (1.72, cy + 5.05), (1.66, cy + 5.5)], 'Lisse', o, 18); tuyau(m, [(.5, cy + 6.5, .4), (.5, cy + 9.2, .4), (.5, cy + 9.6, .1), (.5, cy + 9.6, -.6)], .2, 'Metal', ACIER, 8); [rond(m, 0, cy + 4.3, 0, .5, .1, 'Metal', FER, 8, .02) for _ in ()]
    for s in (-1, 1):
        for z in (-5.2, -2.2, .8, 3.8):
            k = np.interp(z, Zs, W); h = .55
            with m.repere((s * k * cos(.16), cy + k * sin(.16) , z), ry=90 * s, rx=-9): rond(m, 0, 0, -.12, .82, .34, 'Metal', 'C98B2E', 16, .1, axe='z'); rond(m, 0, 0, .16, .58, .1, 'Lisse', '8CC6D8', 14, .04, axe='z')
        prisme_plat(m, [(s * 3.0, 6.0), (s * 6.0, 6.8), (s * 6.0, 8.2), (s * 2.6, 9.0)], cy - .15, .3, o); prisme_plat(m, [(s * 3.2, -7.2), (s * 5.4, -6.6), (s * 5.4, -5.4), (s * 3.3, -5.0)], cy - .4, .3, o)
    with m.repere(ry=-90): prisme(m, [(8.2, cy + 1.6), (10.6, cy + 4.6), (11.8, cy + 4.6), (11.4, cy + .4)], -.18, .18, 'Metal', o, .08, dos=True); prisme(m, [(8.2, cy - 1.8), (10.6, cy - 3.8), (11.6, cy - 3.8), (11.4, cy - .4)], -.18, .18, 'Metal', o, .08, dos=True)
    with m.repere((0, cy, 12.0), ry=90): helice(m, 1.7, 'C98B2E', 4)
    with m.repere((0, cy, -11), ry=180), m.repere(rx=90):  # la bulle du pilote, cerclée de laiton
        tourner(m, [(1.8, -.9), (1.8, .1), (1.62, .3), (1.4, .3)], 'Metal', 'C98B2E', 20, lisse=40); dome = lambda r, bas, haut, k: [(r * cos(t), .25 + (r - .25) * sin(t)) for t in np.radians(np.linspace(bas, haut, k))]
        tourner(m, dome(1.42, 0, 90, 7), 'Lisse', '7CC4DE', 20, lisse=80); [tourner(m, dome(1.44, *q[:2], 4), 'Lisse', 'DDF4FA', 5, *q[2:], lisse=80) for q in ((26, 52, 205, 262), (58, 66, 212, 252))]
    for z in (-6, 0, 5.8):  # ber
        k = np.interp(z, Zs, W); q = np.linspace(radians(205), radians(335), 9); P = [((k + .1) * cos(t), cy + (k + .1) * 1.03 * sin(t)) for t in q]; prisme(m, [(-3.8, .4), (3.8, .4)] + P[::-1], z - .4, z + .4, 'Bois', 'A9764A', .08, dos=True); boite(m, -4.1, 4.1, 0, .6, z - .6, z + .6, 'Bois', '8A5F3E', .1, fil='x')
    [boite(m, x - .4, x + .4, 0, .5, -9, 9, 'Bois', '8A5F3E', .08, fil='z') for x in (-2.6, 2.6)]; m.bloc(-3.4, 3.4, 0, cy + 2.8, -8, 7.6, 'Metal'); m.bloc(-1.9, 1.9, cy - 2, cy + 2, -11.4, 11.8, 'Metal'); m.bloc(-1.7, 1.7, cy + 2.8, cy + 6.6, -1.7, 1.7, 'Metal')
def prisme_plat(m, P, y, ep, teinte):
    with m.repere((0, y, 0), rx=90): prisme(m, [(a, b) for a, b in P], -ep / 2, ep / 2, 'Metal', teinte, .06, dos=True)


# ------------------------------------------------------------------ éléments de jeu
def tremplin(m, teinte='F2B632'):
    """Plateau à ressort : il propulse vers le haut."""
    rond(m, 0, 0, 0, 2.7, .35, 'Metal', FER, 24, .12); a = np.linspace(0, 2 * pi * 2.5, 31); tuyau(m, [(1.5 * cos(q), .35 + .55 * q / a[-1], 1.5 * sin(q)) for q in a], .13, 'Metal', ACIER, 6); tourner(m, [(2.2, .85), (2.4, .95), (2.4, 1.15), (2.25, 1.25), (0, 1.25)], 'Metal', teinte, 24, lisse=30)
    for i in range(3):
        with m.repere((0, 1.27, 0), rx=-90): y = -1.35 + i * .85; prisme(m, [(-1.1, y), (0, y + .75), (1.1, y), (1.1, y + .45), (0, y + 1.2), (-1.1, y + .45)], -.02, .05, 'Lisse', 'FFF6E2', .02)
    m.cylindre(0, 0, 2.5, 0, 1.2, 'Metal')
def socle_bonus(m, teinte):
    tourner(m, [(1.9, 0), (1.9, .18), (1.7, .3), (1.25, .34), (1.2, .28), (0, .28)], 'Metal', FER, 20, lisse=30, teintes=[FER, FER, teinte, FER, 'FFF6E2']);
def trousse(m):
    """Trousse de soin : mallette crème à grand plus vert."""
    boite(m, -1.15, 1.15, 0, 1.7, -.5, .5, 'Lisse', 'FFF6E2', .18); boite(m, -1.2, 1.2, .75, .95, -.54, .54, 'Lisse', 'D9CBB0', .04); tuyau(m, [(-.45, 1.65, 0), (-.4, 2.05, 0), (.4, 2.05, 0), (.45, 1.65, 0)], .11, 'Lisse', '3F9E5A', 6)
    for k in (0, 180):
        with m.repere(ry=k): boite(m, -.17, .17, .32, 1.4, .46, .58, 'Lisse', '3FAE5E', .04, sans='z'); boite(m, -.54, .54, .69, 1.03, .46, .585, 'Lisse', '3FAE5E', .04, sans='z')


# ------------------------------------------------------------------ mannequin
def sur_boule(a, e, r): return r * sin(a) * cos(e), r * sin(e), r * cos(a) * cos(e)   # a : vers la droite, e : vers le haut


def raies(profil, larges, teintes):
    """Découpe un profil lisse en bandes de couleurs : points et teintes pour tourner."""
    P = np.array(profil, float); y, c, k = [P[0, 1]], [], 0
    while y[-1] < P[-1, 1] - .02: y.append(min(P[-1, 1], y[-1] + larges[k % 2])); c.append(teintes[k % 2]); k += 1
    q = np.linspace(0, 1, 60); s = np.linspace(0, 1, len(P)); Y_ = np.interp(q, s, P[:, 1]); R_ = np.interp(q, s, P[:, 0]); R_ = np.convolve(np.pad(R_, 3, 'edge'), np.ones(7) / 7, 'valid'); return [(float(np.interp(v, Y_, R_)), v) for v in y], c


def mannequin(m):
    """Mannequin de paille : un vieux loup de mer en marinière, une cible pendue au cou. Il regarde vers z+."""
    TOILE, BRINS, MARINE, ROUGE_ = 'F0DBA8', 'F0C65E', '33568C', 'D9483B'
    for a in (45, 135):
        with m.repere(ry=a): boite(m, -1.35, 1.35, 0, .3, -.22, .22, 'Bois', 'A9764A', .07, sans='y', fil='x')
    rond(m, 0, .1, 0, .25, 2.1, 'Bois', 'B9824F', 8, .03); fil_debout(m)
    P, c = raies([(.62, 1.8), (.98, 2.0), (1.15, 2.4), (1.2, 2.9), (1.14, 3.4), (1.0, 3.85), (.72, 4.2), (.42, 4.42)], (.27, .15), (TOILE, MARINE)); tourner(m, [(.05, 1.72)] + P, 'Crepi', TOILE, 16, lisse=80, teintes=[TOILE] + c)
    tourner(m, [(1.13, 2.22), (1.24, 2.26), (1.27, 2.52), (1.18, 2.58)], 'Lisse', ROUGE_, 16, lisse=30)                     # la ceinture, bouclée d'un écrou
    with m.repere((0, 1.92, 0), rx=180): touffe(m, 0, 0, 0, .95, BRINS, 12, .55, 3, .16)
    tuyau(m, [(-2.35, 3.72, 0), (2.35, 3.72, 0)], .15, 'Bois', 'B9824F', 7)
    P, c = raies([(.52, .7), (.46, 1.1), (.44, 1.5), (.5, 1.95)], (.21, .13), (TOILE, MARINE))
    for s in (-1, 1):
        with m.repere((0, 3.72, 0), rz=-90 * s, rx=0): tourner(m, P + [(.3, 1.9)], 'Crepi', TOILE, 12, lisse=80, teintes=c + ['B99A5C']); touffe(m, 0, 1.75, 0, .5, BRINS, 9, .8, 5 + s, .2); touffe(m, 0, 1.75, 0, .22, eclaircir(BRINS, 1.08), 5, .95, 8 + s, .3)
    touffe(m, 0, 4.3, 0, 1.05, BRINS, 14, .3, 2, .15); touffe(m, 0, 4.34, 0, .8, eclaircir(BRINS, 1.1), 11, .42, 9, .16)
    # la cible, une planchette ronde pendue à une corde
    with m.repere((0, 3.12, 1.12), rx=-4):
        with m.repere(rx=90): tourner(m, [(.8, -.07), (.88, -.02), (.88, .1), (.82, .15), (0, .15)], 'Bois', 'C98B52', 18, lisse=30)
        disque_image(m, 'cible', 0, 0, .165, .8, 22)
    for s in (-1, 1): tuyau(m, [(s * .42, 3.8, 1.14), (s * .52, 4.12, .86), (s * .5, 4.36, .35), (s * .3, 4.46, -.1)], .055, 'Lisse', CORDE, 5, bouts=False)
    # la tête, un sac cousu, un peu penchée
    with m.repere((0, 5.18, .02), rz=5, rx=2):
        r = .86; boule(m, 0, 0, 0, r, 'Crepi', TOILE, 16, 9, .97)
        for a, e, k, c in ((-.40, .10, .2, '3A3550'), (.38, .13, .165, '8C3F2E')):   # deux boutons dépareillés
            o = sur_boule(a, e, r * .985)
            with m.repere(o, ry=np.degrees(a), rx=-np.degrees(e)):
                with m.repere(rx=90): tourner(m, [(k, -.04), (k, .05), (k * .8, .085), (k * .62, .06), (0, .06)], 'Lisse', c, 12, lisse=40)
                for q in (45, 135):
                    with m.repere((0, 0, .07), rz=q): boite(m, -k * .5, k * .5, -.02, .02, 0, .025, 'Lisse', 'FFF1D0', 0, sans='z')
        for s in (-1, 1): L = [sur_boule(s * u, e, r * k) for u, e, k in ((.03, -.17, 1.05), (.22, -.25, 1.1), (.46, -.25, 1.12), (.68, -.10, 1.12), (.78, .08, 1.12))]; tuyau(m, L, .1, 'Lisse', '8A5230', 7, rayons=[.12, .17, .15, .10, .03])   # moustache
        x, y, z = sur_boule(0, -.03, r); boule(m, x, y, z + .04, .19, 'Lisse', 'DB6A4A', 10, 7)
        L = [sur_boule(u, -.62 + .5 * u * u, r * 1.0) for u in np.linspace(-.42, .42, 9)]; tuyau(m, L, .028, 'Lisse', '5A3D2B', 4, bouts=False)      # la bouche cousue
        for u in (-.32, -.11, .11, .32): p, q = (sur_boule(u, -.62 + .5 * u * u + d, r * 1.012) for d in (-.08, .08)); tuyau(m, [p, q], .024, 'Lisse', '5A3D2B', 4, bouts=False)
        # casquette de capitaine
        with m.repere((0, .1, 0), rx=-6):
            tourner(m, [(.84, .36), (.86, .40), (.86, .66), (.83, .68)], 'Lisse', '2F4A7C', 16, lisse=30); tourner(m, [(.84, .64), (1.0, .76), (1.09, .90), (1.05, 1.03), (.82, 1.14), (.42, 1.2), (0, 1.21)], 'Lisse', 'FFF6E2', 16, lisse=80); tourner(m, [(.87, .60), (.89, .62), (.89, .67), (.87, .69)], 'Metal', 'E2B23A', 16, lisse=30)
            a = np.radians(np.linspace(-62, 62, 9)); k = np.cos(a * 1.35) ** .6; V = np.stack([np.stack([.84 * np.sin(a), np.full(9, .42), .84 * np.cos(a)], 1), np.stack([(.84 + .2 * k) * np.sin(a), np.full(9, .41), (.84 + .24 * k) * np.cos(a)], 1), np.stack([(.84 + .36 * k) * np.sin(a), .41 - .1 * k, (.84 + .5 * k) * np.cos(a)], 1)], 1)
            for d in (0, 1): nappe(m, V - (0, .05 * d, 0), 'Lisse', '2A3044', envers=bool(d) == (np.cross(V[5, 0] - V[4, 0], V[4, 1] - V[4, 0])[1] > 0))
            tuyau(m, V[:, 2] - (0, .025, 0), .035, 'Lisse', '2A3044', 5); ecrou(m, 0, .53, .88, .15, 'F2C23A', 0, -90)
    ecrou(m, 0, 2.4, 1.3, .24, 'E2B23A', 0, -90)


# ------------------------------------------------------------------ alentours
def rocher(m, r=5., graine=0, aplat=.75, teinte='D8C6A6'):
    from mathutils import Vector, noise
    import bmesh
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=3, radius=1); g = np.random.default_rng(graine); o = Vector(g.uniform(-50, 50, 3)); V = []
    for v in b.verts: n = v.co.normalized(); k = 1 + .34 * noise.noise(n * 1.3 + o) + .16 * noise.noise(n * 3.1 + o); q = np.array(n) * k; V.append((q[0] * r, max(-r * .35, q[1] * r * aplat), q[2] * r))
    V = np.array(V); T = np.array([[v.index for v in f.verts] for f in b.faces]); b.free(); P = V[T]; n = unite(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])); n = np.where(((n * P.mean(1)).sum(1) < 0)[:, None], -n, n); vn = np.zeros_like(V); [np.add.at(vn, T[:, i], n) for i in range(3)]; vn = unite(vn); N = unite(np.repeat(n, 3, 0) * .65 + vn[T.ravel()] * .35); C = np.clip(.72 + .32 * (N[:, 1:2] * .5 + .5) , 0, 1.1) * coul(teinte); C = np.where((N[:, 1:2] > .72) & (P.reshape(-1, 3)[:, 1:2] > r * .25), C * .4 + coul('A9BE6A') * .6, C); a = np.abs(n).argmax(1).repeat(3); Q = P.reshape(-1, 3); uv = np.where((a == 0)[:, None], Q[:, [2, 1]], np.where((a == 1)[:, None], Q[:, [0, 2]], Q[:, [0, 1]])) / 14; m.ajouter('Roche', Q, N, np.arange(len(Q)).reshape(-1, 3), teinte=C, uv=uv); m.bloc(-r * .75, r * .75, -r * .3, r * aplat * .7, -r * .75, r * .75, 'Slate')


def nuage(m, graine=0, l=70.):
    """Gros nuage de dessin animé, à ventre plat."""
    g = np.random.default_rng(graine); n = 9
    for i in range(n):
        t = (i + .5) / n * 2 - 1; r = l * (.20 * (1 - abs(t) ** 1.6) + .07) * g.uniform(.85, 1.2); x, y, z = t * l * .46, r * g.uniform(.15, .5), g.uniform(-.10, .10) * l; a = np.radians([-90, -20, 4, 28, 50, 72, 90]); q = np.linspace(0, 2 * pi, 12); V = np.array([[(x + r * cos(u) * cos(v), y + max(-r * .32, r * sin(u) * .92), z + r * .8 * cos(u) * sin(v)) for v in q] for u in a]); h = np.clip((V[..., 1:2] + l * .06) / (l * .32), 0, 1); C = coul('B9CFE6') * (1 - h) + coul('FFFFFF') * h; N = unite(np.stack([np.cos(a)[:, None] * np.cos(q), np.broadcast_to(np.sin(a)[:, None], (7, 12)), np.cos(a)[:, None] * np.sin(q)], -1)); k = np.arange(84).reshape(7, 12); f = np.stack([k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]], -1).reshape(-1, 4); m.ajouter('Nuage', V.reshape(-1, 3), N.reshape(-1, 3), np.r_[f[:, [0, 1, 2]], f[:, [0, 2, 3]]], teinte=C.reshape(-1, 3), uv=np.zeros((84, 2)))


def voilier(m, voile='FFF6E2', coque='C8412F'):
    L, l = 16., 2.6; k = 11; s = np.linspace(-1, 1, k); W = l * (1 - np.clip(s, 0, 1) ** 2.2) ** .8 * np.where(s < 0, 1 - .25 * s ** 2, 1); W[-1] = .03; V = np.array([[(sg * W[i] * (.25 + .75 * q), -1.4 + 3.6 * q + .7 * max(0, s[i]) ** 2 * q, s[i] * L / 2) for sg, q in ((-1, 1), (-1, .45), (-1, 0), (1, 0), (1, .45), (1, 1))] for i in range(k)]); c = np.stack([np.tile(coul(q), (k, 1)) for q in ('FFF6E2', coque, '7E3328', '7E3328', coque, 'FFF6E2')], 1); nappe(m, V, 'Lisse', c, envers=np.cross(V[4, 3] - V[3, 3], V[3, 4] - V[3, 3])[0] < 0); D = np.r_[V[:, 0], V[::-1, 5]]; m.ajouter('Bois', D - (0, .15, 0), [(0, 1, 0)] * (2 * k), trianguler(D[:, [0, 2]]), teinte='D9A870', fil='z'); m.ajouter('Lisse', V[0], [(0, 0, -1)] * 6, [(0, 1, 5), (1, 4, 5), (1, 2, 4), (2, 3, 4)], teinte=coque)
    tuyau(m, [(0, 2, .5), (0, 21, .5)], .2, 'Bois', 'A8683A', 6); poutre(m, (0, 4.2, .3), (0, 4.0, -7.5), .24, .24, 'Bois', 'A8683A', .04); boite(m, -1.2, 1.2, 2, 3.6, -3.2, .0, 'Lisse', 'FFF6E2', .2)
    for P, b in (((((0, 20.5, .2), (0, 4.6, .2)), ((0, 4.4, -7.3), (0, 4.4, -7.3))), 1.1), ((((0, 18.5, .9), (0, 18.5, .9)), ((0, 4.4, 1.2), (0, 3.6, 7.4))), .8)):
        A, B, C_, D_ = (np.array(q, float) for p in P for q in p); t = np.linspace(0, 1, 6); V = np.array([[(A * (1 - u) + B * u) * (1 - v) + (C_ * (1 - u) + D_ * u) * v + X * b * sin(pi * u) * sin(pi * min(1, v * 1.1)) for v in t] for u in t]) if b > 1 else np.array([[(A * (1 - u)) + (C_ * (1 - v) + D_ * v) * u + X * b * sin(pi * u) * sin(pi * v) for v in t] for u in t]); [nappe(m, V, 'Lisse', voile if b > 1 else 'F2B632', envers=e) for e in (False, True)]


def bouee_mer(m, teinte='D3402F'):
    tourner(m, [(0, -1.2), (2.0, -.8), (2.3, .2), (2.2, .9), (1.2, 1.2), (.9, 4.6), (.5, 5.0), (0, 5.0)], 'Metal', teinte, 14, lisse=35, teintes=[teinte, teinte, 'F6EBD2', teinte, teinte, teinte, teinte]); [tuyau(m, [(cos(q) * 1.1, 1.2, sin(q) * 1.1), (cos(q) * .5, 5.4, sin(q) * .5)], .1, 'Metal', FER, 4) for q in (0, 2.1, 4.2)]; tourner(m, [(.4, 5.0), (.4, 5.9), (0, 6.1)], 'Lisse', 'FFF0B8', 8)


def mouette_corps(m):
    t = np.array([-1.0, -.7, -.2, .35, .75, 1.0, 1.25]); w = np.array([.06, .2, .34, .32, .2, .19, .04]); y = np.array([.05, 0, -.03, 0, .1, .15, .13]); q = np.linspace(0, 2 * pi, 9); V = np.array([[(w[i] * cos(a), y[i] + w[i] * .92 * sin(a), t[i]) for a in q] for i in range(7)]); C = np.tile(coul('FFFFFF'), (7, 9, 1)); C[:2, 1:4] = coul('B9C4CC'); C[2:4, 1:4] = coul('C9D2D8'); nappe(m, V, 'Lisse', C, envers=np.cross(V[3, 1] - V[2, 1], V[2, 2] - V[2, 1])[1] < 0); tourner_bec(m); [boule(m, x, .24, 1.02, .05, 'Lisse', '26282F', 6, 4) for x in (-.15, .15)]; [m.ajouter('Lisse', [(-.12, .05, -.95), (.12, .05, -.95), (.28, .06, -1.45), (-.28, .06, -1.45)], [(0, s, 0)] * 4, [(0, 1, 2), (0, 2, 3)], teinte='E8EDF0') for s in (1, -1)]
def tourner_bec(m):
    with m.repere((0, .12, 1.18), rx=90): tourner(m, [(.08, 0), (.06, .2), (0, .36)], 'Lisse', 'F2A32E', 6)
def mouette_aile(m, sg=1):
    P = np.array([[(0, 0, .3), (0, .03, 0), (0, 0, -.32)], [(.9, .06, .42), (.9, .1, .05), (.9, .06, -.36)], [(1.8, .02, .22), (1.8, .05, -.08), (1.8, .02, -.4)], [(2.6, -.05, -.18), (2.6, -.04, -.3), (2.6, -.05, -.46)]]) * (sg, 1, 1); C = np.tile(coul('D3DBE0'), (4, 3, 1)); C[3] = coul('3A3F4C'); C[:, 0] = coul('FFFFFF'); [nappe(m, P, 'Lisse', C * (1 if not e else .95), envers=(np.cross(P[1, 1] - P[0, 1], P[0, 2] - P[0, 1])[1] < 0) != e) for e in (False, True)]


def maison(m, l=12., p=10., h=14., teinte='F6DDA8', volets='2F72B8', etages=2, graine=0, toit='pavillon'):
    """Maison lointaine : volumes simples, fenêtres peintes."""
    m.fin = False; g = np.random.default_rng(graine); mur_ = ('Crepi', teinte)
    for axe, w, s, a, b in (('x', p / 2, 1, -l / 2, l / 2), ('x', -p / 2, -1, -l / 2, l / 2), ('z', l / 2, 1, -p / 2, p / 2), ('z', -l / 2, -1, -p / 2, p / 2)):
        with sur_mur(m, axe, w, s) as f:
            u0, u1 = sorted((f(a), f(b))); m.grille('Crepi', (u0, -6, 0), X * (u1 - u0), Y * (h + 6), 2, 3, Z, teinte=teinte); n = max(1, round((u1 - u0) / 5))
            for e in range(etages):
                for i in range(n):
                    if g.random() < .12: continue
                    u = u0 + (u1 - u0) * (i + .5) / n; y = 2.6 + e * (h - 3) / etages; image(m, ('vitre1', 'vitre2', 'vitre3')[int(g.integers(3))], u - .95, u + .95, y, y + 2.8, .05); [boite(m, *sorted((u + q * 1.0, u + q * 1.9)), y - .05, y + 2.85, 0, .16, 'Lisse', volets, 0, sans='z') for q in (-1, 1)]; boite(m, u - 1.2, u + 1.2, y - .35, y - .05, 0, .3, 'Taille', PIERRE, 0, sans='z')
    boite(m, -l / 2 - .3, l / 2 + .3, h - .5, h, -p / 2 - .3, p / 2 + .3, 'Taille', PIERRE, .1, sans='y')
    if toit == 'pavillon': toit_pavillon(m, -l / 2, l / 2, -p / 2, p / 2, h, min(l, p) * .34, .7, col=None, embouts=False)
    elif toit == '2pans': toit_2pans(m, -l / 2, l / 2, -p / 2, p / 2, h, p * .32, 'x', pignon=mur_)
    else: m.grille('Dalles', (-l / 2, h + .02, -p / 2), X * l, Z * p, 2, 2, Y)
    if toit != 'plat': boite(m, l * .2, l * .2 + 1.3, h, h + min(l, p) * .34 + 1.6, -.6, .7, 'Crepi', teinte, .08, sans='y'); boite(m, l * .2 - .2, l * .2 + 1.5, h + min(l, p) * .34 + 1.5, h + min(l, p) * .34 + 1.9, -.8, .9, 'Taille', PIERRE, .06)


def eglise(m):
    """Petite église au clocher bleu, au loin."""
    maison(m, 12, 20, 12, 'FFF0D2', '7C5A34', 1, 3, '2pans')
    with m.repere((0, 0, 12)): boite(m, -3.4, 3.4, -6, 24, -3.4, 3.4, 'Crepi', 'FFF0D2', .1, sans='y'); boite(m, -3.8, 3.8, 23.6, 24.6, -3.8, 3.8, 'Taille', PIERRE, .12); tourner(m, [(3.3, 24.6), (3.4, 26), (2.9, 28.4), (1.6, 30.4), (.5, 31.4), (.3, 32.6), (0, 32.7)], 'Metal', '3F7FB5', 14, lisse=60); [image_mur(m, k) for k in range(4)]
def image_mur(m, k):
    with m.repere(ry=90 * k):
        with m.repere((0, 0, 3.42)): disque_image(m, 'horloge', 0, 14.5, .05, 2.0, 16); boite(m, -1.1, 1.1, 18, 22.4, 0, .06, 'Lisse', '4A3A32', 0, sans='z')


CATALOGUE = dict(
    Caisse=lambda m: caisse(m, 4., image_='etiq_fragile'), CaisseMoyenne=lambda m: caisse(m, 3., 'D9A868', 'A9764A', 'etiq_boulon'), CaissePoisson=lambda m: caisse(m, 4., 'CFE0DC', '5E8C84', 'etiq_poisson', h=2.4), GrandeCaisse=lambda m: caisse(m, 6., 'D8AA72', 'A8713F', 'etiq_fragile'),
    Tonneau=tonneau, BidonVert=bidon, BidonOrange=lambda m: bidon(m, 'E07A3A'), BidonJaune=lambda m: bidon(m, 'F0B935', '3B4254'),
    ConteneurOrange=lambda m: conteneur(m, 'DB6A3C', 'caisse1'), ConteneurViolet=lambda m: conteneur(m, '3E7F8C', 'caisse2'), ConteneurBleu=lambda m: conteneur(m, '4B78B0', 'caisse3'), ConteneurOuvert=lambda m: conteneur(m, 'E0A93E', None, True),
    Sacs=lambda m: sacs(m, 4, 3), SacsArc=lambda m: sacs(m, 7, 3, 4.6, 165.), Bitte=bitte, Cordage=cordage, Touret=touret, TouretBleu=lambda m: touret(m, '2F78C8', 2.1, 2.6), PaletteSacs=lambda m: palette(m), PaletteCartons=lambda m: palette(m, 'cartons'), Munitions=munitions,
    Lampadaire=lampadaire, Banc=banc, ParasolBleu=lambda m: parasol(m, '2F78C8', 'FFF3DA'), ParasolRouge=lambda m: parasol(m, 'DB4437', 'FFF3DA'), TableCafe=lambda m: parasol(m, 'B5402F', 'FFF3DA', toile=False), PotLaurier=lambda m: pot(m), PotBoule=lambda m: pot(m, 'boule', 1.2, 2.0, 3), PotAgave=lambda m: pot(m, 'agave', 1.2, 1.7, 5), Palmier=lambda m: palmier(m), PalmierHaut=lambda m: palmier(m, 23, 4.0, 3, False), Cypres=cypres, Pin=pin, Buisson=buisson,
    BarqueVerte=barque, BarqueRouge=lambda m: barque(m, 'C8412F'), Casiers=casiers, Canon=canon, EtalPoisson=lambda m: etal(m, '2F78C8', 'FFF3DA'), EtalFruits=lambda m: etal(m, '5E9A4C', 'FFF3DA', 'fruits'), EtalBoulons=lambda m: etal(m, 'DB4437', 'FFF3DA', 'boulons'), Panneau=panneau, Reservoir=reservoir, Tasse=tasse, Triporteur=triporteur, Elevateur=elevateur, Etabli=etabli, Etagere=etagere, SousMarin=sous_marin,
    Tremplin=tremplin, Mannequin=mannequin, Trousse=trousse, SocleBonus=lambda m: socle_bonus(m, '3FAE5E'),
    Rocher1=lambda m: rocher(m, 6, 1), Rocher2=lambda m: rocher(m, 5, 2, .6), Rocher3=lambda m: rocher(m, 8, 3, .9), Nuage1=lambda m: nuage(m, 1), Nuage2=lambda m: nuage(m, 5, 90), Nuage3=lambda m: nuage(m, 9, 55), Voilier=voilier, BoueeMer=bouee_mer, MouetteCorps=mouette_corps, MouetteAileG=lambda m: mouette_aile(m, -1), MouetteAileD=mouette_aile,
    Maison1=lambda m: maison(m, 12, 10, 14, 'F6DDA8', '2F72B8', 2, 1), Maison2=lambda m: maison(m, 10, 11, 19, 'EDBE74', '2C8C8C', 3, 2, '2pans'), Maison3=lambda m: maison(m, 15, 10, 12, 'F3CDA0', 'B8412F', 2, 3), Maison4=lambda m: maison(m, 11, 10, 17, 'BFD9D6', '7C5A34', 3, 4, 'plat'), Eglise=eglise)


def objet(nom): m = Modele(nom); CATALOGUE[nom](m); return m
