# Les portraits des sept classes, détourés, pour les menus (affichage_lobby.py) : sortie/cartes_postales/Portrait_<Classe>.png.
#   python portraits.py [Classe ...]
import os, sys
import numpy as np
from PIL import Image
from vue_personnages import Scene

ICI = os.path.dirname(os.path.abspath(__file__))
SORTIE = os.path.join(ICI, '..', 'sortie', 'cartes_postales')
CLASSES = ('Soldat', 'Mitrailleur', 'Medecin', 'Sniper', 'Furtif', 'Demolisseur', 'Ingenieur')
COTE = 320
VUE = '-28:2:3.9:1.56'  # d'un peu de côté, la tête et le haut des épaules


def detourer(scene, vue=VUE, pose='debout', equipe='Bleus', cote=COTE):
    """La même image sur fond noir puis blanc : ce qui change d'une image à l'autre est transparent."""
    noir, blanc = (np.asarray(scene.photo(vue, pose, equipe, cote, cote, sol=False, fond=f), float) / 255 for f in ((0, 0, 0), (1, 1, 1)))
    vide = np.clip(np.linspace(1.10, .92, cote), 0, 1)[:, None]
    a = np.clip(1 - (blanc - noir).mean(2) / vide, 0, 1)
    c = np.clip(noir / np.maximum(a, .02)[..., None], 0, 1)
    return Image.fromarray((np.dstack([c, a]) * 255 + .5).astype(np.uint8))


if __name__ == '__main__':
    for classe in sys.argv[1:] or CLASSES:
        scene = Scene(classe, donnees=os.path.join(ICI, '..', 'jeu', 'atelier', 'donnees_personnages'))
        detourer(scene).save(os.path.join(SORTIE, f'Portrait_{classe}.png'))
        print('PORTRAIT', classe, flush=True)
