import sqlite3

CHEMIN_BASE = "data/memoire.db"


def connexion():
    """Ouvre la base et crée la table si elle n'existe pas encore."""
    con = sqlite3.connect(CHEMIN_BASE)
    con.execute("""
        CREATE TABLE IF NOT EXISTS offres_vues (
            id TEXT PRIMARY KEY,
            titre TEXT,
            entreprise TEXT,
            score_final INTEGER,
            date_analyse TEXT
        )
    """)
    return con


def ids_deja_vus():
    """Renvoie l'ensemble des identifiants d'offres déjà analysées."""
    con = connexion()
    lignes = con.execute("SELECT id FROM offres_vues").fetchall()
    con.close()
    return {ligne[0] for ligne in lignes}


def enregistrer_vues(evaluations, jour):
    """Mémorise les offres analysées aujourd'hui."""
    con = connexion()
    for e in evaluations:
        con.execute(
            "INSERT OR REPLACE INTO offres_vues VALUES (?, ?, ?, ?, ?)",
            (e["id"], e["titre"], e["entreprise"], e["score_final"], jour),
        )
    con.commit()
    con.close()