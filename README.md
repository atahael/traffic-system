# Observatoire du trafic - Rabat

**Application hébergée :** [la démo Vercel](https://traffic-system-three.vercel.app)
exécute le tableau de bord Streamlit dans un conteneur. Sans `DATABASE_URL`, elle
utilise une base PostgreSQL temporaire. L’historique simulé couvre les 10 dernières
minutes et disparaît au redémarrage de l’instance. Le `Dockerfile` à la racine
permet à Vercel de reconstruire l’application à partir de la branche `main`.

Plateforme Python de supervision du trafic urbain pour une démonstration institutionnelle autour du **Ministère du Transport et de la Logistique**.

Le projet simule un flux de véhicules sur plusieurs corridors de Rabat, stocke les événements dans PostgreSQL, calcule des indicateurs de congestion, puis affiche un tableau de bord Streamlit avec carte, graphiques, recommandations opérationnelles et aide à la navigation.

## Ce que le projet montre

- Suivi quasi temps réel de corridors urbains.
- Flotte simulée configurable, par défaut `400` véhicules.
- Vitesse moyenne, flux observé, véhicules actifs et indice de congestion.
- Priorisation automatique du corridor le plus sensible.
- Assistant trafic local pour expliquer les KPI et recommander une décision.
- Navigation Waze d'abord, puis affichage du flux correspondant sur la carte interne.

## Architecture

```text
traffic_system/
  config/        variables d'environnement et paramètres
  database/      connexion SQLAlchemy, schéma, bootstrap, reset
  simulator/     corridors de Rabat et génération des événements
  processing/    métriques, congestion, itinéraires, conseil opérationnel
  dashboard/     chargement des vues et application Streamlit
  tools/         commandes de diagnostic
docs/            guides d'installation, calculs, soutenance
tests/           tests unitaires du coeur métier
```

Chaîne de données :

```text
simulateur -> PostgreSQL traffic_events -> processing/metrics.py -> dashboard/data.py -> dashboard/app.py
```

## Installation rapide

1. Créer et activer l'environnement virtuel :

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Installer les dépendances :

```powershell
pip install -r requirements.txt
pip install -e .
```

3. Préparer la configuration :

```powershell
Copy-Item .env.example .env
```

Puis adapte `DATABASE_URL` dans `.env`.

4. Créer la base PostgreSQL `traffic_db`, puis lancer :

```powershell
traffic-bootstrap
traffic-doctor --check-db
```

## Lancement

Dans un premier terminal :

```powershell
traffic-simulate
```

Dans un deuxième terminal :

```powershell
streamlit run traffic_system/dashboard/app.py
```

Pour repartir d'une table vide avant une nouvelle démonstration :

```powershell
traffic-reset --yes
```

## Configuration principale

| Variable | Défaut | Rôle |
|---|---:|---|
| `DATABASE_URL` | `postgresql://postgres:postgres@localhost:5432/traffic_db` | Connexion PostgreSQL |
| `CITY` | `Rabat` | Ville filtrée dans les requêtes |
| `SIM_VEHICLE_COUNT` | `10000` | Nombre de véhicules simulés |
| `SIM_EVENTS_PER_SECOND` | `10000` | Débit cible d'événements |
| `SIM_BATCH_SIZE` | `2000` | Taille des lots SQL |
| `SIM_RANDOM_SEED` | `2026` | Reproductibilité du scénario |
| `SIM_TIMEZONE` | `Africa/Casablanca` | Heure locale du scénario |
| `SIM_TICK_MS` | `100` | Intervalle de génération en lots |
| `DASH_REFRESH_MS` | `3000` | Rafraîchissement dashboard |
| `LIVE_WINDOW_MINUTES` | `5` | Fenêtre des KPI live |

## Documentation

| Document | Contenu |
|---|---|
| [docs/LECTURE_DU_TRAFIC_ET_CALCULS.md](docs/LECTURE_DU_TRAFIC_ET_CALCULS.md) | Glossaire, simulateur, formules KPI |
| [docs/STRUCTURE_DU_PROJET.md](docs/STRUCTURE_DU_PROJET.md) | Rôle de chaque fichier |
| [docs/INSTALLATION_WINDOWS_LINUX_MAC.md](docs/INSTALLATION_WINDOWS_LINUX_MAC.md) | Installation détaillée |
| [docs/PREPARATION_SOUTENANCE.md](docs/PREPARATION_SOUTENANCE.md) | Plan d'oral et FAQ jury |

## Vérification développeur

```powershell
traffic-doctor
pip install -e ".[dev]"
python -m pytest
```

Le projet reste volontairement pédagogique : il simule le trafic, il ne lit pas des capteurs réels de la ville. Le modèle est conçu pour être lisible, démontrable et extensible.
