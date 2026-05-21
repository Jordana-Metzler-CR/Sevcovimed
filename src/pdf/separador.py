from pathlib import Path
from pypdf import PdfReader, PdfWriter
import pdfplumber
import re
from src.utils.logger import Logger


def _extrair_cnpj(texto: str) -> str | None:
    """
    Extrai o CNPJ do texto da página, cobrindo dois casos:
    """

    if not texto:
        return None

    # Caso 1: CNPJ completo sem interrupção
    match = re.search(r'\d{2}\.\d{3}\.\d{3}/\d{4}\s*-\s*\d{2}\b', texto)
    if match:
        cnpj = re.sub(r'\D', '', match.group(0))
        if len(cnpj) == 14:
            return cnpj

    # Caso 2: CNPJ com conteúdo intercalado entre o hífen e os 2 últimos dígitos
    prefixo = re.search(r'\d{2}\.\d{3}\.\d{3}/\d{4}-', texto)
    if prefixo:
        resto = texto[prefixo.end():]
        numeros = re.findall(r'\b(\d+)\b', resto)
        for num in numeros[:5]:  # olha só os 5 primeiros tokens
            if len(num) == 2:
                base = re.sub(r'\D', '', prefixo.group(0))  # 12 dígitos
                cnpj = base + num
                if len(cnpj) == 14:
                    return cnpj

    return None


def fragmentar_pdf_por_pagina(
    pasta_entrada: str | Path,
    pasta_saida: str | Path,
    Logger: Logger,
) -> list[Path]:
    """
    Lê cada PDF da pasta de entrada e salva cada página como um PDF individual
    na pasta de fragmentados.
    """
    pasta_entrada = Path(pasta_entrada)
    arquivos_gerados: list[Path] = []

    Logger.sucesso("Fragmentação PDF", f"Iniciando processamento em: {pasta_entrada}")

    if not pasta_entrada.exists():
        Logger.alerta("Fragmentação PDF", f"Pasta de entrada não encontrada: {pasta_entrada}")
        return arquivos_gerados

    try:
        for arquivo in pasta_entrada.iterdir():
            if not arquivo.is_file():
                continue

            if arquivo.suffix.lower() != ".pdf":
                continue

            if "PROCESSADO" in arquivo.name.upper():
                continue

            try:
                leitor = PdfReader(str(arquivo))

                if not leitor.pages:
                    Logger.alerta("Fragmentação PDF", f"PDF sem páginas: {arquivo.name}")
                    continue
                
                with pdfplumber.open(arquivo) as pdf:
                    texto_primeira = pdf.pages[0].extract_text()
                    texto_primeira = texto_primeira or ""
                    texto_primeira = " ".join(texto_primeira.split())

                    regex_mes_ano = r'folha de\s+([a-zç]+)\s+de\s+(\d{4})'
                    match_mes_ano = re.search(regex_mes_ano, texto_primeira, re.IGNORECASE)

                    if match_mes_ano:
                        mes = match_mes_ano.group(1).lower()
                        ano = match_mes_ano.group(2)
                    else:
                        Logger.alerta(
                            "Fragmentação PDF",
                            f"Mês/ano não encontrado no arquivo '{arquivo.name}'."
                        )
                        mes = "Mês não encontrado"
                        ano = "Ano não encontrado"

                    for indice, pagina in enumerate(leitor.pages, start=1):
                        escritor = PdfWriter()
                        escritor.add_page(pagina)
                        pagina_atual = pdf.pages[indice - 1]
                        texto = pagina_atual.extract_text()
                        texto = texto or ""
                        texto = " ".join(texto.split())  # normaliza

                        if not texto.strip():
                            Logger.alerta(
                                "Fragmentação PDF",
                                f"Texto não encontrado na página {indice} do arquivo '{arquivo.name}'."
                            )
                            nome_saida = f"SEM_TEXTO_pag_{indice:03}.pdf"

                        else:
                            cnpj = _extrair_cnpj(texto)

                            if cnpj:
                                nome_saida = f"{cnpj}_pag_{indice:03}.pdf"
                            else:
                                Logger.alerta(
                                    "Fragmentação PDF",
                                    f"CNPJ não encontrado na página {indice} do arquivo '{arquivo.name}'."
                                )
                                nome_saida = f"CNPJ_NAO_ENCONTRADO_pag_{indice:03}.pdf"

                        base_path = pasta_saida

                        destino = base_path / ano / mes / "comprovantes"
                        destino.mkdir(parents=True, exist_ok=True)

                        caminho_arquivo = destino / nome_saida

                        with open(caminho_arquivo, "wb") as arquivo_saida:
                            escritor.write(arquivo_saida)

                        arquivos_gerados.append(caminho_arquivo)

                novo_nome = arquivo.parent / f"PROCESSADO - {arquivo.name}"
                arquivo.rename(novo_nome)

                Logger.sucesso(
                    "Fragmentação PDF",
                    f"Arquivo '{arquivo.name}' fragmentado em {len(leitor.pages)} página(s).",
                )

            except Exception as e:
                Logger.erro("Fragmentação PDF", f"Erro ao processar '{arquivo.name}': {e}")

        Logger.sucesso(
            "Fragmentação PDF",
            f"Processamento finalizado. {len(arquivos_gerados)} arquivo(s) gerado(s).",
        )

        return arquivos_gerados

    except Exception as e:
        Logger.erro("Fragmentação PDF", f"Falha inesperada: {e}")
        raise