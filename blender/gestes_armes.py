"""Les gestes des 31 armes : sortie, repos, course, tir, recharge, coup de crosse, rangement.
Chaque famille de recharge est une fonction ; les réglages propres à une arme sont dans REGLAGES, la façon de la tenir dans tenues.py.
La main gauche recharge et arme, la droite reste sur la poignée (sauf pour un verrou ou un levier placé à droite) ; une main s'ouvre avant de saisir (Clip.saisir) et avant de partir (Clip.lacher).
Unités : studs, degrés, secondes. Axes de l'arme : x droite, y avant, z haut."""
import json, os
from gestes import *
import tenues

# poids 0 (léger) à 1 (lourd) ; recul = force du coup
REGLAGES = {
    'Plombier': dict(poids=.35, recul=.5),
    'Cadence': dict(poids=.35, recul=.45),
    'Camembert': dict(poids=.5, recul=.5),
    'Tempete': dict(poids=.45, recul=.6),
    'GrosseMarthe': dict(poids=1, recul=.5, capot=-72, avance=.1),
    'ScieSauteuse': dict(poids=.9, recul=.5, capot=-68, avance=.55),
    'Mitrailleuse': dict(poids=1, recul=.35, capot=-60),
    'Sirop': dict(poids=.45, recul=1.1),
    'PiqureDeRappel': dict(poids=.5, recul=2.0),
    'Babouchka': dict(poids=.5, recul=1.5),
    'LongueVue': dict(poids=.6, recul=2.1),
    'PointFinal': dict(poids=.75, recul=1.9),
    'GrandFroid': dict(poids=.6, recul=1.5),
    'PereFouettard': dict(poids=.6, recul=1.35),
    'Paratonnerre': dict(poids=.65, recul=1.6),
    'CourantDAir': dict(poids=0, recul=0, course=dict(place=(1.15, 2.7, -2.3), tourne=(6, 20, 58))),
    'EtoilesDAcier': dict(poids=0, recul=0, course=dict(place=(1.1, 2.7, -1.95), tourne=(30, 20, 24))),
    'QuatreHeures': dict(poids=1, recul=2.0, course=dict(place=(1.0, 2.7, -3.35), tourne=(0, -6, 66))),
    'Barbecue': dict(poids=.95, recul=2.0),
    'Etincelle': dict(poids=.4, recul=.38, detour=(-1.05, .75, .0)),  # la bobine est large : la main la contourne avant de monter au levier
    'Notaire': dict(poids=.1, recul=1.0),
    'Facteur': dict(poids=.1, recul=1.0, detente=.08),
    'GrosMot': dict(poids=.2, recul=1.8),
    'Burette': dict(poids=.3, recul=.45),
    'Balai': dict(poids=.2, recul=.6),
    'PainDEpices': dict(poids=.55, recul=1.3),
    'GrandCerf': dict(poids=.5, recul=1.3, course=dict(place=(.95, 2.4, -2.62), tourne=(0, -10, 66))),
    'ChaudLesMarrons': dict(poids=1, recul=2.6, course=dict(place=(1.0, 2.6, -3.0), tourne=(0, -6, 68))),
    'PapierCadeau': dict(poids=.45, recul=.5),
    'DouzeCoups': dict(poids=.35, recul=.8, course=dict(place=(1.0, 3.6, -3.5), tourne=(-4, -16, 34), balance=(.34, 3))),
    'Grigri': dict(poids=.15, recul=0, course=dict(place=(1.3, 2.75, -2.3), tourne=(-12, -34, 4))),  # en courant, seule la griffe dépasse, pointée vers le haut à gauche
}
for _n, (_c, _) in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cadences.json'))).items(): REGLAGES[_n]['cadence'] = _c  # tirs par minute : l'animation de tir tient dans cet intervalle
HORS_G = pose((-1.05, .9, -2.9), (0, .5, .86))  # main gauche hors champ (repère de la caméra)
SACOCHE = (-.95, 1.0, -3.1)  # où l'on prend un chargeur neuf (repère de la caméra)
DEVANT = (-1.9, 2.2, -3.4)   # le même, pour ce qui se charge par la bouche
OUVERTE, SOUPLE, PINCE = (.15, .1, .2), (.72, .7, .75), (.55, .45, .35)


def P(c, nom='repos'): return c.f['prises'][nom]
def repos_g(c, *T):
    """La main gauche est à sa place habituelle à ces instants."""
    if 'repos' in c.f['prises']: [c.main('G', t, P(c)) for t in T]
    return c


def repos_d(c, *T): [c.main('D', t, P(c, 'droite')) for t in T]; return c
def a_une_main(f): return 'repos' not in f['prises']  # pistolets, couteau, bâton : la main gauche attend hors champ
def quitter(c, t, d=.13): return c.main('G', t, HORS_G, 'Camera', SOUPLE) if a_une_main(c.f) else c.lacher('G', t, P(c), None, d)  # la main gauche lâche sa place habituelle
def revenir(c, t, d=.18): return c.main('G', t, HORS_G, 'Camera', SOUPLE) if a_une_main(c.f) else c.saisir('G', t, P(c), None, d)  # et y revient : elle tient à l'instant t
def decaler(p, x=0, y=0, z=0): return {**p, 'c': np.asarray(p['c'], float) + (x, y, z), 'nom': None, 'genre': None}  # même main, ailleurs


def passer(c, t, x, y, z, nom='repos'):
    """La main gauche contourne l'arme par ce point (repère de l'arme), doigts souples, tournée comme dans la prise « nom »."""
    return c.main('G', t, {**P(c, nom), 'c': np.array([x, y, z], float), 'nom': None, 'genre': None}, None, SOUPLE)


def par_la_gauche(c, t, y=-.3, z=-.2, x=-.95): p = P(c)['c']; return passer(c, t, x, p[1] + y, p[2] + z)  # le long du flanc gauche, près de la prise habituelle
def par_dessus(c, t, x=-.35, z=.65): p = P(c, 'levier')['c']; return passer(c, t, x, p[1], p[2] + z, 'levier')  # au-dessus du levier


# ================================================================ gestes communs
def repos(f, r):
    """Respiration : boucle de 4 s."""
    c = Clip('Repos', f, 4, True); p = .7 + .5 * r['poids']
    return c.onde(lambda t: (.012 * sin(pi * t / 2), 0, .022 * p * sin(pi * t), .45 * p * sin(pi * t + .7), .35 * sin(pi * t / 2 + .4), .3 * sin(pi * t / 2)))


# Tenue pendant la course : place de la poignée devant l'œil, orientation de l'arme par rapport à l'écran (nez en l'air, penchée à droite, tournée à gauche), coude droit, balancement (côté, tangage)
EN_TRAVERS = dict(place=(1.0, 2.2, -2.3), tourne=(1, -8, 74), coude=(2.9, -.6, -2.9), balance=(.56, 4.5))  # arme longue : couchée en travers du bas de l'écran, canon à gauche
LEVE = dict(place=(1.34, 3.2, -1.5), tourne=(80, 78, 0), coude=(.85, .9, -4.), balance=(.3, 5))             # pistolet : canon en l'air, près de l'œil, à droite
BAS = dict(place=(.95, 2.6, -1.75), tourne=(38, -6, 26), coude=(1.6, -.6, -3.8), balance=(.24, 6))           # ce qui se tient à une main sans être un pistolet


def allure(f, r):
    a = r.get('course', {}); base = LEVE if f['recharge'] in ('pistolet', 'barillet', 'lame') else BAS if a_une_main(f) else EN_TRAVERS; return {**base, **a}


def devant(f, place, tan, rou, lac):
    """Réglage (x, y, z, tan, rou, lac) qui met la poignée à cette place devant l'œil, l'arme tournée ainsi par rapport à l'écran."""
    c = Clip('', f, 1); q = inv(OEIL) @ np.array([*place, 1.]); M = (OEIL[:3, :3] @ c.base[:3, :3]).T @ mat(tan=tan, rou=rou, lac=lac)[:3, :3]
    return np.array([*(q[:3] - c.p0), degrees(np.arcsin(np.clip(M[2, 1], -1, 1))), degrees(np.arctan2(-M[2, 0], M[2, 2])), degrees(np.arctan2(-M[0, 1], M[1, 1]))])


def course(f, r):
    """Course : l'arme balance d'un pied sur l'autre et s'attarde à chaque bout (boucle de deux pas)."""
    p = r['poids']; c = Clip('Course', f, .8 + .08 * p, True); w = 2 * pi / c.duree; a = allure(f, r); b = devant(f, a['place'], *a['tourne']); cote, tangue = a['balance']
    va = lambda q: 1.125 * sin(q) + .125 * sin(3 * q)  # comme un sinus, plus plat aux extrémités
    c.main('D', 0, {**P(c, 'droite'), 'coude': a['coude']})
    if not a_une_main(f): c.main('G', 0, P(c))
    return c.onde(lambda t: b + np.array([cote * va(w * t), .05 * cos(2 * w * t), .07 * cos(2 * w * t + .4) - .03, tangue * va(w * t - .35), .5 * tangue * sin(w * t - .2), .45 * tangue * sin(w * t - .5)]))


def crosse_en_bois(f): return f['droite']['axe'][1] > .52 and 'repos' in f['prises']  # la main droite tient le col de la crosse
def legere(f, r): return r['poids'] <= .2


def sortie(f, r):
    p = r['poids']; d = .42 + .16 * p; c = Clip('Sortie', f, d)
    if crosse_en_bois(f): c.arme(0, -.15, -.1, -2.3, 24, -16, 16)  # le nez en l'air : l'avant-bras reste hors champ
    else: c.arme(0, -.1, -.25, -1.7, -42, -26, 14)
    c.arme(d * .62, .02, .06, .07, 4.5, 3, -1.5).arme(d, 0); c.choc(d * .62, z=-.02, tan=-1.2, freq=7)
    if 'repos' in f['prises']: c.main('G', 0, HORS_G, 'Camera', .4).main('G', d * .22, HORS_G, 'Camera', .3); revenir(c, d - .02)
    return c.marque(.06, 'sortie')


def rangement(f, r):
    d = .24 + .06 * r['poids']; c = Clip('Rangement', f, d); k = crosse_en_bois(f); c.arme(0).arme(d, -.05, -.1 if k else -.2, -2.3 if k else -1.8, 20 if k else -38, -12 if k else -20, 10, 'frappe').marque(0, 'rangement')
    if 'repos' in f['prises']: c.lacher('G', 0, P(c), None, .1).main('G', d * .9, HORS_G, 'Camera', .4)  # la main gauche lâche l'arme avant qu'elle ne plonge
    return c


def melee(f, r):
    """Coup de crosse : élan, frappe vers le centre, retour."""
    p = r['poids']; d = .5 + .12 * p; c = Clip('Melee', f, d)
    if f['recharge'] == 'sort': c.arme(0).arme(d * .2, .18, -.35, .34, 38, 16, -10).arme(d * .4, -.52, .75, .02, -58, -16, 14, 'frappe').arme(d * .54, -.58, .66, -.1, -64, -20, 16).arme(d, 0)  # un coup de bâton
    elif legere(f, r): c.arme(0).arme(d * .2, .3, -.35, .25, 34, -14, -18).arme(d * .4, -.5, .7, .28, -8, 26, 32, 'frappe').arme(d * .54, -.56, .6, .2, -11, 30, 35).arme(d, 0)
    elif crosse_en_bois(f): c.arme(0).arme(d * .2, .2, -.4, .06, 12, -14, -10).arme(d * .4, -.7, .8, .34, 20, 40, 34, 'frappe').arme(d * .54, -.76, .7, .26, 16, 44, 37).arme(d, 0)
    else: c.arme(0).arme(d * .2, .22, -.42, .02, 6, -16, -16).arme(d * .4, -.78, .75, .3, 16, 48, 52, 'frappe').arme(d * .54, -.84, .66, .22, 12, 52, 56).arme(d, 0)
    return c.choc(d * .4, x=.05, y=-.12, rou=3, lac=-3, freq=9).marque(d * .12, 'elan').marque(d * .4, 'coup')


def tir_base(f, r, course_culasse=0, duree=None):
    """Recul : l'arme part en arrière d'un coup et revient en douceur. Un fusil à lunette vient cogner tout près du joueur."""
    k = r['recul']; intervalle = 60 / r['cadence']; d = duree or max(.1, min(intervalle, .2 + .11 * k)); c = Clip('Tir', f, d); q = min(.05, d * .3)
    c.arme(0).arme(q, .006 * k, (-.085 * k - .02) * (2.6 if f.get('optique') else 1), .014 * k, 1.75 * k, .7 * k, -.25 * k, 'lache')
    if d > .22: c.arme(min(d * .6, .3), -.002 * k, .012 * k, -.006 * k, -.3 * k, -.2 * k, 0)
    c.arme(min(d, .55) if d > .22 else d, 0).marque(0, 'tir')
    if course_culasse: c.piece('Culasse', 0).piece('Culasse', min(.04, d * .35), y=-course_culasse, c='lache').piece('Culasse', min(.12, d), c='frappe')
    p = P(c, 'droite'); c.main('D', 0, p, None, np.add(p['doigts'], (0, r.get('detente', .2), 0))); return repos_d(c, min(.12, d))  # l'index presse la détente


# ================================================================ morceaux de recharge
def presenter(c, t0, t1, t2, t3, x=-.5, y=.12, z=.74, tan=17, rou=30, lac=9):
    """L'arme monte au centre, montre son flanc, puis redescend."""
    v = dict(x=x, y=y, z=z, tan=tan, rou=rou, lac=lac); w = {k: a * f for (k, a), f in zip(v.items(), (1.06, 1, .94, .9, 1.08, 1.05))}
    return c.arme(0).arme(t0, 0).arme(t1, **v).arme(t2, **w).arme(t3, 0)


def changer(c, piece, prise, prend, sort, revient, entre, retrait, ecart=.55, sacoche=SACOCHE, garde=.05):
    """La main saisit une pièce, la retire, disparaît avec, revient avec une neuve, l'enclenche et la lâche.
    retrait = déplacement (x, y, z) pour dégager la pièce de son logement."""
    x, y, z = retrait; m = lambda k: dict(x=x * k, y=y * k, z=z * k)
    c.piece(piece, 0).piece(piece, prend).piece(piece, prend + (sort - prend) * .45, **m(1)).piece(piece, sort, *sacoche, tan=-25, rou=-20, parent='Camera')
    c.piece(piece, revient, *sacoche, tan=-20, rou=-15, parent='Camera').piece(piece, entre - (entre - revient) * .34, **m(1.04)).piece(piece, entre - (entre - revient) * .2, **m(ecart)).piece(piece, entre, c='frappe')
    c.saisir('G', prend, prise, piece).lacher('G', entre + garde, prise, piece); return c.marque(prend + .03, 'chargeurSorti').marque(entre, 'chargeurEntre')


def armer(c, t, recul, tire=.13, tient=.05):
    """La main gauche vient sur le levier (elle le tient à t), le tire et le lâche : il revient claquer. Rend l'instant où il est lâché."""
    p = P(c, 'levier'); a = t + .02 + tire; b = a + tient; c.piece('Culasse', 0).piece('Culasse', t + .02).piece('Culasse', a, y=-recul).piece('Culasse', b, y=-recul).piece('Culasse', b + .06, c='frappe')
    c.saisir('G', t, p, 'Culasse', .14).main('G', b, p, 'Culasse'); q = decaler(p, y=-recul); o = np.minimum((.2, .2, .25), p['doigts']); c.main('G', b + .04, q, None, o).main('G', b + .14, {**approche(q, 'G', .3), 'genre': None}, None, o)
    c.choc(a, y=-.02, tan=.8).choc(b + .06, y=.05, tan=-1.6, rou=1.2, freq=9).marque(a - .04, 'culasseArriere').marque(b + .05, 'culasseAvant'); return b


def armer_droite(c, t, recul, tire=.13, tient=.05):
    """Levier sur le flanc droit : la main droite quitte la poignée, le tire (elle le tient à t), le lâche et revient. Rend l'instant où elle est revenue."""
    p, d = P(c, 'bouton'), P(c, 'droite'); a = t + .02 + tire; b = a + tient; c.piece('Culasse', 0).piece('Culasse', t + .02).piece('Culasse', a, y=-recul).piece('Culasse', b, y=-recul).piece('Culasse', b + .06, c='frappe')
    repos_d(c, 0); c.lacher('D', t - .4, d, None, .1, ecart=.2).saisir('D', t, p, 'Culasse', .13).main('D', b, p, 'Culasse'); q = decaler(p, y=-recul); o = np.minimum((.2, .2, .25), p['doigts']); c.main('D', b + .04, q, None, o).main('D', b + .13, {**approche(q, 'D', .2), 'genre': None}, None, o).saisir('D', b + .38, d, None, .13, ecart=.2)
    c.choc(a, y=-.02, tan=.8).choc(b + .06, y=.05, tan=-1.6, rou=1.2, freq=9).marque(a - .04, 'culasseArriere').marque(b + .05, 'culasseAvant'); return b + .38


# ================================================================ familles de recharge
def droit(f, r):
    """Chargeur droit sous l'arme : on le retire, on en claque un neuf, on tire la culasse. Levier à droite : la main gauche reprend l'arme, qui se couche, et la droite l'arme."""
    droite = 'bouton' in f['prises']; e, l = (1.2, 1.98) if droite else (1.24, 1.8 if 'detour' in r else 1.72); c = Clip('Recharge', f, l + (.7 if droite else .84)); D = c.duree  # chargeur en place, levier tenu
    v = dict(x=-.5, y=.12, z=.7, tan=17, rou=30, lac=9)
    c.arme(0).arme(.02, 0).arme(.3, **v).arme(e + .01, -.53, .12, .66, 15, 32, 9.5)
    if droite: c.arme(l - .1, -.34, .12, .42, 10, -26, 7).arme(l + .24, -.32, .06, .4, 11, -24, 7)
    else: c.arme(l - .1, -.46, .12, .6, 12, 20, 8).arme(l + .22, -.44, .1, .58, 11, 18, 8)
    c.arme(D - .05, 0); repos_g(c, 0); quitter(c, .03); changer(c, 'Chargeur', P(c, 'chargeur'), .42, .78, .88, e, (0, -.05, -1.35))
    c.choc(.48, z=.03, tan=1.2).choc(e, z=.07, tan=2.6, rou=-1.5, freq=9)
    if droite: revenir(c, e + .5); armer_droite(c, l, .34); return repos_g(c, D)
    if 'detour' in r: passer(c, l - .27, *r['detour'])
    b = armer(c, l, .34) + .14; par_la_gauche(c, b + .16); return revenir(c, D - .04)


def cote(f, r):
    """Chargeur sur le flanc gauche : la main qui le tient l'arrache, en remet un, puis l'arme se couche et la main tire le levier par-dessus."""
    c = Clip('Recharge', f, 2.46); D = c.duree; q = P(c)
    c.arme(0).arme(.22, -.1, .06, .26, 8, 10, -5).arme(1.24, -.1, .06, .24, 8, 12, -5).arme(1.64, .0, .1, .34, 7, -50, 3).arme(1.98, .0, .06, .32, 7, -50, 3).arme(D - .04, 0)
    repos_g(c, 0); x, y, z = (-1.45, -.05, -.05); m = lambda k: dict(x=x * k, y=y * k, z=z * k)
    c.piece('Chargeur', 0).piece('Chargeur', .2).piece('Chargeur', .38, **m(1)).piece('Chargeur', .64, *SACOCHE, tan=-25, rou=-20, parent='Camera').piece('Chargeur', .84, *SACOCHE, tan=-20, rou=-15, parent='Camera').piece('Chargeur', 1.08, **m(1)).piece('Chargeur', 1.14, **m(.6)).piece('Chargeur', 1.24, c='frappe')
    c.main('G', .02, q, 'Chargeur').lacher('G', 1.3, q, 'Chargeur'); c.marque(.24, 'chargeurSorti').marque(1.24, 'chargeurEntre'); armer(c, 1.72, .45); revenir(c, D - .04)
    return c.choc(.26, x=-.03, rou=-1.5).choc(1.24, x=.08, rou=3.2, lac=-1.6, freq=9)


def tambour(f, r):
    """Tambour plat : il glisse vers la gauche."""
    c = Clip('Recharge', f, 2.95); D = c.duree; presenter(c, .02, .32, 1.56, D - .08, x=-.34, z=.42, tan=12, rou=22, lac=8); repos_g(c, 0); quitter(c, .08)
    changer(c, 'Chargeur', P(c, 'chargeur'), .44, .9, 1.08, 1.52, (-1.15, 0, -.22)); c.choc(.52, x=-.03, rou=-2).choc(1.52, x=.08, z=.03, rou=3.4, freq=9)
    b = armer(c, 2.0, .34) + .14; par_la_gauche(c, b + .15, -.35, -.25); return revenir(c, D - .06)


def bande(f, r):
    """Mitrailleuse : capot ouvert, caisse changée, capot refermé d'une tape, levier tiré."""
    c = Clip('Recharge', f, 4.0); D = c.duree; a = r['capot']; k, t = P(c, 'capot'), P(c, 'tape'); v = r['avance'] - .1  # poussée vers l'avant : le bras ne passe pas devant les yeux
    c.arme(0).arme(.02, 0).arme(.36, -.42, v, .3, 8, 20, 10).arme(2.6, -.44, v, .28, 7, 21, 10.5).arme(3.02, -.2, v + .05, .3, 6, -34, 5).arme(3.36, -.2, v + .05, .28, 6, -34, 5).arme(D - .08, 0); repos_g(c, 0); quitter(c, .03)
    c.piece('Capot', 0).piece('Capot', .56).piece('Capot', .84, tan=a).piece('Capot', .95, tan=a * .9).piece('Capot', 2.44, tan=a * .94).piece('Capot', 2.7, c='frappe')
    par_la_gauche(c, .25, -.8, 0); c.saisir('G', .54, k, 'Capot').lacher('G', .74, k, 'Capot', .12); changer(c, 'Chargeur', P(c, 'caisse'), 1.18, 1.55, 1.68, 2.08, (-1.0, 0, -.1))
    c.main('G', 2.48, approche(t, 'G', .3), 'Capot').main('G', 2.58, t, 'Capot').main('G', 2.74, t, 'Capot').main('G', 2.84, approche(t, 'G', .4), 'Capot')
    c.choc(.56, z=.03, tan=1).choc(1.24, x=-.03, rou=-2).choc(2.08, z=-.05, rou=-2.5, freq=8).choc(2.7, z=-.09, tan=-3.2, freq=9).marque(.55, 'capotOuvert').marque(2.7, 'capotFerme')
    b = armer(c, 3.1, .42, .15) + .14
    if P(c, 'levier')['c'][0] > .15: par_dessus(c, b + .09)
    par_la_gauche(c, b + .19); return revenir(c, D - .06)


def sirop(f, r):
    """Flacon de sirop vissé sur le siphon, tête en bas : il s'arrache vers le haut."""
    c = Clip('Recharge', f, 2.76); D = c.duree; c.arme(0).arme(.02, 0).arme(.3, -.1, .3, -.02, 5, -64, -4).arme(1.42, -.1, .3, -.03, 5, -61, -4).arme(1.82, -.3, .16, .4, 11, 12, 6).arme(2.16, -.28, .15, .38, 10, 11, 5).arme(D - .06, 0); repos_g(c, 0); quitter(c, .02)
    changer(c, 'Chargeur', P(c, 'chargeur'), .48, .88, 1.0, 1.38, (.625, -.05, .227), sacoche=(-2.3, 1.5, -2.6)); c.choc(.56, z=.05, tan=1.5).choc(1.38, z=-.1, tan=-2.8, freq=8)
    b = armer(c, 1.9, .36) + .14; par_la_gauche(c, b + .16); return revenir(c, D - .06)


def tir_pompe(f, r):
    """Coup de fusil puis coup de pompe : la main gauche tire et repousse la pompe."""
    c = tir_base(f, r, duree=1.15); c.piece('Pompe', 0).piece('Pompe', .42).piece('Pompe', .56, y=-.62).piece('Pompe', .64, y=-.62).piece('Pompe', .78, c='frappe')
    c.main('G', 0, P(c), 'Pompe').main('G', .9, P(c), 'Pompe').arme(.36, 0).arme(.56, -.04, -.12, .08, 7, 6, 2).arme(.66, -.04, -.1, .08, 6.5, 6, 2).arme(.8, -.01, .04, .01, 0, 1, 0).arme(1.05, 0)
    return c.choc(.56, y=-.04, tan=1).choc(.78, y=.06, tan=-1.6, freq=9).marque(.5, 'pompeArriere').marque(.71, 'pompeAvant')


POMPE_T = dict(x=-.32, y=-.1, z=.46, tan=16, rou=40, lac=10)
ATTENTE = (-.3, -.25, -1.15)  # la main gauche entre deux cartouches, par rapport à la fenêtre de chargement


def pompe_debut(f, r):
    c = Clip('RechargeDebut', f, .4); c.arme(0).arme(.38, **POMPE_T); repos_g(c, 0); quitter(c, .04); return c.main('G', .4, decaler(P(c, 'cartouche'), *ATTENTE), None, .9)


def pompe_balle(f, r):
    """Une cartouche glissée dans l'arme (joué une fois par cartouche)."""
    c = Clip('RechargeBalle', f, .5); p = P(c, 'cartouche'); base = decaler(p, *ATTENTE); c.arme(0, **POMPE_T).arme(.5, **POMPE_T)
    c.main('G', 0, base, None, .9).main('G', .1, decaler(p, -.35, -.4, -1.4), None, .9).main('G', .12, p, 'Cartouche').main('G', .36, p, 'Cartouche').main('G', .5, base, None, .9)
    c.piece('Cartouche', 0, -.25, -.35, -1.3, tan=-12).piece('Cartouche', .1, -.25, -.35, -1.3, tan=-12).piece('Cartouche', .27, 0, -.42, -.16, tan=12).piece('Cartouche', .36, 0, -.05, -.02, tan=6).piece('Cartouche', .42, 0, .5, .12, c='frappe')
    c.voir('Cartouche', .1).cacher('Cartouche', .42); return c.choc(.4, y=.05, z=.04, tan=1.6, freq=9).marque(.4, 'balle')


def pompe_fin(f, r):
    c = Clip('RechargeFin', f, .8); c.arme(0, **POMPE_T).arme(.34, -.1, -.1, .16, 8, 10, 4).arme(.5, -.02, .03, .02, 1, 2, 0).arme(.77, 0)
    c.main('G', 0, decaler(P(c, 'cartouche'), *ATTENTE), None, .9).saisir('G', .28, P(c), 'Pompe', .13).main('G', .59, P(c), 'Pompe'); c.piece('Pompe', 0).piece('Pompe', .28).piece('Pompe', .39, y=-.62).piece('Pompe', .44, y=-.62).piece('Pompe', .55, c='frappe')
    return c.choc(.55, y=.06, tan=-1.8, freq=9).marque(.35, 'pompeArriere').marque(.48, 'pompeAvant')


def verrou_ouvrir(c, t, p):
    """La main droite, déjà sur le bouton, lève le verrou puis tire la culasse : rend l'instant où elle est ouverte."""
    c.piece('Culasse', t + .02).piece('Culasse', t + .13, rou=-58).piece('Culasse', t + .3, y=-.78, rou=-58); return t + .3


def verrou_fermer(c, t, p):
    c.piece('Culasse', t, y=-.78, rou=-58).piece('Culasse', t + .16, rou=-58, c='doux').piece('Culasse', t + .28, c='frappe'); return t + .3


def tir_verrou(f, r):
    """Coup de fusil, puis la main droite manœuvre le verrou."""
    c = tir_base(f, r, duree=min(60 / r['cadence'] - .1, 1.75)); p = P(c, 'bouton'); c.lacher('D', .42, P(c, 'droite'), None, .1, ecart=.2).saisir('D', .68, p, 'Culasse', .13)
    c.piece('Culasse', 0); a = verrou_ouvrir(c, .68, p); verrou_fermer(c, a + .08, p); fin = a + .4; c.lacher('D', fin, p, 'Culasse', .09, ecart=.2).saisir('D', fin + .27, P(c, 'droite'), None, .13, ecart=.2)
    c.arme(.5, 0).arme(.74, -.1, -.05, .1, 5, -9, 5).arme(a, -.1, -.14, .1, 8, -10, 5).arme(a + .24, -.07, .02, .05, 2, -8, 3).arme(fin, -.05, 0, .03, 2, -4, 2).arme(c.duree - .05, 0)
    return c.choc(a, y=-.04, tan=1).choc(a + .24, y=.05, tan=-1).marque(.7, 'verrouLeve').marque(a - .04, 'culasseArriere').marque(a + .24, 'culasseAvant')


def verrou(f, r):
    """Fusil à verrou : la droite l'ouvre et reste dessus, la gauche change le chargeur, la droite referme."""
    c = Clip('Recharge', f, 2.86); D = c.duree; p, e = P(c, 'bouton'), 1.66  # e : chargeur en place
    c.arme(0).arme(.02, 0).arme(.36, -.44, .08, .5, 13, 20, 9).arme(e + .01, -.47, .08, .46, 11, 23, 9.5).arme(2.28, -.34, .06, .34, 8, 8, 7).arme(D - .05, 0); repos_g(c, 0); repos_d(c, 0)
    c.lacher('D', .05, P(c, 'droite'), None, .1, ecart=.2).saisir('D', .34, p, 'Culasse', .13); c.piece('Culasse', 0); a = verrou_ouvrir(c, .34, p); verrou_fermer(c, 1.98, p); c.lacher('D', 2.32, p, 'Culasse', .09, ecart=.2).saisir('D', 2.62, P(c, 'droite'), None, .14, ecart=.2)
    quitter(c, .5); changer(c, 'Chargeur', P(c, 'chargeur'), .88, 1.22, 1.32, e, (0, -.05, -1.25)); revenir(c, 2.2)
    return c.choc(a, y=-.05, tan=1.2).choc(.94, z=.03, tan=1.2).choc(e, z=.07, tan=2.6, rou=-1.5, freq=9).choc(2.24, y=.06, tan=-1.4).marque(.36, 'verrouLeve').marque(a, 'culasseArriere').marque(2.24, 'culasseAvant')


def tir_lancer(f, r):
    """La main arme le bras, lance, disparaît et remonte avec une nouvelle lame."""
    c = Clip('Tir', f, .92); etoile = f['nom'] == 'EtoilesDAcier'; l = -1 if etoile else 1; d = P(c, 'droite')
    c.arme(0).arme(.07, .2 * l, -.3, .3, 34, -8, -14 * l).arme(.15, -.5 * l, 1.0, .02, -46, 10, 26 * l, 'frappe').arme(.24, -.62 * l, .85, -.4, -62, 14, 34 * l).arme(.44, -.1, -.1, -2.2, -40, 0, 10).arme(.54, -.05, -.2, -2.2, 30, -20, 0).arme(.76, 0, .05, .06, 5, 4, -2).arme(.9, 0)
    a = pose(d['c'], d['axe'], souple=1)  # bras tendu : l'avant-bras vise le coude
    c.main('D', 0, d).main('D', .07, d).main('D', .15, a, None, (.25, .05, .1)).main('D', .36, a, None, (.35, .2, .3)).main('D', .5, a, None, d['doigts']).main('D', .76, d)
    return c.cacher('Corps', .13).voir('Corps', .46).marque(.02, 'elan').marque(.13, 'lance').marque(.6, 'sortie')


def tubes(f, r):
    """Boîte à goûter : l'arme bascule, un plateau de quatre baguettes est tiré puis poussé par l'avant, et fini d'une tape."""
    c = Clip('Recharge', f, 3.3); D = c.duree; p = P(c, 'chargeur'); presenter(c, .02, .5, 2.4, D - .12, x=.25, y=-.35, z=-.15, tan=24, rou=6, lac=30); repos_g(c, 0); quitter(c, .06)
    changer(c, 'Chargeur', p, .74, 1.18, 1.38, 1.98, (0, 1.05, 0), ecart=.8, sacoche=DEVANT); c.main('G', 2.2, p).lacher('G', 2.32, p); c.H['G'].sort(key=lambda k: k[0]); revenir(c, D - .1)
    return c.choc(.8, y=.04, tan=-1).choc(1.98, y=-.12, tan=2.5, freq=8).choc(2.2, y=-.12, tan=2, freq=9).marque(2.2, 'tape')


def disque(f, r):
    """Couvercle du barbecue sur le flanc gauche : on le dévisse par sa poignée, on en visse un plein de saucisses."""
    c = Clip('Recharge', f, 2.95); D = c.duree; p = P(c, 'chargeur'); presenter(c, .02, .36, 1.95, D - .1, x=-.12, y=-.1, z=.3, tan=8, rou=22, lac=-14); repos_g(c, 0); quitter(c, .06); S = SACOCHE
    q = lambda t, x, tan, c_=None: c.piece('Chargeur', t, x=x, tan=tan, c=c_)
    q(0, 0, 0); q(.46, 0, 0); q(.68, 0, 50); q(.84, -.8, 50); c.piece('Chargeur', 1.12, *S, tan=40, parent='Camera').piece('Chargeur', 1.28, *S, tan=30, parent='Camera'); q(1.58, -.85, -50); q(1.72, 0, -50, 'frappe'); q(1.78, 0, -50); q(1.98, 0, 0, 'frappe')
    c.saisir('G', .44, p, 'Chargeur').lacher('G', 2.04, p, 'Chargeur'); revenir(c, 2.5)
    return c.choc(.68, rou=-1.5).choc(1.72, x=.09, rou=3, freq=9).choc(1.98, tan=-2.4, z=-.03, freq=9).marque(.48, 'chargeurSorti').marque(1.72, 'chargeurEntre').marque(1.97, 'verrouille')


def pistolet(f, r):
    """Pistolet : il monte nez en l'air, le chargeur vide tombe, un neuf remonte dans la poignée, la main gauche passe par-dessus et tire la culasse."""
    c = Clip('Recharge', f, 1.95); D = c.duree; gy, gz = f['glisse']; p, l = P(c, 'chargeur'), P(c, 'levier')
    c.arme(0).arme(.22, -.42, .5, .86, 24, 42, 6).arme(1.0, -.44, .5, .81, 21, 45, 6.3).arme(1.3, -.36, .5, .62, 12, 8, 5).arme(1.52, -.36, .46, .6, 12, 6, 5).arme(D - .04, 0)
    n = norme((0, -gy * .62, gz)); v = lambda k: dict(y=n[1] * k, z=n[2] * k); quitter(c, 0, .1); c.main('G', .4, HORS_G, 'Camera', .8)
    c.piece('Chargeur', 0).piece('Chargeur', .2).piece('Chargeur', .34, **v(1.1), c='frappe').piece('Chargeur', .46, **v(3.4), tan=-20, c='lin').cacher('Chargeur', .47).voir('Chargeur', .5)
    c.piece('Chargeur', .5, *SACOCHE, tan=-15, parent='Camera').piece('Chargeur', .78, **v(1.25)).piece('Chargeur', .86, **v(.8)).piece('Chargeur', .94, c='frappe'); c.main('G', .52, p, 'Chargeur').lacher('G', .97, p, 'Chargeur', .11)
    c.piece('Culasse', 0).piece('Culasse', .1).piece('Culasse', .17, y=-.4, c='lache').piece('Culasse', 1.4, y=-.4).piece('Culasse', 1.48, y=-.5).piece('Culasse', 1.51, y=-.5).piece('Culasse', 1.56, c='frappe')
    q = decaler(l, y=-.5); o = np.minimum((.25, .25, .3), l['doigts']); c.saisir('G', 1.39, l, 'Culasse', .14).main('G', 1.51, l, 'Culasse').main('G', 1.55, q, None, o).main('G', 1.63, {**approche(q, 'G', .3), 'genre': None}, None, o); revenir(c, D - .04, .15)
    return c.choc(.94, z=.08, tan=2.8, freq=9).choc(1.56, y=.05, tan=-2.4, freq=9).marque(.12, 'culasseArriere').marque(.2, 'chargeurSorti').marque(.94, 'chargeurEntre').marque(1.55, 'culasseAvant')


def tir_barillet(f, r):
    c = tir_base(f, r, duree=.5)
    return c.piece('Chien', 0, tan=0).piece('Chien', .03, tan=-34, c='lache').piece('Chien', .3, tan=-34).piece('Chien', .44)


def barillet(f, r):
    """Revolver : barillet basculé, douilles qui tombent, six balles d'un coup, coup de poignet."""
    c = Clip('Recharge', f, 2.45); D = c.duree; o = -96; p = P(c, 'balles')
    c.arme(0).arme(.3, -.42, -.05, .42, 18, -24, 18).arme(.52, -.46, -.1, .6, 58, -20, 14).arme(.74, -.46, -.1, .56, 56, -20, 14).arme(1.06, -.42, .05, .34, -16, -26, 18).arme(1.6, -.42, .05, .36, -14, -26, 18).arme(1.78, -.2, 0, .3, 4, 26, 0, 'frappe').arme(1.92, -.16, 0, .22, 5, 20, 0).arme(D - .05, 0)
    c.piece('Barillet', 0).piece('Barillet', .2).piece('Barillet', .36, rou=o, c='frappe').piece('Barillet', 1.62, rou=o).piece('Barillet', 1.78, c='frappe'); quitter(c, 0, .1); c.main('G', .4, HORS_G, 'Camera', .8)
    c.voir('Balles', 1.0).cacher('Balles', 1.54); c.piece('Balles', 0, *SACOCHE, parent='Camera').piece('Balles', 1.0, *SACOCHE, tan=-20, parent='Camera').piece('Balles', 1.28, y=-.75, parent='Barillet').piece('Balles', 1.38, y=-.55, parent='Barillet').piece('Balles', 1.5, y=.0, parent='Barillet', c='frappe')
    c.main('G', .98, p, 'Balles').lacher('G', 1.52, p, 'Balles', .12); revenir(c, 1.86, .2)
    return c.choc(.36, rou=-3, x=-.03, freq=8).choc(.58, y=-.07, tan=-3, freq=8).choc(1.5, y=.05, tan=-1.5).choc(1.78, rou=5, x=.04, freq=9).marque(.22, 'barilletOuvert').marque(.56, 'douilles').marque(1.48, 'balles').marque(1.77, 'barilletFerme')


def lame(f, r):
    """Pistolet long : la lame de balles est enfoncée au pouce par le dessus."""
    c = Clip('Recharge', f, 1.95); D = c.duree; p = P(c, 'lame'); presenter(c, 0, .26, 1.4, D - .04, x=.05, y=.95, z=.3, tan=6, rou=-38, lac=4); quitter(c, 0, .12)
    c.piece('Culasse', 0).piece('Culasse', .14).piece('Culasse', .24, y=-.5, c='lache').piece('Culasse', 1.46, y=-.5).piece('Culasse', 1.51, c='frappe')
    c.voir('Lame', .4).cacher('Lame', 1.4); c.piece('Lame', 0, *SACOCHE, parent='Camera').piece('Lame', .4, *SACOCHE, parent='Camera').piece('Lame', .72, z=.75).piece('Lame', .82, z=.12).piece('Lame', .92, z=.12).piece('Lame', 1.12, z=-.34, c='frappe').piece('Lame', 1.2, z=-.34).piece('Lame', 1.4, -1.1, -.3, .7, rou=-70)
    c.main('G', .42, p, 'Lame').main('G', 1.38, p, 'Lame'); revenir(c, D - .06, .2)
    return c.choc(.24, y=-.04, tan=1.5).choc(1.12, z=-.09, tan=-3.4, freq=8).choc(1.51, y=.05, tan=-2, freq=9).marque(.18, 'culasseArriere').marque(1.1, 'balles').marque(1.5, 'culasseAvant')


def fioles(f, r):
    """Trois papillotes sur le dessus, changées d'un seul geste par leur baguette."""
    c = Clip('Recharge', f, 2.5); D = c.duree; presenter(c, .02, .3, 1.5, D - .06, x=.05, y=.3, z=.12, tan=3, rou=-36, lac=-2); repos_g(c, 0); quitter(c, .02)
    changer(c, 'Chargeur', P(c, 'chargeur'), .54, .95, 1.07, 1.5, (-.05, 0, .55), sacoche=(-2.3, 1.5, -2.6)); passer(c, .23, -.7, 1.45, -.25); par_la_gauche(c, .32, -.4, .3); c.choc(.6, z=.05, tan=1).choc(1.5, z=-.1, tan=-2.6, freq=8)
    c.piece('Culasse', 0).piece('Culasse', 1.72).piece('Culasse', 1.8, y=-.3, c='lache').piece('Culasse', 1.92, y=-.3).piece('Culasse', 1.98, c='frappe'); par_la_gauche(c, 1.8, -.3, .05); passer(c, 1.88, -.65, 1.5, -.3); revenir(c, 2.13)
    return c.choc(1.98, y=.06, tan=-2, freq=9).marque(1.74, 'culasseArriere').marque(1.97, 'culasseAvant')


DETENDU = dict(G=(5, 34), D=(-5, -34))  # angles de l'arbalète détendue : bras, corde


def tir_arbalete(f, r):
    c = tir_base(f, r, duree=.5)
    for s in 'GD': b, k = DETENDU[s]; c.piece('Bras' + s, 0).piece('Bras' + s, .035, lac=b, c='lache').piece('Bras' + s, .09, lac=b * .3).piece('Bras' + s, .16, lac=b).piece('Corde' + s, 0, parent='Bras' + s).piece('Corde' + s, .03, lac=k, parent='Bras' + s, c='lache').piece('Corde' + s, .1, lac=k * .9, parent='Bras' + s).piece('Corde' + s, .18, lac=k, parent='Bras' + s).piece('Corde' + s, .3, lac=k, parent='Bras' + s).piece('Corde' + s, .48, parent='Bras' + s).piece('Bras' + s, .3, lac=b).piece('Bras' + s, .48)
    return c


def arbalete(f, r):
    """Arbalète : on retend la corde à la main, puis on pose deux pommes de pin."""
    c = Clip('Recharge', f, 3.2); D = c.duree; presenter(c, .02, .34, 2.5, D - .08, x=-.24, y=-.1, z=.1, tan=-9, rou=6, lac=6); repos_g(c, 0); quitter(c, .03); S = SACOCHE; q = P(c, 'corde')
    for s in 'GD':
        b, k = DETENDU[s]
        c.piece('Bras' + s, 0).piece('Bras' + s, .12, lac=b).piece('Bras' + s, .56, lac=b).piece('Bras' + s, 1.0); n = 'Corde' + s; p = 'Bras' + s; c.piece(n, 0, parent=p).piece(n, .12, lac=k, parent=p).piece(n, .56, lac=k, parent=p).piece(n, 1.0, parent=p)
    c.cacher('Chargeur', .02).voir('Chargeur', 1.4); c.piece('Chargeur', 0).piece('Chargeur', .1, *S, parent='Camera').piece('Chargeur', 1.4, *S, tan=-20, parent='Camera').piece('Chargeur', 1.86, y=.35, z=.55, tan=-6).piece('Chargeur', 2.04, y=.3, z=.02, tan=0).piece('Chargeur', 2.26, c='frappe')
    par_la_gauche(c, .27, -.1, -.3); c.saisir('G', .54, q, 'CordeG').lacher('G', 1.02, q, 'CordeG', .12); c.main('G', 1.4, P(c, 'chargeur'), 'Chargeur').lacher('G', 2.3, P(c, 'chargeur'), 'Chargeur'); par_la_gauche(c, 2.59, -.1, -.25); revenir(c, 2.94)
    return c.choc(1.0, y=-.06, tan=2, freq=8).choc(2.04, z=-.05, tan=-1.5).choc(2.26, y=-.07, tan=1.8, freq=9).marque(.62, 'cordeTendue').marque(.99, 'verrouille').marque(2.25, 'chargeurEntre')


def boule(f, r):
    """Poêle à marrons : un marron poussé dans le cornet, puis un tour de manivelle."""
    c = Clip('Recharge', f, 3.6); D = c.duree; m, q, k = P(c, 'chargeur'), P(c, 'pousse'), P(c, 'manivelle'); presenter(c, .02, .46, 2.06, D - .06, x=.2, y=-.3, z=-.05, tan=22, rou=6, lac=30); repos_g(c, 0); quitter(c, .06); S = DEVANT
    c.piece('Chargeur', 0).cacher('Chargeur', 0).voir('Chargeur', .62).piece('Chargeur', .6, *S, parent='Camera').piece('Chargeur', 1.12, y=1.5, z=.06).piece('Chargeur', 1.3, y=1.05).piece('Chargeur', 1.62, y=.42, c='doux').piece('Chargeur', 1.86, c='frappe')
    c.main('G', .6, m, 'Chargeur').main('G', 1.24, m, 'Chargeur').main('G', 1.4, approche(m, 'G', .3), 'Chargeur', .6).main('G', 1.54, q, 'Chargeur').main('G', 1.9, q, 'Chargeur').main('G', 2.02, approche(q, 'G', .4), 'Chargeur', 1); revenir(c, 2.44); repos_d(c, 0)
    c.lacher('D', 2.06, P(c, 'droite'), None, .1, ecart=.25).saisir('D', 2.4, k, 'Culasse', .14).lacher('D', 3.08, k, 'Culasse', .1, ecart=.25).saisir('D', D - .06, P(c, 'droite'), None, .14, ecart=.25)
    c.piece('Culasse', 0).piece('Culasse', 2.42)
    for i in range(1, 13): c.piece('Culasse', 2.42 + i * .055, rou=-60 * i, c='lin')
    c.arme(2.36, .1, .75, .1, 4, 2, 0).arme(3.08, .1, .75, .1, 3, 2, 0)
    return c.choc(1.86, y=-.14, tan=2.6, freq=8).choc(3.08, tan=-1.5).marque(1.84, 'chargeurEntre').marque(2.42, 'manivelle').marque(3.08, 'verrouille')


def tir_coucou(f, r):
    """La pendule sonne : l'oiseau s'accroupit, part comme une fusée, l'aiguille fait un tour, un autre oiseau sort du clocheton."""
    c = tir_base(f, r, duree=.95)
    c.piece('Oiseau', 0).piece('Oiseau', .025, z=-.1, tan=-8, c='lache').piece('Oiseau', .1, y=3.6, z=.2, tan=-14, c='frappe').cacher('Oiseau', .1)
    c.piece('Oiseau', .12, z=-.95).piece('Oiseau', .5, z=-.95).voir('Oiseau', .5).piece('Oiseau', .66, z=.13, tan=9, c='lache').piece('Oiseau', .76, z=-.05, tan=-7).piece('Oiseau', .86, z=.015, tan=2).piece('Oiseau', .93)
    c.piece('Aiguille', 0); [c.piece('Aiguille', .06 + i * .065, rou=30 * i, c='lin') for i in range(1, 13)]
    c.piece('Balancier', 0).piece('Balancier', .12, rou=24, c='lache').piece('Balancier', .4, rou=-15).piece('Balancier', .64, rou=8).piece('Balancier', .8, rou=-3).piece('Balancier', .94)
    return c.choc(.66, z=.02, tan=.9, freq=7).marque(.05, 'lance').marque(.5, 'sortieOiseau').marque(.84, 'pret')


PAUME = pose((-1.6, 1.5, -1.24), (.85, .1, .5), (-.35, -.62, -.7))  # main gauche ouverte vers l'avant, en bas à gauche de l'écran (caméra)


def tir_sort(f, r):
    """Un sort : le bras s'arme vers l'épaule et fouette vers l'avant ; la main libre s'ouvre à gauche. La bille quitte la griffe, une autre y repousse."""
    c = Clip('Tir', f, 1.05)
    c.arme(0).arme(.1, .16, -.3, .34, 36, 12, -10).arme(.19, -.3, .6, .04, -48, -8, 12, 'frappe').arme(.28, -.36, .52, -.1, -57, -11, 14).arme(.64, .01, -.05, .05, 6, 3, -2).arme(.96, 0)
    c.main('G', 0, HORS_G, 'Camera', .5).main('G', .17, PAUME, 'Camera', (.2, .1, .08)).main('G', .42, decaler(PAUME, .05, .02, -.05), 'Camera', (.4, .28, .22)).main('G', .8, HORS_G, 'Camera', .5)
    for i in range(9): c.piece('Bille', .16 * (i / 8) ** .5, lac=20 * i, c='lin')  # par petits pas : elle tourne sur elle-même
    c.voir('Bille', 0).cacher('Bille', .1667).voir('Bille', .6); tourniquet(c, .6, 1.0, 1)
    return c.marque(.02, 'elan').marque(.16, 'lance').marque(.6, 'bille')


def sort(f, r):
    """Le collier passe au centre ; trois petites secousses, et une fiole se rallume à chaque fois."""
    c = Clip('Recharge', f, 1.7); D = c.duree; c.arme(0).arme(.28, -.55, .1, .5, 6, -14, 20).arme(1.0, -.56, .1, .46, 5, -12, 21).arme(1.18, -.5, .02, .56, 12, -8, 16).arme(D - .04, 0)
    for i, t in enumerate((.42, .62, .82)): n = f'Fiole{i + 1}'; c.cacher(n, 0).voir(n, t + .06); c.choc(t, z=.07, x=-.03, rou=5, tan=2, freq=7, amorti=11).marque(t + .06, n.lower())
    c.piece('Bille', 0).cacher('Bille', 0).voir('Bille', 1.06); tourniquet(c, 1.06, 1.5, 1); return c.marque(1.06, 'charge')


def tourniquet(c, debut, fin, tours):
    """La bille fait des tours complets : elle part vite et ralentit."""
    n = 12 * tours
    for i in range(n + 1): c.piece('Bille', debut + (fin - debut) * (1 - (1 - i / n) ** .5), lac=360 * tours * i / n, c='lin')
    return c


def ballant(c, piece, bras, frequence, amorti, bornes, vertical=0, prise=.4, brise=(0, 0)):
    """Ce qui pend au bâton suit ses mouvements avec retard, comme un ressort poussé par l'élan : aucune clé à écrire.
    bras = distance (x) entre la charnière, parallèle au bâton, et ce qui pend ; bornes = angles extrêmes (lac) ; prise = part de l'élan ressentie ;
    brise = angle et période du léger va-et-vient au repos."""
    h = 1 / 240; n = round(c.duree / h); T = lambda i: (i % n) * h if c.boucle else min(max(i, 0), n) * h; w = 2 * pi * frequence; signe = 1 if bras > 0 else -1
    M = [c.monde(T(i)) for i in range(-1, n + 2)]; X = np.array([(m @ np.array([bras, 0, 0, 1]))[:3] for m in M])  # trajet de ce qui pend, s'il était rigide
    A = (X[2:] - 2 * X[1:-1] + X[:-2]) / h ** 2; A = np.array([m[:3, :3].T @ (a + (0, 0, 32)) for m, a in zip(M[1:], A)])  # poussée ressentie, pesanteur comprise (repère du bâton)
    A -= A[0] if not c.boucle else A.mean(0); q = np.zeros(2); v = np.zeros(2); r = []
    for tour in range(4 if c.boucle else 1):  # une boucle est rejouée jusqu'à se refermer
        r = []
        for i in range(n + 1): r.append(q.copy()); a = prise * np.array([-A[i][1] / bras, signe * A[i][2] * vertical / abs(bras)]); b = np.radians((bornes[int(q[0] > 0)], 16)); v += (a - w * w * q * (1 + 6 * (q / b) ** 4) - 2 * amorti * w * v) * h; q = q + v * h  # plus il s'écarte, plus il tire
    r = np.degrees(np.array(r)); r[:, 0] = np.clip(r[:, 0], *bornes); r[:, 1] = np.clip(r[:, 1], -16, 16)
    if c.boucle: r += (r[0] - r[-1]) * np.linspace(0, 1, n + 1)[:, None]; r[:, 0] += [brise[0] * sin(2 * pi * i * h / brise[1] + bras) if brise[1] else 0 for i in range(n + 1)]
    else: u = np.clip((n - np.arange(n + 1)) * h / .16, 0, 1)[:, None]; r *= u * u * (3 - 2 * u)  # tout est revenu en place à la fin du geste
    for i in range(0, n + 1, 8): c.piece(piece, i * h, lac=r[i, 0], rou=r[i, 1], c='lin' if i else None)
    if n % 8: c.piece(piece, n * h, lac=r[-1, 0], rou=r[-1, 1], c='lin')
    return c


def balancer(c, ampleur, periode):
    """Le balancier de la pendule suit la boucle (la période tombe juste)."""
    n = 24
    for i in range(n + 1): t = c.duree * i / n; c.piece('Balancier', t, rou=ampleur * sin(2 * pi * t / periode), c='lin' if i else None)
    return c


# ================================================================ mitrailleuse sur pied
# Elle ne quitte pas son pied : le jeu la dessine exactement sur l'affût de la map. Seules bougent les mains et ses pièces, et elle vibre à peine.
HORS_D = pose((1.05, .9, -2.9), (0, .5, .86))


def au_poste(f, r):
    """Tous les gestes de l'arme sur pied : prise en main, attente, tir, changement de caisse, lâcher. On n'y court pas et on n'y frappe pas : ces gestes-là sont immobiles."""
    entree = Clip('Sortie', f, .46)
    for cote, dehors, prise in (('G', HORS_G, 'repos'), ('D', HORS_D, 'droite')): entree.main(cote, 0, dehors, 'Camera', .4).main(cote, .1, dehors, 'Camera', .3).saisir(cote, .42, P(entree, prise), None, .16)
    attente = Clip('Repos', f, 4, True).onde(lambda t: (0, 0, 0, .1 * sin(pi * t), 0, .08 * sin(pi * t / 2)))
    fin = Clip('Rangement', f, .16)
    for cote, prise in (('G', 'repos'), ('D', 'droite')): fin.lacher(cote, 0, P(fin, prise), None, .14)
    melee = Clip('Melee', f, .5).marque(.06, 'elan').marque(.2, 'coup')
    return [entree.marque(.06, 'sortie'), attente, Clip('Course', f, .8, True), melee, fin.marque(0, 'rangement'), tir_au_poste(f, r), caisse_au_poste(f, r)]


def tir_au_poste(f, r):
    """Le recul secoue les poignées ; les pouces écrasent la détente tant que dure la rafale."""
    k = r['recul']; d = 60 / r['cadence']; c = Clip('Tir', f, d); c.arme(0).arme(.03, 0, -.13 * k, 0, .7 * k, .5 * k, 0, 'lache').arme(d, 0).marque(0, 'tir')
    c.piece('Culasse', 0).piece('Culasse', .04, y=-.26, c='lache').piece('Culasse', .11, c='frappe')
    for cote, prise in (('G', 'repos'), ('D', 'droite')): p = P(c, prise); c.main(cote, 0, p, None, np.add(p['doigts'], (0, 0, .3)))
    return c


def caisse_au_poste(f, r):
    """Capot levé, caisse vide emportée par sa poignée, caisse pleine posée, capot refermé d'une tape ; la main droite tire le levier."""
    c = Clip('Recharge', f, 3.66); a = r['capot']; k, t = P(c, 'capot'), P(c, 'tape'); repos_g(c, 0); quitter(c, .04)
    c.piece('Capot', 0).piece('Capot', .5).piece('Capot', .76, tan=a).piece('Capot', .86, tan=a * .92).piece('Capot', 2.3, tan=a * .95).piece('Capot', 2.54, c='frappe')
    c.saisir('G', .48, k, 'Capot').lacher('G', .6, k, 'Capot', .12); changer(c, 'Chargeur', P(c, 'caisse'), 1.08, 1.46, 1.6, 2.02, (-.7, 0, .3), sacoche=(-1.7, 1.4, -3.2))
    c.main('G', 2.34, approche(t, 'G', .3), 'Capot').main('G', 2.44, t, 'Capot').main('G', 2.58, t, 'Capot').main('G', 2.7, approche(t, 'G', .35), 'Capot'); revenir(c, 3.08); armer_droite(c, 2.98, .4, .15)
    return c.choc(.5, tan=.4).choc(1.14, rou=-.5).choc(2.02, rou=.8, freq=8).choc(2.54, z=-.015, tan=-.8, freq=9).marque(.49, 'capotOuvert').marque(2.54, 'capotFerme')


# ================================================================ table des clips
TIRS = {'pompe': tir_pompe, 'verrou': tir_verrou, 'lancer': tir_lancer, 'barillet': tir_barillet, 'arbalete': tir_arbalete, 'coucou': tir_coucou, 'sort': tir_sort}
RECHARGES = {'droit': droit, 'cote': cote, 'tambour': tambour, 'bande': bande, 'sirop': sirop, 'verrou': verrou, 'tubes': tubes, 'disque': disque, 'pistolet': pistolet, 'barillet': barillet, 'lame': lame, 'fioles': fioles, 'arbalete': arbalete, 'boule': boule, 'sort': sort}
RECUL_CULASSE = {'droit': .3, 'cote': .4, 'tambour': .3, 'bande': .3, 'sirop': .32, 'pistolet': .44, 'lame': .42, 'fioles': .24}


def preparer(nom, fiche, pieces, calcul=None):
    """La fiche d'une arme complétée de ses prises ; droite et gauche = mains au repos."""
    f = {'droite': DROITE, **fiche}; f['prises'] = tenues.poses(nom, f, calcul); return {**f, 'nom': nom, 'culasse': pieces.get('Culasse', {}).get('centre', (0, 0, 0)), 'droite': f['prises']['droite'], 'gauche': f['prises'].get('repos')}


TRAJETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'trajets.npz')
_trajets = {}


def lire_trajets():
    """Corrections calculées par trajets.py : {arme/geste/main: tableau, arme/geste/signature: texte}."""
    if not os.path.exists(TRAJETS): return {}
    date = os.path.getmtime(TRAJETS)
    if date not in _trajets: _trajets.clear(); d = np.load(TRAJETS); _trajets[date] = {k: str(d[k]) if k.endswith('signature') else d[k] for k in d.files}
    return _trajets[date]


def corriger(nom, clips):
    """Ajoute à chaque geste ses corrections ; celles d'un geste qui a changé depuis ne comptent plus."""
    d = lire_trajets()
    for k, c in clips.items():
        cle = f'{nom}/{k}'
        if c.boucle or cle + '/signature' not in d: continue
        if d[cle + '/signature'] != c.signature(): print(f'TRAJETS {cle} a changé : relancer trajets.py', flush=True); continue
        c.corrections = {q: d[f'{cle}/{q}'].astype(float) for q in 'DG' if f'{cle}/{q}' in d}
    return clips


def clips(nom, fiche, pieces, calcul=None, trajets=True):
    """Tous les clips d'une arme. pieces = {'Culasse': {'centre': [...], ...}, ...} ; calcul = prises à utiliser au lieu de prises.json ;
    trajets = False pour les gestes tels qu'ils sont écrits."""
    f = preparer(nom, fiche, pieces, calcul); r = REGLAGES[nom]; g = f['recharge']; b = [repos(f, r), course(f, r)]
    if 'Balancier' in pieces: balancer(b[0], 13, 1); balancer(b[1], 24, b[1].duree)
    l = au_poste(f, r) if g == 'poste' else [sortie(f, r), *b, melee(f, r), rangement(f, r), TIRS[g](f, r) if g in TIRS else tir_base(f, r, RECUL_CULASSE.get(g, 0) if 'Culasse' in pieces else 0)]
    l += [pompe_debut(f, r), pompe_balle(f, r), pompe_fin(f, r)] if g == 'pompe' else [RECHARGES[g](f, r)] if g in RECHARGES else []
    l = {c.nom: c.pret() for c in l}
    if g == 'sort':
        for c in l.values():
            k = c.nom == 'Repos'; ballant(c, 'Collier', -.6, 2., .16, (-62, 36), brise=(3.5 * k, 2)); ballant(c, 'Plumes', .45, 3.4, .16, (-34, 34), .5, brise=(2 * k, 4 / 3)); [c.piece(p, 0, parent='Collier') for p in pieces if p.startswith('Fiole')]
    return corriger(nom, l) if trajets else l
