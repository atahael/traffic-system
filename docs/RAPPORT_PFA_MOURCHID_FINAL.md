# MOURCHID : SYSTEME INTELLIGENT DE SUPERVISION ET D'AIDE A LA DECISION POUR LE TRAFIC URBAIN A RABAT

Rapport de Projet de Fin d'Annee

Filiere : Informatique

Projet : Observatoire decisionnel du trafic urbain et de la mobilite

Ville d'etude : Rabat

---

# SOMMAIRE

REMERCIEMENTS

RESUME

ABSTRACT

LISTE DES FIGURES

LISTE DES TABLEAUX

LISTE DES ABREVIATIONS

INTRODUCTION GENERALE

1. Contexte du projet
2. Problematique
3. Objectifs du projet
4. Organisation du rapport

CHAPITRE 1 : ETUDE DU CONTEXTE ET DE L'EXISTANT

1.1 Mobilite urbaine et congestion du trafic
1.2 Systemes intelligents de transport
1.3 Analyse des solutions existantes
1.4 Limites de l'existant et solution proposee

CHAPITRE 2 : ANALYSE DES BESOINS

2.1 Presentation generale du systeme
2.2 Identification des acteurs
2.3 Besoins fonctionnels
2.4 Besoins non fonctionnels

CHAPITRE 3 : CONCEPTION DU SYSTEME

3.1 Architecture generale du systeme
3.2 Conception de la base de donnees
3.3 Modelisation des corridors et des indicateurs
3.4 Diagrammes UML du systeme

CHAPITRE 4 : REALISATION ET IMPLEMENTATION

4.1 Environnement technique utilise
4.2 Implementation du simulateur de trafic
4.3 Implementation du traitement des donnees
4.4 Implementation du tableau de bord et de l'aide a la decision

CHAPITRE 5 : TESTS ET VALIDATION

5.1 Strategie de test
5.2 Tests realises
5.3 Resultats obtenus
5.4 Limites du systeme

CONCLUSION GENERALE

1. Synthese du travail realise
2. Apports du projet
3. Perspectives d'amelioration

BIBLIOGRAPHIE / WEBOGRAPHIE

ANNEXES

Annexe A : Guide d'installation
Annexe B : Captures d'ecran du dashboard
Annexe C : Schema de la base de donnees
Annexe D : Resultats des tests

---

# REMERCIEMENTS

Avant de presenter ce travail, je tiens a exprimer ma gratitude a toutes les personnes qui ont contribue, directement ou indirectement, a la realisation de ce projet de fin d'annee.

Je remercie tout d'abord mes enseignants et encadrants pour leur accompagnement, leurs conseils et leurs orientations durant la periode de realisation du projet. Leurs remarques m'ont permis de mieux structurer mon travail, d'ameliorer ma demarche et de comprendre l'importance d'une analyse claire avant la phase de developpement.

Je remercie egalement l'ensemble de l'equipe pedagogique pour les connaissances transmises au cours de la formation, notamment dans les domaines de la programmation, des bases de donnees, de l'analyse des besoins, de la conception logicielle et de la realisation d'applications informatiques.

Enfin, j'adresse mes remerciements a ma famille et a mes proches pour leur soutien, leurs encouragements et leur patience tout au long de ce travail.

---

# RESUME

La gestion du trafic urbain constitue un enjeu important pour les grandes villes, notamment dans un contexte marque par l'augmentation du nombre de vehicules et la croissance des deplacements quotidiens. Les embouteillages, la baisse de la vitesse moyenne et la difficulte d'identifier rapidement les axes les plus charges necessitent la mise en place d'outils capables de transformer les donnees de circulation en informations exploitables.

Ce projet, intitule **Mourchid : Systeme intelligent de supervision et d'aide a la decision pour le trafic urbain a Rabat**, propose une plateforme informatique permettant de simuler, stocker, analyser et visualiser des donnees de trafic urbain. Le systeme repose sur un simulateur Python qui genere des evenements de circulation sur plusieurs corridors de Rabat. Ces evenements sont stockes dans une base de donnees PostgreSQL, puis exploites par des modules de traitement afin de calculer des indicateurs tels que la vitesse moyenne, le flux, le nombre de vehicules actifs et l'indice de congestion.

Les resultats sont presentes dans un tableau de bord interactif developpe avec Streamlit. Celui-ci permet de consulter les indicateurs, d'observer les tendances, de visualiser les corridors sur une carte, de filtrer les donnees et d'obtenir une recommandation operationnelle. Le projet integre egalement un module d'aide a la decision capable d'identifier le corridor le plus prioritaire selon l'etat du trafic.

Le systeme a ete valide par des tests unitaires portant sur les calculs de congestion, le classement des itineraire, les graphiques du dashboard et la croissance du simulateur. Les tests executes avec l'environnement virtuel du projet ont donne le resultat suivant : **10 tests reussis**.

Mots-cles : trafic urbain, mobilite, Rabat, simulation, PostgreSQL, Streamlit, indicateurs, congestion, aide a la decision.

---

# ABSTRACT

Urban traffic management is an important challenge for modern cities, especially with the continuous growth of vehicles and daily mobility needs. Congestion, decreasing average speed and the difficulty of identifying critical road axes require tools capable of transforming traffic data into useful information.

This project, entitled **Mourchid: Intelligent supervision and decision-support system for urban traffic in Rabat**, proposes a software platform for simulating, storing, analyzing and visualizing urban traffic data. The system is based on a Python simulator that generates traffic events on several corridors in Rabat. These events are stored in a PostgreSQL database and then processed to compute indicators such as average speed, traffic flow, active vehicles and congestion index.

The results are displayed through an interactive Streamlit dashboard. The dashboard allows users to view key indicators, analyze trends, visualize corridors on a map, filter data and obtain operational recommendations. The project also includes a decision-support module that identifies the most critical corridor according to traffic conditions.

The system was validated through unit tests covering congestion calculations, route ranking, dashboard charts and simulator growth. The tests executed in the project virtual environment produced the following result: **10 passed tests**.

Keywords: urban traffic, mobility, Rabat, simulation, PostgreSQL, Streamlit, indicators, congestion, decision support.

---

# LISTE DES FIGURES

Figure 1 : Principe general d'un systeme intelligent de supervision du trafic urbain

Figure 2 : Architecture generale du systeme Mourchid

Figure 3 : Flux de donnees du systeme

Figure 4 : Schema conceptuel de la base de donnees

Figure 5 : Diagramme de cas d'utilisation

Figure 6 : Diagramme de classes

Figure 7 : Diagramme de sequence du scenario de consultation du dashboard

Figure 8 : Capture de l'interface principale du dashboard

Figure 9 : Capture de la carte de trafic et des corridors

Figure 10 : Capture des graphiques d'analyse du trafic

---

# LISTE DES TABLEAUX

Tableau 1 : Comparaison des solutions existantes

Tableau 2 : Acteurs du systeme

Tableau 3 : Besoins fonctionnels

Tableau 4 : Besoins non fonctionnels

Tableau 5 : Structure des modules du projet

Tableau 6 : Tables principales de la base de donnees

Tableau 7 : Indicateurs de trafic utilises

Tableau 8 : Technologies utilisees

Tableau 9 : Tests realises

Tableau 10 : Resultats de validation fonctionnelle

---

# LISTE DES ABREVIATIONS

| Abreviation | Signification |
|---|---|
| PFA | Projet de Fin d'Annee |
| ITS | Intelligent Transportation Systems |
| KPI | Key Performance Indicator |
| SGBD | Systeme de Gestion de Base de Donnees |
| SQL | Structured Query Language |
| GPS | Global Positioning System |
| API | Application Programming Interface |
| UML | Unified Modeling Language |
| CSV | Comma-Separated Values |
| PDF | Portable Document Format |

---

# INTRODUCTION GENERALE

## 1. Contexte du projet

La mobilite urbaine constitue aujourd'hui l'un des enjeux majeurs auxquels sont confrontees les grandes villes. Avec l'augmentation du nombre de vehicules, la concentration des activites administratives et economiques, ainsi que la croissance des deplacements quotidiens, les infrastructures routieres deviennent de plus en plus sollicitees. Cette situation entraine souvent des problemes de circulation tels que les embouteillages, la baisse de la vitesse moyenne, l'allongement des temps de trajet et la difficulte de gerer efficacement les axes routiers les plus charges.

Dans une ville comme Rabat, capitale administrative du Maroc, la circulation represente un enjeu important, notamment au niveau des axes reliant les quartiers residentiels, administratifs et economiques. Les deplacements frequents entre les differentes zones de la ville peuvent generer des situations de congestion, surtout pendant les heures de pointe. Pour mieux comprendre ces phenomenes, il devient necessaire de disposer d'outils capables d'observer l'etat du trafic, d'analyser les donnees disponibles et de presenter les resultats de maniere claire.

Les systemes intelligents de transport repondent a ce besoin en utilisant les technologies de l'information pour ameliorer la gestion de la mobilite. Ces systemes permettent de collecter des donnees, de les stocker, de les traiter et de les visualiser afin d'aider les responsables a prendre de meilleures decisions. Ils peuvent etre utilises pour surveiller les routes, detecter les zones congestionnees, analyser les tendances du trafic ou encore proposer des actions adaptees.

Le present projet, intitule **Mourchid : Systeme intelligent de supervision et d'aide a la decision pour le trafic urbain a Rabat**, s'inscrit dans cette orientation. Il consiste a developper une plateforme informatique permettant de simuler le trafic urbain sur plusieurs corridors de la ville de Rabat, de stocker les evenements generes dans une base de donnees, de calculer des indicateurs de circulation et de les afficher dans un tableau de bord interactif.

Figure 1 : Principe general d'un systeme intelligent de supervision du trafic urbain

Description de la figure : cette figure doit representer la chaine suivante : sources de donnees trafic, stockage, traitement analytique, tableau de bord et prise de decision. Elle montre comment les donnees brutes sont transformees en indicateurs et recommandations.

## 2. Problematique

La gestion du trafic urbain necessite une information claire, rapide et exploitable. Cependant, les donnees liees a la circulation sont generalement nombreuses, variables et difficiles a interpreter directement. Un evenement de trafic peut contenir plusieurs informations telles que l'identifiant du vehicule, sa position, sa vitesse, le corridor emprunte et l'heure de passage. Pris separement, ces elements ne permettent pas toujours de comprendre l'etat global du reseau routier.

Le veritable defi consiste donc a transformer ces donnees brutes en indicateurs simples et utiles. Un operateur ou un decideur doit pouvoir connaitre rapidement la vitesse moyenne sur un axe, le niveau de congestion, le nombre de vehicules actifs et le corridor qui necessite le plus d'attention. Sans outil adapte, cette analyse peut devenir lente, imprecise et difficile a exploiter.

La problematique principale de ce projet peut etre formulee ainsi :

**Comment concevoir et realiser un systeme capable de simuler, stocker, analyser et visualiser les donnees du trafic urbain afin d'aider a identifier les corridors congestionnes et a faciliter la prise de decision ?**

Cette problematique amene plusieurs questions secondaires. Comment modeliser les corridors routiers de Rabat dans un systeme informatique ? Comment generer des donnees de trafic coherentes ? Comment organiser le stockage des evenements dans une base de donnees ? Quels indicateurs choisir pour representer l'etat du trafic ? Et comment presenter ces informations dans une interface claire et comprehensible pour l'utilisateur ?

## 3. Objectifs du projet

L'objectif principal de ce projet est de concevoir et developper une plateforme de supervision du trafic urbain appliquee a la ville de Rabat. Cette plateforme doit permettre de suivre l'etat de plusieurs corridors, d'analyser les conditions de circulation et de fournir une aide a la decision a travers des indicateurs et des recommandations.

Plus precisement, le projet vise a atteindre les objectifs suivants :

- modeliser plusieurs corridors representatifs de la ville de Rabat ;
- simuler le deplacement de vehicules sur ces corridors ;
- generer des evenements contenant la position, la vitesse, le corridor et l'horodatage ;
- stocker les donnees de trafic dans une base PostgreSQL ;
- calculer des indicateurs comme la vitesse moyenne, le flux, les vehicules actifs et l'indice de congestion ;
- afficher les resultats dans un tableau de bord interactif developpe avec Streamlit ;
- visualiser les corridors et les vehicules recents sur une carte ;
- identifier automatiquement le corridor le plus prioritaire ;
- proposer une recommandation operationnelle selon l'etat du trafic ;
- tester et valider les principales fonctionnalites du systeme.

Ainsi, le projet couvre toute la chaine de traitement de l'information : depuis la generation des donnees jusqu'a leur exploitation dans une interface d'aide a la decision.

## 4. Organisation du rapport

Ce rapport est organise en cinq chapitres principaux.

Le premier chapitre, intitule **Etude du contexte et de l'existant**, presente le domaine de la mobilite urbaine et les problemes lies a la congestion du trafic. Il introduit egalement les systemes intelligents de transport, analyse quelques solutions existantes et montre leurs limites afin de justifier la solution proposee.

Le deuxieme chapitre, intitule **Analyse des besoins**, decrit le systeme a realiser. Il identifie les differents acteurs concernes, presente les besoins fonctionnels et non fonctionnels, et definit les principales attentes auxquelles le systeme doit repondre.

Le troisieme chapitre, intitule **Conception du systeme**, presente l'architecture generale de la solution. Il decrit la conception de la base de donnees, la modelisation des corridors et des indicateurs de trafic, ainsi que les diagrammes UML necessaires pour representer le fonctionnement du systeme.

Le quatrieme chapitre, intitule **Realisation et implementation**, detaille la partie technique du projet. Il presente l'environnement de developpement, l'implementation du simulateur de trafic, du traitement des donnees, du tableau de bord et du module d'aide a la decision.

Le cinquieme chapitre, intitule **Tests et validation**, presente les tests effectues pour verifier le bon fonctionnement du systeme. Il expose egalement les resultats obtenus, la validation des fonctionnalites principales et les limites observees.

Enfin, le rapport se termine par une conclusion generale qui resume le travail realise, presente les apports du projet et propose quelques perspectives d'amelioration pour les versions futures.

---

# CHAPITRE 1 : ETUDE DU CONTEXTE ET DE L'EXISTANT

## 1.1 Mobilite urbaine et congestion du trafic

La mobilite urbaine designe l'ensemble des deplacements effectues au sein d'une ville ou d'une agglomeration. Elle concerne les deplacements des citoyens, des vehicules particuliers, des transports publics, des services d'urgence et des marchandises. Dans les grandes villes, cette mobilite devient complexe, car elle depend de nombreux facteurs : densite de population, horaires de travail, infrastructures routieres, activites economiques, evenements, conditions meteorologiques et comportements des usagers.

La congestion du trafic apparait lorsque la demande de circulation depasse la capacite disponible du reseau routier. Elle se traduit par une diminution de la vitesse, une augmentation des temps de trajet et parfois un blocage partiel ou total de certains axes. Ce phenomene touche particulierement les axes principaux, les carrefours, les entrees de ville et les zones administratives ou commerciales.

A Rabat, certains corridors peuvent connaitre des variations importantes de circulation selon l'heure de la journee. Les deplacements vers le centre-ville, les quartiers administratifs et les zones d'activite peuvent provoquer des ralentissements aux heures de pointe. Il est donc utile de disposer d'un outil permettant de suivre l'etat des corridors, d'analyser les vitesses et d'identifier les zones sensibles.

Dans le cadre de ce projet, la congestion n'est pas mesuree directement par des capteurs reels. Elle est estimee a partir de donnees simulees et d'une comparaison entre la vitesse moyenne observee et une vitesse de reference appelee vitesse libre. Cette approche reste pedagogique, mais elle permet de comprendre le principe general d'un systeme de supervision du trafic.

## 1.2 Systemes intelligents de transport

Les systemes intelligents de transport, ou ITS, regroupent les solutions informatiques et electroniques utilisees pour ameliorer la gestion des deplacements. Ils peuvent intervenir a plusieurs niveaux : collecte des donnees, stockage, traitement, analyse, prediction, information des usagers et aide a la decision.

Un systeme intelligent de transport peut exploiter plusieurs types de donnees : donnees GPS, capteurs routiers, cameras, applications mobiles, historiques de circulation ou simulations. Ces donnees sont ensuite transformees en indicateurs afin de comprendre l'etat du trafic et d'anticiper les problemes.

Dans un contexte de ville intelligente, les ITS jouent un role essentiel. Ils permettent aux gestionnaires urbains d'avoir une meilleure vision du reseau routier et de prendre des decisions plus rapides. Par exemple, un tableau de bord peut aider a identifier un axe congestionne, a suivre une baisse de vitesse ou a recommander une deviation.

Le projet Mourchid s'inspire de cette logique. Il propose une version pedagogique et demonstrative d'un systeme intelligent de transport. Au lieu de s'appuyer sur des capteurs physiques, il utilise un simulateur de trafic afin de generer des donnees exploitables. Cette solution permet de construire une chaine complete allant de la generation des donnees jusqu'a l'aide a la decision.

## 1.3 Analyse des solutions existantes

Avant de proposer une solution, il est important d'analyser les outils existants dans le domaine du trafic urbain. Plusieurs categories de solutions peuvent etre distinguees : applications de navigation, capteurs routiers, cameras de surveillance, centres de controle et simulateurs.

Tableau 1 : Comparaison des solutions existantes

| Solution | Principe | Avantages | Limites |
|---|---|---|---|
| Waze / Google Maps | Navigation temps reel basee sur les donnees utilisateurs | Information rapide, itineraire alternatif, large utilisation | Donnees proprietaires, vision orientee conducteur, acces limite aux donnees brutes |
| Cameras urbaines | Observation visuelle du trafic | Vision directe de la situation | Cout d'installation, traitement manuel ou complexe, contraintes de confidentialite |
| Capteurs routiers | Mesure physique de flux ou vitesse | Donnees reelles et localisees | Installation couteuse, maintenance, couverture limitee |
| Tableaux de bord institutionnels | Supervision centralisee du trafic | Vision globale et aide a la decision | Infrastructure lourde, integration complexe |
| Simulateurs academiques | Generation de scenarios controles | Pedagogique, reproductible, independant des capteurs | Donnees non reelles, precision limitee |

Cette comparaison montre que les solutions professionnelles peuvent etre puissantes, mais elles necessitent souvent une infrastructure importante. Les applications de navigation sont tres utiles pour les conducteurs, mais elles ne donnent pas toujours une vision decisionnelle du reseau. Les simulateurs, quant a eux, offrent un cadre ideal pour l'apprentissage, la demonstration et la validation d'une architecture logicielle.

## 1.4 Limites de l'existant et solution proposee

Les solutions existantes presentent plusieurs limites dans le cadre d'un projet academique. Premierement, l'acces aux donnees reelles de circulation peut etre difficile. Ces donnees peuvent appartenir a des entreprises privees ou necessiter des autorisations institutionnelles. Deuxiemement, les systemes professionnels de gestion du trafic sont parfois complexes a installer et a maintenir. Troisiemement, certaines plateformes ne permettent pas d'expliquer clairement la maniere dont les indicateurs sont calcules.

Ces limites justifient le choix d'une solution basee sur la simulation. Le projet Mourchid propose un systeme complet et autonome permettant de reproduire un flux de donnees de trafic, de stocker ces donnees, de calculer des indicateurs et de les afficher dans un tableau de bord. Cette approche permet de maitriser l'ensemble de la chaine technique et de presenter un projet coherent dans un contexte PFA.

La solution proposee repose sur quatre idees principales. La premiere est la modelisation de corridors routiers representatifs de Rabat. La deuxieme est la simulation de vehicules circulant sur ces corridors. La troisieme est l'utilisation d'une base de donnees PostgreSQL pour stocker les evenements et les agregats. La quatrieme est la creation d'un tableau de bord interactif capable d'afficher les resultats et de proposer une recommandation.

Ce choix permet de realiser un systeme clair, demonstrable et evolutif. Dans une version future, les donnees simulees pourraient etre remplacees par des donnees reelles issues de capteurs, d'API ou de fichiers historiques.

---

# CHAPITRE 2 : ANALYSE DES BESOINS

## 2.1 Presentation generale du systeme

Le systeme Mourchid est une plateforme de supervision et d'aide a la decision pour le trafic urbain. Il a pour objectif de suivre plusieurs corridors de Rabat, de simuler des evenements de circulation, de calculer des indicateurs et de presenter les resultats sous forme de tableau de bord.

Le systeme est compose de plusieurs modules. Le premier module est le simulateur, charge de produire des evenements contenant un identifiant de vehicule, une date, une position, une vitesse et un corridor. Le deuxieme module est la base de donnees, qui permet de stocker les evenements bruts, le dernier etat des vehicules et les agregats par minute. Le troisieme module est le traitement, qui calcule les indicateurs. Le quatrieme module est le dashboard, qui affiche les donnees et les recommandations.

Le systeme fonctionne selon une logique de chaine de donnees. Les donnees sont d'abord generees par le simulateur, puis inserees dans PostgreSQL. Ensuite, les modules de traitement interrogent la base afin de produire des indicateurs comme la vitesse moyenne, le flux et l'indice de congestion. Enfin, le dashboard affiche ces resultats a l'utilisateur.

Figure 2 : Architecture generale du systeme Mourchid

Description de la figure : cette figure doit presenter les composants principaux du systeme : simulateur Python, base PostgreSQL, module de traitement, dashboard Streamlit et module d'aide a la decision.

Source Mermaid possible :

```mermaid
flowchart LR
    A[Simulateur Python] --> B[(PostgreSQL)]
    B --> C[Module de traitement]
    C --> D[Dashboard Streamlit]
    C --> E[Aide a la decision]
    D --> F[Operateur / Decideur]
    E --> F
```

## 2.2 Identification des acteurs

L'identification des acteurs permet de comprendre qui interagit avec le systeme et quels sont les besoins de chaque utilisateur. Dans ce projet, les acteurs sont principalement fonctionnels et techniques.

Tableau 2 : Acteurs du systeme

| Acteur | Role | Besoin principal |
|---|---|---|
| Administrateur technique | Configure l'environnement, initialise la base et lance les services | Assurer le bon fonctionnement du systeme |
| Operateur trafic | Consulte le dashboard, les KPI, la carte et les graphiques | Comprendre rapidement l'etat du trafic |
| Decideur | Observe les recommandations et les priorites | Prendre une decision operationnelle |
| Developpeur | Maintient et fait evoluer le projet | Ajouter des fonctionnalites et corriger les erreurs |

L'administrateur technique intervient surtout au niveau de la configuration et du lancement du systeme. L'operateur trafic utilise principalement l'interface pour surveiller les corridors. Le decideur s'interesse aux syntheses et aux recommandations. Le developpeur, quant a lui, intervient dans l'evolution du projet.

## 2.3 Besoins fonctionnels

Les besoins fonctionnels decrivent les services que le systeme doit fournir. Ils correspondent aux fonctionnalites attendues par les utilisateurs et aux traitements necessaires pour atteindre les objectifs du projet.

Tableau 3 : Besoins fonctionnels

| Reference | Besoin fonctionnel | Description |
|---|---|---|
| BF1 | Simuler des vehicules | Generer des vehicules circulant sur les corridors de Rabat |
| BF2 | Generer des evenements | Produire des donnees contenant position, vitesse, corridor et horodatage |
| BF3 | Stocker les donnees | Inserer les evenements dans une base PostgreSQL |
| BF4 | Calculer les KPI | Calculer vitesse moyenne, flux, vehicules actifs et congestion |
| BF5 | Afficher un dashboard | Presenter les donnees dans une interface Streamlit |
| BF6 | Visualiser la carte | Afficher les corridors et les points recents |
| BF7 | Filtrer les resultats | Permettre le filtrage par corridor et periode |
| BF8 | Identifier les priorites | Determiner le corridor le plus sensible |
| BF9 | Generer une recommandation | Proposer une decision selon l'etat du trafic |
| BF10 | Exporter les resultats | Produire des exports CSV ou PDF |
| BF11 | Controler la simulation | Demarrer, arreter ou relancer le simulateur |
| BF12 | Repondre aux questions trafic | Fournir un assistant local lie aux indicateurs du projet |

Ces besoins couvrent l'ensemble du cycle de vie des donnees : generation, stockage, analyse, affichage et exploitation decisionnelle.

## 2.4 Besoins non fonctionnels

Les besoins non fonctionnels representent les qualites attendues du systeme. Ils ne decrivent pas directement une fonctionnalite, mais ils influencent la maniere dont le systeme doit fonctionner.

Tableau 4 : Besoins non fonctionnels

| Reference | Besoin non fonctionnel | Description |
|---|---|---|
| BNF1 | Performance | Le systeme doit inserer et lire les donnees efficacement |
| BNF2 | Fiabilite | Les calculs doivent etre coherents et reproductibles |
| BNF3 | Modularite | Les composants doivent etre separes et faciles a maintenir |
| BNF4 | Lisibilite | Le dashboard doit etre clair pour l'utilisateur |
| BNF5 | Evolutivite | Le projet doit permettre l'ajout de nouveaux corridors ou sources de donnees |
| BNF6 | Configurabilite | Les parametres doivent etre modifies via l'environnement ou le fichier `.env` |
| BNF7 | Testabilite | Les fonctions critiques doivent etre verifiables par des tests |
| BNF8 | Portabilite | Le projet doit pouvoir etre execute localement dans un environnement Python |

Le respect de ces besoins permet d'obtenir une application plus robuste et plus facile a faire evoluer. Par exemple, l'architecture modulaire permet de remplacer le simulateur par une vraie source de donnees dans le futur sans modifier totalement le dashboard.

---

# CHAPITRE 3 : CONCEPTION DU SYSTEME

## 3.1 Architecture generale du systeme

L'architecture du projet Mourchid repose sur une separation claire des responsabilites. Chaque partie du systeme possede un role precis. Cette organisation facilite la comprehension du code, la maintenance et l'evolution du projet.

Le simulateur est responsable de la generation des donnees. Il produit des evenements de trafic en continu. Ces evenements sont inseres dans la base de donnees PostgreSQL. La base conserve l'historique brut, le dernier etat de chaque vehicule et les agregats temporels. Les modules de traitement calculent ensuite les indicateurs necessaires au dashboard. Enfin, l'interface Streamlit affiche les donnees, les graphiques, la carte et les recommandations.

Tableau 5 : Structure des modules du projet

| Module | Role |
|---|---|
| `traffic_system/config` | Gestion des parametres et variables d'environnement |
| `traffic_system/database` | Connexion PostgreSQL, schema, ingestion, bootstrap et reset |
| `traffic_system/simulator` | Definition des corridors et generation des evenements |
| `traffic_system/processing` | Calcul des indicateurs, routes et aide a la decision |
| `traffic_system/dashboard` | Interface Streamlit et chargement des donnees |
| `traffic_system/tools` | Outils de diagnostic |
| `tests` | Tests unitaires du projet |
| `website` | Site vitrine du projet Mourchid |

Figure 3 : Flux de donnees du systeme

Description de la figure : cette figure doit montrer le parcours des donnees depuis le simulateur jusqu'au dashboard. Elle doit mettre en evidence la transformation des evenements bruts en indicateurs et recommandations.

Source Mermaid possible :

```mermaid
flowchart TD
    A[Corridors de Rabat] --> B[Simulation des vehicules]
    B --> C[Evenements trafic]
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

## 3.2 Conception de la base de donnees

La base de donnees joue un role central dans le projet. Elle permet de stocker les evenements generes par le simulateur et de fournir des donnees exploitables au dashboard. Le choix de PostgreSQL est justifie par sa robustesse, sa compatibilite avec les donnees structurees et sa capacite a gerer efficacement les requetes SQL.

Le schema du projet contient trois tables principales. La table `traffic_events` conserve l'historique complet des evenements. La table `traffic_vehicle_latest` garde le dernier etat connu de chaque vehicule. La table `traffic_minute_rollups` contient les agregats par minute, ce qui permet d'accelerer l'affichage des graphiques.

Tableau 6 : Tables principales de la base de donnees

| Table | Role | Donnees principales |
|---|---|---|
| `traffic_events` | Historique complet | Vehicule, timestamp, ville, corridor, latitude, longitude, vitesse |
| `traffic_vehicle_latest` | Dernier etat des vehicules | Derniere position et vitesse par vehicule |
| `traffic_minute_rollups` | Agregats temporels | Nombre d'evenements, somme des vitesses et derniere date par minute |

La table `traffic_events` permet de conserver toutes les observations generees. Elle est utile pour l'historique et l'analyse detaillee. La table `traffic_vehicle_latest` est optimisee pour l'affichage en direct, car elle evite de relire tout l'historique pour connaitre la position actuelle des vehicules. La table `traffic_minute_rollups` reduit le volume de donnees a traiter pour les graphiques temporels.

Figure 4 : Schema conceptuel de la base de donnees

Description de la figure : cette figure doit representer les trois tables principales et leurs champs. Elle montre que les evenements alimentent a la fois l'historique, le dernier etat des vehicules et les agregats par minute.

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

## 3.3 Modelisation des corridors et des indicateurs

Dans ce projet, un corridor represente un axe routier significatif de Rabat. Chaque corridor possede un identifiant, un nom, une polyline et une vitesse libre de reference. La polyline est une suite de points geographiques permettant de representer le trajet sur la carte. Le simulateur utilise cette polyline pour positionner les vehicules.

Les corridors modelises dans le projet sont notamment :

- Agdal vers Hassan ;
- Hay Riad vers Souissi ;
- Ocean vers Medina ;
- Yacoub El Mansour vers le centre-ville.

Chaque corridor possede une vitesse libre. Cette valeur sert de reference pour calculer la congestion. Si la vitesse moyenne observee est proche de la vitesse libre, le trafic est considere fluide. Si elle baisse fortement, l'indice de congestion augmente.

Tableau 7 : Indicateurs de trafic utilises

| Indicateur | Description | Utilite |
|---|---|---|
| Vitesse moyenne | Moyenne des vitesses observees sur une periode | Evaluer la fluidite du trafic |
| Vehicules actifs | Nombre de vehicules recents | Mesurer l'activite observee |
| Flux | Nombre d'evenements par minute | Evaluer la charge de donnees ou de circulation |
| Indice de congestion | `1 - vitesse moyenne / vitesse libre` | Mesurer le ralentissement |
| Niveau de congestion | FAIBLE, MOYEN ou ELEVE | Faciliter la lecture utilisateur |
| Score de priorite | Combinaison congestion, flux et vehicules actifs | Identifier le corridor prioritaire |

La formule principale du projet est l'indice de congestion :

```text
Indice de congestion = max(0, min(1, 1 - vitesse_moyenne / vitesse_libre))
```

Cette formule donne une valeur comprise entre 0 et 1. Une valeur proche de 0 indique une circulation fluide. Une valeur proche de 1 indique une forte congestion.

## 3.4 Diagrammes UML du systeme

Les diagrammes UML permettent de representer le systeme de maniere visuelle. Ils facilitent la comprehension des acteurs, des classes principales et des interactions.

Figure 5 : Diagramme de cas d'utilisation

Description de la figure : ce diagramme doit montrer les acteurs Administrateur technique, Operateur trafic, Decideur et Developpeur. Les cas d'utilisation principaux sont : lancer la simulation, consulter le dashboard, filtrer par corridor, visualiser la carte, consulter les KPI, obtenir une recommandation, exporter les donnees et executer les tests.

Source Mermaid possible :

```mermaid
flowchart LR
    Admin[Administrateur technique]
    Operateur[Operateur trafic]
    Decideur[Decideur]
    Dev[Developpeur]
    System((Systeme Mourchid))

    Admin --> UC1[Lancer / arreter la simulation]
    Admin --> UC2[Initialiser la base]
    Operateur --> UC3[Consulter le dashboard]
    Operateur --> UC4[Filtrer par corridor]
    Operateur --> UC5[Visualiser la carte]
    Decideur --> UC6[Consulter la recommandation]
    Decideur --> UC7[Identifier le corridor prioritaire]
    Dev --> UC8[Executer les tests]
```

Figure 6 : Diagramme de classes

Description de la figure : ce diagramme doit representer les classes principales : Corridor, Vehicle, TrafficEvent, LiveMetrics, TrafficAdvice, RouteRecommendation et DashboardData. Il montre les donnees manipulees par le systeme et les relations entre la simulation, les indicateurs et la decision.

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

Figure 7 : Diagramme de sequence du scenario de consultation du dashboard

Description de la figure : ce diagramme doit montrer le deroulement suivant : l'utilisateur ouvre le dashboard, l'interface charge les donnees, le module de traitement interroge PostgreSQL, les KPI sont calcules, la recommandation est generee, puis les resultats sont affiches.

Source Mermaid possible :

```mermaid
sequenceDiagram
    actor U as Utilisateur
    participant D as Dashboard Streamlit
    participant T as Module de traitement
    participant B as PostgreSQL
    participant A as Aide a la decision

    U->>D: Ouvrir le dashboard
    D->>T: Demander les donnees trafic
    T->>B: Lire latest, rollups et points recents
    B-->>T: Retourner les donnees
    T->>T: Calculer KPI et congestion
    T->>A: Generer recommandation
    A-->>T: Retourner decision
    T-->>D: Envoyer synthese
    D-->>U: Afficher KPI, carte, graphiques et conseil
```

---

# CHAPITRE 4 : REALISATION ET IMPLEMENTATION

## 4.1 Environnement technique utilise

La realisation du projet repose principalement sur le langage Python. Ce choix est adapte au projet, car Python dispose de bibliotheques performantes pour la simulation, la manipulation de donnees, les bases de donnees et la creation de tableaux de bord.

Tableau 8 : Technologies utilisees

| Technologie | Role dans le projet |
|---|---|
| Python | Langage principal du projet |
| PostgreSQL | Stockage des evenements et agregats |
| SQLAlchemy | Connexion a la base et execution des requetes |
| psycopg2 | Insertion performante en lots |
| Pandas | Manipulation des donnees sous forme de tableaux |
| Streamlit | Creation du dashboard interactif |
| Altair | Generation des graphiques |
| PyDeck | Visualisation cartographique |
| streamlit-autorefresh | Rafraichissement automatique du dashboard |
| python-dotenv | Chargement de la configuration `.env` |
| Pytest | Tests unitaires |

Le projet utilise egalement un fichier de configuration `.env` permettant de definir les parametres principaux, comme l'URL de la base de donnees, la ville, le nombre de vehicules simules, la vitesse de generation des evenements et la fenetre temporelle des KPI.

## 4.2 Implementation du simulateur de trafic

Le simulateur constitue la source principale de donnees du projet. Il est implemente dans le module `traffic_system/simulator`. Son role est de produire des evenements de trafic de maniere continue.

Chaque vehicule possede un identifiant, une position sur un corridor, une direction, un facteur de vitesse et une derniere vitesse connue. Le simulateur fait avancer les vehicules sur les polylines des corridors. A chaque cycle, il genere un evenement contenant les informations suivantes :

- identifiant du vehicule ;
- horodatage ;
- ville ;
- identifiant du corridor ;
- latitude ;
- longitude ;
- vitesse en km/h.

Le simulateur prend egalement en compte des elements qui rendent le scenario plus credible. Par exemple, certaines periodes de la journee peuvent augmenter la pression sur le trafic. Certains corridors possedent des zones de ralentissement. Un bruit faible est ajoute aux vitesses afin d'eviter une simulation trop uniforme.

La generation se fait par lots afin d'ameliorer les performances d'insertion dans PostgreSQL. Cette approche evite d'envoyer une requete SQL pour chaque evenement. Les evenements sont regroupes, normalises puis inseres dans les tables correspondantes.

## 4.3 Implementation du traitement des donnees

Le traitement des donnees est realise dans le module `traffic_system/processing`. Il contient les fonctions necessaires pour interroger la base de donnees et calculer les indicateurs.

Le module `metrics.py` permet de calculer les metriques principales. Il recupere les donnees recentes, calcule la vitesse moyenne, le nombre de vehicules actifs, le flux par minute et l'indice de congestion. Il permet aussi de recuperer les points recents pour la carte et les agregats par minute pour les graphiques.

Le module `advisor.py` est charge de l'aide a la decision. Il analyse les indicateurs, identifie le corridor le plus prioritaire et produit une recommandation operationnelle. Cette recommandation tient compte de la congestion, du flux, du nombre de vehicules actifs et de la tendance recente.

Le module `routes.py` permet de classer les itineraire selon l'origine et la destination choisies. Il combine l'adequation du trajet et l'etat du trafic pour proposer un corridor pertinent. Cette fonctionnalite permet de relier la supervision du trafic a une logique de navigation.

## 4.4 Implementation du tableau de bord et de l'aide a la decision

Le dashboard est implemente avec Streamlit dans le module `traffic_system/dashboard/app.py`. Il constitue l'interface principale du projet. L'utilisateur peut y consulter les KPI, les graphiques, la carte, les details par corridor et les recommandations.

L'interface propose plusieurs fonctionnalites :

- selection de la ville et du corridor ;
- choix de la periode d'analyse ;
- affichage des indicateurs principaux ;
- visualisation des tendances temporelles ;
- comparaison entre corridors ;
- carte interactive avec PyDeck ;
- integration de Waze pour le contexte de navigation ;
- assistant local permettant de poser des questions liees au trafic ;
- exports CSV et PDF ;
- controle du simulateur depuis l'interface.

Figure 8 : Capture de l'interface principale du dashboard

Description de la figure : inserer une capture montrant les KPI principaux, les filtres et l'etat global du reseau.

Figure 9 : Capture de la carte de trafic et des corridors

Description de la figure : inserer une capture montrant les corridors de Rabat, les points recents des vehicules et les couleurs associees a l'etat du trafic.

Figure 10 : Capture des graphiques d'analyse du trafic

Description de la figure : inserer une capture montrant les graphiques de vitesse, congestion, flux et comparaison entre corridors.

L'aide a la decision est l'un des elements importants du projet. Elle ne se limite pas a afficher des donnees, mais propose une interpretation. Par exemple, si un corridor presente une forte congestion et une tendance de degradation, le systeme peut recommander de renforcer la surveillance ou de proposer un itineraire alternatif.

---

# CHAPITRE 5 : TESTS ET VALIDATION

## 5.1 Strategie de test

La validation du projet repose sur des tests unitaires et une validation fonctionnelle. Les tests unitaires permettent de verifier les fonctions critiques du systeme, notamment les calculs de congestion, le classement des itineraire, les graphiques du dashboard et la croissance du simulateur.

L'objectif des tests est de s'assurer que les indicateurs sont calcules correctement et que les principales fonctionnalites ne produisent pas d'erreurs. Une attention particuliere est accordee aux fonctions qui influencent directement la decision, car une erreur dans ces calculs pourrait produire une recommandation incorrecte.

La strategie de test comprend donc :

- la verification des formules de congestion ;
- la verification des seuils de classification ;
- la verification du classement des routes ;
- la verification de la generation des graphiques ;
- la verification du comportement de croissance du simulateur.

## 5.2 Tests realises

Les tests sont regroupes dans le dossier `tests`. Ils sont executes avec Pytest depuis l'environnement virtuel du projet.

Tableau 9 : Tests realises

| Fichier de test | Objectif |
|---|---|
| `test_processing.py` | Tester l'indice de congestion, les seuils, l'assistant et les routes |
| `test_dashboard_charts.py` | Verifier que les graphiques Altair generent des specifications valides |
| `test_simulator_growth.py` | Verifier la croissance progressive du nombre de vehicules simules |

Les tests du module de traitement verifient que l'indice de congestion reste toujours compris entre 0 et 1. Ils verifient aussi les seuils de classification FAIBLE, MOYEN et ELEVE. Les tests de routes s'assurent que le systeme privilegie le corridor correspondant a l'origine et a la destination choisies. Les tests du dashboard garantissent que les graphiques peuvent etre generes sans erreur.

## 5.3 Resultats obtenus

Les tests ont ete executes avec la commande suivante :

```text
.\.venv\Scripts\python.exe -m pytest
```

Le resultat obtenu est le suivant :

```text
collected 10 items

tests\test_dashboard_charts.py .                                         [ 10%]
tests\test_processing.py .......                                         [ 80%]
tests\test_simulator_growth.py ..                                        [100%]

10 passed
```

Tableau 10 : Resultats de validation fonctionnelle

| Fonctionnalite | Resultat attendu | Etat |
|---|---|---|
| Simulation des vehicules | Les vehicules sont generes progressivement | Valide |
| Calcul de la congestion | L'indice reste entre 0 et 1 | Valide |
| Classification du trafic | Les niveaux FAIBLE, MOYEN et ELEVE sont corrects | Valide |
| Classement des itineraire | Le corridor adapte au trajet est priorise | Valide |
| Graphiques du dashboard | Les graphiques Altair sont generes correctement | Valide |
| Croissance du simulateur | Le nombre de vehicules augmente selon la configuration | Valide |

Ces resultats montrent que les principales fonctions du projet sont operationnelles. Les tests ne remplacent pas une validation en conditions reelles, mais ils permettent de confirmer la coherence du coeur metier.

## 5.4 Limites du systeme

Malgre les resultats obtenus, le systeme presente certaines limites. La premiere limite concerne la nature des donnees. Le projet utilise des donnees simulees et non des donnees mesurees directement sur le terrain. Les resultats doivent donc etre interpretes comme une demonstration technique et non comme une mesure officielle du trafic de Rabat.

La deuxieme limite concerne le modele de congestion. L'indice utilise repose principalement sur la comparaison entre la vitesse moyenne et la vitesse libre. Cette formule est simple et explicable, mais elle ne prend pas en compte tous les facteurs reels du trafic, comme les feux de signalisation, les accidents, la meteo, les travaux ou les comportements individuels.

La troisieme limite concerne le deploiement. Le projet est principalement concu pour fonctionner localement, avec PostgreSQL et Streamlit. Une version de production necessiterait une infrastructure plus robuste, une authentification, une gestion des droits d'acces et une surveillance continue.

Enfin, le systeme ne contient pas encore de module de prediction avancee. Les recommandations sont basees sur des regles et des indicateurs actuels. Une evolution future pourrait integrer des modeles d'apprentissage automatique pour anticiper la congestion.

---

# CONCLUSION GENERALE

## 1. Synthese du travail realise

Ce projet a permis de concevoir et de realiser une plateforme complete de supervision du trafic urbain appliquee a la ville de Rabat. Le systeme developpe couvre toute la chaine de traitement des donnees : simulation, stockage, analyse, visualisation et aide a la decision.

Le simulateur genere des evenements de trafic sur plusieurs corridors representatifs de Rabat. Ces evenements sont stockes dans une base PostgreSQL, organisee autour de tables d'historique, de dernier etat des vehicules et d'agregats par minute. Les modules de traitement calculent ensuite les indicateurs necessaires a l'analyse : vitesse moyenne, flux, vehicules actifs, indice de congestion et niveau de risque.

Le dashboard Streamlit permet de presenter ces informations sous une forme claire et interactive. Il offre des KPI, des graphiques, une carte, des filtres, des exports et une aide a la decision. Le module de recommandation permet d'identifier le corridor prioritaire et de proposer une action operationnelle.

## 2. Apports du projet

Le principal apport du projet est la realisation d'un systeme coherent et modulaire capable de transformer des donnees brutes en information decisionnelle. Le projet montre comment une architecture informatique peut etre utilisee pour gerer un cas concret lie a la mobilite urbaine.

Sur le plan technique, le projet a permis de mettre en pratique plusieurs competences : programmation Python, gestion d'une base PostgreSQL, insertion en lots, calcul d'indicateurs, manipulation de donnees avec Pandas, creation d'un dashboard Streamlit, visualisation cartographique et tests unitaires.

Sur le plan fonctionnel, le projet apporte une vision claire du trafic par corridor. Il permet a un utilisateur de comprendre rapidement l'etat du reseau, d'identifier les zones sensibles et d'obtenir une recommandation.

Sur le plan pedagogique, le projet est interessant car il reste demonstrable sans dependre de capteurs reels. La simulation permet de maitriser le scenario et de tester la chaine complete.

## 3. Perspectives d'amelioration

Plusieurs perspectives peuvent etre envisagees pour ameliorer le systeme.

La premiere perspective consiste a integrer des donnees reelles. Ces donnees pourraient provenir de capteurs, d'API de mobilite, de fichiers historiques ou de systemes de transport publics.

La deuxieme perspective concerne la prediction. En exploitant l'historique des donnees, il serait possible de developper un module de machine learning capable d'anticiper la congestion dans les prochaines minutes ou heures.

La troisieme perspective porte sur les alertes automatiques. Le systeme pourrait envoyer une notification lorsqu'un corridor depasse un seuil critique de congestion.

D'autres ameliorations sont egalement possibles, comme l'ajout de nouveaux corridors, l'extension a d'autres villes marocaines, la securisation de l'application par authentification, le deploiement cloud ou la creation d'une interface mobile.

En conclusion, Mourchid constitue une base solide pour un systeme intelligent de supervision du trafic. Il demontre la faisabilite d'une solution modulaire et evolutive capable d'aider a la comprehension et a la gestion de la mobilite urbaine.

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
10. Concepts des systemes intelligents de transport : sources de cours et ressources academiques sur les ITS.

---

# ANNEXES

## Annexe A : Guide d'installation

1. Installer Python et PostgreSQL.
2. Creer une base de donnees nommee `traffic_db`.
3. Creer et activer l'environnement virtuel :

```text
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

4. Installer les dependances :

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

## Annexe B : Captures d'ecran du dashboard

Inserer ici les captures suivantes :

- capture de la page principale du dashboard ;
- capture des KPI ;
- capture de la carte des corridors ;
- capture des graphiques ;
- capture de l'assistant trafic ;
- capture de l'export CSV ou PDF.

## Annexe C : Schema de la base de donnees

Inserer ici le schema complet de la base avec les tables :

- `traffic_events` ;
- `traffic_vehicle_latest` ;
- `traffic_minute_rollups`.

Rappeler les champs principaux :

```text
traffic_events(id, vehicle_id, timestamp, city, corridor_id, lat, lon, speed_kmh)
traffic_vehicle_latest(vehicle_id, city, timestamp, corridor_id, lat, lon, speed_kmh)
traffic_minute_rollups(city, corridor_id, minute, event_count, speed_sum, latest_timestamp)
```

## Annexe D : Resultats des tests

Commande executee :

```text
.\.venv\Scripts\python.exe -m pytest
```

Resultat :

```text
collected 10 items
10 passed
```

Ce resultat confirme que les tests unitaires du projet sont passes avec succes.
