import pytest
from financeiro.dominio.categoria_despesa import CategoriaDespesa
from financeiro.dominio.categoria_receita import CategoriaReceita
from financeiro.dominio.conta import Conta
from financeiro.dominio.despesa import Despesa
from financeiro.dominio.receita import Receita
from financeiro.infraestrutura.repositorio_conta_memoria import RepositorioContaMemoria
from financeiro.infraestrutura.repositorio_lancamento_memoria import RepositorioLancamentoMemoria
from financeiro.aplicacao.servico_conta import ServicoConta
from financeiro.aplicacao.servico_lancamento import ServicoLancamento
from financeiro.dominio.repositorio_conta import ContaNaoEncontradaError


class TestServicoConta:

    def setup_method(self) -> None:
        self.repo_conta = RepositorioContaMemoria()
        self.repo_lancamento = RepositorioLancamentoMemoria()

        self.servico_conta = ServicoConta(
            repo_conta=self.repo_conta,
            repo_lancamento=self.repo_lancamento,
        )
        self.servico_lancamento = ServicoLancamento(
            repo_lancamento=self.repo_lancamento,
            repo_conta=self.repo_conta,
        )

        self.cat_alimentacao = CategoriaDespesa(nome="ALIMENTACAO", gasto_max=1000)
        self.cat_salario = CategoriaReceita(nome="SALARIO")

        self.conta = Conta()
        self.conta.atribuir_id(1)

    def test_criar_e_obter_conta(self) -> None:
        self.servico_conta.criar_conta(self.conta)

        conta_obtida = self.servico_conta.obter_conta(1)
        assert conta_obtida == self.conta
        assert conta_obtida.id == 1

    def test_obter_conta_inexistente_lanca_erro(self) -> None:
        with pytest.raises(ContaNaoEncontradaError):
            self.servico_conta.obter_conta(999)

    def test_fechar_periodo_consolida_saldo_e_marca_lancamentos_como_fechados(self) -> None:
        self.servico_conta.criar_conta(self.conta)

        r1 = Receita(self.cat_salario, 2000, "2026-08-05")
        d1 = Despesa(self.cat_alimentacao, 500, "2026-08-10")

        self.servico_lancamento.registrar_lancamento(id_conta=1, lancamento=r1)
        self.servico_lancamento.registrar_lancamento(id_conta=1, lancamento=d1)

        fechamento = self.servico_conta.fechar_periodo(id_conta=1, periodo="2026-08")

        assert fechamento.total_receitas == 2000
        assert fechamento.total_despesas == -500
        assert fechamento.saldo_final_consolidado == 1500
        assert self.conta.saldo == 1500

        lancamentos_salvos = self.repo_lancamento.listar()
        assert all(l.fechado is True for l in lancamentos_salvos)

    def test_fechar_periodo_nao_reprocessa_lancamentos_ja_fechados(self) -> None:
        self.servico_conta.criar_conta(self.conta)

        r1 = Receita(self.cat_salario, 1000, "2026-08-05")
        self.servico_lancamento.registrar_lancamento(id_conta=1, lancamento=r1)
        self.servico_conta.fechar_periodo(id_conta=1, periodo="2026-08")

        d1 = Despesa(self.cat_alimentacao, 300, "2026-09-10")
        self.servico_lancamento.registrar_lancamento(id_conta=1, lancamento=d1)
        fechamento_setembro = self.servico_conta.fechar_periodo(id_conta=1, periodo="2026-09")

        assert fechamento_setembro.total_receitas == 0
        assert fechamento_setembro.total_despesas == -300
        assert self.conta.saldo == 700

    def test_fechar_periodo_conta_inexistente_lanca_erro(self) -> None:
        with pytest.raises(ContaNaoEncontradaError):
            self.servico_conta.fechar_periodo(id_conta=999, periodo="2026-08")