"""Blueprint akses file privat (dokumen NIB & foto jemput/scan) dengan otorisasi ketat (PRD 10.4)."""

from __future__ import annotations

from flask import Blueprint, abort, g, send_file

from beautybank.constants import ROLE_ADMIN, ROLE_PENGEPUL
from beautybank.extensions import db
from beautybank.models import PartnerApplication, PickupRequest, ScanRecord
from beautybank.utils.auth import login_required
from beautybank.utils.files import resolve_upload_path

files_bp = Blueprint("files", __name__, url_prefix="/files")


@files_bp.route("/nib/<int:app_id>")
@login_required
def get_nib(app_id: int):
    """Dokumen NIB hanya boleh diakses Admin atau pemilik pengajuan itu sendiri."""
    application = db.get_or_404(PartnerApplication, app_id)
    if g.current_user.role != ROLE_ADMIN and application.user_id != g.current_user.id:
        abort(403)
    path = resolve_upload_path(application.nib_file_path)
    if path is None:
        abort(404)
    return send_file(path)


@files_bp.route("/pickup/<int:pickup_id>")
@login_required
def get_pickup_photo(pickup_id: int):
    """Foto pengajuan jemput hanya boleh diakses Penyetor pemilik, Pengepul berwenang, atau Admin."""
    pickup = db.get_or_404(PickupRequest, pickup_id)
    user = g.current_user
    allowed = (
        user.role == ROLE_ADMIN
        or pickup.user_id == user.id
        or (user.role == ROLE_PENGEPUL and (pickup.collector_id is None or pickup.collector_id == user.id))
    )
    if not allowed:
        abort(403)
    if not pickup.image_path:
        abort(404)
    path = resolve_upload_path(pickup.image_path)
    if path is None:
        abort(404)
    return send_file(path)


@files_bp.route("/scan/<int:scan_id>")
@login_required
def get_scan_photo(scan_id: int):
    """Foto scan kemasan hanya boleh diakses pemilik scan atau Admin."""
    record = db.get_or_404(ScanRecord, scan_id)
    if g.current_user.role != ROLE_ADMIN and record.user_id != g.current_user.id:
        abort(403)
    path = resolve_upload_path(record.image_path)
    if path is None:
        abort(404)
    return send_file(path)
