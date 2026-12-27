"""Le Médecin, « Doc Mirabelle » : une doctoresse enjouée. Chignon prune traversé d'un crayon, lunettes rondes, longue veste évasée, badge au coeur, réservoir de soin dans le dos."""
from personnages_corps import *

COMMUN = {'creme': 'F1E8D6', 'soin': '3FA9A2', 'soin_noir': '26716F', 'cheveu': '5E2A4C', 'blanc': 'F2EEE8', 'monture': '2FB5AC', 'corail': 'EF5B57', 'laiton': 'E3A93C', 'acier': 'B9C0CC', 'botte': 'EFE5D0', 'bout': '3FA9A2', 'lacet': 'FFFFFF', 'piqure': 'F3E3BE', 'gomme': '3A4450', 'noir': '2E3440', 'liquide': '5FE08A', 'crayon': 'F2B631', 'ceinture': '6B4030'}
PALETTES = {
    'Bleus': {**COMMUN, 'veste': '2F66CC', 'veste_noire': '1F4290'},
    'Rouges': {**COMMUN, 'veste': 'C8323A', 'veste_noire': '861C26'},
}

T_ = Tete(centre=(0, 1.60, -.02), e=1.07, large=.96, machoire=.84, menton=.86, nez=(.82, .92, .95), oeil=(.182, .040, .136), ouvert=(.064, -.070), colere=-.05, bouche=((-.150, -.232), (-.070, -.284), (.070, -.284), (.150, -.232)), levres=1.15, oreille=.85, cou=.235, joues=1.12, arcade=.5)
TORSE = fuseau([(-1.10, 0, 0, .54, .38, .42, 2.2), (-.90, 0, 0, .70, .43, .50, 2.2), (-.62, 0, 0, .62, .38, .40, 2.2), (-.36, 0, 0, .54, .35, .34, 2.2), (-.05, 0, 0, .60, .40, .36, 2.2), (.28, 0, 0, .70, .47, .40, 2.3), (.55, 0, .01, .74, .43, .42, 2.4), (.80, 0, .03, .60, .33, .36, 2.3), (1.00, 0, .04, .31, .26, .28, 2.1)], .06)
_VESTE = fuseau([(-2.20, 0, .035, 1.13, .83, .91, 2.1), (-1.66, 0, .02, 1.00, .70, .78, 2.1), (-1.30, 0, .01, .90, .60, .68, 2.1), (-.95, 0, 0, .79, .51, .58, 2.1), (-.62, 0, 0, .67, .43, .46, 2.2), (-.38, 0, 0, .595, .40, .39, 2.2), (-.05, 0, 0, .65, .45, .41, 2.2), (.28, 0, 0, .755, .525, .45, 2.3), (.55, 0, .01, .795, .485, .47, 2.4), (.80, 0, .03, .66, .385, .41, 2.3), (1.00, 0, .04, .37, .31, .33, 2.1)], .035)
VESTE = Forme(lambda P: _VESTE(P) - .032 * np.cos(6 * np.arctan2(P[:, 0], -P[:, 2])) * pas(-P[:, 1], .75, 1.6))   # sans fin vers le bas : elle est coupée à OURLET
OURLET = -1.66
MANCHE = tube([(.68, .86, .01), (.94, .79, .01), (1.18, .64, 0), (1.35, .39, 0), (1.42, .10, 0), (1.43, -.12, 0)], (.23, .300, .335, .315, .275, .27))
AVANT_BRAS = tube([(1.42, .10, 0), (1.445, -.22, 0), (1.465, -.50, 0), (1.47, -.64, 0)], (.21, .215, .19, .18))
JAMBE = tube([(.33, -.98, 0), (.42, -1.36, 0), (.485, -1.83, -.02), (.50, -2.10, 0), (.50, -2.34, .01)], (.35, .325, .29, .305, .31))
OUVERTURE = polygone([(-.23, 1.3), (.23, 1.3), (.02, .13), (-.02, .13)], .015, 'xy', -1), polygone([(-.02, -.52), (.02, -.52), (.62, -2.0), (-.62, -2.0)], .015, 'xy', -1)   # le col et le bas de la veste, ouverts devant
BADGE, DOS = poser_sur(VESTE, (-.375, .27, 0), (0, 0, -1)), np.array([0, .14, .905])


def coeur(x, y):
    """Distance à un coeur centré, haut d'environ deux unités."""
    x, y = np.abs(x) * .55, y * .55 + .56; m = .5 * np.maximum(x + y, 0); return np.where(x + y > 1, np.hypot(x - .25, y - .75) - 2 ** .5 / 4, np.sqrt(np.minimum(x * x + (y - 1) ** 2, (x - m) ** 2 + (y - m) ** 2)) * np.sign(x - y)) / .55


def _cheveux():
    """Cheveux tirés vers le chignon, deux grandes mèches de front (la gauche est blanche), chignon en brioche et son crayon."""
    A, B = np.array([0, .45, .8, 1.05, 1.25, 1.5, 1.75, 2.1, 3.2]), np.array([.37, .33, .20, .02, -.10, .10, .08, -.20, -.25]); nu = T_.nue
    def f(q): a = np.arctan2(np.abs(q[:, 0]), -q[:, 2]); m = q[:, 1] - np.interp(a, A, B); return nu(q) + .030 - .088 * pas(m, -.012, .10)
    crane = Forme(f).fondu(oeuf((0, .335, .085), (.515, .400, .535)), .10); s = T_.sur
    droite = tube([(.05, .56, -.16), (.04, .60, -.33), s(.13, .455, .045), s(.29, .355, .055), s(.405, .19, .045), (.485, .00, -.20), (.500, -.17, -.12)], (.03, .060, .085, .100, .080, .050, .010), 6)
    gauche = tube([(.09, .55, -.14), (.05, .605, -.32), s(-.10, .47, .050), s(-.27, .375, .062), s(-.40, .20, .050), (-.485, .00, -.20), (-.497, -.20, -.12)], (.03, .062, .085, .105, .085, .052, .010), 6)
    chignon = oeuf((0, .775, .215), (.265, .225, .265), rotation(x=20)); tour = Forme(lambda q: chignon(q) - .020 * np.sin(np.arctan2(q[:, 0], q[:, 2] - .215) * 2 + (q[:, 1] - .775) * 22))
    return T_.poser(reunir(.05, crane, droite, tour)), T_.poser(gauche), T_.poser(tube([(-.40, .905, .12), (.40, .665, .30)], .026, 4))


def _lunettes():
    """Grosses lunettes rondes : deux cercles, le pont, les branches."""
    x, y, _ = T_.oeil; c = np.array([x + .006, y - .005, -.560]); R = rotation(y=-9); rond_ = tore(c, R @ (0, 0, 1.), .172, .0235); pont = tube([(-.045, y + .045, -.585), (0, y + .062, -.600), (.045, y + .045, -.585)], .020, 4); branche = tube([c + R @ (.165, .035, .0), (.475, .070, -.30), (.525, .055, .02)], .019, 4)
    return T_.poser(rond_.double().fondu(pont, .015).fondu(branche.double(), .015))


def pieces():
    axe = lambda y: (float(np.interp(y, (-2.3, -1.83, -1.3, -.98), (.50, .485, .41, .33))), 0)
    jambe = plisser(JAMBE.taille(champ(lambda P: -2.40 - P[:, 1]), .04), axe, [([(-150, -2.12), (-90, -2.19), (-20, -2.14), (40, -2.18)], .032), ([(60, -2.10), (120, -2.17), (190, -2.12)], .032), ([(115, -1.72), (180, -1.80), (245, -1.73)], .030), ([(-60, -1.90), (0, -1.96), (50, -1.91)], .026)], .06); bassin = TORSE.taille(champ(lambda P: np.abs(P[:, 1] + 1.0) - .4), .02)
    veste = VESTE.taille(champ(lambda P: OURLET - P[:, 1]), .03).creuse(OUVERTURE[0], .02).creuse(OUVERTURE[1], .03).creuse(VESTE.grossi(-.060) & champ(lambda P: P[:, 1] + .62), .02); manche = plisser(MANCHE, lambda y: (float(np.interp(y, (.06, .40, .62), (1.42, 1.35, 1.20))), 0), [([(-150, .24), (-80, .16), (-10, .21)], .030), ([(20, .27), (90, .18), (160, .24)], .030), ([(-90, .56), (-20, .50), (40, .54)], .026)], .06)
    veste = reunir(.09, veste, lever(manche.taille(champ(lambda P: -.02 - P[:, 1]), .02)).double()); revers = lever(bande(MANCHE, -.03, .075, .042, .035)); haut = TORSE.grossi(.010).taille(champ(lambda P: .02 - P[:, 1]), .02)
    col = panneau(VESTE, polygone([(.13, 1.05), (.30, 1.06), (.475, .72), (.345, .635), (.415, .555), (.035, .085)], .03, 'xy', -1).double(), .050, .025); nuque = tore((0, .965, .045), (0, 1, -.16), .315, .060, 1.5) & champ(lambda P: -P[:, 2] - .10); boutons = [poser_sur(VESTE, (0, y, 0), (0, 0, -1)) for y in (-.02, -.24)]
    q, n = BADGE; badge = rond(q + n * .012, n, .145, .026, .016); fil = lambda x, y, e=.045: poser_sur(VESTE.grossi(e), (x, y, 0), (0, 0, -1))[0]; steto = tube([fil(.255, .10, .040), fil(.270, .34, .085), fil(.285, .66, .095), fil(.315, .86, .135), (.345, 1.06, -.06), (.290, 1.12, .20), (0, 1.125, .400), (-.290, 1.12, .20), (-.345, 1.06, -.06), fil(-.300, .86, .135), fil(-.240, .70, .100), fil(-.150, .46, .090), fil(-.110, .26, .070)], .030, 6); p0, n0 = poser_sur(VESTE.grossi(.03), (.255, .05, 0), (0, 0, -1)); cloche = revolution([(-.03, .055), (-.02, .088), (.012, .088), (.022, .070), (.030, .070), (.034, .02)], p0, n0, .006)
    caisse = coussin((0, .14, .66), (.42, .43, .235), (5., 3.4)); capsule = rond((0, .70, .665), (1, 0, 0), .150, .30, .02); embouts = union(*[rond((.29 * s, .70, .665), (1, 0, 0), .178, .055, .020) for s in (1, -1)], tube([(-.29, .55, .665), (-.29, .72, .665)], .05), tube([(.29, .55, .665), (.29, .72, .665)], .05)); tuyau = tube([(.36, .02, .78), (.56, .02, .80), (.70, -.14, .66), (.74, -.38, .44), (.665, -.50, .22)], .046, 7); coussinet = rond(DOS, (0, 0, 1), .275, .030, .018)
    bretelles = panneau(VESTE, polygone([(.38, 1.4), (.51, 1.4), (.565, .62), (.86, .08), (.86, -.12), (.64, .04), (.44, .55)], .02, 'xy', -1).double(), .060, .025) | panneau(VESTE, polygone([(.38, 1.4), (.51, 1.4), (.45, .40), (.32, .40)], .02, 'xy', 1).double(), .060, .025); ceinture = bande(VESTE, -.385, .070, .050, .025); boucle = boite((0, -.385, -.465), (.105, .090, .035), .025).creuse(boite((0, -.385, -.505), (.062, .048, .03), .012), .01); sacs = Poche(VESTE, (.35, -.60, 0), (.75, 0, -.62), (.155, .175, .085), droit=.7)
    cheveux, blanche, crayon = _cheveux(); boucle_ = T_.poser(oeuf((.500, -.185, .035), (.030, .050, .030))); cuir_, semelle = botte((-2.34, .345), .90, .93, .92, bourrelet=.050)
    return [
        Piece('peau', T_.forme, peindre_visage(T_, 'EDB892', 'D4624F', 'C4474F', '3A1D2C', .42, _maquillage), .022, 'Head', place=2.5, detail=2.1), Piece('oeil', T_.globe, peindre_oeil(T_, '4E9A5B'), .020, 'Head', True, 3.4, detail=1.9), Piece('sourcil', sourcil(T_, ((.085, .178), (.175, .222), (.275, .226), (.360, .175)), .028, .019), lambda p: poils(p, 'cheveu', (1, .25, 0)), .012, 'Head', True, 1.6, detail=1.6),
        Piece('cheveux', cheveux, _peindre_cheveux, .026, 'Head', place=1.35, detail=1.45), Piece('blanche', blanche, lambda p: poils(p, 'blanc', (np.arctan2(T_.ici(p.P)[:, 0] - .25, T_.ici(p.P)[:, 1] - .05) * 1.0 + 3 * np.hypot(T_.ici(p.P)[:, 0] - .05, T_.ici(p.P)[:, 1] - .02), 0 * p.L), .2, 14, .20), .020, 'Head', place=1.2, detail=1.3), Piece('crayon', crayon, _peindre_crayon, .014, 'Head', cache=.02), Piece('lunettes', _lunettes(), lambda p: cuir(p, 'monture', .3), .013, 'Head', cache=.02, cachant=False, place=.9, detail=1.5), Piece('boucle_oreille', boucle_, lambda p: metal(p, 'laiton'), .010, 'Head', True, detail=1.2),
        Piece('haut', haut, lambda p: tissu(p, 'soin'), .034, place=.8), Piece('veste', veste, peindre_veste, .034, place=1.15), Piece('col', col | nuque, peindre_col, .026, place=.9), Piece('revers', revers, lambda p: couture(tissu(p, 'creme'), p.H[:, 1] + .030, np.arctan2(p.H[:, 2], p.H[:, 0] - 1.43) * .33, p.c['veste'], .006, .05, .6), .026, double=True, place=.8),
        Piece('bras', lever(AVANT_BRAS), peindre_peau('EDB892', 'D4624F'), .028, double=True, place=.9), Piece('gant', lever(M.gant(epais=.030, ample=.90)), peindre_gant, .026, double=True, place=1.2, detail=1.2),
        Piece('badge', badge, peindre_badge(q, axes(n), .145), .014, 'UpperTorso', place=2., detail=1.3), Piece('steto', steto, lambda p: cuir(p, 'noir', .5), .018, 'UpperTorso', place=.8, detail=1.1), Piece('cloche', cloche, lambda p: metal(p, 'acier'), .012, 'UpperTorso', detail=1.2), Piece('boutons', union(*[rond(a, b, .042, .022, .012) for a, b in boutons]), lambda p: metal(p, 'laiton'), .012, None),
        Piece('caisse', caisse, peindre_caisse, .030, 'UpperTorso'), Piece('coussinet', coussinet, peindre_badge(DOS, axes((0, 0, 1)), .275), .022, 'UpperTorso', place=1.3), Piece('capsule', capsule, peindre_capsule, .024, 'UpperTorso', place=1.2, detail=1.2), Piece('embouts', embouts, lambda p: metal(p, 'acier'), .022, 'UpperTorso', detail=1.1), Piece('tuyau', tuyau, peindre_tuyau, .024, None, detail=1.1), Piece('bretelles', bretelles, lambda p: tissu(p, 'noir'), .026, 'UpperTorso', place=.7),
        Piece('ceinture', ceinture, lambda p: couture(cuir(p, 'ceinture', .8), np.abs(p.P[:, 1] + .385) - .050, np.arctan2(p.P[:, 0], -p.P[:, 2]) * .6, p.c['piqure'], .006, .045, .6), .026, place=.8), Piece('boucle', boucle, lambda p: metal(p, 'laiton'), .016, None, detail=1.4), Piece('sacs', sacs.forme, peindre_poche(sacs, 'creme', 'soin', 'laiton', 'soin_noir'), .022, True, True),
        Piece('pantalon', reunir(.08, bassin, jambe.double(.03)), _peindre_pantalon, .034, place=.75), Piece('botte', cuir_, peindre_botte(-2.34, False), .030, double=True, coupe=0, detail=1.15), Piece('semelle', semelle, peindre_semelle, .030, double=True, coupe=1, detail=1.25),
    ]


# ---------------------------------------------------------------- peinture
def _maquillage(p, q, X):
    """Fard prune, cils relevés, rides du sourire, grain de beauté."""
    g = sym(q); u = g - T_.oeil; r = np.hypot(u[:, 0], u[:, 1]); k = q[:, 2] < -.25; X = vers(X, 'B4648A', .34 * k * trait(r - .160, .026) * pas(u[:, 1], .05, .12)); aile = np.abs((u[:, 1] - .052) - .42 * (u[:, 0] - .118)) - .014 * pas(.215 - u[:, 0], 0, .08); X = vers(X, '3A1D2C', .9 * k * pas(-aile, -.002, .005) * entre(u[:, 0], .105, .200, .006))
    s = np.abs(g[:, 0] - .150 - .22 * (-.15 - g[:, 1])) + 9 * (np.abs(g[:, 1] + .185) > .065); X = fonce(X, .16 * k * trait(s, .010)); return vers(X, '5A2E22', .85 * k * pas(-np.hypot(q[:, 0] + .205, q[:, 1] + .225), -.016, -.010))


def _peindre_cheveux(p):
    q = T_.ici(p.P); c = np.array([0, .775, .215]); chignon = pas(-np.linalg.norm((q - c) / (1, .9, 1), axis=1), -.31, -.28); a = np.arctan2(q[:, 0], -(q[:, 2] - .10 - .15 * np.clip(q[:, 1], 0, 1))); b = np.arctan2(q[:, 0], q[:, 2] - .215) + (q[:, 1] - .775) * 7; return vers(poils(p, 'cheveu', (a, q[:, 1]), .5, 15, .26, '9A5480'), poils(p, 'cheveu', (b, 0 * a), .5, 12, .26, '9A5480'), chignon)


def _peindre_crayon(p): t = (T_.ici(p.P) - (-.40, .905, .12)) @ unite((.80, -.24, .18)); X = metal(p, 'crayon'); X = vers(X, 'E9786C', pas(-t, -.075, -.065)); X = vers(X, 'C9CDD4', entre(t, .070, .110, .004)); X = vers(X, 'F0D2A4', pas(t, .755, .765)); return vers(X, '2E3440', pas(t, .815, .825))


def peindre_veste(p):
    """Veste à la couleur de l'équipe : liserés crème aux bords, poches, coutures, martingale."""
    P, g = p.P, sym(p.P); X = tissu(p, 'veste', .06); y = P[:, 1]; av = P[:, 2] < 0; m = lever(MANCHE)(g) < VESTE(P) - .01; X = fonce(X, .42 * trait(lever(MANCHE)(g) - VESTE(P), .014)); bas = np.minimum(np.abs(y + 1.60) + 9 * (y > -1.5), np.where(av & (y < -.5), np.abs(OUVERTURE[1](P)), 9)); corps = ~m & (VESTE(P) > np.where(y < -.5, -.045, -.02)); X = vers(X, p.c['creme'], corps * pas(.052 - bas, 0, .006)); X = fonce(X, .3 * corps * trait(bas - .058, .008)); X = vers(X, p.c['veste_noire'], .85 * (VESTE(P) < -.045) * (y < -.6))
    pli = np.where(av, np.abs(g[:, 0] - .36 - .10 * np.clip(-y - .4, 0, 2)), np.abs(g[:, 0] - .30 - .12 * np.clip(-y - .4, 0, 2))); X = couture(X, np.where(corps & (y < .95), pli, 9), y, p.c['piqure'], .006, .048, .45); X = fonce(X, .28 * corps * trait(np.where(av, 9, P[:, 0]), .010) * (y < -.45)); X = fonce(X, .55 * trait(np.where(av & (y < .12) & (y > -.52), P[:, 0] + .11, 9), .009)); h = np.maximum(np.abs(g[:, 0] - .56) - .15, np.abs(y + 1.02) - .022); return vers(X, p.c['creme'], .95 * av * pas(-h, 0, .006))


def peindre_col(p): d = np.abs(VESTE(p.P) - .05); X = tissu(p, 'creme', .04); return couture(X, polygone([(.13, 1.05), (.30, 1.06), (.475, .72), (.345, .635), (.415, .555), (.035, .085)], .03, 'xy', -1).double()(p.P) + .026 + 9 * (d > .02), p.P[:, 1] + p.P[:, 0], p.c['veste'], .006, .045, .6)


def peindre_badge(c, R, r):
    """Rond crème cerclé à la couleur de l'équipe, coeur corail."""
    def f(p): q = (p.P - c) @ R; x, y = q[:, 0] / r, q[:, 1] / r; X = np.where((np.hypot(x, y) > .84)[:, None], metal(p, 'veste'), tissu(p, 'blanc', .02)); X = vers(X, p.c['corail'], pas(-coeur(x / .54, y / .54 + .06) * .54 * r, -.004, .004) * (np.hypot(x, y) < .84)); return vers(X, 'FFFFFF', .55 * trait(np.hypot((x + .20) / 1.4, y - .20) , .07) * (q[:, 2] > 0))
    return f


def peindre_caisse(p): x, y = p.P[:, 0], p.P[:, 1] - .14; X = cuir(p, 'blanc', .3); r = np.maximum(np.abs(x) / .42, np.abs(y) / .43); X = vers(X, p.c['veste'], .95 * pas(np.abs(y) - .335, 0, .006)); X = fonce(X, .4 * trait(p.P[:, 2] - .70, .010)); return fonce(X, .3 * (p.N[:, 2] > .3) * trait(np.hypot(x, y) - .300, .010))


def peindre_capsule(p):
    """Verre plein de liquide vert, bulles, reflet."""
    y = p.P[:, 1] - .70; X = vers(plat('2FB46B', p.n), 'B9FFC9', pas(y, -.13, .12) * .8); X = vers(X, 'E9FFF0', .85 * trait(p.N[:, 1] * .8 + p.N[:, 2] * .55 - .92, .05)); b = np.zeros(p.n)
    for x, h, r in ((-.17, -.03, .026), (-.06, .05, .018), (.03, -.06, .030), (.11, .03, .020), (.18, -.02, .024)): d = np.hypot(p.P[:, 0] - x, y - h) - r; b = np.maximum(b, .7 * trait(d, .006) + .3 * (d < 0))
    return vers(X, 'EFFFF3', b), .35


def peindre_tuyau(p): t = (p.P @ (0, 1., .55)) / .052; return fonce(cuir(p, 'soin', .3), .35 * pas(np.abs(t % 1 - .5), .30, .42))


def _peindre_pantalon(p): g = sym(p.P); X = tissu(p, 'soin', .05); return fonce(X, .28 * trait(p.P[:, 2], .010) * (g[:, 0] > .5))
