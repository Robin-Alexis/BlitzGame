"""Contrôle des gestes : ce que les mains traversent, et les prises qui flottent.
   python collisions_brigade.py <dossier masques> [--ips 30] [Nom ...]      (PROCESSUS=3 : calculs en parallèle)
Pour chaque geste, chaque main et chaque image visible à l'écran :
   doigts, paume, bras = part du volume de la main enfoncée dans l'arme (%) ; profondeur en studs ; mains = volume commun aux deux mains
   vide = distance entre la main et la pièce qu'elle est censée tenir."""
import sys, os, json
import numpy as np
from concurrent.futures import ProcessPoolExecutor
import volumes as V
from squelette import OS

GROUPES = {'doigts': tuple(k for k in OS if k not in ('Paume', 'Bras')), 'paume': ('Paume',), 'bras': ('AvantBras', 'Manche')}
MAIN = GROUPES['doigts'] + GROUPES['paume']
# au-delà, le défaut se voit : (part ou volume, profondeur)
SEUILS = {'doigts': (.16, .11), 'paume': (.10, .12), 'bras': (.02, .10), 'mains': (.004, .08), 'vide': .06}


def a_l_ecran(Q, W):
    """Points (repère de l'arme) que le joueur a dans son champ de vision."""
    C = Q @ W[:3, :3].T + W[:3, 3]; h = np.tan(np.radians(35)); return (C[:, 1] > .05) & (np.abs(C[:, 0]) < C[:, 1] * h * 16 / 9) & (np.abs(C[:, 2]) < C[:, 1] * h)


class Scene:
    """Une arme, ses pièces en volumes, et les deux mains."""
    def __init__(s, dossier, nom, mains=None, trajets=True):
        import gestes_armes
        s.nom, s.fiche = nom, V.fiches()[nom]; s.infos = json.load(open(f'{dossier}/{nom}.json'))['pieces']; s.clips = gestes_armes.clips(nom, s.fiche, s.infos, trajets=trajets)
        s.vol = {k: V.Volume(t) for k, t in V.lire_maillages(dossier, nom).items()}; s.mains = mains or V.Mains(dossier)

    def grilles(s, main=None):
        """Grilles des pièces de l'arme, suivies de celles d'une main (« D » ou « G ») si on la demande."""
        if not hasattr(s, 'mises'): s.mises = {}
        if main not in s.mises: import contact; v = {**s.vol, **({k: s.mains.vol[k] for k in OS} if main else {})}; s.mises[main] = contact.grilles(v, list(v))
        return s.mises[main]

    def visibles(s, c, t): return {k: np.linalg.inv(c.place(k, t)) for k in s.vol if c.visible(k, t)}

    def mesurer(s, c, t, cote):
        """Mesures d'une main à l'instant t."""
        W = c.ecran(t); pieces = s.visibles(c, t); L = s.mains.places(c.main_entiere(cote, t)); r = {}; pts = s.mains.points(cote)
        for g, noms in GROUPES.items():
            total = dedans = 0.; fond, ou = 0., ''
            for k in noms:
                P, h, v = pts[k]; Q = P @ L[k][:3, :3].T + L[k][:3, 3]; vu = a_l_ecran(Q, W); total += len(P) * v
                if not vu.any(): continue
                P, h = P[vu], h[vu]; d = np.full(len(P), V.LOIN)
                for n, A in pieces.items():
                    e = V.lire(s.vol[n], P, A @ L[k]); x = np.minimum(-e, h); i = int(x.argmax())
                    if x[i] * 2 > fond: fond, ou = x[i] * 2, f'{k}/{n}'
                    d = np.minimum(d, e)
                dedans += (d < 0).sum() * v
            r[g] = (dedans / total if g != 'bras' else dedans, fond, ou)
        return r

    def mains_melees(s, c, t):
        """Volume commun aux deux mains (doigts, paumes et manches), à l'écran."""
        W = c.ecran(t); D, G = (s.mains.places(c.main_entiere(q, t)) for q in 'DG')
        if np.linalg.norm(D['Paume'][:3, 3] - G['Paume'][:3, 3]) > 8: return 0., 0., ''
        vol, fond, ou = 0., 0., ''
        for k, (P, h, v) in s.mains.gauche.items():
            Q = P @ G[k][:3, :3].T + G[k][:3, 3]; vu = a_l_ecran(Q, W)
            if not vu.any(): continue
            d = np.full(vu.sum(), V.LOIN)
            for n in s.mains.vol:
                e = s.mains.distance(P[vu], n, np.linalg.inv(D[n]) @ G[k], 'D'); x = np.minimum(-e, h[vu]); i = int(x.argmax())
                if x[i] * 2 > fond: fond, ou = x[i] * 2, f'{k}/{n}'
                d = np.minimum(d, e)
            vol += (d < 0).sum() * v
        return vol, fond, ou

    def vide(s, c, t, cote, tient=None):
        """Distance de la main à la pièce tenue (ou à l'arme) ; négative quand elle y touche bien."""
        L = s.mains.places(c.main_entiere(cote, t)); pieces = s.visibles(c, t); pieces = {tient: pieces[tient]} if tient in pieces else pieces
        return min((V.lire(s.vol[n], s.mains.points(cote)[k][0], A @ L[k]).min() for k in MAIN for n, A in pieces.items()), default=V.LOIN)


def tenues(c, cote):
    """Intervalles où la main tient quelque chose sans bouger par rapport à lui : (début, fin, pièce ou None)."""
    l = c.H[cote]
    if not l: return [(0, c.duree, None)] if cote == 'D' or c.f.get('gauche') else []
    r = []
    for a, b in zip(l, l[1:]):
        if a[2] == b[2] and a[2] != 'Camera' and np.allclose(a[1]['c'], b[1]['c']) and np.allclose(a[1]['axe'], b[1]['axe']) and min(a[3].min(), b[3].min()) > .3: r.append((a[0], b[0], a[2]))
    return r


def controler(a):
    dossier, nom, ips = a; s = Scene(dossier, nom); r = []
    for n, c in s.clips.items():
        T = np.arange(0, c.duree + 1e-6, 1 / ips); T = T[:1] if n == 'Repos' else T
        for t in T:
            for q in 'DG':
                if q == 'G' and not c.H['G'] and not c.f.get('gauche'): continue
                for g, (v, p, ou) in s.mesurer(c, t, q).items():
                    if v > 0: r.append((nom, n, round(t, 3), q, g, float(v), float(p), ou))
            v, p, ou = s.mains_melees(c, t)
            if v > 0: r.append((nom, n, round(t, 3), 'DG', 'mains', float(v), float(p), ou))
        for q in 'DG':
            for t0, t1, tient in tenues(c, q):
                e = s.vide(c, (t0 + t1) / 2, q, tient); r.append((nom, n, round((t0 + t1) / 2, 3), q, 'vide', float(e), 0., tient or 'arme'))
    return r


def discret():
    """Priorité basse : le calcul passe après ce que l'on fait à côté sur l'ordinateur."""
    if os.name == 'nt':
        import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)


def mauvais(x): return x[5] > SEUILS['vide'] if x[4] == 'vide' else x[5] > SEUILS[x[4]][0] and x[6] > SEUILS[x[4]][1]


def main():
    a = sys.argv[1:]; ips = 30
    if '--ips' in a: i = a.index('--ips'); ips = float(a[i + 1]); del a[i:i + 2]
    dossier, noms = a[0], a[1:] or list(V.fiches())
    with ProcessPoolExecutor(min(int(os.environ.get('PROCESSUS', 3)), len(noms)), initializer=discret) as ex: R = [x for l in ex.map(controler, [(dossier, n, ips) for n in noms]) for x in l]
    json.dump(R, open(f'{dossier}/collisions.json', 'w')); total = 0
    for nom in noms:
        b = [x for x in R if x[0] == nom and mauvais(x)]; g = {}
        for x in b: g.setdefault((x[1], x[3], x[4]), []).append(x)
        total += len(g); print('COLLISIONS', nom, 'OK' if not g else f'{len(g)} à voir')
        for (n, q, k), l in sorted(g.items()):
            p = max(l, key=lambda x: x[5]); valeur = f'{p[5]:.2f} stud' if k == 'vide' else f'{p[5] * 100:.0f} %' if k in ('doigts', 'paume') else f'{p[5]:.3f} stud3'
            print(f'   - {n} {q} {k:7s} {valeur:>12s}  fond {p[6]:.2f}  à {p[2]:.2f} s ({len(l)} images de {l[0][2]:.2f} à {l[-1][2]:.2f})  {p[7]}')
    print('TOTAL', total); return R


if __name__ == '__main__': main()
