from pathlib import Path
from src.extracao.leitor_pdf import extrair_texto_pdf
from src.extracao.normalizador import normalizar_texto
from src.extracao.parser_comprov import extrair_mes_ano
from src.extracao.processador_comprov import processar_comprovantes
from src.extracao.relatorio import gerar_planilha_resultados
from src.utils.logger import Logger

pasta_comprovantes = Path(r"C:\Users\jordana.metzler\Documents\Processados Secovimed\2024\novembro\comprovantes")

logger = Logger()

# pega o primeiro pdf da pasta para descobrir ano e mês
primeiro_pdf = next(pasta_comprovantes.glob("*.pdf"))

texto = extrair_texto_pdf(primeiro_pdf)
texto_limpo = normalizar_texto(texto)

ano, mes = extrair_mes_ano(texto_limpo)

resultados = processar_comprovantes(pasta_comprovantes)

caminho = gerar_planilha_resultados(
    resultados,
    ano,
    mes
)

print(f"Planilha gerada em: {caminho}")