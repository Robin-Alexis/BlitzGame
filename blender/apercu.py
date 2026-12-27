"""Rendu d'une arme :  python apercu.py <Nom> <image.png> [azimut] [taille]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import atelier; from atelier import *; from armes2 import ARMES


def studio(fond=(.045, .06, .1)):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('ECH', 40)); sc.cycles.use_denoising = True; sc.cycles.device = 'CPU'
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = .35
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links; n.clear()
    co = n.new('ShaderNodeTexCoord'); sep = n.new('ShaderNodeSeparateXYZ'); r = n.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].position, r.color_ramp.elements[0].color = .3, (.12, .1, .12, 1)
    r.color_ramp.elements[1].position, r.color_ramp.elements[1].color = .75, (.75, .88, 1.1, 1)
    bg, bf, mx, lp, o = (n.new(t) for t in ('ShaderNodeBackground', 'ShaderNodeBackground', 'ShaderNodeMixShader', 'ShaderNodeLightPath', 'ShaderNodeOutputWorld'))
    mr = n.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -1
    l.new(co.outputs['Generated'], sep.inputs[0]); l.new(sep.outputs['Z'], mr.inputs[0]); l.new(mr.outputs[0], r.inputs[0]); l.new(r.outputs[0], bg.inputs[0])
    bf.inputs[0].default_value = (*fond, 1)
    l.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); l.new(bg.outputs[0], mx.inputs[1]); l.new(bf.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], o.inputs[0])


def lampe(pos, vers, force, taille, couleur=(1, 1, 1)):
    d = bpy.data.lights.new('l', 'AREA'); d.energy, d.size, d.color = force, taille, couleur
    o = bpy.data.objects.new('l', d); bpy.context.scene.collection.objects.link(o)
    o.location = pos; o.rotation_euler = (Vector(vers) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()


def camera(pos, vers, focale=70):
    c = bpy.data.cameras.new('c'); c.lens = focale
    o = bpy.data.objects.new('c', c); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera = o
    o.location = pos; o.rotation_euler = (Vector(vers) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    return o


def cadrer(objs, az, el, larg, haut, marge=1.12):
    pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
    lo, hi = Vector([min(p[i] for p in pts) for i in range(3)]), Vector([max(p[i] for p in pts) for i in range(3)])
    c = (lo + hi) / 2; a, e = math.radians(az), math.radians(el)
    d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
    t = (hi - lo).length
    lampe(c + Vector((-t * .5, t * .2, t * 1.1)) + d * t * .7, c, 38 * t * t, t * .5, (1, .95, .86))
    lampe(c - d * t + Vector((0, 0, t * .7)), c, 55 * t * t, t * .5, (.6, .8, 1))
    lampe(c + d * t * 1.2 + Vector((0, 0, -t * .5)), c, 6 * t * t, t, (1, .85, .75))
    cam = camera(c + d * 10, c)
    dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = larg, haut, 100
    co = [x for p in pts[::3] for x in p]
    pos, _ = cam.camera_fit_coords(dg, co)
    cam.location = c + (Vector(pos) - c) * 1.0
    cam.location = Vector(pos) + d * (Vector(pos) - c).length * (marge - 1)


if __name__ == '__main__':
    nom, img = sys.argv[1:3]; az = float(sys.argv[3]) if len(sys.argv) > 3 else 200; L = int(sys.argv[4]) if len(sys.argv) > 4 else 960
    vider(); studio(); ARMES[nom](); r = terminer(nom)
    print(nom, {k: len(o.data.polygons) for k, o in r.items()}, [tuple(round(x, 2) for x in o.dimensions) for o in r.values()])
    cadrer(list(r.values()), az, 14, L, int(L * .6))
    bpy.context.scene.render.filepath = img; bpy.ops.render.render(write_still=True)
