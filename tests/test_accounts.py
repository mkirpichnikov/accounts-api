import pytest

from accounts.app import create_app
from authsdk import issue_token

SECRET = "test-secret"


@pytest.fixture
def client():
    return create_app(SECRET).test_client()


def bearer(sub="svc-crm", scopes="accounts:read accounts:write", tenant="acme", **kwargs):
    token = issue_token(SECRET, sub, scopes=scopes, tenant=tenant, **kwargs)
    return {"Authorization": "Bearer " + token}


def test_health_needs_no_token(client):
    assert client.get("/health").status_code == 200


def test_me_returns_claims(client):
    assert client.get("/me", headers=bearer()).get_json() == {
        "subject": "svc-crm",
        "tenant": "acme",
        "scopes": ["accounts:read", "accounts:write"],
    }


def test_missing_and_bad_tokens_are_401(client):
    assert client.get("/me").status_code == 401
    assert client.get("/me", headers={"Authorization": "Bearer nope"}).status_code == 401
    assert client.get("/me", headers=bearer(ttl=-1)).get_json() == {"error": "token expired"}


def test_write_needs_scope(client):
    response = client.put("/accounts/a1", json={"name": "Acme"}, headers=bearer(scopes="accounts:read"))
    assert response.status_code == 403


def test_put_then_get(client):
    saved = client.put("/accounts/a1", json={"name": "Acme Pty"}, headers=bearer())
    assert saved.get_json() == {"id": "a1", "name": "Acme Pty", "tenant": "acme", "updated_by": "svc-crm"}
    assert client.get("/accounts/a1", headers=bearer()).get_json()["name"] == "Acme Pty"


def test_accounts_are_isolated_by_tenant(client):
    client.put("/accounts/a1", json={"name": "Acme Pty"}, headers=bearer())
    assert client.get("/accounts/a1", headers=bearer(tenant="globex")).status_code == 404
