"""Les 3 armes du Médecin."""
from brigade_base import *

VERT, CREME = lambda: P('2E8B57'), lambda: P('F3EAD6')


def croix(x, y, z, t, mat, s=1, e=.03):
    """Croix de secours en relief sur un flanc."""
    boite((x, y, z), (e, t, t * .34), mat, .008); boite((x, y, z), (e + .008, t * .34, t), mat, .008)


@arme('Sirop', viseur=1.46, bouche=(0, 3.28, .8), position=(.85, -1.4, -1.85), gauche=devant(1.42, .06), recharge='sirop',
      pivots={'Chargeur': (.2, .4, 1.04), 'Culasse': (-.42, .66, .9)})
def sirop():  # siphon d'eau de Seltz couché, flacon de grenadine vissé dessus, poire en caoutchouc, béquille en guise de crosse
    V, CH, C, R, W, K = matiere('maille', '2E9DB3'), ACIER(), CREME(), P('9E2433'), B('D29A5B'), NOIR(); z = .8
    # siphon : verre tressé, culot et épaule chromés
    tour([(-.76, 0), (-.74, .17), (-.66, .27), (-.52, .33), (-.4, .345), (.78, .345), (.94, .32), (1.06, .25), (1.14, .2), (1.14, 0)], V, (0, 0, z), 'Y', 32, rond=0, lisse=60)
    tour([(-.8, 0), (-.79, .16), (-.7, .27), (-.6, .31), (-.52, .32), (-.52, 0)], CH, (0, 0, z), 'Y', 32, rond=.012)
    for y, e in ((-.44, .07), (.84, .06)): bague(y - e, y + e, .3, .385, CH, z=z, n=32, rond=.018)
    # tête chromée, levier, canon émaillé et bec
    tour([(1.06, .2), (1.1, .29), (1.3, .29), (1.36, .22), (1.46, .2), (1.52, .255), (1.7, .255), (1.76, .2), (1.86, .175), (1.86, 0)], CH, (0, 0, z), 'Y', 28, rond=.014)
    boyau([(1.6, 1.0, .12, .13), (1.5, 1.14, .09, .15), (1.22, 1.2, .06, .19), (.98, 1.21, .05, .24)], CH, n=14, arrondi=.012)
    tour([(1.82, .165), (2.94, .15)], C, (0, 0, z), 'Y', 24, rond=0)
    for y in (2.04, 2.2): bague(y - .04, y + .04, .14, .188, R, z=z)
    tour([(2.86, .16), (2.9, .205), (3.02, .205), (3.06, .17), (3.14, .17), (3.18, .215), (3.28, .215), (3.32, .18), (3.32, .11), (3.0, .1), (3.0, 0)], CH, (0, 0, z), 'Y', 24)
    # cuillère à sirop en guise de guidon, cran de mire
    cable([(0, 2.28, .99), (0, 2.6, 1.0), (0, 2.92, 1.04), (0, 2.97, 1.16), (0, 2.96, 1.29)], .034, LAITON(), 4); bague(2.25, 2.33, .14, .2, LAITON(), z=z); tore((0, 2.96, 1.46), .16, .025, LAITON(), 'Y', 32, 8)
    boite((0, -.44, 1.2), (.22, .16, .08), K, .02); cotes(lambda s: boite((s * .092, -.44, 1.28), (.036, .1, .14), K, .012))
    # socle du flacon, penché à droite pour laisser passer la visée
    T = Matrix.Translation((.2, .4, 1.04)) @ Matrix.Rotation(radians(70), 4, 'Y')
    deplacer([tour([(-.26, .19), (.0, .19), (.03, .215), (.13, .215), (.15, .19), (.15, .15), (-.04, .145), (-.04, 0)], CH, (0, 0, 0), 'Z', 24), tour([(-.038, 0), (-.038, .142), (-.02, .142), (-.02, 0)], FOND(), (0, 0, 0), 'Z', 20, rond=0)], T)
    with piece('Chargeur'):  # flacon la tête en bas
        def flacon():
            tour([(-.01, 0), (-.01, .12), (.2, .12), (.22, .135), (.3, .135), (.3, 0)], K, (0, 0, 0), 'Z', 16)
            tour([(.28, 0), (.28, .1), (.36, .1), (.44, .15), (.54, .24), (.62, .262), (1.16, .262), (1.23, .235), (1.25, .16), (1.22, .1), (1.22, 0)], CRISTAL('C4263A'), (0, 0, 0), 'Z', 26, rond=0, lisse=60)
            bague(.68, 1.08, .25, .272, C, axe='Z', c=(0, 0, 0), n=26, rond=.004); [bague(h - .012, h + .012, .26, .277, R, axe='Z', c=(0, 0, 0), n=26, rond=0) for h in (.72, 1.04)]
            for a in (200, 20):  # goutte de sirop sur l'étiquette
                q = nouvelles(lambda: (boule((0, 0, .85), .068, R, (1, .3, 1), 12), tour([(.88, .055), (.99, 0)], R, (0, 0, 0), 'Z', 10, rond=0, lisse=70))); q[1].data.transform(Matrix.Diagonal((1, .3, 1, 1))); deplacer(q, Matrix.Rotation(radians(a), 4, 'Z') @ Matrix.Translation((0, -.274, 0)))
        deplacer(nouvelles(flacon), T @ Matrix.Diagonal((.86, .86, .8, 1)))
    # robinet d'armement
    boite((-.34, .5, .9), (.05, .72, .13), K, .02)
    with piece('Culasse'): axe_x(-.5, -.34, .045, CH, .66, .9, 12); boule((-.53, .66, .9), .088, R, seg=14)
    # poire en caoutchouc : poignée avant
    axe_z(.4, .62, .12, CH, 0, 1.42, 18); loft([(.44, 1.42, .2, .2), (.34, 1.42, .27, .26), (.1, 1.42, .33, .31), (-.16, 1.42, .34, .32), (-.38, 1.41, .26, .25), (-.47, 1.41, .12, .12)], G('9E2433'), 'Z', expo=2)
    # béquille : deux montants de hêtre, traverse, coussin
    cyl(-1.0, -.74, .12, CH, z=z, n=18); [cable([(0, -.86, z + .02 * s), (0, -1.16, z + .1 * s + .03), (0, -1.5, h * .6 + .32), (0, -2.0, h)], .058, W, 5) for s, h in ((1, 1.08), (-1, .34))]
    tige((0, -1.5, 1.0), (0, -1.54, .5), .05, W, 10); boyau([(-1.86, 1.27, .16, .2), (-2.02, 1.1, .2, .26), (-2.07, .72, .21, .27), (-2.02, .32, .2, .26), (-1.86, .15, .16, .2)], R, expo=2.2)
    poignee_pistolet(K, CH, R, garde_z=.44, plaquettes=C)


@arme('PiqureDeRappel', viseur=1.24, bouche=(0, 3.32, .94), position=(.82, -1.25, -1.75), gauche=sous(1.72, .5), droite=CROSSE, recharge='pompe',
      pivots={'Pompe': (0, 1.7, .64), 'Cartouche': (0, .5, .3)}, cachees=('Cartouche',))
def piqure():  # Ithaca 37 : acier bleu, pompe rainurée, cartouches-seringues
    T, S, W = M('5C86AC'), NOIR(), NOYER(); z = .94
    canon(.86, 3.34, .14, .09, T, z=z, bagues=[(1.02, .16, .18), (3.2, .1, .165)], n=26)
    cyl(.86, 2.72, .118, S, z=.64, n=22); tour([(2.68, .13), (2.72, .155), (2.84, .155), (2.88, .1), (2.9, 0)], ACIER(), (0, 0, .64), 'Y', 12)
    # collier avant et guidon à bille
    bague(2.48, 2.62, .12, .18, S, z=z); bague(2.488, 2.612, .1, .16, S, z=.64); boite((0, 2.55, .79), (.12, .11, .12), S, .02)
    profil([(3.02, z + .12), (3.22, z + .12), (3.16, z + .22), (3.08, z + .22)], .07, S, chanfrein=.012); boule((0, 3.12, 1.206), .034, LAITON(), seg=12)
    # bande ventilée sur le canon
    boite((0, 1.95, z + .17), (.1, 2.0, .035), S, .01); rangee(8, lambda i: boite((0, 1.08 + i * .25, z + .145), (.07, .06, .05), S, .008))
    # boîtier
    b = profil([(-.52, .62), (-.3, .46), (.98, .46), (1.04, .54), (1.04, 1.0), (.94, 1.1), (-.3, 1.1), (-.52, .98)], .4, T, chanfrein=.1, rond=.025)
    boite((0, .52, .455), (.23, .62, .025), FOND(), .008)
    for s in (-1, 1):
        axe_x(s * .19, s * .222, .17, CREME(), .5, .78, 24); croix(s * .228, .5, .78, .21, VERT(), e=.02)
        for y in (-.18, .9): vis((s * .2, y, .62), .05, ACIER(), 'X', s)
        profil([(-.2, .98), (.86, .98), (.86, 1.02), (-.2, 1.02)], .02, S, x=s * .2, chanfrein=.004)
    boite((0, -.12, 1.11), (.13, .34, .04), S, .012); hausse(-.2, 1.1, S, .07, .16)
    with piece('Pompe'):
        q = [(1.28, .13), (1.3, .2)]
        for i in range(8): y = 1.36 + i * .1; q += [(y, .2), (y + .02, .242), (y + .06, .242), (y + .08, .2)]
        tour(q + [(2.18, .2), (2.2, .13)], W, (0, 0, .64), 'Y', 24, rond=0)
        for s in (-1, 1): boite((s * .15, 1.05, .7), (.035, .62, .07), ACIER(), .01)
    crosse_fusil(W, G(), .74); pontet(S, ACIER(), .04, .56, .46, .0, fusil=True)
    # cartouchière sur la crosse : quatre seringues vertes
    for i in range(4):
        y = -1.28 - i * .16; axe_z(.26, .54, .062, matiere('lueur', '63F28B', 1), -.215, y, 12); axe_z(.52, .6, .066, LAITON(), -.215, y, 12)
    boite((-.2, -1.52, .4), (.1, .74, .12), CUIR(), .03)
    with piece('Cartouche'):  # cartouche tenue par la main gauche
        tour([(.0, 0), (.0, .092), (.05, .092), (.05, .08), (.16, .08)], LAITON(), (0, .28, .3), 'Y', 16); tour([(.15, .078), (.42, .078), (.46, .05), (.46, 0)], matiere('lueur', '63F28B', 1), (0, .28, .3), 'Y', 16)


# ------------------------------------------------------------------ Grigri
def galet(contour, e, mat, c=(0, 0, 0), pli=0, etages=3, **k):
    """Forme bombée des deux côtés, dans le plan droite/haut : contour [(x, z), ...] autour de (0, 0). pli = creux le long de l'axe du haut."""
    bm = bmesh.new(); n = len(contour); h = lambda x: e * (1 - pli * max(0, 1 - abs(x) / .06))
    bord = [bm.verts.new((x, 0, z)) for x, z in contour]
    for s in (-1, 1):
        prec = bord
        for j in range(1, etages):
            a = j / etages * pi / 2; an = [bm.verts.new((x * cos(a), s * h(x * cos(a)) * sin(a), z * cos(a))) for x, z in contour]
            for i in range(n): bm.faces.new((prec[i], prec[(i + 1) % n], an[(i + 1) % n], an[i]))
            prec = an
        o = bm.verts.new((0, s * h(0), 0))
        for i in range(n): bm.faces.new((prec[i], prec[(i + 1) % n], o))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.translate(bm, verts=bm.verts, vec=c)
    me = bpy.data.meshes.new('galet'); bm.to_mesh(me); bm.free(); return atelier._poser(me, mat, **{'lisse': 70, **k})


def plume(L, W, mat, bout, crans=(.36, .6), e=.016):
    """Plume le long de X, à plat face au joueur ; une barbe échancrée, la pointe d'une autre couleur."""
    U = sorted([0, .06, .16, .28, .46, .54, .72, .8, .88, .95, 1, *crans, *[a + .035 for a in crans]]); W_ = lambda u: W * (.16 + .84 * sin(pi * min(u / .72, 1) / 2) ** .8) * (1 - max(0, (u - .72) / .28) ** 1.7)
    def morceau(l, m):
        bm = bmesh.new(); an = []
        for u in l:
            w = max(W_(u), .004); bas = w * (.5 if u in crans else 1); y = .1 * L * u * u; z = -.06 * sin(pi * u)
            an.append([bm.verts.new(p) for p in ((u * L, y, z + w), (u * L, y - e, z), (u * L, y, z - bas), (u * L, y + e, z))])
        for A, C in zip(an, an[1:]):
            for i in range(4): bm.faces.new((A[i], A[(i + 1) % 4], C[(i + 1) % 4], C[i]))
        bm.faces.new(an[0]); bm.faces.new(an[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new('plume'); bm.to_mesh(me); bm.free(); atelier._poser(me, m, lisse=30)
    k = U.index(.72); morceau(U[:k + 1], mat); morceau(U[k:], bout)
    cable([(-.06, 0, 0), (.3 * L, .009 * L, -.05), (.7 * L, .049 * L, -.052), (.9 * L, .081 * L, -.022)], e + .006, CREME(), 3, rayons=(1, .95, .8, .5), n=1)


def le_long(pts, n=240):
    """Chemin adouci qui passe par des points : rend f(longueur) -> (point, direction), et la longueur totale."""
    S_ = [Vector(p) for p in pts]; q = []
    for i in range(len(S_) - 1):
        a, b, c, d = S_[max(i - 1, 0)], S_[i], S_[i + 1], S_[min(i + 2, len(S_) - 1)]
        for j in range(n // len(S_)): t = j / (n // len(S_)); q.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    q.append(S_[-1]); s = [0]
    for a, b in zip(q, q[1:]): s.append(s[-1] + (b - a).length)

    def f(x):
        i = max(min(next((k for k, v in enumerate(s) if v >= x), len(s) - 1), len(s) - 1), 1); u = min(max((x - s[i - 1]) / max(s[i] - s[i - 1], 1e-9), 0), 1)
        return q[i - 1].lerp(q[i], u), (q[min(i + 3, len(q) - 1)] - q[max(i - 4, 0)]).normalized()
    return f, s[-1]


@arme('Grigri', viseur=.9, bouche=(-.35, .04, 1.37), position=(.9, -1.2, -2.1), tenue=(-8, 5, 0), droite={'c': [0, 0, 0], 'axe': [0, 0, 1], 'bras': [.35, -.8, -.45], 'genre': 'poing'}, recharge='sort',
      pivots={'Bille': (-.35, .04, 1.37), 'Collier': (0, 0, 0), 'Plumes': (.1, .02, .95), 'Fiole1': (0, 0, 0), 'Fiole2': (0, 0, 0), 'Fiole3': (0, 0, 0)}, sansVisee=True)
def grigri():  # les porte-bonheur de la grand-mère sur un bâton : une patte de corbeau qui serre une bille de verre, coccinelle, œil bleu, plumes et trois fioles
    W, L, K, F, E_ = B('9A6236'), LAITON(), NOIR(), BLEUI(), P('F6ECD8'); RG = P('D0212F'); O, R0 = Vector((-.35, .04, 1.37)), .155
    # bâton de noisetier, poignée de cuir, bouts de laiton
    boyau([(0, -.9, .2, .2), (.012, -.74, .24, .24), (0, -.5, .2, .2), (0, 0, .2, .2), (0, .5, .21, .21), (0, .78, .23, .23)], W, n=14, expo=2, sub=3)
    axe_z(-.45, .43, .118, CUIR('6B3A22'), 0, 0, 16)
    for i in range(6):
        for s in (-1, 1): deplacer([tore((0, 0, 0), .119 + .002 * s, .017, CUIR('A5673A'), 'Z', 14, 6)], Matrix.Translation((0, 0, -.37 + i * .15)) @ Matrix.Rotation(radians(24 * s), 4, 'Y'))
    for z in (-.46, .455): bague(z - .035, z + .035, .1, .152, L, axe='Z', n=18)
    tour([(-1.0, 0), (-.985, .06), (-.94, .1), (-.87, .125), (-.8, .13), (-.78, .115), (-.78, 0)], L, (0, 0, 0), 'Z', 16, rond=.008); tore((0, 0, -1.03), .05, .017, L, 'Y', 14, 6); tore((-.185, 0, .455), .042, .015, L, 'Y', 14, 6)
    # tissu vert noué autour du poignet, lien de chanvre, médaille de secours du côté du joueur
    TV, TC = matiere('tissu', '3FA45C'), matiere('tissu', '66C27A')
    boyau([(0, .48, .25, .25), (0, .8, .27, .27), (-.004, .98, .25, .25), (-.018, 1.06, .2, .2)], matiere('tissu', '2E8449'), n=16, expo=2, sub=2, arrondi=.02)
    for x, z, a, b, r, m in ((0, .56, -10, 4, .15, TV), (0, .655, 9, -5, .16, TC), (0, .75, -12, 6, .158, TV), (0, .84, 12, 5, .163, TC), (-.004, .925, -16, -6, .152, TV), (-.016, 1.01, -8, 5, .142, TC)):
        deplacer([bague(-.062, .062, .09, r, m, axe='Z', n=20, rond=.016)], Matrix.Translation((x, 0, z)) @ Matrix.Rotation(radians(a), 4, 'Y') @ Matrix.Rotation(radians(b), 4, 'X'))
    for i in range(2): deplacer([tore((0, 0, 0), .152, .019, CUIR('C9A878'), 'Z', 18, 6)], Matrix.Translation((0, 0, .495 + i * .034)) @ Matrix.Rotation(radians(3 - 6 * i), 4, 'X'))
    tour([(-.225, 0), (-.22, .085), (-.21, .1), (-.15, .1), (-.15, 0)], E_, (0, 0, .7), 'Y', 20, rond=0); bague(-.228, -.15, .096, .118, L, c=(0, 0, .7), n=20, rond=.005); [boite((0, -.223, .7), t, VERT(), .006) for t in ((.12, .02, .04), (.04, .024, .12))]
    # patte de corbeau : tarse, paume, quatre doigts annelés et leurs griffes
    PT, GR = matiere('cuir', '39424F'), P('F0DEB4'); base = Vector((-.055, .02, 1.225)); d0 = (base - O).normalized()
    g, D = le_long([(0, 0, .94), (-.004, .005, 1.05), (-.03, .014, 1.15), (-.075, .02, 1.235)]); cable([g(D * i / 9)[0] for i in range(10)], .092, PT, 3, rayons=[1.02 + .07 * (i % 2) for i in range(10)], n=3); boule(base + Vector((-.012, 0, .02)), .118, PT, (1.05, 1.05, .95), 16)
    e1 = (Vector((0, -1, 0)) - d0 * d0.dot(Vector((0, -1, 0)))).normalized(); e2 = d0.cross(e1); e2 = e2 if e2.x > 0 else -e2
    def doigt(cap, ouverture, r, sort, ecart=.052):  # part de la paume, contourne la bille du côté « cap », puis la griffe s'en écarte
        u = (e1 * cap[0] + e2 * cap[1]).normalized(); q = lambda a, k: O + (d0 * cos(radians(a)) + u * sin(radians(a))) * k; n = 15
        P_ = [q(8 + (ouverture - 8) * i / 6, R0 + ecart + (.05 if i == 0 else .022 * (i in (2, 4)))) for i in range(7)]; g, D = le_long(P_); X = [g(D * i / n)[0] for i in range(n + 1)]
        cable(X, r, PT, 2, rayons=[(1.1 - .32 * i / n) * (1.09 if i % 3 == 1 else .95) for i in range(n + 1)], n=3)
        a, t = g(D * .97); b = a + t * .06; k = (a - O).normalized(); boule(a, r * .86, PT, seg=12)
        cable([a - t * .02, a + t * .07 + k * sort * .5, a + t * .15 + k * sort * .62, a + t * .235 + k * sort * .1], r * .74, GR, 4, rayons=(1, .92, .6, .05), n=3)
    for q in (((.12, 1), 128, .062, .05), ((.92, .42), 118, .06, .05), ((-.9, .5), 122, .06, .05), ((.2, -1), 100, .064, .05)): doigt(*q)
    # la bille : du verre vert qui brille, plein de bulles ; elle tourne quand le sort part
    with piece('Bille'):
        boule(O, R0, LUEUR('17B657', 1), seg=24)
        for i in range(13):  # bulles prises dans le verre
            h, a = 1 - (2 * i + 1) / 13, 2.4 * i; w = (1 - h * h) ** .5; boule(O + Vector((w * cos(a), w * sin(a), h)) * R0 * .985, (.034, .02, .027, .016)[i % 4], LUEUR('D8FFA8', 2), seg=10)
    # coccinelle posée sur le doigt du haut
    KN = P('15171E')
    def coccinelle():
        boule((0, 0, 0), .06, RG, (1, .8, 1.15), 14); boule((0, -.004, .066), .034, KN, (1.1, .8, .8), 10); tige((0, -.047, -.065), (0, -.049, .05), .005, KN, 5)
        for s in (-1, 1):
            for x, y, z, r in ((.028, -.042, .025, .0135), (.032, -.039, -.025, .0125)): boule((s * x, y, z), r, KN, (1, .5, 1), 8)
            boule((s * .015, -.024, .084), .0075, E_, seg=6)
    deplacer(nouvelles(coccinelle), Matrix.Translation((.02, -.085, 1.345)) @ Matrix.Rotation(radians(6), 4, 'Y'))
    # plumes : deux rouges, une de corbeau
    with piece('Plumes'):
        for i, (a, l, c1, c2) in enumerate(((4, .56, '2A3550', '141A2A'), (30, .7, 'E0333A', '7A1420'), (57, .62, 'C4242F', '5E0F1A'))):
            deplacer(nouvelles(lambda: plume(l, .092, matiere('tissu', c1), matiere('tissu', c2))), Matrix.Translation((.15, .06 - i * .05, .96)) @ Matrix.Rotation(radians(a), 4, 'Y') @ Matrix.Rotation(radians(-12 + 10 * i), 4, 'X'))
        boule((.15, .01, .955), .052, TC, (1, 1.35, 1.1), 10)
    # collier : une cordelette attachée aux deux bouts du bâton ; perles, œil bleu, fioles, corne de corail
    g, D = le_long([(-.22, 0, .44), (-.42, 0, .43), (-.62, 0, .33), (-.77, 0, .12), (-.83, 0, -.16), (-.8, 0, -.46), (-.68, 0, -.76), (-.46, 0, -1.0), (-.22, 0, -1.12), (-.02, 0, -1.07)])
    oriente = lambda s: Matrix.Translation(g(s)[0]) @ Vector((0, 0, 1)).rotation_difference(-g(s)[1]).to_matrix().to_4x4()
    fioles = [.74, 1.06, 1.38]  # place de chaque fiole le long du collier (milieu)
    with piece('Collier'):
        cable([g(D * i / 14)[0] for i in range(15)], .016, CUIR('C9A878'), 3, n=1)
        for s, r, m in ((.07, .044, E_), (.15, .036, VERT()), (.225, .044, E_), (.55, .036, RG), (.9, .04, L), (1.22, .04, L), (1.565, .036, RG), (1.64, .044, E_), (1.72, .036, VERT()), (1.8, .044, E_), (1.95, .044, E_), (2.03, .036, VERT()), (2.11, .044, E_), (2.2, .036, RG), (2.28, .044, E_), (2.36, .036, VERT())):
            if s < D - .06: boule(g(s)[0], r, m, (1, 1, .92), 10)
        o = g(.37)[0]; tour([(-.03, 0), (-.026, .075), (-.012, .09), (.012, .09), (.026, .075), (.03, 0)], P('1F4FB8'), o, 'Y', 20, rond=0)  # œil bleu, sur ses deux faces
        for r, m, e in ((.06, E_, .035), (.042, P('63B8E8'), .039), (.021, K, .043)): tour([(-e, 0), (-e + .004, r), (e - .004, r), (e, 0)], m, o, 'Y', 16, rond=0)
        for s in fioles:  # verre vide ; le remède est une pièce à part, qu'on allume ou qu'on éteint
            deplacer(nouvelles(lambda: (tour([(-.13, 0), (-.128, .05), (-.112, .082), (-.07, .102), (-.01, .102), (.036, .078), (.058, .048), (.094, .046), (.097, .057), (.112, .057), (.114, 0)], CRISTAL('5C8F80'), (0, 0, 0), 'Z', 14, rond=0, lisse=60),
                                        tour([(.106, 0), (.106, .04), (.15, .046), (.152, 0)], B('C79A62'), (0, 0, 0), 'Z', 10, rond=0), bague(.05, .066, .04, .058, L, axe='Z', c=(0, 0, 0), n=12, rond=0))), oriente(s))
        s = 1.875; o = g(s)[0]; cable([o, o + Vector((-.012, 0, -.09)), o + Vector((.02, 0, -.19)), o + Vector((.075, 0, -.255))], .042, P('E0402E'), 4, rayons=(1, 1.05, .62, .12), n=2); bague(-.012, .03, .02, .05, L, axe='Z', c=o + Vector((-.002, 0, -.035)), n=12, rond=0)
    for i, s in enumerate(fioles):
        with piece(f'Fiole{i + 1}'): deplacer([tour([(-.137, 0), (-.134, .054), (-.115, .088), (-.071, .109), (-.012, .109), (.01, .1), (.012, 0)], LUEUR('4CF08A', 2), (0, 0, 0), 'Z', 14, rond=0, lisse=60)], oriente(s))
