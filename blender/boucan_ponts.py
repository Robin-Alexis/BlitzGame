"""Les ponts de Mont-Boucan : le pont suspendu, de la corniche du volcan au plateau de la cascade, posé au milieu sur une aiguille de roche ; et la
passerelle de rondins, au-dessus de la rivière."""
from boucan_bois import *

AIGUILLE = (94.5, 30.8, 4.7)                  # l'aiguille : x, z, rayon du dessus
LARGE = 5.                                    # largeur du tablier


def aiguille(m):
    """Une cheminée de lave que la pluie a laissée debout."""
    cx, cz, r0 = AIGUILLE; profil = lambda y: np.interp(y, (0, 3, 8, 13, 17.2), (8.2, 6.8, 5.2, 4.9, r0 + .5))
    def f(x, y, z): r = np.hypot(x - cx, z - cz); n, p = bruit3(x, y, z, 11, 201), bruit3(x, y, z, 5, 203); k = np.interp(y, (13, 16.5), (1., .3)); return dans(r - profil(y) - k * (.9 * n + .4 * p) + .5 * np.abs(np.sin(np.arctan2(z - cz, x - cx) * 4 + n)), y - GALERIE - .02, .7)
    teinte = lambda P, N: coul('8F7B72') * (1 + .16 * bruit3(*P.T, 8, 205) + .08 * bruit3(*P.T, 4, 206))[:, None] * (1 - .30 * doux((6 - P[:, 1]) / 5))[:, None]
    v = Modele('Aiguille'); v.cylindre(cx, cz, 5.4, 0, GALERIE, 'Basalt'); m.col += v.col
    sculpter(m, serrer(f, v.col, lambda x, y, z: .4 + .5 * (y > 9) + 1.6 * (1 - doux((y - 2.6) / 1.4)), lambda x, y, z: .7 - 1.1 * rebord(y, GALERIE)), (cx - 11, cx + 11, -.5, 19, cz - 11, cz + 11), (1.35, 1.5), teinte, False, .55, 'Basalte', dessus=('Terre', lambda P, N: coul('86B845') * (1 + .08 * bruit3(*P.T, 5, 207))[:, None], lambda c: np.where(c[:, 1] > 15.5, .7, 9.)))


def tablier(m, A, B, creux=1., larg=LARGE, graine=0, mats=(True, True)):
    """Pont de planches et de cordes, d'un bord à l'autre, un peu creusé."""
    g = np.random.default_rng(graine); A, B = np.asarray(A, float), np.asarray(B, float); L = np.linalg.norm(B - A); n = max(6, round(L / 1.02)); P = chainette(A, B, creux, n); d = unite((B - A) * (1, 0, 1)); c = np.cross(Y, d)
    for i in range(n):
        a, b = P[i], P[i + 1]; o = (a + b) / 2; e = g.uniform(-.25, .25); h = Y * g.uniform(-.05, .02); poutre(m, o + h - c * (larg / 2 + e), o + h + c * (larg / 2 + g.uniform(-.25, .25)), .84, .26, 'Bois', eclaircir(PLANCHE, g.uniform(.84, 1.1)), .05, haut=np.cross(unite(b - a), c))
    for s in (-1, 1):
        bord = [p + c * s * (larg / 2 - .35) - Y * .25 for p in P[::3]] + [P[-1] + c * s * (larg / 2 - .35) - Y * .25]; tuyau(m, bord, .16, 'Lisse', CORDE, 5, bouts=False); w = c * s * (larg / 2 + .1)
        for h, r in ((2.8, .10), (1.45, .07)): H = P + w + Y * h; H[:, 1] -= .5 * np.sin(np.linspace(0, pi, n + 1)); tuyau(m, H[::2] if n % 2 == 0 else np.r_[H[::2], H[-1:]], r, 'Lisse', CORDE, 5, bouts=False)
        for i in range(2, n - 1, 3): k = .5 * sin(pi * i / n); tuyau(m, [P[i] + w * .97 - Y * .2, P[i] + w + Y * (2.8 - k)], .05, 'Lisse', CORDE, 4, bouts=False)
        for q, ok in ((A, mats[0]), (B, mats[1])):
            if ok: rondin(m, q + w * 1.04 - Y * 1.6, q + w * 1.04 + Y * 3.5, .34, ECORCE2); tuyau(m, [q + w * 1.04 + Y * 2.8 + (.4 * cos(t), .1 * sin(2 * t), .4 * sin(t)) for t in np.linspace(0, 4 * pi, 15)], .1, 'Lisse', CORDE, 4)
    k = max(2, round(L / 7)); Q = chainette(A, B, creux, k)
    for a, b in zip(Q, Q[1:]): t = unite(b - a); u = np.cross(t, c); u = u * np.sign(u[1]); m.bloc_libre((a + b) / 2 + Y * .08 - u * .4, (larg, .8, np.linalg.norm(b - a) + .1), np.stack([c, u, np.cross(c, u)], 1), 'WoodPlanks'); [m.bloc_libre((a + b) / 2 + c * s * (larg / 2 + .1) + u * 1.4, (.3, 2.6, np.linalg.norm(b - a)), np.stack([c, u, np.cross(c, u)], 1), 'Fabric') for s in (-1, 1)]


def pont():
    m = Modele('Pont'); aiguille(m); cx, cz, r = AIGUILLE; a = np.array([*rayon(PORTE_PONT, 63.6)]); b = np.array([BORD_PLATEAU + .9, 41.6]); q = np.array([cx, cz]); u, v = unite(a - q), unite(b - q); p = lambda k, y: (k[0], y, k[1]); tablier(m, p(a, GALERIE + .05), p(q + u * (r - .3), GALERIE + .05), 1., graine=1); tablier(m, p(q + v * (r - .3), GALERIE + .05), p(b, PLATEAU + .1), 1., graine=2); return m
BORD_PLATEAU = 128.


def passerelle():
    """Le pont de rondins : on passe dessus, ou dessous les pieds dans l'eau."""
    m = Modele('Passerelle'); A, B = (118., 127.), (143.4, 118.); ya, yb = hauteur(*A) + .1, hauteur(*B) + .1; L = hypot(B[0] - A[0], B[1] - A[1]); y = lambda t: ya + (yb - ya) * t + 1.5 * sin(pi * t)
    with m.repere((A[0], 0, A[1]), ry=float(np.degrees(atan2(-(B[1] - A[1]), B[0] - A[0])))):
        w, g = 3.3, np.random.default_rng(6); T = np.linspace(-.04, 1.04, 7)
        for s in (-1, 1): tuyau(m, [(L * t, y(np.clip(t, 0, 1)) - .85, s * 2.3) for t in T], .52, 'Ecorce', ECORCE2, 8); [rondin(m, (L * t, -7.5, s * 2.5), (L * t, y(t) - .4, s * 2.5), .44, ECORCE2, bouts=(False, True)) for t in (.27, .73)]; garde(m, [(L * t, y(t), s * w) for t in (0., .25, .5, .75, 1.)], 2.6, 7.)
        n = round(L * 1.06 / 1.2)
        for i in range(n):
            t0, t1 = -.03 + 1.06 * i / n, -.03 + 1.06 * (i + 1) / n; t = (t0 + t1) / 2; h = y(np.clip(t, 0, 1)); d = unite(((t1 - t0) * L, y(np.clip(t1, 0, 1)) - y(np.clip(t0, 0, 1)), 0)); poutre(m, (L * t, h - .18 + g.uniform(-.04, .03), -w - g.uniform(0, .4)), (L * t, h - .18 + g.uniform(-.04, .03), w + g.uniform(0, .4)), (t1 - t0) * L - .1, .36, 'Bois', eclaircir(PLANCHE, g.uniform(.85, 1.1)), .07, haut=np.cross(Z, d))
        for t in (.27, .73): rondin(m, (L * t, y(t) - 1.5, -3.2), (L * t, y(t) - 1.5, 3.2), .38, ECORCE_, col=None); [rondin(m, (L * t, y(t) - 6.2, s * 2.4), (L * t, y(t) - 1.7, -s * 2.4), .2, ECORCE_, 6, col=None) for s in (-1, 1)]
        for t0, t1 in zip(np.linspace(-.02, 1.02, 7), np.linspace(-.02, 1.02, 7)[1:]): p, q = (np.array([L * t, y(np.clip(t, 0, 1)), 0]) for t in (t0, t1)); d = unite(q - p); u = np.cross(Z, d); m.bloc_libre((p + q) / 2 - u * .5, (np.linalg.norm(q - p) + .1, 1., 2 * w), np.stack([d, u, Z], 1), 'WoodPlanks')
    return m
