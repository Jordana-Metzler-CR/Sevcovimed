from src.pdf.separador import fragmentar_pdf_por_pagina
from src.extracao.processador_comprov import processar_comprovantes
from src.extracao.relatorio import gerar_planilha_resultados
from src.utils.logger import Logger
from config import PASTA_ENTRADA, PASTA_SAIDA


def main():
    logger = Logger()

    try:
        logger.info("Main", "Iniciando fluxo do RPA Secovimed")

        # ── 1. Fragmentação dos PDFs ──────────────────────────────
        arquivos_gerados = fragmentar_pdf_por_pagina(PASTA_ENTRADA, PASTA_SAIDA, logger)

        if not arquivos_gerados:
            logger.alerta("Main", "Nenhum comprovante foi gerado na fragmentação")
            return

        pasta_comprovantes = arquivos_gerados[0].parent

        # ── 2. Extração + consulta ao banco ───────────────────────
        # competencia, ano e mes_texto são detectados automaticamente dos PDFs
        resultados = processar_comprovantes(pasta_comprovantes, logger)

        if not resultados:
            logger.alerta("Main", "Nenhum comprovante foi processado")
            return

        # ── 3. Recupera ano e mes_texto do primeiro resultado válido
        primeiro_valido = next(
            (r for r in resultados if r.get("ano") and r.get("mes_texto")),
            None
        )

        if not primeiro_valido:
            logger.erro("Main", "Não foi possível identificar ano e mês dos comprovantes")
            return

        ano      = primeiro_valido["ano"]
        mes_texto = primeiro_valido["mes_texto"]

        # ── 4. Geração da planilha ────────────────────────────────
        caminho_planilha = gerar_planilha_resultados(resultados, ano, mes_texto)

        logger.sucesso("Main", f"Processo finalizado. Planilha gerada em: {caminho_planilha}")

    except Exception as e:
        logger.erro("Main", f"Erro inesperado no fluxo principal: {e}")


if __name__ == "__main__":
    main()