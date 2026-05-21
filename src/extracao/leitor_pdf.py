from pathlib import Path
import pdfplumber


def extrair_texto_pdf(caminho_pdf: str | Path) -> str:
    caminho_pdf = Path(caminho_pdf)

    textos_paginas = []

    with pdfplumber.open(caminho_pdf) as pdf:
        for pagina in pdf.pages:
            texto = pagina.extract_text()
            texto = texto or ""
            textos_paginas.append(texto)

    return "\n".join(textos_paginas)