"""Ce que Fort-Fracas ajoute au kit de la map : tours rondes, murs en ruine, remparts, herbes, maisons blanches."""
from carte_stand import *

PLAN.update(json.load(open(os.path.join(ICI, '..', 'sortie', 'carte', 'textures', 'affiches_fort.json'), encoding='utf8')))   # voir fort_affiches.py

GRES, GRES2, MOUSSE = 'F1E1C2', 'DDC79C', 'A9BE6A'   # pierre du fort, pierre à l'ombre, mousse
IVOIRE = dict(interieur=('Crepi', 'EBD9B4'))


def doux(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ murs ronds
def subdiviser(P, N, U, C, T, pas):
    """Coupe les triangles trop longs en x, toujours au milieu des arêtes : deux voisins restent joints."""
    V = np.concatenate([P[T], N[T], U[T], C[T]], 2)
    for _ in range(12):
        d = np.abs(V[:, [1, 2, 0], 0] - V[:, [0, 1, 2], 0]); k = d.argmax(1); trop = d.max(1) > pas
        if not trop.any(): break
        W, k = V[trop], k[trop]; i = np.arange(len(W)); a, b, c = W[i, k], W[i, (k + 1) % 3], W[i, (k + 2) % 3]; q = (a + b) / 2; V = np.concatenate([V[~trop], np.stack([a, q, c], 1), np.stack([q, b, c], 1)])
    V = V.reshape(-1, V.shape[2]); return V[:, :3], unite(V[:, 3:6]), V[:, 6:8], V[:, 8:11], np.arange(len(V)).reshape(-1, 3)


def cintrer(m, plat, cx, cz, R, t0=90., pas=2.2, col=14.):
    """Enroule un mur plat (x le long, z vers le dehors, face en z = 0) autour d'un cercle : tour ronde avec ses portes et ses
    fenêtres. t0 : direction, en degrés, où tombe x = 0 (0 : est, 90 : sud, 180 : ouest, 270 : nord)."""
    for mat, L in plat.mat.items():
        tour = 2 * pi * R / TUILE[mat]; k = max(1, round(tour)) / tour   # un nombre entier d'images par tour : pas de couture
        for q in L:
            P, N, U, C, T = subdiviser(*q, pas); U = U * (k, 1); t = radians(t0) - P[:, 0] / R; r = R + P[:, 2]; c, s = np.cos(t), np.sin(t)
            m.ajouter(mat, np.stack([cx + r * c, P[:, 1], cz + r * s], 1), np.stack([N[:, 2] * c + N[:, 0] * s, N[:, 1], N[:, 2] * s - N[:, 0] * c], 1), T, teinte=C, uv=U)
    for q in plat.col:
        (x, y, z), (lx, ly, lz) = q['c'], q['t']; n = max(1, ceil(lx / R / radians(col))); d = lx / n
        for i in range(n): t = radians(t0) - (x - lx / 2 + d * (i + .5)) / R; c, s = cos(t), sin(t); m.bloc_libre((cx + (R + z) * c, y, cz + (R + z) * s), (2 * (R + z + lz / 2) * np.tan(d / 2 / R), ly, lz), np.stack([(s, 0, -c), Y, (c, 0, s)], 1), q['mat'])


def secteur(m, cx, cz, r0, r1, a0, a1, y, mat, teinte=BLANC, dessous=False, n=None, k=1):
    """Morceau d'anneau à plat, de l'angle a0 à l'angle a1 (degrés)."""
    n = n or max(1, ceil((a1 - a0) / 12)); a = np.radians(np.linspace(a0, a1, n + 1)); r = np.linspace(r0, r1, k + 1); V = np.stack([cx + np.cos(a)[:, None] * r, np.full((n + 1, k + 1), y), cz + np.sin(a)[:, None] * r], -1); i = np.arange((n + 1) * (k + 1)).reshape(n + 1, k + 1); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); m.ajouter(mat, V, np.tile(-Y if dessous else Y, (V.shape[0] * V.shape[1], 1)), np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]], teinte=teinte)


def vis(m, cx, cz, r0, r1, a0, a1, y0, y1, teinte='EADAB6', col='Slate', main=None):
    """Escalier tournant : marches de pierre de l'angle a0 à l'angle a1, entre deux rayons. main : rambarde côté intérieur."""
    n = marches_pour(y1 - y0); h = (y1 - y0) / n; d = (a1 - a0) / n; e = 1.5 * np.sign(d)
    for i in range(n):
        a = np.radians(np.linspace(a0 + i * d - e, a0 + (i + 1) * d, 3)); P = [(cx + r1 * cos(t), cz + r1 * sin(t)) for t in a] + [(cx + r0 * cos(t), cz + r0 * sin(t)) for t in a[::-1]]
        with m.repere((0, y0 + (i + 1) * h, 0), rx=90): prisme(m, P, max(.0, 0) + h + .55, 0, 'Taille', eclaircir(teinte, 1 + .03 * ((i * 7) % 3 - 1)), .08, dos=True)
    k = max(3, ceil(abs(a1 - a0) / 22)); rm = (r0 + r1) / 2
    for i in range(k):
        t = radians(a0 + (a1 - a0) * (i + .5) / k); q = abs(radians(a1 - a0)) / k; l = 2 * r1 * np.tan(q / 2) * 1.02; dy = (y1 - y0) / k; f = atan2(dy, rm * q); sg = np.sign(a1 - a0); g = np.array([-sin(t) * sg * cos(f), sin(f), cos(t) * sg * cos(f)]); rad = np.array([cos(t), 0, sin(t)]); u = np.cross(g, rad); u = u if u[1] > 0 else -u; R = np.stack([rad, u, np.cross(rad, u)], 1); c = np.array([cx + rm * cos(t), y0 + dy * (i + .5), cz + rm * sin(t)]) - u * .5
        m.bloc_libre(c, (r1 - r0, 1., l / cos(f)), R, col)
    if main:
        a = np.radians(np.linspace(a0, a1, 2 * k + 1)); ys = np.linspace(y0, y1, 2 * k + 1); rambarde(m, [(cx + (r0 + .15) * cos(t), y, cz + (r0 + .15) * sin(t)) for t, y in zip(a, ys)], 2.2, main, pas=3.2)


# ------------------------------------------------------------------ ruines
def cassure(P, g, pas=(1.4, 2.9), jeu=.7, rang=1.05):
    """Ligne de blocs arrachés qui suit à peu près les points P (u, y), de gauche à droite."""
    U, H = np.array(P, float).T; x = U[0]; L = [(x, float(H[0]))]
    while x < U[-1] - .4:
        n = min(U[-1], x + g.uniform(*pas)); n = U[-1] if U[-1] - n < .8 else n; y = round((np.interp((x + n) / 2, U, H) + g.uniform(-jeu, jeu)) / rang) * rang; L += [(x + .04, y + g.uniform(-.06, .06)), (n - .04, y + g.uniform(-.12, .12))]; x = n
    return L


def mur_casse(m, axe, w0, w1, y0, ligne, mat='Pierre', teinte=GRES, trous=(), graine=0, brut=False, col='Slate', b=.14):
    """Mur en ruine épais de w0 à w1 ; ligne : le haut du mur, points (u, y) ; brut : ne pas la redécouper en blocs."""
    g = np.random.default_rng(graine); L = list(ligne) if brut else cassure(ligne, g); u0, u1 = L[0][0], L[-1][0]; arcs = []
    bas = [(u0, y0)]   # le bas du mur s'interrompt aux passages
    for t in sorted(trous, key=lambda t: t.u0): q = t.courbe(10); bas += [(t.u0, y0)] + [tuple(p) for p in q] + [(t.u1, y0)] if t.y0 <= y0 + .01 else []; arcs += [] if t.y0 <= y0 + .01 else [np.r_[[(t.u0, t.y0)], q[::1], [(t.u1, t.y0)]]]
    bas += [(u1, y0)]; P = np.array(bas + [p for p in L[::-1]]); garde = np.r_[True, np.hypot(*np.diff(P, axis=0).T) > .02]; P = P[garde]
    if axe == 'x': r = dict(); a, c = w0, w1
    else: r = dict(ry=-90); a, c = -w1, -w0
    with m.repere(**r): prisme(m, P, a, c, mat, teinte, b, trous=arcs, dos=True, lisse=20)
    if col:
        for (a, y), (c, y2) in zip(L, L[1:]) if brut else zip(L[1::2], L[2::2]):
            y = (y + y2) / 2; U = sorted({a, c} | {round(float(v), 3) for t in trous for v in (t.u0, t.u1, *(t.P[:, 0] if isinstance(t, Breche) else ())) if a < v < c})
            for p, q in zip(U, U[1:]):
                t = next((t for t in trous if t.u0 < (p + q) / 2 < t.u1), None)
                for d, e in ((y0, y),) if t is None else ((y0, t.y0), (np.interp((p + q) / 2, *t.courbe(10).T), y)):
                    if e - d > .1: m.bloc(p, q, d, e, w0, w1, col) if axe == 'x' else m.bloc(w0, w1, d, e, p, q, col)
    return L


def pierre_tombee(m, x, y, z, t, g, teinte=None, mat='Taille'):
    """Bloc tombé, de travers, à demi enfoui."""
    a, b, c = t * g.uniform(.75, 1.25), t * g.uniform(.5, .8), t * g.uniform(.6, 1.); teinte = teinte or ('E8CC98', 'DDBD84', 'EFD8AA', 'D3B27A')[int(g.integers(4))]
    with m.repere((x, y + b * .28, z), ry=g.uniform(0, 360), rx=g.uniform(-22, 22), rz=g.uniform(-22, 22)): boite(m, -a / 2, a / 2, -b / 2, b / 2, -c / 2, c / 2, mat, eclaircir(teinte, g.uniform(.90, 1.06)), min(.16, t * .12))


def gravats(m, x, z, rx, rz, n, y=0., t=(.5, 1.7), graine=0, teinte=None):
    """Pierres tombées, éparpillées dans un ovale ; les grosses au milieu. y : hauteur du sol, ou fonction (x, z)."""
    g = np.random.default_rng(graine + int(abs(x * 11 + z * 7)))
    for i in range(n): d, a = g.random() ** .7, g.uniform(0, 2 * pi); u, w = x + rx * d * cos(a), z + rz * d * sin(a); pierre_tombee(m, u, y(u, w) if callable(y) else y, w, t[0] + (t[1] - t[0]) * (1 - d) * g.uniform(.4, 1.1), g, teinte)


def talus(m, axe, u0, u1, w, sens, y0, h, dep, mat='Pierre', teinte=GRES2, bouts=''):
    """Pied de rempart en pente : dépasse de dep au sol, rejoint le mur à la hauteur h."""
    with sur_mur(m, axe, w, sens) as f:
        a, b = sorted((f(u0), f(u1))); n = max(1, round((b - a) / 5)); m.grille(mat, (a, y0, dep), X * (b - a), np.array([0, h, -dep]), n, 2, unite((0, dep, h)), teinte=teinte)
        for u, s in ((a, -1), (b, 1)): m.ajouter(mat, [(u, y0, dep), (u, y0, 0), (u, y0 + h, 0)], [(s, 0, 0)] * 3, [(0, 1, 2)], teinte=teinte)
        L = hypot(h, dep); c, s = h / L, dep / L; m.bloc_libre(((a + b) / 2, y0 + h / 2 - .5 * s, dep / 2 - .5 * c), (b - a, L, 1.), np.stack([X, (0, c, -s), (0, s, c)], 1), 'Slate')


def dalle_penchee(m, x, z, c, q, mat='Sand', ep=2., bord=.35):
    """Volume incliné sous une case de terrain de côté c, qui mord un peu sur ses voisines ; q : hauteurs des quatre coins, [x][z]."""
    gx, gz = (q[1].sum() - q[0].sum()) / 2 / c, (q[:, 1].sum() - q[:, 0].sum()) / 2 / c; n, t = unite((-gx, 1, -gz)), unite((1, gx, 0))
    m.bloc_libre(np.array([x, float(q.mean()), z]) - n * ep / 2, (c * hypot(1, gx) + bord, ep, c * hypot(1, gz) * hypot(1, gx * gz / (1 + gx * gx)) + bord), np.stack([t, n, np.cross(t, n)], 1), mat)


def eboulis(m, f, x0, x1, z0, z1, sol_, pas=1.3, teinte=GRES2, graine=0, pierres=60, t=(.6, 1.9), c=2.):
    """Pente de pierraille sur laquelle on marche. f : hauteur en (x, z), tableaux ; elle s'arrête là où elle rejoint sol_ (hauteur, ou fonction)."""
    bas = sol_ if callable(sol_) else lambda x, z: np.full(np.shape(x), float(sol_)); g = np.random.default_rng(graine); a, b = max(2, round((x1 - x0) / pas)) + 1, max(2, round((z1 - z0) / pas)) + 1; X_, Z_ = np.meshgrid(np.linspace(x0, x1, a), np.linspace(z0, z1, b), indexing='ij'); H0_ = f(X_, Z_); S_ = bas(X_, Z_); H = H0_ + g.uniform(-.16, .16, X_.shape) * (H0_ > S_ + .5); V = np.stack([X_, H, Z_], -1); N = unite(np.cross(np.gradient(V, axis=1), np.gradient(V, axis=0))); i = np.arange(a * b).reshape(a, b); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); T = np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]]; P = V.reshape(-1, 3); T = T[(P[:, 1] - S_.reshape(-1))[T].max(1) > .03]
    C = coul(teinte) * g.uniform(.90, 1.08, (a, b, 1)); C = C * .8 + coul('E2CDA0') * .2; m.ajouter('Terre', P, N.reshape(-1, 3), T, teinte=C.reshape(-1, 3), uv=P[:, [0, 2]] / 13)
    def poser(u, w, c):
        A = np.meshgrid([u, u + c], [w, w + c], indexing='ij'); q = f(*A)
        if (q - bas(*A)).max() < .15: return
        if abs(q[0, 0] + q[1, 1] - q[0, 1] - q[1, 0]) > .5 and c > .9: [poser(u + i, w + j, c / 2) for i in (0, c / 2) for j in (0, c / 2)]
        else: dalle_penchee(m, u + c / 2, w + c / 2, c, q, 'Cobblestone')
    [poser(u, w, c) for u in np.arange(x0, x1 - .1, c) for w in np.arange(z0, z1 - .1, c)]
    n = 0
    for _ in range(pierres * 6):
        x, z = g.uniform(x0, x1), g.uniform(z0, z1); y = float(f(np.array([x]), np.array([z]))[0])
        if y > bas(np.array([x]), np.array([z]))[0] + .1: pierre_tombee(m, x, y - .1, z, g.uniform(*t) * (1 if g.random() < .8 else .6), g); n += 1
        if n >= pierres: break


def patine(m, y0, mousse=.5, graine=0, mats=('Pierre', 'Taille')):
    """Vieillit la pierre : taches claires et sombres, coulures, mousse au pied des murs (y0 : le sol). À faire en dernier."""
    from fort_terrain import brume
    for mat in mats:
        L = m.mat.get(mat)
        if not L: continue
        d = np.cumsum([0] + [len(q[0]) for q in L[:-1]]); P, N, U, C = (np.concatenate([q[k] for q in L]) for k in range(4)); T = np.concatenate([q[4] + a for q, a in zip(L, d)]); u, v = P[:, 0] + P[:, 2] * .73, P[:, 1]
        n = brume(u, v, 7, graine + 40) * .6 + brume(u, v * .4, 3, graine + 41) * .4; b = mousse * doux((y0 + 3.2 + 2.2 * n - v) / 3.4)[:, None] * (np.abs(N[:, 1:2]) < .8); m.mat[mat] = [(P, N, U, C * (1 + .10 * n)[:, None] * (1 - b) + coul(MOUSSE) * 1.02 * b, T)]


# ------------------------------------------------------------------ remparts : tout suit une ligne de points (x, z), le dehors à droite quand on avance
BLANCHE = 'E4D5B2'                                   # pierre des colonnes et des corniches ; plus claire, le soleil de Roblox la brûle
OCRE, OCRE2, CREME, GRISE = 'EFC888', 'D2A468', 'EBCF9B', 'DCC9A2'   # enduit des remparts, leur pied, parapets, pierre des arcs : à peine plus claire que les murs


def lignes_decalees(P):
    """Normale de chaque segment, et direction où décaler chaque point vers le dehors (angles compris)."""
    P = np.asarray(P, float); t = unite(np.diff(P, axis=0)); n = np.stack([-t[:, 1], t[:, 0]], 1); return n, np.array([n[0]] + [(a + b) / (1 + a @ b) for a, b in zip(n, n[1:])] + [n[-1]])


def balayer(m, P, profil, mat, teinte=BLANC, pas=4., bouts=(True, True), D=None, teintes=None):
    """Fait glisser un profil [(vers le dehors, hauteur)], du pied dehors au pied dedans, le long de la ligne. teintes : une couleur par point du profil."""
    P = np.asarray(P, float); n, D0 = lignes_decalees(P); D = D0 if D is None else np.asarray(D, float); q = np.asarray(profil, float); e = np.diff(q, axis=0); s = q[0, 1] + np.r_[0, np.cumsum(np.hypot(*e.T))]; f = unite(np.stack([e[:, 1], -e[:, 0]], 1)); u0 = 0.
    for i in range(len(P) - 1):
        d = P[i + 1] - P[i]; L = hypot(*d); k = max(1, round(L / pas)); t = np.linspace(0, 1, k + 1)[:, None]; a = np.arange(k); T = np.r_[np.stack([a, a + 1, a + k + 2], 1), np.stack([a, a + k + 2, a + k + 1], 1)]
        for j in range(len(e)):
            A = [(P[i] + D[i] * r) * (1 - t) + (P[i + 1] + D[i + 1] * r) * t for r in (q[j, 0], q[j + 1, 0])]; V = np.r_[np.c_[A[0][:, 0], np.full(k + 1, q[j, 1]), A[0][:, 1]], np.c_[A[1][:, 0], np.full(k + 1, q[j + 1, 1]), A[1][:, 1]]]; U = np.stack([u0 + (np.r_[A[0], A[1]] - P[i]) @ d / L, -np.repeat(s[j:j + 2], k + 1)], 1) / TUILE[mat]
            m.ajouter(mat, V, np.tile((n[i][0] * f[j, 0], f[j, 1], n[i][1] * f[j, 0]), (2 * k + 2, 1)), T, teinte=teinte if teintes is None else np.repeat(np.stack([coul(teintes[j]), coul(teintes[j + 1])]), k + 1, 0), uv=U)
        u0 += L
    for bout, i, sg in ((bouts[0], 0, -1), (bouts[1], len(P) - 1, 1)):
        if bout: t = unite(P[1] - P[0]) if i == 0 else unite(P[-1] - P[-2]); m.ajouter(mat, [(*(P[i] + D[i] * r)[:1], h, (P[i] + D[i] * r)[1]) for r, h in q], [(sg * t[0], 0, sg * t[1])] * len(q), trianguler(q), teinte=teinte if teintes is None else np.stack([coul(c) for c in teintes]))


def bloc_long(m, A, B, y0, y1, r0, r1, col='Slate', plus=0.):
    """Volume posé le long de A → B, entre deux décalages vers le dehors."""
    A, B = np.asarray(A, float), np.asarray(B, float); L = hypot(*(B - A)); t = (B - A) / L; n = np.array([-t[1], t[0]]); c = (A + B) / 2 + n * (r0 + r1) / 2; m.bloc_libre((c[0], (y0 + y1) / 2, c[1]), (L + plus, y1 - y0, abs(r1 - r0)), np.stack([(t[0], 0, t[1]), Y, (n[0], 0, n[1])], 1), col)


def rempart(m, P, y0, y1, fruit=2.4, teinte=OCRE, pied=OCRE2, mat='Rempart', chaines=(), cordon=True, col='Slate', pas=4., bouts=(False, False)):
    """Mur en pente : P est la ligne du haut ; le pied dépasse de « fruit ». chaines : numéros des angles à garnir de pierres."""
    P = np.asarray(P, float); k = np.array([0, .22, .55, 1.]); c = [coul(pied) * .94, coul(pied) * .4 + coul(teinte) * .6, coul(teinte), coul(teinte) * 1.05]; prof = [(fruit * (1 - q), y0 + (y1 - y0) * q) for q in k]; balayer(m, P, prof, mat, teintes=c, pas=pas, bouts=bouts)
    if cordon: a = np.linspace(-pi / 2, pi / 2, 6); balayer(m, P, [(.04 + .46 * cos(q), y1 - .95 + .46 * sin(q)) for q in a], 'Taille', CREME, pas=6., bouts=(True, True))
    n, D = lignes_decalees(P); H = hypot(y1 - y0, fruit)
    if col: [m.cylindre(*(p + d * fruit * .5), 1.1, y0, y0 + (y1 - y0) * .55, col) for p, d in zip(P[1:-1], D[1:-1]) if hypot(*d) > 1.12]   # la pointe des angles, que les dalles ne couvrent pas
    for i, (A, B) in enumerate(zip(P, P[1:])):
        L = hypot(*(B - A)); t = np.array([(B - A)[0] / L, 0, (B - A)[1] / L]); nn = np.array([n[i][0], 0, n[i][1]]); haut = unite(Y * (y1 - y0) - nn * fruit); w = np.cross(t, haut); g = (A + B) / 2; d, f = fruit / 2 * (i > 0), fruit / 2 * (i < len(P) - 2)   # en plus aux angles, pas aux bouts
        if col: m.bloc_libre(np.array([g[0], (y0 + y1) / 2, g[1]]) + nn * fruit / 2 - w + t * (f - d) / 2, (L + d + f, H, 2.), np.stack([t, haut, w], 1), col)
        with m.repere((A[0] + n[i][0] * fruit, y0, A[1] + n[i][1] * fruit), ry=np.degrees(atan2(-t[2], t[0])), rx=-np.degrees(atan2(fruit, y1 - y0))):   # x le long, y en montant la pente, z vers le dehors
            for j, x, sg in ((i, 0, 1), (i + 1, L, -1)):
                if j not in chaines: continue
                e = D[j] @ (B - A) / L * fruit; r = np.random.default_rng(j * 7); h, v, q = 1.55, 0., 0
                while v < H - 1.6: b = min(v + h, H - 1.4); x0, x1 = x + e * (1 - v / H), x + e * (1 - b / H); l = (2.7, 1.7)[(q + (sg > 0)) % 2]; prisme(m, [(x0 - sg * .12, v + .04), (x + sg * l, v + .04), (x + sg * l, b - .04), (x1 - sg * .12, b - .04)], -.05, .16, 'Taille', eclaircir(CREME, r.uniform(.90, 1.0)), .1); v = b; q += 1


def parapet_fort(m, P, y, h=2.3, ep=1.8, teinte=CREME, mat='Rempart', embrasures=(), col='Slate', bouts=(True, True)):
    """Parapet épais au dos arrondi, posé en dedans de la ligne. embrasures : (segment, place le long, largeur)."""
    P = np.asarray(P, float); n, D = lignes_decalees(P); haut = [(0, y), (0, y + h - .75), (-.10, y + h - .34), (-.45, y + h - .04), (-ep + .5, y + h), (-ep + .1, y + h - .3), (-ep, y + h - .72), (-ep, y)]; bas = [(.08, y), (.08, y + .85), (-.1, y + 1.), (-ep - .05, y + .9), (-ep - .05, y)]
    for i, (A, B) in enumerate(zip(P, P[1:])):
        L = hypot(*(B - A)); t = (B - A) / L; s, Ds = 0., D[i]; E = sorted((u - l / 2, u + l / 2) for k, u, l in embrasures if k == i)
        for a, b in E + [(L, None)]:
            fin = b is None; balayer(m, [A + t * s, A + t * a], haut, mat, teinte, 3.5, (s > 0 or (i == 0 and bouts[0]), not fin or (i == len(P) - 2 and bouts[1])), [Ds, D[i + 1] if fin else n[i]])
            if col: bloc_long(m, A + t * s, A + t * a, y, y + h - .05, -ep, 0, col)
            if not fin: balayer(m, [A + t * a, A + t * b], bas, 'Taille', eclaircir(teinte, .96), 6., (False, False), [n[i], n[i]]); bloc_long(m, A + t * a, A + t * b, y, y + .95, -ep, 0, col); s, Ds = b, n[i]


def plateau(m, P, y, mat, teinte=BLANC, pas=3., nz=6, col='Slate', ep=1.5, pas_col=1.7):
    """Sol plat au contour quelconque, d'un seul tenant dans le sens de z ; P : points (x, z)."""
    P = np.asarray(P, float); X0 = sorted(set(np.round(P[:, 0], 4)))
    def bornes(x):
        z = [a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(P, np.roll(P, -1, 0)) if (a[0] - x) * (b[0] - x) < 0]; return min(z), max(z)
    def tranches_(pas): return [(p, q) for a, b in zip(X0, X0[1:]) for p, q in zip(tranches(a, b, pas), tranches(a, b, pas)[1:])]
    v = np.linspace(0, 1, nz + 1); i = np.arange(nz); T = np.r_[np.stack([i, i + 1, i + nz + 2], 1), np.stack([i, i + nz + 2, i + nz + 1], 1)]
    for a, b in tranches_(pas): (p, q), (r, s) = bornes(a + 1e-5), bornes(b - 1e-5); m.ajouter(mat, np.r_[np.c_[np.full(nz + 1, a), np.full(nz + 1, y), p + (q - p) * v], np.c_[np.full(nz + 1, b), np.full(nz + 1, y), r + (s - r) * v]], [Y] * (2 * nz + 2), T, teinte=teinte)
    if col:
        d = None
        for a, b in tranches_(pas_col) + [(None, None)]:
            z = None if a is None else bornes((a + b) / 2)
            if d and z and abs(z[0] - d[2]) < .02 and abs(z[1] - d[3]) < .02 and abs(a - d[1]) < 1e-6: d[1] = b; continue
            if d: m.bloc(d[0], d[1], y - ep, y, d[2], d[3], col)
            d = [a, b, *z] if z else None


class Breche(Trou):
    """Trou aux bords arrachés : le contour, de gauche à droite."""
    def __init__(s, P, y0): P = np.asarray(P, float); super().__init__(P[0, 0], P[-1, 0], y0, P[:, 1].max()); s.P = P
    def courbe(s, n=12): return s.P


def coque(m, cx, cz, dehors, dedans, garde, mat, teinte, mat2, teinte2, tranche=CREME, col='Slate', groupe=(2, 4), a0=0.):
    """Coque ronde dont il manque des cases : tambour, coupole crevée. dehors, dedans : profils [(rayon, hauteur)] de même longueur ; garde : [rang][case]."""
    E, I, G = np.asarray(dehors, float), np.asarray(dedans, float), np.asarray(garde, bool); k, n = G.shape; t = radians(a0) + 2 * pi * np.arange(n + 1) / n; C, S = np.cos(t), np.sin(t); i = np.arange((k + 1) * (n + 1)).reshape(k + 1, n + 1); q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1)[G]; T = np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]]
    pos = lambda Q: np.stack([cx + Q[:, :1] * C, np.repeat(Q[:, 1:], n + 1, 1), cz + Q[:, :1] * S], -1)
    for Q, sg, ma, te in ((E, 1, mat, teinte), (I, -1, mat2, teinte2)):
        d = np.gradient(Q, axis=0); f = unite(np.stack([d[:, 1], -d[:, 0]], 1)) * sg; N = np.stack([f[:, :1] * C, np.repeat(f[:, 1:], n + 1, 1), f[:, :1] * S], -1); s = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; tour = max(1, round(2 * pi * Q[:, 0].max() / TUILE[ma]))
        m.ajouter(ma, pos(Q), N, T, teinte=te, uv=np.stack([np.tile(-tour * np.arange(n + 1) / n, (k + 1, 1)), np.repeat(-s[:, None] / TUILE[ma], n + 1, 1)], -1).reshape(-1, 2))
    A, B = pos(E), pos(I); g = np.random.default_rng(3)
    for j, c in zip(*np.nonzero(G)):   # l'épaisseur, au bord des trous
        for dj, dc, u, v in ((0, -1, (j, c), (j + 1, c)), (0, 1, (j, c + 1), (j + 1, c + 1)), (1, 0, (j + 1, c), (j + 1, c + 1)), (-1, 0, (j, c), (j, c + 1))):
            if not 0 <= j + dj < k or G[j + dj, (c + dc) % n]: continue
            V = np.array([A[u], A[v], B[v], B[u]]); w = V.mean(0) - (A[j:j + 2, c:c + 2].mean((0, 1)) + B[j:j + 2, c:c + 2].mean((0, 1))) / 2; m.ajouter('Taille', V, [unite(w)] * 4, [(0, 1, 2), (0, 2, 3)], teinte=eclaircir(tranche, g.uniform(.88, 1.03)))
    if col:
        M = (A + B) / 2
        for j in range(0, k, groupe[0]):
            for c in range(0, n, groupe[1]):
                j1, c1 = min(j + groupe[0], k), min(c + groupe[1], n)
                if G[j:j1, c:c1].mean() < .55: continue
                p, q, r, s = M[j, c], M[j, c1], M[j1, c1], M[j1, c]; x, y = unite(q - p), unite((r + s) / 2 - (p + q) / 2); z = np.cross(x, y); m.bloc_libre((p + q + r + s) / 4, (np.linalg.norm(q - p) + .1, np.linalg.norm((r + s) / 2 - (p + q) / 2) + .1, float(np.linalg.norm(A[j, c] - B[j, c]))), np.stack([x, y, z], 1), col)


def colonne(m, x, z, y0, y1, r=1.1, teinte=BLANCHE, n=16):
    """Colonne lisse sur son socle, avec chapiteau."""
    boite(m, x - r * 1.5, x + r * 1.5, y0, y0 + .7, z - r * 1.5, z + r * 1.5, 'Taille', eclaircir(teinte, .95), .1, sans='y'); tourner(m, [(r * 1.4, y0 + .7), (r * 1.46, y0 + .95), (r * 1.3, y0 + 1.2), (r * 1.1, y0 + 1.35), (r * 1.2, y0 + 1.6), (r * 1.02, y0 + 1.8)], 'Taille', teinte, n, c=(x, z), lisse=70)
    tourner(m, [(r * 1.02, y0 + 1.8), (r * 1.03, y0 + (y1 - y0) * .35), (r * .88, y1 - 1.75)], 'Taille', teinte, n, c=(x, z), lisse=60); tourner(m, [(r * .88, y1 - 1.75), (r * 1.02, y1 - 1.7), (r * 1.02, y1 - 1.5), (r * .92, y1 - 1.45), (r * .95, y1 - 1.1), (r * 1.35, y1 - .6)], 'Taille', teinte, n, c=(x, z), lisse=50)
    boite(m, x - r * 1.42, x + r * 1.42, y1 - .62, y1, z - r * 1.42, z + r * 1.42, 'Taille', eclaircir(teinte, 1.02), .1, sans='Y'); m.cylindre(x, z, r, y0, y1, 'Slate')


# ------------------------------------------------------------------ sol : rue et herbes
def lisser(P, pas=1.):
    """Courbe douce passant par les points, un point tous les « pas » studs."""
    P = np.asarray(P, float); Q = np.r_[[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]]; r = []
    for i in range(1, len(Q) - 2):
        t = np.linspace(0, 1, 24, endpoint=False)[:, None]; a, b, c, d = Q[i - 1:i + 3]; r.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    r = np.concatenate(r + [P[-1:]]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(r, axis=0).T))]; u = np.linspace(0, s[-1], max(2, round(s[-1] / pas) + 1)); return np.stack([np.interp(u, s, r[:, k]) for k in (0, 1)], 1)


def goudron(m, P, larg, h, dans, graine=0, teinte='93918B'):
    """Rue goudronnée : chaussée grise, ligne jaune, fentes, bords mangés par le sable. dans : garder ce point (x, z) ?"""
    from fort_terrain import brume
    g = np.random.default_rng(graine); L = lisser(P, 2.2); d = unite(np.gradient(L, axis=0)); n = np.stack([-d[:, 1], d[:, 0]], 1); k = len(L); r = np.interp(np.arange(k), np.arange(0, k + 6, 3), g.uniform(-.75, .3, len(np.arange(0, k + 6, 3)))), np.interp(np.arange(k), np.arange(0, k + 6, 3), g.uniform(-.75, .3, len(np.arange(0, k + 6, 3))))
    v = np.stack([-larg / 2 - .55 + r[0], -larg / 2 + r[0], np.full(k, -larg / 4), np.zeros(k), np.full(k, larg / 4), larg / 2 - r[1], larg / 2 + .55 - r[1]], 1); Q = L[:, None] + n[:, None] * v[..., None]; H = h(Q[..., 0], Q[..., 1]); H = H + np.array([-.12, .10, .13, .14, .13, .10, -.12]); V = np.stack([Q[..., 0], H, Q[..., 1]], -1); i = np.arange(k * 7).reshape(k, 7); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1); ok = np.array([dans(*p) for p in (L[1:] + L[:-1]) / 2]); q = q[ok].reshape(-1, 4)
    if not len(q): return
    b = brume(Q[..., 0], Q[..., 1], 9, graine + 3) * .5 + brume(Q[..., 0], Q[..., 1], 3, graine + 4) * .5; C = coul(teinte) * (1 + .10 * b)[..., None]; C[:, [0, 6]] = coul('CDB48A'); m.ajouter('Terre', V, np.tile(Y, (k * 7, 1)), np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]], teinte=C.reshape(-1, 3), uv=V.reshape(-1, 3)[:, [0, 2]] * SERRE / 11)
    def trait(p, s, l, t, y):   # bande plate de p à s
        e = unite(s - p); w = np.array([-e[1], e[0]]) * l / 2; W = np.array([p - w, s - w, s + w, p + w]); m.ajouter('Lisse', np.c_[W[:, 0], h(W[:, 0], W[:, 1]) + y, W[:, 1]], [Y] * 4, [(0, 1, 2), (0, 2, 3)], teinte=t)
    for a in range(1, k - 2, 3):
        if ok[a] and g.random() < .86: trait(L[a], L[a + 1] + (L[a + 1] - L[a]) * g.uniform(-.1, .25), .42, 'E3BC55', .165)
    for _ in range(round(ok.sum() * .55)):   # fentes
        a = int(g.choice(np.nonzero(ok)[0])); p = L[a] + n[a] * g.uniform(-.42, .42) * larg; t = g.uniform(0, 2 * pi)
        for w in (.17, .13, .08): t += g.uniform(-.6, .6); s = p + np.array([cos(t), sin(t)]) * g.uniform(.8, 1.8); trait(p, s, w, '5F5C57', .16); p = s


def brins(m, X_, Z_, H, graine=0, r=(.45, .95), h=(.7, 1.5), teintes=('8FB84E', 'A9C660', '7FA944', 'C5CE78'), n=6):
    """Touffes d'herbe légères : quelques lames pliées, visibles des deux côtés."""
    g = np.random.default_rng(graine); V, N, C, T = [], [], [], []; k = 0
    for x, y, z in zip(X_, H, Z_):
        c = coul(teintes[int(g.integers(len(teintes)))]); R, h_ = g.uniform(*r), g.uniform(*h)
        for a in np.linspace(0, 2 * pi, n, endpoint=False) + g.uniform(0, 6): d = np.array([cos(a), 0, sin(a)]); q = np.array([-d[2], 0, d[0]]) * .16; o = np.array([x, y - .05, z]) + d * .12; f = g.uniform(.7, 1.1); P = [o - q, o + q, o + d * R * f * .5 + Y * h_ * f * .75, o + d * R * f * 1.1 + Y * h_ * f]; e = unite(np.array(d) * .3 + Y); V += P + P; N += [e] * 4 + [e] * 4; C += [c * .72, c * .72, c, c * 1.12] * 2; T += [(k, k + 1, k + 2), (k + 1, k + 3, k + 2)]; T += [(k + 4, k + 6, k + 5), (k + 5, k + 6, k + 7)]; k += 8
    P, Q, U, K, I = np.array(V), np.array(N), np.zeros((len(V), 2)), np.array(C), np.array(T); m.mat.setdefault('Lisse', []).append((P * m.e @ m.R.T + m.O, Q @ m.R.T, U + .5, np.clip(K, 0, 1.2), I))   # les deux faces regardent vers le haut : pas de remise à l'endroit


# ------------------------------------------------------------------ maisons
ENDUITS, CADRE = ('EFDCB4', 'E6CDA2', 'F2E3C2', 'DCC598'), 'DBCCAC'   # crépis du village, pierre autour des ouvertures


def malte(s):
    """Les couleurs d'une équipe, plus sourdes, pour les maisons du village."""
    return dict(s, murs=ENDUITS, **(dict(volets='4F7CA6', volets2='5E8F8C', porte='7D5A3A', store=('4F7CA6', 'F4E8CC')) if s['nom'] == 'Bleus' else dict(volets='A9523C', volets2='8C7048', porte='7A4A34', store=('B5533F', 'F4E8CC'))))


def toit_plat(m, q, y, teinte, poutres='nsoe'):
    """Toit en terrasse d'un étage : dalle, parapet, bouts de poutres."""
    m.bloc(q[0], q[1], y - 1, y, q[2], q[3]); terrasse(m, *q, y, 1.5, teinte)
    for c in 'nsoe': axe, w, sens, a, b = COTES[c](q); bande(m, axe, w, sens, a, b, y - .12, y + .28, .18, teinte=PIERRE, b=.08); c in poutres and poutres_rondes(m, axe, w, sens, a + .8, b - .8, y - 1.05)


COTES = dict(n=lambda q: ('x', q[2], -1, q[0], q[1]), s=lambda q: ('x', q[3], 1, q[0], q[1]), o=lambda q: ('z', q[0], -1, q[2], q[3]), e=lambda q: ('z', q[1], 1, q[2], q[3]))


def poutres_rondes(m, axe, w, sens, u0, u1, y, teinte='A9764A', saillie=1.1, pas=2.6, r=.26):
    """Bouts des poutres du toit, qui dépassent sous le parapet."""
    n = max(1, round((u1 - u0) / pas))
    with sur_mur(m, axe, w, sens) as f:
        for i in range(n): u = f(u0 + (u1 - u0) * (i + .5) / n); rond(m, u, y, -.1, r, saillie, 'Bois', eclaircir(teinte, .94 + .05 * (i % 3)), 7, .05, axe='z')


def coupole(m, x, y, z, r, mat='Crepi', teinte='FBF3E0', bandeau=PIERRE, boule_='E2B23A', aplat=.92, n=20):
    """Petite coupole sur son tambour."""
    tourner(m, [(r + .25, y), (r + .25, y + .5), (r + .02, y + .65)], 'Taille', bandeau, n); a = np.radians(np.linspace(0, 90, 7)); tourner(m, [(r * cos(t), y + .6 + r * aplat * sin(t)) for t in a], mat, teinte, n, lisse=60)
    tourner(m, [(.35, y + .5 + r * aplat), (.22, y + 1.1 + r * aplat), (0, y + 1.1 + r * aplat)], 'Taille', bandeau, 8); boule(m, x * 0, y + 1.35 + r * aplat, 0, .34, 'Metal', boule_, 9, 6)


def tourner_arc(m, P, z0, z1, ep, teinte, mat='Taille'):
    """Bandeau de pierre qui suit un arc (x, y), de z0 à z1, épais de ep vers le dehors."""
    P = np.asarray(P, float); d = unite(np.gradient(P, axis=0)); n = np.stack([d[:, 1], -d[:, 0]], 1); Q = P + n * ep; k = len(P); z0, z1 = sorted((z0, z1)); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    bande_ = lambda A, B, za, zb, N: m.ajouter(mat, np.r_[np.c_[A, np.full(k, za)], np.c_[B, np.full(k, zb)]], np.r_[N, N], np.r_[[(i, i + 1, i + 1 + k) for i in range(k - 1)], [(i, i + 1 + k, i + k) for i in range(k - 1)]], teinte=teinte, uv=np.r_[np.c_[s, np.zeros(k)], np.c_[s, np.full(k, abs(zb - za) + np.abs(B - A).max())]] / TUILE[mat])
    dehors = np.c_[n, np.zeros(k)]; bande_(Q, Q, z0, z1, dehors); bande_(P, Q, z1, z1, np.tile(Z, (k, 1))); bande_(P, Q, z0, z0, np.tile(-Z, (k, 1))); bande_(P, P, z0, z1, -dehors)


def grilles(m, trous, f):
    """Grilles de fer forgé devant les fenêtres marquées grille=True, dans sur_mur ; f : place d'une ouverture le long du mur."""
    for t in trous:
        if not t.k.get('grille'): continue
        u, l, y0, y1 = f(t.u), t.l / 2 + .12, t.y0 - .1, t.y1 + .12; fer = lambda *q: boite(m, *q, 'Metal', FER, 0)
        for x in np.linspace(-l, l, 5): fer(u + x - .06, u + x + .06, y0, y1, .29, .37)
        for y in (y0 + .25, (y0 + y1) / 2, y1 - .25): fer(u - l - .06, u + l + .06, y - .06, y + .06, .28, .39); [fer(u + e * l - .06, u + e * l + .06, y - .06, y + .06, -.05, .29) for e in (-1, 1)]


def logis(m, s, x0, x1, z0, z1, h, teinte='FBF1DC', y0=0., graine=0, portes=(), cotes='nsoe', aveugles='', mat='Crepi', parapet_=1.5, poutres='', etage=7., col=True, volets=None, fleurs=True, chaines=True, socle=1.6, eclats=2, bas=0.):
    """Maison cubique fermée, à toit plat : fenêtres réparties, portes données par (côté, place, teinte), pierres d'angle, parapet, bouts de poutres.
    cotes : façades à dessiner ; aveugles : celles sans fenêtre."""
    g = np.random.default_rng(graine); q = (x0, x1, z0, z1); etages = max(1, round((h - y0 - 1.5) / etage)); he = (h - y0) / etages; volets = volets or (s['volets'], s['volets2'])[graine % 2]; fl = ('E8506A', 'F2C23A', None, 'E0559A', None)
    for c in cotes:
        axe, w, sens, a, b = COTES[c](q); L = b - a; n = max(1, round(L / 6.2)); tr = []; P = [p for p in portes if p[0] == c]
        for _, u, *t in P: tr.append(fermee(u, 3.6, 7., 1.5, y0=y0, teinte=(t or [s['porte']])[0]))
        if c not in aveugles:
            for e in range(etages):
                for i in range(n):
                    u = a + L * (i + .5) / n; y = y0 + he * e + (3.0 if e == 0 else 2.0)
                    if any(abs(u - p[1]) < 4.4 for p in P) and e == 0 or g.random() < .12: continue
                    fer = g.random() < (.55 if e == 0 else .2); tr.append(fen(u, y, 2.4 if etages > 1 else 2.6, 3.5, s=s, volets=None if fer else volets, grille=fer, vitre=('vitre1', 'vitre2', 'vitre3')[int(g.integers(3))], fleurs=fl[int(g.integers(5))] if fleurs and not fer else None))
        for t in tr:
            if t.k.get('genre') == 'porte': t.y0, t.y1 = y0, y0 + 7.
        facade(m, axe, w, sens, 1.2, a, b, y0 - bas, h, teinte, tr, style=s, socle=0, mat=mat, graine=graine, eclats=eclats if L > 7 else 0, col=None, bouts='', cadre=CADRE)
        with sur_mur(m, axe, w, sens) as f: grilles(m, tr, f)
        if socle: bande(m, axe, w, sens, a, b, y0 - bas, y0 + socle, .22, 'Pierre', 'DDD0B6', [t for t in tr if t.y0 < y0 + socle], marge=.85, b=.14)
        if parapet_: bande(m, axe, w, sens, a, b, h - .15, h + .25, .18, teinte=PIERRE, b=.08)
        if c in poutres: poutres_rondes(m, axe, w, sens, a + .8, b - .8, h - 1.1)
    if chaines:
        for x, z, sx, sz, d in ((x0, z0, -1, -1, 'on'), (x1, z0, 1, -1, 'en'), (x1, z1, 1, 1, 'es'), (x0, z1, -1, 1, 'os')):
            if all(k in cotes for k in d): chaine(m, x, z, sx, sz, y0 + (socle or 0) * .9, h - .2, teinte=CADRE, a=1.5, b=.9, ep=.14, graine=graine)
    terrasse(m, *q, h, parapet_, teinte, mat, col=False)
    if col: m.bloc(x0, x1, y0 - bas, h, z0, z1, 'Slate'); parapets_col(m, *q, h, parapet_)


def terrasse(m, x0, x1, z0, z1, h, p=1.5, teinte='FBF1DC', mat='Crepi', trous=(), col=True, sol_=('Dalles', 'F3E6CC'), ep=.9, sans=''):
    """Toit plat : dallage et parapet arrondi. trous : passages (côté, début, fin)."""
    if sol_: sol(m, x0, x1, z0, z1, h, *sol_, xs=(x0 + ep + .8, x1 - ep - .8), zs=(z0 + ep + .8, z1 - ep - .8), col=None)
    if p:
        t = lambda c: [(a, b) for k, a, b in trous if k == c]; k = dict(h=p, teinte=teinte, mat=mat, larg=.12, chapeau='F8EBCF', col='Slate' if col else None)
        if 'n' not in sans: parapet(m, 'x', x0, x1, z0, z0 + ep, h, trous=t('n'), **k)
        if 's' not in sans: parapet(m, 'x', x0, x1, z1 - ep, z1, h, trous=t('s'), **k)
        if 'o' not in sans: parapet(m, 'z', z0 + ep, z1 - ep, x0, x0 + ep, h, trous=t('o'), **k)
        if 'e' not in sans: parapet(m, 'z', z0 + ep, z1 - ep, x1 - ep, x1, h, trous=t('e'), **k)


def parapets_col(m, x0, x1, z0, z1, h, p, ep=.9):
    if p: [m.bloc(*q, 'Slate') for q in ((x0, x1, h, h + p + .4, z0, z0 + ep), (x0, x1, h, h + p + .4, z1 - ep, z1), (x0, x0 + ep, h, h + p + .4, z0 + ep, z1 - ep), (x1 - ep, x1, h, h + p + .4, z0 + ep, z1 - ep))]


def fermee(u, l=3.6, h=7., arc=1.5, y0=0., **k): return Trou(u - l / 2, u + l / 2, y0, y0 + h, arc, genre='porte', plein=True, **k)
