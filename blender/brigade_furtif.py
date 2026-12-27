"""Les 2 armes de lancer du Furtif."""
from brigade_base import *


@arme('CourantDAir', viseur=.9, bouche=(0, 1.5, 1.2), position=(1.0, -1.36, -2.1), droite={'c': [0, 0, 0], 'axe': [0, .56, .83], 'bras': [.35, -.75, -.7]}, recharge='lancer', pivots={}, sansVisee=True)
def courant_d_air():  # kunaï : lame feuille, poignée tressée, anneau et ruban
    S, A, N = CUIR('4A2B1C'), M('B9C4D0'), NOIR(); R = P('D0212F')
    def f():
        l = tour([(.44, .1), (.5, .13), (.64, .33), (.8, .4), (1.05, .37), (1.6, .22), (2.3, 0)], A, (0, 0, 0), 'Z', 4, rond=.006, lisse=20); l.data.transform(Matrix.Diagonal((.3, 1, 1, 1)))
        c = tour([(.58, .02), (.72, .15), (1.0, .15), (1.75, .0)], N, (0, 0, 0), 'Z', 4, rond=0, lisse=20); c.data.transform(Matrix.Diagonal((.84, .8, 1, 1)))
        loft([(.34, 0, .26, .2), (.5, 0, .3, .2)], N, 'Z', sub=1, arrondi=.02, expo=3); axe_z(-.46, .4, .085, S, 0, 0, 14)
        for i in range(8):
            for s in (-1, 1): deplacer([tore((0, 0, 0), .0895 + .0025 * s, .022, CUIR('7A4526'), 'Z', 14, 6)], Matrix.Translation((0, 0, -.38 + i * .1)) @ Matrix.Rotation(radians(22 * s), 4, 'X'))
        bague(-.5, -.42, .06, .115, N, axe='Z', n=14); tore((0, 0, -.68), .17, .052, N, 'X', 22, 10)
        for a, b, x in ((-.5, -.12, -.009), (-.34, -.3, .009)): boyau([(-.02, -.84, .1, .03), (a * .5, -.98 + b * .2, .16, .03), (a, -.98 + b, .17, .03), (a * 1.7, -1.1 + b, .2, .025)], R, n=8, sub=3, arrondi=0, x=x)
        boule((0, -.02, -.85), .07, R, seg=12)
    tourner(nouvelles(f), (0, 0, 0), 'X', -34)


def etoile(c, R, r, t, mat, trou=.13, tourne=0, n=4, **k):
    """Étoile de métal à facettes, dans le plan avant/haut."""
    bm = bmesh.new(); m = 2 * n; x, y, z = c
    v = lambda e, q, a: bm.verts.new((x + e, y + q * cos(a), z + q * sin(a)))
    an = [tourne + pi * i / n for i in range(m)]
    H, L, B_ = [v(t, trou, a) for a in an], [v(-t, trou, a) for a in an], [v(0, R if i % 2 == 0 else r, a) for i, a in enumerate(an)]
    for i in range(m):
        j = (i + 1) % m
        bm.faces.new((H[i], H[j], B_[j], B_[i])); bm.faces.new((L[j], L[i], B_[i], B_[j])); bm.faces.new((H[j], H[i], L[i], L[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('etoile'); bm.to_mesh(me); bm.free()
    o = atelier._poser(me, mat, lisse=12, **k); biseau(o, .012, 1, 15); return o


@arme('EtoilesDAcier', viseur=.9, bouche=(0, 1.2, .9), position=(.8, -1.0, -2.0), tenue=(8, 52, 0), droite={'c': [.02, -.12, -.1], 'axe': [.05, .5, .86], 'bras': [.35, -.75, -.7]}, recharge='lancer', pivots={}, sansVisee=True)
def etoiles_d_acier():  # shuriken : quatre branches, moyeu de laiton
    A, N = M('B9C4D0'), NOIR(); c = (-.02, .42, .5)
    etoile(c, .92, .27, .075, A, tourne=.35); etoile(c, .56, .23, .09, N, trou=.15, tourne=.35)
    for s in (-1, 1): bague(.07 * s, .112 * s, .09, .17, LAITON(), axe='X', c=c, n=20)
    for i in range(4):
        a = .35 + pi / 4 + i * pi / 2
        for s in (-1, 1): boule((c[0] + s * .066, c[1] + .2 * cos(a), c[2] + .2 * sin(a)), .026, LAITON(), seg=8)
