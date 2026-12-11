"""Prosedur resmi bootstrap akun Admin internal Beauty Bank (PRD FR-01 & Bagian 18).

Contoh pemakaian:
    .venv/bin/python scripts/create_admin.py --name "Admin Utama" --email "admin@perusahaan.id" --password "KataSandiKuat!123"
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from beautybank import create_app
from beautybank.constants import MIN_PASSWORD_LENGTH, ROLE_ADMIN
from beautybank.extensions import db
from beautybank.models import User


def main() -> None:
    parser = argparse.ArgumentParser(description="Buat akun Admin internal Beauty Bank.")
    parser.add_argument("--name", required=True, help="Nama lengkap Admin")
    parser.add_argument("--email", required=True, help="Email unik Admin")
    parser.add_argument("--password", required=True, help="Kata sandi (minimal 8 karakter)")
    parser.add_argument("--env", default=None, help="Environment (development|production)")
    args = parser.parse_args()

    if len(args.password) < MIN_PASSWORD_LENGTH:
        raise SystemExit(f"Kata sandi minimal {MIN_PASSWORD_LENGTH} karakter.")

    app = create_app(args.env)
    with app.app_context():
        email = args.email.strip().lower()
        if User.query.filter_by(email=email).first() is not None:
            raise SystemExit(f"Email '{email}' sudah terdaftar.")

        admin = User(name=args.name.strip(), email=email, role=ROLE_ADMIN, status="active")
        admin.set_password(args.password)
        db.session.add(admin)
        db.session.commit()
        print(f"Akun Admin '{email}' berhasil dibuat.")


if __name__ == "__main__":
    main()
