#!/usr/bin/env python3
"""Касса против каталога: каждая цена из PRODUCTS видна на своей странице оплаты.

Зачем. Цена живёт в двух местах: `PRODUCTS` (код) и HTML страницы `/pay/card`. Расходятся —
клиент видит одно, платит другое. Проверка тянет все страницы и сверяет «<price> USD» и код 200.

python3 scripts/smoke_prices.py [--base https://nidhipati.ailegal.legal]
"""
from __future__ import annotations

import argparse
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from nidhipati_proof.payment_hub.checkout import PRODUCTS


def check(base: str, fetcher=None) -> list[str]:
    fetch = fetcher or _fetch
    problems = []
    for pid, product in PRODUCTS.items():
        url = f"{base.rstrip('/')}/pay/card?product={pid}"
        code, html = fetch(url)
        want = f"{product['price_usd']} USD"
        if code != 200:
            problems.append(f"{pid}: HTTP {code}")
        elif want not in html:
            problems.append(f"{pid}: на странице нет «{want}»")
    return problems


def check_store(base: str, fetcher=None) -> list[str]:
    """Витрина (attest /store) против каталога: если товар показан, цена рядом должна совпасть.

    Ставим в провал только противоречие: отсутствие товара на витрине — решение продукта, не ошибка цены.
    """
    fetch = fetcher or _fetch
    code, html = fetch(f"{base.rstrip('/')}/store")
    if code != 200:
        return [f"/store: HTTP {code}"]
    problems = []
    for pid, product in PRODUCTS.items():
        marker = f"product={pid}"
        if marker not in html:
            continue
        idx = html.find(marker)
        window = html[max(0, idx - 600): idx + 600]
        if f"${product['price_usd']}" not in window:
            problems.append(f"{pid}: на витрине нет ${product['price_usd']} рядом со ссылкой на кассу")
    return problems


def _fetch(url: str) -> tuple[int, str]:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 Thorium/120"})
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception:
        return 0, ""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="https://nidhipati.ailegal.legal")
    ap.add_argument("--store", default=None, help="проверить и витрину, например https://attest.rta.lat")
    a = ap.parse_args()
    problems = check(a.base)
    if a.store:
        print(f"витрина: {a.store}/store")
        problems += check_store(a.store)
    print(f"продуктов: {len(PRODUCTS)} · проблем: {len(problems)}")
    for p in problems:
        print("  -", p)
    if not problems:
        print("ok: у каждой цены в кассе та же цифра, что в каталоге")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
