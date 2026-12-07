# Agent de veille d'offres d'emploi 
 
Un **agent IA** qui récupère de vraies offres d'emploi, les compare à mon profil de Business Analyst Data junior et me dit **lesquelles valent la peine de postuler**, avec un score, une explication et un contrôle automatique de ce que l'IA affirme.
 
> Projet personnel réalisé en Python, avec l'API Claude (Anthropic), l'API Adzuna et SQLite.
 
---
 
##  Pourquoi ce projet
 
En recherche d'emploi, je passais beaucoup de temps à lire des offres qui ne me correspondaient pas : postes seniors, missions freelance, compétences éloignées des miennes.
J'ai voulu **automatiser ce premier tri**, sans perdre le contrôle : l'IA donne son avis, mais **le code vérifie** chaque réponse avant de l'accepter.
 
---
 
##  Ce que fait l'agent, en 6 étapes
 
1. **Il récupère de vraies offres** récentes (14 derniers jours) grâce à l'API Adzuna, une source légale. Il n'y a **pas de scraping** de sites carrière.
2. **Il calcule un score automatique** de 0 à 100 pour chaque offre, avec des règles fixes (voir plus bas).
3. **Il fait analyser chaque offre par Claude**, qui ajuste ce score avec du jugement : séniorité demandée, type de contrat, proximité géographique (par exemple, La Défense est proche de Paris).
4. **Il vérifie chaque évaluation avec du code.** Si une réponse de l'IA ne respecte pas les règles, elle est refusée et Claude doit la corriger.
5. **Il produit deux rapports** : un fichier CSV (à ouvrir dans Excel ou Power BI) et un rapport Markdown lisible. Les offres y sont classées par verdict :
   - **À POSTULER** : score de 70 ou plus
   - **À ÉTUDIER** : score entre 40 et 69
   - **À ÉCARTER** : score sous 40
6. **Il se souvient des offres déjà analysées** dans une petite base de données SQLite. Au lancement suivant, il ne traite que les nouvelles offres. Ça évite de payer deux fois pour la même analyse.
 
---
 
## C'est quoi, un « agent » ?
 
Un simple appel à une IA, c'est : *une question → une réponse*.
Un **agent**, c'est une IA qui **choisit elle-même les actions** à faire pour atteindre un objectif, en utilisant des **outils** que le code met à sa disposition.
 
Dans ce projet, Claude dispose de **5 outils** :
 
| Outil | Ce qu'il fait |
|-------|---------------|
| `lire_profil` | donne mon profil : compétences, ville, contrats recherchés, postes visés |
| `lister_offres` | donne la liste des nouvelles offres (id, titre, entreprise) |
| `lire_offre` | donne le détail complet d'une offre |
| `score_automatique` | donne le score calculé par les règles fixes |
| `enregistrer_evaluation` | enregistre le score final et l'explication de Claude, **après vérification** |
 
**La boucle de l'agent fonctionne ainsi :**
 
```
1. Le code envoie à Claude la mission + la liste des outils
2. Claude répond : « je veux utiliser tel outil »
3. Le code exécute l'outil et renvoie le résultat à Claude
4. On recommence, jusqu'à ce que Claude dise « j'ai fini »
```
 
C'est **Claude qui décide** de l'ordre des actions ; c'est **le code qui exécute** et qui garde le contrôle. Par sécurité, la boucle s'arrête de toute façon après 40 tours.
 
---
 
##  Le score automatique (règles fixes)
 
| Critère | Points |
|---------|--------|
| Part de mes compétences présentes dans l'offre (Power BI, SQL, Python, Excel, DAX, Power Query) | jusqu'à 60 |
| Un de mes postes visés dans le titre (business analyst, data analyst, consultant BI) | 20 |
| Offre à Paris ou en télétravail | 10 |
| Contrat recherché (CDI) | 10 |
 
Ce score est **toujours le même** pour une même offre : c'est une base objective. Claude peut ensuite l'ajuster, mais dans des limites contrôlées.
 
---
 
##  Le contrôle des réponses de l'IA
 
Une IA peut se tromper ou « inventer ». Chaque évaluation proposée par Claude passe donc par **3 règles codées** (`verification.py`) :
 
1. Le score doit être **entre 0 et 100**.
2. Chaque compétence citée par Claude doit être **réellement écrite dans l'offre**. Il n'a pas le droit d'en inventer.
3. Le score final ne doit pas s'écarter de **plus de 40 points** du score automatique.
 
Si une règle n'est pas respectée, l'évaluation est **refusée**, Claude reçoit la raison et doit corriger. Seules les évaluations validées arrivent dans le rapport.
 
---
 
## Organisation du code
 
```
lancer_agent.py        → point d'entrée : lance l'agent, affiche les résultats, écrit les rapports
telecharger.py         → télécharge les offres depuis Adzuna (1 appel à l'API)
veille/
  adzuna.py            → appel à l'API Adzuna et conversion des offres au format du projet
  offres.py            → lecture d'un fichier d'offres
  scoring.py           → score automatique (règles fixes)
  outils.py            → les 5 outils de Claude
  agent.py             → la boucle de l'agent et les instructions données à Claude
  verification.py      → les 3 règles de contrôle des réponses de l'IA
  rapport.py           → rapports CSV et Markdown, verdicts
  memoire.py           → base SQLite des offres déjà analysées
data/
  profil.json          → mon profil
  offres_exemple.json  → 6 offres fictives pour tester sans API
```
 
---
 
## Sécurité et maîtrise des coûts
 
- **Aucune clé dans le code** : les clés API (Claude, Adzuna) sont rangées dans des variables d'environnement Windows (`setx`) et lues par le programme au moment de l'exécution.
- **Coûts maîtrisés** : 10 offres maximum par lancement, et les offres déjà vues ne sont jamais réanalysées.
- **Appels API économisés** : les offres téléchargées sont enregistrées dans un fichier, on peut donc relancer l'analyse sans nouvel appel à Adzuna.
- Les **requêtes SQL sont paramétrées** (`?`), une bonne pratique contre les injections SQL.
 
---
 
## Difficultés rencontrées et résolues
 
- **Erreur de connexion à l'API Claude** sous Windows/Anaconda : après diagnostic, le problème venait d'une ancienne bibliothèque de décompression (brotli). Solution : demander au serveur une autre compression (gzip).
- **Claude ne connaissait pas mon profil** au premier essai : j'ai ajouté l'outil `lire_profil`.
- **Un bug silencieux dans le score** (le critère « contrat » comparait la mauvaise donnée) : repéré en vérifiant les scores attendus à la main.
- **Source d'offres** : l'API Offres d'emploi de France Travail est passée en accès sur demande. J'ai fait la demande et utilisé Adzuna en attendant.
 
---
 
## Limites connues
 
- **Descriptions courtes** : Adzuna ne fournit que les 500 premiers caractères de chaque offre. Certaines compétences n'y apparaissent pas ; dans ce cas, l'agent **baisse le score plutôt que d'inventer**. L'API France Travail, qui donne l'offre complète, réglerait ce point.
- **Consignes en langage naturel non garanties** : la recommandation finale dépasse parfois la limite de 3 phrases. Cette limite est une consigne écrite pour l'IA, pas une règle codée, et l'IA ne la respecte pas toujours. C'est pourquoi les contrôles importants (scores, compétences citées) sont faits **par du code**.
 
---
 
##  Lancer le projet
 
**Prérequis :** Python 3.11, une clé API Anthropic et des identifiants Adzuna (gratuits sur developer.adzuna.com).
 
```
pip install anthropic requests
 
setx ANTHROPIC_API_KEY "votre_cle"
setx ADZUNA_APP_ID "votre_id"
setx ADZUNA_APP_KEY "votre_cle"
 
python telecharger.py      # 1. récupère les offres
python lancer_agent.py     # 2. analyse les offres et écrit les rapports dans rapports/
```
 
Pour tout réanalyser depuis zéro, supprimer le fichier `data/memoire.db`.
 
---
 
##  Ce que j'ai appris
 
- Construire un **agent IA** : une boucle où le modèle choisit ses outils, et où le code exécute et garde le contrôle.
- **Ne pas faire confiance aveuglément à l'IA** : vérifier ses réponses avec des règles codées.
- Utiliser des **API REST** avec authentification, en gardant les clés hors du code.
- Stocker et dédupliquer des données avec **SQLite**.
- Produire des **sorties exploitables** (CSV pour Excel / Power BI, rapport Markdown).
- **Diagnostiquer** une erreur technique étape par étape.
 
---
 
##  Stack
 
Python · API Claude (Anthropic) · API Adzuna · SQLite · CSV · Markdown
 
---
 
*Projet réalisé par **Aïssatou Diallo**, Business Analyst Data junior (Power BI, SQL, Python).*
 