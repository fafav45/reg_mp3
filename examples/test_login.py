"""Script dédié pour tester l'authentification et afficher le token JWT retourné."""

import os
import sys
import getpass
import json
from pathlib import Path

# Ajout de la racine du projet au sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cnd_client import CNDClient, CNDAuthenticationError, CNDError


def main():
    base_url = os.getenv("CND_BASE_URL", "https://inscriptions-lr-1.cnd.info/api/v6")
    username = os.getenv("CND_USERNAME")
    password = os.getenv("CND_PASSWORD")

    print("=" * 60)
    print("  TEST DE CONNEXION / LOGIN - API CND")
    print("=" * 60)
    print(f"URL de l'API : {base_url}")

    # Si non renseigné dans .env, demander à l'utilisateur
    if not username:
        username = input("Identifiant (username) : ").strip()
    else:
        print(f"Identifiant (chargé depuis .env) : {username}")

    if not password:
        password = getpass.getpass("Mot de passe : ")
    else:
        print("Mot de passe : [chargé depuis .env]")

    print("\nTentative de connexion en cours...")

    client = CNDClient(base_url=base_url, username=username, password=password)

    try:
        response_data = client.login()
        print("\n Connexion réussie !")
        print("-" * 60)
        print(" Token JWT retourné :")
        print(client.token)
        print("-" * 60)
        print(" Réponse complète du serveur (/login) :")
        print(json.dumps(response_data, indent=2, ensure_ascii=False, default=str))

    except CNDAuthenticationError as e:
        print(f"\n Échec de l'authentification (401 / 403) : {e}")
        if e.response_data:
            print("Détails serveur :", e.response_data)
        sys.exit(1)
    except CNDError as e:
        print(f"\n Erreur API : {e}")
        sys.exit(1)
    finally:
        client.close()


if __name__ == "__main__":
    main()
