"""Rassemble dans blender/humains/ ce que les personnages prennent aux modèles humains de MakeHuman (domaine public, CC0) : à relancer seulement pour ajouter une peau, un
habit ou des sourcils.      python humain_rassembler.py <mpfb/data> <dossier des paquets>
  <mpfb/data>   le dossier « data » de l'extension MPFB (https://extensions.blender.org/add-ons/mpfb/), sans l'installer : seules ses données servent
  <paquets>     un dossier par paquet ouvert : makehuman_system_assets, skins02, eyebrows01 (https://static.makehumancommunity.org/assets/assetpacks.html)
Les peaux sont recadrées : visage, cou, haut du torse et bras seulement ; tout le reste est rempli d'une couleur unie."""
import glob, gzip, json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import map_coordinates

ICI = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'humains')
ZONES = ('lips', 'ears', 'eyelids', 'inside-mouth')
REGLAGES = ('head', 'forehead', 'eyebrows', 'eyes', 'nose', 'cheek', 'mouth', 'chin', 'ears', 'neck', 'torso', 'hip', 'stomach', 'macrodetails', 'expression/units/caucasian')   # curseurs gardés
HABITS = ('male_casualsuit01', 'male_casualsuit02', 'male_casualsuit04', 'male_casualsuit05', 'male_worksuit01')
SOURCILS = (3, 5, 8, 11, 12, 13)
PEAUX = ('young_caucasian_male', 'young_caucasian_male2', 'middleage_caucasian_male', 'old_caucasian_male', 'young_african_male', 'middleage_african_male', 'young_asian_male', 'toigo_light_skin_male_freckles', 'toigo_light_skin_male_ginger')


def habit(fichier):
    """Un habit (.mhclo) : les trois points du corps que suit chacun de ses points, leurs parts, l'écart, et l'échelle sur chaque axe."""
    e, I, K, D, dedans = np.zeros((3, 3)), [], [], [], False
    for l in open(fichier, encoding='utf8', errors='replace'):
        m = l.split()
        if not m or m[0].startswith('#'): continue
        if m[0] in ('x_scale', 'y_scale', 'z_scale'): e['xyz'.index(m[0][0])] = [float(x) for x in m[1:4]]; continue
        if m[0] == 'verts': dedans = True; continue
        if dedans:
            try: x = [float(v) for v in m]
            except ValueError: break
            if len(x) >= 9: I.append([int(v) for v in x[:3]]); K.append(x[3:6]); D.append(x[6:9])
            else: I.append([int(x[0])] * 3); K.append([1, 0, 0]); D.append([0, 0, 0])
    return dict(echelle=e, I=np.array(I, np.int32), K=np.array(K, np.float32), D=np.array(D, np.float32))


def faces(fichier):
    F, U, T = [], [], []
    for l in open(fichier, encoding='utf8', errors='replace'):
        if l.startswith('vt '): T.append([float(x) for x in l.split()[1:3]])
        elif l.startswith('f '): a = [x.split('/') for x in l.split()[1:]]; F.append([int(x[0]) - 1 for x in a]); U.append([int(x[1]) - 1 if len(x) > 1 and x[1] else 0 for x in a])
    return np.array(F, np.int32), (np.array(T, np.float32)[np.array(U)] if T else None)


def corps(data):
    V, F, UV, FU, G, g = [], [], [], [], [], ''
    for l in open(data + '/3dobjs/base.obj', encoding='utf8'):
        m = l.split()
        if l.startswith('v '): V.append([float(x) for x in m[1:4]])
        elif l.startswith('vt '): UV.append([float(x) for x in m[1:3]])
        elif l.startswith('g '): g = m[1]
        elif l.startswith('f ') and g == 'body': F.append([int(x.split('/')[0]) - 1 for x in m[1:]]); FU.append([int(x.split('/')[1]) - 1 for x in m[1:]])
    V, Q, UV, U = np.array(V), np.array(F, np.int32), np.array(UV), np.array(FU); d = {}
    for n in ZONES:   # lèvres, oreilles, paupières, bouche : une part par point
        im = np.asarray(Image.open(f'{data}/textures/mpfb_{n}.jpg').convert('L'), np.float32) / 255; v = map_coordinates(im, [(1 - UV[:, 1]) * im.shape[0], UV[:, 0] * im.shape[1]], order=1, mode='nearest'); s, c = np.zeros(len(V)), np.zeros(len(V)); np.add.at(s, Q.ravel(), v[U.ravel()]); np.add.at(c, Q.ravel(), 1); d['zone_' + n] = (s / np.maximum(c, 1)).astype(np.float32)
    w = json.load(open(data + '/rigs/standard/weights.game_engine.json', encoding='utf8'))['weights']; os_ = sorted(k for k in w if w[k]); d['os'] = np.array(os_)
    for k, n in enumerate(os_): d[f'poids_{k}_i'] = np.array([int(i) for i, _ in w[n]], np.int32); d[f'poids_{k}_v'] = np.array([x for _, x in w[n]], np.float32)
    g = json.load(open(data + '/mesh_metadata/basemesh_vertex_groups.json', encoding='utf8')); np.savez_compressed(ICI + '/corps.npz', V=V.astype(np.float32), Q=Q, UV=UV[U].astype(np.float32), groupes=json.dumps(g), **d)
    return V, Q, UV[U]


def reglages(data):
    d = {}
    for dossier in REGLAGES:
        for f in sorted(glob.glob(f'{data}/targets/{dossier}/*.target*')):
            nom = os.path.basename(f).split('.target')[0]
            if dossier == 'macrodetails' and not (nom.startswith('universal-male') or '-male-' in nom): continue
            L = [l.split() for l in (gzip.open if f.endswith('gz') else open)(f, 'rt', encoding='utf8') if l.strip() and not l.startswith('#')]
            d[f'{dossier}/{nom}|i'] = np.array([int(a[0]) for a in L], np.uint16); d[f'{dossier}/{nom}|d'] = np.array([[float(x) for x in a[1:4]] for a in L], np.float32).reshape(-1, 3).round(4)   # vide : le réglage de départ
    np.savez_compressed(ICI + '/reglages.npz', **d); return len(d) // 2


def image(f, sortie, mode, cote, q=90): im = Image.open(f).convert(mode); (im if im.size[0] <= cote else im.resize((cote, cote), Image.LANCZOS)).save(sortie, quality=q, method=6)


def peau(f, sortie, V, Q, UV, cote=2048):
    """La peau sans ce que les habits cachent."""
    im = Image.open(f).convert('RGB'); im = im if im.size[0] == cote else im.resize((cote, cote), Image.LANCZOS); m = Image.new('L', (cote, cote)); t = ImageDraw.Draw(m); c = V[Q].mean(1); garde = (c[:, 1] > 4.55) | (np.abs(c[:, 0]) > 2.35)   # décimètres : au-dessus de la poitrine, ou les bras
    for u in UV[garde & (c[:, 1] > -1.5)]: t.polygon([(x * cote, (1 - y) * cote) for x, y in u], fill=255)
    m = m.filter(ImageFilter.MaxFilter(17)).filter(ImageFilter.GaussianBlur(4)); a = np.asarray(im, np.float32); k = np.asarray(m, np.float32)[..., None] / 255; uni = np.median(a[k[..., 0] > .9], 0); Image.fromarray((a * k + uni * (1 - k) + .5).astype(np.uint8)).save(sortie, quality=93, method=6)


if __name__ == '__main__':
    data, paquets = (os.path.abspath(x).replace('\\', '/') for x in sys.argv[1:3]); [os.makedirs(f'{ICI}/{x}', exist_ok=True) for x in ('habits', 'peaux', 'sourcils')]; V, Q, UV = corps(data); print('réglages', reglages(data))
    un = lambda motif: sorted(glob.glob(motif))[0]
    for n in HABITS:
        d = f'{paquets}/makehuman_system_assets/clothes/{n}'; F, U = faces(un(d + '/*.obj')); np.savez_compressed(f'{ICI}/habits/{n}.npz', F=F, U=U, **habit(un(d + '/*.mhclo'))); image(un(d + '/*diffuse*.png'), f'{ICI}/habits/{n}_couleur.webp', 'RGBA', 1024)
        r = glob.glob(d + '/*normal*.png'); r and image(r[0], f'{ICI}/habits/{n}_relief.webp', 'RGB', 2048, 88)
    for n in SOURCILS: d = f'{paquets}/eyebrows01/eyebrows/mindfront_eyebrows_{n:02d}'; np.savez_compressed(f'{ICI}/sourcils/{n:02d}.npz', F=faces(un(d + '/*.obj'))[0], **habit(un(d + '/*.mhclo')))
    for n in PEAUX: peau([f for f in glob.glob(f'{paquets}/*/skins/{n}/*.png') if not any(m in f.lower() for m in ('nrm', 'spec'))][0], f'{ICI}/peaux/{n}.webp', V, Q, UV)
    print('RANGE', round(sum(os.path.getsize(f) for f in glob.glob(ICI + '/**/*.*', recursive=True)) / 1e6, 1), 'Mo')
