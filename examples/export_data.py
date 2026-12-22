"""Example script showing how to export students and entries to JSON or CSV."""

import csv
import json
import os
import sys
from pathlib import Path

# Add project root to sys.path so the example works directly without install
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cnd_client import CNDClient, CNDError


def main():
    client = CNDClient(
        username=os.getenv("CND_USERNAME"),
        password=os.getenv("CND_PASSWORD"),
    )

    try:
        print("Authenticating...")
        client.login()

        print("Fetching students...")
        students = client.get_students()
        print(f"Retrieved {len(students)} students.")

        output_dir = Path("exports")
        output_dir.mkdir(exist_ok=True)

        # Export to JSON
        json_file = output_dir / "students.json"
        with open(json_file, "w", encoding="utf-8") as f:
            json.dump([s.model_dump() for s in students], f, indent=2, ensure_ascii=False, default=str)
        print(f"Exported JSON to {json_file}")

        # Export to CSV
        if students:
            csv_file = output_dir / "students.csv"
            keys = list(students[0].model_dump().keys())
            with open(csv_file, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.DictWriter(f, fieldnames=keys)
                writer.writeheader()
                for s in students:
                    writer.writerow(s.model_dump())
            print(f"Exported CSV to {csv_file}")

    except CNDError as e:
        print(f"Error during export: {e}")
    finally:
        client.close()


if __name__ == "__main__":
    main()
