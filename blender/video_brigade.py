"""Film des gestes, vu par le joueur : sortie, tirs, recharge, course, coup de crosse, rangement.
   1) lancer.py -- video_brigade.py images <dossier masques> <dossier images> Nom ...   (dans Blender)
   2) python video_brigade.py film <dossier images> <sortie.mp4> Nom ...                (python système, avec ffmpeg)"""
import sys, os, json, glob

IPS = 30
TITRES = {'Plombier': ('Plombier', 'Soldat'), 'Cadence': ('Cadence', 'Soldat'), 'Camembert': ('Camembert', 'Soldat'), 'Tempete': ('Tempête', 'Soldat'), 'GrosseMarthe': ('Grosse Marthe', 'Mitrailleur'),
          'ScieSauteuse': ('Scie Sauteuse', 'Mitrailleur'), 'Sirop': ('Sirop', 'Médecin'), 'PiqureDeRappel': ('Piqûre de Rappel', 'Médecin'), 'Grigri': ('Grigri', 'Médecin'), 'Babouchka': ('Babouchka', 'Sniper'), 'LongueVue': ('Longue-Vue', 'Sniper'),
          'PointFinal': ('Point Final', 'Sniper'), 'Paratonnerre': ('Paratonnerre', 'Sniper'), 'PereFouettard': ('Père Fouettard', 'Hiver, sniper'),
          'CourantDAir': ("Courant d'Air", 'Furtif'), 'EtoilesDAcier': ("Étoiles d'Acier", 'Furtif'), 'QuatreHeures': ('Quatre-Heures', 'Démolisseur'), 'Barbecue': ('Barbecue', 'Démolisseur'), 'Etincelle': ('Étincelle', 'Ingénieur'),
          'Notaire': ('Notaire', 'Soldat, second'), 'Facteur': ('Facteur', 'Soldat et Sniper, second'), 'GrosMot': ('Gros Mot', 'Mitrailleur, second'), 'Burette': ('Burette', 'Furtif, second'), 'Balai': ('Balai', 'Furtif, second'),
          'GrandFroid': ('Grand Froid', 'Hiver, sniper'), 'PainDEpices': ("Pain d'Épices", 'Hiver, toutes classes'), 'GrandCerf': ('Grand Cerf', 'Hiver, sniper'), 'ChaudLesMarrons': ('Chaud les Marrons', 'Hiver, mitrailleur'),
          'PapierCadeau': ('Papier Cadeau', 'Noël, soldat'), 'DouzeCoups': ('Les Douze Coups', 'Nouvel An, toutes classes')}
SANS_FLASH = {'CourantDAir', 'EtoilesDAcier', 'GrandCerf', 'DouzeCoups', 'Sirop'}  # rien ne brûle dans ces armes


def montage(l, cadence, chargeur):
    """Suite de (clip, début dans le clip, durée) qui montre tous les gestes d'une arme."""
    pas = 60 / cadence; tir = l['Tir'].duree; n = 1 if tir > 1.4 or chargeur == 1 else (2 if pas > .45 else 7); s = [('Sortie', 0, l['Sortie'].duree), ('Repos', 0, .45)]
    s += [('Tir', 0, min(pas, tir) if i < n - 1 else tir) for i in range(n)] + [('Repos', 0, .2)]
    if 'Recharge' in l: s.append(('Recharge', 0, l['Recharge'].duree))
    elif 'RechargeDebut' in l: s += [('RechargeDebut', 0, l['RechargeDebut'].duree)] + [('RechargeBalle', 0, l['RechargeBalle'].duree)] * 2 + [('RechargeFin', 0, l['RechargeFin'].duree)]
    return s + [('Repos', 0, .15), ('Course', 0, l['Course'].duree * 1.5), ('Melee', 0, l['Melee'].duree), ('Repos', 0, .15), ('Rangement', 0, l['Rangement'].duree)]


def images(dossier, sortie, noms):
    import random
    from apercu_gestes import clips_de, installer, placer, FICHES, bpy, radians
    import bmesh
    from mathutils import Matrix, Vector
    cadences = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cadences.json')))
    for nom in noms:
        l = clips_de(dossier, nom); sc, r, m = installer(dossier, nom, L=960, H=540, ech=10); f = FICHES[nom]; suite = montage(l, *cadences[nom]); os.makedirs(f'{sortie}/{nom}', exist_ok=True)
        sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92; random.seed(nom)
        # éclair au bout du canon : étoile lumineuse, deux images par tir
        bm = bmesh.new(); c = bm.verts.new((0, 0, 0)); v = [bm.verts.new(Vector((0, 0, .5 if i % 2 == 0 else .16)) @ Matrix.Rotation(i * 3.14159 / 6, 3, 'Y')) for i in range(12)]
        for i in range(12): bm.faces.new((c, v[i], v[(i + 1) % 12]))
        me = bpy.data.meshes.new('eclair'); bm.to_mesh(me); bm.free(); eclair = bpy.data.objects.new('eclair', me); sc.collection.objects.link(eclair); mat = bpy.data.materials.new('eclair'); n, k = mat.node_tree.nodes, mat.node_tree.links
        b = next(x for x in n if x.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (1, .7, .2, 1); b.inputs['Emission Color'].default_value = (1, .62, .16, 1); b.inputs['Emission Strength'].default_value = 9; me.materials.append(mat)
        lum = bpy.data.objects.new('lueur', bpy.data.lights.new('lueur', 'POINT')); lum.data.energy = 90; lum.data.color = (1, .7, .3); sc.collection.objects.link(lum)
        t0, i, total = 0., 0, sum(d for _, _, d in suite)
        for quoi, debut, d in suite:
            c = l[quoi]
            while i / IPS < t0 + d - 1e-6:
                t = debut + i / IPS - t0; t = t % c.duree if c.boucle else min(t, c.duree); placer(c, t, r, m)
                feu = quoi == 'Tir' and nom not in SANS_FLASH and t < 2 / IPS; eclair.hide_render = lum.hide_render = not feu
                if feu: M = Matrix(c.ecran(t).tolist()) @ Matrix.Translation(f['bouche']); eclair.matrix_world = M @ Matrix.Rotation(random.random() * 6, 4, 'Y') @ Matrix.Scale(random.uniform(.8, 1.25), 4); lum.matrix_world = M
                sc.render.filepath = f'{sortie}/{nom}/{i:04d}.jpg'; bpy.ops.render.render(write_still=True); i += 1
            t0 += d
        json.dump([(q, d) for q, _, d in suite], open(f'{sortie}/{nom}/suite.json', 'w')); print('FILM', nom, i, 'images', round(total, 1), 's', flush=True)


def film(dossier, sortie, noms):
    import subprocess, numpy as np
    from PIL import Image, ImageDraw, ImageFont
    police = lambda t, gras=True: ImageFont.truetype('C:/Windows/Fonts/' + ('arialbd.ttf' if gras else 'arial.ttf'), t); GESTES = {'Sortie': 'Sortie', 'Repos': 'Repos', 'Tir': 'Tir', 'Recharge': 'Recharge', 'RechargeDebut': 'Recharge', 'RechargeBalle': 'Recharge', 'RechargeFin': 'Recharge', 'Course': 'Course', 'Melee': 'Coup de crosse', 'Rangement': 'Rangement'}
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '960x540', '-r', str(IPS), '-i', '-', '-c:v', 'libx264', '-crf', '21', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', sortie], stdin=subprocess.PIPE)
    for n, nom in enumerate(noms):
        titre, classe = TITRES[nom]; suite = json.load(open(f'{dossier}/{nom}/suite.json')); fins = np.cumsum([d for _, d in suite]); plaque = Image.new('RGBA', (960, 540), (0, 0, 0, 0)); d = ImageDraw.Draw(plaque); w = max(d.textlength(titre, police(30)), d.textlength(classe, police(18, False)))
        d.rounded_rectangle((20, 446, 20 + w + 36, 520), 12, fill=(20, 28, 44, 190)); d.text((38, 454), titre, font=police(30), fill='white'); d.text((38, 490), classe, font=police(18, False), fill=(255, 214, 120)); d.text((940, 20), f'{n + 1} / {len(noms)}', font=police(18), fill='white', anchor='ra')
        for i, x in enumerate(sorted(glob.glob(f'{dossier}/{nom}/*.jpg'))):
            im = Image.open(x).convert('RGBA'); im.alpha_composite(plaque); q = GESTES[suite[min(int(np.searchsorted(fins, i / IPS, 'right')), len(suite) - 1)][0]]; ImageDraw.Draw(im).text((22, 18), q, font=police(20), fill='white'); p.stdin.write(im.convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('FILM', sortie, round(os.path.getsize(sortie) / 1e6, 1), 'Mo')


if __name__ == '__main__':
    quoi, a, b, *noms = sys.argv[1:]; (images if quoi == 'images' else film)(a, b, noms or list(TITRES))
