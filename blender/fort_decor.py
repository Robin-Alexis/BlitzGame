"""Mise en scène de Fort-Fracas : accessoires, crête qui ferme l'île derrière les camps, mer, îlots et ciel, limites.
La map doit rester claire et presque vide : un objet n'est là que pour s'abriter, monter quelque part ou se repérer. Rien au milieu de la
cour du fort, rien au milieu des rues. Les lieux sont donnés avec les mesures du plan ; les objets, eux, gardent leur taille."""
from fort_objets import *
import carte_decor          # il ajoute au catalogue les îlots, les nuages et les voiliers
import fort_regles as REGLES

ROUGE = dict(GueriteBleue='GueriteRouge', BarriereBleue='BarriereRouge', ParasolBleu='ParasolRouge', BarqueVerte='BarqueRouge', EtalFruits='EtalPoisson', BidonVert='BidonOrange', Olivier='Olivier2', GrandesFeuilles='GrandesFeuilles2')   # variantes côté rouge
FIGURANTS = ('Mitrailleuse',)            # en plus de ceux de toutes les maps : le jeu les anime
def figurants(): return [('Mitrailleuse', (g * x, y + PIVOT, g * z), a + (0 if g > 0 else 180), 1) for x, z, y, a, *_ in REGLES.MITRAILLEUSES for g in (1, -1)]   # pour les photos
CATALOGUE['StandDeTir'] = lambda m: stand(m, 'retour_fort'); CATALOGUE['SacsBas'] = lambda m: sacs(m, 7, 2, 4.6, 165.)   # devant une mitrailleuse : le canon passe au-dessus

# (objet, x, z, angle, hauteur du sol ; None : posé sur le terrain) : moitié sud, tournée de 180° pour la moitié nord
POSES = [
    # rue du camp
    ('Jeep', 22.4, 92.0, 98, None), ('SacsArc', -19.6, 91.0, 184, None), ('CaissePoudre', -40.4, 90.6, 12, None), ('Lampadaire', -29.4, 88.2, 0, None), ('Lampadaire', 28.8, 85.6, 0, None),
    # village et pied du fort
    ('ParasolBleu', -20.6, 61.4, 20, None), ('TableCafe', -13.0, 61.8, 100, None), ('Olivier', -44.0, 62.0, 40, None), ('PalmierHaut', 44.0, 60.5, 0, None), ('Caisse', 29.8, 56.2, 14, None), ('SacsArc', -10.6, 50.2, 176, None), ('Canon', 21.4, 47.6, 178, None),
    # hameau et plage
    ('Caisse', 63.6, 68.4, 10, None), ('SacsArc', 79.6, 33.6, 20, None), ('Pin', 89.2, 26.8, 0, None), ('BarqueVerte', 98.4, 66.4, 24, None), ('BarqueRouge', 96.6, 33.4, -32, None), ('PalmierHaut', 95.6, 78.2, 200, None), ('Palmier', 97.2, 44.6, 170, None),
    # champs du moulin, bunker, chapelle
    ('Olivier', -92.6, 58.8, 0, None), ('Olivier2', -93.4, 31.0, 200, None), ('Olivier', -84.6, 27.2, 140, None), ('CaissePoudre', -64.0, 55.2, 42, None), ('Cypres', -65.4, 68.4, 0, None), ('Cypres', -65.2, 82.2, 0, None),
    # fort : la cour reste vide, on s'abrite sur les bords ; canons aux embrasures du bastion
    ('CaissePoudre', -25.0, 16.4, 6, 4), ('Tonneau', 25.9, 20.2, 0, 4), ('SacsBas', -49.4, 0, -90, 5), ('CaisseRations', -31.8, 8.9, 6, 5), ('Canon', -45.9, 33.0, -101.6, 16), ('Canon', -47.6, 40.4, 11.6, 16), ('CaisseRations', -14.4, 32.6, -14, 16),
    # toits en terrasse
    ('Caisse', 10.4, 75.0, 6, 10), ('CaisseMoyenne', 35.8, 84.2, 12, 10),
    # cour du camp
    ('Jeep', -13.4, 103.2, 96, 0), ('CaissePoudre', 12.4, 101.6, -8, 0), ('BidonVert', 36.8, 107.2, 0, 0), ('BidonVert', 34.8, 107.4, 60, 0)]


def au_sol(n, x, z):
    """Hauteur, en studs, où poser un objet sur le terrain : le plus bas de ce qu'il couvre, pour qu'aucun coin ne flotte."""
    r = {'Jeep': 2.5, 'SacsArc': 3., 'BarqueVerte': 2.5, 'BarqueRouge': 2.5}.get(n, 1.1) / KX; a = np.arange(8) * pi / 4; h = hauteur(x + r * np.cos(a), z + r * np.sin(a)) * KY; return round(float(min(h.min() + .12, hauteur(x, z) * KY)), 2)


def poses():
    """Toutes les poses des deux moitiés, en studs : (objet, x, y, z, angle)."""
    r = []
    for n, x, z, a, y in POSES: y = au_sol(n, x, z) if y is None else y * KY; x, z = grand(x, z); r += [(n, x, y, z, a), (ROUGE.get(n, n), -x, y, -z, a + 180)]
    for x, z, y, a, *_ in REGLES.MITRAILLEUSES: r += [('AffutMitrailleuse', x, y, z, a), ('AffutMitrailleuse', -x, y, -z, a + 180)]   # le pied ; la partie mobile est posée par le jeu
    x, z, y = MOYEU; return r + [('AilesMoulin', x, y, z, 90)] + poses_stand() + [('Tremplin', *q, 0) for x, z, y, *_ in REGLES.TREMPLINS for q in ((x, y, z), (-x, y, -z))]


# ------------------------------------------------------------------ crête : elle ferme l'île au sud et au nord, derrière les camps
def hauteur_crete(x, z):
    """Falaise au bord de la zone de jeu, sommet planté de pins, puis la mer. Derrière le camp, elle ne dépasse qu'au-dessus du toit."""
    x, z = np.asarray(x, float), np.asarray(z, float); base = hauteur(x, np.minimum(z, 99.)); a = np.abs(x); cote = doux((a - 47) / 5); d = z - 98.4 - 1.3 * brume(x, x * 0, 9, 31)
    flanc = 8.6 * doux(d / 5.5) + 9.5 * doux((d - 7) / 17) + 3.6 * brume(x, z, 13, 32) * doux(d / 9); dos = 12.5 + 13. * doux((z - 124.5) / 8.5) + 2.6 * brume(x, z, 11, 33) * doux((z - 127) / 5); h = base + dos * (1 - cote) + flanc * cote
    bout = doux((a - 90 - 3. * brume(z, z * 0, 11, 34)) / 13); fin = doux((z - 135.5 - 2.5 * brume(x, x * 0, 12, 35)) / 11); return h * (1 - bout) * (1 - fin) - 11 * np.maximum(bout, fin) ** 1.4


def crete(m):
    X_, Z_ = np.meshgrid(np.linspace(-116, 116, 67), np.r_[96.9, 97.2, 98.6, 100., 101.6, 103.4, 105.6, np.linspace(108.5, 152, 14)], indexing='ij'); H = hauteur_crete(X_, Z_); H[:, 0] = hauteur(X_[:, 0], Z_[:, 0]) - .8   # le pied, jusque dans le sol
    V = np.stack([X_, H, Z_], -1); N = unite(np.cross(np.gradient(V, axis=1), np.gradient(V, axis=0))); a, b = X_.shape; i = np.arange(a * b).reshape(a, b); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); T = np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]]; P, n = V.reshape(-1, 3), N.reshape(-1, 3); C = P[T].mean(1)
    T = T[~((np.abs(C[:, 0]) < 45.2) & (C[:, 2] < 122.6)) & (P[T][:, :, 1].max(1) > MER - 5)]; raide = n[T][:, :, 1].mean(1) < .82; v = np.clip(.55 + .9 * brume(P[:, 0], P[:, 2], 14, 36), 0, 1)[:, None] * doux((n[:, 1:2] - .7) / .2); herbe = coul('D3D07E') * .45 + coul('A3C75C') * .55; sable = coul('F3E0B2'); mouille = (1 - doux((P[:, 1] - MER + .1) / 1.6))[:, None]; C = (sable * (1 - v) + herbe * v) * (1 - mouille) + coul('C9AE7C') * mouille
    m.ajouter('Terre', P, n, T[~raide], teinte=C, uv=P[:, [0, 2]] * SERRE / 17); m.ajouter('Roche', P, n, T[raide], teinte=np.clip(C * .3 + coul('E6CFA6') * .76, 0, 1.1), uv=np.stack([P[:, 0] + P[:, 2], -P[:, 1]], 1) * SERRE / 30); agrandir(m)


CATALOGUE['Crete'] = crete


def bois():
    """Pins, cyprès, oliviers et rochers de la crête sud, en studs : (objet, x, y, z, angle, échelle)."""
    g = np.random.default_rng(12); r, pris = [], []
    for i in range(400):
        x, z = g.uniform(-94, 94), g.uniform(103.5, 138); h = float(hauteur_crete(x, z))
        if (abs(x) < 50 and z < 129) or h < 5 or any(hypot(x - a, z - b) < 6.2 for a, b in pris): continue
        pris.append((x, z)); r.append((('Pin', 'Cypres', 'Olivier2', 'Pin', 'Buisson', 'Cypres')[len(r) % 6], x, h - .5, z, g.uniform(0, 360), g.uniform(.85, 1.2)))
        if len(r) > 46: break
    for x in (*np.arange(-92, -50, 8.6), *np.arange(54, 94, 8.6)): z = 99.4 + g.uniform(0, 1.6); r.append((f'Rocher{int(g.integers(1, 4))}', x + g.uniform(-2, 2), float(hauteur_crete(x, z)) - 1.0, z, g.uniform(0, 360), g.uniform(.32, .6)))   # éboulis au pied
    return [(n, x * KX, y * KY, z * KZ, a, e * 1.3) for n, x, y, z, a, e in r]


# ------------------------------------------------------------------ mer, îlots, ciel
def large():
    """Rochers au pied des falaises, îlots, vieille cité, canon géant, bateaux et nuages, en studs : (objet, x, y, z, angle, échelle)."""
    g = np.random.default_rng(23); r = []
    for sg in (1, -1):
        for i, z in enumerate(np.arange(-134, 136, 11.5)):
            if sg * z > 10 and sg * z < 96: continue   # la plage reste libre
            r.append((f'Rocher{i % 3 + 1}', sg * (105.5 + g.uniform(0, 5) - 9 * (abs(z) > 126)), EAU - 1.3 + g.uniform(-.6, .4), sg * sg * z, g.uniform(0, 360), g.uniform(.6, 1.15)))
        r += [('Rocher3', sg * 112, EAU - 1, sg * 101, 40, 1.4), ('Rocher1', sg * 116, EAU - 1.4, sg * 14, 150, 1.2), ('ArcheRocher', sg * 158, EAU + 2., -sg * 44, 70, 1.15), ('Rocher2', sg * 138, EAU - 1, -sg * 62, 210, 1.7)]
        for n, x, z, a, e in (('Ile3', 212, 78, 20, .7), ('Ile2', 330, 190, 120, 1.0), ('Ile1', 262, -150, 60, .8), ('Ile3', -150, 236, 10, .8)): r.append((n, sg * x, 0, sg * z, a + (0 if sg > 0 else 180), e))
        for x, z, e in ((212, 78, .8), (222, 86, .7), (204, 66, .75)): r.append(('PalmierHaut', sg * x, 5.0, sg * z, g.uniform(0, 360), e))
    r += [('Cite', 292, -2, -206, 306, 1.), ('Cite', -330, -2, 176, 118, 1.1), ('CanonGeant', 196, 2.2, 18, -100, 1.), ('Ile3', 196, -3, 18, 0, .62), ('CanonGeant', -196, 2.2, -18, 80, 1.), ('Ile3', -196, -3, -18, 180, .62)]
    for x, z in ((164, -88), (150, 118), (-172, 60), (-156, -112), (238, 40), (-250, -46), (60, 250), (-80, -260)): r.append(('Voilier', x, EAU + .5, z, g.uniform(0, 360), g.uniform(1.0, 1.35)))
    for x, z in ((132, -30), (134, 52), (-132, 30), (-134, -52)): r.append(('BoueeMer', x, EAU + .3, z, 0, 1.))
    r += [('Dirigeable', 150, 112, -120, 60, 1.2), ('Avion', -120, 96, 60, 20, 1.3)]
    loin = lambda n: 1. if n in ('Voilier', 'BoueeMer', 'Dirigeable', 'Avion') else 1.35; r = [(n, x * KX, EAU + (y - EAU) * loin(n), z * KZ, a, e * loin(n)) for n, x, y, z, a, e in r]   # du plan à la taille du jeu ; les îlots grandissent depuis l'eau
    for i in range(13): a = 2 * pi * (i + g.uniform(-.25, .25)) / 13; d = g.uniform(430, 640); r.append((f'Nuage{i % 3 + 1}', d * cos(a), g.uniform(95, 215), d * sin(a), -np.degrees(a) + 90 + g.uniform(-20, 20), g.uniform(1.1, 1.9)))
    return r


def alentours():
    b = bois(); return b + [(n, -x, y, -z, a + 180, e) for n, x, y, z, a, e in b] + large() + large_stand() + [('Crete', 0, 0, 0, 0, 1.), ('Crete', 0, 0, 0, 180, 1.)]


def limites():
    """Murs invisibles : le pied de la crête et le dessus des camps. Les balles les traversent."""
    m = Modele('Limites'); H = 90; x0, x1, z0, z1 = BASE
    for r in (0, 180):
        with m.repere(ry=r):
            [m.bloc(*sorted((s * 46, s * 128)), -8, H, 97.2, 98.6) for s in (-1, 1)]; m.bloc(x0, x1, 12.2, H, z0 + .4, z0 + 2); [m.bloc(*sorted((s * 44.4, s * 46)), 12.2, H, z0, z1) for s in (-1, 1)]; m.bloc(x0, x1, 13., H, 118.8, 120.)
    return agrandir(m)


# ------------------------------------------------------------------ assemblage
BORD_DE_MER = (147, 198)       # l'eau s'arrête là, sous l'île (demi-largeurs)
def batiments():
    """(modèle, angle) de tout ce qui n'est pas un accessoire."""
    sols = [(m, a) for s, a in ((BLEUS, 0), (ROUGES, 180)) for m in les_sols(s)]
    with plan(): murs_ = [(m, a) for s, a in ((BLEUS, 0), (ROUGES, 180)) for m in (*fort(s), *village(s), *reperes(s))] + [(m, 0) for m in (rosace(), *tours())]
    return sols + [(agrandir(m), a) for m, a in murs_]
