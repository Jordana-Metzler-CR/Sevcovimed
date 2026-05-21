from logging import log
import re

def extrair_cnpj(texto: str) -> str | None:

    if not texto:
        return None

    # Caso 1: CNPJ inteiro na mesma linha (com ou sem espaço ao redor do hífen)
    match = re.search(r'\d{2}\.\d{3}\.\d{3}/\d{4}\s*-\s*\d{2}\b', texto)
    if match:
        cnpj = re.sub(r'\D', '', match.group(0))
        if len(cnpj) == 14:
            return cnpj

    # Caso 2: CNPJ quebrado pelo layout do PDF
    prefixo = re.search(r'\d{2}\.\d{3}\.\d{3}/\d{4}-', texto)
    if prefixo:
        resto = texto[prefixo.end():]
        numeros = re.findall(r'\b(\d+)\b', resto)
        for num in numeros[:5]:
            if len(num) == 2:
                base = re.sub(r'\D', '', prefixo.group(0))  # 12 dígitos
                cnpj = base + num
                if len(cnpj) == 14:
                    return cnpj

    return None

def extrair_vencimento(texto: str) -> str | None:
    
    if not texto:
        return None
    
    bloco = re.search(
        r'vencimento(.*?)código administradora',
        texto,        
        re.IGNORECASE
    )
    
    if not bloco:
        return None
    
    trecho = bloco.group(1)
    data = re.search(r'\d{2}/\d{2}/\d{4}', trecho)
    
    if data:
        return data.group(0)

    return None

def extrair_Ndocumento(texto: str) -> str | None:
    
    if not texto:
        return None
    
    bloco = re.search(
    r'código administradora(.*?)mês de referência',
    texto,
    re.IGNORECASE
   )
    if not bloco:
        return None
    
    trecho = bloco.group(1)
    numero = re.findall(r'\d+', trecho)
    
    if len(numero) >= 2:
        return numero[1]  # Retorna o segundo número encontrado, que é o número do documento
    
    return None
    

def extrair_valor(texto: str) -> str | None:

    if not texto:
        return None

    match = re.search(
        r'valor\s+documento\s*([\d\.]+,\d{2})',
        texto,
        re.IGNORECASE
    )

    if match:
        return match.group(1)

    return None

def extrair_mes_ano(texto: str) -> tuple[str | None, str | None]:
    if not texto:
        return None, None

    match = re.search(
        r'folha de\s+([a-zç]+)\s+de\s+(\d{4})',
        texto,
        re.IGNORECASE
    )

    if match:
        mes = match.group(1).lower()
        ano = match.group(2)
        return ano, mes

    return None, None


MESES_PT = {
    "janeiro": "01", "fevereiro": "02", "março": "03",    "abril": "04",
    "maio":    "05", "junho":     "06", "julho": "07",    "agosto": "08",
    "setembro":"09", "outubro":   "10", "novembro": "11", "dezembro": "12",
}

def extrair_competencia(texto: str) -> str | None:
    """
    Extrai a competência no formato AAAAMM a partir do texto do comprovante.
    Ex: 'folha de novembro de 2024' → '202411'
    """
    ano, mes = extrair_mes_ano(texto)

    if not ano or not mes:
        return None

    numero_mes = MESES_PT.get(mes.lower())
    if not numero_mes:
        return None

    return f"{ano}{numero_mes}"

def extrair_dados_comprovante(texto: str) -> dict:

    cnpj = extrair_cnpj(texto)
    vencimento = extrair_vencimento(texto)
    valor = extrair_valor(texto)
    numero_documento = extrair_Ndocumento(texto)
    ano, mes_texto = extrair_mes_ano(texto)
    competencia = extrair_competencia(texto)

    faltantes = []

    if not cnpj:
        faltantes.append("cnpj")
    if not vencimento:
        faltantes.append("vencimento")
    if not valor:
        faltantes.append("valor")
    if not numero_documento:
        faltantes.append("numero_documento")

    if not faltantes:
        status = "Sucesso"
        log ="Extração - Dados extraídos com sucesso"
    else:
        status = "Incompleto"
        log = (f"Extração - Dados extraídos com campos faltantes: {', '.join(faltantes)}")
        
    return {
        "cnpj": cnpj,
        "competencia": competencia,
        "mes_texto": mes_texto,
        "ano": ano,      
        "vencimento": vencimento,
        "valor": valor,
        "numero_documento": numero_documento,
        "status": status,
        "log": log
    }