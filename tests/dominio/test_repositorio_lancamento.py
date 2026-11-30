import sqlite3
import pytest
from financeiro.dominio.categoria_despesa import CategoriaDespesa
from financeiro.dominio.categoria_receita import CategoriaReceita
from financeiro.dominio.despesa import Despesa
from financeiro.infraestrutura.esquema_sqlite import criar_esquema
from financeiro.dominio.receita import Receita
from financeiro.dominio.repositorio_lancamento import LancamentoNaoEncontradoError
from financeiro.infraestrutura.repositorio_lancamento_memoria import RepositorioLancamentoMemoria
from financeiro.infraestrutura.repositorio_lancamento_sqlite import RepositorioLancamentoSQLite


def _criar_lancamento_sqlite() -> RepositorioLancamentoSQLite:
    conexao = sqlite3.connect(":memory:")
    criar_esquema(conexao)
    return RepositorioLancamentoSQLite(conexao)


@pytest.fixture(
    params=[RepositorioLancamentoMemoria, _criar_lancamento_sqlite],
    ids=["memoria", "sqlite"],
)
def repositorio(request):
    return request.param()


def _despesa() -> Despesa:
    categoria = CategoriaDespesa(nome="ALIMENTACAO", gasto_max=500)
    return Despesa(categoria=categoria, valor=100, data="2026-08-20")


def _receita() -> Receita:
    categoria = CategoriaReceita(nome="SALARIO")
    return Receita(categoria=categoria, valor=1500, data="2026-08-21")


class TestRepositorioLancamento:

    def test_adicionar_atribui_identidade(self, repositorio) -> None:
        lancamento = _despesa()
        repositorio.adicionar(lancamento)
        assert lancamento.id is not None

    def test_adicionar_e_obter_lancamento(self, repositorio) -> None:
        despesa = _despesa()
        repositorio.adicionar(despesa)

        obtido = repositorio.obter(despesa.id)
        assert obtido.id == despesa.id
        assert obtido.valor == despesa.valor
        assert obtido.data == despesa.data
        assert obtido.categoria.nome == "ALIMENTACAO"
        assert obtido.fechado is False

    def test_obter_inexistente_falha(self, repositorio) -> None:
        with pytest.raises(LancamentoNaoEncontradoError):
            repositorio.obter(99)

    def test_listar_retorna_lancamentos_adicionados(self, repositorio) -> None:
        d1 = _despesa()
        r1 = _receita()
        repositorio.adicionar(d1)
        repositorio.adicionar(r1)

        lancamentos = repositorio.listar()
        assert [l.id for l in lancamentos] == [d1.id, r1.id]

    def test_atualizar_registra_a_mudanca_de_status(self, repositorio) -> None:
        lancamento = _despesa()
        repositorio.adicionar(lancamento)
        lancamento.fechado = True
        repositorio.atualizar(lancamento)
        assert repositorio.obter(lancamento.id).fechado is True

    def test_atualizar_inexistente_falha(self, repositorio) -> None:
        lancamento = _despesa()
        lancamento.atribuir_id(99)
        with pytest.raises(LancamentoNaoEncontradoError):
            repositorio.atualizar(lancamento)