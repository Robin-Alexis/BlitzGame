"""Le Furtif, « Minuit » : une ombre à oreilles de chat. Capuche, masque, lunettes violettes qui brillent, grande écharpe à la couleur de l'équipe, brassards, fumigènes, baskets."""
from personnages_corps import *

COMMUN = {'nuit': '3D3957', 'nuit_noire': '2A273C', 'toile': '34354A', 'violet': '8A55E0', 'verre': 'C795FF', 'masque': '26243A', 'sangle': '23232F', 'acier': '9A9FB5', 'botte': '37344F', 'lacet': 'F0ECFA', 'piqure': 'B9A8E6', 'gomme': '8F5BE8', 'peau': 'B98362'}
PALETTES = {
    'Bleus': {**COMMUN, 'equipe': '2F6BDB', 'equipe_noire': '1D438F', 'bout': '2F6BDB'},
    'Rouges': {**COMMUN, 'equipe': 'D2333A', 'equipe_noire': '8A1B26', 'bout': 'D2333A'},
}

T_ = Tete(centre=(0, 1.59, -.03), e=1.05, large=.95, machoire=.88, menton=.95, nez=(.8, .9, .8), oeil=(.180, .060, .120), bouche=None, cou=.24, joues=.9, arcade=.8, oreille=.6)
TORSE = fuseau([(-1.10, 0, 0, .50, .36, .40, 2.2), (-.90, 0, 0, .62, .40, .45, 2.3), (-.55, 0, 0, .54, .37, .37, 2.3), (-.15, 0, 0, .57, .38, .36, 2.4), (.25, 0, 0, .68, .42, .40, 2.4), (.55, 0, .01, .74, .40, .42, 2.5), (.80, 0, .03, .62, .33, .36, 2.3), (1.02, 0, .04, .32, .27, .29, 2.1)], .06)
SWEAT = fuseau([(-1.00, 0, 0, .635, .425, .465, 2.3), (-.86, 0, 0, .690, .480, .500, 2.3), (-.55, 0, 0, .640, .455, .440, 2.3), (-.15, 0, 0, .645, .445, .420, 2.4), (.25, 0, 0, .745, .475, .450, 2.4), (.55, 0, .01, .790, .450, .470, 2.5), (.80, 0, .03, .655, .375, .405, 2.3), (1.02, 0, .04, .38, .31, .33, 2.1)], .04)
MANCHE = tube([(.70, .86, .01), (.95, .79, .01), (1.19, .63, 0), (1.37, .38, 0), (1.42, .05, 0), (1.445, -.20, 0), (1.465, -.42, 0)], (.23, .290, .325, .305, .275, .280, .235))
JAMBE = tube([(.32, -.98, 0), (.41, -1.36, 0), (.48, -1.83, -.02), (.50, -2.14, 0), (.50, -2.42, .01)], (.345, .325, .285, .295, .235))
GENOU = polygone([(.33, -1.62), (.64, -1.62), (.70, -1.82), (.60, -2.00), (.37, -2.00), (.27, -1.82)], .07, 'xy', -1)
OUVERTURE = oeuf((0, -.055, -.66), (.430, .355, .56))   # l'ouverture de la capuche, repère du visage
EN_BIAIS = unite((.60, .80, 0))   # travers de la sangle de poitrine
VERRES = np.array([.186, .050, -.500]), unite((.16, .03, -1))   # centre et axe du verre droit


def _capuche():
    """Capuche relevée, ouverte en ovale sur les lunettes, deux oreilles de chat."""
    dos = oeuf((0, .13, .085), (.600, .620, .635)).fondu(oeuf((0, .24, .44), (.32, .36, .36)), .20).fondu(oeuf((0, -.28, .07), (.53, .40, .52)), .22).taille(champ(lambda q: -.58 - q[:, 1]), .05); trou = OUVERTURE; vide = T_.nue.grossi(.012)
    oreille = tube([(.27, .54, .04), (.355, .70, .015), (.415, .885, -.01)], (.215, .135, .020), 5).taille(champ(lambda q: np.abs((q - (.34, .7, .02)) @ unite((.12, .0, 1.))) - .085), .05).creuse(oeuf((.365, .665, -.105), (.095, .150, .070), rotation(z=-20)), .02)
    return T_.poser(dos.fondu(oreille.double(), .055).creuse(trou, .055).creuse(vide, .01))


def _lunettes():
    """Deux gros verres ronds dans une monture d'un seul tenant, coupés en biais en haut pour un regard décidé."""
    c, a = VERRES; biais = champ(lambda q: (q - c - (0, .125, 0)) @ unite((-.32, 1, 0))); monture = revolution([(-.14, .175), (-.05, .200), (.045, .196), (.060, .178)], c, a, .012).taille(biais, .025).creuse(rond(c + a * .07, a, .152, .05, .01).taille(biais.grossi(-.040), .015), .008); pont = tube([(-.06, .075, -.525), (0, .085, -.545), (.06, .075, -.525)], .050, 4); bande_ = T_.nue.grossi(.045).taille(champ(lambda q: np.abs(q[:, 1] - .055) - .060), .02)
    verre = oeuf(c + a * .004, (.166, .166, .066), axes(a)).taille(biais.grossi(-.022), .012); return T_.poser(monture.double().fondu(pont, .03).fondu(bande_, .03)), T_.poser(verre)


def pieces():
    axe = lambda y: (float(np.interp(y, (-2.3, -1.83, -1.3, -.98), (.50, .48, .40, .32))), 0)
    jambe = plisser(JAMBE, axe, [([(-150, -2.16), (-90, -2.23), (-20, -2.17), (40, -2.21)], .034), ([(60, -2.12), (120, -2.20), (190, -2.15)], .034), ([(115, -1.70), (180, -1.79), (245, -1.71)], .034), ([(-75, -1.10), (-25, -1.22), (30, -1.30)], .028), ([(-60, -1.34), (-15, -1.45), (45, -1.48)], .026)], .06); bassin = TORSE.taille(champ(lambda P: np.abs(P[:, 1] + 1.0) - .4), .02)
    manche = plisser(MANCHE, lambda y: (float(np.interp(y, (-.3, .06, .40, .62), (1.45, 1.42, 1.36, 1.20))), 0), [([(-150, .22), (-80, .13), (-10, .18)], .032), ([(20, .25), (90, .15), (160, .22)], .032), ([(-120, .45), (-60, .37), (0, .40)], .028), ([(60, .46), (130, .39), (190, .43)], .028)], .06)
    sweat = plisser(SWEAT, (0, 0), [([(-70, -.72), (-25, -.80), (20, -.76)], .030), ([(110, -.70), (165, -.80), (215, -.73)], .032), ([(60, -.62), (95, -.74), (125, -.70)], .028), ([(-125, -.60), (-95, -.72), (-65, -.66)], .028)], .07); sweat = reunir(.07, sweat, lever(manche.taille(champ(lambda P: -.41 - P[:, 1]), .02)).double()); poche = panneau(SWEAT, polygone([(-.30, -.20), (.30, -.20), (.47, -.40), (.47, -.70), (-.47, -.70), (-.47, -.40)], .05, 'xy', -1), .045, .03)
    echarpe = plisser(tore((0, 1.01, .01), (0, 1, -.22), .385, .140, 1.05), (0, .01), [([(-150, 1.12), (-80, 1.00), (-10, .90)], .040), ([(20, .92), (90, 1.02), (160, 1.13)], .040), ([(-60, 1.10), (0, 1.02), (60, 1.10)], .034)], .06).fondu(plisser(tore((0, .855, -.02), (0, 1, -.30), .455, .125, 1.0), (0, 0), [([(-100, .85), (-40, .70), (20, .66)], .036), ([(40, .72), (110, .86), (170, .98)], .036)], .06), .05)
    pan = ruban([(-.16, 1.00, .42), (-.26, .78, .60), (-.36, .38, .66), (-.43, -.06, .80), (-.47, -.46, .82), (-.53, -.84, 1.00)], (.13, .180, .195, .200, .210, .220), .036, (1, .10, .10)).fondu(ruban([(-.02, 1.00, .42), (-.04, .76, .585), (-.06, .42, .63), (-.07, .06, .74), (-.04, -.26, .74), (-.05, -.50, .86)], (.11, .150, .160, .165, .170, .175), .034, (1, -.12, .05)), .015)
    sangle = SWEAT.grossi(.050).taille(tranche((0, .16, 0), EN_BIAIS, .062), .018); capsules = []
    for t in (-.42, -.27, -.12, .03): x = np.array([0, .16, 0]) + unite((.80, -.60, 0)) * t; q, n = poser_sur(SWEAT.grossi(.050), (x[0], x[1], 0), (0, 0, -1)); a = unite(EN_BIAIS - n * (EN_BIAIS @ n)); capsules.append((q + n * .030, a, revolution([(-.130, .035), (-.120, .052), (.060, .052), (.075, .040), (.105, .040), (.120, .022)], q + n * .030, a, .008)))
    brassard = lever(panneau(MANCHE, champ(lambda P: np.abs(P[:, 1] + .135) - .150), .042, .03)); genou = panneau(JAMBE, GENOU, .070, .035); ceinture = bande(SWEAT, -.50, .062, .050, .022); boucle = boite((0, -.50, -.50), (.095, .080, .035), .022).creuse(boite((0, -.50, -.54), (.055, .042, .03), .012), .01); fumis = []
    for ang in (-62, -84, -106): q, n = sur_axe(SWEAT, (0, 0), ang, -.53); fumis.append((q + n * .095, revolution([(-.155, .05), (-.150, .070), (.085, .070), (.095, .052), (.120, .052), (.130, .038), (.165, .034)], q + n * .095, unite((n[0] * .12, 1, n[2] * .12)), .008)))
    cuisse = Poche(jambe, (.42, -1.34, 0), (1, 0, -.15), (.155, .185, .070), droit=.7); lien = bande(JAMBE, -1.36, .040, .036, .015); masque = T_.nue.grossi(.030).taille(champ(lambda q: q[:, 1] - .020), .015); monture, verre = _lunettes(); cuir_, semelle = botte((-2.36, .300), .87, .97, .92, bourrelet=.050)
    return [
        Piece('peau', T_.forme, lambda p: fonce(peindre_visage(T_, 'B98362', '9A4A3C')(p), .45), .026, 'Head', place=1.1, cache=.020), Piece('masque', T_.poser(masque), _peindre_masque, .024, 'Head', place=1.7, cache=.03, detail=1.3), Piece('capuche', _capuche(), peindre_capuche, .026, 'Head', place=1.15, detail=1.25),
        Piece('monture', monture, lambda p: cuir(p, 'sangle', .5), .018, 'Head', cache=.02, place=1.1, detail=1.4), Piece('verre', verre, _peindre_verre, .016, 'Head', True, 2.6, detail=1.5),
        Piece('sweat', sweat, peindre_sweat, .034, place=1.1), Piece('poche', poche, _peindre_kangourou, .028), Piece('echarpe', echarpe, peindre_echarpe, .032, 'UpperTorso', place=1.1, detail=1.1), Piece('pan', pan, _peindre_pan, .028, 'UpperTorso', detail=1.1),
        Piece('brassard', brassard, _peindre_brassard, .028, double=True, place=1.1), Piece('gant', lever(M.gant(epais=.030, ample=.88)), peindre_gant, .026, double=True, place=1.2, detail=1.2),
        Piece('sangle', sangle, lambda p: couture(tissu(p, 'sangle'), np.abs((p.P - (0, .16, 0)) @ EN_BIAIS) - .046, p.P[:, 0] - p.P[:, 1], p.c['piqure'], .005, .045, .4), .026, 'UpperTorso', place=.7), Piece('capsules', union(*[f for *_, f in capsules]), _peindre_capsules([(c, a) for c, a, _ in capsules]), .015, 'UpperTorso', cache=.02),
        Piece('ceinture', ceinture, lambda p: couture(tissu(p, 'sangle'), np.abs(p.P[:, 1] + .50) - .045, np.arctan2(p.P[:, 0], -p.P[:, 2]) * .6, p.c['piqure'], .005, .045, .4), .026, place=.7), Piece('boucle', boucle, lambda p: metal(p, 'violet'), .016, 'LowerTorso', detail=1.3), Piece('fumis', union(*[f for _, f in fumis]), _peindre_fumis([c for c, _ in fumis]), .017, 'LowerTorso', cache=.03),
        Piece('cuisse', cuisse.forme, peindre_poche(cuisse, 'nuit_noire', 'equipe', 'acier'), .022, True, True), Piece('lien', lien, lambda p: tissu(p, 'sangle'), .024, double=True, place=.6), Piece('genou', genou, _peindre_genou, .026, double=True),
        Piece('pantalon', reunir(.08, bassin, jambe.double(.03)), peindre_jogging, .034, place=.95), Piece('basket', cuir_, _peindre_basket, .030, double=True, coupe=0, detail=1.15), Piece('semelle', semelle, _peindre_semelle_vive, .030, double=True, coupe=1, detail=1.2),
    ]


# ---------------------------------------------------------------- peinture
def _peindre_masque(p):
    """Tissu sombre, truffe et moustaches de chat tracées au pinceau."""
    q = T_.ici(p.P); g = sym(q); X = tissu(p, 'masque', .06); k = q[:, 2] < -.2; d = 9 * np.ones(p.n)
    for (x0, y0), (x1, y1) in (((.135, -.150), (.335, -.105)), ((.140, -.195), (.345, -.200)), ((.130, -.240), (.320, -.290))): u = np.clip(((g[:, 0] - x0) * (x1 - x0) + (g[:, 1] - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2), 0, 1); d = np.minimum(d, np.hypot(g[:, 0] - x0 - u * (x1 - x0), g[:, 1] - y0 - u * (y1 - y0) - .012 * np.sin(u * pi)) - .0095 * (1.15 - u))
    b = np.abs(np.hypot(g[:, 0] - .058, q[:, 1] + .200) - .058) + 9 * (q[:, 1] > -.200); d = np.minimum(d, b - .0085); d = np.minimum(d, np.maximum(np.abs(q[:, 0]) - .006, np.abs(q[:, 1] + .175) - .030)); n = np.hypot(q[:, 0] / 1.5, q[:, 1] + .135) - .026; X = vers(X, 'D9CCFA', .95 * k * pas(-d, -.004, .003)); return vers(X, p.c['equipe'], k * pas(-n, -.004, .004))


def peindre_capuche(p):
    """Molleton nuit, bord à la couleur de l'équipe, creux des oreilles clair, couture du milieu."""
    q = T_.ici(p.P); g = sym(q); X = tissu(p, 'nuit', .06); bord = OUVERTURE(q); X = vers(X, p.c['equipe'], pas(-bord, -.062, -.054)); X = fonce(X, .4 * trait(bord - .066, .010)); o = oeuf((.365, .665, -.105), (.095, .150, .070), rotation(z=-20))(g); X = vers(X, p.c['equipe'], .95 * pas(-o, -.016, -.006)); X = vers(X, p.c['nuit_noire'], .9 * (T_.nue(q) < .04)); return couture(fonce(X, .35 * trait(q[:, 0], .009) * (bord > .08)), np.where(bord > .08, np.abs(q[:, 0]) - .030, 9), q[:, 1] + q[:, 2], p.c['piqure'], .006, .045, .35)


def _peindre_verre(p):
    """Verre violet lumineux, pupille de chat, reflets."""
    q = T_.ici(p.P); R = axes(VERRES[1]); u = (q - VERRES[0]) @ R; x, y = u[:, 0], u[:, 1]; r = np.hypot(x, y); X = vers(plat('4B23A0', p.n), p.c['violet'], pas(-r - .45 * y, -.20, -.06)); X = vers(X, 'E3BFFF', .75 * trait(np.hypot(x, y + .035) - .045, .045)); f = (np.abs(x + .01) / .024) + (np.abs(y) / .100) ** 2; X = vers(X, '23104A', pas(-f, -1.15, -.85)); X = vers(X, 'FFFFFF', pas(-np.hypot((x + .065) * .8, y - .060), -.034, -.026)); return vers(X, 'FFFFFF', .7 * pas(-np.hypot(x - .070, y + .070), -.020, -.013)), .25


def peindre_sweat(p):
    """Molleton : bords côtelés, coutures, grand emblème dans le dos, bande de l'équipe aux épaules."""
    P, g = p.P, sym(p.P); X = tissu(p, 'nuit', .07); y = P[:, 1]; H = pendre(g); bras = lever(MANCHE)(g) < SWEAT(P); a = np.arctan2(P[:, 0], -P[:, 2]); X = fonce(X, .42 * trait(lever(MANCHE)(g) - SWEAT(P), .014)); bas = ~bras & (y < -.885); X = np.where(bas[:, None], p.uni('nuit_noire') * (.80 + .35 * np.abs(np.sin(a * 34)))[:, None], X); X = fonce(X, .5 * ~bras * trait(y + .880, .010))
    X = vers(X, p.c['equipe'], bras * (entre(H[:, 1], .27, .37, .005) + entre(H[:, 1], .215, .240, .004))); dos = (P[:, 2] > 0) & ~bras; d = embleme(p)(-(P[:, 0] - .27) / .235, (y - .24) / .235) * .235; X = vers(X, 'E9E4F6', .92 * dos * pas(-d, -.005, .005)); z = np.where((P[:, 2] < 0) & (y > -.98), np.abs(P[:, 0]), 9); X = vers(X, p.c['nuit_noire'], pas(-z, -.044, -.038)); return vers(X, p.uni('verre') * (.55 + .5 * (np.abs((y / .030) % 1 - .5) > .22))[:, None], pas(-z, -.015, -.011))


def _peindre_kangourou(p): d = polygone([(-.30, -.20), (.30, -.20), (.47, -.40), (.47, -.70), (-.47, -.70), (-.47, -.40)], .05, 'xy', -1)(p.P); return couture(tissu(p, 'nuit_noire', .07), d + .028, p.P[:, 0] + p.P[:, 1], p.c['piqure'], .006, .045, .55)
def peindre_echarpe(p): a = np.arctan2(p.P[:, 0], -p.P[:, 2]); t = np.abs(((p.P[:, 1] + .10 * np.cos(a)) * 26) % 1 - .5); return fonce(tissu(p, 'equipe', .08), .10 * pas(t, .30, .45))


def _peindre_pan(p):
    """Les deux pans de l'écharpe : tricot, deux bandes claires au bout."""
    x, y = p.P[:, 0], p.P[:, 1]; X = tissu(p, 'equipe', .08); bout = np.where(x < -.235, y + .84, y + .50); X = vers(X, 'F0ECFA', entre(bout, .090, .125, .005) + entre(bout, .155, .175, .004)); return fonce(X, .10 * pas(np.abs((y * 26) % 1 - .5), .30, .45))


def _peindre_brassard(p): H = p.H; y = H[:, 1] + .135; a = np.arctan2(H[:, 2], H[:, 0] - 1.43); X = cuir(p, 'equipe', .7); X = vers(X, p.c['equipe_noire'], entre(np.abs(y), .095, .118, .004)); X = fonce(X, .4 * trait(np.abs(y) - .122, .007)); d = embleme(p)(H[:, 2] / .080, y / .080) * .080; return vers(X, 'F3F1EA', .95 * pas(-d, -.004, .004) * (p.Hn[:, 0] > .3))
def _peindre_genou(p): d = GENOU(p.P); X = cuir(p, 'nuit_noire', .8); return vers(fonce(X, .4 * trait(d + .055, .010)), p.c['equipe'], .95 * pas(-d, .075, .083) * pas(np.abs(p.P[:, 1] + 1.81 + .3 * np.abs(p.P[:, 0] - .485)), .030, .022))


def _peindre_fumis(centres):
    def f(p): C = np.array(centres); k = np.stack([np.linalg.norm(p.P - c, axis=1) for c in C], 1).argmin(1); y = p.P[:, 1] - C[k, 1]; X = metal(p, 'acier'); X = np.where((y < .088)[:, None], metal(p, 'violet'), X); return vers(X, 'F0ECFA', entre(y, -.075, -.015, .004))
    return f


def _peindre_capsules(l):
    def f(p): C, A = np.array([c for c, _ in l]), np.array([a for _, a in l]); k = np.stack([np.linalg.norm(p.P - c, axis=1) for c in C], 1).argmin(1); t = ((p.P - C[k]) * A[k]).sum(1); X = np.where((t > .066)[:, None], metal(p, 'acier'), metal(p, 'violet')); return vers(X, p.c['sangle'], entre(t, -.052, .010, .004))
    return f


def peindre_jogging(p):
    """Jogging sombre, bande de l'équipe sur le côté."""
    P, g = p.P, sym(p.P); X = tissu(p, 'toile', .07); c = np.where(g[:, 0] > np.interp(P[:, 1], (-2.4, -1.83, -1.3, -.98), (.50, .48, .40, .32)), np.abs(P[:, 2]), 9); X = vers(X, p.c['equipe'], pas(-c, -.050, -.042)); X = fonce(X, .35 * trait(c - .052, .007)); return X


def _peindre_basket(p):
    """Basket montante : bout et languette à la couleur de l'équipe, lacets clairs."""
    X = peindre_botte(-2.36)(p); P = p.P; av = -P[:, 2]; y = P[:, 1] - SOL; return vers(X, p.c['violet'], .9 * entre(av + .55 * y, .10, .17, .005) * (y < .42) * (av < .42))
def _peindre_semelle_vive(p): y = p.P[:, 1] - SOL; X = peindre_semelle(p); return vers(X, 'F0ECFA', pas(y, .075, .080) * (y < .2))
