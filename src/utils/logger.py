from datetime import datetime
from pathlib import Path

from config import PASTA_LOGS


class Logger:
    def __init__(self, nome_arquivo: str = "execucao.log"):
        self.caminho_log = PASTA_LOGS / nome_arquivo
        self.caminho_log.parent.mkdir(parents=True, exist_ok=True)

    def _escrever(self, nivel: str, fluxo: str, mensagem: str) -> None:
        data_hora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        linha = f"[{data_hora}] [{nivel}] [{fluxo}] {mensagem}"

        print(linha)

        with open(self.caminho_log, "a", encoding="utf-8") as arquivo:
            arquivo.write(linha + "\n")

    def sucesso(self, fluxo: str, mensagem: str) -> None:
        self._escrever("SUCESSO", fluxo, mensagem)
    
    def info(self, fluxo: str, mensagem: str) -> None:
        self._escrever("STATUS", fluxo, mensagem)

    def alerta(self, fluxo: str, mensagem: str) -> None:
        self._escrever("ALERTA", fluxo, mensagem)

    def erro(self, fluxo: str, mensagem: str) -> None:
        self._escrever("ERRO", fluxo, mensagem)