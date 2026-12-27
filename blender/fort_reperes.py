"""Les repères de l'île : le phare et le moulin (même tour, mêmes escaliers : aucun camp n'est avantagé), le bunker, le petit fort,
la chapelle Sainte-Barbe, et la mitrailleuse des postes de tir."""
from fort_village import *

SOL_T, GAL, HAUT_T = 5.6, 25., 33.6          # tour du phare et du moulin : sol, galerie, haut de la chambre
RT, RI, RG = 8., 5.2, 10.2                   # rayons : dehors au pied, dedans, bord de la galerie
BETON, BETON2 = 'D8CFBA', 'C2B79E'


# ------------------------------------------------------------------ la tour commune
def fuseler(m, t, r0, f):
    """Verse la tour t (autour de l'origine) dans m en l'amincissant vers le haut : au-delà du rayon r0, l'épaisseur est multipliée par f(y)."""
    for mat, L in t.mat.items():
        for P, N, U, C, T in L: r = np.hypot(P[:, 0], P[:, 2]); k = np.where(r > r0, (r0 + (r - r0) * f(P[:, 1])) / np.maximum(r, 1e-6), 1.); m.ajouter(mat, P * np.stack([k, np.ones_like(k), k], 1), N, T, teinte=C, uv=U)
    for q in t.col:
        c, (l, h, e), R = np.asarray(q['c'], float), q['t'], np.asarray(q['R']); rc = hypot(c[0], c[2]); d = c * (1, 0, 1) / rc; n = max(1, ceil(h / 5)); a, b = rc - e / 2, rc + e / 2
        for i in range(n): y = c[1] - h / 2 + h * (i + .5) / n; b2 = r0 + (b - r0) * f(y); m.bloc_libre(d * (a + b2) / 2 + Y * y, (l * b2 / b + .06, h / n, b2 - a), R, q['mat'])


def tour_ronde(m, etages, porte_):
    """Tour à escalier tournant, chambre haute et galerie. etages : (y0, y1, matière, teinte). La porte regarde l'ouest, la galerie s'ouvre à l'est."""
    pl = Modele('plat'); u = lambda a: radians(90 - a) * RT; demi = pi * RT; bas = SOL_T - 1.4
    portes = [Trou(u(180) - 3.3, u(180) + 3.3, bas, SOL_T + 8.2, 2.8), Trou(u(0) - 3.1, u(0) + 3.1, GAL, GAL + 7.2, 2.4)]; vues = [Trou(t.u0, t.u1, max(t.y0, SOL_T), t.y1, t.arc) for t in portes]
    fentes = [Trou(u(a) - 1., u(a) + 1., y, y + 3., .95) for a, y in ((90, 9.6), (20, 10.6), (150, 15.4), (30, 15.8), (100, 20.6), (225, 20.4), (-40, 20.8))]; baies = [Trou(u(a) - 2.1, u(a) + 2.1, GAL + 2.8, GAL + 6.6, 1.6) for a in (64, 118, 180, 235, -58)]
    for a, b, mat, te in etages: mur(pl, 'x', -demi, demi, RI - RT, 0, a, b, ('Crepi', DEDANS), (mat, te), [t for t in portes + fentes + baies if t.y0 < b and t.y1 > a], tableau=('Taille', 'E9D6AE'), pas=3.6)
    [encadrer(pl, t, lambda v: v, 1.15, .5, haut_bloc=1.7, teinte='F3E0B4', graine=7) for t in vues]; [encadrer(pl, t, lambda v: v, .6, .3, haut_bloc=1.3, graine=8) for t in fentes]; [encadrer(pl, t, lambda v: v, .75, .4, haut_bloc=1.4, graine=9) for t in baies]
    tour = Modele('tour'); cintrer(tour, pl, 0, 0, RT, 90, col=15.); fuseler(m, tour, RI, lambda y: 1 - .5 * np.clip((y - SOL_T) / (GAL - SOL_T), 0, 1)); mince = lambda y: RI + (RT - RI) * (1 - .5 * min(1, max(0, (y - SOL_T) / (GAL - SOL_T))))
    # socle, pied évasé, cordons
    tourner(m, [(10.95, 3.2), (10.95, 5.3), (10.65, SOL_T), (10.2, SOL_T)], 'Taille', PIERRE, 30); secteur(m, 0, 0, 0, 10.3, 0, 360, SOL_T + .01, 'Dalles', 'EADBB8', k=4); m.cylindre(0, 0, 10.8, 3.2, SOL_T, 'Slate'); a0, a1 = 208, 512; tourner(m, [(RT + 1.3, SOL_T - .3), (RT + .3, SOL_T + 1.8), (mince(SOL_T + 4) - .04, SOL_T + 4)], 'Rempart', OCRE2, 26, a0, a1)
    for a, sg in ((a0, -1), (a1, 1)): c, s = cos(radians(a)), sin(radians(a)); m.ajouter('Rempart', [(c * q, y, s * q) for q, y in ((RT + 1.3, SOL_T - .3), (RT - .4, SOL_T - .3), (RT + .3, SOL_T + 1.8), (mince(SOL_T + 4) - .3, SOL_T + 4))], [(-s * sg, 0, c * sg)] * 4, [(0, 1, 2), (1, 3, 2)], teinte=OCRE2)
    for y in [e[0] for e in etages[1:] if e[0] < GAL - 1]: r = mince(y); tourner(m, [(r - .05, y - .35), (r + .3, y - .25), (r + .3, y + .2), (r - .05, y + .35)], 'Taille', PIERRE, 28)
    # escalier tournant autour de son noyau, chambre
    tourner(m, [(1.35, SOL_T), (1.35, SOL_T + .6), (1.1, SOL_T + .8), (1.1, HAUT_T)], 'Taille', 'EBD7AC', 12); m.cylindre(0, 0, 1.1, SOL_T, HAUT_T, 'Slate'); vis(m, 0, 0, 1., RI - .02, 210, 690, SOL_T, GAL); p, q = 330, 505
    secteur(m, 0, 0, 1., RI + .1, p, q, GAL + .02, 'Bois', 'DDB283', k=2); secteur(m, 0, 0, 1., RI + .1, p, q, GAL - 1., 'Bois', 'C99A66', True, k=2)
    for v, sg in ((p, -1), (q, 1)): t = radians(v); d = np.array([cos(t), 0, sin(t)]); m.grille('Bois', d + Y * (GAL - 1.), d * (RI - 1), Y * 1.02, 2, 1, np.array([-sin(t), 0, cos(t)]) * sg, teinte=BOIS2)
    for v in np.arange(p + 7.5, q, 15):
        with m.repere(ry=-v): m.bloc(.9, RI + .1, GAL - 1., GAL, -.76, .76)
    t = radians(q - 2); rambarde(m, [(k * cos(t), GAL, k * sin(t)) for k in (1.3, RI - .1)], 2.2, FER2, 2.); secteur(m, 0, 0, 0, RI + .1, 0, 360, HAUT_T - .8, 'Bois', 'C99A66', True, k=2); m.cylindre(0, 0, mince(HAUT_T), HAUT_T - .8, HAUT_T, 'Slate')
    # galerie sur consoles
    r = mince(GAL); secteur(m, 0, 0, RI, RG + .1, 0, 360, GAL, 'Dalles', 'EFE0C2', k=2); secteur(m, 0, 0, r - .3, RG + .1, 0, 360, GAL - 1., 'Taille', 'E4D3AE', True, k=2); tourner(m, [(RG, GAL - 1.), (RG + .3, GAL - .85), (RG + .3, GAL - .12), (RG, GAL)], 'Taille', PIERRE, 32)
    for i in range(16):
        with m.repere(ry=22.5 * i + 11):
            with m.repere((0, 0, r - .12)): console(m, 0, GAL - 1., 3.1, 2.8, .85, teinte='EBD7AC')
    for v in np.arange(0, 360, 15):
        with m.repere(ry=v): m.bloc(RI - .1, RG + .1, GAL - 1., GAL, -1.38, 1.38)
    rambarde(m, [((RG - .22) * cos(radians(v)), GAL, (RG - .22) * sin(radians(v))) for v in np.linspace(0, 360, 21)], 2.3, FER2, 3.2, .12, milieu=2)
    for v in (143, 217):
        with m.repere(ry=90 - v):
            with m.repere((0, 0, mince(SOL_T + 6.4) - .1)): lanterne(m, 0, SOL_T + 6.4, 0, 1.4)
    if porte_:
        for sg in (1, -1):   # deux battants rabattus dehors
            with m.repere((-RT + .45, SOL_T + .06, sg * 3.1), ry=-90):
                [boite(m, *((-.18, .18)), 0, 6.6 - i * .55, .35 + i * .72 + .03, .35 + (i + 1) * .72 - .03, 'Bois', eclaircir(porte_, .95 + .05 * (i % 2)), .05, fil='y') for i in (1, 0)]; [boite(m, -.24, .24, y, y + .3, .35, 1.75, 'Metal', FER, .04) for y in (1.2, 4.6)]; m.bloc(-.25, .25, 0, 6.4, .35, 1.8, 'Wood')
    return mince


def phare_du_fort(m):
    """Le phare, à l'est : tour de pierre, bague et lanterne rouge corail."""
    corail = 'D9503C'
    with m.repere((BUTTE, 0, 0)):
        tour_ronde(m, [(SOL_T - 1.4, 14.9, 'Rempart', OCRE), (14.9, 19.7, 'Crepi', 'DF6E55'), (19.7, GAL, 'Rempart', CREME), (GAL, HAUT_T, 'Rempart', CREME)], '8A4A38'); a = np.linspace(0, 2 * pi, 17)[:-1]
        tourner(m, [(6.5, HAUT_T - .7), (7.2, HAUT_T - .1), (7.5, HAUT_T + .1), (7.5, HAUT_T + .7), (3.4, HAUT_T + .9)], 'Taille', PIERRE, 28); m.cylindre(0, 0, 7.4, HAUT_T, HAUT_T + .8, 'Slate'); y = HAUT_T + .8
        for h in (1.1, 2.3): tuyau(m, [(7.1 * cos(q), y + h, 7.1 * sin(q)) for q in np.linspace(0, 2 * pi, 25)[:-1]], .1, 'Metal', FER, 5, boucle=True)
        [tuyau(m, [(7.1 * cos(q), y - .1, 7.1 * sin(q)), (7.1 * cos(q), y + 2.3, 7.1 * sin(q))], .1, 'Metal', FER, 5, bouts=False) for q in a]
        tourner(m, [(3.9, y), (3.9, y + 1.6), (3.6, y + 1.9)], 'Crepi', corail, 20); tourner(m, [(3.45, y + 1.8), (3.45, y + 6.6)], 'Lisse', 'FFF0B0', 20)
        [tuyau(m, [(3.55 * cos(q), y + 1.8, 3.55 * sin(q)), (3.55 * cos(q), y + 6.7, 3.55 * sin(q))], .15, 'Metal', FER, 5, bouts=False) for q in a[::2]]; [tuyau(m, [(3.55 * cos(q), y + h, 3.55 * sin(q)) for q in a], .11, 'Metal', FER, 5, boucle=True) for h in (3.4, 5.0)]
        tourner(m, [(3.4, y + 6.5), (4.7, y + 6.6), (4.6, y + 7.1), (4.0, y + 8.6), (2.6, y + 10.), (1.0, y + 10.7), (.6, y + 11.5), (0, y + 11.6)], 'Metal', corail, 24, lisse=60); boule(m, 0, y + 12.1, 0, .6, 'Metal', 'E2B23A', 10, 7); tuyau(m, [(0, y + 12.4, 0), (0, y + 15.8, 0)], .1, 'Metal', FER, 5); m.cylindre(0, 0, 3.8, y, y + 8.4, 'Slate')
    patine(m, SOL_T, .3, mats=('Rempart',))


def moulin(m):
    """Le moulin, à l'ouest : pierre et chaux, chapeau de bardeaux. Les ailes sont un objet à part, le jeu les fait tourner."""
    with m.repere((-BUTTE, 0, 0), ry=180):
        tour_ronde(m, [(SOL_T - 1.4, 14.9, 'Rempart', 'E9CFA0'), (14.9, 19.7, 'Crepi', 'F6E6C4'), (19.7, GAL, 'Crepi', 'F6E6C4'), (GAL, HAUT_T, 'Crepi', 'F6E6C4')], '8A5F3B'); y = HAUT_T
        tourner(m, [(0, y - .15), (7.9, y - .15)], 'Bois', BOIS2, 24); tourner(m, [(7.9, y - .15), (7.9, y + .3), (6.6, y + 2.2), (4.6, y + 5.9), (2.4, y + 9.2), (.7, y + 11.), (0, y + 11.1)], 'Bois', '8F6A48', 24, lisse=50); tourner(m, [(1.5, y + 10.1), (1.1, y + 11.2), (.35, y + 12.), (0, y + 12.1)], 'Metal', 'C9573A', 12, lisse=60); boule(m, 0, y + 12.4, 0, .42, 'Metal', 'E2B23A', 8, 6)
        for i in range(12): a = 2 * pi * i / 12; tuyau(m, [(q * cos(a), y + h, q * sin(a)) for q, h in ((7.95, .3), (6.65, 2.25), (4.65, 5.95), (2.45, 9.25), (.9, 11.))], .13, 'Bois', '6B4A30', 5)
        m.cylindre(0, 0, 7.4, y, y + 2.2, 'Wood'); m.cylindre(0, 0, 5., y + 2.2, y + 6.4, 'Wood'); h = y + 2.6   # lucarne et arbre des ailes
        boite(m, -8.6, -2., h - 1.7, h + 1.5, -1.8, 1.8, 'Bois', 'A9764A', .14, fil='x'); toit_2pans(m, -8.8, -2., -1.9, 1.9, h + 1.5, 1.7, 'x', .45, .35, mat='Bois', teinte='8F6A48'); tuyau(m, [(-11., h, 0), (-8., h, 0)], .52, 'Bois', '6B4A30', 10); rond(m, -8.75, h, 0, 1.05, .35, 'Metal', FER, 14, .08, axe='x')
        with m.repere((-7.0, 0, 0)):
            with sur_mur(m, 'z', 0, -1): image(m, 'farine', -1.35, 1.35, 15.5, 19.2, .32)
    patine(m, SOL_T, .3, mats=('Rempart',))
MOYEU = grand(-BUTTE + 11.2, 0., HAUT_T + 2.6 + PLACES['Moulin'][1])     # centre des ailes, en studs : x, z, hauteur ; elles regardent le fort


def ailes_moulin(m):
    """Six ailes de treillis autour de z, face vers z+ ; la toile n'en couvre qu'une partie, comme après un coup de vent. Objet à part : déjà à la taille du jeu."""
    n, R = 6, 11.4; g = np.random.default_rng(12); m.e *= KX; rond(m, 0, 0, -.5, .95, 1.1, 'Bois', '6B4A30', 12, .12, axe='z'); boule(m, 0, 0, .75, .5, 'Metal', 'E2B23A', 9, 6)
    for i in range(n):
        with m.repere(rz=360 / n * i):
            with m.repere(rx=13):
                poutre(m, (.5, 0, 0), (R, 0, 0), .34, .40, 'Bois', '7A5236', .06); barre = lambda x0, x1, y0, y1, e=.07, c='A9764A': boite(m, x0, x1, y0, y1, -e, e, 'Bois', c, 0)
                [barre(2.5, R - .15, y - .08, y + .08) for y in (1.25, 2.55)]; [barre(x - .07, x + .07, -.45, 2.7, .09, '94683F') for x in np.linspace(2.6, R - .25, 7)]
                a, b = ((2.7, R - .3), (2.7, R - .3), (6.0, R - .3), (2.7, R - .3), (2.7, 7.2), (2.7, R - .3))[i]; u, v = np.meshgrid(np.linspace(0, 1, 6), np.linspace(0, 1, 4), indexing='ij'); bord = np.where(v == 1, g.uniform(-.25, .1, u.shape), 0); V = np.stack([a + (b - a) * u, .12 + 2.38 * v + bord, .10 + .34 * np.sin(pi * u) * np.sin(pi * v)], -1)
                for e in (False, True): nappe(m, V - (0, 0, .03 * e), 'Lisse', eclaircir('F6E9CC' if i % 3 else 'E9C98F', .84 if e else 1.), envers=e)


# ------------------------------------------------------------------ bunker et petit fort
def bunker(m, s):
    """Bunker à demi enterré dans la dune : fente de tir vers la route, deux portes, toit où l'on monte par la dune. Dedans, une grande salle et sa mitrailleuse."""
    (x, z, a), (bx, bz) = ABRI, DEMI_ABRI; e, yt, yh = 1.7, 7.0, 8.2; de, dd = ('Crepi', BETON), ('Crepi', 'E2DAC6'); bas = -1.5
    with m.repere((x, 0, z), ry=a):
        yp = yt - .04; fente, arriere, cote = Trou(1.5, 7.9, 1.75, 4.7), Trou(2.9, 7.7, bas, yp), Trou(-2.4, 2.4, bas, yp)   # portes jusqu'au plafond : sous un linteau, le calcul de chemin de Roblox renonce
        mur(m, 'x', -bx, bx, -bz, -bz + e, bas, yt, de, dd, [fente], tableau=('Crepi', BETON2)); mur(m, 'x', -bx, bx, bz - e, bz, bas, yt, dd, de, [arriere], tableau=('Crepi', BETON2)); mur(m, 'z', -bz, bz, bx - e, bx, bas, yt, dd, de, [cote], tableau=('Crepi', BETON2)); mur(m, 'z', -bz, bz, -bx, -bx + e, bas, yt, de, dd)
        for axe, w, sens, t in (('x', -bz, -1, fente), ('x', bz, 1, arriere), ('z', bx, 1, cote)):   # ressauts de béton autour des ouvertures
            with sur_mur(m, axe, w, sens) as f:
                p, q = sorted((f(t.u0), f(t.u1))); b0 = max(t.y0, 0)
                for l, d in ((1.35, .45), (.65, .9)):
                    col = 'Concrete' if d > .5 else None; boite(m, p - l, q + l, t.y1, t.y1 + l * .7, -.05, d, 'Crepi', BETON2, .1, sans='z', col=col if t is fente else None); [boite(m, *sorted((k, k + g * l)), b0 - (.3 if t is fente else 0), t.y1, -.05, d, 'Crepi', BETON2, .1, sans='zY', col=col) for k, g in ((p, -1), (q, 1))]
                    if t is fente: boite(m, p - l, q + l, b0 - l * .6, b0, -.05, d, 'Crepi', BETON2, .1, sans='z', col=col)
        boite(m, -bx - .5, bx + .5, yt, yh, -bz - .7, bz + .6, 'Crepi', BETON2, .42, col='Slate', pas=4.); boite(m, -bx + 1.4, bx - 1.4, yh, yh + .35, -bz + 1.2, bz - 1.2, 'Crepi', BETON, .22, sans='y', pas=4.); m.bloc(-bx + 1.4, bx - 1.4, yh, yh + .35, -bz + 1.2, bz - 1.2)
        for y in (1.2, 5.8):   # joints de coffrage
            for axe, w, sens, u, trous in (('x', -bz, -1, bx, [fente]), ('x', bz, 1, bx, [arriere]), ('z', bx, 1, bz, [cote])):
                with sur_mur(m, axe, w, sens) as f:
                    B = [-u, *(v for t in trous if t.y0 < y < t.y1 for v in (t.u0 - 1.35, t.u1 + 1.35)), u]
                    for p, q in zip(B[::2], B[1::2]): p, q = sorted((f(p), f(q))); m.grille('Lisse', (p, y, .012), X * (q - p), Y * .07, max(1, round((q - p) / 4)), 1, Z, teinte='A89E84')
        sol(m, -bx + .4, bx + .3, -bz + .4, bz + .3, .08, 'Dalles', 'CFC4A8', xs=(-bx + e, bx - e), zs=(-bz + e, bz - e)); m.bloc(-bx, bx + .3, bas, .08, -bz, bz + .3); m.grille('Crepi', (-bx + e, yt, -bz + e), X * 2 * (bx - e), Z * 2 * (bz - e), 5, 4, -Y, teinte='D5CCB6')
        for x_ in (-3.4, 1.6): boite(m, x_ - .35, x_ + .35, yt - .7, yt, -bz + e, bz - e, 'Crepi', BETON2, .08, sans='Yz')
        # dedans, dans un coin : la table des opérations
        boite(m, -7.5, -4.3, 2., 2.25, -5.1, -2.7, 'Bois', 'C99A66', .08, fil='x'); [boite(m, p - .14, p + .14, 0, 2., q - .14, q + .14, 'Bois', '8A603C', .04, sans='yY') for p in (-7.2, -4.6) for q in (-4.8, -3.)]; m.bloc(-7.5, -4.3, 0, 2.25, -5.1, -2.7, 'Wood'); lustre(m, -.8, yt, 0, .8, '5A6B45')
        with m.repere((-5.9, 2.27, -3.9), rx=-90): image(m, 'carte_fort', -1.4, 1.4, -1., 1.)
        with sur_mur(m, 'x', bz, 1) as f: enseigne(m, 'poste', f(5.3), 7.62, 5.0, .62, lampes=0)
        with sur_mur(m, 'z', bx, 1) as f: image(m, 'danger', f(4.6) - .8, f(4.6) + .8, 3., 4.6, .02)
        with sur_mur(m, 'x', -bz, -1) as f: impact(m, f(-3.), 6.2, .9, 21, False); impact(m, f(8.9), 1.6, .8, 22)
        # sur le toit : cheminée d'aération, périscope
        tuyau(m, [(-5.6, yh, 3.6), (-5.6, yh + 2., 3.6), (-5.6, yh + 2.5, 3.1), (-5.6, yh + 2.5, 2.5)], .42, 'Metal', '6F7A5A', 10); tuyau(m, [(6.6, yh, -3.4), (6.6, yh + 2.7, -3.4)], .2, 'Metal', '6F7A5A', 8); boite(m, 6.25, 6.95, yh + 2.5, yh + 3.1, -3.9, -3.1, 'Metal', '6F7A5A', .08); boite(m, 6.38, 6.82, yh + 2.62, yh + 2.98, -3.95, -3.86, 'Lisse', '2B3B4A', 0, sans='z'); m.cylindre(-5.6, 3.6, .42, yh, yh + 2.9, 'Metal'); m.cylindre(6.6, -3.4, .35, yh, yh + 3.1, 'Metal')
    patine(m, 0, .45, mats=('Crepi',))


def petit_fort(m, s):
    """Fortin de pierre au bout de l'île : une salle à deux portes, une plate-forme de guet, un escalier dehors."""
    x0, x1, z0, z1 = PETIT_FORT; H, e, bas = 8.6, 1.5, -1.5; de, dd = ('Rempart', OCRE), ('Rempart', 'F0D6A6'); pe, pn = Trou(z1 - 6.2, z1 - 1.8, bas, 7., 2.2), Trou(x0 + 3.4, x0 + 7.8, bas, 7., 2.2); fo, fs, fe = Trou(z0 + 5, z0 + 7, 3.2, 6., .9), Trou(x0 + 7.4, x0 + 9.2, 3.2, 5.6, .8), Trou(z0 + 2.2, z0 + 3.8, 3.4, 6., .8); C = (('n', [pn], dd, de), ('s', [], dd, de), ('o', [fo], dd, de), ('e', [pe, fe], dd, de))
    for c, L, i, o in C:
        axe, w, sens, a, b = COTES[c](PETIT_FORT); mur(m, axe, a, b, *sorted((w, w - sens * e)), bas, H, *((i, o) if sens > 0 else (o, i)), L, bouts='ab' if axe == 'x' else '', tableau=('Taille', 'E9D6AE'))
        with sur_mur(m, axe, w, sens) as f: [encadrer(m, Trou(t.u0, t.u1, max(t.y0, 0), t.y1, t.arc), f, .9 if t.y0 < 0 else .5, .35, haut_bloc=1.6, graine=31) for t in L]
        B = [a, *(v for t in L if t.y0 < 0 for v in (t.u0 - .95, t.u1 + .95)), b]; [talus(m, axe, p, q, w, sens, bas, 4.2, .9, 'Rempart', OCRE2) for p, q in zip(B[::2], B[1::2]) if q - p > .6]; bande(m, axe, w, sens, a, b, H - .7, H, .35, teinte='EBD7AC')
    piece(m, *PETIT_FORT, mat='Dalles', teinte='DDCBA4', col='Slate'); sol(m, x0, x1, z0, z1, H, 'Dalles', 'EFE0C2', xs=(x0 + e, x1 - e), zs=(z0 + e, z1 - e), pas=4.); m.bloc(x0, x1, H - 1., H, z0, z1); m.grille('Bois', (x0 + e, H - 1., z0 + e), X * (x1 - x0 - 2 * e), Z * (z1 - z0 - 2 * e), 3, 3, -Y, teinte='C99A66'); [boite(m, x0 + e, x1 - e, H - 1.7, H - 1., z - .3, z + .3, 'Bois', '8A603C', .07, sans='xXY', fil='x') for z in np.linspace(z0 + 3, z1 - 3, 3)]
    a, b, zz = x0 + 4.6, x1 + 3., z1 + 3.4; parapet_fort(m, [(a + .4, z1), (x1, z1), (x1, z0), (x0, z0), (x0, zz), (a - .3, zz)], H, 2.2, 1.2, embrasures=[(1, 6., 1.6), (2, 6., 1.6), (3, 4.4, 1.6), (3, 9.6, 1.6)])
    escalier(m, a, b, z1, zz, 0, H, 'x', 'Taille', 'EADAB6', joues=('Rempart', OCRE)); boite(m, x0, a + .02, bas, H, z1 - .1, zz, 'Rempart', OCRE, .12, sans='yzX', col='Slate'); rambarde(m, [(b - .3, 0, zz - .25), (a + .2, H, zz - .25)], 2.1, FER2, 3.4); guerite(m, x1 - .2, z0 + .2, H, 135, 1.6)
    x, z = x0 + 1.9, z0 + 1.9; tourner(m, [(.6, H), (.6, H + .5), (.24, H + .8), (.18, H + 12.)], 'Taille', PIERRE, 8, c=(x, z)); boule(m, x, H + 12.2, z, .34, 'Metal', 'E2B23A', 8, 6); drapeau(m, x, H + 11.7, z, s, 6.2, 3.9); m.cylindre(x, z, .5, H, H + 6)
    with sur_mur(m, 'z', x1, 1) as f: lanterne(m, f(z0 + 4.8), 6.6, 0, 1.4); impact(m, f(z0 + 4.8), 2.9, .9, 33)
    with sur_mur(m, 'x', z0, -1) as f: impact(m, f(x0 + 9.9), 5.0, 1.0, 34); lanterne(m, f(x0 + 2.2), 6.4, .2, 1.4)
    patine(m, 0, mats=('Rempart', 'Taille'))


# ------------------------------------------------------------------ chapelle
def anneau_carre(m, c, r, y, mat, teinte, dessous=False, n=6):
    """Plafond carré de demi-côté c percé d'un rond de rayon r, autour de l'origine."""
    A = np.linspace(0, 2 * pi, 4 * n + 1)[:-1] + pi / 4; C, S = np.cos(A), np.sin(A); e = c / np.maximum(np.abs(C), np.abs(S)); k = len(A); i = np.arange(k); j = (i + 1) % k; h = np.full(k, y); m.ajouter(mat, np.r_[np.stack([C * r, h, S * r], 1), np.stack([C * e, h, S * e], 1)], np.tile(-Y if dessous else Y, (2 * k, 1)), np.r_[np.stack([i, j, j + k], 1), np.stack([i, j + k, i + k], 1)], teinte=teinte)


def chapelle(m, s):
    """La chapelle des canonniers : nef vide, coupole peinte, clocher ouvert ; trois portes."""
    x0, x1, z0, z1 = CHAPELLE; H, c = 12., ENDUITS[2]; cx, cz, r = (x0 + x1) / 2, z0 + 5.6, 4.; haut = lambda u, y=5.4: passage(u, 1.9, 4.2, y0=y, arc=.95, larg=.5)
    ps, pe, po = passage(cx, 5.4, 8.2), passage(z0 + 4.8, 4.8, 7.6), passage(z1 - 4.2, 4.8, 7.6); murs(m, s, CHAPELLE, -1, H, dict(s=[ps], e=[pe, haut(z1 - 8.2), haut(z1 - 4.)], o=[po, haut(z0 + 4.), haut(z0 + 8.2)], n=[]), c, 41, eclats=2)
    for x, z, sx, sz in ((x0, z0, -1, -1), (x1, z0, 1, -1), (x1, z1, 1, 1), (x0, z1, -1, 1)): chaine(m, x, z, sx, sz, 1.8, H - .8, a=2., b=1.3, teinte='F3E0B4')
    piece(m, *CHAPELLE, mat='Dalles', teinte='EADBB8', col='Slate'); q = 4.7; a, b, d, e = x0 + EM, x1 - EM, z0 + EM, z1 - EM
    for p in ((a, cx - q, d, e), (cx + q, b, d, e), (cx - q, cx + q, cz + q, e)): m.grille('Crepi', (p[0], H - 1., p[2]), X * (p[1] - p[0]), Z * (p[3] - p[2]), max(1, round((p[1] - p[0]) / 4)), max(1, round((p[3] - p[2]) / 4)), -Y, teinte='DCE6EA')
    with m.repere((cx, 0, cz)):
        anneau_carre(m, q, r, H - 1., 'Crepi', 'DCE6EA', True); t = np.radians(np.linspace(90, 0, 7)); tourner(m, [(r * cos(k), H + 2.4 + r * sin(k)) for k in t] + [(r, H - 1.)], 'Crepi', '2F5F92', 22, lisse=60); tourner(m, [(r - .28, H + 1.9), (r - .28, H + 2.5), (r, H + 2.6)][::-1], 'Taille', 'E9C98A', 22); g = np.random.default_rng(5)
        for i in range(26): p, w = g.uniform(0, 2 * pi), g.uniform(.12, 1.45); boule(m, (r - .06) * cos(w) * cos(p), H + 2.4 + (r - .06) * sin(w), (r - .06) * cos(w) * sin(p), g.uniform(.09, .17), 'Lisse', 'F6D36A', 5, 3)
        R = r + 1.; tourner(m, [(R, H), (R, H + 3.)], 'Crepi', c, 24)
        for i in range(8):
            with m.repere(ry=45 * i):
                with m.repere((0, 0, R - .06)): w = Trou(-.62, .62, H + .8, H + 2.6, .6); encadrer(m, w, lambda u: u, .3, .16, haut_bloc=.8, cle=False); image(m, 'vitre1', -.62, .62, H + .8, H + 2.6, .1)
        coupole(m, 0, H + 3., 0, R, teinte='FFFFFF', n=24, mat='Ecailles'); m.cylindre(0, 0, R, H, H + 5.6); m.cylindre(0, 0, R * .74, H + 5.6, H + 7.6)
    terrasse(m, *CHAPELLE, H, 1.2, c, sol_=('Dalles', 'EFE3CC')); m.bloc(x0, x1, H - 1, H, z0, z1); bande(m, 'x', z0, -1, x0, x1, H - .8, H, .35, teinte=PIERRE, b=.1); [bande(m, 'z', w, k, z0, z1, H - .8, H, .35, teinte=PIERRE, b=.1) for w, k in ((x0, -1), (x1, 1))]
    # façade et clocher
    with m.repere((cx, 0, z1 - EM)):
        l = (x1 - x0) / 2; k = np.linspace(0, pi, 11); F = [(-l, H - .9), (l, H - .9), (l, H + 1.6), (l - 1.6, H + 1.9), (l - 2.4, H + 3.6), (3., H + 4.2)] + [(2.6 * cos(v), H + 8.4 + 2.2 * sin(v)) for v in k] + [(-3., H + 4.2), (-l + 2.4, H + 3.6), (-l + 1.6, H + 1.9), (-l, H + 1.6)]; ouv = Trou(-1.35, 1.35, H + 4.7, H + 8.9, 1.35)
        prisme(m, F, 0, EM + .1, 'Crepi', c, .12, trous=(np.r_[ouv.courbe(8), [(1.35, H + 4.7), (-1.35, H + 4.7)]],), dos=True); m.bloc(-l, l, H - .9, H + 2., 0, EM); m.bloc(-3, 3, H + 2., H + 4.7, 0, EM); [m.bloc(*sorted((g_ * 1.35, g_ * 2.7)), H + 4.7, H + 9.6, 0, EM) for g_ in (-1, 1)]
        for p, q_ in zip(F[2:], F[3:]): p, q_ = np.array(p), np.array(q_); n = unite(np.array([-(q_ - p)[1], (q_ - p)[0]])) * -1; n = n if n[1] > -.2 else -n; poutre(m, (*(p + n * .02), EM / 2 + .05), (*(q_ + n * .02), EM / 2 + .05), EM + .7, .38, 'Taille', PIERRE, .08)
        with m.repere((0, 0, EM + .1)): encadrer(m, ouv, lambda u: u, .45, .18, haut_bloc=1.2, graine=42)
        tuyau(m, [(-1.4, H + 8.2, .75), (1.4, H + 8.2, .75)], .16, 'Bois', '6B4A30', 7)
        with m.repere((0, 0, .75)): tourner(m, [(.95, H + 5.7), (.98, H + 5.95), (.72, H + 6.5), (.6, H + 7.3), (.42, H + 7.75), (0, H + 7.9)], 'Metal', 'C99A3E', 14, lisse=60); tourner(m, [(.95, H + 5.7), (.8, H + 5.75), (.5, H + 7.3), (0, H + 7.4)][::-1], 'Metal', '7A5520', 14); boule(m, 0, H + 5.75, 0, .22, 'Metal', FER, 7, 5); boule(m, 0, H + 11.2, 0, .45, 'Metal', 'E2B23A', 10, 7); tuyau(m, [(0, H + 10.6, 0), (0, H + 12.8, 0)], .08, 'Metal', FER, 5)
    with sur_mur(m, 'x', z1, 1) as f:
        w = f(cx); image(m, 'chapelle', w - 3.7, w + 3.7, 10.0, 10.0 + 7.4 * 56 / 336, .32); boite(m, w - 3.9, w + 3.9, 9.85, 11.4, 0, .3, 'Taille', PIERRE, .05, sans='z'); [lanterne(m, w + g_ * 4.2, 6.6, 0, 1.5) for g_ in (-1, 1)]
        [boite(m, *sorted((w + g_ * (l - 1.6), w + g_ * l)), 0, H - .3, -.02, .32, 'Taille', 'F3E0B4', .1, sans='zy', fil='y') for g_ in (-1, 1)]; boite(m, w - l - .3, w + l + .3, H - .4, H + .2, 0, .6, 'Taille', PIERRE, .12, sans='z')
    # dedans : autel, vitrail, cierges, bateau suspendu
    with sur_mur(m, 'x', z0 + EM, 1) as f:
        w = f(cx); t = Trou(w - 1.75, w + 1.75, 3.8, 9.9, 1.75); image(m, 'vitrail', w - 1.75, w + 1.75, 3.8, 3.8 + 3.5 * 1.8, .04); encadrer(m, t, lambda u: u, .6, .3, haut_bloc=1.4, graine=43, teinte='F3E0B4')
    boite(m, cx - 2.3, cx + 2.3, 0, 2.8, z0 + EM + .5, z0 + EM + 2., 'Taille', 'F3E0B4', .12, sans='y'); boite(m, cx - 2.6, cx + 2.6, 2.8, 3.15, z0 + EM + .3, z0 + EM + 2.2, 'Taille', PIERRE, .1); m.bloc(cx - 2.5, cx + 2.5, 0, 3.15, z0 + EM, z0 + EM + 2.2); boite(m, cx - .9, cx + .9, 1.1, 3.19, z0 + EM + 2.2, z0 + EM + 2.27, 'Lisse', s['volets'], 0, sans='z')
    for u, h in ((-2.1, 1.1), (-1.6, .7), (1.6, .7), (2.1, 1.1)): rond(m, cx + u, 3.15, z0 + EM + 1.2, .15, h, 'Lisse', 'FBF3E0', 8, .02); boule(m, cx + u, 3.15 + h + .16, z0 + EM + 1.2, .11, 'Lisse', 'FFC24A', 6, 5, 1.7)
    with m.repere((cx, 8.6, z0 + 13.), ech=.9):          # ex-voto, de profil quand on entre
        tuyau(m, [(0, .3, 0), (0, 2.7, 0)], .03, 'Lisse', 'F0E2C4', 4); prisme(m, [(-1.5, 0), (-1.1, -.55), (1.1, -.55), (1.7, .1)], -.36, .36, 'Bois', '9A3E34', .1, dos=True); tuyau(m, [(0, 0, 0), (0, 1.9, 0)], .05, 'Bois', '6B4A30', 5); [m.ajouter('Lisse', [(.1, .15, 0), (1.3, .2, 0), (.1, 1.8, 0)], [(0, 0, g_)] * 3, [(0, 1, 2)], teinte='FBF3E0') or m.ajouter('Lisse', [(-.1, .15, 0), (-1.1, .2, 0), (-.1, 1.6, 0)], [(0, 0, g_)] * 3, [(0, 1, 2)], teinte='E8A04A') for g_ in (1, -1)]
    patine(m, 0, .3, mats=('Pierre',))


# ------------------------------------------------------------------ mitrailleuse des postes de tir
PIVOT = 3.15                                   # hauteur du pivot au-dessus du sol
def affut(m):
    """Pied fixe : plaque boulonnée, colonne, sacs de sable au pied."""
    tourner(m, [(1.25, 0), (1.25, .18), (1.1, .28), (.5, .34), (.36, .6), (.3, PIVOT - .75), (.42, PIVOT - .66), (.42, PIVOT - .42), (0, PIVOT - .42)], 'Metal', '4E5A46', 16, lisse=35); [boule(m, .95 * cos(a), .27, .95 * sin(a), .12, 'Metal', '8A9076', 6, 4) for a in np.linspace(0, 2 * pi, 7)[:-1]]; m.cylindre(0, 0, .5, 0, PIVOT - .4, 'Metal')
    [poutre(m, (.95 * cos(a), .3, .95 * sin(a)), (.3 * cos(a), 1.5, .3 * sin(a)), .14, .2, 'Metal', '4E5A46', .03) for a in np.linspace(0, 2 * pi, 4)[:-1] + .5]


def mitrailleuse(m):
    """Partie mobile, autour du pivot : elle tire vers -z. C'est la « Mitrailleuse » de brigade_mitrailleur.py en plus léger : le jeu passe de l'une à l'autre quand on la prend.
    Ses mesures : x, hauteur + .07, 1,8 - avance."""
    ol, ol2, ac, la, rg = '66734A', '525E3C', '3C424B', 'D2A23C', 'C9503C'
    boite(m, -.46, .46, -.43, -.23, -.5, .5, 'Metal', ac, .05); [boite(m, *sorted((g * .48, g * .36)), -.4, .16, -.34, .34, 'Metal', ac, .05) for g in (-1, 1)]; [rond(m, g * .47, 0, 0, .16, .1 * g, 'Metal', '8A9076', 10, .03, axe='x') for g in (-1, 1)]   # berceau
    prisme_z(m, [(-.34, -.2), (.34, -.2), (.34, .3), (.24, .44), (-.24, .44), (-.34, .3)], -.75, 1.35, 'Metal', ol); boite(m, -.29, .29, .43, .6, -.32, .72, 'Metal', ol2, .06); boite(m, -.38, .38, -.12, .04, -.64, 1.24, 'Metal', ol2, .03); [boule(m, g * .35, .24, z, .045, 'Metal', '9AA088', 6, 4) for g in (-1, 1) for z in (-.6, 1.18)]
    with m.repere(rx=-90):   # canon : le long de -z
        tourner(m, [(.30, .7), (.36, .78), (.36, 1.0), (.27, 1.06)], 'Metal', ol2, 16, lisse=35)
        for i in range(7): y = 1.06 + i * .3; tourner(m, [(.25, y), (.34, y + .04), (.34, y + .16), (.25, y + .2), (.25, y + .3)], 'Metal', ol, 16, lisse=30)
        tourner(m, [(.27, 3.16), (.38, 3.2), (.38, 3.34), (.16, 3.4), (.16, 3.9), (.24, 3.94), (.30, 4.35), (.2, 4.36), (.12, 4.1), (0, 4.1)], 'Metal', ac, 16, lisse=35)
    boite(m, -.04, .04, .33, .66, -3.31, -3.23, 'Metal', ac, .02); boite(m, -.12, .12, .43, .5, .84, 1.12, 'Metal', ac, .02); [boite(m, g * .09 - .03, g * .09 + .03, .5, .74, 1.0, 1.08, 'Metal', ac, .01) for g in (-1, 1)]
    # bouclier : deux tôles rabattues vers le tireur, basses au milieu pour qu'il voie devant lui
    for g in (-1, 1):
        with m.repere((g * .2, 0, -.86), ry=-g * 14):
            P = [(g * x, y) for x, y in ((0, -.62), (1.12, -.62), (1.3, -.38), (1.3, .37), (1.08, .59), (.42, .59), (.26, .41), (0, .41))]; prisme(m, P if g > 0 else P[::-1], -.05, .05, 'Metal', ol, .025, dos=True); [boule(m, g * x, y, k * .055, .045, 'Metal', '9AA088', 6, 4) for x, y in ((.2, -.45), (1.12, -.43), (1.14, .27), (.5, .49)) for k in (-1, 1)]
    with m.repere((-.82, .0, -.78), ry=194): boule(m, 0, 0, .09, .2, 'Lisse', 'E2B23A', 12, 6, .35)
    # arrière : deux barres, poignées en bêche, détente à palette ; levier d'armement
    boite(m, -.37, .37, -.31, .53, 1.34, 1.42, 'Metal', ac, .03); [boite(m, -.51, .51, y - .055, y + .055, 1.34, 1.46, 'Metal', ac, .03) for y in (-.35, .55)]
    for g in (-1, 1):
        [tuyau(m, [(g * .42, y, 1.4), (g * .42, y, 1.6), (g * .42, y + d, 1.8)], .055, 'Metal', ac, 6) for y, d in ((-.35, -.04), (.55, .05))]; tourner(m, [(.1, -.37), (.13, -.2), (.14, .1), (.13, .4), (.1, .58), (0, .6)], 'Bois', '7A4E30', 9, c=(g * .42, 1.8), lisse=50); boule(m, g * .42, .61, 1.8, .13, 'Metal', la, 9, 5, .55)
    boite(m, -.075, .075, .28, .38, 1.4, 1.82, 'Metal', ac, .02); boite(m, -.2, .2, .23, .49, 1.8, 1.86, 'Metal', rg, .02); tuyau(m, [(.3, .17, .5), (.56, .17, .5)], .05, 'Metal', '8A9076', 6); boule(m, .6, .17, .5, .085, 'Metal', rg, 8, 5)
    # caisse à cartouches et bande
    boite(m, -1.18, -.5, -.42, .3, -.3, .72, 'Metal', ol2, .06); boite(m, -1.2, -.48, .26, .36, -.33, .75, 'Metal', ol, .04); boite(m, -1.04, -.62, -.16, .1, .72, .74, 'Lisse', la, 0, sans='z'); tuyau(m, [(-1., .34, .56), (-1., .5, .5), (-1., .5, -.08), (-1., .34, -.14)], .035, 'Metal', ac, 5)
    for i in range(7): t = i / 6; x, y = -.68 + .42 * t, .42 + .16 * sin(pi * t); [rond_z(m, x, y, z, r, l, c) for z, l, r, c in ((-.08, .36, .055, la), (-.2, .12, .035, 'B5683A'))]


def prisme_z(m, contour, z0, z1, mat, teinte):
    """Bloc de section constante le long de z."""
    prisme(m, contour, z0, z1, mat, teinte, .04, dos=True)


def rond_z(m, x, y, z, r, l, teinte): rond(m, x, y, z, r, l, 'Metal', teinte, 7, .015, axe='z')


# ------------------------------------------------------------------ liste
def reperes(s):
    """Bunker, petit fort et chapelle d'une équipe."""
    r = []
    for nom, f in (('Bunker', bunker), ('PetitFort', petit_fort), ('Chapelle', chapelle)): m = Modele(nom + s['nom']); f(m, s); r.append(m)
    return r


def tours(s=None):
    r = []
    for nom, f in (('PhareDuFort', phare_du_fort), ('Moulin', moulin)): m = Modele(nom); f(m); r.append(m)
    return r
