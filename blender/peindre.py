"""Étape 2 : peint les 5 styles originaux à partir des masques.  python peindre.py <dossier> <Nom> [style...]"""
import sys, json, glob, os
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

ROLES_METAL = {'Medaillon': {'C9713F': 0, 'C4D0DA': 1}, 'Fanfare': {'E0A63A': 0}, 'Scaphandre': {'C9713F': 0, 'E0A63A': 1}}  # armes surtout en métal
BONBONS = ['FF4D6D', 'FFD23F', '3EC1D3', '7ED957', 'A06CD5']
PALETTES = {'OrRoyal': ['F6B73C', 'B00F2E', 'FFE0A0', '15131A', 'D4202F'], 'Reveillon': ['D3122A', 'F6F3EE', '0E7A3B', 'F2A92E', 'D3122A'],
            'Magma': ['FF5A00', 'FFC02E', '2B2629', 'C41E05', 'FF8A1F'], 'Galaxie': ['FF4FD8', '19D3E6', '5B1FA8', 'C7A4FF', '8FD8FF']}
PAGES = {'OrRoyal': 'FBEFC9', 'Reveillon': 'F7F4EE', 'Magma': '2E211D', 'Galaxie': '1A1440'}
STYLES = ['Classique', 'OrRoyal', 'Reveillon', 'Magma', 'Galaxie']


def lin(h):
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4).astype(np.float32)


def srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)


def lisser(x, a, b): return np.clip((x - a) / (b - a), 0, 1) if a != b else (x > a) * 1.


def mix(a, b, t):
    t = np.asarray(t, np.float32)
    return a + (b - a) * (t[:, None] if t.ndim else t)


def hacher(i, g=0):
    i = i.astype(np.int64)
    h = (i[:, 0] * 73856093) ^ (i[:, 1] * 19349663) ^ (i[:, 2] * 83492791) ^ (g * 2654435761)
    h = (h ^ (h >> 13)) * 1274126177
    return ((h ^ (h >> 16)) & 0xFFFF).astype(np.float32) / 65535


def bruit(P, ech, octaves=4, etire=(1, 1, 1), g=0):
    r, amp, tot = 0, 1., 0.
    for o in range(octaves):
        q = P * np.array(etire, np.float32) * ech * 2 ** o + 31.7 * (o + g)
        i = np.floor(q); f = q - i; f = f * f * (3 - 2 * f); v = 0
        for c in range(8):
            d = np.array([c & 1, c >> 1 & 1, c >> 2 & 1])
            v = v + hacher(i + d, g + o) * np.prod(np.where(d, f, 1 - f), axis=1)
        r = r + v * amp; tot += amp; amp *= .5
    return (r / tot).astype(np.float32)


def plan(P, N):
    """Coordonnées à plat selon l'orientation de la surface."""
    a = np.abs(N); k = np.argmax(a, axis=1)
    u = np.where(k == 1, P[:, 0], P[:, 1]); v = np.where(k == 2, P[:, 0], P[:, 2])
    return u, v


def arabesque(u, v, t=.46):
    """Volutes gravées : une spirale par case, en miroir une case sur deux."""
    i, j = np.floor(u / t), np.floor(v / t)
    x, y = (u / t - i - .5) * np.where(i % 2, 1, -1), (v / t - j - .5) * np.where(j % 2, 1, -1)
    r, a = np.hypot(x, y) + 1e-6, np.arctan2(y, x) / (2 * np.pi)
    s = np.abs((r * 5.2 - a) % 1 - .5) * 2
    trait = lisser(s, .62, .8) * lisser(r, .5, .46)
    coin = np.hypot(np.abs(x) - .5, np.abs(y) - .5)
    return np.maximum(trait, np.maximum(lisser(np.abs(coin - .17), .035, .018), lisser(coin, .075, .055)))


def flocons(u, v, t=.44, g=0):
    q = np.stack([np.floor(u / t), np.floor(v / t), np.zeros_like(u)], 1)
    dx, dy, ta = hacher(q, 1 + g), hacher(q, 2 + g), hacher(q, 3 + g)
    x, y = u / t - q[:, 0] - .5 - (dx - .5) * .3, v / t - q[:, 1] - .5 - (dy - .5) * .3
    R = .2 + .16 * ta; r = np.hypot(x, y); a = np.arctan2(y, x) + dx * 3
    a = np.abs((a + np.pi / 6) % (np.pi / 3) - np.pi / 6); X, Y = r * np.cos(a), r * np.sin(a)
    m = (Y < .017) & (X < R)
    for p, l in ((.45, .34), (.72, .24)):
        m |= (np.abs((X - R * p) - Y / np.sqrt(3)) < .016) & (Y < R * l)
    return (m & (ta > .25)).astype(np.float32)


def fissures(P, ech, g=0):
    q = P * ech + (bruit(P, ech * 1.4, 3, g=g)[:, None] - .5) * 1.1
    lo, hi = np.floor(q.min(0)) - 1, np.ceil(q.max(0)) + 2
    G = np.stack(np.meshgrid(*[np.arange(a, b) for a, b in zip(lo, hi)], indexing='ij'), -1).reshape(-1, 3)
    pts = G + np.stack([hacher(G, 5 + g), hacher(G, 6 + g), hacher(G, 7 + g)], 1)
    d, _ = cKDTree(pts).query(q, k=2, workers=1)
    return (d[:, 1] - d[:, 0]).astype(np.float32)


def etoiles(P, t, prob, taille, g):
    q = P / t; i = np.floor(q)
    c = i + .25 + .5 * np.stack([hacher(i, g), hacher(i, g + 1), hacher(i, g + 2)], 1)
    return lisser(np.linalg.norm(q - c, axis=1), taille, taille * .3) * (hacher(i, g + 3) < prob)


def degrade(t, *couleurs):
    c = np.stack([lin(x) for x in couleurs]); t = np.clip(t, 0, 1) * (len(c) - 1); i = np.minimum(t.astype(int), len(c) - 2)
    return c[i] + (c[i + 1] - c[i]) * (t - i)[:, None]


def peindre(nom, piece, d, noms, style):
    H, W = d['I'].shape
    P, N = d['P'].reshape(-1, 3).astype(np.float32), d['N'].reshape(-1, 3).astype(np.float32)
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-6
    plein = np.abs(d['P'].reshape(-1, 3)).sum(1) > 0
    I = np.clip(d['I'].ravel(), 0, len(noms) - 1)
    arete = lisser(d['E'].ravel(), .985, .86); creux = 1 - lisser(d['AO'].ravel(), .22, .92)
    n = len(P); col, met, rug = np.zeros((n, 3), np.float32), np.zeros(n, np.float32), np.full(n, .5, np.float32)
    # rôle de chaque peinture : la plus étendue = principale, puis secondaire, puis accents
    aires = sorted(((np.count_nonzero((I == k) & plein), k) for k, m in enumerate(noms) if m.startswith('peinture')), reverse=True)
    role = {k: min(r, 2) for r, (_, k) in enumerate(aires)}
    gants, bijou, deco = nom.startswith('Gant'), nom == 'Medaillon', piece == 'Deco'

    for k, m in enumerate(noms):
        s = (I == k) & plein
        if not s.any(): continue
        genre, c = m.split('.')[0].split('_'); base = lin(c); p, nn = P[s], N[s]; e, cr = arete[s], creux[s]
        dess = lisser(nn[:, 2], -1, 1); u, v = plan(p, nn); q = role.get(k, 2) if genre == 'peinture' else -1
        if genre == 'metal' and nom in ROLES_METAL: q = ROLES_METAL[nom].get(c, -1)
        gros = bruit(p, 2.2, 3); fin = bruit(p, 14, 3); brosse = bruit(p, 6, 5, (6, .35, 6))
        ones = np.ones(len(p), np.float32); lueur = genre in ('lueur', 'cristal')

        def metal(h, poli=.0, usure=.85):
            b = lin(h); x = mix(b * .78 * ones[:, None], b, lisser(brosse, .3, .7))
            x = mix(x, np.minimum(b * 1.45 + .06, 1), e * usure)
            return x, ones, .2 + .2 * lisser(brosse, .3, .7) - poli
        def laque(h, usure=True, brillant=.0):
            b = lin(h); x = mix(b * .86 * ones[:, None], b, lisser(gros, .35, .7)); x = mix(x, np.minimum(b * 1.5 + .06, 1), e * .75)
            z = np.zeros(len(p), np.float32)
            if usure:
                z = lisser(e, .35, .8) * lisser(bruit(p, 9, 5), .52, .6)
                z = np.maximum(z, .5 * lisser(bruit(p, 5, 6, (1, .12, 9), 3), .71, .75))
                x = mix(x, lin('CCCCD2'), z)
            return x, z, .28 + .14 * fin - brillant
        def mat(h, f=.5):
            b = lin(h); g = bruit(p, 45, 2); x = mix(b * ones[:, None], b * .4, lisser(g, .3, .7) * f)
            return mix(x, np.minimum(b * 1.6 + .04, 1), e * .5), 0 * ones, .62 + .2 * g
        def bois(h):
            b = lin(h); g = bruit(p, 3, 6, (7, .7, 7)); g2 = np.sin((p[:, 2] * 26 + gros * 16)) * .5 + .5
            x = mix(b * .38 * ones[:, None], b, lisser(g * .7 + g2 * .3, .3, .65)); return mix(x, np.minimum(b * 1.6 + .05, 1), e * .55), 0 * ones, .4 + .2 * g
        def brille(h):
            b = lin(h); return mix(b * .75, np.minimum(b * 1.35 + .1, 1), dess), 0 * ones, .12 * ones
        def cristal(h):  # chaque facette accroche la lumière différemment
            b = lin(h); f = .5 + .5 * np.sin(nn[:, 0] * 7 + nn[:, 1] * 5 + nn[:, 2] * 9 + 1); f = np.clip(f * .8 + .35 * bruit(p, 3, 3), 0, 1)
            x = degrade(f, *['000000'] * 2) + mix(b * .3 * ones[:, None], np.minimum(b * 1.25 + .16, 1), f); return mix(x, 1. * ones[:, None], e * .55), .1 * ones, .07 * ones
        def tuple_mix(a, b, t): return mix(a[0], b[0], t), a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t

        # --- Classique : les couleurs d'origine de l'arme
        x = metal(c) if genre == 'metal' else laque(c) if genre == 'peinture' else bois(c) if genre == 'bois' else cristal(c) if genre == 'cristal' else brille(c) if lueur else mat(c)

        if deco and style == 'Reveillon': x = brille(c) if lueur else mat(c, .3)
        elif style == 'OrRoyal':
            gr = arabesque(u, v) * (1 - lisser(e, .1, .4))
            if q == 0:  # or poli gravé de volutes
                x = metal('FFC445', .12); x = tuple_mix(x, (lin('A8650F') * ones[:, None], ones, .42 * ones), gr * .7)
            elif q == 1:  # laque noire incrustée d'or
                x = laque('15131A', False, .16); x = tuple_mix(x, metal('F6B73C', .1), np.maximum(gr, lisser(e, .15, .4)))
            elif genre == 'peinture': x = laque('B00F2E', False, .18)
            elif lueur: x = brille('E3173E')
            elif genre == 'metal': x = metal({'4A505C': '5B3A1E', 'A9B2BD': 'FFE0A0'}.get(c, 'F2A92E'), .06)
            elif genre == 'bois': x = bois('3A1B12')
            else: x = mat('26161A' if not gants else {'B9793A': '1E1A22', '34405A': '6B1022'}.get(c, 'C98A2B'))
        elif style == 'Reveillon':
            sucre = lisser(np.abs((( p[:, 1] + p[:, 2] * .8 + p[:, 0] * .8) * 3.1) % 1 - .5), .235, .265)
            if q == 0: x = laque('C4101F', False, .16); x = tuple_mix(x, (lin('FFFFFF') * ones[:, None], 0 * ones, .45 * ones), flocons(u, v))
            elif q == 1: x = laque('F4F1EA', False, .1); x = tuple_mix(x, laque('C4101F', False, .1), flocons(u, v, .3, 9))
            elif genre == 'peinture': x = laque('0E7A3B', False, .14)
            elif lueur: x = brille('FFC02E')
            elif genre == 'metal' and c == 'A9B2BD': x = tuple_mix(laque('F6F3EE', False, .18), laque('D3122A', False, .18), sucre)
            elif genre == 'metal': x = metal({'4A505C': '14532D'}.get(c, 'F2A92E'), .05)
            elif genre == 'bois':  # pain d'épices et glaçage
                x = mat('A65A22', .4); w = np.abs(v - .06 * np.sin(u * 22) - np.round((v - .06 * np.sin(u * 22)) / .24) * .24)
                x = tuple_mix(x, (lin('FFFDF6') * ones[:, None], 0 * ones, .4 * ones), lisser(w, .024, .014))
            else: x = mat({'B9793A': 'B3131F', '5A3A22': 'F7F4EE', 'D9A05B': '0E7A3B', '34405A': 'B3131F'}.get(c, '1F3B2A') if gants else '1D3A2A')
        elif style == 'Magma':
            f = fissures(p, 3.4 if not bijou else 6.5); chaud = lisser(bruit(p, 1.6, 2, g=4), .32, .62)
            coeur = lisser(f, .1, .02); halo = lisser(f, .34, .04) * chaud
            lave = degrade(np.clip(coeur * .75 + halo * .35, 0, 1), '3A0A04', 'C41E05', 'FF6A00', 'FFD23F')
            roche = mat('2B2629', .7); roche = (roche[0] * (.7 + .8 * bruit(p, 7, 4)[:, None]), roche[1], .75 - .2 * fin)
            if q == 0 or genre == 'bois': x = tuple_mix(roche, (lave, 0 * ones, .3 * ones), np.clip(coeur + halo * .7, 0, 1) * (.35 + .65 * chaud))
            elif q == 1: x = metal('3B3438', -.05)
            elif genre == 'peinture': x = tuple_mix(laque('FF5A00', False), laque('FFC02E', False), lisser(gros, .4, .65))
            elif lueur: x = brille('FF7A0A')
            elif genre == 'metal':  # acier bleui par la chaleur
                x = metal({'4A505C': '2A2628'}.get(c, 'C8C2C0'))
                if c == 'A9B2BD':
                    t = lisser(p[:, 1] + .3 * (gros - .5), np.percentile(p[:, 1], 5), np.percentile(p[:, 1], 99) + 1e-3)
                    x = (x[0] * degrade(t, 'E8E4E2', 'E8C27A', 'C9772F', '9A3FA0', '3E55D8') * 1.25, x[1], x[2])
                elif c != '4A505C': x = metal('D9641E')
            else: x = mat({'B9793A': '3A2A28', '34405A': '231F24', 'D9A05B': 'FF5A00'}.get(c, '1B181B'))
        elif style == 'Galaxie':
            w = p + (bruit(p, 1.3, 3, g=2)[:, None] - .5) * 1.3; t = lisser(bruit(w, 1.5, 5, g=6), .3, .7)
            neb = degrade(t, '090624', '1B0F5C', '5B1FA8', 'D63BB8', '5FE0FF')
            et = np.maximum(etoiles(p, .06, .3, .2, 11), etoiles(p, .17, .4, .17, 17)); irise = degrade((nn[:, 2] * .5 + nn[:, 0] * .3 + gros * .8) % 1, '8FD8FF', 'C7A4FF', 'FFB3E6', 'A6FFE8', '8FD8FF')
            if q == 0 or genre == 'bois': x = tuple_mix((mix(neb, neb * 1.6 + .05, e * .7), .25 * ones, .16 + .1 * fin), (ones[:, None] * lin('FFFFFF'), 0 * ones, .2 * ones), et)
            elif q == 1: x = (mix(irise, 1. * ones[:, None], e * .5), .65 * ones, .18 * ones)
            elif genre == 'peinture': x = laque('19D3E6', False, .16)
            elif lueur: x = brille('FF4FD8')
            elif genre == 'metal': x = metal({'4A505C': '2A2350', 'A9B2BD': 'C9CCF5'}.get(c, 'B58CFF'), .08); x = (x[0] * (mix(1. * ones[:, None], irise, .55 if c != '4A505C' else .2)), x[1], x[2])
            else: x = mat({'B9793A': '4A2C8F', '34405A': '161033', 'D9A05B': '19D3E6'}.get(c, '17132B'))

        if style != 'Classique' and not deco:
            if genre == 'cristal': x = cristal({'OrRoyal': 'F0143C', 'Reveillon': 'A8E4FF', 'Magma': 'FF6A00'}.get(style, 'FF4FD8' if c == '9B5CFF' else '3FD9FF'))
            elif nom == 'Gobelune' and genre == 'peinture' and c in BONBONS and q == 2: x = laque(PALETTES[style][BONBONS.index(c)], False, .16)
            elif c in ('F1E2BD', 'B99E63'): x = mat(PAGES[style], .3)
        X, Me, Ru = x
        if not lueur:
            chaud_ = style == 'Magma' and (q == 0 or genre == 'bois')
            force = cr * (.45 if chaud_ else .6 if style == 'OrRoyal' else 1)
            X = mix(X, X * .28, force); X = mix(X, lin('30281F') * .25, force * lisser(gros, .4, .7) * .5)
            X = X * (.74 + .38 * dess)[:, None]
        if style == 'Reveillon' and not lueur and not deco and not bijou:  # neige posée sur le dessus
            nb = bruit(p, 5, 4, g=8); neige = lisser(nn[:, 2] + (nb - .5) * 1.1, .72, .82) * (1 - .6 * cr)
            if gants: neige = neige * 0
            X = mix(X, lin('F3F9FF') * (.86 + .14 * fin)[:, None], neige); Me = Me * (1 - neige); Ru = Ru + (.78 - Ru) * neige
        col[s], met[s], rug[s] = X, Me, Ru
    im = (srgb(col) * 255 + .5).astype(np.uint8).reshape(H, W, 3)[::-1]
    mr = np.stack([np.full(n, 255.), np.clip(rug, .06, 1) * 255, np.clip(met, 0, 1) * 255], 1).astype(np.uint8).reshape(H, W, 3)[::-1]
    return Image.fromarray(im), Image.fromarray(mr)


if __name__ == '__main__':
    dossier, nom = sys.argv[1:3]
    for f in sorted(glob.glob(f'{dossier}/{nom}__*.npz')):
        base = f[:-4]; piece = base.split('__')[-1]; d = dict(np.load(f)); noms = json.load(open(base + '.json'))
        for st in sys.argv[3:] or STYLES:
            if piece == 'Deco' and st != 'Reveillon': continue
            a, b = peindre(nom, piece, d, noms, st)
            a.save(f'{base}_{st}_c.jpg', quality=93, subsampling=0); b.save(f'{base}_{st}_m.jpg', quality=90, subsampling=0)
    print('PEINT', nom)
