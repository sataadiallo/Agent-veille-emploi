import json


def charger_offres(chemin):
    """Lit le fichier JSON des offres et renvoie une liste d'offres."""
    with open(chemin, encoding="utf-8") as fichier:
        offres = json.load(fichier)
    return offres