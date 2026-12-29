"""Mise en scène de Mont-Boucan : abris, arbres et plantes de la moitié sud, jungle de la crête, mer, îlots et ciel, limites.
Comme sur les autres maps, un objet n'est là que pour s'abriter, monter quelque part ou se repérer ; les chemins, la place du village, le cratère et
la clairière restent libres. Les lieux sont donnés avec les mesures du plan ; les objets, eux, gardent leur taille."""
from boucan_objets import *
from boucan_volcan import volcan
from boucan_massif import massif, SEUIL
from boucan_ponts import pont, passerelle
from boucan_temple import temple
from boucan_village import village, QUAI, ETAGE
from boucan_epave import epave
from boucan_baobab import baobab
from boucan_camp import camp
from fort_reperes import PIVOT, stand, poses_stand, large_stand
import carte_decor          # il ajoute au catalogue les îlots, les nuages et les voiliers
import boucan_regles as REGLES

ROUGE = dict(BarqueVerte='BarqueRouge', EtalFruits='EtalPoisson', BidonVert='BidonOrange', Pirogue='Pirogue2')      # variantes côté rouge
FIGURANTS = ('Mitrailleuse',)            # en plus de ceux de toutes les maps : le jeu les anime
def figurants(): return [('Mitrailleuse', (g * x, y + PIVOT, g * z), a + (0 if g > 0 else 180), 1) for x, z, y, a, *_ in REGLES.MITRAILLEUSES for g in (1, -1)]   # pour les photos
CATALOGUE['StandDeTir'] = lambda m: stand(m, 'retour_fort'); CATALOGUE['SacsBas'] = lambda m: sacs(m, 7, 2, 4.6, 165.)   # devant une mitrailleuse : le canon passe au-dessus


# ------------------------------------------------------------------ objets : moitié sud, tournée de 180° pour la moitié nord
def pres(quoi, *L):
    """Objets rangés près d'un bâtiment, écrits autour de sa place d'origine : ils le suivent. (objet, x, z, angle, hauteur au-dessus du sol du bâtiment ; None : posé sur le terrain)"""
    return [(n, *ici(quoi, x, z)[:2], a + PLACES[quoi][3], None if y is None else y + PLACES[quoi][1]) for n, x, z, a, y in L]


LIEUX = [
    *pres('Camp', ('Jeep', 21.6, 92.6, 98, None), ('SacsArc', 24., 77.6, 204, None), ('CaissePoudre', -41., 91., 12, None), ('CaissePoudre', 12.4, 101.8, -8, 0), ('BidonVert', -39.6, 100.8, 0, 0), ('BidonVert', -37.8, 101.3, 60, 0), ('Tonneau', 39.4, 101., 0, 0)),
    *pres('Village', ('EtalFruits', 14.6, 30., -90, None), ('Tonneau', -13., -32.4, 0, None), ('Caisse', 24.6, 6.4, 14, None), ('CaissePoisson', -45., 1.6, 8, QUAI), ('Totem1', 9.4, -34.6, 180, None), ('Totem1', -9.6, 35.6, 0, None)),
    *pres('Temple', ('Totem2', 26.4, -22.4, 90, None), ('Totem2', 26.4, 22.4, 90, None)),
    *pres('Epave', ('CaisseMoyenne', 11.6, 6.4, 24, None), ('Caisse', 16.4, 9.8, -14, None)),
    *pres('Baobab', ('SacsArc', 20.4, -8.6, 20, None), ('Caisse', -9.4, 13.4, 10, None)),
    ('SacsBas', 129.2, 23., -90, PLATEAU), ('BarqueVerte', -156, 190, 30, None), ('Pirogue', 168, 184, -24, None), ('Pirogue', 163, 191, -48, None)]

ABRIS = [   # gros rochers et troncs couchés, au bord des chemins, là où le relief n'abrite pas
    ('RocherNoir1', -24, 214, 0), ('RocherNoir2', 34, 214, 40), ('TroncCouche', -28, 236, 100), ('RocherNoir1', -34, 176, 20), ('TroncCouche', 52, 176, 24), ('RocherNoir2', -50, 184, 80), ('RocherNoir1', 72, 188, 200),
    ('TroncCouche2', 74, 222, -40), ('TroncCouche2', -66, 214, 32), ('RocherNoir2', -40, 146, 60), ('TroncCouche', 4, 144, 8), ('RocherNoir1', 30, 142, 10), ('TroncCouche2', 66, 142, 80), ('RocherNoir1', 70, 112, 150), ('TroncCouche', -48, 104, 62),
    ('RocherNoir2', 10, 100, 90), ('RocherNoir1', -76, 112, 220), ('TroncCouche2', -106, 112, 90), ('RocherNoir1', -78, 78, 130), ('RocherNoir2', -76, 30, 0), ('RocherNoir1', -86, 4, 40), ('TroncCouche2', -108, 6, 70), ('RocherNoir2', 72, 24, 300), ('RocherNoir1', 78, 62, 60),
    ('TroncCouche', 104, 106, 58), ('RocherNoir2', 164, 170, 10), ('RocherNoir1', 100, 196, 90), ('TroncCouche2', 142, 200, 20), ('RocherNoir1', -150, 82, 170), ('RocherNoir2', -138, 128, 10), ('RocherNoir1', -122, 192, 40), ('RocherNoir2', -112, 214, 100), ('RocherNoir1', 158, 114, 200)]
HAUTS_ = [('TroncCouche2', 146, 24, 60, PLATEAU + .15), ('Cocotier2', 151, 21, 200, PLATEAU), ('Cocotier1', 155, 79, 20, PLATEAU), ('GrandesFeuilles3', 135, 45, 0, PLATEAU), ('GrandesFeuilles3', 152, 72, 80, PLATEAU), ('Fougere', 133, 75, 0, PLATEAU),
          *(('RocherNoir1', *rayon(a, 25.6), g, FOND) for a, g in ((14, 0),))]      # sur le massif ; dans le cratère

ARBRES = [
    ('Cocotier1', -154, 200, 10), ('Cocotier2', -159, 194, 150), ('Cocotier3', -150, 208, 250), ('Cocotier2', 172, 176, 320), ('Cocotier1', 176, 192, 60), ('Cocotier3', 171, 204, 200), ('Cocotier2', 164, 224, 100), ('Cocotier1', -148, 136, 180), ('Cocotier2', -143, 131, 80),
    ('Cocotier2', 88, 86, 240), ('Cocotier1', 84, 48, 300), ('Cocotier3', 104, 42, 40), ('Cocotier1', 112, 98, 10), ('Bananier', 90, 96, 0), ('Bananier', 110, 146, 60),
    ('ArbreJungle1', -148, 30, 0), ('ArbreJungle2', -152, 52, 90), ('ArbreJungle2', -98, 82, 40), ('ArbreJungle1', -152, 70, 200), ('ArbreJungle2', -70, 128, 30), ('ArbreJungle1', -58, 238, 100), ('ArbreJungle2', 58, 238, 10), ('ArbreJungle1', 58, 108, 300), ('ArbreJungle2', 48, 146, 50),
    ('ArbreJungle1', -118, 236, 0), ('ArbreJungle2', 122, 232, 70), ('ArbreJungle1', 150, 226, 140), ('Bananier', -62, 144, 20), ('Bananier', -46, 178, 100), ('Bananier', 42, 188, 200), ('ArbreJungle2', 24, 124, 0), ('ArbreJungle2', -30, 150, 120), ('Bananier', -92, 76, 40), ('Cocotier3', -166, 12, 0), ('ArbreJungle1', 106, 212, 60)]
PRES = dict(RocherNoir2=8., RocherNoir1=7.4)      # à quelle distance du milieu d'un rocher pousse une touffe
def au_pied(L):
    """Des plantes au pied des rochers, tantôt d'un côté, tantôt de l'autre : la pierre a l'air d'avoir toujours été là."""
    r = []
    for i, (n, x, z, a) in enumerate(L):
        d = PRES.get(n)
        if d: q = radians(a * 1.7 + 50 * i); r.append((('GrandesFeuilles3', 'Fougere', 'GrandesFeuilles3', 'Fougere2')[i % 4], round(x + d * cos(q), 1), round(z + d * sin(q), 1), 40 * i))
    return r
FEUILLES = au_pied(ABRIS) + [('GrandesFeuilles3', -138, 22, 0), ('GrandesFeuilles3', 92, 58, 10), ('Fougere2', 98, 84, 0), ('Fougere', 100, 90, 0), ('GrandesFeuilles3', -152, 60, 0), ('Fougere', -146, 34, 0), ('GrandesFeuilles3', 54, 104, 0), ('Fougere', 28, 121, 0), ('GrandesFeuilles3', -62, 234, 0)]

POSES = LIEUX + [(n, x, z, a, None) for n, x, z, a in ABRIS + ARBRES + FEUILLES] + HAUTS_
PIED_DES_OBJETS = dict(Jeep=2.5, SacsArc=3., BarqueVerte=2.5, BarqueRouge=2.5, Pirogue=1.6, Pirogue2=1.6, RocherNoir1=4., RocherNoir2=5., EtalFruits=2.5, EtalPoisson=2.5)   # rayon, en studs


def au_sol(n, x, z, a=0.):
    """Hauteur, en studs, où poser un objet sur le terrain : le plus bas de ce qu'il couvre, pour qu'aucun coin ne flotte."""
    if n.startswith('Tronc'): u = np.linspace(-1, 1, 7) * (6. if n == 'TroncCouche' else 4.4) / KX; h = hauteur(x + u * cos(radians(a)), z - u * sin(radians(a))) * KY; return round(float(h.min() + h.mean()) / 2 - .1, 2)
    r = PIED_DES_OBJETS.get(n, 1.1) / KX; b = np.arange(8) * pi / 4; h = hauteur(x + r * np.cos(b), z + r * np.sin(b)) * KY; return round(float(min(h.min() + .12, hauteur(x, z) * KY)), 2)


def poses():
    """Toutes les poses des deux moitiés, en studs : (objet, x, y, z, angle)."""
    r = []
    for n, x, z, a, y in POSES: y = au_sol(n, x, z, a) if y is None else y * KY; x, z = grand(x, z); r += [(n, x, y, z, a), (ROUGE.get(n, n), -x, y, -z, a + 180)]
    for x, z, y, a, *_ in REGLES.MITRAILLEUSES: r += [('AffutMitrailleuse', x, y, z, a), ('AffutMitrailleuse', -x, y, -z, a + 180)]   # le pied ; la partie mobile est posée par le jeu
    return r + poses_stand() + [('Tremplin', *q, 0) for x, z, y, *_ in REGLES.TREMPLINS for q in ((x, y, z), (-x, y, -z))]


# ------------------------------------------------------------------ l'herbe et les fleurs, sur le sol
FLEURS = 'F2557A', 'FFC93C', 'FFF6E2', 'F58A3C'
def verdir(m, n, x0, x1, z0, z1):
    """Touffes d'herbe là où c'est vert, fleurs vives par plaques."""
    g = np.random.default_rng(30 + n); x, z = g.uniform(x0, x1, 1150), g.uniform(z0, z1, 1150); r = np.hypot(x, z); libre = (r > 70) & (np.abs(x) < 200) & (z < pied_crete(x) - 1) & (z > -.5) & (hors_cote(x, z) < -4) & ~((x > 126) & (z < 126) & (z > 14)) & ~((np.abs(x + 122) < 22) & (np.abs(z - 50) < 32)); x, z = x[libre], z[libre]
    garde = (g.random(len(x)) < .85 * verdure(x, z) ** 1.6) & (aux_routes(x, z) > .5) & (normale(x, z)[:, 1] > .84) & (hauteur(x, z) > MER + 2.4); x, z = x[garde], z[garde]; f = brume(x, z, 24, 141) > .42
    brins(m, x[~f], z[~f], hauteur(x[~f], z[~f]), 50 + n, (.34, .7), (.6, 1.3), ('7FC13F', '96D04A', '6AAE38', 'B3DB62'), 5)
    for i, (a, b) in enumerate(zip(x[f], z[f])):
        y = float(hauteur(a, b)); c = FLEURS[int(abs(brume(np.array([a]), np.array([b]), 30, 143)[0]) * 11) % 4]
        for k in range(3): t = g.uniform(0, 6.28); q = g.uniform(.15, .75); h = g.uniform(.7, 1.15); p = np.array([a + q * cos(t), y, b + q * sin(t)]); feuille(m, p, (.1 * cos(t), h, .1 * sin(t)), 1, '6FAE3E', .1, .05, 1); boule(m, *(p + (0, h, 0)), .24, 'Lisse', c, 5, 3, .55, -50)
def les_sols(): return SOL.tuiles(verdir)


# ------------------------------------------------------------------ la jungle de la crête, la mer, les îlots, le ciel
def bois():
    """La jungle qui ferme l'île derrière le camp, en studs : (objet, x, y, z, angle, échelle)."""
    g = np.random.default_rng(12); r, pris = [], []; N = 'ArbreJungle1', 'ArbreJungle2', 'Bananier', 'ArbreJungle1', 'Buisson', 'ArbreJungle2', 'Cocotier1', 'ArbreJungle1'
    for i in range(1800):
        x, z = g.uniform(-186, 186), g.uniform(236, 299); h = hauteur(x, z)
        if z < pied_crete(x) + 5.5 or (abs(x) < 50 and z < 291) or h < 6 or hors_cote(x, z) > -5 or any(hypot(x - a, z - b) < 8. for a, b in pris): continue
        pris.append((x, z)); n = N[len(r) % 8]; r.append((n, x, h - .5, z, g.uniform(0, 360), g.uniform(.8, 1.12) * (1.3 if n in ('Buisson', 'Bananier') else 1.)))
        if len(r) > 76: break
    for x in (*np.arange(-190, -52, 13.), *np.arange(56, 184, 13.)): x = x + g.uniform(-4, 4); z = pied_crete(x) + g.uniform(1.6, 3.4); r.append((('RocherNoir1', 'GrandesFeuilles3', 'Buisson', 'RocherNoir2', 'Bananier')[len(r) % 5], x, hauteur(x, z) - .6, z, g.uniform(0, 360), g.uniform(.7, 1.)))   # au pied
    return [(n, x * KX, y * KY, z * KZ, a, e * 1.2) for n, x, y, z, a, e in r]


def rivage(z, cote):
    """Où l'île finit, en x, à cette hauteur du plan ; cote : 1 à l'est, -1 à l'ouest."""
    x = np.arange(20., 211.) * cote; d = hors_cote(x, np.full_like(x, z)); return float(x[np.argmax(d > 0)])


def piton(m, graine, r=26., h=62., lobes=3):
    """Piton de roche coiffé de jungle, comme il en sort de l'eau dans les mers chaudes."""
    g = np.random.default_rng(graine); B = [(g.uniform(-.55, .55) * r * (i > 0), g.uniform(-.55, .55) * r * (i > 0), r * (1 if i == 0 else g.uniform(.45, .7)), h * (1 if i == 0 else g.uniform(.4, .8))) for i in range(lobes)]
    def f(x, y, z):
        n = bruit3(x, y, z, 20, graine); d = 99.
        for a, b, q, t in B: k = np.clip(y / t, 0, 1); d = plus(d, np.maximum(np.hypot(x - a, z - b) - q * np.interp(k, (0, .08, .3, .7, .92, 1.), (.86, .82, 1., .86, .62, .3)), (y - t) * .8), 5.)
        return d + 3.2 * n + 1.2 * np.sin(y * .5 + 2 * n)
    def teinte(P, N): n = bruit3(*P.T, 15, graine + 3); t = np.clip(.5 + .6 * n, 0, 1)[:, None]; c = coul('8E8176') * (1 - t) + coul('BBAA95') * t; k = (doux((N[:, 1] - .1 + .3 * n) / .4) * .9)[:, None]; return c * (1 - k) + coul('69A53E') * (1 + .2 * n[:, None]) * k
    sculpter(m, f, (-r * 1.7, r * 1.7, -8., h * 1.12, -r * 1.7, r * 1.7), (4.4, 4.8), teinte, False, .5)
    for a, b, q, t in B:
        for i in range(int(3 + q / 5)): u, w = g.uniform(0, 6.28), g.uniform(0, .62) * q; boules(m, a + w * cos(u), t - 2 - .2 * w, b + w * sin(u), g.uniform(5, 8), VERTS_[int(g.integers(4))], 4, graine + i, .7, (1, .45, 1), (7, 4))
for k, q in enumerate(((3, 26., 62.), (8, 34., 46.), (15, 20., 78.))): CATALOGUE[f'IlePiton{k + 1}'] = lambda m, q=q: piton(m, *q)


def large():
    """Rochers au pied des falaises, pitons, îlots à cocotiers, voiliers et nuages, en studs : (objet, x, y, z, angle, échelle)."""
    g = np.random.default_rng(23); r = []; plage = lambda z, cote: 122 < z < 242 if cote > 0 else 118 < z < 212
    for sg in (1, -1):
        for cote in (1, -1):
            for i, z in enumerate(np.cumsum(g.uniform(9, 26, 18))):
                if z > 292 or plage(z, cote): continue
                r.append((f'RocherNoir{i % 2 + 1}', sg * (rivage(z, cote) + cote * g.uniform(3., 9.)), EAU - 1.6 + g.uniform(-.6, .4), sg * z, g.uniform(0, 360), g.uniform(.9, 2.3)))
        for n, x, z, a, e in (('IlePiton1', 330, 96, 20, 1.), ('IlePiton2', 392, 236, 120, 1.2), ('IlePiton3', 352, 128, 60, .9), ('IlePiton1', -310, 214, 200, 1.15), ('IlePiton3', -352, 190, 10, 1.), ('Ile3', 268, 262, 20, .8), ('Ile1', 470, -60, 60, 1.05)): r.append((n, sg * x, 0, sg * z, a + (0 if sg > 0 else 180), e))
        for x, z, e in ((268, 262, .9), (277, 270, .8), (259, 251, .85), (262, 268, .8)): r.append((('Cocotier1', 'Cocotier2', 'Cocotier3')[int(x) % 3], sg * x, 5.6, sg * z, g.uniform(0, 360), e))
    for x, z in ((250, -120), (238, 176), (-262, 84), (-250, -190), (350, 10), (-368, -70), (90, 366), (-130, 372), (120, -372), (-70, -380)): r.append(('Voilier', x, EAU + .5, z, g.uniform(0, 360), g.uniform(1.1, 1.5)))
    r += [('Avion', 180, 130, 60, 200, 1.4)]
    loin = lambda n: 1. if n in ('Voilier', 'Avion') or n.startswith('Rocher') else 1.35; r = [(n, x * KX, EAU + (y - EAU) * loin(n), z * KZ, a, e * loin(n)) for n, x, y, z, a, e in r]   # du plan à la taille du jeu ; les îlots grandissent depuis l'eau
    for i in range(16): a = 2 * pi * (i + g.uniform(-.25, .25)) / 16; d = g.uniform(700, 980); r.append((f'Nuage{i % 3 + 1}', d * cos(a), g.uniform(170, 340), d * sin(a), -np.degrees(a) + 90 + g.uniform(-20, 20), g.uniform(1.8, 2.9)))
    return r


def alentours(): b = bois(); return b + [(n, -x, y, -z, a + 180, e) for n, x, y, z, a, e in b] + large() + large_stand()


def limites():
    """Murs invisibles : le pied de la crête et le dessus des camps. Les balles les traversent."""
    m = Modele('Limites'); H = 120; x0, x1, z0, z1 = CAMP; P = [(-214, 230), *((-x, z) for x, z in PIED[::-1])], [*PIED, (214, 230)]
    for r in (0, 180):
        with m.repere(ry=r):
            [bloc_long(m, a, b, -8, H, 0, 1.4, plus=1.) for L in P for a, b in zip(L, L[1:])]; m.bloc(x0, x1, 12.2, H, z0 + .4, z0 + 2); [m.bloc(*sorted((s * 44.4, s * 46)), 12.2, H, z0, z1) for s in (-1, 1)]; m.bloc(x0, x1, 13., H, z0 + 21.8, z0 + 23.)
    return agrandir(m)


# ------------------------------------------------------------------ assemblage
BORD_DE_MER = (4, 4)        # pour les rendus : l'eau passe sous toute l'île (demi-largeurs)
def batiments():
    """(modèle, angle) de tout ce qui n'est pas un accessoire. Tout sert deux fois, tourné d'un demi-tour, sauf ce qui porte des couleurs d'équipe."""
    poser = lambda m: agrandir(deplacer(m, *place(m.nom)))
    with plan(): neutres = [poser(m) for m in (*volcan(), *massif(), pont(), passerelle(), temple(), epave(), baobab())]; equipes = [(poser(f(s)), a) for s, a in ((BLEUS, 0), (ROUGES, 180)) for f in (village, camp)]
    return [(m, a) for m in (*les_sols(), *neutres) for a in (0, 180)] + equipes
