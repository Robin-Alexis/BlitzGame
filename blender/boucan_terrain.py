"""Le terrain de Mont-Boucan : une île de jungle en plein soleil. Un volcan creux au milieu, des prés, des chemins de terre rouge, une rivière
encaissée qui sert de chemin couvert, une crique. Tout est défini pour la moitié sud (voir carte_terrain) ; où sont les choses : boucan_plan.py."""
from carte_terrain import *
from boucan_plan import *

BASE = (-46, 46, 97, 122)                     # le camp, autour de sa place d'origine
CAMP = emprise('Camp', *BASE)
PIED = [(46, 257.4), (60, 256), (100, 249), (150, 240), (205, 230)]  # le pied de la crête qui ferme l'île derrière le camp : |x|, z
FOND_EAU = MER - .95                         # fond de la rivière et de la crique : on y marche, de l'eau jusqu'aux genoux
RIVES = [(lisser(RIVIERE, 3.), 15.), (lisser(CRIQUE, 3.), 44.)]
def pied_crete(x): return np.interp(np.abs(x), *zip(*PIED))


class Ile(Sol):
    COTE = [(-90, 194, 178), (-60, 200, 184), (-30, 198, 192), (0, 196, 196), (30, 192, 198), (60, 184, 200), (90, 178, 194), (110, 172, 184), (130, 162, 176), (150, 155, 172), (165, 154, 169), (180, 160, 173), (195, 170, 177), (210, 175, 174), (225, 172, 167), (242, 164, 160), (258, 153, 153), (274, 138, 140), (290, 114, 118), (302, 82, 86), (330, 20, 20)]
    ROCHE, MELE = 'AD9A86', (.10, .84)
    ROUTES = [  # points, largeur
        ([(0, 257.6), (1, 246), (-6, 230), (-10, 212), (-6, 194), (-4, 176), (-10, 156), (-17, 136), (-26, 112), (-38, 88), (-47, 66), (-47, 47)], 10.),                          # du camp à la brèche du volcan
        ([(-17, 136), (-2, 118), (20, 100), (40, 78), (52, 58), (51, 43)], 8.),                                                                                                   # au tunnel
        ([(-30, 257.6), (-38, 246), (-62, 230), (-82, 210), (-91, 190), (-92, 176)], 8.), ([(-92, 146), (-92, 130), (-94, 108), (-96, 84), (-94, 62), (-92, 40), (-95, 18), (-98, 0)], 9.),   # au village, au temple, de l'autre côté
        ([(30, 257.6), (40, 245), (64, 229), (84, 208), (90, 188), (92, 168), (98, 148), (108, 134), (118, 127)], 8.), ([(143, 118), (148, 110), (148, 98), (147, 90)], 9.),        # à l'épave, à la passerelle, au plateau
        ([(98, 148), (88, 128), (84, 104), (80, 82), (76, 58), (78, 36), (88, 16), (98, 0)], 8.),                                                                                  # le long du lagon
        ([(-78, 160), (-56, 163), (-32, 162), (-8, 160)], 8.), ([(-8, 160), (20, 160), (50, 163), (74, 160), (92, 164)], 8.),                                                       # du village à l'épave
        ([(-47, 66), (-66, 66), (-84, 60), (-94, 58)], 7.), ([(52, 58), (66, 62), (78, 66)], 7.)]                                                                                  # autour du volcan
    COLLINES = [  # x, z, demi-axes, hauteur, angle
        (-50, 200, 36, 20, 6.4, 20), (54, 200, 34, 20, 6.6, -20), (-56, 124, 34, 24, 7.2, -28), (46, 128, 32, 22, 6.4, 24), (-140, 106, 30, 26, 8., 0), (-148, 212, 34, 24, 8.6, -10), (138, 212, 36, 24, 8., 12),
        (-162, 30, 24, 40, 7.4, 0), (30, 224, 24, 14, 3.4, 0), (-112, 226, 28, 16, 4.6, 10), (104, 100, 14, 20, 3.4, 10), (174, 186, 20, 24, 5.6, 0), (-60, 88, 22, 18, 3.6, 30), (64, 98, 20, 14, 3.2, -30)]
    PLATEAUX = [  # terrain mis à plat : rectangle, hauteur, largeur du raccord
        ((-50, 50, 247, 290), 0., 12.), ((-120, -65, 128, 192), PLACES['Village'][1], 13.), ((-143, -101, 20, 80), PLACES['Temple'][1], 13.), ((-6, 30, 172, 204), PLACES['Baobab'][1], 16.), ((99, 144, 152, 190), PLACES['Epave'][1], 13.)]

    def dessiner(s, x, z):
        h = 1.9 + jumelle(lambda a, b: 1.5 * brume(a, b, 46, 63) + .45 * brume(a, b, 19, 64), x, z, 30.); h = s.bosses(h, x, z, s.COLLINES); h = s.aplanir(h, x, z, s.PLATEAUX)
        r = np.hypot(x, z); k = 1 - doux((r - 72) / 34); h = h * (1 - k) + FOND * k                       # la butte du volcan
        rampe = lambda a, b: (1 - doux((np.abs(a - 150) - 11) / 9)) * (b > 80) * (b < 126); y = np.interp(np.abs(z), (84, 88.4, 92.5, 122), (2., PLATEAU + .12, PLATEAU + .1, 2.2)); k = sum(deux_cotes(rampe, x, z)); h = h * (1 - k) + y * k      # la pente d'herbe qui monte au plateau, et plonge sous lui
        h = s.entailler(h, x, z); k = sum(deux_cotes(lambda a, b: 1 - doux(rect(a, b, 128.5, 205, 47, 77) / 6), x, z)); h = h * (1 - k) + np.minimum(h, MER) * k      # sous l'abri de la cascade
        # la rivière, le lagon et la crique : un fond plat, des berges
        e = np.minimum(s.vers(x, z, RIVES), np.minimum(*deux_cotes(lambda a, b: (np.hypot((a - LAGON[0]) / LAGON[2], (b - LAGON[1]) / LAGON[3]) - 1) * 18, x, z))) + 1.6 * jumelle(lambda a, b: brume(a, b, 11, 71), x, z); t = doux((e + 1.) / 8.5); h = np.minimum(h, (FOND_EAU - .25 * jumelle(lambda a, b: brume(a, b, 7, 72), x, z)) * (1 - t) + h * t)
        # la crête derrière le camp, couverte de jungle
        a = np.abs(x); w = np.abs(z); d = w - pied_crete(x) - .8 - 1.2 * brume(x, x * 0, 9, 31) * doux((a - 50) / 8); flanc = 9. * doux(d / 5.5) + 10. * doux((d - 7) / 17) + 3.6 * brume(x, z, 13, 32) * doux(d / 9); dos = 12.5 + 13. * doux((z - 284.5) / 8.5) + 2.6 * brume(x, z, 11, 33) * doux((z - 287) / 5); c = doux((a - 47) / 5); h = h + np.where(z > 225, dos * (1 - c) * (z > 282) + flanc * c, 0)
        # la mer : falaises, et deux longues plages
        d = s.hors_cote(x, z); p = np.maximum(doux((z - 128) / 14) * doux((236 - z) / 16) * (x > 0), doux((z - 124) / 14) * doux((206 - z) / 14) * (x < 0)); falaise = h * (1 - doux(d / 7)) - 12 * doux(d / 7) - 2.4 * doux((d + 5) / 6) * (1 - doux(d / 3)) * (h > 2.5); pente = MER - .2 * (d + 8); t = np.clip(.5 + (h - pente) / 6, 0, 1); sable = h * (1 - t) + pente * t - 1.5 * t * (1 - t); return falaise * (1 - p) + np.maximum(np.minimum(sable, np.where(d > 0, pente, 99)), -12) * p

    def cache(s, x, z):
        r = np.hypot(x, z); d = [np.abs(-x * sin(radians(a)) + z * cos(radians(a))) for a in (BRECHE, TUNNEL)]; return (r < 31.) | (rect(np.abs(x), z * np.sign(x), 140, 200, 26, 84) < 1) | (rect(np.abs(x), z * np.sign(x), 131, 200, 47, 77) < 1) | (r < 62) & (d[0] > LARGE_BRECHE + 3) & (d[1] > LARGE_TUNNEL + 3)      # le fond du cratère a son dessin ; sous la roche, rien
    def desert(s, x, z): return (z > pied_crete(x) + np.where(np.abs(x) < CAMP[1], 25, 3)) | (x > 130) & (z > 18) & (z < 90) & (x + np.minimum(z - 17, 91 - z) > 133.5)       # derrière le camp ; sous le massif

    def vu(s, x, z, h): x, z = np.where(z < 0, -x, x), np.abs(z); return np.where((x > 127) & (z > 16) & (z < 92), np.maximum(h, PLATEAU), h)      # la hauteur du sol qu'on voit : sur le massif, c'est son dessus
    @cached_property
    def _herbe(s): return s._verdure(*s.grille)
    def verdure(s, x, z): return s.lire(s._herbe, x, z)
    def _verdure(s, x, z):
        """De 0 (sable ou terre) à 1 (herbe)."""
        n = jumelle(lambda a, b: .7 * brume(a, b, 34, 11) + .5 * brume(a, b, 13, 12) + .22 * brume(a, b, 5, 13), x, z); h = s.vu(x, z, s.relief); plage = 1 - doux((h - MER - 1.6) / 3.2); route = 1 - doux((s._routes - .2) / 3.4); return doux((n + .95 - 1.9 * plage - 1.5 * route - 2.6 * (1 - doux((np.hypot(x, z) - 64) / 13)) - 3. * sum(deux_cotes(lambda a, b: 1 - doux(rect(a, b, CAMP[0] + 2, CAMP[1] - 2, CAMP[2] - 2, CAMP[3]) / 6), x, z))) / .8)      # au pied du volcan et dans la cour des camps, de la terre nue

    def teinte(s, x, z, ny):
        g = s.verdure(x, z)[..., None]; n = jumelle(lambda a, b: brume(a, b, 12, 21) * .6 + brume(a, b, 5, 22) * .4, x, z)[..., None]; m = jumelle(lambda a, b: brume(a, b, 55, 23), x, z)[..., None]; h = s.vu(x, z, s.hauteur(x, z))[..., None]
        sable, ocre = coul('F3DEAC') * (1 + .05 * n), coul('D9925A') * (1 + .07 * n); k = doux((h - MER - 2.6) / 2.2); nu = sable * (1 - k) + ocre * k; vif, fonce = coul('93CB45'), coul('5FA63A'); q = np.clip(.62 + n * .5 + m * .5, 0, 1); v = fonce * (1 - q) + vif * q; mi = nu * .45 + coul('B5BE5C') * .55
        c = np.where(g < .5, nu * (1 - 2 * g) + mi * 2 * g, mi * (2 - 2 * g) + v * (2 * g - 1)); r = np.hypot(x, z)[..., None]; k = 1 - doux((r - 66 - 6 * n) / 16); c = c * (1 - .8 * k) + coul('6E5A54') * (1 + .10 * n) * .8 * k   # la cendre, au pied du volcan
        m = 1 - doux((h - MER + .1) / 1.6); return c * (1 - m) + coul('CDB483') * m


SOL = Ile(); hauteur, normale, appui, aux_routes, hors_cote, verdure = SOL.hauteur, SOL.normale, SOL.appui, SOL.aux_routes, SOL.hors_cote, SOL.verdure
