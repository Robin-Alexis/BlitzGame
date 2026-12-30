"""Éléments d'architecture de la map : façades, fenêtres, volets, balcons, stores, corniches, toits, rambardes, enseignes.
Les fonctions « murales » (fenetre, balcon, store, enseigne...) s'appellent dans sur_mur : x vers la droite, y en haut, z vers soi."""
import json, os
from carte_outils import *

ICI = os.path.dirname(os.path.abspath(__file__)); PLAN = json.load(open(os.path.join(ICI, '..', 'sortie', 'carte', 'textures', 'affiches.json'), encoding='utf8'))
PIERRE, OMBRE, FER, FER2, BOIS, BOIS2, VERRE = 'F6E3B8', 'DCC08E', '3B4254', '59627A', 'F2D9B4', '9C6B45', '3E6E8C'
BLEUS = dict(nom='Bleus', murs=('F6DDA8', 'EDBE74', 'F3CDA0', 'BFD9D6'), volets='2F72B8', volets2='2C8C8C', porte='285E96', store=('2F78C8', 'FFF3DA'), equipe='2E7BFF', sombre='1D4C9E', fanion='fanion_bleu', rosace='rosace_bleue', base='capitainerie', halle='halle_bleue', tole='8FC3BE', lambris='7FB4B4', no='no1', quai='quai1')
ROUGES = dict(nom='Rouges', murs=('F5D3A0', 'E9A877', 'F1C98C', 'E8D3A2'), volets='B8412F', volets2='7C5A34', porte='9A3128', store=('DB4437', 'FFF3DA'), equipe='F03A45', sombre='9E2430', fanion='fanion_rouge', rosace='rosace_rouge', base='atelier', halle='halle_rouge', tole='D9A066', lambris='CF8F66', no='no2', quai='quai2')


# ------------------------------------------------------------------ images, enseignes
def image(m, nom, x0, x1, y0, y1, z=.0, teinte=BLANC, dos=False):
    f, a, b, c, d, *_ = PLAN[nom]; V = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]; T = [(0, 1, 2), (0, 2, 3)]; m.ajouter(f, V, [(0, 0, 1)] * 4, T, teinte=teinte, uv=[(a, d), (c, d), (c, b), (a, b)])
    if dos: m.ajouter(f, V, [(0, 0, -1)] * 4, T, teinte=teinte, uv=[(c, d), (a, d), (a, b), (c, b)])


def enseigne(m, nom, x, y, l, z=0., cadre=BOIS2, lampes=0, recto_verso=False, ep=.35):
    """Panneau centré en x, posé à la hauteur y ; la hauteur suit l'image."""
    h = l * PLAN[nom][6] / PLAN[nom][5]; boite(m, x - l / 2 - .22, x + l / 2 + .22, y - .22, y + h + .22, z - (ep if recto_verso else .1), z + ep, 'Bois', cadre, .1, sans='' if recto_verso else 'z'); image(m, nom, x - l / 2, x + l / 2, y, y + h, z + ep + .015)
    if recto_verso:
        with m.repere((x, y, z - ep - .015), ry=180): image(m, nom, -l / 2, l / 2, 0, h)
    eclairer(m, x, y + h, l, z, lampes)


def eclairer(m, x, y, l, z, lampes):
    """Des lampes d'atelier au-dessus d'un panneau large de « l », dont le haut est en y."""
    for i in range(lampes):
        k = x + l * ((i + .5) / lampes - .5); tuyau(m, [(k, y + .2, z), (k, y + 1.0, z + .5), (k, y + 1.1, z + 1.5), (k, y + .75, z + 1.9)], .09, 'Metal', FER, 5)
        with m.repere((k, y + .35, z + 1.95), rx=-28): tourner(m, [(.12, .75), (.2, .5), (.62, 0)][::-1], 'Metal', FER, 10); tourner(m, [(.2, .5), (.62, 0)], 'Metal', FER2, 10); tourner(m, [(0, .06), (.5, .06)], 'Lisse', 'FFE9A8', 8)


def affiche(m, nom, x, y, l, angle=0., z=.03):
    h = l * PLAN[nom][6] / PLAN[nom][5]
    with m.repere((x, y, z), rz=angle): image(m, nom, -l / 2, l / 2, 0, h)


def grimpante(m, x, h, l, fleurs='E0559A', graine=0):
    """Bougainvillée le long d'un mur : des tiges, un nuage de feuilles qui s'étale en haut, des fleurs devant. Plaquée au mur à hauteur du visage."""
    g = np.random.default_rng(graine)
    for k in (-.6, .1, .7): tuyau(m, [(x + k * .5, 0, .35), (x + k * 1.3, h * .35, .3), (x + k * .5 - .3, h * .7, .35), (x + k * l * .4, h * .95, .4)], .13, 'Bois', '8A5F3E', 5)
    for t in np.linspace(.28, 1, 14):
        a, b, c, r = x + g.uniform(-.5, .5) * (1.2 + l * max(0, t - .4) * 1.5), h * t, .25 + g.uniform(0, .3), g.uniform(.75, 1.2); c = .42 - r if b - r < 3.9 else c; feuillage(m, a, b, c, r, eclaircir('6F9A3E', g.uniform(.82, 1.12)), 8, 4, .9)
        for q in g.uniform(0, 2 * pi, 3): boule(m, a + cos(q) * r * .75, b + sin(q) * r * .65, c + r * .66, g.uniform(.24, .36), 'Lisse', eclaircir(fleurs, g.uniform(.9, 1.1)), 5, 3, .9)


def lambris(m, faces, h, teinte, y=0., marge=0.):
    """Bas de mur peint et sa moulure, depuis la hauteur y. faces : (axe, place, sens, début, fin, ouvertures) ; marge : la place de leur encadrement."""
    for axe, w, sens, u0, u1, trous in faces: bande(m, axe, w, sens, u0, u1, y, y + h, .06, 'Crepi', teinte, trous, marge, b=0); bande(m, axe, w, sens, u0, u1, y + h, y + h + .32, .2, 'Bois', 'B98A5E', trous, marge, b=.06)


# ------------------------------------------------------------------ fenêtres, portes
def volet(m, x, y0, y1, l, sens, teinte, angle=175):
    """Volet à lames ; x : charnière, sens : -1 à gauche, 1 à droite de la fenêtre."""
    with m.repere((x, 0, .12), ry=-sens * (180 - angle) if sens > 0 else (180 - angle)):
        a, b = sorted((0, sens * l)); h = y1 - y0; c = eclaircir(teinte, 1.0); e = .30
        for p in ((a, a + e, y0, y1), (b - e, b, y0, y1), (a + e, b - e, y0, y0 + e), (a + e, b - e, y1 - e, y1), (a + e, b - e, y0 + h * .48, y0 + h * .48 + e * .8)): boite(m, *p, 0, .22, 'Lisse', c, .04, sans='z')
        m.grille('Lisse', (a + e, y0, .03), X * (l - 2 * e), Y * h, 1, 1, teinte=eclaircir(teinte, .62)); n = max(3, round(h / .55))
        for i in range(n): y = y0 + e + (h - 2 * e) * i / n; m.grille('Lisse', (a + e, y, .19), X * (l - 2 * e), np.array([0, (h - 2 * e) / n * .94, -.13]), 1, 1, teinte=eclaircir(teinte, .97 - .05 * (i % 2)))


def fenetre(m, t, f, vitre='vitre1', volets=None, bois='FFF3DA', prof=.75, barreaux=(1, 2), fleurs=None, angle=175, larg=.62, dos=False):
    """Remplit une ouverture : vitre, petits bois, volets, jardinière."""
    u = f(t.u); a, b = u - t.l / 2, u + t.l / 2; y0, y1 = t.y0, t.y1; image(m, vitre, a, b, y0, y1, -prof, dos=dos); e = .24
    for p in ((a, a + e, y0, y1), (b - e, b, y0, y1), (a, b, y0, y0 + e), (a, b, y1 - e, y1)): boite(m, *p, -prof, -prof + .22, 'Lisse', bois, .03, sans='z')
    for i in range(barreaux[0]): x = a + (b - a) * (i + 1) / (barreaux[0] + 1); boite(m, x - .1, x + .1, y0, y1, -prof, -prof + .16, 'Lisse', bois, 0, sans='zyY')
    for i in range(barreaux[1]): y = y0 + (y1 - y0) * (i + 1) / (barreaux[1] + 1); boite(m, a, b, y - .08, y + .08, -prof, -prof + .15, 'Lisse', bois, 0, sans='zxX')
    if volets: k = larg * (1 if t.arc == 0 else 1.1); volet(m, a - k * .1, y0 - .05, y1 - t.arc * .4 + .05, t.l / 2 + .1, -1, volets, angle); volet(m, b + k * .1, y0 - .05, y1 - t.arc * .4 + .05, t.l / 2 + .1, 1, volets, angle)
    if fleurs: jardiniere(m, u, y0 - .55, t.l + .5, fleurs, z=.1)


def feuille(m, o, d, l, teinte, creux=.25, larg=.5, k=3):
    """Feuille pliée, visible des deux côtés : part de o vers d (longueur comprise)."""
    o, d = np.asarray(o, float), np.asarray(d, float); L = np.linalg.norm(d); c = unite(np.cross(d, Y)) if abs(d[1]) < .98 * L else X; n = unite(np.cross(c, d)); n = n if n[1] > 0 else -n; t = np.linspace(0, 1, k + 1); w = larg * np.sin(np.pi * np.clip(t * .92 + .08, 0, 1)) ** .8; w[-1] = 0; axe = o + t[:, None] * d - Y * (creux * L * t ** 2)[:, None]
    P = np.stack([axe + c * w[:, None] + n * (w * .25)[:, None], axe, axe - c * w[:, None] + n * (w * .25)[:, None]], 1); C = np.stack([coul(teinte) * q for q in (1.08, .82, 1.0)]); C = np.tile(C, (k + 1, 1, 1)) * (.78 + .30 * t)[:, None, None]
    for s in (0, 1): nappe(m, P, 'Lisse', C, envers=bool(s))


def touffe(m, x, y, z, r, teinte, n=7, h=1., graine=0, larg=.22):
    """Petit bouquet de feuilles : herbe, plante en pot."""
    g = np.random.default_rng(graine)
    for i in range(n): a = 2 * pi * (i + g.uniform(-.3, .3)) / n; k = g.uniform(.6, 1.1); feuille(m, (x + .15 * r * cos(a), y, z + .15 * r * sin(a)), (cos(a) * r * k, h * g.uniform(.7, 1.2), sin(a) * r * k), 1, eclaircir(teinte, g.uniform(.85, 1.15)), .35, larg * r, 2)


def feuillage(m, x, y, z, r, teinte, n=8, k=5, aplat=1., bas=-90):
    """Boule de feuilles ; l'image des feuilles est sombre, la teinte est donc relevée."""
    boule(m, x, y, z, r, 'Feuillage', eclaircir(teinte, 1.42), n, k, aplat, bas)


def boules(m, x, y, z, r, teinte, n=6, graine=0, aplat=.8, etale=(1, .5, 1), k=(8, 5), bas=-60):
    """Feuillage ou fleurs en boules : un nuage de petites sphères. bas : l'angle où elles s'arrêtent ; -90 pour un arbre, qu'on voit d'en dessous."""
    g = np.random.default_rng(graine)
    for i in range(n): d = g.normal(size=3); d = d / np.linalg.norm(d) * np.array(etale) * r * .62; q = r * g.uniform(.45, .7); feuillage(m, x + d[0], y + abs(d[1]) * .9, z + d[2], q, eclaircir(teinte, g.uniform(.82, 1.12)), k[0], k[1], aplat, bas)


def jardiniere(m, x, y, l, fleurs, z=.0, bac='B5623C', graine=None):
    """Bac à fleurs, peu profond : devant une fenêtre du rez-de-chaussée, il est à hauteur des yeux."""
    g = np.random.default_rng(int(abs(x * 31 + y * 17)) if graine is None else graine); boite(m, x - l / 2, x + l / 2, y - .1, y + .65, z, z + .35, 'Lisse', bac, .08, sans='z'); m.grille('Lisse', (x - l / 2 + .1, y + .6, z + .28), X * (l - .2), -Z * .26, 1, 1, Y, teinte='5A3D2B')
    n = max(3, round(l / .78))
    for i in range(n): k = x - l / 2 + l * (i + .5) / n; feuillage(m, k, y + .72 + g.uniform(0, .25), z - .12 + g.uniform(-.06, .06), g.uniform(.44, .52), eclaircir('6F9A3E', g.uniform(.85, 1.15)), 6, 3, .9, -10); boule(m, k + g.uniform(-.25, .25), y + 1.14 + g.uniform(0, .2), z + .02 + g.uniform(-.1, .1), g.uniform(.21, .29), 'Lisse', fleurs, 5, 2, .9, -25)


def porte_bois(m, t, f, teinte, prof=.7, hublot=True):
    """Porte fermée en planches, avec pentures et poignée."""
    u = f(t.u); a, b = u - t.l / 2, u + t.l / 2; n = max(3, round(t.l / 1.1)); d = (b - a) / n; m.grille('Lisse', (a, t.y0, -prof - .12), X * t.l, Y * t.h, 1, 1, Z, teinte='241C18')
    for i in range(n): boite(m, a + i * d + .02, a + (i + 1) * d - .02, t.y0, t.y1, -prof - .1, -prof + .12, 'Bois', eclaircir(teinte, 1 + .05 * ((i * 5) % 3 - 1)), .06, sans='zyY', fil='y')
    for y in (t.y0 + t.h * .16, t.y0 + t.h * .68): boite(m, a + .05, b - .5, y, y + .32, -prof + .1, -prof + .26, 'Metal', FER, .05, sans='z')
    boule(m, b - .55, t.y0 + t.h * .45, -prof + .3, .2, 'Metal', 'E2B23A', 8, 6)
    if hublot: rond(m, u, t.y0 + t.h * .78 - t.arc * .1, -prof + .1, min(.75, t.l * .22), .16, 'Metal', 'C79A4A', 14, .05, axe='z'); rond(m, u, t.y0 + t.h * .78 - t.arc * .1, -prof + .2, min(.55, t.l * .16), .08, 'Lisse', VERRE, 12, .02, axe='z')


# ------------------------------------------------------------------ habillage des murs
def intervalles(u0, u1, trous, y0, y1, marge=.0):
    """Morceaux de [u0, u1] que n'interrompt aucune ouverture entre y0 et y1."""
    L = [(u0, u1)]
    for t in trous:
        if t.y0 >= y1 - .05 or t.y1 <= y0 + .05: continue
        a, b = t.u0 - marge, t.u1 + marge; L = [q for p in L for q in ((p[0], min(p[1], a)), (max(p[0], b), p[1])) if q[1] - q[0] > .15]
    return L


def bande(m, axe, w, sens, u0, u1, y0, y1, ep, mat='Taille', teinte=PIERRE, trous=(), marge=0., b=.12, pas=6., retour=(0, 0)):
    """Bande en saillie le long d'un mur : soubassement, bandeau, corniche. retour : dépassement aux deux bouts."""
    with sur_mur(m, axe, w, sens) as f:
        for a, c in intervalles(u0 - retour[0], u1 + retour[1], trous, y0, y1, marge): p, q = sorted((f(a), f(c))); boite(m, p, q, y0, y1, -.1, ep, mat, teinte, b, sans='z', pas=pas)


def modillons(m, axe, w, sens, u0, u1, y, ep=.8, h=.8, l=.55, pas=2.2, teinte=PIERRE, mat='Taille'):
    """Petites consoles sous une corniche."""
    n = max(1, round((u1 - u0) / pas))
    with sur_mur(m, axe, w, sens) as f:
        for i in range(n): u = f(u0 + (u1 - u0) * (i + .5) / n); console(m, u, y, ep, h, l, mat, teinte, 0)


def console(m, x, y, ep, h, l, mat='Taille', teinte=PIERRE, b=.05):
    """Console galbée : pend sous la hauteur y, avance de ep. b = 0 : version simple, pour les longues rangées."""
    P = [(0, y), (ep, y), (ep, y - h * .32), (ep * .34, y - h), (0, y - h)] if not b else [(0, y), (ep, y), (ep, y - h * .28), (ep * .72, y - h * .42), (ep * .42, y - h * .74), (ep * .30, y - h), (0, y - h)]
    with m.repere((x - l / 2, 0, 0), ry=-90): prisme(m, [(p, q) for p, q in P], 0, -l, mat, teinte, b, dos=True)


def chaine(m, x, z, sx, sz, y0, y1, mat='Taille', teinte=PIERRE, h=1.55, a=1.9, b=1.15, ep=.2, graine=0):
    """Chaîne d'angle : pierres alternées sur le coin (x, z) d'un bâtiment qui s'étend vers -sx, -sz."""
    n = max(1, round((y1 - y0) / h)); h = (y1 - y0) / n; g = np.random.default_rng(graine + int(abs(x * 7 + z * 3)))
    for i in range(n):
        lx, lz = (a, b) if i % 2 else (b, a); x0, x1 = sorted((x + sx * ep, x - sx * lx)); z0, z1 = sorted((z + sz * ep, z - sz * lz)); boite(m, x0, x1, y0 + i * h + .03, y0 + (i + 1) * h - .03, z0, z1, mat, eclaircir(teinte, g.uniform(.92, 1.04)), .1, sans=('x' if sx > 0 else 'X') + ('z' if sz > 0 else 'Z'))


def eclat(m, x, y, r, graine=0, mat='Pierre', z=.02, aplat=.7, bord='F2E2C4'):
    """Morceau de crépi tombé : la pierre apparaît, avec un bord épais."""
    g = np.random.default_rng(graine); n = 15; k = g.uniform(.5, 1.2, n); k = (2 * k + np.roll(k, 1)) / 3; a = np.linspace(0, 2 * pi, n, endpoint=False) + g.uniform(-.09, .09, n); P = np.stack([x + np.cos(a) * k * r, y + np.sin(a) * k * r * aplat], 1); m.ajouter(mat, np.r_[[(x, y, z)], np.c_[P, np.full(n, z)]], np.tile(Z, (n + 1, 1)), [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], teinte='E2B892', ech_uv=2.)
    Q = P + (P - (x, y)) * (.11 / r); i = np.arange(n); j = (i + 1) % n; V = np.r_[np.c_[P, np.full(n, z)], np.c_[Q, np.full(n, z + .07)]]; m.ajouter('Crepi', V, np.r_[np.c_[-(P - (x, y)) / r, np.full(n, .6)], np.tile(Z, (n, 1))], np.r_[np.stack([i, j, j + n], 1), np.stack([i, j + n, i + n], 1)], teinte=bord)


def facade(m, axe, w, sens, ep, u0, u1, y0, y1, teinte, trous=(), interieur=None, style=None, socle=2.3, mat='Crepi', graine=0, eclats=2, col='Slate', haut=None, cadre=PIERRE, bouts='', mat_socle='Pierre', teinte_socle='EFE2CC'):
    """Mur complet vu de dehors : crépi, soubassement, encadrements et remplissage des ouvertures selon Trou.k :
    genre ('arche' libre, 'fenetre', 'porte' fermée), vitre, volets, fleurs, plein (pas de passage), larg."""
    w0, w1 = sorted((w, w - sens * ep)); ext, inte = (mat, teinte), interieur; mur(m, axe, u0, u1, w0, w1, y0, y1, *((ext, inte) if sens < 0 else (inte, ext)), trous=trous, bouts=bouts, dessus=haut, tableau=('Taille', eclaircir(cadre, .96)), col=None)
    if col: blocs_mur(m, axe, u0, u1, w0, w1, y0, y1, [t for t in trous if not t.k.get('plein')], col)
    bas = [t for t in trous if t.y0 < y0 + socle]
    if socle: bande(m, axe, w, sens, u0, u1, y0, y0 + socle, .3, mat_socle, teinte_socle, bas, marge=.9, b=.16)
    g = np.random.default_rng(graine + int(abs(w * 13 + u0)))
    with sur_mur(m, axe, w, sens) as f:
        for t in trous:
            genre = t.k.get('genre', 'arche')
            if genre == 'arche': encadrer(m, t, f, t.k.get('larg', 1.1), .42, teinte=cadre, graine=graine)
            elif genre == 'fenetre': encadrer(m, t, f, t.k.get('larg', .62), .26, teinte=cadre, haut_bloc=1.6, seuil=True, cle=t.arc > 0 or t.l > 3, graine=graine); fenetre(m, t, f, dos=bool(interieur), **{q: t.k[q] for q in ('vitre', 'volets', 'bois', 'barreaux', 'fleurs', 'angle', 'prof') if q in t.k})
            elif genre == 'porte': encadrer(m, t, f, t.k.get('larg', .85), .32, teinte=cadre, graine=graine); porte_bois(m, t, f, t.k.get('teinte', (style or BLEUS)['porte']))
        faits = 0
        for _ in range(30):
            if faits >= eclats: break
            r = g.uniform(1.0, 1.9); u, y = g.uniform(u0 + 2.6, u1 - 2.6), g.uniform(y0 + socle + 1.5, y1 - 1.6)
            if all(abs(u - t.u) > t.l / 2 + r + (t.l / 2 + 1 if t.k.get('volets') else 1.2) or not t.y0 - 2 - r < y < t.y1 + r + 1.6 for t in trous): eclat(m, f(u), y, r, int(g.integers(999)), bord=eclaircir(teinte, 1.12)); faits += 1


def store(m, x, y, l, prof, c1, c2, chute=1.5, retombe=.75, bandes=None, col=False):
    """Store rayé en toile, accroché à la hauteur y, visible dessus et dessous."""
    n = bandes or max(4, round(l / 1.15)); d = l / n; P = np.array([0, y - chute, prof]); H = np.array([0, y, .1])
    for i in range(n):
        a = x - l / 2 + i * d; c = c1 if i % 2 == 0 else c2; t = np.linspace(0, 1, 4)[:, None]; L = H + (P - H) * t; L[:, 1] -= .16 * np.sin(np.pi * t[:, 0]); V = np.stack([L + X * a, L + X * (a + d)], 1)
        for s in (0, 1): nappe(m, V - (0, .03 * s, 0), 'Lisse', eclaircir(c, 1 if not s else .8), envers=bool(s))
        q = np.linspace(pi, 2 * pi, 7); B = np.stack([a + d / 2 + np.cos(q) * d / 2, y - chute - retombe * .55 + np.sin(q) * retombe * .5, np.full(7, prof)], 1); V = np.r_[[(a, y - chute, prof), (a + d, y - chute, prof)], B[::-1]]
        for s in (1, -1): m.ajouter('Lisse', V, [(0, 0, s)] * 9, [(0, 1, 2), *[(0, k, k + 1) for k in range(2, 8)]], teinte=eclaircir(c, .96 if s > 0 else .78))
    for q in (-1, 1): tuyau(m, [(x + q * (l / 2 - .15), y - chute - 1.6, .05), (x + q * (l / 2 - .15), y - chute - .05, prof - .05)], .08, 'Metal', FER, 5)
    boite(m, x - l / 2 - .1, x + l / 2 + .1, y - .1, y + .3, 0, .4, 'Metal', FER2, .06, sans='z')


def balcon(m, x, y, l, prof, fer=FER, fleurs=None, h=3., col=True):
    """Dalle de pierre sur consoles et garde-corps en fer."""
    boite(m, x - l / 2, x + l / 2, y - .55, y, -.1, prof, 'Taille', PIERRE, .14, sans='z')
    for k in ((-1, 1) if l < 9 else (-1, 0, 1)): console(m, x + k * (l / 2 - .8), y - .55, prof * .8, 1.7, .8)
    B = [(x - l / 2 + .2, prof * .02), (x - l / 2 + .2, prof - .2), (x + l / 2 - .2, prof - .2), (x + l / 2 - .2, prof * .02)]
    for a, b in zip(B, B[1:]):
        boite(m, min(a[0], b[0]) - .1, max(a[0], b[0]) + .1, y + h - .18, y + h, min(a[1], b[1]) - .1, max(a[1], b[1]) + .1, 'Metal', fer, .05); n = max(2, round(hypot(b[0] - a[0], b[1] - a[1]) / .62))
        for i in range(n + 1): u, v = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n; tuyau(m, [(u, y, v), (u, y + h - .1, v)], .06, 'Metal', fer, 4, bouts=False)
    if col: m.bloc(x - l / 2, x + l / 2, y - .55, y, 0, prof, 'Slate'); m.bloc(x - l / 2, x + l / 2, y, y + h, prof - .3, prof, 'Metal'); m.bloc(x - l / 2, x - l / 2 + .3, y, y + h, 0, prof, 'Metal'); m.bloc(x + l / 2 - .3, x + l / 2, y, y + h, 0, prof, 'Metal')
    if fleurs: jardiniere(m, x, y + h - 1.3, l * .7, fleurs, z=prof - .05)


def loggia(m, x, y, l, h, prof, teinte, toit='Tuiles', vitre='vitre2'):
    """Balcon de bois fermé, à petites fenêtres, porté par des consoles."""
    c, clair = teinte, eclaircir(teinte, 1.18)
    for k in (-1, 0, 1) if l > 6 else (-1, 1): console(m, x + k * (l / 2 - .7), y, prof * .9, 2., .7)
    boite(m, x - l / 2, x + l / 2, y, y + h * .40, -.1, prof, 'Lisse', c, .1, sans='z'); boite(m, x - l / 2 - .18, x + l / 2 + .18, y - .1, y + .28, -.1, prof + .18, 'Lisse', clair, .07, sans='z'); boite(m, x - l / 2 - .14, x + l / 2 + .14, y + h * .38, y + h * .44, -.1, prof + .14, 'Lisse', clair, .06, sans='z')
    n = max(2, round(l / 2.1)); d = l / n
    for i in range(n): a = x - l / 2 + i * d; boite(m, a + .28, a + d - .28, y + .55, y + h * .34, prof - .1, prof + .10, 'Lisse', eclaircir(c, .86), .07, sans='z'); image(m, vitre, a + .2, a + d - .2, y + h * .44, y + h * .90, prof - .22)
    for i in range(n + 1): a = x - l / 2 + i * d; boite(m, a - .17, a + .17, y + h * .42, y + h * .92, prof - .34, prof, 'Lisse', c, .05)
    for s in (-1, 1):
        with m.repere((x + s * l / 2, 0, prof / 2), ry=90 * s): image(m, vitre, -prof / 2 + .15, prof / 2 - .15, y + h * .44, y + h * .90, -.2); boite(m, -prof / 2, -prof / 2 + .3, y + h * .42, y + h * .92, -.34, 0, 'Lisse', c, .05); boite(m, prof / 2 - .3, prof / 2, y + h * .42, y + h * .92, -.34, 0, 'Lisse', c, .05)
    boite(m, x - l / 2 - .1, x + l / 2 + .1, y + h * .90, y + h, -.1, prof + .1, 'Lisse', c, .06, sans='z'); boite(m, x - l / 2 - .35, x + l / 2 + .35, y + h, y + h + .3, -.1, prof + .35, 'Lisse', clair, .08, sans='z')
    a, b, z1, y1, yh = x - l / 2 - .35, x + l / 2 + .35, prof + .35, y + h + .3, y + h + 1.7; e = min(1.6, l * .25); k = 1 / TUILE[toit]
    for V, N in ((((a, y1, z1), (b, y1, z1), (b - e, yh, 0), (a + e, yh, 0)), (0, 1, .7)), (((a, y1, 0), (a, y1, z1), (a + e, yh, 0)), (-1, 1, .1)), (((b, y1, z1), (b, y1, 0), (b - e, yh, 0)), (1, 1, .1))): V = np.array(V, float); g = V[1] - V[0]; g = unite(g); r = unite(np.cross(np.cross(g, V[-1] - V[0]), g)); m.ajouter(toit, V, np.tile(unite(N), (len(V), 1)), [(0, i, i + 1) for i in range(1, len(V) - 1)], uv=np.stack([(V - V[0]) @ g, -((V - V[0]) @ r)], 1) * k)


def lanterne(m, x, y, z=0., bras=1.5, teinte=FER):
    """Lanterne murale sur bras de fer."""
    tuyau(m, [(x, y, z), (x, y + .5, z + bras * .4), (x, y + .55, z + bras * .8), (x, y + .3, z + bras)], .09, 'Metal', teinte, 5); boite(m, x - .22, x + .22, y - .6, y + .6, z, z + .12, 'Metal', teinte, .04, sans='z')
    with m.repere((x, y - 1.35, z + bras)): lampe(m, .42, 1.3, teinte)


def lampe(m, r, h, teinte=FER):
    """Corps de lanterne à six pans, avec sa lumière."""
    tourner(m, [(0, 0), (r * .7, 0), (r * .8, h * .1)], 'Metal', teinte, 6, lisse=1); tourner(m, [(r * .66, h * .1), (r * .95, h * .72)], 'Lisse', 'FFE6A0', 6, lisse=1); tourner(m, [(r * 1.0, h * .70), (r * 1.25, h * .78), (r * .35, h * 1.08), (r * .18, h * 1.25), (0, h * 1.3)], 'Metal', teinte, 6, lisse=1)
    for i in range(6): a = radians(60 * i); tuyau(m, [(cos(a) * r * .8, h * .1, sin(a) * r * .8), (cos(a) * r * .98, h * .73, sin(a) * r * .98)], .05, 'Metal', teinte, 4, bouts=False)


# ------------------------------------------------------------------ parapets, rambardes
GARDE, MURET = 2.2, 1.7          # hauteur des garde-corps et des murets de terrasse, sur le plan : debout, on voit et on tire par-dessus


def parapet(m, axe, u0, u1, w0, w1, y, h=2.6, teinte='F6DDA8', trous=(), mat='Crepi', col='Slate', pas=4.2, chapeau=PIERRE, bouts='ab', larg=.22):
    """Muret de terrasse et ses pierres de couverture ; trous : passages (u0, u1)."""
    L = [(u0, u1)]
    for a, b in trous: L = [q for p in L for q in ((p[0], min(p[1], a)), (max(p[0], b), p[1])) if q[1] - q[0] > .3]
    for a, b in L:
        mur(m, axe, a, b, w0, w1, y, y + h, (mat, teinte), (mat, teinte), bouts='ab', col=None); n = max(1, round((b - a) / pas)); d = (b - a) / n
        for i in range(n):
            p, q = a + i * d + .02, a + (i + 1) * d - .02; p -= larg * (i == 0); q += larg * (i == n - 1); c = eclaircir(chapeau, 1 + .035 * ((i * 7) % 3 - 1))
            if axe == 'x': boite(m, p, q, y + h - .02, y + h + .42, w0 - larg, w1 + larg, 'Taille', c, .1)
            else: boite(m, w0 - larg, w1 + larg, y + h - .02, y + h + .42, p, q, 'Taille', c, .1)
        if col: (m.bloc(a, b, y, y + h + .4, w0, w1, col) if axe == 'x' else m.bloc(w0, w1, y, y + h + .4, a, b, col))


def creneaux(m, axe, u0, u1, w0, w1, y, h=2.2, l=3., vide=2.2, mat='Pierre', teinte=BLANC, col='Slate'):
    """Merlons de rempart."""
    n = max(1, round((u1 - u0 + vide) / (l + vide))); pas = (u1 - u0 + vide) / n; l = pas - vide
    for i in range(n):
        a = u0 + i * pas; p = (a, a + l, y, y + h, w0, w1) if axe == 'x' else (w0, w1, y, y + h, a, a + l); boite(m, *p, mat, teinte, .18, sans='y'); q = (a - .15, a + l + .15, y + h, y + h + .4, w0 - .18, w1 + .18) if axe == 'x' else (w0 - .18, w1 + .18, y + h, y + h + .4, a - .15, a + l + .15); boite(m, *q, 'Taille', PIERRE, .12)
        if col: m.bloc(*p[:2], y, y + h + .4, *p[4:], col)


def rambarde(m, points, h=3.1, teinte='F2B632', pas=3.6, r=.11, mat='Metal', col=True, milieu=1, r_poteau=None):
    """Garde-corps en tubes le long d'une ligne (les points donnent la hauteur du sol)."""
    P = [np.asarray(p, float) for p in points]; H = Y * h; tuyau(m, [p + H for p in P], r * 1.15, mat, teinte, 6)
    for k in range(milieu): tuyau(m, [p + H * (k + 1) / (milieu + 1) for p in P], r * .8, mat, teinte, 5)
    for a, b in zip(P, P[1:]):
        L = np.linalg.norm(b - a); n = max(1, round(L / pas))
        for i in range(n + 1): q = a + (b - a) * i / n; tuyau(m, [q, q + H], r_poteau or r, mat, teinte, 6, bouts=False)
        if col: d = unite((b - a) * (1, 0, 1)); pente = (b - a)[1] / max(np.linalg.norm((b - a) * (1, 0, 1)), .01); R = np.stack([np.cross(Y, d), unite(np.cross(unite(b - a), np.cross(Y, d))), unite(b - a)], 1); m.bloc_libre((a + b) / 2 + H / 2, (.25, h * cos(atan2(pente, 1)), L), R, 'Metal')


def balustres(m, axe, u0, u1, w, y, h=2.8, teinte=PIERRE, col='Slate', pas=1.25):
    """Balustrade de pierre."""
    n = max(1, round((u1 - u0) / pas)); q = lambda a, b, d, e, l: (a, b, d, e, w - l, w + l) if axe == 'x' else (w - l, w + l, d, e, a, b); boite(m, *q(u0, u1, y, y + .35, .5), 'Taille', teinte, .08, sans='y'); boite(m, *q(u0 - .1, u1 + .1, y + h - .4, y + h, .55), 'Taille', teinte, .1)
    for i in range(n): u = u0 + (u1 - u0) * (i + .5) / n; tourner(m, [(.20, y + .35), (.36, y + .8), (.36, y + 1.0), (.15, y + h * .62), (.24, y + h - .4)], 'Taille', teinte, 6, lisse=70, c=(u, w) if axe == 'x' else (w, u))
    if col: m.bloc(*q(u0, u1, y, y + h, .5), col)


# ------------------------------------------------------------------ toits
def pan(m, P, mat='Tuiles', teinte=BLANC, pas=6., dessous=False):
    """Pan de toit plat donné par 3 ou 4 points, égout d'abord (deux premiers points) ; tuiles dans le sens de la pente. dessous : vu d'en bas."""
    P = np.asarray(P, float); g = unite(P[1] - P[0]); n = unite(np.cross(P[1] - P[0], P[-1] - P[0])); n = n if n[1] > 0 else -n; r = np.cross(g, n); r = r if r[1] > 0 else -r; q = P if len(P) == 4 else np.r_[P[:2], P[2:3], P[2:3]]; a = max(1, ceil(np.linalg.norm(P[1] - P[0]) / pas)); b = max(1, ceil(np.linalg.norm(q[3] - q[0]) / pas)); s, t = np.meshgrid(np.linspace(0, 1, a + 1), np.linspace(0, 1, b + 1), indexing='ij'); s, t = s[..., None], t[..., None]
    V = (q[0] * (1 - s) + q[1] * s) * (1 - t) + (q[3] * (1 - s) + q[2] * s) * t; D = V - P[0]; uv = np.stack([D @ g, -(D @ r)], -1) / TUILE[mat]; nappe(m, V, mat, teinte, uv, envers=(np.cross(V[1, 0] - V[0, 0], V[0, 1] - V[0, 0])[1] < 0) != dessous)
    return g, n, r


def bord_tuiles(m, a, b, centre, teinte='D8744A', r=.42, saillie=.25):
    """Rangée de bouts de tuiles rondes le long de l'égout, de a à b ; centre : un point du bâtiment, pour savoir où est le dehors."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a); n = max(1, round(L / 1.2)); d = unite(b - a); dehors = np.cross(d, Y); dehors = dehors if dehors @ ((a + b) / 2 - centre) > 0 else -dehors; t = np.linspace(0, pi, 6); i = np.arange(5); T = np.r_[np.stack([i, i + 1, i + 7], 1), np.stack([i, i + 7, i + 6], 1)]; rond_ = np.array([d * cos(q) + Y * sin(q) for q in t])
    for k in range(n):
        O = a + d * L * (k + .5) / n + dehors * saillie; V = O + rond_ * r; c = eclaircir(teinte, .9 + .12 * ((k * 5) % 3)); m.ajouter('Lisse', np.r_[[O], V], np.tile(dehors, (7, 1)), [(0, j, j + 1) for j in range(1, 6)], teinte=c); m.ajouter('Lisse', np.r_[V, V - dehors * (saillie + .5)], np.tile(rond_, (2, 1)), T, teinte=c)


def toit_pavillon(m, x0, x1, z0, z1, y, h, deb=.9, mat='Tuiles', teinte=BLANC, faite=None, col='Slate', embouts=True):
    """Toit à quatre pans ; débord deb. Le faîte suit le plus long côté."""
    a, b, c, d = x0 - deb, x1 + deb, z0 - deb, z1 + deb; lx, lz = b - a, d - c; k = min(lx, lz) / 2 * (.999 if faite is None else faite); cx, cz = (a + b) / 2, (c + d) / 2; F = [(a + k, y + h, cz), (b - k, y + h, cz)] if lx >= lz else [(cx, y + h, c + k), (cx, y + h, d - k)]; F = np.array(F); A, B, C, D = (np.array(p, float) for p in ((a, y, c), (b, y, c), (b, y, d), (a, y, d)))
    if lx >= lz: pans = [(B, A, F[0], F[1]), (D, C, F[1], F[0]), (A, D, F[0]), (C, B, F[1])]
    else: pans = [(A, D, F[1], F[0]), (C, B, F[0], F[1]), (B, A, F[0]), (D, C, F[1])]
    for P in pans:
        pan(m, P, mat, teinte)
        if embouts and mat == 'Tuiles': bord_tuiles(m, P[0], P[1], (cx, y, cz))
    r = .38
    for p, q in ((A, F[0]), (D, F[0] if lx >= lz else F[1]), (B, F[1] if lx >= lz else F[0]), (C, F[1]), (F[0], F[1])):
        if np.linalg.norm(q - p) > .5: tuyau(m, np.linspace(p, q, 2), r, 'Lisse', 'D06A44' if mat == 'Tuiles' else FER2, 6)
    boite(m, a + .15, b - .15, y - .45, y - .05, c + .15, d - .15, 'Bois', BOIS2, .06)
    if col: n = 3; [m.bloc(a + k * i / n * .999, b - k * i / n * .999, y + h * i / n, y + h * (i + 1) / n, c + k * i / n * .999, d - k * i / n * .999, col) for i in range(n)]


def toit_2pans(m, x0, x1, z0, z1, y, h, axe='x', deb=.9, rive=.6, mat='Tuiles', teinte=BLANC, pignon=None):
    """Toit à deux pans, faîte le long de axe ; pignon : (matière, teinte) pour fermer les bouts."""
    if axe == 'x': cz = (z0 + z1) / 2; e = deb * h / ((z1 - z0) / 2); a, b = x0 - rive, x1 + rive; P = [((b, y - e, z0 - deb), (a, y - e, z0 - deb), (a, y + h, cz), (b, y + h, cz)), ((a, y - e, z1 + deb), (b, y - e, z1 + deb), (b, y + h, cz), (a, y + h, cz))]; F = [(a, y + h, cz), (b, y + h, cz)]; T = [((x0, y, z0), (x0, y, z1), (x0, y + h, cz), -X), ((x1, y, z0), (x1, y, z1), (x1, y + h, cz), X)]
    else: cx = (x0 + x1) / 2; e = deb * h / ((x1 - x0) / 2); a, b = z0 - rive, z1 + rive; P = [((x0 - deb, y - e, a), (x0 - deb, y - e, b), (cx, y + h, b), (cx, y + h, a)), ((x1 + deb, y - e, b), (x1 + deb, y - e, a), (cx, y + h, a), (cx, y + h, b))]; F = [(cx, y + h, a), (cx, y + h, b)]; T = [((x0, y, z0), (x1, y, z0), (cx, y + h, z0), -Z), ((x0, y, z1), (x1, y, z1), (cx, y + h, z1), Z)]
    for q in P:
        q = np.array(q, float); g, n, _ = pan(m, q, mat, teinte); pan(m, q - n * .3, 'Bois', BOIS2, dessous=True)
        if mat == 'Tuiles': bord_tuiles(m, q[0], q[1], ((x0 + x1) / 2, y, (z0 + z1) / 2))
        for i, j in ((0, 3), (1, 2)): poutre(m, q[i] - n * .16, q[j] - n * .16, .34, .42, 'Lisse', 'C9623E' if mat == 'Tuiles' else FER2, .05)
    tuyau(m, F, .42, 'Lisse', 'D06A44' if mat == 'Tuiles' else FER2, 8)
    if pignon:
        for A, B, C, n in T: m.ajouter(pignon[0], [A, B, C], [n] * 3, [(0, 1, 2)], teinte=pignon[1])


def toit_voute(m, x0, x1, z0, z1, y, fleche, mat='Tole', teinte='8FC3BE', n=14, ep=.35, dessous='7C8794', deb=.8):
    """Toit de tôle en arc, tendu entre x0 et x1, le long de z. Donne la fonction hauteur(x)."""
    l = (x1 - x0) / 2; R = (l * l + fleche * fleche) / (2 * fleche); cx, cy = (x0 + x1) / 2, y + fleche - R; A = np.arcsin(l / R); t = np.linspace(-A - deb / R, A + deb / R, n + 1); a, b = z0 - deb, z1 + deb; k = max(2, ceil((b - a) / 7)); zz = np.linspace(a, b, k + 1)
    for r, inv, c in ((R, False, teinte), (R - ep, True, dessous)): V = np.stack([np.stack([cx + r * np.sin(t), cy + r * np.cos(t), np.full(n + 1, z)], 1) for z in zz], 0); uv = np.stack(np.broadcast_arrays(zz[:, None] / TUILE[mat], R * t[None] / TUILE[mat]), -1); nappe(m, V, mat, c, uv, envers=(np.cross(V[1, n // 2] - V[0, n // 2], V[0, n // 2 + 1] - V[0, n // 2])[1] < 0) != inv)
    for z, s in ((a, -1), (b, 1)): P = np.stack([cx + np.r_[R * np.sin(t), (R - ep) * np.sin(t[::-1])], cy + np.r_[R * np.cos(t), (R - ep) * np.cos(t[::-1])]], 1); i = np.arange(n); m.ajouter('Metal', np.c_[P, np.full(len(P), z)], np.tile(Z * s, (len(P), 1)), np.r_[np.stack([i, i + 1, 2 * n - i], 1), np.stack([i, 2 * n - i, 2 * n + 1 - i], 1)], teinte=eclaircir(teinte, .8))
    return lambda x: cy + np.sqrt(np.maximum(R * R - (np.asarray(x, float) - cx) ** 2, 0))
