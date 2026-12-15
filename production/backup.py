"""Create a consistent SQLite backup while the app is running."""

import argparse
import os
from pathlib import Path

from .storage import Store


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--database", type=Path, default=Path(
        os.environ.get("SD1_DATABASE", "production-data/chat.sqlite3"),
    ))
    args = parser.parse_args()
    Store(args.database).backup(args.destination)
    print(f"Backup saved to {args.destination}")


if __name__ == "__main__":
    main()
