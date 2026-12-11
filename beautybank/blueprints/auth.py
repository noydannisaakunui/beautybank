"""Blueprint Autentikasi, Registrasi Penyetor, Pengajuan Mitra, dan Reset Sandi (FR-01)."""

from __future__ import annotations

import re
import secrets
from datetime import timedelta

from flask import Blueprint, current_app, flash, g, redirect, render_template, request, url_for

from beautybank.constants import (
    MIN_PASSWORD_LENGTH,
    PARTNER_STATUS_PENDING,
    RESET_TOKEN_EXPIRY_MINUTES,
    ROLE_ADMIN,
    ROLE_BRAND,
    ROLE_PENGEPUL,
    ROLE_PENYETOR,
    SUPPORTED_MATERIALS,
)
from beautybank.extensions import db
from beautybank.models import PartnerApplication, PasswordResetToken, User, utc_now
from beautybank.services.mailer import send_password_reset_email
from beautybank.utils.auth import (
    dashboard_url_for_role,
    login_required,
    login_user_session,
    logout_user_session,
)
from beautybank.utils.files import FileUploadError, save_nib_upload

auth_bp = Blueprint("auth", __name__)

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _is_valid_email(email: str) -> bool:
    return bool(EMAIL_REGEX.match((email or "").strip()))


@auth_bp.route("/masuk", methods=["GET", "POST"])
def login():
    """Halaman masuk untuk 4 role (Penyetor, Pengepul, Brand, Admin)."""
    if g.current_user is not None:
        if g.current_user.role in (ROLE_PENGEPUL, ROLE_BRAND) and g.current_user.status != "active":
            return redirect(url_for("auth.partner_status"))
        return redirect(dashboard_url_for_role(g.current_user.role))

    selected_role = request.args.get("role", ROLE_PENYETOR)
    if selected_role not in (ROLE_PENYETOR, ROLE_PENGEPUL, ROLE_BRAND, ROLE_ADMIN):
        selected_role = ROLE_PENYETOR

    errors: dict[str, str] = {}
    form_email = ""

    if request.method == "POST":
        selected_role = request.form.get("role", ROLE_PENYETOR)
        form_email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        remember = bool(request.form.get("remember"))

        if not _is_valid_email(form_email):
            errors["email"] = "Masukkan alamat email yang valid."
        if not password:
            errors["password"] = "Kata sandi wajib diisi."

        if not errors:
            user = User.query.filter_by(email=form_email).first()
            # Jangan membocorkan keberadaan akun jika email/sandi/role salah (PRD 14)
            if user is None or not user.check_password(password) or user.role != selected_role:
                errors["form"] = "Email, kata sandi, atau peran tidak valid."
            elif user.status == "inactive":
                errors["form"] = "Akun Anda sedang dinonaktifkan. Hubungi pengelola."
            else:
                login_user_session(user, remember=remember)
                if user.role in (ROLE_PENGEPUL, ROLE_BRAND) and user.status != "active":
                    return redirect(url_for("auth.partner_status"))
                flash(f"Selamat datang kembali, {user.name}!", "success")
                next_url = request.args.get("next")
                if next_url and next_url.startswith("/"):
                    return redirect(next_url)
                return redirect(dashboard_url_for_role(user.role))

    return render_template(
        "auth/login.html",
        selected_role=selected_role,
        form_email=form_email,
        errors=errors,
    )


@auth_bp.route("/daftar", methods=["GET", "POST"])
def register():
    """Registrasi Penyetor atau pengajuan kemitraan Pengepul/Brand. Admin tidak bisa daftar publik."""
    if g.current_user is not None:
        return redirect(dashboard_url_for_role(g.current_user.role))

    selected_role = request.args.get("role", ROLE_PENYETOR)
    if selected_role not in (ROLE_PENYETOR, ROLE_PENGEPUL, ROLE_BRAND, ROLE_ADMIN):
        selected_role = ROLE_PENYETOR

    errors: dict[str, str] = {}
    form_data: dict[str, str] = {}

    if request.method == "POST":
        selected_role = request.form.get("role", ROLE_PENYETOR)
        form_data = {k: v.strip() for k, v in request.form.items() if k not in ("password", "password_confirm")}

        if selected_role == ROLE_ADMIN:
            errors["form"] = "Akun Admin tidak dapat dibuat melalui registrasi publik."
            return render_template(
                "auth/register.html",
                selected_role=selected_role,
                errors=errors,
                form_data=form_data,
                materials=SUPPORTED_MATERIALS,
            )

        email = form_data.get("email", "").lower()
        password = request.form.get("password") or ""
        password_confirm = request.form.get("password_confirm") or ""
        agreed = bool(request.form.get("agree_terms"))

        if not _is_valid_email(email):
            errors["email"] = "Format email tidak valid."
        elif User.query.filter_by(email=email).first() is not None:
            errors["email"] = "Email ini sudah terdaftar. Silakan masuk atau gunakan email lain."

        if len(password) < MIN_PASSWORD_LENGTH:
            errors["password"] = f"Kata sandi minimal {MIN_PASSWORD_LENGTH} karakter."

        if selected_role == ROLE_PENYETOR and password != password_confirm:
            errors["password_confirm"] = "Konfirmasi kata sandi tidak sama."

        if not agreed:
            errors["agree_terms"] = "Anda wajib menyetujui Syarat & Ketentuan."

        if selected_role == ROLE_PENYETOR:
            name = form_data.get("name", "")
            if not name:
                errors["name"] = "Nama lengkap wajib diisi."

            if not errors:
                user = User(name=name, email=email, role=ROLE_PENYETOR, status="active")
                user.set_password(password)
                db.session.add(user)
                db.session.commit()
                login_user_session(user)
                flash("Akun Penyetor berhasil dibuat. Selamat bergabung di Beauty Bank!", "success")
                return redirect(url_for("penyetor.dashboard"))

        elif selected_role in (ROLE_PENGEPUL, ROLE_BRAND):
            business_name = form_data.get("business_name", "")
            pic_name = form_data.get("pic_name", "")
            phone = form_data.get("phone", "")
            address = form_data.get("address", "")
            operating_area = form_data.get("operating_area", "")
            website = form_data.get("website", "")
            chosen_materials = request.form.getlist("materials") or list(SUPPORTED_MATERIALS)
            chosen_materials = [m for m in chosen_materials if m in SUPPORTED_MATERIALS]

            if not business_name:
                errors["business_name"] = "Nama usaha / brand wajib diisi."
            if not pic_name:
                errors["pic_name"] = "Nama penanggung jawab wajib diisi."
            if not phone:
                errors["phone"] = "Nomor HP wajib diisi."
            if not address:
                errors["address"] = "Alamat usaha wajib diisi."
            if password_confirm and password != password_confirm:
                errors["password_confirm"] = "Konfirmasi kata sandi tidak sama."

            nib_path = None
            if not errors:
                try:
                    nib_path = save_nib_upload(request.files.get("nib_document"))
                except FileUploadError as exc:
                    errors["nib_document"] = str(exc)

            if not errors and nib_path:
                user = User(
                    name=pic_name,
                    email=email,
                    phone=phone,
                    address=address,
                    role=selected_role,
                    status="pending",
                )
                user.set_password(password)
                db.session.add(user)
                db.session.flush()

                application = PartnerApplication(
                    user_id=user.id,
                    partner_type=selected_role,
                    business_name=business_name,
                    pic_name=pic_name,
                    email=email,
                    phone=phone,
                    address=address,
                    operating_area=operating_area or address,
                    materials_csv=",".join(chosen_materials) if chosen_materials else "PET,HDPE,PP",
                    website=website,
                    nib_file_path=nib_path,
                    status=PARTNER_STATUS_PENDING,
                )
                db.session.add(application)
                db.session.commit()

                login_user_session(user)
                return redirect(url_for("auth.partner_status"))

    return render_template(
        "auth/register.html",
        selected_role=selected_role,
        errors=errors,
        form_data=form_data,
        materials=SUPPORTED_MATERIALS,
    )


@auth_bp.route("/status-kemitraan")
@login_required
def partner_status():
    """Halaman status pengajuan kemitraan Pengepul/Brand (estimasi 1–3 hari kerja, BR-11)."""
    user = g.current_user
    if user.role not in (ROLE_PENGEPUL, ROLE_BRAND):
        return redirect(dashboard_url_for_role(user.role))
    if user.status == "active":
        return redirect(dashboard_url_for_role(user.role))
    return render_template("auth/partner_submitted.html", application=user.partner_application)


@auth_bp.route("/keluar", methods=["POST", "GET"])
def logout():
    """Logout pengguna dan bersihkan sesi."""
    logout_user_session()
    flash("Anda telah keluar dari akun.", "info")
    return redirect(url_for("public.home"))


@auth_bp.route("/lupa-kata-sandi", methods=["GET", "POST"])
def forgot_password():
    """Langkah 1/2 reset kata sandi: masukkan email, buat token 15 menit (BR-13)."""
    submitted = False
    dev_reset_url = None
    error = None

    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        if not _is_valid_email(email):
            error = "Masukkan alamat email yang valid."
        else:
            submitted = True
            user = User.query.filter_by(email=email).first()
            if user is not None:
                token_str = secrets.token_urlsafe(32)
                reset_token = PasswordResetToken(
                    user_id=user.id,
                    token=token_str,
                    expires_at=utc_now() + timedelta(minutes=RESET_TOKEN_EXPIRY_MINUTES),
                )
                db.session.add(reset_token)
                db.session.commit()

                reset_url = url_for("auth.reset_password", token=token_str, _external=True)
                sent = send_password_reset_email(user.email, reset_url)
                if not sent and current_app.config.get("DEBUG"):
                    dev_reset_url = reset_url

    return render_template(
        "auth/forgot_password.html",
        submitted=submitted,
        error=error,
        dev_reset_url=dev_reset_url,
    )


@auth_bp.route("/reset-kata-sandi/<token>", methods=["GET", "POST"])
def reset_password(token: str):
    """Langkah 2/2 reset kata sandi: validasi token (15 menit & sekali pakai, BR-13 & BR-14)."""
    reset_obj = PasswordResetToken.query.filter_by(token=token).first()
    if reset_obj is None or not reset_obj.is_valid:
        return render_template("auth/reset_password.html", token_invalid=True, errors={})

    errors: dict[str, str] = {}
    if request.method == "POST":
        new_password = request.form.get("password") or ""
        confirm_password = request.form.get("password_confirm") or ""

        if len(new_password) < MIN_PASSWORD_LENGTH:
            errors["password"] = f"Kata sandi minimal {MIN_PASSWORD_LENGTH} karakter."
        if new_password != confirm_password:
            errors["password_confirm"] = "Konfirmasi kata sandi tidak cocok."

        if not errors:
            reset_obj.user.set_password(new_password)
            reset_obj.used_at = utc_now()
            db.session.commit()
            flash("Kata sandi berhasil diperbarui. Silakan masuk dengan kata sandi baru.", "success")
            return redirect(url_for("auth.login", role=reset_obj.user.role))

    return render_template("auth/reset_password.html", token_invalid=False, errors=errors)
