"""Les repères de Port-Boulon, un par quartier : la carcasse d'un navire en construction au chantier, les cabanons, le feu et le ponton du port de
pêche, le Boulon de laiton de la ville haute et son écrou, sur le kiosque ; et, au catalogue, les bacs à palmiers et les barques à flot. Mesures du plan, sauf le catalogue."""
from port_sols import *

BOIS_NEUF, BOIS_COUPLE, BOIS_QUILLE, LAITON, LAITON2 = 'DDB07A', 'BE8D5C', 'A06C3E', 'E3A93C', 'C98B2C'


# ------------------------------------------------------------------ la carcasse du navire
AXE, L_NAVIRE = (LANCEMENT[2] + LANCEMENT[3]) / 2, 50.      # le milieu de la cale de lancement ; longueur de la quille à la proue
PLANCHER, DE_BORD = 3.6, (13., 20.)           # hauteur du plancher de chantier au-dessus de la pente ; où l'on traverse le navire de part en part


def gabarit(t, q):
    """Un point de la coque : t de la proue (0) à la poupe (1), q de la quille (0) au pont (1). Rend x, y et la demi-largeur."""
    a = np.asarray(q, float) * pi / 2; av, ar = max(0., 1 - t / .36), max(0., (t - .72) / .28); l = 8.6 * min(1., (t / .40 + .02)) ** .55 * (1 - .24 * ar ** 2); e = .62 + 1.0 * av ** 1.5 + .35 * ar; h = 12.4 + 5. * max(0., 1 - t / .5) ** 2 + 2.6 * ar ** 2
    return -7.5 + L_NAVIRE * t - 7. * (1 - np.cos(a)) ** 1.2 * av ** 1.4 + 3. * (1 - np.cos(a)) * ar ** 2, 1.9 + h * (1 - np.cos(a)) ** .95, l * np.sin(a) ** e


def ruban(m, P, N, l, h, teinte):
    """Pièce de bois courbe à quatre faces : P la ligne de son milieu, N le dehors, l sa largeur dans la longueur du navire, h son épaisseur."""
    P, N = np.asarray(P, float), unite(N); c = [P + X * (l / 2 * i) + N * (h / 2 * j) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for a, b, n in ((0, 1, -N), (1, 2, np.tile(X, (len(P), 1))), (2, 3, N), (3, 0, np.tile(-X, (len(P), 1)))): k = len(P); i = np.arange(k - 1); m.ajouter('Bois', np.r_[c[a], c[b]], np.r_[n, n], np.r_[np.stack([i, i + 1, i + k + 1], 1), np.stack([i, i + k + 1, i + k], 1)], teinte=teinte, uv=np.stack([np.r_[np.zeros(k), np.full(k, l)], np.tile(np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))], 2)], 1) / TUILE['Bois'])
    for i, s in ((0, -1), (-1, 1)): m.ajouter('Bois', [q[i] for q in c], [unite(P[-1] - P[-2]) * s] * 4, [(0, 1, 2), (0, 2, 3)], teinte=eclaircir(teinte, 1.1))


def barre(m, a, b, l, h, mat):
    """Volume seul d'une poutre entre deux points (voir poutre)."""
    a, b = np.asarray(a, float), np.asarray(b, float); z = unite(b - a); x = unite(np.cross(Y, z)); m.bloc_libre((a + b) / 2, (l, h, np.linalg.norm(b - a)), np.stack([x, np.cross(z, x), z], 1), mat)


def carcasse(m):
    """Un grand navire de bois en construction : quille, couples et premiers bordés. Il coupe la longue vue du chantier ; une passerelle le traverse."""
    g = np.random.default_rng(6); q = np.linspace(.03, 1, 9); T_ = np.linspace(.03, .97, 16); entre = lambda x, a=0.: DE_BORD[0] - a < x < DE_BORD[1] + a
    with m.repere((LANCEMENT[0], 0, AXE), rz=-np.degrees(atan2(-pente_lancement(COTE), COTE - LANCEMENT[0]))):
        # quille, étrave, étambot, et les billots qui les portent
        poutre(m, (-8, 1.55, 0), (L_NAVIRE - 7.2, 1.55, 0), 1.5, 1.1, 'Bois', BOIS_QUILLE, .12); u = np.linspace(0, 1, 12); etrave = np.stack(gabarit(0., u)[:2] + (0 * u,), 1); etrave = np.r_[etrave, [etrave[-1] + (-.9, 2.6, 0)]]; d = unite(np.gradient(etrave, axis=0)); n = np.stack([-d[:, 1], d[:, 0], 0 * d[:, 0]], 1)
        c = [etrave + n * a + Z * b for a, b in ((-.7, -.6), (.8, -.35), (.8, .35), (-.7, .6))]
        for a, b, nn in ((0, 1, -Z), (1, 2, n), (2, 3, Z), (3, 0, -n)): k = len(etrave); i = np.arange(k - 1); m.ajouter('Bois', np.r_[c[a], c[b]], np.tile(nn, (2 * k, 1)) if np.ndim(nn) == 1 else np.r_[nn, nn], np.r_[np.stack([i, i + 1, i + k + 1], 1), np.stack([i, i + k + 1, i + k], 1)], teinte=BOIS_QUILLE)
        m.ajouter('Bois', [q_[-1] for q_ in c], [d[-1]] * 4, [(0, 1, 2), (0, 2, 3)], teinte=BOIS_NEUF); x, y, _ = gabarit(1., np.array([0., 1.])); poutre(m, (x[0], 1.5, 0), (x[1] + .4, y[1] + 1.4, 0), 1.1, 1.3, 'Bois', BOIS_QUILLE, .1)
        for x in np.arange(-5.5, L_NAVIRE - 8, 5.4): boite(m, x - .8, x + .8, 0 if x > 0 else -1., 1.05, -1.7, 1.7, 'Bois', eclaircir('9C6B45', g.uniform(.92, 1.08)), .12, sans='y', fil='z')
        # couples
        for i, t in enumerate(T_):
            x, y, w = gabarit(t, q)
            for sg in (-1, 1):
                P = np.stack([x, y, sg * w], 1)
                if entre(x[4], .2): k = y > PLANCHER + 6.6; P = P[k] if k.sum() > 1 else P[-2:]   # au-dessus du passage, on ne garde que le haut des couples
                d = np.gradient(P, axis=0); ruban(m, P, np.cross(X, d) * sg, .62, .78, eclaircir(BOIS_COUPLE, g.uniform(.92, 1.08)))
        # bordés : ceux du bas sont posés, les autres montent encore
        rangs = np.linspace(.10, .74, 11); V_ = lambda t, a, e: (lambda x, y, w: (x, y, w + e))(*gabarit(t, a))
        for sg in (-1, 1):
            for j, (a, b) in enumerate(zip(rangs, rangs[1:])):
                fin = (.97, .97, .97, .97, .97, .97, .86, .68 if sg > 0 else .80, .52, .36)[j]
                for t0, t1 in (((.02, .405), (.545, fin)) if j > 2 else ((.02, fin),)):
                    if t1 - t0 < .03: continue
                    t = np.linspace(t0, t1, max(2, round((t1 - t0) * 17)) + 1); c = np.array([eclaircir(BOIS_NEUF, g.uniform(.88, 1.1)) for _ in range(max(1, len(t) // 5) + 1)]); C = c[(np.arange(len(t) - 1) + j * 2) // 5 % len(c)][:, None]
                    for e, dehors in ((.52, True), (.36, False)):
                        V = np.stack([np.stack([V_(k, h, e) for h in (a + .004, b - .004)]) for k in t]); V[..., 2] *= sg; r = np.cross(V[1, 0] - V[0, 0], V[0, 1] - V[0, 0]); nappe(m, V, 'Bois', cases=C, envers=(r[2] * sg > 0) != dehors, fil='x')
                    H_ = np.array([[V_(k, b - .004, e) for e in (.36, .52)] for k in t]); H_[..., 2] *= sg; r = np.cross(H_[1, 0] - H_[0, 0], H_[0, 1] - H_[0, 0]); nappe(m, H_, 'Bois', eclaircir(BOIS_NEUF, 1.1), envers=r[1] < 0)   # le chant du haut
            for h in (.86, 1.):   # lisses du haut, posées sur les couples
                P = np.array([V_(t, h, .3) for t in np.linspace(.0, .97, 18)]); P[:, 2] *= sg; tuyau(m, P, .3, 'Bois', eclaircir(BOIS_NEUF, .95), 6)
        # le plancher de chantier et ce qui l'arrête
        a, b = -2.6, L_NAVIRE - 14.; n = round((b - a) / 1.5); d = (b - a) / n; large = lambda x: float(np.interp(PLANCHER, *gabarit((x + 7.5) / L_NAVIRE, np.linspace(0, 1, 40))[1:]))
        for i in range(n):
            x = a + d * (i + .5); w = 8.9 if entre(x) else large(x) - .3; boite(m, x - d / 2 + .03, x + d / 2 - .03, PLANCHER - .4, PLANCHER, -w, w, 'Bois', eclaircir('D6A66E', g.uniform(.90, 1.07)), .05, fil='z')
        t = np.linspace(a + .1, b - .1, 14); nappe(m, np.array([[(x, PLANCHER - .34, w * (large(x) - .5)) for w in (-1, 0, 1)] for x in t]), 'Bois', '7A5334', envers=True); m.grille('Bois', (DE_BORD[0] + .1, PLANCHER - .36, -8.7), X * (DE_BORD[1] - DE_BORD[0] - .2), Z * 17.4, 2, 5, Y, teinte='7A5334')     # le dessous des planches ferme leurs joints
        for i, j in ((0, 5), (5, 8), (8, 12)): barre(m, etrave[i], etrave[j], 1.3, 1.5, 'Wood')
        k = np.linspace(a, b, 13); [m.bloc(p, r, -.5, PLANCHER, .2 - min(large(p), large(r)), min(large(p), large(r)) - .2, 'WoodPlanks') for p, r in zip(k, k[1:])]; m.bloc(*DE_BORD, PLANCHER - 1.2, PLANCHER, -8.9, 8.9, 'WoodPlanks')
        for i, (t0, t1) in enumerate(zip(T_, T_[1:])):   # le flanc : un bloc entre deux couples, jusqu'au dernier bordé
            x0, x1 = -7.5 + L_NAVIRE * t0, -7.5 + L_NAVIRE * t1; w = gabarit((t0 + t1) / 2, .55)[2]; haut = 1.9 + (gabarit((t0 + t1) / 2, 1.)[1] - 1.9) * (.62 if t1 < .40 else .50 if t1 < .7 else .40)
            for p, r in ([(x0, min(x1, DE_BORD[0])), (max(x0, DE_BORD[1]), x1)]):
                if r - p > .2: [m.bloc(p, r, 1.2, haut, *sorted((sg * max(.2, w - .5), sg * (w + .5))), 'Wood') for sg in (-1, 1)]
        for x in DE_BORD:   # montants du passage
            for sg in (-1, 1): poutre(m, (x, PLANCHER - .4, sg * 8.5), (x, PLANCHER + 7.2, sg * 8.5), .8, .8, 'Bois', BOIS_QUILLE, .08, col='Wood')
        for sg in (-1, 1): poutre(m, (DE_BORD[0] - .8, PLANCHER + 7.2, sg * 8.5), (DE_BORD[1] + .8, PLANCHER + 7.2, sg * 8.5), .9, 1., 'Bois', BOIS_QUILLE, .08, col='Wood')
        for x in (-1., 6., 27., 36.):   # étais
            t = (x + 7.5) / L_NAVIRE; _, y, w = gabarit(t, .5); [poutre(m, (x, 0, sg * (w + 4.)), (x, y - .2, sg * (w + .55)), .6, .6, 'Bois', eclaircir('C99A66', g.uniform(.9, 1.08)), .06, col='Wood') for sg in (-1, 1)]
    # les deux passerelles, du quai au passage
    R = atan2(-pente_lancement(COTE), COTE - LANCEMENT[0]); u = sum(DE_BORD) / 2; x, y = LANCEMENT[0] + u * cos(R) + PLANCHER * sin(R), PLANCHER * cos(R) - u * sin(R); l = 5.2
    for sg, z in ((-1, LANCEMENT[2] - .8), (1, LANCEMENT[3] + .8)):
        a, b = np.array([x, .04, z]), np.array([x, y, AXE + sg * 8.7]); d = b - a; n = 7; [poutre(m, a + d * (i + .5) / n - X * l / 2 - Y * .15, a + d * (i + .5) / n + X * l / 2 - Y * .15, np.linalg.norm(d) / n - .05, .28, 'Bois', eclaircir('D6AC7A', .94 + .08 * (i % 2)), .05) for i in range(n)]
        for w in (-1, 1): poutre(m, a + X * w * (l / 2 - .2) - Y * .42, b + X * w * (l / 2 - .2) - Y * .42, .35, .5, 'Bois', '8A5F3E', .06); rambarde(m, [a + X * w * (l / 2 - .1), b + X * w * (l / 2 - .1)], GARDE, 'E8D9B8', pas=2.8)
        h = atan2(d[1], abs(d[2])); t = unite(d); haut = unite(np.cross(t, X)); haut = haut if haut[1] > 0 else -haut; M = np.stack([np.cross(haut, t), haut, t], 1); m.bloc_libre((a + b) / 2 - haut * .25, (l, .5, np.linalg.norm(d) + .4), M, 'WoodPlanks')


# ------------------------------------------------------------------ le port de pêche
CABANONS = ((-119.4, 168., 0), (-122., 181., 1), (-119.4, 194., 2))


def cabanon(m, c1, c2, graine=0):
    """Abri à barque en planches peintes, ouvert des deux côtés : on le traverse. Façade vers z+."""
    l, p, h = 4.3, 4.2, 6.; g = np.random.default_rng(graine); col = lambda i: eclaircir((c1, c2)[i % 2], g.uniform(.95, 1.05))
    boite(m, -l - .5, l + .5, -.4, .16, -p - .5, p + .5, 'Bois', 'B98A5C', .1, fil='x', sans='y', col='WoodPlanks')
    for sg in (-1, 1):   # les longs côtés
        n = 7; [boite(m, *sorted((sg * l, sg * (l - .3))), .1, h, -p + 2 * p * i / n + .02, -p + 2 * p * (i + 1) / n - .02, 'Bois', col(i), .05, sans='yYzZ', fil='y') for i in range(n)]; m.bloc(*sorted((sg * l, sg * (l - .4))), 0, h, -p, p, 'WoodPlanks')
        poutre(m, (sg * l, h, -p - .5), (sg * l, h, p + .5), .5, .5, 'Bois', BOIS2, .06)
    for sg, a, y1 in ((1, l * .75, 5.), (-1, l * .5, 4.8)):   # la façade et le dos, avec leur passage
        z = sg * p
        with m.repere((0, 0, z), ry=0 if sg > 0 else 180):
            n = 8; e = 2 * l / n
            for i in range(n):
                x0, x1 = -l + e * i, -l + e * (i + 1); y0 = y1 if min(abs(x0), abs(x1)) < a - .1 else .1; pointe = lambda x: h + 3.1 * (1 - abs(x) / l)
                x0, x1 = (max(x0, a) if x0 > 0 and y0 < 1 else x0), (min(x1, -a) if x1 < 0 and y0 < 1 else x1); prisme(m, [(x0 + .02, y0), (x1 - .02, y0), (x1 - .02, pointe(x1)), *([(0, h + 3.1)] if x0 < -.05 and x1 > .05 else []), (x0 + .02, pointe(x0))], -.3, 0, 'Bois', col(i), .05, dos=True, fil='y')
            m.bloc(-l, -a, 0, h, -.35, .05, 'WoodPlanks'); m.bloc(a, l, 0, h, -.35, .05, 'WoodPlanks'); m.bloc(-a, a, y1, h + 1.6, -.35, .05, 'WoodPlanks')
            for x in (-a, a): boite(m, x - .25, x + .25, .1, y1 + .4, -.4, .14, 'Bois', 'FFF3DA', .06, sans='y', fil='y')
            boite(m, -a - .25, a + .25, y1, y1 + .5, -.4, .16, 'Bois', 'FFF3DA', .06, fil='x')
            if sg > 0:
                with bien_rond(m, 0, h + 1.3, .02): bouee(m, 0, 0, 0, .95)
    toit_2pans(m, -l, l, -p, p, h, 3.2, 'z', deb=.8, rive=.7); [m.bloc_libre((sg * l / 2, h + 1.7, 0), (hypot(l, 3.2) + .8, .4, 2 * p + 1.4), tourne(-sg * np.degrees(atan2(3.2, l)), 'z'), 'Slate') for sg in (-1, 1)]


def pecheurs_plage(m, s):
    """Les trois cabanons de la plage, décalés, sur leur terrasse de planches."""
    c = ((s['volets'], 'FFF3DA'), ('E8A33C', 'FFF3DA'), (s['volets2'], 'F6E3BC'))
    for x, z, i in CABANONS:
        with m.repere((x, H_ESTACADE, z), ry=-90): cabanon(m, *c[i], i)


def feu(m, s):
    """Le feu du môle : petite tour peinte, lanterne et garde-corps."""
    c = s['volets']; x, z = (MOLE[0] + MOLE[1]) / 2, MOLE[2] + 5.4
    with m.repere((x, 0, z)):
        rond(m, 0, 0, 0, 3.4, .5, 'Taille', COPING, 16, .14); tourner(m, [(2.3, .5), (2.1, 1.6), (1.75, 1.8), (1.6, 4.4), (1.5, 7.2), (1.4, 9.6), (1.4, 10.), (2.3, 10.5), (2.3, 11.), (0, 11.)], 'Crepi', n=16, lisse=30, teintes=['EFE2CC', 'EFE2CC', 'FFF4DE', c, 'FFF4DE', c, PIERRE, PIERRE, 'DCCDB0'])
        a = np.linspace(0, 2 * pi, 11)[:-1]; [tuyau(m, [(2.15 * cos(q), 11., 2.15 * sin(q)), (2.15 * cos(q), 12.6, 2.15 * sin(q))], .08, 'Metal', FER, 5, bouts=False) for q in a]; [tuyau(m, [(2.15 * cos(q), y, 2.15 * sin(q)) for q in a], .1, 'Metal', FER, 5, boucle=True) for y in (11.9, 12.6)]
        tourner(m, [(1.05, 11.), (1.05, 13.4)], 'Lisse', 'FFF0B8', 12); [tuyau(m, [(1.1 * cos(q), 11., 1.1 * sin(q)), (1.1 * cos(q), 13.4, 1.1 * sin(q))], .09, 'Metal', FER, 4, bouts=False) for q in a[::2]]; tourner(m, [(1.5, 13.3), (1.45, 13.7), (.9, 14.7), (.25, 15.2), (.2, 15.9), (0, 16.)], 'Metal', c, 14, lisse=60)
        m.cylindre(0, 0, 3.4, 0, .5, 'Slate'); m.cylindre(0, 0, 2., .5, 11., 'Slate')


def ponton(m):
    """Ponton de bois au milieu du bassin."""
    x0, x1, z0, z1 = PONTON; y = -.7; n = 19; d = (x1 - x0) / n; g = np.random.default_rng(8); m.grille('Bois', (x0 + .1, y - .3, z0 + .1), X * (x1 - x0 - .2), Z * (z1 - z0 - .2), 6, 1, Y, teinte='6E4A30')
    for i in range(n): boite(m, x0 + i * d + .03, x0 + (i + 1) * d - .03, y - .35, y, z0, z1, 'Bois', eclaircir('C99B66', g.uniform(.88, 1.08)), .06, fil='z')
    for z in (z0 + .5, z1 - .5): poutre(m, (x0, y - .65, z), (x1, y - .65, z), .6, .6, 'Bois', '8A5F3E', .06)
    for x in (x0 + 1, (x0 + x1) / 2, x1 - 2.4):
        for z in (z0 - .35, z1 + .35): tourner(m, [(.5, -6), (.5, 1.3), (.56, 1.35), (.56, 1.7), (.3, 1.95), (0, 2.)], 'Bois', n=8, lisse=35, c=(x, z), teintes=['8A5F3E', '8A5F3E', 'F6EBD2', 'F6EBD2', 'F6EBD2']); m.cylindre(x, z, .55, -6, 1.8, 'Wood')
    m.bloc(x0, x1, y - .9, y, z0, z1, 'WoodPlanks')


# ------------------------------------------------------------------ les massifs plantés
FLEURS, MASSIF_H = ('F26D85', 'F2C23A', 'FFF3DA', 'E8803C'), 2.6      # leur hauteur : la poitrine de quelqu'un debout


def massifs(m):
    """De la terre tenue par un mur de pierre, assez haute pour s'abriter derrière ; on saute dessus d'un bond. Leurs arbres sont des accessoires."""
    h, e = MASSIF_H, 1.2
    for k, (x0, x1, z0, z1) in enumerate(MASSIFS):
        g = np.random.default_rng(60 + k); boite(m, x0, x1, -.3, h - .5, z0, z1, 'Pierre', PAREMENT, .16, sans='yY', pas=5.); m.bloc(x0 - .1, x1 + .1, 0, h, z0 - .1, z1 + .1, 'Slate')
        for q, f in (((x0 - .2, x1 + .2, z0 - .2, z0 + e), 'x'), ((x0 - .2, x1 + .2, z1 - e, z1 + .2), 'x'), ((x0 - .2, x0 + e, z0 + e, z1 - e), 'z'), ((x1 - e, x1 + .2, z0 + e, z1 - e), 'z')):
            u0, u1 = q[:2] if f == 'x' else q[2:]; n = max(1, round((u1 - u0) / 4.4)); d = (u1 - u0) / n; [boite(m, *((u0 + i * d + .02, u0 + (i + 1) * d - .02) if f == 'x' else q[:2]), h - .55, h, *(q[2:] if f == 'x' else (u0 + i * d + .02, u0 + (i + 1) * d - .02)), 'Taille', eclaircir(COPING, .97 + .04 * (i % 2)), .13, fil=f) for i in range(n)]
        n, l = max(3, round((x1 - x0) / 3)), 3; X_, Z_ = np.meshgrid(np.linspace(x0 + e - .15, x1 - e + .15, n + 1), np.linspace(z0 + e - .15, z1 - e + .15, l + 1), indexing='ij'); H = h - .22 + .4 * np.sin(np.linspace(0, pi, n + 1))[:, None] * np.sin(np.linspace(0, pi, l + 1)); v = .5 + .5 * np.sin(X_ * .7 + k); a_plat(m, np.stack([X_, H, Z_], -1), 'Herbe', coul('8DB653') * (1 - v[..., None]) + coul('B4CC6C') * v[..., None])
        for i in range(round((x1 - x0) / 2.6)): x, z = x0 + 1.9 + 2.6 * i + g.uniform(-.4, .4), g.uniform(z0 + 1.7, z1 - 1.7); touffe(m, x, h - .1, z, g.uniform(.7, 1.05), VERTS[i % 4], 7, 1.1, i + 9 * k); [bille(m, x + g.uniform(-.9, .9), h + g.uniform(.35, .8), z + g.uniform(-.7, .7), .17, 'Lisse', FLEURS[(i + k) % 4], 5, 3) for _ in range(3)]
    # le massif rond, dans l'axe du perron : des couronnes de fleurs
    x, z, r = ROND
    with m.repere((x, HAUT, z)):
        tourner(m, [(r, 0), (r - .1, h - .55), (r + .25, h - .5), (r + .25, h - .08), (r + .15, h), (r - .9, h), (r - .9, h - .3)], 'Taille', n=26, lisse=30, teintes=[PIERRE, COPING, COPING, COPING, COPING, 'D9C7A6']); tourner(m, [(r - .9, h - .3), (r * .5, h + .05), (0, h + .25)], 'Herbe', 'A5C562', 18, lisse=60); m.cylindre(0, 0, r + .1, 0, h, 'Slate')
        for q, n, t, k in ((.62, 15, 'F2C23A', 0), (.42, 10, 'F26D85', 1), (.2, 5, 'FFF3DA', 2)):
            for i in range(n): a = 2 * pi * (i + .5 * (k % 2)) / n; u, w = r * q * cos(a), r * q * sin(a); touffe(m, u, h - .1 + .1 * k, w, .55, VERTS[(i + k) % 4], 5, .7 + .15 * k, i + 20 * k); bille(m, u, h + .62 + .25 * k, w, .26, 'Lisse', t, 6, 4)


# ------------------------------------------------------------------ la ville haute
STATUE = (0., 129.6)
def statue(m, s):
    """Le Boulon : un boulon de laiton haut de trois hommes, qui a donné son nom au port. Il coupe la vue en haut du grand escalier."""
    with m.repere((STATUE[0], HAUT, STATUE[1])):
        tourner(m, [(4.4, 0), (4.4, .42), (4.2, .5), (3.5, .5)], 'Taille', COPING, 28); tourner(m, [(3.5, .5), (3.4, 1.0), (3.1, 1.15), (3.0, 3.0), (3.4, 3.3), (3.4, 3.8), (3.2, 3.95), (0, 3.95)], 'Taille', PIERRE, 28)
        for k in range(4):
            with m.repere(ry=90 * k), bien_rond(m, 0, 2.05, 2.92): medaillon(m, 0, 0, 0, .74, s)
        r6 = lambda r: [(r * cos(a), r * sin(a)) for a in np.radians(np.arange(0, 360, 60))]
        for y0, y1, r, t in ((3.95, 5.9, 2.7, LAITON), (8.4, 10.1, 2.55, LAITON2)):
            with m.repere((0, y1, 0), rx=90): prisme(m, r6(r), y1 - y0, 0, 'Metal', t, .22, dos=y0 > 5)
        tourner(m, [(1.5, 5.8), (1.5, 6.4)], 'Metal', LAITON, 18); y = np.arange(6.4, 14.2, .52); filet = [p for v in y for p in ((1.32, v), (1.62, v + .26))]; tourner(m, filet + [(1.32, 14.45), (1.2, 14.75), (0, 14.8)], 'Metal', LAITON, 16, lisse=20)
        m.cylindre(0, 0, 4.3, 0, .5, 'Slate'); m.cylindre(0, 0, 3.2, .5, 3.95, 'Slate'); m.cylindre(0, 0, 2.4, 3.95, 14.6, 'Metal')


def ecrou(m, R, trou, e):
    """Un écrou couché, son dessous à y = 0 : six pans, les deux faces coupées en cône comme un vrai, et son filetage."""
    a, k = R * cos(pi / 6), 9; t = np.linspace(-pi / 6, pi / 6, k); q = a / np.cos(t); pli = (q - a) * .577; j = np.arange(k - 1); T = np.r_[np.stack([j, j + 1, j + k + 1], 1), np.stack([j, j + k + 1, j + k], 1)]
    for i in range(6):
        c = pi / 6 + pi / 3 * i; C, S = np.cos(c + t), np.sin(c + t); pt = lambda r, y: np.stack([r * C, y + 0 * C, r * S], 1); face = lambda A, B, N, teinte: m.ajouter('Metal', np.r_[A, B], np.tile(N, (2, 1)), T, teinte=teinte); plat = lambda *n: np.tile(n, (k, 1))
        face(pt(q, pli), pt(q, e - pli), plat(cos(c), 0, sin(c)), LAITON)
        for y, sg, teinte in ((e, 1, LAITON), (0, -1, LAITON2)): face(pt(a, y), pt(q, y - sg * pli), np.stack([.5 * C, sg * .866 + 0 * C, .5 * S], 1), eclaircir(teinte, 1.12)); face(pt(trou + .35, y), pt(a, y), plat(0, sg, 0), teinte)
        for d, l, o in ((a, R, c), (trou + 1.2, trou * .54, c - pi / 6)): n = np.array([cos(o), 0, sin(o)]); m.bloc_libre(n * (trou + d) / 2 + Y * e / 2, (d - trou, e, l), np.stack([n, Y, (-sin(o), 0, cos(o))], 1), 'Metal')      # ses six pans, puis les six coins du trou
    pas = (e - .7) / 4; tourner(m, [(trou + .35, e), *(p for i in range(4) for p in ((trou, e - .35 - pas * i), (trou + .28, e - .35 - pas * (i + .5)))), (trou, .35), (trou + .35, 0)], 'Metal', LAITON2, 36, lisse=20)


def kiosque(m, s):
    """Le kiosque de la place : l'écrou du Boulon d'à côté, posé sur six colonnes de fonte. Ouvert de partout ; le drapeau de la zone monte au milieu."""
    fonte, B, P = s['volets'], H_KIOSQUE, PLAFOND; C = [np.array([8.95 * cos(pi / 3 * i), 0, 8.95 * sin(pi / 3 * i)]) for i in range(7)]
    with m.repere((PLACE[0], HAUT, PLACE[1])):
        for a, b in zip(C, C[1:]):
            c, d = (a[0], a[2]), unite(b - a); tourner(m, [(.95, B), (.95, B + .5), (.82, B + .64), (.6, B + .64)], 'Taille', COPING, 12, c=c)
            tourner(m, [(.62, B + .64), (.62, B + 1.5), (.48, B + 1.66), (.42, B + 1.7), (.36, P - 2.2), (.5, P - 2.05), (.5, P - 1.85), (.38, P - 1.7), (.42, P - 1.2), (.78, P - .5), (.78, P + .45)], 'Metal', n=12, c=c, teintes=[fonte] * 4 + [LAITON] * 3 + [fonte] * 3)
            m.cylindre(*c, .92, B, B + .62); m.cylindre(*c, .5, B + .62, P); poutre(m, a + Y * (P - .37), b + Y * (P - .37), .6, .74, 'Metal', fonte, .1, col='Metal')
            for o, sg in ((a, 1), (b, -1)): tuyau(m, [o + d * sg * (.3 + 2.5 * (1 - cos(v))) + Y * (P - 3.3 + 2.6 * sin(v)) for v in np.linspace(0, pi / 2, 7)], .15, 'Metal', fonte, 6, bouts=False)      # les consoles
        with m.repere((0, P, 0)): ecrou(m, 10.3, 5., 2.3)


# ------------------------------------------------------------------ catalogue : tailles en studs
def grand_bac(m, l=15., p=6.4, h=2.5, palmes=((-3.6, 15.5, 1.8), (3.9, 18.5, -2.2))):
    """Long bac de pierre planté : on s'abrite derrière, on tire par-dessus."""
    boite(m, -l / 2, l / 2, 0, h - .5, -p / 2, p / 2, 'Pierre', 'F0E1C4', .16, sans='yY'); e = .8
    for q, f in (((-l / 2 - .2, l / 2 + .2, -p / 2 - .2, -p / 2 + e), 'x'), ((-l / 2 - .2, l / 2 + .2, p / 2 - e, p / 2 + .2), 'x'), ((-l / 2 - .2, -l / 2 + e, -p / 2 + e, p / 2 - e), 'z'), ((l / 2 - e, l / 2 + .2, -p / 2 + e, p / 2 - e), 'z')): boite(m, *q[:2], h - .55, h, *q[2:], 'Taille', COPING, .14, fil=f, pas=4.)
    m.grille('Terre', (-l / 2 + e, h - .3, -p / 2 + e), X * (l - 2 * e), Z * (p - 2 * e), 4, 2, Y, teinte='A97B50'); m.bloc(-l / 2 - .1, l / 2 + .1, 0, h, -p / 2 - .1, p / 2 + .1, 'Slate')
    for i, (x, haut, penche) in enumerate(palmes):
        with m.repere((x, h - .4, 0), ry=0 if penche > 0 else 180): palmier(m, haut, abs(penche), 11 + i, False)
    g = np.random.default_rng(3); [touffe(m, x, h - .3, z, r, VERTS[i % 4], 8, 1., i) for i, (x, z, r) in enumerate(((-6.0, .9, 1.2), (-1.4, -1., 1.3), (.6, 1., 1.1), (6.0, -.8, 1.3), (-3.4, 1.3, 1.)))]; [boule(m, g.uniform(-6.4, 6.4), h + g.uniform(.2, .7), g.uniform(-1.6, 1.6), .22, 'Lisse', ('F26D85', 'F2C23A', 'FFF3DA')[i % 3], 5, 3, 1., -40) for i in range(12)]


CATALOGUE.update(GrandBac=grand_bac, GrandBac2=lambda m: grand_bac(m, palmes=((0., 17.5, 2.),)), BarqueAFlot=lambda m: barque(m, 'E8A33C', 'FFF3DA', False), BarqueAFlot2=lambda m: barque(m, '2F72B8', 'F6EBD2', False))


# ------------------------------------------------------------------ assemblage
def reperes(s):
    """Ce qui change de couleur d'un camp à l'autre."""
    def fait(nom, f): m = Modele(nom + s['nom']); f(m, s); return m
    return [fait('Cabanons', pecheurs_plage), fait('Feu', feu), fait('Statue', statue), fait('Kiosque', kiosque)]


def communs():
    """Les mêmes pour les deux moitiés."""
    def fait(nom, f): m = Modele(nom); f(m); return m
    return [fait('Carcasse', carcasse), fait('Ponton', ponton), fait('Massifs', massifs)]
