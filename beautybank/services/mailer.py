"""Layanan pengiriman email autentikasi/reset sandi melalui SMTP (PRD Bagian 11)."""

from __future__ import annotations

import smtplib
from email.message import EmailMessage

from flask import current_app


def send_password_reset_email(recipient_email: str, reset_url: str) -> bool:
    """Kirim link reset kata sandi via SMTP jika terkonfigurasi; jika tidak, catat di log dev."""
    host = current_app.config.get("SMTP_HOST", "").strip()
    if not host:
        current_app.logger.info(
            "[DEV MAIL] Link reset kata sandi untuk %s (berlaku 15 menit): %s",
            recipient_email,
            reset_url,
        )
        return False

    msg = EmailMessage()
    msg["Subject"] = "Reset Kata Sandi — Beauty Bank"
    msg["From"] = current_app.config.get("SMTP_FROM", "noreply@beautybank.local")
    msg["To"] = recipient_email
    msg.set_content(
        "Halo,\n\n"
        "Kami menerima permintaan reset kata sandi untuk akun Beauty Bank Anda.\n"
        f"Silakan buka tautan berikut (berlaku selama 15 menit dan hanya sekali pakai):\n{reset_url}\n\n"
        "Jika Anda tidak meminta reset ini, abaikan email ini.\n"
    )

    try:
        port = int(current_app.config.get("SMTP_PORT", 587))
        user = current_app.config.get("SMTP_USER", "")
        password = current_app.config.get("SMTP_PASSWORD", "")
        with smtplib.SMTP(host, port, timeout=10) as smtp:
            smtp.starttls()
            if user and password:
                smtp.login(user, password)
            smtp.send_message(msg)
        return True
    except Exception as exc:  # pragma: no cover - error SMTP jaringan
        current_app.logger.error("Gagal mengirim email SMTP: %s", exc)
        return False
