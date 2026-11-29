"""HTTP-приём уведомления Robokassa: оплата должна засчитываться, а не «быть описанной».

30.11.2026: модуль robokassa.py умел подписи и ссылки, но роутов не было вовсе — одобренная
заявка не смогла бы принять ни одну оплату.
"""
from __future__ import annotations

import hashlib

import pytest

from nidhipati_proof.payment_hub import web


def _sig(out_sum: str, inv_id: int, password2: str) -> str:
    return hashlib.md5(f"{out_sum}:{inv_id}:{password2}".encode()).hexdigest().upper()


def test_result_accepts_valid_signature(monkeypatch):
    monkeypatch.setenv("ROBOKASSA_PASSWORD2", "p2secret")
    url = f"/pay/robokassa/result?OutSum=19.00&InvId=4242&SignatureValue={_sig('19.00', 4242, 'p2secret')}"
    status, body, headers = web.handle_pay_request("GET", url, {}, None)
    assert status == 200
    assert body == "OK4242", "Robokassa ждёт именно OK<InvId>"
    assert "text/plain" in headers["content-type"]


def test_result_rejects_wrong_signature(monkeypatch):
    monkeypatch.setenv("ROBOKASSA_PASSWORD2", "p2secret")
    status, body, _ = web.handle_pay_request(
        "GET", "/pay/robokassa/result?OutSum=19.00&InvId=4242&SignatureValue=BAD", {}, None)
    assert status == 403 and body["error"] == "bad_signature"


def test_result_without_configured_password_says_so(monkeypatch):
    monkeypatch.delenv("ROBOKASSA_PASSWORD2", raising=False)
    monkeypatch.delenv("ROBOKASSA_PASS", raising=False)
    status, body, _ = web.handle_pay_request(
        "GET", "/pay/robokassa/result?OutSum=1&InvId=1&SignatureValue=X", {}, None)
    assert status == 503 and body["error"] == "robokassa_not_configured"


def test_missing_fields_are_400(monkeypatch):
    monkeypatch.setenv("ROBOKASSA_PASSWORD2", "p2secret")
    status, body, _ = web.handle_pay_request("GET", "/pay/robokassa/result?InvId=1", {}, None)
    assert status == 400 and body["error"] == "missing_fields"


def test_success_and_fail_pages_do_not_lie():
    status, body, _ = web.handle_pay_request("GET", "/pay/robokassa/success", {}, None)
    assert status == 200 and body["paid"] is True
    status, body, _ = web.handle_pay_request("GET", "/pay/robokassa/fail", {}, None)
    assert status == 200 and body["paid"] is False
