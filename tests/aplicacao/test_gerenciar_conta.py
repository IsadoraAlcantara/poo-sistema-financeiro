import pytest
from financeiro.aplicacao.gerenciar_conta import GerenciarConta
from financeiro.dominio.conta import Conta
from financeiro.dominio.repositorio_conta import ContaNaoEncontradaError
from financeiro.infraestrutura.repositorio_conta_memoria import RepositorioContaMemoria


class TestGerenciarConta:

    def setup_method(self) -> None:
        self.repo_conta = RepositorioContaMemoria()
        self.caso_de_uso = GerenciarConta(repo_conta=self.repo_conta)

    def test_criar_e_obter_conta(self) -> None:
        conta = Conta()
        self.caso_de_uso.criar(conta)

        conta_obtida = self.caso_de_uso.obter(conta.id)
        assert conta_obtida.id == conta.id
        assert conta_obtida.saldo == conta.saldo

    def test_obter_conta_inexistente_lanca_erro(self) -> None:
        with pytest.raises(ContaNaoEncontradaError):
            self.caso_de_uso.obter(999)