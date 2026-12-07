import json
import anthropic
from veille.outils import OUTILS, executer_outil

client = anthropic.Anthropic(default_headers={"Accept-Encoding": "gzip, deflate"})

LIBELLES = {
    "lire_profil": "Lecture du profil",
    "lister_offres": "Liste des offres",
    "lire_offre": "Lecture de l'offre",
    "score_automatique": "Calcul du score automatique",
}




INSTRUCTIONS = """Tu es un agent de veille d'offres d'emploi pour une Business Analyst Data junior.

Ta mission : analyser les nouvelles offres et dire lesquelles valent la peine de postuler.

Méthode :
1. Appelle lire_profil pour connaître la candidate, puis lister_offres pour voir toutes les offres.
2. Pour chaque offre, appelle lire_offre puis score_automatique.
3. Ajuste le score automatique si besoin (exemples : La Défense est en Île-de-France, donc proche
   de Paris ; 5 ans d'expérience demandés ne conviennent pas à un profil junior).
4. Pour chaque offre, appelle enregistrer_evaluation. Si elle est refusée, corrige et recommence.


Règles :
- Ne cite que des compétences réellement écrites dans l'offre. N'invente rien.
- Réponds en français.
- sois exigeant sur la séniorité.

Format de ta réponse finale : 3 phrases maximum de recommandation (le tableau des scores
sera généré par le code à partir des évaluations enregistrées).
"""


def lancer_agent(consigne):
    """Fait travailler Claude avec ses outils jusqu'à ce qu'il ait fini."""
    messages = [{"role": "user", "content": consigne}]

    for tour in range(40):
        reponse = client.beta.messages.create(
            model="claude-opus-5-5",
            max_tokens=16000,
            system=INSTRUCTIONS,
            tools=OUTILS,
            messages=messages,
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
        )
        messages.append({"role": "assistant", "content": reponse.content})

        if reponse.stop_reason != "tool_use":
            break

        resultats = []
        for bloc in reponse.content:
            if bloc.type == "tool_use":
                resultat = executer_outil(bloc.name, bloc.input)
                cible = bloc.input.get("id_offre", "")
                if bloc.name == "enregistrer_evaluation":
                    statut = json.loads(resultat).get("statut", "erreur")
                    if statut == "acceptée":
                        controle = "contrôle OK"
                    else:
                        controle = "contrôle refusé, Claude corrige"
                    print(f"  {cible:<13} Score proposé : {bloc.input['score_final']:>3} %   [{controle}]")
                else:
                    print(f"  {cible:<13} {LIBELLES.get(bloc.name, bloc.name)}")
                resultats.append({
                    "type": "tool_result",
                    "tool_use_id": bloc.id,
                    "content": resultat,
                })
        messages.append({"role": "user", "content": resultats})

    if reponse.stop_reason == "refusal":
        return "Claude a refusé de traiter la demande."
    return "".join(bloc.text for bloc in reponse.content if bloc.type == "text")

