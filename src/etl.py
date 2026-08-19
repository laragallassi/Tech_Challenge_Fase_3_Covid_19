import argparse
from pathlib import Path

import pandas as pd

from src.config import COLUNAS_BRUTAS, MESES_ANALISADOS, RAIZ_PROJETO
from src.transformacoes import transformar_lote


def caminho_arquivo(dados_dir: Path, mes: int) -> Path:
    return dados_dir / f"PNAD_COVID_{mes:02d}2020.zip"


def executar_etl(dados_dir: Path, saida: Path, tamanho_lote: int) -> int:
    saida.parent.mkdir(parents=True, exist_ok=True)
    if saida.exists():
        saida.unlink()

    total_linhas = 0
    primeira_gravacao = True
    for mes in MESES_ANALISADOS:
        arquivo = caminho_arquivo(dados_dir, mes)
        if not arquivo.exists():
            raise FileNotFoundError(f"Não encontrei o arquivo esperado: {arquivo}")
        for lote in pd.read_csv(
            arquivo,
            compression="zip",
            usecols=COLUNAS_BRUTAS,
            chunksize=tamanho_lote,
            low_memory=False,
        ):
            analitico = transformar_lote(lote, mes)
            analitico.to_csv(saida, index=False, mode="w" if primeira_gravacao else "a", header=primeira_gravacao)
            primeira_gravacao = False
            total_linhas += len(analitico)
    return total_linhas


def argumentos() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Prepara a camada analítica da PNAD-COVID.")
    parser.add_argument("--dados-dir", type=Path, default=RAIZ_PROJETO.parent / "Microdados")
    parser.add_argument("--saida", type=Path, default=RAIZ_PROJETO / "data" / "processed" / "pnad_covid_analitica.csv")
    parser.add_argument("--tamanho-lote", type=int, default=100_000)
    return parser.parse_args()


if __name__ == "__main__":
    opcoes = argumentos()
    linhas = executar_etl(opcoes.dados_dir, opcoes.saida, opcoes.tamanho_lote)
    print(f"Camada analítica concluída com {linhas:,} registros em {opcoes.saida}.")
