"""Étape 1 : géométrie, dépliage commun à toutes les pièces d'une arme et cuisson des masques de peinture.
   lancer.py -- masques_brigade.py <dossier> <Nom> [Nom ...]        (les mains suivent leur propre chemin : peau.py, brigade_mains.py, peinture_mains.py)
Écrit <Nom>.npz (position, normale, matière, hauteur, creux, arêtes), <Nom>.json (matières, pièces) et <Nom>.glb (sans texture)."""
import sys, os, json, time
import numpy as np
from brigade import *

dossier, *noms = sys.argv[1:]; T = 2048
fondre_ = atelier.fondre


def fondre(nom, objs):
    """Note sur chaque forme sa hauteur relative (dégradé peint) et un ton au hasard, avant de les souder."""
    for i, o in enumerate(objs):
        me = o.data; z = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', z); z = z.reshape(-1, 3)[:, 2]
        a = me.attributes.new('haut', 'FLOAT', 'POINT'); a.data.foreach_set('value', ((z - z.min()) / max(z.max() - z.min(), 1e-4)).astype(np.float32))
        a = me.attributes.new('ton', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.full(len(z), (i * .618) % 1, np.float32))
    return fondre_(nom, objs)


atelier.fondre = fondre


def agrandir_verres(objs, fois=2.4):
    """Les verres de lunette, au premier plan, reçoivent plus de texture que le reste ; la toile est alors rangée à nouveau."""
    vu = False
    for o in objs.values():
        uv = o.data.uv_layers.active.data; verres = {i for i, s in enumerate(o.material_slots) if s.material.name.startswith('verre_')}
        for p in o.data.polygons:
            if p.material_index in verres:
                vu = True
                for i in p.loop_indices: uv[i].uv = uv[i].uv * fois
    if vu:
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
        bpy.ops.uv.pack_islands(rotate=True, rotate_method='AXIS_ALIGNED', scale=True, margin_method='FRACTION', margin=.0018, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')


def matiere_masque():
    mm = bpy.data.materials.new('masque'); n, l = mm.node_tree.nodes, mm.node_tree.links; n.clear()
    N = lambda t: n.new('ShaderNode' + t); r = {}
    em, out = N('Emission'), N('OutputMaterial'); l.new(em.outputs[0], out.inputs[0]); geo = N('NewGeometry'); r['P'], r['N'] = geo.outputs['Position'], geo.outputs['Normal']
    c = N('CombineXYZ')
    for i, a in enumerate(('mat_id', 'haut', 'ton')): x = N('Attribute'); x.attribute_name = a; l.new(x.outputs['Fac'], c.inputs[i])
    r['I'] = c.outputs[0]
    b = N('Bevel'); b.samples = 5; b.inputs['Radius'].default_value = .035; d = N('VectorMath'); d.operation = 'DOT_PRODUCT'; l.new(b.outputs[0], d.inputs[0]); l.new(geo.outputs['True Normal'], d.inputs[1]); r['E'] = d.outputs['Value']
    a = N('AmbientOcclusion'); a.samples = 6; a.inputs['Distance'].default_value = .4; r['AO'] = a.outputs['AO']
    tex = N('TexImage'); n.active = tex
    return mm, tex, em, l, r


for nom in noms:
    t0 = time.time(); vider(); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.render.bake.margin = 6; sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('FILS', 4))
    atelier.MAX_TRIS = FICHES[nom].get('budget', 13000); FICHES[nom]['dessin'](); objs = terminer(nom); cachees = FICHES[nom].get('cachees', ())
    # une seule liste de matières pour toute l'arme
    mats = sorted({s.material.name for o in objs.values() for s in o.material_slots})
    for o in objs.values():
        ids = np.array([mats.index(s.material.name) for s in o.material_slots], np.float32); k = np.empty(len(o.data.polygons), np.int32); o.data.polygons.foreach_get('material_index', k)
        o.data.attributes.new('mat_id', 'FLOAT', 'FACE').data.foreach_set('value', ids[k])
    # dépliage de toutes les pièces ensemble
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs.values(): o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=radians(58), island_margin=.0018, area_weight=.4, rotate_method='AXIS_ALIGNED')
    bpy.ops.object.mode_set(mode='OBJECT'); agrandir_verres(objs)
    infos = {}
    for k, o in objs.items():
        v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); lo, hi = v.min(0), v.max(0)
        infos[k] = {'centre': [round(float(x), 5) for x in (lo + hi) / 2], 'taille': [round(float(x), 5) for x in hi - lo], 'triangles': len(o.data.polygons), 'sommets': len(v)}
    # copie soudée pour la cuisson ; les pièces cachées partent au loin pour ne pas faire d'ombre
    copies = []
    for k, o in objs.items():
        c = o.copy(); c.data = o.data.copy(); sc.collection.objects.link(c); copies.append(c); o.hide_render = True
        if k in cachees: c.data.transform(Matrix.Translation((40 + 20 * cachees.index(k), 0, 0)))
    bpy.ops.object.select_all(action='DESELECT')
    for c in copies: c.select_set(True)
    bpy.context.view_layer.objects.active = copies[0]
    if len(copies) > 1: bpy.ops.object.join()
    b = bpy.context.view_layer.objects.active; mm, tex, em, l, prises = matiere_masque(); b.data.materials.clear(); b.data.materials.append(mm)
    b.data.polygons.foreach_set('material_index', np.zeros(len(b.data.polygons), np.int32))

    def cuire(nom_, t, ech):
        img = bpy.data.images.new('m', t, t, float_buffer=True); img.colorspace_settings.name = 'Non-Color'; tex.image = img; l.new(prises[nom_], em.inputs[0]); sc.cycles.samples = ech
        bpy.ops.object.bake(type='EMIT'); a = np.empty(t * t * 4, np.float32); img.pixels.foreach_get(a); bpy.data.images.remove(img); return a.reshape(t, t, 4)[..., :3]
    P = cuire('P', T, 1); N_ = cuire('N', T, 1); I = cuire('I', T, 1); E = cuire('E', T, 3)[..., 0]; AO = cuire('AO', T // 2, 8)[..., 0]
    for i in range(len(cachees)): P[..., 0] = np.where((P[..., 0] > 30 + 20 * i) & (P[..., 0] < 50 + 20 * i), P[..., 0] - 40 - 20 * i, P[..., 0])
    np.savez(f'{dossier}/{nom}.npz', P=P.astype(np.float16), N=N_.astype(np.float16), I=np.rint(I[..., 0]).astype(np.int8), H=(np.clip(I[..., 1], 0, 1) * 255).astype(np.uint8), R=(np.clip(I[..., 2], 0, 1) * 255).astype(np.uint8), AO=(np.clip(AO, 0, 1) * 255).astype(np.uint8), E=(np.clip(E, 0, 1) * 255).astype(np.uint8))
    bpy.data.objects.remove(b)
    for o in objs.values():
        o.hide_render = False; o.data.materials.clear()
        for a in ('haut', 'ton', 'mat_id'): o.data.attributes.remove(o.data.attributes[a])
        for k in list(o.keys()): del o[k]
    json.dump({'matieres': mats, 'pieces': infos}, open(f'{dossier}/{nom}.json', 'w'))
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=f'{dossier}/{nom}.glb', export_format='GLB', use_selection=True, export_materials='NONE')
    uv = sum(1 for p in range(0, T * T, 97) if P.reshape(-1, 3)[p].any()) / (T * T / 97)
    print('MASQUES', nom, {k: v['triangles'] for k, v in infos.items()}, f'toile remplie {uv:.0%}', f'{time.time() - t0:.0f} s', flush=True)
