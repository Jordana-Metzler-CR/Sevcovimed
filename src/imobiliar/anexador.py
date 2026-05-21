from src.imobiliar.service import anexar_comprovante

def processar_anexos(resultados):
    resultados_atualizados = []

    for r in resultados:
        numero = r.get("numero_lancto")
        arquivo = r.get("arquivo")

        if numero and arquivo:
            sucesso, retorno = anexar_comprovante(numero, arquivo)

            r["status_anexo"] = "OK" if sucesso else "ERRO"
            r["log_anexo"] = str(retorno)
        else:
            r["status_anexo"] = "IGNORADO"
            r["log_anexo"] = "Sem número ou arquivo"

        resultados_atualizados.append(r)

    return resultados_atualizados