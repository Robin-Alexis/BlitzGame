"""Trajets : entre deux prises, les mains contournent l'arme au lieu de la traverser.
   python trajets.py <dossier final> [--tout] [Nom ...]        (PROCESSUS=3 : calculs en parallèle)
Pour chaque geste où quelque chose se touche, on cherche la plus petite correction, image par image, qui écarte la main sans à-coup. Elle est nulle
au début, à la fin et pendant que la main tient un objet : seul l'avant-bras peut alors s'écarter. Résultat : trajets.npz, que gestes_armes.py ajoute
aux gestes. Sans --tout, seuls les gestes qui ont changé sont recalculés."""
import sys, os, time
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from scipy.interpolate import CubicSpline
from scipy.linalg import solveh_banded
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
import gestes, volumes as V, contact as K, gestes_armes
from collisions_brigade import Scene, discret, tenues
from gestes_armes import TRAJETS

IPS, N = 30, K.N
ECART = np.array([.35] * 3 + [.6] * 3 + [.5] * 3 + [.35] * 2)      # correction qui commence à se voir (stud, radian, fermeture, avant-bras)
TENU = np.array([.003] * 9 + [.35] * 2)                            # la même quand la main tient un objet
ELAN = np.array([60.] * 3 + [150.] * 3 + [300.] * 3 + [60.] * 2)   # accélération qui commence à se voir (par seconde²)
PAS = np.array([.12] * 3 + [.3] * 3 + [.3] * 3 + [.15] * 2)        # plus grand changement par tour
GENANT = .6                                                        # énergie d'une image à partir de laquelle on corrige


class Trajet:
    """Une main d'un geste, à toutes les images."""
    def __init__(s, scene, boules, c, cote, ips=IPS):
        s.ips = ips; n = max(int(np.ceil(c.duree * ips - 1e-6)), 4); s.T = np.linspace(0, c.duree, n + 1); s.p = K.Probleme(scene, boules, c, cote, s.T, autre=cote == 'G'); s.p.regarder(); dt = s.T[1]; s.lisse = (dt * ips) / (ELAN * dt * dt) ** 2; s.tenu = np.zeros(n + 1, bool)
        for a, b, _ in tenues(c, cote): s.tenu |= (s.T >= a - 1e-6) & (s.T <= b + 1e-6)
        s.raideur = 1 / np.where(s.tenu[:, None], TENU, ECART) ** 2; s.n = n - 1  # la première et la dernière image ne bougent pas

    def images(s, X):
        """Énergie de chaque image."""
        return np.array([K.film(X[f:f + 1], s.p.R0[f:f + 1], s.p.t0[f:f + 1], s.p.U0[f:f + 1], s.p.coude[f:f + 1], s.p.W[f:f + 1], s.p.signe, s.p.C, s.p.b.r, s.p.b.g, s.p.b.mou, s.p.poids[f:f + 1], s.p.A[f:f + 1], s.p.vis[f:f + 1], *s.p.G, s.p.K, s.p.kg, s.p.KP[f:f + 1], s.p.cible[f:f + 1], 0., np.empty((1, N)), np.empty((1, N, N))) for f in range(len(X))])

    def evaluer(s, X):
        """Énergie totale, pente et courbure en bandes (22 au-dessus de la diagonale)."""
        E, G, H = s.p.calculer(X); Y = X[1:-1]; Z = np.zeros((s.n + 4, N)); Z[2:-2] = Y; D = Z[2:] - 2 * Z[1:-1] + Z[:-2]; e = E + .5 * (s.raideur * X * X).sum() + .5 * (s.lisse * D * D).sum()  # D = accélération, bords compris
        g = G[1:-1] + s.raideur[1:-1] * Y + s.lisse * (D[2:] - 2 * D[1:-1] + D[:-2]); B = np.zeros((23, s.n, N)); h = H[1:-1]
        for d in range(N): B[22 - d, :, d:] = h[:, np.arange(N - d), np.arange(d, N)]
        B[22] += s.raideur[1:-1] + 6 * s.lisse; B[11, 1:] -= 4 * s.lisse; B[0, 2:] += s.lisse; return e, g, B

    def affiner(s, X, tours):
        E, g, B = s.evaluer(X); l = .05
        for _ in range(tours):
            M = B.copy(); M[22] += l * (B[22] + 1); d = solveh_banded(M.reshape(23, -1), -g.reshape(-1), check_finite=False).reshape(-1, N); d /= max(np.abs(d / PAS).max(), 1.); Y = X.copy(); Y[1:-1] += d; e, g2, B2 = s.evaluer(Y)
            if e < E:
                fini = E - e < 2e-4 * (1 + E); X, E, g, B = Y, e, g2, B2; l = max(l * .4, 1e-4)
                if fini: break
            else:
                l *= 5
                if l > 1e5: break
        return E, X

    def departs(s, mal):
        """Rien, ou la main écartée d'un côté pendant qu'elle touche."""
        zone = maximum_filter1d(mal, 2 * round(.1 * s.ips) + 1) & ~s.tenu; b = gaussian_filter1d(zone.astype(float), .06 * s.ips, mode='constant'); b = np.where(s.tenu, 0, b / max(b.max(), 1e-9)); X = np.zeros((len(s.T), N)); yield X
        for v in ((0, 0, 1), (-1, 0, 0), (0, -1, 0), (0, 0, -1), (-.6, 0, .8), (1, 0, 0)):  # vus par le joueur : haut, gauche, vers l'œil, bas, haut à gauche, droite
            Y = X.copy(); Y[:, :3] = np.einsum('fji,fkj,k->fi', s.p.R0, s.p.W, np.array(v, float)) * b[:, None] * .4; Y[[0, -1]] = 0; yield Y

    def resoudre(s):
        """Rend la correction (None si rien ne gêne) et le bilan avant, après."""
        X = np.zeros((len(s.T), N)); avant = s.images(X); mal = avant > GENANT
        if not mal.any(): return None, avant.max(), avant.max()
        E, X = min((s.affiner(X, 14) for X in s.departs(mal)), key=lambda r: r[0]); s.p.regarder(X); E, X = s.affiner(X, 60); return X, avant.max(), s.images(X).max()

    def reprendre(s, X):
        """Même recherche avec plus d'images, à partir d'une correction déjà trouvée."""
        X = X.copy(); X[s.tenu] *= TENU / np.maximum(TENU, np.abs(X[s.tenu]).max(0, initial=0)); X[[0, -1]] = 0; s.p.regarder(X); E, X = s.affiner(X, 40); return X, s.images(X).max()


def corriger(scene, boules, c):
    """Corrige les deux mains d'un geste, la droite d'abord. Rend {main: correction à 60 images par seconde} et un texte."""
    r, texte = {}, []; c.corrections = {}; c.memo.clear()
    for cote in 'DG':
        if cote == 'G' and not c.H['G'] and not c.f.get('gauche'): continue
        t = Trajet(scene, boules, c, cote); X, avant, apres = t.resoudre()
        if X is None: continue
        fin = Trajet(scene, boules, c, cote, gestes.IPS); X, apres = fin.reprendre(CubicSpline(t.T, X, bc_type='clamped')(fin.T))  # entre deux images, rien ne doit passer non plus
        r[cote] = X.astype(np.float32); c.corrections[cote] = r[cote].astype(float); c.memo.clear()
        texte.append(f'{cote} {avant:6.1f} -> {apres:5.2f}  (écart max {np.linalg.norm(X[:, :3], axis=1).max():.2f} stud, {np.degrees(np.linalg.norm(X[:, 3:6], axis=1).max()):.0f}°)')
    return r, texte


def travail(a):
    dossier, nom, tout = a; t0 = time.time(); s = Scene(dossier, nom, trajets=False); boules = K.Boules(s.mains); vieux = {} if tout else gestes_armes.lire_trajets(); r, lignes = {}, []
    for k, c in s.clips.items():
        if c.boucle: continue  # la main y reste à sa place
        sg = c.signature(); cle = f'{nom}/{k}'
        if vieux.get(cle + '/signature') == sg: r.update({x: y for x, y in vieux.items() if x.startswith(cle + '/')}); continue
        X, texte = corriger(s, boules, c); r[cle + '/signature'] = sg; r.update({f'{cle}/{q}': x for q, x in X.items()})
        if texte: lignes.append(f'   {k:14s} ' + '   '.join(texte))
    return nom, r, lignes, time.time() - t0


def ranger(garde):
    """Écrit trajets.npz d'un seul coup ; attend si un autre calcul est en train de le lire."""
    neuf = TRAJETS + '.neuf.npz'; np.savez_compressed(neuf, **garde)
    for _ in range(50):
        try: os.replace(neuf, TRAJETS); return
        except PermissionError: time.sleep(.1)
    raise SystemExit('trajets.npz est occupé')


def main():
    a = sys.argv[1:]; tout = '--tout' in a; dossier, *noms = [x for x in a if x != '--tout']; noms = noms or list(V.fiches()); garde = {k: v for k, v in gestes_armes.lire_trajets().items() if k.split('/')[0] not in noms}
    with ProcessPoolExecutor(min(int(os.environ.get('PROCESSUS', 3)), len(noms)), initializer=discret) as ex:
        for nom, r, lignes, t in ex.map(travail, [(dossier, n, tout) for n in noms]):
            garde.update(r); ranger(garde); print('TRAJETS', nom, f'{t:.0f} s', flush=True); [print(l, flush=True) for l in lignes]


if __name__ == '__main__': main()
