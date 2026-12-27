"""Le village entre le camp et le fort : auberge, forge, porche, épicerie, hameau du phare ; et le camp de départ. Chaque maison est bâtie
autour de sa place d'origine ; fort_plan dit où elle est vraiment.
Peu de maisons, mais grandes, avec de larges rues entre elles et des salles vides. Celles de la grande rue ont leur terrasse à la même
hauteur, HE, et un pont de bois les relie."""
from fort_fort import *

HE, EM = 10., 1.4                                  # hauteur des terrasses et des étages, épaisseur des murs
DEDANS = 'F3E3C4'
POSTE = dict(bois='A9764A', bois2='8A603C', toile='C9B98A')


# ------------------------------------------------------------------ pièces communes
def murs(m, s, q, y0, y1, trous, teinte, graine=0, socle=1.9, eclats=2, **k):
    """Les façades d'une maison où l'on entre : {côté: ouvertures}, encadrées dehors et dedans."""
    for c, L in trous.items():
        axe, w, sens, a, b = COTES[c](q); facade(m, axe, w, sens, EM, a, b, y0, y1, teinte, L, interieur=('Crepi', DEDANS), style=s, socle=0, graine=graine + ord(c), eclats=eclats, cadre=CADRE, **k)
        if socle and y0 < socle: bande(m, axe, w, sens, a, b, y0, socle, .24, 'Pierre', 'DDD0B6', [t for t in L if t.y0 < socle], marge=.95, b=.14)
        with sur_mur(m, axe, w, sens) as f: grilles(m, L, f)
        with sur_mur(m, axe, w - sens * EM, -sens) as f: [encadrer(m, t, f, .55, .14, haut_bloc=1.9, cle=False, graine=graine) for t in L if t.k.get('genre', 'arche') == 'arche']


def piece(m, x0, x1, z0, z1, y=.06, mat='Bois', teinte='DDB283', col='WoodPlanks'):
    """Sol d'une pièce du rez-de-chaussée."""
    sol(m, x0 + .1, x1 - .1, z0 + .1, z1 - .1, y, mat, teinte, xs=(x0 + EM, x1 - EM), zs=(z0 + EM, z1 - EM), chant=.4); m.bloc(x0 + .1, x1 - .1, y - 1, y, z0 + .1, z1 - .1, col)


def etage(m, x0, x1, z0, z1, trous=(), y=HE, dessus=('Dalles', 'F3E6CC'), poutres='x'):
    dalle(m, x0, x1, z0, z1, y, 1., dessus, ('Bois', 'C99A66'), trous, poutres, xs=(x0 + 1.7, x1 - 1.7), zs=(z0 + 1.7, z1 - 1.7))


def passerelle_bois(m, axe, a, b, c0, c1, y, graine=0, jambes=True):
    """Pont de planches entre deux bâtiments, de a à b le long de axe, large de c0 à c1."""
    g = np.random.default_rng(graine); L, w = b - a, (c1 - c0) / 2
    with m.repere(((c0 + c1) / 2, y, a) if axe == 'z' else (a, y, (c0 + c1) / 2), ry=0 if axe == 'z' else 90):
        n = max(3, round(L / .85)); [boite(m, -w - g.uniform(0, .3), w + g.uniform(0, .3), -.35, .02 + g.uniform(-.03, .03), L * i / n + .04, L * (i + 1) / n - .04, 'Bois', eclaircir('C08F5C', g.uniform(.88, 1.1)), .06, fil='x') for i in range(n)]
        [boite(m, q * (w - .8) - .35, q * (w - .8) + .35, -1.3, -.35, -.3, L + .3, 'Bois', '8A603C', .08, sans='zZ', fil='z') for q in (-1, 1)]; m.bloc(-w, w, -1., 0, 0, L, 'WoodPlanks'); [rambarde(m, [(q * (w - .1), 0, .25), (q * (w - .1), 0, L - .25)], 2.1, '9A6B45', 3.3, .15, 'Bois') for q in (-1, 1)]
        if jambes: [poutre(m, (q * (w - .8), -4.4, z), (q * (w - .8), -1., z + e * 3.2), .4, .5, 'Bois', '8A603C', .06) for q in (-1, 1) for z, e in ((0, 1), (L, -1))]


def escalier_dehors(m, x0, x1, z_haut, z_bas, teinte, s, cote=1, palier=3.):
    """Volée le long d'un mur : monte vers le nord jusqu'à un palier plein ; cote : 1 si le vide est à l'est, -1 à l'ouest."""
    escalier(m, x0, x1, z_haut, z_bas, 0, HE, 'z', 'Taille', 'EADAB6', joues=('Crepi', teinte)); z0 = z_haut - palier; xd = x1 if cote > 0 else x0; q = (x0, x1, z0, z_haut + .02)
    facade(m, 'z', xd, cote, .8, z0, z_haut, -1, HE, teinte, [Trou(z0 + .55, z_haut - .55, 0, 5.6, 1., genre='arche', plein=True, larg=.55)], col=None, socle=0, eclats=0); m.grille('Crepi', (xd - cote * .8, 0, z0), Z * palier, Y * 5.6, 1, 1, X * cote, teinte='C9B088'); facade(m, 'x', z0, -1, .8, x0, x1, -1, HE, teinte, [], col=None, socle=1.9, eclats=0); m.bloc(x0, x1, -1, HE, z0, z_haut)
    sol(m, *q, HE, 'Dalles', 'F3E6CC'); parapet(m, 'z', z0, z_haut, *sorted((xd, xd - cote * .8)), HE, 1.5, teinte, larg=.12, chapeau='F8EBCF'); parapet(m, 'x', *((x0, x1 - .8) if cote > 0 else (x0 + .8, x1)), z0, z0 + .8, HE, 1.5, teinte, larg=.12, chapeau='F8EBCF'); xr = xd - cote * .3; rambarde(m, [(xr, 0, z_bas - .3), (xr, HE, z_haut)], 2.1, FER2, 3.4)


def escalier_equerre(m, x0, x1, z0, z1, y, l):
    """Escalier de bois en équerre dans l'angle nord-ouest d'une pièce : il longe le mur nord, tourne sur un palier, puis le mur ouest."""
    c, joues = y / 2, ('Crepi', 'E6D3AE'); escalier(m, x0 + l, x1, z0, z0 + l, 0, c, 'x', 'Bois', 'D2A06A', joues=joues); boite(m, x0, x0 + l, 0, c - .3, z0, z0 + l, 'Crepi', 'E6D3AE', .05, sans='yY'); boite(m, x0, x0 + l + .1, c - .3, c, z0, z0 + l + .1, 'Bois', 'D2A06A', .06, sans='y'); m.bloc(x0, x0 + l, 0, c, z0, z0 + l)
    escalier(m, x0, x0 + l, z0 + l, z1, c, y, 'Z', 'Bois', 'D2A06A', joues=joues)


# ------------------------------------------------------------------ rue centrale : auberge et forge
def auberge(m, s):
    """Grande salle traversante, escalier intérieur, terrasse face au fort et chambre à balcon."""
    x0, x1, z0, z1 = AUBERGE; zm, T, c = 75., HE + 9.2, ENDUITS[1]; o = lambda u, y, l=3., h=4.: passage(u, l, h, y0=y, arc=1.2, larg=.62)
    murs(m, s, AUBERGE, -1, HE, dict(e=[passage(81, 6, 7.9), fen(70.4, 3., 3., 3.9, s=s, volets=None, grille=True)], s=[passage(-15.6, 5.6, 7.7), fen(-10.2, 2.7, 3., 3.9, s=s, fleurs='F2C23A'), fen(-21.6, 2.7, 3., 3.9, s=s, vitre='vitre3', volets=None, grille=True)], o=[passage(80.6, 5, 7.6), fen(71.4, 2.6, 3.2, 3.8, s=s, volets=None, grille=True)], n=[fen(u, 3.2, 2.7, 3.7, s=s, vitre=v) for u, v in ((-21.4, 'vitre1'), (-16, 'vitre3'), (-10.6, 'vitre2'))]), c, 1)
    haut = (x0, x1, zm, z1); murs(m, s, haut, HE, T, dict(n=[passage(-10.6, 4.2, 7.4, y0=HE), o(-19.6, HE + 2.2)], e=[passage(81, 3.6, 7.1, y0=HE, larg=.8), fen(77.4, HE + 2.2, 1.8, 3.6, s=s, volets=False)], s=[o(-20.4, HE + 2.2), o(-11.6, HE + 2.2)], o=[o(81, HE + 2.2), ]), c, 2, eclats=1)
    piece(m, *AUBERGE); etage(m, *AUBERGE, [(-21.6, -12.2, z0 + EM, 71.2)], poutres='z'); sol(m, x0 + EM, x1 - EM, zm + EM, z1 - EM, HE + .03, 'Bois', 'DDB283'); terrasse(m, x0, x1, z0, zm, HE, 1.5, c, trous=[('e', 71.5, 74.7)], sol_=None, sans='s')
    escalier(m, -21.6, -9.6, z0 + EM, 71.2, 0, HE, 'x', 'Bois', 'D2A06A', joues=('Crepi', 'E6C9A0')); rambarde(m, [(-21.6, HE, 71.3), (-12.1, HE, 71.3), (-12.1, HE, z0 + 1.)], 2.1, '9A6B45', 3.2, .14, 'Bois'); toit_plat(m, haut, T, c); sol(m, x0 + EM, x1 - EM, zm + EM, z1 - EM, T - .1, 'Bois', 'C99A66', dessous=True)
    for c_, y in (('e', HE), ('s', HE), ('o', HE), ('n', HE)): axe, w, sens, a, b = COTES[c_](AUBERGE); bande(m, axe, w, sens, a, b, y - .75, y + .05, .3, teinte=PIERRE, b=.1)
    with sur_mur(m, 'z', x1, 1) as f:
        balcon(m, f(81), HE, 6.4, 2.4, s['volets'], 'E8506A'); enseigne(m, 'auberge', f(72.8), 7.35, 6.6, .22, lampes=2); lanterne(m, f(85.4), 6.4, 0, 1.4); lanterne(m, f(76.6), 6.4, 0, 1.4)
    with sur_mur(m, 'x', z1, 1) as f: store(m, f(-15.6), 9.0, 7.6, 2.8, *s['store']); banniere(m, f(-16), HE + 8.2, 2.6, s, z=.3)
    with sur_mur(m, 'z', x0, -1) as f: lanterne(m, f(76.8), 7.2, 0, 1.4)
    [lustre(m, x, HE - 1.2, z, 1.3, s['volets']) for x, z in ((-18.6, 78.4), (-10.4, 78.4))]
    with m.repere((-14.6, .09, 78.4), rx=-90): image(m, 'tapis', -3.1, 3.1, -2.1, 2.1)


def pont_rue(m, s):
    """Pont de bois au-dessus de la grande rue. Rien ne pend dessous : du camp, on voit la porte du fort."""
    passerelle_bois(m, 'x', AUBERGE[1] + PLACES['Auberge'][0] - PLACES['Forge'][0], FORGE[0], 71.6, 74.6, HE, 63)


def forge(m, s):
    """Atelier ouvert sur la rue, foyer rouge, terrasse à cheminée."""
    x0, x1, z0, z1 = FORGE; c = ENDUITS[3]
    murs(m, s, FORGE, -1, HE, dict(o=[passage(65.2, 6.4, 7.9), passage(72.8, 6.4, 7.9)], n=[passage(14.6, 7.2, 7.9), fen(21.6, 3.2, 2.7, 3.7, s=s, volets=None, grille=True)], s=[passage(20.4, 5, 7.6), fen(11.6, 3., 3., 3.9, s=s, fleurs='F2C23A')], e=[fen(75.4, 3.6, 2., 3., s=s, volets=False)]), c, 3, eclats=2); piece(m, *FORGE, mat='Dalles', teinte='CDBB98', col='Slate'); etage(m, *FORGE, [(20.9, 23.7, 67.6, 70.6)], poutres='z')
    terrasse(m, *FORGE, HE, 1.5, c, trous=[('o', 71.5, 74.7), ('e', 61.2, 64.8)], sol_=None); escalier_dehors(m, x1, x1 + 3.7, 64.6, 76.6, c, s, 1, 3.7)
    for c_ in 'nsoe': axe, w, sens, a, b = COTES[c_](FORGE); bande(m, axe, w, sens, a, b, HE - .75, HE + .05, .3, teinte=PIERRE, b=.1)
    # foyer et cheminée
    a, b, d, e = 19.6, 23.6, 66.4, 71.8; boite(m, a, b, 0, 3., d, e, 'Pierre', 'D9A887', .18, sans='yX', col='Slate'); boite(m, a - .3, b, 3., 3.5, d - .3, e + .3, 'Taille', 'E9D3AE', .14, sans='X'); m.bloc(a, b, 3, 3.5, d, e)
    for z in (d + .5, e - .5): boite(m, a + .1, a + 1., 3.5, 6.4, z - .45, z + .45, 'Pierre', 'D9A887', .12, sans='yY')
    g = np.random.default_rng(64); [boule(m, a + 1.6 + g.uniform(-.9, 1.4), 3.6, (d + e) / 2 + g.uniform(-1.5, 1.5), g.uniform(.3, .55), 'Lisse', ('FF8A2E', 'FFC24A', 'E2502A', '4A3A38')[i % 4], 6, 4, .7) for i in range(26)]
    P = [(a - .2, 6.2), (b, 6.2), (b, HE), (a + 1.6, HE)]
    with m.repere((0, 0, d)): prisme(m, P, 0, e - d, 'Pierre', 'E2BE98', .12, dos=True)
    m.bloc(a + .4, b, 6.2, HE, d, e); y1 = HE + 8.6; boite(m, 20.6, 24., HE - 1, y1, 67.3, 70.9, 'Pierre', 'E2BE98', .2, sans='y', col='Slate'); boite(m, 20.2, 24.4, y1, y1 + .7, 66.9, 71.3, 'Taille', PIERRE, .16); [boite(m, 20.9 + q * 2., 21.7 + q * 2., y1 + .7, y1 + 1.9, 67.7, 70.5, 'Pierre', 'E2BE98', .1, sans='y') for q in (0, 1)]; boite(m, 20.4, 24.2, y1 + 1.9, y1 + 2.3, 67.1, 71.1, 'Taille', PIERRE, .12)
    with sur_mur(m, 'z', x0, -1) as f: enseigne(m, 'forge', f(69.0), 8.55, 5.4, .25, lampes=2); [lanterne(m, f(z), 6.2, 0, 1.4) for z in (69., 77.)]
    with sur_mur(m, 'x', z0, -1) as f: impact(m, f(9.0), 5.0, 1.1, 65)
    with sur_mur(m, 'x', z1, 1) as f: lanterne(m, f(16.8), 7., 0, 1.4)


# ------------------------------------------------------------------ porche et épicerie
def porche(m, s):
    """Maison à cheval sur un passage couvert ; à l'étage, une chambre et une terrasse."""
    x0, x1, z0, z1 = PORCHE; a, b = -45.6, -38.6; xm, T, c = -44.4, HE + 8.6, ENDUITS[2]; o = lambda u, y, l=3., h=4.: passage(u, l, h, y0=y, arc=1.2, larg=.62)
    murs(m, s, PORCHE, -1, HE, dict(s=[passage((a + b) / 2, b - a, 8.), Trou(-50.8, -47.2, 0, 7., 1.4, genre='porte', plein=True)], n=[passage((a + b) / 2, b - a, 8.), fen(-48.9, 3.2, 2.7, 3.7, s=s, volets=None, grille=True)], e=[passage(79.6, 5, 7.6), fen(84.6, 3., 2.4, 3.8, s=s, fleurs='F2C23A'), fen(74.6, 3., 2.4, 3.8, s=s)], o=[]), c, 4)
    t = passage(79.6, 5, 7.6)
    for x, sg, L in ((a, 1, []), (b, -1, [t])):   # murs du passage
        mur(m, 'z', z0 + EM, z1 - EM, *sorted((x, x - sg * 1.)), -1, HE - 1, *(((('Crepi', DEDANS), ('Crepi', 'F6E3BC')) if sg > 0 else (('Crepi', 'F6E3BC'), ('Crepi', DEDANS)))), L, tableau=('Taille', PIERRE))
        with sur_mur(m, 'z', x, sg) as f: [encadrer(m, q, f, .7, .16, haut_bloc=1.9, cle=False) for q in L]
    piece(m, *PORCHE, mat='Dalles', teinte='E6D6B4', col='Slate'); etage(m, *PORCHE, poutres='x'); haut = (xm, x1, z0, z1)
    murs(m, s, haut, HE, T, dict(o=[passage(83, 4.2, 7.3, y0=HE), o(75.6, HE + 2.2)], n=[o(-38.7, HE + 2.2, 4.)], s=[o(-38.7, HE + 2.2, 4.)], e=[o(79.6, HE + 2.2), fen(84.4, HE + 2.2, 2., 3.6, s=s), fen(74.8, HE + 2.2, 2., 3.6, s=s)]), c, 5); sol(m, xm + EM, x1 - EM, z0 + EM, z1 - EM, HE + .03, 'Bois', 'DDB283'); toit_plat(m, haut, T, c); sol(m, xm + EM, x1 - EM, z0 + EM, z1 - EM, T - .1, 'Bois', 'C99A66', dessous=True)
    terrasse(m, x0, xm, z0, z1, HE, 1.5, c, trous=[('o', 71.2, 74.8)], sol_=None, sans='e'); escalier_dehors(m, x0 - 3.6, x0, 75, 86.6, c, s, -1, 3.)
    for c_ in 'nsoe': axe, w, sens, p, q = COTES[c_](PORCHE); bande(m, axe, w, sens, p, q, HE - .75, HE + .05, .3, teinte=PIERRE, b=.1)
    with sur_mur(m, 'x', z1, 1) as f: [lanterne(m, f(u), 6.6, 0, 1.4) for u in (-46.4, -37.6)]; banniere(m, f(-35.3), HE + 7.6, 2.2, s, z=.3)
    with sur_mur(m, 'x', z0, -1) as f: lanterne(m, f(-37.4), 6.6, 0, 1.4)
    m.bloc(x0 + EM, a - 1, 0, HE - 1, z0 + EM, z1 - EM, 'Slate')


def epicerie(m, s):
    """Boutique ouverte au sud, stores rayés, toit-terrasse à coupole."""
    x0, x1, z0, z1 = EPICERIE; c = ENDUITS[0]
    murs(m, s, EPICERIE, -1, HE, dict(s=[passage(38.2, 5.8, 7.7), passage(46.6, 5.8, 7.7)], o=[passage(78.4, 5, 7.6), fen(84., 3., 2.6, 3.8, s=s, volets=None, grille=True), fen(72.8, 3., 2.4, 3.8, s=s, fleurs='E8506A')], n=[passage(45.6, 5, 7.6), fen(37.4, 3., 2.8, 3.8, s=s, fleurs='F2C23A')], e=[]), c, 6); piece(m, *EPICERIE, mat='Dalles', teinte='EADBB8', col='Slate'); etage(m, *EPICERIE, poutres='z')
    terrasse(m, *EPICERIE, HE, 1.5, c, trous=[('e', 69.6, 73.2)], sol_=None); escalier_dehors(m, x1, x1 + 3.6, 73.4, 85.4, c, s, 1, 3.6)
    for c_ in 'nsoe': axe, w, sens, p, q = COTES[c_](EPICERIE); bande(m, axe, w, sens, p, q, HE - .75, HE + .05, .3, teinte=PIERRE, b=.1)
    with sur_mur(m, 'x', z1, 1) as f:
        [store(m, f(u), 9.2, 7.4, 3., *s['store']) for u in (38.2, 46.6)]; enseigne(m, 'epicerie', f(42.4), HE + .35, 8.4, .1, lampes=2); lanterne(m, f(42.4), 6.4, 0, 1.4)
    with sur_mur(m, 'z', x0, -1) as f: lanterne(m, f(75.2), 6.6, 0, 1.4)
    with m.repere((38.4, 0, 75.4)): tourner(m, [(3., HE), (3., HE + 2.6)], 'Crepi', 'FBF3E0', 18); coupole(m, 0, HE + 2.6, 0, 3., teinte=ENDUITS[2], boule_='E2B23A'); m.cylindre(0, 0, 3., HE, HE + 4.4); m.cylindre(0, 0, 2., HE + 4.4, HE + 5.6)
    with sur_mur(m, 'z', x1 - EM, -1) as f:   # étagères garnies
        a, b = sorted((f(73.), f(84.4))); g = np.random.default_rng(73)
        for y in (2.6, 4.8, 7.):
            boite(m, a, b, y - .22, y, 0, 1.3, 'Bois', 'C98B52', .06, sans='z'); u = a + .5
            while u < b - .6: r = g.uniform(.3, .5); h = g.uniform(.8, 1.5); c1 = ('B5542F', '1F7A83', 'E2B23A', '7A3F5E', '5E8C4A', 'F0DDB0')[int(g.integers(6))]; tourner(m, [(r * .8, y), (r, y + h * .3), (r, y + h * .7), (r * .55, y + h * .85), (r * .6, y + h), (0, y + h)], 'Lisse', c1, 8, c=(u, .65)); u += 2 * r + g.uniform(.1, .5)
        m.bloc(a, b, 0, 7.6, 0, 1.2, 'Wood')


# ------------------------------------------------------------------ maisons fermées, hameau
def hameau(m, s):
    """Les maisons blanches au pied du phare ; celle du pêcheur est ouverte."""
    a, c, e = HAMEAU; logis(m, s, *a, 13., ENDUITS[0], graine=21, portes=[('e', 83.5)], poutres='ne', bas=1.); logis(m, s, *e, 10.6, ENDUITS[2], graine=24, portes=[('e', 28.5)], poutres='ns', bas=1.6)
    with m.repere(((e[0] + e[1]) / 2, 0, (e[2] + e[3]) / 2)): coupole(m, 0, 10.6, 0, 2.6, teinte=ENDUITS[0])
    x0, x1, z0, z1 = c; o = lambda u, y, l=3., h=4.: passage(u, l, h, y0=y, arc=1.2, larg=.62)   # maison du pêcheur
    murs(m, s, c, -2.4, HE, dict(o=[fen(53.4, 2.6, 2.6, 3.8, s=s), fen(47.8, 3., 1.9, 3.6, s=s, volets=None, grille=True)], n=[o(85, 2.6, 4.)], s=[passage(86.9, 4.6, 7.4), fen(81.9, 2.8, 2.4, 3.8, s=s, fleurs='E8506A')], e=[o(48.9, 5.8, 2.4, 2.8), passage(54., 4.4, 7.4)]), ENDUITS[0], 7); piece(m, *c, mat='Bois', teinte='CDB48C'); etage(m, *c, [(80.4, 83.5, 47.4, 56.6), (83.5, 87.4, 47.4, 50.5)], poutres='x'); terrasse(m, *c, HE, 1.5, ENDUITS[0], sol_=None)
    escalier_equerre(m, x0 + EM, x1 - EM, z0 + EM, z1 - EM, HE, 3.1)
    for c_ in 'nsoe': axe, w, sens, p, q = COTES[c_](c); bande(m, axe, w, sens, p, q, HE - .75, HE + .05, .3, teinte=PIERRE, b=.1)


# ------------------------------------------------------------------ camp de départ
def toile(m, x0, x1, z0, z1, h, c1, c2='F6E3BC', fleche=2.2, bandes=9, graine=0):
    """Grand auvent de toile rayée tendu sur des mâts : on se rassemble dessous."""
    n, k = bandes * 2, 8; u, v = np.linspace(0, 1, n + 1), np.linspace(0, 1, k + 1); U, W = np.meshgrid(u, v, indexing='ij'); H = h + fleche * (1 - np.abs(2 * W - 1) ** 1.6) - 1.0 * np.sin(pi * U) * .6 + .10 * np.sin(U * 21 + W * 5); X_, Z_ = x0 + (x1 - x0) * U, z0 + (z1 - z0) * W; V = np.stack([X_, H, Z_], -1)
    for i in range(bandes):
        c = c1 if i % 2 else c2
        for e in (False, True): nappe(m, V[2 * i:2 * i + 3] - (0, .04 * e, 0), 'Lisse', eclaircir(c, .74 if e else 1.), envers=e)
    for w, z in ((0, z0), (-1, z1)):   # festons
        for i in range(bandes): a = V[2 * i, w]; b = V[2 * i + 2, w]; q = np.linspace(0, pi, 6); P = np.r_[[a, b], [a + (b - a) * (.5 + .5 * cos(t)) - Y * (.25 + .75 * sin(t)) for t in q]]; [m.ajouter('Lisse', P, [(0, 0, sg)] * 8, [(0, 1, 2), *[(0, j, j + 1) for j in range(2, 7)]], teinte=eclaircir(c1 if i % 2 else c2, .96)) for sg in (1, -1)]
    for x in (x0, (x0 + x1) / 2, x1):
        for z, w in ((z0, 0), ((z0 + z1) / 2, k // 2), (z1, -1)):
            y = float(H[int(round((x - x0) / (x1 - x0) * n)), w])
            if z == (z0 + z1) / 2 and x == (x0 + x1) / 2: continue
            tourner(m, [(.42, 0), (.42, .5), (.24, .7), (.2, y), (.32, y + .1), (.32, y + .5), (0, y + .8)], 'Bois', 'B9824F', 8, c=(x, z)); m.cylindre(x, z, .4, 0, y, 'Wood')
    for x, sx in ((x0, -1), (x1, 1)): [tuyau(m, [(x, h - .3, z), (x + sx * 2.2, .1, z)], .07, 'Lisse', 'F6EBD2', 4) for z in (z0, z1)] if abs(x) < 38 else None


def baraque(m, x0, x1, zc, s, ouvert=1, r=4.9, h0=1.5, graine=0):
    """Baraquement de tôle verte en demi-cylindre, entre deux murs de pierre ; la porte donne sur la place (ouvert : 1 vers l'est, -1 vers l'ouest)."""
    l, d, hd = (x1 - x0) / 2, 2.3, 4.2; vert, vert2 = 'A9B47C', '7E8A5A'
    with m.repere(((x0 + x1) / 2, 0, zc), ry=90 * ouvert):
        a, w = np.linspace(0, pi, 17), np.linspace(-l + .5, l - .5, max(3, round(l / 2)) + 1); A, W = np.meshgrid(a, w, indexing='ij')
        for R, dedans, te in ((r, False, vert), (r - .2, True, vert2)): nappe(m, np.stack([R * np.cos(A), h0 + R * np.sin(A), W], -1), 'Tole', te, uv=np.stack([W / TUILE['Tole'], R * A / TUILE['Tole']], -1), envers=dedans)
        for z in np.linspace(-l + 5.5, l - 5.5, 2): tuyau(m, [((r + .06) * cos(t), h0 + (r + .06) * sin(t), z) for t in a], .13, 'Metal', '66724A', 5, bouts=False)
        for e in (-1, 1): boite(m, *sorted((e * (r - .25), e * (r + .35))), 0, h0, -l, l, 'Rempart', OCRE2, .14, sans='yzZ'); m.bloc(*sorted((e * (r - .4), e * (r + .35))), 0, h0, -l, l)
        R = r + .35; q = [(R * cos(t), h0 + R * sin(t)) for t in a]; arc = [(-d * cos(t), hd + 1.4 * sin(t)) for t in np.linspace(0, pi, 9)]
        prisme(m, [(d, 0), (R, 0), *q, (-R, 0), (-d, 0), *arc], l - .9, l, 'Rempart', CREME, .12, dos=True); prisme(m, [(-R, 0), (R, 0), *q], -l + .8, -l, 'Rempart', CREME, .12, dos=True)
        with m.repere((0, 0, l)): encadrer(m, Trou(-d, d, 0, hd + 1.4, 1.4), lambda u: u, .7, .28, teinte=GRISE, haut_bloc=1.4, graine=graine)
        for z, e in ((l, 1), (-l, -1)): tourner_arc(m, [((R + .05) * cos(t), h0 + (R + .05) * sin(t)) for t in a], z - e * .95, z + e * .12, .3, GRISE)
        # dedans : plancher, lampes, couchettes
        sol(m, -r + .3, r - .3, -l + .8, l - .1, .07, 'Bois', 'C9A06E', pas=5.); m.bloc(-r, r, -1, .07, -l, l, 'WoodPlanks'); [lustre(m, 0, h0 + r - .25, z, .5, '5A6B45') for z in (-5., 4.)]
        for z in (-8.2,):   # deux lits superposés, au fond
            for e in (-1, 1):
                x = e * 3.35
                for y in (1.1, 3.5): boite(m, x - .95, x + .95, y, y + .2, z - 1.9, z + 1.9, 'Bois', '8A603C', 0); boite(m, x - .85, x + .85, y + .2, y + .55, z - 1.8, z + 1.8, 'Lisse', s['sombre'] if y < 2 else '8C9A66', .12); boite(m, x - .7, x + .7, y + .55, y + .8, z - 1.7, z - .9, 'Lisse', 'F4EBD8', .1)
                [boite(m, x + p * .9 - .1, x + p * .9 + .1, 0, 4.5, z + k * 1.85 - .1, z + k * 1.85 + .1, 'Metal', FER2, 0) for p in (-1, 1) for k in (-1, 1)]; m.bloc(x - 1, x + 1, 0, 4.4, z - 1.95, z + 1.95, 'Wood')
        n = 8; c = pi * r / n + .15
        for i in range(n):
            t = pi * (i + .5) / n; u, v = np.array([cos(t), sin(t), 0]), np.array([-sin(t), cos(t), 0]); m.bloc_libre(u * (r - .15) + (0, h0, 0), (.5, c, 2 * l), np.stack([u, v, np.array([0, 0, 1.])], 1), 'DiamondPlate')
        for e in (-1, 1): m.bloc(*sorted((e * d, e * R)), 0, h0 + 2.6, l - .9, l); m.bloc(*sorted((e * d, e * 3.9)), h0 + 2.6, h0 + 3.6, l - .9, l)
        m.bloc(-3., 3., hd + 1.2, h0 + r + .2, l - .9, l); m.bloc(-R, R, 0, h0 + 2.6, -l, -l + .8); m.bloc(-3.9, 3.9, h0 + 2.6, h0 + r, -l, -l + .8)


def camp(m, s):
    """Le camp de départ : mur de pierre à trois portes, cour, auvents de toile, baraquement."""
    x0, x1, z0, z1 = BASE; H, zf = 12., 120.; portes = [Trou(u - 4.5, u + 4.5, -1, 9.8, 4.5) for u in (-30, 0, 30)]; vues = [passage(u, 9, 9.8) for u in (-30, 0, 30)]; c = s['murs'][0]
    mur(m, 'x', x0, x1, z0, z0 + 2, -1, H, ('Rempart', OCRE), ('Rempart', 'F0D6A6'), portes, bouts='ab', tableau=('Taille', 'E9D6AE'), dessus=('Paves', 'D3D8E2'))
    for w, sens in ((z0, -1), (z0 + 2, 1)):
        with sur_mur(m, 'x', w, sens) as f: [encadrer(m, t, f, 1.3, .45, haut_bloc=1.9, teinte=GRISE, graine=int(t.u) + 40) for t in vues]
        bande(m, 'x', w, sens, x0, x1, H - .9, H - .2, .4, teinte='EBD7AC')
    for a, b in ((-7.2, x0 + 1.4), (x1 - 1.4, 7.2)): parapet_fort(m, [(a, z0), (b, z0)], H, 2.4, 1.4, embrasures=[(0, u, 1.8) for u in np.arange(6., abs(b - a) - 3, 7.5)])
    talus_ = [(x0, -36.2), (-23.8, -6.2), (6.2, 23.8), (36.2, x1)]; [talus_nord(m, a, b, z0) for a, b in talus_]; [guerite(m, x, z0 + .4, H, 180, 1.9) for x in (x0 + .4, x1 - .4)]
    boite(m, -7.2, 7.2, H, H + 4.4, z0 + .3, z0 + 1.8, 'Rempart', CREME, .2, sans='y', col='Slate'); boite(m, -7.5, 7.5, H + 4.4, H + 5., z0, z0 + 2.1, 'Taille', PIERRE, .16)
    with sur_mur(m, 'x', z0 + .3, -1) as f: enseigne(m, 'camp_bleu' if s['nom'] == 'Bleus' else 'camp_rouge', 0, H + .9, 12., .05, lampes=3)
    with sur_mur(m, 'x', z0, -1) as f: [banniere(m, f(u), 10.9, 3.4, s, z=.55) for u in (-41, -15, 15, 41)]; [lanterne(m, f(u + q * 6.7), 8.6, 0, 1.5) for u in (-30, 0, 30) for q in (-1, 1)]; impact(m, f(-21), 6.4, 1.2, 91); impact(m, f(20), 4.6, 1.0, 92)
    with sur_mur(m, 'x', z0 + 2, 1) as f:
        for q in (-1, 1): banniere(m, q * 15, 10.9, 3.6, s, z=.5); [lanterne(m, q * u, 8.8, 0, 1.4) for u in (7.6, 22.4)]
    # cour
    sol(m, x0 + 1.6, x1 - 1.6, z0 + 2, zf, .03, 'Terre', 'EED9A8', xs=(-40, 40), zs=(102, 116), pas=4.); sol(m, x0 + 1.6, x1 - 1.6, z0 - .4, z0 + 2, .05, 'Dalles', 'E9DAB8', chant=.3); [sol(m, u - 4.6, u + 4.6, z0 + 2, 106.6, .06, 'Dalles', 'EFE0C2', chant=.1) for u in (-30, 0, 30)]; m.bloc(x0, x1, -2, .03, z0, z1 + 2, 'Sand'); image_sol(m, s['rosace'], 0, .085, 107.8, 11)
    for x, sens in ((x0, 1), (x1, -1)):
        w = x + sens * 1.6; mur(m, 'z', z0, z1, *sorted((x, w)), -1, H, ('Rempart', 'F0D6A6'), ('Rempart', 'F0D6A6')); bande(m, 'z', w, sens, z0 + 2, zf, H - .9, H - .2, .4, teinte='EBD7AC'); m.grille('Dalles', (min(x, w), H, z0), X * 1.6, Z * 25, 1, 6, Y, teinte='EFE0C2'); parapet_fort(m, [(x, z0 + 1.4), (x, zf)] if sens > 0 else [(x, zf), (x, z0 + 1.4)], H, 2.4, 1.4)
        with sur_mur(m, 'z', w, sens) as f:
            u = f(107.5); t = fermee(u, 5, 8.2, 2.5); encadrer(m, t, lambda v: v, .95, .34, graine=93); porte_bois(m, t, lambda v: v, s['porte'], prof=-.1); auvent(m, u, 9.4, 11, 3.4, s); medaillon(m, u, 10.6, .0, .8, s)
            if sens > 0:   # par ici, le stand de tir
                enseigne(m, 'stand', u, 6.75, 7.4, 4.0); [boite(m, u + q * 2.6 - .09, u + q * 2.6 + .09, 7.2, 7.5, 3.1, 3.95, 'Metal', FER, .03) for q in (-1, 1)]
                for q in (-1, 1):
                    with bien_rond(m, u + q * 5.2, 7.55): rond(m, 0, 0, 3.75, 1.12, .25, 'Bois', BOIS2, 22, .06, axe='z'); disque_image(m, 'cible', 0, 0, 4.02, 1.0, 22)
    # baraquement
    T = 13.; tr = [fermee(0, 6.4, 8.6, 3.2, teinte=s['porte'])] + [fen(u, 3.2, 3., 4.6, s=s, fleurs=k) for u, k in ((-36, 'E8506A'), (-25, None), (-12.4, 'F2C23A'), (12.4, 'E8506A'), (25, None), (36, 'F2C23A'))]; facade(m, 'x', zf, -1, 1.4, x0 + 1.6, x1 - 1.6, -.5, T, c, tr, style=s, eclats=3, graine=94, socle=2.2, col=None); m.bloc(x0, x1, -1, T + 2, zf, z1 + 2, 'Slate')
    bande(m, 'x', zf, -1, x0 + 1.6, x1 - 1.6, T - .8, T, .6); modillons(m, 'x', zf, -1, x0 + 2, x1 - 2, T - .8, .55, .9, .5, 2.4); P = np.array([(x0 + 1, T - .1, zf - 1.), (x1 - 1, T - .1, zf - 1.), (x1 - 1, T + 4.6, zf + 6), (x0 + 1, T + 4.6, zf + 6)]); pan(m, P, 'Tole', 'B9BE7E')
    q = np.linspace(0, pi, 11); F = [(-5.6, T - .4), (5.6, T - .4)] + [(4.8 * cos(a), T + 1.6 + 3.6 * sin(a)) for a in q]
    with m.repere((0, 0, zf + .6), ry=180): prisme(m, F, 0, 1.2, 'Crepi', c, .14, dos=True)
    with sur_mur(m, 'x', zf - .6, -1) as f: medaillon(m, 0, T + 2.3, .0, 2.0, s); [banniere(m, e * 6.9, T - 1.2, 2.8, s, z=-.2) for e in (-1, 1)]; [lanterne(m, e * 4.8, 7.4, -.5, 1.5) for e in (-1, 1)]
    tuyau(m, [(0, T + 5., zf + .2), (0, T + 14, zf + .2)], .16, 'Metal', 'F6EBD2', 6); drapeau(m, 0, T + 13.8, zf + .2, s)
    [baraque(m, *sorted((q * 17., q * 39.)), 114.2, s, -q, graine=i) for i, q in enumerate((-1, 1))]


def talus_nord(m, a, b, z, h=4.6, dep=1.1):
    """Pied en pente du mur du camp, côté village."""
    talus(m, 'x', a, b, z, -1, -1, h, dep, 'Rempart', OCRE2)


def village(s):
    r = []; s = malte(s)
    for nom, F in (('Auberge', (auberge,)), ('Forge', (forge, pont_rue)), ('Porche', (porche,)), ('Epicerie', (epicerie,)), ('Hameau', (hameau,)), ('Camp', (camp,))):
        m = Modele(nom + s['nom']); [f(m, s) for f in F]; patine(m, 0, .35, mats=('Pierre',)); r.append(m)
    return r
