import asyncio
import json

from ledger_api.domain.errors import IdempotencyKeyReused
from ledger_api.main import domain_error, internal_error


def assert_error(response, status, code):
    assert response.status_code == status

    body = response.json()

    assert set(body) == {"code", "message"}
    assert body["code"] == code
    assert isinstance(body["message"], str)


def test_validation_error_format(client):
    response = client.post("/auth/register", json={})

    assert_error(response, 400, "VALIDATION_ERROR")


def test_not_found_error_format(client):
    response = client.get("/nonexistent-route")

    assert_error(response, 404, "NOT_FOUND")


def test_wrong_method_error_format(client):
    response = client.post("/health")

    assert_error(response, 405, "METHOD_NOT_ALLOWED")


def test_internal_error_format():
    response = asyncio.run(
        internal_error(None, RuntimeError("Synthetic test error"))
    )

    body = json.loads(response.body)

    assert response.status_code == 500
    assert set(body) == {"code", "message"}
    assert body["code"] == "INTERNAL_ERROR"


def test_idempotency_key_reuse_returns_conflict():
    response = asyncio.run(
        domain_error(None, IdempotencyKeyReused("Key was used for another request"))
    )

    body = json.loads(response.body)

    assert response.status_code == 409
    assert set(body) == {"code", "message"}
    assert body["code"] == "IDEMPOTENCY_KEY_REUSED"


def test_unexpected_fields_are_rejected_without_echo(client):
    for path in ("/health?unrecognized=synthetic-value", "/auth/login?role=ADMIN"):
        response = (client.get(path) if path.startswith("/health")
                    else client.post(path, json={}))
        assert_error(response, 400, "VALIDATION_ERROR")
        assert "synthetic-value" not in response.text
    assert_error(client.request("GET", "/health", json={"unused": True}), 400, "VALIDATION_ERROR")


def test_malformed_body_uses_validation_catalogue(client):
    response = client.post("/auth/login", content=b"\xff", headers={"Content-Type": "application/json"})
    assert_error(response, 400, "VALIDATION_ERROR")


def test_uvicorn_logs_hide_request_target_and_exception(client, caplog):
    import logging

    with caplog.at_level(logging.INFO):
        logging.getLogger("uvicorn.access").info(
            '%s - "%s %s HTTP/%s" %d', "local", "GET", "/health?unused=synthetic-value", "1.1", 400
        )
        try:
            raise RuntimeError("synthetic-value")
        except RuntimeError:
            logging.getLogger("uvicorn.error").exception("request failed")
    assert "[request]" in caplog.text
    assert "Server operation failed" in caplog.text
    assert "synthetic-value" not in caplog.text
    assert "Traceback" not in caplog.text
