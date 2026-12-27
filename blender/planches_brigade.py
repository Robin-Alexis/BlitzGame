"""Planches de présentation (Pillow).  python planches_brigade.py <dossier images> <sortie>
   Images attendues : {Nom}_Classique_fiche.png et {Nom}_OrRoyal_fiche.png (vue_brigade.py), {Nom}_jeu.png (prises dans Studio ; sans elles, pas de planche 4)"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageOps
from video_brigade import TITRES

images, sortie = sys.argv[1:3]; W, H, B, M = 480, 280, 60, 18; police = lambda t, gras=True: ImageFont.truetype('C:/Windows/Fonts/' + ('arialbd.ttf' if gras else 'arial.ttf'), t)
COULEURS = {'Soldat': '4C8DFF', 'Mitrailleur': 'E2553F', 'Médecin': '3FBF7F', 'Sniper': '9A6BE0', 'Furtif': '9DB2D3', 'Démolisseur': 'F0912D', 'Ingénieur': 'F2C230', 'Hiver': '6CC6EE', 'Noël': 'D93A45', 'Nouvel An': 'D9A62E'}
noms = list(TITRES); fetes = [n for n in noms if TITRES[n][1].startswith(('Hiver', 'Noël', 'Nouvel An'))]; principales = [n for n in noms if n not in fetes]


def planche(fichier, titre, sous, tuiles, colonnes):
    lignes = -(-len(tuiles) // colonnes); im = Image.new('RGB', (colonnes * (W + M) + M, 104 + lignes * (H + B + M)), '#1B2433'); d = ImageDraw.Draw(im); d.text((M + 4, 18), titre, font=police(38), fill='white'); d.text((M + 4, 64), sous, font=police(20, False), fill='#A9B8CE')
    for i, (nom, vue) in enumerate(tuiles):
        x, y = M + (i % colonnes) * (W + M), 104 + (i // colonnes) * (H + B + M); t = ImageOps.fit(Image.open(f'{images}/{nom}_{vue}.png').convert('RGB'), (W, H), Image.LANCZOS); masque = Image.new('L', (W * 2, H * 2), 0); ImageDraw.Draw(masque).rounded_rectangle((0, 0, W * 2 - 1, H * 2 - 1), 28, fill=255)
        d.rounded_rectangle((x, y, x + W - 1, y + H + B - 1), 14, fill='#263247'); im.paste(t, (x, y), masque.resize((W, H), Image.LANCZOS))
        n, classe = TITRES[nom]; c = '#' + COULEURS[classe.split(',')[0].split(' et ')[0]]; d.rounded_rectangle((x + 14, y + H + 10, x + 19, y + H + B - 11), 2, fill=c); d.text((x + 30, y + H + 5), n, font=police(23), fill='white'); d.text((x + 30, y + H + 33), classe, font=police(15, False), fill=c)
    im.save(f'{sortie}/{fichier}', quality=90, subsampling=0); print('PLANCHE', fichier, im.size, round(os.path.getsize(f'{sortie}/{fichier}') / 1e6, 1), 'Mo')


planche('Planche_1_Armes.jpg', f'Les {len(principales)} armes de base', 'Les armes de chaque classe, puis les armes de poing', [(n, 'Classique_fiche') for n in principales], 6)
planche('Planche_2_Fetes.jpg', f"Les {len(fetes)} armes de l'hiver", "Neige, Père Fouettard, pain d'épices, bois de cerf, marrons chauds, cadeaux et douze coups de minuit", [(n, 'Classique_fiche') for n in fetes], 4)
planche('Planche_3_Or_Royal.jpg', 'Le style Or Royal', 'La même arme en rouge et or : seule la peinture change', [(n, 'OrRoyal_fiche') for n in noms], 6)
if all(os.path.exists(f'{images}/{n}_jeu.png') for n in noms): planche('Planche_4_En_main.jpg', 'En main, dans le jeu', 'Images prises dans Roblox Studio', [(n, 'jeu') for n in noms], 6)
