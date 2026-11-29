import pytest
from financeiro.categoria_despesa import CategoriaDespesa
from financeiro.despesa import Despesa
from financeiro.repositorio_lancamento import LancamentoNaoEncontradoError
from financeiro.repositorio_lancamento_memoria import RepositorioLancamentoMemoria


@pytest.fixture
def repositorio():
    return RepositorioLancamentoMemoria()


def _lancamento() -> Despesa:
    categoria = CategoriaDespesa(nome="ALIMENTACAO", gasto_max=500)
    return Despesa(categoria=categoria, valor=100, data="2026-08-20")


class TestRepositorioLancamento:

    def test_adicionar_atribui_identidade(self, repositorio) -> None:
        lancamento = _lancamento()
        repositorio.adicionar(lancamento)
        assert lancamento.id is not None

    def test_obter_inexistente_falha(self, repositorio) -> None:
        with pytest.raises(LancamentoNaoEncontradoError):
            repositorio.obter(99)

    def test_atualizar_registra_a_mudanca_de_status(self, repositorio) -> None:
        lancamento = _lancamento()
        repositorio.adicionar(lancamento)
        lancamento.fechado = True
        repositorio.atualizar(lancamento)
        assert repositorio.obter(lancamento.id).fechado is True