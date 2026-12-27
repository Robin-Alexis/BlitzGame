"""Les personnages, étape 1 : ossature, pose modelée, poids des os, et tout ce que les classes partagent (python système).
   python personnages.py <Classe> <dossier>      modèle fin -> <dossier>/<Classe>_fin.npz, que personnages_maillage.py allège et déplie
Un personnage = une ossature (Ossature) et une liste de pièces (Piece), chacune une forme lisse (personnages_formes.py). Les pièces
s'enfoncent les unes dans les autres, ce qui est caché est coupé, et le tout devient un seul maillage plié par quinze os.
Une classe par fichier : personnages_<classe>.py, qui donne OSSATURE, PALETTES et pieces().
Repère de Roblox, origine au centre de la racine (HumanoidRootPart), un corps d'échelle 1 ; l'échelle de la classe s'applique à la fin."""
import importlib, sys
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from numba import njit
from scipy.spatial import cKDTree
import peau, squelette as Q
from personnages_formes import *
from squelette import autour, tourner, unite

CLASSES = ('Soldat', 'Mitrailleur', 'Medecin', 'Sniper', 'Furtif', 'Demolisseur', 'Ingenieur')
SOL = -3.006  # le dessous des semelles

# ---------------------------------------------------------------- os
MEMBRES = ('UpperArm', 'LowerArm', 'Hand', 'UpperLeg', 'LowerLeg', 'Foot')
OS = ['LowerTorso', 'UpperTorso', 'Head'] + [c + m for m3 in (MEMBRES[:3], MEMBRES[3:]) for c in ('Left', 'Right') for m in m3]
RANG = {k: i for i, k in enumerate(OS)}
PORTEURS = {'UpperTorso': 'LowerTorso', 'Head': 'UpperTorso', 'UpperArm': 'UpperTorso', 'LowerArm': 'UpperArm', 'Hand': 'LowerArm',
            'UpperLeg': 'LowerTorso', 'LowerLeg': 'UpperLeg', 'Foot': 'LowerLeg'}
# L'articulation qui porte chaque os, et sa place sur un corps debout, bras pendants (côté droit). Une classe peut en déplacer.
PIVOTS = {'LowerTorso': 'bassin', 'UpperTorso': 'taille', 'Head': 'cou', 'UpperArm': 'epaule', 'LowerArm': 'coude', 'Hand': 'poignet',
          'UpperLeg': 'hanche', 'LowerLeg': 'genou', 'Foot': 'cheville'}
ARTICULATIONS = {'bassin': (0, -.54, 0), 'taille': (0, -.22, 0), 'cou': (0, 1.10, 0), 'epaule': (.66, .84, 0), 'coude': (.90, .02, 0),
                 'poignet': (.98, -.72, 0), 'hanche': (.30, -.58, 0), 'genou': (.36, -1.74, 0), 'cheville': (.38, -2.74, 0)}


def cote(os_):
    """Nom sans côté, et côté (1 = droite, -1 = gauche, 0 = milieu)."""
    for debut, c in (('Right', 1), ('Left', -1)):
        if os_.startswith(debut): return os_[len(debut):], c
    return os_, 0


def porteur(os_):
    """L'os qui porte celui-ci (None pour le bassin)."""
    nom, c = cote(os_); p = PORTEURS.get(nom)
    return p if p is None or p in OS else ('Right' if c > 0 else 'Left') + p


GAUCHE = [RANG[k.replace('Right', 'Left') if 'Right' in k else k.replace('Left', 'Right')] for k in OS]  # rang de l'os symétrique
AXES_MAIN = np.array([1., -1, -1])  # main de squelette.py -> bras pendant : doigts vers le bas, pouce devant, dos vers l'extérieur


class Ossature:
    """Les articulations d'un personnage et tout ce qui en découle. echelle = taille du personnage entier ; main, arme = taille de ses gants
    et de ses armes à côté de ceux de la première personne ; ecart = angle (degrés) dont les bras sont levés de côté dans la pose modelée ;
    places = articulations déplacées. prise = le milieu de ce que tient la main, depuis le poignet, bras pendant."""

    def __init__(s, echelle=1., main=.44, arme=.46, ecart=34., **places):
        assert not set(places) - set(ARTICULATIONS), places
        s.echelle, s.main, s.arme, s.points = echelle, main, arme, {k: np.array(places.get(k, v), float) for k, v in ARTICULATIONS.items()}
        s.pivots = {k: s.points[PIVOTS[cote(k)[0]]] * (cote(k)[1] or 1, 1, 1) for k in OS}
        s.tour = tourner((0, 0, np.radians(ecart))); s.modelee = {'RightUpperArm': s.tour, 'LeftUpperArm': s.tour.T}
        s.modele = s.poser(s.modelee); s.prise = -np.array(Q.POIGNET) * AXES_MAIN * main; s._poids = None

    # --- poses
    def poser(s, pose=None):
        """Déplacement (4x4) de chaque os depuis le corps debout ; pose = {os: rotation 3x3 autour de son articulation, 'place': déplacement du bassin}."""
        pose = pose or {}; r = {}
        for k in OS:
            m = autour(s.pivots[k], np.array(pose.get(k, np.eye(3)), float)); p = porteur(k)
            if p is None: m[:3, 3] += pose.get('place', (0, 0, 0))
            r[k] = m if p is None else r[p] @ m
        return r

    def repos(s):
        """Place (4x4) de chaque os dans la pose modelée : son articulation, et sa rotation depuis le corps debout."""
        r = {}
        for k in OS: r[k] = s.modele[k].copy(); r[k][:3, 3] = s.modele[k][:3, :3] @ s.pivots[k] + s.modele[k][:3, 3]
        return r

    def suivre(s, P, N, W, places):
        """Points et normales du maillage quand les os ont bougé (places = ce que rend poser) : chaque point suit le mélange de ses os."""
        m = np.array([(places[k] @ np.linalg.inv(s.modele[k]))[:3] for k in OS]); m = np.tensordot(W, m, 1)
        return np.einsum('nij,nj->ni', m[:, :, :3], P) + m[:, :, 3], unite(np.einsum('nij,nj->ni', m[:, :, :3], N))

    # --- bras : dessinés le long du corps, puis levés
    def lever(s, f): e = s.points['epaule']; return Forme(lambda P: f((P - e) @ s.tour + e))   # une forme du bras droit pendant -> dans la pose modelée
    def pendre(s, P): e = s.points['epaule']; return (P - e) @ s.tour + e                      # points de la pose modelée -> bras droit pendant
    def debout(s, P, N):
        """Normales sur le corps debout : celles des bras sont redescendues, des deux côtés."""
        c = np.where(P[:, :1] < 0, -1., 1.) * (1, 0, 0) + (0, 1, 1); d = unite(s.points['coude'] - s.points['epaule']) @ s.tour.T
        b = peau.douce(((P * c - s.points['epaule']) @ d - .02) / .16)[:, None]; n = N * c; return unite(n * (1 - b) + (n @ s.tour) * b) * c

    # --- main gantée
    def vers_main(s, P): return (P - s.points['poignet']) / s.main * AXES_MAIN + Q.POIGNET     # points du bras pendant -> repère de la main

    def gant(s, epais=.035, manchette=(-.70, -.90), ample=1.):
        """Le gros gant, poing fermé, sa manchette (ample = sa largeur) et l'ourlet, dans le repère du bras pendant."""
        y0, y1 = manchette; e = s.main; vers = s.vers_main; c = lambda y, r: (y, Q.POIGNET[0], 0, r * ample, r * ample * 1.02, r * ample * 1.02, 2.1)
        def main(P): h = vers(P); return -fondre(-(poing(h)[0] - epais - .012 * peau.douce((h[:, 0] - .15) / .12)), h[:, 1] - y1 - .04, .02) * e  # coupé au poignet
        m = fuseau([c(y1, .345), c(y1 + .05, .338), c((y0 + y1) / 2, .305), c(y0, .285), c(y0 + .12, .27)], .03)
        b = tore((Q.POIGNET[0], y1 + .035, 0), (0, 1, 0), .335 * ample, .036, 1.15)
        return reunir(.05 * e, Forme(main), Forme(lambda P: m(vers(P)) * e)).fondu(Forme(lambda P: b(vers(P)) * e), .012)

    # --- poids
    def poids(s, P):
        if s._poids is None: s._poids = Poids(s)
        return s._poids(P)

    def poids_piece(s, p, V):
        """Poids des points d'une pièce (celle de droite si elle est double)."""
        if isinstance(p.os, str): W = np.zeros((len(V), len(OS))); W[:, RANG[p.os]] = 1; return W
        if p.os is not None: c = V.mean(0, keepdims=True) if p.os is True else np.array([p.os], float); return np.repeat(s.poids(c), len(V), 0)
        W = s.poids(V)
        for k in p.sans:   # ces os-là ne la tirent pas : leur part va à celui qui les porte
            for c in ('Right', 'Left') if k in MEMBRES else ('',): W[:, RANG[porteur(c + k)]] += W[:, RANG[c + k]]; W[:, RANG[c + k]] = 0
        return W


# ---------------------------------------------------------------- pièces
class Piece:
    """nom, forme ; peindre(p) = sa couleur (peinture_personnages.py), None pour une pièce invisible qui ne sert qu'à couper ce qu'elle cache ;
    h = finesse du maillage ; os = nom d'un os si la pièce est rigide, True si elle suit d'un bloc l'endroit où elle est posée ; double = la pièce de
    droite sert aussi à gauche, en miroir ; place = part de l'image ; cache = ce qui est plus profond que cela dans une autre pièce est coupé (None :
    jamais) ; cachant = elle peut cacher les autres et leur faire de l'ombre ; detail > 1 = plus de triangles qu'ailleurs ; coupe = l'axe (0, 1, 2) le
    long duquel la pièce est coupée en deux pour être dépliée ; corps = elle compte dans les zones de touche (ni le sac, ni ce qui dépasse ; corps(P) :
    seulement ces points-là) ; tout = la forme entière, quand la pièce n'en est qu'un morceau : deux voisines ont alors la même lumière, et leur raccord
    ne se voit pas ; sans = les os qu'elle ne suit pas (« Hand », « LowerArm » : une manche courte reste au bras) ; jour = part de ciel imposée, pour ce qui
    est caché dans le corps et n'apparaît que lorsqu'il se plie ; grave(P) = petit relief (studs, positif dehors) trop fin pour les triangles (rides, coutures, trame) : il n'existe que
    dans la peinture, qui en tire lumières et creux."""
    def __init__(s, nom, forme, peindre, h=.032, os=None, double=False, place=1., cache=.014, cachant=True, detail=1., coupe=2, corps=False, grave=None, tout=None, sans=(), jour=None):
        s.nom, s.forme, s.peindre, s.h, s.os, s.double, s.place = nom, forme, peindre, h, os, double, place
        s.cache, s.cachant, s.detail, s.coupe, s.corps = cache, cachant, detail, coupe, corps; s.sans, s.jour = sans, jour; s.tout = t = tout or forme; s.gravee = Forme(lambda P: t(P) - grave(P)) if grave else t


def symetrique(V, F, N): return V * (-1, 1, 1), F[:, ::-1], N * (-1, 1, 1)


# ---------------------------------------------------------------- poids des os
LARGEUR = {'taille': .22, 'cou': .10, 'epaule': .20, 'coude': .13, 'poignet': .07, 'hanche': .17, 'genou': .16, 'cheville': .10}  # demi-longueur qui plie


def corps_nu(o):
    """Un corps simple et lisse posé sur l'ossature : il porte les poids, et tout ce qui habille le personnage suit le point du corps juste dessous."""
    a = o.points; dx = a['epaule'][0] - .66; e, c, p, h, g, k = (a[n] for n in ('epaule', 'coude', 'poignet', 'hanche', 'genou', 'cheville'))
    tronc = fuseau([(-.84, 0, 0, .42, .30, .33, 2.3), (-.62, 0, 0, .50, .34, .37, 2.4), (-.26, 0, 0, .45, .32, .31, 2.4), (.04, 0, 0, .53, .36, .34, 2.5),
                    (.40, 0, 0, .64 + dx, .40, .38, 2.6), (.72, 0, .01, .64 + dx, .36, .37, 2.6), (.95, 0, .03, .42, .26, .29, 2.3), (1.10, 0, .04, .24, .22, .23, 2.1)], .08)
    tete = reunir(.08, oeuf((0, 1.68, .01), (.35, .47, .42)), tube([(0, .95, .04), (0, 1.45, 0)], (.25, .25)))
    bras = o.lever(tube([e - (.06, .03, 0), (e + c) / 2 + (.01, 0, 0), c, p, p + (-.03, -.5, 0)], (.24, .22, .19, .15, .22)))
    pied = tube([k + (0, -.08, .08), k + (0, -.10, -.50)], (.18, .17)); jambe = union(tube([h + (-.02, .04, 0), (h + g) / 2, g, k], (.30, .28, .21, .17)), pied)
    return tronc, tete, bras, jambe


def plis(o, P):
    """Où est chaque point par rapport à chaque articulation : -1 = tout entier à l'os d'avant, 0 = sur le pli, 1 = à l'os d'après ; et sa part au bras
    et à la jambe. Les plis sont ceux d'un vrai corps : l'emmanchure, l'aine qui remonte vers la hanche, la fesse qui reste au bassin."""
    a = o.points; d = peau.douce; G = np.abs(P) * (1, 0, 0) + P * (0, 1, 1); tronc, tete, bras, jambe = corps_nu(o); H = o.pendre(G); e, c, p = a['epaule'], a['coude'], a['poignet']; u1, u2 = unite(c - e), unite(p - c)
    r = {'taille': (P[:, 1] - a['taille'][1]) / LARGEUR['taille'], 'cou': (P[:, 1] - a['cou'][1]) / LARGEUR['cou']}
    au_bras = 1 / (1 + np.exp(np.clip((bras(G) - np.minimum.reduce([tronc(P), tete(P), jambe(G)])) / .030, -50, 50))) * d((G[:, 0] - e[0] + .14) / .16 + 1)
    v = H - e; dessus = v @ unite((.66, .75, 0)); r['epaule'] = (v @ unite((.75, -.66, 0)) - np.interp(dessus, (-.20, .10), (-.02, .03))) / np.interp(dessus, (-.20, .10), (.10, LARGEUR['epaule']))   # serré à l'aisselle, large sur l'épaule
    r['coude'] = (H - c) @ unite(u1 + u2) / LARGEUR['coude']; r['poignet'] = ((H - p) @ u2 - .02) / LARGEUR['poignet']; h = a['hanche']
    aine = h[1] - np.interp(G[:, 0] / h[0], (0, .40, 1., 1.70), (.44, .34, .19, .09)) - .30 * np.clip(P[:, 2], -.3, .4); r['hanche'] = (aine - P[:, 1]) / LARGEUR['hanche']
    r['genou'] = (a['genou'][1] - P[:, 1]) / LARGEUR['genou']; r['cheville'] = (a['cheville'][1] - .02 - P[:, 1]) / LARGEUR['cheville']; return r, au_bras, d(r['hanche']) * (1 - au_bras)


def rides(o, P):
    """Relief imaginaire en travers de chaque pli, le temps d'alléger le modèle : il y garde des rangs de points serrés, sept par articulation."""
    r, au_bras, _ = plis(o, P); f = lambda x, k: np.cos(3 * np.pi * np.clip(x, -1.25, 1.25)) * (1 - peau.douce((np.abs(x) - 1.18) / .10)) * k; bas = (P[:, 1] < o.points['hanche'][1] + .15) * (1 - au_bras); haut = np.abs(P[:, 0]) < .5
    l = [f(r['taille'], 1 - au_bras), f(r['cou'], (1 - au_bras) * haut), f(r['epaule'], au_bras), f(r['coude'], au_bras), f(r['hanche'], bas), f(r['genou'], bas)]; return np.where(np.max(np.abs(l), 0) > 0, np.take_along_axis(np.array(l), np.argmax(np.abs(l), 0)[None], 0)[0], 0)


def _poids_nu(o, P):
    """Part de chaque os en chaque point du corps nu, avant lissage."""
    W = np.zeros((len(P), len(OS))); d = peau.douce; droite = P[:, 0] >= 0; r, au_bras, a_la_jambe = plis(o, P); haut = d(r['taille']); cou = d(r['cou']) * (np.abs(P[:, 0]) < .50)
    W[:, RANG['LowerTorso']] = 1 - haut; W[:, RANG['UpperTorso']] = haut * (1 - cou); W[:, RANG['Head']] = haut * cou; b0, b1, b2 = (d(r[k]) for k in ('epaule', 'coude', 'poignet'))
    W *= (1 - au_bras)[:, None]; W[:, RANG['UpperTorso']] += au_bras * (1 - b0)
    for c_, m in (('Right', droite), ('Left', ~droite)):
        for k, v in zip(MEMBRES[:3], (b0 * (1 - b1), b0 * b1 * (1 - b2), b0 * b1 * b2)): W[:, RANG[c_ + k]] += au_bras * v * m
    g, k_ = d(r['genou']), d(r['cheville']); part = (1 - g, g * (1 - k_), g * k_); cote_ = d(P[:, 0] / .08); W *= (1 - a_la_jambe)[:, None]
    for c_, m in (('Right', cote_), ('Left', 1 - cote_)):
        for j, n in enumerate(MEMBRES[3:]): W[:, RANG[c_ + n]] += a_la_jambe * part[j] * m
    return W / W.sum(1, keepdims=True)


class Poids:
    """Poids des os n'importe où : ceux du corps nu juste dessous."""
    def __init__(s, o):
        tronc, tete, bras, jambe = corps_nu(o); V, F, _ = mailler(reunir(.09, tronc, tete, bras.double(), jambe.double(.04)), .055, 2); W = _poids_nu(o, V); E = aretes(F)
        deg = np.bincount(E.ravel(), minlength=len(V))[:, None]
        for _ in range(3): W = .5 * W + .5 * voisins(W, E) / deg
        s.W, s.arbre = W, cKDTree(V)

    def __call__(s, P, k=12):
        d, i = s.arbre.query(P, k); w = np.exp(-((d - d[:, :1]) / .05) ** 2); w /= w.sum(1, keepdims=True); return peau.resserrer((s.W[i] * w[..., None]).sum(1))


# ---------------------------------------------------------------- mains gantées : les mêmes qu'à la première personne, poing fermé
POING = {**Q.plier_doigts((.92, .84, .90)), 'Bras': np.eye(4)}   # à peine ouverte : il faut la place d'une poignée


@njit(cache=True)
def _poing(P, S, deb, T, y0, pas, kd, kt, serre):
    r, g = np.empty(len(P)), np.empty(len(P)); n = len(deb) - 1
    for i in range(len(P)):
        x, y, z = P[i]; d = -peau._fondre(-peau._paume(x, y, z, T, y0, pas), peau.FIN_PALME - y, .1); f = a = b = m = 9.
        for c in range(n):
            m = 9.
            for j in range(deb[c], deb[c + 1]): m = min(m, peau._cone(x, y, z, S[j]))
            if c < n - 1: f = peau._fondre(f, m, serre); b = min(b, max(a, m)); a = min(a, m)
        r[i] = peau._fondre(peau._fondre(d, f, kd), m, kt); g[i] = b - a if a < d else 9.   # le dernier doigt est le pouce
    return r, g


_MAIN = peau.Forme(POING)
def poing(h, serre=.045):
    """Distance à la main fermée (repère de la main) : la même que peau.py, mais le creux entre deux doigts est arrondi ; et l'écart entre les deux doigts
    les plus proches (0 = juste entre les deux, 9 = ailleurs que sur les doigts), pour y peindre une ombre."""
    return _poing(np.ascontiguousarray(h, float), _MAIN.S, _MAIN.deb, _MAIN.T, peau.PALME[0, 0], _MAIN.PAS, _MAIN.KD, _MAIN.KT, serre)


# ---------------------------------------------------------------- fabrication
def charger(classe):
    """Le module d'une classe : il donne OSSATURE, PALETTES et pieces()."""
    return importlib.import_module('personnages_' + classe.lower())


def fabriquer(pieces, fin=1.):
    """Maille toutes les pièces et coupe ce qui est caché ; rend une liste de (pièce, points, triangles, normales)."""
    with ThreadPoolExecutor(4) as x: brut = list(x.map(lambda p: mailler(p.forme, p.h * fin), pieces))
    formes = [(i, p.forme, p.double, (b[0].min(0), b[0].max(0))) for i, (p, b) in enumerate(zip(pieces, brut)) if p.cachant]

    def cachee(i, V, marge):
        m = np.full(len(V), -1.)
        for j, f, double, (lo, hi) in formes:
            if j == i: continue
            for s in ((1, -1) if double else (1,)):
                X = V * (s, 1, 1); q = np.flatnonzero(((X > lo) & (X < hi)).all(1))
                if len(q): m[q] = np.maximum(m[q], -f(X[q]) - marge)
        return m

    def couper_piece(i):
        p, (V, F, N) = pieces[i], brut[i]
        if p.cache is not None:
            m = cachee(i, V, p.cache)
            if p.double: m = np.minimum(m, cachee(i, V * (-1, 1, 1), p.cache))  # elle sert des deux côtés : coupée si elle est cachée des deux
            if (m > 0).any(): V, F = couper(V, F, m); V, F = nettoyer(V, F)
        return p, V, F, unite(p.tout.pente(V))

    with ThreadPoolExecutor(4) as x: return list(x.map(couper_piece, [i for i, p in enumerate(pieces) if p.peindre]))


def nettoyer(V, F, mini=.012):
    """Enlève les miettes : morceaux isolés plus petits que mini (part de la plus grande étendue)."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    E = aretes(F); n, c = connected_components(coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (len(V), len(V))), directed=False)
    t = np.bincount(c[F[:, 0]], minlength=n); F = F[t[c[F[:, 0]]] > max(12, mini * t.max())]; u, inv = np.unique(F, return_inverse=True); return V[u], inv.reshape(-1, 3)


def main(classe, dossier):
    r = fabriquer(charger(classe).pieces()); d = {}
    for i, (p, V, F, N) in enumerate(r): d.update({f'V{i}': V, f'F{i}': F, f'N{i}': N})
    p = [x[0] for x in r]; np.savez(f'{dossier}/{classe}_fin.npz', n=len(r), noms=[x.nom for x in p], double=[x.double for x in p], place=[x.place for x in p], detail=[x.detail for x in p], coupe=[x.coupe for x in p], **d)
    print('FIN', classe, len(r), 'pieces', sum(len(F) * (1 + p.double) for p, V, F, N in r), 'triangles')


if __name__ == '__main__': main(*sys.argv[1:3])
