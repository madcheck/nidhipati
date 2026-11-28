"""Возврат денег — только владелец: проверяем на уровне HTTP-обработчика.

29.11.2026: `POST /pay/refund` без заголовка `X-Nidhipati-Admin` отвечает 403 admin_token_required
(подтверждено живым запросом к nidhipati.ailegal.legal). Тест держит это правило в репозитории.
"""
from __future__ import annotations

import json

from nidhipati_proof.payment_hub.web import handle_pay_request


def _post(body: dict, headers: dict | None = None):
    res = handle_pay_request("POST", "/pay/refund", dict(headers or {}),
                             json.dumps(body).encode())
    assert res is not None, "маршрут /pay/refund должен обрабатываться"
    return res[0], res[1]


def test_refund_without_admin_header_is_forbidden():
    code, body = _post({"order_id": "NOPE", "reason": "probe", "refund_ref": "probe"})
    assert code == 403, body
    assert body.get("error") == "admin_token_required"


def test_refund_with_wrong_token_is_forbidden():
    code, body = _post({"order_id": "NOPE", "reason": "probe", "refund_ref": "probe"},
                       {"X-Nidhipati-Admin": "definitely-wrong"})
    assert code == 403 and body.get("error") == "admin_token_required"
