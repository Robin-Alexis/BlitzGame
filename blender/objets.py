"""Les modèles communs à toutes les maps : le hangar des menus et sa plaque tournante.
Se lance dans Blender, puis objets_ranger.py les compresse pour le jeu ; les deux d'un coup : sh blender/refaire_objets.sh

  blender -b --factory-startup -P objets.py -- [Nom ...] [--photos dossier]      sans nom : tous

Écrit sortie/objets/<Nom>.bin, au même format que les modèles des maps (carte_construire.py)."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carte_outils import *
from carte_construire import Ombres, finir, serrer
import hangar

SORTIE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sortie', 'objets')
MODELES = dict(Hangar=hangar.hangar, Plateau=hangar.plateau)
VUES = {  # pour --photos : d'où, vers où, champ vertical
    'accueil': ((1.4, 3.3, 11.6), (1.4, 3.4, 0), 40),
    'large': ((1.4, 3.3, 11.6), (1.4, 3.4, 0), 40),
    'classes': ((-3.4, 3.3, 12.2), (3.0, 3.3, 4.0), 40),
    'dessus': ((-14, 14, 17), (4, 2, -18), 62),
    'dehors': ((0, 5.0, -24), (0, 3, -60), 60),
}


def batir(nom):
    m = Modele(nom); MODELES[nom](m); d = m.fondre()
    return finir(Ombres([(q[0], q[4]) for q in d.values()]), d)


def photographier(modeles, dossier):
    import carte_vues as V
    V.SOLEIL = 53.5, 180 + 61.4  # hauteur et azimut du soleil du jeu
    V.scene(1280, 720, 16); V.poser(modeles, [('Hangar', (0, 0, 0), 0, 1), ('Plateau', (0, 0, 0), 0, 1)])
    for nom, vue in VUES.items(): V.bpy.context.scene.render.resolution_x = 1850 if nom == 'large' else 1280; V.photo(f'{dossier}/{nom}.jpg', *vue)


def main():
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; t0 = time.time(); os.makedirs(SORTIE, exist_ok=True); faits = {}
    for nom in [a for a in args if a in MODELES] or MODELES:
        faits[nom] = batir(nom); octets = open(os.path.join(SORTIE, f'{nom}.bin'), 'wb').write(serrer(faits[nom]))
        print('BATI', nom, sum(len(q[4]) for q in faits[nom].values()), 'triangles,', len(faits[nom]), 'matieres,', octets // 1024, 'Ko,', round(time.time() - t0, 1), 's', flush=True)
    if '--photos' in args: photographier(faits, args[args.index('--photos') + 1])


if __name__ == '__main__': main()
