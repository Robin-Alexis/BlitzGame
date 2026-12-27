"""Les photos et la visite filmée d'une map, prises dans le jeu. Depuis blender/ :
    python carte_film.py preparer PortBoulon      vérifie que la caméra ne frôle aucun décor, puis écrit jeu/construction/Visite_PortBoulon.luau
    python carte_film.py monter sortie.mp4 prise1.mp4:0:18 prise2.mp4:0:17 ...      (prise:début:durée) coupe après le clap et met tout bout à bout ; demande ffmpeg
Entre les deux, dans Studio, écran du PC allumé : lancer une partie, exécuter tout Visite_<Map>.luau dans la vue Client, puis
    _G.Visite.photo("02_cour_du_fort")            la caméra se place, sans arme ni affichage ; prendre la photo
    _G.Visite.jouer({ "mer", "camp" }, 1.2)       à filmer, deux ou trois trajets par prise ; l'écran blanc du début sert de clap
    _G.Visite.finir()                             rend la main"""
import os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
LOIN = 1.2                  # studs : la caméra ne doit pas passer plus près d'un décor

# Trajet : (nom, titre, durée en secondes, [(place de la caméra, point regardé), ...])
PLANS = dict(
    FortFracas=[
        ('mer', 'Fort-Fracas', 9, [((420, 150, 470), (0, 10, 60)), ((300, 112, 370), (0, 12, 30)), ((196, 82, 280), (0, 16, 0)), ((104, 62, 196), (-10, 20, -6))]),
        ('camp', 'Du camp au village', 9, [((0, 6, 418), (0, 8, 380)), ((0, 6, 396), (8, 8, 350)), ((5, 6.4, 370), (14, 8, 320)), ((18, 7.4, 342), (4, 10, 290)), ((14, 8.6, 312), (0, 12, 240)), ((1, 9.4, 286), (0, 14, 200))]),
        ('place', 'La place du village', 8, [((22, 10, 276), (-30, 12, 190)), ((3, 10, 277), (-6, 14, 180)), ((-15, 10, 256), (0, 16, 140)), ((-3, 9.6, 224), (0, 20, 70)), ((0, 9.2, 200), (0, 22, 60))]),
        ('montee', 'La montée au fort', 8, [((-1, 9.2, 178), (-8, 16, 100)), ((-9, 8.8, 156), (-10, 19, 70)), ((-19, 10.4, 128), (-4, 23, 50)), ((-12, 14, 103), (0, 24, 40)), ((-1, 19, 78), (0, 23, 10))]),
        ('cour', 'La cour du fort', 9, [((-1, 19.4, 70), (0, 22.4, 20)), ((0, 21.4, 46), (-10, 23.4, 0)), ((4, 21.4, 28), (-50, 25.4, -6)), ((8, 21.9, 8), (-58, 27.4, 0)), ((-8, 21.4, -6), (-60, 26.4, 0))]),
        ('rempart', 'Les remparts', 8, [((-44, 37, 43.2), (10, 26, 90)), ((-16, 37, 43.2), (20, 22, 140)), ((14, 37, 43.2), (60, 16, 160)), ((36, 38, 43.5), (180, 16, 90))]),
        ('aqueduc', 'Le vieil aqueduc', 7, [((-88.3, 21.6, 82.3), (-150, 14, 160)), ((-106, 21.6, 100), (-180, 10, 200)), ((-124, 21.6, 118), (-186, 10, 220)), ((-142, 21.6, 136), (-186, 12, 226))]),
        ('moulin', 'Le bunker et le moulin', 9, [((-138, 9, 150), (-150, 10, 100)), ((-140, 8, 112), (-180, 10, 90)), ((-150, 8.4, 72), (-200, 20, 30)), ((-176, 11, 46), (-229, 34, 0))]),
        ('hameau', 'Le hameau et la plage', 8, [((186, 8.6, 236), (230, 8, 170)), ((197, 8.6, 206), (236, 8, 140)), ((191, 8.6, 176), (200, 14, 100)), ((196, 8.8, 130), (229, 26, 20)), ((197, 10, 92), (229, 36, 0))]),
        ('galerie', 'Du haut du phare', 7, [((222, 41.9, 10.4), (-40, 6, 90)), ((217.8, 41.9, 5), (-40, 8, 50)), ((216.7, 41.9, 0), (-40, 10, 0)), ((217.8, 41.9, -5), (-40, 8, -60))]),
        ('fin', 'Pagaille', 9, [((140, 90, 240), (0, 12, 20)), ((-60, 110, 280), (0, 8, 10)), ((-240, 130, 250), (0, 6, 0)), ((-340, 140, 120), (0, 4, -10))]),
    ],
    PortBoulon=[
        ('mer', 'Port-Boulon', 9, [((-250, 44, 214), (-40, 10, 28)), ((-200, 40, 164), (-14, 8, 14)), ((-150, 36, 116), (14, 6, 8)), ((-108, 34, 68), (44, 4, -10))]),
        ('base', 'La base et le quai', 9, [((12, 6, 169), (45, 6, 150)), ((36, 6, 159), (46.5, 6, 132)), ((45, 6, 142), (30, 6, 108)), ((35, 6, 123), (25, 6, 75)), ((28.5, 6, 93), (12, 6, 45)), ((25.5, 6.4, 60), (-14, 7, 9))]),
        ('cale', 'La cale sèche', 9, [((-90, 7.5, 36), (-30, 0, 0)), ((-73.5, 6, 21), (-30, -8, 12)), ((-43.5, -8.4, 20.6), (0, -11, 9)), ((-20, -9.4, 20.6), (30, -10.5, 8)), ((8, -9.4, 20.6), (54, -10, 6))]),
        ('halle', 'La halle aux poissons', 9, [((-78, 6.2, 48), (-69, 6, 90)), ((-80, 6, 70), (-69, 6, 111)), ((-77.4, 6, 93), (-81, 6, 126)), ((-78, 6.2, 112), (-90, 6, 120))]),
        ('rempart', 'Les remparts', 8, [((124.5, 19, 129), (126, 17, 75)), ((123.6, 19, 93), (125.4, 17, 45)), ((125.4, 19, 68), (125.4, 17, 30)), ((125.4, 19, 51), (108, 30, 0)), ((124.8, 19.6, 32), (60, 10, -15))]),
        ('hangar', 'Le chantier naval', 7, [((82.5, 6.4, 48), (72, 6, 90)), ((75, 6.2, 69), (66, 6, 108)), ((71, 6.6, 90), (51, 11, 120)), ((69, 7.4, 111), (48, 12, 87))]),
        ('fin', 'Pagaille', 9, [((144, 46, 138), (0, 4, 14)), ((90, 62, 186), (0, 2, 6)), ((0, 80, 219), (0, 0, 0)), ((-93, 94, 225), (0, -2, -6))]),
    ])

# Photo : place de la caméra, point regardé. À ranger dans sortie/carte/photos/<Map>_<nom>.jpg
PHOTOS = dict(
    FortFracas={
        '01_vue_d_ensemble': ((250, 170, 330), (-10, -6, 10)), '02_cour_du_fort': ((34, 21.4, 34), (-40, 22.4, -14)), '03_fort_vu_du_village': ((16, 8.8, 160), (-10, 20, 40)),
        '04_remparts': ((-46, 36.9, 52), (30, 22.4, 0)), '05_place_du_village': ((-6, 9.6, 284), (10, 12, 190)), '06_hameau_et_plage': ((206, 8.6, 214), (236, 10, 120)),
        '07_vue_du_phare': ((221.5, 41.9, 11), (-40, 4, 70)), '08_moulin': ((-150, 9, 84), (-229, 32, 0)), '09_aqueduc_et_bunker': ((-140, 8.6, 186), (-150, 14, 80)),
        '10_mitrailleuse_du_bunker': ((-166, 7.3, 104.4), (-161.5, 6.3, 97.7)), '11_camp': ((8, 6, 416), (-14, 7, 360)), '12_sortie_du_camp': ((0, 6, 392), (10, 9, 300))},
    PortBoulon={
        '01_vue_d_ensemble': ((150, 84, 170), (-8, -6, 0)), '02_quai_et_ferry': ((14, 6, 66), (-60, 11, 0)), '03_rue_du_cafe': ((30, 5, 128), (-40, 8, 110)),
        '04_halle': ((-46, 5, 78), (-80, 5, 118)), '05_hangar': ((48, 6, 74), (80, 8, 118)), '06_rempart': ((126, 19, 74), (40, 6, -10)),
        '07_sous_le_ferry': ((-68, -12, 21), (30, -4, 2)), '08_passerelle_du_ferry': ((-22, 25.5, 8), (60, 8, 60))})


def trajet(cles, n):
    """n places de caméra le long du trajet, à allure constante, et sa longueur. La même courbe que dans carte_film.luau."""
    P = np.array([c[0] for c in cles], float); long = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; N = len(cles)

    def sur(l):
        i = min(int(np.searchsorted(long, l, 'right') - 1), N - 2); a, b, la, lb = P[i], P[i + 1], long[i], long[i + 1]; h = lb - la; s = (l - la) / h
        m0 = (b - P[i - 1]) / (lb - long[i - 1]) if i > 0 else (b - a) / h; m1 = (P[i + 2] - a) / (long[i + 2] - la) if i + 2 < N else (b - a) / h
        return a * (2 * s ** 3 - 3 * s ** 2 + 1) + m0 * h * (s ** 3 - 2 * s ** 2 + s) + b * (3 * s ** 2 - 2 * s ** 3) + m1 * h * (s ** 3 - s ** 2)
    return np.array([sur(l) for l in np.linspace(0, long[-1], n)]), long[-1]


def au_plus_pres(tri, bas, haut, p, r):
    """Distance de p au décor le plus proche, et le numéro de son triangle ; (r, -1) s'il n'y a rien à moins de r."""
    g = np.flatnonzero(((bas < p + r) & (haut > p - r)).all(1))
    if not len(g): return r, -1
    T = tri[g]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); dedans, d = np.ones(len(g), bool), np.full(len(g), np.inf)
    for i in range(3):   # le bord le plus proche, sauf si p est juste au-dessus du triangle : alors, la distance à son plan
        o, c = T[:, i], T[:, (i + 1) % 3] - T[:, i]; s = np.clip(((p - o) * c).sum(1) / np.maximum((c * c).sum(1), 1e-12), 0, 1)
        d = np.minimum(d, np.linalg.norm(o + s[:, None] * c - p, axis=1)); dedans &= (np.cross(c, p - o) * n).sum(1) >= 0
    plat = np.linalg.norm(n, axis=1); dedans &= plat > 1e-9; d[dedans] = np.abs(((p - T[:, 0]) * n).sum(1))[dedans] / plat[dedans]; i = int(d.argmin())
    return (float(d[i]), int(g[i])) if d[i] < r else (r, -1)


def preparer(carte):
    import carte_trous
    tri, piece, noms = carte_trous.triangles(os.path.join(ICI, '..', 'sortie', 'carte', 'brut', carte)); bas, haut = tri.min(1), tri.max(1); mal = 0

    def dire(nom, places, l=0, duree=1):
        D = [au_plus_pres(tri, bas, haut, p, 2.5) for p in places]; d, t = min(D); i = D.index((d, t)); mal = d < LOIN
        print(f'{nom:26s}', f'{l:4.0f} studs, {l / duree:2.0f} par seconde' if l else ' ' * 26, f'  au plus près {d:.1f}' + ('' if t >= 0 else ' ou plus'), f'({noms[piece[t]]}, vers {np.round(places[i], 1).tolist()})' if t >= 0 else '', 'TROP PRÈS' if mal else ''); return mal
    for nom, _, duree, cles in PLANS[carte]: places, l = trajet(cles, 121); mal += dire(nom, places, l, duree)
    for nom, (ou, _) in PHOTOS[carte].items(): mal += dire(nom, np.array([ou], float))
    v = lambda p: '{ ' + ', '.join(f'{q:g}' for q in p) + ' }'; paire = lambda c: f'{{ {v(c[0])}, {v(c[1])} }}'
    lua = 'Visite.plans = {\n' + ''.join(f'\t{n} = {{ titre = "{t}", duree = {d}, cles = {{ {", ".join(map(paire, c))} }} }},\n' for n, t, d, c in PLANS[carte]) + '}\n'
    lua += 'Visite.photos = {\n' + ''.join(f'\t["{n}"] = {paire(c)},\n' for n, c in PHOTOS[carte].items()) + '}'
    modele = open(os.path.join(ICI, 'carte_film.luau'), encoding='utf8').read(); assert modele.count('-- PLACES') == 1
    sortie = os.path.join(ICI, '..', 'jeu', 'construction', f'Visite_{carte}.luau'); os.makedirs(os.path.dirname(sortie), exist_ok=True)
    open(sortie, 'w', encoding='utf8', newline='\n').write(modele.replace('-- PLACES', lua)); print('écrit :', os.path.normpath(sortie)); return mal


def fin_du_clap(prise, jusque=12):
    """L'instant, en secondes, où s'éteint l'écran blanc du début."""
    q = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'frame=pts_time', '-of', 'csv=p=0', '-read_intervals', f'%+{jusque}', prise], capture_output=True, text=True).stdout.split()
    t = [float(x.strip(',')) for x in q if x.strip(',')]
    brut = subprocess.run(['ffmpeg', '-v', 'error', '-t', str(jusque), '-i', prise, '-vf', 'scale=32:18', '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    clair = np.frombuffer(brut, np.uint8).reshape(-1, 18 * 32).mean(1); blancs = [i for i in range(min(len(clair), len(t) - 1)) if clair[i] > 248]
    assert blancs, f'pas de clap dans {prise}'; return t[blancs[-1] + 1]


def monter(sortie, prises):
    with tempfile.TemporaryDirectory() as d:
        def morceau(q):
            i, p = q; prise, debut, duree = p.rsplit(':', 2); debut, duree = float(debut), float(duree); m = os.path.join(d, f'{i}.mp4').replace('\\', '/')
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{fin_du_clap(prise) + .04 + debut:.3f}', '-t', f'{duree:.3f}', '-i', prise, '-vf', 'fps=30,format=yuv420p' + (',fade=t=in:st=0:d=0.35' if debut else ''),
                            '-af', f'volume=17dB,alimiter=limit=0.9:level=false,aresample=48000,afade=t=in:st=0:d=0.3,afade=t=out:st={duree - .35}:d=0.35',   # Studio enregistre très bas
                            '-c:v', 'libx264', '-preset', 'medium', '-crf', '23', '-threads', '4', '-c:a', 'aac', '-b:a', '160k', m], check=True, stdin=subprocess.DEVNULL); return m
        with ThreadPoolExecutor(2) as e: M = list(e.map(morceau, enumerate(prises)))
        liste = os.path.join(d, 'liste.txt'); open(liste, 'w').write(''.join(f"file '{m}'\n" for m in M))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', liste, '-c', 'copy', '-movflags', '+faststart', sortie], check=True, stdin=subprocess.DEVNULL)
    print(sortie, round(os.path.getsize(sortie) / 1e6, 1), 'Mo')


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == 'preparer' and sys.argv[2] in PLANS: sys.exit(1 if preparer(sys.argv[2]) else 0)
    elif len(sys.argv) > 3 and sys.argv[1] == 'monter': monter(sys.argv[2], sys.argv[3:])
    else: sys.exit(__doc__)
