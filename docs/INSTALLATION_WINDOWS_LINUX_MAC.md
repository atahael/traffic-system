# Installer et lancer le projet — Windows 10, Linux, macOS

Guide pour **débutants** : on explique les termes au fur et à mesure. Si une étape échoue, va en **section 5 (dépannage)** ou note le **message d’erreur exact** (copier-coller).

---

## Ce dont tu as besoin (sur les trois systèmes)

1. **Un ordinateur** avec accès administrateur (pour installer des logiciels), ou au moins le droit d’installer Python et PostgreSQL.
2. **Une connexion Internet** (au moins pour télécharger Python, PostgreSQL et les bibliothèques Python la première fois).
3. **Un peu de patience** : la première installation prend souvent 20 à 60 minutes si tout est nouveau pour toi.

### Vocabulaire rapide

| Mot | Signification |
|-----|----------------|
| **Terminal** | Fenêtre où tu tapes des commandes texte (invite de commandes, PowerShell, bash…). |
| **Répertoire / dossier** | Emplacement des fichiers sur le disque (ex. `C:\Users\Toi\traffic` ou `/home/toi/traffic`). |
| **Python** | Langage de programmation ; ici on utilise **Python 3** (version 3.10 ou plus récente recommandée). |
| **PostgreSQL** | Logiciel de base de données ; il doit **tourner** pour que le projet fonctionne. |
| **Environnement virtuel (`.venv`)** | Un dossier qui contient **une copie propre** de Python + les paquets du projet, sans mélanger avec le reste du système. |

---

## 0. Avant toute chose : récupère le projet sur ton disque

Tu dois avoir le dossier du projet (par ex. `traffic`) avec dedans `traffic_system`, `requirements.txt`, etc.

- Si tu l’as en **ZIP** : extrais-le dans un endroit simple, par ex. `Documents\traffic` (Windows) ou `~/traffic` (Linux/macOS).

Les exemples ci-dessous supposent que le dossier s’appelle **`traffic`** et contient `requirements.txt`.

---

## 1. Windows 10

### 1.1 Installer Python 3

1. Va sur le site officiel : [https://www.python.org/downloads/windows/](https://www.python.org/downloads/windows/)
2. Télécharge une version **3.10 ou plus** (ex. 3.12).
3. Lance l’installateur.
4. **Très important** : coche la case **« Add python.exe to PATH »** (Ajouter Python au PATH), puis clique sur *Install Now*.

Ferme et rouvre le **Terminal** après l’installation.

Vérifie dans **PowerShell** ou **Invite de commandes** :

```text
python --version
```

ou, si `python` ne marche pas :

```text
py --version
```

Tu dois voir une ligne du type `Python 3.12.x`.

### 1.2 Installer PostgreSQL

1. Va sur [https://www.postgresql.org/download/windows/](https://www.postgresql.org/download/windows/) (installateur EnterpriseDB ou équivalent).
2. Pendant l’installation, **note** :
   - le **mot de passe** du super-utilisateur `postgres` ;
   - le **port** (souvent `5432`, parfois `5433` si une autre version est déjà installée).
3. À la fin, assure-toi que le service PostgreSQL est **démarré** (l’installateur le fait en général).

### 1.3 Installer « pgAdmin »

L’installateur propose souvent **pgAdmin 4** : accepte-le. Tu pourras créer la base `traffic_db` avec une interface graphique (voir section 4).

### 1.4 Ouvrir un terminal dans le dossier du projet

1. Ouvre l’Explorateur de fichiers et va dans ton dossier `traffic`.
2. Dans la barre d’adresse, tape `powershell` puis Entrée **ou** clic droit → « Ouvrir dans le Terminal ».

### 1.5 Créer l’environnement virtuel et installer les paquets

Dans PowerShell :

```powershell
cd "C:\chemin\vers\traffic"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt
```

Si `Activate.ps1` est refusé (politique d’exécution), tu peux essayer une fois :

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

Puis réessaie `.\.venv\Scripts\Activate.ps1`.

**Si `pip install` échoue avec une erreur SSL**, essaie :

```powershell
pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org -r requirements.txt
```

### 1.6 (Recommandé) Installer le projet en mode éditable

Toujours avec le `(.venv)` actif :

```powershell
pip install -e .
```

### 1.7 Créer la base de données `traffic_db`

**Option A — avec pgAdmin** : voir **section 4** (identique sur tous les OS).

**Option B — en ligne de commande** (si `createdb` est dans le PATH) :

```powershell
createdb -h localhost -p 5432 -U postgres traffic_db
```

(Remplace `5432` par ton port si différent.)

### 1.8 Définir la connexion et lancer le projet

Dans **chaque** nouveau terminal où tu travailles sur le projet :

```powershell
cd "C:\chemin\vers\traffic"
.\.venv\Scripts\Activate.ps1
$env:DATABASE_URL = "postgresql://postgres:TON_MOT_DE_PASSE@localhost:5432/traffic_db"
```

(Remplace `TON_MOT_DE_PASSE` et le port.)

Puis **une fois** :

```powershell
traffic-bootstrap
traffic-doctor --check-db
```

Ensuite **deux terminaux** :

- **Terminal 1** (simulateur, laisse tourner) :

```powershell
traffic-simulate
```

- **Terminal 2** (dashboard) :

```powershell
streamlit run traffic_system\dashboard\app.py
```

Le navigateur s’ouvre souvent tout seul sur une adresse du type `http://localhost:8501`.

---

## 2. Linux (Ubuntu / Debian et dérivés en exemple)

Les autres distributions (Fedora, Arch…) ont des noms de paquets légèrement différents ; l’idée reste la même : installer **Python 3**, **pip**, **PostgreSQL** et les **en-têtes** si besoin.

### 2.1 Installer Python et outils

Exemple Ubuntu / Debian :

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip
```

Vérifie :

```bash
python3 --version
```

### 2.2 Installer PostgreSQL

Exemple Ubuntu :

```bash
sudo apt install -y postgresql postgresql-contrib
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

Le super-utilisateur Linux est souvent `postgres`. Pour définir un mot de passe (exemple) :

```bash
sudo -u postgres psql -c "ALTER USER postgres PASSWORD 'root';"
```

*(Adapte le mot de passe ; `root` n’est qu’un exemple du projet.)*

### 2.3 Créer la base `traffic_db`

```bash
sudo -u postgres createdb traffic_db
```

### 2.4 Aller dans le projet, venv, pip

```bash
cd /chemin/vers/traffic
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
pip install -e .
```

### 2.5 Connexion et lancement

```bash
export DATABASE_URL="postgresql://postgres:root@localhost:5432/traffic_db"
traffic-bootstrap
traffic-doctor --check-db
```

Puis deux terminaux (ou `tmux` / onglets) :

```bash
# Terminal 1
source .venv/bin/activate
export DATABASE_URL="postgresql://postgres:root@localhost:5432/traffic_db"
traffic-simulate
```

```bash
# Terminal 2
source .venv/bin/activate
export DATABASE_URL="postgresql://postgres:root@localhost:5432/traffic_db"
streamlit run traffic_system/dashboard/app.py
```

---

## 3. macOS (Intel ou Apple Silicon)

### 3.1 Installer Python 3

- Soit depuis [python.org](https://www.python.org/downloads/macos/) (installateur graphique),
- Soit avec **Homebrew** : `brew install python@3.12` (exemple).

Vérifie :

```bash
python3 --version
```

### 3.2 Installer PostgreSQL

- **Installateur officiel** (comme sur Windows) : note port et mot de passe.
- **Ou Homebrew** : `brew install postgresql@14` puis `brew services start postgresql@14` (la version peut varier).

Vérifie que le serveur écoute :

```bash
pg_isready -h localhost -p 5432
```

(Change le port si besoin, ex. `5433`.)

### 3.3 Créer la base, venv, lancer

```bash
cd /chemin/vers/traffic
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
```

Création de la base (selon ton installation) :

```bash
createdb -h localhost -p 5432 -U postgres traffic_db
```

Puis :

```bash
export DATABASE_URL="postgresql://postgres:TON_MOT_DE_PASSE@localhost:5432/traffic_db"
traffic-bootstrap
traffic-doctor --check-db
traffic-simulate                                # terminal 1
streamlit run traffic_system/dashboard/app.py    # terminal 2
```

---

## 4. Créer la base `traffic_db` avec pgAdmin (tous OS)

1. Ouvre **pgAdmin 4**.
2. Connecte-toi au serveur (mot de passe maître / serveur).
3. Clic droit sur **Databases** → **Create** → **Database**.
4. Nom : `traffic_db` → **Save**.
5. Note **Host** et **Port** dans les propriétés du serveur pour construire `DATABASE_URL` :

```text
postgresql://postgres:MOT_DE_PASSE@HOST:PORT/traffic_db
```

Exemple :

```text
postgresql://postgres:MOT_DE_PASSE@localhost:5432/traffic_db
```

---

## 5. Dépannage (messages fréquents)

| Message / symptôme | Piste |
|--------------------|--------|
| `password authentication failed` | Mauvais mot de passe ou mauvais utilisateur dans `DATABASE_URL`. Vérifie dans pgAdmin. |
| `could not connect to server` / `Connection refused` | PostgreSQL n’est pas démarré, ou mauvais **port** (5432 vs 5433). |
| `No module named 'traffic_system'` | Lance Streamlit depuis la **racine** du projet, active le venv, et exécute `pip install -e .` (voir README). |
| `pip` erreur SSL (`SSLCertVerificationError`) | Utilise l’option `--trusted-host pypi.org --trusted-host files.pythonhosted.org` avec `pip install`. |
| Le dashboard est vide | Lance le **simulateur** en parallèle et attends quelques secondes. |

---

## 6. Où lire la suite ?

- **Lire le trafic et les calculs** : [LECTURE_DU_TRAFIC_ET_CALCULS.md](LECTURE_DU_TRAFIC_ET_CALCULS.md)  
- **Structure des fichiers** : [STRUCTURE_DU_PROJET.md](STRUCTURE_DU_PROJET.md)  
- **Résumé court** : [README.md](../README.md)

---

*Document pour le projet « surveillance du trafic — Rabat (démonstration) ».*
