# Fabrique la place de l'essai à deux joueurs : le jeu tel qu'il est, plus les deux scripts du scénario.
#   python place.py        → ../construction/essai/Essai.rbxl
# Rien ne change dans le jeu. Mode d'emploi : LISEZMOI.md.
import json
import os
import shutil
import subprocess

ICI = os.path.dirname(os.path.abspath(__file__))
JEU = os.path.dirname(ICI)
SORTIE = os.path.join(JEU, 'construction', 'essai')


def chemins(noeud):
    """Rend complets les chemins du projet, qui ne sera plus lu depuis son dossier."""
    for cle, valeur in noeud.items():
        if cle == '$path':
            noeud[cle] = os.path.join(JEU, valeur).replace('\\', '/')
        elif isinstance(valeur, dict):
            chemins(valeur)


def script(source, nom):
    but = os.path.join(SORTIE, nom)
    shutil.copyfile(os.path.join(ICI, source), but)
    return {'$path': but.replace('\\', '/')}


os.makedirs(os.path.join(SORTIE, 'vues'), exist_ok=True)
with open(os.path.join(JEU, 'default.project.json'), encoding='utf8') as f:
    projet = json.load(f)
chemins(projet['tree'])
projet['tree']['ReplicatedStorage']['EssaiDuoVoie'] = {'$className': 'RemoteEvent'}
projet['tree']['ReplicatedStorage']['EssaiDuoJoueur'] = script('joueur.luau', 'EssaiDuoJoueur.client.luau')
projet['tree']['ServerScriptService']['EssaiDuoServeur'] = script('serveur.luau', 'EssaiDuoServeur.server.luau')
fichier = os.path.join(SORTIE, 'essai.project.json')
with open(fichier, 'w', encoding='utf8') as f:
    json.dump(projet, f, ensure_ascii=False, indent=1)
place = os.path.join(SORTIE, 'Essai.rbxl')
outils = os.path.join(os.path.expanduser('~'), '.rokit', 'bin')
subprocess.run(['rojo', 'build', fichier, '-o', place], check=True, cwd=JEU, env={**os.environ, 'PATH': outils + os.pathsep + os.environ['PATH']})
print(place)
