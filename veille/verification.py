def verifier_evaluation(offre, score_auto, score_final, competences_citees):
    """Renvoie la liste des problèmes trouvés (liste vide = évaluation valide)."""
    problemes = []

    # Règle 1 : le score doit être entre 0 et 100
    if score_final < 0 or score_final > 100:
        problemes.append(f"Score {score_final} invalide : il doit être entre 0 et 100.")

    # Règle 2 : chaque compétence citée doit être écrite dans l'offre
    texte = (offre["titre"] + " " + offre["description"]).lower()
    for competence in competences_citees:
        if competence.lower() not in texte:
            problemes.append(f"La compétence '{competence}' n'apparaît pas dans l'offre.")

    # Règle 3 : pas d'écart de plus de 40 points avec le score automatique
    ecart = abs(score_final - score_auto)
    if ecart > 40:
        problemes.append(f"Écart de {ecart} points avec le score automatique ({score_auto}) : trop grand.")

    return problemes