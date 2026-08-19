from collections.abc import Callable

import pandas as pd


def para_booleano(serie: pd.Series) -> pd.Series:
    if str(serie.dtype) == "boolean":
        return serie
    return serie.map({True: True, False: False, "True": True, "False": False, 1: True, 0: False}).astype("boolean")


def taxa_ponderada(
    dados: pd.DataFrame,
    coluna: str,
    filtro: Callable[[pd.DataFrame], pd.Series] | None = None,
) -> float:
    subconjunto = dados.loc[filtro(dados)].copy() if filtro else dados.copy()
    resposta = para_booleano(subconjunto[coluna])
    pesos = pd.to_numeric(subconjunto["peso_pessoa"], errors="coerce")
    validos = resposta.notna() & pesos.notna() & (pesos > 0)
    if not validos.any():
        return float("nan")
    return 100 * pesos.loc[validos & resposta.eq(True)].sum() / pesos.loc[validos].sum()


def populacao_ponderada(dados: pd.DataFrame, filtro: Callable[[pd.DataFrame], pd.Series] | None = None) -> float:
    subconjunto = dados.loc[filtro(dados)] if filtro else dados
    pesos = pd.to_numeric(subconjunto["peso_pessoa"], errors="coerce")
    return pesos[pesos > 0].sum()


def resumo_mensal(dados: pd.DataFrame) -> pd.DataFrame:
    linhas = []
    definicoes = {
        "Pessoas com algum sintoma": ("teve_algum_sintoma", None),
        "Pessoas com sintomas que buscaram atendimento": ("buscou_atendimento", lambda quadro: para_booleano(quadro["teve_algum_sintoma"]).eq(True)),
        "Internação entre atendidos": ("foi_internado", None),
        "Pessoas que fizeram teste": ("fez_teste", None),
        "Isolamento intenso": ("isolamento_intenso", None),
        "Pessoas de 18+ que trabalharam": ("trabalhou", lambda quadro: quadro["idade"] >= 18),
        "Trabalho remoto entre quem trabalhou": ("trabalho_remoto", lambda quadro: para_booleano(quadro["trabalhou"]).eq(True)),
        "Pessoas em domicílios com auxílio emergencial": ("recebeu_auxilio_emergencial", None),
        "Pessoas em domicílios que solicitaram empréstimo": ("solicitou_emprestimo", None),
        "Pessoas em domicílios com máscaras": ("tem_mascaras", None),
    }
    for mes, quadro in dados.groupby("ano_mes", sort=True):
        linha = {"ano_mes": mes, "populacao_estimada": populacao_ponderada(quadro)}
        for nome, (coluna, filtro) in definicoes.items():
            linha[nome] = taxa_ponderada(quadro, coluna, filtro)
        linhas.append(linha)
    return pd.DataFrame(linhas).round(2)


def perfil_por_uf(dados: pd.DataFrame) -> pd.DataFrame:
    linhas = []
    for (mes, uf), quadro in dados.groupby(["ano_mes", "uf"], dropna=True, sort=True):
        linhas.append(
            {
                "ano_mes": mes,
                "uf": uf,
                "populacao_estimada": populacao_ponderada(quadro),
                "sintomas_pct": taxa_ponderada(quadro, "teve_algum_sintoma"),
                "atendimento_pct": taxa_ponderada(quadro, "buscou_atendimento", lambda tabela: para_booleano(tabela["teve_algum_sintoma"]).eq(True)),
                "teste_pct": taxa_ponderada(quadro, "fez_teste"),
                "isolamento_intenso_pct": taxa_ponderada(quadro, "isolamento_intenso"),
                "sem_mascaras_pct": 100 - taxa_ponderada(quadro, "tem_mascaras"),
            }
        )
    return pd.DataFrame(linhas).round(2)


def perfil_por_faixa_etaria(dados: pd.DataFrame) -> pd.DataFrame:
    linhas = []
    for (mes, faixa), quadro in dados.groupby(["ano_mes", "faixa_etaria"], observed=False, dropna=True, sort=True):
        linhas.append(
            {
                "ano_mes": mes,
                "faixa_etaria": faixa,
                "populacao_estimada": populacao_ponderada(quadro),
                "sintomas_pct": taxa_ponderada(quadro, "teve_algum_sintoma"),
                "atendimento_pct": taxa_ponderada(quadro, "buscou_atendimento", lambda tabela: para_booleano(tabela["teve_algum_sintoma"]).eq(True)),
                "internacao_pct": taxa_ponderada(quadro, "foi_internado"),
                "teste_pct": taxa_ponderada(quadro, "fez_teste"),
            }
        )
    return pd.DataFrame(linhas).round(2)


def frequencia_sintomas(dados: pd.DataFrame) -> pd.DataFrame:
    nomes = {
        "teve_febre": "Febre",
        "teve_tosse": "Tosse",
        "teve_dificuldade_respirar": "Dificuldade para respirar",
        "teve_fadiga": "Fadiga",
        "teve_perda_olfato_paladar": "Perda de olfato ou paladar",
    }
    linhas = []
    for mes, quadro in dados.groupby("ano_mes", sort=True):
        for coluna, nome in nomes.items():
            linhas.append({"ano_mes": mes, "sintoma": nome, "percentual": taxa_ponderada(quadro, coluna)})
    return pd.DataFrame(linhas).round(2)
