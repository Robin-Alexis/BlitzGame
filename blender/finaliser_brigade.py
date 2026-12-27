"""Étape 3 : textures à la taille du jeu (couleur et relief 1024, rugosité/métal et lueur 512).
   python finaliser_brigade.py <dossier masques> <dossier final> [Nom ...]"""
import sys, os, glob, shutil
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image

de, vers, *noms = sys.argv[1:]; os.makedirs(vers, exist_ok=True)
noms = noms or sorted(os.path.basename(f)[:-4] for f in glob.glob(f'{de}/*.glb'))


def reduire(f):
    im = Image.open(f); t = 512 if f[-6:] in ('_m.jpg', '_e.jpg') else 1024
    if f.endswith('_n.png'):  # moyenne des directions, remise à la longueur 1
        k = im.size[0] // t; n = (np.asarray(im, np.float32).reshape(t, k, t, k, 3).mean((1, 3)) - 127) / 127; n /= np.linalg.norm(n, axis=2, keepdims=True); Image.fromarray(np.rint(127 + 127 * n).astype(np.uint8)).save(os.path.join(vers, os.path.basename(f))); return
    im.resize((t, t), Image.BOX if im.size[0] % t == 0 else Image.LANCZOS).save(os.path.join(vers, os.path.basename(f)), quality=91, subsampling=0)


for nom in noms:
    for f in (f'{nom}.glb', f'{nom}.json', *(['Peau.npz', 'Mains.npz'] if nom == 'Mains' else [])): shutil.copyfile(f'{de}/{f}', f'{vers}/{f}')
with ThreadPoolExecutor(6) as p: list(p.map(reduire, [f for nom in noms for f in glob.glob(f'{de}/{nom}_*.jpg') + glob.glob(f'{de}/{nom}_*.png')]))
print('FINAL', len(noms), 'modeles', round(sum(os.path.getsize(f) for f in glob.glob(vers + '/*')) / 1e6, 1), 'Mo')
