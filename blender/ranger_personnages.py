"""Les personnages, étape 4 : range modèle, images et mesures dans jeu/, pour fabriquer les personnages dans le jeu sans rien publier.
   python ranger_personnages.py <dossier> <Classe> [Classe ...]      lit <Classe>.npz et <Classe>_Bleus.png, _Rouges.png (peinture_personnages.py)
jeu/atelier/donnees_personnages/<Classe> : les mêmes textes que les armes et les mains (atelier_brigade.py : zstd puis base64, en morceaux de 180 000
caractères), lus par jeu/atelier/code/Decodage.luau :
  Corps_n    une seule pièce, « Corps », avec sa peau : quinze os (ceux d'un corps R15, dans l'ordre de personnages.OS) et quatre poids par point ;
             l'origine est le centre de la boîte du maillage ; la place d'un os est son articulation dans la pose modelée, avec sa rotation
  Bleus_n, Rouges_n   la couleur seule, côté 1024, en blocs de 4x4 (Decodage.couleurs)
jeu/partage/Donnees/Personnages.luau : les mesures de chaque classe (articulations, prise, zones de touche)."""
import base64, glob, os, re, shutil, struct, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
import personnages as M
from atelier_brigade import MORCEAU, blocs, compresser, serrer

JEU = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'jeu')
SORTIE = os.path.join(JEU, 'atelier', 'donnees_personnages')
MESURES = os.path.join(JEU, 'partage', 'Donnees', 'Personnages.luau')
TRIANGLES = 20000   # jamais plus

DEBUT = """--!strict
-- Généré par blender/ranger_personnages.py : ne pas modifier à la main (changer les scripts Blender puis relancer blender/refaire_personnage.sh).
-- Repère d'un personnage : corps debout, bras pendants, origine au centre de la racine, -Z devant, Y vers le haut, X vers sa droite. 1 unité = 1 stud.
-- Tout est à la taille finale (echelle comprise). main, arme : tailles du gant et des armes à côté de celles de la première personne ; prise : le milieu
-- de ce que tient la main, depuis son poignet ; articulations et prise : côté droit, le gauche est en miroir ; zones : le corps sans les bras, le sac ni
-- le bord du casque ; dos : le milieu de son dos, sac compris, là où se pose ce qu'il porte.

export type Boite = { centre: Vector3, taille: Vector3 }
export type Personnage = {
	echelle: number,
	main: number,
	arme: number,
	prise: Vector3,
	articulations: {
		bassin: Vector3,
		taille: Vector3,
		cou: Vector3,
		epaule: Vector3,
		coude: Vector3,
		poignet: Vector3,
		hanche: Vector3,
		genou: Vector3,
		cheville: Vector3,
	},
	zones: { Tete: Boite, Buste: Boite, Jambes: Boite },
	dos: Vector3,
}

local Personnages: { [string]: Personnage } = {}

"""


# ---------------------------------------------------------------- modèle
def quaternion(R):
    """(x, y, z, w) d'une rotation."""
    a, b, c = R
    k = np.array([[a[0] - b[1] - c[2], 0, 0, 0], [a[1] + b[0], b[1] - a[0] - c[2], 0, 0], [a[2] + c[0], b[2] + c[1], c[2] - a[0] - b[1], 0], [c[1] - b[2], a[2] - c[0], b[0] - a[1], a[0] + b[1] + c[2]]]) / 3
    v = np.linalg.eigh(k)[1][:, -1]; return v * (1 if v[3] >= 0 else -1)


def corps(dossier, classe):
    """Le contenu de Corps_n : points, triangles, os et poids."""
    d = np.load(f'{dossier}/{classe}.npz'); P, N, U, W, F = (d[k] for k in ('P', 'N', 'uv', 'W', 'F')); o = M.charger(classe).OSSATURE; c = (P.min(0) + P.max(0)) / 2
    assert len(F) <= TRIANGLES and (W > 0).sum(1).max() <= 4, (classe, len(F))
    k = np.argsort(-W, 1, kind='stable')[:, :4]; w = np.rint(np.take_along_axis(W, k, 1) * 255); w[:, 0] += 255 - w.sum(1); assert (w >= 0).all(); t = [struct.pack('<B', len(M.OS))]
    for n, m in o.repos().items(): t.append(struct.pack('<B', len(n)) + n.encode() + struct.pack('<7f', *(m[:3, 3] * o.echelle - c), *quaternion(m[:3, :3])))
    return struct.pack('<B', 1) + serrer('Corps', P - c, N, U, F, b''.join(t) + k.astype('u1').T.tobytes() + w.astype('u1').T.tobytes())


# ---------------------------------------------------------------- mesures
def zones(dossier, classe):
    """Boîtes (centre, taille) de la tête, du buste et des jambes, sur le corps debout."""
    d = np.load(f'{dossier}/{classe}.npz'); o = M.charger(classe).OSSATURE; q = d['corps'] > 0; W = d['W'][q]; P = o.suivre(d['P'][q] / o.echelle, d['N'][q], W, o.poser())[0] * o.echelle; os_ = np.array(M.OS)[W.argmax(1)]; r = {}
    for nom, m in (('Tete', os_ == 'Head'), ('Buste', np.isin(os_, ('UpperTorso', 'LowerTorso'))), ('Jambes', np.char.endswith(os_, 'Leg') | np.char.endswith(os_, 'Foot'))): a, b = P[m].min(0), P[m].max(0); r[nom] = (a + b) / 2, b - a
    return r


def dos(dossier, classe):
    """Le milieu du dos, au plus loin de ce qui le couvre, sur le corps debout."""
    d = np.load(f'{dossier}/{classe}.npz'); o = M.charger(classe).OSSATURE; W = d['W']; P = o.suivre(d['P'] / o.echelle, d['N'], W, o.poser())[0] * o.echelle; x, y, z = P[W.argmax(1) == M.OS.index('UpperTorso')].T / o.echelle
    return np.array([0, .55, z[(abs(x) < .42) & (y > .1) & (y < 1)].max()]) * o.echelle


def mesures(dossier, classe):
    """Le bloc d'une classe dans Personnages.luau."""
    o = M.charger(classe).OSSATURE; n = lambda x: f'{round(float(x), 4) + 0.:g}'; v = lambda x: f'Vector3.new({", ".join(map(n, x))})'
    l = [f'Personnages.{classe} = {{', f'\techelle = {n(o.echelle)},', f'\tmain = {n(o.main * o.echelle)},', f'\tarme = {n(o.arme * o.echelle)},', f'\tprise = {v(o.prise * o.echelle)},', '\tarticulations = {']
    l += [f'\t\t{k} = {v(p * o.echelle)},' for k, p in o.points.items()] + ['\t},', '\tzones = {'] + [f'\t\t{k} = {{ centre = {v(c)}, taille = {v(t)} }},' for k, (c, t) in zones(dossier, classe).items()]
    return '\n'.join(l + ['\t},', f'\tdos = {v(dos(dossier, classe))},', '}\n'])


def ecrire_mesures(dossier, classes):
    """Remplace les blocs de ces classes, garde les autres."""
    ancien = open(MESURES, encoding='utf8').read() if os.path.exists(MESURES) else ''; b = {m[1]: m[0] for m in re.finditer(r'^Personnages\.(\w+) = \{\n.*?^\}\n', ancien, re.M | re.S)}; b.update({c: mesures(dossier, c) for c in classes})
    open(MESURES, 'w', encoding='utf8', newline='\n').write(DEBUT + '\n'.join(b[c] for c in M.CLASSES if c in b) + '\nreturn Personnages\n')


# ---------------------------------------------------------------- fichiers
def ranger(tache):
    classe, partie, f = tache; t = compresser(f()); n = 0
    for k in range(0, len(t), MORCEAU): n += 1; open(f'{SORTIE}/{classe}/{partie}_{n}.txt', 'w', newline='\n').write(t[k:k + MORCEAU])
    return len(t)


NODE = "const z=require('zlib'),c=[];process.stdin.on('data',d=>c.push(d));process.stdin.on('end',()=>process.stdout.write(z.zstdDecompressSync(Buffer.concat(c))))"
def ouvrir(dossier, partie):
    """Le contenu d'une suite de fichiers <partie>_1.txt, _2.txt..."""
    t = ''.join(open(f).read() for f in sorted(glob.glob(f'{dossier}/{partie}_*.txt'), key=lambda f: int(f[:-4].rsplit('_', 1)[1])))
    r = subprocess.run(['node', '-e', NODE], input=base64.b64decode(t), capture_output=True); assert not r.returncode, r.stderr; return r.stdout


def couleurs(b):
    """Une image rangée en blocs de 4x4 -> (côté, côté, 3), de 0 à 1."""
    t = int(np.frombuffer(b, '<u2', 1)[0]); m = (t // 4) ** 2; a, z = (np.frombuffer(b, '<u2', m, 2 + 2 * m * i).astype(int) for i in (0, 1)); g = np.frombuffer(b, '<u4', m, 2 + 4 * m)
    q = lambda x: np.stack([(x >> 11) * 255 / 31, ((x >> 5) & 63) * 255 / 63, (x & 31) * 255 / 31], 1); pal = np.stack([q(a), q(z), (2 * q(a) + q(z)) / 3, (q(a) + 2 * q(z)) / 3], 1); i = (g[:, None] >> (2 * np.arange(16, dtype=np.uint32))) & 3
    return (np.take_along_axis(pal, i[:, :, None].astype(int), 1).reshape(t // 4, t // 4, 4, 4, 3).transpose(0, 2, 1, 3, 4).reshape(t, t, 3) / 255).astype(np.float32)


def relire(dossier, classe):
    """Le personnage tel que le jeu le lira : pour vérifier ce qui est vraiment rangé."""
    b = ouvrir(f'{dossier}/{classe}', 'Corps'); o = 0; ossature = M.charger(classe).OSSATURE
    def lire(t, *forme): nonlocal o; a = np.frombuffer(b, t, int(np.prod(forme)), o).reshape(forme); o += a.nbytes; return a
    mot = lambda: lire('u1', lire('u1', 1)[0]).tobytes().decode(); assert lire('u1', 1)[0] == 1 and mot() == 'Corps'; n, t = lire('<u4', 2); demi = lire('<f4', 3)
    P = (lire('<u2', 3, n).T / 65535 * 2 - 1) * demi; N = lire('i1', 3, n).T / 127; U = lire('<u2', 2, n).T / 65535; F = lire('<u2', 3, t).T.astype(int); os_ = [(mot(), lire('<f4', 7)) for _ in range(lire('u1', 1)[0])]
    k, w = lire('u1', 4, n).T, lire('u1', 4, n).T / 255; assert o == len(b) and [x for x, _ in os_] == M.OS; W = np.zeros((n, len(M.OS))); np.add.at(W, (np.arange(n)[:, None], k), w)
    c = ossature.points['bassin'] * ossature.echelle - os_[0][1][:3]; return {'P': P + c, 'N': N, 'F': F, 'W': W, 'uv': U, 'os': os_, 'centre': c, **{e: couleurs(ouvrir(f'{dossier}/{classe}', e)) for e in ('Bleus', 'Rouges')}}


if __name__ == '__main__':
    dossier, *classes = sys.argv[1:]; taches = []
    for c in classes:
        shutil.rmtree(f'{SORTIE}/{c}', ignore_errors=True); os.makedirs(f'{SORTIE}/{c}'); taches.append((c, 'Corps', lambda c=c: corps(dossier, c)))
        for e in ('Bleus', 'Rouges'): taches.append((c, e, lambda c=c, e=e: blocs(Image.open(f'{dossier}/{c}_{e}.png'))))
    with ThreadPoolExecutor(4) as p: t = list(p.map(ranger, taches))
    ecrire_mesures(dossier, classes)
    print('RANGE', ' '.join(classes), round(sum(t) / 1e6, 2), 'Mo de texte ; modeles', round(sum(x for x, y in zip(t, taches) if y[1] == 'Corps') / 1e6, 2), 'Mo')
