"""Vérifie une map sans Studio, à partir de ses volumes : ce qui est coincé, ce qui bouche un passage, où l'on peut aller à pied.
Lancer : blender -b -P carte_construire.py -- <map> --controle     puis     python carte_controle.py <map> [plan.png]

Contrôles : les deux moitiés sont bien les mêmes ; objets pris dans un mur ou l'un dans l'autre ; départs, trousses, mitrailleuses, zones, drapeaux et
colis au sol et au large ; tout est joignable à pied depuis les deux camps ; vols des tremplins dégagés ; objets qui ferment un passage ; trous dont on
ne ressort pas ; escaliers, bouts de rampes, mitrailleuses et tremplins, comme les essais du jeu (carte_essais.py) ; et, si la map vient d'être rangée
(--ranger), sols qui manquent à l'image et décor qui arrive au visage (carte_trous.py).

La moitié nord est la moitié sud tournée : on ne regarde donc que le sud, plus une bande au-delà du milieu (MARGE)."""
import os, sys, json, time
from math import radians, sin, cos, sqrt, hypot, ceil
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import breadth_first_order, dijkstra
from scipy.spatial import cKDTree
import carte_essais as ESSAIS
from carte_essais import GRAVITE, elan

ICI = os.path.dirname(os.path.abspath(__file__)); BRUT = os.path.join(ICI, '..', 'sortie', 'carte', 'brut')
PAS, RAYON, HAUT, MARCHE, SAUT = .5, .95, 5.1, 1.05, 7.6   # maille en studs ; corps du joueur, marche franchie en courant, saut
ALLURES = (22., 30.8)                                       # studs par seconde : en marchant, en courant (jeu/partage/Donnees)
MARGE = 60.                                                 # studs au nord du milieu
LOIN = 1000.
FRISE = 2.                                                  # studs² : ce qu'on tolère au visage, contre un mur (rebord, dossier de chaise)
COIN = 1.5                                                  # studs² : et au sol, là où le coin d'un volume dépasse à peine du terrain
tourne = lambda a: np.array([[cos(radians(a)), 0, sin(radians(a))], [0, 1, 0], [-sin(radians(a)), 0, cos(radians(a))]])


class Volume:
    """Un volume convexe : centre, demi-tailles, axes, et ses faces (normale, distance au centre)."""
    def __init__(s, v, nom, o=(0, 0, 0), a=0.):
        f, s.mat, x, y, z, l, h, p, *R = v; R = np.array(R, float).reshape(3, 3) if R else np.eye(3); T = tourne(a); s.nom, s.forme, s.R, s.c, s.e = nom, f, T @ R, T @ np.array([x, y, z]) + o, np.array([l, h, p]) / 2
        if f == 'R': n = np.array([0, p, -h]) / np.hypot(p, h); N, D = [(1, 0, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), n], [l / 2, l / 2, h / 2, p / 2, 0.]
        elif f == 'C': t = np.arange(12) * np.pi / 6; N, D = [(1, 0, 0), (-1, 0, 0), *((0, cos(q), sin(q)) for q in t)], [l / 2, l / 2, *[h / 2] * 12]
        elif f == 'S': N, D = zip(*[((cos(u) * cos(q), sin(u), cos(u) * sin(q)), l / 2) for u in np.linspace(-1.4, 1.4, 7) for q in np.arange(12) * np.pi / 6])
        else: N, D = [*np.eye(3), *-np.eye(3)], [*s.e, *s.e]
        s.N, s.D = np.array(N) @ s.R.T, np.array(D, float); s.b = np.abs(s.R) @ s.e

    def tranche(s, X, Z, r=0.):
        """Intervalle de hauteurs occupé au-dessus de chaque point (y0 > y1 : rien) ; r élargit le volume à l'horizontale."""
        y0, y1 = np.full(X.shape, -LOIN), np.full(X.shape, LOIN); vide = np.zeros(X.shape, bool)
        for n, d in zip(s.N, s.D):
            k = d + r * np.hypot(n[0], n[2]) - n[0] * (X - s.c[0]) - n[2] * (Z - s.c[2])
            if abs(n[1]) < 1e-6: vide |= k < 0
            elif n[1] > 0: y1 = np.minimum(y1, k / n[1])
            else: y0 = np.maximum(y0, k / n[1])
        y0[vide] = LOIN; y1[vide] = -LOIN; return y0 + s.c[1], y1 + s.c[1]

    def contient(s, P, r=0.): return ((P - s.c) @ s.N.T <= s.D + r).all(1)


def mordre(a, b):
    """De combien deux volumes, pris comme des boîtes, se pénètrent (négatif : ils ne se touchent pas)."""
    d = b.c - a.c
    if (np.abs(d) > a.b + b.b).any(): return -1.
    A = [*a.R.T, *b.R.T, *(np.cross(p, q) for p in a.R.T for q in b.R.T)]; m = LOIN
    for n in A:
        l = np.linalg.norm(n)
        if l > .05: n = n / l; m = min(m, np.abs(n @ a.R) @ a.e + np.abs(n @ b.R) @ b.e - abs(n @ d))
    return m


class Grille:
    """Les sols où l'on tient debout, maille par maille, et les passages de l'un à l'autre. cadre : x0, x1, z0, z1, en studs."""
    def __init__(s, volumes, cadre, rayon=RAYON):
        s.x0, s.z0 = cadre[0], cadre[2]; s.nx, s.nz = int((cadre[1] - cadre[0]) / PAS), int((cadre[3] - cadre[2]) / PAS); C = s.unir(volumes, 0.)
        cel, bas, haut = C; suite = np.r_[cel[1:] == cel[:-1], False]; s.cel, s.y = cel, haut; s.plafond = np.where(suite, np.r_[bas[1:], 0], LOIN); g = s.plafond - s.y > HAUT; s.cel, s.y, s.plafond = s.cel[g], s.y[g], s.plafond[g]
        cel, bas, haut = s.unir(volumes, rayon); cle = np.r_[cel * LOIN * 4 + haut, np.arange(s.nx * s.nz) * LOIN * 4 - LOIN]; fin = np.r_[np.where(np.r_[cel[1:] == cel[:-1], False], np.r_[bas[1:], 0], LOIN), np.full(s.nx * s.nz, LOIN)]   # trous libres du volume élargi
        premier = np.full(s.nx * s.nz, LOIN); np.minimum.at(premier, cel, bas); fin[-s.nx * s.nz:] = premier; o = np.argsort(cle); cle, fin = cle[o], fin[o]; k = np.searchsorted(cle, s.cel * LOIN * 4 + s.y + 2.2, 'right') - 1; libre = (cle[k] >= s.cel * LOIN * 4 - LOIN - 1) & (fin[k] >= s.y + HAUT); s.cel, s.y, s.plafond = s.cel[libre], s.y[libre], s.plafond[libre]
        s.debut = np.searchsorted(s.cel, np.arange(s.nx * s.nz + 1)); s.n = len(s.cel); s.i, s.j = s.cel // s.nz, s.cel % s.nz; s.X, s.Z = s.x0 + (s.i + .5) * PAS, s.z0 + (s.j + .5) * PAS

    def unir(s, volumes, r):
        """Volumes réunis, colonne par colonne : (colonne, bas, haut), triés."""
        K, A, B = [], [], []
        for v in volumes:
            i0, i1 = (np.array([v.c[0] - v.b[0] - r, v.c[0] + v.b[0] + r]) - s.x0) / PAS; j0, j1 = (np.array([v.c[2] - v.b[2] - r, v.c[2] + v.b[2] + r]) - s.z0) / PAS; i, j = np.arange(max(0, int(i0)), min(s.nx, int(i1) + 1)), np.arange(max(0, int(j0)), min(s.nz, int(j1) + 1))
            if not len(i) or not len(j): continue
            I, J = np.meshgrid(i, j, indexing='ij'); y0, y1 = v.tranche(s.x0 + (I + .5) * PAS, s.z0 + (J + .5) * PAS, r); g = y1 > y0; K.append((I * s.nz + J)[g]); A.append(y0[g]); B.append(y1[g])
        K, A, B = map(np.concatenate, (K, A, B)); o = np.lexsort((A, K)); K, A, B = K[o], A[o], B[o]; m = np.maximum.accumulate(B + K * LOIN * 4) - K * LOIN * 4; neuf = np.r_[True, (K[1:] != K[:-1]) | (A[1:] > m[:-1] + .02)]; g = np.flatnonzero(neuf); return K[g], A[g], np.maximum.reduceat(B, g)

    def liens(s, saut):
        """Graphe orienté des sols : marcher, tomber, et sauter si on le demande. Chaque lien porte sa longueur."""
        U, V, W = [], [], []
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1), *((a * k, b * k) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) for k in (2, 3, 4, 5) if saut)):
            loin = max(abs(di), abs(dj)) > 1; ok = (s.i + di >= 0) & (s.i + di < s.nx) & (s.j + dj >= 0) & (s.j + dj < s.nz); u = np.flatnonzero(ok); c = s.cel[u] + di * s.nz + dj; a, n = s.debut[c], s.debut[c + 1] - s.debut[c]
            for k in range(n.max()):
                g = n > k; p, q = u[g], a[g] + k; d = s.y[q] - s.y[p]; passe = (d > -90) & (s.plafond[q] > s.y[p] + HAUT) & (d <= (SAUT if saut else MARCHE)) & (s.plafond[p] > s.y[q] + HAUT)
                if loin: passe &= np.abs(d) > MARCHE
                U.append(p[passe].astype('i4')); V.append(q[passe].astype('i4')); W.append(np.full(len(U[-1]), hypot(di, dj) * PAS, 'f4'))
        return coo_matrix((np.concatenate(W), (np.concatenate(U), np.concatenate(V))), (s.n, s.n)).tocsr()

    def trouver(s, x, z, y, large=1.2):
        """Le sol le plus proche d'un point ; None s'il n'y en a pas à moins de « large » studs."""
        g = np.flatnonzero((np.abs(s.X - x) < large) & (np.abs(s.Z - z) < large) & (np.abs(s.y - y) < 1.6))
        return int(g[np.argmin(np.hypot(s.X[g] - x, s.Z[g] - z) + np.abs(s.y[g] - y))]) if len(g) else None

    def autour(s, x, z, y, large, haut=1.6): return np.flatnonzero((np.hypot(s.X - x, s.Z - z) < large) & (np.abs(s.y - y) < haut))

    def jumeaux(s, k):
        """Le même sol que chacun des sols k, dans l'autre moitié (-1 : hors de la grille, ou pas de sol)."""
        i, j = s.nx - 1 - s.i[k], int(round(-2 * s.z0 / PAS)) - 1 - s.j[k]; ok = (j >= 0) & (j < s.nz); c = np.where(ok, i * s.nz + j, 0) * LOIN * 4 + s.y[k]; cle = s.cel * LOIN * 4 + s.y; q = np.clip(np.searchsorted(cle, c), 1, s.n - 1); q = np.where(np.abs(cle[q] - c) < np.abs(cle[q - 1] - c), q, q - 1); return np.where(ok & (np.abs(cle[q] - c) < .3), q, -1)

    def atteindre(s, liens, depuis):
        r = np.zeros(s.n, bool)
        for d in depuis:
            if d is not None and not r[d]: r[breadth_first_order(liens, d, return_predecessors=False)] = True
        return r

    def contourner(s, liens, sauf, depuis):
        """Les sols que l'on atteint sans passer par ceux de « sauf »."""
        g = np.flatnonzero(~sauf); r = np.zeros(s.n, bool); r[g[breadth_first_order(liens[g][:, g], np.searchsorted(g, depuis), return_predecessors=False)]] = True; return r


def taches(G, choix, mini=5.):
    """Groupes de mailles voisines : (surface, x, z, y), du plus grand au plus petit."""
    from scipy.ndimage import label
    r = []; M = np.zeros((G.nx, G.nz), bool); M[G.i[choix], G.j[choix]] = True; L, n = label(M, np.ones((3, 3))); k = L[G.i[choix], G.j[choix]]; idx = np.flatnonzero(choix)
    for q in range(1, n + 1):
        g = idx[k == q]
        if len(g) * PAS ** 2 >= mini: r.append((len(g) * PAS ** 2, G.X[g].mean(), G.Z[g].mean(), G.y[g].mean()))
    return sorted(r, reverse=True)


def raccourcir(G, vu, chemin):
    """Longueur d'un chemin de la grille une fois tendu : en ligne droite partout où l'on peut marcher tout droit."""
    def droit(a, b):
        n = max(1, ceil(hypot(G.X[b] - G.X[a], G.Z[b] - G.Z[a]) / (PAS / 2))); y = G.y[a]
        for t in np.linspace(0, 1, n + 1)[1:]:
            c = int((G.X[a] + (G.X[b] - G.X[a]) * t - G.x0) / PAS) * G.nz + int((G.Z[a] + (G.Z[b] - G.Z[a]) * t - G.z0) / PAS); y = next((G.y[k] for k in range(G.debut[c], G.debut[c + 1]) if vu[k] and abs(G.y[k] - y) <= MARCHE), None)
            if y is None: return False
        return True
    k, long = 0, 0.
    while k < len(chemin) - 1: l = next((l for l in (*range(min(k + 480, len(chemin) - 1), k + 1, -16), k + 1) if l == k + 1 or droit(chemin[k], chemin[l]))); long += hypot(G.X[chemin[l]] - G.X[chemin[k]], G.Z[chemin[l]] - G.Z[chemin[k]]); k = l
    return long


def trajets(G, L, vu, R):
    """Les distances à pied qui font le rythme d'une partie : d'une base à l'autre, de la base à A, de A à B."""
    def depuis(a):
        d, avant = dijkstra(L, indices=a, return_predecessors=True)
        def vers(b):
            c = [b]
            while c[-1] != a: c.append(int(avant[c[-1]]))
            return raccourcir(G, vu, c[::-1])
        return d, vers
    (xp, zp), ((xa, za, ya), (xb, zb, yb)) = R['PORTES'][1], R['ZONES']; porte, A, B = G.trouver(xp, zp, 0, 3.), G.trouver(xa, za, ya, 3.), G.trouver(xb, zb, yb, 3.); d, vers = depuis(porte); ligne = np.flatnonzero((np.abs(G.Z) < PAS) & np.isfinite(d)); j = G.jumeaux(ligne); ligne, j = ligne[j >= 0], j[j >= 0]; k = int(np.argmin(d[ligne] + d[j]))
    for quoi, l in (('d\'une base à l\'autre', vers(ligne[k]) + vers(j[k])), ('de la base à A', vers(A)), ('de A à B', depuis(A)[1](B))): print(f'TRAJET {quoi} : {l:.0f} studs, {l / ALLURES[0]:.0f} s en marchant, {l / ALLURES[1]:.0f} s en courant')
    print(f'À VOL D\'OISEAU entre les portes des deux bases : {2 * hypot(xp, zp):.0f} studs')


def main(nom, image=None):
    t0 = time.time(); D = json.load(open(os.path.join(BRUT, nom, 'Controle.json'))); R = D['regles']; soucis = []; dire = lambda *q: (soucis.append(' '.join(map(str, q))), print('  -', *q)); une = lambda L, x: [q for i, q in enumerate(L) if not any(abs(p[x] + q[x]) + abs(p[x + 1] + q[x + 1]) < 1.2 and abs(p[x + 2] - q[x + 2]) < .5 for p in L[:i])]; f = lambda *v: '(' + ', '.join(f'{q:.1f}' for q in v) + ')'
    bati = [Volume(c, n) for n, _, L in D['batiments'] for c in L]; poses = [p for p in D['poses'] if abs(p[3] - D['stand']) > 400]; objets = []   # le stand de tir est à part, au large
    for n, x, y, z, a in poses:
        (lo, hi), cols = D['objets'][n]; lo, hi = np.array(lo), np.array(hi); c, t = (lo + hi) / 2, hi - lo; objets.append((n, (x, y, z), [Volume(q, n, (x, y, z), a) for q in cols], Volume(['B', 'Wood', *c, *np.maximum(t - .5, .1)], n, (x, y, z), a)))
    limites = [Volume(c, 'Limite') for c in D['limites']]; total = bati + [v for q in objets for v in q[2]]; C, B = np.array([v.c for v in total]), np.array([v.b for v in total]); d, k = cKDTree(C).query(C * (-1, 1, -1), 3); pareil = ((d < .15) & (np.abs(B[:, None] - B[k]) < .15).all(2)).any(1); print('OBJETS', len(objets), 'volumes', len(total), 'dont sols', sum(v.nom.startswith('Sol') for v in bati))
    if not pareil.all(): print('PAS PAREIL des deux côtés (décor seulement ?) :', *sorted({v.nom for v, p in zip(total, pareil) if not p}))
    lx, lz = max(np.abs(C[:, 0]) + B[:, 0]), max(np.abs(C[:, 2]) + B[:, 2]); cadre = (-ceil(lx) - 6., ceil(lx) + 6., -MARGE, ceil(lz) + 6.); ici = lambda V: [v for v in V if v.c[2] + v.b[2] > cadre[2]]; bati, limites, objets = ici(bati), ici(limites), [q for q in objets if q[1][2] > cadre[2] - 12]
    C = np.array([v.c for v in bati]); B = np.array([v.b for v in bati]); sols_ = np.array([v.nom.startswith('Sol') for v in bati])
    for i, (n, o, cols, boite) in enumerate(objets):
        if o[2] < -12: continue   # son jumeau est au sud
        pire = (0, '')
        for v in cols or [boite]:
            for k in np.flatnonzero((np.abs(C - v.c) < B + v.b).all(1) & ~sols_): m = mordre(v, bati[k]); pire = max(pire, (m, bati[k].nom))
        if pire[0] > .4: dire('coincé :', n, f(*o), 'dans', pire[1], f'de {pire[0]:.1f}')
        for n2, o2, cols2, boite2 in objets[:i]:
            if np.hypot(o[0] - o2[0], o[2] - o2[2]) < 24 and (m := max(mordre(a, b) for a in cols or [boite] for b in cols2 or [boite2])) > .4 and not (n.startswith('Muret') and n2.startswith('Muret')): dire('l\'un dans l\'autre :', n, f(*o), 'et', n2, f(*o2), f'de {m:.1f}')
    G = Grille(bati + limites + [v for q in objets for v in q[2]], cadre); nu = Grille(bati + limites, cadre); print('SOLS', G.n, round(time.time() - t0, 1), 's')
    L = G.liens(False); D0 = [G.trouver(x, z, 0) for x, z in R['DEPARTS']]; vu = G.atteindre(L, D0[:1]); k = np.flatnonzero(vu & (G.Z < MARGE)); j = G.jumeaux(k); vu_n = G.atteindre(L, j[j >= 0])   # du sud ; et du nord : il arrive par la bande du milieu, comme le sud chez lui
    libre = nu.atteindre(nu.liens(False), [nu.trouver(x, z, 0) for x, z in R['DEPARTS'][:1]])
    for d, (x, z) in zip(D0, R['DEPARTS']):
        if d is None or not vu[d]: dire('départ bouché', f(x, z))
    def joindre(quoi, x, z, y, large=2.):
        k = G.autour(x, z, y, large)
        if not len(k): dire(quoi, f(x, z, y), 'pas de sol libre'); return
        for v, camp in ((vu, 'sud'), (vu_n, 'nord')):
            if not v[k].any() and not (camp == 'nord' and z > R['PORTES'][0][1] - 2): dire(quoi, f(x, z, y), 'pas joignable à pied depuis le', camp)
    tous = bati + [v for q in objets if q[0] not in ('Tremplin',) for v in q[2]]; TC, TB = np.array([v.c for v in tous]), np.array([v.b for v in tous])
    def heurte(P, r):
        """Premier volume touché par une suite de points."""
        for k in np.flatnonzero((np.abs(TC[:, None] - P[None]) < TB[:, None] + r).all(2).any(1)):
            q = tous[k].contient(P, r)
            if q.any(): return tous[k].nom, P[np.flatnonzero(q)[0]]
    def gene(quoi, x, z, y):
        """Un joueur debout doit tenir là sans rien toucher (le même essai que jeu/tests/Cases/Carte_Test)."""
        corps = Volume(['B', 'Corps', x, y + 2.8, z, 2.2, 4.6, 2.2], 'Corps')
        for k in np.flatnonzero((np.abs(TC - corps.c) < TB + corps.b).all(1)):
            if mordre(corps, tous[k]) > .02: dire(quoi, f(x, z, y), 'touche', tous[k].nom); return
    def plante(quoi, x, z, y):
        """Le sol doit être juste sous la règle (le même essai que « pose » dans jeu/tests/Cases/Carte_Test)."""
        hauts = [h for v in tous if abs(v.c[0] - x) < v.b[0] + .01 and abs(v.c[2] - z) < v.b[2] + .01 for h in [float(v.tranche(np.array([x]), np.array([z]))[1][0])] if np.isfinite(h) and h < y + 1.5]; s = max(hauts, default=-99.)
        if abs(s - y) > .12: dire(quoi, f(x, z, y), f'sol à {s:.2f}')
    def au_large(quoi, x, z, y, rayon, part=1.):
        """Autour, il faut de la place où marcher : la part du disque qui est libre."""
        libres = vu[G.autour(x, z, y, rayon, .45 * rayon + 1.)].sum() * PAS ** 2 / (np.pi * rayon ** 2)
        if libres < part - .04: dire(quoi, f(x, z, y), f'à l\'étroit : {100 * libres:.0f} % de libre à {rayon:g} studs')
    [(joindre('trousse', *p), gene('trousse', *p), plante('trousse', *p)) for p in R['BONUS']]; [(gene('départ', x, z, 0), plante('départ', x, z, 0)) for x, z in R['DEPARTS']]; [joindre('porte', x, z, 0) for x, z in R['PORTES']]; joindre('stand', *R['STAND'], 0); [joindre('mitrailleuse', *q[:3], 3.) for q in R.get('MITRAILLEUSES') or []]
    for quoi, L_, rayon, part in (('zone', R.get('ZONES') or [], 12., .85), ('drapeau', [R['DRAPEAU']] if R.get('DRAPEAU') else [], 10., 1.), ('colis', R.get('COLIS') or [], 8., 1.), ('arrivée', R.get('SOLO') or [], 4., 1.)): [(joindre(quoi, *p), gene(quoi, *p), plante(quoi, *p), au_large(quoi, *p, rayon, part)) for p in L_]
    ciel = [(sg * x, sg * z, y) for x, z, y in R.get('COLIS') or [] for sg in (1, -1)]
    for i, (x, z, y) in enumerate(ciel):
        if i % 2 == 0 and any(v.c[1] + v.b[1] > y + 4 for v in tous if not v.nom.startswith('Sol') and hypot(max(abs(v.c[0] - x) - v.b[0], 0), max(abs(v.c[2] - z) - v.b[2], 0)) < 3): dire('colis', f(x, z, y), 'pas à ciel ouvert')
        if (e := min((hypot(x - a, z - b) for a, b, _ in ciel[:i]), default=99.)) < 60: dire('colis', f(x, z, y), f'à {e:.0f} studs d\'un autre')
    for x, z, y, a, b, c in R['TREMPLINS']:
        de, vers = np.array([x, y + 1.35, z]), np.array([a, b, c]); joindre('tremplin', x, z, y, 4.5); v, T, _ = elan(de, vers); t = np.linspace(0, T, 60)[:, None]; P = de + (vers - de) * [1, 0, 1] * t / T + np.array([0, 1, 0]) * (v * t - GRAVITE * t * t / 2); s = G.trouver(*vers[[0, 2]], vers[1], 1.5); print(f'TREMPLIN {f(x, z)} : {hypot(a - x, c - z):.0f} studs, {T:.1f} s, {P[:, 1].max() - y:.0f} studs de haut')
        if s is None: dire('tremplin', f(x, z), 'arrive ailleurs que sur un sol libre', f(*vers))
        for dy in (1.2, 4.2):
            q = heurte(P[:-3] + [0, dy, 0], .9)
            if q: dire('tremplin', f(x, z), 'touche', q[0], 'en', f(*q[1])); break
    lieu = ESSAIS.Lieu(tous); [dire(q) for q in (*ESSAIS.rampes(lieu), *ESSAIS.mitrailleuses(lieu, R.get('MITRAILLEUSES') or []), *ESSAIS.tremplins(lieu, R['TREMPLINS']))]
    LS = G.liens(True); porte = G.trouver(*R['PORTES'][1], 0, 3.)
    for v, p in ESSAIS.escaliers(lieu, R):   # chacun se prend par le bas, sans devoir le descendre d'abord
        dessus = (np.abs((np.stack([G.X, G.y, G.Z], 1) - v.c) @ v.R - [0, 3, 1.5]) < [v.e[0] + .5, v.e[1] + 3, v.e[2] - 1.5]).all(1); pied = G.autour(p[0], p[2], p[1], 2.5)
        if not any(G.contourner(l, dessus, porte)[pied].any() for l in (L, LS)): dire('escalier bouché en bas :', v.nom, f(*p))
    # ce que les objets ferment : des sols joignables sans eux, et plus avec eux
    k = np.flatnonzero(libre & (nu.y > R['EAU'] - 1)); cle = lambda g, k: g.cel[k] * 1e4 + np.round(g.y[k], 1); ferme = np.zeros(nu.n, bool); ferme[k] = ~np.isin(cle(nu, k), cle(G, vu))
    P = np.concatenate([v.c[None] for q in objets for v in q[2]]); E = np.concatenate([v.b[None] for q in objets for v in q[2]]); F = np.flatnonzero(ferme); dessous = np.zeros(len(F), bool)
    for p, e in zip(P, E): dessous |= (np.abs(nu.X[F] - p[0]) < e[0] + 1.6) & (np.abs(nu.Z[F] - p[2]) < e[2] + 1.6) & (np.abs(nu.y[F] - p[1]) < e[1] + 5.5)
    ferme[F[dessous]] = False
    for a, x, z, y in taches(nu, ferme, 6.): dire(f'passage fermé par des objets : {a:.0f} studs² vers', f(x, z), f'à y {y:.1f}')
    # trous : on y entre, on n'en sort pas, même en sautant ; au nord de la bande, on est chez l'autre
    la = G.atteindre(LS, D0); ailleurs = np.flatnonzero((G.Z < cadre[2] + 3 * PAS) & (vu | vu_n)); retour = G.atteindre(LS.T.tocsr(), [*D0, *ailleurs]); piege = la & ~retour & (G.y > R['EAU'] - 1.5) & (G.Z > 0)
    for a, x, z, y in taches(G, piege, 1.5): dire(f'trou sans sortie : {a:.0f} studs² vers', f(x, z), f'à y {y:.1f}')
    dehors = la & (G.Z > max(z for _, z in R['DEPARTS']) + 22); [dire(f'on sort de la map : {a:.0f} studs² vers', f(x, z), f'à y {y:.1f}') for a, x, z, y in taches(G, dehors, 2.)]
    dans = lambda g, q: (np.abs(g.X) < R[q][0]) & (np.abs(g.Z) < R[q][1]); baigne = la & (G.y < R['EAU'] - 2.) & dans(G, 'DEMI_ARENE') & ~dans(G, 'RIVAGE') & (G.Z > 0); [dire(f'mer où l\'on ne meurt pas : {a:.0f} studs² vers', f(x, z), f'à y {y:.1f}') for a, x, z, y in taches(G, baigne, 2.)]
    dossier = os.path.join(BRUT, nom); date = lambda f: os.path.getmtime(os.path.join(dossier, f)) if os.path.exists(os.path.join(dossier, f)) else 0.
    if date('Plan.json') >= date('Controle.json'):   # les mailles et les volumes sont de la même construction
        import carte_trous; pieces = bati + limites + [v for q in objets for v in q[2]]; tout = Grille(pieces, cadre, 0.); c, _, h = tout.unir([v for v in pieces if v.mat == 'WoodPlanks'] or pieces[:1], 0.); cle = lambda c, y: c * 1e4 + np.round(y, 1); bois = np.isin(cle(tout.cel, tout.y), cle(c, h))
        sans, fentes, visage = carte_trous.chercher(dossier, G, vu & (G.y > R['EAU']) & (G.Z > -4) & (dans(G, 'DEMI_ARENE') | (G.y > R['EAU'] + 1)), tout, tout.unir(pieces, 0.), PAS, bois)
        [dire(f'sol qu\'on ne voit pas : {a:.1f} studs² vers', f(x, z), f'à y {y:.1f}') for a, x, z, y in une(taches(tout, sans, COIN), 1)]; [dire(f'fente entre deux sols : {l:.0f} studs vers', f(x, z), f'à y {y:.2f}') for l, x, z, y in une(fentes, 1)]
        [dire(f'décor au visage : {n}, {a:.1f} studs² vers', f(x, z), f'à y {y:.1f}') for a, n, x, z, y in une(sorted(((a, n, x, z, y) for n, q in visage for a, x, z, y in taches(G, q, FRISE)), reverse=True), 2)]
    if R.get('ZONES'): trajets(G, L, vu, R)
    A = vu & (G.Z > 0); print('À PIED', round(2 * A.sum() * PAS ** 2), 'studs² en tout,', round(100 * A.sum() / max(1, (libre & (nu.Z > 0)).sum())), '% de ce que la map offre sans objets ; en sautant', round(2 * (la & (G.Z > 0)).sum() * PAS ** 2)); print('PLUS HAUT SOL', f'à pied y {G.y[vu].max():.1f}, en sautant y {G.y[la].max():.1f}'); print('SOUCIS', len(soucis), round(time.time() - t0, 1), 's')
    if image:
        from PIL import Image
        I = np.zeros((G.nz, G.nx, 3), 'u1') + 40; o = np.argsort(G.y); t = np.clip((G.y[o] + 4) / 46, 0, 1)[:, None]; I[G.j[o], G.i[o]] = np.where(vu[o][:, None], (1 - t) * [70, 150, 90] + t * [250, 235, 130], np.where(la[o][:, None], (1 - t) * [70, 90, 190] + t * [190, 170, 250], [120, 60, 60])); im = Image.fromarray(I); im.resize((im.width * 2, im.height * 2), Image.NEAREST).save(image)
    return soucis


if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else 'PortBoulon', *sys.argv[2:3])
