"""Utilitas restore database SQLite Beauty Bank dari file backup (PRD 10.5 & 18)."""

from __future__ import annotations

import argparse
import sqlite3
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent


def restore_sqlite(backup_file: Path, target_db: Path) -> None:
    if not backup_file.is_file():
        raise FileNotFoundError(f"File backup tidak ditemukan: {backup_file}")

    # Pastikan file backup sehat sebelum menimpa target
    with sqlite3.connect(backup_file) as check_conn:
        result = check_conn.execute("PRAGMA integrity_check;").fetchone()
        if not result or result[0] != "ok":
            raise RuntimeError(f"File backup rusak: {result}")

    target_db.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(backup_file) as src, sqlite3.connect(target_db) as dst:
        src.backup(dst)


def main() -> None:
    parser = argparse.ArgumentParser(description="Restore database SQLite Beauty Bank dari backup.")
    parser.add_argument("--backup", required=True, help="Path file backup .db")
    parser.add_argument(
        "--target",
        default=str(ROOT_DIR / "instance" / "beautybank_dev.db"),
        help="Path file SQLite tujuan",
    )
    args = parser.parse_args()

    restore_sqlite(Path(args.backup), Path(args.target))
    print(f"Restore berhasil ke: {args.target}")


if __name__ == "__main__":
    main()
