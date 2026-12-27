"""Comment chaque main tient chaque arme : l'intention seulement (où, quoi, dans quel sens).
prises.py cherche ensuite la pose exacte, au contact et sans rien traverser, et la range dans prises.json ; gestes_armes.py la relit ici.

Une prise : genre, point c et axe de ce qui est tenu (repère de l'arme, pièces à leur place), et des préférences :
   sens  = 1 si le pouce est du côté de la pointe de l'axe, -1 du côté opposé, 0 au choix
   dos   = côté où doit se trouver le dos de la main ; vers = direction des doigts tendus ; voulu = fermeture (doigts, index, pouce)
   tient = pièce que la main suit ; coude = place du coude (caméra) si le geste l'exige ; droit = la main ne tourne pas avec la pièce
Habitudes de tenue : au repos la main gauche est bien visible, son dos vers le joueur, l'avant-bras monte d'en bas à gauche ; c'est elle qui
recharge et qui arme, la main droite reste sur la poignée ; elle s'ouvre avant de saisir et se referme au contact."""
import json, os

FICHIER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'prises.json')
# coussinets qui doivent toucher (poids) ; fermeture voulue des doigts et fermeté ; point de la main posé sur l'objet ; respect de l'axe
GENRES = {
    'detente': dict(coussinets={'paume': .8, 'doigts': .6, 'pouce': .5}, voulu=(1, .85, .9), fermete=(.6, 3, 1.4), centre=(0, 0, 0), axe=1.),            # main droite, l'index sur la détente
    'poing': dict(coussinets={'paume': .6, 'index': .6, 'doigts': .6, 'bouts': .3, 'pouce': .5}, voulu=(1, 1, .9), fermete=(.5, .5, 1.1), centre=(0, 0, 0), axe=1.),
    'poignee': dict(coussinets={'paume': .8, 'index': .6, 'doigts': .6, 'pouce': .2}, voulu=(1, 1, .4), fermete=(.5, 1.6, 1.6), centre=(0, 0, 0), axe=1.),  # poignée en bêche, le pouce tendu vers la détente
    'crochet': dict(coussinets={'index': 1., 'doigts': .7, 'pouce': .3}, voulu=(.85, .8, .8), fermete=(.8, .8, .8), centre=(0, .1, .1), axe=.7),
    'pince': dict(coussinets={'bouts': .5, 'pouce': 1.2, 'index': .3}, voulu=(.7, .6, .6), fermete=(.9, .7, .7), centre=(-.18, .14, .27), axe=.3),
    'large': dict(coussinets={'paume': .9, 'doigts': .5, 'index': .5, 'bouts': .3, 'pouce': .6}, voulu=(.55, .5, .45), fermete=(.4, .4, .4), centre=(.06, -.12, 0), axe=0.),   # gros objet : axe = de la paume vers l'objet
    'plat': dict(coussinets={'paume': 1., 'doigts': .3}, voulu=(.1, .1, .1), fermete=(2, 2, 2), centre=(.06, -.12, 0), axe=0.)}                                                # main ouverte qui pousse


def T(genre, c, axe, tient=None, cote='G', **k): return dict(genre=genre, c=tuple(c), axe=tuple(axe), tient=tient, cote=cote, **k)
def sous(y, z, x=0, **k): return T('poing', (x, y, z), (0, 1, 0), sens=1, dos=(-.45, -.1, -.88), poids_dos=.8, **k)            # paume sous le fût, index vers l'avant
def debout(y, z, tient=None, axe=(0, 0, 1), x=0, **k): return T('poing', (x, y, z), axe, tient, sens=1, dos=(-.88, -.45, 0), poids_dos=.8, **k)  # poing debout : poignée avant, chargeur
def levier(x, y, z, genre='crochet', **k): return T(genre, (x, y, z), (1, 0, 0), 'Culasse', sens=1, dos=(-.1, -.5, .85), poids_dos=.7, **k)      # doigts devant le levier, paume derrière
def dessus(y, z, tient=None, x=0, **k): return T('poing', (x, y, z), (0, 1, 0), tient, sens=-1, dos=(-.5, -.1, .85), poids_dos=.8, **k)          # par-dessus, pouce vers soi
def panier(y, z): return T('poing', (0, y, z), (0, 1, 0), 'Chargeur', sens=1, dos=(-.6, 0, -.8), poids_dos=.8, voulu=(.7, .7, .7))                      # gros chargeur porté par-dessous
def verrou(c, axe): return T('crochet', c, axe, 'Culasse', 'D', dos=(.3, -.5, .8), poids_dos=.5)
DEVANT = (-3.4, 3.2, -3.4)  # coude avancé : la main travaille devant la bouche de l'arme

PRISES = {
    'Plombier': dict(repos=T('poing', (-1.2, 1., .785), (1, 0, 0), 'Chargeur', sens=1, dos=(-.1, -.6, .8), poids_dos=.8), levier=levier(.47, .98, .8)),
    'Cadence': dict(repos=debout(.98, -.34), chargeur=debout(.98, -.62, 'Chargeur'), levier=levier(-.38, .76, .85)),
    'Camembert': dict(repos=sous(1.78, .5), levier=levier(0, .7, 1.17), chargeur=T('large', (-.56, 1.04, -.1), (1, 0, 0), 'Chargeur', dos=(-1, 0, 0), vers=(0, .95, .3))),
    'Tempete': dict(repos=sous(1.6, .74), chargeur=debout(1.0, -.7, 'Chargeur', (0, -.3, .95)), levier=levier(-.42, .8, .9)),
    'GrosseMarthe': dict(repos=dessus(1.65, 1.45, x=-.57), capot=T('pince', (-.12, -.15, 1.3), (1, 0, 0), 'Capot', dos=(-.3, -.6, .7), poids_dos=.5), tape=T('plat', (-.05, .45, 1.38), (0, 0, -1), 'Capot'),
                         caisse=T('large', (-.8, .5, .08), (0, 0, 1), 'Chargeur', dos=(-.2, 0, -1), vers=(.75, .5, .2)), levier=levier(.5, .78, 1.0)),
    'ScieSauteuse': dict(repos=sous(1.72, .8), capot=T('pince', (-.1, -.36, 1.08), (1, 0, 0), 'Capot', dos=(-.3, -.6, .7), poids_dos=.5), tape=T('plat', (-.05, .35, 1.2), (0, 0, -1), 'Capot'),
                         caisse=T('large', (-.8, .66, .3), (.5, 0, .85), 'Chargeur', dos=(-.5, 0, -.85), vers=(.65, .65, .2)), levier=levier(.42, .86, .7)),
    'Mitrailleuse': dict(repos=T('poignee', (-.42, -.02, 0), (0, 0, 1), depart={'c': [-.42, -.02, 0], 'axe': [0, 0, 1], 'bras': [-.3, -.86, -.4]}), capot=T('pince', (-.08, 1.07, .43), (1, 0, 0), 'Capot', dos=(-.3, -.6, .7), poids_dos=.5, droit=True),
                         tape=T('plat', (-.05, 1.45, .54), (0, 0, -1), 'Capot'), caisse=dessus(1.59, .43, 'Chargeur', x=-1.), bouton=verrou((.6, 1.3, .1), (1, 0, 0))),
    'Sirop': dict(repos=debout(1.42, 0), chargeur=T('poing', (.864, .4, 1.281), (.94, 0, .342), 'Chargeur', sens=1, dos=(-.63, -.5, .53), poids_dos=.8, voulu=(.6, .6, .5)), levier=levier(-.5, .66, .9)),
    'PiqureDeRappel': dict(repos=sous(1.72, .64, tient='Pompe'), cartouche=T('pince', (0, .42, .3), (0, 1, 0), 'Cartouche', dos=(-.5, -.2, -.8), poids_dos=.6)),
    'Babouchka': dict(repos=sous(1.5, .74), chargeur=debout(.81, -.1, 'Chargeur', (0, -.06, 1)), bouton=verrou((.45, .56, 1.), (1, 0, 0))),
    'LongueVue': dict(repos=sous(2., .74), chargeur=panier(.74, -.02), bouton=verrou((.44, -.15, .6), (.5, -.1, -.85))),
    'PointFinal': dict(repos=sous(1.6, .55), chargeur=panier(.97, -.3), bouton=verrou((.45, .44, 1.05), (1, 0, .25))),
    'GrandFroid': dict(repos=sous(1.8, .78), chargeur=panier(.84, -.3), bouton=verrou((.49, .42, 1.02), (1, 0, 0))),
    'PereFouettard': dict(repos=sous(1.74, .8), chargeur=debout(.84, .14, 'Chargeur'), bouton=verrou((.47, .42, 1.02), (1, 0, 0))),
    'Paratonnerre': dict(repos=debout(1.42, -.02), chargeur=debout(.72, -.14, 'Chargeur'), bouton=verrou((.52, .14, 1.), (1, 0, 0))),
    'CourantDAir': {}, 'EtoilesDAcier': {}, 'Grigri': {},
    'QuatreHeures': dict(repos=dessus(.95, 1.9), chargeur=T('large', (0, 3.34, .86), (0, -1, 0), 'Chargeur', dos=(0, 1, 0), vers=(.55, 0, .83), coude=DEVANT)),
    'Barbecue': dict(repos=debout(1.45, -.02), chargeur=T('poing', (-.8, .28, 1.), (0, 0, 1), 'Chargeur', sens=1, dos=(-.85, -.5, 0), poids_dos=.8)),
    'Etincelle': dict(repos=debout(1.42, 0), chargeur=T('poing', (0, .87, -.45), (0, 1, 0), 'Chargeur', sens=1, dos=(-.5, 0, -.86), poids_dos=.8), levier=levier(0, .62, 1.37, 'poing')),
    'Notaire': dict(chargeur=T('large', (0, -.35, -.71), (0, -.25, .97), 'Chargeur', dos=(-.2, 0, -1), vers=(.7, .6, .2)), levier=dessus(-.28, .98, 'Culasse', voulu=(.7, .7, .7))),
    'Facteur': dict(chargeur=T('large', (0, -.22, -.71), (0, -.25, .97), 'Chargeur', dos=(-.2, 0, -1), vers=(.7, .6, .2)), levier=dessus(-.3, 1., 'Culasse', voulu=(.7, .7, .7))),
    'GrosMot': dict(balles=T('pince', (0, -.16, .84), (0, 1, 0), 'Balles', vers=(.3, .95, 0), poids_vers=1.)),
    'Burette': dict(repos=debout(.86, .02), chargeur=debout(.86, -.62, 'Chargeur'), bouton=verrou((.38, .1, .87), (1, 0, 0))),
    'Balai': dict(lame=T('pince', (0, .12, 1.68), (0, 1, 0), 'Lame', vers=(.45, .2, -.87), poids_vers=.6)),
    'PainDEpices': dict(repos=sous(1.65, .42), chargeur=dessus(.3, 1.52, 'Chargeur', voulu=(.6, .6, .5))),
    'GrandCerf': dict(repos=sous(1.15, .74), corde=T('crochet', (-.12, .13, .93), (1, 0, 0), 'CordeG', sens=1, dos=(-.1, -.5, .85), poids_dos=.7), chargeur=dessus(.8, 1.08, 'Chargeur', voulu=(.6, .6, .5))),
    'ChaudLesMarrons': dict(repos=T('large', (-.3, 1.25, .62), (.5, 0, .86), dos=(-.5, 0, -.86), vers=(.6, .7, .3)), chargeur=T('large', (-.1, 2., .72), (.2, 0, .97), 'Chargeur', dos=(-.2, 0, -.97), vers=(.5, .85, .1), coude=DEVANT),
                            pousse=T('plat', (0, 2.44, 1.08), (0, -1, 0), 'Chargeur', dos=(0, 1, 0), vers=(.55, 0, .83), coude=DEVANT), manivelle=T('poing', (.22, -1.38, 1.08), (0, 1, 0), 'Culasse', 'D', dos=(.7, -.2, .6), poids_dos=.5, droit=True)),
    'PapierCadeau': dict(repos=sous(1.72, .5), chargeur=debout(.93, -.3, 'Chargeur', (0, -.1, 1)), levier=levier(-.4, .72, .98)),
    'DouzeCoups': dict(repos=T('large', (-.61, .35, .85), (1, 0, 0), dos=(-1, 0, 0), vers=(0, .75, .66)))}


def droite(fiche):
    """Main droite au repos : la pose écrite dans la fiche sert de point de départ."""
    d = fiche['droite']; return T(d.get('genre', 'detente'), d['c'], d['axe'], cote='D', depart=d)


def intentions(nom, fiche): return {'droite': droite(fiche), **PRISES[nom]}


def poses(nom, fiche, calcul=None):
    """Les prises d'une arme, prêtes pour gestes.Clip : la pose calculée si elle existe, sinon l'intention seule."""
    if calcul is None: calcul = json.load(open(FICHIER, encoding='utf8')).get(nom, {}) if os.path.exists(FICHIER) else {}
    r = {}
    for k, p in intentions(nom, fiche).items():
        s = calcul.get(k, {}).get('pose'); q = {'bras': None, 'souple': .5, 'coude': None, **p, 'nom': k, 'doigts': tuple(p.get('voulu', GENRES[p['genre']]['voulu']))}
        r[k] = {**q, **(s or (p['depart'] if 'depart' in p else {}))}
    return r
