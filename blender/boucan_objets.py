"""Les plantes et les petits objets de Mont-Boucan. Les arbres ont un tronc qui arrête les balles et un feuillage au-dessus des têtes ; les petites
plantes n'arrêtent rien. Les troncs couchés et les gros rochers sont des abris."""
from fort_campagne import gros_rocher
from boucan_bois import *

VERTS_ = '6FB43F', '86C74A', '5C9E3A', '9BD155'      # du plus courant au plus clair


# ------------------------------------------------------------------ arbres
def cocotier(m, h, penche, graine):
    palmier(m, h, penche, graine, False); g = np.random.default_rng(graine + 50); [touffe(m, 1.1 * cos(a), -.1, 1.1 * sin(a), g.uniform(.9, 1.5), VERTS_[i % 4], 6, 1.3, i) for i, a in enumerate(g.uniform(0, 6.28, 4))]


def arbre_jungle(m, h, r, graine, teinte=VERTS_[2]):
    """Grand arbre à contreforts : un tronc droit, des racines comme des planches, trois étages de feuillage bien au-dessus des têtes."""
    g = np.random.default_rng(graine); p = lambda a, q, y: (q * cos(a), y, q * sin(a)); w = g.uniform(-.7, .7, 2); tuyau(m, [(0, -1., 0), (0, h * .12, 0), (w[0] * .5, h * .4, w[1] * .5), (w[0], h * .74, w[1]), (w[0], h * .95, w[1])], r, 'Ecorce', 'C2A98E', 9, bouts=False, rayons=[r * 1.25, r, r * .82, r * .7, r * .3])
    for i in range(5):   # contreforts
        a = 2 * pi * (i + g.uniform(-.2, .2)) / 5; l = r * g.uniform(1.9, 2.7); tuyau(m, [p(a, r * .5, h * .17), p(a, r * 1.05, h * .075), p(a + .1, l, -.35)], r * .4, 'Ecorce', 'B79E84', 6, bouts=False, rayons=[r * .22, r * .36, r * .22])
    for i in range(4): a = 2 * pi * (i + .5 + g.uniform(-.2, .2)) / 4; tuyau(m, [(w[0] * .8, h * .62, w[1] * .8), p(a, r * 3.2, h * .76), p(a, r * 5.2, h * .84)], r * .3, 'Ecorce', 'B79E84', 5, bouts=False, rayons=[r * .42, r * .3, r * .15]); boules(m, *p(a, r * 5.4, h * .86), h * .20, eclaircir(teinte, g.uniform(.94, 1.14)), 5, graine + i, .62, (1.1, .35, 1.1), (8, 5), -90)
    boules(m, w[0], h * .96, w[1], h * .30, eclaircir(teinte, 1.12), 7, graine + 9, .62, (1.15, .4, 1.15), (8, 5), -90); m.cylindre(0, 0, r * 1.05, 0, h * .7, 'Wood')


def bananier(m, h=10.6, graine=0):
    """Faux tronc clair et longues palmes larges, qui s'ouvrent assez haut pour qu'on passe dessous."""
    g = np.random.default_rng(graine)
    for x, z, k in ((0, 0, 1.), (1.2, .7, .86)):
        with m.repere((x, 0, z), ech=k):
            tuyau(m, [(0, -.4, 0), (.1, h * .4, .05), (0, h * .76, 0)], .5, 'Lisse', 'A9B45E', 7, bouts=False, rayons=[.68, .5, .34])
            for i in range(8): a = 2 * pi * (i + g.uniform(-.2, .2)) / 8 + k; l = h * g.uniform(.46, .60); feuille(m, (.2 * cos(a), h * .73, .2 * sin(a)), (cos(a) * l, h * (.42 if i % 2 else .24), sin(a) * l), 1, eclaircir(VERTS_[1], g.uniform(.88, 1.14)), .5, l * .2, 5)
    m.cylindre(.3, .2, .8, 0, h * .7, 'Wood')


def fougere(m, r=2.6, graine=0):
    """Couronne de frondes, à hauteur de genou : on marche dedans."""
    g = np.random.default_rng(graine)
    for i in range(11): a = 2 * pi * (i + g.uniform(-.3, .3)) / 11; k = r * g.uniform(.75, 1.1); feuille(m, (.15 * cos(a), 0, .15 * sin(a)), (cos(a) * k, 1.7 * g.uniform(.7, 1.1), sin(a) * k), 1, eclaircir(VERTS_[i % 3], g.uniform(.85, 1.1)), .38, .36, 4)


# ------------------------------------------------------------------ abris
def rocher_noir(m, r, graine, aplat, *boules_): rocher(m, r, graine, aplat, '7C6A64'); m.col.clear(); [m.boule(*b, 'Basalt') for b in boules_]


def tronc_couche(m, l=13., r=1.9, graine=0):
    """Grand tronc tombé, le long de x : on s'accroupit derrière, on saute par-dessus. Creux à un bout, moussu dessus."""
    g = np.random.default_rng(graine); n = 11; a = np.linspace(0, 2 * pi, n + 1); X_ = np.array([-l / 2, -l / 2 + .5, -l * .2, l * .2, l / 2 - .4, l / 2]); R = r * np.array([1.12, 1.04, 1., .95, .9, .88]); V = np.stack([np.stack([np.full(n + 1, x) + (g.uniform(-.35, .35, n + 1) if i == 0 else 0), r * .82 + q * np.sin(a) + .12 * np.sin(3 * a + i), q * np.cos(a) * (1 + .05 * np.sin(5 * a))], 1) for i, (x, q) in enumerate(zip(X_, R))]); V[:, -1] = V[:, 0]
    mousse = np.clip((np.sin((a[1:] + a[:-1]) / 2) - .35) / .5, 0, 1); C = coul('B08B66')[None, None] * (1 - .7 * mousse[None, :, None]) + coul('86B145') * .7 * mousse[None, :, None]; C = np.broadcast_to(C, (5, n, 3)); L = np.stack([np.broadcast_to(X_[:, None], (6, n + 1)), np.broadcast_to(a[None] * r, (6, n + 1))], -1) / TUILE['Ecorce']; ext = np.cross(V[3, 2] - V[2, 2], V[2, 3] - V[2, 2]) @ np.array([0, sin(a[2]), cos(a[2])]) < 0; nappe(m, V, 'Ecorce', cases=C, uv=L, envers=ext, lisse=60)
    c = V.mean(1, keepdims=True); I = c + (V - c) * (.68, .68, .68); I[:, :, 0] = V[:, :, 0]; nappe(m, I[:3], 'Bois', '7A5638', envers=not ext, fil='x'); T = np.stack([V[0], I[0]]); nappe(m, T, 'Bois', eclaircir(COUPE, .92), envers=np.cross(T[1, 2] - T[0, 2], T[0, 3] - T[0, 2])[0] > 0)      # la tranche et le creux
    for x, k in ((-l / 2 + 3.2, 0), (l / 2, 1)): m.ajouter('Bois', [(x, r * .82, 0)] + [tuple(p) for p in ((c[1] + (V[1] - c[1]) * .68) * (0, 1, 1) + (x, 0, 0) if k == 0 else V[-1])[:-1]], [(-1, 0, 0) if k == 0 else (1, 0, 0)] * (n + 1), [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], teinte='4A3626' if k == 0 else eclaircir(COUPE, .95), axe=0)
    x = l * .16; tuyau(m, [(x, r * 1.5, .2), (x + .5, r * 2.3, .5), (x + 1.3, r * 2.9, .6)], .3, 'Ecorce', 'A37E5B', 5, rayons=[.42, .3, .2]); [touffe(m, g.uniform(-l / 2, l / 2), -.05, s * r * g.uniform(.95, 1.2), g.uniform(.8, 1.3), VERTS_[i % 4], 6, 1.2, i) for i, s in enumerate((-1, 1, -1, 1, 1))]
    m.bloc_libre((0, r * .82, 0), (r * 1.62, r * 1.62, l), np.stack([Z, Y, -X], 1), 'Wood'); m.bloc_libre((0, r * .82 - .06, 0), (r * 1.5, r * 1.5, l), np.stack([unite((0, 1, 1)), unite((0, 1, -1)), -X], 1), 'Wood')


# ------------------------------------------------------------------ petits objets
def totem(m, h=9., graine=0, teintes=('C9473A', 'F0B23C', '3F8E8C')):
    """Poteau sculpté et peint : trois têtes rondes l'une sur l'autre, aux grands yeux ; des ailes de bois en haut."""
    g = np.random.default_rng(graine); rond(m, 0, -.5, 0, 1.15, .9, 'Taille', 'B9A48C', 10, .15); n = 3; e = (h - .4) / n
    for i in range(n):
        y = .4 + i * e; r = 1.02 - .07 * i; tuyau(m, [(0, y, 0), (0, y + e, 0)], r, 'Bois', eclaircir('D0A06C', 1 - .06 * i), 12, bouts=True); rond(m, 0, y + e - .34, 0, r + .16, .34, 'Bois', teintes[i % 3], 12, .08)
        for s in (-1, 1): rond(m, s * r * .40, y + e * .62, r * .86, r * .30, .24, 'Lisse', 'FFF3DA', 12, .05, axe='z'); rond(m, s * r * .40, y + e * .62, r * .86 + .22, r * .14, .08, 'Lisse', '2B2622', 8, .02, axe='z')
        boite(m, -r * .16, r * .16, y + e * .30, y + e * .55, r * .8, r * 1.3, 'Bois', teintes[(i + 1) % 3], .08); boite(m, -r * .5, r * .5, y + e * .12, y + e * .22, r * .78, r * 1.05, 'Lisse', '4A2F22', .04)
    for s in (-1, 1): prisme(m, [(s * .8, h - 1.9), (s * 2.9, h - .9), (s * 3.1, h - .2), (s * 2.2, h - .5), (s * .8, h - .9)], -.14, .14, 'Bois', teintes[2], .06, dos=True)
    m.cylindre(0, 0, 1.1, 0, h, 'Wood')


def pirogue(m, teinte='B5743F'):
    """Pirogue à balancier, le long de z, posée sur le sable."""
    k = 11; s = np.linspace(-1, 1, k); L = 13.; w = 1.05 * (1 - np.abs(s) ** 2.8) ** .7 + .03; hb = 1.35 + .85 * np.abs(s) ** 3; a = np.linspace(-pi, 0, 9); V = np.stack([np.stack([q * np.cos(a), .15 + .5 * abs(u) ** 3 + b * (1 + np.sin(a)), np.full(9, u * L / 2)], 1) for u, q, b in zip(s, w, hb)]); e = np.cross(V[5, 4] - V[4, 4], V[4, 5] - V[4, 4])[1] > 0; nappe(m, V, 'Bois', cases=np.broadcast_to(np.stack([coul('F6EBD2' if j in (0, 7) else teinte) for j in range(8)])[None], (k - 1, 8, 3)), envers=e, fil='z', lisse=60); I = V.copy(); I[..., 0] *= .8; I[..., 1] += .16; nappe(m, I, 'Bois', eclaircir(teinte, .72), envers=not e, fil='z', lisse=60)
    for j in (0, -1): tuyau(m, (V[:, j] + I[:, j]) / 2 + (0, .02, 0), .11, 'Bois', 'E8C596', 5)
    for z in (-2.2, 2.2): tuyau(m, [(-1.2, 1.55, z), (1.6, 1.75, z), (3.3, 1.35, z), (3.7, .55, z)], .13, 'Ecorce', ECORCE_, 5)
    tuyau(m, [(3.7, .9, -4.4), (3.7, .42, -3.4), (3.7, .4, 3.4), (3.7, .9, 4.4)], .32, 'Bois', 'D9A870', 7); [boite(m, -.85, .85, 1.1, 1.25, z - .3, z + .3, 'Bois', 'D9A870', .05, fil='x') for z in (-3.2, 0, 3.2)]; m.bloc(-.95, .95, 0, 1.15, -5., 5., 'Wood')      # à la hauteur des bancs


CATALOGUE.update(
    Cocotier1=lambda m: cocotier(m, 20, 3.2, 3), Cocotier2=lambda m: cocotier(m, 16, 5.4, 7), Cocotier3=lambda m: cocotier(m, 23.5, 2.2, 12), ArbreJungle1=lambda m: arbre_jungle(m, 25, 1.5, 4), ArbreJungle2=lambda m: arbre_jungle(m, 19.5, 1.25, 8, VERTS_[0]),
    Bananier=bananier, Fougere=fougere, Fougere2=lambda m: fougere(m, 1.9, 5), GrandesFeuilles3=lambda m: grandes_feuilles(m, 3.8, 3.4, 9, 11, '5FAE44'), TroncCouche=tronc_couche, TroncCouche2=lambda m: tronc_couche(m, 9.5, 1.7, 4), Totem1=totem, Totem2=lambda m: totem(m, 7.2, 3, ('3F8E8C', 'E8DCC0', 'C9473A')), Pirogue=pirogue, Pirogue2=lambda m: pirogue(m, '3F8E8C'),
    RocherNoir1=lambda m: rocher_noir(m, 5.6, 14, 1.05, (-1.36, -.72, -.2, 5.25), (-.15, .35, -.2, 5.18), (1.27, 4.12, 1.54, 2.51)), RocherNoir2=lambda m: rocher_noir(m, 7., 11, .95, (1.87, -1.49, -1.09, 6.24), (.79, -.67, .69, 6.51), (.16, 1.84, .3, 4.54), (-3.39, 1.28, -.56, 3.81)))
