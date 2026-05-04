# Description détaillée du projet

## 1. Présentation générale du projet

### 1.1 Titre du projet

Le titre proposé pour le projet est :

**Urban Traffic Intelligence : Observatoire décisionnel du trafic urbain pour la ville de Rabat**

Ce titre met en évidence trois dimensions importantes du projet. Le terme **Urban Traffic** situe le domaine d'application, à savoir la circulation urbaine. Le terme **Intelligence** renvoie à la capacité du système à analyser les données et à produire des indicateurs exploitables. Enfin, l'expression **observatoire décisionnel** indique que le projet ne se limite pas à l'affichage de données, mais vise également à appuyer la prise de décision.

### 1.2 Contexte du projet

La circulation urbaine constitue un enjeu stratégique pour les grandes villes. À Rabat, comme dans de nombreux centres urbains, certains axes connaissent des variations importantes de charge selon les heures de la journée, la localisation des activités administratives, les déplacements professionnels et les habitudes de mobilité des citoyens.

Dans ce contexte, la supervision du trafic nécessite des outils capables de présenter rapidement l'état du réseau routier. Les décideurs et opérateurs ont besoin d'indicateurs lisibles, d'une visualisation géographique et d'une analyse des zones sensibles. Le projet répond à ce besoin en proposant une plateforme logicielle qui simule le trafic, calcule des indicateurs et les affiche dans un tableau de bord interactif.

### 1.3 Domaine d'application

Le projet appartient au domaine des **systèmes intelligents de transport**. Il mobilise également plusieurs sous-domaines de l'ingénierie informatique :

| Domaine | Application dans le projet |
|---|---|
| Génie logiciel | Architecture modulaire, séparation des responsabilités, structuration du code |
| Bases de données | Stockage des événements de trafic et agrégation temporelle |
| Analyse de données | Calcul de KPI, indice de congestion, tendances temporelles |
| Visualisation | Dashboard, graphiques, carte interactive |
| Simulation | Génération d'événements de circulation reproductibles |
| Aide à la décision | Priorisation des corridors et recommandations opérationnelles |

### 1.4 Importance du sujet

L'intérêt du sujet réside dans sa proximité avec une problématique réelle : la congestion urbaine. Même si le projet repose sur des données simulées, il reproduit une chaîne complète de supervision : génération de données, stockage, traitement, visualisation et recommandation. Cette approche permet de comprendre les mécanismes fondamentaux d'un système de gestion intelligente du trafic.

Le projet présente également une importance pédagogique. Il démontre comment un système logiciel peut transformer des événements bruts, tels qu'une position et une vitesse de véhicule, en informations utiles pour un utilisateur final. Il permet ainsi de relier la conception logicielle à un cas d'usage concret et observable.

---

## 2. Problématique

### 2.1 Description du problème

La gestion du trafic urbain repose sur la capacité à comprendre rapidement l'état du réseau routier. Or, les données de circulation sont souvent volumineuses, temporelles, géographiques et difficiles à interpréter directement. Une simple liste d'événements ne permet pas à un opérateur de savoir quel corridor est prioritaire, quelle zone se dégrade ou si une action doit être envisagée.

Le problème principal consiste donc à transformer des données brutes de circulation en indicateurs synthétiques et exploitables. Cette transformation implique plusieurs difficultés : représenter correctement les axes routiers, stocker un flux continu d'événements, calculer des métriques cohérentes, afficher les résultats de manière lisible et proposer une interprétation décisionnelle.

### 2.2 Enjeux et impacts

Les enjeux du projet sont à la fois techniques, fonctionnels et décisionnels.

Sur le plan technique, il faut concevoir un système capable de gérer des événements fréquents sans dégrader les performances. Le projet doit aussi organiser les données de manière à permettre des calculs rapides sur les dernières minutes ou sur une période plus longue.

Sur le plan fonctionnel, l'utilisateur doit pouvoir comprendre l'état du trafic sans analyser manuellement les données. Les KPI doivent donc être clairs : vitesse moyenne, véhicules actifs, flux observé, indice de congestion et niveau de risque.

Sur le plan décisionnel, le système doit aider à identifier les corridors critiques. L'objectif n'est pas seulement d'afficher une situation, mais de faciliter une action : renforcer la surveillance, recommander un itinéraire alternatif ou anticiper une dégradation.

### 2.3 Justification du besoin

Le besoin est justifié par l'écart entre les données disponibles et l'information réellement utile. Des événements de trafic isolés n'ont qu'une valeur limitée s'ils ne sont pas agrégés, comparés et contextualisés. Un observatoire décisionnel permet de combler cet écart en proposant une vue structurée et interprétable.

Dans un cadre académique, l'utilisation de données simulées est également justifiée. Elle permet de développer une solution complète sans dépendre de capteurs réels, d'accords institutionnels ou d'API commerciales. Le système reste ainsi autonome, démontrable et extensible.

---

## 3. Objectifs du projet

### 3.1 Objectif principal

L'objectif principal du projet est de concevoir et réaliser une plateforme de supervision du trafic urbain capable de simuler des événements de circulation, de calculer des indicateurs de congestion et de fournir un tableau de bord décisionnel pour plusieurs corridors de Rabat.

### 3.2 Objectifs spécifiques

| Objectif | Description mesurable |
|---|---|
| Modéliser les corridors | Représenter plusieurs axes de Rabat par des identifiants, noms, coordonnées géographiques et vitesses libres |
| Simuler le trafic | Générer des événements contenant véhicule, position, vitesse, corridor et horodatage |
| Stocker les données | Organiser les événements dans une base PostgreSQL avec historique, dernier état et agrégats |
| Calculer les KPI | Produire vitesse moyenne, flux, véhicules actifs, indice et niveau de congestion |
| Visualiser l'état du réseau | Afficher les résultats dans un tableau de bord interactif avec cartes et graphiques |
| Prioriser les corridors | Identifier automatiquement l'axe présentant le plus fort risque opérationnel |
| Aider à la décision | Générer des recommandations compréhensibles pour l'utilisateur |
| Assurer l'évolutivité | Prévoir une architecture permettant l'ajout de données réelles ou de nouveaux corridors |

Ces objectifs sont cohérents avec le périmètre du projet, car ils couvrent la chaîne complète depuis la génération des données jusqu'à leur exploitation décisionnelle.

---

## 4. Description de la solution proposée

### 4.1 Présentation globale de l'idée

La solution proposée est une plateforme nommée **Urban Traffic Intelligence**. Elle se présente comme un observatoire du trafic urbain appliqué à Rabat. Le système suit plusieurs corridors représentatifs, notamment Agdal vers Hassan, Hay Riad vers Souissi, Océan vers Médina et Yacoub El Mansour vers le centre-ville.

Chaque corridor possède une géométrie, une vitesse libre de référence et un comportement simulé. Des véhicules virtuels se déplacent sur ces corridors et génèrent des événements. Ces événements alimentent une base de données qui sert ensuite au calcul des indicateurs affichés dans le dashboard.

### 4.2 Fonctionnement du système

Le fonctionnement global peut être décrit en cinq étapes :

1. **Définition des corridors** : les axes urbains sont décrits par des points géographiques et une vitesse libre.
2. **Simulation des véhicules** : le système génère des événements avec position, vitesse et horodatage.
3. **Stockage des événements** : les données sont insérées dans PostgreSQL sous forme brute et agrégée.
4. **Calcul des indicateurs** : les modules d'analyse calculent les KPI et les niveaux de congestion.
5. **Restitution décisionnelle** : le tableau de bord affiche les résultats, les graphiques, la carte et les recommandations.

Le flux global est donc :

```text
Corridors -> Simulateur -> Base PostgreSQL -> Calcul des KPI -> Dashboard -> Recommandations
```

### 4.3 Principales fonctionnalités

Les fonctionnalités principales du système sont les suivantes :

- suivi quasi temps réel de l'état du trafic ;
- sélection d'un corridor ou affichage global ;
- calcul de la vitesse moyenne ;
- calcul du flux observé en événements par minute ;
- comptage des véhicules actifs ;
- calcul d'un indice de congestion entre 0 et 1 ;
- classification du trafic en niveau faible, moyen ou élevé ;
- carte interactive des corridors et des points récents ;
- graphiques temporels de vitesse, congestion et volume ;
- score de risque par corridor ;
- recommandation opérationnelle ;
- assistant local répondant aux questions liées au trafic.

### 4.4 Scénarios d'utilisation

**Scénario 1 : supervision globale du réseau.**  
Un opérateur ouvre le tableau de bord et consulte l'état général du trafic. Il observe les KPI principaux et identifie rapidement si le réseau est fluide, sous surveillance ou congestionné.

**Scénario 2 : analyse d'un corridor spécifique.**  
L'utilisateur sélectionne le corridor Yacoub El Mansour vers centre-ville. Le système filtre les données, recalcule les indicateurs et affiche les graphiques correspondant uniquement à cet axe.

**Scénario 3 : prise de décision opérationnelle.**  
Un décideur consulte le score de risque. Le système indique que le corridor le plus prioritaire présente une vitesse faible, un flux élevé et une congestion importante. Une recommandation est alors proposée, par exemple renforcer la surveillance ou préparer une déviation.

**Scénario 4 : consultation cartographique.**  
L'utilisateur observe la carte afin de relier les indicateurs numériques à une localisation réelle. Les corridors et les positions récentes des véhicules permettent une lecture spatiale de la situation.

---

## 5. Analyse fonctionnelle

### 5.1 Acteurs du système

| Acteur | Rôle | Besoin principal |
|---|---|---|
| Administrateur technique | Configure l'environnement, initialise la base et lance les services | Garantir le bon fonctionnement du système |
| Opérateur trafic | Surveille l'état du trafic à travers le dashboard | Comprendre rapidement la situation |
| Décideur | Consulte les priorités et recommandations | Orienter les actions opérationnelles |
| Développeur | Maintient et fait évoluer le projet | Ajouter ou corriger des fonctionnalités |

### 5.2 Cas d'utilisation

**Consulter l'état global du trafic.**  
L'opérateur accède au tableau de bord et consulte les indicateurs globaux. Ce cas d'utilisation est central, car il correspond au premier besoin de supervision.

**Filtrer par corridor.**  
L'utilisateur sélectionne un corridor dans la barre latérale. Le système recalcule les métriques sur le périmètre choisi. Ce cas d'utilisation permet une analyse ciblée.

**Analyser les tendances.**  
Le décideur consulte les courbes de vitesse, congestion et volume sur une période donnée. Cela permet de distinguer une situation ponctuelle d'une dégradation progressive.

**Identifier le corridor prioritaire.**  
Le système combine la congestion, le flux et le nombre de véhicules actifs afin de classer les corridors. Ce cas d'utilisation apporte une aide concrète à la décision.

**Consulter une recommandation.**  
Le module d'aide à la décision formule une synthèse et des actions possibles. Cette fonctionnalité améliore la lisibilité des résultats pour les utilisateurs non techniques.

**Diagnostiquer l'environnement.**  
L'administrateur vérifie la configuration, la connexion à la base et l'état des services. Ce cas d'utilisation contribue à la robustesse du système.

### 5.3 Flux global du système

Le flux fonctionnel commence par l'alimentation des données. Le simulateur produit des événements de circulation. Ces événements sont validés, normalisés puis stockés. Ensuite, le système interroge les tables récentes ou agrégées pour calculer les indicateurs. Les résultats sont transmis au tableau de bord, qui les présente sous forme de cartes, KPI, graphiques et recommandations.

Ce flux traduit une séparation claire entre les responsabilités :

- la simulation produit les données ;
- la base les conserve ;
- le traitement les transforme ;
- l'interface les rend compréhensibles ;
- l'aide à la décision les interprète.

---

## 6. Analyse technique

### 6.1 Architecture générale

L'architecture générale du projet est modulaire. Elle repose sur plusieurs composants indépendants :

| Composant | Rôle |
|---|---|
| Configuration | Chargement des paramètres : base, ville, volume de simulation, rafraîchissement |
| Simulateur | Génération des positions, vitesses et événements |
| Base de données | Stockage de l'historique, des derniers états et des agrégats |
| Traitement | Calcul des métriques et préparation des données |
| Aide à la décision | Priorisation et recommandations |
| Dashboard | Interface utilisateur, carte, graphiques et tableaux |
| Outils | Diagnostic et commandes de maintenance |

Cette architecture permet de modifier un composant sans remettre en cause l'ensemble du système. Par exemple, les données simulées pourraient être remplacées par des données réelles en conservant les modules de traitement et de visualisation.

### 6.2 Technologies possibles et justification

| Technologie | Justification |
|---|---|
| Python | Langage adapté à la simulation, l'analyse de données et le développement rapide |
| PostgreSQL | Base robuste pour les données structurées et temporelles |
| SQLAlchemy | Abstraction de connexion et exécution de requêtes SQL structurées |
| psycopg2 | Insertion performante dans PostgreSQL |
| Pandas | Manipulation des résultats sous forme de tableaux |
| Streamlit | Réalisation rapide d'un tableau de bord interactif |
| Altair | Création de graphiques analytiques clairs |
| Pydeck | Représentation cartographique des corridors et positions |
| Pytest | Validation automatisée des fonctions critiques |

Le choix de ces technologies est cohérent avec la nature du projet. Il permet de construire une solution complète avec un nombre limité d'outils, tout en conservant une bonne lisibilité du code.

### 6.3 Contraintes techniques

Le projet doit respecter plusieurs contraintes. La première est la gestion d'un flux fréquent d'événements. Cela nécessite une insertion en lots et une organisation efficace des tables. La deuxième contrainte est temporelle : les KPI doivent être calculés sur des fenêtres récentes, par exemple les cinq dernières minutes. La troisième contrainte est géographique : les données doivent être compatibles avec une visualisation cartographique.

Une autre contrainte importante concerne la lisibilité. Les indicateurs doivent rester interprétables. Un indice de congestion trop complexe serait difficile à justifier dans un cadre académique. Le projet utilise donc une formule simple fondée sur la perte de vitesse par rapport à une vitesse libre.

Enfin, le système doit être configurable. Le nombre de véhicules simulés, le débit d'événements, la ville, la fenêtre d'analyse et la cadence de rafraîchissement doivent pouvoir être ajustés sans modifier le code source.

---

## 7. Valeur ajoutée du projet

### 7.1 Innovation

L'innovation du projet ne réside pas dans l'invention d'un nouvel algorithme de transport, mais dans l'intégration cohérente de plusieurs briques techniques autour d'un cas d'usage concret. Le système couvre toute la chaîne : simulation, stockage, agrégation, visualisation et recommandation.

La présence d'un module d'aide à la décision constitue également une valeur ajoutée. Le système ne se contente pas d'afficher des courbes ; il interprète les données et propose une lecture opérationnelle de la situation.

### 7.2 Avantages par rapport aux solutions existantes

Par rapport à une application de navigation classique, le projet adopte une vision orientée supervision plutôt qu'une vision conducteur individuel. Il ne cherche pas uniquement à proposer un trajet, mais à comprendre l'état global ou local du réseau.

Par rapport à un système professionnel de gestion du trafic, le projet est plus simple, autonome et adapté à un cadre académique. Il permet de démontrer les principes essentiels sans dépendre d'une infrastructure lourde.

Par rapport à une visualisation statique, le projet offre un flux dynamique, des calculs de KPI, une carte, des tendances et une recommandation. Il apporte donc une vision plus complète de la supervision.

---

## 8. Limites et défis

### 8.1 Difficultés potentielles

La première difficulté concerne la représentativité des données. Comme les événements sont simulés, ils ne reflètent pas exactement la réalité du terrain. Le modèle doit donc être présenté comme un démonstrateur et non comme une mesure officielle du trafic.

La deuxième difficulté concerne la performance. Si le volume d'événements devient très élevé, la base de données et le tableau de bord peuvent nécessiter des optimisations supplémentaires : index, agrégats, limitation des points affichés et requêtes plus ciblées.

La troisième difficulté concerne la conception des indicateurs. Un indicateur doit être simple à comprendre, mais suffisamment pertinent pour représenter une situation complexe. L'indice de congestion fondé sur la vitesse moyenne est lisible, mais il ne prend pas en compte tous les facteurs réels du trafic.

### 8.2 Risques techniques ou organisationnels

| Risque | Impact | Mesure d'atténuation |
|---|---|---|
| Indisponibilité de PostgreSQL | Le dashboard ne peut pas charger les données | Ajouter des diagnostics et messages d'erreur clairs |
| Volume trop élevé d'événements | Ralentissement des insertions ou requêtes | Utiliser l'insertion en lots et des agrégats temporels |
| Données simulées mal interprétées | Confusion entre démonstration et réalité | Documenter explicitement la nature simulée du projet |
| Complexité de l'interface | Difficulté d'utilisation | Prioriser les KPI essentiels et les vues synthétiques |
| Évolution du périmètre | Risque de dispersion fonctionnelle | Maintenir une architecture modulaire et un périmètre clair |

---

## 9. Perspectives d'évolution

### 9.1 Améliorations futures

Plusieurs améliorations peuvent être envisagées. La première consiste à intégrer des données réelles issues de capteurs, de fichiers historiques ou d'API de mobilité. Cette évolution permettrait de passer d'un démonstrateur simulé à un outil d'observation plus proche du terrain.

La deuxième amélioration concerne la prédiction. En exploitant l'historique des événements, le système pourrait anticiper une dégradation du trafic et générer des alertes avant que la congestion ne devienne critique.

La troisième amélioration porte sur l'ergonomie. Le tableau de bord pourrait intégrer des profils utilisateurs, des alertes configurables, des exports de rapports et une comparaison entre périodes.

### 9.2 Extensions possibles

Les extensions possibles sont nombreuses :

- ajout de nouveaux corridors dans Rabat ;
- extension à d'autres villes marocaines ;
- intégration de données météo ou événementielles ;
- prise en compte des transports publics ;
- détection automatique d'anomalies ;
- génération de rapports journaliers ;
- module de recommandation d'itinéraires plus avancé ;
- déploiement sur une infrastructure cloud ;
- intégration d'un modèle d'apprentissage automatique pour la prédiction de congestion.

Ces perspectives montrent que le projet constitue une base solide pour un système plus large de mobilité intelligente. Sa conception modulaire facilite l'évolution progressive vers des usages plus avancés et plus proches d'un contexte réel.

