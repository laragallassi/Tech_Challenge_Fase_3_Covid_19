import argparse
from pathlib import Path

import pandas as pd

from src.config import RAIZ_PROJETO
from src.metricas import frequencia_sintomas, perfil_por_faixa_etaria, perfil_por_uf, resumo_mensal


def gerar(entrada: Path, diretorio_saida: Path) -> None:
    dados = pd.read_csv(entrada, low_memory=False)
    diretorio_saida.mkdir(parents=True, exist_ok=True)
    resumo_mensal(dados).to_csv(diretorio_saida / "resumo_mensal.csv", index=False)
    perfil_por_uf(dados).to_csv(diretorio_saida / "perfil_uf.csv", index=False)
    perfil_por_faixa_etaria(dados).to_csv(diretorio_saida / "perfil_faixa_etaria.csv", index=False)
    frequencia_sintomas(dados).to_csv(diretorio_saida / "frequencia_sintomas.csv", index=False)


def argumentos() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Gera indicadores agregados para análise e apresentação.")
    parser.add_argument("--entrada", type=Path, default=RAIZ_PROJETO / "data" / "processed" / "pnad_covid_analitica.csv")
    parser.add_argument("--diretorio-saida", type=Path, default=RAIZ_PROJETO / "data" / "exports")
    return parser.parse_args()


if __name__ == "__main__":
    opcoes = argumentos()
    gerar(opcoes.entrada, opcoes.diretorio_saida)
    print(f"Indicadores gravados em {opcoes.diretorio_saida}.")
