# CND API Client (Python)

Client Python typé pour l'API REST du CND (**Confédération Nationale de Danse**), accompagné de `mp3-reg.py`, un script qui télécharge et étiquette les fichiers MP3 des passages d'un concours.

- API : [https://inscriptions-lr-1.cnd.info/api/swagger](https://inscriptions-lr-1.cnd.info/api/swagger) (spécification locale : [`swagger.json`](swagger.json))
- Python 3.8 ou supérieur

Le projet contient deux parties indépendantes :

| Partie | Rôle |
|---|---|
| [`cnd_client/`](cnd_client) | Bibliothèque + CLI (`cnd-client`) pour interroger l'API |
| [`mp3-reg.py`](mp3-reg.py) | Script de téléchargement et d'étiquetage (ID3) des MP3 listés dans un CSV |

---

## Installation

```bash
pip install -r requirements.txt
```

*(Optionnel)* installer le package en mode éditable pour disposer de la commande `cnd-client` :

```bash
pip install -e .
```

Dépendances : `requests`, `pydantic` (v2), `python-dotenv`, `mutagen` (tags MP3), `pytest` (tests).

---

## Configuration

Copiez le fichier d'exemple puis renseignez vos identifiants :

```bash
cp .env.example .env
```

| Clé | Obligatoire | Description | Défaut |
|---|---|---|---|
| `CND_BASE_URL` | oui | URL de l'API | `https://inscriptions-lr-1.cnd.info/api/v6` |
| `CND_USERNAME` | oui | Identifiant | |
| `CND_PASSWORD` | oui | Mot de passe | |
| `CND_TIMEOUT` | non | Délai maximal des requêtes (secondes) | `30.0` |
| `CND_VERIFY_SSL` | non | Vérification du certificat SSL | `true` |
| `CND_TOKEN` | non | Jeton JWT déjà obtenu | |
| `CND_CSV_FILENAME` | non | Fichier CSV lu par `mp3-reg.py` (dans `input/`) | `passagesMp3.csv` |

> **Attention** : `.env` ne remplace pas une variable déjà définie dans votre terminal. Une variable `CND_PASSWORD` restée dans la session l'emporte sur le fichier `.env`.

---

## mp3-reg.py : télécharger et étiqueter les MP3

Le script lit un fichier CSV listant les passages, télécharge le MP3 de chacun depuis l'API, puis réécrit ses tags ID3.

### Utilisation

```bash
python mp3-reg.py                                  # lit input/passagesMp3.csv (ou CND_CSV_FILENAME)
python mp3-reg.py --file=autre.csv                 # un nom simple est cherché dans input/
python mp3-reg.py --file=C:\donnees\autre.csv      # ou un chemin complet
python mp3-reg.py --help
```

Le fichier d'entrée est choisi dans cet ordre : option `--file`, puis clé `CND_CSV_FILENAME` du `.env`, puis `passagesMp3.csv`.

### Format du CSV d'entrée

Séparateur point-virgule, en-tête obligatoire en ligne 1 :

```csv
ID;PASSAGE;RANG
DUO6;0072;1
GRP28;0073;1
IND291;0275;1
```

- `ID` : `GRP<n>` (groupe), `DUO<n>` (duo) ou `IND<n>` (individuel)
- `PASSAGE` : numéro de passage sur 4 chiffres (zéros de tête conservés)
- `RANG` : entier

Le fichier est **entièrement validé avant toute connexion**. Un fichier absent, vide, mal encodé (UTF-8 attendu) ou mal formaté est signalé par un message explicatif avec le numéro de ligne concerné.

### Déroulement

1. Authentification (`POST /login`), le jeton JWT est extrait de la réponse.
2. Pour chaque ligne, selon le préfixe de l'ID, appel de `GET /groups/<n>`, `GET /duets/<n>` ou `GET /individuals/<n>`, puis lecture de `fichier_id` dans le JSON.
3. Téléchargement du fichier avec cet identifiant, enregistré dans `output/<PASSAGE>.<RANG>_<ID>.mp3` (ex. `output/0298.1_GRP42.mp3`).
4. Réécriture des tags ID3 avec `mutagen` :
   - l'en-tête ID3 est créé s'il n'existe pas ;
   - **tous** les tags existants sont supprimés ;
   - `title` = l'ID (ex. `GRP42`) ;
   - `tracknumber` = numéro de passage **sans zéros de tête** (`298`), car `0300` serait lu en octal (192) par certains lecteurs.
5. Résumé : lignes lues, fichiers téléchargés, fichiers non trouvés (liste `ID / rang`) et éventuelles erreurs de tags.

Un passage dont l'inscription n'a pas de `fichier_id` (aucun MP3 déposé) est compté comme « non trouvé ».

### Codes de sortie

| Code | Signification |
|---|---|
| 0 | Traitement terminé (même si certains fichiers sont non trouvés) |
| 2 | Fichier CSV absent ou mal formaté |
| 3 | Échec de connexion ou d'authentification (identifiants refusés, serveur injoignable, URL incorrecte, variable manquante) |

---

## Bibliothèque `cnd_client`

### Démarrage rapide

```python
from cnd_client import CNDClient

# Charge automatiquement CND_BASE_URL, CND_USERNAME et CND_PASSWORD depuis .env
with CNDClient() as client:
    client.login()
    print(f"Jeton JWT : {client.token[:20]}...")

    dashboard = client.get_dashboard()
    print(f"Candidats : {dashboard.nb_candidates} / Écoles : {dashboard.nb_schools}")
```

Identifiants explicites :

```python
client = CNDClient(
    base_url="https://inscriptions-lr-1.cnd.info/api/v6",
    username="mon_compte",
    password="mon_mot_de_passe",
)
```

### Endpoints couverts

| Domaine | Méthodes de `CNDClient` |
|---|---|
| Authentification | `login()`, `refresh()` |
| Tableau de bord | `get_dashboard()`, `get_followup_tool_version()`, `get_contacts()` |
| Paramètres | `get_params()`, `get_param(type)` |
| Écoles | `get_schools()`, `get_school(id)` |
| Professeurs | `get_teachers()`, `get_teacher(id)`, `update_teacher()`, `delete_teacher(id)` |
| Élèves | `get_students()`, `get_student(id)`, `update_student()`, `delete_student(id)` |
| Passages | `get_entries()`, `get_entry_by_nature()` |
| Individuels | `get_individuals()`, `get_individual(id)`, `update_individual()`, `delete_individual(id)` |
| Duos | `get_duets()`, `get_duet(id)`, `update_duet()`, `delete_duet(id)` |
| Groupes | `get_groups()`, `get_group(id)`, `update_group()`, `delete_group(id)` |
| Fichiers | `get_files(opt)`, `get_file(id)`, `download_file(id, destination)`, `delete_file(id, type)` |

Les réponses sont validées par des modèles Pydantic v2 ([`cnd_client/models.py`](cnd_client/models.py)). Ces modèles acceptent les champs supplémentaires renvoyés par l'API.

### Exemple : passages

```python
from cnd_client import CNDClient

with CNDClient() as client:
    client.login()
    for duet in client.get_duets():
        print(f"Duo : {duet.title} - style : {duet.style_name}")
    solos = client.get_individuals()
    groups = client.get_groups()
```

### Gestion des erreurs

Toutes les exceptions héritent de `CNDError` ([`cnd_client/exceptions.py`](cnd_client/exceptions.py)) :

| Exception | Cause |
|---|---|
| `CNDAuthenticationError` | HTTP 401 / 403 |
| `CNDNotFoundError` | HTTP 404 |
| `CNDAPIError` | autre erreur renvoyée par l'API |
| `CNDValidationError` | paramètres invalides |
| `CNDConnectionError` | échec réseau |

```python
from cnd_client import CNDClient, CNDAuthenticationError, CNDError

try:
    with CNDClient() as client:
        client.login()
except CNDAuthenticationError as exc:
    print(f"Identifiants refusés : {exc}")
except CNDError as exc:
    print(f"Erreur API : {exc}")
```

---

## Ligne de commande `cnd-client`

```bash
python -m cnd_client.cli ping                                   # vérifier l'accès à l'API
python -m cnd_client.cli -u <identifiant> -p <mot_de_passe> login
python -m cnd_client.cli dashboard
python -m cnd_client.cli schools
python -m cnd_client.cli teachers
python -m cnd_client.cli students --start-date 2026-01-01
python -m cnd_client.cli entries --type duets                   # all | individuals | duets | groups
python -m cnd_client.cli params
python -m cnd_client.cli download 123 -o ./fichier.mp3
```

Options globales : `--base-url`, `-u/--username`, `-p/--password`, `-t/--token`. Sans option, les valeurs viennent du `.env`.

---

## Particularités constatées sur l'API réelle

Le comportement du serveur diffère du `swagger.json` sur plusieurs points (vérifié sur `inscriptions-lr-1.cnd.info`) :

- **En-tête du jeton** : après `login()`, certains endpoints comme `/files` répondent `401 Access Token is missing` avec les en-têtes envoyés par `CNDClient`. Le serveur accepte `access-token` (avec trait d'union). `mp3-reg.py` l'ajoute lui-même : `client.session.headers["access-token"] = client.token`.
- **URL de téléchargement** : `/Download/{id}` (majuscule, comme dans le swagger) renvoie 404 ; l'URL qui fonctionne est `/download/{id}` en minuscules. `CNDClient.download_file()` et la commande CLI `download` appellent encore la forme du swagger. `mp3-reg.py` appelle directement l'URL en minuscules.
- **Identifiant de fichier** : `/download` attend le `fichier_id` numérique de l'inscription, pas l'ID du CSV (`DUO6`, `GRP28`...).
- **Mauvaise URL de base** : une `CND_BASE_URL` incorrecte peut renvoyer un HTTP 200 avec une page HTML, sans jeton.
- **Encodage** : certains champs des réponses contiennent des accents mal encodés.

---

## Structure du projet

```
cnd/
├── cnd_client/               # Package Python
│   ├── __init__.py           # Exports publics
│   ├── client.py             # CNDClient et ses endpoints
│   ├── config.py             # Configuration (.env)
│   ├── exceptions.py         # Hiérarchie d'exceptions
│   ├── models.py             # Modèles Pydantic
│   └── cli.py                # Interface en ligne de commande
├── examples/                 # Scripts d'exemple
│   ├── test_login.py         # Test de connexion
│   ├── quickstart.py         # Démarrage rapide
│   └── export_data.py        # Export JSON / CSV des élèves
├── input/                    # Fichiers CSV lus par mp3-reg.py
│   ├── passagesMp3.csv       # Fichier par défaut (ID;PASSAGE;RANG)
│   └── passagesImposesMp3.csv# Autre format (PASSAGE_DEBUT;PASSAGE_FIN;PISTE), non géré par mp3-reg.py
├── output/                   # MP3 téléchargés (créé par mp3-reg.py)
├── tests/                    # Tests unitaires
│   ├── test_client.py
│   └── test_models.py
├── mp3-reg.py                # Téléchargement et étiquetage des MP3
├── .env.example              # Exemple de configuration
├── pyproject.toml            # Configuration du package
├── requirements.txt          # Dépendances
├── swagger.json              # Spécification OpenAPI de référence
├── AGENTS.md                 # Consignes pour les assistants de code
└── README.md
```

---

## Tests

```bash
python -m pytest -q                                          # tous les tests
python -m pytest tests/test_client.py::test_login_success -q # un seul test
```

Les tests simulent les appels HTTP : aucun accès réseau n'est nécessaire. Aucun linter ni formateur n'est configuré.
