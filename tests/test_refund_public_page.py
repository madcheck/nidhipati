"""Публичная политика возврата: страница отдаётся и касса на неё ссылается."""
from __future__ import annotations

from nidhipati_proof.payment_hub.checkout import card_page, refund_doc_page


def test_refund_doc_page_is_html_with_both_rails():
    html = refund_doc_page()
    assert html.startswith("<!doctype html>")
    assert "USDC" in html and ("карта" in html or "card" in html.lower())
    assert "<h2" in html, "нет ни одного заголовка — markdown не разобран"
    assert len(html) > 2000


def test_card_page_links_refund_rules():
    page = card_page("site-guard-year")
    assert page is not None
    html = page[0]
    assert 'href="/docs/refund"' in html
    assert html.count('href="/docs/refund"') == 1, "ссылка задублирована"


def test_markdown_converter_escapes_html():
    from nidhipati_proof.payment_hub.checkout import _md_to_html

    out = _md_to_html("# Заголовок\n<script>alert(1)</script>")
    assert "<h2>Заголовок</h2>" in out
    assert "&lt;script&gt;" in out, "нет экранирования — XSS в публичной странице"
