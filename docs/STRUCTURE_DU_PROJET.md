# Structure du projet

Ce document sert de carte rapide du projet : quoi lire, dans quel ordre, et quel fichier fait quoi.

## 1. Vue d'ensemble

```text
traffic_system/
  config/        configuration et variables d'environnement
  database/      PostgreSQL, schema SQLAlchemy, bootstrap, reset
  simulator/     corridors de Rabat et generation des evenements
  processing/    calculs KPI, itinéraires, congestion, assistant de decision
  dashboard/     interface Streamlit et service de chargement dashboard
  tools/         commandes de diagnostic
docs/            documentation projet
tests/           tests unitaires
```

Flux mental :

```text
simulate.py -> traffic_events -> metrics.py -> dashboard/data.py -> dashboard/app.py
```

## 2. Racine du projet

| Fichier | Rôle |
|---|---|
| [README.md](../README.md) | Point d'entrée : installation, lancement, configuration. |
| [requirements.txt](../requirements.txt) | Dépendances pour `pip install -r requirements.txt`. |
| [pyproject.toml](../pyproject.toml) | Métadonnées, dépendances installables, commandes CLI. |
| [.env.example](../.env.example) | Modèle de configuration locale. |
| [.gitignore](../.gitignore) | Exclut `.venv`, logs, caches, `.env`, fichiers générés. |

## 3. Configuration

| Fichier | Rôle |
|---|---|
| [traffic_system/config/settings.py](../traffic_system/config/settings.py) | Lit `.env` et l'environnement, valide les nombres, construit `Settings`. |

Variables importantes : `DATABASE_URL`, `CITY`, `SIM_VEHICLE_COUNT`, `SIM_EVENTS_PER_SECOND`, `SIM_TIMEZONE`, `DASH_REFRESH_MS`, `LIVE_WINDOW_MINUTES`.

## 4. Base de données

| Fichier | Rôle |
|---|---|
| [database/db.py](../traffic_system/database/db.py) | Crée un moteur SQLAlchemy réutilisable. |
| [database/schema.py](../traffic_system/database/schema.py) | Définit `traffic_events`, `traffic_vehicle_latest`, `traffic_minute_rollups` et leurs index. |
| [database/ingestion.py](../traffic_system/database/ingestion.py) | Insertion haute performance en lots avec upsert des tables temps réel. |
| [database/bootstrap.py](../traffic_system/database/bootstrap.py) | Crée table et index : `traffic-bootstrap`. |
| [database/reset.py](../traffic_system/database/reset.py) | Vide les tables temps réel : `traffic-reset --yes`. |

`traffic_events` contient l'historique brut. `traffic_vehicle_latest` garde le dernier état de chaque véhicule pour la carte et les KPI live. `traffic_minute_rollups` garde les agrégats par minute pour les graphiques rapides.

## 5. Simulateur

| Fichier | Rôle |
|---|---|
| [simulator/rabat_corridors.py](../traffic_system/simulator/rabat_corridors.py) | Liste les corridors, polylines et vitesses libres. |
| [simulator/simulate.py](../traffic_system/simulator/simulate.py) | Génère positions/vitesses et insère les événements en lots. |

Le scénario tient compte de la demande par corridor, des heures de pointe, de zones de ralentissement, d'un bruit faible et d'un lissage de vitesse.

## 6. Traitement

| Fichier | Rôle |
|---|---|
| [processing/metrics.py](../traffic_system/processing/metrics.py) | Requêtes SQL et KPI : vitesse, volume, congestion, points récents. |
| [processing/routes.py](../traffic_system/processing/routes.py) | Classe les itinéraires selon l'adéquation trajet + l'état live du trafic. |
| [processing/advisor.py](../traffic_system/processing/advisor.py) | Priorise les corridors et répond aux questions trafic. |

Indice de congestion :

```text
IC = max(0, min(1, 1 - vitesse_moyenne / vitesse_libre))
```

## 7. Dashboard

| Fichier | Rôle |
|---|---|
| [dashboard/data.py](../traffic_system/dashboard/data.py) | Charge les jeux de données nécessaires au dashboard avec fallback historique. |
| [dashboard/app.py](../traffic_system/dashboard/app.py) | Application Streamlit : sidebar, KPI, cartes, graphiques, assistant, Waze. |

Lancement :

```powershell
streamlit run traffic_system/dashboard/app.py
```

## 8. Outils

| Fichier | Rôle |
|---|---|
| [tools/doctor.py](../traffic_system/tools/doctor.py) | Diagnostic local : `traffic-doctor` ou `traffic-doctor --check-db`. |

## 9. Ordre conseillé pour lire le code

1. `settings.py` pour comprendre la configuration.
2. `schema.py` pour comprendre la donnée stockée.
3. `rabat_corridors.py` pour comprendre les axes.
4. `simulate.py` pour comprendre la génération.
5. `metrics.py` pour comprendre les KPI.
6. `advisor.py` pour comprendre la décision.
7. `dashboard/data.py` pour comprendre le chargement du dashboard.
8. `dashboard/app.py` pour comprendre l'affichage.
