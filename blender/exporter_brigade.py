"""Étape 4 : tout ce que le jeu utilise.   lancer.py -- exporter_brigade.py <dossier masques> <sortie> <mode> [Nom ...]
   donnees  -> jeu/partage/Donnees : un module Luau d'animations par arme, Modeles.luau (places, tailles, mains) et Reglages.luau (cadences,
               durées et moments clés des gestes) ; jeu/tests/Temoins.luau : poses calculées ici, que les tests du jeu doivent retrouver
   atelier  -> <dossier>/<Arme>.mesh : maillages bruts, que atelier_brigade.py range ensuite dans jeu/atelier (les mains n'en ont pas besoin)
   glb N    -> <sortie>/Brigade_<N>.glb : armes en style Classique + mains, à importer dans Roblox Studio (packs 1 à 3)
   styles   -> <sortie>/Brigade_Styles.glb : petits cubes qui portent les textures OrRoyal et la tenue des Rouges
   blend    -> <sortie>/blend/<Arme>.blend : modèle, mains et gestes à la suite sur la ligne de temps (repères = noms des clips)
   qualite  -> contrôle final des maillages avec leur dépliage"""
import sys, os, json, struct
import numpy as np
from vue_brigade import *; import gestes_armes, gestes, brigade_mains, squelette
from apercu_gestes import clips_de

dossier, sortie, mode, *noms = sys.argv[1:]
JEU = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'jeu', 'partage', 'Donnees')
PACKS = {'1': 'Plombier Cadence Camembert Tempete GrosseMarthe ScieSauteuse Mitrailleuse Sirop PiqureDeRappel Grigri Etincelle', '2': 'Babouchka LongueVue PointFinal GrandFroid PereFouettard Paratonnerre GrandCerf CourantDAir EtoilesDAcier QuatreHeures',
         '3': 'Barbecue Notaire Facteur GrosMot Burette Balai PainDEpices ChaudLesMarrons PapierCadeau DouzeCoups Mains'}
AVIS = '-- Généré par blender/exporter_brigade.py : ne pas modifier à la main (changer les scripts Blender puis relancer l\'export).\n'
CADENCES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cadences.json')))
infos = lambda nom: json.load(open(f'{dossier}/{nom}.json'))['pieces']


def nombre(x, n=4): s = f'{x:.{n}f}'.rstrip('0').rstrip('.'); return '0' if s in ('-0', '') else s
def vec(v, n=4): return f'Vector3.new({", ".join(nombre(x, n) for x in v)})'
def axes(v): return (v[0], v[2], -v[1])  # Blender -> Roblox
def cadre(m): v = gestes.vers_roblox(m); return f'CFrame.new({", ".join(nombre(x, 5) for x in v)})'


def module_animations(nom, l, pieces):
    t = ['--!nocheck\n', AVIS, '-- pistes : { image, x, y, z, qx, qy, qz, qw } à la suite, 60 images par seconde ; les mains ajoutent doigts, index, pouce et avant-bras (x, y).\nreturn {\n']
    for k, c in l.items():
        e = gestes.exporter(c, pieces); t.append(f'\t{k} = {{\n\t\timages = {e["images"]},\n\t\tboucle = {str(e["boucle"]).lower()},\n\t\tpistes = {{\n')
        for p, cles in e['pistes'].items(): t.append(f'\t\t\t{p} = {{ ' + ', '.join(', '.join([str(q[0])] + [nombre(x, 4) for x in q[1:]]) for q in cles) + ' },\n')
        t.append('\t\t},\n\t\tvisible = {\n' + ''.join(f'\t\t\t{p} = {{ ' + ', '.join(f'{{ {i}, {str(bool(o)).lower()} }}' for i, o in v) + ' },\n' for p, v in e['visible'].items()) + '\t\t},\n')
        t.append('\t\tmarques = { ' + ', '.join(f'{{ {i}, "{m}" }}' for i, m in e['marques']) + (' ' if e['marques'] else '') + '},\n\t},\n')
    return ''.join(t) + '}\n'


def reglages(nom, l):
    """Ce que les règles du jeu ont besoin de savoir des gestes : cadence, chargeur, durées et moments clés."""
    cadence, chargeur = CADENCES[nom]; m = {k: {b: t for t, b in c.marques} for k, c in l.items() if c.marques}
    return (f'\t{nom} = {{\n\t\tcadence = {cadence},\n\t\tchargeur = {chargeur},\n\t\tdurees = {{ ' + ', '.join(f'{k} = {nombre(c.duree)}' for k, c in l.items()) + ' },\n\t\tmarques = {\n'
            + ''.join(f'\t\t\t{k} = {{ ' + ', '.join(f'{b} = {nombre(round(t * 60) / 60)}' for b, t in v.items()) + ' },\n' for k, v in m.items()) + '\t\t},\n\t},\n')


def temoins(nom, l, pieces):
    """Quelques poses exactes, prises sur une image entière au milieu de deux gestes."""
    r = []
    for k in ('Recharge' if 'Recharge' in l else 'RechargeBalle' if 'RechargeBalle' in l else 'Tir', 'Melee'):
        c = l[k]; c.pret(); i = round(c.duree * 60 * .43); t = i / 60; e = gestes.exporter(c, pieces)['pistes']; B = np.linalg.inv(np.array(c.base, float))
        for p in e:
            v = gestes.vers_roblox(B @ c.monde(t) if p == 'Arme' else c.place_main(p[4], t) if p[:4] == 'Main' else c.place(p, t)); v = [*v, *c.doigts(p[4], t), *c.bras(p[4], t)] if p[:4] == 'Main' else v; r.append(f'\t\t{{ "{nom}", "{k}", {i}, "{p}", {", ".join(nombre(x, 5) for x in v)} }},\n')
    return r


def temoins_mains():
    """Déplacement exact de chaque os pour quelques formes de main."""
    r = []
    for forme in ((1, 1, 1, 0, 0), (0, 0, 0, .5, -.3), (.6, .85, .3, -.35, .6), (1.1, -.1, .9, .2, .75)):
        for cote in (1, -1):
            A = gestes.articuler(forme[:3], cote, gestes.bras_de(forme[3:])); R = squelette.repos(cote)
            for k in squelette.OS: v = gestes.vers_roblox(np.linalg.inv(R[k]) @ A[k] @ gestes.tr(pivot(k) * (cote, 1, 1))); r.append(f'\t\t{{ {cote}, {{ {", ".join(map(nombre, forme))} }}, "{k}", {", ".join(nombre(x, 5) for x in v)} }},\n')
    return r


def pivot(k): return np.array(squelette.POIGNET if k == 'Bras' else squelette.ARTICULATIONS[k][0], float)


def mains():
    """Ce qu'il faut au jeu pour plier les mains : taille, puis chaque os (place dans la main modelée, parent, charnière)."""
    p = infos('Mains'); r = ['}\n\n-- Mains : une seule peau pliée par des os. pivot, axe et ouvert (degrés, main grande ouverte) valent pour la droite, la gauche est son miroir ;\n-- commande : 1 doigts, 2 index, 3 pouce ; reposD et reposG : place de l\'os dans la main telle qu\'elle est modelée.\nModeles.Mains = {\n']
    for c in 'DG': v = p['Main' + c]; r.append(f'\t{c} = {{ centre = {vec(axes(v["centre"]))}, taille = {vec([v["taille"][0], v["taille"][2], v["taille"][1]])} }},\n')
    r.append('\tos = {\n'); R = {c: squelette.repos(s) for c, s in (('D', 1), ('G', -1))}
    for k in squelette.OS:
        a = squelette.ARTICULATIONS.get(k); r.append(f'\t\t{{\n\t\t\tnom = "{k}",\n\t\t\treposD = {cadre(R["D"][k])},\n\t\t\treposG = {cadre(R["G"][k])},\n\t\t\tpivot = {vec(axes(pivot(k)))},\n')
        if a and a[3]: r.append(f'\t\t\tparent = {squelette.OS.index(a[3]) + 1},\n\t\t\tcommande = {squelette.COMMANDES[a[4]] + 1},\n\t\t\taxe = {vec(axes(a[1]), 5)},\n\t\t\touvert = {nombre(a[2], 3)},\n')
        r.append('\t\t},\n')
    return r + ['\t},\n}\n\nreturn Modeles\n']


def donnees():
    os.makedirs(JEU + '/Animations', exist_ok=True); m = ['--!strict\n', AVIS, '-- Repère d\'une arme : origine au centre de la poignée, -Z vers la bouche, Y vers le haut. 1 unité = 1 stud.\n\nlocal Modeles = {}\n\nModeles.Armes = {\n']
    g, w = ['--!strict\n', AVIS, '-- Durées et moments clés en secondes ; cadence en tirs par minute (source : blender/cadences.json).\nreturn {\n'], ['--!nocheck\n', AVIS, '-- Poses de contrôle. gestes : { arme, geste, image, piste, x, y, z, qx, qy, qz, qw [, doigts, index, pouce, avant-bras x, y] }\nreturn {\n\tgestes = {\n']
    for nom in FICHES:
        f, p, l = FICHES[nom], infos(nom), clips_de(dossier, nom); g.append(reglages(nom, l)); w += temoins(nom, l, list(p)); s = module_animations(nom, l, list(p)); open(f'{JEU}/Animations/{nom}.luau', 'w', encoding='utf8', newline='\n').write(s); c = l['Repos']
        m.append(f'\t{nom} = {{\n\t\tpieces = {{\n' + ''.join(f'\t\t\t{k} = {{ centre = {vec(axes(v["centre"]))}, taille = {vec([v["taille"][0], v["taille"][2], v["taille"][1]])} }},\n' for k, v in p.items()) + '\t\t},\n')
        m.append(f'\t\tcachees = {{ {", ".join(chr(34) + x + chr(34) for x in f.get("cachees", ()))} }},\n'.replace('{  }', '{}') + f'\t\tbase = {cadre(gestes.OEIL @ c.base)},\n\t\tviseur = {nombre(f["viseur"])},\n\t\tbouche = {vec(axes(f["bouche"]))},\n')
        m.append((f'\t\toculaire = {{ retrait = {nombre(-f["optique"][0])}, rayon = {nombre(f["optique"][3] * 1.5)} }},\n' if f.get('optique') else '') + (f'\t\tsansVisee = true,\n' if f.get('sansVisee') else '') + '\t},\n')
        print('DONNEES', nom, round(len(s) / 1000), 'Ko', flush=True)
    m += mains(); open(f'{JEU}/Modeles.luau', 'w', encoding='utf8', newline='\n').write(''.join(m)); w += ['\t},\n\t-- { côté, forme, os, x, y, z, qx, qy, qz, qw } : ce que Bone.Transform doit valoir\n\tmains = {\n', *temoins_mains(), '\t},\n']
    for f, x in ((f'{JEU}/Reglages.luau', g), (f'{JEU}/../../tests/Temoins.luau', w)): os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'w', encoding='utf8', newline='\n').write(''.join(x) + '}\n')
    print('DONNEES Modeles, Reglages, Temoins', len(w) - 3)


def ouvrir(nom, style):
    """Pièces finales d'une arme : bons noms, bonne matière. Pour les mains : MainD, MainG et leurs os."""
    r = charger(dossier, nom, style)
    for k, o in r.items(): o.name = o.data.name = k if nom == 'Mains' else f'{nom}__{k}'
    return r


def racines(r): return [o for o in r.values() if o.parent not in r.values()]


def maillage(o):
    """Points, normales, coordonnées d'image et triangles, dans les axes de Roblox, autour du centre de la pièce."""
    me = o.data; me.calc_loop_triangles(); n = len(me.loops); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); vi = np.empty(n, np.int32); me.loops.foreach_get('vertex_index', vi)
    no = np.empty(n * 3, np.float32); me.corner_normals.foreach_get('vector', no); no = no.reshape(-1, 3); uv = np.empty(n * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); tri = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('loops', tri)
    c = (co.min(0) + co.max(0)) / 2; P = (co[vi] - c)[:, [0, 2, 1]] * [1, 1, -1]; N = no[:, [0, 2, 1]] * [1, 1, -1]; U = np.stack([uv[:, 0], 1 - uv[:, 1]], 1)
    cle = np.round(np.concatenate([P * 2000, N * 100, U * 8000], 1)).astype(np.int32); _, premier, inverse = np.unique(cle, axis=0, return_index=True, return_inverse=True)
    return P[premier].astype('<f4'), N[premier].astype('<f4'), U[premier].astype('<f4'), inverse.reshape(-1)[tri].astype('<u4')


def atelier_binaire(nom):
    vider(); r = ouvrir(nom, 'Classique'); b = [struct.pack('<4sI', b'BRIG', len(r))]
    for k, o in r.items():
        P, N, U, T = maillage(o); q = o.name.encode(); b += [struct.pack('<H', len(q)), q, struct.pack('<II', len(P), len(T) // 3), P.tobytes(), N.tobytes(), U.tobytes(), T.tobytes()]
    open(f'{dossier}/{nom}.mesh', 'wb').write(b''.join(b)); print('ATELIER', nom, round(sum(map(len, b)) / 1000), 'Ko', flush=True)


def exporter_glb(chemin):
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=chemin, export_format='GLB', use_selection=True, export_image_format='AUTO', export_animations=False, export_rest_position_armature=True, export_yup=True); print('GLB', os.path.basename(chemin), round(os.path.getsize(chemin) / 1e6, 1), 'Mo', len(bpy.data.meshes), 'maillages', flush=True)


def repere(x0=0):
    """Trois cubes témoins : le jeu y lit l'échelle et l'orientation, quels que soient les réglages d'import."""
    for nom, p in (('Repere_O', (0, 0, 0)), ('Repere_A', (0, 10, 0)), ('Repere_H', (0, 0, 10))): o = cube(nom, .2); o.location = Vector(p) + Vector((x0, 0, 0))


def cube(nom, t):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=t, calc_uvs=True); me = bpy.data.meshes.new(nom); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o); return o


def glb(n):
    vider(); repere()
    for i, nom in enumerate(PACKS[n].split()):
        for o in racines(ouvrir(nom, 'Bleus' if nom == 'Mains' else 'Classique')): o.location.x += 8 * (i + 1)
    exporter_glb(f'{sortie}/Brigade_{n}.glb')


def styles():
    vider(); repere()
    for i, (nom, st) in enumerate([(n, 'OrRoyal') for n in FICHES] + [('Mains', 'Rouges')]): o = cube(f'Style_{st}__{nom}', 1); o.location = (2 * (i + 1), 0, 0); o.data.materials.append(materiau(dossier, nom, st))
    exporter_glb(f'{sortie}/Brigade_Styles.glb')


def blend(nom):
    """Fichier Blender modifiable : les gestes se suivent sur la ligne de temps, un repère marque chaque clip."""
    os.makedirs(sortie + '/blend', exist_ok=True); vider(); studio_clair((.30, .55, .85)); r = ouvrir(nom, 'Classique'); m = charger(dossier, 'Mains', 'Bleus'); sc = eevee(1280, 720); sc.render.fps = 60; l = clips_de(dossier, nom)
    racine = bpy.data.objects.new('Arme', None); sc.collection.objects.link(racine); os_ = {c: m['Os' + c] for c in 'DG'}
    for o in [*r.values(), *os_.values()]: o.parent = racine; o.matrix_parent_inverse.identity()
    for o in [racine, *r.values(), *os_.values()]: o.rotation_mode = 'QUATERNION'
    t0 = 1

    def poser(o, M_, image, prec):
        p, q, _ = M_.decompose()
        if o in prec and prec[o].dot(q) < 0: q.negate()
        prec[o] = q.copy(); o.location, o.rotation_quaternion = p, q; o.keyframe_insert('location', frame=image); o.keyframe_insert('rotation_quaternion', frame=image)
    for k in ['Sortie', 'Repos', 'Course', 'Tir', 'Recharge', 'RechargeDebut', 'RechargeBalle', 'RechargeFin', 'Melee', 'Rangement']:
        if k not in l: continue
        c = l[k]; sc.timeline_markers.new(k, frame=t0); prec = {}; n = round(c.duree * 60)
        for i in sorted({*range(0, n + 1, 3), n}):
            t = i / 60; poser(racine, Matrix(c.ecran(t).tolist()), t0 + i, prec)
            for p, o in r.items():
                poser(o, Matrix(c.place(p, t).tolist()), t0 + i, prec); o.hide_render = o.hide_viewport = not c.visible(p, t); o.keyframe_insert('hide_render', frame=t0 + i); o.keyframe_insert('hide_viewport', frame=t0 + i)
            for q, o in os_.items():
                poser(o, Matrix(c.place_main(q, t).tolist()), t0 + i, prec)
                for a, M_ in brigade_mains.plier(o, gestes.articuler(c.doigts(q, t), 1 if q == 'D' else -1, gestes.bras_de(c.bras(q, t)))).items():
                    if a != 'Paume': poser(o.pose.bones[a], M_, t0 + i, prec)
        t0 += n + 12
    sc.frame_start, sc.frame_end = 1, t0 - 12; cam = apercu.camera((0, 0, 0), (0, 1, 0)); cam.name = 'Yeux du joueur'; cam.data.sensor_fit = 'VERTICAL'; cam.data.angle = radians(70); cam.data.clip_start = .02; sc.camera = cam
    apercu.lampe((-3, -1, 6), (1, 3, -1), 420, 4, (1, .95, .88)); apercu.lampe((5, 7, 3), (1, 3, -1), 260, 4, (.7, .85, 1)); sc.frame_set(1); bpy.ops.file.pack_all()
    f = os.path.abspath(f'{sortie}/blend/{nom}.blend'); bpy.ops.wm.save_as_mainfile(filepath=f, compress=True); print('BLEND', nom, t0 - 12, 'images', round(os.path.getsize(f) / 1e6, 1), 'Mo', flush=True)


def qualite(l):
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'qualite')); import qa_check
    for nom in l:
        vider(); r = ouvrir(nom, 'Bleus' if nom == 'Mains' else 'Classique'); cachees = FICHES.get(nom, {}).get('cachees', ())
        groupes = [[r['MainD']], [r['MainG']]] if nom == 'Mains' else [[o for k, o in r.items() if k not in cachees]] + [[r[k]] for k in cachees]
        for g in groupes:
            q = qa_check.run(objects=[o.name for o in g], profile='roblox', uv=True); n = sum(len(o.data.polygons) for o in g)
            print('QUALITE', nom, 'OK' if q['pass'] else 'ERREURS', n, 'triangles', '| ' + ' ; '.join(str(e)[:150] for e in q['errors']) if q['errors'] else '', '| avis : ' + ' ; '.join(str(w)[:110] for w in q['warnings'] if 'lowest' not in w and 'back-to-back' not in w), flush=True)


if mode == 'donnees': donnees()
elif mode == 'glb': [glb(n) for n in noms]
elif mode == 'styles': styles()
else:
    for nom in noms or [*FICHES, 'Mains']:
        if mode == 'atelier' and nom != 'Mains': atelier_binaire(nom)
        elif mode == 'blend' and nom != 'Mains': blend(nom)
        elif mode == 'qualite': qualite([nom])
