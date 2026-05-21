import psycopg2
from psycopg2.extras import RealDictCursor
from config import DB_CONFIG

# ─── Códigos por base ─────────────────────────────────────────────
CODIGOS_BASE = {
    "CR": {"codfornec": 831,  "codtaxa": 966},
    "CH": {"codfornec": 5293, "codtaxa": 8837},
}


def conectar():
    """Abre e retorna uma conexão com o banco."""
    try:
        return psycopg2.connect(**DB_CONFIG)
    except psycopg2.OperationalError as e:
        raise ConnectionError(f"Falha ao conectar no banco: {e}")


def obter_base() -> str:
    """
    Identifica a base do banco conectado consultando o nome do banco atual.
    """
    query = """
        SELECT
            CASE
                WHEN current_database() = 'credreal' THEN 'CR'
                ELSE 'CH'
            END AS base
    """
    conn = None
    try:
        conn = conectar()
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(query)
            row = cur.fetchone()
            return row["base"]
    except Exception as e:
        raise RuntimeError(f"Erro ao identificar base do banco: {e}")
    finally:
        if conn:
            conn.close()


def consultar_lancamentos_em_lote(
    cnpjs: list[str],
    competencia: str,
) -> dict[str, dict | None]:
   
    base = obter_base()

    if base not in CODIGOS_BASE:
        raise RuntimeError(f"Base '{base}' não mapeada em CODIGOS_BASE.")

    codfornec = CODIGOS_BASE[base]["codfornec"]
    codtaxa   = CODIGOS_BASE[base]["codtaxa"]

    query = """
        SELECT
            condom.cnpj,
            condom.codcondom,
            cta.nrlancto,
            CASE
                WHEN current_database() = 'credreal' THEN 'CR'
                ELSE 'CH'
            END AS base
        FROM cpag_rec cpag
        JOIN cta_pag cta         ON cta.nrlancto    = cpag.nrlancto
        JOIN ctapag_cond ctacond ON ctacond.nrlancto = cta.nrlancto
        JOIN condominio condom   ON condom.codcondom = ctacond.codcondom
        WHERE condom.cnpj      = ANY(%s::numeric[])
          AND cpag.competencia = %s
          AND cta.codfornec    = %s
          AND cpag.codtaxa     = %s
    """

    conn = None
    resultados = {}
    try:
        conn = conectar()
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(query, ([int(c) for c in cnpjs], competencia, codfornec, codtaxa))  # int() remove zeros à esquerda
            for row in cur.fetchall():
                resultados[str(row["cnpj"])] = dict(row)

        resultados_norm = {str(int(k)): v for k, v in resultados.items()}

        resultados = {}
        for cnpj in cnpjs:
            chave = str(int(cnpj))  # remove zeros à esquerda para bater com o banco
            match = resultados_norm.get(chave)
            resultados[cnpj] = match  # devolve indexado pelo CNPJ original (14 dígitos)

        return resultados

    except Exception as e:
        raise RuntimeError(f"Erro ao consultar lançamentos em lote: {e}")
    finally:
        if conn:
            conn.close()


def consultar_lancamento(cnpj: str, competencia: str) -> dict | None:
    """
    Busca o lançamento de um único CNPJ.
    Atalho para testes ou reprocessamentos pontuais.
    """
    resultado = consultar_lancamentos_em_lote([cnpj], competencia)
    return resultado.get(cnpj)


# ── Teste rápido: python db_consulta.py ──────────────────────────
if __name__ == "__main__":
    CNPJ_TESTE  = "01603063000103"  # substitua por um CNPJ real
    COMPETENCIA = "202411"

    print(f"Conectando em {DB_CONFIG['host']}:{DB_CONFIG['port']} / {DB_CONFIG['dbname']}...")

    base = obter_base()
    print(f"Base identificada: {base} (codfornec={CODIGOS_BASE[base]['codfornec']} | codtaxa={CODIGOS_BASE[base]['codtaxa']})")

    resultado = consultar_lancamento(CNPJ_TESTE, COMPETENCIA)

    if resultado:
        print(f"Encontrado: codcondom={resultado['codcondom']} | nrlancto={resultado['nrlancto']}")
    else:
        print("Nenhum lançamento encontrado.")