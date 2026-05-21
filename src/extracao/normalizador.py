def normalizar_texto(texto: str) -> str:
    texto = texto or ""
    texto = " ".join(texto.split())
    texto = texto.replace("-\n", "-")
    return texto