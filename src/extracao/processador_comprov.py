from pathlib import Path
from src.extracao.leitor_pdf import extrair_texto_pdf
from src.extracao.normalizador import normalizar_texto
from src.extracao.parser_comprov import extrair_dados_comprovante
from src.utils.logger import Logger
from src.banco.db_consulta import consultar_lancamentos_em_lote


def processar_comprovantes(pasta_comprovantes: str | Path, logger: Logger) -> list[dict]:
    pasta_comprovantes = Path(pasta_comprovantes)
    resultados = []
    competencia = None

    logger.alerta("Processamento", f"Iniciando processamento de comprovantes na pasta: {pasta_comprovantes}")

    # ── 1. Extração de dados dos PDFs ────────────────────────────
    for arquivo in sorted(pasta_comprovantes.iterdir()):
        if not arquivo.is_file() or arquivo.suffix.lower() != ".pdf":
            continue

        try:
            texto = extrair_texto_pdf(arquivo)
            texto_limpo = normalizar_texto(texto)
            dados = extrair_dados_comprovante(texto_limpo)
            dados["arquivo"]   = arquivo.name
            dados["codcondom"] = None
            dados["nrlancto"]  = None
            dados["base"]      = None
            resultados.append(dados)

            # Captura competência do primeiro comprovante que tiver
            if not competencia and dados.get("competencia"):
                competencia = dados["competencia"]
                logger.info("Processamento", f"Competência identificada: {competencia}")

        except Exception as e:
            logger.erro("Processamento", f"Erro ao processar o arquivo: {arquivo.name} — {e}")
            resultados.append({
                "arquivo":          arquivo.name,
                "cnpj":             None,
                "competencia":      None,
                "mes_texto":        None,
                "ano":              None,
                "vencimento":       None,
                "valor":            None,
                "numero_documento": None,
                "codcondom":        None,
                "nrlancto":         None,
                "base":             None,
                "status":           "Erro",
                "log":              f"Exceção ao processar arquivo: {e}",
            })
            continue

    logger.sucesso("Processamento", f"Processamento concluído. Total de comprovantes extraídos: {len(resultados)}")

    # ── 2. Consulta ao banco em lote ─────────────────────────────
    if not competencia:
        logger.erro("Banco", "Competência não identificada — consulta ao banco cancelada.")
        return resultados

    cnpjs_validos = [r["cnpj"] for r in resultados if r.get("cnpj")]

    if not cnpjs_validos:
        logger.alerta("Banco", "Nenhum CNPJ válido para consultar.")
        return resultados

    logger.alerta("Banco", f"Consultando {len(cnpjs_validos)} CNPJ(s) — competência: {competencia}")

    try:
        lancamentos = consultar_lancamentos_em_lote(cnpjs_validos, competencia)
    except RuntimeError as e:
        logger.erro("Banco", f"Falha na consulta em lote: {e}")
        return resultados

    # ── 3. Cruzamento CNPJ → codcondom + nrlancto ────────────────
    encontrados = 0
    for r in resultados:
        cnpj = r.get("cnpj")
        if not cnpj:
            continue

        lancamento = lancamentos.get(cnpj)

        if lancamento:
            r["codcondom"] = lancamento["codcondom"]
            r["nrlancto"]  = lancamento["nrlancto"]
            r["base"]      = lancamento["base"]
            encontrados += 1
        else:
            logger.alerta("Comprovantes", f"CNPJ {cnpj} não encontrado — ação manual necessária.")

    logger.sucesso("Comprovantes", f"{encontrados}/{len(cnpjs_validos)} lançamento(s) encontrado(s).")

    return resultados