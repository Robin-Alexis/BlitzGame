"""Le Sniper, « Le Gardien » : un vieux gardien de phare, grand et sec. Casquette blanche, longue moustache, lunette de laiton sur l'oeil, col roulé à torsades, long manteau, bottes de caoutchouc, lanterne."""
from personnages_corps import *

COMMUN = {'laine': 'F0E6D0', 'blanc': 'F5F2EA', 'poil': 'E9E7E3', 'visiere': '23252E', 'laiton': 'DFA63C', 'cuir': '6A432C', 'cuir_noir': '3E2A20', 'pantalon': '4A5262', 'botte': 'E2A42C', 'bout': 'C98A1E', 'lacet': 'FFFFFF', 'piqure': 'F0D08A', 'gomme': '6B4A20', 'verre': '6FE0E8', 'flamme': 'FFC94D', 'doublure': 'D9A441'}
PALETTES = {
    'Bleus': {**COMMUN, 'manteau': '254C9F', 'manteau_noir': '182D60'},
    'Rouges': {**COMMUN, 'manteau': 'A3242D', 'manteau_noir': '5F141C'},
}

T_ = Tete(centre=(0, 1.60, -.02), e=1.07, large=.92, machoire=.86, menton=1.0, long=1.06, nez=(.95, 1.22, 1.30), oeil=(.176, .055, .114), ouvert=(.020, -.046), colere=.20, bouche=((-.115, -.300), (-.05, -.296), (.05, -.296), (.115, -.300)), levres=.8, cou=.26, joues=.80, arcade=1.35)
TORSE = fuseau([(-1.10, 0, 0, .52, .36, .40, 2.2), (-.90, 0, 0, .64, .40, .44, 2.3), (-.55, 0, 0, .57, .37, .37, 2.3), (-.15, 0, 0, .61, .39, .37, 2.4), (.25, 0, 0, .72, .44, .41, 2.4), (.55, 0, .01, .78, .42, .43, 2.5), (.80, 0, .03, .64, .34, .37, 2.3), (1.02, 0, .04, .33, .28, .30, 2.1)], .06)
_MANTEAU = fuseau([(-2.70, 0, .045, 1.05, .76, .95, 2.1), (-2.10, 0, .03, .94, .66, .80, 2.1), (-1.65, 0, .02, .86, .585, .69, 2.1), (-1.25, 0, .01, .78, .51, .59, 2.1), (-.85, 0, 0, .695, .445, .50, 2.2), (-.45, 0, 0, .625, .415, .42, 2.3), (-.12, 0, 0, .665, .44, .42, 2.4), (.25, 0, 0, .78, .495, .465, 2.4), (.55, 0, .01, .84, .475, .485, 2.5), (.80, 0, .03, .70, .395, .425, 2.3), (1.02, 0, .04, .41, .33, .35, 2.1)], .035)
MANTEAU = Forme(lambda P: _MANTEAU(P) - .034 * np.cos(7 * np.arctan2(P[:, 0], -P[:, 2]) + .4) * pas(-P[:, 1], .75, 1.9))   # sans fin vers le bas : il est coupé à OURLET
OURLET = -2.10
MANCHE = tube([(.70, .86, .01), (.95, .79, .01), (1.19, .63, 0), (1.37, .38, 0), (1.42, .05, 0), (1.45, -.24, 0), (1.465, -.45, 0)], (.24, .300, .335, .310, .275, .290, .305))
JAMBE = tube([(.32, -.98, 0), (.41, -1.36, 0), (.48, -1.83, -.02), (.50, -2.20, 0), (.50, -2.45, .01)], (.33, .31, .275, .27, .26))
COL_V, FENTE, FENTE_DOS = polygone([(-.31, 1.4), (.31, 1.4), (.025, -.02), (-.025, -.02)], .015, 'xy', -1), polygone([(-.02, -.62), (.02, -.62), (.34, -2.4), (-.34, -2.4)], .015, 'xy', -1), polygone([(-.012, -.80), (.012, -.80), (.17, -2.4), (-.17, -2.4)], .01, 'xy', 1)
REVERS = polygone([(.20, 1.10), (.36, 1.10), (.56, .70), (.42, .60), (.50, .50), (.035, -.06)], .03, 'xy', -1)
LUNETTE, VISE = np.array([.180, .056, -.455]), unite((.03, .01, -1))   # la lunette de laiton : sa place sur l'oeil droit, son axe
LANTERNE = np.array([-.835, -.80, -.12])


def _casquette():
    """Casquette de capitaine : bandeau, dessus blanc gonflé, visière vernie, galon."""
    bandeau = fuseau([(.235, 0, .03, .524, .528, .566, 2.2), (.49, 0, .03, .554, .559, .594, 2.2)], .02); dessus = fuseau([(.39, 0, .03, .54, .55, .58, 2.1), (.49, 0, .04, .665, .640, .700, 2.1), (.58, 0, .07, .650, .600, .710, 2.1), (.67, 0, .12, .47, .41, .56, 2.), (.715, 0, .15, .24, .20, .30, 2.)], .04).pose((0, .45, 0), rotation(x=-7)).pose((0, -.45, 0))
    visiere = fuseau([(-.018, 0, 0, .470, .315, .24, 2.1), (.018, 0, 0, .465, .310, .24, 2.1)], .015).pose((0, .238, -.415), rotation(x=13)); visiere = Forme(lambda q, v=visiere: v(q + np.outer(.34 * q[:, 0] ** 2, (0, 1, 0)))); galon = tube([(-.498, .300, -.16), (-.36, .290, -.415), (0, .282, -.542), (.36, .290, -.415), (.498, .300, -.16)], .024, 5); return tuple(T_.poser(f) for f in (bandeau, dessus, visiere, galon))


def _bord_cheveux(q):
    """Favoris devant l'oreille, nuque dégagée."""
    return bord_poils(q, (0, 1.0, 1.15, 1.35, 1.55, 1.8, 2.2, 3.2), (-9, -9, .4, .4, .4, .4, .4, .4), (-9, -9, -.20, -.22, -.02, -.20, -.30, -.34))


def _poils():
    """Longue moustache tombante, et les cheveux courts sous la casquette."""
    s = T_.sur; m = tube([s(.006, -.215, .012), s(.10, -.228, .040), s(.205, -.300, .044), (.290, -.440, -.400), (.325, -.600, -.365), (.318, -.735, -.375), (.290, -.815, -.395)], (.034, .066, .066, .052, .040, .026, .008), 6).double(); nu = T_.nue
    def f(q): a = np.arctan2(np.abs(q[:, 0]), -q[:, 2]); return nu(q) + .030 - .072 * pas(_bord_cheveux(q), -.012, .06) - .012 * (np.abs(np.sin(a * 16 + 2 * np.sin(q[:, 1] * 9))) - .5)
    return T_.poser(Forme(lambda q: m(q) - .009 * (np.abs(np.sin(np.abs(q[:, 0]) * 30 - q[:, 1] * 12)) - .5))), T_.poser(Forme(f))


def _lunette():
    """La lunette de laiton : tube à étages, verre bleuté, et sa lanière autour de la tête."""
    corps = revolution([(-.10, .120), (-.06, .150), (.045, .150), (.055, .128), (.135, .128), (.145, .142), (.200, .142), (.215, .128)], LUNETTE, VISE, .008).creuse(rond(LUNETTE + VISE * .23, VISE, .104, .055, .01), .008); molette = rond(LUNETTE + VISE * .095 + (.135, .02, 0), (1, .1, 0), .038, .034, .01); verre = oeuf(LUNETTE + VISE * .175, (.112, .112, .034), axes(VISE)); nu = T_.nue
    laniere = nu.grossi(lambda q: .048 + .022 * pas(q[:, 2], -.20, .05)).taille(champ(lambda q: np.abs(q[:, 1] - .062 - .10 * np.clip(q[:, 2], 0, 1) - .62 * np.clip(.04 - q[:, 0], 0, .5)) * .87 - .028), .012) & champ(lambda q: q[:, 1] - .26); return T_.poser(corps.fondu(molette, .01)), T_.poser(verre), T_.poser(laniere)


def pieces():
    axe = lambda y: (float(np.interp(y, (-2.3, -1.83, -1.3, -.98), (.50, .48, .40, .32))), 0); jambe = plisser(JAMBE, axe, [([(-60, -1.72), (0, -1.80), (60, -1.73)], .028), ([(115, -1.76), (180, -1.86), (245, -1.78)], .028)], .06)
    manteau = MANTEAU.taille(champ(lambda P: OURLET - P[:, 1]), .03).creuse(COL_V, .02).creuse(FENTE, .03).creuse(FENTE_DOS, .02).creuse(MANTEAU.grossi(-.060) & champ(lambda P: P[:, 1] + .70), .02); manche = plisser(MANCHE, lambda y: (float(np.interp(y, (-.3, .06, .40, .62), (1.45, 1.42, 1.36, 1.20))), 0), [([(-150, .18), (-80, .08), (-10, .13)], .032), ([(20, .20), (90, .10), (160, .17)], .032), ([(-130, -.06), (-60, -.13), (20, -.08)], .026), ([(-90, .54), (-20, .48), (40, .52)], .026)], .06)
    manteau = reunir(.06, manteau, lever(manche.taille(champ(lambda P: -.42 - P[:, 1]), .02)).double()); parement = lever(bande(MANCHE, -.335, .115, .045, .04)); revers = panneau(MANTEAU, REVERS.double(), .052, .025)
    haut_col = fuseau([(.86, 0, .05, .47, .38, .40, 2.1), (1.05, 0, .06, .445, .39, .42, 2.1), (1.22, 0, .08, .495, .43, .47, 2.1), (1.33, 0, .09, .545, .46, .51, 2.1)], .02); col = haut_col.creuse(haut_col.grossi(-.060) & champ(lambda P: .88 - P[:, 1]), .015).creuse(polygone([(-.17, .5), (.17, .5), (.40, 1.7), (-.40, 1.7)], .02, 'xy', -1), .03)
    pull = TORSE.grossi(.012).taille(champ(lambda P: -.25 - P[:, 1]), .02); roule = tore((0, 1.075, .035), (0, 1, -.12), .285, .098, 1.35); boutons = [poser_sur(MANTEAU, (x * s, y, 0), (0, 0, -1)) for y, x in ((.20, .27), (-.06, .235), (-.27, .215)) for s in (1, -1)]
    ceinture = bande(MANTEAU, -.455, .072, .050, .025); boucle = boite((0, -.455, -.485), (.110, .095, .035), .025).creuse(boite((0, -.455, -.525), (.066, .052, .03), .012), .01); bandouliere = MANTEAU.grossi(.062).taille(tranche((0, .26, 0), unite((-.60, .80, 0)), .062), .018) & champ(lambda P: -.38 - P[:, 1])
    a, b = np.array([.46, -.40, .60]), np.array([-.40, .84, .66]); d = unite(b - a); L = np.linalg.norm(b - a); etui = revolution([(0, .115), (.02, .135), (L - .02, .135), (L, .120)], a, d, .012); garnitures = union(*[revolution([(t - w, .130), (t - w + .01, .152), (t + w - .01, .152), (t + w, .130)], a, d, .008) for t, w in ((.05, .075), (L - .06, .080), (L * .5, .035))])
    c = LANTERNE; lampe = union(revolution([(-.215, .10), (-.205, .135), (-.130, .135), (-.115, .105)], c, (0, 1, 0), .008), revolution([(.085, .108), (.10, .130), (.125, .125), (.185, .060), (.215, .058), (.225, .03)], c, (0, 1, 0), .008), *[tube([c + (.118 * np.cos(k), -.13, .118 * np.sin(k)), c + (.118 * np.cos(k), .10, .118 * np.sin(k))], .013) for k in (pi / 4, 3 * pi / 4, 5 * pi / 4, 7 * pi / 4)], tube([c + (0, .17, -.085), c + (0, .27, -.075), c + (0, .315, 0), c + (0, .27, .075), c + (0, .17, .085)], .015, 5)); verre_l = revolution([(-.125, .085), (-.05, .100), (.03, .098), (.095, .075)], c, (0, 1, 0), .01); crochet = tube([c + (0, .315, 0), c + (.06, .37, 0), c + (.17, .38, 0)], .022, 4)
    bandeau, dessus, visiere, galon = _casquette(); insigne = T_.poser(rond((0, .455, -.640), (0, .16, -1), .118, .050, .016)); moustache, cheveux = _poils(); lunette, verre, laniere = _lunette(); cuir_, semelle = botte((-2.10, .355), .96, 1.0, 1.0, bourrelet=.040)
    return [
        Piece('peau', T_.forme, peindre_visage(T_, 'DBA27D', 'C05A48', 'A95F4E', '3A2A28', .34, _rides), .022, 'Head', place=2.4, detail=2.1), Piece('oeil', T_.globe, peindre_oeil(T_, '7FB4CC'), .020, 'Head', True, 3., detail=1.8), Piece('sourcil', sourcil(T_, ((.045, .150), (.14, .196), (.27, .205), (.385, .130)), .054, .040), lambda p: poils(p, 'poil', (1, -.3, 0), .3, 24, .20), .016, 'Head', True, 1.6, detail=1.6),
        Piece('moustache', moustache, lambda p: poils(p, 'poil', np.stack([np.sign(p.P[:, 0]) * pas(p.P[:, 1], 1.20, 1.36), np.full(p.n, -.9), 0 * p.L], 1), .25, 18, .20), .018, 'Head', place=1.5, detail=1.35), Piece('cheveux', cheveux, _peindre_cheveux, .024, 'Head'),
        Piece('lunette', lunette, lambda p: metal(p, 'laiton'), .015, 'Head', place=1.2, detail=1.5), Piece('verre', verre, _peindre_verre, .013, 'Head', place=1.6, detail=1.3), Piece('laniere', laniere, lambda p: cuir(p, 'cuir', .8), .022, 'Head', cache=.02, place=.7),
        Piece('bandeau', bandeau, lambda p: tissu(p, 'manteau_noir'), .026, 'Head', cache=.03), Piece('dessus', dessus, _peindre_dessus, .028, 'Head', detail=1.5), Piece('visiere', visiere, lambda p: vers(cuir(p, 'visiere', .2), 'FFFFFF', .30 * trait(p.P[:, 2] + .72 - .35 * p.P[:, 0] ** 2, .030) * (p.N[:, 1] > .3)), .020, 'Head', cache=.025, detail=1.3), Piece('galon', galon, lambda p: fonce(metal(p, 'laiton'), .35 * trait(np.sin(np.arctan2(p.P[:, 0], -p.P[:, 2]) * 70 + p.P[:, 1] * 60), .35)), .013, 'Head', cache=.018, detail=1.1),
        Piece('insigne', insigne, _peindre_insigne((np.array([0, .455, -.640]) * T_.e + T_.centre), .118 * T_.e), .012, 'Head', place=2., detail=1.3),
        Piece('pull', pull | roule, _peindre_pull, .028, place=1.25), Piece('manteau', manteau, peindre_manteau, .034, place=1.2), Piece('parement', parement, lambda p: _boutonne(p), .028, double=True), Piece('revers', revers, lambda p: couture(tissu(p, 'manteau_noir'), REVERS.double()(p.P) + .028, p.P[:, 1] + p.P[:, 0], p.c['piqure'], .006, .045, .5), .026), Piece('col', col, lambda p: _peindre_col(p), .026, 'UpperTorso', place=.9),
        Piece('gant', lever(M.gant(epais=.035, ample=.86)), peindre_gant, .026, double=True, place=1.2, detail=1.15), Piece('boutons', union(*[rond(x, n, .050, .024, .014) for x, n in boutons]), lambda p: metal(p, 'laiton'), .013, 'UpperTorso', detail=1.1),
        Piece('ceinture', ceinture, lambda p: couture(cuir(p, 'cuir', .8), np.abs(p.P[:, 1] + .455) - .052, np.arctan2(p.P[:, 0], -p.P[:, 2]) * .6, p.c['piqure'], .006, .045, .6), .026, place=.8), Piece('boucle', boucle, lambda p: metal(p, 'laiton'), .016, 'LowerTorso', detail=1.4),
        Piece('bandouliere', bandouliere, lambda p: cuir(p, 'cuir', .8), .024, 'UpperTorso', place=.7), Piece('etui', etui, lambda p: _peindre_etui(p, a, d), .026, 'UpperTorso'), Piece('garnitures', garnitures, lambda p: metal(p, 'laiton'), .020, 'UpperTorso', cache=.02),
        Piece('lanterne', lampe.fondu(crochet, .01), lambda p: metal(p, 'laiton'), .013, 'LowerTorso', cache=.02, detail=1.15), Piece('flamme', verre_l, _peindre_flamme, .018, 'LowerTorso', place=1.2, detail=1.1),
        Piece('pantalon', reunir(.08, TORSE.taille(champ(lambda P: np.abs(P[:, 1] + 1.0) - .35), .02), jambe.double(.03)), lambda p: tissu(p, 'pantalon'), .036, place=.7), Piece('botte', cuir_, _peindre_caoutchouc, .030, double=True, coupe=0, detail=1.15), Piece('semelle', semelle, peindre_semelle, .030, double=True, coupe=1, detail=1.2),
    ]


# ---------------------------------------------------------------- peinture
def _peindre_cheveux(p): q = T_.ici(p.P); return poils(p, 'poil', (np.arctan2(q[:, 0], -q[:, 2]), p.P[:, 1]), .25, 20, .20)


def _rides(p, q, X):
    """Pattes d'oie, front et joues creusés par le vent ; favoris."""
    g = sym(q); k = q[:, 2] < -.12; d = 9 * np.ones(p.n)
    for x0, y0, x1, y1 in ((.315, .075, .385, .110), (.320, .045, .395, .050), (.312, .012, .380, -.012), (.130, -.170, .195, -.265), (.08, .285, .24, .300), (.05, .335, .20, .345)): u = np.clip(((g[:, 0] - x0) * (x1 - x0) + (g[:, 1] - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2), 0, 1); d = np.minimum(d, np.hypot(g[:, 0] - x0 - u * (x1 - x0), g[:, 1] - y0 - u * (y1 - y0)) + .004 * np.abs(2 * u - 1))
    X = fonce(X, .24 * k * trait(d, .008)); X = vers(X, 'FFFFFF', .10 * k * trait(d - .014, .007)); X = vers(X, 'B9B2AD', .16 * k * pas(-g[:, 1], .10, .32) * (np.abs(g[:, 1] + .30) > .05)); return sous_poils(T_, _bord_cheveux, _peindre_cheveux)(p, q, X)


def _peindre_verre(p): q = T_.ici(p.P) - LUNETTE; r = np.hypot(q[:, 0], q[:, 1]); X = vers(plat('1E6E86', p.n), p.c['verre'], pas(-r - .5 * (q[:, 0] - q[:, 1]), -.10, .05)); X = vers(X, 'FF5A4A', trait(r - .055, .006) + (r > .02) * (r < .055) * (trait(q[:, 0], .005) + trait(q[:, 1], .005))); return vers(X, 'FFFFFF', .8 * trait(np.hypot(q[:, 0] + .040, (q[:, 1] - .045) * 1.4), .022)), .4


def _peindre_dessus(p): q = T_.ici(p.P); a = np.arctan2(q[:, 0], -q[:, 2] + .06); X = tissu(p, 'blanc', .03); X = fonce(X, .10 * pas(np.sin(a * 7 + 1.1 * np.sin(a * 3)), .3, 1) * trait(q[:, 1] - .47, .10)); return fonce(X, .35 * trait(q[:, 1] - .540 - .12 * q[:, 2], .008) * (np.hypot(q[:, 0], q[:, 2] - .05) > .5))


def _peindre_insigne(c, r):
    def f(p): x, y = -(p.P[:, 0] - c[0]) / r, (p.P[:, 1] - c[1]) / r; X = np.where((np.hypot(x, y) > .80)[:, None], metal(p, 'laiton'), p.uni('manteau')); return vers(X, BLANC, pas(-embleme(p)(x / .66, y / .66), -.03, .03))
    return f


def _peindre_pull(p):
    """Grosse laine : torsades au milieu, côtes autour, col roulé côtelé."""
    P = p.P; x, y = P[:, 0], P[:, 1]; col = y > .93; X = tissu(p, 'laine', .05); r = np.zeros(p.n); s = np.sin(y * 17); c = np.cos(y * 17)
    for xc in (-.145, 0, .145):
        for k in (1, -1): d = x - xc - k * .026 * s; r = np.maximum(r, np.sqrt(np.clip(1 - (d / .030) ** 2, 0, 1)) * (.78 + .22 * k * c))
    r = np.where(np.minimum(np.abs(np.abs(x) - .145), np.abs(x)) < .058, r, .35 + .5 * np.abs(np.sin(x * 60))); a = np.arctan2(x, -P[:, 2] + .035); r = np.where(col, np.abs(np.sin(a * 17)), np.where(P[:, 2] < 0, r, .7)); return X * (.66 + .40 * r)[:, None]


def peindre_manteau(p):
    """Drap épais : liseré, coutures, poches à rabat, doublure moutarde."""
    P, g = p.P, sym(p.P); X = tissu(p, 'manteau', .08); y = P[:, 1]; av = P[:, 2] < 0; bras = lever(MANCHE)(g) < MANTEAU(P) - .01; corps = ~bras & (MANTEAU(P) > np.where(y < -.6, -.045, -.02)); X = fonce(X, .42 * trait(lever(MANCHE)(g) - MANTEAU(P), .014)); X = vers(X, p.uni('doublure') * .8, .95 * ((MANTEAU(P) < -.045) & (y < -.65)))
    bord = np.minimum(np.abs(y + 2.045) + 9 * (y > -1.9), np.where(y < -.62, np.where(av, np.abs(FENTE(P)), np.abs(FENTE_DOS(P))), 9)); X = vers(X, p.c['manteau_noir'], .9 * corps * pas(.055 - bord, 0, .006)); X = couture(X, np.where(corps, bord - .072, 9), y + P[:, 0], p.c['piqure'], .006, .045, .5); pli = np.abs(g[:, 0] - .33 - .11 * np.clip(-y - .45, 0, 2)); X = couture(X, np.where(corps & (y < .95) & ~(av & (y > -.5)), pli, 9), y, p.c['piqure'], .006, .048, .35)
    X = fonce(X, .5 * trait(np.where(av & (y < -.03) & (y > -.62), P[:, 0] + .125, 9), .009)); h = np.maximum(np.abs(g[:, 0] - .50) - .165, np.abs(y + .95) - .075); X = vers(X, p.c['manteau_noir'], .75 * av * pas(-h, 0, .008)); X = fonce(X, .45 * av * trait(h, .010)); return couture(X, np.where(av, h + .020, 9), g[:, 0] + y, p.c['piqure'], .006, .040, .5)


def _boutonne(p):
    """Parement foncé, deux boutons de laiton sur le côté."""
    H = p.H; X = tissu(p, 'manteau_noir'); a = np.arctan2(H[:, 2], H[:, 0] - 1.455); X = couture(X, np.abs(H[:, 1] + .335) - .085, a * .33, p.c['piqure'], .006, .045, .5)
    for k in (-.28, .28): r = np.hypot((a - k) * .34, H[:, 1] + .335); X = fonce(X, .5 * trait(r - .044, .008)); X = vers(X, metal(p, 'laiton'), pas(.040 - r, 0, .006))
    return X


def _peindre_col(p): y = p.P[:, 1]; X = tissu(p, 'manteau'); return couture(X, y - 1.275, np.arctan2(p.P[:, 0], -p.P[:, 2]) * .5, p.c['piqure'], .006, .045, .5)
def _peindre_etui(p, a, d): t = (p.P - a) @ d; X = cuir(p, 'cuir', .9); return couture(X, (p.P - a) @ unite(np.cross(d, (0, 0, 1.))) - .02, t, p.c['piqure'], .007, .05, .5)
def _peindre_flamme(p): q = p.P - LANTERNE; r = np.hypot(np.hypot(q[:, 0], q[:, 2]) * .6, q[:, 1] + .02); X = vers(plat('F59A2E', p.n), p.c['flamme'], pas(-np.abs(q[:, 1] + .02), -.10, -.02)); return vers(X, 'FFFBE0', pas(-r, -.085, -.045)), .15
def _peindre_caoutchouc(p):
    """Caoutchouc moutarde, bande crème en haut, nervure au bout."""
    P = p.P; y = P[:, 1]; X = vers(p.uni('botte') * (1 + .10 * (bruit(P, 3, 2, g=5) - .5))[:, None], 'FFF0C0', .35 * trait(p.N[:, 1] * .8 - p.N[:, 2] * .4 - .82, .10)); X = vers(X, p.c['laine'], entre(y, -2.215, -2.165, .004)); X = vers(X, p.c['bout'], .9 * pas(y, -2.150, -2.142)); av = -P[:, 2]; X = vers(X, p.c['bout'], .8 * pas(av, .52, .53) * (y < SOL + .6)); return fonce(X, .3 * trait(av - .52, .012))
