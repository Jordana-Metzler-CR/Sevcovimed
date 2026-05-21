import base64
import unicodedata
from pathlib import Path

from config import PASTA_ENTRADA


def sanitize_filename(filename: str | None) -> str:
    if filename is None:
        return ""

    nfkd_form = unicodedata.normalize("NFKD", filename)
    return "".join(
        c for c in nfkd_form if c.isalnum() or c in (" ", ".", "_", "-")
    ).rstrip()


def salvar_anexo(nome: str, conteudo_base64: str, subpasta: str = "emails_brutos") -> Path:
    """
    Salva um anexo vindo do Microsoft Graph em disco.
    Retorna o caminho completo do arquivo salvo.
    """
    pasta_destino = PASTA_ENTRADA / subpasta
    pasta_destino.mkdir(parents=True, exist_ok=True)

    safe_nome = sanitize_filename(nome)
    if not safe_nome:
        raise ValueError("Nome do arquivo inválido")

    caminho_arquivo = pasta_destino / safe_nome

    if len(str(caminho_arquivo)) > 240:
        raise ValueError(f"Caminho muito longo ({len(str(caminho_arquivo))}): {caminho_arquivo}")

    try:
        conteudo_bytes = base64.b64decode(conteudo_base64)
    except Exception as e:
        raise ValueError(f"Falha ao decodificar base64 do anexo '{nome}'") from e

    try:
        with open(caminho_arquivo, "wb") as arquivo:
            arquivo.write(conteudo_bytes)
    except Exception as e:
        raise OSError(f"Falha ao salvar anexo em '{caminho_arquivo}'") from e

    return caminho_arquivo