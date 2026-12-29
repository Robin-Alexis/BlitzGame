"""Cherche ce qui se verrait mal en jouant, partout où l'on marche : un sol qui n'est pas dessiné, deux dalles à des hauteurs différentes sans rien
entre elles (on voit la mer par la fente), un décor que l'on traverse avec la tête (bannière trop basse, feuillage, bac à fleurs trop épais).
Appelé par carte_controle.py, sur les mailles rangées par « carte_construire.py --ranger »."""
import os, json, struct
from math import radians, sin, cos
import numpy as np
from numba import njit

FIN = 4                     # essais par maille de la grille, dans chaque sens : on trouve toute fente plus large que PAS / FIN
DESSOUS, DESSUS = 1.2, 3.   # studs : de combien le dessin peut s'écarter du volume ; au pied d'un mur, une plinthe peut cacher le sol
COUTURE = (.006, .35)       # studs : décalage entre deux dalles où l'on cherche une fente
AUTOUR = 3                  # mailles : jusqu'où l'on regarde autour des endroits où l'on marche
VISAGE = (2.3, 5.)          # studs au-dessus du sol : du ventre au sommet du crâne, là où un décor que rien n'arrête finit dans les yeux
GRAIN = .2                  # studs : écart entre les points d'un triangle quand on cherche ce qui arrive au visage
TRAVERSER = b'Cascade', b'Lave'     # les matières faites pour qu'on passe au travers : l'eau qui tombe, la lave où l'on brûle


def mailles(chemin):
    """Sommets et triangles d'un modèle, toutes matières réunies (format : voir carte_construire) ; puis, pour chaque triangle, s'il se traverse."""
    d = open(chemin, 'rb').read(); k, V, T, base, E = 1, [], [], 0, []
    for _ in range(d[0]):
        nom = d[k + 1:k + 1 + d[k]]; k += 1 + d[k]; nv, nt, *f = struct.unpack_from('<II8f', d, k); k += 40; c, t = np.array(f[:3]), np.array(f[3:6])
        V.append(np.frombuffer(d, '<u2', 3 * nv, k).reshape(3, nv).T / 65535 * t + c - t / 2); k += 16 * nv   # position, normale, image, teinte
        T.append(np.frombuffer(d, '<u2', 3 * nt, k).reshape(3, nt).T.astype(np.int64) + base); k += 6 * nt; base += nv; E.append(np.full(nt, nom in TRAVERSER))
    return np.concatenate(V), np.concatenate(T), np.concatenate(E)


def triangles(dossier):
    """Tous les triangles des bâtiments et des objets posés, là où ils sont sur la map ; pour chacun, le numéro de sa pièce ; les noms des pièces ; et s'il se traverse."""
    plan = json.load(open(os.path.join(dossier, 'Plan.json'))); connus, r, noms, eau = {}, [], [], []
    for n, x, y, z, a in [(n, 0, 0, 0, a) for n, a in plan['batiments']] + plan['poses']:
        if n not in connus: connus[n] = mailles(os.path.join(dossier, n + '.bin'))
        V, T, E = connus[n]; eau.append(E); c, s = cos(radians(a)), sin(radians(a)); r.append((V @ np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]).T + (x, y, z))[T]); noms.append(n)
    return np.concatenate(r), np.repeat(np.arange(len(r)), [len(t) for t in r]), noms, np.concatenate(eau)


@njit(cache=True)
def pentes(debut, y, nx, nz, pas):
    """De combien un sol penche : 1 à plat, 2 à 60 degrés et plus. Une marche n'est pas une pente : il faut que ça monte d'un côté et descende de l'autre."""
    r = np.ones(len(y))
    for c in range(nx * nz):
        i, j = c // nz, c % nz
        for s in range(debut[c], debut[c + 1]):
            p = 0.
            for di, dj in ((1, 0), (0, 1)):
                e = [0., 0.]
                for k, g in enumerate((-1, 1)):
                    a, b = i + g * di, j + g * dj
                    if not (0 <= a < nx and 0 <= b < nz): continue
                    for q in range(debut[a * nz + b], debut[a * nz + b + 1]):
                        if abs(y[q] - y[s]) < 3.: e[k] = g * (y[q] - y[s])
                if e[0] * e[1] > 0: p += min(abs(e[0]), abs(e[1])) ** 2
            r[s] = min(2., np.sqrt(1 + p / pas ** 2))
    return r


@njit(cache=True)
def dessiner(tri, x0, z0, pas, nx, nz, fin, debut, y, dessous, dessus):
    """Ce que l'on voit de chaque sol de la grille, en fin × fin points par maille : la plus haute surface, pas plus de « dessus » studs plus haut,
    ni de « dessous » plus bas ; nan s'il n'y en a pas."""
    vu = np.full((len(y), fin * fin), np.nan); p = pas / fin
    for t in range(len(tri)):
        a, b, c = tri[t]; ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]; vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        n0, n1, n2 = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
        if n1 <= .15 * np.sqrt(n0 * n0 + n1 * n1 + n2 * n2) or n1 < 1e-9: continue       # de côté, ou vu de dessous
        i0, i1 = max(0, int((min(a[0], b[0], c[0]) - x0) / p - .5)), min(nx * fin - 1, int((max(a[0], b[0], c[0]) - x0) / p + .5))
        j0, j1 = max(0, int((min(a[2], b[2], c[2]) - z0) / p - .5)), min(nz * fin - 1, int((max(a[2], b[2], c[2]) - z0) / p + .5))
        for i in range(i0, i1 + 1):
            X = x0 + (i + .5) * p - a[0]
            for j in range(j0, j1 + 1):
                Z = z0 + (j + .5) * p - a[2]; k = (uz * X - ux * Z) / n1; l = (vx * Z - vz * X) / n1
                if k < -1e-3 or l < -1e-3 or k + l > 1.001: continue       # deux mailles voisines, arrondies chacune de son côté, se joignent à deux millièmes près
                h = a[1] + l * uy + k * vy; m = (i // fin) * nz + j // fin; q = (i % fin) * fin + j % fin
                for s in range(debut[m], debut[m + 1]):
                    if -dessous[s] < h - y[s] < dessus[s] and not h <= vu[s, q]: vu[s, q] = h
    return vu


@njit(cache=True)
def barrees(tri, x0, z0, pas, nx, nz, cases, cel, sens, haut, dessous):
    """Pour chaque couture (maille basse, sens vers la haute, hauteur entre les deux), dit si une face la ferme, ou si le sol le plus bas (hauteur
    « dessous ») continue sous l'autre, comme sous un tapis. cases : première couture de chaque maille."""
    r = np.zeros(len(cel), np.bool_)
    for t in range(len(tri)):
        a, b, c = tri[t]; bas, sommet = min(a[1], b[1], c[1]), max(a[1], b[1], c[1])
        i0, i1 = max(0, int((min(a[0], b[0], c[0]) - x0) / pas - 1.5)), min(nx - 1, int((max(a[0], b[0], c[0]) - x0) / pas + 1.5))
        j0, j1 = max(0, int((min(a[2], b[2], c[2]) - z0) / pas - 1.5)), min(nz - 1, int((max(a[2], b[2], c[2]) - z0) / pas + 1.5))
        if (i1 - i0) * (j1 - j0) > 40000: continue
        for i in range(i0, i1 + 1):
            for j in range(j0, j1 + 1):
                for s in range(cases[i * nz + j], cases[i * nz + j + 1]):
                    if r[s]: continue
                    e = 0 if sens[s] < 2 else 2; f = 2 - e; g = 1. if sens[s] % 2 == 0 else -1.                  # e : axe du regard, f : l'autre
                    P = (x0 + (i + .5) * pas, 0., z0 + (j + .5) * pas); O, F = P[e], P[f]; H = haut[s]
                    d = (b[f] - a[f]) * (c[e] - a[e]) - (c[f] - a[f]) * (b[e] - a[e])
                    if abs(d) > 1e-9 and bas - .01 < dessous[s] < sommet + .01:
                        o = O + g * pas; k = ((F - a[f]) * (c[e] - a[e]) - (c[f] - a[f]) * (o - a[e])) / d; l = ((b[f] - a[f]) * (o - a[e]) - (F - a[f]) * (b[e] - a[e])) / d
                        if k > -1e-3 and l > -1e-3 and k + l < 1.001 and abs(a[1] + k * (b[1] - a[1]) + l * (c[1] - a[1]) - dessous[s]) < .02: r[s] = True; continue
                    if H < bas or H > sommet: continue
                    d = (b[f] - a[f]) * (c[1] - a[1]) - (c[f] - a[f]) * (b[1] - a[1])
                    if abs(d) < 1e-12: continue
                    k = ((F - a[f]) * (c[1] - a[1]) - (c[f] - a[f]) * (H - a[1])) / d; l = ((b[f] - a[f]) * (H - a[1]) - (F - a[f]) * (b[1] - a[1])) / d
                    if k < -1e-3 or l < -1e-3 or k + l > 1.001: continue
                    x = a[e] + k * (b[e] - a[e]) + l * (c[e] - a[e])
                    if -.02 < (x - O) * g < pas + .02: r[s] = True
    return r


@njit(cache=True)
def a_regarder(debut, y, nx, nz, da, ya, dv, bas, haut):
    """Parmi les sols (debut, y), ceux qu'un joueur a sous les yeux : tout près d'un endroit où il marche (da, ya), et pas au bord d'un vide
    (une maille au bord d'une terrasse dépasse dans le vide). dv, bas, haut : ce qui est plein dans chaque colonne.
    Rend le nombre de points qui doivent manquer pour que ce soit un trou, ou 0 : contre un mur, la moitié d'une maille peut être dedans."""
    r = np.zeros(len(y), np.int64)
    for c in range(nx * nz):
        i, j = c // nz, c % nz
        for s in range(debut[c], debut[c + 1]):
            pres, bord, mur = False, False, False
            for a in range(max(0, i - AUTOUR), min(nx, i + AUTOUR + 1)):
                for b in range(max(0, j - AUTOUR), min(nz, j + AUTOUR + 1)):
                    for k in range(da[a * nz + b], da[a * nz + b + 1]): pres |= abs(ya[k] - y[s]) < .6
            for a in range(max(0, i - 1), min(nx, i + 2)):
                for b in range(max(0, j - 1), min(nz, j + 2)):
                    plein = False
                    for k in range(dv[a * nz + b], dv[a * nz + b + 1]): plein |= bas[k] < y[s] + .1 and haut[k] > y[s] - .6; mur |= bas[k] < y[s] + DESSOUS and haut[k] > y[s] + DESSOUS
                    bord |= not plein
            if pres and not bord: r[s] = FIN * FIN // 2 + 1 if mur else FIN
    return r


@njit(cache=True)
def derriere(tri, debut, y, vu, x0, z0, pas, nx, nz, quels):
    """Parmi les sols « quels », là où un corps ne tient pas, ceux que la paroi dessinée cache : une roche bombe toujours un peu devant son volume. Elle
    monte juste à côté, ou elle coupe le sol à moins d'un stud."""
    r = np.zeros(len(quels), np.bool_)
    for n in range(len(quels)):
        s = quels[n]; c = np.searchsorted(debut, s, 'right') - 1; i, j = c // nz, c % nz
        for a in range(max(0, i - 2), min(nx, i + 3)):
            for b in range(max(0, j - 2), min(nz, j + 3)):
                for q in range(debut[a * nz + b], debut[a * nz + b + 1]):
                    if abs(y[q] - y[s]) < .6:
                        for h in vu[q]: r[n] |= h - y[q] > 1.
        X, Z, H = x0 + (i + .5) * pas, z0 + (j + .5) * pas, y[s] + .3
        for t in range(len(tri)):
            if r[n]: break
            a, b, c_ = tri[t]
            if min(a[1], b[1], c_[1]) < H < max(a[1], b[1], c_[1]): r[n] = min(a[0], b[0], c_[0]) < X + 1 and max(a[0], b[0], c_[0]) > X - 1 and min(a[2], b[2], c_[2]) < Z + 1 and max(a[2], b[2], c_[2]) > Z - 1
    return r


@njit(cache=True)
def coutures(debut, y, nx, nz, choix, vu):
    """Mailles voisines au même niveau pour les pieds, mais pas pour les yeux : (maille basse, sens vers la haute, hauteur entre les deux, hauteur basse)."""
    r = []
    for c in range(nx * nz):
        i, j = c // nz, c % nz
        for s in range(debut[c], debut[c + 1]):
            if not choix[s] or not vu[s].max() - vu[s].min() < .004: continue
            for sens in range(4):
                a, b = i + (1, -1, 0, 0)[sens], j + (0, 0, 1, -1)[sens]
                if not (0 <= a < nx and 0 <= b < nz): continue
                for q in range(debut[a * nz + b], debut[a * nz + b + 1]):
                    if choix[q] and abs(y[q] - y[s]) < .1 and vu[q].max() - vu[q].min() < .004 and COUTURE[0] < vu[q, 0] - vu[s, 0] < COUTURE[1]: r.append((c, sens, (vu[s, 0] + vu[q, 0]) / 2, vu[s, 0]))
    return r


@njit(cache=True)
def au_visage(tri, x0, z0, pas, nx, nz, debut, y, marche):
    """Pour chaque sol où l'on marche, le dernier triangle dessiné à hauteur du visage (VISAGE) ; -1 s'il n'y en a pas."""
    r = np.full(len(y), -1)
    for t in range(len(tri)):
        a, b, c = tri[t]
        if max(a[0], b[0], c[0]) < x0 or min(a[0], b[0], c[0]) > x0 + nx * pas or max(a[2], b[2], c[2]) < z0 or min(a[2], b[2], c[2]) > z0 + nz * pas: continue
        u, v = b - a, c - a; n = int(np.sqrt(max((u * u).sum(), (v * v).sum(), ((c - b) ** 2).sum())) / GRAIN) + 1
        for k in range(n + 1):
            for l in range(n + 1 - k):
                p = a + u * (k / n) + v * (l / n); i, j = int((p[0] - x0) / pas), int((p[2] - z0) / pas)
                if not (0 <= i < nx and 0 <= j < nz): continue
                for s in range(debut[i * nz + j], debut[i * nz + j + 1]):
                    if marche[s] and VISAGE[0] < p[1] - y[s] < VISAGE[1]: r[s] = t
    return r


def chercher(dossier, G, marche, sols, pleins, pas, planches):
    """« marche » : ceux des sols de la grille G où l'on va à pied. « sols » : la même grille, jusqu'au pied des murs ; « pleins » : (colonne, bas, haut) des
    volumes ; « planches » : ceux des « sols » faits de planches, où un jour entre deux planches n'est pas un trou. Rend ceux des « sols » qu'on ne voit pas, les fentes [(longueur, x, z, y), …], et ce qui arrive au visage [(pièce, sols de G où cela gêne), …]."""
    ranger = lambda c: np.searchsorted(c, np.arange(G.nx * G.nz + 1)); tri, piece, noms, eau = triangles(dossier); seuil = a_regarder(sols.debut, sols.y, G.nx, G.nz, ranger(G.cel[marche]), G.y[marche], ranger(pleins[0]), pleins[1], pleins[2]); seuil[planches & (seuil > 0)] = FIN * FIN
    cle = lambda g, m: g.cel[m] * 1e4 + np.round(g.y[m], 2); pied = np.isin(cle(sols, slice(None)), cle(G, marche)); bas = DESSOUS * pentes(sols.debut, sols.y, G.nx, G.nz, pas); vu = dessiner(tri, G.x0, G.z0, pas, G.nx, G.nz, FIN, sols.debut, sols.y, bas, np.where(pied, bas, DESSUS)); absent = np.isnan(vu)
    sans = (seuil > 0) & (absent.sum(1) >= seuil); q = np.flatnonzero(sans & ~pied); sans[q[derriere(tri, sols.debut, sols.y, vu, G.x0, G.z0, pas, G.nx, G.nz, q)]] = False; C = coutures(sols.debut, sols.y, G.nx, G.nz, (seuil > 0) & ~absent.any(1), vu)
    t = au_visage(tri[~eau], G.x0, G.z0, pas, G.nx, G.nz, G.debut, G.y, marche); q = np.where(t < 0, -1, piece[~eau][t]); visage = [(noms[k], q == k) for k in np.unique(q[q >= 0])]
    if not C: return sans, [], visage
    cel, sens, y, dessous = (np.array(v) for v in zip(*sorted(C))); ferme = barrees(tri, G.x0, G.z0, pas, G.nx, G.nz, ranger(cel), cel, sens, y, dessous); lignes = []
    for e, i, j, h in sorted((int(sens[k]), int(cel[k]) // G.nz, int(cel[k]) % G.nz, float(y[k])) for k in np.flatnonzero(~ferme)):   # bout à bout, elles font des lignes
        l = next((l for l in lignes if l[-1][0] == e and abs(l[-1][1] - i) + abs(l[-1][2] - j) == 1), None)
        if l: l.append((e, i, j, h))
        else: lignes.append([(e, i, j, h)])
    return sans, sorted(((len(l) * pas, *(np.mean([q[1:3] for q in l], 0) + .5) * pas + (G.x0, G.z0), l[0][3]) for l in lignes if len(l) > 1), reverse=True), visage
