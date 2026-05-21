# 🤖 RPA Secovimed — Automação de Comprovantes de Pagamento

Robô de automação (RPA) desenvolvido para o processamento e anexação de comprovantes de pagamento da **Secovimed** no sistema **Imobiliar**, eliminando intervenções manuais e garantindo rastreabilidade completa das operações.

---

## Visão Geral

O RPA Secovimed automatiza o ciclo completo de recebimento, extração, identificação e anexação de comprovantes de pagamento mensais emitidos pela Secovimed. O processo opera sobre duas bases:

| Base | Identificação | Fornecedor | Taxa |
|------|--------------|------------|------|
| CR   | Crédito Real | 831        | 966  |
| CH   | Condor       | 5293       | 8837 |

---

## Funcionalidades

- **Fragmentação de PDF** — separa o arquivo mensal em comprovantes individuais por página
- **Extração de dados via parser** — extrai CNPJ, vencimento, valor, número do documento e competência de cada comprovante
- **Consulta ao banco de dados** — cruza os CNPJs extraídos com os lançamentos quitados no Imobiliar
- **Identificação de lançamentos** — localiza o lançamento correspondente pelo número do documento
- **Anexação automática** — vincula cada comprovante ao seu lançamento via webservice `CTAPAG_LANCAMENTO_ADICIONAR_IMAGEM`
- **Geração de relatório** — produz planilha Excel com o resumo de todas as operações
- **Logging estruturado** — registra todas as ações com nível (sucesso, alerta, erro)

---

## Estrutura do Projeto

```
Sicovimed - RPA/
│
├── main.py                         # Ponto de entrada — orquestra o fluxo completo
├── config.py                       # Carrega variáveis de ambiente e configurações
├── requirements.txt                # Dependências Python
├── .env                            # Variáveis de ambiente
│
├── entrada/
│   └── emails_brutos/              # PDFs brutos baixados dos e-mails
│
├── processados/                    # PDFs fragmentados, organizados por ano/mês/CNPJ
│
├── logs/
│   └── execucao.log                # Log de todas as execuções
│
└── src/
    ├── pdf/
    │   └── separador.py            # Fragmentação do PDF por página e extração de CNPJ
    │
    ├── extracao/
    │   ├── parser_comprov.py       # Parsing dos dados do comprovante (regex)
    │   ├── processador_comprov.py  # Comanda a leitura + extração + consulta ao banco
    │   ├── leitor_pdf.py           # Leitura do texto dos PDFs via pdfplumber
    │   ├── normalizador.py         # Normalização de strings
    │   └── relatorio.py            # Geração da planilha de resultados (Excel)
    │
    ├── banco/
    │   └── db_consulta.py          # Consultas ao banco PostgreSQL (Imobiliar)
    │
    ├── imobiliar/
    │   ├── cliente.py              # Cliente do webservice Imobiliar
    │   ├── service.py              # Chamadas de serviço (consulta de condomínio)
    │   └── anexador.py             # Anexação via CTAPAG_LANCAMENTO_ADICIONAR_IMAGEM
    │
    └── utils/
        ├── logger.py               # Logger estruturado com níveis
        └── log_tipos.py            # Tipos e constantes de log
```

---

## Instalação

Instale as dependências com:

```bash
pip install -r requirements.txt
```

| Pacote          | Uso                                    |
|-----------------|----------------------------------------|
| `pypdf`         | Leitura e escrita de PDFs              |
| `pdfplumber`    | Extração de texto estruturado dos PDFs |
| `openpyxl`      | Geração do relatório Excel             |
| `requests`      | Chamadas ao webservice Imobiliar       |
| `python-dotenv` | Carregamento de variáveis de ambiente  |
| `psycopg2`      | Conexão com o banco PostgreSQL         |

---

## Uso

Coloque o(s) PDF(s) de comprovantes na pasta configurada em `PASTA_ENTRADA` e execute:

```terminal:
python main.py
```

O robô irá:

1. Fragmentar cada PDF em comprovantes individuais
2. Extrair os dados de cada comprovante
3. Consultar os lançamentos correspondentes no banco
4. Anexar cada comprovante ao seu lançamento no Imobiliar
5. Gerar a planilha de resultados em `PASTA_SAIDA`

> Arquivos já processados são renomeados automaticamente com o prefixo `PROCESSADO -` para evitar reprocessamento.

---

## Fluxo de Execução

```
Início
  │
  ├─► 1. Fragmentação do PDF
  │       └─ Separa cada página em um arquivo individual
  │          Nomeia como: {CNPJ}_pag_{NNN}.pdf
  │          Salva em: PASTA_SAIDA/{ano}/{mês}/comprovantes/
  │
  ├─► 2. Extração de Dados (por comprovante)
  │       └─ CNPJ, Vencimento, Valor, Nº Documento, Competência
  │
  ├─► 3. Consulta ao Banco (em lote)
  │       └─ Localiza lançamentos quitados por CNPJ + competência
  │          Filtro por Fornecedor e Taxa (conforme base CR ou CH)
  │
  ├─► 4. Cruzamento e Anexação
  │       └─ Compara Nº Documento do comprovante com o do lançamento
  │          Chama webservice CTAPAG_LANCAMENTO_ADICIONAR_IMAGEM
  │
  └─► 5. Relatório
          └─ Planilha Excel com status de cada comprovante
```

### Webservice de Anexação

| Campo          | Tipo       | Descrição                                       |
|----------------|------------|-------------------------------------------------|
| `NumeroLancto` | Number(10) | Número identificador do lançamento no Imobiliar |
| `CodCategoria` | String     | `'CO'` = Comprovante                            |
| `UrlImagem`    | String     | URL pública do arquivo PDF do comprovante       |

---

## Logs e Relatórios

**Log de execução** — gerado em `logs/execucao.log` a cada execução, com três níveis:

| Nível   | Descrição                          |
|---------|------------------------------------|
| SUCESSO | Operação concluída com êxito       |
| ALERTA  | Situação que requer atenção manual |
| ERRO    | Falha que interrompeu a operação   |

**Relatório Excel** — gerado em `PASTA_SAIDA` ao final de cada execução, contendo:

- Total de comprovantes processados
- Total de anexações bem-sucedidas
- Detalhes das falhas: número do lançamento e motivo

O relatório deve ser enviado mensalmente para:

- `henrique.flor@creditoreal.com.br`
- `dpmedicinadotrabalho@creditoreal.com.br`