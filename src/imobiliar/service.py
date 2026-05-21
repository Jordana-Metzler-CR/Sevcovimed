from src.imobiliar.cliente import ImobiliarClient
from config import BASE_URL_ARQUIVOS
from pathlib import Path

client = ImobiliarClient()

def gerar_url_arquivo(caminho: Path):
    caminho_relativo = caminho.as_posix()
    return f"{BASE_URL_ARQUIVOS}/{caminho_relativo}"

def anexar_comprovante(numero_lancto: int, caminho_arquivo: Path):
    try:
        client.login()

        url_arquivo = gerar_url_arquivo(caminho_arquivo)

        payload = {
            "NumeroLancto": numero_lancto,
            "UrlImagem": url_arquivo
        }

        response = client.call_action(
            "CTAPAG_LANCAMENTO_ADICIONAR_IMAGEM",
            payload
        )

        return True, response

    except Exception as e:
        return False, str(e)

    finally:
        client.logout()