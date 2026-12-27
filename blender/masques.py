"""Étape 1 : géométrie, dépliage et cuisson des masques (position, normale, creux, arêtes, matière).
   python masques.py <Nom> <dossier>"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from atelier import *; import atelier; from armes2 import ARMES
from mathutils.bvhtree import BVHTree

nom, dossier = sys.argv[1:3]
vider(); sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.render.bake.margin = 5
ARMES[nom](); objs = terminer(nom)

# Guirlande de Noël : posée automatiquement sur les flancs en « tirant » des rayons sur l'arme
if nom not in ('GantDroit', 'GantGauche', 'Medaillon', 'Lanterne', 'Grimoire'):
    o = objs['Corps']; bvh = BVHTree.FromPolygons([v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
    ys = [v.co.y for v in o.data.vertices]; y0, y1 = max(min(ys) + .25, -1.3), min(max(ys) - .3, 2.2)
    ampoules = ['E02020', 'F5B81C', '1FA34A', '2F7BE8']; k = 0
    for s in (-1, 1):
        pts, n = [], int((y1 - y0) / .075)
        for i in range(n + 1):
            y = y0 + (y1 - y0) * i / n; ph = (y - y0) / .62
            for dz in (0, .08, -.08, .16, .26):
                h = bvh.ray_cast(Vector((s * 5, y, .84 - .17 * abs(math.sin(ph * math.pi)) + dz)), Vector((-s, 0, 0)))
                if h[0]: break
            if not h[0]: continue
            x = h[0].x + s * .03
            if pts: x = pts[-1][0] + max(-.07, min(.07, x - pts[-1][0]))
            p = (x, y, h[0].z); pts.append(p)
            if i % 4 == 2:
                c = matiere('lueur', ampoules[k % 4]); k += 1
                tour([(-.02, .028), (.02, .03), (.025, 0)], matiere('peinture', '0F5A2C'), (p[0] + s * .02, p[1], p[2] - .02), 'Z', 8, rond=0)
                tour([(-.15, 0), (-.13, .025), (-.08, .046), (-.03, .036), (-.01, .024)], c, (p[0] + s * .035, p[1], p[2] - .01), 'Z', 10, rond=0, lisse=80)
        if len(pts) > 3: cable(pts, .019, matiere('peinture', '0F5A2C'), 2, n=1)
    objs['Deco'] = fondre(f'{nom}__Deco', list(atelier.PIECES)); atelier.PIECES.clear()

mm = bpy.data.materials.new('masque'); mm.use_nodes = True
n, l = mm.node_tree.nodes, mm.node_tree.links; n.clear()
em, out = n.new('ShaderNodeEmission'), n.new('ShaderNodeOutputMaterial'); l.new(em.outputs[0], out.inputs[0])
geo = n.new('ShaderNodeNewGeometry')
bev = n.new('ShaderNodeBevel'); bev.samples = 5; bev.inputs['Radius'].default_value = .035
dot = n.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; l.new(bev.outputs[0], dot.inputs[0]); l.new(geo.outputs['True Normal'], dot.inputs[1])
ao = n.new('ShaderNodeAmbientOcclusion'); ao.samples = 6; ao.inputs['Distance'].default_value = .35
cc = n.new('ShaderNodeCombineXYZ'); l.new(ao.outputs['AO'], cc.inputs[0]); l.new(dot.outputs['Value'], cc.inputs[1])
tex = n.new('ShaderNodeTexImage'); idx = n.new('ShaderNodeAttribute'); idx.attribute_name = 'mat_id'


def cuire(o, prise, T, ech):
    img = bpy.data.images.new('m', T, T, float_buffer=True); img.colorspace_settings.name = 'Non-Color'
    tex.image = img; n.active = tex; l.new(prise, em.inputs[0]); sc.cycles.samples = ech
    bpy.ops.object.bake(type='EMIT')
    a = np.empty(T * T * 4, np.float32); img.pixels.foreach_get(a); bpy.data.images.remove(img)
    return a.reshape(T, T, 4)[..., :3]


for cle, o in objs.items():
    T = 256 if cle == 'Deco' else 512 if (nom, cle) == ('Medaillon', 'Corps') else 1024
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=.0025, area_weight=.3)
    bpy.ops.object.mode_set(mode='OBJECT')
    noms = [s.material.name for s in o.material_slots]
    at = o.data.attributes.new('mat_id', 'FLOAT', 'FACE'); at.data.foreach_set('value', [float(p.material_index) for p in o.data.polygons])
    o.data.materials.clear(); o.data.materials.append(mm)
    for p in o.data.polygons: p.material_index = 0
    for x in objs.values(): x.hide_render = (x.name.endswith('Deco') and cle != 'Deco')
    P = cuire(o, geo.outputs['Position'], T, 1); N = cuire(o, geo.outputs['Normal'], T, 1); I = cuire(o, idx.outputs['Fac'], T, 1)[..., 0]
    M = cuire(o, cc.outputs[0], T, 1 if cle == 'Deco' else 10)
    np.savez(f'{dossier}/{o.name}.npz', P=P, N=N, I=np.rint(I).astype(np.int16), AO=M[..., 0], E=M[..., 1])
    json.dump(noms, open(f'{dossier}/{o.name}.json', 'w'))
    o.data.attributes.remove(o.data.attributes['mat_id'])
for o in objs.values():
    o.hide_render = False; o.data.materials.clear()
    for k in list(o.keys()): del o[k]
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=f'{dossier}/{nom}.glb', export_format='GLB', use_selection=True)
print('MASQUES', nom, {o.name: len(o.data.polygons) for o in objs.values()})
