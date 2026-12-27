"""La campagne de Fort-Fracas : ce qui donne un but et un abri à chaque terrain ouvert, sans le remplir. La place du village et ses deux maisons
du sud, le vieil aqueduc par où l'on quitte la butte du fort, la ferme en ruine ; et, au catalogue, murets de pierres sèches, gros rochers,
bottes de paille, puits, olivier de place et poteaux de direction."""
from fort_objets import *


# ------------------------------------------------------------------ la place du village
def village_place(m, s):
    """Une grande place dallée et vide, une rose des vents en son milieu ; deux maisons fermées au sud, de part et d'autre de la rue du camp."""
    x0, x1, z0, z1 = GRANDE_PLACE; xc, zc, b = (x0 + x1) / 2, (z0 + z1) / 2, 1.5; sol(m, x0 + b, x1 - b, z0 + b, z1 - b, .08, 'Dalles', 'EADBB8', pas=4.); m.bloc(x0, x1, -1.4, .08, z0, z1, 'Slate')
    for q, f in (((x0, x1, z0, z0 + b), 'x'), ((x0, x1, z1 - b, z1), 'x'), ((x0, x0 + b, z0 + b, z1 - b), 'z'), ((x1 - b, x1, z0 + b, z1 - b), 'z')): boite(m, *q[:2], -.7, .14, *q[2:], 'Taille', 'E2D0A8', .1, sans='y', fil=f)
    secteur(m, xc, zc, 12., 13.4, 0, 360, .11, 'Paves', 'CDAF82', n=48); u = np.linspace(0, 2 * pi, 49); nappe(m, [[(xc + r * sin(a), y, zc - r * cos(a)) for r, y in ((13.4, .11), (13.85, .07))] for a in u], 'Taille', 'D8C196'); secteur(m, xc, zc, 3.3, 12., 0, 360, .11, 'Taille', 'F0E2C2', n=48, k=3); P = lambda r, a: (xc + r * sin(a), .16, zc - r * cos(a))
    for i in range(8):   # huit branches, une face claire et une face sombre ; les quatre grandes montrent le fort, le phare, le camp et le moulin
        a, d = pi / 4 * i, pi / 8; pointe = P(7.6 if i % 2 else 11.6, a); [m.ajouter('Taille', [P(0, 0), P(3.3, a + sg * d), pointe], [Y] * 3, [(0, 1, 2)], teinte=c) for sg, c in ((-1, 'F7EACB'), (1, 'B9764A' if i % 2 else 'A8583C'))]
    for (a, b, c, d), h, t, g_, porte_ in zip(LOGIS, (12.4, 14.6), (ENDUITS[3], ENDUITS[1]), (33, 36), (('e', 203.), ('o', 196.))): logis(m, s, a, b, c, d, h, t, graine=g_, portes=[porte_], poutres='ns', bas=1.2)
    a, b, c, d = LOGIS[1]
    with m.repere(((a + b) / 2, 0, (c + d) / 2)): coupole(m, 0, 14.6, 0, 3., teinte=ENDUITS[2])


def pan_casse(m, axe, w0, w1, y0, L):
    """Volumes d'un mur au sommet brisé, épais de w0 à w1 : par tronçon de L (points u, y), un bloc, et une rampe dessus s'il penche."""
    q = lambda a, b, *y: (a, b, *y, w0, w1) if axe == 'x' else (w0, w1, *y, a, b)
    for (a, h), (b, k) in zip(L, L[1:]):
        bas, haut = sorted((h, k)); plat = haut - bas < .7; m.bloc(*q(a, b, y0, (h + k) / 2 if plat else bas))
        if not plat: m.rampe(*q(a, b, bas, haut), axe.upper() if k > h else axe)


# ------------------------------------------------------------------ le vieil aqueduc
AQUEDUC = (-53., 49., 225.)                   # il part du bastion et descend vers le sud-ouest
TABLIER, L_AQ = 11.2, 2.3                     # hauteur où l'on marche, demi-largeur
ARCHES = [(26., 34.), (37., 45.), (48.2, 62.2)]   # la dernière enjambe la route de l'ouest


def aqueduc(m, s):
    """Il apportait l'eau au fort ; il s'est écroulé après la route. On y marche depuis la butte : un raccourci à découvert, d'où l'on voit tout l'ouest."""
    x, z, a = AQUEDUC; c, s_ = cos(radians(a)), sin(radians(a)); terre = lambda u: hauteur(x + u * c, z - u * s_); y1, l, fin = TABLIER, L_AQ, 65.6; ped, mat = 'D2A468', 'Rempart'
    with m.repere((x, 0, z), ry=a):
        T = [Trou(p, q, -3., y1 - 1.5, 5. if q - p > 9 else 4.) for p, q in ARCHES]; mur(m, 'x', 1.5, fin, -l, l, -3., y1, (mat, OCRE), (mat, OCRE), T, tableau=('Taille', 'DDC79C'), col=None); vus = [Trou(t.u0, t.u1, max(-1., min(terre(t.u0), terre(t.u1)) - .8), t.y1, t.arc) for t in T]
        sol(m, 1.5, fin, -l, l, y1, 'Dalles', 'DCCAA2', pas=4.); m.bloc(1.5, fin, y1 - 1.3, y1, -l, l)
        for sg in (-1, 1):
            with sur_mur(m, 'x', sg * l, sg) as f: [encadrer(m, t, f, .85, .24, haut_bloc=1.7, graine=int(t.u)) for t in vus]
            bande(m, 'x', sg * l, sg, 1.5, fin, y1 - .95, y1 - .25, .34, teinte='E6D2A6')
            for p, q in {-1: ((3.6, 33.), (36.4, 60.4), (62., 65.)), 1: ((6.5, 21.), (23., 52.4), (62., 65.))}[sg]:   # parapets, par morceaux : le temps en a mangé
                boite(m, p, q, y1 - .1, y1 + 1.1, *sorted((sg * (l - .62), sg * l)), mat, CREME, .14, sans='y', fil='x'); m.bloc(p, q, y1, y1 + 1.1, *sorted((sg * (l - .62), sg * l)))
        P = [(1.5, ARCHES[0][0]), *((q, p) for (_, q), (p, _) in zip(ARCHES, ARCHES[1:])), (ARCHES[-1][1], fin)]
        for p, q in P:
            u, w = (p + q) / 2 if q - p < 8 else q - 1.7, min(1.15, (q - p) / 2 - .25); h = 6.6; m.bloc(p, q, -2., y1 - 1.3, -l, l); m.bloc(u - w, u + w, -2., h, -l - .8, l + .8)
            for sg in (-1, 1):   # contreforts
                boite(m, u - w, u + w, -3., h, *sorted((sg * l, sg * (l + .8))), mat, ped, .16, sans='y'); m.ajouter('Taille', [(u - w, h, sg * (l + .8)), (u + w, h, sg * (l + .8)), (u + w, h + 1.3, sg * l), (u - w, h + 1.3, sg * l)], [unite((0, .8, sg * 1.3))] * 4, [(0, 1, 2), (0, 2, 3)], teinte='E6D2A6')
        [m.bloc(*sorted((u, u + sg * w)), y1 - 1.5 - h, y1 - 1.3, -l, l) for t in T for u, sg in ((t.u0, 1), (t.u1, -1)) for w, h in ((t.l * .12, t.arc * .62),)]   # les reins des arches
        for k, L in enumerate(([(fin, y1 + .2), (67., 9.6), (68.4, 6.), (70.2, 3.2)], [(79., 2.8), (80.6, 5.8), (82.6, 7.4), (84.6, 4.2)])): mur_casse(m, 'x', -l, l, -1., L, mat, OCRE, graine=51 + k, col=None); pan_casse(m, 'x', -l, l, -1., L)
        gravats(m, 73.4, 0, 6.4, 5., 17, lambda u, w: hauteur(x + u * c + w * s_, z - u * s_ + w * c), (.9, 2.6), 7)
    patine(m, 2.5, .5, mats=(mat, 'Taille'))


# ------------------------------------------------------------------ la ferme en ruine
def ferme(m, s):
    """Quatre murs crevés et une cheminée debout : on y entre par trois côtés, on n'y est jamais coincé."""
    x0, x1, z0, z1 = FERME; e, mat, t = 1.4, 'Pierre', 'EBD9B4'; g = np.random.default_rng(77)
    def pan_(axe, w0, w1, L, trous=(), k=0):
        mur_casse(m, axe, w0, w1, -1.2, L, mat, t, trous, graine=60 + k)
        for q in trous:
            for w, sg in ((w0, -1), (w1, 1)):
                with sur_mur(m, axe, w, sg) as f: encadrer(m, Trou(q.u0, q.u1, max(q.y0, 0), q.y1, q.arc), f, .6, .2, haut_bloc=1.6, teinte=GRISE, graine=k, seuil=q.y0 > 0)
    pan_('x', z0, z0 + e, [(x0, 8.2), (101., 7.6), (103.4, 4.6), (105.4, 2.4)], k=1); pan_('x', z0, z0 + e, [(111., 1.8), (113.2, 3.2), (115.6, 2.6), (x1, 4.4)], k=2)
    pan_('z', x0, x0 + e, [(z0 + e, 7.8), (204., 6.), (206.4, 3.4), (208., 1.8)], k=3); pan_('x', z1 - e, z1, [(100.4, 1.6), (103.6, 3.), (106.6, 5.2), (111., 6.4), (114.4, 8.4), (x1, 9.6)], [Trou(108., 110.6, 2.6, 5.2, .7)], k=4); pan_('z', x1 - e, x1, [(z0 + e, 4.4), (203.6, 3.4), (207., 8.6), (210.6, 8.8), (z1 - e, 9.6)], [Trou(207.2, 210.4, -1.2, 6.6, 1.5)], k=5)
    a, b, c, d = x1 - 5.6, x1 - e, z1 - 5., z1 - e; boite(m, a, b, -.5, 3.2, c, d, 'Taille', 'DCC598', .18, sans='y', col='Slate'); boite(m, a + .9, b, 3.2, 12.6, c + .5, d, mat, 'E2C08C', .2, sans='y', col='Slate'); boite(m, a + .5, b + .4, 12.6, 13.3, c + .1, d + .4, 'Taille', PIERRE, .14); m.grille('Lisse', (a - .02, .5, c + .8), Z * (d - c - 1.6), Y * 2., 1, 1, -X, teinte='4A3F3A')
    [poutre(m, p, q, .5, .6, 'Bois', '7A5A3C', .08, col='Wood') for p, q in (((x0 + .8, 6.4, 202.4), (106.4, .2, 205.4)), ((x1 - 1., 8.6, 212.), (110., .3, 209.4)))]; gravats(m, 104., 206.5, 4.4, 4., 9, 0, (.7, 1.8), 5); gravats(m, 113.6, 204., 3., 2.6, 6, 0, (.6, 1.5), 6)
    patine(m, 0, .55, mats=(mat,))


# ------------------------------------------------------------------ au catalogue (tailles en studs)
def muret(m, l=15., h=3.2, graine=0, bout=0.):
    """Muret de pierres sèches : il cache un joueur accroupi, on tire et on saute par-dessus. bout : longueur écroulée, à droite."""
    g = np.random.default_rng(graine); haut = lambda x: h if x < l / 2 - bout else h * max(.12, (l / 2 - x) / bout) ** .8
    for k, (a, b) in enumerate(((-1.6, 1.3), (1.3, h - .5))):
        x = -l / 2 - g.uniform(0, .35)
        while x < l / 2 - .5:
            d = min(l / 2 - x + g.uniform(0, .3), g.uniform(1.9, 3.3)); e = 1.05 - .12 * k + g.uniform(-.07, .1)
            if haut(x + d / 2) > b - .5: boite(m, x + .03, x + d - .03, a + .02, b - .02 + g.uniform(-.07, .05), -e, e + g.uniform(-.05, .08), 'Pierre', eclaircir('EAD7B0', g.uniform(.86, 1.08)), .2, sans='y')
            x += d
    x = -l / 2 - .1
    while x < l / 2 - bout * .8 - .5: d = min(l / 2 - bout * .8 - x + .2, g.uniform(1.5, 2.7)); boite(m, x + .03, x + d - .03, h - .52, h + g.uniform(-.1, .14), -1.12 + g.uniform(-.08, .08), 1.12 + g.uniform(-.08, .08), 'Taille', eclaircir('E2CDA2', g.uniform(.9, 1.06)), .16, sans='y'); x += d
    m.bloc(-l / 2, l / 2 - bout * .8, -1.6, h, -1., 1.)
    if bout: m.bloc(l / 2 - bout * .8, l / 2 - .4, -1.6, h * .42, -1., 1.); [pierre_tombee(m, l / 2 - bout * .5 + g.uniform(-1.6, 2.2), 0, sg * g.uniform(1.3, 2.4), g.uniform(.8, 1.6), g) for sg in (-1, 1, 1)]


def epave(m):
    """Le vieux biplan a fini le nez dans le pré : on s'abrite derrière son moteur ou sous ses ailes."""
    with m.repere((0, 2.75, 0), rx=13, rz=7, ech=1.75): avion(m); m.bloc(-1.1, 1.1, -1.1, 1.1, -5, 3.4, 'Metal'); m.bloc(-6.2, 6.2, -.75, -.59, .2, 2., 'Wood'); m.bloc(-6.8, 6.8, 1.9, 2.06, .2, 2., 'Wood'); m.bloc(-2.2, 2.2, -.1, .45, -5.4, -4.1, 'Wood')
    g = np.random.default_rng(4); [pierre_tombee(m, x, 0, z, t, g) for x, z, t in ((-2.6, 7.2, 1.1), (1.9, 7.6, 1.5), (.2, 8.4, .9))]


def gros_rocher(m, r, graine, aplat, *boules):
    """Rocher assez gros pour s'y cacher debout. boules : ses volumes (x, y, z, rayon), ajustés à la pierre à un stud près."""
    rocher(m, r, graine, aplat); m.col.clear(); [m.boule(*b, 'Rock') for b in boules]


def paille(m, graine=0):
    """Grosse botte de paille ronde, couchée."""
    r, l, g = 2.6, 2.1, np.random.default_rng(graine); a = np.linspace(0, 2 * pi, 23); d = r + g.uniform(-.07, .07, 23); d[-1] = d[0]; V = np.stack([np.stack([np.full(23, x), r - .15 + d * k * np.sin(a), d * k * np.cos(a)], 1) for x, k in ((-l, .93), (-l + .35, 1.), (0, 1.01), (l - .35, 1.), (l, .93))], 1); nappe(m, V, 'Terre', 'E9C766', uv=np.stack([V[..., 0] / 5, np.broadcast_to(a[:, None] * r / 5, V.shape[:2])], -1))
    for x, sg in ((-l, -1), (l, 1)):
        with m.repere((x, r - .15, 0), ry=90 * sg): rond(m, 0, 0, -.05, r * .93, .12, 'Terre', 'DDB755', 22, .05, axe='z'); [m.ajouter('Terre', [(k * cos(t), k * sin(t), .085) for t in np.linspace(0, 2 * pi, 19)[:-1] for k in (q, q + .2)], [Z] * 36, [w for i in range(18) for w in ((2 * i, 2 * i + 1, (2 * i + 3) % 36), (2 * i, (2 * i + 3) % 36, (2 * i + 2) % 36))], teinte='C79A41') for q in (.55, 1.15, 1.75)]
    m.bloc(-l, l, 0, r * 1.62, -r * .84, r * .84, 'Grass'); m.bloc(-l, l, r * 1.62, r * 1.88, -r * .42, r * .42, 'Grass')


def puits(m):
    """Puits de pierre sous son petit toit de tuiles."""
    r = 2.7; tourner(m, [(r + .25, -.6), (r + .25, .5), (r, .65), (r, 2.5)], 'Pierre', 'E6D2A8', 18, lisse=20); tourner(m, [(r, 2.45), (r + .3, 2.5), (r + .3, 2.95), (r + .15, 3.05), (r - .75, 3.05), (r - .8, 2.9), (r - .8, .4)], 'Taille', PIERRE, 18, lisse=25); tourner(m, [(r - .8, .9), (0, .9)], 'Lisse', '2F5C6B', 18); m.cylindre(0, 0, r + .15, 0, 3.05, 'Slate')
    for sg in (-1, 1): boite(m, *sorted((sg * (r - .45), sg * (r + .05))), 2.9, 8.2, -.27, .27, 'Bois', '8A603C', .07, col='Wood')
    tuyau(m, [(-r + .2, 6.4, 0), (r - .2, 6.4, 0)], .3, 'Bois', 'B9824F', 9); tuyau(m, [(.5, 6.4, .3), (.5, 4.4, .32)], .05, 'Lisse', 'E9D6AE', 4); tourner(m, [(.36, 3.6), (.5, 4.4), (.42, 4.4), (.3, 3.7), (0, 3.7)], 'Bois', '9A6B46', 10, c=(.5, .32), lisse=30); toit_2pans(m, -r - .3, r + .3, -1.9, 1.9, 8., 1.9, 'x', .5, .4); m.bloc(-r - .3, r + .3, 8., 9.2, -1.9, 1.9, 'Wood')


def olivier_place(m):
    """Vieil olivier dans son bac rond de pierre, où l'on s'assoit à l'ombre."""
    r = 3.7; tourner(m, [(r, -.5), (r, 1.35), (r + .3, 1.45), (r + .3, 1.9), (r - .1, 2.), (r - .9, 2.), (r - 1., 1.6)], 'Taille', 'E9D6AE', 22, lisse=25); tourner(m, [(r - .9, 1.66), (0, 1.8)], 'Terre', 'B08A5C', 20); m.cylindre(0, 0, r + .1, 0, 1.95, 'Slate')
    with m.repere((0, 1.7, 0)): olivier(m, 12.6, 3)


def poteau(m, L):
    """Poteau de direction : une planche taillée en flèche par lieu, (image, angle où elle pointe : 0 à l'est, 90 au nord)."""
    tourner(m, [(.34, -.4), (.34, .3), (.2, .5), (.17, 10.4), (.3, 10.6), (0, 11.)], 'Bois', '8A603C', 8, lisse=40); m.cylindre(0, 0, .25, 0, 10.6, 'Wood')
    for i, (nom, a) in enumerate(L):
        h = 1.25; l = h * PLAN[nom][5] / PLAN[nom][6]; y = 9. - i * 1.55
        with m.repere((0, y, 0), ry=a):
            prisme(m, [(-.7, -.12), (l + .3, -.12), (l + 1.2, h / 2), (l + .3, h + .12), (-.7, h + .12)], .16, .4, 'Bois', BOIS2, .05, dos=True); image(m, nom, .1, l + .1, 0, h, .42)
            with m.repere((l + .1, 0, .14), ry=180): image(m, nom, 0, l, 0, h)


CATALOGUE.update(
    EpaveAvion=epave, Muret=muret, Muret2=lambda m: muret(m, 11., 3.2, 5, 4.), GrosRocher1=lambda m: gros_rocher(m, 7., 11, .95, (1.87, -1.49, -1.09, 6.24), (.79, -.67, .69, 6.51), (.16, 1.84, .3, 4.54), (-3.39, 1.28, -.56, 3.81)),
    GrosRocher2=lambda m: gros_rocher(m, 5.6, 14, 1.05, (-1.36, -.72, -.2, 5.25), (-.15, .35, -.2, 5.18), (1.27, 4.12, 1.54, 2.51)),
    GrosRocher3=lambda m: gros_rocher(m, 8.6, 17, .78, (3.03, 1.97, 3.02, 4.17), (-.65, -.52, 1.79, 6.91), (-4.27, 1.09, -3.16, 4.21), (1.58, -1.91, -1.49, 7.38)),
    Paille=paille, Puits=puits, OlivierPlace=olivier_place, PoteauNord=lambda m: poteau(m, (('dir_fort', 90), ('dir_phare', 0), ('dir_moulin', 180))), PoteauNord2=lambda m: poteau(m, (('dir_fort', 90), ('dir_moulin', 0), ('dir_phare', 180))), PoteauPlage=lambda m: poteau(m, (('dir_plage', 0), ('dir_fort', 180))))


def campagne(s):
    """Ce que chaque moitié de la campagne a de bâti."""
    r = []; s = malte(s)
    for nom, f in (('Village', village_place), ('Aqueduc', aqueduc), ('Ferme', ferme)): m = Modele(nom + s['nom']); f(m, s); r.append(m)
    return r
