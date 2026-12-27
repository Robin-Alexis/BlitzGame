"""Aperçu instantané d'un geste, sans Blender ni carte graphique : arme en formes seules, vraies mains lisses ; ce qui se traverse est en rouge.
   python vue_rapide.py <dossier masques> <sortie.jpg> <vues> <colonnes> Arme:Geste:t1,t2,... [Arme:Geste:t ...]
   vues : joueur, gauche, droite, dessous, dessus, avant (séparées par des virgules)"""
import sys, math
import numpy as np
from numba import njit
from PIL import Image, ImageDraw, ImageFont
import peau, volumes as V
from squelette import unite

COULEURS = {'Corps': (150, 156, 170), 'Chargeur': (214, 176, 70), 'Culasse': (120, 200, 190), 'Pompe': (176, 122, 74), 'Capot': (190, 140, 200), 'Barillet': (214, 176, 70)}
GANT = np.array([(228, 172, 134), (62, 112, 212), (44, 84, 172), (230, 180, 70), (52, 98, 200), (34, 42, 60)], float)  # peau, revers, manche, écrou, gant, ourlets
LUMIERE = np.array([-.35, -.55, .76])


@njit(cache=True)
def _peindre(S, Z, C, image, prof):
    """Triangles projetés S (n, 3, 2), profondeurs 1/y, couleurs."""
    H, L = prof.shape
    for q in range(S.shape[0]):
        ax, ay = S[q, 0]; bx, by = S[q, 1]; cx, cy = S[q, 2]; det = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
        if det == 0: continue
        for y in range(max(0, int(np.ceil(min(ay, by, cy)))), min(H - 1, int(np.floor(max(ay, by, cy)))) + 1):
            for x in range(max(0, int(np.ceil(min(ax, bx, cx)))), min(L - 1, int(np.floor(max(ax, bx, cx)))) + 1):
                u = ((x - ax) * (cy - ay) - (cx - ax) * (y - ay)) / det; v = ((bx - ax) * (y - ay) - (x - ax) * (by - ay)) / det
                if u >= 0 and v >= 0 and u + v <= 1:
                    z = Z[q, 0] * (1 - u - v) + Z[q, 1] * u + Z[q, 2] * v
                    if z > prof[y, x]: prof[y, x] = z; image[y, x] = C[q]


@njit(cache=True)
def _lisser(S, Z, N, C, l, image, prof):
    """Même chose avec des normales par sommet : surfaces rondes."""
    H, L = prof.shape
    for q in range(S.shape[0]):
        ax, ay = S[q, 0]; bx, by = S[q, 1]; cx, cy = S[q, 2]; det = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
        if det == 0: continue
        for y in range(max(0, int(np.ceil(min(ay, by, cy)))), min(H - 1, int(np.floor(max(ay, by, cy)))) + 1):
            for x in range(max(0, int(np.ceil(min(ax, bx, cx)))), min(L - 1, int(np.floor(max(ax, bx, cx)))) + 1):
                u = ((x - ax) * (cy - ay) - (cx - ax) * (y - ay)) / det; v = ((bx - ax) * (y - ay) - (x - ax) * (by - ay)) / det
                if u >= 0 and v >= 0 and u + v <= 1:
                    w = 1 - u - v; z = Z[q, 0] * w + Z[q, 1] * u + Z[q, 2] * v
                    if z > prof[y, x]:
                        n0, n1, n2 = N[q, 0, 0] * w + N[q, 1, 0] * u + N[q, 2, 0] * v, N[q, 0, 1] * w + N[q, 1, 1] * u + N[q, 2, 1] * v, N[q, 0, 2] * w + N[q, 1, 2] * u + N[q, 2, 2] * v; e = (n0 * l[0] + n1 * l[1] + n2 * l[2]) / (np.sqrt(n0 * n0 + n1 * n1 + n2 * n2) + 1e-9); prof[y, x] = z
                        for k in range(3): image[y, x, k] = min(C[q, k] * (.60 + .42 * max(e, -.6)), 255.)


def camera(vue, W, cible):
    """Matrice monde (caméra du joueur) -> œil, et focale (en demi-hauteurs)."""
    if vue == 'joueur': return np.eye(4), 1 / math.tan(math.radians(35))
    d = {'gauche': (-1, -.12, .12), 'droite': (1, -.12, .12), 'dessous': (-.35, -.3, -1), 'dessus': (-.3, -.35, 1), 'avant': (-.45, 1, .35)}[vue]; d = W[:3, :3] @ (np.array(d) / np.linalg.norm(d)); haut = W[:3, :3] @ np.array([0, 0, 1.] if vue not in ('dessous', 'dessus') else [0, 1., 0])
    av = -d; dr = np.cross(av, haut); dr /= np.linalg.norm(dr); ha = np.cross(dr, av); M = np.eye(4); M[0, :3], M[1, :3], M[2, :3] = dr, av, ha; M[:3, 3] = -M[:3, :3] @ (cible + d * 7); return M, 3.4


def image(scene, c, t, vue='joueur', L=480, H=270, cible=None, titre='', rouge=True):
    """Image d'un geste à l'instant t."""
    W = c.ecran(t); pieces = scene.visibles(c, t); M, f = camera(vue, W, W[:3, :3] @ np.array(cible if cible is not None else (0, .9, .5)) + W[:3, 3]); im = np.empty((H, L, 3)); im[:] = np.linspace(205, 235, H)[:, None, None] * np.array([.82, .92, 1.]); prof = np.full((H, L), 1 / 60.); oeil = np.linalg.inv(M)[:3, 3]

    def ecran(X): Y = X @ M[:3, :3].T + M[:3, 3]; y = np.maximum(Y[..., 1], .03); return Y[..., 1] > .03, np.stack([L / 2 + Y[..., 0] / y * f * H / 2, H / 2 - Y[..., 2] / y * f * H / 2], -1), 1 / y
    for k, A in pieces.items():
        X = scene.tri[k] @ np.linalg.inv(A)[:3, :3].T + np.linalg.inv(A)[:3, 3]; X = X @ W[:3, :3].T + W[:3, 3]; n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; vu, S, Z = ecran(X); g = vu.all(1) & ((n * (X.mean(1) - oeil)).sum(1) < 0); cl = (.55 + .45 * np.clip(n @ LUMIERE, -.6, 1))[:, None] * np.array(COULEURS.get(k, (200, 190, 150)), float)
        if g.any(): _peindre(S[g], Z[g], np.clip(cl[g], 0, 255), im, prof)
    for q in 'DG':
        if q == 'G' and not c.H['G'] and not c.f.get('gauche'): continue
        s = 1 if q == 'D' else -1; A = c.main_entiere(q, t)
        for P, F, N, _, B, surface in scene.gant:
            X, n = peau.plier(P * (s, 1, 1), N * (s, 1, 1), B, A, s); T = np.concatenate([F[:, :3], F[:, [0, 2, 3]]]); dedans = np.zeros(len(X), bool)
            if rouge:
                for p, I in pieces.items(): dedans |= V.lire(scene.vol[p], X, I) < -.05
            Y = X @ W[:3, :3].T + W[:3, 3]; vu, S, Z = ecran(Y); g = vu[T].all(1); cl = np.where(dedans[T].all(1)[:, None], (235, 40, 30), GANT[surface])
            if g.any(): _lisser(S[T[g]], Z[T[g]], (n @ W[:3, :3].T)[T[g]], cl[g].astype(float), LUMIERE, im, prof)
    r = Image.fromarray(im.astype(np.uint8))
    if titre: ImageDraw.Draw(r).text((5, 3), titre, font=ImageFont.truetype('arialbd.ttf', max(11, L // 34)), fill='white', stroke_width=2, stroke_fill='black')
    return r


def preparer(dossier, nom, mains=None):
    """Scène avec ses triangles, prête à dessiner."""
    from collisions_brigade import Scene
    s = Scene(dossier, nom, mains); s.tri = V.lire_maillages(dossier, nom)
    if not hasattr(s.mains, 'gant'): s.mains.gant = peau.charger(dossier)
    s.gant = s.mains.gant; return s


def planche(images, colonnes, sortie):
    L, H = images[0].size; P = Image.new('RGB', (L * colonnes, H * -(-len(images) // colonnes)), (30, 30, 30))
    for i, im in enumerate(images): P.paste(im, (i % colonnes * L, i // colonnes * H))
    P.save(sortie, quality=88); print('PLANCHE', sortie, P.size)


if __name__ == '__main__':
    from collisions_brigade import discret; discret()
    dossier, sortie, vues, colonnes, *quoi = sys.argv[1:]; ims = []; mains = V.Mains(dossier); scenes = {}
    for q in quoi:
        nom, geste, T = q.split(':'); s = scenes[nom] if nom in scenes else scenes.setdefault(nom, preparer(dossier, nom, mains)); c = s.clips[geste]
        for t in T.split(','):
            for v in vues.split(','): ims.append(image(s, c, min(float(t), c.duree), v, titre=f'{nom} {geste} {t} {v}'))
    planche(ims, int(colonnes), sortie)
