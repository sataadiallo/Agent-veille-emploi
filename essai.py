import json
from veille.offres import charger_offres
#from veille.scoring import competences_trouvees
from veille.scoring import competences_trouvees, calculer_score

with open("data/profil.json", encoding="utf-8") as f:
    profil = json.load(f)

offres = charger_offres("data/offres_exemple.json")

# 1. On calcule tout d'abord, sans rien afficher
resultats = []
for offre in offres:
    resultats.append({
        "offre": offre,
        "score": calculer_score(offre, profil),
        "competences": competences_trouvees(offre, profil),
    })

# 2. On trie du meilleur score au moins bon
resultats = sorted(resultats, key=lambda r: r["score"], reverse=True)

# 3. On affiche un tableau aligné
print(f"{  'ID':<6} {'Score':>6} {'Titre':<40} Compétences trouvées")
print("-" * 90)
for r in resultats:
    o = r["offre"]
    print(f" {o['id']:<6} { r['score']:>4} % {o['titre'][:38]:<40} {', '.join(r['competences'])}")
