"""Images d'un personnage, sans Blender ni carte graphique : soleil, ciel, ombres portées, dans n'importe quelle pose (python système).
   python vue_personnages.py <Classe[,Classe...]> <sortie.jpg> <vues> [equipe=Bleus,Rouges] [pose=debout] [taille=420x760] [colonnes=4] [mode=peint|argile|pieces]
                             [donnees=<dossier>] [fin=1.5] [seulement=peau,oeil...]
   vues : nom ou angle:hauteur:distance:cible (degrés, degrés, studs, hauteur visée) ; noms : face, quart, dos, profil, visage, visage_quart, loin
Sans « donnees », le personnage est dessiné tout de suite depuis ses formes (« seulement » = quelques pièces, pour aller vite) ; avec, on relit le modèle
et les images rangés pour le jeu."""
import sys
import numpy as np
from math import pi
from numba import njit, prange
from PIL import Image, ImageDraw, ImageFont
import personnages as M, peinture_personnages as T
from personnages import OS
from squelette import tourner, unite

VUES = {'face': (0, 4, 13.5, -.35), 'quart': (-32, 6, 13.5, -.35), 'quart2': (32, 6, 13.5, -.35), 'dos': (180, 6, 13.5, -.35), 'dos_quart': (148, 8, 13.5, -.35), 'profil': (-90, 4, 13.5, -.35), 'visage': (0, 0, 2.9, 1.62), 'visage_quart': (-35, 3, 2.9, 1.62), 'visage_profil': (-90, 0, 2.9, 1.62), 'visage_dos': (150, 6, 3.2, 1.62), 'buste': (-24, 4, 6.2, 1.05), 'loin': (-25, 8, 40, -.35)}
SOLEIL = unite((-.46, .78, -.62)); CIEL, TERRE = np.array([.50, .56, .66]), np.array([.30, .29, .30]); PLEIN = np.array([1.02, .97, .90]) * .78
R = lambda x=0, y=0, z=0: tourner((0, 0, np.radians(z))) @ tourner((0, np.radians(y), 0)) @ tourner((np.radians(x), 0, 0))


# ---------------------------------------------------------------- poses (rotations autour de chaque articulation, corps debout bras pendants)
def _pose(droite=(), gauche=(), jd=(), jg=(), tete=None, torse=None, place=None):
    p = {}
    for c, l in (('Right', droite), ('Left', gauche)): p.update({c + k: r for k, r in zip(M.MEMBRES[:3], l)})
    for c, l in (('Right', jd), ('Left', jg)): p.update({c + k: r for k, r in zip(M.MEMBRES[3:], l)})
    if tete is not None: p['Head'] = tete
    if torse is not None: p['UpperTorso'] = torse
    if place is not None: p['place'] = place
    return p


POSES = {
    'modele': 'modelee',
    'debout': _pose((R(2, 0, -5), R(26, 0, -7), R()), (R(2, 0, 5), R(26, 0, 7), R()), (R(0, 0, 3), R(), R(0, 0, -3)), (R(0, 0, -3), R(), R(0, 0, 3))),
    'droit': _pose((R(0, 0, 0),), (R(0, 0, 0),)),
    'tir': _pose((R(38, 0, 22) , R(72, 0, -38), R(-20, 0, 8)), (R(62, 0, 16), R(46, 0, 34), R(-10, 0, 0)), (R(-8, 0, 4), R(-12), R(6)), (R(16, 0, -4), R(-20), R(6)), R(-4, 6, 0), R(-4, -16, 0)),
    'heros': _pose((R(18, 0, 26), R(62, 0, -52), R(0, 0, 0)), (R(-6, 0, -20), R(30, 0, 8), R(0, 0, 0)), (R(0, 0, 5),), (R(0, 0, -5),), R(0, -8, 0), R(0, 6, 0)),
    'course': _pose((R(-46, 0, 14), R(88, 0, 0), R()), (R(52, 0, -10), R(92, 0, 0), R()), (R(58), R(-52), R(8)), (R(-30), R(-46), R(20)), R(6), R(-14, 8, 0)),
    'coude': _pose((R(30, 0, 10), R(140, 0, 0), R()), (R(80, 0, 0), R(140, 0, 0), R())),
    'genou': _pose((R(0, 0, 20), R(30), R()), (R(0, 0, -20), R(30), R()), (R(95), R(-150), R()), (R(-10), R(-150), R(20)), place=(0, 0, 0)),
    'epaule': _pose((R(0, 0, 150), R(20), R()), (R(165, 0, 0), R(10), R())),
    'accroupi': _pose((R(45, 0, 10), R(60, 0, -30), R()), (R(50, 0, -5), R(50, 0, 30), R()), (R(100, 0, 8), R(-125), R(25)), (R(35, 0, -8), R(-130), R(40)), R(0), R(-15), (0, -1.0, 0)),
}


# ---------------------------------------------------------------- tracé
@njit(cache=True, parallel=True)
def _tramer(S, W, H, L):
    """Triangles projetés S (n, 3, 2) et 1/profondeur W (n, 3) : pour chaque point de l'image, triangle vu et ses coordonnées."""
    prof = np.zeros((H, L)); num = np.full((H, L), -1, np.int32); bar = np.zeros((H, L, 2), np.float32); n = 32
    for b in prange(n):
        h0, h1 = b * H // n, (b + 1) * H // n
        for q in range(len(S)):
            ax, ay = S[q, 0]; bx, by = S[q, 1]; cx, cy = S[q, 2]; y0 = max(h0, int(np.ceil(min(ay, by, cy)))); y1 = min(h1 - 1, int(np.floor(max(ay, by, cy))))
            if y0 > y1: continue
            det = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
            if abs(det) < 1e-12: continue
            x0 = max(0, int(np.ceil(min(ax, bx, cx)))); x1 = min(L - 1, int(np.floor(max(ax, bx, cx))))
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    u = ((x - ax) * (cy - ay) - (cx - ax) * (y - ay)) / det; v = ((bx - ax) * (y - ay) - (x - ax) * (by - ay)) / det
                    if u >= 0 and v >= 0 and u + v <= 1:
                        t = 1 - u - v; w = W[q, 0] * t + W[q, 1] * u + W[q, 2] * v
                        if w > prof[y, x]: prof[y, x] = w; num[y, x] = q; bar[y, x, 0] = W[q, 1] * u / w; bar[y, x, 1] = W[q, 2] * v / w
    return prof, num, bar


@njit(cache=True, parallel=True)
def _ombre(X, prof, biais, flou):
    """Part de soleil reçue : X = place dans l'image vue du soleil (colonne, ligne, profondeur)."""
    r = np.empty(len(X)); H, L = prof.shape
    for i in prange(len(X)):
        s = 0.; n = 0
        for a in range(-flou, flou + 1):
            for b in range(-flou, flou + 1):
                x, y = int(X[i, 0] + a * 1.6), int(X[i, 1] + b * 1.6); n += 1
                if x < 0 or y < 0 or x >= L or y >= H or prof[y, x] <= X[i, 2] + biais: s += 1
        r[i] = s / n
    return r


class Scene:
    """Un personnage prêt à être photographié : pièces maillées, poids, lumière douce."""
    def __init__(s, classe, fin=1.4, donnees=None, seulement=None):
        s.classe, s.donnees, s.module = classe, donnees, M.charger(classe); s.o = s.module.OSSATURE; P, N, W, F, S, C = [], [], [], [], [], []; n = 0
        if donnees: s.texte = __import__('ranger_personnages').relire(donnees, classe); s.P, s.N, s.F, s.W, s.uv = (s.texte[k] for k in ('P', 'N', 'F', 'W', 'uv')); s.P = s.P / s.o.echelle; s.S = np.zeros(len(s.F), int); s.C = np.ones(len(s.F)); return
        r = M.fabriquer([p for p in s.module.pieces() if not seulement or p.nom in seulement or not p.peindre], fin); s.pieces = [x[0] for x in r]; lumiere = T.Lumiere(r); A = []
        for i, (p, V, f, no) in enumerate(r):
            w = s.o.poids_piece(p, V); l = np.maximum(lumiere(V, no), p.jour)
            for c in ((1, -1) if p.double else (1,)):
                v, g, m = (V, f, no) if c > 0 else M.symetrique(V, f, no); P.append(v); N.append(m); W.append(w if c > 0 else w[:, M.GAUCHE]); F.append(g + n); S.append(np.full(len(g), i)); C.append(np.full(len(g), c)); A.append(l); n += len(v)
        s.P, s.N, s.W, s.F, s.S, s.C, s.A = (np.concatenate(x) for x in (P, N, W, F, S, C, A)); print('SCENE', classe, len(s.F), 'triangles fins', flush=True)

    def couleurs(s, P, N, tri, bar, equipe, mode):
        """Couleur (0 à 1, telle que peinte) des points vus."""
        if s.donnees: uv = (s.uv[s.F[tri]] * np.stack([1 - bar.sum(1), bar[:, 0], bar[:, 1]], 1)[:, :, None]).sum(1); return T.echantillon(s.texte[equipe], uv)
        X = np.full((len(P), 3), .72); A = (s.A[s.F[tri]] * np.stack([1 - bar.sum(1), bar[:, 0], bar[:, 1]], 1)).sum(1)
        for i, p in enumerate(s.pieces):
            q = np.flatnonzero(s.S[tri] == i)
            if not len(q): continue
            c = s.C[tri[q]][:, None] * (1, 0, 0) + (0, 1, 1); a, b = P[q] * c, N[q] * c
            if mode == 'pieces': X[q] = .35 + .6 * np.random.default_rng(i * 7 + 3).random(3)
            elif mode == 'argile': X[q] = (.74, .72, .70)
            if mode != 'peint': X[q] *= (.45 + .55 * A[q])[:, None]; continue
            X[q] = T.peindre_points(p, a, b, A[q], s.module, equipe)
        return X

    def places(s, pose):
        """Place de chaque os ; pose = un nom de POSES, ou les places elles-mêmes."""
        return pose if isinstance(pose, dict) else s.o.modele if pose == 'modele' else s.o.poser(POSES[pose])

    def photo(s, vue='face', pose='debout', equipe='Bleus', L=420, H=760, mode='peint', sur=2, sol=True, fond=None):
        a, h, d, y = VUES[vue] if vue in VUES else map(float, vue.split(':')); L, H = L * sur, H * sur; X, N = s.o.suivre(s.P, s.N, s.W, s.places(pose)); k = s.o.echelle; X = X * k; y *= k
        bas = X[:, 1].min() if pose in ('accroupi', 'genou') else M.SOL * k; F = s.F; n = len(F)
        if sol: q = np.array([[-40, bas, -40], [40, bas, -40], [40, bas, 40], [-40, bas, 40]], float); g = 24; u = np.linspace(-30, 30, g + 1); G = np.stack([np.repeat(u, g + 1), np.full((g + 1) ** 2, bas), np.tile(u, g + 1)], 1); i = (np.arange(g)[:, None] * (g + 1) + np.arange(g)).ravel(); F = np.concatenate([F, len(X) + np.stack([i, i + 1, i + g + 2], 1), len(X) + np.stack([i, i + g + 2, i + g + 1], 1)]); X = np.concatenate([X, G]); N = np.concatenate([N, np.tile([0, 1., 0], (len(G), 1))])
        t = np.radians(a); p = np.radians(h); vers = np.array([np.sin(t) * np.cos(p), np.sin(p), -np.cos(t) * np.cos(p)]); oeil = np.array([0, y, 0]) + vers * d; av = -vers; dr = unite(np.cross(av, (0, 1., 0))); ha = np.cross(dr, av); f = H / 2 / np.tan(np.radians(27 / 2)); Y = X - oeil; z = Y @ av; S = np.stack([L / 2 + (Y @ dr) / np.maximum(z, .05) * f, H / 2 - (Y @ ha) / np.maximum(z, .05) * f], 1)
        g = (z[F] > .1).all(1); K = np.flatnonzero(g); prof, num, bar = _tramer(S[F[K]], 1 / np.maximum(z[F[K]], .05), H, L); vu = num >= 0; tri = K[num[vu]]; b = bar[vu].astype(float); w = np.stack([1 - b.sum(1), b[:, 0], b[:, 1]], 1)[:, :, None]; x, no = (X[F[tri]] * w).sum(1), unite((N[F[tri]] * w).sum(1)); perso = tri < n
        so = SOLEIL; a1 = unite(np.cross(so, (0, 1., 0))); a2 = np.cross(a1, so); c = np.array([0, 0., 0]); G = X - c; T_ = 2400; m = 4.6; Sm = np.stack([T_ / 2 + G @ a1 / m * T_ / 2, T_ / 2 - G @ a2 / m * T_ / 2], 1); D = G @ so + 20; q = np.flatnonzero((np.arange(len(F)) < n)); pm = _tramer(Sm[F[q]], D[F[q]], T_, T_)[0]; xs = x + no * .03 - c
        xs = xs + no * .022; om = _ombre(np.stack([T_ / 2 + xs @ a1 / m * T_ / 2, T_ / 2 - xs @ a2 / m * T_ / 2, xs @ so + 20], 1), pm, .012, 4); lam = np.clip(no @ so, 0, 1) * om; amb = CIEL * (.5 + .5 * no[:, 1:2]) + TERRE * (.5 - .5 * no[:, 1:2])
        im = np.empty((H, L, 3)); fo = fond if fond is not None else (.66, .74, .84); im[:] = np.linspace(1.10, .92, H)[:, None, None] * np.array(fo); C = np.empty((len(tri), 3)); C[~perso] = np.array(fo) * .92
        if perso.any(): Pr = (s.P[F[tri[perso]]] * w[perso]).sum(1); Nr = unite((s.N[F[tri[perso]]] * w[perso]).sum(1)); C[perso] = s.couleurs(Pr, Nr, tri[perso], b[perso], equipe, mode)
        lin = np.clip(C, 0, 1) ** 2.2 * (amb * 1.05 + PLEIN * 1.75 * lam[:, None]); vue_ = unite(oeil - x); bord = np.clip(1 - (no * vue_).sum(1), 0, 1) ** 4; brille = np.clip((no * unite(vue_ + so)).sum(1), 0, 1) ** 28 * om; lin += (perso * (.045 * brille + .035 * bord))[:, None]
        if sol: loin = np.clip((np.linalg.norm(x[:, [0, 2]], axis=1) - 4) / 9, 0, 1) * ~perso; lin = lin * (1 - loin)[:, None] + (np.array(fo) ** 2.2 * .95) * loin[:, None]
        im[vu] = np.clip(lin / (1 + .10 * lin), 0, 1) ** (1 / 2.2); r = Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)); return r.resize((L // sur, H // sur), Image.LANCZOS) if sur > 1 else r


def planche(images, colonnes, sortie, titres=None):
    L, H = images[0].size; P = Image.new('RGB', (L * colonnes, H * -(-len(images) // colonnes)), (30, 34, 44))
    for i, im in enumerate(images):
        if titres: ImageDraw.Draw(im).text((8, 6), titres[i], font=ImageFont.truetype('arialbd.ttf', max(12, L // 26)), fill='white', stroke_width=2, stroke_fill='#1a2030')
        P.paste(im, (i % colonnes * L, i // colonnes * H))
    P.save(sortie, quality=92); print('PLANCHE', sortie, P.size)


if __name__ == '__main__':
    classes, sortie, vues, *o = sys.argv[1:]; o = dict(x.split('=') for x in o); L, H = map(int, o.get('taille', '420x760').split('x')); ims, t = [], []
    for c in classes.split(','):
        s = Scene(c, float(o.get('fin', 1.4)), o.get('donnees'), o['seulement'].split(',') if 'seulement' in o else None)
        for e in o.get('equipe', 'Bleus').split(','):
            for p in o.get('pose', 'debout').split(','):
                for v in vues.split(','): ims.append(s.photo(v, p, e, L, H, o.get('mode', 'peint'), int(o.get('sur', 2)))); t.append(f'{c} {e} {p} {v}')
    planche(ims, int(o.get('colonnes', 4)), sortie, t if o.get('titres', '1') == '1' else None)
