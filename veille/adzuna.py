import json
import os
import requests

URL = "https://api.adzuna.com/v1/api/jobs/fr/search/1"


def telecharger_offres(mots_cles, lieu, chemin):
    parametres = {
        "app_id": os.environ["ADZUNA_APP_ID"],
        "app_key": os.environ["ADZUNA_APP_KEY"],
        "what": mots_cles,
        "where": lieu,
        "results_per_page": 20,
        "max_days_old": 14,
        "content-type": "application/json",
    }
    reponse = requests.get(URL, params=parametres, timeout=30)
    reponse.raise_for_status()
    resultats = reponse.json()["results"]

    offres = []
    for r in resultats:
        contrat = r.get("contract_type") or "Non précisé"
        if contrat == "permanent":
            contrat = "CDI"
        offres.append({
            "id": "AZ" + str(r["id"]),
            "titre": r.get("title", ""),
            "entreprise": r.get("company", {}).get("display_name", "Non précisée"),
            "lieu": r.get("location", {}).get("display_name", ""),
            "contrat": contrat,
            "experience": "Non précisée",
            "date": r.get("created", "")[:10],
            "url": r.get("redirect_url", ""),
            "description": r.get("description", ""),
        })

    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(offres, f, ensure_ascii=False, indent=2)
    return offres