from typing import Any

import requests

from src.email.download import salvar_anexo

EMAIL_API_URL = "https://graph.microsoft.com/v1.0/me/messages"


def buscar_emails(access_token: str, quantidade: int = 10) -> list[dict[str, Any]]:
    headers = {"Authorization": f"Bearer {access_token}"}

    response = requests.get(
        f"{EMAIL_API_URL}?$top={quantidade}",
        headers=headers,
        timeout=30,
    )

    if response.status_code != 200:
        raise RuntimeError(f"Erro ao buscar e-mails: {response.status_code} - {response.text}")

    return response.json().get("value", [])


def buscar_emails_por_assunto(access_token: str, termo_assunto: str, quantidade: int = 50) -> list[dict[str, Any]]:
    """
    Busca e-mails e filtra localmente pelo assunto.
    """
    emails = buscar_emails(access_token, quantidade)

    emails_filtrados = []
    termo_normalizado = termo_assunto.lower().strip()

    for email in emails:
        assunto = email.get("subject", "")
        if termo_normalizado in assunto.lower():
            emails_filtrados.append(email)

    return emails_filtrados


def listar_anexos_email(access_token: str, message_id: str) -> list[dict[str, Any]]:
    headers = {"Authorization": f"Bearer {access_token}"}

    response = requests.get(
        f"https://graph.microsoft.com/v1.0/me/messages/{message_id}/attachments",
        headers=headers,
        timeout=30,
    )

    if response.status_code != 200:
        raise RuntimeError(
            f"Erro ao buscar anexos do e-mail {message_id}: {response.status_code} - {response.text}"
        )

    return response.json().get("value", [])


def baixar_anexos_pdf_email(access_token: str, message_id: str) -> list[str]:
    """
    Baixa apenas anexos PDF de um e-mail e retorna a lista de caminhos salvos.
    """
    anexos = listar_anexos_email(access_token, message_id)
    arquivos_salvos = []

    for anexo in anexos:
        if anexo.get("@odata.type") != "#microsoft.graph.fileAttachment":
            continue

        nome = anexo.get("name", "")
        if not nome.lower().endswith(".pdf"):
            continue

        conteudo_base64 = anexo.get("contentBytes")
        if not conteudo_base64:
            continue

        caminho = salvar_anexo(nome, conteudo_base64)
        arquivos_salvos.append(str(caminho))

    return arquivos_salvos