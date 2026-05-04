# Introduction générale

## Contexte du domaine

La mobilité urbaine représente aujourd'hui un enjeu majeur pour les villes modernes. L'augmentation du nombre de véhicules, la concentration des activités administratives, économiques et sociales dans les centres urbains, ainsi que la croissance des déplacements quotidiens entraînent une pression croissante sur les infrastructures routières. Cette situation provoque des phénomènes de congestion, des pertes de temps, une hausse de la consommation énergétique et une dégradation de la qualité de vie des usagers.

Dans ce contexte, les systèmes intelligents de transport constituent une réponse technologique permettant d'améliorer la compréhension et la gestion du trafic. Ces systèmes reposent sur la collecte, le traitement et la visualisation de données relatives à la circulation. Ils permettent aux gestionnaires urbains de disposer d'indicateurs synthétiques, d'identifier les zones sensibles et de prendre des décisions plus pertinentes.

Le présent projet s'inscrit dans cette logique. Il porte sur la conception d'un observatoire intelligent du trafic urbain appliqué à la ville de Rabat. L'idée principale consiste à représenter plusieurs corridors routiers, à suivre leur état de circulation et à fournir une aide à la décision à travers des indicateurs et des recommandations.

## Problématique

La gestion du trafic urbain nécessite une vision claire, actualisée et interprétable de l'état du réseau routier. Or, dans de nombreux contextes, les données disponibles sont dispersées, difficiles à exploiter ou dépendantes de solutions externes. Les décideurs et opérateurs peuvent alors manquer d'un outil synthétique leur permettant d'identifier rapidement les axes les plus congestionnés, d'évaluer l'évolution du trafic et de choisir les actions prioritaires.

La problématique centrale du projet peut donc être formulée ainsi :

**Comment concevoir un système d'observation et d'aide à la décision capable de représenter l'état du trafic urbain, d'analyser les niveaux de congestion sur plusieurs corridors et de fournir une information claire aux utilisateurs chargés de la supervision ?**

Cette problématique se décline en plusieurs questions de recherche et de conception :

- comment modéliser les corridors routiers d'une ville dans un système informatique ;
- quels indicateurs permettent de représenter de manière compréhensible l'état du trafic ;
- comment structurer les besoins fonctionnels d'un outil de supervision urbaine ;
- quelle architecture adopter pour séparer la collecte, le traitement, l'analyse et la visualisation ;
- comment représenter les interactions entre les utilisateurs et le système à l'aide de modèles UML ;
- comment assurer l'évolutivité du système vers une utilisation future avec des données réelles.

## Objectifs du projet

L'objectif général du projet est de concevoir une plateforme d'observation intelligente du trafic urbain permettant de suivre l'état de plusieurs corridors et d'appuyer la prise de décision.

Les objectifs spécifiques sont les suivants :

- proposer une modélisation conceptuelle du trafic urbain autour de corridors routiers ;
- définir les acteurs et les cas d'utilisation principaux ;
- identifier les besoins fonctionnels et non fonctionnels ;
- concevoir une architecture globale claire et évolutive ;
- définir les principales classes du système, leurs attributs, leurs opérations et leurs relations ;
- décrire les scénarios d'interaction à travers des diagrammes de séquence ;
- justifier les choix techniques au regard des exigences du projet.

## Méthodologie adoptée

La méthodologie adoptée repose sur une démarche d'analyse et de conception structurée. Elle commence par l'étude du contexte et des limites des solutions existantes. Elle se poursuit par la formulation d'une proposition de solution adaptée au besoin identifié. Ensuite, les exigences fonctionnelles et non fonctionnelles sont précisées afin de cadrer le périmètre du système.

La conception est ensuite réalisée à l'aide d'une approche orientée objet et de diagrammes UML. Les cas d'utilisation décrivent les interactions entre les acteurs et le système. Le diagramme de classes formalise les entités principales, leurs attributs, leurs méthodes et leurs relations. Le diagramme de séquence illustre le déroulement temporel d'un scénario significatif.

Cette démarche permet de produire une vision académique et rigoureuse du projet avant toute réalisation technique détaillée.

## Structure du document

Le document est organisé en quatre chapitres. Le premier chapitre présente le contexte du domaine, l'analyse critique de l'existant et la problématique. Le deuxième chapitre expose la solution proposée, ses objectifs fonctionnels, sa valeur ajoutée et ses cas d'utilisation principaux. Le troisième chapitre détaille les besoins fonctionnels, non fonctionnels et les contraintes techniques. Le quatrième chapitre présente la conception du système, notamment l'architecture globale et les modèles UML. Le rapport se termine par une conclusion générale, les apports du projet et les perspectives d'évolution.

---

# Chapitre 1 : Étude du contexte et problématique

## 1.1 Présentation du domaine

Le domaine du projet relève des systèmes intelligents de transport, souvent désignés par l'expression ITS, pour *Intelligent Transportation Systems*. Ces systèmes visent à améliorer la gestion des déplacements grâce à l'utilisation des technologies de l'information, de la communication et de l'analyse de données.

Dans un environnement urbain, un système intelligent de transport peut remplir plusieurs fonctions : observer l'état des routes, détecter les congestions, analyser les flux, prévoir l'évolution du trafic, informer les usagers ou aider les responsables à prendre des décisions. Il peut être alimenté par différentes sources : capteurs routiers, données GPS, caméras, historiques de circulation, applications mobiles ou simulations.

Le projet étudié se concentre sur l'observation et l'analyse du trafic par corridor. Un corridor désigne ici un axe routier ou un itinéraire représentatif reliant deux zones urbaines. Cette approche est pertinente, car elle permet de simplifier la complexité du réseau routier tout en conservant une représentation utile pour la supervision.

## 1.2 Analyse critique de l'existant

Les solutions existantes de suivi du trafic peuvent être regroupées en plusieurs catégories. Les applications de navigation fournissent des informations utiles aux conducteurs, les centres de contrôle urbain s'appuient sur des capteurs et des caméras, tandis que les outils de simulation permettent d'expérimenter des scénarios dans un cadre maîtrisé.

| Catégorie de solution | Apports principaux | Limites observées |
|---|---|---|
| Applications de navigation | Information rapide, itinéraires alternatifs, vision utilisateur | Données propriétaires, accès limité aux données brutes, dépendance à un fournisseur |
| Capteurs routiers | Mesures réelles et localisées | Coût d'installation, maintenance, couverture parfois partielle |
| Caméras de surveillance | Observation visuelle directe | Traitement complexe, contraintes juridiques et éthiques |
| Tableaux de bord institutionnels | Vision synthétique pour les décideurs | Nécessitent une infrastructure de données mature |
| Simulateurs académiques | Environnement contrôlé, reproductible et pédagogique | Écart possible avec les conditions réelles du terrain |

Cette analyse montre qu'une solution académique pertinente doit privilégier la clarté, la modularité et la reproductibilité. Elle doit permettre de comprendre la logique d'un système de supervision sans dépendre immédiatement d'une infrastructure réelle coûteuse.

## 1.3 Limites des solutions actuelles

Les solutions actuelles présentent plusieurs limites. Premièrement, les données réelles sont souvent difficiles à obtenir, soit parce qu'elles appartiennent à des plateformes privées, soit parce qu'elles nécessitent des conventions institutionnelles. Deuxièmement, les systèmes professionnels de gestion du trafic peuvent être complexes et peu accessibles dans un cadre pédagogique.

Troisièmement, certaines solutions orientées utilisateur, comme les applications de navigation, répondent principalement au besoin du conducteur individuel. Elles ne fournissent pas nécessairement une vision globale adaptée à un opérateur de supervision ou à un décideur public. Enfin, les indicateurs produits ne sont pas toujours transparents, ce qui rend difficile leur interprétation académique.

Ces limites justifient la conception d'un système démonstratif permettant de modéliser le trafic, de calculer des indicateurs explicites et de présenter les résultats sous une forme compréhensible.

## 1.4 Formulation détaillée de la problématique

Le problème ne se limite pas à l'affichage d'une carte ou de quelques statistiques. Il s'agit de concevoir un système capable de transformer des observations de circulation en informations utiles pour l'aide à la décision. Cette transformation suppose une chaîne cohérente : représentation des corridors, acquisition ou génération de données, calcul d'indicateurs, interprétation des résultats et restitution visuelle.

La problématique détaillée peut être formulée comme suit :

**Dans quelle mesure une plateforme de supervision structurée autour de corridors urbains peut-elle fournir une vision synthétique et exploitable du trafic, tout en restant suffisamment modulaire pour évoluer vers l'intégration de données réelles et de mécanismes de décision avancés ?**

Cette formulation met l'accent sur trois dimensions :

- la dimension informationnelle : produire des indicateurs fiables et compréhensibles ;
- la dimension fonctionnelle : répondre aux besoins des opérateurs et décideurs ;
- la dimension architecturale : concevoir un système évolutif et maintenable.

---

# Chapitre 2 : Proposition de solution

## 2.1 Présentation de l'idée de projet

Le projet proposé consiste à concevoir un observatoire intelligent du trafic urbain pour la ville de Rabat. Le système permettrait de suivre plusieurs corridors routiers, d'estimer leur état de circulation et de présenter les informations sous forme de tableaux, cartes et indicateurs décisionnels.

L'idée repose sur une représentation simplifiée mais structurée du réseau routier. Au lieu de modéliser toute la ville, le système se concentre sur des corridors significatifs, par exemple des axes reliant des quartiers administratifs, résidentiels ou économiques. Cette approche permet d'obtenir une vision opérationnelle sans rendre le modèle excessivement complexe.

Le système envisagé comprend quatre fonctions principales :

- observer l'état des corridors ;
- calculer des indicateurs de trafic ;
- visualiser les résultats ;
- assister l'utilisateur dans la priorisation des actions.

## 2.2 Objectifs fonctionnels

Les objectifs fonctionnels traduisent les services attendus du système du point de vue utilisateur.

| Référence | Objectif fonctionnel | Description |
|---|---|---|
| OF1 | Suivre plusieurs corridors | Le système doit permettre de représenter plusieurs axes urbains |
| OF2 | Consulter les indicateurs | L'utilisateur doit visualiser la vitesse, le flux et la congestion |
| OF3 | Filtrer l'analyse | L'utilisateur doit pouvoir choisir un corridor ou une période |
| OF4 | Identifier les priorités | Le système doit classer les corridors selon leur niveau de criticité |
| OF5 | Visualiser spatialement | Les corridors doivent être représentés sur une carte |
| OF6 | Aider à la décision | Le système doit formuler une recommandation claire |
| OF7 | Consulter l'historique | L'utilisateur doit pouvoir observer l'évolution temporelle |

## 2.3 Valeur ajoutée

La valeur ajoutée du projet réside dans sa capacité à transformer une idée de supervision du trafic en un modèle structuré, compréhensible et évolutif. Contrairement à une simple application de visualisation, le système proposé intègre une logique d'analyse et d'aide à la décision.

La première valeur ajoutée est pédagogique. Le projet permet de comprendre la chaîne complète d'un système de transport intelligent : données, indicateurs, visualisation et décision. La deuxième est fonctionnelle : il fournit une lecture synthétique de l'état du trafic. La troisième est architecturale : la conception modulaire facilite l'évolution vers des données réelles ou des modèles prédictifs.

## 2.4 Cas d'utilisation principaux

Les cas d'utilisation principaux sont les suivants :

| Cas d'utilisation | Acteur principal | Description |
|---|---|---|
| Consulter l'état général du trafic | Opérateur trafic | L'acteur consulte les indicateurs globaux du réseau |
| Filtrer par corridor | Opérateur trafic | L'acteur sélectionne un corridor pour une analyse détaillée |
| Visualiser la carte | Opérateur trafic | L'acteur observe la localisation des corridors et des événements |
| Analyser les tendances | Décideur | L'acteur consulte les graphiques temporels |
| Identifier le corridor prioritaire | Décideur | Le système indique l'axe nécessitant le plus d'attention |
| Obtenir une recommandation | Décideur | Le système propose une action ou une orientation décisionnelle |
| Administrer les paramètres | Administrateur | L'acteur configure les paramètres généraux du système |

Ces cas d'utilisation montrent que le système n'est pas uniquement informatif. Il vise aussi à accompagner l'utilisateur dans l'interprétation des données.

---

# Chapitre 3 : Analyse et spécifications

## 3.1 Besoins fonctionnels

Les besoins fonctionnels décrivent les fonctionnalités que le système doit offrir.

| Référence | Besoin fonctionnel | Priorité |
|---|---|---|
| BF1 | Le système doit permettre la représentation de corridors routiers | Élevée |
| BF2 | Le système doit associer à chaque corridor un état de circulation | Élevée |
| BF3 | Le système doit calculer un indice de congestion | Élevée |
| BF4 | Le système doit afficher les indicateurs sous forme synthétique | Élevée |
| BF5 | Le système doit permettre le filtrage par corridor | Moyenne |
| BF6 | Le système doit afficher des tendances temporelles | Élevée |
| BF7 | Le système doit classer les corridors par niveau de priorité | Élevée |
| BF8 | Le système doit fournir une recommandation d'aide à la décision | Moyenne |
| BF9 | Le système doit afficher les données sur une carte | Moyenne |
| BF10 | Le système doit gérer différents profils d'acteurs | Moyenne |

## 3.2 Besoins non fonctionnels

Les besoins non fonctionnels définissent les qualités attendues du système.

| Référence | Besoin non fonctionnel | Justification |
|---|---|---|
| BNF1 | Lisibilité | Les utilisateurs doivent comprendre rapidement les indicateurs |
| BNF2 | Modularité | Les composants doivent pouvoir évoluer indépendamment |
| BNF3 | Maintenabilité | La structure doit faciliter les corrections et améliorations |
| BNF4 | Évolutivité | Le système doit pouvoir intégrer de nouveaux corridors ou sources de données |
| BNF5 | Fiabilité | Les indicateurs doivent être calculés selon des règles explicites |
| BNF6 | Performance | L'affichage des résultats doit rester fluide |
| BNF7 | Sécurité | Les accès d'administration doivent être contrôlés dans une version future |
| BNF8 | Traçabilité | Les données et décisions doivent pouvoir être historisées |

## 3.3 Contraintes techniques

Même si le rapport se concentre sur l'analyse et la conception, certaines contraintes techniques doivent être prises en compte dès la phase de modélisation.

Premièrement, le système doit manipuler des données temporelles. Chaque observation de trafic doit être associée à une date et une heure afin de permettre l'analyse de l'évolution. Deuxièmement, les données sont géographiques, car les corridors et les événements doivent être localisables. Troisièmement, les indicateurs doivent être calculés de manière régulière et cohérente.

Le système doit également respecter une architecture séparant les responsabilités. La couche de données ne doit pas être mélangée avec la couche de présentation. La couche d'analyse doit rester indépendante afin de pouvoir évoluer vers des modèles plus avancés.

Les principales contraintes sont donc :

- gestion de données temporelles ;
- gestion de données géographiques ;
- séparation entre données, traitement et présentation ;
- possibilité d'intégrer ultérieurement des données réelles ;
- nécessité de produire des indicateurs compréhensibles ;
- capacité à représenter plusieurs corridors ;
- extensibilité vers la prédiction ou l'alerte automatique.

---

# Chapitre 4 : Conception du système

## 4.1 Architecture globale

L'architecture globale proposée repose sur une organisation en couches. Cette architecture permet de séparer les responsabilités et de rendre le système plus maintenable.

La première couche est la couche de données. Elle contient les observations de trafic, les informations sur les corridors et les agrégats nécessaires au calcul des indicateurs. La deuxième couche est la couche de traitement. Elle calcule les métriques, évalue la congestion et classe les corridors. La troisième couche est la couche de décision. Elle interprète les résultats et formule des recommandations. La quatrième couche est la couche de présentation. Elle affiche les tableaux de bord, graphiques et cartes aux utilisateurs.

L'architecture peut être représentée comme suit :

```text
Acteurs utilisateurs
        |
Interface de supervision
        |
Couche d'analyse et d'aide à la décision
        |
Couche de traitement des indicateurs
        |
Couche de données trafic et corridors
```

Ce choix est justifié par la nécessité de rendre le système évolutif. Par exemple, une future source de données réelle pourrait être ajoutée au niveau de la couche de données sans modifier profondément la couche de présentation.

## 4.2 Diagramme de cas d'utilisation

Le diagramme de cas d'utilisation doit représenter les interactions entre les acteurs et le système. Il est recommandé de placer le système dans un rectangle nommé **Observatoire intelligent du trafic urbain**.

### Acteurs

Trois acteurs principaux doivent être représentés :

- **Administrateur** : responsable de la configuration générale du système ;
- **Opérateur trafic** : utilisateur chargé de surveiller l'état des corridors ;
- **Décideur** : utilisateur chargé d'exploiter les analyses pour orienter les décisions.

### Cas d'utilisation

Les cas d'utilisation à dessiner dans le rectangle du système sont :

- **Gérer les corridors** ;
- **Consulter l'état global du trafic** ;
- **Filtrer les données par corridor** ;
- **Visualiser la carte du trafic** ;
- **Consulter les indicateurs de congestion** ;
- **Analyser les tendances temporelles** ;
- **Identifier le corridor prioritaire** ;
- **Consulter une recommandation opérationnelle** ;
- **Configurer les paramètres du système**.

### Relations UML

L'acteur **Administrateur** est associé aux cas d'utilisation **Configurer les paramètres du système** et **Gérer les corridors**.

L'acteur **Opérateur trafic** est associé aux cas d'utilisation **Consulter l'état global du trafic**, **Filtrer les données par corridor**, **Visualiser la carte du trafic** et **Consulter les indicateurs de congestion**.

L'acteur **Décideur** est associé aux cas d'utilisation **Analyser les tendances temporelles**, **Identifier le corridor prioritaire** et **Consulter une recommandation opérationnelle**.

Une relation `<<include>>` peut être ajoutée entre **Identifier le corridor prioritaire** et **Consulter les indicateurs de congestion**, car l'identification d'une priorité nécessite l'évaluation des indicateurs. Une relation `<<extend>>` peut être utilisée entre **Consulter une recommandation opérationnelle** et **Identifier le corridor prioritaire**, car la recommandation enrichit l'analyse lorsque des données suffisantes sont disponibles.

## 4.3 Diagramme de classes

Le diagramme de classes représente la structure statique du système. Il doit inclure les classes principales, leurs attributs, leurs méthodes et leurs relations.

### Classe `Utilisateur`

**Attributs :**

- `idUtilisateur : int`
- `nom : string`
- `email : string`
- `role : RoleUtilisateur`

**Méthodes :**

- `seConnecter()`
- `consulterTableauBord()`
- `choisirCorridor(corridor : Corridor)`

**Relations :**

- un `Utilisateur` peut consulter plusieurs `TableauBord` ;
- cardinalité : `Utilisateur 1..* -> 0..* Consultation`.

### Classe `Administrateur`

Cette classe spécialise `Utilisateur`.

**Méthodes :**

- `configurerSysteme()`
- `ajouterCorridor(corridor : Corridor)`
- `modifierCorridor(corridor : Corridor)`

**Relation UML :**

- généralisation : `Administrateur` hérite de `Utilisateur`.

### Classe `OperateurTrafic`

Cette classe spécialise `Utilisateur`.

**Méthodes :**

- `surveillerTrafic()`
- `filtrerParCorridor(corridor : Corridor)`
- `visualiserCarte()`

**Relation UML :**

- généralisation : `OperateurTrafic` hérite de `Utilisateur`.

### Classe `Decideur`

Cette classe spécialise `Utilisateur`.

**Méthodes :**

- `consulterSynthese()`
- `analyserPriorites()`
- `validerDecision(recommandation : Recommandation)`

**Relation UML :**

- généralisation : `Decideur` hérite de `Utilisateur`.

### Classe `Corridor`

**Attributs :**

- `idCorridor : string`
- `nom : string`
- `origine : string`
- `destination : string`
- `vitesseLibre : float`
- `geometrie : Geometrie`

**Méthodes :**

- `calculerLongueur()`
- `obtenirEtatCourant()`
- `mettreAJourEtat(etat : EtatTrafic)`

**Relations :**

- un `Corridor` possède plusieurs `ObservationTrafic` ;
- cardinalité : `Corridor 1 -> 0..* ObservationTrafic`.

### Classe `ObservationTrafic`

**Attributs :**

- `idObservation : int`
- `horodatage : datetime`
- `vitesse : float`
- `flux : int`
- `latitude : float`
- `longitude : float`

**Méthodes :**

- `validerObservation()`
- `normaliserDonnees()`

**Relations :**

- une `ObservationTrafic` appartient à un seul `Corridor` ;
- cardinalité : `ObservationTrafic * -> 1 Corridor`.

### Classe `IndicateurTrafic`

**Attributs :**

- `vitesseMoyenne : float`
- `fluxMoyen : float`
- `nombreVehiculesActifs : int`
- `indiceCongestion : float`
- `niveauCongestion : string`

**Méthodes :**

- `calculerVitesseMoyenne()`
- `calculerFluxMoyen()`
- `calculerIndiceCongestion()`
- `determinerNiveauCongestion()`

**Relations :**

- un `IndicateurTrafic` est calculé à partir de plusieurs `ObservationTrafic` ;
- cardinalité : `IndicateurTrafic 1 -> 1..* ObservationTrafic`.

### Classe `AnalyseTrafic`

**Attributs :**

- `dateAnalyse : datetime`
- `periodeAnalyse : int`
- `scorePriorite : float`

**Méthodes :**

- `classerCorridors()`
- `identifierCorridorPrioritaire()`
- `analyserTendance()`

**Relations :**

- une `AnalyseTrafic` utilise plusieurs `IndicateurTrafic` ;
- cardinalité : `AnalyseTrafic 1 -> 1..* IndicateurTrafic`.

### Classe `Recommandation`

**Attributs :**

- `idRecommandation : int`
- `niveauRisque : string`
- `message : string`
- `actionProposee : string`
- `dateGeneration : datetime`

**Méthodes :**

- `genererMessage()`
- `associerCorridor(corridor : Corridor)`
- `definirNiveauRisque()`

**Relations :**

- une `Recommandation` concerne un seul `Corridor` prioritaire ;
- cardinalité : `Recommandation 0..* -> 1 Corridor`.

### Classe `TableauBord`

**Attributs :**

- `idTableauBord : int`
- `dateAffichage : datetime`
- `filtreCorridor : string`
- `periode : int`

**Méthodes :**

- `afficherIndicateurs()`
- `afficherCarte()`
- `afficherGraphiques()`
- `afficherRecommandation()`

**Relations :**

- un `TableauBord` affiche plusieurs `IndicateurTrafic` ;
- cardinalité : `TableauBord 1 -> 0..* IndicateurTrafic`.

### Synthèse des relations principales

| Relation | Type UML | Cardinalité |
|---|---|---|
| `Administrateur` hérite de `Utilisateur` | Généralisation | 1 vers 1 |
| `OperateurTrafic` hérite de `Utilisateur` | Généralisation | 1 vers 1 |
| `Decideur` hérite de `Utilisateur` | Généralisation | 1 vers 1 |
| `Corridor` contient `ObservationTrafic` | Association / composition logique | 1 vers 0..* |
| `IndicateurTrafic` utilise `ObservationTrafic` | Dépendance | 1 vers 1..* |
| `AnalyseTrafic` utilise `IndicateurTrafic` | Agrégation | 1 vers 1..* |
| `Recommandation` concerne `Corridor` | Association | 0..* vers 1 |
| `TableauBord` affiche `IndicateurTrafic` | Association | 1 vers 0..* |

## 4.4 Diagramme de séquence

Le diagramme de séquence doit illustrer un scénario central : **consultation de l'état du trafic et génération d'une recommandation**.

### Participants

Les lignes de vie à représenter sont :

- `Utilisateur`
- `InterfaceTableauBord`
- `ServiceAnalyseTrafic`
- `ServiceIndicateurs`
- `BaseDonneesTrafic`
- `ServiceRecommandation`

### Scénario détaillé

1. L'`Utilisateur` demande l'ouverture du tableau de bord.
2. `InterfaceTableauBord` envoie une requête à `ServiceAnalyseTrafic` pour obtenir l'état courant du trafic.
3. `ServiceAnalyseTrafic` demande à `ServiceIndicateurs` de calculer les indicateurs.
4. `ServiceIndicateurs` interroge `BaseDonneesTrafic` afin d'obtenir les observations récentes.
5. `BaseDonneesTrafic` retourne les observations correspondant à la période et au corridor sélectionné.
6. `ServiceIndicateurs` calcule la vitesse moyenne, le flux et l'indice de congestion.
7. `ServiceIndicateurs` retourne les indicateurs calculés à `ServiceAnalyseTrafic`.
8. `ServiceAnalyseTrafic` classe les corridors selon leur score de priorité.
9. `ServiceAnalyseTrafic` transmet le corridor prioritaire à `ServiceRecommandation`.
10. `ServiceRecommandation` génère une recommandation adaptée au niveau de risque.
11. `ServiceAnalyseTrafic` retourne les indicateurs, le classement et la recommandation à `InterfaceTableauBord`.
12. `InterfaceTableauBord` affiche les résultats à l'`Utilisateur`.

### Messages UML à dessiner

| Ordre | Émetteur | Récepteur | Message |
|---:|---|---|---|
| 1 | Utilisateur | InterfaceTableauBord | `ouvrirTableauBord()` |
| 2 | InterfaceTableauBord | ServiceAnalyseTrafic | `demanderEtatTrafic(filtre, periode)` |
| 3 | ServiceAnalyseTrafic | ServiceIndicateurs | `calculerIndicateurs(filtre, periode)` |
| 4 | ServiceIndicateurs | BaseDonneesTrafic | `obtenirObservations(filtre, periode)` |
| 5 | BaseDonneesTrafic | ServiceIndicateurs | `retournerObservations()` |
| 6 | ServiceIndicateurs | ServiceAnalyseTrafic | `retournerIndicateurs()` |
| 7 | ServiceAnalyseTrafic | ServiceAnalyseTrafic | `classerCorridors()` |
| 8 | ServiceAnalyseTrafic | ServiceRecommandation | `genererRecommandation(corridorPrioritaire)` |
| 9 | ServiceRecommandation | ServiceAnalyseTrafic | `retournerRecommandation()` |
| 10 | ServiceAnalyseTrafic | InterfaceTableauBord | `retournerSynthese()` |
| 11 | InterfaceTableauBord | Utilisateur | `afficherResultats()` |

Une condition alternative peut être ajoutée avec un fragment UML `alt` :

- si les données sont disponibles, le système calcule les indicateurs et génère la recommandation ;
- sinon, le système affiche un message indiquant que les données sont insuffisantes.

## 4.5 Justification des choix techniques

Le premier choix important est l'architecture en couches. Ce choix est justifié par la nécessité de séparer les responsabilités du système. Une telle séparation facilite la maintenance, les tests et les évolutions futures.

Le deuxième choix est la modélisation orientée objet. Elle convient au projet, car les concepts manipulés sont clairement identifiables : utilisateur, corridor, observation, indicateur, analyse et recommandation. Chaque classe possède une responsabilité précise, ce qui renforce la cohérence du modèle.

Le troisième choix concerne l'utilisation d'indicateurs explicites. Un système de supervision doit produire des informations compréhensibles par des profils techniques et non techniques. L'indice de congestion, le niveau de risque et le score de priorité constituent des représentations synthétiques adaptées à l'aide à la décision.

Le quatrième choix est l'intégration d'une dimension cartographique. Le trafic urbain étant un phénomène spatial, sa visualisation sur une carte renforce la compréhension de la situation. Elle permet de relier les indicateurs à des zones géographiques concrètes.

Enfin, le choix d'une conception évolutive est essentiel. Même si le projet peut initialement s'appuyer sur des données simulées, l'architecture doit rester compatible avec l'intégration future de données réelles, de modules prédictifs ou de systèmes d'alerte.

---

# Conclusion

## Synthèse

Ce rapport a présenté l'analyse et la conception d'un observatoire intelligent du trafic urbain appliqué à la ville de Rabat. Le projet répond à une problématique actuelle liée à la congestion urbaine et au besoin de disposer d'outils de supervision clairs, structurés et exploitables.

L'étude du contexte a montré que les solutions existantes présentent des limites en matière d'accès aux données, de transparence des indicateurs et d'adaptation à un cadre académique. La solution proposée repose sur une représentation par corridors, des indicateurs de trafic et une logique d'aide à la décision.

## Apports du projet

Le principal apport du projet est la formalisation d'un système complet de supervision du trafic, depuis la représentation des corridors jusqu'à la recommandation opérationnelle. Le projet apporte également une démarche méthodologique claire, fondée sur l'analyse des besoins, la spécification des exigences et la modélisation UML.

Sur le plan académique, le projet permet de mobiliser plusieurs compétences : analyse fonctionnelle, conception orientée objet, modélisation UML, réflexion architecturale et justification des choix techniques.

## Perspectives

Plusieurs perspectives peuvent être envisagées. La première consiste à intégrer des données réelles provenant de capteurs, d'applications de mobilité ou de fichiers historiques. La deuxième concerne l'ajout de modèles prédictifs permettant d'anticiper l'évolution de la congestion. La troisième perspective porte sur la gestion des alertes automatiques lorsque certains seuils sont dépassés.

Le système pourrait également être étendu à d'autres villes ou enrichi par des fonctionnalités de comparaison entre périodes, de simulation de scénarios ou d'aide au choix d'itinéraires. Ces évolutions renforceraient son intérêt comme outil de supervision et comme support d'aide à la décision pour la mobilité urbaine.

