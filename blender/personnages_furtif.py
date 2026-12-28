"""Furtif, l'éclaireur : tenue sombre, casque radio, foulard, genouillères."""
from humain_tenues import *

c = Corps({'head/head-oval': .3, 'chin/chin-width-incr': .25, 'chin/chin-prominent-incr': .25, 'nose/nose-greek-incr': .2, 'eyes/*-eye-scale-incr': .30, 'cheek/*-cheek-bones-incr': .2, 'forehead/forehead-scale-vert-decr': .25, 'mouth/mouth-scale-vert-decr': .45, 'mouth/mouth-lowerlip-volume-decr': .5, 'mouth/mouth-upperlip-volume-decr': .5, 'cheek/*-cheek-volume-decr': .5, 'head/head-fat-decr': .35, 'chin/chin-jaw-drop-incr': .15, 'chin/chin-height-incr': .15, **SOURIRE, **commun({}, nez=.25)}, corpulence(31, .82, .38, (.25, 0, .75)), haut=5.02)
OSSATURE, PALETTES = c.O, palettes(gris='4E5463', gris_noir='363B48', gris_clair='6D7484', nuit='2A2D36', botte='2C2A2C', fil='8E93A2', cuir_noir='26252A')
k = dict(peau='young_asian_male', poil='14110F', ton=(0.94, 0.835, 0.71), cils=.6); t = c.tete(sourcils=13, coupe=Coupe(.085, .012, .375, .02, 'cote', meches=.7)); H = -2.02; ch, pa = Habit(c, 'male_casualsuit01', image=CHEMISE), pantalon(c, H)


def pieces():
    T, J, Jn = tronc(c, ch, pa), jambe(c, pa), jambe(c)
    return adoucir([*peau_tete(t, ch, **k), yeux(t, '2E1C12'), *ecouteurs(t, arceau=.80), habit('chemise', ch, CAMO_SOMBRE, extra=ecusson(c)), habit('pantalon', pa, CAMO_SOMBRE, detail=.5), gants(OSSATURE), *porte_plaque(c, T, .12, .050, couleur='nuit', bord='equipe', haut=.98, chargeurs=3, coul_ch='gris_noir', sous=cheche(c, T, gros=.076, pan=False)), cheche(c, T, gros=.076, pan=True), *ceinturon(T, -.02, 'nuit', boucle_='acier'),
            *Botte(c, Jn, H).pieces(), *genouillere(c, J, 'noir', 'noir'), *etui(c, J, 'cuir_noir'), cargo(J, CAMO_SOMBRE, .9)])
