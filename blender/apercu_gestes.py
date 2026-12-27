"""Images d'un geste vu par le joueur :  lancer.py -- apercu_gestes.py <dossier> <prefixe> <Clip> <nombre | t1,t2,...> Nom[:style] ...
   Clip « tous » : contrôle sans image de tous les clips (manches coupées visibles, départ et fin au repos)."""
import sys, os, json
import numpy as np
from vue_brigade import *; import gestes_armes, gestes


def clips_de(dossier, nom): return gestes_armes.clips(nom, FICHES[nom], json.load(open(f'{dossier}/{nom}.json'))['pieces'])


def installer(dossier, nom, style='Classique', equipe='Bleus', fond=(.30, .55, .85), L=480, H=270, ech=12, fov=70):
    """Décor, arme, mains et caméra du joueur."""
    vider(); studio_clair(fond); r = charger(dossier, nom, style); mains = charger(dossier, 'Mains', equipe); sc = eevee(L, H, ech); c = apercu.camera((0, 0, 0), (0, 1, 0)); c.data.sensor_fit = 'VERTICAL'; c.data.angle = radians(fov); c.data.clip_start = .02
    apercu.lampe((-3, -1, 6), (1, 3, -1), 420, 4, (1, .95, .88)); apercu.lampe((5, 7, 3), (1, 3, -1), 260, 4, (.7, .85, 1)); apercu.lampe((-2, -2, 0), (1, 3, -1), 60, 3); return sc, r, mains


def placer(clip, t, pieces, mains):
    """Met l'arme et les mains dans la pose du clip à l'instant t."""
    W = clip.ecran(t)
    for k, o in pieces.items(): o.matrix_world = Matrix((W @ clip.place(k, t)).tolist()); o.hide_render = not clip.visible(k, t)
    poser_mains(mains, clip, t)


def controler(dossier, nom):
    """Rend la liste des défauts des clips d'une arme."""
    r = []; l = clips_de(dossier, nom); pieces = list(json.load(open(f'{dossier}/{nom}.json'))['pieces']); neuf = l['Repos']; depart = {'Sortie', 'RechargeBalle', 'RechargeFin', 'Repos', 'Course'}; arrivee = {'Rangement', 'RechargeDebut', 'RechargeBalle', 'Repos', 'Course'}
    for n, c in l.items():
        v = c.manches_visibles()
        if v: r.append(f'{n} : manche coupée visible {v[0][1]} de {v[0][0]} à {v[-1][0]} s ({len(v)} images)')
        for t, exclus, quoi in ((0, depart, 'début'), (c.duree, arrivee, 'fin')):
            if n in exclus: continue
            e = [('Arme', np.abs(c.monde(t) - c.base).max())] + [(p, np.abs(c.place(p, t) - np.eye(4)).max()) for p in pieces if c.visible(p, t) or p not in FICHES[nom].get('cachees', ())] + [('Main' + q, np.abs(c.place_main(q, t) - neuf.place_main(q, t)).max()) for q in 'DG' if q == 'D' or FICHES[nom].get('gauche')]
            # une rotation complète (manivelle, clé) revient bien à sa place ; les autres écarts sont des sauts
            for k, x in e:
                if x > .03: r.append(f'{n} : {k} pas au repos ({quoi}, écart {x:.2f})')
        if c.boucle and np.abs(c.monde(0) - c.monde(c.duree)).max() > .002: r.append(f'{n} : la boucle saute')
        P = np.array([(c.monde(i / 60) @ c.place_main(q, i / 60))[:3, 3] for q in 'DG' for i in range(round(c.duree * 60) + 1)]).reshape(2, -1, 3); V = np.abs(np.diff(P, axis=1)).max(2)
        dedans = (P[:, 1:, 1] > .1) & (np.abs(P[:, 1:, 2]) < P[:, 1:, 1] * .72) & (np.abs(P[:, 1:, 0]) < P[:, 1:, 1] * 1.26); V = V * dedans  # seulement à l'écran
        for q, w in zip('DG', V):
            if w.max() > .75: r.append(f'{n} : Main{q} très rapide ({w.max():.2f} stud/image à {w.argmax() / 60:.2f} s)')
    return l, r


if __name__ == '__main__':
    dossier, pre, quoi, *reste = sys.argv[1:]
    if quoi == 'tous':
        for nom in reste or FICHES:
            l, r = controler(dossier, nom); print('GESTES', nom, 'OK' if not r else 'A VOIR', {n: round(c.duree, 2) for n, c in l.items()})
            for x in r: print('   -', x)
        sys.exit()
    n, *noms = reste; L, H = int(os.environ.get('LARG', 480)), int(os.environ.get('HAUT', 270))
    for q, quoi in [(q, k) for q in noms for k in quoi.split('+')]:
        nom, _, style = q.partition(':'); l = clips_de(dossier, nom)
        if quoi not in l: continue
        c = l[quoi]; T = [float(x) for x in n.split(',')] if ',' in n else [c.duree * i / (int(n) - 1) for i in range(int(n))]; sc, r, m = installer(dossier, nom, style or 'Classique', L=L, H=H)
        for i, t in enumerate(T): placer(c, min(t, c.duree), r, m); sc.render.filepath = f'{pre}{nom}_{quoi}_{i:02d}.png'; bpy.ops.render.render(write_still=True)
        print('GESTE', nom, quoi, [round(t, 2) for t in T], flush=True)
