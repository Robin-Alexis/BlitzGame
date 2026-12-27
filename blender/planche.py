"""Planche d'un style :  python planche.py <dossier> <style> <image.png> [largeur]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from atelier import *; from apercu import studio, lampe, camera; from assembler import charger
dossier, style, img = sys.argv[1:4]; L = int(sys.argv[4]) if len(sys.argv) > 4 else 1200
FOND = {'Classique': (.035, .05, .085), 'OrRoyal': (.05, .02, .035), 'Reveillon': (.03, .075, .09), 'Magma': (.03, .02, .025), 'Galaxie': (.025, .02, .06)}
vider(); studio(FOND[style]); sc = bpy.context.scene
az, el = math.radians(201), math.radians(13)
d = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
dr = Vector((0, 0, 1)).cross(d).normalized(); ha = d.cross(dr)
for nom, x, y in (('Cloueuse', -5.6, 2.9), ('Agrafeuse', -.1, 2.9), ('Boulonneur', 5.3, 2.9), ('Betonniere', -5.4, -.2), ('Theodolite', 4.4, -.25), ('Rivet', -3.9, -3.2), ('Medaillon', .2, -.1)):
    objs = charger(dossier, nom, style); bpy.context.view_layer.update()
    if nom == 'Medaillon':
        for o in objs: o.rotation_euler.z += math.radians(-69); o.scale = (1.55,) * 3
        bpy.context.view_layer.update()
    pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
    mil = lambda a: (max(p.dot(a) for p in pts) + min(p.dot(a) for p in pts)) / 2
    for o in objs: o.location += dr * (x - mil(dr)) + ha * (y - mil(ha))
for nom, x, y, rz in (('GantDroit', 3.0, -3.3, 0), ('GantGauche', 6.6, -3.3, 0)):
    objs = charger(dossier, nom, style)
    for o in objs: o.location += dr * x + ha * y
cam = camera(d * 40, (0, 0, 0), 50); cam.data.type = 'ORTHO'; cam.data.ortho_scale = 17.4
lampe(d * 9 + ha * 12 - dr * 6, (0, 0, 0), 5200, 9, (1, .95, .87)); lampe(-d * 8 + ha * 9 + dr * 5, (0, 0, 0), 5200, 8, (.62, .8, 1)); lampe(d * 14 - ha * 7 + dr * 8, (0, 0, 0), 1300, 10, (1, .86, .8))
sc.render.resolution_x, sc.render.resolution_y = L, int(L * .6)
sc.render.filepath = img; bpy.ops.render.render(write_still=True); print('PLANCHE', style)
