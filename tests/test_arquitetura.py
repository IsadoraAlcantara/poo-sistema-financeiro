import ast
from pathlib import Path

# Aponta para a pasta raiz do pacote "financeiro"
RAIZ = Path(__file__).resolve().parent.parent / "financeiro"


def _camadas_importadas(camada: str) -> set[str]:
    """Camadas do financeiro que os arquivos de `camada` importam."""
    importadas: set[str] = set()
    pasta = RAIZ / camada
    if not pasta.exists():
        return importadas

    for arquivo in pasta.rglob("*.py"):
        if "__pycache__" in arquivo.parts:
            continue
        conteudo = arquivo.read_text(encoding="utf-8")
        for no in ast.walk(ast.parse(conteudo, filename=str(arquivo))):
            if isinstance(no, ast.ImportFrom) and no.module:
                partes = no.module.split(".")
                if partes[0] == "financeiro" and len(partes) > 1:
                    importadas.add(partes[1])
            elif isinstance(no, ast.Import):
                for alias in no.names:
                    partes = alias.name.split(".")
                    if partes[0] == "financeiro" and len(partes) > 1:
                        importadas.add(partes[1])
    return importadas


def test_dominio_nao_conhece_as_outras_camadas() -> None:
    assert not _camadas_importadas("dominio") & {"aplicacao", "infraestrutura"}


def test_entrada_nao_conhece_a_infraestrutura() -> None:
    assert "infraestrutura" not in _camadas_importadas("entrada")


def test_nenhuma_camada_interna_importa_a_entrada() -> None:
    for camada in ("dominio", "aplicacao", "infraestrutura"):
        assert "entrada" not in _camadas_importadas(camada), camada
