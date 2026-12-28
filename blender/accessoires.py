"""Ce que les modes de jeu, les objets et les pouvoirs montrent sur toutes les maps : mât d'une zone, drapeaux, colis largué et ce
qu'il contient, tourelle de l'Ingénieur. Bâti par objets.py ; posé et animé chez le joueur par jeu/client/Decor et jeu/client/Effets,
qui comptent sur les hauteurs écrites ici.

Repère du jeu, chaque objet à l'origine : posé au sol, sauf la hampe (son pied) et la tête de la tourelle (l'axe de son canon).
La matière « Lisse » d'une tourelle prend dans le jeu la couleur de son équipe : la laisser blanche."""
from carte_objets import *
from encre import Feuille
from affichage_outils import ancre, eclair, engrenage, etoile5

LAITON, PEINT, CUIR, CLAIR = 'EDB548', 'F6EEDB', '4A3326', 'C9D2D8'
OLIVE, OLIVE2, SANGLE, POCHOIR = 'A9B46C', '7C8A4E', 'EBA93A', 'F4E8C6'
SOMMET, ATTACHE = 12., 13.      # du mât ; du sol de la caisse au point d'où balance le parachute
CANON, BOUCHE = 2.9, 2.6        # hauteur de l'axe du canon, et de cet axe à la bouche (partage/Tourelles.luau)


def tour(n, a0=0.): return [a0 + 360 * k / n for k in range(n)]
def autour(r, a): return r * cos(radians(a)), r * sin(radians(a))


def bague(m, y, r, h=.2, saillie=.05, teinte=FER2, n=10): tourner(m, [(r, y - h / 2), (r + saillie, y - h * .3), (r + saillie, y + h * .3), (r, y + h / 2)], 'Metal', teinte, n, lisse=25)
def boulons_de(m, n, r, y, teinte=CLAIR, t=.07, h=.07, a0=0.): [rond(m, x, y, z, t, h, 'Metal', teinte, 6, .02) for x, z in (autour(r, a) for a in tour(n, a0))]


# ------------------------------------------------------------------ mâts et drapeaux
def mat(m):
    """Domination : le mât d'une zone. La toile y monte jusqu'à 11,4 studs."""
    tourner(m, [(2.3, 0), (2.3, .32), (2.16, .46), (1.7, .46)], 'Taille', PIERRE, 8, lisse=20); tourner(m, [(1.7, .46), (1.7, .8), (1.57, .93), (0, .93)], 'Taille', eclaircir(PIERRE, 1.03), 8, lisse=20)
    tourner(m, [(.74, .93), (.74, 1.04), (.66, 1.12), (.42, 1.16), (.34, 1.3), (.32, 2.), (.4, 2.05), (.4, 2.2), (.2, 2.26)], 'Metal', FER2, 14, lisse=32); boulons_de(m, 6, .56, 1.12)
    tourner(m, [(.2, 2.2), (.18, 7), (.155, SOMMET)], 'Metal', PEINT, 10, lisse=80); [bague(m, y, r) for y, r in ((4.7, .19), (8.3, .175))]
    tourner(m, [(.155, SOMMET - .06), (.3, SOMMET), (.3, SOMMET + .1), (.13, SOMMET + .18)], 'Metal', LAITON, 12, lisse=25); boule(m, 0, SOMMET + .44, 0, .31, 'Metal', LAITON, 14, 9)
    # la drisse : poulie en haut, deux brins, taquet et le mou lové dessus
    boite(m, -.44, -.1, 11.62, 11.74, -.07, .07, 'Metal', FER, 0); rond(m, -.36, 11.52, -.07, .17, .14, 'Metal', LAITON, 12, .03, axe='z', dessous=True)
    for x in (-.52, -.21): tuyau(m, [(x, 11.5, 0), (x * .96, 7, .02), (-.36, 2.95, 0)], .03, 'Lisse', CORDE, 4, bouts=False)
    boite(m, -.4, -.16, 2.72, 2.86, -.06, .06, 'Metal', FER, 0); boite(m, -.46, -.36, 2.44, 3.14, -.075, .075, 'Metal', FER, 0)
    for k, (h, l) in enumerate(((.42, .16), (.36, .2), (.3, .13))): tuyau(m, [(-.485 - .045 * k, 2.52 + h * sin(a), l * cos(a)) for a in np.linspace(0, 2 * pi, 11)[:-1]], .035, 'Lisse', eclaircir(CORDE, .92 + .05 * k), 4, boucle=True)


def socle(m):
    """Vol de drapeau : l'estrade d'un drapeau. La hampe s'y plante à 0,6 stud du sol."""
    tourner(m, [(2.4, 0), (2.4, .17), (2.28, .27), (1.95, .27)], 'Taille', PIERRE, 24, lisse=30); tourner(m, [(1.95, .27), (1.95, .42), (1.86, .5), (1.72, .5)], 'Taille', eclaircir(PIERRE, 1.03), 24, lisse=30)
    tourner(m, [(1.72, .5), (1.7, .54), (1.54, .54), (1.52, .5)], 'Metal', LAITON, 24, lisse=1); tourner(m, [(1.52, .5), (1.26, .5)], 'Taille', PIERRE, 24); tourner(m, [(1.26, .5), (1.26, .54), (1.2, .6), (0, .6)], 'Metal', FER2, 24, lisse=25)
    tourner(m, [(.5, .6), (.5, .7), (.42, .78), (.27, .84), (.24, 1.4), (.31, 1.45), (.31, 1.6), (.24, 1.65), (.14, 1.65), (.13, 1.3)], 'Metal', LAITON, 14, lisse=30); boulons_de(m, 8, .92, .6)
    for a in tour(4, 45):  # quatre taquets, pour les cordes
        with m.repere((0, 0, 0), ry=a): boite(m, -.16, .16, .27, .5, 2.0, 2.16, 'Metal', FER, .05); tuyau(m, [(-.24, .54, 2.08), (.24, .54, 2.08)], .07, 'Metal', FER, 6)


def hampe(m):
    """Le drapeau que l'on emporte, sans sa toile : celle-ci est tenue à 8,2 studs du pied."""
    tourner(m, [(.02, -.34), (.1, -.08), (.1, .4), (.14, .44), (.14, .56), (.1, .6)], 'Metal', LAITON, 10, lisse=30); tourner(m, [(.1, .58), (.1, 8.1)], 'Bois', '8A5632', 10, lisse=80)
    tourner(m, [(.1, 1.5), (.14, 1.54), (.14, 3.0), (.1, 3.04)], 'Lisse', CUIR, 10, lisse=30); [bague(m, 1.62 + .21 * k, .14, .12, .02, eclaircir(CUIR, 1.35)) for k in range(7)]
    for y in (4.4, 8.0): bague(m, y, .1, .22, .05, LAITON); tuyau(m, [(.13 + .09 * cos(a), y + .09 * sin(a), 0) for a in np.linspace(0, 2 * pi, 9)[:-1]], .025, 'Metal', LAITON, 4, boucle=True)
    tourner(m, [(.1, 8.1), (.17, 8.16), (.17, 8.26), (.09, 8.32), (.09, 8.4), (.2, 8.5), (.2, 8.58), (.06, 8.68)], 'Metal', LAITON, 10, lisse=30)
    for s in (-1, 1): prisme(m, [(0, 8.62), (.21, 8.92), (0, 9.5), (-.21, 8.92)], 0, s * .06, 'Metal', eclaircir(LAITON, 1.06), .045)


class Bandes(list):
    """Des pièces de la même matière, à garder séparées : la toile se plie entre elles."""
    def items(s): return list(s)
    def values(s): return [maille for _, maille in s]


NOMBRE, LARGEUR, HAUTEUR, RECOUVRE = 8, .8, 3.9, .06     # comme dans client/Decor/Toile.luau
CHAMP, CREME, FOND, OR = range(4)
ECU_BLEU = 'M0 -57 C9 -50 23 -47 39 -48 L42 -10 C42 20 25 40 0 55 C-25 40 -42 20 -42 -10 L-39 -48 C-23 -47 -9 -50 0 -57 Z'
ECU_ROUGE = [(-26, -54), (26, -54), (43, -36), (40, 16), (0, 55), (-40, 16), (-43, -36)]


def points(x, y, echelle=1.):
    """Une feuille faite de ces seuls points : les dessins de l'affichage s'y mesurent comme ailleurs."""
    g = Feuille.__new__(Feuille); g.l = g.h = 0; g.x, g.y = x / echelle, y / echelle; return g


def motif(equipe, x, y):
    """Ce que montre la toile à x studs du mât et y studs de son milieu : l'une des quatre couleurs."""
    t = .0295; X, Y = (x - 3.35) / t, -y / t; g = points(X, Y); r = np.full(x.shape, CHAMP); r[(np.abs(np.abs(y) - 1.68) < .065) | (np.abs(x - .34) < .065)] = CREME
    if equipe == 'Bleus': ecu, signe, eclat = g.chemin(ECU_BLEU), .9 * ancre(points(X, Y + 2, .9)), None
    elif equipe == 'Rouges': ecu, signe, eclat = g.poly(ECU_ROUGE), engrenage(g, 0, -5, 23, 8, .66, .27, .42), .74 * eclair(points(X, Y + 5, .74))
    else: ecu, signe, eclat = g.rond(0, 0, 46), etoile5(g, 0, 1, 34, .46, 2), None
    r[ecu < 5] = CREME; r[ecu < -1.5] = FOND; r[signe < 0] = CREME
    if eclat is not None: r[eclat < 3] = FOND; r[eclat < 0] = OR
    return r


def rangees(equipe, x0, x1, n=88):
    """Découpe une bande en trapèzes d'une seule couleur : (couleur, y bas, y haut, x en bas (2), x en haut (2))."""
    xs = np.linspace(x0, x1, 240); ys = np.linspace(-HAUTEUR / 2, HAUTEUR / 2, n + 1)
    def coupes(y): c = motif(equipe, xs, np.full(xs.shape, y)); k = np.flatnonzero(np.diff(c)); return tuple(c[np.r_[k, len(c) - 1]]), np.r_[x0, (xs[k] + xs[k + 1]) / 2, x1]
    bords = [coupes(y) for y in np.r_[ys[0] + 1e-3, ys[1:-1], ys[-1] - 1e-3]]; r = []
    for j in range(n):
        (sa, a), (sb, b) = bords[j], bords[j + 1]
        if sa != sb: sa, a = coupes((ys[j] + ys[j + 1]) / 2); b = a
        lignes = [(c, ys[j], ys[j + 1], a[i:i + 2], b[i:i + 2]) for i, c in enumerate(sa)]
        if r and [q[0] for q in r[-1]] == [q[0] for q in lignes] and all(np.ptp([*p[3], *p[4], *q[3], *q[4]], axis=0) is not None and np.allclose([p[3], p[4]], [q[3], q[4]], atol=2e-3) for p, q in zip(r[-1], lignes)): r[-1] = [(p[0], p[1], q[2], p[3], q[4]) for p, q in zip(r[-1], lignes)]
        else: r.append(lignes)
    return [q for l in r for q in l]


def toile(equipe, vif, fonce, creme='FFF4D6', or_='FFD23F'):
    """La toile d'un drapeau, en bandes debout : client/Decor/Toile.luau les fait onduler."""
    r = Bandes(); fond = lambda y: coul(vif) * (1 - .3 * (.5 - np.asarray(y) / HAUTEUR))[:, None]
    for i in range(NOMBRE):
        m = Modele(f'Bande{i}'); x0 = i * LARGEUR - RECOUVRE / 2
        for c, y0, y1, a, b in rangees(equipe, x0, x0 + LARGEUR + RECOUVRE):
            V = [(a[0], y0, 0), (a[1], y0, 0), (b[1], y1, 0), (b[0], y1, 0)]; teinte = fond([q[1] for q in V]) if c == CHAMP else {CREME: creme, FOND: fonce, OR: or_}[c]
            for s in (-1, 1): m.ajouter('Lisse', np.array(V) + (0, 0, s * .012), [(0, 0, s)] * 4, [(0, 1, 2), (0, 2, 3)], teinte=teinte)
        r += m.fondre().items()
    return r


# ------------------------------------------------------------------ le colis largué
def etoile(m, x, y, z, r, mat='Lisse', teinte=POCHOIR):
    """Une étoile au pochoir, sur une face tournée vers z+."""
    P = [(x + k * sin(a), y + k * cos(a)) for i in range(10) for k, a in ((r if i % 2 == 0 else r * .45, pi * i / 5),)][::-1]; prisme(m, P, z, z + .025, mat, teinte, 0, cotes=False)


def caisse_colis(m):
    """La caisse à objets : bois peint, coins d'acier, deux sangles."""
    c = 3.8; d, e, f = c / 2, .44, .15; boite(m, -d + f, d - f, .1, c - f, -d + f, d - f, 'Bois', OLIVE, .02, fil='x')
    for x in (-1, 1):
        for z in (-1, 1):
            boite(m, *sorted((x * d, x * (d - e))), 0, c, *sorted((z * d, z * (d - e))), 'Bois', OLIVE2, .07, fil='y')
            for y0, y1 in ((-.02, .62), (c - .6, c + .05)): boite(m, *sorted((x * (d + .05), x * (d - .6))), y0, y1, *sorted((z * (d + .05), z * (d - .6))), 'Metal', FER2, .07); [boite(m, *sorted((x * (d + .05), x * (d + .1))), (y0 + y1) / 2 - .07, (y0 + y1) / 2 + .07, *sorted((z * (d - .2), z * (d - .34))), 'Metal', CLAIR, 0)]
            tuyau(m, [(x * 1.55 + .15 * cos(a), c + .17 + .15 * sin(a), z * 1.55) for a in np.linspace(0, 2 * pi, 11)[:-1]], .045, 'Metal', CLAIR, 5, boucle=True)
    for k in range(4):
        with m.repere(ry=90 * k):
            for y in (0, c - e): boite(m, -d + e, d - e, y, y + e, d - e, d - .02, 'Bois', eclaircir(OLIVE2, 1.05), .06, sans='xX', fil='x')
            if k % 2 == 0: etoile(m, 0, c / 2 - .02, d - f, .66)
            else:
                poutre(m, (-d + e, e, d - .24), (d - e, c - e, d - .24), .2, e * .8, 'Bois', OLIVE2, .05, haut=(0, 0, 1)); tuyau(m, chainette((-.62, 2.75, d + .02), (.62, 2.75, d + .02), .42, 8) + [(0, 0, .16 * sin(pi * t)) for t in np.linspace(0, 1, 9)], .07, 'Lisse', CORDE, 6); [rond(m, x, 2.75, d - .1, .14, .2, 'Metal', FER, 8, .03, axe='z') for x in (-.62, .62)]
    for x in (-1.02, 1.02):  # sangles, par-dessus le cadre
        for a, b in (((x, 0, d + .02), (x, c + .02, d + .02)), ((x, 0, -d - .02), (x, c + .02, -d - .02))): poutre(m, a, b, .3, .07, 'Lisse', SANGLE, 0, haut=(0, 0, 1))
        poutre(m, (x, c + .03, -d - .05), (x, c + .03, d + .05), .3, .07, 'Lisse', SANGLE, 0); boite(m, x - .23, x + .23, c + .05, c + .16, .5, .98, 'Metal', FER, .03)
    boite(m, -.5, .5, c - .02, c + .03, -.5, .5, 'Lisse', POCHOIR, 0)


def parachute(m):
    """La voile au-dessus du colis, et ses suspentes : elle s'affaisse à part quand il touche le sol."""
    n, R = 12, 5.5; pas = 2 * pi / n; H = np.radians(np.linspace(-16, 84, 9)); noeud = np.array([0, 7.6, 0])
    def point(a, h, gonfle): r = R * cos(h) * (1 + .035 * gonfle); return r * cos(a), 13.3 + 3.5 * sin(h) + (.42 * gonfle * max(0, 1 - (h - H[0]) / .5) ** 2), r * sin(a)
    for k in range(n):
        u = np.linspace(0, 1, 5); V = np.array([[point((k + t) * pas, h, sin(pi * t)) for h in H] for t in u]); c = coul(('F1872F', 'FFF3D6')[k % 2]); clair = np.linspace(.84, 1.06, len(H))[None, :, None] * (1 - .1 * np.abs(2 * u - 1) ** 3)[:, None, None]
        nappe(m, V, 'Lisse', c * clair, envers=True); nappe(m, V * (.992, 1, .992) - (0, .03, 0), 'Lisse', c * clair * (.74, .70, .74))
        bas = V[0, 0]; tuyau(m, [bas, bas * .52 + noeud * .48, noeud], .03, 'Lisse', CORDE, 3, bouts=False); tuyau(m, [V[i, 0] for i in range(5)], .045, 'Lisse', 'C96A1E', 4, bouts=False)
    tourner(m, [(.62, 16.76), (.62, 16.84), (.4, 16.86)], 'Lisse', 'C96A1E', n, lisse=1); rond(m, 0, 7.45, 0, .2, .3, 'Metal', FER2, 10, .05, dessous=True)
    for x in (-1, 1):
        for z in (-1, 1): tuyau(m, [noeud - (0, .1, 0), (x * 1.55, 4.1, z * 1.55)], .05, 'Lisse', SANGLE, 4, bouts=False)


# ------------------------------------------------------------------ la tourelle de l'Ingénieur
def tourelle_pied(m):
    """Trois pattes, une colonne et la caisse de munitions."""
    for a in tour(3, 180):  # une patte derrière, deux devant
        with m.repere(ry=a):
            poutre(m, (0, 1.42, .2), (0, 1.12, 1.18), .4, .34, 'Metal', FER2, .07); poutre(m, (0, 1.12, 1.18), (0, .16, 1.62), .3, .28, 'Metal', FER, .06); rond(m, -.25, 1.12, 1.18, .23, .5, 'Metal', FER, 12, .05, axe='x', dessous=True); [rond(m, s * .25 - (.05 if s < 0 else 0), 1.12, 1.18, .1, .05, 'Metal', LAITON, 8, .01, axe='x', dessous=True) for s in (-1, 1)]
            poutre(m, (0, 1.58, .38), (0, 1.36, 1.05), .28, .06, 'Lisse', BLANC, 0); tuyau(m, [(0, .98, .4), (0, .52, 1.36)], .07, 'Metal', CLAIR, 7); tuyau(m, [(0, .98, .4), (0, .78, .82)], .11, 'Metal', FER, 8)
            rond(m, 0, 0, 1.68, .42, .13, 'Metal', FER, 12, .05); boite(m, -.13, .13, .1, .3, 1.5, 1.82, 'Metal', FER2, .05)
    tourner(m, [(.16, .72), (.4, .8), (.48, .94), (.48, 1.64), (.4, 1.76), (.31, 1.84), (.31, 2.18), (.52, 2.26), (.58, 2.32), (.58, 2.44), (.5, 2.5), (0, 2.5)], 'Metal', FER2, 16, lisse=32); tourner(m, [(.48, 1.02), (.505, 1.05), (.505, 1.27), (.48, 1.3)], 'Lisse', BLANC, 16, lisse=20); [bague(m, y, .31, .07, .035, CLAIR, 14) for y in (1.93, 2.02, 2.11)]
    boite(m, -.46, .46, 1.42, 2.06, .5, 1.16, 'Metal', OLIVE2, .07); boite(m, -.5, .5, 2.02, 2.16, .46, 1.2, 'Metal', OLIVE, .05); boite(m, -.47, .47, 1.62, 1.76, .49, 1.17, 'Metal', SANGLE, 0, sans='yY'); boite(m, -.1, .1, 1.94, 2.12, 1.14, 1.24, 'Metal', CLAIR, .03)
    tuyau(m, [(-.32, 1.9, .5), (-.44, 1.8, .3), (-.46, 2.0, .1), (-.4, 2.3, .06)], .055, 'Metal', 'D8483A', 6); tuyau(m, [(.32, 1.9, .5), (.44, 1.8, .3), (.46, 2.0, .1), (.4, 2.3, .06)], .055, 'Metal', SANGLE, 6)


def tourelle_tete(m):
    """Le corps, le canon et l'œil ; le canon pointe vers z-."""
    tourner(m, [(.36, -.42), (.4, -.36), (.4, -.28), (.2, -.26)], 'Metal', FER, 14, lisse=30)
    for s in (-1, 1): boite(m, *sorted((s * .5, s * .66)), -.4, .2, -.24, .36, 'Metal', FER, .05); rond(m, .66 if s > 0 else -.76, .02, .06, .17, .1, 'Metal', LAITON, 10, .03, axe='x', dessous=True)
    boite(m, -.6, .6, -.42, -.32, -.24, .36, 'Metal', FER, .03)
    with m.repere(ry=90):  # vu de côté : x vers l'avant
        corps = [(-1.0, -.2), (-.86, -.34), (.5, -.34), (.72, -.16), (.72, .24), (.42, .46), (-.62, .46), (-1.0, .24)]; plaque = [(-.78, -.1), (-.66, -.22), (.34, -.22), (.5, -.08), (.5, .16), (.28, .33), (-.5, .33), (-.78, .16)]
        for s in (-1, 1): prisme(m, corps, 0, s * .46, 'Metal', FER2, .08); prisme(m, plaque, s * .44, s * .52, 'Lisse', BLANC, .035)
    with m.repere(rx=-90):  # le canon : y vers l'avant
        tourner(m, [(.4, .66), (.4, .84), (.33, .9), (.25, .92), (.25, 1.98), (.31, 2.0), (.31, 2.1), (.18, 2.14), (.18, 2.2), (.29, 2.24), (.29, 2.52), (.22, BOUCHE), (.13, BOUCHE), (.12, 2.3), (0, 2.3)], 'Metal', FER, 14, lisse=30); [bague(m, y, .25, .11, .07, FER2, 14) for y in np.arange(1.04, 1.95, .17)]; bague(m, 2.38, .29, .1, .02, LAITON, 14)
    boite(m, -.27, .27, .42, .8, -.56, .1, 'Metal', FER, .07); boite(m, -.3, .3, .78, .85, -.68, .02, 'Metal', FER2, .03)
    with m.repere((0, .61, -.56), rx=-90): tourner(m, [(.2, 0), (.2, .09), (.15, .11), (.14, .05)], 'Metal', LAITON, 14, lisse=20); tourner(m, [(.145, .05), (.1, .1), (0, .125)], 'Lisse', BLANC, 14, lisse=80)
    rond(m, -1.16, -.02, .14, .44, .5, 'Metal', OLIVE2, 16, .07, axe='x', dessous=True); rond(m, -1.2, -.02, .14, .2, .06, 'Metal', SANGLE, 12, .02, axe='x', dessous=True); [rond(m, -1.19, -.02 + .32 * sin(a), .14 + .32 * cos(a), .045, .05, 'Metal', CLAIR, 6, .01, axe='x', dessous=True) for a in np.linspace(0, 2 * pi, 7)[:-1]]
    for x, y in ((-.9, .44), (-.78, .475), (-.66, .46), (-.55, .41), (-.46, .33)): rond(m, x, y, -.03, .057, .34, 'Metal', LAITON, 7, .02, axe='z', dessous=True)  # la bande de cartouches
    for y in (-.12, .02, .16): boite(m, -.32, .32, y - .035, y + .035, .98, 1.06, 'Metal', FER, 0)
    tuyau(m, [(.28, .44, .62), (.3, 1.2, .74)], .028, 'Metal', FER, 5); boule(m, .3, 1.24, .745, .075, 'Lisse', BLANC, 8, 6); rond(m, .28, .44, .62, .08, .1, 'Metal', FER2, 8, .02)


# ------------------------------------------------------------------ les objets des colis
def grenade(m):
    """Une seule matière : le jeu la lance d'une pièce. Haute de 1,3 stud ; le corps est centré sur l'origine."""
    a, h = np.linspace(0, 2 * pi, 41), np.linspace(-1, 1, 15); creux = lambda t, n: np.clip(np.abs(((t * n) % 1) - .5) * 2 - .62, 0, 1) / .38   # un sillon à chaque case
    r = .43 * np.sqrt(np.clip(1 - np.abs(h) ** 2.6, .02, 1))[None, :] * (1 - .13 * np.maximum(creux(a / (2 * pi), 8)[:, None], creux((h + 1) / 2 + .1, 4)[None, :])); V = np.stack([r * np.cos(a)[:, None], np.broadcast_to(h * .5, r.shape), r * np.sin(a)[:, None]], -1); fond = 1 - .28 * np.maximum(creux(a / (2 * pi), 8)[:, None], creux((h + 1) / 2 + .1, 4)[None, :])
    nappe(m, V, 'Metal', coul(OLIVE2) * fond[..., None], envers=True); tourner(m, [(.0, -.505), (.13, -.5)], 'Metal', OLIVE2, 10)
    tourner(m, [(.2, .4), (.2, .56), (.15, .6), (.15, .74), (.1, .78), (0, .78)], 'Metal', CLAIR, 12, lisse=25); bague(m, .5, .2, .07, .025, SANGLE, 12)
    for a, b in (((0, .76, 0), (.3, .72, 0)), ((.3, .72, 0), (.47, .36, 0)), ((.47, .36, 0), (.46, -.12, 0))): poutre(m, a, b, .17, .05, 'Metal', FER2, 0, haut=(0, 0, 1))
    tuyau(m, [(-.3 + .16 * cos(t), .68 + .16 * sin(t), .02) for t in np.linspace(0, 2 * pi, 15)[:-1]], .028, 'Metal', LAITON, 5, boucle=True); tuyau(m, [(-.16, .68, 0), (.2, .68, 0)], .025, 'Metal', LAITON, 5)


def jetpack(m):
    """Contre le dos de celui qui le porte : z = 0 touche le dos, z+ s'en éloigne."""
    boite(m, -.4, .4, -.62, .66, 0, .2, 'Metal', FER2, .06); boite(m, -.24, .24, -.42, .5, .16, .5, 'Metal', FER, .07)
    for s in (-1, 1):
        c = (s * .42, .42); tourner(m, [(.27, -1.12), (.29, -1.08), (.17, -.76), (.17, -.7), (.26, -.66), (.32, -.56), (.33, -.44), (.33, .52), (.29, .7), (.18, .83), (.07, .87), (.07, .95), (0, .95)], 'Metal', SANGLE, 16, lisse=42, c=c, teintes=[FER] * 5 + [SANGLE] * 5 + [CLAIR] * 2); tourner(m, [(.12, -.95), (.24, -1.11)], 'Metal', '2A2D38', 16, c=c, a0=360, a1=0)
        for y in (-.3, .36): tourner(m, [(.33, y - .07), (.36, y - .05), (.36, y + .05), (.33, y + .07)], 'Metal', FER2, 16, c=c, lisse=20)
        prisme_aile = [(0, -.5), (.34, -.74), (.34, -.5), (0, .02)]
        with m.repere((s * .72, 0, .42), miroir=s < 0): prisme(m, prisme_aile, -.03, .03, 'Metal', 'C94A35', .02, dos=True)
        tuyau(m, [(s * .42, .9, .42), (s * .3, 1.06, .42), (s * .1, .92, .4), (s * .08, .48, .36)], .045, 'Metal', 'C94A35', 6, bouts=False)
        poutre(m, (s * .3, .6, .02), (s * .33, .98, -.14), .16, .06, 'Lisse', CUIR, 0, haut=(0, 0, 1)); poutre(m, (s * .33, .98, -.14), (s * .33, 1.02, -.5), .16, .06, 'Lisse', CUIR, 0)
    rond(m, 0, .2, .49, .17, .06, 'Metal', LAITON, 14, .02, axe='z'); rond(m, 0, .2, .53, .135, .03, 'Lisse', 'FFF6E2', 14, .01, axe='z'); poutre(m, (-.07, .13, .565), (.05, .25, .565), .025, .012, 'Lisse', 'C94A35', 0, haut=(0, 0, 1)); boite(m, -.14, .14, -.3, -.06, .48, .54, 'Metal', FER2, .02)
    for y in (-.23, -.13): boite(m, -.1, .1, y - .025, y + .025, .53, .56, 'Metal', SANGLE, 0)


def botte(m):
    """La jambe qui frappe, vue de celui qui la lance : la semelle, à l'origine, regarde z- et les orteils pointent vers le haut."""
    cuir, cuir2, semelle = '75503A', '4E3527', '2C2B32'; n = 15; t = np.linspace(-pi / 2, 1.5 * pi, 2 * n + 1)
    with m.repere(rx=90):  # debout, les orteils vers z-
        # le pied : des coupes, du talon aux orteils (z, demi-largeur, bas, haut)
        coupes = [(.46, .12, .2, .5), (.42, .25, .16, .62), (.28, .32, .15, .8), (.05, .33, .15, .84), (-.2, .34, .15, .74), (-.45, .37, .15, .58), (-.7, .385, .15, .5), (-.92, .35, .15, .46), (-1.08, .24, .16, .4), (-1.14, .1, .2, .32)]
        def coupe(z, w, b, h): x = w * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .8; y = (b + h) / 2 + (h - b) / 2 * np.sign(np.sin(t)) * np.abs(np.sin(t)) ** .72; return np.stack([x, y, np.full(len(t), z)], 1)
        G = np.array([coupe(*c) for c in coupes]); teinte = np.array([[coul(cuir2 if z < -.72 else cuir)] * len(t) for z, *_ in coupes]); nappe(m, G, 'Lisse', teinte)
        tige = [(.36, .5), (.37, .7), (.355, .95), (.365, 1.25), (.4, 1.5), (.43, 1.56), (.43, 1.66), (.39, 1.7)]; tourner(m, tige, 'Lisse', cuir, 18, lisse=60, c=(0, .1), teintes=[cuir] * 4 + [cuir2] * 3)
        # la semelle et ses crampons
        P = [(.24 * cos(a) * 1.25, .3 + .24 * sin(a)) for a in np.radians(np.linspace(0, 180, 7))] + [(-.33, 0), (-.4, -.5), (-.4, -.8)] + [(.4 * cos(a), -.8 - .4 * sin(a)) for a in np.radians(np.linspace(150, 30, 7))] + [(.4, -.8), (.4, -.5), (.33, 0)]
        with m.repere(rx=90): prisme(m, [(x, z) for x, z in P], 0, -.2, 'Lisse', semelle, .03, dos=True)
        for z in (.36, .16, -.36, -.56, -.76, -.96): boite(m, -.27, .27, -.06, .02, z - .055, z + .055, 'Lisse', '3B3A44', .015, sans='Y')
        for k in range(6):  # les lacets, sur le cou-de-pied puis la tige
            y, z = ((.86 + .13 * (k - 2), -.275) if k >= 2 else (.66 + .1 * k, -.42 + .11 * k)); tuyau(m, [(-.17, y, z + .05), (0, y + .05, z - .03), (.17, y, z + .05)], .032, 'Lisse', CORDE, 5); [boule(m, s * .19, y, z + .06, .04, 'Lisse', LAITON, 6, 4) for s in (-1, 1)]
        # le bas du pantalon, bouffant au-dessus de la tige
        a, h = np.linspace(0, 2 * pi, 25), np.linspace(0, 1, 12); R = (.42 + .14 * np.sin(np.clip(h * 3.2, 0, pi / 2)) + .05 * h)[None, :] * (1 + .035 * np.sin(5 * a[:, None] + 9 * h[None, :]) * np.sin(pi * np.clip(h * 1.6, 0, 1))[None, :]); V = np.stack([R * np.cos(a)[:, None], np.broadcast_to(1.58 + 2.1 * h, R.shape), .1 + R * np.sin(a)[:, None]], -1); pli = 1 - .09 * (np.sin(5 * a[:, None] + 9 * h[None, :]) < -.45); nappe(m, V, 'Lisse', coul('8F8A5A') * pli[..., None], envers=True); tourner(m, [(.36, 1.62), (.44, 1.59)], 'Lisse', '6E6A44', 24, c=(0, .1))


MODELES = dict(Mat=mat, Socle=socle, Hampe=hampe, Caisse_Colis=caisse_colis, Parachute=parachute, Tourelle_Pied=tourelle_pied, Tourelle_Tete=tourelle_tete, Grenade=grenade, Jetpack=jetpack, Botte=botte)
TOILES = dict(Toile_Neutre=('', 'FBE9BF', 'C2A56E'), Toile_Bleus=('Bleus', '3C8BF0', '12327E'), Toile_Rouges=('Rouges', 'EE3F45', '78121F'))
