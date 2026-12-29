"""Le village sur pilotis de Mont-Boucan : quatre grandes cases de bois autour d'une place ronde et vide. On passe à pied entre leurs poteaux ;
en haut, les vérandas et deux passerelles font un balcon au-dessus de la place. À l'ouest, un long ponton s'avance dans la crique."""
from boucan_bois import *

ETAGE = 6.2                                   # hauteur des planchers
L_, P0, P1, P2 = 6.5, -5.2, 5., 8.2           # une case : demi-longueur, mur du fond, mur de devant, bord de la véranda
CASES = [(23, -20, -90), (23, 20, -90), (-23, -20, 90), (-23, 20, 90)]        # x, z, angle : la véranda regarde la place
QUAI = MER + 1.5 - PLACES['Village'][1]       # le dessus du ponton


def case(m, s, x, z, a, graine, escalier_=0, teinte=PLANCHE2):
    """Une case : vide dessous, une grande pièce, une porte devant et une derrière, des fenêtres sans vitre. escalier_ : de quel côté il descend."""
    g = np.random.default_rng(graine); H, h = ETAGE, 6.6
    with m.repere((x, 0, z), ry=a):
        pilotis(m, [(q * (L_ - .5), w) for q in (-1, 1) for w in (P0 + .5, P1 - .3)], -2.5, H - .8, .55); pilotis(m, [(q * (L_ - .4), P2 - .4) for q in (-1, 1)], -2.5, H + h + .4, .42); [rondin(m, (-L_ - .5, H - .72, w), (L_ + .5, H - .72, w), .36, ECORCE2, col=None) for w in (P0 + .5, P1 - .3, P2 - .4)]
        [rondin(m, (q * (L_ - .5), H - 3.2, P0 + .5), (q * (L_ - .5), H - .9, P0 + 2.8), .24, ECORCE_, 6, col=None) for q in (-1, 1)]; plancher(m, -L_, L_, P0, P2, H, 'x', PLANCHE, graine)
        fen_ = lambda u, l=3.8: Trou(u - l / 2, u + l / 2, H + 2.3, H + 5.2); porte_ = lambda u, l=4.8: Trou(u - l / 2, u + l / 2, H, H + 5.7)
        cloison(m, 'x', P1, 1, -L_, L_, H, H + h, [porte_(0)], teinte); cloison(m, 'x', P0, -1, -L_, L_, H, H + h, [fen_(-3.2), fen_(3.2)], teinte); [cloison(m, 'z', q * L_, q, P0 + .5, P1 - .5, H, H + h, [porte_(0, 4.2) if q == escalier_ else fen_(0, 4.4)], teinte) for q in (-1, 1)]
        [rondin(m, (q * L_, H - .3, w), (q * L_, H + h + .2, w), .36, ECORCE2, col=None) for q in (-1, 1) for w in (P0, P1)]; chaume(m, -L_, L_, P0, P2, H + h + .2, 6.4, 'x', graine=graine, pignon='B98A5A')
        # de la toile aux couleurs de l'équipe
        with sur_mur(m, 'x', P1, 1) as f: [banniere(m, q * 4.5, H + 5.9, 2.2, s, z=.35) for q in (-1, 1)]
        with sur_mur(m, 'x', P0, -1) as f: [store(m, u, H + 5.9, 4.6, 1.7, *s['store'], chute=.9, retombe=.5, bandes=4) for u in (-3.2, 3.2)]


def village(s):
    m = Modele('Village' + s['nom']); H = ETAGE
    for i, (x, z, a) in enumerate(CASES): case(m, s, x, z, a, 10 + i, teinte=(PLANCHE2, 'B98A5A', '9C7048', PLANCHE2)[i])
    x0, x1 = 14.8, 18.
    for q in (-1, 1):      # les deux passerelles, d'une véranda à l'autre
        a, b = sorted((q * x0, q * x1)); plancher(m, a, b, -13.5, 13.5, H, 'x', PLANCHE, 20 + q); [garde(m, [(x, H, -13.4), (x, H, 13.4)], 2.5, 6.7) for x in (q * (x0 + .1), q * (x1 - .1))]; pilotis(m, [(x, z) for x in (q * (x0 + .4), q * (x1 - .4)) for z in (-7., 7.)], -5 if q < 0 else -2.5, H - .8, .42); [rondin(m, (x, H - .7, -13.8), (x, H - .7, 13.8), .32, ECORCE2, col=None) for x in (q * (x0 + .4), q * (x1 - .4))]
        for c in (-1, 1): garde(m, [(q * (x0 + .1), H, c * 13.6), (q * (x0 + .1), H, c * 26.4)], 2.5, 6.4)       # le devant des vérandas
    for q, c in ((1, -1), (-1, 1)):   # deux escaliers, en croix ; à l'autre bout de chaque balcon, un garde-corps
        a, b = sorted((q * x0, q * x1)); z = c * 26.5; volee(m, a + .1, b - .1, *sorted((z, z + c * 10.)), 0, H, 'Z' if c < 0 else 'z', garde=(-1, 1)); garde(m, [(a, H, -z), (b, H, -z)], 2.5, 3.2)
    # le ponton : une rampe de planches, un long quai, et un abri de paille au bout
    volee(m, -29., -20.4, -2.6, 2.6, QUAI, .05, 'X'); plancher(m, -20.4, -15.4, -2.6, 2.6, .05, 'z', PLANCHE, 33); plancher(m, -47., -29., -2.6, 2.6, QUAI, 'z', PLANCHE, 31); plancher(m, -56., -47., -7., 7., QUAI, 'z', PLANCHE, 32); pilotis(m, [(x, z) for x in (-31, -39) for z in (-2.4, 2.4)] + [(x, z) for x in (-47.6, -55.4) for z in (-6.6, 6.6)], -9, QUAI + 1.5, .42)
    pilotis(m, [(x, z) for x in (-54.6, -48.4) for z in (-3.4, 3.4)], QUAI, QUAI + 7., .34, ECORCE_); paillasse(m, -51.5, QUAI + 7., 0, 6.6, 4.6, graine=5); [rondin(m, (-55., QUAI + 6.8, z), (-48., QUAI + 6.8, z), .26, ECORCE2, col=None) for z in (-3.4, 3.4)]
    guirlandes(m, s); return m


def guirlandes(m, s):
    """Des fanions tendus au-dessus de la place, d'un toit à l'autre."""
    g = np.random.default_rng(4); y = ETAGE + 6.2; c = (s['equipe'], 'FFF3DA', 'F2B632', 'FFF3DA')
    for A, B in (((14.9, y, -13.8), (-14.9, y, 13.8)), ((14.9, y, 13.8), (-14.9, y, -13.8))):
        P = chainette(A, B, 1.6, 30); tuyau(m, P[::2], .06, 'Lisse', CORDE, 4, bouts=False); d = unite(np.subtract(B, A))
        for i, p in enumerate(P[1:-1]): t = [p + d * .42, p - d * .42, p - (0, 1.25, 0) + np.cross(d, Y) * g.uniform(-.3, .3)]; n = np.cross(d, Y); [m.ajouter('Lisse', t, [n * e] * 3, [(0, 1, 2)], teinte=eclaircir(c[i % 4], .95)) for e in (-1, 1)]
