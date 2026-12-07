import re
import textwrap
from veille.agent import lancer_agent
from veille.outils import EVALUATIONS, OFFRES
from veille.memoire import enregistrer_vues
import os
from datetime import date
from veille.rapport import verdict, ecrire_csv, ecrire_markdown

LIGNE = "=" * 70


def afficher_par_phrase(texte, marge="        "):
    """Affiche un texte avec une phrase par ligne (les phrases trop longues sont coupées)."""
    phrases = re.split(r"(?<=[.!?])\s+", texte.replace("**", "").strip())
    for phrase in phrases:
        print(textwrap.fill(phrase, width=100, initial_indent=marge, subsequent_indent=marge))


print(LIGNE)
print("  AGENT DE VEILLE D'OFFRES D'EMPLOI")
print(LIGNE)
if not OFFRES:
    print("\nAucune nouvelle offre depuis la dernière veille. Rien à analyser.")
    raise SystemExit
print("\nL'agent travaille...\n")
recommandation = lancer_agent("Analyse les nouvelles offres d'emploi et évalue-les selon mon profil.")

print("\n" + LIGNE)
print("  ÉVALUATIONS VÉRIFIÉES (de la plus pertinente à la moins pertinente)")
print(LIGNE + "\n")
evaluations = sorted(EVALUATIONS.values(), key=lambda e: e["score_final"], reverse=True)
for rang, e in enumerate(evaluations, start=1):
    print(f"  {rang}. {e['id']}  |  {e['score_final']} %  {verdict(e['score_final'])}  |  {e['titre']}")
    afficher_par_phrase(e["explication"])
    print()

print(LIGNE)
print("  RECOMMANDATION DE L'AGENT")
print(LIGNE + "\n")
afficher_par_phrase(recommandation, marge="  ")

os.makedirs("rapports", exist_ok=True)
jour = date.today().isoformat()
ecrire_csv(evaluations, f"rapports/veille_{jour}.csv")
ecrire_markdown(evaluations, recommandation, f"rapports/veille_{jour}.md")
print(f"\nRapports enregistrés : rapports/veille_{jour}.csv et rapports/veille_{jour}.md")

enregistrer_vues(evaluations, jour)
print(f"{len(evaluations)} offres mémorisées : elles ne seront plus réanalysées.")


