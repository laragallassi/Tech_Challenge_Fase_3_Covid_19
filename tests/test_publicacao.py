import tempfile
import unittest
from pathlib import Path

from src.preparar_publicacao import ARQUIVOS_PUBLICOS, preparar


class TestPublicacao(unittest.TestCase):
    def test_preparar_copia_somente_os_indicadores_agregados(self):
        with tempfile.TemporaryDirectory() as temporario:
            raiz = Path(temporario)
            export = raiz / "exports"
            public = raiz / "public"
            export.mkdir()
            for indice, nome in enumerate(ARQUIVOS_PUBLICOS):
                (export / nome).write_text(f"indicador,{indice}\nvalor,{indice}\n", encoding="utf-8")

            preparar(export, public)

            self.assertEqual(sorted(arquivo.name for arquivo in public.iterdir()), sorted(ARQUIVOS_PUBLICOS))
            self.assertEqual((public / "resumo_mensal.csv").read_text(encoding="utf-8"), "indicador,0\nvalor,0\n")


if __name__ == "__main__":
    unittest.main()
