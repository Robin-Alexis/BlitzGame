"""Range les maps pour Studio : compresse les mailles de carte_construire.py et les textures dans jeu/atelier/carte.
Lancer : python carte_ranger.py [PortBoulon] [FortFracas] [MontBoucan] [--sanstextures]      (sans nom : toutes ; il faut Node pour la compression zstd)

  Textures/<Nom>_<n>.txt          les matières peintes, communes à toutes les maps
  <map>/Modeles/<Nom>_<n>.txt     ses modèles
  <map>/Dessin/Plan_<n>.txt       sa mini-carte (carte_plan.py)
  <map>/Plan.json                 où va chaque chose
Chaque .txt : zstd puis base64, en morceaux que Studio accepte. Au passage, les règles de la map : jeu/partage/Donnees/Carte/<map>.luau."""
import os, sys, glob, json, shutil
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from atelier_brigade import compresser, blocs, brute, MORCEAU
import boucan_regles, carte_plan, carte_regles, fort_regles, port_regles

ICI = os.path.dirname(os.path.abspath(__file__)); CARTE = os.path.join(ICI, '..', 'sortie', 'carte'); SORTIE = os.path.join(ICI, '..', 'jeu', 'atelier', 'carte')
EXACTES = ('Enseignes', 'Affiches', 'Fort', 'Plan')   # traits nets : pas de compression par blocs
REGLES = dict(PortBoulon=port_regles, FortFracas=fort_regles, MontBoucan=boucan_regles)
MODULES = os.path.join(ICI, '..', 'jeu', 'partage', 'Donnees', 'Carte')


def texture(f): im = Image.open(f).convert('RGB'); return brute(im) if os.path.basename(f)[:-4] in EXACTES else blocs(im)


def ranger(tache):
    sous, f, lire = tache; t = compresser(lire(f)); d = os.path.join(SORTIE, sous); nom = os.path.basename(f)[:-4]
    for i, k in enumerate(range(0, len(t), MORCEAU)): open(os.path.join(d, f'{nom}_{i + 1}.txt'), 'w', newline='\n').write(t[k:k + MORCEAU])
    return len(t)


def main():
    noms = [a for a in sys.argv[1:] if a in REGLES] or list(REGLES); taches = []; os.makedirs(MODULES, exist_ok=True)
    for nom in noms:
        brut = f'{CARTE}/brut/{nom}'; assert os.path.exists(f'{brut}/Plan.json'), f'{nom} : lancer d\'abord carte_construire.py -- {nom} --ranger'
        carte_plan.DESSINS[nom]().save(f'{brut}/Plan.png'); open(f'{MODULES}/{nom}.luau', 'w', encoding='utf8', newline='\n').write(carte_regles.luau(REGLES[nom]))
        taches += [(f'{nom}/Modeles', f, lambda f: open(f, 'rb').read()) for f in sorted(glob.glob(f'{brut}/*.bin'))] + [(f'{nom}/Dessin', f'{brut}/Plan.png', texture)]
    if '--sanstextures' not in sys.argv: taches += [('Textures', f, texture) for f in sorted(glob.glob(f'{CARTE}/textures/*.png'))]
    for s in {t[0] for t in taches}: shutil.rmtree(f'{SORTIE}/{s}', ignore_errors=True); os.makedirs(f'{SORTIE}/{s}')
    with ThreadPoolExecutor(3) as p: t = list(p.map(ranger, taches))
    for nom in noms: plan = json.load(open(f'{CARTE}/brut/{nom}/Plan.json')); json.dump({'cote': carte_plan.COTES[nom], **plan}, open(f'{SORTIE}/{nom}/Plan.json', 'w'), separators=(',', ':'))
    for s in sorted({q[0].split('/')[0] for q in taches}): print('RANGE', s, sum(q[0].split('/')[0] == s for q in taches), 'fichiers,', round(sum(a for a, q in zip(t, taches) if q[0].split('/')[0] == s) / 1e6, 2), 'Mo de texte')


if __name__ == '__main__': main()
