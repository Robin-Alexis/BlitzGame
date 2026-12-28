"""La main gantée des personnages : la même qu'à la première personne (peau.py), poing fermé."""
import numpy as np
from numba import njit
import peau, squelette as Q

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
