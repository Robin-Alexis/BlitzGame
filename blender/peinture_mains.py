"""Peint les mains : une vraie peau (teint, rougeurs, veines, plis, ongles, grain), la mitaine, la toile de la manche et l'écrou de laiton (python système).
   python peinture_mains.py <dossier> [taille]      lit Mains.npz (brigade_mains.py) ; écrit Mains_Bleus et Mains_Rouges :
                                                    _c.jpg (couleur), _m.jpg (vert = rugosité, bleu = métal), _n.png (relief, format OpenGL)
Chaque détail dépend de la place du point sur la main modelée, jamais du dépliage : la peau continue d'une plaque à l'autre, sans raccord.
Rien ne marque une jointure : les plis sont fins et fondus, et les ombres sont une moyenne de plusieurs poses (justes main ouverte ou fermée)."""
import sys
import numpy as np
from numba import njit
from PIL import Image
from scipy.interpolate import CubicSpline
from scipy.ndimage import distance_transform_edt
import gants, peau, squelette as Q, gestes
from gants import GANT, OURLET
from peau import CHAINES, LAITON, MANCHE, PALME, PEAU, REVERS, REVERS_
from peindre_brigade import bruit, hexa, pas, vers

TENUES = {'Bleus': {'revers': '3F74D6', 'manche': '2C56B2', 'gant': '22386F', 'paume': '141F3D', 'clair': '86A3D8', 'signe': 'ancre'},
          'Rouges': {'revers': 'CF4038', 'manche': 'A62B2B', 'gant': '8E2128', 'paume': '4A0F17', 'clair': 'E09084', 'signe': 'engrenage'}}
BLANC = 'F3F1EA'  # emblème des gants
TEINT, PAUME, ROUGE, DORE, VEINE, PLI = 'E2A880', 'EBB595', 'CC6650', 'DBA768', '8FA09C', '94493A'
ONGLE, LUNULE, BORD_ONGLE = 'E5AB92', 'EFC7B3', 'F0DAC2'
OMBRE = np.array([.70, .46, .38], np.float32)  # teinte des creux : la lumière traverse un peu la peau, l'ombre y est chaude
POSES = (((1, .85, 1), .4), ((.75, .7, .75), .35), ((.35, .35, .35), .25))
DEMI_ONGLE = {'Index': (.070, .060), 'Majeur': (.073, .062), 'Annulaire': (.070, .060), 'Petit': (.062, .053), 'Pouce': (.083, .071)}  # demi-longueur, demi-largeur
GRAIN = .019  # taille d'une écaille de peau
FIL = .021    # écart entre deux fils de la toile


# ---------------------------------------------------------------- outils
@njit(cache=True)
def toile(uv, A, surface, t):
    """Pour chaque point de l'image : valeurs interpolées et surface du triangle qui le couvre (-1 = vide)."""
    r = np.zeros((t, t, A.shape[2]), np.float32); s = np.full((t, t), -1, np.int8)
    for q in range(len(uv)):
        ax, ay, bx, by, cx, cy = uv[q, 0, 0] * t - .5, uv[q, 0, 1] * t - .5, uv[q, 1, 0] * t - .5, uv[q, 1, 1] * t - .5, uv[q, 2, 0] * t - .5, uv[q, 2, 1] * t - .5; det = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
        if abs(det) < 1e-9: continue
        for i in range(max(0, int(np.floor(min(ay, by, cy)))), min(t - 1, int(np.ceil(max(ay, by, cy)))) + 1):
            for j in range(max(0, int(np.floor(min(ax, bx, cx)))), min(t - 1, int(np.ceil(max(ax, bx, cx)))) + 1):
                v = ((j - ax) * (cy - ay) - (cx - ax) * (i - ay)) / det; w = ((bx - ax) * (i - ay) - (j - ax) * (by - ay)) / det; u = 1 - v - w
                if min(u, v, w) < -1e-3: continue
                s[i, j] = surface[q]
                for c in range(A.shape[2]): r[i, j, c] = u * A[q, 0, c] + v * A[q, 1, c] + w * A[q, 2, c]
    return r, s


@njit(cache=True)
def sillons(P, m):
    """Grain de la peau : 1 sur les fins sillons qui séparent deux écailles, 0 au milieu d'une écaille ; m = taille d'une écaille."""
    r = np.empty(len(P), np.float32)
    for i in range(len(P)):
        x, y, z = P[i, 0] / m + 900.5, P[i, 1] / m + 900.5, P[i, 2] / m + 900.5; X, Y, Z = int(x), int(y), int(z); a = b = 9.
        for j in range(X - 1, X + 2):
            for k in range(Y - 1, Y + 2):
                for l in range(Z - 1, Z + 2):
                    h = (j * 73856093) ^ (k * 19349663) ^ (l * 83492791); h = ((h ^ (h >> 13)) * 1274126177) & 0x7fffffff; h ^= h >> 11
                    d = (j + (h & 1023) / 1023 - x) ** 2 + (k + ((h >> 10) & 1023) / 1023 - y) ** 2 + (l + ((h >> 20) & 1023) / 1023 - z) ** 2
                    if d < a: b = a; a = d
                    elif d < b: b = d
        d = (np.sqrt(b) - np.sqrt(a)) / .2; r[i] = np.exp(-d * d)
    return r


@njit(cache=True)
def _courbe(U, V, C):
    """Distance des points (U, V) à une ligne C, et place le long d'elle (0 à 1)."""
    r = np.empty((len(U), 2), np.float32)
    for i in range(len(U)):
        m = 1e9; q = 0.
        for j in range(len(C) - 1):
            dx, dy = C[j + 1, 0] - C[j, 0], C[j + 1, 1] - C[j, 1]; t = min(max(((U[i] - C[j, 0]) * dx + (V[i] - C[j, 1]) * dy) / (dx * dx + dy * dy + 1e-12), 0.), 1.); d = (U[i] - C[j, 0] - dx * t) ** 2 + (V[i] - C[j, 1] - dy * t) ** 2
            if d < m: m = d; q = (j + t) / (len(C) - 1)
        r[i, 0] = np.sqrt(m); r[i, 1] = q
    return r


def courbe(*points): p = np.array(points, float); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); return CubicSpline(s, p)(np.linspace(0, s[-1], 24))
def trait(x, large): return np.exp(-(x / large) ** 2)


def lisser(v, E, tours):
    """Moyenne avec les voisins, le long de la peau."""
    deg = np.maximum(np.bincount(E.ravel(), minlength=len(v)), 1)[:, None]; v = v.reshape(len(v), -1)
    for _ in range(tours): v = .4 * v + .6 * peau.voisins(v, E) / deg
    return v


def lumiere(P, N, W):
    """1 = à l'air libre, 0 = coincé entre deux doigts, pour chaque point de la peau. Un doigt ne se fait pas d'ombre à lui-même."""
    num = {k: i for i, k in enumerate(Q.OS)}; part = np.stack([W[:, [num[k] for k in Q.OS if k.rstrip('123') == n]].sum(1) for n in CHAINES] + [W[:, num['Paume']] + W[:, num['Bras']]], 1); sien = part.argmax(1); r = np.zeros(len(P))
    for d, poids in POSES:
        A = gestes.articuler(d); p, n = peau.plier(P, N, W, A); l = peau.lignes(A)
        for h, w in ((.035, .3), (.08, .4), (.16, .3)):
            e = np.full(len(P), 9.)
            for c, nom in enumerate(CHAINES): X, R, S, _ = l[nom]; g = peau.abscisse(p + n * h, X, R, S)[0]; e = np.where(sien == c, e, np.minimum(e, g))
            r += poids * w * np.clip((h - e) / h, 0, 1)
    return 1 - r


# ---------------------------------------------------------------- repères sur la main modelée
class Reperes(gants.Reperes):
    """Où sont aussi les ongles, les veines, les tendons et les lignes de la main."""
    def __init__(s):
        super().__init__(); s.ongle = np.array([DEMI_ONGLE[n] for n in CHAINES])
        s.veines = [(courbe((-.10, -1.0), (-.085, -.8), (-.05, -.6), (-.045, -.42), (.01, -.2), (.03, -.06)), 1.), (courbe((-.052, -.60), (-.10, -.44), (-.13, -.28), (-.165, -.08)), .7), (courbe((.17, -1.3), (.12, -1.12), (.03, -.98), (-.08, -.9)), .85), (courbe((-.21, -1.3), (-.17, -1.1), (-.11, -.93)), .7)]
        s.tendons = [courbe((z * .28, -.62), (z * .62, -.38), (z * .95, -.1)) for z in (.27, .095, -.09, -.255)]
        s.lignes = [(courbe((-.35, -.07), (-.2, -.115), (-.03, -.09), (.11, .0)), 1.), (courbe((.31, -.13), (.14, -.15), (-.06, -.21), (-.25, -.31)), .9), (courbe((.31, -.15), (.17, -.2), (.06, -.32), (.03, -.46), (.05, -.57)), 1.)]


def peau_ici(P, doigt, pouce, M):
    """Relief de la peau (stud) et tout ce que la couleur doit savoir. doigt, pouce = part de ces os dans chaque point."""
    f = M.doigts(P); c = f[:, 0].astype(int); s, a, b = f[:, 2], f[:, 3], f[:, 4]; r = M.bout[c]; dos, creux = pas(a / r, .1, .7), pas(-a / r, .1, .7); tremble = bruit(P, 9, 2, g=3) - .5; J = M.J[c]; y, cs, wd, wp = M.corps(P); main = 1 - np.clip(doigt + pas(pouce, .55, .95), 0, 1)

    # ongles : une plaque bombée, un bourrelet doux autour, un bord libre
    lo, la = M.ongle[c].T; u, v = (s - M.fin[c] + .004) / lo, b / la; n = np.where(u < 0, 2.5, 3.4); d = np.where(a > 0, ((np.abs(u) ** n + np.abs(v) ** n) ** (1 / n) - 1) * la, .2); plaque = pas(-d, -.0015, .0035); libre = plaque * pas(u, .72, .80); tour = trait(d - .012, .010) * pas(-u, -.75, -.25)
    H = plaque * (.0022 + .0030 * pas(-d, 0, .03)) + .0042 * tour - .0052 * trait(d, .0042) * pas(-u, -.85, -.5) + .0022 * libre

    # plis fins : sur le dos des articulations, et dans le creux des doigts
    plis = np.zeros(len(P)); courbure = 1 + 1.3 * (b / r) ** 2; hors = 1 - pas(-d, -.03, -.005)
    for j, l in ((1, ((-.040, .45), (-.022, .8), (-.004, 1.), (.014, .8), (.033, .45))), (2, ((-.020, .55), (-.004, .8), (.013, .5)))):
        for q, k in l: plis += k * (.8 if j == 1 else .6) * dos * trait(s - J[:, j] - q * courbure - tremble * .016, .0052)
    for j, l in ((1, ((-.012, .8), (.010, 1.))), (2, ((0., 1.),))):
        for q, k in l: plis += k * creux * trait(s - J[:, j] - q - .014 * (b / r) ** 2 - tremble * .014, .0062)
    plis += .8 * creux * (c < 4) * (doigt > .4) * (trait(s - J[:, 0] - .118 - tremble * .012, .0062) + .6 * trait(s - J[:, 0] - .140 - tremble * .012, .0055))
    plis *= hors * pas(.05 - f[:, 1], 0, .03); paume = pas(-cs, .25, .7) * main
    for C, k in M.lignes: q = _courbe(wp + tremble * .02, y + tremble * .016, C); plis += k * .95 * paume * trait(q[:, 0], .0078) * pas(q[:, 1], 0, .12) * pas(1 - q[:, 1], 0, .18)
    for q, k in ((-.585, .55), (-.628, .4)): plis += k * paume * trait(y - q - .06 * wp ** 2 - tremble * .016, .0065) * pas(.2 - np.abs(wp), 0, .08)
    for q in (-.60, -.635, -.672): plis += .13 * pas(cs, .3, .8) * trait(y - q - tremble * .03, .0065) * pas(.17 - np.abs(wd), 0, .1)
    H -= .0036 * np.minimum(plis, 1.4)

    # veines et tendons : à peine en relief
    dosmain = pas(cs, .15, .6) * main; veine = np.zeros(len(P)); tendon = np.zeros(len(P))
    for C, k in M.veines: q = _courbe(wd + tremble * .03, y, C); veine = np.maximum(veine, k * trait(q[:, 0], .023) * pas(q[:, 1], 0, .3) * pas(1 - q[:, 1], 0, .3))
    for C in M.tendons: q = _courbe(wd, y, C); tendon = np.maximum(tendon, trait(q[:, 0], .024) * np.sin(np.pi * np.clip(q[:, 1], .001, .999)) ** .7)
    veine *= dosmain; tendon *= dosmain; corde = pas(-cs, .3, .8) * main * np.maximum(trait(wp - .035, .016), .7 * trait(wp + .03, .014)) * pas(-y, .60, .72) * pas(1.12 + y, 0, .35); H += .0036 * veine + .0060 * tendon + .0050 * corde

    # grain : de petites écailles, plus fines dans la paume et absentes des ongles
    interieur = np.clip(creux * (doigt > .5) + paume, 0, 1); lisse = 1 - pas(-d, -.012, 0); g = sillons(P + (tremble * .006)[:, None], GRAIN) * (1 - .55 * interieur) * (1 - .5 * np.clip(doigt + pouce, 0, 1)) * lisse; H = H - .00048 * g + .0045 * (bruit(P, 6, 2, g=6) - .5) * lisse
    return H, dict(c=c, s=s, a=a, b=b, r=r, d=d, u=u, plaque=plaque, libre=libre, tour=tour, plis=np.minimum(plis, 1.4), veine=veine, tendon=tendon, grain=g, interieur=interieur, y=y, dos=dos, cs=cs, main=main)


def toile_ici(P, s):
    """Relief de la toile : sergé, petits plis, coutures piquées au bord du revers."""
    ax = P - np.array(Q.POIGNET, P.dtype); y, t = P[:, 1], np.arctan2(ax[:, 2], ax[:, 0]); k = round(2 * np.pi * .36 / FIL); fil = .5 + .5 * np.sin(k * t + 2 * np.pi * y / FIL + 1.2 * (bruit(P, 14, 2, g=2) - .5)); trame = .5 + .5 * np.sin(k * t * 2 - 4 * np.pi * y / FIL)
    froisse = bruit(np.stack([ax[:, 0], y * 2.6, ax[:, 2]], 1), 4.2, 3, g=9) - .5; H = .0011 * fil + .0004 * trame + .010 * froisse * np.where(s == REVERS_, .7, .9); piqure = np.zeros(len(P))
    for bord in (REVERS[0] - .052, REVERS[1] + .052):
        l = trait(y - bord, .0062) * (s == REVERS_); q = np.abs((t * 54 / (2 * np.pi)) % 1 - .5); piqure = np.maximum(piqure, l * pas(.36 - q, 0, .07)); H = H - .0030 * trait(y - bord, .017) * (s == REVERS_) * (.75 + .25 * np.cos(54 * t))
    return H + .0034 * piqure, dict(fil=fil, froisse=froisse, piqure=piqure, y=y, t=t)


def ancre(x, y):
    """Distance au dessin de l'ancre (négative dedans), pour un cercle de rayon 1 ; y vers le haut."""
    seg = lambda ax, ay, bx, by, r: np.hypot(x - ax - (bx - ax) * (t := np.clip(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1)), y - ay - (by - ay) * t) - r
    x = np.abs(x); anneau = np.abs(np.hypot(x, y - .47) - .115) - .055; bras = np.where(y < .10, np.abs(np.hypot(x, y - .06) - .50) - .075, 9.)
    patte = np.maximum.reduce([(x - .50) * .87 + (y - .33) * .49, (.50 - x) * .87 + (y - .33) * .49, .02 - y + .12 * (x - .5)]); r = np.minimum.reduce([anneau, seg(0, .33, 0, -.5, .07), seg(0, .18, .27, .18, .06), bras, patte]); return r


def engrenage(x, y):
    """Distance au dessin de l'engrenage (négative dedans), pour un cercle de rayon 1."""
    r, a = np.hypot(x, y), np.arctan2(y, x); dent = pas(np.cos(8 * a), -.25, .25); return np.maximum(r - (.47 + .15 * dent), .20 - r)


def gant_ici(P, s, M):
    """Relief du gant : cuir souple, coutures sur les côtés, sangle et emblème."""
    cote, q, f = M.cote(P); y, _, wd, _ = M.corps(P); bord = (cote + .30) * (.26 + (.12 - .26) * q); paume = pas(-bord, -.002, .003); bande = pas(gants.sangle(P), -.001, .003); t = gants.patte(P); rabat = pas(t, -.001, .003); nu = 1 - bande
    froisse = bruit(np.stack([P[:, 0], y * 1.7, P[:, 2]], 1), 4.2, 3, g=9) - .5; grain = sillons(P, .024); H = .0060 * froisse * (1 - .6 * bande) - .00040 * grain * nu; joint = trait(bord, .0050) * nu; H -= .0046 * joint
    v = (1 - q) * y + q * f[:, 2]; pique = np.maximum(trait(np.abs(bord) - .015, .0042) * pas(np.abs((v / .034) % 1 - .5), .10, .18) * nu, trait(t - .017, .0045) * pas(np.abs(((P[:, 1] + np.arctan2(P[:, 2], P[:, 0] - Q.POIGNET[0]) * .24) / .030) % 1 - .5), .10, .18)); H += .0022 * pique + .0030 * rabat - .0036 * trait(gants.sangle(P), .0055)
    x0, y0, e = P[:, 2] - .012, P[:, 1] - gants.EMBLEME[0], gants.EMBLEME[1]; dos = P[:, 0] > .2; signes = {n: pas(-g(x0 / e, y0 / e) * e, -.0018, .0018) * dos for n, g in (('ancre', ancre), ('engrenage', engrenage))}
    return H, dict(paume=paume, bande=bande, rabat=rabat, froisse=froisse, grain=grain, joint=joint, pique=pique, signes=signes)


# ---------------------------------------------------------------- peinture
def peindre_gant(p, L, e, s, m, t):
    """Couleur et rugosité du gant : cuir lisse et un peu brillant, plus sombre dans la paume, emblème blanc."""
    un = lambda h: np.repeat(hexa(h)[None], len(p), 0); lent = bruit(p, 2.6, 3, g=4) - .5; X = un(t['gant']) * (1 + .20 * m['froisse'] + .12 * lent)[:, None]; X = vers(X, t['paume'], .92 * m['paume']); X = vers(X, t['paume'], np.maximum(m['bande'] * (1 - m['rabat']), s == OURLET)); X = X * (1 - .42 * m['joint'] - .05 * m['grain'])[:, None]; X = vers(X, t['clair'], .75 * m['pique'])
    signe = m['signes'][t['signe']]; X = vers(X, BLANC, .97 * signe); X = X * (1 - (1 - L) * .60)[:, None] * (.80 + .28 * e)[:, None]; return X, .33 + .14 * lent + .05 * m['grain'] + .10 * m['paume'] + .10 * signe + .12 * m['joint']


def peindre_peau(p, L, e, m, M):
    """Couleur et rugosité de la peau."""
    X = np.repeat(hexa(TEINT)[None], len(p), 0); lent, vif = bruit(p, 2.3, 3, g=1), bruit(p, 7.5, 3, g=5); bras = pas(-m['y'], .7, 1.2) * m['main']
    X = vers(X, DORE, .34 * pas(lent, .40, .75) * (1 - m['interieur'])); X = vers(X, PAUME, .75 * m['interieur']); X = X * (1 - .05 * bras)[:, None]
    # le sang affleure aux jointures, au bout des doigts, entre les doigts et sous les ongles
    k = np.zeros(len(p))
    for q in M.poings: k = np.maximum(k, .62 * np.exp(-((p - q) ** 2).sum(1) / .088 ** 2))
    for q, f in M.phalanges: k = np.maximum(k, .58 * f * np.exp(-((p - q) ** 2).sum(1) / .066 ** 2))
    bout = pas(m['s'] - M.fin[m['c']], -.09, .08) * pas(m['r'] - m['a'], .2 * .1, .9 * .1); k = np.maximum(k, .55 * bout); k = k + .42 * (1 - L) + .22 * m['tour'] + .16 * m['interieur']; X = vers(X, ROUGE, np.clip(k * (.72 + .56 * vif), 0, .8) * .46)
    X = X * (1 + .070 * (lent - .5) + .085 * (vif - .5))[:, None]; X = vers(X, VEINE, .15 * m['veine']); X = X * (1 + .045 * m['tendon'] - .020 * m['main'] * pas(m['cs'], .2, .7) * pas(m['y'], -.6, -.3))[:, None]
    X = vers(X, PLI, .29 * np.clip(m['plis'], 0, 1.2)); X = X * (1 - .032 * m['grain'])[:, None]
    # ongle : rosé, demi-lune claire à la base, bord libre presque blanc
    o = vers(np.repeat(hexa(ONGLE)[None], len(p), 0), LUNULE, .75 * pas(-m['u'] - .30 * (m['b'] / m['r']) ** 2, .50, .66)); o = o * (1 + .06 * m['b'] / m['r'])[:, None]; o = vers(o, BORD_ONGLE, .9 * m['libre']); X = X + (o - X) * m['plaque'][:, None]; X = vers(X, PLI, .42 * trait(m['d'], .0055) * (m['s'] > 0))
    X = X * (1 - (1 - L)[:, None] * .82 * (1 - OMBRE)); X = X * (1 - (1 - np.array([.66, .47, .40])) * pas(-m['y'], 1.17, 1.275)[:, None])  # entre les doigts, puis dans l'ombre de la manche
    X = X * (1 - (1 - np.array([.62, .46, .40])) * (np.exp(-np.maximum(gants.FIN_BRAS - .012 - p[:, 1], 0) / .030) * .8)[:, None])  # l'ombre de l'ourlet du gant
    X = X * (.84 + .22 * e)[:, None]; rug = .50 + .10 * m['grain'] + .10 * (vif - .5) - .05 * np.clip(k, 0, 1) + .08 * m['interieur'] + .12 * np.clip(m['plis'], 0, 1); return X, rug + (.33 - rug) * m['plaque']


def peindre_toile(p, n, e, s, m, t):
    """Couleur et rugosité de la toile : revers plus clair (l'envers du tissu), manche plus foncée."""
    rev = s == REVERS_; X = np.where(rev[:, None], hexa(t['revers']), hexa(t['manche'])); ax = p - np.array(Q.POIGNET, np.float32); dedans = (ax[:, 0] * n[:, 0] + ax[:, 2] * n[:, 2]) < -.25 * np.hypot(ax[:, 0], ax[:, 2]); creux = peau.drape(m['y'], m['t']) / .04
    X = X * (1 + .13 * (m['fil'] - .5) + .20 * m['froisse'] + .12 * (bruit(p, 2.2, 2, g=4) - .5))[:, None]; X = X * (1 + .34 * np.clip(creux, -.5, .7))[:, None]; X = vers(X, 'FFFFFF', .16 * rev * (trait(m['y'] - REVERS[0] + .010, .016) + trait(m['y'] - REVERS[1] - .010, .016)) * (.6 + .8 * m['fil']))
    X = vers(X, 'F3E7CF', .72 * m['piqure']); X = X * np.where(rev, 1, .42 + .58 * pas(REVERS[1] + .01 - m['y'], 0, .13))[:, None]; X = np.where(dedans[:, None], X * .32, X); return X * (.86 + .19 * e)[:, None], np.where(rev, .84, .88) - .10 * m['piqure']


def peindre_laiton(p, n):
    """L'écrou : laiton chaud, trou sombre."""
    r = np.hypot(p[:, 1] - peau.ECROU, p[:, 2]); return vers(np.repeat(hexa('EDB445')[None], len(p), 0) * (.72 + .36 * pas(n[:, 0], -.2, 1))[:, None], '5A3410', pas(r, .033, .027) * .8), np.full(len(p), .32), np.full(len(p), .7)


def tangentes(P, N, F, uv):
    """Sens de l'image (droite, haut) sur la peau, à chaque coin de triangle : moyenne des triangles d'une même plaque, comme le font les moteurs 3D."""
    a, b = P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]; s, t = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]; det = s[:, 0] * t[:, 1] - t[:, 0] * s[:, 1]; det = np.where(np.abs(det) < 1e-14, 1e-14, det); T = Q.unite((a * t[:, 1:] - b * s[:, 1:]) / det[:, None]) * np.linalg.norm(np.cross(a, b), axis=1, keepdims=True)
    _, inv = np.unique(np.concatenate([F.reshape(-1, 1), np.round(uv.reshape(-1, 2) * 1e5)], 1).astype(np.int64), axis=0, return_inverse=True); inv = inv.reshape(-1); S = np.zeros((inv.max() + 1, 3)); np.add.at(S, inv, np.repeat(T, 3, 0)); T = S[inv].reshape(-1, 3, 3); T = Q.unite(T - N * (T * N).sum(2, keepdims=True)); return T, np.sign(det)


def main(dossier, T=2048):
    d = np.load(f'{dossier}/Mains.npz'); P, W, F, uv, S = d['P'].astype(float), d['W'], d['sommet'], d['uv'].astype(float), d['surface']; N = np.zeros_like(P); np.add.at(N, F.ravel(), d['N'].reshape(-1, 3)); N = Q.unite(N); E = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), axis=1), axis=0)
    ouverte = peau.plier(P, N, W, gestes.articuler((0, 0, 0)))[1]; e = lisser(np.clip(.5 + .5 * ouverte @ np.array([.62, 0, .78]), 0, 1), E, 12)[:, 0]; L = lisser(np.where(np.isin(np.arange(len(P)), F[np.isin(S, (PEAU, GANT, OURLET))]), lumiere(P, N, W), 1), E, 6)[:, 0]  # lumière prise main grande ouverte : elle suit la peau, quelle que soit la pose
    num = {k: i for i, k in enumerate(Q.OS)}; doigt = W[:, [num[k] for k in Q.OS if k.rstrip('123') in CHAINES[:4]]].sum(1); pouce = W[:, num['Pouce1']] + W[:, num['Pouce2']]; tg, sens = tangentes(P, d['N'], F, uv)
    r, s = toile(uv, np.concatenate([P[F], d['N'], np.stack([L, e, doigt, pouce], 1)[F], tg, np.repeat(sens[:, None, None], 3, 1)], 2).astype(np.float32), S.astype(np.int64), T); plein = s >= 0; f = np.flatnonzero(plein.ravel()); A = r.reshape(T * T, -1)[f]; sf = s.ravel()[f]; del r; print('TOILE', f'remplie {plein.mean():.0%}', flush=True)
    M = Reperes(); C = {t: np.zeros((len(f), 3), np.float32) for t in TENUES}; rug, met, R = np.full(len(f), .6, np.float32), np.zeros(len(f), np.float32), np.zeros((len(f), 3), np.float32); R[:, 2] = 1; pas_ = .0016
    for quoi in (PEAU, (GANT, OURLET), (REVERS_, MANCHE), LAITON):
        tous = np.flatnonzero(np.isin(sf, quoi))
        for i in range(0, len(tous), 300000):
            q = tous[i:i + 300000]; a = A[q].astype(np.float64); p, n = a[:, :3], Q.unite(a[:, 3:6]); u = Q.unite(a[:, 10:13] - n * (a[:, 10:13] * n).sum(1, keepdims=True)); v = np.cross(n, u) * a[:, 13:14]
            if quoi == LAITON:
                x, rug[q], met[q] = peindre_laiton(p, n)
                for t in TENUES: C[t][q] = x
                continue
            gante = quoi == (GANT, OURLET); ici = (lambda x: peau_ici(x, a[:, 8], a[:, 9], M)) if quoi == PEAU else (lambda x: gant_ici(x, sf[q], M)) if gante else (lambda x: toile_ici(x, sf[q])); h, m = ici(p); pente = np.stack([(ici(p + g * pas_)[0] - h) / pas_ for g in (u, v)], 1); R[q] = Q.unite(np.concatenate([-pente, np.ones((len(q), 1))], 1))
            for t in TENUES:
                if quoi == PEAU and t != 'Bleus': C[t][q] = x; continue
                x, rug[q] = peindre_peau(p, a[:, 6], a[:, 7], m, M) if quoi == PEAU else peindre_gant(p, a[:, 6], a[:, 7], sf[q], m, TENUES[t]) if gante else peindre_toile(p, n, a[:, 7], sf[q], m, TENUES[t]); C[t][q] = x
    proche = distance_transform_edt(~plein, return_distances=False, return_indices=True); etaler = lambda v, vide: (lambda im: (im.__setitem__(f, v), im.reshape(T, T, -1)[proche[0], proche[1]][::-1])[1])(np.full((T * T, v.shape[1]), vide, np.float32))  # les bords débordent : pas de liseré noir
    octets = lambda x: (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8); m = Image.fromarray(octets(etaler(np.stack([np.ones(len(f)), rug, met], 1), 0))); n = Image.fromarray(np.rint(127 + 127 * etaler(R, 0)).clip(0, 255).astype(np.uint8)); print('RELIEF', 'pente moyenne', f'{np.degrees(np.arccos(R[:, 2])).mean():.1f}°', 'forte', f'{np.degrees(np.arccos(np.percentile(R[:, 2], 1))):.0f}°', flush=True)
    for t in TENUES: Image.fromarray(octets(etaler(C[t], 0))).save(f'{dossier}/Mains_{t}_c.jpg', quality=95, subsampling=0); m.save(f'{dossier}/Mains_{t}_m.jpg', quality=95, subsampling=0); n.save(f'{dossier}/Mains_{t}_n.png'); print('PEINT', t, flush=True)


if __name__ == '__main__': main(sys.argv[1], *map(int, sys.argv[2:]))
