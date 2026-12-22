"""Télécharge les MP3 listés dans input/<CND_CSV_FILENAME> (défaut passagesMp3.csv) vers output/.

1. Authentification (POST /login) avec CND_BASE_URL / CND_USERNAME / CND_PASSWORD (.env).
2. Pour chaque ligne du CSV, selon le préfixe de l'ID :
   GRP<n> -> GET /groups/<n>, DUO<n> -> GET /duets/<n>, IND<n> -> GET /individuals/<n>
   et lecture de `fichier_id` dans le JSON.
3. GET /download/{fichier_id} -> output/<numero>.<rang>_<ID>.mp3
4. Tags ID3 (mutagen) : en-tête créé s'il manque, tous les tags supprimés, puis
   title = ID (ex. DUO32) et tracknumber = numéro de passage.
5. Résumé : lignes lues, fichiers téléchargés, ID/rang non trouvés.
"""

import argparse
import csv
import os
import re
import sys
from pathlib import Path

import requests
from mutagen import MutagenError
from mutagen.id3 import ID3, TIT2, TRCK, Encoding, ID3NoHeaderError
from mutagen.id3 import delete as delete_id3

# Ajout de la racine du projet au sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from cnd_client import CNDAuthenticationError, CNDClient, CNDConnectionError, CNDError

BASE_DIR = Path(__file__).resolve().parent
INPUT_DIR = BASE_DIR / "input"
OUTPUT_DIR = BASE_DIR / "output"
DEFAULT_CSV_FILENAME = "passagesMp3.csv"
EXPECTED_HEADER = ["ID", "PASSAGE", "RANG"]
MAX_ERRORS_SHOWN = 10

ENDPOINTS = {"GRP": "groups", "DUO": "duets", "IND": "individuals"}
ID_PATTERN = re.compile(r"^(GRP|DUO|IND)(\d+)$", re.IGNORECASE)


def get_fichier_id(client: CNDClient, mp3_id: str):
    """Retourne le fichier_id de l'inscription (None si absent ou inscription inconnue)."""
    match = ID_PATTERN.match(mp3_id)
    if not match:
        return None
    prefix, number = match.group(1).upper(), match.group(2)
    url = f"{client.base_url}/{ENDPOINTS[prefix]}/{number}"
    response = client.session.get(
        url,
        headers=client._get_auth_headers(),
        timeout=client.timeout,
        verify=client.verify_ssl,
    )
    if response.status_code >= 400:
        return None
    entries = response.json().get("entries") or []
    return (entries[0].get("fichier_id") if entries else None) or None


def tag_mp3(path: Path, mp3_id: str, numero: str) -> bool:
    """Réécrit les tags ID3 : supprime tout, puis title=ID et tracknumber=numéro de passage.

    Le tracknumber est écrit sans zéros de tête ("0300" -> "300") : avec un zéro initial,
    certains lecteurs l'interprètent en octal (0300 s'affiche 192).
    Retourne True si l'en-tête ID3 n'existait pas et a été créé.
    """
    header_created = False
    try:
        ID3(path)
    except ID3NoHeaderError:
        header_created = True

    delete_id3(path)  # supprime tous les tags (ID3v1 et ID3v2)

    tags = ID3()  # nouvel en-tête ID3 vide
    tags.add(TIT2(encoding=Encoding.UTF8, text=[mp3_id]))
    tags.add(TRCK(encoding=Encoding.UTF8, text=[str(int(numero))]))
    tags.save(path, v2_version=3)
    return header_created


def download_mp3(client: CNDClient, file_id, destination: Path) -> bool:
    """GET /download/{id} et enregistre le contenu. Retourne False si non trouvé."""
    url = f"{client.base_url}/download/{file_id}"
    response = client.session.get(
        url,
        headers=client._get_auth_headers(),
        timeout=client.timeout,
        verify=client.verify_ssl,
    )
    if response.status_code == 404:
        return False
    if response.status_code >= 400:
        print(f"  Erreur HTTP {response.status_code} pour l'id {file_id}")
        return False
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(response.content)
    return True


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="mp3-reg.py",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        description=(
            "Télécharge les MP3 référencés dans un fichier CSV (colonnes ID;PASSAGE;RANG, "
            "séparateur ';', ligne 1 = en-tête) et les enregistre dans output/ "
            "sous le nom <PASSAGE>.<RANG>_<ID>.mp3."
        ),
        epilog=(
            "Fichier d'entrée :\n"
            f"  Par défaut : input/{DEFAULT_CSV_FILENAME}\n"
            "  Configurable dans .env avec la clé CND_CSV_FILENAME (nom du fichier dans input/).\n"
            "  Option --file : prioritaire sur .env. Un nom simple est cherché dans input/,\n"
            "  sinon le chemin est utilisé tel quel.\n\n"
            "Configuration de l'API (.env) :\n"
            "  CND_BASE_URL, CND_USERNAME, CND_PASSWORD\n\n"
            "Exemples :\n"
            "  python mp3-reg.py\n"
            "  python mp3-reg.py --file=passagesImposesMp3.csv\n"
            "  python mp3-reg.py --file=C:\\data\\autre.csv"
        ),
    )
    parser.add_argument(
        "--file",
        metavar="CSV",
        help="fichier CSV à lire, à la place du fichier par défaut (.env / passagesMp3.csv)",
    )
    return parser.parse_args()


def resolve_csv_path(file_arg) -> Path:
    """--file > CND_CSV_FILENAME (.env) > passagesMp3.csv, relatif à input/ si nom simple."""
    name = file_arg or os.getenv("CND_CSV_FILENAME", DEFAULT_CSV_FILENAME)
    path = Path(name)
    if not path.is_absolute() and not path.exists():
        path = INPUT_DIR / path
    return path


class ConnectionFailure(Exception):
    """Échec de connexion/authentification à l'API, avec message explicatif."""


class CsvError(Exception):
    """Erreur de fichier d'entrée (absent ou mal formaté), avec message explicatif."""


def load_rows(csv_path: Path) -> list:
    """Lit et valide tout le CSV avant tout appel API. Retourne [(ID, numero, rang), ...]."""
    if csv_path.is_dir():
        raise CsvError(f"{csv_path} est un dossier, pas un fichier CSV.")
    if not csv_path.is_file():
        raise CsvError(
            f"Fichier CSV introuvable : {csv_path}\n"
            f"  Vérifiez le nom (option --file ou clé CND_CSV_FILENAME dans .env) "
            f"ou placez le fichier dans {INPUT_DIR}."
        )

    try:
        with open(csv_path, newline="", encoding="utf-8-sig") as fh:
            lines = list(csv.reader(fh, delimiter=";"))
    except UnicodeDecodeError:
        raise CsvError(f"Encodage invalide dans {csv_path} : le fichier doit être en UTF-8.")
    except OSError as exc:
        raise CsvError(f"Impossible de lire {csv_path} : {exc.strerror or exc}")

    if not lines:
        raise CsvError(f"Le fichier {csv_path} est vide.")

    header = [cell.strip().upper() for cell in lines[0]]
    if header[:3] != EXPECTED_HEADER:
        raise CsvError(
            f"En-tête invalide à la ligne 1 de {csv_path} : {';'.join(lines[0]) or '(vide)'}\n"
            f"  Attendu : {';'.join(EXPECTED_HEADER)} (séparateur point-virgule)."
        )

    rows, errors = [], []
    for line_no, row in enumerate(lines[1:], start=2):
        if not any(cell.strip() for cell in row):
            continue
        if len(row) < 3:
            errors.append(f"ligne {line_no} : {len(row)} colonne(s) au lieu de 3 ({';'.join(row)})")
            continue
        mp3_id, numero, rang = (cell.strip() for cell in row[:3])
        problems = []
        if not ID_PATTERN.match(mp3_id):
            problems.append(f"ID '{mp3_id}' invalide (attendu GRP<n>, DUO<n> ou IND<n>)")
        if not re.fullmatch(r"\d{4}", numero):
            problems.append(f"PASSAGE '{numero}' invalide (attendu 4 chiffres)")
        if not re.fullmatch(r"\d+", rang):
            problems.append(f"RANG '{rang}' invalide (attendu un entier)")
        if problems:
            errors.append(f"ligne {line_no} : " + " ; ".join(problems))
        else:
            rows.append((mp3_id, numero, rang))

    if errors:
        shown = errors[:MAX_ERRORS_SHOWN]
        more = len(errors) - len(shown)
        raise CsvError(
            f"Fichier CSV mal formaté : {csv_path}\n  "
            + "\n  ".join(shown)
            + (f"\n  ... et {more} autre(s) erreur(s)." if more > 0 else "")
        )
    if not rows:
        raise CsvError(f"Le fichier {csv_path} ne contient aucune ligne de données.")
    return rows


def connect(client: CNDClient) -> None:
    """Authentifie le client ou lève ConnectionFailure avec un message clair et précis."""
    if not client.base_url:
        raise ConnectionFailure("CND_BASE_URL n'est pas renseignée dans .env.")
    if not client.username or not client.password:
        missing = [
            name
            for name, value in (("CND_USERNAME", client.username), ("CND_PASSWORD", client.password))
            if not value
        ]
        raise ConnectionFailure(f"Configuration incomplète : {', '.join(missing)} non renseigné(e) dans .env.")

    where = f"{client.base_url}/login"
    try:
        client.login()
    except CNDAuthenticationError as exc:
        raise ConnectionFailure(
            f"Authentification refusée par {where} (HTTP {exc.status_code or '401'}) : {exc}\n"
            f"  Vérifiez CND_USERNAME ('{client.username}') et CND_PASSWORD dans .env."
        )
    except CNDConnectionError as exc:
        raise ConnectionFailure(
            f"Impossible de joindre le serveur {where}.\n"
            f"  Détail : {exc}\n"
            "  Vérifiez CND_BASE_URL dans .env, votre connexion réseau, et CND_VERIFY_SSL / CND_TIMEOUT."
        )
    except CNDError as exc:
        status = f" (HTTP {exc.status_code})" if exc.status_code else ""
        raise ConnectionFailure(f"Erreur renvoyée par {where}{status} : {exc}")

    if not client.token:
        raise ConnectionFailure(
            f"Le serveur a répondu à {where} mais n'a renvoyé aucun token JWT.\n"
            "  L'URL ne correspond probablement pas à l'API (réponse inattendue, ex. page HTML) : "
            "vérifiez CND_BASE_URL dans .env (ex. https://inscriptions-lr-1.cnd.info/api/v6)."
        )
    # /files exige l'en-tête "access-token" (trait d'union)
    client.session.headers["access-token"] = client.token


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")

    args = parse_args()
    csv_path = resolve_csv_path(args.file)
    try:
        rows = load_rows(csv_path)
    except CsvError as exc:
        print(f"ERREUR : {exc}", file=sys.stderr)
        return 2
    print(f"Fichier d'entrée : {csv_path} ({len(rows)} ligne(s))")

    client = CNDClient()
    try:
        # 1. Authentification
        try:
            connect(client)
        except ConnectionFailure as exc:
            print(f"ERREUR DE CONNEXION : {exc}", file=sys.stderr)
            return 3
        print("Authentification réussie.")

        # 2. Téléchargements
        lines_read = 0
        downloaded = 0
        not_found = []
        tag_errors = []

        for mp3_id, numero, rang in rows:
            lines_read += 1
            destination = OUTPUT_DIR / f"{numero}.{rang}_{mp3_id}.mp3"
            try:
                file_id = get_fichier_id(client, mp3_id)
                ok = file_id is not None and download_mp3(client, file_id, destination)
            except (requests.RequestException, ValueError) as exc:
                print(f"  Erreur réseau pour {mp3_id} : {exc}")
                ok = False

            if ok:
                downloaded += 1
                print(f"Téléchargé : {destination.name}")
                try:
                    if tag_mp3(destination, mp3_id, numero):
                        print("  En-tête ID3 absent : créé.")
                except MutagenError as exc:
                    print(f"  ATTENTION : tags non écrits pour {destination.name} : {exc}")
                    tag_errors.append(destination.name)
            else:
                not_found.append((mp3_id, rang))

        # 3. Résumé
        print()
        print("=" * 40)
        print(f"Lignes lues            : {lines_read}")
        print(f"Fichiers téléchargés   : {downloaded}")
        print(f"Fichiers non trouvés   : {len(not_found)}")
        if tag_errors:
            print(f"Erreurs de tags        : {len(tag_errors)} ({', '.join(tag_errors)})")
        if not_found:
            print("Détail des non trouvés (ID / rang) :")
            for mp3_id, rang in not_found:
                print(f"  {mp3_id} / {rang}")
        return 0
    finally:
        client.close()


if __name__ == "__main__":
    sys.exit(main())
