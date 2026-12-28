"""Démolisseur, l'artificier : bonnet et lunettes, barbe rousse, grenades en bandoulière, sac."""
from humain_tenues import *

c = Corps({'head/head-round': .35, 'chin/chin-width-incr': .45, 'nose/nose-volume-incr': .2, 'eyes/*-eye-scale-incr': .15, 'cheek/*-cheek-volume-incr': .2, 'eyebrows/eyebrows-trans-down': .2, 'forehead/forehead-scale-vert-decr': .3, 'expression/units/caucasian/mouth-corner-puller': .25, **commun({}, nez=.10)}, corpulence(40, .88, .78), haut=5.12, tete=1.12, pieds=.09)
OSSATURE, PALETTES = c.O, palettes(ambre='F2B23C')
k = dict(peau=('young_caucasian_male', 'toigo_light_skin_male_ginger', .45), poil='7C3F1E', sourcil='6B3A1E', ton=(0.94, 0.849, 0.753), cils=.5); t = c.tete(sourcils=13, barbe=Barbe_(.80, .022, .024, 56000, .01), coupe=Coupe(.010, .010, .380, .07, 'arriere')); H, M_ = -2.10, .76; ch, pa = chemise(c, M_), pantalon(c, H)


def pieces():
    T, J, Jn = tronc(c, ch, pa), jambe(c, pa), jambe(c); G = T.grossi(.085)
    return adoucir([*peau_tete(t, ch, **k), yeux(t, '5C6A48'), bonnet(t, 'laine'), *masque_lunettes(t, .36, sur=t.nue.grossi(.044), verre='ambre'), habit('chemise', ch, 'coyote', extra=ecusson(c, .36)), habit('pantalon', pa, CAMO_BAS, detail=.5), bras_nus(c, M_ - .10, ch, **k), revers(c, ch, M_, couleur='coyote', demi=.066), gants(OSSATURE), *porte_plaque(c, T, .07, .074, couleur='gilet', bord='gilet_noir', haut=1.0, large=.40, chargeurs=0),
            *bandouliere(T.grossi(.066), *HAUT, demi=.044, epais=.020, cartouches=False, couleur='cuir_noir'), *[grenade(G, x, y, gros=1.15) for x, y in [(x, .95 - x * 1.483 - .06) for x in (-.13, .02, .17, .32)]], *ceinturon(T, -.03, 'coyote', demi=(.095, .120, .058)), *Botte(c, Jn, H, long=.84, large=.88).pieces(), cargo(J, CAMO_BAS, 1.05), *sac(T.grossi(.068), demi=(.27, .28, .14), couleur='olive', rouleau=None)])
