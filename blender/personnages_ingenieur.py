"""Ingénieur, le jeune du génie : casquette, gilet à poches, outils à la ceinture, genouillères."""
from humain_tenues import *

c = Corps({'head/head-triangular': .25, 'chin/chin-width-incr': .1, 'nose/nose-point-up': .25, 'eyes/*-eye-scale-incr': .30, 'mouth/mouth-scale-horiz-incr': .15, 'ears/*-ear-wing-incr': .3, 'forehead/forehead-scale-vert-decr': .3, 'eyebrows/eyebrows-trans-down': .1, 'expression/units/caucasian/mouth-corner-puller': .30, **commun({}, nez=.45)}, corpulence(24, .68, .44), haut=5.00)
OSSATURE, PALETTES = c.O, palettes(ambre='F2B23C')
k = dict(peau='toigo_light_skin_male_freckles', poil='B08350', sourcil='80603C', ton=(0.92, 0.834, 0.744), cils=.45); t = c.tete(sourcils=3, coupe=Coupe(.020, .010, .365, .02, 'avant')); H, M_ = -2.10, .78; ch, pa = chemise(c, M_), pantalon(c, H)


def pieces():
    T, J, Jn = tronc(c, ch, pa), jambe(c, pa), jambe(c)
    return adoucir([*peau_tete(t, ch, **k), yeux(t, '50707F'), *casquette(t, 'veste', 'veste_noire', militaire=True), habit('chemise', ch, 'olive', extra=ecusson(c, .36)), habit('pantalon', pa, 'olive_noir', detail=.5), bras_nus(c, M_ - .10, ch, **k), revers(c, ch, M_, couleur='olive', demi=.066), gants(OSSATURE),
            gilet(c, T, .10, .050, ouvert=.045, couleur='gilet', bord='gilet_noir'), poche(T.grossi(.05), .235, .33, (.108, .120, .040), couleur='gilet', droit=.8, sale=.15), poche(T.grossi(.05), .235, .70, (.098, .082, .030), couleur='gilet', droit=.6, sale=.1), *ceinture(T, -.02, demi=.085), *outils(T.grossi(.03), 1.0, -.08), poche(T.grossi(.034), .20, -.05, (.105, .120, .056), depuis=(0, -.05, 0), vers_=(-.50, 0, -.86), couleur='cuir', droit=.9, sort=.8, double=False),
            *Botte(c, Jn, H).pieces(), *genouillere(c, J, 'noir', 'gilet'), cargo(J, 'olive_noir')])
