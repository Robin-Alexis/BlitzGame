"""Plan d'une map vue de dessus, pour la mini-carte : 1024 points de côté, le nord en haut.
Lancer : python carte_plan.py [PortBoulon|FortFracas|MontBoucan] [sortie.png]      -> sortie/carte/brut/<map>/Plan.png

Le sol de chaque map est peint d'après ses mesures : le terrain et les routes de Fort-Fracas et de Mont-Boucan, les quais et les niveaux de Port-Boulon.
Ce qui se dresse dessus vient de ses volumes : murs bruns, caisses plus claires, étages plus foncés à mesure qu'ils montent, toits en voile."""
import os, sys, json
import numpy as np
from scipy.ndimage import minimum_filter
from PIL import Image, ImageDraw

ICI = os.path.dirname(os.path.abspath(__file__)); BRUT = os.path.join(ICI, '..', 'sortie', 'carte', 'brut')
COTES = dict(PortBoulon=960, FortFracas=960, MontBoucan=960)   # studs couverts par chaque dessin
POINTS = 1024
MER, GUE, SOL, MUR, CAISSE, BORD, PLAGE, BLEU, ROUGE, MARCHE, ROCHE = '5BA9CF', '8CCBE2', 'F6EBD0', '7A4F38', 'C99A62', '9A6B46', 'EAD7A2', 'BCD5F3', 'F3C1B8', 'FBF1DA', 'B5A588'
NIVEAUX = [(0, 'F6EBD0'), (6, 'F3E2BC'), (14, 'EFD3A0'), (24, 'E2BC85'), (34, 'CF9F66'), (44, 'BF8A54')]   # hauteur d'un sol ou d'un toit -> teinte
FEUILLUS = dict(Olivier=(3.4, '8FB05A'), Olivier2=(3.2, '8FB05A'), Cypres=(1.9, '5E8E4A'), Pin=(3.6, '6F9E50'), Palmier=(3.6, '7DB058'), PalmierHaut=(3.6, '7DB058'), Buisson=(1.8, '8FB05A'), GrandesFeuilles=(1.5, '7DB058'), GrandesFeuilles2=(1.5, '7DB058'),
                Cocotier1=(4., '7DB058'), Cocotier2=(4., '7DB058'), Cocotier3=(4., '7DB058'), Bananier=(3.4, '8CC152'), ArbreJungle1=(6.4, '5FA046'), ArbreJungle2=(6.4, '68AB4A'), GrandesFeuilles3=(1.8, '7DB058'))
CULTURES = dict(ble='EBCB74', vigne='A9C05E', lavande='B9A5DA')
COULEURS = lambda c: np.array(list(bytes.fromhex(c)), float)
entiers = lambda c: tuple(int(v) for v in c)
niveau = lambda y: entiers(np.interp(y, [a for a, _ in NIVEAUX], [COULEURS(b)[i] for _, b in NIVEAUX]) for i in range(3))


def enveloppe(P):
    """Contour convexe d'un nuage de points à plat."""
    P = sorted({(round(x, 3), round(y, 3)) for x, y in P}); tour = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    def demi(L):
        h = []
        for p in L:
            while len(h) > 1 and tour(h[-2], h[-1], p) <= 0: h.pop()
            h.append(p)
        return h[:-1]
    return demi(P) + demi(P[::-1]) if len(P) > 2 else P


def bords(c, h, m, saut=1.2, gras=5):
    """Assombrit le bord de tout ce qui dépasse de ses voisins."""
    g = minimum_filter(h, gras); c = c.copy(); b = m & (h - g > saut); c[b] = c[b] * .62; return c


class Feuille:
    """Le dessin d'une map, aux mesures du plan (voir carte_regles) : ce qui vient du jeu, en studs, est ramené à cette taille."""
    def __init__(s, nom, K, sur=2):
        s.K, s.cote, s.n = K, COTES[nom] / K[0], POINTS * sur; s.k = s.n / s.cote; q = (np.arange(s.n) + .5) / s.k - s.cote / 2; s.X, s.Z = np.meshgrid(q, q); s.C = np.empty((s.n, s.n, 3)); s.D = json.load(open(f'{BRUT}/{nom}/Controle.json'))

    def mettre(s, ou, teinte): s.C[ou] = COULEURS(teinte)
    def points(s, A): return [((x + s.cote / 2) * s.k, (z + s.cote / 2) * s.k) for x, z in A]
    def case(s, x, z): return (((z, x) + np.array(s.cote / 2)) * s.k).astype(int).clip(0, s.n - 1)

    def fiche(s, v, pied, **k):
        """Contour, hauteurs et dimensions d'un volume du jeu. pied(centre, i, j) : la hauteur du sol à cet endroit."""
        c, t, R = v.c / s.K, 2 * v.e / s.K[0], v.R; s8 = np.array([(i, j, h) for i in (-.5, .5) for j in (-.5, .5) for h in (-.5, .5)]) * 2 * v.e
        if v.forme == 'C': u = np.arange(16) * np.pi / 8; s8 = np.concatenate([np.stack([np.full(16, b * v.e[0]), np.cos(u) * v.e[1], np.sin(u) * v.e[2]], 1) for b in (-1, 1)])
        i, j = s.case(c[0], c[2]); sol = pied(c, i, j)
        if v.forme == 'S': r = v.e[0]; g = max(r * r - max(0, sol * s.K[1] - v.c[1]) ** 2, 0) ** .5; u = np.arange(20) * np.pi / 10; s8 = np.stack([np.cos(u) * g, np.where(u < 3, r, -r), np.sin(u) * g], 1)   # un rocher : le rond qui dépasse du sol
        V = (s8 @ R.T + v.c) / s.K; e = V.max(0) - V.min(0); return dict(A=enveloppe(V[:, [0, 2]]), bas=V[:, 1].min(), haut=V[:, 1].max(), e=e, mince=min(t[0], t[2]) if v.forme != 'C' else t[1], aire=e[0] * e[2], mat=v.mat, forme=v.forme, ou=(i, j), pied=sol, R=R, c=c, t=t, **k)

    def etages(s, *debuts):
        """Hauteur et emprise des volumes des modèles dont le nom commence ainsi."""
        from carte_controle import Volume
        L = [f for n, _, V in s.D['batiments'] if n.startswith(debuts) for c in V if len((f := s.fiche(Volume(c, n), lambda *_: 0.))['A']) > 2]; return s.calque(sorted(L, key=lambda f: f['haut']), lambda f: 0)[1:]

    def releve(s, pied, bois=(), peints=('Sol',)):
        """Tout ce qui se dresse, du plus bas au plus haut, puis les arbres. bois : arbres en plus, (objet, x, y, z, angle, échelle) en studs ; peints : débuts
        des noms des modèles déjà peints avec le sol."""
        from carte_controle import Volume
        (KX, _, KZ), L, arbres = s.K, [], []
        for nom, _, cols in s.D['batiments']:
            if not nom.startswith(peints): L += [(Volume(c, nom), 'mur', nom) for c in cols]
        for nom, x, y, z, a in s.D['poses']:
            if abs(z) > 480: continue   # le stand de tir, hors de la map
            if nom in FEUILLUS: arbres.append((x / KX, z / KZ, FEUILLUS[nom][0] / KX, FEUILLUS[nom][1])); continue
            L += [(Volume(c, nom, (x, y, z), a), 'objet', nom) for c in s.D['objets'][nom][1]]
        for nom, x, y, z, a, e in bois:
            if nom in FEUILLUS: arbres.append((x / KX, z / KZ, FEUILLUS[nom][0] * e / KX, FEUILLUS[nom][1]))
        fiches = [f for f in (s.fiche(v, pied, sorte=q, nom=nom) for v, q, nom in L) if len(f['A']) > 2]; fiches.sort(key=lambda f: f['haut']); return fiches, arbres

    def calque(s, liste, teinter):
        """Couleurs, hauteurs et emprise des volumes, du plus bas au plus haut."""
        c, h, m = Image.new('RGB', (s.n, s.n)), Image.new('F', (s.n, s.n), -50.), Image.new('L', (s.n, s.n)); dc, dh, dm = map(ImageDraw.Draw, (c, h, m))
        for f in liste:
            p = s.points(f['A']); dc.polygon(p, fill=teinter(f)); dh.polygon(p, fill=float(f['haut'])); dm.polygon(p, fill=255)
            if f['forme'] == 'R' and f['e'][1] > 2.4:   # marches
                lg = f['t'][2]
                for q in np.arange(-lg / 2 + 1.1, lg / 2 - .3, 1.35): a = np.array([(-f['t'][0] / 2 + .3, 0, q), (f['t'][0] / 2 - .3, 0, q)]) @ f['R'].T + f['c']; dc.line(s.points(a[:, [0, 2]]), fill=entiers(COULEURS(BORD)), width=3)
        return np.asarray(c, float), np.asarray(h), np.asarray(m) > 0

    def dresser(s, fiches, arbres, marchable, propres={}, voiles=()):
        """Peint par-dessus le sol ce qui s'y dresse. marchable(fiche) : on marche dessus, sa teinte dit sa hauteur ; propres : la teinte de tout un modèle ;
        voiles : (où, teinte), posés par-dessus tout."""
        toit = lambda f: f['forme'] == 'B' and f['e'][1] < 2.7 and f['bas'] > f['pied'] + 4.4 and f['aire'] > 14 and f['mince'] > 2.4
        def teinter(f):
            c = propres.get(f['nom'].replace('Bleus', '').replace('Rouges', ''))
            if c: return entiers(COULEURS(c))
            if f['forme'] == 'R': return entiers(COULEURS(MARCHE))
            if f['forme'] == 'S': return entiers(COULEURS(ROCHE))
            if f['sorte'] == 'objet': return entiers(COULEURS(CAISSE if f['aire'] > 2 else MUR))
            if marchable(f): return niveau(f['haut'])
            return entiers(COULEURS(MUR)) if f['mince'] < 2.7 or f['e'][1] < 2.7 and f['aire'] < 14 else niveau(f['haut'])

        C = s.C; bons = [f for f in fiches if f['e'][1] > 1.1 and f['haut'] > f['pied'] + 1.1 or toit(f)]; toits = [f for f in bons if toit(f)]; reste = [f for f in bons if not toit(f)]
        c, h, m = s.calque(reste, teinter); C[m] = bords(c, h, m)[m]; ct, ht, mt = s.calque(toits, teinter); ct = bords(ct, ht, mt); C[mt] = C[mt] * .34 + ct[mt] * .66
        dessus = [f for f in reste if mt[f['ou']] and f['haut'] > ht[f['ou']] + .8]; c, h, m = s.calque(dessus, teinter); C[m] = bords(c, h, m)[m]   # parapets, et ce qui est posé sur les toits
        for m, t in voiles: C[m] *= COULEURS(t) / 255
        im = Image.fromarray(C.clip(0, 255).astype('u1')); d = ImageDraw.Draw(im); o, k = s.cote / 2, s.k
        for x, z, r, t in arbres: p = lambda g: [(x - g + o) * k, (z - g + o) * k, (x + g + o) * k, (z + g + o) * k]; d.ellipse(p(r), fill=entiers(COULEURS(t) * .68)); d.ellipse(p(r - .42), fill=entiers(COULEURS(t)))
        return im.resize((POINTS, POINTS), Image.LANCZOS)


# ------------------------------------------------------------------ Port-Boulon
def port_boulon():
    """Le sol d'après port_plan : la cale et ses gradins, le quai de granit, la ville haute, la terre cuite du port de pêche, les pelouses."""
    import port_plan as P, port_decor as D
    f = Feuille('PortBoulon', (D.KX, D.KY, D.KZ)); X, Z, mettre = f.X, f.Z, f.mettre; a, v = np.abs(X), np.abs(Z); u = np.where(Z < 0, -X, X); eau = D.EAU / D.KY; dans = lambda r, e=0.: (u > r[0] - e) & (u < r[1] + e) & (v > r[2] - e) & (v < r[3] + e)
    h = D.hauteur_colline(X, v); mettre(slice(None), MER); loin = v > P.SUD
    for y, t in ((eau - 5, GUE), (eau, 'CDB78C'), (eau + 2.2, 'B7CE78'), (14, 'A3BF66'), (24, '92B05A')): mettre(loin & (h > y), t)
    mole, bassin = dans(P.MOLE), dans(P.BASSIN); terre = (a < P.COTE) & (v < P.SUD) & ~(bassin & ~mole) & ~dans(P.PLAGE) & ~dans(P.LANCEMENT); mettre(terre, SOL); mettre(bassin & ~mole, '6CB6D8')
    mettre(terre & (a < 103.4) & (v < 58.6), 'DDE1DE'); mettre(terre & (u < -84) & (v > 116), 'F0D2AC'); mettre(terre & (u > 107.6) & (v > 118) & (v < 208), 'CFDADF'); mettre(terre & (v > 208) & (u > -84), 'ECE6D8'); mettre(mole, 'DDD8CC'); mettre((a < 14) & (v > 37) & (v < P.SUD), 'FFF9E8')
    sable, pierre = np.array([P.pente_plage(x) for x in f.X[0]]), np.array([P.pente_lancement(x) for x in f.X[0]]); U = lambda L: np.where(Z < 0, L[::-1][None, :], L[None, :])
    m = dans(P.PLAGE) & (a < P.COTE); mettre(m & (U(sable) > eau), PLAGE); mettre(m & (U(sable) <= eau), GUE); m = dans(P.LANCEMENT) & (a < P.COTE); mettre(m & (U(pierre) > eau), 'C3CCD0'); mettre(m & (U(pierre) <= eau), GUE)
    for r in (P.VILLE, *P.AILES): mettre(dans(r), 'F3E0B6')
    mettre(dans(P.TERRASSE), 'F5E6C4'); mettre(dans(P.TALUS), 'B4CC74'); mettre(dans(P.TALUS) & (v > 211), 'A3BF66')
    for r in (*P.JARDINS, *P.SQUARES, P.JARDIN): mettre(dans(r), 'EFE6CC'); mettre(dans(r, -1.), 'C2D483')
    for r in (P.JARDIN_2, P.JARDIN_3): mettre(dans(r), 'EFE6CC'); mettre(dans(r, -1.), 'D3E09C' if r is P.JARDIN_2 else 'E1EAB6')     # plus c'est haut, plus c'est clair
    mettre(dans(P.SQUARES[0], -1.), 'D3E09C'); [(mettre(dans(r), BORD), mettre(dans(r, -.6), 'F3E0B6')) for r in (P.BELVEDERE, P.PROMENADE, P.BOULODROME)]; mettre(dans(P.ESTACADE), BORD); mettre(dans(P.ESTACADE, -.6), 'DDB987')
    mettre(dans(P.BOULES), 'B98A5C'); mettre(dans(P.BOULES, -.9), 'EBD49B')
    # la place du Boulon et la rose des vents
    for r, t in ((24.6, 'E0B46C'), (23.2, 'F3E0B6'), (14.6, 'D9A760'), (13.4, 'F8EBCB')): x, z = np.abs(u - P.PLACE[0]), np.abs(v - P.PLACE[1]); mettre((z < r * .866) & (x * .866 + z * .5 < r * .866), t)
    for r, t in ((.97, 'E0B46C'), (.85, 'F8EBCB')): mettre(np.hypot(u - P.ROSE[0], v - P.ROSE[1]) < P.ROSE[2] * r, t)
    # la cale : plus on descend, plus c'est sombre
    fond, haut = COULEURS('93A5AF'), COULEURS('D5DAD8'); q = np.clip((a - P.FOND_CALE) / (P.CALE[0] - P.FOND_CALE), 0, 1); m = (a < P.CALE[0]) & (v < P.CALE[1]); f.C[m] = (fond * (1 - q[..., None]) + haut * q[..., None])[m]
    for i, z in enumerate(P.GRADINS[:3]): mettre((v > z) & (v < P.GRADINS[i + 1]) & (a < P.FOND_CALE + (P.CALE[0] - P.FOND_CALE) * (i + 1) / 4), ('B4C0C5', 'C3CCCE', 'D2D8D7')[i])
    mettre((a > P.EPERON[0]) & (a < P.CALE[0]) & (v < P.EPERON[1]), SOL); cour = (a < 43.6) & (v > P.SUD) & (v < P.SUD + 22); mettre(cour, SOL)
    # les escaliers et les rampes : on voit d'un coup d'œil par où monter
    def montee(x0, x1, z0, z1, pas, trait, teinte, en_x=False): m = dans((x0, x1, z0, z1)); mettre(m, MARCHE); mettre(m & ((u - x0 if en_x else v - z0) % pas < trait), teinte)
    for x0, x1, *z in (P.GRAND_ESCALIER, P.PERRON): [montee(x0, x1, p, q, 2., .75, 'C9A878') for p, q in (z[:2], z[2:])]; mettre(dans((x0, x1, z[1], z[2])), 'F5E6C4')
    for x0, x1 in P.ESCALIERS_CALE: montee(x0, x1, P.PIED_CALE, P.TETE_CALE, 2., .75, 'C9A878')
    for q, en_x in (*((q[i], i) for q in (P.MARCHES_BELVEDERE, P.MARCHES_PROMENADE, P.MARCHES_BOULODROME) for i in (0, 1)), *((q, 0) for q in (*P.MARCHES_BASSIN, *P.MARCHES_ESTACADE)), (P.MARCHES_JARDIN[0], 0), (P.MARCHES_JARDIN[1], 1)): montee(*q, 2., .75, 'C9A878', en_x)
    for (x0, x1, z0, z1, z2), dehors in ((P.RAMPE_EST, 1), (P.RAMPE_OUEST, 0)): montee(x0, x1, z0, z1, 6., 3., 'EBD8B2'); mettre(dans((x0, x1, z1, z2)), 'F3E0B6'); q = (x0, x1)[dehors]; mettre(dans((q - 1.1 * dehors, q + 1.1 * (1 - dehors), z0, z2)), BORD)
    # la hauteur du sol, d'après les volumes des sols
    H = f.etages('Sol')[0]
    return f.dresser(*f.releve(lambda c, i, j: float(H[i, j]), D.village() + [(n, -x, y, -z, g, e) for n, x, y, z, g, e in D.village()]), lambda q: q['nom'].startswith('Murailles') and q['mince'] > 2, dict(Ferry='FFFFFF', Carcasse='C98F52', Grue='EDBB3A', Kiosque='E0A93C', Massifs='A3BF66'),
                     [(cour & (Z > 0), 'A6CBFF'), (cour & (Z < 0), 'FFB0A2')])


# ------------------------------------------------------------------ les îles
class Relief:
    """Le sol d'une île, lu dans son module de terrain T : H, la hauteur partout ; sec, au-dessus de la plage ; loin, derrière la crête. Le relief est doux :
    une grille quatre fois moins serrée que le dessin suffit."""
    def __init__(s, f, T):
        gros = f.n // 4; g = (np.arange(gros) + .5) / gros * f.cote - f.cote / 2; s.x, s.z = np.meshgrid(g, g); s.f = f; h = T.hauteur(s.x, s.z); s.H = s.lisse(h); gz, gx = np.gradient(h, f.cote / gros)
        s.raide, s.vert, s.loin, s.route = s.lisse(np.hypot(gx, gz)) > .8, s.lisse(T.verdure(s.x, s.z)), np.abs(f.Z) > T.pied_crete(f.X) + 1, s.lisse(T.aux_routes(s.x, s.z)) < 0; s.ombre = 1 + s.lisse(np.clip((gx + gz) * .42, -.14, .14)); s.EAU = f.D['regles']['EAU'] / f.K[1]; s.terre = s.H > s.EAU; s.sec = s.H > s.EAU + 2.2

    def lisse(s, q): return np.asarray(Image.fromarray(q.astype('f4')).resize((s.f.n, s.f.n), Image.BICUBIC))

    def peindre(s, clair='DDE0A2', vert='C2D483'):
        """La mer et ses hauts-fonds, la plage, la terre et l'herbe, les bois derrière la crête."""
        m, H, sec, bois = s.f.mettre, s.H, s.sec, s.terre & s.loin; m(~s.terre, MER); m(~s.terre & (H > s.EAU - 3), GUE); m(s.terre, PLAGE); m(sec, SOL); m(sec & (s.vert > .42), clair); m(sec & (s.vert > .8), vert)
        m(bois, 'B7CE78'); m(bois & (H > 14), 'A3BF66'); m(bois & (H > 22), '92B05A'); m(s.terre & s.raide & (s.loin | (H < 3)), 'CDB78C')

    def ombrer(s): s.f.C[s.terre] *= s.ombre[s.terre][:, None]      # les collines : clair au nord-ouest, sombre au sud-est


def camp(f, T, ou=None):
    """Le sol des deux camps, à la couleur de leur équipe."""
    _, x1, z0, z1 = T.CAMP; zs = np.abs(f.Z); cour = (np.abs(f.X) < x1) & (zs > z0 + 1) & (zs < z1); f.mettre(cour & (f.Z > 0), BLEU); f.mettre(cour & (f.Z < 0), ROUGE)


def fort_fracas():
    """Fort-Fracas, d'après fort_terrain : le relief, les routes, la verdure, les champs."""
    import fort_terrain as T, fort_decor as F
    f = Feuille('FortFracas', F.K); r = Relief(f, T); X, Z, mettre, H = f.X, f.Z, f.mettre, r.H; zs = np.abs(Z); u, v = np.where(Z < 0, -X, X), zs; r.peindre()
    for nom, x0, x1, z0, z1 in T.CHAMPS: mettre((u > x0) & (u < x1) & (v > z0) & (v < z1), CULTURES[nom])
    r.ombrer(); mettre(r.route & r.sec & ~r.loin, 'FFF9E8'); mettre((r.lisse(T.aux_routes(r.x, r.z, True)) < 0) & r.sec & ~r.loin, 'D9B98A')
    x0, x1, z0, z1 = T.GRANDE_PLACE; mettre((u > x0) & (u < x1) & (v > z0) & (v < z1), 'E6CB9C'); mettre(np.hypot(X, zs - (z0 + z1) / 2) < 12, SOL)
    camp(f, T); mettre((np.abs(X) < 34) & (np.abs(Z) < 34), 'F3E2BC'); fort = F.PLACES['Fort'][1]
    bois = [(n, sg * x, y, sg * z, a, e) for n, x, y, z, a, e in F.bois() for sg in (1, -1)]
    return f.dresser(*f.releve(lambda c, i, j: T.H0 + fort if abs(c[0]) < 50 and abs(c[2]) < 44 else float(H[i, j]), bois), lambda q: q['mat'] == 'Cobblestone' or min(abs(q['haut'] - fort - y) for y in (T.H0, T.H1, T.H2)) < .35)   # éboulis, remparts et terrasses : on y marche


def mont_boucan():
    """Mont-Boucan, d'après boucan_terrain. Le volcan et le massif sont peints ici : leurs étages, leurs passages, la lave et la cascade."""
    import boucan_terrain as T, boucan_decor as F
    from boucan_volcan import suivant, COULEES
    f = Feuille('MontBoucan', F.K); r = Relief(f, T); X, Z, C, mettre, H = f.X, f.Z, f.C, f.mettre, r.H; R = np.hypot(X, Z); u, v = np.where(Z < 0, -X, X), np.abs(Z); r.peindre('D3DE93', 'AFD06C'); r.ombrer(); mettre(r.route & r.sec & ~r.loin, 'F4DDB0'); camp(f, T)
    # le volcan : la corniche et la galerie se marchent, le reste est une muraille ; ses passages couverts se voient au travers
    mur = lambda h, y: np.where(h > y, 50., h)      # une muraille d'un seul tenant : ses blocs ne se voient pas
    h, m = f.etages('Volcan'); h = mur(h, 19); dehors = np.where(R > 47, 1, -1); soleil = -(X + Z) / np.maximum(R, 1) / 2 ** .5 * dehors; c = np.where((h < 19)[..., None], COULEURS('E3C29B'), COULEURS('8A5F4C') * (1 + .30 * soleil)[..., None]); mettre(R < T.R_FOND + .5, 'DDD2C8'); C[m] = bords(c, h, m)[m]; long = lambda a: (np.abs(suivant(X, Z, a)[0]), np.abs(suivant(X, Z, a)[1]))
    for a, l, p, g in ((T.TUNNEL, T.LARGE_TUNNEL, T.R_FOND, T.R_PIED), (T.GROTTE, T.LARGE_GROTTE, T.R_GALERIE, T.R_CORNICHE), (T.PORTE_PONT, T.LARGE_GROTTE, T.R_GALERIE, T.R_CORNICHE)): d, e = long(a); o = (d > p) & (d < g) & (e < l); C[o] = C[o] * .35 + COULEURS('F1E0C8') * .65
    a0, a1 = T.LAVE; pont_ = (long(T.TUNNEL)[1] < 5.2) | (long(T.BRECHE)[1] < 5.2); d, e = long(T.COULEE)
    for ecart, t in ((.9, 'A8401F'), (0., 'FF9A2E')): mettre((R > a0 - ecart) & (R < a1 + ecart) & ~pont_ | (d > a1) & (d < 36) & (e < 2.6 + ecart), t); [mettre((g[0] > 40) & (g[0] < 67) & (g[1] < 2.8 + ecart), t) for g in map(long, COULEES)]
    mettre(R < 7.4, 'F0C467'); mettre(R < 5.4, '8D7A72'); mettre(R < 3., 'F0C467')
    # le massif : son plateau d'herbe, le ruisseau et la chute
    h, m = f.etages('Massif'); h = mur(h, T.PLATEAU + 1.2); vague = r.lisse(T.jumelle(lambda a, b: 5 * T.brume(a, b, 17, 5) + 2 * T.brume(a, b, 7, 6), r.x, r.z)); m &= T.rect(u, v, 120, 197, 25, 83) + vague < 9; c = np.where((h < 49)[..., None], COULEURS('93BF5C'), COULEURS('8F7B66')); C[m] = bords(c, h, m)[m]; x, z, l = T.CHUTE; mettre((u > x) & (u < 158) & (np.abs(v - z) < 2.4), '9ED4EE'); mettre((u > x - 5) & (u < x + 1.5) & (np.abs(v - z) < l), 'FFFFFF')
    return f.dresser(*f.releve(lambda c, i, j: float(H[i, j]), [(n, x, y, z, a, e) for n, x, y, z, a, e in F.alentours()], ('Sol', 'Volcan', 'Massif')), lambda q: q['nom'] == 'Temple' or q['mat'] == 'WoodPlanks', dict(Epave='F0B23C'), [(np.hypot(u - T.PLACES['Baobab'][0], v - T.PLACES['Baobab'][2]) + vague < 14, 'A9DC86')])     # l'arbre géant couvre son balcon


DESSINS = dict(PortBoulon=port_boulon, FortFracas=fort_fracas, MontBoucan=mont_boucan)

if __name__ == '__main__': nom = next((a for a in sys.argv[1:] if a in DESSINS), 'PortBoulon'); f = next((a for a in sys.argv[1:] if a.endswith('.png')), f'{BRUT}/{nom}/Plan.png'); im = DESSINS[nom](); im.save(f); print('PLAN', nom, im.size, f)
