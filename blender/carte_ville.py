"""La ville, moitié sud : la halle, le Café Boulon, le hangar, la base et les maisons autour. s : style de l'équipe (BLEUS ou ROUGES).
Chaque fonction bâtit à sa place définitive ; la moitié nord est la même, tournée de 180°."""
from carte_elements import *

HALLE, CAFE, HANGAR, BASE = (-62, -26, 46, 84), (-9, 9, 54, 74), (26, 62, 44, 84), (-44, 44, 97, 118)
MEZZANINE, ESCALIER_CAFE, ESCALIER_HALLE = (27.2, 35, 45.2, 82.8), (9, 13.6, 57, 72), (-60, -55.4, 58.4, 77.6)
GALERIE = (36, 44, 19, 74)          # du fond de la cale au hangar ; l'escalier monte de z 52 à z 74
INTERIEUR = ('Crepi', 'EAD5AB')


def fen(u, y, l=3., h=4.6, s=None, volets=True, **k): k.setdefault('vitre', 'vitre2'); return Trou(u - l / 2, u + l / 2, y, y + h, k.pop('arc', 0.), genre='fenetre', plein=True, volets=(s or BLEUS)['volets'] if volets is True else volets or None, **k)
def passage(u, l=8., h=9.6, **k): return arche(u, l, h, genre='arche', **k)
def fermee(u, l=4., h=7.4, arc=0., **k): return Trou(u - l / 2, u + l / 2, 0, h, arc, genre='porte', plein=True, **k)


def pilier(m, x, z, y1, r=1.15, teinte=PIERRE, y0=0.):
    boite(m, x - r - .3, x + r + .3, y0, y0 + 1.3, z - r - .3, z + r + .3, 'Taille', teinte, .18, sans='y'); n = max(1, round((y1 - y0 - 3) / 1.7)); h = (y1 - y0 - 1.3 - 1.4) / n
    for i in range(n): boite(m, x - r, x + r, y0 + 1.3 + i * h, y0 + 1.3 + (i + 1) * h, z - r, z + r, 'Taille', eclaircir(teinte, .94 + .05 * (i % 2)), .12)
    boite(m, x - r - .2, x + r + .2, y1 - 1.4, y1 - .9, z - r - .2, z + r + .2, 'Taille', teinte, .12); boite(m, x - r - .5, x + r + .5, y1 - .9, y1, z - r - .5, z + r + .5, 'Taille', teinte, .16, sans='Y'); m.bloc(x - r - .1, x + r + .1, y0, y1, z - r - .1, z + r + .1, 'Slate')


def dalle(m, x0, x1, z0, z1, y, ep, dessus, dessous, trous=(), poutres=None, pas=4.6, col='Slate', xs=(), zs=(), bord=0.):
    """Plancher : dessus, plafond, chants des trous et poutres apparentes (le long de 'x' ou 'z') ; bord : de combien le dessus avance sur les murs."""
    sol(m, x0 - bord, x1 + bord, z0 - bord, z1 + bord, y, *dessus, trous=trous, xs=(x0, x1, *xs), zs=(z0, z1, *zs), col=None); sol(m, x0, x1, z0, z1, y - ep, *dessous, trous=trous, dessous=True); blocs_sol(m, x0, x1, z0, z1, y - ep, y, trous, col)
    for a, b, c, d in trous:
        for o, u, n in (((a, y - ep, c), X * (b - a), Z), ((a, y - ep, d), X * (b - a), -Z), ((a, y - ep, c), Z * (d - c), X), ((b, y - ep, c), Z * (d - c), -X)): m.grille('Taille', o, u, Y * ep, 1, 1, n, teinte=PIERRE)
    if poutres:
        a, b, c, d = (x0, x1, z0, z1) if poutres == 'z' else (z0, z1, x0, x1); n = max(1, round((b - a) / pas))
        for i in range(n):
            u = a + (b - a) * (i + .5) / n; L = [(c, d)]
            for t in trous:
                p = t if poutres == 'z' else (*t[2:], *t[:2])
                if p[0] - .5 < u < p[1] + .5: L = [q for e in L for q in ((e[0], min(e[1], p[2])), (max(e[0], p[3]), e[1])) if q[1] - q[0] > .5]
            for e, f in L: q = (u - .45, u + .45, y - ep - .95, y - ep + .05, e, f) if poutres == 'z' else (e, f, y - ep - .95, y - ep + .05, u - .45, u + .45); boite(m, *q, 'Bois', 'B98A5E', .1, sans='Y' + ('zZ' if poutres == 'z' else 'xX'))


def halle(m, s):
    """Halle à arcades ; terrasse à y 13 et petite tour habitée dans l'angle."""
    x0, x1, z0, z1 = HALLE; H = 13; c, c2 = s['murs'][0], s['murs'][1]; ex0, ex1, ez0, ez1 = ESCALIER_HALLE; trou = (ex0, ex1, ez0, ez1 - 6.7); k = dict(interieur=INTERIEUR, style=s)
    facade(m, 'x', z0, -1, 2, x0, x1, 0, H, c, [passage(u) for u in (-54, -44, -34)], eclats=0, graine=1, **k)
    facade(m, 'x', z1, 1, 2, x0, x1, 0, H, c, [passage(-44, 8, 9.6), fen(-54.5, 4.2, s=s, fleurs='E8506A'), fen(-33, 4.2, s=s, fleurs='F2C23A')], eclats=1, graine=2, **k)
    facade(m, 'z', x1, 1, 2, z0, z1, 0, H, c, [passage(54.5), passage(76), Trou(62, 68.4, 2.7, 7.9, genre='fenetre', plein=True, vitre='vitre4', barreaux=(3, 1), larg=.8)], eclats=0, graine=3, **k)
    facade(m, 'z', x0, -1, 2, z0, z1, 0, H, c, [passage(54, 7.4, 9.2), fen(67, 5.4, s=s), fen(77, 5.4, s=s, fleurs='E8506A')], eclats=3, graine=4, **k)
    sol(m, x0 + 2, x1 - 2, z0 + 2, z1 - 2, 0, 'Dalles', 'E6D8C2', xs=(-58, -30), zs=(50, 80), col='Slate'); [m.grille('Dalles', o, d, e, 1, 2, Y, teinte='E6D8C2') for o, d, e in seuils([(-54, 'n'), (-44, 'n'), (-34, 'n')], z0, 2, 8)]; [m.grille('Dalles', o, d, e, 1, 2, Y, teinte='E6D8C2') for o, d, e in ([((-48, 0, z1 - 2), X * 8, Z * 2)] + [((x1 - 2, 0, v - 4), X * 2, Z * 8) for v in (54.5, 76)] + [((x0, 0, 50.3), X * 2, Z * 7.4)])]
    lambris(m, (('x', z0 + 2, 1, x0 + 2, x1 - 2, [passage(u) for u in (-54, -44, -34)]), ('x', z1 - 2, -1, x0 + 2, x1 - 2, [passage(-44, 8, 9.6)]), ('z', x1 - 2, -1, z0 + 2, z1 - 2, [passage(54.5), passage(76)]), ('z', x0 + 2, 1, z0 + 2, ez0 - .1, [passage(54, 7.4, 9.2)]), ('z', x0 + 2, 1, ez1 + .1, z1 - 2, []), ('z', ex1 + .05, 1, ez0, ez1 - 5.9, [])), 3.4, s['lambris'])   # le dernier : le flanc de l'escalier
    with sur_mur(m, 'z', ex1 + .05, 1) as f: affiche(m, 'poisson' if s is BLEUS else 'recrute', f(61.0), 5.0, 2.9, 3, .06); affiche(m, 'mouettes', f(64.9), 4.3, 2.3, -3, .06)
    [m.bloc(*q, -1.5, 0, *r, 'Slate') for q, r in (((x0, x1), (z0, z0 + 2)), ((x0, x1), (z1 - 2, z1)), ((x0, x0 + 2), (z0 + 2, z1 - 2)), ((x1 - 2, x1), (z0 + 2, z1 - 2)))]
    dalle(m, x0 + 1.2, x1 - 1.2, z0 + 1.2, z1 - 1.2, H, 1.6, ('Dalles', 'F1E3C8'), ('Crepi', 'EFE0C4'), [trou], 'z', xs=(-41, -58, -30), zs=(49, 69, 80), bord=1.2); [pilier(m, x, z, 10.4) for x in (-49, -39) for z in (58, 70)]; boite(m, ex0 - .3, ex1 + .7, 10.35, 11.45, trou[3] - .06, trou[3] + .9, 'Bois', 'A9794F', .1, sans='Y', fil='x')   # la poutre qui borde la trémie
    for z in (58, 70): boite(m, -55.2 if z == 70 else x0 + 2, x1 - 2, 9.6, 10.5, z - .7, z + .7, 'Bois', 'A9794F', .12, sans='xX')
    escalier(m, ex0, ex1, ez0, ez1, 0, H, 'z', 'Taille', 'EFDCB4', joues=('Crepi', 'F0DEBC')); rambarde(m, [(ex1 + .15, H, ez0 + .3), (ex1 + .15, H, trou[3] + .2), (ex0, H, trou[3] + .2)], GARDE, s['volets']); rambarde(m, [(ex1 - .2, 0, ez1), (ex1 - .2, H, ez0)], GARDE, s['volets'], pas=4)   # palier de 4,4 studs au pied
    # terrasse : corniche, murets, fronton de la halle
    for axe, w, sens, a, b, tr in (('x', z0, -1, x0, x1, ()), ('x', z1, 1, x0, x1, ()), ('z', x1, 1, z0, z1, ()), ('z', x0, -1, z0, z1, ())): bande(m, axe, w, sens, a, b, 12.3, 13.1, .55, retour=(.55, .55), pas=5); modillons(m, axe, w, sens, a + .6, b - .6, 12.3, .5, .75, .5, 2.6)
    parapet(m, 'x', x0, x1, z0, z0 + 1.2, H, MURET, c, [(-53, -35)]); parapet(m, 'z', z0 + 1.2, z1, x0, x0 + 1.2, H, MURET, c); parapet(m, 'x', x0 + 1.2, -41, z1 - 1.2, z1, H, MURET, c); parapet(m, 'z', z0 + 1.2, 69, x1 - 1.2, x1, H, MURET, c, [(61, 66)])
    q = np.linspace(0, pi, 11); P = [(-53, H), (-35, H), (-35, H + 3.4), (-37, H + 3.4)] + [(-44 + 6.2 * cos(a), H + 3.8 + 2.3 * sin(a)) for a in q] + [(-51, H + 3.4), (-53, H + 3.4)]
    with m.repere((0, 0, z0 + 1.2), ry=180): prisme(m, [(-x, y) for x, y in P], 0, 1.2, 'Crepi', c, .1, dos=True)
    m.bloc(-53, -35, H, H + 3.4, z0, z0 + 1.2, 'Slate'); m.bloc(-49.4, -38.6, H + 3.4, H + 5.6, z0, z0 + 1.2, 'Slate'); boite(m, -53.3, -49.9, H + 3.3, H + 3.8, z0 - .3, z0 + 1.5, 'Taille', PIERRE, .12); boite(m, -38.1, -34.7, H + 3.3, H + 3.8, z0 - .3, z0 + 1.5, 'Taille', PIERRE, .12)
    tuyau(m, [(-44 + 6.35 * cos(a), H + 3.75 + 2.45 * sin(a), z0 + .6) for a in q], .5, 'Taille', PIERRE, 8)
    with sur_mur(m, 'x', z0, -1) as f: enseigne(m, s['halle'], f(-44), 14.0, 15.2, .1, lampes=3); [lanterne(m, f(u), 9.6, 0, 1.6) for u in (-59.6, -28.4)]
    # tour d'angle
    a, b, d, e, T = -41, x1, 69, z1, 25; k = dict(interieur=None, style=s, socle=0, haut=None)
    facade(m, 'x', e, 1, 1.4, a, b, 13.1, T, c2, [fen(-37.4, 16.6, s=s, arc=.0, fleurs='E8506A'), fen(-29.8, 16.6, s=s)], eclats=1, graine=8, **k); facade(m, 'z', b, 1, 1.4, d, e, 13.1, T, c2, [], eclats=0, graine=9, **k); facade(m, 'x', d, -1, 1.4, a, b, H, T, c2, [fermee_haut(-37.6, H), fen(-30.4, 15.6, s=s, fleurs='F2C23A')], eclats=1, graine=10, **k); facade(m, 'z', a, -1, 1.4, d, e, H, T, c2, [fen(76.5, 15.8, s=s)], eclats=1, graine=11, **k)
    for x, z, sx, sz in ((a, d, -1, -1), (b, d, 1, -1), (b, e, 1, 1), (a, e, -1, 1)): chaine(m, x, z, sx, sz, 13.1, T - .6)
    for axe, w, sens, p, r in (('x', d, -1, a, b), ('x', e, 1, a, b), ('z', a, -1, d, e), ('z', b, 1, d, e)): bande(m, axe, w, sens, p, r, T - .7, T, .5, retour=(.5, .5))
    toit_pavillon(m, a, b, d, e, T, 5.4, 1.1); [m.bloc(a, b, T - .1, T + 5, d, e, 'Slate')]
    with sur_mur(m, 'z', b, 1) as f: loggia(m, f(76.5), 14.4, 8.4, 7.6, 3.0, s['volets2']); store(m, f(65.2), 9.6, 8.6, 4.2, *s['store'])
    for x, z, sx, sz in ((x0, z0, -1, -1), (x1, z0, 1, -1), (x1, z1, 1, 1), (x0, z1, -1, 1)): chaine(m, x, z, sx, sz, 2.3, 12.3)
    with sur_mur(m, 'x', z1, 1) as f: lanterne(m, f(-50.2), 9.4); lanterne(m, f(-37.8), 9.4); affiche(m, 'perdu', f(-38.6), 3.6, 2.2, -4, .32)
    [lustre(m, x, 11.4, z, 1.8, 'B5623C' if i % 2 else '2C6E74') for i, (x, z) in enumerate(((-44, 52), (-33.4, 64), (-53, 64), (-44, 77)))]


def seuils(L, w, ep, l): return [((u - l / 2, 0, w), X * l, Z * ep) for u, _ in L]
def fermee_haut(u, y, l=3.6, h=7.): return Trou(u - l / 2, u + l / 2, y, y + h, 1.4, genre='porte', plein=True)


def cafe(m, s):
    """Café Boulon : traversant en chicane, comptoir au milieu, toit-terrasse à y 11."""
    x0, x1, z0, z1 = CAFE; H = 11; c = s['murs'][3]; k = dict(interieur=('Crepi', 'EBD3A4'), style=s, mat_socle='Pierre'); vit = lambda u: Trou(u - 3.3, u + 3.3, 2.6, 7.6, genre='fenetre', plein=True, vitre='vitre4', barreaux=(2, 1), larg=.8, bois='7A3B2A')
    facade(m, 'x', z0, -1, 1.5, x0, x1, 0, H, c, [passage(-4.6, 6, 8.6), vit(3.6)], eclats=0, graine=20, **k); facade(m, 'x', z1, 1, 1.5, x0, x1, 0, H, c, [passage(4.6, 6, 8.6), vit(-3.6)], eclats=0, graine=21, **k)
    facade(m, 'z', x0, -1, 1.5, z0, z1, 0, H, c, [fen(58.6, 3.4, s=s, vitre='vitre4', fleurs='E8506A'), fen(69.4, 3.4, s=s, vitre='vitre4', fleurs='F2C23A')], eclats=1, graine=22, **k); facade(m, 'z', x1, 1, 1.5, z0, z1, 0, H, c, [], eclats=0, graine=23, **k)
    a, b, d, e = x0 + 1.5, x1 - 1.5, z0 + 1.5, z1 - 1.5; nx, nz = 8, 9  # carrelage en damier
    for i in range(nx):
        for j in range(nz): m.grille('Lisse', (a + (b - a) * i / nx, 0, d + (e - d) * j / nz), X * (b - a) / nx, Z * (e - d) / nz, 1, 1, Y, teinte='F4E8CC' if (i + j) % 2 else 'B5543C')
    for u, z in ((-4.6, z0), (4.6, z1 - 1.5)): m.grille('Taille', (u - 3, 0, z), X * 6, Z * 1.5, 1, 1, Y, teinte=PIERRE)
    m.bloc(x0, x1, -1.5, 0, z0, z1, 'Marble'); dalle(m, x0 + .8, x1 - .8, z0 + .8, z1 - .8, H, 1.4, ('Dalles', 'F1E3C8'), ('Crepi', 'F2DDB2'), (), 'x', xs=(-5, 5), zs=(57, 71), bord=.8)
    ex = ESCALIER_CAFE; escalier(m, *ex, 0, H, 'z', 'Taille', 'EFDCB4', joues=('Crepi', eclaircir(c, .97))); boite(m, x1, ex[1], H - 1.4, H, z0, ex[2], 'Taille', PIERRE, .12, sans='x', col='Slate'); [boite(m, ex[1] - 1.2, ex[1], 0, H - 1.4, z, z + 1.2, 'Taille', PIERRE, .12, sans='yY', col='Slate') for z in (z0,)]
    rambarde(m, [(ex[1] - .2, 0, ex[3]), (ex[1] - .2, H, ex[2])], GARDE, s['volets'], pas=3.8); rambarde(m, [(x1, H, z0 + .15), (ex[1] - .15, H, z0 + .15)], GARDE, s['volets'])
    for axe, w, sens, p, q in (('x', z0, -1, x0, x1), ('x', z1, 1, x0, x1), ('z', x0, -1, z0, z1), ('z', x1, 1, 72.2, z1)): bande(m, axe, w, sens, p, q, H - .7, H + .1, .5, retour=(.5, .5) if q - p > 4 else (0, .5)); modillons(m, axe, w, sens, p + .5, q - .5, H - .7, .46, .7, .45, 2.3)
    parapet(m, 'x', x0, x1, z0, z0 + 1.1, H, MURET, c); parapet(m, 'x', x0, x1, z1 - 1.1, z1, H, MURET, c); parapet(m, 'z', z0 + 1.1, z1 - 1.1, x0, x0 + 1.1, H, MURET, c, [(61, 66)]); parapet(m, 'z', 57.4, z1 - 1.1, x1 - 1.1, x1, H, MURET, c)
    for w, sens, u, v in ((z0, -1, -4.6, 3.6), (z1, 1, 4.6, -3.6)):
        with sur_mur(m, 'x', w, sens) as f: enseigne(m, 'cafe', 0, 11.35, 13.4, .32, lampes=3); store(m, f(v), 9.7, 8.2, 3.8, *s['store']); lanterne(m, f(u) + (4.4 if f(u) < 0 else -4.4), 9.0, 0, 1.3); affiche(m, 'ardoise', f(u) + (3.95 if f(u) > 0 else -3.95), 2.6, 1.7, 0, .33)
    for x, z, sx, sz in ((x0, z0, -1, -1), (x0, z1, -1, 1), (x1, z1, 1, 1), (x1, z0, 1, -1)): chaine(m, x, z, sx, sz, 2.3, H - .7, a=1.6, b=1.0)
    lambris(m, (('x', z0 + 1.5, 1, a, b, [passage(-4.6, 6, 8.6)]), ('x', z1 - 1.5, -1, a, b, [passage(4.6, 6, 8.6)]), ('z', a, 1, d, e, ()), ('z', b, -1, d, e, ())), 2.2, s['lambris'])
    # comptoir et étagères
    boite(m, .6, 3.2, 0, 2.5, 59.5, 68.5, 'Bois', 'A5653C', .1, sans='y', fil='z', col='Wood'); boite(m, .2, 3.6, 2.5, 2.9, 59.1, 68.9, 'Bois', '7A4527', .12, fil='z', col='Wood'); [boite(m, .42, .62, .4, 2.2, 59.9 + 2.2 * i, 61.6 + 2.2 * i, 'Bois', 'C07F4E', .06, sans='X', fil='y') for i in range(4)]; g = np.random.default_rng(5)
    for y in (4.2, 6.0, 7.8):
        boite(m, 6.5, 7.5, y - .22, y, 58.5, 69.5, 'Bois', '7A4527', .05, sans='X', fil='z')
        for i in range(13): r = g.uniform(.2, .32); tourner(m, [(r, y), (r, y + .7), (r * .4, y + 1.0), (r * .4, y + 1.3), (0, y + 1.3)], 'Lisse', ('B5402F', '2C8C84', 'E2B23A', 'F4E8CC', '5E8C4A')[int(g.integers(5))], 7, c=(6.95, 59 + i * .8))
    [lustre(m, x, H - 1.4, z) for x, z in ((-3.6, 60), (-3.6, 68), (4.8, 64))]


def lustre(m, x, y, z, long=2.2, teinte='2C6E74'):
    tuyau(m, [(x, y, z), (x, y - long, z)], .06, 'Metal', FER, 4)
    with m.repere((x, y - long - .8, z)): tourner(m, [(1.05, 0), (.95, .22), (.35, .75), (.14, 1.0), (0, 1.0)], 'Metal', teinte, 12); tourner(m, [(.3, .7), (.92, .2), (1.05, 0)], 'Metal', eclaircir(teinte, .7), 12); tourner(m, [(0, .1), (.92, .16)], 'Lisse', 'FFE9A8', 12); boule(m, 0, .1, 0, .3, 'Lisse', 'FFF3C4', 8, 6)


def hangar(m, s):
    """Grand hangar de tôle : cale de construction, mezzanine à l'ouest, sortie de la galerie au milieu."""
    x0, x1, z0, z1 = HANGAR; H, F = 14, 9; ep = 1.2; t, sombre = s['tole'], eclaircir(s['tole'], .72); fer = '4E5F78'; l = (x1 - x0) / 2; R = (l * l + F * F) / (2 * F); cx = (x0 + x1) / 2; arc = lambda x: H + F - R + np.sqrt(R * R - (np.asarray(x, float) - cx) ** 2)
    # pignons : tôle, avec le vide de la porte
    for z, sens, a, b in ((z0, -1, 46.5, 59.5), (z1, 1, 41.5, 54.5)):
        xs = np.linspace(x1, x0, 17); P = [(x0, 3.4), (a, 3.4), (a, 11), (b, 11), (b, 3.4), (x1, 3.4)] + [(x, float(arc(x))) for x in xs]
        with sur_mur(m, 'x', z, sens) as f:
            prisme(m, [(f(x), y) for x, y in P], -.5, 0, 'Tole', t, 0, dos=True); fen_y = 14.6; image_verriere(m, f(cx), fen_y, 15, 4.2, fer); enseigne(m, 'chantier', f((a + b) / 2), 11.75, 12.6, .15, lampes=3); image(m, s['no'], f(cx) - 1.3, f(cx) + 1.3, 19.1, 22.4, .06)
            for q in (a, b): boite(m, *sorted((f(q) - .45, f(q) + .45)), 0, 11.2, -.75, .35, 'Metal', fer, .08, sans='y')
            boite(m, *sorted((f(a) - .4, f(b) + .4)), 10.9, 11.6, -.75, .4, 'Metal', fer, .08); boite(m, *sorted((f(a - 7.4), f(b + (2.4 if z == z0 else 3.6)))), 11.1, 11.45, .35, .75, 'Metal', FER, .05); image(m, 'rayures', *sorted((f(a) - .42, f(a) + .42)), 0, 6, .37); image(m, 'rayures', *sorted((f(b) - .42, f(b) + .42)), 0, 6, .37)
            for p, q in ((a - 6.7, a - .2), (b - 4.0, b + 2.4)): porte_coulissante(m, *sorted((f(p), f(q))), 10.9, .5, s)
        for p, q in ((x0, a), (b, x1)): mur(m, 'x', p, q, *sorted((z, z - sens * ep)), 0, 3.4, ('Pierre', BLANC), ('Pierre', 'D8CCB8'), dessus=('Taille', PIERRE), col=None); m.bloc(p, q, 0, 14.2, *sorted((z, z - sens * ep)), 'Metal')
        m.bloc(a, b, 11, 14.2, *sorted((z, z - sens * ep)), 'Metal'); m.bloc(x0 + 6, x1 - 6, 14.2, 20, *sorted((z, z - sens * ep)), 'Metal')
        for p, q in ((a - 6.7, a - .2), (b - 4.0, b + 2.4)): m.bloc(p, q, 0, 10.9, *sorted((z + sens * .3, z + sens * .8)), 'Metal')
    # longs pans : pierre en bas, tôle et bandes vitrées au-dessus
    pans = (x0, -1, [Trou(72.5, 79.5, 0, 9), Trou(54, 58, 9.5, 14)]), (x1, 1, [Trou(66, 73, 0, 9)])
    for x, sens, portes in pans:
        w = sorted((x, x - sens * ep)); [mur(m, 'z', a, b, *w, 0, 3.4, ('Pierre', BLANC), ('Pierre', 'D8CCB8'), bouts='ab', dessus=('Taille', PIERRE), col=None) for a, b in intervalles(z0, z1, portes, 0, 3.4)]; w2 = sorted((x, x - sens * .5)); ext, inte = ('Tole', t), ('Tole', sombre)
        mur(m, 'z', z0, z1, *w2, 3.4, H, *((ext, inte) if sens < 0 else (inte, ext)), [Trou(q.u0, q.u1, max(q.y0, 3.4), q.y1) for q in portes], col=None); blocs_mur(m, 'z', z0, z1, *w, 0, H, portes, 'Metal')
        with sur_mur(m, 'z', x, sens) as f:
            for q in portes:
                u = f(q.u); d = q.l / 2; [boite(m, u + k * d - .35, u + k * d + .35, q.y0, q.y1 + .3, -ep, .25, 'Metal', fer, .07) for k in (-1, 1)]; boite(m, u - d - .35, u + d + .35, q.y1, q.y1 + .6, -ep, .3, 'Metal', fer, .07)
            for z in ((49, 63, 68.5) if x == x0 else (50, 58, 79)): bande_vitree(m, f(z), 9.4 if x == x1 else 10.2, 6, 3.2, fer)
    toit_voute(m, x0, x1, z0, z1, H, F, 'Tole', t, dessous=sombre); n = 12; xs = np.linspace(x0, x1, n + 1)
    for a, b in zip(xs, xs[1:]): ya, yb = float(arc(a)), float(arc(b)); L = hypot(b - a, yb - ya); m.bloc_libre(((a + b) / 2, (ya + yb) / 2 - .3, (z0 + z1) / 2), (L + .15, .6, z1 - z0 + 1.6), tourne(np.degrees(atan2(yb - ya, b - a)), 'z'), 'Metal')
    q = np.linspace(x0 + 1.2, x1 - 1.2, 15); membrures = [[(x, float(arc(x)) - .85) for x in q], [(x, float(arc(x)) - 2.5 + 1.4 * ((x - cx) / l) ** 4) for x in q]]
    for z in np.linspace(z0 + 4, z1 - 4, 5):  # portiques : deux membrures et des entretoises en zigzag de l'une à l'autre ; un pied s'arrête là où il y a une porte
        for x, sens, portes in pans:
            p = next((t for t in portes if t.u0 < z < t.u1), Trou(z, z, H, H)); [boite(m, x - sens * 1.05 - .4, x - sens * 1.05 + .4, a, b, z - .45, z + .45, 'Metal', fer, .08, sans='y') for a, b in ((0, p.y0), (p.y1, H)) if b - a > .5]
        [tuyau(m, [(*p, z) for p in P], r, 'Metal', fer, n, bouts=False) for P, r, n in zip(membrures, (.34, .18), (6, 5))]
        for i in range(1, 13): tuyau(m, [(*membrures[1 - i % 2][i], z), (*membrures[i % 2][i + 1], z)], .12, 'Metal', fer, 4, bouts=False)
    trou = (GALERIE[0], GALERIE[1], 59.5, GALERIE[3]); sol(m, x0 + ep, x1 - ep, z0 + ep, z1 - ep, 0, 'Granit', 'D9D2C6', [trou], xs=(30, 35, 46, 57), zs=(48, 80), col=None); blocs_sol(m, x0, x1, z0, z1, -1.5, 0, [trou], 'Concrete')
    for p, q in ((46.5, z0), (41.5, z1 - ep)): m.grille('Granit', (p, 0, q), X * 13, Z * ep, 2, 1, Y, teinte='D9D2C6')
    m.grille('Granit', (x0, 0, 72.5), X * ep, Z * 7, 1, 1, Y, teinte='D9D2C6'); m.grille('Granit', (x1 - ep, 0, 66), X * ep, Z * 7, 1, 1, Y, teinte='D9D2C6')
    for a, b, c, d in ((trou[0] - .7, trou[1] + .7, trou[2] - .7, trou[2]), (trou[0] - .7, trou[0], trou[2], trou[3]), (trou[1], trou[1] + .7, trou[2], trou[3])): boite(m, a, b, 0, .35, c, d, 'Metal', 'F2B632', .06, sans='y', col='Metal')
    rambarde(m, [(trou[0] - .35, .3, trou[3]), (trou[0] - .35, .3, trou[2] - .35), (trou[1] + .35, .3, trou[2] - .35), (trou[1] + .35, .3, trou[3])], GARDE)
    # mezzanine
    a, b, c, d = MEZZANINE; Y0 = 9.5; sol(m, a - .8, b, c, d, Y0, 'Bois', 'D9BC94', fil='x', xs=(31,), zs=(50, 78)); sol(m, a - .8, b, c, d, Y0 - .5, 'Bois', '9E774F', dessous=True, fil='x'); m.bloc(a - 1.2, b, Y0 - .5, Y0, c, d, 'WoodPlanks'); boite(m, b - .3, b + .15, Y0 - 1.1, Y0 + .1, c, d, 'Metal', fer, .06)
    for z in (52, 61, 70, 79): boite(m, b - .55, b + .05, 0, Y0 - .9, z - .3, z + .3, 'Metal', fer, .07, sans='yY', col='Metal'); boite(m, a, b, Y0 - 1.3, Y0 - .5, z - .25, z + .25, 'Metal', fer, .05)
    rambarde(m, [(b - .1, Y0, 50.2), (b - .1, Y0, d)], GARDE); escalier(m, b, 46, 45.6, 50, 0, Y0, 'x', 'Metal', 'AEB6BE', plein=False, bi=.05, col='DiamondPlate'); [poutre(m, (46, .1, z), (b, Y0 - .1, z), .25, .9, 'Metal', 'F2B632', .05) for z in (45.6, 50)]; rambarde(m, [(46, 0, 50), (b, Y0, 50)], GARDE)
    [lustre(m, x, 17.5, z, 2.5, 'E2A32E') for x in (40, 52) for z in (52, 64, 76)]


def image_verriere(m, x, y, l, h, fer, nom='vitre1', z=.05):
    """Verrière à montants de fer."""
    n = max(2, round(l / 2.5)); d = l / n; [image(m, nom, x - l / 2 + i * d, x - l / 2 + (i + 1) * d, y, y + h, z) for i in range(n)]
    for i in range(n + 1): u = x - l / 2 + i * d; boite(m, u - .14, u + .14, y - .2, y + h + .2, z - .05, z + .22, 'Metal', fer, 0, sans='z')
    for v in (y - .15, y + h * .5, y + h + .15): boite(m, x - l / 2, x + l / 2, v - .12, v + .12, z - .05, z + .2, 'Metal', fer, 0, sans='z')
bande_vitree = image_verriere


def porte_coulissante(m, a, b, h, z, s):
    boite(m, a, b, .25, h, z - .2, z + .2, 'Metal', s['sombre'], .06); e = .5; c = s['volets']
    for p in ((a, a + e, .25, h), (b - e, b, .25, h), (a, b, .25, .25 + e), (a, b, h - e, h), (a, b, h * .5 - e / 2, h * .5 + e / 2)): boite(m, *p, z + .15, z + .42, 'Metal', c, .05, sans='z')
    for y0, y1 in ((.6, h * .5 - .2), (h * .5 + .2, h - .4)): poutre(m, (a + .4, y0, z + .28), (b - .4, y1, z + .28), .26, .45, 'Metal', c, .04, haut=(0, 0, 1))


def galerie(m, s):
    """Passage voûté, du fond de la cale au hangar, puis son escalier."""
    x0, x1, z0, z1 = GALERIE; B, ze = -14, 52; cx = (x0 + x1) / 2; r = (x1 - x0) / 2; c = 'E3CDA6'; sol(m, x0, x1, z0 - 3, ze, B, 'Granit', 'CFC4B0'); m.bloc(x0, x1, B - 1.5, B, z0 - 3, ze + .5, 'Slate'); q = np.linspace(0, pi, 11); V = np.stack([np.stack([cx + r * np.cos(q), B + 5.4 + 3.8 * np.sin(q), np.full(11, z)], 1) for z in np.linspace(z0, ze + 7.5, 8)]); s_ = np.r_[0, np.cumsum(np.hypot(*np.diff(V[0, :, :2], axis=0).T))]
    nappe(m, V, 'Pierre', c, np.stack(np.broadcast_arrays(np.linspace(z0, ze + 7.5, 8)[:, None] / 16, s_[None] / 16), -1)); [m.grille('Pierre', (x, B, z0), Z * (ze + 7.5 - z0), Y * 5.4, 9, 2, (n, 0, 0), teinte=c) for x, n in ((x0, 1), (x1, -1))]
    for x, a, b, n in ((x0, x0 - 2, x0, 1), (x1, x1, x1 + 2, -1)): m.bloc(a, b, B - .5, -1.5, z0, z1, 'Slate'); m.grille('Pierre', (x, B, ze + 7.5), Z * (z1 - ze - 7.5), Y * 14, 4, 3, (n, 0, 0), teinte=c)
    [boite(m, *sorted((x, x + n * .34)), B + 5.1, B + 5.7, z0, ze + 7.5, 'Taille', PIERRE, .1, sans='zZ') for x, n in ((x0, 1), (x1, -1))]   # cordon : cache la couture entre le mur et la voûte
    m.bloc(x0, x1, B + 9.2, -1.5, z0, ze + 7.5, 'Slate'); m.grille('Pierre', (x0, -4.8, ze + 7.5), X * 8, Y * 4.8, 2, 1, Z, teinte=c); m.grille('Taille', (x0, -1.6, ze + 7.5), X * 8, Y * 1.6, 1, 1, Z, teinte=PIERRE)
    P = [(x1, -14)] + [(cx + r * cos(a), B + 5.4 + 3.8 * sin(a)) for a in q]; V = [(x, y, ze + 7.5) for x, y in P[1:]]; m.ajouter('Pierre', V + [(x1, -4.75, ze + 7.5), (x0, -4.75, ze + 7.5)], [(0, 0, 1)] * 13, [(11, i, i + 1) for i in range(5)] + [(12, i, i + 1) for i in range(5, 10)] + [(11, 5, 12)], teinte=c)
    escalier(m, x0, x1, ze, z1, B, 0, 'Z', 'Taille', 'E2D0AA'); [(lampe_mur(m, x, B + 6.2, z, n)) for z in (26, 42) for x, n in ((x0, 1), (x1, -1))]; tuyau(m, [(x0 + .5, B + 7.6, z0), (x0 + .5, B + 7.6, ze + 7)], .22, 'Metal', 'B5623C', 7, bouts=False); tuyau(m, [(x0 + .9, B + 8.0, z0), (x0 + .9, B + 8.0, ze + 7)], .14, 'Metal', '5E8C84', 6, bouts=False)
    for z in np.arange(22, ze + 6, 8): tuyau(m, [(cx + (r - .12) * cos(a), B + 5.4 + 3.68 * sin(a), z) for a in q], .32, 'Taille', PIERRE, 5, bouts=False); [boite(m, *sorted((x, x + n * .4)), B, B + 5.5, z - .4, z + .4, 'Taille', PIERRE, .08, sans='yY') for x, n in ((x0, 1), (x1, -1))]


def lampe_mur(m, x, y, z, n):
    """Hublot lumineux."""
    with m.repere((x, y, z), ry=90 * n), bien_rond(m, 0, 0): rond(m, 0, 0, 0, .55, .3, 'Metal', FER, 12, .06, axe='z'); boule_plate(m, 0, 0, .28, .42)
def boule_plate(m, x, y, z, r, teinte='FFE9A8'):
    with m.repere((x, y, z), rx=90): boule(m, 0, 0, 0, r, 'Lisse', teinte, 12, 4, .6, 0)


def passerelle(m, a, b, l, s, corde=True):
    """Pont de planches entre deux toits ; a, b : milieux des deux bouts."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.linalg.norm(d); g = unite(d); c = unite(np.cross(g, Y)); n = round(L / 1.15); r = np.random.default_rng(3)
    for i in range(n): p = a + d * (i + .5) / n; j = r.uniform(-.18, .18); poutre(m, p - c * (l / 2 + j) - Y * .14, p + c * (l / 2 - j) - Y * .14, L / n, .26, 'Bois', eclaircir('D2A878', r.uniform(.88, 1.08)), .05)
    for q in (-1, 1): poutre(m, a + c * q * l * .36 - Y * .5, b + c * q * l * .36 - Y * .5, .4, .5, 'Bois', '8A5F3E', .06); rambarde(m, [a + c * q * (l / 2 - .1), b + c * q * (l / 2 - .1)], GARDE, s['volets'], pas=3.4)
    R = np.stack([c, unite(np.cross(g, c)) * (1 if np.cross(g, c)[1] > 0 else -1), g], 1); R = R if np.linalg.det(R) > 0 else np.stack([-c, R[:, 1], g], 1); m.bloc_libre((a + b) / 2 - R[:, 1] * .25, (l, .5, L + .3), R, 'WoodPlanks')


def base(m, s):
    """Cour de départ : mur à trois portes, façade du quartier général au fond."""
    x0, x1, z0, z1 = BASE; H = 13; c, c2 = s['murs'][0], s['murs'][1]; k = dict(style=s); portes = [passage(u, 9, 9.8, larg=1.3) for u in (-30, 0, 30)]
    facade(m, 'x', z0, -1, 2, x0, x1, 0, H, c, portes, interieur=('Crepi', c), eclats=3, graine=30, **k)
    with sur_mur(m, 'x', z0 + 2, 1) as f: [encadrer(m, t, f, 1.1, .35) for t in portes]
    bande(m, 'x', z0, -1, x0, x1, H - .8, H, .5); bande(m, 'x', z0 + 2, 1, x0, x1, H - .8, H, .4); creneaux(m, 'x', x0, -9, z0 + .3, z0 + 1.7, H, 2.2, 3, 2.2, 'Crepi', c); creneaux(m, 'x', 9, x1, z0 + .3, z0 + 1.7, H, 2.2, 3, 2.2, 'Crepi', c); m.grille('Taille', (x0, H, z0), X * (x1 - x0), Z * 2, 14, 1, Y, teinte=PIERRE)
    P = [(-9, H - .1), (9, H - .1), (9, H + 2.6), (6.4, H + 3.4), (4.2, H + 5.6), (0, H + 6.8), (-4.2, H + 5.6), (-6.4, H + 3.4), (-9, H + 2.6)]
    with m.repere((0, 0, z0 + 1.8), ry=180): prisme(m, P, 0, 1.6, 'Crepi', c, .14, dos=True)
    m.bloc(-9, 9, H, H + 3.2, z0 + .2, z0 + 1.8, 'Slate')
    with sur_mur(m, 'x', z0, -1) as f: enseigne(m, s['base'], 0, H + .2, 14.6, .0, lampes=3); medaillon(m, 0, H + 4.5, .0, 1.5, s); [banniere(m, f(u), 12.0, 3.6, s, z=.55) for u in (-37.6, -21, 21, 37.6)]; [lanterne(m, f(u + q * 6.7), 9.4, 0, 1.5) for u in (-30, 0, 30) for q in (-1, 1)]
    [m.grille('Taille', (u - 4.5, 0, z0), X * 9, Z * 2, 2, 1, Y, teinte='E9DDC6') for u in (-30, 0, 30)]
    bande(m, 'x', z0 + 2, 1, x0 + 1.6, x1 - 1.6, 0, 2.3, .3, 'Pierre', 'EFE2CC', portes, marge=.9, b=.16)
    with sur_mur(m, 'x', z0 + 2, 1) as f:  # côté cour : ce que chaque joueur voit en arrivant
        for q in (-1, 1): banniere(m, q * 15, 11.7, 3.9, s, z=.5); [lanterne(m, q * u, 9.2, 0, 1.4) for u in (7.6, 22.4)]; grimpante(m, q * 39.6, 11.6, 5.2, graine=40 + q)
        affiche(m, 'recrute', -10.6, 4.4, 2.5, 3, .05); affiche(m, 'mouettes', -19.5, 4.2, 2.5, -4, .05); affiche(m, 'serre', 10.7, 4.3, 2.5, -3, .05); affiche(m, 'fete', 19.4, 4.4, 2.5, 4, .05)
    # cour
    sol(m, x0 + 1.6, x1 - 1.6, z0 + 2, z1, 0, 'Dalles', 'EFE2C8', xs=(-38, 38), zs=(102, 114)); m.bloc(x0, x1, -1.5, 0, z0, z1, 'Slate'); image_sol(m, s['rosace'], 0, .025, 107.5, 13)
    for x, sens in ((x0, 1), (x1, -1)):  # murs latéraux
        facade(m, 'z', x + sens * 1.6, sens, 1.6, z0, z1, 0, H, c2, [fermee(107.5, 5, 8.2, 2.5)], eclats=1, graine=33, **k); bande(m, 'z', x + sens * 1.6, sens, z0 + 2, z1, H - .7, H, .45)
        with sur_mur(m, 'z', x + sens * 1.6, sens) as f:
            u = f(107.5); auvent(m, u, 9.4, 13, 3.6, s); medaillon(m, u, 10.9, .0, .85, s)
            if sens > 0:  # par ici, le stand de tir
                enseigne(m, 'stand', u, 6.75, 7.4, 4.0); [boite(m, u + q * 2.6 - .09, u + q * 2.6 + .09, 7.2, 7.5, 3.1, 3.95, 'Metal', FER, .03) for q in (-1, 1)]
                for q in (-1, 1):
                    with bien_rond(m, u + q * 5.2, 7.55): rond(m, 0, 0, 3.75, 1.12, .25, 'Bois', BOIS2, 22, .06, axe='z'); disque_image(m, 'cible', 0, 0, 4.02, 1.0, 22)
        m.grille('Taille', (min(x, x + sens * 1.6), H, z0), X * 1.6, Z * 21, 1, 5, Y, teinte=PIERRE)
    T = 23  # quartier général
    tr = [fermee(0, 7, 9.4, 3.5)] + [fen(u, 3.2, 3.2, 5, s=s, fleurs='E8506A') for u in (-31, -21, 21, 31)] + [fen(u, 14, 3, 5, s=s) for u in (-34, -25.5, -17, 17, 25.5, 34)] + [fen(u, 14, 2.8, 6, s=s, volets=False, arc=1.4) for u in (-4.6, 0, 4.6)]
    facade(m, 'x', z1, -1, 1.4, x0, x1, 0, T, c, tr, eclats=2, graine=35, **k); m.bloc(x0, x1, 0, T + 3, z1, z1 + 2, 'Slate')
    bande(m, 'x', z1, -1, x0, x1, 11.6, 12.5, .5, trous=()); bande(m, 'x', z1, -1, x0, x1, T - .9, T, .8); modillons(m, 'x', z1, -1, x0 + .5, x1 - .5, T - .9, .7, 1., .6, 2.4); balustres(m, 'x', x0, -9, z1 + .5, T, 2.6, col=None); balustres(m, 'x', 9, x1, z1 + .5, T, 2.6, col=None)
    with sur_mur(m, 'x', z1, -1) as f: balcon(m, 0, 12.6, 15, 3.2, s['volets'], col=False); [lanterne(m, q * 5.6, 8.6, 0, 1.6) for q in (-1, 1)]; [banniere(m, q * 11.2, 21.8, 4.6, s, z=.35) for q in (-1, 1)]; [store(m, u, 9.6, 5, 2.6, *s['store']) for u in (-31, -21, 21, 31)]
    q = np.linspace(0, pi, 13); P = [(-9, T), (9, T), (9, T + 3)] + [(7.4 * cos(a), T + 3.4 + 5.4 * sin(a)) for a in q] + [(-9, T + 3)]
    with m.repere((0, 0, z1 + 1.2), ry=180): prisme(m, P, 0, 1.4, 'Crepi', c2, .14, dos=True)
    with sur_mur(m, 'x', z1 - .2, -1) as f: medaillon(m, 0, T + 5.2, .0, 3.0, s)
    tuyau(m, [(7.5 * cos(a), T + 3.4 + 5.5 * sin(a), z1 + .4) for a in q], .5, 'Taille', PIERRE, 8); tuyau(m, [(0, T + 8.8, z1 + .4), (0, T + 17, z1 + .4)], .16, 'Metal', 'F6EBD2', 6); drapeau(m, 0, T + 16.8, z1 + .4, s)


def disque_image(m, nom, x, y, z, r, n=28):
    """Image ronde, découpée dans sa planche."""
    f, a, b, c, d, *_ = PLAN[nom]; q = np.linspace(0, 2 * pi, n + 1)[:-1]; V = np.r_[[(x, y, z)], np.stack([x + r * np.cos(q), y + r * np.sin(q), np.full(n, z)], 1)]; uv = np.r_[[((a + c) / 2, (b + d) / 2)], np.stack([(a + c) / 2 + np.cos(q) * (c - a) * .49, (b + d) / 2 - np.sin(q) * (d - b) * .49], 1)]; m.ajouter(f, V, np.tile(Z, (n + 1, 1)), [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], uv=uv)


def image_sol(m, nom, x, y, z, l, angle=0):
    with m.repere((x, y, z), ry=angle, rx=-90): disque_image(m, nom, 0, 0, 0, l / 2, 40)


def medaillon(m, x, y, z, r, s):
    """Blason rond : l'emblème de l'équipe dans un cadre de pierre."""
    with bien_rond(m, x, y, z): rond(m, 0, 0, 0, r + .45, .4, 'Taille', PIERRE, 24, .12, axe='z'); disque_image(m, s['rosace'], 0, 0, .42, r, 24)


def banniere(m, x, y, l, s, z=.3, h=None, dos=False):
    """Bannière d'équipe pendue à une barre, légèrement ondulée ; y : le haut ; dos : visible aussi de derrière."""
    f, a, b, c, d, L, H = PLAN[s['fanion']]; h = h or l * H / L; n = 7; t = np.linspace(0, 1, n); u = np.linspace(0, 1, 5); V = np.stack([np.stack([x - l / 2 + l * u, np.full(5, y - h * k), z + .16 * np.sin(k * 5 + u * 3) * k + .05], 1) for k in t]); uv = np.stack(np.broadcast_arrays(a + (c - a) * u[None], b + (d - b) * t[:, None]), -1); e = np.cross(V[1, 0] - V[0, 0], V[0, 1] - V[0, 0])[2] < 0; [nappe(m, V, f, BLANC, uv, envers=q) for q in ((e, not e) if dos else (e,))]
    tuyau(m, [(x - l / 2 - .3, y + .05, z), (x + l / 2 + .3, y + .05, z)], .12, 'Metal', 'E2B23A', 6); [boule(m, x + q * (l / 2 + .35), y + .05, z, .22, 'Metal', 'E2B23A', 8, 6) for q in (-1, 1)]; [tuyau(m, [(x + q * l * .4, y + .05, z), (x + q * l * .4, y + .2, z - .6)], .07, 'Metal', FER, 4) for q in (-1, 1)]


def drapeau(m, x, y, z, s, l=6.5, h=4.2):
    """Drapeau qui flotte, visible des deux côtés."""
    f, a, b, c, d, *_ = PLAN[s['fanion']]; t = np.linspace(0, 1, 11); u = np.linspace(0, 1, 5); V = np.stack([np.stack([np.full(5, x + .15 + l * k), y - h * u + .28 * np.sin(k * 7) * k, z + .55 * np.sin(k * 8 + u * .8) * k ** .7], 1) for k in t]); uv = np.stack(np.broadcast_arrays(a + (c - a) * u[None], b + (d - b) * (.18 + .62 * t[:, None])), -1)
    for e in (False, True): nappe(m, V, f, BLANC, uv, envers=e)


def auvent(m, x, y, l, prof, s):
    """Petit toit de tuiles sur poteaux, contre un mur."""
    P = np.array([(x + l / 2, y - 1.7, prof), (x - l / 2, y - 1.7, prof), (x - l / 2, y, 0), (x + l / 2, y, 0)]); pan(m, P); pan(m, P - (0, .3, 0), 'Bois', BOIS2, dessous=True); bord_tuiles(m, P[0], P[1], (x, y, 0))
    for q in (-1, 1): boite(m, x + q * (l / 2 - .5) - .28, x + q * (l / 2 - .5) + .28, 0, y - 2, prof - .9, prof - .34, 'Bois', BOIS2, .07, sans='yY', fil='y', col='Wood'); poutre(m, (x + q * (l / 2 - .5), y - 2.1, prof - .6), (x + q * (l / 2 - .5), y - .4, .1), .35, .45, 'Bois', BOIS2, .05)
    boite(m, x - l / 2 + .1, x + l / 2 - .1, y - 2.3, y - 1.8, prof - .85, prof - .4, 'Bois', BOIS2, .06)


def rangee(m, s, maisons, z, sens, y0=0.):
    """Maisons mitoyennes en façade : [(x0, x1, hauteur, teinte, enseigne, toit)]."""
    for i, (a, b, h, c, nom, toit) in enumerate(maisons):
        l = b - a; u = (a + b) / 2; n = max(1, round(l / 6)); xs = [a + l * (j + .5) / n for j in range(n)]; tr = []
        if nom: tr += [Trou(u - l * .30, u + l * .12, 2.4, 7.2, genre='fenetre', plein=True, vitre='vitre4', barreaux=(2, 1), larg=.7), fermee(u + l * .32, 3.4, 7.2, teinte=s['volets2'])]
        else: tr += [fermee(xs[0], 4, 7.8, 2.0, teinte=s['porte'])] + [fen(x, 3.2, 2.8, 4.4, s=s, fleurs='E8506A' if (i + j) % 2 else None) for j, x in enumerate(xs[1:])]
        for e in range(1, int((h - 4) // 7)): tr += [fen(x, 3.4 + 7.2 * e, 2.8, 4.6, s=s, vitre=('vitre2', 'vitre3', 'vitre1')[(i + j + e) % 3], fleurs=('F2C23A', None, 'E8506A')[(i + 2 * j + e) % 3], volets=(s['volets'], s['volets2'])[i % 2]) for j, x in enumerate(xs)]
        facade(m, 'x', z, sens, 1.4, a, b, y0, h, c, tr, style=s, eclats=1 + i % 2, graine=50 + i, bouts='ab'); bande(m, 'x', z, sens, a, b, h - .7, h + .1, .6); modillons(m, 'x', z, sens, a + .4, b - .4, h - .7, .55, .8, .5, 2.4)
        for x, q in ((a, -1), (b, 1)): chaine(m, x, z, q, sens, 2.3, h - .8, a=1.5, b=1.5, ep=.18)
        p, r = sorted((z, z - sens * 14))
        if toit: toit_2pans(m, a, b, p, r, h, 5, 'x', pignon=('Crepi', c)); [m.grille('Crepi', (x, y0 + 6, p), Z * (r - p), Y * (h - y0 - 6), 2, 2, (q, 0, 0), teinte=c) for x, q in ((a, -1), (b, 1))]
        else: parapet(m, 'x', a, b, *sorted((z, z - sens * 1.1)), h, 2.4, c, col=None); m.grille('Dalles', (a, h, p), X * l, Z * (r - p), 3, 3, Y); [m.grille('Crepi', (x, y0 + 6, p), Z * (r - p), Y * (h + 2.4 - y0 - 6), 2, 2, (q, 0, 0), teinte=c) for x, q in ((a, -1), (b, 1))]
        with sur_mur(m, 'x', z, sens) as f:
            if nom: enseigne(m, nom, f(u - l * .09), 8.3, min(l * .62, 9.5), .12, lampes=2); store(m, f(u - l * .09), 8.1, l * .5, 3., *((s['store']) if i % 2 else (s['volets2'], 'FFF3DA')), chute=1.2)
            if not nom and l > 8: balcon(m, f(xs[-1]), 10.2, 5.4, 2.6, s['volets2'], 'E8506A', col=False)
            lanterne(m, f(a + .9), 9.2, 0, 1.4)


def maisons_base(m, s):
    """Les deux pâtés de maisons de part et d'autre de la base ; on n'y entre pas."""
    c = s['murs']; rangee(m, s, [(-80, -68, 21, c[2], None, True), (-68, -56, 25, c[1], 'hotel', False), (-56, -44, 19, c[3], None, True)], 97, -1); rangee(m, s, [(44, 57, 19.5, c[1], 'boulangerie', True), (57, 68, 24, c[3], None, False), (68, 80, 21, c[2], 'coiffeur', True)], 97, -1)
    for a, b in ((-80, -44), (44, 80)): m.bloc(a, b, 0, 27, 97, 99, 'Slate')


def ville(s):
    """Un modèle par bâtiment : le jeu n'affiche que ceux qu'on voit."""
    r = {}
    def fait(nom, *f):
        m = r[nom] = Modele(nom + s['nom'])
        for g in f: g(m)
    fait('Halle', lambda m: halle(m, s)); fait('Cafe', lambda m: cafe(m, s)); fait('Hangar', lambda m: hangar(m, s)); fait('Galerie', lambda m: galerie(m, s)); fait('Base', lambda m: base(m, s)); fait('Maisons', lambda m: maisons_base(m, s))
    fait('Passerelles', lambda m: passerelle(m, (-26.3, 13, 63.5), (-8.7, 11, 63.5), 4.6, s), lambda m: passerelle(m, (13.4, 11, 55.9), (26.6, 9.5, 55.9), 3.4, s)); return list(r.values())
