"""Proteksi CSRF ringan dan mudah dibaca untuk form HTML dan AJAX."""

from __future__ import annotations

import secrets

from flask import abort, current_app, jsonify, request, session


def get_csrf_token() -> str:
    """Ambil atau buat token CSRF untuk sesi saat ini."""
    token = session.get("_csrf_token")
    if not token:
        token = secrets.token_urlsafe(32)
        session["_csrf_token"] = token
    return token


def validate_csrf_if_needed() -> None:
    """Validasi token CSRF pada metode mutasi (POST, PUT, PATCH, DELETE)."""
    if not current_app.config.get("WTF_CSRF_ENABLED", True):
        return
    if request.method not in ("POST", "PUT", "PATCH", "DELETE"):
        return

    expected = session.get("_csrf_token")
    provided = (
        request.form.get("_csrf_token")
        or request.headers.get("X-CSRF-Token")
    )

    if not expected or not provided or not secrets.compare_digest(expected, provided):
        if request.path.startswith("/api/"):
            abort(jsonify({"error": "Token CSRF tidak valid atau kedaluwarsa."}), 403)
        abort(403, description="Token CSRF tidak valid. Silakan muat ulang halaman dan coba lagi.")
