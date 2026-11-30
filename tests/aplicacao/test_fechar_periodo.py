import pytest
from financeiro.aplicacao.fechar_periodo import FecharPeriodo
from financeiro.aplicacao.registrar_lancamento import RegistrarLancamento
from financeiro.dominio.categoria_despesa import CategoriaDespesa
from financeiro.dominio.categoria_receita import CategoriaReceita
from financeiro.dominio.conta import Conta
from financeiro.dominio.despesa import Despesa
from financeiro.dominio.receita import Receita
from financeiro.dominio.repositorio_conta import ContaNaoEncontradaError
from financeiro.infraestrutura.repositorio_conta_memoria import RepositorioContaMemoria
from financeiro.infraestrutura.repositorio_lancamento_memoria import (
    RepositorioLancamentoMemoria,
)
from financeiro.infraestrutura.barramento_em_memoria import BarramentoEmMemoria


class TestFecharPeriodo:

    def setup_method(self) -> None:
        self.repo_conta = RepositorioContaMemoria()
        self.repo_lancamento = RepositorioLancamentoMemoria()

        self.fechar_periodo = FecharPeriodo(
            repo_conta=self.repo_conta,
            repo_lancamento=self.repo_lancamento,
        )
        self.barramento = BarramentoEmMemoria()
        self.registrar_lancamento = RegistrarLancamento(
            repo_lancamento=self.repo_lancamento,
            repo_conta=self.repo_conta,
            barramento=self.barramento
        )

        self.cat_alimentacao = CategoriaDespesa(nome="ALIMENTACAO", gasto_max=1000)
        self.cat_salario = CategoriaReceita(nome="SALARIO")

        self.conta = Conta()
        self.repo_conta.adicionar(self.conta)

    def test_fechar_periodo_consolida_saldo_e_marca_lancamentos_como_fechados(self) -> None:
        r1 = Receita(self.cat_salario, 2000, "2026-08-05")
        d1 = Despesa(self.cat_alimentacao, 500, "2026-08-10")

        self.registrar_lancamento.executar(id_conta=self.conta.id, lancamento=r1)
        self.registrar_lancamento.executar(id_conta=self.conta.id, lancamento=d1)

        fechamento = self.fechar_periodo.executar(id_conta=self.conta.id, periodo="2026-08")

        assert fechamento.total_receitas == 2000
        assert fechamento.total_despesas == -500
        assert fechamento.saldo_final_consolidado == 1500
        assert self.conta.saldo == 1500

        lancamentos_salvos = self.repo_lancamento.listar()
        assert all(l.fechado is True for l in lancamentos_salvos)

    def test_fechar_periodo_nao_reprocessa_lancamentos_ja_fechados(self) -> None:
        r1 = Receita(self.cat_salario, 1000, "2026-08-05")
        self.registrar_lancamento.executar(id_conta=self.conta.id, lancamento=r1)
        self.fechar_periodo.executar(id_conta=self.conta.id, periodo="2026-08")

        d1 = Despesa(self.cat_alimentacao, 300, "2026-09-10")
        self.registrar_lancamento.executar(id_conta=self.conta.id, lancamento=d1)
        fechamento_setembro = self.fechar_periodo.executar(
            id_conta=self.conta.id, periodo="2026-09"
        )

        assert fechamento_setembro.total_receitas == 0
        assert fechamento_setembro.total_despesas == -300
        assert self.conta.saldo == 700

    def test_fechar_periodo_conta_inexistente_lanca_erro(self) -> None:
        with pytest.raises(ContaNaoEncontradaError):
            self.fechar_periodo.executar(id_conta=999, periodo="2026-08")