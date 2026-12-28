# Les armes de profil, au pochoir : dessinées à partir des modèles du jeu (jeu/atelier/donnees), en trois tons de gris
# à teinter, avec un trait sombre là où une pièce passe devant une autre.
import os, re, glob, json, base64, struct, subprocess
import numpy as np
from numba import njit

ICI = os.path.dirname(os.path.abspath(__file__))
DONNEES = os.path.join(ICI, '..', 'jeu', 'atelier', 'donnees')
MODELES = os.path.join(ICI, '..', 'jeu', 'partage', 'Donnees', 'Modeles.luau')
OUVRIR = ("const z=require('zlib');let t='';process.stdin.on('data',d=>t+=d);process.stdin.on('end',()=>{const e=JSON.parse(t),r={};"
          "for(const n in e)r[n]=z.zstdDecompressSync(Buffer.from(e[n],'base64')).toString('base64');process.stdout.write(JSON.stringify(r))})")
# Vues choisies (tour autour de la hauteur, puis penchée, en degrés) pour ce qui ne se reconnaît pas de profil
VUES = {'Grigri': (30, 60), 'CourantDAir': (0, -60), 'DouzeCoups': (28, 0)}
FIN = 3  # suréchantillonnage


def ouvrir(noms):
    textes = {}
    for nom in noms:
        n = len(glob.glob(os.path.join(DONNEES, nom, 'Modele_*.txt')))
        textes[nom] = ''.join(open(os.path.join(DONNEES, nom, f'Modele_{i + 1}.txt')).read() for i in range(n))
    r = subprocess.run(['node', '-e', OUVRIR], input=json.dumps(textes).encode(), capture_output=True)
    if r.returncode:
        raise RuntimeError(r.stderr.decode()[:400])
    return {nom: base64.b64decode(t) for nom, t in json.loads(r.stdout).items()}


def places():
    """Pour chaque arme, la place de ses pièces, et celles qu'on ne voit pas au repos."""
    texte = open(MODELES, encoding='utf8').read()
    r = {}
    for nom, bloc in re.findall(r'^\t(\w+) = \{\n(.*?)^\t\},', texte, re.S | re.M):
        centres = {p: [float(v) for v in c.split(',')] for p, c in re.findall(r'(\w+) = \{ centre = Vector3\.new\(([^)]*)\)', bloc)}
        cachees = re.findall(r'"(\w+)"', re.search(r'cachees = \{([^}]*)\}', bloc)[1]) if 'cachees' in bloc else []
        r[nom] = centres, cachees
    return r


def lire(b, centres, cachees):
    """Sommets, normales et triangles de toutes les pièces visibles au repos."""
    P, N, T = [], [], []
    o, base = 1, 0
    for _ in range(b[0]):
        piece = b[o + 1:o + 1 + b[o]].decode()
        o += 1 + b[o]
        nv, nt, dx, dy, dz = struct.unpack_from('<II3f', b, o)
        o += 20
        p = np.frombuffer(b, '<u2', 3 * nv, o).reshape(3, nv).T / 65535 * 2 - 1
        o += 6 * nv
        n = np.frombuffer(b, 'i1', 3 * nv, o).reshape(3, nv).T / 127
        o += 3 * nv + 4 * nv
        t = np.frombuffer(b, '<u2', 3 * nt, o).reshape(3, nt).T.astype(np.int64)
        o += 6 * nt + 1
        if piece in cachees:
            continue
        P.append(p * (dx, dy, dz) + centres[piece])
        N.append(n)
        T.append(t + base)
        base += nv
    return np.vstack(P), np.vstack(N), np.vstack(T)


@njit(cache=True)
def tracer(X, Y, Z, N, T, l, h):
    """Vue de côté : profondeur et normale de ce qui est devant, à chaque point."""
    prof = np.full((h, l), 1e9)
    nor = np.zeros((h, l, 3))
    for k in range(len(T)):
        a, b, c = T[k]
        xa, ya, xb, yb, xc, yc = X[a], Y[a], X[b], Y[b], X[c], Y[c]
        aire = (xb - xa) * (yc - ya) - (xc - xa) * (yb - ya)
        if abs(aire) < 1e-9:
            continue
        for j in range(max(0, int(min(ya, yb, yc))), min(h, int(max(ya, yb, yc)) + 2)):
            for i in range(max(0, int(min(xa, xb, xc))), min(l, int(max(xa, xb, xc)) + 2)):
                x, y = i + .5, j + .5
                u = ((xb - x) * (yc - y) - (xc - x) * (yb - y)) / aire
                v = ((xc - x) * (ya - y) - (xa - x) * (yc - y)) / aire
                w = 1 - u - v
                if u < -1e-6 or v < -1e-6 or w < -1e-6:
                    continue
                z = u * Z[a] + v * Z[b] + w * Z[c]
                if z < prof[j, i]:
                    prof[j, i] = z
                    nor[j, i] = u * N[a] + v * N[b] + w * N[c]
    return prof, nor


def pochoir(b, place, vue, l, h, marge=3):
    """Image RVBA de « l » × « h » pixels, l'arme au plus grand, canon à gauche."""
    P, N, T = lire(b, *place)
    a, e = np.radians(vue)
    M = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
    M = np.array([[1, 0, 0], [0, np.cos(e), -np.sin(e)], [0, np.sin(e), np.cos(e)]]) @ M
    P, N = P @ M.T, N @ M.T
    L, H, m = l * FIN, h * FIN, marge * FIN
    lo, hi = P.min(0), P.max(0)
    k = min((L - 2 * m) / (hi[2] - lo[2]), (H - 2 * m) / (hi[1] - lo[1]))
    X = L / 2 + (P[:, 2] - (lo[2] + hi[2]) / 2) * k
    Y = H / 2 - (P[:, 1] - (lo[1] + hi[1]) / 2) * k
    prof, nor = tracer(X, Y, P[:, 0], N, T, L, H)
    plein = prof < 1e8
    nor /= np.maximum(np.linalg.norm(nor, axis=2, keepdims=True), 1e-9)
    lumiere = nor @ (np.array([-.55, .80, -.22]) / np.linalg.norm([.55, .80, .22]))
    ton = np.where(lumiere > .62, 1., np.where(lumiere > .16, .86, .68))
    # Le trait : un saut de profondeur, ou un pli franc
    trait = np.zeros_like(plein)
    epais = max(1, round(FIN * .75))
    seuil = (hi[2] - lo[2]) * .012
    for dy, dx in ((epais, 0), (0, epais), (-epais, 0), (0, -epais)):
        autre, n2 = np.roll(prof, (dy, dx), (0, 1)), np.roll(nor, (dy, dx), (0, 1))
        dedans = plein & np.roll(plein, (dy, dx), (0, 1))
        trait |= dedans & ((prof - autre > seuil) | ((nor * n2).sum(2) < .25))
    ton = np.where(trait, .38, ton)
    moyenne = lambda A: A.reshape(h, FIN, l, FIN).mean((1, 3))
    a = moyenne(plein.astype(float))
    g = moyenne(np.where(plein, ton, 0)) / np.maximum(a, 1e-6)
    return (np.dstack([g, g, g, a]) * 255 + .5).astype(np.uint8)


def toutes(l, h):
    return quelques(sorted(n for n in os.listdir(DONNEES) if n != 'Mains' and os.path.exists(os.path.join(DONNEES, n, 'Modele_1.txt'))), l, h)


def quelques(noms, l, h):
    donnees, place = ouvrir(noms), places()
    return {nom: pochoir(donnees[nom], place[nom], VUES.get(nom, (0, 0)), l, h) for nom in noms}


if __name__ == '__main__':
    import sys
    from PIL import Image
    images = toutes(320, 136)
    colonnes = 4
    im = Image.new('RGBA', (colonnes * 330, (len(images) + colonnes - 1) // colonnes * 150), (143, 138, 78, 255))
    for i, (nom, a) in enumerate(images.items()):
        a = a.astype(float)
        a[..., :3] *= np.array([255, 244, 214]) / 255
        im.alpha_composite(Image.fromarray(a.astype(np.uint8)), (i % colonnes * 330 + 5, i // colonnes * 150 + 7))
    im.convert('RGB').save(sys.argv[1])
    print('SILHOUETTES', len(images), ' '.join(images))
