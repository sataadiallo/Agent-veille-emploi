def competences_trouvees(offre, profil):
    """Renvoie la liste des compétences du profil présentes dans l'offre."""
    texte = (offre["titre"] + " " + offre["description"]).lower()
    trouvees = []
    for competence in profil["competences"]:
        if competence.lower() in texte:
            trouvees.append(competence)
    return trouvees

def calculer_score(offre, profil):
    """Renvoie un score de correspondance entre 0 et 100."""
    # 1. Compétences (60 points)
    trouvees = competences_trouvees(offre, profil)
    part = len(trouvees) / len(profil["competences"])
    score = part * 60

    # 2. Poste visé dans le titre (20 points)
    titre = offre["titre"].lower()
    for poste in profil["postes_vises"]:
        if poste.lower() in titre:
            score = score + 20
            break

    # 3. Ville ou télétravail (10 points)
    lieu = offre["lieu"].lower()
    if profil["ville"].lower() in lieu or "télétravail" in lieu:
        score = score + 10

    # 4. Type de contrat (10 points)
    if offre["contrat"] in profil["contrats"]:
        score = score + 10

    return round(score)