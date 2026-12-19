#!/usr/bin/env python3
"""Back up a local Felix deployment's .env and deployment metadata."""
import argparse
from pathlib import Path

from local_deployment import backup_installation
from runtime import FelixError


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("installation", type=Path)
    parser.add_argument("--backup-root", type=Path, default=Path.home() / ".felix-agent-backups")
    args = parser.parse_args()
    try:
        target = backup_installation(args.installation, backup_root=args.backup_root)
    except FelixError as error:
        parser.error(str(error))
    print("Verified backup:", target)


if __name__ == "__main__":
    main()
