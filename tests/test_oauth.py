from urllib.parse import parse_qs, urlsplit

from fastapi.testclient import TestClient

from app.main import app, _criar_estado


client = TestClient(app)


def test_home_page_is_public_and_descriptive():
    response = client.get("/")
    assert response.status_code == 200
    assert "SmartSeller AI" in response.text
    assert "/docs" in response.text


def test_oauth_start_requires_configuration(monkeypatch):
    monkeypatch.delenv("ML_CLIENT_ID", raising=False)
    monkeypatch.delenv("ML_REDIRECT_URI", raising=False)
    monkeypatch.delenv("OAUTH_STATE_SECRET", raising=False)

    response = client.get("/oauth/start")
    assert response.status_code == 503
    assert "Autorização ainda não configurada" in response.text


def test_oauth_start_redirects_with_signed_state(monkeypatch):
    monkeypatch.setenv("ML_CLIENT_ID", "test-client")
    monkeypatch.setenv(
        "ML_REDIRECT_URI",
        "https://smartseller-ai.onrender.com/oauth/callback",
    )
    monkeypatch.setenv("OAUTH_STATE_SECRET", "test-secret")

    response = client.get("/oauth/start", follow_redirects=False)
    assert response.status_code == 302

    query = parse_qs(urlsplit(response.headers["location"]).query)
    assert query["client_id"] == ["test-client"]
    assert query["redirect_uri"] == [
        "https://smartseller-ai.onrender.com/oauth/callback"
    ]
    assert query["response_type"] == ["code"]
    assert query.get("state")


def test_oauth_callback_rejects_invalid_state(monkeypatch):
    monkeypatch.setenv("OAUTH_STATE_SECRET", "test-secret")

    response = client.get(
        "/oauth/callback",
        params={"code": "do-not-log-this", "state": "invalid"},
    )
    assert response.status_code == 400
    assert "não foi possível validar" in response.text.lower()
    assert "do-not-log-this" not in response.text


def test_oauth_callback_validates_state_without_exposing_code(monkeypatch):
    monkeypatch.setenv("OAUTH_STATE_SECRET", "test-secret")
    state = _criar_estado("test-secret")

    response = client.get(
        "/oauth/callback",
        params={"code": "sensitive-auth-code", "state": state},
    )
    assert response.status_code == 200
    assert "Retorno de autorização recebido" in response.text
    assert "sensitive-auth-code" not in response.text
