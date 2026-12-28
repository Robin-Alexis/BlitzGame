"""Médecin, le soigneur : gilet matelassé, stéthoscope, sacoche et brassard au coeur."""
from humain_tenues import *

c = Corps({'head/head-oval': .3, 'chin/chin-width-incr': .3, 'eyes/*-eye-scale-incr': .28, 'cheek/*-cheek-bones-incr': .3, 'eyebrows/eyebrows-trans-down': .15, 'forehead/forehead-scale-vert-decr': .2, **SOURIRE, **commun({}, nez=.45)}, corpulence(28, .74, .45, (.45, .55, 0)), haut=5.10)
OSSATURE, PALETTES = c.O, palettes()
k = dict(peau='middleage_african_male', poil='17110E', ton=(1.95, 1.86, 1.78), vif=.72); t = c.tete(sourcils=5, barbe=Barbe_(.60, .012, .006, 42000), coupe=Coupe(.014, .006, .370, .02, 'avant', long=.014, meches=.2)); H, M_ = -2.16, 1.42; ch, pa = chemise(c, M_), pantalon(c, H)


def pieces():
    T, J, Jn = tronc(c, ch, pa), jambe(c, pa), jambe(c); G = T.grossi(.056)
    return adoucir([*peau_tete(t, ch, **k, levres=.45, levre='8E5B4E'), yeux(t, '5E4327'), *casquette(t, 'gilet', 'gilet_noir', militaire=True, signe=coeur), habit('chemise', ch, 'sable'), habit('pantalon', pa, CAMO_BAS, detail=.5), bras_nus(c, M_ - .12, ch, **k), revers(c, ch, M_, couleur='sable'), gants(OSSATURE), gilet(c, T, .10, .052, ouvert=.03, piqure=lambda P: np.abs(np.mod(P[:, 1], .17) - .085)), poche(G, .23, .34, (.100, .115, .040), couleur='blanc', droit=.8, sale=.1), brassard(c, ch, .50, couleur='blanc', signe=coeur), epaulettes(c, T.grossi(.045), 'gilet_noir'),
            *stethoscope(c, T.grossi(.05)), sacoche(T.grossi(.02), signe=coeur, couleur='blanc'), *bandouliere(T.grossi(.048), *BIAIS2, demi=.034, epais=.018, cartouches=False, couleur='toile'), *ceinturon(T, -.02, 'toile'), *guetre(c, Jn, H), *brodequins(c), cargo(J, CAMO_BAS)])
