"""Le camp de Mont-Boucan : une palissade de rondins, trois grandes portes, une cour de terre battue, une longue maison de planches au fond, et deux
paillotes à hamacs. Mêmes mesures que les camps des autres maps (voir fort_village.camp) : le jeu y attend les départs, les barrières et le stand."""
from boucan_bois import *

HAUT = 12.                                    # hauteur de la palissade
PORTES_ = (-30, 0, 30)


def pieu(m, x, z, y0, y1, r, teinte): h = y1 - r * 1.5; tuyau(m, [(x, y0, z), (x, h, z)], r, 'Ecorce', teinte, 7, bouts=False); tourner(m, [(r, h), (.05, y1)], 'Bois', eclaircir(COUPE, .9), 7, lisse=50, c=(x, z))


def palissade(m, axe, u0, u1, w, y1=HAUT, graine=0, y0=-1.2):
    """Pieux serrés le long d'un axe, deux traverses liées derrière. Le volume est posé par le camp."""
    g = np.random.default_rng(graine); n = max(1, round((u1 - u0) / 1.42)); d = (u1 - u0) / n
    for i in range(n): u = u0 + (i + .5) * d; k = g.uniform(-.14, .14); pieu(m, *((u, w + k) if axe == 'x' else (w + k, u)), y0, y1 + g.uniform(-.2, .9), d * .56 * g.uniform(.94, 1.08), eclaircir(ECORCE_, g.uniform(.84, 1.08)))


def traverses(m, axe, u0, u1, w, H=(3.4, 9.), r=.3): p = lambda u, y: (u, y, w) if axe == 'x' else (w, y, u); [rondin(m, p(u0, y), p(u1, y), r, ECORCE2, 6, col=None) for y in H]


def portail(m, u, z):
    """Une porte de la palissade : deux gros mâts, un linteau, des pieux courts au-dessus, le tout lié de corde."""
    for s in (-1, 1): x = u + s * 5.4; rondin(m, (x, -1.2, z), (x, 14.2, z), .88, 'A67E57', 9, col=None, bouts=(False, True)); [tuyau(m, [(x + .98 * cos(t), 10.1 + .09 * t, z + .98 * sin(t)) for t in np.linspace(0, 6 * pi, 28)], .13, 'Lisse', CORDE, 4, bouts=False)]; m.bloc(*sorted((u + s * 4.52, u + s * 6.3)), -1, 14, z - .9, z + .9, 'Wood')
    rondin(m, (u - 7.2, 10.7, z), (u + 7.2, 10.7, z), .82, 'A67E57', 9, col=None); palissade(m, 'x', u - 4.5, u + 4.5, z, 13., int(u) + 70, y0=11.); m.bloc(u - 4.6, u + 4.6, 9.85, 12.6, z - .8, z + .8, 'Wood')


def mirador(m, x, z, s, g=0):
    """Tour de guet au coin de la palissade : quatre mâts penchés, une plate-forme, un toit de paille."""
    for a, b in ((-1, -1), (-1, 1), (1, -1), (1, 1)): rondin(m, (x + a * 2.7, -1.2, z + b * 2.7), (x + a * 2.1, 22.4, z + b * 2.1), .42, ECORCE2, bouts=(False, True), col=None)
    for a in (-1, 1): [rondin(m, (x + a * 2.6 * p, y, z - 2.6 * p), (x + a * 2.5 * p, y + 5., z + 2.5 * p), .2, ECORCE_, 6, col=None) for y, p in ((1.5, 1.), (8., .95))]
    plancher(m, x - 3.4, x + 3.4, z - 3.4, z + 3.4, 15.2, 'x', PLANCHE, g, col=None); garde(m, [(x + a * 3.2, 15.2, z + b * 3.2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))], 2.6, 6.4, col=False); paillasse(m, x, 22.3, z, 5.2, 4.6, graine=g, col=False); m.bloc(x - 3, x + 3, -1, 24, z - 3, z + 3, 'Wood')
    with m.repere((x, 0, z - 3.5), ry=180): banniere(m, 0, 15.6, 2.8, s, z=.2)


def hamac(m, a, b, teinte):
    """Hamac de toile entre deux points."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = unite((b - a) * (1, 0, 1)); c = np.cross(Y, d); t = np.linspace(0, 1, 11); w = 1.25 * np.sin(np.pi * np.clip(t * .8 + .1, 0, 1)) ** .7; q = np.linspace(-1, 1, 6); P = chainette(a, b, 2.1, 10); V = np.stack([[p + c * w[i] * k + Y * (.7 * k * k * (w[i] / 1.25)) for k in q] for i, p in enumerate(P)])[1:-1]; C = np.where(np.arange(5) % 2 == 0, 1., 0.)[None, :, None] * (coul(teinte) - coul('FBF0DA')) + coul('FBF0DA'); C = np.broadcast_to(C, (V.shape[0] - 1, 5, 3))
    for e in (False, True): nappe(m, V, 'Lisse', cases=C * (.85 if e else 1.), envers=e, lisse=60)
    [tuyau(m, [o, V[i, k]], .06, 'Lisse', CORDE, 4, bouts=False) for o, i in ((a, 0), (b, -1)) for k in (0, 2, 3, 5)]


def paillote(m, x0, x1, z0, z1, s, graine=0):
    """Un toit de paille sur des poteaux ; deux hamacs, et de quoi s'asseoir."""
    H = 8.4; g = np.random.default_rng(graine); xm = (x0 + x1) / 2; pilotis(m, [(x, z) for x in (x0 + .8, xm, x1 - .8) for z in (z0 + .6, z1 - .6)], -1.2, H + .3, .4, ECORCE_); [rondin(m, (x0 - .4, H, z), (x1 + .4, H, z), .34, ECORCE2, col=None) for z in (z0 + .6, z1 - .6)]; [rondin(m, (x, H + .5, z0), (x, H + .5, z1), .28, ECORCE2, 6, col=None) for x in (x0 + .8, xm, x1 - .8)]
    chaume(m, x0, x1, z0, z1, H + .5, 5., 'x', 1.5, 1.1, graine=graine); [hamac(m, (a + .9, 5.4, z1 - 1.5), (b - .9, 5.4, z1 - 1.5), s['equipe']) for a, b in ((x0 + .8, xm), (xm, x1 - .8))]
    m.bloc(x0 + 2.6, xm - 1.6, 0, 3.6, z1 - 2.5, z1 - .5, 'Fabric'); m.bloc(xm + 1.6, x1 - 2.6, 0, 3.6, z1 - 2.5, z1 - .5, 'Fabric')


def maison(m, x0, x1, z, s):
    """La longue maison du fond : une façade de planches sous un grand toit de paille ; ce qui est derrière ne se voit pas."""
    T = 12.4; fen_ = [Trou(u - 2., u + 2., 3.6, 7.4) for u in (-35, -24, -13, 13, 24, 35)]; por_ = Trou(-3.4, 3.4, 0, 8.4); cloison(m, 'x', z, -1, x0, x1, -.6, T, [por_, *fen_], 'BE915F', col=None); m.bloc(x0 - 1.6, x1 + 1.6, -1, T + 6, z, z + 4, 'WoodPlanks'); m.grille('Lisse', (x0, -.6, z + .9), X * (x1 - x0), Y * (T + .6), 1, 1, -Z, teinte='2C2420')
    with sur_mur(m, 'x', z, -1) as f:
        for i, t in enumerate(fen_):   # des stores de roseaux, plus ou moins baissés
            u = f(t.u); h = (1.5, 2.6, .9)[i % 3]
            with m.repere((u, 7.4, .32), rx=-9): boite(m, -2.15, 2.15, -h, .1, -.08, .1, 'Chaume', 'F2D79A', .03); tuyau(m, [(-2.3, -h, 0), (2.3, -h, 0)], .16, 'Ecorce', ECORCE_, 6)
        porte_bois(m, Trou(-3.4, 0, 0, 8.4), f, s['porte'], .35, False); porte_bois(m, Trou(0, 3.4, 0, 8.4), f, s['porte'], .35, False)
        for x in np.linspace(x0 + .8, x1 - .8, 9):
            if abs(x) > 4.6: rondin(m, (x, -1.2, .35), (x, T + .4, .35), .42, ECORCE2, col=None)
        [rondin(m, (e * 4.7, -1.2, .4), (e * 4.7, T + .4, .4), .5, 'A67E57', 8, col=None) for e in (-1, 1)]; [banniere(m, e * 7.4, 10.9, 2.7, s, z=.9) for e in (-1, 1)]; [lanterne(m, e * 4.7, 7.6, .8, 1.2) for e in (-1, 1)]
    chaume(m, x0, x1, z - .4, z + 11, T, 7.2, 'x', 1.7, .6, graine=9, col=False); tuyau(m, [(0, T + 6, z + 3.), (0, T + 19, z + 3.)], .2, 'Ecorce', 'E9DDC8', 6); drapeau(m, 0, T + 18.8, z + 3., s, 8.4, 5.4)
    with m.repere((0, T + .2, z - 2.), ry=180): prisme(m, [(-5.4, -.6), (5.4, -.6), (0, 5.6)], 0, .5, 'Bois', 'C99A66', .1, dos=True, fil='y'); medaillon(m, 0, 1.6, .5, 1.7, s); [rondin(m, (e * 6.2, -1.5, .6), (-e * 1.1, 7., .6), .3, ECORCE2, 6, col=None) for e in (-1, 1)]


def camp(s):
    m = Modele('Camp' + s['nom']); x0, x1, z0, z1 = BASE; w = z0 + 1; zf = z1 - 2.; U = [x0 + 2.8] + [v for u in PORTES_ for v in (u - 6.2, u + 6.2)] + [x1 - 2.8]
    for i, (a, b) in enumerate(zip(U[::2], U[1::2])): palissade(m, 'x', a, b, w, graine=80 + i); traverses(m, 'x', a - .3, b + .3, w + .95); m.bloc(a - .4, b + .4, -1, HAUT, z0 + .1, z0 + 1.9, 'Wood')
    [portail(m, u, w) for u in PORTES_]; [mirador(m, x, w + .6, s, i) for i, x in enumerate((x0 + 1.4, x1 - 1.4))]
    # l'enseigne, au-dessus de la porte du milieu ; les couleurs de l'équipe
    with sur_mur(m, 'x', w - .5, -1) as f:
        enseigne(m, 'camp_bleu' if s['nom'] == 'Bleus' else 'camp_rouge', 0, HAUT + 1.9, 11., .1, lampes=2, recto_verso=True); [rondin(m, (e * 5.4, 13., -.4), (e * 5.4, HAUT + 7., -.4), .4, ECORCE2, col=None) for e in (-1, 1)]
        [banniere(m, f(u), 10.6, 3.3, s, z=.75) for u in (-15, 15)]; [lanterne(m, f(u + e * 5.4), 8.4, .45, 1.2) for u in PORTES_ for e in (-1, 1)]
    with sur_mur(m, 'x', w + .5, 1) as f: [banniere(m, q * 15, 10.6, 3.3, s, z=.9) for q in (-1, 1)]; [lanterne(m, q * 23., 8.2, .7, 1.2) for q in (-1, 1)]
    image_sol(m, s['rosace'], 0, .05, 107.8, 11)
    for x, sens in ((x0, 1), (x1, -1)):
        c = x + sens * .8; u = 107.5; palissade(m, 'z', z0 + 4.6, u - 3.4, c, graine=int(x) + 200); palissade(m, 'z', u + 3.4, zf + 1, c, graine=int(x) + 201); palissade(m, 'z', u - 3.4, u + 3.4, c, 12.4, int(x) + 202, 9.6); [traverses(m, 'z', a, b, c + sens * .9) for a, b in ((z0 + 4, u - 3.6), (u + 3.6, zf))]; m.bloc(*sorted((x - sens * .4, x + sens * 1.6)), -1, HAUT, z0, z1 + 2, 'Wood')
        with sur_mur(m, 'z', x + sens * 1.6, sens) as f:
            v = f(u); t = Trou(u - 2.5, u + 2.5, 0, 8.2); m.grille('Lisse', (v - 3.4, -.5, -1.), X * 6.8, Y * 10.4, 1, 1, Z, teinte='2C2420'); porte_bois(m, t, f, s['porte'], .3, False); [rondin(m, (v + e * 3.1, -1.2, 0), (v + e * 3.1, 10.2, 0), .55, 'A67E57', 8, col=None) for e in (-1, 1)]; rondin(m, (v - 4.4, 9.1, 0), (v + 4.4, 9.1, 0), .6, 'A67E57', 8, col=None); store(m, v, 9.9, 9.6, 3.2, *s['store'], chute=1.3, retombe=.6)
            if sens > 0:   # par ici, le stand de tir
                enseigne(m, 'stand', v, 10.6, 7.4, .7)
                for q in (-1, 1):
                    with bien_rond(m, v + q * 5.2, 6.4): rond(m, 0, 0, .5, 1.12, .25, 'Bois', BOIS2, 22, .06, axe='z'); disque_image(m, 'cible', 0, 0, .78, 1.0, 22)
            else: medaillon(m, v, 11.6, .4, 1.3, s)
    maison(m, x0 + 1.6, x1 - 1.6, zf, s); [paillote(m, *sorted((q * 17.4, q * 38.6)), 111.4, 118.6, s, 3 + q) for q in (-1, 1)]
    return m
