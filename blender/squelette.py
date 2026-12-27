"""Squelette d'une main droite, poing fermé (la gauche est son miroir) : centres des articulations, rayons, charnières.
Repère : l'axe Z est celui de la chose tenue (pouce vers +Z), l'avant-bras part vers -Y, le dos de la main est du côté +X.
Tout le reste en découle : la peau et ses plis (peau.py), les gestes (gestes.py), les contacts (contact.py) et le jeu."""
import numpy as np


# ---------------------------------------------------------------- rotations
def unite(v): v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def tourner(v):
    """Vecteur rotation (radians) -> matrice 3x3."""
    a = float(np.linalg.norm(v))
    if a < 1e-9: return np.eye(3)
    x, y, z = np.asarray(v, float) / a; K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]]); return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K


def autour(p, R): m = np.eye(4); m[:3, :3] = R; m[:3, 3] = p - R @ p; return m
def porter(m, p): return m[:3, :3] @ np.asarray(p, float) + m[:3, 3]


def _charniere(R):
    """Axe et angle (degrés) d'une rotation."""
    v = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]); s = np.linalg.norm(v); return v / s, float(np.degrees(np.arctan2(s, np.trace(R) - 1)))


# ---------------------------------------------------------------- os
def _doigt(base, longueurs, angles, dz=(0, 0, 0)):
    """Centres jointure, milieu, bout, extrémité ; angles = direction de chaque phalange depuis +Y vers -X (degrés)."""
    P = [np.array(base, float)]
    for L, a, z in zip(longueurs, np.radians(angles), dz): P.append(P[-1] + np.array([-L * np.sin(a), L * np.cos(a), z]))
    return np.array(P)


INDEX = _doigt((.326, -.035, .296), (.322, .252, .18), (23, 95, 130), (0, -.004, -.008))
MAJEUR = _doigt((.338, 0, .098), (.338, .268, .185), (29, 100, 136), (0, -.002, -.004))
PETIT = _doigt((.314, -.04, -.288), (.294, .218, .155), (22, 92, 128), (.004, .01, .012))
_s = .513  # l'annulaire est entre les deux autres, sur les mêmes charnières
ANNULAIRE = MAJEUR + (PETIT - MAJEUR) * _s; ANNULAIRE[3] = ANNULAIRE[2] + _doigt((0, 0, 0), (.182,), (133,), (.003,))[1]
POUCE = np.array([(.085, -.33, .19), (-.165, -.2, .305), (-.25, .04, .345)])
CENTRES = {'Index': INDEX, 'Majeur': MAJEUR, 'Annulaire': ANNULAIRE, 'Petit': PETIT, 'Pouce': POUCE}
RAYONS = {'Index': (.118, .114, .110, .106), 'Majeur': (.121, .117, .113, .109), 'Annulaire': (.118, .114, .110, .106), 'Petit': (.108, .104, .100, .096), 'Pouce': (.146, .127, .115)}
RACINES = {'Index': (.135, -.5, .085), 'Majeur': (.135, -.5, .03), 'Annulaire': (.135, -.5, -.03), 'Petit': (.135, -.5, -.085), 'Pouce': (.15, -.5, .06)}  # chaque doigt se prolonge dans la paume jusqu'ici
POIGNET, RAYON_POIGNET = (.16, -.66, 0.), .203

# ---------------------------------------------------------------- charnières
ECARTS = {'Index': 7., 'Majeur': 1.5, 'Annulaire': -4., 'Petit': -10.}  # les doigts s'écartent un peu quand la main s'ouvre (degrés)
OUVERTURES = {'Index': (-30, -67, -32), 'Majeur': (-34, -66, -33), 'Annulaire': (-34, -66, -33), 'Petit': (-34, -66, -33)}
_axe = lambda n, i: np.array([0, 0, 1.]) if n == 'Index' else unite(MAJEUR[i] - PETIT[i])  # les trois derniers doigts plient sur la même ligne


def _os():
    r = {'Paume': ((0, 0, 0), (0, 0, 1), 0., None, None)}  # pivot, axe, angle quand la main est grande ouverte (degrés), parent, commande
    for n in ('Index', 'Majeur', 'Annulaire', 'Petit'):
        for i, a in enumerate(OUVERTURES[n]):
            u = _axe(n, i)
            if i == 0: u, a = _charniere(tourner(np.array([1., 0, 0]) * np.radians(ECARTS[n])) @ tourner(u * np.radians(a)))
            r[f'{n}{i + 1}'] = (CENTRES[n][i], u, a, f'{n}{i}' if i else 'Paume', 'index' if n == 'Index' else 'doigts')
    r['Pouce1'] = (POUCE[0], unite((.33, 0, .94)), 28., 'Paume', 'pouce'); r['Pouce2'] = (POUCE[1], unite(-np.cross(POUCE[1] - POUCE[0], POUCE[2] - POUCE[1])), 36., 'Pouce1', 'pouce')
    return {k: (tuple(float(x) for x in p), tuple(float(x) for x in u), float(a), parent, c) for k, (p, u, a, parent, c) in r.items()}


ARTICULATIONS = _os()
COMMANDES = {'doigts': 0, 'index': 1, 'pouce': 2}
OS = [*ARTICULATIONS, 'Bras']  # l'avant-bras tourne autour du poignet : voir gestes.py


def plier_doigts(d=(1, 1, 1), cote=1, ecart=None):
    """Matrices des os d'une main dans son repère, sans l'avant-bras. d = (doigts, index, pouce) : 1 = fermé, 0 = ouvert ; cote = -1 pour la gauche.
    ecart = écartement de plus à la base de chaque doigt (degrés), pour la pose où la peau est modelée."""
    r = {}
    for n, (p, u, a, parent, c) in ARTICULATIONS.items():
        if parent is None: r[n] = np.eye(4); continue
        R = tourner(np.array((u[0] * cote, u[1], u[2])) * np.radians(a * (1 - d[COMMANDES[c]])) * cote)
        if ecart and n[-1] == '1' and n[:-1] in ecart: R = tourner(np.array([1., 0, 0]) * np.radians(ecart[n[:-1]])) @ R
        r[n] = r[parent] @ autour(np.array((p[0] * cote, p[1], p[2])), R)
    return r


# La peau est modelée main un peu ouverte, doigts écartés : aucun doigt n'en touche un autre, et la pose la plus vue (main fermée sur une arme) est toute proche.
POSE_PEAU = {**plier_doigts((.56, .56, .55), 1, {'Index': 13., 'Majeur': 4., 'Annulaire': -4., 'Petit': -13.}), 'Bras': np.eye(4)}
PARENTS = {k: (ARTICULATIONS[k][3] if k != 'Bras' else 'Paume') for k in OS}


def repos(cote=1):
    """Place de chaque os (4x4, l'origine sur son articulation) dans la main telle qu'elle est modelée ; cote = -1 pour la gauche."""
    r = {}
    for k in OS: m = np.eye(4); m[:3, 3] = POIGNET if k == 'Bras' else ARTICULATIONS[k][0]; m[0, 3] *= cote; r[k] = modelee(k, cote) @ m
    return r


def modelee(k, cote=1): s = np.diag([float(cote), 1, 1, 1]); return s @ POSE_PEAU[k] @ s  # matrice de l'os k dans la pose modelée
