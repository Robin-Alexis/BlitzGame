"""Prises : pose chaque main sur ce qu'elle tient, au contact et sans rien traverser.
   python prises.py <dossier final> [--tout] [Nom[:prise,prise] ...]        (PROCESSUS=3 : calculs en parallèle)
tenues.py dit où et comment tenir ; ici on essaie beaucoup de poses, on les affine jusqu'au contact à tous les instants où la main tient l'objet, et
on garde la plus naturelle : poignet peu plié, avant-bras peu tordu, doigts refermés. Résultat : prises.json, que gestes_armes.py relit.
Sans --tout, seules les prises dont l'intention a changé sont recalculées."""
import sys, os, json, time, hashlib
import numpy as np
from concurrent.futures import ProcessPoolExecutor
import gestes, volumes as V, contact as K, tenues, gestes_armes
from collisions_brigade import Scene, discret
from tenues import GENRES, FICHIER

VERSION = 2


def signature(p): return hashlib.md5(repr((VERSION, sorted(p.items(), key=lambda k: k[0]), GENRES[p['genre']], gestes.AVANCE.tolist())).encode()).hexdigest()[:10]


def departs(p, cote, a, combien):
    """Poses de départ : la main autour de l'objet, tous roulis, un peu penchée, un peu en retrait."""
    s = 1 if cote == 'D' else -1; c = np.array(p['c'], float); axe = gestes.norme(p['axe']); r = []
    if 'depart' in p:  # la pose est déjà presque bonne : on cherche autour
        m = gestes.triedre(p['depart']['c'], p['depart']['axe'], p['depart']['bras'])
        for i in range(combien // 2): e = np.eye(4); e[:3, :3], e[:3, 3] = gestes.tourner(a.normal(size=3) * .22 * (i > 0)), a.normal(size=3) * .07 * (i > 0); r.append(m @ e)
        return np.array(r)
    u = gestes.norme(np.cross(axe, [0, 0, 1.] if abs(axe[2]) < .8 else [0, 1., 0])); v = np.cross(axe, u); ctr = np.array(GENRES[p['genre']]['centre']) * (s, 1, 1)
    for i in range(combien):
        t = 2 * np.pi * i / combien
        if p['genre'] in ('plat', 'large'):  # paume tournée vers l'objet ; roulis libre
            b, q = a.uniform(0, 2 * np.pi), a.uniform(0, .6) * (i % 4 > 0); X = -s * gestes.norme(axe * np.cos(q) + (u * np.cos(b) + v * np.sin(b)) * np.sin(q)); Y = np.cos(t) * u + np.sin(t) * v; Y = gestes.norme(Y - X * (X @ Y)); m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2] = X, Y, np.cross(X, Y)
        else:
            t *= 7; z = axe * (p.get('sens') or (1 if i % 2 else -1)); q = a.uniform(0, .75 if p['genre'] != 'pince' else 1.4) * (i % 5 > 0); b = a.uniform(0, 2 * np.pi); z = gestes.norme(z * np.cos(q) + (u * np.cos(b) + v * np.sin(b)) * np.sin(q)); m = gestes.triedre((0, 0, 0), z, np.cos(t) * u + np.sin(t) * v + .01 * axe)
        m[:3, 3] = c - m[:3, :3] @ ctr + m[:3, 0] * s * a.uniform(0, .15); r.append(m)
    return np.array(r)


def moments(clips, nom, cote):
    """Instants où la main garde la prise : [(clip, t, pièce tenue, importance)]."""
    r = []; au_repos = nom in ('droite', 'repos')
    if au_repos:
        r += [(clips['Repos'], 0., None, 1.), (clips['Course'], 0., None, .25), (clips['Course'], clips['Course'].duree / 2, None, .25), (clips['Melee'], clips['Melee'].duree * .45, None, .25)]
    for c in clips.values():
        if au_repos and c.nom not in ('Recharge', 'Tir'): continue
        T = [(t, tient) for q, n, t, tient in c.prises if q == cote and n == nom]; l = c.H[cote]
        for (a, k), (b, _) in zip(T, T[1:]):
            entre = [x for x in l if a <= x[0] <= b]
            if any(x[1].get('nom') != nom for x in entre): continue
            r += [(c, a + (b - a) * u, k, 1. if not au_repos else .3) for u in ((.5,) if au_repos else (0, .2, .45, .7, 1))]
        if len(T) == 1: r.append((c, *T[0], 1. if not au_repos else .3))
    def vu(c, t, k): m = c.monde(t) @ c.repere(k, t); p = m[:3, :3] @ np.array(c.f['prises'][nom]['c'], float) + m[:3, 3]; return p[1] > .2 and abs(p[0]) < p[1] * 1.35 + .5 and abs(p[2]) < p[1] * .75 + .5
    r = [(c, t, k, w * (1. if vu(c, t, k) else .05)) for c, t, k, w in r]; r.sort(key=lambda x: -x[3]); return r[:7]


def decalage(x): e = np.eye(4); e[:3, :3], e[:3, 3] = gestes.tourner(x[3:6]), x[:3]; return e


def resoudre(scene, boules, clips, nom, p, combien=160, tours=30, graine=5):
    """Meilleure pose pour la prise. Rend (énergie, pose). La main droite se pose la première, sans tenir compte de la gauche."""
    G = GENRES[p['genre']]; cote = p['cote']; M = moments(clips, nom, cote)
    if not M: return None
    probs = [K.Probleme(scene, boules, c, cote, [t], M0=[np.eye(4)], U0=[(0, 0, 0)], autre=nom != 'droite', coussinets=G['coussinets'], cibles=p.get('cibles') or ([p['tient']] if p['tient'] else None)) for c, t, _, _ in M]
    n = max(len(q.noms) for q in probs); b = max(probs, key=lambda q: len(q.noms)); cat = lambda k: np.concatenate([getattr(x, k) for x in probs])

    def elargir(q, k, vide):  # l'autre main n'est pas dans tous les gestes : pièces invisibles à la place
        x = getattr(q, k); return x if x.shape[1] == n else np.concatenate([x, np.full((1, n - x.shape[1], *x.shape[2:]), vide, x.dtype)], 1)
    A, vis, cible = (np.concatenate([elargir(q, k, 0) for q in probs]) for k in ('A', 'vis', 'cible')); P = np.array([c.repere(k, t) for c, t, k, _ in M])
    if p.get('droit'): P[:, :3, :3] = np.eye(3); c0 = np.array(p['c'], float); P[:, :3, 3] = [(c.repere(k, t) @ np.append(c0, 1))[:3] - c0 for c, t, k, _ in M]
    KP = np.tile(np.concatenate([[w] * len(boules.coussinets[k]) for k, w in G['coussinets'].items()]), (len(P), 1)).astype(float); poids = np.ones((len(P), len(boules.r))); poids[:, boules.bras] = .5; wf = np.array([w for *_, w in M]); wf /= wf.sum()
    c0 = M[0][0]; W0 = (c0.monde(M[0][1]) @ P[0])[:3, :3]; voulu = np.array(p.get('voulu', G['voulu']), float); a = np.random.default_rng(graine); D = departs(p, cote, a, combien); U = np.tile(voulu * (.55 if 'depart' not in p else 1), (len(D), 1)); zero = np.zeros(3)
    args = (P, cat('coude'), cat('W'), b.signe, b.C, boules.r, boules.g, boules.mou, poids, A, vis, *b.G, b.K, b.kg, KP, cible, wf, 1., np.array(p['c'], float), gestes.norme(p['axe']), float(p.get('poids_axe', G['axe'])),
            gestes.norme(p['dos']) if 'dos' in p else zero, float(p.get('poids_dos', 1. if 'dos' in p else 0.)), gestes.norme(p['vers']) if 'vers' in p else zero, float(p.get('poids_vers', .7 if 'vers' in p else 0.)), voulu, np.array(G['fermete'], float), np.array(G['centre'], float))
    E, X = K.chercher(D, U, *args, 7); i = np.argsort(E)[:16]; D2 = np.array([D[j] @ decalage(X[j]) for j in i]); U2 = np.clip(U[i] + X[i, 6:9], -.2, 1.15); E, X = K.chercher(D2, U2, *args, tours); j = int(np.argmin(E)); m = D2[j] @ decalage(X[j]); d = np.clip(U2[j] + X[j, 6:9], -.2, 1.15)
    return float(E[j]), {'c': m[:3, 3].round(4).tolist(), 'axe': m[:3, 2].round(4).tolist(), 'bras': (-m[:3, 1]).round(4).tolist(), 'doigts': d.round(3).tolist()}


def travail(a):
    """Toutes les prises d'une arme, dans l'ordre : main droite, main gauche au repos, puis les prises de recharge."""
    dossier, nom, voulues, tout = a; t0 = time.time(); s = Scene(dossier, nom); boules = K.Boules(s.mains); inten = tenues.intentions(nom, {'droite': gestes.DROITE, **s.fiche}); f0 = json.load(open(FICHIER, encoding='utf8')).get(nom, {}) if os.path.exists(FICHIER) else {}; r = {k: v for k, v in f0.items() if k in inten}; lignes = []
    ordre = sorted(inten, key=lambda k: (k != 'droite', k != 'repos', inten[k]['cote'] == 'D'))
    for k in ordre:
        p = inten[k]; sg = signature(p)
        if voulues and k not in voulues or not voulues and not tout and r.get(k, {}).get('signature') == sg: continue
        s.clips = gestes_armes.clips(nom, s.fiche, s.infos, r, trajets=False); q = resoudre(s, boules, s.clips, k, p)
        if q is None: lignes.append(f'   {k:10s} jamais tenue'); continue
        r[k] = {'signature': sg, 'energie': round(q[0], 2), 'pose': q[1]}; d = q[1]['doigts']; lignes.append(f'   {k:10s} énergie {q[0]:6.2f}   doigts {d[0]:.2f} {d[1]:.2f} {d[2]:.2f}   centre {np.round(q[1]["c"], 2).tolist()}')
    return nom, r, lignes, time.time() - t0


def ranger(nom, r):
    """Écrit prises.json d'un seul coup : les autres calculs le lisent en même temps."""
    J = json.load(open(FICHIER, encoding='utf8')) if os.path.exists(FICHIER) else {}; J[nom] = r; neuf = FICHIER + '.neuf'
    with open(neuf, 'w', encoding='utf8') as f: json.dump(J, f, indent=1, ensure_ascii=False)
    for _ in range(50):
        try: os.replace(neuf, FICHIER); return
        except PermissionError: time.sleep(.1)
    raise SystemExit('prises.json est occupé')


def main():
    a = sys.argv[1:]; tout = '--tout' in a; a = [x for x in a if x != '--tout']; dossier = a[0]; noms = {x.split(':')[0]: x.split(':')[1].split(',') if ':' in x else None for x in a[1:]} or {n: None for n in V.fiches()}
    with ProcessPoolExecutor(min(int(os.environ.get('PROCESSUS', 3)), len(noms)), initializer=discret) as ex:
        for nom, r, lignes, t in ex.map(travail, [(dossier, n, v, tout) for n, v in noms.items()]):
            ranger(nom, r); print('PRISES', nom, f'{t:.0f} s', flush=True); [print(l) for l in lignes]


if __name__ == '__main__': main()
