import sqlite3
import pytest
from financeiro.infraestrutura.esquema_sqlite import criar_esquema
from financeiro.dominio.conta import Conta
from financeiro.infraestrutura.repositorio_conta_memoria import RepositorioContaMemoria
from financeiro.infraestrutura.repositorio_conta_sqlite import RepositorioContaSQLite
from financeiro.dominio.repositorio_conta import ContaNaoEncontradaError



def _criar_conta_sqlite() -> RepositorioContaSQLite:
    conexao = sqlite3.connect(":memory:")
    criar_esquema(conexao)
    return RepositorioContaSQLite(conexao)


@pytest.fixture(
    params=[RepositorioContaMemoria, _criar_conta_sqlite],
    ids=["memoria", "sqlite"],
)
def repositorio(request):
    return request.param()


def _conta(id_conta: int = 1) -> Conta:
    conta = Conta()
    return conta


class TestRepositorioConta:

    def test_adicionar_e_obter_conta(self, repositorio) -> None:
        conta = _conta(1)
        repositorio.adicionar(conta)

        assert conta.id is not None
        conta_obtida = repositorio.obter(conta.id)
        assert conta_obtida.id == conta.id
        assert conta_obtida.saldo == conta.saldo

    def test_obter_inexistente_falha(self, repositorio) -> None:
        with pytest.raises(ContaNaoEncontradaError):
            repositorio.obter(99)

    def test_listar_retorna_contas_adicionadas(self, repositorio) -> None:
        c1 = _conta(1)
        c2 = _conta(2)
        repositorio.adicionar(c1)
        repositorio.adicionar(c2)
        assert [c.id for c in repositorio.listar()] == [c1.id, c2.id]

    def test_atualizar_registra_mudanca_de_saldo(self, repositorio) -> None:
        conta = _conta(1)
        repositorio.adicionar(conta)
        conta.atualizar_saldo(500)
        repositorio.atualizar(conta)
        assert repositorio.obter(1).saldo == 500

    def test_atualizar_inexistente_falha(self, repositorio) -> None:
        conta = _conta(99)
        with pytest.raises(ContaNaoEncontradaError):
            repositorio.atualizar(conta)
