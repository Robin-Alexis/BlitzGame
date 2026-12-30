"""Les sols de Port-Boulon et ce qui les tient : la cale sèche et ses gradins, les quais, la ville haute sur ses murs à arcades, les escaliers et
les rampes, la plage, le môle, la cale de lancement. Mesures du plan, moitié sud ; les lieux viennent de port_plan.

Un sol plat est un pavage : on découpe un rectangle en cases, et une fonction dit la pierre de chacune. Il n'y a donc jamais deux sols l'un sur
l'autre au même niveau : ils scintilleraient. Les volumes, eux, sont de grands blocs."""
from carte_stand import *
from fort_outils import balayer, brins, doux
from port_plan import *

DALLE2, PAVE, PAVE2, BORD, BORD2 = 'F3E6CB', 'E9DBC2', 'D3C5AC', 'E8D9B8', 'EBDDBD'      # ville haute et allées : pierre blonde ; pierres de bord
QUAI, QUAI2, RUE, PECHE, PECHE2, ARDOISE, ARDOISE2 = 'D9D8D2', 'CDCDC8', 'D2CFC8', 'F0CFA9', 'E6C39C', 'CDD4D6', 'C2CACD'   # granit du quai, rue du port, terre cuite du port de pêche, granit bleu du chantier
PAREMENT, TABLEAU, COPING = 'EFDFC1', 'D9C7A6', 'F1E3C6'      # murs de soutènement, dedans des arches, leur couronnement
SABLE, HERBE, JAUNE_SOL, RAIL = 'F6E2B4', '9CC060', 'F0BE3C', '8A7A6E'
ALCOVE = 7.                                   # profondeur des abris sous les arches
VOIE = (43.35, 43.67, 44.33, 44.65)           # les deux rails de la grue
dans = lambda x, z, r, e=0.: r[0] - e < x < r[1] + e and r[2] - e < z < r[3] + e


# ------------------------------------------------------------------ pavages
def nuance(x, z):
    """De grandes taches à peine plus claires ou plus sombres : sans elles, une place de cent mètres a l'air d'une feuille de papier."""
    return 1 + .035 * np.sin(x * .11 + 1.3 * np.sin(z * .07)) + .03 * np.sin(z * .13 + 1.1 * np.sin(x * .05 + 2))


def decoupe(a, b, lignes, pas):
    L = sorted({a, b, *(float(v) for v in lignes if a + .02 < v < b - .02)}); return np.concatenate([tranches(p, q, pas)[:-1] for p, q in zip(L, L[1:])] + [[b]])


def pavage(m, x0, x1, z0, z1, y, quoi, xs=(), zs=(), pas=6.):
    """Sol plat. quoi(x, z) : (matière, teinte) de la case dont c'est le milieu, ou None pour un trou."""
    X_, Z_ = decoupe(x0, x1, xs, pas), decoupe(z0, z1, zs, pas); sortes = {}
    for i in range(len(X_) - 1):
        for j in range(len(Z_) - 1):
            q = quoi((X_[i] + X_[i + 1]) / 2, (Z_[j] + Z_[j + 1]) / 2)
            if q: sortes.setdefault(q, []).append((i, j))
    for (mat, teinte), L in sortes.items():
        c = np.array(L); S, inv = np.unique(np.stack([c, c + (1, 0), c + (1, 1), c + (0, 1)], 1).reshape(-1, 2), axis=0, return_inverse=True); V = np.stack([X_[S[:, 0]], np.full(len(S), y), Z_[S[:, 1]]], 1); f = inv.reshape(-1, 4)
        m.ajouter(mat, V, np.tile(Y, (len(V), 1)), np.r_[f[:, [0, 1, 2]], f[:, [0, 2, 3]]], teinte=coul(teinte) * nuance(V[:, 0], V[:, 2])[:, None])


def a_plat(m, V, mat, teinte):
    """Sol en maille quelconque, V[i, j] : ses points. L'image est posée vue du ciel."""
    nappe(m, V, mat, teinte, V[..., [0, 2]] / TUILE[mat], envers=np.cross(V[1, 0] - V[0, 0], V[0, 1] - V[0, 0])[1] < 0)


def pente(m, o, du, dv, mat, teintes, pas_v=7.):
    """Sol en pente, en bandes de deux teintes : du est le sens de la montée."""
    n = max(2, round(np.linalg.norm(du) / 1.6)); k = max(1, round(np.linalg.norm(dv) / pas_v)); o, du, dv = (np.asarray(q, float) for q in (o, du, dv)); haut = unite(np.cross(du, dv)); haut = haut if haut[1] > 0 else -haut
    m.grille(mat, o - haut * .15, du, dv, 1, 1, haut, teinte=eclaircir(teintes[1], .7))      # dessous, contre les fentes d'un cheveu entre deux bandes
    for i in range(n): m.grille(mat, o + du * i / n, du / n, dv, 1, k, haut, teinte=teintes[i % 2])


def nez(m, x0, x1, y, z, larg, mat='Taille', teinte=BORD2, l=7., avance=.22, h=.7):
    """Rang de gros blocs au bord d'un gradin ou d'un quai, face au nord."""
    n = max(1, round((x1 - x0) / l)); d = (x1 - x0) / n; f = eclaircir(teinte, .7); m.grille(mat, (x0 - .3, y - .16, z - avance + .1), X * (x1 - x0 + .6), Z * (larg + avance + .2), n, 1, Y, teinte=f)   # le fond des joints, jusque sous les pavés voisins
    m.grille(mat, (x0, y - .17, z + larg), X * (x1 - x0), Y * .17, n, 1, -Z, teinte=f); [m.grille(mat, (x, y - .17, z - avance), Z * (larg + avance), Y * .17, 1, 1, s, teinte=f) for x, s in ((x0, X), (x1, -X))]   # et leurs bords : de biais, on verrait sous ces pavés
    for i in range(n): boite(m, x0 + i * d + .02, x0 + (i + 1) * d - .02, y - h, y, z - avance, z + larg, mat, eclaircir(teinte, .94 + .06 * ((i * 3) % 4) / 3), .12, sans='yZ')


def muret(m, axe, w0, w1, L, y0, mat='Pierre', teinte=PAREMENT, chapeau=COPING, col='Slate'):
    """Mur plein dont le haut suit la ligne L, points (u, y) : bord d'escalier, de rampe ou de talus. Ses volumes suivent aussi."""
    P = [(L[0][0], y0), (L[-1][0], y0), *L[::-1]]
    with m.repere(ry=0 if axe == 'x' else -90): prisme(m, P, *((w0, w1) if axe == 'x' else (-w1, -w0)), mat, teinte, .1, dos=True)
    q = lambda u, y: (u, y, (w0 + w1) / 2) if axe == 'x' else ((w0 + w1) / 2, y, u); v = lambda a, b, *y: (a, b, *y, w0, w1) if axe == 'x' else (w0, w1, *y, a, b)
    for (a, h), (b, k) in zip(L, L[1:]):
        n = max(1, round(hypot(b - a, k - h) / 4.5))
        for i in range(n): c, d = i / n, (i + 1) / n; poutre(m, q(a + (b - a) * c + .02, h + (k - h) * c + .12), q(a + (b - a) * d - .02, h + (k - h) * d + .12), w1 - w0 + .36, .42, 'Taille', eclaircir(chapeau, 1 + .03 * (i % 2)), .1)
        if min(h, k) - y0 > .05: m.bloc(*v(a, b, y0, min(h, k)), col)
        if abs(h - k) > .05: m.rampe(*v(a, b, min(h, k), max(h, k)), axe.upper() if k > h else axe, col)


# ------------------------------------------------------------------ les dessins de pavés
CADRE_ROSE = (ROSE[0] - ROSE[2], ROSE[0] + ROSE[2], ROSE[1] - ROSE[2], ROSE[1] + ROSE[2])
TAPIS_X, TAPIS_Z = (15.2, 44.6, 74., 103.4), (58.6, 83.4, 108.)      # bandes de pierre claire, à l'est comme à l'ouest ; l'allée du grand escalier passe entre les deux premières
B2 = .7                                       # leur demi-largeur
SOUS = .3                                     # les pavés passent un peu sous le pied des murs, dont l'arête est arrondie
rentre = lambda q: (q[0] + SOUS, q[1] - SOUS, q[2] + SOUS, q[3] - SOUS)
PONT_HANGAR = tuple(PLACES['Hangar'][2] + z for z in PORTE_PONT)      # du palier de la rampe est à l'étage du hangar, en z
CREUX = tuple(rentre(q) for q in (*BATIS, BELVEDERE, PROMENADE))      # pas de pavés là : ces lieux ont leur propre sol
PIED_OUEST, PIED_EST = (RAMPE_OUEST[0] + SOUS, RAMPE_OUEST[1], RAMPE_OUEST[2], RAMPE_OUEST[4] - SOUS), (RAMPE_EST[0], RAMPE_EST[1] - SOUS, RAMPE_EST[2], RAMPE_EST[4] - SOUS)


def quai(x, z):
    a = abs(x)
    if any(dans(x, z, q) for q in (*SQUARES, *CREUX, CADRE_ROSE)): return None
    if a < CALE[0] and z < CALE[1] + 2.4: return None                                   # la cale et ses pierres de bord
    if a < CALE[0] + 2.4 and z < CALE[1] + 2.4: return 'Taille', (BORD2, BORD)[int(z // 4.7) % 2]
    if a < 102.4 and CALE[1] + 2.4 < z < CALE[1] + 3.: return 'Lisse', JAUNE_SOL
    if a < 100 and (VOIE[0] < z < VOIE[1] or VOIE[2] < z < VOIE[3]): return 'Metal', RAIL
    if a > 142 and z < (9 if a < 160 else 9.5) and (a < 160 or x < 0): return None                          # les deux tours ont leur propre sol ; à l'ouest, le bout du rempart d'en face
    if a > 105 and z < 56:                                                              # les esplanades du phare et de l'horloge
        if abs(z - 28) < B2 or abs(a - 137) < B2: return 'Taille', BORD
        return 'Paves', (PAVE, PAVE2)[int((z > 28) + (a > 137)) % 2]
    if any(abs(a - b) < B2 for b in TAPIS_X) or any(abs(z - b) < B2 for b in TAPIS_Z): return 'Taille', BORD
    if a < TAPIS_X[0]: return 'Dalles', DALLE2
    if z < TAPIS_Z[0]: return 'Granit', (QUAI, QUAI2)[int(sum(a > b for b in TAPIS_X)) % 2]
    return 'Paves', (PAVE, PAVE2)[(sum(a > b for b in TAPIS_X) + sum(z > b for b in TAPIS_Z)) % 2]


LIGNES_X = sorted({sg * v for sg in (-1, 1) for b in TAPIS_X for v in (b - B2, b + B2)} | {sg * v for sg in (-1, 1) for v in (CALE[0], CALE[0] + 2.4, 100, 102.4, 137 - B2, 137 + B2, 142, 160)} | {v for q in (*SQUARES, *CREUX, CADRE_ROSE) for v in q[:2]})
LIGNES_Z = sorted({v for b in TAPIS_Z for v in (b - B2, b + B2)} | {CALE[1] + 2.4, CALE[1] + 3., 28 - B2, 28 + B2, 9, 9.5, 56, *VOIE, *(4.7 * i for i in range(8)), *(v for q in (*SQUARES, *CREUX, CADRE_ROSE) for v in q[2:])})


def peche(x, z):
    """Port de pêche : la rue, le quai du bassin, le tour de la plage et du jardin."""
    if dans(x, z, BASSIN) and not dans(x, z, MOLE): return None
    if dans(x, z, PLAGE) or dans(x, z, rentre(PECHEURS)) or dans(x, z, rentre(ESTACADE)) or dans(x, z, PIED_OUEST) or dans(x, z, JARDIN) or x > VILLE[0] and z > TALUS[3]: return None
    if dans(x, z, MOLE, .1): return 'Granit', 'DDD2C0'
    if any(abs(x + b) < B2 for b in (101.4, 128.4)) or any(abs(z - b) < B2 for b in (154, 206.6, 245.6)): return 'Taille', BORD
    return ('Dalles', 'EFDDBB') if x < -128.4 else ('Paves', PECHE if x < -101.4 else PECHE2)


def chantier(x, z):
    """Chantier naval : dalles de granit, une voie peinte du hangar à la cale de lancement."""
    if dans(x, z, LANCEMENT) or dans(x, z, HANGAR_) or dans(x, z, PIED_EST) or dans(x, z, rentre(BOULODROME)) or x < VILLE[1] and z > TALUS[3]: return None
    if LANCEMENT[3] < z < HANGAR_[2] and any(abs(x - b) < .3 for b in (132.4, 147.6)): return 'Lisse', JAUNE_SOL
    if any(abs(z - b) < B2 for b in (149, 160.4, 208, 245.6)) or abs(x - 107.6) < B2: return 'Taille', BORD
    return ('Granit', (ARDOISE, ARDOISE2)[int(z > 160.4)]) if x > 107.6 and z < 208 else ('Paves', RUE)


def rue(x, z):
    if abs(z - 245.6) < B2 or abs(z - 229.) < B2: return 'Taille', BORD
    return ('Dalles', DALLE2) if abs(x) < 14 else ('Paves', RUE)


def ville_haute(x, z):
    """La ville haute : la place du Boulon (dessinée à part), une rue tout autour."""
    if dans(x, z, PLACE_BOULON) or any(dans(x, z, j) for j in JARDINS) or dans(x, z, (-70, -34, 128, 166)) or dans(x, z, (45, 63, 144, 164)): return None
    if z < 124 and TERRASSE[0] < x < TERRASSE[1]: return None
    if abs(x + 32.2) < B2 or abs(x - 42.6) < B2 or abs(z - 178.6) < B2 or abs(z - 126) < B2: return 'Taille', BORD
    return ('Dalles', DALLE2) if abs(x) < 14 or -32.2 < x < 42.6 else ('Paves', PAVE)


def terrasse(x, z):
    if dans(x, z, (*GRAND_ESCALIER[:2], GRAND_ESCALIER[4], GRAND_ESCALIER[5])): return None
    return ('Dalles', DALLE2) if abs(x) < 14 else ('Paves', PAVE2)


# ------------------------------------------------------------------ la cale sèche
def cale(m):
    """Au milieu du port, une cale sèche assez grande pour deux ferries : trois hauts gradins de chaque côté, une rampe à chaque bout."""
    cx, F, k_ = CALE[0], FOND, range(4); Yk = [F + 3.5 * i for i in range(5)]; Xk = [FOND_CALE + (cx - FOND_CALE) * i / 4 for i in range(5)]; Zk = GRADINS; gr = 'D9CDB6'
    pavage(m, -FOND_CALE, FOND_CALE, 0, Zk[0], F, lambda x, z: ('Granit', '9C968A') if 16.4 < z < 17.4 else ('Granit', ('BDB8AC', 'B4AFA2')[int((x + 60) // 12 + z // 9) % 2]), zs=(9, 16.4, 17.4), xs=[-60 + 12 * i for i in range(11)])
    m.bloc(-FOND_CALE - 2, FOND_CALE + 2, F - 1.5, F, 0, Zk[0] + 1, 'Concrete')
    for k in k_:   # la face de chaque gradin ; à ses bouts, un triangle le long de la rampe
        y0, y1, z = Yk[k], Yk[k + 1], Zk[k]; m.grille('Granit', (-Xk[k], y0, z), X * 2 * Xk[k], Y * 3.5, round(Xk[k] / 3), 2, -Z, teinte=gr)
        for sg in (-1, 1):
            P = [(sg * Xk[k], y0), (sg * Xk[k], y1), (sg * Xk[k + 1], y1)]; m.ajouter('Granit', [(x, y, z) for x, y in P], [-Z] * 3, [(0, 1, 2)], teinte=gr)
            pente(m, (sg * Xk[k], y0, 0), ((Xk[k + 1] - Xk[k]) * sg, 3.5, 0), Z * z, 'Granit', ('C6BEAE', 'B9B1A1'))
        nez(m, -Xk[k + 1], Xk[k + 1], y1, z, 2.4 if k == 3 else 1.2)
        if k < 3: pavage(m, -Xk[k + 1], Xk[k + 1], z + 1.2, Zk[k + 1], y1, lambda x, z: ('Dalles', 'DDD0B6')); m.bloc(-Xk[k + 1], Xk[k + 1], F - 1.5, y1, z, Zk[k + 1] + .5, 'Slate')
    [m.rampe(*sorted((sg * FOND_CALE, sg * cx)), F, 0, 0, CALE[1], 'X' if sg > 0 else 'x', 'Concrete') for sg in (-1, 1)]
    for a, b in ESCALIERS_CALE:
        escalier(m, a, b, PIED_CALE, TETE_CALE, F, 0, 'Z', 'Taille', 'E6D8B8', joues=('Granit', gr)); [rambarde(m, [(x, F, PIED_CALE), (x, 0, TETE_CALE)], GARDE, JAUNE, pas=4.4) for x in (a + .2, b - .2)]
    for x, z, r, g in ((-9, 13.4, 3., 1), (31, 7.5, 2.6, 2), (-38, 8, 3.2, 3), (52, 12.5, 2.4, 4), (-55, 13, 2.2, 6)): flaque(m, x, F + .03, z, r, g)
    for x in (5, 14, 23, 32): tin(m, x, 0, 3.0, 3.4, F, -7.05)
    [eperon(m, sg) for sg in (-1, 1)]


def eperon(m, sg):
    """La pointe de pierre qui partage la rampe en deux : d'en haut on domine toute la cale, d'en bas on s'abrite contre ses flancs."""
    (x0, w, c), cx, gr = EPERON, CALE[0], 'D9CDB6'; bas = lambda x: FOND * (1 - (abs(x) - FOND_CALE) / (cx - FOND_CALE)); p = lambda x, z, y=0.: (sg * x, y, z)
    L = [(x0, 0.), (x0, w - c), (x0 + c, w), (cx, w)]                                   # le bord, du bout vers le quai ; l'autre moitié fait l'autre flanc
    for (a, u), (b, v), n in zip(L, L[1:], ((-1, 0), (-1, 1), (0, 1))):
        k = max(1, round(hypot(b - a, v - u) / 3.6)); t = np.linspace(0, 1, k + 1); q = np.linspace(0, 1, 4); V = np.array([[p(a + (b - a) * i, u + (v - u) * i, bas(a + (b - a) * i) * (1 - j) - .5 * j) for j in q] for i in t]); N = unite((sg * n[0], 0, n[1])); r = np.cross(V[1, 0] - V[0, 0], V[0, 1] - V[0, 0]); nappe(m, V, 'Granit', gr, envers=r @ N < 0)
    a = x0 + c; n = 5; d = (cx - a) / n; m.grille('Taille', p(a, w - 1.3, -.16), X * sg * (cx - a), Z * 1.4, n, 1, Y, teinte=eclaircir(BORD2, .7)); [boite(m, *sorted((sg * (a + i * d + .02), sg * (a + (i + 1) * d - .02))), -.7, 0, w - 1.3, w + .22, 'Taille', eclaircir(BORD2, .95 + .05 * (i % 2)), .12, sans='y') for i in range(n)]
    poutre(m, p(x0 + .55, w - c - .3, -.34), p(x0 + c + .35, w - .55, -.34), 1.5, .7, 'Taille', BORD2, .1); boite(m, *sorted((sg * (x0 - .22), sg * (x0 + 1.3))), -.7, -.01, 0, w - c + .1, 'Taille', eclaircir(BORD2, .97), .12, sans='yz')
    pavage(m, *sorted((sg * a, sg * cx)), 0, w - 1.3, 0, lambda x, z: ('Dalles', DALLE2)); F = [(x0 + 1.2, 0), (a, 0), (a, w - 1.2), (x0 + 1.2, w - c - .3)]; m.ajouter('Dalles', [p(x, z, -.004) for x, z in F], [Y] * 4, [(0, 1, 2), (0, 2, 3)], teinte=DALLE2)
    parapet(m, 'x', *sorted((sg * (a + 1.6), sg * (cx - 7))), w - 1.1, w, 0, MURET, PAREMENT, mat='Pierre'); rambarde(m, [p(x0 + .5, 0), p(x0 + .5, w - c - .1), p(a + .2, w - .6), p(a + 1.6, w - .55)], GARDE, JAUNE, pas=2.6)
    m.bloc(*sorted((sg * a, sg * cx)), FOND, 0, 0, w, 'Slate'); m.bloc(*sorted((sg * x0, sg * a)), FOND, 0, 0, w - c, 'Slate'); k = c / 2 ** .5; m.bloc_libre(p(x0 + c / 2 + k / 2 / 2 ** .5, w - c / 2 - k / 2 / 2 ** .5, FOND / 2), (k, -FOND, 2 * k), tourne(sg * 45), 'Slate')   # le coin coupé


# ------------------------------------------------------------------ murs de soutènement
def muraille(m, s, axe, w, sens, u0, u1, y0, y1, arches=(), graine=0, bouts=(True, True), corniche=True):
    """Mur vu d'un seul côté : pierre, grandes arches, chaînes entre elles, corniche. arches : (milieu, largeur, hauteur, sorte) ; « porte » : un garage
    à bateau fermé ; « abri » : on y entre. Le volume est celui des ALCOVE premiers pas derrière la face."""
    A = sorted(arches); k = [u0, *((p[0] + p[1] / 2 + q[0] - q[1] / 2) / 2 for p, q in zip(A, A[1:])), u1]; T = [arche(u, l, h, y0, min(l / 2, h * .42)) for u, l, h, _ in A]; fond = ('Pierre', PAREMENT); g = np.random.default_rng(graine)
    for i, (a, b) in enumerate(zip(k, k[1:])):
        abri = bool(A) and A[i][3] == 'abri'; ep = ALCOVE if abri else .5; mur(m, axe, a, b, *sorted((w, w - sens * ep)), y0, y1, *((fond, None) if sens < 0 else (None, fond)), T[i:i + 1], tableau=('Pierre', TABLEAU), col=None, pas=5)
        if not A: continue
        t = T[i]
        with sur_mur(m, axe, w, sens) as f:
            encadrer(m, t, f, .95, .3, cle=True, graine=graine + i); u = f(t.u); l = t.l
            if abri: m.grille('Pierre', (u - l / 2, y0, -ep), X * l, Y * t.h, 3, 3, Z, teinte='C9B48E'); m.grille('Dalles', (u - l / 2, y0, -ep), X * l, Z * ep, 3, 3, Y, teinte='DDCDB0')
            else: porte_bois(m, t, f, (s['volets'], s['volets2'], s['porte'])[int(g.integers(3))], prof=.4, hublot=False); m.grille('Dalles', (u - l / 2, y0, -.5), X * l, Z * .5, 2, 1, Y, teinte='D9C7A6')
            if i % 2 == 0: lanterne(m, u + l / 2 + 1.7, y0 + 6.5, 0, 1.2)
    blocs_mur(m, axe, u0, u1, *sorted((w, w - sens * ALCOVE)), y0, y1, [t for t, q in zip(T, A) if q[3] == 'abri'], 'Slate')
    with sur_mur(m, axe, w, sens) as f:
        for u in ([u0 + .8] if bouts[0] else []) + (k[1:-1] if A else []) + ([u1 - .8] if bouts[1] else []): c = f(u); boite(m, c - .8, c + .8, y0, y1 - 1.5, -.1, .55, 'Pierre', eclaircir(PAREMENT, 1.03), .14, sans='yz'); boite(m, c - .95, c + .95, y1 - 1.6, y1 - .8, -.1, .8, 'Taille', PIERRE, .14, sans='z')
    if corniche: bande(m, axe, w, sens, u0, u1, y1 - .8, y1 + .04, .42, pas=5)


def bas_mur(m, axe, w, sens, u0, u1, y0, y1):
    """Mur bas, sans arche, que l'on franchit d'un saut ; de gros blocs en couronnent le bord."""
    f_ = ('Pierre', PAREMENT); mur(m, axe, u0, u1, *sorted((w, w - sens * .5)), y0, y1, *((f_, None) if sens < 0 else (None, f_)), col=None, pas=5)
    with sur_mur(m, axe, w, sens) as f:
        a, b = sorted((f(u0), f(u1))); n = max(1, round((b - a) / 5.6)); d = (b - a) / n; t = eclaircir(COPING, .7); m.grille('Taille', (a, y1 - .16, -1.8), X * (b - a), Z * 2, n, 1, Y, teinte=t); m.grille('Taille', (a, y1 - .17, -1.5), X * (b - a), Y * .17, n, 1, Z, teinte=t)   # le fond des joints
        [boite(m, a + i * d + .02, a + (i + 1) * d - .02, y1 - .7, y1 + .05, -1.5, .25, 'Taille', eclaircir(COPING, .97 + .04 * (i % 2)), .12, sans='yz') for i in range(n)]


def murs(m, s):
    """Tout ce qui porte la ville haute, et le mur du fond du port, de part et d'autre de la base."""
    (x0, x1, z0, z1), H = VILLE, HAUT; (a0, a1, za, _), (b0, b1, _, _) = AILES; t0, t1, tz, _ = TERRASSE; e0, e1, *_ = GRAND_ESCALIER
    muraille(m, s, 'x', za, -1, a0, a1, 0, H, [(-77.6, 8, 5.8, 'porte'), (-65.4, 8, 5.8, 'abri'), (-53.2, 8, 5.8, 'porte'), (-41, 8, 5.8, 'porte')], 1); muraille(m, s, 'x', za, -1, b0, b1, 0, H, [(46.4, 8, 5.8, 'porte'), (58, 8, 5.8, 'abri'), (69.6, 8, 5.8, 'porte')], 2)
    muraille(m, s, 'z', x1, 1, za, RAMPE_EST[3], 0, H, [(124, 8, 5.8, 'porte'), (137, 8, 5.8, 'abri'), (150, 8, 5.8, 'porte')], 3, bouts=(True, False))       # à l'est, face au chantier, puis le long de la rampe
    muraille(m, s, 'z', x0, -1, PECHEURS[3], RAMPE_OUEST[3], 0, H, (), 4, bouts=(True, False))                                                 # à l'ouest, le long de la rampe
    for p, q in ((t0, e0), (e1, t1)): bas_mur(m, 'x', tz, -1, p, q, 0, MI); bas_mur(m, 'x', z0, -1, p, q, MI, H)
    for w, sg in ((t0, -1), (t1, 1)): bas_mur(m, 'z', w, sg, tz, za, 0, MI); bas_mur(m, 'z', w, -sg, za, z0, MI, H)
    # le bout des rampes, au sud
    for (p, q, _, _, z), cote in ((RAMPE_EST, 1), (RAMPE_OUEST, -1)): muraille(m, s, 'x', z, 1, p, q, 0, H, (), 5, bouts=(cote < 0, cote > 0)); parapet(m, 'x', p, q, z - 1.1, z, H, MURET, PAREMENT, mat='Pierre')
    # les murs du fond : la colline commence derrière
    n = 7; l = (COTE - 80.) / n
    for sg in (-1, 1): muraille(m, s, 'x', SUD, -1, *sorted((sg * 80, sg * COTE)), 0, H, [(sg * (80 + l * (i + .5)), 7.6, 5.8, 'abri' if i % 3 == 1 else 'porte') for i in range(n)], 6 + sg); parapet(m, 'x', *sorted((sg * 80, sg * COTE)), SUD, SUD + 1.1, H, 1.2, PAREMENT, mat='Pierre', col=None, bouts='')
    # murets en haut des murs : on tire par-dessus ; une ouverture au milieu, pour le pont
    parapet(m, 'x', a0, a1 - 3, za, za + 1.1, H, MURET, PAREMENT, [PONT_OUEST], mat='Pierre'); parapet(m, 'x', b0 + 3, b1, za, za + 1.1, H, MURET, PAREMENT, [PONT_EST], mat='Pierre')
    parapet(m, 'z', za + 1.1, RAMPE_EST[3] - 8, x1 - 1.1, x1, H, MURET, PAREMENT, mat='Pierre'); parapet(m, 'z', PECHEURS[3], RAMPE_OUEST[3] - 8, x0, x0 + 1.1, H, MURET, PAREMENT, mat='Pierre')


# ------------------------------------------------------------------ escaliers, rampes, talus
def montees(m):
    """Tout ce qui monte à la ville haute : le grand escalier du quai, le perron et le talus côté base, les deux rampes."""
    H = HAUT; a, b, z0, z1, z2, z3 = GRAND_ESCALIER; t = 'EFDCB4'
    escalier(m, a, b, z0, z1, 0, MI, 'Z', 'Taille', t); escalier(m, a, b, z2, z3, MI, H, 'Z', 'Taille', t)
    for x in (a - 1.3, b): muret(m, 'z', x, x + 1.3, [(z0 - 1.2, 1.2), (z0, 1.2), (z1, MI + 1.2), (z1 + 1.2, MI + 1.2)], 0); muret(m, 'z', x, x + 1.3, [(z2 - 1.2, MI + 1.2), (z2, MI + 1.2), (z3, H + 1.2), (z3 + 1.2, H + 1.2)], MI)
    a, b, z0, z1, z2, z3 = PERRON; escalier(m, a, b, z0, z1, MI, H, 'z', 'Taille', t); escalier(m, a, b, z2, z3, 0, MI, 'z', 'Taille', t); m.bloc(a, b, 0, MI, z0, z2, 'Slate'); m.grille('Dalles', (a, MI, z1), X * (b - a), Z * (z2 - z1), 5, 1, Y, teinte=DALLE2)
    for x in (a - 1.3, b): muret(m, 'z', x, x + 1.3, [(z0 - 1.2, H + 1.2), (z0, H + 1.2), (z1, MI + 1.2), (z2, MI + 1.2), (z3, 1.2), (z3 + 1.2, 1.2)], 0)
    # le talus d'herbe
    x0, x1, z0, z1 = TALUS; g = np.random.default_rng(4)
    for p, q in ((x0 + 1.2, a - 1.3), (b + 1.3, x1 - 1.2)):
        m.rampe(p, q, 0, H, z0, z1, 'z', 'Grass'); n, k = round((q - p) / 5), 6; X_, Z_ = np.meshgrid(np.linspace(p - SOUS, q + SOUS, n + 1), np.linspace(z0, z1, k + 1), indexing='ij'); Hh = H * (z1 - Z_) / (z1 - z0); V = np.stack([X_, Hh, Z_], -1); v = .5 + .5 * np.sin(X_ * .23 + 2 * np.sin(Z_ * .3)); a_plat(m, V, 'Herbe', coul('8DB653') * (1 - v[..., None]) + coul('B4CC6C') * v[..., None])
        x, z = g.uniform(p + 1, q - 1, 60), g.uniform(z0 + 1, z1 - .6, 60); brins(m, x, z, H * (z1 - z) / (z1 - z0), 7, r=(.4, .8), h=(.5, 1.1))
    for x in (x0, x1 - 1.2): muret(m, 'z', x, x + 1.2, [(z0, H + .7), (z1, .7), (z1 + 1., .7)], 0)
    # les rampes, contre les flancs de la ville
    for (p, q, z0, z1, z2), sg in ((RAMPE_EST, 1), (RAMPE_OUEST, -1)):
        pente(m, (p, 0, z0), (0, H, z1 - z0), X * (q - p), 'Paves', (PAVE, PAVE2), 5.); m.rampe(p, q, 0, H, z0, z1, 'Z', 'Slate'); m.bloc(p, q, -1.5, H, z1, z2, 'Slate'); pavage(m, p, q, z1, z2, H, lambda x, z: ('Paves', PAVE))
        w = (q - 1.1, q) if sg > 0 else (p, p + 1.1); u, v = PONT_HANGAR if sg > 0 else (z2, z2); muret(m, 'z', *w, [(z0 - 1.2, 1.7), (z0, 1.7), (z1, H + 1.7), (u, H + 1.7)], 0)
        if v < z2: muret(m, 'z', *w, [(v, H + 1.7), (z2, H + 1.7)], 0); mur(m, 'z', u, v, *w, 0, H, ('Pierre', PAREMENT), ('Pierre', PAREMENT))      # entre les deux, on passe sur le pont


# ------------------------------------------------------------------ la place du Boulon
PLACE_BOULON = (PLACE[0] - 27, PLACE[0] + 27, PLACE[1] - 22.4, PLACE[1] + 22.4)


def hexagone(r, y=None): P = [(PLACE[0] + r * cos(pi / 3 * i), PLACE[1] + r * sin(pi / 3 * i)) for i in range(6)]; return P if y is None else [(x, y, z) for x, z in P]


def trouee(m, y, dehors, dedans, mat, teinte):
    """Sol plat entre deux contours : points (x, z)."""
    T = trianguler(dehors, [dedans]); V = np.array([(x, y, z) for x, z in [*dehors, *dedans]]); m.ajouter(mat, V, np.tile(Y, (len(V), 1)), T, teinte=teinte)


def place_du_boulon(m, s):
    """Un écrou géant dessiné dans les pavés, et le sol du kiosque, à son milieu : c'est la zone à prendre du quartier."""
    y = HAUT; x0, x1, z0, z1 = PLACE_BOULON; trouee(m, y, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], hexagone(24.6), 'Dalles', DALLE2)
    for r, q, mat, teinte in ((24.6, 23.2, 'Taille', BORD), (23.2, 14.6, 'Paves', PAVE2), (14.6, 13.4, 'Taille', 'D9A760')):
        A, B = np.array(hexagone(r)), np.array(hexagone(q))
        for i in range(6):   # un trapèze par côté, en cases
            a, b, c, d = A[i], A[(i + 1) % 6], B[(i + 1) % 6], B[i]; n, k = 5, max(1, round((r - q) / 4.5)); u, v = np.linspace(0, 1, n + 1)[:, None, None], np.linspace(0, 1, k + 1)[None, :, None]; G = (a * (1 - u) + b * u) * (1 - v) + (d * (1 - u) + c * u) * v; a_plat(m, np.stack([G[..., 0], np.full(G.shape[:2], y), G[..., 1]], -1), mat, teinte)
    trouee(m, y, hexagone(13.4), hexagone(KIOSQUE[0]), 'Dalles', 'EBD3A0'); h, k, tour = H_KIOSQUE / len(KIOSQUE), 1 / cos(pi / 6), [(cos(pi / 3 * i), -sin(pi / 3 * i)) for i in range(7)]
    for r in KIOSQUE:    # les marches du kiosque, tout autour ; ses colonnes et son toit sont dans port_objets
        y += h; balayer(m, [(PLACE[0] + r * x, PLACE[1] + r * z) for x, z in tour], [(0, y - h), (0, y - .1), (-.1, y), (-1.1, y)], 'Taille', COPING, 4., (False, False), [(x * k, z * k) for x, z in tour])
        for i in range(3): c = pi / 6 + pi / 3 * i; m.bloc_libre((PLACE[0], (HAUT - .5 + y) / 2, PLACE[1]), (2 * r / k, y - HAUT + .5, r), np.stack([(cos(c), 0, sin(c)), Y, (-sin(c), 0, cos(c))], 1), 'Slate')
    a = np.linspace(0, 2 * pi, 37)[:-1]; rond_ = lambda r: [(PLACE[0] + r * cos(q), PLACE[1] + r * sin(q)) for q in a]; trouee(m, y, hexagone(KIOSQUE[1] - 1.1 * k), rond_(7.2), 'Dalles', 'EBD3A0'); trouee(m, y, rond_(7.2), rond_(6.2), 'Taille', 'C98F4C'); m.ajouter('Dalles', [(x, y, z) for x, z in rond_(6.2)], [Y] * len(a), trianguler(rond_(6.2)), teinte='F3E7CD')


def rose_des_vents(m):
    """Une rose des vents dans le sol de l'esplanade, au pied du phare ; la pointe rouge montre le nord."""
    x, z, r = ROSE; c = lambda q, a: (x + q * sin(a), z - q * cos(a)); rond_ = lambda q, n=40: [c(q, 2 * pi * i / n) for i in range(n)]; x0, x1, z0, z1 = CADRE_ROSE; pi8 = pi / 8
    trouee(m, 0, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], rond_(r * .97), 'Paves', PAVE); trouee(m, 0, rond_(r * .97), rond_(r * .87), 'Taille', BORD)
    etoile = [c(r * ((.80, .24, .50, .24)[i % 4]), pi8 * i) for i in range(16)]; trouee(m, 0, rond_(r * .87), etoile, 'Dalles', 'F6EBD3')
    for i in range(0, 16, 2):
        a, b, d = etoile[i], etoile[i - 1], etoile[(i + 1) % 16]; t = ('D8614A', 'B5452F') if i == 0 else ('4E86BE', '35649A') if i % 4 == 0 else ('E8B65A', 'CC9438')
        for q, teinte in zip((b, d), t): m.ajouter('Taille', [(x, 0, z), (a[0], 0, a[1]), (q[0], 0, q[1])], [Y] * 3, [(0, 1, 2)], teinte=teinte)


def terrain_de_boules(m):
    """Du sable ratissé entre quatre madriers, et une partie laissée en plan."""
    x0, x1, z0, z1 = BOULES; b = .8; n, k = 9, 6; X_, Z_ = np.meshgrid(np.linspace(x0 + b, x1 - b, n + 1), np.linspace(z0 + b, z1 - b, k + 1), indexing='ij'); v = .5 + .5 * np.sin(X_ * .4 + 2 * np.sin(Z_ * .3)); a_plat(m, np.stack([X_, 0 * X_, Z_], -1), 'Sable', coul('F3DDB0') * (1 - v[..., None]) + coul('FBEBC8') * v[..., None])
    for q, f in (((x0, x1, z0, z0 + b), 'x'), ((x0, x1, z1 - b, z1), 'x'), ((x0, x0 + b, z0 + b, z1 - b), 'z'), ((x1 - b, x1, z0 + b, z1 - b), 'z')): boite(m, *q[:2], -.3, .4, *q[2:], 'Bois', 'A8744A', .12, sans='y', fil=f, pas=5.)
    bille(m, 146.2, .14, 229.4, .14, 'Lisse', 'E8803C', 7, 5); [bille(m, x, .3, z, .32, 'Metal', t, 10, 7) for x, z, t in ((145.2, 228.6, 'B9C2C8'), (147.6, 230.4, 'B9C2C8'), (144.6, 230.8, 'C9A25A'), (148.8, 227.4, 'C9A25A'), (142.8, 229.2, 'B9C2C8'))]


# ------------------------------------------------------------------ l'eau et le sable
COTES = ([(-COTE, 9.5), (-COTE, 56), (-130, 56), (-130, 150), (-160, 150), (-160, 84), (-COTE, 84), (-COTE, 158), (-134, 158)], [(-134, 204), (-COTE, 204), (-COTE, SUD)], [(COTE, SUD), (COTE, 144), (112, 144)], [(112, 118), (COTE, 118), (COTE, 97)])   # le dehors à droite


def bords(m):
    """Les murs de quai, jusque sous l'eau, et leur couronnement de gros blocs."""
    for P in COTES: balayer(m, P, [(.0, -6.4), (.0, -.7)], 'Granit', 'D3C8B4', 6., (False, False)); balayer(m, P, [(.2, -.72), (.2, .02), (.08, .13), (-1.3, .13), (-1.3, -.02)], 'Taille', BORD2, 5., (True, True))


def plage(m):
    x0, x1, z0, z1 = PLAGE; n, k = 11, 12; X_, Z_ = np.meshgrid(np.linspace(x0, x1, n + 1), np.linspace(z0, z1, k + 1), indexing='ij'); H = -6. * (x1 - X_) / (x1 - x0); V = np.stack([X_, H, Z_], -1); v = .5 + .5 * np.sin(Z_ * .31 + 1.7 * np.sin(X_ * .2)); mouille = np.clip((-1.6 - H) / 1.6, 0, 1)[..., None]
    a_plat(m, V, 'Sable', (coul(SABLE) * (1 - v[..., None]) + coul('F9EACB') * v[..., None]) * (1 - .22 * mouille)); m.rampe(x0, x1, -6, 0, z0, z1, 'X', 'Sand'); m.bloc(x0 - 6, x0, -8, -6, z0, z1, 'Sand')


def lancement(m):
    """La cale de lancement : une pente de granit qui entre dans la mer, avec ses deux coulisses de bois."""
    x0, x1, z0, z1 = LANCEMENT; pente(m, (x1, -8, z0), (x0 - x1, 8, 0), Z * (z1 - z0), 'Granit', ('CFC6B6', 'C2B8A6'), 6.5); m.rampe(x0, x1, -8, 0, z0, z1, 'x', 'Slate'); m.bloc(x1, x1 + 6, -10, -8, z0, z1, 'Slate')
    for z in (z0 + 7.2, z1 - 7.2):
        n = 9; [poutre(m, (x0 + 1 + 6.7 * i + .05, pente_lancement(x0 + 1 + 6.7 * i) + .2, z), (x0 + 1 + 6.7 * (i + 1) - .05, pente_lancement(x0 + 1 + 6.7 * (i + 1)) + .2, z), 1.5, .5, 'Bois', eclaircir('B98A5C', .95 + .06 * (i % 2)), .08) for i in range(n)]


def jardin(m, x0, x1, z0, z1, y, graine=0):
    """Pelouse bordée de pierre, à peine plus haute que la rue."""
    h, b = .45, .9
    for q, f in (((x0, x1, z0, z0 + b), 'x'), ((x0, x1, z1 - b, z1), 'x'), ((x0, x0 + b, z0 + b, z1 - b), 'z'), ((x1 - b, x1, z0 + b, z1 - b), 'z')): boite(m, *q[:2], y - .3, y + h, *q[2:], 'Taille', COPING, .14, sans='y', fil=f, pas=5.)
    n, k = max(2, round((x1 - x0) / 5)), max(2, round((z1 - z0) / 5)); X_, Z_ = np.meshgrid(np.linspace(x0 + b - .2, x1 - b + .2, n + 1), np.linspace(z0 + b - .2, z1 - b + .2, k + 1), indexing='ij'); v = .5 + .5 * np.sin(X_ * .27 + 2 * np.sin(Z_ * .22 + graine)); V = np.stack([X_, np.full(X_.shape, y + h - .06), Z_], -1)
    a_plat(m, V, 'Herbe', coul('93BA58') * (1 - v[..., None]) + coul('B8CF70') * v[..., None]); m.bloc(x0, x1, y - .3, y + h, z0, z1, 'Grass'); g = np.random.default_rng(graine); c = int((x1 - x0) * (z1 - z0) / 26); brins(m, g.uniform(x0 + 2, x1 - 2, c), g.uniform(z0 + 2, z1 - 2, c), np.full(c, y + h - .06), graine, r=(.4, .8), h=(.5, 1.))


# ------------------------------------------------------------------ terrasses et paliers
def socle_pelouse(m, q, y0, y, graine):
    """Une pelouse en terrasse, sur quatre murs de pierre ; y : la hauteur de son bord."""
    x0, x1, z0, z1 = q; h = y - .45; f_ = ('Pierre', PAREMENT); m.bloc(x0, x1, y0 - 1.5, h - .3, z0, z1, 'Slate'); jardin(m, *q, h, graine)
    for axe, w, sens, a, b in (('x', z0, -1, x0, x1), ('x', z1, 1, x0, x1), ('z', x0, -1, z0, z1), ('z', x1, 1, z0, z1)): mur(m, axe, a, b, *sorted((w, w - sens * .5)), y0, h - .28, *((f_, None) if sens < 0 else (None, f_)), col=None, pas=5)


def terrasse_du_bassin(m):
    """La pelouse ouest du quai, haute comme un homme : un escalier de chaque côté, et le pont de l'entrepôt."""
    socle_pelouse(m, SQUARES[0], 0, H_BASSIN, 5); [escalier(m, *q, 0, H_BASSIN, vers, 'Taille', 'EFDCB4', joues=('Pierre', PAREMENT)) for q, vers in zip(MARCHES_BASSIN, 'Zz')]


def jardin_en_paliers(m):
    """Le jardin monte vers la mer en trois paliers."""
    a, b = H_JARDIN; jardin(m, *JARDIN, 0, 9); socle_pelouse(m, JARDIN_2, .3, a, 10); socle_pelouse(m, JARDIN_3, a - .2, b, 11); [escalier(m, *q, y0, y1, vers, 'Taille', 'EFDCB4', joues=('Pierre', PAREMENT)) for q, y0, y1, vers in zip(MARCHES_JARDIN, (.45, a), (a, b), 'Zx')]


def terrasse_de_pierre(m, q, h, bords_, marches, dessus=('Dalles', DALLE2), trous=(), fil=None):
    """Une terrasse sur ses murs de pierre. bords_ : {côté: [(de, à)]}, ses murs ; marches : {côté: rectangle}, ses escaliers, chacun entre deux murets."""
    x0, x1, z0, z1 = q; cotes = dict(n=('x', z0, -1), s=('x', z1, 1), o=('z', x0, -1), e=('z', x1, 1)); m.bloc(x0, x1, -1.5, h, z0, z1, 'Slate'); sous = dict(n=lambda a, b: (a, b, z0, z0 + 1.4), s=lambda a, b: (a, b, z1 - 1.4, z1), o=lambda a, b: (x0, x0 + 1.4, a, b), e=lambda a, b: (x1 - 1.4, x1, a, b))
    sol(m, x0, x1, z0, z1, h, *dessus, trous=[*trous, *(sous[c](*q) for c, L in bords_.items() for q in L)], fil=fil)      # rien sous les pierres du bord : on le verrait dans leurs joints
    for c, L in bords_.items(): [bas_mur(m, *cotes[c], a, b, 0, h) for a, b in L]
    for c, r in marches.items():
        escalier(m, *r, 0, h, dict(n='Z', s='z', o='X', e='x')[c], 'Taille', 'EFDCB4'); (d, e), (p, w) = (r[:2], r[2:]) if c in 'oe' else (r[2:], r[:2])
        L = [(d - .6, 1.2), (d, 1.2), (e, h + 1.2), (e + 1.2, h + 1.2)] if c in 'no' else [(d - 1.2, h + 1.2), (d, h + 1.2), (e, 1.2), (e + .6, 1.2)]
        for v in (p - 1.3, w): muret(m, 'x' if c in 'oe' else 'z', v, v + 1.3, L, 0)


def belvedere(m):
    """Entre l'esplanade du phare et la fonderie : on le prend par un large escalier, et il mène au toit."""
    x0, x1, z0, z1 = BELVEDERE; large, petit = MARCHES_BELVEDERE; terrasse_de_pierre(m, BELVEDERE, H_BELVEDERE, dict(n=[(x0, large[0]), (large[1], x1)], o=[(z0, petit[2]), (petit[3], z1)], e=[(z0, z1)], s=[(FONDERIE[1], x1)]), dict(n=large, o=petit))


def promenade(m):
    """Au bord de l'eau, entre la tour de l'horloge et le bassin : de là-haut on tient l'esplanade et le bout de la cale."""
    x0, x1, z0, z1 = PROMENADE; a, b = MARCHES_PROMENADE; terrasse_de_pierre(m, PROMENADE, H_PROMENADE, dict(n=[(x0, a[0]), (a[1], x1)], e=[(z0, b[2]), (b[3], z1)], o=[(z0, z1)], s=[(x0, x1)]), dict(n=a, e=b))


def fosse(m, x, z, r=1.8, b=.55):
    """Un carré de terre bordé de pierre, au pied d'un arbre."""
    for q, f in (((x - r, x + r, z - r, z - r + b), 'x'), ((x - r, x + r, z + r - b, z + r), 'x'), ((x - r, x - r + b, z - r + b, z + r - b), 'z'), ((x + r - b, x + r, z - r + b, z + r - b), 'z')): boite(m, *q[:2], -.1, .3, *q[2:], 'Taille', COPING, .1, sans='y', fil=f)
    m.grille('Terre', (x - r + b, .14, z - r + b), X * 2 * (r - b), Z * 2 * (r - b), 1, 1, Y, teinte='A97B50'); g = np.random.default_rng(int(x)); brins(m, x + g.uniform(-1, 1, 7), z + g.uniform(-1, 1, 7), np.full(7, .14), 4, r=(.35, .6), h=(.4, .8))


def boulodrome(m):
    """Derrière le hangar, une terrasse à l'ombre de deux pins, avec le terrain de boules."""
    x0, x1, z0, z1 = BOULODROME; a, b = MARCHES_BOULODROME; terrasse_de_pierre(m, BOULODROME, H_BOULODROME, dict(n=[(x0, a[0]), (a[1], x1)], o=[(z0, b[2]), (b[3], z1)], e=[(z0, z1)], s=[(x0, x1)]), dict(n=a, o=b), trous=[BOULES])
    with m.repere((0, H_BOULODROME, 0)): terrain_de_boules(m); [fosse(m, *p) for p in PINS]


def estacade(m):
    """Au-dessus de la plage, une longue terrasse de planches : elle porte les cabanons."""
    x0, x1, z0, z1 = ESTACADE; a, b = MARCHES_ESTACADE; terrasse_de_pierre(m, ESTACADE, H_ESTACADE, dict(n=[(x0, a[0]), (a[1], x1)], s=[(x0, b[0]), (b[1], x1)], o=[(z0, z1)], e=[(z0, z1)]), dict(n=a, s=b), ('Bois', 'D9B283'), fil='x')


# ------------------------------------------------------------------ assemblage
def volumes(m):
    """Les volumes de tout ce qui est plat : de grands blocs, aussi épais que les murs qu'ils portent."""
    (x0, x1, z0, z1), H = VILLE, HAUT; A = ALCOVE; c = 'Cobblestone'
    R_ = COTE - 1.4   # le rempart, lui, plonge droit dans l'eau
    for a, b, d, e in ((-CALE[0], CALE[0], CALE[1], z0), (-R_, -CALE[0], 0, 9.5), (-COTE, -CALE[0], 9.5, 56), (-130, -CALE[0], 56, 158), (-CALE[0], x0, z0, 158), (-134, x0, 158, 204), (-COTE, x0, 204, SUD), (-COTE, -130, 150, 158), MOLE,
                       (CALE[0], R_, 0, 97), (CALE[0], COTE, 97, 118), (x1, 112, 118, 144), (x1, COTE, 144, SUD), (x0, x1, z1, SUD)): m.bloc(a, b, -8, 0, d, e, c)
    for p, q in ((-COTE, -80), (80, COTE)): m.bloc(p, q, -1.5, 0, SUD, SUD + A, c)
    (a0, a1, za, _), (b0, b1, _, _) = AILES; t0, t1, tz, _ = TERRASSE
    for q in ((a0, a1, za + A, z0), (b0, b1 - A, za + A, z0), (x0, x1 - A, z0, RAMPE_EST[3]), (x0, x1, RAMPE_EST[3], z1)): m.bloc(q[0], q[1], -1.5, H, q[2], q[3], c)
    m.bloc(t0, t1, -1.5, MI, tz, z0, c); m.bloc(x1 - A, x1, -1.5, 0, za, RAMPE_EST[3], c)


def les_sols():
    """Un modèle par grand morceau ; les mêmes pour les deux moitiés."""
    def fait(nom, *f):
        m = Modele(nom); [g(m) for g in f]; return m
    x0, x1, z0, z1 = VILLE; za = AILES[0][2]; bords_ = (BASSIN, MOLE, PLAGE, rentre(PECHEURS), rentre(ESTACADE), JARDIN, PIED_OUEST); BOULO = rentre(BOULODROME); g = [x0, *(v for r in bords_ for v in r[:2])]; h = [TALUS[3], *(v for r in bords_ for v in r[2:])]; b = lambda L: [v + e for v in L for e in (-B2, B2)]
    ville_x = [v for r in (PLACE_BOULON, *JARDINS, (-70, -34, 0, 0), (45, 63, 0, 0), TERRASSE) for v in r[:2]] + b((-32.2, 42.6)) + [-14, 14]; ville_z = [v for r in (PLACE_BOULON, *JARDINS, (0, 0, 128, 166), (0, 0, 144, 164)) for v in r[2:]] + b((178.6, 126)) + [124]
    def ville_(m):
        pavage(m, x0, x1, za, z1, HAUT, ville_haute, ville_x, ville_z); pavage(m, *TERRASSE, MI, terrasse, (-14, 14), (GRAND_ESCALIER[4],)); place_du_boulon(m, BLEUS); [jardin(m, *j, HAUT, 3 + i) for i, j in enumerate(JARDINS)]; montees(m)
    return [
        fait('SolQuaiOuest', lambda m: pavage(m, -COTE, 0, 0, 56, 0, quai, LIGNES_X, LIGNES_Z), lambda m: pavage(m, -130, 0, 56, za, 0, lambda x, z: None if z > TERRASSE[2] and x > TERRASSE[0] else quai(x, z), (*LIGNES_X, -104, TERRASSE[0]), (*LIGNES_Z, TERRASSE[2])), bords, volumes, terrasse_du_bassin, promenade),
        fait('SolQuaiEst', lambda m: pavage(m, 0, COTE, 0, 118, 0, lambda x, z: None if (z > TERRASSE[2] and x < TERRASSE[1]) or (z > za and x < x1) or dans(x, z, REMPART_) else quai(x, z), (*LIGNES_X, TERRASSE[1], x1, REMPART_[0]), (*LIGNES_Z, TERRASSE[2], za, REMPART_[3])), rose_des_vents, belvedere, lambda m: jardin(m, *SQUARES[1], 0, 6)),
        fait('SolCale', cale), fait('SolVille', ville_),
        fait('SolPeche', lambda m: pavage(m, -COTE, x0 + SOUS, 56, SUD, 0, lambda x, z: None if x > -130 and z < za else peche(x, z), (*g, *b((-101.4, -128.4))), (*h, *b((154, 206.6, 245.6)), za)), plage, jardin_en_paliers, estacade),
        fait('SolChantier', lambda m: pavage(m, x1 - SOUS, COTE, 118, SUD, 0, chantier, (x1, *LANCEMENT[:2], *HANGAR_[:2], PIED_EST[1], *BOULO[:2], *b((107.6,)), 132.1, 132.7, 147.3, 147.9), (*BOULO[2:], *LANCEMENT[2:], *HANGAR_[2:], *PIED_EST[2:], TALUS[3], *b((149, 160.4, 208, 245.6)))), lancement, boulodrome),
        fait('SolRue', lambda m: pavage(m, x0, x1, TALUS[3], SUD, 0, lambda x, z: None if dans(x, z, (PERRON[0], PERRON[1], 215, PERRON[5])) else rue(x, z), (-14, 14), (PERRON[5], *b((229, 245.6)))))]


def les_murs(s): m = Modele('Murailles' + s['nom']); murs(m, s); return m
