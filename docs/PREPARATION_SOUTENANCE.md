# Préparation à la soutenance (PFA) — surveillance du trafic à Rabat

Ce document t’aide à **structurer ton oral** et à **répondre au jury** sans tout réapprendre au dernier moment. Il complète [LECTURE_DU_TRAFIC_ET_CALCULS.md](LECTURE_DU_TRAFIC_ET_CALCULS.md) (détail des formules) : ici l’accent est mis sur **l’argumentaire**, les **définitions orales** et une **checklist** avant la démo.

**Durée indicative d’exposé** : souvent 10–20 minutes selon ton encadrant ; adapte les sections en conséquence.

---

## 1. Accroche (30 secondes à 1 minute)

**À dire en une phrase :**  
« J’ai conçu une **maquette de système de supervision du trafic** pour la ville de **Rabat** : un programme génère en continu des positions et vitesses de véhicules sur des **axes routiers modélisés**, les données sont **enregistrées dans une base relationnelle**, puis un **tableau de bord** calcule des **indicateurs** (vitesse moyenne, congestion) et les affiche sur des **courbes** et une **carte**. »

**Message clé pour le jury :** tu montres une **chaîne complète** « données → stockage → analyse → visualisation », comme dans une **smart city**, mais en version **pédagogique et simulée**.

---

## 2. Problématique et objectifs (1–2 minutes)

- **Constat** : les systèmes urbains collectent beaucoup de données (GPS, capteurs, etc.) ; il faut les **stocker**, les **traiter** et les **rendre lisibles** pour les décideurs.
- **Objectif du PFA** : montrer que tu maîtrises ce **pipeline** avec des outils standards (Python, base SQL, interface web).
- **Périmètre** : données **simulées** (pas de branchement sur le trafic réel de Rabat) — tu dois le dire **clairement** pour éviter toute confusion du jury.

---

## 3. Architecture du projet (schéma à dessiner au tableau ou à montrer)

Tu peux résumer en **quatre blocs** :

1. **Source de données** — simulateur qui produit des « événements » (véhicule, heure, lieu, vitesse, corridor).
2. **Stockage** — base **PostgreSQL**, table `traffic_events` (historique complet).
3. **Traitement** — requêtes **SQL** + un peu de **Pandas** pour agréger par minute et calculer congestion.
4. **Présentation** — **Streamlit** : filtres, indicateurs, graphiques, carte.

**Phrase utile :** « J’ai **séparé** simulateur, base, calculs et interface pour que le projet soit **modulaire** et **évolutif** (par exemple brancher une vraie API plus tard). »

---

## 4. Comment le projet a été « créé » (ordre logique de travail)

Tu peux présenter ton travail **dans l’ordre où tu l’as construit** (même si tu as parfois itéré) :

1. **Cahier des charges** — flux continu, stockage relationnel, indicateurs, dashboard, contexte Rabat.
2. **Modèle de données** — choix des champs : identifiant véhicule, vitesse, latitude, longitude, horodatage, ville, corridor.
3. **Schéma PostgreSQL** — table + **index** sur le temps et le corridor pour des requêtes rapides.
4. **Simulateur** — boucle qui génère des vitesses **réalistes** (heures de pointe, variabilité) et des positions **sur des polylines** (axes définis pour Rabat).
5. **Couche « métriques »** — fonctions qui lisent la base et calculent moyennes, indice de congestion, agrégations par minute.
6. **Interface** — Streamlit : filtres, graphiques, carte, tableau d’échantillon.
7. **Tests manuels** — lancer la base, le simulateur, le dashboard ; vérifier que les courbes bougent.

---

## 5. Glossaire — définitions à l’oral (liste par thème)

Tu peux lire cette liste **à voix haute** pour t’entraîner ; en soutenance, le jury apprécie les définitions **courtes** et **justes**.

### 5.1 Projet et contexte

- **PFA / projet de fin d’année** : travail personnel ou de groupe qui synthétise les compétences acquises ; ici focalisé sur une application complète.
- **Smart city / ville intelligente** : utilisation des données et du numérique pour mieux gérer la ville (dont le trafic) ; ton projet en est une **illustration miniature**.
- **Données simulées** : données **produites par un programme** selon des règles, et non mesurées sur le terrain par des capteurs réels.

### 5.2 Données et temps

- **Événement (trafic)** : un **instant** où l’on connaît la position et la vitesse d’un véhicule donné sur un corridor donné.
- **Horodatage (timestamp)** : la **date et l’heure** associées à l’événement ; ici en **UTC** (temps universel) pour éviter les ambiguïtés de fuseau.
- **Fenêtre glissante** : on ne regarde pas « toute l’histoire », seulement les **dernières X minutes** par rapport à maintenant ; la fenêtre **avance** avec le temps.
- **Agrégation par minute** : on regroupe tous les événements tombés dans la **même minute** pour calculer une **moyenne** (ou un comptage) par minute.

### 5.3 Géographie et axes

- **Latitude / longitude** : coordonnées sur la Terre ; la latitude est nord–sud, la longitude est est–ouest.
- **Corridor** : dans ce projet, un **itinéraire modélisé** (un axe de circulation représentatif à Rabat), identifié par un code (`corridor_id`) et une ligne sur la carte.
- **Polyline** : une **ligne brisée** formée de plusieurs points ; le simulateur place les véhicules **sur** cette ligne (entre deux points successifs).

### 5.4 Indicateurs affichés

- **Vitesse moyenne** : moyenne arithmétique des vitesses des événements dans la fenêtre ou dans la minute considérée.
- **Vitesse de circulation libre (référence)** : vitesse **de référence** choisie par corridor (plus élevée sur un grand axe qu’en centre historique) ; sert de **comparaison** pour estimer la congestion.
- **Indice de congestion** : nombre entre **0** et **1** ; il augmente quand la vitesse moyenne est **faible** par rapport à la vitesse libre (voir section 7).
- **Niveau FAIBLE / MOYEN / ÉLEVÉ** : **classes** dérivées de l’indice pour rendre la lecture immédiate sur le dashboard.
- **Véhicules actifs** : nombre de **véhicules distincts** ayant au moins un événement dans la fenêtre affichée.
- **Événements par minute** : volume d’informations reçues par minute (lié au réglage du simulateur).

### 5.5 Outils techniques (si le jury demande « avec quoi ? »)

- **Python** : langage utilisé pour tout le projet.
- **PostgreSQL** : **SGBDR** (système de gestion de base de données **relationnelle**) ; les données sont dans des **tables** reliées par des clés ; langage **SQL** pour interroger.
- **SQL** : langage de requêtes pour **filtrer**, **moyenner**, **compter**, **grouper** dans la base.
- **Pandas** : bibliothèque Python pour manipuler des **tableaux** (souvent après une requête SQL) pour les graphiques.
- **Streamlit** : outil pour créer une **interface web** en Python (boutons, graphiques, mise en page) sans tout coder en HTML/JS.
- **Environnement virtuel (venv)** : dossier qui isole les **bibliothèques** du projet pour ne pas mélanger avec le reste du système.

*(Tu n’es pas obligé de citer chaque librairie de graphiques ou de carte sauf si on te le demande.)*

---

## 6. Comment on calcule « le trafic » dans ton projet (synthèse pour l’oral)

### 6.1 Côté simulateur (génération)

1. Chaque véhicule est associé à un **corridor** ; sa position est tirée **au hasard le long de la polyline** du corridor.
2. La **vitesse** dépend :
   - de la **vitesse libre** du corridor ;
   - d’un **coefficient** selon l’heure (heures de pointe matin/soir → vitesses plus basses) ;
   - d’une **variabilité aléatoire** (loi normale) ;
   - parfois d’un **ralentissement brutal** (effet type embouteillage ponctuel).
3. Les événements sont **insérés par lots** dans PostgreSQL pour limiter la charge.

**Phrase jury :** « Je ne mesure pas la ville réelle ; je **reproduis un comportement crédible** pour alimenter la chaîne d’analyse. »

### 6.2 Côté tableau de bord (agrégation et lecture)

1. On filtre par **ville**, éventuellement par **corridor**, et par **intervalle de temps**.
2. **Vitesse moyenne** = moyenne SQL des `speed_kmh`.
3. **Indice de congestion** \(= \max(0, \min(1, 1 - \frac{\text{vitesse moyenne}}{\text{vitesse libre}}))\).
4. **Libellé** : FAIBLE si indice &lt; 0,25 ; MOYEN entre 0,25 et 0,5 ; ÉLEVÉ au-delà.
5. Les **courbes** reprennent la même idée **minute par minute**.

**Phrase jury :** « La congestion est un **indicateur dérivé** : elle traduit une **baisse de vitesse moyenne** par rapport à une référence, pas une mesure physique de densité. »

*(Le détail mathématique et les tableaux sont dans [LECTURE_DU_TRAFIC_ET_CALCULS.md](LECTURE_DU_TRAFIC_ET_CALCULS.md).)*

---

## 7. Choix importants à justifier (questions fréquentes)

| Question possible | Idée de réponse |
|-------------------|-----------------|
| Pourquoi PostgreSQL ? | Modèle **relationnel** adapté aux données structurées et horodatées ; **requêtes** et **index** pour l’historique ; standard en entreprise. |
| Pourquoi séparer simulateur et dashboard ? | **Découplage** : même base, plusieurs consommateurs possibles ; proche d’une architecture réelle (ingestion / restitution). |
| Pourquoi des données simulées ? | Permet de **démontrer la chaîne complète** sans dépendre d’API payantes ou de capteurs ; le modèle peut être **remplacé** plus tard par de la donnée réelle. |
| Comment valider que ça « marche » ? | Tables non vides, courbes **cohérentes** avec le simulateur, filtres qui **changent** les chiffres, absence d’erreurs au lancement. |

---

## 8. Plan d’exposé suggéré (timing indicatif 15 min)

| Minutes | Contenu |
|---------|---------|
| 0–1 | Accroche + objectif |
| 1–3 | Contexte smart city + périmètre simulé |
| 3–7 | Architecture + modules + flux de données |
| 7–11 | Données stockées + calculs (vitesse moyenne, indice, niveaux) |
| 11–13 | Démo (voir section 9) |
| 13–15 | Limites + perspectives (API réelle, prédiction, plus de corridors) |

---

## 9. Démo — ordre des actions (à répéter avant le jour J)

1. **PostgreSQL** démarré ; base `traffic_db` existante.
2. Terminal 1 : environnement activé, `DATABASE_URL` exporté, **`traffic-bootstrap`**, puis **`traffic-doctor --check-db`**.
3. Terminal 2 : **simulateur** lancé avec **`traffic-simulate`** ; laisser tourner quelques secondes.
4. Terminal 3 : **Streamlit** lancé avec `streamlit run traffic_system/dashboard/app.py` ; navigateur sur le dashboard.
5. Montrer : changement de **corridor**, de **période**, courbes qui se mettent à jour, **carte**, tableau d’échantillon.
6. (Optionnel) **pgAdmin** : une requête `SELECT COUNT(*) FROM traffic_events;` pour prouver le stockage.

**Astuce** : prépare un **second jeu** (capture d’écran ou vidéo courte) au cas où la salle n’a pas Internet ou un problème de port.

---

## 10. Limites et perspectives (2 phrases utiles)

- **Limites** : trafic **simulé** ; indice de congestion **simplifié** ; pas de modèle de feux, d’accidents réels ni de types de véhicules.
- **Perspectives** : brancher des **données réelles** (API, fichiers opérateur) ; **prédiction** (machine learning) ; **alertes** automatiques ; multi-villes.

---

## 11. Questions du jury — mini fiches réponses

**« Qu’est-ce qui est ton apport personnel ? »**  
Conception du **pipeline**, choix des **indicateurs**, implémentation **bout en bout**, documentation, démo.

**« Pourquoi l’indice de congestion n’est pas comme sur Google Maps ? »**  
Google utilise des sources **propriétaires** et des modèles **complexes**. Ici c’est un **modèle pédagogique** basé sur la **vitesse moyenne** vs une **référence**, pour rester **lisible et explicable**.

**« Peut-on passer à l’échelle d’une vraie ville ? »**  
Oui **techniquement** avec plus de serveurs, du **partitionnement** des tables par date, des **files d’attente** (Kafka, etc.) et des **API** — ton architecture modulaire va dans ce sens.

**« Sécurité des données ? »**  
Ici données fictives ; en production il faudrait **authentification**, **chiffrement**, **RGPD** selon les données personnelles.

---

## 12. Checklist veille de soutenance

- [ ] Projet qui **démarre** sur la machine de la salle (ou vidéo de secours).
- [ ] Tu connais l’emplacement des **fichiers clés** (`simulate.py`, `metrics.py`, `app.py`, `schema.py`).
- [ ] Tu sais expliquer **une ligne** de la table `traffic_events`.
- [ ] Tu sais expliquer **l’indice de congestion** en une phrase + une formule au tableau si demandé.
- [ ] Tu as relu [LECTURE_DU_TRAFIC_ET_CALCULS.md](LECTURE_DU_TRAFIC_ET_CALCULS.md) pour les **détails** si le jury creuse.
- [ ] Tu as prévu **2 minutes** de marge pour les imprévus (mot de passe oublié, port bloqué, etc.).

---

Bonne soutenance. Si ton encadrant impose un **format** précis (diapositives obligatoires, temps strict), recopie les titres des sections ci-dessus en **slides** et garde ce fichier comme **notes du présentateur**.
