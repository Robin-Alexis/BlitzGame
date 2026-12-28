"""Les modèles communs à toutes les maps : le hangar des menus et sa plaque tournante, puis ce que posent les modes de jeu (accessoires.py).
Se lance dans Blender, puis objets_ranger.py les compresse pour le jeu ; les deux d'un coup : sh blender/refaire_objets.sh

  blender -b --factory-startup -P objets.py -- [Nom ...] [--photos dossier]      sans nom : tous

Écrit sortie/objets/<Nom>.bin, au même format que les modèles des maps (carte_construire.py)."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carte_outils import *
from carte_construire import Ombres, finir, serrer
import accessoires, hangar

SORTIE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sortie', 'objets')
MODELES = dict(Hangar=hangar.hangar, Plateau=hangar.plateau, **accessoires.MODELES)
VUES = {  # pour --photos : d'où, vers où, champ vertical
    'accueil': ((1.4, 3.3, 11.6), (1.4, 3.4, 0), 40),
    'large': ((1.4, 3.3, 11.6), (1.4, 3.4, 0), 40),
    'classes': ((-3.4, 3.3, 12.2), (3.0, 3.3, 4.0), 40),
    'dessus': ((-14, 14, 17), (4, 2, -18), 62),
    'dehors': ((0, 5.0, -24), (0, 3, -60), 60),
}
# Les accessoires, côte à côte : où chacun est posé, et l'angle où il se montre
FAMILLE = [('Mat', (-13, 0, -3), 0), ('Toile_Neutre', (-13, 9.45, -3), 0), ('Socle', (-5.5, 0, -1), 0), ('Hampe', (-5.5, .6, -1), 0), ('Toile_Bleus', (-5.5, 6.85, -1), 0), ('Socle', (3, 0, -1), 0), ('Hampe', (3, .6, -1), 0), ('Toile_Rouges', (3, 6.85, -1), 0),
           ('Caisse_Colis', (15, 0, -2), 24), ('Parachute', (15, 0, -2), 24), ('Tourelle_Pied', (-1.2, 0, 7), 205), ('Tourelle_Tete', (-1.2, accessoires.CANON, 7), 205), ('Tourelle_Pied', (6.2, 0, 7), 20), ('Tourelle_Tete', (6.2, accessoires.CANON, 7), 20), ('Grenade', (-9.6, 1.05, 8.4), 25), ('Jetpack', (-7.4, 1.5, 8), 25), ('Botte', (-4.6, 1.2, 8.6), 65)]
VUES_FAMILLE = {'famille': ((3, 9, 30), (3, 7.2, 0), 42), 'colis': ((13, 4.2, 9), (15, 2.6, -2), 40), 'voile': ((21, 1.5, 14), (15, 10, -2), 62), 'tourelle': ((1.4, 3.6, 13.6), (2.6, 2.0, 7), 40), 'drapeaux': ((1, 6.4, 11), (1, 6.4, 0), 62), 'pied': ((-10, 3.6, 6), (-9.4, 1.3, -2), 46), 'objets': ((-7.2, 2.4, 14), (-6.9, 1.35, 8), 42)}


def batir(nom):
    if nom in accessoires.TOILES: return accessoires.toile(*accessoires.TOILES[nom])
    m = Modele(nom); MODELES[nom](m); d = m.fondre()
    return finir(Ombres([(q[0], q[4]) for q in d.values()]), d)


def photographier(modeles, dossier):
    import carte_vues as V
    V.SOLEIL = 53.5, 180 + 61.4  # hauteur et azimut du soleil du jeu
    def serie(vues, places):
        V.scene(1280, 720, 16); V.poser(modeles, places)
        for nom, vue in vues.items(): V.bpy.context.scene.render.resolution_x = 1850 if nom in ('large', 'famille') else 1280; V.photo(f'{dossier}/{nom}.jpg', *vue)
    if 'Hangar' in modeles and 'Plateau' in modeles: serie(VUES, [('Hangar', (0, 0, 0), 0, 1), ('Plateau', (0, 0, 0), 0, 1)])
    if 'Mat' in modeles: m = Modele('Sol'); m.grille('Dalles', (-60, 0, -60), X * 120, Z * 120, 12, 12, Y, teinte='E9D9B4'); modeles = {**modeles, 'Sol': m.fondre()}; serie(VUES_FAMILLE, [(*p, 1) for p in FAMILLE if p[0] in modeles] + [('Sol', (0, 0, 0), 0, 1)])


def main():
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; t0 = time.time(); os.makedirs(SORTIE, exist_ok=True); faits = {}
    tous = [*MODELES, *accessoires.TOILES]
    for nom in [a for a in args if a in tous] or tous:
        faits[nom] = batir(nom); octets = open(os.path.join(SORTIE, f'{nom}.bin'), 'wb').write(serrer(faits[nom]))
        print('BATI', nom, sum(len(q[4]) for q in faits[nom].values()), 'triangles,', len(faits[nom]), 'matieres,', octets // 1024, 'Ko,', round(time.time() - t0, 1), 's', flush=True)
    if '--photos' in args: photographier(faits, args[args.index('--photos') + 1])


if __name__ == '__main__': main()
