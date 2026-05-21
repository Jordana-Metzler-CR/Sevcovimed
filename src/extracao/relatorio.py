from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font
import os
from config import PASTA_SAIDA
from datetime import datetime



def gerar_planilha_resultados(resultado, ano, mes) -> Path:
    pasta_saida = PASTA_SAIDA
    pasta_saida.mkdir(parents=True, exist_ok=True)

    nome_arquivo = f"{ano}_{mes}.xlsx"
    caminho_arquivo = pasta_saida / nome_arquivo

    planilha = Workbook()
    aba = planilha.active
    aba.title = "Resultados"

    # Cabeçalho
    aba["A1"] = "Execução"
    aba["B1"] = "CNPJ"
    aba["C1"] = "Valor"
    aba["D1"] = "Vencimento"
    aba["E1"] = "Numero Documento"
    aba["F1"] = "Status"
    aba["G1"] = "Mensagem"

    linha = 2

    total     = len(resultado)
    sucesso   = sum(1 for r in resultado if r.get("status") == "Sucesso")
    erros     = sum(1 for r in resultado if r.get("status") == "Erro")
    incompletos = total - sucesso - erros

    for item in resultado:
        aba[f"A{linha}"] = datetime.now().strftime("%d/%m/%Y")
        aba[f"B{linha}"] = item.get("cnpj")
        aba[f"C{linha}"] = item.get("valor")
        aba[f"D{linha}"] = item.get("vencimento")
        aba[f"E{linha}"] = item.get("numero_documento")
        aba[f"F{linha}"] = item.get("status")
        aba[f"G{linha}"] = item.get("log")

        linha += 1

    # ── Resumo ao final da planilha ──────────────────────────────
    alinhamento = Alignment(horizontal="left", vertical="center")
    negrito = Font(bold=True)

    resumo = [
        ("Total Processados", total),
        ("Sucesso",           sucesso),
        ("Incompletos",       incompletos),
        ("Erros",             erros),
    ]

    linha += 1  # linha em branco de separação
    for label, valor in resumo:
        linha += 1
        celula_label = aba[f"F{linha}"]
        celula_valor = aba[f"G{linha}"]

        celula_label.value     = label
        celula_label.font      = negrito
        celula_label.alignment = alinhamento

        celula_valor.value     = valor
        celula_valor.alignment = alinhamento

    for coluna in aba.columns:
        tamanho_maximo = 0
        letra_coluna = coluna[0].column_letter

        for celula in coluna:
            if celula.value:
                tamanho_maximo = max(tamanho_maximo, len(str(celula.value)))

                aba.column_dimensions[letra_coluna].width = tamanho_maximo + 2

    planilha.save(caminho_arquivo)
    os.startfile(caminho_arquivo)

    return caminho_arquivo