"""Mise en scène de Fort-Fracas : objets, murets, rochers et bosquets de la campagne, bois de la crête, mer, îlots et ciel, limites.
La map doit rester claire et presque vide : un objet n'est là que pour s'abriter, monter quelque part ou se repérer. Rien au milieu de la
cour du fort, de la place ni des routes. Les lieux sont donnés avec les mesures du plan ; les objets, eux, gardent leur taille."""
from fort_campagne import *
import carte_decor          # il ajoute au catalogue les îlots, les nuages et les voiliers
import fort_regles as REGLES

ROUGE = dict(GueriteBleue='GueriteRouge', BarriereBleue='BarriereRouge', ParasolBleu='ParasolRouge', BarqueVerte='BarqueRouge', EtalFruits='EtalPoisson', BidonVert='BidonOrange', Olivier='Olivier2', GrandesFeuilles='GrandesFeuilles2', PoteauNord='PoteauNord2')   # variantes côté rouge
FIGURANTS = ('Mitrailleuse',)            # en plus de ceux de toutes les maps : le jeu les anime
def figurants(): return [('Mitrailleuse', (g * x, y + PIVOT, g * z), a + (0 if g > 0 else 180), 1) for x, z, y, a, *_ in REGLES.MITRAILLEUSES for g in (1, -1)]   # pour les photos
CATALOGUE['StandDeTir'] = lambda m: stand(m, 'retour_fort'); CATALOGUE['SacsBas'] = lambda m: sacs(m, 7, 2, 4.6, 165.)   # devant une mitrailleuse : le canon passe au-dessus


# ------------------------------------------------------------------ objets : moitié sud, tournée de 180° pour la moitié nord
def pres(quoi, *L):
    """Objets rangés près d'un bâtiment, écrits autour de sa place d'origine : ils le suivent. (objet, x, z, angle, hauteur du sol du bâtiment ; None : posé sur le terrain)"""
    return [(n, *ici(quoi, x, z)[:2], a + PLACES[quoi][3], None if y is None else y + PLACES[quoi][1]) for n, x, z, a, y in L]


LIEUX = [
    *pres('Camp', ('Jeep', 21.6, 93.4, 98, None), ('SacsArc', 24., 78.6, 204, None), ('CaissePoudre', -40.4, 90.6, 12, None), ('Lampadaire', -22.6, 92.2, 0, None), ('Lampadaire', 37.4, 92.2, 0, None),
          ('Jeep', -13.4, 103.2, 96, 0), ('CaissePoudre', 12.4, 101.6, -8, 0), ('BidonVert', 36.8, 107.2, 0, 0), ('BidonVert', 34.8, 107.4, 60, 0)),
    # le village : des bords vivants, un milieu vide
    *pres('Auberge', ('ParasolBleu', -20.6, 61.4, 20, None), ('TableCafe', -13.0, 61.8, 100, None)), *pres('Forge', ('Caisse', 10.4, 75.0, 6, 10)), *pres('Epicerie', ('CaisseMoyenne', 35.8, 84.2, 12, 10)),
    *pres('Village', ('Puits', -17.6, 154.4, 24, .08), ('OlivierPlace', 19.4, 153.6, 0, .08), ('OlivierPlace', -19.0, 182.2, 130, .08), ('EtalFruits', 21.4, 178.6, -90, .08)), ('PoteauNord', -7.4, 144.2, 0, None), ('PoteauPlage', 135.4, 114.6, 0, None),
    # le hameau et la plage
    *pres('Hameau', ('Caisse', 65.4, 82.0, 10, None), ('SacsArc', 79.6, 33.6, 20, None)), ('BarqueVerte', 160, 104, 24, None), ('BarqueRouge', 163, 130, -32, None), ('ParasolBleu', 143, 121, 20, None),
    ('EpaveAvion', 30, 84, 152, None),   # entre le village et le fort
    # le fort : la cour reste vide, on s'abrite sur les bords ; canons aux embrasures du bastion
    *pres('Fort', ('CaissePoudre', -25.0, 16.4, 6, 4), ('Tonneau', 25.9, 20.2, 0, 4), ('SacsBas', -49.4, 0, -90, 5), ('CaisseRations', -31.8, 8.9, 6, 5), ('Canon', -45.9, 33.0, -101.6, 16), ('Canon', -47.6, 40.4, 11.6, 16), ('CaisseRations', -14.4, 32.6, -14, 16)),
    # la ferme
    ('Puits', 91.4, 205.4, 40, None), ('Paille', 94.6, 193.4, 24, None), ('Paille', 99.8, 191.6, 100, None), ('Paille', 124.4, 211.6, 64, None)]

MURETS = [  # murets de pierres sèches, en lignes : au bord des chemins et des champs, le long des courbes de niveau, avec de larges passages ; le bout de chaque ligne est écroulé
    ((-2, 240), (-1, 229), (-3, 219)), ((31, 220), (31, 209), (36, 201)), ((-53, 216), (-47, 206), (-46, 196)), ((-58, 166), (-70, 168), (-80, 165)), ((-67, 151), (-77, 146), (-86, 137)), ((-126, 123), (-131, 113), (-133, 102)),   # autour du village
    ((-85, 60), (-89, 50), (-95, 41)), ((-80, 16), (-89, 13), (-99, 7)), ((-25, 106), (-36, 104), (-46, 99)), ((23, 103), (33, 107), (44, 107)), ((55.5, 89), (58, 78), (65, 69.5)), ((66, 151), (77, 151), (89, 148)),
    ((107, 104), (105, 94), (106, 83)), ((142, 68), (141, 57), (142, 47)), ((137, 176), (136, 165), (140, 154)), ((81, 220), (79, 210)), ((98, 232), (108, 231), (118.5, 227)), ((-132, 203), (-139, 194), (-149, 189.5)),
    ((11, 59), (21, 60), (31, 58)), ((-15, 64), (-25, 65), (-35, 64)), ((-61, 20), (-64.5, 30.5), (-64, 40)), ((177, 27), (179, 38), (175, 49)), ((-180, 19), (-176.5, 30), (-168.5, 38))]   # sur les pentes du fort et vers les falaises
ROCHERS = [(1, 47, 88, 0), (2, -57, 84, 50), (2, 73, 72, 130), (1, -107, 121, 200), (3, -143, 86, 20), (2, 72, 205, 80), (3, 151, 78, 10), (1, -70, 189, 120), (2, -108, 236, 40), (1, 118, 178, 0), (2, -127, 39, 0), (1, -165, 146, 70), (3, 178, 190, 140), (2, 8, 84, 220), (2, -178, 60, 90), (1, 184, 62, 300), (2, 81, 15, 60)]
ARBRES = [('Olivier', 63, 58, 0), ('Olivier2', 68, 55, 80), ('Cypres', 65.5, 52, 0), ('Pin', -50, 74, 0), ('Olivier', -47, 79, 120), ('Cypres', -110, 164, 0), ('Cypres', -113, 141, 0), ('Pin', 152, 32, 0), ('Pin', 157, 28, 90), ('PalmierHaut', 156, 90, 200), ('Palmier', 160, 140, 170), ('PalmierHaut', 163, 143, 40),
          ('Olivier', -148, 172, 0), ('Olivier2', -153, 169, 60), ('Cypres', 122, 199, 0), ('Cypres', 125, 203, 0), ('Pin', 38, 236, 0), ('Olivier', -88, 206, 30), ('Olivier2', -147, 62, 200), ('Olivier', -40, 114, 40), ('Pin', 170, 176, 20), ('Olivier', 92, 158, 0)]


def chaine_de_murets():
    """Les murets, bout à bout le long de leurs lignes."""
    r = []
    for P in MURETS:
        for k, (a, b) in enumerate(zip(P, P[1:])):
            a, b = np.array(a, float), np.array(b, float); L = hypot(*(b - a)); d = (b - a) / L; angle = float(np.degrees(atan2(-d[1], d[0]))); n = max(1, int((L + 1.5) // 9.9)); reste = L - n * 9.9
            r += [('Muret', *(a + d * (9.9 * i + 5)), angle, None) for i in range(n)] + ([('Muret2', *(a + d * (9.9 * n + 3.6)), angle, None)] if k == len(P) - 2 and reste > -4 else [])
    return r


POSES = LIEUX + chaine_de_murets() + [(f'GrosRocher{k}', x, z, a, None) for k, x, z, a in ROCHERS] + [(n, x, z, a, None) for n, x, z, a in ARBRES]
PIED_DES_OBJETS = dict(EpaveAvion=5., Jeep=2.5, SacsArc=3., BarqueVerte=2.5, BarqueRouge=2.5, GrosRocher1=5., GrosRocher2=4., GrosRocher3=6., Puits=2.7)   # rayon, en studs


def au_sol(n, x, z, a=0.):
    """Hauteur, en studs, où poser un objet sur le terrain : le plus bas de ce qu'il couvre, pour qu'aucun coin ne flotte."""
    if n.startswith('Muret'): u = np.linspace(-1, 1, 7) * (7.5 if n == 'Muret' else 5.5) / KX; h = hauteur(x + u * cos(radians(a)), z - u * sin(radians(a))) * KY; return round(float(h.min() + h.max()) / 2, 2)   # sa base descend sous terre : à mi-pente
    r = PIED_DES_OBJETS.get(n, 1.1) / KX; b = np.arange(8) * pi / 4; h = hauteur(x + r * np.cos(b), z + r * np.sin(b)) * KY; return round(float(min(h.min() + .12, hauteur(x, z) * KY)), 2)


def poses():
    """Toutes les poses des deux moitiés, en studs : (objet, x, y, z, angle)."""
    r = []
    for n, x, z, a, y in POSES: y = au_sol(n, x, z, a) if y is None else y * KY; x, z = grand(x, z); r += [(n, x, y, z, a), (ROUGE.get(n, n), -x, y, -z, a + 180)]
    for x, z, y, a, *_ in REGLES.MITRAILLEUSES: r += [('AffutMitrailleuse', x, y, z, a), ('AffutMitrailleuse', -x, y, -z, a + 180)]   # le pied ; la partie mobile est posée par le jeu
    x, z, y = MOYEU; return r + [('AilesMoulin', x, y, z, 90)] + poses_stand() + [('Tremplin', *q, 0) for x, z, y, *_ in REGLES.TREMPLINS for q in ((x, y, z), (-x, y, -z))]


# ------------------------------------------------------------------ les bois de la crête, la mer, les îlots, le ciel
def bois():
    """Pins, cyprès, oliviers et rochers de la crête qui ferme l'île derrière le camp, en studs : (objet, x, y, z, angle, échelle)."""
    g = np.random.default_rng(12); r, pris = [], []
    for i in range(1200):
        x, z = g.uniform(-178, 178), g.uniform(238, 299); h = hauteur(x, z)
        if z < pied_crete(x) + 5.5 or (abs(x) < 50 and z < 290) or h < 6 or hors_cote(x, z) > -5 or any(hypot(x - a, z - b) < 8.4 for a, b in pris): continue
        pris.append((x, z)); r.append((('Pin', 'Cypres', 'Olivier2', 'Pin', 'Buisson', 'Cypres')[len(r) % 6], x, h - .5, z, g.uniform(0, 360), g.uniform(.95, 1.4)))
        if len(r) > 62: break
    for x in (*np.arange(-190, -52, 14.), *np.arange(56, 184, 14.)): x = x + g.uniform(-4, 4); z = pied_crete(x) + g.uniform(1.4, 3.2); r.append((f'Rocher{int(g.integers(1, 4))}', x, hauteur(x, z) - 1.0, z, g.uniform(0, 360), g.uniform(.45, .85)))   # éboulis au pied
    return [(n, x * KX, y * KY, z * KZ, a, e * 1.3) for n, x, y, z, a, e in r]


def rivage(z, cote):
    """Où l'île finit, en x, à cette hauteur du plan ; cote : 1 à l'est, -1 à l'ouest."""
    x = np.arange(20., 211.) * cote; d = hors_cote(x, np.full_like(x, z)) if z >= 0 else hors_cote(-x, np.full_like(x, -z)); return float(x[np.argmax(d > 0)])


def large():
    """Rochers au pied des falaises, îlots, vieille cité, canon géant, bateaux et nuages, en studs : (objet, x, y, z, angle, échelle)."""
    g = np.random.default_rng(23); r = []
    for sg in (1, -1):
        for cote in (1, -1):
            for i, z in enumerate(np.cumsum(g.uniform(9, 30, 16))):
                if cote > 0 and PLAGE[0] - 6 < z < PLAGE[1] + 6: continue   # la plage reste libre
                r.append((f'Rocher{i % 3 + 1}', sg * (rivage(z, cote) + cote * g.uniform(3., 9.)), EAU - 1.3 + g.uniform(-.6, .4), sg * z, g.uniform(0, 360), g.uniform(.7, 2.1)))
        r += [('Rocher3', sg * 190, EAU - 1, sg * 78, 40, 1.6), ('Rocher1', sg * 188, EAU - 1.4, sg * 152, 150, 1.5), ('ArcheRocher', sg * 246, EAU + 2., -sg * 76, 70, 1.5), ('Rocher2', sg * 224, EAU - 1, -sg * 104, 210, 2.2), ('Rocher1', -sg * 196, EAU - 1, sg * 112, 20, 1.9)]
        for n, x, z, a, e in (('Ile3', 300, 128, 20, .8), ('Ile2', 430, 270, 120, 1.15), ('Ile1', 372, -214, 60, 1.), ('Ile3', -236, 330, 10, .95)): r.append((n, sg * x, 0, sg * z, a + (0 if sg > 0 else 180), e))
        for x, z, e in ((300, 128, .9), (311, 137, .8), (291, 115, .85)): r.append(('PalmierHaut', sg * x, 5.6, sg * z, g.uniform(0, 360), e))
    r += [('Cite', 420, -2, -300, 306, 1.35), ('Cite', -452, -2, 262, 118, 1.45), ('CanonGeant', 292, 2.2, 26, -100, 1.3), ('Ile3', 292, -3, 26, 0, .8), ('CanonGeant', -292, 2.2, -26, 80, 1.3), ('Ile3', -292, -3, -26, 180, .8)]
    for x, z in ((262, -150), (246, 206), (-270, 96), (-250, -190), (350, 60), (-368, -70), (90, 366), (-130, 372), (120, -372), (-70, -380)): r.append(('Voilier', x, EAU + .5, z, g.uniform(0, 360), g.uniform(1.1, 1.5)))
    for x, z in ((226, -46), (222, 96), (-226, 46), (-222, -96)): r.append(('BoueeMer', x, EAU + .3, z, 0, 1.))
    r += [('Dirigeable', 176, 138, -170, 60, 1.35), ('Avion', -150, 122, 110, 20, 1.4)]
    loin = lambda n: 1. if n in ('Voilier', 'BoueeMer', 'Dirigeable', 'Avion') else 1.35; r = [(n, x * KX, EAU + (y - EAU) * loin(n), z * KZ, a, e * loin(n)) for n, x, y, z, a, e in r]   # du plan à la taille du jeu ; les îlots grandissent depuis l'eau
    for i in range(16): a = 2 * pi * (i + g.uniform(-.25, .25)) / 16; d = g.uniform(700, 980); r.append((f'Nuage{i % 3 + 1}', d * cos(a), g.uniform(150, 330), d * sin(a), -np.degrees(a) + 90 + g.uniform(-20, 20), g.uniform(1.8, 2.9)))
    return r


def alentours(): b = bois(); return b + [(n, -x, y, -z, a + 180, e) for n, x, y, z, a, e in b] + large() + large_stand()


def limites():
    """Murs invisibles : le pied de la crête et le dessus des camps. Les balles les traversent."""
    m = Modele('Limites'); H = 120; x0, x1, z0, z1 = CAMP; P = [(-214, 227.6), *((-x, z) for x, z in PIED[::-1])], [*PIED, (214, 227.6)]
    for r in (0, 180):
        with m.repere(ry=r):
            [bloc_long(m, a, b, -8, H, 0, 1.4, plus=1.) for L in P for a, b in zip(L, L[1:])]; m.bloc(x0, x1, 12.2, H, z0 + .4, z0 + 2); [m.bloc(*sorted((s * 44.4, s * 46)), 12.2, H, z0, z1) for s in (-1, 1)]; m.bloc(x0, x1, 13., H, z0 + 21.8, z0 + 23.)
    return agrandir(m)


# ------------------------------------------------------------------ assemblage
BORD_DE_MER = (222, 342)       # pour les rendus : l'eau s'arrête là, sous l'île (demi-largeurs)
def deplacer(m, x, y, z, a):
    """Emmène un bâtiment, construit autour de sa place d'origine, là où fort_plan le met."""
    R, o = tourne(a), np.array([x, y, z], float); m.mat = {mat: [(P @ R.T + o, N @ R.T, U, C, T) for P, N, U, C, T in L] for mat, L in m.mat.items()}
    for q in m.col: q['c'], q['R'] = R @ np.asarray(q['c'], float) + o, R @ np.asarray(q['R'], float)
    return m


def batiments():
    """(modèle, angle) de tout ce qui n'est pas un accessoire. Le sol est le même pour les deux moitiés."""
    sols = [(m, a) for a in (0, 180) for m in les_sols()]
    with plan(): murs_ = [(m, a) for s, a in ((BLEUS, 0), (ROUGES, 180)) for m in (*fort(s), *village(s), *reperes(s), *campagne(s))] + [(m, 0) for m in (rosace(), *tours())]
    return sols + [(agrandir(deplacer(m, *place(m.nom))), a) for m, a in murs_]
