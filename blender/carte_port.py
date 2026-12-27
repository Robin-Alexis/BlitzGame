"""Le port : cale sèche, ferry « Le Boulonnais », grue portique, phare, tour de l'horloge, remparts et sols.
moitie(s) : tout ce qui se répète en tournant de 180° (moitié sud) ; centre() : ce qui n'existe qu'une fois."""
from carte_ville import *

CALE = (-50, 50, 19, 16, -14, -7)          # x0, x1, bord du quai, pied du mur, fond, banquette
ESCALIER_CALE = (-50, -28, 11, 16)
TOUR = (62, 80, -9, 9); H_TOUR = 13
REMPART = (80, 86, 88.6); CHEMIN = 10       # face ville, fin du chemin, face mer
ESCALIER_REMPART = (74.4, 80, 62, 78); GUERITE = (36, 45)
COQUE, COQUE2, CARENE, ORANGE, JAUNE, BLANC_CASSE = '1F8590', 'F6EBD2', 'BE5642', 'E8743A', 'F4B62E', 'F8EED8'
LARG = 11.                                   # demi-largeur du ferry
PASSERELLES = ((19, 25, 1), (31.5, 36.5, -1))  # ouvertures du bastingage, côté x > 0


def sols(m, s):
    """Quais, places, rues : tout le sol à y 0, moins les bâtiments."""
    x0, x1, zq = -80, 80, CALE[2]; bat = [HALLE, CAFE, (*HANGAR[:3], HANGAR[3]), BASE]; xs = sorted({v + d for b in bat for v in b[:2] for d in (-1.6, 1.6)} | {-78.4, 78.4, -72.8, 72.8, -60.4, 60.4}); zs = [zq + 1.4, 26, 42.4, 48, 85.6, 95.4]
    couronne = (CALE[0] - 2.4, CALE[1] + 2.4, -1, zq + 2.4); tour = [(62, 80, -9, 9), (-80, -62, -9, 9)]
    sol(m, x0, x1, 0, 45, 0, 'Dalles', 'E9DCC6', [couronne, HANGAR, *tour], xs=xs, zs=zs + [9, 11], col=None); sol(m, x0, x1, 46.4, 97, 0, 'Paves', 'E2D6C6', bat, xs=xs, zs=zs, col=None); n = 32
    for i in range(n): a, b = x0 + 160 * i / n, x0 + 160 * (i + 1) / n; [m.grille('Taille', (p, 0, 45), X * (q - p), Z * 1.4, 1, 1, Y, teinte=eclaircir('E3D3B0', .95 + .05 * (i % 2))) for p, q in ((a, min(b, HANGAR[0])), (max(a, HANGAR[1]), b)) if q > p]
    blocs_sol(m, x0, x1, 0, 97, -1.5, 0, [(CALE[0], CALE[1], -1, zq), HALLE, CAFE, HANGAR], 'Cobblestone')
    for a, b in ((-80, -44), (44, 80)): m.bloc(a, b, -1.5, 0, 97, 99, 'Cobblestone')
    # couronnement de la cale : gros blocs de granit clair, et bande jaune
    k = 20
    for i in range(k): a, b = CALE[0] - 2.4 + (CALE[1] - CALE[0] + 4.8) * i / k, CALE[0] - 2.4 + (CALE[1] - CALE[0] + 4.8) * (i + 1) / k; boite(m, a, b, -1.1, 0, zq - .3, zq + 2.4, 'Taille', eclaircir('EBDDBD', .94 + .06 * ((i * 3) % 4) / 3), .14, sans='yZ')
    for sg in (-1, 1):
        for i in range(4): a, b = zq - .3 - 4.7 * i, max(0, zq - .3 - 4.7 * (i + 1)); q = sorted((sg * (CALE[1] - .3), sg * (CALE[1] + 2.4))); boite(m, *q, -1.1, 0, b, a, 'Taille', eclaircir('EBDDBD', .94 + .05 * (i % 2)), .14, sans='y' + ('X' if sg > 0 else 'x'))
    with m.repere((0, .02, 0)):
        for a, b in ((-48, -36.6), (-31.4, 18.6), (25.4, 48)): m.grille('Lisse', (a, 0, zq + 1.5), X * (b - a), Z * .55, max(1, round((b - a) / 5)), 1, Y, teinte='F0BE3C')
        [m.grille('Metal', (-52, .0, z), X * 104, Z * .32, 12, 1, Y, teinte='8A7A6E') for z in (26.2, 27.5)]


def cale(m, s):
    """Cale sèche, côté sud : fond, banquette, murs, escalier, portail de la galerie, moitié des portes."""
    x0, x1, zq, zp, F, B = CALE; g0, g1 = GALERIE[:2]; e = ESCALIER_CALE; c = 'D9CDB6'
    sol(m, x0, x1, 0, zp, F, 'Granit', 'B9B4A8', [(x0, x1, -1, .8)], xs=(-30, 30), zs=(3, 9, 14.6), col=None); m.bloc(x0 - 2, x1 + 2, F - 2, F, 0, zp + 3, 'Concrete'); m.grille('Lisse', (x0, F - .35, 0), X * 100, Z * .8, 14, 1, Y, teinte='4A5A62'); m.grille('Granit', (x0, F - .35, .8), X * 100, Y * .35, 14, 1, -Z, teinte='8E897E')
    mur(m, 'x', x0, x1, zp, zp + 1, F, B, ('Granit', c), None, [Trou(g0 - 1.6, g1 + 1.6, F, B)], col=None, pas=5); mur(m, 'x', x0, x1, zq, zq + 1, B, -1, ('Granit', c), None, [Trou(g0 - 1.6, g1 + 1.6, B, -1)], col=None, pas=5); sol(m, x0, x1, zp, zq, B, 'Taille', 'E0D2B2', [(g0 - 1.6, g1 + 1.6, zp, zq)], pas=5)
    n = 18  # nez de la banquette
    for i in range(n):
        a, b = x0 + 100 * i / n, x0 + 100 * (i + 1) / n
        if b < g0 - 1.6 or a > g1 + 1.6: boite(m, a + .02, b - .02, B - .7, B + .02, zp - .25, zp + 1.2, 'Taille', eclaircir('E6D8B8', .94 + .05 * (i % 2)), .12, sans='ZyxX')
    for a, b in ((x0 - 2, g0), (g1, x1 + 2)): m.bloc(a, b, F, B, zp, zq, 'Slate'); m.bloc(a, b, F, 0, zq, zq + 2, 'Slate')
    # portail de la galerie
    p0, p1 = g0 - 1.6, g1 + 1.6; P = Trou(g0, g1, F, F + 9.2, 3.8); mur(m, 'x', p0, p1, zp - .6, zq + .4, F, -3.6, ('Pierre', BLANC), None, [P], 'ab', dessus=('Taille', PIERRE), tableau=('Pierre', 'EADCC0'), col=None); m.bloc(p0, g0, F, -3.6, zp - .6, zq, 'Slate'); m.bloc(g1, p1, F, -3.6, zp - .6, zq, 'Slate'); m.bloc(g0, g1, F + 9.2, -3.6, zp - .6, zq, 'Slate'); m.bloc(g0, g1, -4.8, 0, zq, zq + 2, 'Slate'); mur(m, 'x', p0, p1, zq, zq + .5, -3.6, -1, ('Granit', c), None, col=None)
    with sur_mur(m, 'x', zp - .6, -1) as f: encadrer(m, P, f, 1.2, .4); image(m, 'cale', f(40) - 2.4, f(40) + 2.4, -4.95, -3.75, .32); [lanterne(m, f(u), -6.2, 0, 1.3) for u in (g0 - .9, g1 + .9)]
    escalier(m, *e, F, 0, 'x', 'Taille', 'E6D8B8', joues=('Granit', c)); rambarde(m, [(e[1], F, e[2] + .2), (e[0], 0, e[2] + .2)], GARDE, 'F4B62E', pas=4.4); m.bloc(x0 - 2, x0, F, 0, 0, zp + 3, 'Slate'); m.bloc(x1, x1 + 2, F, 0, 0, zp + 3, 'Slate')
    for sg in (-1, 1):  # bouts : mur et demi-porte d'acier
        x = sg * x1; w = sorted((x, x + sg)); mur(m, 'z', 8.5, zq, *w, F, -1, *((None, ('Granit', c)) if sg < 0 else (('Granit', c), None)), col=None, pas=5); boite(m, *sorted((x, x - sg * 1.1)), F, .3, 7.4, 8.8, 'Taille', 'E3D4B2', .16, sans='y', col='Slate', pas=4)
        m.grille('Coque', (x + sg * .6, F, 0), Z * 7.4, Y * 14, 2, 3, (-sg, 0, 0), teinte='D07A48'); [boite(m, *sorted((x + sg * .6, x - sg * .1)), y, y + .7, 0, 7.4, 'Metal', 'C06C3E', .1, sans=('X' if sg > 0 else 'x') + 'zZ', pas=5) for y in (F + 1.2, -9.2, -5.4, -1.4)]; [boite(m, *sorted((x + sg * .6, x - sg * .2)), F, -.4, z - .3, z + .3, 'Metal', 'B8643A', .08, sans=('X' if sg > 0 else 'x') + 'y') for z in (0.31, 3.7)]; boite(m, *sorted((x + sg * 1.6, x - sg * .5)), -.5, .25, 0, 8.6, 'Metal', JAUNE, .1, sans='z')
        with m.repere((x - sg * .3, -6.8, 5.6), ry=-90 * sg), bien_rond(m, 0, 0): volant(m, 1.25, 'E2503C')
        jet = [(x - sg * .2, -10.6, 2.2), (x - sg * 1.3, -11.2, 2.3), (x - sg * 2.0, -12.6, 2.4), (x - sg * 2.2, F, 2.4)]; tuyau(m, jet, .2, 'Lisse', 'BFE4EE', 6, rayons=[.16, .2, .26, .34]); flaque(m, x - sg * 3.2, F + .03, 2.4, 2.6, 5)
    for x, z, r, g in ((-6, 9, 3.2, 1), (22, 4.5, 2.4, 2), (-24, 6, 2.2, 3), (31, 11.5, 2.6, 4)): flaque(m, x, F + .03, z, r, g)
    # tins sous la quille, étais
    for x in (5, 14, 23, 32): tin(m, x, 0, 3.0, 3.4, F, -7.05)
    for x, y in ((-14, -2.6), (9.5, -2.6), (30.5, -3.2)): z = demi(abs(x)) * 1.0; poutre(m, (x, y, zq + .1), (x, y + .5, z + .05), .75, .75, 'Bois', 'C99A66', .1, col='Wood')
    for x in (-39, -20, 2, 24): tuyau(m, [(x + q, y, zq - .06) for q, y in ()] or [(x, -1.0, zq - .25), (x, -6.9, zq - .25)], .1, 'Metal', FER, 5); tuyau(m, [(x + 1.6, -1.0, zq - .25), (x + 1.6, -6.9, zq - .25)], .1, 'Metal', FER, 5); [tuyau(m, [(x, y, zq - .25), (x + 1.6, y, zq - .25)], .08, 'Metal', FER, 5, bouts=False) for y in np.arange(-6.4, -1, .9)]


def flaque(m, x, y, z, r, graine):
    g = np.random.default_rng(graine); a = np.linspace(0, 2 * pi, 17)[:-1]; k = r * (.8 + .22 * np.sin(a * 2 + g.uniform(0, 6)) + .10 * np.sin(a * 5 + g.uniform(0, 6))); P = np.stack([x + np.cos(a) * k * 1.4, np.full(16, y), z + np.sin(a) * k], 1); i = np.arange(16); Q = P + (P - (x, y, z)) * .10; Q[:, 1] = y - .015
    m.ajouter('Lisse', np.r_[[(x, y, z)], P], np.tile(Y, (17, 1)), np.stack([np.zeros(16, int), 1 + i, 1 + (i + 1) % 16], 1), teinte=np.r_[[coul('6FA9B8')], np.tile(coul('8FC3CC'), (16, 1))]); m.ajouter('Lisse', np.r_[P, Q], np.tile(Y, (32, 1)), np.r_[np.stack([i, (i + 1) % 16, (i + 1) % 16 + 16], 1), np.stack([i, (i + 1) % 16 + 16, i + 16], 1)], teinte='D5E6E2')


def volant(m, r, teinte):
    a = np.linspace(0, 2 * pi, 17)[:-1]; tuyau(m, [(r * cos(q), r * sin(q), .5) for q in a], .13, 'Metal', teinte, 6, boucle=True); [tuyau(m, [(0, 0, .45), (r * cos(q), r * sin(q), .5)], .08, 'Metal', teinte, 5, bouts=False) for q in a[::4]]; rond(m, 0, 0, 0, .25, .7, 'Metal', FER, 8, .05, axe='z')


def tin(m, x, z, lx, lz, y0, y1):
    """Pile de billots qui porte la coque."""
    n = 4; h = (y1 - y0) / n
    for i in range(n): k = 1 + .10 * (i % 2 == 0) - .05 * i; boite(m, x - lx / 2 * k, x + lx / 2 * k, y0 + i * h + .02, y0 + (i + 1) * h - .02, z - lz / 2 * k, z + lz / 2 * k, 'Bois' if i % 2 or i == n - 1 else 'Taille', ('C79A68', 'D4C7AE', 'B98A5C', 'D0A472')[i], .14, fil='x' if i % 2 else 'z')
    m.bloc(x - lx / 2, x + lx / 2, y0, y1, z - lz / 2, z + lz / 2, 'Wood')


# ------------------------------------------------------------------ le ferry
def demi(x):
    """Demi-largeur du ferry au niveau du pont."""
    t = np.clip((np.asarray(x, float) - 20) / 24, 0, 1); return LARG * (1 - t ** 2.4) ** .6
def fond(x): return -7 + 3.2 * np.clip((np.asarray(x, float) - 22) / 22, 0, 1) ** 2.2


def ferry(m, s):
    """Moitié x > 0 du ferry à deux avants ; l'autre moitié est la même, tournée."""
    X_ = np.r_[np.linspace(0, 20, 6), 20 + 24 * np.sin(np.linspace(0, pi / 2, 15)[1:])]; W = demi(X_); W[-1] = 0; Fd = fond(X_); t = np.clip((X_ - 20) / 24, 0, 1); PONT, HAUT = 4., 6.2     # pont, haut du bastingage
    bas = lambda k: 1 - k * t ** 1.6                                              # la coque se resserre vers le bas à l'avant
    niveaux = [(0 * W, Fd), (.60 * W * bas(.45), Fd), (.86 * W * bas(.42), Fd + .7), (.97 * W * bas(.36), Fd + 2.2), (W * bas(.28), np.full(len(W), -1.3)), (W * bas(.25), np.full(len(W), -.5)), (W * bas(.10), np.full(len(W), 2.)), (W, np.full(len(W), PONT)), (W * 1.0, np.full(len(W), HAUT))]; L = np.r_[0, np.cumsum(np.hypot(np.diff(X_), np.diff(W)))]
    Xb = [X_ - (X_ - 20).clip(0) * k for k in (.10, .10, .09, .075, .045, .04, .012, 0, 0)]
    def bandeau(i, j, teinte, sg, mat='Coque', dedans=0.):
        V = np.stack([np.stack([Xb[k], niveaux[k][1], sg * np.maximum(niveaux[k][0] - dedans, 0)], 1) for k in range(i, j + 1)], 1); h = np.cumsum(np.r_[0, [np.hypot(*(np.array(niveaux[k]) - np.array(niveaux[k - 1]))).max() for k in range(i + 1, j + 1)]]) + niveaux[i][1][0]; uv = np.stack(np.broadcast_arrays(L[:, None] * sg, -h[None]), -1) / TUILE[mat]; ref = np.cross(V[1, 0] - V[0, 0], V[0, 1] - V[0, 0]); nappe(m, V, mat, teinte, uv, envers=((ref[2] * sg if abs(ref[2]) > 1e-6 else -ref[1]) < 0) != (dedans > 0))
    for sg in (1, -1):
        bandeau(0, 4, CARENE, sg); bandeau(4, 5, COQUE2, sg); bandeau(5, 7, COQUE, sg)
        # bastingage, avec ses ouvertures
        ouv = [(a, b) for a, b, c in PASSERELLES if c == sg]; bornes = [0.] + [v for p in ouv for v in p] + [44.]
        for a, b in zip(bornes[::2], bornes[1::2]):
            q = np.unique(np.r_[a, X_[(X_ > a) & (X_ < b)], b]); w = demi(q); w[q >= 44] = 0; d = np.r_[0, np.cumsum(np.hypot(np.diff(q), np.diff(w)))]; nw = unite(np.stack([-np.gradient(w, q, edge_order=1) if len(q) > 1 else 0 * q, np.ones(len(q))], 1)); nw[q >= 43.9] = (1, 0); I = np.stack([q, w], 1) - nw * .55; I[:, 1] = np.maximum(I[:, 1], 0)
            for A, inv, c in ((np.stack([q, w], 1), False, BLANC_CASSE), (I, True, 'EFE0C0')): V = np.stack([np.c_[A[:, 0], np.full(len(q), y), sg * A[:, 1]] for y in (PONT, HAUT)], 1); r = np.cross(V[1, 0] - V[0, 0], V[0, 1] - V[0, 0]); nappe(m, V, 'Lisse', c, np.stack(np.broadcast_arrays(d[:, None], np.array([[-PONT, -HAUT]])), -1) / 8, envers=(r[2] * sg < 0) != inv)
            M = np.stack([q, w], 1) - nw * .27; M[:, 1] = np.maximum(M[:, 1], 0); tuyau(m, np.c_[M[:, 0], np.full(len(q), HAUT + .05), sg * M[:, 1]], .42, 'Bois', 'B06F40', 8); tuyau(m, np.c_[q, np.full(len(q), 5.1), sg * (w + .06)], .16, 'Lisse', ORANGE, 5, bouts=False)
            for u in (a, b):
                if 0 < u < 43: k = demi(u); boite(m, u - .3, u + .3, PONT - .1, HAUT + .5, *sorted((sg * (k + .1), sg * (k - .75))), 'Metal', JAUNE, .1)
            for p, r in zip(M, M[1:]):
                for u0, u1 in ((p, (p + r) / 2), ((p + r) / 2, r)) if np.hypot(*(r - p)) > 5 else ((p, r),): c, v = (u0 + u1) / 2, u1 - u0; m.bloc_libre((c[0], (PONT + HAUT) / 2 + .2, sg * c[1]), (.55, HAUT - PONT + .4, np.hypot(*v) + .3), tourne(np.degrees(atan2(v[0], sg * v[1]))), 'Metal')
        tuyau(m, np.c_[X_, np.full(len(X_), PONT - .35), sg * (W + .12)], .38, 'Lisse', '3A3F4C', 7, bouts=False)      # ceinture de caoutchouc
        for x in (2.6, 18.2, 28.8): k = demi(x); pneu(m, x, 1.4, sg * (k * (1 - .1 * max(0, (x - 20) / 24) ** 1.6) + .35), sg)
    q = np.r_[X_, X_[::-1][1:]]; P = np.stack([np.r_[X_, X_[::-1]], np.r_[W, -W[::-1]]], 1); P = P[np.r_[True, np.hypot(*np.diff(P, axis=0).T) > 1e-6]]; i = np.arange(len(X_)); V = np.concatenate([np.c_[X_, np.full(len(X_), PONT), f * W] for f in (-1, -.45, 0, .45, 1)]); n = len(X_); T = [np.stack([i[:-1] + a * n, i[1:] + a * n, i[1:] + (a + 1) * n], 1) for a in range(4)] + [np.stack([i[:-1] + a * n, i[1:] + (a + 1) * n, i[:-1] + (a + 1) * n], 1) for a in range(4)]; m.ajouter('Metal', V, np.tile(Y, (len(V), 1)), np.concatenate(T), teinte='74B097')
    for a, b in zip(np.r_[0, 20, np.arange(23, 45, 3)], np.r_[20, np.arange(23, 45, 3), 44]): w = float(demi((a + b) / 2)); m.bloc(a, b, max(-7, float(fond((a + b) / 2))), PONT, -w, w, 'Metal')
    superstructure(m); avant(m)
    with sur_mur(m, 'z', 0, 1): pass
    for sg in (1, -1):  # nom du navire de chaque côté
        with m.repere((10.6, 0, sg * (LARG + .04)), ry=0 if sg > 0 else 180): image(m, 'navire', -5.2, 5.2, -.15, 1.85, .0)


def pneu(m, x, y, z, sg):
    a = np.linspace(0, 2 * pi, 13)[:-1]
    with bien_rond(m, x, y, z): tuyau(m, [(.85 * cos(q), .85 * sin(q), 0) for q in a], .36, 'Lisse', '3A3B45', 7, boucle=True)
    tuyau(m, [(x, y + .9, z), (x, 3.7, z - sg * .1)], .07, 'Lisse', 'D8C49A', 4, bouts=False)


def superstructure(m):
    """Bloc central (moitié x > 0) : tunnel des voitures, pont supérieur à y 15, timonerie, cheminée, escalier."""
    P, T = 4., 15.; xs = 14.; c, bord = BLANC_CASSE, ORANGE
    for sg in (1, -1):
        z0, z1 = 5., 7.6; a, b = sorted((sg * z0, sg * z1)); tr = [Trou(u - 1.5, u + 1.5, 8.2, 11.4, 0, genre='f') for u in (2.6, 7, 11.4)]
        mur(m, 'x', 0, xs, a, b, P, T - 1.2, ('Metal', c), ('Metal', c), tr, 'b', col=None, tableau=('Lisse', bord)); m.bloc(0, xs, P, T - 1.2, a, b, 'Metal'); boite(m, 0, xs + .1, P, P + .9, a - .15, b + .15, 'Metal', bord, .1, sans='xy')
        for w, k in ((sg * z1, sg), (sg * z0, -sg)):
            with sur_mur(m, 'x', w, k) as f:
                for t in tr: image(m, 'vitre1', f(t.u) - 1.5, f(t.u) + 1.5, t.y0, t.y1, -.5); [boite(m, *q, -.1, .14, 'Metal', FER2, .05, sans='z') for q in ((f(t.u) - 1.75, f(t.u) + 1.75, t.y1, t.y1 + .25), (f(t.u) - 1.75, f(t.u) + 1.75, t.y0 - .25, t.y0), (f(t.u) - 1.75, f(t.u) - 1.5, t.y0, t.y1), (f(t.u) + 1.5, f(t.u) + 1.75, t.y0, t.y1))]
        with sur_mur(m, 'x', sg * z1, sg) as f, bien_rond(m, f(4.8), 6.6, .1): bouee(m, 0, 0, 0)
        with sur_mur(m, 'x', sg * z0, -sg) as f: image(m, 'rayures', f(7) - 6.6, f(7) + 6.6, 5.0, 5.55, .02); lampe_plate(m, f(4.8), 12.2, .0); lampe_plate(m, f(9.2), 12.2, .0)
        with sur_mur(m, 'z', xs, 1) as f: image(m, 'danger', f(sg * 6.3) - .9, f(sg * 6.3) + .9, 8.4, 10.2, .02)
    boite(m, 0, xs + .8, T - 1.2, T, -8.6, 8.6, 'Metal', c, .16, sans='x', col='Metal', pas=4); m.grille('Bois', (0, T + .01, -8.3), X * (xs + .5), Z * 16.6, 4, 5, Y, teinte='E0B98A', fil='x'); boite(m, 0, xs + .95, T - .85, T - .45, -8.75, 8.75, 'Metal', bord, .06, sans='x')
    m.grille('Lisse', (0, P + .02, -.22), X * 3.4, Z * .44, 1, 1, Y, teinte='F6EBD2'); [m.grille('Lisse', (u, P + .02, -.22), X * 3, Z * .44, 1, 1, Y, teinte='F6EBD2') for u in (6.5, 12.5, 18.5, 24.5)]
    # garde-corps du pont supérieur : panneaux pleins et tubes
    esc = (-8.2, -3.8)
    for a, b in ((-8.4, esc[0] - .1), (esc[1], 8.4)):
        if b - a > 1: panneau_bord(m, 'z', xs + .4, a, b, T, bord if False else c)
    for sg in (1, -1): panneau_bord(m, 'x', sg * 8.3, 0, xs + .4, T, c, ouverture=(5.2, 9.4) if sg > 0 else None)
    escalier(m, xs + .6, 27, *esc, P, T, 'x', 'Metal', 'B9C4C6', plein=False, bi=.05, col='DiamondPlate'); [poutre(m, (27, P + .15, z), (xs + .6, T - .1, z), .25, .95, 'Metal', JAUNE, .05) for z in esc]; [rambarde(m, [(27, P, z), (xs + .6, T, z)], GARDE, JAUNE) for z in esc]
    # timonerie : porte ouverte vers l'avant, vitres sur les côtés
    a, h = 4.4, 8.; tr = [Trou(-1.9, 1.9, T, T + 6.4)]; mur(m, 'z', -3.7, 3.7, a - .5, a, T, T + h, ('Metal', c), ('Metal', c), tr, col=None, tableau=('Lisse', bord)); blocs_mur(m, 'z', -3.7, 3.7, a - .5, a, T, T + h, tr, 'Metal')
    for sg in (1, -1): w = sorted((sg * 3.2, sg * 3.7)); t = Trou(-1, a - 1., T + 3.2, T + 6.2); mur(m, 'x', 0, a, *w, T, T + h, ('Metal', c), ('Metal', c), [Trou(0, a - 1., T + 3.2, T + 6.2)], col=None, tableau=('Lisse', bord)); m.bloc(0, a, T, T + h, *w, 'Metal'); boite(m, 0, a, T, T + .8, *sorted((sg * 3.6, sg * 3.85)), 'Metal', bord, .06, sans='x'); m.grille('Lisse', (0, T + 3.2, sg * 3.45), X * (a - 1), Y * 3, 1, 1, (0, 0, sg), teinte='8CC3D6'); m.grille('Lisse', (0, T + 3.2, sg * 3.44), X * (a - 1), Y * 3, 1, 1, (0, 0, -sg), teinte='8CC3D6'); boite(m, -.12, .12, T + 3.2, T + 6.2, *w, 'Metal', FER2, .04)
    boite(m, 0, a + 1., T + h, T + h + .5, -4.5, 4.5, 'Metal', bord, .14, sans='x', col='Metal'); boite(m, 0, a + .5, T + h + .5, T + h + .9, -4., 4., 'Metal', c, .12, sans='xy'); boite(m, a - .1, a + .35, T + 6.4, T + 7, -2.3, 2.3, 'Metal', bord, .06)
    cheminee(m, 9.6, 0, T)
    tuyau(m, [(1.6, T + h + .8, 2.6), (1.6, T + h + 7, 2.6)], .14, 'Metal', c, 6); tuyau(m, [(1.6, T + h + 5.6, 1.4), (1.6, T + h + 5.6, 3.8)], .1, 'Metal', c, 5); boite(m, 1.25, 1.95, T + h + 4.2, T + h + 4.6, 1.4, 3.8, 'Metal', ORANGE, .08)
    corne(m, 2.7, T + h + .9, -2.4)   # sur le toit : sur un pont, elle arrive au visage


def lampe_plate(m, x, y, z): boite(m, x - .9, x + .9, y - .3, y + .3, z, z + .3, 'Metal', FER2, .06, sans='z'); boite(m, x - .75, x + .75, y - .2, y + .2, z + .2, z + .42, 'Lisse', 'FFEDB0', .06, sans='z')
def corne(m, x, y, z, teinte=ORANGE):
    """Manche à air de navire."""
    a = np.linspace(0, pi / 2, 6); tuyau(m, [(x, y, z), (x, y + 2.2, z)] + [(x + 1.1 - 1.1 * cos(q), y + 2.2 + 1.1 * sin(q), z) for q in a[1:]], .62, 'Metal', BLANC_CASSE, 10, bouts=False, rayons=[.62] * 4 + [.7, .82, .98]); rond(m, x, y, z, .85, .3, 'Metal', teinte, 12, .06)
    with m.repere((x + 1.1, y + 3.3, z), rz=-90): tourner(m, [(.98, -.02), (1.06, .1), (.96, .16)], 'Metal', teinte, 10); tourner(m, [(.98, .02), (0, .02)], 'Lisse', '6B2F22', 10)


def bouee(m, x, y, z, r=1.05):
    a = np.linspace(0, 2 * pi, 17)[:-1]
    for i in range(4): q = np.linspace(i * pi / 2 + .2, (i + 1) * pi / 2 - .2, 6); tuyau(m, [(x + r * cos(k), y + r * sin(k), z + .3) for k in q], .33, 'Lisse', ORANGE, 8, bouts=False); q = np.linspace((i + 1) * pi / 2 - .22, (i + 1) * pi / 2 + .22, 4); tuyau(m, [(x + r * cos(k), y + r * sin(k), z + .3) for k in q], .36, 'Lisse', 'FFF6E2', 8)


def panneau_bord(m, axe, w, a, b, y, teinte, h=GARDE, ouverture=None):
    L = [(a, b)] if not ouverture else [(a, ouverture[0]), (ouverture[1], b)]
    for p, q in L: k = (p, q, y, y + h, w - .15, w + .15) if axe == 'x' else (w - .15, w + .15, y, y + h, p, q); boite(m, *k, 'Metal', teinte, .06, sans='y', col='Metal'); k = (p - .1, q + .1, y + h - .1, y + h + .25, w - .28, w + .28) if axe == 'x' else (w - .28, w + .28, y + h - .1, y + h + .25, p - .1, q + .1); boite(m, *k, 'Bois', 'B06F40', .08); k = (p, q, y + 1.0, y + 1.45, w - .19, w + .19) if axe == 'x' else (w - .19, w + .19, y + 1.0, y + 1.45, p, q); boite(m, *k, 'Metal', ORANGE, .03)


def cheminee(m, x, z, y, r=1.9, h=9.5):
    """Cheminée ovale à bandes, marquée d'un écrou."""
    with m.repere((x, y, z)):
        with m.repere(ech=1.): m.R = m.R @ np.diag([1.25, 1, 1.]); tourner(m, [(r + .3, 0), (r + .3, .5), (r, .7), (r * .97, h * .42), (r * .96, h * .72), (r * .95, h * .80), (r * .94, h - .7), (r + .12, h - .5), (r + .12, h), (r - .25, h), (r - .3, h - .8), (0, h - .8)], 'Metal', n=20, teintes=[FER2, FER2, ORANGE, ORANGE, BLANC_CASSE, ORANGE, ORANGE, '3A3F4C', '3A3F4C', '3A3F4C', '26282F'])
        for sg in (1, -1):
            with m.repere((0, h * .30, sg * r * .99), ry=0 if sg > 0 else 180), bien_rond(m, 0, 0): prisme(m, [(1.0 * cos(a), 1.0 * sin(a)) for a in np.radians(np.arange(0, 360, 60))], -.3, .18, 'Lisse', BLANC_CASSE, .06, [[(.45 * cos(a), .45 * sin(a)) for a in np.linspace(0, 2 * pi, 13)[:-1]]])
        m.bloc(-2.4, 2.4, 0, h, -1.9, 1.9, 'Metal')


def avant(m):
    """Équipement de l'avant : guindeau, écoutille, bittes, hélice et safran sous la coque."""
    P = 4.; boite(m, 29.2, 33.2, P, P + 1.6, -1.6, 3.4, 'Metal', BLANC_CASSE, .14, sans='y', col='Metal'); boite(m, 28.9, 33.5, P + 1.5, P + 1.9, -1.9, 3.7, 'Bois', 'C88E58', .1, col='Wood')
    rond(m, 38.2, P, 0, 1.0, .5, 'Metal', FER2, 14, .08); tourner(m, [(.62, P + .5), (.5, P + 1.0), (.5, P + 1.5), (.95, P + 1.9), (.95, P + 2.2), (0, P + 2.3)], 'Metal', ORANGE, 12, c=(38.2, 0)); m.cylindre(38.2, 0, .95, P, P + 2.3, 'Metal'); chaine_maillons(m, [(39.0, P + 1.2, .2), (40.2, P + .55, .5), (41.4, P + .4, .9)], .32)
    for z in (-3.6, 3.6): [tourner(m, [(.34, P), (.34, P + .9), (.52, P + 1.05), (.52, P + 1.25), (0, P + 1.35)], 'Metal', FER, 10, c=(x, z)) for x in (36.2, 37.4)]; m.bloc(35.8, 37.8, P, P + 1.3, z - .5, z + .5, 'Metal')
    caisse_pont(m, 24.6, P, -6.6)
    with m.repere((42.3, -6.4, 0)): tuyau(m, [(-7, 1.3, 0), (0, 0, 0)], .36, 'Metal', 'A9805A', 10)
    with bien_rond(m, 42.3, -6.4, 0, 'z'): helice(m, 2.3, 'F0B440')
    prisme(m, [(39.9, -4.2), (41.4, -4.0), (41.3, -6.7), (40.6, -6.7)], -.2, .2, 'Metal', CARENE, .07, dos=True)                                     # la chaise de l'arbre
    tuyau(m, [(43.95, -7.6, 0), (43.95, 2.4, 0)], .3, 'Metal', FER2, 8); prisme(m, [(43.7, -1.7), (45.7, -2.0), (46.0, -7.4), (43.7, -8.2)], -.26, .26, 'Metal', 'C8503F', .09, dos=True)


def caisse_pont(m, x, y, z): boite(m, x - 1.5, x + 1.5, y, y + 2.4, z - 1.1, z + 1.1, 'Lisse', ORANGE, .14, sans='y', col='Metal'); boite(m, x - 1.65, x + 1.65, y + 2.3, y + 2.7, z - 1.25, z + 1.25, 'Lisse', BLANC_CASSE, .1)


def helice(m, r, teinte, n=4, ep=.5):
    """Hélice de bateau : axe le long de x."""
    with m.repere(rz=-90): tourner(m, [(0, -r * .30), (r * .16, -r * .26), (r * .20, -r * .1), (r * .20, r * .12), (r * .10, r * .26), (0, r * .30)], 'Metal', teinte, 14, lisse=60)
    for i in range(n):
        with m.repere(rx=360 * i / n):
            u = np.linspace(0, 1, 6); l = r * np.array([.13, .30, .42, .46, .36, .06]); y = r * (.14 + .86 * u); V = []
            for k in range(6): a = radians(52 - 26 * u[k]); q = np.linspace(-1, 1, 5); V.append(np.stack([q * l[k] * cos(a) * .55, np.full(5, y[k]), q * l[k] * sin(a) + .10 * l[k] * (1 - q ** 2)], 1))
            V = np.array(V); C = np.tile(coul(teinte), (6, 5, 1)) * np.linspace(.82, 1.1, 5)[None, :, None]
            for e in (False, True): nappe(m, V + X * (-.05 if e else .05), 'Metal', C, envers=e)


def chaine_maillons(m, P, l=.4, teinte=FER):
    P = np.asarray(P, float); d = np.linalg.norm(np.diff(P, axis=0), axis=1); s = np.r_[0, np.cumsum(d)]; n = max(2, round(s[-1] / (l * 1.35)))
    for i in range(n): t = s[-1] * (i + .5) / n; o = np.array([np.interp(t, s, P[:, k]) for k in range(3)]); v = np.array([np.interp(min(t + .1, s[-1]), s, P[:, k]) for k in range(3)]) - np.array([np.interp(max(t - .1, 0), s, P[:, k]) for k in range(3)]); v = unite(v); w = unite(np.cross(v, Y if i % 2 else (Y + X * .01))) if abs(v[1]) < .95 else (X if i % 2 else Z); w = w if i % 2 else unite(np.cross(v, w)); a = np.linspace(0, 2 * pi, 9)[:-1]; tuyau(m, [o + v * l * .95 * cos(q) + w * l * .52 * sin(q) for q in a], l * .2, 'Metal', teinte, 5, boucle=True)


def passerelles_quai(m, s):
    """Les deux passerelles du quai sud vers le pont du ferry."""
    for x, l, metal in ((22, 6, True), (-34, 5, False)):
        z1 = float(demi(abs(x))) - .4; a, b = np.array([x, .05, CALE[2] + .6]), np.array([x, 4.05, z1]); d = b - a; L = np.linalg.norm(d); g = unite(d); n = round(L / 1.0); [poutre(m, a + d * (i + .5) / n - X * l / 2 - Y * .15, a + d * (i + .5) / n + X * l / 2 - Y * .15, L / n, .28, 'Metal' if metal else 'Bois', eclaircir('AEB9BC' if metal else 'D6AC7A', .94 + .08 * (i % 2)), .05) for i in range(n)]
        for q in (-1, 1): poutre(m, a + X * q * (l / 2 - .1) - Y * .25, b + X * q * (l / 2 - .1) - Y * .25, .3, .8, 'Metal' if metal else 'Bois', JAUNE if metal else '8A5F3E', .06); rambarde(m, [a + X * q * (l / 2 - .1), b + X * q * (l / 2 - .1)], GARDE, JAUNE if metal else 'E8D9B8', pas=3.2)
        h = atan2(d[1], hypot(d[0], d[2])); R = np.stack([-X, np.array([0, cos(h), sin(h)]), g], 1); R = R if np.linalg.det(R) > 0 else np.stack([X, R[:, 1], g], 1); m.bloc_libre((a + b) / 2 - R[:, 1] * .25, (l, .5, L + .5), R, 'DiamondPlate' if metal else 'WoodPlanks')


# ------------------------------------------------------------------ grue
def grue(m, s):
    """Moitié sud du portique : deux jambes sur rails et demi-poutre."""
    Z0, H = 26.85, 36.; c = JAUNE
    for sg in (-1, 1):
        for x in (6.4, 8.3, 10.2):
            with bien_rond(m, sg * x, .85, Z0 - .8): rond(m, 0, 0, 0, .82, 1.6, 'Metal', '3A3F4C', 14, .12, axe='z')
        boite(m, *sorted((sg * 5.2, sg * 11.4)), .9, 3.0, Z0 - 1.3, Z0 + 1.3, 'Metal', FER2, .2, col='Metal'); m.bloc(*sorted((sg * 5.2, sg * 11.4)), 0, .9, Z0 - 1.1, Z0 + 1.1, 'Metal'); image_cote(m, 'rayures', sg * 5.2, sg * 11.4, 1.1, 2.7, Z0)
        a, b = np.array([sg * 8.3, 3., Z0]), np.array([sg * 2.6, H + .3, Z0]); jambe(m, a, b, 2.4, 1.7, c); d = b - a; L = np.linalg.norm(d); g = unite(d); R = np.stack([unite(np.cross(g, Z)), g, Z], 1); R = R if np.linalg.det(R) > 0 else np.stack([-R[:, 0], g, Z], 1); m.bloc_libre(a + g * 8, (2.4, 16, 2.4), R, 'Metal')
    for y, r in ((13, .75), (24, .6)): k = 8.3 - (8.3 - 2.6) * (y - 3) / (H - 2.7); poutre(m, (-k, y, Z0), (k, y, Z0), r * 1.7, r * 1.7, 'Metal', c, .12)
    k = 8.3 - 5.7 * 10 / 33.3; [tuyau(m, [(sg * k * .96, 13.4, Z0), (-sg * 4.8, 23.6, Z0)], .22, 'Metal', eclaircir(c, .92), 6) for sg in (-1, 1)]
    boite(m, -2.0, 2.0, H, H + 3.4, 0, Z0 + 6, 'Metal', c, .18, sans='z', pas=5); [boite(m, -2.12, 2.12, H - .15, H + 3.55, z - .28, z + .28, 'Metal', eclaircir(c, .86), .08) for z in np.arange(5, Z0 + 6, 6.6)]; [boite(m, *sorted((sg * 1.6, sg * 2.5)), H - .35, H + .1, 0, Z0 + 6, 'Metal', FER2, .06, sans='z', pas=9) for sg in (-1, 1)]
    boite(m, -2.3, 2.3, H - .3, H + 3.7, Z0 + 5.6, Z0 + 6.6, 'Metal', '3A3F4C', .14); [rambarde(m, [(sg * 1.8, H + 3.4, 0), (sg * 1.8, H + 3.4, Z0 + 5.5)], 2.6, FER2, pas=6, col=False) for sg in (-1, 1)]
    for sg in (1, -1):
        with m.repere((sg * 2.03, H + .55, 15.4), ry=90 * sg): image(m, 'caisse1', -5.4, 5.4, 0, 2.5 * 1.0)
    # cabine et échelle
    boite(m, 2.4, 6.2, H - 4.2, H + .6, 18.4, 22.6, 'Metal', BLANC_CASSE, .2); boite(m, 2.2, 6.5, H + .5, H + 1, 18.1, 22.9, 'Metal', ORANGE, .12)
    for z, k in ((18.4, -1), (22.6, 1)): m.grille('Lisse', (2.9, H - 3, z + .03 * k), X * 2.8, Y * 2.6, 1, 1, (0, 0, k), teinte='6FA6BC')
    m.grille('Lisse', (6.23, H - 3, 18.9), Z * 3.2, Y * 2.6, 1, 1, X, teinte='6FA6BC'); echelle(m, (9.1 - .4, 3.2, Z0 + 1.6), (3.2, H + 3.2, Z0 + 1.6), 1.4)


def image_cote(m, nom, x0, x1, y0, y1, z):
    for sg in (1, -1):
        with m.repere(((x0 + x1) / 2, 0, z + sg * 1.32), ry=0 if sg > 0 else 180): l = abs(x1 - x0) - .5; n = 4; [image(m, nom, -l / 2 + l * i / n, -l / 2 + l * (i + 1) / n, y0, y1) for i in range(n)]


def jambe(m, a, b, l0, l1, teinte):
    """Jambe en caisson, plus fine en haut."""
    a, b = np.asarray(a, float), np.asarray(b, float); n = 6
    for i in range(n): t0, t1 = i / n, (i + 1) / n; l = l0 + (l1 - l0) * (t0 + t1) / 2; poutre(m, a + (b - a) * t0, a + (b - a) * (t1 + .004), l, l, 'Metal', eclaircir(teinte, 1 - .05 * (i % 2)), .14, haut=(0, 0, 1)); poutre(m, a + (b - a) * (t0 - .004), a + (b - a) * (t0 + .012), l + .3, l + .3, 'Metal', eclaircir(teinte, .82), .06, haut=(0, 0, 1))


def echelle(m, a, b, l, teinte=FER, cote=(0, 0, 1)):
    a, b = np.asarray(a, float), np.asarray(b, float); g = unite(b - a); c = unite(np.cross(g, cote)); L = np.linalg.norm(b - a)
    for q in (-.5, .5): tuyau(m, [a + c * l * q, b + c * l * q], .1, 'Metal', teinte, 5)
    [tuyau(m, [a + g * d - c * l / 2, a + g * d + c * l / 2], .07, 'Metal', teinte, 4, bouts=False) for d in np.arange(.8, L, 1.1)]


# ------------------------------------------------------------------ remparts
def rempart(m, s, cote):
    """Rempart d'un côté de la moitié sud : mur à niches, chemin de ronde, créneaux, escalier, guérite et bastion."""
    a, b, c = REMPART; H = CHEMIN; zf = 97; e = ESCALIER_REMPART; g0, g1 = GUERITE; t = 'F1E2C6'
    with m.repere(miroir=cote < 0):
        niches = [passage(z, 7.4, 7.2) for z in (22, 31, 50, 57.6) ] + [passage(88.5, 7.4, 7.2)]
        mur(m, 'z', 9, zf, a, a + .8, 0, H, ('Pierre', t), None, niches, col=None, tableau=('Pierre', 'D9C7A6'), pas=5); m.grille('Pierre', (a + 1.6, 0, 9), Z * (zf - 9), Y * 7.4, 16, 2, (-1, 0, 0), teinte='B79F7C'); [m.grille('Pierre', (a + .8, 0, n.u0), Z * n.l, X * .8, 1, 1, Y, teinte='B79F7C') for n in niches]
        with sur_mur(m, 'z', a, -1) as f: [encadrer(m, n, f, .9, .3, cle=True, graine=int(n.u)) for n in niches]
        for z in (15.6, 26.5, 36.6, 45, 53.8, 93.6): boite(m, a - .9, a + .2, 0, H - 1.6, z - .9, z + .9, 'Pierre', t, .16, sans='yX'); boite(m, a - .9, a + .2, H - 1.6, H - .9, z - .9, z + .9, 'Taille', PIERRE, .2, sans='X'); m.bloc(a - .9, a, 0, H - .9, z - .9, z + .9, 'Slate')
        bande(m, 'z', a, -1, 16, zf, H - .8, H + .02, .35, trous=[Trou(e[2], e[3], 0, 99)], pas=5); m.bloc(a, c, -8, H, 16, zf, 'Slate'); m.bloc(a, c, -8, 9.8, 0, 16, 'Slate')
        zs = np.linspace(9.5, 16, 2); sol(m, a, a + 1.6, 9, zf, 0, 'Dalles', 'CDBB9C'); sol(m, a, b, 16, zf, H, 'Dalles', 'EEDFC4', xs=(a + 1.4, b - 1.4), pas=5); m.grille('Dalles', (a, 13, 9.5), X * (b - a), np.array([0, -3, 6.5]), 2, 2, teinte='EEDFC4', normale=(0, .908, .419)); sol(m, a, b, 0, 9.5, 13, 'Dalles', 'EEDFC4'); m.rampe(a, c, H, 13, 9.5, 16, 'z', 'Slate'); m.bloc(a, c, H - .3, 13, 0, 9.5, 'Slate'); m.grille('Pierre', (a, 0, 0), Z * 9.5, Y * 13, 2, 3, (-1, 0, 0), teinte=t); V = [(a, H, 9.5), (a, H, 16), (a, 13, 9.5)]; m.ajouter('Pierre', V, [(-1, 0, 0)] * 3, [(0, 1, 2)], teinte=t)
        # parapet crénelé, côté mer
        for z0, z1, y in ((16, g0, H), (g1, zf, H), (0, 9.5, 13)): mur(m, 'z', z0, z1, b, c, y, y + 1.7, ('Pierre', t), ('Pierre', t), dessus=('Taille', PIERRE), col=None); m.bloc(b, c, y, y + 1.7, z0, z1, 'Slate'); creneaux(m, 'z', z0 + .4, z1 - .2, b + .2, c - .1, y + 1.7, 2.1, 3., 2.0, 'Pierre', t)
        P = [(9.5, 13), (16, H), (16, H + 1.7), (9.5, 14.7)]; T = trianguler(P); [m.ajouter('Pierre', [(x, y, z) for z, y in P], [(n, 0, 0)] * 4, T, teinte=t) for x, n in ((b, -1), (c, 1))]; m.ajouter('Taille', [(b, 14.7, 9.5), (c, 14.7, 9.5), (c, H + 1.7, 16), (b, H + 1.7, 16)], [(0, .9, .42)] * 4, [(0, 1, 2), (0, 2, 3)], teinte=PIERRE); m.bloc(b, c, H, 14.7, 9.5, 12.7, 'Slate'); m.bloc(b, c, H, 13.2, 12.7, 16, 'Slate')
        m.grille('Pierre', (c, -8, 0), Z * zf, Y * 21, 12, 3, X, teinte='E3D2B2')
        # escalier
        escalier(m, *e, 0, H, 'z', 'Taille', 'EADAB6', joues=('Pierre', t)); rambarde(m, [(e[0] + .2, 0, e[3]), (e[0] + .2, H, e[2])], GARDE, s['volets'], pas=4.2); boite(m, e[0], a, H - 1.2, H, e[2] - 5.4, e[2], 'Taille', PIERRE, .14, sans='XZ', col='Slate'); boite(m, e[0], a, 0, H - 1.2, e[2] - 5.4, e[2], 'Pierre', t, .16, sans='yYXZ', col='Slate', pas=5); rambarde(m, [(e[0] + .2, H, e[2]), (e[0] + .2, H, e[2] - 5.2)], GARDE, s['volets'])
        # guérite couverte
        h = 9.2; cr = s['murs'][1]
        for z, k in ((g0, -1), (g1, 1)): tr = [Trou(a + .9, a + 5.7, H, H + 7.4, 2.2, genre='arche', larg=.7)]; facade(m, 'x', z, k, 1., a - 1.2, c + .6, H, H + h, cr, tr, interieur=INTERIEUR, style=s, socle=0, eclats=0, bouts='ab'); 
        for x, k in ((a - 1.2, -1), (c + .6, 1)): facade(m, 'z', x, k, 1., g0, g1, H - (1.4 if k < 0 else 0), H + h, cr, [Trou(g0 + 2.6, g1 - 2.6, H + 2.6, H + 6.6, 1.2, genre='arche', larg=.6)], interieur=INTERIEUR, style=s, socle=0, eclats=0)
        for z in (g0 + 1.4, g1 - 1.4): console(m, 0, 0, 0, 0, 0) if False else boite(m, a - 1.2, a, H - 2.4, H - 1.3, z - .5, z + .5, 'Taille', PIERRE, .12)
        sol(m, a - .2, c - .4, g0 + 1, g1 - 1, H + .01, 'Dalles', 'EEDFC4'); m.bloc(a - 1.2, a, H - 1.4, H, g0, g1, 'Slate'); sol(m, a - 1.2, c + .6, g0, g1, H - 1.4, 'Taille', PIERRE, dessous=True); toit_pavillon(m, a - 1.2, c + .6, g0, g1, H + h, 4.6, .8); m.bloc(a - 1.2, c + .6, H + h, H + h + .6, g0, g1, 'Slate')
        # bastion d'angle
        with m.repere((84.6, 0, 105.5)): tourner(m, [(11.2, -8), (9.8, 8), (9.6, 15.6), (10.6, 16.6), (10.6, 18.4), (10.2, 18.4), (10.2, 17), (0, 17)], 'Pierre', t, 28, lisse=30); [m.repere(ry=a) for a in ()]; creneaux_ronds(m, 10.4, 18.4, 14, t); tourner(m, [(10.9, 15.2), (10.9, 15.9), (9.6, 16.2)], 'Taille', PIERRE, 28); m.cylindre(0, 0, 9.7, -8, 18.4, 'Slate'); tuyau(m, [(0, 17, 0), (0, 31, 0)], .2, 'Metal', BLANC_CASSE, 7); boule(m, 0, 31.1, 0, .4, 'Metal', 'E2B23A', 8, 6)
    with m.repere((cote * 84.6, 0, 105.5)): drapeau(m, 0, 30.6, 0, s, 8., 5.2)
    with sur_mur(m, 'z', cote * a, -cote) as f: banniere(m, f(40.5), 11.2, 2.9, s, z=.95)   # au-dessus des têtes


def creneaux_ronds(m, r, y, n, teinte):
    for i in range(n):
        with m.repere(ry=360 * i / n): boite(m, r - 1.1, r + .1, y, y + 2., -1.5, 1.5, 'Pierre', teinte, .16, sans='y'); boite(m, r - 1.3, r + .3, y + 2, y + 2.4, -1.65, 1.65, 'Taille', PIERRE, .12)


# ------------------------------------------------------------------ tours
def socle_tour(m, sg):
    """Rez-de-chaussée carré à arches et terrasse à y 13, commun au phare et à l'horloge ; sg : 1 à l'est, -1 à l'ouest."""
    x0, x1, z0, z1 = TOUR; H = H_TOUR; c = 'F3DDB2'; e = 'Pierre'; k = dict(interieur=INTERIEUR, mat='Pierre', socle=0, eclats=0, style=BLEUS)
    with m.repere(miroir=sg < 0):
        facade(m, 'x', z0, -1, 2, x0, x1, 0, H, 'F4E6CC', [passage(71, 8, 9.6)], **k); facade(m, 'x', z1, 1, 2, x0, x1, 0, H, 'F4E6CC', [passage(71, 8, 9.6)], **k); facade(m, 'z', x0, -1, 2, z0, z1, 0, H, 'F4E6CC', [passage(0, 8, 9.6)], **k); m.grille('Crepi', (78.4, 0, -7), Z * 14, Y * 11.4, 3, 3, (-1, 0, 0), teinte=INTERIEUR[1]); m.bloc(78.4, x1, 0, H - 1.6, z0 + 2, z1 - 2, 'Slate')
        lambris(m, (('z', 78.4, -1, -7, 7, ()), ('x', -7, 1, 64, 78.4, [passage(71, 8, 9.6)]), ('x', 7, -1, 64, 78.4, [passage(71, 8, 9.6)]), ('z', 64, 1, -7, 7, [passage(0, 8, 9.6)])), 3.0, 'B9925A')
        sol(m, x0, x1, z0, z1, 0, 'Dalles', 'E6D8C2', xs=(x0 + 2, x1 - 2), zs=(z0 + 2, z1 - 2)); m.bloc(x0, x1, -1.5, 0, z0, z1, 'Slate') if False else None; dalle(m, x0 + 1, x1, z0 + 1, z1 - 1, H, 1.6, ('Dalles', 'F1E3C8'), ('Crepi', 'EFE0C4'), (), 'x', xs=(66, 76), zs=(-5, 5)); m.grille('Dalles', (x0, H, -2.4), X, Z * 4.8, 1, 1, Y, teinte='F1E3C8')
        for axe, w, s_, a, b in (('x', z0, -1, x0, x1), ('x', z1, 1, x0, x1), ('z', x0, -1, z0, z1)): bande(m, axe, w, s_, a, b, H - .7, H + .1, .6, retour=(.6, .6) if axe == 'z' else (0, 0)); modillons(m, axe, w, s_, a + .5, b - .5, H - .7, .55, .8, .5, 2.4)
        parapet(m, 'x', x0, x1, z0, z0 + 1.1, H, MURET, 'F4E6CC', mat='Pierre'); parapet(m, 'x', x0, x1, z1 - 1.1, z1, H, MURET, 'F4E6CC', mat='Pierre'); parapet(m, 'z', z0 + 1.1, z1 - 1.1, x0, x0 + 1.1, H, MURET, 'F4E6CC', [(-2.4, 2.4)], mat='Pierre')
        for z, k_ in ((z0, -1), (z1, 1)): chaine(m, x0, z, -1, k_, 0, H - .7, h=1.7)
        with m.repere((71, 11.4, 0)): lustre(m, 0, 0, 0, 1.6, 'B5623C')
    with sur_mur(m, 'z', sg * 78.4, -sg) as f:
        enseigne(m, 'cale', 0, 6.7, 6.6, .02)
        for nom, u, a in (('fete' if sg > 0 else 'perdu', -4.6, 3), ('mouettes' if sg > 0 else 'poisson', 4.4, -4)): affiche(m, nom, u, 4.0, 2.3, a, .05)


def phare(m):
    """Le phare, à l'est."""
    socle_tour(m, 1); c1, c2 = ORANGE, 'FFF4DE'
    with m.repere((71.4, 13, 0)):
        boite(m, -4.6, 4.6, 0, 4.6, -4.6, 4.6, 'Pierre', 'F4E6CC', .3, sans='y', col='Slate', pas=4); boite(m, -5, 5, 4.4, 5.2, -5, 5, 'Taille', PIERRE, .2); m.bloc(-3.8, 3.8, 5, 32, -3.8, 3.8, 'Slate')
        ys = np.linspace(5.2, 29, 7); r = lambda y: 4.3 - (y - 5.2) / 23.8 * 1.25
        for i in range(6): tourner(m, [(r(ys[i]), ys[i]), (r(ys[i + 1]), ys[i + 1])], 'Crepi', c1 if i % 2 else c2, 24)
        tourner(m, [(3.05, 29), (3.3, 29.6), (4.5, 30.4), (4.9, 30.6), (4.9, 31.1), (0, 31.1)], 'Taille', PIERRE, 24); a = np.linspace(0, 2 * pi, 17)[:-1]
        for y in (32.2, 33.6): tuyau(m, [(4.7 * cos(q), y, 4.7 * sin(q)) for q in a], .1, 'Metal', FER, 5, boucle=True)
        [tuyau(m, [(4.7 * cos(q), 31.1, 4.7 * sin(q)), (4.7 * cos(q), 33.6, 4.7 * sin(q))], .1, 'Metal', FER, 5, bouts=False) for q in a]
        tourner(m, [(2.7, 31.1), (2.7, 32.4), (2.5, 32.5)], 'Taille', c1, 16); tourner(m, [(2.4, 32.5), (2.4, 37)], 'Lisse', 'FFF0B8', 16); [tuyau(m, [(2.5 * cos(q), 32.4, 2.5 * sin(q)), (2.5 * cos(q), 37, 2.5 * sin(q))], .13, 'Metal', FER, 5, bouts=False) for q in a[::2]]; tuyau(m, [(2.5 * cos(q), 34.8, 2.5 * sin(q)) for q in a], .1, 'Metal', FER, 5, boucle=True)
        tourner(m, [(2.4, 36.9), (3.3, 37), (3.2, 37.5), (2.7, 38.7), (1.6, 39.8), (.6, 40.3), (.4, 41), (0, 41.1)], 'Metal', '4FA08C', 20, lisse=60); boule(m, 0, 41.6, 0, .55, 'Metal', 'E2B23A', 10, 7); tuyau(m, [(0, 42, 0), (0, 45, 0)], .1, 'Metal', FER, 5)
        for k, y in enumerate((9.5, 17, 24.5)):
            with m.repere(ry=90 + 180 * (k % 2)):
                with m.repere((0, 0, r(y) - .15)): tt = Trou(-.8, .8, y, y + 2.6, .8); encadrer(m, tt, lambda u: u, .4, .3, haut_bloc=1.); image(m, 'vitre1', -.8, .8, y, y + 2.6, .1)
        with m.repere((-4.62, 0, 0), ry=-90): tt = Trou(-1.7, 1.7, 0, 4.2, 1.2); porte_bois(m, tt, lambda u: u, 'B5402F', prof=-.12); encadrer(m, tt, lambda u: u, .5, .3)


def horloge(m):
    """La tour de l'horloge, à l'ouest."""
    socle_tour(m, -1); c = 'F0C98C'
    with m.repere((-71.4, 13, 0)):
        l = 4.4; boite(m, -4.6, 4.6, 0, 4.6, -4.6, 4.6, 'Pierre', 'F4E6CC', .3, sans='y', col='Slate', pas=4); boite(m, -5, 5, 4.4, 5.2, -5, 5, 'Taille', PIERRE, .2); m.bloc(-4.4, 4.4, 5, 32, -4.4, 4.4, 'Slate'); boite(m, -l, l, 5.2, 24, -l, l, 'Crepi', c, 0, sans='yY', pas=4.6)
        for x in (-1, 1): [chaine(m, x * l, z * l, x, z, 5.2, 23.4, a=1.3, b=.8, ep=.16) for z in (-1, 1)]
        boite(m, -l - .5, l + .5, 23.4, 24.4, -l - .5, l + .5, 'Taille', PIERRE, .2); boite(m, -l - .2, l + .2, 13.2, 13.8, -l - .2, l + .2, 'Taille', PIERRE, .12)
        for k in range(4):
            with m.repere(ry=90 * k):
                with m.repere((0, 0, l)):
                    with bien_rond(m, 0, 18.6): rond(m, 0, 0, 0, 3.0, .4, 'Taille', PIERRE, 28, .14, axe='z'); disque_image(m, 'horloge', 0, 0, .42, 2.6)
                    if k != 3: tt = Trou(-1, 1, 7.6, 11.4, 1.); encadrer(m, tt, lambda u: u, .5, .28, haut_bloc=1.2); image(m, 'vitre3', -1, 1, 7.6, 11.4, .08)
                    else: tt = Trou(-1.7, 1.7, 0, 4.2, 1.2)
        for x in (-1, 1): [boite(m, x * 3.6 - .8, x * 3.6 + .8, 24.4, 31, z * 3.6 - .8, z * 3.6 + .8, 'Pierre', 'F4E6CC', .16, sans='yY') for z in (-1, 1)]
        for k in range(4):
            with m.repere(ry=90 * k): prisme(m, [(-2.8, 31), (2.8, 31), (2.8, 28.2)] + [(2.8 * cos(a), 28.2 + 2.1 * sin(a)) for a in np.linspace(0, pi, 9)][1:-1] + [(-2.8, 28.2)], 2.9, 4.3, 'Pierre', 'F4E6CC', .1, dos=True)
        boite(m, -l - .7, l + .7, 31, 32, -l - .7, l + .7, 'Taille', PIERRE, .2); toit_pavillon(m, -l, l, -l, l, 32, 8.4, 1.0, col=None)
        with m.repere((0, 25.3, 0)): tourner(m, [(1.7, 0), (1.62, .3), (1.2, 1.1), (1.0, 2.2), (.7, 2.9), (0, 3.1)], 'Metal', 'D9A441', 16, lisse=60); tourner(m, [(1.66, .02), (1.0, 1.4), (0, 2.4)][::-1], 'Metal', '8A6428', 16); boule(m, 0, .1, 0, .35, 'Metal', FER, 8, 6)
        poutre(m, (-3.4, 28.9, 0), (3.4, 28.9, 0), .7, .7, 'Bois', BOIS2, .08)
        with m.repere((0, 40.4, 0)): tuyau(m, [(0, -.4, 0), (0, 3.4, 0)], .12, 'Metal', FER, 6); prisme(m, [(-2, 1.8), (1.2, 1.8), (1.2, 1.3), (2.3, 2.1), (1.2, 2.9), (1.2, 2.4), (-2, 2.4)], -.1, .1, 'Metal', 'E2B23A', .04, dos=True)
        with m.repere((4.62, 0, 0), ry=90): tt = Trou(-1.7, 1.7, 0, 4.2, 1.2); porte_bois(m, tt, lambda u: u, '2C6E74', prof=-.12); encadrer(m, tt, lambda u: u, .5, .3)


def crochet(m):
    """Chariot de la grue, câbles, crochet et hélice géante suspendue au-dessus du ferry."""
    boite(m, -3.2, 3.2, 34.2, 35.9, -2.6, 2.6, 'Metal', FER2, .2); [rond(m, x, 35.0, z, .55, .5, 'Metal', '3A3F4C', 12, .08, axe='x') for x in (-3.3, 2.8) for z in (-1.6, 1.6)]; rond(m, -1.6, 34.0, 0, .9, 3.2, 'Metal', JAUNE, 14, .1, axe='x')
    [tuyau(m, [(x, 34.2, z), (x * .8, 30.6, z * .5)], .09, 'Metal', FER, 4, bouts=False) for x in (-.6, .6) for z in (-.8, .8)]; boite(m, -.95, .95, 29.4, 30.9, -.75, .75, 'Metal', JAUNE, .2); a = np.linspace(radians(100), radians(-160), 11); tuyau(m, [(0, 29.4, 0), (0, 28.9, 0)] + [(.75 * cos(q), 28.0 + .75 * sin(q), 0) for q in a], .22, 'Metal', FER, 7)
    anneau = [(.0, 26.9 + .5 * sin(q), .5 * cos(q)) for q in np.linspace(0, 2 * pi, 13)[:-1]]; tuyau(m, anneau, .14, 'Metal', 'E8D9B8', 6, boucle=True); [tuyau(m, [(0, 26.5, 0), (x, 24.6, 0)], .1, 'Lisse', 'E8D9B8', 5) for x in (-1.2, 1.2)]
    with m.repere((0, 24.0, 0), rz=90): helice(m, 4.6, 'E9B044', 4)


def moitie(s):
    """La moitié sud du port, sans la ville : un modèle par ouvrage."""
    r = []
    for nom, f in (('Sols', sols), ('Cale', cale), ('Quai', passerelles_quai), ('Grue', grue), ('RempartEst', lambda m, s: rempart(m, s, 1)), ('RempartOuest', lambda m, s: rempart(m, s, -1))): m = Modele(nom + s['nom']); f(m, s); r.append(m)
    return r
def bateau(): m = Modele('Ferry'); ferry(m, BLEUS); return m
def centre():
    r = []
    for nom, f in (('Phare', phare), ('Horloge', horloge), ('Crochet', crochet)): m = Modele(nom); f(m); r.append(m)
    return r
