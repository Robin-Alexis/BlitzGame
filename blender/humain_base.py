"""Le modèle humain de départ (MakeHuman, domaine public CC0) : son corps, ses curseurs d'artistes (nez, mâchoire, yeux, âge, muscles...), ses peaux, ses habits.
Tout est lu dans humains/, rassemblé par humain_rassembler.py. Unités : décimètres, y vers le haut, visage vers +Z."""
import json, os
import numpy as np
from PIL import Image

ICI = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'humains')
ZONES = ('lips', 'ears', 'eyelids', 'inside-mouth')                       # lèvres, oreilles, paupières, bouche
_corps = np.load(ICI + '/corps.npz'); _reglages = np.load(ICI + '/reglages.npz')
V, Q, UV = _corps['V'].astype(float), _corps['Q'].astype(int), _corps['UV'].astype(float)   # points ; carrés de la peau ; place de leurs coins dans l'image
ZONE = {n: _corps['zone_' + n].astype(float) for n in ZONES}
GROUPES = {k: np.concatenate([np.arange(a, b + 1) for a, b in v]) for k, v in json.loads(str(_corps['groupes'])).items() if v}


def poids():
    """{os d'origine : part de chaque point}."""
    r = {}
    for k, n in enumerate(_corps['os']): a = r[str(n)] = np.zeros(len(V)); np.add.at(a, _corps[f'poids_{k}_i'], _corps[f'poids_{k}_v'])
    return r


def appliquer(P, reglages):
    """Règle des curseurs : {'nose/nose-hump-incr': .3, 'eyes/*-eye-scale-incr': .2 (les deux côtés)...}. Les noms sont ceux des dossiers « targets » de MakeHuman."""
    P = P.copy()
    for nom, w in reglages.items():
        for n in ([nom.replace('*-', 'l-'), nom.replace('*-', 'r-')] if '*-' in nom else [nom]):
            if n + '|i' not in _reglages: raise KeyError(f'curseur inconnu : {n}')
            P[_reglages[n + '|i'].astype(int)] += _reglages[n + '|d'] * w
    return P


class Pose:
    """Un habit ou des sourcils, posés sur un corps réglé W : P = ses points, F = ses faces, U = leur place dans l'image, I et K = les points du corps suivis et leurs parts."""
    def __init__(s, fichier, W):
        d = np.load(f'{ICI}/{fichier}.npz'); e = np.array([abs(W[int(a), k] - W[int(b), k]) / c if c else 1. for k, (a, b, c) in enumerate(d['echelle'])]); s.I, s.K = d['I'].astype(int), d['K'].astype(float); s.P = (W[s.I] * s.K[:, :, None]).sum(1) + d['D'] * e; s.F = d['F'].astype(int); s.U = d['U'].astype(float) if 'U' in d else None


def image(nom, mode='RGB'): return Image.open(f'{ICI}/{nom}.webp').convert(mode)
