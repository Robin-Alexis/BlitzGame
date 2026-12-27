"""Le Soldat, « Malo » : vétéran de l'infanterie. Casque d'acier éraflé, lunettes de poussière, veste de campagne aux manches retroussées, marinière dans
l'encolure, foulard, brêlage de cuir et de toile, guêtres. Mâchoire carrée, barbe courte ; un pansement, une cicatrice au sourcil, une éraflure à la joue."""
import personnages as M
from personnages import Piece, SOL
from personnages_tenue import *
from personnages_visage import *

OSSATURE = O = M.Ossature()
COMMUN = {'peau': 'CF9264', 'poil': '452E20', 'sourcil': '35221A', 'cicatrice': 'F5CFAF', 'plaie': 'C9543F', 'acier': '475A50', 'eclat': 'C3D0C0', 'doublure': '4A2F1F', 'cuir': '65321D', 'cuir_noir': '46281B', 'laiton': 'D2A040', 'verre': '8FB3B8',
          'kaki': '978250', 'genou': '7F6A40', 'toile': 'A79C63', 'toile_noire': '7C7343', 'guetre': 'C9B783', 'botte': '62351F', 'lacet': '33231A', 'gomme': '2E2620', 'fil': 'EAD9A6', 'raye': 'F4EDDB', 'bande': '22396B',
          'sac': '9C8D4E', 'laine': '64798C', 'laine_noire': '38465A', 'bois': 'BC7F42', 'radio': '3C4640', 'sparadrap': 'EBCB9F', 'boucle': 'A9B3B4'}
PALETTES = {'Bleus': {**COMMUN, 'veste': '3C659B', 'veste_noire': '2D4D78', 'foulard': '1C62D2', 'equipe': '2F7DE8', 'encre': '1F4A66'},
            'Rouges': {**COMMUN, 'veste': '9C3B2B', 'veste_noire': '6F2A20', 'foulard': 'D3222A', 'equipe': 'DE352E', 'encre': '5B2A2E', 'bande': '4A2420'}}
T_ = Visage(machoire=.94)

# Corps sous les vêtements : (hauteur, centre x, centre z, demi-largeur, avant, arrière, carrure)
TAILLE = -.27   # hauteur du ceinturon
BUSTE = fuseau([(-.64, 0, 0, .535, .380, .400, 2.4), (-.47, 0, 0, .500, .360, .375, 2.4), (TAILLE, 0, 0, .446, .322, .315, 2.4), (-.09, 0, 0, .505, .370, .338, 2.5), (.15, 0, -.005, .592, .422, .368, 2.5), (.45, 0, -.005, .660, .445, .398, 2.6),
                (.70, 0, .01, .665, .388, .400, 2.6), (.88, 0, .03, .530, .300, .345, 2.4), (1.00, 0, .045, .340, .235, .275, 2.2), (1.08, 0, .05, .240, .190, .220, 2.1)], .05)
MANCHE = tube([(.42, .862, .03), (.632, .790, .01), (.752, .585, 0), (.838, .30, 0), (.892, .04, 0)], (.150, .212, .222, .208, .200))
BRAS = tube([(.80, .42, 0), (.866, .15, 0), (.900, .02, .012), (.925, -.16, -.008), (.950, -.36, -.004), (.970, -.55, 0), (.98, -.72, 0)], (.160, .146, .138, .150, .132, .102, .088))
JAMBE = tube([(.250, -.54, .02), (.300, -.88, .01), (.335, -1.30, -.01), (.355, -1.62, -.03), (.360, -1.76, -.03), (.365, -2.00, .03), (.370, -2.22, .038), (.372, -2.34, .032)], (.270, .280, .240, .210, .206, .220, .224, .198))
DECOLLETE = polygone([(0, .36), (.235, .95), (.30, 1.35), (-.30, 1.35), (-.235, .95)], .025, 'xy', -1)


# ---------------------------------------------------------------- casque et visage (repère du visage)
def _rebord(q): return q[:, 1] - (.070 - .235 * q[:, 2] - .030 * np.exp(-((q[:, 2] - .10) / .25) ** 2))   # hauteur au-dessus du bord du casque


def _casque():
    """Casque rond et profond, en acier embouti, bord évasé et roulé tout autour, creux dessous."""
    dome = oeuf((0, 0, 0), (.525, .515, .598)); bol = Forme(lambda q: dome(np.stack([q[:, 0], np.maximum(q[:, 1] - .205, 0), q[:, 2] - .042], 1)))
    evase = lambda q: (.058 + .020 * pas(-q[:, 2], .1, .5)) * np.exp(-np.clip(_rebord(q), 0, 1) / .062); dehors = bol.grossi(evase); coque = dehors.taille(champ(lambda q: -_rebord(q)), .010).creuse(dehors.grossi(-.034), .010)
    return dehors, coque.fondu(Forme(lambda q: np.hypot(dehors(q) + .010, _rebord(q) - .008) - .023), .014)


BARBE = Barbe(T_, ((0, .30, .52, .80, 1.08, 1.30, 1.48, 3.2), (-.335, -.318, -.292, -.236, -.135, .02, .34, .34)), ((-.40, -.10, .06, .22, .46), (-.66, -.52, -.37, -.24, -.17)))
CICATRICE = ((.262, .216), (.238, .150), (.212, .070))                                                       # une ligne vue de face
ERAFLURE = (((.236, -.098), (.292, -.130)), ((.222, -.124), (.296, -.164)), ((.232, -.156), (.276, -.180)))
BOL, CASQUE = _casque()
LUNETTES = [(np.array([c * .114, .418, -.500]), unite((c * .20, .34, -1))) for c in (1, -1)]


def _tete():
    sourcils = sourcil(T_, ((.064, .094), (.060, .134), (.110, .156), (.180, .173), (.245, .166), (.322, .104), (.236, .131), (.170, .134), (.110, .118))).double()
    masque = union(*[revolution([(-.09, .126), (-.02, .122), (.016, .114), (.024, .102)], c, a, .010) for c, a in LUNETTES]).fondu(oeuf((0, .400, -.535), (.050, .042, .040)), .030)
    cercles = union(*[rond(c + a * .036, a, .106, .024, .012, .080) for c, a in LUNETTES]); verres = union(*[rond(c + a * .038, a, .090, .012, .008) for c, a in LUNETTES])
    elastique = BOL.grossi(.020).taille(champ(lambda q: np.abs(q[:, 1] - .405 + .10 * (q[:, 2] + .45)) - .040), .010).taille(champ(lambda q: np.where(q[:, 2] < 0, .195 - np.abs(q[:, 0]), -1.)), .01)   # elle va jusqu'à la monture
    jugulaire = ruban([(.492, .12, -.02), (.502, -.03, -.035), (.486, -.20, -.035), (.456, -.37, -.020)], .034, .017, (0, .15, 1)).double()
    joue, dehors = poser_sur(T_.nue, (-.205, -.088, 0), (-.16, 0, -1)); pansement = T_.nue.grossi(.012).taille(boite(joue, (.078, .030, .07), .014, axes(dehors) @ rotation(z=-24)), .006)
    dedans = BOL.grossi(.004).taille(champ(lambda q: .18 - _rebord(q)), .01)   # sous le casque, personne ne voit
    pose = T_.poser
    return [
        Piece('peau', T_.forme, peindre_visage(T_, extra=_blessures), .012, 'Head', place=4., detail=2.6, corps=True), Piece('sous_casque', pose(dedans), None, .040),
        Piece('oeil', T_.globe, peindre_oeil(T_, '5E7C74'), .012, 'Head', True, 6., detail=2.4),
        Piece('sourcil', sourcils, peindre_sourcil(T_, 'sourcil', _cicatrice), .010, 'Head', place=3., cachant=False, detail=2.4), Piece('barbe', BARBE.forme, BARBE.peindre('poil'), .012, 'Head', place=2.6, detail=2., corps=True),
        Piece('sparadrap', pose(pansement), lambda p: _peindre_sparadrap(p, joue, axes(dehors) @ rotation(z=-24)), .008, 'Head', place=4., cachant=False, detail=3.2),
        Piece('casque', pose(CASQUE), peindre_casque, .013, 'Head', place=1.8, detail=1.5, corps=lambda P: _rebord(T_.ici(P)) > .14), Piece('masque', pose(masque), lambda p: cuir(p, 'cuir_noir', .8), .016, 'Head', place=1.8, detail=1.5),
        Piece('cercles', pose(cercles), lambda p: metal(p, 'laiton', 'E8CB82', use=.5), .010, 'Head', place=2., detail=2.4), Piece('verres', pose(verres), peindre_verre, .016, 'Head', place=2.4, detail=1.8), Piece('elastique', pose(elastique), peindre_elastique, .012, 'Head', place=1.3),
        Piece('jugulaire', pose(jugulaire), lambda p: cuir(p, 'cuir_noir', .3), .010, 'Head')]


# ---------------------------------------------------------------- veste, encolure
def _veste():
    pinces = [([(a, -.19), (a * .92 + 3, -.06), (a * .84 + 4, .10)], g) for a, g in ((-62, .022), (-40, .028), (-17, .022), (14, .024), (36, .028), (60, .022), (118, .024), (146, .026), (174, .020), (203, .026), (236, .024))]
    pinces += [([(a, -.37), (a * 1.04, -.49), (a * 1.05, -.61)], .020) for a in (-70, -42, -14, 18, 46, 74, 110, 142, 178, 214, 246)]
    pinces += [([(s * 72, .56), (s * 52, .50), (s * 30, .47)], .026) for s in (1, -1)] + [([(s * 70, .40), (s * 50, .31), (s * 26, .27)], .022) for s in (1, -1)] + [([(180 - s * 74, .62), (180 - s * 45, .50), (180 - s * 16, .46)], .026) for s in (1, -1)]
    corps = plisser(BUSTE, (0, 0), pinces, .050); axe = lambda y: (float(np.interp(y, (.10, .30, .60, .84), (.88, .838, .755, .64))), 0)
    manche = plisser(MANCHE.taille(champ(lambda P: .10 - P[:, 1]), .02), axe, [([(-140, .29), (-80, .22), (-20, .26)], .024), ([(0, .32), (60, .25), (130, .28)], .024), ([(-60, .47), (0, .40), (50, .42)], .022), ([(70, .55), (130, .46), (190, .50)], .024), ([(160, .32), (200, .25), (250, .30)], .022)], .045)
    return reunir(.12, corps, O.lever(manche).double()), O.lever(bande(MANCHE, .115, .072, .034, .030))


def _col(veste):
    """Col ouvert, revers rabattus sur la poitrine, retombée derrière la nuque."""
    revers = panneau(BUSTE, polygone([(.012, .335), (.235, .90), (.285, 1.10), (.470, .930), (.452, .790), (.372, .800), (.392, .715), (.115, .325)], .018, 'xy', -1).double(), .052, .022)
    pied = tore((0, 1.045, .060), (0, 1, -.30), .304, .040, 1.9).taille(champ(lambda P: -.17 - P[:, 2] + .4 * (P[:, 1] - 1.0)), .03)
    tombant = BUSTE.grossi(.058).taille(champ(lambda P: np.hypot(P[:, 0] / .455, (P[:, 2] - .06) / .375) * .4 - .4), .025).taille(champ(lambda P: np.maximum(.80 - P[:, 1], -.10 - P[:, 2])), .03)
    return reunir(.03, revers, pied.fondu(tombant, .05))


def _foulard():
    c, h = np.array([0, 1.010, -.030]), unite((0, 1, -.24)); anneau = tore(c, h, .258, .072, 1.15)
    def torsade(P):   # le tissu est roulé : des plis en biais tout autour
        Q = P - c; y = Q @ h; a = np.arctan2(Q[:, 0], -Q[:, 2]); f = np.arctan2(y, np.hypot(Q[:, 0], Q[:, 2]) - .258); return .016 * (np.abs(np.sin(a * 3.5 + f * 1.5 + .5 * np.sin(a * 2 + 1))) ** .7 - .55)
    tour = anneau.grossi(torsade)
    noeud = oeuf((-.035, .845, -.365), (.074, .058, .060)); a = ruban([(-.05, .84, -.385), (-.085, .72, -.440), (-.135, .59, -.478), (-.170, .47, -.500)], (.030, .078, .088, .022), .024, (1, -.25, 0)); b = ruban([(-.01, .84, -.385), (.030, .74, -.440), (.055, .64, -.470), (.060, .55, -.488)], (.028, .068, .070, .020), .023, (1, .2, 0))
    return reunir(.03, tour, noeud, a, b)


# ---------------------------------------------------------------- brêlage
def _place_bretelle(P):
    """Milieu des bretelles : presque droites devant, rapprochées dans le dos."""
    d = pas(P[:, 2], -.10, .14); return (1 - d) * np.interp(P[:, 1], (TAILLE, .40, 1.), (.215, .300, .345)) + d * np.interp(P[:, 1], (TAILLE, .20, .70, 1.), (.110, .160, .300, .345))


def pieces():
    veste, revers = _veste(); ouverte = veste.creuse(DECOLLETE, .012); ceinture = bande(BUSTE, TAILLE, .088, .046, .016); dehors = BUSTE.grossi(.02)
    bretelles = BUSTE.grossi(.034).taille(champ(lambda P: np.abs(np.abs(P[:, 0]) - _place_bretelle(P)) - .058), .012).taille(champ(lambda P: TAILLE + .02 - P[:, 1]), .02)
    passants = union(*[boucle(q + n * .030, axes(n), (.080, .036), .011) for q, n in (poser_sur(BUSTE, (.262, .06, 0), (0, 0, -1)), poser_sur(BUSTE, (.150, .02, 0), (0, 0, 1)))]).double()
    cartouches = [Poche(ceinture, (x, TAILLE - .015, 0), (np.sin(a), 0, -np.cos(a)), (.082, .118, .058), droit=.9, sort=.80) for x, a in ((.19, 0), (.10, .84))]
    boucle_ = boucle(np.array([0, TAILLE, -.386]), np.eye(3) * (1, 1, -1), (.088, .072), .017)
    haches = [Poche(BUSTE.grossi(.012), (.385, .215, 0), (.18, 0, -1), (.118, .125, .030), droit=.5)]
    g, no = poser_sur(BUSTE, (0, TAILLE - .11, 0), (.92, 0, .52)); Rg = axes(no * (1, 0, 1)); cg = g + no * .085; gourde = coussin(cg + (0, -.045, 0), (.138, .168, .088), (2.8, 2.6), Rg); goulot = rond(cg + (0, .145, 0), (0, 1, 0), .036, .040, .010); bouchon = rond(cg + (0, .195, 0), (0, 1, 0), .046, .028, .010)
    sangle_g = gourde.grossi(.014).taille(champ(lambda P: np.abs(np.abs((P - cg) @ Rg[:, 0]) - .062) - .022), .008)
    radio = Poche(BUSTE.grossi(.034), (-.330, .640, 0), (0, 0, -1), (.074, .128, .044), rabat=.18, droit=.95, n=(8, 5)); c = radio.c; antenne = tube([c + (-.048, .10, .010), c + (-.078, .30, .03), c + (-.110, .56, .07)], (.017, .011, .009)).fondu(boule(c + (-.111, .57, .071), .016), .008); molette = rond(c + (.030, .140, .005), (0, 1, 0), .024, .022, .006)
    fil = tube([c + (.045, -.125, -.01), c + (.075, -.23, -.02), c + (.035, -.34, .0), c + (.090, -.46, .015), c + (.065, -.62, .03)], .013)
    # bas du corps
    plis_j = [([(118, -1.66), (180, -1.715), (242, -1.66)], .034), ([(110, -1.82), (180, -1.86), (250, -1.81)], .034), ([(130, -1.52), (185, -1.56), (236, -1.51)], .030), ([(-85, -.90), (-35, -1.05), (20, -1.13)], .036), ([(-78, -1.07), (-28, -1.22), (30, -1.29)], .032),
              ([(75, -.95), (120, -1.09), (178, -1.18)], .034), ([(-150, -.99), (-178, -1.11), (-215, -1.18)], .034), ([(-70, -1.36), (-20, -1.44), (32, -1.43)], .028)]
    plis_j += [([(-175, -2.05), (-100, -2.13), (-15, -2.09)], .034), ([(-45, -2.02), (35, -2.12), (110, -2.07)], .036), ([(85, -2.09), (150, -2.14), (215, -2.07)], .034), ([(-120, -1.93), (-50, -1.99), (25, -1.95)], .028), ([(60, -1.95), (130, -2.00), (205, -1.95)], .028)]
    axe = lambda y: (float(np.interp(y, (-2.34, -1.76, -1.30, -.88, -.54), (.372, .360, .335, .300, .250))), 0); jambe = plisser(JAMBE, axe, plis_j, .048)
    piece_g = polygone([(.215, -1.53), (.510, -1.53), (.535, -1.74), (.505, -1.95), (.225, -1.95), (.190, -1.74)], .05, 'xy', -1); jambe = jambe.grossi(lambda P: .008 * pas(-piece_g(P), -.006, .030))
    bassin = fuseau([(-1.06, 0, .01, .28, .20, .24, 2.2), (-.94, 0, .01, .43, .285, .325, 2.3), (-.77, 0, 0, .478, .330, .362, 2.4), (-.62, 0, 0, .468, .322, .348, 2.4), (-.45, 0, 0, .435, .300, .315, 2.4), (-.29, 0, 0, .38, .270, .265, 2.4)], .05)
    fente = champ(lambda P: np.where(P[:, 1] < -1.05, .030 - np.abs(P[:, 0]), -.5)); pantalon = reunir(.07, bassin, jambe.taille(Forme(lambda P: .014 - P[:, 0]), .03).double())
    cargo = Poche(jambe, (.33, -1.17, .02), (1, 0, .05), (.150, .175, .050), droit=.7, sort=.50); guetre = Guetre(O); soulier = Brodequin(O)
    maillot = BUSTE.grossi(-.022).taille(DECOLLETE.grossi(.05), .02).taille(champ(lambda P: P[:, 1] - .955), .02); col = _col(veste)
    epaulette = veste.grossi(.020).taille(polygone([(.34, -.075), (.70, -.062), (.745, .012), (.70, .085), (.34, .098)], .02, 'xz').double() & champ(lambda P: .5 - P[:, 1]), .012)
    muscles = BRAS.fondu(tube([(.842, .12, -.060), (.880, -.09, -.088), (.930, -.34, -.052)], (.060, .078, .045)), .06).fondu(oeuf((.912, .02, .120), (.050, .075, .046)), .05).fondu(tube([(.965, .05, .040), (1.015, -.15, .022), (.996, -.42, .006)], (.045, .066, .036)), .055)
    return [
        *_tete(), Piece('foulard', _foulard(), peindre_foulard, .017, place=1.4, detail=1.2), Piece('maillot', maillot, peindre_mariniere, .026, place=1.4),
        Piece('veste', ouverte, peindre_veste, .026, place=1.25, corps=True), Piece('revers', revers, peindre_revers, .024, double=True, corps=True), Piece('col', col, peindre_col, .022, place=1.3, detail=1.2), Piece('epaulette', epaulette, peindre_col, .024),
        Piece('bras', O.lever(muscles), peindre_bras, .022, double=True, place=1.4, detail=1.2), Piece('gant', O.lever(O.gant()), peindre_gant, .020, double=True, place=1.4, detail=1.3),
        *[Piece('poitrine', q.forme, peindre_poche(q, 'veste', 'veste', 'laiton'), .020, 'UpperTorso', True, detail=1.2) for q in haches],
        Piece('bretelles', bretelles, peindre_sangle, .022), Piece('passants', passants, lambda p: metal(p, 'laiton'), .013, 'UpperTorso', detail=1.3), Piece('ceinture', ceinture, peindre_ceinture, .022, place=1.3, corps=True), Piece('boucle', boucle_, lambda p: metal(p, 'acier', use=.9), .013, True, detail=1.6),
        *[Piece(f'cartouches{i}', q.forme, peindre_poche(q, 'toile', 'toile', 'laiton'), .018, True, True, place=1.2, detail=1.2) for i, q in enumerate(cartouches)],
        Piece('gourde', union(gourde, sangle_g, goulot, bouchon), lambda p: _peindre_gourde(p, sangle_g, union(goulot, bouchon)), .018, True, detail=1.2),
        Piece('radio', union(radio.forme, molette), lambda p: _peindre_radio(p, radio), .013, 'UpperTorso', place=1.2, detail=1.5), Piece('antenne', antenne, lambda p: cuir(p, 'radio', .3), .008, 'UpperTorso', cachant=False, detail=1.8), Piece('fil', fil, lambda p: cuir(p, 'radio', .2), .013, 'UpperTorso'),
        Piece('pantalon', pantalon, lambda p: _peindre_pantalon(p, piece_g), .026, place=1.1, corps=True, grave=lambda P: .006 * pas(-piece_g(sym(P)), -.004, .008)), Piece('cargo', cargo.forme, peindre_poche(cargo, 'kaki', 'kaki', 'laiton', sale=.6), .022, True, True),
        Piece('guetre', guetre.forme, guetre.peindre, .022, double=True, place=1.1, corps=True), Piece('pattes', guetre.sangles, lambda p: cuir(p, 'cuir', .6), .016, double=True, detail=.8), Piece('boucles', guetre.boucles, lambda p: metal(p, 'laiton'), .010, double=True, detail=.8),
        Piece('botte', soulier.cuir, soulier.peindre, .022, double=True, coupe=0, place=1.2, corps=True), Piece('semelle', soulier.semelle, soulier.peindre_semelle, .022, double=True, place=.7, detail=.7, coupe=1, corps=True), *_dos(dehors)]


# ---------------------------------------------------------------- dos
def _dos(dehors):
    """Sac de toile, couverture roulée dessus, pelle en travers."""
    corps = coussin((0, .185, .560), (.330, .365, .170), (5.5, 3.2)); rabat = coussin((0, .435, .572), (.345, .135, .188), (5.5, 3.2)); cotes = coussin((.372, .080, .545), (.070, .175, .115), (4., 3.)).double(); courroies = union(corps, rabat).grossi(.014).taille(champ(lambda P: np.maximum(np.abs(np.abs(P[:, 0]) - .165) - .030, .40 - P[:, 2])), .008)
    rouleau = revolution([(-.43, .02), (-.425, .10), (-.405, .128), (.405, .128), (.425, .10), (.43, .02)], (0, .715, .520), (1, 0, 0), .01).grossi(froisse(5., .012, (1.6, .6, .6))); liens = Forme(lambda P: rouleau(P) - .016).taille(champ(lambda P: np.abs(np.abs(P[:, 0]) - .235) - .028), .008)
    m0, m1 = np.array([-.375, 1.27, .640]), np.array([-.245, .235, .790]); manche = tube([m0, (m0 + m1) / 2, m1], .029, 3); poignee = tube([m0 + (-.085, .02, 0), m0 + (.085, .042, 0)], .031, 2); u = unite(m1 - m0); Rp = np.stack([unite(np.cross(-u, (0, 0, 1))), -u, unite(np.cross(unite(np.cross(-u, (0, 0, 1))), -u))], 1); o = m1 + u * .13
    pelle = coussin(o, (.130, .185, .028), (3.0, 2.4), Rp).creuse(oeuf(o + Rp[:, 2] * .080, (.10, .17, .062), Rp), .02); douille = tube([m1 - u * .10, m1 + u * .06], (.036, .040), 2)
    return [Piece('sac', union(corps, rabat, cotes), _peindre_sac, .026, 'UpperTorso', detail=.8), Piece('courroies', courroies, lambda p: cuir(p, 'cuir', .7), .020, 'UpperTorso', detail=.7), Piece('rouleau', rouleau, _peindre_rouleau, .028, 'UpperTorso', detail=.9), Piece('liens', liens, lambda p: cuir(p, 'cuir', .7), .020, 'UpperTorso', detail=.7),
            Piece('manche', manche | poignee, _peindre_bois, .020, 'UpperTorso'), Piece('pelle', pelle.fondu(douille, .02), lambda p: metal(p, 'acier', p.c['eclat'], use=.6, rouille='7A4A2A'), .015, 'UpperTorso')]


# ---------------------------------------------------------------- peinture
def _cicatrice(p, q, X):
    """Fine et claire, elle coupe le sourcil droit."""
    d, u = ligne(q[:, :2], CICATRICE); return vers(X, p.uni('cicatrice'), .95 * pas(-(d - .0120 * np.sin(np.pi * np.clip(u, .06, .94)) ** .5), -.003, .003) * (q[:, 2] < -.2))


def _blessures(p, q, X):
    """La cicatrice, et trois petites griffures roses sur la joue droite."""
    d, u = ligne(q[:, :2], CICATRICE); X = vers(X, 'B0664A', .35 * trait(d, .016) * (q[:, 2] < -.2)); X = _cicatrice(p, q, X)
    for l in ERAFLURE: d, u = ligne(q[:, :2], l); f = np.sin(np.pi * np.clip(u, .04, .96)) * (q[:, 2] < -.1); X = vers(X, p.uni('plaie'), .22 * trait(d, .020) * f + .75 * pas(.0065 * f - d, -.003, .003))
    return X


def peindre_casque(p):
    """Acier vert-de-gris, mat : grandes éraflures jusqu'au métal, bord usé, fine bande de l'équipe, emblème sur les côtés, doublure de cuir."""
    q = T_.ici(p.P); h = _rebord(q); dedans = BOL(q) < -.028; X = p.uni('acier') * (.92 + .22 * pas(p.D[:, 1], -.2, .9) + .16 * (bruit(p.P, 3.2, 3, g=5) - .5))[:, None]; tour = np.arctan2(q[:, 0], -q[:, 2]) * .52
    coups = pas(bruit(np.stack([tour, h * .6, 0 * h], 1), 17, 2, g=6) + .5 * (bruit(p.P, 60, 1, g=8) - .5), .56, .70)   # le long du bord : de petits coups, jamais un trait continu
    X = vers(X, p.uni('equipe') * (.92 + .16 * bruit(p.P, 5, 2, g=3))[:, None], entre(h, .052, .096, .003) * pas(bruit(p.P, 10, 2, g=6), .26, .34)); c = np.sign(q[:, 0]); d = embleme(p)((q[:, 2] - .06) * c / .076, (q[:, 1] - .235) / .076) * .076
    X = vers(X, 'EDE9DC', .94 * pas(-d, -.004, .004) * (np.abs(q[:, 0]) > .25)); X = vers(X, p.c['eclat'], .75 * pas(.019 * coups - np.abs(h - .012), -.002, .006)); g = np.stack([tour, q[:, 1]], 1)
    for l, w in ERAFLURES: e, u = ligne(g, l); f_ = w * np.sin(np.pi * np.clip(u, .02, .98)) ** .5 * (.2 + 1.5 * bruit(np.stack([u * 3, e * 90, 0 * u + w * 900], 1), 1, 2, g=9)); X = vers(X, p.c['eclat'], .80 * pas(f_ - e, -.002, .005) * pas(bruit(p.P, 34, 2, g=10), .24, .40))
    return np.where(dedans[:, None], cuir(p, 'doublure', .3), X), {'creux': .7, 'arete': .30}


ERAFLURES = [(((.36, .56), (.52, .40), (.60, .22)), .016), (((.44, .55), (.58, .41)), .008), (((-.62, .46), (-.44, .34)), .013), (((-.86, .30), (-.72, .20), (-.62, .17)), .010), (((1.02, .52), (1.20, .36), (1.24, .24)), .015), (((-1.32, .50), (-1.16, .38)), .012), (((.16, .62), (.05, .52)), .009),
             (((1.52, .30), (1.44, .18)), .010), (((-1.62, .26), (-1.44, .20)), .009)]   # (tour de tête, hauteur) et demi-largeur


def peindre_verre(p):
    """Verre fumé : reflet du ciel en biais."""
    q = T_.ici(p.P); t = q[:, 1] * .8 + q[:, 0] * .6; X = vers(p.uni('verre') * .55, 'DCEBEA', .75 * entre((t * 7) % 1.0, .30, .55, .06)); return vers(X, '1E2A2E', .35 * pas(-p.D[:, 1], -.4, .3)), {'ombre': .6, 'arete': .3}


def _peindre_sparadrap(p, c, R):
    """Pansement tout simple : petits trous, compresse au milieu."""
    q = (T_.ici(p.P) - c) @ R; X = p.uni('sparadrap'); X = fonce(X, .14 * entre(np.abs(q[:, 0]), -1, .024, .003)); t = np.hypot((q[:, 0] / .013) % 1 - .5, (q[:, 1] / .013) % 1 - .5); return fonce(X, .45 * (t < .22) * (np.abs(q[:, 0]) > .030))


def peindre_elastique(p): q = T_.ici(p.P); X = tissu(p, 'cuir_noir', .05); return vers(X, p.uni('equipe') * .8, .9 * trait(q[:, 1] - .405 + .10 * (q[:, 2] + .45), .010))


def peindre_mariniere(p):
    y = p.P[:, 1] - .05 * np.abs(p.P[:, 0]); X = tissu(p, 'raye', .05); r = pas(np.abs(((y - .02) / .092) % 1 - .5), .24, .29); return vers(X, p.uni('bande'), 1 - r)


def peindre_foulard(p): X = tissu(p, 'foulard', .05, use=.25); return fonce(X, .30 * pas(p.rond * -1, .1, .8))


def _couds(p, X, d, le_long, force=.55): return couture(X, d, le_long, np.clip(X * 1.55 + .06, 0, 1), .007, .042, force)


def peindre_veste(p):
    """Drap de la couleur de l'équipe, délavé : patte de boutonnage, coutures des emmanchures et du dos, boutons."""
    P = p.P; G = sym(P); X = tissu(p, 'veste', .06, use=.55); x, y = P[:, 0], P[:, 1]; devant = P[:, 2] < 0; X = vers(X, p.uni('veste') * 1.22, .30 * pas(bruit(P, 2.2, 3, g=12), .50, .72)); d = O.lever(MANCHE)(G) - BUSTE(P); X = fonce(X, .45 * trait(d, .010) * (y > .25))
    patte = np.where(devant & (np.abs(x) < .2), x - .055, 9); X = fonce(X, .40 * trait(patte, .007)); X = _couds(p, X, patte + .020, y); X = fonce(X, .35 * trait(np.where(devant, 9, x), .007)); X = _couds(p, X, y + .610, np.arctan2(x, P[:, 2]) * .5); o = np.min([np.hypot(x, y - b) for b in (.24, .06, -.12, -.46)], 0) + 9 * ~devant
    X = fonce(X, .5 * trait(o - .028, .008)); X = vers(X, p.uni('laiton') * .85, pas(-o, -.026, -.020)); tronc = np.where(d > .03, 0., 9.); dos = P[:, 2] > .12
    e = np.where(dos, y - .52 - .10 * np.abs(x), 9) + tronc; X = fonce(X, .30 * trait(e, .008)); X = _couds(p, X, e - .024, x); c = np.where(np.abs(np.abs(x) - .30) < .15, np.abs(x) - .30 - .10 * (y - .1), 9) + tronc + 9 * dos; X = fonce(X, .28 * trait(c, .008) * (y < .60)); X = _couds(p, X, c + .022 + 9 * (y > .60), y, .4)
    X = vers(X, np.clip(p.uni('veste') * 1.5 + .06, 0, 1), .45 * pas(p.rond, .16, .60) * pas(bruit(P, 7, 3, g=27), .44, .62)); return poussiere(p, X, .14 * pas(-y, .2, .7) + .06), {'creux': 1.25}


def peindre_revers(p): a = np.arctan2(p.H[:, 2], p.H[:, 0] - .86); X = tissu(p, 'veste_noire', .06, use=.6) * 1.12; return _couds(p, X, p.H[:, 1] - .157, a * .22)


def peindre_col(p): X = tissu(p, 'veste', .06, use=.7) * .94; return fonce(X, .10 * pas(p.creux, 0, .4))


def peindre_bras(p):
    """Peau tannée, poils, veines ; l'emblème tatoué sur le dessus de l'avant-bras."""
    H, n = p.H, p.Hn; X = p.uni('peau') * (1 + .16 * (bruit(H, 6, 3, g=1) - .5) + .07 * (bruit(H, 34, 2, g=5) - .5))[:, None]; X = vers(X, 'A9472F', .22 * pas(bruit(H, 3.2, 2, g=4), .48, .75) + .25 * trait(H[:, 1] - .02, .06) * (H[:, 2] > .05)); X = vers(X, 'E4B384', .22 * pas(p.rond, .15, .6) * p.L)
    X = vers(X, '8A3A2A', .45 * pas(1 - p.L, .2, .9)); a = np.arctan2(H[:, 2] + .01, H[:, 0] - .93); d = embleme(p)((a + .62) * .165 / .105, (H[:, 1] + .20) / .105) * .105; X = vers(X, p.c['encre'], .88 * pas(-d, -.004, .004) * (np.abs(a + .62) < .9))
    u = H * (1, .35, 1); return vers(X, p.uni('poil'), .20 * pas(bruit(u, 95, 2, g=31), .52, .74) * pas(-H[:, 1], .02, .14) * (d > .01))


def peindre_sangle(p):
    """Toile tressée, bords cousus."""
    c = np.abs(np.abs(p.P[:, 0]) - _place_bretelle(p.P)); X = tissu(p, 'toile', .08, use=.6); X = fonce(X, .10 * (np.abs((p.P[:, 1] / .018) % 1 - .5) > .25)); return _couds(p, X, c - .040, p.P[:, 1])


def peindre_ceinture(p):
    x, y = p.P[:, 0], p.P[:, 1] - TAILLE; X = cuir(p, 'cuir', .85); X = couture(X, np.abs(y) - .062, np.arctan2(x, -p.P[:, 2]) * .45, p.c['fil'], .007, .042, .55); trou = np.hypot((np.abs(x) - .12) % .07 - .035, y) - .010; return fonce(X, .7 * pas(-trou, 0, .006) * (p.P[:, 2] < 0) * (np.abs(x) < .34))


def _peindre_gourde(p, sangle, col): X = np.where((sangle(p.P) < .003)[:, None], tissu(p, 'toile', .07, use=.6), tissu(p, 'sac', .08)); return np.where((col(p.P) < .003)[:, None], metal(p, 'acier'), poussiere(p, X, .25))


def _peindre_radio(p, r):
    """Petit poste moderne : grille, écran, bouton de la couleur de l'équipe."""
    q = r.ici(p.P); f = q[:, 2] > .02; X = cuir(p, 'radio', .35); X = fonce(X, .7 * f * (np.abs(q[:, 0]) < .048) * entre(q[:, 1], -.095, -.010, .004) * pas(np.abs((q[:, 1] / .021) % 1 - .5), .22, .30)); e = f * entre(q[:, 0], -.046, .046, .003) * entre(q[:, 1], .018, .060, .003); X = vers(X, 'A9D8A0', .85 * e)
    X = fonce(X, .5 * e * (np.abs((q[:, 0] / .022) % 1 - .5) < .12)); return vers(X, p.uni('equipe'), pas(-(np.hypot(q[:, 0] - .034, q[:, 1] - .092) - .013), 0, .004) * f)


def _peindre_pantalon(p, genou):
    """Gros drap kaki : coutures, pièces cousues aux genoux, terre du genou aux chevilles."""
    P, g = p.P, sym(p.P); X = tissu(p, 'kaki', .07, use=.5); k = genou(g); X = vers(X, tissu(p, 'genou', .09, use=.8), pas(-k, -.004, .004)); X = couture(X, k + .026, np.arctan2(P[:, 1] + 1.74, g[:, 0] - .36) * .2, p.c['fil'], .007, .040, .55)
    cote_ = np.where((g[:, 0] > .40) & (P[:, 1] < -.7), P[:, 2] - .02, 9); X = fonce(X, .35 * trait(cote_, .008)); X = couture(X, cote_ - .022, P[:, 1], p.c['fil'], .007, .040, .40); sale = .95 * np.exp(-((P[:, 1] + 1.76) / .20) ** 2) * pas(-P[:, 2], -.02, .14) + .75 * pas(-P[:, 1], 1.85, 2.35) + .22
    return poussiere(p, X, sale, 'A58F69', .62)


def _peindre_sac(p):
    P = p.P; X = tissu(p, 'sac', .08, use=.6); r = np.abs(P[:, 1] - .300) * (P[:, 2] > .4) + 9 * (P[:, 2] <= .4); X = fonce(X, .35 * trait(r, .012)); X = _couds(p, X, P[:, 1] - .325 + 9 * (P[:, 2] <= .5), P[:, 0]); return poussiere(p, X, .30 + .3 * pas(-P[:, 1], 0, .2))


def _peindre_rouleau(p):
    """Couverture de laine : spirale au bout, liseré sombre."""
    P = p.P; r = np.hypot(P[:, 1] - .715, P[:, 2] - .520); a = np.arctan2(P[:, 1] - .715, P[:, 2] - .520); X = tissu(p, 'laine', .14); X = vers(X, p.uni('laine_noire'), .8 * entre(np.abs(P[:, 0]), .335, .372, .006)); return fonce(X, .60 * (np.abs(p.N[:, 0]) > .6) * trait(((r / .032 - a / (2 * pi)) % 1) - .5, .16))


def _peindre_bois(p): u = p.P * (1, .10, 1); X = p.uni('bois') * (.80 + .45 * bruit(u, 34, 2, g=3))[:, None]; return vers(X, 'D9AE77', .4 * pas(p.arete, .2, .9))
