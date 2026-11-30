import pytest
from financeiro.aplicacao.registrar_lancamento import RegistrarLancamento
from financeiro.dominio.categoria_despesa import CategoriaDespesa
from financeiro.dominio.conta import Conta
from financeiro.dominio.despesa import Despesa
from financeiro.dominio.repositorio_conta import ContaNaoEncontradaError
from financeiro.infraestrutura.repositorio_conta_memoria import RepositorioContaMemoria
from financeiro.infraestrutura.repositorio_lancamento_memoria import (
    RepositorioLancamentoMemoria,
)


class TestRegistrarLancamento:

    def setup_method(self) -> None:
        self.cat_alimentacao = CategoriaDespesa(nome="ALIMENTACAO", gasto_max=500)
        self.repo_lancamento = RepositorioLancamentoMemoria()
        self.repo_conta = RepositorioContaMemoria()

        self.caso_de_uso = RegistrarLancamento(
            repo_lancamento=self.repo_lancamento,
            repo_conta=self.repo_conta,
        )

        self.conta = Conta()
        self.repo_conta.adicionar(self.conta)

    def test_registra_lancamento_e_atualiza_saldo(self) -> None:
        d1 = Despesa(self.cat_alimentacao, 400, "2026-08-20")
        self.caso_de_uso.executar(id_conta=self.conta.id, lancamento=d1)

        assert len(self.repo_lancamento.listar()) == 1
        assert self.conta.saldo == -400

    def test_registra_lancamento_em_conta_inexistente_falha(self) -> None:
        d1 = Despesa(self.cat_alimentacao, 100, "2026-08-20")
        with pytest.raises(ContaNaoEncontradaError):
            self.caso_de_uso.executar(id_conta=999, lancamento=d1)