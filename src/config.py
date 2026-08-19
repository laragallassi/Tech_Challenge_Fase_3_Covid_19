from pathlib import Path


RAIZ_PROJETO = Path(__file__).resolve().parents[1]
MESES_ANALISADOS = (9, 10, 11)

COLUNAS_BRUTAS = [
    "UF",
    "V1022",
    "V1032",
    "A002",
    "A003",
    "A004",
    "B0011",
    "B0012",
    "B0014",
    "B0019",
    "B00111",
    "B002",
    "B005",
    "B008",
    "B011",
    "C001",
    "C013",
    "D0051",
    "D0053",
    "E001",
    "F002A3",
]

UF_POR_CODIGO = {
    11: "Rondônia", 12: "Acre", 13: "Amazonas", 14: "Roraima", 15: "Pará",
    16: "Amapá", 17: "Tocantins", 21: "Maranhão", 22: "Piauí", 23: "Ceará",
    24: "Rio Grande do Norte", 25: "Paraíba", 26: "Pernambuco", 27: "Alagoas",
    28: "Sergipe", 29: "Bahia", 31: "Minas Gerais", 32: "Espírito Santo",
    33: "Rio de Janeiro", 35: "São Paulo", 41: "Paraná", 42: "Santa Catarina",
    43: "Rio Grande do Sul", 50: "Mato Grosso do Sul", 51: "Mato Grosso",
    52: "Goiás", 53: "Distrito Federal",
}

SITUACAO_DOMICILIO = {1: "Urbana", 2: "Rural"}
SEXO = {1: "Homem", 2: "Mulher"}
COR_RACA = {
    1: "Branca", 2: "Preta", 3: "Amarela", 4: "Parda", 5: "Indígena", 9: "Ignorado",
}
SIM_NAO = {1: True, 2: False}
RESTRICAO_CONTATO = {
    1: "Sem restrição",
    2: "Reduziu contato",
    3: "Saiu somente para necessidade básica",
    4: "Ficou rigorosamente em casa",
    9: "Ignorado",
}
SITUACAO_INTERNACAO = {1: "Sim", 2: "Não", 3: "Não foi atendido", 9: "Ignorado"}
SITUACAO_EMPRESTIMO = {
    1: "Solicitou e conseguiu",
    2: "Solicitou e não conseguiu",
    3: "Não solicitou",
}

QUESTOES_SELECIONADAS = [
    ("UF", "Unidade da Federação", "Perfil territorial"),
    ("V1022", "Situação do domicílio", "Perfil territorial"),
    ("A002", "Idade do morador", "Perfil da população"),
    ("A003", "Sexo", "Perfil da população"),
    ("A004", "Cor ou raça", "Perfil da população"),
    ("B0011", "Teve febre", "Sintomas clínicos"),
    ("B0012", "Teve tosse", "Sintomas clínicos"),
    ("B0014", "Teve dificuldade para respirar", "Sintomas clínicos"),
    ("B0019", "Teve fadiga", "Sintomas clínicos"),
    ("B00111", "Teve perda de cheiro ou sabor", "Sintomas clínicos"),
    ("B002", "Foi a estabelecimento de saúde por causa dos sintomas", "Acesso à saúde"),
    ("B005", "Ficou internado por um dia ou mais", "Acesso à saúde"),
    ("B008", "Fez teste para coronavírus", "Comportamento e diagnóstico"),
    ("B011", "Grau de restrição de contato", "Comportamento e diagnóstico"),
    ("C001", "Trabalhou ou fez bico", "Condição econômica"),
    ("C013", "Estava em trabalho remoto", "Condição econômica"),
    ("D0051", "Recebeu auxílio emergencial relacionado ao coronavírus", "Condição econômica"),
    ("D0053", "Valor de auxílio emergencial recebido", "Condição econômica"),
    ("E001", "Domicílio solicitou empréstimo", "Condição econômica"),
    ("F002A3", "Domicílio tinha máscaras", "Proteção"),
]
