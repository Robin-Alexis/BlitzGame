"""Vignettes sur fond transparent :  python vignettes.py <dossier> <sortie> <largeur> <Nom:Style> ..."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from atelier import *; from apercu import studio, cadrer; from assembler import charger
AZ = {'Lanterne': -72, 'Grimoire': -76, 'Medaillon': -82, 'Scaphandre': 205, 'Musette': 205, 'Fanfare': 205, 'GobeMouche': 205, 'Eclipse': 205}
dossier, sortie, L = sys.argv[1], sys.argv[2], int(sys.argv[3])
for q in sys.argv[4:]:
    nom, style = q.split(':'); vider(); studio(); objs = charger(dossier, nom, style); bpy.context.view_layer.update()
    cadrer(objs, AZ.get(nom, 200), 14, L, int(L * .6), 1.04); sc = bpy.context.scene; sc.render.film_transparent = True
    sc.render.filepath = f'{sortie}/{nom}_{style}.png'; bpy.ops.render.render(write_still=True)
