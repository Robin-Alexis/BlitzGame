"""Le Mitrailleur, « Gros-Louis » : un colosse. Crâne rasé sous un bandana de l'équipe, grosse moustache et barbe noires, marcel, bretelles, deux bandes de
cartouches croisées, bracelets de cuir, large ceinturon ; dans le dos, un tambour de munitions. Une cicatrice sur la joue."""
import personnages as M
from personnages import Piece, SOL
from personnages_corps import *
from personnages_visage import *

OSSATURE = O = M.Ossature(echelle=1.16, cou=(0, 1.06, 0), epaule=(.92, .84, 0), coude=(1.28, .02, 0), poignet=(1.38, -.72, 0),
                          hanche=(.36, -.58, 0), genou=(.44, -1.74, 0), cheville=(.46, -2.74, 0))
COMMUN = {'peau': 'C78857', 'poil': '2A2322', 'sourcil': '1B1615', 'cicatrice': 'F3CBA8', 'marcel': 'CFCBBC', 'cuir': '5E311D', 'cuir_noir': '3B2419', 'laiton': 'C08A34', 'cuivre': '9C5230', 'acier': '4C5552', 'eclat': 'C6CECB',
          'tambour': '4A5746', 'botte': '40291D', 'gomme': '26211D', 'lacet': '1E1713', 'fil': 'E6D6A8', 'toile': 'A2945C', 'or': 'E8B743'}
PALETTES = {'Bleus': {**COMMUN, 'equipe': '2F7DE8', 'bandana': '2566D2', 'bretelle': '2C6FDC', 'drap': '35588F', 'genou': '2A456F', 'encre': '1F4A66'},
            'Rouges': {**COMMUN, 'equipe': 'DE352E', 'bandana': 'CF2A2A', 'bretelle': 'D2332C', 'drap': '8B2E2B', 'genou': '682421', 'encre': '5B2A2E'}}

T_ = Visage(centre=(0, 1.60, -.02), e=.80, large=1.04, machoire=1.10, menton=1.10, joue=.6, nez=(1.12, 1.), oeil=(.168, .030, .090), ouvert=(.024, -.043), regard=.10, bouche=(.122, -.294, .022), oreille=1.02, cou=.30)
TAILLE = -.27   # hauteur du ceinturon
TRONC = fuseau([(-.66, 0, 0, .60, .47, .44, 2.3), (-.47, 0, 0, .60, .49, .43, 2.4), (TAILLE, 0, 0, .60, .50, .42, 2.4), (-.05, 0, 0, .64, .50, .42, 2.4), (.15, 0, 0, .70, .49, .45, 2.5), (.45, 0, 0, .78, .475, .50, 2.6),
                (.70, 0, .01, .80, .41, .50, 2.6), (.88, 0, .03, .68, .32, .44, 2.4), (1.00, 0, .05, .48, .26, .36, 2.2), (1.10, 0, .05, .36, .24, .30, 2.1)], .05)
PECTORAUX = oeuf((.34, .60, -.34), (.31, .20, .150), rotation(z=-8)).double(.05)
TRAPEZES = tube([(.08, 1.36, .13), (.36, 1.13, .09), (.74, .99, .03)], (.09, .15, .13)).double()
BUSTE = reunir(.20, TRONC, PECTORAUX, TRAPEZES)
BRAS = Bras(O, 1.42, .125)
CHAIR = reunir(.09, T_.forme, BUSTE, O.lever(BRAS.nu).double())   # une seule peau du front aux poignets : pas de jointure au cou ni aux épaules
COUPE = 1.10    # où la tête et le corps se partagent cette peau


# ---------------------------------------------------------------- tête (repère du visage)
def _bord(q): return q[:, 1] - np.interp(q[:, 2], (-.46, -.20, .06, .30, .50), (.232, .205, .170, .085, .020))   # hauteur au-dessus du bord du bandana


CICATRICE = ((-.290, -.030), (-.264, -.110), (-.246, -.190))
BARBE = Barbe(T_, ((0, .30, .52, .80, 1.08, 1.30, 1.50, 1.64, 3.2), (-.330, -.312, -.286, -.215, -.110, .02, .10, -.90, -.90)), ((-.42, -.10, .06, .22, .46), (-.80, -.54, -.37, -.24, -.17)), .040, .170, .013, 0., oeuf((0, -.545, -.335), (.215, .170, .150)))


def _bandana():
    """Le tissu serré sur le crâne, son ourlet roulé, le noeud et ses deux pans sur la nuque."""
    noeud = np.array([0, .045, .530]); crane = T_.nue.fondu(oeuf((0, .30, .045), (.390, .362, .430)), .12)
    def plis(q):   # ils partent tous du noeud, et s'effacent vers le front
        d = q - noeud; l = np.linalg.norm(d, axis=1); a = np.arctan2(np.abs(d[:, 0]), d[:, 1] + .03); return .016 + .013 * np.cos(a * 9 + 1.5 * np.sin(a * 2 + 1)) * pas(-l, -.95, -.15) * pas(l, .04, .12)
    calotte = crane.grossi(plis).taille(champ(lambda q: -_bord(q)), .010); ourlet = Forme(lambda q: np.hypot(crane(q) - .014, (_bord(q) - .026) * .50) - .015)
    pan = lambda s: ruban([noeud, (s * .050, -.02, .575), (s * .085, -.135, .565), (s * .105, -.260, .590)], (.022, .046, .056, .030), .016, (1, s * -.5, .1))
    return T_.poser(calotte.fondu(ourlet, .014)), T_.poser(reunir(.022, oeuf(noeud, (.062, .050, .044)), pan(1), pan(-1.25)))


def _meche(q): return (q[:, 1] + .34 * np.abs(q[:, 0]) + .6 * q[:, 2]) * 40   # les poils partent du nez et suivent la moustache


def _moustache():
    """Une moustache de lutteur, les pointes relevées ; de longues mèches la parcourent."""
    L = T_.levre; w = L[-1, 0]; y = L[len(L) // 2, 1]; s = T_.sur
    f = tube([s(.0, y + .062, .004), s(.050, y + .048, .020), s(w * .95, y + .006, .032), s(w * 1.42, y - .040, .034), s(w * 1.84, y - .034, .036), s(w * 2.06, y + .016, .034)], (.034, .046, .047, .037, .023, .009)).double(.010)
    return T_.poser(f)


def _tete():
    sourcils = sourcil(T_, ((.058, .092), (.054, .138), (.108, .164), (.182, .181), (.250, .172), (.330, .102), (.240, .128), (.170, .130), (.108, .114)), .028, .012).double()
    bandana, noeud = _bandana(); dessous = T_.poser(T_.nue.grossi(.004).taille(champ(lambda q: .030 - _bord(q)), .01)); anneau = T_.poser(tore((-.418, -.140, .040), (1, 0, .35), .034, .0125))
    peau = CHAIR.taille(champ(lambda P: COUPE - P[:, 1]), .004)
    return [
        Piece('peau', peau, de_la_tete_au_corps(peindre_visage(T_, 'peau', 'B4523A', extra=_details), _peindre_nu, COUPE + .05, COUPE + .28), .012, place=4., detail=2.6, corps=True, tout=CHAIR), Piece('sous_bandana', dessous, None, .040),
        Piece('oeil', T_.globe, peindre_oeil(T_, '6B4A2C'), .012, 'Head', True, 6., detail=2.4), Piece('sourcil', sourcils, peindre_sourcil(T_, 'sourcil'), .010, 'Head', place=3., cachant=False, detail=2.4),
        Piece('barbe', BARBE.forme, BARBE.peindre('poil'), .014, 'Head', place=2.4, detail=1.8, corps=True), Piece('moustache', _moustache(), _peindre_moustache, .010, 'Head', place=2.8, detail=1.9),
        Piece('bandana', bandana, _peindre_bandana, .014, 'Head', place=1.9, detail=1.5, corps=True), Piece('noeud', noeud, _peindre_bandana, .012, 'Head', place=1.5, detail=1.3), Piece('anneau', anneau, lambda p: metal(p, 'or', 'FFF0B8', use=.5), .007, 'Head', place=1.2, detail=1.6)]


# ---------------------------------------------------------------- buste
def _place_bretelle(P): d = pas(P[:, 2], -.10, .14); return (1 - d) * np.interp(P[:, 1], (TAILLE, .40, 1.), (.385, .425, .415)) + d * np.interp(P[:, 1], (TAILLE, .20, .70, 1.), (.150, .200, .360, .415))


class Bandouliere:
    """Bande de cartouches en travers du buste, d'une épaule à la hanche opposée (cote = 1 : épaule droite). dessous = la forme qui la porte."""
    def __init__(s, dessous, cote, demi=.066, epais=.026):
        s.n = unite((-.80 * cote, .60, 0)); fin, dehors = tour(dessous, (0, .50, 0), s.n, .025); s.arbre, s.fin = cKDTree(fin), fin; s.travers = unite(s.n - dehors * (dehors @ s.n)[:, None])
        s.demi, s.bord = demi, dessous.grossi(epais); s.bande = s.bord.taille(champ(lambda P: np.abs(s.place(P)) - demi), .012)
        q, no = tour(s.bord, (0, .50, 0), s.n, .118); vu = (q[:, 2] < .30) | (np.hypot(q[:, 0], q[:, 1] - .40) > .54); s.balles = Cartouches(q[vu], no[vu], unite(s.n - no * (no @ s.n)[:, None])[vu], .30, .051)
        s.cuir = union(s.bande, s.balles.boucles(s.bord))

    def place(s, P): i = s.arbre.query(P)[1]; return ((P - s.fin[i]) * s.travers[i]).sum(1)   # distance au milieu de la bande

    def peindre(s, p):
        X = cuir(p, 'cuir', .7); d = s.demi - np.abs(s.place(p.P)); return couture(X, d - .016, p.P[:, 1] + p.P[:, 2], p.c['fil'], .006, .038, .45)


def _marcel():
    """Débardeur de coton côtelé : encolure ronde, larges emmanchures, ourlets."""
    trou = polygone([(0, .55), (.20, .61), (.300, .80), (.322, 1.5), (-.322, 1.5), (-.300, .80), (-.20, .61)], .06, 'xy', -1) | polygone([(0, .84), (.22, .88), (.322, 1.02), (.322, 1.5), (-.322, 1.5), (-.322, 1.02), (-.22, .88)], .05, 'xy', 1)
    bras = champ(lambda P: np.abs(P[:, 0]) - np.interp(P[:, 1], (.28, .36, .46, .60, .80, 1.10), (1.2, .86, .705, .600, .535, .505))); bord = lambda P: np.maximum(-trou(P), bras(P))
    f = BUSTE.grossi(lambda P: .022 + .007 * pas(bord(P), -.050, -.040)); return f.creuse(trou, .012).taille(bras, .012).taille(champ(lambda P: -.40 - P[:, 1]), .01), bord


MARCEL, OURLET = _marcel()


def pieces():
    c = champ(lambda P: P[:, 1] - COUPE - .035); nu = CHAIR.taille(c, .004).taille(champ(lambda P: -P[:, 0]), .001).taille(champ(lambda P: -.30 - P[:, 1]), .01)
    bretelles = BUSTE.grossi(.042).taille(champ(lambda P: np.abs(np.abs(P[:, 0]) - _place_bretelle(P)) - .060), .012).taille(champ(lambda P: TAILLE + .02 - P[:, 1]), .02)
    porte = BUSTE.grossi(.030); a = Bandouliere(porte, 1); dessus = porte.grossi(lambda P: .125 * pas(.20 - np.abs(a.place(P)), -.16, .06) * (np.abs(P[:, 0]) < .60)); b = Bandouliere(dessus, -1)
    ceinture = bande(BUSTE, TAILLE, .112, .072, .022); z = poser_sur(ceinture, (0, TAILLE, 0), (0, 0, -1))[0][2]; plaque = boite((0, TAILLE, z - .010), (.150, .112, .030), .024).creuse(boite((0, TAILLE, z - .048), (.122, .084, .020), .010), .008)
    poches = [Poche(ceinture, (x, TAILLE - .05, 0), (np.sin(t), 0, -np.cos(t)), (.120, .165, .075), droit=.95, sort=.70) for x, t in ((.36, .30), (.30, 1.32))]
    bracelet = BRAS.anneau(BRAS.nu, 1.45, .190, .024, .014); sangles = union(*[BRAS.anneau(BRAS.nu, t, .040, .040, .010) for t in (1.35, 1.55)]); boucles_b = []
    for t in (1.35, 1.55): q, no = poser_sur(BRAS.nu, BRAS.en(t), (.55, 0, -.83)); boucles_b.append(boucle(q + no * .044, axes(no), (.046, .044), .011))
    pantalon = Pantalon(O, 1.24, [(-1.10, 0, .01, .34, .26, .30, 2.2), (-.96, 0, .01, .54, .37, .41, 2.3), (-.77, 0, 0, .630, .46, .47, 2.4), (-.60, 0, 0, .640, .50, .465, 2.4), (-.42, 0, 0, .635, .525, .460, 2.4), (-.24, 0, 0, .628, .525, .450, 2.4)], bas=-2.38, serre=.225)
    cargo = Poche(pantalon.jambe, (.42, -1.17, .02), (1, 0, .05), (.175, .195, .058), droit=.7, sort=.5); soulier = Brodequin(O, 1.16, 1.06, 1.08, tige=.52, gros=1.16)
    return [
        *_tete(), Piece('nu', nu, _peindre_nu, .024, double=True, place=1.5, detail=1.1, tout=CHAIR), Piece('marcel', MARCEL, _peindre_marcel, .026, place=1.3, corps=True), Piece('bretelles', bretelles, _peindre_bretelle, .022, detail=.8),
        Piece('bande_a', a.cuir, a.peindre, .017, place=1.1, detail=.8), Piece('balles_a', a.balles.forme, a.balles.peindre(), .013, place=1.2, detail=.9), Piece('bande_b', b.cuir, b.peindre, .017, place=1.1, detail=.8), Piece('balles_b', b.balles.forme, b.balles.peindre(), .013, place=1.2, detail=.9),
        Piece('ceinture', ceinture, _peindre_ceinture, .024, place=1.2, corps=True), Piece('plaque', plaque, _peindre_plaque(z), .012, True, place=1.6, detail=1.4), *[Piece(f'poche{i}', q.forme, peindre_poche(q, 'toile', 'toile', 'laiton'), .020, True, True) for i, q in enumerate(poches)],
        Piece('bracelet', O.lever(bracelet), lambda p: cuir(p, 'cuir_noir', .8), .018, double=True, place=1.1), Piece('sangles_b', O.lever(sangles), _peindre_sangles_b, .014, double=True, detail=.9), Piece('boucles_b', O.lever(union(*boucles_b)), lambda p: metal(p, 'laiton'), .010, 'RightLowerArm', True, detail=1.),
        Piece('gant', O.lever(O.gant()), peindre_gant, .020, double=True, place=1.4, detail=1.3), Piece('pantalon', pantalon.forme, pantalon.peindre('drap', sale=.55), .028, place=1.1, corps=True, grave=pantalon.grave), Piece('cargo', cargo.forme, peindre_poche(cargo, 'drap', 'drap', 'laiton', sale=.5), .024, True, True),
        Piece('botte', soulier.cuir, soulier.peindre, .022, double=True, coupe=0, place=1.2, corps=True), Piece('semelle', soulier.semelle, soulier.peindre_semelle, .022, double=True, place=.7, detail=.7, coupe=1, corps=True), *_dos()]


# ---------------------------------------------------------------- dos
CENTRE = np.array([0, .400, .800])   # du tambour


def _dos():
    """Un gros tambour de munitions, sanglé sur une plaque rembourrée."""
    f = [(-.200, .36), (-.190, .425), (-.165, .462), (-.128, .464), (-.108, .440), (.108, .440), (.128, .464), (.165, .462), (.190, .425), (.200, .36)]; tambour = revolution(f, CENTRE, (0, 0, 1), .012)
    def nervures(P): q = P - CENTRE; r = np.hypot(q[:, 0], q[:, 1]); a = np.arctan2(q[:, 1], q[:, 0]); return .016 * (q[:, 2] > .12) * (trait(r - .330, .024) + trait(((a / (2 * pi) * 8 + .5) % 1 - .5) * r * 2 * pi / 8, .022) * entre(r, .20, .33, .015) * (np.abs(a + pi / 2) > .9))
    moyeu = revolution([(.185, .135), (.225, .128), (.236, .10), (.238, .02)], CENTRE, (0, 0, 1), .008); plaque = coussin((0, .40, .545), (.38, .455, .100), (4.5, 2.6)); sangles = tambour.grossi(.016).taille(champ(lambda P: np.abs(np.abs(P[:, 0]) - .262) - .034), .010).taille(champ(lambda P: P[:, 2] - .982), .01)
    trappe = coussin((.415, .400, .805), (.075, .135, .105), (6., 5.)); return [
        Piece('dossier', plaque, lambda p: tissu(p, 'toile', .08, use=.6), .026, 'UpperTorso', detail=.7), Piece('tambour', union(tambour.grossi(nervures), moyeu), _peindre_tambour, .018, 'UpperTorso', place=1.4, detail=1.1), Piece('sangles_t', sangles, lambda p: cuir(p, 'cuir', .7), .016, 'UpperTorso', detail=.8),
        Piece('trappe', trappe, lambda p: metal(p, 'tambour', p.c['eclat'], use=.7), .018, 'UpperTorso')]


# ---------------------------------------------------------------- peinture
def _details(p, q, X):
    """Crâne rasé de près, et la cicatrice sur la joue gauche."""
    a = np.arctan2(np.abs(q[:, 0]), -q[:, 2]); ras = pas(a, 1.30, 1.52) * pas(q[:, 1], -.30, -.12) * pas(T_.pavillon(q), .004, .020); X = vers(X, '4A3A36', .42 * ras * (.75 + .5 * bruit(q, 40, 2, g=5))); d, u = ligne(q[:, :2], CICATRICE); devant = q[:, 2] < -.1
    X = vers(X, 'A85B40', .35 * trait(d, .016) * devant); return vers(X, p.uni('cicatrice'), .85 * pas(-(d - .0085 * np.sin(np.pi * np.clip(u, .06, .94)) ** .5), -.003, .003) * devant)


def _peindre_moustache(p): q = T_.ici(p.P); t = bruit(np.stack([_meche(q) * .9, np.abs(q[:, 0]) * 1.4, 0 * q[:, 0]], 1), 3.2, 2, g=3) - .5; return p.uni('poil') * (1.0 + .55 * t + .7 * pas(p.D[:, 1], .1, .9))[:, None], {'ombre': .8, 'arete': .5}


def _peindre_bandana(p):
    """Coton de l'équipe : semis de petits points, liseré, plis plus sombres."""
    q = T_.ici(p.P); h = _bord(q); X = tissu(p, 'bandana', .05, use=.25); n = np.stack([q[:, 0] / .42, (q[:, 1] - .20) / .42, (q[:, 2] - .04) / .47], 1); n = unite(n); haut = n[:, 1] > .72; m = .098
    u = np.where(haut, q[:, 0], np.arctan2(q[:, 0], .04 - q[:, 2]) * .40) / m; v = np.where(haut, q[:, 2], h + .02) / m; k = np.floor(v); t = np.hypot((u + .5 * (k % 2)) % 1 - .5, v % 1 - .5) * m
    X = vers(X, 'F0ECE0', .82 * pas(.0125 - t, -.002, .003) * (h > .060) * (np.abs(n[:, 1] - .72) > .035)); X = vers(X, 'F0ECE0', .75 * trait(h - .050, .0045) * (q[:, 2] < .50)); return fonce(X, .35 * pas(p.creux, .05, .6)), {'creux': 1.5}


_nu = peindre_peau(BRAS, 'peau', 'poil', (.40, .150))
def _peindre_nu(p):
    P = p.P; X = _nu(p); poil = bruit(P * (1, .5, 1), 70, 2, g=31) * entre(P[:, 1], .50, .98, .08) * pas(.24 - np.abs(P[:, 0]), 0, .16) * (P[:, 2] < -.1); X = vers(X, p.uni('poil'), .30 * pas(poil, .54, .74)); return X, {'creux': .35, 'ombre': .8, 'arete': .6}


def _peindre_marcel(p):
    """Coton côtelé gris-blanc, taché de sueur et de cambouis."""
    P = p.P; a = np.arctan2(P[:, 0], -P[:, 2]) * .56; X = tissu(p, 'marcel', .04, use=.3); X = fonce(X, .12 * pas(np.abs((a / .030) % 1 - .5), .18, .42) * (OURLET(P) < -.045)); X = fonce(X, .30 * trait(OURLET(P) + .046, .006))
    X = vers(X, '8C8468', .45 * pas(bruit(P, 2.6, 3, g=14), .52, .74)); return vers(X, '4F4A44', .35 * pas(bruit(P, 6, 3, g=24), .60, .74) * pas(-P[:, 1], -.45, .2)), {'creux': 1.1}


def _peindre_bretelle(p): c = np.abs(np.abs(p.P[:, 0]) - _place_bretelle(p.P)); X = tissu(p, 'bretelle', .06, use=.5); X = vers(X, 'F0ECE0', .75 * trait(c - .040, .0065)); return fonce(X, .10 * (np.abs((p.P[:, 1] / .020) % 1 - .5) > .25))


def _peindre_ceinture(p):
    y = p.P[:, 1] - TAILLE; X = cuir(p, 'cuir', .9); u = np.arctan2(p.P[:, 0], -p.P[:, 2]) * .56; X = couture(X, np.abs(y) - .084, u, p.c['fil'], .007, .044, .6); c = np.hypot((u / .15) % 1 - .5, y / .15) * .15
    return vers(X, metal(p, 'laiton'), pas(.021 - c, -.002, .003) * (np.abs(p.P[:, 0]) > .20))


def _peindre_plaque(z):
    """Boucle de laiton frappée de l'emblème de l'équipe."""
    def f(p): x, y = p.P[:, 0], p.P[:, 1] - TAILLE; X = metal(p, 'laiton', 'FFEBAF', use=.7); d = embleme(p)(x / .064, y / .064) * .064; return vers(X, '5A3A18', .85 * pas(-d, -.003, .004) * (p.P[:, 2] < z - .015))
    return f


def _peindre_sangles_b(p): X = cuir(p, 'cuir', .9); t = BRAS.place(p.H); return couture(X, np.minimum(np.abs(t - 1.35), np.abs(t - 1.55)) * .75 - .020, p.H[:, 2], p.c['fil'], .005, .032, .5)


def _peindre_tambour(p):
    """Tôle peinte, écaillée : couronne et emblème de l'équipe, une inscription au pochoir."""
    q = p.P - CENTRE; r = np.hypot(q[:, 0], q[:, 1]); dos = q[:, 2] > .15; X = metal(p, 'tambour', p.c['eclat'], use=.9, rouille='7A4A2A'); X = vers(X, metal(p, 'equipe', 'F2F2F2', use=.8), pas(-np.abs(r - .400) + .042, -.003, .003) * dos)
    d = embleme(p)(q[:, 0] / .088, q[:, 1] / .088) * .088; X = vers(X, 'EFEBDD', .94 * pas(-d, -.004, .004) * (q[:, 2] > .20)); m = mot('400 COUPS', q[:, 0], q[:, 1] + .232, .070) * (np.abs(q[:, 1] + .232) < .05) * dos; return vers(X, 'E9E3CB', .85 * m * pas(bruit(p.P, 14, 2, g=6), .26, .36))
