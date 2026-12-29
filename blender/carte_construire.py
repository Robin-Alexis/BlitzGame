"""Assemble une map, calcule les ombres douces par sommet et écrit les mailles ; carte_ranger.py les range ensuite pour Studio.
Lancer dans Blender : blender -b -P carte_construire.py -- [FortFracas] [--sansombres] [--photos dossier vue vue ...] [--blend] [--ranger] [--controle]
Sans nom de map : PortBoulon.

Écrit dans sortie/carte/brut/<map> :
  <Nom>.bin   mailles d'un modèle : u8 nombre, puis pour chacune : u8 longueur, matière, u32 sommets, u32 triangles, 3 f32 centre, 3 f32 taille,
              2 f32 étendue d'image, puis par plans : positions u16 (x, y, z), normales i8, image u16, teintes u8, triangles u16
  Plan.json   poses, collisions, limites
  Controle.json   de quoi vérifier la map sans Studio (carte_controle.py) et dessiner sa mini-carte (carte_plan.py) ; seul avec --controle"""
import sys, os, time, json, struct, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from importlib import import_module
from carte_outils import *

ICI = os.path.dirname(os.path.abspath(__file__)); BRUT = os.path.join(ICI, '..', 'sortie', 'carte', 'brut')
MAPS = dict(PortBoulon='port_decor', FortFracas='fort_decor', MontBoucan='boucan_decor')   # le module qui met chaque map en scène
RAYONS, PORTEE, OMBRE_TEINTE = 24, 11., np.array([.40, .37, .47])   # directions par sommet, studs, teinte de l'ombre pleine
SOLEIL = {'Taille': .87, 'Dalles': .9, 'Paves': .93, 'Terre': .77, 'Rempart': .92, 'Ecailles': .9}   # pierres claires : en plein soleil, Roblox les brûle
FIGURANTS = ('Mannequin', 'Trousse', 'SocleBonus', 'MouetteCorps', 'MouetteAileG', 'MouetteAileD')   # rangés à part : le jeu les anime


# ------------------------------------------------------------------ ombres
def directions(n):
    """n directions réparties dans la demi-sphère z > 0, plus serrées vers le haut."""
    k = np.arange(n) + .5; r = np.sqrt(k / n * .97); a = pi * (1 + 5 ** .5) * k; return np.stack([r * np.cos(a), r * np.sin(a), np.sqrt(1 - r * r)], 1)


def grain(k):
    """Points répartis sur un triangle découpé en k² morceaux : poids des trois sommets."""
    return np.array([((i + a) / k, (j + a) / k, 1 - (i + j + 2 * a) / k) for a, n in ((1 / 3, k), (2 / 3, k - 1)) for i in range(n) for j in range(n - i)])


class Ombres:
    """Part de ciel visible en chaque point, d'après tout ce qui l'entoure à moins de PORTEE studs."""
    def __init__(s, mailles):
        from mathutils.bvhtree import BVHTree
        V, T, d = [], [], 0
        for P, t in mailles: V.append(P); T.append(t + d); d += len(P)
        s.arbre = BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(T).tolist(), all_triangles=True); s.memoire = {}; s.D = directions(RAYONS); s.lances = 0

    def mesurer(s, O, N):
        """Part de ciel vue des points O, au-dessus des normales N."""
        h = np.where(np.abs(N[:, 1:2]) < .9, [[0, 1., 0]], [[1., 0, 0]]); t = unite(np.cross(h, N)); b = np.cross(N, t); r = np.ones(len(O)); tir, mem = s.arbre.ray_cast, s.memoire; cles = np.concatenate([np.rint(O * 30), np.rint(N * 8)], 1).astype(np.int32)
        for i, k in enumerate(map(bytes, cles)):
            v = mem.get(k)
            if v is None:
                o = O[i].tolist(); q = 0.
                for w in (s.D[:, :1] * t[i] + s.D[:, 1:2] * b[i] + s.D[:, 2:] * N[i]).tolist():
                    e = tir(o, w, PORTEE)[3]
                    if e is not None: q += 1 - (e / PORTEE) ** .75
                v = mem[k] = 1 - q / RAYONS; s.lances += RAYONS
            r[i] = v
        return r

    def calculer(s, P, N, T):
        """Une valeur par sommet, choisie pour que toute la surface soit juste (moindres carrés), pas seulement ses coins."""
        cle = np.concatenate([np.rint(P * 50), np.rint(N * 8)], 1).astype(np.int32); n, inv = (lambda q: (len(q[0]), q[1].reshape(-1)))(np.unique(cle, axis=0, return_inverse=True)); A = P[T]; aire = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1) / 2; k = np.clip(np.ceil(np.sqrt(aire) / 1.1), 1, 5).astype(int); J, W, Q, O, M = [], [], [], [], []
        for q in np.unique(k):
            f = np.flatnonzero(k == q); w = grain(q); m = len(w); J.append(np.repeat(inv[T[f]], m, 0)); W.append(np.tile(w, (len(f), 1))); Q.append(np.repeat(aire[f] / m + .002, m)); nn = unite(np.einsum('sk,fkd->fsd', w, N[T[f]]).reshape(-1, 3)); O.append(np.einsum('sk,fkd->fsd', w, A[f]).reshape(-1, 3) + nn * .06); M.append(nn)
        J, W, Q = np.concatenate(J), np.concatenate(W), np.concatenate(Q); y = s.mesurer(np.concatenate(O), np.concatenate(M)); Q = Q * np.where(y < .12, .04, 1)   # ce qui est caché derrière une pierre ne doit pas salir ce qu'on voit à côté
        som = lambda v: np.bincount(J.ravel(), (v[:, None] * W).ravel(), n); poids = som(Q); a = som(Q * y) / np.maximum(poids, 1e-9); diag = np.bincount(J.ravel(), (Q[:, None] * W * W).ravel(), n) + 1e-9
        fois = lambda v: som(Q * (W * v[J]).sum(1)); r = som(Q * y) - fois(a); z = r / diag; p = z.copy(); rz = r @ z   # gradient conjugué, arrêté tôt : net sans déborder
        for _ in range(10):
            if rz < 1e-9: break
            q = fois(p); u = rz / max(p @ q, 1e-12); a += u * p; r -= u * q; z = r / diag; v = r @ z; p = z + p * (v / rz); rz = v
        return np.clip(a, 0, 1)[inv]


def ombrer(C, a):
    a = np.clip(a * 1.08, 0, 1)[:, None] ** 1.15; return C * (OMBRE_TEINTE * (1 - a) + a)


# ------------------------------------------------------------------ rangement
def paquets(P, N, U, C, T, limite=19000):
    """Coupe une maille trop grosse pour une seule pièce."""
    for k in range(0, len(T), limite): t = T[k:k + limite]; s, i = np.unique(t, return_inverse=True); yield P[s], N[s], U[s], C[s], i.reshape(-1, 3)


def serrer(mailles):
    r, n = [], 0
    for mat, a in mailles.items():
        for P, N, U, C, T in paquets(*a):
            C = C * SOLEIL.get(mat, 1)
            assert len(P) < 65536; n += 1; lo, hi = P.min(0), P.max(0); c, t = (lo + hi) / 2, np.maximum(hi - lo, .002); u0 = np.floor(U.min(0)); U = U - u0; e = np.maximum(U.max(0), 1e-3); q = lambda A: np.rint(A * 65535).clip(0, 65535).astype('<u2').T.tobytes()
            r.append(struct.pack('<B', len(mat)) + mat.encode() + struct.pack('<II8f', len(P), len(T), *c, *t, *e) + q((P - lo) / t) + np.rint(unite(N) * 127).astype('i1').T.tobytes() + q(U / e) + np.rint(np.clip(C, 0, 1) * 255).astype('u1').T.tobytes() + T.astype('<u2').T.tobytes())
    return struct.pack('<B', n) + b''.join(r)


def tourner_col(c, x=0., y=0., z=0., a=0., e=1.): R = tourne(a); return dict(forme=c['forme'], c=R @ (np.asarray(c['c']) * e) + (x, y, z), t=np.asarray(c['t']) * e, R=R @ c['R'], mat=c['mat'])
def col_json(c): R = np.asarray(c['R']); return [c['forme'][0], c['mat'], *np.round(c['c'], 3).tolist(), *np.round(c['t'], 3).tolist(), *([] if np.allclose(R, np.eye(3), atol=1e-6) else np.round(R, 5).ravel().tolist())]


# ------------------------------------------------------------------ assemblage
def assembler(carte, dessin=True):
    """(modèle, angle) pour les bâtiments, objets du catalogue utilisés, poses des accessoires, alentours, figurants. « carte » : voir MAPS. dessin faux : des bâtiments, les volumes seulement."""
    P, A, F = carte.poses(), carte.alentours() if dessin else [], FIGURANTS + tuple(getattr(carte, 'FIGURANTS', ())); O = {n: carte.objet(n) for n in sorted({p[0] for p in P} | {a[0] for a in A} | set(F))}; Modele.dessine = dessin; return carte.batiments(), O, P, A, F


DALLE = np.array([(-60., 0, -60), (60, 0, -60), (60, 0, 60), (-60, 0, 60)]), np.array([(0, 2, 1), (0, 3, 2)])
LEGERS = ('Nuage', 'Colline', 'Ile', 'Mouette', 'Rocher', 'Voilier', 'Crete', 'Cite', 'CanonGeant', 'ArcheRocher', 'Dirigeable', 'Avion')   # loin ou animés : pas d'ombre calculée


def mer(carte):
    """L'eau autour de la map, pour les rendus et les ombres au ras des murs."""
    m = Modele('Mer'); x, z = carte.BORD_DE_MER; [m.grille('Lisse', (a, carte.EAU, c), X * (b - a), Z * (d - c), 1, 1, Y, teinte='2E8FB8') for a, b, c, d in ((-1500, -x, -1500, 1500), (x, 1500, -1500, 1500), (-x, x, -1500, -z), (-x, x, z, 1500))]; return m


def finir(om, d):
    """Assombrit les creux d'un modèle, sauf l'eau vive et la lave : une nappe posée devant une autre y ferait un trait noir."""
    return {mat: (P, N, U, C if mat in ('Cascade', 'Lave') else ombrer(C, om.calculer(P, N, T)), T) for mat, (P, N, U, C, T) in d.items()}


def controle(carte, bat, objets, P):
    """Tout ce que carte_controle.py doit savoir pour vérifier la map sans Studio."""
    boites = {}
    for n in {p[0] for p in P}: Q = np.concatenate([q[0] for q in objets[n].fondre().values()]); boites[n] = [Q.min(0).round(2).tolist(), Q.max(0).round(2).tolist()]
    R = carte.REGLES; cols = lambda L: [col_json(c) for c in L]
    return dict(batiments=[[m.nom, a, cols(tourner_col(c, a=a) for c in m.col)] for m, a in bat], objets={n: [b, cols(objets[n].col)] for n, b in sorted(boites.items())}, poses=[[p[0], *(round(float(v), 3) for v in p[1:])] for p in P], limites=cols(carte.limites().col), regles={k: getattr(R, k, None) for k in ('EAU', 'DEMI_ARENE', 'RIVAGE', 'DEPARTS', 'PORTES', 'STAND', 'BONUS', 'TREMPLINS', 'MITRAILLEUSES', 'ZONES', 'DRAPEAU', 'COLIS', 'SOLO')}, stand=R.TIR['z'])


def main():
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; t0 = time.time(); dire = lambda *q: print(*q, round(time.time() - t0, 1), 's', flush=True); tri = lambda d: sum(len(q[4]) for q in d.values())
    nom = next((a for a in args if a in MAPS), 'PortBoulon'); carte = import_module(MAPS[nom]); brut = os.path.join(BRUT, nom); bat, objets, P, A, F = assembler(carte, '--controle' not in args)
    controler = lambda: json.dump(controle(carte, bat, objets, P), open(os.path.join(brut, 'Controle.json'), 'w'), separators=(',', ':'))
    if '--controle' in args: os.makedirs(brut, exist_ok=True); controler(); dire('CONTROLE ecrit'); return
    D = {m.nom: m.fondre() for m, _ in bat}; O = {n: m.fondre() for n, m in objets.items()}; compte = lambda: ('batiments', sum(tri(D[m.nom]) for m, _ in bat), 'accessoires', sum(tri(O[p[0]]) for p in P), 'alentours', sum(tri(O[a[0]]) for a in A)); dire('formes', *compte())
    if '--sansombres' not in args:
        om = Ombres([(p @ tourne(a).T, t) for m, a in bat for p, _, _, _, t in D[m.nom].values()] + [(q[0], q[4]) for q in mer(carte).fondre().values()]); dire('arbre'); D = {n: finir(om, d) for n, d in D.items()}; dire('batiments ombres,', om.lances, 'rayons')
        for n, d in O.items():
            if not n.startswith(LEGERS): O[n] = finir(Ombres([(q[0], q[4]) for q in d.values()] + ([] if n in ('Trousse', 'StandDeTir', 'AilesMoulin', 'Mitrailleuse') else [DALLE])), d)
        dire('accessoires ombres')
    if '--photos' in args or '--blend' in args:
        import carte_vues as V, bpy
        places = [(m.nom, (0, 0, 0), a, 1) for m, a in bat] + [(n, (x, y, z), a, 1) for n, x, y, z, a in P] + [(n, (x, y, z), a, e) for n, x, y, z, a, e in A] + [(n, (sg * x, y + (0 if n == 'SocleBonus' else 1.2), sg * z), 0, 1) for x, z, y in carte.REGLES.BONUS for sg in (1, -1) for n in ('SocleBonus', 'Trousse')] + getattr(carte, 'figurants', list)(); V.scene(1600, 900, 16); V.poser({**D, **O}, places); V.poser({'Mer': mer(carte).fondre()})
        if '--blend' in args: bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ICI, '..', 'sortie', 'carte', f'{nom}.blend'), compress=True)
        if '--photos' in args: d, *choix = [a for a in args[args.index('--photos') + 1:] if not a.startswith('--')]; [V.photo(f'{d}/{k}.jpg', *v) for k, v in json.load(open(d + '/vues.json')).items() if not choix or k in choix]
    if '--ranger' in args:
        shutil.rmtree(brut, ignore_errors=True); os.makedirs(brut); controler(); tailles = [open(os.path.join(brut, n + '.bin'), 'wb').write(serrer(d)) for n, d in (*D.items(), *O.items())]; r3 = lambda L: [round(float(v), 3) if not isinstance(v, str) else v for v in L]
        cols = [col_json(tourner_col(c, a=a)) for m, a in bat for c in m.col] + [col_json(tourner_col(c, x, y, z, a)) for n, x, y, z, a in P for c in objets[n].col]
        plan = dict(batiments=[[m.nom, a] for m, a in bat], poses=[r3(p) for p in P], alentours=[r3(a) for a in A], collisions=cols, limites=[col_json(c) for c in carte.limites().col], figurants=list(F))
        json.dump(plan, open(os.path.join(brut, 'Plan.json'), 'w'), separators=(',', ':')); dire('ECRIT', len(tailles), 'modeles', round(sum(tailles) / 1e6, 2), 'Mo ; collisions', len(cols), '; mailles', sum(len(d) for d in (*D.values(), *O.values())))


if __name__ == '__main__': main()
