"""Helper autentikasi sesi dan pembatasan hak akses berbasis role (RBAC)."""

from __future__ import annotations

from functools import wraps

from flask import flash, g, jsonify, redirect, request, session, url_for

from beautybank.constants import ROLE_ADMIN, ROLE_BRAND, ROLE_PENGEPUL, ROLE_PENYETOR
from beautybank.extensions import db
from beautybank.models import User


def load_current_user() -> User | None:
    """Ambil objek User yang sedang login dari session, atau None jika Tamu."""
    user_id = session.get("user_id")
    if not user_id:
        g.current_user = None
        return None
    user = db.session.get(User, user_id)
    if user is None or user.status == "inactive":
        session.clear()
        g.current_user = None
        return None
    g.current_user = user
    return user


def login_user_session(user: User, remember: bool = False) -> None:
    """Simpan sesi login pengguna dengan aman."""
    session.clear()
    session["user_id"] = user.id
    session["user_role"] = user.role
    session.permanent = bool(remember)


def logout_user_session() -> None:
    """Akhiri sesi pengguna."""
    session.clear()


def dashboard_url_for_role(role: str) -> str:
    """Kembalikan URL dashboard sesuai role pengguna."""
    if role == ROLE_PENYETOR:
        return url_for("penyetor.dashboard")
    if role == ROLE_PENGEPUL:
        return url_for("pengepul.permintaan")
    if role == ROLE_BRAND:
        return url_for("brand.dashboard")
    if role == ROLE_ADMIN:
        return url_for("admin.dashboard")
    return url_for("public.home")


def login_required(view):
    """Wajib login untuk halaman web biasa."""

    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.current_user is None:
            flash("Silakan masuk terlebih dahulu untuk mengakses halaman ini.", "warning")
            return redirect(url_for("auth.login", next=request.path))
        return view(*args, **kwargs)

    return wrapped


def role_required(*allowed_roles: str):
    """Batasi halaman web berdasarkan role dan status aktif (BR-10)."""

    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            user: User | None = g.current_user
            if user is None:
                flash("Silakan masuk terlebih dahulu untuk mengakses halaman ini.", "warning")
                return redirect(url_for("auth.login", next=request.path))

            if user.role not in allowed_roles:
                flash("Anda tidak memiliki hak akses ke halaman tersebut.", "danger")
                return redirect(dashboard_url_for_role(user.role)), 403

            # BR-10: Pengepul & Brand harus disetujui Admin sebelum dashboard mitra aktif
            if user.role in (ROLE_PENGEPUL, ROLE_BRAND) and user.status != "active":
                return redirect(url_for("auth.partner_status"))

            return view(*args, **kwargs)

        return wrapped

    return decorator


def api_login_required(view):
    """Wajib login untuk endpoint REST API `/api/v1`."""

    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.current_user is None:
            return jsonify({"error": "Autentikasi diperlukan."}), 401
        return view(*args, **kwargs)

    return wrapped


def api_role_required(*allowed_roles: str):
    """Batasi endpoint REST API berdasarkan role dan status aktif."""

    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            user: User | None = g.current_user
            if user is None:
                return jsonify({"error": "Autentikasi diperlukan."}), 401
            if user.role not in allowed_roles:
                return jsonify({"error": "Akses ditolak untuk peran Anda."}), 403
            if user.role in (ROLE_PENGEPUL, ROLE_BRAND) and user.status != "active":
                return jsonify({"error": "Akun mitra belum disetujui Admin."}), 403
            return view(*args, **kwargs)

        return wrapped

    return decorator
