"""Images de la map :  python vue_carte.py <carte.json> <prefixe> <largeur> <vue> ..."""
import sys, os, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh; from mathutils import Matrix, Vector
D = json.load(open(sys.argv[1])); pre, L = sys.argv[2], int(sys.argv[3])
VUES = {  # position, cible (repère Roblox), angle
    'ensemble': ((150, 120, 205), (0, -4, 8), 42), 'cour': ((3, 14.8, 101), (-3, 7, 40), 80), 'quai': ((-17, 5.2, 47), (4, 9, 0), 80), 'ferry': ((-11, 18, 20), (6, 15, -14), 80),
    'phare': ((43, 5.4, 2), (66, 11, -3), 80), 'grue': ((-72, 29.6, 55), (-30, 4, 0), 80), 'base': ((3, 13, 83), (-2, 14.5, 112), 80), 'maisons': ((75, 16.5, 100), (74, 11, 40), 80), 'dessus': ((0, 330, .1), (0, 0, 0), 50)}
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
C = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))); lots = {}
CUBE = [(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]; FC = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (0, 4, 7, 3)]
COIN = [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1), (-1, 1, 1), (1, 1, 1)]; FW = [(0, 1, 2, 3), (3, 2, 5, 4), (0, 4, 5, 1), (0, 3, 4), (1, 5, 2)]
n = 20; CY = [(x, math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for x in (-1, 1) for i in range(n)]; FCY = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1); BV = [tuple(v.co) for v in bm.verts]; FB = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free()
for p in D:
    if p['t'] >= .99: continue
    x, y = Vector(p['x']), Vector(p['y']); z = x.cross(y); R = Matrix((x, y, z)).transposed(); h = Vector(p['s']) / 2; o = Vector(p['p'])
    v, f = {'WedgePart': (COIN, FW), 'Cylinder': (CY, FCY), 'Ball': (BV, FB)}.get(p['k'], (CUBE, FC))
    lisse = p['k'] in ('Ball', 'Cylinder'); cle = (tuple(round(c, 3) for c in p['c']), p['m'], round(p['t'], 2), lisse); a = lots.setdefault(cle, ([], [])); b = len(a[0])
    a[0].extend(C @ (o + R @ Vector((q[0] * h.x, q[1] * h.y, q[2] * h.z))) for q in v); a[1].extend(tuple(i + b for i in g) for g in f)
lin = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
ECH = {'WoodPlanks': (.5, .16), 'Wood': (.6, .12), 'Concrete': (.25, .07), 'Sand': (1.2, .08), 'Grass': (1.5, .16), 'Slate': (.4, .16), 'Cobblestone': (.7, .25), 'Brick': (.8, .2), 'Pavement': (.5, .08), 'Fabric': (2, .05)}
for (c, m, t, lisse), (v, f) in lots.items():
    me = bpy.data.meshes.new(m); me.from_pydata(v, [], f); o = bpy.data.objects.new(m, me); sc.collection.objects.link(o)
    if lisse: me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(40))
    M = bpy.data.materials.new(m); M.use_nodes = True; nt = M.node_tree; b = nt.nodes['Principled BSDF']; k = (*[lin(q) for q in c], 1); b.inputs['Base Color'].default_value = k
    b.inputs['Roughness'].default_value = {'Metal': .38, 'Glass': .08, 'DiamondPlate': .45, 'SmoothPlastic': .5}.get(m, .85); b.inputs['Metallic'].default_value = {'Metal': .15, 'DiamondPlate': .3}.get(m, 0)
    if m == 'Neon': b.inputs['Emission Color'].default_value = k; b.inputs['Emission Strength'].default_value = 1.3
    if t: b.inputs['Alpha'].default_value = 1 - t
    if m in ECH:  # matière : léger grain, comme les matières Roblox
        e, a = ECH[m]; g = nt.nodes.new('ShaderNodeTexCoord'); s = nt.nodes.new('ShaderNodeTexNoise'); s.inputs['Scale'].default_value = e; s.inputs['Detail'].default_value = 4; r = nt.nodes.new('ShaderNodeMapRange'); r.inputs[3].default_value, r.inputs[4].default_value = 1 - 2 * a, 1 + a
        h = nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Color'].default_value = k; nt.links.new(g.outputs['Object'], s.inputs[0]); nt.links.new(s.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], h.inputs['Value']); nt.links.new(h.outputs[0], b.inputs['Base Color'])
    me.materials.append(M)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); r = nt.nodes.new('ShaderNodeValToRGB')
r.color_ramp.elements[0].position, r.color_ramp.elements[0].color = .0, (.62, .85, 1, 1); r.color_ramp.elements[1].position, r.color_ramp.elements[1].color = .55, (.09, .32, .82, 1)
nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs[2], r.inputs[0]); nt.links.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .95
s = bpy.data.lights.new('s', 'SUN'); s.energy, s.angle, s.color = 3.6, .02, (1, .94, .82); o = bpy.data.objects.new('s', s); sc.collection.objects.link(o); o.rotation_euler = (math.radians(42), math.radians(8), math.radians(-128))
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = int(os.environ.get('ECH', 14)); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = .25
c = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', c); sc.collection.objects.link(cam); sc.camera = cam; c.clip_end = 3000; c.sensor_fit = 'VERTICAL'; c.clip_start = .3
for q in sys.argv[4:]:
    a, b, g = VUES[q]; a, b = C @ Vector(a), C @ Vector(b); cam.location = a; cam.rotation_euler = (b - a).to_track_quat('-Z', 'Y').to_euler(); c.angle = math.radians(g)
    sc.render.resolution_x, sc.render.resolution_y = L, int(L * .5625); sc.render.filepath = f'{pre}{q}.png'; bpy.ops.render.render(write_still=True)
