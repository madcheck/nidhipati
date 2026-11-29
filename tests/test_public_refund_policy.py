"""Публичная политика возврата называет сроки, а не отправляет «читать runbook».

30.11.2026: `docs/REFUND.md` объясняла, как мы делаем возврат, но не говорила покупателю главного —
за сколько дней доставляем и сколько у него есть, чтобы попросить деньги назад. Внутренний
REFUND-RUNBOOK обещал «100 % при просрочке 5 рабочих дней» — на сайте этого не было.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = (ROOT / "docs" / "REFUND.md").read_text(encoding="utf-8")


def test_public_rule_names_delivery_window():
    assert "5 рабочих дней" in DOC


def test_public_rule_promises_full_refund_on_miss():
    assert "100 % возврат" in DOC


def test_public_rule_names_both_rails_and_their_timing():
    assert "3–5 банковских дней" in DOC
    assert "tx_hash" in DOC and "refund_ref" in DOC


def test_public_rule_names_the_request_window():
    assert "14 дней" in DOC


def test_page_is_served_from_that_file():
    from nidhipati_proof.payment_hub.checkout import REFUND_DOC, refund_doc_page

    assert REFUND_DOC.read_text(encoding="utf-8") == DOC, "страница должна отдавать этот же файл"
    html = refund_doc_page()
    assert "5 рабочих дней" in html and "100 %" in html
