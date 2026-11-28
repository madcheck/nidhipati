"""Коды ручки возврата и документа для оператора не должны расходиться.

28.11.2026: в `docs/REFUND.md` были «деньги и доказательство», но ни одного кода ответа —
оператор не знал, что делать с 409 `NOT_PAID`, и мог «исправить» статус вместо возврата.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "nidhipati_proof" / "payment_hub" / "web.py"
DOC = ROOT / "docs" / "REFUND.md"

#: коды, которые ручка возврата реально отдаёт
EXPECTED = ("order_id_required", "not_found", "duplicate", "NOT_PAID",
            "reason_required", "evidence_required")


def _refund_section() -> str:
    src = WEB.read_text(encoding="utf-8")
    start = src.index("def _handle_refund")
    return src[start:start + 4000]


def test_handler_returns_documented_codes():
    body = _refund_section()
    for code in EXPECTED:
        assert code in body, f"ручка возврата больше не отдаёт {code}"


def test_doc_lists_every_code():
    doc = DOC.read_text(encoding="utf-8")
    missing = [c for c in EXPECTED if c not in doc]
    assert not missing, f"в docs/REFUND.md нет кодов: {missing}"


def test_doc_does_not_invent_codes():
    doc = DOC.read_text(encoding="utf-8")
    known = set(EXPECTED) | {"ok", "duplicate"}
    rows = re.findall(r"^\| `([a-zA-Z_ ]+)` \|", doc, re.M)
    extra = [r for r in rows if r not in known]
    assert not extra, f"в документе коды, которых нет в коде: {extra}"
