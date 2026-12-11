"""Utilitas backup database SQLite Beauty Bank memakai SQLite Online Backup API (PRD 10.5 & 18)."""

from __future__ import annotations

import argparse
import sqlite3
from datetime import datetime
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent


def backup_sqlite(source_db: Path, backup_dir: Path) -> Path:
    if not source_db.is_file():
        raise FileNotFoundError(f"Database sumber tidak ditemukan: {source_db}")

    backup_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    dest = backup_dir / f"{source_db.stem}_backup_{stamp}.db"

    with sqlite3.connect(source_db) as src, sqlite3.connect(dest) as dst:
        src.backup(dst)

    # Verifikasi integritas file hasil backup
    with sqlite3.connect(dest) as check_conn:
        result = check_conn.execute("PRAGMA integrity_check;").fetchone()
        if not result or result[0] != "ok":
            raise RuntimeError(f"Verifikasi integritas backup gagal: {result}")

    return dest


def main() -> None:
    parser = argparse.ArgumentParser(description="Backup database SQLite Beauty Bank.")
    parser.add_argument(
        "--source",
        default=str(ROOT_DIR / "instance" / "beautybank_dev.db"),
        help="Path file SQLite sumber",
    )
    parser.add_argument(
        "--out-dir",
        default=str(ROOT_DIR / "backups"),
        help="Direktori tujuan backup",
    )
    args = parser.parse_args()

    dest = backup_sqlite(Path(args.source), Path(args.out_dir))
    print(f"Backup berhasil dan terverifikasi: {dest}")


if __name__ == "__main__":
    main()
