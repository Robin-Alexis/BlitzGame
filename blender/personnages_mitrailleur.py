"""Mitrailleur, le costaud : bandeau, bras nus, gilet de combat et deux bandes de cartouches."""
from humain_tenues import *

c = Corps({'head/head-square': .2, 'chin/chin-width-incr': .3, 'chin/chin-prominent-incr': .2, 'eyes/*-eye-scale-incr': .15, 'cheek/*-cheek-bones-incr': .3, 'eyebrows/eyebrows-trans-down': .15, 'torso/torso-vshape-incr': .35, **SOURIRE, **commun({}, nez=.25)}, corpulence(34, 1., .68, (0, 1, 0)), haut=5.34, tete=1.10, main=.40, pieds=.10)
OSSATURE, PALETTES = c.O, palettes()
k = dict(peau='young_african_male', poil='120D0B', ton=(1.62, 1.56, 1.52), vif=.85); t = c.tete(sourcils=12, barbe=Barbe_(.85, .013, .010, 40000, 0, -.62, bouc), coupe=Coupe(.004, .004, .375, .06, n=60000, long=.012, meches=0)); H = -2.10; ha, pa = Habit(c, 'male_casualsuit04', morceau(764)), pantalon(c, H)


def pieces():
    T, J, Jn = tronc(c, ha, pa), jambe(c, pa), jambe(c)
    return adoucir([*peau_tete(t, ha, **k, levres=.4, levre='7E5046'), yeux(t, '3B2416'), bandana(t), habit('haut', ha, 'olive', detail=0), habit('pantalon', pa, CAMO_BAS, detail=.5), bras_nus(c, .30, ha, **k), gants(OSSATURE), *porte_plaque(c, T, .10, .066, couleur='gilet', bord='gilet_noir', haut=.98, large=.40, chargeurs=0, ecart_cou=.125),
            *bandouliere(T.grossi(.05), *HAUT, demi=.068), *bandouliere(T.grossi(.058), *HAUT2, demi=.068, nom='bande2'), *ceinturon(T, -.03, 'cuir_noir', demi=(.085, .115, .055)), *Botte(c, Jn, H, long=.86, large=.90).pieces(), cargo(J, CAMO_BAS, 1.08), *genouillere(c, J, 'noir', 'noir')])
