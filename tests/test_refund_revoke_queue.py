"""Возврат без отзыва доступа — долг, который должен быть виден.

29.11.2026: ручка возвращала revoke_note, но очередь ручных отзывов никто не считал.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("rrq", ROOT / "scripts" / "refund_revoke_queue.py")
rrq = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rrq)


def test_revoked_refund_is_not_in_queue():
    rows = [{"order_id": "o1", "revoke_note": "revoked"}]
    assert rrq.queue(rows) == []


def test_manual_revocation_is_in_queue():
    rows = [{"order_id": "o2", "revoke_note": "manual_revocation_required"}]
    assert [r["order_id"] for r in rrq.queue(rows)] == ["o2"]


def test_missing_note_counts_as_debt():
    """Старая запись без пометки — неизвестно, отозван ли доступ: считаем долгом."""
    rows = [{"order_id": "o3"}]
    assert [r["order_id"] for r in rrq.queue(rows)] == ["o3"]


def test_hook_error_is_in_queue():
    rows = [{"order_id": "o4", "revoke_note": "revoke_error:TimeoutError"},
            {"order_id": "o5", "revoke_note": "hook_has_no_revoke"}]
    assert len(rrq.queue(rows)) == 2


def test_runbook_names_the_revoke_step():
    text = (ROOT / "docs" / "REFUND.md").read_text(encoding="utf-8")
    assert "refund_revoke_queue.py" in text
    assert "manual_revocation_required" in text
    assert "revoke_error" in text
