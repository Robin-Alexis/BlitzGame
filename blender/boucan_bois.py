"""Ce dont on bâtit à Mont-Boucan : rondins, planches, pilotis, cordes, toits de paille. Le village, les camps, les ponts et la cabane de l'arbre
s'en servent tous, pour que l'île ait un seul style."""
from fort_objets import *
from carte_roche import *
from boucan_terrain import *

ECORCE_, ECORCE2, COUPE, PLANCHE, PLANCHE2, PAILLE, CORDE = 'B58C62', '96734F', 'E8C596', 'C99A66', 'A97B4E', 'EBC981', 'C9A566'


# ------------------------------------------------------------------ rondins
def rondin(m, a, b, r=.4, teinte=ECORCE_, n=7, col='Wood', bouts=(True, True), fuseau=.92):
    """Tronc entre deux points, coupé net : on voit le bois clair aux bouts. col : matière de son volume."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a); d = (b - a) / L; tuyau(m, [a, a * .5 + b * .5, b], r, 'Ecorce', teinte, n, bouts=False, rayons=[r, r * (1 + fuseau) / 2, r * fuseau])
    for p, e, ok, q in ((a, -1, bouts[0], r), (b, 1, bouts[1], r * fuseau)):
        if ok: u = unite(np.cross(d, Y if abs(d[1]) < .9 else X)); v = np.cross(d, u); t = np.linspace(0, 2 * pi, n + 1)[:-1]; m.ajouter('Bois', [p + d * e * .05] + [p + q * .98 * (np.cos(k) * u + np.sin(k) * v) for k in t], [d * e] * (n + 1), [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], teinte=eclaircir(COUPE, .95), axe=int(np.argmax(np.abs(d))))
    if not col: return
    if abs(d[1]) > .995: m.cylindre(a[0], a[2], r, *sorted((a[1], b[1])), col)
    else: u = unite(np.cross(Y, d)); m.bloc_libre((a + b) / 2, (r * 1.8, r * 1.8, L), np.stack([u, np.cross(d, u), d], 1), col)


def pilotis(m, points, y0, y1, r=.42, teinte=ECORCE2):
    for x, z in points: rondin(m, (x, y0, z), (x, y1, z), r, teinte, bouts=(False, True))


def corde(m, a, b, creux=.5, r=.1, n=6, teinte=CORDE): tuyau(m, chainette(a, b, creux, n), r, 'Lisse', teinte, 5, bouts=False)


# ------------------------------------------------------------------ planches
def plancher(m, x0, x1, z0, z1, y, fil='x', teinte=PLANCHE, graine=0, larg=1.5, ep=.4, jeu=.35, solives=True, col='WoodPlanks'):
    """Plancher de planches inégales, le dessus à y ; fil : le sens des planches ; jeu : de combien leurs bouts dépassent."""
    g = np.random.default_rng(graine); a, b, c, d = (x0, x1, z0, z1) if fil == 'x' else (z0, z1, x0, x1); n = max(2, round((d - c) / larg)); e = (d - c) / n
    for i in range(n):
        u0, u1, w0, w1 = a - g.uniform(0, jeu), b + g.uniform(0, jeu), c + i * e + .04, c + (i + 1) * e - .04; h = g.uniform(-.05, .0); q = (u0, u1, y - ep + h, y + h, w0, w1) if fil == 'x' else (w0, w1, y - ep + h, y + h, u0, u1); boite(m, *q, 'Bois', eclaircir(teinte, g.uniform(.86, 1.1)), .07, fil=fil, pas=12.)
    if solives:
        for k in np.linspace(a + .8, b - .8, max(2, round((b - a) / 6) + 1)): p, q = ((k, y - ep - .32, c - .25), (k, y - ep - .32, d + .25)) if fil == 'x' else ((c - .25, y - ep - .32, k), (d + .25, y - ep - .32, k)); rondin(m, p, q, .3, ECORCE2, 6, col=None)
    if col: m.bloc(x0, x1, y - .9, y, z0, z1, col)


def cloison(m, axe, w, sens, u0, u1, y0, y1, trous=(), teinte=PLANCHE2, dedans='D8B384', ep=.5, col='WoodPlanks'):
    """Mur de planches debout, avec ses ouvertures cadrées ; w : sa face de dehors, tournée vers sens."""
    a, b = sorted((w, w - sens * ep)); av, ar = ('Bois', teinte, 'y'), ('Bois', dedans, 'y'); mur(m, axe, u0, u1, a, b, y0, y1, *((ar, av) if sens > 0 else (av, ar)), trous, tableau=('Bois', '8E6A48'), dessus=('Bois', '8E6A48'), col=col, bouts='ab')
    with sur_mur(m, axe, w, sens) as f:
        for t in trous:
            u, q = f(t.u), t.l / 2
            for s in (-1, 1): boite(m, *sorted((u + s * q, u + s * (q + .5))), t.y0 - .1, t.y1 + .15, -.2, .22, 'Bois', 'EBD0A2', .07, sans='z', fil='y')
            boite(m, u - q - .8, u + q + .8, t.y1, t.y1 + .5, -.2, .28, 'Bois', 'EBD0A2', .07, sans='z', fil='x')
            if t.y0 > y0 + .5: boite(m, u - q - .8, u + q + .8, t.y0 - .45, t.y0 + .02, -.55, .4, 'Bois', 'EBD0A2', .07, fil='x')
        for y in np.arange(y0 + .5, y1, 3.2):
            for p, q in intervalles(u0, u1, trous, y, y + .3, .55): p, q = sorted((f(p), f(q))); boite(m, p, q, y, y + .34, -.05, .16, 'Bois', eclaircir(teinte, .82), .04, sans='z', fil='x')


def volee(m, x0, x1, z0, z1, y0, y1, vers, teinte=PLANCHE, garde=(), graine=0):
    """Escalier de bois : des marches épaisses entre deux limons. garde : les côtés (-1, 1) qui ont une main courante."""
    escalier(m, x0, x1, z0, z1, y0, y1, vers, 'Bois', teinte, plein=False, col='WoodPlanks', nez=.1); en_z = vers in 'zZ'; monte = vers.isupper(); a, b = (z0, z1) if en_z else (x0, x1); a, b = (a, b) if monte else (b, a); c = (x0, x1) if en_z else (z0, z1); p = lambda u, v, y: (v, y, u) if en_z else (u, y, v)
    for i, v in enumerate(c):
        s = -1 if i == 0 else 1; rondin(m, p(a, v, y0 - .25), p(b, v, y1 - .45), .3, ECORCE2, 6, col=None)
        if s in garde: H = 2.7; [rondin(m, p(u, v + s * .1, y - .3), p(u, v + s * .1, y + H + .3), .2, ECORCE_, 6, col=None) for u, y in ((a, y0), (b, y1))]; rondin(m, p(a, v + s * .1, y0 + H), p(b, v + s * .1, y1 + H), .17, 'C39A66', 6, col=None); retenir(m, p(a, v + s * .1, y0), p(b, v + s * .1, y1), H)


def retenir(m, a, b, h):
    """Volume d'un garde-corps entre deux points. En « Fabric » : il retient les joueurs, pas les balles (voir jeu/atelier/chantier/Murs)."""
    a, b = np.asarray(a, float), np.asarray(b, float); u = unite(b - a); c = np.cross(Y, unite((b - a) * (1, 0, 1))); m.bloc_libre((a + b) / 2 + Y * h / 2, (.3, h, np.linalg.norm(b - a)), np.stack([c, np.cross(u, c), u], 1), 'Fabric')


def garde(m, P, h=2.7, pas=5., graine=0, milieu=True, col=True):
    """Garde-corps de rondins et de corde le long d'une ligne de points."""
    P = [np.asarray(p, float) for p in P]
    for a, b in zip(P, P[1:]):
        L = np.linalg.norm(b - a); n = max(1, round(L / pas)); Q = [a + (b - a) * i / n for i in range(n + 1)]; [rondin(m, q - Y * .3, q + Y * (h + .35), .2, ECORCE_, 6, col=None) for q in Q]; [corde(m, p + Y * h, q + Y * h, .16, .10, 4) for p, q in zip(Q, Q[1:])]
        if milieu: [corde(m, p + Y * h * .52, q + Y * h * .52, .2, .07, 4) for p, q in zip(Q, Q[1:])]
        if col: retenir(m, a, b, h)


# ------------------------------------------------------------------ autour d'un tronc : les angles partent de l'est et tournent vers le sud
def spire(m, r0, r1, a0, a1, y0, y1, ep=.8, col='WoodPlanks', pas=22):
    """Volume d'une rampe qui tourne (ou d'un balcon, si y0 = y1), entre deux rayons."""
    k = max(2, ceil(abs(a1 - a0) / pas)); rm = (r0 + r1) / 2; q = radians(abs(a1 - a0)) / k; dy = (y1 - y0) / k; f = atan2(dy, rm * q); sg = np.sign(a1 - a0); l = 2 * r1 * np.tan(q / 2) * 1.02
    for i in range(k): t = radians(a0 + (a1 - a0) * (i + .5) / k); g = np.array([-sin(t) * sg * cos(f), sin(f), cos(t) * sg * cos(f)]); rad = np.array([cos(t), 0, sin(t)]); u = np.cross(g, rad); u = u if u[1] > 0 else -u; m.bloc_libre(np.array([rm * cos(t), y0 + dy * (i + .5), rm * sin(t)]) - u * ep / 2, (r1 - r0, ep, l / cos(f)), np.stack([rad, u, np.cross(rad, u)], 1), col)


def planches_rondes(m, r0, r1, a0, a1, y0, y1, n, teinte=PLANCHE, graine=0, ep=.4):
    """Les planches de cette rampe, en éventail."""
    g = np.random.default_rng(graine); d = (a1 - a0) / n
    for i in range(n):
        a = np.radians([a0 + i * d + .02 * d, a0 + (i + 1) * d - .06 * d]); R = r1 + g.uniform(-.1, .4); P = [(r0 * cos(a[0]), r0 * sin(a[0])), (R * cos(a[0]), R * sin(a[0])), (R * cos(a[1]), R * sin(a[1])), (r0 * cos(a[1]), r0 * sin(a[1]))]
        with m.repere((0, y0 + (y1 - y0) * (i + .5) / n + g.uniform(-.04, .02), 0), rx=90): prisme(m, P, ep, 0, 'Bois', eclaircir(teinte, g.uniform(.86, 1.1)), .07, dos=True)


def cercle_plat(r, a0, a1, y0, y1, n): t = np.linspace(0, 1, n + 1); a = np.radians(a0 + (a1 - a0) * t); return np.stack([r * np.cos(a), y0 + (y1 - y0) * t, r * np.sin(a)], 1)


# ------------------------------------------------------------------ toits de paille
def chaume(m, x0, x1, z0, z1, y, h, axe='x', deb=1.8, rive=1.3, ep=1., graine=0, teinte=PAILLE, pignon=None, col=True):
    """Toit de paille à deux pans : épais, un peu creusé, effiloché en bas ; faîte le long de axe. pignon : teinte des planches qui ferment les bouts."""
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; L, W = (x1 - x0, z1 - z0) if axe == 'x' else (z1 - z0, x1 - x0); l, D = L / 2 + rive, W / 2 + deb; bas = -deb * h / (W / 2) * .72
    with m.repere((cx, y, cz), ry=0 if axe == 'x' else 90):
        g = np.random.default_rng(graine); nu, nv = max(6, 2 * round(l / 1.1)), 6; u, v = np.linspace(-l, l, nu + 1), np.linspace(0, 1, nv + 1); fil = lambda t: bas + (h - bas) * (1 - t) ** 1.16; k = g.normal(0, 1, (nu + 1, nv + 1)); C = coul(teinte) * (1 + .05 * k + .07 * (.5 - v)[None])[..., None]; J = g.uniform(-.28, .28, nu + 1); J[::2] += .2; J[1::2] -= .2
        for s in (-1, 1):
            z = D * v; H = fil(v) + .10 * k * (v > 0) * (v < 1); V = np.stack([np.broadcast_to(u[:, None], (nu + 1, nv + 1)), H, np.broadcast_to(s * z[None], (nu + 1, nv + 1))], -1); q = np.r_[0, np.cumsum(np.hypot(np.diff(z), np.diff(fil(v))))]; uv = np.stack([V[..., 0], np.broadcast_to(q[None], V.shape[:2])], -1) / TUILE['Chaume']; nappe(m, V, 'Chaume', C, uv, envers=s > 0)
            d = np.array([0, -ep, -.35 * s]); B = V + d; nappe(m, B, 'Chaume', coul('A98955') * .92, uv, envers=s < 0)      # le dessous
            E = np.stack([V[:, -1], V[:, -1] + d + np.stack([0 * J, -.25 + J, .25 * s + 0 * J], 1)], 1); nappe(m, E, 'Chaume', np.stack([C[:, -1], np.broadcast_to(coul('B08F58'), (nu + 1, 3))], 1), uv=np.stack([E[..., 0], np.array([0, ep])[None] + 0 * E[..., 0]], -1) / TUILE['Chaume'], envers=s > 0)       # le bord du bas, effiloché
            for i, e in ((0, -1), (-1, 1)): R = np.stack([V[i], B[i] + np.stack([np.full(nv + 1, e * .12), g.uniform(-.2, .1, nv + 1), np.zeros(nv + 1)], 1)], 1); nappe(m, R, 'Chaume', np.stack([C[i] * .95, np.broadcast_to(coul('B08F58'), (nv + 1, 3))], 1), uv=np.stack([q[:, None] + np.zeros((1, 2)), np.array([0, ep])[None] + 0 * R[..., 0]], -1) / TUILE['Chaume'], envers=(e > 0) == (s > 0))
            if col: a, b = np.array([0, h, 0.]), np.array([0, bas, s * D]); t = unite(b - a); n = np.cross(t, X) * s; m.bloc_libre((a + b) / 2 - n * ep * .55, (2 * l, ep, np.linalg.norm(b - a)), np.stack([X, n, np.cross(X, n)], 1), 'LeafyGrass')
        F = np.stack([np.linspace(-l - .35, l + .35, 9), h + .12 + .1 * g.normal(size=9), 0 * np.zeros(9)], 1); tuyau(m, F, .72, 'Chaume', eclaircir(teinte, .9), 8, rayons=np.r_[.55, np.full(7, .74), .55])
        for x in np.linspace(-l + .7, l - .7, max(2, round(l / 1.9))): t = np.linspace(-.3, pi + .3, 8); tuyau(m, np.stack([np.full(8, x), h + .1 + .84 * np.sin(t), .84 * np.cos(t)], 1), .1, 'Lisse', CORDE, 4, bouts=False)      # la botte du faîte et ses liens
        for s in (-1, 1):   # chevrons croisés aux pignons
            x = s * (l - .25); [rondin(m, (x, h + 1.5, -e * 1.5), (x, bas - .55, e * (D + .2)), .24, ECORCE2, 6, col=None) for e in (-1, 1)]
        if pignon:
            for s in (-1, 1):
                x = s * (L / 2 - .1); f = lambda z: fil(abs(z) / D) - ep * .8; zs = np.linspace(-W / 2, W / 2, 9); P = [(-W / 2, -.5), (W / 2, -.5)] + [(z, max(.02, f(z))) for z in zs[::-1] if f(z) > .03]
                with m.repere((x, 0, 0), ry=90 * s): prisme(m, P, -.4, 0, 'Bois', pignon, 0, dos=True, fil='y')
                if col: m.bloc(x - .25, x + .25, 0, h * .55, -W * .3, W * .3, 'WoodPlanks')


def paillasse(m, x, y, z, r, h, n=14, teinte=PAILLE, graine=0, ep=.7, col=True):
    """Toit de paille rond, en cône."""
    g = np.random.default_rng(graine); t = np.linspace(0, 2 * pi, n + 1); v = np.linspace(0, 1, 6); k = g.normal(0, 1, (6, n + 1)); k[:, -1] = k[:, 0]; R = r * v[:, None] + .02; V = np.stack([R * np.cos(t), h * (1 - v[:, None]) ** 1.2 + .06 * k * (v[:, None] > 0), R * np.sin(t)], -1); J = g.uniform(-.3, .3, n + 1); J[-1] = J[0]; uv = np.stack([np.broadcast_to(t[None] * r * .6, k.shape), np.broadcast_to(v[:, None] * hypot(r, h), k.shape)], -1) / TUILE['Chaume']
    with m.repere((x, y, z)):
        C = coul(teinte) * (1 + .05 * k + .06 * (.5 - v[:, None]))[..., None]; nappe(m, V, 'Chaume', C, uv, envers=np.cross(V[3, 0] - V[2, 0], V[2, 1] - V[2, 0])[1] < 0); nappe(m, V - (0, ep, 0), 'Chaume', coul('A98955') * .9, uv, envers=np.cross(V[3, 0] - V[2, 0], V[2, 1] - V[2, 0])[1] > 0); E = np.stack([V[-1], V[-1] * (.97, 1, .97) - np.stack([0 * J, ep + .2 + J, 0 * J], 1)]); nappe(m, E, 'Chaume', np.stack([C[-1], np.broadcast_to(coul('B08F58'), (n + 1, 3))]), np.stack([np.broadcast_to(t * r, (2, n + 1)), np.array([[0], [ep]]) + 0 * E[..., 0]], -1) / TUILE['Chaume'], envers=np.cross(E[1, 0] - E[0, 0], E[0, 1] - E[0, 0])[0] < 0)
        rond(m, 0, h - .3, 0, .5, .7, 'Chaume', eclaircir(teinte, .85), 8, .15); tuyau(m, [(0, h, 0), (0, h + 1.6, 0)], .14, 'Ecorce', ECORCE2, 5)
        if col: m.cylindre(0, 0, r * .92, -ep, h * .22, 'LeafyGrass'); m.cylindre(0, 0, r * .5, h * .22, h * .62, 'LeafyGrass')
