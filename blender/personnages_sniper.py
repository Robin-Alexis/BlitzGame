"""Sniper, le vieux tireur : chapeau de brousse, veste ouverte, foulard, jumelles, étui de cuisse."""
from humain_tenues import *

c = Corps({'head/head-rectangular': .35, 'chin/chin-width-incr': .4, 'nose/nose-hump-incr': .25, 'nose/nose-volume-incr': .15, 'eyes/*-eye-scale-incr': .15, 'cheek/*-cheek-bones-incr': .35, 'eyebrows/eyebrows-trans-down': .3, 'forehead/forehead-scale-vert-decr': .2, **SOURIRE, **commun({}, nez=.25)}, corpulence(54, .72, .44), haut=5.22)
OSSATURE, PALETTES = c.O, palettes()
k = dict(peau='old_caucasian_male', poil='8E8A84', sourcil='6A645E', barbe='A29E97', ton=(0.902, 0.826, 0.75), vif=.8); t = c.tete(sourcils=11, barbe=Barbe_(.80, .026, .034, 60000, .015), coupe=Coupe(.012, .012, .400, .10, 'cote')); H = -2.02
veste, devant, col, pa = Habit(c, 'male_casualsuit05', morceau(1600)), Habit(c, 'male_casualsuit05', morceau(308)), Habit(c, 'male_casualsuit05', morceau(234)), pantalon(c, H)


def pieces():
    T, J, Jn = tronc(c, veste, pa, devant), jambe(c, pa, veste), jambe(c); G = T.grossi(.03)
    return adoucir([*peau_tete(t, devant, col, **k), yeux(t, '6C7C82'), *chapeau(t, CAMO_CASQUE), habit('veste', veste, CAMO_HAUT, extra=ecusson(c)), habit('devant', devant, 'olive_noir', detail=.0), habit('col', col, 'veste_noire', detail=.0), habit('pantalon', pa, CAMO_BAS, detail=.5), gants(OSSATURE), cheche(c, T, gros=.074), epaulettes(c, T),
            *bandouliere(T, *BIAIS, demi=.046, epais=.022, cartouches=False, couleur='cuir'), *ceinturon(T, -.02, 'cuir_noir'), jumelles(G, .50), *Botte(c, Jn, H).pieces(), *etui(c, J), *genouillere(c, J, plaque='cuir')])
