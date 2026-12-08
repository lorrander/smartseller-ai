import hashlib
import os
import secrets
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode

import httpx
from cryptography.fernet import Fernet, InvalidToken
from dotenv import load_dotenv
from sqlalchemy.orm import Session

from app import models

load_dotenv()

AUTH_URL = "https://auth.mercadolivre.com.br/authorization"
TOKEN_URL = "https://api.mercadolibre.com/oauth/token"


class OAuthConfigurationError(RuntimeError):
    pass


class OAuthExchangeError(RuntimeError):
    pass


def _required_env(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise OAuthConfigurationError(f"Configure a variável {name} no ambiente do servidor.")
    return value


def _fernet() -> Fernet:
    key = _required_env("ML_TOKEN_ENCRYPTION_KEY")
    try:
        return Fernet(key.encode("ascii"))
    except (ValueError, UnicodeEncodeError) as exc:
        raise OAuthConfigurationError("ML_TOKEN_ENCRYPTION_KEY não é uma chave Fernet válida.") from exc


def create_authorization_url(db: Session) -> tuple[str, str]:
    client_id = _required_env("ML_CLIENT_ID")
    redirect_uri = _required_env("ML_REDIRECT_URI")
    state = secrets.token_urlsafe(32)
    state_hash = hashlib.sha256(state.encode("utf-8")).hexdigest()
    db.add(models.MercadoLivreOAuthState(
        state_hash=state_hash,
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=10),
    ))
    db.commit()
    query = urlencode({
        "response_type": "code",
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "state": state,
    })
    return f"{AUTH_URL}?{query}", state


def consume_authorization_state(db: Session, state: str) -> bool:
    state_hash = hashlib.sha256(state.encode("utf-8")).hexdigest()
    now = datetime.now(timezone.utc)
    record = db.query(models.MercadoLivreOAuthState).filter(
        models.MercadoLivreOAuthState.state_hash == state_hash,
        models.MercadoLivreOAuthState.consumed_at.is_(None),
    ).with_for_update().first()
    if record is None:
        return False
    expires_at = record.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if expires_at <= now:
        record.consumed_at = now
        db.commit()
        return False
    record.consumed_at = now
    db.commit()
    return True


def _request_token(payload: dict) -> dict:
    client_id = _required_env("ML_CLIENT_ID")
    client_secret = _required_env("ML_CLIENT_SECRET")
    body = {**payload, "client_id": client_id, "client_secret": client_secret}
    try:
        response = httpx.post(TOKEN_URL, data=body, timeout=20.0)
        response.raise_for_status()
        data = response.json()
    except httpx.HTTPStatusError as exc:
        raise OAuthExchangeError(
            f"Mercado Livre recusou a operação OAuth (HTTP {exc.response.status_code})."
        ) from exc
    except (httpx.RequestError, ValueError) as exc:
        raise OAuthExchangeError(
            "Não foi possível concluir a comunicação OAuth com o Mercado Livre."
        ) from exc
    if not data.get("access_token") or not data.get("refresh_token") or not data.get("user_id"):
        raise OAuthExchangeError("A resposta OAuth não contém os campos esperados.")
    return data


def _save_tokens(db: Session, data: dict) -> None:
    cipher = _fernet()
    account_id = str(data["user_id"])
    record = db.query(models.MercadoLivreCredential).filter_by(account_id=account_id).first()
    if record is None:
        record = models.MercadoLivreCredential(account_id=account_id)
        db.add(record)
    record.access_token_encrypted = cipher.encrypt(data["access_token"].encode()).decode()
    record.refresh_token_encrypted = cipher.encrypt(data["refresh_token"].encode()).decode()
    record.expires_at = datetime.now(timezone.utc) + timedelta(
        seconds=max(60, int(data.get("expires_in", 21600)))
    )
    record.updated_at = datetime.now(timezone.utc)
    db.commit()


def exchange_authorization_code(db: Session, code: str) -> str:
    redirect_uri = _required_env("ML_REDIRECT_URI")
    data = _request_token({
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": redirect_uri,
    })
    _save_tokens(db, data)
    return str(data["user_id"])


def get_access_token(db: Session, account_id: str | None = None) -> str:
    query = db.query(models.MercadoLivreCredential)
    query = query.with_for_update()
    record = query.filter_by(account_id=account_id).first() if account_id else query.order_by(
        models.MercadoLivreCredential.updated_at.desc()
    ).first()
    if record is None:
        raise OAuthConfigurationError("Nenhuma conta do Mercado Livre foi conectada pelo OAuth.")
    expires_at = record.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if expires_at <= datetime.now(timezone.utc) + timedelta(minutes=2):
        cipher = _fernet()
        try:
            refresh_token = cipher.decrypt(record.refresh_token_encrypted.encode()).decode()
        except (InvalidToken, ValueError) as exc:
            raise OAuthConfigurationError("Não foi possível descriptografar as credenciais salvas.") from exc
        data = _request_token({
            "grant_type": "refresh_token",
            "refresh_token": refresh_token,
        })
        _save_tokens(db, data)
        record = db.query(models.MercadoLivreCredential).filter_by(
            account_id=str(data["user_id"])
        ).first()
    try:
        return _fernet().decrypt(record.access_token_encrypted.encode()).decode()
    except (InvalidToken, ValueError) as exc:
        raise OAuthConfigurationError("Não foi possível descriptografar o Access Token salvo.") from exc


def disconnect_account(db: Session, account_id: str) -> bool:
    record = db.query(models.MercadoLivreCredential).filter_by(account_id=account_id).first()
    if record is None:
        return False
    db.delete(record)
    db.commit()
    return True
