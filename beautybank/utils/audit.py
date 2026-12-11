"""Helper pencatatan AuditLog untuk perubahan administratif penting (PRD 10.4)."""

from __future__ import annotations

import json

from beautybank.extensions import db
from beautybank.models import AuditLog


def log_audit(
    actor_id: int | None,
    action: str,
    entity: str,
    entity_id: str | int,
    before: dict | None = None,
    after: dict | None = None,
) -> AuditLog:
    """Tambahkan catatan ke tabel audit_logs (tanpa commit sendiri agar atomik bersama transaksi utama)."""
    entry = AuditLog(
        actor_id=actor_id,
        action=action,
        entity=entity,
        entity_id=str(entity_id),
        before_json=json.dumps(before, ensure_ascii=False, default=str) if before is not None else "",
        after_json=json.dumps(after, ensure_ascii=False, default=str) if after is not None else "",
    )
    db.session.add(entry)
    return entry
