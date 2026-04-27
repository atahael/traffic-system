# Lire le trafic dans le tableau de bord — vocabulaire et calculs

Ce document est écrit pour un **débutant** : aucun prérequis en informatique ou en transport n’est nécessaire. On explique d’abord **chaque mot / notion** que tu vois à l’écran, puis **comment les chiffres sont calculés** dans ce projet (simulation + base de données + affichage).

---

## 1. Rappel important : qu’est-ce que « le trafic » ici ?

Dans ce projet, le « trafic » est **simulé** par un programme Python : ce ne sont **pas** les données en temps réel des routes de Rabat sur Internet (pas Google Maps, pas les caméras de la ville).  
Tu lis donc le **comportement du modèle** : il est conçu pour **ressembler** à du trafic urbain (vitesses, heures de pointe, corridors), mais tout part du **simulateur**.

---

## 2. Glossaire — mots-clés du tableau de bord

### Général

| Terme | Explication simple |
|--------|---------------------|
| **Tableau de bord (dashboard)** | Page web interactive (Streamlit) qui affiche des chiffres et des graphiques à partir de la base de données. |
| **Simulateur** | Programme qui tourne en continu et **écrit** des lignes dans PostgreSQL (comme si des voies envoyaient des données GPS). |
| **Temps réel / quasi temps réel** | Les données sont mises à jour souvent (rafraîchissement automatique + requêtes SQL à chaque cycle). Ce n’est pas une chaîne TV ; c’est « aussi vite que le serveur et la base le permettent ». |
| **PostgreSQL** | Logiciel de **base de données relationnelle** : il stocke les événements dans des **tables** (comme un grand tableau Excel très structuré). |
| **Événement** | Un enregistrement ponctuel : « à cet instant, ce véhicule était là, à cette vitesse, sur ce corridor ». |

### Filtres (barre latérale)

| Terme | Explication simple |
|--------|---------------------|
| **Corridor** | Un **axe routier modélisé** dans le projet (ex. « Agdal → Hassan »). Ce n’est pas forcément une seule rue : c’est un **itinéraire représentatif** avec une ligne sur la carte et un identifiant technique (`corridor_id`). |
| **Tous les corridors** | On agrège les données de **tous** les axes en même temps (pas de filtre sur un seul corridor). |
| **Période** | Durée sur laquelle on regarde l’**historique** pour les graphiques (15 min, 1 h, 6 h, 24 h). Plus c’est long, plus on voit une **tendance** ; plus c’est court, plus c’est **réactif**. |
| **Fenêtre des indicateurs en direct (minutes)** | Pour les **gros chiffres en haut** (vitesse moyenne, congestion, etc.), on ne regarde que les **dernières X minutes** (ex. 5 minutes). C’est une « fenêtre glissante » : à chaque rafraîchissement, la fenêtre avance avec l’heure actuelle. |
| **Intervalle d’actualisation (ms)** | Toutes les combien de **millisecondes** la page recharge les données (ex. 3000 ms = 3 secondes). |

### Indicateurs en haut de page (métriques « live »)

| Terme | Explication simple |
|--------|---------------------|
| **Vitesse moyenne (km/h)** | Moyenne arithmétique des vitesses (`speed_kmh`) de **tous les événements** dans la fenêtre « en direct », pour la ville (et le corridor si tu en as choisi un). **Plus elle est basse**, en général, **plus le trafic est dense** (véhicules qui roulent moins vite). |
| **Congestion (FAIBLE / MOYEN / ÉLEVÉ)** | **Étiquette** dérivée d’un **indice** (voir section calculs). C’est une façon de dire « circule plutôt bien » vs « c’est chargé ». |
| **Indice de congestion (0 à 1)** | Un **nombre entre 0 et 1** : 0 = peu de congestion selon le modèle, 1 = beaucoup. Détail mathématique plus bas. |
| **Véhicules actifs** | Nombre de **véhicules distincts** (`vehicle_id` différents) qui ont au moins un événement dans la fenêtre « en direct ». Ce n’est pas le nombre de voitures sur toute la ville réelle : c’est le **nombre de véhicules simulés** « vus » dans la fenêtre. |
| **Événements / min** | Nombre total d’événements dans la fenêtre, **divisé** par le nombre de minutes de la fenêtre. Indique à quel point le simulateur « injecte » de données (et donc la granularité du signal). |

### Graphiques

| Terme | Explication simple |
|--------|---------------------|
| **Tendances vitesse et congestion** | Courbes dans le temps : une minute = un point (après agrégation SQL). |
| **Heure (UTC)** | Les horodatages sont stockés / affichés en **temps universel coordonné**. Si tu es au Maroc (UTC+1 en hiver, UTC+1 en été selon les années), tu peux **ajouter 1 h** mentalement pour l’heure locale approximative (sauf changement de fuseau). |
| **Vitesse moyenne (km/h)** (sur le graphique) | Pour **chaque minute**, moyenne des vitesses des événements tombés dans cette minute. |
| **Indice de congestion (0–1)** (sur le graphique) | Même formule que l’indice « live », mais **recalculée minute par minute** avec la vitesse moyenne de cette minute. |

### Carte

| Terme | Explication simple |
|--------|---------------------|
| **Lignes rouges** | Tracé des **corridors** sur la carte (géométrie issue d’OpenStreetMap / routage OSRM, figée dans le code). Ce sont les **axes modélisés**, pas des capteurs. |
| **Points bleus** | Derniers **événements** (positions simulées des véhicules). |
| **Mètres / pixels** | Sur la carte, l’épaisseur des lignes et la taille des points sont réglées pour rester **lisibles** quand tu zoomes (mélange d’unités géographiques et d’écran). |

### Tableau « échantillon brut »

| Terme | Explication simple |
|--------|---------------------|
| **horodatage** | Date et heure de l’événement (UTC). |
| **id_vehicule** | Identifiant du véhicule simulé (ex. `RABAT-00042`). |
| **id_corridor** | Code technique du corridor (ex. `RABAT_AGDAL_HASSAN`). |
| **latitude / longitude** | Position sur la Terre (degrés décimaux). |
| **vitesse_kmh** | Vitesse instantanée simulée (km/h). |

---

## 3. D’où viennent les données ? (chaîne complète)

1. **Simulateur** (`simulate.py`) : à intervalles réguliers, il crée un **événement** pour un véhicule choisi au hasard parmi une flotte fixe.
2. Il calcule une **position** sur la **polyline** du corridor (entre deux points successifs de la ligne, interpolation).
3. Il calcule une **vitesse** (voir section suivante).
4. Il envoie un **lot** d’événements dans PostgreSQL (table `traffic_events`).
5. **Tableau de bord** : lit PostgreSQL avec des **requêtes SQL**, parfois complétées par **Pandas** (tableaux, courbes).

---

## 4. Comment la vitesse est simulée (côté simulateur)

### 4.1 Heure locale du scénario

Le simulateur stocke toujours les événements en **UTC**, mais il calcule l’heure locale du scénario avec la variable `SIM_TIMEZONE` (`Africa/Casablanca` par défaut).

Si la base de fuseaux horaires n’est pas disponible sur la machine, le code revient à un repli simple :

\[
\text{heure\_locale} = (\text{heure UTC} + 1) \bmod 24
\]

Ce choix garde un rythme jour/nuit cohérent, même sur une installation Windows minimale.

### 4.2 Pression de trafic par corridor

Chaque corridor a un scénario propre dans `simulate.py` :

- un **poids de demande** : plus il est haut, plus les véhicules choisissent souvent ce corridor ;
- une **pression de base** : ralentissement normal de l’axe ;
- une pression **matin** et **soir** : heures de pointe ;
- une zone de **bottleneck** : portion du corridor où les ralentissements sont plus probables.

La pression finale est bornée entre `-0.18` et `0.72`. Une pression haute réduit la vitesse ; une pression négative permet une circulation plus libre la nuit.

### 4.3 Formule de vitesse cible

Chaque corridor a une vitesse libre `free_flow_speed_kmh`. Pour un véhicule donné, la vitesse cible est :

\[
\text{vitesse\_cible} =
\text{free\_flow} \times (1 - \text{pression}) \times \text{facteur\_vehicule}
\]

Le `facteur_vehicule` varie légèrement selon le véhicule pour éviter que toute la flotte ait exactement le même comportement.

### 4.4 Bruit faible et lissage

Le simulateur ajoute un petit bruit gaussien autour de la vitesse cible. Ensuite, il lisse la vitesse :

\[
\text{vitesse} =
0.68 \times \text{ancienne\_vitesse}
+ 0.32 \times \text{vitesse\_cible}
\]

Cela évite les sauts irréalistes d’une seconde à l’autre.

### 4.5 Stop-and-go contrôlé

Dans les zones de bottleneck, certains véhicules subissent ponctuellement une baisse de vitesse. Ce n’est pas un pur hasard : la condition dépend du nombre d’événements du véhicule et de la minute courante. Le résultat est reproductible avec `SIM_RANDOM_SEED`.

### 4.6 Limites min / max

La vitesse est bornée entre `4 km/h` et environ `115 %` de la vitesse libre du corridor, avec un minimum de plafond à `22 km/h`. Cela évite les valeurs absurdes.

### 4.7 Avancement et changement de corridor

Le véhicule avance le long de la polyline selon sa vitesse et le temps écoulé. Quand il atteint la fin d’un corridor, il rebondit dans l’autre sens. Dans une partie des cas, il choisit un nouveau corridor, comme une nouvelle mission.

---

## 5. Comment les indicateurs du tableau de bord sont calculés

### 5.1 Fenêtre temporelle « en direct »

On note :

- \(T\) = maintenant (UTC),
- \(W\) = nombre de minutes choisi dans la barre latérale (ex. 5),
- fenêtre = tous les événements avec `timestamp` \(\geq T - W\) minutes.

Filtres SQL supplémentaires :

- `city` = ville (par défaut `Rabat`),
- si un corridor est choisi : `corridor_id` = cet identifiant.

### 5.2 Vitesse moyenne (SQL)

\[
\bar{v} = \text{AVG}(\texttt{speed\_kmh})
\]

sur la fenêtre. Si aucune ligne : on affiche 0.

### 5.3 Véhicules actifs (SQL)

\[
\text{COUNT(DISTINCT vehicle\_id)}
\]

### 5.4 Nombre d’événements (SQL)

\[
N = \text{COUNT(*)}
\]

### 5.5 Événements par minute

\[
\text{événements/min} = \frac{N}{\max(1, W)}
\]

(le `max(1, …)` évite une division par zéro si \(W\) était 0, ce qui n’arrive pas avec le curseur actuel).

### 5.6 Vitesse libre utilisée pour la congestion

- Si tu as sélectionné **un** corridor : on utilise la **`free_flow_speed_kmh`** de ce corridor (définie dans `rabat_corridors.py`).
- Si tu as choisi **Tous les corridors** : on utilise la **moyenne** des vitesses libres des quatre corridors (référence « globale »).

### 5.7 Indice de congestion (formule du code)

Soit \(v\) la vitesse moyenne observée (\(\bar{v}\)) et \(v_{\text{libre}}\) la vitesse libre choisie comme ci-dessus.

\[
\text{IC} = \max\left(0,\ \min\left(1,\ 1 - \frac{v}{v_{\text{libre}}}\right)\right)
\]

**Lecture intuitive :**

- Si \(v = v_{\text{libre}}\) → IC = 0 (pas de ralentissement par rapport à la référence).
- Si \(v\) est **petit** par rapport à \(v_{\text{libre}}\) → IC se rapproche de **1** (forte baisse de vitesse moyenne = **plus de congestion** selon ce modèle simple).

**Limites du modèle :** ce n’est **pas** un modèle physique de débit (pas de « voitures par kilomètre » mesurées) ; c’est un **proxy** basé sur la vitesse moyenne.

### 5.8 Niveau texte (FAIBLE / MOYEN / ÉLEVÉ)

À partir de l’indice IC :

| Condition | Libellé |
|-----------|---------|
| IC \< 0,25 | **FAIBLE** |
| 0,25 ≤ IC \< 0,5 | **MOYEN** |
| IC ≥ 0,5 | **ÉLEVÉ** |

### 5.9 Graphiques « par minute » (SQL + Pandas)

1. SQL : pour chaque minute (`date_trunc('minute', timestamp)`), on calcule la **moyenne** des vitesses, le **nombre** d’événements, le **nombre** de véhicules distincts.
2. Pandas : pour chaque ligne du tableau ainsi obtenu, on recalcule **IC** et le **libellé** avec les **mêmes formules** que ci-dessus.

---

## 6. Glossaire technique (pour aller plus loin)

| Terme | Rôle dans ce projet |
|--------|----------------------|
| **SQL** | Langage de requêtes pour lire / agréger les données dans PostgreSQL. |
| **Pandas** | Bibliothèque Python pour manipuler des tableaux (DataFrame), ici surtout pour les courbes après la requête SQL. |
| **Streamlit** | Framework pour construire le tableau de bord web en Python. |
| **Altair** | Bibliothèque de graphiques utilisée avec Streamlit pour les courbes. |
| **Pydeck / Deck.gl** | Affichage de la carte avec couches (lignes, points). |
| **SQLAlchemy** | Bibliothèque Python pour se connecter à PostgreSQL et exécuter du SQL de façon structurée. |
| **psycopg2** | Pilote PostgreSQL utilisé sous le capot par SQLAlchemy ici. |
| **UTC** | Référence temporelle universelle ; utile pour stocker des données sans ambiguïté de fuseau. |

---

## 7. Ce que ce modèle ne fait pas (honnêteté pédagogique)

- Il ne mesure **pas** la densité réelle sur le terrain.
- Il ne distingue **pas** motos / bus / camions.
- Il ne modélise **pas** les feux tricolores ni les accidents réels.
- L’indice de congestion est **volontairement simple** pour rester lisible dans un projet d’apprentissage.

Si tu veux aller plus loin plus tard : débit (véhicules/heure), occupation, modèles de file d’attente, ou données **réelles** via API, ce seront des **extensions** du même squelette (simulateur → base → dashboard).

---

*Document généré pour le projet « surveillance du trafic — Rabat (démonstration) ».*
