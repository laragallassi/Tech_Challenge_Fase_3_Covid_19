from pathlib import Path
import sys

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Monitor PNAD-COVID", page_icon="🏥", layout="wide")

RAIZ_PROJETO = Path(__file__).resolve().parents[1]
if str(RAIZ_PROJETO) not in sys.path:
    sys.path.insert(0, str(RAIZ_PROJETO))

from src.metricas import taxa_ponderada


CAMINHO_ANALITICO = RAIZ_PROJETO / "data" / "processed" / "pnad_covid_analitica.csv"
DIRETORIO_PUBLICO = RAIZ_PROJETO / "data" / "public"
ARQUIVOS_PUBLICOS = (
    "resumo_mensal.csv",
    "perfil_uf.csv",
    "perfil_faixa_etaria.csv",
    "frequencia_sintomas.csv",
)


@st.cache_data
def carregar_csv(caminho: str) -> pd.DataFrame:
    return pd.read_csv(caminho, low_memory=False)


def percentual(valor: float) -> str:
    return "Sem resposta" if pd.isna(valor) else f"{valor:.1f}%"


def media_ponderada_agregada(dados: pd.DataFrame, coluna: str) -> float:
    valores = pd.to_numeric(dados[coluna], errors="coerce")
    pesos = pd.to_numeric(dados["populacao_estimada"], errors="coerce")
    validos = valores.notna() & pesos.notna() & (pesos > 0)
    if not validos.any():
        return float("nan")
    return (valores.loc[validos] * pesos.loc[validos]).sum() / pesos.loc[validos].sum()


def evolucao_publica(perfil_uf: pd.DataFrame, meses: list[str], ufs: list[str]) -> pd.DataFrame:
    recorte = perfil_uf[perfil_uf["ano_mes"].isin(meses) & perfil_uf["uf"].isin(ufs)]
    linhas = []
    for mes, quadro in recorte.groupby("ano_mes", sort=True):
        linhas.extend([
            {"Mês": mes, "Indicador": "Algum sintoma", "Percentual": media_ponderada_agregada(quadro, "sintomas_pct")},
            {"Mês": mes, "Indicador": "Fez teste", "Percentual": media_ponderada_agregada(quadro, "teste_pct")},
            {"Mês": mes, "Indicador": "Isolamento intenso", "Percentual": media_ponderada_agregada(quadro, "isolamento_intenso_pct")},
        ])
    return pd.DataFrame(linhas)


def exibir_cabecalho(modo: str) -> None:
    st.title("Monitor de preparação hospitalar - PNAD-COVID")
    st.caption("Dados do IBGE | Setembro a novembro de 2020 | Estimativas ponderadas pelo peso da pessoa")
    if modo == "publicacao":
        st.info("Modo de publicação: este painel usa indicadores agregados versionados no repositório. Os microdados e a camada analítica completa não são enviados ao GitHub.")


def exibir_modo_completo() -> None:
    dados = carregar_csv(str(CAMINHO_ANALITICO))
    meses = sorted(dados["ano_mes"].dropna().unique().tolist())
    ufs = sorted(dados["uf"].dropna().unique().tolist())

    st.sidebar.header("Filtros")
    meses_selecionados = st.sidebar.multiselect("Meses", meses, default=meses)
    ufs_selecionadas = st.sidebar.multiselect("Unidades da Federação", ufs, default=ufs)
    idade_minima, idade_maxima = st.sidebar.slider("Faixa de idade", 0, 100, (0, 100))
    filtrado = dados[
        dados["ano_mes"].isin(meses_selecionados)
        & dados["uf"].isin(ufs_selecionadas)
        & dados["idade"].between(idade_minima, idade_maxima)
    ].copy()
    if filtrado.empty:
        st.info("Nenhum registro atende aos filtros escolhidos.")
        st.stop()

    mes_referencia = max(meses_selecionados)
    referencia = filtrado[filtrado["ano_mes"] == mes_referencia]
    populacao = pd.to_numeric(referencia["peso_pessoa"], errors="coerce").clip(lower=0).sum()
    colunas = st.columns(5)
    colunas[0].metric(f"População estimada ({mes_referencia})", f"{populacao / 1_000_000:.1f} mi")
    colunas[1].metric("Algum sintoma", percentual(taxa_ponderada(referencia, "teve_algum_sintoma")))
    colunas[2].metric("Fez teste", percentual(taxa_ponderada(referencia, "fez_teste")))
    colunas[3].metric("Isolamento intenso", percentual(taxa_ponderada(referencia, "isolamento_intenso")))
    colunas[4].metric("Domicílio com máscaras", percentual(taxa_ponderada(referencia, "tem_mascaras")))

    linhas = []
    for mes, quadro in filtrado.groupby("ano_mes", sort=True):
        linhas.extend([
            {"Mês": mes, "Indicador": "Algum sintoma", "Percentual": taxa_ponderada(quadro, "teve_algum_sintoma")},
            {"Mês": mes, "Indicador": "Fez teste", "Percentual": taxa_ponderada(quadro, "fez_teste")},
            {"Mês": mes, "Indicador": "Isolamento intenso", "Percentual": taxa_ponderada(quadro, "isolamento_intenso")},
        ])
    exibir_graficos(pd.DataFrame(linhas), referencia, "teve_algum_sintoma", "fez_teste", "tem_mascaras", modo_completo=True)
    st.download_button("Baixar recorte filtrado em CSV", filtrado.to_csv(index=False).encode("utf-8"), "recorte_pnad_covid.csv", "text/csv")


def exibir_modo_publicacao() -> None:
    resumo = carregar_csv(str(DIRETORIO_PUBLICO / "resumo_mensal.csv"))
    perfil_uf = carregar_csv(str(DIRETORIO_PUBLICO / "perfil_uf.csv"))
    perfil_faixa = carregar_csv(str(DIRETORIO_PUBLICO / "perfil_faixa_etaria.csv"))
    frequencia_sintomas = carregar_csv(str(DIRETORIO_PUBLICO / "frequencia_sintomas.csv"))
    meses = sorted(resumo["ano_mes"].dropna().unique().tolist())
    ufs = sorted(perfil_uf["uf"].dropna().unique().tolist())

    st.sidebar.header("Filtros")
    meses_selecionados = st.sidebar.multiselect("Meses", meses, default=meses)
    ufs_selecionadas = st.sidebar.multiselect("Unidades da Federação", ufs, default=ufs)
    st.sidebar.caption("Os filtros deste modo usam indicadores agregados. Para filtros individuais por idade, eu executo o app localmente após o ETL ou uso a tabela no BigQuery.")
    if not meses_selecionados or not ufs_selecionadas:
        st.info("Selecione pelo menos um mês e uma UF.")
        st.stop()

    mes_referencia = max(meses_selecionados)
    referencia = perfil_uf[(perfil_uf["ano_mes"] == mes_referencia) & perfil_uf["uf"].isin(ufs_selecionadas)]
    populacao = pd.to_numeric(referencia["populacao_estimada"], errors="coerce").sum()
    taxa_sintomas = media_ponderada_agregada(referencia, "sintomas_pct")
    taxa_teste = media_ponderada_agregada(referencia, "teste_pct")
    taxa_isolamento = media_ponderada_agregada(referencia, "isolamento_intenso_pct")
    taxa_mascaras = 100 - media_ponderada_agregada(referencia, "sem_mascaras_pct")
    colunas = st.columns(5)
    colunas[0].metric(f"População estimada ({mes_referencia})", f"{populacao / 1_000_000:.1f} mi")
    colunas[1].metric("Algum sintoma", percentual(taxa_sintomas))
    colunas[2].metric("Fez teste", percentual(taxa_teste))
    colunas[3].metric("Isolamento intenso", percentual(taxa_isolamento))
    colunas[4].metric("Domicílio com máscaras", percentual(taxa_mascaras))

    evolucao = evolucao_publica(perfil_uf, meses_selecionados, ufs_selecionadas)
    exibir_graficos(evolucao, referencia, "sintomas_pct", "teste_pct", "sem_mascaras_pct", modo_completo=False)
    if len(ufs_selecionadas) == len(ufs):
        st.subheader("Risco por faixa etária no Brasil")
        idade = perfil_faixa[perfil_faixa["ano_mes"] == mes_referencia]
        st.plotly_chart(px.bar(idade, x="faixa_etaria", y="internacao_pct", text="internacao_pct", labels={"faixa_etaria": "Faixa etária", "internacao_pct": "Internação entre respostas elegíveis (%)"}, range_y=[0, max(25, idade["internacao_pct"].max() + 3)]), use_container_width=True)
        st.subheader("Frequência de sintomas no Brasil")
        sintomas = frequencia_sintomas[frequencia_sintomas["ano_mes"].isin(meses_selecionados)]
        st.plotly_chart(px.bar(sintomas, x="sintoma", y="percentual", color="ano_mes", barmode="group", labels={"sintoma": "Sintoma", "percentual": "Pessoas com o sintoma (%)", "ano_mes": "Mês"}), use_container_width=True)


def exibir_graficos(evolucao: pd.DataFrame, referencia: pd.DataFrame, coluna_sintoma: str, coluna_teste: str, coluna_mascaras: str, modo_completo: bool) -> None:
    st.subheader("Evolução mensal dos indicadores")
    st.plotly_chart(px.line(evolucao, x="Mês", y="Percentual", color="Indicador", markers=True, range_y=[0, 100]), use_container_width=True)
    st.subheader("Sinais para priorização territorial")
    if modo_completo:
        linhas = []
        for uf, quadro in referencia.groupby("uf", sort=True):
            linhas.append({
                "uf": uf,
                "Sintomas (%)": taxa_ponderada(quadro, coluna_sintoma),
                "Teste (%)": taxa_ponderada(quadro, coluna_teste),
                "Sem máscaras (%)": 100 - taxa_ponderada(quadro, coluna_mascaras),
            })
        painel_uf = pd.DataFrame(linhas)
    else:
        painel_uf = referencia.copy()
        painel_uf["Sintomas (%)"] = pd.to_numeric(painel_uf[coluna_sintoma], errors="coerce")
        painel_uf["Teste (%)"] = pd.to_numeric(painel_uf[coluna_teste], errors="coerce")
        painel_uf["Sem máscaras (%)"] = pd.to_numeric(painel_uf[coluna_mascaras], errors="coerce")
    painel_uf = painel_uf.sort_values("Sintomas (%)", ascending=False)
    st.plotly_chart(px.bar(painel_uf, x="uf", y="Sintomas (%)", color="Sem máscaras (%)", color_continuous_scale="OrRd", labels={"uf": "UF"}), use_container_width=True)
    st.subheader("Leitura operacional")
    st.write("Use os filtros para identificar territórios com maior presença de sintomas, menor testagem e menor disponibilidade de máscaras. Os resultados descrevem a população pesquisada e apoiam planejamento; não estimam diagnóstico clínico individual.")


if CAMINHO_ANALITICO.exists():
    exibir_cabecalho("completo")
    exibir_modo_completo()
elif all((DIRETORIO_PUBLICO / nome).exists() for nome in ARQUIVOS_PUBLICOS):
    exibir_cabecalho("publicacao")
    exibir_modo_publicacao()
else:
    exibir_cabecalho("publicacao")
    st.error("Não encontrei nem a camada analítica local nem os indicadores públicos. Execute o ETL e a geração de métricas conforme o README.")
