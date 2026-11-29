#!/usr/bin/env python3
"""Возвраты, после которых доступ не отозван: очередь ручных действий.

29.11.2026: `/pay/refund` возвращает деньги и пытается отозвать доступ. Когда хук не умеет
(ручная выдача), ответ содержит `revoke_note: manual_revocation_required` — и на этом всё
заканчивалось: деньги клиенту ушли, доступ остался, а долг нигде не был виден.
Скрипт читает реестр возвратов и печатает те, где отзыв не подтверждён.

    python3 scripts/refund_revoke_queue.py            # очередь
    python3 scripts/refund_revoke_queue.py --json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

OK_NOTES = {"revoked"}


def queue(refunds: list[dict]) -> list[dict]:
    """Что требует рук: отзыв не подтверждён (в том числе старая запись без пометки)."""
    return [r for r in refunds if str(r.get("revoke_note") or "") not in OK_NOTES]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    from nidhipati_proof.payment_hub.store import PaymentStore

    refunds = PaymentStore().list_refunded(limit=500)
    pending = queue(refunds)
    if a.json:
        print(json.dumps(pending, ensure_ascii=False, indent=1))
    else:
        print(f"возвратов: {len(refunds)} · доступ не подтверждён отозванным: {len(pending)}")
        for r in pending:
            print(f"  ✗ {r['order_id']} · {r.get('product_id')} · {r.get('amount')} {r.get('currency')} · "
                  f"{r.get('revoke_note') or 'нет пометки'} · {r.get('refunded_at')}")
    return 1 if pending else 0


if __name__ == "__main__":
    raise SystemExit(main())
