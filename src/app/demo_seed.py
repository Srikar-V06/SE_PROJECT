"""Provision synthetic demo identities into a new standalone SQLite file."""

import argparse
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from pydantic import ValidationError

from ledger_api.auth import Registration, configured_service

ACCOUNTS = (
    ("A", "demo-a@example.org", "USER"),
    ("B", "demo-b@example.org", "USER"),
    ("ADMIN", "demo-admin@example.org", "ADMIN"),
)


def seed(database, passwords):
    registrations = [
        (Registration(name=f"Demo {name}", email=email, password=passwords[name]), role)
        for name, email, role in ACCOUNTS
    ]
    # Publish only the complete, closed database. link() refuses an existing target.
    with TemporaryDirectory(dir=database.parent) as staging:
        staged = Path(staging) / "seed.sqlite3"
        service = configured_service(staged)
        for registration, role in registrations:
            service.register(registration, role=role)
        os.link(staged, database)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "database", type=Path, help="new test-only file in an existing directory"
    )
    args = parser.parse_args()
    try:
        passwords = {
            name: os.environ[f"LEDGER_DEMO_{name}_PASSWORD"] for name, _, _ in ACCOUNTS
        }
        seed(args.database, passwords)
    except KeyError as exc:
        parser.exit(1, f"Missing environment variable {exc.args[0]}.\n")
    except ValidationError:
        parser.exit(1, "Demo passwords must have 12 to 128 characters.\n")
    except FileExistsError:
        parser.exit(1, "Destination already exists. Choose a new test database.\n")
    except OSError:
        parser.exit(1, "Cannot create the test database in the selected directory.\n")
    print("Created two demo users and one administrator.")


if __name__ == "__main__":
    main()
