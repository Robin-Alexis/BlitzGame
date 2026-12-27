"""Aperçu rapide (EEVEE) :  lancer.py -- apercu_brigade.py <sortie.png> [--az 205,240] [--demonte] [--joueur] Nom Nom ...      --joueur : aussi l'arme au repos, vue par le joueur, sans les mains"""
import sys, os, time
from brigade import *; import apercu, gestes
args = sys.argv[1:]; sortie = args.pop(0); az = [198, 148]; demonte = joueur = False; noms = []
while args:
    a = args.pop(0)
    if a == '--az': az = [float(x) for x in args.pop(0).split(',')]
    elif a == '--demonte': demonte = True
    elif a == '--joueur': joueur = True
    else: noms.append(a)
L, H = 900, 520
for nom in noms or list(FICHES):
    t = time.time(); vider(); apercu.studio((.42, .36, .25)); atelier.MAX_TRIS = FICHES[nom].get('budget', 13000); FICHES[nom]['dessin'](); r = terminer(nom)
    print(nom, {k: len(o.data.polygons) for k, o in r.items()}, 'total', sum(len(o.data.polygons) for o in r.values()), [round(x, 2) for x in r['Corps'].dimensions], round(time.time() - t, 1), 's')
    for k in FICHES[nom].get('cachees', ()): r[k].hide_render = not demonte
    if demonte:
        for i, (k, o) in enumerate(r.items()):
            if k != 'Corps': o.location = {'Chargeur': (0, .1, -.9), 'Culasse': (0, -.45, 0)}.get(k, (0, 0, .7 + .3 * i))
        bpy.context.view_layer.update()
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 16
    for i, a in enumerate(az):
        for x in [x for x in sc.objects if x.type in ('LIGHT', 'CAMERA')]: bpy.data.objects.remove(x)
        apercu.cadrer([o for o in r.values() if not o.hide_render], a, 14 if i == 0 else 20, L, H)
        sc.render.filepath = f'{os.path.splitext(sortie)[0]}_{nom}_{i}.png'; bpy.ops.render.render(write_still=True)
    if joueur:
        for x in [x for x in sc.objects if x.type in ('LIGHT', 'CAMERA')]: bpy.data.objects.remove(x)
        for o in r.values(): o.matrix_world = Matrix(gestes.Clip(nom, FICHES[nom], 1).ecran(0).tolist())
        c = apercu.camera((0, 0, 0), (0, 1, 0)); c.data.sensor_fit = 'VERTICAL'; c.data.angle = radians(70); c.data.clip_start = .02; sc.render.resolution_x, sc.render.resolution_y = 1280, 720
        apercu.lampe((-3, -1, 6), (1, 3, -1), 420, 4, (1, .95, .88)); apercu.lampe((5, 7, 3), (1, 3, -1), 260, 4, (.7, .85, 1)); apercu.lampe((-2, -2, 0), (1, 3, -1), 60, 3)
        sc.render.filepath = f'{os.path.splitext(sortie)[0]}_{nom}_joueur.png'; bpy.ops.render.render(write_still=True)
