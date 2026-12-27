"""Un personnage qui tient une arme à deux mains : les mêmes calculs que jeu/client/Personnages/Bras.luau, pour regarder et mesurer avant le jeu.
   python tenir_personnages.py <Classe> <Arme> <image.jpg> [place=x,y,z,lacet,tangage,roulis] [vues=face,quart,profil] [equipe=Bleus,Rouges]
                               [taille=460x760] [colonnes=3] [fin=1.4]
place : l'origine de l'arme (sa poignée) dans le repère du corps, puis ses angles ; lacet > 0 : canon vers sa gauche, tangage > 0 : vers le haut.
Lit ce qui est rangé pour le jeu (ranger_personnages.py et atelier_brigade.py) ; avec « fin », le personnage est dessiné depuis ses formes.
Écrit aussi ce que les bras, les gants et l'arme traversent."""
import json, os, re, sys
import numpy as np
import gestes, personnages as M, vue_personnages as V
from personnages import OS, RANG
from ranger_personnages import JEU, SORTIE, couleurs, ouvrir
from squelette import tourner, unite

ICI = os.path.dirname(os.path.abspath(__file__))
C3 = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)               # repère de Blender -> Roblox
DEMI_TOUR, COUDE, TORSION = np.diag([1., -1, -1]), np.array([.75, -1, .3]), .55   # comme dans Bras.luau
PLACE = (.40, -.38, -.92, 52, 12, 0)                                   # l'arme en travers du ventre


def mat(R=np.eye(3), t=(0, 0, 0)): m = np.eye(4); m[:3, :3], m[:3, 3] = R, t; return m
def repere(axe, normale): a, n = unite(axe), unite(normale); return np.stack([a, n, np.cross(a, n)], 1)
def placer(x, y, z, lacet, tangage, roulis): r = np.radians; return mat(tourner((0, r(lacet), 0)) @ tourner((r(tangage), 0, 0)) @ tourner((0, 0, r(-roulis))), (x, y, z))


def entre(a, b):
    """Plus petite rotation qui mène a sur b."""
    v, c = np.cross(a, b), float(a @ b); k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + k + k @ k / (1 + c)


# ---------------------------------------------------------------- arme
def arme(nom, style='Classique'):
    """Points, normales, triangles, place dans l'image et image d'une arme au repos, dans son repère."""
    b = ouvrir(f'{JEU}/atelier/donnees/{nom}', 'Modele'); o = 0; fiche = open(f'{JEU}/partage/Donnees/Modeles.luau', encoding='utf8').read(); fiche = re.search(rf'^\t{nom} = \{{\n(.*?)^\t\}},', fiche, re.M | re.S)[1]
    def lire(t, *forme): nonlocal o; a = np.frombuffer(b, t, int(np.prod(forme)), o).reshape(forme); o += a.nbytes; return a
    centre = {m[1]: np.array([float(x) for x in m[2].split(',')]) for m in re.finditer(r'(\w+) = \{ centre = Vector3\.new\(([^)]*)\)', fiche)}; cachees = re.search(r'cachees = \{(.*?)\}', fiche, re.S)[1]; P, N, F, U = [], [], [], []; n = 0
    for _ in range(lire('u1', 1)[0]):
        piece = lire('u1', lire('u1', 1)[0]).tobytes().decode(); s, t = lire('<u4', 2); demi = lire('<f4', 3); p = (lire('<u2', 3, s).T / 65535 * 2 - 1) * demi; no = lire('i1', 3, s).T / 127; uv = lire('<u2', 2, s).T / 65535; f = lire('<u2', 3, t).T.astype(int); assert lire('u1', 1)[0] == 0
        if piece not in cachees: P.append(p + centre[piece]); N.append(no); F.append(f + n); U.append(uv); n += s
    return *map(np.concatenate, (P, N, F, U)), couleurs(ouvrir(f'{JEU}/atelier/donnees/{nom}', style))


def prise(nom, cote):
    """Place d'une main de la première personne dans le repère de l'arme (blender/prises.json) ; None si elle ne la tient pas."""
    p = json.load(open(f'{ICI}/prises.json', encoding='utf8'))[nom].get('droite' if cote > 0 else 'repos')
    if not p: return None
    m = gestes.triedre(*(p['pose'][k] for k in ('c', 'axe', 'bras'))); return mat(C3 @ m[:3, :3], C3 @ m[:3, 3])


# ---------------------------------------------------------------- bras
def tendre(o, corps, c, main):
    """Mène une main où il faut (coude et épaule suivent) ; rend la distance qui manque si le bras est trop court."""
    k = 'Right' if c > 0 else 'Left'; e0, c0, p0 = (o.pivots[k + n] for n in ('UpperArm', 'LowerArm', 'Hand')); haut0, bas0 = c0 - e0, p0 - c0; l1, l2 = np.linalg.norm(haut0), np.linalg.norm(bas0); b = corps['UpperTorso']; f = lambda m, p: m[:3, :3] @ p + m[:3, 3]
    ep, po = f(b, e0), f(main, p0); D = np.linalg.norm(po - ep); d = np.clip(D, abs(l1 - l2) + .02, l1 + l2 - .01); u = (po - ep) / D; main = main.copy(); main[:3, 3] += ep + u * d - po; po = ep + u * d
    pli = (l1 ** 2 - l2 ** 2 + d ** 2) / (2 * d); w = b[:3, :3] @ (COUDE * (c, 1, 1)); w = unite(w - u * (w @ u)); co = ep + u * pli + w * np.sqrt(max(0, l1 ** 2 - pli ** 2)); h, a = unite(co - ep), unite(po - co)
    TH = repere(h, np.cross(h, a)) @ repere(haut0, np.cross(unite(haut0), (0, 0, -1))).T; TB = entre(TH @ unite(bas0), a) @ TH; R = TB.T @ main[:3, :3]; ax = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]) / 2
    q = np.array([*ax, (1 + np.trace(R)) / 2]) if np.trace(R) > -.99 else np.array([*unite(np.sqrt(np.clip((np.diag(R) + 1) / 2, 0, 1))), 0.]); TB = TB @ tourner(unite(bas0) * 2 * np.arctan2(q[:3] @ unite(bas0), q[3]) * TORSION)
    corps[k + 'UpperArm'] = mat(TH, ep) @ mat(t=-e0); corps[k + 'LowerArm'] = mat(TB, co) @ mat(t=-c0); corps[k + 'Hand'] = main; return D - d


def tenir(o, nom, place, pose='debout'):
    """Places des os quand le personnage tient l'arme ; « place » dans le repère du corps d'échelle 1."""
    corps = o.poser(V.POSES[pose])
    for c in (1, -1):
        v = prise(nom, c)
        if v is None: continue
        v[:3, 3] *= o.arme; vide = mat(DEMI_TOUR, (o.points['poignet'] + o.prise) * (c, 1, 1)); manque = tendre(o, corps, c, place @ v @ np.linalg.inv(vide)); print('BRAS', 'droit ' if c > 0 else 'gauche', f'bras trop court de {manque:.3f}' if manque > 1e-6 else 'arrive')
    return corps


# ---------------------------------------------------------------- mesure et images
class Scene(V.Scene):
    """Un personnage et l'arme qu'il tient, photographiés ensemble. Sans « donnees », dessiné depuis ses formes."""
    def __init__(s, classe, nom, place=PLACE, donnees=SORTIE, fin=1.4, pose='debout'):
        super().__init__(classe, fin, donnees); o = s.o; s.place = placer(*place); s.corps = tenir(o, nom, s.place, pose); P, N, s.triangles, s.uv_arme, s.image = arme(nom); s.arme = P * o.arme
        m = o.modele['RightHand'] @ np.linalg.inv(s.corps['RightHand']) @ s.place; n, s.debut = len(s.P), len(s.F); w = np.zeros((len(P), len(OS))); w[:, RANG['RightHand']] = 1   # elle suit la main droite
        s.nu = s.P, s.N, s.W; s.P, s.N, s.W, s.F = (np.concatenate(x) for x in ((s.P, s.arme @ m[:3, :3].T + m[:3, 3]), (s.N, N @ m[:3, :3].T), (s.W, w), (s.F, s.triangles + n)))

    def couleurs(s, P, N, tri, bar, equipe, mode):
        a = tri >= s.debut; X = np.empty((len(tri), 3)); X[~a] = super().couleurs(P[~a], N[~a], tri[~a], bar[~a], equipe, mode); b = bar[a]
        if a.any(): X[a] = V.T.echantillon(s.image, (s.uv_arme[s.triangles[tri[a] - s.debut]] * np.stack([1 - b.sum(1), b[:, 0], b[:, 1]], 1)[:, :, None]).sum(1))
        return X

    def mesurer(s):
        """Ce que les gants, les avant-bras et l'arme traversent sur le tronc : la plus grande profondeur, pièce par pièce."""
        P, N, W = s.nu; P = s.o.suivre(P, N, W, s.corps)[0]; b = np.linalg.inv(s.corps['UpperTorso']); de = lambda *l: W[:, [RANG[k] for k in l]].max(1) > .9
        quoi = {'gants': P[de('RightHand', 'LeftHand')], 'avant-bras': P[de('RightLowerArm', 'LeftLowerArm')], 'arme': s.arme @ s.place[:3, :3].T + s.place[:3, 3]}
        sauf = ('bras', 'gant', 'pantalon', 'guetre', 'pattes', 'boucles', 'botte', 'semelle', 'cargo', 'veste', 'revers'); formes = {p.nom: p.forme for p in s.module.pieces() if p.peindre and p.nom not in sauf}; formes['veste'] = s.module.BUSTE
        for k, p in quoi.items():
            p = p @ b[:3, :3].T + b[:3, 3]; r = {n: float(max(-f(p * (c, 1, 1)).min() for c in (1, -1))) for n, f in formes.items()}
            print('TRAVERSE', k, {n: round(d, 3) for n, d in sorted(r.items(), key=lambda x: -x[1]) if d > .004} or 'rien', flush=True)


if __name__ == '__main__':
    classe, nom, sortie = [x for x in sys.argv[1:] if '=' not in x]; k = dict(x.split('=') for x in sys.argv[1:] if '=' in x); L, H = map(int, k.get('taille', '460x760').split('x')); vues = k.get('vues', 'face,quart,profil').split(',')
    s = Scene(classe, nom, tuple(map(float, k['place'].split(','))) if 'place' in k else PLACE, None if 'fin' in k else SORTIE, float(k.get('fin', 1.4))); s.mesurer()
    V.planche([s.photo(v, s.corps, e, L, H) for e in k.get('equipe', 'Bleus').split(',') for v in vues], int(k.get('colonnes', len(vues))), sortie)
