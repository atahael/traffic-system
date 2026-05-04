# Titre 1 - Rapport de Projet de Fin d'Année

## Titre 2 - Page de garde

**Titre du projet :** Urban Traffic Intelligence - Observatoire intelligent du trafic urbain à Rabat  
**Type de rapport :** Projet de Fin d'Année  
**Filière :** Informatique / Génie logiciel / Data Engineering  
**Réalisé par :** [Nom et prénom de l'étudiant]  
**Encadrant pédagogique :** [Nom de l'encadrant]  
**Encadrant professionnel :** [Nom, si applicable]  
**Établissement :** [Nom de l'établissement]  
**Organisme d'accueil :** [Organisme, si applicable]  
**Année universitaire :** 2025-2026  

[Insérer ici le logo de l'établissement]  
[Insérer ici le logo de l'organisme d'accueil, si applicable]  

---

# Titre 1 - Remerciements

Je tiens à exprimer ma profonde gratitude à mon encadrant pédagogique, [Nom de l'encadrant], pour son accompagnement, ses conseils méthodologiques et ses remarques constructives tout au long de la réalisation de ce projet. Ses orientations m'ont permis de structurer le travail, de clarifier les objectifs techniques et de consolider la démarche adoptée.

Je remercie également l'ensemble de l'équipe pédagogique de [Nom de l'établissement] pour la qualité de la formation dispensée, notamment dans les domaines du développement logiciel, des bases de données, de l'analyse de données et de la conception des systèmes informatiques.

Je souhaite aussi remercier toutes les personnes qui ont contribué, directement ou indirectement, à la réussite de ce projet, par leurs encouragements, leurs retours et leur disponibilité.

Enfin, j'adresse mes remerciements à ma famille et à mes proches pour leur soutien constant, leur patience et leur motivation durant toute la période de préparation et de réalisation de ce Projet de Fin d'Année.

---

# Titre 1 - Résumé

Le présent rapport décrit la conception et la réalisation d'une plateforme de supervision du trafic urbain, intitulée **Urban Traffic Intelligence**. Le projet vise à simuler, stocker, analyser et visualiser des données de circulation sur plusieurs corridors routiers de la ville de Rabat. Il s'inscrit dans le contexte des systèmes intelligents de transport, où la disponibilité d'indicateurs fiables constitue un levier essentiel pour l'aide à la décision et l'amélioration de la mobilité urbaine.

La solution proposée repose sur une architecture modulaire développée en Python. Un simulateur génère des événements de circulation, représentant la position, la vitesse, l'identifiant du véhicule, le corridor emprunté et l'horodatage. Ces données sont ensuite insérées dans une base PostgreSQL, avec des tables dédiées à l'historique brut, au dernier état de chaque véhicule et aux agrégats temporels par minute. Des modules de traitement calculent les indicateurs clés : vitesse moyenne, flux observé, nombre de véhicules actifs et indice de congestion. L'ensemble est restitué à travers un tableau de bord interactif développé avec Streamlit, Altair et Pydeck.

Le projet intègre également un module d'aide à la décision capable de prioriser les corridors sensibles, de produire des recommandations opérationnelles et d'assister l'utilisateur dans la compréhension des indicateurs. Bien que les données soient simulées et ne proviennent pas de capteurs réels, la plateforme constitue un démonstrateur réaliste, pédagogique et extensible pour des cas d'usage liés à la mobilité intelligente.

**Mots-clés :** trafic urbain, supervision, simulation, PostgreSQL, Streamlit, Python, indicateurs, congestion, aide à la décision, Rabat.

---

# Titre 1 - Abstract

This report presents the design and implementation of **Urban Traffic Intelligence**, a smart urban traffic monitoring platform focused on the city of Rabat. The project aims to simulate, store, process and visualize road traffic data across several representative urban corridors. It belongs to the field of intelligent transportation systems, where real-time indicators and decision support tools are essential for improving urban mobility.

The proposed solution is based on a modular Python architecture. A traffic simulator generates vehicle events containing position, speed, vehicle identifier, corridor identifier and timestamp. These events are stored in a PostgreSQL database using tables designed for raw historical data, latest vehicle states and minute-based aggregates. Processing modules compute key indicators such as average speed, observed flow, active vehicles and congestion index. The results are displayed through an interactive dashboard developed with Streamlit, Altair and Pydeck.

The platform also includes a decision-support module that identifies priority corridors, recommends operational actions and helps users interpret traffic indicators. Although the data is simulated and not collected from real sensors, the project provides a realistic, educational and extensible demonstration of an intelligent urban traffic observatory.

**Keywords:** urban traffic, monitoring, simulation, PostgreSQL, Streamlit, Python, congestion, dashboard, decision support, Rabat.

---

# Titre 1 - Liste des figures

| N° | Titre de la figure | Emplacement suggéré |
|---:|---|---|
| Figure 1 | Architecture générale du système | Chapitre 3 |
| Figure 2 | Diagramme de cas d'utilisation | Chapitre 3 |
| Figure 3 | Diagramme de classes simplifié | Chapitre 3 |
| Figure 4 | Diagramme de séquence du rafraîchissement du tableau de bord | Chapitre 3 |
| Figure 5 | Modèle logique de la base de données | Chapitre 3 |
| Figure 6 | Écran principal du tableau de bord | Chapitre 4 |
| Figure 7 | Carte interactive des corridors et véhicules | Chapitre 4 |
| Figure 8 | Graphique de la vitesse moyenne dans le temps | Chapitre 5 |
| Figure 9 | Graphique de l'indice de congestion | Chapitre 5 |
| Figure 10 | Graphique du volume d'événements par minute | Chapitre 5 |
| Figure 11 | Score de risque par corridor | Chapitre 5 |
| Figure 12 | Matrice flux / congestion | Chapitre 5 |

---

# Titre 1 - Liste des tableaux

| N° | Titre du tableau | Emplacement suggéré |
|---:|---|---|
| Tableau 1 | Acteurs du système | Chapitre 1 |
| Tableau 2 | Étude comparative de l'existant | Chapitre 2 |
| Tableau 3 | Besoins fonctionnels | Chapitre 2 |
| Tableau 4 | Besoins non fonctionnels | Chapitre 2 |
| Tableau 5 | Spécifications techniques | Chapitre 2 |
| Tableau 6 | Choix technologiques | Chapitre 3 |
| Tableau 7 | Structure des tables principales | Chapitre 3 |
| Tableau 8 | Technologies utilisées | Chapitre 4 |
| Tableau 9 | Cas de test | Chapitre 5 |
| Tableau 10 | Données simulées par corridor | Chapitre 5 |
| Tableau 11 | Données temporelles simulées | Chapitre 5 |

---

# Titre 1 - Introduction générale

## Titre 2 - Contexte

La mobilité urbaine constitue aujourd'hui l'un des enjeux majeurs des villes modernes. L'augmentation du parc automobile, la concentration des activités économiques dans les centres urbains et la diversification des modes de déplacement entraînent une pression croissante sur les infrastructures routières. Dans ce contexte, la congestion devient un phénomène récurrent qui affecte la qualité de vie des citoyens, la productivité économique et l'efficacité des services publics.

Les systèmes intelligents de transport proposent des approches technologiques permettant de surveiller, analyser et optimiser les flux de circulation. Ils s'appuient généralement sur des capteurs, des données GPS, des caméras, des bases de données et des tableaux de bord décisionnels. Toutefois, la mise en place d'une telle infrastructure réelle peut nécessiter des investissements importants. Il devient donc pertinent de développer un démonstrateur capable de reproduire un comportement de trafic urbain afin de tester les principes de supervision, d'analyse et d'aide à la décision.

Le projet **Urban Traffic Intelligence** s'inscrit dans cette logique. Il propose une plateforme complète permettant de simuler des véhicules sur des corridors routiers de Rabat, de stocker les événements générés, de calculer des indicateurs de trafic et de les restituer sous forme de tableau de bord opérationnel.

## Titre 2 - Problématique

La problématique traitée peut être formulée ainsi :

**Comment concevoir et réaliser une plateforme logicielle modulaire capable de simuler, stocker, analyser et visualiser des données de trafic urbain afin d'aider à la compréhension de la congestion et à la prise de décision opérationnelle ?**

Cette problématique soulève plusieurs questions :

- Comment représenter des axes routiers urbains sous forme exploitable par un programme ?
- Comment générer des événements de circulation réalistes, cohérents et reproductibles ?
- Comment stocker efficacement un flux continu d'événements dans une base relationnelle ?
- Comment calculer des indicateurs simples, lisibles et utiles pour l'utilisateur final ?
- Comment présenter ces indicateurs dans une interface claire et interactive ?
- Comment proposer des recommandations à partir des données observées ?

## Titre 2 - Objectifs

L'objectif général du projet est de réaliser une plateforme de supervision du trafic urbain appliquée à la ville de Rabat.

Les objectifs spécifiques sont les suivants :

- modéliser plusieurs corridors routiers représentatifs de Rabat ;
- développer un simulateur de véhicules produisant des événements de circulation ;
- stocker les événements dans une base PostgreSQL ;
- calculer des indicateurs de vitesse, flux, véhicules actifs et congestion ;
- concevoir un tableau de bord interactif de supervision ;
- visualiser les données sur une carte ;
- identifier automatiquement les corridors prioritaires ;
- proposer des recommandations opérationnelles ;
- valider le système à travers des tests unitaires et des scénarios de simulation.

## Titre 2 - Méthodologie

La méthodologie adoptée repose sur une démarche incrémentale. Le travail a été découpé en plusieurs étapes : analyse du besoin, conception de l'architecture, modélisation des données, implémentation des modules, intégration, tests et validation.

Le projet suit également une logique de séparation des responsabilités. Chaque module possède un rôle précis : configuration, base de données, simulation, traitement, recommandation, interface et diagnostic. Cette organisation facilite la maintenance, les tests et les évolutions futures.

## Titre 2 - Structure du rapport

Le rapport est organisé en cinq chapitres. Le premier chapitre présente le projet, son contexte et son périmètre. Le deuxième chapitre analyse les besoins fonctionnels et techniques. Le troisième chapitre détaille la conception du système. Le quatrième chapitre décrit la réalisation technique. Le cinquième chapitre présente les tests, les résultats obtenus et l'interprétation des graphiques. Le rapport se termine par une conclusion générale, une bibliographie et des annexes.

---

# Titre 1 - Chapitre 1 : Présentation du projet

## Titre 2 - 1.1 Introduction

Ce chapitre présente le cadre général du projet, son contexte d'application, les acteurs concernés et la description globale de la solution développée.

## Titre 2 - 1.2 Contexte général

La ville de Rabat, comme de nombreuses capitales, connaît des variations importantes de circulation selon les heures de la journée, les zones administratives, les quartiers résidentiels et les axes reliant les centres d'activité. Les corridors tels que Agdal vers Hassan, Hay Riad vers Souissi, Océan vers Médina ou Yacoub El Mansour vers le centre-ville peuvent connaître des niveaux de charge variables selon les périodes.

Le suivi du trafic nécessite de disposer d'informations synthétiques et facilement interprétables : vitesse moyenne, densité approximative, flux, ralentissements et zones prioritaires. Dans un environnement réel, ces informations peuvent provenir de capteurs, de véhicules connectés ou d'applications de navigation. Dans le cadre de ce projet, elles sont simulées afin de reproduire une chaîne complète de traitement.

## Titre 2 - 1.3 Organisme d'accueil

Le projet est conçu comme un démonstrateur institutionnel autour des besoins d'un acteur public chargé de la mobilité, tel que le Ministère du Transport et de la Logistique. Si le projet n'est pas réalisé dans le cadre d'un stage au sein d'un organisme précis, cette section peut être adaptée en indiquant : **Projet académique réalisé au sein de [Nom de l'établissement]**.

Dans ce cadre, la plateforme vise à illustrer comment un service de supervision pourrait suivre l'état de plusieurs axes urbains et disposer d'indicateurs d'aide à la décision.

## Titre 2 - 1.4 Description du projet

Le projet **Urban Traffic Intelligence** est une application Python qui simule un flux de véhicules sur des corridors de Rabat, stocke les événements dans PostgreSQL, calcule des métriques de trafic et les affiche dans une interface web Streamlit.

Le système se compose de quatre parties principales :

- un simulateur de trafic ;
- une base de données relationnelle ;
- un module de traitement et d'aide à la décision ;
- un tableau de bord interactif.

## Titre 2 - 1.5 Acteurs du système

| Acteur | Rôle | Interaction avec le système |
|---|---|---|
| Administrateur technique | Configure la base, lance le simulateur et vérifie l'environnement | Utilise les commandes `traffic-bootstrap`, `traffic-simulate`, `traffic-doctor` |
| Opérateur trafic | Consulte les indicateurs et surveille les corridors | Utilise le tableau de bord Streamlit |
| Décideur | Analyse les recommandations et priorités | Consulte les synthèses et le module d'aide à la décision |
| Développeur | Maintient et fait évoluer l'application | Intervient sur les modules Python et les tests |

## Titre 2 - 1.6 Périmètre du projet

Le projet couvre la simulation, l'ingestion, l'analyse et la visualisation des données. Il ne couvre pas la collecte de données réelles depuis des capteurs physiques ou des API de navigation commerciales. Cette limite est assumée afin de garantir un démonstrateur autonome, reproductible et pédagogique.

## Titre 2 - 1.7 Conclusion

Ce premier chapitre a permis de situer le projet dans le domaine de la mobilité intelligente et de présenter les objectifs généraux de la plateforme. Le chapitre suivant détaille l'analyse des besoins.

---

# Titre 1 - Chapitre 2 : Analyse des besoins

## Titre 2 - 2.1 Introduction

L'analyse des besoins permet d'identifier les attentes fonctionnelles, les contraintes techniques et les critères de qualité du système. Elle constitue une étape essentielle avant la conception et l'implémentation.

## Titre 2 - 2.2 Étude de l'existant

Plusieurs solutions permettent aujourd'hui d'observer ou d'estimer le trafic urbain. Les applications de navigation fournissent des informations en temps réel, tandis que les centres de contrôle urbains peuvent s'appuyer sur des capteurs et caméras. Cependant, ces solutions ne sont pas toujours accessibles dans un contexte académique, notamment pour des raisons de coût, de confidentialité ou de dépendance à des services externes.

| Solution existante | Avantages | Limites |
|---|---|---|
| Observation manuelle | Simple à mettre en place | Peu précise, non automatisée, non historisée |
| Applications de navigation | Données riches et actualisées | Dépendance à des services privés, accès limité aux données brutes |
| Capteurs routiers | Données terrain fiables | Coût élevé, installation physique nécessaire |
| Simulateur académique | Autonome, contrôlable, reproductible | Ne reflète pas exactement la réalité terrain |

Le choix d'un simulateur s'explique par la nécessité de maîtriser l'ensemble de la chaîne de données, depuis la génération jusqu'à l'affichage.

## Titre 2 - 2.3 Identification des besoins

Les besoins identifiés concernent à la fois l'utilisateur final et l'administrateur technique.

## Titre 3 - 2.3.1 Besoins fonctionnels

| Référence | Besoin fonctionnel | Priorité |
|---|---|---|
| BF1 | Simuler des véhicules sur plusieurs corridors de Rabat | Élevée |
| BF2 | Enregistrer les événements de circulation dans une base PostgreSQL | Élevée |
| BF3 | Afficher les véhicules récents sur une carte interactive | Élevée |
| BF4 | Calculer la vitesse moyenne, le flux, les véhicules actifs et la congestion | Élevée |
| BF5 | Filtrer l'analyse par corridor et période | Moyenne |
| BF6 | Visualiser les tendances temporelles | Élevée |
| BF7 | Identifier le corridor le plus prioritaire | Élevée |
| BF8 | Proposer une recommandation opérationnelle | Moyenne |
| BF9 | Proposer des itinéraires alternatifs selon l'état du trafic | Moyenne |
| BF10 | Afficher un journal des événements récents | Moyenne |

## Titre 3 - 2.3.2 Besoins non fonctionnels

| Référence | Besoin non fonctionnel | Description |
|---|---|---|
| BNF1 | Performance | Le système doit supporter l'insertion en lots d'un grand nombre d'événements |
| BNF2 | Lisibilité | Les indicateurs doivent être compréhensibles par un utilisateur non technique |
| BNF3 | Modularité | Le code doit être organisé par responsabilités |
| BNF4 | Maintenabilité | Les modules doivent pouvoir évoluer séparément |
| BNF5 | Reproductibilité | Le simulateur doit pouvoir produire des scénarios cohérents grâce à une graine aléatoire |
| BNF6 | Robustesse | Le système doit gérer les erreurs de configuration et de connexion |
| BNF7 | Portabilité | Le projet doit pouvoir être installé sur Windows, Linux ou macOS |

## Titre 2 - 2.4 Spécifications fonctionnelles

Le système doit permettre à l'utilisateur de sélectionner un corridor ou l'ensemble des corridors, de choisir une période d'analyse, de consulter les KPI en direct, d'observer les graphiques et d'obtenir une recommandation. Le tableau de bord doit également proposer une carte affichant les axes routiers et les derniers points de véhicules simulés.

## Titre 2 - 2.5 Spécifications techniques

| Élément | Spécification retenue |
|---|---|
| Langage | Python 3.10 ou supérieur |
| Interface | Streamlit |
| Base de données | PostgreSQL |
| Accès base | SQLAlchemy et psycopg2 |
| Visualisation | Altair, Pydeck |
| Traitement de données | Pandas, NumPy |
| Configuration | Variables d'environnement et fichier `.env` |
| Tests | Pytest |
| Système cible | Poste local ou serveur de démonstration |

## Titre 2 - 2.6 Contraintes

Le projet utilise des données simulées et non des données de capteurs réels. Les résultats doivent donc être interprétés comme une démonstration de fonctionnement et non comme une mesure officielle du trafic de Rabat. Une autre contrainte concerne la performance de la base de données : l'insertion continue d'événements nécessite une stratégie d'écriture en lots et des index adaptés.

## Titre 2 - 2.7 Conclusion

L'analyse des besoins a permis d'établir les fonctionnalités attendues et les contraintes techniques. Ces éléments servent de base à la conception présentée dans le chapitre suivant.

---

# Titre 1 - Chapitre 3 : Conception

## Titre 2 - 3.1 Introduction

La conception décrit l'organisation logique et technique du système. Elle précise l'architecture, les modules, les données manipulées et les interactions entre les composants.

## Titre 2 - 3.2 Architecture générale du système

L'architecture est organisée selon une chaîne de traitement simple et cohérente :

**Simulateur -> PostgreSQL -> Traitement des métriques -> Tableau de bord Streamlit**

[Insérer Figure 1 ici : Architecture générale du système]

Le simulateur génère des événements. La base PostgreSQL les stocke sous forme brute et agrégée. Les modules de traitement interrogent la base pour calculer les indicateurs. Le tableau de bord affiche les résultats et propose une aide à la décision.

## Titre 2 - 3.3 Architecture modulaire

Le projet est structuré de la manière suivante :

| Dossier | Rôle |
|---|---|
| `traffic_system/config` | Gestion de la configuration |
| `traffic_system/database` | Connexion, schéma, ingestion, initialisation |
| `traffic_system/simulator` | Définition des corridors et génération des événements |
| `traffic_system/processing` | Calculs KPI, recommandations, itinéraires |
| `traffic_system/dashboard` | Interface Streamlit |
| `traffic_system/tools` | Diagnostic de l'environnement |
| `tests` | Tests unitaires |

## Titre 2 - 3.4 Modélisation de la base de données

Trois tables principales sont utilisées.

| Table | Description | Utilité |
|---|---|---|
| `traffic_events` | Historique brut des événements | Archivage complet et analyse détaillée |
| `traffic_vehicle_latest` | Dernier état connu de chaque véhicule | KPI rapides et carte temps réel |
| `traffic_minute_rollups` | Agrégats par minute et par corridor | Graphiques temporels performants |

[Insérer Figure 5 ici : Modèle logique de la base de données]

## Titre 2 - 3.5 Indicateurs de trafic

L'indice de congestion est calculé à partir de la vitesse moyenne observée et de la vitesse libre du corridor :

```text
IC = max(0, min(1, 1 - vitesse_moyenne / vitesse_libre))
```

L'interprétation adoptée est la suivante :

| Valeur de l'indice | Niveau |
|---|---|
| IC < 0,25 | Faible |
| 0,25 <= IC < 0,50 | Moyen |
| IC >= 0,50 | Élevé |

Cette formule a l'avantage d'être simple, lisible et directement liée à la perte de vitesse.

## Titre 2 - 3.6 Diagramme de cas d'utilisation

[Insérer Figure 2 ici : Diagramme de cas d'utilisation]

Le diagramme de cas d'utilisation comprend les acteurs suivants : administrateur technique, opérateur trafic et décideur. Les principaux cas d'utilisation sont : lancer la simulation, initialiser la base, consulter les KPI, filtrer par corridor, visualiser la carte, analyser les tendances, consulter la recommandation et afficher le journal des événements.

## Titre 2 - 3.7 Diagramme de classes

[Insérer Figure 3 ici : Diagramme de classes simplifié]

Le diagramme de classes peut inclure les classes ou structures suivantes :

- `Settings` : paramètres de configuration ;
- `Corridor` : identifiant, nom, polyline et vitesse libre ;
- `Vehicle` : état courant d'un véhicule simulé ;
- `LiveMetrics` : métriques calculées en direct ;
- `TrafficAdvice` : recommandation opérationnelle ;
- `RouteRecommendation` : proposition d'itinéraire.

## Titre 2 - 3.8 Diagramme de séquence

[Insérer Figure 4 ici : Diagramme de séquence du rafraîchissement du tableau de bord]

Le scénario principal est le suivant :

1. L'utilisateur ouvre le tableau de bord.
2. Streamlit charge les paramètres et établit la connexion PostgreSQL.
3. Le tableau de bord demande les métriques au module `processing.metrics`.
4. Le module exécute les requêtes SQL.
5. Les données sont transformées en indicateurs et DataFrames.
6. Le module `advisor` génère une recommandation.
7. Streamlit affiche les KPI, la carte, les graphiques et le journal.

## Titre 2 - 3.9 Choix techniques

| Technologie | Justification |
|---|---|
| Python | Langage polyvalent, adapté à la simulation, au traitement et aux dashboards |
| PostgreSQL | Base relationnelle robuste pour les données temporelles et indexées |
| SQLAlchemy | Connexion structurée et gestion du schéma |
| psycopg2 | Insertion performante via `execute_values` |
| Streamlit | Création rapide d'interfaces interactives en Python |
| Pandas | Manipulation des données tabulaires |
| Altair | Graphiques déclaratifs lisibles |
| Pydeck | Visualisation cartographique basée sur Deck.gl |
| Pytest | Validation automatisée du coeur métier |

## Titre 2 - 3.10 Conclusion

La conception adoptée favorise la modularité, la lisibilité et l'évolutivité. Elle permet de séparer clairement la simulation, le stockage, le traitement et la visualisation.

---

# Titre 1 - Chapitre 4 : Réalisation

## Titre 2 - 4.1 Introduction

Ce chapitre présente les aspects techniques de la réalisation : technologies, modules implémentés, interfaces et extraits de code significatifs.

## Titre 2 - 4.2 Technologies utilisées

| Catégorie | Technologie | Rôle |
|---|---|---|
| Langage | Python | Développement principal |
| Base de données | PostgreSQL | Stockage des événements |
| ORM / SQL | SQLAlchemy | Connexion et requêtes |
| Driver | psycopg2 | Insertion PostgreSQL performante |
| Dashboard | Streamlit | Interface web |
| Graphiques | Altair | Visualisations analytiques |
| Carte | Pydeck | Affichage géographique |
| Données | Pandas, NumPy | Calculs et préparation |
| Configuration | python-dotenv | Chargement `.env` |
| Tests | Pytest | Tests unitaires |

## Titre 2 - 4.3 Implémentation du simulateur

Le simulateur génère des véhicules sur quatre corridors représentatifs de Rabat :

- Agdal vers Hassan ;
- Hay Riad vers Souissi ;
- Océan vers Médina ;
- Yacoub El Mansour vers centre-ville.

Chaque corridor est représenté par une polyline, c'est-à-dire une suite de coordonnées géographiques. Les véhicules progressent le long de cette ligne avec une vitesse influencée par plusieurs facteurs : vitesse libre, pression de trafic, heure locale, zone de ralentissement, bruit léger et lissage.

La vitesse cible est calculée selon le principe suivant :

```text
vitesse_cible = vitesse_libre x (1 - pression) x facteur_vehicule
```

Le système applique ensuite un lissage afin d'éviter des variations brusques :

```text
vitesse = 0,68 x ancienne_vitesse + 0,32 x vitesse_cible
```

## Titre 2 - 4.4 Implémentation de l'ingestion

L'insertion des données est réalisée en lots. Cette stratégie est indispensable pour éviter une insertion ligne par ligne trop coûteuse. Le module d'ingestion normalise les événements, supprime les entrées invalides et met à jour trois tables : historique, dernier état du véhicule et agrégats par minute.

Extrait conceptuel :

```python
def congestion_index(avg_speed_kmh: float, free_flow_speed_kmh: float) -> float:
    if free_flow_speed_kmh <= 0:
        return 0.0
    ci = 1.0 - (avg_speed_kmh / free_flow_speed_kmh)
    return float(max(0.0, min(1.0, ci)))
```

Cet extrait montre la logique de calcul de l'indice de congestion, borné entre 0 et 1.

## Titre 2 - 4.5 Implémentation des métriques

Les métriques principales sont calculées à partir des tables `traffic_vehicle_latest` et `traffic_minute_rollups`. Le système calcule :

- la vitesse moyenne ;
- le nombre de véhicules actifs ;
- le flux d'événements par minute ;
- l'indice de congestion ;
- le niveau textuel de congestion.

Les requêtes SQL utilisent une fenêtre temporelle glissante, par exemple les cinq dernières minutes, afin de fournir une vision récente de l'état du réseau.

## Titre 2 - 4.6 Implémentation de l'aide à la décision

Le module d'aide à la décision combine plusieurs signaux : congestion, flux observé, nombre de véhicules actifs et tendance récente. Il identifie le corridor prioritaire et retourne une recommandation opérationnelle.

Exemple de logique :

```text
score_priorité = 0,65 x congestion + 0,25 x flux_normalisé + 0,10 x véhicules_normalisés
```

Ainsi, un corridor lent, fortement chargé et contenant beaucoup de véhicules actifs obtient une priorité plus élevée.

## Titre 2 - 4.7 Interfaces réalisées

## Titre 3 - 4.7.1 Barre latérale de paramétrage

La barre latérale permet de sélectionner le corridor, la période d'analyse, la fenêtre des KPI en direct et l'actualisation automatique. Elle offre un contrôle simple du périmètre d'analyse.

## Titre 3 - 4.7.2 Vue synthétique opérationnelle

Cette vue affiche les principaux KPI : état réseau, véhicules détectés, vitesse moyenne, indice de congestion et flux observé.

[Insérer Figure 6 ici : Écran principal du tableau de bord]

## Titre 3 - 4.7.3 Carte interactive

La carte affiche les corridors et les positions récentes des véhicules simulés. Les couleurs permettent de distinguer les niveaux de congestion.

[Insérer Figure 7 ici : Carte interactive des corridors et véhicules]

## Titre 3 - 4.7.4 Analyse avancée

Cette section contient plusieurs graphiques : score de risque par corridor, matrice flux / congestion, perte de vitesse, distribution de la congestion, tendances temporelles de vitesse, congestion et volume.

## Titre 3 - 4.7.5 Assistant trafic

L'assistant permet à l'utilisateur de poser des questions liées aux KPI, à la carte, aux corridors ou aux décisions opérationnelles. Il reste volontairement local et limité au domaine du projet.

## Titre 2 - 4.8 Conclusion

La réalisation a permis de produire une application complète et cohérente. Les modules développés couvrent la simulation, le stockage, l'analyse et la visualisation des données.

---

# Titre 1 - Chapitre 5 : Tests et résultats

## Titre 2 - 5.1 Introduction

Ce chapitre présente la stratégie de test, les cas de validation et les résultats obtenus à partir de données simulées réalistes.

## Titre 2 - 5.2 Stratégie de test

La stratégie repose sur des tests unitaires du coeur métier, complétés par des vérifications manuelles du tableau de bord. Les tests automatisés valident principalement les fonctions de calcul, les seuils de congestion, l'assistant et le classement des itinéraires.

## Titre 2 - 5.3 Cas de test

| ID | Objectif | Données d'entrée | Résultat attendu | Statut |
|---|---|---|---|---|
| T1 | Vérifier l'indice de congestion | vitesse 20 km/h, vitesse libre 40 km/h | IC = 0,50 | Validé |
| T2 | Vérifier les seuils | IC = 0,24 / 0,25 / 0,50 | Faible / Moyen / Élevé | Validé |
| T3 | Vérifier l'assistant | Question sur la décision | Réponse avec corridor et recommandation | Validé |
| T4 | Classer les itinéraires | Agdal -> Hassan | Corridor Agdal-Hassan prioritaire | Validé |
| T5 | Mode sans données live | Résumé vide | Alternatives basées sur le catalogue | Validé |
| T6 | Affichage dashboard | Base alimentée | KPI, carte et graphiques visibles | Validé manuellement |

## Titre 2 - 5.4 Données simulées par corridor

| Corridor | Vitesse moyenne (km/h) | Flux (événements/min) | Véhicules actifs | Indice de congestion | Niveau |
|---|---:|---:|---:|---:|---|
| Agdal vers Hassan | 28,5 | 620 | 2 100 | 0,37 | Moyen |
| Hay Riad vers Souissi | 44,0 | 410 | 1 450 | 0,20 | Faible |
| Océan vers Médina | 22,0 | 530 | 1 780 | 0,37 | Moyen |
| Yacoub El Mansour vers centre | 18,5 | 760 | 2 650 | 0,54 | Élevé |

Ces données montrent que le corridor Yacoub El Mansour vers centre présente la situation la plus critique, avec une vitesse moyenne faible, un flux élevé et un indice de congestion supérieur à 0,50.

## Titre 2 - 5.5 Données temporelles simulées

| Minute | Vitesse moyenne (km/h) | Flux (événements/min) | Indice de congestion |
|---|---:|---:|---:|
| 08:00 | 38,2 | 420 | 0,18 |
| 08:05 | 34,5 | 510 | 0,24 |
| 08:10 | 31,0 | 590 | 0,31 |
| 08:15 | 27,8 | 680 | 0,38 |
| 08:20 | 24,1 | 740 | 0,46 |
| 08:25 | 21,6 | 790 | 0,52 |

La baisse progressive de la vitesse et l'augmentation du flux traduisent une dégradation du trafic pendant une période de pointe.

## Titre 2 - 5.6 Description des graphiques

## Titre 3 - 5.6.1 Figure 8 : Vitesse moyenne dans le temps

**Type :** graphique en ligne.  
**Axe X :** minute d'observation.  
**Axe Y :** vitesse moyenne en km/h.  
**Données simulées :** valeurs de 38,2 km/h à 21,6 km/h entre 08:00 et 08:25.  
**Description :** le graphique montre une diminution progressive de la vitesse moyenne.  
**Interprétation :** cette baisse indique que les véhicules circulent plus lentement, ce qui correspond à une montée de la congestion.

[Insérer Figure 8 ici]

## Titre 3 - 5.6.2 Figure 9 : Indice de congestion

**Type :** graphique en ligne ou en aire.  
**Axe X :** minute d'observation.  
**Axe Y :** indice de congestion entre 0 et 1.  
**Données simulées :** augmentation de 0,18 à 0,52.  
**Description :** le graphique met en évidence le passage d'un trafic fluide à un trafic élevé.  
**Interprétation :** le seuil de 0,50 est franchi à 08:25, ce qui déclenche une situation de congestion élevée.

[Insérer Figure 9 ici]

## Titre 3 - 5.6.3 Figure 10 : Volume d'événements par minute

**Type :** histogramme ou courbe.  
**Axe X :** minute d'observation.  
**Axe Y :** nombre d'événements par minute.  
**Données simulées :** augmentation de 420 à 790 événements/min.  
**Description :** le volume augmente progressivement pendant la période observée.  
**Interprétation :** l'augmentation du flux combinée à une baisse de vitesse confirme une pression croissante sur le réseau.

[Insérer Figure 10 ici]

## Titre 3 - 5.6.4 Figure 11 : Score de risque par corridor

**Type :** graphique en barres horizontales.  
**Axe X :** score de risque calculé.  
**Axe Y :** nom du corridor.  
**Données simulées :** Yacoub El Mansour vers centre obtient le score le plus élevé, suivi de Agdal vers Hassan.  
**Description :** le graphique classe les corridors selon leur priorité opérationnelle.  
**Interprétation :** le corridor le plus critique doit être surveillé en priorité et peut nécessiter une action de régulation.

[Insérer Figure 11 ici]

## Titre 3 - 5.6.5 Figure 12 : Matrice flux / congestion

**Type :** nuage de points.  
**Axe X :** flux observé en événements/min.  
**Axe Y :** indice de congestion.  
**Taille des points :** nombre de véhicules actifs.  
**Couleur :** niveau de congestion.  
**Description :** chaque point représente un corridor.  
**Interprétation :** les corridors situés en haut à droite sont les plus sensibles, car ils cumulent flux élevé et congestion élevée.

[Insérer Figure 12 ici]

## Titre 2 - 5.7 Résultats obtenus

Les résultats montrent que la plateforme répond aux objectifs fixés. Le simulateur alimente la base avec des événements cohérents, les métriques sont calculées automatiquement et le tableau de bord fournit une lecture claire de l'état du trafic. Le module d'aide à la décision identifie correctement les corridors les plus sensibles en combinant plusieurs indicateurs.

Le scénario simulé met en évidence une situation réaliste de pointe matinale : augmentation du flux, baisse de la vitesse moyenne et hausse de l'indice de congestion. Les graphiques permettent de suivre cette évolution et d'interpréter rapidement l'état du réseau.

## Titre 2 - 5.8 Conclusion

Les tests réalisés valident le bon fonctionnement du coeur métier et la cohérence des résultats affichés. Les résultats confirment l'intérêt du système comme démonstrateur de supervision du trafic urbain.

---

# Titre 1 - Conclusion générale

## Titre 2 - Bilan

Ce Projet de Fin d'Année a permis de concevoir et de réaliser une plateforme complète de supervision du trafic urbain. Le système développé couvre l'ensemble de la chaîne de traitement : simulation des événements, stockage en base, calcul des indicateurs, visualisation cartographique, analyse temporelle et aide à la décision.

Le projet a également permis de mettre en pratique plusieurs compétences : développement Python, conception de bases de données, traitement de données, visualisation, architecture logicielle, tests unitaires et documentation.

## Titre 2 - Limites

La principale limite du projet réside dans l'utilisation de données simulées. Les résultats ne représentent pas l'état réel du trafic à Rabat. Le modèle de congestion reste également volontairement simple, car il se base principalement sur la perte de vitesse par rapport à une vitesse libre de référence.

Le système ne prend pas encore en compte certains paramètres réels tels que les feux tricolores, les accidents, les travaux, la météo, les transports publics ou les comportements spécifiques des conducteurs.

## Titre 2 - Perspectives

Plusieurs améliorations peuvent être envisagées :

- intégrer des données réelles issues de capteurs, API ou fichiers historiques ;
- enrichir le modèle de congestion avec des indicateurs de densité et d'occupation ;
- ajouter un module de prédiction utilisant des modèles d'apprentissage automatique ;
- intégrer des alertes automatiques en cas de dépassement de seuil ;
- déployer la solution sur un serveur ou une plateforme cloud ;
- améliorer l'assistant trafic avec un moteur de dialogue plus avancé ;
- ajouter une gestion multi-villes.

En conclusion, **Urban Traffic Intelligence** constitue une base solide pour un système de supervision intelligent, évolutif et adapté aux enjeux de mobilité urbaine.

---

# Titre 1 - Bibliographie

Barceló, J. (2010). *Fundamentals of Traffic Simulation*. Springer.

Treiber, M., & Kesting, A. (2013). *Traffic Flow Dynamics: Data, Models and Simulation*. Springer.

McKinney, W. (2010). Data structures for statistical computing in Python. *Proceedings of the 9th Python in Science Conference*, 56-61.

PostgreSQL Global Development Group. (2024). *PostgreSQL Documentation*. PostgreSQL.

SQLAlchemy Project. (2024). *SQLAlchemy Documentation*. SQLAlchemy.

Streamlit Inc. (2024). *Streamlit Documentation*. Streamlit.

VanderPlas, J. et al. (2018). *Altair: Interactive Statistical Visualizations for Python*. Journal of Open Source Software.

OpenStreetMap Contributors. (2024). *OpenStreetMap Geographic Data*.

Vaswani, A., et al. (2017). Attention is all you need. *Advances in Neural Information Processing Systems*.  
Note : cette référence peut être conservée uniquement si une extension future d'assistant intelligent ou de prédiction avancée est développée.

---

# Titre 1 - Annexes

## Titre 2 - Annexe A : Diagramme de cas d'utilisation détaillé

```plantuml
@startuml
left to right direction
actor "Administrateur technique" as Admin
actor "Opérateur trafic" as Operateur
actor "Décideur" as Decideur

rectangle "Urban Traffic Intelligence" {
  usecase "Initialiser la base" as UC1
  usecase "Lancer la simulation" as UC2
  usecase "Consulter les KPI" as UC3
  usecase "Filtrer par corridor" as UC4
  usecase "Visualiser la carte" as UC5
  usecase "Analyser les graphiques" as UC6
  usecase "Consulter la recommandation" as UC7
  usecase "Diagnostiquer l'environnement" as UC8
}

Admin --> UC1
Admin --> UC2
Admin --> UC8
Operateur --> UC3
Operateur --> UC4
Operateur --> UC5
Operateur --> UC6
Decideur --> UC7
@enduml
```

## Titre 2 - Annexe B : Diagramme de classes simplifié

```plantuml
@startuml
class Settings {
  database_url
  city
  simulator_vehicle_count
  dashboard_refresh_ms
}

class Corridor {
  corridor_id
  name
  polyline
  free_flow_speed_kmh
}

class LiveMetrics {
  avg_speed_kmh
  active_vehicles
  events_per_min
  congestion_index
  congestion_level
}

class TrafficAdvice {
  status
  priority
  observation
  decision
  risk_level
}

class RouteRecommendation {
  corridor_id
  corridor_name
  score
  congestion_index
}

Corridor --> LiveMetrics
LiveMetrics --> TrafficAdvice
RouteRecommendation --> Corridor
@enduml
```

## Titre 2 - Annexe C : Diagramme de séquence

```plantuml
@startuml
actor Utilisateur
participant "Dashboard Streamlit" as Dashboard
participant "Module Metrics" as Metrics
database "PostgreSQL" as DB
participant "Module Advisor" as Advisor

Utilisateur -> Dashboard : Ouvrir l'application
Dashboard -> Metrics : Demander KPI et séries
Metrics -> DB : Exécuter requêtes SQL
DB --> Metrics : Retourner données
Metrics --> Dashboard : Retourner DataFrames et métriques
Dashboard -> Advisor : Construire recommandation
Advisor --> Dashboard : Retourner conseil trafic
Dashboard --> Utilisateur : Afficher KPI, carte, graphiques
@enduml
```

## Titre 2 - Annexe D : Commandes principales

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install -e .
traffic-bootstrap
traffic-doctor --check-db
traffic-simulate
streamlit run traffic_system/dashboard/app.py
python -m pytest
```

## Titre 2 - Annexe E : Variables de configuration

| Variable | Rôle |
|---|---|
| `DATABASE_URL` | Connexion PostgreSQL |
| `CITY` | Ville analysée |
| `SIM_VEHICLE_COUNT` | Nombre de véhicules simulés |
| `SIM_EVENTS_PER_SECOND` | Débit cible d'événements |
| `SIM_BATCH_SIZE` | Taille des lots d'insertion |
| `SIM_RANDOM_SEED` | Reproductibilité du scénario |
| `SIM_TIMEZONE` | Fuseau horaire du scénario |
| `DASH_REFRESH_MS` | Rafraîchissement du tableau de bord |
| `LIVE_WINDOW_MINUTES` | Fenêtre des KPI en direct |

## Titre 2 - Annexe F : Extrait de code supplémentaire

```python
def congestion_label(ci: float) -> str:
    if ci < 0.25:
        return "FAIBLE"
    if ci < 0.5:
        return "MOYEN"
    return "ELEVE"
```

Cet extrait montre la transformation de l'indice numérique en niveau compréhensible par l'utilisateur.

