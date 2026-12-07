from veille.adzuna import telecharger_offres

offres = telecharger_offres("data analyst", "Paris", "data/offres_adzuna.json")

print(f"{len(offres)} offres téléchargées\n")
for o in offres[:10]:
    print(f"  {o['contrat']:<12} {o['titre'][:55]:<55} {o['entreprise']}")