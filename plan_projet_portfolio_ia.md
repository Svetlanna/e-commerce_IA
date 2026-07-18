# Plan de projet portfolio — Plateforme e-commerce avec IA intégrée
**Stack : Node/Express (API + données) · Angular (front) · Python (modèle IA) · TensorFlow (deep learning)**

Ce plan est construit pour couvrir les **3 blocs de compétences** et les **21 compétences (C1-C21)** du RNCP37827 "Développeur en Intelligence Artificielle". Chaque étape indique la ou les compétences qu'elle vise, pour que ton projet serve directement de preuve pour ta certification.

---

## Étape 0 — Cadrage du projet (avant de coder quoi que ce soit)

1. **Choisir une idée précise et réaliste.** Exemple concret : une boutique en ligne qui propose un **système de recommandation de produits** basé sur l'historique d'achat, et un **chatbot d'aide au choix de produit** basé sur un modèle de deep learning.
   - Une idée trop vague (juste "une boutique avec de l'IA") ne suffit pas : il faut UN besoin métier clair et UNE fonctionnalité IA précise à réaliser.

2. **Rédiger un document de cadrage** (2-3 pages) qui répond à :
   - Qui est le commanditaire fictif (ou réel) ?
   - Quel problème métier l'IA résout-elle ? (ex : aider le client à trouver un produit, prédire le taux de retour d'un produit, etc.)
   - Quelles sont les contraintes techniques (budget fictif, délais, RGPD) ?
   - Ce document sert de preuve pour **C14** (analyse du besoin).

3. **Définir le périmètre exact des 3 blocs** pour ne pas te disperser :
   - Bloc 1 → une API de données (Node/Express + base de données)
   - Bloc 2 → un modèle IA entraîné en Python/TensorFlow, exposé via une API
   - Bloc 3 → une application Angular qui consomme les deux API précédentes

---

## Étape 1 — Bloc de compétences 1 : Collecte, stockage et mise à disposition des données (C1-C5)

**Objectif final de ce bloc : une API Node/Express qui expose un jeu de données propre, stocké en base, extrait depuis plusieurs sources.**

1. **Identifier au moins 2-3 sources de données différentes** (C1) :
   - Un fichier (CSV/JSON) de catalogue produits
   - Un scraping simple d'un site public (ex. prix concurrents, avis produits)
   - Éventuellement une API publique existante (ex. données météo si pertinent pour ton use case)

2. **Écrire des scripts d'extraction automatisés** (C1) :
   - Un script par source, versionné sur Git
   - Chaque script doit gérer les erreurs, se relancer proprement, et sauvegarder le résultat brut

3. **Écrire les requêtes SQL de collecte** (C2) si une des sources est déjà une base de données (ou si tu simules cette étape avec une base de données existante à interroger)

4. **Écrire un script d'agrégation/nettoyage** (C3) :
   - Suppression des doublons et données corrompues
   - Homogénéisation des formats (dates, unités, encodages)
   - Fusion des différentes sources en un seul jeu de données propre

5. **Concevoir et créer la base de données en MySQL avancé** (C4)
   *Pourquoi "avancé" et pas une base minimaliste ?* Le jury évalue ta capacité à créer une base de données dans les règles de l'art (C4), pas juste des tables plates. Les objets avancés (procédures, triggers, transactions, vues, CTE) montrent que tu sais faire vivre la logique métier directement en base, ce qui est plus robuste et plus performant qu'une logique éclatée uniquement côté application.
   - Modèle conceptuel (Merise/entité-association) puis modèle physique, avec plusieurs tables liées (par exemple : clients, adresses, produits, catégories, fournisseurs, commandes, lignes_commande, paiements, avis — comme le schéma `boutique` déjà préparé)
   - Toutes les tables en moteur **InnoDB** — *pourquoi ?* c'est le seul moteur MySQL qui supporte les transactions et les clés étrangères ; sans lui, rien de ce qui suit ne fonctionne
   - Respect RGPD : identifier les données personnelles, documenter leur traitement
   - Script d'import automatisé des données nettoyées dans la base

   **Les objets MySQL avancés à ajouter, et pourquoi chacun est nécessaire :**

   - **1 à 2 procédures stockées** (ex. `passer_commande` qui vérifie le stock puis insère la commande)
     *Pourquoi une procédure ici ?* Parce qu'on veut orchestrer une action complexe à la demande (vérifier le stock, décider de continuer ou d'annuler) — c'est une action "à la demande", donc une procédure, pas un trigger.

   - **1 trigger** (ex. décrémenter le stock automatiquement à chaque nouvelle ligne de commande)
     *Pourquoi un trigger et pas juste du code dans la procédure ?* Parce que cette règle doit s'appliquer **systématiquement**, même si une ligne de commande est insérée par un autre moyen que ta procédure. Le trigger garantit la cohérence quelle que soit la source de l'insertion.

   - **1 transaction explicite** documentée (`START TRANSACTION` / `COMMIT` / `ROLLBACK`) sur une opération sensible, avec un cas d'échec testé
     *Pourquoi une transaction ?* Dès qu'une opération métier touche plusieurs tables liées (ex. créer une commande + décrémenter un stock), il faut garantir que tout réussit ensemble ou que rien n'est appliqué — sinon tu risques des données incohérentes (ex. commande enregistrée mais stock jamais mis à jour).

   - **1 vue (`VIEW`)** pour simplifier une requête récurrente (ex. `vue_commandes_clients` qui joint commandes + clients)
     *Pourquoi une vue et pas juste répéter la requête ?* Parce qu'une vue est une simple fenêtre de lecture réutilisable — elle évite de dupliquer une jointure complexe partout où tu en as besoin, sans jamais modifier les données (contrairement à une procédure).

   - **1 requête avec CTE (`WITH`)**, éventuellement récursive, pour un besoin d'agrégation (ex. chiffre d'affaires par client ou par catégorie)
     *Pourquoi un CTE plutôt qu'une sous-requête classique ?* Un CTE est plus lisible, réutilisable dans la même requête, et permet en plus des requêtes récursives (impossibles avec une simple sous-requête) — utile si tu as par exemple une hiérarchie de catégories de produits.

   - **Des index réfléchis** (pas systématiques) sur les colonnes de recherche/jointure les plus utilisées, avec une justification via `EXPLAIN`
     *Pourquoi seulement "réfléchis" et pas partout ?* Parce qu'un index accélère la lecture mais ralentit l'écriture — il faut l'utiliser uniquement là où `EXPLAIN` prouve qu'il aide réellement, pas "au cas où" sur toutes les colonnes.

   - Documenter chaque objet MySQL avancé dans le rapport : pourquoi une procédure plutôt qu'un trigger (ou l'inverse), pourquoi cette transaction est nécessaire, ce que chaque index apporte

6. **Développer l'API REST Node/Express** (C5)
   *Pourquoi faire appeler ces objets MySQL depuis l'API plutôt que de recoder la logique en Node ?* Ça prouve que ta base de données est une vraie brique intelligente du système, pas juste un espace de stockage passif — c'est exactement ce que le jury cherche à évaluer avec C4 et C5 ensemble.
   - Endpoints pour consulter/filtrer les produits, clients, commandes
   - Un endpoint (ex. `POST /commandes`) qui appelle directement la **procédure stockée** `passer_commande` plutôt que de faire l'`INSERT` en dur dans le code Node
   - Un endpoint de reporting (ex. `GET /clients/:id/total`) qui interroge la **vue** ou la requête `WITH` créée plus haut
   - Authentification basique (clé API ou JWT) pour restreindre l'accès
   - Documentation de l'API (Swagger/OpenAPI)

**Livrable de ce bloc :** rapport professionnel décrivant le flux de collecte → nettoyage → base de données → API, + dépôt Git du code.

---

## Étape 2 — Veille technique (C6) — à mener en parallèle, tout au long du projet

1. Choisir une thématique de veille liée à ton projet (ex. "modèles de recommandation en e-commerce" ou "chatbots basés sur LLM")
2. Mettre en place un outil d'agrégation de sources (flux RSS, newsletters, alertes Google)
3. Réserver un créneau récurrent (ex. 1h/semaine) pour consulter et synthétiser
4. Rédiger une courte synthèse régulière (accessible, sources fiables identifiées)

**Livrable :** un journal de veille (dates, sources, synthèses) à joindre au rapport du bloc 2.

---

## Étape 3 — Bloc de compétences 2 : Intégrer des modèles et services d'IA (C7-C13)

**Objectif final de ce bloc : un modèle IA entraîné en Python, exposé via une API, testé, monitoré et livré en continu.**

> **Pourquoi Python et pas TensorFlow.js ?** On en a discuté : TensorFlow.js reste utile pour de l'inférence légère côté navigateur, mais pour l'entraînement d'un modèle de deep learning, Python (avec TensorFlow/Keras) a un écosystème plus riche (pandas, scikit-learn, visualisation) et c'est ce que ton référentiel RNCP évalue explicitement (C1-C3 mentionnent les scripts Python pour la préparation des données). Garder Python ici, c'est répondre exactement à ce que le jury attend, et ça sépare proprement les responsabilités : Python pour le modèle, Node/Express pour l'API métier, Angular pour le front.

1. **Faire un benchmark de solutions existantes** (C7)
   *Pourquoi cette étape ?* Le jury veut voir que tu ne fonces pas tête baissée dans le développement : tu dois d'abord vérifier si une solution existe déjà avant de réinventer la roue.
   - Lister les services IA déjà disponibles qui pourraient répondre au besoin (ex. API de recommandation toute faite, LLM externe)
   - Comparer avantages/inconvénients, coût, contraintes techniques
   - Conclure explicitement : "je développe mon propre modèle" — dans ton cas, ce choix est justifié par le fait que la certification évalue ta capacité à créer et entraîner un modèle toi-même (C1-C13 couvrent tout le pipeline data → modèle)

2. **Paramétrer un service IA existant si besoin** (C8)
   *Pourquoi cette étape ?* Cette compétence existe même si tu construis ton propre modèle : tu peux par exemple utiliser un service existant pour une sous-tâche (ex. un service d'embeddings de texte tout fait pour ton chatbot, en complément de ton modèle maison). Documente pourquoi tu l'utilises et comment tu l'as configuré.

3. **Préparer les données pour l'entraînement** (en t'appuyant sur les données déjà collectées et stockées en MySQL au bloc 1)
   *Pourquoi cette étape ?* Un modèle est aussi bon que les données qui l'entraînent — c'est l'étape la plus déterminante pour la qualité finale.
   - Extraire les données depuis ton API Node/Express (donc depuis MySQL) plutôt que de dupliquer un fichier à part : ça prouve que ton pipeline est cohérent de bout en bout
   - Nettoyage spécifique au modèle (valeurs manquantes, outliers)
   - Encodage des variables catégorielles (`OneHotEncoder`, `pd.get_dummies`)
   - Normalisation/standardisation (`StandardScaler`)
   - Split train / validation / test — **toujours après** la séparation, pour éviter la fuite de données (data leakage)

4. **Concevoir et entraîner le modèle avec Python + TensorFlow/Keras**
   *Pourquoi Python/TensorFlow ici précisément ?* C'est la brique deep learning centrale de ta certification (bloc 2). C'est en Python que tu as le plus de contrôle sur l'architecture, les hyperparamètres, et les outils d'évaluation.
   - Pour une recommandation : réseau de neurones simple (embeddings + couches denses) ou filtrage collaboratif
   - Pour un chatbot : modèle de classification d'intention, ou fine-tuning léger d'un modèle existant
   - Documenter les choix d'architecture, les hyperparamètres, les métriques suivies (accuracy, precision/recall, RMSE selon le cas)
   - Évaluer le modèle sur le jeu de test, itérer si besoin (ajuster dropout, early stopping, etc. pour limiter le surapprentissage)

5. **Développer une API Python exposant le modèle** (C9)
   *Pourquoi une API séparée ?* Ça permet à Angular (bloc 3) et à n'importe quel autre service de consommer le modèle sans connaître Python — c'est la bonne pratique d'architecture "modèle en tant que service".
   - Utiliser Flask ou FastAPI pour créer une API REST autour du modèle entraîné
   - Sécuriser l'accès (authentification)
   - Documenter tous les points de terminaison (format OpenAPI)

6. **Intégrer cette API dans une application existante à titre de test** (C10)
   *Pourquoi tester ici et pas seulement dans le bloc 3 ?* Ça te permet de valider que l'API du modèle fonctionne de façon autonome et fiable avant de complexifier avec tout le front Angular — tu isoles les problèmes plus facilement.

7. **Mettre en place le monitorage du modèle** (C11)
   *Pourquoi monitorer un modèle après l'entraînement ?* Un modèle se dégrade avec le temps si les données réelles changent (data drift) — sans monitorage, tu ne le verrais jamais.
   - Suivre des métriques comme le temps de réponse, le taux d'erreur, la dérive du modèle
   - Utiliser un outil simple (dashboard, logs structurés, ou un outil comme Prometheus/Grafana si tu veux aller plus loin)

8. **Programmer des tests automatisés du modèle** (C12)
   *Pourquoi tester un modèle comme du code ?* Pour garantir que chaque modification (nouvelles données, nouvel entraînement) ne casse pas silencieusement la qualité du modèle.
   - Tests sur la qualité des données d'entrée
   - Tests sur la reproductibilité de l'entraînement
   - Tests de non-régression sur les métriques du modèle

9. **Créer une chaîne de livraison continue du modèle (MLOps)** (C13)
   *Pourquoi automatiser la livraison du modèle ?* Pour pouvoir ré-entraîner et redéployer le modèle régulièrement sans repasser à la main par toutes les étapes, exactement comme pour du code applicatif classique.
   - Utiliser GitHub Actions ou GitLab CI pour automatiser : test des données → entraînement → validation → packaging (ex. Docker) → déploiement de l'API modèle
   - Documenter chaque étape de la chaîne

**Livrable de ce bloc :** rapport professionnel + démonstration de l'API du modèle Python + dépôt Git avec la chaîne CI/CD.

---

## Étape 4 — Bloc de compétences 3 : Réaliser l'application intégrant le service d'IA (C14-C21)

**Objectif final de ce bloc : une application Angular qui consomme l'API de données (bloc 1) et l'API du modèle IA (bloc 2), développée en méthode agile, testée, monitorée, avec gestion d'incidents.**

1. **Analyser le besoin et rédiger les spécifications fonctionnelles** (C14) :
   - User stories avec critères d'acceptation
   - Wireframes ou maquettes des écrans principaux (catalogue, fiche produit avec recommandations, chatbot)
   - Intégrer des critères d'accessibilité (WCAG) dans chaque spécification

2. **Concevoir l'architecture technique** (C15) :
   - Schéma d'architecture : Angular ↔ API Node/Express (données) ↔ API Python (modèle IA)
   - Diagramme de flux de données entre les composants
   - Choisir les outils/frameworks Angular (Angular Material par exemple)
   - Faire un petit prototype (preuve de concept) pour valider la faisabilité avant de tout développer

3. **Organiser le projet en méthode agile** (C16) :
   - Créer un backlog (ex. Trello, Jira, ou GitHub Projects) avec des tickets priorisés
   - Découper en sprints (ex. 1 semaine chacun)
   - Tenir un suivi visible (tableau kanban) même si tu es seul sur le projet

4. **Développer les composants et interfaces** (C17) :
   - Composants Angular pour le catalogue, la fiche produit, les recommandations, le chatbot
   - Gestion des droits d'accès (ex. utilisateur connecté vs visiteur)
   - Respect des bonnes pratiques d'éco-conception (limiter les requêtes inutiles, optimiser les assets)
   - Application des recommandations de sécurité (OWASP Top 10) : validation des entrées, protection XSS, etc.

5. **Automatiser les tests du code** (C18) :
   - Tests unitaires Angular (Jasmine/Karma) sur les composants critiques
   - Intégrer ces tests dans une chaîne d'intégration continue (GitHub Actions)

6. **Créer un processus de livraison continue de l'application** (C19) :
   - Étapes de build, de packaging (ex. build Angular + conteneur Docker), puis déploiement automatique
   - Versionner la configuration de la chaîne avec le code

7. **Mettre en place le monitorage de l'application** (C20) :
   - Suivi des erreurs front (ex. Sentry ou solution simple de logs)
   - Suivi des performances (temps de chargement, erreurs API)
   - Respect des normes de gestion des données personnelles dans les logs

8. **Simuler et résoudre un incident technique** (C21) :
   - Introduire volontairement un bug dans l'application (ex. une erreur qui casse une fonctionnalité)
   - Documenter : détection (via monitorage), diagnostic, résolution, tests de non-régression
   - Ce sera ton livrable pour l'épreuve "Cas pratique 2 (E5)"

**Livrable de ce bloc :** rapport professionnel + démonstration complète de l'application + documentation de l'incident résolu.

---

## Étape 5 — Consolidation finale (pour la soutenance)

1. **Vérifier la couverture complète des compétences** en reprenant le tableau C1 à C21 du règlement et en cochant, pour chacune, où se trouve la preuve dans ton projet (quel rapport, quel dépôt Git, quelle démonstration).

2. **Préparer les livrables attendus par épreuve** :
   - E1 (Bloc 1) : rapport sur la collecte/stockage/API
   - E2 (Bloc 2, partie veille + benchmark) : rapport de veille et de préconisation
   - E3 (Bloc 2, partie mise en service du modèle) : rapport sur l'API du modèle, tests, monitorage, CI/CD
   - E4 (Bloc 3, application) : rapport + démonstration de l'application
   - E5 (Bloc 3, incident) : documentation du monitorage + de la résolution d'incident

3. **Préparer la présentation orale** (90 minutes au total si présentation groupée) :
   - Introduction du projet et du besoin (5 min)
   - Démonstration technique de chaque bloc
   - Anticiper les questions du jury sur les choix techniques (pourquoi Node/Express plutôt qu'autre chose, pourquoi ce modèle plutôt qu'un autre, etc.)

4. **Vérifier que tout est versionné et accessible** : chaque dépôt Git doit être public ou accessible au jury, avec un README clair expliquant comment lancer chaque partie.

---

## Ordre de réalisation conseillé (feuille de route dans le temps)

1. Cadrage du projet (Étape 0)
2. Bloc 1 complet : données + API Node/Express (Étape 1)
3. Démarrage de la veille (Étape 2, en continu)
4. Bloc 2 complet : modèle TensorFlow + API Python + MLOps (Étape 3)
5. Bloc 3 complet : application Angular + intégration + monitorage + incident (Étape 4)
6. Consolidation et préparation de la soutenance (Étape 5)

Chaque bloc peut être validé indépendamment, donc tu peux avancer bloc par bloc sans attendre d'avoir tout fini pour commencer à documenter et présenter.
