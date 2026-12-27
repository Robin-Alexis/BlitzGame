"""Où se trouve chaque chose à Fort-Fracas, avec les mesures du plan (voir carte_regles).

Un bâtiment est écrit autour de sa place d'origine, celle du premier plan de la map, puis tourné et posé ici d'un seul bloc. Ses murs, ses
volumes, ses trousses, ses objets et ses tremplins suivent le même déplacement : pour bouger un quartier, on ne change que sa ligne."""
from math import radians, sin, cos

# décalage x, hauteur du sol, décalage z, angle : on tourne autour de l'origine, puis on déplace
PLACES = dict(
    Fort=(0, 8, 0, 0), Phare=(0, 3, 0, 0), Moulin=(0, 3, 0, 0),
    Auberge=(-4, 3, 58, 0), Forge=(4, 3, 58, 0), Porche=(-115, 3, 130, 90), Epicerie=(113, 3, 123, -90), Village=(0, 3, 0, 0),
    Hameau=(60, 2, 50, 0), Chapelle=(-46, 5, 76, 0), PetitFort=(-77, 7, 130, 0), Bunker=(0, 1, 0, 0), Ferme=(0, 3, 0, 0), Aqueduc=(0, 0, 0, 0),
    Camp=(0, 0, 160, 0))
FORT = ('Porte', 'Bastion', 'Cour', 'Rotonde', 'Ruine', 'RosaceDuFort')   # les modèles qui font le fort


def place(modele):
    """La place d'un modèle, d'après son nom : « AubergeBleus », « PhareDuFort »…"""
    nom = modele.replace('Bleus', '').replace('Rouges', ''); return PLACES['Fort' if nom in FORT else nom.replace('DuFort', '')]


def ici(quoi, x, z, y=0.):
    """Un point donné près de la place d'origine d'un bâtiment -> (x, z, y) là où il est vraiment."""
    X, Y, Z, a = PLACES[quoi]; c, s = cos(radians(a)), sin(radians(a)); return X + c * x + s * z, Z - s * x + c * z, Y + y


def emprise(quoi, x0, x1, z0, z1):
    """Un rectangle au sol, déplacé de même."""
    a, b = ici(quoi, x0, z0), ici(quoi, x1, z1); return (*sorted((a[0], b[0])), *sorted((a[1], b[1])))
