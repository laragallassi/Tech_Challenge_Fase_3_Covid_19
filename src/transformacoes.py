import pandas as pd

from src.config import (
    COR_RACA,
    RESTRICAO_CONTATO,
    SEXO,
    SIM_NAO,
    SITUACAO_DOMICILIO,
    SITUACAO_EMPRESTIMO,
    SITUACAO_INTERNACAO,
    UF_POR_CODIGO,
)


COLUNAS_SINTOMAS = ["B0011", "B0012", "B0014", "B0019", "B00111"]


def converter_booleano(serie: pd.Series) -> pd.Series:
    valores = serie.map(SIM_NAO)
    return valores.astype("boolean")


def criar_faixa_etaria(idade: pd.Series) -> pd.Series:
    return pd.cut(
        idade,
        bins=[-1, 17, 39, 59, float("inf")],
        labels=["0 a 17", "18 a 39", "40 a 59", "60 ou mais"],
    )


def transformar_lote(dados_brutos: pd.DataFrame, mes: int) -> pd.DataFrame:
    dados = dados_brutos.copy()
    for coluna in dados.columns:
        dados[coluna] = pd.to_numeric(dados[coluna], errors="coerce")

    resultado = pd.DataFrame(index=dados.index)
    resultado["ano_mes"] = f"2020-{mes:02d}"
    resultado["uf_codigo"] = dados["UF"].astype("Int64")
    resultado["uf"] = dados["UF"].map(UF_POR_CODIGO)
    resultado["situacao_domicilio"] = dados["V1022"].map(SITUACAO_DOMICILIO)
    resultado["idade"] = dados["A002"].astype("Int64")
    resultado["faixa_etaria"] = criar_faixa_etaria(dados["A002"])
    resultado["sexo"] = dados["A003"].map(SEXO)
    resultado["cor_raca"] = dados["A004"].map(COR_RACA)
    resultado["peso_pessoa"] = dados["V1032"].where(dados["V1032"] > 0)

    nomes_sintomas = {
        "B0011": "teve_febre",
        "B0012": "teve_tosse",
        "B0014": "teve_dificuldade_respirar",
        "B0019": "teve_fadiga",
        "B00111": "teve_perda_olfato_paladar",
    }
    for origem, destino in nomes_sintomas.items():
        resultado[destino] = converter_booleano(dados[origem])

    sintomas = resultado[list(nomes_sintomas.values())]
    resultado["teve_algum_sintoma"] = sintomas.eq(True).any(axis=1).where(sintomas.notna().any(axis=1), pd.NA).astype("boolean")
    resultado["buscou_atendimento"] = converter_booleano(dados["B002"])
    resultado["situacao_internacao"] = dados["B005"].map(SITUACAO_INTERNACAO)
    resultado["foi_internado"] = dados["B005"].map({1: True, 2: False}).astype("boolean")
    resultado["fez_teste"] = converter_booleano(dados["B008"])
    resultado["restricao_contato"] = dados["B011"].map(RESTRICAO_CONTATO)
    resultado["isolamento_intenso"] = dados["B011"].isin([3, 4]).where(dados["B011"].isin([1, 2, 3, 4]), pd.NA).astype("boolean")
    resultado["trabalhou"] = converter_booleano(dados["C001"])
    resultado["trabalho_remoto"] = converter_booleano(dados["C013"])
    resultado["auxilio_emergencial_reais"] = dados["D0053"].where(dados["D0053"] >= 0)
    resultado["recebeu_auxilio_emergencial"] = converter_booleano(dados["D0051"])
    resultado["situacao_emprestimo"] = dados["E001"].map(SITUACAO_EMPRESTIMO)
    resultado["solicitou_emprestimo"] = dados["E001"].isin([1, 2]).where(dados["E001"].isin([1, 2, 3]), pd.NA).astype("boolean")
    resultado["conseguiu_emprestimo"] = dados["E001"].map({1: True, 2: False}).astype("boolean")
    resultado["tem_mascaras"] = converter_booleano(dados["F002A3"])
    return resultado
