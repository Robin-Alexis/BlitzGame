"""Mise en scène de Port-Boulon : objets, colline et village, îles, mer et ciel, limites.
La map doit rester claire et presque vide : un objet n'est là que pour s'abriter, monter quelque part ou se repérer. Rien qui barre les
rues ni la place, rien qui pende entre les façades. Les lieux sont donnés avec les mesures du plan ; les objets, eux, gardent leur taille."""
from port_batiments import *
from carte_decor import bruit, relief
from fort_reperes import PIVOT, affut, mitrailleuse
import port_regles as REGLES

ROUGE = dict(ParasolBleu='ParasolRouge', EtalPoisson='EtalBoulons', BarqueVerte='BarqueRouge', ConteneurOrange='ConteneurViolet')   # variantes côté rouge
MEZZANINE_Y, PELOUSE, FLOT, TERREAU = 9.5, .45, EAU / KY, MASSIF_H - .1      # hauteurs, sur le plan
FIGURANTS = ('Mitrailleuse',)                # rangée à part : le jeu l'anime
CATALOGUE.update(AffutMitrailleuse=affut, Mitrailleuse=mitrailleuse)
def figurants(): return [('Mitrailleuse', (g * x, y + PIVOT, g * z), a + (0 if g > 0 else 180), 1) for x, z, y, a, *_ in REGLES.MITRAILLEUSES for g in (1, -1)]   # pour les photos


# ------------------------------------------------------------------ objets : moitié sud, tournée de 180° pour la moitié nord
def pres(quoi, *L):
    """Objets rangés près d'un bâtiment, écrits autour de sa place d'origine : ils le suivent. (objet, x, z, angle, hauteur du sol)"""
    return [(n, *ici(quoi, x, z)[:2], a + PLACES[quoi][3], y + PLACES[quoi][1]) for n, x, z, a, y in L]


POSES = [
    # le quai : deux bacs plantés de part et d'autre de la grande allée ; ce sont les bâtiments qui abritent
    ('GrandBac', -27, 68, 0, 0), ('GrandBac2', 24, 72, 0, 0),
    ('Bitte', -72, 36.3, 90, 0), ('Bitte', -48, 36.3, 20, 0), ('Bitte', 34, 36.3, 130, 0), ('Bitte', 72, 36.3, 60, 0), ('Lampadaire', -17.4, 94.4, 0, 0), ('Lampadaire', 17.4, 94.4, 0, 0),
    # les deux pelouses du quai
    ('Pin', -117.4, 71.2, 0, H_BASSIN), ('PalmierHaut', -121.4, 79.4, 30, H_BASSIN), ('PalmierHaut', -121.4, 62.6, 200, H_BASSIN), ('Pin', 92.6, 68.6, 90, TERREAU), ('PalmierHaut', 78.4, 62.6, 10, PELOUSE),
    # le fond de la cale
    ('GrandeCaisse', 40, 13, 4, FOND), ('Touret', -40, 14, 30, FOND), ('CaisseMoyenne', -12, 17.4, 12, FOND),
    # les esplanades du phare et de l'horloge
    ('Palmier', 110.4, 58, 200, H_BELVEDERE), ('Palmier', 142, 51.4, 40, H_BELVEDERE), ('Palmier', -148, 52, 140, H_PROMENADE), ('Touret', 150, 34, 30, 0),
    # la ville haute
    *pres('Cafe', ('ParasolBleu', -15.4, 58.0, 20, 0), ('TableCafe', -14.6, 68.6, 100, 0), ('Tasse', 0, 64, 20, 11)), *pres('Halle', ('EtalPoisson', -44, 58, 180, 0), ('EtalFruits', -44, 70, 0, 0), ('Caisse', -34.4, 52.6, 8, 13), ('Reservoir', -52.4, 79.4, 0, 13)),
    ('Banc', -25.4, 140, 90, HAUT), ('Banc', -25.4, 154, 90, HAUT), ('PalmierHaut', -72, 190.6, 20, HAUT + PELOUSE), ('Pin', -52, 191.4, 0, HAUT + PELOUSE), ('PalmierHaut', -31, 189.4, 200, HAUT + PELOUSE), ('PalmierHaut', 32, 190, 160, HAUT + PELOUSE), ('Pin', 52, 190.6, 90, HAUT + PELOUSE), ('PalmierHaut', 67, 189.4, 10, HAUT + PELOUSE),
    # le port de pêche, la plage, le jardin
    ('BarqueAFlot', -141.4, 99.2, 84, FLOT), ('BarqueAFlot2', -143, 114.2, 96, FLOT), ('BarqueAFlot', -153.4, 132, 8, FLOT), ('BarqueVerte', -139, 186, 4, pente_plage(-139) - .3), ('Casiers', -139, 155.4, 20, 0), ('Casiers', -166.6, 127, 90, 0), ('Casiers', -126.4, 113.4, 80, 0), ('CaissePoisson', -127.6, 146, 8, 0),
    ('PalmierHaut', -161, 214, 30, PELOUSE), ('PalmierHaut', -131.6, 238.4, 210, PELOUSE), ('Pin', -160, 238, 0, H_JARDIN[1]),
    # le chantier naval
    ('Elevateur', 113, 153.4, 215, 0), ('TouretBleu', 164.4, 151, 90, 0), ('GrandeCaisse', 117.4, 179, 4, 0), *(('Pin', *p, 120 * i, H_BOULODROME) for i, p in enumerate(PINS)), ('Banc', 137, 237.6, 180, H_BOULODROME),
    *pres('Hangar', ('SousMarin', 52.6, 66.4, 0, 0), ('Etabli', 59.6, 51.4, -90, 0), ('Etagere', 59.7, 79.4, -90, 0), ('Caisse', 30., 66., 3, 0), ('Caisse', 29.4, 66.6, 5, MEZZANINE_Y)), *pres('RempartEst', ('Caisse', 84.4, 90., 0, 10)),
    # la rue du port et la cour de la base
    *pres('Base', ('SacsArc', 15, 86.4, 180, 0), ('Triporteur', -36, 80, -76, 0), ('Lampadaire', -41, 95.2, 0, 0), ('Lampadaire', 41, 95.2, 0, 0), ('Palmier', -76, 92.4, 0, 0), ('Palmier', 76, 92.4, 180, 0),
          ('Palmier', -22, 105.6, 0, 0), ('Palmier', 22, 105.6, 180, 0), ('Munitions', -13.4, 116.4, 180, 0), ('Munitions', 13.4, 116.4, 180, 0))]
SEULS = [('Triporteur', 0, 0, 90, 4), ('GrandBac', 123, 0, 0, 0), ('GrandBac', -123, 0, 180, 0), ('Lampadaire', 79.4, 0, 0, 0), ('Lampadaire', -79.4, 0, 180, 0)]   # ce qui n'existe qu'une fois


def poses():
    """Toutes les poses des deux moitiés, en studs : (objet, x, y, z, angle)."""
    r = []
    for n, x, z, a, y in POSES: x, z, y = grand(x, z, y); r += [(n, x, y, z, a), (ROUGE.get(n, n), -x, y, -z, a + 180)]
    for n, x, z, a, y in SEULS: x, z, y = grand(x, z, y); r.append((n, x, y, z, a))
    for x, z, y, a, *_ in REGLES.MITRAILLEUSES: r += [('AffutMitrailleuse', x, y, z, a), ('AffutMitrailleuse', -x, y, -z, a + 180)]   # le pied ; la partie mobile est posée par le jeu
    return r + poses_stand() + [('Tremplin', *q, 0) for x, z, y, *_ in REGLES.TREMPLINS for q in ((x, y, z), (-x, y, -z))]


# ------------------------------------------------------------------ alentours
def hauteur_colline(x, z):
    """Hauteur du terrain derrière le port, sur le plan : au ras du mur du fond de chaque côté, plat derrière la base, puis une colline qui tombe dans la mer."""
    x, z = np.asarray(x, float), np.asarray(z, float); a = np.abs(x); d = np.clip((z - 252) / 150, 0, 1); s = lambda t: (lambda t: t * t * (3 - 2 * t))(np.clip(t, 0, 1))
    h = 7.2 + (58 * d ** 1.15 + 8 * np.sin(x / 47 + 1.3) * d) * (1 - .6 * np.clip((z - 372) / 60, 0, 1) ** 1.6); k = np.maximum(s((a - 84) / 16), s((z - 285) / 55)); h = h * k - .2 * (1 - k)
    bord = np.clip(np.hypot(np.clip(a - 166, 0, None) / 66, np.where(a > 170, np.clip(266 - z, 0, None) / 16, 0)), 0, 1); return h * (1 - bord ** 1.5) - 15 * bord ** 1.25


def colline(m):
    X_, Z_ = np.meshgrid(np.linspace(-236, 236, 69), np.linspace(SUD + .2, 404, 34), indexing='ij'); H = hauteur_colline(X_, Z_); H = H + 3.4 * bruit(X_ / 27, Z_ / 27) * np.clip((Z_ - 262) / 30, 0, 1) * np.where((np.abs(X_) < 90) & (Z_ < 290), 0, 1); relief(m, X_, Z_, np.where(Z_ > 398, -14, H)); agrandir(m)


def village():
    """Maisons et arbres de la colline sud, en studs : (objet, x, y, z, angle, échelle)."""
    g = np.random.default_rng(12); haut = lambda x, z: float(hauteur_colline(x, z)); r = [('Eglise', -30, haut(-30, 326) - .6, 326, 180)]; pris = [(-30, 326, 17)]; libre = lambda x, z, d: not any(hypot(x - a, z - b) < d + c - 2 for a, b, c in pris)
    for rang, z in enumerate((267, 287, 308, 330, 353, 376)):
        for i in range(12):
            x = -152 + 27 * i + 9 * (rang % 2) + g.uniform(-4, 4); w = z + g.uniform(-4, 4)
            if not libre(x, w, 9.5) or haut(x, w) < 5 or (abs(x) < 94 and w < 302) or abs(x) > 158 or g.random() < .16: continue
            pris.append((x, w, 8.5)); r.append((f'Maison{int(g.integers(1, 5))}', x, haut(x, w) - .5, w, 180 + g.uniform(-14, 14)))
    n = len(r) + 40
    for i in range(400):
        x, z = g.uniform(-196, 196), g.uniform(256, 380); h = haut(x, z)
        if not libre(x, z, 5) or h < 1.5 or (abs(x) < 88 and z < 296): continue
        pris.append((x, z, 2.5)); r.append((('Cypres', 'Pin', 'Buisson', 'Cypres', 'Pin')[i % 5], x, h - .4, z, g.uniform(0, 360)))
        if len(r) >= n: break
    r += [('PalmierHaut', x, haut(x, z) - .4, z, g.uniform(0, 360)) for x, z in ((-162, 257), (-140, 256), (-118, 258), (-96, 257), (97, 257), (121, 256), (146, 258), (163, 257))]
    return [(n, x * KX, y * KY, z * KZ, a, 1.45 if n.startswith(('Maison', 'Eglise')) else 1.3) for n, x, y, z, a in r]


def large():
    """Rochers au pied des quais, îles, bateaux et nuages, en studs : (objet, x, y, z, angle, échelle)."""
    g = np.random.default_rng(21); r = []
    for sg in (1, -1):
        for cote, L in ((1, ((12, 92), (208, 252))), (-1, ((12, 50), (92, 146), (212, 252)))):   # pas devant la cale de lancement, l'entrée du bassin ni la plage
            for a, b in L:
                for z in np.arange(a, b, 9.5): r.append((f'Rocher{int(g.integers(1, 4))}', sg * cote * (174 + g.uniform(0, 5)), EAU - 1.2 + g.uniform(-.6, .4), sg * (z + g.uniform(-2.5, 2.5)), g.uniform(0, 360), g.uniform(.6, 1.15)))
        r += [('Rocher3', sg * 190, EAU - 1, sg * 60, 40, 1.8), ('Rocher1', -sg * 196, EAU - 1, sg * 122, 150, 1.7), ('Rocher2', sg * 204, EAU - 1.4, sg * 230, 210, 2.2), ('Rocher1', -sg * 208, EAU - 1.2, sg * 236, 20, 2.)]
        for n, x, z, a, e in (('Ile1', 420, -150, 20, 1.), ('Ile2', 520, 190, 120, 1.3), ('Ile3', 330, 330, 60, .8), ('Ile3', -350, 300, 10, .95)): r.append((n, sg * x, 0, sg * z, a + (0 if sg > 0 else 180), e))
    for x, z in ((250, -60), (300, 70), (236, 180), (-246, 48), (-320, -90), (-262, -190), (390, -14), (-400, 96), (230, -230), (-236, 262)): r.append(('Voilier', x, EAU + .5, z, g.uniform(0, 360), g.uniform(1.1, 1.5)))
    for x, z in ((214, -112), (216, 14), (212, 104), (-212, 112), (-216, -14), (-214, -104)): r.append(('BoueeMer', x, EAU + .3, z, 0, 1.))
    loin = lambda n: 1. if n in ('Voilier', 'BoueeMer') else 1.35; r = [(n, x * KX, EAU + (y - EAU) * loin(n), z * KZ, a, e * loin(n)) for n, x, y, z, a, e in r]   # du plan à la taille du jeu ; les îles grandissent depuis l'eau
    for i in range(16): a = 2 * pi * (i + g.uniform(-.25, .25)) / 16; d = g.uniform(700, 980); r.append((f'Nuage{i % 3 + 1}', d * cos(a), g.uniform(150, 330), d * sin(a), -np.degrees(a) + 90 + g.uniform(-20, 20), g.uniform(1.8, 2.9)))
    return r


CATALOGUE['Colline'] = colline
def alentours():
    v = village(); return v + [(n, -x, y, -z, a + 180, e) for n, x, y, z, a, e in v] + large() + large_stand() + [('Colline', 0, 0, 0, 0, 1.), ('Colline', 0, 0, 0, 180, 1.)]


# ------------------------------------------------------------------ limites de la zone de jeu : invisibles, les balles les traversent
def limites():
    m = Modele('Limites'); H = 120; b = SUD
    for r in (0, 180):
        with m.repere(ry=r): m.bloc(-44, 44, 13, H, b + .4, b + 1.6); [m.bloc(*sorted((s * 44, s * (COTE + 4))), 8.6, H, b - .6, b + 1.4) for s in (-1, 1)]; [m.bloc(*sorted((s * 42.4, s * 43.6)), 13, H, b + 1, b + 22) for s in (-1, 1)]; m.bloc(-44, 44, 22, H, b + 21, b + 22)
    return agrandir(m)


# ------------------------------------------------------------------ assemblage
BORD_DE_MER = (190, 414)       # pour les rendus : l'eau s'arrête là, sous les quais (demi-largeurs)
def batiments():
    """(modèle, angle) de tout ce qui n'est pas un accessoire. Les sols, la carcasse et les pontons sont les mêmes pour les deux moitiés."""
    with plan(): memes = [*les_sols(), *communs()]; r = [(m, a) for s, a in ((BLEUS, 0), (ROUGES, 180)) for m in (*ville(s), *moitie(s), les_murs(s), *reperes(s), *quartiers(s))] + [(m, 0) for m in centre()]; f = bateau()
    [agrandir(m) for m in (*memes, f)]; return [(m, a) for a in (0, 180) for m in memes] + [(agrandir(deplacer(m, *place(m.nom))), a) for m, a in r] + [(f, 0), (f, 180)]
