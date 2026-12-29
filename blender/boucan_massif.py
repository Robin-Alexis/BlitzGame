"""Le massif de la cascade : un plateau de roche au-dessus du lagon, adossé à un piton qui ferme l'île. L'eau tombe du piton sur le plateau, puis
du plateau dans le lagon. Derrière la grande chute, un abri ; au fond de l'abri, un passage monte sous la rivière jusqu'au plateau. On y arrive
aussi par la pente d'herbe au sud, et par le pont suspendu qui part de la corniche du volcan."""
from carte_roche import *
from boucan_terrain import *

BORD, NORD, SUD = 128., 17., 91.              # le plateau : son bord à l'ouest, au nord, au sud
EST = 200.                                    # où le piton plonge dans la mer
COIN = 7.                                     # rayon des deux coins du plateau, au-dessus du lagon
ABRI = (137.5, 45., 79., 8.6)                 # l'abri derrière la chute : son fond en x, d'où à où en z, le haut de sa voûte
SEUIL = MER + 1.                              # le sol de l'abri : juste au-dessus de l'eau
MONTE = (143.4, 4.1, 73., 35.)                # le passage qui monte : x, demi-largeur, z en bas, z en haut
HAUTE = (160.5, 62., 5.)                      # la chute du haut : x, z, demi-largeur
PIERRE_CLAIRE, PIERRE_SOMBRE = 'B7A48E', '8B7B6E'


def sol_passage(z): return SEUIL + (PLATEAU - SEUIL) * np.clip((MONTE[2] - z) / (MONTE[2] - MONTE[3]), 0, 1)


def roche_massif(x, y, z):
    n, p = bruit3(x, y, z, 17, 101), bruit3(x, y, z, 7, 103); k = np.interp(y, (12, 17), (1., .35)); u, v = BORD + COIN - x, np.maximum(NORD - z, z - SUD) + COIN; d = np.where((u > 0) & (v > 0), np.hypot(u, v), np.maximum(u, v)) - COIN + np.interp(y, (-8, 0, 9, 14, 18), (-2.2, -.9, .9, .7, 0)) + k * (.45 * np.sin(y * .8 + 2.4 * n) - 1.5 * n - .7 * p); d = dans(d, y - PLATEAU, 1.2)      # les parois sont accidentées, le dessus reste plat
    # le piton
    cime = 41 + 9 * n + 3 * p - .012 * (z - 55) ** 2 + 10 * np.exp(-((z - 34) / 13) ** 2) - 9 * np.exp(-((z - HAUTE[1]) / 6.5) ** 2); face = HAUTE[0] + 1.5 + .012 * (z - 60) ** 2 * .6 + 2.6 * n + 1.1 * p - .10 * (y - PLATEAU) * -1; d = plus(d, np.maximum(np.maximum(face - x, (y - cime) * .75), np.maximum(NORD - 1.5 - z, z - SUD - 3) + 1.4 * n), 2.); d = dans(d, x - EST - 4.5 * n - 1.6 * p + .17 * np.maximum(y - 2, 0) - 1.6 * np.sin(y * .36 + 2 * n), 3.)
    d = sauf(d, np.maximum(np.maximum(np.abs(z - HAUTE[1]) - HAUTE[2] - .6 * p, x - HAUTE[0] - 6.5 - .1 * (y - PLATEAU)), PLATEAU - y - .3), 1.2)          # la niche de la chute du haut
    d = sauf(d, np.maximum(np.maximum(np.abs(z - CHUTE[1] - .8 * n) - CHUTE[2] + 1.2, PLATEAU - .7 - y), x - HAUTE[0] - 3), .6)                             # le lit du ruisseau
    fond, z0, z1, h = ABRI; q = [np.maximum(a, 0) for a in (x - fond + 3.5 - .7 * p, np.maximum(z0 - z, z - z1) + 3.5 + .8 * n, y - h + 3.5 - .6 * n)]; d = sauf(d, np.maximum(np.sqrt(sum(a * a for a in q)) - 3.5, SEUIL - .15 - y), 1.)     # l'abri
    v = x - MONTE[0]; s = sol_passage(z); return sauf(d, np.maximum(voute(v + .3 * p, y, s, MONTE[1], 8.6), np.maximum(z - MONTE[2] - 2.5, MONTE[3] - 1.6 - z)), .5)


def teinte_massif(P, N):
    x, y, z = P.T; n, p = bruit3(x, y, z, 13, 111), bruit3(x, y * 2, z, 5, 113); t = np.clip(.55 + .5 * n + .3 * p, 0, 1)[:, None]; c = coul(PIERRE_SOMBRE) * (1 - t) + coul(PIERRE_CLAIRE) * t; mouille = (doux((MER + 2.4 - y) / 2) * .4 + .3 * np.exp(-((z - CHUTE[1]) / 11) ** 2) * (x < 140))[:, None]; mousse = (.75 * doux((N[:, 1] - .25 + .35 * n) / .45) * np.where((x > BORD + 2) & (y < PLATEAU - 1.5), .22, 1))[:, None]; c = c * (1 - mouille); return c * (1 - mousse) + coul('7FAE48') * (.95 + .15 * p[:, None]) * mousse


def teinte_plateau(P, N): return SOL.teinte(P[:, 0], P[:, 2], N[:, 1])      # la même herbe que la pente


# ------------------------------------------------------------------ l'eau qui tombe
def chute(m, x, z, l, y0, y1, avance, graine=0):
    """Un rideau d'eau qui saute du bord et tombe : trois nappes ondulées, l'une devant l'autre. x, z : le bord ; il tombe vers l'ouest."""
    g = np.random.default_rng(graine); h = y0 - y1
    for k, (part, a) in enumerate(((1., 0.), (.62, .55), (.34, 1.05))):
        w = np.linspace(-1, 1, 13); t = np.linspace(0, 1, 15); o = .28 * np.sin(w * 9 + graine + 2 * k) + .2 * np.sin(w * 21 + k); dec = g.uniform(-.25, .25) * l * (k > 0); T_, W_ = np.meshgrid(t, w, indexing='ij'); X_ = x + 3.2 * (T_ < .001) - avance * (1 - (1 - np.clip(T_ * 3.2, 0, 1)) ** 2) - a - o[None] * T_ - 1.1 * T_; V = np.stack([X_, y0 + .12 - h * T_ ** 1.35, z + dec + W_ * l * part * (1 + .10 * T_)], -1); V[0, :, 1] = y0 + .12
        nappe(m, V, 'Cascade', np.broadcast_to((coul('FFFFFF') * (.92 + .06 * k)), V.shape), uv=np.stack([W_ * l * part + k * 3.7, h * T_ ** 1.35 + k * 5.1], -1) / TUILE['Cascade'], envers=np.cross(V[5, 6] - V[4, 6], V[4, 7] - V[4, 6])[0] > 0)
        if k == 0: nappe(m, V[:, ::-1] + (.08, 0, 0), 'Cascade', np.broadcast_to(coul('CFEAF2') * .85, V.shape), uv=np.stack([W_ * l, h * T_ ** 1.35], -1) / TUILE['Cascade'], envers=np.cross(V[5, 6] - V[4, 6], V[4, 7] - V[4, 6])[0] > 0)      # vu de l'abri


def ecume(m, x, z, rx, rz, y, graine=0, n=3):
    """Ronds d'écume au pied d'une chute."""
    g = np.random.default_rng(graine); a = np.linspace(0, 2 * pi, 29)
    for k in range(n): f = 1 - .27 * k; b = f * (1 + .09 * np.sin(a * 5 + graine + k) + .06 * np.sin(a * 11 + 2 * k)); c = f * .8 * (1 + .1 * np.sin(a * 6 + 1.7 * k)); V = np.stack([np.stack([x + rx * q * np.cos(a), np.full_like(a, y + .035 * k), z + rz * q * np.sin(a)], -1) for q in (b, c)]); nappe(m, V, 'Cascade', coul('F4FCFF'), envers=np.cross(V[1, 0] - V[0, 0], V[0, 1] - V[0, 0])[1] < 0)


def ruisseau(m):
    """Le filet d'eau du plateau, de la chute du haut à la grande."""
    w = np.linspace(-1, 1, 7); X_ = np.linspace(HAUTE[0] + 1.5, BORD + 1.2, 15); l = np.interp(X_, (BORD, 140, 150, 162), (CHUTE[2] - .6, 5.4, 5.8, 5.4)); V = np.stack([np.broadcast_to(X_[:, None], (15, 7)), np.full((15, 7), PLATEAU - .22), CHUTE[1] + w[None] * l[:, None]], -1); nappe(m, V, 'Cascade', coul('CDEFF6'), uv=np.stack([V[..., 2], V[..., 0]], -1) / TUILE['Cascade'], envers=np.cross(V[1, 0] - V[0, 0], V[0, 1] - V[0, 0])[1] < 0)


# ------------------------------------------------------------------ volumes
def volumes_massif(m):
    x, l, zb, zh = MONTE; fond, z0, z1, h = ABRI; P = PLATEAU; bas = -8.; col = 'Rock'; b = lambda *q: m.bloc(*q, col)
    zt = zb - (zb - zh) * (P - 9.4 - SEUIL) / (P - SEUIL)                       # là où le passage débouche à ciel ouvert
    b(BORD - .6, fond, h, P, z0 - 1, z1 + 1); b(fond, x - l, bas, P, z0 - 1, zb - 7.)      # le devant : la voûte de l'abri, son fond
    q = COIN * .66; e = BORD - .6 + q; b(e, x - l, bas, P, NORD, z0 - .6); b(BORD - .6, e + .1, bas, P, NORD + q, z0 - .6); b(e, x - l, bas, P, z1 + .6, SUD); b(BORD - .6, e + .1, bas, P, z1 + .6, SUD - q); [m.bloc_libre((e, (bas + P) / 2, z), (q * 2 ** .5, P - bas, q * 2 ** .5), tourne(45), col) for z in (NORD + q, SUD - q)]      # ses deux bouts, aux coins coupés
    b(x + l, HAUTE[0] + 3, bas, P, NORD, SUD); b(x - l - .1, x + l + .1, bas, P, NORD, zh - 1.6); b(x - l - .1, x + l + .1, bas, P, zb + 2.6, SUD); b(x - l - .1, x + l + .1, P - 2.4, P, zt, zb + 3)                       # autour et au-dessus du passage
    b(BORD - 3.4, fond, bas, SEUIL, z0 - 3, z1 + 3); b(fond - .1, x + l, bas, SEUIL, zb - 7.2, zb + 2.7); m.rampe(x - l, x + l, SEUIL, P, zh, zb, 'z', col); b(x - l, x + l, P - 2, P, zh - 1.7, zh)
    for u, w, y in ((NORD - 1, 30, 48), (30, 44, 52), (44, 56, 42), (68, 82, 36), (82, SUD + 2, 28)): b(HAUTE[0] + 2 + .007 * ((u + w) / 2 - 60) ** 2, EST - 12, P - 1, y, u, w)
    b(HAUTE[0] + 7, EST - 12, P - 1, 34, 56, 68); b(HAUTE[0] + 2.9, HAUTE[0] + 13, bas, P, NORD, SUD); b(HAUTE[0] + 12.9, EST - 6, bas, P - .9, NORD - 1, SUD + 2)      # le piton, et son pied
    for z in (z0 - .6, z1 + .6): m.bloc_libre((fond, (bas + P) / 2, z), (2.8, P - bas, 2.8), tourne(45), col)      # les coins de l'abri sont ronds


def massif():
    v = Modele('Massif'); volumes_massif(v); tete = lambda y: doux((y - np.where(y > PLATEAU - 1.5, PLATEAU + 4., 10.)) / 2.); libre = lambda x, y, z: 9. * np.maximum(doux((y - PLATEAU - 7.) / 6.), doux((x - EST + 13.) / 6.) * doux((np.minimum(z - NORD, SUD - z) - 1.) / 5.))      # en haut et côté mer, personne ne la touche
    forme = serrer(roche_massif, v.col, lambda x, y, z: .45 + .9 * tete(y) + libre(x, y, z) - .6 * (y > PLATEAU) * (1 - tete(y)), lambda x, y, z: .7 + .6 * tete(y) + libre(x, y, z) - 1.1 * rebord(y, PLATEAU, SEUIL)); r = []
    for i, (a, b) in enumerate(((0, 60), (60, 120))):
        m = Modele(f'Massif{i + 1}'); sculpter(m, forme, (119, 214, -7.5, 62, 11, 99), (1.65, 1.8), teinte_massif, False, .55, dessus=('Terre', teinte_plateau, lambda c: np.where(c[:, 1] > PLATEAU - 1.4, .86, 9.)), garder=lambda c, n, a=a, b=b: (c[:, 2] >= a) & (c[:, 2] < b))
        if i == 0: m.col += v.col
        else: chute(m, BORD + 1.6, CHUTE[1], CHUTE[2] - 1., PLATEAU - .25, MER - .3, 3.6, 1); chute(m, HAUTE[0] + 6.6, HAUTE[1], HAUTE[2] - .8, 37., PLATEAU - .4, 3.4, 4); ruisseau(m); ecume(m, BORD - 4.5, CHUTE[1], 5.2, 10., MER + .06, 2); ecume(m, HAUTE[0] + 1.2, HAUTE[1], 2.6, 4.4, PLATEAU - .18, 5, 2)
        r.append(m)
    return r
