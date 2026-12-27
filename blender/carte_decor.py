"""Mise en scène de Port-Boulon : accessoires, alentours (collines, village, îles, mer et ciel) et limites.
La map doit rester claire et presque vide : un objet n'est là que pour s'abriter, monter quelque part ou se repérer. Rien au milieu des
rues, rien qui pende entre les façades. Les lieux sont donnés avec les mesures du plan ; les objets, eux, gardent leur taille.
POSES : moitié sud, tournée de 180° pour la moitié nord. SEULS : ce qui n'existe qu'une fois."""
from carte_stand import *
import carte_regles as REGLES

ROUGE = dict(ParasolBleu='ParasolRouge', EtalPoisson='EtalBoulons', BarqueVerte='BarqueRouge', ConteneurOrange='ConteneurViolet')   # variantes côté rouge
MEZZANINE_Y = 9.5

# (objet, x, z, angle, hauteur du sol)
POSES = [
    # quai
    ('ConteneurOrange', -38.5, 34.5, 0, 0), ('ConteneurOuvert', 38.0, 34.5, 0, 0), ('SacsArc', -16.0, 35.0, 184, 0), ('GrandeCaisse', 17.6, 36.4, 8, 0), ('Bitte', -13.4, 22.6, 90, 0), ('Bitte', 29.6, 22.6, 20, 0), ('Bitte', 45.4, 22.6, 130, 0), ('Lampadaire', -60.4, 27.4, 90, 0), ('Lampadaire', 60.4, 27.4, 90, 0),
    # places devant les remparts
    ('Palmier', -66.2, 40.6, 200, 0), ('Palmier', 66.6, 41.4, 40, 0), ('Canon', -70.2, 22.4, 20, 0), ('BarqueVerte', 70.4, 32.0, 62, 0),
    # café : sa terrasse, la salle, le toit
    ('ParasolBleu', 5.4, 49.4, 20, 0), ('TableCafe', -5.3, 66.4, 100, 0), ('Tasse', 0, 64, 20, 11),
    # rues du centre et rues de rempart : contre les murs
    ('GrandeCaisse', -12.0, 71.6, -4, 0), ('Caisse', 24.0, 63.0, 6, 0), ('Caisse', -64.2, 70.8, 8, 0), ('PaletteSacs', 64.4, 55.0, 4, 0),
    # rue transversale, devant la base
    ('SacsArc', 0, 88.0, 180, 0), ('Triporteur', 19.4, 90.8, -76, 0), ('Caisse', -18.6, 91.6, 10, 0), ('Palmier', -58.6, 90.4, 0, 0), ('Palmier', 58.4, 90.4, 180, 0), ('Lampadaire', -40.4, 95.2, 0, 0), ('Lampadaire', 40.4, 95.2, 0, 0),
    # halle : deux étals dans l'axe des piliers ; sa terrasse
    ('EtalPoisson', -44, 58, 180, 0), ('EtalFruits', -44, 70, 0, 0), ('Caisse', -34.4, 52.6, 8, 13), ('Reservoir', -52.4, 79.4, 0, 13),
    # hangar, sa mezzanine, la galerie et la cale
    ('Etabli', 59.6, 51.4, -90, 0), ('Etagere', 59.7, 79.4, -90, 0), ('Caisse', 30.0, 66.0, 3, 0), ('Caisse', 29.4, 72.4, 5, MEZZANINE_Y), ('Caisse', 38.2, 41.6, 5, FOND_DE_CALE), ('GrandeCaisse', 17.0, 12.4, 4, FOND_DE_CALE), ('Touret', -21.0, 12.6, 30, FOND_DE_CALE),
    # chemin de ronde
    ('Caisse', 84.4, 90.0, 0, 10), ('Caisse', -84.4, 90.0, 0, 10),
    # cour de la base
    ('Palmier', -22, 105.6, 0, 0), ('Palmier', 22, 105.6, 180, 0), ('Munitions', -13.4, 116.4, 180, 0), ('Munitions', 13.4, 116.4, 180, 0)]
SEULS = [('Triporteur', 0, 0, 90, 4), ('SousMarin', 52.6, 66.4, 0, 0), ('SousMarin', -52.6, -66.4, 180, 0)]


def poses():
    """Toutes les poses des deux moitiés, en studs : (objet, x, y, z, angle)."""
    r = []
    for n, x, z, a, y in POSES: x, z, y = grand(x, z, y); r += [(n, x, y, z, a), (ROUGE.get(n, n), -x, y, -z, a + 180)]
    for n, x, z, a, y in SEULS: x, z, y = grand(x, z, y); r.append((n, x, y, z, a))
    return r + poses_stand() + [('Tremplin', *q, 0) for x, z, y, *_ in TREMPLINS for q in ((x, y, z), (-x, y, -z))]


# ------------------------------------------------------------------ alentours
def bruit(x, z, graine=0.):
    from mathutils import noise, Vector
    return np.array([noise.noise(Vector((a, graine, b))) for a, b in zip(np.ravel(x), np.ravel(z))]).reshape(np.shape(x))


def relief(m, X_, Z_, H, solide=False):
    """Terrain en maille : herbe, sable près de l'eau, roche dans les pentes ; teintes mêlées aux frontières."""
    V = np.stack([X_, H, Z_], -1); gu, gv = np.gradient(V, axis=0), np.gradient(V, axis=1); N = unite(np.cross(gv, gu)); a, b = X_.shape; i = np.arange(a * b).reshape(a, b); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); T = np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]]; P, Q = V.reshape(-1, 3), N.reshape(-1, 3); T = T[P[T][:, :, 1].max(1) > EAU - 5]; h, n = P[T][:, :, 1].mean(1), Q[T][:, :, 1].mean(1); genre = np.where(h < EAU + 4.2, 1, np.where(n < .74, 2, 0)); v = bruit(P[:, 0] / 38, P[:, 2] / 38, 5.)
    for g, mat, c1, c2, ech in ((0, 'Herbe', '9CC060', 'C9CF7C', 26.), (1, 'Sable', 'F3DFAE', 'F8E8C2', 30.), (2, 'Roche', 'E0CBA6', 'D2B98E', 40.)):
        t = T[genre == g]
        if len(t): s = np.unique(t); inv = np.zeros(len(P), int); inv[s] = np.arange(len(s)); k = np.clip(v[s] * 1.4 + .5, 0, 1)[:, None]; m.ajouter(mat, P[s], Q[s], inv[t], teinte=coul(c1) * (1 - k) + coul(c2) * k, uv=P[s][:, [0, 2]] / ech if g < 2 else np.stack([P[s][:, 0] + P[s][:, 2], -P[s][:, 1]], 1) / ech)


def hauteur_colline(x, z):
    """Hauteur du terrain derrière la base sud, sur le plan : plat au pied des murs, puis colline à terrasses qui tombe dans la mer."""
    d = np.clip((z - 134) / 150, 0, 1); bord = np.clip((np.abs(x + 26) - 104) / 74, 0, 1); h = 62 * d ** 1.15 * (1 - .72 * np.clip((z - 250) / 110, 0, 1) ** 1.6); h = h + 7 * np.sin(x / 41 + 1.3) * d; h = h * (1 - bord ** 1.5) - 15 * bord ** 1.25; return h - .2


def colline(m):
    xs, zs = np.linspace(-226, 176, 47), np.linspace(98, 356, 31); X_, Z_ = np.meshgrid(xs, zs, indexing='ij'); H = hauteur_colline(X_, Z_) + 3.4 * bruit(X_ / 27, Z_ / 27) * np.clip((Z_ - 140) / 30, 0, 1); H = np.where((np.abs(X_) < 92) & (Z_ < 134), np.minimum(H, -.2), H); H = np.where(Z_ > 338, -14, H); relief(m, X_, Z_, H); agrandir(m)


def village():
    """Maisons et arbres de la colline sud, en studs : (objet, x, y, z, angle, échelle)."""
    g = np.random.default_rng(12); r = [('Eglise', -34, float(hauteur_colline(-34, 214)) - .6, 214, 180)]; pris = [(-34, 214, 17)]
    for rang, z in enumerate((150, 168, 187, 207, 228, 250)):
        n = 8 - (rang > 2); x0 = -112 + 6 * rang
        for i in range(n):
            x = x0 + i * 25 + g.uniform(-4, 4); w = z + g.uniform(-4, 4); d = 9.5
            if any(hypot(x - a, w - b) < d + c - 2 for a, b, c in pris) or hauteur_colline(x, w) < 1 or g.random() < .10: continue
            pris.append((x, w, 8.5)); r.append((f'Maison{int(g.integers(1, 5))}', x, float(hauteur_colline(x, w)) - .5, w, 180 + g.uniform(-14, 14)))
    for i in range(150):
        x, z = g.uniform(-170, 120), g.uniform(142, 300); h = float(hauteur_colline(x, z))
        if any(hypot(x - a, z - b) < c + 3 for a, b, c in pris) or h < 1.5: continue
        pris.append((x, z, 2.5)); r.append((('Cypres', 'Pin', 'Buisson', 'Cypres', 'Buisson')[i % 5], x, h - .4, z, g.uniform(0, 360)))
        if len(r) > 92: break
    for x, z in ((-134, 140), (-141, 156), (-146, 176), (90, 142), (98, 158), (103, 178), (-128, 128), (86, 130)): r.append(('PalmierHaut', x, max(float(hauteur_colline(x, z)), EAU / KY + .6) - .4, z, g.uniform(0, 360)))
    return [(n, x * KX, y * KY, z * KZ, a, 1.45 if n.startswith(('Maison', 'Eglise')) else 1.3) for n, x, y, z, a in r]


def ile(m, graine, r=46., h=20.):
    g = np.random.default_rng(graine); a = np.linspace(-1.5, 1.5, 25); X_, Z_ = np.meshgrid(a * r, a * r * .8, indexing='ij'); d = np.hypot(X_ / r, Z_ / (r * .8)); d = d * (1 + .22 * bruit(X_ / r * 1.6, Z_ / r * 1.6, graine)); relief(m, X_, Z_, EAU + (h + 9) * np.clip(1 - d, 0, 1) ** .8 - 9 * np.clip(d, 0, 1) ** 3 + 1.0)


def large():
    """Mer, îles, rochers, bateaux et nuages, en studs : (objet, x, y, z, angle, échelle)."""
    g = np.random.default_rng(21); r = []
    for sg in (1, -1):
        for i, z in enumerate(np.arange(-88, 96, 9.5)): r.append((('Rocher1', 'Rocher2', 'Rocher3')[i % 3], sg * (90.5 + g.uniform(0, 4.5)), EAU - 1.2 + g.uniform(-.6, .4), z + g.uniform(-2.5, 2.5), g.uniform(0, 360), g.uniform(.6, 1.05)))
        r += [('Rocher3', sg * 100, EAU - 1, sg * 112, 40, 1.4), ('Rocher1', sg * 97, EAU - 1, -sg * 108, 150, 1.5), ('Rocher2', sg * 106, EAU - 1.4, sg * 96, 210, 1.2)]
        for n, x, z, a, e in (('Ile1', 296, -92, 20, 1.), ('Ile2', 372, 96, 120, 1.25), ('Ile3', 236, 190, 60, .55)): r.append((n, sg * x, 0, sg * z, a + (0 if sg > 0 else 180), e))
    for x, z in ((150, -40), (206, 46), (176, 128), (-160, 34), (-214, -58), (-188, -120), (262, -8), (-270, 60)): r.append(('Voilier', x, EAU + .5, z, g.uniform(0, 360), g.uniform(1.0, 1.35)))
    for x, z in ((122, -72), (124, 8), (121, 74), (-122, 70), (-125, -10), (-121, -76)): r.append(('BoueeMer', x, EAU + .3, z, 0, 1.))
    loin = lambda n: 1. if n in ('Voilier', 'BoueeMer') else 1.35; r = [(n, x * KX, EAU + (y - EAU) * loin(n), z * KZ, a, e * loin(n)) for n, x, y, z, a, e in r]   # du plan à la taille du jeu ; les îles grandissent depuis l'eau
    for i in range(13): a = 2 * pi * (i + g.uniform(-.25, .25)) / 13; d = g.uniform(430, 640); r.append((f'Nuage{i % 3 + 1}', d * cos(a), g.uniform(95, 215), d * sin(a), -np.degrees(a) + 90 + g.uniform(-20, 20), g.uniform(1.1, 1.9)))
    return r


for k, (g, r, h) in enumerate(((3, 46., 22.), (8, 60., 30.), (14, 40., 16.))): CATALOGUE[f'Ile{k + 1}'] = lambda m, g=g, r=r, h=h: ile(m, g, r, h)
CATALOGUE['Colline'] = colline
def alentours():
    v = village(); return v + [(n, -x, y, -z, a + 180, e) for n, x, y, z, a, e in v] + large() + large_stand() + [('Colline', 0, 0, 0, 0, 1.), ('Colline', 0, 0, 0, 180, 1.)]


# ------------------------------------------------------------------ limites de la zone de jeu : invisibles, les balles les traversent
def limites():
    m = Modele('Limites'); H = 90
    for r in (0, 180):
        with m.repere(ry=r): m.bloc(-44, 44, 13, H, 97.4, 98.6); [m.bloc(*sorted((s * 44, s * 92)), 10, H, 96.4, 98.4) for s in (-1, 1)]; [m.bloc(*sorted((s * 42.4, s * 43.6)), 13, H, 98, 119) for s in (-1, 1)]; m.bloc(-44, 44, 22, H, 118, 119)
    return agrandir(m)


# ------------------------------------------------------------------ assemblage
BORD_DE_MER = (126, 177)       # l'eau s'arrête là, sous les quais (demi-largeurs)
def batiments():
    """(modèle, angle) de tout ce qui n'est pas un accessoire."""
    with plan(): r = [(m, a) for s, a in ((BLEUS, 0), (ROUGES, 180)) for m in (*ville(s), *moitie(s))] + [(m, 0) for m in centre()]; f = bateau()
    return [(agrandir(m), a) for m, a in r] + [(agrandir(f), 0), (f, 180)]
