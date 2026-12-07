import json
from veille.offres import charger_offres
from veille.scoring import competences_trouvees, calculer_score
from veille.verification import verifier_evaluation
from veille.memoire import ids_deja_vus


TOUTES_LES_OFFRES = charger_offres("data/offres_adzuna.json")
DEJA_VUS = ids_deja_vus()
OFFRES = [offre for offre in TOUTES_LES_OFFRES if offre["id"] not in DEJA_VUS][:10]

with open("data/profil.json", encoding="utf-8") as f:
    PROFIL = json.load(f)
EVALUATIONS = {}

def lister_offres():
    """Outil 1 : renvoie la liste courte des offres (id, titre, entreprise)."""
    resultat = []
    for offre in OFFRES:
        resultat.append({"id": offre["id"], "titre": offre["titre"], "entreprise": offre["entreprise"]})
    return resultat

def lire_offre(id_offre):
    """Outil 2 : renvoie l'offre complète qui a cet identifiant."""
    for offre in OFFRES:
        if offre["id"] == id_offre:
            return offre
    return {"erreur": "Aucune offre avec l'identifiant " + id_offre}


def score_automatique(id_offre):
    """Outil 3 : renvoie le score calculé par ton code et les compétences trouvées."""
    offre = lire_offre(id_offre)
    if "erreur" in offre:
        return offre
    return {
        "id": id_offre,
        "score_automatique": calculer_score(offre, PROFIL),
        "competences_trouvees": competences_trouvees(offre, PROFIL),
    }

OUTILS = [
    {
        "name": "lister_offres",
        "description": "Liste toutes les nouvelles offres d'emploi (id, titre, entreprise). A appeler en premier.",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "lire_offre",
        "description": "Renvoie le détail complet d'une offre : description, lieu, contrat, expérience demandée.",
        "input_schema": {
            "type": "object",
            "properties": {"id_offre": {"type": "string", "description": "Identifiant de l'offre, ex. EX001"}},
            "required": ["id_offre"],
        },
    },
    # Fiche 3 : score_automatique (à toi !)
    {
        "name": "score_automatique",
        "description": "Renvoie le score de correspondance calculé automatiquement (sur 100) et les compétences du profil trouvées dans l'offre.",        "input_schema": {"type":"object",
        "properties": {"id_offre": {"type": "string", "description": "Identifiant de l'offre, ex. EX001"}},
        "required":["id_offre"],
        },
    },

    {
        "name": "lire_profil",
        "description": "Renvoie le profil de la candidate : compétences, ville, contrats recherchés, années d'expérience et postes visés. A appeler au début, avant d'analyser les offres.",
        "input_schema": {"type": "object", "properties": {}},
    
    },
        {
        "name": "enregistrer_evaluation",
        "description": "Enregistre ton évaluation finale d'une offre. Ton évaluation est vérifiée par le code : si elle est refusée, lis les problèmes, corrige et rappelle cet outil.",
        "input_schema": {
            "type": "object",
            "properties": {
                "id_offre": {"type": "string", "description": "Identifiant de l'offre, ex. EX001"},
                "score_final": {"type": "integer", "description": "Ton score final sur 100"},
                "competences_citees": {"type": "array", "items": {"type": "string"}, "description": "Compétences du profil présentes dans l'offre, écrites comme dans l'offre"},
                "explication": {"type": "string", "description": "Une phrase qui justifie le score"},
            },
            "required": ["id_offre", "score_final", "competences_citees", "explication"],
        },
    },
]

def lire_profil():
    """Outil 4 : renvoie le profil de la candidate (compétences, ville, contrats, expérience)."""
    return PROFIL

def enregistrer_evaluation(id_offre, score_final, competences_citees, explication):
    """Outil 5 : vérifie l'évaluation de Claude et l'enregistre seulement si elle est valide."""
    offre = lire_offre(id_offre)
    if "erreur" in offre:
        return offre
    score_auto = calculer_score(offre, PROFIL)
    problemes = verifier_evaluation(offre, score_auto, score_final, competences_citees)
    if problemes:
        return {"statut": "refusée", "problemes": problemes,
                "consigne": "Corrige ton évaluation puis rappelle enregistrer_evaluation."}
    EVALUATIONS[id_offre] = {
        "id": id_offre,
        "titre": offre["titre"],
        "entreprise": offre["entreprise"],
        "score_auto": score_auto,
        "score_final": score_final,
        "competences": competences_citees,
        "explication": explication,
    }
    return {"statut": "acceptée"}

def executer_outil(nom, parametres):
    """Lance l'outil demandé par Claude et renvoie le résultat en texte JSON."""
    if nom == "lister_offres":
        resultat = lister_offres()
    elif nom == "lire_offre":
        resultat = lire_offre(parametres["id_offre"])
    elif nom == "score_automatique":
        resultat = score_automatique(parametres["id_offre"])
    elif nom == "lire_profil":
        resultat = lire_profil()
    elif nom == "enregistrer_evaluation":
        resultat = enregistrer_evaluation(**parametres)
    else:
        resultat = {"erreur": "Outil inconnu : " + nom}
    return json.dumps(resultat, ensure_ascii=False)
