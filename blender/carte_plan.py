"""Plan d'une map vue de dessus, pour la mini-carte : 1024 points de côté, le nord en haut.
Lancer : python carte_plan.py [PortBoulon|FortFracas] [sortie.png]      -> sortie/carte/brut/<map>/Plan.png

Mer bleue, sol crème, murs bruns, caisses plus claires, étages et toits en voile ocre. Port-Boulon est dessiné à partir de ses volumes de
collision ; Fort-Fracas, tout en relief, à partir de son terrain, de ses routes et de ses volumes, plus foncés à mesure qu'ils montent."""
import os, sys, json
import numpy as np
from scipy.ndimage import minimum_filter
from PIL import Image, ImageDraw, ImageFilter
from carte_regles import K

ICI = os.path.dirname(os.path.abspath(__file__)); BRUT = os.path.join(ICI, '..', 'sortie', 'carte', 'brut')
COTES = dict(PortBoulon=384, FortFracas=960)   # studs couverts par chaque dessin
POINTS = 1024
MER, SOL, CALE, GRADIN, MUR, CAISSE, TOIT, BORD, NAVIRE, PONT, CONTOUR = '5BA9CF', 'F6EBD0', 'A9B8C0', 'BFC9CC', '7A4F38', 'C99A62', 'E9C58C', '9A6B46', '2F8F93', 'EFE0C2', '4A2E22'
PLAGE, HERBE, BLEU, ROUGE, MARCHE, ROCHE = 'EAD7A2', 'A8C46A', 'BCD5F3', 'F3C1B8', 'FBF1DA', 'B5A588'
hexa = lambda c, a=255: (*bytes.fromhex(c), a)


def coins(v):
    f, _, x, y, z, a, b, c, *R = v; R = np.array(R, float).reshape(3, 3) if R else np.eye(3); s = np.array([(i, j, k) for i in (-.5, .5) for j in (-.5, .5) for k in (-.5, .5)]) * (a, b, c); return s @ R.T + (x, y, z)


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


def port_boulon():
    """Tout se fait ici avec les mesures du plan (voir carte_regles) : les volumes du jeu, en studs, sont ramenés à cette taille."""
    demi, ech, sur = round(COTES['PortBoulon'] / 2 / K[0]), 4, 3   # demi-étendue, points par unité, suréchantillonnage
    brut = json.load(open(f'{BRUT}/PortBoulon/Plan.json'))['collisions']; V = [coins(v) / K for v in brut]; rampe = np.array([v[0] == 'R' for v in brut]); k = ech * sur; W = H = 2 * demi * k; im = Image.new('RGBA', (W, H), hexa(MER)); pt = lambda P: [((x + demi) * k, (z + demi) * k) for x, z in enveloppe(P[:, [0, 2]])]
    def couche(choix, teinte, trait=None, gras=0, a=255):
        c = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
        for P in choix:
            q = pt(P)
            if len(q) > 2: d.polygon(q, fill=hexa(teinte))
        if trait:
            m = np.asarray(c)[..., 3] > 0; g = np.asarray(Image.fromarray(m.astype('u1') * 255).filter(ImageFilter.MinFilter(2 * gras + 1))) > 0; A = np.asarray(c).copy(); A[m & ~g] = hexa(trait); c = Image.fromarray(A)
        if a < 255: A = np.asarray(c).copy(); A[..., 3] = A[..., 3].astype(float) * a / 255; c = Image.fromarray(A)
        im.alpha_composite(c)
    haut, bas = np.array([P[:, 1].max() for P in V]), np.array([P[:, 1].min() for P in V]); e = np.array([P.max(0) - P.min(0) for P in V]); aire = e[:, 0] * e[:, 2]; c = np.array([P.mean(0) for P in V]); tri = lambda m: [V[i] for i in np.nonzero(m)[0]]
    d = ImageDraw.Draw(im); cadre = lambda x0, x1, z0, z1, t: d.rectangle([(x0 + demi) * k, (z0 + demi) * k, (x1 + demi) * k, (z1 + demi) * k], fill=hexa(t))
    for s in (-1, 1): cadre(-100, 100, *sorted((s * 99, s * 128)), PLAGE); cadre(-94, 94, *sorted((s * 110, s * 128)), HERBE)
    navire = (abs(c[:, 0]) < 48) & (abs(c[:, 2]) < 10.5) & (haut > -6)
    couche(tri((haut < -12)), CALE); couche(tri((haut < -3) & (haut > -12)), GRADIN); couche(tri((abs(haut) < 1.0) & (aire > 6) & ~navire), SOL)
    couche(tri(navire & (haut < 6) & (aire > 12)), PONT, NAVIRE, 5); couche(tri(navire & (haut >= 6) & (aire > 8)), 'FFFFFF', NAVIRE, 4)
    cadre(-43, 43, 98, 117.5, BLEU); cadre(-43, 43, -117.5, -98, ROUGE)
    haute = e[:, 1] > 1.3; large = (np.minimum(e[:, 0], e[:, 2]) > 4.2) & (aire > 60) & (haut > 9); dalle = (aire > 24) & (e[:, 1] < 2.6) & (haut > 6) & ~navire; mince = np.minimum(e[:, 0], e[:, 2]) > .5
    couche(tri(haute & (bas < 5) & (haut > .8) & (haut < 6.5) & ~navire & (aire > 1.2)), CAISSE, BORD, 3); couche(tri(dalle & ~rampe), TOIT, BORD, 4, 150); couche(tri(haute & (haut >= 6.5) & (bas < 4) & mince & ~navire & ~dalle & ~large & ~rampe), MUR, CONTOUR, 2); couche(tri(large & ~dalle & ~navire & ~rampe), TOIT, CONTOUR, 5)
    m = rampe & (e[:, 1] > 3); couche(tri(m), MARCHE, BORD, 4); d = ImageDraw.Draw(im)
    for i in np.nonzero(m)[0]:   # marches
        a, b = V[i].min(0), V[i].max(0); long = 0 if e[i, 0] > e[i, 2] else 2
        for q in np.arange(a[long] + 1.2, b[long] - .4, 1.4): u = [(a[0] + .4, q), (b[0] - .4, q)] if long else [(q, a[2] + .4), (q, b[2] - .4)]; d.line([((x + demi) * k, (z + demi) * k) for x, z in u], fill=hexa(BORD), width=4)
    return im.convert('RGB').resize((POINTS, POINTS), Image.LANCZOS)


# ------------------------------------------------------------------ Fort-Fracas
NIVEAUX = [(0, 'F6EBD0'), (6, 'F3E2BC'), (14, 'EFD3A0'), (24, 'E2BC85'), (34, 'CF9F66'), (44, 'BF8A54')]   # hauteur d'un sol ou d'un toit -> teinte
FEUILLUS = dict(Olivier=(3.4, '8FB05A'), Olivier2=(3.2, '8FB05A'), Cypres=(1.9, '5E8E4A'), Pin=(3.6, '6F9E50'), Palmier=(3.6, '7DB058'), PalmierHaut=(3.6, '7DB058'), Buisson=(1.8, '8FB05A'), GrandesFeuilles=(1.5, '7DB058'), GrandesFeuilles2=(1.5, '7DB058'))
CULTURES = dict(ble='EBCB74', vigne='A9C05E', lavande='B9A5DA')
COULEURS = lambda c: np.array(list(bytes.fromhex(c)), float)


def fort_fracas():
    """Tout se fait ici avec les mesures du plan (voir fort_regles) : ce qui vient du jeu, en studs, est ramené à cette taille."""
    import fort_terrain as T, fort_decor as F
    (KX, KY, KZ), sur = F.K, 2; cote = COTES['FortFracas'] / KX; n = POINTS * sur; k = n / cote; q = (np.arange(n) + .5) / k - cote / 2; X, Z = np.meshgrid(q, q); zs = np.abs(Z); D = json.load(open(f'{BRUT}/FortFracas/Controle.json')); EAU = D['regles']['EAU'] / KY
    gros = n // 4; g = (np.arange(gros) + .5) / gros * cote - cote / 2; x, z = np.meshgrid(g, g); lisse = lambda f: np.asarray(Image.fromarray(f.astype('f4')).resize((n, n), Image.BICUBIC))   # le relief est doux : une grille quatre fois moins serrée suffit
    h = T.hauteur(x, z); H = lisse(h); gz, gx = np.gradient(h, cote / gros); raide, vert, loin = lisse(np.hypot(gx, gz)) > .8, lisse(T.verdure(x, z)), zs > T.pied_crete(X) + 1; route, rue = lisse(T.aux_routes(x, z)) < 0, lisse(T.aux_routes(x, z, True)) < 0; C = np.empty((n, n, 3)); mettre = lambda m, c: C.__setitem__(m, COULEURS(c)); u, v = np.where(Z < 0, -X, X), zs
    mettre(H <= EAU, MER); mettre((H <= EAU) & (H > EAU - 3), '8CCBE2'); terre = H > EAU; mettre(terre, PLAGE); sec = terre & (H > EAU + 2.2); mettre(sec, SOL); mettre(sec & (vert > .42), 'DDE0A2'); mettre(sec & (vert > .8), 'C2D483')
    mettre(terre & loin, 'B7CE78'); mettre(terre & loin & (H > 14), 'A3BF66'); mettre(terre & loin & (H > 22), '92B05A'); mettre(terre & raide & (loin | (H < 3)), 'CDB78C')
    for nom, x0, x1, z0, z1 in T.CHAMPS: mettre((u > x0) & (u < x1) & (v > z0) & (v < z1), CULTURES[nom])
    C[terre] *= (1 + lisse(np.clip((gx + gz) * .42, -.14, .14)))[terre][:, None]   # les collines : clair au nord-ouest, sombre au sud-est
    mettre(route & sec & ~loin, 'FFF9E8'); mettre(rue & sec & ~loin, 'D9B98A')
    x0, x1, z0, z1 = T.GRANDE_PLACE; mettre((u > x0) & (u < x1) & (v > z0) & (v < z1), 'E6CB9C'); mettre(np.hypot(X, zs - (z0 + z1) / 2) < 12, 'F6EBD0')
    _, x1, z0, z1 = T.CAMP; cour = (np.abs(X) < x1) & (zs > z0 + 1) & (zs < z1); mettre(cour & (Z > 0), BLEU); mettre(cour & (Z < 0), ROUGE); mettre((np.abs(X) < 34) & (np.abs(Z) < 34), 'F3E2BC'); fort = F.PLACES['Fort'][1]

    # volumes : (contour, dessous, dessus, dimensions, sorte)
    from carte_controle import Volume
    L = []
    for nom, _, cols in D['batiments']:
        if not nom.startswith('Sol'): L += [(Volume(c, nom), 'mur') for c in cols]
    arbres = []
    for nom, x, y, z, a in D['poses']:
        if abs(z) > 480: continue   # le stand de tir, hors de la map
        if nom in FEUILLUS: arbres.append((x / KX, z / KZ, FEUILLUS[nom][0] / KX, FEUILLUS[nom][1])); continue
        L += [(Volume(c, nom, (x, y, z), a), 'objet') for c in D['objets'][nom][1]]
    for nom, x, y, z, a, e in F.bois():
        if nom in FEUILLUS: arbres += [(sg * x / KX, sg * z / KZ, FEUILLUS[nom][0] * e / KX, FEUILLUS[nom][1]) for sg in (1, -1)]
    pt = lambda A: [((x + cote / 2) * k, (z + cote / 2) * k) for x, z in A]
    fiches = []
    for v, sorte in L:
        forme, c, t, R = v.forme, v.c / F.K, 2 * v.e / KX, v.R; s8 = np.array([(i, j, h) for i in (-.5, .5) for j in (-.5, .5) for h in (-.5, .5)]) * 2 * v.e
        if forme == 'C': u = np.arange(16) * np.pi / 8; s8 = np.concatenate([np.stack([np.full(16, b * v.e[0]), np.cos(u) * v.e[1], np.sin(u) * v.e[2]], 1) for b in (-1, 1)])
        i, j = (((c[2], c[0]) + np.array(cote / 2)) * k).astype(int).clip(0, n - 1); pied = T.H0 + fort if abs(c[0]) < 50 and abs(c[2]) < 44 else float(H[i, j])
        if forme == 'S': r = v.e[0]; g = max(r * r - max(0, pied * F.K[1] - v.c[1]) ** 2, 0) ** .5; u = np.arange(20) * np.pi / 10; s8 = np.stack([np.cos(u) * g, np.where(u < 3, r, -r), np.sin(u) * g], 1)   # un rocher : le rond qui dépasse du sol
        V = (s8 @ R.T + v.c) / F.K; A = enveloppe(V[:, [0, 2]]); bas, haut = V[:, 1].min(), V[:, 1].max(); e = V.max(0) - V.min(0)
        if len(A) > 2: fiches.append(dict(A=A, bas=bas, haut=haut, e=e, mince=min(t[0], t[2]) if forme != 'C' else t[1], aire=e[0] * e[2], mat=v.mat, sorte=sorte, forme=forme, ou=(i, j), pied=pied, R=R, c=c, t=t))
    fiches.sort(key=lambda f: f['haut'])
    niveau = lambda y: tuple(int(v) for v in [np.interp(y, [a for a, _ in NIVEAUX], [COULEURS(b)[i] for _, b in NIVEAUX]) for i in range(3)])
    toit = lambda f: f['forme'] == 'B' and f['e'][1] < 2.7 and f['bas'] > f['pied'] + 4.4 and f['aire'] > 14 and f['mince'] > 2.4

    def teinter(f):
        if f['forme'] == 'R': return tuple(COULEURS(MARCHE).astype(int))
        if f['forme'] == 'S': return tuple(COULEURS(ROCHE).astype(int))
        if f['sorte'] == 'objet': return tuple(COULEURS(CAISSE if f['aire'] > 2 else MUR).astype(int))
        if f['mat'] == 'Cobblestone' or min(abs(f['haut'] - fort - y) for y in (T.H0, T.H1, T.H2)) < .35: return niveau(f['haut'])   # éboulis, remparts et terrasses : on y marche
        return tuple(COULEURS(MUR).astype(int)) if f['mince'] < 2.7 or f['e'][1] < 2.7 and f['aire'] < 14 else niveau(f['haut'])

    def calque(liste):
        """Couleurs, hauteurs et emprise des volumes, du plus bas au plus haut."""
        c, h, m = Image.new('RGB', (n, n)), Image.new('F', (n, n), -50.), Image.new('L', (n, n)); dc, dh, dm = map(ImageDraw.Draw, (c, h, m))
        for f in liste:
            p = pt(f['A']); dc.polygon(p, fill=teinter(f)); dh.polygon(p, fill=float(f['haut'])); dm.polygon(p, fill=255)
            if f['forme'] == 'R' and f['e'][1] > 2.4:   # marches
                lg = f['t'][2]
                for q in np.arange(-lg / 2 + 1.1, lg / 2 - .3, 1.35): a = np.array([(-f['t'][0] / 2 + .3, 0, q), (f['t'][0] / 2 - .3, 0, q)]) @ f['R'].T + f['c']; dc.line(pt(a[:, [0, 2]]), fill=tuple(COULEURS(BORD).astype(int)), width=3)
        return np.asarray(c, float), np.asarray(h), np.asarray(m) > 0

    def bords(c, h, m, saut=1.2, gras=5):
        """Assombrit le bord de tout ce qui dépasse de ses voisins."""
        g = minimum_filter(h, gras); c = c.copy(); b = m & (h - g > saut); c[b] = c[b] * .62; return c

    bons = [f for f in fiches if f['e'][1] > 1.1 and f['haut'] > f['pied'] + 1.1 or toit(f)]; toits = [f for f in bons if toit(f)]; reste = [f for f in bons if not toit(f)]
    c, h, m = calque(reste); C[m] = bords(c, h, m)[m]; ct, ht, mt = calque(toits); ct = bords(ct, ht, mt); C[mt] = C[mt] * .34 + ct[mt] * .66
    dessus = [f for f in reste if mt[f['ou']] and f['haut'] > ht[f['ou']] + .8]; c, h, m = calque(dessus); C[m] = bords(c, h, m)[m]   # parapets, et ce qui est posé sur les toits
    im = Image.fromarray(C.clip(0, 255).astype('u1')); d = ImageDraw.Draw(im)
    for x, z, r, t in arbres: p = lambda g: [(x - g + cote / 2) * k, (z - g + cote / 2) * k, (x + g + cote / 2) * k, (z + g + cote / 2) * k]; d.ellipse(p(r), fill=tuple((COULEURS(t) * .68).astype(int))); d.ellipse(p(r - .42), fill=tuple(COULEURS(t).astype(int)))
    return im.resize((POINTS, POINTS), Image.LANCZOS)


DESSINS = dict(PortBoulon=port_boulon, FortFracas=fort_fracas)

if __name__ == '__main__': nom = next((a for a in sys.argv[1:] if a in DESSINS), 'PortBoulon'); f = next((a for a in sys.argv[1:] if a.endswith('.png')), f'{BRUT}/{nom}/Plan.png'); im = DESSINS[nom](); im.save(f); print('PLAN', nom, im.size, f)
