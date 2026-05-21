import os
from datetime import datetime, timedelta
from typing import Any

import requests
from dotenv import load_dotenv

load_dotenv()

CLIENT_ID = os.getenv("APP_CLIENT_ID")
CLIENT_SECRET = os.getenv("SECRET_VALUE")
TENANT_ID = os.getenv("DIR_TENANT_ID")
REDIRECT_URI = os.getenv("REDIRECT_URI", "http://localhost:5001/request/callback")

TOKEN_URL = f"https://login.microsoftonline.com/{TENANT_ID}/oauth2/v2.0/token"
SCOPES = ["Mail.Read", "offline_access", "User.Read", "Mail.ReadWrite"]


def validar_config_auth() -> None:
    if not CLIENT_ID:
        raise ValueError("APP_CLIENT_ID não encontrado no .env")
    if not CLIENT_SECRET:
        raise ValueError("SECRET_VALUE não encontrado no .env")
    if not TENANT_ID:
        raise ValueError("DIR_TENANT_ID não encontrado no .env")


def renovar_tokens(refresh_token: str) -> tuple[str | None, str | None, int | None]:
    """
    Renova o access token usando o refresh token.
    Retorna:
        (access_token, novo_refresh_token, expires_in)
    """
    validar_config_auth()

    data = {
        "grant_type": "refresh_token",
        "refresh_token": refresh_token,
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "scope": "Mail.Read offline_access User.Read Mail.ReadWrite",
    }

    response = requests.post(TOKEN_URL, data=data, timeout=30)

    if response.status_code == 200:
        token_data: dict[str, Any] = response.json()
        access_token = token_data["access_token"]
        novo_refresh_token = token_data.get("refresh_token", refresh_token)
        expires_in = token_data["expires_in"]
        return access_token, novo_refresh_token, expires_in

    print("Erro ao renovar token:", response.status_code)
    print(response.text)
    return None, None, None


def obter_tokens(authorization_code: str) -> tuple[str, str, str, int, datetime, str] | None:
    """
    Troca o authorization code por tokens.
    Retorna:
        (email, access_token, refresh_token, expires_in, expires_at, authorization_code)
    """
    validar_config_auth()

    data = {
        "grant_type": "authorization_code",
        "code": authorization_code,
        "redirect_uri": REDIRECT_URI,
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "scope": " ".join(SCOPES),
    }

    response = requests.post(TOKEN_URL, data=data, timeout=30)

    if response.status_code == 200:
        token_data: dict[str, Any] = response.json()
        access_token = token_data["access_token"]
        refresh_token = token_data["refresh_token"]
        expires_in = token_data["expires_in"]
        expires_at = datetime.now() + timedelta(seconds=expires_in)

        user_info = requests.get(
            "https://graph.microsoft.com/v1.0/me",
            headers={"Authorization": f"Bearer {access_token}"},
            timeout=30,
        )

        email = "email_desconhecido@exemplo.com"
        if user_info.status_code == 200:
            info = user_info.json()
            email = info.get("mail") or info.get("userPrincipalName") or email

        return email, access_token, refresh_token, expires_in, expires_at, authorization_code

    print("\n[ERRO OAUTH] Código de resposta:", response.status_code)
    print("[ERRO OAUTH] Resposta:", response.text)
    return None