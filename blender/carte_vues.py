"""Rendus de contrôle de la map (EEVEE) : met des Modele dans Blender avec leurs textures et leurs teintes, puis photographie."""
import os
from math import radians, sin, cos
import numpy as np, bpy
from mathutils import Matrix, Vector, Euler

ICI = os.path.dirname(os.path.abspath(__file__)); TEXTURES = os.path.join(ICI, '..', 'sortie', 'carte', 'textures')
SOLEIL = (48, 128)  # hauteur et azimut, en degrés


def matiere(nom):
    if nom in bpy.data.materials: return bpy.data.materials[nom]
    m = bpy.data.materials.new(nom); n, l = m.node_tree.nodes, m.node_tree.links; b = next(x for x in n if x.type == 'BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value = .85; b.inputs['Specular IOR Level'].default_value = .2; f = f'{TEXTURES}/{nom}.png'; m.use_backface_culling = nom not in ('Feuilles', 'Voile')
    c = n.new('ShaderNodeVertexColor'); c.layer_name = 'Teinte'; mel = n.new('ShaderNodeMix'); mel.data_type = 'RGBA'; mel.blend_type = 'MULTIPLY'; mel.inputs[0].default_value = 1; s = [x for x in mel.inputs if x.type == 'RGBA']; l.new(c.outputs[0], s[1])
    if os.path.exists(f):
        t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f, check_existing=True); l.new(t.outputs[0], s[0])
        if t.image.depth == 32: l.new(t.outputs[1], b.inputs['Alpha'])
    else: s[0].default_value = (1, 1, 1, 1)
    l.new(next(x for x in mel.outputs if x.type == 'RGBA'), b.inputs['Base Color'])
    if nom in ('Nuage', 'Lave'): l.new(next(x for x in mel.outputs if x.type == 'RGBA'), b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .55 if nom == 'Nuage' else 1.6
    return m


def maille(nom, mat, P, N, U, C, T):
    me = bpy.data.meshes.new(nom); B = np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1); k = len(T); me.vertices.add(len(B)); me.vertices.foreach_set('co', B.astype(np.float32).ravel()); me.loops.add(3 * k); me.loops.foreach_set('vertex_index', T.astype(np.int32).ravel()); me.polygons.add(k); me.polygons.foreach_set('loop_start', np.arange(0, 3 * k, 3, dtype=np.int32)); me.update(calc_edges=True)
    uv = me.uv_layers.new(name='UV'); V = U[T.ravel()].copy(); V[:, 1] = 1 - V[:, 1]; uv.data.foreach_set('uv', V.astype(np.float32).ravel()); c = me.color_attributes.new('Teinte', 'BYTE_COLOR', 'POINT'); c.data.foreach_set('color_srgb', np.c_[np.clip(C, 0, 1), np.ones(len(C))].astype(np.float32).ravel())
    me.normals_split_custom_set_from_vertices(np.stack([N[:, 0], -N[:, 2], N[:, 1]], 1).tolist()); me.materials.append(matiere(mat)); return me


def poser(modeles, places=None):
    """modeles : {nom: {matière: tableaux}} ; places : [(nom, position, angle, échelle)] (par défaut : chacun à l'origine)."""
    M = {n: [maille(f'{n}__{k}', k, *a) for k, a in d.items()] for n, d in modeles.items()}
    for nom, o, a, e in places or [(n, (0, 0, 0), 0, 1) for n in modeles]:
        for me in M[nom]: ob = bpy.data.objects.new(me.name, me); bpy.context.collection.objects.link(ob); ob.matrix_world = Matrix.Translation((o[0], -o[2], o[1])) @ Matrix.Rotation(radians(a), 4, 'Z') @ Matrix.Scale(e, 4)


def scene(L=1280, H=720, ech=24, ciel=(.36, .62, .95), force=1.0):
    sc = bpy.context.scene
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = ech; sc.render.resolution_x, sc.render.resolution_y = L, H; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 88
    w = bpy.data.worlds.new('Ciel'); sc.world = w; f = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); f.inputs[0].default_value = (*ciel, 1); f.inputs[1].default_value = .62 * force
    s = bpy.data.lights.new('Soleil', 'SUN'); s.energy = 3.1 * force; s.color = (1, .93, .80); s.angle = radians(1); ob = bpy.data.objects.new('Soleil', s); sc.collection.objects.link(ob); h, a = map(radians, SOLEIL); d = Vector((cos(h) * sin(a), cos(h) * cos(a), sin(h))); ob.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); s.use_shadow = True
    for q, v in (('shadow_maximum_resolution', .02), ('shadow_filter_radius', 1.)):
        if hasattr(s, q): setattr(s, q, v)
    c = bpy.data.objects.new('Oeil', bpy.data.cameras.new('Oeil')); sc.collection.objects.link(c); sc.camera = c; c.data.clip_end = 3000; return sc


def photo(fichier, de, vers, champ=70, ortho=None):
    """de, vers : points du jeu ; champ vertical comme dans Roblox."""
    sc, c = bpy.context.scene, bpy.context.scene.camera; b = lambda p: Vector((p[0], -p[2], p[1])); d = b(vers) - b(de); c.location = b(de); c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); c.data.sensor_fit = 'VERTICAL'
    if ortho: c.data.type = 'ORTHO'; c.data.ortho_scale = ortho
    else: c.data.type = 'PERSP'; c.data.angle = radians(champ)
    sc.render.filepath = fichier; bpy.ops.render.render(write_still=True); print('PHOTO', fichier, flush=True)
