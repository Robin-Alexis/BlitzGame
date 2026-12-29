"""L'hydravion tombé près de la plage. Il venait de la mer : le nez dans le pré, la queue restée derrière. On traverse son fuselage par deux portes
et par la cassure ; son aile brisée fait une rampe jusque sur son dos."""
from boucan_bois import *

AXE, RAYON = 3., 4.8                          # hauteur de l'axe du fuselage et son rayon : le ventre est enfoncé dans la terre
SOL_ = .25                                    # le plancher de la cabine
JAUNE, BLANC_, ROUGE_, DEDANS_ = 'F0B23C', 'EFE7D4', 'CF4A34', '9DAA9A'
PORTES_ = [(1.2, 4.8, 1), (-6., -2.4, -1)]    # de x à x, et de quel côté
CASSE = 7.                                    # où le fuselage s'est rompu
AILE = (-8.5, -.8)                            # de quel x à quel x l'aile s'attache


def peau(m, xs, rs, n=36, garder=lambda x, a: True, teinte=lambda x, a: JAUNE, ep=.32, dents=None, graine=0):
    """Une coque ronde le long de x : dehors, dedans, et la tranche de la cassure. garder(x, angle) : les cases pleines ; angle de 0, vers z+, à 90, en haut."""
    xs, rs = np.asarray(xs, float), np.asarray(rs, float); a = np.linspace(0, 2 * pi, n + 1); X_ = np.repeat(xs[:, None], n + 1, 1); X_[-1] += np.zeros(n + 1) if dents is None else dents; pente = np.gradient(rs, xs)
    for k, e in ((1, 0), (-1, ep)):
        R = np.maximum(rs - e, .02)[:, None]; V = np.stack([X_, AXE + R * np.sin(a), R * np.cos(a)], -1); N = unite(np.stack(np.broadcast_arrays(-pente[:, None], np.sin(a)[None], np.cos(a)[None]), -1)) * k; U = np.stack([X_, np.broadcast_to(a[None] * RAYON, X_.shape)], -1) / TUILE['Coque']; P, Q, W, C, T = [], [], [], [], []
        for i in range(len(xs) - 1):
            for j in range(n):
                x, b = (xs[i] + xs[i + 1]) / 2, float(np.degrees(a[j] + a[j + 1]) / 2)
                if not garder(x, b): continue
                q = len(P) * 4; I = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)); P.append([V[t] for t in I]); Q.append([N[t] for t in I]); W.append([U[t] for t in I]); C.append([coul(teinte(x, b) if k > 0 else DEDANS_) * (1. if k > 0 else .9)] * 4); T += [(q, q + 1, q + 2), (q, q + 2, q + 3)]
        m.ajouter('Coque', np.concatenate(P), np.concatenate(Q), T, teinte=np.concatenate(C), uv=np.concatenate(W))
    if dents is not None: b = np.stack([np.stack([X_[-1], AXE + q * np.sin(a), q * np.cos(a)], -1) for q in (rs[-1], rs[-1] - ep)]); m.ajouter('Metal', b.reshape(-1, 3), np.tile(X, (2 * n + 2, 1)), np.concatenate([[(j, j + 1, j + n + 2), (j, j + n + 2, j + n + 1)] for j in range(n)]), teinte='D8D2C4')


def dans_porte(x, b): return any(p < x < q and (b < 40 or b > 320 if s > 0 else 140 < b < 220) for p, q, s in PORTES_)
def cercle(x, a0, a1, r, n=14): t = np.radians(np.linspace(a0, a1, n)); return np.stack([np.full(n, x), AXE + r * np.sin(t), r * np.cos(t)], 1)
def livree(x, b):
    """Jaune dessus, blanc cassé dessous, un filet rouge entre les deux ; le nez est rouge."""
    y = sin(radians(b)); return ROUGE_ if x < -17.6 or -.12 < y < .08 else JAUNE if y >= .08 else BLANC_


def plaque(m, x0, x1, a0, a1, r=RAYON, col='Metal'):
    """Volume d'un pan du fuselage, entre deux angles."""
    a, b = radians(a0), radians(a1); c = (a + b) / 2; l = 2 * r * sin((b - a) / 2); k = r * cos((b - a) / 2) - .15; n = np.array([0, sin(c), cos(c)]); m.bloc_libre(((x0 + x1) / 2, AXE + k * sin(c), k * cos(c)), (x1 - x0, .5, l + .25), np.stack([X, n, np.cross(X, n)], 1), col)


def fuselage(m):
    g = np.random.default_rng(3); xs = np.r_[-21., -20.6, -19.8, -18.8, -17.6, -16., -14., -11.6, np.linspace(-9.6, -6, 4), np.linspace(-6, -2.4, 4)[1:], np.linspace(-2.4, 1.2, 4)[1:], np.linspace(1.2, 4.8, 4)[1:], CASSE - .6]; rs = np.interp(xs, (-21, -20.6, -19.8, -18.8, -17.6, -16, -14, -11.6, -9.6), (.3, 1.3, 2.2, 2.9, 3.5, 4.05, 4.45, 4.72, RAYON)); dents = g.uniform(-.7, 1.5, 37); dents[-1] = dents[0]
    vitre = lambda x, b: -16.4 < x < -12. and (20 < b < 62 or 118 < b < 160); peau(m, xs, rs, garder=lambda x, b: not dans_porte(x, b), teinte=lambda x, b: '35566A' if vitre(x, b) else livree(x, b), dents=dents)
    for x in (-16.05, -14, -11.6): [tuyau(m, cercle(x, p, q, float(np.interp(x, xs, rs)) + .02, 6), .12, 'Metal', 'F6EBD2', 5) for p, q in ((20, 62), (118, 160))]       # montants du poste de pilotage
    for x in np.arange(-8.4, CASSE - 1, 3.): tuyau(m, cercle(x, -28, 208, RAYON - .42, 16), .16, 'Metal', '7E8A7C', 5, bouts=False) if not any(p - .2 < x < q + .2 for p, q, _ in PORTES_) else None        # les couples, dedans
    for p, q, s in PORTES_:
        for x in (p, q): tuyau(m, cercle(x, *((-40, 40) if s > 0 else (140, 220)), RAYON, 7), .2, 'Metal', 'F6EBD2', 5)
        t = radians(40); tuyau(m, [(p, AXE + RAYON * sin(t), s * RAYON * cos(t)), (q, AXE + RAYON * sin(t), s * RAYON * cos(t))], .2, 'Metal', 'F6EBD2', 5)
    for x in (-8., 6., -.6):
        for s in (-1, 1):
            if any(p - .8 < x < q + .8 and s == c for p, q, c in PORTES_): continue
            t = radians(14)
            with m.repere((x, AXE + RAYON * sin(t), s * RAYON * cos(t)), ry=0 if s > 0 else 180, rx=-14): rond(m, 0, 0, -.1, .95, .22, 'Metal', 'F6EBD2', 14, .06, axe='z'); rond(m, 0, 0, .06, .7, .1, 'Lisse', '35566A', 12, .02, axe='z')
    boite(m, -9.6, CASSE - .6, SOL_ - .5, SOL_, -3.9, 3.9, 'Tole', 'A9B2A2', .05, fil='x'); m.bloc(-9.6, CASSE - .2, -1.4, SOL_, -3.9, 3.9, 'Metal'); r = RAYON - .35; t = np.radians(np.linspace(-32, 212, 24)); prisme_x(m, [(AXE + r * sin(q), r * cos(q)) for q in t], -9.6, -9.3)       # le plancher, la cloison du poste de pilotage
    m.bloc(-9.7, -9.2, 0, 7.4, -4, 4, 'Metal'); [m.bloc(a, b, -1, h, -l, l, 'Metal') for a, b, h, l in ((-16.4, -9.6, 6.9, 3.3), (-13., -9.6, 5.2, 4.4), (-16.6, -13., 4.9, 4.), (-18.9, -16.4, 5., 3.1), (-20.8, -18.9, 4.3, 1.9))]; x0, x1 = -9.6, CASSE - .2
    for s in (-1, 1):
        L = sorted((p, q) for p, q, c in PORTES_ if c == s); U = [x0] + [v for w in L for v in w] + [x1]; A = (lambda p, q: (p, q)) if s > 0 else (lambda p, q: (180 - q, 180 - p))
        for a, b in zip(U[::2], U[1::2]): plaque(m, a, b, *A(-36, 2)); plaque(m, a, b, *A(2, 40))
        plaque(m, x0, x1, *A(40, 72))
    plaque(m, x0, x1, 72, 108)


def prisme_x(m, P, x0, x1, teinte=DEDANS_):
    """Cloison tracée dans le plan (y, z)."""
    P = np.array(P); c = P.mean(0); V = np.r_[[c], P]; n = len(P); T = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]; [m.ajouter('Coque', np.c_[np.full(n + 1, x), V], np.tile(X * s, (n + 1, 1)), T, teinte=teinte) for x, s in ((x0, -1), (x1, 1))]


def aile(m, A, B, c0=1., c1=.72, teintes=(JAUNE, BLANC_, ROUGE_), arrache=None, graine=0):
    """Une aile, de son attache A à son bout B : profil bombé, une bande blanche et le bout rouge. A et B : le milieu de sa corde."""
    A, B = np.asarray(A, float), np.asarray(B, float); corde_ = AILE[1] - AILE[0]; f = np.array([(-.5, 0), (-.46, .30), (-.30, .52), (-.05, .55), (.25, .36), (.5, .04), (.5, -.04), (.2, -.10), (-.2, -.16), (-.44, -.14)]); g = np.random.default_rng(graine); t = np.r_[0, .12, .3, .5, .62, .66, .78, .82, .94, 1.]; d = unite(B - A); up = unite(np.cross(d, X)); up = up * np.sign(up[1]); long = np.cross(up, d); long = long * np.sign(long[0]); V = []
    for i, q in enumerate(t): k = (c0 + (c1 - c0) * q) * (1 if i < len(t) - 1 else .72); o = A + (B - A) * q; V.append([o + X * p * corde_ * k + up * h * 1.9 * (1 if i < len(t) - 1 else .35) + (d * g.uniform(-.8, .9) if i == 0 and arrache else 0) for p, h in np.r_[f, f[:1]]])
    V = np.array(V); C = np.array([[coul(teintes[2] if a >= .94 else teintes[1] if .62 <= a < .82 else teintes[0]) * (1 if j < 5 else .82) for j in range(len(f))] for a in (t[:-1] + .001)]); nappe(m, V, 'Coque', cases=C, uv=np.stack([V[..., 0], V[..., 2]], -1) / TUILE['Coque'], envers=np.cross(V[2, 2] - V[1, 2], V[1, 3] - V[1, 2]) @ up < 0)
    for i, s in ((0, -1), (-1, 1)): m.ajouter('Coque', V[i][:-1], np.tile(d * s, (len(f), 1)), [(0, j, j + 1) for j in range(1, len(f) - 1)], teinte=eclaircir(teintes[0 if i == 0 else 2], .7))
    for a, b, l in ((0, .33, .94), (.33, .66, .94), (.66, .9, .94), (.9, .97, .72)): p, q = A + (B - A) * a, A + (B - A) * b; k = c0 + (c1 - c0) * (a + b) / 2; m.bloc_libre((p + q) / 2 + up * .35, (corde_ * k * l, 1.1, np.linalg.norm(q - p) + .1), np.stack([long, up, np.cross(long, up)], 1), 'Metal')


def moteur(m, helice=True, graine=0):
    """Moteur en étoile dans son capot, l'hélice vers x-."""
    with m.repere(rz=90): tourner(m, [(.4, -3.2), (1.1, -2.2), (1.75, -.6), (1.9, .8), (1.75, 1.7), (1.3, 1.9)], 'Coque', JAUNE, 16, lisse=50, teintes=[JAUNE, JAUNE, JAUNE, ROUGE_, ROUGE_]); tourner(m, [(1.35, 1.75), (0, 1.75)], 'Metal', '4A4F50', 14); tourner(m, [(.6, 1.7), (.6, 2.3), (.42, 2.8), (0, 3.)], 'Metal', 'D8D2C4', 12, lisse=50)
    if helice:
        for k, plie in ((20, 0), (140, .5), (260, 1.1)):
            with m.repere((-2.35, 0, 0), rx=k): t = np.linspace(0, 1, 6); w = np.array([.16, .34, .42, .40, .30, .06]); V = np.stack([np.stack([-plie * t ** 2 * 1.6 + s * w * .35, .4 + 3.6 * t * (1 - .12 * plie * t), s * w], 1) for s in (-1, 1)], 1); C = np.where((t > .82)[:, None, None], coul('F2B632'), coul('6A5138')) * np.ones((6, 2, 1)); [nappe(m, V, 'Lisse', C, envers=e) for e in (False, True)]


def flotteur(m, l=8.):
    k = 9; s = np.linspace(-1, 1, k); w = 1.25 * (1 - np.abs(s) ** 2.4) ** .6 + .02; a = np.linspace(0, 2 * pi, 11); V = np.stack([np.stack([np.full(11, x * l), .1 + q * .95 * np.sin(a) + .35 * abs(x) ** 3, q * np.cos(a)], 1) for x, q in zip(s, w)]); C = np.where((np.sin((a[1:] + a[:-1]) / 2) > .1)[None, :, None], coul(JAUNE), coul(BLANC_)) * np.ones((k - 1, 10, 1)); nappe(m, V, 'Coque', cases=C, uv=np.stack([V[..., 0], a[None] * 1.2 + 0 * V[..., 0]], -1) / TUILE['Coque'], envers=np.cross(V[4, 2] - V[3, 2], V[3, 3] - V[3, 2])[1] < 0); m.bloc(-l * .8, l * .8, -.8, 1., -1., 1., 'Metal')


def queue(m):
    """La queue, plantée de travers, avec sa dérive."""
    g = np.random.default_rng(8); xs = np.r_[0, 2, 4.5, 7.5, 11, 14.5, 17.]; rs = np.array([4.5, 4.2, 3.7, 3.0, 2.15, 1.3, .5]); dents = g.uniform(-.6, 1.2, 25); dents[-1] = dents[0]
    with m.repere(ry=180): peau(m, -xs[::-1], rs[::-1], 24, teinte=lambda x, b: ROUGE_ if x < -15.4 else livree(-8, b), dents=dents)      # la cassure regarde l'avion
    h = AXE; prisme(m, [(8.2, h + 2.4), (16.6, h + .9), (19.4, h + 10.4), (18.4, h + 11.6), (15.4, h + 11.6), (12.2, h + 6.8)], -.28, .28, 'Coque', JAUNE, .12, dos=True); prisme(m, [(15.6, h + 1.3), (16.6, h + .9), (19.4, h + 10.4), (18.4, h + 11.6), (17.4, h + 11.6), (16., h + 5.)], -.34, .34, 'Coque', ROUGE_, .1, dos=True)
    for s in (-1, 1): boite(m, 12., 16.6, h + .5, h + .95, *sorted((s * 1.2, s * 8.4)), 'Coque', JAUNE, .16, col='Metal'); boite(m, 11.9, 16.7, h + .46, h + .99, *sorted((s * 8.4, s * 9.4)), 'Coque', ROUGE_, .16, col='Metal')
    m.bloc(8.6, 18.6, h + 1., h + 10., -.4, .4, 'Metal'); m.bloc(10.5, 16.4, -1, h + 1.6, -1.5, 1.5, 'Metal')
    for s in (-1, 1): m.bloc_libre((5.4, AXE, s * 3.5), (10.6, 6.4, .5), np.stack([unite((1, 0, -s * .22)), Y, np.cross(unite((1, 0, -s * .22)), Y)], 1), 'Metal')
    m.bloc_libre((5.4, AXE + 3.35, 0), (10.6, .5, 5.6), np.stack([unite((1, -.21, 0)), np.cross(Z, unite((1, -.21, 0))), Z], 1), 'Metal'); m.bloc(0, 9.7, -1.4, .05, -3.4, 3.4, 'Metal'); m.bloc(9.4, 10.6, 0, 6, -2.4, 2.4, 'Metal')
    with m.repere((0, 0, 0)): boite(m, .2, 9.6, -.4, .06, -3.3, 3.3, 'Tole', 'A9B2A2', .05, fil='x')


def epave():
    m = Modele('Epave'); X0, Y0, Z0, a = PLACES['Epave']; sol_ = lambda x, z: hauteur(*ici('Epave', x, z)[:2]) - Y0; fuselage(m); xm = sum(AILE) / 2; g = np.random.default_rng(5)
    boite(m, AILE[0] + .3, AILE[1] - .3, AXE + 3.6, AXE + 5., -3.2, 3.2, 'Coque', JAUNE, .4, sans='y', col='Metal')      # l'attache des ailes, sur le dos
    aile(m, (xm, 7.5, -3.), (xm - 1.2, 6.2, -25.5)); aile(m, (xm + .4, 7.35, 3.6), (xm + 2.6, sol_(xm + 2.6, 26) - .45, 26.), arrache=True, graine=2)       # au nord, l'aile tient encore ; au sud, elle est tombée
    with m.repere((xm - 4.4, 5.9, -13.)): moteur(m)
    with m.repere((xm + 13.4, sol_(xm + 13.4, 14.5) + 1.5, 14.5), ry=62, rx=24, rz=-14): moteur(m, False); m.bloc(-1.9, 1.2, -1.7, 1.6, -1.65, 1.65, 'Metal'); m.bloc(1.2, 2.8, -.9, .9, -.9, .9, 'Metal')
    z = -20.6; y = sol_(xm - 1, z); [tuyau(m, [(xm - 1 + q, y + 1., z), (xm - 1 + q * .7, 6.3, z)], .2, 'Metal', 'E9E1D0', 6) for q in (-2., 2.)]; m.cylindre(xm - 3., z, .4, y, 6, 'Metal'); m.cylindre(xm + 1., z, .4, y, 6, 'Metal')
    with m.repere((xm - 1, y + .7, z)): flotteur(m, 6.4)
    x, z = 23., -8.5
    with m.repere((x, sol_(x + 6, z) + .1, z), ry=-26, rz=5): queue(m)
    [boite(m, u - .1, u + l, sol_(u, w) - .1, sol_(u, w) + .12, w, w + 1.6, 'Coque', c, .04) for u, w, l, c in ((13., -2.2, 2.2, JAUNE), (16.6, 1.8, 1.6, BLANC_), (17.8, -6.4, 2.6, JAUNE))]; return m       # tôles perdues en route
