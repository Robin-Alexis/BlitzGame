"""Planche d'essai des articulations : le modèle rangé pour le jeu, plié comme un vrai corps, vu de face, de trois quarts et de dos (python système).
   python plier_personnages.py <Classe> <image.jpg> [vues=face,quart,dos_quart] [figures=0,1...] [equipe=Bleus] [taille=300x470] [fin=1.4] [mode=argile]
Les angles sont donnés en degrés depuis le corps debout, bras pendants, jambes droites ; la moitié de la torsion d'une main se fait dans l'avant-bras.
Sans « fin », on lit les fichiers du jeu ; avec, le personnage est dessiné depuis ses formes."""
import sys
import numpy as np
import personnages as M, vue_personnages as V
from squelette import unite

R = V.R


def tordre(axe, a):
    """Rotation de a degrés autour d'un axe."""
    x, y, z = unite(np.array(axe, float)); K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]]); a = np.radians(a); return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K


def bras(o, c, devant=0, cote=0, dedans=0, coude=0, torsion=0, poignet=0):
    """Un bras (c = 1 à droite) : levé devant, levé de côté, ramené vers l'autre épaule, coude plié, main tournée vers l'intérieur, poignet plié."""
    k = 'Right' if c > 0 else 'Left'; axe = (o.points['poignet'] - o.points['coude']) * (c, 1, 1); t = tordre(axe, torsion * c / 2)
    return {k + 'UpperArm': R(0, dedans * c, 0) @ R(0, 0, cote * c) @ R(devant), k + 'LowerArm': R(coude) @ t, k + 'Hand': R(poignet) @ t}


def jambe(c, hanche=0, genou=0, cheville=0): k = 'Right' if c > 0 else 'Left'; return {k + 'UpperLeg': R(hanche, 0, 3 * c), k + 'LowerLeg': R(-genou), k + 'Foot': R(cheville)}


def figures(o):
    """(légende, pose) : tout ce que les bras, les jambes, la taille et la tête doivent savoir faire."""
    b = lambda c, **k: bras(o, c, **k); j = jambe
    return [('coudes 100 et 140, genou 130', {**b(1, coude=100, cote=4), **b(-1, coude=140, cote=4), **j(1, 20, 130)}),
            ('coude 95, main tournee de 80', {**b(1, coude=95, torsion=80), **b(-1, coude=95, torsion=-80)}),
            ('poignets 45, hanche -25', {**b(1, cote=14, coude=12, poignet=45), **b(-1, cote=14, coude=12, poignet=-45), **j(1, -25, 10), **j(-1, 8)}),
            ('bras devant 90 et 160, tete', {**b(1, devant=90), **b(-1, devant=160), 'Head': R(-30, 60, 0)}),
            ('bras de cote 90', {**b(1, cote=90), **b(-1, cote=90)}),
            ('tenue : 70 ramene 40, -45 coude 100', {**b(-1, devant=70, dedans=40, coude=20), **b(1, devant=-45, coude=100)}),
            ('accroupi : hanche 110, genou 120', {**j(1, 110, 120, 10), **j(-1, 110, 120, 10), **b(1, devant=40, coude=60), **b(-1, devant=40, coude=60), 'place': (0, -1.2, 0)}),
            ('taille tournee 45, penchee 25', {'UpperTorso': R(-25, 45, 0), **b(1, cote=10, coude=20), **b(-1, cote=10, coude=20)})]


def main(classe, sortie, vues='face,quart,dos_quart', figures_='', equipe='Bleus', taille='300x470', fin='', mode='peint'):
    from tenir_personnages import SORTIE
    s = V.Scene(classe, float(fin or 1.4), None if fin else SORTIE); o = s.o; L, H = map(int, taille.split('x')); f = figures(o); k = o.echelle; f = [f[int(i)] for i in figures_.split(',')] if figures_ else f; ims, t = [], []
    V.VUES.update({n: (a, h, 13.2 * k, y) for n, a, h, y in (('face', 0, 6, -.25), ('quart', -38, 8, -.25), ('quart2', 38, 8, -.25), ('dos_quart', 145, 10, -.25), ('dos', 180, 8, -.25), ('profil', -90, 5, -.25), ('profil2', 90, 5, -.25))})
    for v in vues.split(','):
        for nom, pose in f: ims.append(s.photo(v, o.poser(pose), equipe, L, H, mode)); t.append(nom)
    V.planche(ims, len(f), sortie, t)


if __name__ == '__main__': k = dict(x.split('=') for x in sys.argv[3:]); main(*sys.argv[1:3], **{'figures_' if a == 'figures' else a: b for a, b in k.items()})
