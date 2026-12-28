"""Enseignes, affiches, drapeaux, vitres et panneaux de la map, dessinés ici puis rangés dans deux planches :
   python carte_affiches.py <dossier des textures> <dossier des polices>
Donne Enseignes.png, Affiches.png et affiches.json : {nom: [planche, u0, v0, u1, v1, largeur, hauteur]}."""
import sys, json, os
from math import cos, sin, pi, radians
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as nd
from carte_textures import bruit, hexa

S = 3  # dessin trois fois plus grand, puis réduit
BLEU, BLEU2, ROUGE, ROUGE2, CREME, ENCRE, OR = '2E7BFF', '163A8C', 'F03A45', '8A1830', 'FFF1D0', '2B2A3A', 'FFC53D'
FANION = '2C74EA'   # le bleu des Bleus, un peu moins vif : en route vers les joueurs, Roblox abîme les bords entre deux couleurs au même bleu à fond
POLICES, IMAGES, PRIS = {}, {}, {}
rgb = lambda c: tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


class Toile:
    """Petite feuille de dessin en points finaux, agrandie S fois en interne."""
    def __init__(s, l, h, fond='FFFFFF'): s.l, s.h = l, h; s.i = Image.new('RGB', (l * S, h * S), rgb(fond)); s.d = ImageDraw.Draw(s.i)
    def poly(s, P, c, bord=None, e=0):
        P = [(x * S, y * S) for x, y in P]; s.d.polygon(P, fill=rgb(c))
        if bord: s.d.line(P + [P[0], P[1]], fill=rgb(bord), width=int(e * S), joint='curve')
    def rond(s, x, y, r, c, bord=None, e=0, ry=None): ry = ry or r; s.d.ellipse([(x - r) * S, (y - ry) * S, (x + r) * S, (y + ry) * S], fill=rgb(c) if c else None, outline=rgb(bord) if bord else None, width=int(e * S))
    def rect(s, x0, y0, x1, y1, c, r=0, bord=None, e=0): s.d.rounded_rectangle([x0 * S, y0 * S, x1 * S - 1, y1 * S - 1], radius=r * S, fill=rgb(c) if c else None, outline=rgb(bord) if bord else None, width=int(e * S))
    def trait(s, P, c, e): s.d.line([(x * S, y * S) for x, y in P], fill=rgb(c), width=int(e * S), joint='curve'); [s.rond(x, y, e / 2, c) for x, y in (P[0], P[-1])]
    def arc(s, x, y, r, a, b, c, e): s.trait([(x + r * cos(radians(t)), y + r * sin(radians(t))) for t in np.linspace(a, b, 40)], c, e)
    def texte(s, x, y, t, taille, c, police='LuckiestGuy-Regular', bord=None, e=0, ombre=None, dec=(0, 3), ancre='mm', large=None, angle=0):
        f = POLICES.setdefault((police, taille), ImageFont.truetype(os.path.join(DOSSIER, police + '.ttf'), int(taille * S)))
        if large and s.d.textlength(t, font=f) / S > large: return s.texte(x, y, t, taille * large / (s.d.textlength(t, font=f) / S), c, police, bord, e, ombre, dec, ancre, None, angle)
        if ombre: s.d.text(((x + dec[0]) * S, (y + dec[1]) * S), t, font=f, fill=rgb(ombre), anchor=ancre, stroke_width=int(e * S), stroke_fill=rgb(ombre))
        s.d.text((x * S, y * S), t, font=f, fill=rgb(c), anchor=ancre, stroke_width=int(e * S), stroke_fill=rgb(bord) if bord else None)
    def ranger(s, nom, planche, usure=1., graine=0, ech=1.):
        l, h = round(s.l * ech), round(s.h * ech); im = np.asarray(s.i.resize((l, h), Image.LANCZOS), np.float32) / 255; n = max(l, h); g = graine or sum(map(ord, nom)); b = lambda t, k, e=(1, 1): bruit(n, t, g + k, e)[:h, :l]
        im = im * (1 + .035 * usure * b(max(8, n / 6), 1) + .028 * usure * b(7, 2, (1, .18)))[..., None]; y, x = np.mgrid[:h, :l]; d = np.minimum(np.minimum(x, l - 1 - x), np.minimum(y, h - 1 - y)); w = (b(9, 3) + 1.6 * np.exp(-d / 5) > 2.35 / max(usure, .1)); w = nd.gaussian_filter(w.astype(np.float32), .7)[..., None] * .55 * min(usure, 1)
        IMAGES[nom] = (planche, np.clip(im * (1 - w) + (im * .35 + np.array([.86, .78, .62]) * .65) * w, 0, 1))


# ------------------------------------------------------------------ dessins
def ancre(t, x, y, r, c, e=None):
    e = e or r * .17; t.rond(x, y - r * .82, r * .20, None, c, e * .85); t.trait([(x, y - r * .62), (x, y + r * .78)], c, e); t.trait([(x - r * .42, y - r * .36), (x + r * .42, y - r * .36)], c, e * .95); t.arc(x, y + r * .05, r * .74, 18, 162, c, e)
    for q in (-1, 1): a = radians(90 - q * 72); px, py = x + r * .74 * cos(a), y + r * .05 + r * .74 * sin(a); t.poly([(px + q * r * .20, py + r * .10), (px - q * r * .24, py + r * .02), (px + q * r * .10, py - r * .36)], c)
def rouage(t, x, y, r, c, trou=None, dents=9, k=.24):
    P = [];
    for i in range(dents):
        for f, q in ((-.30, 1 - k), (-.20, 1), (.20, 1), (.30, 1 - k)): a = 2 * pi * (i + f) / dents - pi / 2; P.append((x + r * q * cos(a), y + r * q * sin(a)))
    t.poly(P, c)
    if trou: t.rond(x, y, r * .34, trou)
def ecrou(t, x, y, r, c, trou, c2=None, a0=0):
    P = lambda k: [(x + r * k * cos(radians(a0 + 60 * i)), y + r * k * sin(radians(a0 + 60 * i))) for i in range(6)]; t.poly(P(1), c)
    if c2: t.poly([(px - r * .05, py - r * .07) for px, py in P(.80)], c2)
    t.rond(x, y, r * .46, trou)
def poisson(t, x, y, r, c, sens=1, oeil='FFFFFF'):
    P = [(x + sens * r * cos(a), y + r * .46 * sin(a) * (1 if cos(a) > 0 else .92)) for a in np.linspace(0, 2 * pi, 40)]; t.poly(P, c); t.poly([(x - sens * r * .75, y), (x - sens * r * 1.45, y - r * .52), (x - sens * r * 1.25, y), (x - sens * r * 1.45, y + r * .52)], c); t.rond(x + sens * r * .55, y - r * .1, r * .12, oeil); t.rond(x + sens * r * .58, y - r * .1, r * .055, ENCRE); t.arc(x + sens * r * .15, y, r * .33, -60, 60, oeil, r * .05)
def mouette(t, x, y, r, c, e): t.arc(x - r * .5, y + r * .3, r * .55, 215, 330, c, e); t.arc(x + r * .5, y + r * .3, r * .55, 210, 325, c, e)
def tasse(t, x, y, r, c, fond):
    t.rond(x + r * .72, y + r * .08, r * .36, None, c, r * .15); t.poly([(x - r * .75, y - r * .42), (x + r * .75, y - r * .42), (x + r * .52, y + r * .62), (x - r * .52, y + r * .62)], c); t.rect(x - r * .95, y + r * .68, x + r * .95, y + r * .84, c, r * .07); ecrou(t, x - r * .02, y + r * .10, r * .34, fond, c)
    for k in (-.34, .0, .34): t.trait([(x + r * (k + .09 * sin(q * 5)), y - r * (.60 + .16 * q * 2.6)) for q in np.linspace(0, 1, 14)], c, r * .09)
def poulpe(t, x, y, r, c, oeil='FFFFFF'):
    for k in range(-3, 4): t.trait([(x + r * k * .20 + r * .16 * sin(q * 6 + k), y + r * (.15 + .75 * q)) for q in np.linspace(0, 1, 16)], c, r * .17)
    t.rond(x, y - r * .22, r * .66, c, ry=r * .62)
    for q in (-1, 1): t.rond(x + q * r * .24, y - r * .16, r * .17, oeil); t.rond(x + q * r * .22, y - r * .13, r * .08, ENCRE)
def vagues(t, y, h, c, l, pas): t.poly([(0, t.h)] + [(x, y + h * abs(sin(pi * x / pas))) for x in np.linspace(0, l, 120)] + [(l, t.h)], c)


def enseignes():
    def bandeau(nom, texte, l, h, fond, c=CREME, bord=OR, ombre=None, icone=None, police='LuckiestGuy-Regular', taille=None):
        t = Toile(l, h, fond); t.rect(5, 5, l - 5, h - 5, None, 10, bord, 4); k = h * .95 if icone else h * .3
        if icone:
            for q in (-1, 1): icone(t, l / 2 + q * (l / 2 - h * .52), h / 2, h * .30)
        t.texte(l / 2, h * .54, texte, taille or h * .66, c, police, ombre=ombre or ENCRE, dec=(2, 4), large=l - 2 * k); t.ranger(nom, 'Enseignes')
    bandeau('cafe', 'CAFÉ BOULON', 640, 128, 'B5402F', icone=lambda t, x, y, r: tasse(t, x, y + r * .1, r, CREME, 'B5402F'))
    bandeau('capitainerie', 'CAPITAINERIE', 640, 112, BLEU2, icone=lambda t, x, y, r: ancre(t, x, y, r * 1.1, OR)); bandeau('atelier', 'GRAND ATELIER', 640, 112, ROUGE2, icone=lambda t, x, y, r: rouage(t, x, y, r * 1.15, OR, ROUGE2))
    bandeau('halle_bleue', 'HALLE AUX POISSONS', 576, 88, '1F6F86', icone=lambda t, x, y, r: poisson(t, x, y, r * .9, CREME)); bandeau('halle_rouge', 'VIS & COMPAGNIE', 576, 88, '9A5A20', icone=lambda t, x, y, r: ecrou(t, x, y, r * 1.1, CREME, '9A5A20'))
    bandeau('chantier', 'CHANTIER NAVAL', 576, 80, 'F2B632', ENCRE, ENCRE, 'FFE08A')
    bandeau('boulangerie', 'BOULANGERIE', 416, 88, '5E8C4A'); bandeau('coiffeur', 'CHEZ MARCEL', 344, 88, '3F7F8C'); bandeau('hotel', 'HÔTEL DU PHARE', 416, 88, '8C3F5E'); bandeau('navire', 'LE BOULONNAIS', 416, 80, '1F7A83', CREME, '1F7A83')
    bandeau('stand', 'STAND DE TIR', 368, 80, 'B5402F')
    for nom, txt, fond, l in (('d10', '10 m', BLEU2, 144), ('d25', '25 m', BLEU2, 144), ('d50', '50 m', BLEU2, 144), ('d100', '100 m', BLEU2, 144), ('pique', 'ÇA PIQUE !', ROUGE2, 144), ('retour', 'RETOUR AU PORT', BLEU2, 208)): t = Toile(l, 56, fond); t.rect(3, 3, l - 3, 53, None, 5, CREME, 2.5); t.texte(l / 2, 31, txt, 34, CREME, large=l - 24); t.ranger(nom, 'Enseignes')
    t = Toile(128, 128, CREME); [t.rond(64, 64, r, c) for r, c in ((64, 'D9483B'), (50, CREME), (36, 'D9483B'), (22, CREME), (10, 'D9483B'))]; t.ranger('cible', 'Affiches', .9)
    for nom, fond, clair, dessin in (('fanion_bleu', FANION, '6CC4FF', ancre), ('fanion_rouge', ROUGE, 'FF9A78', lambda t, x, y, r, c: rouage(t, x, y, r * .95, c, ROUGE))):
        t = Toile(192, 320, fond); t.rect(0, 0, 192, 30, CREME); t.rect(0, 40, 192, 48, CREME); t.rond(96, 158, 78, clair); t.rond(96, 158, 70, fond); dessin(t, 96, 160, 54, CREME); t.rect(0, 268, 192, 276, CREME); t.rect(0, 286, 192, 320, CREME); t.ranger(nom, 'Enseignes', .5)
    for nom, fond, sombre, dessin in (('rosace_bleue', '3C78C8', '244E92', lambda t, x, y, r: ancre(t, x, y, r, 'F2E2BC')), ('rosace_rouge', 'C9524A', '8E2F33', lambda t, x, y, r: rouage(t, x, y, r, 'F2E2BC', 'C9524A'))):
        t = Toile(256, 256, 'D9C49A'); t.rond(128, 128, 125, sombre); t.rond(128, 128, 117, 'F2E2BC'); t.rond(128, 128, 107, fond)
        for k in range(16): a = 2 * pi * k / 16; t.poly([(128 + 107 * cos(a - .12), 128 + 107 * sin(a - .12)), (128 + 107 * cos(a + .12), 128 + 107 * sin(a + .12)), (128 + 83 * cos(a), 128 + 83 * sin(a))], 'F2E2BC')
        dessin(t, 128, 128, 70); t.ranger(nom, 'Enseignes', 1.6)
    for nom, titre, fond, c, dessin in (('caisse1', 'TRANSBOULON', 'D8662B', CREME, lambda t, x, y, r: ecrou(t, x, y, r, CREME, 'D8662B')), ('caisse2', 'POULPEX', '2C8C84', CREME, lambda t, x, y, r: poulpe(t, x, y, r, CREME)), ('caisse3', 'OCÉAN & FILS', 'E2B23A', '3A3550', lambda t, x, y, r: poisson(t, x, y, r * .8, '3A3550'))):
        t = Toile(384, 160, fond); dessin(t, 74, 82, 50); t.texte(250, 86, titre, 58, c, large=232); t.ranger(nom, 'Affiches', 1.3)
    t = Toile(256, 256, CREME); t.rond(128, 128, 126, '3A3550'); t.rond(128, 128, 114, CREME); t.rond(128, 128, 106, 'FFF9E8')
    for k in range(12): a = radians(30 * k - 60); t.texte(128 + 84 * cos(a), 130 + 84 * sin(a), ('I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII')[k], 26, '3A3550', 'Merriweather-Regular')
    t.trait([(128, 128), (128 + 50 * cos(radians(-150)), 128 + 50 * sin(radians(-150)))], '3A3550', 11); t.trait([(128, 128), (128 + 76 * cos(radians(-38)), 128 + 76 * sin(radians(-38)))], '3A3550', 7); ecrou(t, 128, 128, 15, 'D8662B', CREME); t.ranger('horloge', 'Affiches', .3)


def affiches():
    for k, (ciel, rideau) in enumerate((('5E8FA8', None), ('547F9C', 'F4E6C6'), ('4C7690', 'D9705A'), ('F6C76A', None))):  # vitres : reflet du ciel, rideaux, lumière
        t = Toile(160, 224, ciel); q = Image.linear_gradient('L').resize(t.i.size); t.i = Image.composite(Image.new('RGB', t.i.size, tuple(int(v * .52) for v in rgb(ciel))), t.i, q); t.d = ImageDraw.Draw(t.i)
        if rideau:
            for s in (0, 1): X = lambda v: v if s == 0 else 160 - v; t.poly([(X(0), 0), (X(66), 0), (X(58), 60), (X(26), 126), (X(34), 224), (X(0), 224)], rideau); [t.trait([(X(10 + 14 * j), 0), (X(6 + 7 * j), 126), (X(6 + 8 * j), 224)], ''.join(f'{int(v * .8):02X}' for v in rgb(rideau)), 3) for j in range(4)]
        v = Image.new('L', t.i.size, 0); d = ImageDraw.Draw(v); [d.polygon([((x + a) * S, 0), ((x + b) * S, 0), ((x + b - 90) * S, 224 * S), ((x + a - 90) * S, 224 * S)], fill=f) for x, a, b, f in ((90, 0, 34, 80), (90, 44, 56, 60))]; t.i.paste((255, 255, 255), (0, 0), v.filter(ImageFilter.GaussianBlur(3))); t.d = ImageDraw.Draw(t.i); t.ranger(f'vitre{k + 1}', 'Affiches', .25)
    def affiche(nom, fond, dessin): t = Toile(144, 200, fond); t.rect(4, 4, 140, 196, None, 4, CREME, 3); dessin(t); t.ranger(nom, 'Affiches', 1.1)
    def a1(t): t.texte(72, 28, 'PERDU', 34, ENCRE); ecrou(t, 72, 96, 42, 'D8662B', CREME, 'F08A48'); t.texte(72, 160, '1 BOULON', 22, ENCRE); t.texte(72, 180, 'Récompense : un écrou', 11, ENCRE, 'PatrickHand-Regular', large=120)
    def a2(t): t.texte(72, 30, 'FÊTE', 38, OR, ombre=ENCRE); t.texte(72, 58, 'DU PORT', 24, CREME, ombre=ENCRE); [t.poly([(14 + 17 * k, 78 + 6 * sin(k)), (28 + 17 * k, 78 + 6 * sin(k)), (21 + 17 * k, 96 + 6 * sin(k))], c) for k, c in enumerate(('FFC53D', 'F03A45', '6CC4FF', 'FFF1D0', 'FFC53D', 'F03A45', '6CC4FF'))]; poisson(t, 76, 128, 34, 'FF9A78'); vagues(t, 152, 8, '6CC4FF', 144, 24); t.texte(72, 182, 'Sardines à volonté', 13, ENCRE, 'PatrickHand-Regular', large=126)
    def a3(t): t.texte(72, 28, 'ON RECRUTE', 24, CREME, large=122); rouage(t, 72, 98, 46, CREME, None); t.texte(72, 100, '!', 56, 'F03A45'); t.texte(72, 164, 'MÉCANOS', 28, OR, large=120); t.texte(72, 184, 'même pas peur', 13, CREME, 'PatrickHand-Regular')
    def a4(t): t.poly([(72, 22), (132, 126), (12, 126)], ENCRE); t.poly([(72, 40), (118, 118), (26, 118)], OR); mouette(t, 72, 88, 26, ENCRE, 6); t.texte(72, 148, 'MOUETTES', 24, ENCRE, large=122); t.texte(72, 172, 'VOLEUSES', 22, ENCRE, large=118)
    def a5(t): t.texte(72, 28, 'POISSON', 28, CREME, large=122); [poisson(t, 74, 66 + 34 * k, 32, c, 1 if k % 2 else -1) for k, c in enumerate(('6CC4FF', 'FF9A78', 'FFF1D0'))]; t.texte(72, 176, 'presque frais', 18, OR, 'PermanentMarker-Regular', large=122)
    def a6(t): tasse(t, 72, 78, 48, CREME, '6B3A24'); t.texte(72, 148, 'CAFÉ SERRÉ', 22, OR, large=122); t.texte(72, 174, 'à la clé de 12', 17, CREME, 'PatrickHand-Regular', large=120)
    for nom, fond, f in (('perdu', 'F4E2B4', a1), ('fete', '2C8C84', a2), ('recrute', '34508C', a3), ('mouettes', 'F4E2B4', a4), ('poisson', 'A83F4A', a5), ('serre', '8C5232', a6)): affiche(nom, fond, f)
    t = Toile(160, 208, '6B4A30'); t.rect(8, 8, 152, 200, '2F3B38', 3); t.texte(80, 32, 'MENU', 28, CREME, 'PermanentMarker-Regular'); [t.texte(80, 66 + 26 * k, q, 18, CREME if k % 2 else 'FFD98A', 'PatrickHand-Regular', large=132) for k, q in enumerate(('Soupe aux boulons', 'Sardine grillée', 'Clé de 12 au beurre', 'Rouille maison', 'Café (très) serré'))]; t.ranger('ardoise', 'Affiches', .4)
    t = Toile(128, 128, OR)
    for k in range(-3, 6): t.poly([(k * 32, 128), (k * 32 + 16, 128), (k * 32 + 144, 0), (k * 32 + 128, 0)], '34323E')
    t.ranger('rayures', 'Affiches', 1.2)
    t = Toile(128, 128, 'F4E2B4'); t.poly([(64, 10), (122, 114), (6, 114)], ENCRE); t.poly([(64, 26), (110, 106), (18, 106)], OR); t.texte(64, 80, '!', 62, ENCRE); t.ranger('danger', 'Affiches', 1.)
    for nom, txt, fond in (('quai1', 'QUAI 1', BLEU2), ('quai2', 'QUAI 2', ROUGE2), ('cale', 'CALE SÈCHE', '34323E')): t = Toile(224, 72, fond); t.rect(4, 4, 220, 68, None, 6, CREME, 3); t.texte(112, 39, txt, 40, CREME, large=196); t.ranger(nom, 'Affiches')
    t = Toile(128, 128, 'F7F0DC'); c = '3E78B2'  # carreau de faïence
    for x in (0, 128):
        for y in (0, 128): t.rond(x, y, 46, c); t.rond(x, y, 36, 'F7F0DC'); t.rond(x, y, 22, 'E9A63C')
    t.poly([(64, 18), (110, 64), (64, 110), (18, 64)], c); t.poly([(64, 34), (94, 64), (64, 94), (34, 64)], 'F7F0DC'); ecrou(t, 64, 64, 20, 'E9A63C', 'F7F0DC'); t.ranger('faience', 'Affiches', .3)
    t = Toile(96, 128, '8C949C'); t.rect(8, 8, 88, 120, 'A9B2B8', 4, '5E666E', 3); [t.rect(20, 22 + 9 * k, 76, 26 + 9 * k, '5E666E', 2) for k in range(5)]; t.rond(74, 92, 6, '3A3F46'); t.poly([(44, 74), (30, 98), (42, 98), (36, 114), (56, 90), (44, 90), (52, 74)], OR); t.ranger('coffret', 'Affiches', .8)
    for nom, txt in (('no1', '1'), ('no2', '2'), ('no7', '7')): t = Toile(96, 128, 'F6EBD2'); t.texte(48, 70, txt, 120, '34323E'); t.ranger(nom, 'Affiches', 1.)
    for nom, dessin, txt in (('etiq_poisson', lambda t: poisson(t, 60, 40, 30, '8C3F2E', oeil='E2BC86'), 'SARDINES'), ('etiq_boulon', lambda t: ecrou(t, 56, 40, 28, '4A4038', 'E2BC86'), 'BOULONS'), ('etiq_fragile', lambda t: t.texte(56, 42, '!', 62, 'B5402F'), 'FRAGILE')): t = Toile(112, 96, 'E2BC86'); dessin(t); t.texte(56, 82, txt, 20, '4A4038', large=100); t.ranger(nom, 'Affiches', .8)
    t = Toile(256, 40, 'F6EBD2'); [t.rect(k * 32, 0, k * 32 + 16, 40, 'D8472F') for k in range(8)]; t.ranger('barriere', 'Affiches', .8)


def planches(dossier, feuilles=('Enseignes', 'Affiches'), fichier='affiches.json', cote=1024, marge=4):
    plan = {}
    for feuille in feuilles:
        im = np.full((cote, cote, 3), .8, np.float32)
        for nom, (p, a) in sorted(((n, q) for n, q in IMAGES.items() if q[0] == feuille), key=lambda q: (-q[1][1].shape[0], -q[1][1].shape[1])):
            b = np.pad(a, ((marge, marge), (marge, marge), (0, 0)), 'edge'); H, L = b.shape[:2]
            occupe = PRIS.setdefault(feuille, np.zeros((cote, cote), bool)); libre = next(((yy, xx) for yy in range(0, cote - H + 1, 4) for xx in range(0, cote - L + 1, 4) if not occupe[yy:yy + H, xx:xx + L].any()), None); assert libre, f'{feuille} : plus de place pour {nom} {a.shape}'
            yy, xx = libre; occupe[yy:yy + H, xx:xx + L] = True; im[yy:yy + H, xx:xx + L] = b; plan[nom] = [feuille, (xx + marge) / cote, (yy + marge) / cote, (xx + marge + a.shape[1]) / cote, (yy + marge + a.shape[0]) / cote, a.shape[1], a.shape[0]]
        Image.fromarray((im * 255 + .5).astype(np.uint8)).save(f'{dossier}/{feuille}.png'); print(feuille, 'rempli à', round(PRIS[feuille].mean() * 100), '%')
    json.dump(plan, open(f'{dossier}/{fichier}', 'w', encoding='utf8'), indent=0)


if __name__ == '__main__':
    dossier, DOSSIER = sys.argv[1:]; enseignes(); affiches(); planches(dossier)
