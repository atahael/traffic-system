# MOURCHID : SYSTÈME INTELLIGENT DE SUPERVISION ET D’AIDE À LA DÉCISION POUR LE TRAFIC URBAIN À RABAT

Rapport de Projet de Fin d’Année

Filière : Informatique

Projet : Observatoire décisionnel du trafic urbain et de la mobilité

Ville d’étude : Rabat

---

# SOMMAIRE

REMERCIEMENTS

RÉSUMÉ

ABSTRACT

LISTE DES FIGURES

LISTE DES TABLEAUX

LISTE DES ABRÉVIATIONS

INTRODUCTION GÉNÉRALE

1. Contexte du projet
2. Problématique
3. Objectifs du projet
4. Organisation du rapport

CHAPITRE 1 : ÉTUDE DU CONTEXTE ET DE L’EXISTANT

1.1 Mobilité urbaine et congestion du trafic
1.2 Systèmes intelligents de transport
1.3 Analyse des solutions existantes
1.4 Limites de l’existant et solution proposée

CHAPITRE 2 : ANALYSE DES BESOINS

2.1 Présentation générale du système
2.2 Identification des acteurs
2.3 Besoins fonctionnels
2.4 Besoins non fonctionnels

CHAPITRE 3 : CONCEPTION DU SYSTÈME

3.1 Architecture générale du système
3.2 Conception de la base de données
3.3 Modélisation des corridors et des indicateurs
3.4 Diagrammes UML du système

CHAPITRE 4 : RÉALISATION ET IMPLÉMENTATION

4.1 Environnement technique utilisé
4.2 Implémentation du simulateur de trafic
4.3 Implémentation du traitement des données
4.4 Implémentation du tableau de bord et de l’aide à la décision

CHAPITRE 5 : TESTS ET VALIDATION

5.1 Stratégie de test
5.2 Tests réalisés
5.3 Résultats obtenus
5.4 Limites du système

CONCLUSION GÉNÉRALE

1. Synthèse du travail réalisé
2. Apports du projet
3. Perspectives d’amélioration

BIBLIOGRAPHIE / WEBOGRAPHIE

ANNEXES

Annexe A : Guide d’installation
Annexe B : Captures d’écran du dashboard
Annexe C : Schéma de la base de données
Annexe D : Résultats des tests

---

# REMERCIEMENTS

Avant de présenter ce travail, je tiens à exprimer ma gratitude à toutes les personnes qui ont contribué, directement ou indirectement, à la réalisation de ce projet de fin d’année.

Je remercie tout d’abord mes enseignants et mes encadrants pour leur accompagnement, leurs conseils et leurs orientations durant la période de réalisation du projet. Leurs remarques m’ont permis de mieux structurer mon travail, d’améliorer ma démarche et de comprendre l’importance d’une analyse claire avant la phase de développement.

Je remercie également l’ensemble de l’équipe pédagogique pour les connaissances transmises au cours de la formation, notamment dans les domaines de la programmation, des bases de données, de l’analyse des besoins, de la conception logicielle et de la réalisation d’applications informatiques.

Enfin, j’adresse mes remerciements à ma famille et à mes proches pour leur soutien, leurs encouragements et leur patience tout au long de ce travail.

---

# RÉSUMÉ

La gestion du trafic urbain constitue un enjeu important pour les grandes villes, notamment dans un contexte marqué par l’augmentation du nombre de véhicules et la croissance des déplacements quotidiens. Les embouteillages, la baisse de la vitesse moyenne et la difficulté d’identifier rapidement les axes les plus chargés nécessitent la mise en place d’outils capables de transformer les données de circulation en informations exploitables.

Ce projet, intitulé **Mourchid : Système intelligent de supervision et d’aide à la décision pour le trafic urbain à Rabat**, propose une plateforme informatique permettant de simuler, stocker, analyser et visualiser des données de trafic urbain. Le système repose sur un simulateur Python qui génère des événements de circulation sur plusieurs corridors de Rabat. Ces événements sont stockés dans une base de données PostgreSQL, puis exploités par des modules de traitement afin de calculer des indicateurs tels que la vitesse moyenne, le flux, le nombre de véhicules actifs et l’indice de congestion.

Les résultats sont présentés dans un tableau de bord interactif développé avec Streamlit. Celui-ci permet de consulter les indicateurs, d’observer les tendances, de visualiser les corridors sur une carte, de filtrer les données et d’obtenir une recommandation opérationnelle. Le projet intègre également un module d’aide à la décision capable d’identifier le corridor le plus prioritaire selon l’état du trafic.

Le système a été validé par des tests unitaires portant sur les calculs de congestion, le classement des itinéraires, les graphiques du dashboard et la croissance du simulateur. Les tests exécutés avec l’environnement virtuel du projet ont donné le résultat suivant : **10 tests réussis**.

Mots-clés : trafic urbain, mobilité, Rabat, simulation, PostgreSQL, Streamlit, indicateurs, congestion, aide à la décision.

---

# ABSTRACT

Urban traffic management is an important challenge for modern cities, especially with the continuous growth of vehicles and daily mobility needs. Congestion, decreasing average speed and the difficulty of identifying critical road axes require tools capable of transforming traffic data into useful information.

This project, entitled **Mourchid: Intelligent supervision and decision-support system for urban traffic in Rabat**, proposes a software platform for simulating, storing, analyzing and visualizing urban traffic data. The system is based on a Python simulator that generates traffic events on several corridors in Rabat. These events are stored in a PostgreSQL database and then processed to compute indicators such as average speed, traffic flow, active vehicles and congestion index.

The results are displayed through an interactive Streamlit dashboard. The dashboard allows users to view key indicators, analyze trends, visualize corridors on a map, filter data and obtain operational recommendations. The project also includes a decision-support module that identifies the most critical corridor according to traffic conditions.

The system was validated through unit tests covering congestion calculations, route ranking, dashboard charts and simulator growth. The tests executed in the project virtual environment produced the following result: **10 passed tests**.

Keywords: urban traffic, mobility, Rabat, simulation, PostgreSQL, Streamlit, indicators, congestion, decision support.

---

# LISTE DES FIGURES

Figure 1 : Principe général d’un système intelligent de supervision du trafic urbain

Figure 2 : Architecture générale du système Mourchid

Figure 3 : Flux de données du système

Figure 4 : Schéma conceptuel de la base de données

Figure 5 : Diagramme de cas d’utilisation

Figure 6 : Diagramme de classes

Figure 7 : Diagramme de séquence du scénario de consultation du dashboard

Figure 8 : Capture de l’interface principale du dashboard

Figure 9 : Capture de la carte de trafic et des corridors

Figure 10 : Capture des graphiques d’analyse du trafic

---

# LISTE DES TABLEAUX

Tableau 1 : Comparaison des solutions existantes

Tableau 2 : Acteurs du système

Tableau 3 : Besoins fonctionnels

Tableau 4 : Besoins non fonctionnels

Tableau 5 : Structure des modules du projet

Tableau 6 : Tables principales de la base de données

Tableau 7 : Indicateurs de trafic utilisés

Tableau 8 : Technologies utilisées

Tableau 9 : Tests réalisés

Tableau 10 : Résultats de validation fonctionnelle

---

# LISTE DES ABRÉVIATIONS

| Abréviation | Signification |
|---|---|
| PFA | Projet de Fin d’Année |
| ITS | Intelligent Transportation Systems |
| KPI | Key Performance Indicator |
| SGBD | Système de Gestion de Base de Données |
| SQL | Structured Query Language |
| GPS | Global Positioning System |
| API | Application Programming Interface |
| UML | Unified Modeling Language |
| CSV | Comma-Separated Values |
| PDF | Portable Document Format |

---

# INTRODUCTION GÉNÉRALE

## 1. Contexte du projet

La mobilité urbaine constitue aujourd’hui l’un des enjeux majeurs auxquels sont confrontées les grandes villes. Avec l’augmentation du nombre de véhicules, la concentration des activités administratives et économiques, ainsi que la croissance des déplacements quotidiens, les infrastructures routières deviennent de plus en plus sollicitées. Cette situation entraîne souvent des problèmes de circulation tels que les embouteillages, la baisse de la vitesse moyenne, l’allongement des temps de trajet et la difficulté de gérer efficacement les axes routiers les plus chargés.

Dans une ville comme Rabat, capitale administrative du Maroc, la circulation représente un enjeu important, notamment au niveau des axes reliant les quartiers résidentiels, administratifs et économiques. Les déplacements fréquents entre les différentes zones de la ville peuvent générer des situations de congestion, surtout pendant les heures de pointe. Pour mieux comprendre ces phénomènes, il devient nécessaire de disposer d’outils capables d’observer l’état du trafic, d’analyser les données disponibles et de présenter les résultats de manière claire.

Les systèmes intelligents de transport répondent à ce besoin en utilisant les technologies de l’information pour améliorer la gestion de la mobilité. Ces systèmes permettent de collecter des données, de les stocker, de les traiter et de les visualiser afin d’aider les responsables à prendre de meilleures décisions. Ils peuvent être utilisés pour surveiller les routes, détecter les zones congestionnées, analyser les tendances du trafic ou encore proposer des actions adaptées.

Le présent projet, intitulé **Mourchid : Système intelligent de supervision et d’aide à la décision pour le trafic urbain à Rabat**, s’inscrit dans cette orientation. Il consiste à développer une plateforme informatique permettant de simuler le trafic urbain sur plusieurs corridors de la ville de Rabat, de stocker les événements générés dans une base de données, de calculer des indicateurs de circulation et de les afficher dans un tableau de bord interactif.

Figure 1 : Principe général d’un système intelligent de supervision du trafic urbain

Description de la figure : cette figure doit représenter la chaîne suivante : sources de données trafic, stockage, traitement analytique, tableau de bord et prise de décision. Elle montre comment les données brutes sont transformées en indicateurs et en recommandations.

## 2. Problématique

La gestion du trafic urbain nécessite une information claire, rapide et exploitable. Cependant, les données liées à la circulation sont généralement nombreuses, variables et difficiles à interpréter directement. Un événement de trafic peut contenir plusieurs informations telles que l’identifiant du véhicule, sa position, sa vitesse, le corridor emprunté et l’heure de passage. Pris séparément, ces éléments ne permettent pas toujours de comprendre l’état global du réseau routier.

Le véritable défi consiste donc à transformer ces données brutes en indicateurs simples et utiles. Un opérateur ou un décideur doit pouvoir connaître rapidement la vitesse moyenne sur un axe, le niveau de congestion, le nombre de véhicules actifs et le corridor qui nécessite le plus d’attention. Sans outil adapté, cette analyse peut devenir lente, imprécise et difficile à exploiter.

La problématique principale de ce projet peut être formulée ainsi :

**Comment concevoir et réaliser un système capable de simuler, stocker, analyser et visualiser les données du trafic urbain afin d’aider à identifier les corridors congestionnés et à faciliter la prise de décision ?**

Cette problématique amène plusieurs questions secondaires. Comment modéliser les corridors routiers de Rabat dans un système informatique ? Comment générer des données de trafic cohérentes ? Comment organiser le stockage des événements dans une base de données ? Quels indicateurs choisir pour représenter l’état du trafic ? Et comment présenter ces informations dans une interface claire et compréhensible pour l’utilisateur ?

## 3. Objectifs du projet

L’objectif principal de ce projet est de concevoir et développer une plateforme de supervision du trafic urbain appliquée à la ville de Rabat. Cette plateforme doit permettre de suivre l’état de plusieurs corridors, d’analyser les conditions de circulation et de fournir une aide à la décision à travers des indicateurs et des recommandations.

Plus précisément, le projet vise à atteindre les objectifs suivants :

- modéliser plusieurs corridors représentatifs de la ville de Rabat ;
- simuler le déplacement de véhicules sur ces corridors ;
- générer des événements contenant la position, la vitesse, le corridor et l’horodatage ;
- stocker les données de trafic dans une base PostgreSQL ;
- calculer des indicateurs comme la vitesse moyenne, le flux, les véhicules actifs et l’indice de congestion ;
- afficher les résultats dans un tableau de bord interactif développé avec Streamlit ;
- visualiser les corridors et les véhicules récents sur une carte ;
- identifier automatiquement le corridor le plus prioritaire ;
- proposer une recommandation opérationnelle selon l’état du trafic ;
- tester et valider les principales fonctionnalités du système.

Ainsi, le projet couvre toute la chaîne de traitement de l’information : depuis la génération des données jusqu’à leur exploitation dans une interface d’aide à la décision.

## 4. Organisation du rapport

Ce rapport est organisé en cinq chapitres principaux.

Le premier chapitre, intitulé **Étude du contexte et de l’existant**, présente le domaine de la mobilité urbaine et les problèmes liés à la congestion du trafic. Il introduit également les systèmes intelligents de transport, analyse quelques solutions existantes et montre leurs limites afin de justifier la solution proposée.

Le deuxième chapitre, intitulé **Analyse des besoins**, décrit le système à réaliser. Il identifie les différents acteurs concernés, présente les besoins fonctionnels et non fonctionnels, et définit les principales attentes auxquelles le système doit répondre.

Le troisième chapitre, intitulé **Conception du système**, présente l’architecture générale de la solution. Il décrit la conception de la base de données, la modélisation des corridors et des indicateurs de trafic, ainsi que les diagrammes UML nécessaires pour représenter le fonctionnement du système.

Le quatrième chapitre, intitulé **Réalisation et implémentation**, détaille la partie technique du projet. Il présente l’environnement de développement, l’implémentation du simulateur de trafic, du traitement des données, du tableau de bord et du module d’aide à la décision.

Le cinquième chapitre, intitulé **Tests et validation**, présente les tests effectués pour vérifier le bon fonctionnement du système. Il expose également les résultats obtenus, la validation des fonctionnalités principales et les limites observées.

Enfin, le rapport se termine par une conclusion générale qui résume le travail réalisé, présente les apports du projet et propose quelques perspectives d’amélioration pour les versions futures.

---

# CHAPITRE 1 : ÉTUDE DU CONTEXTE ET DE L’EXISTANT

## 1.1 Mobilité urbaine et congestion du trafic

La mobilité urbaine désigne l’ensemble des déplacements effectués au sein d’une ville ou d’une agglomération. Elle concerne les déplacements des citoyens, des véhicules particuliers, des transports publics, des services d’urgence et des marchandises. Dans les grandes villes, cette mobilité devient complexe, car elle dépend de nombreux facteurs : densité de population, horaires de travail, infrastructures routières, activités économiques, événements, conditions météorologiques et comportements des usagers.

La congestion du trafic apparaît lorsque la demande de circulation dépasse la capacité disponible du réseau routier. Elle se traduit par une diminution de la vitesse, une augmentation des temps de trajet et parfois un blocage partiel ou total de certains axes. Ce phénomène touche particulièrement les axes principaux, les carrefours, les entrées de ville et les zones administratives ou commerciales.

À Rabat, certains corridors peuvent connaître des variations importantes de circulation selon l’heure de la journée. Les déplacements vers le centre-ville, les quartiers administratifs et les zones d’activité peuvent provoquer des ralentissements aux heures de pointe. Il est donc utile de disposer d’un outil permettant de suivre l’état des corridors, d’analyser les vitesses et d’identifier les zones sensibles.

Dans le cadre de ce projet, la congestion n’est pas mesurée directement par des capteurs réels. Elle est estimée à partir de données simulées et d’une comparaison entre la vitesse moyenne observée et une vitesse de référence appelée vitesse libre. Cette approche reste pédagogique, mais elle permet de comprendre le principe général d’un système de supervision du trafic.

## 1.2 Systèmes intelligents de transport

Les systèmes intelligents de transport, ou ITS, regroupent les solutions informatiques et électroniques utilisées pour améliorer la gestion des déplacements. Ils peuvent intervenir à plusieurs niveaux : collecte des données, stockage, traitement, analyse, prédiction, information des usagers et aide à la décision.

Un système intelligent de transport peut exploiter plusieurs types de données : données GPS, capteurs routiers, caméras, applications mobiles, historiques de circulation ou simulations. Ces données sont ensuite transformées en indicateurs afin de comprendre l’état du trafic et d’anticiper les problèmes.

Dans un contexte de ville intelligente, les ITS jouent un rôle essentiel. Ils permettent aux gestionnaires urbains d’avoir une meilleure vision du réseau routier et de prendre des décisions plus rapides. Par exemple, un tableau de bord peut aider à identifier un axe congestionné, à suivre une baisse de vitesse ou à recommander une déviation.

Le projet Mourchid s’inspire de cette logique. Il propose une version pédagogique et démonstrative d’un système intelligent de transport. Au lieu de s’appuyer sur des capteurs physiques, il utilise un simulateur de trafic afin de générer des données exploitables. Cette solution permet de construire une chaîne complète allant de la génération des données jusqu’à l’aide à la décision.

## 1.3 Analyse des solutions existantes

Avant de proposer une solution, il est important d’analyser les outils existants dans le domaine du trafic urbain. Plusieurs catégories de solutions peuvent être distinguées : applications de navigation, capteurs routiers, caméras de surveillance, centres de contrôle et simulateurs.

Tableau 1 : Comparaison des solutions existantes

| Solution | Principe | Avantages | Limites |
|---|---|---|---|
| Waze / Google Maps | Navigation temps réel basée sur les données utilisateurs | Information rapide, itinéraire alternatif, large utilisation | Données propriétaires, vision orientée conducteur, accès limité aux données brutes |
| Caméras urbaines | Observation visuelle du trafic | Vision directe de la situation | Coût d’installation, traitement manuel ou complexe, contraintes de confidentialité |
| Capteurs routiers | Mesure physique de flux ou de vitesse | Données réelles et localisées | Installation coûteuse, maintenance, couverture limitée |
| Tableaux de bord institutionnels | Supervision centralisée du trafic | Vision globale et aide à la décision | Infrastructure lourde, intégration complexe |
| Simulateurs académiques | Génération de scénarios contrôlés | Pédagogique, reproductible, indépendant des capteurs | Données non réelles, précision limitée |

Cette comparaison montre que les solutions professionnelles peuvent être puissantes, mais elles nécessitent souvent une infrastructure importante. Les applications de navigation sont très utiles pour les conducteurs, mais elles ne donnent pas toujours une vision décisionnelle du réseau. Les simulateurs, quant à eux, offrent un cadre idéal pour l’apprentissage, la démonstration et la validation d’une architecture logicielle.

## 1.4 Limites de l’existant et solution proposée

Les solutions existantes présentent plusieurs limites dans le cadre d’un projet académique. Premièrement, l’accès aux données réelles de circulation peut être difficile. Ces données peuvent appartenir à des entreprises privées ou nécessiter des autorisations institutionnelles. Deuxièmement, les systèmes professionnels de gestion du trafic sont parfois complexes à installer et à maintenir. Troisièmement, certaines plateformes ne permettent pas d’expliquer clairement la manière dont les indicateurs sont calculés.

Ces limites justifient le choix d’une solution basée sur la simulation. Le projet Mourchid propose un système complet et autonome permettant de reproduire un flux de données de trafic, de stocker ces données, de calculer des indicateurs et de les afficher dans un tableau de bord. Cette approche permet de maîtriser l’ensemble de la chaîne technique et de présenter un projet cohérent dans un contexte PFA.

La solution proposée repose sur quatre idées principales. La première est la modélisation de corridors routiers représentatifs de Rabat. La deuxième est la simulation de véhicules circulant sur ces corridors. La troisième est l’utilisation d’une base de données PostgreSQL pour stocker les événements et les agrégats. La quatrième est la création d’un tableau de bord interactif capable d’afficher les résultats et de proposer une recommandation.

Ce choix permet de réaliser un système clair, démontrable et évolutif. Dans une version future, les données simulées pourraient être remplacées par des données réelles issues de capteurs, d’API ou de fichiers historiques.

---

# CHAPITRE 2 : ANALYSE DES BESOINS

## 2.1 Présentation générale du système

Le système Mourchid est une plateforme de supervision et d’aide à la décision pour le trafic urbain. Il a pour objectif de suivre plusieurs corridors de Rabat, de simuler des événements de circulation, de calculer des indicateurs et de présenter les résultats sous forme de tableau de bord.

Le système est composé de plusieurs modules. Le premier module est le simulateur, chargé de produire des événements contenant un identifiant de véhicule, une date, une position, une vitesse et un corridor. Le deuxième module est la base de données, qui permet de stocker les événements bruts, le dernier état des véhicules et les agrégats par minute. Le troisième module est le traitement, qui calcule les indicateurs. Le quatrième module est le dashboard, qui affiche les données et les recommandations.

Le système fonctionne selon une logique de chaîne de données. Les données sont d’abord générées par le simulateur, puis insérées dans PostgreSQL. Ensuite, les modules de traitement interrogent la base afin de produire des indicateurs comme la vitesse moyenne, le flux et l’indice de congestion. Enfin, le dashboard affiche ces résultats à l’utilisateur.

Figure 2 : Architecture générale du système Mourchid

Description de la figure : cette figure doit présenter les composants principaux du système : simulateur Python, base PostgreSQL, module de traitement, dashboard Streamlit et module d’aide à la décision.

Source Mermaid possible :

```mermaid
flowchart LR
    A[Simulateur Python] --> B[(PostgreSQL)]
    B --> C[Module de traitement]
    C --> D[Dashboard Streamlit]
    C --> E[Aide à la décision]
    D --> F[Opérateur / Décideur]
    E --> F
```

## 2.2 Identification des acteurs

L’identification des acteurs permet de comprendre qui interagit avec le système et quels sont les besoins de chaque utilisateur. Dans ce projet, les acteurs sont principalement fonctionnels et techniques.

Tableau 2 : Acteurs du système

| Acteur | Rôle | Besoin principal |
|---|---|---|
| Administrateur technique | Configure l’environnement, initialise la base et lance les services | Assurer le bon fonctionnement du système |
| Opérateur trafic | Consulte le dashboard, les KPI, la carte et les graphiques | Comprendre rapidement l’état du trafic |
| Décideur | Observe les recommandations et les priorités | Prendre une décision opérationnelle |
| Développeur | Maintient et fait évoluer le projet | Ajouter des fonctionnalités et corriger les erreurs |

L’administrateur technique intervient surtout au niveau de la configuration et du lancement du système. L’opérateur trafic utilise principalement l’interface pour surveiller les corridors. Le décideur s’intéresse aux synthèses et aux recommandations. Le développeur, quant à lui, intervient dans l’évolution du projet.

## 2.3 Besoins fonctionnels

Les besoins fonctionnels décrivent les services que le système doit fournir. Ils correspondent aux fonctionnalités attendues par les utilisateurs et aux traitements nécessaires pour atteindre les objectifs du projet.

Tableau 3 : Besoins fonctionnels

| Référence | Besoin fonctionnel | Description |
|---|---|---|
| BF1 | Simuler des véhicules | Générer des véhicules circulant sur les corridors de Rabat |
| BF2 | Générer des événements | Produire des données contenant position, vitesse, corridor et horodatage |
| BF3 | Stocker les données | Insérer les événements dans une base PostgreSQL |
| BF4 | Calculer les KPI | Calculer la vitesse moyenne, le flux, les véhicules actifs et la congestion |
| BF5 | Afficher un dashboard | Présenter les données dans une interface Streamlit |
| BF6 | Visualiser la carte | Afficher les corridors et les points récents |
| BF7 | Filtrer les résultats | Permettre le filtrage par corridor et par période |
| BF8 | Identifier les priorités | Déterminer le corridor le plus sensible |
| BF9 | Générer une recommandation | Proposer une décision selon l’état du trafic |
| BF10 | Exporter les résultats | Produire des exports CSV ou PDF |
| BF11 | Contrôler la simulation | Démarrer, arrêter ou relancer le simulateur |
| BF12 | Répondre aux questions trafic | Fournir un assistant local lié aux indicateurs du projet |

Ces besoins couvrent l’ensemble du cycle de vie des données : génération, stockage, analyse, affichage et exploitation décisionnelle.

## 2.4 Besoins non fonctionnels

Les besoins non fonctionnels représentent les qualités attendues du système. Ils ne décrivent pas directement une fonctionnalité, mais ils influencent la manière dont le système doit fonctionner.

Tableau 4 : Besoins non fonctionnels

| Référence | Besoin non fonctionnel | Description |
|---|---|---|
| BNF1 | Performance | Le système doit insérer et lire les données efficacement |
| BNF2 | Fiabilité | Les calculs doivent être cohérents et reproductibles |
| BNF3 | Modularité | Les composants doivent être séparés et faciles à maintenir |
| BNF4 | Lisibilité | Le dashboard doit être clair pour l’utilisateur |
| BNF5 | Évolutivité | Le projet doit permettre l’ajout de nouveaux corridors ou de nouvelles sources de données |
| BNF6 | Configurabilité | Les paramètres doivent être modifiés via l’environnement ou le fichier `.env` |
| BNF7 | Testabilité | Les fonctions critiques doivent être vérifiables par des tests |
| BNF8 | Portabilité | Le projet doit pouvoir être exécuté localement dans un environnement Python |

Le respect de ces besoins permet d’obtenir une application plus robuste et plus facile à faire évoluer. Par exemple, l’architecture modulaire permet de remplacer le simulateur par une vraie source de données dans le futur sans modifier totalement le dashboard.

---

# CHAPITRE 3 : CONCEPTION DU SYSTÈME

## 3.1 Architecture générale du système

L’architecture du projet Mourchid repose sur une séparation claire des responsabilités. Chaque partie du système possède un rôle précis. Cette organisation facilite la compréhension du code, la maintenance et l’évolution du projet.

Le simulateur est responsable de la génération des données. Il produit des événements de trafic en continu. Ces événements sont insérés dans la base de données PostgreSQL. La base conserve l’historique brut, le dernier état de chaque véhicule et les agrégats temporels. Les modules de traitement calculent ensuite les indicateurs nécessaires au dashboard. Enfin, l’interface Streamlit affiche les données, les graphiques, la carte et les recommandations.

Tableau 5 : Structure des modules du projet

| Module | Rôle |
|---|---|
| `traffic_system/config` | Gestion des paramètres et des variables d’environnement |
| `traffic_system/database` | Connexion PostgreSQL, schéma, ingestion, initialisation et réinitialisation |
| `traffic_system/simulator` | Définition des corridors et génération des événements |
| `traffic_system/processing` | Calcul des indicateurs, des routes et de l’aide à la décision |
| `traffic_system/dashboard` | Interface Streamlit et chargement des données |
| `traffic_system/tools` | Outils de diagnostic |
| `tests` | Tests unitaires du projet |
| `website` | Site vitrine du projet Mourchid |

Figure 3 : Flux de données du système

Description de la figure : cette figure doit montrer le parcours des données depuis le simulateur jusqu’au dashboard. Elle doit mettre en évidence la transformation des événements bruts en indicateurs et en recommandations.

Source Mermaid possible :

```mermaid
flowchart TD
    A[Corridors de Rabat] --> B[Simulation des véhicules]
    B --> C[Événements trafic]
    C --> D[(traffic_events)]
    C --> E[(traffic_vehicle_latest)]
    C --> F[(traffic_minute_rollups)]
    D --> G[Calcul des KPI]
    E --> G
    F --> G
    G --> H[Dashboard]
    G --> I[Recommandation]
    H --> J[Utilisateur]
    I --> J
```

## 3.2 Conception de la base de données

La base de données joue un rôle central dans le projet. Elle permet de stocker les événements générés par le simulateur et de fournir des données exploitables au dashboard. Le choix de PostgreSQL est justifié par sa robustesse, sa compatibilité avec les données structurées et sa capacité à gérer efficacement les requêtes SQL.

Le schéma du projet contient trois tables principales. La table `traffic_events` conserve l’historique complet des événements. La table `traffic_vehicle_latest` garde le dernier état connu de chaque véhicule. La table `traffic_minute_rollups` contient les agrégats par minute, ce qui permet d’accélérer l’affichage des graphiques.

Tableau 6 : Tables principales de la base de données

| Table | Rôle | Données principales |
|---|---|---|
| `traffic_events` | Historique complet | Véhicule, timestamp, ville, corridor, latitude, longitude, vitesse |
| `traffic_vehicle_latest` | Dernier état des véhicules | Dernière position et vitesse par véhicule |
| `traffic_minute_rollups` | Agrégats temporels | Nombre d’événements, somme des vitesses et dernière date par minute |

La table `traffic_events` permet de conserver toutes les observations générées. Elle est utile pour l’historique et l’analyse détaillée. La table `traffic_vehicle_latest` est optimisée pour l’affichage en direct, car elle évite de relire tout l’historique pour connaître la position actuelle des véhicules. La table `traffic_minute_rollups` réduit le volume de données à traiter pour les graphiques temporels.

Figure 4 : Schéma conceptuel de la base de données

Description de la figure : cette figure doit représenter les trois tables principales et leurs champs. Elle montre que les événements alimentent à la fois l’historique, le dernier état des véhicules et les agrégats par minute.

Source Mermaid possible :

```mermaid
erDiagram
    traffic_events {
        bigint id
        string vehicle_id
        datetime timestamp
        string city
        string corridor_id
        float lat
        float lon
        float speed_kmh
    }
    traffic_vehicle_latest {
        string vehicle_id
        string city
        datetime timestamp
        string corridor_id
        float lat
        float lon
        float speed_kmh
    }
    traffic_minute_rollups {
        string city
        string corridor_id
        datetime minute
        bigint event_count
        float speed_sum
        datetime latest_timestamp
    }
```

## 3.3 Modélisation des corridors et des indicateurs

Dans ce projet, un corridor représente un axe routier significatif de Rabat. Chaque corridor possède un identifiant, un nom, une polyline et une vitesse libre de référence. La polyline est une suite de points géographiques permettant de représenter le trajet sur la carte. Le simulateur utilise cette polyline pour positionner les véhicules.

Les corridors modélisés dans le projet sont notamment :

- Agdal vers Hassan ;
- Hay Riad vers Souissi ;
- Océan vers Médina ;
- Yacoub El Mansour vers le centre-ville.

Chaque corridor possède une vitesse libre. Cette valeur sert de référence pour calculer la congestion. Si la vitesse moyenne observée est proche de la vitesse libre, le trafic est considéré comme fluide. Si elle baisse fortement, l’indice de congestion augmente.

Tableau 7 : Indicateurs de trafic utilisés

| Indicateur | Description | Utilité |
|---|---|---|
| Vitesse moyenne | Moyenne des vitesses observées sur une période | Évaluer la fluidité du trafic |
| Véhicules actifs | Nombre de véhicules récents | Mesurer l’activité observée |
| Flux | Nombre d’événements par minute | Évaluer la charge de données ou de circulation |
| Indice de congestion | `1 - vitesse moyenne / vitesse libre` | Mesurer le ralentissement |
| Niveau de congestion | FAIBLE, MOYEN ou ÉLEVÉ | Faciliter la lecture utilisateur |
| Score de priorité | Combinaison de la congestion, du flux et des véhicules actifs | Identifier le corridor prioritaire |

La formule principale du projet est l’indice de congestion :

```text
Indice de congestion = max(0, min(1, 1 - vitesse_moyenne / vitesse_libre))
```

Cette formule donne une valeur comprise entre 0 et 1. Une valeur proche de 0 indique une circulation fluide. Une valeur proche de 1 indique une forte congestion.

## 3.4 Diagrammes UML du système

Les diagrammes UML permettent de représenter le système de manière visuelle. Ils facilitent la compréhension des acteurs, des classes principales et des interactions.

Figure 5 : Diagramme de cas d’utilisation

Description de la figure : ce diagramme doit montrer les acteurs Administrateur technique, Opérateur trafic, Décideur et Développeur. Les cas d’utilisation principaux sont : lancer la simulation, consulter le dashboard, filtrer par corridor, visualiser la carte, consulter les KPI, obtenir une recommandation, exporter les données et exécuter les tests.

Source Mermaid possible :

```mermaid
flowchart LR
    Admin[Administrateur technique]
    Operateur[Opérateur trafic]
    Decideur[Décideur]
    Dev[Développeur]
    System((Système Mourchid))

    Admin --> UC1[Lancer / arrêter la simulation]
    Admin --> UC2[Initialiser la base]
    Operateur --> UC3[Consulter le dashboard]
    Operateur --> UC4[Filtrer par corridor]
    Operateur --> UC5[Visualiser la carte]
    Decideur --> UC6[Consulter la recommandation]
    Decideur --> UC7[Identifier le corridor prioritaire]
    Dev --> UC8[Exécuter les tests]
```

Figure 6 : Diagramme de classes

Description de la figure : ce diagramme doit représenter les classes principales : Corridor, Vehicle, TrafficEvent, LiveMetrics, TrafficAdvice, RouteRecommendation et DashboardData. Il montre les données manipulées par le système et les relations entre la simulation, les indicateurs et la décision.

Source Mermaid possible :

```mermaid
classDiagram
    class Corridor {
        corridor_id
        name
        polyline
        free_flow_speed_kmh
    }
    class Vehicle {
        vehicle_id
        progress
        direction
        speed_factor
        last_speed_kmh
    }
    class TrafficEvent {
        vehicle_id
        timestamp
        city
        corridor_id
        lat
        lon
        speed_kmh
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
        decision
        risk_level
        next_actions
    }
    class DashboardData {
        live
        rollup
        points
        summary
    }
    Corridor --> Vehicle
    Vehicle --> TrafficEvent
    TrafficEvent --> LiveMetrics
    LiveMetrics --> TrafficAdvice
    LiveMetrics --> DashboardData
```

Figure 7 : Diagramme de séquence du scénario de consultation du dashboard

Description de la figure : ce diagramme doit montrer le déroulement suivant : l’utilisateur ouvre le dashboard, l’interface charge les données, le module de traitement interroge PostgreSQL, les KPI sont calculés, la recommandation est générée, puis les résultats sont affichés.

Source Mermaid possible :

```mermaid
sequenceDiagram
    actor U as Utilisateur
    participant D as Dashboard Streamlit
    participant T as Module de traitement
    participant B as PostgreSQL
    participant A as Aide à la décision

    U->>D: Ouvrir le dashboard
    D->>T: Demander les données trafic
    T->>B: Lire latest, rollups et points récents
    B-->>T: Retourner les données
    T->>T: Calculer KPI et congestion
    T->>A: Générer recommandation
    A-->>T: Retourner décision
    T-->>D: Envoyer synthèse
    D-->>U: Afficher KPI, carte, graphiques et conseil
```

---

# CHAPITRE 4 : RÉALISATION ET IMPLÉMENTATION

## 4.1 Environnement technique utilisé

La réalisation du projet repose principalement sur le langage Python. Ce choix est adapté au projet, car Python dispose de bibliothèques performantes pour la simulation, la manipulation de données, les bases de données et la création de tableaux de bord.

Tableau 8 : Technologies utilisées

| Technologie | Rôle dans le projet |
|---|---|
| Python | Langage principal du projet |
| PostgreSQL | Stockage des événements et des agrégats |
| SQLAlchemy | Connexion à la base et exécution des requêtes |
| psycopg2 | Insertion performante en lots |
| Pandas | Manipulation des données sous forme de tableaux |
| Streamlit | Création du dashboard interactif |
| Altair | Génération des graphiques |
| PyDeck | Visualisation cartographique |
| streamlit-autorefresh | Rafraîchissement automatique du dashboard |
| python-dotenv | Chargement de la configuration `.env` |
| Pytest | Tests unitaires |

Le projet utilise également un fichier de configuration `.env` permettant de définir les paramètres principaux, comme l’URL de la base de données, la ville, le nombre de véhicules simulés, la vitesse de génération des événements et la fenêtre temporelle des KPI.

## 4.2 Implémentation du simulateur de trafic

Le simulateur constitue la source principale de données du projet. Il est implémenté dans le module `traffic_system/simulator`. Son rôle est de produire des événements de trafic de manière continue.

Chaque véhicule possède un identifiant, une position sur un corridor, une direction, un facteur de vitesse et une dernière vitesse connue. Le simulateur fait avancer les véhicules sur les polylines des corridors. À chaque cycle, il génère un événement contenant les informations suivantes :

- identifiant du véhicule ;
- horodatage ;
- ville ;
- identifiant du corridor ;
- latitude ;
- longitude ;
- vitesse en km/h.

Le simulateur prend également en compte des éléments qui rendent le scénario plus crédible. Par exemple, certaines périodes de la journée peuvent augmenter la pression sur le trafic. Certains corridors possèdent des zones de ralentissement. Un bruit faible est ajouté aux vitesses afin d’éviter une simulation trop uniforme.

La génération se fait par lots afin d’améliorer les performances d’insertion dans PostgreSQL. Cette approche évite d’envoyer une requête SQL pour chaque événement. Les événements sont regroupés, normalisés puis insérés dans les tables correspondantes.

## 4.3 Implémentation du traitement des données

Le traitement des données est réalisé dans le module `traffic_system/processing`. Il contient les fonctions nécessaires pour interroger la base de données et calculer les indicateurs.

Le module `metrics.py` permet de calculer les métriques principales. Il récupère les données récentes, calcule la vitesse moyenne, le nombre de véhicules actifs, le flux par minute et l’indice de congestion. Il permet aussi de récupérer les points récents pour la carte et les agrégats par minute pour les graphiques.

Le module `advisor.py` est chargé de l’aide à la décision. Il analyse les indicateurs, identifie le corridor le plus prioritaire et produit une recommandation opérationnelle. Cette recommandation tient compte de la congestion, du flux, du nombre de véhicules actifs et de la tendance récente.

Le module `routes.py` permet de classer les itinéraires selon l’origine et la destination choisies. Il combine l’adéquation du trajet et l’état du trafic pour proposer un corridor pertinent. Cette fonctionnalité permet de relier la supervision du trafic à une logique de navigation.

## 4.4 Implémentation du tableau de bord et de l’aide à la décision

Le dashboard est implémenté avec Streamlit dans le module `traffic_system/dashboard/app.py`. Il constitue l’interface principale du projet. L’utilisateur peut y consulter les KPI, les graphiques, la carte, les détails par corridor et les recommandations.

L’interface propose plusieurs fonctionnalités :

- sélection de la ville et du corridor ;
- choix de la période d’analyse ;
- affichage des indicateurs principaux ;
- visualisation des tendances temporelles ;
- comparaison entre corridors ;
- carte interactive avec PyDeck ;
- intégration de Waze pour le contexte de navigation ;
- assistant local permettant de poser des questions liées au trafic ;
- exports CSV et PDF ;
- contrôle du simulateur depuis l’interface.

Figure 8 : Capture de l’interface principale du dashboard

Description de la figure : insérer une capture montrant les KPI principaux, les filtres et l’état global du réseau.

Figure 9 : Capture de la carte de trafic et des corridors

Description de la figure : insérer une capture montrant les corridors de Rabat, les points récents des véhicules et les couleurs associées à l’état du trafic.

Figure 10 : Capture des graphiques d’analyse du trafic

Description de la figure : insérer une capture montrant les graphiques de vitesse, de congestion, de flux et de comparaison entre corridors.

L’aide à la décision est l’un des éléments importants du projet. Elle ne se limite pas à afficher des données, mais propose une interprétation. Par exemple, si un corridor présente une forte congestion et une tendance de dégradation, le système peut recommander de renforcer la surveillance ou de proposer un itinéraire alternatif.

---

# CHAPITRE 5 : TESTS ET VALIDATION

## 5.1 Stratégie de test

La validation du projet repose sur des tests unitaires et une validation fonctionnelle. Les tests unitaires permettent de vérifier les fonctions critiques du système, notamment les calculs de congestion, le classement des itinéraires, les graphiques du dashboard et la croissance du simulateur.

L’objectif des tests est de s’assurer que les indicateurs sont calculés correctement et que les principales fonctionnalités ne produisent pas d’erreurs. Une attention particulière est accordée aux fonctions qui influencent directement la décision, car une erreur dans ces calculs pourrait produire une recommandation incorrecte.

La stratégie de test comprend donc :

- la vérification des formules de congestion ;
- la vérification des seuils de classification ;
- la vérification du classement des routes ;
- la vérification de la génération des graphiques ;
- la vérification du comportement de croissance du simulateur.

## 5.2 Tests réalisés

Les tests sont regroupés dans le dossier `tests`. Ils sont exécutés avec Pytest depuis l’environnement virtuel du projet.

Tableau 9 : Tests réalisés

| Fichier de test | Objectif |
|---|---|
| `test_processing.py` | Tester l’indice de congestion, les seuils, l’assistant et les routes |
| `test_dashboard_charts.py` | Vérifier que les graphiques Altair génèrent des spécifications valides |
| `test_simulator_growth.py` | Vérifier la croissance progressive du nombre de véhicules simulés |

Les tests du module de traitement vérifient que l’indice de congestion reste toujours compris entre 0 et 1. Ils vérifient aussi les seuils de classification FAIBLE, MOYEN et ÉLEVÉ. Les tests de routes s’assurent que le système privilégie le corridor correspondant à l’origine et à la destination choisies. Les tests du dashboard garantissent que les graphiques peuvent être générés sans erreur.

## 5.3 Résultats obtenus

Les tests ont été exécutés avec la commande suivante :

```text
.\.venv\Scripts\python.exe -m pytest
```

Le résultat obtenu est le suivant :

```text
collected 10 items

tests\test_dashboard_charts.py .                                         [ 10%]
tests\test_processing.py .......                                         [ 80%]
tests\test_simulator_growth.py ..                                        [100%]

10 passed
```

Tableau 10 : Résultats de validation fonctionnelle

| Fonctionnalité | Résultat attendu | État |
|---|---|---|
| Simulation des véhicules | Les véhicules sont générés progressivement | Validé |
| Calcul de la congestion | L’indice reste entre 0 et 1 | Validé |
| Classification du trafic | Les niveaux FAIBLE, MOYEN et ÉLEVÉ sont corrects | Validé |
| Classement des itinéraires | Le corridor adapté au trajet est priorisé | Validé |
| Graphiques du dashboard | Les graphiques Altair sont générés correctement | Validé |
| Croissance du simulateur | Le nombre de véhicules augmente selon la configuration | Validé |

Ces résultats montrent que les principales fonctions du projet sont opérationnelles. Les tests ne remplacent pas une validation en conditions réelles, mais ils permettent de confirmer la cohérence du coeur métier.

## 5.4 Limites du système

Malgré les résultats obtenus, le système présente certaines limites. La première limite concerne la nature des données. Le projet utilise des données simulées et non des données mesurées directement sur le terrain. Les résultats doivent donc être interprétés comme une démonstration technique et non comme une mesure officielle du trafic de Rabat.

La deuxième limite concerne le modèle de congestion. L’indice utilisé repose principalement sur la comparaison entre la vitesse moyenne et la vitesse libre. Cette formule est simple et explicable, mais elle ne prend pas en compte tous les facteurs réels du trafic, comme les feux de signalisation, les accidents, la météo, les travaux ou les comportements individuels.

La troisième limite concerne le déploiement. Le projet est principalement conçu pour fonctionner localement, avec PostgreSQL et Streamlit. Une version de production nécessiterait une infrastructure plus robuste, une authentification, une gestion des droits d’accès et une surveillance continue.

Enfin, le système ne contient pas encore de module de prédiction avancée. Les recommandations sont basées sur des règles et des indicateurs actuels. Une évolution future pourrait intégrer des modèles d’apprentissage automatique pour anticiper la congestion.

---

# CONCLUSION GÉNÉRALE

## 1. Synthèse du travail réalisé

Ce projet a permis de concevoir et de réaliser une plateforme complète de supervision du trafic urbain appliquée à la ville de Rabat. Le système développé couvre toute la chaîne de traitement des données : simulation, stockage, analyse, visualisation et aide à la décision.

Le simulateur génère des événements de trafic sur plusieurs corridors représentatifs de Rabat. Ces événements sont stockés dans une base PostgreSQL, organisée autour de tables d’historique, de dernier état des véhicules et d’agrégats par minute. Les modules de traitement calculent ensuite les indicateurs nécessaires à l’analyse : vitesse moyenne, flux, véhicules actifs, indice de congestion et niveau de risque.

Le dashboard Streamlit permet de présenter ces informations sous une forme claire et interactive. Il offre des KPI, des graphiques, une carte, des filtres, des exports et une aide à la décision. Le module de recommandation permet d’identifier le corridor prioritaire et de proposer une action opérationnelle.

## 2. Apports du projet

Le principal apport du projet est la réalisation d’un système cohérent et modulaire capable de transformer des données brutes en information décisionnelle. Le projet montre comment une architecture informatique peut être utilisée pour gérer un cas concret lié à la mobilité urbaine.

Sur le plan technique, le projet a permis de mettre en pratique plusieurs compétences : programmation Python, gestion d’une base PostgreSQL, insertion en lots, calcul d’indicateurs, manipulation de données avec Pandas, création d’un dashboard Streamlit, visualisation cartographique et tests unitaires.

Sur le plan fonctionnel, le projet apporte une vision claire du trafic par corridor. Il permet à un utilisateur de comprendre rapidement l’état du réseau, d’identifier les zones sensibles et d’obtenir une recommandation.

Sur le plan pédagogique, le projet est intéressant car il reste démontrable sans dépendre de capteurs réels. La simulation permet de maîtriser le scénario et de tester la chaîne complète.

## 3. Perspectives d’amélioration

Plusieurs perspectives peuvent être envisagées pour améliorer le système.

La première perspective consiste à intégrer des données réelles. Ces données pourraient provenir de capteurs, d’API de mobilité, de fichiers historiques ou de systèmes de transport publics.

La deuxième perspective concerne la prédiction. En exploitant l’historique des données, il serait possible de développer un module de machine learning capable d’anticiper la congestion dans les prochaines minutes ou heures.

La troisième perspective porte sur les alertes automatiques. Le système pourrait envoyer une notification lorsqu’un corridor dépasse un seuil critique de congestion.

D’autres améliorations sont également possibles, comme l’ajout de nouveaux corridors, l’extension à d’autres villes marocaines, la sécurisation de l’application par authentification, le déploiement cloud ou la création d’une interface mobile.

En conclusion, Mourchid constitue une base solide pour un système intelligent de supervision du trafic. Il démontre la faisabilité d’une solution modulaire et évolutive capable d’aider à la compréhension et à la gestion de la mobilité urbaine.

---

# BIBLIOGRAPHIE / WEBOGRAPHIE

1. Documentation officielle Python : https://docs.python.org/
2. Documentation PostgreSQL : https://www.postgresql.org/docs/
3. Documentation SQLAlchemy : https://docs.sqlalchemy.org/
4. Documentation Streamlit : https://docs.streamlit.io/
5. Documentation Pandas : https://pandas.pydata.org/docs/
6. Documentation Altair : https://altair-viz.github.io/
7. Documentation PyDeck : https://deckgl.readthedocs.io/
8. Documentation Pytest : https://docs.pytest.org/
9. OpenStreetMap : https://www.openstreetmap.org/
10. Concepts des systèmes intelligents de transport : sources de cours et ressources académiques sur les ITS.

---

# ANNEXES

## Annexe A : Guide d’installation

1. Installer Python et PostgreSQL.
2. Créer une base de données nommée `traffic_db`.
3. Créer et activer l’environnement virtuel :

```text
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

4. Installer les dépendances :

```text
pip install -r requirements.txt
pip install -e .
```

5. Copier le fichier de configuration :

```text
Copy-Item .env.example .env
```

6. Initialiser la base :

```text
traffic-bootstrap
traffic-doctor --check-db
```

7. Lancer le simulateur :

```text
traffic-simulate
```

8. Lancer le dashboard :

```text
streamlit run traffic_system/dashboard/app.py
```

## Annexe B : Captures d’écran du dashboard

Insérer ici les captures suivantes :

- capture de la page principale du dashboard ;
- capture des KPI ;
- capture de la carte des corridors ;
- capture des graphiques ;
- capture de l’assistant trafic ;
- capture de l’export CSV ou PDF.

## Annexe C : Schéma de la base de données

Insérer ici le schéma complet de la base avec les tables :

- `traffic_events` ;
- `traffic_vehicle_latest` ;
- `traffic_minute_rollups`.

Rappeler les champs principaux :

```text
traffic_events(id, vehicle_id, timestamp, city, corridor_id, lat, lon, speed_kmh)
traffic_vehicle_latest(vehicle_id, city, timestamp, corridor_id, lat, lon, speed_kmh)
traffic_minute_rollups(city, corridor_id, minute, event_count, speed_sum, latest_timestamp)
```

## Annexe D : Résultats des tests

Commande exécutée :

```text
.\.venv\Scripts\python.exe -m pytest
```

Résultat :

```text
collected 10 items
10 passed
```

Ce résultat confirme que les tests unitaires du projet sont passés avec succès.
