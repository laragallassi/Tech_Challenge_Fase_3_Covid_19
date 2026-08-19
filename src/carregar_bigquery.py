import argparse
from pathlib import Path

from src.config import RAIZ_PROJETO


ESQUEMA = [
    ("ano_mes", "STRING"), ("uf_codigo", "INTEGER"), ("uf", "STRING"),
    ("situacao_domicilio", "STRING"), ("idade", "INTEGER"), ("faixa_etaria", "STRING"),
    ("sexo", "STRING"), ("cor_raca", "STRING"), ("peso_pessoa", "FLOAT"),
    ("teve_febre", "BOOLEAN"), ("teve_tosse", "BOOLEAN"),
    ("teve_dificuldade_respirar", "BOOLEAN"), ("teve_fadiga", "BOOLEAN"),
    ("teve_perda_olfato_paladar", "BOOLEAN"), ("teve_algum_sintoma", "BOOLEAN"),
    ("buscou_atendimento", "BOOLEAN"), ("situacao_internacao", "STRING"),
    ("foi_internado", "BOOLEAN"), ("fez_teste", "BOOLEAN"),
    ("restricao_contato", "STRING"), ("isolamento_intenso", "BOOLEAN"),
    ("trabalhou", "BOOLEAN"), ("trabalho_remoto", "BOOLEAN"),
    ("auxilio_emergencial_reais", "FLOAT"), ("recebeu_auxilio_emergencial", "BOOLEAN"),
    ("situacao_emprestimo", "STRING"), ("solicitou_emprestimo", "BOOLEAN"),
    ("conseguiu_emprestimo", "BOOLEAN"), ("tem_mascaras", "BOOLEAN"),
]


def carregar(arquivo: Path, projeto: str, dataset: str, tabela: str, localizacao: str) -> None:
    try:
        from google.cloud import bigquery
    except ImportError as erro:
        raise RuntimeError("Instale as dependências com pip install -r requirements.txt.") from erro

    cliente = bigquery.Client(project=projeto)
    referencia_dataset = bigquery.Dataset(f"{projeto}.{dataset}")
    referencia_dataset.location = localizacao
    cliente.create_dataset(referencia_dataset, exists_ok=True)
    referencia_tabela = f"{projeto}.{dataset}.{tabela}"
    configuracao = bigquery.LoadJobConfig(
        schema=[bigquery.SchemaField(nome, tipo) for nome, tipo in ESQUEMA],
        source_format=bigquery.SourceFormat.CSV,
        skip_leading_rows=1,
        write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
    )
    with arquivo.open("rb") as fonte:
        trabalho = cliente.load_table_from_file(fonte, referencia_tabela, job_config=configuracao, location=localizacao)
    trabalho.result()
    print(f"Tabela {referencia_tabela} carregada com {cliente.get_table(referencia_tabela).num_rows:,} registros.")


def argumentos() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Carrega a camada analítica no BigQuery.")
    parser.add_argument("--projeto", required=True)
    parser.add_argument("--dataset", default="pnad_covid")
    parser.add_argument("--tabela", default="analitica")
    parser.add_argument("--localizacao", default="US")
    parser.add_argument("--arquivo", type=Path, default=RAIZ_PROJETO / "data" / "processed" / "pnad_covid_analitica.csv")
    return parser.parse_args()


if __name__ == "__main__":
    opcoes = argumentos()
    carregar(opcoes.arquivo, opcoes.projeto, opcoes.dataset, opcoes.tabela, opcoes.localizacao)
