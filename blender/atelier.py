"""Boîte à outils de modélisation. Repère : x = droite, y = vers l'avant, z = vers le haut (1 unité = 1 stud)."""
import bpy, bmesh, math
from mathutils import Vector, Matrix

PIECES = []  # pièces de l'arme en cours
MATS = {}
MAX_TRIS = 13000
PIECE = 'Corps'  # pièce mobile en cours de dessin (voir brigade_base.piece)


def vider():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    PIECES.clear(); MATS.clear()


# ------------------------------------------------------------------ matières
def rvb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)


def matiere(genre, couleur, lumiere=0):
    """genre : peinture / metal / caoutchouc / bois / cuir / lueur. L'usure des arêtes et la crasse des creux sont calculées."""
    cle = (genre, couleur, lumiere)
    if cle in MATS:
        return MATS[cle]
    m = bpy.data.materials.new(f"{genre}_{couleur}")
    if genre in ('pois', 'rayure', 'neige', 'tissu', 'vichy', 'ecossais', 'tricot', 'maille', 'gaufrette', 'pain', 'epices', 'kraft', 'etoiles', 'journal', 'pelage', 'email', 'glace', 'liste'): genre, couleur = 'peinture', couleur[:6]
    if genre == 'or': genre = 'metal'
    if genre == 'verre': genre = 'cristal'
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    def N(t, **k):
        x = n.new(t)
        for a, v in k.items(): setattr(x, a, v)
        return x
    def calc(op, a, b=None, clamp=True):
        x = N('ShaderNodeMath', operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): x.inputs[i].default_value = v
            else: l.new(v, x.inputs[i])
        return x.outputs[0]
    def melange(f, a, b, mode='MIX'):
        x = N('ShaderNodeMix', data_type='RGBA', blend_type=mode)
        for i, v in ((0, f), (6, a), (7, b)):
            if isinstance(v, (int, float, tuple)): x.inputs[i].default_value = v
            else: l.new(v, x.inputs[i])
        return x.outputs[2]
    def plage(v, a, b, c=0., d=1.):
        x = N('ShaderNodeMapRange'); l.new(v, x.inputs[0])
        for i, q in zip((1, 2, 3, 4), (a, b, c, d)): x.inputs[i].default_value = q
        return x.outputs[0]
    def bruit(echelle, detail=4, etire=(1, 1, 1)):
        co = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = etire
        l.new(co.outputs['Object'], mp.inputs[0])
        x = N('ShaderNodeTexNoise'); x.inputs['Scale'].default_value = echelle; x.inputs['Detail'].default_value = detail
        l.new(mp.outputs[0], x.inputs['Vector'])
        return x.outputs[0]

    geo = N('ShaderNodeNewGeometry')
    # arêtes : la normale « arrondie » s'écarte de la vraie normale
    bev = N('ShaderNodeBevel', samples=6); bev.inputs['Radius'].default_value = .035
    pt = N('ShaderNodeVectorMath', operation='DOT_PRODUCT')
    l.new(bev.outputs[0], pt.inputs[0]); l.new(geo.outputs['True Normal'], pt.inputs[1])
    arete = plage(pt.outputs['Value'], .985, .86)
    ao = N('ShaderNodeAmbientOcclusion', samples=12); ao.inputs['Distance'].default_value = .35
    creux = plage(ao.outputs['AO'], .25, .95)
    sep = N('ShaderNodeSeparateXYZ'); l.new(geo.outputs['Normal'], sep.inputs[0])
    dessus = plage(sep.outputs['Z'], -1, 1, .72, 1.12)

    base = rvb(couleur)
    clair = tuple(min(1, c * 1.5 + .05) for c in base[:3]) + (1,)
    sombre = tuple(c * .35 for c in base[:3]) + (1,)
    grand = bruit(2.2, 3)
    if genre == 'peinture':
        col = melange(plage(grand, .35, .7), tuple(c * .88 for c in base[:3]) + (1,), base)
        col = melange(calc('MULTIPLY', arete, .75), col, clair)
        eclat = calc('MULTIPLY', plage(arete, .35, .8), plage(bruit(9, 6), .53, .6))
        rayure = calc('MULTIPLY', plage(bruit(5, 8, (1, .12, 9)), .67, .71), .5)
        eclat = calc('MAXIMUM', eclat, rayure)
        col = melange(eclat, col, (.62, .62, .64, 1))
        met, rug = eclat, plage(bruit(14), .3, .7, .26, .42)
    elif genre == 'metal':
        brosse = bruit(6, 6, (6, .35, 6))
        col = melange(plage(brosse, .3, .7), tuple(c * .78 for c in base[:3]) + (1,), base)
        col = melange(calc('MULTIPLY', arete, .85), col, clair)
        met, rug = None, plage(brosse, .3, .7, .2, .4)
    elif genre == 'bois':
        veine = bruit(3, 8, (7, .7, 7))
        col = melange(plage(veine, .35, .65), sombre, base)
        col = melange(calc('MULTIPLY', arete, .5), col, clair)
        met, rug = 0., plage(veine, .3, .7, .38, .6)
    elif genre in ('caoutchouc', 'cuir'):
        grain = bruit(38 if genre == 'cuir' else 60, 3)
        col = melange(plage(grain, .3, .7, 0, .5), base, sombre)
        col = melange(calc('MULTIPLY', arete, .45), col, clair)
        met, rug = 0., plage(grain, .3, .7, .6, .82)
    else:  # lueur, cristal
        col = melange(plage(sep.outputs['Z'], -1, 1), base, clair)
        met, rug = 0., .15
    if genre not in ('lueur', 'cristal'):
        col = melange(calc('SUBTRACT', 1., creux), col, sombre)
        crasse = calc('MULTIPLY', calc('SUBTRACT', 1., creux), plage(grand, .4, .7))
        col = melange(calc('MULTIPLY', crasse, .6), col, (.03, .022, .015, 1))
        g = N('ShaderNodeCombineColor')
        for i in range(3): l.new(dessus, g.inputs[i])
        col = melange(1., col, g.outputs[0], 'MULTIPLY')
    bsdf = N('ShaderNodeBsdfPrincipled'); sortie = N('ShaderNodeOutputMaterial')
    l.new(col, bsdf.inputs['Base Color'])
    for nom, v in (('Metallic', 1. if genre == 'metal' else met), ('Roughness', rug)):
        if isinstance(v, (int, float)): bsdf.inputs[nom].default_value = v
        else: l.new(v, bsdf.inputs[nom])
    if lumiere:
        l.new(col, bsdf.inputs['Emission Color']); bsdf.inputs['Emission Strength'].default_value = lumiere
    l.new(bsdf.outputs[0], sortie.inputs[0])
    MATS[cle] = m
    return m


# ------------------------------------------------------------------ pièces
def _poser(me, mat, nom='p', rotor=False, lisse=35):
    o = bpy.data.objects.new(nom, me)
    bpy.context.scene.collection.objects.link(o)
    me.materials.clear(); me.materials.append(mat)
    o['piece'] = 'Rotor' if rotor else PIECE; o['lisse'] = lisse
    PIECES.append(o)
    return o


def _appliquer(o):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    o.modifiers.clear(); o.data = me
    return o


def biseau(o, larg, seg=2, angle=28):
    b = o.modifiers.new('b', 'BEVEL')
    b.width, b.segments, b.limit_method, b.angle_limit = larg, seg, 'ANGLE', math.radians(angle)
    b.use_clamp_overlap = True
    return _appliquer(o)


def profil(pts, larg, mat, x=0, chanfrein=.05, rond=.014, **k):
    """Silhouette vue de côté [(y, z), ...] épaissie en x, grands chanfreins puis arêtes adoucies."""
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new((x - larg / 2, y, z)) for y, z in pts])
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)], vec=(larg, 0, 0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('profil'); bm.to_mesh(me); bm.free()
    o = _poser(me, mat, **k)
    if chanfrein: biseau(o, chanfrein, 1)
    if rond: biseau(o, rond, 2, 20)
    return o


def boite(c, t, mat, rond=.03, rot=(0, 0, 0), seg=3, **k):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, verts=bm.verts, vec=t)
    me = bpy.data.meshes.new('boite'); bm.to_mesh(me); bm.free()
    o = _poser(me, mat, **k)
    if rond: biseau(o, min(rond, min(t) * .45), 1 if max(t) < .3 else min(seg, 2))
    o.data.transform(Matrix.Translation(c) @ Matrix.Rotation(math.radians(rot[2]), 4, 'Z') @ Matrix.Rotation(math.radians(rot[1]), 4, 'Y') @ Matrix.Rotation(math.radians(rot[0]), 4, 'X'))
    return o


AXES = {'Y': Matrix.Rotation(-math.pi / 2, 4, 'X'), 'X': Matrix.Rotation(math.pi / 2, 4, 'Y'), 'Z': Matrix.Identity(4)}


def tour(pts, mat, c=(0, 0, 0), axe='Y', n=28, tourne=0, rond=.008, **k):
    """Pièce tournée : [(avance, rayon), ...] autour d'un axe. n=6 donne un écrou."""
    bm = bmesh.new(); anneaux = []
    for a, r in pts:
        if r < 1e-4: anneaux.append([bm.verts.new((0, 0, a))])
        else: anneaux.append([bm.verts.new((r * math.cos(2 * math.pi * i / n + tourne), r * math.sin(2 * math.pi * i / n + tourne), a)) for i in range(n)])
    for A, B in zip(anneaux, anneaux[1:]):
        for i in range(n):
            j = (i + 1) % n
            if len(A) == 1 and len(B) == 1: continue
            if len(A) == 1: bm.faces.new((A[0], B[j], B[i]))
            elif len(B) == 1: bm.faces.new((A[i], A[j], B[0]))
            else: bm.faces.new((A[i], A[j], B[j], B[i]))
    for A in (anneaux[0], anneaux[-1]):
        if len(A) > 1: bm.faces.new(A)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('tour'); bm.to_mesh(me); bm.free()
    o = _poser(me, mat, **k)
    if rond: biseau(o, rond, 1, 32)
    o.data.transform(Matrix.Translation(c) @ AXES[axe])
    return o


def canon(y0, y1, r, trou, mat, x=0, z=0, bagues=(), n=24, **k):
    """Canon creux avec bagues [(y, largeur, rayon), ...]."""
    p = [(y0, r)]
    for y, w, R in sorted(bagues):
        p += [(y - w / 2, r), (y - w / 2, R), (y + w / 2, R), (y + w / 2, r)]
    p += [(y1, r), (y1, trou), (y1 - .3, trou * .95), (y1 - .3, 0)]
    return tour(p, mat, (x, 0, z), 'Y', n, **k)


def tore(c, R, r, mat, axe='Y', n=32, m=10, **k):
    bm = bmesh.new(); g = []
    for i in range(n):
        a = 2 * math.pi * i / n
        g.append([bm.verts.new(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b))) for b in (2 * math.pi * j / m for j in range(m))])
    for i in range(n):
        for j in range(m):
            bm.faces.new((g[i][j], g[(i + 1) % n][j], g[(i + 1) % n][(j + 1) % m], g[i][(j + 1) % m]))
    me = bpy.data.meshes.new('tore'); bm.to_mesh(me); bm.free()
    o = _poser(me, mat, **{'lisse': 80, **k})
    o.data.transform(Matrix.Translation(c) @ AXES[axe])
    return o


def cable(pts, r, mat, res=6, cyc=False, rayons=None, n=3, **k):
    cu = bpy.data.curves.new('c', 'CURVE'); cu.dimensions = '3D'
    s = cu.splines.new('NURBS'); s.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        s.points[i].co = (*p, 1); s.points[i].radius = rayons[i] if rayons else 1
    s.use_endpoint_u, s.use_cyclic_u, s.order_u, s.resolution_u = not cyc, cyc, 3, res
    cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = r, n, True
    o = bpy.data.objects.new('c', cu); bpy.context.scene.collection.objects.link(o)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    return _poser(me, mat, **{'lisse': 80, **k})


def boule(c, r, mat, ech=(1, 1, 1), seg=24, **k):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    bmesh.ops.scale(bm, verts=bm.verts, vec=ech); bmesh.ops.translate(bm, verts=bm.verts, vec=c)
    me = bpy.data.meshes.new('boule'); bm.to_mesh(me); bm.free()
    return _poser(me, mat, **{'lisse': 80, **k})


def vis(c, r, mat, axe='X', sens=1, **k):
    """Tête de vis hexagonale creuse."""
    p = [(-.03 * sens, r), (.05 * sens, r), (.05 * sens, r * .55), (.015 * sens, r * .5), (.015 * sens, 0)]
    return tour(p, mat, c, axe, 12, rond=.006, **k)


def percer(o, *outils):
    """Enlève la matière des outils (fentes, trous)."""
    for t in outils:
        b = o.modifiers.new('x', 'BOOLEAN'); b.operation, b.object, b.solver = 'DIFFERENCE', t, 'EXACT'
        _appliquer(o)
        PIECES.remove(t); bpy.data.objects.remove(t)
    return o


def gravure(m):  # couleur sombre au fond d'une fente
    return matiere('caoutchouc', '14161A')


def deplacer(objs, M):
    for o in objs: o.data.transform(M)
    return objs


def poignee(mat, garde, detente, incl=.16):
    o = profil([(.2, .42), (-.2, .42), (-.24, .2), (-.24 - incl, -.5), (-.2 - incl, -.6), (.1 - incl, -.6), (.15 - incl, -.52), (.14 - incl * .5, -.2), (.2, .1)], .36, mat, chanfrein=.075, rond=.02)
    for i in range(5):
        z = -.42 + i * .13; y = -.02 - incl * (.42 - z) / 1.0
        for s in (-1, 1):
            boite((s * .185, y, z), (.03, .26, .05), mat, .012, (8, 0, 0))
    cable([(0, .16, .1), (0, .22, -.08), (0, .5, -.1), (0, .66, .02), (0, .68, .34)], .038, garde)
    cable([(0, .34, .38), (0, .38, .22), (0, .33, .12), (0, .37, .02)], .036, detente)
    return o


# ------------------------------------------------------------------ assemblage et cuisson des textures
def nettoyer(o, trianguler=False):
    """Soude les points confondus et retire les faces écrasées (invisibles, mais elles gênent l'import dans Roblox)."""
    bm = bmesh.new(); bm.from_mesh(o.data)
    if trianguler: bmesh.ops.triangulate(bm, faces=bm.faces, quad_method='BEAUTY', ngon_method='BEAUTY')
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=3e-5)
    bmesh.ops.dissolve_degenerate(bm, dist=2e-4, edges=bm.edges)
    if trianguler: bmesh.ops.triangulate(bm, faces=bm.faces, quad_method='BEAUTY', ngon_method='BEAUTY')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(o.data); bm.free()


def fondre(nom, objs):
    compte = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
    for o in objs: nettoyer(o)
    n = {o: compte(o) for o in objs}; total = sum(n.values())
    if total > MAX_TRIS:  # reste fluide sur téléphone : on allège les formes rondes, jamais les petites pièces
        gros = [o for o in objs if n[o] > 120]; g = sum(n[o] for o in gros)
        for o in gros:
            d = o.modifiers.new('d', 'DECIMATE'); d.ratio = max(.2, (MAX_TRIS - 60 - total + g) / g); _appliquer(o)
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        nettoyer(o, True); nettoyer(o, True)
        for p in o.data.polygons: p.use_smooth = True
        o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(o['lisse']))
        o.select_set(False)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = o.data.name = nom
    bpy.ops.object.material_slot_remove_unused()
    w = o.modifiers.new('w', 'WEIGHTED_NORMAL'); w.keep_sharp, w.weight = True, 60
    bpy.ops.object.modifier_apply(modifier='w')
    return o


def terminer(nom):
    """Regroupe les formes par pièce mobile : <nom>__Corps, puis <nom>__Rotor, <nom>__Chargeur, <nom>__Culasse..."""
    groupes = {'Corps': []}
    for o in PIECES: groupes.setdefault(o['piece'], []).append(o)
    r = {cle: fondre(f'{nom}__{cle}', objs) for cle, objs in groupes.items() if objs}
    PIECES.clear()
    return r
