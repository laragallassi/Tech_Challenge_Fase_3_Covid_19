import unittest

import pandas as pd

from src.metricas import taxa_ponderada
from src.transformacoes import transformar_lote


def linha_bruta(**alteracoes):
    colunas = [
        "UF", "V1022", "V1032", "A002", "A003", "A004", "B0011", "B0012", "B0014",
        "B0019", "B00111", "B002", "B005", "B008", "B011", "C001", "C013", "D0051", "D0053", "E001", "F002A3",
    ]
    base = {coluna: 2 for coluna in colunas}
    base.update({"UF": 35, "V1022": 1, "V1032": 100.0, "A002": 65, "A003": 2, "A004": 1, "D0051": 2, "D0053": 0.0, "E001": 3})
    base.update(alteracoes)
    return base


class TestTransformacoes(unittest.TestCase):
    def test_transformacao_de_sintomas_e_restricao(self):
        dados = pd.DataFrame([linha_bruta(B0011=1, B0012=1, B011=4, D0051=1, D0053=600.0, E001=1, F002A3=1)])
        resultado = transformar_lote(dados, 9).iloc[0]

        self.assertEqual(resultado["ano_mes"], "2020-09")
        self.assertEqual(resultado["uf"], "São Paulo")
        self.assertTrue(bool(resultado["teve_algum_sintoma"]))
        self.assertTrue(bool(resultado["isolamento_intenso"]))
        self.assertTrue(bool(resultado["recebeu_auxilio_emergencial"]))
        self.assertEqual(resultado["situacao_emprestimo"], "Solicitou e conseguiu")
        self.assertTrue(bool(resultado["tem_mascaras"]))

    def test_taxa_ponderada_respeita_o_peso_da_pessoa(self):
        dados = pd.DataFrame({"peso_pessoa": [100.0, 300.0], "teve_algum_sintoma": [True, False]})
        self.assertEqual(taxa_ponderada(dados, "teve_algum_sintoma"), 25.0)


if __name__ == "__main__":
    unittest.main()
