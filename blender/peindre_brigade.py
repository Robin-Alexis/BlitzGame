"""Étape 2 : peint les armes de la Brigade à partir des masques, dans un style « peint à la main » (python système).
   python peindre_brigade.py <dossier> <Nom[,Nom...]> [style ...]      styles : Classique, OrRoyal (pour les mains : peinture_mains.py)
Écrit <Nom>_<style>_c.jpg (couleur), _m.jpg (vert = rugosité, bleu = métal) et _e.jpg (zones lumineuses, s'il y en a)."""
import sys, os, json
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter
from peindre import arabesque, plan

GRILLE = np.random.default_rng(7).random((64, 64, 64), np.float32)


def bruit(P, ech, octaves=3, etire=(1, 1, 1), g=0):
    """Bruit doux dans l'espace de l'arme (0 à 1)."""
    r, amp, tot = 0, 1., 0.
    for o in range(octaves):
        q = P * np.array(etire, np.float32) * ech * 2 ** o + 17.3 * (o + g) + .5
        i = np.floor(q); f = q - i
        r = r + amp * map_coordinates(GRILLE, (i + f * f * (3 - 2 * f)).T, order=1, mode='grid-wrap', prefilter=False); tot += amp; amp *= .5
    return (r / tot).astype(np.float32)


def hexa(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)
def pas(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def vers(c, but, t):
    """Mélange la couleur c vers « but » (hexa ou tableau) selon t."""
    but = hexa(but) if isinstance(but, str) else but
    t = np.asarray(t, np.float32); return c + (but - c) * (t[:, None] if t.ndim else t)


# couleur d'origine -> couleur « premium » : or, laque noire, émail rouge
OR = {'metal': {'4F6076': ('metal', 'FFBE3D'), '343B47': ('laque', '1B1A24'), '8E9AA8': ('metal', 'FFE3A6'), 'E0A63A': ('laque', 'B3122F'), 'C9713F': ('metal', 'E8803A'), '5C86AC': ('metal', 'FFBE3D'),
                '4A6C96': ('metal', 'FFBE3D'), '66727F': ('metal', 'FFBE3D'), '6E7C74': ('metal', 'FFBE3D'), '4F8FBE': ('laque', 'B3122F'), 'B9C4D0': ('metal', 'FFC64F'), '6B7686': ('metal', 'FFE3A6')},
      'bois': '4A1D14', 'cuir': '2A1A1E', 'caoutchouc': '17151C'}


def rampe(x, *arrets):
    """Dégradé qui passe par des couleurs : (position, couleur), ..."""
    return np.stack([np.interp(x, [a for a, _ in arrets], [hexa(c)[i] for _, c in arrets]) for i in range(3)], 1).astype(np.float32)


def precieux(genre, base, p, nn, h, ao, arete, creux, gros, moyen):
    """Matières lustrées, reflets peints à la main : or, émail, verre de lunette, glace. Rend couleur, rugosité, métal, lumière."""
    ciel = nn @ np.array([-.36, -.14, .92], np.float32); plat = 1 - pas(np.abs(nn[:, 2]), .1, .55)  # flanc vertical : sans reflet de ciel, le dégradé suit la hauteur
    q = nn[:, 2] * .62 + plat * (h - .5) * .95 + .10 * np.sin((p[:, 1] * 1.1 + p[:, 2] * 2.6) * 2.4) + .10 * (gros - .5); z = np.zeros(len(p), np.float32)
    if genre == 'or':
        t = base / hexa('F0A828'); X = np.clip(rampe(q, (-.75, 'C87A22'), (-.42, '8A4A12'), (-.12, '6B330B'), (.02, 'B4691A'), (.2, 'EFA326'), (.42, 'FFC63F'), (.6, 'FFDE78'), (.72, 'FFF3C4')) * t, 0, 1)
        X = vers(X, np.minimum(X * 1.25 + .2, 1), arete * .8); X = X * (1 - .55 * creux)[:, None]; X = vers(X, '4A2208', .3 * creux); return X, .3 + .1 * (moyen - .5), z + .55, z
    if genre == 'email':
        X = base * (.52 + .78 * pas(q, -.7, .62))[:, None]; X = vers(X, '1B1F55', .28 * pas(-q, .05, .6)); X = vers(X, np.minimum(base * 1.35 + .16, 1), .55 * pas(q, .3, .62))
        X = vers(X, 'FFFFFF', .62 * pas(ciel, .93, .975)); X = vers(X, np.minimum(base * 1.5 + .22, 1), arete * .7); X = X * (1 - .62 * creux)[:, None]; return X, .16 + .06 * (moyen - .5), z + .05, z
    if genre == 'verre':  # (a, b) = place sur le verre, vue de face : clair en bas, sombre au bord, reflet en croissant en haut à gauche
        a, b = -np.sign(nn[:, 1]) * nn[:, 0], nn[:, 2]; r, an = np.hypot(a, b) / .56, np.degrees(np.arctan2(b, a)); f = np.clip(.5 - b / 1.1 + a / 2.6, 0, 1); entre = lambda x, u, v, flou: pas(x, u, u + flou) * (1 - pas(x, v - flou, v))
        X = vers(np.repeat((base * .34)[None], len(p), 0), base, pas(f, .1, .62)); X = vers(X, np.minimum(base * 1.15 + .3, 1), pas(f, .62, .98) * .85); X = vers(X, base * .16, pas(r, .76, 1.02) * .85)
        X = vers(X, 'FFFFFF', np.maximum(entre(r, .5, .82, .06) * entre(an, 100, 172, 12), entre(r, .52, .78, .06) * entre(an, 76, 94, 6)) * .95); X = vers(X, np.minimum(base * 1.2 + .45, 1), entre(r, .6, .86, .08) * entre(-an, 25, 100, 15) * .7)
        return X, z + .08, z, z + .42 * (.35 + .65 * f)
    X = vers(np.repeat((base * .62)[None], len(p), 0), np.minimum(base * 1.08 + .05, 1), pas(q + .5 * (moyen - .5), -.55, .35)); fil = 1 - pas(np.abs(bruit(p, 3.1, 3, g=41) - .5), .0, .022)
    X = vers(X, 'F4FDFF', np.clip(fil * .75 * pas(gros, .4, .6) + arete * .9 + pas(nn[:, 2] + (moyen - .5) * .7, .72, .86) * .9, 0, 1)); X = X * (1 - .4 * creux)[:, None]; return X, .12 + .1 * (moyen - .5), z, z + .22  # glace


def peindre(d, noms, style):
    t = d['I'].shape[0]; I = d['I'].ravel(); plein = np.abs(d['P'].astype(np.float32)).sum(2).ravel() > 0
    AO = np.asarray(Image.fromarray(d['AO']).resize((t, t), Image.BICUBIC), np.float32) / 255
    AO = gaussian_filter(AO, 1.2).ravel(); E = gaussian_filter(d['E'].astype(np.float32), .9).ravel() / 255; H = d['H'].astype(np.float32).ravel() / 255; R = d['R'].astype(np.float32).ravel() / 255
    P = d['P'].reshape(-1, 3).astype(np.float32); N = d['N'].reshape(-1, 3).astype(np.float32); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-6
    n = t * t; col, rug, met, lum = np.zeros((n, 3), np.float32), np.full(n, .6, np.float32), np.zeros(n, np.float32), np.zeros(n, np.float32); eclaire = False
    for k, m in enumerate(noms):
        s = np.flatnonzero((I == k) & plein)
        if not len(s): continue
        genre, *cs = m.split('.')[0].split('_'); c = cs[0]; p, nn = P[s], N[s]; ao, h, ton = AO[s], H[s], R[s]; un = np.ones(len(s), np.float32)
        arete = pas(1 - E[s], .02, .16); creux = pas(1 - ao, .12, .85); u, v = plan(p, nn)
        gros, moyen = bruit(p, 1.7, 3), bruit(p, 5, 3, g=3); trait = bruit(p, 9, 3, (1.7, .45, 1.7), 5); casse = bruit(p, 13, 3, g=9)
        haut = .55 * h + .45 * (.5 + .5 * nn[:, 2])  # dégradé peint : clair en haut, froid en bas
        if style == 'OrRoyal':
            if genre == 'metal': genre, c = OR['metal'].get(c, ('metal', 'FFBE3D'))
            elif genre in ('bois', 'cuir', 'caoutchouc'): c = OR[genre] if c != '0E1014' else c
            elif genre == 'peinture' and c not in ('F4FBFF', 'F5F2EC', 'F1F4FA'): genre, c = 'laque', {'F2A71B': 'FFBE3D', 'F2B61C': 'FFBE3D', 'F2C230': 'FFBE3D', 'EBDCBD': 'FFBE3D', '2B2E36': '1B1A24', '2A2D35': '1B1A24'}.get(c, 'B3122F')
            elif genre == 'or': c = 'FFBE3D'
            elif genre == 'email': genre, c = 'laque', 'B3122F'
            if genre == 'laque' and c == 'FFBE3D': genre = 'metal'
        base = hexa(c)
        metal, lustre, force_arete, force_ombre = 0., .55, .75, 1.

        # --- motifs : la couleur de base varie sur la surface
        if style == 'OrRoyal' and genre in ('vichy', 'ecossais', 'tricot', 'etoiles', 'journal', 'liste'): base = hexa('F0DDB0' if genre in ('journal', 'liste') else '1B1A24')
        CLAIR = 'FBF6EE' if style != 'OrRoyal' else 'FFC64F'
        X = np.repeat(base[None], len(s), 0)
        if genre == 'rayure':  # sucre d'orge ; « 1F7A38 » = vert et rouge séparés d'un filet crème
            q = ((p[:, 1] + p[:, 2] * .8 + p[:, 0] * .8) * (2.6 if c != '1F7A38' else 1.5) + (moyen - .5) * .05) % 1
            if c == '1F7A38': X = vers(X, 'C4202B', pas(np.abs(q - .5), .245, .255)); X = vers(X, 'F6E9CE', pas(np.abs(np.abs(q - .5) - .25), .034, .026))
            else: X = vers(X, 'FBF6EE' if style != 'OrRoyal' else 'FFC64F', pas(np.abs(q - .5), .235, .25)); X = vers(X, '7E1420', pas(np.abs(np.abs(q - .5) - .2425), .016, .006) * .55)
            lustre = .28
        elif genre == 'pois':
            a, b = u / .125, v / .125; j = np.floor(b); a = a + (j % 2) * .5; r = np.hypot(a - np.floor(a) - .5, b - j - .5)
            X = vers(X, 'FFF3DC', pas(r, .27, .23)); lustre = .85
        elif genre == 'vichy':  # torchon à carreaux
            q = (u / .19 % 1 < .5) * .5 + (v / .19 % 1 < .5) * .5; X = vers(np.repeat(hexa(CLAIR)[None], len(s), 0), base, q); X = X * (1 + .05 * np.sin(u * 160) * np.sin(v * 160))[:, None]; lustre = .85; force_arete = .5
        elif genre == 'ecossais':  # laine à carreaux
            for w in (u / .3, v / .3):
                w = w % 1; X = vers(X, '1C3552' if style != 'OrRoyal' else '4A1D14', .62 * pas(np.abs(w - .3), .19, .18)); X = vers(X, CLAIR, .75 * pas(np.abs(w - .3), .034, .024)); X = vers(X, 'F0C24B', .8 * pas(np.abs(w - .72), .024, .014))
            X = X * (1 + .06 * np.sin((u + v) * 170))[:, None]; lustre = .86; force_arete = .5
        elif genre == 'tricot':  # mailles en V, bandes de laine
            X = vers(X, CLAIR, pas(np.abs((v / .4) % 1 - .5), .3, .32) * 1.); k = ((v / .062) + np.abs((u / .075) % 1 - .5) * 1.5) % 1; X = vers(X, X * .52, pas(np.abs(k - .5), .3, .46)); X = vers(X, X * .7, pas(np.abs((u / .075) % 1 - .5), .42, .5) * .6); lustre = .92; force_arete = .35
        elif genre == 'maille':  # verre du siphon sous son tressage de métal (cylindre d'axe Y, z = .8)
            an = np.arctan2(p[:, 2] - .8, p[:, 0]) * 21 / (2 * np.pi); y = p[:, 1] / .105; fil = np.minimum(np.abs((an + y) % 1 - .5), np.abs((an - y) % 1 - .5)); X = vers(X * .8, np.minimum(base * 1.25 + .2, 1), pas(haut + .35 * (moyen - .5), .3, .95)); g1 = pas(fil, .13, .085)
            X = vers(X, X * .5, pas(fil, .2, .13)); X = vers(X, 'D5DEE8' if style != 'OrRoyal' else 'FFC64F', g1); metal, lustre = .7 * g1, .2 + .15 * g1
        elif genre == 'gaufrette':  # biscuit roulé (cylindre d'axe Y, z = .86)
            an = np.arctan2(p[:, 2] - .86, p[:, 0]) / (2 * np.pi); q = (an + p[:, 1] * 1.05 + (moyen - .5) * .04) % 1; X = vers(X, '8A4F1F', pas(q, .06, .0) * .9 + pas(q, .9, 1.) * .55); X = vers(X, 'F6D9A0', pas(np.abs(q - .13), .06, .02) * .7)
            k = np.minimum(np.abs((an * 26 + p[:, 1] * 9) % 1 - .5), np.abs((an * 26 - p[:, 1] * 9) % 1 - .5)); X = vers(X, X * .74, pas(k, .13, .06) * .75); lustre = .72
        elif genre == 'pain':  # croûte dorée, plus cuite par endroits, farine
            X = vers(X, '7E3F16', pas(gros + .3 * (casse - .5), .5, .78) * .75); X = vers(X, 'F3CE86', pas(1 - gros, .56, .74) * .55); X = vers(X, 'FBEFD6', pas(bruit(p, 3.4, 4, g=23), .6, .7) * pas(nn[:, 2], -.2, .5) * .6); X = X * (.9 + .2 * bruit(p, 34, 2, g=2))[:, None]; lustre = .55
        elif genre == 'epices':  # pain d'épices : mie serrée, petits trous, bords plus cuits
            X = X * (.88 + .24 * bruit(p, 30, 2, g=4))[:, None]; X = vers(X, X * .45, pas(bruit(p, 17, 2, g=31), .72, .78) * .8); X = vers(X, '5E2F12', pas(1 - E[s], .01, .1) * .55 + pas(gros, .58, .8) * .3); lustre = .86; force_arete = .25
        elif genre == 'kraft':  # carton : fibres et petites peluches
            X = X * (.93 + .14 * bruit(p, 30, 3, (1.5, .25, 1.5), 3))[:, None]; X = vers(X, '8B6238', pas(bruit(p, 22, 2, (2, .5, 2), 12), .7, .78) * .35); lustre = .9; force_arete = .55
        elif genre == 'etoiles':  # papier cadeau : étoiles dorées semées au hasard
            c0 = .27; a, b = u / c0, v / c0 + .5 * (np.floor(u / c0) % 2); i, j = np.floor(a).astype(int), np.floor(b).astype(int); g3 = GRILLE[i % 64, j % 64, 5]; g4 = GRILLE[j % 64, i % 64, 9]
            x, y = (a - i - .5 - (g3 - .5) * .3) * c0, (b - j - .5 - (g4 - .5) * .3) * c0; t0 = (np.arctan2(y, x) + g3 * 6) % (2 * np.pi / 5); t0 = np.minimum(t0, 2 * np.pi / 5 - t0); r0 = np.hypot(x, y); R0 = c0 * (.2 + .16 * g4)
            px, py = r0 * np.cos(t0), r0 * np.sin(t0); qx, qy = R0 * .45 * np.cos(np.pi / 5), R0 * .45 * np.sin(np.pi / 5); f = (R0 - px) * qy - py * (R0 - qx); g1 = pas(f / (c0 * .1), -.02, .06)
            X = vers(X, 'FFCB52', g1); X = vers(X, np.minimum(base * 1.5 + .08, 1), pas(bruit(p, 2.4, 2, g=6), .55, .75) * .3 * (1 - g1)); metal, lustre = .35 * g1, .34
        elif genre == 'journal':  # papier journal roulé (cône d'axe Y, z = 1.08)
            a, b = (np.arctan2(p[:, 2] - 1.08, p[:, 0]) / (2 * np.pi) + p[:, 1] * .12) * 3.2, p[:, 1] * 1.; ca = a % .4; ln = np.floor(b / .034); mot = GRILLE[(np.floor(ca / .03).astype(int) * 7 + ln.astype(int) * 3) % 64, ln.astype(int) % 64, np.floor(a / .4).astype(int) % 64]
            titre = (np.floor(b / .034) % 13) < 2; txt = (ca > .03) & (ca < .37) & np.where(titre, True, (np.abs(b / .034 % 1 - .5) < .22) & (mot > .26)); X = vers(X, '3A3633', txt * np.where(titre, .85 * (mot > .16), .6)); lustre = .92; force_arete = .4
        elif genre == 'liste':  # parchemin du Père Fouettard : une ligne par garnement, une croix rouge devant, quelques noms rayés
            l0 = p[:, 2] / .058; ln = np.floor(l0).astype(int); y = p[:, 1] + .3; q = l0 - ln; mot = GRILLE[(np.floor(y / .036).astype(int) * 5 + ln * 11) % 64, ln % 64, 3]; fin = .34 + .24 * GRILLE[ln % 64, 7, 12]; flanc = pas(np.abs(nn[:, 0]), .8, .95)
            onde = np.abs(q - .5 - .16 * np.sin(y * 150 + ln) * (mot > .3)); X = vers(X, '4A2C1C', pas(-onde, -.17, -.09) * (y > .1) * (y < fin) * (mot > .22) * flanc * .85); a, b = (y - .055) / .03, (q - .5) * 2.2; X = vers(X, 'C8202C', pas(-np.minimum(np.abs(a - b), np.abs(a + b)), -.42, -.2) * (np.maximum(np.abs(a), np.abs(b)) < 1) * flanc)
            X = vers(X, 'C8202C', (np.abs(q - .5) < .07) * (y > .09) * (y < fin + .02) * (GRILLE[ln % 64, 21, 30] > .55) * flanc * .9); X = vers(X, 'B98A4A', pas(1 - E[s], .01, .1) * .7 + pas(gros, .56, .8) * .3); lustre = .9; force_arete = .2
        elif genre == 'pelage':  # poils couchés vers l'arrière
            k = bruit(p + nn * .1, 9, 3, (2.4, .5, 2.4), 7); X = X * (.68 + .62 * k)[:, None]; X = vers(X, np.minimum(base * 1.3 + .12, 1), pas(-nn[:, 2], .3, .9) * .5); lustre = .9; force_arete = .35
        elif genre == 'neige': lustre = .4
        elif genre == 'tissu':
            tr = np.sin(u * 150) * np.sin(v * 150); X = X * (1 + .045 * tr + .05 * (moyen - .5))[:, None]; lustre = .88; force_arete = .5
        elif genre == 'bois':
            g = p[:, 2] * 12 + p[:, 0] * 9 + p[:, 1] * .7 + (bruit(p, .9, 2, (1, .6, 1), 30) - .5) * 5 + (bruit(p, 2.6, 3, (1.5, .3, 1.5), 21) - .5) * 6; f = g % 1
            fibre = pas(f, .0, .12) * (1 - pas(f, .3, .62)); clair = pas(f, .62, .8) * (1 - pas(f, .86, 1.))
            X = vers(X, base * np.array([.5, .42, .4], np.float32), fibre * (.22 + .5 * bruit(p, 6, 2, (1, .3, 1), 4))); X = vers(X, np.minimum(base * 1.35 + .06, 1), clair * .4)
            X = X * (.9 + .24 * bruit(p, 26, 2, (1.6, .22, 1.6), 8))[:, None]; lustre = .5 if style != 'OrRoyal' else .25
        elif genre == 'cuir': X = vers(X, base * .55, pas(bruit(p, 24, 3), .48, .7) * .5); lustre = .7
        elif genre == 'caoutchouc': X = X * (.92 + .16 * bruit(p, 40, 2))[:, None]; lustre = .82; force_arete = .5
        elif genre == 'laque': lustre = .2
        elif genre == 'metal':
            metal, lustre = (.32, .42) if style != 'OrRoyal' else (.85, .27)
            X = X * (.9 + .2 * bruit(p, 7, 4, (5, .28, 5), 2))[:, None]  # brossé dans la longueur
            cote = np.abs(nn[:, 0]); L1 = nn @ np.array([-.45, .25, .86], np.float32); L2 = nn @ np.array([.75, -.2, .55], np.float32)
            X = vers(X, 'DCEBFB' if style != 'OrRoyal' else 'FFF6CF', .34 * pas(L1, .55, .98) + .16 * pas(L2, .62, 1.))  # reflets du ciel, peints
            X = X * (1 - .2 * pas(cote, .6, 1) * pas(nn[:, 2], -.15, -.75))[:, None]
            X = vers(X, 'B08A62', .13 * pas(-nn[:, 2], .45, 1))  # rebond chaud du sol

        # --- lumière peinte
        if genre in ('or', 'email', 'verre', 'glace'): col[s], rug[s], met[s], lum[s] = precieux(genre, base, p, nn, h, ao, arete, creux, gros, moyen); eclaire |= genre in ('verre', 'glace'); continue
        if genre in ('lueur', 'cristal'):
            if genre == 'lueur':
                X = vers(np.repeat((base ** 1.5 * .78)[None], len(s), 0), np.minimum(base + .1, 1), pas(.55 * h + .45 * bruit(p, 8, 2), .25, .8)); lum[s] = 1; eclaire = True; lustre = .3
            else:
                f = .5 + .5 * np.sin(nn[:, 0] * 7 + nn[:, 1] * 5 + nn[:, 2] * 9 + ton * 6); X = vers(X * .62, np.minimum(base * 1.1 + .25, 1), np.clip(.75 * f + .35 * (moyen - .3), 0, 1)); X = vers(X, 'FFFFFF', arete * .85); lustre = .12
            col[s], rug[s] = X, lustre; continue
        X = X * (1 + .10 * (ton - .5) + .13 * (gros - .5) + .10 * (trait - .5))[:, None]  # touches de pinceau
        X = X * (.70 + .46 * pas(haut, .0, 1.))[:, None]
        X = vers(X, '1F2350', .2 * pas(.55 - haut, 0, .55)); X = vers(X, 'FFE8B4', .09 * pas(haut, .6, 1))
        if genre in ('peinture', 'neige') and c not in ('F1F4FA',):  # éclats sur les arêtes, on voit le métal dessous
            ecl = pas(arete * .75 + (casse - .5) * 1.25, .70, .76); bord = pas(arete * .75 + (casse - .5) * 1.25, .60, .68) - ecl
            X = vers(X, X * .55, np.clip(bord, 0, 1) * .8); X = vers(X, 'AEB9C6', ecl * .9); metal = .32 * ecl; lustre = .48 - .08 * ecl
            ray = pas(bruit(p, 4.5, 4, (1, .1, 8), 17), .735, .76) * pas(gros, .45, .6); X = vers(X, np.minimum(base * 1.3 + .12, 1), ray * .5)
        clair = np.minimum(X * 1.5 + .16, 1); X = vers(X, clair, arete * force_arete * (.75 + .3 * (casse - .3)))  # arêtes accrochées par la lumière
        if genre == 'metal': X = vers(X, 'EEF5FC' if style != 'OrRoyal' else 'FFF8DC', pas(arete + (casse - .5) * .25, .7, .98) * .5)
        if style == 'OrRoyal' and genre in ('metal', 'laque') and len(s) > n * .012:  # volutes gravées, filets d'or
            gr = arabesque(u, v, .5) * (1 - pas(arete, .1, .4)) * pas(ao, .45, .8)
            X = vers(X, X * np.array([.62, .45, .3], np.float32), gr * .5) if genre == 'metal' else vers(X, 'FFC64F', np.maximum(gr * .5, pas(arete, .3, .7) * .9))
        ombre = np.array([.34, .36, .5], np.float32)
        X = X * (1 - (creux * force_ombre)[:, None] * (1 - ombre)); X = vers(X, '241C1A', .28 * creux * pas(gros, .42, .66))  # creux froids, un peu de crasse
        if genre == 'neige' or c in ('F4FBFF',):
            q = nn[:, 2] + (bruit(p, 5, 3, g=8) - .5) * .9; nb = pas(q, .62, .74); X = vers(X, 'F4FAFF', nb); metal = metal * (1 - nb)
        X = np.clip(X, 0, 1); g = (X * np.array([.3, .59, .11], np.float32)).sum(1, keepdims=True); X = g + (X - g) * 1.12  # couleurs franches
        col[s], rug[s], met[s] = X, lustre + .1 * (moyen - .5) * un, metal
    f = lambda a: a.reshape(t, t, 3)[::-1]
    c = Image.fromarray((np.clip(f(col), 0, 1) * 255 + .5).astype(np.uint8)); mr = Image.fromarray((np.clip(f(np.stack([np.ones(n, np.float32), np.clip(rug, .08, 1), np.clip(met, 0, 1)], 1)), 0, 1) * 255).astype(np.uint8))
    return c, mr, Image.fromarray((f(np.repeat(lum[:, None], 3, 1)) * 255).astype(np.uint8)).convert('L') if eclaire else None


if __name__ == '__main__':
    dossier, noms, *styles = sys.argv[1:]
    for nom in noms.split(','):
        q = int(os.environ.get('REDUIT', 1)); d = {k: v[::q, ::q] for k, v in np.load(f'{dossier}/{nom}.npz').items()}; mats = json.load(open(f'{dossier}/{nom}.json'))['matieres']
        for st in styles or ('Classique', 'OrRoyal'):
            c, m, e = peindre(d, mats, st); b = f'{dossier}/{nom}_{st}'
            c.save(b + '_c.jpg', quality=93, subsampling=0); m.resize((1024, 1024), Image.BOX).save(b + '_m.jpg', quality=90, subsampling=0)
            if e: e.resize((512, 512), Image.BOX).save(b + '_e.jpg', quality=88)
        print('PEINT', nom, flush=True)
