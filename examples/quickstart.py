"""Quickstart example demonstrating how to connect and interact with the CND API."""

import os
import sys
from pathlib import Path

# Add project root to sys.path so the example works directly without install
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cnd_client import CNDClient, CNDAuthenticationError, CNDError


def main():
    # 1. Initialize client using credentials (from .env or parameters)
    base_url = os.getenv("CND_BASE_URL", "https://inscriptions-lr-1.cnd.info/api/v6")
    username = os.getenv("CND_USERNAME", "votre_identifiant")
    password = os.getenv("CND_PASSWORD", "votre_mot_de_passe")

    print(f"Connecting to CND API at {base_url}...")

    with CNDClient(base_url=base_url, username=username, password=password) as client:
        # Public endpoint check (no auth needed)
        try:
            tool_info = client.get_followup_tool_version()
            print(f"[OK] CND API reachable! Tool version: {tool_info.version} (Name: {tool_info.name})")
        except CNDError as e:
            print(f"[ERR] Failed to reach API: {e}")
            return

        # Authenticate
        try:
            print(f"Logging in as '{username}'...")
            client.login()
            print(f"[OK] Logged in successfully! JWT Token: {client.token[:20]}...")
        except CNDAuthenticationError as e:
            print(f"[WARN] Login failed: {e}")
            print("Please configure your credentials in the .env file.")
            return

        # Fetch Dashboard metrics
        try:
            dashboard = client.get_dashboard()
            print("\n--- Dashboard Metrics ---")
            print(f"  Candidates : {dashboard.nb_candidates}")
            print(f"  Teachers   : {dashboard.nb_teachers}")
            print(f"  Schools    : {dashboard.nb_schools}")
            print(f"  Duets      : {dashboard.nb_duets}")
            print(f"  Groups     : {dashboard.nb_groups}")
        except CNDError as e:
            print(f"Could not fetch dashboard: {e}")

        # Fetch Schools
        try:
            schools = client.get_schools()
            print(f"\n--- Schools ({len(schools)} found) ---")
            for school in schools[:5]:
                print(f"  - [{school.id}] {school.name} ({school.city})")
        except CNDError as e:
            print(f"Could not fetch schools: {e}")

        # Fetch Students
        try:
            students = client.get_students()
            print(f"\n--- Students ({len(students)} found) ---")
            for student in students[:5]:
                print(f"  - [{student.id}] {student.first_name} {student.last_name} (School: {student.school_name})")
        except CNDError as e:
            print(f"Could not fetch students: {e}")


if __name__ == "__main__":
    main()
