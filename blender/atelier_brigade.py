"""Étape 5 : range modèles et textures dans jeu/atelier/donnees, compressés, pour essayer les armes dans Studio sans rien publier.
   python atelier_brigade.py <dossier final> [Nom ...]        (après : exporter_brigade.py ... atelier ; il faut Node pour la compression zstd)

Chaque arme donne un dossier de textes (zstd puis base64, coupés en morceaux) lus par jeu/atelier/code/Decodage.luau :
  Modele   u8 nombre de pièces, puis par pièce : u8 longueur + nom, u32 sommets, u32 triangles, 3 f32 demi-tailles,
           positions 3 plans u16, normales 3 plans i8, image 2 plans u16, triangles 3 plans u16, u8 nombre d'os (0 pour une arme) ;
           s'il y a des os : pour chacun u8 longueur + nom et 7 f32 (place, quaternion), puis par sommet 4 plans u8 os et 4 plans u8 poids
  <Style>  u16 côté de la couleur, blocs de 4x4 (plans u16 couleur A, u16 couleur B, u32 mélanges), u16 côté des données,
           plans u8 rugosité et métal, u8 lueur présente, plan u8 lueur
           pour les mains, dont les dégradés sont très doux : u16 côté + 32768, puis plans u8 rouge, vert, bleu (écarts avec le point de gauche)
           enfin u8 relief présent (les mains), et alors u16 côté, plans u8 des pentes x et y (écarts avec le point de gauche ; 127 = plat)"""
import sys, os, glob, json, struct, base64, subprocess, shutil
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
import gestes, squelette

SORTIE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'jeu', 'atelier', 'donnees'); MORCEAU, DONNEES = 180000, 256
ZSTD = "const z=require('zlib'),c=[];process.stdin.on('data',d=>c.push(d));process.stdin.on('end',()=>process.stdout.write(z.zstdCompressSync(Buffer.concat(c),{params:{[z.constants.ZSTD_c_compressionLevel]:19}})))"


def compresser(b):
    r = subprocess.run(['node', '-e', ZSTD], input=b, capture_output=True)
    if r.returncode: raise RuntimeError(r.stderr.decode()[:400])
    return base64.b64encode(r.stdout).decode()


def serrer(piece, P, N, U, T, os_=b'\0'):
    """Une pièce : positions sur 16 bits dans sa boîte, normales sur 8."""
    assert len(P) < 65536; d = np.maximum(np.abs(P).max(0), 1e-4)
    return b''.join([struct.pack('<B', len(piece)) + piece.encode() + struct.pack('<II3f', len(P), len(T), *d), np.rint((P / d * .5 + .5) * 65535).clip(0, 65535).astype('<u2').T.tobytes(), np.rint(N * 127).clip(-127, 127).astype('i1').T.tobytes(),
                     np.rint(U * 65535).clip(0, 65535).astype('<u2').T.tobytes(), T.astype('<u2').T.tobytes(), os_])


def modele(f):
    """Relit le maillage brut d'une arme et le resserre."""
    b = open(f, 'rb').read(); assert b[:4] == b'BRIG'; n = struct.unpack_from('<I', b, 4)[0]; o = 8; r = [struct.pack('<B', n)]
    for _ in range(n):
        q = struct.unpack_from('<H', b, o)[0]; piece = b[o + 2:o + 2 + q].decode(); o += 2 + q; nv, nt = struct.unpack_from('<II', b, o); o += 8
        def lire(t, k, m):
            nonlocal o
            a = np.frombuffer(b, t, k * m, o).reshape(k, m); o += a.nbytes; return a
        P, N, U, T = lire('<f4', nv, 3), lire('<f4', nv, 3), lire('<f4', nv, 2), lire('<u4', nt, 3); r.append(serrer(piece.split('__')[1], P, N, U, T))
    assert o == len(b); return b''.join(r)


def modele_mains(dossier):
    """Les deux mains, leur peau attachée à ses os (Mains.npz, écrit par brigade_mains.py)."""
    d = np.load(f'{dossier}/Mains.npz'); infos = json.load(open(f'{dossier}/Mains.json'))['pieces']; sommet, W = d['sommet'].reshape(-1), d['W']; r = [struct.pack('<B', 2)]; axes = lambda X: X[:, [0, 2, 1]] * [1, 1, -1]
    k = np.argsort(-W, 1, kind='stable')[:, :4]; w = np.take_along_axis(W, k, 1); w = w / w.sum(1, keepdims=True) * 255; e = np.floor(w); e[:, 0] += 255 - e.sum(1); assert (e >= 0).all()  # quatre os au plus, total exact
    for nom, cote in (('MainD', 1), ('MainG', -1)):
        c = np.array(infos[nom]['centre']); P = axes(d['P'][sommet] * (cote, 1, 1) - c); N = axes(d['N'].reshape(-1, 3) * (cote, 1, 1)); U = d['uv'].reshape(-1, 2) * (1, -1) + (0, 1)
        _, un, inv = np.unique(np.round(np.concatenate([sommet[:, None], N * 100, U * 8000], 1)).astype(np.int32), axis=0, return_index=True, return_inverse=True); T = inv.reshape(-1, 3)[:, ::cote]; R = squelette.repos(cote); os_ = [struct.pack('<B', len(squelette.OS))]
        for n in squelette.OS: os_.append(struct.pack('<B', len(n)) + n.encode() + struct.pack('<7f', *gestes.vers_roblox(gestes.tr(-c) @ R[n])))
        r.append(serrer(nom, P[un], N[un], U[un], T, b''.join(os_) + k[sommet[un]].astype('u1').T.tobytes() + e[sommet[un]].astype('u1').T.tobytes()))
    return b''.join(r)


def blocs(im):
    """Compression par blocs de 4x4 : deux couleurs et un mélange sur 2 bits par point (comme BC1)."""
    a = np.asarray(im.convert('RGB'), np.float32); h, w, _ = a.shape; B = a.reshape(h // 4, 4, w // 4, 4, 3).transpose(0, 2, 1, 3, 4).reshape(-1, 16, 3); m = B.mean(1, keepdims=True); D = B - m
    C = np.einsum('nij,nik->njk', D, D); v = np.full((len(B), 3), 3 ** -.5, np.float32)
    for _ in range(6): v = np.einsum('njk,nk->nj', C, v); v /= np.linalg.norm(v, axis=1, keepdims=True) + 1e-9  # direction principale du bloc
    p = np.einsum('nij,nj->ni', D, v); e0, e1 = m[:, 0] + v * p.max(1)[:, None], m[:, 0] + v * p.min(1)[:, None]
    q = lambda e: (np.clip(np.rint(e[:, 0] / 255 * 31), 0, 31).astype(np.uint16) << 11) | (np.clip(np.rint(e[:, 1] / 255 * 63), 0, 63).astype(np.uint16) << 5) | np.clip(np.rint(e[:, 2] / 255 * 31), 0, 31).astype(np.uint16)
    d = lambda c: np.stack([(c >> 11) * 255 / 31, ((c >> 5) & 63) * 255 / 63, (c & 31) * 255 / 31], 1).astype(np.float32)
    for tour in range(2):  # une passe directe, puis une passe corrigée par moindres carrés
        c0, c1 = q(e0), q(e1); P0, P1 = d(c0), d(c1); pal = np.stack([P0, P1, (2 * P0 + P1) / 3, (P0 + 2 * P1) / 3], 1); i = ((B[:, :, None] - pal[:, None]) ** 2).sum(3).argmin(2)
        if tour: break
        w0 = np.array([1, 0, 2 / 3, 1 / 3], np.float32)[i]; w1 = 1 - w0; a, b, c = (w0 * w0).sum(1), (w1 * w1).sum(1), (w0 * w1).sum(1); x, y = np.einsum('ni,nij->nj', w0, B), np.einsum('ni,nij->nj', w1, B)
        det = a * b - c * c; ok = (det > 1e-3)[:, None]; det = np.where(ok[:, 0], det, 1)[:, None]; e0 = np.where(ok, (x * b[:, None] - y * c[:, None]) / det, P0); e1 = np.where(ok, (y * a[:, None] - x * c[:, None]) / det, P1)
    return struct.pack('<H', w) + c0.astype('<u2').tobytes() + c1.astype('<u2').tobytes() + (i.astype(np.uint32) << (2 * np.arange(16, dtype=np.uint32))).sum(1).astype('<u4').tobytes()


def ecarts(a):
    """Plans d'octets rangés en écarts avec le point de gauche, que zstd resserre bien."""
    return np.diff(a.astype(np.int16), axis=1, prepend=0).astype(np.uint8).transpose(2, 0, 1).tobytes()


def brute(im):
    """Couleur exacte, sans blocs."""
    a = np.asarray(im.convert('RGB')); return struct.pack('<H', len(a) + 32768) + ecarts(a)


def relief(im):
    """Relief : les pentes x et y suffisent, la troisième composante s'en déduit. Arrondi à deux pas près : invisible, et deux fois plus léger."""
    a = np.asarray(im.convert('RGB'))[..., :2].astype(np.int16); a = 127 + np.rint((a - 127) / 2).astype(np.int16) * 2; return struct.pack('<H', len(a)) + ecarts(a.clip(1, 253))


def style(base):
    n = os.path.exists(base + '_n.png'); petit = lambda s: np.asarray(Image.open(base + s).resize((DONNEES, DONNEES), Image.BOX)); m = petit('_m.jpg'); e = os.path.exists(base + '_e.jpg')
    return (brute if os.path.basename(base).startswith('Mains_') else blocs)(Image.open(base + '_c.jpg')) + struct.pack('<H', DONNEES) + (m[..., 1] & 0xF8).tobytes() + (m[..., 2] & 0xF0).tobytes() + struct.pack('<B', e) + ((petit('_e.jpg') & 0xF0).tobytes() if e else b'') + struct.pack('<B', n) + (relief(Image.open(base + '_n.png')) if n else b'')


def ranger(tache):
    nom, partie, f = tache; t = compresser(f()); d = f'{SORTIE}/{nom}'; n = 0
    for k in range(0, len(t), MORCEAU): n += 1; open(f'{d}/{partie}_{n}.txt', 'w', newline='\n').write(t[k:k + MORCEAU])
    return len(t)


if __name__ == '__main__':
    final, *noms = sys.argv[1:]; taches = []
    for nom in noms or ['Mains', *sorted(os.path.basename(f)[:-5] for f in glob.glob(f'{final}/*.mesh'))]:
        shutil.rmtree(f'{SORTIE}/{nom}', ignore_errors=True); os.makedirs(f'{SORTIE}/{nom}'); taches.append((nom, 'Modele', lambda f=f'{final}/{nom}.mesh', n=nom: modele_mains(final) if n == 'Mains' else modele(f)))
        for c in glob.glob(f'{final}/{nom}_*_c.jpg'): b = c[:-6]; taches.append((nom, os.path.basename(b).split('_')[1], lambda b=b: style(b)))
    with ThreadPoolExecutor(4) as p: t = list(p.map(ranger, taches))
    print('ATELIER', len(taches), 'morceaux,', round(sum(t) / 1e6, 1), 'Mo de texte ; modeles', round(sum(x for x, y in zip(t, taches) if y[1] == 'Modele') / 1e6, 1), 'Mo')
