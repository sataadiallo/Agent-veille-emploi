import csv
from datetime import date


def ecrire_csv(evaluations, chemin):
    """Enregistre les évaluations vérifiées dans un fichier CSV (pour Excel ou Power BI)."""
    colonnes = ["id", "titre", "entreprise", "score_auto", "score_final", "competences", "explication"]
    with open(chemin, "w", encoding="utf-8-sig", newline="") as fichier:
        ecrivain = csv.DictWriter(fichier, fieldnames=colonnes, delimiter=";")
        ecrivain.writeheader()
        for e in evaluations:
            ligne = dict(e)
            ligne["competences"] = ", ".join(e["competences"])
            ecrivain.writerow(ligne)


def verdict(score):
    """Traduit un score en décision claire."""
    if score >= 70:
        return "À POSTULER"
    if score >= 40:
        return "À ÉTUDIER"
    return "À ÉCARTER"


def ecrire_markdown(evaluations, recommandation, chemin):
    """Enregistre un rapport lisible au format Markdown."""
    lignes = [
        f"# Veille d'offres d'emploi du {date.today().strftime('%d/%m/%Y')}",
        "",
        f"{len(evaluations)} offres analysées et vérifiées.",
        "",
        "| Rang | Offre | Entreprise | Score | Verdict |",
        "| -----| ------| -----------| ------| --------|",
    ]
    for rang, e in enumerate(evaluations, start=1):
        lignes.append(f"| {rang} | {e['id']} {e['titre']} | {e['entreprise']} | {e['score_final']} % | {verdict(e['score_final'])} |")
    lignes += ["", "## Détail des offres", ""]
    for e in evaluations:
        lignes.append(f"**{e['id']} {e['titre']}** : {e['explication']}")
        lignes.append("")
    lignes += ["## Recommandation de l'agent", "", recommandation]
    with open(chemin, "w", encoding="utf-8") as fichier:
        fichier.write("\n".join(lignes))