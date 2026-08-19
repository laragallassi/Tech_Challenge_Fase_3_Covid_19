import argparse
import shutil
from pathlib import Path

from src.config import RAIZ_PROJETO


ARQUIVOS_PUBLICOS = (
    "resumo_mensal.csv",
    "perfil_uf.csv",
    "perfil_faixa_etaria.csv",
    "frequencia_sintomas.csv",
)


def preparar(diretorio_export: Path, diretorio_publico: Path) -> None:
    diretorio_publico.mkdir(parents=True, exist_ok=True)
    for nome in ARQUIVOS_PUBLICOS:
        origem = diretorio_export / nome
        if not origem.exists():
            raise FileNotFoundError(f"Não encontrei o indicador esperado: {origem}")
        shutil.copy2(origem, diretorio_publico / nome)


def argumentos() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Eu, Lara, preparo os indicadores pequenos que acompanham a publicação do dashboard.")
    parser.add_argument("--diretorio-export", type=Path, default=RAIZ_PROJETO / "data" / "exports")
    parser.add_argument("--diretorio-publico", type=Path, default=RAIZ_PROJETO / "data" / "public")
    return parser.parse_args()


if __name__ == "__main__":
    opcoes = argumentos()
    preparar(opcoes.diretorio_export, opcoes.diretorio_publico)
    print(f"Eu, Lara, atualizei os indicadores públicos em {opcoes.diretorio_publico}.")
