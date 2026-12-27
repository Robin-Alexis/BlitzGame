"""Ce que voit le joueur :  python vue.py <dossier> <image_prefixe> <Nom:Style[:v]> ...   (v = en visant)"""
import sys, os, json; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from atelier import *; from apercu import studio, lampe, camera; from assembler import charger
dossier, pre = sys.argv[1:3]; POSES = json.load(open(ICI + '/poses.json')); L = int(os.environ.get('LARG', 520))


def main(h):
    """Repère d'une main : pouce le long de « axe », avant-bras vers « bras »."""
    Z = Vector(h['axe']).normalized(); d = Vector(h['bras']); Y = -(d - Z * d.dot(Z)).normalized(); X = Y.cross(Z)
    return Matrix(((X.x, Y.x, Z.x, h['c'][0]), (X.y, Y.y, Z.y, h['c'][1]), (X.z, Y.z, Z.z, h['c'][2]), (0, 0, 0, 1)))


for q in sys.argv[3:]:
    nom, style, *v = q.split(':'); h = POSES[nom]; vider(); studio((.3, .55, .85)); sc = bpy.context.scene
    x, y, z = h['position']
    W = Matrix.Translation((0, 1.6, -h['viseur'])) if v else Matrix.Translation((x, -z, y)) @ Matrix.Rotation(math.radians(5), 4, 'Z')
    for o in charger(dossier, nom, style): o.matrix_world = W
    for o in charger(dossier, 'GantDroit', style): o.matrix_world = W @ main(h.get('droite', POSES['_droite']))
    if 'gauche' in h:
        for o in charger(dossier, 'GantGauche', style): o.matrix_world = W @ main(h['gauche'])
    c = camera((0, 0, 0), (0, 1, 0)); c.data.sensor_fit = 'VERTICAL'; BORD = float(os.environ.get('BORD', 1)); c.data.angle = 2 * math.atan(BORD * math.tan(math.radians(40 if not v else 30)))  # BORD > 1 : image plus large que l'écran
    lampe((-3, -1, 6), (1, 3, -1), 420, 4, (1, .95, .88)); lampe((5, 7, 3), (1, 3, -1), 260, 4, (.7, .85, 1)); lampe((-2, -2, 0), (1, 3, -1), 60, 3)
    sc.render.resolution_x, sc.render.resolution_y = int(L * BORD), int(L * BORD * .5625)
    sc.render.film_transparent = 'FILM' in os.environ
    sc.render.filepath = f'{pre}{nom}{"_v" if v else ""}.png'; bpy.ops.render.render(write_still=True)
