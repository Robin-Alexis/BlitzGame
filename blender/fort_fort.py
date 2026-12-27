"""Le fort de Fort-Fracas, façon forteresse de Malte : larges remparts inclinés, bastion à canons, grande cour ouverte bordée d'arcades,
deux rotondes à coupole crevée face à face, un angle écroulé. La cour reste vide : on s'y bat, on ne s'y cache pas.
Chaque fonction bâtit la part d'une équipe (sud et ouest pour les Bleus) ; l'autre part est la même, tournée de 180°."""
from fort_terrain import *

CX, CZ, EP = 34., 27., 9.                                                # cour (demi-côtés), largeur des remparts
MX, MZ = CX + EP, CZ + EP
PD = 9.5                                                                 # porte : demi-largeur du bâtiment
BASTION = [(-MX, 24.), (-49., 26.5), (-53., 46.), (-33.5, 42.), (-31., MZ)]
CLAIR, PAVE, COUR = 'F5DCAB', 'C1B38F', 'C8B07F'                         # murs des rotondes, dalles des remparts, un peu plus grises, dalles de la cour
RC, RA, RB, RS = -39.5, 12.5, 11.5, 5.                                   # rotonde : centre (x), demi-largeur, demi-profondeur, hauteur du sol
DOME, HD = 7.6, 4.6                                                      # rayon de la coupole, hauteur du tambour


# ------------------------------------------------------------------ détails
def impact(m, x, y, r, graine=0, boulet_=True):
    """Boulet planté dans un mur, dans un repère de mur : pierre éclatée autour."""
    g = np.random.default_rng(graine)
    with bien_rond(m, x, y):
        eclat(m, 0, 0, r, graine, 'Pierre', .03, .9, 'E9D6AE'); eclat(m, 0, 0, r * .62, graine + 1, 'Pierre', .06, .9, 'CDB588')
        if boulet_: boule(m, 0, 0, .12, r * .42, 'Metal', '3A4048', 12, 8)
        for a in g.uniform(0, 2 * pi, 4): q = np.array([cos(a), sin(a)]); n = np.array([-q[1], q[0]]) * .07; P = [q * r * .7 + n, q * r * .7 - n, q * r * g.uniform(1.2, 1.9)]; m.ajouter('Lisse', [(*p, .035) for p in P], [(0, 0, 1)] * 3, [(0, 1, 2)], teinte='8C7450')


def vantail(m, x, z, ry, l, h=8.4, teinte='7E6A4A'):
    """Grand battant de porte à ferrures, ouvert contre le mur."""
    with m.repere((x, H0, z), ry=ry):
        n = 5; [boite(m, i * l / n + .03, (i + 1) * l / n - .03, .15, h, 0, .34, 'Bois', eclaircir(teinte, .93 + .05 * (i * 7 % 3)), .07, fil='y') for i in range(n)]
        for y in (1.6, 4.4, 6.8): boite(m, 0, l - .3, y - .2, y + .2, .3, .46, 'Metal', FER, .05); [boule(m, u, y, .46, .13, 'Metal', FER2, 6, 4) for u in np.linspace(.6, l - .8, 4)]


def guerite(m, x, z, y=H1, ry=0., r=2.):
    """Guérite maltaise accrochée à la pointe d'un bastion : six pans, une coupole, et l'œil sculpté qui veille."""
    with m.repere((x, 0, z), ry=ry):
        tourner(m, [(.25, y - 6.4), (1., y - 5.2), (r * .8, y - 2.6), (r + .25, y - .9), (r + .25, y - .3), (r, y - .1)], 'Taille', CREME, 12, lisse=50); tourner(m, [(r, y - .2), (r, y + 5.6)], 'Rempart', OCRE, 6, lisse=20)
        tourner(m, [(r, y + 5.4), (r + .4, y + 5.7), (r + .4, y + 6.15), (r + .1, y + 6.3)], 'Taille', CREME, 6, lisse=20); a = np.radians(np.linspace(0, 88, 7)); tourner(m, [((r + .05) * cos(t), y + 6.25 + (r + .5) * sin(t)) for t in a], 'Ecailles', BLANC, 14, lisse=70); tourner(m, [(.5, y + 8.55), (.28, y + 9.), (0, y + 9.1)], 'Taille', CREME, 8); boule(m, 0, y + 9.4, 0, .42, 'Taille', CREME, 9, 6)
        for q in range(6):
            with m.repere(ry=60 * q):
                with m.repere((0, 0, r * cos(pi / 6))):
                    if q % 2: encadrer(m, Trou(-.42, .42, y + 2.2, y + 4.4, .42), lambda u: u, .3, .16, haut_bloc=.9, cle=False); boite(m, -.42, .42, y + 2.2, y + 4.2, 0, .1, 'Lisse', '2A2420', 0, sans='z')
                    elif q == 0: rond(m, 0, y + 3.3, .02, .62, .22, 'Taille', CREME, 14, .08, axe='z'); rond(m, 0, y + 3.3, .2, .3, .14, 'Lisse', '3B3A3C', 10, .05, axe='z'); prisme(m, [(-.95, 3.9 + y), (0, 4.45 + y), (.95, 3.9 + y), (0, 4.15 + y)], .0, .24, 'Taille', CREME, .05)
        m.cylindre(0, 0, r, y - 2, y + 7, 'Slate')


def rampe_pierre(m, A, B, l=1., h=1.6, teinte=CREME):
    """Garde-corps de pierre qui suit un escalier ; A et B : pieds, au milieu de son épaisseur."""
    A, B = np.array(A, float), np.array(B, float); poutre(m, tuple(A + Y * h / 2), tuple(B + Y * h / 2), l, h, 'Rempart', teinte, .14, 'Slate')


def bord_cour(m, axe, a, b, w, sens):
    """Bord d'un rempart côté cour : corniche et petite bordure qu'on enjambe."""
    bande(m, axe, w, sens, a, b, H1 - 1.0, H1 - .35, .4, teinte=CREME); q = sorted((w + .1 * sens, w - .75 * sens)); (lambda c: boite(m, *c[:2], H1, H1 + .5, *c[2:], 'Taille', CREME, .12, sans='y', col='Slate'))((a, b, *q) if axe == 'x' else (*q, a, b))


# ------------------------------------------------------------------ porte du sud
def porte(m, s):
    """Entrée voûtée entre deux piliers à bannières, fronton courbe au nom du fort, portes vers les galeries."""
    ze = MZ + .5; t, vu = Trou(-5, 5, H0 - 1, H0 + 9.8, 1.7), Trou(-5, 5, H0, H0 + 9.8, 1.7); cote = Trou(27.9, 31., H0 - 1, H0 + 7.4, 1.5)
    for sg in (-1, 1):
        a, b = sorted((sg * 5, sg * PD)); mur(m, 'z', CZ, ze, a, b, H0 - 1, H1, ('Rempart', OCRE), ('Rempart', OCRE), [cote], bouts='ab', tableau=('Taille', 'E9D6AE'), pas=4)
        for w, d in ((sg * 5, -sg), (sg * PD, sg)):
            with sur_mur(m, 'z', w, d) as f: encadrer(m, Trou(cote.u0, cote.u1, H0, cote.y1, cote.arc), f, .8, .18, teinte=GRISE, haut_bloc=1.5, graine=4)
        x0, x1 = (-10.6, -5.7) if sg < 0 else (5.7, 10.6); P = [(x0, ze - .4), (x0, 39.4), (x1, 39.4), (x1, ze - .4)]; rempart(m, P, H0 - 2, H1 + 3.4, 1.3, teinte='F0D09A', cordon=False); m.grille('Rempart', (x1, H1 - .6, ze - .4), X * (x0 - x1), Y * 4.1, 1, 1, -Z, teinte='F0D09A')   # pilier incliné
        boite(m, x0 - .35, x1 + .35, H1 + 3.4, H1 + 4.3, ze - .5, 39.75, 'Taille', CREME, .16); boite(m, x0 + .5, x1 - .5, H1 + 4.3, H1 + 5., ze + .1, 39., 'Taille', CREME, .14); m.bloc(x0, x1, H0, H1 + 5., ze - .4, 39.4); bille(m, (x0 + x1) / 2, H1 + 6.2, (ze + 39.4) / 2, 1.15, 'Metal', '4A525E', 16, 10)
        with sur_mur(m, 'x', 39.85, 1) as f: banniere(m, f((x0 + x1) / 2), H1 + 1.6, 2.8, s, z=.55)
    arc = Trou(-5, 5, H0, H0 + 9.8, 1.7).courbe(12); prisme(m, [tuple(p) for p in arc] + [(5, H1), (-5, H1)], CZ, ze, 'Rempart', OCRE, 0, dos=True, lisse=30); m.bloc(-5, 5, H0 + 9.4, H1, CZ, ze)
    for w, sens in ((ze, 1), (CZ, -1)):
        with sur_mur(m, 'x', w, sens) as f: encadrer(m, vu, f, 1.15 if sens < 0 else .7, .5, teinte=GRISE, haut_bloc=1.6, graine=3)
    sol(m, -5, 5, CZ, ze + .3, H0 + .03, 'Rempart', COUR, zs=(CZ + 1.5, ze - 1.5), chant=.4); [sol(m, *sorted((q * 5, q * PD)), cote.u0, cote.u1, H0 + .03, 'Rempart', COUR) for q in (-1, 1)]; vantail(m, -4.86, 36.1, 90, 4.6); vantail(m, 4.86, 31.5, -90, 4.6)
    # fronton, tourné vers la route
    P = [(-5.7, H1 - .6), (5.7, H1 - .6), (5.7, H1 + 3.1), (4.5, H1 + 3.3), (3.7, H1 + 4.2), (3.2, H1 + 5.8), (2.1, H1 + 7.1), (0, H1 + 7.6), (-2.1, H1 + 7.1), (-3.2, H1 + 5.8), (-3.7, H1 + 4.2), (-4.5, H1 + 3.3), (-5.7, H1 + 3.1)]; prisme(m, P, ze - .9, ze + .75, 'Rempart', CREME, .16, dos=True); m.bloc(-5.7, 5.7, H1 - .6, H1 + 3.2, ze - .9, ze + .75); m.bloc(-3.3, 3.3, H1 + 3.2, H1 + 6.6, ze - .9, ze + .75)
    n = [np.array(p) for p in P[2:]]; c = np.array([0, H1]); [poutre(m, (*p, ze + .1), (*q, ze + .1), 2.1, .5, 'Taille', CREME, .1) for p, q in zip(n, n[1:])]
    with sur_mur(m, 'x', ze + .75, 1) as f: medaillon(m, 0, H1 + 4.7, .04, 1.45, dict(rosace='rosace_fort')); enseigne(m, 'fort', 0, H1 + .1, 10.2, .25, lampes=0)
    with sur_mur(m, 'x', CZ, -1) as f: [banniere(m, q * 7.4, H1 - 1.4, 2.4, s, z=.45) for q in (-1, 1)]; [lanterne(m, q * 6.0, H0 + 8.4, .4, 1.3) for q in (-1, 1)]
    sol(m, -PD, PD, CZ, ze - .9, H1, 'Rempart', PAVE, xs=(-PD + 1,), zs=(CZ + 1,)); bord_cour(m, 'x', -PD, PD, CZ, -1); boite(m, -PD, PD, H1 - .4, H1 + .02, ze - 1., ze - .4, 'Taille', CREME, 0, sans='xXyzZ')


# ------------------------------------------------------------------ rempart sud, ses arcades et le bastion
def arcades(m, sg):
    """Galerie couverte sous le rempart : trois grands arcs de pierre grise ouverts sur la cour."""
    a, b = sorted((sg * PD, sg * 28.)); C = [sg * u for u in (13., 19.1, 25.2)]; T = [Trou(u - 2.45, u + 2.45, H0 - 1, H0 + 8.9, 2.45) for u in C]; zi, zf = CZ + 1.3, 33.7
    mur(m, 'x', a, b, CZ, zi, H0 - 1, H1, ('Rempart', OCRE), ('Rempart', OCRE2), T, bouts='', tableau=('Taille', GRISE), pas=4)
    with sur_mur(m, 'x', CZ, -1) as f:
        for i, t in enumerate(T): encadrer(m, Trou(t.u0, t.u1, H0, t.y1, t.arc), f, 1., .4, teinte=GRISE, haut_bloc=1.35, graine=20 + i)
    for i, u in enumerate(sorted(C)[:-1]): x = u + 3.05; boite(m, x - .75, x + .75, H0, H0 + .9, CZ - .55, zi + .2, 'Taille', GRISE, .12, sans='y'); boite(m, x - .7, x + .7, H0 + 6.2, H0 + 6.75, CZ - .5, CZ + .1, 'Taille', GRISE, .1, sans='Z')
    y = H0 + 9.9; m.grille('Crepi', (a, y, zi), X * (b - a), Z * (zf - zi), 5, 2, -Y, teinte='E6D2A8'); m.grille('Rempart', (a, H0 - .2, zf), X * (b - a), Y * (y - H0 + .2), 6, 3, -Z, teinte=OCRE2); m.bloc(a, b, y, H1, CZ, zf); m.bloc(a, b, H0 - 2, H1, zf, MZ)
    for x in np.arange(a + 1.6, b, 3.05): boite(m, x - .3, x + .3, y - .7, y, zi, zf, 'Bois', '7F5B3C', .08, sans='YzZ', fil='z')
    bout = sg * 28.; m.grille('Rempart', (bout, H0 - .2, zi), Z * (zf - zi), Y * (y - H0 + .2), 2, 3, X * -sg, teinte=OCRE2); bord_cour(m, 'x', a, b, CZ, -1); sol(m, a, b, CZ, 34.2, H1, 'Rempart', PAVE, xs=(a + 2,), zs=(CZ + 1, 32.8))


def bastion(m, s):
    """De la rotonde à la porte en passant par la pointe : mur incliné, parapet à embrasures, large chemin de ronde, escaliers."""
    P = [(-MX, RA), *BASTION, (-PD, MZ)]; rempart(m, P, -1.6, H1, 2.6, chaines=(2, 3, 4)); parapet_fort(m, P, H1, embrasures=[(2, 6.4, 2.1), (2, 14.2, 2.1), (3, 6., 2.1), (3, 14., 2.1), (5, 12., 1.8)], bouts=(False, True))
    plateau(m, [BASTION[0], BASTION[1], BASTION[2], BASTION[3], BASTION[4], (-28, MZ), (-28, 30), (-CX, 30), (-CX, 24)], H1, 'Rempart', PAVE, ep=17.); sol(m, -MX, -CX, RA, 24, H1, 'Rempart', PAVE, xs=(-MX + 2.4, -39.), zs=(RA + 1,)); m.bloc(-MX, -CX, -1, H1, RA, 24)
    m.grille('Rempart', (-CX, H0, RA), Z * (30 - RA), Y * 12, 4, 3, X, teinte=OCRE); bord_cour(m, 'z', RA, 13.8, -CX, 1); guerite(m, -52.4, 45.4, ry=-41)
    escalier(m, -CX, -28, 13, 30, H0, H1, 'Z', 'Taille', 'DFCDA2', joues=('Rempart', OCRE)); rampe_pierre(m, (-28.45, H0, 13.4), (-28.45, H1, 30.2)); boite(m, -29.15, -27.75, H0, H0 + 2.4, 12.4, 13.8, 'Taille', CREME, .14, sans='y', col='Slate')
    montee_toit(m, 1)
    impacts(m, P, [(2, 10.3, 9., 1.5), (5, 5.4, 8.4, 1.4)])


def impacts(m, P, L, fruit=2.6, y0=-1.6):
    """Boulets plantés dans un rempart incliné : (segment, place le long, hauteur, rayon)."""
    P = np.asarray(P, float); n, _ = lignes_decalees(P)
    for k, (i, u, y, r) in enumerate(L):
        t = unite(P[i + 1] - P[i]); k0 = 1 - (y - y0) / (H1 - y0); c = P[i] + t * u + n[i] * fruit * k0
        with m.repere((c[0], y, c[1]), ry=np.degrees(atan2(-t[1], t[0])), rx=-np.degrees(atan2(fruit, H1 - y0))): impact(m, 0, 0, r, 40 + k)


def montee_toit(m, sg):
    """Escalier du rempart à la terrasse de la rotonde ; sg : côté sud (1) ou nord (-1)."""
    z0, z1 = sorted((sg * RA, sg * 26.)); escalier(m, -39.2, -CX, z0, z1, H1, H2, 'z' if sg > 0 else 'Z', 'Taille', 'DFCDA2', joues=('Rempart', CLAIR)); rampe_pierre(m, (-CX - .4, H1, sg * 25.6), (-CX - .4, H2, sg * 12.3), .8, 1.5); boite(m, -35.1, -33.7, H1, H1 + 2.2, *sorted((sg * 25., sg * 26.4)), 'Taille', CREME, .14, sans='y', col='Slate')


def rempart_nord(m, s):
    """Le mur ouest au nord de la rotonde, jusqu'à l'angle écroulé."""
    P = [(-MX, -26.), (-MX, -RA)]; rempart(m, P, -1.6, H1, 2.6); parapet_fort(m, P, H1, embrasures=[(0, 6.5, 1.8)], bouts=(True, False)); sol(m, -MX, -CX, -26, -RA, H1, 'Rempart', PAVE, xs=(-MX + 2.4, -39.), zs=(-RA - 1,)); m.bloc(-MX, -CX, -1, H1, -26, -RA)
    m.grille('Rempart', (-CX, H0, -30), Z * (30 - RA), Y * 12, 4, 3, X, teinte=OCRE); m.bloc(-CX - 1, -CX, H0, H1, -30, -26); bord_cour(m, 'z', -13.8, -RA, -CX, 1); montee_toit(m, -1)
    m.grille('Rempart', (-MX, -1, -26), X * EP, Y * 17, 3, 5, -Z, teinte=OCRE2); mur_casse(m, 'z', -MX - .4, -MX + 2.4, -1.6, [(-32.5, 5.), (-30.6, 8.2), (-28.4, 11.4), (-26, 15.4)], 'Rempart', OCRE, graine=22)


def eboule(x, z):
    """Hauteur de la pente de pierraille de l'angle écroulé."""
    d, c = ((x - 37.2) + (z - 29.6)) / 1.4142, ((x - 37.2) - (z - 29.6)) / 1.4142; r = H1 - .02 - 12.4 * np.maximum(d / 17.5, 0) - 1.35 * np.maximum(np.abs(c) - 5.2, 0) * np.clip(d / 4, 0, 1); return np.maximum(r, hauteur(x, z) - .35)


def ruine(m, s):
    """L'angle sud-est s'est écroulé : on y monte par les pierres jusqu'au rempart."""
    eboulis(m, eboule, 32.6, 58.6, 25.6, 51.6, lambda x, z: hauteur(x, z), graine=31, pierres=22, teinte='E2CB98'); P = [(PD, MZ), (33., MZ)]; rempart(m, P, -1.6, H1, 2.6); parapet_fort(m, P, H1, embrasures=[(0, 7., 1.8), (0, 15.4, 1.8)], bouts=(True, True))
    sol(m, 28, 33, 30, MZ, H1, 'Rempart', PAVE); m.bloc(28, 33, -1, H1, 30, MZ); m.grille('Rempart', (33, -1, 30), Z * 6, Y * 17, 2, 5, X, teinte=OCRE2); mur_casse(m, 'x', MZ - 2.4, MZ + .4, -1.6, [(33, 15.6), (35.6, 11.8), (37.8, 8.), (39.6, 4.8)], 'Rempart', OCRE, graine=21)
    escalier(m, 28, CX, 13, 30, H0, H1, 'Z', 'Taille', 'DFCDA2', joues=('Rempart', OCRE)); rampe_pierre(m, (28.45, H0, 13.4), (28.45, H1, 30.2)); boite(m, 27.75, 29.15, H0, H0 + 2.4, 12.4, 13.8, 'Taille', CREME, .14, sans='y', col='Slate')
    impacts(m, P, [(0, 12.6, 7.4, 1.5)])


def sol_rond(m, r, R, y0, y1, n=16, col='Slate'):
    """Volumes d'un sol en anneau, entre les rayons r et R."""
    l = R * sin(pi / n) / cos(pi / n)
    for i in range(n):
        with m.repere(ry=360 * i / n): m.bloc(r, R, y0, y1, -l, l, col)


# ------------------------------------------------------------------ rotonde (repère local : la cour est vers z+, le dehors vers z-)
def percer(m, x0, x1, z0, z1, r, y, mat, teinte, dessous=False, n=28):
    """Sol ou plafond rectangulaire percé d'un cercle au milieu."""
    a = np.unique(np.r_[2 * pi * np.arange(n) / n, [atan2(z, x) % (2 * pi) for x in (x0, x1) for z in (z0, z1)]]); C, S = np.cos(a), np.sin(a); k = len(a); e = np.minimum(np.abs(np.where(C > 0, x1, x0)) / np.maximum(np.abs(C), 1e-9), np.abs(np.where(S > 0, z1, z0)) / np.maximum(np.abs(S), 1e-9)); V = np.concatenate([np.stack([C * (r + (e - r) * q), np.full(k, y), S * (r + (e - r) * q)], 1) for q in (0, .4, 1)]); i = np.arange(k); j = (i + 1) % k
    m.ajouter(mat, V, np.tile(-Y if dessous else Y, (3 * k, 1)), np.concatenate([np.r_[np.stack([i + b, j + b, j + b + k], 1), np.stack([i + b, j + b + k, i + b + k], 1)] for b in (0, k)]), teinte=teinte)


def rotonde(m, s):
    """Poudrière monumentale : portique à colonnes, salle vide sur deux niveaux, coupole éventrée, dos soufflé par une explosion."""
    with m.repere((RC, 0, 0), ry=90):
        a, b, e, h1 = RA, RB, 1.8, H1; ia, ib = a - e, b - e; ex, inn = ('Rempart', CLAIR), ('Crepi', 'EFDDB6'); g = np.random.default_rng(71)
        # façade sur la cour
        bas = [Trou(-2.9, 2.9, RS - 1, RS + 9.4, 2.8), Trou(-9.4, -6., RS - 1, RS + 7.6, 1.6), Trou(6., 9.4, RS - 1, RS + 7.6, 1.6)]; haut = [Trou(-1.9, 1.9, h1, h1 + 6.6, .9), Trou(-9.2, -6.2, h1, h1 + 6., .8), Trou(6.2, 9.2, h1, h1 + 6., .8)]; vus = [Trou(t.u0, t.u1, RS, t.y1, t.arc) for t in bas]
        mur(m, 'x', -a, a, ib, b, RS - 1, h1, inn, ex, bas, tableau=('Taille', 'EADCC0')); mur(m, 'x', -a, a, ib, b, h1, H2, inn, ex, haut, tableau=('Taille', 'EADCC0'))
        for w, sg, L, ep in ((b, 1, 1., .35), (ib, -1, .8, .18)):
            with sur_mur(m, 'x', w, sg) as f: [encadrer(m, t, f, L * (.9 if t.y0 > 10 else 1), ep, teinte=BLANCHE, haut_bloc=1.7, graine=5) for t in vus + haut]
        with sur_mur(m, 'x', b, 1) as f: [balcon(m, f(t.u), h1, t.l + 2.6, 1.9, FER2) for t in haut]; [lanterne(m, f(u), RS + 6.6, .3, 1.2) for u in (-4.4, 4.4)]
        # portique
        zc, zf = 16.3, 17.9; yc = 22.4
        for x in (-10.4, -4.4, 4.4, 10.4): colonne(m, x, zc, RS, yc, 1.1)
        for x in (-10.4, 10.4): boite(m, x - .9, x + .9, RS, yc, b, b + .5, 'Taille', BLANCHE, .1, sans='yYz')
        boite(m, -a, a, H0 - 1, RS, b, zf, 'Rempart', 'DFCDA2', .1, sans='yz', col='Slate'); sol(m, -a, a, b, zf, RS, 'Rempart', 'F1E4C6', zs=(b + 1.4, zc)); boite(m, -a + .4, a - .4, H0 - .5, H0 + .5, zf - .05, zf + 2.2, 'Taille', 'DFCDA2', .1, sans='yz'); m.rampe(-a + .4, a - .4, H0, RS, zf, zf + 2.2, 'z')
        boite(m, -a, a, yc, yc + 1.1, b, zf - .3, 'Taille', BLANCHE, .1, sans='zY'); boite(m, -a, a, yc + 1.1, H2 - 1., b, zf - .1, 'Rempart', CLAIR, 0, sans='zyY'); m.bloc(-a, a, yc, H2, b, zf - .3); boite(m, -a - .5, a + .5, H2 - 1., H2 - .02, b, zf + .5, 'Taille', BLANCHE, .14, sans='z')
        with sur_mur(m, 'x', zf - .1, 1) as f: [boite(m, x - .34, x + .34, yc + 1.25, H2 - 1.05, 0, .2, 'Taille', 'E2D8C2', .06, sans='z') for x in np.linspace(-a + 1., a - 1., 13)]
        # fronton : la moitié droite est tombée
        P = [(-a, H2), (a, H2), (a, H2 + 1.1), (9.2, H2 + 1.5), (7.4, H2 + .9), (5.2, H2 + 2.3), (3.6, H2 + 2.), (2.3, H2 + 3.9), (1., H2 + 4.6), (.5, H2 + 6.1), (0, H2 + 6.2)]; prisme(m, P, zf - 1.5, zf - .2, 'Rempart', CLAIR, .14, dos=True, lisse=20); poutre(m, (-a - .5, H2 + .2, zf - .55), (.3, H2 + 6.6, zf - .55), 2., .7, 'Taille', BLANCHE, .12); m.bloc(-a, a, H2, H2 + 1.6, zf - 1.5, zf - .2)
        [m.bloc(x, x + 2, H2 + 1.6, H2 + 1.6 + 5. * (x + a + 1.) / a, zf - 1.5, zf - .2) for x in np.arange(-a + 2, 0, 2)]; [m.bloc(p, q, H2 + 1.6, H2 + h, zf - 1.5, zf - .2) for p, q, h in ((0, 1., 5.3), (1., 2.3, 4.2), (2.3, 3.6, 2.9))]; boite(m, a - 5.4, a + .5, H2, H2 + .55, zf - 1.7, zf + .5, 'Taille', BLANCHE, .12, sans='y')
        with sur_mur(m, 'x', zf - .2, 1) as f: medaillon(m, f(-2.6), H2 + 2.3, .02, 1.5, s)
        # murs de côté : porte vers le rempart, fenêtre
        cz = -.1; pt, fe = lambda sg: Trou(cz - 1.95, cz + 1.95, h1, h1 + 7.4, 1.95), lambda sg: Trou(-8.4, -6., h1 + 2., h1 + 5.8, 1.2)
        for sg in (-1, 1):
            w0, w1 = sorted((sg * ia, sg * a)); f0, f1 = (ex, inn) if sg < 0 else (inn, ex); mur(m, 'z', -b, b, w0, w1, H0 - 2, h1, f0, f1, col='Slate', bouts='ab'); mur(m, 'z', -b, b, w0, w1, h1, H2, f0, f1, [pt(sg), fe(sg)], bouts='ab', tableau=('Taille', 'EADCC0'))
            for w, d, L in ((sg * a, sg, .9), (sg * ia, -sg, .75)):
                with sur_mur(m, 'z', w, d) as f: encadrer(m, pt(sg), f, L, .25, teinte=BLANCHE, graine=6); encadrer(m, fe(sg), f, .55, .2, teinte=BLANCHE, haut_bloc=1.3, seuil=True, graine=7)
        # dos soufflé : grande brèche en bas, trou de fenêtre en haut
        L = [(-a, H2), (a, H2)]; br = Breche([(-5.2, RS - 1), (-5.2, RS + 1.2), (-4.4, RS + 1.3), (-4.4, RS + 4.6), (-3.2, RS + 4.7), (-3.2, RS + 7.2), (-1.4, RS + 7.3), (-1.4, RS + 8.6), (1.6, RS + 8.5), (1.6, RS + 7.4), (3.1, RS + 7.3), (3.1, RS + 5.6), (4.7, RS + 5.5), (4.7, RS + 2.1), (5.7, RS + 2.), (5.7, RS - 1)], RS - 1)
        hb = Breche([(-8.6, h1 + 1.4), (-8.6, h1 + 3.1), (-7.6, h1 + 3.2), (-7.6, h1 + 6.3), (-5.4, h1 + 6.4), (-5.4, h1 + 7.4), (-2.6, h1 + 7.3), (-2.6, h1 + 5.2), (-1.4, h1 + 5.1), (-1.4, h1 + 1.4)], h1 + 1.4); mur_casse(m, 'x', -b, -ib, RS - 1, [(-a, h1), (a, h1)], 'Rempart', CLAIR, [br], brut=True); mur_casse(m, 'x', -b, -ib, h1, [(-a, H2), (a, H2)], 'Rempart', CLAIR, [hb], brut=True); m.grille('Rempart', (5.7, RS - 1, -b), X * -10.9, Y * 1.02, 4, 1, -Z, teinte=OCRE)   # seuil de la brèche
        rempart(m, [(a, -b), (-a, -b)], -1.6, RS - 1, 1.2, cordon=False, pied=OCRE2, teinte=OCRE); [chaine(m, sx * a, sz * b, sx, sz, RS - 1 if sz < 0 else RS, H2 - 1.1, h=1.7, a=2.2, b=1.3, teinte=BLANCHE) for sx in (-1, 1) for sz in (-1, 1)]
        # sols, galerie autour du vide, plafond ouvert sur la coupole
        sol(m, -ia, ia, -b, b, RS, 'Rempart', 'E6D2A6', xs=(-ia + 1.5, ia - 1.5), zs=(-ib + 1.5, ib - 1.5, ib)); [sol(m, t.u0, t.u1, ib, b, h1, 'Rempart', PAVE) for t in haut]; [sol(m, *sorted((q * ia, q * a)), pt(q).u0, pt(q).u1, h1, 'Rempart', PAVE) for q in (-1, 1)]; m.bloc(-ia, ia, H0 - 1, RS, -b, b)
        vide = (-6., 6., -4.8, 4.8); sol(m, -ia, ia, -ib, ib, h1, 'Bois', 'D3AE7E', [vide], fil='x'); sol(m, -ia, ia, -ib, ib, h1 - 1.2, 'Crepi', 'E2CDA2', [vide], dessous=True); blocs_sol(m, -ia, ia, -ib, ib, h1 - 1.2, h1, [vide], 'WoodPlanks')
        x0, x1, z0, z1 = vide; [boite(m, *q, 'Bois', '8A603C', .08, col=None) for q in ((x0 - .3, x1 + .3, h1 - 1.5, h1 + .06, z0 - .3, z0), (x0 - .3, x1 + .3, h1 - 1.5, h1 + .06, z1, z1 + .3), (x0 - .3, x0, h1 - 1.5, h1 + .06, z0, z1), (x1, x1 + .3, h1 - 1.5, h1 + .06, z0, z1))]
        balustres(m, 'x', x0, x1, z1 + .5, h1, 2.2, BLANCHE); balustres(m, 'z', z0, z1, x0 - .5, h1, 2.2, BLANCHE); balustres(m, 'z', z0, z1, x1 + .5, h1, 2.2, BLANCHE); balustres(m, 'x', x0, -3.2, z0 - .5, h1, 2.2, BLANCHE)
        for x in (-6.6, 6.6): [colonne(m, x, z, RS, h1 - 1.2, .8, 'EADCC0', 12) for z in (-5.4, 5.4)]
        r = DOME - 1.4; percer(m, -ia, ia, -ib, ib, r, H2 - 1., 'Crepi', 'EAD6AC', True); tourner(m, [(r, H2 + .05), (r, H2 - 1.)], 'Taille', 'EADCC0', 28); sol(m, -a, a, -b, zf - 1.4, H2, 'Rempart', PAVE, [(-DOME + .6, DOME - .6, -DOME + .6, DOME - .6)], xs=(-a + 1.4, a - 1.4), zs=(-b + 1.4,)); percer(m, -DOME + .6, DOME - .6, -DOME + .6, DOME - .6, r, H2, 'Rempart', PAVE)
        blocs_sol(m, -a, a, -b, b, H2 - 1.1, H2, [(-r, r, -r, r)], 'Slate'); sol_rond(m, r, r * 1.42, H2 - 1.1, H2)
        # parapet de la terrasse, ouvert devant les escaliers
        for q, e in (([(a, .1), (a, -b), (-a, -b), (-a, .1)], [(1, 7.6, 1.6), (1, 17.4, 1.6)]), ([(a, zf - 1.5), (a, 5.7)], []), ([(-a, 5.7), (-a, zf - 1.5)], [])): parapet_fort(m, q, H2, 1.9, 1., embrasures=e)
        dome(m, s)
    patine(m, H0, .3, mats=('Rempart', 'Taille'))


def dome(m, s):
    """Tambour à huit fenêtres et coupole d'écailles ; un pan manque, du pied au sommet."""
    n, y0 = 48, H2; t = np.arange(n) * 7.5 + 3.75; cote = np.abs((t - 62 + 180) % 360 - 180)   # la crevasse regarde la cour, un peu de côté
    y = np.linspace(y0, y0 + HD, 5); g = np.random.default_rng(72); G = np.ones((4, n), bool); G[1:3] &= ~(((t + 22.5) % 45 > 14) & ((t + 22.5) % 45 < 31)); G &= cote > 27 + g.uniform(-5, 5, (4, 1)); coque(m, 0, 0, [(DOME, q) for q in y], [(DOME - 1.4, q) for q in y], G, 'Rempart', CLAIR, 'Crepi', 'E9D5AB')
    yc = y0 + HD; a0, a1 = 62 + 30, 62 + 330; tourner(m, [(DOME, yc - .5), (DOME + .55, yc - .25), (DOME + .55, yc + .3), (DOME + .1, yc + .5)], 'Taille', BLANCHE, 40, a0, a1); tourner(m, [(DOME + .12, H2), (DOME + .12, H2 + .7), (DOME, H2 + .85)], 'Taille', BLANCHE, 40, a0, a1)
    f = np.radians(np.linspace(0, 80, 9)); H = 7.4; E = [((DOME - .1) * cos(q), yc + .3 + H * sin(q)) for q in f]; I = [((DOME - 1.4) * cos(q), yc + .1 + (H - 1.1) * sin(q)) for q in f]; G = np.array([cote > (32 - 1.6 * j + g.uniform(-4, 4) if j < 6 else -1) for j in range(8)]); coque(m, 0, 0, E, I, G, 'Ecailles', BLANC, 'Crepi', '7FA9B8')
    y1 = yc + .3 + H * sin(f[-1]); tourner(m, [(1.5, y1 - .35), (1.75, y1), (1.75, y1 + .45), (1.2, y1 + .6)], 'Taille', BLANCHE, 14); tourner(m, [(1.15, y1 + .5), (1.15, y1 + 2.7)], 'Crepi', CLAIR, 8, lisse=20); tourner(m, [(0, y1 + .55), (1.7, y1 + .55)], 'Crepi', '7FA9B8', 14); tourner(m, [(1.15, y1 + 2.6), (1.5, y1 + 2.8), (1.5, y1 + 3.1)], 'Taille', BLANCHE, 14); q = np.radians(np.linspace(0, 85, 5)); tourner(m, [(1.4 * cos(v), y1 + 3.05 + 1.5 * sin(v)) for v in q], 'Lisse', s['tole'], 14, lisse=70); tuyau(m, [(0, y1 + 4.4, 0), (0, y1 + 7.2, 0)], .1, 'Metal', FER, 5); boule(m, 0, y1 + 5.2, 0, .36, 'Metal', 'E2B23A', 9, 6)
    m.cylindre(0, 0, 1.4, y1 - .3, y1 + 4.4, 'Slate'); m.cylindre(0, 0, .3, y1 + 4.4, y1 + 7.2, 'Metal')
    with m.repere((.2, y1 + 6.9, 0), ech=.75): drapeau(m, 0, 0, 0, s, 5.4, 3.4)


# ------------------------------------------------------------------ cour
def cour(m, s):
    """Dalles de la cour et des galeries, moitié sud. Rien d'autre : c'est la grande place de la map."""
    trous = [(-CX, RC + 17.9, 0, RA), (-RC - 17.9, CX, 0, RA)]; sol(m, -CX, CX, 0, CZ, H0 + .03, 'Rempart', COUR, trous, xs=(-CX + 7, CX - 7), zs=(CZ - 1.6,)); sol(m, -28, 28, CZ, 33.7, H0 + .03, 'Rempart', 'E2C594', [(-PD, PD, CZ, 33.7)], zs=(CZ + 1.3, 32.3)); m.bloc(-CX, CX, H0 - 1, H0 + .03, 0, 33.7, 'Cobblestone')
    patine(m, H0, .2, mats=('Rempart', 'Taille'))


def fort(s):
    r = []
    for nom, f in (('Porte', porte), ('Bastion', lambda m, s: (bastion(m, s), arcades(m, -1), arcades(m, 1), rempart_nord(m, s))), ('Ruine', ruine), ('Rotonde', rotonde), ('Cour', cour)): m = Modele(nom + s['nom']); f(m, s); r.append(m)
    for m in r[:3]: patine(m, H0, .45, mats=('Rempart', 'Taille'))
    return r


def rosace(): m = Modele('RosaceDuFort'); image_sol(m, 'rosace_fort', 0, H0 + .06, 0, 12.); return m   # l'emblème du fort, peint à plat au milieu de la cour
