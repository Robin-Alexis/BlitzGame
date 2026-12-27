"""Étape 3 : un fichier 3D par style, prêt à importer dans Roblox.  python assembler.py <dossier> <sortie> <style> <pack>"""
import sys, os, bpy
PACKS = {'1': ['Cloueuse', 'Agrafeuse', 'Boulonneur', 'Betonniere', 'Theodolite', 'Medaillon', 'Rivet', 'GantDroit', 'GantGauche'],
         '2': ['Gobelune', 'Poulpeur', 'Scaphandre', 'Tonnerre', 'Prisme', 'Musette', 'Fanfare', 'GobeMouche', 'Lanterne', 'Grimoire', 'Eclipse', 'Flibuste']}


def charger(dossier, nom, style):
    """Importe une arme et lui met les textures du style demandé."""
    avant = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{dossier}/{nom}.glb')
    r = []
    for o in set(bpy.data.objects) - avant:
        cle = o.name.split('.')[0]; f = f'{dossier}/{cle}_{style}'
        if not os.path.exists(f + '_c.jpg'): bpy.data.objects.remove(o); continue
        m = bpy.data.materials.new(cle); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links
        b = next(x for x in n if x.type == 'BSDF_PRINCIPLED')
        c = n.new('ShaderNodeTexImage'); c.image = bpy.data.images.load(f + '_c.jpg'); l.new(c.outputs[0], b.inputs['Base Color'])
        t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f + '_m.jpg'); t.image.colorspace_settings.name = 'Non-Color'
        q = n.new('ShaderNodeSeparateColor'); l.new(t.outputs[0], q.inputs[0]); l.new(q.outputs[1], b.inputs['Roughness']); l.new(q.outputs[2], b.inputs['Metallic'])
        o.data.materials.clear(); o.data.materials.append(m); o.rotation_mode = 'XYZ'; o.data.name = cle; r.append(o)
    return r


if __name__ == '__main__':
    dossier, sortie, style, pack = sys.argv[1:5]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for i, nom in enumerate(PACKS[pack]):
        for o in charger(dossier, nom, style): o.location.x += (i + 1) * 6
    # trois repères : le script Roblox s'en sert pour retrouver l'échelle et l'orientation, quel que soit l'import
    for nom, p in (('Repere_O', (0, 0, 0)), ('Repere_A', (0, 10, 0)), ('Repere_H', (0, 0, 10))):
        bpy.ops.mesh.primitive_cube_add(size=.2, location=p); o = bpy.context.object; o.name = o.data.name = nom
    f = f'{sortie}/ArmesHD_{style}_{pack}.glb'
    bpy.ops.export_scene.gltf(filepath=f, export_format='GLB', export_image_format='AUTO')
    print('ASSEMBLE', style, pack, len(bpy.data.objects), 'objets', round(os.path.getsize(f) / 1e6, 1), 'Mo')
