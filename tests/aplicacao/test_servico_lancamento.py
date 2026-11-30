from financeiro.aplicacao.servico_lancamento import ServicoLancamento
from financeiro.dominio.conta import Conta
from financeiro.dominio.categoria_despesa import CategoriaDespesa
from financeiro.dominio.categoria_receita import CategoriaReceita
from financeiro.dominio.despesa import Despesa
from financeiro.infraestrutura.repositorio_lancamento_memoria import RepositorioLancamentoMemoria
from financeiro.infraestrutura.repositorio_conta_memoria import RepositorioContaMemoria


class TestServicoLancamento:

    def setup_method(self) -> None:
        self.cat_alimentacao = CategoriaDespesa(nome="ALIMENTACAO", gasto_max=500)
        self.cat_internet = CategoriaDespesa(nome="INTERNET", gasto_max=500)
        self.cat_salario = CategoriaReceita(nome="SALARIO")

        self.repo_lancamento = RepositorioLancamentoMemoria()
        self.repo_conta = RepositorioContaMemoria()

        self.servico_lancamento = ServicoLancamento(
            repo_lancamento=self.repo_lancamento, repo_conta=self.repo_conta
        )
        self.conta = Conta()
        self.conta.atribuir_id(1)
        self.repo_conta.adicionar(self.conta)

    def test_registra_lancamento(self) -> None:
        d1 = Despesa(self.cat_alimentacao, 400, "2026-08-20")
        self.servico_lancamento.registrar_lancamento(id_conta=1, lancamento=d1)
        assert len(self.repo_lancamento.listar()) == 1
        assert self.conta._saldo == -400

    def test_total_por_categoria(self) -> None:
        d1 = Despesa(self.cat_alimentacao, 400, "2026-08-20")
        d2 = Despesa(self.cat_alimentacao, 200, "2026-08-20")
        self.servico_lancamento.registrar_lancamento(id_conta=1, lancamento=d1)
        self.servico_lancamento.registrar_lancamento(id_conta=1, lancamento=d2)

        assert (
            self.servico_lancamento.calcular_total_lancamentos_por_categoria(
                self.cat_alimentacao
            )
            == -600
        )

    def test_listagem_por_categoria(self) -> None:
        d1 = Despesa(self.cat_alimentacao, 400, "2026-08-20")
        d2 = Despesa(self.cat_internet, 200, "2026-08-20")
        self.servico_lancamento.registrar_lancamento(id_conta=1, lancamento=d1)
        self.servico_lancamento.registrar_lancamento(id_conta=1, lancamento=d2)

        lancamentos_alimentacao = (
            self.servico_lancamento.listar_lancamento_por_categoria(
                self.cat_alimentacao
            )
        )

        assert len(lancamentos_alimentacao) == 1
        assert d1 in lancamentos_alimentacao
        assert d2 not in lancamentos_alimentacao

    def test_categoria_vazia(self) -> None:
        assert (
            self.servico_lancamento.listar_lancamento_por_categoria(self.cat_internet)
            == []
        )
        assert (
            self.servico_lancamento.calcular_total_lancamentos_por_categoria(
                self.cat_internet
            )
            == 0
        )

    def test_excedeu_gasto_max(self) -> None:
        d1 = Despesa(self.cat_alimentacao, 300, "2026-08-21")
        self.servico_lancamento.registrar_lancamento(id_conta=1, lancamento=d1)
        assert self.servico_lancamento.excedeu_gasto_max(self.cat_alimentacao) is False

        d2 = Despesa(self.cat_alimentacao, 250, "2026-08-21")
        self.servico_lancamento.registrar_lancamento(id_conta=1, lancamento=d2)
        assert self.servico_lancamento.excedeu_gasto_max(self.cat_alimentacao) is True

    def test_excedeu_gasto_max_com_categoria_invalida(self) -> None:
        try:
            self.servico_lancamento.excedeu_gasto_max(self.cat_salario)
            assert False, "Deveria ter lançado exceção"
        except ValueError:
            pass
