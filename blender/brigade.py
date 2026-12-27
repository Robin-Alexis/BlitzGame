"""Toutes les armes de la Brigade : importe chaque lot, ce qui remplit FICHES."""
from brigade_base import *
import importlib
for lot in ('soldat', 'mitrailleur', 'medecin', 'sniper', 'furtif', 'demolisseur', 'ingenieur', 'secondaires', 'fetes'):
    try: importlib.import_module('brigade_' + lot)
    except ModuleNotFoundError as e:
        if e.name != 'brigade_' + lot: raise
