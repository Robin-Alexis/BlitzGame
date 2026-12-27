"""L'Ingénieur, « Zoé Boulon » : une mécanicienne sûre d'elle. Deux gros chignons bouclés, un tournevis planté dedans, combinaison moutarde nouée à la taille, bras gauche bardé d'un mécanisme, clé géante dans le dos."""
from personnages_corps import *

COMMUN = {'combi': 'E2A42E', 'combi_noire': 'A56E1C', 'creme': 'F3EAD6', 'cuir': '6E452E', 'cheveu': '43271F', 'acier': 'B4BDCB', 'acier_noir': '59627A', 'orange': 'EF7C2D', 'botte': '7E4E33', 'bout': '99A2B2', 'lacet': 'F3EAD6', 'piqure': 'F8DD9A', 'gomme': '3B343A', 'laiton': 'DDA541', 'ecran': '6FF2C2', 'noir': '2C2B33'}
PALETTES = {
    'Bleus': {**COMMUN, 'equipe': '2C67D4', 'equipe_noire': '1C438F'},
    'Rouges': {**COMMUN, 'equipe': 'CE2E36', 'equipe_noire': '861A25'},
}
TEINT, ROSE = 'AE7049', 'B8553D'

T_ = Tete(centre=(0, 1.60, -.02), e=1.07, large=.97, machoire=.87, menton=.88, nez=(1.04, .78, .92), oeil=(.184, .040, .140), ouvert=(.068, -.072), colere=.08, bouche=((-.160, -.252), (-.060, -.290), (.070, -.272), (.180, -.205)), levres=1.40, oreille=.85, cou=.24, joues=1.12, arcade=.55)
TORSE = fuseau([(-1.10, 0, 0, .56, .39, .42, 2.2), (-.90, 0, 0, .70, .44, .49, 2.2), (-.62, 0, 0, .62, .40, .41, 2.2), (-.36, 0, 0, .55, .37, .35, 2.2), (-.05, 0, 0, .60, .40, .36, 2.2), (.28, 0, 0, .70, .46, .40, 2.3), (.55, 0, .01, .75, .42, .42, 2.4), (.80, 0, .03, .61, .33, .36, 2.3), (1.00, 0, .04, .31, .26, .28, 2.1)], .06)
HAUT = TORSE.grossi(.035)
MANCHE = tube([(.68, .86, .01), (.94, .79, .01), (1.18, .64, 0), (1.34, .41, 0), (1.40, .18, 0)], (.23, .300, .335, .325, .325))
BRAS = tube([(1.28, .56, 0), (1.40, .20, 0), (1.43, .02, 0), (1.445, -.22, 0), (1.465, -.50, 0), (1.47, -.64, 0)], (.22, .225, .215, .22, .19, .18))
JAMBE = tube([(.36, -.98, 0), (.44, -1.36, 0), (.495, -1.83, -.02), (.50, -2.12, 0), (.50, -2.34, .01)], (.40, .395, .36, .39, .41))
HANCHES = TORSE.grossi(.060).taille(champ(lambda P: np.abs(P[:, 1] + .96) - .40), .02)
BAS = reunir(.09, HANCHES, JAMBE.double(.03))                  # le bas de la combinaison, sans ses plis
GENOU = polygone([(.31, -1.60), (.66, -1.56), (.72, -1.93), (.34, -1.98)], .05, 'xy', -1)
CHIGNON = np.array([.530, .500, .120])                         # le chignon de droite, repère du visage
TIRE = unite(CHIGNON - (0, .10, .06))                          # la direction dans laquelle les cheveux sont tirés
BOUCLES = [(CHIGNON + np.array(d) * (.235 + .03 * np.sin(i * 7.3)), .098 + .018 * np.sin(i * 4.1 + 1), np.array(d)) for i, d in enumerate(directions(34)) if np.dot(d, TIRE) > -.62]
CLE, SENS_CLE = np.array([.10, .34, .665]), rotation(z=-37)    # la clé dans le dos : son milieu, son repère (largeur, longueur, épaisseur)


def _tirebouchon(points, r, tour, tours, n=9):
    """Mèche en tire-bouchon le long d'une courbe."""
    q = courbe(np.array(points, float), 12); m = int(tours * n) + 1; t = np.linspace(0, len(q) - 1, m); c = np.stack([np.interp(t, np.arange(len(q)), q[:, i]) for i in range(3)], 1); a = np.linspace(0, 2 * pi * tours, m); return tube(c + tour * np.stack([np.cos(a), 0 * a, np.sin(a)], 1), np.interp(np.linspace(0, 1, m), (0, .15, .8, 1), (.5 * r, r, r, .25 * r)), 2)


def _cheveux():
    """Cheveux tirés en deux gros chignons bouclés, une mèche en tire-bouchon devant chaque oreille."""
    A, B = np.array([0, .45, .8, 1.05, 1.25, 1.5, 1.75, 2.1, 3.2]), np.array([.345, .315, .20, .03, -.10, .10, .08, -.18, -.24]); nu = T_.nue
    def f(q): a = np.arctan2(np.abs(q[:, 0]), -q[:, 2]); m = q[:, 1] - np.interp(a, A, B); return nu(q) + .030 - .074 * pas(m, -.012, .09)
    chignon = reunir(.030, boule(CHIGNON, .235), *[boule(c, r) for c, r, _ in BOUCLES]); meche = _tirebouchon([(.395, .245, -.300), (.480, .08, -.270), (.505, -.12, -.215), (.500, -.31, -.190)], .034, .030, 4.2)
    return T_.poser(Forme(f)), T_.poser(chignon), T_.poser(meche)


def _bandeau():
    """Large bandeau de tissu, du front à la nuque, noué derrière : deux bouts qui pendent."""
    c = T_.nue.grossi(.062).taille(champ(lambda q: np.abs((q[:, 1] - .300 + .42 * (q[:, 2] + .45)) / 1.08) - .066), .02); noeud = oeuf((0, -.150, .610), (.085, .070, .060)); a = ruban([(.02, -.15, .61), (.10, -.25, .66), (.16, -.40, .67)], (.030, .070, .085), .018, (1, .45, 0)); return T_.poser(c.fondu(noeud, .03).fondu(a.double(), .02))


def _cle():
    """La clé géante : tête ouverte en haut, anneau à six pans en bas, manche creusé."""
    six = polygone([(.118 * np.cos(a), -1.00 + .118 * np.sin(a)) for a in np.arange(6) * pi / 3], .01); manche = boite((0, .02, 0), (.092, .92, .050), .032).creuse(boite((0, -.02, .062), (.048, .56, .030), .02), .012); tete = rond((0, 1.02, 0), (0, 0, 1), .285, .068, .026).creuse(boite((.035, 1.26, 0), (.118, .285, .3), .03, rotation(z=-14)), .018); anneau = rond((0, -1.00, 0), (0, 0, 1), .215, .060, .024).creuse(six, .014)
    return reunir(.07, manche, tete).fondu(anneau, .06).creuse(six, .010)


def _mecanique():
    """Le mécanisme de l'avant-bras gauche (dessiné à droite, bras pendant) : gaine, deux colliers, deux vérins, une roue dentée, un petit écran."""
    colliers = bande(BRAS, .045, .042, .092, .022) | bande(BRAS, -.265, .042, .092, .022); verins = union(*[tube([(1.445, .045, .285 * s), (1.450, -.125, .290 * s)], .050, 2) | tube([(1.450, -.12, .290 * s), (1.452, -.265, .288 * s)], .028, 2) for s in (1, -1)])
    dents = Forme(lambda P: rond((1.735, .115, 0), (1, 0, 0), .140, .040, .010)(P) - .024 * np.tanh(3 * np.cos(np.arctan2(P[:, 2], P[:, 1] - .115) * 8))); axe = rond((1.755, .115, 0), (1, 0, 0), .050, .045, .012); boitier = boite((1.705, -.145, 0), (.062, .125, .135), .030)
    return bande(BRAS, -.110, .165, .040, .02), colliers.fondu(boitier, .02), verins, dents.creuse(rond((1.780, .115, 0), (1, 0, 0), .098, .020, .008), .006) | axe


def pieces():
    axe = lambda y: (float(np.interp(y, (-2.3, -1.83, -1.3, -.98), (.50, .495, .44, .36))), 0)
    jambe = plisser(JAMBE.taille(champ(lambda P: -2.27 - P[:, 1]), .04), axe, [([(-150, -2.02), (-90, -2.10), (-20, -2.05), (40, -2.08)], .036), ([(60, -2.00), (120, -2.08), (190, -2.03)], .036), ([(115, -1.70), (180, -1.79), (245, -1.72)], .036), ([(-75, -1.18), (-25, -1.30), (30, -1.36)], .030), ([(-60, -1.36), (-15, -1.47), (45, -1.50)], .026)], .07)
    bas = reunir(.09, HANCHES, jambe.double(.03)); ourlet = bande(JAMBE, -2.235, .080, .046, .035)
    manche = plisser(MANCHE, lambda y: (float(np.interp(y, (.20, .40, .62), (1.40, 1.34, 1.20))), 0), [([(-90, .56), (-20, .50), (40, .54)], .026), ([(-140, .46), (-70, .39), (-10, .42)], .026)], .06); haut = plisser(HAUT.taille(champ(lambda P: -.66 - P[:, 1]), .02), (0, 0), [([(-70, -.30), (-25, -.42), (20, -.38)], .026), ([(60, -.24), (95, -.36), (125, -.33)], .026), ([(110, -.36), (165, -.46), (215, -.38)], .028)], .07); haut = reunir(.085, haut, lever(manche.taille(champ(lambda P: .27 - P[:, 1]), .02)).double()); revers = lever(bande(MANCHE, .285, .055, .040, .03)); col = tore((0, .985, .035), (0, 1, -.16), .345, .056, 1.15)
    taille = plisser(bande(TORSE.grossi(.02), -.585, .080, .125, .080), (0, 0), [([(-150, -.52), (-95, -.60), (-40, -.56)], .030), ([(30, -.55), (85, -.62), (140, -.54)], .030), ([(150, -.62), (180, -.55), (215, -.60)], .028)], .05); noeud = oeuf((.01, -.600, -.600), (.130, .115, .085)).fondu(ruban([(.00, -.60, -.60), (-.12, -.78, -.625), (-.185, -1.04, -.595), (-.215, -1.36, -.555)], (.070, .118, .135, .145), .045, (1, .10, 0)), .04).fondu(ruban([(.02, -.60, -.60), (.15, -.76, -.625), (.235, -.96, -.595), (.300, -1.20, -.555)], (.070, .118, .135, .145), .045, (1, -.12, 0)), .04)
    ceinture = bande(BAS, -.900, .066, .052, .022); sac = Poche(BAS, (0, -1.06, 0), (1, 0, -.34), (.175, .185, .085), droit=.75); q, n = sac.c, sac.R; dans = lambda u, h, e=0.: q + n @ (u, sac.demi[1] + h, e); pied = unite(n[:, 1])
    pince = union(*[tube([dans(-.085 + .05 * s, -.10), dans(-.085 + .045 * s, .05), dans(-.085 + .095 * s, .19)], (.030, .034, .026), 4) for s in (1, -1)]); tourne = revolution([(-.10, .030), (.02, .030), (.03, .052), (.17, .056), (.20, .040), (.22, .03)], dans(.085, 0), pied, .008)
    m, nm = sur_axe(BAS, (0, 0), 118, -.90); m = m + nm * .135; marteau = tube([m + (0, .12, 0), m + (0, -.30, .02), m + (.01, -.72, .02)], (.034, .036, .046), 4), boite(m + (0, .14, 0), (.062, .070, .150), .018, axes(nm)).fondu(rond(m + (0, .14, 0) - np.cross(nm, (0, 1, 0)) * .17, np.cross(nm, (0, 1, 0)), .078, .050, .016), .015); passant = boite(m - (0, .02, 0) - nm * .04, (.075, .050, .085), .020, axes(nm))
    plaque = panneau(HAUT, polygone([(-.36, .72), (.36, .72), (.30, -.22), (-.30, -.22)], .10, 'xy', 1), .055, .03); brides = union(*[boite((0, y, 0), (.135, .060, .088), .024) for y in (-.33, .22)]).pose(CLE, SENS_CLE); bretelles = panneau(HAUT, polygone([(.35, 1.4), (.46, 1.4), (.53, .40), (1.20, -.06), (1.20, -.19), (.42, .32)], .02).double(), .046, .02)
    cheveux, chignon, meche = _cheveux(); o = T_.centre + T_.e * CHIGNON * (-1, 1, 1); plante = unite((-.62, .70, -.18)); tournevis = revolution([(.20, .020), (.40, .020), (.415, .050), (.43, .060), (.62, .066), (.66, .050), (.68, .030)], o, plante, .008); gaine, colliers, verins, roue = (lever(x).miroir() for x in _mecanique()); elast = T_.poser(tore(CHIGNON - TIRE * .215, TIRE, .150, .048)); ecrou = T_.poser(rond((.512, -.205, .030), (1, 0, .25), .056, .020, .008, .026)); cuir_, semelle = botte((-2.16, .335), .94, .95, 1.0, bourrelet=.040)
    return [
        Piece('peau', T_.forme, peindre_visage(T_, TEINT, ROSE, 'B2473F', '1E1110', .34, _visage), .022, 'Head', place=2.5, detail=2.1), Piece('oeil', T_.globe, peindre_oeil(T_, 'A5642B', grand=.56), .020, 'Head', True, 3.4, detail=1.9), Piece('sourcil', sourcil(T_, ((.080, .190), (.175, .246), (.280, .244), (.365, .182)), .034, .021), lambda p: poils(p, 'cheveu', (1, .25, 0), .2), .012, 'Head', True, 1.6, detail=1.6),
        Piece('cheveux', cheveux, _peindre_tires, .027, 'Head', place=1.2, detail=1.1), Piece('chignon', chignon, _peindre_boucles, .026, 'Head', True, 1.5, detail=1.45), Piece('meche', meche, lambda p: poils(p, 'cheveu', (0, 1, 0), .5, 18, .3, '9C5C3C'), .013, 'Head', True, cache=.02, detail=.9), Piece('elastique', elast, lambda p: cuir(p, 'orange', .4), .020, 'Head', True, .8), Piece('bandeau', _bandeau(), _peindre_bandeau, .023, 'Head', place=1.1, detail=1.1), Piece('ecrou', ecrou, lambda p: metal(p, 'laiton'), .011, 'Head', True, cache=.02), Piece('tournevis', tournevis, lambda p: _peindre_manche((p.P - o) @ plante, p, .41), .015, 'Head', cache=.03, detail=1.1),
        Piece('haut', haut, peindre_tshirt, .034, place=1.1), Piece('col', col, lambda p: tissu(p, 'creme'), .024, 'UpperTorso', place=.8), Piece('revers', revers, lambda p: couture(tissu(p, 'creme'), p.H[:, 1] - .285, np.arctan2(p.H[:, 2], p.H[:, 0] - 1.38) * .36, p.c['equipe'], .007, .05, .7), .026, double=True, place=.8), Piece('bras', lever(BRAS), peindre_peau(TEINT, ROSE), .028, double=True, place=.9), Piece('gant', lever(M.gant(epais=.030, ample=.90)), peindre_gant, .026, double=True, place=1.2, detail=1.2),
        Piece('gaine', gaine, lambda p: _rayer(p), .024, 'LeftLowerArm', cache=.03), Piece('colliers', colliers, _peindre_colliers, .020, 'LeftLowerArm', cache=.03, place=1.6, detail=1.2), Piece('verins', verins, _peindre_verins, .016, 'LeftLowerArm', cache=.02), Piece('roue', roue, lambda p: metal(p, 'laiton'), .014, 'LeftLowerArm', cache=.02, place=1.2, detail=1.2),
        Piece('bas', bas, peindre_combi, .035, place=.95), Piece('ourlet', ourlet, lambda p: couture(tissu(p, 'creme'), np.abs(p.P[:, 1] + 2.235) - .052, np.arctan2(p.P[:, 2], p.P[:, 0] - .5) * .42, p.c['combi_noire'], .007, .05, .6), .028, double=True, place=.8), Piece('genou', panneau(JAMBE, GENOU, .046, .03), _peindre_piece_cousue, .026, double=True, place=.9), Piece('taille', taille, lambda p: tissu(p, 'combi', .07), .030, place=.9), Piece('noeud', noeud, _peindre_noeud, .026, detail=1.1),
        Piece('ceinture', ceinture, lambda p: couture(cuir(p, 'cuir', .9), np.abs(p.P[:, 1] + .900) - .047, np.arctan2(p.P[:, 0], -p.P[:, 2]) * .7, p.c['piqure'], .006, .045, .6), .026, 'LowerTorso', place=.7), Piece('sac', sac.forme, peindre_poche(sac, 'cuir', 'cuir'), .023, True, True), Piece('pince', pince, lambda p: cuir(p, 'orange', .3), .014, 'LowerTorso', True, cache=.02), Piece('tourne', tourne, lambda p: _peindre_manche((p.P - dans(.085, 0)) @ pied, p, .025, 'equipe'), .014, 'LowerTorso', True, cache=.02), Piece('manche', marteau[0], lambda p: cuir(p, 'B9834F', .4), .018, 'LowerTorso', cache=.03), Piece('marteau', marteau[1], lambda p: metal(p, 'acier'), .016, 'LowerTorso', cache=.03, detail=1.2), Piece('passant', passant, lambda p: cuir(p, 'cuir', .9), .020, 'LowerTorso', cache=.03),
        Piece('plaque', plaque, _peindre_plaque, .028, 'UpperTorso', place=.8), Piece('bretelles', bretelles, lambda p: cuir(p, 'cuir', .9), .024, 'UpperTorso', place=.7), Piece('cle', _cle().pose(CLE, SENS_CLE), _peindre_cle, .023, 'UpperTorso', place=1.2, cache=.03, detail=1.15), Piece('brides', brides, lambda p: cuir(p, 'cuir', .9), .022, 'UpperTorso', cache=.03, place=.8),
        Piece('botte', cuir_, peindre_botte(-2.16), .030, double=True, coupe=0, detail=1.15), Piece('semelle', semelle, peindre_semelle, .030, double=True, coupe=1, detail=1.25),
    ]


# ---------------------------------------------------------------- peinture
def _visage(p, q, X):
    """Taches de rousseur, trait de crayon au coin de l'oeil, cheveux fins au bord du front, trace de cambouis sur la joue."""
    g = sym(q); k = q[:, 2] < -.2; u = g - T_.oeil; t = bruit(q, 32, 1, g=3); X = vers(X, '6A3820', .75 * k * pas(t, .66, .73) * np.exp(-((g[:, 0] - .19) / .16) ** 2 - ((q[:, 1] + .070) / .060) ** 2)); aile = np.abs((u[:, 1] - .050) - .40 * (u[:, 0] - .122)) - .013 * pas(.205 - u[:, 0], 0, .07); X = vers(X, '1E1110', .9 * (q[:, 2] < -.25) * pas(-aile, -.002, .005) * entre(u[:, 0], .110, .190, .006))
    x, y = q[:, 0] - .315, q[:, 1] + .150; s = np.maximum(np.exp(-((x + .35 * y) / .030) ** 2 - ((y - .01) / .085) ** 2), .85 * np.exp(-((x - .060 + .35 * y) / .022) ** 2 - ((y - .02) / .060) ** 2)); return vers(X, p.c['noir'], .62 * k * pas(s + .5 * (bruit(q, 22, 3, g=8) - .5), .35, .70))


def _peindre_tires(p):
    """Cheveux lissés vers chaque chignon, raie au milieu."""
    q = T_.ici(p.P); g = sym(q); v = g - CHIGNON; R = axes(TIRE); a = np.arctan2(v @ R[:, 1], v @ R[:, 0]); X = poils(p, 'cheveu', (a, np.linalg.norm(v, axis=1)), .45, 24, .26, '8E5438'); return vers(X, '8A5638', .75 * trait(q[:, 0], .0095) * pas(q[:, 1], .30, .36))


def _peindre_boucles(p):
    """Chaque boucle est une spirale : brins clairs, creux sombres."""
    g = sym(T_.ici(p.P)); C, R, D = (np.array([b[i] for b in BOUCLES]) for i in range(3)); k = (np.linalg.norm(g[:, None] - C[None], axis=2) - R).argmin(1); v = unite(g - C[k]); c = np.clip((v * D[k]).sum(1), -1, 1); x = unite(np.cross(D[k], (.3, 1, .2))); y = np.cross(D[k], x); a = np.arctan2((v * y).sum(1), (v * x).sum(1)); s = np.sin(a + np.arccos(c) * 9); X = p.uni('cheveu') * (.86 + .24 * s + .20 * (bruit(p.P, 14, 2, g=3) - .5))[:, None]; return vers(X, '9C5C3C', .55 * pas(s, .35, 1.) * pas(p.L, .45, .95))


def _peindre_bandeau(p): q = T_.ici(p.P); d = np.abs((q[:, 1] - .300 + .42 * (q[:, 2] + .45)) / 1.08); X = tissu(p, 'equipe', .07); return vers(X, p.c['creme'], .95 * entre(d, .036, .050, .003) * (q[:, 2] < .56))


def _peindre_manche(t, p, bord, couleur='orange'):
    """Tournevis : lame d'acier, manche de couleur à bandes noires (t = place le long de l'outil, bord = où commence le manche)."""
    X = np.where((t < bord)[:, None], metal(p, 'acier'), cuir(p, couleur, .3)); return vers(X, p.c['noir'], .9 * entre(t, bord + .055, bord + .080, .004) + .9 * entre(t, bord + .165, bord + .190, .004))


def peindre_tshirt(p):
    """Maillot à la couleur de l'équipe, grand emblème sur la poitrine."""
    P, g = p.P, sym(p.P); X = tissu(p, 'equipe', .06); b = lever(MANCHE)(g) - HAUT(P); X = fonce(X, .38 * trait(b, .012)); d = embleme(p)(-P[:, 0] / .245, (P[:, 1] - .30) / .245) * .245; return vers(X, p.c['creme'], .95 * (P[:, 2] < 0) * (b > 0) * pas(-d, -.005, .005))


def peindre_combi(p):
    """Toile moutarde : couture double sur le côté, poches de derrière, usure aux genoux."""
    P, g = p.P, sym(p.P); X = tissu(p, 'combi', .08); y = P[:, 1]; c = np.where(g[:, 0] > np.interp(y, (-2.4, -1.83, -1.3, -.98), (.50, .495, .44, .36)), P[:, 2], 9); X = fonce(X, .30 * trait(c, .009)); X = couture(X, np.abs(c) - .030, y, p.c['piqure'], .006, .045, .6); X = fonce(X, .32 * trait(np.where(np.abs(y + .9) < .32, P[:, 0], 9), .009))
    q = np.maximum(np.abs(g[:, 0] - .37) - .165, np.abs(y + 1.14) - .150); X = np.where(((q < 0) & (P[:, 2] > 0))[:, None], X * .93, X); X = couture(fonce(X, .35 * trait(q, .008) * (P[:, 2] > 0)), np.where(P[:, 2] > 0, q + .024, 9), g[:, 0] + y, p.c['piqure'], .006, .042, .7); return vers(X, p.c['combi_noire'], .30 * pas(bruit(P, 3.0, 3, g=12), .58, .80))


def _peindre_piece_cousue(p): d = GENOU(p.P); X = tissu(p, 'equipe', .09); return couture(fonce(X, .25 * trait(d + .004, .012)), d + .030, p.P[:, 0] + p.P[:, 1], p.c['creme'], .010, .070, .95)


def _peindre_noeud(p):
    """Les manches nouées : poignets plus sombres, un bouton."""
    x, y = p.P[:, 0], p.P[:, 1]; bout = np.where(x < 0, y + 1.36, y + 1.20); X = tissu(p, 'combi', .08); X = vers(X, p.c['combi_noire'], pas(-bout, -.120, -.112)); return couture(X, bout - .100, x, p.c['piqure'], .006, .042, .7)


def _peindre_plaque(p): d = polygone([(-.36, .72), (.36, .72), (.30, -.22), (-.30, -.22)], .10, 'xy', 1)(p.P); return couture(cuir(p, 'cuir', .8), d + .040, p.P[:, 0] + p.P[:, 1], p.c['piqure'], .007, .050, .7)


def _peindre_cle(p):
    """Acier brossé, creux du manche à la couleur de l'équipe, taille gravée sur la tête."""
    q = (p.P - CLE) @ SENS_CLE; X = metal(p, 'acier', (1, .15, 1)); c = boite((0, -.02, .062), (.048, .56, .030), .02)(q); X = vers(X, p.c['equipe'], .9 * (c < .008) * (q[:, 2] > 0)); r = np.hypot(q[:, 0], q[:, 1] - 1.02); X = fonce(X, .35 * trait(r - .245, .008) * (np.abs(q[:, 2]) > .05)); return vers(X, p.uni('acier') * .42, .8 * mot('36', q[:, 0], q[:, 1] - .85, .13) * (q[:, 2] > .05))


def _droite(p): return Point(p.P * (-1, 1, 1), p.N * (-1, 1, 1), p.L, p.c, p.equipe)   # une pièce du bras gauche, vue comme si elle était à droite


def _rayer(p): h = _droite(p).H; X = cuir(p, 'noir', .5); return fonce(X, .35 * pas(np.abs((h[:, 1] / .042) % 1 - .5), .30, .42))


def _peindre_colliers(p):
    """Colliers d'acier vissés, boîtier orange, écran vert où court une courbe."""
    d = _droite(p); h = d.H; x, y, z = h[:, 0] - 1.705, h[:, 1] + .145, h[:, 2]; X = metal(d, 'acier_noir'); b = (np.abs(y) < .135) & (np.abs(z) < .145) & (x > -.03); X = np.where(b[:, None], cuir(d, 'orange', .5), X); e = np.maximum(np.abs(y) - .080, np.abs(z) - .092); dessus = d.Hn[:, 0] > .6; X = vers(X, p.c['noir'], b * dessus * pas(-e, -.014, -.008)); G = vers(plat('0F4A40', p.n), '1C7A66', pas(np.abs((y / .040) % 1 - .5), .42, .48) + pas(np.abs((z / .040) % 1 - .5), .42, .48)); s = y - .030 * np.sin(z * 55) * np.exp(-(z / .06) ** 2) * 1.6; G = vers(G, p.c['ecran'], pas(.012 - np.abs(s), -.004, .004)); X = np.where((b & dessus & (e < 0))[:, None], G, X)
    vis = np.minimum(np.abs(h[:, 1] - .045), np.abs(h[:, 1] + .265)); a = np.arctan2(h[:, 2], h[:, 0] - 1.44); r = np.hypot(((a / (pi / 4)) % 1 - .5) * (pi / 4) * .30, vis); return vers(X, p.uni('acier') * 1.1, .9 * ~b * pas(-r, -.022, -.016))


def _peindre_verins(p): d = _droite(p); return np.where((d.H[:, 1] < -.122)[:, None], metal(d, 'acier'), metal(d, 'combi'))
