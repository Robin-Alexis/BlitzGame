"""Les vrais bâtiments de Port-Boulon : l'entrepôt, la douane, la fonderie, les maisons du port de pêche, la vigie, et les ponts entre leurs toits.
On entre partout. Les toits-terrasses font un second étage de jeu : de plain-pied avec la ville haute, reliés entre eux et au rempart, au-dessus
de rues qui restent larges. Mesures du plan ; chaque bâtiment est écrit à sa vraie place, celle de port_plan."""
from port_objets import *

EM, EP = 1.6, 1.2                             # épaisseur des murs, des planchers
DEDANS, MARCHE_, ROUSSE, ROUSSE2 = 'F3E3C4', 'EFDCB4', 'E0A884', 'CF8F6C'      # murs vus de dedans, marches ; la pierre rousse de la fonderie
FACES = dict(n=lambda q: ('x', q[2], -1, q[0], q[1]), s=lambda q: ('x', q[3], 1, q[0], q[1]), o=lambda q: ('z', q[0], -1, q[2], q[3]), e=lambda q: ('z', q[1], 1, q[2], q[3]))   # un côté d'un rectangle : (axe, place, sens, début, fin)
milieu = lambda q: (q[0] + q[1]) / 2


# ------------------------------------------------------------------ ce dont un bâtiment est fait
def arcade(u, l=8., h=5.9): return passage(u, l, h, arc=2.6, larg=.85)
def porte_haute(u, y, l=4.4): return passage(u, l, 6., y0=y, arc=1.6, larg=.8)
def baie(u, y, l=3.6): return passage(u, l, 3.8, y0=y + 2.2, arc=1.2, larg=.62)     # fenêtre sans vitre : on tire au travers


def habiller(m, s, axe, w, sens, a, b, y, trous, bas=2.2, graine=0):
    """Un mur vu de dedans : l'encadrement de ses ouvertures, un bas de mur peint et sa moulure. w : sa face, du côté de la pièce ; a, b : d'un coin à l'autre."""
    with sur_mur(m, axe, w, sens) as f: [encadrer(m, t, f, .6 if t.k.get('genre') == 'arche' else .4, .24, haut_bloc=1.9, cle=False, graine=graine) for t in trous]
    lambris(m, [(axe, w, sens, a, b, trous)], bas, s['lambris'], y, .5)


def enceinte(m, s, q, y0, y1, trous, teinte, graine=0, socle=2.3, eclats=1, bas=2.2, **k):
    """Les murs d'un bâtiment où l'on entre, dehors et dedans. trous : {côté: ouvertures}."""
    for c, L in trous.items(): axe, w, sens, a, b = FACES[c](q); facade(m, axe, w, sens, EM, a, b, y0, y1, teinte, L, interieur=('Crepi', DEDANS), style=s, socle=socle, graine=graine + ord(c), eclats=eclats, **k); habiller(m, s, axe, w - sens * EM, -sens, a + EM, b - EM, y0, L, bas, graine)


def sol_dedans(m, q, mat='Dalles', teinte='E6D8C2', trous=()):
    x0, x1, z0, z1 = q; sol(m, x0 + SOUS, x1 - SOUS, z0 + SOUS, z1 - SOUS, 0, mat, teinte, trous=trous, xs=(x0 + EM, x1 - EM), zs=(z0 + EM, z1 - EM))


def plancher(m, q, y, trous=(), poutres='z'):
    """Le plafond d'une salle, qui est aussi le toit où l'on marche."""
    x0, x1, z0, z1 = q; dalle(m, x0 + .8, x1 - .8, z0 + .8, z1 - .8, y, EP, ('Dalles', 'F1E3C8'), ('Crepi', 'EFE0C4'), trous, poutres, xs=(x0 + 2.2, x1 - 2.2), zs=(z0 + 2.2, z1 - 2.2), bord=.8)


def piliers(m, q, y, places, r=1.15, teinte=PIERRE):
    """Des piliers qui portent les poutres d'un plancher : chacun est glissé sous la plus proche. places : (x, z)."""
    a, b = q[0] + .8, q[1] - .8; n = round((b - a) / 4.6)      # le même partage que dans dalle
    for x, z in places: pilier(m, a + (b - a) * (int((x - a) / (b - a) * n) + .5) / n, z, y - EP - .95, r, teinte)


def corniche(m, q, y, cotes='nsoe'):
    for c in cotes: axe, w, sens, a, b = FACES[c](q); bande(m, axe, w, sens, a, b, y - .7, y + .1, .5, retour=(.5, .5)); modillons(m, axe, w, sens, a + .5, b - .5, y - .7, .46, .7, .45, 2.3)


def angles(m, q, y0, y1): [chaine(m, q[i], q[2 + j], 2 * i - 1, 2 * j - 1, y0, y1, a=1.6, b=1.) for i in (0, 1) for j in (0, 1)]


def murets(m, q, y, teinte, trous={}, cotes='nsoe', mat='Crepi', e=1.1):
    """Les murets d'un toit-terrasse. trous : {côté: [(de, à)]}, là où l'on passe et là où une chambre fait déjà le mur."""
    x0, x1, z0, z1 = q; P = dict(n=('x', x0, x1, z0, z0 + e), s=('x', x0, x1, z1 - e, z1), o=('z', z0 + e, z1 - e, x0, x0 + e), e=('z', z0 + e, z1 - e, x1 - e, x1))
    for c in cotes: axe, a, b, w0, w1 = P[c]; parapet(m, axe, a, b, w0, w1, y, MURET, teinte, trous.get(c, ()), mat=mat)


def chambre(m, s, q, y, h, trous, teinte, graine, pente=4.4):
    """Une pièce posée sur un toit : ses murs, son plancher de bois, son toit de tuiles."""
    x0, x1, z0, z1 = q; enceinte(m, s, q, y, y + h, trous, teinte, graine, socle=0, eclats=0, bas=1.6); sol(m, x0 + EM, x1 - EM, z0 + EM, z1 - EM, y + .03, 'Bois', 'DDB283'); corniche(m, q, y + h); angles(m, q, y + .2, y + h - .7); toit_pavillon(m, *q, y + h, pente, 1.)


def pont(m, a, b, l, graine=0):
    """Pont de planches entre deux toits, droit ou en pente : a et b, le milieu de ses deux bouts ; l, sa largeur."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.linalg.norm(d); t = d / L; cote = unite(np.cross(Y, t)); haut = np.cross(t, cote); g = np.random.default_rng(graine); n = max(3, round(L / .95))
    for i in range(n): q = a + d * (i + .5) / n - haut * (.17 + g.uniform(0, .04)); w = cote * (l / 2 + g.uniform(0, .25)); poutre(m, q - w, q + w, L / n - .08, .34, 'Bois', eclaircir('C08F5C', g.uniform(.88, 1.1)), .05)
    for sg in (-1, 1):
        k = cote * sg * (l / 2 - .7); poutre(m, a + k - haut * .8, b + k - haut * .8, .6, .95, 'Bois', '8A603C', .08); k = cote * sg * (l / 2 - .1); rambarde(m, [a + k + t * .25, b + k - t * .25], GARDE, '9A6B45', 3.3, .15, 'Bois')
    m.bloc_libre((a + b) / 2 - haut * .64, (l, 1.28, L), np.stack([cote, haut, t], 1), 'WoodPlanks')      # poutres comprises : on ne les prend pas au visage en passant dessous


def chevalet(m, x, z, l, y):
    """Deux poteaux et leur traverse, sous le milieu d'un long pont qui va d'ouest en est."""
    [poutre(m, (x, 0, z + sg * (l / 2 + .4)), (x, y - .4, z + sg * (l / 2 - .5)), .8, .8, 'Bois', '8A603C', .08, col='Wood') for sg in (-1, 1)]; poutre(m, (x, y - 1.2, z - l / 2 - .3), (x, y - 1.2, z + l / 2 + .3), .7, .7, 'Bois', '8A603C', .08)


# ------------------------------------------------------------------ le quai : l'entrepôt et la douane
def entrepot(m, s):
    """L'entrepôt : une grande salle à quatre piliers, un escalier, un toit-terrasse et sa chambre haute, tournée vers la cale."""
    x0, x1, z0, z1 = ENTREPOT; H = HAUT; c, c2 = s['murs'][1], s['murs'][2]; xm, zm = -58., 74.; ex0, ex1, ez0, ez1 = x1 - EM - 4.4, x1 - EM, 74.5, 87.; trou = (ex0, ex1, 76.4, ez1)
    enceinte(m, s, ENTREPOT, 0, H, dict(n=[arcade(-67), arcade(-51)], s=[arcade(-59), fen(-69.6, 2.7, 3., 3.3, s=s, fleurs='E8506A')], o=[arcade(82), fen(67, 2.7, 3., 3.3, s=s, fleurs='F2C23A')], e=[arcade(67)]), c, 80)
    sol_dedans(m, ENTREPOT); plancher(m, ENTREPOT, H, [trou]); piliers(m, ENTREPOT, H, [(x, z) for x in (-66, -55) for z in (70, 82)])
    escalier(m, ex0, ex1, ez0, ez1, 0, H, 'Z', 'Taille', MARCHE_, joues=('Crepi', DEDANS)); rambarde(m, [(ex0 + .2, 0, ez0), (ex0 + .2, H, ez1)], GARDE, s['volets'], pas=4); rambarde(m, [(ex1, H, trou[2] - .15), (ex0 - .15, H, trou[2] - .15), (ex0 - .15, H, ez1 - .2)], GARDE, s['volets'])
    chambre(m, s, (x0, xm, z0, zm), H, 8.4, dict(n=[baie(-72.2, H), baie(-61.8, H)], o=[baie(67, H)], e=[porte_haute(67, H)], s=[porte_haute(-64, H)]), c2, 84)
    murets(m, ENTREPOT, H, c, dict(n=[(x0 - 1, xm), MITRAILLE], o=[(z0 - 1, zm), PONT_BASSIN], s=[PONT_OUEST])); corniche(m, ENTREPOT, H); angles(m, ENTREPOT, 2.3, H - .7)
    with sur_mur(m, 'x', z0, -1) as f: enseigne(m, 'caisse1', f(-67), H + 3., 4.8, .1, lampes=2); lanterne(m, f(-59), 6.4, 0, 1.3)
    with sur_mur(m, 'x', z1, 1) as f: [lanterne(m, f(u), 6.4, 0, 1.3) for u in (-64.6, -53.4)]
    [lustre(m, -60.5, H - EP, z, .8, s['volets']) for z in (66, 76, 86)]; x, z = milieu(PONT_OUEST), milieu(PONT_BASSIN)
    pont(m, (x, H, z1), (x, H, AILES[0][2]), PONT_OUEST[1] - PONT_OUEST[0], 81); pont(m, (x0, H, z), (SQUARES[0][1] - .3, H_BASSIN + .03, z), 5., 82)


def douane(m, s):
    """La douane : quatre galeries autour d'une cour, un chemin de ronde sur leur toit, une tourelle à l'angle du quai."""
    x0, x1, z0, z1 = DOUANE; a, b, d, e = COUR; H = HAUT; c, c2 = s['murs'][0], s['murs'][3]; F = lambda u, fl=None: fen(u, 2.7, 3., 3.3, s=s, fleurs=fl); ex0 = b - 4.6; k = dict(h=MURET, teinte=c)
    enceinte(m, s, DOUANE, 0, H, dict(n=[arcade(43), F(52, 'E8506A'), arcade(61)], s=[arcade(52.2), F(41), F(63.4, 'F2C23A')], o=[arcade(66, 7), arcade(76), arcade(86, 7)], e=[arcade(76), F(66), F(86)]), c, 90)
    sol_dedans(m, DOUANE, trous=[COUR]); sol(m, *COUR, 0, 'Paves', PAVE); plancher(m, DOUANE, H, [COUR]); [pilier(m, x, z, H - EP - .95) for x in (a - 1.5, (a + b) / 2, b + 1.5) for z in (d - 1.5, 76., e + 1.5) if (x, z) != ((a + b) / 2, 76.)]
    escalier(m, ex0, b, d + 1.5, e, 0, H, 'Z', 'Taille', MARCHE_, joues=('Crepi', c)); rambarde(m, [(ex0 + .2, 0, d + 1.5), (ex0 + .2, H, e)], GARDE, s['volets'], pas=4)
    parapet(m, 'x', a - 1.1, b, d - 1.1, d, H, **k); parapet(m, 'z', d, e, a - 1.1, a, H, **k); parapet(m, 'x', a - 1.1, ex0, e, e + 1.1, H, **k); parapet(m, 'z', d, e, b, b + 1.1, H, **k)      # autour de la cour
    chambre(m, s, (b, x1, z0, d), H, 8.6, dict(o=[porte_haute(64.5, H)], s=[porte_haute(65.5, H)], n=[baie(65.5, H)], e=[baie(64.5, H)]), c2, 94)      # la tourelle : le chemin de ronde la traverse
    murets(m, DOUANE, H, c, dict(n=[(b, x1 + 1)], e=[(z0 - 1, d), PONT_PELOUSE], s=[PONT_EST], o=[(71, 81)])); corniche(m, DOUANE, H); angles(m, DOUANE, 2.3, H - .7)
    with sur_mur(m, 'z', x0, -1) as f:      # le fronton et l'écusson du camp, au-dessus de la grande porte
        u = f(76); prisme(m, [(u + q, H + y) for q, y in ((-5, 0), (5, 0), (5, 2.5), (3.7, 2.5), (2.6, 4.), (-2.6, 4.), (-3.7, 2.5), (-5, 2.5))], -1.2, 0, 'Crepi', c, .12, dos=True); medaillon(m, u, H + 2.1, .02, 1.15, s); [lanterne(m, f(z), 6.4, 0, 1.2) for z in (70.75, 81.25)]
    m.bloc(x0, x0 + 1.2, H, H + 2.5, 71, 81, 'Slate'); m.bloc(x0, x0 + 1.2, H + 2.5, H + 4., 73.4, 78.6, 'Slate'); x, z = milieu(PONT_EST), milieu(PONT_PELOUSE)
    pont(m, (x, H, z1), (x, H, AILES[1][2]), PONT_EST[1] - PONT_EST[0], 91); pont(m, (x1, H, z), (FONDERIE[0], TOIT_FONDERIE, z), 5., 92); chevalet(m, (x1 + FONDERIE[0]) / 2, z, 5., (H + TOIT_FONDERIE) / 2)


# ------------------------------------------------------------------ le chantier : la fonderie
def fonderie(m, s):
    """La fonderie : une halle de pierre rousse, son four et sa haute cheminée. Son toit, un peu plus haut que les autres, mène au rempart."""
    x0, x1, z0, z1 = FONDERIE; H, h = TOIT_FONDERIE, H_BELVEDERE; A = lambda u: passage(u, 9., 7.6, arc=3.2); V = lambda u, y=3.2: Trou(u - 2.4, u + 2.4, y, y + 3.6, 1.2, genre='fenetre', plein=True, vitre='vitre4', barreaux=(2, 1), larg=.8)
    enceinte(m, s, FONDERIE, 0, H, dict(n=[V(109.6, 5.5), V(136, 5.5)], s=[A(113), V(122.6), A(132.2)], o=[A(85.4), V(70)], e=[A(72), V(88.4)]), ROUSSE, 100, eclats=0, mat='Pierre')
    sol_dedans(m, FONDERIE, 'Granit', 'D9CFC0'); plancher(m, FONDERIE, H); piliers(m, FONDERIE, H, [(x, z) for x in (114., 132.) for z in (75., 86.)], 1.3, 'E3BC9C')
    # le four et sa hotte, contre le mur du nord ; la cheminée au-dessus se voit de tout le port
    f0, f1 = z0 + EM, 69.2; boite(m, 118.6, 127.4, 0, 4.4, f0, f1, 'Pierre', ROUSSE2, .2, sans='yz', col='Slate'); boite(m, 118.1, 127.9, 4.4, 5., f0, f1 + .5, 'Taille', COPING, .14, sans='z', col='Slate'); boite(m, 120.4, 125.6, 5., H - EP, f0, 67.6, 'Pierre', ROUSSE2, .16, sans='yYz', col='Slate')
    with sur_mur(m, 'x', f1, 1) as f: encadrer(m, Trou(120.8, 125.2, .6, 3.5, 1.5), f, .7, .3); prisme(m, [(f(123) + 2.2 * cos(q), 2. + 1.5 * sin(q)) for q in np.linspace(0, pi, 9)] + [(f(123) - 2.2, .6), (f(123) + 2.2, .6)], -.1, .06, 'Lisse', 'FF9A3C', 0)
    tourner(m, [(2.9, H), (2.9, H + 1.6), (2.35, H + 2.1), (1.75, H + 15), (2.15, H + 15.5), (2.15, H + 16.6), (1.5, H + 16.6), (1.45, H + 15.8), (0, H + 15.8)], 'Pierre', n=18, lisse=30, teintes=[ROUSSE2, COPING, ROUSSE, COPING, ROUSSE2, COPING, '4A3A38', '2E2624'], c=(123., 66.)); m.cylindre(123., 66., 2.8, H, H + 16.4, 'Slate')
    # le lanterneau, au milieu du toit : on s'abrite derrière
    a, b, d, e = 118., 128., 77.6, 82.6
    for axe, w, sg, u, l in (('x', d, -1, (a + b) / 2, b - a), ('x', e, 1, (a + b) / 2, b - a), ('z', a, -1, (d + e) / 2, e - d), ('z', b, 1, (d + e) / 2, e - d)):
        with sur_mur(m, axe, w, sg) as f: image_verriere(m, f(u), H + .3, l, 2.2, FER2)
    toit_2pans(m, a, b, d, e, H + 2.7, 1.1, 'x', .4, .3, 'Tole', s['tole'], ('Metal', FER2)); m.bloc(a, b, H, H + 3.6, d, e, 'Metal')
    # du belvédère au toit : un escalier et son palier
    escalier(m, 117., 125., 57.6, z0, h, H, 'x', 'Taille', MARCHE_, joues=('Pierre', ROUSSE2)); boite(m, 112.6, 117., h, H, 57.6, z0, 'Pierre', ROUSSE2, .14, sans='yYZ', col='Slate'); sol(m, 112.6, 117., 57.6, z0, H, 'Dalles', 'F1E3C8')
    parapet(m, 'x', 112.6, 117., 57.6, 58.6, H, MURET, ROUSSE, mat='Pierre'); parapet(m, 'z', 58.6, z0, 112.6, 113.6, H, MURET, ROUSSE, mat='Pierre'); rambarde(m, [(125., h, 57.8), (117., H, 57.8)], GARDE, s['volets'], pas=4)
    murets(m, FONDERIE, H, ROUSSE, dict(n=[(113.6, 117.)], o=[PONT_PELOUSE], e=[PONT_REMPART]), mat='Pierre'); corniche(m, FONDERIE, H, 'soe'); angles(m, FONDERIE, 2.3, H - .7)
    with sur_mur(m, 'x', z1, 1) as f: enseigne(m, 'chantier', f(122.6), 7.95, 8., .15, lampes=2)
    z = milieu(PONT_REMPART); pont(m, (x1, H, z), (REMPART_[0], H, z), 5., 102)


# ------------------------------------------------------------------ le port de pêche : trois maisons que l'on traverse
def cloison(m, s, z, x0, x1, y1, trous):
    """Mur entre deux pièces."""
    mur(m, 'x', x0, x1, z - .5, z + .5, 0, y1, ('Crepi', DEDANS), ('Crepi', DEDANS), trous, tableau=('Taille', PIERRE)); [habiller(m, s, 'x', z + sg * .5, sg, x0, x1, 0, trous) for sg in (-1, 1)]


def maisons_du_port(m, s):
    """Trois maisons de pêcheurs collées, adossées à la ville haute : on les traverse d'un bout à l'autre, et leurs toits la prolongent."""
    x0, x1, z0, z1 = PECHEURS; H = HAUT; za, zb = 124., 135.; c = s['murs']; P = lambda u, l=4.8: passage(u, l, 5.6, arc=1.8, larg=.8); F = lambda u, fl=None: fen(u, 2.6, 2.4, 3.2, s=s, fleurs=fl)
    def mur_(axe, w, sens, a, b, d, e, teinte, L, graine, eclats=1): facade(m, axe, w, sens, EM, a, b, 0, H, teinte, L, interieur=('Crepi', DEDANS), style=s, graine=graine, eclats=eclats); habiller(m, s, axe, w - sens * EM, -sens, d, e, 0, L, graine=graine)      # d, e : les coins de la pièce
    for i, (a, b, d, e, t, L) in enumerate(((z0, za, z0 + EM, za - .5, c[1], [P(120.6), F(115.6, 'E8506A')]), (za, zb, za + .5, zb - .5, c[3], [P(131.4), F(126.8)]), (zb, z1, zb + .5, z1 - EM, c[2], [P(142.4), F(137.6, 'F2C23A')]))): mur_('z', x0, -1, a, b, d, e, t, L, 110 + i); habiller(m, s, 'z', x1 - EM, -1, d, e, 0, ())
    mur_('x', z0, -1, x0, x1, x0 + EM, x1 - EM, c[1], [P(-101), F(-92.6, 'F2C23A')], 114); mur_('x', z1, 1, x0, x1, x0 + EM, x1 - EM, c[2], [P(-93), F(-101.6)], 115); facade(m, 'z', x1, 1, EM, z0, z1, 0, H, c[0], (), interieur=('Crepi', DEDANS), style=s, graine=116, eclats=0)
    ex = (-103., -90.5, za + .5, za + 4.7); trou = (-101., ex[1], *ex[2:]); sol_dedans(m, PECHEURS, 'Dalles', 'EFC79F'); plancher(m, PECHEURS, H, [trou], 'x'); cloison(m, s, za, x0 + EM, x1 - EM, H - EP, [P(-87.8, 4.2)]); cloison(m, s, zb, x0 + EM, x1 - EM, H - EP, [P(-96, 5.)])
    escalier(m, *ex, 0, H, 'X', 'Bois', 'D2A06A', joues=('Crepi', DEDANS)); w = ex[3]; rambarde(m, [(ex[0], 0, w - .2), (ex[1], H, w - .2)], GARDE, s['volets'], pas=4); rambarde(m, [(ex[1] - .2, H, w + .15), (trou[0] - .15, H, w + .15), (trou[0] - .15, H, ex[2])], GARDE, s['volets']); rambarde(m, [(-95., H, za + .35), (ex[1] - .2, H, za + .35)], GARDE, s['volets'])
    chambre(m, s, (x0, -95., z0, za), H, 7.6, dict(o=[baie(118, H)], n=[baie(-101.5, H)], e=[porte_haute(118, H)], s=[]), c[1], 118, 4.); chambre(m, s, (x0, -96., zb, z1), H, 8.8, dict(o=[baie(140.5, H)], s=[baie(-102, H)], e=[porte_haute(140.5, H)], n=[porte_haute(-102, H)]), c[2], 122, 4.2)
    murets(m, PECHEURS, H, c[0], dict(n=[(x0 - 1, -95)], s=[(x0 - 1, -96)], o=[(z0 - 1, za), (zb, z1 + 1)]), 'nso'); parapet(m, 'z', z0 + 1.1, AILES[0][2], x1 - 1.1, x1, H, MURET, c[0]); corniche(m, PECHEURS, H, 'nso'); angles(m, PECHEURS, 2.3, H - .7)
    with sur_mur(m, 'z', x0, -1) as f: store(m, f(120.6), 7.2, 6.4, 2.4, *s['store']); store(m, f(142.4), 7.2, 6., 2.4, *s['store']); grimpante(m, f(134.4), 7.4, 3., 'E0559A', 3); [affiche(m, n, f(z), 3.4, .8, 0, .05) for n, z in (('no1', 123.5), ('no2', 128.4), ('no7', 139.4))]


def passerelles(m, s):
    """Les deux chemins de l'étage du hangar : un pont vers la ville haute, une passerelle en pente vers le boulodrome."""
    Y0 = 9.5; x, z, _ = ici('Hangar', HANGAR[0], milieu(PORTE_PONT)); l = PORTE_PONT[1] - PORTE_PONT[0]; a = RAMPE_EST[1]; pont(m, (a, HAUT, z), (x, Y0, z), l, 140); chevalet(m, (a + x) / 2, z, l, (HAUT + Y0) / 2)
    x, z, _ = ici('Hangar', milieu(PORTE_PASSERELLE), HANGAR[3]); pont(m, (x, Y0, z), (x, H_BOULODROME, BOULODROME[2] + 1.8), PORTE_PASSERELLE[1] - PORTE_PASSERELLE[0], 141)


def vigie(m, s):
    """Au bout de la promenade, une petite maison de guet : deux portes, deux fenêtres, vue sur le bassin et sur la cale. Un muret du côté de l'eau."""
    x0, x1, z0, z1 = VIGIE; h = H_PROMENADE; chambre(m, s, VIGIE, h, 7.8, dict(n=[porte_haute(-164, h)], e=[porte_haute(50, h)], s=[baie(-164, h)], o=[baie(50, h)]), s['murs'][3], 130, 4.6)
    murets(m, PROMENADE, h, PAREMENT, dict(o=[(z0, z1 + 1)], s=[(x0 - 1, x1)]), 'os', mat='Pierre')


# ------------------------------------------------------------------ assemblage
def quartiers(s):
    """Les bâtiments d'un camp."""
    def fait(nom, f): m = Modele(nom + s['nom']); f(m, s); return m
    return [fait('Entrepot', entrepot), fait('Douane', douane), fait('Fonderie', fonderie), fait('MaisonsDuPort', maisons_du_port), fait('Passerelles', passerelles), fait('Vigie', vigie)]
