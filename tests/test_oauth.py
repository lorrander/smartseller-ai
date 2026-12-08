from urllib.parse import parse_qs, urlsplit

from fastapi.testclient import TestClient

from app.main import app
from app.database import SessionLocal
from app.models import MercadoLivreOAuthState
from app.integrations.oauth import create_authorization_url, consume_authorization_state

client = TestClient(app)


def test_home_page_is_public():
    response = client.get("/")
    assert response.status_code == 200
    assert "SmartSeller AI" in response.text


def test_oauth_start_requires_configuration(monkeypatch):
    for key in ("ML_CLIENT_ID", "ML_REDIRECT_URI"):
        monkeypatch.delenv(key, raising=False)
    response = client.get("/oauth/start")
    assert response.status_code == 503


def test_oauth_start_creates_redirect_and_secure_state_cookie(monkeypatch):
    monkeypatch.setenv("ML_CLIENT_ID", "test-client")
    monkeypatch.setenv("ML_REDIRECT_URI", "https://smartseller-ai.onrender.com/oauth/callback")
    response = client.get("/oauth/start", follow_redirects=False)
    assert response.status_code == 302
    query = parse_qs(urlsplit(response.headers["location"]).query)
    assert query["client_id"] == ["test-client"]
    assert query["redirect_uri"] == ["https://smartseller-ai.onrender.com/oauth/callback"]
    assert query["response_type"] == ["code"]
    assert query["state"]
    cookie = response.headers["set-cookie"].lower()
    assert "httponly" in cookie
    assert "secure" in cookie
    assert "samesite=lax" in cookie


def test_oauth_state_is_one_time_use():
    db = SessionLocal()
    try:
        _, state = create_authorization_url_for_test(db)
        assert consume_authorization_state(db, state) is True
        assert consume_authorization_state(db, state) is False
    finally:
        db.close()


def create_authorization_url_for_test(db):
    import os
    os.environ["ML_CLIENT_ID"] = "test-client"
    os.environ["ML_REDIRECT_URI"] = "https://smartseller-ai.onrender.com/oauth/callback"
    return create_authorization_url(db)


def test_callback_rejects_missing_or_mismatched_cookie():
    response = client.get(
        "/oauth/callback",
        params={"code": "dummy-code", "state": "dummy-state"},
    )
    assert response.status_code == 400
    assert "dummy-code" not in response.text


def test_callback_rejects_invalid_state_even_with_cookie():
    response = client.get(
        "/oauth/callback",
        params={"code": "dummy-code", "state": "invalid"},
        cookies={"ml_oauth_state": "invalid"},
    )
    assert response.status_code == 400
    assert "dummy-code" not in response.text
