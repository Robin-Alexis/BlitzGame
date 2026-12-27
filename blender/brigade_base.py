"""Éléments communs aux 30 armes de la Brigade.
Repère : x = droite, y = avant, z = haut, origine = centre de la poignée, 1 unité = 1 stud.
Chaque arme est une fonction décorée par @arme(...) : la fiche regroupe tout ce que le jeu doit savoir (viseur, bouche, mains, pivots)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from atelier import *
import atelier
from math import cos, sin, pi, radians, degrees, atan2, hypot
from contextlib import contextmanager

FICHES = {}


def arme(nom, **fiche):
    """Enregistre une arme. pivots = centre de rotation de chaque pièce mobile."""
    def f(fonction):
        FICHES[nom] = {'dessin': fonction, 'pivots': {}, **fiche}
        return fonction
    return f


@contextmanager
def piece(nom):
    """Tout ce qui est dessiné dans ce bloc appartient à la pièce mobile « nom »."""
    avant, atelier.PIECE = atelier.PIECE, nom
    try: yield
    finally: atelier.PIECE = avant


# ------------------------------------------------------------------ matières de la Brigade (acier bleuté, bois chauds)
M = lambda c: matiere('metal', c)
P = lambda c: matiere('peinture', c)
B = lambda c: matiere('bois', c)
G = lambda c='23262E': matiere('caoutchouc', c)
CUIR = lambda c='7A4526': matiere('cuir', c)
LUEUR = lambda c, f=3: matiere('lueur', c, f)
CRISTAL = lambda c: matiere('cristal', c)
ACIER = lambda: M('8E9AA8')      # acier clair
BLEUI = lambda: M('4F6076')      # acier bleui, couleur dominante du jeu d'origine
NOIR = lambda: M('343B47')       # acier presque noir
LAITON = lambda: M('E0A63A')
CUIVRE = lambda: M('C9713F')
FOND = lambda: matiere('caoutchouc', '0E1014')   # fond d'un trou
BOIS = lambda: B('B4612B')       # bois orangé
NOYER = lambda: B('7A3F20')
BAKELITE = lambda: P('6E2E1E')
CREME = lambda: P('F6ECD8')
OR = lambda c='F0A828': matiere('or', c)               # dorure : reflets peints, du brun au blanc
EMAIL = lambda c: matiere('email', c)                  # laque brillante, sans usure
VERRE = lambda c='2FC8D8': matiere('verre', c)         # verre bombé d'une lunette, avec son reflet
GLACE = lambda c='8FE4F7': matiere('glace', c)         # glaçon


# ------------------------------------------------------------------ formes simples
def rangee(n, f): return [f(i) for i in range(n)]
def cotes(f): return [f(s) for s in (-1, 1)]


def cyl(y0, y1, r, mat, x=0, z=0, n=24, rond=.018, r1=None, **k):
    """Cylindre (ou cône) le long du canon."""
    return tour([(y0, 0), (y0, r), (y1, r if r1 is None else r1), (y1, 0)], mat, (x, 0, z), 'Y', n, rond=rond, **k)


def axe_x(x0, x1, r, mat, y, z, n=16, rond=.012, **k): return tour([(x0, 0), (x0, r), (x1, r), (x1, 0)], mat, (0, y, z), 'X', n, rond=rond, **k)
def axe_z(z0, z1, r, mat, x, y, n=16, rond=.012, **k): return tour([(z0, 0), (z0, r), (z1, r), (z1, 0)], mat, (x, y, 0), 'Z', n, rond=rond, **k)


def bague(y0, y1, r, R, mat, x=0, z=0, n=24, axe='Y', rond=.008, c=None, **k):
    """Anneau creux (rayon intérieur r, extérieur R), sans fond."""
    bm = bmesh.new(); an = [[bm.verts.new((q * cos(2 * pi * i / n), q * sin(2 * pi * i / n), a)) for i in range(n)] for a, q in ((y0, r), (y0, R), (y1, R), (y1, r))]
    for A, B_ in zip(an, an[1:] + an[:1]):
        for i in range(n): bm.faces.new((A[i], A[(i + 1) % n], B_[(i + 1) % n], B_[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('bague'); bm.to_mesh(me); bm.free()
    o = atelier._poser(me, mat, **k)
    if rond: biseau(o, rond, 1, 40)
    o.data.transform(Matrix.Translation(c or (x, 0, z)) @ atelier.AXES[axe])
    return o


def jonc(y, larg, r, R, mat, x=0, z=0, n=24, axe='Y', c=None, pan=.012, **k):
    """Bague pleine posée sur un tube : comme « bague », sans la face cachée, donc deux fois plus légère."""
    return tour([(-larg / 2, r), (-larg / 2 + pan, R), (larg / 2 - pan, R), (larg / 2, r)], mat, c or (x, y, z), axe, n, rond=0, **k)


def loft(sections, mat, axe='Y', n=20, expo=2.6, sub=3, arrondi=.035, x=0, **k):
    """Forme galbée qui passe par des sections arrondies : [(position, centre, hauteur, largeur), ...].
    axe Y : position = y, centre = z ; axe Z : position = z, centre = y (hauteur = profondeur)."""
    S = [Vector(s) for s in sections]; pts = []
    for i in range(len(S) - 1):  # passage en douceur d'une section à l'autre
        a, b, c, d = S[max(i - 1, 0)], S[i], S[i + 1], S[min(i + 2, len(S) - 1)]
        for j in range(sub):
            t = j / sub; pts.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    pts.append(S[-1])
    if arrondi:
        sens = 1 if pts[-1][0] > pts[0][0] else -1
        p0, p1 = pts[0].copy(), pts[-1].copy()
        for p, s in ((p0, 1), (p1, -1)): p[2] = max(p[2] - 2 * arrondi, .01); p[3] = max(p[3] - 2 * arrondi, .01)
        pts[0][0] += sens * arrondi; pts[-1][0] -= sens * arrondi; pts = [p0] + pts + [p1]
    bm = bmesh.new(); an = []
    for a, c, h, w in pts:
        an.append([])
        for i in range(n):
            t = 2 * pi * (i + .5) / n; u, v = cos(t), sin(t)
            u, v = w / 2 * abs(u) ** (2 / expo) * (1 if u > 0 else -1), c + h / 2 * abs(v) ** (2 / expo) * (1 if v > 0 else -1)
            an[-1].append(bm.verts.new((x + u, a, v) if axe == 'Y' else (x + u, v, a)))
    for A, C in zip(an, an[1:]):
        for i in range(n): bm.faces.new((A[i], A[(i + 1) % n], C[(i + 1) % n], C[i]))
    bm.faces.new(an[0]); bm.faces.new(an[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('loft'); bm.to_mesh(me); bm.free()
    return atelier._poser(me, mat, **{'lisse': 50, **k})


def crosse(pts, mat, talon=None, **k):
    """Crosse galbée : [(y, dessus, dessous, largeur), ...] de l'avant vers l'arrière ; talon = matière de la plaque de couche."""
    o = loft([(y, (h + b) / 2, h - b, w) for y, h, b, w in pts], mat, **k)
    if talon:
        y, h, b, w = pts[-1]
        loft([(y + .05, (h + b) / 2, h - b + .02, w + .02), (y - .06, (h + b) / 2, h - b + .03, w + .02), (y - .1, (h + b) / 2, h - b - .02, w - .02)], talon, sub=1, arrondi=.02)
    return o


def tige(a, b, r, mat, n=8, **k):
    """Tige droite et fermée d'un point à un autre (corde, câble tendu)."""
    a, b = Vector(a), Vector(b); d = b - a; o = tour([(0, 0), (0, r), (d.length, r), (d.length, 0)], mat, (0, 0, 0), 'Z', n, rond=0, **{'lisse': 60, **k})
    o.data.transform(Matrix.Translation(a) @ Vector((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4()); return o


def tourner(objs, c, ax, deg):
    return deplacer(objs, Matrix.Translation(c) @ Matrix.Rotation(radians(deg), 4, ax) @ Matrix.Translation(-Vector(c)))


def nouvelles(f):
    """Dessine f() et rend les formes créées (pour les déplacer ensemble)."""
    n = len(PIECES); f(); return PIECES[n:]


def miroir(objs):
    """Copie symétrique (gauche/droite)."""
    r = []
    for o in objs:
        me = o.data.copy(); me.transform(Matrix.Diagonal((-1, 1, 1, 1))); me.flip_normals()
        n = o.copy(); n.data = me; bpy.context.scene.collection.objects.link(n); PIECES.append(n); r.append(n)
    return r


def puits(c, t):
    """Fond noir visible quand le chargeur est retiré."""
    return boite(c, t, FOND(), .006)


# ------------------------------------------------------------------ éléments d'arme
def balle(c, r, L, vers=(0, 1, 0), etui=None, pointe=None, n=10):
    """Cartouche : étui en laiton, pointe en cuivre. c = arrière de l'étui."""
    q = Vector((0, 0, 1)).rotation_difference(Vector(vers).normalized()).to_matrix().to_4x4()
    a = tour([(0, r * 1.08), (.06 * L, r * 1.08), (.06 * L, r * .9), (.1 * L, r), (.62 * L, r), (.68 * L, r * .72)], etui or LAITON(), (0, 0, 0), 'Z', n, rond=0, lisse=50)
    b = tour([(.67 * L, r * .7), (.82 * L, r * .62), (.94 * L, r * .34), (L, 0)], pointe or CUIVRE(), (0, 0, 0), 'Z', n, rond=0, lisse=80)
    return deplacer([a, b], Matrix.Translation(c) @ q)


def pontet(garde, detente, y0=.16, y1=.68, z=.36, bas=-.1, r=.04, fusil=False, talon=None):
    """Pontet et détente ; z = dessous du boîtier."""
    arr = [(0, y0 - .2, z + .06), (0, y0 - .14, z - .14), (0, y0 - .02, bas + .06)] if fusil else [(0, y0 - .16 if talon is None else talon, .1), (0, y0 - .04, .04)]
    cable(arr + [(0, y0 + .06, bas + .01), (0, (y0 + y1) / 2, bas), (0, y1 - .04, bas + .06), (0, y1, z - .1), (0, y1, z + .04)], r, garde, 4)
    cable([(0, y0 + .19, z + .04), (0, y0 + .24, z - .12), (0, y0 + .19, z - .25), (0, y0 + .23, z - .34)], r * .92, detente, 5)


def boyau(pts, mat, n=20, expo=2.6, sub=3, arrondi=.035, x=0, **k):
    """Forme galbée qui suit un chemin dans le plan vertical : [(y, z, hauteur, largeur), ...], sections perpendiculaires au chemin."""
    S = [Vector(p) for p in pts]; q = []
    for i in range(len(S) - 1):
        a, b, c, d = S[max(i - 1, 0)], S[i], S[i + 1], S[min(i + 2, len(S) - 1)]
        for j in range(sub):
            t = j / sub; q.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    q.append(S[-1]); T = [(Vector((q[min(i + 1, len(q) - 1)][0], q[min(i + 1, len(q) - 1)][1])) - Vector((q[max(i - 1, 0)][0], q[max(i - 1, 0)][1]))).normalized() for i in range(len(q))]
    L = list(zip(q, T))
    if arrondi:
        bout = []
        for (p, t), s in ((L[0], 1), (L[-1], -1)):
            r = p.copy(); r[2] -= 2 * arrondi; r[3] -= 2 * arrondi; bout.append((r, t))
            p[0] += s * t[0] * arrondi; p[1] += s * t[1] * arrondi
        L = [bout[0]] + L + [bout[1]]
    bm = bmesh.new(); an = []
    for p, t in L:
        an.append([])
        for i in range(n):
            a = 2 * pi * (i + .5) / n; u, v = cos(a), sin(a)
            u, v = p[3] / 2 * abs(u) ** (2 / expo) * (1 if u > 0 else -1), p[2] / 2 * abs(v) ** (2 / expo) * (1 if v > 0 else -1)
            an[-1].append(bm.verts.new((x + u, p[0] + v * t[1], p[1] - v * t[0])))
    for A, C in zip(an, an[1:]):
        for i in range(n): bm.faces.new((A[i], A[(i + 1) % n], C[(i + 1) % n], C[i]))
    bm.faces.new(an[0]); bm.faces.new(an[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('boyau'); bm.to_mesh(me); bm.free()
    return atelier._poser(me, mat, **{'lisse': 50, **k})


def crosse_fusil(mat, talon, z=.72, long=2.3):
    """Crosse de fusil : col étroit tenu par la main droite, demi-pistolet, joue, plaque de couche."""
    boyau([(-.2, z - .02, .46, .36), (-.5, z - .16, .4, .32), (-.8, z - .26, .4, .31), (-1.15, z - .26, .56, .34), (-1.65, z - .3, .76, .38), (-long, z - .34, .92, .39)], mat)
    boyau([(-.24, z - .06, .44, .34), (-.44, z - .34, .4, .32), (-.56, z - .56, .34, .3), (-.62, z - .74, .3, .27)], mat, sub=3)
    boyau([(-long + .06, z - .34, .94, .41), (-long - .07, z - .345, .94, .41)], talon, sub=1, arrondi=.03)


def poignee_pistolet(mat, garde, detente, incl=.2, larg=.34, bas=-.62, stries=4, plaquettes=None, haut=.46, doigts=False, garde_y=(.16, .68), garde_z=.36):
    """Poignée galbée avec pontet ; plaquettes = matière des flancs, doigts = creux pour les doigts à l'avant."""
    H = haut - bas; f = lambda z: -incl * 1.25 * (haut - z) / H
    n = 9 if doigts else 5; S = []
    for i in range(n):
        t = i / (n - 1); z = haut - H * t
        S.append((z, f(z) - .02 - .02 * sin(t * pi), .4 - .06 * sin(t * pi) + (.028 * cos(t * 8 * pi) if doigts else 0), larg * (1 - .1 * sin(t * pi))))
    o = loft(S, mat, 'Z', expo=3.2, sub=2)
    if plaquettes:
        loft([(haut - .16 - (H - .3) * t, f(haut - .16 - (H - .3) * t) - .03, .25, larg + .05) for t in (0, .35, .7, 1)], plaquettes, 'Z', expo=3.5, sub=2, arrondi=.03)
        for s in (-1, 1): vis((s * (larg / 2 + .018), f(-.05) - .03, -.02), .05, LAITON(), 'X', s)
    for i in range(stries):
        z = bas + .19 + i * .105
        for s in (-1, 1): boite((s * (larg / 2 + (.02 if plaquettes else -.012)), f(z) - .03, z), (.03, .2, .042), plaquettes or mat, .014, (9, 0, 0))
    pontet(garde, detente, garde_y[0], garde_y[1], garde_z)
    return o


# Organes de visée : larges et fins, rien au-dessus de la ligne de mire. Le joueur doit voir sa cible, pas l'arme.
def guidon(y, z0, z1, mat, larg=.036, prof=.07, bille=.021, couleur=None):
    """Guidon : une lame fine et une petite bille claire, dont le sommet (z1) est la ligne de mire."""
    boite((0, y, (z0 + z1 - bille) / 2), (larg, prof, z1 - bille - z0), mat, .008)
    boule((0, y, z1 - bille), bille, couleur or CREME(), seg=10)


def guidon_tunnel(y, z, mat, r=.17, pied=.1):
    """Guidon au centre d'un anneau, comme sur les armes de 1940. Rend la ligne de mire : le centre de l'anneau."""
    profil([(y - .16, z), (y + .16, z), (y + .08, z + pied + .02), (y - .08, z + pied + .02)], .13, mat, chanfrein=.02)
    c = z + pied + r * .8
    bague(-.06, .06, r, r + .024, mat, c=(0, y, c), n=28); guidon(y, z + pied, c, mat)
    return c


def hausse(y, z, mat, h=.14, larg=.24):
    """Cran de mire ouvert ; ses deux montants restent sous la ligne de mire."""
    boite((0, y, z + .03), (larg, .3, .07), mat, .02)
    for s in (-1, 1): boite((s * larg * .37, y - .06, z + .03 + h / 2), (larg * .24, .07, h), mat, .014)


def oeilleton(y, z, mat, r=.15, e=.02):
    """Œilleton : un grand anneau fin, posé sur l'arme. Rend la ligne de mire : son centre."""
    boite((0, y, z + .03), (.2, .16, .08), mat, .02); tore((0, y, z + .07 + r), r, e, mat, 'Y', 32, 8)
    return z + .07 + r


def lunette(y0, y1, z, r, mat, orne, verre='58B7FF', objectif=1.5, oculaire=1.25, reflet=True):
    """Lunette de visée : tube, objectif évasé, tourelles, verres."""
    L = y1 - y0; R, O = r * objectif, r * oculaire
    tour([(y0 + .05, 0), (y0 + .05, O * .82), (y0, O * .86), (y0, O), (y0 + L * .16, O), (y0 + L * .24, r), (y0 + L * .66, r), (y0 + L * .78, R), (y1, R), (y1, R * .86), (y1 - .07, R * .82), (y1 - .07, 0)], mat, (0, 0, z), 'Y', 28)
    tour([(y1 - .068, R * .82), (y1 - .045, R * .5), (y1 - .035, 0)], CRISTAL(verre), (0, 0, z), 'Y', 24, rond=0, lisse=80)
    tour([(y0 + .048, O * .8), (y0 + .03, O * .5), (y0 + .022, 0)], CRISTAL(verre), (0, 0, z), 'Y', 24, rond=0, lisse=80)
    for y, k in ((y1 - .1, R), (y0 + .09, O)): bague(y - .05, y + .05, k - .01, k + .024, orne, z=z, n=28)
    m = y0 + L * .45
    axe_z(z + r * .6, z + r + .13, r * .62, orne, 0, m, 14)
    axe_x(r * .6, r + .13, r * .62, orne, m, z, 14)


def grande_lunette(y0, y1, z, r, tube, orne, verre='2FC8D8', bagues=(), oculaire=1.6, objectif=1.5, gorge=None, n=30):
    """Lunette de sniper, soignée du côté du joueur : gros oculaire à bourrelet, verres bombés, bagues. Rend le rayon de l'oculaire."""
    O, R = r * oculaire, r * objectif; g = gorge or NOIR()
    tour([(y0 + .09, 0), (y0 + .09, O * .74), (y0 + .01, O * .8), (y0 + .02, O), (y0 + .24, O), (y0 + .3, O * .93), (y0 + .44, r), (y1 - .5, r), (y1 - .33, R * .95), (y1 - .28, R), (y1 - .02, R), (y1 - .01, R * .82), (y1 - .1, R * .76), (y1 - .1, 0)], tube, (0, 0, z), 'Y', n, rond=0)
    for y, k in ((y0 + .02, O), (y1 - .02, R)): tore((0, y, z), k * .9, k * .15, orne, 'Y', n, 8)
    for y, k, s in ((y0 + .075, O * .76, -1), (y1 - .085, R * .78, 1)): bague(y - .03 * (s > 0), y + .03 * (s < 0), k * .84, k * 1.04, g, z=z, n=24, rond=0); verre_bombe((0, y - .012 * s, z), k * .87, s, verre)
    jonc(y0 + .235, .07, O - .01, O + .022, orne, z=z, n=n); jonc(y1 - .265, .07, R - .01, R + .022, orne, z=z, n=n)
    for y in bagues: jonc(y, .1, r - .01, r + .03, orne, z=z, n=n, pan=.018)
    return O


def verre_bombe(c, r, sens, couleur='2FC8D8', creux=.34, n=26):
    """Verre en calotte, tourné vers l'avant (sens = 1) ou vers le joueur (-1). Sa pente donne le reflet à peindre."""
    return tour([(creux * r * (1 - (k / 5) ** 2) * sens, r * k / 5) for k in range(5, -1, -1)], VERRE(couleur), c, 'Y', n, rond=0, lisse=89)


def collier(y, z, r, mat, bas, larg=.13):
    """Bague qui porte la lunette, posée sur l'arme (bas = hauteur du boîtier)."""
    bague(y - larg / 2, y + larg / 2, r - .01, r + .05, mat, z=z)
    profil([(y - larg * .7, bas - .02), (y + larg * .7, bas - .02), (y + larg * .5, z - r * .8), (y - larg * .5, z - r * .8)], r * 1.1, mat, chanfrein=.02)


def bretelle(pts, mat, larg=.16):
    """Sangle de cuir : bande plate qui suit les points."""
    bm = bmesh.new(); n = len(pts); pr = []
    for i, p in enumerate(pts):
        d = (Vector(pts[min(i + 1, n - 1)]) - Vector(pts[max(i - 1, 0)])).normalized(); t = d.cross(Vector((1, 0, 0))).normalized() if abs(d.x) < .9 else Vector((0, 0, 1))
        s = Vector((1, 0, 0)); p = Vector(p)
        pr.append([bm.verts.new(p + s * a * .02 + t * b * larg / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for A, C in zip(pr, pr[1:]):
        for i in range(4): bm.faces.new((A[i], A[(i + 1) % 4], C[(i + 1) % 4], C[i]))
    bm.faces.new(pr[0]); bm.faces.new(pr[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free()
    return atelier._poser(me, mat, lisse=50)


def tole_percee(y0, y1, r, mat, z, rangs, par_rang, trou, n=24, interieur=None, tourne=0, x=0):
    """Manchon rond percé de trous (canon refroidi par air)."""
    o = tour([(y0, r * .8), (y0, r), (y1, r), (y1, r * .8)], mat, (x, 0, z), 'Y', n)
    t = []
    for i in range(rangs):
        y = y0 + (y1 - y0) * (i + .5) / rangs
        for j in range(par_rang):
            a = pi * j / par_rang + tourne + (i % 2) * pi / par_rang / 2
            q = tour([(-r * 2, trou), (r * 2, trou)], gravure(0), (0, 0, 0), 'X', 10, rond=0)
            t += deplacer([q], Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, 'Y'))
    percer(o, *t)
    return o


# ------------------------------------------------------------------ poses des mains (repère de l'arme)
def sous(y, z, x=-.02): return {'c': [x, y, z], 'axe': [.35, .94, 0], 'bras': [-.55, -.45, -.75]}        # paume sous le garde-main
def devant(y, z, x=0): return {'c': [x, y, z], 'axe': [-.12, -.3, .9], 'bras': [-.3, -.8, -.75]}          # poignée verticale avant
def dessus(y, z, x=-.05): return {'c': [x, y, z], 'axe': [.05, 1, 0], 'bras': [-.8, -.3, -.5]}            # poignée de transport
CROSSE = {'c': [0, -.4, .47], 'axe': [0, .72, .62], 'bras': [.24, -.85, -.5]}                               # main droite sur la poignée d'une crosse en bois
