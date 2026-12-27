"""Moteur d'animation des armes en première personne (numpy seul, aucun rendu).

Repères : « caméra » = x droite, y avant, z haut, celui où les gestes sont écrits ; « arme » = repère de modélisation (origine = poignée).
Le joueur regarde d'un peu plus loin (RECUL) : ce qu'il voit, c'est Clip.ecran.
Un Clip contient des pistes : l'arme, ses pièces mobiles, les deux mains. Chaque clé d'une pièce ou d'une main a un parent :
  None (l'arme), 'Camera' (hors champ), le nom d'une pièce (la main la suit) ou 'G'/'D' (la pièce suit la main).
Entre deux clés le mouvement est doux et ne dépasse jamais ; `courbe` = 'frappe' (accélère et s'arrête net), 'lache' (part vite), 'lin'.
L'avant-bras tourne autour du poignet : il vise toujours le coude, la main garde donc sa prise quand l'arme bouge.
Les corrections calculées par trajets.py (contournement de l'arme) s'ajoutent aux clés écrites à la main."""
import hashlib
import numpy as np
from math import sin, cos, pi, radians, degrees, exp

IPS = 60
AVANCE = np.array([-.04, -.3, .08])  # toutes les armes sont tenues un peu plus près de l'œil que la place écrite dans leur fiche (caméra)
RECUL = np.array([.15, 1., -.15])  # l'œil du joueur est en retrait de la caméra des gestes : l'arme et les mains prennent moins de place à l'écran
PLONGEE = 3.2  # il regarde un peu au-dessus de l'arme (degrés) : elle descend d'autant à l'écran et dégage le viseur
DISTANCE_VISEE = 2.  # en visant, de l'œil à la poignée, au champ de vision normal (la même que dans jeu/client/Vue/init.luau)
COUDE = {'G': np.array([-2.2, .8, -4.]), 'D': np.array([1.9, -1.55, -3.2])}  # où sont les coudes (caméra)
DROITE = {'c': [0, 0, 0], 'axe': [0, .2, .98], 'bras': [.26, -.84, -.48]}  # main droite sur une poignée
REPOS_D = (1, .85, 1)  # doigts, index, pouce au repos (l'index effleure la détente)
COURBES = {'lin': lambda u: u, 'frappe': lambda u: u ** 2.3, 'lache': lambda u: 1 - (1 - u) ** 2.3, 'doux': lambda u: u * u * (3 - 2 * u)}


# ---------------------------------------------------------------- matrices
def rx(a): c, s = cos(radians(a)), sin(radians(a)); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(a): c, s = cos(radians(a)), sin(radians(a)); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(a): c, s = cos(radians(a)), sin(radians(a)); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def mat(x=0, y=0, z=0, tan=0, rou=0, lac=0):
    """Déplacement + rotation : tan = nez en l'air, rou = penche à droite, lac = tourne à gauche (degrés)."""
    m = np.eye(4); m[:3, :3] = rz(lac) @ rx(tan) @ ry(rou); m[:3, 3] = (x, y, z); return m


def tr(v): m = np.eye(4); m[:3, 3] = v; return m
OEIL = mat(tan=-PLONGEE) @ tr(RECUL)  # de la caméra des gestes à l'œil du joueur
def inv(m): r = np.eye(4); r[:3, :3] = m[:3, :3].T; r[:3, 3] = -m[:3, :3].T @ m[:3, 3]; return r
def norme(v): v = np.asarray(v, float); return v / (np.linalg.norm(v) + 1e-12)
def norm_ou(v, autre): return norme(v) if np.linalg.norm(v) > .05 else norme(autre)


def quat(R):
    """Matrice 3x3 -> quaternion (w, x, y, z)."""
    t = np.trace(R)
    if t > 0: s = 2 * (t + 1) ** .5; q = [s / 4, (R[2, 1] - R[1, 2]) / s, (R[0, 2] - R[2, 0]) / s, (R[1, 0] - R[0, 1]) / s]
    else:
        i = int(np.argmax(np.diag(R))); j, k = (i + 1) % 3, (i + 2) % 3; s = 2 * max(R[i, i] - R[j, j] - R[k, k] + 1, 1e-12) ** .5
        q = [0, 0, 0, 0]; q[0] = (R[k, j] - R[j, k]) / s; q[1 + i] = s / 4; q[1 + j] = (R[j, i] + R[i, j]) / s; q[1 + k] = (R[k, i] + R[i, k]) / s
    return norme(q)


def mquat(q):
    w, x, y, z = norme(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])


def courbe(T, V, C, x):
    """Valeur en x d'une courbe passant par les clés (T, V), sans dépassement ; C = courbe d'arrivée de chaque clé."""
    n = len(T)
    if n == 1 or x <= T[0]: return V[0]
    if x >= T[-1]: return V[-1]
    i = int(np.searchsorted(T, x, 'right')) - 1; h = T[i + 1] - T[i]; u = (x - T[i]) / h
    if C[i + 1]: return V[i] + (V[i + 1] - V[i]) * COURBES[C[i + 1]](u)

    def pente(k):
        if k in (0, n - 1) or C[k] or C[k + 1]: return np.zeros_like(V[0])
        a, b = T[k] - T[k - 1], T[k + 1] - T[k]; p, q = (V[k] - V[k - 1]) / a, (V[k + 1] - V[k]) / b
        with np.errstate(divide='ignore', invalid='ignore'): m = (3 * (a + b)) / ((2 * b + a) / p + (b + 2 * a) / q)
        return np.where(p * q > 0, m, 0.)
    a, b = pente(i) * h, pente(i + 1) * h; u2, u3 = u * u, u * u * u
    return V[i] * (2 * u3 - 3 * u2 + 1) + a * (u3 - 2 * u2 + u) + V[i + 1] * (3 * u2 - 2 * u3) + b * (u3 - u2)


def melange(T, Ms, C, x):
    """Même chose pour des matrices rigides : position et quaternion."""
    if len(T) == 1 or x <= T[0]: return Ms[0]
    if x >= T[-1]: return Ms[-1]
    V = np.empty((len(T), 7)); prec = None
    for k, m in enumerate(Ms):
        q = quat(m[:3, :3]); q = -q if prec is not None and q @ prec < 0 else q; V[k, :3], V[k, 3:] = m[:3, 3], q; prec = q
    v = courbe(T, V, C, x); r = np.eye(4); r[:3, :3] = mquat(v[3:]); r[:3, 3] = v[:3]; return r


# ---------------------------------------------------------------- mains
from squelette import POIGNET, autour, tourner, plier_doigts  # os des doigts et rotule du poignet, main droite ; la gauche est son miroir
BRAS_DROIT = np.array([0, -1., 0])  # avant-bras dans le prolongement de la main
PLI, PLI_MAX, PLI_FIN = radians(40), radians(62), .93  # le poignet résiste à partir de PLI et ne dépasse pas PLI_MAX ; PLI_FIN = sinus extrême, corrections comprises


def balayer(d):
    """Plus petite rotation qui mène l'avant-bras de sa position droite (-Y) à la direction d."""
    x, y, z = norme(d); k = 1 / max(1 - y, 1e-6); return np.array([[1 - x * x * k, -x, -x * z * k], [x, -y, z], [-x * z * k, -z, 1 - z * z * k]])


def articuler(d=(1, 1, 1), cote=1, bras=BRAS_DROIT):
    """Matrices des os d'une main dans son repère (squelette.OS). d = (doigts, index, pouce) : 1 = fermé, 0 = ouvert ; cote = -1 pour la gauche ;
    bras = direction de l'avant-bras."""
    r = plier_doigts(d, cote); r['Bras'] = autour(np.array((POIGNET[0] * cote, POIGNET[1], POIGNET[2])), balayer(bras)); return r


def plier(d, ecart=(0, 0)):
    """Direction de l'avant-bras (repère de la main) : au-delà de PLI le poignet résiste. Rend x et z ; y se déduit (toujours vers l'arrière)."""
    x, y, z = norme(d); n = (x * x + z * z) ** .5; a = np.arctan2(n, -y)
    if a > PLI: a = PLI + (PLI_MAX - PLI) * (1 - exp(-(a - PLI) / (PLI_MAX - PLI)))
    k = sin(a) / max(n, 1e-6); x, z = x * k + ecart[0], z * k + ecart[1]; n = (x * x + z * z) ** .5
    if n > PLI_FIN: x, z = x * PLI_FIN / n, z * PLI_FIN / n
    return np.array([x, z])


def bras_de(q): return np.array([q[0], -(max(1 - q[0] ** 2 - q[1] ** 2, 0)) ** .5, q[1]])


def pose(c, axe, bras=None, souple=.5, coude=None): return {'c': c, 'axe': axe, 'bras': bras, 'souple': souple, 'coude': coude}


def approche(p, cote, ecart=.34, recul=.05):
    """La même main, dégagée de ce qu'elle tient : elle recule du côté de son dos."""
    if p['bras'] is None: return p
    m = triedre(p['c'], p['axe'], p['bras']); d = m[:3, 0] * (1 if cote == 'D' else -1) if p.get('sortie') is None else norme(p['sortie'])
    return {**p, 'c': m[:3, 3] + d * ecart - m[:3, 1] * recul, 'nom': None}


def doigts_repos(f, cote):
    """Fermeture des doigts sur la prise habituelle (l'index droit effleure la détente)."""
    p = f.get('droite', DROITE) if cote == 'D' else f.get('gauche') or {}; return np.array(p.get('doigts', REPOS_D if cote == 'D' else (1, 1, 1)), float)


def triedre(c, axe, bras):
    """Main : Z le long de « axe », l'avant-bras vers « bras » (perpendiculaire à l'axe)."""
    Z = norme(axe); d = np.asarray(bras, float); Y = -norme(d - Z * (d @ Z)); X = np.cross(Y, Z); m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = X, Y, Z, c; return m


# ---------------------------------------------------------------- un clip
class Clip:
    def __init__(s, nom, fiche, duree, boucle=False):
        s.nom, s.f, s.duree, s.boucle = nom, fiche, round(duree * IPS) / IPS, boucle
        x, y, z = fiche['position']; b = fiche.get('tenue', (0, 0, 0)); s.base = tr(AVANCE + (x, -z, y)) @ mat(lac=6) @ mat(tan=b[0], rou=b[1], lac=b[2]); s.p0 = s.base[:3, 3].copy()
        s.A, s.P, s.H, s.V, s.marques, s.ondes = [], {}, {'D': [], 'G': []}, {}, [], []; s.memo, s.corrections, s.prises = {}, {}, []

    def saisir(s, cote, t, p, tient=None, d=.15, ouvert=(.2, .2, .25), ecart=.34):
        """La main arrive ouverte par le côté de son dos, se pose, puis se referme : elle tient à l'instant t."""
        o = np.minimum(ouvert, p.get('doigts', (1, 1, 1))); s.main(cote, t - d, approche(p, cote, ecart), tient, o); return s.main(cote, t - d * .32, p, tient, o).main(cote, t, p, tient)

    def lacher(s, cote, t, p, tient=None, d=.13, ouvert=(.2, .2, .25), ecart=.34):
        """La main s'ouvre à partir de l'instant t, puis se dégage."""
        o = np.minimum(ouvert, p.get('doigts', (1, 1, 1))); s.main(cote, t, p, tient).main(cote, t + d * .38, p, tient, o); return s.main(cote, t + d, approche(p, cote, ecart), tient, o)

    # --- écriture
    def arme(s, t, x=0, y=0, z=0, tan=0, rou=0, lac=0, c=None): s.A.append((t, np.array([x, y, z, tan, rou, lac], float), c)); return s

    def piece(s, nom, t, x=0, y=0, z=0, tan=0, rou=0, lac=0, c=None, parent=None):
        """Déplace une pièce par rapport à sa place (rotation autour de son pivot) ; parent 'Camera' : x, y, z = place du pivot vue par la caméra."""
        s.P.setdefault(nom, []).append((t, mat(x, y, z, tan, rou, lac), parent, c)); return s

    def main(s, cote, t, p, tient=None, doigts=1, c=None):
        """p = pose (centre, axe, bras) dans le repère de l'arme, au repos des pièces ; tient = pièce que la main suit.
        doigts = un nombre (part de la fermeture propre à la pose) ou trois (doigts, index, pouce)."""
        if p.get('genre') and np.isscalar(doigts) and doigts == 1: s.prises.append((cote, p['nom'], t, tient))
        s.H[cote].append((t, p, tient, doigts * np.array(p.get('doigts', (1, 1, 1)), float) if np.isscalar(doigts) else np.array(doigts, float), c)); return s

    def voir(s, nom, t, oui=True): s.V.setdefault(nom, []).append((t, oui)); return s
    def cacher(s, nom, t): return s.voir(nom, t, False)
    def marque(s, t, nom): s.marques.append((t, nom)); return s

    def choc(s, t, x=0, y=0, z=0, tan=0, rou=0, lac=0, freq=8, amorti=13):
        """Secousse amortie de l'arme à l'instant t."""
        v = np.array([x, y, z, tan, rou, lac], float); s.ondes.append(lambda q: v * (exp(-amorti * (q - t)) * sin(2 * pi * freq * (q - t))) if q > t else 0 * v); return s

    def onde(s, f): s.ondes.append(lambda q: np.array(f(q), float)); return s

    # --- lecture
    def pret(s):
        for l in [s.A, *s.P.values(), *s.H.values(), *s.V.values()]: l.sort(key=lambda k: k[0])
        return s

    def signature(s):
        """Empreinte du geste tel qu'il est écrit : elle change dès que l'arme, une pièce ou une main bouge autrement."""
        V = []
        for t in np.linspace(0, s.duree, 13): V += [s.monde(t).ravel(), *[s.place(k, t).ravel() for k in s.P], *[np.append(s.place_ecrite(c, t).ravel(), s.doigts(c, t)) for c in 'DG' if c == 'D' or s.H['G'] or s.f.get('gauche')]]
        s.memo.clear(); return hashlib.md5(np.floor(np.concatenate(V) * 1e4 + .137).astype(np.int64).tobytes()).hexdigest()[:12]

    def _memo(s, cle, f):
        if cle not in s.memo: s.memo[cle] = f()
        return s.memo[cle]

    def monde(s, t):
        """Place de l'arme devant la caméra."""
        def f():
            v = courbe([k[0] for k in s.A], np.array([k[1] for k in s.A]), [k[2] for k in s.A], t) if s.A else np.zeros(6)
            for o in s.ondes: v = v + o(t)
            m = mat(tan=v[3], rou=v[4], lac=v[5]); r = s.base.copy(); r[:3, :3] = s.base[:3, :3] @ m[:3, :3]; r[:3, 3] = s.p0 + v[:3]; return r
        return s._memo(('A', t), f)

    def ecran(s, t):
        """Place de l'arme devant l'œil du joueur."""
        return OEIL @ s.monde(t)

    def repere(s, parent, t):
        if parent is None: return np.eye(4)
        if parent == 'Camera': return inv(s.monde(t))
        if isinstance(parent, tuple): return s.place_main(parent[0], t) @ inv(s.trouver(parent[1], None, parent[0], t))  # la pièce suit la main qui la tient par cette pose
        return s.place(parent, t)

    def place(s, nom, t):
        """Matrice d'une pièce (à appliquer à ses points au repos), dans le repère de l'arme."""
        l = s.P.get(nom)
        if not l: return np.eye(4)

        def f():
            pv = np.array(s.f.get('pivots', {}).get(nom, (0, 0, 0)), float); T, I = tr(pv), tr(-pv)
            return melange([k[0] for k in l], [s.repere(k[2], t) @ (k[1] @ I if k[2] == 'Camera' else T @ k[1] @ I) for k in l], [k[3] for k in l], t)
        return s._memo((nom, t), f)

    def trouver(s, p, tient, cote, t):
        """Matrice d'une pose de main ; sans « bras », l'avant-bras vise le coude (l'axe s'incline pour l'aider)."""
        M = s.repere(tient, t); c = (M @ np.append(np.asarray(p['c'], float), 1))[:3]
        if p.get('droit'): M = np.eye(4)  # la main suit l'objet sans tourner avec lui (manivelle)
        axe = M[:3, :3] @ norme(p['axe'])
        if p['bras'] is not None: return triedre(c, axe, M[:3, :3] @ np.asarray(p['bras'], float))
        d = norme((inv(s.monde(t)) @ np.append(s.coude_de(p, cote), 1))[:3] - c); k = max(p.get('souple', .5), abs(axe @ d) ** .5)
        axe = norm_ou(axe - k * (axe @ d) * d, np.cross(d, [0, 0, 1.])); return triedre(c, axe, d)

    def repos_main(s, cote): return s.f.get('droite', DROITE) if cote == 'D' else s.f.get('gauche')

    def coude_de(s, p, cote):
        """Place du coude (caméra) quand la main est dans la pose p."""
        c = (p or {}).get('coude'); return np.asarray(s.f.get('coude' + cote, COUDE[cote]) if c is None else c, float)

    def coude(s, cote, t):
        def f():
            l = s.H[cote]
            if not l: return s.coude_de(s.repos_main(cote), cote)
            return courbe([k[0] for k in l], np.array([s.coude_de(k[1], cote) for k in l]), [k[4] for k in l], t)
        return s._memo(('C' + cote, t), f)

    def correction(s, cote, t):
        """Correction calculée à l'instant t : déplacement (3), rotation (3), doigts (3), avant-bras (2) ; None s'il n'y en a pas."""
        X = s.corrections.get(cote)
        if X is None: return None
        x = min(max(t * IPS, 0), len(X) - 1); i = min(int(x), len(X) - 2); return X[i] + (X[i + 1] - X[i]) * (x - i)

    def place_main(s, cote, t):
        """Place de la main dans le repère de l'arme, corrections comprises."""
        def f():
            m = s.place_ecrite(cote, t); x = s.correction(cote, t)
            if x is None: return m
            e = np.eye(4); e[:3, :3], e[:3, 3] = tourner(x[3:6]), x[:3]; return m @ e
        return s._memo(('M' + cote, t), f)

    def bras(s, cote, t, m=None, ecart=None):
        """Direction de l'avant-bras dans le repère de la main (x, z) : du poignet vers le coude, sans casser le poignet."""
        x = s.correction(cote, t); m = s.place_main(cote, t) if m is None else m; ecart = ((0, 0) if x is None else x[9:11]) if ecart is None else ecart
        p = np.array((POIGNET[0] * (1 if cote == 'D' else -1), POIGNET[1], POIGNET[2])); e = (inv(s.monde(t)) @ np.append(s.coude(cote, t), 1))[:3]
        return plier(m[:3, :3].T @ (e - m[:3, 3]) - p, ecart)

    def main_entiere(s, cote, t):
        """Matrice de chaque morceau de la main dans le repère de l'arme."""
        m = s.place_main(cote, t); return {k: m @ a for k, a in articuler(s.doigts(cote, t), 1 if cote == 'D' else -1, bras_de(s.bras(cote, t))).items()}

    def place_ecrite(s, cote, t):
        """La main entre deux poses écrites : elle avance en douceur, l'avant-bras balaie, la main tourne autour de lui."""
        l = s.H[cote]; repos = s.repos_main(cote)
        if not l: return s.trouver(repos, None, cote, t) if repos else inv(s.monde(t)) @ mat(-1.2, .6, -4)

        def f():
            T, C = [k[0] for k in l], [k[4] for k in l]; Ms = [s.trouver(k[1], k[2], cote, t) for k in l]; w = inv(s.monde(t))[:3, :3] @ np.array([1., 0, 0])  # repère de torsion : la droite de l'écran

            def torsion(d): u = norme(w - (w @ d) * d); return u, np.cross(d, u)
            V = []
            for m in Ms:
                d = -m[:3, 1]; u, v = torsion(d); a = degrees(np.arctan2(m[:3, 2] @ v, m[:3, 2] @ u))
                if V: a += 360 * round((V[-1][6] - a) / 360)
                V.append(np.array([*m[:3, 3], *d, a]))
            x = courbe(T, np.array(V), C, t); d = norme(x[3:6]); u, v = torsion(d); a = radians(x[6]); return triedre(x[:3], cos(a) * u + sin(a) * v, d)
        return s._memo((cote, t), f)

    def doigts(s, cote, t):
        l = s.H[cote]; d = courbe([k[0] for k in l], np.array([k[3] for k in l]), [k[4] for k in l], t) if l else doigts_repos(s.f, cote); x = s.correction(cote, t)
        return d if x is None else np.clip(d + x[6:9], -.2, 1.15)

    def visible(s, nom, t):
        v = nom not in s.f.get('cachees', ())
        for q, o in s.V.get(nom, ()):
            if t >= q - 1e-6: v = o
        return v

    # --- contrôle
    def manches_visibles(s, fov=70, ratio=16 / 9):
        """Instants où le bout coupé d'une manche se verrait à l'écran."""
        h = np.tan(radians(fov / 2)); r = []
        for i in range(round(s.duree * IPS) + 1):
            t = i / IPS
            for cote in 'DG':
                m = s.ecran(t) @ s.main_entiere(cote, t)['Bras']; vu = 0
                for a in range(8):
                    for y in (-5.38, -5.0):
                        p = m @ np.array([.16 * (1 if cote == 'D' else -1) + .55 * cos(a * pi / 4), y, .55 * sin(a * pi / 4), 1])
                        if p[1] > .05 and abs(p[0]) < p[1] * h * ratio * .99 and abs(p[2]) < p[1] * h * .99: vu += 1
                if vu: r.append((round(t, 2), cote, vu))
        return r


# ---------------------------------------------------------------- export vers Roblox
def vers_roblox(m):
    """Matrice Blender -> (x, y, z, qx, qy, qz, qw) dans les axes de Roblox."""
    w, x, y, z = quat(m[:3, :3]); p = m[:3, 3]; return np.array([p[0], p[2], -p[1], x, z, -y, w])


TOLERANCES = np.array([.0035] * 3 + [.0016] * 4 + [.02] * 3 + [.008] * 2)  # place, quaternion, doigts, avant-bras


def alleger(V):
    """Garde le moins de clés possible : entre deux clés gardées, l'interpolation reste sous la tolérance."""
    n = len(V); garde = [0]; i = 0; tol = TOLERANCES[:V.shape[1]]

    def ecart(a, b):
        if b - a < 2: return True
        u = (np.arange(a + 1, b) - a)[:, None] / (b - a); L = V[a] + (V[b] - V[a]) * u; L[:, 3:7] /= np.linalg.norm(L[:, 3:7], axis=1, keepdims=True); return (np.abs(L - V[a + 1:b]).max(0) < tol).all()
    while i < n - 1:
        pas = 1  # recherche par doublement puis dichotomie
        while i + pas * 2 <= n - 1 and ecart(i, i + pas * 2): pas *= 2
        bas, haut = i + pas, min(i + pas * 2, n - 1)
        while bas < haut:
            m = (bas + haut + 1) // 2
            if ecart(i, m): bas = m
            else: haut = m - 1
        i = bas; garde.append(i)
    return garde


def exporter(clip, pieces):
    """Échantillonne un clip et rend ses pistes allégées, prêtes à écrire en Luau. Une clé de main ajoute à sa place : doigts, index, pouce, avant-bras (x, z)."""
    clip.pret(); n = round(clip.duree * IPS); T = [i / IPS for i in range(n + 1)]; pistes = {}; I = np.array([0, 0, 0, 0, 0, 0, 1.])

    def ajouter(nom, V, toujours=False):
        V = np.array(V)
        for k in range(1, len(V)):  # quaternions du même côté, pour une interpolation courte
            if V[k, 3:7] @ V[k - 1, 3:7] < 0: V[k, 3:7] *= -1
        if toujours or min(np.abs(V - I).max(), np.abs(V * [1, 1, 1, -1, -1, -1, -1] - I).max()) >= 6e-4: pistes[nom] = [[i, *V[i]] for i in alleger(V)]
    B = inv(clip.base); ajouter('Arme', [vers_roblox(B @ clip.monde(t)) for t in T])
    for p in pieces:
        if p in clip.P: ajouter(p, [vers_roblox(clip.place(p, t)) for t in T])
    for cote in 'DG':
        if cote == 'D' or clip.H['G'] or clip.f.get('gauche'): ajouter('Main' + cote, [np.concatenate([vers_roblox(clip.place_main(cote, t)), clip.doigts(cote, t), clip.bras(cote, t)]) for t in T], True)
    vis = {}
    for p in pieces:
        e = [clip.visible(p, t) for t in T]; c = [(0, e[0])] + [(i, e[i]) for i in range(1, n + 1) if e[i] != e[i - 1]]
        if p in clip.V: vis[p] = c
    return {'images': n, 'boucle': clip.boucle, 'pistes': pistes, 'visible': vis, 'marques': [(round(t * IPS), m) for t, m in sorted(clip.marques)]}
