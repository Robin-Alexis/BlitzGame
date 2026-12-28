"""Soldat, le fantassin : casque sous housse, lunettes, radio, gilet de combat, sac à dos."""
from humain_tenues import *

c = Corps({'head/head-square': .40, 'chin/chin-width-incr': .40, 'chin/chin-prominent-incr': .25, 'chin/chin-jaw-drop-decr': .2, 'nose/nose-hump-incr': .12, 'eyes/*-eye-scale-incr': .20, 'cheek/*-cheek-bones-incr': .25, 'eyebrows/eyebrows-trans-down': .25, 'forehead/forehead-scale-vert-decr': .3, **SOURIRE, **commun({}, nez=.35)}, corpulence(33, .82, .50))
OSSATURE, PALETTES = c.O, palettes()
k = dict(peau='young_caucasian_male2', poil='33241B', ton=(0.94, 0.857, 0.778)); t = c.tete(sourcils=8, barbe=Barbe_(.50), coupe=Coupe(.004, .004, .375, .05, meches=0)); H, M_ = -2.16, 1.42; ch, pa = chemise(c, M_), pantalon(c, H)


def pieces():
    T, J, Jn = tronc(c, ch, pa), jambe(c, pa), jambe(c); ct = coiffer(t); fo = cheche(c, T, pan=False, gros=.066)
    return adoucir([*peau_tete(t, ch, **k), yeux(t, '56676E'), *casque_leger(ct, CAMO_CASQUE), *masque_lunettes(ct, .400, sur=oeuf(*DOME)), *ecouteurs(t), habit('chemise', ch, CAMO_HAUT, extra=ecusson(c)), habit('pantalon', pa, CAMO_BAS, detail=.5), bras_nus(c, M_ - .12, ch, **k), revers(c, ch, M_, couleur='veste_noire'), gants(OSSATURE),
            *porte_plaque(c, T, .09, couleur='coyote', bord='coyote_noir', sous=fo), *ceinturon(T, -.02, 'coyote'), epaulettes(c, T), fo, *radio(T, x=-.285, y=.93, epais=.05), *guetre(c, Jn, H, couleur='coyote'), *brodequins(c), cargo(J, CAMO_BAS), *sac(T.grossi(.055), demi=(.27, .29, .14), couleur='coyote')])
