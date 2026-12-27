"""Enseignes, affiches et emblème de Fort-Fracas, dans leur propre planche :
   python fort_affiches.py <dossier des textures> <dossier des polices>
Donne Fort.png et affiches_fort.json (même format que affiches.json)."""
import sys
from math import hypot
import carte_affiches as A
from carte_affiches import *

NUIT, SABLE, TEAL, TERRE, VERT, PRUNE = '34323E', 'F0DDB0', '1F7A83', 'B5542F', '5E8C4A', '7A3F5E'


# ------------------------------------------------------------------ petits dessins
def boulet(t, x, y, r, c=NUIT, clair='6A7480', feu=True):
    """Un boulet et sa mèche allumée."""
    if feu:
        t.trait([(x + r * .55, y - r * .72), (x + r * .85, y - r * 1.08), (x + r * 1.12, y - r * 1.02)], 'C9A06A', r * .16); P = lambda k: [(x + r * 1.18 + r * k * q * cos(a), y - r * 1.06 + r * k * q * sin(a)) for a, q in ((pi * i / 6, 1 if i % 2 else .45) for i in range(12))]; t.poly(P(.42), 'F0763A'); t.poly(P(.22), 'FFE28A')
    t.rond(x, y, r, c); t.arc(x, y, r * .72, 190, 262, clair, r * .15)
def marteau(t, x, y, r, c): t.trait([(x - r * .55, y + r * .8), (x + r * .25, y - r * .25)], c, r * .22); t.poly([(x - r * .30, y - r * .55), (x + r * .15, y - r * 1.0), (x + r * .85, y - r * .25), (x + r * .42, y + r * .18)], c)
def soleil(t, x, y, r, c, n=12):
    for k in range(n): a = 2 * pi * k / n; t.poly([(x + r * cos(a - .13), y + r * sin(a - .13)), (x + r * cos(a + .13), y + r * sin(a + .13)), (x + r * 1.5 * cos(a), y + r * 1.5 * sin(a))], c)
    t.rond(x, y, r * .82, c)
def ailes(t, x, y, r, c, fond):
    t.poly([(x - r * .42, y + r), (x + r * .42, y + r), (x + r * .26, y - r * .25), (x - r * .26, y - r * .25)], c); t.poly([(x - r * .36, y - r * .22), (x + r * .36, y - r * .22), (x, y - r * .72)], c)
    for k in range(4): a = radians(45 + 90 * k); u = (cos(a), sin(a)); n = (-u[1], u[0]); P = lambda d, w: (x + u[0] * r * d + n[0] * r * w, y - r * .28 + u[1] * r * d + n[1] * r * w); t.trait([P(0, 0), P(1.05, 0)], c, r * .09); t.poly([P(.25, .03), P(1.05, .03), P(1.05, .30), P(.25, .30)], c)
def feu_phare(t, x, y, r, c, rayon):
    for q in (-1, 1): t.poly([(x, y - r * .62), (x + q * r * 1.5, y - r * .98), (x + q * r * 1.5, y - r * .26)], rayon)
    t.poly([(x - r * .38, y + r), (x + r * .38, y + r), (x + r * .24, y - r * .35), (x - r * .24, y - r * .35)], c); t.rect(x - r * .30, y - r * .88, x + r * .30, y - r * .36, c); t.poly([(x - r * .36, y - r * .86), (x + r * .36, y - r * .86), (x, y - r * 1.18)], c)
def tour(t, x, y, r, c): t.poly([(x - r * .6, y + r), (x - r * .5, y - r * .4), (x - r * .74, y - r * .4), (x - r * .74, y - r), (x - r * .38, y - r), (x - r * .38, y - r * .72), (x - r * .18, y - r * .72), (x - r * .18, y - r), (x + r * .18, y - r), (x + r * .18, y - r * .72), (x + r * .38, y - r * .72), (x + r * .38, y - r), (x + r * .74, y - r), (x + r * .74, y - r * .4), (x + r * .5, y - r * .4), (x + r * .6, y + r)], c)
def chevre(t, x, y, r, c, oeil):
    t.poly([(x - r * .34, y - r * .30), (x + r * .34, y - r * .30), (x + r * .22, y + r * .62), (x - r * .22, y + r * .62)], c)
    for q in (-1, 1): t.poly([(x + q * r * .30, y - r * .18), (x + q * r * .86, y - r * .06), (x + q * r * .34, y + r * .12)], c); t.arc(x + q * r * .52, y - r * .42, r * .36, 180 if q > 0 else 250, 290 if q > 0 else 360, c, r * .15); t.rond(x + q * r * .17, y, r * .09, oeil)
    t.poly([(x - r * .12, y + r * .60), (x + r * .12, y + r * .60), (x, y + r * 1.05)], c)


# ------------------------------------------------------------------ enseignes
def bandeau(nom, texte, l, h, fond, c=CREME, bord=OR, ombre=ENCRE, icone=None, large=.3):
    t = Toile(l, h, fond); t.rect(5, 5, l - 5, h - 5, None, 10, bord, 4)
    if icone: [icone(t, l / 2 + q * (l / 2 - h * .56), h / 2, h * .30) for q in (-1, 1)]
    t.texte(l / 2, h * .54, texte, h * .66, c, ombre=ombre, dec=(2, 4), large=l - 2 * h * (1.02 if icone else large)); t.ranger(nom, 'Fort', ech=.8)


def enseignes_fort():
    bandeau('fort', 'FORT-FRACAS', 640, 112, '6B4A30', icone=lambda t, x, y, r: boulet(t, x - r * .1, y + r * .15, r * .95, '1F1C22'))
    bandeau('camp_bleu', 'CAMP DES BLEUS', 576, 88, BLEU2, icone=lambda t, x, y, r: ancre(t, x, y, r * 1.1, OR)); bandeau('camp_rouge', 'CAMP DES ROUGES', 576, 88, ROUGE2, icone=lambda t, x, y, r: rouage(t, x, y, r * 1.15, OR, ROUGE2))
    bandeau('auberge', 'AUBERGE DU BOULET', 512, 80, PRUNE, icone=lambda t, x, y, r: boulet(t, x - r * .1, y + r * .1, r * .95, '241C24')); bandeau('forge', 'LA FORGE', 336, 80, '4A4550', icone=lambda t, x, y, r: marteau(t, x, y, r * 1.1, OR))
    bandeau('epicerie', 'AU BON SOLEIL', 400, 80, VERT, icone=lambda t, x, y, r: soleil(t, x, y, r * .8, OR)); bandeau('poste', 'POSTE DE TIR', 304, 64, '4F5A3C', bord='C9B98A')
    for nom, txt, dessin, fond in (('dir_fort', 'LE FORT', tour, '6B4A30'), ('dir_phare', 'LE PHARE', lambda t, x, y, r, c: feu_phare(t, x, y, r, c, OR), TEAL), ('dir_moulin', 'LE MOULIN', lambda t, x, y, r, c: ailes(t, x, y, r, c, ''), TERRE), ('dir_plage', 'LA PLAGE', lambda t, x, y, r, c: soleil(t, x, y, r * .62, OR), '2F72B8')):
        t = Toile(232, 64, fond); t.rect(4, 4, 228, 60, None, 7, CREME, 3); dessin(t, 38, 34, 19, CREME); t.texte(142, 35, txt, 34, CREME, ombre=ENCRE, dec=(1, 2), large=142); t.ranger(nom, 'Fort', ech=.85)
    t = Toile(208, 56, BLEU2); t.rect(3, 3, 205, 53, None, 5, CREME, 2.5); t.texte(104, 31, 'RETOUR AU FORT', 34, CREME, large=184); t.ranger('retour_fort', 'Fort')
    t = Toile(256, 144, 'C99A3E'); t.rect(5, 5, 251, 139, None, 9, '7A5520', 4); [t.rond(x, y, 6, '7A5520') for x in (20, 236) for y in (20, 124)]; t.texte(128, 52, 'BOULET N° 1', 40, NUIT, large=190); t.texte(128, 100, 'NE PAS LANCER', 25, '6A2A1E', large=196); t.ranger('plaque', 'Fort', 1.3, ech=.85)
    t = Toile(192, 320, SABLE); t.rect(0, 0, 192, 30, NUIT); t.rect(0, 40, 192, 48, NUIT); t.rond(96, 158, 78, 'D9B878'); t.rond(96, 158, 70, 'C9573A'); boulet(t, 88, 168, 44, NUIT); t.rect(0, 268, 192, 276, NUIT); t.rect(0, 286, 192, 320, NUIT); t.ranger('fanion_fort', 'Fort', .7, ech=.75)
    t = Toile(224, 224, 'D9C49A'); t.rond(112, 112, 109, '8A6A3E'); t.rond(112, 112, 102, 'F2E2BC'); t.rond(112, 112, 93, 'C9573A')
    for k in range(16): a = 2 * pi * k / 16; t.poly([(112 + 93 * cos(a - .12), 112 + 93 * sin(a - .12)), (112 + 93 * cos(a + .12), 112 + 93 * sin(a + .12)), (112 + 72 * cos(a), 112 + 72 * sin(a))], 'F2E2BC')
    boulet(t, 104, 122, 44, NUIT); t.ranger('rosace_fort', 'Fort', 1.4, ech=.85)


    t = Toile(336, 56, 'E9D8B4'); t.rect(4, 4, 332, 52, None, 4, 'A98C5E', 3); t.texte(168, 30, 'CHAPELLE SAINTE-BARBE', 30, '7A5F38', large=306); t.ranger('chapelle', 'Fort', .7, ech=.8)
    t = Toile(120, 216, '274B66'); g = np.random.default_rng(6); V = [(x + g.uniform(-9, 9) * (0 < x < 120), y + g.uniform(-9, 9) * (0 < y < 216)) for y in range(0, 217, 24) for x in range(0, 121, 24)]   # vitrail : un bateau sous le soleil
    for j in range(9):
        for i in range(5):
            a, b, c, d = V[j * 6 + i], V[j * 6 + i + 1], V[j * 6 + i + 7], V[j * 6 + i + 6]; ciel = ('F2C23A', 'F6D982', 'F0A24A', 'F6E3BC')[int(g.integers(4))] if hypot(i * 24 - 48, j * 24 - 50) < 40 else ('6FB6D6', '8FCBE0', '4F9CC4', 'A9DAE6')[int(g.integers(4))]; mer_ = ('1F6E8C', '2A86A0', '17566E')[int(g.integers(3))]; t.poly([a, b, c, d], ciel if j < 6 else mer_, '20303C', 2.5)
    t.poly([(24, 140), (98, 140), (84, 164), (38, 164)], '8E3B34', '20303C', 3); t.trait([(60, 140), (60, 72)], '20303C', 4); t.poly([(63, 78), (63, 134), (96, 134)], 'F6EBD2', '20303C', 3); t.poly([(57, 84), (57, 134), (30, 134)], 'E2B23A', '20303C', 3); t.rect(2, 2, 118, 214, None, 0, '20303C', 4); t.ranger('vitrail', 'Fort', .3, ech=.9)


# ------------------------------------------------------------------ affiches, carte, tissus
def affiches_fort():
    def affiche(nom, fond, dessin): t = Toile(144, 200, fond); t.rect(4, 4, 140, 196, None, 4, CREME, 3); dessin(t); t.ranger(nom, 'Fort', 1.1, ech=.9)
    def solde(t): t.texte(72, 28, 'BOULETS', 28, CREME, ombre=ENCRE, large=122); boulet(t, 66, 92, 36, '1F1C22'); t.texte(72, 152, 'EN SOLDE', 24, OR, ombre=ENCRE, large=120); t.texte(72, 178, 'livrés par les airs', 14, CREME, 'PatrickHand-Regular', large=122)
    def bal(t): t.texte(72, 30, 'GRAND BAL', 26, OR, ombre=ENCRE, large=122); t.texte(72, 56, 'DU PHARE', 24, CREME, ombre=ENCRE, large=112); feu_phare(t, 72, 116, 42, CREME, 'E9C25A'); t.texte(72, 180, 'tenue rayée exigée', 13, CREME, 'PatrickHand-Regular', large=122)
    def perdue(t): t.texte(72, 28, 'PERDUE', 32, ENCRE); chevre(t, 72, 86, 44, '6B4A30', CREME); t.texte(72, 152, 'BIQUETTE', 24, TERRE, large=118); t.texte(72, 176, 'mange les chaussures', 13, ENCRE, 'PatrickHand-Regular', large=122)
    def farine(t): t.texte(72, 28, 'FARINE', 32, ENCRE, large=120); ailes(t, 72, 104, 46, TERRE, ''); t.texte(72, 170, 'garantie', 13, ENCRE, 'PatrickHand-Regular'); t.texte(72, 185, 'sans boulons', 14, TERRE, 'PermanentMarker-Regular', large=110)
    def baignade(t): t.texte(72, 28, 'BAIGNADE', 26, CREME, ombre=ENCRE, large=122); soleil(t, 72, 86, 24, OR); vagues(t, 128, 9, '6CC4FF', 144, 24); vagues(t, 146, 9, '3E8FC8', 144, 24); t.texte(72, 178, "à vos risques", 17, CREME, 'PermanentMarker-Regular', large=118)
    def chut(t): t.texte(72, 34, 'CHUT !', 40, OR, ombre=ENCRE, large=122); [t.texte(44 + 26 * k, 118 - 22 * k, 'Z', 26 + 12 * k, CREME, ombre=ENCRE) for k in range(3)]; t.texte(72, 154, 'LE GARDE', 22, CREME, large=110); t.texte(72, 178, 'fait la sieste', 17, OR, 'PermanentMarker-Regular', large=118)
    for nom, fond, f in (('solde', 'A83F4A', solde), ('bal', '34508C', bal), ('biquette', 'F4E2B4', perdue), ('farine', 'F6EBD2', farine), ('baignade', TEAL, baignade), ('chut', '4F5A3C', chut)): affiche(nom, fond, f)
    t = Toile(288, 208, 'EAD7A2'); t.rect(4, 4, 284, 204, None, 3, '8A5F3E', 4); g = np.random.default_rng(4); P = [(144 + (112 + g.uniform(-9, 9)) * cos(a), 104 + (78 + g.uniform(-7, 7)) * sin(a)) for a in np.linspace(0, 2 * pi, 26)[:-1]]; t.poly(P, 'C9D08A', '8A6A3E', 2.5)   # la carte des opérations
    t.rect(112, 78, 176, 130, 'E2BC86', 2, '6B4A30', 3); t.rect(130, 94, 158, 114, '8A6A3E'); feu_phare(t, 236, 96, 18, '6B4A30', 'E9C25A'); ailes(t, 50, 100, 18, '6B4A30', '')
    for P, c in (([(144, 190), (146, 164), (143, 138)], BLEU), ([(100, 186), (76, 150), (100, 112)], BLEU), ([(144, 18), (142, 46), (145, 70)], ROUGE), ([(190, 22), (214, 58), (188, 96)], ROUGE)):
        q = [(x, y) for i in range(len(P) - 1) for x, y in zip(np.linspace(P[i][0], P[i + 1][0], 7), np.linspace(P[i][1], P[i + 1][1], 7))]; [t.trait([q[k], q[k + 1]], c, 4.5) for k in range(0, len(q) - 1, 2)]; x, y = P[-1]; a = np.arctan2(y - P[-2][1], x - P[-2][0]); t.poly([(x + 9 * cos(a), y + 9 * sin(a)), (x + 9 * cos(a + 2.4), y + 9 * sin(a + 2.4)), (x + 9 * cos(a - 2.4), y + 9 * sin(a - 2.4))], c)
    t.texte(144, 104, 'X', 22, 'C9302C', 'PermanentMarker-Regular'); t.ranger('carte_fort', 'Fort', 1.2, ech=.9)
    t = Toile(128, 128, 'F7F0DC')   # carreau de faïence : un soleil
    for x in (0, 128):
        for y in (0, 128): t.rond(x, y, 40, TEAL); t.rond(x, y, 30, 'F7F0DC'); t.rond(x, y, 17, 'D8662B')
    soleil(t, 64, 64, 29, TEAL, 8); t.rond(64, 64, 17, 'F7F0DC'); t.rond(64, 64, 10, 'D8662B'); t.ranger('carreau', 'Fort', .3)
    t = Toile(240, 160, 'A83F4A'); t.rect(8, 8, 232, 152, None, 0, 'F0DDB0', 4); t.rect(18, 18, 222, 142, None, 0, TEAL, 6)   # tapis
    for k in range(5): x = 44 + 38 * k; t.poly([(x, 50), (x + 16, 80), (x, 110), (x - 16, 80)], OR if k % 2 else 'F0DDB0'); t.poly([(x, 64), (x + 8, 80), (x, 96), (x - 8, 80)], TEAL)
    t.ranger('tapis', 'Fort', .8)
    for nom, txt, dessin in (('etiq_poudre', 'POUDRE', lambda t: boulet(t, 52, 46, 24, '3A2E2A', '8A6A4A')), ('etiq_rations', 'RATIONS', lambda t: chevre(t, 56, 38, 28, '4A4038', 'E2BC86')), ('etiq_farine', 'FARINE', lambda t: ailes(t, 56, 44, 27, '4A4038', ''))): t = Toile(112, 96, 'E2BC86'); dessin(t); t.texte(56, 82, txt, 20, '4A4038', large=100); t.ranger(nom, 'Fort', .8)


if __name__ == '__main__': dossier, A.DOSSIER = sys.argv[1:]; enseignes_fort(); affiches_fort(); planches(dossier, ('Fort',), 'affiches_fort.json')
