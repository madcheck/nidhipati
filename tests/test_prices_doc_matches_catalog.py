"""docs/PRICES.md — витрина для людей: цена в документе должна совпадать с кассой.

28.11.2026: расхождение здесь означает, что клиент прочитал одну цену, а на кнопке увидел другую.
"""
from __future__ import annotations

import re
from pathlib import Path

from nidhipati_proof.payment_hub.checkout import PRODUCTS

DOC = Path(__file__).resolve().parents[1] / "docs" / "PRICES.md"
ROW = re.compile(r"^\|\s*`?([a-z0-9-]+)`?\s*\|\s*\$?(\d+)")


def doc_prices() -> dict[str, int]:
    out: dict[str, int] = {}
    for line in DOC.read_text(encoding="utf-8").splitlines():
        m = ROW.match(line.replace(" ", " ").strip())
        if m:
            out[m.group(1)] = int(m.group(2))
    return out


def test_every_catalog_product_is_in_the_doc():
    doc = doc_prices()
    missing = [p for p in PRODUCTS if p not in doc]
    assert not missing, f"в PRICES.md нет: {missing}"


def test_doc_prices_match_the_checkout():
    doc = doc_prices()
    wrong = {p: (doc[p], PRODUCTS[p]["price_usd"]) for p in doc
             if p in PRODUCTS and str(doc[p]) != str(PRODUCTS[p]["price_usd"])}
    assert not wrong, f"цена в документе ≠ касса: {wrong}"


def test_doc_has_no_products_we_do_not_sell():
    extra = [p for p in doc_prices() if p not in PRODUCTS]
    assert not extra, f"в документе продаём то, чего нет: {extra}"
