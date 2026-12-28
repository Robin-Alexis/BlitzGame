# Après un essai à deux joueurs : range les photos en planche, une ligne par joueur, et cherche les armes restées blanches.
#   python regarder.py [pas] [HHmmss début] [HHmmss fin]     une photo sur <pas>, 8 sans rien dire
import glob
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

ESSAI = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'construction', 'essai')
COLONNES, LARGEUR = 4, 475
BLANC = 4  # % de points tout blancs dans le bas de l'image, là où sont l'arme et les gants

pas = int(sys.argv[1]) if len(sys.argv) > 1 else 8
debut = sys.argv[2] if len(sys.argv) > 2 else '000000'
fin = sys.argv[3] if len(sys.argv) > 3 else '240000'

joueurs = {}
for chemin in sorted(glob.glob(os.path.join(ESSAI, 'vues', '*.png'))):
    heure, reste = os.path.basename(chemin).split('_')
    if debut <= heure <= fin:
        joueurs.setdefault(reste[:-10], []).append((heure, chemin))  # le numéro de la fenêtre, puis six chiffres


def part_de_blanc(image):
    v = np.asarray(image).astype(int)
    h, l = v.shape[:2]
    bas = v[int(h * .52):int(h * .93), int(l * .30):int(l * .98)]
    return 100 * ((bas.min(2) >= 205) & (bas.max(2) - bas.min(2) <= 14)).mean()


rangs = []
for joueur, photos in joueurs.items():
    images = [(heure, Image.open(chemin).convert('RGB')) for heure, chemin in photos]
    blancs = [heure for heure, image in images if part_de_blanc(image) > BLANC]
    print(f'joueur {joueur} : {len(images)} photos, armes blanches : {blancs or "aucune"}')
    choisies = images[::pas]
    for k in range(0, len(choisies), COLONNES):
        rangs.append([(f'{joueur} {heure}', im.resize((LARGEUR, LARGEUR * im.height // im.width))) for heure, im in choisies[k:k + COLONNES]])
if not rangs:
    sys.exit('Aucune photo.')

planche = Image.new('RGB', (COLONNES * LARGEUR, sum(max(im.height for _, im in rang) for rang in rangs)))
y = 0
for rang in rangs:
    for k, (texte, im) in enumerate(rang):
        ImageDraw.Draw(im).text((6, 4), texte, fill=(255, 0, 255))
        planche.paste(im, (k * LARGEUR, y))
    y += max(im.height for _, im in rang)
sortie = os.path.join(ESSAI, 'planche.jpg')
planche.save(sortie, quality=88)
print(sortie, planche.size)
