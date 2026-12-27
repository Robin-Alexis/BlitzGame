"""Range pour le jeu les modèles communs à toutes les maps, écrits par objets.py : compressés (zstd puis base64) et coupés en
morceaux que Studio accepte, dans jeu/atelier/objets. Lancer : python objets_ranger.py [Nom ...]      (il faut Node ; sans nom : tous)"""
import glob, os, sys
from atelier_brigade import MORCEAU, compresser

ICI = os.path.dirname(os.path.abspath(__file__))
BRUT, SORTIE = os.path.join(ICI, '..', 'sortie', 'objets'), os.path.join(ICI, '..', 'jeu', 'atelier', 'objets')


def ranger(nom):
    texte = compresser(open(os.path.join(BRUT, f'{nom}.bin'), 'rb').read())
    for vieux in glob.glob(os.path.join(SORTIE, f'{nom}_*.txt')): os.remove(vieux)
    for i, k in enumerate(range(0, len(texte), MORCEAU)):
        with open(os.path.join(SORTIE, f'{nom}_{i + 1}.txt'), 'w', newline='\n') as f: f.write(texte[k:k + MORCEAU])
    return len(texte)


if __name__ == '__main__':
    os.makedirs(SORTIE, exist_ok=True); tous = sorted(os.path.basename(f)[:-4] for f in glob.glob(os.path.join(BRUT, '*.bin')))
    for nom in sys.argv[1:] or tous: print('RANGE', nom, ranger(nom) // 1024, 'Ko')
