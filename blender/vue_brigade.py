"""Images des armes peintes (EEVEE) :  lancer.py -- vue_brigade.py <dossier> <prefixe> <mode> Nom[:style] ...
   mode : fiche (vue de profil), dos (autre profil), joueur (vue à la première personne avec les mains), visee (en visant)"""
import sys, os
from brigade import *; import numpy as np, apercu, brigade_mains, gestes


def materiau(dossier, nom, style):
    """Matière finale d'une arme ou des mains : couleur, rugosité, métal, relief et zones lumineuses."""
    cle = f'{nom}_{style}'
    if cle in bpy.data.materials: return bpy.data.materials[cle]
    m = bpy.data.materials.new(cle); n, l = m.node_tree.nodes, m.node_tree.links; b = next(x for x in n if x.type == 'BSDF_PRINCIPLED'); f = f'{dossier}/{cle}'
    def image(suffixe, donnee=False):
        x = n.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(f + suffixe, check_existing=True)
        if donnee: x.image.colorspace_settings.name = 'Non-Color'
        return x.outputs[0]
    c = image('_c.jpg'); l.new(c, b.inputs['Base Color']); q = n.new('ShaderNodeSeparateColor'); l.new(image('_m.jpg', True), q.inputs[0]); l.new(q.outputs[1], b.inputs['Roughness']); l.new(q.outputs[2], b.inputs['Metallic'])
    if os.path.exists(f + '_n.png'): x = n.new('ShaderNodeNormalMap'); l.new(image('_n.png', True), x.inputs['Color']); l.new(x.outputs[0], b.inputs['Normal'])
    if os.path.exists(f + '_e.jpg'):
        x = n.new('ShaderNodeMath'); x.operation = 'MULTIPLY'; x.inputs[1].default_value = .55; l.new(image('_e.jpg', True), x.inputs[0]); l.new(c, b.inputs['Emission Color']); l.new(x.outputs[0], b.inputs['Emission Strength'])
    return m


def charger(dossier, nom, style):
    """Importe les pièces d'une arme avec sa peinture : {'Corps': objet, ...} ; pour les mains : MainD, MainG et leurs os OsD, OsG."""
    avant = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{dossier}/{nom}.glb', disable_bone_shape=True); r = {}; m = materiau(dossier, nom, style)
    for o in set(bpy.data.objects) - avant:
        cle = o.name.split('.')[0]; r[cle if nom == 'Mains' else cle.split('__')[1]] = o; o.rotation_mode = 'QUATERNION'
        if o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(m)
    return r


def poser_mains(mains, clip, t):
    """Pose et plie les deux mains comme dans un geste, à l'instant t."""
    W = clip.ecran(t)
    for q in 'DG':
        ar = mains['Os' + q]; mains['Main' + q].hide_render = q == 'G' and not clip.H['G'] and not clip.f.get('gauche')
        ar.matrix_world = Matrix((W @ clip.place_main(q, t)).tolist()); brigade_mains.plier(ar, gestes.articuler(clip.doigts(q, t), 1 if q == 'D' else -1, gestes.bras_de(clip.bras(q, t))))


def eevee(L, H, ech=32):
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = ech; sc.render.resolution_x, sc.render.resolution_y = L, H; sc.render.resolution_percentage = 100
    try: sc.eevee.use_raytracing = False
    except AttributeError: pass
    return sc


def studio_clair(fond=(.32, .36, .42)):
    apercu.studio(fond); bpy.context.scene.view_settings.look = 'AgX - Medium High Contrast'; bpy.context.scene.view_settings.exposure = .25


if __name__ == '__main__':
    dossier, pre, mode, *noms = sys.argv[1:]; L, H = int(os.environ.get('LARG', 900)), int(os.environ.get('HAUT', 520))
    for q in noms:
        nom, _, style = q.partition(':'); style = style or 'Classique'; vider(); f = FICHES[nom]
        if mode in ('fiche', 'dos'):
            studio_clair(); r = charger(dossier, nom, style)
            for k in f.get('cachees', ()): r[k].hide_render = True
            eevee(L, H); bpy.context.view_layer.update(); apercu.cadrer([o for o in r.values() if not o.hide_render], 200 if mode == 'fiche' else 148, 13 if mode == 'fiche' else 20, L, H)
        else:
            import json, gestes_armes
            studio_clair((.30, .55, .85)); r = charger(dossier, nom, style); mains = charger(dossier, 'Mains', 'Bleus'); c = gestes_armes.clips(nom, f, json.load(open(f'{dossier}/{nom}.json'))['pieces'])['Repos']
            if mode == 'visee': W = np.eye(4); W[:3, 3] = 0, gestes.DISTANCE_VISEE * np.tan(radians(35)) / np.tan(radians(27.5)), -f['viseur']; c.ecran = lambda t: W
            for k, o in r.items(): o.matrix_world = Matrix((c.ecran(0) @ c.place(k, 0)).tolist()); o.hide_render = not c.visible(k, 0)
            poser_mains(mains, c, 0); sc = eevee(L, H); c = apercu.camera((0, 0, 0), (0, 1, 0)); c.data.sensor_fit = 'VERTICAL'; c.data.angle = radians(float(os.environ.get("FOV", 70 if mode == "joueur" else 55))); c.data.clip_start = .02
            apercu.lampe((-3, -1, 6), (1, 3, -1), 420, 4, (1, .95, .88)); apercu.lampe((5, 7, 3), (1, 3, -1), 260, 4, (.7, .85, 1)); apercu.lampe((-2, -2, 0), (1, 3, -1), 60, 3)
        bpy.context.scene.render.filepath = f'{pre}{nom}_{style}_{mode}.png'; bpy.ops.render.render(write_still=True); print('VUE', nom, style, mode, flush=True)
