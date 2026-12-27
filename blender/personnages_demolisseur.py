"""Le Démolisseur, « Pétard » : un artificier un peu brûlé. Cheveux roux dressés aux pointes roussies, grand sourire, lunettes sur le front, gilet matelassé, bombes rondes à la ceinture, fagot de fusées dans le dos."""
from personnages_corps import *

COMMUN = {'suie': '2B2A31', 'toile': '565B6B', 'toile_noire': '3A3E4B', 'orange': 'F0852B', 'poil': 'D9542A', 'laiton': 'DDA23A', 'cuir': '6B4530', 'botte': '4A3A35', 'bout': '2F2C33', 'lacet': 'F0852B', 'piqure': 'F2B27A', 'gomme': 'C9702A', 'bombe': '2C2F3A', 'meche': 'EAD9B0', 'creme': 'F5EBD5', 'verre': 'FFB13B', 'osier': 'A9713F'}
PALETTES = {
    'Bleus': {**COMMUN, 'equipe': '2B63CF', 'equipe_noire': '1B3E85'},
    'Rouges': {**COMMUN, 'equipe': 'C92D34', 'equipe_noire': '7E1822'},
}

SOURIRE = (.262, -.205, -.350, -.120)
T_ = Tete(centre=(0, 1.58, -.03), e=1.08, large=1.02, machoire=1.10, menton=.98, nez=(1.15, .72, 1.05), oeil=(.186, .070, .140), ouvert=(.070, -.070), colere=.10, sourire=SOURIRE, levres=.9, cou=.33, joues=1.25, arcade=1.0, oreille=1.15)
TORSE = fuseau([(-1.12, 0, 0, .62, .42, .44, 2.3), (-.92, 0, 0, .80, .52, .50, 2.3), (-.60, 0, 0, .80, .55, .47, 2.3), (-.25, 0, 0, .82, .55, .46, 2.4), (.12, 0, 0, .86, .53, .48, 2.4), (.44, 0, 0, .90, .51, .50, 2.5), (.70, 0, .02, .82, .44, .47, 2.5), (.88, 0, .03, .62, .37, .41, 2.3), (1.04, 0, .04, .40, .31, .34, 2.1)], .06)
MANCHE = tube([(.98, .75, 0), (1.21, .61, 0), (1.37, .38, 0), (1.42, .05, 0), (1.44, -.20, 0), (1.465, -.42, 0)], (.30, .355, .355, .325, .330, .300))
JAMBE = tube([(.38, -.98, 0), (.45, -1.36, 0), (.495, -1.83, -.02), (.50, -2.06, 0), (.50, -2.28, .01)], (.44, .425, .375, .405, .40))
GENOU = polygone([(.28, -1.58), (.73, -1.58), (.75, -2.02), (.27, -2.02)], .07, 'xy', -1)
FUSEES = ((-42, 1.32, .115), (-23, 1.74, .130), (0, 1.36, .125), (23, 1.82, .130), (42, 1.26, .115))   # angle, longueur, grosseur
FAGOT = np.array([0, -.20, .72])
VERRES = np.array([.176, .432, -.425]), unite((.17, .62, -1))


def _calotte():
    """Les cheveux courts, sans les mèches : ligne d'implantation selon l'angle autour de la tête."""
    A, B = np.array([0, .5, .8, 1.05, 1.25, 1.5, 1.8, 2.2, 3.2]), np.array([.35, .31, .16, -.06, -.12, .16, .08, -.14, -.20]); nu = T_.nue
    def f(q): a = np.arctan2(np.abs(q[:, 0]), -q[:, 2]); m = q[:, 1] - np.interp(a, A, B); return nu(q) + .028 - .080 * pas(m, -.012, .09) - .012 * (np.abs(np.sin(a * 14 + 3 * np.sin(q[:, 1] * 8))) - .5)
    return Forme(f)


def _cheveux():
    """Une explosion de mèches rousses, soufflées vers le haut."""
    meches = []
    for a, h, l, r in ((0, 60, .40, .15), (-28, 55, .46, .15), (30, 57, .44, .15), (-62, 45, .48, .15), (64, 47, .46, .15), (-98, 32, .42, .14), (100, 34, .43, .14), (180, 62, .46, .17), (-135, 40, .46, .16), (137, 38, .45, .16), (-168, 18, .36, .14), (165, 16, .36, .14), (90, 78, .52, .17), (-80, 80, .50, .17)):
        a, h = np.radians(a), np.radians(h); d = np.array([np.sin(a) * np.cos(h), np.sin(h), -np.cos(a) * np.cos(h)]); o = np.array([0, .24, .06]) + d * (.40, .24, .40); t = unite(np.cross(d, (0, 1, .3))) * .05; v = unite(d + (0, .55, .10)); meches.append(tube([o - d * .10, o + d * l * .38 + t, o + (d + v) * .5 * l * .80 - t * .4, o + v * l * 1.12], (r, r * .92, r * .55, .012), 5))
    return T_.poser(_calotte().fondu(reunir(.035, *meches), .06))


def _lunettes():
    """Grosses lunettes de laiton relevées sur le front, et leur élastique."""
    c, a = VERRES; monture = revolution([(-.13, .165), (-.05, .186), (.055, .182), (.075, .160)], c, a, .012).creuse(rond(c + a * .085, a, .132, .05, .01), .010); pont = tube([(-.06, .440, -.485), (0, .448, -.497), (.06, .440, -.485)], .042, 4); verre = oeuf(c + a * .018, (.148, .148, .056), axes(a)); elastique = _calotte().grossi(.040).taille(champ(lambda q: np.abs(q[:, 1] - .235 + .30 * q[:, 2]) - .058), .015)
    return T_.poser(monture.double().fondu(pont, .02)), T_.poser(verre), T_.poser(elastique)


def _fusee(a, l, r):
    """Une fusée d'artifice : corps de carton, collerette, ogive."""
    d = unite((np.sin(np.radians(a)), np.cos(np.radians(a)), .10)); return FAGOT, d, revolution([(.10, r * .9), (.12, r), (l - .34, r), (l - .33, r * 1.24), (l - .29, r * 1.24), (l - .20, r * .95), (l, .02)], FAGOT, d, .008)


def pieces():
    axe = lambda y: (float(np.interp(y, (-2.3, -1.83, -1.3, -.98), (.50, .495, .45, .38))), 0)
    jambe = plisser(JAMBE.taille(champ(lambda P: -2.24 - P[:, 1]), .07), axe, [([(-150, -2.02), (-90, -2.09), (-20, -2.04), (40, -2.07)], .038), ([(60, -2.00), (120, -2.07), (190, -2.02)], .038), ([(115, -1.70), (180, -1.79), (245, -1.72)], .042), ([(-75, -1.10), (-25, -1.24), (30, -1.34)], .036), ([(-60, -1.32), (-15, -1.45), (45, -1.50)], .030), ([(70, -1.12), (120, -1.22), (170, -1.20)], .034)])
    manche = plisser(MANCHE, lambda y: (float(np.interp(y, (-.3, .06, .40, .62), (1.45, 1.42, 1.37, 1.21))), 0), [([(-150, .20), (-80, .10), (-10, .16)], .036), ([(20, .22), (90, .13), (160, .20)], .036), ([(-120, .42), (-60, .33), (0, .36)], .030), ([(60, .44), (130, .36), (190, .40)], .030), ([(-130, -.02), (-60, -.09), (20, -.04)], .028)])
    combi = reunir(.14, TORSE, lever(manche.taille(champ(lambda P: -.24 - P[:, 1]), .03)).double(), jambe.double(.03)); revers = lever(bande(MANCHE, -.215, .080, .046, .04)); bras = lever(tube([(1.43, -.10, 0), (1.455, -.36, 0), (1.47, -.64, 0)], (.26, .25, .20)))
    bourre = lambda P: .105 + .034 * np.sqrt(np.sin((P[:, 1] + .60) * pi / .27) ** 2 + .02) - .03 * pas(P[:, 1], .70, 1.0); plein = TORSE.grossi(bourre); gilet = plein.taille(champ(lambda P: np.maximum(P[:, 1] - 1.02, -.60 - P[:, 1])), .05).creuse(lever(MANCHE.grossi(.045)).double(), .05).creuse(polygone([(-.20, 1.4), (.20, 1.4), (.030, .52), (.030, -1.), (-.030, -1.), (-.030, .52)], .015, 'xy', -1), .035)
    col = fuseau([(.84, 0, .04, .50, .40, .42, 2.1), (.98, 0, .05, .47, .40, .43, 2.1), (1.13, 0, .07, .48, .42, .46, 2.1)], .035); col = col.creuse(col.grossi(-.085) & champ(lambda P: .86 - P[:, 1]), .03).creuse(polygone([(-.13, .5), (.13, .5), (.24, 1.6), (-.24, 1.6)], .02, 'xy', -1), .03)
    pattes = [Poche(plein, (0, y, 0), (0, 0, -1), (.125, .050, .035), droit=.8, n=(6, 3)) for y in (.30, .03, -.24)]; poche = Poche(gilet, (.44, -.27, 0), (.25, 0, -1), (.190, .165, .060), droit=.6)
    ceinture = bande(TORSE, -.745, .080, .085, .030); boucle = boite((0, -.745, -.625), (.120, .100, .036), .025).creuse(boite((0, -.745, -.665), (.075, .056, .03), .012), .01); q, n = sur_axe(TORSE, (0, 0), 50, -.80); cb = q + n * .235 - (0, .10, 0); bombe = boule(cb, .185).fondu(rond(cb + (0, .185, 0), (0, 1, 0), .062, .032, .012), .015); meche = tube([cb + (0, .19, 0), cb + (.01, .27, 0), cb + (.055, .325, -.02), cb + (.10, .30, -.03)], .020, 5)
    corps, sens = [], []
    for a, l, r in FUSEES: o, d, f = _fusee(a, l, r); corps.append(f); sens.append((d, l, r))
    panier = fuseau([(-.42, 0, .74, .27, .18, .19, 2.3), (-.36, 0, .74, .33, .22, .23, 2.3), (.16, 0, .74, .42, .24, .25, 2.4)], .02); panier = panier.creuse(panier.grossi(-.045) & champ(lambda P: -.2 - P[:, 1]), .015); cercles = panier.grossi(.022).taille(champ(lambda P: np.minimum(np.abs(P[:, 1] - .125), np.abs(P[:, 1] + .30)) - .040), .015) - panier.grossi(-.03)
    bretelles = panneau(gilet, polygone([(.31, 1.4), (.45, 1.4), (.55, .40), (1.20, -.06), (1.20, -.22), (.42, .32)], .02).double(), .030, .02); monture, verre, elastique = _lunettes(); cuir_, semelle = botte((-2.18, .385), 1.04, 1.0, 1.1, bourrelet=.040); q, n = poser_sur(gilet, (.33, .12, 0), (.12, 0, -1)); insigne = rond(q, n, .135, .030, .016)
    return [
        Piece('peau', T_.forme, peindre_visage(T_, 'E9AE88', 'CF5F47', 'C4604F', '4A2A20', .46, _brule), .023, 'Head', place=2.4, detail=2.0), Piece('dents', T_.dents, peindre_dents(T_, SOURIRE, dore=1), .016, 'Head', place=2.2, cache=.02, detail=1.7), Piece('oeil', T_.globe, peindre_oeil(T_, '58A84E', grand=.42), .020, 'Head', True, 3.2, detail=1.9), Piece('sourcil', sourcil(T_, ((.075, .190), (.165, .262), (.275, .268), (.375, .200)), .044, .030), lambda p: poils(p, 'poil', (1, .3, 0), .4), .014, 'Head', True, 1.7, detail=1.6),
        Piece('cheveux', _cheveux(), _peindre_cheveux, .027, 'Head', place=1.4, detail=1.25), Piece('monture', monture, lambda p: metal(p, 'laiton'), .017, 'Head', place=1.1, cache=.03, detail=1.4), Piece('verre', verre, _peindre_verre, .015, 'Head', True, 1.8, detail=1.4), Piece('elastique', elastique, lambda p: tissu(p, 'toile_noire'), .022, 'Head', cache=.02, place=.7),
        Piece('combi', combi, peindre_combi, .036, place=.95), Piece('revers', revers, lambda p: _rayures(p), .028, double=True), Piece('bras', bras, peindre_peau('E9AE88', 'CF5F47'), .030, double=True, place=.8), Piece('gant', lever(M.gant(epais=.050, ample=.96)), peindre_gant, .026, double=True, place=1.2, detail=1.15),
        Piece('gilet', gilet, peindre_gilet, .032, place=1.15, detail=1.05), Piece('col', col, lambda p: tissu(p, 'equipe_noire'), .028, 'UpperTorso', place=.8), Piece('insigne', insigne, _peindre_insigne(q, axes(n), .135), .013, 'UpperTorso', place=2., detail=1.2), *[Piece(f'patte{i}', x.corps, _peindre_patte(x), .018, 'UpperTorso' if i < 2 else None, detail=1.2) for i, x in enumerate(pattes)], Piece('poche', poche.forme, peindre_poche(poche, 'equipe_noire', 'equipe'), .024, True, True),
        Piece('ceinture', ceinture, lambda p: couture(cuir(p, 'cuir', .9), np.abs(p.P[:, 1] + .745) - .058, np.arctan2(p.P[:, 0], -p.P[:, 2]) * .8, p.c['piqure'], .006, .045, .6), .028, 'LowerTorso', place=.8), Piece('boucle', boucle, lambda p: metal(p, 'laiton'), .017, 'LowerTorso', detail=1.4), Piece('bombe', bombe, _peindre_bombe(cb), .022, 'LowerTorso', True, 1.1, detail=1.3), Piece('meche', meche, lambda p: _peindre_meche(p, cb), .012, 'LowerTorso', True, cache=.015),
        Piece('fusees', union(*corps), _peindre_fusees(sens), .024, 'UpperTorso', place=1.1, cache=.03, detail=1.1), Piece('panier', panier, _peindre_panier, .026, 'UpperTorso', place=.9), Piece('cercles', cercles, lambda p: cuir(p, 'cuir', .8), .022, 'UpperTorso', cache=.03, place=.7), Piece('bretelles', bretelles, lambda p: cuir(p, 'cuir', .8), .026, 'UpperTorso', place=.7),
        Piece('genou', panneau(JAMBE, GENOU, .070, .035), lambda p: _rayures(p, True), .026, double=True), Piece('botte', cuir_, peindre_botte(-2.18), .032, double=True, coupe=0, detail=1.15), Piece('semelle', semelle, peindre_semelle, .032, double=True, coupe=1, detail=1.25),
    ]


# ---------------------------------------------------------------- peinture
def _brule(p, q, X):
    """Taches de rousseur, barbe naissante, suie sur la joue et le front."""
    g = sym(q); k = q[:, 2] < -.2; t = bruit(q, 30, 1, g=3); X = vers(X, 'B5643F', .55 * k * pas(t, .70, .78) * np.exp(-((g[:, 0] - .20) / .13) ** 2 - ((q[:, 1] + .06) / .055) ** 2)); b = pas(-q[:, 1], .14, .34) * (q[:, 2] < .10) * pas(q[:, 1], -.62, -.50); X = vers(X, 'C0603A', .26 * b * (T_.sourire(q) > .03) * pas(bruit(q, 40, 2, g=6), .35, .6))
    s = np.exp(-((q[:, 0] - .33) / .13) ** 2 - ((q[:, 1] + .10) / .09) ** 2) + .9 * np.exp(-((q[:, 0] + .10) / .20) ** 2 - ((q[:, 1] - .30) / .06) ** 2) + .7 * np.exp(-((q[:, 0] + .30) / .08) ** 2 - ((q[:, 1] + .33) / .07) ** 2); return vers(X, p.c['suie'], .55 * k * pas(s + .55 * (bruit(q, 9, 3, g=8) - .5), .42, .80))


def _peindre_cheveux(p):
    """Mèches rousses, claires au milieu, brûlées au bout."""
    q = T_.ici(p.P); c = q - (0, .20, .06); r = np.linalg.norm(c, axis=1); d = unite(c); X = poils(p, 'poil', (np.arctan2(d[:, 0], -d[:, 2]) * 1.0, r * .8 + d[:, 1]), .55, 13, .26, 'FFA24A'); return vers(X, p.uni('suie') * (.9 + .4 * (bruit(q, 20, 2, g=4) - .5))[:, None], .92 * pas(r + .10 * (bruit(q, 12, 2, g=2) - .5), .70, .80))


def _peindre_verre(p): u = (T_.ici(p.P) - VERRES[0]) @ axes(VERRES[1]); x, y = u[:, 0], u[:, 1]; r = np.hypot(x, y); X = vers(plat('8A3E12', p.n), p.c['verre'], pas(-r - .5 * y, -.16, .02)); X = vers(X, 'FFF3D0', .85 * entre(x * .8 + y, .045, .085, .006) * (r < .115)); return vers(X, 'FFF3D0', .6 * entre(x * .8 + y, .100, .112, .004) * (r < .115)), .5


def _rayures(p, genou=False):
    """Bandes de chantier orange et charbon."""
    P = p.P if genou else p.H; s = (P[:, 1] + (np.abs(P[:, 0] - .505) if genou else np.arctan2(P[:, 2], P[:, 0] - 1.44) * .32)) / .13; X = np.where((s % 1 < .5)[:, None], tissu(p, 'orange'), tissu(p, 'toile_noire')); return fonce(X, .3 * trait(GENOU(P) + .025, .008)) if genou else couture(X, P[:, 1] + .215 - .058, np.arctan2(P[:, 2], P[:, 0] - 1.44) * .35, p.c['creme'], .006, .05, .5)


def peindre_combi(p):
    """Combinaison charbon : coutures, traces de suie, poches."""
    P, g = p.P, sym(p.P); X = tissu(p, 'toile', .08); y = P[:, 1]; X = fonce(X, .35 * trait(np.where((y < -.9) & (g[:, 0] > .45), P[:, 2], 9), .010)); X = fonce(X, .42 * trait(lever(MANCHE)(g) - TORSE(P), .014)); X = fonce(X, .4 * trait(np.where((P[:, 2] < 0) & (y > -1.13), P[:, 0], 9), .009)); c = np.hypot(g[:, 0] - .84, y + .80) - .32; k = (P[:, 2] < 0) & (y < -.8) & (g[:, 0] < .84); X = fonce(X, .4 * k * trait(c, .010)); X = couture(X, np.where(k, c - .026, 9), np.arctan2(y + .8, g[:, 0] - .84) * .32, p.c['orange'], .006, .042, .7)
    q = np.maximum(np.abs(g[:, 0] - .40) - .18, np.abs(y + 1.06) - .15); X = couture(fonce(X, .35 * trait(q, .008) * (P[:, 2] > 0)), np.where(P[:, 2] > 0, q + .024, 9), g[:, 0] + y, p.c['orange'], .006, .042, .7); return vers(X, p.c['suie'], .45 * pas(bruit(P, 3.4, 3, g=11), .60, .78))


def peindre_gilet(p):
    """Gilet matelassé : boudins à la couleur de l'équipe, creux foncés, bord noir."""
    y = p.P[:, 1]; X = tissu(p, 'equipe', .05); u = np.abs(np.sin((y + .60) * pi / .27)); X = X * (.80 + .24 * u ** .7)[:, None]; X = couture(X, (((y + .60) / .27 + .5) % 1 - .5) * .27, p.P[:, 0] + p.P[:, 2], p.c['equipe_noire'], .009, .05, .6); return vers(X, p.c['equipe_noire'], .85 * pas(lever(MANCHE)(sym(p.P)), .075, .068) + .85 * pas(-y, .545, .552))


def _peindre_insigne(c, R, r):
    def f(p): q = (p.P - c) @ R; x, y = q[:, 0] / r, q[:, 1] / r; X = np.where((np.hypot(x, y) > .84)[:, None], metal(p, 'laiton'), p.uni('creme')); return vers(X, p.c['equipe_noire'], pas(-embleme(p)(x / .70, y / .70), -.03, .03))
    return f


def _peindre_patte(s):
    def f(p): q = s.ici(p.P); X = cuir(p, 'orange', .7); r = np.hypot(np.abs(q[:, 0]) - .080, q[:, 1]); X = fonce(X, .5 * trait(r - .026, .007)); return vers(X, metal(p, 'laiton'), pas(.023 - r, 0, .005) * (q[:, 2] > 0))
    return f


def _peindre_bombe(c):
    """Fonte noire, reflet doux, étincelle peinte, col de laiton."""
    def f(p):
        q = p.P - c; X = p.uni('bombe') * (1 + .12 * (bruit(p.P, 6, 2, g=4) - .5))[:, None]; X = vers(X, '8E96AE', .75 * trait(np.hypot((unite(q) @ unite((.35, .62, -.70))) - 1, 0), .035)); a, r = np.arctan2(q[:, 1], -q[:, 0] * .8 + q[:, 2] * .6), np.hypot(q[:, 1], -q[:, 0] * .8 + q[:, 2] * .6); e = r - .062 - .034 * np.cos(a * 8); X = vers(X, p.c['orange'], .95 * pas(-e, -.005, .005) * ((q[:, 0] * .6 - q[:, 2] * .8) > 0)); return vers(X, metal(p, 'laiton'), pas(q[:, 1], .155, .163))
    return f


def _peindre_meche(p, c): t = p.P[:, 0] - c[0]; X = p.uni('meche') * (.8 + .3 * np.abs(np.sin((p.P[:, 1] + t) * 90)))[:, None]; X = vers(X, p.c['orange'], pas(t, .070, .080)); return vers(X, 'FFF0A8', pas(t, .092, .100))


def _peindre_fusees(sens):
    """Carton rayé : équipe, crème, orange ; ogives de couleur."""
    D = np.array([d for d, *_ in sens]); L = np.array([l for _, l, _ in sens])
    def f(p):
        q = p.P - FAGOT; h = q @ D.T; k = (np.linalg.norm(q[:, None] - h[:, :, None] * D[None], axis=2)).argmin(1); t = h[np.arange(p.n), k]; l = L[k]; a = np.einsum('ij,ij->i', q, np.cross(D[k], (0, 0, 1.))); v = (t * 1.1 + np.arctan2(q[:, 2] - t * D[k][:, 2], a) * .10) / .20; paire = (k % 2 == 0)[:, None]; base = np.where(paire, p.uni('creme'), p.uni('equipe')); raie = np.where(paire, p.uni('orange'), p.uni('creme')); X = np.where(((v % 1) < .42)[:, None], raie, base)
        X = np.where((t > l - .345)[:, None], np.where(paire, p.uni('equipe'), p.uni('orange')), X); X = vers(X, metal(p, 'laiton'), entre(t, l - .345, l - .275, .004)); return fonce(X * (1 + .08 * (bruit(p.P, 8, 2, g=3) - .5))[:, None], .3 * trait(t - l + .35, .010))
    return f


def _peindre_panier(p): a = np.arctan2(p.P[:, 0], p.P[:, 2] - .74); y = p.P[:, 1]; u, v = a * 10, y / .062; s = np.sin(u * pi / 2 * 1.3) * np.where(np.floor(v) % 2 == 0, 1, -1); X = p.uni('osier') * (.78 + .24 * s * np.abs(np.sin(v * pi)) ** .6)[:, None]; return X
